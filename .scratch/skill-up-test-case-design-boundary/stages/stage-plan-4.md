# 阶段 4：两侧技能边界改造 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `plugin/skills/test-case-design/` 收缩为只出六份测评方案并把编号校验交给 `numbering-manager`，把落地方案、落成、跑测、失败回灌与迁出资产落到 `C:\Study\skill-up\skills\skill-upper\`，两边测试按新边界改完。

**Architecture:** 两侧只通过六个固定文件名的测评方案与 `numbering.py` 命令行交互。`test-case-design/scripts/check_docs.py` 做六份契约检查、用子进程调 `numbering.py check --json` 与 `names --json`；`skill-upper/scripts/check_landing.py` 只读落地方案的成品落点表、判落成状态，再调 `numbering.py reconcile`；`skill-upper/scripts/check_landing_spec.py` 只查落地方案结构与出处词。编号配置两份：`test-case-design/numbering.json` 随产出目录复制，`skill-upper/numbering.json` 放技能目录。

**Tech Stack:** Python 3 标准库（`json`、`re`、`subprocess`、`pathlib`）、bash（`prepare-local.sh`）、Markdown 技能文档、本仓库 Python 测试脚本。

**Spec:** [stage-design-4.md](stage-design-4.md)；它开头引用的 [architecture-design.md](../architecture-design.md)、[high-level-design.md](../high-level-design.md)、[requirements.md](../requirements.md) 与 `GLOSSARY.md` 一并读。

## Global Constraints

- 本仓库留在 `main` 分支工作，不 `git switch` / `git checkout` 切分支；`C:\Study\skill-up` 下的改动**只改工作区，不提交不推送**（等用户决定）；本仓库只提交任务里列出的路径。
- 提交信息用中文，不加任何 AI 署名（不加 `Co-Authored-By:` 这类行）。
- 技能正文与文档用中文；`skill-upper` 的 `SKILL.md`、`references/` 与 `README.md` 用英文（`README.zh.md` 用中文），交叉处括注中文固定叫法（测评方案、落地方案、落成、落地方式）；`skill-upper/assets/` 两份落地方案模板与示例用中文（落地方案本身是中文文档）。
- 正文不出现非 BMP 字符（emoji、补充平面汉字等）；文件名、目录名用英文。
- `plugin/` 下不放测试材料；技能正式内容（`SKILL.md`、`references/`、`scripts/`）不出现也不指向 `README`；本地链接都有效；技能正式内容里不写本机绝对路径（模板示例的占位写法除外）。
- 不改 `plugin/skills/numbering-manager/`（阶段 3 冻结）；不改 `plugin/hooks/skill-up-check`、`checks/verify.d/`、`tests/prepare-local/`、安装副本 `~/.claude/skills/skill-upper/`（归阶段 5）。
- 两份 `numbering.json` 逐字照 Spec 的 JSON 写；编号配置只读不写；调用方只把配置路径传给编号技能，不解析配置内容。
- 编号技能子进程一律 `subprocess.run(..., capture_output=True, text=True, encoding="utf-8")`；退出码透传 0/1/2/3，`2` 是输入错误，`3` 是还没落成。
- 修改文件用 Read/Edit/Write；删除文件用 `rm`；命令里的路径写全（绝对路径）；临时产物放 `C:/Study/shared-skills/.tmp/` 下，最后删掉。
- 落定的事实引用 Spec 已定的口径，不自行加需求：`numbering.project.json` 只能新增系列是使用约定、不另校验；缺落地方案退 3；六份不齐跳过编号校验与目录名比对、退 1。

## Review Focus

1. **重定向到管道时的中文输出**：`check_docs.py` 作为子进程被跑、且依赖链里又起 `numbering.py` 子进程时，中文仍按 UTF-8 落字节（`PYTHONIOENCODING=gbk` 下验）。Task 1 的 `check_pipe_utf8` 覆盖。
2. **编号技能缺失或报输入错误**：找不到 `numbering.py`、配置坏 JSON、项目配置重复前缀时，`check_docs.py` 与 `check_landing.py` 都退 2、打中文提示、不抛堆栈。Task 1 `NUMBERING_CASES`、Task 2 验证脚本覆盖。
3. **六份不齐时不被编号技能覆盖错误**：缺一份文档时 `check_docs.py` 必须跳过编号校验与 `names`、打印跳过提示、最终退 1，而不是让编号技能的「读不到差引用文档」退 2。Task 1 `CASES` 的「缺一份文档」覆盖。
4. **落地方案成品落点块的「注：」与四级标题**：`注：` 行里的「还没落成」不能当成还没落成；`#### 1.3 成品落点` 切块要按自己的级数切、不吞下一节；表里一格写着「还没落成」要报错而不是当路径。Task 2 验证脚本的 `note-and-level4`、`cell-not-yet`、Task 2 自检脚本用例覆盖。
5. **落地方案缺失与成品路径来源分岔**：没有 `Implementation Specification.md` 时无论命令行给不给路径都按 `not-yet` 退 3；有文件但没路径、也没写「还没落成」时退 2 并说「没拿到成品路径」；命令行路径 + 落点表路径 + 「还没落成」同时出现时按 `partial`。Task 2 验证脚本覆盖。

---

## File Structure

本仓库（`C:\Study\shared-skills`）：

- `plugin/skills/test-case-design/numbering.json`：六份文件名与七类系列定义、检查规则、派生名字模板（新建）。
- `plugin/skills/test-case-design/scripts/check_docs.py`：六份契约检查 + 调编号技能 `check`/`names`；删第七份检查组与编号规则实现（改写）。
- `plugin/skills/test-case-design/SKILL.md`、「references/流程.md」「references/文档模板.md」「references/文档示例.md」「references/异常处理.md」「README.md」：删第七份、落成、评测方案、harness 内容，改编号命令（Task 1 先改词表节，Task 5 改其余）。
- `plugin/skills/test-case-design/references/实施方案规格说明.md`、`references/评测方案/`、`references/harness/`、`scripts/issue_ids.py`、`scripts/check_landing.py`、`compat.env`：删除（Task 5）。
- `tests/test-case-design/test_check_docs.py`：按新边界改并补用例（Task 1）。
- `tests/test-case-design/test_example.py`：只查六份示例与 `numbering.json`（Task 5）；`test_issue_ids.py`、`test_check_landing.py` 删除（Task 5）。

`C:\Study\skill-up\skills\skill-upper`（下称 `<skill-upper>`）：

- `<skill-upper>/numbering.json`：落成侧编号规则（只有 `landing` 块，新建）。
- `<skill-upper>/scripts/check_landing.py`：读成品落点表、定落成状态、调 `numbering.py reconcile`（新建）。
- `<skill-upper>/scripts/check_landing_spec.py`：落地方案自检（新建）。
- `<skill-upper>/scripts/prepare-local.sh`：迁移原准备脚本、改用法行（新建）。
- `<skill-upper>/compat.env`：`skill_up_cli=0.17.0`（新建）。
- `<skill-upper>/assets/implementation-spec-template.md`、`implementation-spec-example.md`：落地方案写作契约与填写示例（新建）。
- `<skill-upper>/references/harness-claude-code.md`、`references/skill-up-design.md`、`references/landing-exceptions.md`：迁写与新建。
- `<skill-upper>/SKILL.md`、`references/landing.md`、`references/run-discipline.md`、`README.md`、`README.zh.md`：改写。

---

### Task 1: `test-case-design` 的编号配置、`check_docs.py` 与 `test_check_docs.py`

**Files:**
- Create: `plugin/skills/test-case-design/numbering.json`
- Modify: `plugin/skills/test-case-design/scripts/check_docs.py`
- Modify: `plugin/skills/test-case-design/SKILL.md`（只改「六份里不许出现的东西」一节）
- Test: `tests/test-case-design/test_check_docs.py`

**Interfaces:**
- Consumes: `plugin/skills/numbering-manager/scripts/numbering.py` 的 `check --json`、`names --json`（形状见 `plugin/skills/numbering-manager/references/commands.md`）。
- Produces:
  - `check_docs.py <产出目录>` 退出码 0/1/2；`check_docs.py --rules` 退出码 0/2。
  - `check_docs.NUMBERING: Path`（同插件兄弟目录 `../numbering-manager/scripts/numbering.py`）。
  - `check_docs.configs_for(root: Path) -> list[str]`（`root/numbering.json`，存在则追加 `root/numbering.project.json`）。
  - `check_docs.numbering_call(subcmd: str, root: Path, configs: list[str], extra=()) -> subprocess.CompletedProcess`（命令 `[sys.executable, str(NUMBERING), subcmd, str(root), *extra, "--config", 每份配置..., "--json"]`）。
  - 改后签名（括号里是现在的签名）：`check_model(text, rep)`（不变）；`check_case(text, rep, tms)`（现为 `(text, rep, tms, datas, envs)`）；`check_proc(text, rep, tcs, names_map, layers=None)`（现为 `(text, rep, tcs, datas, envs, names, layers=None)`）；`check_batches(text, rep, tps, names_map)`（现为 `(text, rep, tps, order, names)`）；`check_case_dirs(head, body, rep, names_map)`（现为 `(head, body, rep, order, names)`）；`check_flat(text, rep, name, cols, prefix, used=None)`（不变）；`check_decision(text, rep)`（不变）。
  - `names_map: dict[int, list[str]]`：编号技能 `names` 的 `procedures` 里 `procedure` 取末尾数字为键、`names` 列表为值。`names_map is None` 表示 `names` 退 2（派生失败），`check_case_dirs` 整块跳过。
  - `test_check_docs.py` 的 `make(root, tweak, drop, extra=None)` 默认把 `plugin/skills/test-case-design/numbering.json` 复制进 `root/numbering.json`（`"numbering.json" in drop` 时不复制；`extra` 里给了 `"numbering.json"` 内容时写那份内容）。

- [ ] **Step 1: 写 `plugin/skills/test-case-design/numbering.json`**

逐字照下面写（UTF-8，键名 `snake_case`）：

```json
{
  "documents": [
    "Test Model Specification.md",
    "Test Case Specification.md",
    "Test Procedure Specification.md",
    "Test Data Requirements.md",
    "Test Environment Requirements.md",
    "Decision Basis.md"
  ],
  "series": [
    {
      "prefix": "TM-",
      "checks": {"contiguous": false, "dangling_documents": []}
    },
    {
      "prefix": "TCOV-",
      "define": {
        "headings": true,
        "bold": true,
        "table_columns": ["唯一标识符", "描述", "风险等级", "可追溯性"]
      },
      "checks": {"contiguous": false, "dangling_documents": []}
    },
    {
      "prefix": "TC-",
      "define": {
        "headings": true,
        "bold": true,
        "table_columns": ["唯一标识符", "目标", "输入", "预期结果"]
      },
      "checks": {"contiguous": false, "dangling_documents": ["Test Procedure Specification.md"]}
    },
    {
      "prefix": "TP-",
      "checks": {"contiguous": false, "dangling_documents": []},
      "derive": {
        "template": "tp{procedure:02d}-{position:02d}-TC-{case}-{name}",
        "procedure_series": "TP-",
        "order_field": "有序执行测试用例",
        "case_series": "TC-",
        "name_field": "英文名",
        "case_columns": ["唯一标识符", "目标", "输入", "预期结果"]
      }
    },
    {
      "prefix": "DATA-",
      "define": {
        "headings": true,
        "bold": true,
        "table_columns": ["唯一标识符", "描述", "重置需求"]
      },
      "checks": {
        "contiguous": false,
        "dangling_documents": ["Test Case Specification.md", "Test Procedure Specification.md"]
      }
    },
    {
      "prefix": "ENV-",
      "define": {
        "headings": true,
        "bold": true,
        "table_columns": ["唯一标识符", "测试环境项", "描述"]
      },
      "checks": {
        "contiguous": false,
        "dangling_documents": ["Test Case Specification.md", "Test Procedure Specification.md"]
      }
    },
    {
      "prefix": "DEC-",
      "define": {
        "headings": true,
        "bold": true,
        "table_columns": ["唯一标识符", "在哪一步", "决定", "考虑过的其他做法", "依据", "依据的来源"]
      },
      "checks": {"contiguous": true, "dangling_documents": []}
    }
  ]
}
```

- [ ] **Step 2: 改 `SKILL.md` 的「六份里不许出现的东西」一节**

把这一节整节换成下面内容（其余节本任务不动）：

```markdown
## 六份里不许出现的东西

六份测评方案要能原样拿去当代码或技能的测试依据，所以它们不认任何一种具体环境。**通用规则：六份通用稿不认任何落地方式**——不写落地方式的名字、它自己的配置文件名、它给判据留的目录名。这一条不举具体工具名，也不是机械检查项，靠人看。

| 词 | 为什么 |
|:---|:---|
| WSL2 | 具体环境名。要写就写「默认就是本机」，或者写这一条环境项管的是什么 |
| Docker | 同上 |
| 本机 Windows | 同上；「本机」两个字就够，不必点名是哪个系统 |

`scripts/check_docs.py` 按这张表左列查**具体环境名**，命中就报**错**，不降成提示；范围是除 `Decision Basis.md` 外的五份——那一份记的是过程，「当时定的是本机 Windows」是照实记，不是违规。`LEAKED` 那六个词（`references/`、`GB/T`、`TD1`～`TD4`）仍由它查，六份都查。

**编号由编号技能查。**`scripts/check_docs.py` 自己不做编号规则：它把产出目录的 `numbering.json`（与可选的 `numbering.project.json`）交给 `numbering-manager`，由编号技能的 `check` 查非空、重复、连号、悬空、形制，`names` 派生测试规程的目录名；产出目录缺 `numbering.json` 时它报输入错误，不跳过编号检查。编号怎么编见 `references/文档模板.md` 第二节。
```

- [ ] **Step 3: 改测试 `tests/test-case-design/test_check_docs.py`（先写测试）**

按下面逐项改：

1. 顶部加 `import json` 与 `SKILL_DIR = HERE.parent.parent / "plugin" / "skills" / "test-case-design"`、`NUMBERING = SKILL_DIR / "numbering.json"`。
2. 删掉 `IMPL`、`IMPL_TEXT`、`IMPL_TWO_TEXT`、`IMPL_CASES` 与被它们使用的第 7 份相关注释；删 `main()` 里 `IMPL_CASES` 那一轮循环。
3. `make(root, tweak, drop, extra=None)` 改为：`docs = dict(BASE)` 之后加一行 `docs["numbering.json"] = NUMBERING.read_text(encoding="utf-8")`，其余不动（`if extra: docs.update(extra)` 在它后面，所以 `extra` 给了 `"numbering.json"` 就写那一份内容；`drop` 里含 `"numbering.json"` 就不写它）。
4. 已有用例里期望的文字改成编号技能的输出口径：
   - 「基线」want 改成列表 `["编号技能检查通过：非空、重复、连号、悬空、形制", "机械项全过"]`。
   - 「缺一份文档」want 改成列表 `["缺这份文档", "六份不齐，编号检查与目录名比对跳过"]`。
   - 「模型两个同号标题」的 `编号重复定义：TM-1（2 处）` 改成 `编号重复定义：TM-1 出现 2 处`；「规程两个同号标题」「覆盖项两行同号」「用例两行同号」「数据项两行同号」「环境项两行同号」同样把 `<号>（2 处）` 改成 `<号> 出现 2 处`。
   - 「覆盖项两个编号各两行」原期望 `编号重复定义：TCOV-1（2 处）、TCOV-2（2 处）` 改成列表 `["编号重复定义：TCOV-1 出现 2 处", "编号重复定义：TCOV-2 出现 2 处"]`。
   - 「决策两行同号且缺 DEC-1」want 改成列表 `["编号重复定义：DEC-2 出现 2 处", "编号不是从 1 起连续"]`。
   - 「决策依据的头一条被删了或被改过号」want 改成列表 `["编号不是从 1 起连续", "编号重复定义：DEC-2 出现 2 处"]`。
   - 「没有覆盖项清单表也没有任何定义」want 改成列表 `["系列 TCOV- 一个编号都没有", "没找到覆盖项清单表"]`。
   - 「数据项用了项目自己的编号」want 改成 `系列 DATA- 一个编号都没有`。
   - 「用例只用标题定义、没有用例表：不报行数对不上」：现在 `names` 派生查不到表格里的用例定义，退出码改期望 1，want 改成列表 `["查不到这条用例的定义", "!对不上"]`，标题改为说明「不报行数对不上，但编号技能派生名字报错」。
   - 三个「落地方式词」用例改名并改期望：`skill-up` 出现在模型、`eval.yaml` 出现在数据需求、`skill-up` 出现在决策依据，都期望退出码 0、`机械项全过`（不再报禁用词）；`Docker` 命中、`Decision Basis.md` 里的「本机 Windows」豁免、`references/` 出处词命中三条照旧。
   - 「落成评测用例的行填了『用例目录名』，与执行顺序对得上」want 改成 `与编号技能派生的名字逐项对得上`。
   - 「目录名少一段」「目录名里规程号那段位数不够」「位次与『有序执行测试用例』栏对不上」「第一段的规程号不是本行『规程』栏那条」「第三段的用例号没有定义处」「第四段的英文名与用例表里那一栏不一致」六条 want 全改成 `对不上`，退出码 1；「落成评测用例的那一行整栏空着」保持 `「用例目录名」栏是空的`。
5. 更新单起的三条：
   - `check_batches_missing_tp()`：调用改 `check_docs.check_batches(text, check_docs.Report(), {1, 2}, {1: ["tp01-01-TC-1-verify_a"]})`。
   - `check_case_dirs_list()`：把 `CASE_NAMES_TWO` 换成 `NAMES_MAP = {1: ["tp01-01-TC-1-verify_a", "tp01-02-TC-2-verify_b"]}`；调用改 `check_docs.check_batches(text, rep, tps, NAMES_MAP)`；`order` 变量删掉；变体期望保持 `目录名清单里少`、`重复了`、`一条规程一行`、`没有「执行器」栏`、`自代理`。
   - `check_env_word_scope()`：`if len(listed) < 6` 改成 `if len(listed) < len(check_docs.ENV_WORDS)`，提示文字改成「SKILL.md 那张表只解析出 %d 个词，三个具体环境名都没到」。
   - 顺手把测试文件里仍讲「第七份」「方案节」「模板第十节」「落成约定」「六个都没到」的注释改成新口径（第 153–155、182–183、200–201、462–463 行附近及词表那组上方的注释）。
6. 新增 `NUMBERING_CASES`：六元组 `(title, tweak, drop, extra, want_code, want_text)`，与 `IMPL_CASES` 同一形状（`CASES` 仍是五元组）；`main()` 里照 `IMPL_CASES` 那一轮的写法单起一轮：

```python
PROJECT_EXT = json.dumps({"series": [
    {"prefix": "EXT-", "checks": {"contiguous": True}}]}, ensure_ascii=False)
PROJECT_DUP = json.dumps({"series": [{"prefix": "TC-"}]}, ensure_ascii=False)

NUMBERING_CASES = [
    ("缺 numbering.json：报输入错误并提示原样复制",
     None, ("numbering.json",), None, 2, ["numbering.json", "原样复制"]),
    ("numbering.json 不是合法 JSON：编号技能报输入错误，check_docs 退出码 2",
     None, (), {"numbering.json": "{ not json"}, 2, "配置不是合法 JSON"),
    ("项目配置新增系列被检查：EXT- 缺号由编号技能报出",
     (DATA, "| DATA-1 | demo_text | 一段文本 | 不需要 |",
      "| DATA-1 | demo_text | 一段文本 | 不需要 |\n\n## EXT-1 甲\n\n## EXT-3 丙"),
     (), {"numbering.project.json": PROJECT_EXT}, 1, "缺号：EXT-2"),
    ("项目配置与主配置前缀重复：编号技能报输入错误，退出码 2",
     None, (), {"numbering.project.json": PROJECT_DUP}, 2, "系列重复定义：TC-"),
    ("编号补零 TC-01：编号技能报形制错误，退出码 1",
     (CASE, "| TC-1 | verify_a", "| TC-01 | verify_a"), (), None, 1, "编号补了零"),
    ("规程排的用例没有定义处：编号技能报悬空，names 派生失败报成规程文档错误",
     (PROC, "**有序执行测试用例**：1. TC-1", "**有序执行测试用例**：1. TC-9"),
     (), None, 1, ["引用了没有定义处的 TC-9", "查不到这条用例的定义"]),
]
```

7. `check_rules()` 改：
   - 删 `IMPL_DOC`、`PLACE_HEAD`、`IMPL_MAP_HEAD`、`IMPL_SCHEME_MARK`、`IMPL_BLOCKS` 的断言；`for w in list(check_docs.DOCS)` 只查六份，并断言 `"第七份" not in out` 与 `"Implementation Specification" not in out`。
   - 保留 `COVER_HEAD、BATCH_HEAD、USER_HEAD、MODEL_HEAD、PROC_ORDER_FIELD、NAME_COL、CASE_DIR_COL` 与 `"覆盖项"、"对应表"` 的断言。
   - 新增断言：`"编号技能" in out`、`"numbering.py check" in out`、`"numbering.py names" in out`、`"落地方式" in out`（通用规则那条）、`"numbering.json" in out`。
8. 在 `main()` 里照 `IMPL_CASES` 那一轮的形状加 `NUMBERING_CASES` 那一轮（打印「编号技能相关那组」，`make(root, tweak, drop, extra)` 后 `run_check`），并把原来打印 `IMPL_CASES` 那轮删掉。

- [ ] **Step 4: 跑测试看失败**

Run: `python -X utf8 C:/Study/shared-skills/tests/test-case-design/test_check_docs.py`
Expected: 有失败（缺 `numbering.json` 的用例拿不到退出码 2，重复定义的提示还是旧文字等），不是语法错误。

- [ ] **Step 5: 按 Spec A、B 改写 `plugin/skills/test-case-design/scripts/check_docs.py`**

1. 顶部与常量：`import json, subprocess`；删 `IMPL_DOC`、`PLACE_HEAD`、`PLACE_COLS`、`NOT_YET`、`IMPL_MAP_HEAD`、`IMPL_MAP_COLS`、`IMPL_SCHEME_MARK`、`IMPL_BLOCKS`、`IMPL_CLASSES`；`SCHEME_WORDS_MIN = len(ENV_WORDS)`；新增：
   ```python
   NUMBERING = (Path(__file__).resolve().parent.parent.parent
                / "numbering-manager" / "scripts" / "numbering.py")
   NUMBERING_OK = "编号技能检查通过：非空、重复、连号、悬空、形制"
   SKIP_NOTE = "六份不齐，编号检查与目录名比对跳过——把缺的补齐再跑"
   ```
   把模块 docstring 与注释里讲第七份、`issue_ids.py`、`check_landing.py` 的段落删掉或改成新边界。
2. 新增 `configs_for(root)` 与 `numbering_call(subcmd, root, configs, extra=())`（签名见 Interfaces）；`numbering_call` 用 `subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")`。
3. 新增 `json_or_none(text)`（`json.loads` 失败返回 None）。
4. 新增 `numbering_check(root, configs, rep) -> int | None`：按 Spec A 第 6 步处理 `check` 的三类退出码——0 打 `rep.ok(NUMBERING_OK)`（JSON 解析不了按 2）；1 解析 JSON 把 `errors` 每条 `rep.err(e.get("where") or "编号检查", e.get("message", ""))`；2 或其他把 JSON 的字符串 `errors` 逐行打印（或打印原文）并返回 2。JSON 不是 `{"errors": [...]}` 形状时打印原文返回 2，不抛异常。
5. 新增 `numbering_names(root, configs) -> (names_map | None, errors | None, fatal: bool)`：`names` 退 0 时解析 `procedures`，`procedure` 取末尾数字 `re.search(r"(\d+)$", label)` 转成 int 为键（解析不了打印说明、`fatal=True`）；退 2 时把 JSON 的字符串 `errors` 作为 `errors` 返回、`names_map=None`、`fatal=False`；其它退出码或 JSON 解析不了打印原文、`fatal=True`。
6. 契约检查函数按 Spec A 第 7 步改：
   - `check_model(text, rep)`：删 `duplicate_defs`、`check_numbered` 两块，其余不动；`tms` 非空时仍打 `模型共 %d 个，都有定义处：…`。
   - `check_case(text, rep, tms)`：删 `check_refs` 调用与 `datas/envs` 参数；删覆盖项与用例的 `duplicate_defs`/`check_numbered` 块（`tcovs`、`tcs` 非空时仍打原来的通过句）；其余对应表、留空、孤儿用例、覆盖率、判层检查不动。
   - `check_proc(text, rep, tcs, names_map, layers=None)`：删 `datas/envs` 参数与 `check_refs` 调用；删规程的 `duplicate_defs`/`check_numbered` 块（`tps` 非空仍打通过句）；删「规程里出现 TC- 编号没定义处」那段循环（归编号技能 `TC-` 悬空检查）；`if not tps: return` 保留，其余流程把 `check_batches(text, rep, set(tps), order, names)` 改成 `check_batches(text, rep, set(tps), names_map)`（不再算 `order` 给目录检查，但 `proc_cases(text)` 仍用于用例覆盖检查与 `layers` 对执行器那一栏）。
   - `check_batches(text, rep, tps, names_map)`：签名去掉 `order`/`names`，末尾调 `check_case_dirs(head, body, rep, names_map)`。
   - `check_case_dirs(head, body, rep, names_map)` 按 Spec A 第 8 步重写：`names_map is None` 直接 `return`；「执行器」栏缺、取值不在给定几个里这两条提示与「一条规程一行」「『用例目录名』栏是空的」两条错误保留原文；其余逐行比较：
     ```python
     want = names_map.get(n)
     if want is None:
         rep.warn(PROC_DOC, "编号技能没给出 TP-%d 的派生名字（这条规程没排用例？），"
                            "「%s」栏这一行没查" % (n, CASE_DIR_COL))
         continue
     tokens = [x.strip() for x in re.split(r"[、,，]", cell) if x.strip()]
     if tokens == want:
         rep.ok("TP-%d 的目录名清单 %d 条，与编号技能派生的名字逐项对得上"
                % (n, len(want)))
         continue
     problems = []
     dup = sorted({t for t in tokens if tokens.count(t) > 1})
     if dup:
         problems.append("目录名清单里重复了：%s" % "、".join(dup))
     missing = [x for x in want if x not in tokens]
     if missing:
         problems.append("目录名清单里少：%s" % "、".join(missing))
     extra = [x for x in tokens if x not in want]
     if extra:
         problems.append("目录名清单里多出：%s" % "、".join(extra))
     for pos, (got, exp) in enumerate(zip(tokens, want), 1):
         if got != exp:
             problems.append("第 %d 个对不上：写的是 %s，应为 %s" % (pos, got, exp))
     if not problems:
         problems.append("条数对不上：写了 %d 条，应为 %d 条" % (len(tokens), len(want)))
     rep.err(PROC_DOC, "TP-%d 的「%s」栏与编号技能派生的名字对不上——%s"
             % (n, CASE_DIR_COL, "；".join(problems)))
     ```
   - `check_flat`：删 `duplicate_defs`/`check_numbered`，`nums` 非空时仍打通过句。
   - `check_decision`：删 `duplicate_defs`/`check_contiguous` 与「编号连续」那句 `rep.ok`（以及 `check_contiguous` 不通过时的提前 `return`——编号断了归编号技能报），保留 `tables`/行数检查、两块（`check_decision_blocks`）、栏目与整行留空检查。
   - 删除函数：`check_refs`、`check_numbered`、`duplicate_defs`、`dup_brief`、`check_contiguous`、`impl_place_block`、`without_notes`、`check_place`、`impl_scheme_sections`、`impl_block_heads`、`check_impl`、`case_names`（改调 `names` 后没人用）。
   - `words_for` 逻辑不动（表里只剩三个环境词后自然只剩它们受 `Decision Basis.md` 豁免），改它的 docstring；`check_words` 通过句改成 `rep.ok("没有禁用词，也没带技能的节号与出处")`。
7. `main()` 顺序按 Spec A：
   - `--rules` → `print_rules()`；参数不对/目录不存在 → 2。
   - 解析 `banned`（下限 5）与 `scheme`（下限 `SCHEME_WORDS_MIN`），不够 → 2。
   - 检查 `root / "numbering.json"` 是普通文件；缺了打印「读不到编号配置：<path>——把本技能目录下的 numbering.json 原样复制进产出目录（项目另有编号惯例时另放 numbering.project.json）」并返回 2；`configs = configs_for(root)`。
   - `NUMBERING.is_file()` 不成立 → 打印「找不到编号技能脚本：<path>——同插件的 numbering-manager 没装全，重装后再跑」返回 2。
   - 读六份：读失败（`UnicodeDecodeError`/`OSError`）打印「读不了文档（不是 UTF-8 或读不到）：<文件名>」返回 2；缺的记 `rep.err(name, "缺这份文档")`；一份都没有打印旧提示返回 1；有缺的打印 `SKIP_NOTE` 一行，不跑编号与 `names`。
   - 六份齐全时：`fatal = numbering_check(root, configs, rep)`，非 None 就返回它；`names_map, names_errors, fatal = numbering_names(root, configs)`，`fatal` 就返回 2。
   - 契约检查各节照旧打印；`check_case` 传 `(text, rep, tms)`，`check_proc` 传 `(text, rep, set(tcs), names_map, tc_layers)`；在 `PROC_DOC` 那节末把 `names_errors` 逐条 `rep.err(PROC_DOC, e)`（`names_map is None` 时）。
   - main 里不再算 `datas`/`envs`（`check_case`/`check_proc` 不再收）与 `tc_names = case_names(...)`；`tcs`、`tcovs`、`tps`、`tc_layers`、`used_data`/`used_env` 的算法不动（`defined` 保留给契约的栏目、行数、覆盖率与孤儿检查用）。
   - 删 main 里第七份与 `impl_text`/`check_impl` 那段；结尾禁用词、汇总与 0/1 返回照旧。
8. `print_rules()` 按 Spec B 改：删第七份的全部行；新增一节：
   ```text
   【编号校验与目录名】
     编号校验（非空、重复、连号、悬空、形制）由编号技能按产出目录的 numbering.json
     （与可选的 numbering.project.json）做：numbering.py check
     用例目录名由编号技能按 derive 模板派生：numbering.py names
     测试规程规格说明「各批落到哪」表的「用例目录名」栏要与它逐项一致
   ```
   禁用词一节把「方案名、配置文件名」那档删掉，只留具体环境名那份与通用规则一条（六份通用稿不认任何落地方式——不写落地方式的名字、它自己的配置文件名、它给判据留的目录名；这条不是机械检查项），加 `LEAKED`；退出码一行补「（含缺编号配置、找不到编号技能脚本）」。

- [ ] **Step 6: 跑测试看通过**

Run: `python -X utf8 C:/Study/shared-skills/tests/test-case-design/test_check_docs.py`
Expected: 末行 `全部通过`。

- [ ] **Step 7: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/test-case-design/numbering.json plugin/skills/test-case-design/scripts/check_docs.py plugin/skills/test-case-design/SKILL.md tests/test-case-design/test_check_docs.py
git -C C:/Study/shared-skills commit -- plugin/skills/test-case-design/numbering.json plugin/skills/test-case-design/scripts/check_docs.py plugin/skills/test-case-design/SKILL.md tests/test-case-design/test_check_docs.py -m "feat(test-case-design): 编号校验与目录名派生改调编号技能"
```

说明：此时全套 `tests/test-case-design/` 要等 Task 5 才恢复绿色，属预期。

---

### Task 2: `skill-upper` 的编号配置、三个脚本、`compat.env` 与 `prepare-local.sh`

**Files:**
- Create: `C:\Study\skill-up\skills\skill-upper\numbering.json`
- Create: `C:\Study\skill-up\skills\skill-upper\scripts\check_landing.py`
- Create: `C:\Study\skill-up\skills\skill-upper\scripts\check_landing_spec.py`
- Create: `C:\Study\skill-up\skills\skill-upper\scripts\prepare-local.sh`
- Create: `C:\Study\skill-up\skills\skill-upper\compat.env`
- Create: `C:\Study\shared-skills\.tmp\stage4-verify\verify_skill_upper.py`（临时验证脚本，Task 6 删）

**Interfaces:**
- Consumes: `numbering.py reconcile <根目录> [成品路径 ...] [--landing-status landed|partial|not-yet] [--config <文件>]...` 的人读输出与退出码 0/1/2/3。
- Produces:
  - `check_landing.py <产出目录> [成品路径 ...] [--numbering <编号技能目录或 scripts/numbering.py 路径>]`，退出码透传编号技能，自身输入错误 2。
  - `check_landing_spec.py <产出目录>`，退出码 0/1/2。
  - `prepare-local.sh <eval.yaml> [<eval.yaml> ...]`，退出码 0/1/2 同原脚本。

- [ ] **Step 1: 写 `C:\Study\skill-up\skills\skill-upper\numbering.json`**

逐字照下面写：

```json
{
  "landing": {
    "forward_series": ["TM-", "TCOV-", "TC-", "TP-", "DATA-", "ENV-"],
    "backward_series": ["TM-", "TCOV-", "TC-", "TP-", "DATA-", "ENV-", "DEC-"],
    "infeasible": {
      "document": "Test Case Specification.md",
      "id_column": "覆盖项编号",
      "case_column": "覆盖它的用例编号",
      "series": "TCOV-",
      "case_series": "TC-",
      "marker": "不可行"
    },
    "anchors": {"document": "Implementation Specification.md"},
    "partial_marker": "还没落成"
  }
}
```

- [ ] **Step 2: 写 `compat.env`**

```text
# skill-upper 配套的 skill-up 版本声明：本技能的落成与跑测按这一版验证。
skill_up_cli=0.17.0
```

- [ ] **Step 3: 写 `scripts/prepare-local.sh`**

把 `C:\Study\shared-skills\plugin\skills\test-case-design\references\评测方案\skill-up\prepare-local.sh` 的全文写到 `C:\Study\skill-up\skills\skill-upper\scripts\prepare-local.sh`，只把 `usage()` 里那一行改成：

```bash
  echo "用法: bash scripts/prepare-local.sh <eval.yaml> [<eval.yaml> ...]" >&2
```

其余一字不改。

Run（验证）：`bash -n C:/Study/skill-up/skills/skill-upper/scripts/prepare-local.sh && bash C:/Study/skill-up/skills/skill-upper/scripts/prepare-local.sh`
Expected: 语法检查通过；退出码 2，stderr 有 `用法: bash scripts/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`。

- [ ] **Step 4: 写 `scripts/check_landing.py`**

不 import 任何 `test-case-design` 或其它技能脚本，全部自包含；文件头 docstring 写清用法、退出码（0 一致、1 不一致、2 输入错误、3 还没落成）与状态判定。实现要点：

- 常量：`SKILL_ROOT = Path(__file__).resolve().parent.parent`、`IMPL_DOC = "Implementation Specification.md"`、`SCHEME_MARK = "落地方式："`、`PLACE_HEAD = "成品落点"`、`PLACE_COLS = ["成品"]`、`NOT_YET = "还没落成"`。
- `prefer_utf8(stream)`（照 `check_docs.py` 的写法抄一份，管道上按 UTF-8 吐字节）。
- 自包含的 `split_row`、`tables`、`pick`（与旧脚本判法一致）、`sections(text)`（按 `^(##\s+[^\n]*)$` 切）、`scheme_sections(text)`（标题以 `##` 开头且含 `SCHEME_MARK` 的节）、`place_block(body)`（`^(#{3,})\s*[^\n]*成品落点[^\n]*$` 起，切到下一个井号数不超过它的标题，正则 `^#{1,%d}\s`）、`without_notes(text)`（去掉 `注：` 起头的行）。
- `place_info(text)`：逐 `scheme_sections` 找成品落点块；无节/无块/无表时 `paths=[]`、`not_yet=False`、`reason` 写清是哪种；块内先 `without_notes`；块里出现 `还没落成` 记 `not_yet`；表头含 `成品` 的表取「成品」栏、去掉包裹反引号与空白；那一格含 `还没落成` 时不加路径、只记 `not_yet`（继续看别的节）；返回 `(table_paths, not_yet, seen, reason)`。
- 找编号脚本 `resolve_numbering(given)`：给了 `--numbering` 时，路径是文件就用它；是目录就依次试 `<dir>/numbering.py`、`<dir>/scripts/numbering.py`；都没有报错（提示给编号技能目录或 `scripts/numbering.py`）。没给时试 `SKILL_ROOT.parent / "numbering-manager" / "scripts" / "numbering.py"`，没有就报错「找不到编号技能脚本（试的是 …）；用 --numbering 指定编号技能目录或它的 scripts/numbering.py」。两种情况都返回 2 并打印到标准输出。
- 参数：手工扫 `sys.argv[1:]`——`--numbering` 后跟一个路径（缺值报用法 2）；其它 `--` 开头报「不认识的选项」2；其它依次是产出目录与成品路径。缺产出目录或目录不存在 → 2。
- 配置：`<产出目录>/numbering.json` 必须是普通文件（缺了退 2，提示把 `test-case-design` 的 `numbering.json` 复制进产出目录）；`<产出目录>/numbering.project.json` 存在就加上；`SKILL_ROOT/numbering.json` 必须是普通文件（缺了退 2 提示安装不完整）。顺序：主配置、可选项目配置、技能目录配置。
- 读 `Implementation Specification.md`：不存在 → 直接跑 `reconcile <产出目录> --landing-status not-yet --config ...` 并透传；不是 UTF-8 → 打印「落地方案不是 UTF-8：<路径>——请转成 UTF-8」退 2。
- 状态：`paths = cli_paths or table_paths`；有路径时 `status = "partial" if (table_paths and not_yet) else "landed"`；无路径且 `not_yet` → `reconcile ... --landing-status not-yet`；无路径且没有 `not_yet` → 打印「没拿到成品路径：<reason>。把成品路径写在命令后面，或者在 Implementation Specification.md 的「成品落点」那一块里填上。」退 2。
- 调 `numbering.py`：`[sys.executable, str(numbering), "reconcile", str(root), *paths, "--landing-status", status, "--config", 每份配置...]`，`subprocess.run(..., capture_output=True, text=True, encoding="utf-8")`；`proc.stdout` 原样写 `sys.stdout`、`proc.stderr` 原样写 `sys.stderr`；退出码是 0/1/2/3 就原样返回，其它打印已透传并返回 2。
- `main()` 返回退出码，`if __name__ == "__main__": sys.exit(main())`。

- [ ] **Step 5: 写 `scripts/check_landing_spec.py`**

自包含；文件头 docstring 写用法、检查项、退出码。实现要点按 Spec D：

- 常量：`IMPL_DOC = "Implementation Specification.md"`、`SCHEME_MARK = "落地方式："`、`MAP_HEAD = "通用稿的编号落到哪"`、`MAP_COLS = ["通用稿的编号", "本方案里落在哪"]`、`PLACE_HEAD = "成品落点"`、`PLACE_COLS = ["成品"]`、`BLOCKS = ("编号落到哪", "说明", "成品落点")`、`NOT_YET = "还没落成"`、`LEAKED = ["references/", "GB/T", "TD1", "TD2", "TD3", "TD4"]`。
- `prefer_utf8`、`Report`（`err/warn/ok`，统计 `errors`/`warns`，输出格式 `  [错误] <where>：<msg>`）/`split_row`/`tables`/`pick`/`pick_all`/`sections`/`without_notes`/`place_block` 照 Task 1 的口径各写一份；`scheme_sections` 同上；`block_heads(body)`（去掉围栏块后取 `^#{3,6}\s+(.+)$`）。
- 参数：要一个产出目录，缺参数或目录不存在 → 打印用法退 2；读落地方案，文件不存在 → 打印「读不到落地方案：<路径>——先照 assets/implementation-spec-template.md 写好落地方案，再跑这个自检」退 2；不是 UTF-8 → 同样按输入错误退 2。
- 检查（消息里的 `where` 用 `IMPL_DOC`）：
  1. 导语：第一个 `##` 之前有非空且不以 `#` 开头的行，否则 `"开头没有导语——先说清这一份是干什么的、与六份测评方案冲突时以谁为准"`。
  2. 有至少一个标题含 `落地方式：` 的 `##` 节，否则 `"没有一个「落地方式：」节——落地方式按节分，将来别的落地方式在同一份里再起一节"`。
  3. 每节：三块名按 `block_heads` 第一次出现的位置算；缺的（`成品落点` 除外，它由第 5 条单报）报 `"%s 里缺这几块：%s"`；不缺且次序不对报 `"%s 里三块的次序不对——要照「编号落到哪」→「说明」→「成品落点」这个先后排（按每个词第一次出现的小标题算）：现在 …"`；三块都在且次序对打 ok `"%s 里三块都在，次序也对"`。
  4. 每节里 `pick_all(tables(body), MAP_COLS)` 为空报 `"%s 里没有「%s」那张表（表头要含「%s」）——对账表按落地方式各一张，放在节里"`，否则 ok `"%s 里的「%s」表在，%d 行"`。
  5. `check_place(body, rep, name)`：沿用旧 `check_place` 的判法与文案（`成品落点` 块缺失、表里一格写「还没落成」、没表且块里没写「还没落成」、空表且没写、有空栏、通过行数），把「方案」字样换「落地方式」、去掉对第七份的指路。
  6. `LEAKED` 六个词出现在全文 → `"出现不该出现的词：%s"`。
- 打印 `共 %d 处错误，%d 处提示。`，0 错返回 0，否则 1。

- [ ] **Step 6: 写并跑临时验证脚本 `.tmp/stage4-verify/verify_skill_upper.py`**

脚本用 `subprocess.run([sys.executable, str(script), ...], cwd=str(root), capture_output=True, text=True, encoding="utf-8")` 跑两个脚本、用 `tempfile.mkdtemp` 建夹具、结束删掉。夹具：六份最小合规文档（照 `tests/test-case-design/test_check_docs.py` 的 `BASE` 精简，含 `TCOV-1`、`TC-1`、`TP-1`、`DATA-1`、`ENV-1`、`TM-1`、`DEC-1`，其中用例表含 `唯一标识符 | 英文名 | 目标 | 风险等级 | 输入 | 预期结果`，覆盖项表含 `唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性`，规程含 `**有序执行测试用例**：1. TC-1`），复制 `C:/Study/shared-skills/plugin/skills/test-case-design/numbering.json` 为 `root/numbering.json`，成品文件 `impl.txt` 内容 `TM-1 TCOV-1 TC-1 TP-1 DATA-1 ENV-1`，落地方案 `Implementation Specification.md` 内容：

```markdown
# 落地方案

导语一句。

## 一、落地方式：skill-up

### 1.1 通用稿的编号落到哪

| 通用稿的编号 | 本方案里落在哪 |
|:---|:---|
| TM-1、TCOV-1、TC-1、TP-1、DATA-1、ENV-1 | `impl.txt` |

### 1.2 说明

说明。

### 1.3 成品落点

| 成品 |
|:---|
| `impl.txt` |
```

验证脚本必须覆盖下面全部用例（每条断言退出码与输出关键字）：

`check_landing.py`（无 `--numbering` 时 `C:\Study\skill-up\skills\skill-upper` 旁没有 `numbering-manager`，所以正常用例都传 `--numbering C:/Study/shared-skills/plugin/skills/numbering-manager`）：

| 用例 | 夹具变化 / 参数 | 期望退出码 | 输出应含 |
|:---|:---|:---:|:---|
| landed-ok | 基线，不给成品路径（路径从成品落点表取，cwd 在 root） | 0 | `编号在两边对得上`、`正向`、`通过` |
| forward-missing | `impl.txt` 去掉 `DATA-1` | 1 | `DATA-1` |
| not-yet-no-spec | 删 `Implementation Specification.md` | 3 | `还没落成` |
| not-yet-no-spec-bad-config | 删落地方案 + `root/numbering.json` 写 `{ not json` | 2 | `配置不是合法 JSON` |
| partial-table | 落点表下加一行 `还有 DATA-1 那处还没落成。`，不给路径 | 0 | `按部分落成查` |
| partial-cli | 同上，命令行给 `impl.txt` | 0 | `按部分落成查` |
| note-and-level4 | 成品落点块改成 `#### 1.3 成品落点`，块内加 `注：成品还没落成就写「还没落成」。`，表后接 `#### 1.4 收尾` 与一句 `这一批还没落成。` | 0 | `编号在两边对得上` 且不含 `按部分落成查` |
| no-path | 成品落点块只留表头与分隔行、不写「还没落成」 | 2 | `没拿到成品路径` |
| numbering-missing | 不传 `--numbering` | 2 | `--numbering` |
| numbering-dir | `--numbering C:/Study/shared-skills/plugin/skills/numbering-manager` 用目录形式 | 0 | `编号在两边对得上` |
| numbering-badpath | `--numbering C:/Study/没有这个目录` | 2 | `编号技能` |
| project-config-dup | `root/numbering.project.json` 写 `{"series":[{"prefix":"TC-"}]}` | 2 | `系列重复定义` |
| missing-config | 删 `root/numbering.json` | 2 | `numbering.json` |

`check_landing_spec.py`（基线落地方案同上）：

| 用例 | 夹具变化 / 参数 | 期望退出码 | 输出应含 |
|:---|:---|:---:|:---|
| valid | 基线 | 0 | `共 0 处错误` |
| no-lead | 删「导语一句。」 | 1 | `没有导语` |
| no-scheme | `## 一、落地方式：skill-up` 改成 `## 一、跑起来` | 1 | `落地方式：` |
| order | 成品落点块挪到说明前（`### 1.2 成品落点` 在前） | 1 | `次序不对` |
| no-map | 删对账表表头那行与分隔行 | 1 | `通用稿的编号落到哪` |
| no-place-block | `### 1.3 成品落点` 改 `### 1.3 收尾` | 1 | `成品落点` |
| cell-not-yet | 成品落点表格子写 `还没落成` | 1 | `不占表里的一格` |
| block-not-yet | 成品落点块只写 `还没落成。` | 0 | `还没落成` |
| empty-table | 成品落点块只有表头与分隔行 | 1 | `一行都没有` |
| leaked | 导语末尾加 `见 references/文档模板.md` | 1 | `不该出现的词` |
| missing-file | 删 `Implementation Specification.md` | 2 | `读不到落地方案` |
| no-args | 不传目录 | 2 | `用法` |

Run: `python -X utf8 C:/Study/shared-skills/.tmp/stage4-verify/verify_skill_upper.py`
Expected: 每个用例通过、末行 `全部通过`；不写入 `plugin/`。

- [ ] **Step 7: 记录改动（不提交 `C:\Study\skill-up`）**

`git -C C:/Study/skill-up status --short` 应只列出 `skills/skill-upper/` 下新增的 `numbering.json`、`compat.env`、`scripts/` 三个文件（后续任务还会加文件）。

---

### Task 3: `skill-upper` 的落地方案模板、示例与三份参考文件

**Files:**
- Create: `C:\Study\skill-up\skills\skill-upper\assets\implementation-spec-template.md`
- Create: `C:\Study\skill-up\skills\skill-upper\assets\implementation-spec-example.md`
- Create: `C:\Study\skill-up\skills\skill-upper\references\harness-claude-code.md`
- Create: `C:\Study\skill-up\skills\skill-upper\references\skill-up-design.md`
- Create: `C:\Study\skill-up\skills\skill-upper\references\landing-exceptions.md`

**Interfaces:**
- Consumes: 原 `plugin/skills/test-case-design/references/文档模板.md` 第十节、`references/文档示例.md` 第七节、`references/harness/claude-code/说明.md`、`references/评测方案/skill-up/方案说明.md`、`references/异常处理.md` 第 7–13 行；Task 2 的 `check_landing_spec.py`。
- Produces: `skill-upper` 的写作契约、示例与参考文档；`implementation-spec-example.md` 复制成 `Implementation Specification.md` 能被 `check_landing_spec.py` 判过。

- [ ] **Step 1: 写 `assets/implementation-spec-template.md`（中文）**

照原 `文档模板.md` 第十节迁写，保留它的契约与写法说明，按下面改：

1. 文件名与定位：`Implementation Specification.md`，放在产出目录（六份测评方案所在目录）里；本文件是落地方案的写作契约。导语固定写清：这一份把六份测评方案（六份通用设计文档）落到某个落地方式上；六份说「要什么」，落地方案说「用哪个、怎么摆」；两边冲突时以落地方案为准。开头点出本节的落地方式是 `skill-up`，并写「同目录那六份」而不是「上面六份」。
2. 节标题：`## 一、落地方式：skill-up`（标题含「落地方式：」，不用「方案：」）；每节三块按「通用稿的编号落到哪」→「说明」→「成品落点」先后排，带节内小节号 `### 1.1`、`### 1.2`、`### 1.3`；脚本按每个词第一次出现的小标题算次序。
3. 对账表契约：表头 `通用稿的编号 | 本方案里落在哪 | 说明`；六类编号（`TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`）都收，六份里定义过的每条都要出现；不写成范围；落法相同的并成一行；号照六份抄、不新发（发号归编号技能，见 `shared-skills:test-case-design` 的 `references/文档模板.md` 第二节）；编号在盘上怎么留痕改指 `references/landing.md` 的编号落盘写法（落成约定）；删掉所有 `scripts/issue_ids.py`、`check_landing.py` 与 `/skill-upper` 的指路，改成本技能内部文件（`references/skill-up-design.md`、`references/runtime-behavior.md`、`references/eval-yaml.md`、`references/case-yaml.md`、`references/run-discipline.md`、`references/landing.md`、`scripts/prepare-local.sh`）。
4. 「说明」块：保留原来的各项（几条命令、工作区、字段作用域、并发、调试跑与验收跑、判据层次与通过口径、不同测试方式、消息与上下文渲染、模型与凭据、跑不了原样），把引用改为本技能文件：不同测试方式与模型凭据引 `references/skill-up-design.md` 的「不同测试方式怎么选」「模型与凭据」两节；跑测纪律引 `references/run-discipline.md`；事实来源从 `references/skill-up-design.md` 的「事实与后果」总表取；准备脚本写 `scripts/prepare-local.sh`。
5. 新增「落成偏差」子节（写在「说明」块内，与「跑不了原样」并列）：一行一条，写清五项——哪条编号或哪个字段、设计的写法、落成的做法、为什么偏、代价是什么；没有偏差也写明「无」。它记的是设计成立、只是落成摆法做不到原样的偏离；「跑不了原样」那几条保留原样，不算偏差；设计缺陷回 `shared-skills:test-case-design` 改六份，不记在这里。示例见 `assets/implementation-spec-example.md`。
6. 成品落点块：沿用原第十节写法——表头一列 `成品`、一格只写路径、路径按跑检查时的当前目录算、说明文字挪表下、「还没落成」写成块里一句话不占格子、分批时两种写法并存、不许整块不写、别写住着跑测产物的那一层、评测材料根下把成品路径一条条点出来、验收命令改成 `python scripts/check_landing.py <产出目录> --numbering <编号技能目录>/scripts/numbering.py`。
7. 删旧第十节里关于 `references/实施方案规格说明.md`、第七份入口、「这一份不进 DOCS / `issue_ids.py` 发号」等讲 `test-case-design` 实现的段落；改成一句：落地方案不定义任何编号，只引用六份测评方案里的编号；结构、成品落点与出处词由 `scripts/check_landing_spec.py` 查，编号对账由 `scripts/check_landing.py` 调编号技能做。
8. 全文不出现对 `README` 的指路，不写本机绝对路径。

- [ ] **Step 2: 写 `assets/implementation-spec-example.md`（中文）**

照原 `文档示例.md` 第七节迁写成一个独立文件，能直接复制成 `Implementation Specification.md` 被 `check_landing_spec.py` 判过：

1. 第一行 `# 落地方案（填写示例）`，第二段起写导语（照原第七节导语，去掉对 `/skill-upper` 的指路，把「方案」改「落地方式」，写 skill-up 与「同目录那六份」）。
2. 节标题 `## 一、落地方式：skill-up`；三块 `### 1.1 通用稿的编号落到哪`（保留原表与示例说明文字，把 `scripts/issue_ids.py --case-dirs` 改「编号技能 `numbering_names` 派生 / 编号技能派生的目录名」，把「这一份不新发任何号」保留，删「见第二节」这类对旧模板的指路）→ `### 1.2 说明`（保留原 1–8 项，把 `/skill-upper` 指路改成「见本技能的跑测纪律」「见设计说明 `skill-up-design.md`」这类不带 `references/` 字样的写法；把「多轮」「模拟用户」里对方案说明的指路改成本技能 `skill-up-design.md` 的节名）→ `### 1.3 成品落点`（保留原表）。
3. 在「说明」末尾加第 9 项「落成偏差」示例，含五项：
   ```markdown
   **9. 落成偏差**

   - `ENV-3` 那份夹具：设计写「整批共用一份只读夹具」；落成把夹具铺进每条用例各自的临时工作区（`context.repo_fixture`）；框架只在每条用例的工作区里铺夹具，没有整批共用的一层；代价是每条用例多拷一份夹具。
   ```
   并在句末写明没有别的偏差时写「无」。
4. 删除原第七节里以 `注：` 起头、指向旧模板第十节或 `check_landing.py` 的说明；全文不出现 `references/`、`GB/T`、`TD1`～`TD4` 六个出处词（`check_landing_spec.py` 会查）。
5. 文件里不贴 yaml 围栏。

Run（验证示例）：
`mkdir -p C:/Study/shared-skills/.tmp/stage4-verify/example-check && cp C:/Study/skill-up/skills/skill-upper/assets/implementation-spec-example.md C:/Study/shared-skills/.tmp/stage4-verify/example-check/Implementation\ Specification.md && python -X utf8 C:/Study/skill-up/skills/skill-upper/scripts/check_landing_spec.py C:/Study/shared-skills/.tmp/stage4-verify/example-check`
Expected: 退出码 0，输出含 `共 0 处错误`。随后删掉 `example-check` 目录。

- [ ] **Step 3: 写 `references/harness-claude-code.md`（英文，交叉处括注中文）**

从原 `references/harness/claude-code/说明.md` 迁写，只留设计规则，机制事实指向 `runtime-behavior.md`：

- 适用范围：target Skill 是 Claude Code 技能且 frontmatter 带 `disable-model-invocation: true`。
- 第一轮输入以 `/技能名` 开头；多轮只在第一轮写 `/技能名`；不在 `scenario` 里写斜杠命令；这是写法规则，不写成机制事实。
- 环境项要写清被测技能怎么进被测会话：装在 `.claude/skills/<技能名>/`，调用名是裸名 `/技能名`（无插件前缀）；哪些是已确认的事实、哪些留到落成用探针核实（照原文的意思保留）。
- 机制事实（斜杠调用拦法、消息开头、会话记录里的标记）以 `references/runtime-behavior.md` 的 `## Skill installation` 与 `## User invocation` 两节为准，不复述。
- 写明用途：落成时写落地方案的「说明」块与配置按这份；这份文件只是设计规则，不重复机制。

- [ ] **Step 4: 写 `references/skill-up-design.md`（英文迁写原 `方案说明.md`）**

按原 `references/评测方案/skill-up/方案说明.md` 全文逐节英文改写，不增删事实与判断，按 Spec 改指向：

- 开头：this is design judgement written by this skill, not skill-up usage; tool facts in `references/runtime-behavior.md`; field details in `eval-yaml.md`, `case-yaml.md`, `judge-types.md`.
- 一、事实与后果总表：保留七行；「第七份」改称 the implementation specification（落地方案）；准备脚本路径改 `scripts/prepare-local.sh`、命令改在技能根执行 `bash scripts/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`；对 `/skill-upper` 的指路都改成本技能文件。
- 二、不同测试方式怎么选、三、用户的输入怎么摆、四、环境与路径、五、模型与凭据、六、判据与无关动作、七、跑不了原样怎么写、八、跑测各节全部保留；`references/harness/claude-code/说明.md` 改 `harness-claude-code.md`；`references/runtime-behavior.md` 的 `## User invocation` 与 `## Skill installation` 两节名保留；判断法那一行改成 `shared-skills:test-case-design` 的 `SKILL.md` 第 6 步自检与 `references/文档模板.md` 第四、六节；两处 `references/评测方案/<方案名>/方案说明.md` 改成本文件；`references/run-discipline.md` 保留文件名。
- 全文不出现旧路径 `references/评测方案/`。

- [ ] **Step 5: 写 `references/landing-exceptions.md`（英文）**

内容按 Spec F：

- External dependencies are not installed automatically：`/skill-upper`、Python 3、`skill-up` 这类先找现成的；写落地方案或落成缺 `skill-up` 是硬停——问用户要不要帮装，同意才装，默认全局（用户级）、不进项目目录（`/skill-upper` 装到 `~/.claude/skills/skill-upper/`），装好用 `skill-up --version` 确认后再继续；不装或装不上就终止落成。
- Missing reference file of this skill：可能安装不完整，报告缺哪份、哪个版本，请重装；不用别的文件兜底。
- Numbering reconcile exit 3 is not an error：这一批还没落成——产出目录里还没有落地方案，或成品落点表写着「还没落成」且没给成品路径；跳过。
- A non-UTF-8 file skipped is not an error：样本文件可能不是 UTF-8，编号技能在提示里列出文件名；如果那正是成品，告诉用户哪份文件、请转成 UTF-8。
- 末尾一句：`landing.md` 指向本文件；这不是每一步开头的预检清单。
- 交叉处括注中文叫法（落地方案、落成、成品落点、还没落成）。

- [ ] **Step 6: 验证**

Run: `grep -rnE "/skill-upper|references/评测方案|实施方案规格说明|第七份" C:/Study/skill-up/skills/skill-upper/assets C:/Study/skill-up/skills/skill-upper/references/harness-claude-code.md C:/Study/skill-up/skills/skill-upper/references/skill-up-design.md C:/Study/skill-up/skills/skill-upper/references/landing-exceptions.md`
Expected: 无输出。

Run: `python -X utf8 C:/Study/skill-up/skills/skill-upper/scripts/check_landing_spec.py C:/Study/shared-skills/.tmp/stage4-verify/example-check`（按 Step 2 先把示例复制成 `Implementation Specification.md`）
Expected: 退出码 0，`共 0 处错误`。验完删 `example-check` 目录。

Run: `git -C C:/Study/skill-up status --short`
Expected: 只列出 `skills/skill-upper/` 下的新增与修改，不提交。

---

### Task 4: `skill-upper` 的 `SKILL.md`、`landing.md`、`run-discipline.md` 与两份 README

**Files:**
- Modify: `C:\Study\skill-up\skills\skill-upper\SKILL.md`
- Modify: `C:\Study\skill-up\skills\skill-upper\references\landing.md`
- Modify: `C:\Study\skill-up\skills\skill-upper\references\run-discipline.md`
- Modify: `C:\Study\skill-up\skills\skill-upper\README.md`
- Modify: `C:\Study\skill-up\skills\skill-upper\README.zh.md`

**Interfaces:**
- Consumes: Task 2 的脚本与配置、Task 3 的模板/示例/三份参考文件；六个固定文件名（`Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Decision Basis.md`）。
- Produces: 改写后的技能正文与两份 README；`skill-up validate --skill` 与 `check_links.py` 通过。

- [ ] **Step 1: 重写 `references/landing.md`（英文，交叉处括注中文叫法）**

按 Spec F 的顺序与要求重写，节与要点：

1. 开头：turning an implementation specification（落地方案）alongside the six general documents（测评方案，produced by `shared-skills:test-case-design`）into runnable configuration on disk — landing（落成）writes files, it does not change the design.
2. 前置：名称 six general documents；产出目录由用户给或调用时指定，不猜默认路径；按六个固定文件名读（逐个列出六个文件名）；缺任何一份停下，指出缺哪份并提示先走 `shared-skills:test-case-design`；不直接建用例；不重跑 `check_docs`（六份契约检查是 `test-case-design` 第 7 步的事，这里只确认六份在、读得到）；没有 `Implementation Specification.md` 时先写它；编号对账退 3 不是错（没有落地方案，或成品落点表写着「还没落成」且没给路径）。
3. 写落地方案（Write the implementation specification）：读六份后、写配置前，照 `assets/implementation-spec-template.md` 与 `assets/implementation-spec-example.md` 写 `<output-dir>/Implementation Specification.md`；六类编号与落点、说明块、成品落点块、落成偏差（定义与写法照模板）；配置原文不抄进去。
4. 写配置（Write the configuration）：保留原要点（路径照对账表、编号照抄连字符换下划线不补零、值来自说明块、不贴配置、相对路径按 eval root）；加：被测是 Claude Code 技能且只允许用户调用时按 `references/harness-claude-code.md` 写说明块与配置；设计判断参照 `references/skill-up-design.md`；`assets/eval.yaml.tmpl` 与 `case.yaml.tmpl` 仍给落成时用。
5. 编号落盘写法（How identifiers are recorded on disk，即原「落成约定」）：把原 `文档模板.md` 第二节「落成约定」整节迁成英文——七类编号各写在成品里什么位置（`TM-` 分组说明；`TCOV-` 覆盖它的那条用例处；`TC-` 用例名字里、评测用例写进 `prompt.md` 正文；`TP-` 分组说明或执行顺序说明；`DATA-` 取它的那处常量名/字典键或「按 DATA-9 的字节造」；`ENV-` 用到它的环境说明处；`DEC-` 只在成品与产出有出入时写）；写法（连字符换下划线、数字不补零、不写范围，只认这两种）；六类都要出现；一条覆盖项一个号；成品里不重编；名字照英文名取；成品写出后回填成品落点表并跑编号对账。「这一节里的号都是举例」那句改写为不依赖第七份的表述。
6. 校验、自检、对账与回填（Validate, self-check, reconcile, and fill the landing table）：顺序固定——① `skill-up validate` 每份 `eval.yaml`；② `python scripts/check_landing_spec.py <output-dir>`（修到通过；此时成品落点块可以还写着「还没落成」）；③ `python scripts/check_landing.py <output-dir> [finished paths ...] --numbering <numbering-skill-dir>/scripts/numbering.py`（首次对账把成品路径一条条点在命令行上；`check_landing.py` 读成品落点表判是否部分落成，传产出目录 `numbering.json`、可选 `numbering.project.json` 与技能根 `numbering.json` 两份业务配置，结果写进落成结果；退出码 3 不是错，见 `references/landing-exceptions.md`）；④ 对账通过后回填成品落点表（一格只写路径；还没落的那几处写「还没落成」；回填后再跑一遍自检确认表合形制）。分批落成：每落完一批回填这一批、留着「还没落成」，对账按 partial 查；全部落完时把表填全并去掉那句话，再跑一遍编号对账（这时按 landed 严格查，正向缺失算错误）并跑一遍自检。全程不重跑 `check_docs`。最后一句写明顺序：validate → spec self-check → numbering reconcile → fill the landing table。
7. Record deviations：指向落地方案的「落成偏差」一节；一项一行五项；「跑不了原样」不算偏差；设计缺陷回 `shared-skills:test-case-design` 改六份、不记作偏差；落地方案跟着更新受影响条目。
8. Who lands（独立子代理）：落成整段（读六份、写落地方案、写配置、`skill-up validate`、落地方案自检、编号对账、回填成品落点表、记落成偏差）由主会话派独立子代理做（新上下文、不继承主会话上下文、不用 fork）；主会话只给文件路径与约束（产出目录、评测材料根、成品路径）并收回落成结果与待问问题（缺值、缺凭据等）；子代理在自己的流程里直接跑 `skill-up validate`、落地方案自检、编号对账这些命令，不再为每条命令另派子代理，主会话也不重跑；列出不走独立子代理的：发号（`test-case-design` 一侧的命令）、编号对账命令、`check_docs`（不调用）、`skill-up validate`、跑测命令、三遍验收跑、凭据检查（只看非空）、落成缺陷时改配置。
9. Check the landing 措辞改为 validate、落地方案自检、编号对账三样（三样都本地：`skill-up validate`、`scripts/check_landing_spec.py`、`scripts/check_landing.py`）；Credentials 一节保留原内容。

- [ ] **Step 2: 在 `references/run-discipline.md` 末尾加一节**

在 `## Reading results and handling them` 后加：

```markdown
## Failure classification and destinations

Classify every failure into one of five classes before deciding what to change:

| Class | Destination |
|:---|:---|
| Skill under test defect | Step 8 changes the skill under test — only when the user asks for it. |
| Evaluation design defect (the six general documents, 测评方案) | Go back to `shared-skills:test-case-design` to revise the six documents, then land again. |
| Implementation specification or landing defect | This skill fixes the implementation specification and configuration, then revalidates and relands. |
| Execution or environment error | Follow the ERROR ownership rules in this file. |
| Unstable or flaky outcome | Most likely a criterion problem; treat it as an evaluation design defect and go back to `shared-skills:test-case-design`. |

- Failure analysis is done by a fresh-context subagent (new context, does not inherit the main session, not a fork). Give it `result.json`, `grading.json`, transcripts, and artifact paths; it classifies each failure into the five classes with evidence and writes the result into the diagnosis report, not into the six general documents. Whether to change a criterion or the skill under test is the user's decision; this skill never edits the skill under test on its own.
- When the classification is an evaluation design defect, this skill does not edit the six documents directly. Dispatch a fresh-context subagent carrying the evidence and the affected items (identifiers and failure behavior) to invoke `/shared-skills:test-case-design` through its "already have a set of cases" entry. After the revision, land again and rerun the three acceptance passes from the start.
- Changing the skill under test (Step 8) is done by a separate fresh-context subagent; its inputs and boundaries are in `SKILL.md` Step 8. It does not touch the evaluation documents or the configuration.
- Do not write these five classes into `test-case-design`'s return rules.
```

- [ ] **Step 3: 改 `SKILL.md`（英文）**

1. frontmatter `description`：写明边界——formal test design（the six general documents / 测评方案）belongs to `shared-skills:test-case-design`；本技能读六份测评方案与落地方案（implementation specification），落成、跑测、按结果改被测技能；观察捕获/审查保留，观察转回归经 `shared-skills:test-case-design` 补进测评方案；删去「add or strengthen eval cases」「turn an approved observation into a regression case」这类直接建改用例的承诺；保留 `skill-up` CLI 子命令触发词与多引擎、plugin 说明。
2. `## When to trigger`：删「add evals, test cases, or regression cases to a skill」；加「land a test design (the six general documents) and its implementation specification into runnable configuration; run or improve a skill's evaluations」；观察转回归一条改为经 `shared-skills:test-case-design`；「edit `eval.yaml`/`case.yaml`」改为已有评测配置的修改（改测评方案六份要回 `test-case-design`）。
3. `## Choose the requested workflow`：
   - 删 `Create or edit cases` 这条直达入口，改成 `Create or edit evaluation configuration`: first confirm the output directory has the six general documents from `shared-skills:test-case-design` by the six fixed filenames; if any is missing, stop, name it, and point to `shared-skills:test-case-design` — do not create or edit them here; then follow Steps 1–4 / `references/landing.md` to write the implementation specification if absent, write the configuration, and validate.
   - `Land a design`：说明读六份测评方案后由本技能照 `assets/implementation-spec-template.md` 自己写落地方案（implementation specification），走 `references/landing.md`。
   - `Evaluate`／`Improve`：保留；补一句：any addition or change to the six general documents（models, coverage items, cases, procedures, data, environment, decisions）goes back to `shared-skills:test-case-design`。
4. Steps 1–3（`### Step 1`、`### Step 2`、`### Step 3`）：
   - Step 1 保留「Locate the target Skill」三条，检查 `evals/` 那条保留为已有评测配置的入口（`eval.yaml` exists → Step 4）。
   - Step 2 标题与正文改成：check the output directory has the six general documents（逐个列出六个文件名）；缺任何一份停下、点名、提示先走 `shared-skills:test-case-design`；六份齐全但没有 `Implementation Specification.md` 时走 `references/landing.md` 写落地方案与配置；不再直接建 `eval.yaml`/`case.yaml`（`assets/eval.yaml.tmpl`、`assets/case.yaml.tmpl` 仍给落成时用，写在 `landing.md` 的 Write the configuration 一步）。
   - Step 3 标题与正文改成：revise the implementation specification and configuration（改已有评测配置时）；任何对六份测评方案的改动停下回 `shared-skills:test-case-design`；按 `references/landing.md` 改落地方案与配置后跑校验。
   - Step 4–6 保留（validate、credentials、run）。
5. Step 7：补一句失败出现时先照 `references/run-discipline.md` 的 `Failure classification and destinations` 分类再决定改什么；失败分析派独立子代理（见该文件）。
6. Step 8：标题与正文改写——Only when the user asks；诊断/失败分析的独立子代理与输入照 `references/run-discipline.md`；改被测技能另派独立子代理（只给被测技能路径、诊断证据、允许改动的范围；保留原技能与跑测产物；不碰六份测评方案与配置；改完回主流程按跑测纪律重跑）；写明本技能不直接改六份测评方案。
7. `## References` 列表补齐（新文件都要列到，路径相对技能根）：
   ```markdown
   - `references/harness-claude-code.md`
   - `references/skill-up-design.md`
   - `references/landing-exceptions.md`
   - `scripts/check_landing.py`
   - `scripts/check_landing_spec.py`
   - `scripts/prepare-local.sh`
   - `numbering.json`
   - `compat.env`
   - `assets/implementation-spec-template.md`
   - `assets/implementation-spec-example.md`
   ```

- [ ] **Step 4: 改两份 README（`README.md` 英文、`README.zh.md` 中文，内容对齐）**

1. 开头介绍段后各加一小段三句分工（不写流程步骤与规则，写一句操作细节见 `SKILL.md`）：
   - 英文：`Three sentences on the split: this skill lands a test design and runs the evaluation — it reads the six general documents (测评方案) and the implementation specification (落地方案), writes runnable configuration, runs evaluations, and changes the skill under test from the results. Creating or revising the six general documents is the job of shared-skills:test-case-design. The handoff is the six general documents, read by their six fixed filenames. Operation details are in SKILL.md.`
   - 中文三句对应：本技能负责落成与跑测（读六份测评方案与落地方案、写盘上配置、跑测、按结果改被测技能）；`shared-skills:test-case-design` 负责产出与修改六份测评方案；两边交接的是六份测评方案（按六个固定文件名读）。操作细节见 `SKILL.md`。
2. `What it does`／`功能概述`：删 `Scaffold evals/eval.yaml ...`、`add or strengthen eval coverage` 这类直接建改用例的表述，改成：读六份测评方案写落地方案（implementation specification）；落成（land）成 `eval.yaml`/`cases/*.yaml`；跑测、诊断、按结果改被测技能（改六份测评方案回 `test-case-design`）；观察捕获与审查保留；把批准的观察转回归用例改成经 `shared-skills:test-case-design` 补进测评方案后再回来落成。
3. `When to use`／`使用场景`：删「You want to fix...」保留；删「add/strengthen eval cases」「write eval.yaml / case.yaml」独立承诺，改成：把六份测评方案与落地方案落成可跑配置；对已有评测配置跑测、诊断、按结果改被测技能；要正式测试设计（六份测评方案）用 `shared-skills:test-case-design`；观察转回归经 `test-case-design`；保留观察捕获/审查、CLI 子命令、迁移三条。
4. 两份语言版本同步；不写 `SKILL.md`、`references/` 指向 `README` 的反向内容（README 可以点名 `SKILL.md`）。

- [ ] **Step 5: 验证**

Run: `grep -rn "README" C:/Study/skill-up/skills/skill-upper/SKILL.md C:/Study/skill-up/skills/skill-upper/references C:/Study/skill-up/skills/skill-upper/scripts C:/Study/skill-up/skills/skill-upper/assets`
Expected: 无输出。

Run: `grep -rnE "C:\\\\Study|C:/Study|Scaffold|Create or edit cases|add or strengthen eval cases" C:/Study/skill-up/skills/skill-upper/SKILL.md C:/Study/skill-up/skills/skill-upper/references C:/Study/skill-up/skills/skill-upper/README.md C:/Study/skill-up/skills/skill-upper/README.zh.md`
Expected: 无输出。

Run: `python -X utf8 C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/skill-up/skills/skill-upper`
Expected: 退出码 0，无坏链。

Run: `skill-up validate --skill C:/Study/skill-up/skills/skill-upper`
Expected: 退出码 0；没有缺路径或 frontmatter 报错（有提示照实看，别跳过）。

---

### Task 5: `test-case-design` 的文档收缩、资产删除与测试收尾

**Files:**
- Modify: `plugin/skills/test-case-design/SKILL.md`（除词表外的各节）
- Modify: `plugin/skills/test-case-design/references/流程.md`
- Modify: `plugin/skills/test-case-design/references/文档模板.md`
- Modify: `plugin/skills/test-case-design/references/文档示例.md`
- Modify: `plugin/skills/test-case-design/references/异常处理.md`
- Modify: `plugin/skills/test-case-design/README.md`
- Modify: `tests/test-case-design/test_example.py`
- Modify（如有缺口）: `tests/numbering-manager/test_numbering.py`
- Delete: `plugin/skills/test-case-design/references/实施方案规格说明.md`
- Delete: `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`
- Delete: `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`
- Delete: `plugin/skills/test-case-design/references/harness/claude-code/说明.md`
- Delete: `plugin/skills/test-case-design/scripts/issue_ids.py`
- Delete: `plugin/skills/test-case-design/scripts/check_landing.py`
- Delete: `plugin/skills/test-case-design/compat.env`
- Delete: `tests/test-case-design/test_issue_ids.py`
- Delete: `tests/test-case-design/test_check_landing.py`

**Interfaces:**
- Consumes: Task 1 的 `check_docs.py` 与 `numbering.json`；Task 2–4 已迁走的内容（删前检查 skill-upper 侧文件已在）。
- Produces: 只含六份测评方案的 `test-case-design`；`bash tests/run.sh test-case-design` 与 `bash tests/run.sh numbering-manager` 全绿。

- [ ] **Step 1: 删旧测试前核对编号能力覆盖**

逐项对 `tests/numbering-manager/test_numbering.py`，确认下面每条都有对应用例（有缺口就补进 `test_numbering.py`，否则不动它）：

- `test_issue_ids.py`：总览与发号 → `test_issue_next_and_count`、`test_issue_unknown_prefix_default_define`、`test_issue_stray_hint`、`test_overview_merges_two_configs`、`test_issue_regex_metachar_prefix`、`test_issue_plus_prefix`；前缀漏横 → `test_issue_missing_dash_exits_2`；目录名派生 → `test_order_by_order_field_not_id`、`test_single_procedure`、`test_names_json`、`test_bad_heading_exits_2`、`test_missing_case_and_name_exits_2_whole_batch`、`test_over_width_exits_2`、`test_bad_procedure_arg_exits_2`、`test_procedure_not_found_exits_2`、`test_empty_order_field_exits_2`、`test_no_procedures_exits_2`。
- `test_check_landing.py`：正反向、不可行、部分落成、not-yet、锚点、跳过二进制与超大、产出文档排除、`.` 目录跳过、一行写多份、四级标题 → `test_ok`、`test_forward_missing`、`test_backward_dangling`、`test_infeasible_excluded`、`test_partial_downgrades_forward`、`test_not_yet_exits_3_without_reading_docs`、`test_anchor_refs`、`test_excludes_docs_and_dot_dirs`、`test_skipped_binary_and_large_reported`、`test_reconcile_no_path_exits_2`、`test_missing_anchor_doc_exits_2`、`test_missing_finished_path_exits_2`、`test_reconcile_json_shape`。

- [ ] **Step 2: 改 `SKILL.md`（Task 1 已改词表节，其余按此改）**

1. frontmatter `description` 换成：保留设计侧触发语（给这个功能／这段代码／这个技能写测试用例、这组用例覆盖够吗、帮我改改这组用例），写明产出是六份测评方案（六份通用测试设计文档：模型、用例、规程、数据、环境、决策依据），保留「照设计稿落成评测配置、跑测、按跑测结果改被测技能，都用 `/skill-upper`」；删「实施方案规格说明」与「给我出实施方案规格说明」「只差一份实施方案」的说法。
2. 「这门技能做什么」：文件表删第七份那一行；删表后讲「第七份按需产出」与「成品落点」的句子。
3. 「管到哪为止」：删「**第七份也在这门技能范围内**：照样只有文档。」；删「用户另外点名要实施方案规格说明的才加第七份，见 `references/实施方案规格说明.md` 第一节。」；「出完告诉他下一步用 `/skill-upper`」前的「（点名要第七份的也一并出）」删掉。
4. 「撞见问题怎么办」：删「**交出去跑测之前，评审留下的 Minor 全部修掉**…」整段；「外部依赖不自动安装」那句删去 `/skill-upper`、`skill-up` 两个点名，只留 Python 3 这类通用说法。
5. 主流程表：第 0 步「做什么」删「用户另外点名要实施方案规格说明的才加第七份」；第 6 步「做什么」补「三类复查派独立子代理做（见下）」；第 7 步「做什么」删「（用户点名出实施方案的，那份也在）」；删表后单独一行「**用户点名要第七份时，读 `references/实施方案规格说明.md`。**」；进度清单一段「**另外两条入口不套这八步**——手上已经有一组用例的，照下面…那一节的步骤；只出实施方案那一份的，照 `references/实施方案规格说明.md` 第一节的步骤。」改成「**另一条入口不套这八步**——手上已经有一组用例的，照下面「手上已经有一组用例、不是从零设计时」那一节的步骤。」。
6. 「第 0 步」：删「**产出形式不问**」句尾「，用户另外点名要实施方案规格说明的才加第七份（走法见 `references/实施方案规格说明.md` 第一节）」；删「**测评方案的事一个字都不问**：…没有第七份时，它哪儿都不落。」整句（同段其余的「只问缺的开工输入」「产出形式不问」「技能自己那几条入口」保留，并把「技能自己那几条入口（从零设计、手上已有一组用例、只出实施方案）」改成「（从零设计、手上已有一组用例）」）；在「## 第 0 步：定开工输入」标题后的第一段前加一段：**产出目录里要带一份编号配置。** 建好产出目录后，把本技能目录下的 `numbering.json` 原样复制进产出目录；项目另有编号惯例时，在产出目录另放一份 `numbering.project.json`（与 `numbering.json` 同一 schema，只能新增系列，写法见 `references/文档模板.md` 第二节）。
7. 「第 6 步」：在三类复查段前加一段：**判据逐条、输入指代、无关动作这三类复查交给独立子代理做**——新上下文、不继承主会话上下文、不用 fork；把六份测评方案的路径与下面三段要查的问题交给它，它返回问题清单（哪份文档、哪一条、为什么）；覆盖率计算留在主流程自己做；拿到清单回第 4 步或第 5 步改，改完把盘上那份一并更新。三段复查正文保留。
8. 「写产出时的通用规矩」：
   - 取号两条命令改成 `python ../numbering-manager/scripts/numbering.py overview <产出目录> --config <产出目录>/numbering.json` 与 `python ../numbering-manager/scripts/numbering.py issue <产出目录> TC- --count 8 --config <产出目录>/numbering.json`；写明产出目录有 `numbering.project.json` 时两条命令都再加 `--config <产出目录>/numbering.project.json`；把「脚本只读不写…」改成「编号技能只读不写，基准就是产出目录里那六份文档…」。
   - 目录名命令改成 `python ../numbering-manager/scripts/numbering.py names <产出目录> --config <产出目录>/numbering.json`（有项目配置一并传），写明它照「有序执行测试用例」栏数位次、一条规程一行打出 `TP-1：tp01-01-TC-1-fix_only_what_should_change` 这样的目录名清单，照抄进「用例目录名」栏；删 `issue_ids.py --case-dirs` 字样。
9. 「手上已经有一组用例、不是从零设计时」：补一句承接带证据的修改（跑测失败证据、用户给的修改要求）：改对应条目、缺的覆盖项按第 4 步补、决策依据只往后加、不重出六份。
10. 删「## 第七份」整节（含开头说明与 `references/实施方案规格说明.md` 那两段）。
11. 参考文件怎么读：`scripts/` 下只剩 `check_docs.py`，改掉「三个脚本」那句，写明编号技能命令行是 `../numbering-manager/scripts/numbering.py`，命令里的 `python` 说明保留。

- [ ] **Step 3: 改 `references/流程.md`**

第 5 行 `一律由 scripts/issue_ids.py 发` 改成 `一律由编号技能（../numbering-manager/scripts/numbering.py 的 issue 子命令，按产出目录的 numbering.json）发`；其余不动。

- [ ] **Step 4: 改 `references/文档模板.md`**

1. 第二节第 58 行号由 `scripts/issue_ids.py` 发改成编号技能 `issue` 发（命令带 `--config <产出目录>/numbering.json`，有项目配置一并传）；第 60 行项目惯例句改成写进 `numbering.project.json`（同一 schema、只能新增系列），照传给编号技能。
2. 删第二节下的 `### 落成约定` 整个子节（到 `## 三、` 之前）。
3. 第四节「输入」栏（第 137 行）与第七节「测试环境需求」（第 222 行）删掉两句以「**测试项是某个运行平台（harness）里的技能时，先读…**」开头的 harness 指引。
4. 第 138 行「那个测评方案自己的约定」改「那个落地方式自己的约定」。
5. 第五节：第 185 行 `照第二节的「落成约定」写：TC-42，大写、不补零` 改成「用例编号照第二节给，大写、不补零：`TC-42`」；第 190 行命令改 `python ../numbering-manager/scripts/numbering.py names <产出目录> --config <产出目录>/numbering.json`（有项目配置一并传）；第 191 行里「照第二节「落成约定」在成品里原样出现一次，[落成对照脚本](../scripts/check_landing.py)认的只有那一种写法」改成「照第二节的编号原样出现一次（连字符写不成换下划线、不补零、不写范围）；成品里的编号怎么留痕归 `skill-upper` 的落成约定管」。
6. 第九节第 307 行取号命令改成 `python ../numbering-manager/scripts/numbering.py issue <产出目录> DEC- --count <这批要几条> --config <产出目录>/numbering.json`（有项目配置一并传）。
7. 删第十节整节（`## 十、实施方案规格说明（第七份，按需产出）` 到文件末尾）。
8. 全文再查一遍 `issue_ids`、`check_landing`、`第七份`、`第十节`、`落成约定`、`harness`、`测评方案`（指具体方案的旧用法），删掉或改写成新口径。

- [ ] **Step 5: 改 `references/文档示例.md`**

1. 删第七节整节（`## 七、实施方案规格说明` 及之后，含末尾两条注）。
2. 第 196 行的注删去「TP-1 不在评测批里，所以本范本只有 TP-2 那份」半句，其余保留。
3. 其余注里指向 skill-up、落地方案、第七份的字样删掉或改成不指向工具的说法（DEC 行等六份设计本身的内容保留）。

- [ ] **Step 6: 改 `references/异常处理.md`**

按 Spec E 重写为通用异常：保留「出错先判归谁」「只在出错时走」「缺输入正常」「不删用户文件」四条；「外部依赖不自动安装」删去 `/skill-upper`、`skill-up`，只留 Python 3 这类通用说法；「技能或 `/skill-upper` 的参考文件缺失」改「本技能的参考文件缺失：可能安装不完整，报告缺哪份文件、哪个版本的技能，请重装；不用别的文件或别的章节兜底」；删「## 脚本的两条不算错的情形」整节；新增一条「**改测评方案只在这边做**：拿到修改要求（用户给的修改，或 `skill-upper` 传来的跑测失败证据与受影响条目）照 `SKILL.md` 的「手上已经有一组用例、不是从零设计时」入口走——改对应条目、缺的覆盖项按第 4 步补、决策依据只往后加、不重出六份。」；末尾「这一节不是新的流程步骤」那句保留。

- [ ] **Step 7: 改 `README.md`**

1. 「调用时要给什么」第 30 行：删第七份那句，留「开工只问缺的几样…产出就是那六份」。
2. 「产出什么」：删「你点名要实施方案规格说明时，另出一份（见下面…）」；文件表删 `Implementation Specification.md` 那行；表后加一段说明产出目录里的 `numbering.json`（开工建好目录后从技能目录复制进去，编号校验与目录名派生按它做）与可选的 `numbering.project.json`（同一 schema、只能新增系列、自动追加）。
3. 删第 50 行「第七份什么时候产」整段与第 63 行「第七份的方案节末尾还留着一块成品落点…」整段。
4. 「管到哪为止」：删第七份相关句子；保留「六份」与 `/skill-upper` 分工的表述；在「什么时候会触发」或开头处加三句分工段（本技能只设计六份测评方案；`/skill-upper` 负责落成、跑测、按结果改被测技能；交接是六份测评方案，操作细节见 `SKILL.md`）。
5. 文件结构树只列留下的文件：`SKILL.md`、`references/` 下 `流程.md`、`异常处理.md`、`文档模板.md`、`文档示例.md`、`覆盖率与完成准则.md`、`技术选型与组合.md`、`技术/` 七份、`scripts/check_docs.py`、`numbering.json`、`README.md`；描述更新（模板删第十节、示例删第七份、`check_docs.py` 写「六份测评方案的契约检查，编号部分调编号技能」）。
6. 「三个脚本的脾气」改成「`check_docs.py` 与它调用的编号技能」：`--rules` 列表删第七份对账表一项；删 `issue_ids.py`、`check_landing.py` 两段；加 `numbering.json` / `numbering.project.json` 怎么用与 `check_docs.py` 缺配置、找不到编号技能报退出码 2；「三个脚本要 Python 3」改「两个脚本（`check_docs.py` 与它调用的编号技能）要 Python 3」。

- [ ] **Step 8: 删迁走的文件与两份旧测试**

```bash
rm -f "C:/Study/shared-skills/plugin/skills/test-case-design/references/实施方案规格说明.md" \
      "C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md" \
      "C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh" \
      "C:/Study/shared-skills/plugin/skills/test-case-design/references/harness/claude-code/说明.md" \
      "C:/Study/shared-skills/plugin/skills/test-case-design/scripts/issue_ids.py" \
      "C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_landing.py" \
      "C:/Study/shared-skills/plugin/skills/test-case-design/compat.env" \
      "C:/Study/shared-skills/tests/test-case-design/test_issue_ids.py" \
      "C:/Study/shared-skills/tests/test-case-design/test_check_landing.py"
rmdir "C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up" \
      "C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案" \
      "C:/Study/shared-skills/plugin/skills/test-case-design/references/harness/claude-code" \
      "C:/Study/shared-skills/plugin/skills/test-case-design/references/harness" 2>/dev/null || true
```

- [ ] **Step 9: 重写 `tests/test-case-design/test_example.py`**

保留四项检查，删掉其余函数与常量：

1. `SECTIONS` 只留六份示例映射（决策依据 → 环境需求），`split_example` 不变（`注：` 行仍去掉、标题降一级还原）。
2. `check_example()`：写六份文档进临时目录，同时把 `SKILL_DIR / "numbering.json"` 复制成临时目录的 `numbering.json`；跑 `check_docs.main()`，期望退出码 0、输出含 `0 处错误` 与 `0 处提示`。
3. `check_banned_words()` 与 `check_no_env_names()`：保留，删掉 `VENDORED` 跳过逻辑（目录已不存在）。
4. 新增 `check_numbering_config()`：读 `plugin/skills/test-case-design/numbering.json`，断言 `documents` 与 `check_docs.DOCS` 相同、`series` 的 `prefix` 依次是 `["TM-", "TCOV-", "TC-", "TP-", "DATA-", "ENV-", "DEC-"]`。
5. 删 `check_id_example`、`check_impl_contract`、`check_scheme_not_in_six`、`check_impl_gap_section`、`check_vendored`、`check_runs_dir_ignored`、`check_no_config_pasted` 与它们用的常量（`VENDOR_*`、`DEP_MARK`、`FACTS_MARK`、`ID_RULE`、`RUNS_*`、`IMPL_*`、`SCHEME_*`、`YAML_FENCE`、`SEVENTH_HEAD` 等）以及 `import check_landing`；docstring 改成四项检查的说明。

- [ ] **Step 10: 跑测试与清扫**

Run: `bash C:/Study/shared-skills/tests/run.sh test-case-design`
Expected: `全部通过`（含 test_check_docs、test_example 两份）。

Run: `bash C:/Study/shared-skills/tests/run.sh numbering-manager`
Expected: `全部通过`。

Run: `python -X utf8 C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/test-case-design`
Expected: 退出码 0，无坏链。

Run（四条清扫，前三条应无输出；第四条只在 SKILL.md 与 README.md 里命中分工句）：
```bash
grep -rnE "issue_ids|check_landing|评测方案|harness|实施方案规格说明|第七份|Implementation Specification" C:/Study/shared-skills/plugin/skills/test-case-design
grep -rnE "eval\.yaml|case\.yaml|graders/" C:/Study/shared-skills/plugin/skills/test-case-design
grep -rn "skill-up" C:/Study/shared-skills/plugin/skills/test-case-design/references C:/Study/shared-skills/plugin/skills/test-case-design/scripts
grep -rn "/skill-upper" C:/Study/shared-skills/plugin/skills/test-case-design
```
Expected: 前三条无输出；第四条只出现在 `SKILL.md` 的入口分工句（description 与「管到哪为止」）与 `README.md` 的分工段，`references/` 与 `scripts/` 下无输出。

- [ ] **Step 11: 提交**

```bash
git -C C:/Study/shared-skills add -A plugin/skills/test-case-design tests/test-case-design
git -C C:/Study/shared-skills commit -- plugin/skills/test-case-design tests/test-case-design -m "refactor(test-case-design): 收缩为只出六份测评方案，资产与落成说明迁往 skill-upper"
```

---

### Task 6: 最终验收与临时目录清理

**Files:**
- Delete: `C:/Study/shared-skills/.tmp/stage4-verify/`（整个临时目录）

- [ ] **Step 1: 删临时验证目录**

```bash
rm -rf "C:/Study/shared-skills/.tmp/stage4-verify"
```
Run: `test ! -e C:/Study/shared-skills/.tmp/stage4-verify && echo ok`
Expected: `ok`。

- [ ] **Step 2: 两仓库验收**

Run: `bash C:/Study/shared-skills/tests/run.sh test-case-design`
Expected: `全部通过`。

Run: `bash C:/Study/shared-skills/tests/run.sh numbering-manager`
Expected: `全部通过`。

Run: `python -X utf8 C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/test-case-design`
Expected: 退出码 0，无坏链。

Run: `python -X utf8 C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/skill-up/skills/skill-upper`
Expected: 退出码 0，无坏链。

Run: `skill-up validate --skill C:/Study/skill-up/skills/skill-upper`
Expected: 退出码 0，无缺路径或 frontmatter 报错。

Run: `git -C C:/Study/shared-skills status --short`
Expected: 没有未提交的本阶段改动（`.scratch/` 下的设计/计划文档与 `architecture-design.md` 的状态变更按既有方式处理，不混在本阶段代码提交里）。

Run: `git -C C:/Study/skill-up status --short`
Expected: 只列出 `skills/skill-upper/` 下本阶段新增与修改的文件；不提交、不推送。

- [ ] **Step 3: 对照 Spec 的 what's left to the builder 收尾**

逐条核对 Spec「what's left to the builder」六条，确认都有对应结果；安装副本与 `plugin/hooks/skill-up-check` 没动（归阶段 5）。

---

## 自检记录

- **Spec 覆盖**：
  - Spec 判据 3–12（接口、数据结构、处理逻辑与错误、抽象）→ Task 1（`check_docs.py`、`numbering.json`、测试）、Task 2（`check_landing.py`、`check_landing_spec.py`、`skill-upper/numbering.json`、`compat.env`、`prepare-local.sh`）、Task 3–4（模板、示例、参考文件、`SKILL.md`、`landing.md`、`run-discipline.md`、README）。
  - Spec E（`test-case-design` 文档改动、删除、README）→ Task 1 Step 2（词表节）、Task 5 Step 2–8。
  - Spec F（`skill-upper` 文档与资产改动）→ Task 3、Task 4。
  - Spec G（测试改动）→ Task 1 Step 3、Task 5 Step 1/9；`tests/prepare-local/` 不动，归阶段 5。
  - Spec「what's left to the builder」六条 → Task 5 Step 10 清扫与链接、Task 6 两步验收；grep 清扫覆盖 `test-case-design` 的删净与 `skill-upper` 的链接/绝对路径。
- **步骤扫描**：每个任务都有可执行的测试或验证步骤与 Expected；实现步骤只给签名、接口与固定文案，没有抄程序体；Task 1 与 Task 5 有提交步骤，Task 2–4 明确不提交外部仓库。
- **类型一致**：`names_map: dict[int, list[str]]`、`configs_for(root)`、`numbering_call(subcmd, root, configs, extra=())`、`check_batches(text, rep, tps, names_map)`、`check_case_dirs(head, body, rep, names_map)`、`check_proc(text, rep, tcs, names_map, layers=None)` 在 Task 1 的测试、实现与 Task 5 的测试改写中同名同义；`place_info` 返回 `(table_paths, not_yet, seen, reason)`；编号脚本参数顺序 `reconcile <root> [paths] --landing-status ... --config ...` 与 `references/commands.md` 一致。
- **Review Focus 落点**：第 1 条 → Task 1 `check_pipe_utf8`；第 2 条 → Task 1 `NUMBERING_CASES`（坏 JSON、重复前缀、缺脚本用例）与 Task 2 验证脚本 `numbering-missing`、`numbering-badpath`、`project-config-dup`；第 3 条 → Task 1 `CASES`「缺一份文档」；第 4 条 → Task 2 验证脚本 `note-and-level4`、`cell-not-yet`、`block-not-yet`；第 5 条 → Task 2 验证脚本 `not-yet-no-spec`、`partial-table`、`partial-cli`、`no-path`。
- **比例**：计划与设计文档篇幅相当；代码块只含验证脚本所需的夹具、测试用例片段与固定文案，不含实现体。
