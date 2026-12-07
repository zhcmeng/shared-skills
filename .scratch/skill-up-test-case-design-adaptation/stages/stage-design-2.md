# 阶段 2 设计：更新 skill-up 参考资料与版本锁定

## 意图与目标

让 `/shared-skills:test-case-design` 的 skill-up 参考资料、版本锁定、测试约束与 `skill-up v0.16.0` 一致。阶段 1 定论的四条事实与顺带确认的四条事实全部落进 `usage-notes.md`，来源规则按 05 号票扩成三类，插件版本号抬到 `1.38.2`。

依据：[阶段 2 总表](../plan.md#L34)、[锁定版本与证据范围](../issues/02-lock-version-and-evidence.md)、[judge.output.mode: file 要不要写进 usage-notes](../issues/04-judge-output-mode-in-usage-notes.md)、[usage-notes.md 的来源规则要不要加「当前支持版本的源码分析」](../issues/05-usage-notes-source-rule.md)、[阶段 1 实跑记录](../../../docs/research/skill-up-version-diff/pages/09-stage1-runtime-evidence.md)。

`plan.md` 阶段 2 一节列的「改哪些文件」是三份（`skill-up/README.md`、`usage-notes.md`、`test_example.py`）。本设计扩到六份：另加维护者文档（05 号票的连带改动）与两处插件版本号（仓库 `CLAUDE.md` 的版本号规则）。

## 不做

- 不重跑 v0.12.0 与 v0.14.0 已有的实测记录（钩子不生效、装技能跳过 `evals/`、`setup_steps` 与夹具的次序、Windows 那几条）。`notes.md` 第 5.5 节标它们「无需修改」，v0.15.0 与 v0.16.0 没改对应实现。
- 不实跑第 43 行的技能安装目录名。用户 2026-12-06 决定：按源码写，版本对得上就信源码。
- 不实跑 MCP 工具名与 `judge.output.mode: file`（阶段 1 已定）。
- 不改 `plugin/rules/skill-up-run-pass-criteria.md`（02 号票定）与 `plugin/skills/test-case-design/SKILL.md`。
- 不把 `main` 上未发布的行为写进文档。
- 不改 `docs/research/`（阶段 1 已完成）与 `.tmp/`（临时产物）。
- 不补 `notes.md` 第 5.5 节提到的「`--workspace` 还要求 benchmark 关闭」。那是 v0.14.0 官方文档里就有的补充，不是版本变化；`usage-notes.md` 第 72 行写的是 `skill-up run --help` 上的原话，没错。

## 考虑过的做法

| 做法 | 取舍 |
|:---|:---|
| 逐条原地改写，保留现有结构（已选） | 每条改动都对得上来源；测试的 `USAGE_FACTS` 记号不会误伤；v0.12.0 与 v0.14.0 的实测记录原样留着 |
| 整份重写 `usage-notes.md` | 要把二十多条 v0.12.0 与 v0.14.0 的实测记录一并重核才敢动，阶段 2 没打算跑那些；重写后旧记录丢了也没人知道 |
| 新增五条另起一节「v0.16.0 新增」 | 五条分别与第五节、第七节的相邻条目讲同一件事，另起一节会让「同一件事写两处」 |

## 本次设计中新查出的一处冲突

阶段 1 的源码核对没有覆盖 `usage-notes.md` 第 84 行。原文写「**判官那次回话要能直接当 JSON 读，包在代码围栏里不算**」，v0.16.0 源码里这一句是反的：

| 回话形态 | v0.16.0 的结果 |
|:---|:---|
| 纯 JSON 对象 | 接受 |
| 一层完整的 ```` ```json ```` 围栏包着的 JSON 对象（标签大小写不敏感；字符串值里含 ``` 不影响） | **接受** |
| 不以 ``` 开头，又不是纯 JSON（前面带散文、纯散文） | 拒绝：`invalid JSON response: ...` |
| 完整对象后面带散文 | 拒绝：`agent_judge response has trailing content: ...` |
| 后面多跟一个 JSON 值 | 拒绝：`agent_judge response contains multiple JSON values` |
| 以 ``` 开头但第一行不是 `json`（如 ```` ```text ````） | 拒绝：`agent_judge response must be JSON or a single JSON code fence` |
| 围栏没闭合 | 拒绝：`agent_judge JSON code fence is not closed` |
| 两层围栏 | 拒绝：`invalid JSON response: ...`（内层残留的 ``` 让 JSON 解析失败） |
| 未知字段、重复字段、字段名大小写变体 | 拒绝：`invalid JSON response: ...` |

判官提示词本身也告诉判官可以包一层围栏。v0.16.0 的重试仍是一次，但重试带纠正提示（把第一次的校验错误告诉判官让它改），两次原始回话都留档（`raw-response-attempt-1.txt`、`raw-response-attempt-2.txt`，重试的产物在 `retry/` 子目录下）。

来源：v0.16.0 源码 `internal/judge/agent_judge.go`（`decodeAgentJudgeResponse`、`agentJudgeJSONCandidate`、`appendStrictOutputRules`、重试那一段）。未实跑。

**审阅修正（2026-12-06）**：这张表第一版把「围栏前后有散文」那行的报错写成 `agent_judge response must be JSON or a single JSON code fence`，错了。那句只在回话以 ``` 开头、第一行却不是 `json` 时出现；以 `result:` 这类散文开头的回话不以 ``` 开头，会原样进入 JSON 解析，报的是 `invalid JSON response: ...`。上表已按源码改正。

## 已定的做法

### 1. 版本锁定

| 文件 | 现在 | 改成 |
|:---|:---|:---|
| `usage-notes.md` 第 5 行 | `skill-up v0.14.0（2026-10-20）` | `skill-up v0.16.0（2026-11-17）` |
| `skill-up/README.md` 第 12 行 | `锁定版本：v0.14.0（2026-10-20）` | `锁定版本：v0.16.0（2026-11-17）` |
| `tests/test-case-design/test_example.py` 第 69 行 | `VENDOR_PIN = "v0.14.0"` | `VENDOR_PIN = "v0.16.0"` |
| `docs/maintainers/test-case-design.md` 3.4 节 | 「两处一起改」 | 补第三处：测试里的 `VENDOR_PIN` |

日期来源：`notes.md` 第 1 节的 tag 表（`git for-each-ref`）。

**版本行改后，正文里的旧版本实测记录怎么办**：每条句末标的日期与版本是那一条自己的实测记录，按来源规则第二类必须保留。版本行下方补一句，说明正文各条句末标的是那一条自己的实测版本，不是本文的锁定版本——否则读者会把「2026-10-02 实测，skill-up v0.12.0」误读成「本文对着 v0.12.0」。这一句我决定保留：它不改变任何结论，只是防止误读。

### 2. 来源规则（05 号票）

`usage-notes.md` 第 7 行改成三类，措辞草稿：

> 下面每一条的来源有三类：`/skill-upper` 的 `references/`（写文件名与小节名）、`skill-up` 命令的实跑输出（句末标日期与版本）、当前支持版本的源码分析（写文件名，不写行号）。不引非支持版本的源码，不引公网文档站，也不引 GitHub 上的变更记录与发布页。

维护者文档同步三处：

- 第 42 行：「来源只有两类」改成三类。
- 3.1 节：补源码类条目的标注体例，体例是「（v0.16.0 源码 `internal/judge/agent_judge_file.go`）」。
- 3.2 节第 58 行：「不读上游源码」改成「不读非支持版本的源码」，来源补第三类。

### 3. `usage-notes.md` 逐条改写

| 行 | 现在写的 | 改成 | 来源 |
|:---|:---|:---|:---|
| 5 | v0.14.0（2026-10-20） | v0.16.0（2026-11-17） | tag 日期 |
| 7 | 来源两类，不引源码 | 来源三类，不引非支持版本的源码 | 05 号票 |
| 38 | 铺夹具跳过点文件 | v0.16.0 的 `type: none` **不跳过**：`.claude/rules/x.md`、`pages/.gitkeep`、`.dotfile` 四个文件全部进了工作区，三遍全 PASS，反向对照能判出 FAIL。`docker` 与 `opensandbox` 两档未验证，要保险仍可走 `context.files` 逐条写 | 2026-12-06 实跑 |
| 43 | 技能装到 `.claude/skills/<技能名>/` | 目录名优先用 `SKILL.md` frontmatter 的 `name`，不是合法目录名才退回源目录名；两个技能同目录会被拒绝 | v0.16.0 源码 `internal/runtime/runtime.go`（未实跑） |
| 45 | 配错位置不会有提示，多出来的字段默默丢掉 | 加载期直接失败：`yaml: unmarshal errors:` 加 `line N: field skills not found in type config.CaseConfig` | 2026-12-06 实跑 |
| 79 | MCP 工具名写 `server::tool`，不是 `mcp__server__tool` | `tool_called.name` 写 `mcp__<server>__<tool>`，精确匹配；`mcp__<server>__` 前缀由 Claude Code 加 | 官方 `judge-types.md` 加 v0.16.0 源码 `internal/judge/rule_based.go`、`internal/agent/claude_code.go`（未实跑） |
| 82 | `pass_threshold` 不写时的默认值没试过 | 不写时取 0.7 | v0.16.0 源码 `internal/judge/agent_judge.go` |
| 83 | 报告格式要显式列 | 只接受 `json`、`junit`、`html`，其他值校验期报错：`report.formats[0] must be one of json, junit, html (got "markdown")` | 2026-12-06 实跑 |
| 84 | 包在代码围栏里不算 | 按上面「本次设计中新查出的一处冲突」的表改写；再并入 `judge.output.mode: file` 作为第二种方式 | v0.16.0 源码 `internal/judge/agent_judge.go`、`internal/judge/agent_judge_file.go`（未实跑） |
| 95 | `setup_steps` 是批次级，用例层没有这个字段 | 字段事实不变；补一句：写在用例层现在加载期报错，`yaml: unmarshal errors:` 加 `line N: field setup_steps not found in type config.CaseConfig` | 2026-12-06 实跑 |

**测试记号的约束**：第 45 行改写必须保留「一条用例一层没有这个字段」这半句——`tests/test-case-design/test_example.py` 第 416-418 行的 `USAGE_FACTS` 断言第三节里有这个记号。其余记号（一节的「没有传额外参数的口子」「不进当轮消息」、二节的「逐字节写」「git 不存权限位」、六节的「夹具里就不许放同名的」、七节的「最多 10 层」与 `role must be "user"`）都不在要改的行上。

**第 38 行的收尾建议**：原文那句「要让它们进去，只能走用例配置的 `context.files` 逐条写」在 v0.16.0 不再是必须——点文件本来就铺得进去。改成「`docker` 与 `opensandbox` 两档未验证，要保险仍可走 `context.files` 逐条写」。

### 4. 新增五条

用户 2026-12-06 决定五条全加。

| 条目 | 放哪一节 | 写什么 | 来源 |
|:---|:---|:---|:---|
| 退出码只有 0 和 1 | 第五节 | 全 PASS 是 0；FAIL 是 1 并打 `Error: one or more cases failed`；ERROR 是 1 并打 `Error: one or more cases errored`；1 分不出 FAIL 与 ERROR，要看汇总行或 `result.json` | FAIL 的退出码与 `Error:` 行是 2026-12-06 实跑；ERROR 那行是 v0.16.0 源码 `internal/cli/run.go` |
| `repo_fixture` 的基准是 eval root | 第七节 | `cases.files`、`skills[].path`、`context.repo_fixture` 都相对 eval root 解析，eval root 是从 `eval.yaml` 所在目录向上找 `SKILL.md`（10 层内）找到的那个目录 | 2026-12-06 实跑 |
| mock MCP 只支持 stdio | 第五节 | 不接受 `endpoint`、`command`、`args` 与非 stdio 的 `transport`；内置 `filesystem` 一个 mock 服务（`list_directory`、`read_file`、`write_file`） | v0.16.0 源码 `internal/mcp/mock_server.go` |
| `--cleanup-sessions` 与 `environment.cleanup_sessions` | 第五节，挨着 `--no-delete` 那条 | 默认关；`--no-delete` 优先；外部工作区不删 | v0.16.0 源码 `internal/config/schema.go`、`internal/cli/run.go` |
| mocked MCP 的 `tools` map 与响应参数模板 | 第五节，挨着 MCP 工具名那条 | `tools` 的 `response`、`description`、`input_schema`；旧 `tool_responses` 仍可用；响应里写 `{{ params.<路径> }}` 或 `{{ params.<路径> \| default: 'x' }}` 会替换成这次调用的参数；同一工具不能同时写在 `tools` 与 `tool_responses`；未知字段直接报错并列出支持字段 | v0.16.0 源码 `internal/mcp/mock_server.go` |

第 79 行原来那条「没有可用的 MCP 服务可跑，标待确认」的限制被 mocked MCP 放开，第 79 行改写时一并处理。

### 5. 维护者文档的核验索引

3.3 节的表加阶段 1 与阶段 2 的新条目，源码类条目的「核验方式」写文件与行号：

| 条目 | 核验方式 | 上次核验 |
|:---|:---|:---|
| 严格解析的报错文本（加载期与校验期） | 七份最小配置各跑 `skill-up validate`，看完整报错 | 2026-12-06（v0.16.0） |
| 铺夹具是否跳过点文件 | `type: none` 加 `engine.custom` 本地脚本加 `rule_based` 的 `files_exist`，跑三遍并做反向对照 | 2026-12-06（v0.16.0） |
| 用例级 `skills` 与 `setup_steps` 现在加载期报错 | 在用例里写这两个字段跑 `skill-up validate`，看驳回 | 2026-12-06（v0.16.0） |
| 技能安装目录名用 frontmatter `name` | v0.16.0 源码 `internal/runtime/runtime.go:238-247`（未实跑） | 2026-12-06（v0.16.0） |
| `pass_threshold` 默认 0.7 | v0.16.0 源码 `internal/judge/agent_judge.go:24-25` | 2026-12-06（v0.16.0） |
| 判官回话接受一层 ```` ```json ```` 围栏 | v0.16.0 源码 `internal/judge/agent_judge.go:636-651,753-769,943`（未实跑） | 2026-12-06（v0.16.0） |
| `judge.output.mode: file` | v0.16.0 源码 `internal/judge/agent_judge_file.go`、`internal/judge/agent_judge.go:932-946`（未实跑） | 2026-12-06（v0.16.0） |
| MCP 工具名 `mcp__<server>__<tool>` | 官方 `judge-types.md:27,37` 加 v0.16.0 源码 `internal/judge/rule_based.go:324-331`、`internal/agent/claude_code.go:1163`（未实跑） | 2026-12-06（v0.16.0） |
| 退出码 0 与 1 | 实跑 FAIL 与全 PASS 各一次，看退出码与 `Error:` 那行；ERROR 那行看源码 | 2026-12-06（v0.16.0） |
| `repo_fixture` 基准是 eval root | 把 `SKILL.md` 放在不同层跑 `skill-up validate`，看 `cases.files` 解析到哪 | 2026-12-06（v0.16.0） |
| mock MCP 只支持 stdio | v0.16.0 源码 `internal/mcp/mock_server.go` 的 `buildMockedRuntimeServerConfig` | 2026-12-06（v0.16.0） |
| `--cleanup-sessions` | v0.16.0 源码 `internal/config/schema.go:42-46`、`internal/cli/run.go:125,425-431` | 2026-12-06（v0.16.0） |
| mocked MCP 的 `tools` 与响应模板 | v0.16.0 源码 `internal/mcp/mock_server.go` 的 `mockedToolDefinitions` | 2026-12-06（v0.16.0） |

表下那句「其余已有实测条目保留原来的核验方式与日期，来源改成一句话，不写源码位置」要改：源码类条目写文件与行号，实测类条目仍写日期与版本。

原有的「用例级 `skills` 被静默忽略」那一行要改名并改核验方式——v0.16.0 现在报错。

### 6. 插件版本号

`plugin/.claude-plugin/plugin.json` 第 4 行与 `.claude-plugin/marketplace.json` 第 9 行：`1.38.1` 改成 `1.38.2`。改了 `plugin/` 下的内容，按仓库 `CLAUDE.md` 的规则抬最后那位。

## 产物

- 本文件。
- 六份改动的文件：`usage-notes.md`、`skill-up/README.md`、`tests/test-case-design/test_example.py`、`docs/maintainers/test-case-design.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`。
- `plan.md` 阶段 2 一节的「改哪些文件」补上维护者文档与两处版本号。

## 完成判据

- `usage-notes.md` 里不再有把 v0.14.0 行为当当前行为的说法。
- 三处版本锁定一致：`usage-notes.md`、`skill-up/README.md`、`test_example.py` 的 `VENDOR_PIN`。
- 每条改动的来源在正文或核验索引里查得到；未实跑的都标了「未实跑」。
- `bash tests/run.sh test-case-design` 通过。
- `bash checks/verify.sh test-case-design` 通过。
- 插件版本两处一致且是 `1.38.2`。

## 留给实施者的

- 每条的具体措辞，只要保留上面列的记号与事实。
- 新增五条在第五节、第七节里的先后次序。

这两项不影响结果，实施者自行决定。
