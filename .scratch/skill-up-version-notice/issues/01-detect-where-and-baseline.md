# 检测放在哪、拿什么当基准

Type: grilling
Status: resolved

## Question

版本不匹配由谁检测、在什么时候检测？拿什么当「应该是什么版本」的基准？本机版本比基准新时怎么办？本机根本没装时怎么办？

## Answer

- 检测放在 shared-skills 插件的 PreToolUse hook 里，脚本是 `plugin/hooks/skill-up-check`。只在模型要调用 skill-up 之前检查，不在会话启动时检查（用户 2026-12-07 改的主意：绝大部分会话不跑评测）。
- hooks.json 里两条 handler：`matcher: "Bash"` 加 `if: "Bash(skill-up *)"`，`matcher: "PowerShell"` 加 `if: "PowerShell(skill-up *)"`。命令里没有 skill-up 时 Claude Code 不启动 hook 进程。
- 基准是 test-case-design 声明的配套 CLI 版本，不查 GitHub 最新版。声明是 `plugin/skills/test-case-design/compat.env`，内容 `key=value`（只有一个键 `skill_up_cli`）；脚本按 `plugin/skills/*/compat.env` 找，不写死技能名。用 `key=value` 文本而不是 JSON 或 YAML：读它的是 bash 脚本和提交前检查，JSON 与 YAML 都要额外解析器。
- 本机 CLI 旧于声明：拦住这次调用，给升级命令。用户升级后重跑，没有「照旧跑」的出口。
- 本机 CLI 新于声明：不拦，只警告。用户没有能自己解除它的动作（升级 CLI 不是出路），拦住会卡住。
- 没找到 skill-up 命令：拦住，给安装命令。
- 声明读不到、`--version` 输出认不出、技能目录缺：拦住，说清缺什么、怎么补。拿不到确切版本就不让跑，否则跑出来的结果不可信。
- 不判断 skill-upper 技能的版本；只看目录在不在，缺了拦住，见 [上游技能版本管不管](04-skill-version-tracking.md)。
