# 详细设计阶段不要包含测评的内容

Type: grilling
Status: resolved

## Question

`coding-workflow.md` 已经把测评独立成一个阶段（有测评时，测评按 `shared-skills:test-case-design` 设计，不与开发混在一个阶段）。但具体到详细设计阶段（阶段 3..N），测评内容该不该出现在它的设计问题、设计文档与实施计划里，规则没写明。

现实例子：`.scratch/high-level-design-doc-format/plan.md` 的阶段 3（详细设计）在「目的」里写了「评测如何新增形态覆盖项并挂到用例」——测评的工作被放进了详细设计阶段。

要定的事：

1. 详细设计阶段的设计问题、设计文档、实施计划里，哪些测评内容不许出现？（测试用例设计、评测配置、覆盖率、跑测）
2. 测评内容只在独立的测评阶段做，还是详细设计阶段可以预留接口、由测评阶段填？
3. 这条要不要写进 `coding-workflow.md` 的两份副本？要不要同步改评测用例与夹具？
4. 已经写进 `high-level-design-doc-format/plan.md` 阶段 3 的测评内容，本次一并改掉还是留给那个 effort 自己处理？

## Answer

2026-12-14 用户定：

1. **开发阶段不涉及测评**：详细设计阶段属于开发阶段，只做开发，不承担测试用例设计、评测配置、覆盖率、跑测；这四类由后面的独立测评阶段按 `shared-skills:test-case-design` 补齐。开发阶段做不了、也补不齐测评。管的是阶段承担的工作，不是文档里能不能提测评。
2. **写进规则**：`plugin/rules/coding-workflow.md` 与 `.claude/rules/coding-workflow.md` 两份副本同步加一句「详细设计阶段属于开发阶段，不涉及测评：测试用例设计、评测配置、覆盖率与跑测都由独立的测评阶段补齐」。
3. **评测同步**：内嵌规则的评测夹具 `CLAUDE.md` 跟着改；用例与覆盖项按 `shared-skills:test-case-design` 的规矩判断要不要补，补了就按该技能跑测。
4. **存量计划**：`high-level-design-doc-format/plan.md` 阶段 3 里的评测内容留给那个 effort 自己处理，本次不动。
