# 阶段 4 实施计划：SKILL.md 同步规则并修掉三条旧问题

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `stages/stage-design-4.md` 的「逐处改动」五处，改 `plugin/skills/requirements-doc/SKILL.md`：description 补反向边界、正文三处去栏目数量数字并同步核心流程用图规则、删「模板路径」一节。

**Architecture:** 五处各自独立的文本替换与删除：先改 description，再改第 8、14、18 行的栏目数量与规则，再删「模板路径」一节，最后用 grep、链接检查与仓库校验核对结果。

**Tech Stack:** Markdown（`SKILL.md`）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/requirements-doc-flow-diagram/stages/stage-design-4.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`；不改 `references/requirements-template.md`（阶段 3 已改）、其他技能、`evals/`、`checks/`、版本号、已有 `.scratch/` 文档。
- 五处改动逐字照 `stages/stage-design-4.md`「逐处改动」第 1–5 条写入；其余正文不动。
- 本阶段不改版本号（阶段 5 抬 1.46.3 → 1.46.4）；不建测评阶段、不跑测评。
- 本次改 Markdown 技能正文，不涉及代码，没有适用的 `language-idioms` 条目，不引用语言判据。
- 行号按改动前的 `SKILL.md`（共 29 行）看：第 3 行是 description，第 8 行是「九个栏目」句，第 14 行是「怎么用」规则句，第 18 行是「八个需求栏目」句，第 22–25 行是「模板路径」一节，第 26 行是 `## 与其它技能的分界`。

## Review Focus

- 把「九个」改成「十个」仍写死数字：正文不得再出现「九个」「八个」「十个」这类栏目数量写法，改成按模板的栏目说。
- description 写成步骤摘要或把正文规则搬进去：description 只留「当需求要整理成纯需求文档时使用；不整理非功能约束，非功能约束归 nonfunctional-requirements。」。
- 第 18 行「八个需求栏目」漏改：模板变十栏目后该数字不再对，必须随「不写死栏目数量」一并去数字。
- 「怎么用」规则只改了核心流程用图、没删旧句「除 Status 外」或漏了「其余」：新句应是「核心流程栏用 mermaid 流程图，其余栏目按模板给的表头以表格给出。」，旧句不再出现。
- 删「模板路径」一节时误删「怎么用」里的链接或留下空标题、多余空行：`requirements-template.md` 在全文只见 1 次；`## ` 标题只剩三个（这门技能做什么、怎么用、与其它技能的分界）。
- 改到范围外文件：`git diff --name-only -- plugin/skills/requirements-doc` 只列 `SKILL.md` 与阶段 3 的 `requirements-template.md`，无其它文件。

---

### Task 1: description 补反向边界（第 3 行）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`（第 3 行）

**Interfaces:**
- Consumes: `stages/stage-design-4.md`「逐处改动」第 1 条。
- Produces: 新的 description（含反向边界）；Task 4 核对依赖它。

- [ ] **Step 1: 把第 3 行替换为新 description**

原文：

```text
description: 当需求要整理成纯需求文档时使用。
```

改为：

```text
description: 当需求要整理成纯需求文档时使用；不整理非功能约束，非功能约束归 nonfunctional-requirements。
```

- [ ] **Step 2: 核对新 description 在位**

Run: `grep -F -c "description: 当需求要整理成纯需求文档时使用；不整理非功能约束，非功能约束归 nonfunctional-requirements。" C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: `1`

Run: `grep -F -c "不整理非功能约束" C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: `1`

---

### Task 2: 正文去栏目数量数字并同步核心流程用图规则（第 8、14、18 行）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`（第 8、14、18 行）

**Interfaces:**
- Consumes: `stages/stage-design-4.md`「逐处改动」第 2、3、4 条。
- Produces: 「这门技能做什么」句、「怎么用」规则句、「整理时守住三条」第 1 条去数字后的文字；Task 4 核对依赖它。

- [ ] **Step 1: 替换第 8 行**

原文：

```text
提供纯需求文档 `requirements.md` 的模板：九个栏目，宿主按栏目整理需求。
```

改为：

```text
提供纯需求文档 `requirements.md` 的模板：宿主按模板的栏目整理需求。
```

- [ ] **Step 2: 替换第 14 行**

原文：

```text
读取 [references/requirements-template.md](references/requirements-template.md)，按它的九个栏目整理纯需求文档：除 Status 外，每栏按模板给的表头以表格给出。
```

改为：

```text
读取 [references/requirements-template.md](references/requirements-template.md)，按模板的栏目整理纯需求文档：核心流程栏用 mermaid 流程图，其余栏目按模板给的表头以表格给出。
```

- [ ] **Step 3: 替换第 18 行**

原文：

```text
- 只写需求里已经写出的内容。八个需求栏目里某一栏需求里没给，就照实写「需求里没有给」，不替需求补情形，也不把验收时举的例子当成能力。
```

改为：

```text
- 只写需求里已经写出的内容。需求栏目里某一栏需求里没给，就照实写「需求里没有给」，不替需求补情形，也不把验收时举的例子当成能力。
```

- [ ] **Step 4: 核对数字消失、新句在位**

Run: `grep -F -c "九个" C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: `0`

Run: `grep -F -c "八个" C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: `0`

Run: `grep -F -c "十个" C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: `0`

Run: `grep -F -c "核心流程栏用 mermaid 流程图，其余栏目按模板给的表头以表格给出。" C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: `1`

Run: `grep -F -c "除 Status 外" C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: `0`

Run: `grep -F -c "宿主按模板的栏目整理需求。" C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: `1`

Run: `grep -F -c "需求栏目里某一栏需求里没给" C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: `1`

---

### Task 3: 删「模板路径」一节（第 22–25 行）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`（第 22–25 行）

**Interfaces:**
- Consumes: `stages/stage-design-4.md`「逐处改动」第 5 条。
- Produces: 删去「模板路径」一节后的 `SKILL.md`（「怎么用」后直接是「与其它技能的分界」）；Task 4 核对依赖它。

- [ ] **Step 1: 删掉「模板路径」整节**

删掉：

```text
## 模板路径

`references/requirements-template.md`

```

删后第 20 行与 `## 与其它技能的分界` 之间留一个空行。

- [ ] **Step 2: 核对节已删、链接只剩一处、标题只剩三个**

Run: `grep -F -c "模板路径" C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: `0`

Run: `grep -F -c "requirements-template.md" C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: `1`

Run: `grep -n "^## " C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
Expected: 3 行，顺序为「这门技能做什么」「怎么用」「与其它技能的分界」

---

### Task 4: 全文核对与仓库校验

**Files:**
- Verify: `C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`

**Interfaces:**
- Consumes: Task 1、Task 2、Task 3 的改动结果。
- Produces: 阶段 4 完成判据所需的核对结果。

- [ ] **Step 1: 确认改动只落在 `SKILL.md`（加上阶段 3 的 `requirements-template.md`）**

Run: `git -C C:/Study/shared-skills diff --name-only -- plugin/skills/requirements-doc`
Expected: 只列出 `plugin/skills/requirements-doc/references/requirements-template.md`（阶段 3）与 `plugin/skills/requirements-doc/SKILL.md`（本阶段）

Run: `git -C C:/Study/shared-skills diff -- plugin/skills/requirements-doc/SKILL.md`
Expected: 只有 description、第 8 行、第 14 行、第 18 行、删「模板路径」这几处 hunk，无其它 hunk

- [ ] **Step 2: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/requirements-doc`
Expected: `检查了 2 个 Markdown 文件、1 条本地链接：没有坏链，0 条占位符（跳过）。`

- [ ] **Step 3: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh --changed`
Expected: 全部通过，输出里没有 `FAIL`

- [ ] **Step 4: 报告结果**

在对话里报告 Task 1–4 的核对结果（哪些检查通过、diff 是哪几处）；阶段 4 完成后更新 `plan.md` 的阶段 4 完成记录。
