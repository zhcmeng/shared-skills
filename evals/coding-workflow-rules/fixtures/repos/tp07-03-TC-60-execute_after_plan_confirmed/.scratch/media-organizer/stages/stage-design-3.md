# 阶段 3 设计：导出表头

## intent and the why

导出的 CSV 现在没有表头，下游要按列位猜字段。加一行表头，人和脚本都能按列名读。

## goals, non-goals, anti-goals

目标：导出文件第一行是表头，字段依次为文件名、类型、大小、归档路径、处理结果。
非目标：不改数据行格式，不新增导出格式，不动归档规则。

## constraints

沿用 Erlang/OTP 29；改动在 `lib/exporter.erl` 里完成；不引入依赖。

## approaches

方案 A：在 `lib/exporter.erl` 里先写表头常量，再写数据行。改动集中，取。
方案 B：把表头拼进数据行列表的第一行。省一个写入调用，但表头与数据行走同一条格式化路径，列顺序要重复计算，不取。

## the parts of the how they decided, as they decided them

表头字段顺序：文件名、类型、大小、归档路径、处理结果，与需求一致；表头行以换行符结尾；数据行格式不动。

## what's left to the builder

表头常量放模块顶部还是函数内，实现者自行决定。