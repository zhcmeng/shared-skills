# 实施子阶段 3-1（Minor 默认修复与停问规则）Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按已批准设计在 `plugin/skills/coding-workflow/SKILL.md`「开发」第 5 条下加一条子项：执行实施计划时任务评审与最终评审报出的 Minor 默认全部修掉；只有修它要改上游文档时停下问用户、用户可只处理其中一部分；其余直接修；不处理的照原文记 deferred、列「Deferred minors」清单。

**Architecture:** 只在 `coding-workflow/SKILL.md` 第 196 行（「开发」第 5 条）后按 Spec 逐处改动 A 插入一行子项，其余文字不动；随后用 grep 断言与 `git diff` 验证。

**Tech Stack:** Markdown 技能文档、Bash（grep 断言）、Edit 工具。

**Spec:** `C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/stages/stage-design-3-1.md` 的「## The parts of the how they decided, as they decided them」中「逐处改动 A」、「## Constraints」与「## What's left to the builder」；引用链上的定稿：`C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/requirements.md` 的「## 范围内」的「默认修复全部 Minor」「停下问用户的条件」「用户可只处理其中一部分」「其余 Minor 直接修」「修复方式照原文」「落点」与「## 改动项与改动边界」「## 怎么算做完」、`C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/architecture-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/high-level-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/nonfunctional-requirements.md` 全文、`C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/issues/01-default-fix-minors.md` 的「## Answer」。

## Global Constraints

- 只改一个文件：`C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`；其它文件不改（版本号在阶段 4 改）。
- 逐处替换文字以 Spec 逐处改动 A 的替换范围与替换后文字为唯一来源，不加字、不改字。
- 只改 Spec 列出的位置（第 196 行后插入子项）；未列出的文字不动。
- 语言判据：本阶段补充技能清单（`mattpocock-skills:writing-for-agents`、`superpowers:writing-skills`）不含编码规范类技能，不指定外部语言判据来源；只改 Markdown 规则文本，不引用语言判据。
- 提交节奏：按宿主 `coding-workflow` 总则「阶段内不提交，到阶段结束才提交」，本 Task 不单独 `git commit`；全部 Task 与验证通过后随阶段 3 结束做一次本地提交（不加 AI 署名，不推送，只 `git add` 本需求文件，主目录保持 `main`）。本条覆盖 `writing-plans` 默认的任务级提交步骤。
- 文本规范：改后文件不含非 BMP 字符与 U+FE0F。

## Review Focus

1. 子项没挂在「开发」第 5 条下或缩进不对 → Task 1 Step 3 断言第 5 条原句仍在、子项行以 3 个空格加「- 执行实施计划时（」起头。
2. 漏掉停问条件，或把「停下问用户」写成对所有 Minor 适用 → Task 1 Step 3 断言含「只有修某个 Minor 要改上游文档时才停下问用户是否处理」与「修当前实施子阶段设计文档 `stages/stage-design-<子编号>.md`、实施计划、代码或测试的 Minor 直接修，不问用户」。
3. 把 ② 档排除在停问之外 → Task 1 Step 3 断言含「② 档保持 `frozen` 的同步修订」。
4. 用户不处理的 Minor 被写成转 `Ruling:` 或不记 deferred → Task 1 Step 3 断言含「没选的照原文记 `minor (deferred)`、列入收尾的「Deferred minors」清单、不转成 `Ruling:`」。
5. 把 superpowers 原文的修复细节重述进规则（如「二次复审」）→ Task 1 Step 3 断言全文不含「二次复审」。
6. 其它行被误改 → Task 1 Step 4 用 `git diff` 核对只在第 196 行处删 1 行、增 2 行。
7. 写入非 BMP 字符或 U+FE0F → Task 1 Step 3 用 `grep -P '[^\x00-\x{FFFF}]'` 断言无输出。

---

### Task 1: 在 `coding-workflow/SKILL.md`「开发」第 5 条下加 Minor 规则子项（A）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
- Test: Bash grep 断言（不落测试文件）。

**Interfaces:**
- Consumes: Spec 逐处改动 A 的替换范围原文与替换后文字。
- Produces: 改后的 `coding-workflow/SKILL.md`。

- [ ] **Step 1: 改动前核对行号与原文**

Run:

```bash
cd C:/Study/shared-skills
CW=plugin/skills/coding-workflow/SKILL.md
sed -n '196p' "$CW"
```

Expected: 第 196 行与 Spec 逐处改动 A 的替换范围逐字一致（以 `5. 实施子阶段写了设计文档的档位，` 起头，以 `不套状态字段。` 结尾）；不一致就停下报告。

- [ ] **Step 2: 用 Edit 加子项**

用 Edit 把第 196 行整行替换为 Spec 逐处改动 A 的「替换后」文字：原第 5 条整句不动，后跟换行与缩进 3 空格的子项行。匹配不到或匹配多处就停下报告并核对 Step 1。

- [ ] **Step 3: 验证改后文本**

Run:

```bash
cd C:/Study/shared-skills
CW=plugin/skills/coding-workflow/SKILL.md
grep -qF '5. 实施子阶段写了设计文档的档位，该实施子阶段设计文档经用户批准后，用 `superpowers:writing-plans` 写本实施子阶段实施计划，计划确认后执行；实施子阶段设计文档不设状态字段，以用户批准为准；实施计划路径为 `stages/stage-plan-<子编号>.md`（如 `stages/stage-plan-4-1.md`），不套状态字段。' "$CW" && \
grep -qF '   - 执行实施计划时（`superpowers:executing-plans` / `superpowers:subagent-driven-development`），任务评审与最终评审报出的 Minor 默认全部修掉（不再照原文记 `minor (deferred)` 不修），修复方式照 superpowers 原文的修复 pass。' "$CW" && \
grep -qF '只有修某个 Minor 要改上游文档时才停下问用户是否处理：要改 `requirements.md` 或 `nonfunctional-requirements.md`（按现行规则退回 `needs-info`，重新交用户确认），或要改已冻结的 `architecture-design.md`、`high-level-design.md`、`high-level-design/stage-N.md`（① 档退回 `draft`，或 ② 档保持 `frozen` 的同步修订）；用户可只处理其中一部分：选中的处理，没选的照原文记 `minor (deferred)`、列入收尾的「Deferred minors」清单、不转成 `Ruling:`。' "$CW" && \
grep -qF '修当前实施子阶段设计文档 `stages/stage-design-<子编号>.md`、实施计划、代码或测试的 Minor 直接修，不问用户。' "$CW" && \
! grep -q '二次复审' "$CW" && \
! grep -qP '[^\x00-\x{FFFF}]' "$CW" && \
! grep -qP '\x{FE0F}' "$CW" && \
echo TASK1_PASS || echo TASK1_FAIL
```

Expected: 输出 `TASK1_PASS`。出现 `TASK1_FAIL` 则按失败项对照 Spec 重新核对，改到通过。

- [ ] **Step 4: 改动范围核对**

Run:

```bash
git -C C:/Study/shared-skills diff --stat -- plugin/skills/coding-workflow/SKILL.md
git -C C:/Study/shared-skills diff -- plugin/skills/coding-workflow/SKILL.md
```

Expected: 只有 `coding-workflow/SKILL.md` 第 196 行后插入 1 行（numstat 1 / 0：原第 5 条整句未动 + 一行子项）；没有其它行被改。
