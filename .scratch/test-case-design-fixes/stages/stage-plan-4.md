# 阶段 4 实施计划：检查器容忍空号、补齐重复与匹配检查

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `.scratch/test-case-design-fixes/stages/stage-design-4.md` 改 `check_docs.py`、两份文档措辞与测试：六类编号容忍空号，DEC 保持连号；七类补重复编号检查；TCOV、TC 补行数对比；孤儿检查维持现状。

**Architecture:** 在 `check_docs.py` 里新增三个模块内部函数（`check_numbered`、`duplicate_defs`、`dup_brief`），六类调用点从 `check_contiguous` 换到 `check_numbered`，七类调用点加重复检查，`check_case` 加两处行数对比。测试沿用现有 `CASES` 元组结构，按 TDD 先改期望再实现。

**Tech Stack:** Python 3.13；Markdown（模板与技能说明）；`tests/test-case-design/test_check_docs.py` 自带测试运行器。

**Spec:** `.scratch/test-case-design-fixes/stages/stage-design-4.md`

## Global Constraints

- 六类（TM、TCOV、TC、TP、DATA、ENV）中间缺号不报错、不提示；DEC 必须 1 起连号，缺号或多出仍报错。
- 重复检查口径：表格类数表首格，TM、TP 数标题；加粗标签不数；同一条目的标题与「唯一标识符」字段同时出现不算重复。
- 孤儿检查级别不变：TM、TCOV、TC、TP 报错；DATA、ENV 报提示。
- 只改 `plugin/skills/test-case-design/scripts/check_docs.py`、`references/文档模板.md`、`SKILL.md`、`tests/test-case-design/test_check_docs.py`；`issue_ids.py` 与 `check_landing.py` 只读核对，不改。
- 不动 `evals/coding-workflow-rules/` 下任何文件；反向验证只用 `.tmp/` 下的副本。
- 通过语的编号清单用现有 `brief(nums, prefix)`。
- 版本号本阶段不抬；整批最后一步两处一起抬到 `1.45.1`。
- 提交与否由用户决定；做完成后报告，不自行提交。
- 语言判据按 `shared-skills:language-idioms` 的 `python.md`：模块级函数用纯函数与显式返回；字典用 `.items()` 遍历时排序后再拼文字。

## Review Focus

- 同一条目的标题与「唯一标识符」字段并存时，重复检查不能误报（基线文本正是这种写法，基线条目必须仍 0 错）。
- 用例文档按风险分成多张表时，行数对比要按 `pick_all` 的所有表求和，不是只看第一张。
- DEC 两行同号时，重复检查要排在连号检查之前，否则提前返回会让「重复」这句消失。
- 重复编号多于一个时，`dup_brief` 按编号升序、用顿号连接，处数与编号都要对上。
- 六类缺号用例里改过编号后，引用处要同步改，确保失败只来自被去除的连号检查。

---

### Task 1: 六类编号检查拆分、DEC 保持连号

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/check_docs.py`
- Modify: `tests/test-case-design/test_check_docs.py`

**Interfaces:**
- Consumes: 现有 `defined(parsed, text, cols, prefix) -> dict`、`brief(nums, prefix) -> str`。
- Produces: `check_numbered(nums: list[int], prefix: str) -> str | None`——至少一个编号返回 `None`；一个都没有返回 `一个 <prefix> 编号都没有`。`check_contiguous(nums, prefix)` 保留，函数体先调 `check_numbered`，返回非 `None` 时直接返回那一句，否则再判连号。

- [ ] **Step 1: 改测试期望并加缺号用例**

在 `tests/test-case-design/test_check_docs.py` 的 `CASES` 里：

- 「覆盖项跳号」的期望从 `(1, "编号不是从 1 起连续")` 改成 `(0, "机械项全过")`；tweak 里 `TCOV-1`→`TCOV-3` 时，覆盖率自检那一行同步改成 `TCOV-2～TCOV-3`（`COVER_ROW` 替换）。
- 新增六条缺号用例，tweak 用列表把定义处与引用处一起改：
  - TM：`## TM-1`→`## TM-2`、`**唯一标识符**：TM-1`→`TM-2`、`**英文名**` 行不动、追溯表 `TM-1`→`TM-2`、覆盖项可追溯性 `TM-1`→`TM-2`。
  - TC：用例表 `TC-1`→`TC-2`、对应表两行 `TC-1`→`TC-2`、规程「有序执行测试用例」`TC-1`→`TC-2`。
  - TP：`## TP-1 主干`→`## TP-2 主干`、`**唯一标识符**：TP-1`→`TP-2`、批次表 `TP-1`→`TP-2`。
  - TCOV：覆盖项表 `TCOV-1`→`TCOV-2`、对应表 `TCOV-1`→`TCOV-2`、覆盖率自检范围改 `TCOV-2～TCOV-2` 或单号。
  - DATA：数据表 `DATA-1`→`DATA-2`、用例「按 DATA-1」→`DATA-2`。
  - ENV：环境表 `ENV-1`→`ENV-2`、规程「ENV-1 就位」→`ENV-2`。
- 新增 DEC 缺号用例：决策表 `| DEC-1 |` 改成 `| DEC-3 |`，期望 `(1, "编号不是从 1 起连续")`。

- [ ] **Step 2: 跑测试，确认新用例失败**

Run: `python tests/test-case-design/test_check_docs.py`

Expected: 六类缺号用例失败，输出含「编号不是从 1 起连续」；DEC 那条通过。

- [ ] **Step 3: 实现 `check_numbered` 并换调用点**

在 `check_docs.py` 的 `check_contiguous` 附近新增：

```python
def check_numbered(nums, prefix):
    if not nums:
        return "一个 %s 编号都没有" % prefix
    return None
```

`check_contiguous` 开头改为 `bad = check_numbered(nums, prefix); if bad: return bad`。六处调用（`check_model`、`check_case` 的 TCOV 与 TC、`check_proc`、`check_flat` 的 DATA 与 ENV）从 `check_contiguous` 换成 `check_numbered`；DEC 仍调 `check_contiguous`。

六条通过语改成按实际编号列，用 `brief(sorted(...), prefix)`：

- `模型共 %d 个，都有定义处：%s`
- `覆盖项共 %d 个，都有定义处：%s`
- `用例共 %d 个，都有定义处：%s`
- `规程共 %d 个，都有定义处：%s`
- `数据项共 %d 个，都有定义处：%s`
- `环境项共 %d 个，都有定义处：%s`

`check_case` 里 TCOV 的空集合分支保持「先报错」的结构，`elif` 接新通过语。同时改顶部说明与 `check_model`、`check_proc`、`check_flat` 的 docstring 里「编号连续」的说法。

- [ ] **Step 4: 跑测试，确认全部通过**

Run: `python tests/test-case-design/test_check_docs.py`

Expected: 全部通过。

---

### Task 2: 七类重复编号检查与 TCOV、TC 行数对比

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/check_docs.py`
- Modify: `tests/test-case-design/test_check_docs.py`

**Interfaces:**
- Consumes: `tables(text)`、`pick_all(parsed, cols)`、`defined(...)`、`brief(...)`。
- Produces: `duplicate_defs(parsed, text, cols, prefix) -> dict[int, int]`——只含处数大于 1 的编号；`dup_brief(dup: dict[int, int], prefix: str) -> str`——形如 `TM-1（2 处）、TM-3（2 处）`，按编号升序。

- [ ] **Step 1: 加失败测试**

在 `CASES` 里新增：

- TM 重复：`## TM-1 示例模型` 替换成 `## TM-1 示例模型\n\n## TM-1 重复模型`，期望 `(1, "编号重复定义：TM-1（2 处）")`。
- TP 重复：`## TP-1 主干` 后插入 `## TP-1 重复`，期望 `(1, "编号重复定义：TP-1（2 处）")`。
- TCOV 重复：覆盖项表第二行首格 `TCOV-2` 改成 `TCOV-1`，期望 `(1, "编号重复定义：TCOV-1（2 处）")`。
- TCOV 两个编号同时重复：覆盖项表改成两行 `TCOV-1` 加两行 `TCOV-2`，期望 `(1, "编号重复定义：TCOV-1（2 处）、TCOV-2（2 处）")`，验证升序与顿号。
- TC 重复：用例表 TC-1 行后复制一行，英文名改 `verify_b`，首格仍 `TC-1`，期望重复文案。
- DATA 重复：数据表复制一行，英文名 `demo_text2`，首格仍 `DATA-1`，期望重复文案。
- ENV 重复：环境表复制一行，英文名 `interpreter2`，首格仍 `ENV-1`，期望重复文案。
- DEC 重复：决策表复制 DEC-1 行，期望重复文案。
- TCOV 首格坏：`| TCOV-2 |` 改成 `| TCOV-2（补） |`，期望 `(1, "覆盖项表里共 2 行，编号有 1 个，对不上")`。
- TC 首格坏：`| TC-1 |` 改成 `| TC-1（补） |`，期望 `(1, "用例表里共 1 行，编号有 0 个，对不上")`。
- 用例表分两张、行数求和：把用例表拆成两张同表头的表（TC-1、TC-2），对应表两行分别引用 TC-1、TC-2，期望 `(0, "机械项全过")`。

- [ ] **Step 2: 跑测试，确认新用例失败**

Run: `python tests/test-case-design/test_check_docs.py`

Expected: 重复与行数用例失败；拆分表那条通过（现有行为应支持多表）。

- [ ] **Step 3: 实现重复检查与行数对比**

在 `defined` 附近新增两个函数。`duplicate_defs` 按 `cols` 分两路：`cols` 非空时遍历 `pick_all(parsed, cols)` 的 body，`re.fullmatch(prefix + r"(\d+)", row[0])` 计数；`cols` 为空时遍历 `^#{1,6}\s*(.+)$`，用 `re.search(prefix + r"(\d+)", 标题)` 计数。返回 `{n: c for n, c in seen.items() if c > 1}`。

`dup_brief` 返回 `"、".join("%s%d（%d 处）" % (prefix, n, c) for n, c in sorted(dup.items()))`。

七处调用放在 `defined` 之后、编号检查之前，报错文案 `编号重复定义：%s——同一编号只能有一个定义处`。`check_decision` 的重复检查必须排在 `check_contiguous` 之前。

`check_case` 里 TCOV、TC 各自编号检查之后加行数对比：

- TCOV：`sum(len(body) for _, body in pick_all(parsed, COV_COLS))` 与 `len(tcovs)` 比，不等报 `覆盖项表里共 %d 行，编号有 %d 个，对不上`。
- TC：用已取好的 `case_tables` 求行数之和与 `len(tcs)` 比，不等报 `用例表里共 %d 行，编号有 %d 个，对不上`。

`duplicate_defs` 的 docstring 写清计数口径与不数加粗标签的理由。

- [ ] **Step 4: 跑测试，确认全部通过**

Run: `python tests/test-case-design/test_check_docs.py`

Expected: 全部通过。

---

### Task 3: 文档模板与 SKILL.md 措辞

**Files:**
- Modify: `plugin/skills/test-case-design/references/文档模板.md`（第二节，现第 56 行附近）
- Modify: `plugin/skills/test-case-design/SKILL.md`（现第 139 行附近）

**Interfaces:**
- Consumes: Task 1、2 的行为（六类缺号不报、重复与行数报错）。
- Produces: 模板与 `SKILL.md` 的句子与新行为一致。

- [ ] **Step 1: 改模板第二节的编号规矩**

把「从 1 起顺序递增，不跳号、不复用；引用时写全编号。」改成：

> 发号时不跳号——接着盘上已经定义的最大号往下发；删条目留下的空号不回收，检查器容忍空号（缺号不报错）。引用时写全编号。决策依据这份例外：它的编号必须 1 起连号，见第九节。

第 58 行「号也不回收」与新行为一致，不动。

- [ ] **Step 2: 改 SKILL.md 的编号规矩**

把「编号的规矩（从 1 起、不跳号、不回收空号、生存周期内不改）」改成「编号的规矩（发号时不跳号、删掉的号不回收、六类编号的空号检查器容忍、决策依据必须 1 起连号、生存周期内不改）」。

- [ ] **Step 3: 核对文本**

Run: `grep -n "从 1 起顺序递增\|从 1 起、不跳号" plugin/skills/test-case-design/references/文档模板.md plugin/skills/test-case-design/SKILL.md`

Expected: 无输出（旧句已消失）。

Run: `grep -n "检查器容忍空号\|决策依据必须 1 起连号" plugin/skills/test-case-design/references/文档模板.md plugin/skills/test-case-design/SKILL.md`

Expected: 各命中新句。

- [ ] **Step 4: 跑测试与 `--rules`**

Run: `python tests/test-case-design/test_check_docs.py`；`python -I plugin/skills/test-case-design/scripts/check_docs.py --rules`

Expected: 测试全部通过；`--rules` 退出码 0。

---

### Task 4: 验收与反向验证

**Files:**
- 不改仓库文件；副本与脚本放 `.tmp/stage4-verify/`。

**Interfaces:**
- Consumes: Task 1–3 的改动。
- Produces: 验收口径第 1–6 条的实跑结果。

- [ ] **Step 1: 主验收目录**

Run: `python -I plugin/skills/test-case-design/scripts/check_docs.py evals/coding-workflow-rules/test-case-design`

Expected: 0 处错误、退出码 0。

- [ ] **Step 2: 其它产出目录与基线比**

Run: 对 `evals/*/test-case-design` 逐个跑，记录每个目录的错误条数与错误原文。

Expected: `architecture-design` 仍是 2 处错误（DEC 分块、禁用词），`token-counter` 仍是 3 处错误（第七份缺块），错误条目与改前相同；其余目录 0 处错误。通过语变了不算差异。

- [ ] **Step 3: 反向验证**

把 `evals/coding-workflow-rules/test-case-design` 复制到 `.tmp/stage4-verify/`，逐项造坏并跑检查：

- 七类重复：TM、TP 各加一个同号标题；TCOV、TC、DATA、ENV、DEC 各复制一行同号。七处都出现「编号重复定义」。
- 悬空引用：把某处 `TM-1` 改成 `TM-99`，报「没有定义处」。
- TCOV、TC 首格改坏：各报「表里 N 行，编号有 M 个，对不上」。
- 孤儿：从追溯表删 TM-1 行、从对应表删 TCOV-1 行、把对应表两条覆盖项的用例格改成不引用 TC-1、用两条规程的副本从批次表删一条，四处报错；删掉 DATA、ENV 的唯一引用，报提示且退出码 0。
- 纯缺号：删掉一条没有被引用的数据项，不报错。

每次改完只跑一次检查，记下输出，再恢复副本。

- [ ] **Step 4: `issue_ids.py` 基线**

Run: 实施前当场跑一次 `python -I plugin/skills/test-case-design/scripts/issue_ids.py evals/coding-workflow-rules/test-case-design`，把输出存到 `.tmp/stage4-verify/issue-ids-before.txt`；改完再跑一次存 `issue-ids-after.txt`，`diff` 两份。

Expected: 无差异。若只有 DEC 的数值变了，先重跑一次确认不是另一个会话在并发追加；确认是并发改动时记进报告，不当失败。

- [ ] **Step 5: 仓库检查**

Run: `bash checks/verify.sh --changed`

Expected: 通过。

- [ ] **Step 6: 汇总报告**

把 Task 1–4 的实跑输出、改过的文件、七类重复与孤儿验证结果、与基线的差异写进阶段报告；不提交。

## Self-Review

- 覆盖设计文档四节改动与验证 1–7：Task 1–3 对应三处代码与措辞；Task 4 对应七条验证。
- 每步有可执行命令与可核对结果；测试先于实现。
- 类型一致：`check_numbered`、`duplicate_defs`、`dup_brief` 的签名与设计文档的接口表一致。
- Review Focus 的五条都有测试：基线含标题与字段并存（基线条目）、多表求和（Task 2 拆分表用例）、DEC 重复位置（Task 2 DEC 用例）、多编号排序（Task 2 两个编号同时重复的用例）、缺号引用同步（Task 1 六类用例）。
