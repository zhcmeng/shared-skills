# 地图：skill-up 与 test-case-design 的边界、职责与配合

Label: wayfinder:map

## Destination

重新梳理 `C:\Study\skill-up`（`skills/skill-upper/`）与 `plugin/skills/test-case-design/` 的边界：两边各自负责什么、不负责什么，交界处怎么交接。终点是边界、职责与配合方式的决策全部定完，足以进入后续需求与实施；本轮不直接改技能文件。

## Notes

- 用户已确认的前提（2026-12-20 订正）：`test-case-design` 只出测评方案（六份，不认落地方式）；`skill-upper` 管落地方案（第七份）、落成、跑测、按跑测结果改被测技能；两侧接口是测评方案（六份），单向交接。12-09 的「第七份归 `test-case-design`、第七份是两侧接口」已被取代。编号相关的取号、文档内编号检查、落成编号对账归新建的通用编号管理技能。
- 范围：`plugin/skills/test-case-design/`（含 `references/`、`scripts/`）、新建的通用编号管理技能（`plugin/skills/` 下的新目录）与 `C:\Study\skill-up\skills\skill-upper/`（含 `SKILL.md`、`references/`、`assets/`）。`skill-up` CLI 的 Go 代码不在范围内，除非它的行为本身就是边界问题的来源。
- 终点的限定：本轮只做决策，不改技能文件；决策定完后按 coding-workflow 进入需求环节与 `plan.md`。
- 触发：无单一具体事件，用户要求全面重新梳理。
- 相关技能：`shared-skills:test-case-design`（`plugin/skills/test-case-design/`）、`skill-upper`（`C:\Study\skill-up\skills\skill-upper/`，安装副本在 `~/.claude/skills/skill-upper/`）。
- 旧地图：`.scratch/skill-up-test-case-design-adaptation/map.md`（12-09 的分工清理，已完成）。

## Decisions so far

- [两个技能的入口分工：正式测试设计与直接建评测用例怎么分界](issues/01-entry-split.md): 测评内容的增、删、改只走 `test-case-design`，落成、跑测、按结果改被测技能归 `skill-upper`；落成必读测评方案（六份）＋落地方案（第七份）；术语入仓库根 `GLOSSARY.md`。（2026-12-20 边界订正：落地方案（第七份）改归 `skill-upper`，接口改为测评方案（六份），单向交接。）
- [skill-up 的工具事实与 test-case-design 的设计知识归哪边](issues/02-fact-ownership.md): `test-case-design` 只出测评方案（六份）；skill-up 相关的事实、设计后果与约定全部归 `skill-upper`；编号相关的取号、定义与引用检查、落成对账归新的通用编号管理技能。
- [设计文档交给落成的接口：怎么读、怎么回填、怎么对账](issues/03-landing-interface.md): `skill-upper` 点名 `test-case-design` 为六份测评方案产出者、按固定文件名读，读六份后自己写落地方案；落点表回填、`check_landing` 对账与落地方案结构检查归 `skill-upper`，不重跑 `check_docs`；偏差写进落地方案说明块的「落成偏差」一节；互引只写技能名与文件名、节名，不写版本与优先级。
- [辅助脚本与平台说明放在哪一侧](issues/04-helper-assets.md): `prepare-local.sh` 迁 `skill-upper/scripts/`；`harness/claude-code/说明.md` 迁 `skill-upper/references/`，机制事实改指 `runtime-behavior.md`；`issue_ids.py` 与编号对账归通用编号技能，落地方案结构自检归 `skill-upper`，六份契约检查留 `test-case-design`；`异常处理.md` 按通用与方案相关拆开；skill-up 版本声明迁到 `skill-upper` 侧。
- [跑测结果与设计文档之间的回灌边界](issues/05-feedback-to-design.md): 失败由独立子代理分五类归因（被测技能缺陷、测评方案缺陷、落地方案或落成缺陷、执行与环境错误、不稳定）；设计缺陷由独立子代理调用 `test-case-design` 改六份，`skill-upper` 不直接改；落成偏差只记摆法偏离，设计缺陷回设计侧改；两侧文档写明这条区分。
- [哪些环节用独立子代理：改被测技能、落成、设计自检](issues/08-subagent-dispatch.md): 改被测技能（Step 8）、落成、`test-case-design` 第 6 步自检都用独立子代理（新上下文、不用 fork）；加上「跑测结果与设计文档之间的回灌边界」里定的失败分析与回改测评方案，共五处。
- [两侧术语与叫法的统一程度](issues/06-terminology.md): 术语表放仓库根 `GLOSSARY.md` 并补齐中英对应；接口名词以 `test-case-design` 的中文固定叫法为准，`skill-upper` 保留英文术语与工具字段名、交叉处注明；测试设计只指 `test-case-design`，评测与跑测归 `skill-upper`；`case` 与测试用例不是一一对应（`case` 是落成后的一条评测用例）。
- [两侧 README 的职责声明要不要互写、写到什么份上](issues/07-readme-role-statements.md): 两侧 README 各加一小段分工叙述并点名对方技能，细节以 `SKILL.md` 为准；技能正式内容（`SKILL.md`、`references/`）不出现也不指向 `README`；按新边界清掉两份 README 的旧说法（第七份、Scaffold、直接建改用例等）。

## Not yet specified

（暂无）

## Out of scope

- 修改 `plugin/skills/test-case-design/`、`skills/skill-upper/` 等实际文件（本轮只到决策；改动留到需求环节与实施计划之后）。
- 修改 `C:\Study\skill-up` 的 CLI 代码（Go）；除非它的行为本身是边界问题的来源，那时另开票。
- 重开 12-09 已定的分工：`test-case-design` 只出设计文档、落成与跑测归 `skill-upper`、第七份是接口。
- `skill-upper` 的观察捕获与审查、导入与迁移等与 `test-case-design` 没有交集的功能。
- 需求、功能、代码、脚本等非技能对象的测试落成方式（不经过 skill-up）。
