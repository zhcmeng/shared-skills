# 实施子阶段 3-1（wayfinder 阶段只管需求）Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按已批准设计把 `coding-workflow` 的 wayfinder 阶段界线写为「wayfinder 只管需求（方向、范围、规格）」：在 `SKILL.md` 的 `mattpocock-skills:wayfinder` 一节写明界线并把流程图、总则、需求环节第 6 条对齐，抬版本号到 `1.46.27`。

**Architecture:** 在 `SKILL.md` 一份文件上做五处文字替换（A1–A5），两处版本号（B）替换；随后用 grep 断言与 `checks/verify.sh` 验证。替换用 Edit，`old_string` 取 Spec 的替换范围原文，`new_string` 取 Spec 的替换后文字。

**Tech Stack:** Markdown 规则文本、Bash（grep 断言、`checks/verify.sh`）、Edit 工具。

**Spec:** `C:/Study/shared-skills/.scratch/coding-workflow-wayfinder-boundary/stages/stage-design-3-1.md` 的「## The parts of the how they decided, as they decided them」中「逐处改动 A」「逐处改动 B」、「## Constraints」与「## What's left to the builder」；引用链上的定稿：`C:/Study/shared-skills/.scratch/coding-workflow-wayfinder-boundary/requirements.md` 的「## 范围内」的「wayfinder 阶段的界线」「界线判据」「界线适用的入口」「回退规则的限定」「地图完成条件」「各处表述一致」「版本号」与「## 改动项与改动边界」「## 怎么算做完」、`C:/Study/shared-skills/.scratch/coding-workflow-wayfinder-boundary/architecture-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/coding-workflow-wayfinder-boundary/high-level-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/coding-workflow-wayfinder-boundary/nonfunctional-requirements.md` 全文。

## Global Constraints

- 只改三个文件：`C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`、`C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`、`C:/Study/shared-skills/.claude-plugin/marketplace.json`；`references/`、`GLOSSARY.md`、`evals/`、`checks/`、其它技能不改。
- 逐处替换文字以 Spec 的 A1–A5、B 给出的替换范围与替换后文字为唯一来源，不加字、不改字。
- 只改 Spec 列出的行与子串：`SKILL.md` 第 30、31 行（整行）与第 72、89 行（子串）、第 80 行（整行）；两处版本号。未列出的行不动。
- 语言判据：本实施子阶段只改 Markdown 规则文本，不涉及编程语言代码写法，无适用的语言判据条目，不引用。
- 版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 同步由 `1.46.26` 改为 `1.46.27`。
- 提交节奏：按宿主 `coding-workflow` 总则「阶段内不提交，到阶段结束才提交」，各 Task 均不单独 `git commit`；全部 Task 与验证通过后随阶段 3 结束做一次本地提交（不加 AI 署名，不推送，只 `git add` 本需求文件，主目录保持 `main`）。本条覆盖 `writing-plans` 默认的任务级提交步骤。
- 文本规范：改后文件不含非 BMP 字符与 U+FE0F。

## Review Focus

1. 旧表述残留（「需要用户定夺的缺口」未限定需求层；「确认没有待定项」）与界线冲突 → Task 1 断言这些旧串不再出现。
2. 界线判据文字漏掉或偷改（判据一句、括号两边类目）→ Task 1 断言判据与括号类目原句存在。
3. 误改无关规则（别处「待定」被改、流程图余下内容被改）→ Task 1 断言未列出的原句仍在。
4. 版本号两处不一致或漏改 → Task 2 断言两处均为 `1.46.27` 且不再出现 `1.46.26`。
5. 改动范围越界（`references/` 或其它文件被改）→ Task 2 用 `git status --short` 与 `git diff --stat` 断言。

---

### Task 1: 修改 `SKILL.md` 的五处规则文本（A1–A5）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
- Test: Bash grep 断言（不落测试文件）。

**Interfaces:**
- Consumes: Spec「逐处改动 A」的 A1–A5 替换范围原文与替换后文字。
- Produces: 改后的 `SKILL.md` 第 3 节流程图、第 4 节总则、第 4 节 `mattpocock-skills:wayfinder` 一节、第 4 节需求环节第 6 条；Task 2 不再改该文件。

- [ ] **Step 1: 改动前核对行号与原文**

Run:

```bash
SK=C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md
sed -n '30p;31p;72p;80p;89p' "$SK"
```

Expected: 各行的原文与 Spec A1–A5 的替换范围逐项一致；有一处不一致就停下报告，不按猜测替换。

- [ ] **Step 2: 用 Edit 按 Spec 的 A1–A5 逐处替换**

按 Spec 给出的顺序逐处替换：A1 第 30 行整行 → A2 第 31 行整行 → A3 第 72 行子串 → A4 第 80 行整行 → A5 第 89 行子串。每处 Edit 的 `old_string` 取 Spec 给出的替换范围原文（保证全文唯一），`new_string` 取 Spec 的替换后文字。某处匹配不到或匹配多处就停下报告并核对 Step 1。

- [ ] **Step 3: 验证改后文本**

Run:

```bash
SK=C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md
[ "$(grep -c '按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定的需求项' "$SK")" = "2" ] && \
grep -q '没有待定的需求决策时可能不建地图' "$SK" && \
grep -q '任意节点发现需要用户定夺的需求缺口' "$SK" && \
grep -q '需要用户定夺的需求缺口（多方案取舍、影响范围边界）' "$SK" && \
grep -q 'wayfinder 阶段只管需求（方向、范围、规格）' "$SK" && \
grep -q '定下来会改变对外可观察的行为或产物的（职责边界、覆盖范围、触发条件、产物形态、流程规则），属于需求层，在 wayfinder 阶段定' "$SK" && \
grep -q '只是写法、组织、落地方式变的（措辞、章节排布、引用还是复述、副本同步、检查工具、评测用例），留到后续设计阶段' "$SK" && \
grep -q '实现层的取舍不回 wayfinder' "$SK" && \
grep -q '不区分首次发起与后续回退补票' "$SK" && \
! grep -q '需要用户定夺的缺口' "$SK" && \
! grep -q '确认没有待定项' "$SK" && \
! grep -q '没有待定决策时可能不建地图' "$SK" && \
echo TASK1_PASS || echo TASK1_FAIL
```

Expected: 输出 `TASK1_PASS`（`grep -c` 输出 `2`）。出现 `TASK1_FAIL` 则按失败项对照 Spec 重新核对，改到通过。

---

### Task 2: 修改两处版本号（B），运行校验

**Files:**
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`
- Test: Bash grep 断言（不落测试文件）与 `checks/verify.sh`。

**Interfaces:**
- Consumes: Spec「逐处改动 B」的版本号替换。
- Produces: 两处 `1.46.27` 版本号。

- [ ] **Step 1: 改动前核对原文**

Run:

```bash
sed -n '4p' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json
sed -n '9p' C:/Study/shared-skills/.claude-plugin/marketplace.json
```

Expected: 两行均为 `"version": "1.46.26"`；不一致就停下报告。

- [ ] **Step 2: 用 Edit 替换两处版本号**

按 Spec「逐处改动 B」把 `plugin.json` 第 4 行与 `marketplace.json` 第 9 行的 `"version": "1.46.26"` 各改为 `"version": "1.46.27"`。

- [ ] **Step 3: 验证改后文本**

Run:

```bash
P=C:/Study/shared-skills/plugin/.claude-plugin/plugin.json
M=C:/Study/shared-skills/.claude-plugin/marketplace.json
grep -q '"version": "1.46.27"' "$P" && grep -q '"version": "1.46.27"' "$M" && \
! grep -q '1.46.26' "$P" && ! grep -q '1.46.26' "$M" && echo TASK2_PASS || echo TASK2_FAIL
```

Expected: 输出 `TASK2_PASS`。

- [ ] **Step 4: 运行仓库校验**

Run:

```bash
cd C:/Study/shared-skills && bash checks/verify.sh
```

Expected: 与本次改动相关的检查通过；无关的既有测试失败属其它技能，记录输出、不改动它。

- [ ] **Step 5: 改动范围核对**

Run:

```bash
git -C C:/Study/shared-skills status --short
git -C C:/Study/shared-skills diff --stat -- plugin/ .claude-plugin/
```

Expected: 改动只出现在上述三个文件；其它文件无改动。
