# 按票 18 到 29 修正 coding-workflow Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把票 18 到 29 的定案落进 `coding-workflow` 的正文、骨架、两份设计模板、两份设计技能 `SKILL.md` 与校验脚本。

**Architecture:** 先改第 1 节的调用顺序图，再按图改开头与节点说明；第 2 到 4 节把第三方内容改为「写明读哪一节 + 写前读」；第 5 节与骨架统一叫法；两份模板分成「适用模板」与「不适用模板」；最后改校验脚本与版本号。

**Tech Stack:** Markdown、Bash、Claude Code 插件。

**Spec:** `.scratch/coding-guidance-skills/stages/stage-design-16.md`

## Global Constraints

- 版本号两处一致：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 都改为 `1.45.15`。
- 不改第三方技能；不改六门编码指导技能的判据文件 `references/criteria.md`。
- 阶段 16 不改 `evals/`、不跑 `skill-up`；评测留给阶段 16.2。
- 技能名一律带命名空间：`superpowers:`、`mattpocock-skills:`、`shared-skills:`。
- 正文用中文；第三方栏目名与 `Global Constraints` 等字段名照原文。
- 用户没有要求提交；本计划不包含 `git commit` 步骤。

## Review Focus

- 图改了、节点说明没改，或反过来：两处对阶段 1、2 的产物与技能调用说法不一致。任务 1 的验证同时查图和条目。
- 正文残留旧的六类中文栏目名、「三份技能的前置」或「正文一段即可」：模型仍按旧写法产出。任务 3 用负向 grep 查。
- 产物树删了 `glossary.md`、脚本仍在必检：`verify.sh` 报错。任务 7 同步改脚本。
- 模板分节后栏目层级被产出文档照抄成 `###`：模板顶部说明必须写清产出文档用 `##`。任务 6 用 grep 查说明句。
- 两份设计技能 `SKILL.md` 的默认行为被误删，而不是加宿主覆盖句：单独使用时失去原有行为。任务 6 用正向 grep 查默认句与覆盖句同时存在。

---

### Task 1: 改 SKILL.md 开头与第 1 节

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（开头第 10 到 16 行、第 1 节的图与第 1 到 4 条）

**Interfaces:**
- Consumes: 无。
- Produces: 第 1 节的图与节点说明，后续任务按同一套叫法与阶段产物写第 2 到 5 节。

- [ ] **Step 1: 记录当前旧文本，作为负向检查基线**

Run:
```bash
grep -n "之后依次完成\|map、ticket 留空\|stage-design-1.md\|stage-design-2.md\|三份技能的前置" plugin/skills/coding-workflow/SKILL.md
```
Expected: 至少命中「之后依次完成」「map、ticket 留空」与图里的 `stage-design-1.md`、`stage-design-2.md`。

- [ ] **Step 2: 改开头总述**

把第 10 行改成：

```text
调用本技能即要求你按以下各节走完整流程。调用顺序见第 1 节的图。每个需求都从 `mattpocock-skills:wayfinder` 开始：先确认当前需求是否已经跑过 wayfinder，没有就要求用户输入 `/mattpocock-skills:wayfinder` 并等待，不能代替用户输入或自行调用该技能；已经跑过，就从需求环节继续。缺输入向用户提问，未经用户明确批准不得跳过任何环节。
```

第 10 行之后保留「本技能规定从需求到实施每一步调哪门技能、产物放在哪」那段，六门技能名加 `shared-skills:` 前缀。

把「没有待定决策时，`map.md`、`issues/` 建出来是空的也照常继续」那段改成：

```text
没有待定决策时，`mattpocock-skills:wayfinder` 可能不建地图；本技能不要求空的 `map.md` 或 `issues/`，直接进入需求环节。有地图时读它，按 wayfinder 的规则确认没有待定项。
```

把「是否建 ticket、是否建 `glossary.md`」那段改成：

```text
决策 ticket 由 `mattpocock-skills:wayfinder` 建，有需要定夺的决策才建。
```

- [ ] **Step 3: 改第 1 节的图**

按设计文档「SKILL.md 开头与第 1 节」一节重画。要点：

- wayfinder 节点：`mattpocock-skills:wayfinder`，注明有地图时读它、没有待定决策时可能不建地图。
- 阶段 1、2 的适用分支：当前会话读 `shared-skills:architecture-design` 或 `shared-skills:high-level-design` 的模板与判据 → 写全局设计文档 → builder check → 用户批准 → `Status: frozen`。不出现 `stages/stage-design-1.md`、`stages/stage-design-2.md` 与 `writing-plans`。
- 不适用分支：当前会话读模板的「不适用模板」→ 写结论文档 → 用户确认 → `Status: frozen`。
- 开发阶段：`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms` → builder check → 用户批准 → `stages/stage-design-<阶段编号>.md` → `superpowers:writing-plans` → 执行。
- 测评阶段：`shared-skills:test-case-design` → 用户确认设计文档 → `/skill-upper` 落成与跑测。
- 图末尾加回退边：任意节点发现需要用户定夺的缺口 → 请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket → 等待用户完成 → 回到发现缺口的节点。

- [ ] **Step 4: 改第 1 节第 1 到 4 条**

按设计文档「SKILL.md 开头与第 1 节」一节改：

- 第 1 条：wayfinder 入口、模型不能自行调用、可能不建地图、有地图时读它。
- 第 2 条：需求环节位置与主持方式，指向第 2 节。
- 第 3 条：`plan.md` 是阶段计划；拆分依据；阶段 1、2 的适用性判断写进「目的」；阶段 1、2 适用时当前会话写全局设计文档，不调 brainstorming 与 writing-plans，不产出 `stage-design-1/2` 与对应实施计划；测评阶段独立，目录与文件名按 `test-case-design` 的产出表，执行由 `/skill-upper`；保留五个栏目、类型字段与编号建议。
- 第 4 条：只写开发阶段的技能组合与 builder check；「只读 SKILL.md 或 `builder-check-prompt.md` 不算发起技能」限定为开发阶段的 brainstorming 与 detailed-design 调用；保留「详细设计阶段不涉及测评」。
- 第 4 条之后补一句：阶段 1、2 不通过 Skill 工具发起两门设计技能；技术检查读 `builder-check-prompt.md` 派子代理。

- [ ] **Step 5: 验证图与条目一致**

Run:
```bash
grep -n "stage-design-1.md\|stage-design-2.md\|writing-plans" plugin/skills/coding-workflow/SKILL.md | head -n 20
grep -n "Status: frozen\|/skill-upper\|补一张决策 ticket" plugin/skills/coding-workflow/SKILL.md
```
Expected: 第一条不再命中图里的 `stage-design-1.md`、`stage-design-2.md`；`writing-plans` 只出现在开发阶段分支与第 3、4 节的开发阶段说明里。第二条命中图里的 `Status: frozen`、测评阶段 `/skill-upper` 与图末尾回退边。

---

### Task 2: 改 SKILL.md 第 2 节

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 2 节第 1、6、7 条）

**Interfaces:**
- Consumes: Task 1 的 wayfinder 入口与回退边叫法。
- Produces: 需求环节的补票规则与不适用写法，第 3 节引用同一套。

- [ ] **Step 1: 改第 1 条**

删掉「它的硬要求是设计获批后调 `superpowers:writing-plans`」这句转述，改成：

```text
1. **位置**：wayfinder 之后、`plan.md` 之前。由当前会话的模型主持，不通过 `superpowers:brainstorming`（需求环节没有设计文档）。
```

- [ ] **Step 2: 改第 6 条**

把「需要用户定夺的缺口（多方案取舍、影响范围边界）回 wayfinder 补票」改成：

```text
需要用户定夺的缺口（多方案取舍、影响范围边界），请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket 并等待，模型不能自行调用该技能。
```

同一段后面的「不回 wayfinder」保留，但把 `wayfinder` 写成 `mattpocock-skills:wayfinder`。

- [ ] **Step 3: 改第 7 条**

删掉三列表格与程序形态、有无数据库、有无外部调用、部署环境四个维度的写法，改成：

```text
7. **非功能约束整份不适用**：清单筛完没有适用条目时，`nonfunctional-requirements.md` 仍建，正文按 `shared-skills:nonfunctional-requirements` 模板的「模板说明：不适用时的写法」一节写；写前读该节，不在这里抄表格与维度。`Status` 标 `ready`。用户核对后明确说一项都不涉及的，按这条写结论文档，`Status` 直接标 `ready`，不再逐条追问，也不停下等用户确认结论文档，写完接着进入 `plan.md` 与设计阶段；只有用户没有明确表态、或清单与用户说法明显冲突且用户未核对时，才按适用处理，照常逐条问，筛完没有适用条目的，结论文档经用户核对后标 `ready`。
```

- [ ] **Step 4: 验证**

Run:
```bash
grep -n "硬要求\|回 wayfinder\|程序形态\|有无数据库\|有无外部调用" plugin/skills/coding-workflow/SKILL.md
grep -n "模板说明：不适用时的写法\|补一张决策 ticket" plugin/skills/coding-workflow/SKILL.md
```
Expected: 第一条无命中。第二条命中第 2 节第 6、7 条。

---

### Task 3: 改 SKILL.md 第 3 节

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 3 节开头、详细设计段、技术检查、状态归属、不适用层、实现阶段）

**Interfaces:**
- Consumes: Task 1 的阶段 1、2 分支与开发阶段分支。
- Produces: 第 3 节的检查时点、状态归属与详细设计栏目规则。

- [ ] **Step 1: 改第 3 节开头**

把「每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写……」改成：

```text
开发阶段的设计文档按 `superpowers:brainstorming` 写，按技能文档要求的栏目与头部写全；实施计划按 `superpowers:writing-plans` 写。阶段 1、2 的全局设计文档由当前会话按 `shared-skills:architecture-design` 或 `shared-skills:high-level-design` 的模板写，不调用 `superpowers:brainstorming`。
```

- [ ] **Step 2: 改详细设计段**

删掉「意图与为什么；目标与非目标（或反目标）；约束；方案；已定的做法；留给实施者的」这条六类中文列表，改成：

```text
详细设计阶段（`stages/stage-design-N.md`）写之前先读 `superpowers:brainstorming` 的 The Written Design 一节；一级栏目名、顺序与每栏内容照原文，栏目名用英文原文，正文中文。`shared-skills:detailed-design` 判据的内容必须写进对应的原文栏目，只写在别的栏目里不算落进对应类：判据 1（设计范围：这次设计的是哪个模块的哪段处理）写进 `goals, non-goals, anti-goals`；判据 2（上层约束的承接）、判据 13（非功能约束的详细层应对）写进 `constraints`；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组写进 `the parts of the how they decided, as they decided them`；判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。阶段 1、2 的全局设计文档（`architecture-design.md`、`high-level-design.md`，各有模板）不套这个结构。开发阶段一律按完整 Written Design 写并做 builder check，不适用原文的「小改动短设计、不做 builder check」例外。
```

- [ ] **Step 3: 改技术检查与状态归属**

技术检查第一条改成：

```text
- 每个适用的设计阶段在冻结或写实施计划之前做一次技术检查：阶段 1、2 在 `Status: frozen` 之前，开发阶段在 `superpowers:writing-plans` 之前。用 `superpowers:brainstorming` 自带的 builder check 子代理，把四门技能的判据作为额外输入交给它——`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design` 按当前阶段给本层判据，`shared-skills:language-idioms` 给语言判据。不新增流程节点，不新增审查技能。
```

「谁写文档谁维护状态」改成：

```text
- 谁写文档谁维护状态：需求文档归需求环节的宿主；阶段 1、2 的全局设计文档归当前会话；开发阶段的设计文档归 `superpowers:brainstorming`；不适用层的结论文档例外，由当前会话写并维护（见下一段）。技能只提供模板与判据，不写状态字段。
```

- [ ] **Step 4: 改不适用层与实现阶段**

不适用层第三条删掉「文档正文一段即可」与示例代码块，改成：

```text
- 不适用层仍建对应的全局设计文档，正文按 `shared-skills:architecture-design` 或 `shared-skills:high-level-design` 模板的「不适用模板」一节写；写前读该节，不在这里抄表格与维度。`Status` 照设计文档两态走 `draft` → `frozen`，由当前会话写并维护，用户确认后即可冻结，不要求 builder check。
```

下一条删掉「三份技能的前置只检查 `Status`，冻结即满足」，只留：

```text
- 不适用层不经 `superpowers:brainstorming`、不派 builder check、不进 `superpowers:writing-plans`、不执行。结论文档不是设计，没有设计内容可供检查或落地。
```

实现阶段第一条的 `Spec` 改成：

```text
- 开发阶段的 `superpowers:writing-plans` 的 `Spec` 字段写当前阶段的设计文档 `stages/stage-design-N.md`；该文档在开头引用它依赖的 `architecture-design.md` 与 `high-level-design.md`，执行技能顺着引用读全局设计，不把三份都塞进 `Spec` 字段。
```

- [ ] **Step 5: 验证**

Run:
```bash
grep -n "意图与为什么\|目标与非目标（或反目标）\|三份技能的前置\|正文一段即可\|每个适用的设计阶段，设计文档按" plugin/skills/coding-workflow/SKILL.md
grep -n "goals, non-goals, anti-goals\|the parts of the how they decided\|小改动短设计\|不适用模板" plugin/skills/coding-workflow/SKILL.md
```
Expected: 第一条无命中。第二条命中详细设计段与不适用层。

---

### Task 4: 改 SKILL.md 第 4 节与第 5 节产物

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 4 节、第 5 节产物树与产物表）

**Interfaces:**
- Consumes: Task 3 的引用规则与状态归属。
- Produces: 产物树、产物表与叫法，Task 7 的脚本按这一节调整必检列表。

- [ ] **Step 1: 改第 4 节**

把引用 language-idioms 的写法改成：

```text
设计文档与实施计划引用语言判据时，按 `shared-skills:language-idioms` 的引用规则写条目名；引用前读该技能，不凭记忆。条目名是判据的定位符，写出来用户才能核对依据是哪一条。

落点：设计文档写在依赖该判据的决定处；实施计划写在 `Global Constraints` 对应那一行。两处都不新增字段。
```

- [ ] **Step 2: 改产物树**

- `map.md`、`issues/` 的产出者写 `mattpocock-skills:wayfinder`，说明标「可能不存在」。
- 删掉 `glossary.md` 整行。
- `requirements.md`、`nonfunctional-requirements.md` 的模板来源写 `shared-skills:` 全名；非功能不适用时写「按模板的『模板说明：不适用时的写法』」。
- `architecture-design.md`、`high-level-design.md` 的产出者改成「阶段 1 当前会话」「阶段 2 当前会话」；不适用时写「按模板的『不适用模板』」。
- `plan.md` 的说明改成「本技能：阶段计划，按设计依赖排好的阶段」。
- `stages/` 标「开发阶段展开（按需）」；`stage-design-N.md`、`stage-plan-N.md` 的产出者写全名，说明标「开发阶段 N」。

- [ ] **Step 3: 改产物表**

- `map.md`、`issues/` 的说明加「可能不存在」。
- 删掉 `glossary.md` 行。
- `architecture-design.md`、`high-level-design.md` 的产出者改成「阶段 1 当前会话」「阶段 2 当前会话」。
- `plan.md` 行的说明保留原文，不加「阶段计划」字样（票 26）。
- `stage-design-N.md`、`stage-plan-N.md` 的说明标「开发阶段 N」。

- [ ] **Step 4: 改表下说明**

把「不放 `docs/superpowers/`」改成「不放第三方技能的默认目录」；加一句「读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`，按它的约定建地图与决策 ticket」；「目录名与 ticket 文件名」改成「目录名与决策 ticket 文件名」。

- [ ] **Step 5: 验证**

Run:
```bash
grep -n "glossary\|GLOSSARY\|术语表\|domain-modeling" plugin/skills/coding-workflow/SKILL.md
grep -n "可能不存在\|阶段计划\|docs/superpowers\|第三方技能的默认目录" plugin/skills/coding-workflow/SKILL.md
```
Expected: 第一条无命中。第二条命中产物树、产物表与表下说明。

---

### Task 5: 改 references/plan.md 标题

**Files:**
- Modify: `plugin/skills/coding-workflow/references/plan.md`（第 1 行）

**Interfaces:**
- Consumes: Task 4 的「阶段计划」叫法。
- Produces: 骨架标题，后续写 `plan.md` 的模型照它建。

- [ ] **Step 1: 改标题**

把第 1 行改成：

```markdown
# <effort 英文短名> 阶段计划
```

- [ ] **Step 2: 验证**

Run:
```bash
head -n 1 plugin/skills/coding-workflow/references/plan.md
```
Expected: `# <effort 英文短名> 阶段计划`。

---

### Task 6: 两份模板分节，两份设计技能加宿主覆盖句

**Files:**
- Modify: `plugin/skills/architecture-design/references/architecture-design-template.md`
- Modify: `plugin/skills/high-level-design/references/high-level-design-template.md`
- Modify: `plugin/skills/architecture-design/SKILL.md`
- Modify: `plugin/skills/high-level-design/SKILL.md`

**Interfaces:**
- Consumes: Task 3 的「不适用模板」叫法。
- Produces: 两份模板的「适用模板」与「不适用模板」结构；两份设计技能的宿主覆盖句。

- [ ] **Step 1: 改 architecture-design-template.md 的结构**

- 在第一个栏目 `## Status` 前插入 `## 适用模板`。
- 把现有十个栏目（`## Status` 到 `## 架构原则与跨阶段约束`）的 `##` 改成 `###`。
- 把末尾 `## 模板说明：不适用层的结论文档（不写进产出文档）` 改成 `## 不适用模板`，内容保留。
- 顶部说明的「十个栏目标题与顺序不动」后面补一句：「模板文件里它们是「适用模板」的子节，用 `###`；产出文档里用 `##`。」

- [ ] **Step 2: 改 high-level-design-template.md 的结构**

同 Step 1：`## 适用模板`、现有十个栏目改 `###`、末尾改成 `## 不适用模板`、顶部说明补同一句。

- [ ] **Step 3: 两份 SKILL.md 加宿主覆盖句**

在 `architecture-design/SKILL.md` 的「产出」段末尾加一句：

```text
宿主流程另有规定时按宿主流程。
```

在「下一步」段末尾加同一句。`high-level-design/SKILL.md` 同样处理。

- [ ] **Step 4: 验证**

Run:
```bash
grep -n "^## 适用模板\|^## 不适用模板\|^### Status\|产出文档里用" plugin/skills/architecture-design/references/architecture-design-template.md plugin/skills/high-level-design/references/high-level-design-template.md
grep -n "宿主流程另有规定时按宿主流程" plugin/skills/architecture-design/SKILL.md plugin/skills/high-level-design/SKILL.md
```
Expected: 第一组命令两份模板都命中 `## 适用模板`、`## 不适用模板`、`### Status` 与「产出文档里用」；第二组命令两份 `SKILL.md` 各命中两处（产出与下一步）。

---

### Task 7: 改校验脚本

**Files:**
- Modify: `checks/verify.d/95-coding-workflow-skill.sh`（第 36 到 38 行的产物文件名列表）

**Interfaces:**
- Consumes: Task 4 删掉 `glossary.md` 后的产物树。
- Produces: 与正文一致的必检列表。

- [ ] **Step 1: 删掉 glossary.md**

把第 36 到 38 行的列表里 `glossary.md` 一项删掉；其余产物名保留。

- [ ] **Step 2: 跑校验**

Run:
```bash
bash checks/verify.sh --changed
```
Expected: 全部通过。若 95 模块报缺某个产物名，核对 Task 4 的产物树是否漏写，不改脚本迁就旧名字。

- [ ] **Step 3: 确认脚本不再要求 glossary.md**

Run:
```bash
grep -n "glossary" checks/verify.d/95-coding-workflow-skill.sh
```
Expected: 无命中。

---

### Task 8: 抬版本号并做最终核对

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`（`version`）
- Modify: `.claude-plugin/marketplace.json`（`plugins[0].version`）

**Interfaces:**
- Consumes: Task 1 到 7 的全部改动。
- Produces: 两处一致的 `1.45.15`。

- [ ] **Step 1: 改两处版本号**

`plugin/.claude-plugin/plugin.json` 的 `version` 从 `1.45.14` 改成 `1.45.15`；`.claude-plugin/marketplace.json` 的 `plugins[0].version` 同样改。

- [ ] **Step 2: 最终校验**

Run:
```bash
bash checks/verify.sh --changed
grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
```
Expected: 校验全部通过；两处都是 `1.45.15`。

- [ ] **Step 3: 核对工作区**

Run:
```bash
git status --short
```
Expected: 只有本阶段改动的文件与既有 `.scratch/` 票；没有 `.tmp/` 遗留。

---

## Self-Review

- **Spec coverage:** 票 18 到 29 逐项对应任务 1（18、19、22、23、26、28、29）、任务 2（25、28）、任务 3（18、20、24、27）、任务 4（21、22、25、26、29）、任务 5（26）、任务 6（18、20）、任务 7（21）、任务 8（版本号）。设计文档里的两份设计技能 `SKILL.md` 覆盖在任务 6。
- **Step scan:** 每个步骤给出可执行的编辑位置或验证命令；没有「TBD」「处理边界情况」这类空步骤。
- **Type consistency:** 叫法在任务 1 到 8 中统一为「阶段计划」「决策 ticket」「地图」「不适用模板」。
- **Review Focus:** 五条都在任务 1、3、6、7 的验证步骤里有对应检查。
- **Proportion:** 计划引用设计文档的节，没有重抄正文全文。