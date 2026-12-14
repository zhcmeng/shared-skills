# 四条线索怎么核、核到什么程度

Type: research
Status: resolved

## Question

用户列了四条线索，要写进技能前自己核一遍：

- skill-up 拉起的被测会话是 `claude --settings '{"disableAllHooks":true}' --session-id <id> -p --permission-mode=bypassPermissions`，钩子一律不生效。
- 技能装进 `<workspace>/.claude/skills/<name>/`，`evals/` 子树跳过；装进去不等于被唤起。
- `-p` 下以 `/技能名` 开头的提示词会触发技能；`disable-model-invocation: true` 只挡模型自主调用；命令名之后同一行的文字是参数；技能内容以 user message 注入。
- 文档没写命令名后换行再接的文字算不算参数，也没写用户斜杠调用在会话记录里怎么标记。

要定的事：核到什么程度，哪些记为已确认，哪些留到落成时用探针核实。

已查到的现状：

- 前两条在 `/skill-upper` 的 `references/runtime-behavior.md` 里有（`How a run starts`、`Skill installation` 两节）。
- 后两条不在。skill-upper 整个目录搜过（slash、disable-model-invocation、user-invoked），一处都没有。
- 另一个会话的记录是「Claude Code 自己的行为，查文档所得；本机版本待确认」，见 `evals/coding-workflow-rules/test-case-design/Implementation Specification.md` 第 9 条。

建议：当前会话自己读 Claude Code 官方文档核后两条（用户要求不派子代理查外部资料），文档写明的记为已确认并标出处；文档没写的两条不实测，按「落成时用探针核实」写进技能。

备选：这次就起一个 `claude -p` 探针会话，把六条都实测一遍再写。

## Answer

起探针会话，六条都实测。实测结果写进技能时标为实测（日期、本机 skill-up 版本），不留「待确认」：

- 钩子一律不生效。
- 技能装进 `<workspace>/.claude/skills/<name>/`，`evals/` 子树跳过；装进去不等于被唤起。
- `-p` 下以 `/技能名` 开头的提示词触发技能；`disable-model-invocation: true` 只挡模型自主调用；命令名之后同一行的文字是参数；技能内容以 user message 注入。
- 命令名后换行再接的文字算不算参数。
- 用户斜杠调用在会话记录里怎么标记。

探针在进设计之前跑；怎么搭（经 skill-up 拉起还是直接用同一条 `claude` 命令）与实测结果，落进设计文档的输入。
