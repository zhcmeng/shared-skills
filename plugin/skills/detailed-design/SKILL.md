---
name: detailed-design
description: 当要定某个模块的接口输入输出、数据结构、状态转换、算法与判断顺序、错误处理时使用，或照已有草稿按判据做检查时使用；不负责跨组件场景数据流、通信协议、持久化与事务边界（归 shared-skills:high-level-design），不负责模块划分、依赖方向、技术选型（归 shared-skills:architecture-design）。
---

## 何时用

要做实施子阶段的详细设计时；照已有草稿按判据做检查时。

## 这门技能做什么

提供详细层判据 15 条；不发起对话、不接管流程、不写文件、不写状态字段。

## 前置

前置只约束完整详细设计（从头为一个实施子阶段做详细设计）：

- 功能与边界已定：`requirements.md` 的 `Status` 为 `ready`；
- 非功能约束已过清单：`nonfunctional-requirements.md` 的 `Status` 为 `ready`；
- `architecture-design.md`、高层设计总文档 `high-level-design.md` 的 `Status` 都是 `frozen`；
- 高层设计适用时，所属开发阶段的高层子文档 `high-level-design/stage-N.md`（或 `stage-N.1.md` 等）的 `Status` 也是 `frozen`（实施子阶段不另建高层子文档；高层设计不适用，或按 `shared-skills:coding-workflow` 的「高层设计」第 3 条写明无需补写依据而未建子文档时，无子文档要求；此时按 `references/criteria.md` 判据 1「设计范围」处理）。

前置缺了就停下：

- 回需求环节或对应的全局设计阶段补齐，不自行补写需求，不自行补写全局设计；
- 停下时只说明哪一份没就绪、缺什么、这些缺口会用到哪些判据；
- 不给出任何判据的答案，不对系统本身做设计判断（不认定接口长什么样，不给数据结构、状态划分、算法）；
- 说明缺口会用到哪些判据时，只说缺口与判据的关系，不对缺口本身下结论——不认定某个接口归哪个模块，不认定状态由谁持有，不认定某段处理属于哪个场景步骤。

照已有草稿按判据做检查，不检查前置：检查用的是草稿里已有的内容，不替需求和全局设计补东西。

## 怎么用

一个入口，完整详细设计与照已有草稿按判据做检查都走它：

1. 读 [references/criteria.md](references/criteria.md)，逐条回答「要回答」，按「合格」自检；判据交 `shared-skills:criteria-checker` 核对（见下）。
2. 逐条回答「要回答」时，需求与全局设计的事实以已有的依据为准：需求文档、非功能约束文档、架构设计、高层设计与宿主给的其它材料里写到的、主持设计时从人那里问来并确认的，都算依据。还没有依据的不补、不猜，也不把估计或推断写成已知事实；答案要用到时标明是假设或推断，并写明缺什么。标假设只用于答案要用到、但不是判据本身要回答的那类事实。
3. 判据要回答的事实本身缺了（缺接口的调用方、缺状态由谁持有、缺约束数字这类）时不停在这里：从头做完整详细设计时，写明缺什么，停下回需求环节或对应的全局设计阶段补齐；照已有草稿做检查时，写明缺什么即可。

派 `shared-skills:criteria-checker` 核对判据：

- 被审文档：当前实施子阶段的详细设计路径 `stages/stage-design-<子编号>.md`；
- 判据文件：`references/criteria.md`；
- 依据文档分三类：
  1. 固定四份：`architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md`；
  2. 所属开发阶段已冻结的高层子文档路径（`high-level-design/stage-N.md` 或 `stage-N.1.md` 等）：高层设计适用且所属开发阶段已建该子文档时给；高层设计不适用，或按 `shared-skills:coding-workflow` 的「高层设计」第 3 条写明无需补写依据而未建时不给该项；
  3. 本设计引用到的全部定稿文档路径：沿本设计及被引用定稿中的引用关系收集引用链上实际引用到的定稿文档，去重后写具体文件路径。
- 派单前逐条核对本设计正文精确引用到的每份文档均已列入依据清单且对应文件存在可读，不传入不存在的路径，确保检查器只凭传入清单即可读到并入所需的被引用原文；
- 派单方式、不符合项的分拣与判据导出照 `shared-skills:coding-workflow` 的「各阶段通用规则」第 1 条。

## 产出

完整详细设计的产出是 `stages/stage-design-<子编号>.md`（`<子编号>` 为实施子阶段编号，如 `4-1` 或 `4.1-1`），由 `superpowers:brainstorming` 写；本技能不提供模板、不规定栏目和顺序、不写文件、不加状态字段。

## 下一步

设计文档经技术检查（照 `shared-skills:coding-workflow` 的「各阶段通用规则」第 1 条：builder check 按 `superpowers:brainstorming` 原文的规模分档做，`shared-skills:criteria-checker` 核对判据）与用户核对、获批后，由 `superpowers:writing-plans` 写阶段实施计划。发现要改架构或高层设计时，按 `references/criteria.md` 判据 1「设计范围」与判据 2「上层约束的承接」处理。

## 判据路径

[references/criteria.md](references/criteria.md)。

## 与其它技能的分界

模块边界、依赖方向、技术选型、部署形态归 `shared-skills:architecture-design`；跨组件跨模块的场景步骤段（数据流、通信协议、事务边界与失败流转）、场景清单、持久化与跨阶段数据约束归 `shared-skills:high-level-design`（高层设计不写字段名，字段名、类型、可选、缺省、序列化规则归本技能判据 8）；非功能约束的数字归 `shared-skills:nonfunctional-requirements`，本技能只写详细层怎么满足；需求本身归需求环节，本技能不补写。
