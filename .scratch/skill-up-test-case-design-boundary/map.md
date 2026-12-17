# 地图：skill-up 与 test-case-design 的边界、职责与配合

Label: wayfinder:map

## Destination

重新梳理 `C:\Study\skill-up`（`skills/skill-upper/`）与 `plugin/skills/test-case-design/` 的边界：两边各自负责什么、不负责什么，交界处怎么交接。终点是边界、职责与配合方式的决策全部定完，足以进入后续需求与实施；本轮不直接改技能文件。

## Notes

- 用户已确认的前提：12-09 定下的分工仍是前提——`test-case-design` 出设计文档（六份通用稿 ＋ 按需第七份），落成配置、跑测、按结果改技能归 `skill-upper`；第七份是两侧接口。
- 范围：`plugin/skills/test-case-design/`（含 `references/`、`scripts/`）与 `C:\Study\skill-up\skills\skill-upper/`（含 `SKILL.md`、`references/`、`assets/`）。`skill-up` CLI 的 Go 代码不在范围内，除非它的行为本身就是边界问题的来源。
- 终点的限定：本轮只做决策，不改技能文件；决策定完后按 coding-workflow 进入需求环节与 `plan.md`。
- 触发：无单一具体事件，用户要求全面重新梳理。
- 相关技能：`shared-skills:test-case-design`（`plugin/skills/test-case-design/`）、`skill-upper`（`C:\Study\skill-up\skills\skill-upper/`，安装副本在 `~/.claude/skills/skill-upper/`）。
- 旧地图：`.scratch/skill-up-test-case-design-adaptation/map.md`（12-09 的分工清理，已完成）。

## Decisions so far

（暂无）

## Not yet specified

- 两侧事实与引用的版本同步：`skill-upper` 的参考文档改了之后，`test-case-design` 里的引用与设计后果怎么知道要跟着改（等「skill-up 的工具事实与 test-case-design 的设计知识归哪边」票定了归属规则再看）。
- 两侧 `SKILL.md`／`README` 的职责声明要不要互写、写到什么份上（等「两个技能的入口分工」与「设计文档交给落成的接口」两票有结论后再看）。

## Out of scope

- 修改 `plugin/skills/test-case-design/`、`skills/skill-upper/` 等实际文件（本轮只到决策；改动留到需求环节与实施计划之后）。
- 修改 `C:\Study\skill-up` 的 CLI 代码（Go）；除非它的行为本身是边界问题的来源，那时另开票。
- 重开 12-09 已定的分工：`test-case-design` 只出设计文档、落成与跑测归 `skill-upper`、第七份是接口。
- `skill-upper` 的观察捕获与审查、导入与迁移等与 `test-case-design` 没有交集的功能。
- 需求、功能、代码、脚本等非技能对象的测试落成方式（不经过 skill-up）。
