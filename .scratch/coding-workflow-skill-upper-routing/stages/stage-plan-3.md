# 阶段 3 实施计划：coding-workflow 与 test-case-design 的测评落成与跑测分流

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `stages/stage-design-3.md` 与 `requirements.md`，改 `coding-workflow/SKILL.md`、`test-case-design/SKILL.md`、`test-case-design/README.md` 里写死 `/skill-upper` 的表述，改为按测试项分流：测试项是技能、规则等给模型使用的内容时由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`；统一用「测试项」。

**Architecture:** 按文件分三个任务逐处替换原文，再做一个全文核对与仓库校验任务：先改 `coding-workflow` 的流程图与测评第 3 条，再改 `test-case-design` 的 `SKILL.md` 两处与 `README.md` 三处，最后用 grep 核对旧说法消失、新说法在位，并跑链接检查与 `checks/verify.sh`。

**Tech Stack:** Markdown（两个技能的 `SKILL.md` 与 README）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/coding-workflow-skill-upper-routing/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `plugin/skills/coding-workflow/SKILL.md`（两处）、`plugin/skills/test-case-design/SKILL.md`（两处）、`plugin/skills/test-case-design/README.md`（三处）；不改 `evals/`、`coding-workflow/references/`、`test-case-design/references/`、`test-case-design/scripts/`、`test-case-design/numbering.json`、`checks/`、`docs/` 与其它技能。
- 新文本逐字照 `stages/stage-design-3.md`「逐处改动」的 7 条原文写入；旧文本逐字照其中的「原」块替换。
- 口径统一用「测试项」「测试项是技能、规则等给模型使用的内容」「不调用 `/skill-upper`」；不写「直接执行」；不用「被测对象」。
- 版本号在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 已是 1.46.6（本次工作区已抬），只复核两处一致，不再改。
- 本次改动是 Markdown 文档，不涉及代码，没有适用的 `language-idioms` 条目，不引用语言判据。
- 不建测评阶段、不跑测；用户已明确跳过 `skill-judge`，不做交付前复查。

## Review Focus

- 流程图被改坏：第 71–74 行的行首缩进保持 `   │     → `，代码块围栏与 `├──`、`└──` 字符不动；只换文字内容。
- description 外层引号被破坏：`description: "..."` 的起止双引号与开头的 `name: test-case-design` 不动；只替换引号内的最后一句。
- 非技能测试项又被写成「按 `plan.md` 直接执行」：第 5 节第 3 条和流程图都不出现「直接执行」。
- 「被测对象」残留：三份文件改完后，除 `test-case-design/SKILL.md:170` 术语表避免列那处外，不再命中「被测对象」。
- README 漏改或改多：只改第 5、18、68 行的相应子句；第 18 行前半句「跑某个技能已有的评测用例……不在这里」保留原样。
- 改到范围外文件：`git diff --name-only` 只多出这三份文件（版本号两份已在工作区，属于本需求起点）。

---

### Task 1: 改 `coding-workflow/SKILL.md` 的测评阶段分流表述

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（第 71–74 行、第 193 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 1、2 条；`requirements.md` 范围内第 1 行。
- Produces: 第 3 节总流程图测评阶段行与第 5 节「测评」第 3 条统一为同一口径；Task 4 的核对依赖它。

- [ ] **Step 1: 替换第 3 节总流程图第 71–74 行**

把：

```text
   ├── 测评阶段（有测评时）：shared-skills:test-case-design
   │     → 用户确认设计文档
   │     → 被测对象是技能、规则等：/skill-upper 落成与跑测
   │     → 其它对象：按 plan.md 直接执行
```

改为：

```text
   ├── 测评阶段（有测评时）：shared-skills:test-case-design
   │     → 用户确认设计文档
   │     → 测试项是技能、规则等给模型使用的内容：/skill-upper 落成与跑测
   │     → 其它测试项：不调用 /skill-upper
```

- [ ] **Step 2: 替换第 5 节「测评」第 3 条（第 193 行）**

把：

```text
3. 设计文档经用户确认后落成与跑测：被测对象是技能、规则等时，由 `/skill-upper` 落成与跑测；其它对象不调用 `/skill-upper`，按 `plan.md` 里该阶段的目的、改哪些文件、关键实现点、完成判据直接执行。
```

改为：

```text
3. 设计文档经用户确认后落成与跑测：测试项是技能、规则等给模型使用的内容时，由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`。
```

- [ ] **Step 3: 核对新句在位、旧句消失**

Run: `grep -F -c "测试项是技能、规则等给模型使用的内容：/skill-upper 落成与跑测" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "其它测试项：不调用 /skill-upper" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "测试项是技能、规则等给模型使用的内容时，由 \`/skill-upper\` 落成与跑测；其它测试项不调用 \`/skill-upper\`。" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "被测对象" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

Run: `grep -F -c "按 \`plan.md\` 里该阶段的目的、改哪些文件、关键实现点、完成判据直接执行" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

---

### Task 2: 改 `test-case-design/SKILL.md` 的两处说法

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md`（第 3 行 description 的最后一句、第 35 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 3、4 条。
- Produces: description 与第 35 行的分流口径；Task 4 的核对依赖它。

- [ ] **Step 1: 替换第 3 行 description 内的最后一句**

把：

```text
照设计稿落成评测配置、跑测、按跑测结果改被测技能，都用 /skill-upper。
```

改为：

```text
测试项是技能、规则等给模型使用的内容时，照设计稿落成评测配置、跑测、按跑测结果改测试项，用 /skill-upper；其它测试项不调用 /skill-upper。
```

只换引号内的这一段，`description: "` 与行尾的 `"` 不动。

- [ ] **Step 2: 替换第 35 行（「管到哪为止」一节）整段**

把：

```text
**落成与跑测都不在这门技能里，用 `/skill-upper`。**落成是把设计稿变成盘上能跑的评测配置，跑测是跑起来看结果、照结论改判据——两件都在那边。这门技能到文档为止：用户直接点名要能跑的用例、手上还没有文档时，照旧先把六份出完，出完告诉他下一步用 `/skill-upper`。
```

改为：

```text
**落成与跑测都不在这门技能里；测试项是技能、规则等给模型使用的内容时，用 `/skill-upper`。**落成是把设计稿变成盘上能跑的评测配置，跑测是跑起来看结果、照结论改判据——两件都在那边。这门技能到文档为止：用户直接点名要能跑的用例、手上还没有文档时，照旧先把六份出完；测试项是技能、规则等给模型使用的内容时，出完告诉他下一步用 `/skill-upper`，其它测试项不调用 `/skill-upper`。
```

- [ ] **Step 3: 核对新句在位、旧句消失、frontmatter 完整**

Run: `grep -F -c "其它测试项不调用" C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md`
Expected: `2`（description 一处、第 35 行一处）

Run: `grep -F -c "改被测技能" C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md`
Expected: `0`

Run: `grep -F -c "**落成与跑测都不在这门技能里，用 \`/skill-upper\`。**" C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md`
Expected: `0`

Run: `sed -n '1,4p' C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md`
Expected: 第 1 行 `---`、第 2 行 `name: test-case-design`、第 3 行以 `description: "` 开头并以 `"` 结尾、第 4 行 `---`

---

### Task 3: 改 `test-case-design/README.md` 的三处说法

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/README.md`（第 5、18、68 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 5、6、7 条。
- Produces: README 三处与 `SKILL.md` 的口径一致；Task 4 的核对依赖它。

- [ ] **Step 1: 替换第 5 行**

把：

```text
三句分工：本技能只设计六份测评方案（六份通用测试设计文档）；`/skill-upper` 负责落成、跑测、按跑测结果改被测技能；两边交接的是六份测评方案，操作细节见 `SKILL.md`。
```

改为：

```text
三句分工：本技能只设计六份测评方案（六份通用测试设计文档）；测试项是技能、规则等给模型使用的内容时，`/skill-upper` 负责落成、跑测、按跑测结果改测试项，其它测试项不调用 `/skill-upper`；两边交接的是六份测评方案，操作细节见 `SKILL.md`。
```

- [ ] **Step 2: 替换第 18 行**

把：

```text
**跑某个技能已有的评测用例、或照跑出来的结果改那个技能，不在这里**——那是 `/skill-upper` 的活。这门技能只管设计用例；落成与跑测都在 `/skill-upper`。
```

改为：

```text
**跑某个技能已有的评测用例、或照跑出来的结果改那个技能，不在这里**——那是 `/skill-upper` 的活。这门技能只管设计用例；测试项是技能、规则等给模型使用的内容时，落成与跑测在 `/skill-upper`，其它测试项不调用 `/skill-upper`。
```

- [ ] **Step 3: 替换第 68 行**

把：

```text
**能跑的那些（可跑测试、评测用例）是从这六份推出来的**：成品里每条条目的编号都要搜得回文档里的那一条，评测用例的目录名照测试规程的编号与位次编。**落成与跑测都不在这门技能里**——照设计稿把配置摆到盘上、跑起来看结果、照结论改判据，都用 `/skill-upper`。这门技能到文档为止：你直接点名要能跑的用例、手上还没有文档时，Claude 照旧先把这六份出完，出完告诉你下一步用 `/skill-upper`。
```

改为：

```text
**能跑的那些（可跑测试、评测用例）是从这六份推出来的**：成品里每条条目的编号都要搜得回文档里的那一条，评测用例的目录名照测试规程的编号与位次编。**落成与跑测都不在这门技能里**——测试项是技能、规则等给模型使用的内容时，照设计稿把配置摆到盘上、跑起来看结果、照结论改判据，都用 `/skill-upper`，其它测试项不调用 `/skill-upper`。这门技能到文档为止：你直接点名要能跑的用例、手上还没有文档时，Claude 照旧先把这六份出完；测试项是技能、规则等给模型使用的内容时，出完告诉你下一步用 `/skill-upper`，其它测试项不调用 `/skill-upper`。
```

- [ ] **Step 4: 核对三处都改到、旧说法消失**

Run: `grep -F -c "其它测试项不调用 \`/skill-upper\`" C:/Study/shared-skills/plugin/skills/test-case-design/README.md`
Expected: `3`

Run: `grep -F -c "改被测技能" C:/Study/shared-skills/plugin/skills/test-case-design/README.md`
Expected: `0`

Run: `grep -F -c "落成与跑测都在 \`/skill-upper\`" C:/Study/shared-skills/plugin/skills/test-case-design/README.md`
Expected: `0`

---

### Task 4: 全文核对、版本号复核与仓库校验

**Files:**
- Verify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
- Verify: `C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md`
- Verify: `C:/Study/shared-skills/plugin/skills/test-case-design/README.md`
- Verify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Verify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 1、Task 2、Task 3 的改动结果。
- Produces: 阶段 3 完成判据所需的核对结果。

- [ ] **Step 1: 核对三份文件里旧说法只留下该留的**

Run: `grep -F -n "被测对象" C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md C:/Study/shared-skills/plugin/skills/test-case-design/README.md C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 只命中 `test-case-design/SKILL.md:170` 的术语表避免列 `| 测试项 | 测试用例、被测对象 | 指被测的那个东西 |`

Run: `grep -F -c "直接执行" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`（只剩「其它阶段」那个分支原有的「其它阶段（有其它类型时）：直接执行」）

- [ ] **Step 2: 确认改动范围**

Run: `git -C C:/Study/shared-skills diff --name-only`
Expected: 只列出 `plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/test-case-design/SKILL.md`、`plugin/skills/test-case-design/README.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；不含 `evals/`、`checks/`、`docs/` 或其它技能文件

- [ ] **Step 3: 复核版本号两处一致**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`
Expected: 两处都是 `1.46.6`

- [ ] **Step 4: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`
Expected: `检查了 2 个 Markdown 文件、0 条本地链接：没有坏链，0 条占位符（跳过）。`

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/test-case-design`
Expected: `检查了 15 个 Markdown 文件、55 条本地链接：没有坏链，0 条占位符（跳过）。`

- [ ] **Step 5: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`
Expected: 全部通过，输出里没有 `FAIL`

- [ ] **Step 6: 报告结果**

在对话里报告 Task 1–4 的核对结果（哪些检查通过、diff 是哪几处）；阶段 3 完成后再更新 `plan.md` 的阶段 3 完成记录。
