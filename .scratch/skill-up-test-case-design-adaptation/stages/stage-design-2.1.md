# 阶段 2.1 设计：上游 skill-up 按 session id 查会话文件

> **状态：已执行完毕（2026-12-09）。** 改动已合进 `main`，标签 `v0.17.1`，推送到 `zhcmeng/skill-up`；worktree 已清理。

## 意图与目标

修掉一个上游 bug：判官与被测共用同一个 workspace，两者的会话文件写进同一个 `~/.claude/projects/<workspace-key>/`；`findAgentSessionJSONL` 先按「记录的工作目录」筛、再取最新一份，而判官与被测的 cwd 完全相同，两者都通过筛选，于是判官可能拿到被测那份会话，回话解析失败，报 `invalid JSON response`。

修法：启动时本来就知道 session id（`claude --session-id <uuid>`），按 id 精确查文件名，不再比 mtime。

依据：[判官与被测会话相撞在 0.17.0 是否已解决](../issues/15-judge-session-collision.md)、[上游按 session id 查会话文件，而不是取最新一份](../issues/16-upstream-session-id-lookup.md)。

## 现状核查（2026-12-09，对 `upstream/main` `7bf272cb`，即 v0.17.0 之后 3 个提交的最新状态）

> v0.17.0 之后的 3 个提交（`7bf272c` 拒绝负数超时、`42a24e0` 与 `182b824` 两个依赖升级）都不碰 `internal/agent/` 与 `internal/evaluator/`，下面引的行号在 `v0.17.0` 与 `upstream/main` 上都成立。

- `internal/agent/session_lookup.go:110` 的 `findAgentSessionJSONL(ctx, rt, lookup)` 只收 `agentSessionLookup`，没有 id 参数。
- 查找脚本 `buildSessionLookupScriptWithPrinter`（同文件第 288 行）分三步：按目录名规范化匹配 → 按 transcript 记录的 cwd 过滤 → 取 mtime 最新。判官与被测 cwd 相同，第一步与第二步都分不开，只剩第三步。
- 同一文件第 30-35 行的环境变量常量：`SKILL_UP_SESSION_WS`、`SKILL_UP_SESSION_WSKEY`、`SKILL_UP_SESSION_CWD_MARKERS`。新加的那个照这个命名习惯叫 `SKILL_UP_SESSION_ID`。
- `internal/agent/claude_code.go:120` 的 `Run` 在第 127 行生成 `sessionID`，`--session-id` 即文件名；第 545 行的 `RunTurn` 从参数拿到 `sessionID`。两处都在 `buildSessionResult`（第 485 行）之后才把它写回 `SessionResult`，查找时没用上。
- `internal/agent/qodercli.go:264` 的 `buildSessionResult` 在第 266 行就已 `parseQoderSessionID(result.Stdout)`，但第 278 行的 `a.findSessionFile(cleanupCtx, rt)` 没把 id 传进去——**id 早就有了，只是没用上**，不是顺序问题。
- `internal/agent/codex.go:1387` 的 `findCodexSessionPath` 已经按 `threadID` 精确匹配文件名（`-name "*$SKILL_UP_CODEX_THREAD_ID*.jsonl"`），是现成的参照写法。
- `internal/agent/qwen_code.go` 没有 session id，只能继续按目录 + mtime 找。
- 上游自己认定这是设计债：`docs/design/multi-turn-conversation-implementation-plan.md:167` 原文 `Do not use global 'latest session' lookup under concurrent cases.parallelism`；`session_lookup.go:285-290` 注释写着「requires taking the session id from the CLI instead of the filesystem … tracked separately」。

## 不做

- 不做 per-judge 文件系统隔离（上游 #308 那件事）。那是另一种解法，改动面大，且判官需要读被测的产出，独立 workspace 得先解决材料怎么搬过去。
- 不改 qwen 引擎的查找方式——它拿不到 id。
- 不改 `removeAgentSessionDir` / `CleanupSessionDir` 这两条清理路径：它们按目录删，本来就该按目录。
- 不动 `workspaceCwdMarkers`、`canonicalWorkspaceKey` 这套目录识别逻辑：id 为空时（qwen、旧版 CLI）还得靠它。
- 不改本仓库 `shared-skills` 的 `plugin/`。
- 不做与本次无关的上游改进（构建配置、发布文件、依赖升级）。

## 考虑过的做法

| 做法 | 取舍 |
|:---|:---|
| **给查找加 session id 参数，按文件名精确匹配**（已选） | 改动集中在查找入口与三个调用点，语义单一；codex 已有同样写法可参照；id 为空时行为完全不变 |
| 判官改用独立的 home 或 workspace | 能从根上分开，但判官要读被测的 final_message、transcript、workspace_diff，得先解决材料怎么搬；这正是上游 #308 没做完的事，不在本次范围 |
| 只在 claude_code 里另写一套按 id 查找，不动共用入口 | 少改一个共用函数，但 qoder 的同一个 bug 留着；且查找逻辑会分叉成两份 |
| 用文件 mtime 加容差、或等一小段时间再取最新 | 治不了根：判官那份落盘晚是常态，等待时长的选择没有依据，反而把间歇问题变成概率问题 |

## 详细设计

### 1. `findAgentSessionJSONL` 加 id 参数

签名改为 `findAgentSessionJSONL(ctx context.Context, rt Runtime, lookup agentSessionLookup, sessionID string) string`。

`sessionID` 非空时，走新的 id 分支；为空时走现有全部逻辑，一行不改。

### 2. 脚本加 id 过滤

`buildSessionLookupScriptWithPrinter` 加一个「文件名含 id」的 `find` 谓词，照 codex 的 `-name "*$SKILL_UP_CODEX_THREAD_ID*.jsonl"` 写法（通配而不是精确相等——万一某个 CLI 在文件名前后加东西，通配更宽容）。id 经 `ExecOptions.Env` 传入，常量名 `SKILL_UP_SESSION_ID`，与现有的 `SKILL_UP_SESSION_WS` 一套命名对齐。不拼进脚本正文——避免引号与特殊字符问题。

保留目录筛选（仍只在本 workspace 那几个目录下找），只把「取最新一份」换成「文件名含 id」。这样做的好处：万一两个 workspace 有同名 id（实际不会，uuid 唯一），也不会跨 workspace 取错文件。

脚本里给 id 分支单开一段，与现有的 cwd 过滤 + mtime 排序分开写；`printBest` 那段收尾逻辑照旧，只是候选集变成零或一条。

### 3. claude_code

- `buildSessionResult` 加 `sessionID string` 参数，传给 `findClaudeSessionFile`。
- `Run`（约 179 行）传 `sessionID`；`RunTurn`（约 589 行）传它自己的 `sessionID`。
- `findClaudeSessionFile(ctx, rt, sessionID)`。
- **id 非空但没找到时返回空，不回退取最新**。`buildSessionResult` 已有 stdout 兜底（transcript 为空时从 stdout 拼一条），不会因此丢结果；回退反而把 bug 带回来。

### 4. qodercli

`buildSessionResult`（第 264 行）已经解析出 `sessionID`（第 266 行），只是没往下传。改动是把 `a.findSessionFile(cleanupCtx, rt)`（第 278 行）改成 `a.findSessionFile(cleanupCtx, rt, sessionID)`，`findQoderSessionFileInConfigDir`（第 472 行）加可选 id 参数。id 为空（旧版 CLI 不吐 id）时行为不变。

### 5. qwen_code

不改。`findAgentSessionJSONL` 收空 id，走原有逻辑。

### 6. CHANGELOG

在 `[Unreleased]` 的 Fixed 段加一条：按 session id 精确定位会话文件，避免同一 workspace 内判官与被测取到对方的 transcript。

## 测试

`internal/agent/session_key_test.go` 新增 `TestFindClaudeSessionFileUsesSessionID`：

1. 同一 workspace 目录下放两个会话文件：一个是本次的 id，另一个是「别人的」。
2. 把「别人的」那份 mtime 设成更新。
3. 断言按 id 取到自己那份。

现有夹具 `writeSessionFixture`、`touch`、`newShellSessionRuntime` 直接复用。现有「取最新」的用例保留，覆盖 id 为空的情形。

再加一条：id 非空但文件不存在时返回空字符串（不回退）。

## 完成判据

- `go test ./internal/agent -run 'Session' -race` 通过。
- `make verify` 与 `make test` 通过（Windows 用 `scripts/windows/verify.ps1`）。
- 新增的两个用例在改前失败、改后通过（先写测试）。
- 端到端复现只作抽查：15 号票已确认这个坑是间歇性的，跑一次不出不能证明没修好，以单元测试为准。
- **本机装的是修复版**：`skill-up --version` 能出串，`skill-up validate` 能跑通九份配置中的任意一份。
- 改动已推到 `zhcmeng/skill-up` 的 `fix/session-id-lookup` 分支（推送前经用户确认）。

## 提交方式

**只改自己的 fork `zhcmeng/skill-up`，完全不碰上游**（用户 2026-12-09 定）：

- **不开 issue、不提 PR**，不向上游发任何东西。
- 所有改动留在 `zhcmeng/skill-up` 上，分支 `fix/session-id-lookup`，从 `upstream/main` 切。
- Conventional Commits，例如 `fix(agent): look up session files by session id`；更新 `CHANGELOG.md`。
- **推送 `origin` 前须经用户确认**（推到公开仓库仍然可见）。

## 本机怎么用上修复版（用户 2026-12-09 定：自己编译）

改完代码后在本机编译，替换 `~/.local/bin/skill-up.exe`：

1. `make build`（Makefile 第 26 行；版本号取自 `git describe`，带 dirty 后缀）。
2. 先把现有二进制备份成 `skill-up.exe.bak-<版本>`——目录里已有 `bak-0.16.0` 与 `bak-source-build` 两个先例。
3. 替换后跑 `skill-up --version` 确认版本串，再跑一次 `skill-up validate` 确认能用。
4. 编辑器 `/skill-upper` 技能里记的版本号与能力说明不用改：修复不改任何配置字段，只是让会话查找更准。

**后续上游发新版时**：需要把这次改动重新合到新版本上。改动只有三个文件、几十行，`git rebase upstream/main` 或 cherry-pick 都可以。

## 仓库与环境（2026-12-09 已就绪）

- `C:\Study\skill-up` 的 `origin` → `https://github.com/zhcmeng/skill-up.git`（用户的 fork，公开）。
- `upstream` → `https://github.com/alibaba/skill-up.git`。
- fork 的 `main` 已同步到上游 `7bf272cb`（2026-12-09），`v0.17.0` 标签已推上去（`e25c4592`）。
- 本地 HEAD 当前在 `v0.17.0`（`6b7dc28`），detached。**切分支时从 `upstream/main` 切**，不要从 detached HEAD 切。
- Go 1.27.0 已装（Makefile 要求 1.26+）。本机 skill-up 装在 `~/.local/bin/skill-up.exe`，当前 0.17.0。

## 留给实施者的

- 脚本里 id 分支的具体写法（`find` 谓词怎么拼、Windows 分支怎么对齐）。
- 测试夹具的具体改动方式。
- 若实施中发现 `buildSessionResult` 的其它调用点也带 id，顺带传；不影响结果的不强求。
