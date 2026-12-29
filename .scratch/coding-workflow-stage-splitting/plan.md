# coding-workflow-stage-splitting 阶段计划

## 目标

把 `plugin/skills/coding-workflow/SKILL.md` 中 `plan.md` 的阶段拆分规则改成按「改动结果」拆：一个开发阶段只放一个改动结果，一个阶段里有两个及以上需要分别设计、分别验证的改动结果时拆成多个阶段，只有一个改动结果时不拆；同步改三条核对、编号建议、第 3 节流程图 `plan.md` 行与「各功能切片的开发阶段」行的括号说明。需求见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 Status 都是 `ready`；「改动项与改动边界」栏里 `skill-judge` 为「进行」、`测评` 为「不进行」。
- 本次是技能类需求，改动落在 `plugin/skills/coding-workflow/SKILL.md`（技能包目标）；因此 `plan.md` 里建一个 `skill-judge` 阶段，排在全部开发阶段之后；`测评` 为「不进行」，不设测评阶段。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.15`，交付前一起抬最后一位。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

判断：不适用。依据：本次只改 `plugin/skills/coding-workflow/SKILL.md` 里 `plan.md` 阶段拆分规则的措辞、三条核对、编号建议与流程图两行说明，不新增或改动模块划分、依赖方向、系统边界、变化范围、技术与部署约束，也不改技能调用的其它技能。

结果：按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/coding-workflow-stage-splitting/architecture-design.md`，用户确认后 `Status` 为 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-stage-splitting/architecture-design.md`（新建）。

**关键实现点**

按模板的「不适用模板」写：正文只写「本层不适用」与五项依据表（系统边界、模块划分、依赖方向、变化范围、技术与部署约束），`Status` 照 `draft` → `frozen` 走；用户确认后冻结，不要求技术检查；不调用 `mattpocock-skills:domain-modeling`，不派 `criteria-checker` 或 builder check。

**完成判据**

`architecture-design.md` 存在、五项均标「不适用」并写明依据，`Status` 为 `frozen`（用户确认后）。

### 阶段 2：高层设计（全局）

**类型**：高层设计

**目的**

判断：不适用。依据：本次没有跨组件、跨模块的完整场景数据流、通信协议、持久化或事务边界；改的是一份技能文档里的规则文本与流程图措辞。

结果：按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/coding-workflow-stage-splitting/high-level-design.md`，用户确认后 `Status` 为 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-stage-splitting/high-level-design.md`（新建）。

**关键实现点**

按模板的「不适用模板」写：正文只写「本层不适用」与四项依据表（场景数据流、通信协议、持久化、事务边界），不画图；`Status` 照 `draft` → `frozen` 走；用户确认后冻结，不要求技术检查。

**完成判据**

`high-level-design.md` 存在、四项均标「不适用」并写明依据，`Status` 为 `frozen`（用户确认后）。

### 阶段 3：阶段拆分规则文本修改

**类型**：开发

**目的**

把 `plugin/skills/coding-workflow/SKILL.md` 的阶段拆分规则改为按改动结果拆分，并同步三条核对、编号建议与第 3 节两处流程图说明；交付前抬插件版本号最后一位。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`（第 4 节「写 `plan.md`」第一段与三条核对、第 4 节编号建议、第 3 节总流程图 `plan.md` 行与「各功能切片的开发阶段」行的括号说明）。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`（版本号 `1.46.15` → `1.46.16`）。

**关键实现点**

- 第 4 节「写 `plan.md`」第一段与三条核对按 `requirements.md`「范围内」的定稿文本改：每个开发阶段只放一个改动结果（能单独设计、单独验证的结果）；一个阶段里有两个及以上需要分别设计、分别验证的改动结果时拆成多个阶段，只有一个改动结果时不拆；同一改动结果内部必须串行的设计部分留在同一阶段；功能切片（能独立设计、实施、验收的改动单元）可以由多个开发阶段组成；零散的措辞修改或整理不单独成阶段；阶段 1、2 不受这条限制。删去「同一个功能切片只占一个阶段，不拆成多个阶段」。三条核对改为「阶段划分按三条核对」，第 3 条的「改动面」改「改动结果」。
- 编号建议改为：每个功能切片占一个整数族 N，只有一个开发子阶段时用整数 N，两个及以上时开发子阶段按 N.1、N.2……顺序编号；测评阶段独立成一个阶段，用下一个可用整数编号；`skill-judge` 阶段的半句与其余部分保留原文。
- 第 3 节流程图两行按范围内定稿文本改。
- 其余正文不动；不改 `references/`、`checks/`、`evals/`、`GLOSSARY.md`、`docs/`；不改阶段类型六个取值与判定、skill-judge 阶段规则、测评阶段规则、阶段 1、2 适用性判断规则；不回溯已有的 `plan.md`。
- 按 `superpowers:brainstorming` 原文的规模分档走开发流程：由该技能原文判断本阶段属于哪一档，写不写设计文档、做不做技术检查与实施计划都按原文档位执行，不另起一套。

**完成判据**

- `SKILL.md` 四处按 `requirements.md` 范围内各项改好，不再出现「同一个功能切片只占一个阶段」；流程图两行与定稿一致。
- `plugin/skills/coding-workflow/references/`、`checks/verify.d/95-coding-workflow-skill.sh`、`evals/`、`GLOSSARY.md`、`docs/` 未被本次改动触碰。
- `bash checks/verify.sh` 通过。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号均为 `1.46.16` 且一致。

### 阶段 4：skill-judge 审查与修复

**类型**：skill-judge

**目的**

对本次涉及的目标 `plugin/skills/coding-workflow` 技能包按 `shared-skills:skill-judge` 判据审查，修到没有问题。

**改哪些文件**

按子代理问题清单需要修复的目标文件（本次目标是 `plugin/skills/coding-workflow` 技能包，含 `SKILL.md` 与包内其它影响模型使用的文件）；不新建设计文档、实施计划或报告文件。

**关键实现点**

按第 5 节 skill-judge 段与 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 执行：用 `Agent` 工具派一个 `general-purpose` 子代理负责全部目标，子代理用 Skill 工具加载 `shared-skills:skill-judge` 按七个组全查出问题清单，只读不改；主代理按清单修复后用 `SendMessage` 给同一个子代理复审，循环直到该子代理判定没有问题。审出的问题全部修到没有问题（本次新引入与原有旧问题不区分，不交用户挑）。本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段；问题清单在对话里出，不落盘。

**完成判据**

同一个子代理复审后判定 `coding-workflow` 技能包按 skill-judge 判据没有问题。

## 依赖关系

- 阶段 1 → 阶段 2：高层设计（或它的不适用结论文档）以架构结论为前置；两者均按「不适用」分支由用户确认冻结。
- 阶段 1、2 → 阶段 3：全局结论（不适用结论与需求基线）是开发阶段的输入。
- 阶段 3 → 阶段 4：`skill-judge` 阶段在全部开发阶段完成后执行。
- `测评` 为「不进行」，不设测评阶段。

## 范围外

与 `requirements.md`「范围外」一致：不改 `plugin/skills/coding-workflow/references/`、`checks/verify.d/95-coding-workflow-skill.sh`、`evals/`、`GLOSSARY.md`、`docs/`；不改阶段类型六个取值与判定、skill-judge 阶段规则、测评阶段规则、阶段 1、2 适用性判断规则；不做测评；不回溯改写已有的 `plan.md`。
