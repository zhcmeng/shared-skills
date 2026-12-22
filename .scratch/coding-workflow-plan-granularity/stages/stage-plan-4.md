# 阶段 4 实施计划：清理三条旧问题（重复定义、阶段称呼、功能切片定义提前）

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按阶段 4 设计，改 `plugin/skills/coding-workflow/SKILL.md` 五处：第 3 节流程图两行补「功能切片」定义指针；第 4 节总则与 wayfinder 一节去重并把完整规则留在 wayfinder 一节；第 5 节高层设计第 2–8 条合并为对架构设计的引用；第 5 节开发第 6 条「详细设计阶段」改为「开发阶段」。

**Architecture:** 五处独立文本替换，按流程图、wayfinder、设计条款、名称统一的顺序改，最后全文核对旧句消失、新句在位并跑链接检查与仓库校验。

**Tech Stack:** Markdown（`SKILL.md`）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/coding-workflow-plan-granularity/stages/stage-design-4.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`；不改 `references/plan.md`、`checks/verify.d/95-coding-workflow-skill.sh`、`evals/coding-workflow-rules/`、其他技能与 `docs/`。
- 新文本逐字照 `stages/stage-design-4.md`「逐处改动」写入；不改阶段 3 已改的拆分判据文本与流程图 `plan.md` 行的其它文字。
- 去重只合并文字，不删规则内容；高层设计引用句须写明第 6 条结论文档改为 `high-level-design.md`。
- 第 5 节架构设计小节（第 158–167 行）不改；第 4 节其余段落、第 3 节流程图其它行、第 5 节开发其余条目不改。
- 本阶段不改版本号（阶段 5 抬 1.46.2 → 1.46.3）；不建测评阶段、不跑测评。
- 本次改动是 Markdown 文档，不涉及代码，没有适用的 `language-idioms` 条目，不引用语言判据。

## Review Focus

- wayfinder 规则合并时丢限定：wayfinder 一节必须仍含「不能代替用户输入或自行调用」「已经跑过，有地图时读它，按」「没有待定决策时可能不建地图或决策 ticket」「本技能不要求空的 `map.md` 或 `issues/`」「决策 ticket 由 `mattpocock-skills:wayfinder` 建」。
- 高层设计引用漏掉文件名覆盖：该节第 2 条必须同时写「同『架构设计』第 2–8 条」与「其中第 6 条的结论文档写 `high-level-design.md`」，否则不适用时结论文档会错写成 `architecture-design.md`。
- 定义指针漏在首次出现处：第 45 行必须含「每个开发阶段一个功能切片（定义见第 4 节写 plan.md 一条）」，第 63 行必须含「功能切片的定义与编号见第 4 节写 plan.md 一条」；不把定义正文复制进流程图。
- 阶段称呼漏改：全文不得再出现「详细设计阶段」；第 5 节开发第 6 条改为「开发阶段不涉及测评：……」，其余文字不动。
- 改到范围外或破坏流程图：`git diff --name-only -- plugin/skills/coding-workflow` 只列 `plugin/skills/coding-workflow/SKILL.md`；第 45、63 行行首形态、缩进与树形符号不动。

---

### Task 1: 第 3 节流程图两行补功能切片定义指针

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（第 45 行 `plan.md` 行、第 63 行「各功能切片的开发阶段」行）

**Interfaces:**
- Consumes: `stages/stage-design-4.md`「逐处改动」第 1 条。
- Produces: 两行流程图的新文字；Task 4 的核对依赖它。

- [ ] **Step 1: 改第 45 行 `plan.md` 行**

把：

```text
plan.md（阶段计划：按设计依赖排阶段，每个开发阶段一个功能切片；同时判断阶段 1、阶段 2 是否适用）
```

改为：

```text
plan.md（阶段计划：按设计依赖排阶段，每个开发阶段一个功能切片（定义见第 4 节写 plan.md 一条）；同时判断阶段 1、阶段 2 是否适用）
```

- [ ] **Step 2: 改第 63 行「各功能切片的开发阶段」行**

把：

```text
   ├── 各功能切片的开发阶段（编号见第 4 节写 plan.md 一条）
```

改为：

```text
   ├── 各功能切片的开发阶段（功能切片的定义与编号见第 4 节写 plan.md 一条）
```

- [ ] **Step 3: 核对两行新文字在位**

Run: `grep -F -c "每个开发阶段一个功能切片（定义见第 4 节写 plan.md 一条）" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "功能切片的定义与编号见第 4 节写 plan.md 一条" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

---

### Task 2: 第 4 节总则与 wayfinder 一节去重

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（第 94 行总则段、第 100 行 wayfinder 一节段）

**Interfaces:**
- Consumes: `stages/stage-design-4.md`「逐处改动」第 2 条。
- Produces: 总则指向 wayfinder 一节、wayfinder 一节写完整规则；Task 4 的核对依赖它。

- [ ] **Step 1: 改第 94 行总则段**

把：

```text
调用本技能即要求你按以下各节走完整流程。调用顺序见第 3 节的图。每个需求都从 `mattpocock-skills:wayfinder` 开始：先确认当前需求是否已经跑过 mattpocock-skills:wayfinder，没有就要求用户输入 `/mattpocock-skills:wayfinder` 并等待，不能代替用户输入或自行调用该技能；已经跑过，也先读地图，按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定项，再从需求环节继续。缺输入向用户提问，未经用户明确批准不得跳过任何环节。任意节点发现需要用户定夺的缺口，停止当前工作，请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket 并等待，完成后回到发现缺口的节点。
```

改为：

```text
调用本技能即要求你按以下各节走完整流程。调用顺序见第 3 节的图。每个需求都从 `mattpocock-skills:wayfinder` 开始，规则见下面的「`mattpocock-skills:wayfinder`」一节。缺输入向用户提问，未经用户明确批准不得跳过任何环节。任意节点发现需要用户定夺的缺口，停止当前工作，请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket 并等待，完成后回到发现缺口的节点。
```

- [ ] **Step 2: 改第 100 行 wayfinder 一节段**

把：

```text
每个需求都先跑，由用户输入 `/mattpocock-skills:wayfinder` 发起，模型不能自行调用；没有待定决策时可能不建地图或决策 ticket，照常进入下一步；本技能不要求空的 `map.md` 或 `issues/`，直接进入需求环节。有地图时读它，按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定项。决策 ticket 由 `mattpocock-skills:wayfinder` 建，有需要定夺的决策才建。
```

改为：

```text
每个需求都先跑，由用户输入 `/mattpocock-skills:wayfinder` 发起，模型不能代替用户输入或自行调用。先确认当前需求是否已经跑过 `mattpocock-skills:wayfinder`：没有，就要求用户输入 `/mattpocock-skills:wayfinder` 并等待；已经跑过，有地图时读它，按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定项，再从需求环节继续。没有待定决策时可能不建地图或决策 ticket，照常进入下一步；本技能不要求空的 `map.md` 或 `issues/`，直接进入需求环节。决策 ticket 由 `mattpocock-skills:wayfinder` 建，有需要定夺的决策才建。
```

- [ ] **Step 3: 核对指针与保留的限定在位**

Run: `grep -F -c "规则见下面的「`mattpocock-skills:wayfinder`」一节" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "不能代替用户输入或自行调用" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "已经跑过，有地图时读它，按" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

---

### Task 3: 高层设计小节合并引用与「详细设计阶段」改称

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（第 5 节高层设计第 172–178 行、第 5 节开发第 6 条第 187 行）

**Interfaces:**
- Consumes: `stages/stage-design-4.md`「逐处改动」第 3、4 条。
- Produces: 高层设计小节两行正文、开发第 6 条新称呼；Task 4 的核对依赖它。

- [ ] **Step 1: 把高层设计小节的第 2–8 条压缩为第 2 条引用**

保留第 1 条不变，删除第 2–8 条（第 172–178 行），在第 1 条后新增一条：

```markdown
2. 其余同「架构设计」第 2–8 条；其中第 6 条的结论文档写 `high-level-design.md`。
```

改完后该节正文为：

```markdown
1. 适用时由当前会话按 `shared-skills:high-level-design` 的模板与判据写 `high-level-design.md`，写前读模板。
2. 其余同「架构设计」第 2–8 条；其中第 6 条的结论文档写 `high-level-design.md`。
```

- [ ] **Step 2: 改第 5 节开发第 6 条**

把：

```text
6. 详细设计阶段不涉及测评：测试用例设计、评测配置、覆盖率与跑测都由独立的测评阶段补齐。
```

改为：

```text
6. 开发阶段不涉及测评：测试用例设计、评测配置、覆盖率与跑测都由独立的测评阶段补齐。
```

- [ ] **Step 3: 核对旧称呼消失、新引用在位**

Run: `grep -F -c "详细设计阶段" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `0`

Run: `grep -F -c "其余同「架构设计」第 2–8 条；其中第 6 条的结论文档写 `high-level-design.md`。" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

Run: `grep -F -c "6. 开发阶段不涉及测评：" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `1`

---

### Task 4: 全文核对与仓库校验

**Files:**
- Verify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: Task 1–3 的改动结果。
- Produces: 阶段 4 完成判据所需的核对结果。

- [ ] **Step 1: 确认改动只落在 `SKILL.md` 的指定位置**

Run: `git -C C:/Study/shared-skills diff --name-only -- plugin/skills/coding-workflow`
Expected: 只输出 `plugin/skills/coding-workflow/SKILL.md`

Run: `git -C C:/Study/shared-skills diff -- plugin/skills/coding-workflow/SKILL.md`
Expected: 只有第 45、63、94、100、172–178、187 行附近的 hunk，无其它 hunk；架构设计小节（第 158–167 行）与第 4 节其余段落未被改动

- [ ] **Step 2: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`
Expected: `检查了 2 个 Markdown 文件、0 条本地链接：没有坏链，0 条占位符（跳过）。`

- [ ] **Step 3: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh --changed`
Expected: 全部通过，输出里没有 `FAIL`

- [ ] **Step 4: 报告结果**

在对话里报告 Task 1–4 的核对结果（哪些检查通过、diff 在哪五处）；阶段 4 完成后再更新 `plan.md` 的阶段 4 完成记录。
