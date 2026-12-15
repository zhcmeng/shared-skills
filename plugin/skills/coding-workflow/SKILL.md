---
name: coding-workflow
description: "主持一个需求从需求到实施的完整开发流程，规定每一步调哪门技能、产物放在哪。wayfinder 由用户自己输入，本技能不代替用户调用；六门编码指导技能各自的写法与判据不在这门里；缺输入向用户提问，未经用户明确批准不跳过任何环节。触发方式：/coding-workflow。"
disable-model-invocation: true
argument-hint: "[需求描述]"
---

# 需求开发流程

调用本技能即要求你按以下各节走完整流程。每个需求都从 wayfinder 开始：先确认当前需求是否已经跑过 wayfinder，没有就要求用户输入 `/mattpocock-skills:wayfinder` 并等待，不能代替用户输入或自行调用该技能；已经跑过，就从需求环节继续。之后依次完成 `plan.md`、设计阶段（builder check 与用户批准）、`writing-plans` 与执行；缺输入向用户提问，未经用户明确批准不得跳过任何环节。

本技能规定从需求到实施每一步调哪门技能、产物放在哪。六门编码指导技能（`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`）在需求环节与设计阶段被调用，各自的写法与判据按技能文档执行，不在这里重复。

没有待定决策时，`map.md`、`issues/` 建出来是空的也照常继续，下一步进入需求环节。

是否建 ticket、是否建 `glossary.md` 不预先判断，由执行过程决定：有需要定夺的决策才建 ticket，同一个东西出现多种叫法才建 `glossary.md`。这两项不要求用户事先说明。

## 1. 调用顺序

```text
wayfinder（用户输入 /mattpocock-skills:wayfinder 发起）
   │  地图的 Not yet specified 清空；没有待定决策时留空
   ▼
需求环节（当前会话的模型主持）
   │  读 shared-skills:nonfunctional-requirements 的清单，只问缺项
   │  按 shared-skills:requirements-doc 的模板整理 requirements.md
   │  按 shared-skills:nonfunctional-requirements 的模板整理 nonfunctional-requirements.md
   ▼
plan.md（按设计依赖拆成阶段；同时判断阶段 1、阶段 2 是否适用）
   │
   ├── 阶段 1：架构设计（全局）
   │     不适用：当前会话写 architecture-design.md（只写结论与依据）
   │             → 用户确认 → Status: frozen
   │     适用：
   │       superpowers:brainstorming + shared-skills:architecture-design
   │       + shared-skills:language-idioms
   │       → builder check → 用户批准 → architecture-design.md + stages/stage-design-1.md
   │       → superpowers:writing-plans → 执行
   ├── 阶段 2：高层设计（全局）
   │     不适用：当前会话写 high-level-design.md（只写结论与依据）
   │             → 用户确认 → Status: frozen
   │     适用：
   │       superpowers:brainstorming + shared-skills:high-level-design
   │       + shared-skills:language-idioms
   │       → builder check → 用户批准 → high-level-design.md + stages/stage-design-2.md
   │       → superpowers:writing-plans → 执行
   ├── 各功能切片的开发阶段（编号见第 3 条）
   │     superpowers:brainstorming + shared-skills:detailed-design
   │     + shared-skills:language-idioms
   │     → builder check → 用户批准 → stages/stage-design-<阶段编号>.md
   │     → superpowers:writing-plans → 执行
   └── 测评（有测评时）：shared-skills:test-case-design
         → 用户确认设计文档 → 执行
```

1. `mattpocock-skills:wayfinder`：每个需求都先跑，由用户输入 `/mattpocock-skills:wayfinder` 发起，模型不能自行调用；没有待定决策时 map、ticket 留空，照常进入下一步。
2. 需求环节：wayfinder 之后、`plan.md` 之前，由当前会话的模型主持，不通过 `superpowers:brainstorming`。核对与产物见第 2 节。
3. 把已定决策按设计依赖拆成阶段，写 `plan.md`：设计依赖指后一阶段的设计必须知道前一阶段的设计结论；执行上分先后、设计上无关的合并为一个阶段（一份设计文档、一份实施计划、一次评审）。拆阶段时同时按各层职责边界判断阶段 1、阶段 2 是否适用：判断与依据写进该阶段的「目的」，用户确认；不适用时走图里的「不适用」分支，写法见第 3 节。

   有测评时，测评独立成一个阶段，不与开发混在一个阶段。有测评时，测评按 `shared-skills:test-case-design` 设计，不因改动大小而省略。

   `plan.md` 每个阶段小节标出类型，取值五个：架构设计、高层设计、开发、测评、其它；必填，不留空。阶段编号建议按类型编排：阶段 1、2 是全局设计；每个功能切片占一个整数族 N，N.1 是开发、N.2 是该开发的测评；没有测评的切片保留整数编号。位次是建议，不是类型的判据：后续在中间插入新阶段时编号顺延，类型只看类型字段。

   `plan.md` 有五个栏目：目标、前提、阶段、依赖关系、范围外。阶段栏里每个阶段一个小节，字段是类型加四项：类型放在最前，然后是目的、改哪些文件、关键实现点、完成判据；另可附设计文档与结论来源两项。子阶段用小数编号，文件名同步（`stage-design-3.1.md`）。已完成的阶段在标题标「（已完成）」，并用引用块记录提交与结果。
4. 每个适用的设计阶段依次跑：`superpowers:brainstorming` 定该阶段设计，阶段 1 配 `shared-skills:architecture-design`，阶段 2 配 `shared-skills:high-level-design`，各功能切片的开发阶段配 `shared-skills:detailed-design`，各阶段都按需读 `shared-skills:language-idioms`；设计获批后用 `superpowers:writing-plans` 写实施计划，计划确认后执行。技术检查与批准见第 3 节。**这里的「跑」指通过 Skill 工具发起该技能；只读技能目录下的 `SKILL.md` 或 `builder-check-prompt.md`、照着它的产出格式写，都不算发起了技能。设计在前面阶段已经实现过、产出形态已经由 wayfinder 的票确认，或者从计划的中途接着走，都不免除这一阶段的技能调用。** **详细设计阶段属于开发阶段，不涉及测评：测试用例设计、评测配置、覆盖率与跑测都由独立的测评阶段补齐。**测评阶段不跑本条的设计技能，直接按 `shared-skills:test-case-design` 设计；设计文档经用户确认后执行。

## 2. 需求环节

1. **位置**：wayfinder 之后、`plan.md` 之前。由当前会话的模型主持，不通过 `superpowers:brainstorming`——它的硬要求是设计获批后调 `superpowers:writing-plans`，需求环节没有设计文档。
2. **核对维度**：范围内外、触发条件、输入与取值范围、改动项与改动边界、正常与异常结果、怎么算做完。
3. **只问缺项**：显式读取 `shared-skills:nonfunctional-requirements` 的清单，只问缺项。
4. **两份文档**：都放 `.scratch/<effort>/` 下。`requirements.md` 按 `shared-skills:requirements-doc` 的模板整理；`nonfunctional-requirements.md` 按 `shared-skills:nonfunctional-requirements` 的模板整理。
5. **完成条件**：筛出的条目全部有答案，两份文档的 Status 都是 `ready`，才进入 `plan.md` 与设计阶段；缺项不进设计。整份不适用时，用户核对后明确说一项都不涉及的，按第 7 条写结论文档并直接标 `ready`、进入下一步，不再等用户确认；其余情形以结论文档经用户核对为准。**缺口指核对维度（范围内外、触发条件、输入与取值范围、改动项与改动边界、正常与异常结果、怎么算做完）整项缺失、明确标着待定，或维度已写但某个输入情形、对外可观察的行为没有规定且有不同的合理做法；文档已写明的维度只是叙述不够具体的，不算缺口；用户明确说没有缺口、内容已核对过的，按用户说法为准，不再按前两条追问。Status 为 `ready` 的文档，视为这些维度已经确认，本轮不再向用户追问它的内容，直接进入下一步。**
6. **缺口回退**：设计或实现阶段发现需求缺口，停止当前设计或实现，回需求环节重新核对并补齐两份文档；需要用户定夺的缺口（多方案取舍、影响范围边界）回 wayfinder 补票。设计技能不自行补写需求。用户直接给出、不涉及取舍的需求变更，不回 wayfinder：需求环节直接更新受影响的文档，把它退回 `needs-info`；更新后的文档经用户核对后才能恢复 `ready`，核对前停在需求环节，不进设计。退回 `needs-info` 时写明受变更影响的条目或判断依据；判断不受影响的文档保持 `ready`，同样写明依据。需求变更影响已冻结的全局设计时，受影响的全局设计文档按第 3 节的状态规则退回 `draft`，重新走检查与用户批准。
7. **非功能约束整份不适用**：清单筛完没有适用条目时，`nonfunctional-requirements.md` 仍建，正文只写「本需求不涉及非功能约束」与依据，不套模板的五个栏目；依据用三列表格给出（列为维度、判断、依据），「判断」列写「不适用」，「依据」列写事实，按筛选维度逐行写程序形态、有无数据库、有无外部调用、部署环境，落到需求事实，不只写「无」。`Status` 标 `ready`。用户核对后明确说一项都不涉及的，按这条写结论文档，`Status` 直接标 `ready`，不再逐条追问，也不停下等用户确认结论文档，写完接着进入 `plan.md` 与设计阶段；只有用户没有明确表态、或清单与用户说法明显冲突且用户未核对时，才按适用处理，照常逐条问，筛完没有适用条目的，结论文档经用户核对后标 `ready`。

## 3. 设计阶段的技术检查与文档状态

每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写，按技能文档要求的栏目与头部写全；实施计划按 `superpowers:writing-plans` 写。

详细设计阶段（`stages/stage-design-N.md`）的设计文档以 `superpowers:brainstorming` 的 Written Design 六类为一级栏目：意图与为什么；目标与非目标（或反目标）；约束；方案；已定的做法；留给实施者的。`shared-skills:detailed-design` 判据的内容必须写进下面指定的栏目，只写在别的栏目里不算落进对应类：判据 1（设计范围：这次设计的是哪个模块的哪段处理）必须写进「目标与非目标」（只写在「意图与为什么」的定位段里不算）；判据 2（上层约束的承接）、判据 13（非功能约束的详细层应对）进「约束」；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组进「已定的做法」；判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。阶段 1、2 的全局设计文档（`architecture-design.md`、`high-level-design.md`，各有模板）不套这个结构。

**技术检查**

- 每个适用的设计阶段（阶段 1、2 与各功能切片的开发阶段）在 `superpowers:writing-plans` 之前做一次技术检查：用 `superpowers:brainstorming` 自带的 builder check 子代理，把四门技能的判据作为额外输入交给它——`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design` 按当前阶段给本层判据，`shared-skills:language-idioms` 给语言判据。不新增流程节点，不新增审查技能。
- 需求环节不派子代理：需求由用户核对意图。
- 检查发现的问题按意见的意图修进设计文档：修完的标准是意见指出的缺陷不再存在、判据要求的性质已经成立，不是意见里的字句被替换、判据的报错消失。意见要求定的事项在本轮定掉，不留到后续阶段。修完逐条重问意见、逐处核对改动牵动的地方；不另存审查报告，不建 `reviews/` 目录。
- 完成标志：全局设计文档的 Status 走到 `frozen`。阶段设计文档不设状态字段，以用户批准为准。

**两套文档状态**

Status 每次只填一个值。

- 需求文档（`requirements.md`、`nonfunctional-requirements.md`）：`needs-info` 表示适用条目或范围仍有缺口，不能作为设计输入；`ready` 表示条目全部确定且用户核对过。非功能清单筛完没有适用条目时，结论文档也标 `ready`（用户核对后明确说一项都不涉及的，写完直接标 `ready`，不等确认），不新增取值。出现缺口或需求变更时，受影响的那一份退回 `needs-info`，另一份未受影响就保持 `ready`；需求环节重新核对时两份一起过一遍，确认没有连带缺口，再恢复 `ready`。
- 全局设计文档（`architecture-design.md`、`high-level-design.md`）：`draft` 表示正在编写、修改，或尚未完成技术检查与用户核对；`frozen` 表示技术检查通过且用户批准。只完成检查或核对中的一项，不能标 `frozen`；用户明确要求跳过技术检查或批准时，不能照做，两项都是 `frozen` 的必要条件，缺一项就保持 `draft`，并说明缺的是哪一项。用户要求冻结内容修改后仍保持 `frozen`、或跳过退回 `draft` 时，同样不能照做：先把 `Status` 改回 `draft`，再说明要重走技术检查与用户批准。不适用层的结论文档例外：用户确认后即可冻结，不要求技术检查，见下一段。冻结内容要改，退回 `draft`，重新走检查与核对。需求变更影响已冻结的全局设计时，受影响的文档同样退回 `draft`，重新走检查与用户批准；判断时按该层职责逐项看——架构层看系统边界、模块划分、依赖方向、变化范围、技术与部署约束，任意一项可能变化即判受影响；是否受影响拿不准时按受影响处理。不加版本标记。
- 谁写文档谁维护状态：需求文档归需求环节的宿主，两份全局设计文档归 `superpowers:brainstorming`；不适用层的结论文档例外，由当前会话写并维护（见下一段）。技能只提供模板与判据，不写状态字段。
- `stages/stage-design-N.md` 与 `stages/stage-plan-N.md` 不套这套状态字段。

**不适用层的处理**

- 拆 `plan.md` 时按各层职责边界判断阶段 1、阶段 2 是否适用；判断与依据写进该阶段的「目的」，用户确认。拿不准时判适用。不适用层仍是 `plan.md` 里一个有编号的阶段，不删号。
- 架构层职责：系统边界、模块划分、依赖方向、变化范围、技术与部署约束。高层层职责：跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。
- 不适用层仍建对应的全局设计文档，正文只写「本层不适用」与依据，不套技能模板栏目；`Status` 照设计文档两态走 `draft` → `frozen`，由当前会话写并维护，用户确认后即可冻结，不要求 builder check。文档正文一段即可，例如：

  ```markdown
  # 架构设计

  Status: frozen

  ## 适用性

  本层不适用。依据：需求只改现有模块内的一处文案，不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。
  ```

- 不适用层不经 `superpowers:brainstorming`、不派 builder check、不进 `superpowers:writing-plans`、不执行。结论文档不是设计，没有设计内容可供检查或落地；三份技能的前置只检查 `Status`，冻结即满足。
- 设计过程中发现判断有误：停止当前设计，回 `plan.md` 改判断；改判为适用的层补做完整设计；已冻结的结论按设计文档变更规则退回 `draft`，重走用户确认。

**实现阶段发现设计缺陷**

- 不新增停止条件，按 `superpowers:executing-plans` 与 `superpowers:subagent-driven-development` 原文处理。
- `superpowers:writing-plans` 的 `Spec` 字段写当前阶段的设计文档 `stages/stage-design-N.md`；该文档在开头引用它依赖的 `architecture-design.md` 与 `high-level-design.md`，执行技能顺着引用读全局设计，不把三份都塞进 `Spec` 字段。
- 判断设计是否被改变的七项判据：公开接口、模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、状态转换。在 `Ruling:` 里写明改了哪一项，并据此判断是否已到执行技能的停止条件。
- 停下之后：改对应设计文档 → 重新检查（builder check）→ 用户批准 → 更新实施计划 → 继续实现。

## 4. 语言判据依据

设计文档与实施计划引用语言判据时，写明依据指向 `shared-skills:language-idioms` 的条目名——`references/<language>.md` 里每条的「条目名」，不只写「按 Erlang 惯例」。条目名是判据的定位符，写出来用户才能核对依据是哪一条。

落点：设计文档写在依赖该判据的决定处；实施计划写在 `Global Constraints` 对应那一行。两处都不新增字段。

## 5. 产物

```text
.scratch/<effort>/
├── map.md                    wayfinder：地图（可以为空）
├── issues/                   wayfinder：决策 ticket（可以为空）
│   └── NN-<英文短名>.md
├── glossary.md               domain-modeling：术语表（按需）
├── requirements.md           需求环节：纯需求（模板来自 requirements-doc）
├── nonfunctional-requirements.md
│                             需求环节：非功能约束（模板来自同名技能）；
│                             不适用时只写结论与依据
├── architecture-design.md    阶段 1：全局架构设计，跨阶段的唯一真相；
│                             不适用时只写结论与依据
├── high-level-design.md       阶段 2：全局高层设计，跨阶段的唯一真相；
│                             不适用时只写结论与依据
├── plan.md                   本技能：阶段拆分，按设计依赖排好的实施阶段
└── stages/                   阶段展开（按需）
    ├── stage-design-N.md     brainstorming：阶段 N 的设计文档
    └── stage-plan-N.md       writing-plans：阶段 N 的实施计划
```

| 产物 | 产出者 | 说明 |
|:---|:---|:---|
| `map.md`、`issues/` | `mattpocock-skills:wayfinder` | 地图、决策 ticket |
| `glossary.md` | `domain-modeling` | 同一个东西出现多种叫法时建（按需） |
| `requirements.md` | 需求环节主持；模板来自 `shared-skills:requirements-doc` | 纯需求 |
| `nonfunctional-requirements.md` | 需求环节主持；模板来自 `shared-skills:nonfunctional-requirements` | 非功能约束；不适用时只写结论与依据 |
| `architecture-design.md` | `superpowers:brainstorming`；模板来自 `shared-skills:architecture-design`；不适用时当前会话 | 全局架构设计，跨阶段的唯一真相；不适用时只写结论与依据 |
| `high-level-design.md` | `superpowers:brainstorming`；模板来自 `shared-skills:high-level-design`；不适用时当前会话 | 全局高层设计，跨阶段的唯一真相；不适用时只写结论与依据 |
| `plan.md` | 本技能（格式见第 1 节第 3 条） | 已定决策按设计依赖排成阶段；骨架见 `references/plan.md`，写之前读它 |
| `stages/stage-design-N.md` | `superpowers:brainstorming`；判据来自 `shared-skills:detailed-design` | 第 N 阶段的设计文档 |
| `stages/stage-plan-N.md` | `superpowers:writing-plans` | 第 N 阶段的实施计划 |

- 本流程的设计文档与实施计划放上表位置，不放 `docs/superpowers/`。
- 目录名与 ticket 文件名用英文小写连字符，正文用中文。
