# skill-up 的工具事实与 test-case-design 的设计知识归哪边

Type: grilling
Status: open
Blocked by: （无）

## Question

`test-case-design` 的 `references/评测方案/skill-up/方案说明.md` 里现在同时写着「skill-up 的工具事实与操作」（`TMP`/`TEMP`、超时 300、模型别名与凭据、调试跑与验收跑的命令、`user_simulator` 字段、`max_turns` 等）和「这些事实对测试设计的后果／设计约定」。同样的工具事实也写在 `skill-upper` 的 `runtime-behavior.md`、`run-discipline.md`、`eval-yaml.md`、`case-yaml.md` 里。要定：

1. 两类内容的归属规则：skill-up 的可执行事实是否只写在 `skill-upper` 的 `references/`，作为唯一出处，`test-case-design` 只留设计后果与设计约定并指向对应节？
2. `方案说明.md` 逐节怎么处理：哪些段落删掉、哪些改成引用（指向 `skill-upper` 的哪一节）、哪些属于设计约定要留（如「判官写 opus、被测写 sonnet」「超时的配额」「测试方式怎么选」）。
3. 「事实与后果」总表的维护方式：是否保留、依据指向 `skill-upper` 的哪份文件；skill-upper 改了事实之后怎样发现 `test-case-design` 要跟着改（同步约定）。
