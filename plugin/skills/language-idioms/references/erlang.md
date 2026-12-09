# Erlang

按 OTP 29.0.5 核对；带版本条件的条目保留版本条件；其他版本使用前需复核。条目按组排列，每组对应 `SKILL.md` 三档判据的一档；转述或引用条目时保留它所在组的档位。

**条目目录**（按组；条目名就是各节标题）：

- 第一档 A：guard 里出错只返回 false，不抛异常、try/catch 不写 class，默认只捕获 throw、try 受保护段里的递归不是尾调用、case 没匹配会崩，receive 不会、++ 和 -- 是右结合、0.0 和 -0.0 从 OTP 27 起不相等、binary_to_list 和 list_to_binary 不可逆、io_lib:char_list 现在按 Unicode 判断、receive after 0 清空信箱要写对、suspend_process 会暂停定时器（OTP 28/29）、exit/2,3 将被 exit_signal/2,3 取代（OTP 29）、receive after 的上限约 49 天、update_counter 和 update_element 的默认元组要够长（OTP 29）、function_exported 在模块未加载时返回 false、持有匿名 fun 的进程在热更新时可能被杀、list_to_atom 会永久占用原子、不要解析 Pid 的打印字符串、maybe 从 OTP 27 起默认启用、native records 还是实验特性（OTP 29）、map 迭代顺序仍未定义（OTP 29）、ETS 表跟随属主进程、跨节点大量 link/monitor 有风险、优先级消息会插队（OTP 28）、嵌套 receive 控制处理顺序
- 第一档 B：判断空表、单元素别用 length/1、++ 只适合短表接长表、遍历进程表用 processes_iterator（OTP 28）、遍历 ETS 别用 ets:tab2list/1、process_info 查别家进程会复制数据
- 第二档：拆分 binary 优先用模式匹配、send_after 和 start_timer 不受 49 天限制、不同类型也能比较，顺序里还有 map 和 nil
- 第三档：hibernate 让空闲进程降内存、is_integer/3 是 OTP 29 新增的 guard BIF

## 第一档 A：会出错或丢数据

### guard 里出错只返回 false，不抛异常

事实：guard 里的表达式失败（例如对 atom 调用 `length/1`）只让整个 guard 判为 false，不抛异常，也不进 `catch`。

判据：禁止在 guard 里放可能出错的调用；需要异常语义时，把逻辑移到 `case` 或 `try` 的 body 里。

后果：guard 静默判 false，`case` 会走到下一个分支；排查时看不出这里出过错。

### try/catch 不写 class，默认只捕获 throw

事实：`catch T -> ...` 等价于 `throw:T -> ...`；`error` 和 `exit` 不会被捕获，会继续向外抛。三个 class 都要处理时写全 `throw:T`、`error:T`、`exit:T`；要堆栈时写 `Class:Reason:Stacktrace`。

判据：禁止把只写了 `catch T ->` 的 `try` 当作兜住了所有异常；要兜全部就写全三个 class。

后果：`error`（`badarg`、`badarith`、`case_clause` 等）和 `exit` 穿过这个 `catch`，进程按上层语义崩溃或退出。

### try 受保护段里的递归不是尾调用

事实：`try ... catch ... end` 的受保护段（`try` 与 `catch` 之间）里，最后一次函数调用要保留 `catch` 上下文，编译器不能把它优化成尾调用；`catch` 和 `after` 分支里的调用不受这个限制。

判据：禁止把长循环写在受保护段里；让 `try` 只包住可能出错的那一次调用，循环放在 `try` 外面。

后果：循环每轮增长调用栈，长跑后内存持续上涨，最终崩溃。

### case 没匹配会崩，receive 不会

事实：`case` 找不到匹配子句时抛 `case_clause`；`receive` 找不到匹配消息时阻塞等待，有 `after` 时超时返回。`receive` 从信箱里最老的消息开始扫描，不匹配的消息保留在信箱，匹配成功才取走。

判据：禁止把 `receive` 的「没消息」当成异常处理；`receive` 要么写全可能的消息，要么带 `after`。

后果：`case` 漏分支直接崩溃；`receive` 漏分支则进程永远阻塞，信箱无限增长。

### ++ 和 -- 是右结合

事实：`++` 和 `--` 同优先级、右结合，`A -- B -- C` 等价于 `A -- (B -- C)`；`--` 只删除第一个匹配的元素。

```erlang
[1,2,3,4] -- [1] -- [2].      % [2,3,4]，等价于 [1,2,3,4] -- ([1] -- [2])
[1,2,3,4] -- [1] ++ [2,3,4].  % []
[1,2,3,2] -- [2].             % [1,3,2]，只减掉一个 2
```

判据：禁止把多个 `--` 或 `--` 与 `++` 混用时的结合方式凭直觉推断；写多个时用括号写明。

后果：结果与直觉不同且不报错，排查困难。

### 0.0 和 -0.0 从 OTP 27 起不相等

事实：OTP 27 起 `0.0 =:= -0.0` 为 false，`0.0 == -0.0` 为 true；OTP 27 之前 `=:=` 认为两者相等。

判据：禁止用 `=:=` 判断浮点零相等；比较浮点零用 `==`，或避免依赖符号零。

后果：用 `0.0` 做模式匹配或用 `=:=` 判断的代码在 OTP 27 及以上会漏掉 `-0.0`，走错分支。

### binary_to_list 和 list_to_binary 不可逆

事实：`binary_to_list(list_to_binary([<<1,2>>, <<3,4>>]))` 得 `[1,2,3,4]`，原来的分段信息丢了。要保留结构用 `term_to_binary/1` 与 `binary_to_term/1`；从不可信来源解 term 时加 `[safe]`，它阻止创建新原子和新外部 fun 引用，但仍不保证数据内容安全，内容还要自己校验。

判据：禁止用 `binary_to_list` 与 `list_to_binary` 往返当序列化；禁止对不可信来源不带 `[safe]` 调 `binary_to_term/1`。

后果：结构丢失导致数据错；不带 `safe` 解不可信 term 可被撑爆原子表。

### io_lib:char_list 现在按 Unicode 判断

事实：`io_lib:char_list/1` 按 Unicode 码点判断（排除代理区和 `FFFE`/`FFFF`），`[10100,10600,20100]` 返回 true；判断 Latin-1 字符列表用 `latin1_char_list/1`。

判据：禁止拿 `char_list/1` 当 Latin-1 判断；要 Latin-1 判断用 `latin1_char_list/1`。

后果：Latin-1 检查形同虚设，非 Latin-1 的码点被当成合法字符列表放过去。

### receive after 0 清空信箱要写对

事实：`after 0 -> clear_msg(Msg)` 里 `Msg` 没有绑定，是错误写法。正确做法是递归取空；`after 0` 只处理进入 `receive` 时已经在信箱里的消息，清空过程中新到的消息不保证被处理。

```erlang
flush() ->
    receive
        _Msg -> flush()
    after 0 ->
        ok
    end.
```

只想丢某一类消息时，按模式匹配递归，例如 `{Tag, _} -> drain(Tag)`。

判据：必须用递归 `receive` 加 `after 0` 清空信箱；禁止在 `after 0` 分支里引用没绑定的变量。

后果：消息漏清，残留消息被下一段逻辑误取，行为错乱。

### suspend_process 会暂停定时器（OTP 28/29）

事实：OTP 28 起，进程被 `erlang:suspend_process/1,2` 暂停时，它正在等待的 `receive ... after` 计时也暂停，恢复后才继续；OTP 29 起，以该 pid 为目的地的 BIF 定时器（`send_after`、`start_timer`）也暂停。

判据：禁止在依赖超时的生产进程上做长时间 suspend；调试挂起后要及时恢复。

后果：超时、心跳、重试的时间语义全部延后，看门狗可能失效。

### exit/2,3 将被 exit_signal/2,3 取代（OTP 29）

事实：OTP 29 新增 `erlang:exit_signal/2,3`，更清楚地区分「退出异常」与「退出信号」，也修掉给自己发 `normal` 退出信号时的历史怪癖；`exit/2,3` 仍可用，计划 OTP 30 给编译警告。

判据：必须用 `exit_signal/2,3` 发退出信号；目标 OTP 低于 29 时改用 `exit/2,3`。

后果：继续用旧函数会在 OTP 30 起出编译警告，旧语义的怪癖会误导调用方。

### receive after 的上限约 49 天

事实：`receive ... after Time` 的 `Time` 必须在 `0..4294967295` 毫秒之间，约 49.7 天；超限时编译期不报错，运行到这一句才抛 `error:timeout_value`。

判据：禁止给 `receive after` 传超过 4294967295 毫秒的值；长超时拆成多段循环，或改用 `send_after`，拆分后每段醒来重新进入 `receive`，期间到达的消息仍会正常处理。

后果：运行到该句直接抛异常，测试没覆盖到就上线才暴露。

### update_counter 和 update_element 的默认元组要够长（OTP 29）

事实：`ets:update_counter/4`、`ets:update_element/4` 的第 4 个参数 `Default` 是 key 不存在时用来插入的对象模板，函数会把 `Default` 里 `keypos` 位置的元素替换成真正的 `Key`，所以模板长度至少要有 `keypos` 个元素。OTP 29 起每次调用都做这个检查，不再只在 key 不存在时检查。

判据：禁止给 `/4` 传长度小于 `keypos` 的 `Default`，空元组也算；不需要默认对象时用 `/3` 版本。

后果：OTP 28 及以前 key 存在时能跑，OTP 29 起直接 `badarg`，升级时才暴露。

### function_exported 在模块未加载时返回 false

事实：`erlang:function_exported/3` 要求模块已经加载；模块没加载过时，即使函数确实导出也返回 false。

判据：必须先用 `code:ensure_loaded/1` 确认模块已加载，再调 `function_exported/3`。

后果：能力探测得出假阴性，走进「不支持」的分支。

### 持有匿名 fun 的进程在热更新时可能被杀

事实：匿名 fun 绑定定义它的模块代码版本；模块热更新并 purge 旧代码时，还持有旧 fun 的进程会被杀掉。

判据：禁止往进程字典、ETS 或消息里放匿名 fun；需要跨进程保存或传递时用 MFA 或外部 fun `fun Mod:Fun/Arity`。

后果：热更新瞬间持有旧 fun 的进程被 kill，表现为热更新后偶发进程消失。

### list_to_atom 会永久占用原子

事实：原子不会被垃圾回收，节点关闭前一直占着，默认上限 1,048,576，可用 `+t` 调整；把外部来的字符串直接 `list_to_atom/1` 等于开一个耗尽原子表的入口。`list_to_existing_atom/1` 只转换已经存在的原子，`binary_to_atom/1` 的对应替代是 `binary_to_existing_atom/1`。

判据：禁止对不可信来源的字符串或二进制调 `list_to_atom/1`、`binary_to_atom/1`；用 `_existing_atom` 版本，或 `binary_to_term/2` 加 `[safe]`。

后果：外部输入可耗尽原子表，节点崩溃且原子不可回收，重启才能恢复。

### 不要解析 Pid 的打印字符串

事实：`<A.B.C>` 里 A 是节点索引，B 和 C 来自 32 位进程 ID 和 serial；打印字符串不包含 creation，同一节点名在不同节点化身里可能打印出完全相同的字符串。

判据：禁止从 pid 的打印字符串里取节点、序号等信息；要唯一标识进程用 `term_to_binary(Pid)`，或自己生成 id。

后果：节点重启后的进程与旧进程打印字符串相同，标识冲突。

### maybe 从 OTP 27 起默认启用

事实：OTP 25 引入 `maybe` 时还要开 feature，OTP 27 起默认可用；`?=` 只能出现在 `maybe` 顶层，`maybe` 和 `else` 里绑定的变量不能在块外使用。

```erlang
maybe
    {ok, A} ?= a(),
    {ok, B} ?= b(),
    A + B
end
```

判据：目标 OTP 低于 27 时禁止直接用 `maybe`；老代码里拿 `maybe` 当原子或变量名的，升级到 27 及以上前改名或关闭特性。

后果：老代码升级后编译冲突；低于 27 的项目直接用会编译失败。

### native records 还是实验特性（OTP 29）

事实：OTP 29 引入 native records（EEP 79），它是真正的新数据类型，不是 tuple 模拟的 record；官方标为实验特性，OTP 30 之前行为都可能变。

判据：禁止在生产代码里依赖 native records。

后果：OTP 30 行为可能变，升级时被迫重写。

### map 迭代顺序仍未定义（OTP 29）

事实：OTP 29 保证 `maps:keys/1`、`maps:values/1`、`maps:to_list/1`、`maps:to_list(maps:iterator(M))` 和 map 推导这几种遍历方式给出的元素顺序彼此一致，但具体是什么顺序仍未定义。

判据：禁止依赖 map 的迭代顺序写业务逻辑；需要顺序时先 `lists:sort`，或改用有序结构。

后果：不同版本、不同运行下顺序变化，业务逻辑偶发走错。

### ETS 表跟随属主进程

事实：ETS 表的生命周期跟随属主进程，属主一死表就没了；OTP 29 起表数没有 1400 的硬上限，只受内存限制，`+e` 或 `ERL_MAX_ETS_TABLES` 仍建议设成预期的表数量，设太小会让命名表查找变慢。

判据：禁止给每个瞬时进程建 ETS 表；表尽量由公共进程或根进程持有。

后果：进程退出时表和数据一起消失，其他进程再访问时 `badarg`。

### 跨节点大量 link/monitor 有风险

事实：节点间网络断开时，所有跨节点的 link 和 monitor 会同时触发退出信号或 DOWN 消息；连接和监控的进程很多时，这些消息集中涌来，给系统造成很大负担。

判据：禁止给每个进程都建跨节点 link；只需要知道节点是否存活时用 `erlang:monitor_node/2`；控制跨节点监控的数量。

后果：断网瞬间大量退出信号和 DOWN 消息集中到达，系统过载、级联退出。

### 优先级消息会插队（OTP 28）

事实：OTP 28 按 EEP 76 引入优先级消息（`erlang:alias([priority])` 加 `erlang:send(Alias, Msg, [priority])`）；接收端用普通 `receive` 就能收到，但优先级消息排在普通消息前面。

判据：禁止在普通消息路径上使用优先级消息；确有时效分级需求时，控制用量并评估普通消息的饥饿风险。

后果：大量使用会让普通消息长期得不到处理。

### 嵌套 receive 控制处理顺序

事实：嵌套 `receive` 先取外层消息、处理完再等内层消息；内层 `receive` 会跳过其他消息，嵌套期间这些消息不会被处理。

判据：禁止把嵌套 `receive` 当作普通的消息处理手段，它会阻塞其他消息；需要多条消息按序到达时，用单层 `receive` 的状态机或单独的会话进程。

后果：嵌套期间到达的消息滞留在信箱，处理被推迟，消息积压。

## 第一档 B：只是性能退化

### 判断空表、单元素别用 length/1

事实：`length/1` 要遍历整个列表，大表上反复调用代价高；用模式匹配 `[]`、`[_]`、`[_,_]`、`[_,_|_]`、`[_|_]` 判断形态，子句顺序按需要调整。

判据：禁止在热路径上对大表反复调 `length/1` 判断空表或元素个数；有实测依据证明必要时可例外。

后果：列表越长越慢，可能退化成 O(n) 扫描。

### ++ 只适合短表接长表

事实：`A ++ B` 的代价与 `A` 的长度成正比，因为要复制 `A`；短表接长表没问题，长表接短表会复制整个长表；反转列表用累加器。

判据：禁止用 `++` 把长表拼到前面；有实测依据时可例外。

后果：大表拼接退化为 O(n)，频繁调用累积成可观开销。

### 遍历进程表用 processes_iterator（OTP 28）

事实：`erlang:processes/0` 一次性返回整个进程表，进程多时开销大；OTP 28 新增 `processes_iterator/0` 加 `processes_next/1` 迭代，更可扩展，但迭代期间进程表会变化，不保证是一致快照。

判据：禁止在进程多的节点上用 `processes/0` 一次取全表；有实测依据时可例外，用迭代器时不要依赖一致快照。

后果：一次性复制整张进程表，内存与延迟尖峰。

### 遍历 ETS 别用 ets:tab2list/1

事实：`ets:tab2list/1` 会把整张表复制成一个列表，表大时内存和耗时都很可观；用 `safe_fixtable` 加 `first/next` 遍历，遍历期间允许其他进程并发写表，也可以按 key 分页。

判据：禁止用 `tab2list` 遍历大表；有实测依据证明表很小时可例外。

后果：大表遍历时内存与耗时尖峰。

### process_info 查别家进程会复制数据

事实：`process_info/2` 查其他进程时，数据会复制到当前进程；查 `dictionary` 会把整份进程字典复制过来；OTP 26 起可以只取一个键 `process_info(Pid, {dictionary, Key})`；查消息队列长度用 `message_queue_len`。

判据：禁止用 `process_info/2` 整份取别家进程的 `dictionary` 或 `messages`；有实测依据时可例外，平时只取单项。

后果：大字典或长队列时大量复制，内存与延迟尖峰。

## 第二档：默认做法

### 拆分 binary 优先用模式匹配

事实：`<<Bin1:Num/binary, Bin2/binary>> = Bin` 得到的是原 binary 的子 binary，不复制数据；`split_binary/2` 仍然存在，也能用。

判据：默认用模式匹配拆分 binary；有充分理由时可改用 `split_binary/2`。

后果：用 `split_binary/2` 也能工作，只是可读性差、参数顺序容易写反。

### send_after 和 start_timer 不受 49 天限制

事实：`receive after` 仍受 32 位毫秒限制，约 49.7 天；`send_after` 和 `start_timer` 的时间是 64 位，可以超过 49 天，超过 monotonic 时间的上界才会 `badarg`。

判据：默认长定时器直接用 `send_after` 或 `start_timer`；有充分理由时才拆 `receive after`。

后果：为绕 49 天去拆 `receive after` 多出无谓的代码与唤醒；不拆则超限抛异常。

### 不同类型也能比较，顺序里还有 map 和 nil

事实：不同数据类型之间可以直接用 `> < ==` 比较，完整的顺序是 `number < atom < reference < fun < port < pid < tuple < map < nil < list < bit string`；`nil` 指空列表 `[]`，它和一般列表分开排序，所以 `[] < [1]`。

判据：默认不要跨类型比较；确需排序时按这个完整顺序（含 `map` 与 `nil`），不要按旧资料漏掉这两档的顺序。

后果：按旧顺序写的比较逻辑遇到 map 或空列表时给出意外结果。

## 第三档：设计时考虑

### hibernate 让空闲进程降内存

事实：`gen_server` 回调的 Timeout 位写 `hibernate`（如 `{noreply, State, hibernate}`），或 `init` 返回 `{ok, State, hibernate}`，进程会进入休眠，堆缩到最小；OTP 28 新增 `erlang:hibernate/0`，进入休眠但不丢弃调用栈，旧的 `erlang:hibernate/3` 会清空调用栈，`proc_lib` 启动的进程要用 `proc_lib:hibernate/3`，否则醒来后异常处理会丢。

判据：考虑让明确知道接下来很长时间没有消息的进程在空闲时休眠；决定用休眠时，`proc_lib` 启动的进程用 `proc_lib:hibernate/3`，不要用 `erlang:hibernate/3`。

后果：不休眠的空闲进程长期占着堆内存；用错休眠函数会丢调用栈，醒来后的异常处理失真。

### is_integer/3 是 OTP 29 新增的 guard BIF

事实：`is_integer(Term, Lower, Upper)` 在三个参数都是整数且 `Lower =< Term =< Upper` 时返回 true，否则 false；旧的 `is_integer/1` 行为不变。

判据：考虑在 guard 里用 `is_integer/3` 做范围检查；目标 OTP 低于 29 时不要用。

后果：低于 29 的 OTP 上编译或运行失败；不用它则要写 `is_integer(T), T >= L, T =< U` 三个 guard。
