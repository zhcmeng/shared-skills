# 阶段计划：高层设计文档按场景组织与新形态

## 目标

按 `.scratch/high-level-design-flow-diagram/requirements.md` 与已定的新形态（见地图与四张决策票、原型 `prototype/by-scenario.html`），把 `high-level-design` 技能改到位：产出文档按场景组织；时序图补上参与者类别、进程名、模块名、步骤号、作用描述、协议或通道与同步异步；步骤改成 1. 2. 3. 编号规则文本；删掉通信协议与消息、跨组件数据、成功流转三张被包含的表；模式代价表加小标题「模式代价」；模板与判据同步改；`SKILL.md` 第 36 行改成指向模板的说法；仓库检查通过、版本号抬起。

## 前提

- `requirements.md` 的 Status 为 ready。
- `nonfunctional-requirements.md` 的 Status 为 ready。
- `architecture-design.md` 与 `high-level-design.md` 的 Status 为 frozen（阶段 1、2 完成后）。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

不适用。依据：本次改动是技能参考文件（`SKILL.md` 一句、`references/criteria.md`、`references/high-level-design-template.md`）的文本修改，不改变本仓库的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

**改哪些文件**

- `architecture-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:architecture-design` 模板的「不适用模板」，当前会话写 `architecture-design.md` 的结论与依据，用户确认后 Status 记 `frozen`；不走 builder check。

**完成判据**

- `architecture-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 2：高层设计（全局）

**类型**：高层设计

**目的**

不适用。依据：本次改动不涉及跨组件数据流、通信协议、持久化与事务边界，改的是技能的模板与判据文本。

**改哪些文件**

- `high-level-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:high-level-design` 模板的「不适用模板」，当前会话写 `high-level-design.md` 的结论与依据，用户确认后 Status 记 `frozen`；不走 builder check。

**完成判据**

- `high-level-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 3：开发（high-level-design 技能按新形态改）（已完成）

> 完成记录：照 `stage-design-3.md`「改动后的全文」整份替换 `references/high-level-design-template.md` 与 `references/criteria.md`，改 `SKILL.md` 第 36 行一句，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处版本号 1.46.4 → 1.46.5；`python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/high-level-design` 无坏链；`bash checks/verify.sh` 实跑 70-version-consistency、75-include-manifest、90-test-case-design 三个模块，全部通过；交付前按 `shared-skills:skill-judge` 复查，本次新引入 1 处问题（判据总则「关键字段」成了悬空引用）已改为「核心参数」并同步 `stage-design-3.md`，再复查没发现问题。

**类型**：开发

**目的**

把 `high-level-design` 技能按新形态改到位：`references/high-level-design-template.md` 按场景组织（场景清单 → 每个场景一节 → 跨场景）；场景的时序图用新写法；步骤改成编号规则文本；删三张被包含的表；模式代价表加小标题「模式代价」；`references/criteria.md` 按新形态同步改；`SKILL.md` 第 36 行改成指向模板的说法；抬版本号。

**改哪些文件**

- `.scratch/high-level-design-flow-diagram/stages/stage-design-3.md`、`stages/stage-plan-3.md`。
- `plugin/skills/high-level-design/SKILL.md`（只改第 36 行那一句）。
- `plugin/skills/high-level-design/references/criteria.md`。
- `plugin/skills/high-level-design/references/high-level-design-template.md`。
- `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（版本号抬最后一位，两处一致）。

**关键实现点**

1. 新形态以 `.scratch/high-level-design-flow-diagram/prototype/by-scenario.html` 与四张决策票（`issues/01`–`04`）为准。
2. 走 `superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms` → builder check → 用户批准 → 写 `stages/stage-design-3.md` → `superpowers:writing-plans` 写 `stages/stage-plan-3.md` → 执行。
3. 模板按场景组织；判据 14 条与新形态对齐（删掉的三张表涉及的判据 5、6、9 是删还是并入，在设计文档里定）；`SKILL.md` 只改第 36 行那一句；三处口径一致。
4. 交付前按 `shared-skills:skill-judge` 复查改动后的技能包，新引入的问题全部修掉；`bash checks/verify.sh` 通过。

**完成判据**

- `stages/stage-design-3.md` 经 builder check 与用户批准；`stages/stage-plan-3.md` 经用户确认并执行完。
- 三份技能文件按新形态改完，模板骨架与判据逐条对得上；按新模板写出的产出形态与 `prototype/by-scenario.html` 一致。
- `bash checks/verify.sh` 通过；版本号两处一致并抬最后一位；交付前复查新引入的问题全部修掉。

**设计文档**

`stages/stage-design-3.md`、`stages/stage-plan-3.md`

**结论来源**

`.scratch/high-level-design-flow-diagram/issues/01`–`04`、`prototype/by-scenario.html`

## 依赖关系

阶段 3 依赖阶段 1、2 的全局设计结论（两阶段都按不适用照常冻结）。阶段 3 与阶段 1、2 依次执行。

## 范围外

- 评测同步：`evals/high-level-design/` 的测试设计文档、用例与夹具不改；不建测评阶段、不跑测。
- `checks/` 下的校验脚本不改；交付前跑 `bash checks/verify.sh`。
- 其它重复不动（场景清单起点与触发条件的近似、非功能约束的「长连接推送」与图上协议同、持久化「写方」与步骤 3 的「任务下发」同）。
- 其它技能不改。
