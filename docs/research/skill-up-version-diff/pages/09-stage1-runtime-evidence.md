# 阶段 1 实跑记录：skill-up v0.16.0 运行时事实

实跑日期 2026-12-06。本机 `skill-up version 0.16.0`（`/c/users/gamez/.local/bin/skill-up`），
Windows 11，Git Bash。

实跑配置与原始输出在 `.tmp/skill-up-stage1/`，任务做完删除；本文件是入库的记录。

对照的源码版本是 `.tmp/research/skill-up-version-diff/versions/v0.16.0/`，
不是 `C:/Study/skill-up`（那是 `main`，比 v0.16.0 多 26 个提交）。

## 0. 本次实跑回答了什么

| # | 事实 | 结论 | 依据 |
|:---|:---|:---|:---|
| 1 | 严格解析与校验的报错文本 | 已证实，七份配置全部按源码预期报错 | 下面第 1 节 |
| 2 | 铺夹具是否跳过点文件 | **已推翻** `usage-notes.md` 第 38 行：v0.16.0 不跳过点文件 | 下面第 2 节 |
| 3 | MCP 工具名在 transcript 里的写法 | 未实跑，按官方参考文档与源码一致性定 | 下面第 3 节 |
| 4 | `judge.output.mode: file` 的判官输出形态 | 未实跑，源码已确定模板、占位符、失败表现与恢复规则 | 下面第 4 节 |

## 1. 严格解析与校验的报错文本

七份最小配置，逐份跑 `skill-up validate eval.yaml`。基线配置（无错误）先跑通：
`✓ eval.yaml is valid (loaded 1 case(s))`，退出码 0。

### 1.1 加载期错误（YAML 解析）

三份报 `yaml: unmarshal errors:`，带行号与 Go 类型名，退出码 1。

| 配置 | 完整输出 |
|:---|:---|
| case 层写 `skills` | `Error: failed to load config: failed to parse case file cases/01-case-skills.yaml: yaml: unmarshal errors:`<br>`  line 5: field skills not found in type config.CaseConfig` |
| case 层写 `setup_steps` | `Error: failed to load config: failed to parse case file cases/02-case-setup-steps.yaml: yaml: unmarshal errors:`<br>`  line 5: field setup_steps not found in type config.CaseConfig` |
| eval 层写未知字段 `judgez` | `Error: failed to load config: failed to parse eval.yaml: yaml: unmarshal errors:`<br>`  line 24: field judgez not found in type config.EvalConfig` |

`usage-notes.md` 第 45 行写的是「配错位置不会有提示……多出来的字段是默默丢掉的」，
v0.16.0 的实际行为是加载期直接失败。

eval 层的报错也带行号（`line 24`），比 `internal/config/loader_test.go:1091-1205`
断言的 `field judgez not found` 更完整——测试只断言了子串。

### 1.2 校验期错误

四份报 `validation failed: validation errors:` 后跟列表项，退出码 1。
文本与源码里的字符串常量逐字一致。

| 配置 | 完整输出 | 源码位置 |
|:---|:---|:---|
| `report.formats: [markdown]` | `Error: validation failed: validation errors:`<br>`  - report.formats[0] must be one of json, junit, html (got "markdown")` | `internal/config/validator.go:463` |
| `judge.output.mode: bogus` | `Error: validation failed: validation errors:`<br>`  - judge.output.mode must be one of: final_message, file` | `internal/config/validator.go:289` |
| `judge.output` 配在 `rule_based` 上 | `Error: validation failed: validation errors:`<br>`  - judge.output is only supported when judge.type is agent_judge` | `internal/config/validator.go:286` |
| `judge.type: agent_judge` 缺 `model` | `Error: validation failed: case ok: validation errors:`<br>`  - judge.model is required when judge.type is agent_judge` | `internal/config/validator.go:401` |

最后一条带 case id（`case ok:`），前三条是 eval 层的。

## 2. 铺夹具是否跳过点文件

### 2.1 主配置

`.tmp/skill-up-stage1/dotfile/`：夹具目录 `fixture/` 放四个文件——
`.claude/rules/x.md`（点目录里的文件）、`pages/.gitkeep`（普通目录里的点文件）、
`.dotfile`（根下的点文件）、`normal.txt`（对照）。

`environment.type: none`；`engine.name: custom` 加 `transport: local`、
`response_format: text`、`local.command: echo`、`local.args: ["ok"]`
（`buildLocalExec` 把 command 与 args 各自 shell-quote 后拼成一条字符串交给 `rt.Exec`，
过宿主 shell）；判官 `type: rule_based`，`success` 一条 `files_exist` 列四个路径。

`skill-up run eval.yaml --iteration 3` 输出：

```
✅ [1/1] dotfile-fixture: PASS (100.0%)
...
INFO Iteration stability summary:
   dotfile-fixture: 3 trials, 3 PASS

📋 Results: 3 passed, 0 failed, 0 errors
```

退出码 0。三遍全 PASS。

`iteration-1/dotfile-fixture/with_skill/grading.json`：

```json
{
  "expectations": [
    {
      "text": "files_exist: [.claude/rules/x.md pages/.gitkeep .dotfile normal.txt]",
      "passed": true,
      "evidence": "all required files exist"
    }
  ],
  "summary": { "passed": 1, "failed": 0, "total": 1, "pass_rate": 1 }
}
```

### 2.2 对照实验

主配置的 PASS 要排除「判据恒为 PASS」才成立。`internal/judge/judge.go:247-286` 的
`NewResult` 在一条断言都没有时 `pass_rate` 取 1.0，所以必须看断言明细（上面已看到
`evidence: "all required files exist"`），再做一次反向对照。

`.tmp/skill-up-stage1/dotfile-control/`：夹具只放 `normal.txt`，判据要求
`normal.txt` 与 `.dotfile` 两个文件。

```
❌ [1/1] dotfile-control: FAIL (0.0%)
📋 Results: 0 passed, 1 failed, 0 errors
Error: one or more cases failed
```

退出码 1。`grading.json`：

```json
{
  "expectations": [
    {
      "text": "files_exist: .dotfile",
      "passed": false,
      "evidence": "expected file \".dotfile\" does not exist"
    }
  ],
  "summary": { "passed": 0, "failed": 1, "total": 1, "pass_rate": 0 }
}
```

### 2.3 结论

**v0.16.0（`environment.type: none`）铺夹具不跳过点文件。** 四个文件全部进了工作区，
判据能判出 FAIL，所以主配置的 PASS 是真实的。

`usage-notes.md` 第 38 行写的是「铺夹具会跳过名字以 `.` 开头的文件与目录。夹具里的
`.claude/rules/` 连同同一批的 `pages/.gitkeep` 一起被跳过，一份都没铺进工作区
（2026-10-02 实测，skill-up v0.12.0）」。这条在 v0.16.0 不成立。

源码侧一致：v0.12.0、v0.13.0、v0.16.0 三个版本的 `NoneRuntime.UploadDir` 逐字相同，
`filepath.Walk` 全量复制，没有按名字前缀的跳过；`repoFixtureUploader.Upload` 直接调
`rt.UploadDir(ctx, fixtureSource, ".")`。v0.12.0 的实测记录为什么与源码不符，本次没有查
（可能当时不是 `type: none`，或记录有误）。

未验证：`docker` 与 `opensandbox` 两档。`DockerRuntime.UploadDir` 交给
`docker cp <src>/. <ctr>:<dst>`，行为由 Docker 决定；`OpenSandboxRuntime` 的
`collectUploadItems` 只跳过源目录自身。本仓库的评测用 `type: none`。

## 3. MCP 工具名在 transcript 里的写法

未实跑。依据两条：

- v0.16.0 官方 `skills/skill-upper/references/judge-types.md:27` 示例是
  `name: "mcp__github__create_pull_request"`，第 37 行写明 `tool_called` 精确匹配、
  Claude Code / Codex / Qoder CLI 把 MCP 工具记成 `mcp__<server>__<tool>`。
  v0.14.0 同一文件第 27 行是 `github::create_pull_request`，没有第 37 行那句。
- 源码两侧一致：`internal/agent/claude_code.go:1163` 把 `tool_use` 的 `name` 原样放进
  `ToolCallInfo.Name`，`internal/judge/rule_based.go:331` 是 `msg.ToolCall.Name != rule.Name`
  精确匹配；`internal/mcp/mock_server.go` 的 `describeTool` 原样返回 fixture 键名，
  `mcp__<server>__` 前缀由 Claude Code 加。

`usage-notes.md` 第 79 行写的「不是 `mcp__server__tool` 那种写法」在 v0.16.0 是反的。

## 4. `judge.output.mode: file` 的判官输出形态

未实跑。`internal/judge/agent_judge_file.go` 与 `internal/judge/agent_judge.go:932-946`
已经确定了全部细节：

| 项 | `final_message`（默认） | `file` |
|:---|:---|:---|
| 结果来源 | 判官最后一条消息 | 判官编辑预建模板文件 |
| 模板位置 | 无 | 判官运行时的 `<workspace>/.skill-up/judge/<临时目录名>/judge-result.json` |
| 模板内容 | 无 | 每条判据一项：`criterion_id` 是稳定 ID，`passed` 为 `null`，`evidence` 与 `failures` 是空数组 |
| Markdown 围栏 | 允许一层 ```json 围栏 | **不接受**，必须是纯 JSON，否则报 `judge result file must contain pure JSON` |
| 占位符要求 | 无 | 提示词要求把每个 `null` 的 `passed` 换成布尔值并填 `evidence` 与 `failures`；没改或只改一部分算无效 |
| 判官最后一条消息 | 就是结果 | 被忽略，可以是散文 |
| 需要 runtime workspace | 不需要 | 需要，否则报 `agent_judge file output requires a runtime workspace` |
| 重试 | 重新要一次回话 | 每次用新的临时目录，防止重试读到第一次的文件 |
| 判官 agent 报错时 | 按 `canRecoverAgentJudgeResult` 判断 | 只要文件里是合法结果就恢复（`validResult && sessionResult != nil && !Canceled && !ErrRequestedModelUnavailable`） |
| 宿主侧留档 | 无 | `artifactDir/result-attempt-<N>.json` |

字段事实（`internal/config/schema.go:176` 起、`internal/config/validator.go:286,289`）：
只支持 `judge.type: agent_judge`；取值只允许 `final_message` 与 `file`；默认 `final_message`。
v0.15.0 新增，v0.16.0 未改默认值。

实跑只能复核「模型会不会照做」，那是模型行为，跑一次只代表那一次。

## 5. 顺带确认的事实

这四条是实跑过程中撞到的，`usage-notes.md` 都没写。

- **相对路径的基准是 eval root，不是 `eval.yaml` 所在目录。** skill-up 从 `eval.yaml`
  所在目录向上找 `SKILL.md`（10 层内），找到的那个目录是 eval root；
  `cases.files`、`skills[].path`、`context.repo_fixture` 都相对它解析。
  找不到时打警告并退回 `eval.yaml` 所在目录的父目录：
  `level=WARNING msg="SKILL.md not found within 10 levels above <目录>; falling back to <父目录>"`。
  实跑第一次就撞上了：基线配置放在 `base/` 下、`cases/ok.yaml` 也在 `base/` 下，
  报的是 `open ...\validate\cases\ok.yaml: The system cannot find the path specified`。
- **`repo_fixture` 的基准是 `loader.SkillDir()`**（`internal/evaluator/evaluator.go:1385`），
  也就是 eval root。
- **报告目录默认在技能目录旁边，不在技能目录里。** `dotfile/` 的评测输出落在
  `dotfile-workspace/iteration-N`（`dotfile/` 的父目录下），目录名是 `<技能名>-workspace`。
- **汇总行格式**：全 PASS 时是 `dotfile-fixture: 3 trials, 3 PASS`，没有后缀；
  有 FAIL 时带 `-> flaky`（`internal/runner/workspace_options_test.go:239` 的断言是
  `case_a: 3 trials, 2 PASS, 1 FAIL -> flaky`）。
- **退出码**：全 PASS 是 0；FAIL 是 1 并打 `Error: one or more cases failed`；
  ERROR 是 1 并打 `Error: one or more cases errored`（`internal/cli/run.go:366-390`）。
  1 分不出 FAIL 和 ERROR。
