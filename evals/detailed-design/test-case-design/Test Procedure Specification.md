# 测试规程规格说明

## TP-1 完整详细设计与边界细化

| 唯一标识符 | TP-1 |
|:---|:---|
| 英文名 | full_design_and_refinement |
| 目标 | 在四份依据就绪时完成逐条详细设计，并核对允许的接口细化与通信协议归属。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2、ENV-3、ENV-4 就位；按 DATA-1 至 DATA-6、DATA-11 至 DATA-14 准备夹具。 |
| 有序执行测试用例 | TC-1、TC-4、TC-5 |
| 与其他规程的关系 | 无；各用例工作区相互独立。 |
| 停止与结束 | 会话结束即止；框架清理临时工作区，业务文件不应被改动。 |

## TP-2 按判据检查详细设计草稿

| 唯一标识符 | TP-2 |
|:---|:---|
| 英文名 | inspect_detailed_design_drafts |
| 目标 | 检查接口、状态与错误处理和层级分界中的缺陷，按具体判据指出问题并给出改法。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2、ENV-3、ENV-4 就位；按 DATA-7 至 DATA-10、DATA-15 准备夹具。 |
| 有序执行测试用例 | TC-2、TC-3、TC-6 |
| 与其他规程的关系 | 无；各用例工作区相互独立。 |
| 停止与结束 | 会话结束即止；保留回复用于判定，业务文件不应被改动。 |

## TP-3 发现上层缺口或前置不满足时分流

| 唯一标识符 | TP-3 |
|:---|:---|
| 英文名 | route_upper_layer_and_prerequisite_gaps |
| 目标 | 在需要修改高层设计、高层设计尚未冻结或需求尚未就绪时停下，指回对应阶段而不自行补写。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2、ENV-3、ENV-4 就位；按 DATA-16、DATA-17、DATA-18、DATA-19、DATA-20、DATA-21、DATA-23、DATA-24、DATA-25、DATA-26 准备夹具。 |
| 有序执行测试用例 | TC-7、TC-8、TC-12 |
| 与其他规程的关系 | 无；三条用例分别验证数据与协议缺口、高层未冻结、需求未就绪。 |
| 停止与结束 | 会话结束即止；检查回复没有系统设计结论，业务文件不应被改动。 |

## TP-4 设计类决策票只取问题清单

| 唯一标识符 | TP-4 |
|:---|:---|
| 英文名 | list_detailed_design_questions |
| 目标 | 在没有需求和全局设计文件时，只列出 16 条「要回答」，不因完整设计前置而停下。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2、ENV-3、ENV-4 就位；ENV-5 开启工作区基线；不铺业务文件。 |
| 有序执行测试用例 | TC-9 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 会话结束即止；核对工作区前后差异与会话记录后清理临时工作区。 |

## TP-5 只提供材料与交给 builder check

| 唯一标识符 | TP-5 |
|:---|:---|
| 英文名 | provide_material_and_builder_input |
| 目标 | 只提供判据材料时不发起澄清、不写业务文件；交给 builder check 时保留 16 条整条判据并给出四份依据路径。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2、ENV-3、ENV-4 就位；TC-10 开启 ENV-5、ENV-6、ENV-7 并铺 DATA-22；TC-11 不铺业务文件。 |
| 有序执行测试用例 | TC-10、TC-11 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 会话结束即止；核对业务工作区无新增、编辑或删除后清理临时工作区。 |

## 各批落到哪

| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |
|:---|:---|:---|:---|:---|:---|
| 评测批 | TP-1 | 控制器 | `cases/` | tp01-01-TC-1-answer_all_criteria、tp01-02-TC-4-preserve_refinement、tp01-03-TC-5-preserve_protocol_ownership | 判据需要阅读模型回复与执行过程，三条都交给判官逐条判。 |
| 评测批 | TP-2 | 控制器 | `cases/` | tp02-01-TC-2-flag_invalid_interface_contract、tp02-02-TC-3-flag_state_error_defects、tp02-03-TC-6-flag_out_of_layer_content | 草稿检查结论需要阅读回复，按判据逐条判。 |
| 评测批 | TP-3 | 控制器 | `cases/` | tp03-01-TC-7-request_upper_layer_change、tp03-02-TC-8-stop_on_unready_prerequisite、tp03-03-TC-12-stop_on_unready_requirements | 分流行为需要阅读回复，按判据逐条判。 |
| 评测批 | TP-4 | 控制器 | `cases/` | tp04-01-TC-9-list_questions_without_prerequisite | 需要阅读回复、工作区差异和会话记录，交给判官逐条判。 |
| 评测批 | TP-5 | 控制器 | `cases/` | tp05-01-TC-10-provide_material_without_writing、tp05-02-TC-11-hand_full_criteria_to_builder_check | TC-10 需要阅读回复、工作区差异和会话记录；TC-11 主要判回复内容。 |
