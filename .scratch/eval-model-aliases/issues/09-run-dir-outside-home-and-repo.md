# 跑测运行目录放到用户主目录和仓库之外

Type: task
Status: resolved

## Question

评测会话一直带着本机的 19 份个人规则（`C:\Users\Administrator\.claude\rules\`），被测会话和判官会话都一样。原因已查实（见 [本批改成别名并重跑三遍](03-convert-this-batch-and-rerun.md) 的「查出的问题」一节）：skill-up 在系统临时目录建运行目录，Windows 上它在用户主目录里面；Claude Code 从工作目录逐级往上加载每一级的 `CLAUDE.md`、`.claude/CLAUDE.md`、`.claude/rules/*.md`，主目录那一级因此被装进上下文。

要做的事：跑测时把 skill-up 的 `TMP`、`TEMP` 指到一个干净目录（用户 2026-12-10 同意，位置 `C:\Study\skill-up-workspaces`），并把这个做法写进 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`。这张票是 [本批改成别名并重跑三遍](03-convert-this-batch-and-rerun.md) 重跑前的条件。

验收：

- 用新位置跑一条探针用例：会话上下文里没有 `~/.claude/rules/` 下的任何文件，也没有仓库自己的 `CLAUDE.md` 与 `.claude/rules/`。
- 做法写进方案说明.md，`bash checks/verify.sh test-case-design` 通过。

## 进展

- 2026-12-10：做法已写进 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 第四节「跑测的运行目录放到用户主目录和仓库之外」；`bash checks/verify.sh test-case-design` 通过。
- 探针实跑（`runs/2026-12-10-r22-probe-outside`）：运行目录落在 `C:\Study\skill-up-workspaces\skill-up-2155807970`，PASS。会话记录里加载的规则文件只有工作区自己的 `workspace/CLAUDE.md`（探针夹具），没有 `~/.claude/rules/` 下的个人规则，也没有仓库的 `CLAUDE.md` 与 `.claude/rules/`。

## Comments

- 问过并行会话「测评2」（2026-12-10）。它没有关于这个问题的既有结论，也没做过实跑验证；它推荐的方向与本票相同（运行目录放在祖先链不经过用户主目录的位置），并说会话记录里搜规则正文 0 命中。它搜的是正文特征串；记录里实际存的是规则注入时的 `Contents of <路径>` 列表。按路径搜 r20 的记录（`runs/2026-12-10-r20-tc25/.../5b072d7b-....jsonl`），19 份个人规则的路径都在。它提到的 `~/.config/skill-up/config.yaml` 的 `env` 段属实：`internal/userconfig/apply.go` 第 86 行用 `os.Setenv` 写进 skill-up 进程自己的环境，只在变量未设置时才写，已补进方案说明。

## Answer

运行目录放到 `C:\Study\skill-up-workspaces`，两条落法都验证过：

- 写进了本机的 `~/.config/skill-up/config.yaml` 的 `env` 段（用户 2026-12-10 同意）。注意：这个 `env` 段只在环境里没有这个变量时才写入，而 Windows 的 shell 默认有 `TMP`、`TEMP`，所以跑测命令要带 `env -u TMP -u TEMP` 才吃得到配置。实跑（`runs/2026-12-10-r22-probe-outside`、`runs/2026-12-10-r23-probe-userconfig`）运行目录都落在 `C:\Study\skill-up-workspaces`，会话记录里只有工作区自己的 `CLAUDE.md`。
- 第一次跑 TC-25 三遍（`runs/2026-12-10-r24-tc25`）时脚本漏了 `-u TMP -u TEMP`，三遍的运行目录全落在系统临时目录、三遍作废（用户 2026-12-10 定：第一遍出问题就不该继续跑；这次前两遍碰巧过了，但环境不对，不作数）。脚本已修，重跑在 `runs/2026-12-10-r25-tc25`。
- 方案说明.md 第四节写明了做法：位置的两条要求（不在用户主目录下、往上各级没有 `CLAUDE.md` 与 `.claude/`）、跑测命令前设 TMP/TEMP 的写法、用户配置的写法与 `env -u TMP -u TEMP` 的前提、核对方法。`bash checks/verify.sh test-case-design` 通过。

skill-up 跑完会删掉自己的运行目录，`C:\Study\skill-up-workspaces` 下会留一个 `claude` 目录（claude 的配置残留），定期清理即可。
