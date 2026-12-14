# 另外两个同类缺口这次改不改

Type: grilling
Status: resolved

## Question

读技能时发现两个同类缺口（设计时必须知道，但技能里没有，也没指明出处）。用户要求先报、不顺手改，已报过。

1. 判官材料里有没有工具调用。设计「要读执行过程」的用例时必须知道；`方案说明.md` 与 `runtime-behavior.md` 都没写到。另一个会话在 `evals/coding-workflow-rules/test-case-design/Implementation Specification.md` 1.2 第 8 条标了待确认。
2. 「Claude Code 自身的行为」这类事实在流程上没有出处。`实施方案规格说明.md` 要求照 `/skill-upper` 的 references 逐条核对，`方案说明.md` 要求 `runtime-behavior.md` 没有的标「待确认」。两边合起来等于不许查别的，但 skill-up 的文档本来就不覆盖 Claude Code 自己的行为。

要定的事：这两个缺口这次改不改。

建议：这次不改，只在最后的报告里列出。

备选：第一个一并补进 `runtime-behavior.md`（它是运行时事实）；第二个改成技能里的一条通用规矩。

## Answer

这次不改，只做用户发起的需求。两个缺口只在最后的报告里列出，不动技能文件、不动 `runtime-behavior.md`、不在探针里顺带实测。
