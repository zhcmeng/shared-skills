# 地图：test-case-design 与 skill-up / skill-upper 的分工清理

Label: wayfinder:map

## Destination

把 `/shared-skills:test-case-design` 收缩成只出文档的设计技能，把 skill-up 的全部事实与操作交还 `skill-upper`；同时修好 skill-up 一个真实的 bug（判官可能读到被测的会话文件）。终点是：两个技能职责清楚、互不冗余，规则文件不再需要，本机与离线包都能用上新版。

## Notes

- 目标对象：`plugin/skills/test-case-design/`、`plugin/rules/skill-up-run-pass-criteria.md`，以及 `C:\Study\skill-up` 仓库里的 `internal/agent/`（CLI）与 `skills/skill-upper/`（Agent Skill）。
- 目标版本：工作推进到 `v0.17.2`（2026-12-09），包含上游 `b5f6d93` 及之前的全部提交。
- 两个仓库要分清：`shared-skills`（本仓库，技能与规则）与 `skill-up`（用户的 fork `zhcmeng/skill-up`，CLI 与 skill-upper 的源头）。
- 本机 `skill-up` 已编译安装为基于 `be783e8` 的构建，含会话查找修复。
- 主要证据：`docs/research/skill-up-version-diff/`（随仓库提交）；`C:\Study\skill-up` 源码可直接对照。
- 适配判据：只把有官方源码或文档证据支持的变化定为修改项；静态证据不足的内容单独标记为「待验证」。
- 2026-12-09 的重要转向：运行与配置知识全部迁进 `skill-upper`；`test-case-design` 只出文档。此前 12、13、14 号票与阶段 3 设计的部分结论作废，见 [把「如何运行、如何配置」迁到 skill-upper](issues/17-migrate-runtime-config-to-skill-upper.md)。

## Decisions so far

- 本轮只做决策，不执行正式文件修改；见 [确定适配目标与工作边界](issues/01-confirm-target-and-scope.md)。（后被实际执行突破，见阶段 2、2.1、2.2。）
- 适配目标锁定 `skill-up v0.16.0`，只纳入有官方证据的版本变化；见 [锁定版本与证据范围](issues/02-lock-version-and-evidence.md)。（目标后升到 v0.17.0，再到 v0.17.2。）
- 内部说明与跑测规则冲突纳入适配决策，验证工作按四类验收标准执行；见 [确定内部一致性与验收标准](issues/03-confirm-consistency-and-acceptance.md)。
- `judge.output.mode: file` 补进 `usage-notes.md`，并入第 84 行那条作为第二种方式；见 [judge.output.mode: file 要不要写进 usage-notes](issues/04-judge-output-mode-in-usage-notes.md)。
- `usage-notes.md` 的来源规则加第三类「当前支持版本的源码分析」；见 [usage-notes.md 的来源规则要不要加「当前支持版本的源码分析」](issues/05-usage-notes-source-rule.md)。（08 号票后来改了写法：正文不写文件名，也不写「未实跑」。）
- 跑测纪律只在规则文件一处：第七份实施方案四块改三块，删「怎么跑、报告落在哪」；见 [跑测纪律放哪、规则文件要不要补](issues/06-run-discipline-and-rule-supplement.md)。（**已被 17 号票推翻**：规则文件整体删除，纪律进 `skill-upper`。）
- 跑测纪律不迁进技能；见 [跑测纪律要不要迁回 test-case-design 技能](issues/10-run-discipline-migration.md)。（**已被 17 号票推翻**：纪律迁进 `skill-upper`。）
- 适配目标升到 `v0.17.0`，`evals/` 下存量产出不改；见 [适配目标升到 v0.17.0 与存量产出的边界](issues/07-target-v0.17-and-stock-outputs.md)。
- `usage-notes.md` 正文不留源码路径、不写「未实跑」；见 [usage-notes 的来源标注体例](issues/08-usage-notes-source-notation.md)。
- 本技能只用 `none` runtime，不走 docker 与 OpenSandbox；见 [评测方案支持哪些 runtime](issues/09-runtime-support-boundary.md)。
- 技能边界维持「指导怎么写、不指导怎么跑」；见 [技能边界要不要改](issues/11-skill-boundary.md)。（17 号票进一步：连落成也交出去。）
- skill-up 垫片只留补充与坑、经验；83 条清理清单见 `issues/12-cleanup-inventory.md`；见 [skill-up 垫片只留补充与坑、经验](issues/12-discipline-duplication.md)。（**清理清单已被 17 号票推翻**：不再逐条清理，改为整体迁移后重写。）
- 配置在生成时定好、运行时不再改：命令行参数允许，改配置文件禁止；见 [配置在生成时定好、运行时不再改](issues/13-config-fixed-at-generation.md)。（结论仍成立，但落点从规则文件改为 `skill-upper` 的 `references/run-discipline.md`。）
- 生成阶段怎么定值：并发用现有三个判据；超时新配置用默认 300、存量不动；`pass_threshold` 写死 `1.0`；第七份「说明」块担起定死职责；见 [配置值在生成阶段怎么估准](issues/14-config-values-at-generation.md)。（结论仍成立，落点同上。）
- 判官与被测会话相撞在 v0.17.0 **没有解决**：两者共用同一 runtime、workspace、home，会话文件按 mtime 取最新；0.14.0 起隔离能力反被移除；见 [判官与被测会话相撞在 0.17.0 是否已解决](issues/15-judge-session-collision.md)。
- 技能侧不做拆分规避（3 万字节生成阶段算不出来；按判据条数拆会破坏连贯性），改为修上游；见 [判官与被测会话相撞在 0.17.0 是否已解决](issues/15-judge-session-collision.md) 的补充节。
- 上游修复方案与实施：`findAgentSessionJSONL` 加 `sessionID` 参数按 id 精确查；已由阶段 2.1 落地并推送到 `zhcmeng/skill-up`，版本 `v0.17.1`；见 [上游按 session id 查会话文件，而不是取最新一份](issues/16-upstream-session-id-lookup.md)。
- **运行与配置知识全部迁进 `skill-upper`，`test-case-design` 只出文档**：新增 `references/runtime-behavior.md`、`landing.md`、`run-discipline.md` 三份（**不含 `check_landing.py`——它留在设计侧，见 17 号票补充**）；规则文件删除；接口是第七份文档（保留多方案结构）；见 [把「如何运行、如何配置」迁到 skill-upper](issues/17-migrate-runtime-config-to-skill-upper.md)。

## Not yet specified

（暂无。原有三条运行时事实已在 2026-12-06 的阶段 1 实跑中定论，记录在
`docs/research/skill-up-version-diff/pages/09-stage1-runtime-evidence.md`。）

## Out of scope

- 不向上游 `alibaba/skill-up` 发任何东西（issue、PR）；改动只留在 `zhcmeng/skill-up` 这个 fork。
- 不做 per-judge 文件系统隔离（上游 #308）及其它与会话查找无关的上游改进。
- 不在本轮运行完整模型评测，不在没有认证条件时伪造运行结果。
- 不顺手升级与 `test-case-design` 无关的技能或规则。
- 不替换本机已安装的 `skill-upper`（用户 2026-12-09 定）；只打离线包。
