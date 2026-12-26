# coding-workflow-judge-eval-choice 阶段计划

## 目标

`plugin/skills/coding-workflow/SKILL.md` 改为：wayfinder 阶段每次只问一个问题；技能类需求询问是否进行 skill-judge、所有需求询问是否进行测评（默认进行，未明确回答按进行），按选择走分支；版本号抬至 `1.46.7` 并通过仓库校验。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 均为 `ready`（目录 `.scratch/coding-workflow-judge-eval-choice/`）。
- 用户选择：本需求 skill-judge 不进行（不做现状核对、不出清单、交付前不复查）；本需求测评不进行（不设测评阶段、不改 `evals/`、不跑测）。
- 版本号改动前为 `1.46.6`（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致）。

## 阶段

### 阶段 1：架构设计（已完成）

> 不适用结论已写 `architecture-design.md`（五项均不适用），2026-12-26 用户确认，`Status: frozen`。

**类型**：架构设计

**目的**

判断不适用架构设计层。依据：本次只改一份技能 `SKILL.md` 内的流程分支规则文字，不改系统边界、模块划分、依赖方向（skill-judge、test-case-design、skill-upper 等引用都是已有的），也不改技术与部署约束。若用户确认不适用，按「不适用」模板写 `architecture-design.md`，经用户确认后冻结。

**改哪些文件**

`.scratch/coding-workflow-judge-eval-choice/architecture-design.md`（不适用结论文档）。

**关键实现点**

写前读 `shared-skills:architecture-design` 模板的「不适用模板」一节；`Status` 按 `draft` → 用户确认 → `frozen`；不要求技术检查、不调 domain-modeling、不执行。

**完成判据**

`architecture-design.md` 按「不适用模板」写好，依据说明成立，`Status` 经用户确认后为 `frozen`。

### 阶段 2：高层设计（已完成）

> 不适用结论已写 `high-level-design.md`（四项均不适用），2026-12-26 用户确认，`Status: frozen`。

**类型**：高层设计

**目的**

判断不适用高层设计层。依据：本次不新增跨组件、跨模块的数据流，不改通信协议、持久化与事务边界；选择只写进既有 `requirements.md` 的「改动项与改动边界」栏，流程内读取也是既有文件。若用户确认不适用，按「不适用」模板写 `high-level-design.md`，经用户确认后冻结。

**改哪些文件**

`.scratch/coding-workflow-judge-eval-choice/high-level-design.md`（不适用结论文档）。

**关键实现点**

写前读 `shared-skills:high-level-design` 模板的「不适用模板」一节；`Status` 按 `draft` → 用户确认 → `frozen`；不要求技术检查、不调 domain-modeling、不执行。

**完成判据**

`high-level-design.md` 按「不适用模板」写好，依据说明成立，`Status` 经用户确认后为 `frozen`。

### 阶段 3：coding-workflow 规则改写与发版号（已完成）

> 2026-12-26 完成：设计经 builder check 两轮通过后用户批准，实施计划确认后按 RED→GREEN 执行；产品改动提交为 `40691e9`（`SKILL.md` 指定五处与版本号 `1.46.7`），`checks/verify.sh` 相关模块全部通过。本需求按用户选择未做 skill-judge 核对/复查与测评。

**类型**：开发

**目的**

在 `plugin/skills/coding-workflow/SKILL.md` 落进 wayfinder 提问节奏与 skill-judge、测评两处选择分支（同一文件、同一条流程图与相邻条款的改动，合为一个功能切片），并把两处插件版本号抬至 `1.46.7`。判断不改 `architecture-design.md` 与 `high-level-design.md` 的冻结内容；本阶段开头按 `requirements.md` 开头引用全局设计的要求，先确认两份不适用结论存在。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`（仅 `requirements.md` 列的五处）
- `plugin/.claude-plugin/plugin.json`（`version` → `1.46.7`）
- `.claude-plugin/marketplace.json`（`version` → `1.46.7`）
- 阶段产物 `.scratch/coding-workflow-judge-eval-choice/stages/stage-design-3.md`、`stages/stage-plan-3.md`

**关键实现点**

- 用 `superpowers:brainstorming` 配 `shared-skills:detailed-design` 写完整 Written Design，写前读 brainstorming 的 The Written Design 一节；design 按详细设计判据归入对应栏目。
- 写设计后、builder check 前通过 Skill 工具发起 `mattpocock-skills:domain-modeling`。
- builder check 前不做 skill-judge（用户已选不进行）；设计经用户批准后 `superpowers:writing-plans` 写 `stage-plan-3.md`，确认后执行。
- 正文改动要点：第 3 节流程图 wayfinder 行、需求环节片段（技能类一次询问、测评询问）、测评阶段与交付前复查条件行；第 4 节 wayfinder 段末加一次只问一个问题规则；第 9 条改进行/不进行/不触发三分支、插入第 10 条测评、原第 10 条顺延为第 11 条；写 `plan.md` 测评句与交付前复查改按 `requirements.md` 选择分支；总则、第 5 节、第 6 节、`references/plan.md` 不动。

**完成判据**

`requirements.md`「怎么算做完」各条满足：五处文本与流程图一致、编号连续；不改的文件未动；`bash checks/verify.sh` 通过；两处版本号均为 `1.46.7`；本需求按「不进行 skill-judge、不进行测评」执行；用户确认改后 `SKILL.md`。

## 依赖关系

- 阶段 1、2 独立，无相互设计依赖，都在阶段 3 之前完成（冻结）。
- 阶段 3 依赖阶段 1、2 已冻结的结论（开发阶段设计文档开头要引用全局设计文件）。

## 范围外

- 本需求不进行 skill-judge：不做现状核对与问题清单、不修旧问题、交付前不做 skill-judge 复查。
- 本需求不进行测评：不设测评阶段，不做测试设计、落成与跑测，不改 `evals/`。
- 不改 `plugin/rules/`、`checks/`、`docs/`、`plugin/skills/coding-workflow/references/plan.md`、其它技能；不改第三方 `wayfinder`、`grilling` 技能。
- 不提交 git commit、不推送远端，除非用户另行要求。
