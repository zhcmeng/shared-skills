# 地图：编码指导技能集

Label: wayfinder:map

## Destination

定下这套技能的拆分与职责边界：几门技能、各管哪类信息、在 coding-workflow 的哪些节点被调用、彼此怎么衔接。技能正文留到后续阶段写。

## Notes

- 本套技能配合 `.claude/rules/coding-workflow.md` 的流程使用，不新增流程节点。技能全部是清单与判据的提供者，不发起对话、不接管流程、不写文件。
- 五类信息来自 `C:\Study\work\pages\工程-软件生命周期信息模型.md` §2.1；本次覆盖设计意图、语言范式。需求沿用 `plugin/skills/requirement-clarification`，项目规则和语言语法不在本次范围（见 Out of scope）。
- 设计意图三层来自 `C:\Study\work\pages\工程-软件设计层级.md` §一：架构、高层、详细。三层依次约束：架构约束高层，高层约束详细；SWEBOK 同时说明不是每个流程都有全部三层，边界也不严格。
- 设计意图与语言范式的格式、判据来自 `C:\Study\work\pages\AI编码-骨架审查.md`。其中 §三、§四属设计意图，§五、§六、§七属语言范式，拆分见票 03。
- 已有技能 `requirement-clarification` 只覆盖非功能约束；功能与边界由 brainstorming 负责，入口检查见票 05。
- 顺序不设总控技能，写在每门技能开头的「何时用、前置、产出、下一步」。
- 当前提案的流程图与技能清单在票 02。

## Decisions so far

- **已确认的根决策**：终点只定拆分与职责边界，不写技能正文；技能定位为知识提供者，但每门要写清使用顺序；使用者不区分是否熟悉目标语言，判据要自足（数量、方向、出处）；语言范围先做 Erlang，后续逐语言加。见 [issues/01-confirmed-root-decisions.md](issues/01-confirmed-root-decisions.md)。
- **改动范围**：本地图只新增或修改本仓库自有技能及配套内容。第三方技能（包括 `mattpocock-skills:wayfinder`、`superpowers:brainstorming`、`superpowers:writing-plans`）一律不改，按其原有约定调用；不通过自有技能或流程规则擅自覆盖第三方技能的要求，不擅自给其管控的产物增加格式、字段或状态。给 `writing-plans` 的实施计划添加自定义 `Status:` 的提案已撤回。当前仅更新地图与决策票，规则与技能的实际改动留到后续实施阶段。

## Not yet specified

- 每门技能的具体英文名与 description 触发语。等票 02 的结构定稿后再定。
- 多个语言加入后，通用审查方法是否从 `language-idioms` 抽成单独技能。
- 审查执行与完成条件见票 06；新增文档、状态枚举及是否需要独立审查报告见 [issues/07-confirm-documents-and-statuses.md](issues/07-confirm-documents-and-statuses.md)。新增票中区分已定边界与待确认提案，不改第三方技能及其产物格式。

## Out of scope

- **项目规则**：目录约定、命名习惯、已有模块划分、错误处理约定、依赖边界。用户明确不在本次范畴。
- **语言语法**：编译器兜底，不需要用户投入。
- **技能正文编写**：本次只定拆分与职责边界，正文留给后续阶段的 brainstorming 与 writing-plans。
