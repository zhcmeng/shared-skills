---
name: detailed-design
description: 当要定某个模块的接口输入输出、数据结构、状态转换、算法与判断顺序、错误处理时使用；不负责跨组件场景数据流、通信协议、持久化与事务边界（归 high-level-design），不负责模块划分、依赖方向、技术选型（归 architecture-design）。
---

## 何时用

要做功能切片的详细设计时；照已有草稿按判据做检查时。

## 前置

只约束完整详细设计：功能与边界已定（`requirements.md` 的 `Status` 为 `ready`），非功能约束已过清单（`nonfunctional-requirements.md` 的 `Status` 为 `ready`），`architecture-design.md`、高层设计总文档 `high-level-design.md` 与本阶段子文档 `high-level-design/stage-N.md`（适用时）的 `Status` 都是 `frozen`。缺了就停下，回需求环节或对应的全局设计阶段补齐，不自行补写需求，不自行补写全局设计。停下时只说明哪一份没就绪、缺什么、这些缺口会用到哪些判据；不给出任何判据的答案，不对系统本身做设计判断（不认定接口长什么样，不给数据结构、状态划分、算法）。说明缺口会用到哪些判据时，只说缺口与判据的关系，不对缺口本身下结论——不认定某个接口归哪个模块，不认定状态由谁持有，不认定某段处理属于哪个场景步骤。

这里说的完整详细设计，指从头为一个功能切片做详细设计。照已有草稿按判据做检查，不检查前置：检查用的是草稿里已有的内容，不替需求和上层设计补东西。

## 产出

完整详细设计的产出是 `stages/stage-design-N.md`，由 `superpowers:brainstorming` 写；本技能不提供模板、不规定栏目和顺序、不写文件、不加状态字段。

## 下一步

设计文档经技术检查（照 `shared-skills:coding-workflow` 的「各阶段通用规则」第 1 条：builder check 按 `superpowers:brainstorming` 原文的规模分档做，`criteria-checker` 核对判据）与用户核对、获批后，由 `superpowers:writing-plans` 写阶段实施计划。发现要改架构或高层设计时，按 `references/criteria.md` 判据 1、2 的两档处理：① 档先回对应阶段改全局文档或高层文档、重新检查并冻结，再回来更新本设计；② 档在本设计里定，定稿前同步改高层对应位置，随本设计一起检查与批准。

## 这门技能做什么

提供详细层判据 15 条；不发起对话、不接管流程、不写文件、不写状态字段。

## 怎么用

一个入口。

- **完整详细设计**：读 [references/criteria.md](references/criteria.md)，逐条回答「要回答」，按「合格」自检；判据交 `criteria-checker` 核对（见下）。照已有草稿按判据做检查，也走这个入口，只是不检查前置。逐条回答「要回答」时，需求与上层设计的事实以已有的依据为准：需求文档、非功能约束文档、架构设计、高层设计与宿主给的其它材料里写到的、主持设计时从人那里问来并确认的，都算依据；还没有依据的不补、不猜，也不把估计或推断写成已知事实，答案要用到时标明是假设或推断并写明缺什么。标假设只用于答案要用到、但不是判据本身要回答的那类事实；判据要回答的事实本身缺了（缺接口的调用方、缺状态由谁持有、缺约束数字这类）时不停在这里：从头做完整详细设计时写明缺什么，停下回需求环节或对应的全局设计阶段补齐；照已有草稿做检查时，写明缺什么，不替需求和上层设计补东西。

派 `criteria-checker` 核对判据：被审文档 `stages/stage-design-N.md`，判据文件 `references/criteria.md`，依据文档 `architecture-design.md`、`high-level-design.md`、`high-level-design/stage-N.md`、`nonfunctional-requirements.md`、`requirements.md`。派单方式、不符合项的分拣与判据导出照 `shared-skills:coding-workflow` 的「各阶段通用规则」第 1 条。

## 判据路径

[references/criteria.md](references/criteria.md)。

## 与其它技能的分界

模块边界、依赖方向、技术选型、部署形态归 `architecture-design`；跨组件跨模块的场景步骤段（数据流、通信协议、事务边界与失败流转）、场景清单、持久化与跨阶段数据约束归 `high-level-design`（高层设计不写字段名，字段名、类型、可选、缺省、序列化规则归本技能判据 8）；语言判据归当前项目自己的编码规范类技能（一个都没有才归 `language-idioms`），引用时写 `<技能名> <条目名或小节名>`；非功能约束的数字归 `nonfunctional-requirements`，本技能只写详细层怎么满足；需求本身归需求环节，本技能不补写。
