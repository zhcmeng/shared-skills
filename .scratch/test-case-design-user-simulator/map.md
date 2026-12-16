# test-case-design 多轮测评默认模拟用户

## Destination

`test-case-design` 技能在 skill-up + Claude Code 测评里，多轮会话用例默认用 `user_simulator.scenario` 落成，不写死 `input.turns` 台词；六份通用稿保持不认方案，改动限定在第七份（实施方案规格说明）与 skill-up 适配。

## Notes

- 六份通用稿不动：`文档模板.md` 前九节、`技术/场景测试.md`、`流程.md`、`覆盖率与完成准则.md`、`文档示例.md`。
- 改动只在 `plugin/skills/test-case-design/` 下的第七份指导与 skill-up 适配；`evals/`、上游 `C:\Study\skill-up` 不动。
- 事实依据：`C:\Study\skill-up` v0.17.0-39 源码（`internal/config/schema.go`、`internal/config/validator.go`、`internal/evaluator/multiturn.go`、`internal/usersimulator/simulator.go`、`internal/evaluator/evaluator.go`、`skills/skill-upper/references/eval-yaml.md`）；TC-4 试跑 `evals/coding-workflow-rules/runs/2026-12-16-tc4-sim2`。
- 当前分支：`test-case-design/user-simulator-default`。
- 相关技能：`shared-skills:test-case-design`、`superpowers:writing-skills`、`shared-skills:skill-judge`。

## Decisions so far

（暂无）

## Not yet specified

（暂无）

## Out of scope

- 修改六份通用稿的测试设计规矩（`文档模板.md` 前九节、`技术/场景测试.md`、`流程.md`、`覆盖率与完成准则.md`、`文档示例.md`）。
- 修改 `evals/` 下的评测配置与用例。
- 修改上游 `C:\Study\skill-up`。