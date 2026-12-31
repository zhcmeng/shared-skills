---
name: architecture-design
description: 当要定系统边界、模块划分、依赖方向、变化范围或技术与部署约束时使用；不负责跨组件、跨模块的场景步骤段与持久化、事务边界（归 high-level-design），不负责单个模块内部的接口签名、数据结构与算法（归 detailed-design），不负责非功能约束的数字（归 nonfunctional-requirements）。
---

## 何时用

要做架构设计时；照已有草稿按判据做检查、把已经答好的内容按模板整理成正文时。

## 前置

只约束完整架构设计：功能与边界已定（`requirements.md` 的 `Status` 为 `ready`），非功能约束已过清单（`nonfunctional-requirements.md` 的 `Status` 为 `ready`）。缺了就停下，回需求环节补齐，不自行补写需求。停下时只说明哪一份没就绪、缺什么、这些缺口会用到哪些判据；不给出任何判据的答案，不对系统本身做架构判断（不认定哪些流程是变化点，不给模块划分、依赖方向、技术选型、部署形态）。说明缺口会用到哪些判据时，只说缺口与判据的关系，不对缺口本身下结论——不认定交互方向（出向、入向），不认定交互方，不认定功能归属哪个模块。

这里说的完整架构设计，指从头为一个系统做架构设计。照已有草稿按判据做检查、把已经答好的内容按模板整理成正文，都不检查前置：检查与整理用的是草稿和答案里已有的内容，不替需求补东西。

## 产出

完整架构设计的产出是 `architecture-design.md`，按模板栏目写。文档和 `Status` 的写出者由宿主流程规定，本技能不写文件；`Status` 栏写文档当前的状态：所在流程规定了状态怎么写就照流程填；没有状态上下文就留空，不猜；本技能不规定取值，也不代填。

## 下一步

完整架构设计经 `criteria-checker` 检查与用户批准、`Status` 走到 `frozen` 后的下一步由宿主流程规定。

## 这门技能做什么

提供架构层判据 14 条和 `architecture-design.md` 的模板；不发起对话、不接管流程、不写文件、不写状态字段。

## 怎么用

一个入口。

- **完整架构设计**：读 [references/criteria.md](references/criteria.md)，逐条回答「要回答」，按「合格」自检；整理文档时读模板，按栏目写；判据交 `criteria-checker` 核对（见下）。照已有草稿按判据做检查、按模板整理已有答案，也走这个入口，只是不检查前置。逐条回答「要回答」时，需求事实以已有的依据为准：需求文档、非功能约束文档与宿主给的其它材料里写到的、主持设计时从人那里问来并确认的，都算依据；还没有依据的不补、不猜，也不把估计或推断写成已知事实，答案要用到时标明是假设或推断并写明缺什么。标假设只用于答案要用到、但不是判据本身要回答的那类事实；判据要回答的需求事实本身缺了（缺交互方、缺外部系统、缺约束数字这类）时不停在这里：从头做完整架构设计时写明缺什么，停下回需求环节补齐；照已有草稿做检查、按模板整理已有答案时，写明缺什么，不替需求补东西。判据的「合格」、判据不适用时的写法、模式代价表与别层内容的处理，按 [references/criteria.md](references/criteria.md) 的总则和 [references/architecture-design-template.md](references/architecture-design-template.md) 的说明执行。

派 `criteria-checker` 核对判据：被审文档 `architecture-design.md`，判据文件 `references/criteria.md`，依据文档 `requirements.md`、`nonfunctional-requirements.md`。派单方式、不符合项的分拣与判据导出照 `shared-skills:coding-workflow` 的「各阶段通用规则」第 1 条。

写完文档后，在交用户核对（或批准）的对话回复里列出最多 3 个章节标题：挑用户读完就能决定这份文档是否通过的章节；项是文档里带标题的章节（含子小节）；只在一两节里有实质内容就给 1–2 节，不凑数；只有复述、格式的章节不给。不适用时写的结论文档不给。不加「如果只审 3 项」这句说明，不加理由与位置；提示只在对话里，不写进文档。

（本段与 `Status` 栏说明在 `requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design` 四门技能里各有一份，同源；改其中一处时四处同步改。）

## 判据与模板路径

判据：[references/criteria.md](references/criteria.md)；模板：[references/architecture-design-template.md](references/architecture-design-template.md)。

## 与其它技能的分界

按时间顺序的完整业务流程、数据库结构、通信协议归 `high-level-design`；公开接口的签名与输入输出、数据结构、模块内部的算法和状态转换归 `detailed-design`；非功能约束的数字归 `nonfunctional-requirements`，本技能只写架构上的应对。
