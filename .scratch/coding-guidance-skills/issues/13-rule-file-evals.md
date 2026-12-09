# 规则文件要不要做评测

Type: grilling
Status: resolved

## Question

六门技能各有 `evals/<技能名>/` 与 `test-case-design/`，用 `skill-up run` 实际跑测。常驻规则 `plugin/rules/*.md`（本次重写了 `coding-workflow.md`、新增 `coding-workflow-trigger.md`）没有对应的评测；`checks/verify.sh` 只校验副本一致、格式与配套内容，不测模型读到规则后的行为。

规则文件要不要像技能一样做评测？要做的话：

- 评哪些行为：入口触发（需求到手先请用户跑 wayfinder）、需求环节的核对与两份文档、不适用层的判断与结论文档、非功能约束整份不适用、按 `paths` 加载。
- 用什么机制：`skill-up` 把规则装进用例工作区、`claude plugin eval` 按插件整体评、还是手工试跑清单。
- 放在流程哪一步：阶段 8 内扩展、新增阶段 10、另开一个 effort。

## Answer

2026-12-09 用户定：做，两条常驻规则都评，作为阶段 7.1 放在阶段 7 与阶段 8 之间。

1. **范围**：评 `coding-workflow.md` 与 `coding-workflow-trigger.md` 两条规则（两份项目级副本逐字一致，评一份即可）。评的是模型读到规则后的行为，不是宿主的加载机制——`paths` 加载阶段 7 已实测项目级、阶段 9 测用户级，评测里不重复测。
2. **流程**：走 `shared-skills:test-case-design` 的八步，产出七份文档（六份通用稿加实施方案规格说明），写入 `evals/coding-workflow-rules/test-case-design/`；再用 `/skill-upper` 照第七份落成 `eval.yaml`、`cases/`、`fixtures/` 并跑 `skill-up run`。本阶段的设计由 `test-case-design` 承担，不另套 `superpowers:brainstorming`——七份文档即本阶段的设计文档与实施计划，不新建 `stages/stage-design-7.1.md` 与 `stage-plan-7.1.md`。
3. **风险重点**：用户勾选的两类判高——调用顺序与产物落点、状态与不适用层；入口触发与加载边界不判高。判级照 `test-case-design` 的风险信息规则落进产出。
4. **位置与产出目录**：阶段 7.1 排在阶段 7 与阶段 8 之间；产出目录 `evals/coding-workflow-rules/test-case-design/`（用户选定，不沿用旧先例的 `evals/rules/`）。
5. **跑测与改规则**：每条用例跑三遍，修完重跑。跑测暴露的规则文本问题才改 `plugin/rules/` 与 `.claude/rules/` 两对副本，改完重跑；评测配置的问题只改评测。改到 `plugin/` 时按仓库约定抬版本号（修改抬最后那位），两处一致。
