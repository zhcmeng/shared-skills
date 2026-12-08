# 阶段 2 实施计划：更新 skill-up 参考资料与版本锁定

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让 `/shared-skills:test-case-design` 的 skill-up 参考资料、版本锁定、测试约束与 `skill-up v0.16.0` 一致。

**Architecture:** 纯文档与一处常量改动，不动代码逻辑。八处条目原地改写，五条新条目插进相邻位置，三处版本锁定同步，维护者文档的来源规则与核验索引同步，插件版本号抬最后那位。

**Tech Stack:** Markdown、Python（只改一个字符串常量）、JSON。

**Spec:** [阶段 2 设计](stage-design-2.md)（2026-12-06 写，2026-12-07 用户批准）。

## Global Constraints

- 目标版本是 `skill-up v0.16.0`，发布日期 `2026-11-17`。
- 插件版本从 `1.38.1` 抬到 `1.38.2`（改了 `plugin/` 下的内容，抬最后那位）。
- 不改 `plugin/rules/skill-up-run-pass-criteria.md`，不改 `plugin/skills/test-case-design/SKILL.md`。
- 不把 `main` 上未发布的行为写进文档。
- 正文来源三类：`/skill-upper` 的 `references/`（写文件名与小节名）、实跑（句末标日期与版本）、当前支持版本的源码分析（**写文件名，不写行号**）。行号只写进 `docs/maintainers/test-case-design.md` 的 3.3 核验索引。
- 未实跑的条目在正文里标「未实跑」。
- 正文不用 emoji 这类非 BMP 字符（仓库规则）。
- 源码与实跑记录在 `docs/research/skill-up-version-diff/`；上游源码静态副本在 `.tmp/research/skill-up-version-diff/versions/v0.16.0/`，**不要用 `C:/Study/skill-up`**（那是 `main`）。
- **本次不提交**：改动留在工作区，提交由用户决定。`.scratch/` 与 `docs/research/` 下的既有未提交改动不动。

## Review Focus

这五条是设计隐含、而任务自带的测试查不到或查不全的，实施时按各任务里标的那一步盯住：

1. **第 45 行改写时删掉记号「一条用例一层没有这个字段」**——`tests/test-case-design/test_example.py` 第 416-418 行的 `USAGE_FACTS` 断言第三节里有它。删掉则 Task 3 的验证步会失败。
2. **改条目时把句末的实测日期与版本一起改掉**——每条句末的「（2026-10-02 实测，skill-up v0.12.0）」这类标注是那一条自己的实测记录，不是本文的锁定版本，必须原样留着。Task 3 与 Task 4 结束时用 `git diff` 核。
3. **靠行号定位，前面任务改完行号漂了**——本计划每一步都给锚点文本（现有原文的开头几个字），定位以锚点为准，行号只作参考。
4. **插件版本两处不一致**——`checks/verify.d/70-version-consistency.sh` 比对 `plugin.json` 与 `marketplace.json`，不一致判失败。Task 6 的手工核验是多余的（写计划时这个模块还没加）。
5. **维护者文档不被任何测试覆盖**——`docs/maintainers/` 不在 `plugin/` 下，改错了不会报错。Task 5 改完要读一遍。

---

### Task 1: 三处版本锁定与维护者文档 3.4 节

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`（第 5 行）
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/README.md`（第 12 行）
- Modify: `tests/test-case-design/test_example.py`（第 69 行）
- Modify: `docs/maintainers/test-case-design.md`（3.4 节）

**Interfaces:**
- Consumes: 无
- Produces: 三处版本锁定一致为 `v0.16.0`；后面任务的验证步都跑 `bash tests/run.sh test-case-design`，它查 `README.md` 里含 `VENDOR_PIN`。

- [ ] **Step 1: 改 `usage-notes.md` 的版本行**

锚点是第 5 行开头 `**对着的版本：skill-up v0.14.0（2026-10-20）**`。整行改成：

```markdown
**对着的版本：skill-up v0.16.0（2026-11-17）**
```

- [ ] **Step 2: 在版本行下方补一句说明**

紧跟第 5 行之后、第 7 行之前插一段（设计文档「版本锁定」一节定的）：

```markdown
正文每条句末标的日期与版本是那一条自己的实测记录，不是本文的锁定版本。
```

- [ ] **Step 3: 改 `skill-up/README.md` 的锁定版本**

锚点是第 12 行里的 `**锁定版本：`v0.14.0`（2026-10-20）。**`。只把版本号与日期改成：

```markdown
**锁定版本：`v0.16.0`（2026-11-17）。**
```

- [ ] **Step 4: 改 `test_example.py` 的 `VENDOR_PIN`**

锚点是第 69 行 `VENDOR_PIN = "v0.14.0"`。改成：

```python
VENDOR_PIN = "v0.16.0"
```

- [ ] **Step 5: 改维护者文档 3.4 节**

锚点是 3.4 节那句「`usage-notes.md` 顶部的版本行与 `skill-up/README.md` 里的锁定版本一起改，两处必须一致」。在它后面补一句，点明第三处：

```markdown
`tests/test-case-design/test_example.py` 里的 `VENDOR_PIN` 是第三处，三处一起改。
```

- [ ] **Step 6: 跑测试验证**

Run: `bash tests/run.sh test-case-design`

Expected: 输出末尾是 `全部通过`。若报「那目录的 README.md 里没钉住对着的版本（v0.16.0）」，说明 Step 3 或 Step 4 有一处没改到。

---

### Task 2: 来源规则从两类改三类

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`（第 7 行）
- Modify: `docs/maintainers/test-case-design.md`（第 42 行、3.1 节、3.2 节第 58 行）

**Interfaces:**
- Consumes: Task 1 的版本锁定
- Produces: 正文与维护者文档的来源规则都是三类；后面 Task 3、Task 4 改写条目时按这套规则标来源。

- [ ] **Step 1: 改 `usage-notes.md` 第 7 行**

锚点是第 7 行整句「下面每一条要么来自 `/skill-upper` 的 `references/`（写文件名与小节名），要么来自 `skill-up` 命令的实跑输出（句末标日期与版本）。不引源码，不引公网文档站，也不引 GitHub 上的变更记录与发布页。」。整行换成：

```markdown
下面每一条的来源有三类：`/skill-upper` 的 `references/`（写文件名与小节名）、`skill-up` 命令的实跑输出（句末标日期与版本）、当前支持版本的源码分析（写文件名，不写行号）。不引非支持版本的源码，不引公网文档站，也不引 GitHub 上的变更记录与发布页。
```

- [ ] **Step 2: 改维护者文档第 42 行**

锚点是「来源只有两类：`~/.claude/skills/skill-upper/references/*.md`（写文件名与小节名）与 CLI 实跑（写日期与版本）。」。整句换成：

```markdown
来源有三类：`~/.claude/skills/skill-upper/references/*.md`（写文件名与小节名）、CLI 实跑（写日期与版本）、当前支持版本的源码分析（正文写文件名，行号记在 3.3 的核验索引里）。
```

- [ ] **Step 3: 改维护者文档 3.1 节的标注体例**

锚点是 3.1 节列表里那句「**句末标实测日期与版本**，体例：`（YYYY-MM-DD 实测，skill-up vX.Y.Z）`。」。在它后面补一条：

```markdown
- **源码分析出来的条目标版本与文件名**，体例：`（v0.16.0 源码 `internal/judge/agent_judge_file.go`，未实跑）`。行号不写正文，记在 3.3 的核验索引里。
```

- [ ] **Step 4: 改维护者文档 3.2 节第 58 行**

锚点是「2. 按 3.3 的核验索引逐条重核。来源只用 `/skill-upper` 的 `references/` 与 CLI 实跑；不读上游源码，不翻公网文档站与 GitHub 的 CHANGELOG、release。」。整句换成：

```markdown
2. 按 3.3 的核验索引逐条重核。来源用 `/skill-upper` 的 `references/`、CLI 实跑与当前支持版本的源码；不读非支持版本（比如未发布的 `main`）的源码，不翻公网文档站与 GitHub 的 CHANGELOG、release。
```

- [ ] **Step 5: 跑测试验证**

Run: `bash tests/run.sh test-case-design`

Expected: 输出末尾是 `全部通过`。

---

### Task 3: `usage-notes.md` 八处条目改写

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`（第 38、43、45、79、82、83、84、95 行）

**Interfaces:**
- Consumes: Task 2 的三类来源规则
- Produces: 八处条目按 v0.16.0 改写；`USAGE_FACTS` 的记号全部保留。

每一步的锚点文本是现有原文的开头，定位以锚点为准。八处改写的目标内容见设计文档「3. `usage-notes.md` 逐条改写」那张表；第 84 行的目标内容见设计文档「本次设计中新查出的一处冲突」那张表。

- [ ] **Step 1: 改第 38 行（铺夹具与点文件）**

锚点：`**铺夹具会跳过名字以 `.` 开头的文件与目录。**`。整条改写，要点：

- 改成 v0.16.0 的 `type: none` **不跳过**：`.claude/rules/x.md`、`pages/.gitkeep`、`.dotfile`、`normal.txt` 四个文件全部进了工作区，三遍全 PASS，反向对照能判出 FAIL。
- 句末标 `（2026-12-06 实测，skill-up v0.16.0）`。
- 原文那句「要让它们进去，只能走用例配置的 `context.files` 逐条写」改成：`docker` 与 `opensandbox` 两档未验证，要保险仍可走 `context.files` 逐条写。

- [ ] **Step 2: 改第 43 行（技能安装目录名）**

锚点：`- 技能装到工作区的 `.claude/skills/<技能名>/` 下`。在「技能名」处补清：v0.16.0 起目录名优先用 `SKILL.md` frontmatter 的 `name`，不是合法目录名才退回源目录名；两个技能同目录会被拒绝。句末标 `（v0.16.0 源码 `internal/runtime/runtime.go`，未实跑）`。

- [ ] **Step 3: 改第 45 行（用例层写 `skills`）**

锚点：`- **`skills` 只能配在 `eval.yaml` 那一层，一条用例一层没有这个字段**`。**保留「一条用例一层没有这个字段」这半句**（`USAGE_FACTS` 断言它）。把后面那句「**配错位置不会有提示**：在用例那一层也写一段 `skills`，`validate` 照样报 valid……多出来的字段是默默丢掉的」改成：现在加载期直接失败，报 `yaml: unmarshal errors:` 加 `line N: field skills not found in type config.CaseConfig`（2026-12-06 实测，skill-up v0.16.0）。

- [ ] **Step 4: 改第 79 行（MCP 工具名）**

锚点：`- **MCP 工具名写 `server::tool`。**`。整条改写，要点：

- `tool_called`、`tool_called_in_turn`、`tool_not_called_in_turn` 的 `name` 写 `mcp__<server>__<tool>`，精确匹配；`mcp__<server>__` 前缀由 Claude Code 加。
- 删掉原文那句「不是 `mcp__server__tool` 那种写法」——它在 v0.16.0 是反的。
- 删掉原文那句「没有可用的 MCP 服务可跑，标待确认」的限制（Task 4 的 mocked MCP 条目放开了它）。
- 句末标 `（v0.16.0 官方 `judge-types.md` 加源码 `internal/judge/rule_based.go`、`internal/agent/claude_code.go`，未实跑）`。

- [ ] **Step 5: 改第 82 行（`pass_threshold` 默认值）**

锚点：`- **判据按条计分，`pass_threshold` 是过线的比例。**`。把句末「要「每条判据都得成立」就显式写 `1.0`——不写时的默认值没试过」里的后半句改成：不写时取 0.7（v0.16.0 源码 `internal/judge/agent_judge.go`）。

- [ ] **Step 6: 改第 83 行（报告格式）**

锚点：`- **报告格式要显式列。**`。补一句：v0.16.0 起 `report.formats` 只接受 `json`、`junit`、`html`，其他值校验期报错 `report.formats[0] must be one of json, junit, html (got "markdown")`（2026-12-06 实测，skill-up v0.16.0）。

- [ ] **Step 7: 改第 84 行（判官回话的 JSON 形态）**

锚点：`- **判官那次回话要能直接当 JSON 读，包在代码围栏里不算。**`。把开头那句改成：判官回话必须是纯 JSON 对象，或一层完整 ```` ```json ```` 围栏包着的 JSON 对象——两者都接受（标签大小写不敏感，字符串值里含 ``` 不影响）。

接着按设计文档「本次设计中新查出的一处冲突」那张表补拒绝的形态：不以 ``` 开头又不是纯 JSON（前面或后面带散文、纯散文、尾部多一个 JSON 值）报 `invalid JSON response: ...`；以 ``` 开头但第一行不是 `json` 报 `agent_judge response must be JSON or a single JSON code fence`；围栏没闭合报 `agent_judge JSON code fence is not closed`；两层围栏、未知字段、重复字段、字段名大小写变体都报 `invalid JSON response: ...`。

原文的重试与超时那两句保留；补一句 v0.16.0 的重试带纠正提示（把第一次的校验错误告诉判官），两次原始回话留档 `raw-response-attempt-1.txt` 与 `raw-response-attempt-2.txt`，重试产物在 `retry/` 子目录下。

句末标 `（v0.16.0 源码 `internal/judge/agent_judge.go`，未实跑）`。

- [ ] **Step 8: 第 84 行补 `judge.output.mode: file` 第二种方式**

接在 Step 7 改完的那条之后，作为同一条里的第二种方式。要点按设计文档第 4 节那张表：只支持 `judge.type: agent_judge`；取值只允许 `final_message` 与 `file`，默认 `final_message`；模板在判官运行时的 `<workspace>/.skill-up/judge/<临时目录名>/judge-result.json`；每条判据一项，`passed` 为 `null`；不接受 Markdown 围栏，否则报 `judge result file must contain pure JSON`；判官最后一条消息被忽略；需要 runtime workspace，否则报 `agent_judge file output requires a runtime workspace`；每次重试用新临时目录。

句末标 `（v0.16.0 源码 `internal/judge/agent_judge_file.go`、`internal/judge/agent_judge.go`，未实跑）`。

- [ ] **Step 9: 改第 95 行（`setup_steps` 写在用例层）**

锚点：`**它是批次级的：一批里每条用例各跑一遍**`。在「一条用例那一层没有这个字段（同第三节那条 `skills`）」后面补一句：现在写在用例层加载期直接失败，报 `yaml: unmarshal errors:` 加 `line N: field setup_steps not found in type config.CaseConfig`（2026-12-06 实测，skill-up v0.16.0）。

- [ ] **Step 10: 跑测试验证**

Run: `bash tests/run.sh test-case-design`

Expected: 输出末尾是 `全部通过`。若报「usage-notes.md 的「三、技能是怎么装进去的」里没写「一条用例一层没有这个字段」」，说明 Step 3 删掉了记号，补回去。

- [ ] **Step 11: 用 `git diff` 核句末标注没被误改**

Run: `git -C C:/Study/shared-skills diff -- plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`

Expected: diff 里只出现第 5、7、38、43、45、79、82、83、84、95 行附近的改动与 Task 1 补的那句说明。其它条目的句末「（YYYY-MM-DD 实测，skill-up vX.Y.Z）」一字不动——特别是第 23、36、39、44、46、56、57、59、72、73、74、75、76、77、78、80、81、85、86、87、91、93、97、101、105 行。

---

### Task 4: `usage-notes.md` 新增五条

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`（第五节 4 条、第七节 1 条）

**Interfaces:**
- Consumes: Task 3 改完的第五节与第七节
- Produces: 五条新条目；第六节的 `USAGE_FACTS` 记号不受影响（新增都在第五节与第七节）。

- [ ] **Step 1: 第五节加「退出码只有 0 和 1」**

插在第五节 `- **`--no-delete`**` 那条之后。要点：全 PASS 退出码 0；FAIL 退出码 1 并打 `Error: one or more cases failed`；ERROR 退出码 1 并打 `Error: one or more cases errored`；1 分不出 FAIL 与 ERROR，要看汇总行或 `result.json`。句末标 `（FAIL 与全 PASS 是 2026-12-06 实测，skill-up v0.16.0；ERROR 那行是 v0.16.0 源码 `internal/cli/run.go`）`。

- [ ] **Step 2: 第五节加「`--cleanup-sessions` 与 `environment.cleanup_sessions`」**

插在上一条之后。要点：v0.16.0 新增，默认关；`--no-delete` 优先；外部工作区不删。句末标 `（v0.16.0 源码 `internal/config/schema.go`、`internal/cli/run.go`，未实跑）`。

- [ ] **Step 3: 第五节加「mock MCP 只支持 stdio」**

插在 Task 3 改过的 MCP 工具名那条之后。要点：不接受 `endpoint`、`command`、`args` 与非 stdio 的 `transport`；内置 `filesystem` 一个 mock 服务（`list_directory`、`read_file`、`write_file`）。句末标 `（v0.16.0 源码 `internal/mcp/mock_server.go`，未实跑）`。

- [ ] **Step 4: 第五节加「mocked MCP 的 `tools` map 与响应参数模板」**

插在上一条之后。要点：`tools` 的 `response`、`description`、`input_schema`；旧 `tool_responses` 仍可用；响应里写 `{{ params.<路径> }}` 或 `{{ params.<路径> | default: 'x' }}` 会替换成这次调用的参数；同一工具不能同时写在 `tools` 与 `tool_responses`；未知字段直接报错并列出支持字段。句末标 `（v0.16.0 源码 `internal/mcp/mock_server.go`，未实跑）`。这条放开了原文第 79 行「没有可用的 MCP 服务可跑」的限制。

- [ ] **Step 5: 第七节加「`repo_fixture` 的基准是 eval root」**

插在第七节开头那段「**相对路径的基准是「技能根」，技能根找不到时会退让一步。**」之后。要点：`cases.files`、`skills[].path`、`context.repo_fixture` 都相对 eval root 解析，eval root 是从 `eval.yaml` 所在目录向上找 `SKILL.md`（最多 10 层）找到的那个目录；`repo_fixture` 的基准是 `loader.SkillDir()`，也就是 eval root。句末标 `（2026-12-06 实测，skill-up v0.16.0）`。

- [ ] **Step 6: 跑测试验证**

Run: `bash tests/run.sh test-case-design`

Expected: 输出末尾是 `全部通过`。`USAGE_FACTS` 断言的七节与记号都不在新增位置，不应受影响。

- [ ] **Step 7: 用 `git diff` 核句末标注没被误改**

Run: `git -C C:/Study/shared-skills diff -- plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`

Expected: 与 Task 3 Step 10 相比，diff 只多了五条新增条目。

---

### Task 5: 维护者文档 3.3 核验索引

**Files:**
- Modify: `docs/maintainers/test-case-design.md`（3.3 节）

**Interfaces:**
- Consumes: Task 3 与 Task 4 改完的 `usage-notes.md`（索引条目对应正文的每一条）
- Produces: 3.3 核验索引含阶段 1 与阶段 2 的全部新条目。

- [ ] **Step 1: 改表下那句收尾**

锚点是「其余已有实测条目保留原来的核验方式与日期，来源改成一句话，不写源码位置。」。整句换成：

```markdown
其余已有实测条目保留原来的核验方式与日期，来源写成一句话。源码类条目写文件与行号，实测类条目写日期与版本。
```

- [ ] **Step 2: 改「用例级 `skills` 被静默忽略」那一行**

锚点是表格里 `| 用例级 `skills` 被静默忽略 | 在用例里写 `skills` 跑 `skill-up validate`，看是否仍报 valid | 2026-11-04（v0.14.0） |`。整行换成：

```markdown
| 用例级 `skills` 与 `setup_steps` 现在加载期报错 | 在用例里写这两个字段跑 `skill-up validate`，看驳回与报错文本 | 2026-12-06（v0.16.0） |
```

- [ ] **Step 3: 表格末尾加十三条新行**

在现有表格最后一行之后追加（源码类条目写文件与行号，未实跑的标出来）：

```markdown
| 严格解析的报错文本（加载期与校验期） | 七份最小配置各跑 `skill-up validate`，看完整报错 | 2026-12-06（v0.16.0） |
| 铺夹具是否跳过点文件 | `type: none` 加 `engine.custom` 本地脚本加 `rule_based` 的 `files_exist`，跑三遍并做反向对照 | 2026-12-06（v0.16.0） |
| 技能安装目录名用 frontmatter `name` | v0.16.0 源码 `internal/runtime/runtime.go:238-247`（未实跑） | 2026-12-06（v0.16.0） |
| `pass_threshold` 默认 0.7 | v0.16.0 源码 `internal/judge/agent_judge.go:24-25` | 2026-12-06（v0.16.0） |
| 判官回话接受一层 ```json 围栏 | v0.16.0 源码 `internal/judge/agent_judge.go:636-651,753-769,943`（未实跑） | 2026-12-06（v0.16.0） |
| `judge.output.mode: file` | v0.16.0 源码 `internal/judge/agent_judge_file.go`、`internal/judge/agent_judge.go:932-946`（未实跑） | 2026-12-06（v0.16.0） |
| MCP 工具名 `mcp__<server>__<tool>` | 官方 `judge-types.md:27,37` 加 v0.16.0 源码 `internal/judge/rule_based.go:324-331`、`internal/agent/claude_code.go:1163`（未实跑） | 2026-12-06（v0.16.0） |
| 退出码 0 与 1 | 实跑全 PASS 与 FAIL 各一次，看退出码与 `Error:` 那行；ERROR 那行看 v0.16.0 源码 `internal/cli/run.go:366-390` | 2026-12-06（v0.16.0） |
| `repo_fixture` 基准是 eval root | 把 `SKILL.md` 放在不同层跑 `skill-up validate`，看 `cases.files` 解析到哪 | 2026-12-06（v0.16.0） |
| mock MCP 只支持 stdio | v0.16.0 源码 `internal/mcp/mock_server.go` 的 `buildMockedRuntimeServerConfig` | 2026-12-06（v0.16.0） |
| `--cleanup-sessions` | v0.16.0 源码 `internal/config/schema.go:42-46`、`internal/cli/run.go:125,425-431` | 2026-12-06（v0.16.0） |
| mocked MCP 的 `tools` 与响应模板 | v0.16.0 源码 `internal/mcp/mock_server.go` 的 `mockedToolDefinitions` | 2026-12-06（v0.16.0） |
| `report.formats` 只接受 json、junit、html | 写 `report.formats: [markdown]` 跑 `skill-up validate`，看驳回 | 2026-12-06（v0.16.0） |
```

- [ ] **Step 4: 读一遍 3.3 节确认表头与列数对得上**

Run: `git -C C:/Study/shared-skills diff -- docs/maintainers/test-case-design.md`

Expected: 表格每行仍是三列（条目 | 核验方式 | 上次核验），表头没动；表下那句已按 Step 1 换掉。

---

### Task 6: 插件版本号两处

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`（第 4 行）
- Modify: `.claude-plugin/marketplace.json`（第 9 行）

**Interfaces:**
- Consumes: Task 1 到 Task 5 的全部改动（`plugin/` 下确实变了才抬）
- Produces: 两处版本号都是 `1.38.2`。

- [ ] **Step 1: 改 `plugin.json`**

锚点是第 4 行 `  "version": "1.38.1",`。改成：

```json
  "version": "1.38.2",
```

- [ ] **Step 2: 改 `marketplace.json`**

锚点是第 9 行 `      "version": "1.38.1",`。改成：

```json
      "version": "1.38.2",
```

- [ ] **Step 3: 手工核两处一致**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`

Expected: 两行都是 `"version": "1.38.2"`。`checks/` 里没有比对这两处的模块，这一步是唯一的保障。

---

### Task 7: 全量验收

**Files:**
- 无改动；只跑验证。

**Interfaces:**
- Consumes: Task 1 到 Task 6 的全部改动
- Produces: 阶段 2 的完成判据全部成立。

- [ ] **Step 1: 跑技能测试**

Run: `bash tests/run.sh test-case-design`

Expected: 输出末尾是 `全部通过`。

- [ ] **Step 2: 跑仓库检查**

Run: `bash checks/verify.sh test-case-design`

Expected: 全部通过。本机装了 `skill-up` 时它还会逐份跑 `evals/*/*.yaml` 的 `skill-up validate`（只读配置、不碰网络）。

- [ ] **Step 3: 核三处版本锁定一致**

Run: `grep -n 'v0\.1[0-9]\.0' C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/README.md C:/Study/shared-skills/tests/test-case-design/test_example.py`

Expected: `README.md` 里是 `v0.16.0`，`test_example.py` 里 `VENDOR_PIN = "v0.16.0"`。`usage-notes.md` 的版本行已在 Task 1 改过，这里再读一眼确认是 `v0.16.0（2026-11-17）`。

- [ ] **Step 4: 扫非 BMP 字符**

Run: `grep -nP '[^\x00-\x{FFFF}]' C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md C:/Study/shared-skills/docs/maintainers/test-case-design.md`

Expected: 没有输出。有输出就是违规的那几行，按仓库规则改掉。

- [ ] **Step 5: 更新 `plan.md` 阶段 2 一节**

在 `plan.md` 阶段 2 的「改哪些文件」下补上维护者文档与两处版本号，并加一行「（2026-12-07 已执行）」，与阶段 1 的写法一致。

- [ ] **Step 6: 报告完成状态**

向用户报告：六份文件改完、两条验证命令通过、三处版本锁定一致、插件版本 `1.38.2`。**不要提交**——提交由用户决定。
