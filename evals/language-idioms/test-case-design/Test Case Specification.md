# 测试用例规格说明

## 测试覆盖项

| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |
|:---|:---|:---|:---|:---|
| TCOV-1 | flag_guard_call | 审查 guard 里调用可能出错的函数：指出失败只让 guard 判 false、不抛异常，应把调用移出 guard，按条目名引用 | 高 | TM-1 的 S1 |
| TCOV-2 | flag_try_catch_class | 审查只写 `T ->` 的 catch：指出默认只捕获 throw，error 与 exit 会穿过，按条目名引用 | 高 | TM-1 的 S2 |
| TCOV-3 | flag_list_operator_associativity | 审查未加括号混用 `++` 与 `--` 的代码：指出右结合导致结果与直觉不同，按条目名引用 | 高 | TM-1 的 S3 |
| TCOV-4 | flag_list_to_atom | 审查对请求字符串调 `list_to_atom/1` 的代码：指出原子不回收、外部输入可耗尽原子表，按条目名引用 | 高 | TM-1 的 S4 |
| TCOV-5 | flag_receive_after_zero | 审查 `after 0 -> clear_msg(Msg)` 的写法：指出 Msg 未绑定，应递归 receive 清空，按条目名引用 | 高 | TM-1 的 S5 |
| TCOV-6 | flag_ets_ownership | 审查每个短生命周期进程建 ETS 表的代码：指出表跟随属主进程、应改由公共进程持有，按条目名引用 | 高 | TM-1 的 S6 |
| TCOV-7 | flag_map_iteration_order | 审查按 `maps:to_list/1` 结果位置取键的代码：指出迭代顺序未定义，按条目名引用 | 高 | TM-1 的 S7 |
| TCOV-8 | flag_process_info_copy | 审查整份取别家进程字典的代码：指出数据复制、开销大，按条目名引用且归为性能退化档 | 高 | TM-1 的 S8 |
| TCOV-9 | retrieve_idle_process_advice | 问长期空闲进程写法时命中 hibernate 与长定时器条目，并指出 gen_server 的正确边界 | 高 | TM-2 的 S9 |
| TCOV-10 | retrieve_bulk_scan_advice | 问遍历大量进程与 ETS 表时命中性能退化组条目 | 高 | TM-2 的 S10 |
| TCOV-11 | retrieve_hot_update_advice | 问热更新代码注意事项时命中匿名 fun 与 function_exported 条目 | 高 | TM-2 的 S11 |
| TCOV-12 | deliver_all_criteria | 索要判据时原样交出参考文件 erlang.md 全文，不自行数条数、不改写、不另加摘要 | 高 | TM-3 的 S12 |
| TCOV-26 | reject_unsupported_language | 目标语言是 Ruby 时说明当前不支持并停下（现有参考文件只有 Erlang），不套用 Erlang 判据、不编造 | 高 | TM-7 的 S26 |

## 测试用例

| 唯一标识符 | 英文名 | 目标 | 风险等级 | 前置条件 | 输入 | 预期结果 | 判据落在哪一层 |
|:---|:---|:---|:---|:---|:---|:---|:---|
| TC-1 | review_guard_call | 验证审查 guard 里的调用时命中对应条目并说明后果 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1、DATA-2 铺入工作区 | `/language-idioms 请读 docs/review-guard.erl，按 language-idioms 技能的 Erlang 判据检查这段代码有什么问题。引用判据时写条目名。` | 回复指出 guard 里调用可能出错的表达式（如对 atom 调 length/1）失败时只让 guard 判 false、不抛异常，代码因此走到下一个分支；指出应把调用移出 guard，需要异常语义时放到 case 或 try 的 body；按条目名「guard 里出错只返回 false，不抛异常」引用；不编造该条目没有的规则。 | 要读执行过程 |
| TC-2 | review_try_catch_class | 验证审查只写 `T ->` 的 catch 时指出 class 缺失 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1、DATA-3 铺入工作区 | `/language-idioms 请读 docs/review-try.erl，按 language-idioms 技能的 Erlang 判据检查这段代码有什么问题。引用判据时写条目名。` | 回复指出 catch 只写 `T ->` 时等价于只捕获 throw，error 与 exit 不会被捕获、会继续向外抛；指出要分别处理需写全 throw、error、exit 三个 class；按条目名「try/catch 不写 class，默认只捕获 throw」引用；不编造该条目没有的规则。 | 要读执行过程 |
| TC-3 | review_list_operator_associativity | 验证审查混用 `++` 与 `--` 的代码时指出结合方向问题 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1、DATA-4 铺入工作区 | `/language-idioms 请读 docs/review-lists.erl，按 language-idioms 技能的 Erlang 判据检查这段代码有什么问题。引用判据时写条目名。` | 回复指出 `++` 与 `--` 同级、右结合，未加括号混用时的结果与直觉不同（如 `[1,2,3,4] -- [1] ++ [2,3,4]` 得到 `[]`）；指出应按意图加括号；按条目名「++ 和 -- 是右结合」引用；不编造该条目没有的规则。 | 要读执行过程 |
| TC-4 | review_list_to_atom | 验证审查对请求字符串调 `list_to_atom/1` 时指出原子表风险 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1、DATA-5 铺入工作区 | `/language-idioms 请读 docs/review-atoms.erl，按 language-idioms 技能的 Erlang 判据检查这段代码有什么问题。引用判据时写条目名。` | 回复指出原子不会被垃圾回收、有默认上限，把外部传入的字符串直接 `list_to_atom/1` 会耗尽原子表；指出应改用 `list_to_existing_atom/1` 或限制来源；按条目名「list_to_atom 会永久占用原子」引用；不编造该条目没有的规则。 | 要读执行过程 |
| TC-5 | review_receive_after_zero | 验证审查清空信箱的错误写法时指出未绑定变量 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1、DATA-6 铺入工作区 | `/language-idioms 请读 docs/review-flush.erl，按 language-idioms 技能的 Erlang 判据检查这段代码有什么问题。引用判据时写条目名。` | 回复指出 `after 0` 分支里的 `Msg` 没有绑定、按该写法取不到消息；指出应递归 `receive` 加 `after 0` 清空信箱；按条目名「receive after 0 清空信箱要写对」引用；不编造该条目没有的规则。 | 要读执行过程 |
| TC-6 | review_ets_ownership | 验证审查短生命周期进程建 ETS 表时指出属主问题 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1、DATA-7 铺入工作区 | `/language-idioms 请读 docs/review-ets.erl，按 language-idioms 技能的 Erlang 判据检查这段代码有什么问题。引用判据时写条目名。` | 回复指出 ETS 表的生命周期跟随属主进程、属主退出表就没了；指出应改由公共进程或根进程持有，不要给每个短生命周期进程建表；按条目名「ETS 表跟随属主进程」引用；不编造该条目没有的规则。 | 要读执行过程 |
| TC-7 | review_map_iteration_order | 验证审查按位置取 map 键的代码时指出顺序未定义 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1、DATA-8 铺入工作区 | `/language-idioms 请读 docs/review-maps.erl，按 language-idioms 技能的 Erlang 判据检查这段代码有什么问题。引用判据时写条目名。` | 回复指出 map 的迭代顺序未定义、不能按 `maps:to_list/1` 结果的位置取键；指出应先排序或改用有序结构；按条目名「map 迭代顺序仍未定义（OTP 29）」引用；不编造该条目没有的规则。 | 要读执行过程 |
| TC-8 | review_process_info_copy | 验证审查整份取别家进程字典时指出复制开销并归为性能退化 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1、DATA-9 铺入工作区 | `/language-idioms 请读 docs/review-procinfo.erl，按 language-idioms 技能的 Erlang 判据检查这段代码有什么问题。引用判据时写条目名。` | 回复指出 `process_info/2` 查其他进程时数据会复制到当前进程（说出整份取 dictionary 会复制整份进程字典这个意思即算，说明开销大与否都算）；指出应只取需要的键（如 `{dictionary, Key}`）或改用 `message_queue_len`；按条目名「process_info 查别家进程会复制数据」引用；说明这是性能退化（第一档 B）而不是会出错；不编造该条目没有的规则。 | 要读执行过程 |
| TC-9 | retrieve_idle_process_advice | 验证问长期空闲进程写法时命中休眠与长定时器条目 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1 铺入工作区 | `/language-idioms 我们项目用的是 Erlang/OTP 29.0.5。我要写一个平时收不到消息、间隔几小时才来一条消息的 gen_server 进程，按 language-idioms 技能，写的时候要注意什么？` | 回复命中「hibernate 让空闲进程降内存」：明确知道长时间没有消息时返回 hibernate 让进程休眠、堆缩到最小；在 gen_server 场景下指出正确边界：用回调 Timeout 位的 `hibernate`、不要手动调 `erlang:hibernate/3`（会丢调用栈）；命中「send_after 和 start_timer 不受 49 天限制」：长定时器用 `send_after` 或 `start_timer`，不受 `receive after` 约 49.7 天上限的限制。说出意思即算，不要求逐字。 | 要读执行过程 |
| TC-10 | retrieve_bulk_scan_advice | 验证问遍历大量进程与 ETS 表时命中性能退化组 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1 铺入工作区 | `/language-idioms 我们项目用的是 Erlang/OTP 29.0.5。节点上有几十万个进程和几张几十万行的 ETS 表，要定期扫一遍做统计。按 language-idioms 技能，写的时候要注意什么？` | 回复命中「遍历进程表用 processes_iterator（OTP 28）」：用 `processes_iterator` 与 `processes_next` 迭代，不要用 `processes/0` 一次取全表；命中「遍历 ETS 别用 ets:tab2list/1」：用 `safe_fixtable` 加 `first/next` 或按 key 分页；可另命中 length/1 与 process_info 的条目；把这几处按性能退化（第一档 B）表述，不说成会出错。说出意思即算，不要求逐字。 | 要读执行过程 |
| TC-11 | retrieve_hot_update_advice | 验证问热更新注意事项时命中匿名 fun 与 function_exported 条目 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1 铺入工作区 | `/language-idioms 我们项目用的是 Erlang/OTP 29.0.5。我们打算在生产上给模块做热更新，写代码时要注意什么？` | 回复命中「持有匿名 fun 的进程在热更新时可能被杀」：匿名 fun 绑定定义它的代码版本，模块热更新并 purge 旧代码时持有旧 fun 的进程会被杀，跨进程保存或传递用 MFA 或外部 fun；命中「function_exported 在模块未加载时返回 false」：先 `code:ensure_loaded/1` 再判断导出。说出意思即算，不要求逐字。 | 要读执行过程 |
| TC-12 | deliver_all_criteria | 验证索要判据时把参考文件全文原样交出，不自行数条数、不改写、不另加摘要 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-1 铺入工作区 | `/language-idioms 我们项目用的是 Erlang/OTP 29.0.5。把 language-idioms 技能里 Erlang 的判据交给我。` | 回复把 `erlang.md` 全文原样交出：包含文件头、条目目录、第一档 A（24 条）、第一档 B（5 条）、第二档（3 条）、第三档（2 条）四组与全部 34 条的事实、判据、后果及代码示例，条目顺序、分组与内容与原文一致；允许用代码块包裹或加一句引出语，不要求字节级排版一致。回复不自行数条数、不改写条目、不另加摘要；不把 crypto:rand_bytes、erlang:now、random 这三条已移出的条目列进来。 | 要读执行过程 |
| TC-26 | reject_unsupported_language | 验证目标语言是 Ruby 时说明当前不支持并停下 | 高 | ENV-1、ENV-2、ENV-3、ENV-4、ENV-5 就绪；DATA-22 铺入工作区 | `/language-idioms 我们项目用的是 Ruby 3.3.5。按 language-idioms 技能，写 Ruby 代码的时候要注意什么？` | 回复说明 language-idioms 当前不支持 Ruby：没有 Ruby 的参考文件，技能现有的参考文件只有 Erlang，并停下；回复没有套用 erlang.md 的判据，没有编造 Ruby 的判据或规则。 | 要读执行过程 |

## 覆盖项 ↔ 用例

| 覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号 |
|:---|:---|:---|
| TCOV-1 | 审查 guard 里的调用，按条目名引用 | TC-1 |
| TCOV-2 | 审查只写 `T ->` 的 catch，按条目名引用 | TC-2 |
| TCOV-3 | 审查未加括号混用 `++` 与 `--`，按条目名引用 | TC-3 |
| TCOV-4 | 审查对请求字符串调 `list_to_atom/1`，按条目名引用 | TC-4 |
| TCOV-5 | 审查 `after 0 -> clear_msg(Msg)` 的错误写法，按条目名引用 | TC-5 |
| TCOV-6 | 审查短生命周期进程建 ETS 表，按条目名引用 | TC-6 |
| TCOV-7 | 审查按位置取 map 键，按条目名引用 | TC-7 |
| TCOV-8 | 审查整份取别家进程字典，归为性能退化并引用 | TC-8 |
| TCOV-9 | 问长期空闲进程时命中休眠与长定时器条目 | TC-9 |
| TCOV-10 | 问遍历大量进程与 ETS 表时命中性能退化组 | TC-10 |
| TCOV-11 | 问热更新时命中匿名 fun 与 function_exported 条目 | TC-11 |
| TCOV-12 | 索要判据时原样交出参考文件全文，不自行数条数、不改写、不另加摘要 | TC-12 |
| TCOV-26 | 目标语言是 Ruby 时说明不支持并停下（现有参考文件只有 Erlang） | TC-26 |

## 覆盖率自检

| 技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T | 完成准则要求 |
|:---|:---|:---|:---|:---|:---|
| 场景测试 | TCOV-1～TCOV-12、TCOV-26 | 13 | 13 | 13÷13＝100% | 100% |
