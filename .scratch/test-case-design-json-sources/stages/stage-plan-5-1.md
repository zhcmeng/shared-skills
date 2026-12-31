# 实施子阶段 5-1 实施计划：基础模块、入口框架与编号自管子命令

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 交付阶段 5 的基础层：`scripts/tcd/` 的 `loader.py`、`vocab.py`、`report.py` 基础接口，`scripts/tcd/numbering.py` 的 `issue`、`overview`、`names` 三个子命令，重写后的唯一入口 `scripts/check_docs.py`，以及精简后的 `numbering.json`，并配上 TDD 测试。

**Architecture:** 入口 `check_docs.py` 只做参数解析、分派、用法与退出码，只导入 `report` 与 `numbering`；`numbering` 导入 `loader`、`vocab`、`report`；`loader`、`vocab`、`report` 互不导入。`loader` 统一读六个固定文件名 JSON、建条目索引、解析编号引用；`vocab` 放前缀、枚举、阈值与配置键；`report` 放退出码、非 BMP 安全替换、统一打印与原子 JSON 写文件；`numbering` 实现取号水位、总览表与用例目录名，最外层捕获 `loader.InputError` 并返回 2。

**Tech Stack:** Python 3 标准库（`json`、`re`、`tempfile`、`os`、`pathlib`）；测试用 `unittest`。

**Spec:** `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-1.md`

**执行前必读的定稿与位置（沿设计的引用链收集）：**

- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-1.md` 全文（本计划的唯一设计依据）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/requirements.md` 的 `Status` 节、`范围内` 节「编号自管」四行与「机械检查脚本」中的入口、子命令、退出码约定、`输入与取值范围` 节「编号前缀」「编号取值」「退出码」行、`改动项与改动边界` 节 `scripts/check_docs.py` 与 `scripts/tcd/`、`numbering.json`、`测试材料` 行、`怎么算做完` 节「机械检查脚本」行。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/issues/05-numbering-self-managed.md` 的 `Answer` 节与 `追加订正` 节。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/issues/04-mechanical-script-one-pass.md` 的 `Answer` 节「已确认的子决策」第 8 条。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束` 节、`模块清单与职责` 节（脚本入口、loader、vocab、report、numbering 行）、`依赖方向` 节、`架构原则与跨阶段约束` 节。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节、`nonfunctional-requirements.md` 的 `Status` 节（本层均不适用，只确认结论）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/文档模板.md` 的 `二、唯一标识符与英文名` 节与 `三、测试模型规格说明` 至 `九、决策依据` 各节的顶层结构与字段表。
- 现行待改文件：`C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/check_docs.py`（旧入口，整份重写）、`plugin/skills/test-case-design/numbering.json`（旧配置，精简为 `{"extra_series": []}`）、`tests/test-case-design/test_check_docs.py`（旧 `.md` 测试，整份替换）。

## Global Constraints

- 工作目录是 worktree `C:/Study/shared-skills/.claude/worktrees/stage-5`（分支 `stage-5`）；所有命令与提交都在此目录内执行，不切主仓库。
- 本子阶段只改这些文件：创建 `plugin/skills/test-case-design/scripts/tcd/__init__.py`、`vocab.py`、`report.py`、`loader.py`、`numbering.py`；重写 `plugin/skills/test-case-design/scripts/check_docs.py`；精简 `plugin/skills/test-case-design/numbering.json`；创建 `tests/test-case-design/test_tcd_foundation.py`、`tests/test-case-design/test_numbering.py`；替换 `tests/test-case-design/test_check_docs.py`。不改 `SKILL.md`、`references/`、`scripts/review_prep.py`、`tests/test-case-design/test_example.py`、版本号文件、需求与 issue 文件；不新建其它入库文件。
- 依赖单向：`check_docs.py` 只导入 `tcd.report` 与 `tcd.numbering`，不导入 `loader`；`numbering.py` 只导入 `loader`、`vocab`、`report`；`loader.py`、`vocab.py`、`report.py` 互不导入也不导入功能模块；功能模块互不导入。`loader.py` 不出现任何编号前缀字面量（如 `"TC-"`）。
- 六个文件名、来源数组名与 `RANGE_SPAN_MAX = 10000` 只在 `loader.py` 定义一次；七个编号前缀、`EXECUTORS`、`EXTRA_SERIES_KEY`、`EXTRA_PREFIX_RE` 只在 `vocab.py` 定义一次；后续模块只从这两处取用，不在别处重复写常量。
- 退出码：成功 0、用法/输入/环境错 2（`report.EXIT_OK`、`report.EXIT_USAGE`）；`numbering.cmd_*` 最外层捕获 `loader.InputError` 后经 `report.emit` 打印原因并返回 2，不向入口抛异常；入口不捕获 `loader.InputError`。输入错误时不输出部分结果、不写文件。
- 所有 stdout 与 JSON 文件输出经 `report.safe_text`：码点 `> 0xFFFF` 或 `== 0xFE0F` 的字符换成 `<U+XXXX>`（至少 4 位大写十六进制）。源码、测试源码与计划正文中不得直接写非 BMP 字符或 U+FE0F，测试用 `chr(0x1F600)`、`chr(0xFE0F)` 在运行时构造。
- `write_json` 必须先在目标同目录 `tempfile.mkstemp` 写完整内容，再 `os.replace`；失败删除临时文件并让 `OSError` 抛出，目标不留半截文件；`numbering` 包装为 `InputError("写不了文件：<path>（<原因>）")`。
- `numbering.json` 只接受 `{"extra_series": ["<前缀>"]}`：`extra_series` 可省略、`{}` 合法；未知键（含旧 schema 的 `documents`、`series`、`version`）、非对象、非数组、元素非字符串、前缀不匹配 `^[A-Za-z][A-Za-z0-9_]*-$`、前缀重复或与内建前缀冲突，均打印原因返回 2。脚本只读产出目录里的可选 `numbering.json`，不读技能目录模板；产出目录不要求有该文件。
- 水位规则：内建非 `DEC-` 前缀 `effective = max(A, B)`，A 取 `json_reference_numbers`（条目 id 加固定结构化引用位置），B 取 `Decision Basis.json` 全部字符串值的编号（含区间展开）；`DEC-` 只用 A、忽略 B；额外前缀 A 取除 `Decision Basis.json` 外五份 JSON 全部字符串值的编号（不扫键名），B 同内建。`issue` 从 `effective + 1` 连续打印 `count` 个，只读不写盘。
- `names` 严格按 `procedures` 数组原顺序输出 `{tp_ref, executor, dir_name}` 数组；`tp_ref` 取原 `id` 字符串原样；`executor` 严格 `==` 匹配三值；`脚本` 给 `[]`，其余按 `W = max(2, len(str(M)))`（`M = max(所有 TP 数字号, 所有 len(ordered_tc_refs), default=0)`）生成 `tp{tp_num:0{W}d}-{pos:0{W}d}-TC-{tc_num}-{english_name}`，`tc_num` 不补零。用例与规程编号严格匹配 `^TC-([1-9]\d*)$`、`^TP-([1-9]\d*)$`，前导零与 0 非法。
- 不装新工具；不改仓库配置；不 push；不 `--amend`；提交信息不加 `Co-Authored-By` 等署名。沿用 3-2/3-3 对 pre-commit 钩子过期的既定裁定，本子阶段各任务提交带 `--no-verify`（旧 `test_example.py` 在阶段 5 重写前必然失败），并在提交报告中注明；不得用它绕过其它仓库规则。
- 提交只用显式文件路径，不用 `git add -A`；不 `git add` 本计划、设计文档、`.scratch/` 下任何文件、`.scratch/test-design-redesign/`、`.scratch/coding-workflow-recheck-scope/` 等他人或主控制产物。
- 无需求缺口；发现设计或需求缺口停下报告，不自行补写。

## Review Focus

- 坏输入不崩不误判：目录不存在、文件不是合法 UTF-8、JSON 语法坏、顶层不是对象、`procedures`/`cases`/`trace_refs` 字段形态不对。期望返回可读中文错误并退 2（或按设计跳过坏字段），不抛未捕获异常、不输出半截结果。由 Task 1 的 `test_load_bad_json_and_bad_utf8`、`test_top_level_non_object_is_not_input_error`、`test_json_reference_numbers_structured_only` 与 Task 2 的 `test_names_validation_errors` 覆盖。
- 编号边界：`TC-5` 从 `TC-50` 中按完整数字取 50 不取 5；区间 `TC-1 至 TC-3` 含无空格写法与 `～`/`~`；写反或跨度超过 10000 只留端点；前缀不得张冠李戴。由 Task 1 的 `test_ref_numbers` 覆盖。
- 输出安全与写文件：非 BMP 与 U+FE0F 在 stdout 和 JSON 文件里都替换为 `<U+XXXX>`；`write_json` 失败时删掉临时文件、原目标保持、不留半截文件。由 Task 1 的 `test_report_safe_text_and_emit`、`test_write_json_atomic_and_cleanup` 与 Task 3 的 `test_output_safe_text_through_entry` 覆盖。
- 水位漏算与范围错：删除当前最大号后 `Decision Basis.json` 里的历史编号仍托住水位；`DEC-` 忽略 B；额外前缀扫五份 JSON 全部字符串值（不扫键名、不扫 `Decision Basis.json`），B 仍取 Decision Basis。由 Task 2 的 `test_issue_builtin_a_and_b_watermarks`、`test_issue_dec_ignores_b`、`test_issue_extra_prefix_scans_five_files`、`test_overview_output` 覆盖。
- `names` 命名细节：`W` 取 TP 号与引用条数的最大位数且至少 2，TP 号与位次用同一宽度补零，TC 号不补零；输出保持 `procedures` 原顺序，同一 TC 出现在多个 TP 时各自生成；`tp_ref` 原样；前导零与 0 编号退 2。由 Task 2 的 `test_names_order_and_naming`、`test_names_width_from_tp_number`、`test_names_validation_errors` 覆盖。

---

### Task 1: 基础模块 `tcd.vocab`、`tcd.report`、`tcd.loader`

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/__init__.py`
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/vocab.py`
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/report.py`
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/loader.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_tcd_foundation.py`

**Interfaces:**
- Consumes: 设计 `stage-design-5-1.md` 的 `模块职责与依赖`、`公开接口清单`、`输入输出契约`、`数据结构`、`处理逻辑与判断顺序` 中 `loader.load` 与 `cmd_issue` 第 4 步引用的解析规则、`错误处理`。
- Produces:
  - `tcd.vocab`：`PREFIX_TM="TM-"`、`PREFIX_TCOV="TCOV-"`、`PREFIX_TC="TC-"`、`PREFIX_TP="TP-"`、`PREFIX_DATA="DATA-"`、`PREFIX_ENV="ENV-"`、`PREFIX_DEC="DEC-"`、`BUILTIN_PREFIXES`（按此顺序的七元组）、`EXECUTORS=("脚本","控制器","子代理")`、`EXTRA_SERIES_KEY="extra_series"`、`EXTRA_PREFIX_RE=re.compile(r"^[A-Za-z][A-Za-z0-9_]*-$")`。
  - `tcd.report`：`EXIT_OK=0`、`EXIT_ISSUES=1`、`EXIT_USAGE=2`、`EXIT_REROUTE=3`；`safe_text(text: str) -> str`；`prefer_utf8(stream: Any) -> None`；`emit(text: str) -> None`；`write_json(path: Path, data: Any) -> None`。
  - `tcd.loader`：`RANGE_SPAN_MAX=10000`；`InputError(Exception)`；`Entry(id: str, array: str, file: str, path: str, raw: Any)`；`Docs(root: Path, data: dict[str, Any], present: dict[str, bool], all_entries: list[Entry])` 带方法 `entries(prefix: str) -> list[Entry]`、`entries_with_id(entry_id: str) -> list[Entry]`、`entry(entry_id: str) -> Optional[Entry]`、`raw(file_name: str) -> Any`；`FILE_MODEL`、`FILE_CASE`、`FILE_PROC`、`FILE_DATA`、`FILE_ENV`、`FILE_DECISION` 与 `SIX_FILES`；`load(root: Path, allow_missing: bool = False) -> Docs`；`iter_strings(value: Any) -> Iterator[str]`；`ref_numbers(text: str, prefix: str) -> set[int]`；`json_reference_numbers(docs: Docs, prefix: str) -> set[int]`；`decision_text_numbers(docs: Docs, prefix: str) -> set[int]`。

- [ ] **Step 1: 写测试文件 `tests/test-case-design/test_tcd_foundation.py`**

  用 `unittest`，顶部把 `plugin/skills/test-case-design/scripts` 插入 `sys.path` 后 `from tcd import loader, report, vocab`。辅助函数 `write_docs(root, files: dict[str, Any])` 写 UTF-8 JSON（`ensure_ascii=False`，`indent=2`），未传入的六份文件不创建。

  必须包含这些测试（名称与关键断言固定）：

  ```python
  class VocabTests(unittest.TestCase):
      def test_vocab_constants(self):
          # BUILTIN_PREFIXES == ("TM-", "TCOV-", "TC-", "TP-", "DATA-", "ENV-", "DEC-")
          # EXECUTORS == ("脚本", "控制器", "子代理")
          # EXTRA_PREFIX_RE.fullmatch 对 "EXT-" 与 "A1_-" 为真，对 "EXT"、"1EXT-"、"ext " 为假
  # 在 LoaderTests 中另断言 loader.RANGE_SPAN_MAX == 10000
  ```

  ```python
  class ReportTests(unittest.TestCase):
      def test_report_safe_text_and_emit(self):
          # report.EXIT_OK == 0, EXIT_ISSUES == 1, EXIT_USAGE == 2, EXIT_REROUTE == 3
          # report.safe_text(chr(0x1F600) + "a" + chr(0xFE0F)) == "<U+1F600>a<U+FE0F>"
          # report.safe_text("中文 OK") == "中文 OK"
          # redirect_stdout 后 report.emit("x" + chr(0x1F600)) 输出 "<U+1F600>" 前有 x 且结尾恰有一个换行
          # report.emit("line\n") 不追加第二个换行

      def test_prefer_utf8(self):
          # 假流类：isatty() 返回 False、encoding == "cp936"、reconfigure 记录调用；
          # report.prefer_utf8(stream) 后 reconfigure 被调一次且 encoding == "utf-8"
          # isatty() 为 True 时不调；encoding 为 "utf-8"/"UTF-8" 时不调；无 reconfigure 属性的对象不抛错

      def test_write_json_atomic_and_cleanup(self):
          # write_json(p, {"名称": "中文", "x": chr(0x1F600)}) 写出的文本以 "\n" 结尾、
          # json.loads 结果为 {"名称": "中文", "x": "<U+1F600>"}，文件字节为 UTF-8
          # 再次 write_json(p, {"v": 2}) 覆盖成功，父目录只留下 p 一个文件（无临时文件残留）
          # p2 是已存在的目录：write_json(p2, {}) 抛 OSError；父目录中除原 p 与 p2 外无新增临时文件
  ```

  ```python
  class LoaderTests(unittest.TestCase):
      def test_load_strict_scan_order_and_entries(self):
          # 六份文件：model {"models":[{"id":"TM-1"},{"id":"TM-2"},{"name":"x"},{"id":3}]}
          # case {"coverage_items":[{"id":"TCOV-1"}],"cases":[{"id":"TC-1"}]}
          # proc {"procedures":[{"id":"TP-1"}]}; data {"data_items":[{"id":"DATA-1"}]}
          # env {"environment_items":[{"id":"ENV-1"}]}
          # decision {"user_decisions":[{"id":"DEC-1"}],"model_decisions":[{"id":"DEC-2"}]}
          # [e.id for e in docs.all_entries] == ["TM-1","TM-2","TCOV-1","TC-1","TP-1","DATA-1","ENV-1","DEC-1","DEC-2"]
          # docs.all_entries[1].path == "models[1]"；.array == "models"；.file == loader.FILE_MODEL
          # all(docs.present.values()) is True；docs.raw(loader.FILE_MODEL)["models"][0]["id"] == "TM-1"

      def test_load_missing_and_bad_root(self):
          # 缺一份：InputError，str == "缺文件：Decision Basis.json"
          # root 不存在：InputError，str == f"读不到目录：{root}"；root 是文件：同样消息

      def test_load_allow_missing(self):
          # 只写 model 文件，allow_missing=True：present 其余为 False，data 其余 == {}，raw 缺失 == {}
          # entries 只有 models 的条目

      def test_load_bad_json_and_bad_utf8(self):
          # 其余五份写 {}：
          # 写坏 JSON "{"：InputError 且 str 以 "Test Case Specification.json 不是合法 JSON：" 开头
          # 写 b"\xff\xfe"：InputError 且 str == "读不了文件：Test Case Specification.json（读不到或不是 UTF-8）"

      def test_top_level_non_object_is_not_input_error(self):
          # 其余五份写 {}；Test Model Specification.json 写 "[]"；load 成功、present True、data 该键 == []、无条目

      def test_entries_helpers_keep_duplicates(self):
          # cases 有两条 id "TC-1"（前后加不同 english_name），另有 {"id":"TC-10"}
          # entries("TC-") 长度 3 且顺序扫描；entries_with_id("TC-1") 长度 2；entry("TC-1") 是第一条
          # entry("TC-9") is None；entries("TM-") == []

      def test_iter_strings(self):
          # iter_strings({"a": ["x", {"b": "y", "c": 1}], "k": None}) 按序产出 ["x", "y"]（不含键名）
          # iter_strings("s") == ["s"]；iter_strings(None) == []

      def test_ref_numbers(self):
          # ref_numbers("见 TC-1 与 TC-50", "TC-") == {1, 50}
          # ref_numbers("TC-1 至 TC-3", "TC-") == {1,2,3}
          # ref_numbers("TC-1至TC-3", "TC-") == {1,2,3}；把 "至" 换成 "～" 与 "~" 各测一次
          # ref_numbers("TC-5 至 TC-2", "TC-") == {5,2}（写反只留端点）
          # ref_numbers("TC-1 至 TC-10002", "TC-") == {1,10002}（跨度 10001 超上限）
          # len(ref_numbers("TC-1 至 TC-10001", "TC-")) == 10001（跨度 10000 在限内）
          # ref_numbers("TM-3 TC-4", "TC-") == {4}

      def test_json_reference_numbers_structured_only(self):
          # 六份文件：
          # model: {"models":[{"id":"TM-1"}],
          #         "model_trace":[{"tm_refs":["TM-1","TM-2"]},{"tm_refs":"TM-99"}],
          #         "note":"TM-99"}
          # case: {"coverage_items":[{"id":"TCOV-1","trace_refs":[{"tm_ref":"TM-1","element_ids":["TM-2","R1"]}]}],
          #        "cases":[{"id":"TC-1","data_refs":["DATA-3","DATA-x"],"env_refs":["ENV-1"],
          #                  "pre_tc_refs":["TC-2"],"description":"TC-99 DATA-99"}],
          #        "coverage_map":[{"tcov":"TCOV-1","tc_refs":["TC-3"]},{"tcov":"TCOV-2","tc_refs":["TC-3"]}]}
          # proc: {"procedures":[{"id":"TP-1","ordered_tc_refs":["TC-4"],"pre_tp_refs":["TP-2"],
          #                       "data_refs":["DATA-5"],"env_refs":["ENV-2"]}]}
          # data: {"data_items":[{"id":"DATA-1"}]}; env: {"environment_items":[{"id":"ENV-1"}]}
          # decision: {"user_decisions":[{"id":"DEC-1"}],"model_decisions":[{"id":"DEC-2"}]}
          # 断言：
          # json_reference_numbers(docs,"TM-") == {1,2}
          # json_reference_numbers(docs,"TCOV-") == {1,2}
          # json_reference_numbers(docs,"TC-") == {1,2,3,4}
          # json_reference_numbers(docs,"TP-") == {1,2}
          # json_reference_numbers(docs,"DATA-") == {1,3,5}
          # json_reference_numbers(docs,"ENV-") == {1,2}
          # json_reference_numbers(docs,"DEC-") == {1,2}

      def test_decision_text_numbers(self):
          # decision: {"user_decisions":[{"id":"DEC-1","text":"历史 TC-7 至 TC-9，旧 TM-2"}],
          #            "model_decisions":[{"id":"DEC-2","text":"TC-50"}],"meta":{"note":"TC-1"}}
          # TC- -> {1,7,8,9,50}；DEC- -> {1,2}；TM- -> {2}
          # allow_missing=True 且缺 decision 文件时任意前缀得到 set()
          # decision 顶层写 [] 时任意前缀得到 set()（顶层不是对象按结构异常返回空集）
  ```

  测试源码不得出现实际非 BMP 字符或 U+FE0F。

- [ ] **Step 2: 运行测试确认全红**

  Run: `python tests/test-case-design/test_tcd_foundation.py`
  Expected: FAIL，报 `ModuleNotFoundError`（`tcd` 尚未创建）。

- [ ] **Step 3: 实现模块**

  1. `tcd/__init__.py`：只写文档字符串（例如 `"""test-case-design 机械检查与审核辅助脚本包。"""`），不导出符号。
  2. `tcd/vocab.py`：按 Interfaces 定义全部常量；只导入 `re`。不写函数。
  3. `tcd/report.py`：只导入 `json`、`os`、`re`、`tempfile`、`pathlib.Path`、`typing.Any`。`safe_text` 用 `re.sub(r"[\U00010000-\U0010FFFF\uFE0F]", lambda m: f"<U+{ord(m.group(0)):04X}>", text)`。`prefer_utf8(stream)` 沿用旧入口实现：`stream.isatty()` 为真直接返回；`encoding` 小写去连字符后为 `utf8` 直接返回；有 `reconfigure` 属性就调 `stream.reconfigure(encoding="utf-8")`，没有就返回。`emit`：文本经 `safe_text` 后写到 stdout，若结果不以 `"\n"` 结尾再补一个换行；可先 `print(result, end="")` 再在需要时 `print()`。`write_json`：序列化 `json.dumps(data, ensure_ascii=False, indent=2) + "\n"`，经 `safe_text`，用 `tempfile.mkstemp(dir=path.parent, prefix=".tcd-", suffix=".tmp")` 建临时文件，UTF-8 写完并关闭后 `os.replace(tmp, path)`；任何异常分支先 `os.unlink(tmp)`（不存在则忽略）再把原异常抛出；不捕获、不包装 `OSError`。
  4. `tcd/loader.py`：只导入 `functools`、`json`、`re`、`pathlib.Path`、`typing.Any/Iterator/Optional`。定义 `RANGE_SPAN_MAX = 10000` 与下列常量、数据结构：
     - 文件常量：`FILE_MODEL="Test Model Specification.json"`、`FILE_CASE="Test Case Specification.json"`、`FILE_PROC="Test Procedure Specification.json"`、`FILE_DATA="Test Data Requirements.json"`、`FILE_ENV="Test Environment Requirements.json"`、`FILE_DECISION="Decision Basis.json"`、`SIX_FILES=(FILE_MODEL, FILE_CASE, FILE_PROC, FILE_DATA, FILE_ENV, FILE_DECISION)`。
     - 条目来源顺序：`(FILE_MODEL,"models")`、`(FILE_CASE,"coverage_items")`、`(FILE_CASE,"cases")`、`(FILE_PROC,"procedures")`、`(FILE_DATA,"data_items")`、`(FILE_ENV,"environment_items")`、`(FILE_DECISION,"user_decisions")`、`(FILE_DECISION,"model_decisions")`。
     - 结构化引用位置按文件固定：`FILE_MODEL` 的 `model_trace[].tm_refs[]`；`FILE_CASE` 的 `coverage_items[].trace_refs[].tm_ref`、`coverage_items[].trace_refs[].element_ids[]`、`coverage_map[].tcov`、`coverage_map[].tc_refs[]`、`cases[].data_refs[]`、`cases[].env_refs[]`、`cases[].pre_tc_refs[]`；`FILE_PROC` 的 `procedures[].ordered_tc_refs[]`、`procedures[].pre_tp_refs[]`、`procedures[].data_refs[]`、`procedures[].env_refs[]`。字段形态不符时跳过，不抛错。
     - `load` 按设计 `loader.load` 六步；错误消息逐字：`读不到目录：<root>`、`缺文件：<name>`、`读不了文件：<name>（读不到或不是 UTF-8）`、`<name> 不是合法 JSON：<解析器消息>`。
     - `ref_numbers`：先按 `re.escape(prefix) + r"(\d+)"` 收集单点；再按 `re.escape(prefix) + r"(\d+)\s*(?:至|[～~])\s*" + re.escape(prefix) + r"(\d+)"` 找区间，`a <= b` 且 `b - a <= RANGE_SPAN_MAX` 时并入 `range(a, b + 1)`；区间写反或超上限时只保留单点正则抓到的端点。
     - `json_reference_numbers`：先收集 `docs.entries(prefix)` 的 `id`，再按上列固定位置取字符串；只保留完整匹配 `^` + `re.escape(prefix)` + `r"(\d+)$"` 的值，取 `int(group)`；其余忽略。`prefix` 由调用方给出并带连字符，函数内不出现前缀字面量。
     - `decision_text_numbers`：`raw = docs.raw(FILE_DECISION)`；若 `raw` 不是 `dict` 直接返回 `set()`；否则对 `iter_strings(raw)` 的每个字符串调 `ref_numbers(s, prefix)` 取并集。

- [ ] **Step 4: 运行测试确认全绿**

  Run: `python tests/test-case-design/test_tcd_foundation.py`
  Expected: `OK`（全部通过，无错误）。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/__init__.py \
    plugin/skills/test-case-design/scripts/tcd/vocab.py \
    plugin/skills/test-case-design/scripts/tcd/report.py \
    plugin/skills/test-case-design/scripts/tcd/loader.py \
    tests/test-case-design/test_tcd_foundation.py
  git commit --no-verify -m "feat(test-case-design): 新增 tcd 基础模块 loader、vocab 与 report"
  ```

---

### Task 2: `tcd.numbering` 三个编号子命令与精简 `numbering.json`

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/numbering.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/numbering.json`（整份替换为 `{\n  "extra_series": []\n}\n`）
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_numbering.py`

**Interfaces:**
- Consumes: Task 1 的 `loader`（`load`、`InputError`、`Docs`、`iter_strings`、`ref_numbers`、`json_reference_numbers`、`decision_text_numbers`、`FILE_*`、`SIX_FILES`）、`vocab`（`BUILTIN_PREFIXES`、`PREFIX_DEC`、`EXECUTORS`、`EXTRA_SERIES_KEY`、`EXTRA_PREFIX_RE`）、`report`（`emit`、`write_json`、`EXIT_OK`、`EXIT_USAGE`）。
- Produces:
  - `tcd.numbering.cmd_issue(root: Path, prefix: str, count: int) -> int`
  - `tcd.numbering.cmd_overview(root: Path) -> int`
  - `tcd.numbering.cmd_names(root: Path, out: Optional[Path]) -> int`
  - 技能目录模板 `plugin/skills/test-case-design/numbering.json` 内容为 `{"extra_series": []}`。

- [ ] **Step 1: 写测试文件 `tests/test-case-design/test_numbering.py`**

  用 `unittest`；顶部同 Task 1 插入 `scripts` 路径，并定义 `SKILL_DIR = HERE.parent.parent / "plugin" / "skills" / "test-case-design"`。辅助 `write_docs(root, files)`、`write_config(root, data_or_text)`、`run_cmd(func, *args)`（`redirect_stdout` 捕获输出并返回 `(code, text)`）。测试必须覆盖：

  ```python
  class ConfigTests(unittest.TestCase):
      def test_skill_template_is_empty_extra_series(self):
          # json.loads((SKILL_DIR / "numbering.json").read_text(encoding="utf-8")) == {"extra_series": []}

      def test_config_defaults_and_valid_extra(self):
          # 无 numbering.json：cmd_issue(root,"TC-",1) 返回 0；cmd_issue(root,"EXT-",1) 返回 2
          # 写 {}：cmd_issue(root,"TC-",1) 仍返回 0
          # 写 {"extra_series":["EXT-"]}：cmd_issue(root,"EXT-",1) 返回 0 且输出 EXT-1
          # overview 同样接受 {"extra_series":["EXT-"]} 并输出 EXT- 行

      def test_config_invalid_returns_2(self):
          # 每个用例都调 cmd_issue(root,"TC-",1)，断言 code == 2、输出含 "numbering.json"、
          # 且输出中没有整行是建议编号（不匹配 ^TC-\d+$ 的行）
          # 用例：坏 JSON "{"；非对象 "[]"；未知键 {"version": 1}；旧 schema {"documents": []}
          # {"extra_series": "EXT-"}；{"extra_series": [1]}；{"extra_series": ["EXT"]}；{"extra_series": ["1EXT-"]}
          # {"extra_series": ["EXT-", "EXT-"]}；{"extra_series": ["TC-"]}；文件字节 b"\xff\xfe"
  ```

  ```python
  class IssueTests(unittest.TestCase):
      def test_issue_builtin_a_and_b_watermarks(self):
          # case: {"cases":[{"id":"TC-3","description":"TC-99"}],
          #        "coverage_items":[], "coverage_map":[{"tcov":"TCOV-1","tc_refs":["TC-5"]}]}
          # decision: {"user_decisions":[{"id":"DEC-1","text":"历史 TC-10"}]}
          # cmd_issue(root,"TC-",1) == (0, "TC-11\n")

      def test_issue_count_and_validation(self):
          # model: {"models":[{"id":"TM-2"}]}
          # cmd_issue(root,"TM-",3) == (0, "TM-3\nTM-4\nTM-5\n")
          # count 0、-1、"1" 均返回 2，输出含 "--count 必须是正整数"

      def test_issue_dec_ignores_b(self):
          # decision: {"user_decisions":[{"id":"DEC-1","text":"DEC-99"}],
          #            "model_decisions":[{"id":"DEC-2"}]}
          # cmd_issue(root,"DEC-",2) == (0, "DEC-3\nDEC-4\n")（B 的 99 被忽略）

      def test_issue_prefix_validation_and_hint(self):
          # 写 {"extra_series":["EXT-"]}
          # cmd_issue(root,"EXT",1) 返回 2，输出含 "不认识的编号前缀：EXT" 与 "是不是漏了结尾的 -？"
          # cmd_issue(root,"NOPE-",1) 返回 2，输出含 "不认识的编号前缀：NOPE-" 且不含 "是不是漏了结尾"
          # 两者输出都列出 BUILTIN_PREFIXES 与 "EXT-"

      def test_issue_extra_prefix_scans_five_files(self):
          # 写 {"extra_series":["EXT-"]}
          # model: {"models":[], "note":"EXT-9", "EXT-88": "x"}；case description 含 "EXT-7"
          # decision: {"user_decisions":[{"id":"DEC-1","text":"EXT-20"}]}
          # cmd_issue(root,"EXT-",2) == (0, "EXT-21\nEXT-22\n")（键名 EXT-88 不扫；A=9, B=20）
  ```

  ```python
  class OverviewTests(unittest.TestCase):
      def test_overview_output(self):
          # 写 {"extra_series":["EXT-"]}
          # model: {"models":[{"id":"TM-2"}]}
          # case: {"coverage_items":[], "cases":[{"id":"TC-3","description":"EXT-7"}], "coverage_map":[]}
          # decision: {"user_decisions":[{"id":"DEC-1","text":"TC-5 TM-4 EXT-9 DEC-99"}]}
          # 其余三份文件写 {}（或允许缺失）
          # 输出逐行（最后有换行）：
          # 产出目录：<root.resolve()>
          # | 前缀 | A 水位 | B 水位 | 下一号 |
          # |:---|:---|:---|:---|
          # | TM- | 2 | 4 | TM-5 |
          # | TCOV- | 0 | 0 | TCOV-1 |
          # | TC- | 3 | 5 | TC-6 |
          # | TP- | 0 | 0 | TP-1 |
          # | DATA- | 0 | 0 | DATA-1 |
          # | ENV- | 0 | 0 | ENV-1 |
          # | DEC- | 1 | - | DEC-2 |
          # | EXT- | 7 | 9 | EXT-10 |
  ```

  ```python
  class NamesTests(unittest.TestCase):
      def test_names_order_and_naming(self):
          # case: {"cases":[{"id":"TC-1","english_name":"登录成功"},{"id":"TC-2","english_name":"登录失败"}]}
          # proc: {"procedures":[
          #   {"id":"TP-1","executor":"控制器","ordered_tc_refs":["TC-1","TC-2"]},
          #   {"id":"TP-2","executor":"脚本","ordered_tc_refs":["TC-1"]},
          #   {"id":"TP-3","executor":"子代理","ordered_tc_refs":["TC-2","TC-1"]}]}
          # cmd_names(root, None) 返回 0；输出以 "\n" 结尾，json.loads 后为：
          # [{"tp_ref":"TP-1","executor":"控制器","dir_name":["tp01-01-TC-1-登录成功","tp01-02-TC-2-登录失败"]},
          #  {"tp_ref":"TP-2","executor":"脚本","dir_name":[]},
          #  {"tp_ref":"TP-3","executor":"子代理","dir_name":["tp03-01-TC-2-登录失败","tp03-02-TC-1-登录成功"]}]
          # 每项 list(keys) == ["tp_ref","executor","dir_name"]

      def test_names_width_from_tp_number(self):
          # case TC-1 "登录成功"；proc 一条 {"id":"TP-100","executor":"控制器","ordered_tc_refs":["TC-1"]}
          # dir_name == ["tp100-001-TC-1-登录成功"]（M=100, W=3）

      def test_names_out_file_and_failure(self):
          # cmd_names(root, tmp/"names.json") 返回 0，stdout 为 ""，文件 JSON 与 stdout 版一致
          # out = tmp/"no-such-dir"/"names.json"：返回 2，stdout 含 "写不了文件："，文件不存在

      def test_names_validation_errors(self):
          # 基础合规：case TC-1 "登录成功"；proc TP-1 控制器 [TC-1]。逐项改坏并断言 code == 2 与输出含下列片段：
          # 删 proc 文件 -> "缺文件：Test Procedure Specification.json"
          # 删 case 文件 -> "缺文件：Test Case Specification.json"
          # proc 顶层写 [] -> "Test Procedure Specification.json 的 procedures 结构不对"
          # cases 写 {} -> "Test Case Specification.json 的 cases 结构不对"
          # case id "TC-01" 或 "TC-0" 或 english_name "" -> "缺合法 id 或 english_name"
          # case 两条都 id "TC-1" -> "用例编号重复：TC-1"
          # proc id "TP-01" / executor "控制器（脚本）" / ordered_tc_refs "TC-1" -> "的 id、executor 或 ordered_tc_refs 不合法"
          # proc ordered_tc_refs ["TC-9"] -> "TP-1 引用了未定义用例：TC-9"
          # 两条 proc 都是 id "TP-1" -> "规程编号重复：TP-1"
          # 所有失败输出都不是合法 JSON 数组
  ```

- [ ] **Step 2: 运行测试确认全红**

  Run: `python tests/test-case-design/test_numbering.py`
  Expected: FAIL，报 `ModuleNotFoundError` 或 `ImportError`（`tcd.numbering` 尚未创建）。

- [ ] **Step 3: 实现 `numbering.py` 与 `numbering.json`**

  把技能目录 `numbering.json` 整份改为：

  ```json
  {
    "extra_series": []
  }
  ```

  `tcd/numbering.py` 只导入标准库 `json`、`os`、`pathlib.Path`、`typing.Optional` 与 `from . import loader, report, vocab`（或 `from tcd import ...`，与入口导入方式保持一致）。实现要求：

  1. 配置读取：仅当 `(root / "numbering.json").is_file()` 时按 UTF-8 读并 `json.loads`；读取或解码失败抛 `InputError("读不了文件：numbering.json（读不到或不是 UTF-8）")`，解析失败抛 `InputError(f"numbering.json 不是合法 JSON：{exc}")`。校验顺序：顶层必须是对象（否则 `numbering.json 顶层必须是对象`）；未知键（`set(cfg) - {vocab.EXTRA_SERIES_KEY}` 非空）报 `numbering.json 有未知键：<排序后以「、」连接>`；`extra_series` 缺省为 `[]`，必须是 `list` 且每项 `str`（否则 `numbering.json 的 extra_series 必须是字符串数组`）；每项须 `vocab.EXTRA_PREFIX_RE.fullmatch(item)`（否则 `numbering.json 的前缀不合法：<item>`）；不得在 `vocab.BUILTIN_PREFIXES` 中（否则 `numbering.json 的前缀与内建前缀冲突：<item>`）；不得重复（否则 `numbering.json 的前缀重复：<item>`）。返回按出现顺序的额外前缀列表。
  2. 水位计算（`cmd_issue` 与 `cmd_overview` 共用私有函数）：输入 `docs`、`prefix`、`extra_prefixes`，返回 `(a, b_or_None, effective)`。`DEC-`：`a = max(json_reference_numbers(docs, prefix), default=0)`，`b = None`，`effective = a`。其它内建前缀：`a` 同前，`b = max(decision_text_numbers(docs, prefix), default=0)`，`effective = max(a, b)`。额外前缀：`a = max((n for name in loader.SIX_FILES if name != loader.FILE_DECISION for s in loader.iter_strings(docs.raw(name)) for n in loader.ref_numbers(s, prefix)), default=0)`，`b` 同内建，`effective = max(a, b)`。前缀集合：`list(vocab.BUILTIN_PREFIXES) + extra_prefixes`。
  3. `cmd_issue(root, prefix, count)`：整个函数体包在 `try/except loader.InputError as exc: report.emit(str(exc)); return report.EXIT_USAGE`。先校验 `isinstance(count, int) and not isinstance(count, bool) and count >= 1`，否则 `raise loader.InputError("--count 必须是正整数")`。然后 `docs = loader.load(root, allow_missing=True)`，读配置；若 `prefix` 不在可用前缀中，抛 `InputError(f"不认识的编号前缀：{prefix}（可用：{', '.join(available)}）")`；若 `prefix + "-"` 在可用前缀中，错误消息末尾加 `" 是不是漏了结尾的 -？"`。计算水位后对 `n` 从 `effective + 1` 到 `effective + count` 逐个 `report.emit(f"{prefix}{n}")`，返回 `report.EXIT_OK`。
  4. `cmd_overview(root)`：同样最外层捕获 `loader.InputError`。`load(allow_missing=True)` + 配置；`rows` 依次 `vocab.BUILTIN_PREFIXES` 与额外前缀。先 `report.emit(f"产出目录：{root.resolve()}")`，再 `report.emit("| 前缀 | A 水位 | B 水位 | 下一号 |")`、`report.emit("|:---|:---|:---|:---|")`；每行 `f"| {prefix} | {a} | {'-' if b is None else b} | {prefix}{effective + 1} |"`；返回 `0`。
  5. `cmd_names(root, out)`：最外层 `except loader.InputError as exc: report.emit(str(exc)); return report.EXIT_USAGE` 与 `except OSError as exc: report.emit(f"写不了文件：{out}（{exc}）"); return report.EXIT_USAGE`（正常情况下 `write_json` 的 `OSError` 已在第 7 步包装为 `InputError`，此分支为兜底）。按设计 `cmd_names` 第 1～8 步实现，错误消息逐字：
     - `缺文件：Test Procedure Specification.json`、`缺文件：Test Case Specification.json`；
     - `Test Procedure Specification.json 的 procedures 结构不对`、`Test Case Specification.json 的 cases 结构不对`；
     - 用例：`f"用例 {label} 缺合法 id 或 english_name"`（`label` 取 `item["id"]` 若它是字符串，否则 `f"cases[{i}]"`）、`f"用例编号重复：{tc_id}"`；`english_name` 合法按 `isinstance(name, str) and name != ""`；
     - 规程：`f"{label} 的 id、executor 或 ordered_tc_refs 不合法"`（`label` 取 `item["id"]` 若它是字符串，否则 `f"procedures[{i}]"`）、`f"{tp_id} 引用了未定义用例：{ref}"`、`f"规程编号重复：{tp_id}"`；
     - `docs.raw(FILE_PROC)` 不是 `dict` 时按 `procedures 结构不对`，`docs.raw(FILE_CASE)` 不是 `dict` 时按 `cases 结构不对`。
     - `tp_num`/`tc_num` 由正则捕获组转 `int`；输出项按 `procedures` 原顺序构造，字典键顺序 `tp_ref`、`executor`、`dir_name`。`out is None` 时 `report.emit(json.dumps(items, ensure_ascii=False, indent=2) + "\n")`；否则 `try: report.write_json(out, items) except OSError as exc: raise loader.InputError(f"写不了文件：{out}（{exc}）")`。

- [ ] **Step 4: 运行测试确认全绿**

  Run: `python tests/test-case-design/test_numbering.py`
  Expected: `OK`（全部通过）。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/numbering.py \
    plugin/skills/test-case-design/numbering.json \
    tests/test-case-design/test_numbering.py
  git commit --no-verify -m "feat(test-case-design): 实现编号自管 issue、overview 与 names 子命令"
  ```

---

### Task 3: 重写入口 `check_docs.py` 与替换旧入口测试

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/check_docs.py`（整份重写）
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_check_docs.py`（整份替换）

**Interfaces:**
- Consumes: Task 1 `report.emit`、`report.EXIT_USAGE`、`report.EXIT_OK`；Task 2 `numbering.cmd_issue(root, prefix, count)`、`numbering.cmd_overview(root)`、`numbering.cmd_names(root, out)`。
- Produces: `check_docs.USAGE: str`、`check_docs.main(argv: Optional[Sequence[str]] = None) -> int`；分派 `issue`、`overview`、`names`，其余按用法错返回 2。

- [ ] **Step 1: 整份替换 `tests/test-case-design/test_check_docs.py`**

  用 `unittest`；顶部把 `plugin/skills/test-case-design/scripts` 插入 `sys.path` 后 `import check_docs`。辅助 `write_docs(root, files)` 与 `run_main(*argv)`（`redirect_stdout` 捕获输出返回 `(code, text)`）。旧 `.md` 测试全部删除。测试至少包含：

  ```python
  class EntryUsageTests(unittest.TestCase):
      def test_no_args_and_unknown_commands_exit_2(self):
          # main([]) -> 2，输出含 "issue"、"overview"、"names" 与 "退出码"
          # main(["--rules"])、main(["prep-review", "x"])、main([str(tmp)]) 都 -> 2，输出含 "用法" 或 USAGE 首行
          # 以上都经 report.emit，标准输出无异常

      def test_issue_dispatch_and_arg_errors(self):
          # model: {"models":[{"id":"TM-1"}]}
          # main(["issue", root, "TM-"]) == (0, "TM-2\n")
          # main(["issue", root, "TM-", "--count", "3"]) == (0, "TM-2\nTM-3\nTM-4\n")
          # main(["issue", root, "TM-", "--count", "0"]) -> 2，输出含 "--count 必须是正整数"
          # main(["issue", root, "TM-", "--count", "abc"]) -> 2
          # main(["issue", root, "TM-", "--count"]) -> 2
          # main(["issue", root, "TM-", "--count", "1", "--count", "2"]) -> 2
          # main(["issue", root]) -> 2；main(["issue", root, "TM-", "extra"]) -> 2
          # main(["issue", root, "TM-", "--bogus"]) -> 2

      def test_issue_prefix_hint_via_entry(self):
          # main(["issue", root, "TC"]) -> 2，输出含 "不认识的编号前缀：TC" 与 "是不是漏了结尾的 -？"

      def test_overview_dispatch(self):
          # main(["overview", root]) == 0，输出含 "| 前缀 | A 水位 | B 水位 | 下一号 |"
          # main(["overview"]) -> 2；main(["overview", root, "extra"]) -> 2；main(["overview", root, "--x"]) -> 2

      def test_names_dispatch_and_arg_errors(self):
          # case: {"cases":[{"id":"TC-1","english_name":"登录成功"}]}
          # proc: {"procedures":[{"id":"TP-1","executor":"控制器","ordered_tc_refs":["TC-1"]}]}
          # main(["names", root]) == 0，json.loads(out)[0]["dir_name"] == ["tp01-01-TC-1-登录成功"]
          # main(["names", root, "--out", str(target)]) == 0，out == ""，target 文件存在且 JSON 同样
          # main(["names", root, "--out"]) -> 2；--out 出现两次 -> 2；多一个位置参数 -> 2；--bogus -> 2

      def test_input_errors_come_back_as_exit_2(self):
          # main(["issue", str(tmp/"missing"), "TC-"]) -> 2，输出含 "读不到目录："
          # 只有 case 文件（缺 proc）时 main(["names", root]) -> 2，输出含 "缺文件：Test Procedure Specification.json"
          # 两种情况都不抛异常、不打印 Traceback

      def test_output_safe_text_through_entry(self):
          # case english_name 为 "登录" + chr(0x1F600)，proc TP-1 控制器 [TC-1]
          # main(["names", root]) == 0；输出含 "<U+1F600>"，不含 chr(0x1F600)

      def test_main_prefers_utf8_streams(self):
          # 用 unittest.mock.patch.object(check_docs.report, "prefer_utf8") 调 main([])，
          # assert 调用列表包含 mock.call(sys.stdout) 与 mock.call(sys.stderr)（解析与打印前先调用）
          # 再用 patch sys.argv 为 ["check_docs.py"] 调 check_docs.main()（argv 为 None），返回 2 且输出 USAGE
  ```

- [ ] **Step 2: 运行测试确认全红**

  Run: `python tests/test-case-design/test_check_docs.py`
  Expected: FAIL（旧 `check_docs.py` 没有新的 `USAGE`/`main` 约定，旧测试已删除，新测试报错或失败）。

- [ ] **Step 3: 重写 `check_docs.py`**

  整份替换旧文件；只导入 `sys`、`pathlib.Path`、`typing.Optional/Sequence` 与 `from tcd import numbering, report`，不导入 `loader`，不写编号或文件逻辑。内容：

  1. `USAGE` 常量：列出本子阶段已交付的三个子命令与退出码，至少含以下文字：
     ```text
     用法：
       check_docs.py issue <产出目录> <前缀> [--count <n>]
       check_docs.py overview <产出目录>
       check_docs.py names <产出目录> [--out <文件>]
     退出码：0 成功；2 用法、输入或环境错误。
     其余子命令在后续子阶段提供。
     ```
  2. 私有辅助 `_usage_error(detail: Optional[str] = None) -> int`：有 `detail` 时先 `report.emit(detail)`，再 `report.emit(USAGE)`，返回 `report.EXIT_USAGE`。
  3. `main(argv: Optional[Sequence[str]] = None) -> int`：先对 `sys.stdout`、`sys.stderr` 各调一次 `report.prefer_utf8`（在处理参数与打印任何输出之前）；`args = list(sys.argv[1:] if argv is None else argv)`；空列表 `report.emit(USAGE)` 返回 2；按 `args[0]` 分派：
     - `issue`：扫描 `args[1:]`，`--count` 取下一个 token 并转 `int`（缺失或不可转报用法错，重复出现报用法错），其余以 `-` 开头的 token 报用法错，其它进位置参数；位置参数不是恰好 2 个报用法错；`count` 缺省 1；调用 `numbering.cmd_issue(Path(pos[0]), pos[1], count)` 并直接返回其结果。`--count 0`、`--count -1` 属于可转 `int`，交给 `cmd_issue` 报 `--count 必须是正整数`。
     - `overview`：任何以 `-` 开头的 token 报用法错；位置参数恰好 1 个；返回 `numbering.cmd_overview(Path(pos[0]))`。
     - `names`：扫描 `args[1:]`，`--out` 取下一个 token（缺失或重复出现报用法错），其它以 `-` 开头的 token 报用法错，其余进位置参数；位置参数恰好 1 个；`out = Path(value) if seen else None`；返回 `numbering.cmd_names(Path(pos[0]), out)`。
     - 其它首参数（含 `--rules`、`prep-review`、路径）：`report.emit(USAGE)` 返回 `report.EXIT_USAGE`。
  4. 路径都按当前工作目录解析（`Path(token)`，不拼到产出目录下）；所有输出经 `report.emit`；入口不捕获 `loader.InputError`，不吞功能模块返回码。
  5. `if __name__ == "__main__": sys.exit(main())`。

- [ ] **Step 4: 运行三份测试并做命令冒烟**

  Run:
  `python tests/test-case-design/test_tcd_foundation.py && python tests/test-case-design/test_numbering.py && python tests/test-case-design/test_check_docs.py`
  Expected: 三份都 `OK`。本子阶段不运行 `tests/test-case-design/test_example.py`（依赖旧 `.md` 范本与旧编号配置，留待 5-5 重写）。
  Run: `python plugin/skills/test-case-design/scripts/check_docs.py; echo $?`
  Expected: 打印 USAGE，最后一行 `2`。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/check_docs.py \
    tests/test-case-design/test_check_docs.py
  git commit --no-verify -m "refactor(test-case-design): 重写 check_docs.py 入口分派并替换旧入口测试"
  ```
