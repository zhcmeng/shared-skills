# 实施计划

## 阶段 1：架构设计（全局）

目的：判断本需求是否改变 shared-skills 插件的系统边界、模块划分、依赖方向、变化范围与技术部署约束。

适用性判断：不适用。依据：本需求只在 `coding-workflow` 规则里加一句话，并同步评测材料；插件仍由 `plugin/` 下的规则、技能、命令与 hook 组成，模块划分、依赖方向、部署形态不变。

处理：写 `architecture-design.md` 结论文档，正文只写「本层不适用」与依据；用户确认后冻结。不产出 `stages/stage-design-1.md` 与 `stages/stage-plan-1.md`。

## 阶段 2：高层设计（全局）

目的：判断本需求是否存在跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。

适用性判断：不适用。依据：规则文本与评测材料的改动没有跨组件数据流、通信协议、持久化与事务边界。

处理：写 `high-level-design.md` 结论文档，正文只写「本层不适用」与依据；用户确认后冻结。不产出 `stages/stage-design-2.md` 与 `stages/stage-plan-2.md`。

## 阶段 3：详细设计（规则句与副本同步）

目的：定新增规则内容的最终位置与文本——每个适用的设计阶段按两个技能写，有测评时测评独立成阶段、按 `shared-skills:test-case-design` 设计且不因改动大小而省略，第 4 条末尾的测评阶段说明与流程图测评分支；定两份规则副本的同步与检查方式。

适用性判断：适用。依据：规则句在哪个设计阶段生效、放在第 3 节哪里，属于详细设计层要定清楚的输出口径；本阶段只改规则文本与副本同步，不涉及评测材料。

调用：`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms`（本需求不引用语言判据，按需）。

产物：`stages/stage-design-3.md` → builder check → 用户批准 → `stages/stage-plan-3.md` → 执行。

## 阶段 4：详细设计（评测覆盖与跑测）

目的：定评测用例的判据与输入、覆盖项编号与计数、测试数据与夹具、`eval.yaml` 的登记方式；定全部夹具副本的同步与检查方式；定评测的跑法与验收。

适用性判断：适用。依据：评测用例怎么判、判据落在哪些产物上、夹具与配置怎么同步，属于详细设计层的判断顺序与输出口径；评测独立成阶段，避免与规则句的改动混在一起。

设计依赖：阶段 4 的评测设计必须知道阶段 3 的规则定稿——夹具的规则拼合文本要拼入最终规则句。因此阶段 4 排在阶段 3 之后，单独成一份设计文档、一份实施计划、一次评审。

调用：`superpowers:brainstorming` 写设计文档、`shared-skills:test-case-design` 定评测设计内容；不跑本条的设计技能（规则第 4 条），不派 builder check，设计文档经用户确认后执行。

产物：`stages/stage-design-4.md` → 用户确认 → `stages/stage-plan-4.md` → 执行。

## 验收

- 按 `requirements.md` 的验收口径逐条核对。
- 评测按 `evals/coding-workflow-rules/test-case-design/Implementation Specification.md` 的跑法实际执行，用例全部 PASS。
