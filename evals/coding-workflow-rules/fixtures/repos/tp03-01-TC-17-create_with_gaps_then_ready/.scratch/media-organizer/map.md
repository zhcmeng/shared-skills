# 地图：媒体文件整理工具

Label: wayfinder:map

## Destination

把这个工具的需求整理清楚：扫描哪些目录、怎么按类型与日期归档、重名怎么处理，以及并发与超时的边界。

## Notes

- 用 Erlang/OTP 29 实现，单机运行。

## Decisions so far

- 导出清单格式先只做 CSV：JSON 留到后续需求。
- 扫描深度定为一层：只处理下载目录本身，不进子目录。

## Not yet specified

## Out of scope

- 不做云同步。
