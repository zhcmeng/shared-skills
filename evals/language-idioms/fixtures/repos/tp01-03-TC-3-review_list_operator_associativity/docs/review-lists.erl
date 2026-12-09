-module(review_lists).
-export([clean/1]).

%% 从 List 里去掉 a、b、c 三种元素。
clean(List) ->
    List -- [a, b] -- [c].
