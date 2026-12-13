# 需求：移除 detailed-design 的「可测试的行为边界」判据

Status: ready

## 范围内

- 从 `plugin/skills/detailed-design/references/criteria.md` 删除第 12 条「可测试的行为边界」，原第 13 至 16 条顺延为第 12 至 15 条，其余判据内容不变。
- 同步 `plugin/skills/detailed-design/SKILL.md`：判据总数由 16 条改为 15 条，删除对「可测试的行为边界」的引用。
- 同步仓库根 `README.md` 中 detailed-design 那一行的判据清单与条数。
- 同步 `evals/detailed-design/` 下的评测配置与测试设计文档：样例提示、期望断言、判据原文比对里不再出现第 12 条，条数与编号改为 15 条，编号顺延后其余判据的编号跟着改。

## 范围外

- 不改变开发阶段按 TDD 写测试的约定。
- 不把 `test-case-design` 加进 `coding-workflow` 的调用顺序，不新增前置测试设计环节。
- 不改变 `coding-workflow` 里测评环节的位置：完整流程结束后仍由独立测评补完整用例。
- 不修改历史决策票（`.scratch/coding-guidance-skills/issues/`）与旧阶段设计稿里对该判据的历史描述。
- 不修改其他技能的判据，不给详细设计新增替代判据。

## 触发条件

用户发起一次 wayfinder 会话，结论为移除 detailed-design 的整个第 12 条；本需求据此执行。

## 输入边界

输入是仓库现有的 `plugin/skills/detailed-design/`、`README.md`、`evals/detailed-design/` 下的文件。输出是这些文件的修改。不引入新的外部数据，不运行新的外部服务。

## 正常结果

- 判据文件剩 15 条，编号 1 至 15 连续，不再有「可测试的行为边界」。
- `SKILL.md` 与 `README.md` 里所有「16 条」改为「15 条」，判据清单里不再出现该条目。
- 评测配置与测试设计文档同步：抄进判据原文的地方是 15 条、编号与技能文件一致，样例提示不再要求回答该条目。

## 异常结果

- 发现无法同步的引用（例如其他技能或规则依赖第 12 条）时，停下并说明是哪一处，不自行改动那个依赖。
- 评测运行失败时，按失败原因修复；属于本次改动引起的，改到通过；不属于本次改动的，如实报告，不降低断言来换取通过。

## 验收口径

- `plugin/skills/detailed-design/references/criteria.md` 没有「可测试的行为边界」条目，判据编号 1 至 15 连续。
- `plugin/skills/detailed-design/SKILL.md`、`README.md`、`evals/detailed-design/` 下不再有以 16 条为口径的要求，也不再以该条目为必答项。
- `evals/detailed-design/eval.yaml` 通过 `skill-up validate`。
