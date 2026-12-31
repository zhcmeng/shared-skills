---
name: high-level-design
description: 当要按阶段定跨组件、跨模块的场景步骤段、场景清单、跨场景、持久化与事务边界时使用；不负责单个模块内部的接口签名、字段与数据结构、算法（归 detailed-design），不负责模块划分、依赖方向、技术选型与部署形态（归 architecture-design）。
---

## 何时用

要做高层设计时；照已有草稿按判据做检查、把已经答好的内容按模板整理成正文时。

## 前置

只约束完整高层设计：功能与边界已定（`requirements.md` 的 `Status` 为 `ready`），非功能约束已过清单（`nonfunctional-requirements.md` 的 `Status` 为 `ready`），架构设计已冻结（`architecture-design.md` 的 `Status` 为 `frozen`）；写场景步骤段子文档时还要求总文档 `high-level-design.md` 的 `Status` 为 `frozen`。缺了就停下，不自行补写：两份需求文档没就绪回需求环节补齐；架构没冻结时照「与其它技能的分界」一节处理。停下时只说明哪一份没就绪、缺什么、这些缺口会用到哪些判据；不给出任何判据的答案，不对系统本身做高层判断（不认定哪些场景存在、不给组件顺序、协议、持久化或事务边界）。说明缺口会用到哪些判据时，只说缺口与判据的关系，不对缺口本身下结论——不认定消息方向、不认定参与组件、不认定数据落在哪里。

这里说的完整高层设计，指从头为一个系统做高层设计：阶段 2 写总文档 `high-level-design.md`，各开发阶段开工前写场景步骤段子文档 `high-level-design/stage-N.md`。照已有草稿按判据做检查、把已经答好的内容按模板整理成正文，都不检查前置：检查与整理用的是草稿和答案里已有的内容，不替需求或架构补东西。

## 产出

完整高层设计的产出是总文档 `high-level-design.md`（按模板的总文档栏目写）与场景步骤段子文档 `high-level-design/stage-N.md`（按模板的场景步骤段子文档栏目写）。文档和 `Status` 的写出者由宿主流程规定，本技能不写文件；`Status` 栏写文档当前的状态：取值由所在流程规定，所在流程规定了状态怎么写就照流程填；没有状态上下文就留空，不猜；本技能不规定取值，也不代填。

## 下一步

总文档与每份子文档各自经 `criteria-checker` 检查与用户批准、`Status` 走到 `frozen` 后，下一步由宿主流程规定：总文档冻结后，各开发阶段开工前写本阶段子文档；子文档冻结后再写该阶段的详细设计。

## 这门技能做什么

提供高层判据 14 条和总文档、场景步骤段子文档的模板；不发起对话、不接管流程、不写文件、不写状态字段。

## 怎么用

一个入口。

- **完整高层设计**：读 [references/criteria.md](references/criteria.md)，逐条回答「要回答」，按「合格」自检；整理总文档时读模板的总文档部分，整理子文档时读模板的场景步骤段子文档部分，按栏目写；判据交 `criteria-checker` 核对（见下）。照已有草稿按判据做检查、按模板整理已有答案，也走这个入口，只是不检查前置。逐条回答「要回答」时，事实以已有的依据为准：需求文档、非功能约束文档、架构文档与宿主给的其它材料里写到的、主持设计时从人那里问来并确认的，都算依据；还没有依据的不补、不猜，也不把估计或推断写成已知事实，答案要用到时标明是假设或推断并写明缺什么。标假设只用于答案要用到、但不是判据本身要回答的那类事实；判据要回答的事实本身缺了（缺触发方、缺参与组件、缺协议、缺约束数字这类）时不停在这里：从头做完整高层设计时写明缺什么，缺的是需求层的回需求环节补齐，缺的是架构层的照「与其它技能的分界」一节处理；照已有草稿做检查、按模板整理已有答案时，写明缺什么，不替需求或架构补东西。判据的「合格」、判据不适用时的写法、模式代价表与别层内容的处理，按 [references/criteria.md](references/criteria.md) 的总则和 [references/high-level-design-template.md](references/high-level-design-template.md) 的说明执行。

派 `criteria-checker` 核对判据：被审文档为总文档 `high-level-design.md` 或场景步骤段子文档 `high-level-design/stage-N.md`，判据文件 `references/criteria.md`，适用文档规则照 `references/criteria.md` 总则；依据文档：总文档给 `requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`，场景子文档给被审子文档、总文档 `high-level-design.md`、`requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`。派单方式、不符合项的分拣与判据导出照 `shared-skills:coding-workflow` 的「各阶段通用规则」第 1 条。

写完文档后，在交用户核对（或批准）的对话回复里列出最多 3 个章节标题：挑用户读完就能决定这份文档是否通过的章节；项是文档里带标题的章节（含子小节）；只在一两节里有实质内容就给 1–2 节，不凑数；只有复述、格式的章节不给。不适用时写的结论文档不给。不加「如果只审 3 项」这句说明，不加理由与位置；提示只在对话里，不写进文档。

（本段与 `Status` 栏说明在 `requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design` 四门技能里各有一份，同源；改其中一处时四处同步改。）

## 判据与模板路径

判据：[references/criteria.md](references/criteria.md)；模板：[references/high-level-design-template.md](references/high-level-design-template.md)。

## 与其它技能的分界

模块划分、依赖方向、变化范围、技术选型与部署形态归 `architecture-design`；场景中单个模块的内部处理逻辑（接口签名与参数、模块内部的数据结构、字段名与类型与可选与缺省及序列化规则、状态转换、算法与判断顺序、错误处理细节）归 `detailed-design`（字段名等归其判据 8），高层设计不写字段名；非功能约束的数字归 `nonfunctional-requirements`，本技能只写数据流、协议与持久化上的应对。遇到架构层的内容（架构文档里没有的组件、与架构文档不一致、架构未冻结）时只说明这一项归架构层、本层不处理；不替架构层定内容，不给架构层提建议或改法。
