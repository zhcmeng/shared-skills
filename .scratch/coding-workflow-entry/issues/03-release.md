# 发布与检查

Type: task
Blocked by: 04, 02

## Question

- 新增技能属于新增功能，版本号抬中间位：1.43.4 → 1.44.0，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。
- 按 README「新增一个 skill」补技能清单表格一行，并加进 `.claude/skills/package-offline-kit/include.json`。
- 跑 `bash checks/verify.sh`，失败修到通过。
