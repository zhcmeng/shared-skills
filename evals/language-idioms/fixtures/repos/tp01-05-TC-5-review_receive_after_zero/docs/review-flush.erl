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
