# skill-up 参考文档

这一目录下的文档是给写实施方案规格说明（第七份）的人用的。**三份都是本技能自己写的**，不是上游原文。

| 文件 | 管什么 |
|:---|:---|
| `usage-notes.md` | 用这套方案要注意的几处：实际跑起来是什么样、做不到什么、哪里要挑——写第七份的「跑不了原样的那几条」时用它 |
| `credentials.md` | 凭据怎么配：放哪、最小写法、解析优先级、`agent_home: temporary` 为什么只认环境变量、没有凭据时怎么退 |
| `README.md` | 你正在读的这份 |

**配置字段怎么填、命令怎么用，不在这里。**那在 `/skill-upper` 技能里（`~/.claude/skills/skill-upper/` 的 `SKILL.md` 与它 `references/` 下那几份）。写第七份之前先找这个目录；找不到再看 `skill-up` 命令能不能用（`--help`／`validate` 核字段名）；都没有，就问用户要不要帮忙安装——默认装全局 `~/.claude/skills/skill-upper/`，不进项目目录。不要退回公网文档，也不要去找本机的 skill-up 克隆。

**锁定版本：`v0.17.0`（2026-12-08）。** 字段细节以 `/skill-upper` 的 `references/` 为准。读 `usage-notes.md` 前先跑一次 `skill-up --version`；低于 0.17.0 时，`usage-notes.md` 里标「0.17.0 起」的行为不成立，`environment.agent_home` 那个字段也不能用。与这个版本不一致时，把 `usage-notes.md` 当历史版本用，产出里涉及运行时行为的结论标「待确认」。

**许可**：这一目录里没有上游原文，因此不附上游许可。插件整体的许可见插件仓库的根。
