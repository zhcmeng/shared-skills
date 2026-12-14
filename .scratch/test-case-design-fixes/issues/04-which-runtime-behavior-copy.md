# 运行时事实补在哪一份 runtime-behavior.md

Type: grilling
Status: resolved

## Question

用户要求运行时行为的事实只在 `/skill-upper` 的 `references/runtime-behavior.md` 一处维护；它也缺就补在那里，test-case-design 指到具体那一节，不复制第二份。

已查到的事实：这份文件有两份，内容一致，只差换行符。

- 源仓库 `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`：用户的 fork，git 管理，分支 main，工作区干净。
- 已安装副本 `C:\Users\Administrator\.claude\skills\skill-upper\references\runtime-behavior.md`：本机技能运行时读到的那份。

要定的事：补哪一份。

建议：两份都补。源仓库那份入库，已安装那份是本机技能真正读到的；只补一份，另一份就还是旧的。

备选：只补源仓库；只补已安装副本。

另注：`.scratch/test-case-design-landing/findings.md` 问题 5 记着「`/skill-upper` 是第三方技能，不改它」。那是 2026-10-02 的记录；这次用户明说要补在那里，与那条旧记录冲突，以哪条为准一并在这张票里定。

## Answer

补源仓库那一份：`C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`。已安装副本 `~/.claude/skills/skill-upper/` 不动，用户之后自己通过插件安装。

`.scratch/test-case-design-landing/findings.md` 问题 5 那条「`/skill-upper` 是第三方技能，不改它」作废，以这次为准。

test-case-design 指到补进去的那一节，不复制第二份。
