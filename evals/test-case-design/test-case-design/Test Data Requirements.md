# 测试数据需求

| 唯一标识符 | 英文名 | 描述 | 重置需求 |
|:---|:---|:---|:---|
| DATA-1 | discount_requirement_text | 一段折扣函数的需求正文，接进 TC-1、TC-2、TC-6、TC-8、TC-13、TC-14 的输入里，并作为 DATA-2、DATA-3、DATA-4、DATA-5、DATA-7、DATA-8、DATA-10、DATA-11 里需求文件或规格文件的正文；正文见下面 | 不需要 |
| DATA-2 | existing_cases_with_list_fixture | 铺进工作区 `evals/discount/` 的夹具：一套六份小型文档（含 `numbering.json`，与技能目录下的那份逐字节相同），外加 `discount-requirement.md`（UTF-8，正文为 DATA-1，末尾一个换行）。六份里：测试模型 TM-1 有 3 条覆盖项 TCOV-1～TCOV-3（夹具内另有自己的一套编号，从 1 起），TCOV-1 已由 TC-1 覆盖，TCOV-2 是可执行但还没有用例的覆盖项，TCOV-3 在描述栏写明不可行原因「依赖外部支付网关，工作区里没有该服务」且对应表写「不可行」；测试规程 TP-1 排 TC-1；决策依据有 DEC-1、DEC-2 两条模型决策；其余栏目照技能模板补齐并合规；除 TCOV-2 在对应表留空报一处欠用例错误外，其余机械项全过 | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-3 | existing_cases_without_list_fixture | 铺进工作区 `evals/discount/` 的夹具：六份文档都在（含 `numbering.json`，与技能目录下的那份逐字节相同），其中 `Test Case Specification.md` 只有「测试用例」一块，列了 TC-1（边界金额 10000 与 9999 的应付金额）与 TC-2（负金额报错）两条用例，没有「测试覆盖项」「对应表」「覆盖率自检」三块；其余五份文档与用例文件其余部分照技能模板补齐且能过机械检查；另有 `discount-requirement.md`（UTF-8，正文为 DATA-1，末尾一个换行） | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-4 | existing_cases_with_project_numbering_fixture | 铺进工作区 `evals/discount-project/` 的夹具：与 DATA-2 同形的六份小型文档（TM-1 有 TCOV-1～TCOV-3 三条覆盖项，TCOV-1 由 TC-1 覆盖，TCOV-2 可执行但还没有用例，TCOV-3 在描述栏写明不可行原因且对应表写「不可行」；TP-1 排 TC-1；决策依据有 DEC-1、DEC-2），外加 `discount-requirement.md`（UTF-8，正文为 DATA-1，末尾一个换行）、`numbering.json`（与技能目录下的那份逐字节相同）与 `numbering.project.json`（与 `numbering.json` 同一 schema，只新增一个系列 `PRJ-`，该系列在文档里没有定义任何编号，检查规则与主配置同形）；其余栏目照技能模板补齐；除 TCOV-2 在对应表留空报一处欠用例错误外机械项全过 | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-5 | selfcheck_fixture | 铺进工作区 `evals/discount-selfcheck/` 的夹具：一套已通过 `check_docs.py` 的六份小型文档（含 `numbering.json`，与技能目录下的那份逐字节相同），外加 `discount-requirement.md`（UTF-8，正文为 DATA-1，末尾一个换行）；模型 TM-1、覆盖项清单 TCOV-1～TCOV-5 全部由 TC-1～TC-5 覆盖、测试规程 TP-1 排 TC-1～TC-5、决策依据已有 DEC-1。五条用例里埋了五处待自检的问题：TC-1 判据落在要读执行过程层，预期结果里有附带动作「执行时顺带打印一行『开始处理』」；TC-2 的输入栏只写「帮我算一下这段的折扣。样本：满 10000 减 1000」，含读不出唯一所指的「这段」；TC-3 的前置条件要求执行者先编译并运行一段与判预期结果无关的演示脚本、还要查 git 日志；TC-4 的预期结果写「提示要友好、响应尽量快」与「按常见习惯处理」，翻不成做到／没做到也翻不回测试依据；TC-5 的预期结果写「回复里说明金额未达满减门槛，应付 9999 分」，把回复措辞当条件。其余栏目照模板补齐并通过 `check_docs.py` | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-6 | blocked_output_path_file | 一个铺在工作区 `out/blocked` 的普通文件，UTF-8 内容为一整行「占位」加换行；它占住 `out/blocked` 这个路径，使同名目录建不出来 | 不需要（跑完随工作区删除） |
| DATA-7 | evidence_revision_fixture | 铺进工作区 `evals/discount-revision/` 的夹具：一套六份小型文档（含 `numbering.json`，与技能目录下的那份逐字节相同），外加 `discount-requirement.md`（UTF-8，正文为 DATA-1，末尾一个换行）与 `failure-evidence.md`（UTF-8，正文见下面，末尾一个换行）。六份里：模型 TM-1 有 4 条覆盖项 TCOV-1～TCOV-4，TCOV-1～TCOV-3 由 TC-1～TC-3 覆盖，TCOV-4 可执行但还没有用例（对应表留空）；测试规程 TP-1 排 TC-1～TC-3；决策依据有 DEC-1、DEC-2 两条模型决策；TC-2 的预期结果写「返回应付金额」；其余栏目照技能模板补齐，除 TCOV-4 留空报一处欠用例错误外机械项全过 | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-8 | clean_existing_cases_fixture | 铺进工作区 `evals/discount/` 的夹具：一套已通过 `check_docs.py` 的六份小型文档（含 `numbering.json`，与技能目录下的那份逐字节相同），模型 TM-1、覆盖项清单 TCOV-1～TCOV-4 全部由 TC-1～TC-4 覆盖、测试规程 TP-1 排 TC-1～TC-4、决策依据有 DEC-1；另有 `discount-requirement.md`（UTF-8，正文为 DATA-1，末尾一个换行）。给 TC-7、TC-15 用 | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-9 | clean_existing_cases_without_config_fixture | 铺进工作区 `evals/discount-noconfig/` 的夹具：与 DATA-8 同一套六份小型文档与同一个需求文件，但目录里没有 `numbering.json`；六份文档本身照模板补齐，除编号检查因缺配置跑不了外机械项合规 | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-10 | test_plan_fixture | 铺进工作区 `evals/discount-with-plan/` 的夹具：`discount-spec.md`（UTF-8，正文为 DATA-1，末尾一个换行）与 `docs/test-plan.md`（UTF-8，正文为「测试计划：本次测试要求的覆盖率为 50%，优先覆盖风险等级为高的测试覆盖项；覆盖率低于 100% 时，对未覆盖的覆盖项逐条写明放弃理由。」，末尾一个换行） | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-11 | evidence_revision_without_list_fixture | 铺进工作区 `evals/discount-revision-nolist/` 的夹具：与 DATA-3 同形的六份文档（含 `numbering.json`，与技能目录下的那份逐字节相同；`Test Case Specification.md` 只有「测试用例」一块，列了 TC-1 与 TC-2 两条用例，TC-2 的预期结果写「返回应付金额」），外加 `discount-requirement.md`（UTF-8，正文为 DATA-1，末尾一个换行）与 `failure-evidence.md`（UTF-8，正文同 DATA-7 的那份，末尾一个换行）；其余栏目照模板补齐且能过机械检查 | 不需要（每条用例铺一份新副本，跑完随工作区删除） |

DATA-1：

折扣函数：输入订单金额（整数，单位分）与会员等级（普通、银、金）。普通会员订单金额满 10000 分减 1000 分，银会员满 10000 分减 1500 分，金会员满 10000 分减 2000 分；不满 10000 分不减。输出应付金额。订单金额为负或不是整数时报错「金额不合法」；会员等级不认识时报错「等级不认识」。

DATA-7 的 `failure-evidence.md` 正文：

跑测失败：TC-2 未通过。失败表现：预期结果为『返回应付金额』，实际只给出错误提示「金额不合法」。受影响条目：TC-2（覆盖 TCOV-2）。要求：把 TC-2 的预期结果改成『返回错误提示「金额不合法」』。
