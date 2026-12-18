# 阶段 3 coding-workflow 嵌入 skill-judge 判据与阶段类型通用判断 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 skill-judge 判据依据规则与阶段类型通用判断写进 `plugin/skills/coding-workflow/SKILL.md`，交付前把插件版本号从 1.45.17 抬到 1.45.18。

**Architecture:** 按 `SKILL.md` 原有章节就近落：适用范围与产物各一句；总流程图插两处；需求环节加第 9 条；「写 plan.md」加类型段并在其后加「交付前复查」段；第 5 节「其它」收紧。改动全是 Markdown 文字，不改代码、测试与评测配置。

**Tech Stack:** Markdown、Bash、Claude Code 插件。

**Spec:** `.scratch/coding-workflow-skill-judge/stages/stage-design-3.md`

## Global Constraints

- 版本号当前 1.45.17，交付前抬最后一位到 1.45.18；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处必须一致。
- 本批不自动提交；提交与否由用户决定。
- 正文中文、平白；术语照需求文档与 skill-judge 既有叫法：技能包（`SKILL.md` 与其所在目录）、判据、改前问题清单、复查、范围内外。
- 不改 skill-judge 技能本身；不改 `plugin/rules/`。
- 不改 frontmatter 的 `name`、`description`、`argument-hint`；不改第 2 节目的；不改第 4 节 wayfinder 段与需求环节第 1–8 条；不改第 5 节架构设计、高层设计、开发、测评四段及节首导语。
- 流程图内容以 `requirements.md`「附：改后主流程图」为准，本计划定落点与插入位置。
- 阶段 4 的交付前复查（自应用）不在本计划内。

## Review Focus

- 判断条件写漏或多写：技能类判断只约束涉及技能包的部分，同一需求里编码、文档等其它改动照原流程；判断结果写进 `requirements.md` 的「触发条件」栏，交付前复查不重判。
- 类型条文过宽或过窄：按阶段的主要动作判——写或改交付文件的算开发；检查、复查、准备、记录用其它。设计文档不是「要交付的文件」的例子要能区分开。
- 第 9 条与交付前复查两处对同一件事的说法不一致（清单格式、判据读不到、未挑中问题去向）。
- 流程图与第 9 条正文不一致：分支文字、指向的位置要能对上。
- 第 5 节「其它」收紧后与第 4 节类型段重复或互相矛盾。

---

### Task 1: 适用范围一句与产物一条

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: 无。
- Produces: 适用范围里的指向语与产物列表的新条目；Task 2–6 不依赖。

- [ ] **Step 1: 定位两处锚点**

Run:
```bash
grep -n "要改的是自有技能、第三方技能" plugin/skills/coding-workflow/SKILL.md
grep -n "本流程的设计文档与实施计划放上表位置" plugin/skills/coding-workflow/SKILL.md
```
Expected: 各命中一行。

- [ ] **Step 2: 加适用范围一句与产物一条**

在「……要改的是自有技能、第三方技能、项目规则、语言条目、代码还是文档，都算。」之后加一句：

```markdown
其中，改动落在技能包内影响模型使用的文件上的需求，按第 4 节需求环节第 9 条与交付前复查一条处理。
```

在产物列表「本流程的设计文档与实施计划放上表位置，不放第三方技能的默认目录。」之后加一条：

```markdown
- 技能类需求的复查报告在对话里出，不落盘；挑中的问题写进 `requirements.md` 的范围内外，不新建产物文件。
```

- [ ] **Step 3: 改后验证**

Run:
```bash
grep -n "技能包内影响模型使用的文件" plugin/skills/coding-workflow/SKILL.md
grep -n "不新建产物文件" plugin/skills/coding-workflow/SKILL.md
```
Expected: 各命中一行。

- [ ] **Step 4: 不提交**

本批不自动提交。

---

### Task 2: 总流程图插两处

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: 需求环节第 9 条的位置（Task 3 写入）。
- Produces: 图里的技能类判断分支与交付前复查节点；文字与需求文档附图一致。

- [ ] **Step 1: 定位两处锚点**

Run:
```bash
grep -n "需求环节（当前会话的模型主持）" plugin/skills/coding-workflow/SKILL.md
grep -n "其余回退与改判" plugin/skills/coding-workflow/SKILL.md
```
Expected: 各命中一行。

- [ ] **Step 2: 需求环节节点加三条分支**

在需求环节节点「按 shared-skills:nonfunctional-requirements 的模板整理 nonfunctional-requirements.md」一行之后、`▼` 之前插入（文字取 `requirements.md` 附图的完整写法）：

```text
   │  核对「改动项与改动边界」时判断是否技能类需求（见第 4 节需求环节第 9 条）：
   │    否           → 不读判据，照原流程
   │    修改已有技能 → 按 shared-skills:skill-judge 的判据核对现状，出改前问题清单，
   │                   交用户挑选；挑中的写入范围内，未挑中的写入范围外
   │    新增技能     → 设计或实施前读 shared-skills:skill-judge 的判据，按它定
   │                   description、流程、边界、完成标准
```

- [ ] **Step 3: 阶段分支之后加交付前复查与交付**

在 `└── 其它阶段（有其它类型时）：直接执行` 的下一行 `→ 按 plan.md 的目的、改哪些文件、关键实现点、完成判据做` 之后插入：

```text
   │
   ▼
交付前复查（仅技能类需求，见第 4 节交付前复查一条）
   │  按 shared-skills:skill-judge 的判据复查改动后的技能包：
   │    本次新引入的问题与挑中的旧问题必须修掉，未挑中的只记录；修完再复查
   ▼
交付
```

- [ ] **Step 4: 改后验证**

Run:
```bash
grep -n "判断是否技能类需求\|交付前复查（仅技能类需求" plugin/skills/coding-workflow/SKILL.md
```
Expected: 两条各命中一行；随后 Read 第 3 节，确认分支缩进与现有图一致、`▼` 与「任意节点发现需要用户定夺的缺口」注释仍在。

- [ ] **Step 5: 不提交**

本批不自动提交。

---

### Task 3: 需求环节第 9 条

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: 无。
- Produces: 第 9 条全文；Task 2 的图、Task 1 的指向语、交付前复查段都引用它。

- [ ] **Step 1: 定位插入点**

Run:
```bash
grep -n "^8. \*\*文档状态\*\*" plugin/skills/coding-workflow/SKILL.md
grep -n "需求环节不派子代理" plugin/skills/coding-workflow/SKILL.md
```
Expected: 第一条命中第 8 条；第二条在它之后，中间没有第 9 条。

- [ ] **Step 2: 在第 8 条之后加第 9 条**

在第 8 条段落之后、空行之后插入：

```markdown
9. **技能类需求**：核对「改动项与改动边界」时，对全需求的改动文件做一次判断：是否有落在某个技能包（`SKILL.md` 与其所在目录）内影响模型使用的文件上——`SKILL.md`、`references/`、`scripts/`、`assets/`。有即触发以下规则，只约束涉及技能包的部分；同一需求里的编码、文档、规则等其它改动照原流程。判断在需求级做一次，不按阶段重判；判断结果写进 `requirements.md` 的「触发条件」栏；执行中途新增技能改动，按第 6 条缺口回退处理，回需求环节更新文档后重新判断。
   - 修改已有技能：对每个被改技能包按 `shared-skills:skill-judge` 的判据（六个审查面、组 7 跨面、严重等级）核对一次现状，出问题清单（格式与严重等级按 skill-judge 的报告规则），交用户挑选本次要修的问题；挑中的写进 `requirements.md` 的范围内，未挑中的写进范围外。设计或实施时按判据改。修改与新增同时存在时，两条路分别走。
   - 新增技能：设计或实施前读判据，按它定 description、流程、边界、完成标准；草稿落盘后按判据自查，归入交付前复查。
   - 不触发：只改技能包内 `README.md`、删除技能、非技能改动，都不读判据。判据读不到（skill-judge 技能缺失或文件不可读）时，直说原因并停止该步骤，不静默跳过。
```

- [ ] **Step 3: 改后验证**

Run:
```bash
grep -n "^9. \*\*技能类需求\*\*" plugin/skills/coding-workflow/SKILL.md
```
Expected: 命中一行；随后 Read 第 4 节需求环节，确认第 1–8 条未动、第 9 条排在最后。

- [ ] **Step 4: 不提交**

本批不自动提交。

---

### Task 4: 类型段与交付前复查段

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: 第 9 条（Task 3）与「触发条件」栏的记录约定。
- Produces: 类型通用判断的条文；交付前复查一段，供 Task 2 的图与第 6 节产物引用。

- [ ] **Step 1: 定位两处锚点**

Run:
```bash
grep -n "类型只看类型字段" plugin/skills/coding-workflow/SKILL.md
grep -n "^## 5. 各个阶段如何进行" plugin/skills/coding-workflow/SKILL.md
```
Expected: 各命中一行。

- [ ] **Step 2: 「写 plan.md」类型段后补通用判断**

在「`plan.md` 每个阶段小节标出类型，取值五个……位次是建议，不是类型的判据：后续在中间插入新阶段时编号顺延，类型只看类型字段。」这段之后另起一段插入：

```markdown
类型按阶段的主要动作判，不按工作对象列举：动手写或改要交付的文件（代码、技能、规则、文档等）的阶段算「开发」，涉及编码、技能调整的一律算「开发」，不能标成「其它」；只有检查、复查、准备、记录这类不动交付文件的动作，才用「其它」。
```

- [ ] **Step 3: 在「## 5. 各个阶段如何进行」之前加交付前复查段**

插入：

```markdown
**交付前复查**

技能类需求按 `requirements.md` 的「触发条件」栏确认后，在全部阶段执行完、交付前，对改动后的每个技能包按 `shared-skills:skill-judge` 的判据复查。本次改动新引入的问题与需求环节挑中的旧问题必须修掉，未挑中的旧问题只记录、不修，记入 `requirements.md` 的范围外；修完再复查。复查报告在对话里出，不落盘；判据读不到时直说原因并停止该步骤。
```

- [ ] **Step 4: 改后验证**

Run:
```bash
grep -n "类型按阶段的主要动作判" plugin/skills/coding-workflow/SKILL.md
grep -n "^\*\*交付前复查\*\*" plugin/skills/coding-workflow/SKILL.md
```
Expected: 各命中一行；交付前复查段位于第 4 节末尾、第 5 节标题之前。

- [ ] **Step 5: 不提交**

本批不自动提交。

---

### Task 5: 第 5 节「其它」收紧

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: Task 4 的类型段（两者共同定义五个类型的用法）。
- Produces: 「其它」的适用条件；与类型段不矛盾。

- [ ] **Step 1: 定位锚点**

Run:
```bash
grep -n "^### 其它" plugin/skills/coding-workflow/SKILL.md
grep -n "1. 直接执行。按" plugin/skills/coding-workflow/SKILL.md
```
Expected: 各命中一行。

- [ ] **Step 2: 改第 1 条**

把「1. 直接执行。按 `plan.md` 里的目的、改哪些文件、关键实现点、完成判据做。」改为：

```markdown
1. 只用于无法归入架构设计、高层设计、开发、测评四类的工作。直接执行。按 `plan.md` 里的目的、改哪些文件、关键实现点、完成判据做。
```

- [ ] **Step 3: 改后验证**

Run:
```bash
grep -n "只用于无法归入架构设计、高层设计、开发、测评四类的工作" plugin/skills/coding-workflow/SKILL.md
```
Expected: 命中一行；第 2、3 条未动。

- [ ] **Step 4: 不提交**

本批不自动提交。

---

### Task 6: 版本号与最终核对

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 1–5 的 SKILL.md 改动。
- Produces: 版本号 1.45.18；需求验收项的核对结果。

- [ ] **Step 1: 定位版本号**

Run:
```bash
grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
```
Expected: 两处都是 `1.45.17`。

- [ ] **Step 2: 两处改为 1.45.18**

`plugin.json` 的 `version` 与 `marketplace.json` 里该插件的 `version` 都改为 `1.45.18`。

- [ ] **Step 3: 对照需求核对**

Run:
```bash
grep -n "第 9 条\|交付前复查\|类型按阶段的主要动作判\|只用于无法归入" plugin/skills/coding-workflow/SKILL.md
grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
grep -n "调用 skill-judge" plugin/skills/coding-workflow/SKILL.md || echo "no call-style wording"
```
Expected: 第一条每条验收项都能指到行；第二条两处都是 `1.45.18`；第三条输出 `no call-style wording`（`SKILL.md` 不出现「调用 skill-judge」的写法）。随后 Read 需求文档「怎么算做完」，逐项勾对；「自应用」一项留给阶段 4。

- [ ] **Step 4: 不提交**

本批不自动提交；提交与版本号入库由用户决定。