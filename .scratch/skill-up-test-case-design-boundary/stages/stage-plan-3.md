# 阶段 3：numbering-manager 技能 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 新建 `plugin/skills/numbering-manager/`：单文件纯标准库脚本 `scripts/numbering.py` 提供 `overview`、`issue`、`names`、`check`、`reconcile` 五个子命令，配置由业务方经 `--config` 传入，配 `SKILL.md`、`references/`、`README.md` 与 `tests/numbering-manager/` 测试。

**Architecture:** 一个脚本文件装下命令行解析、配置合并、文档读取、定义处识别与五个子命令；不 import 其它技能脚本，不写盘。配置是 JSON，顶层 `documents`、`series`、`landing` 三块，按前缀判重系列定义；落成侧按前缀引用系列。

**Tech Stack:** Python 3 标准库（`json`、`re`、`sys`、`pathlib`、`argparse` 或手工解析）、`unittest` 测试、Markdown 技能文档。

**Spec:** [stage-design-3.md](stage-design-3.md)；它开头引用的 [architecture-design.md](../architecture-design.md)、[high-level-design.md](../high-level-design.md) 与 [requirements.md](../requirements.md) 一并读。

## Global Constraints

- 只读：除标准输出外不写任何文件；不访问网络；不调外部命令。
- 纯标准库 Python 3，Windows 与 POSIX 都能跑；只用 `python` 可直接运行的写法。
- 脚本、配置 schema 与技能文档里不出现任何业务编号前缀（`TM-`、`TC-`、`TCOV-` 等）或六份测评方案的文件名；测试夹具与配置示例里的业务词不算违规。
- 退出码：0 正常；1 校验不通过 / 对账不一致；2 用法或输入错误；3 尚未落成。
- 提示一律写标准输出；`--json` 时任何退出码 stdout 都只有一份 JSON（退出码 2 为 `{"ok": false, "errors": [...]}`，退出码 3 为 `{"ok": false, "not_landed": true, "errors": [...]}`）。
- 输出被重定向到管道时按 UTF-8 吐字节（照 `plugin/skills/test-case-design/scripts/issue_ids.py` 的 `prefer_utf8` 写法；真控制台不动）。
- 技能目录 `plugin/skills/numbering-manager/` 下不放测试材料；测试放仓库根 `tests/numbering-manager/`。
- `SKILL.md`、`references/` 不出现也不指向 `README`；正文里不写本机绝对路径；本地链接都有效。
- 提交信息用中文，不加 AI 署名。

## Review Focus

1. 输出被重定向到管道时中文乱码（Windows 上标准流默认 cp936）：所有子命令的 stdout 与 stderr 在重定向下都按 UTF-8 吐字节，用子进程管道测一条。
2. 前缀含正则特殊字符（如 `Lid+`、`T.C-`）：识别与成品匹配一律 `re.escape` 前缀，按字面匹配。
3. 成品路径给的是产出目录或包含产出目录：产出文档与锚点文档不算成品（按文档名排除），`.git`、`.venv` 这类以 `.` 开头的目录不往下走。
4. `names` 的模板含四个占位符之外的占位符或格式说明非法：加载时报配置错误（退出码 2），不静默输出残缺名字。
5. 配置里 `documents` 缺失或为空：`overview`/`issue` 按空目录处理（从 1 起），`check` 一份文档都没读到返回退出码 2；`dangling_documents` 等缺少的文档读不到返回退出码 2。

---

## File Structure

- `plugin/skills/numbering-manager/scripts/numbering.py`：唯一脚本。分区：配置加载与合并 → 文档读取与表格解析 → 定义处识别与引用扫描 → 五个子命令 → 输出格式化 → 命令行入口 `main(argv=None)`。
- `plugin/skills/numbering-manager/SKILL.md`：技能入口。frontmatter `name: numbering-manager`、`description`；正文写五个子命令、`--config` 与配置从哪来、退出码；指向 `references/`。
- `plugin/skills/numbering-manager/references/config.md`：配置字段表、合并规则、未知字段与校验错误。
- `plugin/skills/numbering-manager/references/commands.md`：五个子命令的调用形式、输出、JSON 形状、退出码、示例。
- `plugin/skills/numbering-manager/README.md`：写给人看的概述（做什么、怎么调用、配置从哪来）。
- `tests/numbering-manager/test_numbering.py`：unittest 测试。用 `importlib.util.spec_from_file_location` 加载 `scripts/numbering.py`，调 `main([...])`，`contextlib.redirect_stdout` 收输出。运行：`python -X utf8 tests/numbering-manager/test_numbering.py` 或 `bash tests/run.sh numbering-manager`。

### 测试公共部分（Task 1 的 Step 1 一起写进去）

```python
HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent.parent / "plugin" / "skills" / "numbering-manager" / "scripts" / "numbering.py"
spec = importlib.util.spec_from_file_location("numbering", SCRIPT)
numbering = importlib.util.module_from_spec(spec)
spec.loader.exec_module(numbering)

def run(args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = numbering.main(args)
    return rc, out.getvalue()

def make_setup(tmp, files, *configs):
    """tmp 下建文档与配置文件，返回 (根目录, [配置路径...])。"""
    root = Path(tmp)
    for name, text in files.items():
        (root / name).write_text(text, encoding="utf-8")
    paths = []
    for i, cfg in enumerate(configs):
        p = root / ("numbering.%d.json" % i)
        p.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
        paths.append(str(p))
    return root, paths
```

---

### Task 1: 命令行骨架、配置加载与合并、定义处识别、`overview`

**Files:**
- Create: `plugin/skills/numbering-manager/scripts/numbering.py`
- Create: `tests/numbering-manager/test_numbering.py`

**Interfaces:**
- Consumes: （无）
- Produces: `main(argv: list[str] | None = None) -> int`（`argv` 缺省 `sys.argv[1:]`）；输出 JSON 的 `overview` 形态 `{"root": str, "series": [{"prefix": str, "max_defined": int, "next": int, "hint": str | None}]}`。

- [ ] **Step 1：写失败测试（公共部分 + Task 1 用例）**

```python
class ConfigAndOverviewTests(unittest.TestCase):
    def test_unknown_subcommand_exits_2(self):
        rc, out = run(["nosuch", "."])
        self.assertEqual(rc, 2)

    def test_missing_config_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            root, _ = make_setup(t, {})
            rc, out = run(["overview", str(root)])
            self.assertEqual(rc, 2)
            self.assertIn("--config", out)

    def test_config_file_not_found_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            root, _ = make_setup(t, {})
            rc, out = run(["overview", str(root), "--config", str(root / "nope.json")])
            self.assertEqual(rc, 2)
            self.assertIn("nope.json", out)

    def test_overview_merges_two_configs(self):
        with tempfile.TemporaryDirectory() as t:
            docs = {"A.md": "# A\n\n## TM-1 甲\n\n**TM-2 乙**\n"}
            cfg1 = {"documents": ["A.md"], "series": [{"prefix": "TM-"}]}
            cfg2 = {"documents": ["A.md", "B.md"],
                    "series": [{"prefix": "TC-", "number_format": "plain"}]}
            root, paths = make_setup(t, docs, cfg1, cfg2)
            rc, out = run(["overview", str(root), "--config", paths[0], "--config", paths[1], "--json"])
            self.assertEqual(rc, 0)
            got = json.loads(out)
            self.assertEqual([s["prefix"] for s in got["series"]], ["TM-", "TC-"])
            self.assertEqual(got["series"][0]["max_defined"], 2)
            self.assertEqual(got["series"][0]["next"], 3)
            self.assertEqual(got["series"][1]["next"], 1)

    def test_duplicate_prefix_across_configs_exits_2(self):
        # cfg1 与 cfg2 都定义 TC- -> 2，提示里有前缀
    def test_landing_in_both_configs_exits_2(self):
        # 两份配置都有 landing -> 2
    def test_unknown_field_anywhere_exits_2(self):
        # 顶层、系列、define、checks、derive、landing、infeasible、anchors 各放一个未知键 -> 2
    def test_no_series_after_merge_exits_2(self):
        # 只给 {"landing": {...}} -> 2「配置里没有任何系列定义」
    def test_two_derive_series_exits_2(self):
        # 两个系列都配 derive -> 2
    def test_duplicate_without_source_exits_2(self):
        # {"prefix": "TC-", "define": {"headings": False, "bold": True, "table_columns": []}}
        # checks.duplicate 缺省 true -> 2
    def test_prefix_reference_to_undefined_series_exits_2(self):
        # landing.forward_series 里有 "XX-" 而 series 里没有 -> 2
    def test_define_three_ways_and_stray_hint(self):
        # 文档里 TM-1 用标题、TM-2 用加粗；TC- 表首格在表头含齐 table_columns 的表里认；
        # 文档里出现 TC-5 但没有定义处 -> overview --json 的 hint 非 None 且含 TC-5
    def test_empty_documents_overview_from_one(self):
        # 无文档 -> max_defined 0、next 1、hint None
    def test_pipe_utf8(self):
        # 子进程跑脚本，stdout 重定向到管道，环境设 PYTHONIOENCODING=gbk，输出按 UTF-8 可解
```

- [ ] **Step 2：跑测试确认失败**

Run: `python -X utf8 tests/numbering-manager/test_numbering.py`
Expected: FAIL（`numbering.py` 不存在，加载报错）

- [ ] **Step 3：实现 `numbering.py`（Task 1 部分）**

写入 `plugin/skills/numbering-manager/scripts/numbering.py`：

- `main(argv=None)`：解析第一个位置参数为子命令（`overview`/`issue`/`names`/`check`/`reconcile`），未知或缺 → 打印用法、返回 2。公共选项：`--config`（可重复）、`--json`；子命令各自的选项在后面任务加。
- `prefer_utf8(stream)`：照 `issue_ids.py` 的写法（`isatty` 跳过、已是 utf-8 跳过、`reconfigure(encoding="utf-8")`）。
- `load_config(paths)`：
  1. 无 `--config` → 打印「要给 `--config <文件>`」、返回错误；
  2. 逐个读文件（不存在或不是合法 JSON → 错误，含文件路径）；
  3. 检查未知字段：`TOP_KEYS = {"documents", "series", "landing"}`、`SERIES_KEYS = {"prefix", "number_format", "define", "checks", "derive"}`、`DEFINE_KEYS = {"headings", "bold", "table_columns"}`、`CHECKS_KEYS = {"require_nonempty", "duplicate", "contiguous", "dangling_documents"}`、`DERIVE_KEYS = {"template", "procedure_series", "order_field", "case_series", "name_field", "case_columns"}`、`LANDING_KEYS = {"forward_series", "backward_series", "infeasible", "anchors", "partial_marker"}`、`INFEASIBLE_KEYS = {"document", "id_column", "case_column", "series", "case_series", "marker"}`、`ANCHORS_KEYS = {"document"}`；任何层级有未列入的键 → 错误「不认识的配置字段：<键>」；
  4. 合并：`documents` 按首次出现去重；`series` 按 `prefix` 判重（第二份同前缀 → 错误「系列重复定义：<prefix>」）；两份 `landing` → 错误；两份配置里配 `derive` 的系列合计多于 1 → 错误；
  5. 缺省值：`documents` 缺省 `[]`、`series` 缺省 `[]`、`number_format` 缺省 `"plain"`（别的值报错）、`define.headings` 缺省 `True`、`define.bold` 缺省 `True`、`define.table_columns` 缺省 `[]`、`checks.require_nonempty` 缺省 `True`、`checks.duplicate` 缺省 `True`、`checks.contiguous` 缺省 `False`、`checks.dangling_documents` 缺省 `[]`；`derive` 配了必须六项齐全；`infeasible` 配了必须六项齐全；`anchors` 配了必须有 `document`；
  6. 校验：`series` 为空 → 错误「配置里没有任何系列定义」；`duplicate` 为真而 `define.headings` 为假且 `table_columns` 为空 → 错误；任何前缀引用（`derive.procedure_series`、`derive.case_series`、`landing.forward_series`、`landing.backward_series`、`landing.infeasible.series`、`landing.infeasible.case_series`）不在 `series` 的前缀集合里 → 错误「引用了没有定义的系列前缀：<前缀>」。
- `read_documents(root, names)`：读 `<root>/<name>`，缺的跳过；返回 `{name: text}`。
- `tables(text)`：照 `check_docs.py` 的 `tables` 规则（连续 `|` 行、第二行分隔行、`split_row` 按 `|` 切并去掉首尾空格）。
- `defined(texts, series)`：只在传入文档（`documents`）里认；`headings` 为真认标题行（`^#{1,6}` 行内 `re.escape(prefix) + r"(\d+)"`），`bold` 为真认 `**…前缀数字…**`，`table_columns` 非空认表头含齐这些栏名的表首格、为空认任何表首格；前缀一律 `re.escape`。
- `referenced(texts, prefix)`：`re.escape(prefix) + r"(\d+)"` 的全部匹配。
- `overview`：读配置 → 读 `documents` → 每系列算 `max_defined`、`next`、`hint`（引用里最大号 > 已定义最大号时的提示文本）→ 输出人读表或 JSON。

- [ ] **Step 4：跑测试确认通过**

Run: `python -X utf8 tests/numbering-manager/test_numbering.py`
Expected: PASS

- [ ] **Step 5：提交**

```bash
git add plugin/skills/numbering-manager/scripts/numbering.py tests/numbering-manager/test_numbering.py
git commit -m "feat(numbering-manager): 命令行骨架、配置合并与 overview"
```

---

### Task 2: `issue` 发号

**Files:**
- Modify: `plugin/skills/numbering-manager/scripts/numbering.py`
- Modify: `tests/numbering-manager/test_numbering.py`

**Interfaces:**
- Consumes: Task 1 的 `load_config`、`read_documents`、`defined`、`referenced`、`main`。
- Produces: `issue` 子命令；JSON 形态 `{"prefix": str, "numbers": [str], "hint": str | None}`。

- [ ] **Step 1：写失败测试**

```python
class IssueTests(unittest.TestCase):
    def test_issue_next_and_count(self):
        # 文档定义 TC-1..TC-3；issue <root> TC- --count 2 --json
        # -> rc 0, numbers == ["TC-4", "TC-5"]
    def test_issue_missing_dash_exits_2(self):
        # 盘上有 TC-1，issue <root> TC -> rc 2，提示含「-」与「不发号」，numbers 为空（JSON {"ok": false, ...}）
    def test_issue_unknown_prefix_default_define(self):
        # 配置里没有 Lid-；文档 ## Lid-1 甲 -> issue <root> Lid- -> "Lid-2"
    def test_issue_regex_metachar_prefix(self):
        # 前缀 "Lid+" 或 "T.C-" 按字面匹配，不当正则
    def test_issue_stray_hint(self):
        # 文档出现 TC-9 但没有定义处 -> numbers ["TC-4"] 且 hint 非 None
```

- [ ] **Step 2：跑测试确认失败**

Run: `python -X utf8 tests/numbering-manager/test_numbering.py -k Issue`
Expected: FAIL

- [ ] **Step 3：实现 `issue`**

前缀以分隔符（`-`）结尾检查：前缀不在 `series` 里且不以 `-` 结尾、盘上存在 `前缀 + "-"` 的编号 → 退出码 2「是不是漏了结尾的 `-`？这次不发号」。基准 = 该前缀已定义最大号（在 `documents` 里按该系列 `define` 认；不在 `series` 里按「标题、加粗标签、任何表首格」认）+ 1；`--count N`（正整数，缺省 1）连续打印 N 个。悬空提示同 `overview`。

- [ ] **Step 4：跑测试确认通过**

Run: `python -X utf8 tests/numbering-manager/test_numbering.py -k Issue`
Expected: PASS

- [ ] **Step 5：提交**

```bash
git add plugin/skills/numbering-manager/scripts/numbering.py tests/numbering-manager/test_numbering.py
git commit -m "feat(numbering-manager): issue 子命令发号"
```

---

### Task 3: `check` 文档内编号校验

**Files:**
- Modify: `plugin/skills/numbering-manager/scripts/numbering.py`
- Modify: `tests/numbering-manager/test_numbering.py`

**Interfaces:**
- Consumes: Task 1 的加载、读取、识别函数。
- Produces: `check` 子命令；JSON 形态 `{"ok": bool, "errors": [问题], "warnings": [问题]}`；问题 `{"series": str | None, "rule": str, "message": str, "where": str | None}`。

- [ ] **Step 1：写失败测试**

```python
class CheckTests(unittest.TestCase):
    def test_check_ok(self):
        # 每系列非空、无重复、无悬空 -> rc 0, ok True
    def test_require_nonempty(self):
        # documents 有但某系列一个编号都没有 -> rc 1, rule "require_nonempty"
    def test_duplicate_table_and_heading(self):
        # 表首格两条 TC-1 -> duplicate；两个 ## TM-1 标题 -> duplicate；加粗标签重复不算
    def test_contiguous_for_dec_only(self):
        # DEC- 配 contiguous true、有 DEC-1 与 DEC-3 -> rc 1, rule "contiguous"；
        # 另一系列不配 contiguous、有 TC-1 与 TC-3 -> 不算错
    def test_dangling(self):
        # TC 系列 dangling_documents 指向文档，文档里引 DATA-9 无定义处 -> rule "dangling"
    def test_format_zero_pad(self):
        # 定义处 TC-01 -> rc 1, rule "format"；正文里光写「TC- 前缀」不报
    def test_check_no_docs_exits_2(self):
        # documents 里的文件都不存在 -> rc 2
```

- [ ] **Step 2：跑测试确认失败**

Run: `python -X utf8 tests/numbering-manager/test_numbering.py -k Check`
Expected: FAIL

- [ ] **Step 3：实现 `check`**

对每个系列按固定顺序查（非空 → 重复 → 连号 → 悬空 → 形制）：`require_nonempty`；`duplicate`（`table_columns` 非空数表首格、为空数标题，加粗不数）；`contiguous`（集合须为 `1..n`）；`dangling_documents`（在列出文档里扫引用，减定义集合）；形制（定义处与 `dangling_documents` 里的引用里，数字以 `0` 开头且长度 > 1 → 错误）。每类问题填 `series`、`rule`、`message`、`where`（文档名与行号或行首文字）。有错误退出码 1，仅提示 0；一份文档都没读到（`documents` 全缺）退出码 2。

- [ ] **Step 4：跑测试确认通过**

Run: `python -X utf8 tests/numbering-manager/test_numbering.py -k Check`
Expected: PASS

- [ ] **Step 5：提交**

```bash
git add plugin/skills/numbering-manager/scripts/numbering.py tests/numbering-manager/test_numbering.py
git commit -m "feat(numbering-manager): check 子命令校验文档内编号"
```

---

### Task 4: `names` 按模板派生名字

**Files:**
- Modify: `plugin/skills/numbering-manager/scripts/numbering.py`
- Modify: `tests/numbering-manager/test_numbering.py`

**Interfaces:**
- Consumes: Task 1 的加载、读取、`tables`。
- Produces: `names` 子命令；JSON 形态 `{"procedures": [{"procedure": str, "names": [str]}]}`。

- [ ] **Step 1：写失败测试**

```python
class NamesTests(unittest.TestCase):
    def test_order_by_order_field_not_id(self):
        # 规程块「**有序执行测试用例**：TC-6、TC-1」；用例表有英文名 first_case/sixth_case
        # 模板 "tp{procedure:02d}-{position:02d}-{case}-{name}" -> tp01-01-TC-6-sixth_case、tp01-02-TC-1-first_case
    def test_single_procedure(self):
        # names <root> TP-2 只出 TP-2 一行
    def test_bad_heading_exits_2(self):
        # 规程标题写成「一、TP-1 主干」 -> rc 2，含「标题没以编号起头」
    def test_missing_case_and_name_exits_2_whole_batch(self):
        # 一条规程引了不存在的 TC、一条英文名为空 -> rc 2，stdout 不输出任何目录名行
    def test_over_width_exits_2(self):
        # 第 100 条用例位置 -> 02d 装不下 -> rc 2
    def test_unknown_placeholder_in_template_exits_2(self):
        # 模板 "{bogus}" -> 加载时报配置错误 rc 2
    def test_names_json(self):
        # {"procedures": [{"procedure": "TP-1", "names": [...]}]}
```

- [ ] **Step 2：跑测试确认失败**

Run: `python -X utf8 tests/numbering-manager/test_numbering.py -k Names`
Expected: FAIL

- [ ] **Step 3：实现 `names`**

`derive` 只能配在一个系列（Task 1 已校验）。用 `procedure_series` 前缀在 `documents` 里找以「前缀 + 数字」起头的标题切块（标题到下一个标题）；没以前缀起头但含编号 → 2。规程号参数格式 `<procedure_series><数字>`；没给规程号而一条规程都没有 → 2。`order_field` 认加粗字段 `**<字段>**：…` 与两列表格行 `| <字段> | … |`，按栏里引用顺序数位次。用例表 = 表头含齐 `case_columns`，取 `name_field` 栏；查不到用例或英文名为空 → 2。模板用 `str.format`，只允许 `procedure`、`position`、`case`、`name` 四个占位符（加载时校验模板，未知占位符 → 2）；把 `procedure` 与 `position` 代入时检查是否超出格式说明的位宽（如 `:02d` 的 2 位）→ 超出 2。任何一处不过 → 整批不输出、退出码 2。

- [ ] **Step 4：跑测试确认通过**

Run: `python -X utf8 tests/numbering-manager/test_numbering.py -k Names`
Expected: PASS

- [ ] **Step 5：提交**

```bash
git add plugin/skills/numbering-manager/scripts/numbering.py tests/numbering-manager/test_numbering.py
git commit -m "feat(numbering-manager): names 子命令按模板派生名字"
```

---

### Task 5: `reconcile` 落成对账

**Files:**
- Modify: `plugin/skills/numbering-manager/scripts/numbering.py`
- Modify: `tests/numbering-manager/test_numbering.py`

**Interfaces:**
- Consumes: Task 1 的加载、读取、识别函数。
- Produces: `reconcile` 子命令；JSON 形态 `{"ok": bool, "partial": bool, "forward": [问题], "backward": [问题], "anchors": [问题], "warnings": [问题]}`。

- [ ] **Step 1：写失败测试**

```python
class ReconcileTests(unittest.TestCase):
    def test_ok(self):
        # 文档定义 TC-1/TM-1，成品文件写 TC_1、TM-1；landing：forward/backward 含两者
        # -> rc 0, ok True, partial False
    def test_forward_missing(self):
        # 成品里没有 TC-2 -> rc 1, forward 里 rule "forward" 且 message 含 TC-2
    def test_backward_dangling(self):
        # 成品里写 DEC-9 文档没有定义 -> rc 1, backward 里 rule "backward"
    def test_partial_downgrades_forward(self):
        # --landing-status partial -> 正向缺失进 warnings，ok True，rc 0
    def test_not_yet_exits_3_without_reading_docs(self):
        # 锚点文档不存在 + --landing-status not-yet -> rc 3，不是 2
    def test_infeasible_excluded(self):
        # 对应表里 TCOV-2 标「不可行」且用例列为空 -> 成品缺 TCOV-2 不报
    def test_anchor_refs(self):
        # 锚点文档有 ### 1.2 与 **4. 标题**、**第 3 条：标题**；文档里引「1.2 第 4 小节第 3 条」-> 通过；
        # 引「1.2 第 4 小节第 9 条」-> rc 1, anchors 里 rule "anchor"；
        # 锚点文档自己里「第 4 小节」不带节号 -> 能认
    def test_excludes_docs_and_dot_dirs(self):
        # 成品路径传根目录（含文档本身）与 .hidden 目录 -> 文档不算成品、.hidden 不读
    def test_skipped_binary_and_large_reported(self):
        # 成品目录放非 UTF-8 文件 -> warnings 有 unreadable；>8MB 文件 -> too_large
    def test_reconcile_no_path_exits_2(self):
        # 没给成品路径且状态 landed -> rc 2
    def test_reconcile_json_shape(self):
        # 键齐全，partial 为布尔
```

- [ ] **Step 2：跑测试确认失败**

Run: `python -X utf8 tests/numbering-manager/test_numbering.py -k Reconcile`
Expected: FAIL

- [ ] **Step 3：实现 `reconcile`**

按设计文档的 7 步：`not-yet` 在配置校验后直接退出 3（不读文档与成品）；判成品路径；`read_documents` 读全部文档（`documents` + `dangling_documents` + `infeasible.document` + `anchors.document`，非 `documents` 的读不到 → 2；定义处只在 `documents` 里认）；成品扫描（目录递归、跳过以 `.` 开头的任何路径段、>8 MB 跳过并记 `too_large`、非 UTF-8 跳过并记 `unreadable`、按文档名排除全部文档）；正向（`forward_series` 减不可行覆盖项，在成品里按 `-` 或 `_` 分隔、不补零找，缺的进 `forward`；`partial` 时进 `warnings`）；反向（`backward_series` 成品里出现减定义，多出的进 `backward`）；引用锚点（`anchors` 配了时，解析 `### X.Y 标题`、`**N. 标题**`、`**第 N 条：标题**`，在全部文档与成品里找 `X.Y 第 N 小节第 M 条`、`X.Y 第 N 小节`，不带节号的只在锚点文档自己里认，指不到的进 `anchors`，同引用多处归并写明处数）；汇总：有错退出码 1，否则 0。不可行判定按 `id_column` / `case_column` / `series` / `case_series` / `marker`。

- [ ] **Step 4：跑测试确认通过**

Run: `python -X utf8 tests/numbering-manager/test_numbering.py -k Reconcile`
Expected: PASS

- [ ] **Step 5：提交**

```bash
git add plugin/skills/numbering-manager/scripts/numbering.py tests/numbering-manager/test_numbering.py
git commit -m "feat(numbering-manager): reconcile 子命令对账与引用锚点"
```

---

### Task 6: 技能文档（`SKILL.md`、`references/`、`README.md`）与收尾验证

**Files:**
- Create: `plugin/skills/numbering-manager/SKILL.md`
- Create: `plugin/skills/numbering-manager/references/config.md`
- Create: `plugin/skills/numbering-manager/references/commands.md`
- Create: `plugin/skills/numbering-manager/README.md`

**Interfaces:**
- Consumes: 五个子命令的调用形式、配置字段与退出码（来自 Task 1–5 的实现与设计文档）。
- Produces: 技能入口与文档。

- [ ] **Step 1：读 `shared-skills:skill-judge` 的创建用法**

读 `plugin/skills/skill-judge/SKILL.md` 的创建用法与报告规则，按其要求写 `description`：做什么（通用编号管理：发号、扫描定义与引用、校验、落成对账、按模板派生名字）、何时用（业务方要管理文档与成品里的编号时）、反向边界（不用于非编号的文档检查，如栏目、禁用词、文档结构）。

- [ ] **Step 2：写 `SKILL.md`**

frontmatter `name: numbering-manager` 与 `description`（按 Step 1）。正文写：做什么；五个子命令各一句话作用与调用形式；`--config <文件>` 必给、可多份；配置由调用方给出（指向 `references/config.md`）；输出与退出码（指向 `references/commands.md`）；不出现也不指向 `README`。

- [ ] **Step 3：写 `references/config.md` 与 `references/commands.md`**

`config.md`：顶层字段、系列定义字段、`landing` 字段、缺省值、合并与判重规则、加载校验错误（对应设计「数据结构与状态」栏）。`commands.md`：五个子命令的输入表、输出形态、JSON 形状、退出码表、示例（对应设计「接口」与「处理逻辑与错误」栏）。两份都用中文写；不写本机绝对路径；本地链接只指向包内存在的文件。

- [ ] **Step 4：写 `README.md`**

写给人看的概述：做什么、五个子命令、配置从哪来、测试在哪。可提 `SKILL.md` 与 `references/` 的文件名；不写流程细节。

- [ ] **Step 5：跑测试与链接检查**

Run: `bash tests/run.sh numbering-manager`
Expected: `全部通过`

Run: `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/numbering-manager`
Expected: 退出码 0，无坏链

Run: `grep -rnE 'TM-|TCOV-|TC-|TP-|DATA-|ENV-|DEC-|Test Model Specification|Test Case Specification' plugin/skills/numbering-manager`
Expected: 无输出（业务词只出现在测试夹具里）

- [ ] **Step 6：提交**

```bash
git add plugin/skills/numbering-manager
git commit -m "docs(numbering-manager): 补技能正文、配置与命令说明、README"
```

---

## 自检记录

- **Spec 覆盖**：设计的「接口」五子命令 → Task 1/2/3/4/5；「数据结构」配置 schema → Task 1；「处理逻辑与错误」→ Task 1–5；「抽象」与约束 → Global Constraints 与 Task 6；「what's left to the builder」的 SKILL.md、references、README、测试、链接检查 → Task 6。
- **步骤扫描**：每个任务都有写测试 → 跑失败 → 实现 → 跑通过 → 提交；实现步骤只给签名与要点，不抄程序体。
- **类型一致**：`main(argv)`、`load_config`、`read_documents`、`tables`、`defined`、`referenced` 在任务间同名；JSON 键名与设计一致。
- **Review Focus 落点**：第 1 条 → Task 1 `test_pipe_utf8`；第 2 条 → Task 2 `test_issue_regex_metachar_prefix`；第 3 条 → Task 5 `test_excludes_docs_and_dot_dirs`；第 4 条 → Task 4 `test_unknown_placeholder_in_template_exits_2`；第 5 条 → Task 1 `test_empty_documents_overview_from_one`、Task 3 `test_check_no_docs_exits_2`。
- **比例**：计划约与设计文档等长，代码块只含测试代码与命令，不含实现体。
