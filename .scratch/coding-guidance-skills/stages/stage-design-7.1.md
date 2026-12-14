# 阶段 7.1 设计：改 coding-workflow.md

## 意图与目标

让常驻规则与六门编码指导技能一致。规则每会话注入，写的是「在流程的哪一步调哪门技能、产物放在哪、状态怎么变」。技能已经建好，规则不提，模型就不会调用它们。

本阶段改两份规则副本，并新增一条常驻触发规则（同样两份）。改动分两批：

- 现有 `plugin/rules/coding-workflow.md` 与 `.claude/rules/coding-workflow.md`，逐字一致。内容按 [票 09](../issues/09-coding-workflow-changes.md) 的五项：调用顺序图完整重画、产物树与产物表补四份文档、新增需求环节段、新增设计阶段技术检查、新增文档状态与语言判据依据。规则文件的结构由用户选定为「按流程节点分节」。
- 加载方式按 [票 10](../issues/10-coding-workflow-loading.md)：新增 `coding-workflow-trigger.md` 短常驻规则，原有规则加 `paths`，只在读写 `.scratch/` 下文件时加载。

另补两项流程判断，分别按 [票 11](../issues/11-non-applicable-design-layers.md) 与 [票 12](../issues/12-nonfunctional-requirements-not-applicable.md)：

- 某一层的职责不被需求触及时，该层不写设计内容，但仍建对应的全局设计文档，只写「本层不适用」与依据，照常冻结。判断在拆 `plan.md` 时按各层职责边界做，写进该阶段的「目的」，用户确认。三份设计技能的前置不变，详细设计不会断链。
- 非功能清单筛完没有适用条目时，`nonfunctional-requirements.md` 仍建，正文只写「本需求不涉及非功能约束」与依据，不套五个栏目；状态不新增取值，经用户核对后仍标 `ready`。三份设计技能的前置不变。

依据：[阶段 7.1 总表](../plan.md)、[需求前置的缺口](../issues/05-requirement-gap.md)、[审查由谁执行](../issues/06-review-execution.md)、[确认新增文档及其状态](../issues/07-confirm-documents-and-statuses.md)、[语言范式技能的范围](../issues/04-language-idioms-scope.md)、[确认技能拆分与流程位置](../issues/02-confirm-skill-structure.md)、[不需要设计的层怎么处理](../issues/11-non-applicable-design-layers.md)、[不需要非功能约束的需求怎么写文档](../issues/12-nonfunctional-requirements-not-applicable.md)。

## 不做

- 不改任何技能文件、不改第三方技能。票 11 也不改三份设计技能的前置：不适用层用结论文档满足前置，不改技能正文。
- 不抬版本号：`plan.md` 阶段 10 已把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 列为改动项，同一批内容共用一个号，在阶段 10 统一抬。
- 不安装插件新版本：装包与用户级副本的验证在 `plan.md` 阶段 11，阶段 7.1 只改仓库里的两份副本。
- 不在规则里引用 `.scratch/` 下的决策票：规则随插件发给所有工程，每个需求自己的 `.scratch/<effort>/` 在别处指不到。
- 不写 `plan.md` 里阶段 3..N 的补写时机（票 02 的流程图附录提过「先写阶段 1、2，阶段 3..N 等全局设计冻结后补写」，但票 02 的 Answer 没有采纳这一条，票 08 也未定，规则写它等于新定一条流程规则）。
- 不新增流程节点：需求环节、builder check 都是已定流程的一部分，规则只写清它们在哪儿。适用性判断是拆 `plan.md` 时的一步，不是新节点。
- 不给 `plan.md` 加字段：票 08 定的五个栏目与每阶段四项不变，适用性判断写在该阶段的「目的」里。
- 不给「不适用」新增状态取值：设计层的结论文档照设计文档两态 `draft` / `frozen` 走；`nonfunctional-requirements.md` 的结论文档照需求两态走到 `ready`。
- 不给 `stages/stage-design-N.md` 与 `stages/stage-plan-N.md` 加状态字段。
- 不把四门技能的判据正文抄进规则；规则只写「判据作为 builder check 的输入」，判据留在技能里。
- 不改第 6 节 Issue、triage 与领域文档的内容。

## 考虑过的做法

| 做法 | 取舍 |
| --- | --- |
| 规则按流程节点分六节（已选，用户选定） | 每节能单独被找到和引用，改一个节点不牵动别节；与规则「在流程哪一步调哪门技能」的用途一致。 |
| 保持三节骨架，把新内容并进第 1 节「调用顺序」的编号列表，产物表补四行 | 文本更短，但一节里混了五类内容，改一处时容易漏看另一处。 |
| 第 1 节只留图和调用时机，另设一节「流程细则」装其余四项 | 比上一种清楚些，但「流程细则」这个节名笼统，模型要读完整节才知道哪条属于哪个节点。 |
| 技能名写全名带插件前缀（已选） | 规则里现有写法如此（`mattpocock-skills:wayfinder`、`superpowers:brainstorming`）；新技能写 `shared-skills:architecture-design` 这类全名，与 `plugin/skills/` 的目录名逐字可对。 |
| 图里沿用票 09 的简写（`brainstorming`、`writing-plans`） | 规则是每会话注入的常驻文本，简写会让模型分不清指哪门技能；全名没有歧义。 |
| 规则里写「格式见票 08」这类指路 | 票在 `.scratch/` 下，是单个需求自己的产物；常驻规则换个工程就指着空处。 |
| 规则直接写出内容（已选） | 规则自足，换一个工程照样成立。 |
| 需求文档状态与设计文档状态分两节写 | 两套状态的取值和转换规则不同（需求两态、设计两态），分节写更贴各自的流程节点。 |
| 两套状态合进第 3 节「设计阶段的技术检查与文档状态」（已选） | 状态与检查共用一套转换逻辑——单一值、退回重走、完成要检查与用户两项都过。合在一节，第 2 节只引用，不重复。 |
| 第 3 节只写设计检查，状态另设第 4 节 | 节数更多，但每节更短；代价是检查与状态的互相引用变多，而两者本来就绑在一起。 |
| 整条 `coding-workflow.md` 加 `paths` | 新需求到手时还没有 `.scratch/` 文件被读写，规则不在场，模型不会提示用户跑 wayfinder；会断在需求入口。 |
| 拆成短常驻触发规则加详细规则按 `paths` 命中（已选，用户选定） | 不做需求时只加载三行；做需求时 wayfinder 读写 `.scratch/` 触发详细规则，之后本次会话一直在。 |
| 某层不适用时只写结论文档、照常冻结（已选，用户选定） | 满足「不需要做该层设计就不写设计内容」，又不动已验收的三份技能前置；结论文档只有一段，详细设计的前置链条不断。 |
| 某层不适用时完全跳过、不建文档 | 要改三份设计技能的前置，并重跑它们的评测；本阶段范围扩大到技能改动。 |
| 不引入不适用判断，每层都做完整设计 | 小需求也要写完整的两层全局设计，与用户提出的情形不符。 |
| 非功能约束整份不适用时写结论文档、状态仍 `ready`（已选，用户选定） | 文档明确写出「本需求不涉及非功能约束」，不留空；三份设计技能要求它是 `ready`，状态不变，前置链条不断。 |
| 给非功能约束文档新增「不适用」状态 | 三份设计技能的前置要改，并重跑它们的评测；本阶段范围扩大到技能改动。 |
| 整份不适用时不建 `nonfunctional-requirements.md` | 三份设计技能的前置要求它存在且 `ready`，不建会卡住详细设计。 |

## 已定的做法

### 改哪些文件

| 文件 | 改什么 |
|:---|:---|
| `plugin/rules/coding-workflow.md` | 加 frontmatter `paths`；正文按六节重写 |
| `.claude/rules/coding-workflow.md` | 逐字复制上一条 |
| `plugin/rules/coding-workflow-trigger.md`（新增） | 短常驻规则，见「加载方式与 frontmatter」 |
| `.claude/rules/coding-workflow-trigger.md`（新增） | 逐字复制上一条 |
| `checks/verify.d/25-rules-sync.sh` | 双副本列表加 `coding-workflow-trigger.md` |
| `README.md` | 「常驻规则」表：`coding-workflow.md` 行改加载方式；新增 `coding-workflow-trigger.md` 行；「二十条」改「二十一条」；第 245 行附近的总述补带 `paths` 的规则按需加载 |
| `.claude/skills/package-offline-kit/include.json` | 白名单加 `plugin/rules/coding-workflow-trigger.md` |
| `plugin/.claude-plugin/plugin.json` | description「二十条」改「二十一条」，点名列表加「需求开发入口」 |
| `.claude-plugin/marketplace.json` | 同 `plugin.json` 的 description 改法 |

`checks/verify.d/25-rules-sync.sh` 只校验两份一致，不代改。`session-start` 扫 `plugin/rules/*.md`，新文件自动同步，不用改。离线包的 `include.json` 是白名单，新规则不加就漏发；两份插件描述里的规则数量与点名列表同样要同步。

详细规则保持一级标题 `# 需求开发流程`，正文分六节：

```text
## 1. 调用顺序
## 2. 需求环节
## 3. 设计阶段的技术检查与文档状态
## 4. 语言判据依据
## 5. 产物
## 6. Issue、triage 与领域文档
```

### 加载方式与 frontmatter

短规则 `coding-workflow-trigger.md` 无 frontmatter，启动时加载。正文两段：

```markdown
每个需求都从 wayfinder 开始。模型不能自行调用，需求到手后先请用户输入 `/mattpocock-skills:wayfinder`。

后续流程（需求环节、`plan.md`、设计阶段、产物与状态）见 `coding-workflow` 规则。
```

详细规则 `coding-workflow.md` 的文件头：

```yaml
---
paths:
  - ".scratch/**"
  - "**/.scratch/**"
---
```

- 用户级规则以会话主工作目录为基准，项目级规则以含 `.claude` 的目录为基准；两个 pattern 覆盖工作目录根下的 `.scratch/` 与更深层的 `.scratch/`。
- 不做新需求的会话只加载三行短规则。wayfinder 建 map、读票时读写 `.scratch/` 下的文件，详细规则这时加载，之后本次会话一直在。
- 整条加 `paths` 不行：新需求到手时还没有 `.scratch/` 文件被读写，详细规则不在场，模型不会提示用户跑 wayfinder。短规则就是补入口这一步。

### 开头总述

现有总述只提三个技能（`wayfinder`、`brainstorming`、`writing-plans`）。改写为同时说明需求环节与六门技能：

- 本规范规定从需求到实施每一步调哪门技能、产物放在哪。
- 六门编码指导技能（`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`）在需求环节与设计阶段被调用，各自的写法与判据按技能文档执行，不在这里重复。

现有的三小段这样处理：

- 第一段（每个需求从 wayfinder 开始、模型不能自行调用、请用户输入 `/mattpocock-skills:wayfinder`）搬进短规则，详细规则里不再重复——短规则启动即加载，详细规则总在它之后；详细规则的流程图第一行与第 1 节第 1 条也写了 wayfinder 入口。
- 第二段原文是「没有待定决策时，`map.md`、`issues/` 建出来是空的也照常继续，下一步写 `plan.md`」，新流程在 wayfinder 与 `plan.md` 之间加了需求环节，这句改成「照常继续，下一步进入需求环节」——否则规则一边画需求环节，一边让模型直接写 `plan.md`，模型会跳过需求环节。
- 第三段（是否建 ticket、是否建 `glossary.md` 由执行过程决定）保留不动。

### 第 1 节 调用顺序

图完整重画，用全名：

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
   └── 阶段 3..N：详细设计（每个功能切片一个阶段）
         superpowers:brainstorming + shared-skills:detailed-design
         + shared-skills:language-idioms
         → builder check → 用户批准 → stages/stage-design-N.md
         → superpowers:writing-plans → 执行
```

图下面列四条编号说明：

1. `mattpocock-skills:wayfinder`：原文保留——每个需求都先跑，由用户输入 `/mattpocock-skills:wayfinder` 发起，模型不能自行调用；没有待定决策时 map、ticket 留空，照常进入下一步。
2. 需求环节：wayfinder 之后、`plan.md` 之前，由当前会话的模型主持，不通过 `superpowers:brainstorming`。核对与产物见第 2 节。
3. 把已定决策按设计依赖拆成阶段，写 `plan.md`：原文保留——设计依赖指后一阶段的设计必须知道前一阶段的设计结论；执行上分先后、设计上无关的合并为一个阶段（一份设计文档、一份实施计划、一次评审）。拆阶段时同时按各层职责边界判断阶段 1、阶段 2 是否适用：判断与依据写进该阶段的「目的」，用户确认；不适用时走图里的「不适用」分支，写法见第 3 节。
4. 每个适用的设计阶段依次跑：`superpowers:brainstorming` 定该阶段设计，阶段 1 配 `shared-skills:architecture-design`，阶段 2 配 `shared-skills:high-level-design`，阶段 3..N 配 `shared-skills:detailed-design`，各阶段都按需读 `shared-skills:language-idioms`；设计获批后用 `superpowers:writing-plans` 写实施计划，计划确认后执行。技术检查与批准见第 3 节。

### 第 2 节 需求环节

写七件事：

1. **位置**：wayfinder 之后、`plan.md` 之前。由当前会话的模型主持，不通过 `superpowers:brainstorming`——它的硬要求是设计获批后调 `writing-plans`，需求环节没有设计文档。
2. **核对维度**：范围内外、触发条件、输入边界、正常与异常结果、验收口径。
3. **只问缺项**：显式读取 `shared-skills:nonfunctional-requirements` 的清单，只问缺项。
4. **两份文档**：都放 `.scratch/<effort>/` 下。`requirements.md` 按 `shared-skills:requirements-doc` 的模板整理；`nonfunctional-requirements.md` 按 `shared-skills:nonfunctional-requirements` 的模板整理。
5. **完成条件**：筛出的条目全部有答案，两份文档的 Status 都是 `ready`，才进入 `plan.md` 与设计阶段；缺项不进设计。整份不适用时，以结论文档经用户核对为准。
6. **缺口回退**：设计阶段发现需求缺口，停止当前设计，回需求环节重新核对并补齐两份文档；需要用户定夺的缺口（多方案取舍、影响范围边界）回 wayfinder 补票。设计技能不自行补写需求。需求变更影响已冻结的全局设计时，受影响的全局设计文档按第 3 节的状态规则退回 `draft`，重新走检查与用户批准。
7. **非功能约束整份不适用**：清单筛完没有适用条目时，`nonfunctional-requirements.md` 仍建，正文只写「本需求不涉及非功能约束」与依据，不套模板的五个栏目。依据按筛选维度写（程序形态、有无数据库、有无外部调用、部署环境），落到需求事实，不只写「无」。`Status` 经用户核对后仍标 `ready`；拿不准时按适用处理，照常逐条问。

### 第 3 节 设计阶段的技术检查与文档状态

分四段写，第三段是「不适用层的处理」。

**技术检查**

- 每个适用的设计阶段（阶段 1、2、3..N）在 `writing-plans` 之前做一次技术检查：用 `superpowers:brainstorming` 自带的 builder check 子代理，把四门技能的判据作为额外输入交给它——`architecture-design`、`high-level-design`、`detailed-design` 按当前阶段给本层判据，`language-idioms` 给语言判据。不新增流程节点，不新增审查技能。
- 需求环节不派子代理：需求由用户核对意图。
- 检查发现的问题直接修进设计文档；不另存审查报告，不建 `reviews/` 目录。
- 完成标志：全局设计文档的 Status 走到 `frozen`。阶段设计文档不设状态字段，以用户批准为准。

**两套文档状态**

Status 每次只填一个值。

- 需求文档（`requirements.md`、`nonfunctional-requirements.md`）：`needs-info` 表示适用条目或范围仍有缺口，不能作为设计输入；`ready` 表示条目全部确定且用户核对过。非功能清单筛完没有适用条目时，结论文档经用户核对后也标 `ready`，不新增取值。出现缺口或需求变更时，受影响的那一份退回 `needs-info`，另一份未受影响就保持 `ready`；需求环节重新核对时两份一起过一遍，确认没有连带缺口，再恢复 `ready`。
- 全局设计文档（`architecture-design.md`、`high-level-design.md`）：`draft` 表示正在编写、修改，或尚未完成技术检查与用户核对；`frozen` 表示技术检查通过且用户批准。只完成检查或核对中的一项，不能标 `frozen`。不适用层的结论文档例外：用户确认后即可冻结，不要求技术检查，见下一段。冻结内容要改，退回 `draft`，重新走检查与核对。需求变更影响已冻结的全局设计时，受影响的文档同样退回 `draft`，重新走检查与用户批准；是否受影响拿不准时按受影响处理。不加版本标记。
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
- `writing-plans` 的 `Spec` 字段写当前阶段的设计文档 `stages/stage-design-N.md`；该文档在开头引用它依赖的 `architecture-design.md` 与 `high-level-design.md`，执行技能顺着引用读全局设计，不把三份都塞进 `Spec` 字段。
- 判断设计是否被改变的七项判据：公开接口、模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、状态转换。在 `Ruling:` 里写明改了哪一项，并据此判断是否已到执行技能的停止条件。
- 停下之后：改对应设计文档 → 重新检查（builder check）→ 用户批准 → 更新实施计划 → 继续实现。

### 第 4 节 语言判据依据

设计文档与实施计划引用语言判据时，写明依据指向 `shared-skills:language-idioms` 的条目名——`references/<language>.md` 里每条的「条目名」，不只写「按 Erlang 惯例」。条目名是判据的定位符，写出来用户才能核对依据是哪一条。

落点（票 04 五.1、五.2）：设计文档写在依赖该判据的决定处；实施计划写在 `Global Constraints` 对应那一行。两处都不新增字段。

### 第 5 节 产物

目录树改用票 02 附录的完整版本，替换现有树：

```text
.scratch/<effort>/
├── map.md                    wayfinder：地图（可以为空）
├── issues/                   wayfinder：决策 ticket（可以为空）
│   └── NN-<英文短名>.md
├── glossary.md               同一个东西出现多种叫法时建（按需）
├── requirements.md           需求环节：纯需求（模板来自 requirements-doc）
├── nonfunctional-requirements.md
│                             需求环节：非功能约束（模板来自同名技能）；
│                             不适用时只写结论与依据
├── architecture-design.md    阶段 1：全局架构设计，跨阶段的唯一真相；
│                             不适用时只写结论与依据
├── high-level-design.md      阶段 2：全局高层设计，跨阶段的唯一真相；
│                             不适用时只写结论与依据
├── plan.md                   阶段拆分：按设计依赖排好的实施阶段
└── stages/                   阶段展开（按需）
    ├── stage-design-N.md     brainstorming：阶段 N 的设计文档
    └── stage-plan-N.md       writing-plans：阶段 N 的实施计划
```

产物表补四行，原有行保留：

| 产物 | 产出者 | 说明 |
|:---|:---|:---|
| `map.md`、`issues/` | wayfinder | 地图、决策 ticket |
| `glossary.md` | 按需 | 同一个东西出现多种叫法时建 |
| `requirements.md` | 需求环节 | 纯需求；模板来自 `requirements-doc` |
| `nonfunctional-requirements.md` | 需求环节 | 非功能约束；模板来自 `nonfunctional-requirements`；不适用时只写结论与依据 |
| `architecture-design.md` | 阶段 1 的 brainstorming；不适用时当前会话 | 全局架构设计，跨阶段的唯一真相；不适用时只写结论与依据 |
| `high-level-design.md` | 阶段 2 的 brainstorming；不适用时当前会话 | 全局高层设计，跨阶段的唯一真相；不适用时只写结论与依据 |
| `plan.md` | 决策拆分 | 已定决策按设计依赖排成阶段 |
| `stages/stage-design-N.md` | brainstorming | 第 N 阶段的设计文档 |
| `stages/stage-plan-N.md` | writing-plans | 第 N 阶段的实施计划 |

表下面现有三条说明保留：本流程的设计文档与实施计划放上表位置，不放 `docs/superpowers/`；子阶段用小数编号，文件名同步；目录名与 ticket 文件名用英文小写连字符，正文用中文。另加一条：`architecture-design.md` 与 `high-level-design.md` 在对应层不适用时，正文只写「本层不适用」与依据，不套模板栏目，仍照常冻结；不适用层不产出 `stages/stage-design-N.md` 与 `stages/stage-plan-N.md`。再加一条：`nonfunctional-requirements.md` 在清单筛完没有适用条目时，正文只写「本需求不涉及非功能约束」与依据，不套五个栏目，`Status` 仍走到 `ready`。

### 第 6 节 Issue、triage 与领域文档

内容逐字保留，不改。

### 写法约束

- 规则里写到要调用的技能时一律写全名：`mattpocock-skills:wayfinder`、`superpowers:brainstorming`、`superpowers:writing-plans`、`superpowers:executing-plans`、`superpowers:subagent-driven-development`、`shared-skills:requirements-doc`、`shared-skills:nonfunctional-requirements`、`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design`、`shared-skills:language-idioms`。
- 产物表的产出者列与目录树说明可以用角色名（`wayfinder`、`brainstorming`、`writing-plans`），它们标注谁产出，不是调用指令。
- 规则正文不出现 `.scratch/` 下票的路径或「见票 NN」。
- 规则正文不出现时间或工作量估计。
- 规则里六门技能名与 `plugin/skills/` 下的目录名逐字相同。
- 新规则文件名用英文小写连字符：`coding-workflow-trigger.md`。

## 验收

- `bash checks/verify.sh rules` 通过。
- `cmp plugin/rules/coding-workflow.md .claude/rules/coding-workflow.md` 与 `cmp plugin/rules/coding-workflow-trigger.md .claude/rules/coding-workflow-trigger.md` 都无输出，两对副本逐字一致。
- 短规则 `coding-workflow-trigger.md` 没有 frontmatter；详细规则 `coding-workflow.md` 的 frontmatter 是 YAML 列表形式的 `paths`，`".scratch/**"` 与 `"**/.scratch/**"` 两个 pattern 都在。
- `checks/verify.d/25-rules-sync.sh` 的双副本列表包含 `coding-workflow-trigger.md`。
- `README.md`「常驻规则」表有 `coding-workflow-trigger.md` 一行并写「启动时加载」；`coding-workflow.md` 行写明带 `paths`、读写 `.scratch/` 下文件时加载；规则总数写成二十一条；第 245 行附近的总述写明带 `paths` 的规则按需加载。
- `include.json` 白名单含 `plugin/rules/coding-workflow-trigger.md`；`plugin.json` 与 `marketplace.json` 的 description 都写「二十一条」，点名列表含「需求开发入口」。
- 规则里出现的六个 `shared-skills:` 技能名，与 `plugin/skills/` 下的目录名逐字相同（`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`）。
- 规则文件六节齐全，节序与「改哪些文件」一节列的一致。
- 第 6 节内容与改动前逐字相同。
- 规则里没有 `.scratch` 下的票路径、没有「见票」字样、没有阶段设计与实施计划的状态字段。
- 详细规则总述里没有「每个需求都从 wayfinder 开始」这句，该句只在短规则里出现一次。
- 非功能约束整份不适用的写法写进第 2 节第 7 件与第 3 节状态条：文档仍建、只写结论与依据、`Status` 仍为 `ready`、拿不准判适用。
- 目录树与产物表列全四份新文档，模板来源写对；两份全局设计文档的产出者写明「不适用时当前会话」，说明写明不适用时只写结论与依据；不适用层不产出阶段设计与实施计划。
- 调用顺序图里的技能名都是全名，阶段 1、2、3..N 各自配对了正确的设计技能；阶段 1、2 带「不适用」与「适用」两个分支，不适用分支的产出与状态对。
- 规则第 3 节有「不适用层的处理」段：判断时机与职责边界、结论文档写法、不进入哪些技能、判断有误的回退齐全；把不适用写成新的流程节点或新的状态取值都不算通过。
- 不适用层的结论文档仍要在 `Status` 走到 `frozen` 才满足 `high-level-design` 与 `detailed-design` 的前置；规则里没有「不建文档」或「不冻结」的写法。
- 手工验证加载行为：本项目 `.claude/rules/` 下的项目级副本中，详细规则在不读写 `.scratch/` 文件的会话里不加载；读写 `.scratch/` 下的文件后加载，且 `load_reason` 不是 `session_start`。本机用户级 `~/.claude/rules/` 里还有插件旧版规则（无 `paths`），它会在启动时加载，不计入这项验证；用户级副本的安装与验证见 `plan.md` 阶段 11。「加载后本次会话保持」是 Claude Code 的规则加载行为，按官方文档，不单独实测。
