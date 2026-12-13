# 实现入口命令

Type: task
Status: claimed
Blocked by: 01

## Question

按 [入口 slash 命令的正文与两处落点](01-command-body.md) 的决定落地：

- 新建 `plugin/commands/coding-workflow.md`（调用名 `/shared-skills:coding-workflow`）与 `.claude/commands/coding-workflow.md`（调用名 `/coding-workflow`），frontmatter 与正文照票 01 的定稿，两份逐字一致。
- 改 `plugin/rules/coding-workflow-trigger.md` 与 `.claude/rules/coding-workflow-trigger.md`：删掉「模型不能自行调用，」半句，保留「需求到手后先请用户输入 `/mattpocock-skills:wayfinder`」，两处逐字一致。
- 检查：新增或扩展一个 `checks/verify.d/` 模块，比对两处命令文件逐字一致；`include.json` 加 `plugin/commands`（离线包要带上）；确认 `checks/verify.d/75-include-manifest.sh` 是否要覆盖命令目录。
- 跑相关检查模块，失败修到通过。

产出：入口命令可用，相关检查通过。
