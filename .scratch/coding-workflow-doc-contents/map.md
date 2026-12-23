# 地图：coding-workflow 设计文档缺的四类内容放哪

Label: wayfinder:map

## Destination

定下四类内容（核心算法、数据库表、部署拓扑、文件目录树）的归属与写法：每类放哪份文档的哪一栏、用什么形式、改哪个技能的哪个文件，足以交给后续 coding-workflow 流程进入需求与实施。本轮只做决策，不改技能文件。

## Notes

- 范围（用户确认）：只改 `architecture-design`、`high-level-design`、`detailed-design` 的 `references/`（模板与判据）与 `coding-workflow` 的 `SKILL.md`；`requirements-doc`、`nonfunctional-requirements` 与第三方技能不改。
- 原型（讨论用，已随仓库提交）：[four-contents-preview.md](prototype/four-contents-preview.md)。
- 相关技能：`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design`、`shared-skills:coding-workflow`；`superpowers:brainstorming` 的 Written Design 栏目结构。
- 相关文件：`plugin/skills/architecture-design/references/criteria.md` 与 `architecture-design-template.md`、`plugin/skills/high-level-design/references/criteria.md` 与 `high-level-design-template.md`、`plugin/skills/detailed-design/references/criteria.md`、`plugin/skills/coding-workflow/SKILL.md`。
- 触发：用户提出 `plugin/skills/coding-workflow/` 缺少核心算法（含表现形式，如线段图、时间轴、流程图、时序图、表格等）、数据库表、部署拓扑、文件目录树，问放到哪些文档中合适。

## Decisions so far

- [地图终点与改动范围](issues/01-scope-and-destination.md)：终点只定归属与写法的决策、不改技能文件；改 `architecture-design`、`high-level-design`、`detailed-design`、`coding-workflow` 四个技能包。
- [文件目录树放哪份文档、怎么落](issues/02-file-tree.md)：指实现时新建或修改的代码文件及目录布局；放详细设计 `stages/stage-design-N.md`（不放实施计划）；`detailed-design` 新增判据 16「文件结构」，写进 `the parts of the how they decided, as they decided them` 栏下新增的「文件结构」一组。
- [部署拓扑现有形态够不够](issues/03-deployment-topology.md)：现有部署目录树够用，不改；归 `architecture-design.md` 的「技术选型与部署形态」栏。
- [核心算法的表现形式怎么规定](issues/04-core-algorithm-forms.md)：`detailed-design` 判据 10 的「合格」补按算法特点选形式的要求与对照表（时间轴、流程图、时序图、表格、编号步骤；不含线段图），写进 `stage-design-N.md` 的「处理逻辑与错误」一组。
- [数据库表写多细、用什么形式](issues/05-database-tables.md)：`high-level-design` 判据 7 与模板「持久化」栏改为每张表按 MySQL 语法给完整建表 SQL（索引写进 `CREATE TABLE`），表之间关系给 ER 图或说明；不写调优、存储引擎内部参数。

## Not yet specified

（暂无）

## Out of scope

- 改技能文件本身（`plugin/skills/` 下的正文、模板、判据）：本轮只做决策，改动留到后续 coding-workflow 需求与实施阶段。
- 改 `requirements-doc`、`nonfunctional-requirements` 与第三方技能（`superpowers:brainstorming`、`superpowers:writing-plans`）。
- 抬版本号：等技能文件真正要改、交付前再抬。
