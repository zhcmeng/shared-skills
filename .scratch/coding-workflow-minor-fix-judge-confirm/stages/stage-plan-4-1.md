# 实施子阶段 4-1（skill-judge 反馈后交用户确认与版本号）Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按已批准设计改 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`：skill-judge 返回问题清单后不自动修改，交用户按编号选要修的（可只修一部分或全不修）、只修选中的；复审报出的新问题同样交用户确认再修；阶段完成判据改为「用户选中的都修完，且复审判定没有待定的新引入问题」；并把两处版本号抬至 `1.46.30`。

**Architecture:** 在 `skill-judge-dispatch.md` 按 Spec A–D 逐处最小改写（「阶段规则」第 2、3 条、「复审」、「结束条件」），再按 E 改两处版本号；随后用 grep 断言、`git diff` 与 `checks/verify.sh` 验证。

**Tech Stack:** Markdown 技能文档、Bash（grep 断言、`checks/verify.sh`）、Edit 工具。

**Spec:** `C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/stages/stage-design-4-1.md` 的「## The parts of the how they decided, as they decided them」中「逐处改动 A」至「逐处改动 E」、「## Constraints」与「## What's left to the builder」；引用链上的定稿：`C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/requirements.md` 的「## 范围内」的「skill-judge 反馈后交用户确认」「skill-judge 阶段完成判据」「复审的新引入问题」「落点」「版本号」与「## 改动项与改动边界」「## 怎么算做完」、`C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/architecture-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/high-level-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/nonfunctional-requirements.md` 全文、`C:/Study/shared-skills/.scratch/coding-workflow-minor-fix-judge-confirm/issues/02-judge-feedback-user-confirm.md` 的「## Answer」。

## Global Constraints

- 只改三个文件：`C:/Study/shared-skills/plugin/skills/coding-workflow/references/skill-judge-dispatch.md`、`C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`、`C:/Study/shared-skills/.claude-plugin/marketplace.json`；`coding-workflow/SKILL.md`、`coding-workflow/references/` 下其它文件、其它技能、`evals/`、`GLOSSARY.md`、`checks/` 不改。
- 逐处替换文字以 Spec A–E 的替换范围与替换后文字为唯一来源，不加字、不改字。
- 只改 Spec 列出的位置；未列出的文字不动。
- 版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 同步由 `1.46.29` 改为 `1.46.30`。
- 语言判据：本阶段补充技能清单（`mattpocock-skills:writing-for-agents`、`superpowers:writing-skills`）不含编码规范类技能，不指定外部语言判据来源；只改 Markdown 规则文本，不引用语言判据。
- 提交节奏：按宿主 `coding-workflow` 总则「阶段内不提交，到阶段结束才提交」，各 Task 均不单独 `git commit`；全部 Task 与验证通过后随阶段 4 结束做一次本地提交（不加 AI 署名，不推送，只 `git add` 本需求文件，主目录保持 `main`）。本条覆盖 `writing-plans` 默认的任务级提交步骤。
- `checks/verify.sh --changed` 里 `90-test-case-design.sh` 的既有失败与本次改动无关；按前例如实报告并经用户确认后用 `--no-verify` 提交。
- 文本规范：改后文件不含非 BMP 字符与 U+FE0F。

## Review Focus

1. 旧句残留（「不交用户挑」「阶段完成判据就是同一个子代理复审判定没有问题」「复审判定没有发现问题时」「还有剩余问题或新引入的问题时」）→ Task 1 Step 6 断言这些旧句不在。
2. 「阶段规则」第 2 条被改成残句或误删 → Task 1 Step 6 断言整句「2. 执行：派单照下面「派单」一节，复审与结束条件照「复审」「结束条件」两节。」在。
3. 第 3 条漏「新旧问题不区分，都交用户挑」或漏「可只修其中一部分，或全部不修」→ Task 1 Step 6 用整句断言。
4. 「复审」漏「同样交用户确认再修（仍可只选一部分或不修）」或漏「直到复审不再有新引入的问题，或用户选择都不修」→ Task 1 Step 6 用整句断言。
5. 「结束条件」漏「用户没选的问题不要求修、不卡完成；用户全不选时不用修复，阶段即完成」→ Task 1 Step 6 用整句断言。
6. 改错文件或改到未列出的位置 → Task 1 Step 7 用 `git diff` 核对只有四处改动。
7. 版本号两处不一致或漏改 → Task 2 Step 3 断言两处均为 `1.46.30` 且不再出现 `1.46.29`。
8. 写入非 BMP 字符或 U+FE0F → Task 1 Step 6 用 `grep -P` 断言无输出。

---

### Task 1: 改 `coding-workflow/references/skill-judge-dispatch.md`（A–D）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/references/skill-judge-dispatch.md`
- Test: Bash grep 断言（不落测试文件）。

**Interfaces:**
- Consumes: Spec 逐处改动 A–D 的替换范围原文与替换后文字。
- Produces: 改后的 `skill-judge-dispatch.md`；Task 2 不再改该文件。

- [ ] **Step 1: 改动前核对行号与原文**

Run:

```bash
cd C:/Study/shared-skills
CW=plugin/skills/coding-workflow/references/skill-judge-dispatch.md
sed -n '8,9p' "$CW"
sed -n '30,31p' "$CW"
sed -n '41,42p' "$CW"
```

Expected: 第 8 行与 Spec A 的替换范围逐字一致；第 9 行与 Spec B 逐字一致；第 30–31 行与 Spec C 逐字一致；第 41–42 行与 Spec D 逐字一致。有一处不一致就停下报告。

- [ ] **Step 2: 用 Edit 做 A（阶段规则第 2 条，第 8 行）**

用 Edit 把第 8 行整行替换为 Spec A 的替换后文字。匹配不到或匹配多处就停下报告并核对 Step 1。

- [ ] **Step 3: 用 Edit 做 B（阶段规则第 3 条，第 9 行）**

用 Edit 把第 9 行整行替换为 Spec B 的替换后文字。匹配不到或匹配多处就停下报告。

- [ ] **Step 4: 用 Edit 做 C（复审，第 30–31 行）**

用 Edit 把第 30–31 行两行替换为 Spec C 的替换后三行。匹配不到或匹配多处就停下报告。

- [ ] **Step 5: 用 Edit 做 D（结束条件，第 41–42 行）**

用 Edit 把第 41–42 行两行替换为 Spec D 的替换后两行。匹配不到或匹配多处就停下报告。

- [ ] **Step 6: 验证改后文本**

Run:

```bash
cd C:/Study/shared-skills
CW=plugin/skills/coding-workflow/references/skill-judge-dispatch.md
grep -qF '2. 执行：派单照下面「派单」一节，复审与结束条件照「复审」「结束条件」两节。' "$CW" && \
! grep -q '阶段完成判据就是同一个子代理复审判定没有问题' "$CW" && \
grep -qF '3. 问题范围与用户确认：判据适用照下面「派单」一节的派单模板；本次改动新引入的问题与目标原有的旧问题不区分，都交用户挑。子代理返回问题清单后不自动修改：把问题清单交用户，用户按编号选要修哪些（可只修其中一部分，或全部不修）；当前会话只修用户选中的问题。' "$CW" && \
! grep -q '不交用户挑' "$CW" && \
grep -qF -- '- 当前会话按用户选中的问题修复后，用 `SendMessage` 发给派单时的同一个子代理（同一个 agent 名或 ID）。' "$CW" && \
grep -qF -- '- 复审报出修复带出来的新问题，同样交用户确认再修（仍可只选一部分或不修）；修完再复审，直到复审不再有新引入的问题，或用户选择都不修。' "$CW" && \
! grep -q '当前会话按问题清单修复后' "$CW" && \
! grep -q '复审判定没有发现问题时' "$CW" && \
! grep -q '还有剩余问题或新引入的问题时' "$CW" && \
grep -qF -- '- 用户选中的问题都修完，且复审判定没有待定的新引入问题（复审报出的新问题都已经用户定过：修完，或用户选择不修）时，`skill-judge` 阶段完成。' "$CW" && \
grep -qF -- '- 用户没选的问题不要求修、不卡完成；用户全不选时不用修复，阶段即完成。' "$CW" && \
grep -q '复审消息照下面的模板写：' "$CW" && \
! grep -qP '[^\x00-\x{FFFF}]' "$CW" && \
! grep -qP '\x{FE0F}' "$CW" && \
echo TASK1_PASS || echo TASK1_FAIL
```

Expected: 输出 `TASK1_PASS`。出现 `TASK1_FAIL` 则按失败项对照 Spec 重新核对，改到通过。

- [ ] **Step 7: 改动范围核对**

Run:

```bash
git -C C:/Study/shared-skills diff --stat -- plugin/skills/coding-workflow/references/skill-judge-dispatch.md
git -C C:/Study/shared-skills diff -- plugin/skills/coding-workflow/references/skill-judge-dispatch.md
```

Expected: 只有 `skill-judge-dispatch.md` 的四区域改动（第 8 行、第 9 行、第 30 行处加 1 行并改 1 行、第 41–42 行改为 2 行），没有其它行被改。

---

### Task 2: 改两处版本号（E），运行校验

**Files:**
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`
- Test: Bash grep 断言（不落测试文件）与 `checks/verify.sh`。

**Interfaces:**
- Consumes: Spec 逐处改动 E 的版本号替换；Task 1 改后的 `skill-judge-dispatch.md`。
- Produces: 两处 `1.46.30` 版本号与校验结果。

- [ ] **Step 1: 改动前核对原文**

Run:

```bash
sed -n '4p' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json
sed -n '9p' C:/Study/shared-skills/.claude-plugin/marketplace.json
```

Expected: 两行均为 `"version": "1.46.29",`（前导空格照原行）；不一致就停下报告。

- [ ] **Step 2: 用 Edit 替换两处版本号**

按 Spec 逐处改动 E 把 `plugin.json` 第 4 行与 `marketplace.json` 第 9 行的 `"version": "1.46.29"` 各改为 `"version": "1.46.30"`。

- [ ] **Step 3: 验证改后文本**

Run:

```bash
P=C:/Study/shared-skills/plugin/.claude-plugin/plugin.json
M=C:/Study/shared-skills/.claude-plugin/marketplace.json
grep -q '"version": "1.46.30"' "$P" && grep -q '"version": "1.46.30"' "$M" && \
! grep -q '1.46.29' "$P" && ! grep -q '1.46.29' "$M" && echo TASK2_PASS || echo TASK2_FAIL
```

Expected: 输出 `TASK2_PASS`。

- [ ] **Step 4: 运行仓库校验**

Run:

```bash
cd C:/Study/shared-skills && bash checks/verify.sh --changed
```

Expected: 与本次改动相关的检查通过（`70-version-consistency.sh`、`75-include-manifest.sh`、`95-coding-workflow-skill.sh`）；`90-test-case-design.sh` 的既有失败记录输出、不改动它，经用户确认后用 `--no-verify` 提交。

- [ ] **Step 5: 改动范围核对**

Run:

```bash
git -C C:/Study/shared-skills status --short
git -C C:/Study/shared-skills diff --stat -- plugin/ .claude-plugin/
```

Expected: 本子阶段改动只在 `skill-judge-dispatch.md`、`plugin.json`、`marketplace.json`（`.scratch/` 产物属本需求流程产物，不纳入本次新增判断）。
