# 没有待定决策时不建空地图，直接进入需求环节

Type: grilling
Status: resolved

## Question

没有待定决策时，coding-workflow 是否要求 wayfinder 建空的 `map.md` / `issues/`？还是按 wayfinder 的规则，不建地图也能进入需求环节？

## Answer

### 已定（2026-12-15，用户）

按 wayfinder 的规则走：

- 没有待定决策（没有雾）时，wayfinder 可能不建地图，停下问用户怎么走。
- coding-workflow 不要求空文件；直接进入需求环节。
- 产物树与产物表把 `map.md`、`issues/` 标成「可能不存在」（按需）；产出者仍是 wayfinder。
- effort 目录由需求环节的两份文档建立，不靠空地图占位。

### 要改的位置

- SKILL.md 开头「没有待定决策时，`map.md`、`issues/` 建出来是空的也照常继续」：改成「没有待定决策时，wayfinder 可能不建地图；本流程不要求空文件，直接进入需求环节」。
- 第 1 节第 1 条「没有待定决策时 map、ticket 留空」：改成「没有待定决策时 wayfinder 可能不建地图；不要求空文件，照常进入下一步」。
- 产物树与产物表：`map.md`、`issues/` 标成「可能不存在」；产出者仍是 wayfinder。
- 评测与夹具里凡以空 `map.md` / `issues/` 为前置的，改成不依赖它们。

## Comments