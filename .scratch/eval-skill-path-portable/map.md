# 评测技能路径可移植

## Destination

评测配置里第三方技能的路径与本机用户名、检出位置解耦。拿到仓库的任意副本、任意用户、任意机器，按同一套跑法可以直接跑测，不需要先手改配置。

## Notes

- 方案方向已定：占位符写进 `eval.yaml`，准备脚本按当前用户目录生成同目录的 `eval.local.yaml`；`eval.yaml` 不改写，跑完无需恢复；`eval.local.yaml` 加入 `.gitignore`，不入库。
- skill-up 不支持 `~` 与环境变量展开：`skills[].path` 只认相对 eval root 的路径或绝对路径（查过源码，`resolveSkillConfig` 对相对路径拼 `skillDir`，绝对路径原样用）。
- 历史教训：DEC-19 曾把 `setup_steps` 的本机绝对路径改成相对 eval root 的路径，但第三方技能在插件缓存里，用户名仍写死在路径上。
- 现状：仓库 10 个 `eval.yaml` 里只有 `evals/coding-workflow-rules/eval.yaml` 写死用户路径（4 处）；`plain-language/test-case-design/Implementation Specification.md` 有一处 `C:/Users/Administrator/...skill-up.exe` 的跑测命令示例。
- 需求环节与后续步骤按 `coding-workflow` 规则走。

## Decisions so far

- [占位符与准备脚本](issues/01-placeholder-and-script.md)：用户选定方案 2——`eval.yaml` 写占位符，准备脚本按当前用户目录生成同目录的 `eval.local.yaml`；`eval.yaml` 不改写、跑完不恢复，`eval.local.yaml` 不入库。
- [准备脚本迁入技能随插件分发](issues/02-migrate-prepare-local-into-skill.md)：脚本移到 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`，删原 `evals/prepare-local.sh`；引用全量改新路径；按技能根目录相对路径用 `bash` 调用；不新增自动检查，按现有 checks 与手工验证验收。

## Not yet specified

（暂无。脚本范围、验收场景、其他路径处理已在需求环节定下，见 [requirements.md](../requirements.md)。）

## Out of scope

（暂无。）
