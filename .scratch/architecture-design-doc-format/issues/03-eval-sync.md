# 同步 eval 的形态检查

Type: task
Status: resolved
Blocked by: 02

## Question

更新 `evals/architecture-design/`，让形态可验证：

- `tp01-02-TC-6-organize_doc_by_ten_columns` 的判官判据加形态检查：对应栏目出现表格、Mermaid 图、目录树；只写散文不给表算不通过。
- 必要时新建一条用例，覆盖「模板要求表，但产出没给表」的反例。
- 夹具里的期望值按新模板对照，确认现有 11 条用例不被形态要求弄坏。

验证：按仓库既有跑法跑这批评测。

## Answer

- 新增覆盖项 TCOV-60（`organized_body_uses_tables_figures_and_trees`），挂在 TC-6：九个内容栏目都以表格给出，配系统边界上下文图、模块目录树、依赖表与依赖图、部署目录树；`tp01-02` 加上对应判官判据。
- `tp05-01` 的 TCOV-46、`tp05-02` 的 TCOV-55、`Test Data Requirements.md` 的 DATA-12，三处抄录的 14 条判据原文同步为新版「合格」（判据第 1、2、3、4、5、6、7、8、9、10、11、12、14 条补了形态要求，第 13 条注明只查内容边界）。
- `Test Model Specification.md`：TM-2 的「整理文档」分类追加形态类，共 48 → 49 个类。
- `Test Case Specification.md`：覆盖项表与覆盖项-用例映射加 TCOV-60；TC-6 的期望结果补形态检查；覆盖率表改 49/49，算式改 8＋4＋4＋5＋5＋5＋4＋4＋7＋3＝49。
- `Implementation Specification.md`：判据注释清单加 TCOV-60。
- `Decision Basis.md`：加 DEC-63 记录这次形态改造。
- 三个改过的 eval YAML 用 `yaml.safe_load` 校验通过；旧判据原文在 `evals/` 与 `plugin/` 里无残留。
