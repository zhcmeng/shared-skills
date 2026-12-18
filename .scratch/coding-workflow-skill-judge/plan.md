# coding-workflow-skill-judge 阶段计划

## 目标

把 skill-judge 的判据作为依据嵌入 coding-workflow 主流程：技能类需求在需求环节按判据核对出改前清单供用户挑选，设计实施按判据写，全部阶段完成后、交付前按判据复查；同一需求里的非技能改动照原流程。

## 前提

- 需求两份文档已就绪：[requirements.md](requirements.md)、[nonfunctional-requirements.md](nonfunctional-requirements.md)，Status 都是 `ready`。
- wayfinder 没有待定决策，未建地图；决策票已决：[阶段类型的判断条件](issues/01-stage-type-criteria.md)。
- 只改 `plugin/skills/coding-workflow/SKILL.md`；不动 `plugin/rules/`、不动 skill-judge 技能本身。
- skill-judge 的判据可读（`plugin/skills/skill-judge/SKILL.md` 在当前环境存在）。
- 插件版本号当前为 1.45.17，交付前抬最后一位到 1.45.18。

## 阶段

### 阶段 1：架构设计（不适用）（已完成）

**类型**：架构设计

> 完成记录：结论文档为 `architecture-design.md`，`Status: frozen`，2026-12-18 经用户确认。

**目的**

本层不适用。依据：本次只改一个技能的正文，不改变系统边界（技能集合与使用者的关系不变）、模块划分（不新增、不拆分技能）、依赖方向（coding-workflow 引用 skill-judge 的判据，与现有引用 `requirements-doc`、`nonfunctional-requirements` 等判据的方式相同，不新增调用关系）、变化范围（限于该技能正文）、技术与部署约束（不新增技术、不改交付方式）。

**改哪些文件**

`architecture-design.md`（新建，正文只写「本层不适用」与依据）。

**关键实现点**

不套技能模板栏目；正文一段结论加依据；Status 走 `draft` → 用户确认 → `frozen`；不派 builder check。

**完成判据**

用户确认判断与依据，`architecture-design.md` 的 Status 为 `frozen`。

**结论来源**

本计划提交时用户对阶段 1、2 是否适用的确认。

---

### 阶段 2：高层设计（不适用）（已完成）

**类型**：高层设计

> 完成记录：结论文档为 `high-level-design.md`，`Status: frozen`，2026-12-18 经用户确认。

**目的**

本层不适用。依据：本次没有跨组件、跨模块的完整场景数据流，没有通信协议，没有持久化与事务边界；改动是技能正文的流程规则。

**改哪些文件**

`high-level-design.md`（新建，正文只写「本层不适用」与依据）。

**关键实现点**

同阶段 1。

**完成判据**

同阶段 1。

**结论来源**

同阶段 1。

---

### 阶段 3：技能规则嵌入（已完成）

**类型**：开发

> 完成记录：`SKILL.md` 七处改动按 [stage-design-3.md](stages/stage-design-3.md) 与 [stage-plan-3.md](stages/stage-plan-3.md) 落成；用户 2026-12-18 确认表述与需求逐条一致；阶段 4 复查发现的 5 条新引入问题已修。提交待用户决定。

**目的**

把需求文档中的规则写进 coding-workflow 的 `SKILL.md`，使技能类需求在主流程中有固定的判断、改前清单、按判据创建与交付前复查位置；同时把阶段类型的判断改为通用条件：涉及编码、技能调整的阶段一律算「开发」。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `stages/stage-design-3.md`、`stages/stage-plan-3.md`（开发阶段的设计文档与实施计划）

**关键实现点**

- **判断**：在需求环节写明——核对「改动项与改动边界」时，对全需求的改动文件做一次判断，是否有落在技能包内影响模型使用的文件上（`SKILL.md`、`references/`、`scripts/`、`assets/`）；有即触发，只约束涉及技能包的部分，编码、文档等其它改动照原流程；需求级判断一次，不按阶段重判，中途新增的技能改动按需求变更回退。
- **改前清单**：需求环节内，每个被改技能包按 skill-judge 的判据核对现状，出问题清单（格式与严重等级按 skill-judge 的报告规则），交用户挑选；挑中的进 `requirements.md` 的范围内，未挑中的进范围外。
- **按判据创建**：新增技能时，设计或实施前读判据，按它定 description、流程、边界、完成标准；草稿落盘后按判据自查，归入交付前复查。
- **交付前复查**：全部阶段完成后、交付前，按判据复查改动后的技能包；本次改动新引入的问题与挑中的旧问题必须修掉，未挑中的只记录；修完再复查。
- **阶段类型通用判断**：第 4 节写 `plan.md` 的类型说明与第 5 节「其它」段改为通用条件——产出代码、技能、规则、文档等文件改动的阶段算「开发」，涉及编码、技能调整的一律算「开发」，不能标成「其它」；「其它」只留给无法归入架构设计、高层设计、开发、测评四类的工作。
- **与既有条文衔接**：沿用「判据作额外输入、不新增审查技能」的模式；术语统一用「按判据」「复查」，全文不出现「调用 skill-judge 走评估流程」的写法。
- **产物**：复查报告在对话里出、不落盘；挑中的问题写进 `requirements.md` 的范围内外，不新建产物文件。

**完成判据**

- `SKILL.md` 中能逐条找到需求文档「怎么算做完」的规则已嵌入项：判断、判据依据、改前清单、按判据创建、交付前复查的位置与处理规则齐全；阶段类型按通用条件写；非技能类需求的流程描述与改动前一致；没有改动 `plugin/rules/` 与 skill-judge。
- 用户确认表述与需求文档逐条一致。

**结论来源**

[requirements.md](requirements.md) 的已定条目；[阶段类型的判断条件](issues/01-stage-type-criteria.md)；对话中用户对统一规则、判据作依据、混合需求处理的逐次确认。

---

### 阶段 4：交付前复查与版本号（已完成）

**类型**：其它

> 完成记录：按 skill-judge 判据复查四轮；本次新引入的问题全部修掉，最后一轮无新引入问题；两条旧问题记入 `requirements.md` 范围外；版本号 1.45.18 两处一致；2026-12-18 经用户确认。提交待用户决定。

**目的**

按新写入的规则对改动后的 coding-workflow 做交付前复查（自应用），修掉本次新引入的问题，然后抬插件版本号。本次需求的改前清单不适用：规则在实施后才生效，本次按需求的「自应用」条目只做交付前复查。

**改哪些文件**

- 有问题的：`plugin/skills/coding-workflow/SKILL.md`
- 版本号：`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（两处一致，1.45.17 → 1.45.18）

**关键实现点**

- 读 skill-judge 的判据（六个审查面、组 7 跨面、严重等级），对 coding-workflow 技能包逐面检查；报告在对话里出、不落盘。
- 本次改动新引入的问题必须修掉；其它旧问题只记录，写进需求文档的范围外。
- 修完再复查，直到没有新引入的问题。
- 复查通过后抬版本号：只抬最后一位，两处保持一致。

**完成判据**

- 复查报告中本次新引入的问题为 0；其它旧问题已记入 `requirements.md` 的范围外。
- `plugin.json` 与 `marketplace.json` 的版本号一致，均为 1.45.18。
- 报告经用户确认。

**结论来源**

[requirements.md](requirements.md) 的「自应用」验收条件。

---

### 阶段 5：技能正文修复（已完成）

**类型**：开发

> 完成记录：`SKILL.md` 按 [stage-design-5.md](stages/stage-design-5.md) 与 [stage-plan-5.md](stages/stage-plan-5.md) 落成；builder check 与最终审查无 Critical/Important；2026-12-18 用户批准设计、确认执行。提交待用户决定。

**目的**

按票《builder-check-prompt.md 引用的定位》与《产物与设计说明的重复》的答案修 `SKILL.md`：三处 builder check 引用改为引用 `superpowers:brainstorming` 的 builder check 步骤（第 5 节开头写一次说明，不出现文件路径）；删产物表、保留产物树（产出者并入树行）；技术检查、状态、不适用三段维持逐节写全，只精简措辞、保留本层差异。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `stages/stage-design-5.md`、`stages/stage-plan-5.md`（开发阶段的设计文档与实施计划）

**关键实现点**

- 第 5 节开头加：「技术检查借用 `superpowers:brainstorming` 的 builder check 步骤：派一个子代理，按该技能的说明做检查。」
- 架构设计第 2 条、高层设计第 2 条、开发第 3 条：「（读 `builder-check-prompt.md`）」改为「（用 `superpowers:brainstorming` 的 builder check 步骤，见本节开头）」。
- 删第 6 节产物表；「产出者」并入产物树行描述。
- 三段措辞精简：去掉逐节逐字重复的修饰，保留每节的本层差异（职责清单、时点）。
- 按开发流程：设计文档 → builder check → 用户批准 → `superpowers:writing-plans` → 执行。

**完成判据**

- 三处引用不再出现 `builder-check-prompt.md` 文件名；第 5 节有一处说明。
- 第 6 节只有产物树、无产物表；树行含产出者信息。
- 三段仍逐节可读、无逐字重复的长段；本层差异保留。
- 用户确认表述与票 02、03 一致。

**结论来源**

[票 02](issues/02-builder-check-prompt-reference.md)、[票 03](issues/03-duplicated-content.md)、[requirements.md](requirements.md)。

---

### 阶段 6：交付前复查与版本号（已完成）

**类型**：其它

> 完成记录：按 skill-judge 判据复查，本次新引入的问题为 0；挑中的票 02、03 确认修好；版本号 1.45.19 两处一致；2026-12-18 经用户确认。提交待用户决定。

**目的**

按 skill-judge 的判据对改动后的 coding-workflow 做交付前复查，修掉本次新引入的问题，然后抬插件版本号。

**改哪些文件**

- 有问题的：`plugin/skills/coding-workflow/SKILL.md`
- 版本号：`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（1.45.18 → 1.45.19）

**关键实现点**

- 读 skill-judge 的判据，对 coding-workflow 技能包逐面检查；问题清单在对话里出、不落盘。
- 本次改动新引入的问题必须修掉；其它旧问题只记录，记入 `requirements.md` 的范围外。
- 修完再复查，直到没有新引入的问题。
- 复查通过后抬版本号：只抬最后一位，两处一致。

**完成判据**

- 复查报告中本次新引入的问题为 0；其它旧问题已记入 `requirements.md` 的范围外。
- `plugin.json` 与 `marketplace.json` 的版本号一致，均为 1.45.19。
- 报告经用户确认。

**结论来源**

[requirements.md](requirements.md) 的已定条目与票 02、03。

## 依赖关系

- 阶段 1、2 判为不适用，不执行，只产出结论文档，经用户确认后冻结。
- 阶段 3 必须在阶段 1、2 冻结之后开始；按开发阶段流程：设计文档 → builder check → 用户批准 → `superpowers:writing-plans` → 执行。
- 阶段 4 必须在阶段 3 完成之后：复查对象是改后的技能。
- 阶段 4 内部顺序：按判据复查 → 修新引入的问题 → 再复查 → 抬版本号。
- 版本号不另开阶段，放在阶段 4 的完成判据里。
- 阶段 5 在阶段 4 完成后；按开发流程：设计文档 → builder check → 用户批准 → `superpowers:writing-plans` → 执行。
- 阶段 6 在阶段 5 完成后；按判据复查 → 修新引入的问题 → 再复查 → 抬版本号（1.45.19）。

## 范围外

- `plugin/rules/`：不改；不走 coding-workflow 的改技能工作不受这条规则约束。
- skill-judge 技能本身：不改。
- 只改技能包内 `README.md`、删除技能：不读判据。
- 非技能改动（编码、文档、规则等）：不按判据检查，不产出清单。
- 测评：本需求没有测评阶段，不设计、不跑测。
- 已安装的插件缓存副本：不改，由使用者重装插件取得。
- 版本号：只抬最后一位，不抬中间位，不改其它文件里的版本。