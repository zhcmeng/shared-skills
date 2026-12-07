# 地图：skill-up v0.16.0 适配 test-case-design

Label: wayfinder:map

## Destination

形成 `/shared-skills:test-case-design` 面向 `skill-up v0.16.0` 的适配决策清单：明确哪些正式文件需要修改、哪些保持不变、哪些结论必须先实跑验证。当前阶段只做决策，不修改技能、规则、测试或版本号。

## Notes

- 目标对象：`plugin/skills/test-case-design/`、其评测方案与参考文档、相关 `evals/`、`tests/`、`checks/`，以及 `plugin/rules/skill-up-run-pass-criteria.md`。
- 目标版本：`skill-up v0.16.0`，不追随未发布的 `main`。
- 主要证据：`docs/research/skill-up-version-diff/`（随仓库提交），其中保存来源、变更记录、影响分析与八份正文摘录；官方仓库四个 tag 的静态副本与完整克隆合计约 43 MB，留在本机 `.tmp/research/skill-up-version-diff/`，不随仓库提交。
- 本机状态：`skill-up --version` 为 `0.16.0`；`C:\Study\skill-up` 已更新到官方仓库最新 `main`，并保留原有 `origin`。
- 适配判据：只把有官方源码或文档证据支持的变化定为修改项；静态证据不足的内容单独标记为“待验证”。
- 验收边界：配置 `validate`、目标技能测试、相关仓库检查，以及在认证条件允许时的一次代表性 `skill-up run --iteration 3`；认证或引擎缺失应单独记为环境阻塞。

## Decisions so far

- 本轮只做决策，不执行正式文件修改；见 [确定适配目标与工作边界](issues/01-confirm-target-and-scope.md)。
- 适配目标锁定 `skill-up v0.16.0`，只纳入有官方证据的版本变化；见 [锁定版本与证据范围](issues/02-lock-version-and-evidence.md)。
- 内部说明与跑测规则冲突纳入适配决策，验证工作按四类验收标准执行；见 [确定内部一致性与验收标准](issues/03-confirm-consistency-and-acceptance.md)。
- `judge.output.mode: file` 补进 `usage-notes.md`，并入第 84 行那条作为第二种方式；内容按源码写，不实跑，标注未实跑；跑测规则不同步，02 号票「规则无需修改」的结论不变；见 [judge.output.mode: file 要不要写进 usage-notes](issues/04-judge-output-mode-in-usage-notes.md)。
- `usage-notes.md` 的来源规则加第三类「当前支持版本的源码分析」，正文写文件名不写行号，行号记维护者文档的核验索引；不引非支持版本（如未发布的 `main`）的源码；见 [usage-notes.md 的来源规则要不要加「当前支持版本的源码分析」](issues/05-usage-notes-source-rule.md)。

## Not yet specified

原列的三条事实已在 2026-12-06 的阶段 1 实跑中定论，记录在
`docs/research/skill-up-version-diff/pages/09-stage1-runtime-evidence.md`：

- MCP 工具名在 transcript 里的写法：未实跑。官方 `judge-types.md:27,37` 写明是
  `mcp__<server>__<tool>` 且精确匹配，源码两侧一致，足以支撑文档措辞。
- 用例层误写 `skills`、`setup_steps` 的错误文本：已实跑。加载期报
  `yaml: unmarshal errors:` 加 `line N: field X not found in type config.CaseConfig`。
- 点文件是否被夹具上传跳过：已实跑，**推翻了 `usage-notes.md` 第 38 行**。
  v0.16.0 的 `type: none` 不跳过点文件。

## Out of scope

- 不修改上游 `alibaba/skill-up` 源码。
- 不把 `skill-up` 的 `main` 当作适配目标。
- 不在本轮运行完整模型评测，不在没有认证条件时伪造运行结果。
- 不顺手升级与 `test-case-design` 无关的技能或规则。
