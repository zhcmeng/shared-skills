# 阶段 4 设计：验证规则、测试和端到端配置

## 目的

证明阶段 2.2 与阶段 3 之后的 `test-case-design` 与 `skill-upper` 与现有检查链相容，并确认真实的跑测能按 `skill-upper` 的跑测纪律走完。`skill-upper` 侧的验证面是 `run-discipline.md` 的文本与端到端跑测链路；`test-case-design` 侧走静态检查链。阶段 4 是验证阶段，不改技能与评测配置；只有测试暴露出与本次适配直接相关的约束时，才回到设计决定改哪里。

## 非目标

- 不改 `C:\Study\skill-up`，不改本仓库七份 `evals/*/eval.yaml` 与用例配置。
- 不推远端、不发布。
- 不把「配置校验通过」说成「端到端验证完成」。

## 已核对的现状

- 本仓库是七份批次配置（不是 plan 里早先写的九份），本机 skill-up `0.17.0-14-gbe783e8` 全部 `validate` 通过。
- `plain-language` 这份代表配置合跑测纪律：`environment.agent_home: temporary`、`cases.parallelism: 12`（等于用例数）、12 条用例的 `judge.pass_threshold` 都是 `1.0`；批次层没有 `judge` 块，因此不存在批次层阈值。
- 端到端条件：engine 为 `claude_code`，`claude` 可执行，`ANTHROPIC_AUTH_TOKEN` 已设置（只确认非空，不读值）。
- `skill-upper/references/run-discipline.md` 八条纪律齐全：三遍全 PASS、按条计分且写 `1.0`、配置生成后不改、并发取最大、`agent_home: temporary`、跑前清评审项、一遍一遍跑、判据明细读 `grading.assertion_results`。

## 验证清单与完成判据

1. 七份 `evals/*/eval.yaml` 用本机 skill-up 全部 `validate` 通过，无 `FAIL`。
2. `bash tests/run.sh test-case-design` 全部通过。
3. `bash checks/verify.sh test-case-design`、`bash checks/verify.sh rules-sync`、`bash checks/verify.sh skill-up-check`、`bash checks/verify.sh --changed` 通过（`--changed` 在干净工作区只表示没有模块可挑，不作为覆盖证据）。
4. `run-discipline.md` 八条纪律逐条核对在案，判据明细指向 `grading.assertion_results`。
5. 端到端：`evals/plain-language/eval.yaml` 分三遍跑，每遍 `skill-up run evals/plain-language/eval.yaml --iteration 0 --output-dir evals/plain-language/runs/<这一批的时间戳>`，三遍共用同一个目录；每遍跑完读编号最大的 `iteration-N/result.json` 的 `case_results`，任一条 `status` 不是 `PASS` 就停下，不跑下一遍。三遍都全 `PASS` 才算通过。
6. 结果如实记录：通过就写通过；未通过写清哪条用例、哪一遍、哪条判据；ERROR 先判归属，属上游或用户的报告并等决定，不擅自改配置或重跑。

## 失败时怎么办

- FAIL / SKIP：改判据还是改被测技能属测试设计，报告用户后等决定；本阶段不擅自改配置或技能。
- ERROR：属模型自己的（脚本有 bug、命令参数或路径写错）自己修；属上游或用户的（服务故障、运行配置、测试设计、机器环境）报告并等决定。
- 读不到 `result.json`：按 ERROR 处理。
- 任何需要改文件的修复都先停下，回到本设计补一条，再执行。

## 产物

- 本设计文档。
- 验证结果记在 `.superpowers/sdd/stage-plan-4-stages/progress.md`；跑测报告落在 `evals/plain-language/runs/<时间戳>/`（已被 `.gitignore` 覆盖，不进 git）。

## 这一项不影响结果，实现者自行决定

- 时间戳取法照本机：PowerShell 的 `Get-Date -Format "yyyy-MM-dd-HHmm"` 或 bash 的 `date +%Y-%m-%d-%H%M` 都行，同一批共用一个。
- 验证命令的先后顺序不影响判据，按清单顺序跑即可。

## 验证结果

- 静态检查：七份 `evals/*/eval.yaml` 全部 `validate` 通过；`bash tests/run.sh test-case-design` 全部通过；`verify.sh test-case-design`、`rules-sync`、`skill-up-check` 三次全部通过。`verify.sh --changed` 在干净工作区挑不出模块，未作覆盖证据。
- 跑测纪律：`run-discipline.md` 八条逐条核对在案，判据明细字段为 `grading.assertion_results`（多判官时在 `judge_results[].result.assertion_results`）。
- 端到端：跑测链路可用。批次 `2026-12-09-1640`：第 1 遍 12/12 PASS；第 2 遍 11/12 PASS，`tp02-01-TC-2-quotes_kept_and_glossed` 的标签标题判据 FAIL，按纪律停下，第 3 遍未跑。用户决定端到端只验证链路可用，不要求被测通过。
- 未通过项：plain-language 的 `tp02-01-TC-2-quotes_kept_and_glossed` 在本次第 2 遍 FAIL；归属为执行未遵守既有规则（`rules.md:37`、`SKILL.md:61`），非判据或规则缺失。判官首轮解析失败两遍共 8 次（每遍 4 次），每例重试一次后均拿到结论，最终 0 个 ERROR。
