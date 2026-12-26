# 阶段 3 实施计划：设计审核与 builder check 技术检查改进

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `stages/stage-design-3.md` 与 `requirements.md`，新增 `plugin/agents/criteria-checker.md`，改 `coding-workflow` 与三份设计技能的 `SKILL.md`（阶段 1/2 用 `criteria-checker`、阶段 3 builder check 照 `superpowers:brainstorming` 原文并把 15 条详细层判据交 `criteria-checker`、删三份设计技能的「只取问题清单（设计类决策票）」入口），补 `include.json` 与两处版本号。

**Architecture:** 按文件分 6 个任务逐处写入：先新增 `criteria-checker` agent 文件，再改 `coding-workflow` 的流程图与通用规则、三份设计技能各一个任务，最后改 `include.json` 与版本号，并做全文核对与仓库校验。

**Tech Stack:** Markdown（`SKILL.md`、agent 定义）；JSON（`include.json`、`plugin.json`、`marketplace.json`）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/builder-check-review/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `plugin/agents/criteria-checker.md`（新增）、`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`、`.claude/skills/package-offline-kit/include.json`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；不改 `evals/`、`language-idioms` 原文、第三方 skill 缓存、`docs/`、`checks/`、`GLOSSARY.md` 与其它技能。
- 新文本逐字照 `stages/stage-design-3.md`「逐处改动」的引文写入；旧文本逐字照其中的「原」块替换；保持原文件的全角 / 半角标点与缩进。
- 执行者一律写 `criteria-checker`（不造中文别名）；步骤统称沿用「技术检查」；不重抄 `superpowers:brainstorming` 的规则（只引用原文）。
- 不写 `model` 参数规则（阶段 3 builder check 仍省略 `model`）；不改 `effort`。
- 本次是 Markdown / JSON 文本改动，不涉及代码，没有适用的 `language-idioms` 条目，不引用语言判据。
- 不建测评阶段、不跑测、不改 `evals/`；用户明确不进行 `skill-judge`，不做交付前复查；未获指示不 commit。

## Review Focus

- 流程图缩进被改坏：第 59、67 行的行首是 `   │             → `，只把 `builder check` 换成 `criteria-checker`，其余字符不动；第 73 行（开发阶段 `→ builder check → 用户批准`）不得动。
- 三份设计技能删入口时误删相邻句：删的是第 3、8、16、22、37 行这 5 处与第 34 行「两个入口。」→「一个入口。」，第 14 行的「这里说的完整架构设计……」等相邻段落保持原样。
- 第 36 行只改子句：只把 `；判据整条交给 builder check（见下）。` 换成 `；判据交 `criteria-checker` 核对（见下）。`，该行其余文字（含「照已有草稿按判据做检查……」）逐字不动。
- 第 39 行整行替换后仍保留导出说明句 `若需把判据交给 builder check 或外部检查作额外输入，按条目名整条原样给出、不改格式、不删减。`（三份设计技能都有），不要删掉。
- 三份设计技能第 39 行的依据文档清单与各自层级相符：架构 `requirements.md`、`nonfunctional-requirements.md`；高层加 `architecture-design.md`；详细四份（`architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md`）。
- 阶段 3 顺序：`coding-workflow` 第 165 行先 builder check、再 `criteria-checker`；`detailed-design` 第 26 行写「经 builder check、`criteria-checker` 检查与用户核对、获批后」。
- 改到范围外文件：`git status --short` 只多出上列文件（含新建的 `plugin/agents/criteria-checker.md`）与 `.scratch/`；`evals/`、`language-idioms` 无改动。

---

### Task 1: 新增 `plugin/agents/criteria-checker.md`

**Files:**
- Create: `C:/Study/shared-skills/plugin/agents/criteria-checker.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 1 节全文。
- Produces: 插件自定义 agent `criteria-checker`（`name: criteria-checker`，`subagent_type: shared-skills:criteria-checker`）；Task 7 的核对依赖它。

- [ ] **Step 1: 按设计全文创建 `plugin/agents/criteria-checker.md`**

写入以下内容（逐字照抄，不含首尾的围栏）：

````markdown
---
name: criteria-checker
description: 按调用方传入的判据文件逐条核对被审文档的判据符合性，只回不符合项或固定通过字样；不做 builder 式实施计划提问。
tools: Read, Grep, Glob
model: sonnet
omitClaudeMd: true
---

按调用方传入的判据文件，逐条核对被审文档的判据符合性。只做判据符合性核对，不做 builder 式实施计划提问；不修改任何文件。

## 输入参数

调用方在派单消息里给出以下路径（绝对路径）：

1. 被审文档。
2. 判据文件：本层 `criteria.md`；目标语言在 `language-idioms/references/` 有对应判据文件时一并给出。
3. 对照依据文档清单。
4. 代码根目录（可选；给了才用 Read、Grep、Glob 查代码事实，没给不查）。

缺少被审文档或判据文件的路径时，只回一行说明缺哪个路径并停止；不猜、不核对。

## 通用核对规则

- 读传入的判据文件全文（总则与全部条目），严格按其中的要求判定被审文档的符合性；不添加判据文件没有的检查项或改进建议。
- 判据文件里凡明确划分层级 / 范围边界、写明归其它层或不属于本条范围的条款，同时作为其它条目判「缺漏」的边界：边界之外的、归下游层的内容，被审文档没写不算缺失、不报；只有本层该写而未写，或写了判据禁止写的越界内容，才报不符合。
- 「不适用」的判定按判据文件自身的总则核对（例如要求用三列表格写依据）；不自行发明。
- 不写死架构层或高层、不写死条数与编号、不写死条目名；按传入判据文件的实际内容判。

## 判据文件的形制分支

先识别传入判据文件的形制，再走对应分支。

### 分支 A：带档位分组的判据文件

判据文件的条目分在档位标题下（如第一档 A、第一档 B、第二档、第三档）。逐条按所属档位判：

- 第一档 A：违反即不符合。
- 第一档 B、第二档：允许凭对应理由偏离（第一档 B 凭实测依据，第二档凭充分理由）；文档没有给出对应理由才报。
- 第三档：仅建议，未采用不算问题；只有文档自称遵循该条却写反了才报。
- 纯代码语法 / API 调用级的条目，对架构、高层这类非代码的设计文档快速判为不适用，不列入输出。
- 报出的不符合项不标严重度；档位依据写进「问题与依据」。
- 档位含义与例外条件从传入文件的分组标题与条目判据句中读取，不写死条目名与条数。

### 分支 B：无档的条目形制

判据文件是「总则 + 编号条目」，每条有「要回答」与「合格」。按该文件的总则与条目逐条判符合性；「不适用」按该文件总则核对；不外加条目或检查项。

### 形制之外

传入的判据文件既不是档位分组、也不是「总则 + 条目」形制（如问题清单）时：不硬套、不猜判，只回一行「判据文件格式不支持核对」并停下；不改写判据文件。

### 两分支共用

- 层级 / 范围边界条款两用。
- 只按传入的判据文件判。

## 返回格式

有不符合项时，只输出 4 行块，每块 4 行，块与块之间空一行，不加开头说明与结尾总结：

判据：<编号与条目名>
位置：<小节标题或行号>
问题与依据：<一两句话>
改法要点：<一句话>

- 不设严重度字段；位置写小节标题或行号即可，不强制绝对行号。
- 判据来自 `language-idioms` 的条目时写 `判据：language-idioms <条目名>`。
- 全部符合时只回一行：`判据核对通过`（无句号、无其它字）。

禁令：不写核对过程、不复述判据原文、不大段摘抄被审文档原文、不逐条给合格判据写理由、不加合格总结、不列 `language-idioms` 判不适用的条目。

## 复检

收到复检消息时，只重读消息指明的改动处与直接牵动处，按同一套格式回复：通过只回 `判据核对通过`；仍有不符合项按 4 行块只列未满足项，不重复列已改好的条目。不重开首轮全量核对。
````

- [ ] **Step 2: 核对 frontmatter 与关键句**

Run: `sed -n '1,7p' C:/Study/shared-skills/plugin/agents/criteria-checker.md`
Expected: 第 1 行 `---`、第 2 行 `name: criteria-checker`、第 3 行 `description: 按调用方传入的判据文件逐条核对被审文档的判据符合性，只回不符合项或固定通过字样；不做 builder 式实施计划提问。`、第 4 行 `tools: Read, Grep, Glob`、第 5 行 `model: sonnet`、第 6 行 `omitClaudeMd: true`、第 7 行 `---`

Run: `grep -c -F 'tools: Read, Grep, Glob' C:/Study/shared-skills/plugin/agents/criteria-checker.md`
Expected: `1`

Run: `grep -c -F '判据文件格式不支持核对' C:/Study/shared-skills/plugin/agents/criteria-checker.md`
Expected: `1`

Run: `grep -c -F '判据核对通过' C:/Study/shared-skills/plugin/agents/criteria-checker.md`
Expected: `2`

Run: `grep -c -F 'Erlang' C:/Study/shared-skills/plugin/agents/criteria-checker.md`
Expected: `0`

---

### Task 2: 改 `coding-workflow/SKILL.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（第 59、67、165、167、188 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 2–5 节。
- Produces: 阶段 1、2 流程图节点与第 165 行技术检查规则（`criteria-checker` 派单、传参、复检、分拣）；Task 7 的核对依赖它。

- [ ] **Step 1: 改第 59、67 行流程图节点（两行都改）**

把（两处相同）：

```text
   │             → builder check → 用户批准 → Status: frozen
```

改为：

```text
   │             → criteria-checker → 用户批准 → Status: frozen
```

第 73 行（开发阶段的 `→ builder check → 用户批准`）不动。

- [ ] **Step 2: 替换第 165 行（各阶段通用规则第 1 条）整行**

把：

```text
1. 技术检查：借用 `superpowers:brainstorming` 的 builder check 步骤，派一个子代理，按该技能的说明做检查；把四门技能的判据作额外输入——`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design` 按当前阶段给本层判据，`shared-skills:language-idioms` 给语言判据；不新增流程节点，不新增审查技能（技术检查用 brainstorming 自带的 builder check，不另设环节或技能）。问题按意见的意图修：修完的标准是缺陷不再存在、判据要求的性质成立；意见要定的事项本轮定掉；修完逐条重问意见、逐处核对改动牵动的地方；不另存审查报告，不建 `reviews/` 目录。
```

改为：

```text
1. 技术检查：阶段 1、2 派 `criteria-checker`（`subagent_type: "shared-skills:criteria-checker"`；不传 `model` 参数，只有用户当次明确指定别的模型时才在 `Agent` 调用里显式传 `model`）：派单消息给出被审文档、本层 `criteria.md`、依据文档的绝对路径与代码根目录（可选，给了才查）；依据文档：架构为 `requirements.md`、`nonfunctional-requirements.md`，高层为 `requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`；目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时，把该文件路径随本层 `criteria.md` 一并给出。阶段 3（开发阶段）先照 `superpowers:brainstorming` 的 builder check 原文做检查，再按同样的方式把 15 条详细层判据（及目标语言对应的 `language-idioms` 判据文件）交 `criteria-checker` 核对：给出被审设计文档、`detailed-design` 的 `criteria.md`、依据文档（`architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md`）的路径与代码根目录。不新增流程节点，不新增审查 skill：阶段 1、2 技术检查用 `criteria-checker`，开发阶段用 brainstorming builder check。
   - `criteria-checker` 回不符合项时，主模型逐条核实、不盲改：确属违反判据的按「改法要点」或等价改法改；经核实属误报或越层的意见不改，向用户交代时写明不采纳及依据；能按判据和依据定的事项本轮定掉。每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。`判据核对通过` 是技术检查通过的判定依据。
   - 不另存审查报告，不建 `reviews/` 目录。
```

- [ ] **Step 3: 改第 167 行（各阶段通用规则第 3 条）里的子句**

把：

```text
不跑开发阶段的设计流程与实施计划流程、不派 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行。
```

改为：

```text
不跑开发阶段的设计流程与实施计划流程、不派 `criteria-checker` 或 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行。
```

- [ ] **Step 4: 改第 188 行（开发第 2 条）末尾子句**

把：

```text
开发阶段一律按完整 Written Design 写并做 builder check，不适用原文的「小改动短设计、不做 builder check」例外；阶段 1、2 的全局设计文档不套这个结构。
```

改为：

```text
开发阶段的设计文档照 `superpowers:brainstorming` 原文的规模分档与 Written Design 写，并做 builder check；阶段 1、2 的全局设计文档不套这个结构。
```

- [ ] **Step 5: 核对新句在位、旧句消失**

Run: `grep -c -F '→ criteria-checker → 用户批准 → Status: frozen' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `2`

Run: `grep -c -F '→ builder check → 用户批准 → Status: frozen' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

Run: `grep -c -F '把四门技能的判据作额外输入' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

Run: `grep -c -F '修完逐条重问意见' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

Run: `grep -c -F '一律按完整 Written Design 写并做 builder check' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

Run: `grep -c -F '不派 builder check' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

Run: `grep -c -F '不派 `criteria-checker` 或 builder check' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -c -F 'subagent_type: "shared-skills:criteria-checker"' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -c -F '可反复进行、不限次数' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -c -F '开发阶段的设计文档照' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

---

### Task 3: 改 `architecture-design/SKILL.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`（第 3、8、16、22、26、34、36、37、39 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 6 节。
- Produces: 删「只取问题清单（设计类决策票）」入口 5 处，改为经 `criteria-checker` 检查与派单说明；Task 7 的核对依赖它。

- [ ] **Step 1: 删「只取问题清单（设计类决策票）」入口 5 处并把第 34 行改为「一个入口。」**

逐处处理：

| 行 | 原文 | 处理 |
|:---|:---|:---|
| 3 | `description: 当要定系统边界、模块划分、依赖方向、变化范围或技术与部署约束时使用；设计类决策票需要架构层问题清单时也用。` | 删去「；设计类决策票需要架构层问题清单时也用」，改为 `description: 当要定系统边界、模块划分、依赖方向、变化范围或技术与部署约束时使用。` |
| 8 | `要做架构设计时；设计类决策票需要架构层问题清单时；照已有草稿按判据做检查、把已经答好的内容按模板整理成正文时。` | 删去中间的「设计类决策票需要架构层问题清单时；」，改为 `要做架构设计时；照已有草稿按判据做检查、把已经答好的内容按模板整理成正文时。` |
| 16 | `设计类决策票只取问题清单时不检查前置：这种调用发生在 wayfinder 阶段，那时两份需求文档通常还不存在。` | 删整行（连同多余空行） |
| 22 | `只取问题清单时不产出文档。` | 删整行（连同多余空行） |
| 37 | `- **只取问题清单（设计类决策票）**：只读 [references/criteria.md](references/criteria.md)，列出 14 条的「要回答」；不检查前置、不读模板、不写文档。` | 删整条 |
| 34 | `两个入口。` | 改为 `一个入口。` |

- [ ] **Step 2: 改第 26 行**

把：

```text
完整架构设计经 builder check 与用户批准、`Status` 走到 `frozen` 后的下一步由宿主流程规定。
```

改为：

```text
完整架构设计经 `criteria-checker` 检查与用户批准、`Status` 走到 `frozen` 后的下一步由宿主流程规定。
```

- [ ] **Step 3: 改第 36 行里的子句（该行其余文字不变）**

把子句：

```text
；判据整条交给 builder check（见下）。
```

改为：

```text
；判据交 `criteria-checker` 核对（见下）。
```

- [ ] **Step 4: 替换第 39 行整行**

把：

```text
builder check 指宿主流程规定的技术检查步骤。判据怎么交给 builder check：把 `references/criteria.md` 的 14 条整条交给 builder check 作为额外输入，按条目名引用，不另行整理成别的格式。builder check 自带的判据是「能不能照着做」，这 14 条补上「是否符合架构判据」。
```

改为：

```text
完整设计时派 `criteria-checker` 核对判据：用 `Agent` 工具，`subagent_type: "shared-skills:criteria-checker"`，不传 `model` 参数（只有用户当次明确指定别的模型时才显式传 `model`）；派单消息给出被审文档 `architecture-design.md`、`references/criteria.md`、依据文档 `requirements.md` 与 `nonfunctional-requirements.md` 的绝对路径，以及代码根目录（可选，给了才查）；目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时一并给出该文件路径。`criteria-checker` 回不符合项时，逐条核实、不盲改：确属违反判据的按「改法要点」或等价改法改；经核实属误报或越层的意见不改，向用户交代时写明不采纳及依据；能按判据和依据定的事项本轮定掉。每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。`判据核对通过` 是技术检查通过的判定依据。若需把判据交给 builder check 或外部检查作额外输入，按条目名整条原样给出、不改格式、不删减。
```

- [ ] **Step 5: 核对**

Run: `grep -c -F '设计类决策票' C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '只取问题清单' C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '两个入口。' C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '一个入口。' C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
Expected: `1`

Run: `grep -c -F 'builder check 指' C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '完整设计时派' C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
Expected: `1`

Run: `grep -c -F 'builder check' C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
Expected: `1`（只剩第 39 行导出说明句）

Run: `grep -c -F '若需把判据交给 builder check 或外部检查作额外输入' C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
Expected: `1`

---

### Task 4: 改 `high-level-design/SKILL.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`（第 3、8、16、22、26、34、36、37、39 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 7 节。
- Produces: 与 `architecture-design` 同形的入口删除与 `criteria-checker` 说明；Task 7 的核对依赖它。

- [ ] **Step 1: 删「只取问题清单（设计类决策票）」入口 5 处并把第 34 行改为「一个入口。」**

逐处处理：

| 行 | 原文 | 处理 |
|:---|:---|:---|
| 3 | `description: 当要定跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界时使用；设计类决策票需要高层问题清单时也用。` | 删去「；设计类决策票需要高层问题清单时也用」，改为 `description: 当要定跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界时使用。` |
| 8 | `要做高层设计时；设计类决策票需要高层问题清单时；照已有草稿按判据做检查、把已经答好的内容按模板整理成正文时。` | 删去中间的「设计类决策票需要高层问题清单时；」，改为 `要做高层设计时；照已有草稿按判据做检查、把已经答好的内容按模板整理成正文时。` |
| 16 | `设计类决策票只取问题清单时不检查前置：这种调用发生在 wayfinder 阶段，那时三份文档通常还不存在。` | 删整行（连同多余空行） |
| 22 | `只取问题清单时不产出文档。` | 删整行（连同多余空行） |
| 37 | `- **只取问题清单（设计类决策票）**：只读 [references/criteria.md](references/criteria.md)，列出 14 条的「要回答」；不检查前置、不读模板、不写文档。` | 删整条 |
| 34 | `两个入口。` | 改为 `一个入口。` |

- [ ] **Step 2: 改第 26 行**

把：

```text
完整高层设计经 builder check 与用户批准、`Status` 走到 `frozen` 后的下一步由宿主流程规定。
```

改为：

```text
完整高层设计经 `criteria-checker` 检查与用户批准、`Status` 走到 `frozen` 后的下一步由宿主流程规定。
```

- [ ] **Step 3: 改第 36 行里的子句（该行其余文字不变）**

把子句：

```text
；判据整条交给 builder check（见下）。
```

改为：

```text
；判据交 `criteria-checker` 核对（见下）。
```

- [ ] **Step 4: 替换第 39 行整行**

把：

```text
builder check 指宿主流程规定的技术检查步骤。判据怎么交给 builder check：把 `references/criteria.md` 的 14 条整条交给 builder check 作为额外输入，按条目名引用，不另行整理成别的格式。builder check 自带的判据是「能不能照着做」，这 14 条补上「是否符合高层判据」。
```

改为：

```text
完整设计时派 `criteria-checker` 核对判据：用 `Agent` 工具，`subagent_type: "shared-skills:criteria-checker"`，不传 `model` 参数（只有用户当次明确指定别的模型时才显式传 `model`）；派单消息给出被审文档 `high-level-design.md`、`references/criteria.md`、依据文档 `requirements.md`、`nonfunctional-requirements.md` 与 `architecture-design.md` 的绝对路径，以及代码根目录（可选，给了才查）；目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时一并给出该文件路径。`criteria-checker` 回不符合项时，逐条核实、不盲改：确属违反判据的按「改法要点」或等价改法改；经核实属误报或越层的意见不改，向用户交代时写明不采纳及依据；能按判据和依据定的事项本轮定掉。每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。`判据核对通过` 是技术检查通过的判定依据。若需把判据交给 builder check 或外部检查作额外输入，按条目名整条原样给出、不改格式、不删减。
```

- [ ] **Step 5: 核对**

Run: `grep -c -F '设计类决策票' C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '只取问题清单' C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '两个入口。' C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '一个入口。' C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
Expected: `1`

Run: `grep -c -F 'builder check 指' C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '完整设计时派' C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
Expected: `1`

Run: `grep -c -F 'builder check' C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
Expected: `1`（只剩第 39 行导出说明句）

Run: `grep -c -F '若需把判据交给 builder check 或外部检查作额外输入' C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
Expected: `1`

---

### Task 5: 改 `detailed-design/SKILL.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`（第 3、8、16、22、26、34、36、37、39 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 8 节。
- Produces: 删入口 5 处，第 26、36、39 行改交 `criteria-checker`；Task 7 的核对依赖它。

- [ ] **Step 1: 删「只取问题清单（设计类决策票）」入口 5 处并把第 34 行改为「一个入口。」**

逐处处理：

| 行 | 原文 | 处理 |
|:---|:---|:---|
| 3 | `description: 当要定某个模块的接口输入输出、数据结构、状态转换、算法与判断顺序、错误处理时使用；设计类决策票需要详细层问题清单时也用。` | 删去「；设计类决策票需要详细层问题清单时也用」，改为 `description: 当要定某个模块的接口输入输出、数据结构、状态转换、算法与判断顺序、错误处理时使用。` |
| 8 | `要做功能切片的详细设计时；设计类决策票需要详细层问题清单时；照已有草稿按判据做检查时。` | 删去中间的「设计类决策票需要详细层问题清单时；」，改为 `要做功能切片的详细设计时；照已有草稿按判据做检查时。` |
| 16 | `设计类决策票只取问题清单时不检查前置：这种调用发生在 wayfinder 阶段，那时需求文档和全局设计文档通常还不存在。` | 删整行（连同多余空行） |
| 22 | `只取问题清单时不产出文档。` | 删整行（连同多余空行） |
| 37 | `- **只取问题清单（设计类决策票）**：只读 [references/criteria.md](references/criteria.md)，列出 15 条的「要回答」；不检查前置、不写文档。` | 删整条 |
| 34 | `两个入口。` | 改为 `一个入口。` |

- [ ] **Step 2: 改第 26 行**

把：

```text
设计文档经 builder check 与用户核对、获批后，由 `superpowers:writing-plans` 写阶段实施计划。发现要改架构或高层设计时，先回对应阶段改全局文档、重新检查并冻结，再回来更新本设计。
```

改为：

```text
设计文档经 builder check、`criteria-checker` 检查与用户核对、获批后，由 `superpowers:writing-plans` 写阶段实施计划。发现要改架构或高层设计时，先回对应阶段改全局文档、重新检查并冻结，再回来更新本设计。
```

- [ ] **Step 3: 改第 36 行里的子句（该行其余文字不变）**

把子句：

```text
；判据整条交给 builder check（见下）。
```

改为：

```text
；判据交 `criteria-checker` 核对（见下）。
```

- [ ] **Step 4: 替换第 39 行整行**

把：

```text
builder check 指 `superpowers:brainstorming` 的那一步。判据怎么交给 builder check：把 `references/criteria.md` 的 15 条整条交给 builder check 作为额外输入，按条目名引用，不另行整理成别的格式；一并给出判据要核对的文档的路径——`architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md`，builder check 只读它们核对，不修改它们。builder check 自带的判据是「能不能照着做」，这 15 条补上「是否符合详细层判据」。
```

改为：

```text
完整设计时派 `criteria-checker` 核对判据：用 `Agent` 工具，`subagent_type: "shared-skills:criteria-checker"`，不传 `model` 参数（只有用户当次明确指定别的模型时才显式传 `model`）；派单消息给出被审文档 `stages/stage-design-N.md`、`references/criteria.md`、依据文档 `architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md` 的绝对路径，以及代码根目录（可选，给了才查）；目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时一并给出该文件路径。`criteria-checker` 回不符合项时，逐条核实、不盲改：确属违反判据的按「改法要点」或等价改法改；经核实属误报或越层的意见不改，向用户交代时写明不采纳及依据；能按判据和依据定的事项本轮定掉。每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。`判据核对通过` 是技术检查通过的判定依据。若需把判据交给 builder check 或外部检查作额外输入，按条目名整条原样给出、不改格式、不删减。
```

- [ ] **Step 5: 核对**

Run: `grep -c -F '设计类决策票' C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '只取问题清单' C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '两个入口。' C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '一个入口。' C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: `1`

Run: `grep -c -F 'builder check 指' C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: `0`

Run: `grep -c -F '完整设计时派' C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: `1`

Run: `grep -c -F 'builder check' C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: `2`（第 26 行与第 39 行）

Run: `grep -c -F '若需把判据交给 builder check 或外部检查作额外输入' C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: `1`

---

### Task 6: 改 `include.json` 与两处版本号

**Files:**
- Modify: `C:/Study/shared-skills/.claude/skills/package-offline-kit/include.json`
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 9、10 节。
- Produces: 离线包包含新 agent；两处版本号为 1.46.8。

- [ ] **Step 1: `include.json` 加入 `plugin/agents/criteria-checker.md`**

把：

```json
    "plugin/.claude-plugin",
    "plugin/hooks",
```

改为：

```json
    "plugin/.claude-plugin",
    "plugin/agents/criteria-checker.md",
    "plugin/hooks",
```

- [ ] **Step 2: `plugin.json` 版本号 1.46.7 → 1.46.8**

把 `"version": "1.46.7"` 改为 `"version": "1.46.8"`。

- [ ] **Step 3: `marketplace.json` 版本号 1.46.7 → 1.46.8**

把 `"version": "1.46.7"` 改为 `"version": "1.46.8"`。

- [ ] **Step 4: 核对**

Run: `grep -c -F '"plugin/agents/criteria-checker.md"' C:/Study/shared-skills/.claude/skills/package-offline-kit/include.json`
Expected: `1`

Run: `python -I -c "import json; json.load(open(r'C:/Study/shared-skills/.claude/skills/package-offline-kit/include.json', encoding='utf-8')); print('ok')"`
Expected: `ok`

Run: `grep -c -F '"version": "1.46.8"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`
Expected: 两个文件各 `1`

Run: `grep -c -F '"version": "1.46.7"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`
Expected: 两个文件各 `0`

---

### Task 7: 全文核对与仓库校验

**Files:**
- Verify: `C:/Study/shared-skills/plugin/agents/criteria-checker.md`
- Verify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
- Verify: `C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
- Verify: `C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
- Verify: `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
- Verify: `C:/Study/shared-skills/.claude/skills/package-offline-kit/include.json`
- Verify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Verify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 1–6 的改动结果。
- Produces: 阶段 3 完成判据所需的核对结果。

- [ ] **Step 1: 核对旧入口与旧判据表述消失**

Run: `grep -rn '设计类决策票\|只取问题清单' C:/Study/shared-skills/plugin/skills/`
Expected: 无输出

Run: `grep -rn '把四门技能的判据作额外输入\|修完逐条重问意见\|整条交给 builder check 作为额外输入' C:/Study/shared-skills/plugin/skills/`
Expected: 无输出

Run: `grep -rn 'builder check' C:/Study/shared-skills/plugin/skills/ | wc -l`
Expected: `9`（改后实际行号：`coding-workflow` 第 73、165、169、190、196 行；`architecture-design` 第 34 行；`high-level-design` 第 34 行；`detailed-design` 第 22、34 行）

- [ ] **Step 2: 确认改动范围**

Run: `git -C C:/Study/shared-skills status --short`
Expected: 修改的 7 个已跟踪文件（`.claude/skills/package-offline-kit/include.json`、`.claude-plugin/marketplace.json`、`plugin/.claude-plugin/plugin.json`、`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`）与新建的 `plugin/agents/criteria-checker.md`（`??`）以及 `.scratch/`；不含 `evals/`、`language-idioms` 或其它技能文件

- [ ] **Step 3: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`
Expected: 没有坏链，0 条占位符

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/architecture-design`
Expected: 没有坏链，0 条占位符

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/high-level-design`
Expected: 没有坏链，0 条占位符

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/detailed-design`
Expected: 没有坏链，0 条占位符

- [ ] **Step 4: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`
Expected: 全部通过，输出里没有 `FAIL`

- [ ] **Step 5: 报告结果**

在对话里报告 Task 1–7 的核对结果（哪些检查通过、改了哪几处）；阶段 3 完成后再更新 `plan.md` 的阶段 3 完成记录。
