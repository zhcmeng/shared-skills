# 确定适配目标与工作边界

Type: grilling
Status: resolved

## Question

这次工作是否只形成 `/shared-skills:test-case-design` 面向 `skill-up v0.16.0` 的适配决策，不修改正式文件；范围是否包括技能正文、参考文档、模板、脚本、评测配置、测试、检查文件、跑测规则和版本锁定？

## Answer

是。本轮只做决策，不执行正式文件修改。适配范围包括：

- `plugin/skills/test-case-design/` 下的技能正文、README、参考文档和模板；
- 相关 `evals/` 产出与实施规格说明；
- `tests/test-case-design/` 和相关 `checks/`；
- `plugin/rules/skill-up-run-pass-criteria.md`；
- 方案文档中的 skill-up 版本锁定与测试中的 `VENDOR_PIN`。

不修改上游 `skill-up` 源码，不顺手处理与 `test-case-design` 无关的技能或规则，不把未发布的 `main` 当作适配目标。

## Evidence

- 用户确认：Q1 当前只是决策；Q2 适配范围全部纳入；Q3 先分析版本变化再决定适配。
- 研究记录：`.tmp/research/skill-up-version-diff/notes.md` 第 13-26、261-285 行。
