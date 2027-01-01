# 实施子阶段 5-2 实施计划：默认机械检查的基础项、引用与文本词表类

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 5-1 基础模块上交付默认机械检查 `check_docs.py <产出目录>` 与 `--rules`：统一报告与退出码、B1–B29 规则（字段白名单/必填/类型/非空/固定枚举、`id` 形制/重复/连号、B5 悬空引用、DEC 与 B20/订正链、只增不改、全部文本词表与字符扫描）、`--legacy-keyword`、`--json-report`、`--base`，并配齐测试。

**Architecture:** `check_docs.py` 只解析默认检查与 `--rules` 并分派到 `tcd.checks`；`checks` 包按域分 `schema`、`refs`、`decisions`、`text`、`legacy` 五个子模块（`_shared` 放包内私有辅助，`_rules` 生成 `--rules` 文本，`__init__` 提供 `cmd_check`/`cmd_rules` 与编排）；规则编号、枚举、词表、阈值、B20 正则只在 `vocab.py`；字段白名单规格表只在 `checks/schema.py`；`Issue`/`Report` 在 `report.py`；`loader.py` 只追加 `iter_string_fields`。依赖单向：入口 → `checks`/`numbering`/`report` → `loader`/`vocab`/`report`。

**Tech Stack:** Python 3 标准库（`json`、`re`、`subprocess`、`pathlib`、`tempfile` 等）；测试用 `unittest`、临时目录、`contextlib.redirect_stdout`；基线测试用本机 `git` 在临时目录建仓库。

**Spec:** `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-2.md`

**执行前必读的定稿与位置（沿设计的引用链收集）：**

- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-2.md` 全文（本计划的唯一设计依据；B1–B29 判定、词表、字段表、消息与顺序都以它为准）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-1.md` 的 `公开接口清单（判据 3）`、`数据结构（判据 8）`、`处理逻辑与判断顺序（判据 10）` 中 `loader`/`vocab`/`report`/入口已有接口。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/requirements.md` 的 `范围内` 节「机械检查脚本」「机械检查范围」各行与各对象字段表、`输入与取值范围` 节「枚举与值域」「`--legacy-keyword` 参数」「`--json-report`」「退出码」「数值与规模边界」「词表与规则常量」行、`正常结果` 节「机械检查一次查完」「`--rules`」行、`异常结果` 节相关行。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/issues/03-json-format-details.md` 已确认第 9～21 条的字段与枚举定稿；`issues/04-mechanical-script-one-pass.md` 的 `Question` 节「已确认的子决策」第 1、2、4、5、7、8 条与第 3 条相应小项；`issues/08-semantic-criteria-groups.md` 第 2 节定稿。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/文档模板.md` 第二～九节字段表与填写口径。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束`、`模块清单与职责`、`依赖方向`、`技术选型与部署形态` 节。
- 现行待改文件：`C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/check_docs.py`、`scripts/tcd/report.py`、`scripts/tcd/vocab.py`、`scripts/tcd/loader.py`、`tests/test-case-design/test_check_docs.py`。

## Global Constraints

- 工作目录是 worktree `C:/Study/shared-skills/.claude/worktrees/stage-5`（分支 `stage-5`）；所有命令与提交都在此目录内执行，不切主仓库。
- 本子阶段只改这些文件：修改 `plugin/skills/test-case-design/scripts/check_docs.py`、`scripts/tcd/report.py`、`scripts/tcd/vocab.py`、`scripts/tcd/loader.py`、`tests/test-case-design/test_check_docs.py`；创建 `scripts/tcd/checks/__init__.py`、`_shared.py`、`schema.py`、`refs.py`、`decisions.py`、`text.py`、`legacy.py`、`_rules.py`；创建 `tests/test-case-design/test_report.py`、`test_checks_schema.py`、`test_checks_refs.py`、`test_checks_decisions.py`、`test_checks_text.py`、`test_checks_legacy.py`。不改 `numbering.py`、`numbering.json`、`SKILL.md`、`references/`、`scripts/review_prep.py`、`tests/test-case-design/test_example.py`、版本号文件、需求与 issue 文件；不新建其它入库文件；不把测试或临时产物放进 `plugin/skills/test-case-design/`。
- 依赖单向：`check_docs.py` 导入 `sys`、`Path`、`typing`、`tcd.numbering`、`tcd.report`、`tcd.checks`，不导入 `loader`；`checks` 导入 `loader`、`vocab`、`report`；`numbering` 仍只导入 `loader`、`vocab`、`report`；`loader`、`vocab`、`report` 互不导入。`checks` 包内：`schema`/`refs`/`decisions`/`text`/`legacy` 只导入 `loader`、`vocab`、`report` 与 `checks._shared`；`_shared` 只导入 `loader`、`vocab`、`report`；`_rules` 只导入 `loader`、`vocab`、`schema`；`__init__` 导入各子模块、`loader`、`report`。子模块之间无其它导入、无环。
- `loader.py` 不出现编号前缀字面量，本子阶段只追加不含前缀参数的 `iter_string_fields`；订正链末端计算在 `checks._shared.decision_tails(docs)`，基线读取在 `checks.decisions._read_baseline_json(root, file_name, revision)`（私有，不登记为公开抽象）。
- 规则编号、枚举、词表、阈值、B20 句式正则、订正/撤销正则、`LITERAL_PATTERNS` 只在 `vocab.py` 定义一次；`checks` 与 `_rules` 只从 `vocab` 取；`loader.RANGE_SPAN_MAX` 只在 `loader.py` 定义，`_rules` 从 `loader` 取来打印。字段白名单与每对象字段规格只在 `checks/schema.py` 的公开规格表定义一次，`schema.run` 与 `_rules.rules_text` 共用，不另写第二份。
- 规则 B1–B29 的编号、等级（全部 `err`）、判定条件、字段路径、`entry_id` 归属、消息要点与检查顺序照 `stage-design-5-2.md` 的 `处理逻辑与判断顺序（判据 10）` 与 `输入输出契约（判据 4）` 实现；`vocab.RULES` 是 29 个 `(id, level, title, description)` 四元组，顺序 B1–B29，每个 `RULE_*` 常量值在注册表中恰好出现一次。
- 报告文本：第一行固定 `机械检查：<E> 个错误，<W> 个提示。`；每条 `err` 一行 `[err] <rule> <file> <entry_id 或 -> <field 或 ->：<message>`；有 `warn` 时先空行再一行 `[提示]`，每条 `warn` 一行 `[warn] <rule> <file> <entry_id 或 -> <field 或 ->：<message>`；末尾带 `\n`。JSON 报告顶层 `{"issues": [...]}`，每条六键按序 `file`、`entry_id`、`field`、`rule`、`level`、`message`（全部字符串）。退出码：有 `err` 1、否则 0；读取/基线/写报告失败 2；用法错 2。
- 词表与匹配口径照设计：`BANNED_WORDS` 17 个（不含 `测试用例`、`测试数据`）、`ENV_WORDS` 只对 `Decision Basis.json` 豁免、`LEAKED_WORDS` 六份都查、`FUZZY_WORDS = ("尽量","合理地","合理即可","当成答案")` 只查 `expected` 且先按 `LITERAL_PATTERNS` 替换为空格、`TRANSCRIBE_PREFIXES = ("用户提出：","用户提出:","用户要求：","用户要求:")` 只查 `input` 开头、`INPUT_PLACEHOLDERS = ("待定","略","TBD","TODO")` 大小写不敏感、`INFEASIBLE_EXCUSES` 17 个整串匹配、`BODY_INLINE_MIN_LEN = 30`。所有比较按设计原文，不自行增删词条或改大小写口径。
- `--legacy-keyword`：一个选项后跟一个或多个不以 `-` 开头的词直到下一个 `-` 开头参数或结束；无词、空串或纯空白词退 2；重复去重保序；传了才扫；只扫除 `Decision Basis.json` 外五份 JSON 字符串值（不扫键名）、区分大小写字面子串，命中 `err` 且报告含文件、条目 id、字段路径、命中词与片段。`--json-report`、`--base` 至多一次、缺值退 2；未知选项退 2；`--rules` 只能单独出现。
- `--base` 给出时按设计在 `cmd_check` 里先读基线并校验（`loader.InputError` → 退 2，不打印报告、不写 JSON 报告）；未给出时不跑 B27。基线读取的每次 `subprocess.run` 捕获 `OSError` 转 `loader.InputError`；空树（`4b825dc642cb6eb9a060e54bf8d69288fbee4904`）或基线树不含 `Decision Basis.json` 返回 `None` 按空旧集通过。
- 所有 stdout 与 JSON 文件输出经 `report.safe_text`；B19 消息只写 `U+XXXX` 码点记号，不回显原字符。源码、测试源码与计划正文不得直接写非 BMP 字符或 U+FE0F，测试用 `chr(0x1F600)`、`chr(0xFE0F)` 在运行时构造。
- 各检查遇形态不符的输入不得抛未捕获异常：由 B1–B4 报机械错，后续依赖该字段的检查用 `isinstance` 跳过（顶层非对象只报 B1 并跳过该文件对象规则；`models`/`rules`/`children` 等不是列表/对象时跳过深层检查）。
- 不装新工具；不改仓库配置；不 push；不 `--amend`；提交信息不加 `Co-Authored-By` 等署名。沿用既定裁定，本子阶段各任务提交带 `--no-verify`（旧 `test_example.py` 在 5-5 重写前必然失败），并在提交报告中注明；不得用它绕过其它仓库规则。
- 提交只用显式文件路径，不用 `git add -A`；不 `git add` 本计划、设计文档、`.scratch/` 下任何文件或他人产物。
- 无需求缺口；发现设计或需求缺口停下报告，不自行补写。

## Review Focus

- 坏输入不崩不误判：顶层不是对象、`models`/`cases`/`procedures` 不是数组、`strategy` 不是对象、`tree.children` 含非对象、`rules` 不是列表、字段类型错（含 `true` 当 number）。期望只报 B1–B4 并由深层检查安全跳过，无 `Traceback`、无退出码之外的异常。由 Task 2 的 `test_top_level_whitelist_missing_unknown_and_non_object`、`test_field_types_and_bool_is_not_number`、`test_model_form_whitelists` 与 Task 6 的 `test_cmd_check_valid_fixture_exit_0` 覆盖。
- 词表误报边界：B17 先剥离四类同行字面量（`"参数不适当"`、反引号里的 `尽量` 不报），裸 `合理`/`适当` 与 `不合理` 不报；B16 的 `任意`/`同上` 不报；B18 `用户说：` 与句中转述不报；B21 长句理由不报；B25 `测试用例`、`测试数据` 不报且 `Decision Basis.json` 只豁免环境词。由 Task 5 的 `test_fuzzy_words_in_expected_with_literal_stripping`、`test_input_placeholders`、`test_transcribe_prefixes_on_input_start`、`test_infeasible_reason_excuse_words`、`test_banned_env_leaked_words` 覆盖。
- B5 豁免与编号边界：`TC-5` 不误中 `TC-50`、区间 `至`/`～`/`~` 展开与反向/超跨度、结构化引用字段（`trace_refs`、`coverage_map`、refs 数组）与 `body` 同查、`Decision Basis.json` 整份豁免且不报 B5；同一字段同一缺失编号只报一次；`TC-01` 定义的 1 不误报 `TC-1`。由 Task 3 的 `test_dangling_refs_in_five_files`、`test_tc5_does_not_match_tc50_and_range_expansion`、`test_decision_basis_is_exempt_from_b5`、`test_one_issue_per_field_and_number` 覆盖。
- 订正链与只增不改：B20 第 1 条对全部 DEC 条目查、第 2 条只对订正链末端有效条目查（被 `订正 DEC-n：` 取代的旧条目豁免、`撤销 DEC-n：` 终止、同目标多入边取最大 id、语法不合或 TP 找不到静默跳过）；B27 对缺条目、改字段（含 `1` 与 `true`/`1.0` 类型不同）报错、新增与 `user_decisions` 修改允许、坏提交/坏 JSON/坏基线结构/`git` 启动失败退 2、空树与基线无该文件通过。由 Task 4 的 `test_b20_order_uses_correction_chain_tails`、`test_append_only_requires_base_and_passes_unchanged`、`test_append_only_reports_missing_and_changed_fields`、`test_baseline_empty_tree_and_missing_file_pass`、`test_baseline_errors_raise_input_error` 与 Task 6 的 `test_cmd_check_base_input_error_exit_2` 覆盖。
- 入口与报告：`--legacy-keyword` 到下一个 `-` 开头参数结束（紧跟 `--json-report` 合法）、无词/空串/纯空白词/重复选项/`-x` 开头项退 2、重复去重；`--json-report` 写六键 JSON 且 stdout 仍有人读报告、写不了退 2 且不写半截；`--rules` 带额外参数退 2、单独运行退 0 且含全部 29 条规则与词表/阈值/豁免说明；默认检查退 0/1/2 与汇总行。由 Task 6 的 `test_cmd_check_error_exit_1_and_json_report`、`test_cmd_check_json_report_write_failure_exit_2`、`test_rules_text_contains_all_rules_and_words` 与 Task 7 的 `test_default_check_dispatch_and_usage_errors`、`test_legacy_keyword_parsing`、`test_json_report_option`、`test_rules_command` 覆盖。

---

### Task 1: `tcd.report` 的 `Issue`/`Report` 与 `tcd.vocab` 规则、词表、枚举常量

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/report.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/vocab.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_report.py`

**Interfaces:**
- Consumes: 设计 `stage-design-5-2.md` 的 `公开接口清单（判据 3）`（`tcd.vocab` 追加、`tcd.report` 追加）、`输入输出契约（判据 4）` 的「报告文本与人读格式」「JSON 报告」、`数据结构（判据 8）` 的 `Issue`/`Report`/`RULES 记录`。
- Produces:
  - `tcd.report`：`Issue(file, entry_id, field, rule, level, message)`；`Issue.to_dict()`；`Report()` 及其 `issues`、`err(file, entry_id, field, rule, message)`、`warn(...)`、`has_errors`、`exit_code()`、`format_text()`、`to_json()`。既有 `EXIT_*`、`safe_text`、`prefer_utf8`、`emit`、`write_json` 行为不变。
  - `tcd.vocab`：下列全部常量（值照设计 `tcd.vocab` 追加节逐字）：
    - `RULE_TOP_LEVEL="B1"`、`RULE_UNKNOWN_FIELD="B2"`、`RULE_MISSING_FIELD="B3"`、`RULE_TYPE="B4"`、`RULE_DANGLING_REF="B5"`、`RULE_DUPLICATE_ID="B6"`、`RULE_ENGLISH_NAME="B7"`、`RULE_EMPTY_TEXT="B8"`、`RULE_ENUM="B9"`、`RULE_RISK_LEVEL="B10"`、`RULE_STRATEGY_TECH="B11"`、`RULE_VARIANT="B12"`、`RULE_ALT_SHELL="B13"`、`RULE_INFEASIBLE="B14"`、`RULE_DEC_STEP_SOURCE="B15"`、`RULE_INPUT_PLACEHOLDER="B16"`、`RULE_FUZZY_WORD="B17"`、`RULE_TRANSCRIBE="B18"`、`RULE_CHARS="B19"`、`RULE_DEC_PATTERN="B20"`、`RULE_EXCUSE_WORD="B21"`、`RULE_STRATEGY_NOTE="B22"`、`RULE_DATA_DESC="B23"`、`RULE_DATA_BODY="B24"`、`RULE_WORDS="B25"`、`RULE_LEGACY_KEYWORD="B26"`、`RULE_APPEND_ONLY="B27"`、`RULE_ID_FORMAT="B28"`、`RULE_DEC_SEQ="B29"`；`LEVEL_ERR="err"`、`LEVEL_WARN="warn"`；`RULES`（29 个 `(id, level, title, description)`，按 B1–B29 顺序）。
    - 枚举与形制：`MODEL_FORMS`、`TECHNIQUES`、`TECHNIQUE_BY_FORM`、`RISK_FORMS`、`RISK_LEVELS`、`STRENGTHS`、`TREE_VARIANTS`、`STATE_VARIANT_RE`、`BOUNDARY_METHODS`、`BOUNDARY_SIDES`、`EQUIV_STAGES`、`EQUIV_KINDS`、`SCENARIO_KINDS`、`CHANGE_SCOPES`、`ASSERTION_LAYERS`、`DEC_SOURCES`、`DEC_USER_SOURCE`、`DEC_MODEL_SOURCES`、`ENGLISH_NAME_RE`、`DEC_STEP_RE`、`DEC_CORRECTION_RE`、`DEC_REVOKE_RE`。
    - 词表与阈值：`BANNED_WORDS`、`ENV_WORDS`、`LEAKED_WORDS`、`FUZZY_WORDS`、`LITERAL_PATTERNS`、`TRANSCRIBE_PREFIXES`、`INPUT_PLACEHOLDERS`、`INFEASIBLE_SHELL`、`INFEASIBLE_EXCUSES`、`DEC_ALTERNATIVES_SHELL`、`DATA_DESCRIPTION_SHELL`、`NOTE_FILLERS`、`BODY_INLINE_MIN_LEN = 30`。
    - B20 句式：`DEC_RANGE_COUNT_BEFORE`、`DEC_RANGE_COUNT_AFTER`、`DEC_RANGE_DATA_AFTER`、`DEC_ORDER_ANCHOR`、`DEC_ORDER_ONE`、`DEC_ORDER_RANGE`、`DEC_ORDER_GROUP_FULL`、`DEC_ORDER_GROUP_HALF`、`DEC_ORDER_TP`、`DEC_ORDER_ITEM_SPLIT`。

- [ ] **Step 1: 写失败测试 `tests/test-case-design/test_report.py`**

  顶部把 `plugin/skills/test-case-design/scripts` 插入 `sys.path`，`from tcd import report, vocab`。必须含以下测试（名称与关键断言固定）：

  ```python
  class ReportTests(unittest.TestCase):
      def test_issue_to_dict_keys_and_order(self):
          issue = report.Issue("Test Case Specification.json", "TC-1",
                               "cases[0].data_refs[0]", "B5", "err", "消息")
          d = issue.to_dict()
          self.assertEqual(list(d.keys()),
                           ["file", "entry_id", "field", "rule", "level", "message"])
          self.assertEqual(d["rule"], "B5")

      def test_report_text_format_with_errors_and_warnings(self):
          rep = report.Report()
          rep.err("Test Case Specification.json", "TC-1", "cases[0].data_refs[0]",
                  "B5", "引用的编号 DATA-9 在当前六个 JSON 中没有定义。")
          rep.warn("Test Case Specification.json", "", "", "W1", "提示消息。")
          self.assertEqual(
              rep.format_text(),
              "机械检查：1 个错误，1 个提示。\n"
              "[err] B5 Test Case Specification.json TC-1 cases[0].data_refs[0]："
              "引用的编号 DATA-9 在当前六个 JSON 中没有定义。\n"
              "\n[提示]\n"
              "[warn] W1 Test Case Specification.json - -：提示消息。\n",
          )

      def test_report_text_empty_and_warn_only(self):
          # 空 Report：只有 "机械检查：0 个错误，0 个提示。\n"；无 [提示]
          # 仅 warn：第一行 "机械检查：0 个错误，1 个提示。\n"，空行后 "[提示]" 行，无 [err]
          # 仅 err：不出现 "[提示]"

      def test_report_exit_code_and_to_json(self):
          # 无 issue：has_errors False、exit_code() == 0、to_json() == {"issues": []}
          # 仅 warn：has_errors False、exit_code() == 0、to_json()["issues"][0]["level"] == "warn"
          # 有 err（可同时有 warn）：has_errors True、exit_code() == 1

  class VocabTests(unittest.TestCase):
      def test_rules_registry_matches_constants(self):
          # [r[0] for r in vocab.RULES] == [f"B{i}" for i in range(1, 30)]
          # 每条 len(r) == 4、r[1] == "err"、title 与 description 非空字符串
          # 所有 RULE_* 常量值集合 == 注册表 id 集合，且常量个数 29（无重复值）
          # B5 与 B20 的 id 逐字为 "B5"、"B20"（防上游名称漂移）

      def test_vocab_enums_and_patterns(self):
          # 逐项断言设计里的元组/映射值：MODEL_FORMS 七值按设计顺序；
          # TECHNIQUE_BY_FORM 七个键值；RISK_FORMS == ("分类树","组合","状态转移")；
          # STRENGTHS == ("完全组合","成对","单一选择","基本选择")；
          # ENGLISH_NAME_RE.fullmatch("file_not_utf8") 真、fullmatch("tc_1_x") 真（形制不另查编号）、
          #   fullmatch("File")/fullmatch("1tc")/fullmatch("tc-1")/fullmatch("") 假；
          # DEC_STEP_RE.fullmatch("第 0 步")/("第 6 步") 真、("第 7 步")/("第 0步") 假；
          # DEC_CORRECTION_RE.match("订正 DEC-12：...").group(1) == "12"；
          # DEC_REVOKE_RE.match("撤销 DEC-3：...").group(1) == "3"；
          # STATE_VARIANT_RE 对 "全状态"/"全转移"/"0-switch"/"2-switch" 真，
          #   对 "N-switch"/"1-switchx"/"01-switch" 假

      def test_vocab_word_lists(self):
          # 逐项断言：BANNED_WORDS 长度 17 且包含 测试条件/测试的证据/被测对象/
          #   覆盖目标/测试脚本/测试用例文档/正确用例/逐条方式/测试完备性准则/
          #   未定义行为/未指定功能/优先级，且不含 测试用例、测试数据；
          # ENV_WORDS == ("WSL2","Docker","本机 Windows")；
          # LEAKED_WORDS == ("references/","GB/T","TD1","TD2","TD3","TD4")；
          # FUZZY_WORDS == ("尽量","合理地","合理即可","当成答案")；
          # TRANSCRIBE_PREFIXES == ("用户提出：","用户提出:","用户要求：","用户要求:")；
          # INPUT_PLACEHOLDERS、INFEASIBLE_SHELL、INFEASIBLE_EXCUSES（17 个）、
          # DEC_ALTERNATIVES_SHELL、DATA_DESCRIPTION_SHELL、NOTE_FILLERS 与设计逐字一致；
          # LITERAL_PATTERNS 4 条；BODY_INLINE_MIN_LEN == 30

      def test_vocab_dec_patterns(self):
          # B20 正则按设计能匹配：
          # DEC_RANGE_COUNT_BEFORE: "共 3 条用例，TC-1 至 TC-3" -> (3,1,3)
          # DEC_RANGE_COUNT_AFTER: "TC-4 至 TC-6 共 3 条" -> (4,6,3)
          # DEC_RANGE_DATA_AFTER: "DATA-1 至 DATA-2 共 2 条" -> (1,2,2)
          # DEC_ORDER_ANCHOR 匹配 "顺序为：" 与 "顺序为:"
          # DEC_ORDER_GROUP_FULL/HALF 匹配 "甲（TC-1、TC-2）" 与 "甲(TC-1)"
  ```

- [ ] **Step 2: 运行测试确认失败**：`python tests/test-case-design/test_report.py`，期望 `ImportError` 或 `AttributeError`（`Issue`/`Report`/`RULES` 未定义）。

- [ ] **Step 3: 实现 `vocab.py` 与 `report.py`**

  `vocab.py` 只放纯常量与编译后的 `re.Pattern`（不导入其它 `tcd` 模块）。`RULES` 的 29 条 `title` 用规则短名、`description` 写一行判定与改法要点（照设计 `处理逻辑与判断顺序` 各 B 规则标题与首句；B5 写「`Decision Basis.json` 整份豁免」、B20 写「第 2 条只查订正链末端有效条目」、B27 写「给出 `--base` 才查」）。词条与操作符照设计逐字，不增删、不改顺序。

  `report.py` 增加 `Issue`、`Report`：`Issue` 用普通类或 `__slots__` 保存六个字符串字段；`to_dict` 按下发顺序构造字典。`Report.format_text` 用 `"\n".join(lines) + "\n"`；`err`/`warn` 构造 `Issue` 并追加到 `self.issues`；`has_errors` 为属性；`exit_code` 返回 `EXIT_ISSUES`/`EXIT_OK`；`to_json` 返回 `{"issues": [i.to_dict() for i in self.issues]}`。不改既有函数签名与行为。

- [ ] **Step 4: 运行测试确认通过**：`python tests/test-case-design/test_report.py` 全绿；另跑 `python tests/test-case-design/test_tcd_foundation.py` 与 `python tests/test-case-design/test_numbering.py` 确认未回归。

- [ ] **Step 5: 提交**：`git -C C:/Study/shared-skills/.claude/worktrees/stage-5 add -- plugin/skills/test-case-design/scripts/tcd/report.py plugin/skills/test-case-design/scripts/tcd/vocab.py tests/test-case-design/test_report.py`，提交信息 `feat(test-case-design): 新增 Issue/Report 报告结构与规则词表常量`（带 `--no-verify`，无署名，报告中注明）。

---

### Task 2: `loader.iter_string_fields` 与 `checks/schema.py`（B1–B4、B6–B12、B28、B29）

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/loader.py`
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/__init__.py`（本任务只写模块文档字符串，Task 6 再补命令函数）
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/schema.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_schema.py`

**Interfaces:**
- Consumes: 设计 `stage-design-5-2.md` 的 `tcd.loader` 追加（`iter_string_fields`）、`输入输出契约` 的「字段路径与条目 id 约定」「`loader` 追加接口契约」、`处理逻辑与判断顺序` 的 `schema.run` 全部 29 条中归本任务的 B1–B4、B6–B12、B28、B29、字段表与 `数据结构` 的规格表说明。
- Produces:
  - `tcd.loader.iter_string_fields(docs: Docs, files: Optional[Sequence[str]] = None, include_keys: bool = False) -> Iterator[tuple[str, str, str, str]]`。
  - `tcd.checks.schema` 公开规格表（`_rules` 在 Task 6 读取，命名固定）：
    - `Field = namedtuple("Field", ("name", "type", "required", "non_empty", "enum"))`；`type` 取 `"string"`/`"number"`/`"boolean"`/`"array"`/`"object"`；`enum` 为 `tuple[str, ...]` 或 `None`。
    - `TOP_LEVEL: dict[str, tuple[str, ...]]`：六份文件 → 允许且必填的顶层键（顺序照设计 B1 表）。
    - `MODEL_COMMON_FIELDS: tuple[Field, ...]`：`id`、`english_name`、`goal`（`non_empty=True`）、`model_form`（`enum=vocab.MODEL_FORMS`）、`strategy`（`object`）。
    - `MODEL_FORM_FIELDS: dict[str, tuple[Field, ...]]`：七形态 → 额外字段（含 `risk_level` 为 `required=True, enum=vocab.RISK_LEVELS` 仅三门、`strength`、`base_values` 为 `required=False, type="object"` 等，全照设计字段表）。
    - `OBJECT_FIELDS: dict[str, tuple[Field, ...]]`，键固定为：`"strategy"`、`"model_trace"`、`"coverage_items"`、`"trace_refs"`、`"cases"`、`"coverage_map"`、`"procedures"`、`"data_items"`、`"environment_items"`、`"decisions"`、`"transitions"`、`"condition_stubs"`、`"action_stubs"`、`"rules"`、`"tree_node"`、`"equiv_classes"`、`"parameters"`、`"constraints"`、`"boundary_classes"`、`"boundaries"`、`"actors"`、`"steps"`、`"scenarios"`；每个 `Field` 的 `required`/`non_empty`/`enum` 照设计字段表（`infeasible_reason` 不在表里设非空或枚举，`merged_note`/`guard`/`body`/`note`/`variant`/`common_preconditions` 允许 `""`，`target_value` 为 `required=False, type="number"`，`base_values` 同理）。
    - `run(docs: loader.Docs, rep: report.Report) -> None`：实现 B1–B4、B6–B12、B28、B29（B5、B13–B27 不归本模块）。
  - `checks/__init__.py` 本任务只有一行模块文档字符串，不导入子模块（保证包可导入且无循环）。

- [ ] **Step 1: 写失败测试 `tests/test-case-design/test_checks_schema.py`**

  辅助：`SCRIPTS` 插入 `sys.path`，导入 `tcd.loader`、`tcd.report`、`tcd.checks.schema`；`write_docs(tmp, extra_or_override)` 写六份最小合法 JSON（必须通过 5-2 全部规则：一份状态转移模型 + 一条 `model_trace`；一条 TCOV（`trace_refs` 指向 TM-1/T1）、一条 TC、`common_preconditions: ""`、一条 coverage_map；一条 TP（`executor: "脚本"`、`change_scope: "只读"`、`ordered_tc_refs: ["TC-1"]`）；一条 DATA；一条 ENV；`user_decisions: []`、`model_decisions` 一条合法 6 键 `DEC-1`）；`run_schema(files)` 写临时目录、`load`、`schema.run(docs, rep)`，返回 `[(i.rule, i.file, i.entry_id, i.field, i.message) ...]`。每个测试可改/删某份字段后断言对应规则的命中与不命中。必须含以下测试（名称固定）：

  - `test_minimal_valid_docs_have_no_issues`：最小合法六份 → `schema.run` 零 issue。
  - `test_top_level_whitelist_missing_unknown_and_non_object`：B1 命中未知顶层键、缺必填键、顶层是数组/字符串（顶层非对象报 B1 且不崩、不再报对象规则）。
  - `test_unknown_and_missing_object_fields`：B2 未知字段（如 `procedures` 写 `stop_condition`、`coverage_map` 写 `english_name`）、B3 缺必填（如 `cases[0]` 删 `expected`、`data_items[0]` 删 `body`）、`coverage_map[0]` 非对象报 B4、`model_trace[0]` 缺 `basis` 报 B3；断言 `entry_id` 归属（TCOV/TC/DEC 有 id，model_trace/coverage_map 为 `""`）。
  - `test_field_types_and_bool_is_not_number`：B4 命中字符串写 number、`valid: "true"`、边界值 `min: true`（bool 不算 number）、数组元素类型（`cases[0].data_refs: ["DATA-1", 2]` 报 B4 在 `cases[0].data_refs[1]`）、`trace_refs` 元素非对象；类型错后不继续报深层规则。
  - `test_non_empty_text_fields_and_model_inner_ids`：B8 命中 `goal: "  "`、`strategy.note: ""`、`transitions[0].id: ""`、`rules[0].id: ""`、`tree.children[0].id: ""`、`boundaries[0].id: ""`、`DEC.alternatives: " "`；schema.run 不报 `DEC.alternatives: ""`（B8 报，而 B13 归 decisions）、`step: ""`（归 B15）、`infeasible_reason: ""`、`model_trace[0].note: ""`、`guard: ""`、`merged_note: ""`、`body: ""`。
  - `test_enums_strict_full_equality`：B9 命中 `executor: "脚本（说明）"`、`change_scope: "只读 "`、`assertion_layer: "落在输出上。"`、`model_form: "状态转换"`、`boundary_method: "二值"`、`side: "Lower"`、等价类 `stage`/`kind`、场景 `kind`、`source: "用户"`；`techniques` 值不在七门里的类型正确字符串由 B11 报（见下）。
  - `test_risk_level_conditional_and_whitelist`：三门模型缺 `risk_level` 只报 B10（不报 B3）、值 `"很高"` 报 B10；四门模型写 `risk_level: "高"` 报 B2；`model_form` 非法时只按公共字段表检查（只报 B9），不查形态专属键与 `risk_level`、不报 B10，也不查 `techniques` 取值；非法形态模型若写了形态专属键（如 `states`），该键因不在公共字段表内由 B2 报未知字段。
  - `test_strategy_techniques_and_variants`：B11 命中 `techniques: []`、`["判定表测试"]`（形态状态转移）、`["状态转移测试","组合测试"]`；B2 命中 `strategy` 写 `required_coverage`；B12 命中状态转移 `variant: "N-switch"`/`"1-switchx"`、分类树 `variant: "全状态"`、判定表 `variant: "0-switch"`、组合 `variant: "成对"`、组合 `strength: "成对测试"`；合法值（状态转移 `"2-switch"`、分类树 `"最小化"`、组合 `strength: "完全组合"` 且 `variant: ""`）不报。组合的 `base_values` 可选（不写不报）。
  - `test_model_form_whitelists`：七形态各自的专属字段允许、写成其他形态字段报 B2（如状态转移写 `tree`、等价类写 `events`、组合写 `boundary_method`）；`判定表` `rules` 5 键中写 `infeasible` 报 B2；`等价类` `classes` 5 键含 `stage/group/kind/condition`，写 `param` 报 B2；`边界值` `classes` 写 `min/max/step/param` 6 键；模型 `tree` 递归节点白名单与 `children` 元素类型。
  - `test_entry_id_format_duplicates_and_english_names`：B28 命中 `TC-01`、`TC-0`、`TC-abc`、`TM-1x`、`DEC-01`；B6 命中同数组重复 `TC-1`、跨 `user_decisions`/`model_decisions` 重复 `DEC-1`（`file` 为第二次出现文件、`entry_id` 为重复 id、消息含两处「文件名 数组[i]」路径）；B7 命中 `english_name: "Bad"`、`"tc_1_x"` 合法通过形制（见设计：形制只按正则，不另查编号）、空串报 B7 不报 B8；同类重复 `english_name` 第二次报 B7、不同类同名不报。
  - `test_dec_contiguity`：B29 命中缺号（`DEC-1`、`DEC-3`）、最大号大于条数（`DEC-1`、`DEC-2`、`DEC-4`）、重复 id（`DEC-1` 两次）、含非法 id（`DEC-01`）导致的失配；`field == "user_decisions/model_decisions"`、`entry_id == ""`、`file == "Decision Basis.json"`；`[]` 与 `[]` 通过；跨两数组 `DEC-1`/`DEC-2` 通过。
  - `test_iter_string_fields_paths_entry_ids_and_keys`：直接测 `loader.iter_string_fields`：路径（`cases[0].input`、`models[0].strategy.note`、`coverage_items[0].trace_refs[0].tm_ref`）、`entry_id`（条目内取条目 `id`，`model_trace`/`coverage_map`/顶层为 `""`，模型内部对象如 `transitions[0].action` 仍取所属 `TM-1` 而不是 `T1`）、`include_keys=True` 产出键名路径 `cases[0].<input>`、`files` 子集顺序、顶层非对象不崩。

- [ ] **Step 2: 运行测试确认失败**：`python tests/test-case-design/test_checks_schema.py`，期望 `ModuleNotFoundError` 或 `AttributeError`。

- [ ] **Step 3: 实现**

  1. `loader.py` 追加 `iter_string_fields`：按设计契约递归；维护 `entry_id`：进入顶层字典某键时若该键在 `_ENTRY_SOURCES` 的数组名集合且值为列表，逐元素判断是否字典且 `id` 为 `str`，是则以该 id 作为该元素子树 `entry_id`，并向下传递不再改写；`include_keys=True` 时在递归字典值之前产出每个键名 `(file, f"{path}.<{key}>" if path else f"<{key}>", key, entry_id)`（顶层键名路径 `<models>` 形式；测试断言 `cases[0].<input>`）。完全复用 `_ENTRY_SOURCES` 中的数组名常量，不新增前缀字面量。
  2. `checks/schema.py`：先定义 `Field` 与全部规格表（值照设计字段表与 `vocab` 枚举），表内枚举写 `vocab.MODEL_FORMS` 等对象，不复制字面量。`run(docs, rep)` 按设计 `schema.run` 的顺序实现：按 `loader.SIX_FILES` 顺序逐文件检查顶层（B1）→ 各对象遍历（B2/B3/B4/B8/B9/B10/B11/B12/B28）→ 六份扫完后 B6、B7、B29。公共遍历函数处理：对象未知/缺失/类型；`models[]` 条件表（`model_form` 合法才按 `MODEL_FORM_FIELDS` 查专属键；非法只查公共字段）；`tree` 递归（每级对象按 `OBJECT_FIELDS["tree_node"]` 并以 `children` 为子数组）；`strategy`；数组元素类型检查。必填检查对 `risk_level` 特殊：形态属 `RISK_FORMS` 时跳过 B3 留给 B10；形态非风险四门时 `risk_level` 不在允许键集内由 B2 报未知。类型判定：`number` 排除 `bool`。消息照设计要点（测试不逐字断言长消息时可断言关键字与字段/规则/entry_id；测试文件里按上述断言点写具体断言）。B6/B7/B28/B29 单独在全部文件遍历后执行，路径与 `entry_id` 照设计约定。不改 `loader.load` 及既有函数。
  
- [ ] **Step 4: 运行测试确认通过**：`python tests/test-case-design/test_checks_schema.py`、`python tests/test-case-design/test_tcd_foundation.py` 全绿；`grep -n '"[A-Z]*-"' plugin/skills/test-case-design/scripts/tcd/loader.py` 不应新增命中（`loader` 无前缀字面量）。

- [ ] **Step 5: 提交**：显式添加 `loader.py`、`checks/__init__.py`、`checks/schema.py`、`tests/test-case-design/test_checks_schema.py`，信息 `feat(test-case-design): 实现字段白名单枚举与编号基础检查`（带 `--no-verify`，无署名）。

---

### Task 3: `checks/_shared.py` 与 `checks/refs.py`（B5）

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/_shared.py`
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/refs.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_refs.py`

**Interfaces:**
- Consumes: 设计 `stage-design-5-2.md` 的 `checks 包内私有辅助契约`、`refs.run`、B5 判定、`_shared` 各函数（`type_name`、`norm_text`、`json_same`、`infeasible_problem`、`decision_tails` 的契约见设计的 `checks 包内私有辅助契约` 与 `text.run` 第 1 条、`decisions.run` B27/B20）。
- Produces:
  - `checks._shared.type_name(value: Any) -> str`：`null`/`boolean`/`number`/`string`/`array`/`object`。
  - `checks._shared.norm_text(text: str) -> str`：`text.replace("\r\n", "\n").strip()`。
  - `checks._shared.json_same(a: Any, b: Any) -> bool`：严格类型深比较（bool 与 int 不等，int 与 float 类型不同不等；dict 键集与值、list 顺序与元素递归）。
  - `checks._shared.infeasible_problem(value: str) -> Optional[tuple[str, str]]`：按设计 `text.run` 第 1 条返回 `(vocab.RULE_INFEASIBLE, msg)`、`(vocab.RULE_EXCUSE_WORD, msg)` 或 `None`。
  - `checks._shared.decision_tails(docs: loader.Docs) -> list[loader.Entry]`：按设计 `checks 包内私有辅助契约` 的 4 步。
  - `checks.refs.run(docs: loader.Docs, rep: report.Report) -> None`：B5。

- [ ] **Step 1: 写失败测试 `tests/test-case-design/test_checks_refs.py`**

  辅助同上（本地最小合法六份 JSON + `run_refs(changes)` 返回 issue 列表；`refs.run` 只跑 B5，因此 fixture 只要求文本/引用形态合法，但为了后续复用保持结构正确）。必须含以下测试（名称固定）：

  - `test_dangling_refs_in_five_files`：在 `cases[0].input` 写 `按 DATA-9 取` 报 B5（file=Case、entry_id=TC-1、field=`cases[0].input`、消息含 `DATA-9`）；在 `procedures[0].startup` 写 `按 ENV-5` 报 B5；在 `coverage_items[0].trace_refs[0].element_ids` 写 `["TM-2"]` 报 B5（结构化引用走同一扫描）；在 `data_items[0].description` 写 `见 TC-7` 报 B5；在 `models[0].goal` 写 `TM-8` 报 B5；在 `cases[0].data_refs` 写 `["DATA-2"]` 且未定义报 B5。
  - `test_tc5_does_not_match_tc50_and_range_expansion`：定义 `TC-1`、`TC-2`、`TC-3`、`TC-50`；文本 `见 TC-5` 报 B5 缺 `TC-5`，`见 TC-50` 不报；文本 `TC-1 至 TC-3` 不报；`TC-1 至 TC-4` 只报缺 `TC-4`；`TC-1～TC-2`、`TC-1~TC-2` 不报；反向 `TC-3 至 TC-1` 只留端点 3、1（均定义）不报、不展开出 2；跨度超 `loader.RANGE_SPAN_MAX`（如 `TC-1 至 TC-20000`）不展开（只留端点 1 与 20000，报缺 `TC-20000`，不报中间的编号）。
  - `test_decision_basis_is_exempt_from_b5`：`Decision Basis.json` 的 `decision`/`rationale`/`alternatives` 写不存在的 `TC-99`、`DATA-99`、`ENV-99`、`TP-99`、`TM-99`、`TCOV-99`、`DEC-99` 均不产生 B5；同文本在五份之一里仍报。
  - `test_one_issue_per_field_and_number`：同一 `cases[0].expected` 写两遍 `DS-?` 不适用，用 `DATA-9 与 DATA-9` 只报一条 `DATA-9`；同一字段写 `DATA-9 与 ENV-8` 报两条；同一缺失编号在两个字段各报一条。
  - `test_defined_numbers_normalize_leading_zero`：某条 TC 的 `id` 写成 `TC-01`（B28 不归本测试）时，文本 `见 TC-1` 不报 B5（定义编号按 `(\d+)` 归一为 1）；文本 `见 TC-2` 报缺 `TC-2`。
  - `test_refs_only_scan_string_values_not_keys`：把键名改成含 `TC-9` 的未知键不产生 B5（`iter_string_fields` 默认不扫键名）。

- [ ] **Step 2: 运行测试确认失败**：`python tests/test-case-design/test_checks_refs.py` 失败。

- [ ] **Step 3: 实现**

  1. `_shared.py` 先实现 `type_name`、`norm_text`、`json_same`、`infeasible_problem`（照设计 `text.run` 第 1 条：空串 `None`；`strip()==""` 返回 B14；`strip()` 在 `vocab.INFEASIBLE_SHELL` 返回 B14；`strip().rstrip("。.！!").strip()` 在 `vocab.INFEASIBLE_EXCUSES` 返回 B21；否则 `None`。消息照设计）与 `decision_tails`（照设计 4 步，用 `vocab.PREFIX_DEC`、`vocab.DEC_CORRECTION_RE`、`vocab.DEC_REVOKE_RE`，返回 `loader.Entry` 列表）。
  2. `refs.py`：私有 `_defined_numbers(docs, prefix)`；`run` 按设计 4 步，用 `loader.iter_string_fields(docs, five_files)`（`five_files = [f for f in loader.SIX_FILES if f != loader.FILE_DECISION]`）与 `loader.ref_numbers`、`loader.defined_numbers` 不存在（自算）。每 `(prefix, missing_number)` 报一条 B5，`rep.err(file, entry_id, path, vocab.RULE_DANGLING_REF, f"引用的编号 {prefix}{num} 在当前六个 JSON 中没有定义")`。
  3. 私有函数名以 `_` 开头；`_shared` 不导入 `checks` 其它子模块。

- [ ] **Step 4: 运行测试确认通过**：`python tests/test-case-design/test_checks_refs.py`、`python tests/test-case-design/test_checks_schema.py` 全绿。

- [ ] **Step 5: 提交**：显式添加 `checks/_shared.py`、`checks/refs.py`、`tests/test-case-design/test_checks_refs.py`，信息 `feat(test-case-design): 实现文本编号悬空检查与包内共享辅助`（带 `--no-verify`，无署名）。

---

### Task 4: `checks/decisions.py`（B13、B15、B20、B27 与基线读取）

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/decisions.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_decisions.py`

**Interfaces:**
- Consumes: 设计 `stage-design-5-2.md` 的 `decisions.run` 小节、`checks 包内私有辅助契约` 的 `decisions._read_baseline_json`、`B13`/`B15`/`B20`/`B27` 判定、`_shared.decision_tails` 与 `_shared.json_same`。
- Produces:
  - `checks.decisions.run(docs: loader.Docs, rep: report.Report, baseline: Optional[list[Any]]) -> None`：`baseline` 为 `None` 时不跑 B27，否则为已校验的基线 `model_decisions` 列表。
  - `checks.decisions._baseline_model_decisions(root: Path, base: str) -> Optional[list[Any]]`：调 `_read_baseline_json` 并校验基线 `model_decisions` 结构（不是字典/不是列表/条目非字典或缺字符串 id/重复 id 均抛 `loader.InputError`，消息照设计）。
  - `checks.decisions._read_baseline_json(root: Path, file_name: str, revision: str) -> Optional[Any]`：照设计 5 步（含 `subprocess.run` 的 `OSError` 捕获转 `loader.InputError`；`cat-file -t` 判 commit/tree；`cat-file -e` 判文件不存在返回 `None`；`show` 取 bytes 后 UTF-8 与 JSON 解析失败抛 `InputError`）。

- [ ] **Step 1: 写失败测试 `tests/test-case-design/test_checks_decisions.py`**

  辅助：本地写六份最小合法 JSON（需 `Test Procedure Specification.json` 的 `procedures[0]` 可配 `ordered_tc_refs`；`cases` 定义 `TC-1`、`TC-2` 以便 TP 引用）；`run_decisions(files, baseline=None)` 写临时目录、`load`、`decisions.run(docs, rep, baseline)` 返回 issue 列表；`git_repo_with(files)` 在临时目录 `git init`、写文件、`git -c user.name=t -c user.email=t@example.com add`、`commit`，返回 `(root, head_sha)`（用 `subprocess.run(..., check=True, capture_output=True)`，Windows 下命令用 `["git", "-C", str(root), ...]`）。必须含以下测试（名称固定）：

  - `test_alternatives_shell_and_same_as_decision`：B13 命中 `alternatives: "无"`、`"没有"`、`"无其他"`、`"N/A"`、`"-"`、`" 无 "`；`alternatives` 去空白后等于 `decision` 报 B13；`alternatives: "只此一种：用户已指定唯一接口"` 不报；`alternatives: ""` 只报 B8 不报 B13（`run` 不跑 schema，因此本测试对空串断言 `run` 不报 B13；B8 归 schema）。
  - `test_step_format_and_source_ownership`：B15 命中 `step: "第 7 步"`、`"第0步"`、`"第 0步"`、`""`；`"第 0 步"`…`"第 6 步"` 不报；`user_decisions` 中 `source: "技能定的"` 报 B15、`"用户给的"` 不报；`model_decisions` 中 `source: "用户给的"` 报 B15、`"技能定的"`/`"从测试项推的"` 不报；`source: "foo"` 不报 B15（B9 归 schema）。
  - `test_b20_range_count_patterns`：第 1 条全量查（包括被订正/撤销的旧条目）：`decision` 写 `共 3 条用例，TC-1 至 TC-5` 报实为 5 不是 3；`TC-1 至 TC-5 共 3 条` 同样报；`DATA-1 至 DATA-2 共 3 条` 报实为 2 不是 3；`共 3 条用例，TC-1 至 TC-3` 不报；反向 `TC-5 至 TC-1 共 3 条` 跳过；超跨度 `TC-1 至 TC-20000 共 3 条` 跳过。
  - `test_b20_order_matches_tp_ordered_tc_refs`：TP-1 `ordered_tc_refs: ["TC-1","TC-2"]`，DEC 独立条目 `decision: "TP-1 顺序为：甲（TC-1、TC-2）。"` 不报；`"TP-1 顺序为：甲（TC-2、TC-1）。"` 报 B20 第 1 项不一致（消息含 `第 1 项`、`TC-2`、`TC-1`）；`"TP-1 顺序为：甲（TC-1）。"` 报规程栏多出 `TC-2`；`"TP-1 顺序为：甲（TC-1、TC-2）→乙（TC-3）。"` 报「决定」里多出 `TC-3`；区间写法 `TP-1 顺序为：甲（TC-1 至 TC-2）` 展开后与 `["TC-1","TC-2"]` 一致不报；半角括号 `TP-1 顺序为：甲(TC-1、TC-2)` 与 `～`/`~` 也认；以下均静默跳过不报：同时出现两个 `TP-n`（`"TP-1 TP-2 顺序为：甲（TC-1、TC-2）。"`）、TP 不存在（`"TP-9 顺序为：甲（TC-1、TC-2）。"`）、`"TP-1 顺序为：甲（约 TC-1）。"`（括号内混非列表文字）、`"TP-1 顺序为：TC-9 甲（TC-1、TC-2）。"`（括号外写编号）、`"TP-1 顺序为：。"`（尾部为空）、`"TP-1 顺序为：甲（TC-1、TC-2"` 未闭合、`"顺序为：甲（TC-1、TC-2）。"`（无 `TP-n`），以及用「、」连接多个括号组（`"TP-1 顺序为：甲（TC-1、TC-2）、乙（TC-3）。"`，不是 `→` 切组）。
  - `test_b20_order_uses_correction_chain_tails`：TP-1 顺序 `["TC-1","TC-2"]`。
    - 独立条目 `DEC-1` 写错顺序 `TP-1 顺序为：（TC-2、TC-1）。` 报 B20。
    - 链 `DEC-1` 错顺序、`DEC-2` 写 `订正 DEC-1：TP-1 顺序改为（TC-2、TC-1）。`（不含锚点「顺序为」）：`DEC-1` 被订正是目标、不检查，`DEC-2` 是按「顺序为」锚点跳过的订正末端，故不报。
    - 链 `DEC-1` 错顺序、`DEC-2` 写 `订正 DEC-1：TP-1 顺序为：（TC-2、TC-1）。`：`DEC-1` 豁免，`DEC-2` 为有效末端并报 B20（`entry_id` 为 `DEC-2`）。
    - `DEC-1` 错顺序、`DEC-2` 写 `撤销 DEC-1：TP-1 原约定作废，顺序为：（TC-2、TC-1）。`、`DEC-3` 写含错顺序的 `撤销 DEC-2：TP-1 原约定作废，顺序为：（TC-2、TC-1）。`：`DEC-1` 被订正为目标、`DEC-2` 为目标且已撤销、`DEC-3` 自身是撤销条目，三者都不报。
    - 链 `DEC-1` 错顺序 ← `DEC-2` 订正 ← `DEC-3` 订正（`DEC-3` 写错顺序且含锚点，如 `订正 DEC-2：TP-1 顺序为：（TC-2、TC-1）。`）：只有 `DEC-3` 是末端并报 B20，`DEC-1`、`DEC-2` 不报。
    - 同目标多入边：`DEC-1` 错顺序，`DEC-4` 与 `DEC-5` 都订正 `DEC-1`（两条都无锚点，仅验证 `DEC-1` 不报、`DEC-4`/`DEC-5` 是有效条目；另一条 `DEC-6` 订正 `DEC-1` 且含错顺序锚点 `订正 DEC-1：TP-1 顺序为：（TC-2、TC-1）。`，`DEC-7` 也订正 `DEC-1` 且不含锚点：两者仍都按有效末端检查，`DEC-6` 报 B20）。
  - `test_append_only_requires_base_and_passes_unchanged`：`git_repo_with` 提交六份后 `docs = load(root)`；`baseline = decisions._baseline_model_decisions(root, head_sha)`；`run(docs, rep, baseline)` 不报 B27；`run(docs, rep, None)` 不报 B27（不给基线不跑）。
  - `test_append_only_reports_missing_and_changed_fields`：基线后改工作区文件再 `load`（无需再提交）：删一条 `model_decisions` 报 B27（`field="model_decisions"`，消息含 id 与「不能删除」）；把 `decision` 改一个字报 B27（`field="model_decisions[<当前下标>]"`、消息列改动字段名）；把 `rationale` 的 `"1"` 改成 `"1.0"` 或 `true` 改 `1` 报 B27（类型严格）；新增一条 `model_decisions` 不报；修改 `user_decisions` 的 `decision` 不报；同时改两个字段一条 issue 列出两字段名。
  - `test_baseline_empty_tree_and_missing_file_pass`：仓库提交不含 `Decision Basis.json` 的首个提交，`_baseline_model_decisions(root, first_sha)` 返回 `None`（或空基线）；空树 `4b825dc642cb6eb9a060e54bf8d69288fbee4904` 返回 `None`；随后 `run(docs, rep, None)` 不报。
  - `test_baseline_errors_raise_input_error`：`_baseline_model_decisions(root, "deadbeefdeadbeef")` 抛 `loader.InputError`；非 git 目录的临时目录抛 `InputError`；`base` 以 `-` 开头抛 `InputError`；基线提交里 `Decision Basis.json` 是坏 JSON 抛 `InputError`（消息含 `不是合法 JSON`）；基线 `model_decisions` 不是列表 / 条目缺 `id` / 重复 `id` 各抛 `InputError`；用 `unittest.mock.patch("subprocess.run", side_effect=FileNotFoundError("git"))` 调 `_read_baseline_json` 抛 `InputError`（`git` 启动失败转 2）。

- [ ] **Step 2: 运行测试确认失败**：`python tests/test-case-design/test_checks_decisions.py` 失败。

- [ ] **Step 3: 实现 `checks/decisions.py`**

  按设计实现 `run`（B13、B15、B27、B20 第 1/2 条）与两个私有函数。顺序：先遍历两数组做 B13/B15，再做 B27（`baseline is not None`），再做 B20 第 1 条（全部 DEC）与第 2 条（`_shared.decision_tails(docs)`）。`_read_baseline_json` 用 `subprocess.run([...], capture_output=True)`，所有调用包 `try/except OSError` 转 `InputError`；输出用 `bytes` 再 UTF-8 解码（`errors="strict"`，`UnicodeDecodeError` 转 `InputError("基线的 <file_name> 不是 UTF-8")`）。B27 字段改动列表按六键顺序 `id`、`step`、`decision`、`alternatives`、`rationale`、`source` 过滤出 `not _shared.json_same(current.get(k), base.get(k))`。B20 第 2 条解析严格按设计与 `vocab` 正则，参数不合法静默跳过，绝不抛异常。

- [ ] **Step 4: 运行测试确认通过**：`python tests/test-case-design/test_checks_decisions.py`、`python tests/test-case-design/test_checks_refs.py` 全绿。

- [ ] **Step 5: 提交**：显式添加 `checks/decisions.py`、`tests/test-case-design/test_checks_decisions.py`，信息 `feat(test-case-design): 实现决策依据检查、订正链与只增不改`（带 `--no-verify`，无署名）。

---

### Task 5: `checks/text.py`（B14、B16–B19、B21–B25）

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/text.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_text.py`

**Interfaces:**
- Consumes: 设计 `stage-design-5-2.md` 的 `text.run` 第 1～9 条、`_shared.infeasible_problem`、`_shared.norm_text`、`loader.iter_string_fields`（`include_keys=True` 供 B19）。
- Produces: `checks.text.run(docs: loader.Docs, rep: report.Report) -> None`：依次执行 B14/B21、B16、B17、B18、B22、B23、B24、B25、B19（顺序照设计，B19 最后）。

- [ ] **Step 1: 写失败测试 `tests/test-case-design/test_checks_text.py`**

  辅助：本地最小合法六份（把六份当纯数据构造，`run_text(files)` 写临时目录、`load`、`text.run(docs, rep)` 返回 issue 列表；本测试只跑 `text.run`，不要求其他规则通过）。必须含以下测试（名称固定）：

  - `test_infeasible_reason_shell_and_whitespace`：TCOV 的 `infeasible_reason` 为 `""` 不报；`" "`/`"\n\t"` 报 B14；`"无"`、`"没有"`、`"不适用"`、`"N/A"`、`"n/a"`、`" 无 "` 报 B14；`" 无其他做法，因为用户已指定"`（整串不等于空壳词）不报 B14；判定表模型 `rules[j].infeasible_reason` 同样命中，`entry_id` 取所属模型 `TM-n`、`field` 为 `models[i].rules[j].infeasible_reason`。
  - `test_infeasible_reason_excuse_words`：`"不好测"`、`"难测"`、`"太麻烦"`、`"工作量大"`、`"成本太高"`、`"成本过高"`、`"优先级低"`、`"风险低"`、`"低风险"`、`"不重要"`、`"暂时不测"`、`"暂不测试"`、`"后续再补"`、`"以后再说"`、`"不需要测"`、`"没必要测"`、`"麻烦"` 直写或带 `。`/`！`/`.`/`!` 或前后空白报 B21；`"这个分支不好测，因为依赖外部服务且无法构造"`（长句）不报；两处（TCOV 与 rules）都生效。
  - `test_input_placeholders`：`"待定"`、`" 待定 "`、`"待定。"`、`"略"`、`"略。"`、`"TBD"`、`"tbd"`、`"Todo"` 报 B16；`"任意有效值"`、`"同上"`、`"待定值"`、`"TBDX"`、`"待定。。"`（只去末尾一个句号，剩 `待定。` 不等于词表）、`"TODO."`（只剥离中文句号 `。`，保留 ASCII 句点后不等于词表）不报 B16。
  - `test_fuzzy_words_in_expected_with_literal_stripping`：`expected` 直接含 `尽量`、`合理地`、`合理即可`、`当成答案` 各报 B17（每词一条）；`"参数不适当"`（被英文双引号包住）、`` `尽量` ``、`「合理地」`、`“当成答案”` 被剥离后不报；未配对引号里的 `尽量` 仍报；`"返回不合理的结果"`、`"处理不适当输入"` 不报（词表不含裸 `合理`/`适当`）；跨行的 `` `a\n尽量` `` 不剥（`[^`\n]+` 不配跨行）仍报 `尽量`；其他字段（`input`/`goal`）里的 `尽量` 不报。
  - `test_transcribe_prefixes_on_input_start`：`input` 以 `用户提出：`、`用户提出:`、`用户要求：`、`用户要求:` 开头（含前导空白）报 B18；`"用户说：给我退款"` 不报；`"先进入下单页，然后用户提出：..."`（句中）不报；同一 input 同时出现两种前缀只报最先匹配的一条。
  - `test_strategy_note_tech_name_shell`：组合形态模型 `strategy.note` 为 `"状态转移测试"`、`"状态转移测试和判定表测试"`、`"状态转移测试、组合测试 加"`（删技术名后只剩填充词/标点）报 B22；`"用状态转移测试覆盖有效转换"`（删后剩「用」「覆盖有效转换」）不报；`note: ""` 只不报 B22（B8 归 schema，本测试断言 `run` 不报 B22）；`techniques` 含非七门技术名（如 `"自定义技术"`）时也进入删除名单（`note: "自定义技术"` 报 B22）；`note: "状态转移测试和"` 报。
  - `test_data_description_shell`：`data_items[i].description` 为 `"正文见下面"`、`" 正文见下 "` 报 B23；`"正文见下面，共三行"`、`"正文见下。"` 不报 B23（不 strip 句号、不子串）。
  - `test_data_body_inline`：DATA body 30 字（构造 `"甲"*30`）与 TC `input` 正好包含该串：`data_refs` 含该 DATA id 报 B24「已挂」消息；不含报 B24「未挂」消息；body 29 字不报；`\r\n` 与 `\n` 规范化后长度/包含判定（body 用 `\r\n` 拼 30 字、TC 用 `\n`）仍命中；TC `preconditions` 包含也命中且 `field` 为 `cases[i].preconditions`；`input` 与 `preconditions` 都包含各报一条；`data_refs` 不是列表视为未挂；`body: ""` 跳过。
  - `test_banned_env_leaked_words`：对六个文件：`Test Case Specification.json` 的 `goal` 写 `测试条件`、`未定义行为`、`优先级` 各命中（同字段可多词各一条）；`测试用例` 与 `测试数据` 不报；`LEAKED_WORDS` 的 `references/`、`GB/T`、`TD1`～`TD4` 在 `Decision Basis.json` 与其余文件都报；`ENV_WORDS` 在 `Decision Basis.json` 的 `rationale` 中写 `本机 Windows`/`Docker`/`WSL2` 不报，在其他五份报；区分大小写：`docker`、`wsl2` 不报。
  - `test_non_bmp_and_fe0f_scan`：用 `chr(0x1F600)` 与 `chr(0xFE0F)` 构造 `cases[0].expected` 含两者，报一条 B19，消息含 `U+1F600` 与 `U+FE0F` 且不含原字符本身；同一字符串含两个相同非 BMP 只列一次码点；键名含非 BMP（如 `cases[0]` 加一个键 `chr(0x1F600)`）报 B19 且 `field` 路径含 `<` 与 `>` 形式；`Decision Basis.json` 也扫；含非 BMP 的字符串仍被 B19 覆盖（不因安全替换漏报）。

- [ ] **Step 2: 运行测试确认失败**：`python tests/test-case-design/test_checks_text.py` 失败。

- [ ] **Step 3: 实现 `checks/text.py`**

  照设计 9 条实现；注意：
  - 仅依赖 `loader`、`vocab`、`report`、`_shared`；所有 `isinstance` 防护。
  - B14/B21 只作用于 TCOV `coverage_items[]` 与 `model_form == "判定表"` 的模型 `rules[]` 中 `infeasible_reason` 为字符串者；`_shared.infeasible_problem` 返回 `(rule, message)`。
  - B17 对每个正则用 `re.sub(pattern, " ", expected)` 顺序替换；`LITERAL_PATTERNS` 为字符串模式元组，使用时 `re.compile` 或 `re.sub` 直接传字符串均可。
  - B22 删除名单 = `list(vocab.TECHNIQUES) + [t for t in techniques if isinstance(t, str)]` 去重后按 `len` 降序排序；`re.split(r"[\W_]+", rest)`；`all(p in vocab.NOTE_FILLERS for p in parts)`。
  - B24 `norm` 用 `_shared.norm_text`；长度按 Python `len` 字符数。
  - B25 词表按 `vocab.BANNED_WORDS + vocab.LEAKED_WORDS`，`file != loader.FILE_DECISION` 才加 `vocab.ENV_WORDS`；按词表顺序检查 `word in text`。
  - B19 用 `loader.iter_string_fields(docs, None, include_keys=True)`；对每个 `text` 按字符顺序去重 `ord(c) > 0xFFFF or ord(c) == 0xFE0F`，格式 `f"U+{ord(c):04X}"`，消息不回显原字符。
  - 所有消息按设计要点写，不引入非 BMP 字符。

- [ ] **Step 4: 运行测试确认通过**：`python tests/test-case-design/test_checks_text.py` 全绿。

- [ ] **Step 5: 提交**：显式添加 `checks/text.py`、`tests/test-case-design/test_checks_text.py`，信息 `feat(test-case-design): 实现文本词表与字符机械检查`（带 `--no-verify`，无署名）。

---

### Task 6: `checks/legacy.py`、`checks/_rules.py`、`checks/__init__.py` 命令层

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/legacy.py`
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/_rules.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/__init__.py`（补 `cmd_check`、`cmd_rules` 与编排）
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_legacy.py`

**Interfaces:**
- Consumes: 设计 `stage-design-5-2.md` 的 `legacy.run`、`_rules.rules_text`、`checks.cmd_check`、`checks.cmd_rules`、`checks.cmd_check` 的第 1～6 步、`输入输出契约` 的报告/JSON 契约；`schema`/`refs`/`decisions`/`text` 的 `run` 与 `decisions._baseline_model_decisions`；`schema` 公开规格表（`TOP_LEVEL`、`MODEL_COMMON_FIELDS`、`MODEL_FORM_FIELDS`、`OBJECT_FIELDS`、`Field`）。
- Produces:
  - `checks.legacy.run(docs: loader.Docs, keywords: Sequence[str], rep: report.Report) -> None`：B26。
  - `checks._rules.rules_text() -> str`：按设计 `_rules.rules_text` 8 段生成完整规则、词表、阈值、字段白名单、枚举、参数说明与豁免；末尾带 `\n`。
  - `checks.cmd_check(root: Path, legacy_keywords: Optional[Sequence[str]] = None, base: Optional[str] = None, json_report: Optional[Path] = None) -> int`。
  - `checks.cmd_rules() -> int`：`report.emit(rules_text())` 后返回 `report.EXIT_OK`。

- [ ] **Step 1: 写失败测试 `tests/test-case-design/test_checks_legacy.py`**

  必须含以下测试（名称固定；本文件含 legacy、rules_text 与 cmd_check 三组）：

  ```python
  class LegacyTests(unittest.TestCase):
      # run_legacy(files, keywords) 写临时目录、load、legacy.run(docs, keywords, rep) 返回 issue 列表
      def test_only_scans_when_keywords_given(self):
          # fixture 的 cases[0].input 含 "旧字段"；legacy.run(docs, [], rep) 不产生 issue；
          # legacy.run(docs, ["旧字段"], rep) 产生一条 B26，field 为 "cases[0].input"

      def test_scope_five_files_values_only_case_sensitive(self):
          # 关键词 "stale" 在 cases[0].input 命中；大小写不同 "Stale" 不得命中 "stale"
          # 键名含关键词不命中：键 "stale_key" 不报
          # Decision Basis.json 的 decision/rationale 含关键词不报
          # 其他五份文件（models 的 goal、procedures 的 startup、data_items 的 body、environment_items 的 description）各命中

      def test_snippet_and_one_issue_per_keyword_per_field(self):
          # 文本 "前缀"*3 + "命中词" + "后缀"*30 构造；消息含「命中词」、片段前后各至多 20 字符与省略号「…」
          # 同一字段关键词出现两次只报一条；同一字段两个关键词各报一条；重复关键词列表传入仍只报一条（入口去重，但 run 自身可用 dict.fromkeys 兜底或按列表逐词去重）
  ```

  ```python
  class RulesTextTests(unittest.TestCase):
      def test_rules_text_contains_all_rules_words_and_thresholds(self):
          # text = checks._rules.rules_text()（或包内导入）
          # 对 29 个规则 id 每个 assertIn(id, text)，并 assertIn(每条 RULES 的 title, text)
          # 各词表逐项 assertIn（BANNED_WORDS、ENV_WORDS、LEAKED_WORDS、FUZZY_WORDS、
          #   TRANSCRIBE_PREFIXES、INPUT_PLACEHOLDERS、INFEASIBLE_SHELL、INFEASIBLE_EXCUSES、
          #   DEC_ALTERNATIVES_SHELL、DATA_DESCRIPTION_SHELL）
          # assertIn("30", text)、assertIn("10000", text)、assertIn("--legacy-keyword", text)、
          # assertIn("--base", text)、assertIn("--json-report", text)、
          # assertIn("Decision Basis.json", text)、assertIn("豁免", text)；text.endswith("\n")
          # assertIn 各枚举值（MODEL_FORMS / EXECUTORS / STRENGTHS / BOUNDARY_SIDES 等）
          # assertIn("procedures", text)、assertIn("base_values", text)（字段白名单来自 schema 表）

  class ChecksCommandTests(unittest.TestCase):
      # 用最小合法六份 fixture 写临时目录
      def test_cmd_rules_exit_0(self):
          # redirect_stdout 捕获 checks.cmd_rules() == 0，输出含 "B1" 且结尾有换行
      def test_cmd_check_valid_fixture_exit_0(self):
          # checks.cmd_check(root) == 0；stdout 第一行 == "机械检查：0 个错误，0 个提示。"
      def test_cmd_check_error_exit_1_and_json_report(self):
          # 令 cases[0].input = "待定"（B16）；报告路径 tmp/"report.json"
          # code == 1；stdout 含 "[err] B16"；json.loads(report.read_text(encoding="utf-8"))
          #   顶层只有 "issues"；第一条 list(item.keys()) == ["file","entry_id","field","rule","level","message"]
          #   且 issue["rule"] == "B16"、issue["entry_id"] == "TC-1"、issue["field"] == "cases[0].input"
      def test_cmd_check_input_error_exit_2_no_report(self):
          # 目录不存在：code == 2，stdout 含 "读不到目录："，未写 report.json
          # 缺一份文件：code == 2，stdout 含 "缺文件："
      def test_cmd_check_json_report_write_failure_exit_2(self):
          # json_report 指向不存在父目录下的文件：code == 2，stdout 含 "写不了报告文件："，
          # 人读报告已打印（stdout 含 "机械检查："），目标文件不存在
      def test_cmd_check_base_input_error_exit_2(self):
          # 非 git 目录 + base="HEAD"：code == 2，stdout 含 "读不了基线："，无 report.json
      def test_cmd_check_legacy_keyword_through_cmd(self):
          # 最小合法 fixture 的 cases[0].goal 写 "旧口径"；legacy_keywords=["旧口径"] → code == 1，stdout 含 "B26"
          # legacy_keywords=None → code == 0
  ```

- [ ] **Step 2: 运行测试确认失败**：`python tests/test-case-design/test_checks_legacy.py` 失败。

- [ ] **Step 3: 实现**

  1. `legacy.py`：按设计 `legacy.run`；`five_files` 同 Task 3；`flat = text.replace("\r", " ").replace("\n", " ")`；`idx = flat.find(kw)`，若 `idx < 0` 则 `raw_idx = text.find(kw)`，`flat_start = len(text[:raw_idx].replace("\r", " ").replace("\n", " "))`，取 `idx = flat_start`（关键词含换行时的位置换算）；`start = max(0, idx - 20)`、`end = min(len(flat), idx + len(kw) + 20)`，片段加省略号规则照设计；`rep.err(file, entry_id, path, vocab.RULE_LEGACY_KEYWORD, f"命中旧口径关键词「{kw}」：{snippet}")`；按关键词去重保序（`list(dict.fromkeys(keywords))`）扫描。
  2. `_rules.py`：按设计 8 段；从 `vocab.RULES`、`vocab` 词表/枚举、`loader.SIX_FILES`/`loader.RANGE_SPAN_MAX`、`schema.TOP_LEVEL`/`MODEL_COMMON_FIELDS`/`MODEL_FORM_FIELDS`/`OBJECT_FIELDS` 生成；不导入 `check_docs`（入口 USAGE 文本不反向导入；`_rules` 自己按设计写用法与退出码段落）。
  3. `checks/__init__.py`：导入 `decisions`、`legacy`、`refs`、`schema`、`text`、`_rules` 与 `loader`、`report`；`cmd_check` 照设计 6 步：`loader.load` 捕获 `InputError` 打印返回 2；`base is not None` 时调 `decisions._baseline_model_decisions(root, base)` 捕获 `InputError` 打印返回 2；新建 `Report`，按顺序 `schema.run`、`refs.run`、`decisions.run(docs, rep, baseline)`、`text.run`、若 `legacy_keywords` 非空 `legacy.run`；`report.emit(rep.format_text())`；`json_report is not None` 时 `try report.write_json(...) except OSError` 打印 `写不了报告文件：<path>（<原因>）` 返回 2；返回 `rep.exit_code()`。`cmd_rules` 打印 `rules_text()` 返回 0。

- [ ] **Step 4: 运行测试确认通过**：`python tests/test-case-design/test_checks_legacy.py`、`test_checks_schema.py`、`test_checks_refs.py`、`test_checks_decisions.py`、`test_checks_text.py` 全绿。

- [ ] **Step 5: 提交**：显式添加 `checks/legacy.py`、`checks/_rules.py`、`checks/__init__.py`、`tests/test-case-design/test_checks_legacy.py`，信息 `feat(test-case-design): 实现旧口径扫描、规则输出与默认检查命令层`（带 `--no-verify`，无署名）。

---

### Task 7: 入口 `check_docs.py` 接入默认检查与 `--rules`，更新入口测试

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/check_docs.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_check_docs.py`

**Interfaces:**
- Consumes: 设计 `stage-design-5-2.md` 的 `公开接口清单`（`scripts/check_docs.py` 的 `USAGE` 与 `main`）、`输入输出契约` 的「默认检查命令行」「`--rules`」、`处理逻辑与判断顺序` 的 `check_docs.py 入口分派` 第 1～6 步；Task 6 的 `checks.cmd_check`、`checks.cmd_rules`。
- Produces: 新的 `USAGE` 字符串与 `check_docs.main(argv=None) -> int`：保留 `issue`/`overview`/`names`；新增 `--rules` 与默认检查解析；不导入 `loader`；不捕获 `loader.InputError`。

- [ ] **Step 1: 更新 `tests/test-case-design/test_check_docs.py` 并补失败测试**

  保留 `write_docs`、`run_main` 辅助与 `issue`/`overview`/`names`/`prefer_utf8` 既有测试（`test_main_prefers_utf8_streams` 不改），改 `test_no_args_and_unknown_commands_exit_2`：不再断言 `["--rules"]` 与 `[str(self.tmp)]` 退 2；改为断言 `[]`、`["--rules", "extra"]`、`["prep-review", "x"]`、`["--bogus"]`、`["--legacy-keyword"]` 退 2 且输出含 `用法` 与 `USAGE` 首行。新增（名称固定）：

  - `test_rules_command`：`run_main("--rules")` → `(0, out)`，`out` 含 `B1`、`B29`、`--legacy-keyword`、`Decision Basis.json` 与规则标题；`run_main("--rules", "extra")`、`run_main("--rules", str(self.tmp))` 均退 2 且 `out` 含 `--rules 不接受其它参数。`。
  - `test_default_check_dispatch_and_usage_errors`：写最小合法六份（同 Task 6 fixture，可复制到本文件）→ `run_main(str(self.tmp))` 得 `code == 0`、`out` 第一行 `机械检查：0 个错误，0 个提示。`；空目录（六份缺失）→ 2 且 `out` 含 `缺文件：`；不存在目录 → 2 含 `读不到目录：`；`run_main()` 0 参数已测；无位置参数（只有 `--json-report x`）→ 2；两个位置参数 → 2；未知选项 `--bogus` → 2 且含 `不认识的参数：--bogus`；`--json-report`（缺值、重复）、`--base`（缺值、重复）→ 2。
  - `test_legacy_keyword_parsing`：最小合法 fixture 的 `cases[0].goal` 写 `旧词甲`、`prior keyword`，`cases[0].input` 写 `旧词乙`；`run_main(str(tmp), "--legacy-keyword", "旧词甲", "旧词乙")` → code 1，`out` 含两条 B26；`run_main("--legacy-keyword", "旧词甲", "--json-report", str(rep), str(tmp))` → code 1 且 report 存在（关键词列表在 `--json-report` 前结束）；`--legacy-keyword ""`、`"   "`、无词（`--legacy-keyword --json-report x <dir>`）→ 2；`--legacy-keyword` 重复 → 2；`--legacy-keyword -x <dir>`（`-x` 不识别）→ 2；同一词传两次只报一条（`--legacy-keyword 旧词甲 旧词甲` → code 1 且 B26 仅一条——通过 JSON 报告 issues 计数断言）；未传 `--legacy-keyword` 时 code 0 且无 B26。
  - `test_json_report_option`：最小合法 fixture 改成 `cases[0].input = "待定"`；`run_main(str(tmp), "--json-report", str(rep))` → code 1，stdout 仍含 `[err] B16` 与汇总行；`json.loads(rep)` 为 `{"issues": [...]}`，每条六键顺序与类型；`--json-report` 指向不存在父目录 → code 2、stdout 含 `写不了报告文件：`、人读报告仍已打印。
  - `test_default_check_missing_files_exit_2`（可并入上条）：`issue`/`names` 既有输入错测试保留；默认检查缺文件退 2。

- [ ] **Step 2: 运行测试确认失败**：`python tests/test-case-design/test_check_docs.py` 失败（`--rules` 与默认检查仍走旧未交付分支）。

- [ ] **Step 3: 实现 `check_docs.py`**

  1. 导入 `from tcd import checks, numbering, report`；`USAGE` 换成设计中的精确文本（含默认检查、`--rules`、三个编号子命令与退出码 0/1/2、`其余子命令在后续子阶段提供。`）。
  2. `main` 开头保留两次 `report.prefer_utf8`；空参数打印 `USAGE` 返回 2。
  3. `args[0] == "--rules"`：`len(args) > 1` → `_usage_error("--rules 不接受其它参数。")`；否则 `return checks.cmd_rules()`。
  4. 保留 `issue`/`overview`/`names` 分派与 `_run_*` 原样。
  5. 新增 `_run_check(rest: list[str]) -> int`：按设计入口分派第 4 步实现；错误消息逐字照设计（`--legacy-keyword 只能出现一次。`、`--legacy-keyword 后面至少要跟一个关键词。`、`--legacy-keyword 的关键词不能是空串或纯空白。`、`--json-report 只能出现一次。`、`--json-report 后面要跟一个文件路径。`、`--base 只能出现一次。`、`--base 后面要跟一个提交号。`、`不认识的参数：{token}`、`默认检查需要恰好一个位置参数：<产出目录>。`）；所有用法错经 `_usage_error(detail)` 打印说明与 `USAGE` 返回 2。合法路径返回 `checks.cmd_check(root, legacy, base, json_report)`。
  6. `main` 末尾其余值全部走 `_run_check(args)`。

- [ ] **Step 4: 运行测试确认通过**：`python tests/test-case-design/test_check_docs.py` 全绿；再跑本子阶段全部测试：`test_tcd_foundation.py`、`test_numbering.py`、`test_report.py`、`test_checks_schema.py`、`test_checks_refs.py`、`test_checks_decisions.py`、`test_checks_text.py`、`test_checks_legacy.py` 全部通过。不运行 `test_example.py`。

- [ ] **Step 5: 提交**：显式添加 `check_docs.py`、`tests/test-case-design/test_check_docs.py`，信息 `feat(test-case-design): 接入默认机械检查与 --rules 子命令`（带 `--no-verify`，无署名）。

---

**交付后由主控制收尾（不属于任何任务）：** 更新 `.scratch/test-case-design-json-sources/plan.md` 的 5-2 完成记录并连同设计、计划提交；不 push。
