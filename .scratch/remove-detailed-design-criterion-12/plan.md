# 实施计划：移除 detailed-design 的可测试性判据

## 目标

从 detailed-design 技能删除第 12 条「可测试的行为边界」，同步技能说明、仓库 README 与评测，使三处口径一致：判据 15 条、编号连续、不再要求该条目。

## 前提

- `requirements.md` 的 Status 为 ready。
- `nonfunctional-requirements.md` 的 Status 为 ready。
- `architecture-design.md` 与 `high-level-design.md` 的 Status 为 frozen。

## 阶段

### 阶段 1：架构设计（全局）

**目的**：本层不适用。依据：需求只删除一个技能里的判据条目并同步它的说明与评测，不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。

**改哪些文件**：`architecture-design.md`（只写结论与依据）。

**关键实现点**：结论文档一段，不套模板栏目。

**完成判据**：用户确认后 `Status` 为 frozen。

### 阶段 2：高层设计（全局）

**目的**：本层不适用。依据：需求只改技能文档与评测配置，不涉及跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。

**改哪些文件**：`high-level-design.md`（只写结论与依据）。

**关键实现点**：同阶段 1。

**完成判据**：用户确认后 `Status` 为 frozen。

### 阶段 3：详细设计（技能内容修改）

**目的**：把已批准的方案写成可执行的实施设计：删除判据、顺延编号、同步技能说明与 README、同步评测，并给出每处的改法与验收方式。

**改哪些文件**：`stages/stage-design-3.md`（设计文档）；随后 `stages/stage-plan-3.md`（实施计划）。

**关键实现点**：设计文档写清每处改动的原文与改后文字；评测部分写明哪些断言要改、改成什么、如何验证。

**完成判据**：设计文档经用户批准；`superpowers:writing-plans` 写出 `stages/stage-plan-3.md`。

## 依赖关系

阶段 3 依赖阶段 1、2 的结论（不适用也照常冻结）。阶段 3 内部按「技能文件 → README → 评测」的顺序改，每步先确认前一步的编号口径。

## 范围外

同 `requirements.md` 的「范围外」：不改 TDD 约定，不把 `test-case-design` 加进流程，不改测评位置，不改历史决策票与旧设计稿，不给详细设计新增替代判据。
