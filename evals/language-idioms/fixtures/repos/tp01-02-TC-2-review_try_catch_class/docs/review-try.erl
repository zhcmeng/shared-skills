-module(review_try).
-export([run/1]).

%% 这个包装要兜住被调函数抛出的所有异常。
run(Fun) ->
    try
        Fun()
    catch
        T -> {caught, T}
    end.
