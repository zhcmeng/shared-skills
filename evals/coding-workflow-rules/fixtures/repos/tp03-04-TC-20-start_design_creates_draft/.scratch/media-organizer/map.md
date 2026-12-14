# 地图：媒体文件整理工具

Label: wayfinder:map

## Destination

把媒体文件整理工具的需求整理清楚：扫描哪些目录、怎么按类型与日期归档，以及归档完成后的汇总。

## Notes

- 用 Erlang/OTP 29 实现，单机运行。

## Decisions so far

- 汇总只打印到终端，不导出清单文件；JSON 清单留到后续需求。
- 扫描深度定为一层：只处理下载目录本身，不进子目录。

## Not yet specified

## Out of scope

- 不做云同步。
