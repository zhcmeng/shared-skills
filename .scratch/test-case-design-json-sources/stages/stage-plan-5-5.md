# 实施子阶段 5-5 实施计划：结构化差异、复审转派与收尾

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 交付 `diff` 结构化差异子命令、`prep-rereview` 复审范围 `S` 与降级全量三触发器及复审 brief，删除旧 `scripts/review_prep.py`，重写 `test_example.py` 并同步全部测试，使阶段 5 全量验证通过。

**Architecture:** 新增 `tcd/diff.py`（快照读取、七系列深比较、`coverage_map`/顶层字段比较、原子写 JSON），只导入 `loader`、`report` 与标准库；新增 `tcd/rereview.py`（输入校验、判据节校验、`S` 的扇出与一跳、三触发器、brief 渲染、原子写），只导入 `loader`、`vocab`、`report`、`diff` 与标准库，元素展开与特征提取按 5-4 设计同规则私有实现。`check_docs.py` 只加两个子命令的参数解析、分派与 `USAGE`；`vocab.py` 追加复审常量；`checks/_rules.py` 只同步用法、退出码与阈值说明。

**Tech Stack:** Python 3 标准库（`json`、`math`、`os`、`re`、`subprocess`、`tempfile`、`dataclasses`、`decimal.Decimal`、`pathlib`、`importlib`）；测试用 `unittest`、`tempfile`、`contextlib.redirect_stdout`、`unittest.mock`，临时 git 仓库用 `subprocess` 调 `git`。

**Spec:** `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-5.md`

**执行前必读的定稿与位置（沿设计的引用链收集）：**

- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-5.md` 全文（本计划的唯一设计依据；差异 JSON 字段、`S` 算法、触发器、brief 章节、错误文案与退出码以它为准）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-4.md` 的 `公开接口清单（判据 3）`、`处理逻辑与判断顺序（判据 10）` 的「模型元素展开函数（共享）」「上下文索引口径」、`模块内部抽象（判据 12）`（`rereview` 私有实现同口径的展开规则）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-1.md` 的 `公开接口清单（判据 3）`（`tcd.loader`、`tcd.report`、`check_docs.py` 入口约定）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/requirements.md` 的 `范围内` 节「机械检查脚本」「复审」「审核运行材料」行、`输入与取值范围` 节「退出码」「复审降级阈值」「临时材料目录」行、`正常结果`/`异常结果` 节复审与降级行、`怎么算做完` 节「语义审核体系」「测试材料同步」行。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/issues/08-semantic-criteria-groups.md` 第 3.1、6.2、6.3 节；`issues/09-fix-and-rereview-loop.md` 第 1～9 条与票 08 移交第 1～3 条；`issues/10-review-runtime-and-model-params.md` 第 1～3 条；`issues/04-mechanical-script-one-pass.md` 的 `Question` 节「已确认的子决策」第 8 条。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/architecture-design.md` 的 `模块清单与职责`、`依赖方向`、`跨模块抽象`、`架构原则与跨阶段约束`；`high-level-design.md` 的 `适用性`；`nonfunctional-requirements.md` 的 `Status`。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/review-criteria.md` 的二级标题与 `复审判据与报告格式` 节；`references/文档示例.md` 的六个文件节（标题含 `（<文件名>）`、每节一个 `json` 围栏块）；`numbering.json`。
- 现行待改文件：`plugin/skills/test-case-design/scripts/check_docs.py`、`scripts/tcd/vocab.py`、`scripts/tcd/checks/_rules.py`；新增 `scripts/tcd/diff.py`、`scripts/tcd/rereview.py`；删除 `scripts/review_prep.py`；只读参照 `scripts/tcd/loader.py`、`report.py`、`prepare.py`（展开规则参照，不导入）、`review.py`（`cmd_reconcile` 单对模式，只测试对接）；测试 `tests/test-case-design/test_check_docs.py`、`test_checks_legacy.py`、`test_tcd_foundation.py`、`test_example.py`、`test_prepare.py`（夹具与断言风格参照）。

## Global Constraints

- 工作目录是 worktree `C:/Study/shared-skills/.claude/worktrees/stage-5`（分支 `stage-5`）；所有命令与提交都在此目录内执行，不切主仓库。
- 本子阶段只改这些文件：修改 `plugin/skills/test-case-design/scripts/check_docs.py`、`scripts/tcd/vocab.py`、`scripts/tcd/checks/_rules.py`；新增 `scripts/tcd/diff.py`、`scripts/tcd/rereview.py`；删除 `scripts/review_prep.py`；新增测试 `tests/test-case-design/test_diff.py`、`test_rereview.py`，重写 `tests/test-case-design/test_example.py`，修改 `test_check_docs.py`、`test_checks_legacy.py`、`test_tcd_foundation.py`。不改 `loader.py`、`report.py`、`prepare.py`、`review.py`、`checks/` 除 `_rules.py` 外的文件、`numbering.py`、`references/`、`SKILL.md`、`README.md`、`numbering.json`、版本号、需求与 issue 文件；不把测试材料或临时产物放进 `plugin/`。
- 依赖单向：`check_docs.py` 可导入 `diff`、`rereview`、`vocab`、既有模块；`diff.py` 只导入 `loader`、`report` 与标准库，**不导入 `vocab`**，六个文件名只用 `loader.SIX_FILES` 与 `loader.FILE_*`；`rereview.py` 只导入 `loader`、`vocab`、`report`、`diff` 与标准库，**不导入 `prepare`/`checks`/`review`/`numbering`**。两者互不反向依赖。
- 复审文件名、brief 标题、固定章节标题、附注、转派固定输出串全部在 `vocab.py` 定义，`rereview.py` 只引用常量；降级阈值直接由 `vocab.REROUTE_TC_LIMIT`、`vocab.REROUTE_TC_RATIO` 计算，不写死第二份数字；`USAGE` 与 `_rules._USAGE_LINES` 的阈值行也由这两常量格式化生成。
- 退出码：`diff` 退 0/2；`prep-rereview` 退 0（brief 与 `diff.json` 已写出）、3（命中降级全量，输出 `reroute_to_full: true` 与全部原因、不生成 brief）、2（用法、输入、环境或写文件错误）。其余命令不变。
- `diff` 的基线或目标提交读不到、文件存在但读不了/不是 UTF-8/JSON 非法/顶层非对象均退 2，不得当空集；只有文件不存在才按空结构 `{}`；合法空树（基线六文件全不存在）标 `empty_tree: true`。`prep-rereview` 固定用 `diff.compute(root, base, "HEAD")`，不读工作区、不用 `HEAD~1`。
- 所有输出文本（JSON、brief、stdout、错误消息）经 `report.safe_text`/`write_json`/`emit`；UTF-8 无 BOM、LF、末尾一个换行；顺序由固定规则决定，不用时间戳、随机值或目录遍历顺序。写文件用同目录临时文件 + `os.replace`，失败清理临时文件，不写半截文件。
- `prep-rereview` 全部校验、差异、`S`、触发器与文本渲染完成后才写文件；命中降级时只写 `diff.json`，对 `rereview-brief.md` 不创建、不删除、不改写；`--out` 拒绝等于或位于产出目录内；不改产出目录、git 状态或任何输入文件。
- 所有消息、测试源码与计划正文只用 BMP（不出现码点大于 U+FFFF 的字符或 U+FE0F）。
- 不装新工具；不改仓库配置；不 push；不 `--amend`；提交信息不加 `Co-Authored-By` 等署名。各任务提交带 `--no-verify`（旧 `test_example.py` 在 Task 8 重写前必然失败），并在提交报告中注明；不得用于绕过其它仓库规则。
- 提交只用显式文件路径，不用 `git add -A`；不 `git add` 设计/计划/`.scratch/` 文件或他人产物。
- 无需求缺口；发现设计或需求缺口停下报告，不自行补写。

## Review Focus

- 产出目录是仓库子目录时的 git 路径映射：`snapshot(root, rev)` 用 `ls-tree --full-name` 取仓库根相对路径集合，与 `prefix + name` 同口径，`git show <tree>:<rel>` 能读到子目录里的六份文件；错用 `ls-tree -r --name-only` 会把全部文件判缺失、静默当空树。由 Task 2 的 `test_snapshot_worktree_and_git_with_subdir` 覆盖。
- 坏提交不当空集、不写半截输出：`--base` 不存在/不是树、基线文件非法 JSON/顶层非对象/非 UTF-8、工作区文件非法 JSON 都退 2，已有目标文件保留；`--out` 父目录缺失或目标为目录时退 2 且无半截文件。由 Task 2 的 `test_cmd_diff_writes_json_and_errors`、`test_snapshot_worktree_and_git_with_subdir` 覆盖。
- 模型形态触发器不误判：只取 `changed_fields` 含 `model_form` 的 `TM`；仅 `goal` 等变化的已有 `TM` 不触发；带 `model_form` 的新增/删除 `TM` 触发并写对应原因。由 Task 3 的 `test_trigger_preconditions_and_model_form` 覆盖。
- 命中降级时 brief 不被触碰且全部原因按固定顺序输出：已存在 `rereview-brief.md` 字节不变、`diff.json` 仍写出、stdout 依次为 `reroute_to_full: true`、`命中原因：`、每条 `- <原因>`、退 3；阈值边界 `2/3`（`N_TC=8`）与 `20/21`（`N_TC=100`）精确。由 Task 3 的 `test_reroute_output_and_brief_preserved`、`test_trigger_threshold_boundaries` 覆盖。
- 附表对照旧 `TC` 不污染 `S` 与对账清单：匹配只写进 `## 改动锚点口径对照附表`，不改变 `S`、`## reconcile 应审键清单`、退 0 摘要键数；`review.cmd_reconcile` 单对模式读取 `rereview-brief.md` 只对 `S` 对账。由 Task 6 的 `test_scope_match_rules` 与 Task 3 的 `test_success_writes_diff_and_brief_and_reconcile` 覆盖。
- `S` 只从真实源头扇出一层：`Imp` 拉进的 `TC` 不再作为源头拉后续 `TC`，改 `expected` 的 `TC` 不沿 `pre_tc_refs` 或 TP 次序传导，已删除编号被当前集合过滤。由 Task 3 的 `test_imp_tc_runtime_and_no_transitive`、`test_scope_sources_changed_ids_and_deleted_filter` 覆盖。

---

### Task 1: `vocab.py` 复审常量与用法/退出码同步

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/vocab.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/_rules.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/check_docs.py`（只改导入与 `USAGE` 常量）
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_tcd_foundation.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_check_docs.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_legacy.py`

**Interfaces:**
- Consumes: 设计 `公开接口清单（判据 3）` 的 `tcd.vocab` 追加常量表与 `check_docs.py` 命令行；既有 `vocab.REROUTE_TC_LIMIT`、`vocab.REROUTE_TC_RATIO`、`BRIEF_KEYS_HEADING`、`CHECKED_HEADING`、`EMPTY_LIST_MARK`、`RULES_TXT`、`USER_SUMMARY_MD`。
- Produces: `vocab.py` 末尾追加下列常量（值逐字如下，不复制已有常量）：

```python
DIFF_JSON = "diff.json"
FINDINGS_MD = "findings.md"
FIX_NOTES_MD = "fix-notes.md"
REREVIEW_BRIEF_MD = "rereview-brief.md"
REPORT_REREVIEW_MD = "report-rereview.md"
REREVIEW_TITLE = "# 复审 brief"
REREVIEW_CRITERIA_HEADING = "## 复审判据与报告格式"
REREVIEW_CRITERIA_SECTION = "## 判据读取说明"
REREVIEW_PATHS_SECTION = "## 材料绝对路径"
REREVIEW_DIFF_SECTION = "## changed_fields 差异表"
REREVIEW_CONTEXT_SECTION = "## 跨条目上下文表"
REREVIEW_SCOPE_SECTION = "## 改动锚点口径对照附表"
REREVIEW_SCOPE_NOTE = (
    "附表按字面特征聚类，不宣称语义完备；附表内旧 TC 只作只读对照，"
    "不进 S、不进 ## 已核对条目；只核对本轮改动 TC 与附表中相同输入条件与"
    "前置状态下旧 TC 是否直接口径矛盾，有则报在本轮改动 TC，判据填 R.1-口径，"
    "关联条目写旧 TC。"
)
REROUTE_TO_FULL_LINE = "reroute_to_full: true"
REROUTE_REASONS_HEADING = "命中原因："
REROUTE_PRECOND_REASON = "common_preconditions 发生变化"
```

- `check_docs.USAGE` 与 `_rules._USAGE_LINES`：保留原有全部行，删除 `其余子命令在后续子阶段提供。`，在其位置追加以下 5 行（第 5 行由 `vocab.REROUTE_TC_LIMIT`、`vocab.REROUTE_TC_RATIO` 格式化生成，不在任一处写死 `20`、`0.25`；`check_docs.py` 为此可 `from tcd import vocab`）：

```text
  check_docs.py diff <产出目录> --base <提交> [--head <提交或工作区>] --out <文件>
  check_docs.py prep-rereview <产出目录> --base <FIX_BASE> --out <临时材料目录> --basis <依据文件> [--basis <依据文件> ...] [--src <路径> ...] [--findings <文件>] [--fix-notes <文件>] [--user-summary <文件>]
diff 退出码：0 结构化差异已写出；2 用法、输入或环境错误（含基线/目标提交读不到或 JSON 解析失败）。
prep-rereview 退出码：0 已生成复审 brief 与对账清单；3 命中降级全量（输出 reroute_to_full: true 与命中原因，不生成复审 brief）；2 用法、输入或环境错误。
复审降级阈值：S 内 TC 条数大于 min(20, ceil(0.25 × 当前 TC 总数)) 时转全量审核。
```

- `_rules._usage_section` 的 `--base` 说明行改为 `默认检查的 --base：给出时读取该提交的 Decision Basis.json 检查 model_decisions 只增不改；未给出时不检查 B27。`；不改其它输出。

- [ ] **Step 1: 写失败测试**

  在 `test_tcd_foundation.py` 的 `VocabTests.test_vocab_constants` 末尾追加：

  ```python
  self.assertEqual(vocab.DIFF_JSON, "diff.json")
  self.assertEqual(vocab.FINDINGS_MD, "findings.md")
  self.assertEqual(vocab.FIX_NOTES_MD, "fix-notes.md")
  self.assertEqual(vocab.REREVIEW_BRIEF_MD, "rereview-brief.md")
  self.assertEqual(vocab.REPORT_REREVIEW_MD, "report-rereview.md")
  self.assertEqual(vocab.REREVIEW_TITLE, "# 复审 brief")
  self.assertEqual(vocab.REREVIEW_CRITERIA_HEADING, "## 复审判据与报告格式")
  self.assertEqual(vocab.REREVIEW_CRITERIA_SECTION, "## 判据读取说明")
  self.assertEqual(vocab.REREVIEW_PATHS_SECTION, "## 材料绝对路径")
  self.assertEqual(vocab.REREVIEW_DIFF_SECTION, "## changed_fields 差异表")
  self.assertEqual(vocab.REREVIEW_CONTEXT_SECTION, "## 跨条目上下文表")
  self.assertEqual(vocab.REREVIEW_SCOPE_SECTION, "## 改动锚点口径对照附表")
  self.assertIn("不进 S、不进 ## 已核对条目", vocab.REREVIEW_SCOPE_NOTE)
  self.assertIn("R.1-口径", vocab.REREVIEW_SCOPE_NOTE)
  self.assertEqual(vocab.REROUTE_TO_FULL_LINE, "reroute_to_full: true")
  self.assertEqual(vocab.REROUTE_REASONS_HEADING, "命中原因：")
  self.assertEqual(vocab.REROUTE_PRECOND_REASON, "common_preconditions 发生变化")
  ```

  在 `test_check_docs.py` 的 `EntryUsageTests.test_no_args_and_unknown_commands_exit_2` 的 `for word in (...)` 加 `"diff"`、`"prep-rereview"`，并在该用例末尾断言 `self.assertNotIn("其余子命令在后续子阶段提供。", out)`；在 `test_rules_command` 的 `for word in (...)` 加 `"diff"`、`"prep-rereview"`、`"reroute_to_full: true"`、`"复审降级阈值"`，并断言 `self.assertNotIn("其余子命令在后续子阶段提供。", out)`。

  在 `test_checks_legacy.py` 的 `RulesTextTests.test_rules_text_contains_all_rules_words_and_thresholds` 的 `for needle in (...)` 追加：

  ```python
  "check_docs.py diff <产出目录> --base <提交> [--head <提交或工作区>] --out <文件>",
  "check_docs.py prep-rereview <产出目录> --base <FIX_BASE> --out <临时材料目录>",
  "diff 退出码：0 结构化差异已写出；2 用法、输入或环境错误（含基线/目标提交读不到或 JSON 解析失败）。",
  "prep-rereview 退出码：0 已生成复审 brief 与对账清单；3 命中降级全量（输出 reroute_to_full: true 与命中原因，不生成复审 brief）；2 用法、输入或环境错误。",
  "复审降级阈值：S 内 TC 条数大于 min(20, ceil(0.25 × 当前 TC 总数)) 时转全量审核。",
  "默认检查的 --base：给出时读取该提交的 Decision Basis.json 检查 model_decisions 只增不改；未给出时不检查 B27。",
  ```

  并在其下加 `self.assertNotIn("其余子命令在后续子阶段提供。", text)`。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_tcd_foundation.py`、`python tests/test-case-design/test_check_docs.py`、`python tests/test-case-design/test_checks_legacy.py`
  Expected: FAIL（新常量 `AttributeError`、用法行缺失）

- [ ] **Step 3: 实现常量与用法行**

  在 `vocab.py` 末尾追加常量；`_rules._USAGE_LINES` 用 f-string 拼出阈值行；`check_docs.py` 导入 `vocab` 后在同一位置插入 5 行（阈值行同样由常量格式化）；改 `_rules._usage_section` 的 `--base` 行。不改其它规则、词表输出。

- [ ] **Step 4: 运行测试确认通过**

  Run: 同上三条命令
  Expected: 三个文件退出码 0

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/vocab.py plugin/skills/test-case-design/scripts/tcd/checks/_rules.py plugin/skills/test-case-design/scripts/check_docs.py tests/test-case-design/test_tcd_foundation.py tests/test-case-design/test_check_docs.py tests/test-case-design/test_checks_legacy.py
  git commit --no-verify -m "feat(test-case-design): 增加复审常量与 diff、prep-rereview 用法"
  ```

---

### Task 2: `tcd.diff` 快照、结构化比较与 `cmd_diff`

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/diff.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_diff.py`

**Interfaces:**
- Consumes: `loader.SIX_FILES`、`loader.FILE_MODEL/FILE_CASE/FILE_PROC/FILE_DATA/FILE_ENV/FILE_DECISION`、`loader.InputError`、`loader.Entry`、`loader.Docs`；`report.write_json`、`report.emit`、`report.safe_text`、`report.EXIT_OK`、`report.EXIT_USAGE`；设计 `diff.snapshot`、`diff.compute`、`diff.cmd_diff` 小节与「`diff` 输出 JSON」表。
- Produces:
  - `snapshot(root: Path, rev: Optional[str]) -> loader.Docs`：按设计「`diff.snapshot(root, rev)`」1～4 步实现；`rev is None` 读工作区，字符串读 git 版本；缺失文件 `data[name] = {}`、`present[name] = False`；存在文件出错抛 `loader.InputError`，文案逐字照设计；六份扫描顺序同 `loader._ENTRY_SOURCES`，返回 `loader.Docs(root, data, present, entries)`。
  - `compute(root: Path, base: str, head: Optional[str] = None) -> dict[str, Any]`：按设计「`diff.compute(root, base, head)`」1～10 步与「`diff` 输出 JSON」表实现；顶层键插入顺序固定为 `base_rev, head_rev, empty_tree, series, changed_ids, changed_fields, changed_TM, changed_TCOV, cov_changed_tcs, coverage_map, global_precond_changed, common_preconditions, model_trace`；`head` 为 `None` 或 `"工作区"` 时 `head_rev="工作区"`。
  - `cmd_diff(root: Path, base: str, head: Optional[str], out: Path) -> int`：按设计「`diff.cmd_diff`」1～4 步实现。空串校验文案固定为 `diff 输入错误：--base 不能为空。` 与 `diff 输入错误：--out 不能为空。`；`loader.InputError` → `diff 输入错误：<msg>` 退 2；`report.write_json` 的 `OSError` → `写不了结构化差异：<out>（<exc>）` 退 2；成功打印 `已写出结构化差异：<out.resolve()>（changed_ids <N>，base_rev=<base>，empty_tree=<true/false>）` 退 0（`true`/`false` 小写）。
  - 私有辅助（建议名固定，供测试与维护定位）：`_run_git`、`_series_maps`、`_deep_equal`、`_compare_series`、`_compare_coverage`、`_compare_top`、`_id_sort_key`。`_deep_equal(a, b)` 用 `json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))` 比较；`_id_sort_key`：id 末尾数字存在按 `(0, int(数字), id)`，否则 `(1, 0, id)`。

- [ ] **Step 1: 写失败测试**

  新建 `test_diff.py`，顶部 `sys.path` 同现有测试（`SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"`），导入 `diff`、`loader`、`report`。辅助：

  ```python
  def git(repo, *args, input_bytes=None):
      return subprocess.run(
          ["git", "-C", str(repo), *args],
          input=input_bytes, check=True, capture_output=True,
      )

  def init_repo(tmp: Path) -> Path:
      repo = tmp / "repo"
      repo.mkdir()
      git(repo, "init")
      git(repo, "config", "user.name", "tcd-test")
      git(repo, "config", "user.email", "tcd-test@example.com")
      return repo

  def commit_all(repo: Path, message: str) -> str:
      git(repo, "add", ".")
      git(repo, "commit", "-m", message)
      return git(repo, "rev-parse", "HEAD").stdout.decode().strip()

  def base_docs() -> dict:
      # 七个系列各至少一条：TM-1（状态转移）、TCOV-1、TC-1、TC-2、TP-1、
      # DATA-1、ENV-1、user_decisions [DEC-1]、model_decisions [DEC-2]；
      # Test Case Specification.json 顶层有 common_preconditions "公共前置 A" 与
      # coverage_map [{"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-2"]}]；
      # Test Model Specification.json 顶层有 model_trace [{"tm_refs": ["TM-1"], "note": "旧"}]
  ```

  测试用例：
  - `test_snapshot_worktree_and_git_with_subdir`：仓库根下建 `prod/` 放六份 `base_docs()`，提交作 `base`；改 `prod/Test Case Specification.json` 的 `common_preconditions` 不提交。断言：`snapshot(prod, None)` 读到工作区新值且六份 `present=True`；`snapshot(prod, base)` 读到旧值（验证仓库子目录前缀映射）；从基线提交删掉一份文件的提交（`git rm prod/Test Data Requirements.json` 后提交）上 `snapshot(prod, rev)` 该文件 `present=False` 且 `raw(FILE_DATA)=={}`。错误分支各自 `assertRaises(loader.InputError)` 且消息含标识词：`snapshot(tmp / "nope", None)` 含 `读不到目录`；`snapshot(prod, "no-such-rev")` 含 `读不到提交或不是合法树`；非 git 目录读版本含 `产出目录不在 git 工作区内`；工作区写非法 JSON 含 `不是合法 JSON`；顶层写 `[]` 含 `顶层不是对象`；写非法 UTF-8 字节含 `读不了文件`。
  - `test_compute_empty_and_identical`：仓库提交 `base_docs()` 作 `base`。`compute(prod, base, "HEAD")` 断言 `base_rev==base`、`head_rev=="HEAD"`、`empty_tree is False`、`series` 七键各三列表为空、`changed_ids==[]`、`changed_fields=={}`、`changed_TM==[]`、`changed_TCOV==[]`、`cov_changed_tcs==[]`、`coverage_map=={"changed_rows": []}`、`global_precond_changed is False`、`common_preconditions=={"before": "公共前置 A", "after": "公共前置 A"}`、`model_trace=={"changed": False, "changed_tm_refs": []}`；`compute(prod, base, None)` 与 `compute(prod, base, "工作区")` 的 `head_rev=="工作区"`。空树哈希用 `git(repo, "hash-object", "-t", "tree", "--stdin", input_bytes=b"")` 得到 `empty`；`compute(prod, empty, base)` 断言 `empty_tree is True`、`series` 全部原基线条目在 `added`、`deleted`/`changed` 为空、`coverage_map["changed_rows"]` 中 `TCOV-1` 行 `before is None` 且 `after==["TC-1", "TC-2"]`。
  - `test_series_changed_fields_and_order`：夹具基线 TC 为 `TC-1`、`TC-2`、`TC-20`，TP-1 `ordered_tc_refs=["TC-1", "TC-20"]` 且含 `"flag": True`；修改后提交：TM-1 改 `goal` 并新增 TM-2；TCOV-1 改 `goal`；TC-1 改 `input` 与 `expected`，删 TC-2，新增 TC-10，TC-20 只改 `goal`；TP-1 `ordered_tc_refs` 改成 `["TC-20", "TC-1"]` 并把 `"flag"` 改成 `1`；DATA-1 改 `reset_requirement`；ENV-1 改 `item_name`；user DEC-1 改 `rationale`，新增 model DEC-3。断言：`series["TM"]` 等七键存在且顺序为 `TM, TCOV, TC, TP, DATA, ENV, DEC`；同系列数字升序（`TC` 的 `deleted==["TC-2"]`、`added==["TC-10"]`、`changed==["TC-20"]`，`TC-2` 在 `TC-10` 前、`TC-10` 在 `TC-20` 前）；`changed_ids` 按系列顺序拼接且同系列升序；`changed_fields["TC-1"]` 只含 `input`、`expected` 两键且键按字典序，`before`/`after` 为原值；新增条目字段 `before is None`；删除条目字段 `after is None`；`changed_fields["TP-1"]["ordered_tc_refs"]` 前后列表顺序不同且 `changed_fields["TP-1"]["flag"] == {"before": True, "after": 1}`；`changed_fields` 不含 `coverage_map`/`model_trace`。并断言顶层键顺序 `list(result.keys()) == ["base_rev", "head_rev", "empty_tree", "series", "changed_ids", "changed_fields", "changed_TM", "changed_TCOV", "cov_changed_tcs", "coverage_map", "global_precond_changed", "common_preconditions", "model_trace"]`。
  - `test_coverage_map_changes_and_cov_changed_tcs`：基线 `coverage_map` 为 `TCOV-1 -> ["TC-2", "TC-1"]`、`TCOV-2 -> ["TC-1"]`、`TCOV-4 -> ["TC-1"]`，当前为 `TCOV-1 -> ["TC-1", "TC-2"]`（仅换序）、`TCOV-2 -> ["TC-1", "TC-3"]`（新增 TC-3）、`TCOV-3 -> ["TC-1"]`（新行）；当前 `cases` 含 TC-1、TC-3，不含 TC-2。断言 `changed_rows` 按 `tcov` 数字升序，只有 `TCOV-2`（`before==["TC-1"]`、`after==["TC-1", "TC-3"]`、`union==["TC-1", "TC-3"]`）、`TCOV-3`（`before is None`、`after==["TC-1"]`、`union==["TC-1"]`）、`TCOV-4`（`before==["TC-1"]`、`after is None`、`union==["TC-1"]`），不含 `TCOV-1`；另一组旧 `["TC-2", "TC-1"]`、新 `["TC-1", "TC-4"]` 的并集断言 `["TC-2", "TC-1", "TC-4"]`（旧序去重加新元素）；`cov_changed_tcs` 只含当前存在的 `TC-1`、`TC-3`、`TC-4` 中实际被引用者，不含不在当前的 TC-2；`changed_TCOV` 含变化行 `tcov` 与对象字段变化的 TCOV 编号，按数字升序去重。
  - `test_model_trace_and_top_fields`：只改 `model_trace` 的 `note` 与 `tm_refs` 为 `["TM-2", "TM-1"]` 并改 `common_preconditions` → `changed is True`、`changed_tm_refs == ["TM-1", "TM-2"]`、`changed_TM == ["TM-1", "TM-2"]`（不因 models 未改而缺失）、`global_precond_changed is True`、`common_preconditions == {"before": "公共前置 A", "after": "新前置"}`；`model_trace` 缺键或非列表按空列表、`common_preconditions` 缺键或非字符串按空串。
  - `test_cmd_diff_writes_json_and_errors`：临时仓库提交基线与修改后 HEAD；`capture_stdout` 调 `diff.cmd_diff(prod, base, "HEAD", out)` 退 0，stdout 含 `已写出结构化差异：`、`changed_ids`、`base_rev=<base>`、`empty_tree=false`；`out` 字节无 BOM、以 `\n` 结尾、`json.loads` 后 `base_rev==base`、`head_rev=="HEAD"`、键序同设计。错误：`base="no-such"` 退 2 且 stdout 含 `diff 输入错误：读不到提交或不是合法树：no-such`，先写入的既有 `out` 内容不变；`out` 父目录不存在退 2 且 stdout 含 `写不了结构化差异：`；`base=""` 退 2 含 `diff 输入错误：--base 不能为空。`；`out=Path("")` 退 2 含 `--out 不能为空`；某 JSON 值含 `chr(0x1F600)` 时输出文件含 `<U+1F600>` 且不含原字符；`cmd_diff(prod, empty_tree_hash, None, out)` 退 0 且 stdout 含 `empty_tree=true`、`base_rev=<hash>`。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_diff.py`
  Expected: FAIL（`ModuleNotFoundError: tcd.diff`）

- [ ] **Step 3: 实现 `diff.py`**

  按设计实现三公开函数与私有辅助。要点：`git` 调用统一 `subprocess.run(["git", "-C", str(root), ...], capture_output=True)`，不给 `shell`；`_run_git` 捕获 `OSError` 转 `loader.InputError("运行 git 失败：<原因>")`，非 0 时抛带 `stderr` 文本摘要的错误；git 版本读取一律 `git -C root show <tree>:<rel>` 取字节后 `decode("utf-8")`；工作区读取按 `root / name` 读字节解码。`series` 来源表用 `loader.FILE_*` 常量，`DEC` 合并 `user_decisions`、`model_decisions`（先出现者为准）；`changed_ids` 每系列合并三列表后按 `_id_sort_key` 去重排序再按系列顺序拼接；`changed_fields` 只对 `changed_ids` 生成，字段为两侧键并集字典序、值缺失侧 `None`；`coverage_map` 与 `model_trace` 只读 `FILE_CASE`/`FILE_MODEL` 的顶层键，按设计步骤实现。`cmd_diff` 不写宽泛 `except Exception`，只捕 `loader.InputError` 与 `OSError`。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_diff.py`
  Expected: PASS

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/diff.py tests/test-case-design/test_diff.py
  git commit --no-verify -m "feat(test-case-design): 实现结构化差异快照、比较与 diff 子命令"
  ```

---

### Task 3: `tcd.rereview` 校验、`S`、降级触发器与 `diff.json`/转派

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/rereview.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_rereview.py`

**Interfaces:**
- Consumes: Task 1 的 `vocab` 复审常量与 `REROUTE_TC_*`；Task 2 的 `diff.compute(root, base, "HEAD")`、`diff.snapshot(root, base)`、`diff.snapshot(root, "HEAD")`；`loader.InputError`、`loader.ref_numbers`、`loader.Docs`、`loader.SIX_FILES`、`loader.FILE_*`、`loader.PREFIX_*`；`report.emit`、`report.write_json`、`report.safe_text`、`report.EXIT_OK`、`report.EXIT_USAGE`、`report.EXIT_REROUTE`；既有 `review.cmd_reconcile`（只在测试中用）；设计「`prep-rereview` 校验、计算与写文件顺序」「`S` 计算」「降级全量触发器」「`rereview-brief.md` 渲染顺序」「错误表达」。
- Produces:
  - `@dataclass(frozen=True) class PrepRereviewRequest`：字段与缺省逐字如下：

    ```python
    root: Path
    out_dir: Path
    base: str
    basis: tuple[Path, ...]
    sources: tuple[Path, ...] = ()
    findings: Optional[Path] = None
    fix_notes: Optional[Path] = None
    user_summary: Optional[Path] = None
    ```

  - `cmd_prep_rereview(request: PrepRereviewRequest) -> int`：按设计 1～10 步执行；输入/环境错误（含 `out_dir` 创建失败时捕获 `OSError` 转成 `创建不了目录：<out_dir>（<原因>）`）打印 `prep-rereview 输入错误：<msg>` 退 2；写 `diff.json` 失败与写 brief 失败打印 `写不了复审材料：<路径>（<原因>）` 退 2；命中降级打印 `vocab.REROUTE_TO_FULL_LINE`、`vocab.REROUTE_REASONS_HEADING`、每条 `- <原因>` 退 3；未命中写 brief 并打印 `已生成复审材料：diff.json、rereview-brief.md（S 共 <K> 键；目录：<out_dir.resolve()>）` 退 0。
  - 本任务内部结构（后续任务在其上补渲染）：
    - 模块常量 `CRITERIA_PATH: Path = Path(__file__).resolve().parents[2] / "references" / "review-criteria.md"`。
    - `@dataclass class _Material`：字段 `request: PrepRereviewRequest`、`out_dir: Path`、`findings_path: Path`、`fix_notes_path: Path`、`criteria_path: Path`、`diff_result: dict[str, Any]`、`scope: tuple[str, ...]`、`old_docs: loader.Docs`、`new_docs: loader.Docs`、`old_index: _Index`、`new_index: _Index`、`basis_paths: tuple[Path, ...]`、`source_paths: tuple[Path, ...]`、`user_summary_path: Optional[Path]`（路径均为 `.resolve()` 结果）。
    - `@dataclass class _Index`：`ids: set[str]`（合法内建完整编号且在当前/基线 docs 中实际存在的 id）、`raw_by_id: dict[str, dict[str, Any]]`（同 id 先出现者为准）、`models`、`tcovs`、`cases`、`procedures`、`data_items`、`environment_items`、`user_decs`、`model_decs`、`coverage_map`（原始声明顺序列表，畸形值跳过）。
    - 私有辅助：`_read_text(path: Path) -> str`（不存在/目录/非 UTF-8/读不了 → `loader.InputError`，文案 `读不了文件：<path>（读不到或不是 UTF-8）`）；`_check_criteria(text: str) -> None`（按设计第 4 步逐行检查，缺/重复抛 `判据文件不可用：<原因>`）；`_valid_id_re() -> re.Pattern`（由 `vocab.BUILTIN_PREFIXES` 派生 `^(?:TM|TCOV|TC|TP|DATA|ENV|DEC)-[1-9]\d*$`，不写死前缀字面量）；`_ids_in_text(text: str) -> set[str]`（对每个前缀用 `loader.ref_numbers` 展开并拼成编号，再按 `_valid_id_re` 过滤）；`_index_docs(docs: loader.Docs) -> _Index`；`_direct_impact(index_old, index_new, diff_result) -> set[str]`（`Imp` 七类，设计「`S` 计算」第 2 步）；`_one_hop(index_old, index_new, diff_result, finding_ids) -> set[str]`（设计第 3 步）；`_compute_scope(index_new, diff_result, finding_ids) -> list[str]`（汇总第 4 步并按前缀顺序 + 数字升序排序，内部调前两者）；`_trigger_reasons(diff_result, scope, index_new) -> list[str]`（设计三触发器固定顺序）；`_render_brief(material: _Material) -> str`、`_write_text_atomic(path: Path, text: str) -> None`。
    - 本任务的 brief 骨架：`# 复审 brief`（`vocab.REREVIEW_TITLE`）后依次输出固定标题 `vocab.REREVIEW_CRITERIA_SECTION`、`vocab.REREVIEW_PATHS_SECTION`、`vocab.BRIEF_KEYS_HEADING`、`vocab.REREVIEW_DIFF_SECTION`、`vocab.REREVIEW_CONTEXT_SECTION`、`vocab.REREVIEW_SCOPE_SECTION`；其中 `## reconcile 应审键清单` 写真实 `S`（空写 `vocab.EMPTY_LIST_MARK`），其余五节本任务先写 `（无）` 占位，Task 4～6 替换。全文 `report.safe_text` 并保证末尾一个 `\n`。
    - 本任务的 `cmd_prep_rereview` 在 `loader.InputError` 下捕获并打印退 2；`OSError` 仅包住两处写文件；其余异常上抛。

- [ ] **Step 1: 写失败测试**

  新建 `test_rereview.py`，顶部 `sys.path` 与 `from tcd import diff, loader, rereview, review, vocab`。公共辅助（本文件自备，不复用 `test_check_docs.minimal_docs`，避免跨测试文件导入）：

  ```python
  def git(repo, *args, input_bytes=None):
      return subprocess.run(
          ["git", "-C", str(repo), *args],
          input=input_bytes, check=True, capture_output=True,
      )

  def make_repo(tmp: Path, base_files: dict, head_files: dict):
      # 建 repo，写 base_files 到 repo/（或 repo/"prod"）、提交得 base；
      # 写 head_files、提交得 head；返回 (repo, base_sha)
  def make_out(tmp: Path) -> Path:
      # out/rules.txt 写 "--rules 占位\n"；out/findings.md 写 "无\n"；out/fix-notes.md 写 "无\n"
  def write_docs(root: Path, files: dict) -> None: ...
  def base_files() -> dict: ...
  def run_rereview(request) -> tuple[int, str]:  # redirect_stdout 捕获
  ```

  夹具说明：`base_files()` 给出六份最小对象；可只含所需数组（`TM-1` 状态转移 `states/events/transitions`；`TCOV-1` 带 `trace_refs`；`TC-1`、`TC-2`；`TP-1` 带 `ordered_tc_refs`；`DATA-1`；`ENV-1`；`user_decisions [DEC-1]`；`model_decisions []`；`coverage_map` 行；`common_preconditions`；`model_trace`）。每个用例按需改字段。

  `S` 与触发器测试用例（均经 `cmd_prep_rereview` 走端到端，除另有说明）：
  - `test_input_validation_errors_exit_2`：逐项构造并断言退 2、stdout 含 `prep-rereview 输入错误：`、`out` 中无 `diff.json`/新 `rereview-brief.md`：缺 `rules.txt`（提示含 `rules.txt`）；`out == root` 与 `out` 位于 `root` 下（`root / "out"`）；`basis=()`；`basis` 指向目录；`basis` 指向不存在文件；`sources` 指向不存在路径；`user_summary` 不存在；`findings` 指向不存在文件（默认 `out/findings.md` 删掉）；`fix_notes` 默认文件删掉；`findings` 写非法 UTF-8 字节；`root` 不存在；`root` 不是 git 仓库（读 base 时失败）；`base="no-such"`；基线提交里某 JSON 非法 JSON（先提交一个坏 JSON 再提交修复版为 HEAD）；HEAD 某 JSON 顶层是数组；`--out` 目录不存在但父级是文件（创建失败）。预先放 `out/rereview-brief.md` 内容 `旧内容\n`，各失败后字节不变。
  - `test_criteria_check`：直接调 `rereview._check_criteria`：真实判据全文（`CRITERIA_PATH.read_text(encoding="utf-8")`）不抛；删掉 `## 判据组 3：` 开头整节 → `loader.InputError` 含 `判据文件不可用`；把 `## 总则` 复制一份 → `InputError`；删掉 `## 复审判据与报告格式` → `InputError`；给 `## 判据组 10：` 不视为组 1。
  - `test_findings_ids_parsing`：当前 TC 含 `TC-1`、`TC-2`、`TC-3`、`TC-5`、`TC-50`，其他类型无引用；`findings.md` 写 `TC-1 至 TC-3；TC-5；另见 BAD-1`。第一轮 `S == ["TC-1", "TC-2", "TC-3", "TC-5"]`（`TC-5` 不误配 `TC-50`，`BAD-1` 忽略）；第二轮 findings 只写 `TC-50` → `S == ["TC-50"]`（显式点名完整编号能入 `S`）；第三轮让 `TC-2` 不在当前（从当前删掉）而 findings 含 `TC-1 至 TC-3` → `S == ["TC-1", "TC-3"]`（当前集合交集过滤）。
  - `test_scope_sources_changed_ids_and_deleted_filter`：新增 `TC-3`、修改 `TC-1` 的 `goal`、删除 `TC-2`；另让 `coverage_map` 的 `TCOV-1` 行 `tc_refs` 从 `["TC-1", "TC-2"]` 改为 `["TC-1", "TC-3"]`（`cov_changed_tcs` 含 TC-1、TC-3，已删 TC-2 不算）；改 `DATA-1.reset_requirement`（`changed_ids` 含 `DATA-1`，且不触发模型形态或阈值）。`findings.md` 为空。断言 `S` 含 `TC-1`、`TC-3`、`DATA-1`，不含 `TC-2`；`S` 排序按 `vocab.BUILTIN_PREFIXES` 顺序（`TC` 在 `DATA` 前）再数字升序；`S` 为空夹具（无改动、空 findings）时清单段只有 `（无）` 且退 0。
  - `test_imp_data_env`：当前与基线 `DATA-1` 变化：当前 `TC-1.data_refs=["DATA-1"]`；两版 `TP-1` 均为 `data_refs=["DATA-1"]`、`ordered_tc_refs=["TC-2","TC-3"]`；两版 `TP-2` 均为 `data_refs=["DATA-1"]`、`ordered_tc_refs=["TC-4"]`（两个 TP 两版完全一致，不产生 `changed_TP`，确保 `TC-2`～`TC-4` 只由 `changed_DATA` 的扇出带入；`TC-1` 自身两版一致，只由当前 TC `data_refs` 带入）。断言 `Imp` 带入 `TC-1`、`TC-2`、`TC-3`、`TC-4`。`ENV-1` 同法用两版一致的两个 TP（`env_refs=["ENV-1"]`）与当前 TC `env_refs` 覆盖。
  - `test_imp_tc_runtime_and_no_transitive`：基线/当前 `cases`：`TC-1` 改 `input`；`TC-2.pre_tc_refs=["TC-1"]`（两边）；`TC-3.pre_tc_refs=["TC-2"]`（两边）；当前 `TP-1.ordered_tc_refs=["TC-1","TC-4","TC-5"]`、基线 `TP-1.ordered_tc_refs=["TC-1","TC-6"]`；当前与基线 `TP-2.ordered_tc_refs=["TC-4","TC-8"]`（`TC-8` 排在 `TC-4` 后，不得因 `TC-4` 被 `Imp` 拉入而进 `S`）；`TC-7.pre_tc_refs=["TC-4"]`（两边，同样不得进 `S`）。断言 `S` 含 `TC-1`、`TC-2`、`TC-3`、`TC-4`、`TC-5`、`TC-6`，不含 `TC-7`、`TC-8`。第二轮换轻夹具：只有 `TC-1`（`expected` 变化）与 `TC-2.pre_tc_refs=["TC-1"]`、`TP-1.ordered_tc_refs=["TC-1","TC-3"]`（两版相同）→ `S == ["TC-1"]`（仅 `expected`/`goal` 变化不传导，也不因 TP 顺序带入 `TC-3`）。第三轮删除 `TC-9`（基线 `TC-9.pre_tc_refs=["TC-1"]`、当前无 `TC-9`）→ `TC-9` 不进 `S`。
  - `test_imp_tcov_tm_tp_dec`：`TCOV-1` 改 `goal`、当前与基线 `coverage_map` 中 `TCOV-1` 行 `tc_refs` 并集含 `TC-1`、`TC-2` → 两者进 `S`；`TM-1` 改 `goal`、当前某 `TCOV-9.trace_refs=[{"tm_ref":"TM-1","element_ids":["T1"]}]`、其 `coverage_map` 行引用 `TC-3` → `TC-3` 进 `S`；`TP-1` 改 `startup`，当前 `ordered_tc_refs=["TC-4"]`、基线 `["TC-5"]` → `TC-4`、`TC-5` 进 `S`；`DEC-1` 改 `rationale` 为 `见 TC-6 至 TC-7` → `TC-6`、`TC-7` 进 `S`。各轮只改一项，其余保持不变以确认来源单一。
  - `test_one_hop_tp_tc_dec`：
    - findings 写 `TP-1`，当前 `TP-1.ordered_tc_refs=["TC-1","TC-2"]` → `S` 含 `TC-1`、`TC-2` 与 `TP-1`；
    - findings 写 `TC-3`，当前 `TP-1.ordered_tc_refs=["TC-2","TC-3","TC-4"]`、`TP-2.ordered_tc_refs=["TC-5","TC-3"]`、`TP-3.ordered_tc_refs=["TC-3"]` → `S` 含 `TC-2`、`TC-4`、`TC-5`（边界只取存在侧）；`TC-3` 相邻的 `TC-2`/`TC-4` 不再向外扩散；
    - findings 写 `TC-3` 但当前 TP 无该 TC → 不产生相邻；
    - findings 写 `DEC-1`：当前 `DEC-1.decision="订正 DEC-2：..."`（订正目标 DEC-2），`DEC-3.decision="撤销 DEC-1：..."`（以 DEC-1 为目标），`DEC-1.rationale="参见 DEC-4"`，`DEC-4.rationale="参见 DEC-5"` → `S` 含 `DEC-2`、`DEC-3`、`DEC-4`，不含 `DEC-5`（不递归两跳），并含 `DEC-1` 自身；无订正关系的 `DEC-9` 不进。
  - `test_trigger_preconditions_and_model_form`：三组独立用例，另加组合用例：
    - 仅 `common_preconditions` 变化 → 退 3，原因恰为 `["common_preconditions 发生变化"]`；
    - `TM-1` 的 `model_form` 从 `状态转移` 改 `判定表` 并同步换模型字段（或仅在轻夹具中改 `model_form` 值，不动其他字段；`S` 无 TC 可避免阈值）→ 原因 `模型形态发生变化：TM-1（状态转移 → 判定表）`；
    - 新增 `TM-2`（带 `"model_form": "组合"`）→ `模型形态发生变化：TM-2（新增，model_form=组合）`；删除 `TM-3`（原 `"model_form": "边界值"`）→ `模型形态发生变化：TM-3（删除，原 model_form=边界值）`；仅在已有 `TM-4` 改 `goal` → 不触发（未命中退 0）；
    - 组合用例：`TM-3`、`TM-1` 改 `model_form` 且 `common_preconditions` 变化且阈值命中 → stdout 原因顺序先 `common_preconditions 发生变化`，再 `TM-1`、`TM-3` 按编号升序，最后阈值行。
  - `test_trigger_threshold_boundaries`：`base_files()` 只含 N 个 TC（`TC-1`…`TC-N`），基线提交后改一个与 TC 无关的字段（或空改动）不引入其他 `S` 来源；`findings.md` 依次列编号：
    - `N=8`：列 `TC-1`、`TC-2` → 退 0；列 `TC-1`、`TC-2`、`TC-3` → 退 3，原因含 `波及 TC 条数 3 超过降级阈值 2（min(20, ceil(0.25 × 当前 TC 总数 8))）`；
    - `N=100`：列 20 条 → 退 0；列 21 条 → 退 3，原因含 `波及 TC 条数 21 超过降级阈值 20（min(20, ceil(0.25 × 当前 TC 总数 100))）`。
    - 确认 findings 列出的 TC 不带 TP（`procedures` 为空列表），避免一跳把邻居带入改变 `S_TC`。
  - `test_reroute_output_and_brief_preserved`：预放 `out/rereview-brief.md` 内容 `旧 brief 正文\n`；触发 `common_preconditions` 变化；调 `cmd_prep_rereview` 退 3；brief 字节不变；`out/diff.json` 存在且 `json.loads` 等于 `diff.compute(root, base, "HEAD")`；stdout 行依次以 `reroute_to_full: true`、`命中原因：` 开头，随后每条 `- <原因>`，不含 `已生成复审材料`。
  - `test_success_writes_diff_and_brief_and_reconcile`：未命中（只改 `TC-1.goal`，夹具 `procedures` 为空或 `TP` 的 `ordered_tc_refs` 不含 `TC-1`，确保一跳不加入邻居）；退 0，stdout 含 `已生成复审材料：diff.json、rereview-brief.md（S 共 1 键；目录：<out.resolve()>）`；`diff.json` 等于 `diff.compute(root, base, "HEAD")` 且 `head_rev=="HEAD"`；brief 含 `vocab.REREVIEW_TITLE` 与六个固定章节标题，`## reconcile 应审键清单` 段行列表 == `["TC-1"]`。写 `out/report-rereview.md` 文本 `判据核对通过\n\n## 已核对条目\nTC-1\n`，调 `review.cmd_reconcile(out, brief=out / "rereview-brief.md", report_path=out / "report-rereview.md")` 退 0；把已核对改为空 → 退 1；加 `TC-2` → 退 1；`S` 为空夹具时清单写 `（无）`、空报告退 0。
  - `test_write_failure_exit_2`：未命中夹具；把 `out/rereview-brief.md` 建成目录 → 退 2，stdout 含 `写不了复审材料：`，`diff.json` 已写出，无残留 `.tcd-` 临时文件；另把 `out/diff.json` 建成目录 → 退 2，stdout 含 `写不了复审材料：` 且 brief 未创建。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_rereview.py`
  Expected: FAIL（`ModuleNotFoundError: tcd.rereview`）

- [ ] **Step 3: 实现 `rereview.py` 的 Task 3 部分**

  按设计顺序实现校验、读判据、`diff.compute` 与两版快照、`finding_ids`、`S`、触发器、`diff.json` 与 brief 骨架写出、stdout 分支。注意：`_direct_impact` 只从 `changed_*` 列表与 `coverage_map`/`model_trace` 推来的 `changed_TM`/`changed_TCOV` 出发，不在 `Imp` 集合上再扩散；`changed_TC` 只对 `deleted` 或 `input/preconditions/pre_tc_refs/data_refs/env_refs` 字段变化者传导；`one_hop` 的 DEC 订正关系只基于当前 DEC 的 `decision` 前缀匹配 `vocab.DEC_CORRECTION_RE`/`vocab.DEC_REVOKE_RE`，目标用 `vocab.PREFIX_DEC + 数字` 拼出，不写死前缀；阈值 `math.ceil(vocab.REROUTE_TC_RATIO * n_tc)` 后 `min(vocab.REROUTE_TC_LIMIT, ...)`，原因行里的 `20`、`0.25` 用常量值格式化（`0.25` 直接 `str` 或 `format(..., "g")` 得到 `0.25`）；`TM` 原因只对 `changed_fields` 含 `model_form` 的 `TM` 生成；写 `diff.json` 用 `report.write_json`，写 brief 用 `_write_text_atomic`（同目录 `tempfile.mkstemp(prefix=".tcd-", suffix=".tmp")` + `os.replace`，异常清理临时文件后重抛 `OSError`）。不写宽泛 `except Exception`。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_rereview.py`、`python tests/test-case-design/test_diff.py`
  Expected: PASS

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/rereview.py tests/test-case-design/test_rereview.py
  git commit --no-verify -m "feat(test-case-design): 实现复审范围 S、降级触发器与 diff.json 写出"
  ```

---

### Task 4: 复审 brief 的判据说明、材料路径与 `changed_fields` 差异表

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/rereview.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_rereview.py`

**Interfaces:**
- Consumes: Task 3 的 `_Material`、`_render_brief`、`vocab` 固定标题与 `REPORT_REREVIEW_MD`、`REREVIEW_CRITERIA_HEADING`、`EMPTY_LIST_MARK`、`RULES_TXT`、`DIFF_JSON`；`loader.SIX_FILES`、`loader.FILE_*`。
- Produces:
  - `_render_criteria_section(material: _Material) -> list[str]`：按设计「`rereview-brief.md`」第 2 项输出 `## 判据读取说明` 全部要点：判据文件绝对路径；必读 `## 总则`、`## 判据组 1` 至 `## 判据组 8`、`## 复审判据与报告格式`，写明 `## 整体审查判据` 不适用；复审范围是 `S` 内每个对象、1～8 组全部适用判据、机械项一律不查不报；`S` 由脚本机械算出、旧 `TC` 不进 `S` 与 `## 已核对条目`；报告写到 `<out>/report-rereview.md`（标注唯一允许写的文件）与四段结构 `## 上轮不符合项复核`、`## 新引入问题与波及核对不符合项`、`## 范围外观察`、`## 已核对条目`，写明已核对段每行一个 `S` 内完整编号且须覆盖 `S` 全集；`R.1-口径` 用法（报在本轮改动 TC 上、`关联条目` 写对照旧 TC）；工具硬边界（只读六个 JSON、依据文件、brief 给定材料、`review-criteria.md`、源码路径与报告路径；不改六个 JSON 与 git 状态；不派子代理；不执行被测程序；不运行临时脚本验证被测行为；只写自己的报告文件）。
  - `_render_paths_section(material: _Material) -> list[str]`：按设计第 3 项顺序输出 `## 材料绝对路径`，每行 `- <标签>：<值>`：六个 JSON（`new_docs.root` 下的绝对路径，按 `loader.SIX_FILES` 顺序）→ 判据文件绝对路径 → findings 实际绝对路径 → fix-notes 实际绝对路径 → `<out>/diff.json` → `<out>/rules.txt` → 每个 `--basis` 绝对路径（按传入顺序）→ `--src` 绝对路径（按传入顺序）或 `未提供源码路径，对照测试依据审，不因未查源码报不符合` → `--user-summary` 绝对路径或 `未提供用户输入摘要` → `<out>/report-rereview.md`（标为唯一可写文件）。
  - `_render_diff_section(material: _Material) -> list[str]`：按设计第 5 项输出 `## changed_fields 差异表` 与三个 `###` 子小节：
    - `### 条目字段变化`：表头 `| 条目 | 变更 | 字段 | 旧值 | 新值 |`；按 `changed_ids` 顺序；状态由 `series` 三列表判定 `新增`/`删除`/`修改`；字段按字典序遍历 `changed_fields[id]`；值渲染为单行 JSON（`json.dumps(value, ensure_ascii=False, separators=(",", ":"))`，字符串带引号；`None` 写 `（无）`）；表格单元中 `|` 替换为 `\|`；无任何变化写 `（无）`。
    - `### coverage_map 变化`：表头 `| tcov | 旧 tc_refs | 新 tc_refs | 并集 |`；按 `coverage_map.changed_rows` 顺序；`null` 或空列表写 `（无）`；非空列表用 `、` 连接；无行写 `（无）`。
    - `### 顶层字段变化`：固定两行开头 `common_preconditions：有变化` 或 `common_preconditions：无变化`（有变化时随后给旧值与新值原文，代码块）与 `model_trace：有变化` 或 `model_trace：无变化`（有变化时列出 `changed_tm_refs`，空写 `（无）`）。
  - `_render_brief` 调用上述三段替换对应占位。

- [ ] **Step 1: 写失败测试**

  在 `test_rereview.py` 追加 `BriefStaticSectionsTests`：
  - `test_brief_criteria_and_paths_sections`：未命中夹具（改 `TC-1.goal`），`src` 未给、`user_summary` 未给；调 `cmd_prep_rereview` 退 0，读 brief：
    - 判据段含 `str(rereview.CRITERIA_PATH.resolve())`、`## 总则`、`## 判据组 1`、`## 判据组 8`、`## 复审判据与报告格式`、`## 整体审查判据`、`## 上轮不符合项复核`、`## 新引入问题与波及核对不符合项`、`## 范围外观察`、`## 已核对条目`、`R.1-口径`、`不派子代理`、`不执行被测程序`、`唯一允许写`、`str((out / "report-rereview.md").resolve())`；
    - 路径段含六个 JSON 绝对路径（按 `loader.SIX_FILES` 顺序出现）、`review-criteria.md` 绝对路径、findings/fix-notes 实际路径、`diff.json`、`rules.txt`、basis 文件绝对路径、`未提供源码路径，对照测试依据审，不因未查源码报不符合`、`未提供用户输入摘要`、`report-rereview.md`；断言这些路径均为 `resolve()` 后的字符串。
    - 再传 `sources=(src_dir,)`、`user_summary=summary_file`；断言两段未提供说明不再出现，两个绝对路径出现。
  - `test_diff_section_tables_and_escape`：构造 diff 夹具：新增 `TC-9`（含字段 `input` 值 `"a|b"`、`goal`）、删除 `TC-8`、修改 `TC-1`（`input`、`expected`）；`coverage_map.changed_rows` 一条 `before=None, after=["TC-1"], union=["TC-1"]`，一条 `before=["TC-2"], after=None, union=["TC-2"]`；`common_preconditions` 有变化，`model_trace.changed=True` 且 `changed_tm_refs=["TM-1"]`。读 brief 对应段并断言：
    - 含表头 `| 条目 | 变更 | 字段 | 旧值 | 新值 |` 与 `| tcov | 旧 tc_refs | 新 tc_refs | 并集 |`；
    - 新增行含 `TC-9`、`新增`、`a\|b`（原文 `a|b` 不在表格行中未转义出现）；删除行含 `TC-8`、`删除`、`（无）`；修改行字段按字典序 `expected` 在 `input` 前；字符串值带双引号；
    - coverage 行 `（无）` 表示缺侧，列表用 `、` 连接；
    - 顶层含 `common_preconditions：有变化` 与新旧原文、`model_trace：有变化` 与 `TM-1`；
    - 无变化的 diff（同 `base_docs()` 提交两次）时：条目字段变化与 coverage_map 变化两小节各写 `（无）`，顶层两行分别为 `common_preconditions：无变化`、`model_trace：无变化`。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_rereview.py`
  Expected: FAIL（三节仍为占位 `（无）`，判据段缺路径与要点）

- [ ] **Step 3: 实现三个渲染段**

  在 `rereview.py` 增加三函数并在 `_render_brief` 按设计顺序调用；所有文本经 `report.safe_text`（可在 `_render_brief` 末尾统一做，保证单次）；表格单元转义只作用于表格行，不改变代码块原文；`_render_paths_section` 用 `Path.resolve()` 结果字符串，不用手工拼接。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_rereview.py`
  Expected: PASS

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/rereview.py tests/test-case-design/test_rereview.py
  git commit --no-verify -m "feat(test-case-design): 生成复审 brief 的判据说明、路径与差异表"
  ```

---

### Task 5: 跨条目上下文表与私有元素展开

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/rereview.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_rereview.py`

**Interfaces:**
- Consumes: Task 3 的 `_Material`、`_Index`、`_index_docs`；`loader.Docs`、`loader.ref_numbers`、`loader.Entry`；`vocab.BUILTIN_PREFIXES`、`vocab.PREFIX_*`、`vocab.MODEL_FORMS`、`vocab.BOUNDARY_BINARY`、`vocab.BOUNDARY_TERTIARY`、`vocab.TREE_ROOT_ID`、`vocab.COMBO_PAIR_SEP`；设计「`rereview-brief.md`」第 6 项与「上下文与展开规则」，5-4 设计「模型元素展开函数（共享）」。
- Produces:
  - `_expand_element(model: Any, element_id: str) -> str`、`_expand_tcov(index: _Index, tcov: Any) -> list[str]`：按 5-4 设计同规则私有实现（`model_form` 与 `variant` 分支：组合取 `strength`、分类树取 `variant`、状态转移取合法 `variant`、其余要求 `variant == ""`；边界点值用 `Decimal(str(x))` 计算；场景角色与步骤；`target_value` 有值时列出；`_tree_path`、`_boundary_points` 为私有辅助）。不导入 `prepare`。
  - `_pre_closure(cases: list[Any], tc_id: str) -> list[str]`：以当前 `cases[]` 的 `pre_tc_refs` 为边广度优先，不含自身、防环、结果按 TC 数字升序。
  - `_render_context_section(material: _Material) -> list[str]`：按设计第 6 项输出 `## 跨条目上下文表`：`S` 为空写 `（无）`；按 `S` 排序逐条 `### <id>`，先 `json.dumps(raw, ensure_ascii=False, indent=2)` 代码块（找不到写 `（未找到）`），再按类型输出设计表内全部直接关联（`TC`/`TCOV`/`TP`/`DATA`/`ENV`/`TM`/`DEC` 各自条目；空写 `（无）`；引用对象找不到写 `（未找到）`）；摘要压缩连续空白但不改字，完整对象保留原文；代码块围栏长度大于内容中连续反引号最大长度（至少 3 个反引号）；DEC 关联用 `loader.ref_numbers(text, "TC-")` 判断提及；`pre_tc_refs` 闭包摘要取每个前置当前 `goal`/`preconditions`/`input`/`expected`。
  - `_render_brief` 调用该段替换占位。

- [ ] **Step 1: 写失败测试**

  在 `test_rereview.py` 追加 `ContextSectionTests`：
  - `test_context_tc_block`：夹具含 `TC-1` 引用 `DATA-1`、`ENV-1`；`TC-1.pre_tc_refs=["TC-2"]`、`TC-2.pre_tc_refs=["TC-3"]`、`TC-3.pre_tc_refs=["TC-2"]`（环）；当前 `TCOV-1` 覆盖 `TC-1`；`TP-1.ordered_tc_refs=["TC-1"]`、`TP-2.ordered_tc_refs=["TC-2","TC-1"]`；`DEC-1.decision="约定 TC-1 的输入"`，`DEC-9.decision="约定 TC-10 的输入"`；改 `TC-1.goal` 使 `S` 含 `TC-1`，并把 `TC-2`、`TC-3`、`DATA-1`、`ENV-1`、`TCOV-1`、`TP-1`、`TP-2`、`DEC-9` 经 findings 点名入 `S`（或只断言 `TC-1` 块内上下文，不必让被引用项自身入 `S`）。断言 `### TC-1` 块含：
    - `TC-1` 完整原文 JSON 代码块（`"id": "TC-1"` 与全部字段）；
    - `DATA-1` 完整对象、`ENV-1` 完整对象；
    - 闭包摘要含 `TC-2：` 与 `TC-3：` 各一行 `goal=…；preconditions=…；input=…；expected=…`（压缩空白），不重复 `TC-2`（防环）；
    - 覆盖的 `TCOV-1` 对象与元素展开（状态转移 `from=…`/`event=…`/`to=…`）；
    - `TP-1`、`TP-2` 完整对象与位次（`TP-2` 中 `TC-1` 位次为 2）；
    - `DEC-1` 摘录（`DEC-1｜…`），不含 `DEC-9`（`TC-10` 不误配 `TC-1`）。
  - `test_context_other_types`：夹具为每种类型（`TCOV-1`、`TP-1`、`DATA-1`、`ENV-1`、`TM-1`、`DEC-1`）准备一条直接引用关系；经 findings 点名让各类型进 `S`（或直接构造 `_Material` 调 `_render_context_section`；测试允许直接调私有渲染函数并对 `S` 临时给全套编号，但 `_Material` 字段名须与 Task 3 接口一致）。断言各块内容：
    - `TCOV-1`：`trace_refs` 逐 `tm_ref` 与 `element_ids` 展开；`coverage_map` 中覆盖它的当前 TC 摘要；
    - `TP-1`：下辖 TC 摘要按 `ordered_tc_refs` 顺序；引用的 `DATA`/`ENV` 完整对象；
    - `DATA-1`、`ENV-1`：引用它的 TC 摘要与 TP 编号；
    - `TM-1`：当前 `trace_refs` 含 `TM-1` 的 TCOV 完整对象与展开；
    - `DEC-1`：订正链直接相邻（它订正的目标与订正它的当前 DEC）与文本提及的当前 DEC 列表（`DEC-n｜decision`）。
  - `test_context_missing_refs_and_non_bmp`：`TC-1` 引用不存在的 `DATA-99`、`ENV-99`，无覆盖 TCOV、无宿主 TP、无相关 DEC → 对应处写 `（未找到）` 或 `（无）`，不抛异常；某 TC 字段含 `chr(0x1F600)` 时 brief 含 `<U+1F600>` 且不含原字符；`S` 为空时上下文节写 `（无）`。
  - `test_element_expansions`：直接调 `_expand_element` 与 `_expand_tcov`（用最小 `_Index` 或由 `_index_docs` 构造）逐形态断言关键子串：
    - 状态转移[全状态]：`状态「待支付」`；状态转移[单迁移]（或按 5-4 合法 variant）：`from=待支付`、`event=支付`、`to=已支付`；
    - 判定表：`条件[`、`动作[` 与不可行行的 `infeasible_reason=`；
    - 分类树：`ROOT(` 与叶节点名；
    - 等价类：类字段与 `kind`；
    - 组合：`A=x`；
    - 边界值（三值边界，`min=0.1,max=0.3,step=0.1`）：`0.2` 等点值且不含 `0.30000000000000004`、`0.10000000000000001`；
    - 场景：`actor` 与 `action` 文本；
    - `_expand_tcov` 对带 `target_value` 的 TCOV 输出目标值。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_rereview.py`
  Expected: FAIL（上下文节仍为占位 `（无）`，`_expand_element` 不存在）

- [ ] **Step 3: 实现展开与上下文渲染**

  对照 `prepare.py` 中 5-4 的展开函数只读理解口径后独立实现（不复制模块、不导入）；`_render_context_section` 以 `material.new_docs` 与 `material.new_docs.all_entries` 取原文，`_Index` 用于 `coverage_map`/`trace_refs` 等索引；所有原文代码块保持原字不压缩，摘要行把 `\s+` 压成单空格并去首尾空白；找不到引用不抛异常。围栏辅助 `_fence(text)` 至少 3 个反引号且长度大于内容最长连续反引号数（建议 3 或更长），语言标记无要求；所有文本最终经 `report.safe_text`。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_rereview.py`
  Expected: PASS

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/rereview.py tests/test-case-design/test_rereview.py
  git commit --no-verify -m "feat(test-case-design): 生成复审 brief 的跨条目上下文表"
  ```

---

### Task 6: 改动锚点口径对照附表

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/rereview.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_rereview.py`

**Interfaces:**
- Consumes: Task 3 的 `_Material`、`_Index`；Task 5 的 `_expand_tcov`（TM 关联若需要）；`vocab.REREVIEW_SCOPE_NOTE`、`vocab.LITERAL_PATTERNS`、`vocab.PREFIX_TC`、`vocab.PREFIX_TM`、`vocab.PREFIX_TCOV`、`vocab.BUILTIN_PREFIXES`；设计「`改动锚点口径对照附表生成`」与输入输出契约第 7 项。
- Produces:
  - `@dataclass(frozen=True) class _TcFeatures`（或等价只读结构）：`tc_id: str`、`command: str`、`flags: tuple[str, ...]`、`data_refs: tuple[str, ...]`、`exit_codes: tuple[str, ...]`、`error_codes: tuple[str, ...]`、`literals: tuple[str, ...]`、`tm_ids: tuple[str, ...]`。
  - `_tc_features(index: _Index, tc: Any) -> _TcFeatures`：按设计提取七项特征：`命令主词` 取 `input` 压缩连续空白后第一个匹配 `^[A-Za-z][A-Za-z0-9_.-]*$` 的空白分隔词（无写空串，渲染 `（无）`）；`旗标` 用正则 `(?:^|\s)--?[A-Za-z][\w-]*` 提取、去首尾空白、去重按原文排序；`data_refs` 去重保序（只取字符串）；`退出码` 从 `expected` 按 `退出码[为是]?\s*(\d+)`、`exit(?:\s+code)?\s*[=:]?\s*(\d+)`、`exit\s+(\d+)` 按出现顺序去重；`错误码` 从 `expected` 按 `\b[A-Z][A-Z0-9_]{2,}\b` 提取去重保序；`引号字面量` 从 `expected` 按 `vocab.LITERAL_PATTERNS` 提取并去首尾定界符、去重保序；`所属 TM` 由当前 `coverage_map` 覆盖该 TC 的 TCOV 的 `trace_refs[].tm_ref` 字符串并集按 `TM` 编号升序。
  - `_scope_basis(index: _Index, diff_result: dict[str, Any]) -> list[str]`：当前 `TC` 中 `changed_fields.get(id, {})` 含 `"input"` 或 `"expected"`，或 id 在 `cov_changed_tcs` 的编号，按数字升序；不含已删除 TC。
  - `_match_reasons(base: _TcFeatures, other: _TcFeatures) -> list[str]`：按 ① `data_refs` 交集、② 双方旗标均非空且交集、③ 共同 `TM` 且双方 `退出码 ∪ 错误码` 交集 的固定顺序逐条判定，命中几条就返回几条原因字符串（无命中返回空列表）；原因文本固定为：`data_refs 交集：<取基准 data_refs 顺序中的双方共有者，去重，用 、 连接>`；`旗标交集：<取基准 flags 顺序中的双方共有者，用 、 连接>`（flags 已排序）；`同 TM=<双方共同 TM 中编号最小者> 且代码交集：<退出码交集按数字升序在前、错误码交集按字典序在后，去重，用 、 连接>`。多条原因在渲染时用 `；` 连接写在同一对照 TC 的条目下。
  - `_render_scope_section(material: _Material) -> list[str]`：先原样输出 `vocab.REREVIEW_SCOPE_NOTE`，无基准写 `（无）`；基准升序逐块 `### <TC-id>`：先列该基准七项特征（列表用 `、` 连接，空写 `（无）`），再按 `TC` 数字升序遍历全库当前 `TC`（排除自身），命中者按设计写命中特征与 `id`/`input`/`preconditions`/`expected` 原文代码块（不改字）；无命中写 `（无）`。附表结果不回写 `S`。特征表在函数内用 `material.new_index` 临时建立并传给 `_tc_features`。
  - `_render_brief` 调用该段替换占位。

- [ ] **Step 1: 写失败测试**

  在 `test_rereview.py` 追加 `ScopeSectionTests`：
  - `test_scope_basis_and_features`：夹具当前 TC：`TC-1` 改 `input` 为 `run-pay --dry-run --user=alice`、`expected` 为 `退出码 0 错误码 E_AUTH 标记 \`RESET-OK\``，`data_refs=["DATA-1"]`；`TC-2` 改 `expected`；`TC-3` 仅因 `coverage_map` 行变化进入 `cov_changed_tcs`；`TC-4` 只改 `goal`（不进 `S` 也不作基准）；`TC-5` 未改；基线另有 `TC-6` 被删除（不在当前）。`coverage_map` 覆盖 `TC-1` 的 TCOV `trace_refs=[{"tm_ref":"TM-1","element_ids":["T1"]}]`，`TC-1` 在 `TP-1.ordered_tc_refs=["TC-1"]`。断言附表中基准块 `### TC-1`、`### TC-2`、`### TC-3` 出现，`### TC-4`、`### TC-5`、`### TC-6` 不出现；`### TC-1` 特征含 `run-pay`、`--dry-run`、`--user`、`DATA-1`、`0`、`E_AUTH`、`RESET-OK`、`TM-1`；`TC-2` 无引号字面量时该项写 `（无）`。
  - `test_scope_match_rules`：在上述夹具加未改旧 TC：`TC-10` 与 `TC-1` 共享 `data_refs=["DATA-1"]`；`TC-11` 与 `TC-1` 旗标交集 `--dry-run`（无共享 data_refs，无共同 TM）；`TC-12` 与 `TC-1` 同属 `TM-1`（同 TCOV 的 `trace_refs` 覆盖，或同 TCOV 的 `tc_refs` 含二者）且退出码同为 `0`（错误码不同、旗标为空、data_refs 不同）；`TC-13` 无任何共享特征。`findings.md` 为空。断言 `### TC-1` 块含 `TC-10` 与 `data_refs 交集：DATA-1`、`TC-11` 与 `旗标交集：--dry-run`、`TC-12` 与 `同 TM=TM-1 且代码交集：`，不含 `TC-13`；对照 TC 的原文代码块含 `TC-10` 的 `input`、`preconditions`、`expected` 原文（含换行与连续空格不被压缩）；`## reconcile 应审键清单` 段仍只含 `S`（不含 `TC-10`、`TC-11`、`TC-12`），stdout 摘要 `S 共` 键数不含对照 TC。
  - `test_scope_note_and_empty_and_non_bmp`：附表段开头含 `vocab.REREVIEW_SCOPE_NOTE` 原文；无基准夹具（只改 `TM-1.goal` 且 `coverage_map` 无变化，或空改动）附表在附注后写 `（无）`；对照 TC 的 `expected` 含 `chr(0x1F600)` 时 brief 含 `<U+1F600>` 且不含原字符；基准 TC 的 `input` 多行多空格时它自己的特征与对照原文代码块保持原字。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_rereview.py`
  Expected: FAIL（附表仍为占位 `（无）`）

- [ ] **Step 3: 实现附表**

  在 `rereview.py` 增加特征提取、基准集合、匹配与渲染；正则字面量可作模块私有常量，但编号前缀一律来自 `vocab.PREFIX_*`/`vocab.BUILTIN_PREFIXES`，引号字面量模式用 `vocab.LITERAL_PATTERNS`，不复制一套；匹配只读当前 `TC` 与索引，不修改 `S`、`scope` 或 `diff_result`。原文代码块用 Task 5 的围栏辅助。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_rereview.py`
  Expected: PASS

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/rereview.py tests/test-case-design/test_rereview.py
  git commit --no-verify -m "feat(test-case-design): 生成改动锚点口径对照附表"
  ```

---

### Task 7: `check_docs.py` 的 `diff` 与 `prep-rereview` 入口解析与分派

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/check_docs.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_check_docs.py`

**Interfaces:**
- Consumes: Task 2 的 `diff.cmd_diff`、Task 3 的 `rereview.PrepRereviewRequest`/`cmd_prep_rereview`、既有 `report` 退出码与 `_usage_error`、`tempfile`（不再新增使用）、`Path`。
- Produces:
  - `check_docs.py` 顶部 `from tcd import checks, diff, numbering, prepare, report, rereview, review, vocab`。
  - `_run_diff(rest: list[str]) -> int`：解析 `--base`（label `提交`）、`--head`（label `提交或工作区`）、`--out`（label `文件`），各自至多一次、后接非空值（值可为 `-` 开头）；未知 `-` 选项报 `不认识的参数：<token>`；位置参数多于一个报 `diff 需要恰好一个位置参数：<产出目录>。`；缺 `--base` 报 `diff 需要 --base <提交>。`；缺 `--out` 报 `diff 需要 --out <文件>。`；重复报 `<opt> 只能出现一次。`；缺值报 `<opt> 后面要跟一个<label>。`；空值报 `<opt> 不能是空串。`；缺位置参数报 `diff 需要恰好一个位置参数：<产出目录>。`。全部经 `_usage_error` 返回 2；成功调 `diff.cmd_diff(root, base, head, out)`。
  - `_run_prep_rereview(rest: list[str]) -> int`：标签 `--out`（临时材料目录）、`--base`（提交号）、`--basis`（依据文件路径）、`--src`（源码路径）、`--findings`（上轮不符合项文件路径）、`--fix-notes`（修复说明文件路径）、`--user-summary`（用户输入摘要文件路径）；`--basis`/`--src` 可重复，其余单值重复报错；缺值、空值、未知选项同既有风格报错；位置参数多于一个报 `prep-rereview 需要恰好一个位置参数：<产出目录>。`；缺位置参数同句；缺 `--base` 报 `prep-rereview 需要 --base <FIX_BASE>。`；缺 `--out` 报 `prep-rereview 需要 --out <临时材料目录>。`；无 `--basis` 报 `prep-rereview 至少需要一个 --basis <依据文件>。`。成功构造 `rereview.PrepRereviewRequest(root=root, out_dir=out, base=base, basis=tuple(basis), sources=tuple(sources), findings=findings, fix_notes=fix_notes, user_summary=user_summary)` 调 `rereview.cmd_prep_rereview`。入口不触碰文件系统。
  - `main` 增加 `if args[0] == "diff": return _run_diff(rest)` 与 `if args[0] == "prep-rereview": return _run_prep_rereview(rest)` 两个分支。

- [ ] **Step 1: 写失败测试**

  在 `test_check_docs.py` 追加（放在 `NewSubcommandEntryTests` 类内或新类 `DiffAndRereviewEntryTests`，复用 `run_main`、`minimal_docs`、`write_docs`）：
  - `test_diff_entry_usage_errors`：下列 argv 均退 2，stdout 含 `用法` 或具体原因：`["diff"]`、`["diff", str(tmp)]`、`["diff", str(tmp), "--base", "b"]`、`["diff", str(tmp), "--base", "b", "--out"]`、`["diff", "a", "b", "--base", "b", "--out", "o"]`、`["diff", str(tmp), "--base", "b", "--out", "o", "--base", "b2"]`、`["diff", str(tmp), "--base", "b", "--head", "h", "--head", "h2", "--out", "o"]`、`["diff", str(tmp), "--base", "", "--out", "o"]`、`["diff", str(tmp), "--base", "b", "--out", "o", "--bogus"]`；断言具体原因文案（如 `diff 需要 --base <提交>。`、`diff 需要 --out <文件>。`、`diff 需要恰好一个位置参数：<产出目录>。`、`不认识的参数：--bogus`）。
  - `test_prep_rereview_entry_usage_errors`：`["prep-rereview"]`、缺 `--out`、缺 `--base`、缺 `--basis`、`--basis` 后无值、`--basis ""`、`--out` 重复、`--findings` 重复、两个位置参数、未知选项 `--bogus`、`--src` 后无值 → 均退 2 且含具体原因（`prep-rereview 需要恰好一个位置参数：<产出目录>。`、`prep-rereview 需要 --base <FIX_BASE>。`、`prep-rereview 需要 --out <临时材料目录>。`、`prep-rereview 至少需要一个 --basis <依据文件>。`）。
  - `test_diff_entry_dispatch_and_dash_value`：`mock.patch.object(check_docs.diff, "cmd_diff", return_value=0)`；`run_main("diff", str(tmp), "--base", "-x", "--out", str(tmp / "o.json"))` 退 0，断言调用参数 `(Path(str(tmp)), "-x", None, Path(str(tmp / "o.json")))`；再加 `--head HEAD` 断言第三参为 `"HEAD"`。用 `mock` 返回 3 断言入口把返回值原样返回。
  - `test_prep_rereview_entry_dispatch`：`mock.patch.object(check_docs.rereview, "cmd_prep_rereview", return_value=3)`；只给必需参数时断言收到的 `PrepRereviewRequest` 等于 `rereview.PrepRereviewRequest(root=Path(root), out_dir=Path(out), base="abc123", basis=(Path(b1),), sources=(), findings=None, fix_notes=None, user_summary=None)`；给全 `--basis b1 --basis b2 --src s1 --src s2 --findings f --fix-notes n --user-summary u` 时断言各元组顺序与单值字段；返回 3 原样返回。
  - `test_diff_entry_real_smoke`：临时 `git init` 仓库写 `minimal_docs()` 六份并提交，`run_main("diff", str(root), "--base", base_sha, "--out", str(out_json))` 退 0，`json.loads` 后 `base_rev==base_sha`、`head_rev=="工作区"`；stdout 含 `已写出结构化差异：`。
  - 更新 `EntryUsageTests.test_no_args_and_unknown_commands_exit_2`（Task 1 已加 `diff`、`prep-rereview` 词）保持不变；`test_rules_command` 断言 `check_docs.USAGE.splitlines() == list(_rules._USAGE_LINES)` 继续成立。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_check_docs.py`
  Expected: FAIL（`diff`/`prep-rereview` 被当成默认检查，错误文案不符）

- [ ] **Step 3: 实现入口解析与分派**

  按设计「入口解析」与「错误表达」实现两段解析；参数值（含以 `-` 开头的值）一律按值接收，和 `_run_prep_review` 同规则；两个单值选项的重复判定用 `None` 哨兵，`--head` 缺省 `None`、`--out` 校验非空；`prep-rereview` 的 `--out`/`--base` 与 `--basis`/`--src` 判定同既有风格。`main` 两个分支放到 `prep-review` 等既有分支之后、`return _run_check(args)` 之前。不改既有子命令行为。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_check_docs.py`、`python tests/test-case-design/test_diff.py`、`python tests/test-case-design/test_rereview.py`、`python tests/test-case-design/test_checks_legacy.py`
  Expected: 全部 PASS；再跑 `tests/test-case-design/` 下除 `test_example.py` 的全部测试退出码 0（记录命令与结果）。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/check_docs.py tests/test-case-design/test_check_docs.py
  git commit --no-verify -m "feat(test-case-design): 接入 diff 与 prep-rereview 子命令入口"
  ```

---

### Task 8: 删除旧脚本、重写 `test_example.py`、同步基础测试与全量验证

**Files:**
- Delete: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/review_prep.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_example.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_tcd_foundation.py`
- Test: 全部 `tests/test-case-design/test_*.py`（不改其它测试文件）

**Interfaces:**
- Consumes: 既有 `check_docs.main`、`docs` 示例文件、`plugin/skills/test-case-design/numbering.json`、`loader.SIX_FILES`、`vocab.EXTRA_PREFIX_RE`、`vocab.BUILTIN_PREFIXES`、`vocab.EXTRA_SERIES_KEY`；`importlib`。
- Produces:
  - 重写 `test_example.py`：用 `unittest`（`if __name__ == "__main__": unittest.main()` 或等价，使 `python test_example.py` 通过退 0、失败退 1）。从 `references/文档示例.md` 每行寻找含 `（<文件名>）` 的二级标题，按 `loader.SIX_FILES` 六个文件名定位六节（每个文件名恰好出现一次、节范围到下一个 `## ` 标题前）；每节恰好一个 ```` ```json ```` 围栏块，解析为 JSON 对象；写六份 `<文件名>` 到 `tempfile.TemporaryDirectory()` 并复制技能目录 `numbering.json`；调 `check_docs.main([str(root)])`（捕获 stdout），断言退 0 且 stdout 含 `机械检查：0 个错误，0 个提示。`；断言临时目录只有六个 `.json` 与 `numbering.json`，不生成任何 `.md` 文件。`numbering.json` 校验：合法 JSON 对象、键只有 `extra_series`、值为字符串数组、每项满足 `vocab.EXTRA_PREFIX_RE`、无重复、不以 `vocab.BUILTIN_PREFIXES` 中任一项为前缀/值；技能自带文件 `extra_series == []`。不再实现旧版 `被测对象` 与环境名两项全局文字检查。
  - `test_tcd_foundation.py` 追加 `ModuleLayoutTests`：`importlib.import_module("tcd.diff")`、`tcd.rereview` 可导入；`SCRIPTS / "review_prep.py"` 不存在；`not hasattr(diff_module, "vocab")`（`diff` 未绑定 `vocab`）；`rereview` 模块未绑定 `prepare`/`checks`/`review`/`numbering`（`not hasattr` 各名）。

- [ ] **Step 1: 写失败测试**

  重写 `test_example.py` 并按 `Interfaces` 写两个测试类（`ExampleTests`：`test_example_docs_pass_check_docs`、`test_numbering_config_schema`；`ModuleLayoutTests` 两个方法）。测试源码顶部：
  ```python
  HERE = Path(__file__).resolve().parent
  SKILL = HERE.parent.parent / "plugin" / "skills" / "test-case-design"
  sys.path.insert(0, str(SKILL / "scripts"))
  import check_docs  # noqa: E402
  from tcd import loader, vocab  # noqa: E402
  ```
  设标题正则匹配形如 `## 一、决策依据（Decision Basis.json）` 的行，块正则 `r"```json\r?\n(.*?)\r?\n```"`（`re.S`）。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_example.py`
  Expected: FAIL（旧版按 `.md` 名称拆分，不识别 `（<文件名>）` 节，或模块断言失败）

- [ ] **Step 3: 删除旧脚本并完成收尾**

  `git rm plugin/skills/test-case-design/scripts/review_prep.py`；重写 `test_example.py`；补 `ModuleLayoutTests`；确认 `grep -rn "review_prep" plugin/skills/test-case-design/scripts tests/test-case-design checks` 无输出（`SKILL.md` 中的旧引用属阶段 6 改写范围，本子阶段不动）。

- [ ] **Step 4: 全量验证**

  Run（逐条执行并记录结果）：
  - `python tests/test-case-design/test_example.py`
  - 对 `tests/test-case-design/test_*.py` 逐个 `python <文件>`，全部退出码 0
  - `bash checks/verify.d/90-test-case-design.sh`（测试部分全过；未装 `skill-up` 时的提示不算失败）
  - `python plugin/skills/test-case-design/scripts/check_docs.py --rules`（退 0，输出含两个新子命令用法、`reroute_to_full: true`、`复审降级阈值：...min(20, ceil(0.25 × 当前 TC 总数))`）
  - `git status --porcelain plugin/` 确认无测试材料进入 `plugin/`
  Expected: 全部通过

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/review_prep.py tests/test-case-design/test_example.py tests/test-case-design/test_tcd_foundation.py
  git commit --no-verify -m "chore(test-case-design): 删除旧 review_prep 并重写示例与模块测试"
  ```

---

## Self-Review

- **Spec coverage**：设计 Goals 1～9 落到 T1（常量/用法）、T2（`diff` 快照/比较/输出/退出码）、T3（`prep-rereview` 校验/`S`/触发器/`diff.json`/退 3）、T4～T6（brief 六节内容与附表）、T7（入口与退出码）、T8（删除旧脚本、`test_example.py`、模块断言、全量验证）；设计测试要点全部有对应用例。
- **Step scan**：每任务为写失败测试、确认失败、实现、确认通过、提交；实现步给出签名、常量、算法步骤编号与设计小节定位，不贴产品函数体；测试步给出夹具、用例名、断言值。
- **Type consistency**：`PrepRereviewRequest` 8 字段与缺省、`_Material` 字段、`_Index` 字段、`_TcFeatures` 字段、`_render_*` 函数名、`diff.snapshot/compute/cmd_diff`、`vocab` 常量名在全部任务一致；`rereview` 私有辅助名与设计「模块内部抽象」表一致。
- **Review Focus**：六条均落在具体任务用例：子目录前缀（T2）、坏提交与写入错误（T2）、模型形态不误判（T3）、降级不碰 brief 与阈值边界（T3）、附表不污染 `S`（T6/T3）、`S` 一源扇出（T3）。
- **Proportion**：计划只给接口、常量、用例断言与设计定位，不复述实现细节；brief 各节格式与算法细节以设计对应小节为准。
