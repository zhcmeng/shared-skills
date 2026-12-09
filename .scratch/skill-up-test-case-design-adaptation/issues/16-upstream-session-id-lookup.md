# 上游按 session id 查会话文件，而不是取最新一份

Type: research
Status: resolved

## Question

skill-up 的 `findAgentSessionJSONL` 用「取 workspace 目录下最新的 `.jsonl`」找到 agent 这次的会话文件，而不是按启动时传进去的 session id 查。这导致同一 workspace 里有多个会话文件时（判官与被测共用同一 runtime），判官可能拿到被测的会话文件，报 `invalid JSON response`。

修法是让它按 session id 精确定位。要定的是：

1. **修在哪一层**：`findAgentSessionJSONL` 是 claude_code / qoder / codex 共用的查找入口（`internal/agent/session_lookup.go:110`）。三个引擎各自有没有可用的 session id？
   - claude_code：`--session-id <uuid>` 由 skill-up 自己生成（`internal/agent/claude_code.go:127`），会话文件名就是那个 uuid。
   - codex：`codexSessionLookupScript` 按 `$CODEX_HOME/sessions` 找（`internal/agent/codex.go:1380`）；它有没有等价的可指定 session id？
   - qodercli：注释说「qodercli offers session id from the CLI instead of the filesystem」（`internal/agent/session_lookup.go:271`）——这条已经做了？
2. **改哪些文件、怎么改**：`session_lookup.go` 的接口要不要加 session id 参数？各引擎调用点（`buildSessionResult`）怎么传？取最新一份的兜底要不要留（比如某些引擎拿不到 id 时）？
3. **怎么验证**：能不能用现有的 `evals/` 配置构造一个复现场景（判官与被测同 workspace、判官输入大），改前必现、改后不复现？还是只能靠单元测试模拟两个 session 文件？
4. **提交到哪**：这是 `alibaba/skill-up` 上游仓库的改动。本机 `C:\Study\skill-up` 是克隆，`origin` 指向官方仓库。要确认：能不能直接在上面开分支改、跑测试；要不要先开 issue 讨论；上游对这类修复有无贡献流程要求。

## 背景

[判官与被测会话相撞在 0.17.0 是否已解决](15-judge-session-collision.md) 已查清：

- 判官与被测共用同一个 runtime、同一个 workspace、同一个 home（`internal/evaluator/evaluator.go:834`）。
- `findAgentSessionJSONL` 注释原文 `resolves the newest *.jsonl session file`（`internal/agent/session_lookup.go:106-110`）。
- 会话文件按 `<workspace-key>/` 分目录，同一 workspace 的所有会话（被测的、判官的、多判官的）都在同一目录。
- CHANGELOG `[0.14.0]`：`Per-judge filesystem isolation remains future work tracked in [#308]`。
- `main` 与上游 issue 均无此问题的记录。

用户 2026-12-09 定：**新建本票，给出修复这个上游问题的方案。** 技能侧不再用「3 万字节」或「判据条数」做拆分规避——拆分对需要连贯性判断的用例是矛盾的（12 条判据的 `tp10-01-TC-10` 里 6 条是判定方法，拆开会破坏「整篇没被改差」这类整体判据）。

## 交付

一份可直接照着动手的修复方案：改哪几个文件、每个文件改什么、测试怎么写、怎么在本地验证、怎么提交上游。**本票只出方案，不动代码**（wayfinder 默认只做决策）。

## 约束

- 不改本仓库 `shared-skills` 的 `plugin/`。
- 只针对上游 `alibaba/skill-up`；目标版本 `v0.17.0`。
- 不把「拆分用例」写成方案的一部分。

## Answer

**上游自己已认定这是缺陷，修法是补齐 claude_code 按 session id 查（codex 已这么做）。**

### 关键证据：这是已知设计债

- `docs/design/multi-turn-conversation-implementation-plan.md:167` 原文：`Do not use global 'latest session' lookup under concurrent cases.parallelism`。
- `internal/agent/session_lookup.go:285-290` 注释：需要从 CLI 取 session id 而非文件系统，属另立的改动。
- **codex 引擎已经按 id 查**：`internal/agent/codex.go:1387` 的 `findCodexSessionPath` 用流里解析出的 `threadID` 精确匹配文件名。所以修 claude_code 是补齐，不是发明新机制。

### 各引擎的 session id 可得性

| 引擎 | id 来源 | 现状 |
|:---|:---|:---|
| claude_code | `claude_code.go:127` 启动前生成 uuid，`--session-id` 即文件名 | 有 id，但仍走「取最新」 |
| codex | `codex.go:1387` 从流里解析 `threadID` | **已按 id 查** |
| qodercli | `qodercli.go:266` 的 `parseQoderSessionID` 从 stdout 解析 | 有 id，仍走「取最新」 |
| qwen_code | `qwen_code.go:321` 无 id | 只能保持「取最新」 |

### 改动清单

1. **`internal/agent/session_lookup.go:110`** — `findAgentSessionJSONL` 加 `sessionID string` 参数。非空时走新分支：把 id 经 `ExecOptions.Env` 传进脚本（照 `codex.go:1393` 的 `SKILL_UP_CODEX_THREAD_ID` 写法），脚本改为 `find "$root" -type f -name "$SKILL_UP_SESSION_ID.jsonl" -maxdepth <同现有深度>`，不再按 workspace 目录名定位（id 全局唯一）。Windows 分支保留 `cygpath -w` 收尾（`buildWindowsSessionLookupScript` 已有）。
2. **`internal/agent/claude_code.go`** — `buildSessionResult`（约 480 行起）加 `sessionID` 参数；`Run`（约 172 行）与 `RunTurn`（约 594 行）传入各自已知的 id；`findClaudeSessionFile`（约 682 行）加参数。**id 非空而找不到时返回空、不回退最新**——`buildSessionResult` 已有 stdout 兜底，回退会把 bug 带回来。
3. **`internal/agent/qodercli.go:278`** — 先 `parseQoderSessionID(result.Stdout)`，再传进 `findSessionFile`；`findQoderSessionFileInConfigDir`（约 472 行）加可选 id。
4. **不动的**：`qwen_code.go:274`（无 id）；`claude_code.go:690`、`qodercli.go:482` 的 `removeAgentSessionDir`（清理动作按目录是对的）。空 id 一律保持现有「取最新一份」行为。

### 测试

`internal/agent/session_key_test.go` 加 `TestFindClaudeSessionFileUsesSessionID`：同目录放两个会话文件，把**别人的**那份 mtime 设成更新，断言按 id 取到自己那份。现有夹具 `writeSessionFixture` / `touch` / `newShellSessionRuntime` 可直接复用。现有「取最新」用例保留，覆盖无 id 的 qwen 引擎。

### 本地验证

`go test ./internal/agent -run 'Session' -race`。

端到端复现要带 `agent_judge` 的配置加较大的判官输入，依赖认证与真实跑测，**难以稳定必现**——以单元测试为准，端到端只作抽查。这一点与本仓库 15 号票的实测一致（间歇复现）。

### 提交上游

- `CONTRIBUTING.md` 要求：非平凡改动**先开 issue**；从 `main` 切 `fix/<short-description>`；提交前 `make verify` + `make test`（Windows 用 `scripts/windows/verify.ps1`）；Conventional Commits；更新 `CHANGELOG.md`；PR 需签 CLA。

### 范围外

多判官顺序执行时，前一个判官的会话文件仍留在同一目录；本方案按 id 查后各判官拿自己的那份，该场景一并解决（但方案未单独验证）。

### 与技能侧的关系

上游修好后，`usage-notes.md` 第八节可整节删除。在那之前，第八节保留现象、判据、处置、根因，不给拆分规避建议（15 号票补充）。
