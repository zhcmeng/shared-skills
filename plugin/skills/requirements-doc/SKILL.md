---
name: requirements-doc
description: 当需求要整理成纯需求文档时使用。
---

## 这门技能做什么

提供纯需求文档 `requirements.md` 的模板：九个栏目，宿主按栏目整理需求。

只提供模板，不提供问题清单、不发起提问、不判定需求是否完整、不写文件。

## 怎么用

读取 [references/requirements-template.md](references/requirements-template.md)，按它的九个栏目整理纯需求文档：除 Status 外，每栏按模板给的表头以表格给出。

整理时守住三条：

- 只写需求里已经写出的内容。八个需求栏目里某一栏需求里没给，就照实写「需求里没有给」，不替需求补情形，也不把验收时举的例子当成能力。
- 非功能约束不写进这份文档：响应时间、并发人数、重试次数这类数字归 `nonfunctional-requirements`。
- `Status` 栏写文档当前的状态：所在流程规定了状态怎么写就照流程填；没有状态上下文就留空，不猜，也不写「需求里没有给」。

## 模板路径

`references/requirements-template.md`

## 与其它技能的分界

非功能约束的问题清单与文档模板归 `nonfunctional-requirements`；本技能只管纯需求文档的结构。
