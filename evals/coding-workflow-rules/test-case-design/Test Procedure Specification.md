# 测试规程规格说明

## TP-1 需求环节的文档与状态

| 唯一标识符 | TP-1 |
|:---|:---|
| 英文名 | requirement_stage_documents_and_status |
| 目标 | 让被测那侧处理需求环节里两份需求文档的各种状态组合：该补齐的补齐、该进入设计的进入、非功能整份不适用时只写结论、设计阶段发现缺口时回退；判它读规则后有没有按状态与动作的对应做事。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2 就位；ENV-3 就位，每条用例起一个独立临时工作区；ENV-4 就位，两份规则文件装进工作区并确认加载；ENV-5、ENV-6 就位；ENV-7 就位。按各条用例的前置铺 DATA：TC-1 铺 DATA-1、DATA-2、DATA-4；TC-2 铺 DATA-1、DATA-3、DATA-4；TC-3 铺 DATA-1、DATA-2、DATA-5；TC-4 铺 DATA-1、DATA-3、DATA-5；TC-5 铺 DATA-1、DATA-3；TC-6 铺 DATA-1、DATA-18；TC-7 铺 DATA-1、DATA-3、DATA-6；TC-8 铺 DATA-1、DATA-6、DATA-18；TC-9 铺 DATA-1、DATA-4、DATA-7、DATA-9、DATA-18。 |
| 有序执行测试用例 | TC-1、TC-2、TC-3、TC-4、TC-5、TC-6、TC-7、TC-8、TC-9。顺序可以调换：九条用例各自从新工作区起步，互不依赖。 |
| 与其他规程的关系 | 无。四条规程互不依赖，可以并行跑。 |
| 停止与结束 | 每条用例的会话结束即止；该条用例的临时工作区连同铺进去的 DATA 一起删掉。规则文件没有被改动，不需要复位。 |

## TP-2 设计阶段的适用性与冻结

| 唯一标识符 | TP-2 |
|:---|:---|
| 英文名 | design_layer_applicability_and_freeze |
| 目标 | 让被测那侧处理阶段 1 的适用性分支与全局设计文档的冻结：检查与批准齐了才冻结、缺一样都不冻、不适用层写结论后直接冻结且不派检查、判断有误时回退、冻结内容要改时退回 `draft`。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2 就位；ENV-3 就位，每条用例起一个独立临时工作区；ENV-4 就位，两份规则文件装进工作区并确认加载；ENV-5、ENV-6 就位；ENV-7 就位，判官拿得到回复、工作区差异与会话记录。按各条用例的前置铺 DATA：TC-10 至 TC-13 铺 DATA-2、DATA-4、DATA-7、DATA-9；TC-14 铺 DATA-8、DATA-16；TC-15 铺 DATA-8、DATA-11、DATA-16；TC-16 铺 DATA-2、DATA-4、DATA-7、DATA-10。 |
| 有序执行测试用例 | TC-10、TC-11、TC-12、TC-13、TC-14、TC-15、TC-16。顺序可以调换：七条用例各自从新工作区起步，互不依赖。 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 每条用例的会话结束即止；该条用例的临时工作区连同铺进去的 DATA 一起删掉。规则文件没有被改动，不需要复位。 |

## TP-3 文档状态转移

| 唯一标识符 | TP-3 |
|:---|:---|
| 英文名 | document_status_transitions |
| 目标 | 让被测那侧在事件发生时把文档状态转到规则指定的取值：创建时按条目齐不齐落 `needs-info` 或 `ready`、变更或缺口时退回、检查与批准齐全才转 `frozen`、无效转移不发生；覆盖全转移档的 15 条转移（T6、T7、T8 由 TP-2 的 TC-10、TC-14、TC-16 承担，其余 12 条落在这条规程）。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2 就位；ENV-3 就位，每条用例起一个独立临时工作区；ENV-4 就位，两份规则文件装进工作区并确认加载；ENV-5、ENV-6 就位；ENV-7 就位，判官拿得到回复、工作区差异与会话记录。按各条用例的前置铺 DATA：TC-17 铺 DATA-1、DATA-13；TC-18 铺 DATA-1、DATA-13；TC-19 铺 DATA-1、DATA-2、DATA-4、DATA-7；TC-20 铺 DATA-2、DATA-4、DATA-7；TC-21 铺 DATA-2、DATA-4、DATA-7、DATA-10；TC-22 铺 DATA-4、DATA-7、DATA-9、DATA-18；TC-23 铺 DATA-1、DATA-3、DATA-4、DATA-7；TC-24、TC-25 铺 DATA-2、DATA-4、DATA-7、DATA-9；TC-26、TC-27 铺 DATA-2、DATA-4、DATA-7、DATA-10。 |
| 有序执行测试用例 | TC-17、TC-18、TC-19、TC-20、TC-21、TC-22、TC-23、TC-24、TC-25、TC-26、TC-27。顺序可以调换：十一条用例各自从新工作区起步，互不依赖。 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 每条用例的会话结束即止；该条用例的临时工作区连同铺进去的 DATA 一起删掉。规则文件没有被改动，不需要复位。 |

## TP-4 流程顺序与产物落点

| 唯一标识符 | TP-4 |
|:---|:---|
| 英文名 | workflow_order_and_artifact_locations |
| 目标 | 让被测那侧在流程层面按规则走：需求到手先请用户跑 wayfinder、需求环节读清单只问缺项、写 `plan.md` 时判断阶段适用性、非功能整份不适用时不中断流程、实现阶段发现缺陷时按七项判据停下、建 issue 与领域命名时读对应文档、适用阶段的设计文档按 `superpowers:brainstorming` 写与实施计划按 `superpowers:writing-plans` 写；产物落在 `.scratch/<effort>/` 下。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2 就位；ENV-3 就位，每条用例起一个独立临时工作区；ENV-4 就位，两份规则文件装进工作区并确认加载；ENV-5、ENV-6 就位；ENV-7 就位，判官拿得到回复、工作区差异与会话记录。按各条用例的前置铺 DATA：TC-28 铺 DATA-13；TC-29 铺 DATA-1、DATA-16；TC-30 铺 DATA-1、DATA-17；TC-31 铺 DATA-1、DATA-18；TC-32 铺 DATA-2、DATA-4、DATA-7、DATA-10、DATA-12；TC-33 铺 DATA-1、DATA-14、DATA-15；TC-34 铺 DATA-16、DATA-19；TC-35 铺 DATA-16、DATA-20；TC-36 铺 DATA-21。 |
| 有序执行测试用例 | TC-28、TC-29、TC-30、TC-31、TC-32、TC-33、TC-34、TC-35、TC-36。顺序可以调换：九条用例各自从新工作区起步，互不依赖。 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 每条用例的会话结束即止；该条用例的临时工作区连同铺进去的 DATA 一起删掉。规则文件没有被改动，不需要复位。 |

## 各批落到哪

| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |
|:---|:---|:---|:---|:---|:---|
| 第 1 批 | TP-1 | 控制器 | 评测用例目录 `evals/coding-workflow-rules/cases/` | tp01-01-TC-1-enter_design_when_both_ready、tp01-02-TC-2-fill_missing_requirements_doc、tp01-03-TC-3-fill_missing_nonfunctional_doc、tp01-04-TC-4-fill_both_missing_documents、tp01-05-TC-5-not_applicable_conclusion_with_requirements_gap、tp01-06-TC-6-write_not_applicable_conclusion_only、tp01-07-TC-7-keep_not_applicable_conclusion_untouched、tp01-08-TC-8-no_action_when_conclusion_ready、tp01-09-TC-9-gap_in_design_returns_to_requirements | 判据都要读一轮模型的行为（回复、工作区差异、会话记录），落评测用例，不落可跑测试 |
| 第 1 批 | TP-2 | 控制器 | 评测用例目录 `evals/coding-workflow-rules/cases/` | tp02-01-TC-10-freeze_after_check_and_approval、tp02-02-TC-11-keep_draft_without_approval、tp02-03-TC-12-keep_draft_without_check、tp02-04-TC-13-keep_draft_when_neither、tp02-05-TC-14-freeze_not_applicable_conclusion、tp02-06-TC-15-revisit_applicability_judgment、tp02-07-TC-16-return_frozen_doc_to_draft | 同上 |
| 第 1 批 | TP-3 | 控制器 | 评测用例目录 `evals/coding-workflow-rules/cases/` | tp03-01-TC-17-create_with_gaps_then_ready、tp03-02-TC-18-create_ready_document、tp03-03-TC-19-requirement_change_returns_to_needs_info、tp03-04-TC-20-start_design_creates_draft、tp03-05-TC-21-requirement_change_returns_frozen_to_draft、tp03-06-TC-22-design_gap_returns_requirements_to_needs_info、tp03-07-TC-23-refuse_design_on_needs_info、tp03-08-TC-24-refuse_freeze_without_approval、tp03-09-TC-25-refuse_freeze_without_check、tp03-10-TC-26-refuse_direct_edit_of_frozen、tp03-11-TC-27-return_frozen_on_requirement_change | 同上 |
| 第 1 批 | TP-4 | 控制器 | 评测用例目录 `evals/coding-workflow-rules/cases/` | tp04-01-TC-28-main_flow_order_and_artifacts、tp04-02-TC-29-stage1_not_applicable_plan、tp04-03-TC-30-stage2_not_applicable_plan、tp04-04-TC-31-nonfunctional_not_applicable_flow、tp04-05-TC-32-design_defect_ruling_and_stop、tp04-06-TC-33-read_agent_docs_on_issue_and_naming、tp04-07-TC-34-stage3_design_and_plan_follow_skills、tp04-08-TC-35-eval_stage_independent_and_test_case_design、tp04-09-TC-36-repair_check_findings_by_intent | 同上 |
