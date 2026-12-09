-module(review_procinfo).
-export([memory_report/1]).

%% 汇总一批进程的进程字典和队列长度，用来排查内存占用。
memory_report(Pids) ->
    [{Pid, process_info(Pid, [dictionary, message_queue_len])}
     || Pid <- Pids].
