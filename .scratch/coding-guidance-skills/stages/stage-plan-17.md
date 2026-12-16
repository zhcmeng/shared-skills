# 按票 30 重排 coding-workflow SKILL.md Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `plugin/skills/coding-workflow/SKILL.md` 按票 30 重排为六节：适用范围、目的、总流程图、逐流程描述、各个阶段如何进行、产物。

**Architecture:** 先建立六节骨架，把现有 158 行按设计文档的映射表搬进去；再逐节改写：第 1、2 节新写，第 3 节的图保持阶段 1、2 的现行写法（当前会话读模板与判据、不跑 brainstorming 与 writing-plans），补按需读 language-idioms 的条目与「其它阶段」兜底分支；第 4 节只留 wayfinder、需求环节、写 `plan.md` 三条；第 5 节按五类阶段各写一段；最后改产物、骨架注释与版本号，按映射表逐条核对。

**Tech Stack:** Markdown、Bash、Claude Code 插件。

**Spec:** `.scratch/coding-guidance-skills/stages/stage-design-17.md`

## Global Constraints

- 版本号两处一致：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 都从 `1.45.15` 改为 `1.45.16`。
- 不改第三方技能；不改六门编码指导技能的判据文件 `references/criteria.md`；不改两份全局设计模板与校验脚本。
- 阶段 17 不改 `evals/`、不跑 `skill-up`；评测留给阶段 17.2。
- 技能名一律带命名空间：`superpowers:`、`mattpocock-skills:`、`shared-skills:`。
- 正文用中文；第三方栏目名、`Global Constraints` 等字段名照原文。
- 现有正文共 158 行，是重排输入；重排后每条规则都要在新结构里有位置，不能压缩成意思变了的话。
- 用户没有要求提交；本计划不包含 `git commit` 步骤。

## Review Focus

- 写 `plan.md` 那一条仍出现 `shared-skills:test-case-design`、`/skill-upper` 或目录规则：写计划时模型又会被阶段细节带走。任务 3 用负向 grep 查第 4 节的范围。
- 第 5 节某一段用「同架构设计段」「见第 4 条末」省写：读者要跨段拼规则。任务 4、5 用负向 grep 查。
- 图里阶段 1、2 被写成跑 `superpowers:brainstorming`、`superpowers:writing-plans` 或产出 `stage-design-1/2`（正文第 59 行不允许），或图末缺「其它阶段」兜底分支：图与第 4 节的类型取值、第 5 节五段对不上。任务 2 用正向 grep 与负向 grep 查。
- 旧节号引用漏改：正文指向不存在的节。任务 6、7 按设计文档的改写清单逐条 grep。
- 规则在搬迁中丢失或被改意：任务 7 按设计文档的映射表逐条 grep 关键句。

---

### Task 1: 建立六节骨架并搬迁现有内容

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: 无。
- Produces: 六个二级标题 `## 1. 适用范围` 至 `## 6. 产物`；后续任务在各节内改写文字。

- [ ] **Step 1: 记录搬迁前的基线**

Run:
```bash
grep -c "" plugin/skills/coding-workflow/SKILL.md
grep -n "^## " plugin/skills/coding-workflow/SKILL.md
```
Expected: 行数为 158 左右；现有标题为 `## 1. 调用顺序`、`## 2. 需求环节`、`## 3. 设计阶段的技术检查与文档状态`、`## 4. 语言判据依据`、`## 5. 产物`。

- [ ] **Step 2: 建立六节标题**

按设计文档「六节各自的内容」表，把现有标题改成：

```text
## 1. 适用范围
## 2. 目的
## 3. 总流程图
## 4. 逐流程描述
## 5. 各个阶段如何进行
## 6. 产物
```

现有内容先按设计文档「原正文每条规则的新位置」表搬到对应节下，文字不动：开篇段落进第 4 节；第 1 节的图进第 3 节；第 2 节整段进第 4 节；第 3 节拆进第 4 节需求环节条与第 5 节各段；第 4 节语言判据进第 5 节；第 5 节产物进第 6 节。第 1、2 节先留空标题。

- [ ] **Step 3: 验证骨架与内容都在**

Run:
```bash
grep -n "^## " plugin/skills/coding-workflow/SKILL.md
grep -c "mattpocock-skills:wayfinder\|shared-skills:test-case-design\|shared-skills:language-idioms\|Status: frozen" plugin/skills/coding-workflow/SKILL.md
```
Expected: 六个标题按顺序出现；关键内容仍在（命中数大于 0）。

---

### Task 2: 写第 1、2 节，改第 3 节的图

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 1、2、3 节）

**Interfaces:**
- Consumes: Task 1 的六节骨架。
- Produces: 适用范围与目的两节；第 3 节的图，后续任务引用它作为顺序来源。

- [ ] **Step 1: 确认新内容尚不存在（负向基线）**

Run:
```bash
grep -n "## 1. 适用范围\|单点事实问答\|流程被跳过" plugin/skills/coding-workflow/SKILL.md
```
Expected: 只有 `## 1. 适用范围` 标题，没有「单点事实问答」「流程被跳过」。

- [ ] **Step 2: 写第 1 节**

按设计文档「六节各自的内容」表写：适用是需求开发类工作，不管要改的是自有技能、第三方技能、项目规则、语言条目、代码还是文档；不适用是单点事实问答、资料检索整理、一次性命令、没有交付物的讨论；末尾一句「执行中改第三方技能时按其原有约定调用、不覆盖它的要求」。

- [ ] **Step 3: 写第 2 节**

按设计文档同一张表写：本技能规定从需求到实施每一步调哪门技能、产物放在哪；目的是解决流程被跳过、该加载的技能没加载、产物落点不一致；每个需求按同一条路径走完。

- [ ] **Step 4: 改第 3 节的图**

第 3 节正文就是下面这张图，照它写：

```text
wayfinder（用户输入 /mattpocock-skills:wayfinder 发起）
   │  地图的 Not yet specified 清空；没有待定决策时留空
   ▼
需求环节（当前会话的模型主持）
   │  读 shared-skills:nonfunctional-requirements 的清单，只问缺项
   │  按 shared-skills:requirements-doc 的模板整理 requirements.md
   │  按 shared-skills:nonfunctional-requirements 的模板整理 nonfunctional-requirements.md
   ▼
plan.md（按设计依赖拆成阶段；同时判断阶段 1、阶段 2 是否适用）
   │
   ├── 阶段 1：架构设计（全局）
   │     不适用：当前会话读 shared-skills:architecture-design 模板的「不适用模板」
   │             → 写 architecture-design.md → 用户确认 → Status: frozen
   │     适用：当前会话读 shared-skills:architecture-design 的模板与判据
   │             （按需读 shared-skills:language-idioms 的条目）
   │             → 写 architecture-design.md
   │             → builder check → 用户批准 → Status: frozen
   ├── 阶段 2：高层设计（全局）
   │     不适用：当前会话读 shared-skills:high-level-design 模板的「不适用模板」
   │             → 写 high-level-design.md → 用户确认 → Status: frozen
   │     适用：当前会话读 shared-skills:high-level-design 的模板与判据
   │             （按需读 shared-skills:language-idioms 的条目）
   │             → 写 high-level-design.md
   │             → builder check → 用户批准 → Status: frozen
   ├── 各功能切片的开发阶段（编号见第 4 节写 plan.md 一条）
   │     superpowers:brainstorming + shared-skills:detailed-design
   │     + shared-skills:language-idioms
   │     → builder check → 用户批准 → stages/stage-design-<阶段编号>.md
   │     → superpowers:writing-plans → 执行
   ├── 测评阶段（有测评时）：shared-skills:test-case-design
   │     → 用户确认设计文档 → /skill-upper 落成与跑测
   └── 其它阶段（有其它类型时）：直接执行
         → 按 plan.md 的目的、改哪些文件、关键实现点、完成判据做

任意节点发现需要用户定夺的缺口
   → 请用户输入 /mattpocock-skills:wayfinder 补一张决策 ticket
   → 等待用户完成 → 回到发现缺口的节点
```

相对现行第 1 节的图，只有三处改动：

1. 阶段 1、2 的适用分支各加一行 `（按需读 shared-skills:language-idioms 的条目）`，在「当前会话读 … 的模板与判据」那一行的下一行。不适用分支不加；阶段 1、2 仍不跑 `superpowers:brainstorming` 与 `superpowers:writing-plans`、不产出 `stage-design-1/2`。
2. 图末补「其它阶段」兜底分支：`└── 其它阶段（有其它类型时）：直接执行`，下一行 `→ 按 plan.md 的目的、改哪些文件、关键实现点、完成判据做`；原测评分支的 `└──` 改成 `├──`。
3. 图内旧节号引用改：`编号见第 1 节第 3 条` 改为 `编号见第 4 节写 plan.md 一条`。

- [ ] **Step 5: 验证**

Run:
```bash
grep -n "## 1. 适用范围\|## 2. 目的\|## 3. 总流程图" plugin/skills/coding-workflow/SKILL.md
grep -c "按需读 shared-skills:language-idioms 的条目" plugin/skills/coding-workflow/SKILL.md
grep -n "其它阶段" plugin/skills/coding-workflow/SKILL.md
grep -n "stage-design-1\|stage-design-2" plugin/skills/coding-workflow/SKILL.md
grep -n "编号见第 1 节第 3 条" plugin/skills/coding-workflow/SKILL.md
```
Expected: 三个标题存在；`按需读 shared-skills:language-idioms 的条目` 命中 2 次（阶段 1、2 各一次）；「其它阶段」命中；`stage-design-1` / `stage-design-2` 无命中；最后一条无命中。

---

### Task 3: 写第 4 节逐流程描述

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 4 节）

**Interfaces:**
- Consumes: Task 1 搬来的开篇段落、wayfinder 条与需求环节整段。
- Produces: 第 4 节四条：总则、wayfinder、需求环节、写 `plan.md`；第 5 节被引用为「各类阶段怎么做见第 5 节」。

- [ ] **Step 1: 确认写 `plan.md` 条的边界尚未写对（负向基线）**

Run:
```bash
grep -n "各类阶段怎么做见第 5 节" plugin/skills/coding-workflow/SKILL.md
```
Expected: 无命中。

- [ ] **Step 2: 写总则**

把开篇第 1 段的规则并进第 4 节开头：调用即走完整流程、每个需求从 `mattpocock-skills:wayfinder` 开始、缺输入提问、未经用户明确批准不跳过任何环节。

- [ ] **Step 3: 写 wayfinder 条**

合并开篇第 3、4 段与第 1 节第 1 条：用户输入 `/mattpocock-skills:wayfinder` 发起，模型不能自行调用；没有待定决策时可能不建地图或决策 ticket；不要求空的 `map.md` 或 `issues/`；有地图时读它，按其地图完成条件确认没有待定项；决策 ticket 有需要定夺的才建。

- [ ] **Step 4: 写需求环节条**

把现有第 2 节七条整段移来；补上原第 3 节的两套文档状态里属于需求文档的部分（第 95 行）：Status 每次只填一个值；`needs-info` 与 `ready` 的定义；非功能结论也标 `ready`；出现缺口或变更时受影响的一份退回、另一份保持并写依据；重新核对时两份一起过再恢复。原「核对与产物见第 2 节」改成「见本条」；「按第 3 节的状态规则」改成「按第 5 节架构设计段、高层设计段的状态规则」。需求环节不派子代理这句也并进本条。

- [ ] **Step 5: 写写 `plan.md` 条**

按设计文档「第 4 节写 `plan.md` 一条的边界」逐项写：拆阶段、判断阶段 1、2 适用性（职责见第 5 节）、类型五取值、编号建议（含中间插入顺延）、五栏目、每阶段一个小节与四字段（照填可粗）、子阶段与已完成标记、测评独立成阶段、末尾「各类阶段怎么做见第 5 节」。这一条不写任何一类阶段用哪门技能、技术检查、状态、测评目录与执行。

- [ ] **Step 6: 验证**

Run:
```bash
grep -n "各类阶段怎么做见第 5 节" plugin/skills/coding-workflow/SKILL.md
awk '/^## 4\. 逐流程描述/,/^## 5\./' plugin/skills/coding-workflow/SKILL.md | grep -n "test-case-design\|/skill-upper\|目录在发起"
```
Expected: 第一条有命中；第二条无命中（第 4 节范围内不出现测评技能名、执行工具与目录规则）。

---

### Task 4: 写第 5 节的架构设计与高层设计两段

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 5 节前两段）

**Interfaces:**
- Consumes: Task 1 搬来的第 3 节内容。
- Produces: 两段各含：适用流程、技术检查、状态细则、谁维护状态、不适用处理六条、改判、语言判据依据、职责清单。

- [ ] **Step 1: 确认两段尚未写出（负向基线）**

Run:
```bash
grep -n "^### 架构设计\|^### 高层设计" plugin/skills/coding-workflow/SKILL.md
```
Expected: 无命中。

- [ ] **Step 2: 写架构设计段**

按设计文档「第 5 节五段的写法」的架构设计段 1 至 8 条逐条写。技术检查细则写全，不写「同架构设计段」；不适用层的六条共同规则在本段写一遍；职责清单写架构层五项；语言判据依据在本段写一遍。

- [ ] **Step 3: 写高层设计段**

与架构设计段同构，模板换 `shared-skills:high-level-design`，产物换 `high-level-design.md`，阶段编号 2，职责清单换高层四项。技术检查、状态细则、谁维护状态、不适用六条、改判、语言判据依据每条都在本段写出，不写「同架构设计段」。

- [ ] **Step 4: 验证**

Run:
```bash
grep -n "^### 架构设计\|^### 高层设计" plugin/skills/coding-workflow/SKILL.md
grep -c "builder-check-prompt.md" plugin/skills/coding-workflow/SKILL.md
grep -n "同架构设计段\|同高层设计段" plugin/skills/coding-workflow/SKILL.md
```
Expected: 两个小标题存在；`builder-check-prompt.md` 至少命中 2 次；最后一条无命中。

---

### Task 5: 写第 5 节的开发、测评、其它三段

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 5 节后三段）

**Interfaces:**
- Consumes: Task 4 的两段与 Task 1 搬来的第 1 节第 4 条内容。
- Produces: 第 5 节五段齐全。

- [ ] **Step 1: 确认三段尚未写出（负向基线）**

Run:
```bash
grep -n "^### 开发\|^### 测评\|^### 其它" plugin/skills/coding-workflow/SKILL.md
```
Expected: 无命中。

- [ ] **Step 2: 写开发段**

按设计文档「第 5 节五段的写法」的开发段 1 至 9 条逐条写：技能调用与「跑指 Skill 工具」、Written Design 六类与判据归属、完整 Written Design 无例外与阶段 1、2 不套、技术检查细则（写全）、用户批准与不设状态字段、`writing-plans` 写实施计划、`Spec` 字段、不新增停止条件与七项判据、语言判据两处落点、谁维护状态。

- [ ] **Step 3: 写测评段与其它段**

测评段按设计文档测评段 1 至 4 条写；其它段按其它段 1 至 3 条写。

- [ ] **Step 4: 验证**

Run:
```bash
grep -n "^### 开发\|^### 测评\|^### 其它" plugin/skills/coding-workflow/SKILL.md
grep -n "直接执行" plugin/skills/coding-workflow/SKILL.md
```
Expected: 三个小标题存在；「直接执行」有命中。

---

### Task 6: 改第 6 节、骨架注释与版本号

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 6 节）
- Modify: `plugin/skills/coding-workflow/references/plan.md`（第 25 行注释）
- Modify: `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 1 搬来的产物内容。
- Produces: 产物树、产物表、注意事项；骨架注释与版本号。

- [ ] **Step 1: 确认旧引用尚在（负向基线）**

Run:
```bash
grep -n "第 1 节第 3 条" plugin/skills/coding-workflow/SKILL.md plugin/skills/coding-workflow/references/plan.md
```
Expected: 产物表 `plan.md` 行与骨架第 25 行各命中一次。

- [ ] **Step 2: 改第 6 节**

产物树、产物表、注意事项整段移入；产物表 `plan.md` 行的「格式见第 1 节第 3 条」改为「格式见第 4 节写 `plan.md` 一条」；其余文字原样。

- [ ] **Step 3: 改骨架注释**

`references/plan.md` 第 25 行改成：

```text
<!-- 栏目与字段的写法见 coding-workflow 技能正文第 4 节写 plan.md 一条。 -->
```

- [ ] **Step 4: 改版本号**

两处 `1.45.15` 改为 `1.45.16`。

- [ ] **Step 5: 验证**

Run:
```bash
grep -n "第 1 节第 3 条" plugin/skills/coding-workflow/SKILL.md plugin/skills/coding-workflow/references/plan.md
grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
```
Expected: 第一条无命中；两处版本号都是 `1.45.16`。

---

### Task 7: 按映射表逐条核对与最终校验

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（只补漏）

**Interfaces:**
- Consumes: Task 2 至 6 的全部改动。
- Produces: 可交付的重排后正文。

- [ ] **Step 1: 按映射表逐条查关键句**

打开 `.scratch/coding-guidance-skills/stages/stage-design-17.md` 的「原正文每条规则的新位置」表，从上到下每条在新正文里 grep 一个特征句。Expected: 每条都能在新正文找到；找不到的记下来，回对应任务补。

- [ ] **Step 2: 按旧节号改写清单逐条查**

对设计文档「正文内部旧节号引用改写清单」的七行逐行 grep 原句与改后句。Expected: 原句 0 命中，改后句命中；`references/plan.md` 那条在骨架文件里查。

- [ ] **Step 3: 负向检查**

Run:
```bash
grep -n "同架构设计段\|同高层设计段\|见第 4 条末\|见第 2 节\|见第 1 节的图" plugin/skills/coding-workflow/SKILL.md
awk '/^## 4\. 逐流程描述/,/^## 5\./' plugin/skills/coding-workflow/SKILL.md | grep -n "test-case-design\|/skill-upper"
```
Expected: 两条都无命中。

- [ ] **Step 4: 跑校验脚本**

Run:
```bash
bash checks/verify.sh --changed
```
Expected: 全部通过，无报错。

- [ ] **Step 5: 结构核对**

Run:
```bash
grep -n "^## " plugin/skills/coding-workflow/SKILL.md
grep -c "" plugin/skills/coding-workflow/SKILL.md
```
Expected: 六节标题按顺序出现；正文行数不少于 158（重排后规则全在，通常会更多）。

## Self-Review

- 设计文档的六节、五段、映射表、改写清单、判据答复，都有对应任务：六节骨架任务 1；第 1、2、3 节任务 2；第 4 节任务 3；第 5 节任务 4、5；第 6 节与骨架任务 6；逐条核对任务 7。
- 每个任务都有负向基线与正向验证；任务之间不共享未定义的名称，节标题与段标题在任务 1、4、5 定义。
- Review Focus 的五行各有验证步骤：第 1 行任务 3 Step 6；第 2 行任务 4、5；第 3 行任务 2；第 4 行任务 6、7；第 5 行任务 7。
- 没有把设计文档全文抄进计划；关键句与验证命令给出，正文由实施者按设计文档写。