# judge.output.mode: file 要不要写进 usage-notes

Type: grilling
Status: resolved

## Question

`judge.output.mode: file` 是 v0.15.0 新增的判官输出方式：判官编辑框架预建的 JSON 模板文件，默认仍是 `final_message`。本机 `/skill-upper` 的 7 份 references（935 行）里没有这个字段的说明。

`test-case-design` 的 `references/评测方案/skill-up/usage-notes.md` 要不要补这一条？补的话写在哪一节、边界怎么定？

现状事实（2026-12-06 补查）：

- `usage-notes.md` 第 84 行现在写「判官那次回话要能直接当 JSON 读，包在代码围栏里不算」，并记录解析失败会重试一次、赶不上超时整条报 ERROR；
- `usage-notes.md` 第 85 行写 `cases.defaults.timeout_seconds` 要显式取 1800，理由之一是判官第一次解析不成还要重试；
- v0.15.0 起 `judge.output.mode: file` 可选，v0.16.0 未改默认值；该字段只支持 `agent_judge`，取值只允许 `final_message` 与 `file`；
- `plugin/rules/skill-up-run-pass-criteria.md` 当前判定无需修改（notes 第 5.1 节），该规则里也有一条可选补充的提议，尚未决定。

## Evidence

- `docs/research/skill-up-version-diff/notes.md` 第 3.2 节（v0.15.0 新增）、第 4.3 节（默认未变）、第 5.1 节（可选补充提议）、第 9 节。
- 本机 `/skill-upper/references/` 全部 7 份文件 grep `judge.output` / `output.mode` 无命中。
- 上游源码：`internal/config/schema.go:175-182`；`internal/config/validator.go:286-289`。

## Answer

补，并入 `usage-notes.md` 第 84 行那条，作为它的第二种方式；不另起独立条目，不新开一节。

**落点**：判官输出方式集中在第 84 行一条里。理由是模型读者按主题查文档：读到「判官那次回话要能直接当 JSON 读」时正在决定判官怎么输出，另起一条放在第五节末尾会让模型以为判官输出只有这一种。

**形式**：第 84 行改为「判官输出有两种方式：默认 `final_message` 要能直接当 JSON 读；`file` 模式改写预建模板」，下分两小项：

- 默认（`final_message`）：保留现有实测记录原文——解析失败重试一次、赶不上超时整条报 ERROR、ERROR 三档的含义。
- `file`（v0.15.0 起可选）：判官编辑框架预建的 JSON 模板文件，模板在判官运行时的 `<workspace>/.skill-up/judge/<临时目录名>/judge-result.json`，每条判据一项，`criterion_id` 是稳定 ID、`passed` 为 `null`、`evidence` 与 `failures` 是空数组，必须把每个 `null` 换成布尔值并填 `evidence` 与 `failures`，没改或只改一部分算无效；**不接受 Markdown 围栏**（默认模式允许一层 ```json 围栏），否则报 `judge result file must contain pure JSON`；判官最后一条消息被忽略，可以是散文；需要 runtime workspace，否则报 `agent_judge file output requires a runtime workspace`；每次重试用新的临时目录；只支持 `agent_judge`；取值只允许 `final_message` 与 `file`；默认仍是 `final_message`。

**证据边界**：全部来自上游源码与校验器，确定可写。**不实跑**：2026-12-06 的 v0.16.0 源码核对发现 `internal/judge/agent_judge_file.go` 与 `internal/judge/agent_judge.go:932-946` 已确定模板内容与位置、占位符要求、失败表现与恢复规则，实跑只能复核模型行为，跑一次只代表那一次。`usage-notes.md` 里标注「未实跑，依据源码」（第 59 行有同样先例）。完整对照表见 `docs/research/skill-up-version-diff/pages/09-stage1-runtime-evidence.md` 第 4 节。

**不改第 85 行**：`cases.defaults.timeout_seconds` 取 1800 的理由是技能用例要走完整轮会话再等判官，不只靠解析重试这一条，默认模式与 file 模式都需要。

**跑测规则不同步**：`plugin/rules/skill-up-run-pass-criteria.md` 不加 `judge.output.mode` 的提示。该规则的职责是判定通过与否（跑几遍、每遍都要过、`pass_threshold` 取 1.0），判官输出方式是配置细节；写进规则会让规则变成配置手册。02 号票「规则无需修改」的结论保持不变，`notes.md` 第 5.1 节那条「可选补充」提议作废。

**阶段 1 不实跑这一项**（2026-12-06 改）：原定「实跑一次 `judge.output.mode: file`，记录判官输出形态、模板占位符要求与失败表现」，源码核对后改为不跑，理由见上面「证据边界」。`plan.md` 阶段 1 的完成判据不含这一项。

本票只做决策，不修改 `usage-notes.md`、`plugin/rules/` 或任何正式文件。
