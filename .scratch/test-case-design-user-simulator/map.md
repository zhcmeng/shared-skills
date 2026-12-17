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

- [不同测试方式的适用场景指导：写到哪一侧、写哪些内容](issues/04-testing-method-scenarios.md)：只写本技能的 `references/评测方案/skill-up/方案说明.md`，整篇按写第七份的环节重排（事实与后果总表在前）；选型规则（单轮 `input.prompt`；多轮默认自主模拟 `scenario`；台词全已知才用固定 `turns`；个别固定轮用 `content` 混合）加配套判据规则（只评价被测、不钉台词、不依赖轮数；跑偏算用例设计问题）；skill-up 已有的只给指引不复述。
- [第七份「说明」块的多轮用户侧写法](issues/01-seventh-doc-user-side.md)：不单起条目；按 04 的新章节拆进 `文档模板.md` 第十节「说明」的必写清单（不同测试方式怎么选、扩写消息与上下文的用户输入怎么摆、模型与凭据），判据写法引 `方案说明.md`；不规定固定小节号与条序。
- [方案说明.md 新增节与旧事实修正](issues/02-scheme-notes-section.md)：删掉旧事实行「多轮只收 `user` 角色」；多轮与模拟用户的事实与设计后果按重排后的章节分进「用户的输入怎么摆」「模型与凭据」「跑测」，判据沿用 04 的写法，字段与凭据细节只给指引。
- [模板第十节旧事实行与 harness 斜杠规则](issues/03-template-harness-boundary.md)：删掉 `文档模板.md` 第 425 行括号里的事实例子，事实只从 `方案说明.md` 的「事实与后果」总表取；`harness/claude-code/说明.md` 第一节补「多轮只在第一轮以 `/技能名` 开头」，后续轮与模拟用户的 scenario 不写斜杠命令，按写法规则写。

## Not yet specified

（暂无）

## Out of scope

- 修改六份通用稿的测试设计规矩（`文档模板.md` 前九节、`技术/场景测试.md`、`流程.md`、`覆盖率与完成准则.md`、`文档示例.md`）。
- 修改 `evals/` 下的评测配置与用例。
- 修改上游 `C:\Study\skill-up`。