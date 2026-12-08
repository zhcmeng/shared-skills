# 来源

访问日期 2026-12-06。全部为第一手来源：Alibaba 官方 GitHub 仓库 `alibaba/skill-up` 的 tag、
仓库内文件与本地 Git 操作。未使用博客、二手总结或训练记忆；本机环境信息另标「本机」。

## 仓库与版本

- 官方仓库 — https://github.com/alibaba/skill-up — 2026-12-06
- Tag v0.13.0 — https://github.com/alibaba/skill-up/tree/v0.13.0 — 提交 `6f0a37a`，2026-10-09
- Tag v0.14.0 — https://github.com/alibaba/skill-up/tree/v0.14.0 — 提交 `53f6dae`，2026-10-20
- Tag v0.15.0 — https://github.com/alibaba/skill-up/tree/v0.15.0 — 提交 `ffba903`，2026-11-09
- Tag v0.16.0 — https://github.com/alibaba/skill-up/tree/v0.16.0 — 提交 `c1995ec`，2026-11-17
- Release 页（只引 URL，未抓取正文；版本说明以仓库 CHANGELOG 为准）：
  https://github.com/alibaba/skill-up/releases/tag/v0.13.0 、
  https://github.com/alibaba/skill-up/releases/tag/v0.14.0 、
  https://github.com/alibaba/skill-up/releases/tag/v0.15.0 、
  https://github.com/alibaba/skill-up/releases/tag/v0.16.0

本地副本：`repo/`（完整克隆，`--no-checkout`）；`versions/<tag>/`（`git archive` 导出，
未运行其中任何代码）。两者是上游代码副本，合计约 43 MB，留在本机
`C:/Study/shared-skills/.tmp/research/skill-up-version-diff/`，不随仓库提交；
本目录下的 `pages/` 是从它们摘出的正文与证据。版本元数据见 `pages/07-version-metadata.md`。

## 版本说明与文档

- CHANGELOG — https://github.com/alibaba/skill-up/blob/v0.16.0/CHANGELOG.md — 0.13.0 段第 244 行起、
  0.14.0 段第 191 行起、0.15.0 段第 108 行起、0.16.0 段第 10 行起（以 v0.16.0 文件计）。
  原文副本：`pages/01-changelog-v0.13.0-v0.16.0.md`。
- README — https://github.com/alibaba/skill-up/blob/v0.16.0/README.md
- README.zh — https://github.com/alibaba/skill-up/blob/v0.16.0/README.zh.md
- CLI Reference — https://github.com/alibaba/skill-up/blob/v0.16.0/docs/guide/cli-reference.md
  关键段副本：`pages/03-cli-reference-v0.16-key-sections.md`。
- Writing evals — https://github.com/alibaba/skill-up/blob/v0.16.0/docs/guide/writing-evals.md
  （`judge.output.mode` 第 1629 行起；`SKILL_UP_VARIANT` 第 523 行起）
- Windows guide — https://github.com/alibaba/skill-up/blob/v0.16.0/docs/guide/windows.md
  （v0.14.0 起第 95 行起新增 Git Bash 长提示限制）
- 中文 CLI Reference — https://github.com/alibaba/skill-up/blob/v0.16.0/docs/zh/guide/cli-reference.md
  （`--iteration` 第 31 行）
- skill-upper SKILL.md — https://github.com/alibaba/skill-up/blob/v0.16.0/skills/skill-upper/SKILL.md
- skill-upper eval-yaml 参考 — https://github.com/alibaba/skill-up/blob/v0.16.0/skills/skill-upper/references/eval-yaml.md
  全文副本：`pages/04-eval-judge-docs-v0.16.md`。
- skill-upper judge-types 参考 — https://github.com/alibaba/skill-up/blob/v0.16.0/skills/skill-upper/references/judge-types.md
  全文副本：`pages/04-eval-judge-docs-v0.16.md`；v0.14→v0.15 diff 见 `pages/05-upstream-doc-diffs.md`。
  v0.16.0 第 27 行示例 `name: "mcp__github__create_pull_request"`，第 37 行写明
  `tool_called` 精确匹配、Claude Code / Codex / Qoder CLI 把 MCP 工具记成
  `mcp__<server>__<tool>`；v0.14.0 同一文件第 27 行是 `github::create_pull_request`，
  没有第 37 行那句。
- skill-upper cli 参考 — https://github.com/alibaba/skill-up/blob/v0.16.0/skills/skill-upper/references/cli.md
- skill-upper install 参考 — https://github.com/alibaba/skill-up/blob/v0.16.0/skills/skill-upper/references/install.md

三组相邻版本 diff 的完整 `--stat` 与 `--name-status`：`pages/02-diff-stat-name-status.md`。

## 源码（v0.16.0，行号以本地 `versions/v0.16.0/` 为准）

2026-12-06 逐条重新核对过，下面的行号是核对后的值；核对过程与偏差见
`notes.md` 第 9.6 节。

- `internal/config/loader.go` — 严格 YAML：第 181 行 `decoder.KnownFields(true)`
- `internal/config/loader_test.go` — 未知字段测试：`TestLoader_RejectsUnknownTopLevelKeys`
  第 1091-1205 行（断言报错文本 `line 4: field judgez not found` 与 `field judgez not found`）；
  `TestLoader_StrictNestedFieldsAndMergedPresence` 第 1206-1233 行；
  `TestLoader_StrictEvalFieldsAndMergedPresence` 第 1234 行起
- `internal/config/schema.go` — CaseConfig 第 302-337 行；Environment.CleanupSessions 第 42-46 行；
  JudgeOutputConfig 第 176 行起
- `internal/config/validator.go` — report.formats 校验第 449-463 行；pass_threshold 校验第 491 行；
  用例 judge 缺 type 警告第 638 行；judge.output 校验第 286-289 行
- `internal/judge/agent_judge.go` — 默认阈值 0.7：第 24-25、119 行；通过判定：第 526 行
- `internal/judge/judge.go` — PassRate 计算（`NewResult`，skipped 断言计入 failed 与 total，
  无断言时取 1.0）：第 247-286 行
- `internal/judge/expect.go` — expect 门控失败生成 skipped 断言：第 129 行
- `internal/judge/rule_based.go` — tool_called 精确匹配：第 324-331 行；
  tool_not_called_in_turn：第 602 行起
- `internal/judge/aggregation.go`（v0.14.0 新增）— AllRequiredAggregator
- `internal/evaluator/multi_judge.go` — `recordSkippedJudges`（只在 `plan.Multi` 时记录）：第 124 行
- `internal/cli/run.go` — `--iteration` 第 123 行；`--cleanup-sessions` 第 125 行（flag 定义）、
  第 425-431 行（读取与覆盖规则）；`--output-dir` 默认值第 109 行；
  `exitStatusError` 第 366-390 行
- `cmd/skill-up/main.go` — 退出码 `exitFailure = 1`：第 18 行
- `internal/runner/runner.go` — iteration 循环与汇总第 164-271 行；汇总行格式第 359-424 行
- `internal/runner/workspace_options_test.go` — 汇总行断言第 239 行
  （`case_a: 3 trials, 2 PASS, 1 FAIL -> flaky`）
- `internal/runtime/runtime.go` — SkillConfig.DirName 第 238-247 行；SKILL_UP_VARIANT 第 18-19 行
- `internal/evaluator/evaluator.go` — 技能安装名/冲突检查第 1418-1495 行；
  SKILL_UP_VARIANT 注入第 1319-1334 行；cleanup 第 398-440 行
- `internal/evaluator/multiturn.go` — 多轮状态判定（v0.16.0 修复）第 1002-1055 行
- `internal/evaluator/fixtures.go` — 夹具上传第 28-65 行；apply_diff 临时文件第 215-235 行
- `internal/mcp/mock_server.go` — mock fixture 的 `tools` / `tool_responses` 归一与未知字段报错
  （`mockedToolDefinitions`）；只支持 stdio（`buildMockedRuntimeServerConfig`）；
  响应参数模板 `{{ params.<路径> }}` 与 `default` 键（`genericMockServerScript` 的
  `selectResponse`、`render`）；内置 `filesystem` mock（`filesystemMockServerScript`）
- `internal/agent/skill.go` — 安装排除 `evals/`：第 60 行
- `internal/agent/prompt_delivery.go` — Windows 强制文件传递（v0.14.0）
- `internal/agent/claude_code.go` — CleanupSessionDir 第 667 行；
  `tool_use` 两处：第 1106 行（渲染成 `[tool: <名字>]` 给人看）、
  第 1163 行（`extractToolMessagesFromContent` 构造 `ToolCallInfo.Name`，`tool_called` 比的是这个）；
  `tool_result` 的 `is_error` 读成工具结果状态：第 1179 行
- `internal/credential/credential.go` — v0.15.0 起只记录 `api_key=present`
- `internal/compare/*`、`internal/cli/compare.go` — v0.15.0 新增离线比较

源码摘录汇总：`pages/06-source-evidence.md`。

## 当前仓库（只读检查）

- `C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md`
- `C:/Study/shared-skills/.claude/rules/skill-up-run-pass-criteria.md`
- `C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md`
- `C:/Study/shared-skills/plugin/skills/test-case-design/README.md`
- `C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/README.md`
- `C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`
- `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`
- `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md`
- `C:/Study/shared-skills/plugin/skills/test-case-design/references/实施方案与落成.md`
- `C:/Study/shared-skills/tests/test-case-design/test_example.py`
- `C:/Study/shared-skills/checks/verify.d/90-test-case-design.sh`
- `C:/Study/shared-skills/checks/verify.d/25-rules-sync.sh`
- `C:/Study/shared-skills/evals/translate-docs/test-case-design/Implementation Specification.md`
- `C:/Study/shared-skills/evals/plain-language/test-case-design/Implementation Specification.md`

## 本机环境（非上游来源，仅用于判断版本错位）

- `skill-up --version` 输出 `skill-up version 0.16.0`（2026-12-06）。
- `~/.claude/skills/skill-upper/` 与 v0.15.0 内容逐文件比较（忽略行尾）：
  `SKILL.md`、`references/cli.md`、`references/judge-types.md`、`references/case-yaml.md`、
  `references/install.md`、`README.md` 相同；`references/eval-yaml.md` 与 v0.15.0 相同。

## 2026-12-06 补查：官方 main（v0.16.0 之后，尚未发布）

本机已有官方仓库克隆 `C:/Study/skill-up`（remote `upstream` 指向
`https://github.com/alibaba/skill-up.git`，`main` 在 `4eac9f1`，2026-11-27）。
以下路径与行号均以该克隆为准。

- CHANGELOG `Unreleased` 段 — `C:/Study/skill-up/CHANGELOG.md` 第 8-129 行
  （`is_error` 第 12-15 行；`judge_context` 第 17-26 行；`agent_home` 第 28-34 行；
  `validate --skill` 第 36-53 行；工作区路径第 57-60 行；`--dry-run` 第 64-67 行；
  无判据警告第 68-72 行；判官防注入第 73-80 行；`repo_fixture` 第 81-88 行；
  空匹配器第 89-99 行；其余修复第 100-128 行）
- v0.16.0 段 — `C:/Study/skill-up/CHANGELOG.md` 第 130-241 行
- 提交范围 — `git rev-list --count v0.16.0..main` = 26；
  `git log --oneline --no-merges v0.16.0..main`
- `internal/cli/validate.go` — `--skill` / `--uncited` / `--strict`：第 18、26-31、80-123 行
- `internal/config/schema.go` — `AgentHome`：第 30 行
- `internal/runtime/isolated_home.go` — `IsolatedHome`：第 9 行
- `internal/config/validator.go` — 匹配器识别与空匹配器：第 340-353、376-407 行；
  无判据用例警告：第 719 行
- `internal/judge/agent_judge.go` — main 相对 v0.16.0 在 `buildContextMetadata` 里新增
  `metadata.Engine` / `Provider` / `Model` / `ObservedModel` 四行。v0.16.0 的 `JudgeContext`
  只有判官材料元数据（profile、manifest），第 104、113、524 行在 v0.16.0 已存在，不能当作
  main 新功能的证据
- `internal/mcp/mock_server.go` — `is_error`：第 73、81、93、107-111、200 行
- `internal/cli/run.go` — `--dry-run`：第 126、157-167、251-254 行

未发布部分无法在本机验证：`skill-up 0.16.0` 不包含这些提交。

## 2026-12-06 阶段 1 实跑

实跑记录：`pages/09-stage1-runtime-evidence.md`。实跑配置与原始输出在
`C:/Study/shared-skills/.tmp/skill-up-stage1/`（任务做完删除，不入库）。

- 本机 `skill-up version 0.16.0`（`/c/users/gamez/.local/bin/skill-up`），Windows 11，Git Bash
- `skill-up validate eval.yaml`：七份错误配置加一份基线，输出逐字记在记录第 1 节
- `skill-up run eval.yaml --iteration 3`：点文件夹具主配置，三遍全 PASS
- `skill-up run eval.yaml`：点文件对照配置，FAIL，退出码 1
- 报告：`dotfile-workspace/iteration-1/dotfile-fixture/with_skill/grading.json`、
  `dotfile-control-workspace/iteration-1/dotfile-control/with_skill/grading.json`
