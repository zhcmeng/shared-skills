# pdf-to-md 限流换 KEY 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 提交遇到服务限流（code 12002）时，换一个没被限流的 KEY 继续，而不是让整份 PDF 失败。

**Architecture:** 给 `TokenPool` 加冷却状态；提交循环遇限流就冷却当前 KEY、换下一个可用 KEY；全池都不可用时等 30 秒重试，连续 3 轮才报错。轮询环节单独在 `aistudio.poll` 内对限流做等待重试，不换 KEY。

**Tech Stack:** Python 3、`unittest`、`mock`；测试入口 `bash tests/run.sh pdf-to-md`。

**Spec:** `docs/superpowers/specs/2026-11-30-pdf-to-md-rate-limit-key-switch-design.md`

## Global Constraints

- 单个 KEY 被限流后的冷却时间：5 秒（`aistudio.RATE_LIMIT_COOLDOWN`）。
- 全部 KEY 都不可用时等待：30 秒（`aistudio.ALL_KEYS_LIMITED_WAIT`）。
- 全池连续等待轮数：3 轮（`aistudio.RATE_LIMIT_ROUNDS`），之后抛 `AllTokensExhausted`。
- 轮询限流等待：5 秒（`aistudio.POLL_RATE_LIMIT_WAIT`），最多 3 次（`aistudio.POLL_RATE_LIMIT_ATTEMPTS`）。
- 日志和报错只出现 KEY 序号，永远不出现 KEY 的值。
- 任何数量的 KEY 都要成立：1 个、2 个、N 个。
- 轮询不换 KEY：任务号属于提交它的账号。
- 提交路径上裸 429（HTTP 429 且无 `code`）的现有处理不变。
- 插件版本号 `1.36.2` → `1.36.3`，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。
- git 提交信息不加 `Co-Authored-By` 或任何 AI 署名。

## Review Focus

- 只有 1 个 KEY 且它被限流：不能索引越界、不能死循环，等 30 秒 × 3 后报错。测试在 Task 1、Task 2。
- 全部 KEY 都是额度用完或无效（被永久划掉）：立即报错，不白等 30 秒。测试在 Task 2。
- 多个提交线程同时撞上限流：冷却状态线程安全，每个提交动作独立计轮次。测试在 Task 1、Task 2。
- 轮询遇到额度用完（12001）或 KEY 无效（401/403）：不等 5 秒，立即失败。测试在 Task 3。
- 环境变量里同一个 KEY 写两次：冷却按 KEY 值对所有同值位置一起生效（同一把 KEY，服务按 KEY 限流）；划掉仍按位置记录。测试在 Task 1。
- 轮询遇到裸 429：按限流等待重试；提交遇裸 429 仍走原来的「等 5 秒同 KEY 再试一次」。测试在 Task 2、Task 3。

---

### Task 1: KEY 池支持冷却

**Files:**
- Modify: `plugin/skills/pdf-to-md/scripts/aistudio.py`（`AllTokensExhausted` 附近新增异常与常量，改造 `TokenPool`）
- Test: `tests/pdf-to-md/test_pdf_to_md.py`（`TestTokenPool`）

**Interfaces:**
- Produces:
  - `aistudio.RATE_LIMIT_COOLDOWN: float = 5.0`
  - `aistudio.ALL_KEYS_LIMITED_WAIT: float = 30.0`
  - `aistudio.RATE_LIMIT_ROUNDS: int = 3`
  - `aistudio.NoTokenAvailable(Exception)`：属性 `reasons: dict[int, object]`，消息逐行列出 `KEY <序号>：<原因>`，不含 KEY 值。
  - `TokenPool.cool(token: str, seconds: float) -> bool`：把 token 对应的位置标为冷却；token 已划掉或不存在时返回 `False`。
  - `TokenPool.current() -> str`：从当前位置环形查找第一个既未划掉、也不在冷却中的 KEY；全部在冷却时抛 `NoTokenAvailable`，全部被划掉时抛 `AllTokensExhausted`。
  - `TokenPool.retire(token, reason) -> bool`：保持现有契约——只有当前位置的 token 能划掉；划掉后指针移到下一个位置。

- [ ] **Step 1: 在测试文件顶部补 import**

`tests/pdf-to-md/test_pdf_to_md.py` 顶部加：

```python
import contextlib
import time
```

- [ ] **Step 2: 写失败的测试**

在 `TestTokenPool` 里加入：

```python
def test_rate_limited_token_is_skipped_then_comes_back(self):
    pool = aistudio.TokenPool(["a", "b"])
    self.assertEqual(pool.current(), "a")
    pool.cool("a", 0.01)
    self.assertEqual(pool.current(), "b")
    time.sleep(0.02)
    pool.retire("b", SubmitRejected(403, code=12001))
    self.assertEqual(pool.current(), "a")

def test_all_tokens_cooling_raises_no_token_available(self):
    pool = aistudio.TokenPool(["a", "b"])
    pool.cool("a", 60)
    pool.cool("b", 60)
    with self.assertRaises(aistudio.NoTokenAvailable) as ctx:
        pool.current()
    text = str(ctx.exception)
    self.assertIn("KEY 1", text)
    self.assertIn("KEY 2", text)
    self.assertIn("限流", text)

def test_all_tokens_retired_raises_all_exhausted_not_no_token(self):
    pool = aistudio.TokenPool(["a", "b"])
    pool.retire("a", SubmitRejected(403, code=12001))
    pool.retire("b", SubmitRejected(403, code=12001))
    with self.assertRaises(aistudio.AllTokensExhausted):
        pool.current()

def test_cool_logs_the_switch_without_the_token(self):
    pool = aistudio.TokenPool(["secret-a", "secret-b"])
    self.assertEqual(pool.current(), "secret-a")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        pool.cool("secret-a", 60)
    self.assertIn("KEY 1 被限流，改用 KEY 2", out.getvalue())
    self.assertNotIn("secret-a", out.getvalue())

def test_duplicate_tokens_cool_independently(self):
    pool = aistudio.TokenPool(["a", "a"])
    self.assertEqual(pool.current(), "a")
    pool.cool("a", 60)
    self.assertEqual(pool.current(), "a")
```

- [ ] **Step 3: 跑测试确认失败**

Run: `python -X utf8 tests/pdf-to-md/test_pdf_to_md.py TestTokenPool -v`
Expected: FAIL，报 `AttributeError: ... has no attribute 'cool'`（或 `NoTokenAvailable` 不存在）。

- [ ] **Step 4: 实现**

在 `aistudio.py` 中加入常量与 `NoTokenAvailable`；`AllTokensExhausted` 首行改为「没有可用的 KEY：」（现有测试只断言 KEY 序号，不断言标题）。

`TokenPool` 内部改成：

- `self._retired: set[int]` 记录被划掉的位置，`self._cool_until: dict[int, float]` 记录冷却到期时刻（`time.monotonic()` 口径）。
- `current()` 在锁内从 `self._index` 开始环形遍历 `len(self._tokens)` 个位置，跳过 `_retired` 与未到期的 `_cool_until`；找到就把 `_index` 指向该位置并返回。
- 找不到时：把每个位置的现状汇总成 `reasons`（被划掉的用原原因，冷却中的写 `"被限流"`）；只要有冷却中的位置就抛 `NoTokenAvailable(reasons)`，否则抛 `AllTokensExhausted(reasons)`。
- `retire()` 保持「只有当前位置的 token 能划掉」；加入 `_retired`，`_index` 移到下一个位置，日志按原因写「额度不足」「无效」「不可用」。
- `cool()` 用 `self._tokens.index(token)` 定位，位置不存在或已划掉返回 `False`；记录到期时间并打印切换日志。日志里的下一个 KEY 是冷却记录之后环形找到的第一个可用位置；没有就写「暂时没有可用 KEY」。

- [ ] **Step 5: 跑测试确认通过**

Run: `python -X utf8 tests/pdf-to-md/test_pdf_to_md.py TestTokenPool -v`
Expected: PASS，包含原有 5 条测试。

- [ ] **Step 6: 提交**

```bash
git add plugin/skills/pdf-to-md/scripts/aistudio.py tests/pdf-to-md/test_pdf_to_md.py
git commit -m "feat(pdf-to-md): KEY 池支持限流冷却"
```

---

### Task 2: 提交遇限流换 KEY，全池限流等 30 秒

**Files:**
- Modify: `plugin/skills/pdf-to-md/scripts/convert.py`（`_submit_with_pool`，约 352-384 行）
- Test: `tests/pdf-to-md/test_pdf_to_md.py`（`TestSubmitWithPool`）

**Interfaces:**
- Consumes: `aistudio.NoTokenAvailable`、`TokenPool.cool`、`aistudio.RATE_LIMIT_COOLDOWN`、`aistudio.ALL_KEYS_LIMITED_WAIT`、`aistudio.RATE_LIMIT_ROUNDS`（Task 1）。
- Produces: `_submit_with_pool(target, model, pool, optional_payload=None) -> tuple[str, str]` 行为扩展；签名不变。

- [ ] **Step 1: 把旧测试改掉**

把 `test_rate_limit_is_raised_without_switching` 删除，替换为：

```python
def test_rate_limit_switches_to_the_next_key(self):
    fake, calls = self.submit([SubmitRejected(429, code=12002), "j1"])
    pool = aistudio.TokenPool(["a", "b"])
    with mock.patch.object(aistudio, "submit", fake):
        self.assertEqual(
            convert._submit_with_pool("x.pdf", "m", pool), ("j1", "b"))
    self.assertEqual(calls, ["a", "b"])

def test_rate_limited_key_is_reused_after_cooldown(self):
    clock = iter([0.0, 0.0, 0.0, 10.0, 10.0])
    fake, calls = self.submit([
        SubmitRejected(429, code=12002),
        SubmitRejected(429, code=12002),
        "j1",
    ])
    pool = aistudio.TokenPool(["a", "b"])
    with mock.patch.object(aistudio, "submit", fake), \
         mock.patch.object(aistudio.time, "monotonic", lambda: next(clock)), \
         mock.patch.object(convert.time, "sleep", lambda s: None):
        self.assertEqual(
            convert._submit_with_pool("x.pdf", "m", pool), ("j1", "a"))
    self.assertEqual(calls, ["a", "b", "a"])

def test_all_keys_rate_limited_waits_three_rounds_then_raises(self):
    fake, calls = self.submit([SubmitRejected(429, code=12002)] * 10)
    pool = aistudio.TokenPool(["a", "b"])
    sleeps = []
    with mock.patch.object(aistudio, "submit", fake), \
         mock.patch.object(convert.time, "sleep", sleeps.append):
        with self.assertRaises(aistudio.AllTokensExhausted) as ctx:
            convert._submit_with_pool("x.pdf", "m", pool)
    self.assertEqual(calls, ["a", "b"])
    self.assertEqual(sleeps, [aistudio.ALL_KEYS_LIMITED_WAIT] * 3)
    self.assertIn("限流", str(ctx.exception))

def test_one_key_rate_limited_waits_three_rounds_then_raises(self):
    fake, calls = self.submit([SubmitRejected(429, code=12002)] * 10)
    pool = aistudio.TokenPool(["only"])
    sleeps = []
    with mock.patch.object(aistudio, "submit", fake), \
         mock.patch.object(convert.time, "sleep", sleeps.append):
        with self.assertRaises(aistudio.AllTokensExhausted):
            convert._submit_with_pool("x.pdf", "m", pool)
    self.assertEqual(calls, ["only"])
    self.assertEqual(len(sleeps), 3)

def test_all_keys_retired_raises_without_waiting(self):
    fake, calls = self.submit([
        SubmitRejected(403, code=12001),
        SubmitRejected(403, code=12001),
    ])
    pool = aistudio.TokenPool(["a", "b"])
    sleeps = []
    with mock.patch.object(aistudio, "submit", fake), \
         mock.patch.object(convert.time, "sleep", sleeps.append):
        with self.assertRaises(aistudio.AllTokensExhausted):
            convert._submit_with_pool("x.pdf", "m", pool)
    self.assertEqual(sleeps, [])
```

说明：`test_rate_limited_key_is_reused_after_cooldown` 里 `monotonic` 的返回值让第一次冷却（时刻 0）在第三次选择时已过期（时刻 10），于是 KEY1 被重新选中。

- [ ] **Step 2: 跑测试确认失败**

Run: `python -X utf8 tests/pdf-to-md/test_pdf_to_md.py TestSubmitWithPool -v`
Expected: FAIL，限流相关的新用例失败（当前代码对 12002 直接抛）。

- [ ] **Step 3: 实现**

把 `_submit_with_pool` 的循环改成：

1. 维护 `waits = 0`。
2. `pool.current()` 抛 `NoTokenAvailable` 时：`waits += 1`；若 `waits > aistudio.RATE_LIMIT_ROUNDS` 则 `raise aistudio.AllTokensExhausted(exc.reasons)`；否则 `time.sleep(aistudio.ALL_KEYS_LIMITED_WAIT)` 后继续。
3. `pool.current()` 抛 `AllTokensExhausted` 时直接冒泡。
4. 提交抛 `SubmitRejected` 后按 `classify_rejection` 分支：
   - `REJECTION_RATE_LIMITED`：`pool.cool(token, aistudio.RATE_LIMIT_COOLDOWN)`，继续循环；
   - `REJECTION_QUOTA` / `REJECTION_KEY_DEAD`：`pool.retire(token, exc)`，继续循环；
   - `REJECTION_UNKNOWN_429`：保留现有 5 秒同 KEY 重试一次的逻辑；
   - 其余：直接抛。
5. 提交成功返回 `(job_id, token)`。

- [ ] **Step 4: 跑测试确认通过**

Run: `python -X utf8 tests/pdf-to-md/test_pdf_to_md.py TestSubmitWithPool -v`
Expected: PASS。同时跑 `TestConvertOne`、`TestRun` 等后续类确认没有回归：

Run: `bash tests/run.sh pdf-to-md`
Expected: `全部通过`。

- [ ] **Step 5: 提交**

```bash
git add plugin/skills/pdf-to-md/scripts/convert.py tests/pdf-to-md/test_pdf_to_md.py
git commit -m "feat(pdf-to-md): 提交被限流时切换 KEY"
```

---

### Task 3: 轮询遇限流等待重试

**Files:**
- Modify: `plugin/skills/pdf-to-md/scripts/aistudio.py`（`poll`，约 291-327 行；新增轮询常量）
- Test: `tests/pdf-to-md/test_pdf_to_md.py`（`TestPoll`）

**Interfaces:**
- Consumes: `classify_rejection`、`REJECTION_RATE_LIMITED`、`REJECTION_UNKNOWN_429`（现有）。
- Produces:
  - `aistudio.POLL_RATE_LIMIT_WAIT: float = 5.0`
  - `aistudio.POLL_RATE_LIMIT_ATTEMPTS: int = 3`
  - `poll(job_id, token, on_progress=None) -> str` 行为扩展；签名不变。

- [ ] **Step 1: 写失败的测试**

在 `TestPoll` 中加：

```python
def test_rate_limited_poll_waits_then_asks_again(self):
    seq = [
        FakeResponse(status_code=429, body={"code": 12002}),
        FakeResponse(body={"code": 0, "data": {
            "state": "done", "resultUrl": {"jsonUrl": "u"}}}),
    ]
    sleeps = []
    with mock.patch.object(requests, "get", lambda *a, **k: seq.pop(0)), \
         mock.patch.object(aistudio.time, "sleep", sleeps.append):
        self.assertEqual(aistudio.poll("j1", "t"), "u")
    self.assertEqual(sleeps, [aistudio.POLL_RATE_LIMIT_WAIT])

def test_poll_gives_up_after_three_rate_limited_answers(self):
    resp = FakeResponse(status_code=429, body={"code": 12002})
    sleeps = []
    with mock.patch.object(requests, "get", lambda *a, **k: resp), \
         mock.patch.object(aistudio.time, "sleep", sleeps.append):
        with self.assertRaises(SubmitRejected):
            aistudio.poll("j1", "t")
    self.assertEqual(len(sleeps), aistudio.POLL_RATE_LIMIT_ATTEMPTS)

def test_poll_with_bare_429_waits_like_rate_limit(self):
    seq = [
        FakeResponse(status_code=429, body={}),
        FakeResponse(body={"code": 0, "data": {
            "state": "done", "resultUrl": {"jsonUrl": "u"}}}),
    ]
    sleeps = []
    with mock.patch.object(requests, "get", lambda *a, **k: seq.pop(0)), \
         mock.patch.object(aistudio.time, "sleep", sleeps.append):
        self.assertEqual(aistudio.poll("j1", "t"), "u")
    self.assertEqual(sleeps, [aistudio.POLL_RATE_LIMIT_WAIT])

def test_quota_rejection_during_poll_raises_without_waiting(self):
    resp = FakeResponse(status_code=403, body={"code": 12001})
    sleeps = []
    with mock.patch.object(requests, "get", lambda *a, **k: resp), \
         mock.patch.object(aistudio.time, "sleep", sleeps.append):
        with self.assertRaises(SubmitRejected):
            aistudio.poll("j1", "t")
    self.assertEqual(sleeps, [])
```

`FakeResponse` 按该文件已有的构造方式使用；若它不接受 `status_code=429` 与 `body` 同时给，照 `test_200_with_a_nonzero_code_is_a_rejection_not_an_unknown_state` 的写法调整。

- [ ] **Step 2: 跑测试确认失败**

Run: `python -X utf8 tests/pdf-to-md/test_pdf_to_md.py TestPoll -v`
Expected: FAIL，限流用例立刻抛 `SubmitRejected`，没有 `sleep` 记录。

- [ ] **Step 3: 实现**

在 `poll` 里维护 `limited = 0`。把现在的「非 200 或 code 非 0 就抛」一段改成：先构造 `exc = _rejected_from(resp, "轮询")`，用 `classify_rejection(exc)` 判断；若属于 `REJECTION_RATE_LIMITED` 或 `REJECTION_UNKNOWN_429` 且 `limited < POLL_RATE_LIMIT_ATTEMPTS`，则 `limited += 1`、`time.sleep(POLL_RATE_LIMIT_WAIT)`、`continue`；否则 `raise exc`。其余状态处理不变。

- [ ] **Step 4: 跑测试确认通过**

Run: `python -X utf8 tests/pdf-to-md/test_pdf_to_md.py TestPoll -v`
Expected: PASS，包含原有全部 `TestPoll` 用例。

- [ ] **Step 5: 提交**

```bash
git add plugin/skills/pdf-to-md/scripts/aistudio.py tests/pdf-to-md/test_pdf_to_md.py
git commit -m "feat(pdf-to-md): 轮询遇限流等待重试"
```

---

### Task 4: 文档与版本号

**Files:**
- Modify: `plugin/skills/pdf-to-md/SKILL.md:43-45`
- Modify: `plugin/.claude-plugin/plugin.json:4`
- Modify: `.claude-plugin/marketplace.json:9`

**Interfaces:**
- Consumes: 前三个任务定下的行为与值。
- Produces: 使用者能读到的规则；两处版本号一致。

- [ ] **Step 1: 改 SKILL.md**

把第 43-44 行两条替换成（第 45-46 行「每次运行…」「环境变量…」保持不动）：

```markdown
- 按书写顺序使用，前一个额度用完会自动换下一个。日志里显示「KEY 1 额度不足，改用 KEY 2」，只出现序号，不出现 KEY 本身。
- 限流（`code` 12002）与额度用完一样换下一个 KEY，并打印「KEY 1 被限流，改用 KEY 2」。被限流的 KEY 冷却 5 秒后可再次使用；所有 KEY 都在限流时等 30 秒再试，连续 3 轮仍全部限流才报错。
- 轮询任务状态被限流时，用同一个 KEY 等 5 秒再问，最多 3 次，不换 KEY。
```

- [ ] **Step 2: 抬版本号**

`plugin/.claude-plugin/plugin.json` 和 `.claude-plugin/marketplace.json` 里的 `"version": "1.36.2"` 都改成 `"1.36.3"`。

- [ ] **Step 3: 跑全量技能测试与仓库检查**

Run: `bash tests/run.sh pdf-to-md`
Expected: `全部通过`。

Run: `bash checks/verify.sh`
Expected: 退出码 0，所有模块通过（含版本一致性）。

- [ ] **Step 4: 提交**

```bash
git add plugin/skills/pdf-to-md/SKILL.md plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
git commit -m "docs(pdf-to-md): 说明限流换 KEY 规则并抬版本至 1.36.3"
```

---

## 完成标准

- `bash tests/run.sh pdf-to-md` 全部通过。
- `bash checks/verify.sh` 退出码 0。
- 提交日志里搜索不到任何 KEY 的值。
- SKILL.md 不再出现「限流不换 KEY」。
