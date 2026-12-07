---
name: detailed-design
description: 当要定某个模块的接口输入输出、数据结构、状态转换、算法与判断顺序、错误处理或可测试的行为边界时使用；设计类决策票需要详细层问题清单时也用。
---

## 何时用

要做功能切片的详细设计时；设计类决策票需要详细层问题清单时；照已有草稿按判据做检查时。

## 前置

只约束完整详细设计：功能与边界已定（`requirements.md` 的 `Status` 为 `ready`），非功能约束已过清单（`nonfunctional-requirements.md` 的 `Status` 为 `ready`），`architecture-design.md` 与 `high-level-design.md` 的 `Status` 都是 `frozen`。缺了就停下，回需求环节或对应的全局设计阶段补齐，不自行补写需求，不自行补写全局设计。停下时只说明哪一份没就绪、缺什么、这些缺口会用到哪些判据；不给出任何判据的答案，不对系统本身做设计判断（不认定接口长什么样，不给数据结构、状态划分、算法）。说明缺口会用到哪些判据时，只说缺口与判据的关系，不对缺口本身下结论——不认定某个接口归哪个模块，不认定状态由谁持有，不认定某段处理属于哪个场景步骤。

这里说的完整详细设计，指从头为一个功能切片做详细设计。照已有草稿按判据做检查，不检查前置：检查用的是草稿里已有的内容，不替需求和上层设计补东西。

设计类决策票只取问题清单时不检查前置：这种调用发生在 wayfinder 阶段，那时需求文档和全局设计文档通常还不存在。

## 产出

完整详细设计的产出是 `stages/stage-design-N.md`，由 `superpowers:brainstorming` 写；本技能不提供模板、不规定栏目和顺序、不写文件、不加状态字段。

只取问题清单时不产出文档。

## 下一步

设计文档经 builder check 与用户核对、获批后，由 `superpowers:writing-plans` 写阶段实施计划。发现要改架构或高层设计时，先回对应阶段改全局文档、重新检查并冻结，再回来更新本设计。

## 这门技能做什么

提供详细层判据 16 条；不发起对话、不接管流程、不写文件、不写状态字段。

## 怎么用

两个入口。

- **完整详细设计**：读 [references/criteria.md](references/criteria.md)，逐条回答「要回答」，按「合格」自检；判据整条交给 builder check（见下）。照已有草稿按判据做检查，也走这个入口，只是不检查前置。逐条回答「要回答」时，需求与上层设计的事实以已有的依据为准：需求文档、非功能约束文档、架构设计、高层设计与宿主给的其它材料里写到的、主持设计时从人那里问来并确认的，都算依据；还没有依据的不补、不猜，也不把估计或推断写成已知事实，答案要用到时标明是假设或推断并写明缺什么。标假设只用于答案要用到、但不是判据本身要回答的那类事实；判据要回答的事实本身缺了（缺接口的调用方、缺状态由谁持有、缺约束数字这类）时不停在这里：从头做完整详细设计时写明缺什么，停下回需求环节或对应的全局设计阶段补齐；照已有草稿做检查时，写明缺什么，不替需求和上层设计补东西。
- **只取问题清单（设计类决策票）**：只读 [references/criteria.md](references/criteria.md)，列出 16 条的「要回答」；不检查前置、不写文档。

builder check 指 `superpowers:brainstorming` 的那一步。判据怎么交给 builder check：把 `references/criteria.md` 的 16 条整条交给 builder check 作为额外输入，按条目名引用，不另行整理成别的格式；一并给出判据要核对的文档的路径——`architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md`，builder check 只读它们核对，不修改它们。builder check 自带的判据是「能不能照着做」，这 16 条补上「是否符合详细层判据」。

## 判据路径

[references/criteria.md](references/criteria.md)。

## 与其它技能的分界

模块边界、依赖方向、技术选型、部署形态归 `architecture-design`；跨组件跨模块的完整场景数据流、通信协议、数据库结构、持久化与事务边界归 `high-level-design`；语言惯例归 `language-idioms`，引用时写条目名；非功能约束的数字归 `nonfunctional-requirements`，本技能只写详细层怎么满足；需求本身归需求环节，本技能不补写。
