# 阶段 3 实施计划：pdf-to-md 模型升级、删除财报模式与文档测试同步

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `pdf-to-md` 的默认模型升级到 `PaddleOCR-VL-1.8`、按 `--doc-type` 选模型、提交相关失败换 KEY 重试（每 KEY 3 次、间隔固定 5 秒），删掉财报单页模式与 pypdf，同步 SKILL.md、README、`doctor.py`、测试与插件版本号。

**Architecture:** 改动集中在 `plugin/skills/pdf-to-md/scripts/` 的四个脚本：`aistudio.py` 加模型表、`TaskFailed`、`TokenPool` 的池语义；`convert.py` 加 `--doc-type`、用 `_submit_and_poll` 取代 `_submit_with_pool`、删财报模式；`markdown.py` 删跨页合并与版面几何；`doctor.py` 去 pypdf。测试 `tests/pdf-to-md/test_pdf_to_md.py` 同步删改并补新用例。

**Tech Stack:** Python 3（标准库 + `requests`、`lxml`、`tabulate`），unittest，`uv run`。

**Spec:** [stage-design-3.md](stage-design-3.md)（开头引用 [architecture-design.md](../architecture-design.md)、[high-level-design.md](../high-level-design.md)，均本层不适用、`Status: frozen`）。依据：[requirements.md](../requirements.md)、[nonfunctional-requirements.md](../nonfunctional-requirements.md)、[issues/06-sync-scope.md](../issues/06-sync-scope.md)。

## Global Constraints

- 语言判据：`shared-skills:language-idioms` 只有 Erlang 判据，本需求是 Python 脚本，不引用语言判据。
- 数值逐字：`KEY_RETRY_ATTEMPTS = 3`、`KEY_RETRY_DELAY = 5.0`、`UPLOAD_TIMEOUT = 900.0`、`SMALL_TIMEOUT = 60.0`、`RETRY_ATTEMPTS = 3`、`RETRY_DELAY = 2.0`、`POLL_RATE_LIMIT_WAIT = 5.0`、`POLL_RATE_LIMIT_ATTEMPTS = 3`、`IMAGE_RETRY_ATTEMPTS = 2`、`IMAGE_RETRY_DELAY = 1.0`、`RATE_LIMIT_COOLDOWN = 5.0`、`ALL_KEYS_LIMITED_WAIT = 30.0`、`RATE_LIMIT_ROUNDS = 3`、`UNKNOWN_429_WAIT = 5.0`。
- 模型名写死带版本号：`DOC_TYPE_MODELS = {"financial": "PaddleOCR-VL-1.8", "research": "PP-StructureV3"}`，`DEFAULT_MODEL = DOC_TYPE_MODELS["financial"]`；代码、文档、测试里不再出现 `PaddleOCR-VL-1.6`；不使用 1.8 新增参数。
- 范围外：不改 `scripts/aistudio_web.py`、`docs/superpowers/`、仓库根 `README.md`、`evals/`。
- 测试命令：`uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py`（不带 `--with pypdf`）；单测某类在其后加类名。
- 版本号：交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处版本号一致抬最后一位（当前 `1.45.19` → `1.45.20`）。
- 本计划不设 `git commit` 步骤：提交与否由用户决定。若用户要求提交，提交信息不加 AI 署名（不写 `Co-Authored-By:`）。
- 测试里替换 `convert.time.sleep`、`aistudio.time.sleep`、`aistudio.time.monotonic` 等，不真的睡。

## Review Focus

1. **提交阶段换 KEY 重试的口径**：提交 5xx、提交超时/网络异常、轮询到 `failed` 按「同一个 KEY 连续 3 次（含第一次）、每次失败后等 5 秒、3 次后换下一个 KEY、所有 KEY 试完抛最后一次失败的那个异常本身」处理；若提交仍走 `_retry` 的 2/4 秒同 KEY 重试、只试 1 次、或提前换 KEY，口径就被破坏。由 Task 5 的测试钉住。
2. **轮询、取结果、取图不换 KEY**：`poll` 抛出的 `SubmitRejected`、非 `TaskFailed` 的 `JobFailed`、`NetworkError` 必须原样抛出，不能触发换 KEY 或重试。由 Task 5 钉住。
3. **共享 KEY 池并发**：本地持有的 `token` 不能在别的线程移动 `_index` 后改换；`retire`/`cool` 按 KEY 值作用于同值的全部位置；`current(exclude=...)` 跳过试满的 KEY，且 `NoTokenAvailable`/`AllTokensExhausted` 的原因里写出「已试满 3 次」。由 Task 1、Task 5 钉住。
4. **拒绝分类的分流**：只有 `REJECTION_OTHER` 且 `500 <= status < 600` 计可重试失败；400、12001、12002、401/403、裸 429 走原有规则且不占 3 次；裸 429 第二次再分类：限流冷却、额度/失效/再次 429 划掉、5xx 记可重试、400 抛出。由 Task 5 钉住。
5. **重试重新提交整份文档且不换模型**：每次可重试失败都重新调 `aistudio.submit(target, model, token)`，`model` 始终是传入的那一个，所有 KEY 失败后不尝试别的模型。由 Task 5 钉住。

---

### Task 1: `TokenPool` 的新语义与新方法（`aistudio.py`）

**Files:**
- Modify: `plugin/skills/pdf-to-md/scripts/aistudio.py`（`TokenPool._next_available`、`_reasons_now`、`current`、`retire`，新增 `live_tokens`）
- Test: `tests/pdf-to-md/test_pdf_to_md.py`（`TestTokenPool`）

**Interfaces:**
- Consumes: 现有 `TokenPool.__init__(tokens)`、`self._tokens/_index/_retired/_reasons/_cool_until/_lock`、`_reason_word(reason)`、`classify_rejection(exc)`。
- Produces: `TokenPool.current(exclude=()) -> str`；`TokenPool.live_tokens() -> tuple[str, ...]`；`TokenPool.retire(token: str, reason) -> bool`（按 KEY 值划掉同值全部未划掉位置；`_index` 在划掉位置中时前移一位；打印用移动前取的 `shown` 序号）。

- [ ] **Step 1: 改写/新增 `TestTokenPool` 的失败测试**

把 `test_retire_returns_false_when_it_is_not_current` 换成按值语义，并补新用例（现有其余用例保留）：

```python
def test_retire_works_by_value_not_by_current_index(self):
    pool = aistudio.TokenPool(["a", "b"])
    self.assertTrue(pool.retire("b", SubmitRejected(429, code=12001)))
    self.assertFalse(pool.retire("b", SubmitRejected(429, code=12001)))
    self.assertEqual(pool.current(), "a")

def test_retire_clears_every_position_of_the_same_key(self):
    pool = aistudio.TokenPool(["a", "a", "b"])
    self.assertEqual(pool.current(), "a")
    self.assertTrue(pool.retire("a", SubmitRejected(403, code=12001)))
    self.assertEqual(pool.current(), "b")
    self.assertEqual(pool.live_tokens(), ("b",))

def test_retire_works_after_the_index_moved(self):
    pool = aistudio.TokenPool(["a", "b", "c"])
    pool.current()
    pool.current(exclude=("a",))        # 把 _index 移到 b
    self.assertTrue(pool.retire("a", SubmitRejected(403, code=12001)))
    self.assertEqual(pool.live_tokens(), ("b", "c"))

def test_current_skips_excluded_keys(self):
    pool = aistudio.TokenPool(["a", "b"])
    self.assertEqual(pool.current(), "a")
    self.assertEqual(pool.current(exclude=("a",)), "b")
    self.assertEqual(pool.current(exclude=("b",)), "a")

def test_excluded_keys_say_tried_three_times_in_the_reason(self):
    pool = aistudio.TokenPool(["a", "b"])
    with self.assertRaises(aistudio.NoTokenAvailable) as ctx:
        pool.current(exclude=("a", "b"))
    text = str(ctx.exception)
    self.assertIn("KEY 1", text)
    self.assertIn("KEY 2", text)
    self.assertIn("已试满 3 次", text)

def test_live_tokens_skips_retired_and_dedupes(self):
    pool = aistudio.TokenPool(["a", "b", "a"])
    pool.retire("b", SubmitRejected(403, code=12001))
    self.assertEqual(pool.live_tokens(), ("a",))
    pool.retire("a", SubmitRejected(403, code=12001))
    self.assertEqual(pool.live_tokens(), ())

def test_retire_logs_the_switch_once_without_the_key(self):
    pool = aistudio.TokenPool(["secret-a", "secret-b"])
    pool.current()
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        pool.retire("secret-a", SubmitRejected(403, code=12001))
    self.assertIn("KEY 1 额度不足，改用 KEY 2", out.getvalue())
    self.assertNotIn("secret-a", out.getvalue())
```

- [ ] **Step 2: 跑 `TestTokenPool`，确认新用例失败**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py TestTokenPool`
Expected: FAIL：`AttributeError: 'TokenPool' object has no attribute 'live_tokens'`、`TypeError: current() got an unexpected keyword argument 'exclude'` 等；`test_retire_works_by_value_not_by_current_index` 失败。

- [ ] **Step 3: 改 `aistudio.py` 的 `TokenPool`**

- `_next_available(self, now, exclude=())`：跳过 `index in self._retired`、`self._cool_until.get(index, 0.0) > now`、`self._tokens[index] in exclude` 的位置（同值位置因值在 `exclude` 里一起跳过）。
- `_reasons_now(self, now, exclude=())`：已划掉 → `_reasons.get(index, "不可用")`；冷却中 → `"被限流"`；否则若 `self._tokens[index] in exclude` → `"已试满 3 次"`。
- `current(self, exclude=())`：把 `exclude` 传给 `_next_available` 与 `_reasons_now`，其余不变（`len(self._retired) < len(self._tokens)` 时抛 `NoTokenAvailable(reasons)`，否则 `AllTokensExhausted(reasons)`）。
- 新增 `live_tokens(self) -> tuple[str, ...]`：在 `_lock` 内按 `_tokens` 顺序遍历，跳过 `_retired` 的位置，按值去重保序，返回元组。
- `retire(self, token, reason)`：按设计判据 10「KEY 池的改动」：锁内找 `indexes = [i for i, v in enumerate(self._tokens) if v == token and i not in self._retired]`；空 → 返回 `False`；否则先取 `shown = self._index if self._index in indexes else indexes[0]`，把 `indexes` 全部加入 `_retired` 并写 `_reasons[i] = reason`，若 `self._index in indexes` 则 `self._index = (self._index + 1) % len(self._tokens)`，按 `_reason_word(reason)` 用 `shown + 1` 打印一次（有下一个可用位置：「KEY n <原因词>，改用 KEY m」；否则：「KEY n <原因词>，没有更多 KEY 了」），返回 `True`。删掉原来「只认 `_index` 指向位置」的早返回。

- [ ] **Step 4: 跑 `TestTokenPool`，确认全部通过**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py TestTokenPool`
Expected: OK。

- [ ] **Step 5: 跑整套测试，确认没有别的用例被 `retire` 新语义打破**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py`
Expected: OK（`TestTokenPool` 以外的用例不依赖旧的「不是 current 就 False」行为）。

---

### Task 2: 模型表、`TaskFailed`、`poll` 的 `failed` 状态（`aistudio.py`）

**Files:**
- Modify: `plugin/skills/pdf-to-md/scripts/aistudio.py`（`DOC_TYPE_MODELS`、`DEFAULT_MODEL`、`TaskFailed`、`poll`）
- Test: `tests/pdf-to-md/test_pdf_to_md.py`（`TestSubmit`、`TestPoll`）

**Interfaces:**
- Produces: `aistudio.DOC_TYPE_MODELS = {"financial": "PaddleOCR-VL-1.8", "research": "PP-StructureV3"}`；`aistudio.DEFAULT_MODEL == "PaddleOCR-VL-1.8"`；`aistudio.TaskFailed(JobFailed)`；`poll` 在 `state == "failed"` 时抛 `TaskFailed`（消息同原 `JobFailed`）。

- [ ] **Step 1: 改测试**

- `TestPoll.test_failed_carries_the_service_error_message` 与 `test_failed_without_a_message_still_says_something`：`assertRaises(aistudio.TaskFailed)`，断言不变（含「文件损坏」/「服务没说原因」）。
- 新增 `TestPoll.test_task_failed_is_a_job_failed_subclass`：`self.assertTrue(issubclass(aistudio.TaskFailed, JobFailed))`。
- `TestPoll.test_done_without_result_url_is_an_error` 与 `test_unknown_state_is_an_error_not_an_endless_loop`：保留 `assertRaises(JobFailed)`，各加 `self.assertNotIsInstance(ctx.exception, aistudio.TaskFailed)`。
- `TestSubmit.test_url_goes_in_a_json_body`：传给 `aistudio.submit` 的模型名与断言改成 `"PaddleOCR-VL-1.8"`。
- `TestSubmit.test_endpoint_and_model_are_the_ones_the_service_documents`：`assertEqual(aistudio.DEFAULT_MODEL, "PaddleOCR-VL-1.8")`。
- 新增 `TestSubmit.test_doc_type_models_are_pinned`：`self.assertEqual(aistudio.DOC_TYPE_MODELS, {"financial": "PaddleOCR-VL-1.8", "research": "PP-StructureV3"})`。
- 本任务不改 `FINANCIAL_MODEL` / `FINANCIAL_OPTIONAL_PAYLOAD` 与 `submit` 签名（Task 4、Task 5 处理）。

- [ ] **Step 2: 跑 `TestSubmit TestPoll`，确认新用例失败**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py TestSubmit TestPoll`
Expected: FAIL：`aistudio.TaskFailed` 不存在、`DEFAULT_MODEL` 仍是 `PaddleOCR-VL-1.6`、`DOC_TYPE_MODELS` 不存在。

- [ ] **Step 3: 改 `aistudio.py`**

- 顶部：新增 `DOC_TYPE_MODELS = {"financial": "PaddleOCR-VL-1.8", "research": "PP-StructureV3"}`，配一句注释（两个名字都写死带版本号；官方 MCP 的模型枚举滞后，不问服务有哪些模型）；`DEFAULT_MODEL = DOC_TYPE_MODELS["financial"]`。
- `class TaskFailed(JobFailed)`：docstring 写「服务端判任务失败（state == 'failed'）」。
- `poll`：`if state == "failed": raise TaskFailed(f"任务失败：{data.get('errorMsg') or '服务没说原因'}")`。
- 不动 `FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`、`submit`。

- [ ] **Step 4: 跑整套测试，确认通过**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py`
Expected: OK。

---

### Task 3: `--doc-type`、删 `--source-type`/`--page-jobs`、模型解析（`convert.py`）

**Files:**
- Modify: `plugin/skills/pdf-to-md/scripts/convert.py`（`parse_args`、`run` 的模型取值、`main`）
- Test: `tests/pdf-to-md/test_pdf_to_md.py`（`TestParseArgs`、`TestRun`）

**Interfaces:**
- Consumes: `aistudio.DOC_TYPE_MODELS`（Task 2）。
- Produces: `parse_args(argv=None)` 返回的 `Namespace` 字段为 `inputs`、`output`、`model`（解析后必有值）、`doc_type`（缺省 `"financial"`）、`force`、`jobs`、`debug`；`run(tasks, args)` 用 `model = getattr(args, "model", aistudio.DEFAULT_MODEL)`；`main` 调 `check_dependencies(REQUIRED)`。

- [ ] **Step 1: 改 `TestParseArgs` 与 `TestRun` 的测试**

- `TestParseArgs.test_defaults`：断言 `args.doc_type == "financial"`、`args.model == "PaddleOCR-VL-1.8"`、`args.jobs == 4`、`args.force is False`、`args.debug is False`；删掉 `args.page_jobs`、`args.source_type` 两行断言。
- 删除 `test_financial_mode_pins_the_model`、`test_financial_mode_refuses_a_different_model`、`test_page_jobs_must_be_at_least_one`。
- 新增：

```python
def test_research_doc_type_selects_pp_structure_v3(self):
    args = convert.parse_args(["a.pdf", "--output", self.output(),
                               "--doc-type", "research"])
    self.assertEqual(args.doc_type, "research")
    self.assertEqual(args.model, "PP-StructureV3")

def test_explicit_model_overrides_doc_type(self):
    research = convert.parse_args(["a.pdf", "--output", self.output(),
                                   "--doc-type", "research",
                                   "--model", "custom-model"])
    self.assertEqual(research.model, "custom-model")
    financial = convert.parse_args(["a.pdf", "--output", self.output(),
                                    "--doc-type", "financial",
                                    "--model", "PP-StructureV3"])
    self.assertEqual(financial.model, "PP-StructureV3")

def test_removed_source_type_and_page_jobs_are_rejected(self):
    for option, value in (("--source-type", "financial"),
                          ("--source-type", "general"),
                          ("--page-jobs", "2")):
        err = io.StringIO()
        with mock.patch.object(sys, "stderr", err), \
             self.assertRaises(SystemExit) as ctx:
            convert.parse_args(["a.pdf", "--output", self.output(),
                                option, value])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn(option, err.getvalue())

def test_unknown_doc_type_is_rejected(self):
    err = io.StringIO()
    with mock.patch.object(sys, "stderr", err), \
         self.assertRaises(SystemExit) as ctx:
        convert.parse_args(["a.pdf", "--output", self.output(),
                            "--doc-type", "news"])
    self.assertEqual(ctx.exception.code, 2)
    self.assertIn("--doc-type", err.getvalue())
```

- `TestRun.args()`：`base = dict(output=self.root, model="m", force=False, jobs=2)`（删掉 `source_type`、`page_jobs`）。
- 删除 `TestRun.test_financial_run_hands_the_fixed_model_and_page_jobs_down`；新增：

```python
def test_model_from_args_reaches_convert_one(self):
    seen = {}

    def fake(task, out_root, model, token, on_pages=None,
             debug=False, backend="api", web_session=None):
        seen["model"] = model
        return convert.Result("a", 1, 0.1, [])

    tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a")]
    with mock.patch.object(convert, "convert_one", fake):
        self.assertEqual(
            convert.run(tasks, self.args(model="PP-StructureV3")), 0)
    self.assertEqual(seen["model"], "PP-StructureV3")
```

- [ ] **Step 2: 跑 `TestParseArgs TestRun`，确认失败**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py TestParseArgs TestRun`
Expected: FAIL：`--doc-type` 不认识（SystemExit 2）、`args.source_type` / `args.page_jobs` 不存在等。

- [ ] **Step 3: 改 `convert.py`**

- `parse_args`：
  - 删 `--source-type`、`--page-jobs` 的 `add_argument`，删 `if args.page_jobs < 1: parser.error(...)`；
  - 新增 `--doc-type`（`choices=("research", "financial")`，`default="financial"`，帮助说明两个取值与对应模型）；
  - `--model` 帮助文字改为「接口认的模型名，不给时按 --doc-type 决定；给了就用它，不看 --doc-type」；
  - `--debug` 帮助文字去掉「切出来的单页 PDF、合并前后的页表」，写成保留服务原始结果、解析后的页表、图片对照和失败原因；
  - 模型解析改为 `if args.model is None: args.model = aistudio.DOC_TYPE_MODELS[args.doc_type]`；删掉 `if args.source_type == "financial": ...` 整段；
  - `--jobs < 1` 与 `--output` 是文件的校验保留原位（`--jobs < 1` 在模型解析之前，`--output` 在模型解析之后）。
- `run`：删 `source_type = ...`、`page_jobs = ...` 两行；`model = getattr(args, "model", aistudio.DEFAULT_MODEL)`；`convert_one` 调用去掉 `source_type=source_type, page_jobs=page_jobs` 两个关键字；`backend = getattr(args, "backend", "api")` 保留。
- `main`：`check_dependencies(REQUIRED)`。
- `convert_one` 暂时保留 `source_type="general"`、`page_jobs=4` 参数与财报分支（Task 4 删）；`run_web` 暂不改（Task 4）。

- [ ] **Step 4: 跑整套测试，确认通过**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py`
Expected: OK。

---

### Task 4: 删除财报单页模式与跨页表格合并（`convert.py`、`markdown.py`、`aistudio.py`、测试）

**Files:**
- Modify: `plugin/skills/pdf-to-md/scripts/aistudio.py`（删 `FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`；`submit` 去 `optional_payload` 参数）
- Modify: `plugin/skills/pdf-to-md/scripts/markdown.py`
- Modify: `plugin/skills/pdf-to-md/scripts/convert.py`
- Test: `tests/pdf-to-md/test_pdf_to_md.py`

**Interfaces:**
- Produces: `aistudio.submit(target: str, model: str, token: str) -> str`（3 参，固定用 `OPTIONAL_PAYLOAD`）；`markdown.Page(index: int, text: str, images: dict[str, str])`（只有这三个字段）；`markdown.parse_jsonl(raw: str) -> list[Page]`、`markdown.parse_official_json(raw: str) -> list[Page]`（不读 `prunedResult`）；`convert._finish_document(task, out_root, pages, t0, debug_dir=None)`；`convert._debug_pages(debug_dir, stage, pages)` 只写 `index`、`text`、`images`；`convert.convert_one(task, out_root, model, token, on_pages=None, debug=False, backend="api", web_session=None)`；`convert._submit_with_pool(target, model, pool)`（3 参，Task 5 替换为 `_submit_and_poll`）。

- [ ] **Step 1: 改测试**

- 顶部 import 去掉 `merge_cross_page_tables`。
- 删 `make_page`、`PREV_TABLE`、`NEXT_TABLE`、`BOTTOM_BLOCKS`、`TOP_BLOCKS`、`TestCrossPageTablePair`、`TestMergeCrossPageTables`；`jsonl_line` 删 `pruned` 参数与 `pruned` 说明。
- `TestParseJsonl`：删 `test_blocks_and_page_size_are_read`、`test_a_table_block_without_content_is_not_in_tables`、`test_no_pruned_result_gives_empty_geometry`、`test_malformed_blocks_are_skipped`、`test_a_non_dict_pruned_result_is_treated_as_no_geometry`、`test_geometry_does_not_change_the_assembled_output`；新增：

```python
def test_page_only_carries_index_text_and_images(self):
    raw = json.dumps({"errorCode": 0, "result": {"layoutParsingResults": [{
        "markdown": {"text": "正文", "images": {"imgs/a.jpg": "https://x/a.jpg"}},
        "prunedResult": {"width": 1191, "height": 1685,
                         "parsing_res_list": []}}]}})
    page = parse_jsonl(raw)[0]
    self.assertEqual(page, Page(index=0, text="正文",
                                images={"imgs/a.jpg": "https://x/a.jpg"}))
    self.assertEqual({f.name for f in dataclasses.fields(Page)},
                     {"index", "text", "images"})
```

- `TestParseOfficialJson`：`item()` 改为 `def item(self, text="正文", images=None): return {"markdown": {"text": text, "images": images or {}}}`；删 `test_images_and_geometry_are_collected`、`test_downloaded_items_without_width_and_height_still_parse`；新增 `test_images_are_collected`（`item(images={"imgs/a.jpg": "https://x/a.jpg"})` → `page.images` 相等）；`test_missing_markdown_and_pruned_result_are_tolerated` 改为 `test_missing_markdown_is_tolerated`：`raw = json.dumps([{}, {"markdown": {"text": "正文", "images": {}}, "prunedResult": {"width": 1}}])` → 第一页 `text == ""`、`images == {}`，两页都正常解析。
- 删 `TestFinancialSinglePage`、`TestSplitPdfPages`。
- `TestSubmit`：删 `test_a_custom_optional_payload_is_sent_with_a_url`、`test_a_custom_optional_payload_is_sent_with_a_local_file`、`test_financial_model_and_payload_are_the_verified_ones`；新增：

```python
def test_submit_takes_no_optional_payload_argument(self):
    with self.assertRaises(TypeError):
        aistudio.submit("https://example.com/a.pdf", "m", "t",
                        optional_payload={"mergeTables": True})
```

- `TestConvertOne`：`fake_pipeline`、`fake_pipeline_raw`、`test_general_submit_switches_key_and_polls_with_it` 里的 `fake_submit` 签名改为 `def fake_submit(target, model, token)`；`test_debug_keeps_the_raw_result_and_parsed_pages` 把 `assertEqual(task_meta["source_type"], "general")` 换成 `assertNotIn("source_type", task_meta)` 与 `assertNotIn("page_jobs", task_meta)`，并断言 `set(parsed[0]) == {"index", "text", "images"}`。
- `TestSubmitWithPool`：`submit()` helper 与 `test_threads_each_wait_three_rounds_independently` 的 `fake` 签名改为 `def fake(target, model, token)`（调用仍不传 `optional_payload`）。
- `TestRun.test_every_listed_failure_keeps_the_batch_alive`：`cases` 改为 `[SubmitRejected(500, msg="x"), JobFailed("x"), aistudio.TaskFailed("x"), NetworkError("x"), aistudio.AllTokensExhausted({0: SubmitRejected(403, code=12001)}), EmptyDocument("x"), JsonlLineError("x"), OSError("x")]`（去掉 `PageFailed`、`FinancialSplitError`），注释改「八种」。
- `TestRunWeb.args()`：去掉 `source_type`、`page_jobs` 两个键。

- [ ] **Step 2: 跑相关类，确认新用例失败**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py TestParseJsonl TestParseOfficialJson TestSubmit`
Expected: FAIL：`Page` 仍有 `blocks`/`page_size`/`tables` 字段、`aistudio.submit` 仍接受 `optional_payload`。

- [ ] **Step 3: 改 `aistudio.py`**

- 删 `FINANCIAL_MODEL` 与 `FINANCIAL_OPTIONAL_PAYLOAD`（连同注释）。
- `submit(target, model, token)`：删 `optional_payload` 参数；`payload = OPTIONAL_PAYLOAD`；docstring 删 `optional_payload` 说明。`_retry(once, "提交")` 暂时保留（Task 5 去掉）。

- [ ] **Step 4: 改 `markdown.py`**

- 删 `import dataclasses`（保留 `from dataclasses import dataclass`）。
- `Page` 删 `blocks`、`page_size`、`tables` 三个字段与对应注释（只剩 `index`、`text`、`images`）。
- 删 `_page_geometry`，以及从 `_EDGE_TOLERANCE_RATIO` 到 `merge_cross_page_tables` 结尾之间只服务跨页合并的全部常量与函数（`_EDGE_TOLERANCE_RATIO`、`_EDGE_FALLBACK_RATIO`、`_POSITION_EPSILON`、`_HEADER_LABELS`、`_FOOTER_LABELS`、`_content_blocks`、`_bottom_anchor`、`_top_anchor`、`_flush_bottom`、`_flush_top`、`_is_bottom_most`、`_is_top_most`、`_table_has_image`、`_table_element`、`_drop_empty_columns`、`_raw_grid`、`_trailing_column_is_overflow`、`_merge_trailing_column`、`_fit_grid`、`_align_grids`、`_aligned_grids`、`_edge_table`、`_repeated_header_rows`、`_grid_to_html`、`_cross_page_table_pair`、`merge_cross_page_tables`）。保留 `_find_table_spans`（`convert_tables` 用）。
- `parse_jsonl`：删读 `prunedResult` 与 `_page_geometry` 的调用及相关注释，只构造 `Page(index=len(pages), text=..., images=dict(images))`。
- `parse_official_json`：删读 `prunedResult` 与 `_page_geometry` 的调用；docstring 改为不再提 `prunedResult`、`page_size`、跨页合并（例如「官网结果由服务端处理过，这里只做适配：页序按项序，正文取 markdown.text，图片取 markdown.images。」）。

- [ ] **Step 5: 改 `convert.py`**

- 顶部导入删 `hashlib`、`shutil`、`tempfile`、`from contextlib import nullcontext`。
- 删 `FINANCIAL_REQUIRED`（含注释）、`FINANCIAL_PAGE_ATTEMPTS`、`FINANCIAL_PAGE_RETRY_DELAY`（含注释）；`_INSTALL_HINT` 改为 `"uv run --with requests --with lxml --with tabulate"`。
- 删 `FinancialSplitError`、`PageFailed`、`_EmptyPage`、`split_pdf_pages`、`_convert_one_page`、`_cache_images`、`_convert_single_pages`。
- `_debug_pages(debug_dir, stage, pages)`：每行只写 `index`、`text`、`images`；docstring 去掉版面坐标、页面尺寸、合并的说明。
- `_submit_with_pool(target, model, pool)`：删 `optional_payload` 参数，两处 `aistudio.submit(target, model, token)` 用 3 参。
- `_finish_document(task, out_root, pages, t0, debug_dir=None)`：删 `prefetched`、`failed_urls` 两个参数与对应分支（`shutil.copyfile`、`if url in failed_urls`、`if url in prefetched`）；循环里只保留 `try: blob = aistudio.fetch_image(url) except (aistudio.NetworkError, aistudio.JobFailed): missing.append(local); continue`；docstring 去掉财报说明。
- `convert_one(task, out_root, model, token, on_pages=None, debug=False, backend="api", web_session=None)`：删 `source_type`、`page_jobs` 参数、`if source_type == "financial": model = aistudio.FINANCIAL_MODEL`、`task_meta` 的 `source_type`/`page_jobs`/`optional_payload` 三项、`elif source_type == "financial":` 整支（api 分支变成 `else:`，内含原普通模式的 `_submit_with_pool` + `poll` + `fetch_jsonl` + `parse_jsonl` + `_finish_document`）；docstring 去掉切页、合并的说明。
- `run`：`convert_one` 调用去掉 `source_type`、`page_jobs` 关键字；捕获表去掉 `FinancialSplitError`。
- `run_web`：`convert_one` 调用去掉 `source_type=getattr(...)`、`page_jobs=getattr(...)` 两行参数。
- 核对 `convert.py` 与 `markdown.py` 里不再有 `FINANCIAL`、`source_type`、`page_jobs`、`split_pdf_pages`、`merge_cross_page_tables`、`_page_geometry`、`prefetched`、`failed_urls`。

- [ ] **Step 6: 跑整套测试，确认通过**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py`
Expected: OK。

---

### Task 5: `_submit_and_poll` 换 KEY 重试、提交单次请求（`aistudio.py`、`convert.py`）

**Files:**
- Modify: `plugin/skills/pdf-to-md/scripts/aistudio.py`（`submit` 去掉 `_retry`）
- Modify: `plugin/skills/pdf-to-md/scripts/convert.py`（`KEY_RETRY_ATTEMPTS`、`KEY_RETRY_DELAY`、`_submit_and_poll`、`convert_one` 的 api 分支；删 `_submit_with_pool`）
- Test: `tests/pdf-to-md/test_pdf_to_md.py`（`TestSubmit`、`TestSubmitWithPool` → `TestSubmitAndPoll`、`TestConvertOne`）

**Interfaces:**
- Consumes: `aistudio.TaskFailed`、`aistudio.DOC_TYPE_MODELS`、`TokenPool.current(exclude=...)`、`TokenPool.live_tokens()`、按值 `TokenPool.retire`（Task 1、2）；`aistudio.submit(target, model, token)` 3 参（Task 4）。
- Produces: `convert.KEY_RETRY_ATTEMPTS = 3`；`convert.KEY_RETRY_DELAY = 5.0`；`convert._submit_and_poll(target: str, model: str, pool: aistudio.TokenPool, on_progress=None) -> tuple[str, str]`（返回 `(job_id, jsonl_url)`）；`aistudio.submit` 一次请求，`requests.RequestException` → `NetworkError`（消息含「提交」）。

- [ ] **Step 1: 改/新增 `TestSubmit` 的用例**

`test_network_error_is_retried_then_reported_as_such` 改为：

```python
def test_network_error_is_reported_without_retrying(self):
    calls = []
    naps = []

    def boom(*a, **k):
        calls.append(1)
        raise requests.ConnectionError("getaddrinfo failed")

    with mock.patch.object(requests, "post", boom), \
         mock.patch.object(aistudio.time, "sleep", naps.append):
        with self.assertRaises(NetworkError) as ctx:
            aistudio.submit("https://example.com/a.pdf", "m", "t")
    self.assertEqual(len(calls), 1)
    self.assertEqual(naps, [])
    self.assertIn("提交", str(ctx.exception))
```

- [ ] **Step 2: 把 `TestSubmitWithPool` 改写成 `TestSubmitAndPoll`**

删除 `TestSubmitWithPool` 整个类，新增 `TestSubmitAndPoll`，用统一的 helper 记录 submit 的 token 与 model、poll 收到的 `(job_id, token)`、睡过的秒数：

```python
class TestSubmitAndPoll(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(convert, "UNKNOWN_429_WAIT", 0)
        patcher.start()
        self.addCleanup(patcher.stop)

    def drive(self, submit_results, poll_results=(), tokens=("a", "b"),
              pool=None, on_progress=None, on_submit=None):
        sub = iter(submit_results)
        poll = iter(poll_results)
        calls, models, polls, sleeps = [], [], [], []
        pool = pool if pool is not None else aistudio.TokenPool(list(tokens))

        def fake_submit(target, model, token):
            calls.append(token)
            models.append(model)
            if on_submit is not None:
                on_submit(len(calls), token, pool)
            item = next(sub)
            if isinstance(item, Exception):
                raise item
            return item

        def fake_poll(job_id, token, on_progress=None):
            polls.append((job_id, token))
            item = next(poll)
            if isinstance(item, Exception):
                raise item
            return item

        with mock.patch.object(aistudio, "submit", fake_submit), \
             mock.patch.object(aistudio, "poll", fake_poll), \
             mock.patch.object(convert.time, "sleep", sleeps.append):
            try:
                result = convert._submit_and_poll(
                    "x.pdf", "m", pool, on_progress=on_progress)
            except Exception as exc:
                result = exc
        return result, calls, models, polls, sleeps
```

把原 `TestSubmitWithPool` 的用例逐条迁到这个类（旧的额度、KEY 失效、限流、冷却后复用、全池限流等 3 轮、全部被划掉不等待、重复 KEY 限流、裸 429 重试一次/两次 429/429 后额度/429 后失效、400 不换、全部用完等）：返回值的断言从 `("j1", token)` 改为 `("j1", "u")`（`poll_results` 给 `["u"]`），`calls` 断言保留；`test_unknown_429_is_retried_once_on_the_same_token` 等原用例在 `poll_results` 传 `["u"]`；`test_threads_each_wait_three_rounds_independently` 改为直接调用 `convert._submit_and_poll`（fake_submit 3 参、poll 不会被调用）。新增：

```python
def test_5xx_retries_the_same_key_three_times_then_switches(self):
    errors = [SubmitRejected(s, msg="err") for s in (503, 502, 500, 502, 500)]
    result, calls, models, polls, sleeps = self.drive(
        errors + ["j1"], poll_results=["u"])
    self.assertEqual(result, ("j1", "u"))
    self.assertEqual(calls, ["a", "a", "a", "b", "b", "b"])
    self.assertEqual(sleeps, [5.0] * 5)
    self.assertEqual(models, ["m"] * 6)

def test_submit_network_error_is_retried_like_5xx(self):
    result, calls, _, _, sleeps = self.drive(
        [NetworkError("提交连不上服务"), "j1"], poll_results=["u"])
    self.assertEqual(result, ("j1", "u"))
    self.assertEqual(calls, ["a", "a"])
    self.assertEqual(sleeps, [5.0])

def test_task_failed_resubmits_the_same_key(self):
    result, calls, _, polls, sleeps = self.drive(
        ["j1", "j2"],
        poll_results=[aistudio.TaskFailed("任务失败：x"), "u"])
    self.assertEqual(result, ("j2", "u"))
    self.assertEqual(calls, ["a", "a"])
    self.assertEqual(polls, [("j1", "a"), ("j2", "a")])
    self.assertEqual(sleeps, [5.0])

def test_all_keys_tried_three_times_raises_the_last_error(self):
    errors = [SubmitRejected(503, msg="err") for _ in range(5)] + [
        NetworkError("提交连不上服务")]
    result, calls, _, _, sleeps = self.drive(errors)
    self.assertIsInstance(result, NetworkError)
    self.assertIn("提交连不上服务", str(result))
    self.assertEqual(calls, ["a"] * 3 + ["b"] * 3)
    self.assertEqual(sleeps, [5.0] * 5)

def test_poll_failures_other_than_task_failed_are_not_retried(self):
    for exc in (SubmitRejected(429, code=12002, what="轮询"),
                JobFailed("任务说完成了，但没给结果地址"),
                NetworkError("轮询连不上服务")):
        with self.subTest(exc=type(exc).__name__):
            result, calls, _, _, sleeps = self.drive(["j1"], poll_results=[exc])
            self.assertIs(result, exc)
            self.assertEqual(calls, ["a"])
            self.assertEqual(sleeps, [])

def test_held_key_is_not_abandoned_when_another_thread_moves_the_index(self):
    def on_submit(n, token, pool):
        if n < 3:
            pool.current(exclude=("a",))     # 模拟别的线程把池指针挪到 b

    result, calls, _, _, sleeps = self.drive(
        [SubmitRejected(503, msg="e"), SubmitRejected(503, msg="e"), "j1"],
        poll_results=["u"], on_submit=on_submit)
    self.assertEqual(result, ("j1", "u"))
    self.assertEqual(calls, ["a", "a", "a"])
    self.assertEqual(sleeps, [5.0, 5.0])

def test_unknown_429_then_5xx_counts_as_a_retryable_failure(self):
    result, calls, _, _, sleeps = self.drive(
        [SubmitRejected(429), SubmitRejected(503, msg="e"), "j1"],
        poll_results=["u"])
    self.assertEqual(result, ("j1", "u"))
    self.assertEqual(calls, ["a", "a", "a"])
    self.assertEqual(sleeps, [0, 5.0])
```

（`test_unknown_429_then_5xx_counts_as_a_retryable_failure` 里的 `0` 来自 `setUp` 把 `UNKNOWN_429_WAIT` patch 成 0。）

再加三条用例：

```python
def test_unknown_429_then_other_rejection_is_raised(self):
    result, calls, _, _, sleeps = self.drive(
        [SubmitRejected(429), SubmitRejected(400, code=10004)])
    self.assertIsInstance(result, SubmitRejected)
    self.assertEqual(calls, ["a", "a"])
    self.assertEqual(sleeps, [0])

def test_held_key_retired_by_another_thread_switches_on_the_next_error(self):
    def on_submit(n, token, pool):
        if n == 1:
            pool.retire("a", SubmitRejected(403, code=12001))

    result, calls, _, _, sleeps = self.drive(
        [SubmitRejected(503, msg="e"), SubmitRejected(401, code=401), "j1"],
        poll_results=["u"], on_submit=on_submit)
    self.assertEqual(result, ("j1", "u"))
    self.assertEqual(calls, ["a", "a", "b"])
    self.assertEqual(sleeps, [5.0])

def test_two_documents_sharing_a_pool_each_retry_their_own_key(self):
    pool = aistudio.TokenPool(["a", "b"])
    calls = {"t1": [], "t2": []}
    out = {}
    t1_first = threading.Event()

    def fake_submit(target, model, token):
        name = threading.current_thread().name
        calls[name].append(token)
        if name == "t1" and len(calls["t1"]) == 1:
            pool.current(exclude=("a",))   # 把池指针挪到 b，供 t2 拿
            t1_first.set()
        if len(calls[name]) < 3:
            raise SubmitRejected(503, msg="e")
        return "j1-" + name

    def fake_poll(job_id, token, on_progress=None):
        return "u"

    def worker(name):
        if name == "t2":
            t1_first.wait(timeout=5)
        try:
            out[name] = convert._submit_and_poll("x.pdf", "m", pool)
        except Exception as exc:
            out[name] = exc

    with mock.patch.object(aistudio, "submit", fake_submit), \
         mock.patch.object(aistudio, "poll", fake_poll), \
         mock.patch.object(convert.time, "sleep", lambda s: None):
        threads = [threading.Thread(target=worker, args=("t1",), name="t1"),
                   threading.Thread(target=worker, args=("t2",), name="t2")]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=5)
    self.assertEqual(out["t1"], ("j1-t1", "u"))
    self.assertEqual(out["t2"], ("j1-t2", "u"))
    self.assertEqual(calls["t1"], ["a", "a", "a"])
    self.assertEqual(calls["t2"], ["b", "b", "b"])
```

- [ ] **Step 3: 跑 `TestSubmit TestSubmitAndPoll`，确认失败**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py TestSubmit TestSubmitAndPoll`
Expected: FAIL：`convert._submit_and_poll` 不存在、提交网络异常仍发 3 次等。

- [ ] **Step 4: 改 `aistudio.submit`**

`submit(target, model, token)`：不再用 `_retry(once, "提交")`；直接调用一次 `once()`（保留本地 `once()` 结构或展开），只把 `requests.RequestException` 包成 `NetworkError(f"提交连不上服务：{exc}")`（消息含「提交」）；`open` 的 `OSError` 不捕获、原样抛出；之后的状态码/`code`/`jobId` 判定与 `_rejected_from(resp, "提交")` 不变。docstring 去掉关于「重试三次」的说明。

- [ ] **Step 5: 改 `convert.py`**

- 新增 `KEY_RETRY_ATTEMPTS = 3`、`KEY_RETRY_DELAY = 5.0`（放在 `UNKNOWN_429_WAIT` 附近，配一句注释）。
- 删除 `_submit_with_pool`，新增 `_submit_and_poll(target, model, pool, on_progress=None) -> tuple[str, str]`，按设计判据 10「提交加轮询的换 KEY 重试」的四步实现：
  - 局部状态 `token = None`、`failures = {}`、`waits = 0`、`last = None`；
  - 第 1 步只在 `token is None` 时执行：`live = pool.live_tokens()`，非空且全试满 → 抛 `last`；`excluded = {k for k, n in failures.items() if n >= KEY_RETRY_ATTEMPTS}`；`token = pool.current(exclude=excluded)`；`AllTokensExhausted` 原样抛出；`NoTokenAvailable` → `waits += 1`，超过 `aistudio.RATE_LIMIT_ROUNDS` 抛 `AllTokensExhausted(exc.reasons)`，否则 `time.sleep(aistudio.ALL_KEYS_LIMITED_WAIT)` 后回到第 1 步；
  - 第 2 步提交与分类：成功 → 第 3 步；`SubmitRejected` 按 `classify_rejection`：限流 → `cool` 且 `token = None`；额度/KEY 失效 → `retire(token, exc)` 且 `token = None`；裸 429 → `sleep(UNKNOWN_429_WAIT)` 同 token 再提交一次，第二次再分类（限流 `cool`+`token=None`；额度/失效/再次 429 `retire(token, again)`+`token=None`；其它 5xx 进第 4 步用 `again`；其它抛出 `again`；第二次 `NetworkError` 进第 4 步用 `again`；其它异常抛出）；`REJECTION_OTHER` 且 `500 <= exc.status < 600` → 第 4 步；其它抛出；`NetworkError` → 第 4 步；其它异常原样抛出；
  - 第 3 步轮询：`jsonl_url = aistudio.poll(job_id, token, on_progress=on_progress)`；成功返回 `(job_id, jsonl_url)`；`TaskFailed` → 第 4 步；`SubmitRejected`、其它 `JobFailed`、`NetworkError` 原样抛出；
  - 第 4 步：`failures[token] += 1`、`last = exc`；`live = pool.live_tokens()` 非空且全试满 → 抛 `last`；`time.sleep(KEY_RETRY_DELAY)`；若 `failures[token] >= KEY_RETRY_ATTEMPTS` 则 `token = None`；回到循环开头。
  - 每次回到循环开头，`token is None` 时再执行第 1 步，`token` 非 `None` 时跳过第 1 步直接提交。
- `convert_one` 的 api 分支：`job_id, jsonl_url = _submit_and_poll(task.target, model, pool, on_progress=on_pages)`，随后 `raw = aistudio.fetch_jsonl(jsonl_url)`、写 `raw/result.jsonl` 与 `raw/job.json`、`parse_jsonl`、写 `pages.jsonl`、`_finish_document`（调试记录保持不变）。

- [ ] **Step 6: 跑整套测试，确认通过**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py`
Expected: OK（含 `TestConvertOne.test_general_submit_switches_key_and_polls_with_it` 与 `test_the_four_network_calls_get_the_right_arguments`）。

---

### Task 6: `doctor.py` 的体检命令行去掉 pypdf

**Files:**
- Modify: `plugin/skills/pdf-to-md/scripts/doctor.py`（`smoke_command` 的 api 分支）
- Test: `tests/pdf-to-md/test_pdf_to_md.py`（`TestDoctorSmokeCheck`）

**Interfaces:**
- Produces: `doctor.smoke_command("api", out_dir)` 返回的命令行不含 `pypdf`（`requests`、`lxml`、`tabulate` 仍在）；`"official-web"` 分支不变。

- [ ] **Step 1: 改 `TestDoctorSmokeCheck` 的断言，确认失败**

`test_the_api_command_keeps_the_old_arguments` 改为：

```python
def test_the_api_command_has_no_pypdf(self):
    cmd = doctor.smoke_command("api", "OUT")
    self.assertEqual(cmd[:1], ["uv"])
    for package in ("requests", "lxml", "tabulate"):
        self.assertIn(package, cmd)
    self.assertNotIn("pypdf", cmd)
    self.assertNotIn("playwright", cmd)
    self.assertNotIn("--backend", cmd)
    self.assertNotIn("--no-wait-login", cmd)
```

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py TestDoctorSmokeCheck`
Expected: FAIL：`'pypdf' unexpectedly found in [...]`。

- [ ] **Step 2: 改 `doctor.py`**

`smoke_command` 的 `api` 分支去掉 `"--with", "pypdf",`；`official-web` 分支不动。

- [ ] **Step 3: 跑 `TestDoctorSmokeCheck TestDoctorMain TestDoctorChecks`，确认通过**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py TestDoctorSmokeCheck TestDoctorMain TestDoctorChecks`
Expected: OK。

---

### Task 7: 同步 `SKILL.md` 与技能 `README.md`

**Files:**
- Modify: `plugin/skills/pdf-to-md/SKILL.md`
- Modify: `plugin/skills/pdf-to-md/README.md`

**Interfaces:**
- Consumes: 新命令行（`--doc-type`、无 `--source-type`/`--page-jobs`/`--with pypdf`）、新重试规则、删掉的财报模式。

- [ ] **Step 1: 改 SKILL.md 的 frontmatter（第 3–4 行）**

`description` 去掉「财报加 --source-type financial 逐页提交」，改成按文档类型选模型的说明（`--doc-type`：`financial` 用 `PaddleOCR-VL-1.8`，`research` 用 `PP-StructureV3`）；`argument-hint` 去掉 `[--source-type financial]`，改成 `[--doc-type research|financial]`。

- [ ] **Step 2: 改 SKILL.md 的调用命令与参数表（第 52–67 行）**

- 第 52 行命令去掉 `--with pypdf`。
- 参数表：`--model` 行改成「接口认的模型名；默认由 `--doc-type` 决定；传了 `--model` 就用它，不看 `--doc-type`」；删 `--source-type`、`--page-jobs` 两行；新增一行：

  `| `--doc-type` | 文档类型：`research` 或 `financial`，默认 `financial`。`financial` 用 `PaddleOCR-VL-1.8`，`research` 用 `PP-StructureV3`；传了 `--model` 就不看它 |`

- `--debug` 行去掉「切出来的单页 PDF、合并前后的页表」，写成「服务原始结果、解析后的页表、图片对照和失败原因」。

- [ ] **Step 3: 删「## 财报：逐页提交」整节（第 78–92 行）**

整节删除，包括 `--source-type financial`、pypdf 切页、财报模式固定模型、跨页表格合并与限制那几段。

- [ ] **Step 4: 改 SKILL.md 的调试一节（第 94–122 行）**

- 目录树删 `raw/page-0001-attempt-1.jsonl`、`raw/page-0001-attempt-1.json`、`pages/`、`parsed/before-merge.jsonl`、`parsed/after-merge.jsonl` 五行；`parsed/` 下只留 `pages.jsonl`（说明「解析后的页表」）；`raw/` 下保留 `result.jsonl`、`job.json`。
- 第 116 行删掉「带版面坐标和页面尺寸。跨页表格为什么没合、是不是合错了，可以拿它重新跑判断，不用再提交一次、再花配额」的说法，保留「`parsed/` 里的 `text` 是原始 HTML」。

- [ ] **Step 5: 改「## 两个模型怎么挑」（第 147–159 行）**

默认模型改 `PaddleOCR-VL-1.8`；写明按 `--doc-type` 选模型（`financial` → `PaddleOCR-VL-1.8`，`research` → `PP-StructureV3`，`--model` 覆盖）；删「财报模式固定用它」「普通模式要换就显式传」的旧说法；表格两列的模型名改 `PaddleOCR-VL-1.8` 与 `PP-StructureV3`（保留「两个名字写法不一样，照抄，别自己统一」「没有做过横向对比」「不做自动路由」的意思）。

- [ ] **Step 6: 改「## 配额与错误」（第 161–165 行）**

补上失败换 KEY 重试规则：提交被拒 5xx、请求超时、网络异常、服务端判任务失败（轮询到 `failed`）换 KEY 重试；每个 KEY 连续试 3 次（含第一次），每次失败后等 5 秒；所有 KEY 试完仍失败时这份文档报错、其余继续、最后汇总；失败不改用另一个模型；轮询、取结果、取图三个阶段不换 KEY，按现有规则重试。保留原「服务拒了提交时转述原因」「网络类错误」的意思并按新规则改写。

- [ ] **Step 7: 改「## 已知局限」（第 167–175 行）**

- 第 169 行改为「本地 API 普通模式下跨页的表格会断成两截（结果是一页一项，服务就是这么返回的）；」。
- 第 173 行去掉「财报模式逐页提交，一页失败会重试 3 次，仍失败则整份报错并指出页码」那半句，保留「本地 API 普通模式大文档整份一次提交，中途失败就得整份重来」。
- 删第 174 行「财报模式只收本地 PDF；网址要先下载成文件。」
- 其余条目保留。

- [ ] **Step 8: 改 README.md**

- 第 31 行测试命令去掉 `--with pypdf`。
- 删第 39 行 `pypdf` 那条 bullet（三条容易出错的变两条）。

- [ ] **Step 9: 核对残留**

Run: `grep -n "PaddleOCR-VL-1\.6\|--source-type\|--page-jobs\|FINANCIAL_\|pypdf" plugin/skills/pdf-to-md/SKILL.md plugin/skills/pdf-to-md/README.md`
Expected: 无输出（退出码 1）。
再自查 SKILL.md 中不再有「逐页提交」「page-*-attempt」「before-merge」「after-merge」「版面坐标」等财报模式描述；README 的测试命令与实际运行命令一致。

---

### Task 8: 版本号与完整验证

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`（`"version": "1.45.19"` → `"1.45.20"`）
- Modify: `.claude-plugin/marketplace.json`（`plugins[0].version` 同改）

**Interfaces:**
- Consumes: 前面全部任务的改动。

- [ ] **Step 1: 读两处当前版本号**

Run: `node -e 'const fs=require("fs");const a=JSON.parse(fs.readFileSync("plugin/.claude-plugin/plugin.json","utf8"));const b=JSON.parse(fs.readFileSync(".claude-plugin/marketplace.json","utf8"));console.log(a.version, (b.plugins.find(p=>p.name==="shared-skills")||b.plugins[0]).version)'`
Expected: 两边一致（当前 `1.45.19 1.45.19`）；若实施期间别人改过版本号，按「抬最后一位」处理当时的版本，两处一起改。

- [ ] **Step 2: 两处一起抬最后一位**

用 Edit 分别把 `plugin/.claude-plugin/plugin.json` 的 `"version"` 与 `.claude-plugin/marketplace.json` 的 `plugins[0].version` 改成抬后的版本（当前为 `1.45.20`）。

- [ ] **Step 3: 跑版本一致性与校验脚本**

Run: `bash checks/verify.sh version`
Expected: 版本一致性模块通过（无 FAIL）；随后 Run: `bash checks/verify.sh`
Expected: 退出码 0。若报出与本次改动无关的既有问题，记下并如实汇报；若是本次删除后的连带问题（例如文档/清单里提到旧名字），按本次范围修掉后重跑。

- [ ] **Step 4: 跑完整测试**

Run: `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py`
Expected: 末尾输出 `OK`（命令不带 `--with pypdf`）。

- [ ] **Step 5: 残留检查**

Run: `grep -rn "PaddleOCR-VL-1\.6\|--source-type\|--page-jobs\|FINANCIAL_\|pypdf\|merge_cross_page_tables\|_page_geometry\|_submit_with_pool" plugin/skills/pdf-to-md/scripts plugin/skills/pdf-to-md/SKILL.md plugin/skills/pdf-to-md/README.md tests/pdf-to-md/`
Expected: 无输出。
Run: `grep -rn "PaddleOCR-VL-1\.8\|PP-StructureV3" plugin/skills/pdf-to-md/SKILL.md`
Expected: 两个模型名都出现，`--doc-type` 在两个模型之间建立对应。

- [ ] **Step 6: 向用户汇报**

列出改动文件（`aistudio.py`、`convert.py`、`markdown.py`、`doctor.py`、`SKILL.md`、`README.md`、`tests/pdf-to-md/test_pdf_to_md.py`、两处版本号文件）、测试与 `checks/verify.sh` 的结果；不执行 `git commit`，除非用户要求（提交信息不加 AI 署名）。
