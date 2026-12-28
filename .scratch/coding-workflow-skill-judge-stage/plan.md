# 阶段计划：coding-workflow 的 skill-judge 后置阶段与每阶段提交版本规则

## 目标

按 `.scratch/coding-workflow-skill-judge-stage/requirements.md` 与五张票的 `## Answer`，把 coding-workflow 的 skill-judge 用法改为改动后的一个后置阶段并落地：目标范围与触发（技能包、规则文件、agent 提示词）、需求环节问一次是否进行 skill-judge；`plan.md` 新增第六类阶段类型 `skill-judge`，只建一个 `skill-judge` 阶段（全部开发阶段之后、测评阶段之前）；阶段内由通用子代理触发 `shared-skills:skill-judge` 审全部目标、主代理修复、同一子代理复审到没有问题；删除需求环节现状核对与旧问题挑选、设计与实施按判据改、新增技能创建用法、交付前复查；新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`；另在第 4 节总则加一条通用规则（每个阶段处理完后本地提交一次版本，模型判断提交哪些文件，本次需求 `.scratch/<effort>/` 的地图、决策票与其它需求产物不得遗漏；不新增阶段类型、不改流程图）；抬两处版本号 1.46.14 → 1.46.15。本次 `skill-judge` 与测评均「不进行」，不设相应阶段。

## 前提

- `.scratch/coding-workflow-skill-judge-stage/map.md` 的五张票全部 `resolved`，`Not yet specified` 清空。
- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 为 `ready`。
- 本次 `skill-judge`「不进行」（用户 2026-12-27 回答）：不建 `skill-judge` 阶段、不读判据、不按判据改。
- 本次测评「不进行」（用户 2026-12-27 回答）：不设测评阶段。
- `architecture-design.md` 与 `high-level-design.md` 的 `Status` 为 `frozen`（阶段 1、2 完成后）。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 2026-12-27 用户确认不适用，`architecture-design.md` 已按不适用模板写好并 `Status: frozen`。

**类型**：架构设计

**目的**

不适用。依据：本需求只改技能文档 `plugin/skills/coding-workflow/SKILL.md`、新增一份派发提示词参考文件并抬两处版本号，不改变本仓库的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

**改哪些文件**

- `.scratch/coding-workflow-skill-judge-stage/architecture-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:architecture-design` 模板的「不适用模板」，当前会话写 `architecture-design.md` 的结论与依据，用户确认后 `Status` 记 `frozen`；不做技术检查，不派 `criteria-checker`，不发起 `domain-modeling`。

**完成判据**

- `.scratch/coding-workflow-skill-judge-stage/architecture-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 2：高层设计（全局）（已完成）

> 2026-12-27 用户确认不适用，`high-level-design.md` 已按不适用模板写好并 `Status: frozen`。

**类型**：高层设计

**目的**

不适用。依据：本需求没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界的设计内容；改的是技能正文文本与一份派发参考文件。

**改哪些文件**

- `.scratch/coding-workflow-skill-judge-stage/high-level-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:high-level-design` 模板的「不适用模板」，当前会话写 `high-level-design.md` 的结论与依据，用户确认后 `Status` 记 `frozen`；不做技术检查，不派 `criteria-checker`，不发起 `domain-modeling`。

**完成判据**

- `.scratch/coding-workflow-skill-judge-stage/high-level-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 3：skill-judge 后置阶段规则与派发提示词（已完成）

> 2026-12-28 按 `stages/stage-plan-3.md` 执行完 8 个任务，改动随阶段 4 的本地提交 `0a4e6e9` 一并提交。结果：`plugin/skills/coding-workflow/SKILL.md` 按设计改好（第 12 行、第 3 节总流程图、需求环节第 9 条与第 10 条、「写 `plan.md`」段三处、删「交付前复查」、第 5 节新增 `### skill-judge` 段、「其它」段、第 6 节产物列表）；`references/plan.md` 第 11 行类型骨架六类；新增 `references/skill-judge-dispatch.md`；两处版本号 1.46.15；旧表述 grep 0 命中，`bash checks/verify.sh` 全部通过、`check_links.py` 无坏链；最终审查 Critical 0、Important 0、Minor 1 条（复审轮数上限缺需求出处）；用户 2026-12-28 定删掉上限、回到「循环直到没有问题」，SKILL.md、派发文件、设计文档与计划已同步改。

**类型**：开发

**目的**

按需求与四张票，把 coding-workflow 的 skill-judge 用法改为改动后的一个后置阶段：目标判断与一次询问、新增 `skill-judge` 阶段类型与阶段位置、第 5 节执行规则、派发提示词文件、删除旧规则并改总流程图。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/skills/coding-workflow/references/plan.md`
- `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`（新增）
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `.scratch/coding-workflow-skill-judge-stage/stages/stage-design-3.md`、`stages/stage-plan-3.md`

**关键实现点**

1. 走 `superpowers:brainstorming` + `shared-skills:detailed-design` 写 `stages/stage-design-3.md`，经 `domain-modeling`、技术检查（照 `superpowers:brainstorming` 原文规模分档；原文要求 builder check 的档位与 `criteria-checker` 同一条消息同时派出）、用户批准后，用 `superpowers:writing-plans` 写 `stages/stage-plan-3.md`，确认后执行。
2. `SKILL.md` 第 1 节适用范围：改动落在技能包内的处理句改为按三类目标（技能包、规则文件、agent 提示词）判断，处理位置改到需求环节与后置 `skill-judge` 阶段。
3. 第 3 节总流程图：需求环节的 skill-judge 分支改为「改动落在三类目标上 → 问一次是否进行 skill-judge（默认进行）→ 进行：建一个 `skill-judge` 阶段」；阶段序列加 `skill-judge` 阶段（全部开发阶段之后、测评阶段之前）；删「交付前复查」段。
4. 第 4 节需求环节第 9 条改写：目标范围与触发判断、一次询问与默认、`requirements.md` 的栏位与值、「进行」建阶段、「不进行」不建并记范围外；不再出现「技能类需求」。第 10 条测评保持。「写 `plan.md`」一条改阶段类型为六个（新增 `skill-judge`）、类型判断补 `skill-judge` 阶段归属、`skill-judge` 阶段位置与依赖；「其它」段仍只用于无法归入其它类别的工作；删「交付前复查」整条；全文旧表述一并处理。
5. 第 5 节新增「skill-judge」段：通用子代理（`general-purpose`）用 Skill 工具触发 `shared-skills:skill-judge` 审全部目标、按目标类型套判据、主代理修复、`SendMessage` 同一子代理复审直到没有问题、新旧问题全修；不写设计文档、不写实施计划、不做技术检查、不设状态字段；不套「其它」段。
6. `plugin/skills/coding-workflow/references/plan.md` 第 11 行：阶段类型骨架加 `skill-judge`，与正文六类一致。
7. 新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`：第一轮派单提示词（目标清单含路径与类型、触发 skill-judge、按报告格式、只读）、`SendMessage` 复审消息、结束条件。
8. 两处版本号 1.46.14 → 1.46.15（抬最后一位）。
9. 其它文件不动。

**完成判据**

- 按 `requirements.md` 范围内各项改好，改动与四张票的 `## Answer` 一致；全文不再出现「技能类需求」「交付前复查」等旧写法。
- `plugin/skills/coding-workflow/references/plan.md` 的类型骨架与正文六类一致。
- `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 写好。
- `bash checks/verify.sh` 通过；两处版本号一致（1.46.15）。
- 范围外文件未改动；不建 `skill-judge` 阶段、不建测评阶段。
- 用户确认。

**设计文档**

`stages/stage-design-3.md`、`stages/stage-plan-3.md`

**结论来源**

`.scratch/coding-workflow-skill-judge-stage/requirements.md`、`map.md` 与四张票的 `## Answer`

### 阶段 4：每阶段提交版本的通用规则（已完成）

> 2026-12-28 按 `stages/stage-plan-4.md` 执行完 2 个任务，本地提交 `0a4e6e9`（随后已按用户要求推送到 GitHub）。结果：`plugin/skills/coding-workflow/SKILL.md` 第 4 节总则第 101 行新增「每个阶段处理完后做一次本地 `git commit`」一段；`bash checks/verify.sh` 全部通过、`check_links.py` 无坏链；最终审查 Critical 0、Important 0、Minor 2 条（`plan.md` 阶段 4 完成记录缺失且阶段 3「未提交」描述过时；`stage-plan-4.md` 两处计划文案不准确），均已订正。

**类型**：开发

**目的**

按决策票 [每个阶段完成后提交版本的新阶段](issues/05-stage-commit.md) 的 `## Answer`，在 `plugin/skills/coding-workflow/SKILL.md` 第 4 节总则加一条通用规则：每个阶段处理完后做一次本地版本提交（`git commit`），模型判断提交哪些文件（不是判断是否需要提交），本次需求 `.scratch/<effort>/` 下的地图、决策票与其它需求产物不得遗漏；提交信息写清做了什么、为什么，不加 AI 署名；不推送、不新增校验步骤。不新增阶段类型、不改流程图与 `plan.md` 阶段结构。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`（第 4 节总则）
- `.scratch/coding-workflow-skill-judge-stage/stages/stage-design-4.md`、`stages/stage-plan-4.md`

**关键实现点**

1. 走 `superpowers:brainstorming` + `shared-skills:detailed-design` 写 `stages/stage-design-4.md`，经 `domain-modeling`、技术检查（照 `superpowers:brainstorming` 原文规模分档；原文要求 builder check 的档位与 `criteria-checker` 同一条消息同时派出）、用户批准后，用 `superpowers:writing-plans` 写 `stages/stage-plan-4.md`，确认后执行。
2. `SKILL.md` 第 4 节总则加一条通用规则，不指定具体阶段；写明必须提交、模型判断提交哪些文件；本次需求 `.scratch/<effort>/` 的地图、决策票与其它需求产物属于需求的一部分、不得遗漏；提交信息写清做了什么、为什么，不加 AI 署名；只本地提交，不推送，不新增校验步骤。
3. 不改第 3 节流程图、阶段类型取值与 `plan.md` 阶段结构。
4. 版本号沿用阶段 3 抬好的 1.46.15（同一批，不重复抬）。

**完成判据**

- `SKILL.md` 第 4 节总则写有该通用规则，与票 05 的 `## Answer` 一致；未新增阶段类型、未改流程图、未改 `plan.md` 阶段结构。
- `bash checks/verify.sh` 通过。
- 范围外文件未改动。
- 用户确认。

**设计文档**

`stages/stage-design-4.md`、`stages/stage-plan-4.md`

**结论来源**

`.scratch/coding-workflow-skill-judge-stage/issues/05-stage-commit.md` 的 `## Answer`、`requirements.md`

## 依赖关系

阶段 2 依赖阶段 1 的不适用确认；阶段 3 依赖阶段 1、2 冻结；阶段 4 依赖阶段 3 完成（同一文件顺序改）。四个阶段依次执行；无 `skill-judge` 阶段（本次不进行）；无测评阶段（本次不进行）。

## 范围外

- 本次 `skill-judge`：不进行（不建 `skill-judge` 阶段、不读判据、不按判据改）。
- 本次测评：不进行；不改 `evals/`。
- 提交版本规则：不新增「提交」阶段类型、不改流程图、不改 `plan.md` 阶段结构、不推送、不新增提交前校验步骤。
- 其它技能与文件：不改 `plugin/skills/skill-judge/SKILL.md`、`plugin/skills/test-case-design/`、`plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、第三方技能、`plugin/hooks/`、普通代码、文档（`docs/` 等）、`evals/`、`checks/`、`tests/`、`plugin/rules/`。
- 按目标拆多个阶段、逐目标确认、跳过某一个：不做。
