# 地图：需求、非功能性需求文档的格式优化

## Destination

优化 coding-workflow 产出的 `requirements.md` 与 `nonfunctional-requirements.md` 的形态：模板与两个技能的整理规则改为表格化写法，栏目标题改得直白、与内容匹配，产出对用户和下游模型都好读；同步抬插件版本号。评测同步另开阶段，本轮不动。

## Notes

- 决策在 2026-12-15 的 wayfinder 答问里由用户确认（Q1–Q5 全部按推荐或以调整后口径采纳）。
- 表格形态示例（临时文件 `.tmp/requirements-doc-format/`）：`sample-requirements.md` 由 `.scratch/high-level-design-doc-format/requirements.md` 改写；`sample-nonfunctional-requirements.md` 用适用的 `verify-speedup` 文档；`sample-nonfunctional-requirements-na.md` 用不适用的 `high-level-design-doc-format` 文档。
- 本轮不同步评测：由后续独立的测评阶段处理。
- 2026-12-15 追加：新增需求「调整优化需求、非功能需求的标题」放进本目录、并入本需求，决策见票 01。

## Decisions so far

- Q1 目标形态：表格化。除 Status 外每栏一张表，模板开头加总则、每栏给表头列名与示例行；栏内列名按示例：范围内、范围外为 `项 | 内容`，触发条件为 `情形 | 说明`，输入边界为 `项 | 边界`，正常结果、异常结果为 `情形 | 结果`，验收口径为 `项 | 验收条件`。
- Q2 栏目标题与顺序：当时定保持不动；2026-12-15 由票 01 改为调整 `requirements.md` 的栏目标题（见下），`nonfunctional-requirements.md` 六个标题仍不动。
- Q3 改动落点与同步范围：改两份模板、两个技能的 `SKILL.md` 整理规则、`coding-workflow/SKILL.md`（如被牵动）、插件版本号两处一致抬起；本轮不动评测，评测同步另开一个阶段；内容规则（只写需求里已写出的内容等）不动。
- Q4 非功能五栏列名：每栏两列 `项 | 约束`（「项」写被约束的对象，「约束」写「必须 / 禁止 + 数字或口径」的句子）。
- Q5 整份不适用的结论文档：正文写「本需求不涉及非功能约束」，依据用两列表格 `维度 | 事实`，逐行写程序形态、有无数据库、有无外部调用、部署环境。
- [需求文档的栏目名改得更通俗](issues/01-plain-headings.md)：两份文档栏目标题过一遍、改直白；「输入边界」改名「输入与取值范围」只写输入，新增「改动项与改动边界」作改动对象与边界约束，标题与内容要匹配；「验收口径」改名「怎么算做完」；其余标题不动。

## Not yet specified

（无）

## Out of scope

- 评测同步（`evals/requirements-doc/`、`evals/nonfunctional-requirements/` 的用例与测试设计文档）：不在本轮改，另开独立阶段处理。
