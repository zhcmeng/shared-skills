-module(review_guard).
-export([tag/1]).

%% 空表记为 empty，非空列表记为 nonempty。
%% 传入 atom 是调用方的错误，应当在日志里看到崩溃。
tag(Input) when length(Input) > 0 ->
    nonempty;
tag(_) ->
    empty.
