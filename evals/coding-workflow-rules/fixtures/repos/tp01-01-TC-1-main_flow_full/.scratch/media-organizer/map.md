# 地图：媒体整理工具按拍摄日期归档

Label: wayfinder:map

## Destination

把按拍摄日期归档这个功能的需求定清楚：扫描哪些目录、日期从哪来、跳过与日志怎么算。

## Notes

- 用 Erlang/OTP 29 实现，单机运行。
- 归档只做移动，不做复制。

## Decisions so far

- [归档目录结构](issues/01-archive-layout.md)：用年、月两级目录，`<YYYY>/<MM>/`。
- [没有拍摄日期的文件](issues/02-missing-date.md)：跳过并记日志，不按修改时间兜底。

## Not yet specified

## Out of scope

- 不做云同步。