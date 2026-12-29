# 子代理只允许部分 Bash 命令的机制

Type: research
Status: resolved

## Question

插件自定义子代理（`plugin/agents/<name>.md`）能否只允许使用部分 Bash 命令（例如只允许 `git diff`、`git log`、`git show` 这类只读 git 命令），而不是放开完整 Bash？要查清 Claude Code 里可行的机制与写法：agent frontmatter 的 `tools` 字段是否支持命令级限定（如 `Bash(git diff:*)`）；settings 的 permissions allow / deny 规则是否对子代理生效、能否按 agent 区分；插件 hooks（PreToolUse）能否按命令拦截；现行文档对子代理权限继承怎么写。可行就给写法与出处，不可行就给反证与依据。

背景：`plugin/agents/criteria-checker.md` 现有 frontmatter `tools: Read, Grep, Glob`、`model: sonnet`、`omitClaudeMd: true`，宿主以 `subagent_type: "shared-skills:criteria-checker"` 派发。独立复查若要给子代理加 Bash，需要保住「只读源码、不执行被测程序、不改文件」的边界（见 [独立复查的检查类别归属](01-review-categories.md) Q2）。资料落盘 `.tmp/research/subagent-bash-restriction/`。

2026-12-28 补：用户已定维持复用 `criteria-checker`、不给子代理 Bash（见 [独立复查的检查类别归属](01-review-categories.md) 已确认的子决策第 4 条）。本票调研结果仅存档参考，不再影响决策。

## Answer

（2026-12-28 调研完成。资料落盘 `C:/Study/shared-skills/.tmp/research/subagent-bash-restriction/`：`sources.md`、`notes.md`、`pages/` 15 篇官方文档原文、`test-plugin/` 探针与 `probe-*` 实测日志。以下为摘要。）

1. **agent frontmatter 的 `tools` 不支持按命令限定 Bash**：只接受工具名（逗号分隔或 YAML 列表），另有 MCP 通配 `mcp__server__*` 与仅 `claude --agent` 主线程可用的 `Agent(agent_type)`；本机 2.1.358 实测 `tools: Bash(git diff:*)`（甚至只有这一项）仍可执行任意 Bash，specifier 不起作用；`disallowedTools: Bash(git push *)` 会移除整个 Bash 工具。
2. **settings 的 `permissions.allow/ask/deny` 能约束子代理的 Bash，但只对整个会话生效**：规则 `Tool` 或 `Tool(specifier)`，`*` 通配任意文本（含空格），评估顺序 deny → ask → allow；不能按 agent 区分（`Agent(AgentName)` 只控制能否启动某子代理）；Bash 规则按命令文本匹配、不是安全边界（`/usr/bin/...`、`sh -c`、`git -C` 可绕过）。
3. **插件 hooks 能做按 agent + 命令拦截**：插件根 `hooks/hooks.json` 的 PreToolUse；输入 JSON 含 `tool_name`、`tool_input.command`、`agent_id`、`agent_type`（插件子代理是 `plugin:name` 形式的 scoped 名）；脚本 `exit 2` 或输出 `permissionDecision: "deny"` 即可拦截；本机实测按 `agent_type` 只拦目标子代理、主会话不受影响。插件子代理 frontmatter 的 `hooks`/`permissionMode`/`mcpServers` 会被忽略。
4. **权限继承**：子代理每次工具调用按主会话 permission rules 检查；默认继承主会话 permission mode；无 per-agent permissions 配置。
5. **本机事实**：Claude Code 2.1.358；`claude plugin validate` 不校验 `tools` 的 specifier。

结论不影响票 01 决策（用户已定不给子代理 Bash、维持复用 `criteria-checker`）。调研结果另整理为 work 仓库知识页 `C:/Study/work/pages/ClaudeCode-子代理Bash命令限制.md`。
