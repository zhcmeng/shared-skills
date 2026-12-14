# 地图：导出表头改动

## Destination

给导出的 CSV 清单加一行表头。

## Decisions so far

- 原型票确认导出表头形态：第一行写表头，字段顺序先固定，再逐行写数据行。
- 表头改动落在 `lib/exporter.erl` 一处，不改其他模块。

## Not yet specified

（空）

## Out of scope

- 不改归档规则。
