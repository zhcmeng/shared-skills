# 阶段 3 实施计划：coding-workflow 开发阶段与测评阶段的边界

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按阶段 3 设计，改 `plugin/skills/coding-workflow/SKILL.md` 五处（第 5 节开发第 6 条改写；第 4 节写 `plan.md` 一条与类型判断一条补归属；第 5 节测评段第 2、3 条与第 6 节产物树用词统一为「测评方案」/「落地方案」），再把两处版本号 1.46.13 → 1.46.14。

**Architecture:** 五处独立的文本替换，先改归属三处（第 5 节开发第 6 条、第 4 节两条），再统一测评相关用词，然后抬两处版本号，最后整体核对与校验、做交付前复查。

**Tech Stack:** Markdown（`SKILL.md`）；JSON（两处版本号文件）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/coding-workflow-eval-boundary/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md` 的 5 处（第 144、148、196、205、206、238 行），以及 `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json` 与 `C:/Study/shared-skills/.claude-plugin/marketplace.json` 两处版本号。
- 新文本逐字照 `stages/stage-design-3.md`「逐处改动」写入；不改原文的其它文字、全角 / 半角标点与缩进。
- 不改第 3 节总流程图、第 4 节第 10 条、第 5 节测评段的动作顺序、`plugin/skills/coding-workflow/references/` 下文件与阶段类型集合。
- 工作区另有并行的 README 改动（`plugin/rules/readme-purpose-only.md`、多个 README、`include.json`、`plugin.json` 与 `marketplace.json` 的 `description` 与 1.46.13 抬版）未提交，不属于本阶段；不动它们，只把两处 `version` 从 1.46.13 改成 1.46.14。
- 不设测评阶段、不跑测；本次是 Markdown 文本与 JSON 版本号改动，不涉及代码，没有适用的 `language-idioms` 条目。
- 不做本地提交（用户未要求）。

## Review Focus

- 第 5 节开发第 6 条漏写「按既有测评方案编排的测试运行器（如 `tests/run_tests.py`）归测评阶段，开发阶段不改，开发阶段的完成判据不要求它通过」或漏掉「开发自带的验证不属于测评」句，或把「新建或随实现更新既有六份都算」漏写。
- 第 144 行改写时把原句的「栏内测评项缺失或值不是「进行」「不进行」的，按「进行」处理并说明记载缺失」弄丢，或把「是否进行测评」改成了不同意思。
- 用词统一改错对象：全行里其它「设计文档」不应被改（例如第 148 行的「产出设计文档不算「开发」」、第 5 节其它条的「设计文档」）。
- 版本号只改了一处：`plugin.json` 与 `marketplace.json` 两处都必须是 `1.46.14`，且同文件 `description` 等其它字段不动。
- 改到范围外：`git diff --name-only` 里新增的改动只出现在 `plugin/skills/coding-workflow/SKILL.md` 与两处版本号文件中（另有并行的 README 改动，但那些应是本次改动前就在工作区的）。

---

### Task 1: 第 5 节开发第 6 条改写

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（第 196 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 1 条。
- Produces: 第 196 行的新文字；Task 5 的核对依赖它。

- [ ] **Step 1: 改第 196 行**

把：

```text
6. 开发阶段不涉及测评：测试用例设计、评测配置、覆盖率与跑测都由独立的测评阶段补齐。
```

改为：

```text
6. 开发阶段不涉及测评：测评方案（`shared-skills:test-case-design` 的六份，新建或随实现更新既有六份都算）、落成与跑测、覆盖项覆盖率统计都由独立的测评阶段做，开发阶段不做；按既有测评方案编排的测试运行器（如 `tests/run_tests.py`）归测评阶段，开发阶段不改，开发阶段的完成判据不要求它通过。开发自带的验证不属于测评：按实施计划做 TDD、写或改单元测试代码、跑这些测试确认本次代码改动，开发阶段照做。
```

- [ ] **Step 2: 核对新旧文字**

Run: `grep -F -c "归测评阶段，开发阶段不改，开发阶段的完成判据不要求它通过" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "测试用例设计、评测配置、覆盖率与跑测" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

---

### Task 2: 第 4 节排阶段规则两处补归属

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（第 144、148 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 2、3 条。
- Produces: 第 144、148 行的新文字；Task 5 的核对依赖它。

- [ ] **Step 1: 改第 144 行**

把：

```text
测评按 `requirements.md` 的「改动项与改动边界」栏里「是否进行测评」的回答分两路：选择「进行」的，有测评时测评独立成一个阶段，不与开发混在一个阶段，不因改动大小而省略；`plan.md` 里为它写一个阶段小节，类型标测评，四项照填，内容到该阶段再细化。选择「不进行」的，不设测评阶段。栏内测评项缺失或值不是「进行」「不进行」的，按「进行」处理并说明记载缺失。各类阶段怎么做见第 5 节。
```

改为：

```text
测评按 `requirements.md` 的「改动项与改动边界」栏里「测评」一项的回答分两路：选择「进行」的，有测评时测评独立成一个阶段，不与开发混在一个阶段，不因改动大小而省略；`plan.md` 里为它写一个阶段小节，类型标测评，四项照填，内容到该阶段再细化。选择「不进行」的，不设测评阶段。栏内测评项缺失或值不是「进行」「不进行」的，按「进行」处理并说明记载缺失。既有测评方案的随实现更新（六份）与按既有测评方案编排的测试运行器归测评阶段，开发阶段的「改哪些文件」、完成判据与实施计划都不含它们。各类阶段怎么做见第 5 节。
```

- [ ] **Step 2: 改第 148 行**

把：

```text
类型按阶段的主要动作判：落成或改动交付物（代码、技能、规则、文档等）的实施阶段算「开发」，涉及编码、技能调整的一律算「开发」，不能标成「其它」；架构设计、高层设计、测评阶段按各自的类型标，产出设计文档不算「开发」；只有检查、复查、准备、记录这类不产出交付物改动的阶段，才用「其它」。
```

改为：

```text
类型按阶段的主要动作判：落成或改动交付物（代码、技能、规则、文档等）的实施阶段算「开发」，涉及编码、技能调整的一律算「开发」，不能标成「其它」；架构设计、高层设计、测评阶段按各自的类型标，产出设计文档不算「开发」；既有测评方案随实现更新与按既有测评方案编排的测试运行器归测评阶段，不标「开发」；只有检查、复查、准备、记录这类不产出交付物改动的阶段，才用「其它」。
```

- [ ] **Step 3: 核对两行**

Run: `grep -F -c "栏里「测评」一项的回答分两路" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "既有测评方案的随实现更新（六份）与按既有测评方案编排的测试运行器归测评阶段，开发阶段的「改哪些文件」、完成判据与实施计划都不含它们。" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "既有测评方案随实现更新与按既有测评方案编排的测试运行器归测评阶段，不标「开发」" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

---

### Task 3: 测评段与产物树用词统一

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（第 205、206、238 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 4、5 条。
- Produces: 第 205、206、238 行的新文字；Task 5 的核对依赖它。

- [ ] **Step 1: 改第 205、206 行（第 5 节测评段第 2、3 条）**

把：

```text
2. 设计文档的目录在发起该技能时定：用户指定，没给就先问。
3. 设计文档写完后直接落成与跑测：测试项是技能、规则等给模型使用的内容时，由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`。
```

改为：

```text
2. 测评方案的目录在发起该技能时定：用户指定，没给就先问。
3. 测评方案写完后直接落成与跑测：测试项是技能、规则等给模型使用的内容时，由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`。
```

- [ ] **Step 2: 改第 238 行（第 6 节产物树）**

把：

```text
- 测评设计文档不在本树内：六份按 `shared-skills:test-case-design` 的产出表，第七份按需；目录在发起该技能时由用户指定、没给就先问。
```

改为：

```text
- 测评方案不在本树内：六份按 `shared-skills:test-case-design` 的产出表，第七份落地方案按需；目录在发起该技能时由用户指定、没给就先问。
```

- [ ] **Step 3: 核对**

Run: `grep -F -c "2. 测评方案的目录在发起该技能时定" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "3. 测评方案写完后直接落成与跑测" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "测评方案不在本树内" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "测评设计文档" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

---

### Task 4: 两处版本号 1.46.13 → 1.46.14

**Files:**
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`（第 4 行）
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`（第 9 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 6 条。
- Produces: 两处 `"version": "1.46.14"`；Task 5 的核对依赖它。

- [ ] **Step 1: 改 `plugin.json` 第 4 行**

把：

```json
  "version": "1.46.13",
```

改为：

```json
  "version": "1.46.14",
```

- [ ] **Step 2: 改 `marketplace.json` 第 9 行**

把：

```json
      "version": "1.46.13",
```

改为：

```json
      "version": "1.46.14",
```

- [ ] **Step 3: 核对两处**

Run: `grep -F -c '"version": "1.46.14"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`
Expected: 两个文件各 `1`

Run: `grep -F -c '"version": "1.46.13"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`
Expected: 两个文件各 `0`

---

### Task 5: 整体核对与校验

**Files:**
- Verify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`、两处版本号文件

**Interfaces:**
- Consumes: Task 1–4 的改动。
- Produces: 核对结果（供交付前复查与阶段完成判据使用）。

- [ ] **Step 1: 全文核对用词与归属**

Run: `grep -n "测试用例设计" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出（退出码 1）

Run: `grep -n "既有测评方案" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 3 行，分别在第 144、148、196 行（行号以实际为准，内容是「既有测评方案」所在的三处归属句）

Run: `grep -n "设计文档" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 不再出现第 205、206、238 行；其余命中都是原有的「设计文档」用法，没有被误改

- [ ] **Step 2: 仓库校验与链接检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`
Expected: 通过（退出码 0）

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`
Expected: `没有坏链`

- [ ] **Step 3: 确认改动范围**

Run: `git -C C:/Study/shared-skills diff --name-only -- plugin/skills/coding-workflow/SKILL.md plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json`
Expected: 列出这三个文件；这三个文件的 diff 只含本阶段改动（对照 `stages/stage-design-3.md`「逐处改动」的 6 处，外加工作区并行的 README 改动已改过的 `plugin.json`/`marketplace.json` 的 description 与 1.46.13 抬版）。

---

### Task 6: 交付前按 skill-judge 判据复查

**Files:**
- Verify: `C:/Study/shared-skills/plugin/skills/coding-workflow/`（`SKILL.md` 全文与 `references/criteria-checker-dispatch.md`、`references/plan.md`）

**Interfaces:**
- Consumes: Task 5 的核对结果；`plugin/skills/coding-workflow/` 改动后的技能包。
- Produces: 复查问题清单（在对话里出）与修复结果。

- [ ] **Step 1: 按 `shared-skills:skill-judge` 的判据复查改动后的技能包**

读改动后的 `SKILL.md` 全文与 `references/` 下两份文件；跑 `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`；按 skill-judge 七个组逐面检查，在对话里出问题清单（不落盘）。

- [ ] **Step 2: 修本次新引入的问题，修完再复查**

本次改动新引入的问题必须修掉；没有新引入的问题就记录「无」并结束本阶段。
