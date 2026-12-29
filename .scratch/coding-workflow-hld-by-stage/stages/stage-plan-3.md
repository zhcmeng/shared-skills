# 阶段 3 实施计划：coding-workflow 高层设计按阶段给出的规则改动

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `stages/stage-design-3.md` 改 `high-level-design`（`criteria.md`、模板、`SKILL.md`）、`detailed-design`（`criteria.md` 判据 1、2、8、15 与 `SKILL.md`）、`coding-workflow`（`SKILL.md`、`references/criteria-checker-dispatch.md`）、`requirements.md` 改动项补记、`checks/verify.d/95-coding-workflow-skill.sh` 与两处版本号 1.46.17 → 1.46.18。

**Architecture:** 先改判据与模板（任务 1–3），再改详细设计（任务 4）、派单参考（任务 5）、主技能正文（任务 6），最后补记需求、改校验断言与版本号（任务 7）并做全文核对（任务 8）。所有改后文字以 `stages/stage-design-3.md`「逐处改动」各节为准；行号均指改动前的 1.46.17 文件，只作定位参考，定位一律用原文文本匹配。

**Tech Stack:** Markdown（技能正文、判据、模板、参考文件、需求文档）；Bash（`checks/verify.sh`、`checks/verify.d/95-coding-workflow-skill.sh`）；JSON（`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）。

**Spec:** `.scratch/coding-workflow-hld-by-stage/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `plugin/skills/high-level-design/`（`SKILL.md`、`references/criteria.md`、`references/high-level-design-template.md`）、`plugin/skills/detailed-design/`（`SKILL.md`、`references/criteria.md`）、`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`checks/verify.d/95-coding-workflow-skill.sh`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`、`.scratch/coding-workflow-hld-by-stage/requirements.md`（改动项表补记）；不改 `coding-workflow/references/plan.md`、`evals/`、`docs/`、`tests/`、`plugin/rules/`、`.claude/rules/`、`plugin/agents/`、其它技能与其它 `checks/verify.d/` 脚本。
- 新文本逐字照 `stages/stage-design-3.md`「逐处改动」该节给出的文字写入；旧文本逐字替换；未列出的文字保持原样，标点与缩进照原文件。
- 不新增阶段类型（仍六个取值）、不新增 `Status` 取值、不加版本标记、不新增判据条数（高层判据仍 14 条、详细层仍 15 条）。
- 本次 `skill-judge` 与 `测评` 由 `requirements.md` 记「进行」「不进行」：本阶段不改 `evals/`、不建 skill-judge 阶段。
- 阶段内不 commit；本阶段完成后按 `coding-workflow` 总则做一次本地提交（提交信息不加 AI 署名）。

## Review Focus

- 高层判据 14 条每条都标了「适用文档」（总文档 / 场景子文档 / 两者），且没有残留「核心参数」「至少一个字段名」「表与字段」的字样；`detailed-design` 判据 8 不再有「编码规则已由高层设计作为通信协议或数据库结构的一部分规定时」旧句。
- 模板文件的两份模板与「不适用模板」都在，示例里的字段名（`task_id`、`sku`、`qty` 等）都换成不含字段名的说法；`text` 与 `mermaid` 围栏完整。
- 通用规则第 2 条的 ①档、②档列项与 `detailed-design` 判据 1 的列项逐字一致；通用规则第 2 条里阶段 1 的「退回 `draft` 重走」原句仍在；通用规则第 4 条括号已改为「阶段 1 退回 `draft`…；阶段 2 的高层文档按第 2 条两档处理；…」。
- 流程图、通用规则第 1 条、高层设计第 2、4 条、开发第 1 条都带「高层设计适用时」或「高层设计不适用时不建子文档」的意思；小档位口径在流程图、通用规则第 1 条、高层设计第 3 条三处一致。
- `checks/verify.d/95-coding-workflow-skill.sh` 的产物文件名列表加了 `high-level-design/stage-N.md`，`bash checks/verify.sh` 通过；`coding-workflow/references/plan.md` 未改。

---

### Task 1: 改 `high-level-design/references/criteria.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/high-level-design/references/criteria.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 11a–11o。
- Produces: 14 条判据各标适用文档，去字段名，范围外既有场景允许不展开，判据 12 覆盖共用约定。

- [ ] **Step 1: 改总则（照设计文档 11a）**

照 `stage-design-3.md` 11a 的两段文字：第 3 行「判据不分档。」后加一段；第 7 行整行替换。

- [ ] **Step 2: 改判据 1、2、3、4、5（照设计文档 11b–11f）**

照 11b–11f 逐条改合格条文，每条判据标题下加「- 适用文档：…」一行（取值照设计文档）。

- [ ] **Step 3: 改判据 6–10（照设计文档 11g–11k）**

6 只加「适用文档：场景子文档」；7 换表头与合格句；8 首句改「写本段内每个写操作一行」；9 只加适用文档；10 首句后加既有入口场景与「写本段内可能失败的步骤」。

- [ ] **Step 4: 改判据 11–14（照设计文档 11l–11o）**

11 只加「适用文档：总文档」；12 改要回答与合格最后一句（覆盖共享文件与数据约定、共享入口分工两表）；13 加字段名归详细设计与适用文档「两者」；14 只加适用文档「两者」。

- [ ] **Step 5: 核对**

Run: `grep -n '^- 适用文档' C:/Study/shared-skills/plugin/skills/high-level-design/references/criteria.md`
Expected: 命中 14 行（判据 1–14 各一行）

Run: `grep -n '核心参数\|至少一个字段名\|表与字段' C:/Study/shared-skills/plugin/skills/high-level-design/references/criteria.md`
Expected: 无输出

Run: `grep -n '共享文件与数据约定\|共享入口分工' C:/Study/shared-skills/plugin/skills/high-level-design/references/criteria.md`
Expected: 命中（判据 12）

### Task 2: 替换 `high-level-design/references/high-level-design-template.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/high-level-design/references/high-level-design-template.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 12。
- Produces: 总文档模板、场景步骤段子文档模板、不适用模板。

- [ ] **Step 1: 整份替换为设计文档 12 的代码块内容**

照 `stage-design-3.md` 12 给出的全文替换（含总文档模板、场景步骤段子文档模板、不适用模板；模板内 mermaid 与 text 围栏原样保留）。

- [ ] **Step 2: 核对**

Run: `grep -n '^## ' C:/Study/shared-skills/plugin/skills/high-level-design/references/high-level-design-template.md`
Expected: 依次为 `## 总文档模板`、`## 场景步骤段子文档模板`、`## 不适用模板`

Run: `grep -n '核心参数\|task_id\|sku\|qty\|assignee_id\|push_version' C:/Study/shared-skills/plugin/skills/high-level-design/references/high-level-design-template.md`
Expected: 无输出

### Task 3: 改 `high-level-design/SKILL.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 13a–13h。
- Produces: 前置、定义、产出、下一步、判据数量表述、怎么用、派单依据、分界改齐。

- [ ] **Step 1: 改前置、定义、产出、下一步、判据数量表述（照设计文档 13a–13e）**

- [ ] **Step 2: 改怎么用、派单、分界（照设计文档 13f–13h）**

- [ ] **Step 3: 核对**

Run: `grep -n 'high-level-design/stage-N.md' C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
Expected: 命中（定义、产出、派单等多处）

Run: `grep -n '总文档与每份子文档各自经' C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
Expected: 命中（下一步）

### Task 4: 改 `detailed-design` 的判据与 `SKILL.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`
- Modify: `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 14a–14d、15a–15d。
- Produces: 判据 1、2、8、15 改好；`SKILL.md` 前置、下一步、派单依据、分界改好。

- [ ] **Step 1: 改判据 1、2（照设计文档 14a、14b）**

- [ ] **Step 2: 改判据 8、15（照设计文档 14c、14d）**

- [ ] **Step 3: 改 `detailed-design/SKILL.md` 四处（照设计文档 15a–15d）**

- [ ] **Step 4: 核对**

Run: `grep -n '编码规则已由高层设计' C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`
Expected: 无输出

Run: `grep -n '① 档\|② 档' C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`
Expected: 命中（判据 1、2、15）

Run: `grep -n 'high-level-design/stage-N.md' C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: 命中（前置、派单依据）

### Task 5: 改 `coding-workflow/references/criteria-checker-dispatch.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 16。
- Produces: 新增「## 高层设计文档的派单」一节。

- [ ] **Step 1: 插入新节（照设计文档 16）**

在「## 派单」一节后、「## 不符合项的分拣」前插入设计文档 16 的代码块内容。

- [ ] **Step 2: 核对**

Run: `grep -n '^## ' C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`
Expected: 依次为 `## 派单`、`## 高层设计文档的派单`、`## 不符合项的分拣`、`## 判据导出`

### Task 6: 改 `coding-workflow/SKILL.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 1、2、3a–3e、4、5、6、7、8、9a–9c、10。
- Produces: 第 3 节总流程图、第 4 节需求环节第 6 条与写 `plan.md`、第 5 节通用规则第 1–4 条、高层设计段、开发第 1、7、8 条、第 6 节产物树全部改好。

- [ ] **Step 1: 改第 3 节总流程图（照设计文档 1）**

把阶段 2 分支与各功能切片开发阶段分支照设计文档 1 的两段文字替换。

- [ ] **Step 2: 改第 4 节需求环节第 6 条末句（照设计文档 2）**

- [ ] **Step 3: 改写 `plan.md` 五处（照设计文档 3a–3e）**

130 行加排序句；134 行「三条核对」改「四条核对」并在 137 行后加第 4 条；139 行替换；145 行加编号句；149 行末加阶段 2 与开发阶段写法。

- [ ] **Step 4: 改通用规则第 1–4 条（照设计文档 4、5、6、7）**

第 1 条改首句与第 160 行开头；第 2 条整条替换；第 3 条加高层不适用不建子文档句；第 4 条整条替换（含调用后的括号改成阶段 1／阶段 2 两档）。第 5 条不改。

- [ ] **Step 5: 改高层设计段（照设计文档 8）**

整段替换为 5 条。

- [ ] **Step 6: 改开发第 1、7、8 条（照设计文档 9a–9c）**

- [ ] **Step 7: 改第 6 节产物树（照设计文档 10）**

- [ ] **Step 8: 核对**

Run: `grep -n '三条核对' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出

Run: `grep -n '四条核对' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中 1 行

Run: `grep -n '① 档\|② 档' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中（通用规则第 2 条）

Run: `grep -n 'high-level-design/stage-N.md' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中（流程图、写 plan.md、高层设计段、开发第 7 条、产物树）

Run: `grep -n '^### 高层设计' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中 1 行

### Task 7: `requirements.md` 补记、校验脚本与版本号

**Files:**
- Modify: `C:/Study/shared-skills/.scratch/coding-workflow-hld-by-stage/requirements.md`
- Modify: `C:/Study/shared-skills/checks/verify.d/95-coding-workflow-skill.sh`
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 17、18、19。
- Produces: 需求改动项补记 `detailed-design` 的 `SKILL.md` 与判据 8；校验断言加 `high-level-design/stage-N.md`；两处版本号 1.46.18。

- [ ] **Step 1: 补记 `requirements.md`（照设计文档 17）**

- [ ] **Step 2: 改校验脚本产物文件名列表（照设计文档 18）**

- [ ] **Step 3: 抬两处版本号（照设计文档 19）**

- [ ] **Step 4: 核对**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`
Expected: 两处均为 `"version": "1.46.18"`

### Task 8: 全文核对与仓库校验

**Files:**
- Verify: 任务 1–7 改动的全部文件

**Interfaces:**
- Consumes: Task 1–7 的改动结果。
- Produces: 阶段 3 完成判据所需的核对结果。

- [ ] **Step 1: 旧表述无残留**

Run: `grep -rn '核心参数\|至少一个字段名\|表与字段' C:/Study/shared-skills/plugin/skills/high-level-design C:/Study/shared-skills/plugin/skills/coding-workflow C:/Study/shared-skills/plugin/skills/detailed-design`
Expected: 无输出

Run: `grep -n '编码规则已由高层设计' C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`
Expected: 无输出

- [ ] **Step 2: 新内容在位**

Run: `grep -rn 'high-level-design/stage-N.md' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: 均命中

Run: `grep -n '修订记录' C:/Study/shared-skills/plugin/skills/high-level-design/references/high-level-design-template.md`
Expected: 命中（总文档模板与子文档模板各一处）

Run: `grep -rn '① 档\|② 档' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`
Expected: 均命中

Run: `grep -n '共享文件与数据约定\|共享入口分工' C:/Study/shared-skills/plugin/skills/high-level-design/references/criteria.md`
Expected: 命中

- [ ] **Step 3: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`
Expected: 全部通过，输出里没有 `FAIL`

- [ ] **Step 4: 确认改动范围**

Run: `git -C C:/Study/shared-skills status --short`
Expected: 只列出任务 1–7 的改动文件与 `.scratch/coding-workflow-hld-by-stage/stages/` 下的文件；`plugin/skills/coding-workflow/references/plan.md`、`evals/`、`docs/`、`tests/`、`plugin/rules/`、其它技能与其它 `checks/verify.d/` 脚本不在列表中

- [ ] **Step 5: 报告结果**

在对话里报告 Task 1–8 的核对结果（哪些检查通过、改了哪几处）；阶段 3 完成后再更新 `plan.md` 的阶段 3 完成记录并做阶段结束的本地提交。
