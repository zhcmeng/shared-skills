# 实施子阶段 3-1（detailed-design 判据 10 补核心算法的表现形式）Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按已批准设计给 `plugin/skills/detailed-design/references/criteria.md` 判据 10「算法与判断顺序」补核心算法的表现形式要求：在「合格」补「按算法的特点选取合适的形式给出，用图或表时写明读法」与五行对照表，在判据 10 下附「拣货任务超时未确认时回收」时间轴示例与读法，保留原有「只对本份设计新增或改动到的处理入口」限定与其余既有要求；抬版本号到 `1.46.28`。

**Architecture:** 在 `criteria.md` 一处做整行替换（第 70 行，含新增的对照表、示例与读法，A），再改两处版本号（B）；随后用 grep 断言、`git diff` 与 `checks/verify.sh` 验证。替换用 Edit，`old_string` 取 Spec 的替换范围原文，`new_string` 取 Spec 的替换后文字。

**Tech Stack:** Markdown 判据文本、Bash（grep 断言、`checks/verify.sh`）、Edit 工具。

**Spec:** `C:/Study/shared-skills/.scratch/coding-workflow-doc-contents/stages/stage-design-3-1.md` 的「## The parts of the how they decided, as they decided them」中「逐处改动 A」「逐处改动 B」、「## Constraints」与「## What's left to the builder」；引用链上的定稿：`C:/Study/shared-skills/.scratch/coding-workflow-doc-contents/requirements.md` 的「## 范围内」的「判据 10 的表现形式要求」「形式对照表」「样例」「保留既有要求」「版本号」与「## 改动项与改动边界」「## 正常结果」「## 异常结果」「## 怎么算做完」、`C:/Study/shared-skills/.scratch/coding-workflow-doc-contents/architecture-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/coding-workflow-doc-contents/high-level-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/coding-workflow-doc-contents/nonfunctional-requirements.md` 全文、`C:/Study/shared-skills/.scratch/coding-workflow-doc-contents/issues/04-core-algorithm-forms.md` 的「## Answer」。

## Global Constraints

- 只改三个文件：`C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`、`C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`、`C:/Study/shared-skills/.claude-plugin/marketplace.json`；`detailed-design/SKILL.md`、`criteria.md` 的总则与其它 14 条判据、判据 10 的「要回答」、`evals/`、`GLOSSARY.md`、`checks/`、其它技能不改。
- 逐处替换文字以 Spec 的 A、B 给出的替换范围与替换后文字为唯一来源，不加字、不改字。
- 只改 Spec 列出的位置：`criteria.md` 第 70 行（整行替换为替换后文字）；两处版本号。未列出的文字不动（第 71 行空行与 `### 11. 错误处理` 保持原样）。
- 语言判据：本阶段补充技能清单（`mattpocock-skills:writing-for-agents`、`superpowers:writing-skills`）不含编码规范类技能，不指定外部语言判据来源；只改 Markdown 判据文本，不引用语言判据。
- 版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 同步由 `1.46.27` 改为 `1.46.28`。
- 提交节奏：按宿主 `coding-workflow` 总则「阶段内不提交，到阶段结束才提交」，各 Task 均不单独 `git commit`；全部 Task 与验证通过后随阶段 3 结束做一次本地提交（不加 AI 署名，不推送，只 `git add` 本需求文件，主目录保持 `main`）。本条覆盖 `writing-plans` 默认的任务级提交步骤。
- 文本规范：改后文件不含非 BMP 字符与 U+FE0F。

## Review Focus

1. 对照表与决策不一致（五行特点或形式写错、混进线段图一行）→ Task 1 断言五行原句存在且全文不含「线段图」。
2. 原有「只对本份设计新增或改动到的处理入口」限定或原有结尾句丢失 → Task 1 断言这些原句仍在。
3. 判据 10 以外的判据或总则被误改（替换吞掉下一节、行号错位）→ Task 1 断言 `### 11. 错误处理`、`### 10. 算法与判断顺序`、「要回答」原行仍在、判据条数仍为 15。
4. 示例与读法缺失或没有按 Spec 缩进进列表项 → Task 1 断言示例行、时间轴首行、读法行与表格行均以两个空格起头。
5. 版本号两处不一致或漏改 → Task 2 断言两处均为 `1.46.28` 且全文不再出现 `1.46.27`。
6. 改动范围越界（其它文件被改）→ Task 2 用 `git status --short` 与 `git diff --stat` 断言。

---

### Task 1: 修改 `criteria.md` 判据 10（A）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`
- Test: Bash grep 断言（不落测试文件）。

**Interfaces:**
- Consumes: Spec「逐处改动 A」的替换范围原文（第 70 行）与替换后文字（含表格、示例、读法）。
- Produces: 改后的 `criteria.md` 判据 10「算法与判断顺序」；Task 2 不再改该文件。

- [ ] **Step 1: 改动前核对行号与原文**

Run:

```bash
CM=C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md
sed -n '68,71p' "$CM"
```

Expected: 第 68 行 `### 10. 算法与判断顺序`、第 69 行 `- 要回答：每个处理入口按什么顺序做哪些判断和计算。`、第 70 行与 Spec「逐处改动 A」的替换范围逐字一致、第 71 行为空行；有一处不一致就停下报告，不按猜测替换。

- [ ] **Step 2: 用 Edit 替换第 70 行**

用 Edit 把第 70 行整行替换为 Spec「逐处改动 A」的替换后文字：`old_string` 取 Spec「替换范围」代码块里的第 70 行原文，`new_string` 取 Spec「替换后」代码块里的整段文字（`- 合格：……` 行、空行、缩进两格的五行表格、空行、缩进两格的「只写……写「无」。」行、`- 示例（……）……：` 行、空行、缩进两格的 `text` 代码块（时间轴），空行、缩进两格的「读法：……」行）。匹配不到或匹配多处就停下报告并核对 Step 1。

- [ ] **Step 3: 验证改后文本**

Run:

```bash
CM=C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md
grep -q '复杂计算写明用什么算法、为什么选它；按算法的特点选取合适的形式给出，用图或表时写明读法：' "$CM" && \
grep -q '^  | 算法的特点 | 合适的形式 |$' "$CM" && \
grep -q '^  | 按时间先后推进（等待、超时、重试间隔、阶段切换） | 时间轴 |$' "$CM" && \
grep -q '^  | 多个判断分叉出多条路径 | 流程图 |$' "$CM" && \
grep -q '^  | 多个参与者按先后顺序调用或发消息 | 时序图 |$' "$CM" && \
grep -q '^  | 条件分段、多条件对应结果 | 表格 |$' "$CM" && \
grep -q '^  | 按顺序执行、分支少 | 编号步骤 |$' "$CM" && \
grep -q '^  只写「校验输入后处理」这类没有顺序的说法不合格。本份没有新增或改动的处理入口时写「无」。$' "$CM" && \
grep -q -- '^- 示例（拣货任务超时未确认时回收）：任务下发后 30 秒还没收到终端回执就重推一次；5 分钟还没回执就回收任务重新分配。按时间先后推进，用时间轴给出：$' "$CM" && \
grep -q '^  读法：横轴从左到右是任务下发后经过的时间；每个圆点上方标出下发后的时刻，圆点下方写该时刻的判定与动作。$' "$CM" && \
grep -q '只对本份设计新增或改动到的处理入口' "$CM" && \
grep -q '^### 10. 算法与判断顺序$' "$CM" && \
grep -q '^- 要回答：每个处理入口按什么顺序做哪些判断和计算。$' "$CM" && \
grep -q '^### 11. 错误处理$' "$CM" && \
[ "$(grep -c '^### [0-9]' "$CM")" = "15" ] && \
! grep -q '线段图' "$CM" && echo TASK1_PASS || echo TASK1_FAIL
```

Expected: 输出 `TASK1_PASS`。出现 `TASK1_FAIL` 则按失败项对照 Spec 重新核对，改到通过。

- [ ] **Step 4: 改动范围核对**

Run:

```bash
git -C C:/Study/shared-skills diff --stat -- plugin/skills/detailed-design/references/criteria.md
git -C C:/Study/shared-skills diff -- plugin/skills/detailed-design/references/criteria.md
```

Expected: 只有 `criteria.md` 一处替换（第 70 行起新增对照表、示例、读法），没有其它行改动。

---

### Task 2: 修改两处版本号（B），运行校验

**Files:**
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`
- Test: Bash grep 断言（不落测试文件）与 `checks/verify.sh`。

**Interfaces:**
- Consumes: Spec「逐处改动 B」的版本号替换。
- Produces: 两处 `1.46.28` 版本号。

- [ ] **Step 1: 改动前核对原文**

Run:

```bash
sed -n '4p' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json
sed -n '9p' C:/Study/shared-skills/.claude-plugin/marketplace.json
```

Expected: 两行均为 `"version": "1.46.27",`；不一致就停下报告。

- [ ] **Step 2: 用 Edit 替换两处版本号**

按 Spec「逐处改动 B」把 `plugin.json` 第 4 行与 `marketplace.json` 第 9 行的 `"version": "1.46.27"` 各改为 `"version": "1.46.28"`。

- [ ] **Step 3: 验证改后文本**

Run:

```bash
P=C:/Study/shared-skills/plugin/.claude-plugin/plugin.json
M=C:/Study/shared-skills/.claude-plugin/marketplace.json
grep -q '"version": "1.46.28"' "$P" && grep -q '"version": "1.46.28"' "$M" && \
! grep -q '1.46.27' "$P" && ! grep -q '1.46.27' "$M" && echo TASK2_PASS || echo TASK2_FAIL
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

Expected: 已改文件只出现在上述三个文件（其它未提交项如 `.scratch/test-design-redesign/` 属既有，不纳入）；`plugin/` 与 `.claude-plugin/` 的 diff 只含 `criteria.md`、`plugin.json`、`marketplace.json`。
