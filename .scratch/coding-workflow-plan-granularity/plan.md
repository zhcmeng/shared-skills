# coding-workflow-plan-granularity 阶段计划

## 目标

把 `plugin/skills/coding-workflow/SKILL.md` 里「写 `plan.md`」的拆分判据改细：保留设计依赖排阶段先后，删去设计上无关的合并，改为每个开发阶段只放一个独立可交付的功能切片，并写进三条拆够细的核对形态与阶段划分调整依据（同一个功能切片只占一个阶段，零散的措辞修改或整理按同一份文档合在一个阶段）；同步第 3 节总流程图 `plan.md` 行的简写。同时修掉 skill-judge 问题清单的 3 条旧问题：功能切片定义提前、消除重复定义、统一阶段称呼都并入阶段 4。本次不做测评。

## 前提

- 两份需求文档已就绪：[requirements.md](requirements.md)、[nonfunctional-requirements.md](nonfunctional-requirements.md)，Status 都是 `ready`。
- wayfinder 地图没有待定决策：[map.md](map.md) 的「Not yet specified」为暂无；两张决策票都已 resolved：[「写 plan.md」拆分判据的最终规则文本](issues/01-granularity-rule-text.md)、[流程图与产物树等处的同步措辞](issues/02-affected-wording.md)。
- 技能类需求：修改已有技能 `plugin/skills/coding-workflow/`；已按 `shared-skills:skill-judge` 判据核对现状出问题清单 3 条（中 1 条、低 2 条），3 条都选入 `requirements.md` 的范围内。
- 只改 `plugin/skills/coding-workflow/SKILL.md` 与版本号文件；`references/plan.md`、`checks/verify.d/95-coding-workflow-skill.sh`、`evals/coding-workflow-rules/` 不改（见 `requirements.md` 的范围外）。
- 插件版本号：当前 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 都是 1.46.2；交付前抬到 1.46.3。
- 验证入口：`bash checks/verify.sh --changed`；`python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow`。

## 阶段

### 阶段 1：架构设计（不适用）（已完成）

> 完成记录：结论文档 [architecture-design.md](architecture-design.md) 正文只写「本层不适用」与依据，`Status: frozen`；用户已确认。

**类型**：架构设计

**目的**

本层不适用。依据：本次只改 `plugin/skills/coding-workflow/SKILL.md` 的规则措辞与结构；不改变系统边界（流程的使用者、调用的技能集合与产物落点不变）、模块划分（不新增、不拆分技能与文件）、依赖方向（不新增技能包之间的依赖）、变化范围（限于 `coding-workflow/SKILL.md` 的规则文本与流程图措辞）、技术与部署约束（不新增技术、不改交付方式）。

**改哪些文件**

- `architecture-design.md`（新建，正文只写「本层不适用」与依据）。
- 本阶段不产出 `stages/stage-design-1.md` 与对应实施计划。

**关键实现点**

按 `shared-skills:architecture-design` 模板的「不适用模板」写，写前读该节；不套适用模板栏目，不派 builder check；`Status` 走 `draft` → 用户确认 → `frozen`。

**完成判据**

用户确认判断与依据，`architecture-design.md` 的 `Status` 为 `frozen`。

**结论来源**

本计划提交时用户对阶段 1、2 是否适用的确认。

---

### 阶段 2：高层设计（不适用）（已完成）

> 完成记录：结论文档 [high-level-design.md](high-level-design.md) 正文只写「本层不适用」与依据，`Status: frozen`；用户已确认。

**类型**：高层设计

**目的**

本层不适用。依据：本次没有跨组件、跨模块的完整场景数据流，没有通信协议，没有持久化与事务边界；改动是一份技能文档里的规则措辞与结构。

**改哪些文件**

- `high-level-design.md`（新建，正文只写「本层不适用」与依据）。
- 本阶段不产出 `stages/stage-design-2.md` 与对应实施计划。

**关键实现点**

同阶段 1（按 `shared-skills:high-level-design` 模板的「不适用模板」写）。

**完成判据**

同阶段 1。

**结论来源**

同阶段 1。

---

### 阶段 3：改拆分判据、流程图措辞与调整依据（已完成）

> 完成记录：`plugin/skills/coding-workflow/SKILL.md` 第 4 节「写 `plan.md`」第一段改为新拆分判据（含调整依据），第 3 节总流程图 `plan.md` 行改为新简写；`check_links.py` 无坏链，`bash checks/verify.sh --changed` 全部通过（版本号提示留待阶段 5）；改动尚未提交（用户未要求提交）。

**类型**：开发

**目的**

按 `requirements.md` 与两张决策票，把新的阶段拆分判据写进 `plugin/skills/coding-workflow/SKILL.md` 第 4 节「写 `plan.md`」第一段，同步第 3 节总流程图 `plan.md` 行的简写；同时把阶段划分调整依据（同一个功能切片只占一个阶段，零散的措辞修改或整理按同一份文档合在一个阶段）写进第 4 节第一段。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `stages/stage-design-3.md`、`stages/stage-plan-3.md`（本阶段的设计文档与实施计划）

**关键实现点**

- 按开发阶段流程走：通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`（按需读 `shared-skills:language-idioms`）；写 `stages/stage-design-3.md` → 通过 Skill 工具发起 `mattpocock-skills:domain-modeling` → builder check → 用户批准 → `superpowers:writing-plans` 写实施计划 → 计划确认 → 执行。
- 第 4 节「写 `plan.md`」第一段按决策票《「写 plan.md」拆分判据的最终规则文本》的 Answer 改为四段加三项列表：保留设计依赖排序；删去设计上无关的合并；每个开发阶段只放一个功能切片（能独立设计、实施、验收的改动单元），一份设计文档、一份实施计划、一次评审；同一功能切片内部必须串行的设计部分留在同一阶段；同一个功能切片只占一个阶段，不拆成多个阶段；零散的措辞修改或整理不单独成阶段，按同一份文档合在一个阶段；阶段是否拆够细看三条；阶段 1、2 是全局设计阶段，不受这条限制；职责边界与适用性判断两句保留原文。
- 第 3 节总流程图 `plan.md` 行按决策票《流程图与产物树等处的同步措辞》的 Answer 改为：`plan.md（阶段计划：按设计依赖排阶段，每个开发阶段一个功能切片；同时判断阶段 1、阶段 2 是否适用）`。
- 其余正文不动；`references/plan.md`、`checks/verify.d/95-coding-workflow-skill.sh` 不改；不写测评阶段、不改 `evals/`。

**完成判据**

- `stages/stage-design-3.md` 经 builder check 与用户批准；`stages/stage-plan-3.md` 经用户确认并执行。
- `SKILL.md` 第 4 节第一段、第 3 节 `plan.md` 行与决策票 01、02 的 Answer 一致；其余正文、`references/plan.md`、`checks/verify.d/95-coding-workflow-skill.sh`、`evals/` 未改。
- `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow` 无坏链；`bash checks/verify.sh --changed` 通过。
- 用户确认表述与需求文档、决策票一致。

**结论来源**

[requirements.md](requirements.md) 的范围内「拆分判据与相关措辞」；[map.md](map.md) 与两张决策票。

---

### 阶段 4：清理三条旧问题（重复定义、阶段称呼、功能切片定义提前）（已完成）

> 完成记录：`plugin/skills/coding-workflow/SKILL.md` 五处改好：第 3 节流程图 `plan.md` 行与「各功能切片的开发阶段」行补「功能切片」定义指针；第 4 节总则改为指向 wayfinder 一节，完整规则合并在 wayfinder 一节；第 5 节高层设计第 2–8 条压成对架构设计第 2–8 条的引用并覆盖第 6 条结论文档名；开发第 6 条「详细设计阶段」改为「开发阶段」。`grep` 核对全部符合预期，`check_links.py` 无坏链，`bash checks/verify.sh --changed` 全部通过（版本号提示留待阶段 5）；改动尚未提交（用户未要求提交）。

**类型**：开发

**目的**

按 `requirements.md` 与 skill-judge 问题 1、2、3：消除架构设计、高层设计两节的重复条目，以及第 4 节总则与「`mattpocock-skills:wayfinder`」一节的重复要求；把第 5 节开发第 6 条里的「详细设计阶段」统一改为「开发阶段」；在第 3 节总流程图「各功能切片的开发阶段」行补上指向第 4 节「写 `plan.md`」一条的定义指针。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `stages/stage-design-4.md`、`stages/stage-plan-4.md`

**关键实现点**

- 按开发阶段流程走：通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`（按需读 `shared-skills:language-idioms`）；写 `stages/stage-design-4.md` → 通过 Skill 工具发起 `mattpocock-skills:domain-modeling` → builder check → 用户批准 → `superpowers:writing-plans` 写实施计划 → 计划确认 → 执行。
- 架构设计、高层设计两节只保留各自差异条目（模板、文档名等），共用条目引用「各阶段通用规则」或其中一节；第 4 节总则与「`mattpocock-skills:wayfinder`」一节只一处写完整 wayfinder 要求，另一处改为指向；具体文本在阶段设计定。
- 第 5 节开发第 6 条「详细设计阶段不涉及测评」改为「开发阶段不涉及测评」；全文不再出现「详细设计阶段」；不改其他措辞。
- 第 3 节总流程图「各功能切片的开发阶段」行的括号改为「（功能切片的定义与编号见第 4 节写 plan.md 一条）」；定义只写在第 4 节第一段，不复制定义。
- 不改变规定的行为与流程顺序；不删除两节的差异条目。

**完成判据**

- `stages/stage-design-4.md` 经 builder check 与用户批准；`stages/stage-plan-4.md` 经用户确认并执行。
- 架构设计、高层设计两节不逐字重复同一套规则，只保留差异；第 4 节总则与 wayfinder 一节只一处写完整要求；全文不再出现「详细设计阶段」；第 3 节「各功能切片的开发阶段」行有指向第 4 节定义的指针；按 skill-judge 判据，问题 1、2、3 不再成立。
- `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow` 无坏链；`bash checks/verify.sh --changed` 通过。
- 用户确认表述与需求文档一致。

**结论来源**

[requirements.md](requirements.md) 范围内「清理三条旧问题」；skill-judge 问题 1、2、3。

---

### 阶段 5：交付前复查与版本号（已完成）

> 完成记录：按 `shared-skills:skill-judge` 复查 `plugin/skills/coding-workflow/` 全文，结论为没发现问题：本次新引入问题 0 条，旧问题 1、2、3 确认不再成立；`check_links.py` 无坏链；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号同为 1.46.3；`bash checks/verify.sh` 与 `--changed` 均通过（70 号检查仅提示提交历史中的版本号提醒）；用户已确认复查报告。本阶段不建测评阶段、不跑测评；改动尚未提交（用户未要求提交）。

**类型**：其它

**目的**

按 `requirements.md` 的「怎么算做完」与技能类需求规则，在阶段 3、4 完成后、交付前按 `shared-skills:skill-judge` 判据复查 `coding-workflow` 技能包，修掉本次新引入的问题，并把插件版本号抬最后一位。

**改哪些文件**

- 复查发现新问题需要修时：`plugin/skills/coding-workflow/SKILL.md`
- 版本号：`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（1.46.2 → 1.46.3）

**关键实现点**

- 按 `shared-skills:skill-judge` 判据对 `plugin/skills/coding-workflow/` 逐面检查；问题清单在对话里出、不落盘。
- 本次改动新引入的问题必须修掉；3 条旧问题确认不再成立，仍有剩余则继续修。
- 修完再复查，直到没有新引入的问题。
- 复查通过后抬版本号：只抬最后一位，两处一致（1.46.3）；本次不建测评阶段、不跑测评。

**完成判据**

- 复查报告中本次新引入的问题为 0；3 条旧问题不再成立。
- `plugin.json` 与 `marketplace.json` 版本号一致，均为 1.46.3。
- 用户确认报告。

**结论来源**

[requirements.md](requirements.md) 的「改动项与改动边界」与「怎么算做完」。

---

## 依赖关系

阶段 1、2 不适用，不产出设计内容（只给结论文档冻结）；阶段 3 依赖阶段 1、2 的结论冻结；阶段 4 依赖阶段 3 完成；阶段 5 依赖阶段 3、4 完成。

本计划没有测评阶段：`requirements.md` 的范围外写明不做测评、不改 `evals/coding-workflow-rules/`。

## 范围外

见 [requirements.md](requirements.md) 的范围外：不改 `plugin/skills/coding-workflow/` 之外的技能、规则文件与 `docs/`（版本号文件除外）；不改 `references/plan.md`、`checks/verify.d/95-coding-workflow-skill.sh`、`evals/coding-workflow-rules/`；不改阶段类型、编号编排、测评独立成阶段、阶段 1、2 的适用性判断规则；不回溯改写已有的 `plan.md`；不做测评。