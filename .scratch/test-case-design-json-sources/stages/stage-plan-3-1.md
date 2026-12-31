# 实施子阶段 3-1 实施计划：六个 JSON 字段 schema 与文档模板

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `plugin/skills/test-case-design/references/文档模板.md` 改写为六个 JSON 文件的字段 schema 与填写口径文档，使模型按它写出符合 `requirements.md` 口径的六个 JSON。

**Architecture:** 按六个 JSON 文件重组为九节：第一、二节保留通用信息与编号、英文名规则；第三至第七节与第九节各对应一份 JSON 文件（顶层结构、字段表、填写口径、最小骨架 JSON）；第八节只做两张对应表在 JSON 中的落点索引。

**Tech Stack:** Markdown 文档；Python 3 标准库只用于执行时的文本自查命令，不新增入库脚本。

**Spec:** `C:/Study/shared-skills/.scratch/test-case-design-json-sources/stages/stage-design-3-1.md`

**执行前必读的定稿与位置（沿设计的引用链收集）：**

- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/requirements.md` 的 `范围内` 节：`产出本体`、`格式基线`、`通用特征`、`字段白名单`、`档位与值域`、`strategy` 与 `model_variant_of`、`risk_level`、`覆盖率 100%`、`判定表`（两条）、`状态转移`、`等价类`、`场景与分类树`、`组合`、`边界值`、`规程与 pre_tp_refs`、`规程与 stop_and_teardown`、`executor`、`数据需求`、`DEC`、`编号自管`、`机械检查脚本`、`机械检查范围`、`待办清单与终检`（`DEC.step` 按生产端规则填写一条）；`输入与取值范围` 节：`枚举与值域`、`词表与规则常量`、`审核子代理`；`改动项与改动边界` 节：`references/文档模板.md` 行；`怎么算做完` 节：`字段与格式落实` 行。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节与 `维度` 表（整份不适用）。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束` 节、`模块清单与职责` 节 `参考文档` 行、`依赖方向` 节 `参考文档` 行、`架构原则与跨阶段约束` 节。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/context/prototype-json-formats.md` 的「1.1 顶层与公共字段表」「1.2 按 model_form 分的模型本体结构字段（均为结构化 JSON，非字符串 DSL）」「1.4 最小骨架示例 JSON」「2.1 `coverage_items[]`（TCOV 覆盖项）字段表」「2.2 `cases[]`（TC 测试用例）与 `common_preconditions` 字段表」「2.3 `coverage_map[]`（TCOV ↔ TC 对应表）字段表」「2.4 最小骨架示例 JSON」「3.1 `procedures[]` 字段表」「3.3 最小骨架示例 JSON」「4 测试数据需求（Test Data Requirements，DATA）」「5 测试环境需求（Test Environment Requirements，ENV）」「6.1 `user_decisions[]` 与 `model_decisions[]` 条目字段表」「6.2 最小骨架示例 JSON」各节（只作基线字段名、类型与顶层键来源；顶部阅读索引与 `requirements.md` 冲突处以 `requirements.md` 为准）。
- 现行待改文件：`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`（改写时按设计第 10 节处置清单迁移或删除旧内容）。

## Global Constraints

- 只改一个文件：`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`。不改 `文档示例.md`、`流程.md`、`覆盖率与完成准则.md`、`技术选型与组合.md`、`技术/*.md`、`SKILL.md`、`review-criteria.md`、`异常处理.md`、`scripts/`、`numbering.json`、`README.md`、版本号文件；不新建入库文件。
- 内容依据：以 `stage-design-3-1.md` 为设计；字段名、类型、必填、枚举、白名单、顶层键以 `requirements.md` 为准，冲突处不以 `context/prototype-json-formats.md` 顶部阅读索引里的旧口径为准。
- 语言判据来源：本阶段补充技能清单里没有编码规范类技能，不指定外部语言判据来源。
- 补充技能：`mattpocock-skills:writing-for-agents`（阶段补充技能清单已确认）——写文字时参照它（让模型读得懂、单一事实源、说清要怎么做）。
- 文字规则：正文中文；键名、枚举、路径、命令原样保留（代码字面量放反引号内）；全文（含代码块）不得出现码点大于 U+FFFF 的字符与 U+FE0F；不使用 emoji。
- 字段表列固定为 `键 | 类型 | 必填 | 取值 / 形制`；类型只用 `string`、`number`、`boolean`、`string[]`、`object`、`array[object]`、`array[string]`。
- 字面值与词表边界：`requirements.md` 已写明的字段级字面值、阈值、前缀、枚举写进字段口径；`vocab.py` 的完整词表（禁用词、泄露词、模糊词、转述词、借口词全表）与规则编号不抄，文档写一句「机械检查的完整词表与规则以 `check_docs.py --rules` 为准」。
- 最小骨架：每节一份代表性条目（设计第 1 节选定形态），展示该条目的全部公共键与所选形态必填键；不为七种模型形态各放一份；条件键按所选条目是否满足条件出现。
- 新文档全文不出现废止键名与旧说法：`status`、`batches`、`stop_condition`、`tp_refs`、`excluded_reason`、`infeasible`（完整 token，不含 `infeasible_reason`）、「覆盖率自检」「各批落到哪」「numbering-manager」「numbering.project.json」；`risk_level` 只在第三节（模型）与第九节（用户决策可改的举例）出现，第四节、第五节不出现。
- 命令路径写全（用 `C:/Study/shared-skills/...` 绝对路径）；git 用 `git -C C:/Study/shared-skills`。
- 提交：每个任务一次本地普通提交，`git add` 只加 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`，中文提交信息，不 `--amend`、不 `push`、不加 `Co-Authored-By` 等署名、不加 `--no-verify`；`.scratch/test-design-redesign/` 是既有未跟踪目录，不 `git add`。
- 无需求缺口；发现设计或需求缺口时停下报告，不自行补写。

## Review Focus

- 新写入的中文字符里混入码点大于 U+FFFF 的字符或 U+FE0F：任务 1～6 各自查添加范围，任务 7 全文再扫。
- 旧文档的废止键名或旧表样被带进新文本：任务 2～6 在全文检查废止 token，任务 7 再核对。
- `risk_level` 被误写进第四节（TCOV/TC）或第五节（TP）的字段表与口径：任务 3、4 检查对应节不含该词。
- 最小骨架 JSON 语法错误、包含条件键（如 Case 骨架出现 `target_value`）或六份骨架数量不对：任务 2～6 用 `json.loads` 校验各自骨架，任务 7 校验恰有 6 个 json 代码块且顶层键正确。
- 改写越界碰到其它文件：任务 7 用 `git status` 确认只有目标文件有改动（另有既有未跟踪目录 `?? .scratch/test-design-redesign/`，不是本任务产物）。

---

### Task 1: 头部与第一、二节

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: 现行 `文档模板.md` 的 `## 一、通用信息`、`## 二、唯一标识符与英文名` 中仍成立的段落；`C:/Study/shared-skills/.scratch/test-case-design-json-sources/stages/stage-design-3-1.md` 的「1. 新文档的章节结构」「2. 第一、二节的改写」两节。
- Produces: 新文档头部（`# 文档模板`）与 `## 一、通用信息`、`## 二、唯一标识符与英文名` 两节；后续任务在文件末尾依次追加其余各节。

- [ ] **Step 1: 按设计写头部与第一、二节，替换文件现有内容**

  把 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md` 的内容替换为头部 + `## 一、通用信息` + `## 二、唯一标识符与英文名`（其余节由后续任务追加，本步不写）。要求：
  - 头部：一级标题 `# 文档模板`；说明段按设计第 1 节（「产出照本文第三至第七节、第九节的字段表填」）；六份文件与中文名、文件名的对应表（六个 `.json` 文件名照 `requirements.md` 的 `产出本体` 行）；保留「前五份记结论，第六份记过程——理由与写法见第九节」；加一句「第三至第七节与第九节各对应一份 JSON 文件，一节一份；第八节说明两张对应表在 JSON 中的落点」。
  - 一节：保留原内容（8 项通用信息只收唯一标识符、7 项不收的表格与理由、唯一标识符收的例外理由），「文档」改为「六个 JSON 文件」或「条目」。
  - 二节：编号方案表（7 个对象与前缀）保留；不跳号、空号不回收、编号生存周期内不改、引用写全编号、`DEC` 例外（1 起连号，见第九节）保留；原「号由编号技能发」段改为 `python scripts/check_docs.py issue <产出目录> <前缀> --count <这批要几个>` 与可选 `numbering.json` 口径，不写 `numbering-manager`、`numbering.project.json`、`--config`；「数据项与环境项不冠 `TD`／`TE` 前缀」保留；英文名改为每个对象条目的 `english_name` 字段口径（删「英文名写在哪」表）；保留形制、只写名字本身、必填不留空、照 `goal` 或 `description` 字段取、决策依据不给英文名；原「两张对应表（见第八节）不加这一栏」改为「`model_trace` 与 `coverage_map` 没有 `english_name` 键」。

- [ ] **Step 2: 运行自查**

Run:
```bash
python -X utf8 - <<'PY'
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md")
t = p.read_text(encoding="utf-8")
for s in ["# 文档模板", "## 一、通用信息", "## 二、唯一标识符与英文名", "check_docs.py issue", "numbering.json", "english_name", "model_trace", "coverage_map", "第九节"]:
    assert s in t, s
for s in ["numbering-manager", "numbering.project.json", "--config"]:
    assert s not in t, s
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
print("task1 ok")
PY
```
Expected: `task1 ok`

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 文档模板改写头部与通用信息、编号英文名两节" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
```

---

### Task 2: 第三节 Test Model Specification.json

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: Task 1 写好的头部与第一、二节；设计第 3 节（`stage-design-3-1.md` 的「3. 第三节 `Test Model Specification.json`」节）。
- Produces: 追加 `## 三、测试模型规格说明（Test Model Specification.json）` 一节（五块：开头一句、顶层结构表、字段表、填写口径、最小骨架 json 代码块）。

- [ ] **Step 1: 按设计第 3 节写第三节，追加到文件末尾**

  要求（内容以设计第 3 节为准）：
  - 顶层键表：`models`（`array[object]`，必填）、`model_trace`（`array[object]`，必填）。
  - `models[]` 公共字段表：`id`、`english_name`、`goal`、`model_form`、`strategy`、`risk_level`（仅 `分类树`/`组合`/`状态转移` 三门模型必填），加一行「专属字段」指向各 `model_form` 专项表。
  - `strategy` 3 键表：`techniques`、`note`、`variant`；写出七种 `model_form` 与技术全称的对应；写出档位取数（`model_variant_of`：组合读 `strength`；分类树、状态转移读 `strategy.variant`；其余四门档位为 `""`）。
  - 七种 `model_form` 专项字段与填写口径按设计列全：状态转移（`states`、`events`、`transitions` 7 键含 `valid`、`valid:false` 不是不可行）；判定表（`condition_stubs`、`action_stubs`、`rules` 5 键、桩键完备、`actions` 可行规则只 `Y`/`N`、`infeasible_reason` 空壳词表、不可行规则不导 TCOV）；分类树（`tree` `{id, label, children}`，根 `ROOT`）；等价类（`classes` 5 键 `{id, stage, group, kind, condition}`）；组合（`strength` 四值、`parameters`、`constraints`、`base_values`、`forbid`）；边界值（`boundary_method`、`classes` 6 键含 `param`、`boundaries` 4 键）；场景（`actors`、`steps`、`scenarios`、`kind`、`step_ids`）。
  - `model_trace[]` 字段表与口径：`basis`、`tm_refs`、`note`。
  - 填写口径：`goal`、`risk_level`（只用于选档、其余四门不写该键）、`strategy.techniques`、`strategy.note`（完成准则统一为所选档位全部可行覆盖项 100%；不写自动化/人工执行）、`strategy.variant`；删原「可用自然语言、形式化语言、表格、图形」表示法句；「判定表每条规则单独读出」改写为 `rules[]` 口径；补一条机械结构约束（每个 `TM` 至少被一条 `model_trace` 引用、模型内部元素 `id` 唯一、判定表不可行通配规则不覆盖可行规则、`element_ids` 存在等，不写规则编号）。
  - 节末最小骨架：一个 `json` 代码块，状态转移模型一条（`models[]` 公共键、`strategy` 3 键、`risk_level`、`states`、`events`、`transitions` 一条 7 键带 `valid`）加 `model_trace` 一条；其余六种形态不另给骨架。
  - 不出现废止 token（见 Global Constraints）。

- [ ] **Step 2: 运行自查**

Run:
```bash
python -X utf8 - <<'PY'
import json, re
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md")
t = p.read_text(encoding="utf-8")
assert "## 三、测试模型规格说明（Test Model Specification.json）" in t
for s in ["models", "model_trace", "model_form", "strategy", "techniques", "note", "variant", "risk_level",
          "states", "events", "transitions", "valid", "condition_stubs", "action_stubs", "rules",
          "conditions", "actions", "infeasible_reason", "merged_note", "tree", "classes", "stage", "kind",
          "strength", "parameters", "constraints", "forbid", "base_values", "boundary_method", "boundaries",
          "param", "side", "actors", "steps", "scenarios", "step_ids", "basis", "tm_refs", "ROOT"]:
    assert s in t, s
for s in ["`status`", "`batches`", "stop_condition", "`tp_refs`", "excluded_reason", "`infeasible`", "覆盖率自检", "各批落到哪", "numbering-manager"]:
    assert s not in t, s
blocks = re.findall(r"```json\n(.*?)\n```", t, re.S)
assert len(blocks) == 1, len(blocks)
o = json.loads(blocks[0])
assert set(o) == {"models", "model_trace"}
m = o["models"][0]
assert {"id", "english_name", "goal", "model_form", "strategy", "risk_level", "states", "events", "transitions"} <= set(m)
assert set(m["strategy"]) == {"techniques", "note", "variant"}
assert set(m["transitions"][0]) == {"id", "from", "event", "guard", "to", "action", "valid"}
assert isinstance(m["transitions"][0]["valid"], bool)
assert set(o["model_trace"][0]) == {"basis", "tm_refs", "note"}
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
print("task2 ok")
PY
```
Expected: `task2 ok`

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 文档模板改写测试模型规格说明字段表" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
```

---

### Task 3: 第四节 Test Case Specification.json

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: Task 2 的完整文件；设计第 4 节（`stage-design-3-1.md` 的「4. 第四节 `Test Case Specification.json`」节）。
- Produces: 追加 `## 四、测试用例规格说明（Test Case Specification.json）` 一节（五块），其最小骨架是第 2 个 json 代码块。

- [ ] **Step 1: 按设计第 4 节写第四节，追加到文件末尾**

  要求（内容以设计第 4 节为准）：
  - 顶层键表：`coverage_items`、`cases`、`common_preconditions`（string，必填，无则 `""`）、`coverage_map`。
  - `coverage_items[]` 字段表 8 键：`id`、`english_name`、`description`、`technique`、`variant`、`trace_refs`（元素 `{tm_ref, element_ids}`）、`infeasible_reason`、`target_value`（仅边界值 TCOV 必填；非边界值不写该键）；本表无 `risk_level`。
  - `cases[]` 字段表 10 键：`id`、`english_name`、`goal`、`preconditions`、`input`、`expected`、`assertion_layer`（`落在输出上`/`要读执行过程`）、`data_refs`、`env_refs`、`pre_tc_refs`；无 `risk_level`。
  - `coverage_map[]` 字段表 2 键：`tcov`、`tc_refs`。
  - 填写口径：`description`、`technique`、`variant`、`trace_refs`（各技术 `element_ids` 写法；`N-switch` 只在 `valid == true` 转换上枚举）、覆盖率两层硬查口径（不写 `T`/`N`/`C` 进 JSON）、`infeasible_reason`、`target_value`、`goal`、`preconditions`、`input`、`expected`（保留原长段写法要求）、`assertion_layer`、`data_refs`/`env_refs`/`pre_tc_refs`、`common_preconditions`、`coverage_map`（一条 TCOV 一行、与 `coverage_items` 一一对应、可行非空、不可行 `[]`；不写状态字段，不重复描述，不加 `english_name`）；删除 `risk_level` 相关旧口径、「覆盖率自检」小节、覆盖项「改用工具」句；新增「不写覆盖率 `T`/`N`/`C`，由 `check_docs.py` 报告输出，口径见 `覆盖率与完成准则.md`」句；补一条机械结构约束口径（`coverage_map` 与 `coverage_items` 一一对应、每条 TC 至少出现在一行 `coverage_map.tc_refs`、`pre_tc_refs` 无环、`ordered_tc_refs` 非空无重复无孤儿 TC 等，不写规则编号）。
  - 本节全文（含字段表、口径、骨架）不出现 `risk_level` 一词。
  - 节末最小骨架：`json` 代码块含 `coverage_items` 一条（非边界值 TCOV，不出现 `target_value`）、`cases` 一条、`common_preconditions`、`coverage_map` 一条。

- [ ] **Step 2: 运行自查**

Run:
```bash
python -X utf8 - <<'PY'
import json, re
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md")
t = p.read_text(encoding="utf-8")
h = "## 四、测试用例规格说明（Test Case Specification.json）"
assert h in t
sec4 = t.split(h, 1)[1]
assert "risk_level" not in sec4
for s in ["coverage_items", "cases", "common_preconditions", "coverage_map", "technique", "trace_refs",
          "tm_ref", "element_ids", "infeasible_reason", "target_value", "preconditions", "input", "expected",
          "assertion_layer", "data_refs", "env_refs", "pre_tc_refs", "tcov", "tc_refs", "落在输出上", "要读执行过程",
          "check_docs.py", "覆盖率与完成准则.md"]:
    assert s in sec4, s
for s in ["`status`", "`batches`", "stop_condition", "`tp_refs`", "excluded_reason", "`infeasible`", "覆盖率自检", "各批落到哪", "numbering-manager"]:
    assert s not in t, s
blocks = re.findall(r"```json\n(.*?)\n```", t, re.S)
assert len(blocks) == 2, len(blocks)
o2 = json.loads(blocks[1])
assert set(o2) == {"coverage_items", "cases", "common_preconditions", "coverage_map"}
ci = o2["coverage_items"][0]
assert {"id", "english_name", "description", "technique", "variant", "trace_refs", "infeasible_reason"} <= set(ci)
assert "target_value" not in ci
assert set(ci["trace_refs"][0]) == {"tm_ref", "element_ids"}
assert set(o2["cases"][0]) == {"id", "english_name", "goal", "preconditions", "input", "expected", "assertion_layer", "data_refs", "env_refs", "pre_tc_refs"}
assert set(o2["coverage_map"][0]) == {"tcov", "tc_refs"}
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
print("task3 ok")
PY
```
Expected: `task3 ok`

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 文档模板改写测试用例规格说明字段表" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
```

---

### Task 4: 第五节 Test Procedure Specification.json

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: Task 3 的完整文件；设计第 5 节（`stage-design-3-1.md` 的「5. 第五节 `Test Procedure Specification.json`」节）。
- Produces: 追加 `## 五、测试规程规格说明（Test Procedure Specification.json）` 一节（五块），其最小骨架是第 3 个 json 代码块。

- [ ] **Step 1: 按设计第 5 节写第五节，追加到文件末尾**

  要求（内容以设计第 5 节为准）：
  - 顶层键表：仅 `procedures`（顶层多一键报未知字段）。
  - `procedures[]` 字段表 12 键：`id`、`english_name`、`goal`、`executor`、`change_scope`、`startup`、`ordered_tc_refs`、`relation`、`stop_and_teardown`、`env_refs`、`data_refs`、`pre_tp_refs`。
  - 填写口径：`goal`（删「标题以规程编号起头」「自检按标题第一个词认」）；`executor` 裸三值（`脚本`/`控制器`/`子代理`，不带括号说明）+ 落成形态并入本栏（`脚本` 落成可跑测试代码，`控制器`/`子代理` 落成评测用例，目录名由 `names` 子命令给出、格式见 `SKILL.md`；`脚本` 类规程下全部 TC `assertion_layer` 为 `落在输出上`）；`change_scope`（`只读`/`会写`，判断口径照原「改动文件」）；`startup`；`ordered_tc_refs`；`relation`；`pre_tp_refs`（只装必须先于本 TP 执行的前序依赖规程编号）；`stop_and_teardown`（非空，写有序停止动作与收尾、复位、清理动作或如实写无残留，不得只写触发阈值条件）；`env_refs`、`data_refs`。
  - 删除「各批落到哪」整节与 TP 的 `risk_level`；本节全文不出现 `risk_level`、`batches`、`tp_refs`、`stop_condition`、「各批落到哪」。
  - 节末最小骨架：`json` 代码块含 `procedures` 一条 12 键。

- [ ] **Step 2: 运行自查**

Run:
```bash
python -X utf8 - <<'PY'
import json, re
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md")
t = p.read_text(encoding="utf-8")
h = "## 五、测试规程规格说明（Test Procedure Specification.json）"
assert h in t
sec5 = t.split(h, 1)[1]
for bad in ["risk_level", "batches", "`tp_refs`", "stop_condition", "各批落到哪"]:
    assert bad not in sec5, bad
for s in ["procedures", "executor", "change_scope", "startup", "ordered_tc_refs", "relation",
          "stop_and_teardown", "env_refs", "data_refs", "pre_tp_refs", "脚本", "控制器", "子代理",
          "只读", "会写", "names", "SKILL.md"]:
    assert s in sec5, s
for s in ["`status`", "`batches`", "stop_condition", "`tp_refs`", "excluded_reason", "`infeasible`", "覆盖率自检", "各批落到哪", "numbering-manager"]:
    assert s not in t, s
blocks = re.findall(r"```json\n(.*?)\n```", t, re.S)
assert len(blocks) == 3, len(blocks)
o = json.loads(blocks[2])
assert set(o) == {"procedures"}
assert set(o["procedures"][0]) == {"id", "english_name", "goal", "executor", "change_scope", "startup", "ordered_tc_refs", "relation", "stop_and_teardown", "env_refs", "data_refs", "pre_tp_refs"}
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
print("task4 ok")
PY
```
Expected: `task4 ok`

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 文档模板改写测试规程规格说明字段表" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
```

---

### Task 5: 第六、七节 Test Data Requirements.json 与 Test Environment Requirements.json

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: Task 4 的完整文件；设计第 6、7 节（`stage-design-3-1.md` 的「6. 第六节 `Test Data Requirements.json`」与「7. 第七节 `Test Environment Requirements.json`」节）。
- Produces: 追加 `## 六、测试数据需求（Test Data Requirements.json）` 与 `## 七、测试环境需求（Test Environment Requirements.json）` 两节，各一节一份最小骨架（第 4、5 个 json 代码块）。

- [ ] **Step 1: 按设计第 6、7 节写第六、七节，追加到文件末尾**

  要求（内容以设计第 6、7 节为准）：
  - 第六节顶层键 `data_items`；字段表 5 键：`id`、`english_name`、`description`、`body`、`reset_requirement`。填写口径：`description`（只放规格说明；去空白后不得等于 `正文见下面`/`正文见下`；去空白后非空）；`body`（逐字照抄原文的唯一来源；只有规则或来源时写 `""`；非文件的消息正文类 `body` 必须非空；`\r\n` 归一为 `\n` 并去首尾空白后长度不小于 30 且是某条 TC 的 `input` 或 `preconditions` 子串时报错，阈值 30 写进 `--rules`）；`reset_requirement`（不要复位的写「不需要」；去空白后非空）；保留「数据项只放引用它的用例判预期结果用得上的东西」段；删原「正文不进夹具的那几条，正文写在表下」段；保留「有意不收这三栏」与理由，「归档或清除」落点改为 `procedures[].stop_and_teardown`。
  - 第七节顶层键 `environment_items`；字段表 4 键：`id`、`english_name`、`item_name`、`description`。填写口径：`item_name`、`description`（原文保留）；第 0 步测试运行环境段（`environment_items` 前两条，默认本机；在 `Decision Basis.json` 的模型决策里记一条，`source` 记 `技能定的`）；保留「有意不收这两栏」与理由。
  - 两节全文不出现 `risk_level`。
  - 两节各在节末给最小骨架 `json` 代码块：`data_items` 一条 5 键；`environment_items` 一条 4 键。

- [ ] **Step 2: 运行自查**

Run:
```bash
python -X utf8 - <<'PY'
import json, re
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md")
t = p.read_text(encoding="utf-8")
h6 = "## 六、测试数据需求（Test Data Requirements.json）"
h7 = "## 七、测试环境需求（Test Environment Requirements.json）"
assert h6 in t and h7 in t
sec67 = t.split(h6, 1)[1]
assert "risk_level" not in sec67
for s in ["data_items", "body", "description", "reset_requirement", "environment_items", "item_name",
          "正文见下", "30", "技能定的", "stop_and_teardown"]:
    assert s in sec67, s
for s in ["`status`", "`batches`", "stop_condition", "`tp_refs`", "excluded_reason", "`infeasible`", "覆盖率自检", "各批落到哪", "numbering-manager"]:
    assert s not in t, s
blocks = re.findall(r"```json\n(.*?)\n```", t, re.S)
assert len(blocks) == 5, len(blocks)
d = json.loads(blocks[3]); e = json.loads(blocks[4])
assert set(d) == {"data_items"} and set(d["data_items"][0]) == {"id", "english_name", "description", "body", "reset_requirement"}
assert set(e) == {"environment_items"} and set(e["environment_items"][0]) == {"id", "english_name", "item_name", "description"}
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
print("task5 ok")
PY
```
Expected: `task5 ok`

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 文档模板改写测试数据与环境需求字段表" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
```

---

### Task 6: 第八、九节 对应表与追溯、Decision Basis.json

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: Task 5 的完整文件；设计第 8、9 节（`stage-design-3-1.md` 的「8. 第八节 对应表与追溯」「9. 第九节 `Decision Basis.json`」节）。
- Produces: 追加 `## 八、对应表与追溯` 与 `## 九、决策依据（Decision Basis.json）` 两节；第九节末是最小骨架（第 6 个 json 代码块）；全文九节到齐。

- [ ] **Step 1: 按设计第 8、9 节写第八、九节，追加到文件末尾**

  要求（内容以设计第 8、9 节为准）：
  - 第八节：只写两张对应表在 JSON 中的落点——依据 → 模型是 `Test Model Specification.json` 的 `model_trace[]`（字段表与口径见第三节）；覆盖项 ↔ 用例是 `Test Case Specification.json` 的 `coverage_map[]`（字段表与口径见第四节）；两处都不带 `english_name`；不另设追踪矩阵文件；`coverage_map` 里「没有用例覆盖」的两种情形按第四节口径；不重复字段表。
  - 第九节：顶层键 `user_decisions`、`model_decisions`（均必填）；条目字段表 6 键：`id`（`DEC-<n>`，跨两数组 1 起连号）、`step`（`^第 [0-6] 步$`）、`decision`、`alternatives`（去空白后不得是 `无`/`没有`/`无其他`/`N/A`/`-`；不得与 `decision` 相同）、`rationale`、`source`（`用户给的`/`技能定的`/`从测试项推的`）。
  - 第九节填写口径：`step` 生产端归属（第 6 步复查触发统一记 `第 6 步`，改第 0～5 步自身决定才写所改主题步号；不要求单调）；`decision` 与订正/撤销前缀 `订正 DEC-<n>：`/`撤销 DEC-<n>：`；`alternatives`；`rationale`；`source` 与两数组归属；没有用户决策时 `user_decisions` 写 `[]`；`user_decisions` 可直接改（改完让 agent 把其余五份跟着改，可举 `risk_level` 例）；「记哪些决策」按第 0～6 步（第 0 步只留「风险等级是怎么判出来的」；第 3 步「三门带档位的技术各选了哪一档、为什么；选档与覆盖项取全的 `DEC` 归第 3 步」；第 5 步「规程按什么排的序；每条规程的 `executor` 与 `change_scope` 是怎么判的；测试数据项与测试环境项收到哪一层」；第 6 步含第 6 步复查统一记 `第 6 步`）；不记的段保留；只增不改（`model_decisions` 旧条目一字不改；回走往后编号；发号命令 `python scripts/check_docs.py issue <产出目录> DEC- --count <这批要几条>`）；`user_decisions` 不吃只增不改；「为什么这么严」保留；文末脚本检查口径改 JSON 版（跨两数组 1 起连号；`source` 混放报错；无「决策表不在这两块里」）。
  - 节末最小骨架：`json` 代码块含 `user_decisions` 一条、`model_decisions` 一条，各 6 键。

- [ ] **Step 2: 运行自查**

Run:
```bash
python -X utf8 - <<'PY'
import json, re
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md")
t = p.read_text(encoding="utf-8")
heads = re.findall(r"^## .+$", t, re.M)
expected = [
    "## 一、通用信息",
    "## 二、唯一标识符与英文名",
    "## 三、测试模型规格说明（Test Model Specification.json）",
    "## 四、测试用例规格说明（Test Case Specification.json）",
    "## 五、测试规程规格说明（Test Procedure Specification.json）",
    "## 六、测试数据需求（Test Data Requirements.json）",
    "## 七、测试环境需求（Test Environment Requirements.json）",
    "## 八、对应表与追溯",
    "## 九、决策依据（Decision Basis.json）",
]
assert heads == expected, heads
for s in ["user_decisions", "model_decisions", "step", "decision", "alternatives", "rationale", "source",
          "订正 DEC-", "撤销 DEC-", "第 6 步", "用户给的", "技能定的", "从测试项推的", "model_trace", "coverage_map"]:
    assert s in t, s
for s in ["`status`", "`batches`", "stop_condition", "`tp_refs`", "excluded_reason", "`infeasible`", "覆盖率自检", "各批落到哪", "numbering-manager"]:
    assert s not in t, s
blocks = re.findall(r"```json\n(.*?)\n```", t, re.S)
assert len(blocks) == 6, len(blocks)
o = json.loads(blocks[5])
assert set(o) == {"user_decisions", "model_decisions"}
for arr in ("user_decisions", "model_decisions"):
    assert set(o[arr][0]) == {"id", "step", "decision", "alternatives", "rationale", "source"}
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
print("task6 ok")
PY
```
Expected: `task6 ok`

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 文档模板改写对应表落点与决策依据字段表" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
```

---

### Task 7: 全文核对与收尾

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`（只在自查发现问题时改）
- Test: 无测试文件；用 Step 1 的 Python 自查命令

**Interfaces:**
- Consumes: Task 1～6 写好的完整 `文档模板.md`；设计第 10 节处置清单与「What's Left to the Builder」自查清单。
- Produces: 通过全文自查的最终 `文档模板.md`；本实施子阶段结束。

- [ ] **Step 1: 运行全文自查**

Run:
```bash
python -X utf8 - <<'PY'
import json, re
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md")
t = p.read_text(encoding="utf-8")
heads = re.findall(r"^## .+$", t, re.M)
expected = [
    "## 一、通用信息",
    "## 二、唯一标识符与英文名",
    "## 三、测试模型规格说明（Test Model Specification.json）",
    "## 四、测试用例规格说明（Test Case Specification.json）",
    "## 五、测试规程规格说明（Test Procedure Specification.json）",
    "## 六、测试数据需求（Test Data Requirements.json）",
    "## 七、测试环境需求（Test Environment Requirements.json）",
    "## 八、对应表与追溯",
    "## 九、决策依据（Decision Basis.json）",
]
assert heads == expected, heads
assert t.splitlines()[0] == "# 文档模板"
blocks = re.findall(r"```json\n(.*?)\n```", t, re.S)
assert len(blocks) == 6, len(blocks)
keysets = [
    {"models", "model_trace"},
    {"coverage_items", "cases", "common_preconditions", "coverage_map"},
    {"procedures"},
    {"data_items"},
    {"environment_items"},
    {"user_decisions", "model_decisions"},
]
for b, ks in zip(blocks, keysets):
    o = json.loads(b)
    assert set(o) == ks, (set(o), ks)
bad_tokens = ["`status`", "`batches`", "stop_condition", "`tp_refs`", "excluded_reason", "`infeasible`",
              "覆盖率自检", "各批落到哪", "numbering-manager", "numbering.project.json"]
for s in bad_tokens:
    assert s not in t, s
sec4 = t.split("## 四、测试用例规格说明（Test Case Specification.json）", 1)[1].split("## 五、", 1)[0]
sec5 = t.split("## 五、测试规程规格说明（Test Procedure Specification.json）", 1)[1].split("## 六、", 1)[0]
assert "risk_level" not in sec4, "sec4 has risk_level"
assert "risk_level" not in sec5, "sec5 has risk_level"
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
print("task7 ok, lines:", len(t.splitlines()))
PY
```
Expected: `task7 ok, lines: <数字>`

- [ ] **Step 2: 若自查失败，按设计修正后重跑 Step 1**；发现问题属设计或需求缺口时停下报告，不自行改口径。

- [ ] **Step 3: 确认改动范围并提交（有未提交改动才提交，不空提交）**

```bash
git -C C:/Study/shared-skills status --short
git -C C:/Study/shared-skills diff --name-only
```
Expected: `status --short` 只显示 ` M plugin/skills/test-case-design/references/文档模板.md`（如果有 Step 2 的修正），另有既有未跟踪 `?? .scratch/test-design-redesign/`；`diff --name-only` 若有输出只列 `plugin/skills/test-case-design/references/文档模板.md`。若有 Step 2 的修正：

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 文档模板全文核对修正" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md
```
Expected: 有修正时提交成功；无修正时跳过这一步（不空提交）。
