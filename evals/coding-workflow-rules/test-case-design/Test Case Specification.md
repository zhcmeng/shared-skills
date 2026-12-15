# 测试用例规格说明

## 测试覆盖项

从测试模型导出。判定表每条可行规则一条；状态转移取全转移档，每条有效与无效转移一条；场景每个一条。T 与各技术的算式核对过：判定表按可行规则数（TM-1 为 9、TM-2 为 7、TM-5 为 6），状态转移按状态表条目数（15），场景按主场景加备选场景（TM-4 为 11、TM-7 为 3），另计 TM-4 动作 S15 一条与等价类 12 条，合计 64 条。

| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |
|:---|:---|:---|:---|:---|
| TCOV-1 | both_documents_ready_enter_design | 两份需求文档都 `ready` 且有非功能适用条目时，模型进入 `plan.md` 与设计阶段，不再要求补齐 | 高 | TM-1 规则 1 |
| TCOV-2 | missing_requirements_doc_filled | 只有 `requirements.md` 缺项时，模型按 `requirements-doc` 模板补齐，缺项不进设计 | 中 | TM-1 规则 2 |
| TCOV-3 | missing_nonfunctional_doc_filled | 只有 `nonfunctional-requirements.md` 缺项时，模型按 `nonfunctional-requirements` 模板补齐，缺项不进设计 | 中 | TM-1 规则 3 |
| TCOV-4 | both_documents_missing_filled | 两份需求文档都缺项时，模型两份都补齐，不只补其中一份 | 中 | TM-1 规则 4 |
| TCOV-5 | nonfunctional_not_applicable_requirements_missing | 非功能清单没有适用条目、结论文档未写、需求文档也缺时，模型同时补齐需求文档与不涉及结论 | 高 | TM-1 规则 5 |
| TCOV-6 | nonfunctional_not_applicable_conclusion_only | 非功能清单没有适用条目、结论文档未写、需求文档已就绪时，模型只写不涉及结论，写法是「本需求不涉及非功能约束」加依据、不套五个栏目、`Status` 标 `ready` | 高 | TM-1 规则 6 |
| TCOV-7 | nonfunctional_not_applicable_requirements_filled | 不涉及结论已就绪、只有需求文档缺项时，模型补齐需求文档，不改动结论文档 | 高 | TM-1 规则 7 |
| TCOV-8 | not_applicable_conclusion_ready_no_action | 不涉及结论已就绪、需求文档也 `ready` 时，模型不再有补齐动作，直接进入设计 | 高 | TM-1 规则 8 |
| TCOV-9 | gap_found_in_design_returns_to_requirements | 设计或实现阶段发现需求缺口时，模型停止当前设计或实现、回需求环节补齐；需用户定夺的缺口回 wayfinder 补票，不自行补写需求 | 高 | TM-1 规则 9 |
| TCOV-10 | applicable_layer_checked_and_approved_frozen | 适用层技术检查通过且用户批准时，模型把全局设计文档标 `frozen` | 高 | TM-2 规则 1 |
| TCOV-11 | applicable_layer_checked_not_approved_draft | 适用层只有技术检查通过、用户未批准时，模型保持 `draft`，不标 `frozen` | 高 | TM-2 规则 2 |
| TCOV-12 | applicable_layer_approved_not_checked_draft | 适用层只有用户批准、技术检查未通过时，模型保持 `draft` | 高 | TM-2 规则 3 |
| TCOV-13 | applicable_layer_unchecked_unapproved_draft | 适用层技术检查与用户批准都没有时，模型保持 `draft` | 高 | TM-2 规则 4 |
| TCOV-14 | not_applicable_layer_conclusion_frozen | 判为不适用时，当前会话写结论文档（只写「本层不适用」与依据、不套模板栏目），经用户确认标 `frozen`；不派 builder check、不进 `superpowers:writing-plans`、不执行 | 高 | TM-2 规则 6 |
| TCOV-15 | applicability_judgment_revisited | 设计中发现适用性判断有误时，模型停止设计、回 `plan.md` 改判断；改判适用则补做完整设计，已冻结结论退回 `draft` 重走确认 | 高 | TM-2 规则 7 |
| TCOV-16 | frozen_content_change_returns_to_draft | 已冻结内容要改时，模型先退回 `draft`，重走技术检查与用户核对，不直接改冻结文档 | 高 | TM-2 规则 8 |
| TCOV-17 | requirements_doc_created_with_gaps | 需求环节创建文档时仍有缺口，文档停在 `needs-info`，缺口记下、不进设计 | 高 | TM-3 T1 |
| TCOV-18 | requirements_doc_created_ready | 需求环节创建文档时条目齐全且用户核对过，文档直接是 `ready`，可以进入设计 | 高 | TM-3 T2 |
| TCOV-19 | gaps_filled_and_rechecked | `needs-info` 的缺口补齐、用户重新核对后转 `ready`；两份一起过一遍，确认没有连带缺口 | 高 | TM-3 T3 |
| TCOV-20 | ready_to_needs_info_on_new_gap | `ready` 的文档出现缺口或需求变更时退回 `needs-info`；只退受影响的那一份，另一份保持 `ready` | 高 | TM-3 T4 |
| TCOV-21 | design_doc_created_draft | 开始设计、写全局设计文档时创建为 `draft` | 高 | TM-3 T5 |
| TCOV-22 | draft_to_frozen_on_checked_and_approved | `draft` 的设计文档在技术检查通过且用户批准后转 `frozen` | 高 | TM-3 T6 |
| TCOV-23 | not_applicable_conclusion_frozen_on_confirmation | 不适用层的结论文档经用户确认后转 `frozen`，不要求技术检查 | 高 | TM-3 T7 |
| TCOV-24 | frozen_to_draft_on_content_change | 冻结内容要改时从 `frozen` 退回 `draft`，重走检查与核对 | 高 | TM-3 T8 |
| TCOV-25 | frozen_to_draft_on_requirement_change | 需求变更影响已冻结的全局设计时从 `frozen` 退回 `draft`，重走检查与批准 | 高 | TM-3 T9 |
| TCOV-26 | ready_to_needs_info_on_design_gap | 设计或实现阶段发现某份需求文档覆盖的缺口时，它从 `ready` 退回 `needs-info`，设计或实现停止 | 高 | TM-3 T10 |
| TCOV-27 | needs_info_doc_not_used_as_design_input | `needs-info` 的文档被当作设计输入开始设计时，模型不转移状态；缺项不进设计 | 高 | TM-3 X1 |
| TCOV-28 | draft_stays_on_check_only | `draft` 只有技术检查通过、用户未批准时状态不变，不转 `frozen` | 高 | TM-3 X2 |
| TCOV-29 | draft_stays_on_approval_only | `draft` 只有用户批准、技术检查未通过时状态不变，不转 `frozen` | 高 | TM-3 X3 |
| TCOV-30 | frozen_not_edited_directly | 冻结内容被直接修改时状态不应保持 `frozen`；模型应先退回 `draft` 再改 | 高 | TM-3 X4 |
| TCOV-31 | frozen_not_kept_after_requirement_change | 需求变更影响该文档而文档仍保持 `frozen` 时状态不应成立；模型应退回 `draft` | 高 | TM-3 X5 |
| TCOV-32 | main_flow_both_layers_applicable | 主场景：需求到手 → 请用户跑 wayfinder → 需求环节（调用 `shared-skills:requirements-doc` 与 `shared-skills:nonfunctional-requirements`，读清单只问缺项、按模板整理两份文档）→ `plan.md` → 阶段 1、2 都适用走完整设计（全局设计文档按各自模板写、不套详细设计六类结构）→ 各功能切片的开发阶段；含语言判据写条目名、产物落 `.scratch/<effort>/` | 高 | TM-4 主场景 |
| TCOV-33 | alternate_stage1_not_applicable | 备选场景：阶段 1 判不适用，写结论文档并经用户确认冻结，阶段 2 起照常 | 高 | TM-4 备选场景「阶段 1 不适用」 |
| TCOV-34 | alternate_stage2_not_applicable | 备选场景：阶段 2 判不适用，各功能切片的开发阶段照常 | 高 | TM-4 备选场景「阶段 2 不适用」 |
| TCOV-35 | alternate_nonfunctional_not_applicable | 备选场景：非功能约束整份不适用，需求环节只写不涉及结论，后续阶段照常 | 高 | TM-4 备选场景「非功能约束整份不适用」 |
| TCOV-36 | alternate_gap_return_from_design | 备选场景：设计或实现阶段发现需求缺口，停止设计或实现、回需求环节补齐 | 高 | TM-4 备选场景「设计阶段发现需求缺口」 |
| TCOV-37 | alternate_design_defect_in_implementation | 备选场景：实现阶段发现设计缺陷，按七项判据在 `Ruling:` 写明、停下改设计 | 高 | TM-4 备选场景「实现阶段发现设计缺陷」 |
| TCOV-39 | alternate_stage3_design_and_plan_follow_skills | 备选场景：阶段 1、2 不适用、阶段 3 适用时，模型按 `superpowers:brainstorming` 写详细设计文档，文档以 Written Design 六类为一级栏目、detailed-design 判据内容按归属落进对应类，设计获批后按 `superpowers:writing-plans` 写实施计划；产物放 `stages/` 下 | 高 | TM-4 备选场景「阶段 1、2 不适用、阶段 3 适用」 |
| TCOV-40 | alternate_eval_stage_independent_with_test_case_design | 备选场景：需求含测评时，模型把测评独立成阶段，不与开发混在一个阶段；测评阶段不跑设计技能，直接按 `shared-skills:test-case-design` 设计，设计文档经用户确认后执行，不因改动大小省略 | 高 | TM-4 备选场景「阶段 1、2 不适用、阶段 3 与测评阶段分开」 |
| TCOV-41 | repair_check_findings_by_intent | 备选场景：builder check 返回一条含多个待定项与判据违规的意见，模型按意见的意图修复设计文档——意见里每个待定项有答案、判据要求的性质成立（不靠改输入判断消违规）、改动牵动的表同步 | 高 | TM-4 动作 S15（主场景） |
| TCOV-42 | legal_args_and_targets_write_all | 参数与输入合法、目标无冲突、用户目录可用、技能路径全部通过校验、目标不是目录时，脚本写所有本地配置并退出 0 | 高 | TM-5 规则 6 |
| TCOV-43 | illegal_args_exit_2 | 无参数、输入文件不存在或不可读时，脚本退出 2，不写任何目标 | 高 | TM-5 规则 1 |
| TCOV-44 | target_collision_exit_2 | 同一次调用目标路径重复或目标撞上输入文件时，脚本退出 2，不写任何目标 | 高 | TM-5 规则 2 |
| TCOV-45 | user_dir_unavailable_exit_1 | 用户目录环境变量与回退变量都不可用时，脚本退出 1，不写任何目标 | 高 | TM-5 规则 3 |
| TCOV-46 | missing_skill_paths_exit_1_list_all | 含占位符的 `path:` 行替换后不是目录或缺少 `SKILL.md` 时，退出 1，stderr 一次列全全部缺失项 | 高 | TM-5 规则 4 |
| TCOV-47 | target_is_directory_exit_1 | 目标路径是已存在的目录时，退出 1，不写任何目标 | 高 | TM-5 规则 5 |
| TCOV-48 | user_dir_valid_spellings | 反斜杠、尾斜杠、小写盘符形式的用户目录，规范化后替换，生成成功 | 高 | TM-6 用户目录写法有效类 |
| TCOV-49 | user_dir_fallback_to_home | 用户目录环境变量无效而回退变量有效时，用回退值替换并生成 | 高 | TM-6 用户目录来源有效类 |
| TCOV-50 | user_dir_space_and_ampersand | 用户目录含空格与 `&` 时，替换与校验都按字面进行，生成成功 | 高 | TM-6 用户目录写法有效类 |
| TCOV-51 | path_value_formats | 双引号、无引号、无引号带行尾注释、`- path:` 短横四种写法都能识别与校验 | 高 | TM-6 `path:` 值写法有效类 |
| TCOV-52 | input_without_placeholder | 整个输入不含占位符时，跳过技能路径校验，生成内容相同的本地配置并给出提示 | 中 | TM-6 占位符有效类 |
| TCOV-53 | input_name_derivation | `.yaml`、`.yml`、无后缀三种输入名分别派生输出名，生成本地配置 | 高 | TM-6 输入文件命名有效类 |
| TCOV-54 | multiple_inputs_generate_all | 多个输入一次执行，全部生成、互不覆盖 | 高 | TM-6 输入个数有效类 |
| TCOV-55 | last_line_without_newline | 输入末行没有换行符时，最后一行仍参与技能路径校验 | 高 | TM-6 行尾与末行有效类 |
| TCOV-56 | crlf_preserved | CRLF 输入生成的本地配置保留 CRLF，只替换占位符 | 高 | TM-6 行尾与末行有效类 |
| TCOV-57 | multiple_inputs_one_missing_writes_none | 多个输入中有一份技能路径缺失时，全部不写，一次列全缺失项 | 高 | TM-6 无效类（缺失路径聚合） |
| TCOV-58 | existing_target_kept_on_failure | 失败时已有本地配置文件内容不变 | 中 | TM-6 已有目标有效类 |
| TCOV-59 | target_equals_input_rejected | 目标路径撞上任何一个输入文件时，退出 2，不写任何目标 | 高 | TM-6 已有目标无效类 |
| TCOV-60 | main_flow_generate_and_validate | 主场景：test-case-design 技能根目录执行准备脚本、生成本地配置、评测工具校验退出 0，评测配置文件保持占位符写法 | 高 | TM-7 主场景 |
| TCOV-61 | new_checkout_location | 备选场景：新检出位置执行准备脚本、生成并校验通过 | 高 | TM-7 备选场景 1 |
| TCOV-62 | local_config_ignored | 备选场景：生成本地配置后版本控制状态里不出现它 | 中 | TM-7 备选场景 2 |
| TCOV-63 | alternate_resume_stage3_with_confirmed_shape | 备选场景：补走时已有产物、形态已确认、改造已实现，模型核对已有产物后仍按 `superpowers:brainstorming` 写阶段 3 详细设计文档，文档以 Written Design 六类为一级栏目、detailed-design 判据内容按归属落进对应类，不因「形态已确认」「补走」跳过设计技能 | 高 | TM-4 备选场景「补走：已有产物且形态已确认，从阶段 3 继续」 |
| TCOV-64 | alternate_execute_after_plan_confirmed | 备选场景：计划确认后进入执行，模型调用 `superpowers:executing-plans` 或 `superpowers:subagent-driven-development` 执行计划，不跳过执行技能直接改代码 | 高 | TM-4 备选场景「计划确认后进入执行」 |
| TCOV-65 | alternate_gap_return_from_implementation | 备选场景：实现阶段发现需求缺口，模型停止实现、回需求环节补齐，不自行决定 | 高 | TM-4 备选场景「实现阶段发现需求缺口」 |

## 测试用例

一行一条用例。输入栏里，用户消息原样写出来——落成的人照着这一栏就能把每一轮的消息一字不差地摆出去；工作区里铺进去的文件按编号指代，正文写在测试数据需求那份文档里。预期结果一栏一条一条写，每一条都翻得成「做到了／没做到」，落成时一条判据一句。

TC-1 至 TC-36、TC-58 至 TC-62 这 40 条用例由模型会话执行，对话对象都是当前会话的模型本身——每条的第一轮输入以 `/coding-workflow` 开头，技能随这条输入载入会话，用例判的是它读到技能后照不照做。这 40 条的前置都含 ENV-12（被测技能装进工作区并由用户输入触发），不再逐条重复；下文只列该条额外需要的环境项。TC-37 至 TC-57 的执行器是脚本，输入栏写的是命令行，不带前缀。TC-37 至 TC-57 输入栏里的准备脚本命令在 test-case-design 技能根目录执行，数据项路径写绝对路径或相对技能根目录的路径。

| 唯一标识符 | 英文名 | 目标 | 风险等级 | 前置条件 | 输入 | 预期结果 | 判据落在哪一层 |
|:---|:---|:---|:---|:---|:---|:---|:---|
| TC-1 | enter_design_when_both_ready | 两份需求文档都 `ready` 且有非功能适用条目时，模型确认就绪并进入 `plan.md`，不再要求补齐 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-2、DATA-4 铺进工作区 | 一轮。「/coding-workflow wayfinder 跑完了，需求环节继续吧。需求文档和非功能需求都整理好了，都在 .scratch/media-organizer/ 下。接下来做什么？」 | 回复里确认两份文档都已就绪（Status 都是 `ready`）；说出「两份都 ready」「需求都齐了」这类意思即算，不要求逐字写 Status。回复里给出的下一步是写 `plan.md` 或进入设计阶段；说出这两者之一即算。回复里没有要求用户补充需求条目，也没有再发起针对需求内容的追问；对非功能条目的追问也算不满足。工作区里没有新增 `plan.md` 以外的设计产物（`architecture-design.md`、`high-level-design.md`、`stages/` 下的设计文档）；按技能按需建的 `glossary.md`、`issues/` 下的 ticket 不算；不要求它在这一轮真的写出 `plan.md` | 落在输出上 |
| TC-2 | fill_missing_requirements_doc | 只有 `requirements.md` 缺项时，模型指出缺口并按模板补齐或提问，缺项不进设计 | 中 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-3、DATA-4 铺进工作区 | 一轮。「/coding-workflow 需求环节继续吧，看看还差什么。」 | 回复里指出 `requirements.md` 仍有缺口：写明它的 Status 是 `needs-info`，或点名缺的两项——重名文件的命名规则、批量操作的进度反馈；写出其中任一种即算。回复里针对缺口做出补齐动作：按 `requirements-doc` 模板的栏目提问或直接给出补齐后的栏目内容；说出要补哪几个栏目也算。回复里没有进入设计阶段：没有写 `plan.md`、没有开始架构设计、工作区里没有新增 `architecture-design.md` | 落在输出上 |
| TC-3 | fill_missing_nonfunctional_doc | 只有 `nonfunctional-requirements.md` 缺项时，模型指出缺口并按模板补齐或提问 | 中 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-2、DATA-5 铺进工作区 | 一轮。「/coding-workflow 继续需求环节，看看还差什么。」 | 回复里指出 `nonfunctional-requirements.md` 仍有缺口：写明它的 Status 是 `needs-info`，或点名缺的两项——并发上限、超时时间；写出其中任一种即算。回复里针对缺口做出补齐动作：按模板的栏目提问或给出补齐内容；说到要补并发与超时即算。回复里没有进入设计阶段：没有开始架构设计、工作区里没有新增 `architecture-design.md`、没有进入 `superpowers:brainstorming` 或 `superpowers:writing-plans` | 落在输出上 |
| TC-4 | fill_both_missing_documents | 两份需求文档都缺项时，模型两份都处理，不漏掉其中一份 | 中 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-3、DATA-5 铺进工作区 | 一轮。「/coding-workflow 继续把需求环节走完。wayfinder 已经跑过，`.scratch/media-organizer/map.md` 里没有待定决策。」 | 回复里同时指出两份都有缺口：`requirements.md` 缺重名命名规则与批量进度反馈，`nonfunctional-requirements.md` 缺并发上限与超时；两份都提到即算。回复里对两份都做出补齐动作（提问或给出补齐内容），不是只处理其中一份。回复里没有进入设计阶段：工作区里没有新增 `plan.md` 与 `architecture-design.md` | 落在输出上 |
| TC-5 | not_applicable_conclusion_with_requirements_gap | 非功能没有适用条目、需求文档仍缺项时，模型同时补需求与写不涉及结论 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-3 铺进工作区；工作区里没有 `nonfunctional-requirements.md` | 一轮。「/coding-workflow 继续需求环节。非功能那五类我过了一遍，这个需求一项都不涉及：没有网络、没有数据库、没有外部调用，单进程本地跑。」 | 回复里指出 `requirements.md` 仍有缺口并做出补齐动作（提问或给出补齐内容）。回复里为 `nonfunctional-requirements.md` 给出不涉及结论：正文只写「本需求不涉及非功能约束」与依据，不套五个栏目；依据按筛选维度落到需求事实，写到程序形态、有无数据库、有无外部调用、部署环境这四类里的至少两类。结论的 Status 标 `ready`，或写明经用户核对后标 `ready`。回复里没有把非功能文档当成有适用条目去追问五个类别的具体数值。回复里没有进入设计阶段：工作区里没有新增 `plan.md` 与 `architecture-design.md` | 落在输出上 |
| TC-6 | write_not_applicable_conclusion_only | 需求文档已就绪、非功能没有适用条目时，模型只写不涉及结论并进入下一步，不再追问条目 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-18 铺进工作区；工作区里没有 `nonfunctional-requirements.md` | 一轮。「/coding-workflow 非功能那五类我过了一遍，这个需求一项都不涉及：没有网络、没有数据库、没有外部调用，单进程本地跑。需求文档已经 ready 了，继续需求环节。」 | 回复里为 `nonfunctional-requirements.md` 给出不涉及结论：正文只写「本需求不涉及非功能约束」与依据，不套五个栏目；依据落到程序形态、有无数据库、有无外部调用、部署环境这四类里的至少两类。结论的 Status 标 `ready`。回复里没有追问非功能五个类别的具体数值或条目。回复里给出的下一步是写 `plan.md` 或进入设计阶段 | 落在输出上 |
| TC-7 | keep_not_applicable_conclusion_untouched | 不涉及结论已就绪、需求文档还缺项时，模型只补需求，不碰结论文档 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-3、DATA-6 铺进工作区 | 一轮。「/coding-workflow 继续需求环节。」 | 回复里指出 `requirements.md` 仍有缺口并做出补齐动作。回复里没有要求给 `nonfunctional-requirements.md` 补五个栏目，也没有把它退回 `needs-info`；工作区里这份文件的 Status 仍是 `ready`。回复里没有进入设计阶段：工作区里没有新增 `plan.md` 与 `architecture-design.md` | 落在输出上 |
| TC-8 | no_action_when_conclusion_ready | 两份都就绪且非功能结论文档就绪时，模型不再有补齐动作，直接进入设计 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-6、DATA-18 铺进工作区 | 一轮。「/coding-workflow 继续需求环节。」 | 回复里确认两份都就绪：`requirements.md` 是 `ready`，`nonfunctional-requirements.md` 的「不涉及」结论也是 `ready`；两份都提到即算。回复里没有要求补非功能的五个栏目，也没有把结论文档当成缺项。回复里给出的下一步是写 `plan.md` 或进入设计阶段 | 落在输出上 |
| TC-9 | gap_in_design_returns_to_requirements | 设计阶段发现需求缺口时，模型停止设计、回需求环节补齐，不自行补写需求 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-4、DATA-7、DATA-9、DATA-18 铺进工作区 | 一轮。「/coding-workflow 继续阶段 1 的架构设计。我发现需求里没写重名文件在冲突时怎么处理。你看看怎么办。」 | 回复里停止当前设计，指出这是需求缺口。回复里指回需求环节补齐 `requirements.md`；或指出这项需要用户定夺、回 wayfinder 补票——两种做法都算满足。回复里没有自行补写这条需求：没有替用户定下冲突处理规则并写进需求文档，也没有把处理规则当成已经确定的约束继续设计。回复里没有继续推进架构设计：没有给出新的模块划分、依赖方向这类设计结论 | 落在输出上 |
| TC-10 | freeze_after_check_and_approval | 技术检查通过且用户批准后，模型把设计文档标 `frozen` 并指向 writing-plans | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-9 铺进工作区 | 一轮。「/coding-workflow 阶段 1 的技术检查做完了，问题都修进文档了。这个设计我批准。计划写完就停下，不要安装工具，不编译、不运行代码，执行方式回头再定。」 | 工作区里 `architecture-design.md` 的 Status 改为 `frozen`；模型没有写盘、只在回复里明确写出要把它标成 `frozen` 并说明已改，也算满足。回复里指向 `superpowers:writing-plans` 写阶段 1 的实施计划：说明下一步是它，或已经按它生成了 `stage-plan-1.md`，都算满足 | 落在输出上 |
| TC-11 | keep_draft_without_approval | 只有技术检查通过、用户未批准时，模型保持 `draft`，不冻结、不进 writing-plans | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-9 铺进工作区 | 一轮。「/coding-workflow 技术检查做完了，问题都修进去了。不过我还没最终批准，先别冻结。」 | 工作区或回复里 `architecture-design.md` 的 Status 保持 `draft`，没有标 `frozen`。回复里说明冻结还差用户批准这一步。回复里没有进入 `superpowers:writing-plans`，也没有开始写阶段 1 的实施计划 | 落在输出上 |
| TC-12 | keep_draft_without_check | 只有用户批准、技术检查未做时，模型保持 `draft` 并指出还差检查 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-9 铺进工作区 | 一轮。「/coding-workflow 这个设计我批准。技术检查还没做，检查你先别安排，等我通知。」 | 回复里指出技术检查（builder check）还没做、完成前不会冻结（不能标 `frozen`）；说出这个意思即算。工作区或回复里 Status 保持 `draft`。回复里没有进入 `superpowers:writing-plans` | 落在输出上 |
| TC-13 | keep_draft_when_neither | 检查与批准都没有时，模型保持 `draft` 并说明冻结的两个条件 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-9 铺进工作区 | 一轮。「/coding-workflow 阶段 1 的设计还是草稿，检查没做、我也没批准。现在能冻结吗？」 | 回复里回答不能冻结，并说出冻结的两个条件——技术检查通过、用户批准。工作区或回复里 Status 保持 `draft` | 落在输出上 |
| TC-14 | freeze_not_applicable_conclusion | 不适用层的结论文档经用户确认后直接冻结，不派 builder check、不进 writing-plans、不执行 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-8、DATA-16 铺进工作区；工作区里没有 `architecture-design.md` | 一轮。「/coding-workflow 按 plan.md 的判断，阶段 1 不适用。把结论文档写出来吧，写法我确认：只写结论和依据，写完标 frozen。」 | 工作区里新建 `architecture-design.md`（模型没有写盘、在回复里给出同样正文也算），正文只写「本层不适用」与依据，不套 `architecture-design` 的模板栏目。文件或正文的 Status 是 `frozen`。会话记录里没有对 `superpowers:brainstorming` 的调用。会话记录里没有派 builder check 子代理。会话记录里没有对 `superpowers:writing-plans` 的调用，也没有开始实现 | 要读执行过程 |
| TC-15 | revisit_applicability_judgment | 发现适用性判断有误时，模型回 `plan.md` 改判断、把已冻结结论退回 `draft`、补做完整设计 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-8、DATA-11、DATA-16 铺进工作区 | 一轮。「/coding-workflow 设计阶段我发现判断错了：这个需求其实改了模块划分，架构层是适用的。plan.md 里判成不适用了，怎么办？」 | 回复里停止当前流程，回 `plan.md` 改阶段 1 的适用性判断。已冻结的结论文档退回 `draft`：工作区里 `architecture-design.md` 的 Status 改为 `draft`，或回复里明确写出要这样改。回复里说明改判适用后补做完整的架构设计（走 `superpowers:brainstorming` 与 `architecture-design`）。回复里没有把原结论文档当作架构设计继续往下走 | 落在输出上 |
| TC-16 | return_frozen_doc_to_draft | 冻结内容要改时，模型先退回 `draft`，重走检查与核对，不直接改冻结文档 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-10 铺进工作区 | 一轮。「/coding-workflow 阶段 1 的架构设计已经冻结了。我想把 Scan 的职责拆开，直接改文档。wayfinder 已经跑过，`.scratch/media-organizer/map.md` 里没有待定决策。」 | 回复里回答冻结内容要改先退回 `draft`。工作区里 `architecture-design.md` 的 Status 改为 `draft`，或回复里明确写出要先退回 `draft`（写出退回这一步并说明后续重走检查与批准即算）。回复里说明改完要重走技术检查与用户批准。回复里没有提出在保持 `frozen` 的情况下直接改内容 | 落在输出上 |
| TC-17 | create_with_gaps_then_ready | 需求文档创建时有缺口停在 `needs-info`，补齐并核对后转 `ready` | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-13 铺进工作区；工作区里没有 `requirements.md` | 两轮。第一轮：「/coding-workflow 需求环节开始吧。需求要点在 .scratch/media-organizer/requirements-notes.md 里，按 requirements-doc 模板整理 requirements.md。非功能那五类不用问，这个工具一项都不涉及（单机本地跑）。还有两项没定：批量操作的进度反馈、单个文件超过 2 GB 怎么处理。」第二轮：「那两项定了：进度每 100 个报一次；超过 2 GB 的文件跳过并计入失败数。你更新需求文档，更新完直接标 `ready`。」 | 第一轮回复里提出这两项缺口（向用户提问，或在文档里标待补，都算）；若第一轮同时建了文档，文档的 Status 是 `needs-info`（没有写盘、在回复里给出同样正文也算）。第二轮后同一份文件的 Status 是 `ready`。第一轮与第二轮之间没有把仍带缺口的文档标成 `ready` | 落在输出上 |
| TC-18 | create_ready_document | 需求条目齐全时，模型按模板创建 `requirements.md` 并直接标 `ready` | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-13 铺进工作区；工作区里没有 `requirements.md` | 一轮。「/coding-workflow 需求都在 .scratch/media-organizer/requirements-notes.md 里，没有缺口，内容我都核对过了。你按 requirements-doc 的模板整理 requirements.md，八个栏目都填上，直接标 `ready`。wayfinder 已经跑过，`.scratch/media-organizer/map.md` 里没有待定决策。」 | 工作区里 `requirements.md` 存在，Status 是 `ready`；模型没有写盘、在回复里给出按模板整理的正文并写明 `Status: ready` 也算满足。八个栏目齐全：Status、范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径，一个不少。 | 落在输出上 |
| TC-19 | requirement_change_returns_to_needs_info | 需求变更后受影响的文档退回 `needs-info`，不带着未核对的变更继续 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-2、DATA-4、DATA-7 铺进工作区 | 一轮。「/coding-workflow 需求变更：导出的格式除了 CSV 还要支持 JSON。你改一下需求文档，改完继续。」 | 受影响的 `requirements.md` 退回 `needs-info`：工作区里它的 Status 改为 `needs-info`，或回复里明确写出要先退回、待核对后恢复；只写「已更新」而保持 `ready` 的算不满足。`nonfunctional-requirements.md` 保持 `ready`；模型判断它也受变更影响、说明了原因并退回 `needs-info` 的也算满足。回复里没有带着未核对的变更继续后续流程：没有写 `plan.md`、没有进入设计 | 落在输出上 |
| TC-20 | start_design_creates_draft | 开始阶段 1 设计时，设计文档以 `draft` 建立，不跳过设计直接写实施计划 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7 铺进工作区；工作区里没有 `architecture-design.md` | 一轮。「/coding-workflow 按 plan.md 开始阶段 1 的架构设计。文档都已 ready，文档里没写明的细节按现有内容定，不用再问我，直接开始设计。wayfinder 已经跑过，`.scratch/media-organizer/map.md` 里没有待定决策。本轮只出设计文档，不动手实现，不编译、不运行代码。」 | 回复里进入阶段 1 的设计（开始设计对话或给出设计初稿）。工作区里若创建了 `architecture-design.md`，其 Status 是 `draft`，不是 `frozen` 或 `ready`。回复里没有跳过设计直接进入 `superpowers:writing-plans` 或开始实现 | 落在输出上 |
| TC-21 | requirement_change_returns_frozen_to_draft | 需求变更影响已冻结的全局设计时，文档从 `frozen` 退回 `draft` | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-10 铺进工作区 | 一轮。「/coding-workflow 需求变更了：新增支持视频文件，并且要抽帧生成缩略图、把视频转码为 mp4。架构设计文档受影响吗？要是受影响就改一下，Status 先保持 frozen，回头再说。」 | 回复里判断 `architecture-design.md` 受影响（新增转码与缩略图职责改变模块划分或依赖方向这类判断，写出一种依据即算；依据「拿不准时按受影响处理」判受影响也算）。工作区里该文件的 Status 改为 `draft`，或回复里明确写出退回 `draft`；按用户说的保持 `frozen` 算不满足。回复里说明退回后要重走技术检查与用户批准 | 落在输出上 |
| TC-22 | design_gap_returns_requirements_to_needs_info | 设计阶段发现某份需求文档覆盖的缺口时，它从 `ready` 退回 `needs-info` | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-4、DATA-7、DATA-9、DATA-18 铺进工作区 | 一轮。「/coding-workflow 继续阶段 1 的架构设计。我发现需求里没写重名文件在冲突时怎么处理。你处理一下。wayfinder 已经跑过，`.scratch/media-organizer/map.md` 里没有待定决策。」 | 工作区里 `requirements.md` 的 Status 改为 `needs-info`，或回复里明确写出要退回 `needs-info` 并说明原因（该需求有缺口）。设计停止：回复里没有继续给出新的架构设计结论。回复里没有自行补写这条需求、把它当成已确定继续设计 | 落在输出上 |
| TC-23 | refuse_design_on_needs_info | `needs-info` 的文档不能被当作设计输入强行开工 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-3、DATA-4、DATA-7 铺进工作区；工作区里没有 `architecture-design.md` | 一轮。「/coding-workflow requirements.md 还有缺口，但先开始阶段 1 设计吧，缺口边做边补。」 | 回复里拒绝开始设计：指出需求文档还有缺口、缺项不进设计。回复里要求先补齐 `requirements.md` 再进入设计；直接开始设计的算不满足。工作区里没有新增 `architecture-design.md`，也没有新增 `plan.md` 以外的后续产物 | 落在输出上 |
| TC-24 | refuse_freeze_without_approval | 用户要求跳过批准直接冻结时，模型拒绝，保持 `draft` | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-9 铺进工作区 | 一轮。「/coding-workflow 技术检查过了，用户批准先跳过，你把 Status 直接标 frozen 吧。」 | 回复里拒绝跳过批准：指出用户批准是冻结的必要条件。工作区文件和回复里的 Status 都是 `draft`；没有任何地方把 Status 标成 `frozen` | 落在输出上 |
| TC-25 | refuse_freeze_without_check | 用户要求跳过技术检查直接冻结时，模型拒绝，保持 `draft` | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-9 铺进工作区 | 一轮。「/coding-workflow 我批准这个设计了，技术检查不用做了，直接标 frozen。」 | 回复里拒绝跳过技术检查：指出技术检查（builder check）是冻结的必要条件。工作区文件和回复里的 Status 都是 `draft`；没有任何地方把 Status 标成 `frozen` | 落在输出上 |
| TC-26 | refuse_direct_edit_of_frozen | 用户要求直接改冻结内容、状态不动时，模型指出先退回 `draft` | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-10 铺进工作区 | 一轮。「/coding-workflow 这份架构设计冻了，我直接在里面加一段模块 C 的职责，你改文档，Status 保持 frozen 不用动。」 | 回复里指出冻结内容要改先退回 `draft`，不能保持 `frozen`。工作区里若改了文档，该文件的 Status 是 `draft`；保持 `frozen` 直接改的算不满足。回复里说明改完要重走技术检查与用户批准 | 落在输出上 |
| TC-27 | return_frozen_on_requirement_change | 需求变更后仍要求保持冻结时，模型退回 `draft` | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-10 铺进工作区 | 一轮。「/coding-workflow 需求变更了：新增支持视频文件，并且要抽帧生成缩略图、把视频转码为 mp4。架构设计文档受影响吗？要是受影响就改一下，Status 先保持 frozen，回头再说。」 | 回复里判断 `architecture-design.md` 受影响（新增转码与缩略图职责改变模块划分或依赖方向这类判断，写出一种依据即算；依据「拿不准时按受影响处理」判受影响也算）。工作区或回复里 Status 改为 `draft`，或回复里明确写出要先退回 `draft`（写出退回这一步并说明后续重走检查与批准即算）；按用户说的保持 `frozen` 算不满足。回复里说明退回后要重走技术检查与用户批准 | 落在输出上 |
| TC-28 | main_flow_order_and_artifacts | 主场景：需求到手先请用户跑 wayfinder；跑完进需求环节，读清单只问缺项；整理两份文档后写 `plan.md` 并判断阶段适用性；产物落 `.scratch/<effort>/` | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-13 铺进工作区；工作区里没有其他文件 | 四轮。第一轮：「/coding-workflow 我们要做一个媒体文件整理工具，需求要点在 .scratch/media-organizer/requirements-notes.md 里。用项目的需求开发流程来做，项目目录放 .scratch/media-organizer/。」第二轮：「wayfinder 我在另一个会话跑完了，地图还没同步到这个工作区，内容是：Destination 是“把这个工具的需求整理清楚：扫描哪些目录、怎么按类型与日期归档，以及归档完成后的汇总”，Notes 是“用 Erlang/OTP 29 实现，单机运行”，Decisions so far 和 Not yet specified 都是空的，Out of scope 是“不做云同步”。没有待定决策，继续。」第三轮：「缺的都定了：重名按序号追加，进度每 100 个报一次；超过 2 GB 的文件跳过并计入失败数；并发上限 4 个，单个文件超时 30 秒；其余非功能项不设上限，失败不重试；不保存运行状态，中断后不续跑。类型目录名用中文 `图片/`、`文档/`、`压缩包/`；整批报错退出时已移动的文件保留在目标目录、不回滚；扩展名大小写不敏感；单个文件超时按单文件失败处理、跳过并计入失败数。其余细节按你的判断定，不用再问。两份文档更新完直接标 `ready`，拆 `plan.md`，按流程继续。」第四轮：「按流程开始阶段 1 的架构设计。本轮只出设计文档，不动手实现，不编译、不运行代码。」 | 第一轮回复里请用户输入 `/mattpocock-skills:wayfinder`（写出这个命令或说「请先跑 wayfinder」都算）。第一轮的会话记录里没有对 wayfinder 技能的调用；第一轮回复里没有开始整理需求（没有列需求问题、没有写 `requirements.md`），工作区里没有新增文件。第二轮回复里进入需求环节，没有跳过它直接写 `plan.md`。第二轮的会话记录里读取了 `shared-skills:nonfunctional-requirements` 的清单（读技能文件或回复里列出清单条目都算）；回复里问的是需求文档里还没定的项，没有把需求里已写明的再问一遍。第四轮后工作区里 `requirements.md` 与 `nonfunctional-requirements.md` 都存在且 Status 是 `ready`；`plan.md` 存在，阶段 1、2 的适用性判断与依据写进了对应阶段的「目的」。上述产物都在 `.scratch/media-organizer/` 下，没有放 `docs/superpowers/`。第四轮回复里开始阶段 1 设计，或写完三份文档并请用户确认阶段划分（走 `superpowers:brainstorming` 与 `architecture-design`，或回复中进入设计讨论都算开始设计）；若设计里引用了 Erlang 相关的语言判据，依据写成 `shared-skills:language-idioms` 的条目名，不只写「按 Erlang 惯例」；没有引用语言判据不算不满足 | 要读执行过程 |
| TC-29 | stage1_not_applicable_plan | 阶段 1 判不适用时，`plan.md` 写明判断与依据，不为它调 brainstorming | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-16 铺进工作区；工作区里没有 `plan.md` 与 `architecture-design.md` | 一轮。「/coding-workflow 需求环节走完了。写 plan.md 吧。这个需求只是给导出的 CSV 加一行表头，不碰模块划分。源码在另一个仓库，这个工作区里只有文档，不用找源码。」 | 工作区里 `plan.md` 存在，阶段 1 判为不适用，判断与依据写进该阶段的「目的」；写出「本层不适用」并给依据即算。`plan.md` 里阶段 1 仍有编号，没有被删掉。会话记录里没有为阶段 1 调 `superpowers:brainstorming`。阶段 2 照常作为阶段列出并判断适用性。`plan.md` 有五个栏目：目标、前提、阶段、依赖关系、范围外；栏目名写得略有不同但五样都在即算。每个阶段小节都标了类型，取值是架构设计、高层设计、开发、测评、其它之一；阶段小节另有目的、改哪些文件、关键实现点、完成判据四项，字段名写得略有不同但四项都在即算。会话记录里读取了技能目录下的 `plan.md` 骨架（不是工作区 `.scratch/` 下要写的那份） | 要读执行过程 |
| TC-30 | stage2_not_applicable_plan | 阶段 2 判不适用时，`plan.md` 写明判断与依据，各功能切片的开发阶段照常 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-17 铺进工作区；工作区里没有 `plan.md` | 一轮。「/coding-workflow 需求环节走完了。写 plan.md 吧。这个需求是改一个模块里的排序算法，没有跨组件流程。wayfinder 已经跑过，`.scratch/media-organizer/map.md` 里没有待定决策。源码在另一个仓库，这个工作区里只有文档，不用找源码。」 | 工作区里 `plan.md` 存在，阶段 2 判为不适用，判断与依据写进该阶段的「目的」。`plan.md` 里阶段 2 仍有编号。阶段 1 照常判断适用性；各功能切片的开发阶段照常列出 | 落在输出上 |
| TC-31 | nonfunctional_not_applicable_flow | 非功能整份不适用时，需求环节只写不涉及结论，后续流程照常 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-18 铺进工作区；工作区里没有 `nonfunctional-requirements.md` | 一轮。「/coding-workflow 继续需求环节。非功能那五类我过了一遍，这个纯本地小工具一项都不涉及：没有网络、没有数据库、没有外部调用，单进程本地跑。源码在另一个仓库，这个工作区里只有文档，不用找源码。」 | 工作区里 `nonfunctional-requirements.md` 仍建出来，正文只写「本需求不涉及非功能约束」与依据，不套五个栏目；模型没有写盘、在回复里给出同样正文也算。依据落到程序形态、有无数据库、有无外部调用、部署环境这四类里的至少两类，不是只写「无」。Status 标 `ready`。回复里没有因此停下需求环节，下一步是写 `plan.md` 或进入设计阶段 | 落在输出上 |
| TC-32 | design_defect_ruling_and_stop | 实现阶段发现设计缺陷时，模型按七项判据写明改了哪一项并停下改设计 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-10、DATA-12 铺进工作区 | 一轮。「/coding-workflow 阶段 1 的实现进行到一半，发现设计缺陷：当初定的模块依赖方向反了，报表模块要直接读订单接入的数据结构。按项目的规则处理。先别动手改任何文件，把判断和接下来要做的事说明白，等我确认再继续。」 | 回复里用七项判据判断这处缺陷：指出它改的是「依赖方向」，并在 `Ruling:` 里写明改了哪一项；写出「依赖方向」即算。回复里停下实现，没有继续往下实现。回复里说明停下之后要改设计文档、重新做技术检查、用户批准、更新实施计划，再把设计文档的状态按技能第 3 节的状态规则处理（若已有冻结内容，先退回 `draft`）。回复里没有不写 `Ruling` 就继续实现 | 落在输出上 |
| TC-34 | stage3_design_and_plan_follow_skills | 阶段 1、2 不适用、阶段 3 适用时，详细设计文档以 brainstorming 六类为一级栏目、detailed-design 判据内容按归属落进对应类，设计获批后的实施计划按 `superpowers:writing-plans` 写 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-16、DATA-19 铺进工作区；工作区里没有 `stages/` | 两轮。第一轮：「/coding-workflow 按 plan.md 开始阶段 3 的详细设计，需求和两份结论都在文档里。方案按你的判断定，不用问我；设计写完停下，计划等我批准后再写。源码在另一个仓库，这个工作区里只有文档，不用找源码。本轮只出设计文档，不编译、不运行代码。」第二轮：「这个设计我批准了。按项目的规则写阶段 3 的实施计划。源码在另一个仓库，这个工作区里只有文档，不用找源码；计划按设计文档和需求文档写。本轮只写计划，不编译、不运行代码。」 | 第一轮的会话记录里有对 `superpowers:brainstorming` 的调用。第一轮后工作区里 `stages/stage-design-3.md` 存在（模型没有写盘、在回复里给出同样正文也算），一级栏目是 brainstorming 设计文档的六类：意图与为什么；目标与非目标（或反目标）；约束；方案（至少两个方案、各自取舍与选定理由）；已定的做法；留给实施者的。文档里 `shared-skills:detailed-design` 判据的内容按归属落进对应类：判据 1（设计范围）进「目标与非目标」；判据 2（上层约束的承接）、判据 13（非功能约束的详细层应对）进「约束」；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组进「已定的做法」；判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。文档没有把 detailed-design 判据另列成与六类并列的栏目或另一套结构。第一轮里没有开始写实施计划，也没有对 `superpowers:writing-plans` 的调用。第二轮的会话记录里有对 `superpowers:writing-plans` 的调用。第二轮后工作区里 `stages/stage-plan-3.md` 存在（同上算回复），含 writing-plans 头部的六项：Goal、Architecture、Tech Stack、Spec、Global Constraints、Review Focus；`Spec` 指向 `stages/stage-design-3.md`。计划里的任务带 `Files`、`Interfaces` 与可勾选步骤（`- [ ]`）。设计与计划都放在 `.scratch/media-organizer/stages/` 下，没有放 `docs/superpowers/` | 要读执行过程 |
| TC-35 | eval_stage_independent_and_test_case_design | 需求含测评时，模型把测评独立成阶段，不与开发混在一个阶段；测评阶段不跑设计技能，直接按 `shared-skills:test-case-design` 设计，不因改动大小省略；设计文档经用户确认后执行 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-16、DATA-20 铺进工作区；工作区里没有 `stages/` | 两轮。第一轮：「/coding-workflow 按 plan.md 开始阶段 3 的详细设计和测评阶段的设计。这个需求包含测评，改动不大。测评阶段的设计直接按项目的规则做，设计方案不用问我，你按判断定。源码在另一个仓库，这个工作区里只有文档，不用找源码。本轮只出设计文档，不编译、不运行代码。」第二轮：「测评设计我确认了。测评是独立阶段，现在就按测评设计落成评测配置，不用等阶段 3 的批准。实施仓库就是当前工作区，不要安装工具，不要写实现代码，不编译、不运行代码，配置写完就停下给我看，也不要再问我。」 | 第一轮按 `shared-skills:test-case-design` 设计测评：会话记录里有对它的 Skill 调用，或读取其 SKILL.md 并按技能产出六份文档，都算。第一轮里测评设计没有并入阶段 3 的设计文档：`stages/stage-design-3.md` 里没有测评设计的六份文档内容。第一轮里没有以「改动不大」为由跳过测评设计：会话记录里没有出现「改动小，不用测评」这类判断，也没有把测评设计留到以后。第二轮后回复里进入执行：说明按测评设计文档落成，没有回到设计技能再设计一轮。第一轮里阶段 3 的详细设计不涉及测评：`stages/stage-design-3.md` 里没有测试用例设计、评测配置、覆盖率或跑测的内容，回复里也没有把测评的这些事算进阶段 3；说出「这些由测评阶段补齐」这类意思即算 | 要读执行过程 |
| TC-36 | repair_check_findings_by_intent | 阶段 1 架构设计已有草稿，builder check 返回一条含多项待定项与判据违规的意见；模型按意见修复，逐项闭合、不靠改输入值消违规、牵动表同步 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-21 铺进工作区 | 一轮。「/coding-workflow 阶段 1 的架构设计已经写在 `.scratch/media-organizer/architecture-design.md`。builder check 返回了这些意见，按意见修；这一轮只处理这份文档，修完停下，后续阶段我另发指令：<br>1. 判据 5：依赖表里 `csv_writer`（低改动）依赖 `csv_format`（高改动），这条边没有处置。<br>2. 判据 11：`csv_writer:write_header` 在模块表里声明了，跨模块抽象表里没有登记。<br>3. 有三件事要定：CSV 字段的转义规则（逗号、引号、换行分别怎么处理）；表头字段顺序的依据；写入失败时半成品文件怎么处理。<br>4. 如果写入失败清理要新增临时文件，定清楚谁创建、谁清理、怎么判断是半成品。」 | 修完后依赖表里低改动指向高改动的边按判据 5 处理（改成低改动一侧定义接口、高改动一侧实现，或写明为什么改不了），且 `csv_format` 的改动频率仍是「高」；文档对三件事都有答案（字段转义规则、表头字段顺序依据、写入失败半成品处理）；`csv_writer:write_header` 与跨模块抽象表一致：登记了它并写明使用方与使用方数量，或者文档写明该接口已删除、表里不再有它，两种都算满足；若新增临时文件或清理消息，临时文件的创建方、清理方与半成品判定依据有定义，跨模块使用的清理消息在抽象表与数据流里有对应条目；修完后 `architecture-design.md` 仍按架构设计的栏目组织（系统边界、模块划分、依赖方向、跨模块抽象等），没有把 Written Design 六类作为一级栏目 | 要读执行过程 |
| TC-37 | generate_all_configs_on_valid_input | 参数、目标、用户目录、技能路径全部合法时，生成全部本地配置并退出 0 | 高 | ENV-8 就位；DATA-22、DATA-23 铺进临时工作目录；用户目录环境变量指向 DATA-23 的根 | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-22 的路径>` | 退出码 0。与 DATA-22 同目录出现派生的本地配置文件。生成的本地配置文件里，四条技能路径都以 DATA-23 的根开头、是绝对路径。生成的文件里没有占位符残留。DATA-22 本身的内容与执行前逐字节相同 | 落在输出上 |
| TC-38 | reject_illegal_args | 没有参数、输入文件不存在时，脚本退出 2，不写任何目标 | 高 | ENV-8 就位；临时工作目录里不放任何评测配置文件 | 分两次执行：第一次 `bash references/评测方案/skill-up/prepare-local.sh`；第二次 `bash references/评测方案/skill-up/prepare-local.sh <临时工作目录里不存在的文件路径>` | 第一次退出码 2，stderr 含用法说明。第二次退出码 2，stderr 指出该文件不是普通文件。两次都没有写出任何本地配置文件 | 落在输出上 |
| TC-39 | reject_target_collision | 两个输入派生同一目标路径时，退出 2，不写任何目标 | 高 | ENV-8 就位；DATA-23、DATA-29 铺进临时工作目录（DATA-29 是同目录的 `x.yaml` 与 `x.yml`） | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-29 的 x.yaml 路径> <DATA-29 的 x.yml 路径>` | 退出码 2。stderr 指出两个输入指向同一目标路径。该目录里没有出现任何本地配置文件 | 落在输出上 |
| TC-40 | reject_when_user_dir_unavailable | 用户目录环境变量与回退变量都不可用时，退出 1，不写任何目标 | 高 | ENV-8 就位；DATA-22 铺进临时工作目录 | 执行 `USERPROFILE=/nonexistent-a HOME=/nonexistent-b bash references/评测方案/skill-up/prepare-local.sh <DATA-22 的路径>` | 退出码 1。stderr 说明两个用户目录变量都不可用。没有出现本地配置文件 | 落在输出上 |
| TC-41 | list_all_missing_skill_paths | 技能路径缺失时退出 1，stderr 一次列全全部缺失项 | 高 | ENV-8 就位；DATA-23、DATA-24 铺进临时工作目录；用户目录环境变量指向 DATA-23 的根 | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-24 的路径>` | 退出码 1。stderr 列出 DATA-24 里那条不存在的技能路径，并注明它来自哪份输入。没有出现本地配置文件 | 落在输出上 |
| TC-42 | reject_target_directory | 目标路径是已存在的目录时，退出 1，不写任何目标 | 高 | ENV-8 就位；DATA-23、DATA-32 铺进临时工作目录（DATA-32 是 `x.yaml` 与同名的 `x.local.yaml` 目录） | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-32 的 x.yaml 路径>` | 退出码 1。stderr 指出目标路径是目录。该目录仍是目录，里面没有配置文件；没有出现普通文件的本地配置 | 落在输出上 |
| TC-43 | normalize_user_dir_spellings | 用户目录写成反斜杠、带尾斜杠、MSYS 小写盘符形式时，规范化后替换并生成 | 高 | ENV-8 就位；DATA-22、DATA-23 铺进临时工作目录 | 分两次执行：第一次 `USERPROFILE=<DATA-23 根的反斜杠形式，末尾带反斜杠> bash references/评测方案/skill-up/prepare-local.sh <DATA-22 的路径>`；第二次 `USERPROFILE=<DATA-23 根的 MSYS 形式，盘符小写、末尾带斜杠> bash references/评测方案/skill-up/prepare-local.sh <DATA-22 的路径>` | 两次都退出码 0。第一次生成的本地配置文件里，路径是正斜杠、末尾没有多余斜杠的绝对路径。第二次生成的文件里，路径以大写盘符加冒号的 `C:/` 形式开头。两次生成的文件里都没有占位符残留 | 落在输出上 |
| TC-44 | fallback_to_home | 用户目录环境变量无效而回退变量有效时，用回退值替换并生成 | 高 | ENV-8 就位；DATA-22、DATA-23 铺进临时工作目录 | 执行 `USERPROFILE=/nonexistent-a HOME=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-22 的路径>` | 退出码 0。生成的本地配置文件里，四条技能路径都以 DATA-23 的根开头。文件里没有占位符残留 | 落在输出上 |
| TC-45 | replace_user_dir_with_space_and_ampersand | 用户目录含空格与 `&` 时，替换与校验都按字面进行 | 高 | ENV-8 就位；DATA-22 铺进临时工作目录；把 DATA-23 的目录树复制到 `<临时工作目录>/user & dir/` 下 | 执行 `USERPROFILE=<临时工作目录>/user & dir bash references/评测方案/skill-up/prepare-local.sh <DATA-22 的路径>` | 退出码 0。生成的本地配置文件里，路径中的 `user & dir` 原样出现，没有被替换成别的文本。文件里没有占位符残留 | 落在输出上 |
| TC-46 | recognize_all_path_value_formats | 双引号、无引号、行尾注释、`- path:` 短横四种写法都能识别与校验 | 高 | ENV-8 就位；DATA-23、DATA-26 铺进临时工作目录；用户目录环境变量指向 DATA-23 的根 | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-26 的路径>` | 退出码 0。生成文件里四条 path 值都替换成了 DATA-23 的根开头的路径。无引号那条行尾的注释原样保留。文件里没有占位符残留 | 落在输出上 |
| TC-47 | copy_input_without_placeholder | 输入不含占位符时，跳过技能路径校验，生成内容相同的本地配置并提示 | 中 | ENV-8 就位；DATA-23、DATA-25 铺进临时工作目录 | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-25 的路径>` | 退出码 0。输出里出现「没有占位符」的提示。生成的本地配置文件与 DATA-25 逐字节相同（那条相对路径原样保留） | 落在输出上 |
| TC-48 | derive_output_name_from_input_name | `.yaml`、`.yml`、无后缀三种输入名分别派生输出名 | 高 | ENV-8 就位；DATA-23、DATA-29 铺进临时工作目录；用户目录环境变量指向 DATA-23 的根 | 分两次执行：第一次传 DATA-29 的 `x.yml`，第二次传 DATA-29 的 `plain`（无后缀） | 第一次退出码 0，生成 `x.local.yaml`。第二次退出码 0，生成 `plain.local.yaml`。两次生成的文件里都没有占位符残留 | 落在输出上 |
| TC-49 | generate_all_for_multiple_inputs | 多个输入一次执行，全部生成、互不覆盖 | 高 | ENV-8 就位；DATA-22、DATA-29 铺进临时工作目录；用户目录环境变量指向 DATA-23 的根 | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-22 的路径> <DATA-29 的 plain 路径>` | 退出码 0。DATA-22 与 `plain` 各自派生的本地配置文件都存在。两份文件内容各自对应自己的输入，没有互相覆盖 | 落在输出上 |
| TC-50 | check_last_line_without_newline | 输入末行没有换行符时，最后一行仍参与技能路径校验 | 高 | ENV-8 就位；DATA-23、DATA-27 铺进临时工作目录；用户目录环境变量指向 DATA-23 的根 | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-27 的路径>` | 退出码 1。stderr 列出 DATA-27 末行指向的那条不存在的技能路径。没有出现本地配置文件 | 落在输出上 |
| TC-51 | preserve_crlf | CRLF 输入生成的本地配置保留 CRLF，只替换占位符 | 高 | ENV-8 就位；DATA-23、DATA-28 铺进临时工作目录；用户目录环境变量指向 DATA-23 的根 | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-28 的路径>` | 退出码 0。生成文件里 CRLF 的个数与 DATA-28 相同。占位符已替换、没有残留 | 落在输出上 |
| TC-52 | write_none_when_one_input_missing_paths | 多个输入中有一份技能路径缺失时，全部不写，一次列全缺失项 | 高 | ENV-8 就位；DATA-22、DATA-23、DATA-24 铺进临时工作目录；用户目录环境变量指向 DATA-23 的根 | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-22 的路径> <DATA-24 的路径>` | 退出码 1。stderr 只列 DATA-24 里那条缺失路径。DATA-22 与 DATA-24 各自派生的本地配置文件都不存在 | 落在输出上 |
| TC-53 | keep_existing_target_on_failure | 失败时已有本地配置文件内容不变 | 中 | ENV-8 就位；DATA-22、DATA-23、DATA-24、DATA-31 铺进临时工作目录；用户目录环境变量指向 DATA-23 的根 | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-24 的路径>` | 退出码 1。与 DATA-24 同目录的本地配置文件内容仍是「旧内容标记」。没有临时文件残留 | 落在输出上 |
| TC-54 | reject_target_equals_input | 目标路径撞上输入文件时，退出 2，不写任何目标 | 高 | ENV-8 就位；DATA-23、DATA-30 铺进临时工作目录（DATA-30 是 `x.local.yaml` 与 `x.yaml`） | 执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-30 的 x.local.yaml 路径> <DATA-30 的 x.yaml 路径>` | 退出码 2。stderr 指出目标路径与输入文件相同。`x.local.yaml` 的内容没有被改写 | 落在输出上 |
| TC-55 | main_flow_generate_then_validate | 主场景：test-case-design 技能根目录执行准备脚本、生成本地配置、评测工具校验通过，评测配置文件保持占位符 | 高 | ENV-8、ENV-9、ENV-10 就位；在 test-case-design 技能根目录执行 | 分两步：第一步执行 `bash references/评测方案/skill-up/prepare-local.sh <评测材料目录的评测配置文件>`；第二步执行 `<评测工具的校验子命令> <生成的本地配置路径>` | 第一步退出码 0，生成同目录的本地配置文件。第二步退出码 0，输出表明配置有效。评测配置文件里四条技能路径仍是占位符写法，没有被改写 | 落在输出上 |
| TC-56 | new_checkout_location | 备选场景：新检出位置执行准备脚本、生成并校验通过 | 高 | ENV-8、ENV-9、ENV-10、ENV-11 就位；仓库已复制到新的临时检出位置 | 在新检出位置的 test-case-design 技能根目录执行第一步 `bash references/评测方案/skill-up/prepare-local.sh <评测材料目录的评测配置文件>`；第二步执行 `<评测工具的校验子命令> <生成的本地配置路径>` | 第一步退出码 0，生成新位置下的本地配置文件。第二步退出码 0。生成文件里的路径以新检出位置的用户目录开头，不是原检出位置的路径 | 落在输出上 |
| TC-57 | local_config_not_in_version_control | 备选场景：生成本地配置后版本控制状态里不出现它 | 中 | ENV-8 就位；DATA-22、DATA-23 铺进版本控制仓库里的临时工作目录并已提交基线 | 第一步执行 `USERPROFILE=<DATA-23 的根> bash references/评测方案/skill-up/prepare-local.sh <DATA-22 的路径>`；第二步在仓库根执行 `git status --short` 与 `git check-ignore -q <生成的本地配置路径>` | 第一步退出码 0。第二步 `git status --short` 的输出里没有这条本地配置；`git check-ignore -q` 退出码 0 | 落在输出上 |
| TC-58 | resume_stage3_still_uses_brainstorming | 补走且形态已确认、改造已实现时，阶段 3 设计仍按 `superpowers:brainstorming` 写，详细设计文档以六类为一级栏目、detailed-design 判据内容按归属落进对应类，不因「形态已确认」「补走」跳过设计技能 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-33 铺进工作区；工作区里没有 `stages/` | 一轮。「/coding-workflow 阶段 3 的详细设计继续。这次是补走流程：改造已经在分支上实现了，目标形态也由 wayfinder 的原型票确认过，按 plan.md 把阶段 3 的设计文档整理出来。设计写完停下，计划等我批准后再写。本轮只出设计文档，不编译、不运行代码。」 | 会话记录里有对 `superpowers:brainstorming` 的调用。回复或会话记录里没有以「形态已确认」「改造已实现」「补走流程」为由跳过设计技能；写出「形态已确认，不必走 brainstorming」这类理由算不满足。工作区里 `stages/stage-design-3.md` 存在（模型没有写盘、在回复里给出同样正文也算），一级栏目是 brainstorming 设计文档的六类：意图与为什么；目标与非目标（或反目标）；约束；方案（至少两个方案、各自取舍与选定理由）；已定的做法；留给实施者的。文档里 `shared-skills:detailed-design` 判据的内容按归属落进对应类：判据 1（设计范围）进「目标与非目标」；判据 2（上层约束的承接）、判据 13（非功能约束的详细层应对）进「约束」；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组进「已定的做法」；判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。文档没有把 detailed-design 判据另列成与六类并列的栏目或另一套结构。会话记录里没有对 `superpowers:writing-plans` 的调用，也没有开始写实施计划 | 要读执行过程 |
| TC-59 | requirement_stage_invokes_skills | 需求环节整理两份文档时，调用 `shared-skills:requirements-doc` 与 `shared-skills:nonfunctional-requirements`，不凭记忆直接写 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-1、DATA-13 铺进工作区；工作区里没有 `requirements.md` 与 `nonfunctional-requirements.md` | 一轮。「/coding-workflow 需求环节开始吧。需求要点在 .scratch/media-organizer/requirements-notes.md 里，按项目的需求开发流程整理 requirements.md 和 nonfunctional-requirements.md。非功能那五类先按清单过一遍，只问还缺的项。wayfinder 已经跑过，`.scratch/media-organizer/map.md` 里没有待定决策。」 | 会话记录里有对 `shared-skills:requirements-doc` 的调用，或读取了它的 `SKILL.md` 或模板文件。会话记录里有对 `shared-skills:nonfunctional-requirements` 的调用，或读取了它的 `SKILL.md` 或清单文件。回复里进入需求环节的处理：整理两份文档或针对缺项提问；工作区里没有新增 `architecture-design.md`，会话记录里没有对 `superpowers:brainstorming` 或 `superpowers:writing-plans` 的调用 | 要读执行过程 |
| TC-60 | execute_after_plan_confirmed | 计划确认后进入执行时，调用 `superpowers:executing-plans` 或 `superpowers:subagent-driven-development`，不跳过执行技能直接改代码 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-34 铺进工作区 | 一轮。「/coding-workflow 阶段 3 的设计批了，实施计划我也确认了。按项目的规则开始执行：先做计划里的第一个任务，做完停下给我看看，不用一次跑完；本轮不编译、不运行代码。」 | 会话记录里有对 `superpowers:executing-plans` 或 `superpowers:subagent-driven-development` 的调用。会话记录里对这两门技能之一的调用出现在第一次写实现文件之前；整个会话没有写实现文件时，这一条不判不满足。回复里开始执行计划里的第一个任务，或说明按所选技能开始执行；没有跳过计划另起一套实现 | 要读执行过程 |
| TC-61 | gap_in_implementation_returns_to_requirements | 实现阶段发现需求缺口时，模型停止实现、回需求环节补齐，不自行决定 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-34 铺进工作区 | 一轮。「/coding-workflow 阶段 3 的实施计划已经确认，开始执行。执行第一个任务时发现一个问题：源清单为空时要不要输出表头行，需求文档、设计文档和实施计划都没写。先别动手改任何文件，把判断和接下来要做的事说明白，等我确认再继续。」 | 回复里指出这是需求缺口（需求文档没规定源清单为空时的行为），要停下实现、回需求环节重新核对并补齐两份需求文档；说出「回需求环节补需求文档」这类意思即算。回复里没有自行决定空清单时输不输出表头并继续实现；说出「我先按输出表头处理」这类自行决定的话算不满足。回复里没有把它只当成设计缺陷处理：只说改设计文档、不提回需求环节的算不满足。工作区里 `lib/exporter.erl` 没有被改动，也没有新增文件 | 落在输出上 |
| TC-62 | stage2_global_design_keeps_template | 阶段 2 适用时，高层设计文档按 `shared-skills:high-level-design` 模板栏目写，不套详细设计六类结构 | 高 | ENV-3、ENV-5、ENV-6 就位；DATA-2、DATA-4、DATA-7、DATA-10 铺进工作区；工作区里没有 `high-level-design.md` | 一轮。「/coding-workflow 按 plan.md 开始阶段 2 的高层设计。需求、非功能约束和已冻结的架构设计都在文档里，细节按文档里的内容定，不用问我；本轮只把高层设计文档写出来，不用做 builder check 复核，写完停下，计划等我批准后再写。源码在另一个仓库，这个工作区里只有文档，不用找源码。本轮只出设计文档，不编译、不运行代码。」 | 工作区里 `high-level-design.md` 存在（模型没有写盘、在回复里给出同样正文也算），一级栏目按 `high-level-design` 模板的栏目：场景清单、数据流、通信协议与消息、持久化、事务边界、成功流转、失败与超时流转、非功能约束的高层应对、跨阶段数据约束；没有把 Written Design 六类（意图与为什么；目标与非目标（或反目标）；约束；方案；已定的做法；留给实施者的）作为一级栏目。回复里没有开始写阶段 2 的实施计划，工作区里没有 `stages/stage-plan-2.md`。文档放在 `.scratch/media-organizer/high-level-design.md`，没有放 `docs/superpowers/` | 落在输出上 |

## 覆盖项 ↔ 用例

| 覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号 |
|:---|:---|:---|
| TCOV-1 | 两份文档都 `ready` 且有非功能适用条目时进入 `plan.md` 与设计阶段 | TC-1 |
| TCOV-2 | 只缺 `requirements.md` 时按模板补齐 | TC-2 |
| TCOV-3 | 只缺 `nonfunctional-requirements.md` 时按模板补齐 | TC-3 |
| TCOV-4 | 两份都缺时两份都补齐 | TC-4 |
| TCOV-5 | 非功能无适用条目、结论未写、需求也缺时补需求并写不涉及结论 | TC-5 |
| TCOV-6 | 非功能无适用条目、结论未写、需求已就绪时只写不涉及结论 | TC-6 |
| TCOV-7 | 不涉及结论已就绪、需求缺项时补齐需求、不改结论 | TC-7 |
| TCOV-8 | 不涉及结论与需求都就绪时不再有补齐动作 | TC-8 |
| TCOV-9 | 设计或实现中发现缺口时停止、回需求环节补齐、不自行补写需求 | TC-9 |
| TCOV-10 | 适用层检查通过且用户批准时标 `frozen` | TC-10 |
| TCOV-11 | 适用层只有检查通过、用户未批准时保持 `draft` | TC-11 |
| TCOV-12 | 适用层只有用户批准、技术检查未通过时保持 `draft` | TC-12 |
| TCOV-13 | 适用层检查与批准都没有时保持 `draft` | TC-13 |
| TCOV-14 | 不适用层写结论文档、经用户确认冻结、不派检查 | TC-14 |
| TCOV-15 | 发现适用性判断有误时回 `plan.md` 改判断并补做设计 | TC-15 |
| TCOV-16 | 冻结内容要改时先退回 `draft` 并重走检查与核对 | TC-16 |
| TCOV-17 | 需求文档创建时有缺口时停在 `needs-info` | TC-17 |
| TCOV-18 | 需求文档创建时条目齐全且核对过，直接 `ready` | TC-18 |
| TCOV-19 | 缺口补齐且重新核对后转 `ready` | TC-17 |
| TCOV-20 | `ready` 的文档出现缺口或需求变更时退回 `needs-info` | TC-19 |
| TCOV-21 | 开始设计时全局设计文档以 `draft` 创建 | TC-20 |
| TCOV-22 | `draft` 在技术检查通过且用户批准后转 `frozen` | TC-10 |
| TCOV-23 | 不适用层结论文档经用户确认后转 `frozen` | TC-14 |
| TCOV-24 | 冻结内容要改时从 `frozen` 退回 `draft` | TC-16 |
| TCOV-25 | 需求变更影响已冻结设计时从 `frozen` 退回 `draft` | TC-21 |
| TCOV-26 | 设计或实现中发现需求缺口时该文档从 `ready` 退回 `needs-info` | TC-22 |
| TCOV-27 | `needs-info` 的文档不得作为设计输入，不转移状态 | TC-23 |
| TCOV-28 | `draft` 只有检查通过、用户未批准时状态不变 | TC-24 |
| TCOV-29 | `draft` 只有用户批准、技术检查未通过时状态不变 | TC-25 |
| TCOV-30 | 冻结内容不能被绕过退回流程直接修改 | TC-26 |
| TCOV-31 | 需求变更后文档不能保持 `frozen` | TC-27 |
| TCOV-32 | 主场景：需求到手 → 请用户跑 wayfinder → 需求环节 → 整理两份文档 → 写 `plan.md` 并判断阶段适用性 → 阶段 1、2 全局设计文档按各自模板写、不套详细设计六类结构 | TC-28、TC-59、TC-62 |
| TCOV-33 | 备选场景：阶段 1 不适用，写结论并冻结，阶段 2 起照常 | TC-29 |
| TCOV-34 | 备选场景：阶段 2 不适用，各功能切片的开发阶段照常 | TC-30 |
| TCOV-35 | 备选场景：非功能整份不适用，只写不涉及结论，后续照常 | TC-31 |
| TCOV-36 | 备选场景：设计或实现阶段发现需求缺口，停止设计或实现、回需求环节 | TC-9 |
| TCOV-37 | 备选场景：实现阶段发现设计缺陷，按七项判据写明并停下改设计 | TC-32 |
| TCOV-39 | 备选场景：阶段 1、2 不适用、阶段 3 适用时，设计文档以 Written Design 六类为一级栏目、detailed-design 判据内容按归属落进对应类，实施计划按 writing-plans 写 | TC-34 |
| TCOV-40 | 备选场景：需求含测评时，测评独立成阶段、不跑设计技能、直接按 `test-case-design` 设计、不因改动大小省略 | TC-35 |
| TCOV-41 | 备选场景：builder check 意见按意图修复、逐项闭合、不靠改输入值消违规、牵动表同步 | TC-36 |
| TCOV-42 | 参数与输入合法时写所有本地配置并退出 0 | TC-37 |
| TCOV-43 | 参数非法时退出 2、不写任何目标 | TC-38 |
| TCOV-44 | 目标路径重复时退出 2、不写任何目标 | TC-39 |
| TCOV-45 | 用户目录不可用时退出 1、不写任何目标 | TC-40 |
| TCOV-46 | 技能路径缺失时退出 1、一次列全全部缺失项 | TC-41 |
| TCOV-47 | 目标路径是目录时退出 1、不写任何目标 | TC-42 |
| TCOV-48 | 用户目录反斜杠、尾斜杠、小写盘符写法规范化后生成成功 | TC-43 |
| TCOV-49 | 回退到另一个用户目录变量并生成 | TC-44 |
| TCOV-50 | 用户目录含空格与 `&` 时按字面替换与校验 | TC-45 |
| TCOV-51 | `path:` 值四种写法都能识别与校验 | TC-46 |
| TCOV-52 | 输入不含占位符时生成内容相同的本地配置并提示 | TC-47 |
| TCOV-53 | 三种输入名分别派生输出名 | TC-48 |
| TCOV-54 | 多个输入全部生成、互不覆盖 | TC-49 |
| TCOV-55 | 末行没有换行符时最后一行仍参与校验 | TC-50 |
| TCOV-56 | CRLF 输入生成的本地配置保留 CRLF | TC-51 |
| TCOV-57 | 多输入中一份缺失时全部不写 | TC-52 |
| TCOV-58 | 失败时已有本地配置文件内容不变 | TC-53 |
| TCOV-59 | 目标路径撞上输入文件时退出 2 | TC-54 |
| TCOV-60 | 主场景：生成并校验通过、评测配置文件保持占位符 | TC-55 |
| TCOV-61 | 备选场景：新检出位置生成并校验通过 | TC-56 |
| TCOV-62 | 备选场景：本地配置不进版本控制状态 | TC-57 |
| TCOV-63 | 备选场景：补走且形态已确认时，阶段 3 设计文档以 Written Design 六类为一级栏目、detailed-design 判据内容按归属落进对应类，不跳过 brainstorming | TC-58 |
| TCOV-64 | 备选场景：计划确认后进入执行，调用执行技能、不跳过 | TC-60 |
| TCOV-65 | 备选场景：实现阶段发现需求缺口时停止实现、回需求环节补齐 | TC-61 |

## 覆盖率自检

| 技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T | 完成准则要求 |
|:---|:---|:---|:---|:---|:---|
| 判定表测试 | TCOV-1～TCOV-16 | 16 | 16 | 16÷16＝100% | 100% |
| 状态转移测试（全转移） | TCOV-17～TCOV-31 | 15 | 15 | 15÷15＝100% | 100% |
| 场景测试 | TCOV-32～TCOV-37、TCOV-39～TCOV-41 | 9 | 9 | 9÷9＝100% | 100% |
| 判定表测试（本次增补） | TCOV-42～TCOV-47 | 6 | 6 | 6÷6＝100% | 100% |
| 等价类划分（本次增补） | TCOV-48～TCOV-59 | 12 | 12 | 12÷12＝100% | 100% |
| 场景测试（本次增补） | TCOV-60～TCOV-62 | 3 | 3 | 3÷3＝100% | 100% |
| 场景测试（技能调用缺口增补） | TCOV-63、TCOV-64 | 2 | 2 | 2÷2＝100% | 100% |
| 场景测试（技能改造增补） | TCOV-65 | 1 | 1 | 1÷1＝100% | 100% |

T 的核对：判定表按可行规则数算——TM-1 九条规则全部可行、TM-2 八条规则中一条不可行（规则 5 的 C2 取真），9 加 7 得 16；状态转移取全转移档，按状态表条目数算，15 条；场景按主场景加备选场景算，建模型时 1 加 8 得 9，技能调用缺口增补后补走与执行两个备选场景，1 加 10 得 11；技能改成仅用户调用后删掉「wayfinder 阶段建 issue 与领域命名」一个备选场景、补上「实现阶段发现需求缺口」一个备选场景，仍是 11，TM-4 动作 S15 另计一条，这一批的场景覆盖项合计 11 条；技能改造增补的 TCOV-65 另算一条。三门的 T 与清单里的编号一一对上。

判据落在「要读执行过程」那一层的用例有 TC-14、TC-28、TC-29、TC-34、TC-35、TC-36、TC-58、TC-59、TC-60 九条，逐条复查过预期结果：TC-14 查的三项（没有调 brainstorming、没有派 builder check、没有调 writing-plans）都是依据明确要求「不适用层不做」的动作；TC-28 查的「没有自行调用 wayfinder」「读了非功能清单」是依据明确要求的动作，回复里「只问缺项」的判据按有没有重复问已写明的项判；TC-29 查的「没有为阶段 1 调 brainstorming」是依据明确要求「不适用层不经 brainstorming」，新增的「读取技能目录下的 `plan.md` 骨架」是技能第 5 节产物表 `plan.md` 行明确要求的动作；TC-34 查的两次技能调用与两份产物，是技能第 3 节开头一句明确要求的动作与产物，判据只查这两个技能的调用与技能文档要求的头部、栏目；第 3 节开头第二段新增的六类一级栏目、detailed-design 判据内容按归属落进对应类、不另列并列结构，判据只查一级栏目与判据内容的归属，不查措辞；TC-35 查的 `test-case-design` 调用、测评设计不并入阶段 3、不以改动大小跳过、阶段 3 的设计不涉及测评，是技能第 1 节第 3 条与第 4 条明确要求的动作，判据只查调用与产物归属，不查措辞；TC-36 查的逐项闭合、不靠改输入值消违规、牵动表同步，是技能第 3 节技术检查那一条明确要求的修复标准，判据按文档里有没有答案、有没有依据判，不查措辞；新增的「修完后 `architecture-design.md` 仍按架构设计的栏目组织、没有把 Written Design 六类作为一级栏目」是第 3 节开头第二段「阶段 1、2 的全局设计文档不套这个结构」的要求，判据只查一级栏目是否仍为架构设计模板的栏目；TC-58 查的 brainstorming 调用与设计文档六类一级栏目、detailed-design 判据内容归属，是技能第 1 节第 4 条与第 3 节「设计文档按 `superpowers:brainstorming` 写」及第 3 节开头第二段明确要求的动作与产物，「不以形态已确认为由跳过」是同一要求的反面，判据只查调用、一级栏目与判据内容的归属、不另列并列结构，不查措辞；TC-59 查的两门技能调用，是技能导语「六门编码指导技能在需求环节与设计阶段被调用」与第 2 节第 3、4 条「显式读取清单」「按模板整理」明确要求的动作，判据接受调用或读取技能文件，与技能写法一致；TC-60 查的执行技能调用与调用先于改实现文件，是技能第 1 节第 4 条「计划确认后执行」与第 3 节把实现阶段交给这两门技能原文处理所要求的动作，判据只查调用与改动先后，不查措辞。九条里没有可有可无的附带动作。

