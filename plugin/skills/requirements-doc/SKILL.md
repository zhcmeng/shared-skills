---
name: requirements-doc
description: 当需求要整理成纯需求文档时使用；不整理非功能约束，非功能约束归 nonfunctional-requirements。
---

## 这门技能做什么

提供纯需求文档 `requirements.md` 的模板：宿主按模板的栏目整理需求。

只提供模板，不提供问题清单、不发起提问、不判定需求是否完整、不写文件。

## 怎么用

读取 [references/requirements-template.md](references/requirements-template.md)，按模板的栏目整理纯需求文档：核心流程栏用 mermaid 流程图，其余内容栏目按模板给的表头以表格给出。

整理时守住三条：

- 只写需求里已经写出的内容。某一栏需求里没给，就照实写「需求里没有给」，不替需求补情形，也不把验收时举的例子当成能力。
- 非功能约束不写进这份文档：响应时间、并发人数、重试次数这类数字归 `nonfunctional-requirements`。
- `Status` 栏写文档当前的状态：所在流程规定了状态怎么写就照流程填；没有状态上下文就留空，不猜，也不写「需求里没有给」。

写完文档后，在交用户核对（或批准）的对话回复里列出最多 3 个章节标题：挑用户读完就能决定这份文档是否通过的章节；项是文档里带标题的章节（含子小节）；只在一两节里有实质内容就给 1–2 节，不凑数；只有复述、格式的章节不给。不加「如果只审 3 项」这句说明，不加理由与位置；提示只在对话里，不写进文档。

（本段与 `Status` 栏说明在 `requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design` 四门技能里各有一份，同源；改其中一处时四处同步改。）

## 与其它技能的分界

非功能约束的问题清单与文档模板归 `nonfunctional-requirements`；本技能只管纯需求文档的结构。
