# 阶段 1 设计：验证 v0.16.0 运行时事实

## 意图与目标

把阶段 2 改文档时依赖的四条未决事实定论，每条给出命令、输出、日期与版本。

依据：[阶段 1 总表](../plan.md#L20)、[锁定版本与证据范围](../issues/02-lock-version-and-evidence.md)、[judge.output.mode: file 要不要写进 usage-notes](../issues/04-judge-output-mode-in-usage-notes.md)。

2026-12-06 在 `versions/v0.16.0/` 上逐条核对了源码，结果记在
`docs/research/skill-up-version-diff/notes.md` 第 9.5、9.6 节。核对改变了本阶段的范围：
四条里有两条已经拿到静态证据，一条与实测记录矛盾，一条需要认证。

## 不做

- 不改 `plugin/` 下任何文件。本阶段只产出研究记录。
- 不跑完整模型评测（`--iteration 3` 那种），那是阶段 4 的事。
- 不改上游 `skill-up` 源码，不运行 `C:/Study/skill-up` 里的代码或构建工具。
- 不把 `main` 上未发布的行为当 v0.16.0 的行为。
- 不伪造结论。环境不具备就记阻塞原因，不写成「已验证」。

## 四条事实的现状

| # | 事实 | 静态证据现状 | 本阶段怎么办 | 代价 |
|:---|:---|:---|:---|:---|
| 1 | 严格解析与校验的报错文本 | v0.16.0 测试断言了拼错字段名的文本（`line 4: field judgez not found`），没覆盖「字段存在、层级写错」 | 实跑 `validate` | 零 token |
| 2 | 铺夹具是否跳过点文件 | 源码明确不跳过，与 `usage-notes.md` 第 38 行的 v0.12.0 实测记录矛盾 | 实跑 `run` | 零 token |
| 3 | MCP 工具名在 transcript 里的写法 | 官方 `judge-types.md:27,37` 明确陈述，源码两侧一致 | 不跑，按文档写并标未实跑 | 无 |
| 4 | `judge.output.mode: file` 的判官输出形态 | `internal/judge/agent_judge_file.go` 与 `agent_judge.go:932-946` 已确定模板、占位符要求、失败表现与恢复规则 | 不跑，按源码写 | 无 |

## 考虑过的做法

| 做法 | 取舍 |
| --- | --- |
| 第 3 条不跑，按官方文档写并标未实跑（已选） | 要跑就得起 MCP 服务加 Claude Code 实跑，消耗 token。官方参考文档第 37 行写明 Claude Code / Codex / Qoder CLI 把 MCP 工具记成 `mcp__<server>__<tool>`，源码侧 `claude_code.go:1163` 原样取 `name`、`rule_based.go:331` 精确匹配，两边一致。实跑只能复核 Claude Code 自己的行为。`usage-notes.md` 第 59 行有同样「未实跑」的先例。 |
| 第 3 条也实跑 | 代价是本阶段唯一需要 MCP 服务的项，而结论只用来改 `usage-notes.md` 第 79 行一条的措辞。 |
| 第 1 条只跑 `validate`（已选） | 零 token。源码测试只覆盖了拼错字段名（`judgez`），没覆盖 `skills` / `setup_steps` 写在 case 层这种情况，而后者正是 `usage-notes.md` 第 45 行要改的那条。 |
| 第 1 条不跑，直接引用测试断言的文本 | 测试断言的是拼错字段名的文本，层级写错的文本可能不同；`usage-notes.md` 第 45 行说的是层级写错。 |
| 第 2 条用 `engine.custom` 本地脚本（已选） | 零 token。`response_format: text` 时脚本往 stdout 打一行文本即可；`files_exist` 判的是工作区路径，直接回答「点文件有没有铺进去」，不需要模型。 |
| 第 2 条用 `claude_code` 实跑 | 消耗 token，而判据只看工作区里有没有文件，`rule_based` 就够。 |
| 第 2 条不跑，按源码结论改第 38 行 | 源码与一条具体记录的实测矛盾时，静态证据不能单方面推翻实测。实跑零成本，没有理由不跑。 |
| 第 4 条不跑，按源码写（已选） | `internal/judge/agent_judge_file.go` 确定了模板内容与位置、纯 JSON 要求、`agent_judge file output requires a runtime workspace` 报错、每次重试用新临时目录、宿主侧留档 `result-attempt-<N>.json`；`agent_judge.go:932-946` 确定了提示词里的占位符要求与「判官最后一条消息被忽略」；`agent_judge.go:260-263` 确定了判官 agent 报错时的恢复规则。实跑只能复核「模型会不会照做」，那是模型行为，跑一次只代表那一次。 |
| 第 4 条实跑 | 04 号票当时决定实跑，前提是「输出形态没有任何静态依据」。现在源码已确定全部细节，这个前提不成立了。实跑要 `agent_judge` 加认证，消耗 token，换来的是一次模型行为样本。 |

## 已定的做法

### 1. 严格解析与校验的报错文本

在 `.tmp/skill-up-stage1/validate/` 下建几份最小配置，逐份跑 `skill-up validate`，
记录完整报错文本。

| 配置 | 源码里的预期文本 | 源码位置 |
|:---|:---|:---|
| case 层写 `skills` | 未知字段报错（`CaseConfig` 没有这个字段） | `internal/config/schema.go:302-337` |
| case 层写 `setup_steps` | 同上 | 同上 |
| eval 层写未知字段 `judgez` | `field judgez not found` | `internal/config/loader_test.go:1091-1205` |
| `report.formats: [markdown]` | `report.formats[0] must be one of json, junit, html (got "markdown")` | `internal/config/validator.go:463` |
| `judge.output.mode: bogus` | `judge.output.mode must be one of: final_message, file` | `internal/config/validator.go:289` |
| `judge.output` 配在 `rule_based` 上 | `judge.output is only supported when judge.type is agent_judge` | `internal/config/validator.go:286` |
| `judge.type: agent_judge` 缺 `model` | `judge.model is required when judge.type is agent_judge` | `internal/config/validator.go:401` |

后五条的文本在源码里就是字符串常量。跑一遍是为了确认本机二进制输出与源码一致，
包括行号格式（case 文件带 `line N:`，eval.yaml 不带）。

### 2. 点文件夹具上传

`.tmp/skill-up-stage1/dotfile/`，夹具目录 `fixture/` 放四个文件：

- `.claude/rules/x.md`：点目录里的文件
- `pages/.gitkeep`：普通目录里的点文件
- `.dotfile`：根下的点文件
- `normal.txt`：对照，普通文件

`eval.yaml`：

```yaml
schema_version: v1alpha1
environment:
  type: none
engine:
  name: custom
  custom:
    transport: local
    response_format: text
    local:
      command: echo
      args: ["ok"]
cases:
  files: [cases/dotfile.yaml]
```

`cases/dotfile.yaml`：

```yaml
id: dotfile-fixture
title: 夹具里的点文件有没有铺进工作区
input:
  prompt: hi
context:
  repo_fixture: fixture
judge:
  type: rule_based
  success:
    - files_exist:
        - .claude/rules/x.md
        - pages/.gitkeep
        - .dotfile
        - normal.txt
```

`files_exist` 在 `internal/config/schema.go:236` 是 `[]string`，YAML 形状先跑
`skill-up validate` 确认；过不了就按报错改。

跑 `skill-up run`，看四条 `files_exist` 断言各自的结果。三种结果的含义：

- 四条全 PASS：源码结论成立。`usage-notes.md` 第 38 行的 v0.12.0 实测记录与 v0.16.0 不符，
  阶段 2 按「v0.16.0 不跳过点文件」改写。
- 三条点文件 FAIL、`normal.txt` PASS：源码结论不成立。阶段 2 保留第 38 行，只更新版本标注。
- `normal.txt` 也 FAIL：夹具整体没铺进去，是配置问题，先查配置再重跑。

### 3. MCP 工具名在 transcript 里的写法

不跑。阶段 2 按 v0.16.0 官方 `skills/skill-upper/references/judge-types.md:27,37` 写：
`tool_called.name` 用 `mcp__<server>__<tool>`，精确匹配。

`usage-notes.md` 第 79 行现在写的「不是 `mcp__server__tool` 那种写法」在 v0.16.0 是反的，
阶段 2 改写并标注「未实跑，依据官方参考文档与源码一致性」。

### 4. `judge.output.mode: file` 的判官输出形态

不跑。阶段 2 按源码写，下表是源码确定的内容（完整版见
`docs/research/skill-up-version-diff/pages/09-stage1-runtime-evidence.md` 第 4 节）：

| 项 | `final_message`（默认） | `file` |
|:---|:---|:---|
| 结果来源 | 判官最后一条消息 | 判官编辑预建模板文件 |
| 模板位置 | 无 | 判官运行时的 `<workspace>/.skill-up/judge/<临时目录名>/judge-result.json` |
| 模板内容 | 无 | 每条判据一项：`criterion_id` 是稳定 ID，`passed` 为 `null`，`evidence` 与 `failures` 是空数组 |
| Markdown 围栏 | 允许一层 ```json 围栏 | 不接受，必须是纯 JSON，否则报 `judge result file must contain pure JSON` |
| 占位符要求 | 无 | 把每个 `null` 的 `passed` 换成布尔值并填 `evidence` 与 `failures`；没改或只改一部分算无效 |
| 判官最后一条消息 | 就是结果 | 被忽略，可以是散文 |
| 需要 runtime workspace | 不需要 | 需要，否则报 `agent_judge file output requires a runtime workspace` |
| 重试 | 重新要一次回话 | 每次用新的临时目录，防止重试读到第一次的文件 |
| 判官 agent 报错时 | 按 `canRecoverAgentJudgeResult` 判断 | 只要文件里是合法结果就恢复 |
| 宿主侧留档 | 无 | `artifactDir/result-attempt-<N>.json` |

字段事实：只支持 `judge.type: agent_judge`；取值只允许 `final_message` 与 `file`；
默认 `final_message`。v0.15.0 新增，v0.16.0 未改默认值。

`usage-notes.md` 里标注「未实跑，依据源码」。

## 产物

- `.tmp/skill-up-stage1/`：实跑配置与原始输出。任务做完整个删掉。
- `docs/research/skill-up-version-diff/pages/09-stage1-runtime-evidence.md`：实跑记录
  （命令、输出、日期、版本），入库。
- `notes.md` 第 9.5、9.6 节按结果更新。
- `map.md` 的 Not yet specified 三条按结果改写：定论后移到 Decisions so far 或删除。

## 完成判据

- 四条事实各有结论（已证实 / 已推翻 / 环境阻塞）。
- 每条结论有命令、输出、日期与版本。
- `plugin/` 下没有文件被改。
- 环境阻塞的项写明阻塞原因，不写成结论。

## 已定：第 4 条不跑

04 号票原定「实跑一次 `judge.output.mode: file`」。2026-12-06 的源码核对发现
`internal/judge/agent_judge_file.go` 与 `agent_judge.go:932-946` 已经确定了模板内容与位置、
占位符要求、失败表现与恢复规则，实跑只能复核模型行为，跑一次只代表那一次。

用户 2026-12-06 确认改票：04 号票的 Answer 已改为不实跑、按源码写、标注未实跑。
