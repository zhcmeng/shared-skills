-module(review_maps).
-export([first_entry/1]).

%% 取 map 里的第一个键值对，用来生成默认项。
first_entry(Map) ->
    [{Key, Value} | _] = maps:to_list(Map),
    {Key, Value}.
