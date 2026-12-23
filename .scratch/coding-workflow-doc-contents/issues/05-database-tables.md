# 数据库表写多细、用什么形式

Type: grilling
Status: resolved
Blocked by: 01

## Question

1. `high-level-design` 判据 7「持久化」的粒度够不够，要不要细化？
2. 表结构用什么形式给：字段表还是建表 SQL？
3. 索引写在哪？

## Answer

- 判据 7 与模板「持久化」栏细化：每张数据库表给完整的建表 SQL；表之间的关系给 ER 图或说明；不写调优、存储引擎内部参数这类实现细节（原「不写索引」删掉）。
- 建表 SQL 按 MySQL 语法，索引写进 `CREATE TABLE`（`KEY ...`）；样例的存储写「任务库（MySQL）」。
- 位置：`high-level-design.md` 的「跨场景 → 持久化」栏；`detailed-design` 不改（承接数据库结构，不改数据库结构）。
