# 阶段 3 设计：设计审核与 builder check 技术检查改进

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；非功能：[nonfunctional-requirements.md](../nonfunctional-requirements.md)（`ready`）。

## Intent and the why

按 `.scratch/builder-check-review` 地图 6 张票的 `## Answer`，把设计审核与 builder check 技术检查的改进落到 shared-skills 的技能文本与插件 agent 定义：

- 阶段 1、2 的技术检查改用新增的插件自定义 agent `criteria-checker`（按本层 `criteria.md` 与对应语言判据全量核对，可反复 `SendMessage` 复检直到回 `判据核对通过`）。
- 阶段 3 的 builder check 照 `superpowers:brainstorming` 原文，15 条详细层判据交 `criteria-checker` 核对；三份设计技能删除「只取问题清单（设计类决策票）」入口。
- `include.json` 加入新 agent 路径；两处版本号抬位。

不改测评、不改第三方 skill（只引用，不重复、不覆盖、不修改其规则），不写 `model` 参数规则。

## Goals, non-goals, anti-goals

**Goals**

- 新增 `plugin/agents/criteria-checker.md`（frontmatter + 正文，见「逐处改动」第 1 节）。
- `plugin/skills/coding-workflow/SKILL.md`：改流程图第 59、67 行，第 165 行、第 167 行、第 188 行。
- `plugin/skills/architecture-design/SKILL.md` 与 `plugin/skills/high-level-design/SKILL.md`：改第 26、36、39 行；删「只取问题清单（设计类决策票）」入口 5 处（第 3、8、16、22、37 行）；第 34 行「两个入口。」改「一个入口。」。
- `plugin/skills/detailed-design/SKILL.md`：改第 26、36、39 行；删入口 5 处（第 3、8、16、22、37 行）；第 34 行改「一个入口。」。
- `.claude/skills/package-offline-kit/include.json`：加 `plugin/agents/criteria-checker.md`。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`：版本号 1.46.7 → 1.46.8，两处一致。
- `language-idioms` 判据原文与 `evals/` 不动。

**设计范围**（判据 1）

本次设计的是 shared-skills 仓库里 4 份 `SKILL.md` 的文字改动（`coding-workflow`、`architecture-design`、`high-level-design`、`detailed-design`）、新增一个插件 agent 的 Markdown 定义文件 `plugin/agents/criteria-checker.md`、离线包 include 清单与版本号。`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有场景与步骤可对应；这是文档改动，没有代码模块、接口与数据结构。

**Non-goals**

- 不改 `evals/`（含已知冲突测试项）、六份测评方案与 `numbering.json`；不建测评阶段、不跑测。
- 不改第三方 `superpowers`、`mattpocock-skills` 缓存与上游源码；不重复、不覆盖、不修改第三方规则。
- 不改 `plugin/skills/language-idioms/SKILL.md` 与 `references/erlang.md` 原文；不新增语言判据文件。
- 不改 `coding-workflow` 其它段落、`coding-workflow/references/plan.md`、`docs/`、`checks/`、`GLOSSARY.md` 与其它技能。
- 不写 `model` 参数规则（阶段 3 builder check 继续省略 `model`）；不改 `effort`。
- 不做落地后的新旧规则对照试跑；不做 `skill-judge` 复查。

**Anti-goals**

- 把 15 条判据塞回 builder check 子代理，或给 builder check 另定 prompt、材料包、工具边界、返回格式、`model` 参数（改了或重复了 `superpowers:brainstorming` 的规则）。
- 在 `criteria-checker.md` 里写死 Erlang 34 条、条目名、条数，或写死架构层、高层、14 条、第 13 条编号。
- 在自有技能里复制 `brainstorming` 的 `builder-check-prompt.md` 模板或重抄它的三档、三堆等规则。
- 造「判据核对子代理」这类中文术语别名，或用新词替换「技术检查」。
- 改 `evals/`、`language-idioms` 原文或任何未列文件。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 都是「本层不适用」的 `Status: frozen` 结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接；本设计不修改全局设计文档。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 是 `ready` 的不适用结论文档，五类约束均无适用条目，无需应对。
- 第三方 skill 只引用：`coding-workflow`、三份设计技能与 `criteria-checker.md` 不重抄 `superpowers:brainstorming` 的规则，需要时写「照 `superpowers:brainstorming` 的 builder check 原文」。
- 口径：执行者一律写 `criteria-checker`（agent 名），不造中文别名；步骤统称沿用「技术检查」。
- 判据 14（只写意图，模式写代价）：文中不出现模式名或设计手法名。
- 判据 15（层级分界）：不补需求、不改全局设计、不写别层内容、不写函数体与测试代码。
- 行号：以下行号均指当前工作区改动前的文件。

## Approaches

**做法 A（采用）**：照 6 张票的 `## Answer`，在现有文件上逐处改文本并新增 `criteria-checker.md`。`coding-workflow` 第 165 行按阶段写执行者（阶段 1、2：`criteria-checker`；开发阶段：`brainstorming` builder check + `criteria-checker`），分拣与复检写在同一处。

**做法 B（不采用）**：新建独立的审核技能或脚本生成。地图 6 票已定纯插件自定义 agent（票 06 第 2 条），不另建 skill。

**做法 C（不采用）**：在 `coding-workflow` 中重抄 `brainstorming` 的 builder check 规则或另写一套 prompt。违反「第三方 skill 只引用，不重复、不覆盖、不修改」。

**落点**：仓库工作区。本阶段只产出设计文档与实施计划在 `.scratch/builder-check-review/stages/` 下。

## The parts of the how they decided, as they decided them

**接口**

不适用。判据 3（公开接口清单）、判据 4（输入输出契约）、判据 5（错误表达）、判据 6（并发安全）、判据 7（接口宽度）不适用：本次改的是技能文本与 Markdown 定义文件，没有代码接口、公开符号或跨模块调用。

**数据结构与状态**

不适用。判据 8（数据结构）、判据 9（状态与转换）不适用：没有编程语言的数据结构与状态机，`Status` 字段的取值规则不改。

**处理逻辑与错误**

判据 10（算法与判断顺序）——实施顺序：

1. 新增 `plugin/agents/criteria-checker.md`（「逐处改动」第 1 节）。
2. 改 `plugin/skills/coding-workflow/SKILL.md` 第 59、67、165、167、188 行（第 2–5 节）。
3. 改 `plugin/skills/architecture-design/SKILL.md`（第 6 节）。
4. 改 `plugin/skills/high-level-design/SKILL.md`（第 7 节）。
5. 改 `plugin/skills/detailed-design/SKILL.md`（第 8 节）。
6. 改 `.claude/skills/package-offline-kit/include.json`（第 9 节）。
7. 改 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号（第 10 节）。
8. 核对与校验：
   - `grep -rn '只取问题清单\|设计类决策票\|修完逐条重问意见\|请逐条重问' plugin/skills/` 应无命中（三份设计技能与 `coding-workflow`）；
   - `grep -rn 'builder check' plugin/skills/` 核对：不再有「把四门技能的判据作额外输入」「把 `references/criteria.md` 的 14/15 条整条交给 builder check 作为额外输入」这类表述；三份设计技能第 39 行保留的导出说明句「若需把判据交给 builder check 或外部检查作额外输入，按条目名整条原样给出、不改格式、不删减」是预期保留的，不算遗漏；
   - `bash checks/verify.sh` 通过；
   - `git diff --stat` 只含上列文件（外加本阶段设计文档与实施计划）。

判据 11（错误处理）不适用：没有运行时错误、重试与状态；改完以搜索与检查脚本核对。

**抽象**

判据 12（模块内部抽象）不适用：没有代码抽象、扩展点、配置项。

## 逐处改动

### 1. 新增 `plugin/agents/criteria-checker.md`

全文如下：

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

### 2. `plugin/skills/coding-workflow/SKILL.md` 第 59、67 行（流程图）

原（两行相同）：

```text
   │             → builder check → 用户批准 → Status: frozen
```

改为（两处都改）：

```text
   │             → criteria-checker → 用户批准 → Status: frozen
```

第 73 行流程图（开发阶段的 `→ builder check → 用户批准`）不动。

### 3. `plugin/skills/coding-workflow/SKILL.md` 第 165 行（各阶段通用规则第 1 条）

原：

```text
1. 技术检查：借用 `superpowers:brainstorming` 的 builder check 步骤，派一个子代理，按该技能的说明做检查；把四门技能的判据作额外输入——`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design` 按当前阶段给本层判据，`shared-skills:language-idioms` 给语言判据；不新增流程节点，不新增审查技能（技术检查用 brainstorming 自带的 builder check，不另设环节或技能）。问题按意见的意图修：修完的标准是缺陷不再存在、判据要求的性质成立；意见要定的事项本轮定掉；修完逐条重问意见、逐处核对改动牵动的地方；不另存审查报告，不建 `reviews/` 目录。
```

改为：

```text
1. 技术检查：阶段 1、2 派 `criteria-checker`（`subagent_type: "shared-skills:criteria-checker"`；不传 `model` 参数，只有用户当次明确指定别的模型时才在 `Agent` 调用里显式传 `model`）：派单消息给出被审文档、本层 `criteria.md`、依据文档的绝对路径与代码根目录（可选，给了才查）；依据文档：架构为 `requirements.md`、`nonfunctional-requirements.md`，高层为 `requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`；目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时，把该文件路径随本层 `criteria.md` 一并给出。阶段 3（开发阶段）先照 `superpowers:brainstorming` 的 builder check 原文做检查，再按同样的方式把 15 条详细层判据（及目标语言对应的 `language-idioms` 判据文件）交 `criteria-checker` 核对：给出被审设计文档、`detailed-design` 的 `criteria.md`、依据文档（`architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md`）的路径与代码根目录。不新增流程节点，不新增审查 skill：阶段 1、2 技术检查用 `criteria-checker`，开发阶段用 brainstorming builder check。
   - `criteria-checker` 回不符合项时，主模型逐条核实、不盲改：确属违反判据的按「改法要点」或等价改法改；经核实属误报或越层的意见不改，向用户交代时写明不采纳及依据；能按判据和依据定的事项本轮定掉。每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。`判据核对通过` 是技术检查通过的判定依据。
   - 不另存审查报告，不建 `reviews/` 目录。
```

### 4. `plugin/skills/coding-workflow/SKILL.md` 第 167 行（各阶段通用规则第 3 条，节选）

原句含：「不跑开发阶段的设计流程与实施计划流程、不派 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行。」

改为：「不跑开发阶段的设计流程与实施计划流程、不派 `criteria-checker` 或 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行。」

### 5. `plugin/skills/coding-workflow/SKILL.md` 第 188 行（开发第 2 条，节选）

原句末尾：「……判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。开发阶段一律按完整 Written Design 写并做 builder check，不适用原文的「小改动短设计、不做 builder check」例外；阶段 1、2 的全局设计文档不套这个结构。」

改为：「……判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。开发阶段的设计文档照 `superpowers:brainstorming` 原文的规模分档与 Written Design 写，并做 builder check；阶段 1、2 的全局设计文档不套这个结构。」

### 6. `plugin/skills/architecture-design/SKILL.md`

| 行 | 原 | 改为 |
|:---|:---|:---|
| 3 | `description: 当要定系统边界、模块划分、依赖方向、变化范围或技术与部署约束时使用；设计类决策票需要架构层问题清单时也用。` | `description: 当要定系统边界、模块划分、依赖方向、变化范围或技术与部署约束时使用。` |
| 8 | `要做架构设计时；设计类决策票需要架构层问题清单时；照已有草稿按判据做检查、把已经答好的内容按模板整理成正文时。` | `要做架构设计时；照已有草稿按判据做检查、把已经答好的内容按模板整理成正文时。` |
| 16 | `设计类决策票只取问题清单时不检查前置：这种调用发生在 wayfinder 阶段，那时两份需求文档通常还不存在。` | 删整行（连同多余空行） |
| 22 | `只取问题清单时不产出文档。` | 删整行（连同多余空行） |
| 26 | `完整架构设计经 builder check 与用户批准、`Status` 走到 `frozen` 后的下一步由宿主流程规定。` | `完整架构设计经 `criteria-checker` 检查与用户批准、`Status` 走到 `frozen` 后的下一步由宿主流程规定。` |
| 34 | `两个入口。` | `一个入口。` |
| 36 | 含 `；判据整条交给 builder check（见下）。` | 把该句改为 `；判据交 `criteria-checker` 核对（见下）。`，该行其余文字不变 |
| 37 | `- **只取问题清单（设计类决策票）**：只读 [references/criteria.md](references/criteria.md)，列出 14 条的「要回答」；不检查前置、不读模板、不写文档。` | 删整条 |
| 39 | `builder check 指宿主流程规定的技术检查步骤。判据怎么交给 builder check：把 `references/criteria.md` 的 14 条整条交给 builder check 作为额外输入，按条目名引用，不另行整理成别的格式。builder check 自带的判据是「能不能照着做」，这 14 条补上「是否符合架构判据」。` | `完整设计时派 `criteria-checker` 核对判据：用 `Agent` 工具，`subagent_type: "shared-skills:criteria-checker"`，不传 `model` 参数（只有用户当次明确指定别的模型时才显式传 `model`）；派单消息给出被审文档 `architecture-design.md`、`references/criteria.md`、依据文档 `requirements.md` 与 `nonfunctional-requirements.md` 的绝对路径，以及代码根目录（可选，给了才查）；目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时一并给出该文件路径。`criteria-checker` 回不符合项时，逐条核实、不盲改：确属违反判据的按「改法要点」或等价改法改；经核实属误报或越层的意见不改，向用户交代时写明不采纳及依据；能按判据和依据定的事项本轮定掉。每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。`判据核对通过` 是技术检查通过的判定依据。若需把判据交给 builder check 或外部检查作额外输入，按条目名整条原样给出、不改格式、不删减。` |

### 7. `plugin/skills/high-level-design/SKILL.md`

| 行 | 原 | 改为 |
|:---|:---|:---|
| 3 | `description: 当要定跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界时使用；设计类决策票需要高层问题清单时也用。` | `description: 当要定跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界时使用。` |
| 8 | `要做高层设计时；设计类决策票需要高层问题清单时；照已有草稿按判据做检查、把已经答好的内容按模板整理成正文时。` | `要做高层设计时；照已有草稿按判据做检查、把已经答好的内容按模板整理成正文时。` |
| 16 | `设计类决策票只取问题清单时不检查前置：这种调用发生在 wayfinder 阶段，那时三份文档通常还不存在。` | 删整行（连同多余空行） |
| 22 | `只取问题清单时不产出文档。` | 删整行（连同多余空行） |
| 26 | `完整高层设计经 builder check 与用户批准、`Status` 走到 `frozen` 后的下一步由宿主流程规定。` | `完整高层设计经 `criteria-checker` 检查与用户批准、`Status` 走到 `frozen` 后的下一步由宿主流程规定。` |
| 34 | `两个入口。` | `一个入口。` |
| 36 | 含 `；判据整条交给 builder check（见下）。` | 把该句改为 `；判据交 `criteria-checker` 核对（见下）。`，该行其余文字不变 |
| 37 | `- **只取问题清单（设计类决策票）**：只读 [references/criteria.md](references/criteria.md)，列出 14 条的「要回答」；不检查前置、不读模板、不写文档。` | 删整条 |
| 39 | `builder check 指宿主流程规定的技术检查步骤。判据怎么交给 builder check：把 `references/criteria.md` 的 14 条整条交给 builder check 作为额外输入，按条目名引用，不另行整理成别的格式。builder check 自带的判据是「能不能照着做」，这 14 条补上「是否符合高层判据」。` | `完整设计时派 `criteria-checker` 核对判据：用 `Agent` 工具，`subagent_type: "shared-skills:criteria-checker"`，不传 `model` 参数（只有用户当次明确指定别的模型时才显式传 `model`）；派单消息给出被审文档 `high-level-design.md`、`references/criteria.md`、依据文档 `requirements.md`、`nonfunctional-requirements.md` 与 `architecture-design.md` 的绝对路径，以及代码根目录（可选，给了才查）；目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时一并给出该文件路径。`criteria-checker` 回不符合项时，逐条核实、不盲改：确属违反判据的按「改法要点」或等价改法改；经核实属误报或越层的意见不改，向用户交代时写明不采纳及依据；能按判据和依据定的事项本轮定掉。每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。`判据核对通过` 是技术检查通过的判定依据。若需把判据交给 builder check 或外部检查作额外输入，按条目名整条原样给出、不改格式、不删减。` |

### 8. `plugin/skills/detailed-design/SKILL.md`

| 行 | 原 | 改为 |
|:---|:---|:---|
| 3 | `description: 当要定某个模块的接口输入输出、数据结构、状态转换、算法与判断顺序、错误处理时使用；设计类决策票需要详细层问题清单时也用。` | `description: 当要定某个模块的接口输入输出、数据结构、状态转换、算法与判断顺序、错误处理时使用。` |
| 8 | `要做功能切片的详细设计时；设计类决策票需要详细层问题清单时；照已有草稿按判据做检查时。` | `要做功能切片的详细设计时；照已有草稿按判据做检查时。` |
| 16 | `设计类决策票只取问题清单时不检查前置：这种调用发生在 wayfinder 阶段，那时需求文档和全局设计文档通常还不存在。` | 删整行（连同多余空行） |
| 22 | `只取问题清单时不产出文档。` | 删整行（连同多余空行） |
| 26 | `设计文档经 builder check 与用户核对、获批后，由 `superpowers:writing-plans` 写阶段实施计划。发现要改架构或高层设计时，先回对应阶段改全局文档、重新检查并冻结，再回来更新本设计。` | `设计文档经 builder check、`criteria-checker` 检查与用户核对、获批后，由 `superpowers:writing-plans` 写阶段实施计划。发现要改架构或高层设计时，先回对应阶段改全局文档、重新检查并冻结，再回来更新本设计。` |
| 34 | `两个入口。` | `一个入口。` |
| 36 | 含 `；判据整条交给 builder check（见下）。` | 把该句改为 `；判据交 `criteria-checker` 核对（见下）。`，该行其余文字不变 |
| 37 | `- **只取问题清单（设计类决策票）**：只读 [references/criteria.md](references/criteria.md)，列出 15 条的「要回答」；不检查前置、不写文档。` | 删整条 |
| 39 | `builder check 指 `superpowers:brainstorming` 的那一步。判据怎么交给 builder check：把 `references/criteria.md` 的 15 条整条交给 builder check 作为额外输入，按条目名引用，不另行整理成别的格式；一并给出判据要核对的文档的路径——`architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md`，builder check 只读它们核对，不修改它们。builder check 自带的判据是「能不能照着做」，这 15 条补上「是否符合详细层判据」。` | `完整设计时派 `criteria-checker` 核对判据：用 `Agent` 工具，`subagent_type: "shared-skills:criteria-checker"`，不传 `model` 参数（只有用户当次明确指定别的模型时才显式传 `model`）；派单消息给出被审文档 `stages/stage-design-N.md`、`references/criteria.md`、依据文档 `architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md` 的绝对路径，以及代码根目录（可选，给了才查）；目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时一并给出该文件路径。`criteria-checker` 回不符合项时，逐条核实、不盲改：确属违反判据的按「改法要点」或等价改法改；经核实属误报或越层的意见不改，向用户交代时写明不采纳及依据；能按判据和依据定的事项本轮定掉。每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。`判据核对通过` 是技术检查通过的判定依据。若需把判据交给 builder check 或外部检查作额外输入，按条目名整条原样给出、不改格式、不删减。` |

### 9. `.claude/skills/package-offline-kit/include.json`

原：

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

### 10. 版本号

- `plugin/.claude-plugin/plugin.json`：`"version": "1.46.7"` → `"version": "1.46.8"`。
- `.claude-plugin/marketplace.json`：`"version": "1.46.7"` → `"version": "1.46.8"`。

两处一致，抬最后一位（新增插件级 agent 不在 `CLAUDE.md` 明列的三项新增功能内，按「判不准抬最后」）。

## What's left to the builder

- 逐处照「逐处改动」的引文与替换文本改，保持原文件的全角 / 半角标点与缩进；新增文件照第 1 节全文写入。
- 改完做实施顺序第 8 步的核对与校验：grep 无遗漏、`bash checks/verify.sh` 通过、`git diff --stat` 只含上列文件（外加本阶段设计文档与实施计划）。
- 不改其它文件；不建测评阶段、不跑测；不做 `skill-judge` 复查。
