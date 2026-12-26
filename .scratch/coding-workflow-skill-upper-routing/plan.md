# 阶段计划：coding-workflow 与 test-case-design 的测评落成与跑测分流

## 目标

按 `.scratch/coding-workflow-skill-upper-routing/requirements.md`，把 `coding-workflow` 与 `test-case-design` 里「测评的落成与跑测一律走 `/skill-upper`」的表述改为按测试项区分：测试项是技能、规则等给模型使用的内容时由 `/skill-upper` 落成与跑测，其它测试项不调用 `/skill-upper`；术语用「测试项」；版本号抬起；仓库检查通过。

## 前提

- `requirements.md` 的 Status 为 ready。
- `nonfunctional-requirements.md` 的 Status 为 ready。
- `architecture-design.md` 与 `high-level-design.md` 的 Status 为 frozen（阶段 1、2 完成后）。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

不适用。依据：本次改动是三个 Markdown 文件里的措辞修改与版本号，不改变本仓库的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

**改哪些文件**

- `architecture-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:architecture-design` 模板的「不适用模板」，当前会话写 `architecture-design.md` 的结论与依据，用户确认后 Status 记 `frozen`；不走 builder check。

**完成判据**

- `architecture-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 2：高层设计（全局）

**类型**：高层设计

**目的**

不适用。依据：本次改动不涉及跨组件数据流、通信协议、持久化与事务边界，改的是技能正文与 README 的措辞。

**改哪些文件**

- `high-level-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:high-level-design` 模板的「不适用模板」，当前会话写 `high-level-design.md` 的结论与依据，用户确认后 Status 记 `frozen`；不走 builder check。

**完成判据**

- `high-level-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 3：开发（测评落成与跑测分流措辞修正）（已完成）

> 完成记录：改 `coding-workflow/SKILL.md`（第 71–74 行、第 193 行）、`test-case-design/SKILL.md`（第 3、35 行）、`test-case-design/README.md`（第 5、18、68 行）共 7 处；`python plugin/skills/skill-judge/scripts/check_links.py` 两个技能目录均无坏链；`bash checks/verify.sh` 全部通过；两处版本号均为 1.46.6。独立子代理整批复审无 Critical/Important，1 条 Minor（过程文档基线引文）记入账本未改。改动留在工作区、未提交（计划无 commit 步骤，用户未要求提交）。

**类型**：开发

**目的**

把 `coding-workflow`、`test-case-design` 里「测评的落成与跑测一律走 `/skill-upper`」的说法按测试项区分：测试项是技能、规则等给模型使用的内容时由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`；术语用「测试项」；版本号抬起。

**改哪些文件**

- `.scratch/coding-workflow-skill-upper-routing/stages/stage-design-3.md`、`stages/stage-plan-3.md`。
- `plugin/skills/coding-workflow/SKILL.md`（第 3 节总流程图测评阶段几行、第 5 节「测评」第 3 条）。
- `plugin/skills/test-case-design/SKILL.md`（description、第 35 行）。
- `plugin/skills/test-case-design/README.md`（第 5、18、68 行的同样表述）。
- `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（版本号抬最后一位，两处一致）。

**关键实现点**

1. 走 `superpowers:brainstorming` + `shared-skills:detailed-design` → builder check → 用户批准 → 写 `stages/stage-design-3.md` → `superpowers:writing-plans` 写 `stages/stage-plan-3.md` → 执行。
2. 改 `coding-workflow/SKILL.md`：总流程图与第 5 节「测评」第 3 条都写「测试项是技能、规则等给模型使用的内容」时由 `/skill-upper` 落成与跑测，其它测试项不调用 `/skill-upper`；不写「直接执行」；用「测试项」，不用「被测对象」。
3. 改 `test-case-design/SKILL.md` 的 description 与第 35 行、`README.md` 的对应表述，与 `coding-workflow` 的口径一致。
4. 不改 `evals/`、`coding-workflow/references/`、`test-case-design/references/`、`test-case-design/scripts/`、`test-case-design/numbering.json`、`checks/`、`docs/` 与其它技能；用户明确跳过 `skill-judge`，不做改动前核对与交付前复查。

**完成判据**

- `stages/stage-design-3.md` 经 builder check 与用户批准；`stages/stage-plan-3.md` 经用户确认并执行完。
- 三个技能文件按需求改完，各处说法一致；不改的文件未被改动。
- `bash checks/verify.sh` 通过；版本号两处一致并抬最后一位。
- 不建测评阶段、不跑测；不做 `skill-judge` 复查。

**设计文档**

`stages/stage-design-3.md`、`stages/stage-plan-3.md`

**结论来源**

`.scratch/coding-workflow-skill-upper-routing/requirements.md`

## 依赖关系

阶段 3 依赖阶段 1、2 的全局设计结论（两阶段都按不适用照常冻结）。三个阶段依次执行。

## 范围外

- 评测材料与跑测：不改 `evals/coding-workflow-rules/` 与其它 `evals/`；不建测评阶段，不跑测。
- `skill-judge`：用户明确跳过，本次不按 `shared-skills:skill-judge` 判据核对现状、不修旧问题、不做交付前复查。
- 其它文件与既有规则：不改 `plugin/skills/coding-workflow/references/plan.md`、`plugin/skills/test-case-design/references/`、`plugin/skills/test-case-design/scripts/check_docs.py`、`plugin/skills/test-case-design/numbering.json`、`checks/`、`docs/` 与其它技能；不改「有测评时测评独立成阶段」、阶段类型五种取值与判定、开发阶段不涉及测评等既有规则；不改 `skill-upper` 技能本身。
