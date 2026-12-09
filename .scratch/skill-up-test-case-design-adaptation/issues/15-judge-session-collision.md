# 判官与被测会话相撞在 0.17.0 是否已解决

Type: research
Status: resolved

## Question

`usage-notes.md` 第八节记着一个坑：判官与被测共用同一个工作区与同一个 home，会话文件写进同一个 `~/.claude/projects/<工作区>/`，`findClaudeSessionFile` 取最新一份，判官那份还没落盘时会取到被测那份，表现为间歇报 `invalid JSON response`，判官输入的规模越大越容易撞（实测 2.3 万字节稳过、3.1 万起撞）。

用户 2026-12-09 主张：0.17.0 已经通过「判官与被测工作目录隔离」解决了这个问题，因此不需要按字节数估算拆用例。

源码核对**不支持**这一主张：

- `internal/evaluator/evaluator.go:834`：`newJudgeForCase(ctx, rt, configName, judgeCfg, runAgent)`，`rt` 是被测那条用例的 runtime 实例，不是新起的。
- CHANGELOG v0.17.0 的 `agent_home: temporary` 条目：`Each case, benchmark arm and retry uses a separate temporary home`——粒度是每条用例，不是判官与被测各一份。
- `internal/agent/claude_code.go:680` 的 `findClaudeSessionFile` 按 `~/.claude/projects/<workspace-key>/` 找最新一份 JSONL；判官与被测同一个 workspace、同一个 home，目录因此相同。
- v0.16.0→v0.17.0 之间判官相关提交共 7 个（`6f3ae20`、`e37deaa`、`6c3444e`、`2fb04c7`、`a4af3f2`、`8a7d56a`、`763f77e`），没有一项是「判官与被测工作目录隔离」。

要查清的事：

1. v0.17.0 或之后版本（含未发布的 `main`）是否真的解决了这个问题？从哪个版本起、靠什么机制？
2. 若已解决，`agent_home: temporary` 的「每条用例一份」是否在判官那侧另有处理（例如判官用独立 home、或会话查找改为按 session id 而非最新一份）？
3. 若未解决，上游有无相关 issue 或计划？

## 约束

- 只查事实，不改任何文件。
- 目标版本 `v0.17.0`（2026-12-08 发布）；`main` 上的改动只作参考，不作适配依据。
- 本机 `C:\Study\skill-up` 是官方仓库克隆，`git describe --tags` 为 `v0.17.0`，可直接查源码、CHANGELOG、提交历史。
- 结论要能回答：第八节应整节保留、只删字节估算、还是整节删。

## 结果去向

`usage-notes.md` 第八节的去留（用户 2026-12-09 定：先研究再定）。

## Answer

**v0.17.0 没有解决，反而比早期版本更弱。第八节整节保留，含字节数估算。**

### 1. 判官与被测共用同一个 runtime、workspace、home

代码路径逐段核过：

- `internal/evaluator/evaluator.go:834` — `newJudgeForCase(ctx, rt, …)` 传的是被测那条用例的 `rt`，不新建 runtime。
- `internal/judge/factory.go:51` — `NewAgentJudgeWithContextAndSkills(ag, rt, …)` 原样保存这个 `rt`。
- `internal/judge/agent_judge.go:167` — `j.Agent.Run(ctx, j.Runtime, agent.ExecOptions{…}, messages)`，`opts` 里没有 `Cwd`，于是 `internal/runtime/none.go:314` 落到 `cmd.Dir = r.workspace`。
- `internal/agent/claude_code.go:675-683` — `claudeSessionLookup` 指 `$home/.claude/projects`，`findClaudeSessionFile` 在该 workspace 目录下取**最新一份 JSONL**；同一文件 501-502 在每次 Run 后立刻调用。
- `internal/runtime/none.go:76` — `runDir` 是每条用例一份；`agent_home: temporary` 时 `isolatedEnvironment` 把 `HOME` 指过去（`internal/runtime/isolated_home.go:11-21`）。判官复用同一 `rt`，拿到的是同一条用例的同一份 home。
- `internal/evaluator/evaluator.go:1521-1543` — `checkIsolatedHomeAgents` 用同一个 `rt` 分别检查被测与判官，印证共用一份 home。
- `internal/config/schema.go:183-210` — `JudgeConfig` 没有 home / workspace 字段，配置层无法要求判官独立。

### 2. 版本史：隔离能力被移除过

CHANGELOG `[0.14.0] - 2026-10-20` 的 Changed 段原文：

> Multi-judge evaluation uses a shared runtime for `none`, Docker and OpenSandbox, **replacing the earlier `none`-only snapshot/fork implementation**
> **Per-judge filesystem isolation remains future work** tracked in [#308]

v0.17.0 代码里 `JudgeSnapshotProvider` / `JudgeSnapshot` 已无任何非测试实现（全仓 grep 无命中）——旧版那半套隔离也移除了。

`agent_home: temporary` 的 CHANGELOG 条目粒度是 `Each case, benchmark arm and retry`，不含判官。

### 3. `main` 与上游 issue：均无修复

- `origin/main` HEAD 为 `42a24e0`，`git log v0.17.0..origin/main` 只有 2 个提交（`42a24e0`、`182b824`），都是依赖升级。
- 上游 issue 多组关键词检索（`judge session`、`invalid JSON response`、`judge reads agent session`、`judge workspace isolation`）**未查到**记录此问题的 issue。命中 #259／#292／#192 是别的解析问题；#308（CLOSED）只覆盖 Docker/OpenSandbox 的**多判官之间**隔离，且 v0.17.0 并未落地。

### 4. 第八节去留

**整节保留，含「判官提示超 3 万字节就拆用例」与实测规模。** 问题在 v0.17.0 仍成立；在工具层修好之前，按字节数拆用例是唯一可用的规避手段，删掉估算等于删掉规避依据。

用户 2026-12-09 提出的「0.17.0 已通过判官与被测工作目录隔离解决」与本票查证结果不符，按本票结论处理。

### 5. 范围外

多判官顺序执行时，前一个判官的会话文件也留在同一目录，理论上存在判官之间的同类相撞。未展开，不影响本票结论。

## 补充：技能侧不做拆分规避（用户 2026-12-09 定）

第八节原来给的规避手段（「判官提示预计超 3 万字节就拆成两条用例」）**不采用**，理由两条：

1. **3 万字节在生成阶段算不出来**，要跑过才知道，与「配置在生成时定好、运行时不再改」（13 号票）冲突。
2. **按判据条数拆分同样不可行**：判据要连贯判断的用例，拆开会破坏判据。实测 `evals/plain-language/cases/tp10-01-TC-10-term_protection_and_boundaries.yaml` 有 12 条判据，其中只有 6 条是真判据，另外 6 条是判定方法与前置排除说明；拆开后被测要跑两遍、两次输出不同，「本来没问题的句子没被改差」「副本外文件没被动过」这类整体判据失效，耦合的判据（黑话换了 / 术语没被换掉）也会分开判。

**改为修上游**：让 `findAgentSessionJSONL` 按 session id 查，而不是取最新一份。方案见 [上游按 session id 查会话文件，而不是取最新一份](16-upstream-session-id-lookup.md)。

`usage-notes.md` 第八节的处置随之调整为：**保留现象、判据、处置、根因**（它们仍是识别这个坑的依据），但**不再给「按字节数拆用例」的规避建议**，改成指向本票与上游修复。等上游修好后，第八节可整节删除。

## 补充二：`agent_home: temporary` 保持不动（用户 2026-12-09 定）

用户曾提出「既然选择上游修复，`agent_home: temporary` 就没必要了，改回默认」。经核实后改为**暂不改**：

- 两者管的是不同的串扰。`agent_home: temporary` 管**跨用例**——用例 A 的会话被用例 B 的判官读到；上游按 session id 修复管**同用例内**——判官读到被测那份。
- 按 id 查之后，跨用例那半也会顺带解决（每个会话文件有唯一 id）。但 `temporary` 还管着另一件事：**不同用例不共用本机 `~/.claude`**（用户设置、已装技能、登录态）。上游修复不管这个。
- `temporary` 的入口保留（`credentials.md` 与 `usage-notes.md` 里的说明照旧），本技能默认仍配。

9 份存量评测配置里的 `agent_home: temporary` 一律不动。
