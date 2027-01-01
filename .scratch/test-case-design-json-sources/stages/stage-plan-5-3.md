# 实施子阶段 5-3 实施计划：默认机械检查的模型结构、覆盖率与跨项一致性

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 5-2 已交付的默认机械检查上补齐 B30–B58 与 W1：模型内部元素唯一性与 `trace_refs` 存在性、七种 `model_form` 的结构与档位覆盖、覆盖率两层硬查与 `T`/`N`/`C` 报告、规程前置与执行器/互斥挂载/模型追踪检查、`--rules` 全量输出，并配齐测试。

**Architecture:** `checks` 包新增 `model_common`、`model_state`、`model_table`、`model_tree`、`model_equiv`、`model_combo`、`model_boundary`、`model_scenario`、`coverage`、`cross` 十个子模块；`_shared.py` 集中模型档位、元素池、TCOV 归属与覆盖率行格式；`report.py` 增加 `coverage_lines`/`coverage()` 与人读报告覆盖率段；`vocab.py` 追加 29 个 `err` 规则常量、`W1`、结构枚举与阈值；`_rules.py` 输出扩展后的规则与阈值；`checks/__init__.py` 编排新模块并捕获 N-switch 超限的 `InputError`。`loader.py` 与 `check_docs.py` 不改。

**Tech Stack:** Python 3 标准库（`decimal.Decimal`、`itertools`、`re`、`json`、`tempfile` 等）；测试用 `unittest`、临时目录、`contextlib.redirect_stdout`。

**Spec:** `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-3.md`

**执行前必读的定稿与位置（沿设计的引用链收集）：**

- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-3.md` 全文（本计划的唯一设计依据；规则 B30–B58、W1、覆盖率口径、消息、判断顺序以它为准）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-2.md` 的 `公开接口清单（判据 3）`、`输入输出契约（判据 4）`、`数据结构（判据 8）`、`处理逻辑与判断顺序（判据 10）`（`Report`、`cmd_check`、`cmd_rules`、`_rules`、字段路径约定）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/requirements.md` 的 `范围内` 节「覆盖率 100%」「状态转移」「判定表」「等价类」「场景与分类树」「组合」「边界值」「规程与 `pre_tp_refs`」「`executor`」「数据需求」「机械检查范围」行、`输入与取值范围` 节「数值与规模边界」「复审降级阈值」行、`正常结果` 节「机械检查一次查完」「`--rules`」行、`异常结果` 节与 `复审` 节。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/issues/03-json-format-details.md` 已确认第 8～21 条；`issues/04-mechanical-script-one-pass.md` 已确认第 1～8 条；`issues/08-semantic-criteria-groups.md` 第 2.1、2.2、2.3 第 3、5、9 条、2.4 节。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/文档模板.md` 第三～九节字段表与填写口径；`覆盖率与完成准则.md` 一～四节。
- 现行待改文件：`plugin/skills/test-case-design/scripts/tcd/vocab.py`、`report.py`、`checks/_shared.py`、`checks/_rules.py`、`checks/__init__.py`；`tests/test-case-design/test_report.py`、`test_checks_legacy.py`。

## Global Constraints

- 工作目录是 worktree `C:/Study/shared-skills/.claude/worktrees/stage-5`（分支 `stage-5`）；所有命令与提交都在此目录内执行，不切主仓库。
- 本子阶段只改这些文件：修改 `plugin/skills/test-case-design/scripts/tcd/vocab.py`、`report.py`、`checks/_shared.py`、`checks/_rules.py`、`checks/__init__.py`，新增 `checks/model_common.py`、`model_state.py`、`model_table.py`、`model_tree.py`、`model_equiv.py`、`model_combo.py`、`model_boundary.py`、`model_scenario.py`、`coverage.py`、`cross.py`；测试新增 `tests/test-case-design/test_checks_shared.py`、`test_checks_model_common.py`、`test_checks_model_state.py`、`test_checks_model_table.py`、`test_checks_model_tree.py`、`test_checks_model_equiv.py`、`test_checks_model_combo.py`、`test_checks_model_boundary.py`、`test_checks_model_scenario.py`、`test_checks_coverage.py`、`test_checks_cross.py`，修改 `test_report.py`、`test_checks_legacy.py`。不改 `loader.py`、`check_docs.py`、`schema.py`、`refs.py`、`decisions.py`、`text.py`、`legacy.py`、`numbering.py`、`SKILL.md`、`references/`、`README.md`、版本号、`test_example.py`、需求与 issue 文件；不把测试或临时产物放进 `plugin/skills/test-case-design/`。
- 依赖单向：`checks` 导入 `loader`、`vocab`、`report`；`checks` 子模块只导入 `loader`、`vocab`、`report`、同包 `_shared`，不互相导入；`_rules` 只导入 `loader`、`vocab`、`schema`；`_shared` 只导入 `loader`、`vocab`、`report`；`loader`、`vocab`、`report` 互不导入。
- 规则编号、规则注册表、模型结构枚举、`N_SWITCH_RE`、阈值只在 `vocab.py` 定义；`checks` 与 `_rules` 只从 `vocab` 取；`NSWITCH_ENUM_MAX = 100000`、`REROUTE_TC_LIMIT = 20`、`REROUTE_TC_RATIO = 0.25` 只在 `vocab.py` 定义；`loader.RANGE_SPAN_MAX` 从 `loader` 取。
- B30–B58 全部为 `err`，W1 为 `warn`；`vocab.RULES` 共 59 条，顺序 B1–B58、W1，5-2 已有的 B1–B29 元组不修改。每条规则常量值在注册表恰好出现一次。
- 消息、字段路径、`entry_id` 归属、检查顺序照设计「错误表达（判据 5）」「处理逻辑与判断顺序（判据 10）」；模型结构问题定位 `FILE_MODEL` 与模型 id；TCOV 自身问题定位 `FILE_CASE` 与 TCOV id；模型级覆盖集合问题（缺/多/重复）定位 `FILE_CASE`、模型 id、字段 `coverage_items`；覆盖率行不进 `--json-report`、不写六个 JSON、不影响退出码。
- 覆盖率 `N`/`T`/`C` 口径：`N` 按模型统计可行且 `coverage_map` 首个对应行 `tc_refs` 非空的 TCOV 行数；`T` 按设计公式（判定表 `len(R_ok)`，其余 `|E| - c_inf`）；`C` 用 `Decimal` 半位取偶保留一位小数、整数不写 `.0`，`T == 0` 且 `N == 0` 写 `100%`，其余 `T <= 0` 写 `0.0%`。
- N-switch：累计候选数（起点、中间前缀、完整路径，不因去重少计）超过 `NSWITCH_ENUM_MAX` 或 `N` 无法用 `_shared.parse_int` 转整数时抛 `loader.InputError`，`cmd_check` 退 2 且不输出报告、不写 JSON；用显式栈与可变路径，不用 Python 递归；每扩展一条前缀即计数并检查上限。分类树最大化与组合完全组合不另设规模上限。
- 分类树最大化用顶层分类笛卡尔积的 `frozenset` 键；组合用按参数名升序排序的 `(参数名, 取值)` 元组规范键；边界值用 `Decimal(str(x))` 精确比较与 `format(d, "f")` 显示点值；等价类与边界值强制 `trace_refs` 恰指 1 个模型。
- B54/B55 每个图只报第一个发现的环并停止找环；B55 有环时跳过该图用例顺序检查；B54/B55 自引用单独报。
- 所有消息、测试源码与计划正文字符只用 BMP（不出现码点大于 U+FFFF 的字符或 U+FE0F）。
- 所有新模块对畸形 JSON 值用 `isinstance` 安全跳过，不抛 `TypeError`/`KeyError`/`IndexError`；只让 `model_state` 的 N-switch 超限抛 `loader.InputError`。
- 不装新工具；不改仓库配置；不 push；不 `--amend`；提交信息不加 `Co-Authored-By` 等署名。各任务提交带 `--no-verify`（旧 `test_example.py` 在 5-5 重写前必然失败），并在提交报告中注明；不得用于绕过其它仓库规则。
- 提交只用显式文件路径，不用 `git add -A`；不 `git add` 设计/计划/`.scratch/` 文件或他人产物。
- 无需求缺口；发现设计或需求缺口停下报告，不自行补写。

## Review Focus

- 坏输入不崩：`models`/`coverage_items`/`cases`/`procedures`/`tree.children` 不是数组或对象、字段类型错（含 `true` 当数字）、`element_ids` 含非字符串、`base_values` 非对象、`boundaries` 结构畸形时，各模块只报对应规则或跳过依赖检查，无 `Traceback`。由 Task 2–9 各测试文件的 `*_malformed_inputs_skip_safely` 用例与 Task 10 的完整夹具覆盖。
- N-switch 上限与性能：累计候选含中间前缀，分支图在较少层数超过 `100000` 即退 2；单自环配超大 `N`（如 `1000000000-switch`）在约 10 万条前缀内抛 `InputError`，不跑 `N` 步、不递归爆栈、不 O(N^2) 复制元组；`N` 数字长到 `parse_int` 返回 `None` 时也抛 `InputError`。由 Task 3 的 `test_b37_cumulative_limit`、`test_b37_huge_n_self_loop_hits_limit`、`test_b37_unparseable_n_raises` 与 Task 10 的 `test_cmd_check_nswitch_limit_exit_2_no_report` 覆盖。
- 覆盖集合判定与报错位置一致：缺/多/重复在全部形态都按模型级定位 `FILE_CASE`、模型 id、`coverage_items`（B41 最小化的非叶/未知元素与 B40 的 R_bad 指向等 TCOV 级错误不重复计入模型多余）；可行/不可行 TCOV 都进入全键集，判定表 `R_ok` 不扣不可行规则；不可行 TCOV 留在清单并从非判定表 `T` 扣除。由 Task 3–8 的覆盖正反例与 Task 8 的 `N`/`T`/`C` 断言覆盖。
- 判定表桩键、值域与覆盖：缺键不补 `"-"`；条件值必须在桩 `values ∪ {"-"}`；含 `"-"` 时 `merged_note` 非空；可行规则 `actions` 禁 `"-"`、不可行允许；按声明顺序元组查重；不可行通配覆盖具体可行规则；不可行规则不导 TCOV、不可行 TCOV 不指向判定表；B39 对 `r_a` 含 `"-"` 跳过。由 Task 4 的正反例覆盖。
- 边界值精度与组合语义：边界点值 `Decimal(str(x))` 生成，同参数并集去重、挂错边界报错、同边界多 TCOV 合法；组合 `partition("=")` 取第一个等号、四档 `E` 与形状、规范键排序、`必标不可行` 只对撞禁配的键强制、未撞禁配也可不可行；分类树最大化 `frozenset` 键集等于笛卡尔积且每顶层分类恰 1 叶，不误判“每叶至少出现一次”。由 Task 6、Task 7、Task 5 的用例覆盖。
- 跨项图与告警：B55 同 TP 先行位次、跨 TP `pre_tp_refs` 传递闭包豁免、多宿主逐处检查、跨 TP 环、有环跳过顺序检查；B56 仅 `脚本` 单向配对；B57 只查组合与分类树，不查等价类/状态/场景；W1 只按 `data_refs`/`env_refs` 计零引用且只 `warn` 不改退出码与文案含「字段未引用（文本是否提及见对照材料）」。由 Task 9 与 Task 10 覆盖。

---

### Task 1: `tcd.report`、`tcd.vocab`、`checks/_shared.py`、`checks/_rules.py` 基础扩展

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/report.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/vocab.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/_shared.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/_rules.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_report.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_shared.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_legacy.py`（只改 `RulesTextTests` 的条数与阈值断言）

**Interfaces:**
- Consumes: 设计 `公开接口清单（判据 3）` 的 `tcd.report`、`tcd.vocab` 追加表与「B30–B58 常量名对照」、`数据结构（判据 8）`、`处理逻辑与判断顺序（判据 10）` 的 `_rules.rules_text`。
- Produces:
  - `tcd.report.Report.coverage(text: str) -> None`；`Report.coverage_lines: list[str]` 初始 `[]`；`Report.format_text()` 在非空时于汇总行后输出 `覆盖率：` 与每行两空格缩进；`to_json()` 不变。保持 `Issue`、`err`/`warn`、`has_errors`、`exit_code` 不变。
  - `tcd.vocab` 追加常量及 `RULES`（59 条）：
    - 规则常量与值：`RULE_MODEL_ELEMENT_ID="B30"`、`RULE_MODEL_ARRAY_UNIQUE="B31"`、`RULE_TRACE_ELEMENT="B32"`、`RULE_TRACE_FORM="B33"`、`RULE_REF_DUP="B34"`、`RULE_STATE_STRUCTURE="B35"`、`RULE_STATE_COVERAGE="B36"`、`RULE_STATE_NSWITCH="B37"`、`RULE_TABLE_STRUCTURE="B38"`、`RULE_TABLE_WILDCARD="B39"`、`RULE_TABLE_COVERAGE="B40"`、`RULE_TREE_COVERAGE="B41"`、`RULE_EQUIV_COVERAGE="B42"`、`RULE_SCENARIO_REFS="B43"`、`RULE_SCENARIO_COVERAGE="B44"`、`RULE_COMBO_STRUCTURE="B45"`、`RULE_COMBO_SHAPE="B46"`、`RULE_COMBO_COVERAGE="B47"`、`RULE_BOUNDARY_STRUCTURE="B48"`、`RULE_BOUNDARY_COVERAGE="B49"`、`RULE_COVERAGE_MAP="B50"`、`RULE_COVERAGE_LAYER1="B51"`、`RULE_TC_COVERAGE="B52"`、`RULE_PROCEDURE_ORDER="B53"`、`RULE_PRE_TP="B54"`、`RULE_PRE_TC="B55"`、`RULE_EXECUTOR_LAYER="B56"`、`RULE_MUTEX_MOUNT="B57"`、`RULE_MODEL_TRACE="B58"`、`RULE_UNUSED_DATA_ENV="W1"`。
    - `RULES` 追加 29 条 `(id, LEVEL_ERR, title, description)` 顺序 B30–B58，末尾 `(W1, LEVEL_WARN, "DATA/ENV 字段零引用", "...")`；B30–B58 标题依次为：「模型内部元素 id 重复」「枚举数组非空不重复」「trace_refs 引用与元素存在」「trace_refs 形态、技术与档位一致」「引用数组内部重复」「状态转移结构」「状态转移覆盖（全状态、0-switch、全转移）」「状态转移 N-switch 覆盖」「判定表结构」「不可行通配覆盖可行规则」「判定表覆盖」「分类树结构与覆盖」「等价类覆盖」「场景引用」「场景覆盖」「组合结构前提」「组合 TCOV 形状」「组合覆盖与禁配」「边界值结构」「边界值 target_value 与覆盖」「coverage_map 与 coverage_items 对应」「覆盖率第①层」「TC 覆盖挂载」「规程排程」「规程前置无环」「用例前置顺序与无环」「执行器与断言层次配对」「互斥挂载覆盖项」「模型追踪覆盖」；说明写清触发条件、检查对象与处理方向（照设计「各规则消息要点」与处理逻辑）。
    - 结构常量：`STATE_VARIANT_ALL="全状态"`、`STATE_VARIANT_FULL="全转移"`、`STATE_VARIANT_ZERO="0-switch"`、`N_SWITCH_RE=re.compile(r"^[1-9]\d*-switch$")`、`STRENGTH_FULL="完全组合"`、`STRENGTH_PAIR="成对"`、`STRENGTH_SINGLE="单一选择"`、`STRENGTH_BASIC="基本选择"`、`COMBO_PAIR_SEP="="`、`TREE_VARIANT_MIN="最小化"`、`TREE_VARIANT_MAX="最大化"`、`TREE_ROOT_ID="ROOT"`、`TABLE_WILDCARD="-"`、`TABLE_ACTION_YES="Y"`、`TABLE_ACTION_NO="N"`、`TABLE_ACTIONS_FEASIBLE=("Y","N")`、`TABLE_ACTIONS_INFEASIBLE=("Y","N","-")`、`BOUNDARY_BINARY="二值边界"`、`BOUNDARY_TERTIARY="三值边界"`、`EXECUTOR_SCRIPT="脚本"`、`ASSERTION_OUTPUT="落在输出上"`、`NSWITCH_ENUM_MAX=100000`、`REROUTE_TC_LIMIT=20`、`REROUTE_TC_RATIO=0.25`。
  - `checks._shared` 追加（包内私有）：
    - `model_variant_of(model: Any) -> Optional[str]`
    - `element_pool(model: Any) -> Optional[set[str]]`
    - `trace_elements_for(tcov: Any, tm_id: str) -> list[str]`
    - `tcov_rows_for_model(docs: loader.Docs, tm_id: str) -> list[tuple[int, dict[str, Any], list[str]]]`
    - `first_coverage_rows(docs: loader.Docs) -> dict[str, tuple[int, dict[str, Any]]]`
    - `coverage_count(rows: list[tuple[int, dict[str, Any], list[str]]], coverage_rows: dict[str, tuple[int, dict[str, Any]]]) -> int`
    - `infeasible_count(rows: list[tuple[int, dict[str, Any], list[str]]]) -> int`
    - `percent_text(n: int, t: int) -> str`
    - `coverage_line(model_id: str, form: str, variant: str, t: int, n: int) -> str`
    - `add_coverage(rep: report.Report, model_id: str, form: str, variant: str, t: int, n: int) -> None`
  - `_rules.rules_text()` 新增阈值/词表/枚举行，并从扩展后的 `vocab.RULES` 打印全部 59 条。

- [ ] **Step 1: 写失败测试**

  更新 `test_report.py`：新增 `CoverageReportTests`，录入：
  ```python
  def test_coverage_lines_format_and_order(self):
      rep = report.Report()
      rep.coverage("TM-1 状态转移[全转移]：T=4，N=4，C=100%")
      rep.err("Test Case Specification.json", "TC-1", "cases[0].input",
              "B16", "占位。")
      rep.warn("Test Data Requirements.json", "DATA-1", "data_items[0]",
               "W1", "data_refs 字段未引用（文本是否提及见对照材料）")
      self.assertEqual(
          rep.format_text(),
          "机械检查：1 个错误，1 个提示。\n"
          "覆盖率：\n"
          "  TM-1 状态转移[全转移]：T=4，N=4，C=100%\n"
          "[err] B16 Test Case Specification.json TC-1 cases[0].input：占位。\n"
          "\n[提示]\n"
          "[warn] W1 Test Data Requirements.json DATA-1 data_items[0]："
          "data_refs 字段未引用（文本是否提及见对照材料）\n",
      )

  def test_coverage_does_not_change_exit_code_or_json(self):
      rep = report.Report()
      rep.coverage("TM-1 判定表：T=2，N=2，C=100%")
      self.assertFalse(rep.has_errors)
      self.assertEqual(rep.exit_code(), report.EXIT_OK)
      self.assertEqual(rep.to_json(), {"issues": []})
  ```
  同时更新 `test_report.py` 的 `VocabTests.test_rules_registry_matches_constants`：期望序列改为 `[f"B{i}" for i in range(1, 59)] + ["W1"]`；循环断言 `record[1] == ("warn" if record[0] == "W1" else "err")`；`expected` 字典补 B30–B59 对应 29 个 `RULE_*` 与 `RULE_UNUSED_DATA_ENV: "W1"`；常量数量断言 59、集合等于注册表；新增 `self.assertEqual(vocab.N_SWITCH_RE.fullmatch("1-switch").group(1), "1")` 与 `vocab.NSWITCH_ENUM_MAX == 100000`、`vocab.REROUTE_TC_LIMIT == 20`、`vocab.REROUTE_TC_RATIO == 0.25`。

  新增 `test_checks_shared.py`（顶部 `sys.path` 指向 `plugin/skills/test-case-design/scripts`，`from tcd import loader, report, vocab`、`from tcd.checks import _shared`；用 `loader.Docs(Path("."), {F_CASE: {...}}, {}, [])` 直接构造数据）：
  ```python
  class VariantAndPoolTests(unittest.TestCase):
      def test_model_variant_of_forms(self):
          # 状态转移 variant "全状态"/"0-switch"/"全转移"/"2-switch" 返回原串；
          # "N-switch"/""/缺失 strategy 返回 None；组合 strength "成对" 且 strategy.variant ""
          # 返回 "成对"；分类树 "最大化" 返回；判定表/等价类/边界值/场景 variant "" 返回 ""，非 ""
          # 或缺失 strategy 返回 None；未知 model_form 返回 None
      def test_element_pool_by_form_and_variant(self):
          # 状态转移全状态 = states 字符串；其余合法状态档 = transitions[].id；
          # 判定表 = rules[].id；分类树递归全部节点 id；等价类 = classes[].id；
          # 边界值 = boundaries[].id；场景 = scenarios[].id；组合 = None；形态/结构不可用 = None

  class CoverageFormatTests(unittest.TestCase):
      def test_coverage_line_and_percent_text(self):
          self.assertEqual(_shared.coverage_line("TM-1", "状态转移", "全转移", 4, 4),
                           "TM-1 状态转移[全转移]：T=4，N=4，C=100%")
          self.assertEqual(_shared.coverage_line("TM-2", "判定表", "", 3, 2),
                           "TM-2 判定表：T=3，N=2，C=66.7%")
          self.assertEqual(_shared.percent_text(1, 16), "6.2%")  # 半位取偶
          self.assertEqual(_shared.percent_text(1, 8), "12.5%")
          self.assertEqual(_shared.percent_text(0, 0), "100%")
          self.assertEqual(_shared.percent_text(1, 0), "0.0%")
          self.assertEqual(_shared.percent_text(0, 3), "0%")
          self.assertEqual(_shared.percent_text(2, 3), "66.7%")
      def test_add_coverage_appends_and_keeps_exit_ok(self):
          rep = report.Report()
          _shared.add_coverage(rep, "TM-1", "判定表", "", 4, 4)
          self.assertEqual(rep.coverage_lines, ["TM-1 判定表：T=4，N=4，C=100%"])
          self.assertEqual(rep.exit_code(), report.EXIT_OK)

  class CoverageRowsTests(unittest.TestCase):
      def test_trace_elements_and_rows_for_model(self):
          # coverage_items 有 TCOV-1：trace_refs=[{tm_ref:TM-1, element_ids:[T1,T2]},
          # {tm_ref:TM-1, element_ids:[T3]}, {tm_ref:TM-2, element_ids:[X]}]；
          # trace_elements_for(tcov,"TM-1") == ["T1","T2","T3"]；
          # tcov_rows_for_model 返回 TCOV-1 行（元素拼接）一次；非 dict 项跳过
      def test_first_coverage_rows_and_counts(self):
          # coverage_map 有四行：TCOV-1 first tc_refs [TC-1] 后重复行 tc_refs []；
          # TCOV-2 tc_refs []；TCOV-3 无行；TCOV-4 不可行
          # first_coverage_rows 只留每个 tcov 首个对象行；
          # coverage_count 只计可行且首行 tc_refs 非空的行；infeasible_count 计 infeasible_reason != ""
  ```
  更新 `test_checks_legacy.py` 的 `RulesTextTests`：`len(vocab.RULES) == 59`；每记录按等级断言；断言输出含 `B30`、`B58`、`W1`、`N_SWITCH_RE：^[1-9]\d*-switch$`、完整阈值行 `阈值：DATA.body 整份内联字符数下限 30；编号区间展开上限 10000；N-switch 枚举累计候选上限 10 万（100000）；复审降级 TC 条数阈值常数 20、比例常数 0.25`、`覆盖率 C = N÷T 的百分数保留一位小数、半位取偶，整数不写 .0；只写报告不写 JSON`、`N-switch 的 element_ids 豁免内部重复检查（有序路径可重复经过同一转换）`。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_report.py`；`python tests/test-case-design/test_checks_shared.py`；`python tests/test-case-design/test_checks_legacy.py`
  Expected: 失败于 `Report` 无 `coverage`、`vocab` 无新常量、`_shared` 无新函数、`_rules` 无新阈值/规则。

- [ ] **Step 3: 实现**

  - `report.py`：`Report.__init__` 加 `self.coverage_lines: list[str] = []`；加 `coverage(self, text: str) -> None` 原样追加；`format_text` 在汇总行后若 `coverage_lines` 非空追加 `"覆盖率："` 与 `"  " + line` 每行，然后原样输出 `err` 行与 `[提示]` 段；`to_json` 不变。
  - `vocab.py`：追加上述常量与 59 条 `RULES`；保留 B1–B29 原元组与 `STATE_VARIANT_RE` 等原常量不变；所有说明只用 BMP 字符。
  - `_shared.py`：按设计「`model_variant_of` 与元素池约定」「`T`、`N`、`C` 口径」「模块内部抽象」实现全部函数。要点：`model_variant_of` 不合法返回 `None`、无档位合法返回 `""`；`element_pool` 仅 B32 使用，组合返回 `None`；`trace_elements_for` 只拼接 `trace_refs` 中 `tm_ref == tm_id` 的字符串 `element_ids`；`tcov_rows_for_model` 按 `coverage_items` 行索引去重、保留声明顺序；`first_coverage_rows` 按 `coverage_map` 声明顺序只留每个 `tcov` 的第一条对象行；`coverage_count` 要求 `infeasible_reason == ""` 且首行 `tc_refs` 为非空列表；`infeasible_count` 统计 `infeasible_reason != ""`；`percent_text` 用 `Decimal(n) * 100 / Decimal(t)`、`quantize(Decimal("0.1"), rounding=ROUND_HALF_EVEN)`，整数不写 `.0`，`t == 0 and n == 0` 为 `"100%"`、其余 `t <= 0` 为 `"0.0%"`；`coverage_line` 精确格式；`add_coverage` 调 `rep.coverage(coverage_line(...))`。
  - `_rules.py`：`_word_section` 阈值行改为设计原文：`  阈值：DATA.body 整份内联字符数下限 30；编号区间展开上限 10000；N-switch 枚举累计候选上限 10 万（100000）；复审降级 TC 条数阈值常数 20、比例常数 0.25`；追加结构字面量与覆盖率口径行；`_field_section` 追加 `N_SWITCH_RE：^[1-9]\d*-switch$` 等设计指定行；规则段自动遍历 `vocab.RULES`，不改已存在说明。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_report.py`；`python tests/test-case-design/test_checks_shared.py`；`python tests/test-case-design/test_checks_legacy.py`
  Expected: 三个文件全部 `OK`，退出码 0。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/report.py plugin/skills/test-case-design/scripts/tcd/vocab.py plugin/skills/test-case-design/scripts/tcd/checks/_shared.py plugin/skills/test-case-design/scripts/tcd/checks/_rules.py tests/test-case-design/test_report.py tests/test-case-design/test_checks_shared.py tests/test-case-design/test_checks_legacy.py
  git commit --no-verify -m "feat(test-case-design): 扩展 5-3 规则常量、覆盖率报告与共享辅助"
  ```

---

### Task 2: `checks/model_common.py`（B30–B34）

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/model_common.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_model_common.py`

**Interfaces:**
- Consumes: Task 1 的 `vocab` 常量和 `_shared.model_variant_of`、`_shared.element_pool`、`_shared.trace_elements_for`；`loader.Docs`、`report.Report`；设计 `model_common.run` 与 B30–B34。
- Produces: `model_common.run(docs: loader.Docs, rep: report.Report) -> None`；规则常量 B30–B34 的报告（`file`、`entry_id`、`field`、`rule`、`message` 按设计）。

- [ ] **Step 1: 写失败测试 `test_checks_model_common.py`**

  测试文件自包含 `docs_from(model_list=None, coverage_items=None)`：构造 `loader.Docs(Path("."), {loader.FILE_MODEL: {"models": ..., "model_trace": []}, loader.FILE_CASE: {"coverage_items": ..., "cases": [], "common_preconditions": "", "coverage_map": []}}, {}, [])`；辅助 `run(model_list, coverage_items)` 调 `model_common.run` 返回 `report.Report()`。测试名与断言：
  ```python
  def test_b30_duplicate_ids_per_form(self):
      # 状态转移 transitions 重复 T1 -> 1 条 B30，entry_id TM-1，field 含 transitions[1].id
      # 判定表 condition_stubs 与 action_stubs 重复同 id 以及 rules 重复 R1 -> 各报 B30
      # 分类树嵌套节点重复（如根下两分支都出现 L1）-> B30，field models[0].tree
      # 等价类/边界值 classes 重复、组合 parameters/constraints 重复、
      # 场景 actors/steps/scenarios 各自重复 -> 各 1 条 B30，field 指向第二次出现
  def test_b31_arrays_nonempty_and_unique(self):
      # states 为空、events 重复、condition_stubs[].values 为空/重复、
      # parameters[].values 为空/重复 -> 均 B31；报告字段指向对应数组
  def test_b32_trace_refs_existence_and_pool(self):
      # trace_refs=[] -> B32（TCOV entry_id，field coverage_items[0].trace_refs）
      # element_ids=[] -> B32；指向不存在元素 -> B32；
      # tm_ref="TM-9"（合法内置形制缺失）不报 B32（留给 B5）；tm_ref="foo" -> B32；
      # 组合模型 element_ids 不检查存在性（B32 跳过）；状态转移全状态池是 states，0-switch 池是 transitions id
  def test_b33_cross_form_technique_variant(self):
      # 同一 TCOV trace_refs 指向状态转移与判定表模型 -> B33（field trace_refs）
      # technique 与形态对应技术不符 -> B33（field technique）
      # variant 与 model_variant_of 不符（含组合 strength、无档位模型 ""）-> B33（field variant）
  def test_b34_reference_duplicates_and_nswitch_exemption(self):
      # coverage_map.tc_refs、cases[*].data_refs/env_refs/pre_tc_refs、
      # procedures[*].ordered_tc_refs/pre_tp_refs/env_refs/data_refs、
      # model_trace[*].tm_refs、scenarios[*].step_ids、trace_refs[*].element_ids 重复均报 B34
      # 指向状态转移 N-switch 模型的 element_ids 重复 ["T1","T1"] 不报 B34；
      # 指向全转移/0-switch 或模型不存在时重复仍报 B34
  def test_b30_b34_malformed_inputs_skip_safely(self):
      # models 非列表；models 项为字符串；transitions/states/events/trace_refs 非列表；
      # trace_refs 项含非字符串 tm_ref、element_ids 含数字；coverage_items 项为字符串；
      # 各函数调用不抛异常；对可判定的坏结构只产生对应 B30–B34 或静默跳过
  ```

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_checks_model_common.py`
  Expected: `ImportError`/`AttributeError`（`model_common` 不存在）。

- [ ] **Step 3: 实现 `model_common.run` 按设计顺序 B30→B31→B32→B33→B34**

  - 只处理 `docs.raw(loader.FILE_MODEL).get("models")` 为列表时的对象模型；`coverage_items`/`cases`/`procedures`/`coverage_map`/`model_trace` 非列表跳过。
  - B30 按形态查：状态转移 `transitions[].id`；判定表 `condition_stubs` + `action_stubs` 合并唯一、`rules[].id` 规则内唯一；分类树递归全树（重复定位 `models[i].tree`）；等价类/边界值 `classes[].id`（边界值另有 `boundaries[].id`）；组合 `parameters[].id`、`constraints[].id`；场景 `actors`/`steps`/`scenarios` 各自 id 唯一。每个重复 id 报一条，定位第二次出现项；非字符串跳过。
  - B31：状态转移 `states`/`events`、判定表每个 `condition_stubs[j].values`、组合每个 `parameters[j].values`；数组非列表跳过；空数组报一条；字符串重复值每个报一条。
  - B32：遍历 `coverage_items` 对象行；`trace_refs` 非列表跳过；空列表报；每项对象 `element_ids` 非列表跳过、空列表报；逐字符串元素用该项 `tm_ref` 指模型查 `element_pool`：`tm_ref` 不在模型且不是 `TM-` + 全数字（该情形留给 B5）时报 `tm_ref` 不存在；模型存在池 `None`（组合或结构不可用）跳过；池存在时缺失元素合并为一条报；`entry_id` 用 TCOV id，字段路径 `coverage_items[i].trace_refs` 或 `.tm_ref`/`.element_ids`。
  - B33：对非空 `trace_refs` 至少解析出一个模型的 TCOV；形态集合去重后 >1 报一条并返回；形态唯一时比较 `TCOV.technique`（仅当在 `vocab.TECHNIQUES` 内）与 `TECHNIQUE_BY_FORM[form]`，比较 `TCOV.variant`（字符串）与每个已解析模型的 `model_variant_of`（`None` 跳过该模型），不一致合并报一条；字段 `coverage_items[i].technique`/`.variant`/`.trace_refs`。
  - B34：按设计固定数组顺序查重复；仅 `trace_refs[].element_ids` 在 `tm_ref` 指向模型为状态转移且 `model_variant_of` 匹配 `N_SWITCH_RE` 时豁免；其余数组（含裸 `element_ids`）查；重复值每个报一条，`entry_id` 按所属条目填（cases/procedures/model id/TCOV id；coverage_map 与 model_trace 行不属条目数组时 `entry_id=""`）。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_checks_model_common.py`
  Expected: 全部测试 `OK`。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/checks/model_common.py tests/test-case-design/test_checks_model_common.py
  git commit --no-verify -m "feat(test-case-design): 实现 B30-B34 模型公共检查"
  ```

---

### Task 3: `checks/model_state.py`（B35–B37）

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/model_state.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_model_state.py`

**Interfaces:**
- Consumes: Task 1 的 `vocab` 状态档位常量/`NSWITCH_ENUM_MAX`、`_shared.model_variant_of`、`tcov_rows_for_model`、`first_coverage_rows`、`coverage_count`、`infeasible_count`、`add_coverage`、`parse_int`；设计 `model_state.run`。
- Produces: `model_state.run(docs, rep)`；B35–B37 报告与有档位覆盖率行 `TM-x 状态转移[<variant>]：T=…，N=…，C=…`；N-switch 超限抛 `loader.InputError`。

- [ ] **Step 1: 写失败测试 `test_checks_model_state.py`**

  辅助 `state_model(variant, states=None, events=None, transitions=None)` 和 `tcov(id, elements, variant="", infeasible_reason="", map_tc_refs=("TC-1",))`；`run(models, tcovs, maps)` 直接调 `model_state.run`。测试：
  ```python
  def test_b35_membership_and_grid(self):
      # from/to 不在 states、event 不在 events -> 对应字段报 B35
      # states ["A","B"], events ["e1","e2"], transitions 仅 A×e1 -> 报 B35，
      # 消息含缺失对（B×e1、A×e2、B×e2 按声明顺序）且列出
      # 同格多条 guard 合法；valid:false 仍参与格子完备
  def test_b36_all_state_zero_full(self):
      # 全状态：states ["A","B"]，TCOV element_ids "A"/"B"，coverage_map 均非空 tc_refs
      # -> coverage_lines == ["TM-1 状态转移[全状态]：T=2，N=2，C=100%"]；
      # transitions 不被全状态要求引用
      # 0-switch：transitions T1 valid true / T2 valid false；E 只含 T1；
      # TCOV T2 -> B36 期望集合外（模型级 entry_id TM-1 field coverage_items）
      # 全转移：E 含 T1/T2；T2 必有 TCOV
      # 不在 E 键合并为模型级多余；重复键报模型级重复；缺键报模型级缺少；
      # element_ids 长度 !=1 报 TCOV 级
  def test_b37_nswitch_sequences(self):
      # states ["A","B"], events ["e"], transitions T1 A->B valid true,
      # T2 B->A valid true，variant "1-switch"；
      # TCOV-1 elements ["T1","T2"]、TCOV-2 ["T2","T1"]，coverage_map 非空
      # -> 0 错，coverage_lines == ["TM-1 状态转移[1-switch]：T=2，N=2，C=100%"]
      # 错误：长度不为 2、valid:false 转换、衔接不符、重复序列、缺序列均报 B37
      # 自环：states ["A"], events ["e"], T1 A->A valid true, variant "1-switch",
      # TCOV element_ids ["T1","T1"] 合法（N-switch 不查内部重复）
  def test_b37_cumulative_limit(self):
      # A/B 两状态、e 事件；T1/T2 均 A->B 有效，T3/T4 均 B->A 有效；
      # variant "17-switch" -> assertRaises(loader.InputError)（前缀累计超过 10 万）
  def test_b37_huge_n_self_loop_hits_limit(self):
      # 单自环 T1 A->A 有效，variant "1000000000-switch"
      # -> assertRaises(loader.InputError)，在约 10 万前缀内返回（不递归、不挂死）
  def test_b37_unparseable_n_raises(self):
      # 单自环，variant "1" * 5000 + "-switch"（STATE_VARIANT_RE 能匹配）
      # -> assertRaises(loader.InputError)（parse_int 返回 None）
  def test_b35_b37_malformed_inputs_skip_safely(self):
      # states/events/transitions 非列表、transitions 项为字符串或 valid 非布尔、
      # trace_refs 非列表、element_ids 含数字、strategy 非对象 -> 不抛异常
  ```

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_checks_model_state.py`
  Expected: `model_state` 模块不存在。

- [ ] **Step 3: 实现 `model_state.run`（B35 → B36 → B37，按模型声明顺序）**

  - B35 逐 transition 检查 `from`/`to`/`event`；仅当 `states`、`events` 为字符串列表且所有对象 transition 的 `from`/`event` 为字符串时算格子，缺失按声明顺序列出并报一条。
  - B36 仅对合法 `0-switch`、`全状态`、`全转移` 档位且结构可用时构造 `E`；收集 `_shared.tcov_rows_for_model`；`elements` 长度不为 1 报 TCOV 级；长度 1 且 key 在 E 加入实际表，否则收进“期望集合外”；模型级比较报重复/缺少/多余（`file=loader.FILE_CASE`, `entry_id=m.id`, `field="coverage_items"`）；调 `_shared.add_coverage(rep, m.id, "状态转移", variant, |E|-infeasible_count(rows), coverage_count(rows, first_coverage_rows(docs)))`。
  - B37 仅匹配 `N_SWITCH_RE`；`parse_int(match.group(1)) is None` 立即抛 `loader.InputError`（消息使用设计 B37 原文，TM id 填入）；结构不可用跳过覆盖与行；有效转换 = `valid is True`，按声明顺序；用显式栈 + 可变路径深度优先枚举：起点每个有效转换计 1；扩展一个后继计 1；超过 `NSWITCH_ENUM_MAX` 抛 `InputError`；路径长度 == `N+1` 时 `tuple(path)` 加入 `E`；相邻由 `to == from` 决定；自环/重复转换 id 合法；对 TCOV 逐个核对长度、id 有效性、`valid is True`、相邻衔接，合法序列加入实际表；模型级重复/缺少/多余同 B36；输出覆盖率行。
  - 所有数据访问先用 `isinstance` 保护；`field` 路径和消息满足设计 B35–B37 要点。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_checks_model_state.py`
  Expected: 全部 `OK`，且大 `N` 自环用例在短时间内完成。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/checks/model_state.py tests/test-case-design/test_checks_model_state.py
  git commit --no-verify -m "feat(test-case-design): 实现 B35-B37 状态转移检查与 N-switch 覆盖"
  ```

---

### Task 4: `checks/model_table.py`（B38–B40）

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/model_table.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_model_table.py`

**Interfaces:**
- Consumes: Task 1 的 `vocab` 判定表常量与 `_shared` 辅助；设计 `model_table.run`。
- Produces: `model_table.run(docs, rep)`；B38–B40 与 `TM-x 判定表：T=…，N=…，C=…` 覆盖率行。

- [ ] **Step 1: 写失败测试 `test_checks_model_table.py`**

  辅助构造判定表模型（`condition_stubs` 两个左右、`action_stubs`、`rules`）与 TCOV/coverage_map；测试：
  ```python
  def test_b38_stub_keys_values_actions_merged_and_duplicates(self):
      # condition_stubs/action_stubs 为空 -> B38
      # 规则 conditions 缺 C2 或多 C9 -> B38 一条，消息分别含缺失桩 id 与多余键；
      # 不自动补 "-"（不把缺键当通过）
      # conditions 值不在 values 与 "-" -> B38；非字符串值 -> B38
      # 含 "-" 且 merged_note.strip()=="" -> B38；否则通过
      # 可行规则 actions 为 "-" -> B38；不可行规则为 "-" -> 通过；
      # 不可行动作非 Y/N/- -> B38
      # 两条规则按 condition_stubs 声明顺序取值元组相同 -> B38（列两规则 id）
  def test_b39_infeasible_wildcard_covers_feasible(self):
      # 可行 r_a 全具体值，不可行 r_b 用 "-" 或同值覆盖 -> B39
      # r_a 含 "-" 时跳过；r_b 条件有具体值不匹配 -> 不报
  def test_b40_r_ok_bijection_and_t(self):
      # R1 可行、R2 不可行；仅 TCOV R1、coverage_map 非空 -> 通过，
      # coverage_lines == ["TM-1 判定表：T=1，N=1，C=100%"]
      # R2 被 TCOV 指向 -> B40；不可行 TCOV 指向判定表 -> B40；
      # element_ids 长度 2 -> B40 TCOV 级；R1 重复两条 TCOV -> B40 模型级重复；
      # 缺 R1 -> B40 模型级缺少；R2 不计入 T
  def test_b38_b40_malformed_inputs_skip_safely(self):
      # condition_stubs/action_stubs/rules 非列表或项为字符串；conditions/actions 非对象；
      # 条件值含数字/布尔；combined stub values 非列表；trace_refs 非列表 -> 不抛异常
  ```

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_checks_model_table.py`
  Expected: `model_table` 不存在。

- [ ] **Step 3: 实现 `model_table.run`**

  - B38 按设计顺序：桩数组非空 → 桩定义与规则结构可用性判定 → 每条规则 conditions/actions 键集与桩 id 集比较（缺/多合并一条；键集不等跳过该项值域/元组）→ conditions 值域与 `merged_note` → actions 按可行/不可行收紧 → 按 `condition_stubs` 声明顺序元组查重。非对象/非字符串值安全跳过或按设计报错（条件/动作值非字符串报 B38）。
  - B39 在桩/规则可用且键集完备时比较 `r_b` 不可行、`r_a` 可行且 `r_a` 无 "-"，按声明顺序每对报一条。
  - B40 构造 `R_ok`（可行、字符串 id）与 `R_bad`；只处理可行 TCOV 对模型键比较：不可行 TCOV 指向模型报 B40；`elements` 长度 ≠1 报 B40；指向 `R_bad` 报 B40；指向未知规则由 B32 负责并跳过；重复与缺少报模型级（`FILE_CASE`、模型 id、`coverage_items`）；`T = len(R_ok)`，`N` 用 `_shared.coverage_count`，`add_coverage(rep, m.id, "判定表", "", T, N)`。
  - 规则结构不可用时跳过依赖检查与覆盖率行；不检查 `infeasible_reason` 文本（5-2 已查）。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_checks_model_table.py`
  Expected: 全部 `OK`。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/checks/model_table.py tests/test-case-design/test_checks_model_table.py
  git commit --no-verify -m "feat(test-case-design): 实现 B38-B40 判定表检查"
  ```

---

### Task 5: `checks/model_tree.py`（B41）与 `checks/model_equiv.py`（B42）

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/model_tree.py`
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/model_equiv.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_model_tree.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_model_equiv.py`

**Interfaces:**
- Consumes: Task 1 `vocab` 分类树/等价类常量与 `_shared` 辅助；设计 `model_tree.run`、`model_equiv.run`。
- Produces: 两个 `run(docs, rep)`；B41/B42 与覆盖率行 `TM-x 分类树[最小化|最大化]：…`、`TM-x 等价类：…`。

- [ ] **Step 1: 写失败测试 `test_checks_model_tree.py` 与 `test_checks_model_equiv.py`**

  分类树测试：
  ```python
  def test_b41_root_and_top_structure(self):
      # tree.id != "ROOT" -> B41；tree.children == [] -> B41「ROOT 下至少要有一个顶层分类」且不输出覆盖率行
      # 顶层子节点子树无叶 -> B41 且跳过覆盖
      # 非对象节点或 children 非列表：安全跳过覆盖（不抛异常）
  def test_b41_minimal_leaf_bijection(self):
      # ROOT -> 分类1 -> L1；分类2 -> L2；最小化
      # 叶 TCOV L1/L2 + coverage_map -> 0 错，
      # coverage_lines == ["TM-1 分类树[最小化]：T=2，N=2，C=100%"]
      # 内部节点作 element_ids -> B41 TCOV 级「不是叶节点」；
      # 重复/缺叶 -> 模型级重复/缺少
  def test_b41_maximal_cartesian_product(self):
      # 顶层分类 A 有叶 A1,A2；B 有叶 B1
      # 最大化工 E={frozenset(A1,B1), frozenset(A2,B1)}；
      # 两条 TCOV {A1,B1}/{A2,B1} -> 通过，T=2；
      # 只覆盖 A1,B1 和 A1,B1 或漏 A2,B1 -> 模型级重复/缺少；
      # 一条 TCOV 含 A1,A2,B1（同顶层分类 2 叶）-> B41；
      # 只出现 A1,B1 但未覆盖 A2,B1 不能被「每叶至少一次」放过
  def test_tree_malformed_inputs_skip_safely(self):
      # tree 非对象、children 非列表、节点项为字符串、children 递归含非对象、trace_refs 非列表 -> 不抛异常
  ```
  等价类测试：
  ```python
  def test_b42_single_model_single_class_bijection(self):
      # classes C1/C2；TCOV 分别 element_ids [C1]/[C2] + coverage_map -> 通过，
      # coverage_lines == ["TM-1 等价类：T=2，N=2，C=100%"]
      # TCOV-1 trace_refs 指向两个模型 -> B42（同一 TCOV 只报一次）
      # element_ids 长度 !=1 -> B42；重复/缺少类键 -> 模型级重复/缺少；
      # C2 不可行 TCOV 占位 -> T=1（|classes|-不可行=1），可行 C1 通过
      # 两个类条件重叠不报互斥错
  def test_equiv_malformed_inputs_skip_safely(self):
      # classes 非列表或项不含字符串 id；trace_refs 含非对象项；coverage_items 项为字符串 -> 不抛异常
  ```

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_checks_model_tree.py`；`python tests/test-case-design/test_checks_model_equiv.py`
  Expected: 两个模块不存在。

- [ ] **Step 3: 实现 `model_tree.run` 与 `model_equiv.run`**

  - `model_tree`：B41 根 id 检查、根 children 空检查；全树递归仅当节点对象/id 字符串/children 列表时可用；最小化 E=叶 id 集合，逐 TCOV 检查长度 1 且为叶（非叶/未知报 TCOV 级，不入实际表），模型级重复/缺少；最大化按 ROOT 直接子节点收集子树叶子集合 `K_j`（任一为空报 B41 并跳过覆盖与行），TCOV 每个顶层分类恰 1 叶、叶必须属于对应 `K_j`，合法键 `frozenset(elements)`，模型级重复/缺少/多余；T=`|E|-infeasible_count`、N=`coverage_count`；输出带变体的覆盖率行。
  - `model_equiv`：classes 可构造时 E=class id 集合；TCOV 必须 `trace_refs` 长度 1（同一 TCOV 同一轮只报一次，跨模型共享 shape 报错用局部集合去重）；`elements` 长度 1；不在 E 的键归模型级多余；模型级重复/缺少/多余；`T=|E|-infeasible_count`，输出无档位覆盖率行；重叠类不查互斥。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_checks_model_tree.py`；`python tests/test-case-design/test_checks_model_equiv.py`
  Expected: 两个文件全部 `OK`。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/checks/model_tree.py plugin/skills/test-case-design/scripts/tcd/checks/model_equiv.py tests/test-case-design/test_checks_model_tree.py tests/test-case-design/test_checks_model_equiv.py
  git commit --no-verify -m "feat(test-case-design): 实现 B41-B42 分类树与等价类检查"
  ```

---

### Task 6: `checks/model_combo.py`（B45–B47）

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/model_combo.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_model_combo.py`

**Interfaces:**
- Consumes: Task 1 `vocab` 组合常量与 `_shared` 辅助；设计 `model_combo.run`。
- Produces: `model_combo.run(docs, rep)`；B45–B47 与 `TM-x 组合：…` 覆盖率行。

- [ ] **Step 1: 写失败测试 `test_checks_model_combo.py`**

  构造组合模型 helper（模型对象字段：`id`、`model_form="组合"`、`strategy={"variant": "", "technique": ..., "note": ...}` 与顶层 `strength`、`parameters`、`constraints`，基本选择档另给顶层 `base_values` 对象）与 TCOV helper；测试：
  ```python
  def test_b45_parameters_base_values_forbid(self):
      # parameters=[] -> B45；name 含 "="、name 重名 -> B45；成对且参数数 1 -> B45；
      # 基本选择缺 base_values -> B45；base_values 键集缺/多、取值不在 values -> B45；
      # forbid 为空对象、未知参数名、未知取值 -> B45；非基本选择无 base_values 合法
  def test_b46_shapes_and_first_equals_partition(self):
      # 参数 A values ["1","x=y"], B values ["2"]；单一选择 element "A=x=y" 合法
      # （按第一个 "=" 切）；元素 "A"、"C=1"、"A=9" -> B46；
      # 同 TCOV "A=1","A=2" -> B46 参数重名；
      # 单一选择 2 个元素 -> B46；成对 2 个同参数 -> B46（另由重名）；
      # 完全组合缺 B -> B46；基本选择 base_values {A:1,B:2}，覆盖 {A=1,B=3} 1 个非基准合法，
      # 再多一个非基准 -> B46
  def test_b47_expected_sets_forbid_and_t(self):
      # 单一选择 E={A1,A2,B1}；完全组合 E=A×B；成对 E 全部跨参数二元对；
      # 基本选择 E=基准 + 各参数非基准变体；
      # 完全组合 TCOV 书写顺序不同（A=1,B=2 vs B=2,A=1）规范键相同 -> 报模型级重复；
      # 实际键缺/多 -> 模型级缺少/多余；
      # 可行 TCOV 命中 forbid -> B47；不可行命中 -> 通过；
      # 未命中 forbid 的键标不可行 -> 通过；T=|E|-不可行 TCOV 条数；
      # coverage_lines 含 "TM-1 组合：T=…，N=…，C=…"，可行/不可行都计入全键集
  def test_combo_malformed_inputs_skip_safely(self):
      # parameters/constraints 非列表或项为字符串；values 非列表；base_values 非对象或值非数字；
      # forbid 非对象；element_ids 含数字或对象 -> 不抛异常
  ```

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_checks_model_combo.py`
  Expected: `model_combo` 不存在。

- [ ] **Step 3: 实现 `model_combo.run`**

  - B45 结构前置检查：parameters 列表非空；`name` 含 `=`、重复；成对参数数 >=2；`base_values` 基本选择必填、出现时键集=参数名集、取值在 values 内；constraints forbid 非空、参数名/取值定义内。`values` 非空重复由 B31，名称非空由 B8，不重复报。
  - B46 仅当参数定义可用（params 对象列表、id/name 字符串、name 有效唯一不含 `=`、values 非空字符串不重复、strength 合法、基本选择 base_values 有效、成对参数数 >=2）时执行；每个 TCOV 对模型 `elements` 逐元素 `partition(COMBO_PAIR_SEP)` 切第一个 `=`，校验参数/值/同 TCOV 参数重名；按档位校验形状；形状合法产生 `tuple(sorted(pairs))` 键，加入实际表；形状非法不入表。
  - B47 构造四档 E（完全组合笛卡尔积、成对两两参数组合、单一选择所有 P=V、基本选择基准+各参数非基准变体），使用与 B46 相同规范键；模型级重复/缺少/多余（`FILE_CASE`、模型 id、`coverage_items`）；对每个有效 forbid（非空、已知参数/取值）检查每个形状合法 TCOV 的键对集合是否包含 forbid 全部键值对，命中且 `infeasible_reason == ""` 报 B47（TCOV 级字段 `coverage_items[i].infeasible_reason`，同 TCOV 合并列出命中约束）；反向不报。`T=|E|-infeasible_count(rows)`；`N=coverage_count`；输出无档位覆盖率行；E/参数不可构造时跳过 B46/B47/行（B45 已报）。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_checks_model_combo.py`
  Expected: 全部 `OK`。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/checks/model_combo.py tests/test-case-design/test_checks_model_combo.py
  git commit --no-verify -m "feat(test-case-design): 实现 B45-B47 组合模型检查"
  ```

---

### Task 7: `checks/model_boundary.py`（B48–B49）

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/model_boundary.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_model_boundary.py`

**Interfaces:**
- Consumes: Task 1 `vocab` 边界值/动作常量与 `_shared` 辅助；`decimal.Decimal`；设计 `model_boundary.run`。
- Produces: `model_boundary.run(docs, rep)`；B48–B49 与 `TM-x 边界值：…` 覆盖率行。

- [ ] **Step 1: 写失败测试 `test_checks_model_boundary.py`**

  构造边界模型 helper（模型对象字段：`id`、`model_form="边界值"`、`strategy={"variant": "", "technique": ..., "note": ...}`、顶层 `boundary_method`、`classes`、`boundaries`）与 TCOV（含 `target_value`）helper；测试：
  ```python
  def test_b48_classes_and_boundaries(self):
      # min > max -> B48；step <= 0 -> B48；min == max 合法；
      # boundary class_id 不存在、lower value != min、upper value != max -> B48；
      # 同 class_id+side 重复 -> B48 定位第二条；
      # class 未被任何 boundary 引用 -> B48 列出类 id
  def test_b49_target_value_presence(self):
      # 边界值 TCOV 缺 target_value -> B49；
      # 非边界值 TCOV（如判定表/状态）写 target_value -> B49；
      # 边界值 TCOV trace_refs 指向两个模型 -> B49 只报一次且不作覆盖键
  def test_b49_points_bijection_decimal_and_t(self):
      # classes [{id:C1,min:1.2,max:2.0,step:0.1,param:"p"}], boundaries:
      # B1 class C1 side lower value 1.2; B2 upper value 2.0; method 二值边界
      # points(B1)={1.2,1.1}; points(B2)={2.0,2.1}; P={p:1.1,1.2,2.0,2.1}
      # 4 条可行 TCOV 分别挂 B1 target 1.2、1.1，B2 target 2.0、2.1；
      # coverage_lines == ["TM-1 边界值：T=4，N=4，C=100%"]
      # 三值边界 lower 点 {min-step,min,min+step}；
      # target_value 不在 points(B)（如挂 B1 写 2.1）-> B49；
      # 同参数重复点合并；String/float 精度：1.2-0.1 用 Decimal(str()) 精确得 1.1；
      # 同边界 B 被多条 TCOV 复用合法；重复/缺/多键报模型级；
      # 不可行 TCOV 占位并扣 T（T=|P|-不可行条数）
  def test_boundary_malformed_inputs_skip_safely(self):
      # classes/boundaries 非列表或项为字符串；min/max/step 为布尔、字符串或 None；
      # target_value 为字符串/布尔；trace_refs 非列表；boundary_method 非字符串 -> 不抛异常
  ```

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_checks_model_boundary.py`
  Expected: `model_boundary` 不存在。

- [ ] **Step 3: 实现 `model_boundary.run`**

  - 先全局遍历 `coverage_items` 做目标字段条件与边界 TCOV 单模型形状检查：引用模型形态集合恰为 `{边界值}` 时要求 `target_value`（数字非布尔）且 `trace_refs` 长度 1；引用模型形态集合非空且不含 `边界值` 而含 `target_value` 键时报 B49；集合为空或混合形态跳过。记录每个 TCOV 是否通过全局形状与 target 数值解析，避免后续每模型重复报。
  - 逐边界模型：结构/档位可用条件照设计（`boundary_method` 合法、classes/boundaries 对象列表、id 字符串、min/max/step 数字、`Decimal(str())` 下 min<=max、step>0、param 字符串、类唯一、class_id 存在、side 合法、value 等于端点、同 class/side 不重复、每个 class 至少被引用）；任一不满足只报 B48 并跳过该模型 B49 覆盖与行。
  - 生成 `points(B)`：二值/三值按下界与上界公式（Decimal 精确加减），按 `(param, 点值)` 归并入 `P`；边界 TCOV 逐个校验 `elements` 长度 1、边界存在、`Decimal(str(target_value)) in points(B)`，合法键 `(param, target)` 加入实际表；模型级重复/缺少/多余；`T=|P|-infeasible_count(rows)`、`N=coverage_count`；输出 `TM-x 边界值：…`；点值显示 `format(d, "f")`。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_checks_model_boundary.py`
  Expected: 全部 `OK`。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/checks/model_boundary.py tests/test-case-design/test_checks_model_boundary.py
  git commit --no-verify -m "feat(test-case-design): 实现 B48-B49 边界值检查"
  ```

---

### Task 8: `checks/model_scenario.py`（B43–B44）与 `checks/coverage.py`（B50–B52）

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/model_scenario.py`
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/coverage.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_model_scenario.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_coverage.py`

**Interfaces:**
- Consumes: Task 1 `vocab` 常量与 `_shared` 辅助；设计 `model_scenario.run`、`coverage.run`。
- Produces: 两个 `run(docs, rep)`；B43–B44、B50–B52 与 `TM-x 场景：…` 覆盖率行。

- [ ] **Step 1: 写失败测试**

  `test_checks_model_scenario.py`：
  ```python
  def test_b43_step_and_actor_refs(self):
      # scenarios[].step_ids 含不存在步骤 -> B43；steps[].actor 不在 actors[].id -> B43；
      # 空 step_ids 合法；steps/actors 不要求被 TCOV 引用
  def test_b44_scenario_bijection_and_t(self):
      # scenarios SC1/SC2；两条 TCOV element_ids SC1/SC2 + coverage_map -> 通过，
      # coverage_lines == ["TM-1 场景：T=2，N=2，C=100%"]
      # element_ids 长度 !=1 -> B44；SC2 不可行占位 -> T=1；
      # 重复/缺/多键 -> 模型级
  def test_scenario_malformed_inputs_skip_safely(self):
      # actors/steps/scenarios 非列表或项为字符串；step_ids 非列表或含数字；
      # ACTOR id 非字符串；trace_refs 非列表 -> 不抛异常
  ```
  `test_checks_coverage.py`：
  ```python
  def test_b50_coverage_map_one_to_one(self):
      # TCOV-1/TCOV-2，coverage_map 缺 TCOV-2 -> B50（entry_id TCOV-2，field coverage_map）；
      # 多行 TCOV-1 或行 tcov 未知 -> B50（定位 coverage_map[i].tcov）
  def test_b51_layer1_feasible_and_infeasible(self):
      # 可行 TCOV tc_refs=[] -> B51；不可行 TCOV tc_refs=["TC-1"] -> B51；
      # 不可行 tc_refs=[]、可行 tc_refs=["TC-1"] -> 通过；
      # 无 coverage_map 行的 TCOV 跳过 B51（B50 已报）
  def test_b52_every_tc_in_coverage_map(self):
      # TC-1/TC-2 中 TC-2 不出现在任何 tc_refs -> B52（entry_id TC-2，field coverage_map）；
      # coverage_map 不存在的 TC 文件结构安全跳过；tc_refs 悬空由 B5，不在 B52 重复
  def test_coverage_malformed_inputs_skip_safely(self):
      # coverage_items/coverage_map/cases 非列表或项为字符串；tc_refs 非列表；
      # tcov 非字符串；infeasible_reason 非字符串 -> 不抛异常
  ```

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_checks_model_scenario.py`；`python tests/test-case-design/test_checks_coverage.py`
  Expected: 模块不存在。

- [ ] **Step 3: 实现**

  - `model_scenario`：B43 按设计检查 `steps[].actor` 与 `scenarios[].step_ids` 的存在性（类型安全跳过）；B44 在 scenarios 全为对象且 id 字符串时 E=场景 id 集合；逐 TCOV 检查长度 1、key 入表，模型级重复/缺少/多余；`T=|E|-infeasible_count`，输出覆盖率行；`steps`/`actors` 不被 TCOV 引用不报。
  - `coverage`：B50 建立 TCOV id 集合与 `coverage_map` 的 `tcov` 行映射；缺行、重复行、未知 `tcov` 行分别报；B51 对每条 TCOV 取 `coverage_map` 第一条对应对象行（没有跳过），`infeasible_reason == ""` 且 `tc_refs` 空列表报、`infeasible_reason != ""` 且 `tc_refs` 非空列表报；B52 收集 cases 字符串 id 与所有 map tc_refs 字符串，未被任何行引用的 TC 报；所有 `entry_id`/`field` 照设计；类型不符跳过，不抛异常。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_checks_model_scenario.py`；`python tests/test-case-design/test_checks_coverage.py`
  Expected: 两个文件全部 `OK`。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/checks/model_scenario.py plugin/skills/test-case-design/scripts/tcd/checks/coverage.py tests/test-case-design/test_checks_model_scenario.py tests/test-case-design/test_checks_coverage.py
  git commit --no-verify -m "feat(test-case-design): 实现 B43-B44 场景与 B50-B52 覆盖率检查"
  ```

---

### Task 9: `checks/cross.py`（B53–B58、W1）

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/cross.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_cross.py`

**Interfaces:**
- Consumes: Task 1 `vocab` 执行器/断言常量与 `_shared.trace_elements_for`、`_shared.first_coverage_rows`；设计 `cross.run`。
- Produces: `cross.run(docs, rep)`；B53–B58 错误与 W1 两条警告。

- [ ] **Step 1: 写失败测试 `test_checks_cross.py`**

  辅助构造六份数据的最小 `Docs`（可只含所需文件，缺文件跳过不是问题）；测试：
  ```python
  def test_b53_ordered_and_orphan_tc(self):
      # TP ordered_tc_refs=[] -> B53；TC-2 未被任何 TP 排到 -> B53（FILE_PROC，entry_id TC-2）
  def test_b54_pre_tp_self_and_cycle(self):
      # pre_tp_refs 含自身 -> B54 一条；TP-1 -> TP-2 -> TP-1 环 -> B54 一条且只报第一个环
      # 无环多前序不报
  def test_b55_pre_tc_order_cycle_and_cross_tp(self):
      # 自引用 -> B55 一条；TC-1↔TC-2 环 -> B55 一条且跳过顺序检查；
      # 同 TP 内前置排在后面 -> B55；前置排前面 -> 通过；
      # TP-2 pre_tp_refs [TP-1]，TC-2 在 TP-2 且 pre_tc_refs [TC-1]（TC-1 在 TP-1）-> 通过；
      # TC-3 与 TC-2 同 TP 且 pre_tc_refs [TC-2] 但 TC-3 排在 TC-2 前 -> B55；
      # TC 多宿主时每个宿主位次逐个检查
  def test_b56_executor_assertion_layer_one_way(self):
      # executor=脚本 且 TC assertion_layer=要读执行过程 -> B56（FILE_CASE TC 字段）；
      # 脚本全部落在输出上 -> 通过；控制器/子代理混有落在输出上 -> 不报
  def test_b57_mutex_combo_tree_only(self):
      # 组合模型 A 参数，TC 经 coverage_map 覆盖 TCOV(A=1) 与 TCOV(A=2) -> B57；
      # 分类树 ROOT->分类1->L1,L2，TC 覆盖叶 L1 与 L2 -> B57；
      # 同一顶层分类只覆盖同叶重复 -> 不报；等价类/状态/场景模型同 TC 覆盖多项 -> 不报
  def test_b58_model_trace_and_w1_unused(self):
      # TM-1 未被 model_trace.tm_refs 引用 -> B58；
      # DATA-1/ENV-1 未被 cases/procedures 的 data_refs/env_refs 引用 ->
      # rep.warn 两条 W1，消息分别为 "data_refs 字段未引用（文本是否提及见对照材料）"、
      # "env_refs 字段未引用（文本是否提及见对照材料）"，exit_code()==0；
      # 被引用时不报 W1
  def test_cross_malformed_inputs_skip_safely(self):
      # procedures/cases/model_trace/data_items/environment_items 非列表或项为字符串；
      # ordered_tc_refs/pre_tp_refs/pre_tc_refs/tm_refs/data_refs/env_refs/tc_refs 非列表或含数字；
      # tree.children 非列表；coverage_items 项为字符串 -> 不抛异常
  ```

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_checks_cross.py`
  Expected: `cross` 不存在。

- [ ] **Step 3: 实现 `cross.run`**

  - B53 遍历 procedures 对象：`ordered_tc_refs` 空列表报；收集全 map 的 tc 引用，cases 中每个字符串 id 不在集合报 B53（`FILE_PROC`，entry_id TC id）。
  - B54 遍历 procedures：`pre_tp_refs` 中自身 id 报；建存在 TP 的有向图；按声明顺序深度优先查找，遇到当前路径上的顶点即报一条并停止本图找环，路径提取环；自环不进入图；`entry_id=环中声明顺序最靠前的 TP id`，字段 `pre_tp_refs`。
  - B55 建 `tc_locations`；逐 TC 检查 `pre_tc_refs` 非列表跳过、字符串自身报、缺失 TC 跳过（B5）；建 TC 图（自引用不建边）找第一个环，报一条 B55（环中 cases 声明顺序最靠前 TC id）并跳过顺序检查；无环则逐 TC 逐宿主 `(P, idx_x)`：算 `TP_before(P)`（pre_tp_refs 传递闭包，去重、遇环 visited 终止），对每个存在非自身且去重后的 `TC_y ∈ pre_tc_refs`，检查是否存在 `(Q,idx_y)` 满足 `Q==P and idx_y < idx_x` 或 `Q in TP_before(P)`；不满足报 B55（entry_id TC_x，field `cases[i].pre_tc_refs`，消息含 TC_y 与宿主 TP）；未排到任何 TP 的 TC 跳过顺序检查（B53 已报）。
  - B56：仅 `executor == EXECUTOR_SCRIPT` 严格全等；遍历 `ordered_tc_refs` 链接 cases；`assertion_layer` 字符串、在 `ASSERTION_LAYERS` 内且 != `ASSERTION_OUTPUT` 报 B56，定位 `FILE_CASE` 对应 `cases[j].assertion_layer`，entry_id TC id，同一（TP,TC）只报一次；其他 executor 不检查。
  - B57：逐 TC 收集 `coverage_map` 行中 `tc_refs` 含该 TC 的行对应 TCOV（对象、可行 `infeasible_reason==""`，按 TCOV 去重）；对每个 TCOV 的 trace_refs 指向模型按形态处理：组合用 `partition("=")` 收集参数→取值集，存在同名参数多值报一条 B57；分类树用根直接子节点建立叶→顶层分类映射，收集叶 id，某顶层分类多叶报一条 B57；其他形态忽略；定位 `FILE_CASE`、entry_id TC id、字段 `coverage_map[<首次行>].tc_refs`；同 TC 多模型分别报。
  - B58：收集 model_trace 对象行的 tm_refs 字符串集合；models 中字符串 id（声明顺序去重）不在集合报 B58（`FILE_MODEL`，entry_id TM id，field `model_trace`）。
  - W1：收集 cases/procedures 的 `data_refs`/`env_refs` 字符串集合；data_items/environment_items 对象 id 字符串未被引用分别 `rep.warn` 于 FILE_DATA/FILE_ENV，字段 `data_items[i]`/`environment_items[i]`，规则 `RULE_UNUSED_DATA_ENV`，消息照设计；不读正文，不计退出码。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_checks_cross.py`
  Expected: 全部 `OK`，含 W1 时 `exit_code() == 0`。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/checks/cross.py tests/test-case-design/test_checks_cross.py
  git commit --no-verify -m "feat(test-case-design): 实现 B53-B58 与 W1 跨项检查"
  ```

---

### Task 10: 接入 `checks.cmd_check` 编排与既有测试夹具适配

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/__init__.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_legacy.py`（`minimal_docs()` 夹具与端到端断言；`RulesTextTests` 已在 Task 1 改）
- Test: 运行 `tests/test-case-design/` 下除 `test_example.py` 外全部测试（含 Task 1–9 新测试）

**Interfaces:**
- Consumes: Task 2–9 各 `run(docs, rep)`；Task 1 的 `Report.coverage_lines`/`_rules`。
- Produces: `checks.cmd_check` 按设计顺序跑完 5-2 与 5-3 全部规则，捕获检查阶段 `loader.InputError` 打印说明返回 2 且不打印/写报告；`test_checks_legacy` 有效夹具通过全部 5-3 规则并覆盖 `覆盖率：` 输出与 N-switch 退 2。

- [ ] **Step 1: 写失败测试/改夹具**

  在 `test_checks_legacy.py` 把 `minimal_docs()` 改为满足 5-3 全部规则的模型：
  - 模型 `TM-1`：`strategy.variant` 改 `"全状态"`；`states` `["待支付","已支付"]`；`events` `["支付"]`；`transitions` 两条：`T1` `待支付/支付 -> 已支付`、`T2` `已支付/支付 -> 已支付`，均 `guard ""`、`action` 非空、`valid true`；其余字段保持。
  - **替换**原 `coverage_items` 为两条：`TCOV-1`（`english_name "order_waiting"`、`description` 非空、`technique "状态转移测试"`、`variant "全状态"`、`trace_refs [{"tm_ref":"TM-1","element_ids":["待支付"]}]`、`infeasible_reason ""`）；`TCOV-2`（`english_name "order_paid"`、`description` 非空、`technique "状态转移测试"`、`variant "全状态"`、`trace_refs [{"tm_ref":"TM-1","element_ids":["已支付"]}]`、`infeasible_reason ""`）。
  - **替换**原 `coverage_map` 为两行：`{"tcov":"TCOV-1","tc_refs":["TC-1"]}`、`{"tcov":"TCOV-2","tc_refs":["TC-1"]}`。
  - `TC-1` 的 `assertion_layer` 保持 `"落在输出上"`，`data_refs ["DATA-1"]`、`env_refs ["ENV-1"]`；`TP-1` `ordered_tc_refs ["TC-1"]`、`executor "脚本"`、`data_refs/env_refs` 保留；`model_trace tm_refs ["TM-1"]`；`DEC-1` 保持。确认无 B5/B8/B16/B17/B18/B22/B23/B24/B25/B29 等 5-2 错与无 B30–B58 错。
  - 断言新增/更新：
    - `test_cmd_check_valid_fixture_exit_0`：`out.splitlines()[0] == "机械检查：0 个错误，0 个提示。"`；`"覆盖率：" in out`；`"  TM-1 状态转移[全状态]：T=2，N=2，C=100%" in out`；`code == 0`。
    - 新增 `test_cmd_check_nswitch_limit_exit_2_no_report`：复制 `minimal_docs()`，把模型 variant 改 `"1000000000-switch"`，在 transitions 加 `T2` 自环 `已支付/支付 -> 已支付`（或将两条转换改为 `已支付` 自环；确保有效转换存在且可无限延伸），写文件后调用 `run_check(json_report=...)`；断言 `code == 2`、`"N-switch 枚举候选超过 10 万" in out`、`"机械检查：" not in out`、JSON 文件不存在。
    - `test_cmd_check_error_exit_1_and_json_report`：夹具改后仍把 `cases[0].input` 设 `"待定"`，断言 `code == 1`、`len(payload["issues"]) == 1`、issue 为 B16/TC-1/cases[0].input 的既有断言不变。
    - `test_cmd_rules_exit_0` 或 `RulesTextTests` 已覆盖新规则；保留 B1 断言并新增 `"B58"`、`"W1"` 可见。
  - 若 `test_check_docs.py` 因 `--rules` 文本或 mock 断言变化，更新其仅与规则条数/新文本相关断言（不弱化已有断言）。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_checks_legacy.py`
  Expected: 在实现编排前运行时，`test_cmd_check_valid_fixture_exit_0` 因输出缺少 `覆盖率：` 与覆盖率行而失败，`test_cmd_check_nswitch_limit_exit_2_no_report` 因返回 0 而非 2 且输出报告而失败；其余旧断言保持通过。若此时其他用例也失败，先核对夹具是否已按上述完整更新，不放宽断言。

- [ ] **Step 3: 实现编排**

  修改 `checks/__init__.py`：
  - 导入新模块：`from . import _rules, coverage, cross, decisions, legacy, model_boundary, model_common, model_combo, model_equiv, model_scenario, model_state, model_table, model_tree, refs, schema, text`。
  - `cmd_check`：`loader.load` 与基线读取保持原样；建 `rep = report.Report()` 后把 5-2 与新模块调用放进 `try: ... except loader.InputError as exc: report.emit(str(exc)); return report.EXIT_USAGE`；执行顺序严格：`schema → refs → decisions → text → model_common → model_state → model_table → model_tree → model_equiv → model_combo → model_boundary → model_scenario → coverage → cross`，然后 `if legacy_keywords: legacy.run(...)`；`except` 只捕 `loader.InputError`，覆盖全部检查调用。
  - 之后 `report.emit(rep.format_text())`、`--json-report` 写入失败处理与退出码保持 5-2 不变。
  - `cmd_rules` 不变。

- [ ] **Step 4: 运行全部测试确认通过**

  Run: `python tests/test-case-design/test_report.py`、`test_checks_shared.py`、`test_checks_model_common.py`、`test_checks_model_state.py`、`test_checks_model_table.py`、`test_checks_model_tree.py`、`test_checks_model_equiv.py`、`test_checks_model_combo.py`、`test_checks_model_boundary.py`、`test_checks_model_scenario.py`、`test_checks_coverage.py`、`test_checks_cross.py`、`test_checks_legacy.py`、`test_check_docs.py`、`test_tcd_foundation.py`、`test_numbering.py`；逐条确认退出码 0（不含 `test_example.py`，留 5-5）。
  Expected: 全部 `OK`。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/checks/__init__.py tests/test-case-design/test_checks_legacy.py
  git commit --no-verify -m "feat(test-case-design): 接入 5-3 默认机械检查编排与夹具适配"
  ```
