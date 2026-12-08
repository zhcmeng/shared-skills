# 地图：skill-up v0.17.0 适配 test-case-design

Label: wayfinder:map

## Destination

形成 `/shared-skills:test-case-design` 面向 `skill-up v0.17.0` 的适配决策清单：明确哪些正式文件需要修改、哪些保持不变、哪些结论必须先实跑验证。决策已落成 `plan.md` 的四个阶段——阶段 1、2 已执行，阶段 3、4 按阶段设计与计划执行。

## Notes

- 目标对象：`plugin/skills/test-case-design/`、其评测方案与参考文档、相关 `evals/`、`tests/`、`checks/`，以及 `plugin/rules/skill-up-run-pass-criteria.md`。
- 目标版本：`skill-up v0.17.0`（2026-12-08 发布；原定 v0.16.0，随上游发布升级），不追随未发布的 `main`。
- 主要证据：`docs/research/skill-up-version-diff/`（随仓库提交），其中保存来源、变更记录、影响分析与八份正文摘录；官方仓库五个 tag（v0.13.0 至 v0.17.0）的静态副本与完整克隆合计约 43 MB，留在本机 `.tmp/research/skill-up-version-diff/`，不随仓库提交。
- 本机状态：`skill-up --version` 当前为 `0.16.0`，阶段 3 升到 `0.17.0`；`C:\Study\skill-up` 已更新到官方仓库最新 `main`，并保留原有 `origin`。
- 适配判据：只把有官方源码或文档证据支持的变化定为修改项；静态证据不足的内容单独标记为“待验证”。
- 验收边界：配置 `validate`、目标技能测试、相关仓库检查，以及在认证条件允许时用代表性配置分三遍跑（每遍 `--iteration 0`，逐遍停下看结果，跑法与通过口径见 `plugin/rules/skill-up-run-pass-criteria.md`）；认证或引擎缺失应单独记为环境阻塞。
- 2026-12-08：上游发布 v0.17.0；已由提交 `1586858`、`7d219f2` 把参考资料、规则文件与评测配置适配到 v0.17.0（未走票，属阶段 2 的延伸）；阶段 3 收口剩余不一致。

## Decisions so far

- 本轮只做决策，不执行正式文件修改；见 [确定适配目标与工作边界](issues/01-confirm-target-and-scope.md)。
- 适配目标锁定 `skill-up v0.16.0`，只纳入有官方证据的版本变化；见 [锁定版本与证据范围](issues/02-lock-version-and-evidence.md)。（2026-12-08 目标随上游发布升到 v0.17.0，见 Notes。）
- 内部说明与跑测规则冲突纳入适配决策，验证工作按四类验收标准执行；见 [确定内部一致性与验收标准](issues/03-confirm-consistency-and-acceptance.md)。
- `judge.output.mode: file` 补进 `usage-notes.md`，并入第 84 行那条作为第二种方式；内容按源码写，不实跑，标注未实跑；跑测规则不同步，02 号票「规则无需修改」的结论不变；见 [judge.output.mode: file 要不要写进 usage-notes](issues/04-judge-output-mode-in-usage-notes.md)。（2026-12-08 的 06 号票补了规则文件另两处；`judge.output.mode` 这一点仍不同步。）
- `usage-notes.md` 的来源规则加第三类「当前支持版本的源码分析」，正文写文件名不写行号，行号记维护者文档的核验索引；不引非支持版本（如未发布的 `main`）的源码；见 [usage-notes.md 的来源规则要不要加「当前支持版本的源码分析」](issues/05-usage-notes-source-rule.md)。（2026-12-08 的 08 号票改了写法：正文不写文件名，也不写「未实跑」。）
- 跑测纪律只在规则文件一处：第七份实施方案四块改三块，删「怎么跑、报告落在哪」；规则文件补判据明细字段名与同一批多回怎么分辨两处；见 [跑测纪律放哪、规则文件要不要补](issues/06-run-discipline-and-rule-supplement.md)。
- 跑测纪律不迁进技能（2026-12-09 用户定）：纪律权威仍是规则文件、保留全文与 `paths:`，技能只放指针；两轮辩论另核出并发纪律三份、清 Minor 两份、规则文件抄 `usage-notes.md` 能力事实三处缺口，06 号票与阶段 3 设计的改动清单都没列；见 [跑测纪律要不要迁回 test-case-design 技能](issues/10-run-discipline-migration.md)。
- 适配目标升到 `v0.17.0`，`evals/` 下存量产出不改，`usage-notes.md` 补 v0.17.0 的校验与能力；见 [适配目标升到 v0.17.0 与存量产出的边界](issues/07-target-v0.17-and-stock-outputs.md)。
- `usage-notes.md` 正文不留源码路径、不写「未实跑」，文件名与行号归维护者文档 3.3 的核验索引；见 [usage-notes 的来源标注体例](issues/08-usage-notes-source-notation.md)。
- 本技能只用 `none` runtime，不走 docker 与 OpenSandbox，写进 `usage-notes.md` 开头；见 [评测方案支持哪些 runtime](issues/09-runtime-support-boundary.md)。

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
