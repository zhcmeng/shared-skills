# coding-workflow-hld-by-stage 阶段计划

## 目标

把 `coding-workflow` 的高层设计改为按阶段给出：阶段 2 只写总文档 `high-level-design.md`（场景清单、全局共用约定、非功能约束的高层应对），各开发阶段开工前新建 `high-level-design/stage-N.md` 子文档写本阶段改动结果涉及的场景步骤段；高层不写任何字段名；详细设计与后续改动碰到高层不一致时分两档处理（① 停下回对应层改、只退受影响文档；② 详细设计就地定并同步改高层对应位置、随开发阶段批准）；审核只针对本次新建或修改的文档、判据按适用文档分工；同步改 `high-level-design` 的判据与模板、`detailed-design` 判据 1、2、15、`coding-workflow/references/` 与校验脚本；交付前抬插件版本号最后一位。需求见 `requirements.md` 与 `nonfunctional-requirements.md`，已定决策见 `map.md` 与 `issues/01`–`05`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 Status 都是 `ready`；「改动项与改动边界」栏里 `skill-judge` 为「进行」、`测评` 为「不进行」。
- 本次是技能类需求，改动落在 `plugin/skills/coding-workflow/`、`plugin/skills/high-level-design/`、`plugin/skills/detailed-design/` 三个技能包（均为 skill-judge 目标）；`plan.md` 里建一个 `skill-judge` 阶段，排在全部开发阶段之后；`测评` 为「不进行」，不设测评阶段。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.17`，交付前一起抬最后一位（`1.46.18`）。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

判断：不适用。依据：本次只改三个技能包的规则文本、判据与模板（`coding-workflow`、`high-level-design`、`detailed-design`）以及 `coding-workflow/references/` 与校验脚本里的文本断言，不新增或改动软件系统的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

结果：按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/coding-workflow-hld-by-stage/architecture-design.md`，用户确认后 `Status` 为 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-hld-by-stage/architecture-design.md`（新建）。

**关键实现点**

按模板的「不适用模板」写：正文只写「本层不适用」与五项依据表（系统边界、模块划分、依赖方向、变化范围、技术与部署约束），`Status` 照 `draft` → `frozen` 走；用户确认后冻结，不要求技术检查；不调用 `mattpocock-skills:domain-modeling`，不派 `criteria-checker` 或 builder check。

**完成判据**

`architecture-design.md` 存在、五项均标「不适用」并写明依据，`Status` 为 `frozen`（用户确认后）。

### 阶段 2：高层设计（全局）

**类型**：高层设计

**目的**

判断：不适用。依据：本次没有跨组件、跨模块的完整场景数据流、通信协议、持久化或事务边界；改的是技能文档里的规则文本、判据与模板。

结果：按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/coding-workflow-hld-by-stage/high-level-design.md`，用户确认后 `Status` 为 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-hld-by-stage/high-level-design.md`（新建）。

**关键实现点**

按模板的「不适用模板」写：正文只写「本层不适用」与四项依据表（场景数据流、通信协议、持久化、事务边界），不画图；`Status` 照 `draft` → `frozen` 走；用户确认后冻结，不要求技术检查。

**完成判据**

`high-level-design.md` 存在、四项均标「不适用」并写明依据，`Status` 为 `frozen`（用户确认后）。

### 阶段 3：高层设计按阶段给出的规则改动（已完成）

> 2026-12-29 按 `stages/stage-plan-3.md` 执行完 8 个任务，本阶段结束的本地提交。结果：改 `plugin/skills/coding-workflow/SKILL.md`（第 3 节总流程图、第 4 节需求环节第 6 条与写 `plan.md`、第 5 节通用规则第 1–4 条、高层设计段、开发第 1、7、8 条、第 6 节产物树）、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`（高层设计文档的派单）、`plugin/skills/high-level-design/`（`SKILL.md`、`references/criteria.md`、`references/high-level-design-template.md`）、`plugin/skills/detailed-design/`（`SKILL.md`、`references/criteria.md` 判据 1、2、8、15）、`requirements.md` 改动项补记（`detailed-design` 的 `SKILL.md` 与判据 8）、`checks/verify.d/95-coding-workflow-skill.sh`（产物文件名单加 `high-level-design/stage-N.md`）、两处版本号 1.46.17 → 1.46.18；旧表述 grep 0 命中，`bash checks/verify.sh` 全部通过，`check_links.py` 三个技能包均无坏链；设计检查 `criteria-checker` 判据核对通过，builder check 8 问均已处理进 `stages/stage-design-3.md`；最终评审 Critical 0、Important 0、Minor 7 条，均已修正并同步设计文档。

**类型**：开发

**目的**

落地需求「范围内」全部规则：高层设计改为总文档 + 按开发阶段写的场景步骤段子文档 `high-level-design/stage-N.md`；高层不写任何字段名；不一致分两档与只审本次新建或修改的文档；判据按适用文档分工；`plan.md` 写法与拆阶段核对；同步三个技能包、`coding-workflow/references/` 与校验脚本，交付前抬插件版本号最后一位。设计文档：`stages/stage-design-3.md`；实施计划：`stages/stage-plan-3.md`（按 `superpowers:brainstorming` 原文的规模分档决定写不写、做不做技术检查与实施计划）。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`（第 3 节总流程图；第 4 节写 `plan.md` 与需求环节第 6、11 条；第 5 节「各阶段通用规则」第 1–5 条与「高层设计」全段与「开发」第 1、2、7、8 条；第 6 节产物树加 `high-level-design/` 目录与子文档说明）。
- `plugin/skills/high-level-design/SKILL.md`、`plugin/skills/high-level-design/references/criteria.md`、`plugin/skills/high-level-design/references/high-level-design-template.md`。
- `plugin/skills/detailed-design/references/criteria.md`（判据 1、2、15）。
- `plugin/skills/coding-workflow/references/plan.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`。
- `checks/verify.d/95-coding-workflow-skill.sh` 及 `checks/verify.d/` 下 grep 查到的相关脚本。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`（版本号 `1.46.17` → `1.46.18`）。
- `.scratch/coding-workflow-hld-by-stage/stages/stage-design-3.md`、`stages/stage-plan-3.md`（按 `superpowers:brainstorming` 原文分档写或不写）。

**关键实现点**

- 按 `superpowers:brainstorming` 原文的规模分档走开发流程，配 `shared-skills:detailed-design`、按需读 `shared-skills:language-idioms`；写了设计文档的档位走 `mattpocock-skills:domain-modeling`、技术检查（按原文分档）与用户批准后，用 `superpowers:writing-plans` 写实施计划并执行。
- 改 `coding-workflow/SKILL.md`：按 `requirements.md`「范围内」「改动项与改动边界」与 `map.md` 5 张票 Answer 改总流程图；第 4 节写 `plan.md`（拆阶段加核对：一个阶段只装一个改动结果涉及的场景步骤段；开发阶段写法与编号建议补子文档同编号；阶段 1、2 适用性保留现行口径；阶段 2 目的与完成判据改为总文档）；需求环节第 6、11 条；通用规则第 1–5 条（技术检查按总文档与每份子文档各自派 `criteria-checker`、状态两档退回与总文档/子文档各自 `draft`/`frozen`、不适用、domain-modeling 各文档一次、语言判据依据）；高层设计全段；开发第 1、2、7、8 条（`Spec` 引用总文档 + 本阶段子文档 + 架构文档）；第 6 节产物树加 `high-level-design/` 目录与子文档说明。
- 改 `high-level-design`：判据去字段名（判据 3、4、7）、范围外既有场景写法（判据 1、3、10）、判据 12 按两档改、判据按适用文档分工标注（总文档适用与场景子文档适用）；`SKILL.md` 改前置条件、「完整高层设计」定义与整理入口、判据与模板路径、派单依据文档；模板改总文档模板（场景清单加子文档预定路径与步骤起止、共用约定、非功能应对）并新增场景步骤段子文档模板，示例去核心参数，保留「不适用模板」。
- 改 `detailed-design/references/criteria.md` 判据 1、2、15 分两档并写明②的同步义务与不回全篇重冻结；判据 5、11 保留。
- 改 `coding-workflow/references/criteria-checker-dispatch.md` 按场景或按子文档核对口径与依据文档；按需改 `references/plan.md` 骨架；处理时先 grep 整个 `checks/verify.d/` 查全相关脚本并按需改断言。
- 按票 05 Answer 第 7 条写 `plan.md` 写法与子文档模板；`evals/` 不改。
- 完成后按 `coding-workflow` 总则做本地提交（阶段结束一次提交）。

**完成判据**

- `requirements.md`「范围内」与「改动项与改动边界」各项在技能、判据、模板、references、校验脚本里都找到对应条文，三个技能包（`coding-workflow`、`high-level-design`、`detailed-design`）口径一致。
- `bash checks/verify.sh` 通过。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号均为 `1.46.18` 且一致。
- `evals/` 未被改动；其它技能与规则文件未被改动。

### 阶段 4：skill-judge 审查与修复（已完成）

> 2026-12-29 同一个通用子代理按 `shared-skills:skill-judge` 七个组审查三个技能包（`plugin/skills/coding-workflow/`、`plugin/skills/high-level-design/`、`plugin/skills/detailed-design/`），共三轮：第一轮报高 1、中 6、低 2，第二轮报中 3（含新引入 1），第三轮三个技能包均报没发现问题。主代理按清单修复：通用规则第 3 条改为「本阶段不跑」并写明开发阶段照常；两档清单只留在 `detailed-design` 判据 1，`coding-workflow` 引用它；「一次评审」改「一次技术检查与用户批准」；小档位与不建子文档条件集中到「高层设计」第 3、4 条并在他处引用；`high-level-design` 与 `detailed-design` 的 `description` 补反向边界；判据与模板去重（字段名只在高层判据总则写一次、模板各栏引用判据、表头以判据为准、模板用例与段头步骤号对齐）；总则定义「场景子文档」简称；`high-level-design/SKILL.md` 不再直接引用别技能的参考文件路径。`bash checks/verify.sh` 全部通过，`check_links.py` 三个技能包无坏链。

**类型**：skill-judge

**目的**

对本次涉及的三个目标（`plugin/skills/coding-workflow/`、`plugin/skills/high-level-design/`、`plugin/skills/detailed-design/` 三个技能包）按 `shared-skills:skill-judge` 判据审查，修到没有问题。

**改哪些文件**

按子代理问题清单需要修复的目标文件（三个技能包，含各自的 `SKILL.md`、`references/` 下文件）；不新建设计文档、实施计划或报告文件。

**关键实现点**

按第 5 节 skill-judge 段与 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 执行：用 `Agent` 工具派一个 `general-purpose` 子代理负责全部目标，子代理用 Skill 工具加载 `shared-skills:skill-judge` 按七个组全查（技能包）出问题清单，只读不改；主代理按清单修复后用 `SendMessage` 给同一个子代理复审，循环直到该子代理判定没有问题。审出的问题全部修到没有问题（本次新引入与原有旧问题不区分，不交用户挑）。本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段；问题清单在对话里出，不落盘。

**完成判据**

同一个子代理复审后判定三个技能包按 skill-judge 判据没有问题。

## 依赖关系

- 阶段 1 → 阶段 2：高层设计（或它的不适用结论文档）以架构结论为前置；两者均按「不适用」分支由用户确认冻结。
- 阶段 1、2 → 阶段 3：全局结论（不适用结论与需求基线）是开发阶段的输入。
- 阶段 3 → 阶段 4：`skill-judge` 阶段在全部开发阶段完成后执行。
- `测评` 为「不进行」，不设测评阶段。

## 范围外

与 `requirements.md`「范围外」一致：不改与高层设计拆分、内容深度、不一致回退无关的技能、规则与评测重构；不改 `architecture-design`、`language-idioms`、`requirements-doc`、`nonfunctional-requirements`、`skill-judge`、`test-case-design` 等其它技能，不改 `plugin/rules/` 与 `.claude/rules/`；不改 `evals/`；不做测评；不新增阶段类型（仍六个取值）、不新增 `Status` 取值、不加版本标记；不回溯改写已有项目的 `plan.md`、`high-level-design.md` 与历史设计文档。
