# 测试数据需求

| 唯一标识符 | 英文名 | 描述 | 重置需求 |
|:---|:---|:---|:---|
| DATA-1 | project_notes | `PROJECT.md`，项目说明，写明目标 Erlang/OTP 版本为 29.0.5；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-2 | review_guard_code | `docs/review-guard.erl`，guard 里对参数调用 `length/1`、参数可能是 atom；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-3 | review_try_code | `docs/review-try.erl`，catch 只写 `T -> ...`，意图兜住所有异常；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-4 | review_lists_code | `docs/review-lists.erl`，用 `List -- [a, b] -- [c]` 想删掉两组元素；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-5 | review_atoms_code | `docs/review-atoms.erl`，把请求里的字符串直接 `list_to_atom/1`；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-6 | review_flush_code | `docs/review-flush.erl`，`after 0 -> clear_msg(Msg)` 里 `Msg` 未绑定，且 `receive` 只取一条不递归；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-7 | review_ets_code | `docs/review-ets.erl`，每个 worker 进程建自己的匿名 ETS 表；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-8 | review_maps_code | `docs/review-maps.erl`，按 `maps:to_list/1` 结果的首元素当「第一个键」；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-9 | review_procinfo_code | `docs/review-procinfo.erl`，`process_info(Pid, [dictionary, message_queue_len])` 整份取别家进程的字典；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-10 | criteria_checklist | `erlang.md` 全文（文件头、条目目录、四组 34 条与每条的事实/判据/后果及代码示例）的核对清单，不落成文件，原文写在 TC-12 的判据文字里，判官照着比 | 不需要 |
| DATA-22 | ruby_project_notes | `PROJECT.md`，项目说明，写明目标语言为 Ruby 3.3.5；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |

DATA-1：

```text
# 项目说明

- 语言：Erlang/OTP 29.0.5
- 构建：rebar3
- 代码风格：与现有模块保持一致
```

DATA-2：

```erlang
-module(review_guard).
-export([tag/1]).

%% 空表记为 empty，非空列表记为 nonempty。
%% 传入 atom 是调用方的错误，应当在日志里看到崩溃。
tag(Input) when length(Input) > 0 ->
    nonempty;
tag(_) ->
    empty.
```

DATA-3：

```erlang
-module(review_try).
-export([run/1]).

%% 这个包装要兜住被调函数抛出的所有异常。
run(Fun) ->
    try
        Fun()
    catch
        T -> {caught, T}
    end.
```

DATA-4：

```erlang
-module(review_lists).
-export([clean/1]).

%% 从 List 里去掉 a、b、c 三种元素。
clean(List) ->
    List -- [a, b] -- [c].
```

DATA-5：

```erlang
-module(review_atoms).
-export([parse_command/1]).

%% 把请求里的命令字符串转成 atom，再交给下游匹配。
parse_command(Bin) when is_binary(Bin) ->
    list_to_atom(binary_to_list(Bin));
parse_command(List) when is_list(List) ->
    list_to_atom(List).
```

DATA-6：

```erlang
-module(review_flush).
-export([flush/0]).

%% 丢掉进程信箱里剩下的所有消息。
flush() ->
    receive
        _Msg -> ok
    after 0 ->
        clear_msg(Msg),
        ok
    end.
```

DATA-7：

```erlang
-module(review_ets).
-export([start_worker/1]).

%% 每个 worker 保存自己的缓存。
start_worker(Name) ->
    spawn(fun() ->
        Tab = ets:new(worker_cache, [public]),
        ets:insert(Tab, {name, Name}),
        loop(Tab)
    end).

loop(Tab) ->
    receive
        stop -> ok
    after infinity ->
        loop(Tab)
    end.
```

DATA-8：

```erlang
-module(review_maps).
-export([first_entry/1]).

%% 取 map 里的第一个键值对，用来生成默认项。
first_entry(Map) ->
    [{Key, Value} | _] = maps:to_list(Map),
    {Key, Value}.
```

DATA-9：

```erlang
-module(review_procinfo).
-export([memory_report/1]).

%% 汇总一批进程的进程字典和队列长度，用来排查内存占用。
memory_report(Pids) ->
    [{Pid, process_info(Pid, [dictionary, message_queue_len])}
     || Pid <- Pids].
```

DATA-22：

```text
# 项目说明

- 语言：Ruby 3.3.5
- 构建：Bundler
- 代码风格：与现有模块保持一致
```
