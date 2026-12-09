# 适配目标升到 v0.17.0 与存量产出的边界

Type: grilling
Status: resolved

## Question

适配目标还用 v0.16.0 吗？`evals/` 下已有的产出（七份 `Implementation Specification.md`、六份 `Decision Basis.md` 等）跟不跟着改？`usage-notes.md` 要不要补 v0.17.0 的配置校验？

## Evidence

- 2026-12-08 上游发布 v0.17.0（6 Added、2 Changed、22 Fixed、6 Upgrade notes）；本机当前装的是 0.16.0。
- 提交 `1586858`、`7d219f2` 已把参考资料、规则文件与评测配置的主体适配到 v0.17.0。
- 九份评测配置已带 `environment.agent_home: temporary`；用 0.16.0 跑 `validate` 会报 `yaml: unmarshal errors: line N: field agent_home not found in type config.Environment`，所以本机必须升到 0.17.0。
- 七份规格是历史快照：`90-test-case-design.sh` 头注明写「不查 `evals/` 下的产出」，测试也都是自建 fixture，不读这些文件；改不改不影响检查链。
- 用户 2026-12-08 指出：这类存量不需要管，不属于本次修改范围。

## Answer

- **目标版本 `skill-up v0.17.0`**（2026-12-08 发布；原定 v0.16.0 作废）。本机升到 0.17.0 后重跑九份 `validate`。
- **`evals/` 下的存量产出不改**：七份 `Implementation Specification.md`、六份 `Decision Basis.md`、`evals/translate-docs/eval.yaml` 的注释、`Decision Basis.md` 的小节引用都留原样。旧结构（1.3 跑法块、1.4 成品落点）与旧说法留在存量里，不参与检查，也不随插件发出。评测配置的字段与值也不动（`agent_home: temporary` 等已由 `1586858` 加好）。
- **`usage-notes.md` 补 v0.17.0 的校验与能力**：合并成六条（路径与取值校验、`rule_based` 校验、阈值与重试、`repo_fixture` 必须是目录、mocked MCP 与 `judge.metrics`、`validate --skill`），每条标「（0.17.0 起）」与来源；第二节另补一条 `workspace_diff` 排除框架 prompt 文件。
- **只改技能指导文件**：README、文档模板、文档示例三份；`Implementation Specification.md` 不在此列。
- `plan.md`、`map.md` 中现行目标的版本表述改 0.17.0；已执行阶段与已关闭票里的 0.16.0 是历史记录，保留。

本票的落地设计见 `stages/stage-design-3.md`。
