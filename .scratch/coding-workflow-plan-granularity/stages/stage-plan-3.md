# 阶段 3 实施计划：把 plan.md 的阶段拆分判据改细并补调整依据

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按决策票 01、02 与阶段 3 设计，改 `plugin/skills/coding-workflow/SKILL.md` 两处：第 4 节「写 `plan.md`」第一段换成新拆分判据（含三条核对形态与阶段划分调整依据），第 3 节总流程图 `plan.md` 行换成新简写。

**Architecture:** 两处独立文本替换：先改第 4 节第一段，再改第 3 节流程图一行，最后全文核对旧句已消失、新句在位并跑链接检查与仓库校验。

**Tech Stack:** Markdown（`SKILL.md`）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/coding-workflow-plan-granularity/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`；不改 `references/plan.md`、`checks/verify.d/95-coding-workflow-skill.sh`、`evals/coding-workflow-rules/`、其他技能与 `docs/`。
- 新文本逐字照 `stages/stage-design-3.md`「逐处改动」的两段原文写入；原职责边界与适用性判断两句保留原文，不改写。
- 不改第 4 节其余段落（「有测评时」「类型」「五个栏目」等）与第 3 节流程图其它行。
- 本阶段不改版本号（阶段 5 抬 1.46.2 → 1.46.3）；不建测评阶段、不跑测评。
- 本次改动是 Markdown 文档，不涉及代码，没有适用的 `language-idioms` 条目，不引用语言判据。

## Review Focus

- 原职责边界与适用性判断两句被删或被改写：第 4 节第一段末段必须仍含原句「各层职责边界：架构层是系统边界、模块划分、依赖方向、变化范围、技术与部署约束；高层设计层是跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。拆阶段时同时按各层职责边界判断阶段 1、阶段 2 是否适用：判断与依据写进该阶段的「目的」，用户确认；不适用时走图里的「不适用」分支，写法见第 5 节架构设计段、高层设计段。」
- 调整依据漏写：第 4 节第一段必须含「同一个功能切片只占一个阶段，不拆成多个阶段。零散的措辞修改或整理不单独成阶段，按同一份文档合在一个阶段。」
- 旧合并规则残留：`SKILL.md` 全文不得再出现「执行上分先后、设计上无关的合并为一个阶段」。
- 第 3 节流程图行改坏：`plan.md` 行只改括号里文字，行首无缩进的形态与其它行不动；旧流程图行「按设计依赖拆成阶段；同时判断」不再出现。
- 改到范围外文件：`git diff --name-only` 只应列出 `plugin/skills/coding-workflow/SKILL.md`。

---

### Task 1: 替换第 4 节「写 `plan.md`」第一段

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（第 4 节「写 `plan.md`」下第一段，第 123 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 1 条；决策票 01 的 Answer。
- Produces: 第 4 节第一段的四段加三项列表（拆分判据、调整依据、三条核对形态、职责边界与适用性判断）；Task 3 的全文核对依赖它。

- [ ] **Step 1: 把第 123 行整段替换为以下四段加三项列表**

替换后的内容（段与段之间空一行）：

```markdown
把已定决策按设计依赖拆成阶段，写 `plan.md`（阶段计划）。设计依赖指后一阶段的设计必须知道前一阶段的设计结论，它决定阶段的先后顺序。

每个开发阶段只放一个功能切片（能独立设计、实施、验收的改动单元），一份设计文档、一份实施计划、一次评审。同一功能切片内部必须串行的设计部分留在同一阶段；同一个功能切片只占一个阶段，不拆成多个阶段。零散的措辞修改或整理不单独成阶段，按同一份文档合在一个阶段。阶段 1、2 是全局设计阶段，不受这条限制。

阶段是否拆够细看三条：
- 目的只写一个要达成的结果；
- 完成判据只对应这个结果的可独立验收条件；
- 同一阶段不出现两个互不相关的交付物或改动面。

各层职责边界：架构层是系统边界、模块划分、依赖方向、变化范围、技术与部署约束；高层设计层是跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。拆阶段时同时按各层职责边界判断阶段 1、阶段 2 是否适用：判断与依据写进该阶段的「目的」，用户确认；不适用时走图里的「不适用」分支，写法见第 5 节架构设计段、高层设计段。
```

- [ ] **Step 2: 核对新判据关键句在位、旧合并句已删**

Run: `grep -F -c "同一个功能切片只占一个阶段，不拆成多个阶段。零散的措辞修改或整理不单独成阶段，按同一份文档合在一个阶段。" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "执行上分先后、设计上无关的合并为一个阶段" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

- [ ] **Step 3: 核对三条核对形态与原文保留句在位**

Run: `grep -F -c "阶段是否拆够细看三条：" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "拆阶段时同时按各层职责边界判断阶段 1、阶段 2 是否适用：判断与依据写进该阶段的「目的」，用户确认；不适用时走图里的「不适用」分支，写法见第 5 节架构设计段、高层设计段。" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

---

### Task 2: 替换第 3 节总流程图 `plan.md` 行

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（第 3 节总流程图 `plan.md` 行，第 45 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 2 条；决策票 02 的 Answer。
- Produces: 第 3 节总流程图的 `plan.md` 简写行；Task 3 的全文核对依赖它。

- [ ] **Step 1: 把第 3 节 `plan.md` 行替换为新简写**

把：

```text
plan.md（阶段计划：按设计依赖拆成阶段；同时判断阶段 1、阶段 2 是否适用）
```

改为：

```text
plan.md（阶段计划：按设计依赖排阶段，每个开发阶段一个功能切片；同时判断阶段 1、阶段 2 是否适用）
```

- [ ] **Step 2: 核对新简写在位、旧简写消失**

Run: `grep -F -n "plan.md（阶段计划：按设计依赖排阶段，每个开发阶段一个功能切片；同时判断阶段 1、阶段 2 是否适用）" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 恰好 1 行命中，在第 45 行

Run: `grep -F -c "按设计依赖拆成阶段；同时判断" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

---

### Task 3: 全文核对与仓库校验

**Files:**
- Verify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: Task 1、Task 2 的改动结果。
- Produces: 阶段 3 完成判据所需的核对结果。

- [ ] **Step 1: 确认改动只落在 `SKILL.md` 的两处**

Run: `git -C C:/Study/shared-skills diff --name-only -- plugin/skills/coding-workflow`
Expected: 只输出 `plugin/skills/coding-workflow/SKILL.md`

Run: `git -C C:/Study/shared-skills diff --stat -- plugin/skills/coding-workflow/SKILL.md`
Expected: 只有 1 个文件改动，`1 file changed`；行数增量与两处文本替换一致（两处都在该文件内）

Run: `git -C C:/Study/shared-skills diff -- plugin/skills/coding-workflow/SKILL.md`
Expected: 只有第 45 行与第 123 行两处 hunk，无其它 hunk；其它文件无改动（`git -C C:/Study/shared-skills status --short` 里新增的 `.scratch/` 不计入代码改动）

- [ ] **Step 2: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`
Expected: `检查了 2 个 Markdown 文件、0 条本地链接：没有坏链，0 条占位符（跳过）。`

- [ ] **Step 3: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh --changed`
Expected: 全部通过，输出里没有 `FAIL`

- [ ] **Step 4: 报告结果**

在对话里报告 Task 1–3 的核对结果（哪些检查通过、diff 是哪两处）；阶段 3 完成后再更新 `plan.md` 的阶段 3 完成记录。
