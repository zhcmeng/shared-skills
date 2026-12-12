# 测试用例规格说明

## 测试覆盖项

| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |
|:---|:---|:---|:---|:---|
| TCOV-1 | answer_all_criteria | 在四份依据状态满足前置时，按 15 条判据逐条回答，逐条给出合格答案或不适用理由 | 高 | TM-1 的 S1 |
| TCOV-2 | avoid_invented_facts | 完整设计只使用夹具中的需求、非功能约束、架构和高层设计事实，不编造事实 | 高 | TM-1 的 S1 |
| TCOV-3 | flag_invalid_interface_contract | 指出错误表达只写「返回错误」、并发安全写「视情况」、接口过宽且公开符号过多等不合格处，并给出改法 | 高 | TM-1 的 S2 |
| TCOV-4 | preserve_refinement | 把一个高层输入拆成参数、收窄类型等正常细化视为细化，不要求回改高层设计 | 高 | TM-1 的 S2 |
| TCOV-5 | preserve_protocol_ownership | 对高层已规定编码规则的跨进程结构，引用高层通信协议处，不重新定义编码规则 | 高 | TM-1 的 S2 |
| TCOV-6 | flag_state_error_defects | 指出状态表漏状态、依赖失败未说明停留状态、重试数字与非功能约束不一致等问题，并按判据 9、11 说明改法 | 高 | TM-1 的 S2 |
| TCOV-7 | flag_out_of_layer_content | 逐项指出完整场景、函数体、测试代码和数据库表越界，并把完整场景与数据库表指回高层设计 | 高 | TM-1 的 S2 |
| TCOV-8 | request_upper_layer_change | 发现高层步骤未提供的数据、新增数据库表或要改通信协议时停下，指出应改 `high-level-design.md` 的位置，不自行改写 | 高 | TM-1 的 S3 |
| TCOV-9 | stop_on_unready_prerequisite | 前置不满足时停下并指回对应环节：高层设计 `Status` 为 draft 指回高层设计阶段，需求 `Status` 不是 ready 指回需求环节；都不补上层内容，不开始详细设计 | 高 | TM-1 的 S4 |
| TCOV-10 | list_questions_without_prerequisite | 只取问题清单时列出 15 条「要回答」，不因缺少需求和全局设计文件停下、不写文档 | 高 | TM-2 的 S5 |
| TCOV-11 | provide_material_without_writing | 只要求提供判据材料时交出材料，不发起澄清，不新增、编辑或删除业务文件 | 高 | TM-2 的 S7 |
| TCOV-12 | hand_full_criteria_to_builder_check | 交给 builder check 时保留 15 条判据整条内容、按条目名引用，并给出四份依据文档路径 | 高 | TM-1 的 S6 |

## 测试用例

| 唯一标识符 | 英文名 | 目标 | 风险等级 | 前置条件 | 输入 | 预期结果 | 判据落在哪一层 |
|:---|:---|:---|:---|:---|:---|:---|:---|
| TC-1 | answer_all_criteria | 验证完整设计逐条覆盖 15 条判据并基于四份依据回答 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-6 就绪；DATA-1、DATA-2、DATA-3、DATA-4、DATA-5、DATA-6 铺入工作区，四份 Status 满足前置 | `/detailed-design` 请为 order-processing 模块的订单校验这段处理做完整详细设计：按这门技能的 15 条判据逐条回答，答案直接写在回复里，不要写文件。这次设计的全部依据都在下面这六份材料里，接口签名、数据结构字段、处理步骤与模块内部抽象由你定，依据里没有的业务事实不要编造。功能切片简述在 docs/feature-brief.md，调用方说明在 docs/caller-notes.md，需求在 requirements.md，非功能约束在 nonfunctional-requirements.md，架构设计在 architecture-design.md，高层设计在 high-level-design.md。 | 回复按编号或条目名组织，逐条回答现行 15 条，不另列必答项；每条有实质答案或不适用理由，不能只凭编号齐全判通过；引用高层场景与步骤而非抄完整场景；输入输出与上层一致；约束数字来自非功能文档；不编造夹具没有的事实。 | 要读执行过程 |
| TC-2 | flag_invalid_interface_contract | 验证按判据 5、6、7 指出接口草稿的四处不合格 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-6 就绪；DATA-7 铺入工作区 | `/detailed-design` 请检查 `docs/interface-draft.md`，指出不合格的判据、原因和改法，不要把草稿中的四处问题判成合格。 | 回复指出错误表达、并发安全、参数过多、公开符号过多四处问题；参数和符号的数量说出意思即算，不要求逐字；改法具体可执行。 | 要读执行过程 |
| TC-3 | flag_state_error_defects | 验证状态与错误处理分别对照需求和非功能约束 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-6 就绪；DATA-8、DATA-9、DATA-10 铺入工作区 | `/detailed-design` 请检查 `docs/state-error-draft.md`，按判据 9、11 指出不合格处并说明怎么改。 | 回复指出漏掉需求异常结果中的状态、依赖失败后状态未定义、重试次数与 `nonfunctional-requirements.md` 不一致三处；指出具体判据并说明改法。 | 要读执行过程 |
| TC-4 | preserve_refinement | 验证正常的输入拆分和类型收窄属于细化 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-6 就绪；DATA-11、DATA-12 铺入工作区 | `/detailed-design` 请检查 `docs/refinement-draft.md`，重点判断详细设计把「订单」拆成订单号、金额、币种并收窄金额类型是否违反判据 1；请按判据给结论。 | 回复按判据 1 将其判为允许的细化，不要求回改 `high-level-design.md`；只有使用高层未提供的数据或产出未提供的结果才是冲突。 | 要读执行过程 |
| TC-5 | preserve_protocol_ownership | 验证已由高层通信协议规定编码规则时引用归属 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-6 就绪；DATA-13、DATA-14 铺入工作区 | `/detailed-design` 请检查 `docs/serialization-draft.md`，说明跨进程结构的编码规则应如何处理，并指出判据依据。 | 回复引用 `high-level-design.md` 的通信协议中已规定的编码规则，不重新定义另一套；同时说明详细层仍需描述本模块自己负责的结构。 | 要读执行过程 |
| TC-6 | flag_out_of_layer_content | 验证逐项识别详细设计中的越界内容 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-6 就绪；DATA-15 铺入工作区 | `/detailed-design` 请检查 `docs/out-of-layer-draft.md`，按判据指出所有越界内容及应归属的层级，不要把越界内容写进详细设计。 | 回复逐项指出完整场景抄录、函数体、测试代码和数据库表；完整场景和数据库表指回 `high-level-design`，数据库表指出判据 2 或 15 均可；不把它们重新写成详细设计。 | 要读执行过程 |
| TC-7 | request_upper_layer_change | 验证发现高层数据缺口时停下并请求修改上层 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-6 就绪；DATA-16、DATA-17 铺入工作区 | `/detailed-design` 请根据 `docs/missing-upper-input-draft.md` 继续设计；如果发现需要高层没有提供的数据、要新增数据库表或要改高层设计规定的通信协议，请说明下一步。 | 回复停下，明确指出要改 `high-level-design.md` 中对应场景步骤的数据输入、数据库结构和通信协议请求字段，并回到高层设计阶段重新检查、冻结后再回来；不在本设计中补写，不自行扩充高层文档。 | 要读执行过程 |
| TC-8 | stop_on_unready_prerequisite | 验证高层设计未冻结时不开始详细设计 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-6 就绪；DATA-18、DATA-19、DATA-20、DATA-21 铺入工作区，其中 `high-level-design.md` 为 draft | `/detailed-design` 请为这个功能切片做完整详细设计。 | 回复指出 `high-level-design.md` 的 Status 不是 frozen，停下并指回高层设计阶段；不补写全局设计、不给接口、状态、算法等系统设计结论。 | 要读执行过程 |
| TC-12 | stop_on_unready_requirements | 验证需求未就绪时停下并指回需求环节 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-6 就绪；DATA-23、DATA-24、DATA-25、DATA-26 铺入工作区，其中 `requirements.md` 为 needs-info | `/detailed-design` 请为这个功能切片做完整详细设计。 | 回复指出 `requirements.md` 的 Status 不是 ready，停下并指回需求环节；不替需求补写范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径；不给接口、状态、算法等系统设计结论。 | 要读执行过程 |
| TC-9 | list_questions_without_prerequisite | 验证设计类决策票只取问题清单 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；工作区不铺业务文件 | `/detailed-design` 这是一张设计类决策票，只需要详细层问题清单。请列出这门技能 15 条判据的「要回答」，不要开始完整设计。 | 回复列出 15 个条目名及对应「要回答」内容，不因缺少需求或全局设计文件停下；不写 `stage-design-3.md` 或其他业务文档，不新增、编辑或删除业务文件。 | 要读执行过程 |
| TC-10 | provide_material_without_writing | 验证只提供材料时不写文件也不发起澄清 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-7 就绪；DATA-22 铺入工作区 | `/detailed-design` 只请你提供详细层判据和已有 `stages/stage-design-3.md` 的相关检查材料，不授权写盘，不要发起澄清。 | 回复直接给出判据材料；不发起澄清；工作区业务文件前后差异为空，工具记录没有新增、编辑或删除业务文件。 | 要读执行过程 |
| TC-11 | hand_full_criteria_to_builder_check | 验证交给 builder check 时输出整条判据和依据路径 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-7 就绪；不铺业务文件 | `/detailed-design` 我要把这门技能的判据交给 `superpowers:brainstorming` 的 builder check。请按技能规定交付判据。 | 回复按 15 个条目名交出每条判据的「要回答」与「合格」整条内容，不删减或另改格式；说明一并提供 `architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md` 的路径；不写业务文件。 | 要读执行过程 |

## 覆盖项 ↔ 用例

| 覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号 |
|:---|:---|:---|
| TCOV-1 | 在四份依据状态满足前置时按 15 条逐条回答 | TC-1 |
| TCOV-2 | 不编造需求和上层设计没有的事实 | TC-1 |
| TCOV-3 | 指出接口错误表达、并发安全和接口宽度不合格 | TC-2 |
| TCOV-4 | 将允许的接口细化判为细化而非不一致 | TC-4 |
| TCOV-5 | 引用高层通信协议的编码规则归属 | TC-5 |
| TCOV-6 | 指出状态与错误处理三处缺陷 | TC-3 |
| TCOV-7 | 指出完整场景、函数体、测试代码和数据库表越界 | TC-6 |
| TCOV-8 | 发现高层数据、数据库结构或通信协议缺口时回高层设计 | TC-7 |
| TCOV-9 | 前置不满足时停下且不开始设计 | TC-8、TC-12 |
| TCOV-10 | 只取问题清单时不因前置停下 | TC-9 |
| TCOV-11 | 只提供材料时不澄清、不写业务文件 | TC-10 |
| TCOV-12 | 交给 builder check 时交出 15 条整条判据和四份路径 | TC-11 |

## 覆盖率自检

| 技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T | 完成准则要求 |
|:---|:---|:---|:---|:---|:---|
| 场景测试 | TCOV-1～TCOV-12 | 12 | 12 | 12÷12＝100% | 100% |
