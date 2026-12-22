# coding-workflow-term-adr 阶段计划

## 目标

在 `coding-workflow` 流程中增加术语与 ADR 的维护：四处通过 Skill 工具发起 `mattpocock-skills:domain-modeling`，同步第 3 节总流程图与第 6 节说明，修订旧记录两处，删掉 skill-judge 专有的不可用处理，改为第 4 节总则的一条通用不可用规则。

另设阶段 4.1，修掉交付前复查列出的 4 条旧 skill-judge 问题，不抬版本号。

## 前提

- 两份需求文档已就绪：[requirements.md](requirements.md)、[nonfunctional-requirements.md](nonfunctional-requirements.md)，Status 都是 `ready`。
- wayfinder 地图没有待定决策：[map.md](map.md) 的「Not yet specified」为暂无；八张决策票全部 resolved：[四处调用点的写法、位置与顺序](issues/01-call-site-wording-and-order.md)、[第 3 节总流程图怎么标出四处调用点](issues/02-flow-diagram.md)、[第 6 节产物树外的说明与读侧约定怎么写](issues/03-section6-conventions.md)、[旧决定（issue 21 与旧地图）的修订文字](issues/04-old-decision-amendments.md)、[domain-modeling 缺失或不可读时怎么办](issues/05-domain-modeling-unavailable.md)、[去掉 skill-judge 缺失或文件不可读的处理](issues/06-remove-skill-judge-unavailable.md)、[skill 不可用时按统一表述](issues/07-unavailable-skill-generic-rule.md)、[交付前复查 4 条旧问题的修法](issues/08-fix-old-review-issues.md)。
- 技能类需求：修改已有技能 `plugin/skills/coding-workflow/`；已按 `shared-skills:skill-judge` 判据核对现状出问题清单 4 条，阶段 4.1 修这 4 条（见 `requirements.md` 范围内）。
- 只改 `plugin/skills/coding-workflow/SKILL.md` 与旧记录两处；`docs/agents/domain.md`、常驻规则、`evals/coding-workflow-rules/`、`checks/verify.d/95-coding-workflow-skill.sh` 不改（见 `requirements.md` 的范围外）。
- 插件版本号：阶段 4 已抬到 1.46.2（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 一致）；阶段 4.1 不抬版本号。
- 验证入口：`bash checks/verify.sh --changed`；`python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow`。

## 阶段

### 阶段 1：架构设计（不适用）（已完成）

> 完成记录：结论文档 [architecture-design.md](architecture-design.md) 正文只写「本层不适用」与依据，`Status: frozen`；用户已确认。提交 6fd5ae6。

**类型**：架构设计

**目的**

本层不适用。依据：本次只改 `plugin/skills/coding-workflow/SKILL.md` 的流程文本与旧记录两处文字——不改变系统边界（流程的使用者、调用到的技能集合与产物落点不变）、模块划分（不新增、不拆分技能与文件）、依赖方向（不新增技能包之间的依赖，只在现有流程里新增对 `mattpocock-skills:domain-modeling` 的调用）、变化范围（限于 `coding-workflow/SKILL.md` 与两份旧决策记录的修订文字）、技术与部署约束（不新增技术、不改交付方式）。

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

> 完成记录：结论文档 [high-level-design.md](high-level-design.md) 正文只写「本层不适用」与依据，`Status: frozen`；用户已确认。提交 6fd5ae6。

**类型**：高层设计

**目的**

本层不适用。依据：本次没有跨组件、跨模块的完整场景数据流，没有通信协议，没有持久化与事务边界；改动是一份技能文档里的流程文本与旧记录文字。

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

### 阶段 3：改 coding-workflow 技能正文与旧记录（已完成）

> 完成记录：提交 c76abfa、a3a1b45、09dcac9、fad9f8e、17c8f89；`plugin/skills/coding-workflow/SKILL.md` 按七张决策票改四处调用条目、第 3 节图、第 6 节说明、通用不可用规则并删两处 skill-judge 专有处理；旧记录两处已修订；`check_links.py` 无坏链，`bash checks/verify.sh --changed` 通过。

**类型**：开发

**目的**

按 `requirements.md` 与地图的七张决策票，把术语与 ADR 维护的四处调用点、第 3 节图、第 6 节说明、通用不可用规则写进 `plugin/skills/coding-workflow/SKILL.md`，删掉 skill-judge 专有的两处不可用处理，并修订旧记录两处。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `.scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md`（`## Comments` 追加 2026-12-21 修订说明）
- `.scratch/coding-guidance-skills/map.md`（第 42 行行末加括注）
- `stages/stage-design-3.md`、`stages/stage-plan-3.md`（本阶段的设计文档与实施计划）

**关键实现点**

- 按开发阶段走：通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`；设计文档经 builder check 与用户批准后，用 `superpowers:writing-plans` 写实施计划，计划确认后执行。
- 先改第 3 节总流程图（票 23 先改图），再按图改正文：四处调用点分别写在需求环节块末尾、阶段 1 与阶段 2 的「适用」分支写文档与 builder check 之间、开发阶段写设计文档与 builder check 之间；四处写在各自位置，不写共同行（票 02）。
- 第 4 节总则末尾加通用不可用规则：「本流程用到的任一技能不可用（缺失或文件不可读）时，直说哪个技能不可用及原因，停止这一步，不静默跳过。」（票 07）。
- 第 4 节需求环节新增第 10 条（第 9 条之后、「需求环节不派子代理」一句之前）：两份需求文档写完后、判定完成条件前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`，按它的说明使用（票 01）。
- 第 5 节架构设计、高层设计、开发各新增一条编号条目（写设计文档之后、技术检查之前），原有条目编号顺延；统一句式：「术语与 ADR：写设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），按它的说明使用。」只写「通过 Skill 工具发起……」，不写该技能的判据、触发条件、格式或产物路径（票 01、票 25）。
- 第 6 节：产物树不改；在「测评设计文档不在本树内」之后加「术语表与 ADR 不在本树内：由 `mattpocock-skills:domain-modeling` 维护，位置与格式按它的规则。」；读侧一条并成「读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`，按它的约定建地图与决策 ticket；探索代码前读 `docs/agents/domain.md`，按两份文件的约定做。」（票 03）。
- 删除 `SKILL.md:112` 第 4 节第 9 条末尾整段与 `SKILL.md:130` 句尾「判据读不到时按第 9 条末尾处理。」（票 06）。
- 旧记录两处按票 04 Answer 的文字写入；旧 effort 的 `requirements.md`、`plan.md`、`stages/stage-design-16.md` 不改。
- `references/` 不改；不新增阶段类型，不改 `plan.md` 的阶段结构。

**完成判据**

- `stages/stage-design-3.md` 经 builder check 与用户批准；`stages/stage-plan-3.md` 经用户确认并执行。
- `SKILL.md` 的四处调用点、流程图、第 6 节说明、总则通用规则、两处删除与 `requirements.md` 和对应决策票的 Answer 逐条一致；不写 `domain-modeling` 的判据、触发条件、格式或产物路径；`references/` 未改。
- 旧记录两处修订写入且与票 04 Answer 一致；旧 effort 的 5 处历史字句未动。
- `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow` 无坏链；`bash checks/verify.sh --changed` 通过。
- 用户确认表述与需求文档逐条一致。

**结论来源**

[requirements.md](requirements.md) 的范围内各条；[map.md](map.md) 与七张决策票。

---

### 阶段 4：交付前复查与版本号（已完成）

> 完成记录：提交 f483acf；按 skill-judge 判据复查 `plugin/skills/coding-workflow/`，本次新引入的问题为 0，4 条未挑中的旧问题仍在 `requirements.md` 范围外；`plugin.json` 与 `marketplace.json` 版本号均为 1.46.2；复查报告经用户确认。

**类型**：其它

**目的**

按 `shared-skills:skill-judge` 的判据复查改动后的 `coding-workflow` 技能包，修掉本次新引入的问题，然后抬插件版本号。

**改哪些文件**

- 有问题的：`plugin/skills/coding-workflow/SKILL.md`
- 版本号：`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（1.46.1 → 1.46.2）

**关键实现点**

- 按 `shared-skills:skill-judge` 判据对 `plugin/skills/coding-workflow/` 逐面检查；问题清单在对话里出、不落盘。
- 本次改动新引入的问题必须修掉；未挑中的旧问题只记录、不修，仍记在 `requirements.md` 的范围外。
- 修完再复查，直到没有新引入的问题。
- 复查通过后抬版本号：只抬最后一位，两处一致。

**完成判据**

- 复查报告中本次新引入的问题为 0；旧问题仍在 `requirements.md` 的范围外。
- `plugin.json` 与 `marketplace.json` 版本号一致，均为 1.46.2。
- 报告经用户确认。

**结论来源**

[requirements.md](requirements.md) 的「改动项与改动边界」与「怎么算做完」。

---

### 阶段 4.1：修复 4 条旧 skill-judge 问题（已完成）

> 完成记录：提交 d64aac6、01913ba、7240d75；`plugin/skills/coding-workflow/SKILL.md` 按决策票《交付前复查 4 条旧问题的修法》改 description（只写什么时候用与边界）、第 4 节职责边界、第 5 节 `### 各阶段通用规则` 与三节条目；按 skill-judge 复查 4 条旧问题不再成立、新引入问题为 0；`check_links.py` 无坏链，`bash checks/verify.sh 95-coding-workflow-skill` 全部通过；版本号保持 1.46.2。

**类型**：开发

**目的**

修掉交付前复查列出的 4 条旧 skill-judge 问题（此前记在需求范围外）：description 只写「什么时候用」与边界；删掉两条遗留描述与「不新增停止条件，」并给三处技术检查补原因；第 5 节公共规则抽到节首、各节引用并保留差异；职责清单提前到第 4 节「写 `plan.md`」一条。不抬版本号。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `stages/stage-design-4.1.md`、`stages/stage-plan-4.1.md`（本阶段的设计文档与实施计划）

**关键实现点**

- 按开发阶段走：通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`；设计文档经 builder check 与用户批准后，用 `superpowers:writing-plans` 写实施计划，计划确认后执行。
- 按决策票《交付前复查 4 条旧问题的修法》（`issues/08-fix-old-review-issues.md`）改：description 只写「什么时候用」与边界；删 `SKILL.md:145`、`157` 末尾的两句遗留描述与 `SKILL.md:176` 的「不新增停止条件，」；三处技术检查补原因；技术检查、状态、不适用的公共规则放到第 5 节开头，三个阶段小节改为一句话指向公共段并保留差异；职责清单写到第 4 节「写 `plan.md`」一条，删掉第 5 节两条「职责清单」条目。
- 改完按 `shared-skills:skill-judge` 判据复查：4 条旧问题不再成立，且没有新引入的问题。
- 不抬版本号。

**完成判据**

- `stages/stage-design-4.1.md` 经 builder check 与用户批准；`stages/stage-plan-4.1.md` 经用户确认并执行。
- 4 条旧问题按决策票 08 的 Answer 修掉；按 skill-judge 复查这 4 条不再成立，且新引入的问题为零。
- `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow` 无坏链；`bash checks/verify.sh --changed` 通过。
- 版本号保持 1.46.2 不变。
- 用户确认表述与需求文档、决策票一致。

**结论来源**

[map.md](map.md) 与决策票 [交付前复查 4 条旧问题的修法](issues/08-fix-old-review-issues.md)；[requirements.md](requirements.md) 新增的范围。

---

## 依赖关系

阶段 1、2 不适用，不产出设计内容（只给结论文档冻结）；阶段 3 依赖阶段 1、2 的结论冻结；阶段 4 依赖阶段 3 完成；阶段 4.1 依赖阶段 4 完成。

本计划没有测评阶段：`requirements.md` 的范围外写明不改 `evals/coding-workflow-rules/` 与 `checks/verify.d/95-coding-workflow-skill.sh`；如要加测评阶段，需要先把那一条从范围外移进来。

## 范围外

见 [requirements.md](requirements.md) 的范围外：`docs/agents/domain.md` 与常驻规则、`evals/coding-workflow-rules/`、`checks/verify.d/95-coding-workflow-skill.sh`、旧 effort 的其它历史字句、其它技能里的 `domain-modeling` 调用流程。
