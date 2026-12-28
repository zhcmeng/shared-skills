# 阶段 3 实施计划：机械核对与只读脚本扩展

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 B5～B20 的硬检查、窄检查与解析修正并入 `check_docs.py`，补上 `numbering.json`／`numbering.py` 的配套改动，并新增只读脚本 `review_prep.py` 的三个子命令。

**Architecture:** `check_docs.py` 原地扩展，复用既有表格与字段解析函数；`review_prep.py` 同目录 import `check_docs`，不重写解析；`numbering.json` 只补 `dangling_documents`，`numbering.py` 只改 `ordered_refs` 的括号剥离；窄检查只在命中固定句式时判定，预筛只输出候选、不改退码。

**Tech Stack:** Python 3 标准库（`re`、`json`、`pathlib`、`subprocess`、`sys`）、系统 `git` 命令、Markdown 文档。

**Spec:** `.scratch/test-design-review/stages/stage-design-3.md`（依赖全局结论文档 [.scratch/test-design-review/architecture-design.md](../architecture-design.md)、[.scratch/test-design-review/high-level-design.md](../high-level-design.md)、[.scratch/test-design-review/requirements.md](../requirements.md)、[.scratch/test-design-review/nonfunctional-requirements.md](../nonfunctional-requirements.md)）。

## Global Constraints

- 只改四个文件：`plugin/skills/test-case-design/scripts/check_docs.py`、`plugin/skills/test-case-design/numbering.json`、`plugin/skills/numbering-manager/scripts/numbering.py`、新建 `plugin/skills/test-case-design/scripts/review_prep.py`。不改任何 `SKILL.md`、`references/`、`tests/`、`evals/`、`cases/`、`fixtures/`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；不要 git commit（用户未要求提交）。
- 只用 Python 3 标准库；所有文本读写显式 `encoding="utf-8"`；两个脚本对 stdout/stderr 调 `prefer_utf8`；不写盘（`review_prep.py` 只通过 stdout 输出，`diff` 只调只读 git 命令）；不执行被测程序。
- 所有输出经过 `safe_text`：不得出现码点 `> 0xFFFF` 或 `U+FE0F` 的字符；B19 报错只写 `U+XXXX` 码点记号，不回显原字符。
- `plugin/` 下的产品脚本不引用 `.scratch`、不写本机绝对路径；路径、关键词、git 仓库只从命令行参数传入。
- `COVER_SPAN_MAX = 10000` 是区间展开上限；保留既有错误消息子串（「模型缺栏目：英文名」「规程缺栏目：英文名」「编号重复定义：…出现 N 处」「「执行器」栏写了 0 个」「「执行器」栏的取值不在给定的几个里：…」「…与编号技能派生的名字对不上——…」）与既有退出码语义（`check_docs.py`：0 过／1 错／2 输入错误；`review_prep.py`：只用 0／2）。
- `check_docs.py` 模块级公开名字保持 97 个：既有 94 个 + `safe_text`、`doc_blocks`、`doc_entries`；其余新增辅助函数以下划线起头（如 `_strip_order_parens`、`_check_chars`、`_check_duplicate_defs`、`_check_name_unique`）。
- 验证用的临时文件和临时仓库一律放仓库根 `.tmp/test-design-review-stage3/`，每个任务验证完即删；任务 12 最后统一清掉整个 `.tmp/test-design-review-stage3/`。
- 验收基线：`python -B plugin/skills/test-case-design/scripts/check_docs.py evals/test-case-design/test-case-design` 仍退出 0、`共 0 处错误，0 处提示。`；`python -B plugin/skills/numbering-manager/scripts/numbering.py` 的既有 `tests/numbering-manager/test_numbering.py` 仍通过；不要求旧的 `tests/test-case-design/test_check_docs.py` 通过（其夹具同步归测评阶段）。

## Review Focus

- 含 emoji 或其他非 BMP 字符、`U+FE0F` 变体选择符的文档：`check_docs.py` 必须报 `U+XXXX` 错误且输出里没有原字符；`review_prep.py` 三个子命令输出与回显的关键词都不得含这类字符（任务 3、4、8、9 的验证各有一例）。
- 六份文档缺一份：`check_docs.py` 只报缺文档并按既有机制跳过编号/跨文档项，不因 B17/B20 依赖的计数缺失而崩溃；`review_prep.py` 缺文档退 2（任务 6、7、8）。
- git 边界：仓库第一个提交没有 `HEAD~1`、输出目录在仓库子目录、工作区有未提交改动而 `--head` 是别的提交、条目整行被删：`diff` 分别用空树基、`show-prefix` 路径、`git show <head>/<base>` 读文档、标 `（已删除）`（任务 11）。
- 同号重复定义与正常写法混杂：同一标题块内标题加一个含编号的加粗只算一处；同号两个标题块在 `doc_blocks` 中都保留，B6 报重复、B14 两块各查各的；`TCOV` 与 `TC` 同类外同名不报、同类内同名才报（任务 3、4）。
- 窄检查与宽松输入不误报：没有「本文件把…编排成…」句式的规程文档不报 B17；DEC「决定」里的「顺序为：」带括号注释或非列表文字时跳过 B20；脚本批「用例目录名」空着不报；`执行器` 非法值仍只提示不升格为错误（任务 5、6）。

---

### Task 1: B5 配置 `numbering.json`

**Files:**
- Modify: `plugin/skills/test-case-design/numbering.json`
- Test: 临时目录 `.tmp/test-design-review-stage3/b5/`（验证后删除）

**Interfaces:**
- Consumes: 无
- Produces: 七个系列的 `checks.dangling_documents` 都等于 `documents` 的六份文件名数组。

- [ ] **Step 1: 修改 `numbering.json`**

  把 `TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-` 七个系列的 `checks.dangling_documents` 都写成：
  `["Test Model Specification.md", "Test Case Specification.md", "Test Procedure Specification.md", "Test Data Requirements.md", "Test Environment Requirements.md", "Decision Basis.md"]`
  保持 `contiguous`（只有 `DEC-` 为 `true`）、`define`、`derive`、`documents` 不变。

- [ ] **Step 2: 验证配置生效**

  在 `.tmp/test-design-review-stage3/b5/` 复制 `evals/test-case-design/test-case-design/` 的六份文档和刚改的 `numbering.json`，运行：
  `python -B plugin/skills/numbering-manager/scripts/numbering.py check .tmp/test-design-review-stage3/b5`
  Expected: 退出 0，输出含「校验通过」。

  在副本的 `Decision Basis.md` 末尾追加一句 `DEC-999 引用了不存在的决策。` 再运行同一命令：
  Expected: 退出 1，输出含 `DEC-999` 与「引用了没有定义处的」。

  删除 `.tmp/test-design-review-stage3/b5/`，运行 `python -B plugin/skills/test-case-design/scripts/check_docs.py evals/test-case-design/test-case-design`：
  Expected: 退出 0、`共 0 处错误，0 处提示。`（样本自带存量 `numbering.json` 不受影响）。

### Task 2: B9 `numbering.py` 的 `ordered_refs` 去括号

**Files:**
- Modify: `plugin/skills/numbering-manager/scripts/numbering.py`
- Test: 内联 Python 断言 + 既有 `tests/numbering-manager/test_numbering.py`

**Interfaces:**
- Consumes: 无
- Produces: `ordered_refs(block_text: str, order_field: str, case_prefix: str) -> list[str]`（签名与返回类型不变）；新增私有 `_strip_order_parens(content: str) -> str`。

- [ ] **Step 1: 写验证断言并运行确认失败**

  运行内联断言（此时应失败，因为括号里的 `TC-16` 会被算进去）：
  ```
  python -B - <<'PY'
  import sys
  sys.path.insert(0, "plugin/skills/numbering-manager/scripts")
  import numbering
  got = numbering.ordered_refs(
      "**有序执行测试用例**：1. TC-1（口径同 TC-16）；2. TC-2",
      "有序执行测试用例", "TC-")
  assert got == ["1", "2"], got
  assert numbering.ordered_refs(
      "| 有序执行测试用例 | TC-6、TC-1 |\n", "有序执行测试用例", "TC-") == ["6", "1"]
  assert numbering.ordered_refs(
      "**有序执行测试用例**：1. TC-1((嵌套 TC-9))；2. TC-2",
      "有序执行测试用例", "TC-") == ["1", "2"]
  print("ok")
  PY
  ```
  Expected: `AssertionError`（第一句得到 `["1","16","2"]` 或类似）。

- [ ] **Step 2: 实现括号剥离并接入 `ordered_refs`**

  在 `numbering.py` 增加 `_strip_order_parens(content: str) -> str`：反复用正则 `[（(][^（）()]*[）)]` 删除最内层成对全角/半角括号，直到不再变化或循环次数达到 `len(content) // 2 + 1`；不配对括号原样保留。`ordered_refs` 在 `findall` 前调用它。函数注释写明与 `plugin/skills/test-case-design/scripts/check_docs.py` 的 `_strip_order_parens` 同一规则，改动须同步。

- [ ] **Step 3: 运行验证与既有编号单测**

  重跑 Step 1 的断言，Expected: 输出 `ok`。
  运行 `python -B tests/numbering-manager/test_numbering.py`，Expected: 退出 0。

### Task 3: `check_docs.py` 共享解析与基础 helper

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/check_docs.py`
- Test: 内联 Python 断言 + evals 样本

**Interfaces:**
- Consumes: 既有 `tables`、`split_row`、`field_values`、`proc_cases`
- Produces: `safe_text(text: str) -> str`；`doc_blocks(text: str, prefix: str) -> list[dict]`（字段 `id, title, level, start, end, text`）；`doc_entries(text: str, filename: str) -> list[dict]`（字段 `file, prefix, id, start, end, text`）；私有 `_strip_order_parens(content: str) -> str`；`referenced(text: str, prefix: str) -> set[int]` 支持区间展开；`NAME_BOLD` 与 `field_values` 的加粗正则支持可选列表前缀 `^\s*(?:[-*+]\s+)?`.

- [ ] **Step 1: 写 helper 验证断言并运行确认失败**

  ```
  python -B - <<'PY'
  import sys
  sys.path.insert(0, "plugin/skills/test-case-design/scripts")
  import check_docs as cd
  assert cd.safe_text("a\U0001F600b\ufe0f") == "a<U+1F600>b<U+FE0F>"
  assert cd.field_values("- **英文名**：demo\n", "英文名") == ["demo"]
  assert cd.field_values("| 英文名 | main_path |\n", "英文名") == ["main_path"]
  assert {1, 6, 7, 8, 14} <= cd.referenced("DATA-1、DATA-6 至 DATA-14", "DATA-")
  assert {2, 3, 4} <= cd.referenced("ENV-2～ENV-4", "ENV-")
  blocks = cd.doc_blocks("## TM-2 b\nx\n## TM-1 a\n", "TM-")
  assert [b["id"] for b in blocks] == [2, 1] and blocks[0]["start"] == 1
  assert [b["id"] for b in cd.doc_blocks("## TM-1 a\n## TM-1 b\n", "TM-")] == [1, 1]
  entries = cd.doc_entries("| 唯一标识符 | 描述 | 重置需求 |\n|:---|:---|:---|\n| DATA-1 | x | y |\n", "Test Data Requirements.md")
  assert entries and entries[0]["prefix"] == "DATA-" and entries[0]["id"] == 1 and entries[0]["start"] == 3
  assert cd._strip_order_parens("1. TC-1（同 TC-16）") == "1. TC-1"
  print("ok")
  PY
  ```
  Expected: `AttributeError`（`safe_text` 等尚未实现）。

- [ ] **Step 2: 实现 helper 与正则调整**

  在 `check_docs.py` 中：
  - `safe_text`：把 `ord(c) > 0xFFFF` 或 `ord(c) == 0xFE0F` 替换为 `<U+XXXX>`（大写十六进制，至少 4 位）；后续让 `Report.err/warn/ok` 对 where、msg 套用它。
  - 更新 `NAME_BOLD` 与 `field_values` 的加粗正则为 `^\s*(?:[-*+]\s+)?\*\*<label>\*\*[：:]\s*(.*?)\s*$`，两列表行正则保持。
  - `_strip_order_parens` 与 Task 2 同规则；`proc_cases` 在 `found[0]` 上先调它再 `findall`。
  - `referenced` 增加 `prefix + r"-(\d+)\s*(?:至|[～~])\s*" + prefix + r"-(\d+)"` 匹配，起点 ≤ 终点且跨度 ≤ `COVER_SPAN_MAX` 时展开并入集合；反向/超长只保留式样中已抓到的端点。
  - `doc_blocks`：按 `^#{1,6}\s+(.*)$` 切块，标题以 `prefix` 加数字起头才收；`level` 取 `#` 个数，`start` 为标题行号（1 起），`end` 到下一个任意级别标题前一行或文末，`text` 为原块文本；`id` 为 `int`；返回列表、同号块保留。
  - `doc_entries`：表格类用 `split_row` 逐行识别（表格表头含该系列定义栏、数据行首格 `fullmatch(prefix + r"(\d+)")`；系列与栏对应：`TCOV-` 用 `COV_COLS`、`TC-` 用 `CASE_COLS`、`DATA-` 用 `DATA_COLS`、`ENV-` 用 `ENV_COLS`、`DEC-` 用 `DEC_COLS`），`start=end=行号`、`text` 为该行原文；`TM-`/`TP-` 用 `doc_blocks` 的每个块；按行号升序合并。

- [ ] **Step 3: 运行验证与样本回归**

  重跑 Step 1 断言，Expected: `ok`。运行 evals 样本的 `check_docs.py`，Expected: 退出 0、`共 0 处错误，0 处提示。`。

### Task 4: B6、B19、B7、B14（模型/规程逐块字段与英文名）

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/check_docs.py`
- Test: 临时副本 `.tmp/test-design-review-stage3/chk/` 与内联调用（验证后删除）

**Interfaces:**
- Consumes: Task 3 的 `safe_text`、`doc_blocks`、`field_values`
- Produces: 私有 `_check_chars(texts: dict[str, str], rep: Report) -> None`、`_check_duplicate_defs(texts: dict[str, str], rep: Report) -> None`、`_check_name_unique(texts: dict[str, str], rep: Report) -> None`；`check_model(text: str, rep: Report) -> set[int]` 与 `check_proc(text: str, rep: Report, tcs: set[int], names_map: dict[int, list[str]] | None, layers: dict[int, str] | None = None, case_count: int | None = None) -> None`（签名以 Task 5 为准，本任务先接入逐块字段与英文名）；`check_name(value, rep, where, who)` 增加中段/末尾编号检查。

- [ ] **Step 1: 准备临时副本并写触发断言**

  把 evals 样本六份文档复制到 `.tmp/test-design-review-stage3/chk/`，再复制一份带 B19 字符的副本；用内联 Python 调 `check_docs.check_model`／`check_proc`／`check_name`／新全局检查（或运行子进程 `check_docs.py`）断言：
  - `**英文名**：merge_tcov_12` 报「中段或末尾带编号」；`- **英文名**：demo_model` 通过；同一模型块缺 `- **英文名**：` 报 `模型缺栏目：英文名（TM-n）` 一次且不出现第二条相同错误。
  - 同一文档两个 `## TM-1` 标题：`_check_duplicate_defs` 报 `编号重复定义：TM-1 出现 2 处`；正常 `## TM-1` + `- **唯一标识符**：TM-1` 不报。
  - `TCOV` 与 `TC` 同名（样本已有）不报；同类两条写相同英文名报 `英文名「…」在 TC 里重复`。
  - 在临时副本某份文档插入 `\U0001F600`：`_check_chars` 报 `U+1F600` 且 stdout 不含该字符。
  - 在模型块删除 `- **目标**：` 行：报 `模型缺栏目：目标（TM-1）`。
  先运行，Expected: 断言失败（新检查未实现）。

- [ ] **Step 2: 实现 B19、B6、B7、B14**

  - `_check_chars`：按 `DOCS` 顺序、`splitlines()` 行号 1 起查 `ord(c) > 0xFFFF` 或 `ord(c) == 0xFE0F`，按 `(文件, 行号)` 每行报一条，where 写 `<文件>:<行号>`，消息只列 `U+XXXX` 码点。
  - `_check_duplicate_defs`：按系列顺序 `TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`，收集标题（`^#{1,6}\s+` 含前缀数字，同标题行所属标题块为一个容器）、表首格（表头含该系列定义栏；`TM-`/`TP-` 用全部表；数据行首格 `fullmatch(prefix + r"(\d+)")` 为独立容器）、含前缀数字的加粗段（同标题块容器）；同块内「一个标题 + 恰好一个加粗同号」算一处，同块两个加粗或标题+多个加粗算重复；独立容器数 > 1 报 `编号重复定义：XX-n 出现 K 处（位置列表）`，位置写 `文件:行号（标题/加粗/表首格）`。
  - B7：`check_model` 与 `check_proc` 用 `doc_blocks` 列表逐块取 `英文名`；每块缺失/空值报既有 `模型缺栏目：英文名（TM-n）`／`规程缺栏目：英文名（TP-n）`，多个值报 `…的「英文名」写了 N 个`；无标题块时退回既有全篇检查。`check_name` 保留起点编号旧分支与消息，新增 `(?:^|_)(tm|tcov|tc|tp|data|env|dec)_?\d` 的 `search` 分支报 `…的「英文名」中段或末尾带编号：<值>——编号由下游自己拼，这一栏只写名字本身`。`_check_name_unique` 按六类分别收集非空英文名（TM/TP 从模型/规程块取，TCOV/TC 从宽表取，DATA/ENV 从各自表取），同类内重复每个值报一条 `英文名「<值>」在 <类别> 里重复：<条目号列表>`，不跨类比较。
  - B14：`check_model` 逐块用 `field_values(block["text"], label)` 查 `唯一标识符、目标、风险等级、测试策略摘要、测试模型`；`check_proc` 逐块查 `唯一标识符、目标、启动、有序执行测试用例、与其他规程的关系、停止与结束`；缺标签或空值报 `模型缺栏目：<字段>（TM-n）`／`规程缺栏目：<字段>（TP-n）`；英文名不在两处重复检查。`check_proc` 逐块查 `执行器`／`改动文件` 各恰一个非空值且以允许值开头，缺/多报 `…条规程，「执行器」栏写了 K 个`（带 TP 号），非法取值报既有 `「执行器」栏的取值不在给定的几个里：…`（带 TP 号），并记录逐块执行器映射供 Task 5 使用。

- [ ] **Step 3: 运行验证与样本回归**

  重跑 Step 1 断言，Expected: 全部通过；清理 `.tmp/test-design-review-stage3/chk/`。运行 evals 样本 `check_docs.py`，Expected: 退出 0、`共 0 处错误，0 处提示。`。

### Task 5: B8、B9、B10、B11、B18（规程、分批与目录名）

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/check_docs.py`
- Test: 临时规程文本与内联调用（验证后删除）

**Interfaces:**
- Consumes: Task 3 的 `_strip_order_parens`、`doc_blocks`；Task 4 的逐块执行器映射
- Produces: `proc_cases(text: str) -> tuple[dict[int, list[int]], set[int], list[str]]`（`order` 去括号、`mentioned` 保留）；`check_proc(text, rep, tcs, names_map, layers=None, case_count=None) -> None`；`check_batches(text, rep, tps, names_map, executors=None) -> None`；`check_case_dirs(head, body, rep, names_map) -> None`；私有 `_check_proc_subheadings(text: str, rep: Report) -> None`。

- [ ] **Step 1: 写触发断言并运行确认失败**

  用临时规程/用例文本（放 `.tmp/test-design-review-stage3/proc/`）及直接调用断言：
  - `**有序执行测试用例**：1. TC-1（口径同 TC-2）` 配合 `tcs={1,2}`：不把 TC-2 算已排，报「这些用例没被任何一条规程排进去：TC-2」。
  - `**有序执行测试用例**：1. TC-1；2. TC-1`：报 `TP-1 的「有序执行测试用例」栏里重复列了用例`。
  - TP 块内出现 `### 子标题`：报 `TP-1 里出现更深一级的子标题`。
  - 脚本批一行 `用例目录名` 填 `tp01-01-TC-9-wrong`：报「对不上」；该栏空着：不报错。
  - 批次表同一 TP 两行、同一 TP 跨脚本批/评测批、`落到哪` 为空、行执行器 `子代理` 而 TP 块执行器 `脚本`：各报对应错误；行执行器写 `自代理`：只提示、`rep.errors` 不增（既有口径）；没有「执行器」栏的批次表：不做新行级检查。
  先运行，Expected: 断言失败。

- [ ] **Step 2: 实现五项检查**

  - `proc_cases`：`found[0]` 先 `_strip_order_parens` 再 `findall`（B9）；`check_proc` 用 `scheduled = {tc for lst in order.values() for tc in lst}` 与 `set(tcs)` 差集报漏排，不再用 `mentioned`（B8）；对每个 TP 的 `order` 查重复并报 `TP-n 的「有序执行测试用例」栏里重复列了用例：TC-a（出现 K 次）…`。
  - `_check_proc_subheadings`：扫描标题级别，TP 标题级别 L 之后到下一个级别 ≤ L 的标题前若出现级别 > L 的标题，报 `TP-n 里出现更深一级的子标题「<标题>」（第 <行号> 行）`；每个 TP 报第一条（B18）。
  - `check_case_dirs`：无「执行器」栏时保持提示跳过；`names_map is None` 跳过；`EVAL_EXECUTORS` 行沿用既有必填与 `tokens == want` 比对；`脚本` 行该栏空则不报、非空则用同一比对逻辑（抽私有 `_check_dirs_for_row` 共用）；非法执行器保留既有提示不升格错误（B10）。
  - `check_batches`：有「执行器」栏时逐行检查恰好一个 TP（消息含「一条规程一行」）、同一 TP 不在多行出现、同一 TP 不跨脚本批/评测批、`落到哪` 非空；检查发送给 `executors` 的逐块执行器与行执行器都识别出三值之一且不一致时报告；无「执行器」栏时只做原有列全与存在性检查（B11）。
  - 把 `check_proc` 里层次与执行器核对改为按 TP 块取 `executor_map[tp]`，不再 `zip(sorted(tps), executors)`；无块时退回旧逻辑；`check_proc` 内部把映射传给 `check_batches(..., executors=executor_map)`（Task 4 已准备逐块字段读取，本步接入）。

- [ ] **Step 3: 运行验证与样本回归**

  重跑 Step 1 断言，Expected: 全部通过；清理临时目录。运行 evals 样本 `check_docs.py`，Expected: 退出 0、`共 0 处错误，0 处提示。`；运行 `python -B tests/numbering-manager/test_numbering.py`，Expected: 通过。

### Task 6: B12、B15、B17、B20（用例可追溯、决策枚举、窄句式）

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/check_docs.py`
- Test: 临时用例/决策文本与内联调用（验证后删除）

**Interfaces:**
- Consumes: Task 3 的 `referenced`；既有 `sections`、`proc_cases`
- Produces: `check_case(text, rep, tms)` 增加 B12；`check_decision(text: str, rep: Report, proc_order: dict[int, list[int]] | None = None) -> None` 增加 B15 与 B20；`check_proc` 增加 B17（用 `case_count` 参数）。

- [ ] **Step 1: 写触发断言并运行确认失败**

  - 覆盖项 `可追溯性` 写 `TM-1 类 E1` 通过；写 `类 E1` 报 `覆盖项 TCOV-n 的「可追溯性」没写 TM- 编号`。
  - DEC 行 `依据的来源` 写 `别处` 报 `只能是 技能定的 / 从测试项推的 / 用户给的`；`在哪一步` 写 `第 7 步` 报 `应写成「第 N 步」（N 为 0 到 6）`；合法 `第 0 步`、`用户给的` 通过。
  - 规程开头段写 `本文件把 2 条测试用例编排成 1 条规程` 且 `case_count=1`：报数字不符；无计数句式：无输出；无 `case_count`：跳过（B17）。
  - DEC `决定` 写 `TC-1 至 TC-3 共 2 条`：报实际条数不符；写 `共 3 条`：不报。DEC `决定` 写 `TP-1 顺序为：主路径（TC-1 至 TC-2）→ 收尾（TC-3）` 且 `proc_order={1:[1,2,3]}`：不报；把最后一个顺序换成 `TC-4` 或漏掉 `TC-3`：报不一致；写 `TP-1 顺序为：主路径（口径同 TC-16）`：跳过不报（B20）。
  - `DATA-6 至 DATA-14` 在用例与规程中引用时，`check_flat` 不再报 DATA-7～13 孤儿提示（B13，`referenced` Task 3 已实现，这里验证联动）。
  先运行，Expected: 断言失败。

- [ ] **Step 2: 实现 B12、B15、B17、B20**

  - B12：`check_case` 在覆盖项行 `trace` 非空时，若 `re.findall(r"TM-(\d+)", trace)` 为空报 `覆盖项 TCOV-n 的「可追溯性」没写 TM- 编号——这一栏至少填模型编号`。
  - B15：`check_decision` 逐行校验 `依据的来源` `fullmatch` 三值之一（报错消息含 `只能是 技能定的 / 从测试项推的 / 用户给的`）；`在哪一步` 匹配 `^第 [0-6] 步$`（报错含 `应写成「第 N 步」（N 为 0 到 6）`）。
  - B17：`check_proc` 用 `sections(text)` 的第一个 `(None, body)` 段匹配 `本文件把\s*(\d+)\s*条测试用例编排成\s*(\d+)\s*条测试规程`，命中且 `case_count is not None` 时比对 `case_count` 与 `len(tps)`，不等报 `Test Procedure Specification.md：开头计数句写「<句>」，实际定义了 <a> 条测试用例、<b> 条测试规程`；未命中静默跳过。
  - B20：只在 DEC `决定` 格：
    1. 范围与条数：命中 `共\s*(\d+)\s*条(?:测试)?用例[^。；;\n]*?TC-(\d+)\s*至\s*TC-(\d+)` 或 `TC-(\d+)\s*至\s*TC-(\d+)\s*共\s*(\d+)\s*条` 且 a ≤ b、跨度 ≤ `COVER_SPAN_MAX` 时检查 `b-a+1 == N`，不等报 `DEC-n 的「决定」里写的区间 TC-a 至 TC-b 实际有 X 条，不是 N 条`；DATA 前缀同规则的 `AA 至 BB 共 N 条` 同理；不命中不报。
    2. 顺序清单：找到 `顺序为[：:]` 且同格唯一 `TP-(\d+)` 在 `proc_order` 中时，按判据 10 第 2 条的严格窄语法（`→` 分组、每组一对括号、括号内列表项只得是 `TC-\d+` 或 `TC-a 至/～/~ TC-b`）解析；不符合语法就整体跳过；符合则展开与 `proc_order[tp]` 逐项比较，不等报 `DEC-n 的「决定」里「顺序为」列的 TC 序列与 TP-n 的「有序执行测试用例」不一致：第 K 项写的是 \`<DEC 值>\`，规程栏是 \`<规程值>\``（长度不同报缺/多编号）。

- [ ] **Step 3: 运行验证与样本回归**

  重跑 Step 1 断言，Expected: 全部通过；清理临时目录。运行 evals 样本 `check_docs.py`，Expected: 退出 0、`共 0 处错误，0 处提示。`。

### Task 7: `check_docs.py` 接入、`print_rules` 与集成验收

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/check_docs.py`
- Test: evals 样本、`--rules`、缺文档临时副本

**Interfaces:**
- Consumes: Task 4 的全局检查、Task 5/6 的签名与检查
- Produces: 完整默认检查与 `--rules` 输出；`main() -> int` 行为符合设计 3.14。

- [ ] **Step 1: 接入 `main()` 与 `print_rules()`**

  在 `main()` 中：读完文档、编号检查后先调 `_check_chars(texts, rep)`、`_check_duplicate_defs(texts, rep)`；`check_proc` 调用传 `case_count=len(tcs) if CASE_DOC in texts else None`；`check_decision` 调用传 `proc_order=proc_cases(texts[PROC_DOC])[0] if PROC_DOC in texts else None`；在 `check_decision` 后调 `_check_name_unique(texts, rep)`；不改变既有缺失文档跳过、退出码与结尾文案。在 `print_rules()` 保留所有既有文字并在【写死的取值与形制】之后加入「【第 6 步机械检查新增】」段落，按 B5～B20 打印新增硬/窄检查触发条件（从 `DOCS`、`COVER_SPAN_MAX` 等常量取，不抄旧值），退出码段不变。

- [ ] **Step 2: 验证缺文档与 --rules**

  复制 evals 样本到 `.tmp/test-design-review-stage3/miss/` 并删去 `Test Data Requirements.md`，运行 `check_docs.py`：Expected: 退出 1，输出含「缺这份文档」与「六份不齐，编号检查与目录名比对跳过」，无 B17/B20 崩溃 traceback。
  运行 `python -B plugin/skills/test-case-design/scripts/check_docs.py --rules`：Expected: 退出 0，含「【第 6 步机械检查新增】」、既有禁用词、六份文件名、`EXECUTORS`/`CHANGES` 全部取值。
  删除临时目录。

- [ ] **Step 3: 集成验收**

  运行 `python -B plugin/skills/test-case-design/scripts/check_docs.py evals/test-case-design/test-case-design`：Expected: 退出 0、`共 0 处错误，0 处提示。`。

### Task 8: `review_prep.py` 骨架与 `scan-legacy`

**Files:**
- Create: `plugin/skills/test-case-design/scripts/review_prep.py`
- Test: 临时目录 `.tmp/test-design-review-stage3/scan/`（验证后删除）

**Interfaces:**
- Consumes: `check_docs.DOCS`、`check_docs.safe_text`、`check_docs.prefer_utf8`
- Produces: 命令行入口 `main(argv: list[str] | None = None) -> int`（退出 0／2）；子命令 `scan-legacy <产出目录> --keyword <词>`；私有 `_read_docs(root: Path) -> dict[str, str]`、`_print_usage() -> int`、`_cmd_scan_legacy(root: Path, keywords: list[str]) -> int`。

- [ ] **Step 1: 写命令断言并运行确认失败**

  运行 `python -B plugin/skills/test-case-design/scripts/review_prep.py scan-legacy evals/test-case-design/test-case-design --keyword TCOV-1`：Expected: 目前文件不存在 / 非 0（先失败）。
  同时准备断言：无命中词 `--keyword ZZZ_NOT_THERE` 输出 `未命中` 且退 0；缺 `--keyword` 退 2；缺目录/六份缺一退 2；关键词含 `\U0001F600` 时输出不含该字符。

- [ ] **Step 2: 创建脚本骨架与 `scan-legacy`**

  写文件头说明（只读、不参与退码）、同目录 `sys.path.insert` 后 `import check_docs as cd`、`prefer_utf8` 于 stdout/stderr、`safe_text` 包装全部输出。`_read_docs` 按 `DOCS` 顺序以 UTF-8 严格读取，缺文件/非 UTF-8 打印 `读不了文档（不是 UTF-8 或读不到）：<文件名>`，缺目录打印 `读不到目录：<路径>`，调用方返回 2。参数解析自写分派：未知子命令/缺参数/未知选项/多余位置参数打印三行用法返回 2。`scan-legacy` 校验至少一个非空关键词；按 `DOCS` 顺序、行号升序、关键词参数顺序做字面子串（区分大小写）查找；同一 `(文件, 行号, 关键词)` 去重输出 `文件名:行号：关键词`；无命中打 `未命中`；退出 0。

- [ ] **Step 3: 运行验证**

  以 evals 样本验证 `--keyword TCOV-1` 退出 0 且输出多行 `Test Case Specification.md:<行号>：TCOV-1`（行号带冒号）；`--keyword ZZZ_NOT_THERE` 输出 `未命中` 退 0；缺 `--keyword` 退 2；对缺文档的临时副本退 2；关键词 `x` 带非 BMP 字符时输出 `U+` 记号且不含原字符。清理临时目录。

### Task 9: `review_prep.py` 的 `prefilter` 基础与 B1～B4

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/review_prep.py`
- Test: 临时产出目录 `.tmp/test-design-review-stage3/pre/`（验证后删除）

**Interfaces:**
- Consumes: `check_docs.DOCS`、`tables`、`pick_all`、`pick`、`split_row`、`case_layers`、`defined`、`sections`、`referenced`、`safe_text`、`CASE_COLS`、`COV_COLS`、`LAYER_COL`、`COVER_SPAN_MAX`
- Produces: `prefilter <产出目录> [--basis <路径> ...]`；私有 `_cmd_prefilter(root: Path, basis: list[str]) -> int`，按固定顺序输出八个段落的 `== B1 … ==` 标题；本任务实现 B1～B4 与公共前置条件段定位规则，其余四段先打 `（无）` 占位待 Task 10 实现。

- [ ] **Step 1: 写触发断言并运行确认失败**

  在临时目录基于 evals 样本六份文档造一例（或内联构造）：
  - TC 的 `判据落在哪一层` 为 `要读执行过程` 且 `预期结果` 含「输出结果，并提示日志」：B1 段出现 `TC-<n>` 与命中词。
  - `预期结果` 含反引号字面量 `` `E_VALIDATION` `` 与「回复」字样：B2 段出现 `文本候选`、`字面量`；有 `--basis` 时标 `在依据中出现：是/否`，无 `--basis` 标 `未核对`。
  - `输入` 含 `用户提出：请处理这段文本`：B3 段出现 `转述候选` 与 `指代词`（核心词「这段」）。
  - `输入` 含 `编译源码` 或 `data 至 data` 引用、`前置条件` 表外段落含示例：B4 段出现 `动作候选` 与 `夹具差集`；公共前置条件输出 `（公共）`/`公共前置条件（L<行号>）`；B4 差集把公共段的 DATA/ENV 并入每条 TC。
  - 最后一段 `== C8 TCOV ↔ TC 对照视图 ==` 存在且输出 `（无）`（本任务占位）。
  - 临时副本某格放 `\U0001F600`：B1/B2/B3/B4 输出的分句里只出现 `<U+1F600>`，不出现原字符。
  先运行，Expected: 断言失败。

- [ ] **Step 2: 实现 `_cmd_prefilter` 基础与公共前置条件规则**

  解析 `prefilter` 参数：1 个目录 + 可重复 `--basis`；目录不存在或文档读不了返回 2；`--basis` 路径必须存在，文件按 UTF-8 严格读，目录递归读后缀 `.md/.txt/.py/.json/.yaml/.yml` 的常规文件，目录内读不了的文件跳过并打一行说明；未给 `--basis` 时字面量「在依据中出现」列写 `未核对`。读六份文档、解析用例表（`tables` + `pick_all` + `CASE_COLS`）、覆盖项表（`pick_all` + `COV_COLS`）；实现 4.1 的公共前置条件段定位（非表格行含字面「前置条件」起块，到空行/标题/表格行止，按起始行号命名）并在后续段共用。

- [ ] **Step 3: 实现 B1～B4 候选并验证**

  按设计 4.1 第 1～4 条实现 B1（层筛 + 分句 + 连接词/对象词 + 层次缺号提示）、B2（文本词/字面量/析取式）、B3（转述/单标签分桶/指代词与多候选文本块）、B4（动作词表与路径正则/前置条件清单化/夹具差集）。输出段标题严格用 `== B1 要读执行过程层用例与附带动作候选 ==`、`== B2 回复措辞 / stdout 文本 / 字面量与析取式候选 ==`、`== B3 输入转述 / 分桶 / 指代词候选 ==`、`== B4 无关动作与夹具差集候选 ==`；每段无候选打 `（无）`；候选行用 `｜` 分隔字段；同段按 TC 数字升序去重。
  重跑 Step 1 断言，Expected: 全部通过；再运行 evals 样本 `prefilter`：Expected: 退出 0、八个段标题齐全、B16/C10/C2/C8 四段为 `（无）`，不修改任何文件。

### Task 10: `review_prep.py` 的 `prefilter` 其余四段（B16、C10、C2、C8）

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/review_prep.py`
- Test: 临时目录 `.tmp/test-design-review-stage3/pre2/`（验证后删除）

**Interfaces:**
- Consumes: Task 9 的 `_cmd_prefilter`、解析结果与 `--basis` 文本合集；`check_docs.doc_blocks`、`MAP_COLS`、`COVER_SPAN_MAX`
- Produces: B16、C10、C2、C8 四段候选输出与固定段标题。

- [ ] **Step 1: 写触发断言并运行确认失败**

  - 模型文档含 `TM-9` 块写 `E1、E2、E2、E4`，对应 TCOV 行 `描述` 与 `可追溯性` E 号不一致：B16 输出重复 E2、缺号及不一致候选；无 E 标号时输出 `未识别到 E 编号，跳过`。
  - 预期结果含 `` `INVALID_ARGS` `` 与 `退出码 2`，`--basis` 提供含 `INVALID_ARGS` 的文件：C10 输出该类字面值、在依据中出现 `是（N 次）`；未给 `--basis` 输出 `未核对`。
  - B1 有附带动作候选的 TC 未出现在 DEC 文本：C2 输出 `DEC 全文未出现该编号`。
  - TCOV 描述与对应 TC 的预期结果无共同 ASCII 标识符：C8 输出 `弱关联：是`；有共同词输出 `否`；同时有 `TCOV -> TC` 与 `TC -> TCOV` 双向对照行。
  先运行，Expected: 断言失败。

- [ ] **Step 2: 实现四段候选**

  按设计 4.1 第 5～8 条实现：B16 用 `doc_blocks(text, "TM-")` 与用例覆盖项表提取 `E(\d+)`，输出重复、缺号、描述/可追溯性不一致、映射异常、E→TCOV 差值突变候选，无 E 标号让步；C10 提取 `\b[A-Z][A-Z0-9_]{2,}\b`、引号/反引号字面量、退出码数字，在 `--basis` 合集做字面子串计数；C2 对 B1 候选 TC 用 `referenced(decision_text, "TC-")` 判断未出现；C8 用 `MAP_COLS` 对应表与覆盖项/用例行生成双向对照与 ASCII 标识符交集的弱关联标记。段标题固定为 `== B16 TM E 编号与 TCOV 对齐候选 ==`、`== C10 字面值预筛 ==`、`== C2 疑似附带动作且 DEC 未提 TC 候选 ==`、`== C8 TCOV ↔ TC 对照视图 ==`，无候选打 `（无）`。

- [ ] **Step 3: 运行验证**

  重跑 Step 1 断言，Expected: 全部通过；再运行 evals 样本 `prefilter --basis README.md`（仓库根 `README.md` 若存在，没有就省略 `--basis`）：Expected: 退出 0、八段齐全且每段无候选时打 `（无）`、无非 BMP 字符、无文件改动；清理临时目录。

### Task 11: `review_prep.py` 的 `diff`

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/review_prep.py`
- Test: 临时 git 仓库 `.tmp/test-design-review-stage3/gitrepo/`（验证后删除）

**Interfaces:**
- Consumes: `check_docs.doc_entries`、`safe_text`、`DOCS`
- Produces: `diff <产出目录> [--base <rev>] [--head <rev>]`；私有 `_cmd_diff(root: Path, base: str | None, head: str | None) -> int`。

- [ ] **Step 1: 构造临时 git 仓库并写触发断言**

  在 `.tmp/test-design-review-stage3/gitrepo/` 初始化 git 仓库（`git -C ... init`），把 evals 样本六份文档放入仓库子目录 `proj/`（或直接根目录；两个子目录测 `show-prefix` 用 `proj/`），提交第一次提交；第一次运行 `python -B plugin/skills/test-case-design/scripts/review_prep.py diff .tmp/test-design-review-stage3/gitrepo`（默认基：HEAD 无父提交取空树）应退出 0，`== 变更条目 ==` 含六份文档的条目、diff 文本非空。之后修改 `Test Case Specification.md` 一根表格行、`Decision Basis.md` 加一行并改一段散文，再提交第二次提交；用 `--base HEAD~1 --head HEAD` 断言：
  - `== 变更条目 ==` 含被改 TC/DEC 的 `文件名｜编号｜L<start>-L<end>`，含引用旧条目清单；
  - 修改散文行出现在 `== 未归入条目的变更 ==`，带 `新文档`／`旧文档` 标记，不混行号；
  - 整行删除某个条目行后 `== 变更条目 ==` 出现 `（已删除）`；
  - `--head` 为旧提交或工作区有未提交改动时行号仍按 `git show <head>` 对齐（不读工作区）；
  - 非 git 目录、无效修订、`git show` 失败退出 2 且无半截输出；同 base/head 无变更时四段均有 `（无）`、退出 0。
  先运行，Expected: 断言失败（子命令尚未实现）。

- [ ] **Step 2: 实现 `diff` 解析与输出**

  按设计 4.3 实现：`git -C root rev-parse --show-toplevel` 与 `--show-prefix` 校验仓库并取仓库相对前缀；`--head` 缺省 `HEAD`，`--base` 缺省先 `rev-parse --verify HEAD~1` 失败取空树 `4b825dc642cb6eb9a060e54bf8d69288fbee4904`；`git -C root -c core.quotepath=false diff --no-color --unified=3 <base> <head> -- <六份文件名>`；新文档用 `git -C root show <head>:<prefix+文件名>`，旧文档用 `show <base>:<prefix+文件名>` 读取，任一失败退 2；解析 hunk 行号，调用 `doc_entries` 映射到条目区域（同 `(prefix, id)` 合并按判据 8，删除条目标 `（已删除）`）；未归入条目的新增/删除行分别按新/旧行号合并并输出 `新文档`/`旧文档` 标记；引用旧条目按前缀固定顺序与数字升序输出；四段标题固定 `== 变更条目 ==`、`== 未归入条目的变更 ==`、`== 引用旧条目编号清单 ==`、`== diff 文本 ==`；全部输出经 `safe_text`，diff 原文保留原样输出。

- [ ] **Step 3: 运行验证**

  重跑 Step 1 全部断言，Expected: 全部通过；非 git/坏修订退出 2 无半截段；临时仓库验证后删除。

### Task 12: 总验收与清理

**Files:**
- 无新增产品文件；清理 `.tmp/test-design-review-stage3/`

**Interfaces:**
- Consumes: Task 1～11 全部产物
- Produces: 满足设计「What's left to the builder」的验收结论

- [ ] **Step 1: 跑验收命令**

  ```
  python -B plugin/skills/test-case-design/scripts/check_docs.py evals/test-case-design/test-case-design
  python -B plugin/skills/test-case-design/scripts/check_docs.py --rules
  python -B plugin/skills/numbering-manager/scripts/numbering.py check evals/test-case-design/test-case-design --config evals/test-case-design/test-case-design/numbering.json
  python -B tests/numbering-manager/test_numbering.py
  git status --short
  grep -nP '[^\x00-\x{FFFF}]' plugin/skills/test-case-design/scripts/check_docs.py plugin/skills/test-case-design/scripts/review_prep.py plugin/skills/numbering-manager/scripts/numbering.py plugin/skills/test-case-design/numbering.json
  ```
  Expected: 前两条 `check_docs.py` 分别退出 0（样本 `共 0 处错误，0 处提示。`）与退出 0；numbering 检查退出 0；编号单测退出 0；`git status --short` 只显示四个产品文件的改动/新增以及 `.scratch` 已有文档改动，没有 `tests/`/`evals/`/`SKILL.md`/`references/` 改动；`grep` 无匹配（退出 1，无输出）。

- [ ] **Step 2: 清理临时目录与确认无残留**

  删除 `.tmp/test-design-review-stage3/`，确认目录不存在；核对 `review_prep.py` 与 `check_docs.py` 中不出现 `.scratch` 或盘符绝对路径（`grep -nE '\.scratch|[A-Za-z]:[\\/]' plugin/skills/test-case-design/scripts/check_docs.py plugin/skills/test-case-design/scripts/review_prep.py` 无输出）。
  Expected: 无输出，无临时文件残留。

- [ ] **Step 3: 报告验收**

  向用户简要汇报：四个文件改动、验收命令结果、范围外未改的 `tests/` 及已知旧夹具冲突、无版本号改动（阶段 4 再做）。
