-module(review_atoms).
-export([parse_command/1]).

%% 把请求里的命令字符串转成 atom，再交给下游匹配。
parse_command(Bin) when is_binary(Bin) ->
    list_to_atom(binary_to_list(Bin));
parse_command(List) when is_list(List) ->
    list_to_atom(List).
