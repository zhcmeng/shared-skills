# 地图：修单条 TC 时不再全量陪跑

Label: wayfinder:map

## Destination

给跑测定一条「调试跑」与「验收跑」分开的做法：修 TC 或改被测技能时，先用 `skill-up run --include-case-name` 只跑失败或改动的用例，产物放单独的调试目录；调试通过后，正式验收仍在独立批次目录里全量跑三遍，三遍全 PASS 才算通过。把这条做法写进 `C:\Study\skill-up` 的跑测纪律与 `/skill-upper` 技能说明，以及 `plugin/skills/test-case-design/` 里讲跑测命令的文档；不改 `skill-up` 代码。

终点是决策定完、可以进需求环节与 `plan.md`；改文件由后面的设计阶段与实施计划做。

## Notes

- 范围：`C:\Study\skill-up\skills\skill-upper\references\run-discipline.md`、`skills\skill-upper\SKILL.md`（必要时同目录说明文档）与 `plugin/skills/test-case-design/` 里讲跑测命令的文档。
- 不动：`evals/coding-workflow-rules/` 下的现成文件（含 `Implementation Specification.md`、评测用例配置）；`skill-up` 代码与 CLI；`~/.claude/skills/skill-upper/` 已安装副本。
- 已核事实：`skill-up run` 支持 `--include-case-name` / `--exclude-case-name`（glob，可重复），按用例 `id` 用 Go `path.Match` 匹配；`--iteration 0` 在输出目录已有最大的 `iteration-N/` 后追加；`--dry-run` 可先看选中的用例；`run` 只校验选中的用例。因此调试跑和正式批次不能共用 `--output-dir`。
- 术语：调试跑 = 修 TC / 改被测技能后的临时子集验证，不计入验收；验收跑 = 正式批次全量三遍。全文统一这两个叫法。
- 用户的要求：只做用户发起的需求；不派子代理查外部资料；提交与否由用户决定，提交信息不加 AI 署名。

## Decisions so far

- [正式验收仍保持全量三遍](issues/01-acceptance-three-passes.md)：三遍规则不放宽，只去掉调试期的全量陪跑。
- [只用现成筛选开关、只改规则文档](issues/02-docs-only-tooling.md)：用 `--include-case-name` 做子集调试，不新增 CLI 功能或自动拼参数脚本；落点为 skill-up 与 test-case-design 的文档。
- [调试期先只跑失败用例，改技能也一样](issues/03-debug-run-scope.md)：无论改用例还是改被测技能，都先只跑失败用例确认修法；明显影响全部用例时可直接进正式全量。
- [调试跑与正式批次的目录分开，验收失败修完新开批次](issues/04-output-directories.md)：调试跑落 `runs/<yyyy-MM-dd-HHmm>-debug/`；正式验收失败后修完重新跑三遍时新开时间戳目录。
- [不改现成的评测实施方案文件](issues/05-existing-eval-files.md)：只改规则源头，`evals/coding-workflow-rules/` 下的现成方案不动。

## Not yet specified

（空。）

## Out of scope

- `evals/coding-workflow-rules/` 下的现成文件。
- 改 `skill-up` 代码、新增 CLI 开关、自动读 `result.json` 拼参数的脚本。
- 放宽三遍验收规则或改成抽样、失败用例累计。
- `~/.claude/skills/skill-upper/` 已安装副本。
