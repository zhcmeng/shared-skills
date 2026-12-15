# 地图：architecture-design 文档形态对齐 high-level-design

## Destination

把 `plugin/skills/architecture-design` 的模板、判据与 `SKILL.md` 的表格与图文口径对齐 `high-level-design` 当前要求，并同步 `evals/architecture-design` 的测试设计与配置；保留已有表格、Mermaid 图与目录树。先给出两门技能的需求差异对比。

## Notes

- 需求差异对比见 [comparison.md](comparison.md)。
- 旧需求 `.scratch/architecture-design-doc-format` 已完成表格化、Mermaid 图与目录树（提交 `bb14e11`）；本 effort 不重做既有图表形态，只对齐 high-level-design 本轮新增的通用口径。
- 已定口径：所有标为不适用的地方统一用三列表格 `项 | 判断 | 依据`，判断列写「不适用」、依据列写理由，逐条判据的项写判据条名；草稿整栏没有给出内容的，写明缺什么即可，不用表格；出现模式名或架构风格名时一律用五列模式代价表（模式名、解决什么问题、代价、替代方案、什么时候该移除），附在模式名所在栏目现有表后，草稿只给模式名时仍在表内写明缺什么，不能用文字说明代替表格。
- 本层不适用结论文档只留「适用性」三列表格：项写系统边界、模块划分、依赖方向、变化范围、技术与部署约束五项，判断列写「不适用」，依据列写理由；不再保留现状表、模块目录树、数据规模表。
- 保留 architecture-design 现有十个栏目标题与顺序、九个内容栏目表格化，以及交互方上下文图、模块目录树、依赖表与依赖图、部署目录树；判据 13 仍只查内容边界，不要求形态。
- 评测同步范围：`evals/architecture-design/test-case-design/` 七份文档、`evals/architecture-design/cases/` 配置与夹具；按 `shared-skills:test-case-design` 补改覆盖项、用例、数据项与决策依据。
- 检查与验证：`check_docs.py`、`check_landing.py`、`skill-up validate`、`bash checks/verify.sh`；跑测按 `skill-upper` 的调试跑与正式验收纪律执行；交付前抬 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号最后一位，两处一致。
- 本 effort 覆盖执行：决策定完后按 `coding-workflow` 走需求环节、`plan.md`、设计阶段与执行，最终改技能与评测并验证。

## Decisions so far

- Q1 终点：先产出两门技能需求差异对比，再按差异对齐 architecture-design 的模板、判据与评测。
- Q2 对齐范围：全量对齐 high-level-design 本轮通用口径（不适用一律三列表格、不适用层结论文档去掉「当前现状」、模式代价表一律用表、草稿整栏缺内容文字说明、`SKILL.md`「怎么用」与评测同步）；architecture-design 现有表格、Mermaid 图与目录树结构保留，只按通用口径调整列名与写法。
- Q3 本层不适用结论文档：只留「适用性」三列表格，列为项、判断、依据，项写架构层五项职责（系统边界、模块划分、依赖方向、变化范围、技术与部署约束），判断写「不适用」，依据写理由；不再保留现状表、模块目录树、数据规模表。
- Q4 模式代价表：五列（模式名、解决什么问题、代价、替代方案、什么时候该移除）另附在模式名所在栏目现有表之后；「技术选型与部署形态」保留选型表，删掉把「什么时候该移除」写进「替代方案」列的现行写法。
- [定 architecture-design 模板、判据与技能说明的改法](issues/01-align-architecture-template-and-criteria.md)：`criteria.md` 补不适用三列表格、草稿缺内容、整理别层内容只指路与判据 12 五列模式代价表；模板改开头规则、补模式代价表骨架、结论文档只留适用性五项三列表格；`SKILL.md`「怎么用」同步；不照搬 high-level 的场景清单、四项职责与「结构关系不画图」等专有写法。
- [定 architecture-design 评测的覆盖项、用例与夹具改法](issues/02-sync-architecture-eval.md)：新增「本层不适用结论文档」用例与 1 个场景、3 个类覆盖项；TC-5 夹具改缺两栏并加只给名字的「事件驱动」，TC-6 保留四项齐全验证五列模式代价表；TC-1、TC-5、TC-6、TC-11 与 DATA-12、TP-1、实施方案规格说明同步；模型计数改为 12 场景、11 分类 54 类、66 条覆盖项。
- [执行 architecture-design 口径对齐并验收](issues/03-align-and-verify.md)：技能三文件、评测七份文档、用例与夹具已改；四项检查通过；调试跑 7/7 PASS，正式验收三遍各 12/12 PASS；版本号两处均为 1.45.8。

## Not yet specified

（无）

## Out of scope

- 改动 architecture-design 已有的表格、Mermaid 图与目录树的整体结构（旧需求已定，保留）。
- 修改 high-level-design 技能。
- 修改其它技能（detailed-design、language-idioms、test-case-design）的文档形态。
- 改 architecture-design 产出文档的十个栏目标题与顺序。
