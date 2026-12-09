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
