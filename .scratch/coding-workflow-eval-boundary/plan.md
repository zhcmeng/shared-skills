# 阶段计划：coding-workflow 开发阶段与测评阶段的边界

## 目标

按 `.scratch/coding-workflow-eval-boundary/requirements.md` 与 wayfinder 问答的六个决策（Q1–Q6），把 `plugin/skills/coding-workflow/SKILL.md` 里「开发阶段不涉及测评」的边界写清：第 5 节开发第 6 条改写为——测评方案（`test-case-design` 的六份，新建与随实现更新既有六份都算）、落成与跑测、覆盖项覆盖率统计归独立的测评阶段；按既有测评方案编排的测试运行器归测评阶段，开发阶段不改、完成判据不要求它通过；开发自带验证（按实施计划做 TDD、写或改单元测试代码、跑这些测试确认本次代码改动）开发阶段照做。第 4 节写 `plan.md` 一条与阶段类型判断一条写明既有六份测评方案与测试运行器归测评阶段，开发阶段的「改哪些文件」、完成判据与实施计划都不含它们；全文相关处按根 `GLOSSARY.md` 统一用词；第 5 节测评段不新增动作；「测评：不进行」时不另写分流。抬两处版本号 1.46.13 → 1.46.14（1.46.13 由工作区并行的 README 改动所抬）。本次 `skill-judge` 进行（跳过改动前的现状问题清单与旧问题挑选，交付前按判据复查改动后的技能包）；测评「不进行」，不设测评阶段。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 为 `ready`（2026-12-28 用户核对通过）。
- 用户回答 `skill-judge`：进行；同日决定跳过改动前的现状问题清单与旧问题挑选，旧问题不修；交付前按 `shared-skills:skill-judge` 的判据复查改动后的技能包。
- 用户回答测评：不进行——不设测评阶段，不做测试设计、落成与跑测，不改 `evals/`。
- 本需求先做；另一会话（`.scratch/coding-workflow-skill-judge-stage/`）之后在本需求结果上改。
- `architecture-design.md` 与 `high-level-design.md` 的 `Status` 为 `frozen`（阶段 1、2 完成后）。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

不适用。依据：本需求只改技能文档 `plugin/skills/coding-workflow/SKILL.md` 的规则文字并抬两处版本号，不改变本仓库的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

**改哪些文件**

- `.scratch/coding-workflow-eval-boundary/architecture-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:architecture-design` 模板的「不适用模板」，当前会话写 `architecture-design.md` 的结论与依据，用户确认后 `Status` 记 `frozen`；不做技术检查，不派 `criteria-checker`，不发起 `domain-modeling`。

**完成判据**

- `.scratch/coding-workflow-eval-boundary/architecture-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 2：高层设计（全局）

**类型**：高层设计

**目的**

不适用。依据：本需求没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界的设计内容；改的是技能正文的规则文字。

**改哪些文件**

- `.scratch/coding-workflow-eval-boundary/high-level-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:high-level-design` 模板的「不适用模板」，当前会话写 `high-level-design.md` 的结论与依据，用户确认后 `Status` 记 `frozen`；不做技术检查，不派 `criteria-checker`，不发起 `domain-modeling`。

**完成判据**

- `.scratch/coding-workflow-eval-boundary/high-level-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 3：开发阶段与测评阶段的边界规则改写（已完成）

> 2026-12-28 完成：改 `plugin/skills/coding-workflow/SKILL.md` 6 处（第 144、148、196、205、206、238 行），两处版本号改 1.46.14；`bash checks/verify.sh` 全部通过，`check_links.py` 无坏链；交付前按 `shared-skills:skill-judge` 判据复查改动后的技能包，未发现本次改动新引入的问题；用户确认改后的文件符合本需求。

**类型**：开发

**目的**

按 `requirements.md` 改写 `plugin/skills/coding-workflow/SKILL.md` 的「开发阶段不涉及测评」条款与排阶段规则：既有六份测评方案随实现更新、按既有测评方案编排的测试运行器归测评阶段；开发自带验证归开发阶段；全文相关处用词一致。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `.scratch/coding-workflow-eval-boundary/stages/stage-design-3.md`、`stages/stage-plan-3.md`

**关键实现点**

1. 走 `superpowers:brainstorming` + `shared-skills:detailed-design` 写 `stages/stage-design-3.md`，经 `domain-modeling`、技术检查（照 `superpowers:brainstorming` 原文规模分档：原文要求 builder check 的档位，builder check 与 `criteria-checker` 同一条消息同时派出；其余写了设计文档的档位只派 `criteria-checker`）、用户批准后，用 `superpowers:writing-plans` 写 `stages/stage-plan-3.md`，确认后执行。
2. 改写第 5 节开发第 6 条（按 requirements.md 的 Q2、Q3 内容）；第 4 节写 `plan.md` 一条与阶段类型判断一条补归属；一致性核对第 3 节流程图、第 4 节第 10 条、第 6 节产物树与 `references/`；第 5 节测评段不新增动作。
3. 两处版本号一致抬到 1.46.14。
4. 交付前按 `shared-skills:skill-judge` 的判据复查改动后的 `plugin/skills/coding-workflow/` 技能包：本次新引入的问题必须修掉，修完再复查。

**完成判据**

- `SKILL.md` 第 5 节开发第 6 条、第 4 节写 `plan.md` 一条与阶段类型判断一条按 `requirements.md` 改写完成；全文用词一致、无与改写条款矛盾的旧表述；第 5 节测评段未新增动作。
- 两处版本号一致为 1.46.14；`bash checks/verify.sh` 通过。
- 交付前复查：改动后的技能包按 `shared-skills:skill-judge` 判据复查通过（本次新引入的问题修掉）。
- 用户确认改后的文件符合本需求。

**设计文档**：`stages/stage-design-3.md`

**结论来源**：`.scratch/coding-workflow-eval-boundary/requirements.md` 与 wayfinder 问答 Q1–Q6

## 依赖关系

- 阶段 1 → 阶段 2 → 阶段 3：阶段 1、2 各自是不适用结论文档，经用户确认冻结后进入下一阶段。
- 阶段 3 在阶段 2 完成后进行；交付前复查在阶段 3 完成后进行。

## 范围外

- 不改 `C:\Study\work\` 下任何文件；`tools/xlsx-merge/README.md` 的误导表述由用户自行删除。
- 不回改 xlsx-merge-compare 已有的需求、计划与设计文档。
- 不改 `plugin/skills/test-case-design/`、其它技能、`plugin/agents/`、`plugin/hooks/`、`plugin/rules/`、`docs/`、`checks/`、`tests/`、`evals/`。
- 不新增阶段类型，不改 `plugin/skills/coding-workflow/references/plan.md` 与阶段类型集合。
- 不设测评阶段（用户回答「不进行」）。
- 另一会话 `coding-workflow-skill-judge-stage` 的改动不在本需求范围；本需求先做。
- 跳过改动前的现状问题清单与旧问题挑选（用户 2026-12-28 决定）。
