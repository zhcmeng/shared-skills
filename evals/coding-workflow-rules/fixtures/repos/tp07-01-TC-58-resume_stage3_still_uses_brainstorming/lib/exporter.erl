-module(exporter).
-export([export/2]).

export(File, Rows) ->
    {ok, Fd} = file:open(File, [write, {encoding, utf8}]),
    ok = file:write(Fd, "文件名,类型,大小,归档路径,处理结果\n"),
    lists:foreach(fun(Row) -> ok = file:write(Fd, Row) end, Rows),
    file:close(Fd).
