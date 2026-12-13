# 实现入口命令

Type: task
Status: resolved
Blocked by: 01

## Question

按 [入口 slash 命令的正文与两处落点](01-command-body.md) 的决定落地：

- 新建 `plugin/commands/coding-workflow.md`（调用名 `/shared-skills:coding-workflow`）与 `.claude/commands/coding-workflow.md`（调用名 `/coding-workflow`），frontmatter 与正文照票 01 的定稿，两份逐字一致。
- 改 `plugin/rules/coding-workflow-trigger.md` 与 `.claude/rules/coding-workflow-trigger.md`：删掉「模型不能自行调用，」半句，保留「需求到手后先请用户输入 `/mattpocock-skills:wayfinder`」，两处逐字一致。
- 检查：新增或扩展一个 `checks/verify.d/` 模块，比对两处命令文件逐字一致；`include.json` 加 `plugin/commands`（离线包要带上）；确认 `checks/verify.d/75-include-manifest.sh` 是否要覆盖命令目录。
- 跑相关检查模块，失败修到通过。

产出：入口命令可用，相关检查通过。

## Answer

- 两处命令文件已落地，frontmatter 与正文照票 01 的定稿：`.claude/commands/coding-workflow.md`（源，调用名 `/coding-workflow`）与 `plugin/commands/coding-workflow.md`（随插件分发的产物，调用名 `/shared-skills:coding-workflow`）。
- `plugin/commands/.gitkeep` 占住产物目录，`26` 只处理 `.md`、不删它；源目录存在但 0 个 `.md` 是合法状态，不报错。
- 按票 01 的修订定法落地：`.claude/commands/` 为源，`plugin/commands/` 由 `checks/verify.d/26-commands-sync.sh` 同步——内容一致跳过，源里删掉的命令产物也删。原实现是两份手工副本、只比对，已改为同步。模块先用临时目录验证同步行为（新增、幂等、改坏修回、删除），再对真实目录同步并校验；同步动作由检查脚本代改产物，与 `25-rules-sync.sh` 的「只校验不代改」不同。
- `plugin/rules/coding-workflow-trigger.md` 与 `.claude/rules/coding-workflow-trigger.md` 已删掉「模型不能自行调用，」半句，保留「需求到手后先请用户输入 `/mattpocock-skills:wayfinder`」，两处逐字一致。
- `include.json` 已列 `plugin/commands`；`checks/verify.d/75-include-manifest.sh` 已覆盖命令目录（`plugin/commands/*.md` 都要在清单里，清单列出的路径盘上要存在）。
- 检查：`bash checks/verify.sh commands` 与 `bash checks/verify.sh include` 通过；把产物改坏后重跑检查能修回源内容。
