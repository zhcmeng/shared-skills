# 跑测纪律放哪、规则文件要不要补

Type: grilling
Status: resolved

## Question

第七份实施方案的「怎么跑、报告落在哪」块要不要保留？跑测纪律由谁承载？`plugin/rules/skill-up-run-pass-criteria.md` 要不要为删块后的内容做补充？

## Evidence

- 用户 2026-12-08 决定：规则文件保持「按需命中」的规则形态（`paths:` 已实现），不迁进技能、不独立成技能。
- 技能里「怎么跑」块的纪律内容与规则文件逐条对照：命令行、`--iteration 0` 逐遍停、阈值、并发、`agent_home`、ERROR、`--output-dir`、不进 git、`iteration-N` 追加——规则已覆盖。
- 两处未覆盖。其一，判据明细的字段名：规则第 27 行写「在那一条的 `judge_results` 里」；v0.17.0 源码里单判官配置不写该字段，明细在 `grading.assertion_results`（`internal/report/reporter.go` 的 `Grading *judge.Result`、`internal/judge/judge.go` 的 `AssertionResults`）；一条用例配多个判官时才建 `judge_results`（`internal/evaluator/multi_judge.go`），每个判官自己的明细在其 `result.assertion_results`。high-level-design 的 v0.16.0 实测（整批 13 行没有 `judge_results`）与此一致。
- 其二，同一批跑了好几回时怎么分辨哪回是哪份配置（`result.json` 的 `start_time` 与 `requested_configuration`；用例目录名带规程号与用例号）现在只在 plain-language 的 1.3 里；删块后技能里没有别处通用记录。

## Answer

**跑测纪律只在规则文件一处**，技能文档用单向指针引用；第七份实施方案四块改三块（编号落到哪 → 说明 → 成品落点），删「怎么跑、报告落在哪」。

**内容去向**：纪律归规则；报告格式（`report.formats` 是本批配置值）、结论记在哪（写作规范）、本批几条命令与分工归「说明」块。

**规则文件补两处**：

1. 第 27 行判据明细改 `grading.assertion_results`，并写清多判官时在 `judge_results[].result.assertion_results`。
2. 第 22 行后补同一批多回怎么分辨；`<yyyy-MM-dd-HHmm>` 后补取法括注（PowerShell 与 bash 各一条）。

**推翻的旧结论**：04 号票「规则无需修改」只对 `judge.output.mode` 成立；判据明细字段名与多回分辨两点说明规则要补。`plan.md` 阶段 4 原「核对规则不需要改动」作废。

**不改**：不迁进技能、不改 `paths:` 的按需命中方式、不把规则改成技能。

本票的落地设计见 `stages/stage-design-3.md` 第 2、3 节。
