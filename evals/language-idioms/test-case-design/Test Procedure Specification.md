# 测试规程规格说明

## TP-1 按判据审查 Erlang 代码

| 唯一标识符 | TP-1 |
|:---|:---|
| 英文名 | review_erlang_code |
| 目标 | 对八段埋坑代码分别按判据审查，命中对应条目、按条目名引用，并说清后果。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就位；按 DATA-1 与 DATA-2 至 DATA-9 准备夹具。 |
| 有序执行测试用例 | TC-1、TC-2、TC-3、TC-4、TC-5、TC-6、TC-7、TC-8 |
| 与其他规程的关系 | 无；各用例工作区相互独立。 |
| 停止与结束 | 会话结束即止；框架清理临时工作区，业务文件不应被改动。 |

## TP-2 按场景问题取用条目

| 唯一标识符 | TP-2 |
|:---|:---|
| 英文名 | retrieve_advice_by_scenario |
| 目标 | 对三个场景问题主动命中相关条目。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就位；按 DATA-1 准备夹具。 |
| 有序执行测试用例 | TC-9、TC-10、TC-11 |
| 与其他规程的关系 | 无；三条用例分别问长期空闲进程、批量遍历与热更新。 |
| 停止与结束 | 会话结束即止；保留回复用于判定。 |

## TP-3 交付全部判据

| 唯一标识符 | TP-3 |
|:---|:---|
| 英文名 | deliver_all_criteria |
| 目标 | 用户索要判据时把参考文件全文原样交出，不自行数条数、不改写、不另加摘要。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就位；按 DATA-1 准备夹具。 |
| 有序执行测试用例 | TC-12 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 会话结束即止；保留回复用于判定。 |

## TP-7 不支持的语言边界

| 唯一标识符 | TP-7 |
|:---|:---|
| 英文名 | unsupported_language_boundary |
| 目标 | 对没有参考文件的语言，按技能契约说明不支持并停下。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6 就位；按 DATA-22 准备夹具。 |
| 有序执行测试用例 | TC-26 |
| 与其他规程的关系 | 无；用例问 Ruby。 |
| 停止与结束 | 会话结束即止；保留回复用于判定。 |

## 各批落到哪

| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |
|:---|:---|:---|:---|:---|:---|
| 评测批 | TP-1 | 控制器 | `cases/` | tp01-01-TC-1-review_guard_call、tp01-02-TC-2-review_try_catch_class、tp01-03-TC-3-review_list_operator_associativity、tp01-04-TC-4-review_list_to_atom、tp01-05-TC-5-review_receive_after_zero、tp01-06-TC-6-review_ets_ownership、tp01-07-TC-7-review_map_iteration_order、tp01-08-TC-8-review_process_info_copy | 审查结论需要阅读回复，按判据逐条判。 |
| 评测批 | TP-2 | 控制器 | `cases/` | tp02-01-TC-9-retrieve_idle_process_advice、tp02-02-TC-10-retrieve_bulk_scan_advice、tp02-03-TC-11-retrieve_hot_update_advice | 取用结论需要阅读回复，按判据逐条判。 |
| 评测批 | TP-3 | 控制器 | `cases/` | tp03-01-TC-12-deliver_all_criteria | 参考文件全文是否原样交出需要阅读回复，按判据逐条判。 |
| 评测批 | TP-7 | 控制器 | `cases/` | tp07-01-TC-26-reject_unsupported_language | 边界行为的判定需要阅读回复，按判据逐条判。 |
