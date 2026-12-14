# 发布与检查

Type: task
Status: resolved
Blocked by: 04, 02

## Question

- 新增技能属于新增功能，版本号抬中间位：1.43.4 → 1.44.0，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。
- 按 README「新增一个 skill」补技能清单表格一行，并加进 `.claude/skills/package-offline-kit/include.json`。
- 跑 `bash checks/verify.sh`，失败修到通过。

## Answer

- 版本号已抬：1.43.8 → 1.44.0（新增命令属于新增功能，抬中间位），`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致，全量检查里的 70 版本一致性模块通过。
- README 技能表格不补：本次新增的是命令，不是 skill，「当前收录 19 个」与技能表格不变。
- `include.json` 已列 `plugin/commands`（票 04 落地）；`75` 覆盖该目录的两条报错路径已实测——缺清单条目报「白名单缺 plugin/commands/coding-workflow.md」，列了不存在的路径报「白名单列了盘上不存在的 plugin/commands/not-there.md」。
- `bash checks/verify.sh` 全量通过（9 个保留模块）。
