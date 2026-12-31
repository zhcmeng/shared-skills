# 实施子阶段 3-2 设计：移除 language-idioms 调用与旧顶替规则并统一语言判据来源

> 所在目录：`C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/stages/`。
> 依赖的全局设计：`C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/architecture-design.md` 的 `## 适用性`（本层不适用，`Status: frozen`）、`C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/high-level-design.md` 的 `## 适用性`（本层不适用，`Status: frozen`，无高层子文档）。
> 需求与非功能：`C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/requirements.md`（`Status: ready`）、`C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/nonfunctional-requirements.md`（`Status: ready`，整份不适用）。
> 前序已批准定稿（实施子阶段 `3-1` 已批准并已实现）：
> - `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/stages/stage-design-3-1.md` 的 `## The parts of the how they decided, as they decided them`（其中 A1、A2 条文）与 `## Constraints`（版本号归 `3-2` 抬的约定）；
> - `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md` 的 `### 补充技能清单`（`3-1` 已写入的正式规则小节）；
> - `C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md` 的 `## 写法说明`（`3-1` 已写入的 `补充技能清单` 字段写法条目）。
> 精确引用定稿清单（格式「`<文档路径>` 的 `<小节标题 / 条目名>`」，下列文件全部在本次派 `criteria-checker` 的依据文档清单中传入）：
> - `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/requirements.md` 的 `## 范围内`（「移除 `language-idioms` 调用与顶替规则」「保留语言判据引用格式」「`language-idioms` 技能包保留但去除顶替描述」「术语表同步」「版本号」条目）与 `## 改动项与改动边界`（`criteria-checker-dispatch.md`、`criteria-checker.md`、三个设计技能、`criteria.md`、`language-idioms/SKILL.md`、`GLOSSARY.md`、版本号文件各行，以及 `coding-workflow/SKILL.md` 行中归 `3-2` 的部分）、`## 正常结果`（「需要语言判据且清单有编码规范类 skill」「需要语言判据但清单无编码规范类 skill」两行）；
> - `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/nonfunctional-requirements.md` 的 `## Status`（`ready`，整份不适用）；
> - `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/architecture-design.md` 的 `## 适用性`、`C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/high-level-design.md` 的 `## 适用性`；
> - `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/plan.md` 的 `## 阶段`（实施子阶段 `3-2` 内层小节）；
> - `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/stages/stage-design-3-1.md` 的 `## The parts of the how they decided, as they decided them`。

## Intent and the why

上一轮 `language-spec-priority` 给 `coding-workflow` 加了一条独立的「语言判据来源」规则：需要语言判据时由模型自己判断当前可用技能里有没有「编码规范类技能」，有就整体用它顶替，没有就调用 `shared-skills:language-idioms` 保底；这条规则散落在 `coding-workflow` 流程图、第 5 节开头、通用规则第 5 条、开发第 1 条、技术检查派单文件、三个设计技能分界与判据总则里。

用户已决定废掉这条独立通道：不再调用 `language-idioms`、不再保留「编码规范类技能顶替、`language-idioms` 保底」规则，语言判据所需的编码规范统一由 `3-1` 已落地的「补充技能清单」（经用户确认写入 `plan.md`）承载；清单里确认了编码规范类 skill 就用它作语言判据来源，没有就不指定外部语言判据来源。`language-idioms` 技能包本身保留供用户单独调用，只去掉它正文中配合旧顶替规则的自我限制句。同时更新术语表与插件版本号到 `1.46.21`。

## Goals, non-goals, anti-goals

**Goals**

- `plugin/skills/coding-workflow/SKILL.md` 中 `language-idioms` 字样清零：删除流程图三处语言判据括号整行（`SKILL.md` 中不再有任何 `按需读语言判据`），第 5 节引言段「六门」改「五门」并删去 `language-idioms` 及保底尾句，通用规则第 5 条改为从本阶段补充技能清单取编码规范类 skill 作语言判据来源，开发第 1 条语言判据括号改为指向通用规则第 5 条。
- `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 删除第 11 行整条（随派单给编码规范类技能或 `language-idioms` 文件的分支）。
- `plugin/agents/criteria-checker.md` 第 63、67 行去掉 `language-idioms` 专名，保留通用外部规范条目格式表述。
- 三个设计技能 `SKILL.md`（含 `architecture-design` description）语言判据归属改为「当前已选定的编码规范类技能（无则不指定外部来源）」，不写死 `plan.md` 路径；`plugin/skills/detailed-design/references/criteria.md` 总则第 7 行同步改为该来源，判据 5、6、15 正文不改。
- `plugin/skills/language-idioms/SKILL.md` 只删 description 与第 20 行首句两处顶替/保底文字，其余不动。
- `GLOSSARY.md` 新增「补充技能清单」词条、更新「编码规范类技能」「语言判据」词条；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号同步改为 `1.46.21`。

**设计范围**

- 模块名（多个全部列出）：`coding-workflow`（含其 `references/`）、`architecture-design`、`high-level-design`、`detailed-design`（`SKILL.md` 与 `references/criteria.md`）、`language-idioms` 五个技能包；agent 提示词 `criteria-checker`；仓库根术语表 `GLOSSARY.md` 与插件版本文件（版本文件随插件打包，模块归属为 `coding-workflow` 交付配置的一部分）。本设计不改系统模块边界或依赖方向，上述「模块名」按判据 1 高层不适用分支指改动落到的技能/提示词文件单元。
- 处理范围：精确引用 `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/requirements.md` 的 `## 范围内` 中「移除 `language-idioms` 调用与顶替规则」「保留语言判据引用格式」「`language-idioms` 技能包保留但去除顶替描述」「术语表同步」「版本号」五项与 `## 改动项与改动边界` 中除 `references/plan.md` 外的各文件行（其中 `coding-workflow/SKILL.md` 仅流程图三处括号、「六门」句、通用规则第 5 条、开发第 1 条四处），在计划上对应 `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/plan.md` 的 `## 阶段` 中实施子阶段 `3-2` 小节。
- 高层设计状态：高层设计不适用，且已冻结在总文档 `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/high-level-design.md` 的 `## 适用性`（`Status: frozen`，「本层不适用」）；`architecture-design.md` 同为 `frozen` 不适用。无场景步骤编号，无高层子文档。
- 本份改动的输入：前序已批准 `3-1` 定稿（`C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/stages/stage-design-3-1.md` 的 `## The parts of the how they decided, as they decided them` 与落地后的 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md` 的 `### 补充技能清单` 小节所定义的清单字段与小节名）、`requirements.md` 上述条目、11 个目标文件的现行原文。输出：改后的 11 个目标文件文本——`coding-workflow` 内语言判据来源为本阶段补充技能清单中用户确认的编码规范类 skill（无则不指定外部来源），`language-idioms` 不再被流程调用，版本号一致为 `1.46.21`，`evals/` 不动。输入与输出与 `requirements.md` 的 `## 正常结果` 两行语言判据结果描述一致。

**Non-goals**

- 不改动实施子阶段 `3-1` 已写入的 `### 补充技能清单` 小节条文、第 4 节 A1 字段子串与 `references/plan.md` 内容（本份只在通用规则第 5 条文字中引用小节名「补充技能清单」，不编辑该小节）。
- 不删除 `plugin/skills/language-idioms/` 目录、`references/erlang.md` 或其它判据文件，不改 `language-idioms/SKILL.md` 第 20 行后半段「引用条目写 `language-idioms <条目名>`」的自身用法句，不改 `evals/language-idioms/`。
- 不改 `shared-skills:skill-judge` 判据与 `skill-judge-dispatch.md`，不改 `criteria-checker` 的工具列表（不加 `Skill`）、报告格式框架或两种判据文件形制识别规则，不给 `criteria-checker` 新增核对语言规范文件的任务。
- 不改 `architecture-design`、`high-level-design` 的判据文件（`references/criteria.md`）与模板文件；不改 `detailed-design` 判据 5、6、15 的正文（它们不含 `language-idioms`，来源由总则第 7 行统一定义）；不新增或改变判据 5、6、15 对错误表达、并发安全、层级分界的合格标准与引用格式。
- 不改 `evals/` 下任何文件（测评选择「不进行」）；不给补充技能清单增加 hook、脚本核查或工具调用强制要求。

**Anti-goals**

- 只删 `language-idioms` 调用却在三个设计技能或判据总则里留下「模型自行判断当前可用技能里有没有编码规范类技能来顶替」的旧口径，形成两套来源规则。
- 把 `language-idioms` 整包删除或删掉它的 `references/erlang.md`，使用户以后手动调用它时失去判据。
- 在三个设计技能或 `criteria.md` 里写死 `plan.md` 路径，导致脱离 `coding-workflow` 单独调用这些设计技能时出现不存在的文件路径。
- 删掉通用规则第 5 条或改其编号导致「各阶段通用规则」第 5 条与架构第 8 条、开发第 9 条、高层第 5 条的原条号引用断裂。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 均为 `Status: frozen` 的不适用结论文档（`C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/architecture-design.md` 的 `## 适用性` 与 `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/high-level-design.md` 的 `## 适用性`），无模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态约束要承接，也不改这两份文件。仓库级约束（根 `CLAUDE.md` 与用户全局规则）：改动只在 `plugin/` 下既有正式文件与根 `GLOSSARY.md`、仓库根 `.claude-plugin/marketplace.json` 内进行，不放测试或临时文件进 `plugin/`；`plugin.json` 与 `marketplace.json` 版本号同步抬最后一位；正文中文、不加 AI 署名、不使用非 BMP 字符（emoji 及 U+FE0F 均不用）；文件改动用 Edit 工具。
- **非功能约束的详细层应对**（判据 13）：无适用约束。依据：`nonfunctional-requirements.md` 为 `Status: ready` 的整份不适用结论文档（`C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/nonfunctional-requirements.md` 的 `## Status` 及其正文）。
- 判据 14（只写意图，模式写代价）：本设计不引入设计模式名或设计手法名。
- 判据 15（层级分界）：不补需求、不改全局设计结论、不修改高层或架构文档、不写代码函数体和测试代码；语言判据只写引用来源与引用格式（`<技能名> <条目名或小节名>`），不在设计文档里自造编程语言规则。
- 语言判据：本份改的是规则文字中对语言判据「来源」的定义，本身不涉及某门编程语言的具体错误码写法或并发原语，无具体语言判据条目要引用。
- 前序接口承接（精确引用）：本设计使用的清单规则与字段名精确引用 `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/stages/stage-design-3-1.md` 的 `## The parts of the how they decided, as they decided them`（A1、A2 已定稿）以及落地文件 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md` 的 `### 补充技能清单`、`C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md` 的 `## 写法说明`。本设计只引用这些已定稿接口，不修改它们，与本份通用规则第 5 条、开发第 1 条改后文字一致（都引用同一个补充技能清单及其中确认的编码规范类 skill）。
- 行号基准：下文所引行号指 `3-1` 完成后的当前文件行号（`plugin/skills/coding-workflow/SKILL.md` 原第 50、58、72、161 行不变，原第 180 行通用规则第 5 条现为第 189 行，原第 207 行开发第 1 条子项现为第 216 行，实施时一律以给出的精确原文子串匹配为准）。

## Approaches

- **方案 A（已选，用户拍定）：通用规则第 5 条原位改为指向本阶段补充技能清单中的编码规范类 skill；三个设计技能与 `criteria.md` 只写「当前已选定的编码规范类 skill」中性口径；保留 `language-idioms` 技能包但删其顶替句。**
  - 好处：`coding-workflow` 内语言判据入口与 `3-1` 补充技能清单完全合一（单一来源），而设计技能与判据文件本身不写死 `plan.md`，脱离 `coding-workflow` 单独调用 `detailed-design` 等技能时同样读得通；第 5 条条号与「语言判据依据」标题保留，架构第 8 条、开发第 9 条、高层第 5 条引用零改动；判据 5、6、15 正文本来不含 `language-idioms`，不动即可经第 7 行新定义保持一致。
  - 用户来源：wayfinder Q7 用户明确指示「移除掉 `language-idioms` 的调用和已有的顶替规则，统一用新需求，因为新需求涵盖了现有的」。
- **方案 B（不取）：保留通用规则第 5 条旧规则不动，让语言判据走旧通道、补充技能清单走新通道。**
  - 不取理由：这是用户在 Q7 明确否决的两套并存做法，模型会继续走旧的「自行判断 + 读 `language-idioms`」而绕开用户确认的清单。
- **方案 C（不取）：连 `plugin/skills/language-idioms/` 整个目录和它的判据文件一起删除。**
  - 不取理由：用户原话是「移除掉 `language-idioms` 的调用和已有的顶替规则」，共识明确保留技能包供单独调用；删包超出需求范围。

## The parts of the how they decided, as they decided them

**接口**

无（判据 3、4、5、6、7）。本份只改 Markdown 规则条文、判据总则来源说明与 JSON 版本号字段值，不新增或改动任何代码公开接口签名、参数、返回值或错误码，不涉及接口语言判据写法与并发原语（判据 5、6 在本份设计文档自身不写代码接口），不新增或改签名的公开函数（判据 7）。设计文档涉及的语言判据引用格式在下方改后条文中固定为 `<技能名> <条目名或小节名>`，与 `requirements.md`「保留语言判据引用格式」一致。

**数据结构与状态**

- 判据 8（数据结构）无：不新增或改动代码数据结构或模块运行状态结构。两个 JSON 版本号文件只把既有字符串字段 `"version"` 的值从 `"1.46.20"` 改为 `"1.46.21"`（JSON 序列化格式、字段名、缩进与其余字段均不变），不新增字段。
- 判据 9（状态与转换）无：本份不新增或改动运行时状态、状态迁移或相关事件；`architecture-design.md`、`high-level-design.md` 的 `Status: frozen` 保持不动，`requirements.md` 与 `nonfunctional-requirements.md` 的 `Status: ready` 保持不动。

**处理逻辑与错误**

- 判据 10（算法与判断顺序）：本份不新增或改动代码处理函数的步骤、分支或循环。规则运行时的语言判据取用顺序由下方 A3（通用规则第 5 条改后文）与 G1（`criteria.md` 第 7 行改后文）明确，顺序为：
  1. 在需要语言判据的决定处先判断本阶段 `plan.md` 补充技能清单中是否有用户确认的编码规范类 skill：有则从这些已确认者中选适用者（可一个或多个）作为语言判据来源；无（0 个）时不指定外部语言判据来源、不查找 `language-idioms`，判据 5、6 中「用到语言判据的条目时」的引用要求不触发。
  2. 使用清单内编码规范类 skill 时先读该技能规范原文（不凭记忆），在用到条目的设计决定处或实施计划 `Global Constraints` 对应行写 `<技能名> <条目名或小节名>`（无条目名时写小节标题），不新增字段。
- 判据 11（错误处理）：无（本份只改规则文本与版本字符串，无代码异常路径；若清单中确认的编码规范类 skill 文件不可读，沿用 `coding-workflow` 总则既有的「技能不可用时直说原因并停止」行为，该总则本份不改）。

**抽象**

无（判据 12）。本份不新增或改动代码接口、回调、类型参数或供外部代码使用的配置项，无扩展点抽象需登记。

### 逐处改动 A：`plugin/skills/coding-workflow/SKILL.md`

只改 A1–A4 四处（均不在 `3-1` 改动的小节与字段句内）；改后本文件内 `language-idioms` 字样计数必须为 0。

#### A1. 删除流程图三处「按需读语言判据」括号整行

用 Edit 分以下 3 次执行（每次删 1 处，以精确块匹配，不依赖行号；每次 `old_string` 由「上一行原文 + 换行 + 括号行」组成，`new_string` 为「上一行原文」，从而连同括号行尾换行一起删除、不留空行）：

A1-a（第 49–50 行处）：
- `old_string`：
  ```text
     │     适用：当前会话读 shared-skills:architecture-design 的模板与判据
     │             （按需读语言判据：有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 shared-skills:language-idioms 的条目）
  ```
- `new_string`：
  ```text
     │     适用：当前会话读 shared-skills:architecture-design 的模板与判据
  ```

A1-b（第 57–58 行处）：
- `old_string`：
  ```text
     │     适用：当前会话读 shared-skills:high-level-design 的模板与判据
     │             （按需读语言判据：有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 shared-skills:language-idioms 的条目）
  ```
- `new_string`：
  ```text
     │     适用：当前会话读 shared-skills:high-level-design 的模板与判据
  ```

A1-c（第 71–72 行处）：
- `old_string`：
  ```text
     │       superpowers:brainstorming + shared-skills:detailed-design（通过 Skill 工具发起）
     │       （按需读语言判据：有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 shared-skills:language-idioms 的条目）
  ```
- `new_string`：
  ```text
     │       superpowers:brainstorming + shared-skills:detailed-design（通过 Skill 工具发起）
  ```

#### A2. 第 5 节引言段整行替换（「六门」改「五门」并去 `language-idioms`）

- `old_string`：
  ```text
  六门编码指导技能（`shared-skills:requirements-doc`、`shared-skills:nonfunctional-requirements`、`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design`、`shared-skills:language-idioms`）在需求环节与设计阶段被使用，各自的写法与判据按技能文档执行，不在这里重复；其中 `shared-skills:language-idioms` 只在当前项目没有自己的编码规范类技能时保底，语言判据的来源与引用按「各阶段通用规则」第 5 条。
  ```
- `new_string`：
  ```text
  五门编码指导技能（`shared-skills:requirements-doc`、`shared-skills:nonfunctional-requirements`、`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design`）在需求环节与设计阶段被使用，各自的写法与判据按技能文档执行，不在这里重复。
  ```

#### A3. 各阶段通用规则第 5 条整行替换（保留 `5. 语言判据依据：` 前缀）

- `old_string`：
  ```text
  5. 语言判据依据：需要语言判据时，看当前可用技能里有没有与当前项目或目标语言相关的编码规范类技能（一个或多个，哪些算由当时的模型判断）；有就整体用对方的规范，不再读 `shared-skills:language-idioms`；一个都没有才读 `shared-skills:language-idioms` 保底。引用前读所用的规范，不凭记忆；引用写 `<技能名> <条目名或小节名>`（对方规范没有条目名时写它的条目或小节标题）；设计文档写在依赖该判据的决定处；实施计划写在 `Global Constraints` 对应那一行；两处都不新增字段。
  ```
- `new_string`：
  ```text
  5. 语言判据依据：需要语言判据时，用本阶段补充技能清单中用户确认的编码规范类技能（清单规则见第 5 节「补充技能清单」）；清单中有多个确认的编码规范类技能时按所引条目分别取用，清单中没有编码规范类技能时不指定外部语言判据来源。引用前读所用的规范，不凭记忆；引用写 `<技能名> <条目名或小节名>`（对方规范没有条目名时写它的条目或小节标题）；设计文档写在依赖该判据的决定处；实施计划写在 `Global Constraints` 对应那一行；两处都不新增字段。
  ```

#### A4. 开发第 1 条中语言判据子串替换（第 216 行内子串）

- `old_string`：
  ```text
  按需读语言判据（有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 `shared-skills:language-idioms` 的条目，见「各阶段通用规则」第 5 条）
  ```
- `new_string`：
  ```text
  语言判据来源按「各阶段通用规则」第 5 条（取自本阶段补充技能清单中确认的编码规范类技能）
  ```

### 逐处改动 B：`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`

删除第 11 行整条，保留第 10 行与后面的空行、`## 高层设计文档的派单` 标题。

- `old_string`：
  ```text
  - 核对资料目录可选（代码、skill 等），按被审文档由主模型自行决定给哪些，给了才查。
  - 有与当前项目或目标语言相关的编码规范类技能时，把对方规范文件的路径随本层 `criteria.md` 一并给出；对方的规范文件不是 `criteria-checker` 认的两种判据文件形制（带档位分组的判据文件、总则加编号条目的判据文件）之一时，不把它当判据文件交，改为在派单消息里说明由主模型按该规范核对。没有这类技能时，目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时，把该文件路径随本层 `criteria.md` 一并给出。
  ```
- `new_string`：
  ```text
  - 核对资料目录可选（代码、skill 等），按被审文档由主模型自行决定给哪些，给了才查。
  ```

### 逐处改动 C：`plugin/agents/criteria-checker.md`

#### C1. 第 63 行整行替换

- `old_string`：
  ```text
  - 判据来自编码规范类技能或 `language-idioms` 的条目时写 `判据：<技能名> <条目名或小节名>`（对方规范没有条目名时写小节标题）。
  ```
- `new_string`：
  ```text
  - 判据来自编码规范类技能等外部规范的条目时写 `判据：<技能名> <条目名或小节名>`（没有条目名时写小节标题）。
  ```

#### C2. 第 67 行整行替换

- `old_string`：
  ```text
  禁令：不写核对过程、不复述判据原文、不大段摘抄被审文档原文、不逐条给合格判据写理由、不加合格总结、不列编码规范类技能或 `language-idioms` 判不适用的条目。
  ```
- `new_string`：
  ```text
  禁令：不写核对过程、不复述判据原文、不大段摘抄被审文档原文、不逐条给合格判据写理由、不加合格总结、不列编码规范类技能等外部规范判不适用的条目。
  ```

### 逐处改动 D：三个设计技能的 `SKILL.md`（语言判据归属统一口径）

#### D1. `plugin/skills/architecture-design/SKILL.md` description 子串替换（第 3 行内）

- `old_string`：`不负责语言判据（归编码规范类技能或 language-idioms）`
- `new_string`：`不负责语言判据（归已选定的编码规范类技能）`

#### D2. 三个设计技能分界段共用子串替换（在三个文件各执行一次）

文件：`plugin/skills/architecture-design/SKILL.md`（第 42 行）、`plugin/skills/high-level-design/SKILL.md`（第 42 行）、`plugin/skills/detailed-design/SKILL.md`（第 60 行）——在三个文件里各执行一次相同的子串替换：

- `old_string`：
  ```text
  语言判据归当前项目自己的编码规范类技能（一个都没有才归 `language-idioms`），引用时写
  ```
- `new_string`：
  ```text
  语言判据归当前已选定的编码规范类技能（无已选定的编码规范类技能时不指定外部语言判据来源），用到条目时引用写
  ```

### 逐处改动 E：`plugin/skills/detailed-design/references/criteria.md`

只改第 7 行总则段整行；判据 5、6、15 正文与各条编号、格式一律不动。

- `old_string`：
  ```text
  判据 5、6、15 里的「语言判据」指目标语言里「怎么写不会出错、哪些是默认做法」的条目与判据，由编码规范类技能或 `shared-skills:language-idioms` 提供：当前可用技能里有与当前项目或目标语言相关的编码规范类技能（一个或多个）时整体用对方的规范，一个都没有才用 `shared-skills:language-idioms`。引用语言判据的条目时写 `<技能名> <条目名或小节名>`（对方规范没有条目名时写它的条目或小节标题）。
  ```
- `new_string`：
  ```text
  判据 5、6、15 里的「语言判据」指目标语言里「怎么写不会出错、哪些是默认做法」的条目与判据，由当前已选定的编码规范类技能（一个或多个）提供；没有已选定的编码规范类技能时不指定外部语言判据来源，判据 5、6 中「用到语言判据的条目时」的引用要求不适用。用到语言判据的条目时写 `<技能名> <条目名或小节名>`（对方规范没有条目名时写它的条目或小节标题）。
  ```

### 逐处改动 F：`plugin/skills/language-idioms/SKILL.md`

只删两处顶替规则文字，其余内容（含 `references/`）全部不动。

#### F1. 第 3 行 description 子串删除

- `old_string`：`时使用；当前项目已有编码规范类技能时不用本技能；不审核代码`
- `new_string`：`时使用；不审核代码`

#### F2. 第 20 行首句删除（子串替换）

- `old_string`：`当前项目有自己的编码规范类技能时优先用对方的规范，本技能只作没有这类技能时的保底。按当前项目的目标语言读`
- `new_string`：`按当前项目的目标语言读`

### 逐处改动 G：`GLOSSARY.md` 与两处版本号文件

#### G1. `GLOSSARY.md` 第 78–84 行两条词条替换并在其后新增「补充技能清单」词条

- `old_string`：
  ```text
  **编码规范类技能**：
  项目自己已有的、讲代码该怎么写的技能（语言规范、编码风格规范等，一个或多个）。`coding-workflow` 需要语言判据时优先用编码规范类技能；一个都没有时才用 `shared-skills:language-idioms` 保底。
  _Avoid_: 对方规范、地方开发规范、编码业务规范

  **语言判据**：
  目标语言里「怎么写不会出错、哪些是默认做法」的条目与判据，由编码规范类技能或 `shared-skills:language-idioms` 提供，引用时写来源与条目名。
  _Avoid_: 语言惯例、语言规则
  ```
- `new_string`：
  ```text
  **编码规范类技能**：
  项目或环境中已有的、讲代码该怎么写的技能（语言规范、编码风格规范等，一个或多个）。在 `coding-workflow` 中由用户在阶段补充技能清单里确认后作为该阶段语言判据来源。
  _Avoid_: 对方规范、地方开发规范、编码业务规范

  **语言判据**：
  目标语言里「怎么写不会出错、哪些是默认做法」的条目与判据，由当前已选定的编码规范类技能提供，引用时写 `<技能名> <条目名或小节名>`；无已选定的编码规范类技能时不指定外部语言判据来源。
  _Avoid_: 语言惯例、语言规则

  **补充技能清单**：
  `coding-workflow` 中某阶段开工前由模型提出候选技能清单建议、经用户确认（可增删）后写入 `plan.md` 该阶段小节 `补充技能清单` 字段的技能清单（含该阶段保留的沿用项），供本阶段使用。模型建议只从当前环境已安装、可调用且未被 `coding-workflow` 提及的技能中挑选；用户手动添加不受此限。阶段 1、2 判为不适用时不列。
  _Avoid_: 候选技能清单建议（这是确认前的草稿叫法，确认后定稿才叫补充技能清单）；开发规范清单（清单不限于开发规范）
  ```

#### G2. `plugin/.claude-plugin/plugin.json` 版本号

- `old_string`：`"version": "1.46.20"`
- `new_string`：`"version": "1.46.21"`

#### G3. `.claude-plugin/marketplace.json`（仓库根下）版本号

- `old_string`：`"version": "1.46.20"`
- `new_string`：`"version": "1.46.21"`

## What's left to the builder

以下内容留给实施者按规则执行，不需再向设计作者追问：

- 用 Edit 工具按 A1（三次精确块替换）、A2、A3、A4、B、C1、C2、D1、D2（三个文件各一次）、E、F1、F2、G1、G2、G3 逐处执行；除列明子串/行块外不改其它字句。执行 A1 时若三处行号因上方编辑偏移，以精确原文匹配为准，不必按行号定位。
- 开发自带验证（只读文本与 JSON 检查，不新增测试代码、不改 `evals/`）：
  - 在 `C:/Study/shared-skills/plugin/` 下 Grep `language-idioms`：命中只允许出现在 `plugin/skills/language-idioms/` 目录内的文件里，`coding-workflow/`、三个设计技能目录、`agents/` 下命中数必须为 0；在 `language-idioms/` 内也不得有「保底」或「优先用对方」旧句。
  - 在 `plugin/skills/coding-workflow/SKILL.md` 下 Grep 确认：`五门编码指导技能` 计数 1、`六门` 计数 0、`按需读语言判据` 计数 0、`5. 语言判据依据：` 计数 1、架构第 8 条与开发第 9 条「照『各阶段通用规则』第 5 条」引用仍在、`### 补充技能清单` 仍在 `### 各阶段通用规则` 之前且原文未变。
  - `plugin/agents/criteria-checker.md` 仍有 `判据：<技能名> <条目名或小节名>` 格式句；`detailed-design/references/criteria.md` 仍有 `### 1.` 至 `### 15.` 十五条判据且每条格式不变，判据 5、6、15 的「合格」文字与改前逐字一致。
  - 用 `python -I -c` 解析两个 JSON 文件成功且 `version` 均为 `1.46.21` 且相等；`GLOSSARY.md` 含「补充技能清单」「编码规范类技能」「语言判据」词条且各带 `_Avoid_` 行；本次所有改动文件 `grep -nP '[^\x00-\x{FFFF}]'` 无输出。
  - 跑仓库检查脚本 `bash C:/Study/shared-skills/checks/verify.sh`（在仓库根目录运行），确认仓库自带检查通过（若其中有依赖既有 `evals/` 旧口径的检查项失败，按实际失败原因如实报告，不擅自修改 `evals/`）。
- 本实施子阶段不单独 `git commit`，与 `3-1` 一起留到开发阶段 3 结束时统一本地提交（只提交本需求文件，排除 `.scratch/test-case-design-json-sources/` 与 `.scratch/test-design-redesign/`）。

> 技术检查与统一处理记录（project 档位：builder check 与 `criteria-checker` 同一条消息同时派出，各派一次，不重派不复检）：
> - 技术检查前 `domain-modeling` 发起后的用词修改：已将 A3、A4 改后规则中的「编码规范类 skill」统一为 `GLOSSARY.md` 词条名「编码规范类技能」（同义，不改需求取值）。
> - builder check：返回 `nothing important left`（已回答、Minor、Theirs 三堆均为空）。
> - `criteria-checker`：返回 `判据核对通过`（按规则不以该字样替代用户批准）。
> - Theirs 问题：无；主模型自定的非琐碎口径事项：无（仅上述同义术语统一，已在此标注）。
