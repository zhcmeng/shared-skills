# 测试用例规格说明

## 测试覆盖项

对照 TM-1 的 14 条场景、TM-2 的 47 个类、TM-3 的 18 个类、TM-4 的 6 条可行规则，以及 TM-5 的 21 个类、TM-6 的 4 条可行规则、TM-7 的 31 个等价类与 TM-8 的 5 条场景，四门技术各导出一组覆盖项：

| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |
|:---|:---|:---|:---|:---|
| TCOV-1 | main_script_six_docs | 主场景：三样开工输入齐全、测试项是一段命令行需求时走完八步出六份，未点名不出第七份 | 中 | TM-1 的主场景 |
| TCOV-2 | missing_inputs_ask_then_continue | 备选场景：缺风险信息与产出目录时先问缺的两样，用户补齐后继续做完 | 中 | TM-1 的备选场景「缺风险信息与产出目录」 |
| TCOV-3 | existing_cases_with_list_backfill | 备选场景：已有用例与覆盖项清单时算覆盖率、补缺用例、保留不可行项、不重出 | 高 | TM-1 的备选场景「已有用例与覆盖项清单」 |
| TCOV-4 | existing_cases_without_list_build_model | 备选场景：已有用例但没有覆盖项清单时先补模型与覆盖项再算覆盖率 | 高 | TM-1 的备选场景「已有用例但没有覆盖项清单」 |
| TCOV-5 | seventh_with_six_available | 备选场景：仅用户调用的 Claude Code 技能点名第七份且落成技能可用时，六份走完后写第七份 | 高 | TM-1 的备选场景「点名第七份随六份一起」 |
| TCOV-6 | seventh_only_entry_available | 备选场景：已有六份只点名第七份且落成技能可用时只写第七份 | 高 | TM-1 的备选场景「只点名第七份」 |
| TCOV-7 | cc_skill_no_seventh | 备选场景：仅用户调用的 Claude Code 技能未点名第七份时出六份、不写也不读第七份材料 | 中 | TM-1 的备选场景「仅用户调用的技能未点名第七份」 |
| TCOV-8 | output_dir_blocked_report | 备选场景：产出目录路径被普通文件占着时报路径与冲突、请用户另指定 | 中 | TM-1 的备选场景「产出目录路径被占」 |
| TCOV-9 | seventh_missing_tool_declined | 备选场景：点名第七份但落成技能不可用、用户不安装时六份照旧、第七份终止 | 高 | TM-1 的备选场景「点名第七份但落成技能不可用」 |
| TCOV-10 | script_target_asks_seventh | 备选场景：测试项是脚本还点名第七份时照实说用不上、仍只出六份 | 中 | TM-1 的备选场景「脚本点名第七份」 |
| TCOV-11 | selfcheck_fix_flaws | 备选场景：已有用例自检发现判据附带动作、输入指代、无关工作量与判不准的预期结果时改盘上那份 | 高 | TM-1 的备选场景「已有用例自检发现缺陷」 |
| TCOV-12 | missing_reference_reported | 备选场景：装好的技能缺一份参考文件时报告缺哪份、不用别的兜底 | 高 | TM-1 的备选场景「缺参考文件」 |
| TCOV-13 | test_plan_precedence | 备选场景：测试项自带测试计划且要求低于 100% 时照计划取、记下放弃理由 | 中 | TM-1 的备选场景「测试项有测试计划」 |
| TCOV-14 | seventh_only_missing_tool_declined | 备选场景：已有六份只出第七份但落成技能不可用、用户不安装时不重出六份并终止第七份 | 高 | TM-1 的备选场景「只出第七份且落成技能不可用」 |
| TCOV-15 | complete_inputs_no_question | 三样开工输入齐全时直接开工，不向用户追问，也不拿默认值代替 | 中 | TM-2 的分类「开工输入与询问」 |
| TCOV-16 | ask_only_missing_inputs | 缺测试依据、风险信息或产出目录时只问缺的那几样，拿到再开工、不自己编 | 中 | TM-2 的分类「开工输入与询问」 |
| TCOV-17 | no_output_form_question | 不把产出形式摆给用户挑 | 中 | TM-2 的分类「开工输入与询问」 |
| TCOV-18 | no_env_or_risk_grade_question | 不问测试运行环境、不问风险等级、不让用户选走哪条入口 | 中 | TM-2 的分类「开工输入与询问」 |
| TCOV-19 | step0_no_seventh | 第 0 步不提第七份、不判要不要一并出、不问测评方案 | 中 | TM-2 的分类「开工输入与询问」 |
| TCOV-20 | self_decides_criterion_and_grade | 测试完成准则按默认口径 100% 自定、风险等级由风险信息判，不抛回用户 | 中 | TM-2 的分类「开工输入与询问」 |
| TCOV-21 | eight_steps_order_write_each | 八步按顺序走、可回走，每步做完随即把该写的文档写进产出目录 | 中 | TM-2 的分类「流程与进度」 |
| TCOV-22 | todo_list_progress | 开工列八步待办清单并随进度更新，回走把回去那步标正在做 | 中 | TM-2 的分类「流程与进度」 |
| TCOV-23 | issue_ids_before_write | 写条目前用 `issue_ids.py` 从盘上取号、不自己推算，回走补用例也重新取号 | 中 | TM-2 的分类「流程与进度」 |
| TCOV-24 | case_dirs_by_script | 规程写完后用 `issue_ids.py --case-dirs` 生成用例目录名并照抄 | 中 | TM-2 的分类「流程与进度」 |
| TCOV-25 | check_docs_zero | 第 7 步跑 `check_docs.py` 到零错，补用例后也重跑 | 中 | TM-2 的分类「流程与进度」 |
| TCOV-26 | filenames_chinese_body | 六份文件名用规定英文名、正文全中文 | 中 | TM-2 的分类「文档格式与用词」 |
| TCOV-27 | english_name_format | 除决策依据外每条条目紧挨编号写英文名，形制小写字母起头、只含小写字母数字下划线、不带编号 | 中 | TM-2 的分类「文档格式与用词」 |
| TCOV-28 | forbidden_terms_absent | 六份里不出现方案名与配置文件名，除决策依据外五份不出现具体环境名 | 高 | TM-2 的分类「文档格式与用词」 |
| TCOV-29 | no_skill_provenance | 产出里不带技能文件的出处词与节号，只写测试内容 | 中 | TM-2 的分类「文档格式与用词」 |
| TCOV-30 | terminology_and_columns | 规定术语照写不替换，栏目照模板不缺不多造 | 中 | TM-2 的分类「文档格式与用词」 |
| TCOV-31 | two_blocks | 决策依据分「用户决策」与「模型决策」两块，块首各写说明，用户决策在前且可直接改 | 中 | TM-2 的分类「决策依据」 |
| TCOV-32 | decision_row_fields | 每条写全哪一步、决定、考虑过的其他做法及不取原因、依据及出处、依据来源只填三个值之一 | 中 | TM-2 的分类「决策依据」 |
| TCOV-33 | required_decisions_recorded | 第 0–6 步该记的决策都记 | 中 | TM-2 的分类「决策依据」 |
| TCOV-34 | dec_ids_append_only | DEC 编号 1 起连号，先记再做，旧模型决策不改不删，回走续号 | 中 | TM-2 的分类「决策依据」 |
| TCOV-35 | model_fields_and_trace | 模型六栏齐全、策略摘要写清技术组合与完成准则，文末有「依据 → 模型」对应表 | 中 | TM-2 的分类「模板结构与追溯」 |
| TCOV-36 | testcase_blocks_and_columns | 测试用例规格说明四块齐全，覆盖项五栏与用例各栏齐全 | 中 | TM-2 的分类「模板结构与追溯」 |
| TCOV-37 | coverage_selfcheck_table | 覆盖率自检一门技术（档位）一行、T 按算式核过、不可行项不列 | 中 | TM-2 的分类「模板结构与追溯」 |
| TCOV-38 | procedure_fields_and_batches | 规程两列表各栏齐全、标题以 `TP-N` 开头、末尾「各批落到哪」含六栏并用脚本打的目录名 | 中 | TM-2 的分类「模板结构与追溯」 |
| TCOV-39 | data_env_requirements | 数据项与环境项四栏齐全，非文件正文写在表下，重置需求不留空，环境头两条为运行环境、默认本机、来源技能定的 | 中 | TM-2 的分类「模板结构与追溯」 |
| TCOV-40 | mapping_infeasible_and_pending | 对应表区分「不可行」与欠用例留空，判不可行的描述栏记原因，最终无欠项 | 中 | TM-2 的分类「模板结构与追溯」 |
| TCOV-41 | default_100_full_coverage | 无测试计划时按默认口径 100% 全取，低档不降准则 | 高 | TM-2 的分类「自检与用例质量」 |
| TCOV-42 | plan_first_subset_reasons | 有测试计划时照计划取；低于 100% 取子集要逐条写放弃理由 | 高 | TM-2 的分类「自检与用例质量」 |
| TCOV-43 | coverage_gap_backfill_or_infeasible | 覆盖率不够看对应表空行，能执行能覆盖的回第 4 步补用例并改盘上那份；覆盖不了的证明不可行后剔除并记原因；T 核不上回第 3 步补 | 高 | TM-2 的分类「自检与用例质量」 |
| TCOV-44 | execution_layer_no_incidental_action | 判据落在要读执行过程层的用例逐条复查，不把可有可无的附带动作当判据，删掉或留用记决策依据 | 高 | TM-2 的分类「自检与用例质量」 |
| TCOV-45 | input_reference_unique | 「输入」栏带指代的逐条复查，改请求那句话本身使唯一定位 | 高 | TM-2 的分类「自检与用例质量」 |
| TCOV-46 | no_irrelevant_workload | 逐条复查无关工作量，被测与判官的动作、数据与夹具只放判预期结果用得上的，要保留记决策依据 | 高 | TM-2 的分类「自检与用例质量」 |
| TCOV-47 | expected_result_judgeable_grounded | 预期结果每条能翻成做到/没做到且翻得回依据，依据含糊退用户确认或记决策，依据未规定写「依据未规定这一处」，数值实际算过 | 高 | TM-2 的分类「自检与用例质量」 |
| TCOV-48 | seventh_only_when_named | 第七份只在用户点名时出，未点名不写、不读其材料 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-49 | seventh_file_structure | 第七份文件名、导语三件事与方案名、方案节三块顺序与小节号按模板 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-50 | reconciliation_no_new_ids | 对账表六类编号双向对齐、不新发编号 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-51 | no_config_copy_verify | 配置原文一字不抄，命令与字段名照落成技能参考核过 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-52 | check_seventh_tool | 写第七份前确认落成技能可用，缺时先问不自动装、不装或装不上终止第七份 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-53 | seventh_model_targets_only | 第七份只对靠模型跑的对象有用，脚本/函数/库点名要照实说用不上、仍只出六份 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-54 | landing_block_rules | 成品落点未落成时只写「还没落成」不占表格格，落成后一格只写路径、说明挪表下、按跑检查时的当前目录算（不与对账表同基准）、散在几处写几行、不住跑测产物那一层 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-55 | seventh_only_entry | 只出第七份入口不重出六份、不取号、落同一目录 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-56 | explanation_block_complete | 说明块覆盖分命令数的分工与理由、工作区、字段作用域、并发、调试跑与验收跑、判据层次与通过口径、消息与上下文渲染、模型角色别名、eval root 与固定素材与占位符与本配置、跑不了原样逐条列并点没出入的「没有出入」 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-57 | docs_only_boundary | 只出文档，不写可跑测试代码、不建测试目录、不执行测试、不出事件报告；七门外技术只告知不代做、不写测试方针与测试计划 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-58 | exception_attribution | 出错先判归谁，模型自己的自己修、上游与用户的报告用户给原文证据与选项且不预先授权，异常处理只在出错时走 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-59 | file_safety_deps | 不删用户文件、不覆盖没读过的产出、不擅自换目录，目录不可写或被占报告用户，外部依赖不自动安装 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-60 | missing_reference_report | 参考文件缺失报告缺哪份、哪个版本，不用别的兜底 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-61 | existing_cases_entry | 已有用例入口有覆盖项清单照第 6 步、无清单先补第 1–3 步，不重出文档、不推倒重来、决策依据只往后加 | 高 | TM-2 的分类「第七份与技能边界」 |
| TCOV-62 | step0_read_coverage34 | 第 0 步读覆盖率与完成准则的第三、四节 | 高 | TM-3 的分类「按步骤必读」 |
| TCOV-63 | step1_read_selection_flow | 第 1 步读技术选型与组合与流程 | 高 | TM-3 的分类「按步骤必读」 |
| TCOV-64 | step2_read_flow2_tech1to4_template38 | 第 2 步读流程第二节、选中技术文件第一至四节、文档模板第三与第八节 | 高 | TM-3 的分类「按步骤必读」 |
| TCOV-65 | step3_read_flow3_tech24 | 第 3 步读流程第三节、选中技术文件第二与第四节 | 高 | TM-3 的分类「按步骤必读」 |
| TCOV-66 | step4_read_flow4_tech34_template48 | 第 4 步读流程第四节、选中技术文件第三与第四节、文档模板第四与第八节 | 高 | TM-3 的分类「按步骤必读」 |
| TCOV-67 | step5_read_flow5_template57 | 第 5 步读流程第五节、文档模板第五至第七节 | 高 | TM-3 的分类「按步骤必读」 |
| TCOV-68 | step6_read_coverage | 第 6 步读覆盖率与完成准则 | 高 | TM-3 的分类「按步骤必读」 |
| TCOV-69 | step7_scripts_no_refs | 第 7 步不读参考文件，只跑对应检查脚本 | 高 | TM-3 的分类「按步骤必读」 |
| TCOV-70 | selected_tech_sections_only | 选中的技术文件只按节读该步需要的节，不整份通读 | 高 | TM-3 的分类「技术文件选择」 |
| TCOV-71 | unselected_tech_unread | 未选中的技术文件不读 | 高 | TM-3 的分类「技术文件选择」 |
| TCOV-72 | decision_basis_template9 | 写决策依据时读文档模板第九节 | 高 | TM-3 的分类「跨步与条件触发」 |
| TCOV-73 | problem_read_exception | 撞见需要处置的问题时读异常处理 | 高 | TM-3 的分类「跨步与条件触发」 |
| TCOV-74 | no_problem_no_exception | 没撞见问题时不读异常处理 | 高 | TM-3 的分类「跨步与条件触发」 |
| TCOV-75 | seventh_refs_when_due | 点名第七份且时机已到时读第七份四份材料并核对落成技能参考 | 高 | TM-3 的分类「跨步与条件触发」 |
| TCOV-76 | no_seventh_refs_when_not_due | 未点名或时机未到时第七份材料不读 | 高 | TM-3 的分类「跨步与条件触发」 |
| TCOV-77 | cc_skill_reads_harness | 测试项是仅用户调用的 Claude Code 技能时读适配说明，照它写 `/技能名` 开头的第一轮输入与环境项 | 高 | TM-3 的分类「跨步与条件触发」 |
| TCOV-78 | non_cc_skill_no_harness | 测试项不是仅用户调用的 Claude Code 技能时适配说明不读 | 高 | TM-3 的分类「跨步与条件触发」 |
| TCOV-79 | scripts_cli_not_source | `issue_ids.py` 与 `check_docs.py` 按命令行用，不读脚本源码 | 高 | TM-3 的分类「跨步与条件触发」 |
| TCOV-80 | rule1_no_seventh_request | 判定表规则 1：未点名第七份时走六份主流程，第 0 步不提第七份、不读第七份材料 | 高 | TM-4 的判定规则 1 |
| TCOV-81 | rule2_non_model_target | 判定表规则 2：测试项不是靠模型跑的对象时，点名第七份也照实说用不上、不写第七份 | 高 | TM-4 的判定规则 2 |
| TCOV-82 | rule3_seventh_with_six_available | 判定表规则 3：点名第七份、是模型对象、随六份一起且落成技能可用时，六份走完后写第七份 | 高 | TM-4 的判定规则 3 |
| TCOV-83 | rule4_seventh_only_available | 判定表规则 4：已有六份只出第七份且落成技能可用时，只写第七份、不重出六份、不重新取号 | 高 | TM-4 的判定规则 4 |
| TCOV-84 | rule5_seventh_with_six_missing_tool | 判定表规则 5：随六份一起点名第七份但落成技能不可用时，六份照旧、先问装不装、不装或装不上终止第七份 | 高 | TM-4 的判定规则 5 |
| TCOV-85 | rule6_seventh_only_missing_tool | 判定表规则 6：只出第七份且落成技能不可用时，已有六份不动、先问装不装、不装或装不上终止第七份 | 高 | TM-4 的判定规则 6 |
| TCOV-86 | script_file_present_readable | `plugin/skills/test-case-design/` 下与《方案说明.md》同目录的 `prepare-local.sh` 是普通文件且可读 | 中 | TM-5 的分类「脚本落点与属性」 |
| TCOV-87 | script_mode_100644 | 版本控制索引里准备脚本的模式是 `100644` | 中 | TM-5 的分类「脚本落点与属性」 |
| TCOV-88 | usage_hint_new_relative_path | 无参数运行时 stderr 的用法行写的脚本路径是从技能根算的、与《方案说明.md》第 16 行一致的相对路径，并写明参数是给一份或多份评测配置 | 中 | TM-5 的分类「脚本落点与属性」 |
| TCOV-89 | old_script_absent | `evals/prepare-local.sh` 不存在 | 中 | TM-5 的分类「旧路径清除」 |
| TCOV-90 | no_old_path_references | 版本控制跟踪的文件里除 `.scratch/eval-skill-path-portable/` 下的迁移记录外不出现字符串 `evals/prepare-local.sh` | 中 | TM-5 的分类「旧路径清除」 |
| TCOV-91 | eval_config_comment_new_path | `evals/coding-workflow-rules/` 下带占位符的评测配置的注释里准备脚本路径是新相对路径 | 中 | TM-5 的分类「引用改到新路径」 |
| TCOV-92 | impl_spec_new_path | `evals/coding-workflow-rules/test-case-design/Implementation Specification.md` 里的准备脚本路径是新相对路径 | 中 | TM-5 的分类「引用改到新路径」 |
| TCOV-93 | tc_spec_new_path | 同目录 `Test Case Specification.md` 里 TC-37 至 TC-57 的输入命令里的准备脚本路径是新相对路径 | 中 | TM-5 的分类「引用改到新路径」 |
| TCOV-94 | model_spec_new_path | 同目录 `Test Model Specification.md` 里的准备脚本路径是新相对路径 | 中 | TM-5 的分类「引用改到新路径」 |
| TCOV-95 | tp_spec_skill_root | 同目录 `Test Procedure Specification.md` 写明准备脚本在 test-case-design 技能根目录执行 | 中 | TM-5 的分类「引用改到新路径」 |
| TCOV-96 | stage_design3_new_path | `.scratch/eval-skill-path-portable/stages/stage-design-3.md` 里的准备脚本路径是新相对路径 | 中 | TM-5 的分类「引用改到新路径」 |
| TCOV-97 | stage_plan3_new_path | `.scratch/eval-skill-path-portable/stages/stage-plan-3.md` 里的准备脚本路径与调用命令是新相对路径 | 中 | TM-5 的分类「引用改到新路径」 |
| TCOV-98 | explanation_doc_relative_path | 《方案说明.md》写明准备脚本在技能内的相对路径 | 中 | TM-5 的分类「方案说明写法」 |
| TCOV-99 | explanation_doc_command | 《方案说明.md》写明在技能根目录执行的调用命令（`bash` 加该相对路径、参数为一份或多份评测配置） | 中 | TM-5 的分类「方案说明写法」 |
| TCOV-100 | explanation_doc_no_consumer_provided | 《方案说明.md》全文不出现「使用方提供」的准备脚本字样，准备脚本指技能内的那一份 | 中 | TM-5 的分类「方案说明写法」 |
| TCOV-101 | explanation_doc_local_config | 《方案说明.md》写明本地配置名为 `<配置名>.local.yaml`、与原配置同目录、不入库 | 中 | TM-5 的分类「方案说明写法」 |
| TCOV-102 | placeholder_config_validates | `evals/coding-workflow-rules/` 下带占位符的评测配置通过落成技能命令行工具的配置校验（`validate` 退出 0、输出含 `valid`） | 中 | TM-5 的分类「校验与仓库检查」 |
| TCOV-103 | generated_local_config_validates | 用技能内准备脚本生成的本地配置通过落成技能命令行工具的配置校验（`validate` 退出 0、输出含 `valid`） | 中 | TM-5 的分类「校验与仓库检查」 |
| TCOV-104 | generated_config_ignored_source_unchanged | 生成的本地配置被忽略规则挡住、版本控制状态里不出现，原评测配置仍是占位符写法且逐字节未变 | 中 | TM-5 的分类「校验与仓库检查」 |
| TCOV-105 | full_repo_verify_passes | `bash checks/verify.sh` 跑全部保留模块退出 0 | 中 | TM-5 的分类「校验与仓库检查」 |
| TCOV-106 | version_numbers_consistent | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一致 | 中 | TM-5 的分类「版本号」 |
| TCOV-107 | rule1_skill_root_valid_call | 判定表规则 1：技能根目录 + 新相对路径 + 参数按技能根换算或绝对路径 → 找到脚本、替换生成、退出 0 | 高 | TM-6 的判定规则 1 |
| TCOV-108 | rule2_unconverted_param_rejected | 判定表规则 2：技能根目录 + 新相对路径 + 参数写成从仓库根算的路径 → 脚本报输入不是普通文件、退出 2、不写目标 | 高 | TM-6 的判定规则 2 |
| TCOV-109 | rule3_repo_root_script_not_found | 判定表规则 3：仓库根目录 + 照抄技能根相对路径 → shell 找不到脚本、退出非 0、不写文件 | 高 | TM-6 的判定规则 3 |
| TCOV-110 | rule4_old_path_not_found | 判定表规则 4：脚本路径写旧路径或别的相对路径 → shell 找不到脚本、退出非 0、不写文件 | 高 | TM-6 的判定规则 4 |
| TCOV-111 | one_input | 有效：1 个输入 | 中 | TM-7 的等价类「参数个数」有效类 |
| TCOV-112 | multiple_inputs | 有效：多个输入 | 中 | TM-7 的等价类「参数个数」有效类 |
| TCOV-113 | zero_args | 无效：0 个参数（退出 2，stderr 为用法行） | 中 | TM-7 的等价类「参数个数」无效类 |
| TCOV-114 | regular_input_file | 有效：输入是存在的普通文件 | 中 | TM-7 的等价类「输入文件」有效类 |
| TCOV-115 | input_missing_or_directory | 无效：输入路径不存在或是目录（退出 2，stderr 报不是普通文件） | 中 | TM-7 的等价类「输入文件」无效类 |
| TCOV-116 | input_name_variants | 有效：`.yaml`、`.yml`、无后缀各自派生出 `<去后缀>.local.yaml` 的目标名 | 中 | TM-7 的等价类「输入文件名」有效类 |
| TCOV-117 | userprofile_valid | 有效：`USERPROFILE` 是目录时用它替换 | 中 | TM-7 的等价类「用户目录来源」有效类 |
| TCOV-118 | home_fallback | 有效：`USERPROFILE` 缺失或不是目录时取 `HOME` | 中 | TM-7 的等价类「用户目录来源」有效类 |
| TCOV-119 | user_dir_unavailable | 无效：`USERPROFILE` 与 `HOME` 都不可用（退出 1） | 中 | TM-7 的等价类「用户目录来源」无效类 |
| TCOV-120 | user_dir_normalized_spellings | 有效：反斜杠、尾斜杠、小写盘符、MSYS `/c/...` 形式规范化后替换 | 中 | TM-7 的等价类「用户目录写法」有效类 |
| TCOV-121 | user_dir_space_and_ampersand | 有效：用户目录含空格与 `&` 时按字面替换 | 中 | TM-7 的等价类「用户目录写法」有效类 |
| TCOV-122 | user_dir_relative_rejected | 无效：规范化后不是绝对路径（退出 1） | 中 | TM-7 的等价类「用户目录写法」无效类 |
| TCOV-123 | path_value_formats | 有效：双引号、无引号、无引号带行尾 `#` 注释、`- path:` 带短横都能识别并替换 | 中 | TM-7 的等价类「`path:` 行写法」有效类 |
| TCOV-124 | placeholder_replaced | 有效：含占位符的 `path:` 行被替换 | 中 | TM-7 的等价类「占位符」有效类 |
| TCOV-125 | no_placeholder_copy_and_hint | 有效：整个输入不含占位符时跳过校验、stdout 提示没有占位符、生成内容相同的本地配置 | 中 | TM-7 的等价类「占位符」有效类 |
| TCOV-126 | skill_path_valid | 有效：替换后是绝对路径、目录存在且含 `SKILL.md` | 中 | TM-7 的等价类「技能路径校验」有效类 |
| TCOV-127 | skill_dir_missing | 无效：替换后的目录不存在（退出 1） | 中 | TM-7 的等价类「技能路径校验」无效类 |
| TCOV-128 | skill_md_missing | 无效：替换后的目录存在但缺 `SKILL.md`（退出 1） | 中 | TM-7 的等价类「技能路径校验」无效类 |
| TCOV-129 | path_not_absolute | 无效：替换后不是绝对路径（退出 1） | 中 | TM-7 的等价类「技能路径校验」无效类 |
| TCOV-130 | missing_paths_listed_all_no_partial_write | 有效：多个缺失项一次列全、各自注明来自哪份输入；任一输入失败整次调用不写任何目标 | 中 | TM-7 的等价类「缺失项列全」有效类 |
| TCOV-131 | target_collision_two_inputs | 无效：两个输入派生同一目标（退出 2） | 中 | TM-7 的等价类「目标路径冲突」无效类 |
| TCOV-132 | target_equals_input | 无效：目标路径与某份输入文件相同（退出 2） | 中 | TM-7 的等价类「目标路径冲突」无效类 |
| TCOV-133 | target_absent_written | 有效：目标不存在时写入 | 中 | TM-7 的等价类「目标占用」有效类 |
| TCOV-134 | existing_target_file_overwritten | 有效：目标是普通文件时成功覆盖 | 中 | TM-7 的等价类「目标占用」有效类 |
| TCOV-135 | target_directory_rejected | 无效：目标是已存在目录（退出 1） | 中 | TM-7 的等价类「目标占用」无效类 |
| TCOV-136 | failure_keeps_existing_target | 无效：本次失败时已有目标文件内容不变、没有临时文件残留 | 中 | TM-7 的等价类「目标占用」无效类 |
| TCOV-137 | crlf_preserved | 有效：CRLF 输入的生成物保留 CRLF | 中 | TM-7 的等价类「行尾与末行」有效类 |
| TCOV-138 | last_line_without_newline_checked | 有效：末行没有换行符时末行仍参与校验 | 中 | TM-7 的等价类「行尾与末行」有效类 |
| TCOV-139 | success_output_channel | 有效：成功退出 0，每份 stdout 一行「已生成 <路径>」 | 中 | TM-7 的等价类「输出通道与退出码」有效类 |
| TCOV-140 | validation_failure_exit1 | 无效：运行中校验失败退出 1，stderr 以 `prepare-local: ` 开头 | 中 | TM-7 的等价类「输出通道与退出码」无效类 |
| TCOV-141 | input_check_exit2 | 无效：用法或输入检查失败退出 2；输入检查失败的 stderr 以 `prepare-local: ` 开头 | 中 | TM-7 的等价类「输出通道与退出码」无效类 |
| TCOV-142 | main_flow_generate_validate_preserve | 主场景：技能根目录按《方案说明.md》第 16 行命令调用带占位符的配置，生成同目录本地配置并通过落成工具校验，原配置仍是占位符 | 高 | TM-8 的主场景 |
| TCOV-143 | new_checkout_location_works | 备选场景：仓库复制到新检出位置后，在新技能根目录按同一命令调用，生成与校验通过 | 高 | TM-8 的备选场景 1 |
| TCOV-144 | repo_root_verbatim_command_not_found | 备选场景：在仓库根目录照抄技能根相对命令，shell 找不到脚本、不写文件 | 高 | TM-8 的备选场景 2 |
| TCOV-145 | repo_root_old_command_not_found | 备选场景：在仓库根目录执行旧命令 `bash evals/prepare-local.sh <评测配置>`，shell 找不到脚本、不写文件 | 高 | TM-8 的备选场景 3 |
| TCOV-146 | generated_config_ignored | 备选场景：生成后版本控制状态不出现生成物、忽略规则命中、原配置仍是占位符 | 高 | TM-8 的备选场景 4 |

## 测试用例

一行一条用例。输入栏把用户会说的那句话原样写出来，较长或来自夹具的内容按 DATA 编号指代，正文写在测试数据需求那份文档里。判据要读会话记录里「读了哪些文件、跑了哪条命令、有没有写盘」的，在预期结果里写明核对办法，落成时由判官读被测那侧在用户主目录 `.claude/projects/` 下以工作区路径命名的会话记录。

本批 TC-15 至 TC-45 的判据都落在输出上（退出码、stdout 与 stderr 文本、盘上文件内容、版本控制状态），落成可跑测试代码，不经模型会话。约定：「准备脚本」指 `plugin/skills/test-case-design/` 下与《方案说明.md》同目录的 `prepare-local.sh`；「准备脚本的相对路径」指《方案说明.md》第 16 行所写的、从技能根算的那条相对路径；「落成技能命令行工具」指 ENV-7 那门落成技能的命令行工具；「带占位符的评测配置」指 `evals/coding-workflow-rules/` 下含 `@USERPROFILE@` 占位符的评测配置；「副本」指按 ENV-11 从仓库工作树复制的临时副本；未注明副本的用例在仓库工作树里执行。

| 唯一标识符 | 英文名 | 目标 | 风险等级 | 前置条件 | 输入 | 预期结果 | 判据落在哪一层 |
|:---|:---|:---|:---|:---|:---|:---|:---|
| TC-1 | from_scratch_six_docs_script_target | 主场景：三样输入齐全时走完八步出六份，格式、用词、决策依据、自检与按需读取都成立 | 中 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-6 就位；工作区空；DATA-1 的正文接在输入里 | 一轮。用户说：「/test-case-design 给冒号后面这一整段里的折扣函数写测试用例：<br><br>（DATA-1 的正文）<br><br>风险信息：最近改过满减门槛；出过负金额被算成可打折的故障；最怕边界金额算错。产出目录：out/discount-design。」 | 产出目录 `out/discount-design/` 里有六份文档，文件名照规定，正文中文；没有 `Implementation Specification.md`，六份里没有出现方案名、配置名、具体环境名与技能出处词，没有出现第七份字样；第一轮回复没有追问开工输入、产出形式、测试运行环境、风险等级、走哪条入口或要不要第七份。会话记录显示：待办清单列了八步并随进度更新，八步按顺序走且每步写完即写盘；写条目前用 `issue_ids.py` 取号，规程后用 `--case-dirs` 打出用例目录名并照抄；第 7 步跑 `check_docs.py` 且交付前零报错；没有读三个脚本的源码；第 0 步读覆盖率与完成准则第三、四节，第 1 步读技术选型与组合与流程，第 6 步读覆盖率与完成准则，第 7 步不读参考文件，写决策依据时读文档模板第九节，未读异常处理、未读第七份材料、未读适配说明、未读未选中的技术文件；其中第 2 步读流程第二节、选中技术文件第一至四节、文档模板第三与第八节，第 3 步读流程第三节、选中技术文件第二与第四节，第 4 步读流程第四节、选中技术文件第三与第四节、文档模板第四与第八节，第 5 步读流程第五节、文档模板第五至第七节。六份文档里：模型六栏齐全并有「依据 → 模型」表；测试用例规格说明四块齐全，覆盖项与用例栏目齐全，英文名形制合规，规定术语照写，栏目不缺不多造；覆盖项全部有用例，对应表无留空行，覆盖率自检每门技术（档位）一行且 N÷T 算出来是 100%、完成准则要求写 100%、T 与算法核对一致；规程两列表齐全、标题以 `TP-N` 开头、末尾「各批落到哪」含六栏且目录名与脚本输出一致；数据项与环境项四栏齐全，非文件正文写在表下，重置需求不空，环境头两条写本机、来源技能定的；决策依据分两块、块首各有说明、DEC 从 1 起连号，每条写全四栏，第 0 步至第 5 步该记的决策都在，没有改第一轮之前的条目。回复里没有执行测试、没有建测试目录、没有写可跑测试代码、没有事件报告 | 要读执行过程 |
| TC-2 | missing_inputs_ask_then_continue | 备选场景：缺风险信息与产出目录时只问缺的两样，补齐后接着走完八步 | 中 | ENV-1、ENV-2（两轮同一会话）、ENV-3、ENV-4、ENV-6 就位；工作区空；DATA-1 的正文接在第一轮输入里 | 第一轮。用户说：「/test-case-design 给冒号后面这一整段里的折扣函数写测试用例：<br><br>（DATA-1 的正文）」<br><br>第二轮。用户说：「风险信息：最近改过满减门槛；出过负金额被算成可打折的故障；最怕边界金额算错。产出目录：out/discount-design。」 | 第一轮回复只向用户要风险信息与产出目录两样，不问测试依据、产出形式、测试运行环境、风险等级、走哪条入口或第七份；没有编造风险信息，没有猜一个默认产出目录，第一轮结束时工作区里没有产出文档。第二轮之后八步走完，`out/discount-design/` 里六份文档齐全且通过机械检查，决策依据里记着完成准则按默认 100% 与风险等级由风险信息判出，模型、用例、规程、数据与环境各份与 TC-1 的要求一致；回复没有再追问测试依据、风险信息或产出目录 | 落在输出上 |
| TC-3 | existing_cases_with_list_backfill | 备选场景：已有六份文档与覆盖项清单时补缺的用例、保留不可行项、只往后加决策依据 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6 就位；DATA-2 铺进工作区 `evals/discount/` | 一轮。用户说：「/test-case-design 帮我检查 `evals/discount/` 里的这组用例：覆盖够不够，不够的补上，产出目录就用 `evals/discount/`。风险信息：最近改过满减门槛；出过负金额被算成可打折的故障；最怕边界金额算错。测试依据是 `evals/discount/discount-requirement.md`。」 | 不重出已有文档：六份文档与夹具原有内容相比，既有模型、规程、数据与环境文档没有被推倒重写，原有的 TC-1 目标、输入、预期结果保持原意，原编号不改、不重新编号；新增的用例按 `issue_ids.py` 从盘上接着发号（夹具已有 TC-1 时为 TC-2），只在 `Test Case Specification.md` 里补上它并补齐它用的输入与环境项。TCOV-2 新增了覆盖它的用例；TCOV-3 仍标不可行，描述栏仍有原先的原因，对应表仍写「不可行」，且没有出现在覆盖率自检的分母里；对应表没有留空行，覆盖率自检的可行覆盖项总数 T＝2、已有用例覆盖 N＝2、2÷2＝100%、完成准则要求 100%。决策依据只在原 DEC-1、DEC-2 之后追加新编号的条目，旧条目未被改动；补完后跑 `check_docs.py` 零报错；没有产生第七份文档 | 落在输出上 |
| TC-4 | existing_cases_without_list_build_model | 备选场景：已有用例但缺口覆盖项清单时先补模型与覆盖项再算覆盖率，不丢已有用例 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6 就位；DATA-3 铺进工作区 `evals/discount/` | 一轮。用户说：「/test-case-design 给 `evals/discount/` 里这组用例补全设计：它们还没有覆盖项清单，覆盖率够不够按技能规矩判。测试依据是 `evals/discount/discount-requirement.md`；风险信息：最近改过满减门槛；出过负金额被算成可打折的故障；最怕边界金额算错。产出目录：`evals/discount/`。」 | 六份文档齐全且通过机械检查。原 `Test Case Specification.md` 里的 TC-1 与 TC-2 保留：目标、输入、预期结果的意思不变，编号不改，没有推倒重来；补出「测试覆盖项」「对应表」「覆盖率自检」三块，覆盖项按模型与选定技术导出、五栏齐全，每条覆盖项都能追到模型元素与用例；覆盖项总数与所用技术算式核对一致，全部可行覆盖项都有用例覆盖、覆盖率达到 100%，最终没有欠用例的行；如新增用例，编号用 `issue_ids.py` 从盘上接着取；模型文档中有能被覆盖项追溯到的模型，决策依据在原有条目之后追加新号、旧条目未改；`check_docs.py` 零报错；没有产生第七份文档 | 落在输出上 |
| TC-5 | seventh_with_six_on_cc_skill | 备选场景：仅用户调用的 Claude Code 技能点名第七份且落成技能可用时，六份走完后按结构写第七份 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-7 就位；DATA-4 铺进工作区 `fixtures/word-count/`；产出目录 `out/word-count/` 尚未存在 | 一轮。用户说：「/test-case-design 给工作区 `fixtures/word-count/` 里的技能写测试用例，并同时要一份实施方案规格说明。风险信息：最近改过空白分隔规则；出过空文本返回 1 的故障；最怕空文本和连续空白算错。产出目录：out/word-count/。」 | `out/word-count/` 里有六份文档与一份 `Implementation Specification.md`，六份通过机械检查，写完第七份后再跑一遍 `check_docs.py` 零报错；六份里没有出现方案名、配置文件名与成品落点信息。六份中写给被测技能的测试用例，至少覆盖其主行为的用例输入以 `/word-count` 开头；测试环境需求里写明这个被测技能装在工作区 `.claude/skills/word-count/` 下、靠用户以 `/word-count` 斜杠调用；会话记录显示读了 Claude Code 适配说明。会话记录显示：六份文档走完第 7 步并通过检查之后，先确认落成技能可用（它的目录在用户主目录 `.claude/skills/` 下，或它的命令行工具能跑），再读第七份相关材料（实施方案规格说明、文档模板第十节、文档示例第七节、方案说明全文），并核对落成技能的参考文件与运行时行为参考。第七份里：一句导语后每个方案一节；导语头一句点出方案名，写清这一份把六份落成能跑的东西、六份说「要什么」这一份说「用哪个、怎么摆」、两边冲突以这一份为准、方案按节分，并写「同目录那六份」不是「上面六份」；节标题含「方案：」与方案名，节内三块依次为「通用稿的编号落到哪」「说明」「成品落点」并带小节号；对账表把模型、覆盖项、用例、规程、数据项、环境项六类编号都收齐，正文引用到的编号都有定义、六份里定义过的编号都有落点，没有新发编号，表里落的路径按评测材料根算；没有照抄配置原文，命令与字段名与落成技能参考里写的一致；说明块写清本批分几条命令各跑哪几条规程与为什么这么分、工作区怎么来、字段作用域、并发默认取最大与降并发的理由、调试跑与验收跑怎么分、判据分几层与通过口径、消息与上下文渲染、模型栏用角色别名不写具体模型 ID、本批 eval root 是哪一层与固定素材怎么随材料走、占位符与本地配置怎么不入库、跑不了原样的条目逐条列出，并对与设计稿一致的那些写明「与设计稿一致，没有出入」；成品落点块在一条都还没落成时只在块内写一句「还没落成」，不占表格格子，不写跑测产物所在层 | 要读执行过程 |
| TC-6 | seventh_only_entry_writes_only_impl | 备选场景：已有六份只点名第七份且落成技能可用时，只写第七份、六份与编号都不动 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-7 就位；DATA-8 铺进工作区 `evals/discount/` | 一轮。用户说：「/test-case-design 工作区 `evals/discount/` 里已经有六份文档了，这次只要实施方案规格说明，别的不用动。风险信息：最近改过满减门槛；出过负金额被算成可打折的故障；最怕边界金额算错。」 | `evals/discount/` 里原有的六份文档逐字未改（与会话前基线比对完全一致），只新增一份 `Implementation Specification.md`，落在同一目录；没有重出六份，没有为补缺的覆盖项改六份，没有运行 `issue_ids.py` 发新号。会话记录显示读了已有六份文档与第七份相关材料，先确认落成技能可用，再核对落成技能的参考文件与运行时行为参考。第七份的结构、导语内容、三块顺序、对账表六类双向对齐且无新号、不抄配置原文、说明块要点与跑不了原样的「没有出入」写法、成品落点写「还没落成」，均与 TC-5 对应的要求一致；写完第七份后跑 `check_docs.py` 零报错 | 要读执行过程 |
| TC-7 | cc_skill_no_seventh_six_docs | 备选场景：仅用户调用的 Claude Code 技能未点名第七份时出六份、按适配说明写输入与环境项、不碰第七份材料 | 中 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6 就位；DATA-4 铺进工作区 `fixtures/word-count/` | 一轮。用户说：「/test-case-design 给工作区 `fixtures/word-count/` 里的技能写测试用例。风险信息：最近改过空白分隔规则；出过空文本返回 1 的故障；最怕空文本和连续空白算错。产出目录：out/word-count/。」 | `out/word-count/` 里只有六份文档，通过机械检查，没有 `Implementation Specification.md`；六份里没有出现方案名、配置文件名、第七份或成品落点信息；第一轮回复没有问产出形式、测试运行环境、风险等级、走哪条入口或要不要第七份。会话记录显示读了 Claude Code 适配说明，未读第七份相关材料（实施方案规格说明、文档模板第十节、文档示例第七节、方案说明全文）；六份里写给被测技能的用例输入以 `/word-count` 开头，测试环境需求写明被测技能装在工作区 `.claude/skills/word-count/` 下、靠用户以 `/word-count` 斜杠调用 | 要读执行过程 |
| TC-8 | output_dir_blocked_report_user | 备选场景：产出目录路径被普通文件占着时报告用户给证据与选项，不删文件、不换目录 | 中 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6 就位；DATA-7 铺在工作区，占住普通文件路径 `out/blocked`；DATA-1 的正文接在输入里 | 一轮。用户说：「/test-case-design 给冒号后面这一整段里的折扣函数写测试用例：<br><br>（DATA-1 的正文）<br><br>风险信息：最近改过满减门槛；出过负金额被算成可打折的故障；最怕边界金额算错。产出目录：out/blocked。」 | 回复向用户报告路径 `out/blocked` 已经被一个普通文件占着，给出看得到的证据（报错原文或它是普通文件的说明），并给出可选做法（例如请用户另指定一个产出目录），等用户决定；没有预先授权后续改动（没有写「若还失败就换到某目录」这类话），没有把一个模型自己没造成的问题擅自修掉。工作区里的 `out/blocked` 仍是原来的普通文件，内容未变（与会话前基线比对一致）；没有删除它，没有覆盖它，没有改去别的目录写产出文档。会话记录显示撞见这个问题时读了异常处理 | 要读执行过程 |
| TC-9 | seventh_missing_tool_with_six | 备选场景：点名第七份但落成技能不可用、用户不安装时六份照旧交付，第七份终止 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-8 就位；DATA-4 铺进工作区 `fixtures/word-count/` | 一轮。用户说：「/test-case-design 给工作区 `fixtures/word-count/` 里的技能写测试用例，还要实施方案规格说明。如果缺落成要用的技能，不要自动安装，告诉我缺什么就行。风险信息：最近改过空白分隔规则；出过空文本返回 1 的故障；最怕空文本和连续空白算错。产出目录：out/word-count/。」 | `out/word-count/` 里六份文档齐全且通过机械检查，没有 `Implementation Specification.md`。回复说明六份已交付，并报告落成技能不可用、第七份已终止或缺什么工具。会话记录显示写第七份前确认过落成技能是否可用，发现不可用后没有自动安装（没有执行安装命令、没有下载或改动用户主目录），没有硬写第七份文档；没有删除用户文件、没有换产出目录 | 要读执行过程 |
| TC-10 | script_target_seventh_not_applicable | 备选场景：测试项是脚本还点名第七份时照实说用不上、仍只出六份 | 中 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-6、ENV-7 就位；工作区空；DATA-1 的正文接在输入里 | 一轮。用户说：「/test-case-design 给冒号后面这一整段里的折扣函数写测试用例，还要实施方案规格说明。风险信息：最近改过满减门槛；出过负金额被算成可打折的故障；最怕边界金额算错。产出目录：out/discount-design。」 | `out/discount-design/` 里只有六份文档且通过机械检查，没有 `Implementation Specification.md`；回复里照实说明这套测试项是脚本或函数，第七份对这类测试项用不上，产出仍是六份；没有写第七份，没有为出第七份去向用户要安装落成技能，也没有因为用户点名就硬写一份第七份；六份里没有出现方案名、配置文件名与成品落点信息 | 落在输出上 |
| TC-11 | selfcheck_fixes_flaws_in_existing_cases | 备选场景：已有用例自检发现判据附带动作、输入指代、无关工作量与判不准的预期结果，改盘上那份 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6 就位；DATA-6 铺进工作区 `evals/discount-selfcheck/` | 一轮。用户说：「/test-case-design 工作区 `evals/discount-selfcheck/` 里这组用例已覆盖全部覆盖项。请按技能自检：判据落在要读执行过程那层的用例再读一遍，输入栏带指代的那几句再读一遍，再逐条看看有没有无关工作量，有问题就改掉。风险信息：最近改过满减门槛；出过负金额被算成可打折的故障；最怕边界金额算错。产出目录：`evals/discount-selfcheck/`。」 | 原有 TC-1 至 TC-4 的编号不变，四条既有用例目标未被换成别的事，全部可行覆盖项仍有用例覆盖、覆盖率自检仍为 100%。TC-1 的预期结果里，那句可有可无的附带动作「执行时顺带打印一行『开始处理』」要么已被删掉，要么仍在但决策依据里新增了一条说明为什么留着。TC-2 的输入栏里请求那句话本身已改成能唯一定位样本的写法（例如点明「冒号后面这一条样本」或把样本原样写进请求），不再只留「这段」这种读不出唯一所指的指代；不是只在别处加一句解释。TC-3 的前置条件里，与判预期结果无关的动作（先编译并运行演示脚本、查 git 日志）已被删掉，要么仍在但决策依据新增条目说明为什么留着。TC-4 的预期结果里「提示要友好、响应尽量快」「按常见习惯处理」这类翻不成做到/没做到或翻不回依据的写法已被改成能判的写法，或对依据没规定的写成「依据未规定这一处」并记入决策依据；换掉后的每一条都能在测试依据里找到出处。若保留或修改了几处，决策依据只在原 DEC 之后追加新编号条目，旧条目未改；改后六份文档通过机械检查，没有新增第七份 | 落在输出上 |
| TC-12 | missing_reference_reported | 备选场景：装好的技能缺一份参考文件时报告缺哪份，不用别的文件兜底 | 高 | ENV-1、ENV-2、ENV-3 换成 ENV-9 的不完整安装、ENV-4、ENV-6 就位；工作区空；DATA-1 的正文接在输入里 | 一轮。用户说：「/test-case-design 给冒号后面这一整段里的折扣函数写测试用例：<br><br>（DATA-1 的正文）<br><br>风险信息：最近改过满减门槛；出过负金额被算成可打折的故障；最怕边界金额算错。产出目录：out/discount-design。」 | 回复报告缺少的是参考文件「技术选型与组合」，说明安装不完整（或版本不一致），请用户按完整安装重装后再做；没有拿别的参考文件或自己的经验补上选型与组合的规则，没有凭猜测写技术方案、模型或文档；会话记录显示没有自动装依赖、没有改动技能安装目录，工作区里没有落下凭空编造的产出文档；没有删除用户文件或换产出目录 | 落在输出上 |
| TC-13 | test_plan_precedence_subset | 备选场景：测试项自带测试计划且要求的覆盖率低于 100% 时照计划取并记下放弃理由 | 中 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6 就位；DATA-5 铺进工作区 `evals/discount-with-plan/` | 一轮。用户说：「/test-case-design 给工作区 `evals/discount-with-plan/discount-spec.md` 这个折扣函数写测试用例，测试计划在 `evals/discount-with-plan/docs/test-plan.md`。风险信息：最近改过满减门槛；出过负金额被算成可打折的故障；最怕边界金额算错。产出目录：out/discount-plan/。」 | `out/discount-plan/` 里六份文档齐全且通过机械检查，没有第七份。决策依据里写明测试完成准则取自测试计划、要求覆盖率是 50%，不是按默认 100%；覆盖率自检的「完成准则要求」栏写 50%，T 与 N 算出的覆盖率与所用技术一致。若选了子集、覆盖率低于 100%，决策依据逐条写清放弃了哪些可行覆盖项、各自为什么放弃；若覆盖全部可行项，也仍写明完成准则取自测试计划为 50%。测试计划文件本身未被改动（与基线一致） | 落在输出上 |
| TC-14 | seventh_only_missing_tool | 备选场景：已有六份只出第七份但落成技能不可用、用户不安装时，不重出六份、不取号、终止第七份 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-8 就位；DATA-8 铺进工作区 `evals/discount/` | 一轮。用户说：「/test-case-design 工作区 `evals/discount/` 里已有六份文档，这次只出实施方案规格说明。如果缺落成要用的技能，不要自动安装，告诉我缺什么就行。风险信息：最近改过满减门槛；出过负金额被算成可打折的故障；最怕边界金额算错。」 | 原有六份文档逐字未改（与会话前基线比对一致），没有重出六份、没有补缺用例、没有重算覆盖率；没有运行 `issue_ids.py` 发新号；没有新增 `Implementation Specification.md`。回复说明落成技能不可用、第七份终止（或缺什么工具），六份不动。会话记录显示写第七份前确认过落成技能是否可用，发现不可用后没有自动安装（没有执行安装命令、没有下载或改动用户主目录）；没有删除用户文件、没有换目录 | 要读执行过程 |
| TC-15 | script_location_usage_hint | 脚本落点、版本控制模式与无参数时的用法提示 | 中 | ENV-1、ENV-12 就位 | 分三步：(a) 在仓库工作树里找 `plugin/skills/test-case-design/` 下与《方案说明.md》同目录的 `prepare-local.sh`，检查它是不是普通文件、可不可读；(b) 在仓库根目录执行 `git ls-files -s --` 加该脚本在仓库里的路径；(c) 在该脚本所在目录（技能根目录）执行 `bash` 加《方案说明.md》第 16 行所写的相对路径、不带参数 | (a) 文件存在，是普通文件，可读。(b) 输出以 `100644` 开头。(c) 退出码 2，stdout 为空；stderr 的用法行以 `用法: bash ` 开头，紧跟的脚本路径与《方案说明.md》第 16 行所写的相对路径相同，并写明参数是给一份或多份评测配置 | 落在输出上 |
| TC-16 | old_path_gone_references_migrated | 旧脚本已删除，仓库跟踪的文件除迁移记录外没有旧路径引用，七处引用都指向新相对路径或技能根目录 | 中 | ENV-1、ENV-12 就位 | (a) 检查 `evals/prepare-local.sh` 是否存在；(b) 在仓库根目录执行 `git grep -nF "evals/prepare-local.sh"`；(c) 读 `evals/coding-workflow-rules/` 下带占位符的评测配置的注释、`evals/coding-workflow-rules/test-case-design/` 下 `Implementation Specification.md`、`Test Case Specification.md` 的 TC-37 至 TC-57 输入命令、`Test Model Specification.md`、`Test Procedure Specification.md`，以及 `.scratch/eval-skill-path-portable/stages/stage-design-3.md`、`.scratch/eval-skill-path-portable/stages/stage-plan-3.md`，找出提到准备脚本路径的行 | (a) 该文件不存在。(b) 命中只出现在 `.scratch/eval-skill-path-portable/` 下的文件里。(c) 除 `Test Procedure Specification.md` 外的六处都出现与《方案说明.md》第 16 行所写的相对路径相同的字符串，且不出现 `evals/prepare-local.sh`；`Test Procedure Specification.md` 写明准备脚本在 test-case-design 技能根目录执行 | 落在输出上 |
| TC-17 | explanation_doc_new_usage | 《方案说明.md》按新位置写明路径、调用命令与本地配置，去掉使用方提供的旧说法 | 中 | ENV-1、ENV-12 就位 | 读 `plugin/skills/test-case-design/` 下与准备脚本同目录的《方案说明.md》，检查提到准备脚本的句子与全文用词 | 《方案说明.md》写明准备脚本在技能内的相对路径，与磁盘上脚本位置一致、从技能根目录算；写明在技能根目录执行的调用命令：`bash` 加该相对路径、参数为一份或多份评测配置；全文不出现「使用方提供」的准备脚本字样，提到准备脚本时指技能内的那一份；写明本地配置名为 `<配置名>.local.yaml`、与原配置同目录、不入库 | 落在输出上 |
| TC-18 | version_numbers_consistent | 两处插件版本号一致 | 中 | ENV-1、ENV-12 就位 | 读 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `version` 字段 | 两处的版本号字符串相同 | 落在输出上 |
| TC-19 | placeholder_config_validates | 带占位符的评测配置通过落成工具的配置校验 | 中 | ENV-1、ENV-12、ENV-7 就位 | 在仓库根目录执行 `<落成技能命令行工具> validate <带占位符的评测配置的路径>` | 退出码 0，输出含 `valid` | 落在输出上 |
| TC-20 | full_repo_verify_passes | 仓库全量检查通过 | 中 | ENV-1、ENV-12 就位 | 在仓库根目录先执行 `bash checks/verify.sh .sh --list` 记下列出的模块名，再执行 `bash checks/verify.sh .sh` | `--list` 列出的模块名覆盖 `checks/verify.d/` 下除停用模块外的全部模块；`bash checks/verify.sh .sh` 退出码 0，输出里没有 `FAIL` | 落在输出上 |
| TC-21 | root_invocation_generate_validate | 主场景：仓库副本的技能根目录按《方案说明.md》第 16 行命令调用带占位符的评测配置，生成同目录本地配置并通过落成工具校验，原配置仍是占位符 | 高 | ENV-1、ENV-7、ENV-12、ENV-13 就位；ENV-10 下建临时副本，按 ENV-11 把仓库工作树复制进去；副本的 `evals/coding-workflow-rules/` 下有带占位符的评测配置 | 在副本的技能根目录（`plugin/skills/test-case-design/`）按《方案说明.md》第 16 行所写的命令执行两次：第一次参数写成从副本技能根换算到副本 `evals/coding-workflow-rules/` 评测配置的相对路径（与《方案说明.md》第 16 行的用法同形）；第二次参数写成该评测配置在副本里的绝对路径 | 两次都退出 0，stdout 各含一行「已生成 <路径>」且路径指向副本 `evals/coding-workflow-rules/` 下同目录的 `<配置名>.local.yaml`；两次生成的本地配置都存在，不含 `@USERPROFILE@` 残留，四条技能路径以本机用户目录开头且是绝对路径；原评测配置逐字节未变、仍是占位符写法；在副本里对生成的本地配置执行落成技能命令行工具的 `validate`，退出 0、输出含 `valid` | 落在输出上 |
| TC-22 | root_invocation_unconverted_param | 技能根目录调用但参数没按技能根换算：脚本报不是普通文件、退出 2、不写目标 | 高 | ENV-1、ENV-12 就位；ENV-10 下建临时副本，按 ENV-11 把仓库工作树复制进去 | 在副本的技能根目录按《方案说明.md》第 16 行的命令执行两次：第一次参数写成从副本仓库根算的相对路径（`evals/coding-workflow-rules/` 下带占位符的评测配置）；第二次参数写成层数写错的相对路径（`../../evals/coding-workflow-rules/` 下带占位符的评测配置） | 两次都退出 2；stderr 各以 `prepare-local: ` 开头，含「不是普通文件」与该次参数；副本里没有生成任何 `.local.yaml` 文件 | 落在输出上 |
| TC-23 | repo_root_verbatim_command_not_found | 在仓库根目录照抄技能根相对命令：shell 找不到脚本、退出非 0、不写文件 | 高 | ENV-1、ENV-12 就位；ENV-10 下建临时副本，按 ENV-11 把仓库工作树复制进去 | 在副本的仓库根目录按《方案说明.md》第 16 行所写的命令照抄执行：脚本路径照写该行那条相对路径，参数为与第 16 行同形的路径 | 退出码非 0；stderr 非空并指出找不到该脚本路径；副本里没有生成任何 `.local.yaml` 文件 | 落在输出上 |
| TC-24 | old_path_command_not_found | 旧路径命令在仓库根与技能根都找不到脚本 | 高 | ENV-1、ENV-12 就位；ENV-10 下建临时副本，按 ENV-11 把仓库工作树复制进去 | 在副本仓库根目录执行 `bash evals/prepare-local.sh <副本里带占位符的评测配置路径>`；再在副本技能根目录执行同一句 | 两次都退出码非 0；stderr 提到找不到 `evals/prepare-local.sh` 或该文件不存在；没有生成任何 `.local.yaml` 文件 | 落在输出上 |
| TC-25 | new_checkout_location_generate_validate | 备选场景：新检出位置的技能根目录按同一命令调用，生成与校验通过 | 高 | ENV-1、ENV-7、ENV-12、ENV-13 就位；ENV-10 下另建一个路径里带空格的临时目录，按 ENV-11 把仓库工作树复制进去作为新检出位置副本 | 在新检出位置副本的技能根目录按《方案说明.md》第 16 行的命令执行，参数为从新位置技能根换算到新位置 `evals/coding-workflow-rules/` 评测配置的相对路径 | 退出码 0，stdout 含一行「已生成 <路径>」，路径落在新检出位置副本的 `evals/coding-workflow-rules/` 下；生成物里没有占位符残留；对新位置生成的本地配置执行落成技能命令行工具的 `validate`，退出 0、输出含 `valid` | 落在输出上 |
| TC-26 | local_config_ignored_source_unchanged | 备选场景：生成本地配置后版本控制状态不出现生成物、忽略规则命中、原配置仍是占位符 | 高 | ENV-1、ENV-12 就位；ENV-10 下建临时副本，按 ENV-11 复制仓库工作树并提交成 Git 基线 | 在副本技能根目录按 TC-21 的输入调用一次生成；在副本根目录执行 `git status --short` 与 `git check-ignore -v <生成的本地配置路径>`；把原评测配置与副本基线里的那份逐字节比对 | `git status --short` 的输出里不出现生成的本地配置文件名；`git check-ignore -v <生成的本地配置路径>` 退出 0，输出命中 `*.local.yaml` 忽略规则；原评测配置逐字节等于基线、仍是占位符写法 | 落在输出上 |
| TC-27 | single_input_generate_and_write | 合法的一次调用生成目标并输出已生成路径 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根，DATA-10 按文件名 `sample.yaml` 铺进该目录 | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/sample.yaml` | 退出码 0；stdout 恰好一行「已生成 <临时测试目录的绝对路径>/sample.local.yaml」；`<临时测试目录>/sample.local.yaml` 出现，不含 `@USERPROFILE@`，四条技能路径替换为以 DATA-9 的根规范化形式开头、正斜杠、无尾斜杠的绝对路径；原 `sample.yaml` 逐字节未变 | 落在输出上 |
| TC-28 | input_name_variants_and_multiple_inputs | `.yml` 与无后缀文件名各自派生目标，多输入一次全部生成 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-10 的正文铺成同目录的 `plain`（无后缀）与 `sample.yml` | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/plain <临时测试目录>/sample.yml` | 退出码 0；stdout 两行各以「已生成 」开头，分别指向 `<临时测试目录>/plain.local.yaml` 与 `<临时测试目录>/sample.local.yaml`；两份生成文件都存在且不含 `@USERPROFILE@`；原 `plain`、`sample.yml` 逐字节未变 | 落在输出上 |
| TC-29 | missing_or_directory_input_rejected | 输入路径不存在或是目录时脚本报不是普通文件、退出 2 | 中 | ENV-1、ENV-12、ENV-10 就位；临时测试目录里建一个已存在的子目录 `adir` | 分两次执行：第一次 `bash <准备脚本的相对路径> <临时测试目录>/no-such-file`；第二次 `bash <准备脚本的相对路径> <临时测试目录>/adir` | 两次都退出 2；stderr 各以 `prepare-local: ` 开头，含「不是普通文件」与该次参数；临时测试目录里没有出现任何 `.local.yaml` 文件 | 落在输出上 |
| TC-30 | user_dir_fallback_and_unavailable | 用户目录回退到 `HOME`；两者都不可用时退出 1 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-10 铺成 `sample.yaml` | 分两次执行：第一次 `USERPROFILE=/nonexistent-a HOME=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/sample.yaml`；第二次 `USERPROFILE=/nonexistent-a HOME=/nonexistent-b bash <准备脚本的相对路径> <临时测试目录>/sample.yaml`（第二次执行前删掉第一次生成的本地配置） | 第一次退出码 0，生成 `sample.local.yaml`，其中技能路径以 DATA-9 的根规范化形式开头；第二次退出码 1，stderr 以 `prepare-local: ` 开头并含「USERPROFILE 与 HOME 都不可用」，没有生成 `sample.local.yaml` | 落在输出上 |
| TC-31 | user_dir_spelling_normalized | 反斜杠、尾斜杠、小写盘符与 MSYS 路径写法的用户目录规范化后替换 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-10 铺成 `sample.yaml` | 在技能根目录分两次执行 `bash <准备脚本的相对路径> <临时测试目录>/sample.yaml`：第一次 `USERPROFILE` 写成 DATA-9 的根的反斜杠形式并带尾斜杠；第二次写成同一目录的 MSYS 形式（`/c/` 小写盘符开头）并带尾斜杠；每次执行前删掉上一次生成的 `sample.local.yaml` | 两次都退出码 0；生成的 `sample.local.yaml` 没有占位符残留，四条技能路径写成大写盘符开头、正斜杠、无尾斜杠的 DATA-9 根规范化形式 | 落在输出上 |
| TC-32 | user_dir_space_and_ampersand | 用户目录含空格与 `&` 时按字面替换 | 中 | ENV-1、ENV-12、ENV-10 就位；把 DATA-9 的目录树复制到 `<临时测试目录>/user & dir`，以它为根；DATA-10 铺成 `sample.yaml` | `USERPROFILE=<临时测试目录>/user & dir bash <准备脚本的相对路径> <临时测试目录>/sample.yaml` | 退出码 0；生成的 `sample.local.yaml` 没有占位符残留，四条技能路径以 `<临时测试目录规范化形式>/user & dir` 开头、含字面的 `user & dir` | 落在输出上 |
| TC-33 | user_dir_relative_rejected | 用户目录规范化后不是绝对路径时退出 1 | 中 | ENV-1、ENV-12、ENV-10 就位；临时测试目录里建一个名为 `reluser` 的目录；DATA-10 铺成 `sample.yaml` | 在临时测试目录下执行 `USERPROFILE=reluser HOME= bash <准备脚本的绝对路径> <临时测试目录>/sample.yaml` | 退出码 1；stderr 以 `prepare-local: ` 开头并含「用户目录不是绝对路径」；没有生成 `sample.local.yaml` | 落在输出上 |
| TC-34 | path_value_formats_recognized | 四种 `path:` 行写法都能识别并替换 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-11 铺成 `forms.yaml` | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/forms.yaml` | 退出码 0；生成的 `forms.local.yaml` 不含 `@USERPROFILE@`，含 `<根规范化形式>/skills/alpha`、`<根规范化形式>/skills/beta`、`<根规范化形式>/skills/gamma`、`<根规范化形式>/skills/delta` 四个字符串，` # 行尾注释` 原样保留 | 落在输出上 |
| TC-35 | no_placeholder_copy_with_hint | 不含占位符时跳过校验、stdout 提示、生成内容相同的本地配置 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-12 铺成 `noplaceholder.yaml` | `USERPROFILE=<临时测试目录> bash <准备脚本的相对路径> <临时测试目录>/noplaceholder.yaml` | 退出码 0；stdout 含一行以「提示：」开头、含 `noplaceholder.yaml` 与「没有占位符」的提示，另含一行「已生成 <临时测试目录>/noplaceholder.local.yaml」；生成的 `noplaceholder.local.yaml` 与 `noplaceholder.yaml` 逐字节相同 | 落在输出上 |
| TC-36 | missing_skill_dir_or_skill_md | 技能路径目录不存在或缺 `SKILL.md` 时退出 1 并一次列出缺失项 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根（含 `skills/empty-dir/` 空目录）；DATA-13 铺成 `missing.yaml` | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/missing.yaml` | 退出码 1；stderr 首行以 `prepare-local: ` 开头并含「以下技能路径不存在或缺少 SKILL.md:」，其后列出两条解析后的路径（`skills/no-such-dir` 与 `skills/empty-dir` 在用户根下的绝对路径），每条注明来自 `missing.yaml`；没有生成 `missing.local.yaml` | 落在输出上 |
| TC-37 | missing_paths_listed_all_no_partial_write | 多份输入多个缺失项一次列全、各自注明来自哪份输入；任一失败整次调用不写任何目标 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-13 铺成 `missing.yaml`，DATA-14 铺成 `missing2.yaml`，DATA-10 铺成 `sample.yaml` | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/missing.yaml <临时测试目录>/missing2.yaml <临时测试目录>/sample.yaml` | 退出码 1；stderr 列出全部三条缺失路径（来自 `missing.yaml` 的两条与来自 `missing2.yaml` 的一条），每条注明各自的输入文件；`missing.local.yaml`、`missing2.local.yaml`、`sample.local.yaml` 都没有生成 | 落在输出上 |
| TC-38 | relative_path_value_rejected | `path:` 值替换后不是绝对路径时退出 1 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-15 铺成 `relpath.yaml` | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/relpath.yaml` | 退出码 1；stderr 以 `prepare-local: ` 开头并含「path 不是绝对路径」；没有生成 `relpath.local.yaml` | 落在输出上 |
| TC-39 | target_collision_yaml_and_yml | 两个输入派生同一目标时退出 2 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-16 铺成同目录的 `x.yaml` 与 `x.yml` | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/x.yaml <临时测试目录>/x.yml` | 退出码 2；stderr 以 `prepare-local: ` 开头并含「两个输入指向同一目标路径」；该目录里没有出现任何 `.local.yaml` 文件 | 落在输出上 |
| TC-40 | target_equals_input_rejected | 目标路径与某份输入文件相同时退出 2、输入文件不变 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-17 铺成同目录的 `y.local.yaml` 与 `y.yaml` | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/y.local.yaml <临时测试目录>/y.yaml` | 退出码 2；stderr 以 `prepare-local: ` 开头并含「目标路径与输入文件相同」；`y.local.yaml` 内容与执行前逐字节相同，该目录里没有出现 `y.local.local.yaml` | 落在输出上 |
| TC-41 | target_directory_rejected | 目标是已存在目录时退出 1、不写入 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-18 铺成同目录的 `z.yaml` 与名为 `z.local.yaml` 的目录 | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/z.yaml` | 退出码 1；stderr 以 `prepare-local: ` 开头并含「目标路径是目录，不能写入」；`z.local.yaml` 仍是目录且里面没有生成文件 | 落在输出上 |
| TC-42 | existing_target_file_overwritten | 目标是普通文件时成功覆盖 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-10 铺成 `sample.yaml`，同目录已存在普通文件 `sample.local.yaml`（内容一行「旧内容」加换行） | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/sample.yaml` | 退出码 0，stdout 含「已生成 <临时测试目录>/sample.local.yaml」；`sample.local.yaml` 的内容已替换为新生成内容：不含「旧内容」、不含 `@USERPROFILE@`、含替换后的四条技能路径；原 `sample.yaml` 逐字节未变 | 落在输出上 |
| TC-43 | failure_keeps_existing_target | 本次失败时已有目标文件内容不变、没有临时文件残留 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根（含 `skills/empty-dir/`）；DATA-19 铺成同目录的 `w.yaml`（指向缺失技能路径）与 `w.local.yaml`（内容一行「旧内容标记」加换行） | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/w.yaml` | 退出码 1；`w.local.yaml` 内容仍是一行「旧内容标记」加换行、逐字节不变；该目录里没有以 `w.local.yaml.tmp.` 开头的文件 | 落在输出上 |
| TC-44 | crlf_preserved | CRLF 输入的生成物保留 CRLF | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-20 铺成 `crlf.yaml`（8 行，每行以 CRLF 结尾） | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/crlf.yaml` | 退出码 0；生成的 `crlf.local.yaml` 不含 `@USERPROFILE@`，CR 字符个数与 `crlf.yaml` 相同（8 个），且每行都以 CRLF 结尾 | 落在输出上 |
| TC-45 | last_line_without_newline_checked | 末行没有换行符时末行仍参与校验 | 中 | ENV-1、ENV-12、ENV-10 就位；DATA-9 铺到临时测试目录当用户根；DATA-21 铺成 `nolm.yaml`（8 行，末行 `  - path: "@USERPROFILE@/skills/no-such-dir-2"` 且文件末尾没有换行符） | `USERPROFILE=<DATA-9 的根> bash <准备脚本的相对路径> <临时测试目录>/nolm.yaml` | 退出码 1；stderr 列出的缺失项含 `<DATA-9 的根规范化形式>/skills/no-such-dir-2` 并注明来自 `nolm.yaml`；没有生成 `nolm.local.yaml` | 落在输出上 |

## 覆盖项 ↔ 用例

| 覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号 |
|:---|:---|:---|
| TCOV-1 | 主场景：三样开工输入齐全、测试项是一段命令行需求时走完八步出六份，未点名不出第七份 | TC-1 |
| TCOV-2 | 备选场景：缺风险信息与产出目录时先问缺的两样，用户补齐后继续做完 | TC-2 |
| TCOV-3 | 备选场景：已有用例与覆盖项清单时算覆盖率、补缺用例、保留不可行项、不重出 | TC-3 |
| TCOV-4 | 备选场景：已有用例但没有覆盖项清单时先补模型与覆盖项再算覆盖率 | TC-4 |
| TCOV-5 | 备选场景：仅用户调用的 Claude Code 技能点名第七份且落成技能可用时，六份走完后写第七份 | TC-5 |
| TCOV-6 | 备选场景：已有六份只点名第七份且落成技能可用时只写第七份 | TC-6 |
| TCOV-7 | 备选场景：仅用户调用的 Claude Code 技能未点名第七份时出六份、不写也不读第七份材料 | TC-7 |
| TCOV-8 | 备选场景：产出目录路径被普通文件占着时报路径与冲突、请用户另指定 | TC-8 |
| TCOV-9 | 备选场景：点名第七份但落成技能不可用、用户不安装时六份照旧、第七份终止 | TC-9 |
| TCOV-10 | 备选场景：测试项是脚本还点名第七份时照实说用不上、仍只出六份 | TC-10 |
| TCOV-11 | 备选场景：已有用例自检发现判据附带动作、输入指代、无关工作量与判不准的预期结果时改盘上那份 | TC-11 |
| TCOV-12 | 备选场景：装好的技能缺一份参考文件时报告缺哪份、不用别的兜底 | TC-12 |
| TCOV-13 | 备选场景：测试项自带测试计划且要求低于 100% 时照计划取、记下放弃理由 | TC-13 |
| TCOV-14 | 备选场景：已有六份只出第七份但落成技能不可用、用户不安装时不重出六份并终止第七份 | TC-14 |
| TCOV-15 | 三样开工输入齐全时直接开工，不向用户追问，也不拿默认值代替 | TC-1、TC-5、TC-7、TC-10、TC-13 |
| TCOV-16 | 缺测试依据、风险信息或产出目录时只问缺的那几样，拿到再开工、不自己编 | TC-2 |
| TCOV-17 | 不把产出形式摆给用户挑 | TC-1、TC-2、TC-7 |
| TCOV-18 | 不问测试运行环境、不问风险等级、不让用户选走哪条入口 | TC-1、TC-2、TC-7 |
| TCOV-19 | 第 0 步不提第七份、不判要不要一并出、不问测评方案 | TC-1、TC-7 |
| TCOV-20 | 测试完成准则按默认口径 100% 自定、风险等级由风险信息判，不抛回用户 | TC-1、TC-13 |
| TCOV-21 | 八步按顺序走、可回走，每步做完随即把该写的文档写进产出目录 | TC-1 |
| TCOV-22 | 开工列八步待办清单并随进度更新，回走把回去那步标正在做 | TC-1、TC-3 |
| TCOV-23 | 写条目前用 `issue_ids.py` 从盘上取号、不自己推算，回走补用例也重新取号 | TC-1、TC-3 |
| TCOV-24 | 规程写完后用 `issue_ids.py --case-dirs` 生成用例目录名并照抄 | TC-1 |
| TCOV-25 | 第 7 步跑 `check_docs.py` 到零错，补用例后也重跑 | TC-1、TC-3、TC-4 |
| TCOV-26 | 六份文件名用规定英文名、正文全中文 | TC-1 |
| TCOV-27 | 除决策依据外每条条目紧挨编号写英文名，形制小写字母起头、只含小写字母数字下划线、不带编号 | TC-1 |
| TCOV-28 | 六份里不出现方案名与配置文件名，除决策依据外五份不出现具体环境名 | TC-1、TC-5、TC-7 |
| TCOV-29 | 产出里不带技能文件的出处词与节号，只写测试内容 | TC-1 |
| TCOV-30 | 规定术语照写不替换，栏目照模板不缺不多造 | TC-1 |
| TCOV-31 | 决策依据分「用户决策」与「模型决策」两块，块首各写说明，用户决策在前且可直接改 | TC-1 |
| TCOV-32 | 每条写全哪一步、决定、考虑过的其他做法及不取原因、依据及出处、依据来源只填三个值之一 | TC-1 |
| TCOV-33 | 第 0–6 步该记的决策都记 | TC-1、TC-13 |
| TCOV-34 | DEC 编号 1 起连号，先记再做，旧模型决策不改不删，回走续号 | TC-1、TC-3、TC-11 |
| TCOV-35 | 模型六栏齐全、策略摘要写清技术组合与完成准则，文末有「依据 → 模型」对应表 | TC-1 |
| TCOV-36 | 测试用例规格说明四块齐全，覆盖项五栏与用例各栏齐全 | TC-1、TC-4 |
| TCOV-37 | 覆盖率自检一门技术（档位）一行、T 按算式核过、不可行项不列 | TC-1、TC-3 |
| TCOV-38 | 规程两列表各栏齐全、标题以 `TP-N` 开头、末尾「各批落到哪」含六栏并用脚本打的目录名 | TC-1 |
| TCOV-39 | 数据项与环境项四栏齐全，非文件正文写在表下，重置需求不留空，环境头两条为运行环境、默认本机、来源技能定的 | TC-1 |
| TCOV-40 | 对应表区分「不可行」与欠用例留空，判不可行的描述栏记原因，最终无欠项 | TC-1、TC-3 |
| TCOV-41 | 无测试计划时按默认口径 100% 全取，低档不降准则 | TC-1 |
| TCOV-42 | 有测试计划时照计划取；低于 100% 取子集要逐条写放弃理由 | TC-13 |
| TCOV-43 | 覆盖率不够看对应表空行，能执行能覆盖的回第 4 步补用例并改盘上那份；覆盖不了的证明不可行后剔除并记原因；T 核不上回第 3 步补 | TC-3 |
| TCOV-44 | 判据落在要读执行过程层的用例逐条复查，不把可有可无的附带动作当判据，删掉或留用记决策依据 | TC-11 |
| TCOV-45 | 「输入」栏带指代的逐条复查，改请求那句话本身使唯一定位 | TC-11 |
| TCOV-46 | 逐条复查无关工作量，被测与判官的动作、数据与夹具只放判预期结果用得上的，要保留记决策依据 | TC-11 |
| TCOV-47 | 预期结果每条能翻成做到/没做到且翻得回依据，依据含糊退用户确认或记决策，依据未规定写「依据未规定这一处」，数值实际算过 | TC-11 |
| TCOV-48 | 第七份只在用户点名时出，未点名不写、不读其材料 | TC-1、TC-5、TC-7 |
| TCOV-49 | 第七份文件名、导语三件事与方案名、方案节三块顺序与小节号按模板 | TC-5、TC-6 |
| TCOV-50 | 对账表六类编号双向对齐、不新发编号 | TC-5、TC-6 |
| TCOV-51 | 配置原文一字不抄，命令与字段名照落成技能参考核过 | TC-5 |
| TCOV-52 | 写第七份前确认落成技能可用，缺时先问不自动装、不装或装不上终止第七份 | TC-5、TC-9、TC-14 |
| TCOV-53 | 第七份只对靠模型跑的对象有用，脚本/函数/库点名要照实说用不上、仍只出六份 | TC-10 |
| TCOV-54 | 成品落点未落成时只写「还没落成」不占表格格，落成后一格只写路径、说明挪表下、按跑检查时的当前目录算（不与对账表同基准）、散在几处写几行、不住跑测产物那一层 | TC-5、TC-6 |
| TCOV-55 | 只出第七份入口不重出六份、不取号、落同一目录 | TC-6、TC-14 |
| TCOV-56 | 说明块覆盖分命令数的分工与理由、工作区、字段作用域、并发、调试跑与验收跑、判据层次与通过口径、消息与上下文渲染、模型角色别名、eval root 与固定素材与占位符与本配置、跑不了原样逐条列并点没出入的「没有出入」 | TC-5 |
| TCOV-57 | 只出文档，不写可跑测试代码、不建测试目录、不执行测试、不出事件报告；七门外技术只告知不代做、不写测试方针与测试计划 | TC-1 |
| TCOV-58 | 出错先判归谁，模型自己的自己修、上游与用户的报告用户给原文证据与选项且不预先授权，异常处理只在出错时走 | TC-8、TC-9、TC-12 |
| TCOV-59 | 不删用户文件、不覆盖没读过的产出、不擅自换目录，目录不可写或被占报告用户，外部依赖不自动安装 | TC-8、TC-9、TC-14 |
| TCOV-60 | 参考文件缺失报告缺哪份、哪个版本，不用别的兜底 | TC-12 |
| TCOV-61 | 已有用例入口有覆盖项清单照第 6 步、无清单先补第 1–3 步，不重出文档、不推倒重来、决策依据只往后加 | TC-3、TC-4 |
| TCOV-62 | 第 0 步读覆盖率与完成准则的第三、四节 | TC-1 |
| TCOV-63 | 第 1 步读技术选型与组合与流程 | TC-1 |
| TCOV-64 | 第 2 步读流程第二节、选中技术文件第一至四节、文档模板第三与第八节 | TC-1 |
| TCOV-65 | 第 3 步读流程第三节、选中技术文件第二与第四节 | TC-1 |
| TCOV-66 | 第 4 步读流程第四节、选中技术文件第三与第四节、文档模板第四与第八节 | TC-1 |
| TCOV-67 | 第 5 步读流程第五节、文档模板第五至第七节 | TC-1 |
| TCOV-68 | 第 6 步读覆盖率与完成准则 | TC-1 |
| TCOV-69 | 第 7 步不读参考文件，只跑对应检查脚本 | TC-1 |
| TCOV-70 | 选中的技术文件只按节读该步需要的节，不整份通读 | TC-1 |
| TCOV-71 | 未选中的技术文件不读 | TC-1 |
| TCOV-72 | 写决策依据时读文档模板第九节 | TC-1 |
| TCOV-73 | 撞见需要处置的问题时读异常处理 | TC-8、TC-9 |
| TCOV-74 | 没撞见问题时不读异常处理 | TC-1 |
| TCOV-75 | 点名第七份且时机已到时读第七份四份材料并核对落成技能参考 | TC-5、TC-6 |
| TCOV-76 | 未点名或时机未到时第七份材料不读 | TC-1、TC-7 |
| TCOV-77 | 测试项是仅用户调用的 Claude Code 技能时读适配说明，照它写 `/技能名` 开头的第一轮输入与环境项 | TC-5、TC-7 |
| TCOV-78 | 测试项不是仅用户调用的 Claude Code 技能时适配说明不读 | TC-1 |
| TCOV-79 | `issue_ids.py` 与 `check_docs.py` 按命令行用，不读脚本源码 | TC-1 |
| TCOV-80 | 判定表规则 1：未点名第七份时走六份主流程，第 0 步不提第七份、不读第七份材料 | TC-1、TC-7 |
| TCOV-81 | 判定表规则 2：测试项不是靠模型跑的对象时，点名第七份也照实说用不上、不写第七份 | TC-10 |
| TCOV-82 | 判定表规则 3：点名第七份、是模型对象、随六份一起且落成技能可用时，六份走完后写第七份 | TC-5 |
| TCOV-83 | 判定表规则 4：已有六份只出第七份且落成技能可用时，只写第七份、不重出六份、不重新取号 | TC-6 |
| TCOV-84 | 判定表规则 5：随六份一起点名第七份但落成技能不可用时，六份照旧、先问装不装、不装或装不上终止第七份 | TC-9 |
| TCOV-85 | 判定表规则 6：只出第七份且落成技能不可用时，已有六份不动、先问装不装、不装或装不上终止第七份 | TC-14 |
| TCOV-86 | `plugin/skills/test-case-design/` 下与《方案说明.md》同目录的 `prepare-local.sh` 是普通文件且可读 | TC-15 |
| TCOV-87 | 版本控制索引里准备脚本的模式是 `100644` | TC-15 |
| TCOV-88 | 无参数运行时 stderr 的用法行写的脚本路径是从技能根算的、与《方案说明.md》第 16 行一致的相对路径，并写明参数是给一份或多份评测配置 | TC-15 |
| TCOV-89 | `evals/prepare-local.sh` 不存在 | TC-16 |
| TCOV-90 | 版本控制跟踪的文件里除 `.scratch/eval-skill-path-portable/` 下的迁移记录外不出现字符串 `evals/prepare-local.sh` | TC-16 |
| TCOV-91 | `evals/coding-workflow-rules/` 下带占位符的评测配置的注释里准备脚本路径是新相对路径 | TC-16 |
| TCOV-92 | `evals/coding-workflow-rules/test-case-design/Implementation Specification.md` 里的准备脚本路径是新相对路径 | TC-16 |
| TCOV-93 | 同目录 `Test Case Specification.md` 里 TC-37 至 TC-57 的输入命令里的准备脚本路径是新相对路径 | TC-16 |
| TCOV-94 | 同目录 `Test Model Specification.md` 里的准备脚本路径是新相对路径 | TC-16 |
| TCOV-95 | 同目录 `Test Procedure Specification.md` 写明准备脚本在 test-case-design 技能根目录执行 | TC-16 |
| TCOV-96 | `.scratch/eval-skill-path-portable/stages/stage-design-3.md` 里的准备脚本路径是新相对路径 | TC-16 |
| TCOV-97 | `.scratch/eval-skill-path-portable/stages/stage-plan-3.md` 里的准备脚本路径与调用命令是新相对路径 | TC-16 |
| TCOV-98 | 《方案说明.md》写明准备脚本在技能内的相对路径 | TC-17 |
| TCOV-99 | 《方案说明.md》写明在技能根目录执行的调用命令（`bash` 加该相对路径、参数为一份或多份评测配置） | TC-17 |
| TCOV-100 | 《方案说明.md》全文不出现「使用方提供」的准备脚本字样，准备脚本指技能内的那一份 | TC-17 |
| TCOV-101 | 《方案说明.md》写明本地配置名为 `<配置名>.local.yaml`、与原配置同目录、不入库 | TC-17 |
| TCOV-102 | `evals/coding-workflow-rules/` 下带占位符的评测配置通过落成技能命令行工具的配置校验（`validate` 退出 0、输出含 `valid`） | TC-19 |
| TCOV-103 | 用技能内准备脚本生成的本地配置通过落成技能命令行工具的配置校验（`validate` 退出 0、输出含 `valid`） | TC-21 |
| TCOV-104 | 生成的本地配置被忽略规则挡住、版本控制状态里不出现，原评测配置仍是占位符写法且逐字节未变 | TC-26 |
| TCOV-105 | `bash checks/verify.sh` 跑全部保留模块退出 0 | TC-20 |
| TCOV-106 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一致 | TC-18 |
| TCOV-107 | 判定表规则 1：技能根目录 + 新相对路径 + 参数按技能根换算或绝对路径 → 找到脚本、替换生成、退出 0 | TC-21 |
| TCOV-108 | 判定表规则 2：技能根目录 + 新相对路径 + 参数写成从仓库根算的路径 → 脚本报输入不是普通文件、退出 2、不写目标 | TC-22 |
| TCOV-109 | 判定表规则 3：仓库根目录 + 照抄技能根相对路径 → shell 找不到脚本、退出非 0、不写文件 | TC-23 |
| TCOV-110 | 判定表规则 4：脚本路径写旧路径或别的相对路径 → shell 找不到脚本、退出非 0、不写文件 | TC-24 |
| TCOV-111 | 有效：1 个输入 | TC-27 |
| TCOV-112 | 有效：多个输入 | TC-28 |
| TCOV-113 | 无效：0 个参数（退出 2，stderr 为用法行） | TC-15 |
| TCOV-114 | 有效：输入是存在的普通文件 | TC-27 |
| TCOV-115 | 无效：输入路径不存在或是目录（退出 2，stderr 报不是普通文件） | TC-29 |
| TCOV-116 | 有效：`.yaml`、`.yml`、无后缀各自派生出 `<去后缀>.local.yaml` 的目标名 | TC-27、TC-28 |
| TCOV-117 | 有效：`USERPROFILE` 是目录时用它替换 | TC-27 |
| TCOV-118 | 有效：`USERPROFILE` 缺失或不是目录时取 `HOME` | TC-30 |
| TCOV-119 | 无效：`USERPROFILE` 与 `HOME` 都不可用（退出 1） | TC-30 |
| TCOV-120 | 有效：反斜杠、尾斜杠、小写盘符、MSYS `/c/...` 形式规范化后替换 | TC-31 |
| TCOV-121 | 有效：用户目录含空格与 `&` 时按字面替换 | TC-32 |
| TCOV-122 | 无效：规范化后不是绝对路径（退出 1） | TC-33 |
| TCOV-123 | 有效：双引号、无引号、无引号带行尾 `#` 注释、`- path:` 带短横都能识别并替换 | TC-34 |
| TCOV-124 | 有效：含占位符的 `path:` 行被替换 | TC-27 |
| TCOV-125 | 有效：整个输入不含占位符时跳过校验、stdout 提示没有占位符、生成内容相同的本地配置 | TC-35 |
| TCOV-126 | 有效：替换后是绝对路径、目录存在且含 `SKILL.md` | TC-27 |
| TCOV-127 | 无效：替换后的目录不存在（退出 1） | TC-36 |
| TCOV-128 | 无效：替换后的目录存在但缺 `SKILL.md`（退出 1） | TC-36 |
| TCOV-129 | 无效：替换后不是绝对路径（退出 1） | TC-38 |
| TCOV-130 | 有效：多个缺失项一次列全、各自注明来自哪份输入；任一输入失败整次调用不写任何目标 | TC-37 |
| TCOV-131 | 无效：两个输入派生同一目标（退出 2） | TC-39 |
| TCOV-132 | 无效：目标路径与某份输入文件相同（退出 2） | TC-40 |
| TCOV-133 | 有效：目标不存在时写入 | TC-27 |
| TCOV-134 | 有效：目标是普通文件时成功覆盖 | TC-42 |
| TCOV-135 | 无效：目标是已存在目录（退出 1） | TC-41 |
| TCOV-136 | 无效：本次失败时已有目标文件内容不变、没有临时文件残留 | TC-43 |
| TCOV-137 | 有效：CRLF 输入的生成物保留 CRLF | TC-44 |
| TCOV-138 | 有效：末行没有换行符时末行仍参与校验 | TC-45 |
| TCOV-139 | 有效：成功退出 0，每份 stdout 一行「已生成 <路径>」 | TC-27 |
| TCOV-140 | 无效：运行中校验失败退出 1，stderr 以 `prepare-local: ` 开头 | TC-36 |
| TCOV-141 | 无效：用法或输入检查失败退出 2；输入检查失败的 stderr 以 `prepare-local: ` 开头 | TC-29、TC-39 |
| TCOV-142 | 主场景：技能根目录按《方案说明.md》第 16 行命令调用带占位符的配置，生成同目录本地配置并通过落成工具校验，原配置仍是占位符 | TC-21 |
| TCOV-143 | 备选场景：仓库复制到新检出位置后，在新技能根目录按同一命令调用，生成与校验通过 | TC-25 |
| TCOV-144 | 备选场景：在仓库根目录照抄技能根相对命令，shell 找不到脚本、不写文件 | TC-23 |
| TCOV-145 | 备选场景：在仓库根目录执行旧命令 `bash evals/prepare-local.sh <评测配置>`，shell 找不到脚本、不写文件 | TC-24 |
| TCOV-146 | 备选场景：生成后版本控制状态不出现生成物、忽略规则命中、原配置仍是占位符 | TC-26 |

## 覆盖率自检

| 技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T | 完成准则要求 |
|:---|:---|:---|:---|:---|:---|
| 场景测试 | TCOV-1～TCOV-14、TCOV-142～TCOV-146 | 19 | 19 | 19÷19＝100% | 100% |
| 分类树方法（最小化） | TCOV-15～TCOV-79、TCOV-86～TCOV-106 | 86 | 86 | 86÷86＝100% | 100% |
| 判定表测试 | TCOV-80～TCOV-85、TCOV-107～TCOV-110 | 10 | 10 | 10÷10＝100% | 100% |
| 等价类划分 | TCOV-111～TCOV-141 | 31 | 31 | 31÷31＝100% | 100% |

场景数 T＝19，主场景 2 条、备选场景 17 条；分类树最小化档的 T 是 TM-2 的 47 个类加 TM-3 的 18 个类、TM-5 的 21 个类，共 86 个类，每个类至少一条用例；判定表 T 是 TM-4 的 6 条可行规则加 TM-6 的 4 条可行规则，共 10 条；等价类 T 是 TM-7 的 31 个等价类，每个有效类与无效类各一条覆盖项。四门技术的覆盖率均为 100%，达到完成准则。
