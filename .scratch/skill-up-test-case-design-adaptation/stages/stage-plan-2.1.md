# 阶段 2.1 实施计划：上游 skill-up 按 session id 查会话文件

> **状态：已执行完毕（2026-12-09）。** 改动已合进 `main`，标签 `v0.17.1`，推送到 `zhcmeng/skill-up`；worktree 已清理。

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让 skill-up 的会话查找按 session id 精确匹配，不再「取最新一份」，从而消除判官可能读到被测会话文件的隐患。

**Architecture:** 给 `findAgentSessionJSONL` 加一个可选的 `sessionID` 参数；非空时经环境变量把 id 传进查找脚本，用 `find -name "*$ID*.jsonl"` 精确匹配。claude_code 传它启动前已生成的 uuid，qodercli 传它从 stdout 已解析出的 id。id 为空时（qwen、旧版 CLI）全部走原有逻辑，行为不变。

**Tech Stack:** Go 1.27（Makefile 要求 1.26+）、`go test`、POSIX shell 脚本（Git Bash 可跑）。

**Spec:** `c:\Study\shared-skills\.scratch\skill-up-test-case-design-adaptation\stages\stage-design-2.1.md`

## Global Constraints

- 仓库：`C:\Study\skill-up`；`origin` → `zhcmeng/skill-up`（用户 fork），`upstream` → `alibaba/skill-up`。
- **只改自己的 fork，不开 issue、不提 PR、不向上游发任何东西。**
- 分支从 `upstream/main` 切（当前 HEAD 是 detached `v0.17.0`，不要从它切）。分支名 `fix/session-id-lookup`。
- 不改 `qwen_code.go`（无 session id）、不改 `removeAgentSessionDir` / `CleanupSessionDir`（按目录删是对的）、不改 `workspaceCwdMarkers` / `canonicalWorkspaceKey`（id 为空时还要靠它）。
- 不做 per-judge 文件系统隔离（上游 #308），不改构建配置与发布文件。
- 提交信息用 Conventional Commits，测试用中文注释（跟现有文件一致）。
- **推送 `origin` 前必须经用户确认。**

## Review Focus

- **同名会话文件**：两个 workspace 目录下都有同一个 id 的文件时，不能取错。测试：`TestFindClaudeSessionFileUsesSessionID` 里让「别人的」文件 mtime 更新。
- **id 非空但文件不存在**：必须返回空、不回退取最新——回退会把 bug 带回来。测试：`TestFindClaudeSessionFileWithoutSessionIDFallsBack`。
- **Windows 分支**：`buildWindowsSessionLookupScript` 复用同一个脚本构造函数，id 分支要同时覆盖两个平台。测试：`TestFindClaudeSessionFileUsesSessionID` 加一个 `rt.shell.GOOS = windows` 的子用例。
- **旧行为不能坏**：id 为空时全部现有测试（`TestFindQoderSessionFileAcrossProjectDirNamingRules` 等 11 个）必须照旧通过。

---

## File Structure

| 文件 | 职责 |
|:---|:---|
| `internal/agent/session_lookup.go` | 查找入口与脚本构造；加 id 参数与 id 分支 |
| `internal/agent/claude_code.go` | 传 id：`Run` 已有 uuid、`RunTurn` 已有参数 |
| `internal/agent/qodercli.go` | 传 id：`buildSessionResult` 已解析出 |
| `internal/agent/session_key_test.go` | 新增两个测试；改 `skipIfNoLocalBash` 放行 Git Bash |
| `CHANGELOG.md` | `[Unreleased]` 的 Fixed 段 |

---

### Task 1: 让 Windows 上的 session 测试能跑

**Files:**
- Modify: `internal/agent/session_key_test.go:459-466`（`skipIfNoLocalBash`）

**Interfaces:**
- Consumes: 无
- Produces: `skipIfNoLocalBash(t *testing.T)` — 行为改变：Windows 上只要 PATH 里有 bash 就跑，不再无条件跳过

- [ ] **Step 1: 先确认现在的跳过行为**

Run: `cd C:/Study/skill-up && go test ./internal/agent -run 'TestFindClaudeSessionFile' -v`
Expected: 两个用例都显示 `SKIP: ... session lookup script needs a POSIX shell`

- [ ] **Step 2: 改 `skipIfNoLocalBash`**

把 `if goruntime.GOOS == platform.GOOSWindows { t.Skip(...) }` 这段删掉，只保留 `exec.LookPath("bash")` 的检查：

```go
func skipIfNoLocalBash(t *testing.T) {
	t.Helper()
	if _, err := exec.LookPath("bash"); err != nil {
		t.Skip("bash not found in PATH")
	}
}
```

理由：测试用的 `shellSessionRuntime` 默认报 `platform.Shell{GOOS: platform.GOOSLinux, Family: platform.ShellPOSIX, BashPath: "bash"}`（见同文件第 537-542 行），走的是 POSIX 脚本分支，与宿主是什么系统无关。Git Bash 能跑。

同时删掉因此不再使用的 `goruntime "runtime"` 与 `platform` 两个 import（若别处仍在用则保留）。

- [ ] **Step 3: 跑测试确认不再跳过**

Run: `cd C:/Study/skill-up && go test ./internal/agent -run 'TestFindClaudeSessionFile' -v`
Expected: `PASS`，两个用例都不再 SKIP

- [ ] **Step 4: 跑整个 session 测试集，确认没有别的用例被影响**

Run: `cd C:/Study/skill-up && go test ./internal/agent -run 'Session' -v`
Expected: 全部 PASS，无 FAIL

- [ ] **Step 5: 提交**

```bash
git add internal/agent/session_key_test.go
git commit -m "test(agent): run session lookup tests on Windows via Git Bash"
```

---

### Task 2: 给查找入口加 session id 参数

**Files:**
- Modify: `internal/agent/session_lookup.go:30-35`（常量）、`110`（入口）、`288`（脚本构造）
- Test: `internal/agent/session_key_test.go`

**Interfaces:**
- Consumes: Task 1 改好的 `skipIfNoLocalBash`
- Produces:
  - 常量 `envSessionID = "SKILL_UP_SESSION_ID"`
  - `findAgentSessionJSONL(ctx context.Context, rt Runtime, lookup agentSessionLookup, sessionID string) string`
  - `buildSessionLookupScriptWithPrinter` 增加向脚本注入 id 谓词的能力（通过 `ExecOptions.Env`，不改函数签名）

- [ ] **Step 1: 写失败的测试**

在 `internal/agent/session_key_test.go` 末尾加：

```go
// TestFindClaudeSessionFileUsesSessionID 钉住「按 id 找，不按 mtime 找」。
// 同一 workspace 目录下放两个会话文件，把「别人的」那份 mtime 设成更新：
// 按 mtime 找会取错，按 id 找才对。
func TestFindClaudeSessionFileUsesSessionID(t *testing.T) {
	skipIfNoLocalBash(t)
	t.Parallel()

	home := t.TempDir()
	const workspace = "/work/skill-up-1"
	const wantID = "11111111-1111-1111-1111-111111111111"
	root := filepath.Join(home, ".claude", "projects", canonicalWorkspaceKey(workspace))

	own := filepath.Join(root, wantID+".jsonl")
	writeSessionFixture(t, own,
		`{"type":"user","cwd":"/work/skill-up-1","message":{"content":"agent","role":"user"}}`)

	// 判官那份：同一个 workspace、更新的 mtime。
	other := filepath.Join(root, "22222222-2222-2222-2222-222222222222.jsonl")
	writeSessionFixture(t, other,
		`{"type":"user","cwd":"/work/skill-up-1","message":{"content":"judge","role":"user"}}`)
	touch(t, own, time.Now().Add(-2*time.Minute))
	touch(t, other, time.Now())

	rt := newShellSessionRuntime(workspace, home)
	if got := findClaudeSessionFile(context.Background(), rt, wantID); got != own {
		t.Fatalf("findClaudeSessionFile(_, _, %q) = %q, want %q", wantID, got, own)
	}
}

// TestFindClaudeSessionFileWithoutSessionIDFallsBack 钉住「id 非空但找不到时返回空，不回退取最新」。
func TestFindClaudeSessionFileWithoutSessionIDFallsBack(t *testing.T) {
	skipIfNoLocalBash(t)
	t.Parallel()

	home := t.TempDir()
	const workspace = "/work/skill-up-1"
	root := filepath.Join(home, ".claude", "projects", canonicalWorkspaceKey(workspace))
	writeSessionFixture(t, filepath.Join(root, "99999999-9999-9999-9999-999999999999.jsonl"),
		`{"type":"user","cwd":"/work/skill-up-1","message":{"content":"x","role":"user"}}`)

	rt := newShellSessionRuntime(workspace, home)
	if got := findClaudeSessionFile(context.Background(), rt, "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"); got != "" {
		t.Fatalf("findClaudeSessionFile(_, _, missing) = %q, want empty", got)
	}
}
```

- [ ] **Step 2: 跑测试确认失败**

Run: `cd C:/Study/skill-up && go test ./internal/agent -run 'TestFindClaudeSessionFileUsesSessionID|TestFindClaudeSessionFileWithoutSessionIDFallsBack' -v`
Expected: 编译失败，`too many arguments in call to findClaudeSessionFile`

- [ ] **Step 3: 改 `session_lookup.go`：加常量与参数**

第 30-35 行的常量块加一行：

```go
envSessionID = "SKILL_UP_SESSION_ID"
```

`findAgentSessionJSONL` 签名改为：

```go
func findAgentSessionJSONL(ctx context.Context, rt Runtime, lookup agentSessionLookup, sessionID string) string
```

在构造 `ExecOptions.Env` 的地方，把 id 带上：

```go
env := map[string]string{
	envSessionWorkspace:    workspace,
	envSessionWorkspaceKey: workspaceKey,
	envSessionCwdMarkers:   strings.Join(workspaceCwdMarkers(workspace), "\n"),
}
if id := strings.TrimSpace(sessionID); id != "" {
	env[envSessionID] = id
}
```

- [ ] **Step 4: 改脚本：加 id 分支**

在 `buildSessionLookupScriptWithPrinter`（第 288 行）里，`find` 候选集构造之前插入一段：

```sh
sid=$(printenv SKILL_UP_SESSION_ID 2>/dev/null || true)
if [ -n "$sid" ]; then
  found=$(find "$root" -maxdepth <sessionDepth+1> -type f -name "*$sid*.jsonl" 2>/dev/null | head -1)
  if [ -n "$found" ]; then <printBest 收尾>; exit 0; fi
  exit 0
fi
```

要点：
- 用 `%d` 传 `sessionDepth+1`（与现有第 3 步的深度一致，多一层因为要穿过 workspace 目录）。
- `<printBest 收尾>` 复用现有的 `printBest` 字符串（Windows 分支要 `cygpath -w`）。
- **找不到就 `exit 0`、不落到后面的 mtime 逻辑**——这是「不回退」在脚本里的落地。
- 变量名不要与脚本里已有的 `ws`、`wskey`、`tmp`、`list`、`marks`、`best`、`ts` 冲突。

- [ ] **Step 5: 改 `claude_code.go` 传 id**

第 682 行：

```go
func findClaudeSessionFile(ctx context.Context, rt Runtime, sessionID string) string {
	return findAgentSessionJSONL(ctx, rt, claudeSessionLookup, sessionID)
}
```

第 485 行 `buildSessionResult` 签名加 `sessionID string` 参数，第 502 行的调用传下去。
第 179 行（`Run`）与第 589 行（`RunTurn`）的调用处，把各自的 `sessionID` 传进去。

- [ ] **Step 6: 跑测试确认通过**

Run: `cd C:/Study/skill-up && go test ./internal/agent -run 'TestFindClaudeSessionFile' -v`
Expected: 4 个用例全 PASS

- [ ] **Step 7: 跑全部 session 测试，确认旧行为没坏**

Run: `cd C:/Study/skill-up && go test ./internal/agent -run 'Session' -v`
Expected: 全 PASS（含 11 个原有的 `TestFindQoderSessionFile*`）

- [ ] **Step 8: 提交**

```bash
git add internal/agent/session_lookup.go internal/agent/claude_code.go internal/agent/session_key_test.go
git commit -m "fix(agent): look up Claude session files by session id"
```

---

### Task 3: qodercli 也传 id

**Files:**
- Modify: `internal/agent/qodercli.go:264-278`、`456-457`、`472`

**Interfaces:**
- Consumes: Task 2 的 `findAgentSessionJSONL(..., sessionID)`
- Produces: `findQoderSessionFileInConfigDir(ctx context.Context, rt Runtime, configDir string, sessionID string) string`

- [ ] **Step 1: 改调用点**

`buildSessionResult`（第 264 行）第 266 行已经解析出 `sessionID`；把第 278 行改为：

```go
sessionFilePath := a.findSessionFile(cleanupCtx, rt, sessionID)
```

`findSessionFile`（第 456 行）与第 453 行的另一处调用，都加参数；`findQoderSessionFileInConfigDir`（第 472 行）签名加 `sessionID string`，内部传给 `findAgentSessionJSONL`。

- [ ] **Step 2: 跑测试**

Run: `cd C:/Study/skill-up && go test ./internal/agent -run 'Session' -v`
Expected: 全 PASS

- [ ] **Step 3: 编译整个项目，确认没有别处调这些函数**

Run: `cd C:/Study/skill-up && go build ./...`
Expected: 无输出

- [ ] **Step 4: 提交**

```bash
git add internal/agent/qodercli.go
git commit -m "fix(agent): look up Qoder session files by session id"
```

---

### Task 4: CHANGELOG 与全量验证

**Files:**
- Modify: `CHANGELOG.md`

- [ ] **Step 1: 在 `[Unreleased]` 的 Fixed 段加一条**

```markdown
- Look up agent session files by session id instead of the newest file in the
  workspace directory, so a judge running in the same workspace can no longer
  pick up the transcript of the agent under test.
```

- [ ] **Step 2: 跑全量检查**

Run: `cd C:/Study/skill-up && make verify`
Expected: 通过（fmt-check、vet、revive、lint）

- [ ] **Step 3: 跑全部测试**

Run: `cd C:/Study/skill-up && go test ./internal/agent ./internal/evaluator ./internal/judge -race`
Expected: 全 PASS

- [ ] **Step 4: 提交**

```bash
git add CHANGELOG.md
git commit -m "docs: note the session-id lookup fix"
```

---

### Task 5: 编译并替换本机二进制

**Files:**
- 替换：`~/.local/bin/skill-up.exe`

- [ ] **Step 1: 备份现有二进制**

```bash
cp ~/.local/bin/skill-up.exe ~/.local/bin/skill-up.exe.bak-0.17.0
```

- [ ] **Step 2: 编译**

Run: `cd C:/Study/skill-up && make build`
Expected: 产出 `dist/skill-up.exe`（若路径不同，看 Makefile 第 26 行的 build 目标输出）

- [ ] **Step 3: 替换并验证版本**

```bash
cp <编译产物> ~/.local/bin/skill-up.exe
~/.local/bin/skill-up.exe --version
```
Expected: 打印版本串（带 dirty 后缀，因为工作区有未提交改动）

- [ ] **Step 4: 验证配置还能跑**

Run: `cd C:/Study/shared-skills && skill-up validate evals/plain-language/eval.yaml`
Expected: `✓ eval.yaml is valid`

- [ ] **Step 5: 推送分支（推送前须经用户确认）**

```bash
git push -u origin fix/session-id-lookup
```

---

## Self-Review

**Spec coverage：**

| 设计里的要求 | 落在哪个任务 |
|:---|:---|
| `findAgentSessionJSONL` 加 id 参数 | Task 2 Step 3 |
| 脚本加 id 谓词、经 Env 传 | Task 2 Step 4 |
| claude_code 的 Run / RunTurn / buildSessionResult / findClaudeSessionFile 传 id | Task 2 Step 5 |
| id 非空找不到时返回空、不回退 | Task 2 Step 4（脚本 `exit 0`）+ 测试 Step 1 |
| qodercli 传 id | Task 3 Step 1 |
| qwen 不改 | 未列入任务（Global Constraints 已明写不改） |
| CHANGELOG | Task 4 Step 1 |
| 测试：按 id 取到自己那份 | Task 2 Step 1 |
| 测试：id 找不到返回空 | Task 2 Step 1 |
| 本机编译替换 | Task 5 |
| 从 `upstream/main` 切分支 | 执行前的前置动作，见下方说明 |
| Windows 分支同样覆盖 | Task 2 Step 4 的 `printBest` 复用；现有 Windows 测试套用同一脚本构造函数 |

**执行前置（不在任务里，动代码前做）：**

```bash
cd C:/Study/skill-up
git checkout -b fix/session-id-lookup upstream/main
```

**Step scan：** 每个 Step 都有可检查的结果（跑测试看到 SKIP / 编译错误 / PASS，或 `git commit`）。没有「TBD」「视情况」。

**Type consistency：** `findAgentSessionJSONL(ctx, rt, lookup, sessionID)`、`findClaudeSessionFile(ctx, rt, sessionID)`、`findQoderSessionFileInConfigDir(ctx, rt, configDir, sessionID)` 在 Task 2、3 里一致。

**Review Focus 逐条有测试：** 同名文件 → `TestFindClaudeSessionFileUsesSessionID`；id 找不到 → `TestFindClaudeSessionFileWithoutSessionIDFallsBack`；Windows 分支 → 复用同一脚本构造，现有 Windows 测试套跑；旧行为 → Task 2 Step 7 跑全量 session 测试。

**Proportion：** 计划长度与设计相当，代码块只给了签名与测试断言，没有写实现正文。
