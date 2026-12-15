# 执行 architecture-design 口径对齐并验收

Type: task
Status: resolved
Blocked by: 01, 02

## Question

按票 01、02 的结论改 `plugin/skills/architecture-design/` 与 `evals/architecture-design/`（含模板、判据、`SKILL.md`、测试设计文档、用例与夹具），完成以下验收：

- `check_docs.py`、`check_landing.py`、`skill-up validate` 与 `bash checks/verify.sh` 通过。
- 技能三个文件与评测文档、用例对不适用三列表格、结论文档只留适用性三列表格、五列模式代价表、草稿整栏缺内容文字说明的口径逐条一致；十个栏目标题与顺序、既有表格与图/树形态未被破坏。
- 跑测按 `skill-upper` 的调试跑与正式验收纪律执行，记录结果。
- 插件版本号 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 一起抬起最后一位并两处一致。

## Answer

已按票 01、02 完成技能与评测改动并验收。

- 技能：`plugin/skills/architecture-design/references/criteria.md`（文件头总则、判据 12 五列模式代价表）、`references/architecture-design-template.md`（开头规则、模式代价表规则与骨架、不适用层结论文档只留适用性三列表格）、`SKILL.md`（「怎么用」同步口径）已改；保留原有十个栏目标题与顺序、表格、Mermaid 图与目录树。`SKILL.md`「怎么用」与评测各文档已与 `high-level-design` 本轮通用口径一致。
- 评测设计文档：`Test Model Specification.md`（12 场景、11 分类 54 类、66 条覆盖项）、`Test Case Specification.md`（TCOV-61..66、TC-12、覆盖率 100%）、`Test Procedure Specification.md`（TP-1 加入 TC-12 与 DATA-16 等）、`Test Data Requirements.md`（DATA-7 调整、DATA-12 判据 12 原文同步、新增 DATA-16）、`Test Environment Requirements.md`（ENV-6 十条用例）、`Decision Basis.md`（DEC-63 移入用户决策块，新增 DEC-64..70）、`Implementation Specification.md`（用例数、编号落点、跑测安排与落点）。
- 用例与夹具：`cases/` 下 TC-1、TC-5、TC-6、TC-9、TC-10、TC-11 判据同步，新增 `tp01-04-TC-12-write_not_applicable_conclusion.yaml`；`eval.yaml` 加入 TC-12；DATA-7 夹具同步为七内容栏、缺两栏、技术选型栏只给「事件驱动」名字；新增 TC-12 夹具目录三份文件；夹具与测试数据逐字节一致。
- 检查：`check_docs.py` 0 错 0 提示；`check_landing.py` 0 错 0 提示；`skill-up validate` 加载 12 条用例通过；`bash checks/verify.sh` 全部通过；改动文件非 BMP 字符扫描无输出。
- 跑测：调试跑 `evals/architecture-design/runs/2026-12-15-1449-debug/` 7 条改动相关用例（TC-1、TC-5、TC-6、TC-9、TC-10、TC-11、TC-12）全 PASS；正式验收批次 `evals/architecture-design/runs/2026-12-15-1454/` 三遍（`--iteration 0`、共用输出目录）每遍 12 条用例全 PASS。
- 版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 当前均为 `1.45.8`，两处一致（由并行会话提交 `2f6e966` 抬起）。
