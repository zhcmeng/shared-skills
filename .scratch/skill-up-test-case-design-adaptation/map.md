# 地图：skill-up v0.16.0 适配 test-case-design

Label: wayfinder:map

## Destination

形成 `/shared-skills:test-case-design` 面向 `skill-up v0.16.0` 的适配决策清单：明确哪些正式文件需要修改、哪些保持不变、哪些结论必须先实跑验证。当前阶段只做决策，不修改技能、规则、测试或版本号。

## Notes

- 目标对象：`plugin/skills/test-case-design/`、其评测方案与参考文档、相关 `evals/`、`tests/`、`checks/`，以及 `plugin/rules/skill-up-run-pass-criteria.md`。
- 目标版本：`skill-up v0.16.0`，不追随未发布的 `main`。
- 主要证据：`.tmp/research/skill-up-version-diff/`，其中保存了官方仓库四个 tag 的静态副本、来源、变更记录和影响分析。
- 本机状态：`skill-up --version` 为 `0.16.0`；`C:\Study\skill-up` 已更新到官方仓库最新 `main`，并保留原有 `origin`。
- 适配判据：只把有官方源码或文档证据支持的变化定为修改项；静态证据不足的内容单独标记为“待验证”。
- 验收边界：配置 `validate`、目标技能测试、相关仓库检查，以及在认证条件允许时的一次代表性 `skill-up run --iteration 3`；认证或引擎缺失应单独记为环境阻塞。

## Decisions so far

- 本轮只做决策，不执行正式文件修改；见 [确定适配目标与工作边界](issues/01-confirm-target-and-scope.md)。
- 适配目标锁定 `skill-up v0.16.0`，只纳入有官方证据的版本变化；见 [锁定版本与证据范围](issues/02-lock-version-and-evidence.md)。
- 内部说明与跑测规则冲突纳入适配决策，验证工作按四类验收标准执行；见 [确定内部一致性与验收标准](issues/03-confirm-consistency-and-acceptance.md)。

## Not yet specified

以下事实需要在实施前或实施中验证，但不阻塞当前适配决策；在得到运行证据前，不把它们写成确定行为：

- MCP 工具名在实际 Claude Code transcript 中的最终写法。
- 用例层误写 `skills`、`setup_steps` 时的精确错误文本和触发范围。
- 点文件是否仍会被夹具上传逻辑跳过。
- `judge.output.mode: file` 是否需要补入本机 `/skill-upper` 的参考文档。

## Out of scope

- 不修改上游 `alibaba/skill-up` 源码。
- 不把 `skill-up` 的 `main` 当作适配目标。
- 不在本轮运行完整模型评测，不在没有认证条件时伪造运行结果。
- 不顺手升级与 `test-case-design` 无关的技能或规则。
