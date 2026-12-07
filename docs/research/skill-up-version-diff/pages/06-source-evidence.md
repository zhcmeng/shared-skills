# 源码证据（skill-up v0.16.0，按需标注 v0.14/v0.15 差异）

本地副本：`versions/v0.16.0/`（git archive 导出的 tag 内容）。行号以该副本为准。
所有摘录均为静态读取，未运行仓库内代码。

## 1. agent_judge 的默认 pass_threshold 与通过判定

`internal/judge/agent_judge.go:24-25`：

```go
// DefaultPassThreshold is the default minimum pass rate for agent_judge.
DefaultPassThreshold = 0.7
```

`internal/judge/agent_judge.go:119-132`（节选）：

```go
threshold := DefaultPassThreshold
...
if cfg.PassThreshold != nil {
    threshold = *cfg.PassThreshold
}
```

`internal/judge/agent_judge.go:526-530`：

```go
if len(assertions) > 0 && result.Summary.PassRate >= j.PassThreshold {
    result.Status = StatusPass
} else if len(assertions) > 0 {
    result.Status = StatusFail
}
```

`internal/judge/judge.go:247-267`（节选）：PassRate = passed / (passed + failed)；
`Skipped` 断言 `Passed=false`，因此计入分母、不得分；断言为零时 PassRate 置 1.0（vacuous pass）。

```go
for _, a := range assertions {
    if a.Passed {
        passed++
    } else {
        failed++
    }
}
total := passed + failed
...
passRate = float64(passed) / float64(total)
...
if failed > 0 {
    status = StatusFail
}
```

expect 门控失败时生成 skipped 断言：`internal/judge/expect.go:129`：

```go
Text: text, Skipped: true, Evidence: "not evaluated: expect gate failed",
```

v0.14.0 CHANGELOG 明确这是本版修复：
“Keep configured single-judge assertions in the scoring denominator when an `expect` gate fails, assigning skipped assertions no credit…”（`CHANGELOG.md` 在 v0.14.0 段 “Fixed” 第 9 条）。

## 2. --iteration 与稳定性汇总

`internal/cli/run.go:123`：

```go
runCmd.Flags().Int("iteration", 0, "Repeat selected eval cases N times for stability/flakiness sampling. Positive N writes iteration-<N> artifacts and prints a current-command summary when N > 1. 0 = auto-append one run after the last existing iteration without summarizing history")
```

`internal/runner/runner.go:164-170`（0 = 自动追加）：

```go
runCount := opts.Iteration
startIteration := 1
if runCount <= 0 {
    // Auto-detect: find the next available iteration number in the workspace.
    runCount = 1
    startIteration = nextIterationNumber(workspaceDir)
}
```

`internal/runner/runner.go:214-271`（节选）：每个 iteration 单独写结果，最后把
所有 iteration 的结果并入 `allResults`；`runCount > 1` 时打印稳定性汇总。

```go
allResults := make([]evaluator.EvalResult, 0, plan.TaskPlan.TaskTotal)
for _, iteration := range plan.TaskPlan.Iterations {
    ...
    results, err := ev.EvaluatePlan(ctx, iteration.Tasks)
    ...
    allResults = append(allResults, results...)
    ...
    if err := r.WriteResults(ctx, results, plan.ReportName, plan.SkillDir, runNumber, opts.Formats, iterationStartTime, iterationEndTime); err != nil {
    ...
}
if runCount > 1 {
    printIterationStabilitySummary(allResults)
}
return allResults, nil
```

`internal/runner/runner.go:399-424`：汇总行格式，状态多于一种时追加 `-> flaky`。

```go
parts := []string{fmt.Sprintf("%s: %d trials", summary.caseID, summary.trials)}
...
line := strings.Join(parts, ", ")
if len(summary.counts) > 1 {
    line += " -> flaky"
}
```

测试固定了同一格式：`internal/runner/workspace_options_test.go:239`：

```go
if got, want := formatIterationStabilitySummary(summary), "case_a: 3 trials, 2 PASS, 1 FAIL -> flaky"; got != want {
```

四个 tag 中该测试文本一致（v0.13.0 / v0.14.0 / v0.15.0 / v0.16.0 的
`internal/runner/workspace_options_test.go:239`）。

## 3. 退出码

`docs/guide/cli-reference.md:122-130`（v0.16.0）：

| Exit code | Meaning |
|:---:|:---:|
| `0` | All cases passed |
| `1` | At least one case failed/errored |

`internal/cli/run.go:366-391`：统计所有结果（跳过 `without_skill`），有 ERROR 或 FAIL 即返回错误。
该函数的 `results` 来自 `executeEvaluation` → `run.Evaluate` → `EvaluatePlan` 的 `allResults`，
即 `--iteration N` 时覆盖 N 个 iteration 的全部结果。

```go
func exitStatusError(stderr io.Writer, results []evaluator.EvalResult) error {
    hasFail := false
    hasError := false
    for _, result := range results {
        if result.Configuration == "without_skill" {
            continue
        }
        switch result.Status {
        case judge.StatusFail:
            hasFail = true
        case judge.StatusError:
            hasError = true
        }
    }
    ...
}
```

## 4. 严格 YAML（v0.15.0 起）

`internal/config/loader.go:178-187`：

```go
func decodeConfig(data []byte, target any) (judgeSet, judgesSet bool, err error) {
    decoder := yaml.NewDecoder(bytes.NewReader(data))
    decoder.KnownFields(true)
    if err := decoder.Decode(target); err != nil {
        return false, false, err
    }
```

`internal/config/loader_test.go:1108-1124` 证明未知字段（含 `<<` 合并进来的）会失败：

```go
if err := caseErr(t, validCase+"judgez:\n  type: rule_based\n"); err == nil || !strings.Contains(err.Error(), `line 4: field judgez not found`) {
```

`internal/config/loader_test.go:1201-1237` 进一步覆盖嵌套字段与 `report.formts` 等拼写错误。

`internal/config/schema.go:302-337` 的 `CaseConfig` 字段表里没有 `skills`、`setup_steps`、
`cases.defaults`、`parallelism` 等批次级字段。v0.15.0 起在用例层写这些字段会按未知字段拒绝
（v0.14.0 及以前为非严格解析，静默丢弃）。具体错误文本本次未实跑确认。

## 5. report.formats 校验（v0.16.0 起）

`internal/config/validator.go:95` 调用 `validateReportFormats(cfg.Report.Formats)`。

`internal/config/validator.go:449-467`：

```go
// validateReportFormats rejects report.formats values that both the runner and
// the offline report command would otherwise ignore. An unknown value used to
// pass validation and then produce no report at all, so a typo looked like a
// successful run.
func validateReportFormats(formats []string) []string {
    ...
        switch format {
        case "json", "junit", "html":
        default:
            errs = append(errs, fmt.Sprintf("report.formats[%d] must be one of json, junit, html (got %q)", i, format))
        }
    ...
}
```

v0.16.0 CHANGELOG “Fixed” 第 4 条说明：此前未知值静默跳过，runner 仍打印报告已保存。

## 6. judge.output.mode: file（v0.15.0 新增）

`internal/config/schema.go:175-182`：

```go
// JudgeOutputConfig selects the agent judge result delivery channel.
type JudgeOutputConfig struct {
    Mode string `json:"mode,omitempty" yaml:"mode,omitempty"` // final_message (default) or file
}
```

`internal/config/validator.go:286-289`：

```go
errs = append(errs, "judge.output is only supported when judge.type is agent_judge")
...
errs = append(errs, "judge.output.mode must be one of: final_message, file")
```

文档：`docs/guide/writing-evals.md:1629-1665`（`judge.output.mode: file` 用模板文件收结果，
默认仍是 `final_message`；文件模式提高交付可靠性，不保证判得更准）。

## 7. 技能安装目录名与 evals/ 排除

`internal/runtime/runtime.go:228-247`：

```go
type SkillConfig struct {
    Source string
    Target string
    // Name is the skill's declared name (SKILL.md frontmatter), when it is
    // known and usable as a directory name.
    Name    string
    Include []string
    Exclude []string
}

// DirName returns the directory a skill is installed under when Target is not
// set: its declared Name, so the agent sees the skill under the name its own
// text uses, or the source directory's basename when no name is known.
func (c SkillConfig) DirName() string {
    if c.Name != "" {
        return c.Name
    }
    return filepath.Base(c.Source)
}
```

`internal/evaluator/evaluator.go:1462-1495`：`declaredSkillDirName` 只接受
`^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$` 且排除 Windows 设备名；`checkSkillDirCollisions`
拒绝两个技能装进同一目录。

`internal/agent/skill.go:56-62`（v0.16.0；v0.14/v0.15 同样存在）：

```go
relSlash := filepath.ToSlash(rel)
if relSlash == "evals" {
    return filepath.SkipDir
}
```

v0.16.0 CHANGELOG “Fixed” 第 8 条：安装改用 `SKILL.md` frontmatter 的 `name`；
目录名不同（如快照副本）时按声明名安装，无可用声明名时退回目录名。

## 8. cleanup_sessions（v0.16.0 新增）

`internal/config/schema.go:42-46`：

```go
// CleanupSessions deletes the agent's per-workspace session directory (for
// example Claude Code's ~/.claude/projects entry) together with the
// workspace. Off by default: it removes user-visible history that today
// survives an evaluation.
CleanupSessions bool     `yaml:"cleanup_sessions,omitempty"`
```

`internal/cli/run.go:124`（flag）、`internal/cli/run.go:422-470`（显式 false 覆盖 YAML，
`--no-delete` 优先）。

`internal/agent/claude_code.go:664-667`：

```go
// CleanupSessionDir removes the project directory Claude Code created for this
// workspace...
func (a *ClaudeCodeAgent) CleanupSessionDir(ctx context.Context, rt Runtime) error {
```

默认关闭；不加这个开关则行为与 v0.14/v0.15 相同。

## 9. SKILL_UP_VARIANT（v0.15.0 新增）

`internal/runtime/runtime.go:18-19`：

```go
// VariantEnvName identifies the framework-owned execution configuration variable.
VariantEnvName = "SKILL_UP_VARIANT"
```

`internal/evaluator/evaluator.go:1319-1334`：在 `environment.env` 里写该名字直接报错；
框架在每条用例的 runtime 环境里注入 `with_skill` 或 `without_skill`。

```go
if _, exists := e.evalCfg.Environment.Env[runtime.VariantEnvName]; exists {
    return nil, agent.RuntimeObservation{}, errors.New("environment.env.SKILL_UP_VARIANT is reserved for the framework")
}
...
rtCfg.Env[runtime.VariantEnvName] = configName
```

文档：`docs/guide/writing-evals.md:523-525`。

## 10. tool_called 按名称精确匹配

`internal/judge/rule_based.go:323-331`：

```go
func evalToolCalled(rule *config.ToolCalledRule, tr transcript.Transcript) AssertionResult {
    calls := tr.ToolCalls()
    for _, msg := range calls {
        if msg.ToolCall == nil {
            continue
        }
        if msg.ToolCall.Name != rule.Name {
            continue
        }
```

`internal/judge/rule_based.go:605-615`（tool_not_called_in_turn）同样用 `==` 比较。

v0.15.0 的 `skills/skill-upper/references/judge-types.md` 把示例从
`github::create_pull_request` 改为 `mcp__github__create_pull_request`，并写明
Claude Code / Codex / Qoder CLI 记录 MCP 工具为 `mcp__<server>__<tool>`。

## 11. Windows 提示传递（v0.14.0 修复）

`internal/agent/prompt_delivery.go`（v0.14.0 diff 新增逻辑；v0.16.0 同）：

```go
// MSYS2 bash can truncate quoted argv near 8 KiB when launched by a
// native Windows process. Keep prompt contents out of that command line,
// regardless of a configured inline threshold or the host OS.
if rt != nil && rt.Shell().GOOS == platform.GOOSWindows {
    threshold = 0
}
```

文档：`docs/guide/windows.md` v0.14.0 起 “Known limitations” 第一条。
v0.14→v0.16 该文件无差异。

`internal/platform/bash_windows.go` 的 `SKILL_UP_BASH` 查找顺序在四个 tag 中一致。

## 12. baseline 与 compare

`docs/guide/cli-reference.md:36`（v0.16.0）：`--baseline` = “Override `benchmark.enabled`
to `true` for this run”。

v0.15.0 的 `skills/skill-upper/SKILL.md`（Step 7）明确：

> `--baseline` compares with and without a Skill; it does not compare old and new Skill versions.
> ... `--iteration N` samples one version, not N revisions.

`internal/cli/compare.go`、`internal/compare/*` 为 v0.15.0 新增的离线比较命令；不改变 `run` 与
既有报告输出（v0.15.0 CHANGELOG “Added” 第 1 条、cli-reference 的 “skill-up compare” 段）。

## 13. 凭据相关变化

v0.15.0：

- `internal/credential/credential.go`：`MaskAPIKey` 删除，日志只写 `api_key=present`。
- v0.15.0 CHANGELOG “Fixed” 第 1 条：自定义引擎的本地文件路径/工作目录里出现 API key 时，
  在文件操作前拒绝；返回给调用方的工作区校验错误做脱敏。
- 同段第 7 条：避免日志出现 API key 片段，并脱敏自定义引擎输出路径与错误。

v0.16.0：CHANGELOG “Fixed” 第 3 条为 Codex 的 `wire_api: responses`，不涉及 claude_code。

## 14. 版本差异的源码确认：不影响目标技能的几处

- `--output-dir` 默认值：`internal/cli/run.go:109` 在四个 tag 中都是
  “Default: <skill-name>-workspace alongside the skill directory”。
- `--workspace` 的限制（`none` + `parallelism 1` + benchmark 关闭）在 v0.14.0 的
  cli-reference 第 30 行已经写明，不是 v0.15/v0.16 新增。
- 多轮 `post_condition.on_fail: skip_remaining` 在最后一轮仍判官：v0.15.0 的
  upgrade notes 写明修复（#380）未包含；v0.16.0 的 `internal/evaluator/multiturn.go`
  改为按配置的 `on_fail` 判定（`multiTurnStatus` / `turnOnFail`）。
