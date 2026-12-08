# 提示怎么显示、提示什么

Type: grilling
Status: resolved

## Question

检测到不匹配后，提示怎么到用户眼前？提示多少次？提示里带不带升级命令？这次调用跑不跑？

## Answer

- 拿不到确切版本，或本机旧于声明：`permissionDecision: "deny"` 拦住这次调用。`permissionDecisionReason` 写清缺什么、怎么补（`deny` 的理由只给模型看）；顶层 `systemMessage` 写同一句给用户看。
- 本机新于声明：不拦。`systemMessage`（给用户）与 `hookSpecificOutput.additionalContext`（给模型）写同一句警告。
- 提示里带升级命令：
  - CLI 用官方安装脚本并固定版本：`SKILL_UP_VERSION=<声明版本> curl -fsSL https://raw.githubusercontent.com/alibaba/skill-up/main/install.sh | bash`。
  - 缺 skill-upper 技能时，给取上游 `skills/skill-upper/` 的命令。
  - 命令要能在 Windows 的 Git Bash 下跑。
- 检查发生在每次调用 skill-up 之前，不做去重，因此不需要状态文件。
- 提示文案用中文，按说人话规则写。
- 用户最初要的是 SessionStart 的 `systemMessage` 每次会话提示，2026-12-07 改为调用前检查。
