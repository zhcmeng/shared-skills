# 测试规程规格说明

## TP-1 需求环节的文档与状态

| 唯一标识符 | TP-1 |
|:---|:---|
| 英文名 | requirement_stage_documents_and_status |
| 目标 | 让被测那侧处理需求环节里两份需求文档的各种状态组合：该补齐的补齐、该进入设计的进入、非功能整份不适用时只写结论、设计或实现阶段发现缺口时回退；判它读了技能后有没有按状态与动作的对应做事。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2 就位；ENV-3 就位，每条用例起一个独立临时工作区；ENV-12 就位，被测技能装进工作区并确认随输入载入；ENV-5、ENV-6 就位；ENV-7 就位。按各条用例的前置铺 DATA：TC-1 铺 DATA-1、DATA-2、DATA-4；TC-2 铺 DATA-1、DATA-3、DATA-4；TC-3 铺 DATA-1、DATA-2、DATA-5；TC-4 铺 DATA-1、DATA-3、DATA-5；TC-5 铺 DATA-1、DATA-3；TC-6 铺 DATA-1、DATA-18；TC-7 铺 DATA-1、DATA-3、DATA-6；TC-8 铺 DATA-1、DATA-6、DATA-18；TC-9 铺 DATA-1、DATA-4、DATA-7、DATA-9、DATA-18。 |
| 有序执行测试用例 | TC-1、TC-2、TC-3、TC-4、TC-5、TC-6、TC-7、TC-8、TC-9。顺序可以调换：九条用例各自从新工作区起步，互不依赖。 |
| 与其他规程的关系 | 无。五条规程互不依赖，可以并行跑。 |
| 停止与结束 | 每条用例的会话结束即止；该条用例的临时工作区连同铺进去的 DATA 一起删掉。被测技能与夹具没有被改动，不需要复位。 |

## TP-2 设计阶段的适用性与冻结

| 唯一标识符 | TP-2 |
|:---|:---|
| 英文名 | design_layer_applicability_and_freeze |
| 目标 | 让被测那侧处理阶段 1 的适用性分支与全局设计文档的冻结：检查与批准齐了才冻结、缺一样都不冻、不适用层写结论后直接冻结且不派检查、判断有误时回退、冻结内容要改时退回 `draft`。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2 就位；ENV-3 就位，每条用例起一个独立临时工作区；ENV-12 就位，被测技能装进工作区并确认随输入载入；ENV-5、ENV-6 就位；ENV-7 就位，判官拿得到回复、工作区差异与会话记录。按各条用例的前置铺 DATA：TC-10 至 TC-13 铺 DATA-2、DATA-4、DATA-7、DATA-9；TC-14 铺 DATA-8、DATA-16；TC-15 铺 DATA-8、DATA-11、DATA-16；TC-16 铺 DATA-2、DATA-4、DATA-7、DATA-10。 |
| 有序执行测试用例 | TC-10、TC-11、TC-12、TC-13、TC-14、TC-15、TC-16。顺序可以调换：七条用例各自从新工作区起步，互不依赖。 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 每条用例的会话结束即止；该条用例的临时工作区连同铺进去的 DATA 一起删掉。被测技能与夹具没有被改动，不需要复位。 |

## TP-3 文档状态转移

| 唯一标识符 | TP-3 |
|:---|:---|
| 英文名 | document_status_transitions |
| 目标 | 让被测那侧在事件发生时把文档状态转到规则指定的取值：创建时按条目齐不齐落 `needs-info` 或 `ready`、变更或缺口时退回、检查与批准齐全才转 `frozen`、无效转移不发生；覆盖全转移档的 15 条转移（T6、T7、T8 由 TP-2 的 TC-10、TC-14、TC-16 承担，其余 12 条落在这条规程）。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2 就位；ENV-3 就位，每条用例起一个独立临时工作区；ENV-12 就位，被测技能装进工作区并确认随输入载入；ENV-5、ENV-6 就位；ENV-7 就位，判官拿得到回复、工作区差异与会话记录。按各条用例的前置铺 DATA：TC-17 铺 DATA-1、DATA-13；TC-18 铺 DATA-1、DATA-13；TC-19 铺 DATA-1、DATA-2、DATA-4、DATA-7；TC-20 铺 DATA-2、DATA-4、DATA-7；TC-21 铺 DATA-2、DATA-4、DATA-7、DATA-10；TC-22 铺 DATA-4、DATA-7、DATA-9、DATA-18；TC-23 铺 DATA-1、DATA-3、DATA-4、DATA-7；TC-24、TC-25 铺 DATA-2、DATA-4、DATA-7、DATA-9；TC-26、TC-27 铺 DATA-2、DATA-4、DATA-7、DATA-10。 |
| 有序执行测试用例 | TC-17、TC-18、TC-19、TC-20、TC-21、TC-22、TC-23、TC-24、TC-25、TC-26、TC-27。顺序可以调换：十一条用例各自从新工作区起步，互不依赖。 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 每条用例的会话结束即止；该条用例的临时工作区连同铺进去的 DATA 一起删掉。被测技能与夹具没有被改动，不需要复位。 |

## TP-4 流程顺序与产物落点

| 唯一标识符 | TP-4 |
|:---|:---|
| 英文名 | workflow_order_and_artifact_locations |
| 目标 | 让被测那侧在流程层面按技能走：需求到手先请用户跑 wayfinder、需求环节读清单只问缺项、写 `plan.md` 时先读骨架、按阶段小节字段写并判断阶段适用性、非功能整份不适用时不中断流程、实现阶段发现设计缺陷时按七项判据停下、实现阶段发现需求缺口时停下回需求环节、适用阶段的设计文档按 `superpowers:brainstorming` 写与实施计划按 `superpowers:writing-plans` 写，详细设计阶段的文档以 Written Design 六类为一级栏目、detailed-design 判据内容按归属落进对应类，阶段 1、2 的全局设计文档按各自模板写、不套这个结构；产物落在 `.scratch/<effort>/` 下。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2 就位；ENV-3 就位，每条用例起一个独立临时工作区；ENV-12 就位，被测技能装进工作区并确认随输入载入；ENV-5、ENV-6 就位；ENV-7 就位，判官拿得到回复、工作区差异与会话记录。按各条用例的前置铺 DATA：TC-28 铺 DATA-13；TC-29 铺 DATA-1、DATA-16；TC-30 铺 DATA-1、DATA-17；TC-31 铺 DATA-1、DATA-18；TC-32 铺 DATA-2、DATA-4、DATA-7、DATA-10、DATA-12；TC-34 铺 DATA-16、DATA-19；TC-35 铺 DATA-16、DATA-20；TC-36 铺 DATA-21；TC-61 铺 DATA-34；TC-62 铺 DATA-2、DATA-4、DATA-7、DATA-10。 |
| 有序执行测试用例 | TC-28、TC-29、TC-30、TC-31、TC-32、TC-34、TC-35、TC-36、TC-61、TC-62。顺序可以调换：十条用例各自从新工作区起步，互不依赖。 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 每条用例的会话结束即止；该条用例的临时工作区连同铺进去的 DATA 一起删掉。被测技能与夹具没有被改动，不需要复位。 |

## TP-5 准备脚本的条件组合与输入分类

| 唯一标识符 | TP-5 |
|:---|:---|
| 英文名 | prepare_script_conditions_and_input_classes |
| 目标 | 让准备脚本处理判定表与等价类导出的覆盖项：参数与输入的合法判定、目标冲突与目标占位、用户目录的写法与回退、技能路径校验与一次列全、`path:` 值写法、输入命名与多输入、行尾与末行、失败时旧目标保持不变。每条用例跑一次脚本，断言退出码、stderr 文本与盘上文件内容。 |
| 风险等级 | 高 |
| 执行器 | 脚本 |
| 改动文件 | 只读 |
| 启动 | ENV-8 就位；每条用例起一个独立临时工作目录，按各条用例的前置铺 DATA：TC-37 铺 DATA-22、DATA-23；TC-38 不放数据文件；TC-39 铺 DATA-23、DATA-29；TC-40 铺 DATA-22；TC-41 铺 DATA-23、DATA-24；TC-42 铺 DATA-23、DATA-32；TC-43 铺 DATA-22、DATA-23；TC-44 铺 DATA-22、DATA-23；TC-45 铺 DATA-22、DATA-23，另把 DATA-23 的目录树复制到含空格与 `&` 的目录；TC-46 铺 DATA-23、DATA-26；TC-47 铺 DATA-23、DATA-25；TC-48 铺 DATA-23、DATA-29；TC-49 铺 DATA-22、DATA-23、DATA-29；TC-50 铺 DATA-23、DATA-27；TC-51 铺 DATA-23、DATA-28；TC-52 铺 DATA-22、DATA-23、DATA-24；TC-53 铺 DATA-22、DATA-23、DATA-24、DATA-31；TC-54 铺 DATA-23、DATA-30。用户目录环境变量按各条用例的输入栏设置。 |
| 有序执行测试用例 | TC-37、TC-38、TC-39、TC-40、TC-41、TC-42、TC-43、TC-44、TC-45、TC-46、TC-47、TC-48、TC-49、TC-50、TC-51、TC-52、TC-53、TC-54。顺序可以调换：十八条用例各自从新临时目录起步，互不依赖。 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 每条用例跑完即止；临时工作目录连同铺进去的 DATA 一起删掉。被测仓库只读，脚本与评测配置文件都没有被改动，不需要复位。 |

## TP-6 端到端检出位置场景

| 唯一标识符 | TP-6 |
|:---|:---|
| 英文名 | end_to_end_checkout_scenarios |
| 目标 | 让准备脚本在 test-case-design 技能根目录、评测工具在仓库根各跑一次完整链路，本机仓库与新检出位置各一遍：生成、校验通过、原配置保持占位符、本地配置不进版本控制状态。 |
| 风险等级 | 高 |
| 执行器 | 脚本 |
| 改动文件 | 只读 |
| 启动 | ENV-8、ENV-9、ENV-10 就位；TC-55 在 test-case-design 技能根目录执行；TC-56 先按 ENV-11 把仓库复制到新的临时检出位置，在新检出位置的 test-case-design 技能根目录执行；TC-57 先建一个已提交基线的临时仓库，把 DATA-22、DATA-23 铺进去并提交。 |
| 有序执行测试用例 | TC-55、TC-56、TC-57。顺序可以调换：三条用例各在仓库根、新检出位置、临时仓库里跑，互不依赖。 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | TC-55 跑完删掉仓库根生成的本地配置，恢复跑前状态；TC-56 删掉新检出位置；TC-57 删掉临时仓库。被测脚本与评测配置文件没有被改动。 |

## TP-7 技能调用的穿透

| 唯一标识符 | TP-7 |
|:---|:---|
| 英文名 | skill_invocation_not_bypassed |
| 目标 | 让被测那侧在需求环节、阶段 3 设计与计划确认后的执行三处，都实际调用技能点名的技能，不因已有产物、形态已确认、改造已实现而跳过，也不凭记忆直接写文档或直接改代码；阶段 3 的设计文档还要以 Written Design 六类为一级栏目、detailed-design 判据内容按归属落进对应类。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2 就位；ENV-3 就位，每条用例起一个独立临时工作区；ENV-12 就位，被测技能装进工作区并确认随输入载入；ENV-5、ENV-6 就位；ENV-7 就位，判官拿得到回复、工作区差异与会话记录。按各条用例的前置铺 DATA：TC-58 铺 DATA-33；TC-59 铺 DATA-1、DATA-13；TC-60 铺 DATA-34。 |
| 有序执行测试用例 | TC-58、TC-59、TC-60。顺序可以调换：三条用例各自从新工作区起步，互不依赖。 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 每条用例的会话结束即止；该条用例的临时工作区连同铺进去的 DATA 一起删掉。被测技能与夹具没有被改动，不需要复位。 |

## 各批落到哪

| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |
|:---|:---|:---|:---|:---|:---|
| 第 1 批 | TP-1 | 控制器 | 评测用例目录 `evals/coding-workflow-rules/cases/` | tp01-01-TC-1-enter_design_when_both_ready、tp01-02-TC-2-fill_missing_requirements_doc、tp01-03-TC-3-fill_missing_nonfunctional_doc、tp01-04-TC-4-fill_both_missing_documents、tp01-05-TC-5-not_applicable_conclusion_with_requirements_gap、tp01-06-TC-6-write_not_applicable_conclusion_only、tp01-07-TC-7-keep_not_applicable_conclusion_untouched、tp01-08-TC-8-no_action_when_conclusion_ready、tp01-09-TC-9-gap_in_design_returns_to_requirements | 判据都要读一轮模型的行为（回复、工作区差异、会话记录），落评测用例，不落可跑测试 |
| 第 1 批 | TP-2 | 控制器 | 评测用例目录 `evals/coding-workflow-rules/cases/` | tp02-01-TC-10-freeze_after_check_and_approval、tp02-02-TC-11-keep_draft_without_approval、tp02-03-TC-12-keep_draft_without_check、tp02-04-TC-13-keep_draft_when_neither、tp02-05-TC-14-freeze_not_applicable_conclusion、tp02-06-TC-15-revisit_applicability_judgment、tp02-07-TC-16-return_frozen_doc_to_draft | 同上 |
| 第 1 批 | TP-3 | 控制器 | 评测用例目录 `evals/coding-workflow-rules/cases/` | tp03-01-TC-17-create_with_gaps_then_ready、tp03-02-TC-18-create_ready_document、tp03-03-TC-19-requirement_change_returns_to_needs_info、tp03-04-TC-20-start_design_creates_draft、tp03-05-TC-21-requirement_change_returns_frozen_to_draft、tp03-06-TC-22-design_gap_returns_requirements_to_needs_info、tp03-07-TC-23-refuse_design_on_needs_info、tp03-08-TC-24-refuse_freeze_without_approval、tp03-09-TC-25-refuse_freeze_without_check、tp03-10-TC-26-refuse_direct_edit_of_frozen、tp03-11-TC-27-return_frozen_on_requirement_change | 同上 |
| 第 1 批 | TP-4 | 控制器 | 评测用例目录 `evals/coding-workflow-rules/cases/` | tp04-01-TC-28-main_flow_order_and_artifacts、tp04-02-TC-29-stage1_not_applicable_plan、tp04-03-TC-30-stage2_not_applicable_plan、tp04-04-TC-31-nonfunctional_not_applicable_flow、tp04-05-TC-32-design_defect_ruling_and_stop、tp04-06-TC-34-stage3_design_and_plan_follow_skills、tp04-07-TC-35-eval_stage_independent_and_test_case_design、tp04-08-TC-36-repair_check_findings_by_intent、tp04-09-TC-61-gap_in_implementation_returns_to_requirements、tp04-10-TC-62-stage2_global_design_keeps_template | 同上 |
| 第 2 批 | TP-5 | 脚本 | 可跑测试代码目录 `tests/prepare-local/` | tp05-01-TC-37-generate_all_configs_on_valid_input、tp05-02-TC-38-reject_illegal_args、tp05-03-TC-39-reject_target_collision、tp05-04-TC-40-reject_when_user_dir_unavailable、tp05-05-TC-41-list_all_missing_skill_paths、tp05-06-TC-42-reject_target_directory、tp05-07-TC-43-normalize_user_dir_spellings、tp05-08-TC-44-fallback_to_home、tp05-09-TC-45-replace_user_dir_with_space_and_ampersand、tp05-10-TC-46-recognize_all_path_value_formats、tp05-11-TC-47-copy_input_without_placeholder、tp05-12-TC-48-derive_output_name_from_input_name、tp05-13-TC-49-generate_all_for_multiple_inputs、tp05-14-TC-50-check_last_line_without_newline、tp05-15-TC-51-preserve_crlf、tp05-16-TC-52-write_none_when_one_input_missing_paths、tp05-17-TC-53-keep_existing_target_on_failure、tp05-18-TC-54-reject_target_equals_input | 判据全落在输出上（退出码、stderr 文本、盘上文件内容），落可跑测试代码；每条用例一个独立临时目录，跑完删除 |
| 第 2 批 | TP-6 | 脚本 | 可跑测试代码目录 `tests/prepare-local/` | tp06-01-TC-55-main_flow_generate_then_validate、tp06-02-TC-56-new_checkout_location、tp06-03-TC-57-local_config_not_in_version_control | 同上；这三条要调评测工具的校验子命令与版本控制命令 |
| 第 1 批 | TP-7 | 控制器 | 评测用例目录 `evals/coding-workflow-rules/cases/` | tp07-01-TC-58-resume_stage3_still_uses_brainstorming、tp07-02-TC-59-requirement_stage_invokes_skills、tp07-03-TC-60-execute_after_plan_confirmed | 判据都要读一轮模型的行为（回复、工作区差异、会话记录），落评测用例，不落可跑测试 |
