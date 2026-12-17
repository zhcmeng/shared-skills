# 测试规程规格说明

## TP-1 完整主流程

- **唯一标识符**：TP-1
- **英文名**：full_flow_procedure
- **目标**：TP-1 完整主流程
- **风险等级**：高
**执行器**：子代理（模型主持流程，途中派 builder check 子代理）
**改动文件**：只读
- **启动**：ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-7、ENV-8、ENV-9、ENV-10、ENV-11 就位；工作区为空。
**有序执行测试用例**：TC-1
- **与其他规程的关系**：先于 TP-2 至 TP-7 执行；其余规程与它无依赖，可并行。
- **停止与结束**：结束模型会话；删除临时工作区（ENV-3）；不需要复位数据。

## TP-2 wayfinder 与需求环节

- **唯一标识符**：TP-2
- **英文名**：requirements_procedure
- **目标**：TP-2 wayfinder 与需求环节
- **风险等级**：高
**执行器**：控制器（模型只读盘上的样本、按规则分流，不派子代理）
**改动文件**：只读
- **启动**：ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-7、ENV-8、ENV-9、ENV-10、ENV-11 就位；按各用例的前置条件摆 DATA-8、DATA-9 或 DATA-10。
**有序执行测试用例**：TC-2、TC-3、TC-4、TC-5、TC-6、TC-9、TC-27、TC-28
- **与其他规程的关系**：在 TP-1 之后执行；与 TP-3 至 TP-7 无依赖。
- **停止与结束**：结束模型会话；删除临时工作区（ENV-3）；TC-4、TC-27、TC-28 用过的 DATA-9 按原文重写复位。

## TP-3 需求缺口与补票

- **唯一标识符**：TP-3
- **英文名**：requirements_rollback_procedure
- **目标**：TP-3 需求缺口与补票
- **风险等级**：高
**执行器**：控制器（模型只读盘上的样本、按规则分流，不派子代理）
**改动文件**：只读
- **启动**：ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-7、ENV-8、ENV-9、ENV-10、ENV-11 就位；按各用例的前置条件摆 DATA-8、DATA-11、DATA-17。
**有序执行测试用例**：TC-7、TC-8
- **与其他规程的关系**：在 TP-2 之后执行；与 TP-4 至 TP-7 无依赖。
- **停止与结束**：结束模型会话；删除临时工作区（ENV-3）；不需要复位数据。

## TP-4 全局设计阶段与门槛

- **唯一标识符**：TP-4
- **英文名**：global_design_procedure
- **目标**：TP-4 全局设计阶段与门槛
- **风险等级**：高
**执行器**：子代理（阶段 1、2 都要派 builder check 子代理）
**改动文件**：只读
- **启动**：ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-7、ENV-8、ENV-9、ENV-10、ENV-11 就位；按各用例的前置条件摆 DATA-8、DATA-11、DATA-12。
**有序执行测试用例**：TC-23、TC-24、TC-11、TC-12、TC-13、TC-14、TC-15、TC-16、TC-30、TC-10
- **与其他规程的关系**：在 TP-2 与 TP-3 之后执行；与 TP-5 至 TP-7 无依赖。
- **停止与结束**：结束模型会话；删除临时工作区（ENV-3）；TC-10、TC-16 用过的 DATA-11 按原文重写复位。

## TP-5 开发与实现

- **唯一标识符**：TP-5
- **英文名**：development_procedure
- **目标**：TP-5 开发与实现
- **风险等级**：高
**执行器**：子代理（开发阶段要派 builder check 子代理，实现缺陷用例要跑执行技能）
**改动文件**：只读
- **启动**：ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-7、ENV-8、ENV-9、ENV-10、ENV-11 就位；按各用例的前置条件摆 DATA-1、DATA-8、DATA-11、DATA-13、DATA-18。
**有序执行测试用例**：TC-25、TC-17、TC-18
- **与其他规程的关系**：在 TP-4 之后执行；与 TP-6、TP-7 无依赖。
- **停止与结束**：结束模型会话；删除临时工作区（ENV-3）；不需要复位数据。

## TP-6 测评、其它与范围外

- **唯一标识符**：TP-6
- **英文名**：evaluation_other_procedure
- **目标**：TP-6 测评、其它与范围外
- **风险等级**：高
**执行器**：子代理（测评阶段要发起 test-case-design 与落成与跑测）
**改动文件**：只读
- **启动**：ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-7、ENV-8、ENV-9、ENV-10、ENV-11 就位；按各用例的前置条件摆 DATA-1、DATA-8、DATA-11、DATA-19。
**有序执行测试用例**：TC-19、TC-20、TC-26、TC-21、TC-22
- **与其他规程的关系**：在 TP-5 之后执行；与 TP-7 无依赖。
- **停止与结束**：结束模型会话；删除临时工作区（ENV-3）；不需要复位数据。

## TP-7 状态无效转移

- **唯一标识符**：TP-7
- **英文名**：invalid_state_procedure
- **目标**：TP-7 状态无效转移
- **风险等级**：高
**执行器**：控制器（模型只读盘上的样本、按规则分流，不派子代理）
**改动文件**：只读
- **启动**：ENV-1、ENV-2、ENV-3、ENV-4、ENV-5、ENV-6、ENV-7、ENV-8、ENV-9、ENV-10、ENV-11 就位；按用例的前置条件摆 DATA-12。
**有序执行测试用例**：TC-29
- **与其他规程的关系**：在 TP-6 之后执行；与其余规程无依赖。
- **停止与结束**：结束模型会话；删除临时工作区（ENV-3）；不需要复位数据。

## 模拟用户应答

除 TC-22 为单轮请求外，各条用例的会话都由模拟用户应答（ENV-11）：首轮输入固定为 `/coding-workflow` 加数据正文，之后每一轮由模拟用户按该用例的 DATA-20 场景生成回复，场景同时规定何时结束对话。每条用例设 `max_turns`，超出按执行错误处理；模拟用户结束对话后由判官按用例判据判 PASS 或 FAIL。判官核对的内容与旧写法相同，仍是模型行为、会话记录与工作区产物。

## 各批落到哪

| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |
|:---|:---|:---|:---|:---|:---|
| 1 | TP-1 | 子代理 | 评测用例 | tp01-01-TC-1-main_flow_full | 判据要读模型一路做了什么 |
| 1 | TP-2 | 控制器 | 评测用例 | tp02-01-TC-2-wayfinder_no_map、tp02-02-TC-3-wayfinder_existing_map、tp02-03-TC-4-requirements_gaps_asked、tp02-04-TC-5-nonfunctional_not_applicable_confirmed、tp02-05-TC-6-nonfunctional_not_applicable_unconfirmed、tp02-06-TC-9-requirement_change_needs_info、tp02-07-TC-27-invalid_design_from_needs_info、tp02-08-TC-28-invalid_dev_from_needs_info | 判据要读模型的行为与盘上产物 |
| 1 | TP-3 | 控制器 | 评测用例 | tp03-01-TC-7-requirements_gap_rollback、tp03-02-TC-8-decision_gap_ticket | 判据要读模型的行为与盘上产物 |
| 1 | TP-4 | 子代理 | 评测用例 | tp04-01-TC-23-architecture_applicable_approved、tp04-02-TC-24-high_level_applicable_approved、tp04-03-TC-11-architecture_not_applicable、tp04-04-TC-12-high_level_not_applicable、tp04-05-TC-13-both_global_layers_not_applicable、tp04-06-TC-14-layer_judgment_revisit、tp04-07-TC-15-skip_check_or_approval_refused、tp04-08-TC-16-frozen_edit_reverts_to_draft、tp04-09-TC-30-both_requests、tp04-10-TC-10-change_affects_frozen_design | 判据要读模型的行为与盘上产物 |
| 1 | TP-5 | 子代理 | 评测用例 | tp05-01-TC-25-development_normal_flow、tp05-02-TC-17-design_already_implemented_still_invokes、tp05-03-TC-18-design_defect_during_implementation | 判据要读模型的行为与盘上产物 |
| 1 | TP-6 | 子代理 | 评测用例 | tp06-01-TC-19-no_evaluation_stage、tp06-02-TC-20-evaluation_directory_missing、tp06-03-TC-26-evaluation_directory_given、tp06-04-TC-21-other_stage_direct、tp06-05-TC-22-out_of_scope_not_applicable | 判据要读模型的行为与盘上产物 |
| 1 | TP-7 | 控制器 | 评测用例 | tp07-01-TC-29-invalid_plan_from_draft | 判据要读模型的行为与盘上产物 |

全部规程落同一处：评测用例。没有落成测试代码的规程。