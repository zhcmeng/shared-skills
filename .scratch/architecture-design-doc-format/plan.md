# 实施计划

## 阶段 1：架构设计（全局）

目的：判断本需求是否改变技能的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

适用性判断：不适用。依据：改造对象是 `plugin/skills/architecture-design/references/` 下两份参考文件的内容形态（模板的栏目表与图/树骨架、判据的「合格」要求）。技能对宿主的系统边界不变（仍提供模板与判据两份材料）；模块划分不变（技能内仍是 `SKILL.md` 加两份参考文件）；依赖方向不变（宿主读技能材料，技能不反向依赖）；变化范围不变（仍是产出文档的形态与判据要求这一处）；技术与部署约束不变（Markdown 文件，随插件分发）。

调用：当前会话直接写结论文档（不适用层不经 `superpowers:brainstorming`、不派 builder check）。

产物：`architecture-design.md`（只写结论与依据）。

检查：用户确认 → `Status: frozen`。

## 阶段 2：高层设计（全局）

目的：判断本需求是否存在跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。

适用性判断：不适用。依据：改造只动技能参考文件的正文形态，没有运行时数据流、通信协议、持久化或事务边界。

调用：当前会话直接写结论文档。

产物：`high-level-design.md`（只写结论与依据）。

检查：用户确认 → `Status: frozen`。

## 阶段 3：详细设计（产出文档形态规范）

目的：定 `architecture-design.md` 产出文档的形态规范——九个内容栏目各给什么表（表头与示例行）、四处图或目录树的落点与骨架、不适用层结论文档的形态；14 条判据的「合格」各补什么形态要求（判据 13 除外）；模板与判据逐条对照一致。

适用性判断：适用。依据：产出文档的栏目表格、列名与图/树结构属于详细设计层的数据结构；判据的合格判断顺序与形态要求属于判断顺序；`SKILL.md` 不动，改动边界清楚。

调用：`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms`。

产物：`stages/stage-design-3.md`。

检查：builder check → 用户批准 → `superpowers:writing-plans` 写 `stages/stage-plan-3.md` → 执行。

## 阶段 4：测评（形态检查）

目的：按 `shared-skills:test-case-design` 同步评测——TCOV-60 挂到 TC-6 查产出形态，测试设计文档同步判据原文、计数与映射，跑测验证形态符合与不符合都能判出。

适用性判断：适用。依据：本次改造改变了评测要查的产出形态，属于被测技能行为的变化；测评按规则独立成阶段，不因改动小而省略。

调用：`shared-skills:test-case-design`（不跑设计技能）；设计文档经用户确认后执行（落成评测配置、跑测）。

产物：`evals/architecture-design/test-case-design/` 下受影响的文档与 `cases/tp01-02-TC-6-organize_doc_by_ten_columns.yaml`。

检查：用户确认设计文档 → 执行 → `skill-up validate` 与跑测通过。
