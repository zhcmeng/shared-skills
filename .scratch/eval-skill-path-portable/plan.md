# 实施计划

## 阶段 1：架构设计（全局）

目的：判断本需求是否改变 shared-skills 插件的系统边界、模块划分、依赖方向、变化范围与技术部署约束。

适用性判断：不适用。依据：本需求改评测配置的路径写法、新增一个本地准备脚本、改两份实施方案的跑法说明；插件仍由 `plugin/` 下的规则、技能、命令与 hook 组成，模块划分、依赖方向、部署形态不变。

处理：写 `architecture-design.md` 结论文档，正文只写「本层不适用」与依据；用户确认后冻结。不产出 `stages/stage-design-1.md` 与 `stages/stage-plan-1.md`。

## 阶段 2：高层设计（全局）

目的：判断本需求是否存在跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。

适用性判断：不适用。依据：配置替换与脚本生成是单机本地流程，没有跨组件数据流、通信协议、持久化与事务边界。

处理：写 `high-level-design.md` 结论文档，正文只写「本层不适用」与依据；用户确认后冻结。不产出 `stages/stage-design-2.md` 与 `stages/stage-plan-2.md`。

## 阶段 3：详细设计（脚本与配置写法）

目的：定通用准备脚本的落点、输入输出与行为（占位符替换、用户目录来源、找不到技能路径时的处理）；定占位符名、生成文件命名与 `.gitignore`；定 `eval.yaml` 的改法与两份实施方案文档的跑法改法；定验证方式（跑现有评测、换机器验收）。

适用性判断：适用。依据：脚本的判断顺序与输出口径、配置的写法属于详细设计层要定清楚的输出口径。

调用：`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms`（按脚本语言按需读）。

产物：`stages/stage-design-3.md` → builder check → 用户批准 → `stages/stage-plan-3.md` → 执行。

## 阶段 4：测评（独立）

目的：为本次路径可移植改造设计并执行一组测试用例，覆盖准备脚本的生成、占位符替换、路径校验与失败行为，以及按新跑法在 `coding-workflow-rules` 评测上跑通、在新检出位置跑通（对应 `requirements.md` 验收口径第 4、5 条）。

调用：`shared-skills:test-case-design`；不跑设计技能。设计文档经用户确认后落成配置并执行。

产物：按技能约定的六份设计文档与实施方案；产出目录与测评批次的落成位置在阶段 4 设计时定。

## 验收

- 按 `requirements.md` 的验收口径逐条核对。
- 阶段 3 完成后自检脚本生成、`skill-up validate`、路径存在性与 `.gitignore` 生效；实际跑测与换位置验收由阶段 4 的测评覆盖。
