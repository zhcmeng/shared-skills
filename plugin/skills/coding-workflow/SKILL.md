---
name: coding-workflow
description: "当用户要按流程开发一个需求时使用；不适用于单点事实问答、资料检索整理、一次性命令、没有交付物的讨论。"
disable-model-invocation: true
argument-hint: "[需求描述]"
---

# 需求开发流程

## 1. 适用范围

适用于需求开发类工作：有需求、要设计、要实施、有交付物。要改的是自有技能、第三方技能、项目规则、语言条目、代码还是文档，都算。其中，改动落在技能包、规则文件或 agent 提示词上的需求，按第 4 节需求环节第 9 条与第 5 节 skill-judge 段处理。

不适用于单点事实问答、资料检索整理、一次性命令、没有交付物的讨论。

执行中要改第三方技能时，按它原有的约定调用，不覆盖它的要求。

## 2. 目的

本技能规定从需求到实施每一步调哪门技能、产物放在哪。

目的是解决流程被跳过、该加载的技能没加载、产物落点不一致。

每个需求按同一条路径走完。

## 3. 总流程图

```text
mattpocock-skills:wayfinder（用户输入 /mattpocock-skills:wayfinder 发起）
   │  有地图时读它，按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定项；
   │  没有待定决策时可能不建地图
   │  本流程 wayfinder 阶段向用户提问：每次只问一个问题，等回答再问下一个，每题给推荐答案
   ▼
需求环节（当前会话的模型主持）
   │  读 shared-skills:nonfunctional-requirements 的清单，只问缺项
   │  按 shared-skills:requirements-doc 的模板整理 requirements.md
   │  按 shared-skills:nonfunctional-requirements 的模板整理 nonfunctional-requirements.md
   │  核对「改动项与改动边界」时判断改动是否落在 skill-judge 目标（技能包、规则文件、agent 提示词，见第 4 节需求环节第 9 条）：
   │    否 → 不触发，不询问 skill-judge，不建 skill-judge 阶段
   │    是 → 询问是否进行 skill-judge（选项进行、不进行，默认进行，只问一次）：
   │         进行   → 在 plan.md 建一个 skill-judge 阶段（见第 5 节 skill-judge 段）
   │         不进行 → 不建 skill-judge 阶段，不读判据、不按判据改，记入范围外
   │  询问是否进行测评（见第 4 节需求环节第 10 条，默认进行）：
   │    进行   → 按写 plan.md 一条与第 5 节测评段走
   │    不进行 → 不设测评阶段，记入范围外
   │  术语与 ADR：两份需求文档写完后、判定完成条件前，通过 Skill 工具发起 mattpocock-skills:domain-modeling
   ▼
plan.md（阶段计划：按设计依赖排阶段，每个开发阶段一个改动结果（定义见第 4 节写 plan.md 一条）；同时判断阶段 1、阶段 2 是否适用）
   │
   ├── 阶段 1：架构设计（全局）
   │     不适用：当前会话读 shared-skills:architecture-design 模板的「不适用模板」
   │             → 写 architecture-design.md → 用户确认 → Status: frozen
   │     适用：当前会话读 shared-skills:architecture-design 的模板与判据
   │             （按需读语言判据：有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 shared-skills:language-idioms 的条目）
   │             → 写 architecture-design.md
   │             → 通过 Skill 工具发起 mattpocock-skills:domain-modeling
   │             → criteria-checker → 用户批准 → Status: frozen
   ├── 阶段 2：高层设计（全局）
   │     不适用：当前会话读 shared-skills:high-level-design 模板的「不适用模板」
   │             → 写 high-level-design.md（总文档）→ 用户确认 → Status: frozen
   │     适用：当前会话读 shared-skills:high-level-design 的模板与判据
   │             （按需读语言判据：有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 shared-skills:language-idioms 的条目）
   │             → 写总文档 high-level-design.md（场景清单、全局共用约定、持久化、非功能约束的高层应对、跨阶段数据约束）
   │             → 通过 Skill 工具发起 mattpocock-skills:domain-modeling
   │             → criteria-checker → 用户批准 → Status: frozen
   ├── 各功能切片的开发阶段（功能切片与改动结果的定义与编号见第 4 节写 plan.md 一条；规模分档照 superpowers:brainstorming 原文）
   │     高层设计适用时：开工前先写本阶段子文档 high-level-design/stage-N.md（本阶段改动结果涉及的场景步骤段；
   │       小档位照第 5 节「高层设计」第 3 条，高层设计不适用照第 4 条）
   │     → 通过 Skill 工具发起 mattpocock-skills:domain-modeling（新建的子文档；② 档改动随阶段设计一并处理）
   │     → criteria-checker（只按场景子文档适用判据核）→ 用户批准 → 子文档 Status: frozen
   │       （写明无需补写的依据时不建子文档、不派 criteria-checker，照第 5 节「高层设计」第 3、4 条）
   │     superpowers:brainstorming + shared-skills:detailed-design
   │     （按需读语言判据：有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 shared-skills:language-idioms 的条目）
   │     → 写 stages/stage-design-N.md（原文不写设计文档的档位照第 5 节「开发」第 1 条；执行仍按原文）
   │     → 通过 Skill 工具发起 mattpocock-skills:domain-modeling
   │     → 按原文规模分档做技术检查：原文要求 builder check 的档位，builder check 与 criteria-checker 同一条消息同时派出，两边都回来统一处理；其余写了设计文档的档位只派 criteria-checker → 用户批准
   │     → superpowers:writing-plans → 计划确认 → 执行
   │       （按 superpowers:executing-plans 或 superpowers:subagent-driven-development）
   ├── skill-judge 阶段（全部开发阶段之后，改动落在 skill-judge 目标且选择进行时，见第 5 节 skill-judge 段）
   │     → 派一个通用子代理触发 shared-skills:skill-judge 审全部目标，出问题清单
   │     → 主代理按清单修复 → 同一子代理复审 → 直到没有问题
   ├── 测评阶段（有测评且选择进行时）：shared-skills:test-case-design
   │     → 测试项是技能、规则等给模型使用的内容：/skill-upper 落成与跑测
   │     → 其它测试项：不调用 /skill-upper
   └── 其它阶段（有其它类型时）：直接执行
         → 按 plan.md 的目的、改哪些文件、关键实现点、完成判据做
   │
   ▼
交付

任意节点发现需要用户定夺的缺口
   → 请用户输入 /mattpocock-skills:wayfinder 补一张决策 ticket
   → 等待用户完成 → 回到发现缺口的节点

其余回退与改判（需求缺口、判断改判、实现中的设计缺陷）见第 4、5 节
```

## 4. 逐流程描述

**总则**

调用本技能即要求你按以下各节走完整流程。调用顺序见第 3 节的图。每个需求都从 `mattpocock-skills:wayfinder` 开始，规则见下面的「`mattpocock-skills:wayfinder`」一节。缺输入向用户提问，未经用户明确批准不得跳过任何环节。任意节点发现需要用户定夺的缺口，停止当前工作，请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket 并等待，完成后回到发现缺口的节点。

本流程用到的任一技能不可用（缺失或文件不可读）时，直说哪个技能不可用及原因，停止这一步，不静默跳过。

每个阶段结束时做一次本地 `git commit`：阶段内不提交，到该阶段结束才提交（例如 wayfinder 阶段内每认领或解决一票都不提交，该阶段结束再一起提交）。必须提交，提交哪些文件由模型判断（不是判断是否需要提交）。本次需求 `.scratch/<effort>/` 下的地图（`map.md`）、决策票（`issues/`）与其它需求产物属于需求的一部分，不得遗漏，不要留给用户提交。只做本地提交，不推送；不新增校验步骤，推送前跑 `checks/verify.sh` 照旧。

**`mattpocock-skills:wayfinder`**

每个需求都先跑，由用户输入 `/mattpocock-skills:wayfinder` 发起，模型不能代替用户输入或自行调用。先确认当前需求是否已经跑过 `mattpocock-skills:wayfinder`：没有，就要求用户输入 `/mattpocock-skills:wayfinder` 并等待；已经跑过，有地图时读它，按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定项，再从需求环节继续。没有待定决策时可能不建地图或决策 ticket，照常进入下一步；本技能不要求空的 `map.md` 或 `issues/`，直接进入需求环节。决策 ticket 由 `mattpocock-skills:wayfinder` 建，有需要定夺的决策才建。本流程中 wayfinder 阶段向用户提问，每次只问一个问题，等用户回答后再问下一个，每题按 `grilling` 的要求给推荐答案；`grilling` 要求一轮问完 frontier 时，在本流程里拆开逐个问。用户一次回答了后面几个问题的，记下已答部分，从还没回答的问题接着问，不重复问已答的。

**需求环节**

1. **位置**：mattpocock-skills:wayfinder 之后、`plan.md` 之前。由当前会话的模型主持，不通过设计流程技能（需求环节没有设计文档）。核对与产物见本条。
2. **核对维度**：范围内外、触发条件、输入与取值范围、改动项与改动边界、正常与异常结果、怎么算做完。
3. **只问缺项**：显式读取 `shared-skills:nonfunctional-requirements` 的清单，只问缺项。
4. **两份文档**：都放 `.scratch/<effort>/` 下。`requirements.md` 按 `shared-skills:requirements-doc` 的模板整理；`nonfunctional-requirements.md` 按 `shared-skills:nonfunctional-requirements` 的模板整理。
5. **完成条件**：筛出的条目全部有答案，两份文档的 Status 都是 `ready`，才进入 `plan.md` 与设计阶段；缺项不进设计。整份不适用时，用户核对后明确说一项都不涉及的，按第 7 条写结论文档并直接标 `ready`、进入下一步，不再等用户确认；其余情形以结论文档经用户核对为准。**缺口指核对维度（范围内外、触发条件、输入与取值范围、改动项与改动边界、正常与异常结果、怎么算做完）整项缺失、明确标着待定，或维度已写但某个输入情形、对外可观察的行为没有规定且有不同的合理做法；文档已写明的维度只是叙述不够具体的，不算缺口；用户明确说没有缺口、内容已核对过的，按用户说法为准，不再按前两条追问。Status 为 `ready` 的文档，视为这些维度已经确认，本轮不再向用户追问它的内容，直接进入下一步。**
6. **缺口回退**：设计或实现阶段发现需求缺口，停止当前设计或实现，回需求环节重新核对并补齐两份文档；需要用户定夺的缺口（多方案取舍、影响范围边界），请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket 并等待，模型不能自行调用该技能。设计技能不自行补写需求。用户直接给出、不涉及取舍的需求变更，不回 `mattpocock-skills:wayfinder`：需求环节直接更新受影响的文档，把它退回 `needs-info`；更新后的文档经用户核对后才能恢复 `ready`，核对前停在需求环节，不进设计。退回 `needs-info` 时写明受变更影响的条目或判断依据；判断不受影响的文档保持 `ready`，同样写明依据。需求变更影响已冻结的全局设计时，受影响的全局设计文档（`architecture-design.md`、高层设计总文档 `high-level-design.md` 或某份子文档 `high-level-design/stage-N.md`）按第 5 节架构设计段、高层设计段的状态规则退回 `draft`，重新走检查与用户批准。
7. **非功能约束整份不适用**：清单筛完没有适用条目时，`nonfunctional-requirements.md` 仍建，正文按 `shared-skills:nonfunctional-requirements` 模板的「模板说明：不适用时的写法」一节写；写前读该节，不在这里抄表格与维度。`Status` 标 `ready`。用户核对后明确说一项都不涉及的，按这条写结论文档，`Status` 直接标 `ready`，不再逐条追问，也不停下等用户确认结论文档，写完接着进入 `plan.md` 与设计阶段；只有用户没有明确表态、或清单与用户说法明显冲突且用户未核对时，才按适用处理，照常逐条问，筛完没有适用条目的，结论文档经用户核对后标 `ready`。
8. **文档状态**：Status 每次只填一个值。`requirements.md` 与 `nonfunctional-requirements.md` 的 `needs-info` 表示适用条目或范围仍有缺口，不能作为设计输入；`ready` 表示条目全部确定且用户核对过。非功能清单筛完没有适用条目时，结论文档也标 `ready`（用户核对后明确说一项都不涉及的，写完直接标 `ready`，不等确认），不新增取值。出现缺口或需求变更时，受影响的那一份退回 `needs-info`，另一份未受影响就保持 `ready`；需求环节重新核对时两份一起过一遍，确认没有连带缺口，再恢复 `ready`。需求文档归需求环节的宿主。

9. **skill-judge 目标与询问**：核对「改动项与改动边界」时，对全需求的改动文件做一次判断：是否有落在以下三类目标上的文件——技能包（`plugin/skills/<技能>/` 内影响模型使用的文件：`SKILL.md`、`references/`、`scripts/`、`assets/` 与正文要求读取的其它文件，只排除 `README.md`；一个包内文件合在一起作为一个目标）、规则文件（`plugin/rules/` 与 `.claude/rules/` 下的规则文件）、agent 提示词（`plugin/agents/*.md`）。有即本需求触发本规则，只约束涉及目标的部分；同一需求里的编码、文档等其它改动照原流程。判断在需求级做一次，不按阶段重判；判断结果写进 `requirements.md` 的「改动项与改动边界」栏；执行中途新增落在这些目标上的改动，按第 6 条缺口回退处理，回需求环节更新文档后重新判断、重新询问。
   - 不触发：只改技能包内 `README.md`、删除技能、不落在三类目标上的改动，都不询问 skill-judge、不建 skill-judge 阶段、不读判据。
   - 询问：触发后询问用户本次是否进行 skill-judge，选项为「进行」（默认）与「不进行」；全需求只问这一次。用户没明确回答的按「进行」处理。回答写进 `requirements.md` 的「改动项与改动边界」栏（项名 `skill-judge`，值明确写「进行」或「不进行」）。
   - 进行：在 `plan.md` 建一个 `skill-judge` 阶段，覆盖本次全部目标；执行规则见第 5 节 skill-judge 段。
   - 不进行：不建 `skill-judge` 阶段，不读 `shared-skills:skill-judge` 的判据，设计与实施时不按判据改；记入 `requirements.md` 的范围外。
10. **测评**：核对「改动项与改动边界」之后，询问用户本次是否进行测评，选项为「进行」（默认）与「不进行」，所有需求都问；用户没明确回答的按「进行」处理。回答写进 `requirements.md` 的「改动项与改动边界」栏（项名 `测评`，值明确写「进行」或「不进行」）。「进行」时按「写 `plan.md`」一条与第 5 节测评段走；「不进行」时不设测评阶段，不做测试设计、落成与跑测，记入 `requirements.md` 的范围外。
11. **术语与 ADR**：两份需求文档写完后、判定完成条件（Status 转 `ready`）前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`，按它的说明使用。不留记录：设计文档与产物里不加字段、不建文件。

需求环节不派子代理：需求由用户核对意图。

**写 `plan.md`**

把已定决策按设计依赖拆成阶段，写 `plan.md`（阶段计划）。设计依赖指后一阶段的设计必须知道前一阶段的设计结论，它决定阶段的先后顺序。排序时把要用到某场景前一段步骤的开发阶段排在该段所在阶段之后，并在「依赖关系」一栏写明步骤段的依赖。

每个开发阶段只放一个改动结果（能单独设计、单独验证的结果），一份设计文档、一份实施计划、一次技术检查与用户批准。一个阶段里有两个及以上需要分别设计、分别验证的改动结果时，拆成多个阶段；只有一个改动结果时不拆。同一改动结果内部必须串行的设计部分留在同一阶段。功能切片（能独立设计、实施、验收的改动单元）可以由多个开发阶段组成，每个开发阶段是一个改动结果。零散的措辞修改或整理不单独成阶段，按同一份文档合在一个阶段。阶段 1、2 是全局设计阶段，不受这条限制。

阶段划分按四条核对：
- 目的只写一个要达成的结果；
- 完成判据只对应这个结果的可独立验收条件；
- 同一阶段不出现两个互不相关的交付物或改动结果；
- 一个阶段只装一个改动结果涉及的场景步骤段；阶段内包含两个及以上互不相关场景的整段流程或多个改动结果时，按「每个开发阶段只放一个改动结果」拆开（必要时用 N.1、N.2 子阶段）。

各层职责边界：架构层是系统边界、模块划分、依赖方向、变化范围、技术与部署约束；高层设计层是跨组件、跨模块的场景步骤段（参与组件、流转步骤、通信协议、事务边界与失败流转），以及总文档里的场景清单、全局共用约定、持久化与跨阶段数据约束；高层设计不写任何字段名，字段名、类型、可选、缺省、序列化规则归 `detailed-design` 判据 8。拆阶段时同时按各层职责边界判断阶段 1、阶段 2 是否适用：判断与依据写进该阶段的「目的」，用户确认；阶段 2 适用时写总文档 `high-level-design.md`，不适用时走图里的「不适用」分支、写 `high-level-design.md` 的结论文档、照「高层设计」第 4 条；各开发阶段的场景步骤段子文档在该阶段开工前写。写法见第 5 节架构设计段、高层设计段。

测评按 `requirements.md` 的「改动项与改动边界」栏里「测评」一项的回答分两路：选择「进行」的，有测评时测评独立成一个阶段，不与开发混在一个阶段，不因改动大小而省略；`plan.md` 里为它写一个阶段小节，类型标测评，四项照填，内容到该阶段再细化。选择「不进行」的，不设测评阶段。栏内测评项缺失或值不是「进行」「不进行」的，按「进行」处理并说明记载缺失。既有测评方案的随实现更新（六份）与按既有测评方案编排的测试运行器归测评阶段，开发阶段的「改哪些文件」、完成判据与实施计划都不含它们。各类阶段怎么做见第 5 节。

`skill-judge` 阶段按 `requirements.md` 的「改动项与改动边界」栏里 `skill-judge` 的回答分两路：选择「进行」的，不管本次改动落在几个目标上，只建一个 `skill-judge` 阶段，排在全部开发阶段之后、测评阶段之前；`plan.md` 里为它写一个阶段小节，类型标 `skill-judge`，四项照填，内容到该阶段再细化；它依赖全部开发阶段，测评阶段（进行时）依赖 `skill-judge` 阶段，`skill-judge` 不进行时测评阶段直接依赖全部开发阶段。选择「不进行」的，不建 `skill-judge` 阶段。栏内该项缺失或值不是「进行」「不进行」的，按「进行」处理并说明记载缺失。各类阶段怎么做见第 5 节。

`plan.md` 每个阶段小节标出类型，取值六个：架构设计、高层设计、开发、skill-judge、测评、其它；必填，不留空。阶段编号建议按类型编排：阶段 1、2 是全局设计；每个功能切片占一个整数族 N，只有一个开发子阶段时用整数 N，两个及以上时开发子阶段按 N.1、N.2……顺序编号；开发阶段的编号同时用于本阶段的场景步骤段子文档 `high-level-design/stage-N.md`（小数子阶段同样，如 `high-level-design/stage-3.1.md`）；测评阶段独立成一个阶段，用下一个可用整数编号；`skill-judge` 阶段排在全部开发阶段之后，用下一个可用整数编号。位次是建议，不是类型的判据：后续在中间插入新阶段时编号顺延，类型只看类型字段。

类型按阶段的主要动作判：落成或改动交付物（代码、技能、规则、文档等）的实施阶段算「开发」，涉及编码、技能调整的一律算「开发」，不能标成「其它」；其中改动落在 skill-judge 目标（技能包、规则文件、agent 提示词）上的审查与修复阶段标 `skill-judge`，不归「开发」；架构设计、高层设计、测评阶段按各自的类型标，产出设计文档不算「开发」；既有测评方案随实现更新与按既有测评方案编排的测试运行器归测评阶段，不标「开发」；只有检查、复查、准备、记录这类不产出交付物改动的阶段，才用「其它」。

`plan.md` 有五个栏目：目标、前提、阶段、依赖关系、范围外。阶段栏里每个阶段一个小节，字段是类型加四项：类型放在最前，然后是目的、改哪些文件、关键实现点、完成判据；四项照填，内容可以粗，到该阶段再细化；另可附设计文档与结论来源两项。子阶段用小数编号，文件名同步（`stage-design-3.1.md`）。已完成的阶段在标题标「（已完成）」，并用引用块记录提交与结果。阶段 2 的「目的」写总文档 `high-level-design.md`（场景清单、全局共用约定、持久化、非功能约束的高层应对、跨阶段数据约束）；开发阶段的「目的」与「关键实现点」写明本阶段要实现或改动的场景步骤段（步骤号起止），「改哪些文件」含本阶段 `high-level-design/stage-N.md`，「完成判据」只对应本阶段这段（子文档本段冻结 + 本阶段实现与验证）。

## 5. 各个阶段如何进行

六门编码指导技能（`shared-skills:requirements-doc`、`shared-skills:nonfunctional-requirements`、`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design`、`shared-skills:language-idioms`）在需求环节与设计阶段被使用，各自的写法与判据按技能文档执行，不在这里重复；其中 `shared-skills:language-idioms` 只在当前项目没有自己的编码规范类技能时保底，语言判据的来源与引用按「各阶段通用规则」第 5 条。

### 各阶段通用规则

本小节只适用于架构设计、高层设计、开发三节。

1. 技术检查：阶段 1、2 派 `criteria-checker`（阶段 2 适用时核对总文档 `high-level-design.md`，不适用时不核对文档、不派）；高层设计适用时，各开发阶段开工前对新建或内容有变的子文档 `high-level-design/stage-N.md` 派 `criteria-checker`，只按场景子文档适用的判据核，依据文档为被审子文档、总文档与需求、非功能、架构，不拿总文档适用的判据核子文档；小档位与高层设计不适用时的子文档处理照「高层设计」第 3、4 条。开发阶段照 `superpowers:brainstorming` 原文的规模分档做技术检查：原文不写设计文档的档位不做技术检查，按原文直接做；写了设计文档的档位，把 15 条详细层判据交 `criteria-checker` 核对；其中原文要求 builder check 的，照原文做 builder check，并与 `criteria-checker` 同一条消息同时派出。做技术检查时读 [references/criteria-checker-dispatch.md](references/criteria-checker-dispatch.md)，照它的派单方式派出，并按它做不符合项的分拣与判据导出。不新增流程节点，不新增审查技能：阶段 1、2 技术检查用 `criteria-checker`，开发阶段按原文分档用 brainstorming builder check 与 `criteria-checker`。
   - 阶段 1、2、高层场景步骤段子文档与开发阶段有设计文档的档位，每份被审文档只派一次核对（总文档、每份子文档、每份阶段设计文档各自一次）；②档同步修改高层对应位置时，可另派一次核对被改的总文档或子文档对应位置，与阶段设计文档的核对同一条消息派出，不重派不复检。不符合项按分拣规则处理完后交用户批准，不以 `判据核对通过` 为通过依据；原文要求 builder check 的档位还须完成 builder check 原文的流程，两边都回来后统一处理、不重派不复检。
   - 开发阶段原文要求 builder check 的档位统一处理：先按原文把 builder check 的问题分三堆（已回答的写进文档、Minor 主模型自己定并在文档里标注、Theirs 留作问题），再按分拣规则处理 `criteria-checker` 的不符合项；两边的文档修改合并写入 `stages/stage-design-N.md`。之后先一条消息把 Theirs 问题连同主模型自己定的事项、`criteria-checker` 的处理说明交用户，用户回答后把答案与余下修改一起落进文档，再交最终文档与修改清单请求批准（Theirs 为空时跳过这一步，直接交最终文档与修改清单请求批准）。同一处两边说法不一致时，按判据与依据定，并在修改清单里写明取舍与理由。
   - 不另存审查报告，不建 `reviews/` 目录。
2. 状态（阶段 1、2 与高层子文档）：Status 每次只填一个值；`draft` 表示正在写、修改，或技术检查与用户核对未完成；`frozen` 表示技术检查通过且用户批准。两项都完成才能冻结；缺一项保持 `draft` 并说明缺哪项。用户要求跳过检查或批准、要求冻结内容修改后仍保持 `frozen`、或要求跳过退回 `draft` 时都不能照做；后两个情形先把 `Status` 改回 `draft`，再说明要重走技术检查与用户批准。不加版本标记。
   总文档与每份子文档各自有 `Status`。总文档在阶段 2 一次写完冻结，场景清单里各场景的子文档预定路径与步骤起止在阶段 2 写定，子文档的创建不让总文档退回 `draft`；子文档写完、过技术检查与用户批准后冻结。
   已冻结的架构设计文档要改，退回 `draft` 重走技术检查与用户批准。
   已冻结的高层文档（总文档或子文档）要改时分两档：
   - ① 档：清单见 `detailed-design` 判据 1 的①档。碰到这些就停下，回对应层改，重走技术检查与用户批准；受影响的是总文档还是某份子文档，就退那一份回 `draft`，无关的总文档或子文档不退回、不重审。① 档的「外部协议或对外可见错误码」的范围与模块公开接口的错误表达、内部错误分类处理的归层，见 `detailed-design` 判据 1。
   - ② 档：清单见 `detailed-design` 判据 1 的②档。这些在详细设计里定，定稿前同步改高层对应位置（总文档或该子文档），随本开发阶段设计一起过技术检查与用户批准；该高层文档 `Status` 保持 `frozen`，修订写进该文档的「修订记录」并写明，不整份退回 `draft`。字段名、类型、可选、缺省、序列化规则归 `detailed-design` 判据 8，详细设计自己定，不回写高层。
   需求变更影响已冻结的文档时，按本层职责逐项看（职责边界见第 4 节写 `plan.md` 一条），任意一项可能变化即判受影响，拿不准按受影响处理；受影响的文档退回 `draft`，重新走技术检查与用户批准。
3. 不适用（阶段 1、2）：拆 `plan.md` 时判断，判断与依据写进该阶段「目的」，用户确认；按模板的「不适用模板」写本层结论文档，写前读该节，不在这里抄表格与维度；`Status` 照两态走 `draft` → `frozen`，用户确认后冻结，不要求技术检查；仍是 `plan.md` 里有编号的阶段，不删号；拿不准判适用；高层设计不适用时只写总文档 `high-level-design.md` 的结论文档，照「高层设计」第 4 条；本阶段不跑设计流程与实施计划流程、不派 `criteria-checker` 或 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行；开发阶段照常走 `superpowers:brainstorming` 与 `superpowers:writing-plans`。
4. 术语与 ADR：架构设计阶段、高层设计阶段（总文档）及开发阶段写设计文档的档位，写设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），按它的说明使用；每个开发阶段开工前新建的本阶段子文档，在写完子文档后、子文档技术检查前发起一次；②档同步修订的高层文档（总文档或子文档）内容有变，随本阶段写设计文档后、技术检查前的那次一并处理，不另发一次。调用引发的设计文档用词修改在进入技术检查前改完；技术检查通过、用户批准后不为此重走；之后若还要改设计文档，按各阶段现行的退回规则处理（阶段 1 退回 `draft` 重走技术检查与用户批准；阶段 2 的高层文档按第 2 条两档处理；开发阶段按既有规则重走检查与批准）。不留记录同第 4 节需求环节第 11 条。
5. 语言判据依据：需要语言判据时，看当前可用技能里有没有与当前项目或目标语言相关的编码规范类技能（一个或多个，哪些算由当时的模型判断）；有就整体用对方的规范，不再读 `shared-skills:language-idioms`；一个都没有才读 `shared-skills:language-idioms` 保底。引用前读所用的规范，不凭记忆；引用写 `<技能名> <条目名或小节名>`（对方规范没有条目名时写它的条目或小节标题）；设计文档写在依赖该判据的决定处；实施计划写在 `Global Constraints` 对应那一行；两处都不新增字段。

### 架构设计

1. 适用时由当前会话按 `shared-skills:architecture-design` 的模板与判据写 `architecture-design.md`，写前读模板。
2. 术语与 ADR：照「各阶段通用规则」第 4 条。
3. 技术检查：冻结前做，照「各阶段通用规则」第 1 条。
4. 状态：照「各阶段通用规则」第 2 条。
5. 谁写文档谁维护状态：当前会话写并维护；技能只提供模板与判据，不写状态字段。
6. 不适用：照「各阶段通用规则」第 3 条，结论文档写 `architecture-design.md`。
7. 改判：设计中发现判断有误，停止当前设计，回 `plan.md` 改判断；改判为适用则补做完整设计；已冻结的结论退回 `draft`，重走用户确认。
8. 语言判据依据：照「各阶段通用规则」第 5 条。

### 高层设计

1. 适用时由当前会话按 `shared-skills:high-level-design` 的模板与判据写总文档 `high-level-design.md`（场景清单、全局共用约定、持久化、非功能约束的高层应对、跨阶段数据约束），写前读模板；总文档在阶段 2 一次写完冻结，场景清单里写定各场景的子文档预定路径与步骤号起止。
2. 高层设计适用时，各开发阶段开工前（发起 `superpowers:brainstorming` 之前），由当前会话按 `shared-skills:high-level-design` 的子文档模板与判据写本阶段子文档 `high-level-design/stage-N.md`（与 `stages/stage-plan-N.md` 同编号；小数子阶段同样），只写本阶段改动结果涉及的场景步骤段；子文档开头引用总文档、`requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md` 与涉及的场景名。写前读模板，写完过技术检查与用户批准后冻结，再写 `stages/stage-design-N.md`。后续阶段子文档接着写后续步骤段，并引用前面已冻结的段（写明承接哪份子文档哪几步、输出什么数据）；一个开发阶段涉及多个场景时，开工前一次写这些场景的步骤段。
3. `superpowers:brainstorming` 原文不写设计文档的小档位不单独写完整场景节，仍按第 2 条新建本阶段子文档，只写本阶段涉及场景步骤段的最小内容；本阶段不改场景步骤、无需补写时写明无需补写的依据，不建子文档、不派 `criteria-checker`。写了子文档的照第 2 条技术检查与批准。
4. 不适用：照「各阶段通用规则」第 3 条，结论文档写 `high-level-design.md`，不建子文档；开发阶段不写子文档、不派子文档的 `criteria-checker`，直接进入 `superpowers:brainstorming`。
5. 其余同「架构设计」第 2–8 条；其中第 4 条状态按「各阶段通用规则」第 2 条的总文档与子文档各自 `Status` 与两档规则，第 6 条的结论文档写 `high-level-design.md`。

### 开发

1. 高层设计适用时，开发阶段开工前按「高层设计」第 2、3 条写本阶段子文档 `high-level-design/stage-N.md` 并冻结。开发阶段按 `superpowers:brainstorming` 原文的规模分档走：原文不写设计文档的档位，不写 `stages/stage-design-N.md`、不发起 `mattpocock-skills:domain-modeling`、不做技术检查、不写实施计划，照原文直接做。开发阶段依次跑：通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`，按需读语言判据（有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 `shared-skills:language-idioms` 的条目，见「各阶段通用规则」第 5 条）。这里的「跑」指通过 Skill 工具发起；只读技能目录下的 `SKILL.md` 或 `builder-check-prompt.md`、照着它的产出格式写，都不算发起了技能。设计在前面阶段已经实现过、产出形态已经由决策 ticket 确认，或者从计划的中途接着走，都不免除这一阶段的技能调用。
2. 设计文档 `stages/stage-design-N.md` 写之前先读 `superpowers:brainstorming` 的 The Written Design 一节；一级栏目名、顺序、每栏内容与头部照原文，栏目名用英文原文，正文中文。`shared-skills:detailed-design` 判据的内容必须写进对应的原文栏目，只写在别的栏目里不算落进对应类：判据 1（设计范围：这次设计的是哪个模块的哪段处理）写进 `goals, non-goals, anti-goals`；判据 2（上层约束的承接）、判据 13（非功能约束的详细层应对）写进 `constraints`；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组写进 `the parts of the how they decided, as they decided them`；判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。开发阶段的设计文档照 `superpowers:brainstorming` 原文的规模分档与 Written Design 写，并按「各阶段通用规则」第 1 条做技术检查；阶段 1、2 的全局设计文档不套这个结构。
3. 术语与 ADR：照「各阶段通用规则」第 4 条。
4. 技术检查：照「各阶段通用规则」第 1 条，有设计文档的档位在 `superpowers:writing-plans` 之前做。
5. 写了设计文档的档位，设计文档经用户批准后，用 `superpowers:writing-plans` 写实施计划，计划确认后执行；设计文档不设状态字段，以用户批准为准；`stage-plan-N.md` 不套状态字段。
6. 开发阶段不涉及测评：测评方案（`shared-skills:test-case-design` 的六份，新建或随实现更新既有六份都算）、落成与跑测、覆盖项覆盖率统计都由独立的测评阶段做，开发阶段不做；按既有测评方案编排的测试运行器（如 `tests/run_tests.py`）归测评阶段，开发阶段不改，开发阶段的完成判据不要求它通过。开发自带的验证不属于测评：按实施计划做 TDD、写或改单元测试代码、跑这些测试确认本次代码改动，开发阶段照做。
7. `Spec` 字段写当前阶段的设计文档 `stages/stage-design-N.md`；该文档在开头引用它依赖的 `architecture-design.md`、高层设计总文档 `high-level-design.md` 与本阶段子文档 `high-level-design/stage-N.md`，执行技能顺着引用读这些设计文档，不把它们都塞进 `Spec` 字段。
8. 实现中发现设计缺陷：按 `superpowers:executing-plans` 与 `superpowers:subagent-driven-development` 原文处理。七项判据是公开接口、模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、状态转换，在 `Ruling:` 里写明改了哪一项，并据此判断是否已到执行技能的停止条件；发现要改高层设计时先按「各阶段通用规则」第 2 条的两档处理：① 档停下回对应层改、退受影响的那份高层文档；② 档在本设计里定并同步改高层对应位置，随本阶段设计重新检查、批准。停下后改设计、重新检查（照「各阶段通用规则」第 1 条）、用户批准、更新实施计划、继续。开发阶段不写设计文档的档位不适用本条。
9. 语言判据依据：照「各阶段通用规则」第 5 条。
10. 谁写文档谁维护状态：照「架构设计」第 5 条；设计文档归 `superpowers:brainstorming`。

### skill-judge

1. 触发与位置：按第 4 节需求环节第 9 条判断触发并在 `plan.md` 建了 `skill-judge` 阶段时，在全部开发阶段完成后执行本阶段；一个阶段覆盖本次全部目标（技能包、规则文件、agent 提示词），不按目标拆阶段。
2. 执行：用 `Agent` 工具派一个通用子代理（`subagent_type: "general-purpose"`），一个阶段只派一个，负责全部目标；派单、复审与结束条件照 [references/skill-judge-dispatch.md](references/skill-judge-dispatch.md)。子代理用 Skill 工具加载/触发 `shared-skills:skill-judge`，按它的评估用法与报告格式（七个组、编号、严重等级、证据、改法）对全部目标出问题清单，只读不改文件。主代理按清单修复；修完用 `SendMessage` 给同一个子代理，说明修了什么，请它重读目标复审（报剩余问题与新引入的问题）；循环直到同一个子代理判定没有问题。阶段完成判据就是这一条。
3. 判据与问题范围：技能包按 skill-judge 七个组全查；规则文件与 agent 提示词只查能对上的条目（知识差、流程、边界、完成、精简、一致、结构、术语等），没有 frontmatter 不算问题，技能包专属条目不适用不查；派单时给出每个目标的类型（技能包 / 规则文件 / agent 提示词）。审出的问题全部修到没有问题：本次改动新引入的问题与目标原有的旧问题不区分，不交用户挑。
4. 本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段；不调用 `mattpocock-skills:domain-modeling`、`superpowers:brainstorming`、`superpowers:writing-plans`、`shared-skills:detailed-design` 与 `criteria-checker`，不照「各阶段通用规则」执行。
5. 错误处理：子代理回报无法加载或调用 `shared-skills:skill-judge`（技能缺失或文件不可读）时，照第 4 节总则：主代理直说哪个技能不可用及原因，停止这一步，不静默跳过；子代理回报读不到某个目标文件时，按 skill-judge 的规则写明未覆盖的文件、不出完整结论，主流程停下并说明。两种情形下 `skill-judge` 阶段都未完成，后续阶段不开始，等用户处理。

### 测评

1. 按 `shared-skills:test-case-design` 设计；文件名与内容按它的产出表，调用时读该技能，不在本技能里重复。
2. 测评方案的目录在发起该技能时定：用户指定，没给就先问。
3. 测评方案写完后直接落成与跑测：测试项是技能、规则等给模型使用的内容时，由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`。
4. 测评阶段不跑开发阶段的设计技能。

### 其它

1. 只用于无法归入架构设计、高层设计、开发、skill-judge、测评的工作。直接执行。按 `plan.md` 里的目的、改哪些文件、关键实现点、完成判据做。
2. 不先出设计文档或实施计划，不套架构设计、高层设计、开发、skill-judge、测评阶段的技能。
3. 没有技术检查，不设状态字段。

## 6. 产物

```text
.scratch/<effort>/
├── map.md                    mattpocock-skills:wayfinder：地图（可能不存在）
├── issues/                   mattpocock-skills:wayfinder：决策 ticket（可能不存在）
├── requirements.md           需求环节：纯需求（模板来自 shared-skills:requirements-doc）
├── nonfunctional-requirements.md
│                             需求环节：非功能约束（模板来自 shared-skills:nonfunctional-requirements）；
│                             不适用时按模板的「模板说明：不适用时的写法」
├── architecture-design.md    阶段 1 当前会话：全局架构设计，跨阶段的唯一真相；
│                             不适用时按模板的「不适用模板」
├── high-level-design.md      阶段 2 当前会话：高层设计总文档（场景清单、全局共用约定、持久化、非功能约束的高层应对、跨阶段数据约束），跨阶段的唯一真相；
│                             不适用时按模板的「不适用模板」
├── high-level-design/        高层设计场景步骤段子文档（按开发阶段）
│   └── stage-N.md            每个开发阶段开工前：本阶段改动结果涉及的场景步骤段（与 stages/stage-plan-N.md 同编号）
├── plan.md                   本技能：阶段计划，按设计依赖排好的阶段；
│                             格式见第 4 节写 `plan.md` 一条，骨架见 `references/plan.md`，写之前读它
└── stages/                   开发阶段展开（按需）
    ├── stage-design-N.md     superpowers:brainstorming：开发阶段 N 的设计文档
    └── stage-plan-N.md       superpowers:writing-plans：开发阶段 N 的实施计划
```

- 本流程的设计文档与实施计划放上面的产物树位置，不放第三方技能的默认目录。
- skill-judge 阶段的问题清单在对话里出，不落盘；不新建产物文件。
- 测评方案不在本树内：六份按 `shared-skills:test-case-design` 的产出表，第七份落地方案按需；目录在发起该技能时由用户指定、没给就先问。
- 术语表与 ADR 不在本树内：由 `mattpocock-skills:domain-modeling` 维护，位置与格式按它的规则。
- 读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`，按它的约定建地图与决策 ticket；探索代码前读 `docs/agents/domain.md`，按两份文件的约定做。
- 目录名与决策 ticket 文件名用英文小写连字符，正文用中文。