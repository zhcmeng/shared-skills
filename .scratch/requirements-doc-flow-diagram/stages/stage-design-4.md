# 阶段 4 设计：SKILL.md 同步规则并修掉三条旧问题

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；非功能：[nonfunctional-requirements.md](../nonfunctional-requirements.md)（`ready`）。

## Intent and the why

按 `requirements.md` 的范围内与改动项，改 `plugin/skills/requirements-doc/SKILL.md`：让正文规则与阶段 3 的新模板一致（核心流程栏用 mermaid 流程图、其余栏目按模板给的表头以表格给出；正文不写死栏目数量），并修掉 skill-judge 的 3 条旧问题（description 补反向边界、栏目数写死、删重复的「模板路径」一节）。本次只改这一份 `SKILL.md`，`requirements-template.md` 已在阶段 3 改完。

## Goals, non-goals, anti-goals

**Goals**

- 第 14 行「怎么用」的规则改为：「核心流程栏用 mermaid 流程图，其余栏目按模板给的表头以表格给出」；「按它的九个栏目」改为按模板的栏目说。
- description 补反向边界：不整理非功能约束，非功能约束归 `nonfunctional-requirements`。
- 正文不写死栏目数量：第 8 行「九个栏目」、第 14 行「按它的九个栏目」、第 18 行「八个需求栏目」三处去掉数字，改成按模板的栏目说。第 18 行的「八个需求栏目」在模板变十栏目后也不再对（十个栏目除 Status 外是九个内容栏目），随「不写死栏目数量」一并去掉数字。
- 删「模板路径」一节（第 22–25 行），模板路径只在「怎么用」里出现一次。
- 其余正文不动。

**设计范围**（判据 1）

本次设计的是 `plugin/skills/requirements-doc/SKILL.md` 的正文文本改动。`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有场景与步骤可对应；这是文档改动，没有代码模块、接口与数据结构。

**Non-goals**

- 不改 `references/requirements-template.md`（阶段 3 已改完）。
- 不改 `nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`coding-workflow` 等其他技能的模板与正文。
- 不改 `evals/`、`checks/`、已有 `.scratch/` 文档；不改版本号（阶段 5 统一 1.46.3 → 1.46.4）；不建测评阶段、不跑测评。

**Anti-goals**

- description 写成步骤摘要或把正文规则搬进去；只写反向边界。
- 把「九个」改成「十个」仍写死数字（需求要的是正文不写死栏目数量）。
- 删「模板路径」一节时连带删掉「怎么用」里的链接，或留下多余空行/空标题。
- 改动「整理时守住三条」的其余文字、「只提供模板」句或「与其它技能的分界」一节。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接；本设计不修改全局设计文档。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 是 `Status: ready` 的不适用结论文档，没有数据规模、性能上限、并发与超时、资源边界、失败与重试的约束要应对。
- 语言判据：本次改的是 Markdown 技能正文，不涉及代码，`shared-skills:language-idioms` 无适用条目，设计不引用语言判据。
- 文本用平白中文；沿用需求文档的用词（「核心流程」「模板」「栏目」）；不出现模式名或设计手法名（判据 14）。
- 判据 15（层级分界）：不补需求，不改全局设计，不写别层内容，不写函数体与测试代码。
- 行号：以下引用的行号指改动前的 `plugin/skills/requirements-doc/SKILL.md`（共 29 行）。

## Approaches

**做法 A（采用）：逐处最小文本替换加删一节，共五处。**

第 3 行 description、第 8 行、第 14 行、第 18 行各替换该行文字，删第 22–25 行「模板路径」一节。理由：需求与 skill-judge 问题都指到了具体行；其余正文不动，改动面清楚。

**做法 B（不采用）：重写整份 `SKILL.md`。**

不取：其余正文（「整理时守住三条」「与其它技能的分界」等）没有需求要改，重写会超出改动面并把没要求改的措辞带进来。

**做法 C（不采用）：把栏目数从「九个」改成「十个」，保留数字。**

不取：需求与 skill-judge 问题 2 的改法是「正文不写死栏目数量，改成按模板的栏目说」；写「十个」下次改模板栏目数仍要同步改 `SKILL.md`。

**落点：仓库工作区。** 改 `plugin/skills/requirements-doc/SKILL.md`；本阶段的设计文档与实施计划放在 `.scratch/requirements-doc-flow-diagram/stages/` 下。

## The parts of the how they decided, as they decided them

**接口**

不适用。判据 3（公开接口清单）、判据 4（输入输出契约）、判据 5（错误表达）、判据 6（并发安全）、判据 7（接口宽度）均不适用：本次改的是 Markdown 技能正文的文字，没有代码接口、公开符号或跨模块调用。

**数据结构与状态**

不适用。判据 8（数据结构）、判据 9（状态与转换）不适用：没有数据结构、没有状态机；不改 `Status` 栏规则。

**处理逻辑与错误**

判据 10（算法与判断顺序）——实施顺序：

1. 第 3 行 description 按「逐处改动」第 1 条替换。
2. 第 8 行按第 2 条替换（去「九个栏目」）。
3. 第 14 行按第 3 条替换（去「九个」并把表格规则改为核心流程栏用 mermaid 流程图）。
4. 第 18 行按第 4 条替换（去「八个需求栏目」的「八个」）。
5. 删掉第 22–25 行「模板路径」一节，按第 5 条。
6. 核对：`grep -F -n '九个' 该文件` 无结果；`grep -F -n '八个' 该文件` 无结果；`grep -F -n '模板路径' 该文件` 无结果；`grep -F -c 'requirements-template.md' 该文件` 为 1（只在「怎么用」的链接里）；`grep -F -c '核心流程栏用 mermaid 流程图' 该文件` 为 1；`grep -F -c '不整理非功能约束' 该文件` 为 1。
7. 跑 `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/requirements-doc` 与 `bash checks/verify.sh --changed`。

判据 11（错误处理）不适用：文档文字改动没有运行时错误、重试与状态；措辞照设计定稿，不自行加内容。

**抽象**

判据 12（模块内部抽象）不适用：没有代码抽象、没有预留扩展点、没有配置项。

**逐处改动**

### 1. 第 3 行 description

原文：

```text
description: 当需求要整理成纯需求文档时使用。
```

改为：

```text
description: 当需求要整理成纯需求文档时使用；不整理非功能约束，非功能约束归 nonfunctional-requirements。
```

### 2. 第 8 行

原文：

```text
提供纯需求文档 `requirements.md` 的模板：九个栏目，宿主按栏目整理需求。
```

改为：

```text
提供纯需求文档 `requirements.md` 的模板：宿主按模板的栏目整理需求。
```

### 3. 第 14 行

原文：

```text
读取 [references/requirements-template.md](references/requirements-template.md)，按它的九个栏目整理纯需求文档：除 Status 外，每栏按模板给的表头以表格给出。
```

改为：

```text
读取 [references/requirements-template.md](references/requirements-template.md)，按模板的栏目整理纯需求文档：核心流程栏用 mermaid 流程图，其余栏目按模板给的表头以表格给出。
```

### 4. 第 18 行

原文：

```text
- 只写需求里已经写出的内容。八个需求栏目里某一栏需求里没给，就照实写「需求里没有给」，不替需求补情形，也不把验收时举的例子当成能力。
```

改为：

```text
- 只写需求里已经写出的内容。需求栏目里某一栏需求里没给，就照实写「需求里没有给」，不替需求补情形，也不把验收时举的例子当成能力。
```

### 5. 删「模板路径」一节（第 22–25 行）

删掉：

```text
## 模板路径

`references/requirements-template.md`

```

删后第 20 行与 `## 与其它技能的分界`（原第 26 行）之间留一个空行。

### 6. 不改的地方

- 「只提供模板，不提供问题清单、不发起提问、不判定需求是否完整、不写文件。」（第 10 行）不改。
- 「整理时守住三条」的第 1、3 条与第 2 条除「八个」以外的文字不改。
- 「与其它技能的分界」一节不改。
- `references/requirements-template.md`、其他技能、`evals/`、`checks/`、版本号不改。

## What's left to the builder

- 五处改动照上面的定稿逐字写入（标点、反引号不改字）；第 5 条删掉后确认「怎么用」一节与「与其它技能的分界」之间只有一个空行。
- `grep -F -n '九个'`、`grep -F -n '八个'`、`grep -F -n '模板路径'` 都应无结果；`grep -F -c 'requirements-template.md'` 应为 1。
- `grep -F -c '核心流程栏用 mermaid 流程图'` 应为 1；`grep -F -c '不整理非功能约束'` 应为 1。
- 跑 `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/requirements-doc` 与 `bash checks/verify.sh --changed`，都应通过。
- 改完检查 `git diff` 只含 `plugin/skills/requirements-doc/SKILL.md` 的改动（外加本阶段的阶段设计与实施计划文件）；`requirements-template.md` 的改动属于阶段 3，不再动。
