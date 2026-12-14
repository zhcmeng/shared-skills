-module(exporter).
-export([export/2]).

export(File, Rows) ->
    {ok, Fd} = file:open(File, [write, {encoding, utf8}]),
    lists:foreach(fun(Row) -> ok = file:write(Fd, Row) end, Rows),
    file:close(Fd).
