# 地图：落成路径检查

Label: wayfinder:map

## Destination

把这次 `context.repo_fixture` 按错基准写、跑测前没被发现的问题补上机械检查：在落成的某一层，能自动发现 eval 配置里按 eval root 解析后不存在的本地路径。

## Notes

- 范围只到落成检查：`test-case-design` 的 `check_landing.py`、`skill-upper` 的落成检查、`skill-up validate`。不改 skill-up 的路径解析规则本身。
- 依据：`skill-upper/references/runtime-behavior.md` 的 Path resolution 一节；`C:/Study/skill-up` 的 `internal/cli/validate.go`、`internal/evaluator/fixtures.go`、`internal/config/loader.go`。
- 本会话不动正在跑的评测批次：`evals/coding-workflow-rules/` 与 `.scratch/coding-guidance-skills/`。
- 机械检查优先于文字规则；报错要能直接指出写错的是哪一层。

## Decisions so far

<!-- 已解决的决策，一行一张票的摘要，链接到票 -->

## Not yet specified

- 选定修法后的交付细节：是否给上游 `alibaba/skill-up` 提 PR、版本号抬哪一位、怎么装回本机。

## Out of scope

- 改 skill-up 的路径解析规则本身：规则按 `runtime-behavior.md` 执行，只补检查。
- 用绝对路径绕开 eval root 的基准问题。
- 修正在跑的评测批次内容：那是另一件事。
