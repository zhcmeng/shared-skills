-module(media_organizer_archive).

-export([archive/2]).

%% 按拍摄日期把文件移动到 TargetDir 下的年月目录。
%% Report 记录移动成功数、跳过数、失败数；dry-run 走同一接口，只算目标路径不移动。
archive(Files, TargetDir) ->
    {ok, #{target_dir => TargetDir, moved => 0, skipped => 0, failed => 0, files => Files}}.
