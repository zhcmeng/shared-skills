# 地图：编码指导技能集

Label: wayfinder:map

## Destination

定下这套技能的拆分与职责边界：几门技能、各管哪类信息、在 coding-workflow 的哪些节点被调用、彼此怎么衔接。技能正文留到后续阶段写。

## Notes

- 本套技能配合 `.claude/rules/coding-workflow.md` 的流程使用，不新增流程节点。技能全部是清单与判据的提供者，不发起对话、不接管流程、不写文件。
- 五类信息来自 `C:\Study\work\pages\工程-软件生命周期信息模型.md` §2.1；本次覆盖设计意图、语言范式。需求沿用 `plugin/skills/nonfunctional-requirements`（原 `requirement-clarification`，票 05 定改名），项目规则和语言语法不在本次范围（见 Out of scope）。
- 设计意图三层来自 `C:\Study\work\pages\工程-软件设计层级.md` §一：架构、高层、详细。三层依次约束：架构约束高层，高层约束详细；SWEBOK 同时说明不是每个流程都有全部三层，边界也不严格。
- 设计意图与语言范式的格式、判据来自 `C:\Study\work\pages\AI编码-骨架审查.md`。其中 §三、§四属设计意图，§五、§六、§七属语言范式，拆分见票 03。
- 已有技能 `nonfunctional-requirements`（原 `requirement-clarification`）只覆盖非功能约束；功能与边界由新增的 `spec-doc` 提供文档模板，需求环节与缺口回退规则见票 05。
- 顺序不设总控技能，写在每门技能开头的「何时用、前置、产出、下一步」。
- 当前提案的流程图与技能清单在票 02。

## Decisions so far

- **已确认的根决策**：终点只定拆分与职责边界，不写技能正文；技能定位为知识提供者，但每门要写清使用顺序；使用者不区分是否熟悉目标语言，判据要自足（数量、方向）；语言范围先做 Erlang，后续逐语言加。见 [issues/01-confirmed-root-decisions.md](issues/01-confirmed-root-decisions.md)。
- **技能拆分与阶段文件分工**：确定 4 门新技能，架构、高层、详细设计分别作为阶段 1、2、3..N；所有阶段都产出阶段设计和实施计划，`language-idioms` 全程参与。全局架构、高层设计分别由 `architecture-design.md`、`high-level-design.md` 保存唯一真相，阶段设计文件只负责当前阶段落地，不复制全局正文。纯需求文档与非功能约束的产出方式留在后续票确认；不调用第三方 `to-spec`。见 [issues/02-confirm-skill-structure.md](issues/02-confirm-skill-structure.md)。
- **骨架审查文档的归属**：`AI编码-骨架审查.md` 只作背景参考，不把它的章节结构与固定交付物搬进技能；四门设计技能的职责边界定稿；不新增独立审查技能，审查沿用第三方执行技能的既有机制；`architecture-design` 与 `high-level-design` 各提供模板，`detailed-design` 只提供判据。见 [issues/03-split-skeleton-audit-doc.md](issues/03-split-skeleton-audit-doc.md)。
- **语言范式技能范围**：`language-idioms` 是上下文提供者，不提供审核功能；审核与留痕沿用 Superpowers 执行技能的既有机制。分两层：`SKILL.md` 写通用描述（做什么、三档判据说明、怎么用、与其它技能的分界），`references/<language>.md` 写特定语言条目。不含机械门禁、linter、严格模式、编译警告。判据分三档：必须/禁止、默认做法、设计时考虑；第一档再按后果分会出错丢数据与只是性能退化两小节。Erlang 参考纳入 37 条，按 OTP 29.0.5 核对，参考文件不带官方出处，产出里写依据时指向条目名。票 04 原提案的 OTP 行为边界、监督树形状、进程与模块边界、命名与组织四项不纳入。见 [issues/04-language-idioms-scope.md](issues/04-language-idioms-scope.md)。
- **需求环节与两门需求技能**：需求环节在 wayfinder 之后、`plan.md` 之前，由当前会话的模型主持，不通过 `superpowers:brainstorming`。两门技能各管一份文档，互不交叉：`requirement-clarification` 改名 `nonfunctional-requirements`，提供非功能约束问题清单与 `nonfunctional-requirements.md` 的模板；新增 `requirements-doc` 提供 `requirements.md`（纯需求）的模板。两者都是上下文提供者，不发起对话、不写文件；模板只写栏目结构，不重复那 18 条问题。纯需求文档八个栏目：Status、范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径；状态取值由票 07 定。缺项不进设计；设计中发现缺口回需求环节补齐，需用户定夺的回 wayfinder 补票。`spec` 这个名字留给第三方技能，本仓库 `docs/agents/issue-tracker.md` 的约定不用改。见 [issues/05-requirement-gap.md](issues/05-requirement-gap.md)。
- **审查由谁执行、记录落在哪**：设计阶段的技术检查复用 `superpowers:brainstorming` 自带的 builder check 子代理，四门技能的判据作为额外输入交给它；阶段 1、2、3..N 都做，需求环节不派子代理（需求由用户核对意图）。完成标志就是设计文档的 `Status` 走到 `frozen`，不额外记录检查结论、不新增 `reviews/` 目录。实现阶段不新增停止条件、不复述执行技能的处理规则；本项目只提供两样——`writing-plans` 的 `Spec` 字段指向设计文档这个对应关系，以及判断设计是否被改变的七项判据（公开接口、模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、状态转换），供 `Ruling:` 留痕与判断是否已到执行技能原文的停止程度。实现阶段的审核记录由执行技能自己管，不改其产物格式。见 [issues/06-review-execution.md](issues/06-review-execution.md)。
- **文档清单与状态**：四份自有文档——`requirements.md`（纯需求）、`nonfunctional-requirements.md`（非功能约束）、`architecture-design.md`（全局架构）、`high-level-design.md`（全局高层），各由对应技能提供模板。需求文档两态 `needs-info` / `ready`，变更或发现缺口时退回 `needs-info`；设计文档两态 `draft` / `frozen`，冻结内容要改就退回 `draft` 重走检查与批准，不加版本标记。状态由写文档的宿主维护——需求文档归需求环节宿主，两份全局设计文档归 `superpowers:brainstorming`；技能只提供模板与判据，不写状态字段。不给 `stage-plan-N.md` 加自定义状态，不给 `stage-design-N.md` 套本地图状态字段。见 [issues/07-confirm-documents-and-statuses.md](issues/07-confirm-documents-and-statuses.md)。
- **plan.md 的格式**：五个栏目——目标、前提、阶段、依赖关系、范围外。每阶段一个独立小节，必填四项：目的、改哪些文件、关键实现点、完成判据（都是阶段级概要）；可选引用设计文档与结论来源票。任务级细节留给 `stages/stage-plan-N.md`。阶段编号支持小数子阶段，已完成阶段在标题标「（已完成）」并用引用块记提交与结果。格式作为参考模板写死在票里，不进 `coding-workflow.md`。见 [issues/08-plan-md-format.md](issues/08-plan-md-format.md)。
- **coding-workflow.md 的改动**：改，但排在六门技能全部建完之后，作为 `plan.md` 的阶段 7。改五项——调用顺序图完整重画、产物目录树与产物表补四份文档、新增需求环节段、新增设计阶段技术检查（builder check 加四门技能判据）、新增文档状态与语言判据依据。两份副本同步改，`25-rules-sync.sh` 只校验不代改。票 04 至票 07 散落的改动项已在票 09 汇总。见 [issues/09-coding-workflow-changes.md](issues/09-coding-workflow-changes.md)。
- **coding-workflow.md 的加载方式**：拆两条——新增几行的常驻触发规则（需求到手先请用户跑 wayfinder），详细流程规则按 `paths` 限定在读写 `.scratch/` 下文件时加载，不做新需求的会话只加载那几行。见 [issues/10-coding-workflow-loading.md](issues/10-coding-workflow-loading.md)。
- **不需要架构或高层设计的需求**：不适用层仍建对应的全局设计文档，只写「本层不适用」与依据，状态照常冻结；判断在拆 `plan.md` 时按各层职责边界做、写进该阶段小节并经用户确认，拿不准判适用；结论文档由当前会话写，不经 brainstorming、不派 builder check、不进 writing-plans。技能前置不变。见 [issues/11-non-applicable-design-layers.md](issues/11-non-applicable-design-layers.md)。
- **不需要非功能约束的需求**：清单筛完没有适用条目时，`nonfunctional-requirements.md` 仍建，正文只写「本需求不涉及非功能约束」与依据，不套五个栏目；状态不新增取值，经用户核对后仍标 `ready`，三份设计技能的前置不变；部分不适用照技能现有的筛掉与栏目不写；拿不准判适用。见 [issues/12-nonfunctional-requirements-not-applicable.md](issues/12-nonfunctional-requirements-not-applicable.md)。
- **规则文件评测**：做，两条常驻规则（`coding-workflow.md`、`coding-workflow-trigger.md`）都评，作为阶段 7.1 放在阶段 7 与阶段 8 之间。走 `test-case-design` 八步产出七份文档（含实施方案规格说明），写入 `evals/coding-workflow-rules/test-case-design/`，再用 `/skill-upper` 落成并跑测；本阶段设计由 `test-case-design` 承担，不另套 brainstorming。评模型读到规则后的行为，不重复测 `paths` 加载机制。风险重点取调用顺序与产物落点、状态与不适用层两类。见 [issues/13-rule-file-evals.md](issues/13-rule-file-evals.md)。
- **改动范围**：本地图只新增或修改本仓库自有技能及配套内容。第三方技能（包括 `mattpocock-skills:wayfinder`、`superpowers:brainstorming`、`superpowers:writing-plans`）一律不改，按其原有约定调用；不通过自有技能或流程规则擅自覆盖第三方技能的要求，不擅自给其管控的产物增加格式、字段或状态。给 `writing-plans` 的实施计划添加自定义 `Status:` 的提案已撤回。
- **开发阶段不涉及测评**：详细设计阶段属于开发阶段，只做开发，不承担测试用例设计、评测配置、覆盖率、跑测；这四类由后面的独立测评阶段按 `shared-skills:test-case-design` 补齐。管的是阶段承担的工作，不是文档里能不能提测评。写进 `coding-workflow.md` 两份副本，全部内嵌副本同步，用例按 `test-case-design` 判断要不要补。`high-level-design-doc-format/plan.md` 阶段 3 的存量评测内容留给该 effort 自己处理。见 [issues/14-keep-eval-content-out-of-detailed-design.md](issues/14-keep-eval-content-out-of-detailed-design.md)。
- **阶段类型用类型字段表达，编号位次只是建议**：`plan.md` 每个阶段标出类型，取值架构设计、高层设计、开发、测评、其它，必填不留空；类型以字段为准。编号建议是阶段 1、2 为全局设计，每个功能切片占一个整数族 N，N.1 是开发、N.2 是该开发的测评，没有测评的切片保留整数编号；后续在中间插入新阶段时编号顺延，不按位次反推类型。测评走 `shared-skills:test-case-design`。既有编号全部重排，含 `plan.md` 阶段标题与 `stages/` 文件名；实施单开一个阶段，排在 7.3 收尾之后、7.4 之前。同日两次订正：原定「只靠编号位次、不加类型字段」，改为加类型字段；编号位次由硬性约定改为建议。见 [issues/15-stage-type-numbering.md](issues/15-stage-type-numbering.md)。
- **coding-workflow 规则改成仅用户调用的技能，并带上 effort 模板**：两条规则合成一门技能 `coding-workflow` 的正文，两份规则文件删掉，`plugin/commands/coding-workflow.md` 去掉；frontmatter 加 `disable-model-invocation: true`，只有用户输入 `/coding-workflow` 才触发。模板放 `plugin/skills/coding-workflow/references/plan.md`（只放 `plan.md` 一份骨架，其余产物的格式由对应技能给出），`plan.md` 阶段小节格式写进技能正文，校验模块盯技能正文与骨架。规则同步链（`25-rules-sync.sh` 双副本列表、README 常驻规则表与条数、离线包白名单、两份插件描述）跟着改。与六门编码指导技能保持两层。全部改完后统一测评，夹具与判据到测评阶段再处理。票 14、票 15 定的「写进规则两份副本并同步内嵌副本」改为写进技能正文。见 [issues/16-coding-workflow-as-user-invoked-skill.md](issues/16-coding-workflow-as-user-invoked-skill.md)。
- **brainstorming 的设计文档与 detailed-design 的结构兼容**：详细设计阶段的 `stages/stage-design-N.md` 以 brainstorming 的 Written Design 六类为一级栏目，detailed-design 的判据内容按归属落进对应类（判据 1 进目标与非目标，2、13 进约束，3–12 进已定的做法，14、15 是全文要求）；写进 `coding-workflow` 第 3 节正文，只适用详细设计阶段，技能不拆分，`detailed-design` 不改；测评留到测评阶段。见 [issues/17-brainstorming-detailed-design-compat.md](issues/17-brainstorming-detailed-design-compat.md)。

## Not yet specified

阶段 1 至 7.1 已完成。阶段 8.1（阶段编号按类型重排）的存量编号已重排。阶段 9.1（coding-workflow 改成仅用户调用的技能并带上 effort 模板，含票 14 的「开发阶段不涉及测评」一句）按票 16 已完成，全量校验通过，未提交。阶段 9.2 是本 effort 唯一的测评阶段：原阶段 7.2 的第一批已完成，第二批的用例与文档已定稿、待跑，第三批是技能改造后的夹具与判据重做。阶段 12（端到端验收）、阶段 13（安装插件）、阶段 14（清理旧规则副本）待前面阶段完成后开始。没有尚不能成票的雾。

## Out of scope

- **项目规则**：目录约定、命名习惯、已有模块划分、错误处理约定、依赖边界。用户明确不在本次范畴。
- **语言语法**：编译器兜底，不需要用户投入。
- **技能正文编写**：本次只定拆分与职责边界，正文留给后续阶段的 brainstorming 与 writing-plans。
