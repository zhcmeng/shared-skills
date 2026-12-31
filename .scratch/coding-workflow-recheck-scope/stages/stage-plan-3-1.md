# 实施子阶段 3-1（设计文档修改后的重核规则放宽）Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按已批准设计把 `coding-workflow` 中已冻结设计文档修改后的重审规则改为由当前会话判断技术检查方式（全量 / 限定范围 / 不派）并重新交用户批准，同步需求变更退回口径与相关引用表述，并把版本号抬到 `1.46.26`。

**Architecture:** 两处文件逐处替换 Markdown 规则文本：Task 1 改 `SKILL.md` 的 A1–A9 九处，Task 2 改 `criteria-checker-dispatch.md` 的 B1 与两处版本号 C，随后用 grep 断言与 `checks/verify.sh` 验证。替换用 Edit，old_string 取 Spec 的替换范围原文，替换后文字取 Spec 的替换后文字。

**Tech Stack:** Markdown 规则文本、Bash（grep 断言、`checks/verify.sh`）、Edit 工具。

**Spec:** `C:/Study/shared-skills/.scratch/coding-workflow-recheck-scope/stages/stage-design-3-1.md` 的「## The parts of the how they decided, as they decided them」中「逐处改动 A」「逐处改动 B」「逐处改动 C」、「## Constraints」与「## What's left to the builder」；引用链上的定稿：`C:/Study/shared-skills/.scratch/coding-workflow-recheck-scope/requirements.md` 的「## 改动项与改动边界」与「## 怎么算做完」、`C:/Study/shared-skills/.scratch/coding-workflow-recheck-scope/architecture-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/coding-workflow-recheck-scope/high-level-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/coding-workflow-recheck-scope/nonfunctional-requirements.md` 全文。

## Global Constraints

- 只改四个文件：`C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`、`C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`、`C:/Study/shared-skills/.claude-plugin/marketplace.json`；`GLOSSARY.md`、`evals/`、`checks/`、其它技能不改。
- 逐处替换文字以 Spec 的 A1–A9、B1、C 给出的替换范围与替换后文字为唯一来源，不加字、不改字。
- 只改 Spec 列出的行与子串：`SKILL.md` 第 112、175、178–184、186 行；`criteria-checker-dispatch.md` 第 15 行；两处版本号。未列出的行与「开发」第 8 条（第 228 行「重走技术检查与批准」）不动。
- 语言判据：本实施子阶段只改 Markdown 规则文本，不涉及编程语言代码写法，无适用的语言判据条目，不引用。
- 版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 同步由 `1.46.25` 改为 `1.46.26`。
- 提交节奏：按宿主 `coding-workflow` 总则「阶段内不提交，到阶段结束才提交」，各 Task 均不单独 `git commit`；全部 Task 与验证通过后随阶段 3 结束做一次本地提交（不加 AI 署名，不推送，只 `git add` 本需求文件，主目录保持 `main`）。本条覆盖 `writing-plans` 默认的任务级提交步骤。
- 文本规范：改后文件不含非 BMP 字符与 U+FE0F。

## Review Focus

1. 旧表述残留（`重走技术检查与用户批准`、`重新走检查与用户批准`、`任意一项可能变化即判受影响`、`拿不准按受影响处理`、`每份被审文档只派一次核对`、`用户要求跳过检查或批准`）与总则冲突 → Task 1 断言这些旧串不再出现。
2. 误改「开发」第 8 条（第 228 行「重走技术检查与批准」）或首次冻结规则（第 179 行「子文档写完、过技术检查与用户批准后冻结」等）→ Task 1 断言这些原句仍在。
3. 两档保留被破坏：① 档「无关的总文档或子文档不退回、不重审」与 ② 档「保持 `frozen`」「修订记录」「不整份退回 `draft`」丢掉 → Task 1 断言这些原句仍在。
4. 引用「同上」指代断裂（A4 的总述句或 A3 的完整说明被改坏）→ Task 1 断言 A3、A4 关键整句存在。
5. 版本号两处不一致或漏改 → Task 2 断言两处均为 `1.46.26` 且不再出现 `1.46.25`。

---

### Task 1: 修改 `SKILL.md` 的九处规则文本（A1–A9）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
- Test: Bash grep 断言（不落测试文件）。

**Interfaces:**
- Consumes: Spec「逐处改动 A」的 A1–A9 替换范围原文与替换后文字。
- Produces: 改后的 `SKILL.md` 通用规则第 1、2、4 条与第 4 节需求环节第 6 条；Task 2 不再改该文件。

- [ ] **Step 1: 改动前核对行号与原文**

Run:

```bash
SK=C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md
sed -n '112p;175p;178,184p;186p' "$SK"
```

Expected: 各行的原文与 Spec A1–A9 的替换范围逐项一致；有一处不一致就停下报告，不按猜测替换。

- [ ] **Step 2: 用 Edit 按 Spec 的 A1–A9 逐处替换**

按 Spec 给出的顺序逐处替换：A1 第 175 行子串 → A2 第 178 行整行 → A3 第 180 行整行 → A4 第 181 行整行 → A5 第 182 行整行 → A6 第 183 行整行 → A7 第 184 行整行 → A8 第 186 行子串 → A9 第 112 行子串。每处 Edit 的 `old_string` 取 Spec 给出的替换范围原文（保证全文唯一），`new_string` 取 Spec 的替换后文字。某处匹配不到或匹配多处就停下报告并核对 Step 1。

- [ ] **Step 3: 验证改后文本**

Run:

```bash
SK=C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md
grep -c '每份被审文档在首次冻结前只派一次核对' "$SK"          # 期望 1
grep -q '已冻结文档修改后的重审是否派核对、派全量还是限定范围，按第 2 条由当前会话按改动判断' "$SK" && \
grep -q '已冻结文档修改后的重审为重新交用户批准' "$SK" && \
grep -q '用户要求跳过用户批准' "$SK" && \
grep -q '已冻结的架构设计文档要改，退回 `draft`，重新交用户批准；是否派 `criteria-checker` 做技术检查' "$SK" && \
grep -q '已冻结的高层文档（总文档或高层子文档）要改时分两档，两档只区分职责边界' "$SK" && \
grep -q '由当前会话按改动实际影响判断哪些已冻结文档受影响、退回范围多大' "$SK" && \
grep -q '阶段 1 退回 `draft`，重新交用户批准，技术检查由当前会话按改动判断' "$SK" && \
grep -q '按第 5 节架构设计段、高层设计段的状态规则退回 `draft`，重新交用户批准（技术检查由当前会话按改动判断）。' "$SK" && \
grep -q '无关的总文档或子文档不退回、不重审' "$SK" && \
grep -q '该高层文档 `Status` 保持 `frozen`，修订写进该文档的「修订记录」并写明，不整份退回 `draft`' "$SK" && \
grep -q '子文档写完、过技术检查与用户批准后冻结' "$SK" && \
grep -q '重走技术检查与批准' "$SK" && \
! grep -q '重走技术检查与用户批准' "$SK" && \
! grep -q '重新走检查与用户批准' "$SK" && \
! grep -q '任意一项可能变化即判受影响' "$SK" && \
! grep -q '拿不准按受影响处理' "$SK" && \
! grep -q '用户要求跳过检查或批准' "$SK" && \
! grep -q '每份被审文档只派一次核对' "$SK" && \
echo TASK1_PASS || echo TASK1_FAIL
```

Expected: 输出 `TASK1_PASS`（首行 `grep -c` 输出 `1`）。出现 `TASK1_FAIL` 则按失败项对照 Spec 重新核对，改到通过。

---

### Task 2: 修改 `criteria-checker-dispatch.md`（B1）与两处版本号（C），运行校验

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`
- Test: Bash grep 断言（不落测试文件）与 `checks/verify.sh`。

**Interfaces:**
- Consumes: Spec「逐处改动 B」的 B1 替换后文字与「逐处改动 C」。
- Produces: 改后的 `criteria-checker-dispatch.md` 第 15 行与两处 `1.46.26` 版本号。

- [ ] **Step 1: 改动前核对原文**

Run:

```bash
D=C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md
sed -n '15p' "$D"
sed -n '4p' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json
sed -n '9p' C:/Study/shared-skills/.claude-plugin/marketplace.json
```

Expected: 与 Spec B1 替换范围原文、C 的 `1.46.25` 两处一致；不一致就停下报告。

- [ ] **Step 2: 用 Edit 替换 B1 与 C**

按 Spec 的 B1 用 Edit 替换第 15 行整行为 Spec 的替换后文字；按 C 把 `plugin.json` 第 4 行与 `marketplace.json` 第 9 行的 `"version": "1.46.25"` 各改为 `"version": "1.46.26"`。

- [ ] **Step 3: 验证改后文本**

Run:

```bash
D=C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md
P=C:/Study/shared-skills/plugin/.claude-plugin/plugin.json
M=C:/Study/shared-skills/.claude-plugin/marketplace.json
grep -q '已冻结的高层文档修改后的重审派核对时（含 ② 档同步修改高层对应位置）' "$D" && \
grep -q '全量核对按上一条派单' "$D" && \
grep -q '派单消息限定只核被改的位置' "$D" && \
! grep -q '可按需另派一次核对被改位置' "$D" && \
grep -q '"version": "1.46.26"' "$P" && \
grep -q '"version": "1.46.26"' "$M" && \
! grep -q '1.46.25' "$P" && \
! grep -q '1.46.25' "$M" && \
echo TASK2_PASS || echo TASK2_FAIL
```

Expected: 输出 `TASK2_PASS`。

- [ ] **Step 4: 运行仓库校验**

Run:

```bash
cd C:/Study/shared-skills && bash checks/verify.sh
```

Expected: 与本次改动相关的 `95-coding-workflow-skill`、`70-version-consistency`、`75-include-manifest` 通过；`90-test-case-design` 若失败属其它技能的既有测试，与本次无关，记录输出、不改动它。

- [ ] **Step 5: 改动范围核对**

Run:

```bash
git -C C:/Study/shared-skills status --short
git -C C:/Study/shared-skills diff --stat -- plugin/ .claude-plugin/
```

Expected: 改动只出现在上述四个文件；其它文件无改动。
