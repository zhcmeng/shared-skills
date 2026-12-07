# 锁定版本与证据范围

Type: research
Status: resolved
Blocked by: 01

## Question

skill-up v0.13.0 到 v0.16.0 的哪些变化足以成为本次适配依据？目标版本是否锁定 v0.16.0，并只把有官方源码或官方文档证据支持的变化纳入确定修改项？

## Answer

目标版本锁定 `skill-up v0.16.0`，不追随未发布的 `main`。确定纳入适配分析的变化有：

1. v0.14.0：新增多判官配置和评分口径变化；Windows 长提示传递修复；相对 `--output-dir` 修复。
2. v0.15.0：新增 `compare`、`judge.output.mode: file`、严格 YAML 未知字段校验、MCP 工具名文档改为 `mcp__<server>__<tool>`、凭据脱敏。
3. v0.16.0：`report.formats` 只接受 `json`、`junit`、`html`；新增 `--cleanup-sessions`；技能安装目录改用 frontmatter `name`；mocked MCP 增加 `tools`；多轮 `skip_remaining` 修复。

对当前仓库的确定分类：

- `plugin/rules/skill-up-run-pass-criteria.md`：无需修改。`--iteration`、汇总行、退出码和 `pass_threshold` 语义在四个版本中一致；本仓库的 3 次运行和 `pass_threshold: 1.0` 是更严格的本地规则，不与上游冲突。
- `plugin/skills/test-case-design/SKILL.md`：无需修改。它不锁版本，职责与落成流程未因四版变化而改变。
- `checks/verify.d/90-test-case-design.sh`、`25-rules-sync.sh`：无需修改；本机 v0.16.0 已对五份批次配置执行只读 `validate`，全部通过。
- `plugin/skills/test-case-design/README.md`、`references/文档模板.md`、`references/文档示例.md`：需要纳入后续修改决策，因为它们写“默认跑一遍”，与本仓库“默认跑 3 遍”的规则冲突。这是内部一致性修正，不是上游版本变更。
- `plugin/skills/test-case-design/references/评测方案/skill-up/README.md` 与 `tests/test-case-design/test_example.py`：需要纳入后续修改决策，因为前者锁定 `v0.14.0`，后者锁定 `VENDOR_PIN = v0.14.0`，而实际 CLI 已是 v0.16.0。
- `usage-notes.md`：至少需要处理 v0.15+ 严格 YAML、MCP 工具名、v0.16 技能安装名和报告格式校验相关条目；点文件过滤、实际 transcript 名称和精确错误文本在 2026-12-06 的阶段 1 中已定论——点文件已实跑并推翻 `usage-notes.md` 第 38 行，错误文本已实跑，transcript 名称按官方 `judge-types.md:27,37` 加源码一致性、未实跑。记录在 `docs/research/skill-up-version-diff/pages/09-stage1-runtime-evidence.md`。

## Evidence

- 官方仓库与 tag：`https://github.com/alibaba/skill-up` 的 `v0.13.0`、`v0.14.0`、`v0.15.0`、`v0.16.0`。
- 本地研究：`docs/research/skill-up-version-diff/notes.md` 第 28-55、150-259、261-390 行。
- 本机版本：`docs/research/skill-up-version-diff/notes.md` 第 425-432 行。
