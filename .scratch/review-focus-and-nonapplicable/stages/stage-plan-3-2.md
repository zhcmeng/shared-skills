# 实施子阶段 3-2（coding-workflow 的 plan 确认与不适用文档不找用户确认）Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按已批准设计改 `plugin/skills/coding-workflow/SKILL.md`：新增「`plan.md` 写完后停下来交用户确认（用户可调整某个阶段），确认前不进入下一阶段」规则；取消不适用相关的用户确认（阶段 1、2 结论文档写完直接 `Status: frozen`，不确认适用性判断；非功能约束整份不适用结论文档直接 `ready`；改判为不适用直接 `frozen`，改判为适用照正常流程）；并把两处版本号抬至 `1.46.29`。

**Architecture:** 在 `coding-workflow/SKILL.md` 按 Spec A–H 逐处最小改写（总流程图 A–C、需求环节第 7 条 D、「写 `plan.md`」段 E–F、各阶段通用规则第 3 条 G、架构设计第 7 条 H），再按 I 改两处版本号；随后用 grep 断言、`git diff` 与 `checks/verify.sh` 验证。

**Tech Stack:** Markdown 技能文档、Bash（grep 断言、`checks/verify.sh`）、Edit 工具。

**Spec:** `C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/stages/stage-design-3-2.md` 的「## The parts of the how they decided, as they decided them」中「逐处改动 A」至「逐处改动 I」、「## Constraints」与「## What's left to the builder」；引用链上的定稿：`C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/requirements.md` 的「## 范围内」的「不适用文档不找用户确认」「非功能约束整份不适用」「改判」「plan.md 写完后的确认」「落点」「版本号」与「## 改动项与改动边界」「## 怎么算做完」、`C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/architecture-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/high-level-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/nonfunctional-requirements.md` 全文、`C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/issues/02-nonapplicable-no-confirm.md` 的「## Answer」与「## Comments」。

## Global Constraints

- 只改三个文件：`C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`、`C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`、`C:/Study/shared-skills/.claude-plugin/marketplace.json`；`coding-workflow/references/`、其它章节（阶段 1、2 适用分支、开发、skill-judge、测评、其它段）、四门技能、`detailed-design`、`evals/`、`GLOSSARY.md`、`checks/` 不改。
- 逐处替换/插入文字以 Spec A–I 给出的原文与替换后文字为唯一来源，不加字、不改字。
- 只改 Spec 列出的位置；未列出的文字不动。
- 版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 同步由 `1.46.28` 改为 `1.46.29`。
- 语言判据：本阶段补充技能清单（`mattpocock-skills:writing-for-agents`、`superpowers:writing-skills`）不含编码规范类技能，不指定外部语言判据来源；只改 Markdown 规则文本，不引用语言判据。
- 提交节奏：按宿主 `coding-workflow` 总则「阶段内不提交，到阶段结束才提交」，各 Task 均不单独 `git commit`；全部 Task 与验证通过后随阶段 3 结束做一次本地提交（不加 AI 署名，不推送，只 `git add` 本需求文件，主目录保持 `main`）。本条覆盖 `writing-plans` 默认的任务级提交步骤。
- 文本规范：改后文件不含非 BMP 字符与 U+FE0F。

## Review Focus

1. 阶段 1、2 适用分支被误改（「适用 → 写…… → 技术检查 → 用户批准 → Status: frozen」丢失或去掉用户批准）→ Task 1 Step 7 断言两条适用分支原句仍在、两条不适用分支不再含「用户确认」且以「→ Status: frozen」结尾。
2. 通用规则第 3 条误删「判断与依据写进该阶段『目的』」整句 → Task 1 Step 7 断言该句仍在且带「不单独交用户确认」。
3. 误改仍需用户确认的节点（补充技能清单「交用户确认（可增删）」、设计文档用户批准）→ Task 1 Step 7 断言这些原句仍在。
4. `plan.md` 确认句缺失或位置错（不在「写 `plan.md`」段首段之后、下一段之前）→ Task 1 Step 7 断言流程图行与新句都在；Step 8 用 diff 核对插入位置。
5. 需求环节第 7 条只改一半（仍含「经用户核对后标 `ready`」）→ Task 1 Step 7 断言新句在、旧句不在。
6. 版本号两处不一致或漏改 → Task 2 Step 3 断言两处均为 `1.46.29` 且不再出现 `1.46.28`。
7. 改动范围越界（其它文件被改）→ Task 1 Step 8 与 Task 2 Step 5 用 `git diff --stat` 断言。
8. 写入非 BMP 字符或 U+FE0F → Task 1 Step 7 用 `grep -P '[^\x00-\x{FFFF}]'` 断言无输出。

---

### Task 1: 改 `coding-workflow/SKILL.md`（A–H）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
- Test: Bash grep 断言（不落测试文件）。

**Interfaces:**
- Consumes: Spec 逐处改动 A–H 的替换范围原文与替换后文字。
- Produces: 改后的 `coding-workflow/SKILL.md`；Task 2 不再改该文件。

- [ ] **Step 1: 改动前核对行号与原文**

Run:

```bash
cd C:/Study/shared-skills
CW=plugin/skills/coding-workflow/SKILL.md
sed -n '39,45p' "$CW"
sed -n '90p' "$CW" | grep -o '只有用户没有明确表态.*' | cut -c1-200
sed -n '105p;121p' "$CW" | cut -c1-200
sed -n '162p' "$CW" | cut -c1-200
sed -n '174p' "$CW"
```

Expected: 第 39–45 行与 Spec A–C 的替换范围一致（`plan.md（阶段计划：…）`、`   │`、`   ├── 阶段 1：架构设计（全局）`、第 42 行含「不适用 → 写 architecture-design.md（结论文档）→ 用户确认 → Status: frozen」、第 44–45 行同理）；第 90 行含 Spec D 的替换范围子串；第 105 行含 Spec E 的片段且第 107 行以「每个开发阶段只放一个改动结果」起头；第 121 行含 Spec F 的子串；第 162 行以 Spec G 的替换范围开头；第 174 行与 Spec H 的替换范围逐字一致。有一处不一致就停下报告。

- [ ] **Step 2: 用 Edit 做 A–C（总流程图）**

用 Edit 按 Spec 逐处改动 A、B、C：A 把第 39–41 行替换为替换后三行（在 `plan.md（…）` 与 `   │` 之间多加一行 `   │  写完后交用户确认（用户可调整某个阶段）`）；B、C 分别把第 42、45 行整行替换为去掉「用户确认」后的行。匹配不到或匹配多处就停下报告并核对 Step 1。

- [ ] **Step 3: 用 Edit 做 D（需求环节第 7 条）**

用 Edit 把 Spec D 的替换范围子串（第 90 行内）替换为 Spec D 的替换后文字；匹配不到或匹配多处就停下报告。

- [ ] **Step 4: 用 Edit 做 E、F（「写 `plan.md`」段）**

用 Edit 按 Spec E 把第 105 行末尾片段替换为该片段 + 空行 + 新段；按 Spec F 把第 121 行内子串替换为替换后文字；匹配不到或匹配多处就停下报告。

- [ ] **Step 5: 用 Edit 做 G（各阶段通用规则第 3 条）**

用 Edit 把第 162 行前段（Spec G 的替换范围）替换为 Spec G 的替换后文字；匹配不到或匹配多处就停下报告。

- [ ] **Step 6: 用 Edit 做 H（架构设计第 7 条改判）**

用 Edit 把第 174 行整行替换为 Spec H 的替换后文字；匹配不到或匹配多处就停下报告。

- [ ] **Step 7: 验证改后文本**

Run:

```bash
cd C:/Study/shared-skills
CW=plugin/skills/coding-workflow/SKILL.md
! grep -q '不适用 → 写 architecture-design.md（结论文档）→ 用户确认' "$CW" && \
! grep -q '不适用 → 写 high-level-design.md（结论文档）→ 用户确认' "$CW" && \
grep -q '不适用 → 写 architecture-design.md（结论文档）→ Status: frozen' "$CW" && \
grep -q '不适用 → 写 high-level-design.md（结论文档）→ Status: frozen' "$CW" && \
grep -q '适用 → 写 architecture-design.md → 技术检查 → 用户批准 → Status: frozen' "$CW" && \
grep -q '适用 → 写 high-level-design.md（总文档）→ 技术检查 → 用户批准 → Status: frozen' "$CW" && \
grep -q '^   │  写完后交用户确认（用户可调整某个阶段）$' "$CW" && \
grep -qF '`plan.md` 写完后停下来交用户确认（用户可调整某个阶段），确认前不进入下一阶段。' "$CW" && \
grep -q '判断与依据写进该阶段「目的」，不单独交用户确认；按模板的「不适用模板」写本层结论文档' "$CW" && \
grep -q '判断与依据写进该阶段的「目的」，不单独交用户确认；阶段 2 适用时写总文档' "$CW" && \
grep -q '写完即 `Status: frozen`，不等用户确认，不要求技术检查；仍是 `plan.md` 里有编号的阶段，不删号；' "$CW" && \
grep -q '筛完没有适用条目的，结论文档写完直接标 `ready`，不再经用户核对。' "$CW" && \
! grep -q '结论文档经用户核对后标 `ready`' "$CW" && \
grep -q '改判为适用则补做完整设计，照正常流程过技术检查与用户批准；改判为不适用则写本层结论文档，写完直接 `Status: frozen`，不重走用户确认。' "$CW" && \
! grep -q '已冻结的结论退回 `draft`，重走用户确认' "$CW" && \
grep -q '交用户确认（可增删）' "$CW" && \
grep -q '技术检查 → 用户批准' "$CW" && \
! grep -qP '[^\x00-\x{FFFF}]' "$CW" && \
echo TASK1_PASS || echo TASK1_FAIL
```

Expected: 输出 `TASK1_PASS`。出现 `TASK1_FAIL` 则按失败项对照 Spec 重新核对，改到通过。

- [ ] **Step 8: 改动范围核对**

Run:

```bash
git -C C:/Study/shared-skills diff --stat -- plugin/skills/coding-workflow/SKILL.md
git -C C:/Study/shared-skills diff -- plugin/skills/coding-workflow/SKILL.md
```

Expected: 只有 `coding-workflow/SKILL.md` 的九处预期改动（总流程图三行、D 一句、E 新段、F 一句、G 一处、H 一行），没有其它行被改。

---

### Task 2: 改两处版本号（I），运行校验

**Files:**
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`
- Test: Bash grep 断言（不落测试文件）与 `checks/verify.sh`。

**Interfaces:**
- Consumes: Spec 逐处改动 I 的版本号替换；Task 1 改后的 `coding-workflow/SKILL.md`。
- Produces: 两处 `1.46.29` 版本号与校验结果。

- [ ] **Step 1: 改动前核对原文**

Run:

```bash
sed -n '4p' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json
sed -n '9p' C:/Study/shared-skills/.claude-plugin/marketplace.json
```

Expected: 两行均为 `"version": "1.46.28",`；不一致就停下报告。

- [ ] **Step 2: 用 Edit 替换两处版本号**

按 Spec 逐处改动 I 把 `plugin.json` 第 4 行与 `marketplace.json` 第 9 行的 `"version": "1.46.28"` 各改为 `"version": "1.46.29"`。

- [ ] **Step 3: 验证改后文本**

Run:

```bash
P=C:/Study/shared-skills/plugin/.claude-plugin/plugin.json
M=C:/Study/shared-skills/.claude-plugin/marketplace.json
grep -q '"version": "1.46.29"' "$P" && grep -q '"version": "1.46.29"' "$M" && \
! grep -q '1.46.28' "$P" && ! grep -q '1.46.28' "$M" && echo TASK2_PASS || echo TASK2_FAIL
```

Expected: 输出 `TASK2_PASS`。

- [ ] **Step 4: 运行仓库校验**

Run:

```bash
cd C:/Study/shared-skills && bash checks/verify.sh
```

Expected: 与本次改动相关的检查通过（`70-version-consistency.sh` 不再提示「版本号还没抬」）；无关的既有测试失败记录输出、不改动它。

- [ ] **Step 5: 改动范围核对**

Run:

```bash
git -C C:/Study/shared-skills status --short
git -C C:/Study/shared-skills diff --stat -- plugin/ .claude-plugin/
```

Expected: 本子阶段新增改动只在 `coding-workflow/SKILL.md`、`plugin.json`、`marketplace.json`（工作区里另有 3-1 的四份 `SKILL.md` 与 `.scratch/` 产物，属本需求已记录的改动，不纳入本次新增判断）；`plugin/` 与 `.claude-plugin/` 的 diff 含上述文件。
