# 笔记：skill-up v0.13.0 → v0.16.0 的仓库变更，及对 test-case-design / 跑测规则的影响

研究日期 2026-12-06。仓库：`C:/Study/shared-skills`。
上游：https://github.com/alibaba/skill-up ，四个 tag：v0.13.0、v0.14.0、v0.15.0、v0.16.0。
方法：只读 `git clone` / `git diff` / `git show` / `git archive`，把每个 tag 静态导出到
`versions/<tag>/`；未运行上游任何代码、构建工具或脚本。

资料目录 `C:/Study/shared-skills/docs/research/skill-up-version-diff/`（随仓库提交）。
`repo/`（完整克隆）与 `versions/`（四个 tag 的静态副本）是上游代码副本，合计约 43 MB，
留在本机 `C:/Study/shared-skills/.tmp/research/skill-up-version-diff/`，不随仓库提交；
本目录下的 `pages/` 是从它们摘出的正文与证据，可以独立阅读。

源码与文档行号，未注明版本时以 `versions/v0.16.0/` 为准；只对旧版本存在的行号会注明 tag。

本目录此前不存在，没有覆盖任何已有研究资料。已有的另一份研究
`.tmp/research/claude-code-rules-loading/` 未动。

## 0. 结论摘要

| 对象 | 建议 | 主要依据 |
|:---|:---|:---|
| `plugin/rules/skill-up-run-pass-criteria.md` | **无需修改** | `--iteration`、汇总行、退出码、`pass_threshold` 语义在 v0.13.0–v0.16.0 一致；规则比上游默认（0.7）更严，不冲突 |
| `plugin/skills/test-case-design/SKILL.md` | **无需修改** | 不锁 skill-up 版本；落成与跑测的分工在四个版本中不受影响 |
| `plugin/skills/test-case-design/README.md` | **可能需要修改** | 第 49 行「同一批默认跑一遍」与新规则冲突；规则已声明以规则为准，但文档仍会误导 |
| `references/评测方案/skill-up/README.md` | **可能需要修改** | 第 12 行锁定 v0.14.0，本机 CLI 实为 0.16.0、`/skill-upper` 参考文档实为 v0.15.0 内容；按它自己的规则，运行时结论应标「待确认」 |
| `references/评测方案/skill-up/usage-notes.md` | **可能需要修改**（多条）；部分**需要进一步验证** | v0.15.0 起严格 YAML 解析、MCP 工具名文档改为 `mcp__`、v0.16.0 起报告格式校验与技能安装名规则；第 38 行点文件说法在 0.13–0.16 源码中未找到依据 |
| `references/文档模板.md` 第 427 行、`references/文档示例.md` 第 294 行 | **可能需要修改** | 「同一批默认跑一遍」与新规则冲突 |
| `tests/test-case-design/test_example.py` | **无需修改**（当前锁定不变时） | `VENDOR_PIN = "v0.14.0"` 只在升级锁定版本时必须同步 |
| `evals/translate-docs/test-case-design/`、`evals/plain-language/test-case-design/` 的产出 | **可能需要修改**（若按 v0.15+ 重新落成） | 两处写「配到用例层不会报错、默默丢掉」，v0.15.0 起严格解析会报未知字段 |
| `checks/verify.d/90-test-case-design.sh` | **无需修改** | 只跑 Python 测试，不依赖 skill-up 版本 |
| 运行环境 | **环境限制** | 本机 CLI 0.16.0 与技能锁定 0.14.0 不一致；本次未运行任何评测 |

## 1. 版本事实

| tag | 提交 | 日期 | `git archive` 文件数 |
|:---|:---|:---|:---:|
| v0.13.0 | `6f0a37a11af42efc42562ac7cf97f198f7d9d360` | 2026-10-09 | 542 |
| v0.14.0 | `53f6daecf4ac79e4e53ea53f3fe17dac3114debb` | 2026-10-20 | 568 |
| v0.15.0 | `ffba9031129271260026dbb2a823af23d0505100` | 2026-11-09 | 594 |
| v0.16.0 | `c1995eca1c36f77509da59d8f8a7893ed47718b1` | 2026-11-17 | 604 |

来源：git tag / `git for-each-ref`，见 `pages/07-version-metadata.md`；
tag 页 https://github.com/alibaba/skill-up/tree/v0.16.0 等。

## 2. 三组 diff 的规模与方向

完整 `--stat` / `--name-status` 见 `pages/02-diff-stat-name-status.md`，来源为本地
`git diff <旧> <新> --stat` / `--name-status`。

- **v0.13.0 → v0.14.0**：111 files changed，6079 insertions，316 deletions。
  方向：多判官（`judges`、`judge.engine`、`internal/judge/aggregation.go`、
  `internal/evaluator/multi_judge.go`）、Windows 提示文件传递、
  `--output-dir` 相对路径修复、判分口径修复。
- **v0.14.0 → v0.15.0**：121 files changed，8166 insertions，820 deletions。
  方向：`skill-up compare` 命令、`judge.output.mode: file`、`SKILL_UP_VARIANT`、
  严格 YAML 解析、MCP 工具名文档修正、凭据脱敏、Codex 扩展、Go 1.26 构建要求。
- **v0.15.0 → v0.16.0**：63 files changed，4297 insertions，186 deletions。
  方向：`report.formats` 校验、`--cleanup-sessions`、技能安装名改用 frontmatter `name`、
  mocked MCP `tools`、用例级 judge 缺 `type` 警告、多轮 `skip_remaining` 修复、
  Codex `wire_api` 兼容。

## 3. 与目标技能相关的变更（按版本）

### 3.1 v0.13.0 → v0.14.0

来源：`CHANGELOG.md` v0.14.0 段（v0.16.0 文件第 191–243 行），
https://github.com/alibaba/skill-up/blob/v0.16.0/CHANGELOG.md 。

- **多判官**：新增 `judge.engine`（独立判官引擎）与 `judges` 数组（一次 Agent 执行、
  多个判官按顺序判，全部通过才算用例通过）。涉及
  `internal/config/judge_plan.go`（新增）、`internal/judge/aggregation.go`（新增）、
  `internal/evaluator/multi_judge.go`（新增），以及
  `skills/skill-upper/references/judge-types.md` 的 `judges` 段。
- **判分口径变化**（对「通过」判断有直接影响）：
  - `expect` 门控失败时，已配置的判官断言仍留在分母里，记 `skipped`、不得分
    （`internal/judge/expect.go:129`；`internal/judge/judge.go:247-267`）。
  - `rule_based` 计分包含全部配置的失败规则与成功规则；失败规则命中后，后续成功规则
    记 skipped（`internal/judge/rule_based.go:63-64`）。
  - CHANGELOG 明确提醒：同样的输入，v0.14.0 的 benchmark 分数可能低于旧版本。
- **Windows 提示传递**：Windows 目标强制用文件传 prompt，规避 MSYS2 bash 在 8 KiB
  附近截断引号参数（`internal/agent/prompt_delivery.go`；`docs/guide/windows.md`
  v0.14.0 新增 “Known limitations” 第一条，见 `pages/05-upstream-doc-diffs.md`）。
- **相对 `--output-dir`**：修复 `agent_judge` 相对输出目录被误判 “escapes context dir” 的
  问题（CHANGELOG v0.14.0 “Fixed” 第 4 条）。
- **与 test-case-design 的关系**：usage-notes 锁定 v0.14.0 正是这一版；其中
  「判据按条计分」「expect 门控失败 skipped」等结论与源码一致。多判官引入后，
  usage-notes 第五节已经写了 `judges` 与 `judge.engine` 的用法。

### 3.2 v0.14.0 → v0.15.0

来源：`CHANGELOG.md` v0.15.0 段（第 108–190 行）；
`docs/guide/cli-reference.md` 的 compare 段（v0.16.0 第 260–393 行）；
`pages/05-upstream-doc-diffs.md`。

- **`skill-up compare`（新增命令）**：离线比较两个或更多已完成的 `result.json`，
  支持 text / json / html / markdown，可选 `--fail-on-regression` 与
  `--max-token-increase-percent`。不重新跑评测、不调 Agent/Judge。
- **`judge.output.mode: file`（新增）**：让判官编辑框架预建的 JSON 模板文件；
  默认仍是 `final_message`；模板带稳定判据 ID、`passed: null`，必须替换占位符。
  （`docs/guide/writing-evals.md:1629-1665`；`internal/config/schema.go:175-182`；
  `internal/config/validator.go:286-289`）
- **`SKILL_UP_VARIANT`（新增）**：框架注入 `with_skill` / `without_skill`；
  `environment.env` 里写这个名字会报错（`internal/runtime/runtime.go:18-19`；
  `internal/evaluator/evaluator.go:1319-1334`；`docs/guide/writing-evals.md:523-525`）。
- **严格 YAML 解析（行为反转）**：`internal/config/loader.go:181` 起
  `decoder.KnownFields(true)`，eval 与 case 的未知字段（含嵌套字段与 `<<` 合并键）
  直接失败，错误带字段名与行号。这是用语言层证据 + 测试
  （`internal/config/loader_test.go:1091-1205`、`1206-1233`、`1234` 起）确认的；
  具体到 `skills` / `setup_steps` 写错层的错误文本本次未实跑。
- **MCP 工具名文档修正**：`skills/skill-upper/references/judge-types.md` 的示例从
  `github::create_pull_request` 改为 `mcp__github__create_pull_request`（v0.16.0 第 27 行），
  并写明 Claude Code / Codex / Qoder CLI 记录为 `mcp__<server>__<tool>`（v0.16.0 第 37 行）；
  `tool_called` 的名称是精确匹配（`internal/judge/rule_based.go:324-331`）。
- **报告格式边界**：`markdown` 仍只用于 `skill-up report`，不在 `run --format`、
  `debug report --format`、`debug judge --report`、`eval.yaml report.formats` 中；
  v0.15.0 尚未对未知的 `report.formats` 做校验（v0.16.0 才加）。
- **凭据**：日志只记 `api_key=present`；自定义引擎本地路径/工作目录中的 API key
  在文件操作前拒绝；错误信息脱敏。
- **其他**：Go 1.26 起才是源码构建要求（预编译 CLI 不需要 Go）；
  Qoder/Codex 的运行行为改动与本技能无关；GitHub Action 镜像仍内置 0.7.0。
- **与 test-case-design 的关系**：这一版是 usage-notes 锁定的版本之后的第一版，
  严格解析与 MCP 工具名两项直接推翻 usage-notes 的两条实测结论。

### 3.3 v0.15.0 → v0.16.0

来源：`CHANGELOG.md` v0.16.0 段（第 10–107 行）；`docs/guide/cli-reference.md`；
`pages/06-source-evidence.md`。

- **`report.formats` 校验**：只接受 `json` / `junit` / `html`，其他值在 `validate`
  与 `run` 时报错（`internal/config/validator.go:449-467`）。此前写错格式值会静默跳过，
  runner 仍打印“报告已保存”。
- **`--cleanup-sessions` / `environment.cleanup_sessions`（新增）**：默认关闭；
  与 workspace 一起删除 Claude Code（`~/.claude/projects/<workspace-key>/`）或
  Qoder 的会话目录；`--no-delete` 优先；外部工作区不删。
  （`internal/config/schema.go:42-46`；`internal/cli/run.go:124`；
  `internal/evaluator/evaluator.go:398-440`；`internal/agent/claude_code.go:664-667`）
- **技能安装名**：安装目录优先用 `SKILL.md` frontmatter 的 `name`，合法目录名才用，
  否则退回源目录名；两个技能装进同一目录会被拒绝
  （`internal/runtime/runtime.go:228-247`；`internal/evaluator/evaluator.go:1462-1495`）。
  `evals/` 子树仍无条件跳过（`internal/agent/skill.go:56-62`）。
- **用例级 judge 缺 `type`**：非空的用例级 judge 若没有 `type`，其字段被忽略并继承
  eval judge，`validate` 与 `run` 打警告；行为仍是回退，不报错
  （`internal/config/validator.go:636-639`）。
- **多轮 `post_condition` 修复**：最后一轮 `on_fail: skip_remaining` 失败时仍进入判官
  （v0.15.0 的 upgrade notes 明确 #380 未包含；v0.16.0 在
  `internal/evaluator/multiturn.go` 修复）。
- **mocked MCP `tools`**：mock fixture 可以用 `tools` map 声明 `response`、
  `description`、`input_schema`；旧 `tool_responses` 仍可用
  （`skills/skill-upper/references/eval-yaml.md` 新增一行；`pages/05`）。
- **Codex `wire_api`**：默认仍是 `chat`；新版 Codex 要显式配 `responses`。
  与本技能（claude_code）无关。
- **与 test-case-design 的关系**：报告格式、技能安装名、会话清理三项与落成/跑测有关；
  多轮修复可能影响含多轮用例的评测设计。

## 4. 横向比较

### 4.1 CLI 命令与参数

来源：`docs/guide/cli-reference.md` v0.16.0（run flags 第 21–66 行、exit codes 第 122–130 行、
compare 第 260–393 行、输出布局第 465–559 行），`pages/03-cli-reference-v0.16-key-sections.md`。

- **`run`**：`--iteration`、`--baseline`、`--parallelism`、`--output-dir`、`--workspace`、
  `--no-delete`、`--api-key`、`--include-case-name`、`--exclude-case-name` 在 v0.13.0–v0.15.0
  都在（逐版本比对 flag 集合，v0.13/v0.14/v0.15 相同）；v0.16.0 只新增
  `--cleanup-sessions`。`--iteration` 的描述文本在 v0.13–v0.16 完全一致
  （`internal/cli/run.go:123` 四个 tag 相同）。
- **`validate` / `list-cases`**：v0.15.0 起都严格解码；`list-cases` 明确只做严格解码，
  不做语义校验。对目标技能的 `validate` 使用无冲突。
- **`report`**：四个版本都有；v0.15.0 起明确 `markdown` 只用于该子命令；
  v0.16.0 起 `report.formats` 只接受 json/junit/html。
- **`compare`**：v0.15.0 新增，v0.16.0 保留；不改变 `run` 与单次报告输出。
- **`import` / `init`**：与 test-case-design 的落成流程无直接关系；v0.15.0 修复
  `import` 读取 `evals.json` 里列出的文件（此前把路径当内容）。

### 4.2 eval / case YAML 与校验

- v0.13.0 → v0.14.0：新增 `judge.engine`、`judges`；其余字段不变。
- v0.14.0 → v0.15.0：严格未知字段校验（eval 与 case）；`judge.output`（mode file）；
  `SKILL_UP_VARIANT` 保留名。`skills/skill-upper/references/eval-yaml.md` 本身
  在这一对版本间**无差异**（`git diff` 为空），说明 `judge.output` 没有写进
  `/skill-upper` 的 eval 参考；这是参考文档的覆盖缺口。
- v0.15.0 → v0.16.0：`eval-yaml.md` 只加 mocked MCP `tools` 一行；
  `report.formats` 校验在 `validator.go`，不改字段表；`cleanup_sessions` 加入
  `Environment` 结构（`schema.go:42-46`）。
- 目标技能的实施方案规格说明（第七份）涉及的字段层级：`skills`、`environment.setup_steps`、`cases.defaults`、
  `cases.parallelism` 都在 eval 层；`CaseConfig` 没有这些字段
  （`internal/config/schema.go:302-337`）。v0.15.0 起写错层会报错。

### 4.3 judge 与评分

- 默认 `agent_judge` 阈值 `0.7`（`internal/judge/agent_judge.go:24-25`），
  `pass_threshold` 只在 0.0–1.0 之间校验（`internal/config/validator.go:486-492`）。
- `PassRate` 是 passed / (passed + failed)；`Skipped` 断言算 failed、不得分；
  无断言时 1.0（vacuous pass）（`internal/judge/judge.go:247-267`）。
  因此写 `pass_threshold: 1.0` 才会要求每条判据成立；默认 0.7 允许有判据不成立。
- v0.14.0 的评分修复改变了 expect 门控失败时的分母；这是「通过率可能下降」的唯一
  评分口径变化。v0.15.0、v0.16.0 未再改 `pass_threshold` 语义。
- v0.15.0 起可选 `judge.output.mode: file`，默认仍是 `final_message`；
  v0.16.0 未改默认。usage-notes 第 84 行「判官回话要能直接当 JSON 读」对默认模式仍成立。
- v0.15.0 新增 `judge_recovery` 元数据（恢复的判官结论），v0.16.0 保留；
  ERROR 的定义（没拿到结论）不变，但恢复成功的案例可能不再记 ERROR。
- 用例级 judge 无 `type`：v0.16.0 起打警告并继承 eval judge，不报错
  （`internal/config/validator.go:636-639`）；usage-notes 的「整块写一层」建议仍安全。

### 4.4 report / iteration / baseline

- **iteration**：`--iteration 0`（默认）= 在最新 `iteration-N/` 后追加一轮、不汇总历史；
  正整数 N = 写 `iteration-1/`…`iteration-N/`，N>1 时终端汇总只覆盖本次命令
  （cli-reference 第 31 行；`internal/cli/run.go:123`）。
  汇总行格式 `case_a: 3 trials, 2 PASS, 1 FAIL -> flaky` 在四个 tag 的测试中一致
  （`internal/runner/workspace_options_test.go:239`）。
- **退出码**：0 = 全部通过；1 = 至少一条失败/报错（cli-reference 第 122–130 行）。
  `exitStatusError` 接收 `EvaluatePlan` 的 `allResults`，`--iteration N` 时覆盖 N 个
  iteration 的全部结果（`internal/cli/run.go:366-391`；`internal/runner/runner.go:214-271`）。
- **报告格式**：`result.json` 总是写；`junit` → `report.xml`；`html` → `report.html`；
  `json` 是 no-op；`markdown` 只在 `report` 子命令（cli-reference 第 247–258 行）。
  v0.16.0 起 `report.formats` 的未知值报错。
- **baseline**：`--baseline` 只是把 `benchmark.enabled` 置 true（cli-reference 第 36 行），
  是 with/without Skill 的比较，不是新旧版本比较。v0.15.0 的 `skill-upper` SKILL.md
  Step 7 明确这一点；`--iteration N` 是同一版本的 N 次采样，不是 N 个修订。
- 报告目录默认 `<skill-name>-workspace/` 在技能目录旁边（`internal/cli/run.go:109`，
  v0.14–v0.16 一致）；`--output-dir` 显式传时按传入值。
  注意：本机 `/skill-upper` 的 `cli.md` 把默认写成“Directory containing eval.yaml”，
  与官方 cli-reference 和 `--help` 不一致；usage-notes 第 86 行已记录该差异。

### 4.5 Windows / 平台

- v0.14.0 修 Windows 的长提示传递（Git Bash 8 KiB 截断），见 3.1。
- v0.14.0 → v0.16.0：`docs/guide/windows.md` 无差异；`SKILL_UP_BASH` 查找顺序、
  WSL 跳过、`SKILL_UP_PROMPT_INLINE_MAX_BYTES` 在四个 tag 中均存在
  （`internal/platform/bash_windows.go`、`internal/agent/prompt_delivery.go`）。
- v0.16.0 新增会话清理只影响“是否删除 `~/.claude/projects`”，默认关闭；
  不改变原生 Windows 能否运行。
- 未找到 0.14–0.16 对 `claude --settings '{"disableAllHooks":true}'` 启动参数的改动
  （`internal/agent/claude_code.go` 在 v0.14/v0.15 第 322 行、v0.16 第 393 行仍是同一命令），
  所以 usage-notes 第一节「钩子一律不生效」在四个版本都成立。

### 4.6 认证 / 凭据

- 目标技能只支持 `claude_code`，认证走 Claude Code 本地登录，不用 `--api-key`；
  四个版本没有改变该引擎的登录方式。
- v0.15.0 的凭据改动（日志只记 `api_key=present`、拒绝 API key 出现在自定义引擎
  路径、错误脱敏）对 claude_code 评测无行为影响，只影响日志内容。
- v0.16.0 的 Codex `wire_api` 与 claude_code 无关。
- 未找到 0.13–0.16 对 Anthropic 凭据解析或 `ANTHROPIC_API_KEY` 语义的改动。

### 4.7 错误与退出码

- `run` 的退出码在四个版本一致（0/1）；`validate`、`compare` 的 gate 失败也返回非零
  （compare 是 v0.15.0 新增）。v0.16.0 的实现是 `internal/cli/run.go:366-390` 的
  `exitStatusError` 加 `cmd/skill-up/main.go:18` 的 `os.Exit(1)`：退出码 1 分不出
  FAIL 和 ERROR（ERROR 会先把错误详情打到 stderr），`without_skill` 对照臂不计入。
- v0.15.0 严格 YAML 让“拼错字段”从静默通过变为启动失败；v0.16.0 让“写错报告格式”
  从静默跳过变为启动失败。这两项是错误行为最明显的变化。
- v0.16.0 的 `--cleanup-sessions` 失败只记警告，不影响用例结论
  （`internal/evaluator/evaluator.go:398-440`）；`--no-delete` 优先。

### 4.8 其他

- **MCP**：v0.16.0 的 mocked fixture `tools` 只影响 mock 声明；`tool_called` 名称
  精确匹配，文档（v0.15.0 起）写 `mcp__<server>__<tool>`。
- **技能安装**：v0.16.0 起按 `SKILL.md` frontmatter `name`；`evals/` 仍跳过；
  重名冲突拒绝。usage-notes 第三节「装到 `.claude/skills/<技能名>/`」需要按这个新规则理解。
- **会话清理**：v0.16.0 新增，默认关；不改变默认产物。
- **`SKILL_UP_VARIANT`**：v0.15.0 新增；目标技能的 `environment.setup_steps` 若用到它，
  只能读不能配。

## 5. 对当前仓库目标文件的逐项影响

### 5.1 `plugin/rules/skill-up-run-pass-criteria.md`

**建议：无需修改。**

- “默认跑 3 遍”是本仓库的策略，不是上游默认（上游 `--iteration` 默认 0，只追加一轮）。
  写法 `--iteration 3` 合法且行为符合预期（`internal/cli/run.go:123`；
  `internal/runner/runner.go:164-271`）。
- “3 遍里每一遍都 PASS”与退出码覆盖全部 iteration 一致
  （`internal/cli/run.go:366-391`；`internal/runner/runner.go:214-271`）。
- 汇总行 `case_a: 3 trials, 2 PASS, 1 FAIL -> flaky` 与四版本测试一致
  （`internal/runner/workspace_options_test.go:239`）。
- `pass_threshold: 1.0` 合法；上游默认 0.7
  （`internal/judge/agent_judge.go:24-25`），规则是更严口径，不冲突。
  `rule_based` 本来就是“有一条规则不过就 FAIL”（`internal/judge/judge.go:247-267`），
  规则要求的“每条判据成立”对两类判官都成立。
- ERROR 的定义（判官没解析成 JSON / 超时）在四个版本一致；v0.15.0 的 file 模式与
  v0.16.0 的 `judge_recovery` 是可选/补充，不推翻该定义。
- 与 `test-case-design` 文档冲突时以规则为准，这一句本身已经处理了第 5.3/5.6 节的冲突。

**可选补充（非必须）**：可在规则里注明“0.15.0 起判官可用 `judge.output.mode: file`
减少 JSON 解析失败”，但这不是版本变更导致规则失效，只是新增了一个降低 ERROR 的手段。

### 5.2 `plugin/skills/test-case-design/SKILL.md`

**建议：无需修改。**

- 技能没有锁 skill-up 版本；落成与跑测的分工（第 36、163–165 行）不受四个版本影响。
- 第 192 行的“方案名”用法与版本无关。
- 若第 5.4 节决定升级锁定版本，SKILL.md 无需跟着改；它只引用
  `references/评测方案/skill-up/usage-notes.md`，不写版本号。

### 5.3 `plugin/skills/test-case-design/README.md`

**建议：可能需要修改。**

- 第 49 行写“同一批默认跑一遍（要确定性，不追通过率）”，与新规则“默认跑 3 遍”
  直接冲突。规则第 29 行已声明冲突时以规则为准，但 README 是给人看的说明，
  保留原文会让读的人先形成“跑一遍”的印象。
- 这不是 skill-up 版本变更引起的；是仓库内新增规则与旧文档的协调问题。
- 若修改，建议只改“同一批默认跑一遍”这一句，改成“同一批默认按本仓库跑测规则跑 3 遍”
  或指向规则文件；不要复制规则的全文。

### 5.4 `plugin/skills/test-case-design/references/评测方案/skill-up/README.md`

**建议：可能需要修改（视是否升级锁定版本）。**

- 第 12 行锁定 `v0.14.0`。本机实际：CLI `0.16.0`、`/skill-upper` 参考文档内容为
  v0.15.0（与 v0.15.0 逐文件相同，`eval-yaml.md` 少 v0.16.0 的一行）。
- 按该 README 自己写的规则，版本不一致时 usage-notes 只能当历史版本、运行时结论
  标“待确认”。这意味着当前技能在本机的运行结论处于“待确认”状态。
- 两种处理：
  1. 继续锁 v0.14.0，但在 README/usage-notes 里明确“本机 0.16.0 时需重新核”；
  2. 升级到 v0.16.0，并同步修改 usage-notes 的受影响条目与测试 `VENDOR_PIN`。
- 升级的依据：v0.15.0 的严格 YAML 与 MCP 工具名、v0.16.0 的报告格式与技能安装名
  都与落成/跑测相关；继续锁 0.14 会让落成配置与实机 CLI 行为不一致。

### 5.5 `references/评测方案/skill-up/usage-notes.md`

**建议：可能需要修改（多条）；部分需要进一步验证。**

逐条（行号以当前文件为准）：

| 行 | 内容 | 版本影响 | 建议 |
|:---:|:---|:---|:---|
| 5 | 锁定 v0.14.0 | CLI 0.16.0、参考 0.15.0 | **可能需要修改**（见 5.4） |
| 11 | 版本不一致时标“待确认” | 当前正处在这种情况下 | **环境限制**：涉及时应标待确认 |
| 38 | 铺夹具跳过 `.` 开头文件/目录 | 未找到 0.13–0.16 的对应实现变更；`internal/runtime/none.go:154-180` 的 `UploadDir` 未见过滤 | **需要进一步验证**（该条来自 v0.12.0 实测） |
| 45 | 用例层写 `skills` 不报错、静默丢掉 | v0.15.0 起 `KnownFields(true)`，`CaseConfig` 无 `skills` 字段 | **可能需要修改**；错误文本**需要进一步验证** |
| 79 | MCP 工具名写 `server::tool` | v0.15.0 文档改为 `mcp__<server>__<tool>`；`tool_called` 精确匹配 | **可能需要修改**；实际转录名**需要进一步验证** |
| 82 | `pass_threshold` 默认值“没试过” | 源码确认默认 0.7，四版本一致 | **无需修改**（可补充事实） |
| 83 | 报告格式要显式列 | v0.16.0 起未知格式报错；json/html 写法安全 | **无需修改**（可补充） |
| 84 | 判官回话要能直接当 JSON 读 | 默认未变；v0.15.0 起可选 file 模式 | **无需修改**（可补充） |
| 86 | 相对 `--output-dir` 0.14.0 起可用 | 0.15/0.16 未变 | **无需修改** |
| 95 | `setup_steps` 是批次级、用例层没有该字段 | 字段事实仍成立；v0.15.0 起写错层从静默变为报错 | **可能需要修改**（同第 45 行） |
| 第 43 行（第三节） | 技能装到 `.claude/skills/<技能名>/` | v0.16.0 起目录名优先用 frontmatter `name` | **可能需要修改**（措辞） |
| 第五节 | `--workspace` 要 `none` + `parallelism 1` | 官方 v0.14.0 文档还要求 benchmark 关闭；不是版本变化 | **可能需要修改**（准确性） |
| 第六节 | `setup_steps` 次序 | 0.15/0.16 未变（`internal/evaluator/evaluator.go` 安装次序仍是 setup → 技能 → 夹具） | **无需修改** |
| 第七节 | 路径退让最多 10 层 | 0.15/0.16 未改 loader 的退让逻辑 | **无需修改** |
| 第四节 | Windows 原生可用 | 0.14 后 Windows 文档无差异；0.16 只加 cleanup | **无需修改**（可补 cleanup） |

注意：`tests/test-case-design/test_example.py` 的 `USAGE_FACTS` 断言了第 45 行的记号
“一条用例一层没有这个字段”。改这一句时保留该记号，否则测试会失败。

### 5.6 `references/文档模板.md` 第 427 行、`references/文档示例.md` 第 294 行

**建议：可能需要修改。**

- 两处都写“同一批默认跑一遍”，与新规则冲突。规则已声明优先，但模板是产出的栏位契约，
  示例是填写范本；保留会继续生成与规则相反的设计稿。
- 改动只需把“默认跑一遍”改成“默认按本仓库跑测规则跑 3 遍”，或将决定权交给规则文件；
  不需要改 `--iteration` 的行为描述（`iteration-N/` 追加语义在四个版本一致）。

### 5.7 `tests/test-case-design/test_example.py`

**建议：无需修改（当前锁定不变时）。**

- 第 69 行 `VENDOR_PIN = "v0.14.0"`；第 346–349 行检查方案 README 里出现该版本号。
  若升级锁定版本，必须同步改这里，否则测试失败。
- `USAGE_FACTS` 的记号（第 45 行等）是改 usage-notes 时的约束，不改测试则不要动记号。

### 5.8 `evals/translate-docs/test-case-design/` 与 `evals/plain-language/test-case-design/`

**建议：可能需要修改（若按 v0.15+ 重新落成）。**

- `evals/translate-docs/test-case-design/Implementation Specification.md` 第 52 行：
  “`skills`、`environment.setup_steps`、`cases.parallelism`、`cases.defaults` 只认批次那一层；
  配到一条用例那一层不会报错，是默默丢掉的。”
  v0.15.0 起严格解析，这个说法不再成立。
- `evals/plain-language/test-case-design/Implementation Specification.md` 第 51 行：
  “`skills` 只能配在 `eval.yaml` 那一层，一条用例一层配不了。”
  前半句仍成立；若补充“写错层会报错”，与 v0.15+ 一致。
- `evals/translate-docs/...` 第 66 行有 `pass_threshold: 1.0`，与新规则一致，无需修改；
  `evals/plain-language/...` 的规格里没有显式的 `pass_threshold`（grep 无命中），
  若按新规则重新落成需要补上。
- 两份规格以及 `evals/` 下五份批次配置都写 `report.formats: [json, html]`；
  本机 skill-up 0.16.0 对五份配置 `validate` 全部通过（见 5.9），无需修改。
- 这些是已经落成的产出文档；如果只是保留历史记录，可以在文档里注明“按 v0.14 落成”；
  若要重新落成，应改这两句。

### 5.9 `checks/verify.d/90-test-case-design.sh`、`checks/verify.d/25-rules-sync.sh`

**建议：无需修改。**

- `90-test-case-design.sh` 跑 `tests/test-case-design/test_*.py`；本机装了 `skill-up` 时，
  还会对 `evals/*/*.yaml` 逐份跑 `skill-up validate`（第 57–64 行）。它不跑评测、不碰网络。
- 本次用本机 `skill-up 0.16.0` 对这五份配置实跑 `validate`：全部通过
  （plain-language 7 例、eval-no-skill 2 例、token-counter 9 例、eval-clean-machine 1 例、
  translate-docs 11 例），只带正常的“`SKILL.md` 10 层内没找到、退到上一层”警告。
  因此 v0.15+ 的严格解析没有让这条检查链失败。
- `25-rules-sync.sh` 已把 `skill-up-run-pass-criteria.md` 纳入双副本一致性检查；
  本次没有改动规则文件，检查不受影响。

## 6. 建议分类汇总

### 无需修改

- `plugin/rules/skill-up-run-pass-criteria.md`（行为在 0.13–0.16 一致）。
- `plugin/skills/test-case-design/SKILL.md`（不锁版本、分工未变）。
- `tests/test-case-design/test_example.py`（当前锁定不变时）。
- `checks/verify.d/90-test-case-design.sh`、`25-rules-sync.sh`（90 会对五份批次配置跑
  `skill-up validate`；本机 0.16.0 实测全部通过）。
- usage-notes 第 82、83、84、86 行（结论仍成立，可选补充）。
- usage-notes 第四、六、七节（Windows、setup_steps 次序、路径退让均未变）。

### 可能需要修改

- `plugin/skills/test-case-design/README.md` 第 49 行（跑一遍 vs 跑 3 遍）。
- `references/文档模板.md` 第 427 行、`references/文档示例.md` 第 294 行（同上）。
- `references/评测方案/skill-up/README.md` 第 12 行（版本锁定）。
- usage-notes 第 5、45、79、95 行，第三节技能安装名，第五节 `--workspace` 限制。
- `evals/translate-docs/...` 第 52 行、`evals/plain-language/...` 第 51 行（若重新落成）。

### 需要进一步验证

- v0.15+ 在用例层写 `skills` / `setup_steps` 的确切报错文本与触发范围
  （源码与测试只证明“未知字段会失败”，没有实跑这两个字段）。
- MCP 工具在 Claude Code transcript 中的实际名字（`mcp__server__tool` vs `server::tool`）。
- 第 38 行“铺夹具跳过点文件”在 0.13–0.16 是否仍复现（源码未找到对应过滤）。
- `judge.output.mode: file` 在 `/skill-upper` v0.15/v0.16 参考文档中是否有说明
  （未找到；只在上游 docs 与 `internal/judge/README.md`）。
- v0.16.0 `--cleanup-sessions` 对 Claude Code 会话目录的实际删除行为（只有源码与文档）。

### 环境限制

- 本机 CLI `0.16.0`，技能锁定 `0.14.0`，`/skill-upper` 参考文档内容 `0.15.0`；
  三者不一致，任何“实跑结论”都应按 usage-notes 自己的规则标“待确认”。
- 本次遵守只读约束，未运行 skill-up 评测、未运行上游 Go 代码、未运行构建工具；
  只运行了本机 `skill-up 0.16.0 validate`（只读配置、不写文件、不碰网络）核对
  `evals/` 下五份批次配置。评测与判官相关的运行时结论仍来自源码、测试与文档，不是实跑。
- 本机为 Windows 11 + Git Bash；上游 Go 1.26 源码构建要求不影响预编译 CLI。

## 7. 未解决的缺口

1. **严格解析的具体错误文本**：`KnownFields(true)` 与 `CaseConfig` 字段表足以推断
   用例层写 `skills` 会失败，但没有实跑确认错误句（`field skills not found` 或类似）。
2. **MCP 转录名**：v0.15.0 文档说 `mcp__<server>__<tool>`，usage-notes 的实跑记录说
   `server::tool`；两者哪个是实际 transcript 值，本次没有 MCP 服务可跑，未验证。
3. **点文件过滤的落点**：usage-notes 第 38 行来自 v0.12.0 实测；0.13–0.16 的
   `internal/runtime/none.go` `UploadDir` 未见过滤。可能是别的层（upload 工具、夹具选择）
   或已被修复；未实跑。
4. **`judge.output.mode` 的参考文档覆盖**：v0.15.0/0.16.0 的
   `skills/skill-upper/references/` 未写该字段（`eval-yaml.md` 无差异、`judge-types.md`
   只改 MCP 名），与官方 `docs/guide/writing-evals.md` 不同步。
5. **`report.formats` 与 `run --format` 的完整允许值**：官方文档说 `run --format` 只
   `junit` / `html`，`report.formats` 允许 `json` / `junit` / `html`；`json` 在 run 中是
   no-op。v0.15.0 没有 `report.formats` 校验（静态读源码），但未实跑该版本确认。
6. **v0.13.0 release 正文**：只读取了仓库 CHANGELOG，没有抓取 GitHub Release 页面正文；
   Release 页 URL 已列在 `sources.md`。
7. **0.14 对 `--iteration` 退出码的逐版本实跑**：源码结构在 0.13/0.14/0.15/0.16 一致，
   但没有实跑四个版本的二进制验证。
8. **本机 `/skill-upper` 的安装来源**：内容匹配 v0.15.0，CLI 0.16.0；无法从安装目录
   判断是哪个安装器、何时写入，因此不能把本机状态当作技能发布状态。

## 8. 检索范围

- 读取的 tag：v0.13.0、v0.14.0、v0.15.0、v0.16.0（完整仓库树；v0.16.0 共 604 个文件）。
- 读取的文档：CHANGELOG、README、README.zh、cli-reference、writing-evals、windows、
  user-config、skill-upper SKILL.md 与 references（eval-yaml、judge-types、cli、install）。
- 读取的源码目录：internal/config、internal/judge、internal/evaluator、internal/runner、
  internal/cli、internal/runtime、internal/agent、internal/credential、internal/compare。
- 读取的测试：internal/config/loader_test.go、internal/runner/workspace_options_test.go、
  internal/judge 相关测试、e2e/contract_test.go（仅检索）。
- 没有读取：GitHub Actions 工作流细节、Docker/OpenSandbox 运行时实现细节、
  Codex/Qoder 适配器的完整实现、DSH/Codex 插件目录、文档站前端。
  这些与 test-case-design 的 claude_code 落成关系较远；若后续要扩展到多引擎，
  需要补读。

## 9. 面向 test-case-design 的特征与限制清单（2026-12-06 补查）

本节是 2026-12-06 的补查结果，按「设计测试用例时能不能用」的角度重新整理，
供阶段 2、阶段 3 改文档时直接取用。目标版本仍是 `v0.16.0`。

**版本决策（用户 2026-12-06 确认）**：保持锁定 `v0.16.0`，不追随未发布的 `main`。
本机 `skill-up 0.16.0` 不包含 9.3、9.4 两节的内容，那两节只作记录，等上游发布
带版本号的版本后再吸收。

### 9.1 v0.16.0 可补充的新能力

| 能力 | 对设计用例的意义 | 证据 |
|:---|:---|:---|
| mock fixture 的 `tools` map（`response`、`description`、`input_schema`；旧 `tool_responses` 仍可用） | 不必起真实 MCP 服务就能测「技能怎么用某个工具」；第 5.5 节第 79 行「没有可用的 MCP 服务可跑」这条限制可以放开 | 第 3.3 节；`skills/skill-upper/references/eval-yaml.md` 新增一行；`internal/mcp/mock_server.go` 的 `mockedToolDefinitions` |
| mock 响应的参数模板与字段校验：响应里写 `{{ params.<路径> }}` 或 `{{ params.<路径> \| default: 'x' }}` 会替换成这次调用的参数；响应对象有 `default` 键时取 `default`；同一工具不能同时写在 `tools` 与 `tool_responses`；未知字段直接报错并列出支持字段 `description`、`input_schema`、`response` | 「工具按参数返回不同内容」的用例不用另写脚本；fixture 写错字段在启动时就失败，不会静默忽略 | `internal/mcp/mock_server.go` 的 `mockedToolDefinitions`，`genericMockServerScript` 里的 `selectResponse` 与 `render` |
| mock 模式的边界：只支持 stdio，不接受 `endpoint`、`command`、`args` 和非 stdio 的 `transport`；内置 `filesystem` 一个 mock 服务（`list_directory`、`read_file`、`write_file`） | 设计稿里 mock MCP 的配置写法有明确边界；需要 HTTP 类 MCP 的用例不能走 mock | `internal/mcp/mock_server.go` 的 `buildMockedRuntimeServerConfig`、`buildMockedServerScript`、`filesystemMockServerScript` |
| `--cleanup-sessions` / `environment.cleanup_sessions`（默认关） | 反复跑同一批时可清 Claude Code 会话目录；设计稿要写明默认不删，`--no-delete` 优先，外部工作区不删 | 第 3.3 节；`internal/config/schema.go:42-46`；`internal/cli/run.go:125`（flag 定义）、`425-431`（读取与覆盖规则） |
| 多轮 `post_condition` 修复：最后一轮 `on_fail: skip_remaining` 失败仍进入判官 | 多轮用例的判据可以依赖这个行为 | 第 3.3 节；`internal/evaluator/multiturn.go` |
| 用例级 judge 缺 `type`：打警告并继承 eval judge，不报错 | 第 5.5 节第 81 行「判官整块写在一层」的建议仍然安全 | 第 3.3 节；`internal/config/validator.go:638` |

### 9.2 v0.16.0 已反转的限制（现有文档写错）

| 文档现在写的 | v0.16.0 的实际行为 | 位置 | 证据 |
|:---|:---|:---|:---|
| 配错位置不会有提示，多出来的字段默默丢掉 | v0.15.0 起未知字段在 `validate` 与 `run` 直接失败，带字段名与行号；不用再靠人记字段层级 | `usage-notes.md` 第 45、95 行 | 第 3.2 节；`internal/config/loader.go:181`；`internal/config/loader_test.go:1091-1205` 断言了报错文本——case 文件是 `line 4: field judgez not found`，eval.yaml 是 `field judgez not found`，`<<` 合并键与合并别名里的未知字段同样报出 |
| MCP 工具名写 `server::tool` | v0.15.0 起官方示例是 `mcp__github__create_pull_request`，并写明 `tool_called` 精确匹配、Claude Code / Codex / Qoder CLI 把 MCP 工具记成 `mcp__<server>__<tool>`。`usage-notes.md` 第 79 行「不是 `mcp__server__tool` 那种写法」在 v0.16.0 是反的 | `usage-notes.md` 第 79 行 | 第 3.2 节；v0.16.0 `skills/skill-upper/references/judge-types.md:27,37`（v0.14.0 同一文件第 27 行是 `github::create_pull_request`，没有第 37 行那句）；`internal/judge/rule_based.go:324-331`（精确匹配）；`internal/agent/claude_code.go:1163`（工具名从 `tool_use` 的 `name` 原样取用）；`internal/mcp/mock_server.go` 的 `describeTool`（mock 服务原样返回 fixture 键名，`mcp__<server>__` 前缀由 Claude Code 加） |
| 报告格式要显式列，不列就不出 | v0.16.0 起只接受 `json` / `junit` / `html`，其他值报错，不再静默跳过 | `usage-notes.md` 第 83 行 | 第 3.3 节；`internal/config/validator.go:449-463` |
| 技能装到 `.claude/skills/<技能名>/` | v0.16.0 起目录名优先用 `SKILL.md` frontmatter 的 `name`，不是合法目录名才退回源目录名；两个技能同目录会被拒绝 | `usage-notes.md` 第 43 行 | 第 3.3 节；`internal/runtime/runtime.go:238-247` |
| `pass_threshold` 不写时的默认值没试过 | 源码确认默认 `0.7`，四个版本一致，可以写成确定值 | `usage-notes.md` 第 82 行 | 第 4.3 节；`internal/judge/agent_judge.go:24-25` |

### 9.3 main 上未发布的新能力（26 个提交，v0.16.0 之后）

来源：`C:/Study/skill-up/CHANGELOG.md` 第 8-129 行的 `Unreleased` 段，
提交范围 `git rev-list v0.16.0..main` 共 26 个。已核对源码入口。

| 能力 | 对设计用例的意义 | 证据 |
|:---|:---|:---|
| `skill-up validate --skill <目录>`：检查 frontmatter 的 `name`、`description` 非空，正文引用的 `references/`、`assets/`、`scripts/` 路径是否存在于磁盘；`--uncited` 报告正文到不了的文件，`--strict` 把警告变失败 | 正好补上第 5.5 节第 39 行「不补的代价是判据静默落空」——评测前就能查出被测技能的引用路径写错 | `CHANGELOG.md:36-53`；`internal/cli/validate.go:18,26-31,80-123` |
| mock 工具 `is_error: true`：返回 MCP 的 `isError` | 可以设计「工具跑了但失败，技能怎么处理」的用例，以前做不到 | `CHANGELOG.md:12-15`；`internal/mcp/mock_server.go:73,81,93,107-111,200`（main 行号）。v0.16.0 的 `is_error` 只出现在 transcript 解析里（`internal/agent/claude_code.go:1179`，把 `tool_result` 的 `is_error` 读成工具结果状态），那是 Claude Code 报出来的结果，不是 mock fixture 的配置项 |
| `judge_context` 记录判官引擎、provider、model（引擎报出模型时另记 `observed_model`） | 判官与被测用同一个模型时会偏袒自己，以前从报告里分不出来 | `CHANGELOG.md:17-26`；main 相对 v0.16.0 在 `buildContextMetadata` 里新增 `metadata.Engine` / `Provider` / `Model` / `ObservedModel` 四行。v0.16.0 的 `JudgeContext` 只有判官材料元数据（profile、manifest），没有这四个字段 |
| `environment.agent_home: temporary`：每条用例、每个对照臂、每次重试各用一份临时 home；默认仍是 `inherited` | 用例之间不再互相污染本机用户级设置、技能与会话状态 | `CHANGELOG.md:28-34`；`internal/config/schema.go:30`；`internal/runtime/isolated_home.go:9` |
| 空判据被拦：没有任何判据（无判官规则、无 `expect`、无 `post_condition`）的用例被点名警告；写了匹配器但没填值（如 `output_contains: {all: []}`）直接被拒 | 以前这两种情况都会「什么都没检查就通过」，现在 `validate` 会拦 | `CHANGELOG.md:68-72,89-99`；`internal/config/validator.go:340-353,376-407,719` |

### 9.4 main 上未发布、已反转的限制

| 文档现在写的 | main 的实际行为 | 位置 | 证据 |
|:---|:---|:---|:---|
| 留下的工作区在系统临时目录里（`skill-up-<随机数>` 那一层） | 自动建的本地工作区改到 `<系统临时目录>/skill-up-*/workspace/`，父目录是运行目录，清理时整层删掉；显式 `--workspace` 不变 | `usage-notes.md` 第 73 行 | `CHANGELOG.md:57-60` |
| （未记录） | `context.repo_fixture` 指向文件而非目录现在报 `repo_fixture "<路径>" is not a directory`；以前 OpenSandbox 报上传成功但什么都没复制，用例在没有夹具内容的情况下跑完。目录符号链接现在能正确复制 | 夹具相关说明 | `CHANGELOG.md:81-88` |
| （未记录） | `agent_judge` 把评审材料当证据不当指令：被测输出里伪造的 `## Required Output Contract` 之类不能再劫持判官；响应格式示例改成 `"passed": null` | 判官相关说明 | `CHANGELOG.md:73-80` |

另有几条与本技能关系较远的 main 修复，只作记录：`--dry-run` 打印计划执行数
（用例 × 配置 × 迭代）并拒绝负 `--iteration`（`CHANGELOG.md:64-67`；
`internal/cli/run.go:126,157-167,251-254`）；原生 Windows 的 `none` runtime
环境变量名大小写不敏感（`CHANGELOG.md:113-118`）；Docker 与 OpenSandbox 的
工作区文件判据改读沙箱内实际工作区（`CHANGELOG.md:109-112`）；畸形的
`--include-case-name` / `--exclude-case-name` glob 现在报错（`CHANGELOG.md:127-128`）；
Codex 输入 token 不再重复计数，旧版本存下的基线可能偏低（`CHANGELOG.md:119-124`）。

### 9.5 本节未验证的部分

- 9.1 至 9.4 全部来自 `CHANGELOG` 与源码静态核对，没有运行任何评测。
- 9.3、9.4 的内容本机 `skill-up 0.16.0` 不包含，不能在本机验证。
- 第 7 节三个缺口的现状（2026-12-06 阶段 1 实跑之后，完整记录见
  `pages/09-stage1-runtime-evidence.md`）：
  - 严格解析的精确错误文本：**已实跑证实**。七份配置全部按源码预期报错，
    加载期是 `yaml: unmarshal errors:` 加 `line N: field X not found in type <Go 类型名>`，
    校验期是 `validation failed: validation errors:` 加列表项。
  - MCP transcript 实际名称：未实跑。官方 `judge-types.md:37` 的陈述加源码两侧一致，
    足以支撑文档措辞。
  - 点文件过滤落点：**已实跑推翻** `usage-notes.md` 第 38 行。v0.16.0 的 `type: none`
    铺夹具不跳过点文件，四个点文件全部进了工作区；反向对照实验确认 `files_exist`
    判据能判出 FAIL。

### 9.6 v0.16.0 源码逐条核对（2026-12-06）

第 3 至 8 节与 `sources.md` 的行号是研究阶段记的，本次在
`.tmp/research/skill-up-version-diff/versions/v0.16.0/` 上逐条重新核对。
结论全部成立；下列行号与原记录有偏差，以本节为准（偏差不影响结论）。

| 引用 | 原记录 | v0.16.0 实际 |
|:---|:---|:---|
| `internal/config/loader.go` 严格解析 | 181-182 | 181（单行 `decoder.KnownFields(true)`） |
| `internal/config/loader_test.go` 未知字段测试 | 1108-1124、1201-1237 | 1091-1205（`TestLoader_RejectsUnknownTopLevelKeys`）、1206-1233（`TestLoader_StrictNestedFieldsAndMergedPresence`）、1234 起（`TestLoader_StrictEvalFieldsAndMergedPresence`） |
| `internal/config/schema.go` `JudgeOutputConfig` | 175-182 | 176 起 |
| `internal/config/validator.go` `pass_threshold` 校验 | 486 | 491 |
| `internal/config/validator.go` `report.formats` 校验 | 449-467 | 449（函数注释）、457、463 |
| `internal/config/validator.go` 用例 judge 缺 `type` 警告 | 621-639 | 638 |
| `internal/judge/rule_based.go` `tool_called` 精确匹配 | 323-331 | 324（函数）、331（比较） |
| `internal/judge/rule_based.go` `tool_not_called_in_turn` | 605-615 | 602 起 |
| `internal/runtime/runtime.go` `DirName` | 228-247 | 238（注释）、241（函数） |
| `internal/agent/skill.go` 排除 `evals/` | 56-62 | 60 |
| `internal/agent/claude_code.go` `CleanupSessionDir` | 664-667 | 667 |
| `internal/cli/run.go` `--cleanup-sessions` | 124 | 125（flag 定义）、425-431（读取） |

本次核对另外确认了四条原记录没写的行为：

- **退出码只有 0 和 1。** `internal/cli/run.go:366-390` 的 `exitStatusError`：有用例是
  ERROR 就打印错误详情并返回 `one or more cases errored`，有 FAIL 返回
  `one or more cases failed`，都没有返回 nil；`cmd/skill-up/main.go:18` 把任何
  error 变成 `os.Exit(1)`。`without_skill` 对照臂的结果不计入退出码。
  所以退出码 1 分不出 FAIL 和 ERROR，要看报告或 stderr。
- **skipped 判官只在多判官时记录。** `internal/evaluator/multi_judge.go:124` 的
  `recordSkippedJudges` 开头是 `if !plan.Multi { return }`，单判官配置下不写
  `JudgeResults` 的 skip 记录。
- **`pass_rate` 的算法。** `internal/judge/judge.go:247-286` 的 `NewResult`：
  `total = passed + failed`，`pass_rate = passed / total`；断言 `Passed` 为 false
  就计入 failed，`skipped` 的断言也计入；一条断言都没有时 `pass_rate` 取 1.0
  （源码注释写的是 vacuous pass）。
- **`claude_code.go` 里两处 `tool_use` 用途不同。** 第 1106 行把工具名渲染成
  `[tool: <名字>]` 拼进给人看的文本；第 1163 行在 `extractToolMessagesFromContent`
  里构造 `transcript.Message` 的 `ToolCallInfo.Name`，`tool_called` 匹配比的是后者。
- **铺夹具不跳过点文件，与 `usage-notes.md` 第 38 行的实测记录矛盾。** v0.12.0、
  v0.13.0、v0.16.0 三个版本的 `NoneRuntime.UploadDir` 逐字相同：`filepath.Walk`
  遍历源目录，每个文件 `os.ReadFile` 后 `os.WriteFile` 到工作区，没有任何按名字前缀
  的跳过；`repoFixtureUploader.Upload` 也只是直接调 `rt.UploadDir(ctx, fixtureSource, ".")`，
  调用侧没有过滤。`OpenSandboxRuntime` 的 `collectUploadItems` 只跳过 `rel == "."`
  （源目录自身），同样不跳过点文件；`DockerRuntime` 交给 `docker cp <src>/. <ctr>:<dst>`，
  行为由 Docker 决定，源码看不出来。
  `usage-notes.md` 第 38 行写的是「铺夹具会跳过名字以 `.` 开头的文件与目录……一份都没
  铺进工作区（2026-10-02 实测，skill-up v0.12.0）」。四个版本的源码都不支持这个说法。
  **2026-12-06 实跑已推翻这一条**：v0.16.0 的 `type: none` 铺夹具不跳过点文件，
  `.claude/rules/x.md`、`pages/.gitkeep`、`.dotfile`、`normal.txt` 四个文件全部进了
  工作区，三遍全 PASS；反向对照实验确认 `files_exist` 判据能判出 FAIL。
  记录见 `pages/09-stage1-runtime-evidence.md` 第 2 节。
  v0.12.0 的实测记录为什么与源码不符，本次没有查。

