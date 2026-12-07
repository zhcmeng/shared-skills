# 三组相邻版本 diff --stat 与 --name-status

来源：本地 git clone https://github.com/alibaba/skill-up，tag 见各段。生成命令：git diff --stat / --name-status <旧> <新>。

## v0.13.0..v0.14.0

### diff --stat

```text
 .github/workflows/ci.yml                           |   4 +-
 .github/workflows/codeql.yml                       |   4 +-
 .github/workflows/docs.yml                         |   2 +-
 .github/workflows/extended-ci.yml                  |  12 +-
 .github/workflows/model-e2e.yml                    |  16 +-
 .github/workflows/release.yml                      |  15 +-
 .github/workflows/skill-upper-self-eval.yml        |   2 +-
 .github/workflows/workflow-security.yml            |   4 +-
 CHANGELOG.md                                       |  55 ++
 Makefile                                           |   1 +
 README.md                                          |   2 +-
 README.zh.md                                       |   2 +-
 action/Dockerfile                                  |   2 +-
 assets/deepwiki-badge.svg                          |  23 +
 docs/design/multi-judge.md                         | 259 +++++++++
 docs/guide/windows.md                              |   8 +
 docs/guide/writing-evals.md                        | 182 +++++-
 docs/zh/guide/writing-evals.md                     | 154 ++++-
 e2e/agent_test.go                                  |  55 ++
 e2e/opencode_judge_order_test.go                   | 112 ++++
 e2e/opensandbox_opencode_config_test.go            |  80 +++
 e2e/opensandbox_opencode_judge_test.go             | 118 ++++
 e2e/opensandbox_shared_judge_test.go               |  20 +
 e2e/shared_judge_test.go                           | 152 +++++
 e2e/testdata/mock-engine/engine.sh                 |  10 +-
 examples/code-stats/README.md                      |  54 +-
 .../code-stats/evals/cases/analyze-directory.yaml  |  38 +-
 examples/code-stats/evals/eval.yaml                |   6 +-
 go.mod                                             |   6 +-
 go.sum                                             |  12 +-
 internal/agent/capabilities.go                     |  24 +
 internal/agent/capabilities_test.go                |  51 ++
 internal/agent/opencode.go                         |  22 +
 internal/agent/opencode_test.go                    |  30 +
 internal/agent/prompt_delivery.go                  |  10 +-
 internal/agent/prompt_delivery_test.go             |  28 +
 internal/cli/command_integration_test.go           |  26 +-
 internal/cli/judge_debug.go                        |  17 +-
 internal/cli/judge_debug_test.go                   |  39 ++
 internal/cli/listcases.go                          |   4 +-
 internal/config/customengine.go                    |  22 +
 internal/config/defaults.go                        |   4 +
 internal/config/defaults.yaml                      |   3 +
 internal/config/judge_plan.go                      |  97 ++++
 internal/config/judge_plan_test.go                 | 206 +++++++
 internal/config/schema.go                          |  49 +-
 internal/config/validator.go                       | 146 ++++-
 internal/credential/agent_init.go                  |  14 +-
 internal/credential/credential_test.go             |  33 ++
 internal/evaluator/README.md                       |   2 +-
 internal/evaluator/evaluator.go                    | 166 +++++-
 internal/evaluator/evaluator_test.go               |  60 +-
 internal/evaluator/judge_engine_test.go            | 457 +++++++++++++++
 internal/evaluator/multi_judge.go                  | 130 +++++
 internal/evaluator/multi_judge_test.go             | 460 +++++++++++++++
 internal/evaluator/multiturn.go                    |  11 +-
 internal/judge/README.md                           |  21 +
 internal/judge/aggregation.go                      |  60 ++
 internal/judge/aggregation_test.go                 |  29 +
 internal/judge/context_materializer.go             |  37 +-
 internal/judge/context_materializer_test.go        |  87 +++
 internal/judge/e2e_test.go                         |  10 +-
 internal/judge/expect.go                           |  37 +-
 internal/judge/expect_test.go                      |  39 ++
 internal/judge/factory.go                          |  44 +-
 internal/judge/factory_test.go                     |  51 +-
 internal/judge/interpreter_test.go                 |   6 +-
 internal/judge/judge.go                            |  21 +
 internal/judge/rule_based.go                       |  16 +-
 internal/judge/rule_based_test.go                  |  22 +
 internal/judge/script.go                           |   6 +
 internal/judge/script_test.go                      |  16 +-
 internal/report/README.md                          |   7 +
 internal/report/benchmark_md.go                    |   3 +
 internal/report/benchmark_md_test.go               |  21 +
 internal/report/grading.go                         |   2 +
 internal/report/grouped_evaluation.go              |  17 +
 internal/report/grouped_evaluation_test.go         |  46 ++
 internal/report/html.go                            |  50 +-
 internal/report/junit.go                           |  18 +-
 internal/report/markdown.go                        |  55 +-
 internal/report/reporter.go                        |  40 +-
 internal/report/reporter_test.go                   |  88 +++
 internal/report/templates/report.html              |  36 +-
 internal/report/workspace.go                       |   9 +
 internal/runner/runner.go                          |  26 +
 internal/runner/runner_test.go                     |  13 +
 skills/skill-upper/SKILL.md                        |  80 ++-
 skills/skill-upper/assets/case.yaml.tmpl           |   3 +-
 skills/skill-upper/assets/eval.yaml.tmpl           |  10 +-
 skills/skill-upper/evals/README.md                 |   9 +
 .../evals/cases/add-case-to-existing.yaml          |   2 +-
 .../evals/cases/credential-presence-only.yaml      |  37 ++
 ...glish-context-generates-english-only-cases.yaml |   6 +
 .../evals/cases/evolve-existing-skill.yaml         |   2 +-
 .../evals/cases/external-trace-review.yaml         |  19 +
 .../evals/cases/plan-without-mutation.yaml         |  23 +
 .../cases/preserve-localized-regressions.yaml      |  21 +
 .../evals/cases/scaffold-new-evals.yaml            |   2 +-
 .../evals/cases/scaffold-with-qodercli-engine.yaml |   2 +-
 .../evals/cases/scaffold-with-script-judge.yaml    |   2 +-
 skills/skill-upper/evals/eval.yaml                 |  10 +-
 .../fixtures/scripts/assert-credential-presence.sh | 621 +++++++++++++++++++++
 .../scripts/assert-english-only-generated-cases.sh |   6 +-
 .../scripts/assert-localized-regressions.sh        | 318 +++++++++++
 .../fixtures/scripts/assert-read-only-plan.sh      | 125 +++++
 skills/skill-upper/evals/requirements.txt          |   1 +
 .../skill-upper/evals/test_regression_scripts.py   | 564 +++++++++++++++++++
 skills/skill-upper/references/eval-yaml.md         |  14 +-
 skills/skill-upper/references/judge-types.md       |  36 +-
 skills/skill-upper/references/observations.md      |  28 +-
 111 files changed, 6079 insertions(+), 316 deletions(-)
```

### diff --name-status

```text
M	.github/workflows/ci.yml
M	.github/workflows/codeql.yml
M	.github/workflows/docs.yml
M	.github/workflows/extended-ci.yml
M	.github/workflows/model-e2e.yml
M	.github/workflows/release.yml
M	.github/workflows/skill-upper-self-eval.yml
M	.github/workflows/workflow-security.yml
M	CHANGELOG.md
M	Makefile
M	README.md
M	README.zh.md
M	action/Dockerfile
A	assets/deepwiki-badge.svg
A	docs/design/multi-judge.md
M	docs/guide/windows.md
M	docs/guide/writing-evals.md
M	docs/zh/guide/writing-evals.md
M	e2e/agent_test.go
A	e2e/opencode_judge_order_test.go
A	e2e/opensandbox_opencode_config_test.go
A	e2e/opensandbox_opencode_judge_test.go
A	e2e/opensandbox_shared_judge_test.go
A	e2e/shared_judge_test.go
M	e2e/testdata/mock-engine/engine.sh
M	examples/code-stats/README.md
M	examples/code-stats/evals/cases/analyze-directory.yaml
M	examples/code-stats/evals/eval.yaml
M	go.mod
M	go.sum
M	internal/agent/capabilities.go
M	internal/agent/capabilities_test.go
M	internal/agent/opencode.go
M	internal/agent/opencode_test.go
M	internal/agent/prompt_delivery.go
M	internal/agent/prompt_delivery_test.go
M	internal/cli/command_integration_test.go
M	internal/cli/judge_debug.go
M	internal/cli/judge_debug_test.go
M	internal/cli/listcases.go
M	internal/config/customengine.go
M	internal/config/defaults.go
M	internal/config/defaults.yaml
A	internal/config/judge_plan.go
A	internal/config/judge_plan_test.go
M	internal/config/schema.go
M	internal/config/validator.go
M	internal/credential/agent_init.go
M	internal/credential/credential_test.go
M	internal/evaluator/README.md
M	internal/evaluator/evaluator.go
M	internal/evaluator/evaluator_test.go
A	internal/evaluator/judge_engine_test.go
A	internal/evaluator/multi_judge.go
A	internal/evaluator/multi_judge_test.go
M	internal/evaluator/multiturn.go
M	internal/judge/README.md
A	internal/judge/aggregation.go
A	internal/judge/aggregation_test.go
M	internal/judge/context_materializer.go
M	internal/judge/context_materializer_test.go
M	internal/judge/e2e_test.go
M	internal/judge/expect.go
M	internal/judge/expect_test.go
M	internal/judge/factory.go
M	internal/judge/factory_test.go
M	internal/judge/interpreter_test.go
M	internal/judge/judge.go
M	internal/judge/rule_based.go
M	internal/judge/rule_based_test.go
M	internal/judge/script.go
M	internal/judge/script_test.go
M	internal/report/README.md
M	internal/report/benchmark_md.go
M	internal/report/benchmark_md_test.go
M	internal/report/grading.go
A	internal/report/grouped_evaluation.go
A	internal/report/grouped_evaluation_test.go
M	internal/report/html.go
M	internal/report/junit.go
M	internal/report/markdown.go
M	internal/report/reporter.go
M	internal/report/reporter_test.go
M	internal/report/templates/report.html
M	internal/report/workspace.go
M	internal/runner/runner.go
M	internal/runner/runner_test.go
M	skills/skill-upper/SKILL.md
M	skills/skill-upper/assets/case.yaml.tmpl
M	skills/skill-upper/assets/eval.yaml.tmpl
A	skills/skill-upper/evals/README.md
M	skills/skill-upper/evals/cases/add-case-to-existing.yaml
A	skills/skill-upper/evals/cases/credential-presence-only.yaml
M	skills/skill-upper/evals/cases/english-context-generates-english-only-cases.yaml
M	skills/skill-upper/evals/cases/evolve-existing-skill.yaml
A	skills/skill-upper/evals/cases/external-trace-review.yaml
A	skills/skill-upper/evals/cases/plan-without-mutation.yaml
A	skills/skill-upper/evals/cases/preserve-localized-regressions.yaml
M	skills/skill-upper/evals/cases/scaffold-new-evals.yaml
M	skills/skill-upper/evals/cases/scaffold-with-qodercli-engine.yaml
M	skills/skill-upper/evals/cases/scaffold-with-script-judge.yaml
M	skills/skill-upper/evals/eval.yaml
A	skills/skill-upper/evals/fixtures/scripts/assert-credential-presence.sh
M	skills/skill-upper/evals/fixtures/scripts/assert-english-only-generated-cases.sh
A	skills/skill-upper/evals/fixtures/scripts/assert-localized-regressions.sh
A	skills/skill-upper/evals/fixtures/scripts/assert-read-only-plan.sh
A	skills/skill-upper/evals/requirements.txt
A	skills/skill-upper/evals/test_regression_scripts.py
M	skills/skill-upper/references/eval-yaml.md
M	skills/skill-upper/references/judge-types.md
M	skills/skill-upper/references/observations.md
```

## v0.14.0..v0.15.0

### diff --stat

```text
 .github/dependabot.yml                             |   4 +
 .github/model-e2e/linux/package-lock.json          | 620 +++++++++++++++++++++
 .github/model-e2e/linux/package.json               |  11 +
 .github/workflows/ci.yml                           |  18 +-
 .github/workflows/codeql.yml                       |   8 +-
 .github/workflows/extended-ci.yml                  |  14 +-
 .github/workflows/model-e2e.yml                    |  41 +-
 .github/workflows/release.yml                      |  10 +-
 .github/workflows/runner-image.yml                 |   4 +-
 .github/workflows/workflow-security.yml            |   4 +-
 AGENTS.md                                          |   2 +-
 CHANGELOG.md                                       |  86 ++-
 Makefile                                           |   2 +-
 README.md                                          | 131 ++++-
 README.zh.md                                       | 118 +++-
 action/entry.sh                                    |  25 +
 action/entry_test.py                               |  92 +++
 docs/design/custom-engine.md                       |   4 +
 docs/guide/ci-maintenance.md                       |   5 +-
 docs/guide/cli-reference.md                        | 155 +++++-
 docs/guide/getting-started.md                      |   2 +-
 docs/guide/migration.md                            |   2 +-
 docs/guide/writing-evals.md                        |  96 +++-
 docs/zh/guide/cli-reference.md                     |  13 +
 docs/zh/guide/getting-started.md                   |   2 +-
 docs/zh/guide/migration.md                         |   2 +-
 docs/zh/guide/writing-evals.md                     |  85 ++-
 e2e/agent_test.go                                  |  66 +--
 e2e/cli_test.go                                    |  12 +-
 e2e/contract_test.go                               |   2 +-
 e2e/mock_engine_test.go                            |  64 +++
 e2e/testdata/import-skill/SKILL.md                 |   8 +
 e2e/testdata/{ => import-skill/evals}/evals.json   |   2 +-
 e2e/testdata/import-skill/evals/files/input.txt    |   1 +
 e2e/testdata/mock-engine/engine.sh                 |  19 +-
 .../code-stats/evals/cases/agent-judge-file.yaml   |   6 +
 .../code-stats/evals/eval-agent-judge-file.yaml    |  30 +
 go.mod                                             |  43 +-
 go.sum                                             | 160 ++++--
 internal/agent/agent.go                            |  11 +-
 internal/agent/claude_code_test.go                 |   8 +-
 internal/agent/codex.go                            | 250 ++++++++-
 internal/agent/codex_test.go                       | 445 ++++++++++++++-
 internal/agent/custom.go                           |  43 +-
 internal/agent/custom_local.go                     |   2 +-
 internal/agent/custom_test.go                      | 112 ++++
 internal/agent/mcp_test.go                         |  99 ++++
 internal/agent/qodercli.go                         |  56 +-
 internal/agent/qodercli_test.go                    |  88 +++
 internal/cli/compare.go                            | 240 ++++++++
 internal/cli/compare_test.go                       | 524 +++++++++++++++++
 internal/cli/import.go                             |  84 ++-
 internal/cli/import_test.go                        | 143 ++++-
 internal/cli/root.go                               |   1 +
 internal/cli/run.go                                |  52 +-
 internal/cli/run_test.go                           | 113 +++-
 internal/compare/compare.go                        | 276 +++++++++
 internal/compare/compare_test.go                   | 282 ++++++++++
 internal/compare/gates.go                          |  34 ++
 internal/compare/input.go                          |  47 ++
 internal/compare/render.go                         | 282 ++++++++++
 internal/compare/render_test.go                    | 169 ++++++
 internal/compare/set.go                            | 278 +++++++++
 internal/compare/set_test.go                       | 169 ++++++
 internal/compare/templates/compare.html            |  32 ++
 internal/compare/templates/set.html                |  14 +
 internal/compare/text.go                           |  64 +++
 internal/config/defaults.go                        |   4 +-
 internal/config/defaults.yaml                      |   1 +
 internal/config/judge_output_test.go               |  38 ++
 internal/config/judge_plan_test.go                 |   4 +-
 internal/config/loader.go                          |  53 +-
 internal/config/loader_test.go                     | 248 ++++++++-
 internal/config/schema.go                          |  44 +-
 internal/config/validator.go                       |  28 +-
 internal/config/validator_test.go                  | 112 +++-
 internal/credential/README.md                      |   4 +-
 internal/credential/credential.go                  |  15 +-
 internal/credential/credential_test.go             |  42 +-
 internal/evaluator/evaluator.go                    |  10 +-
 internal/evaluator/evaluator_test.go               | 172 ++++--
 internal/evaluator/fixtures.go                     |  14 +-
 internal/evaluator/fixtures_test.go                | 158 ++++++
 internal/evaluator/multi_judge.go                  |   3 +
 internal/evaluator/multi_judge_test.go             |  22 +
 internal/judge/README.md                           |   1 +
 internal/judge/agent_judge.go                      | 123 ++--
 internal/judge/agent_judge_file.go                 | 114 ++++
 internal/judge/agent_judge_file_test.go            | 266 +++++++++
 internal/judge/agent_judge_test.go                 |  19 +
 internal/judge/e2e_test.go                         |   2 +-
 internal/judge/expect_test.go                      |  10 +-
 internal/judge/factory.go                          |  15 +-
 internal/judge/factory_test.go                     |  10 +-
 internal/judge/helpers_test.go                     |   3 -
 internal/judge/judge.go                            |  13 +
 internal/mcp/provisioner.go                        |   5 +-
 internal/mcp/provisioner_test.go                   |  44 ++
 internal/report/grouped_evaluation_test.go         |   5 +-
 internal/report/html.go                            |  69 ++-
 internal/report/html_comparison_test.go            |  82 +++
 internal/report/reporter.go                        |  43 +-
 internal/report/reporter_test.go                   | 109 ++++
 internal/report/templates/report.html              | 213 ++++++-
 internal/runner/runner.go                          |   3 +
 internal/runner/runner_test.go                     |  27 +
 internal/runtime/docker_test.go                    |  22 +
 internal/runtime/opensandbox_test.go               |  35 +-
 internal/runtime/runtime.go                        |   2 +
 internal/userconfig/apply.go                       |   2 +-
 internal/userconfig/apply_test.go                  |  24 +-
 package-lock.json                                  | 398 ++++++++-----
 package.json                                       |   5 +
 plugins/dsh-skill-up/package-lock.json             | 276 ++++-----
 plugins/dsh-skill-up/package.json                  |  34 +-
 skills/skill-upper/SKILL.md                        |  81 ++-
 .../evals/cases/review-evolution-evidence.yaml     |  37 ++
 skills/skill-upper/evals/eval.yaml                 |   1 +
 .../scripts/assert-localized-regressions.sh        |   8 +-
 .../skill-upper/evals/test_regression_scripts.py   |  22 +
 skills/skill-upper/references/judge-types.md       |   4 +-
 121 files changed, 8166 insertions(+), 820 deletions(-)
```

### diff --name-status

```text
M	.github/dependabot.yml
A	.github/model-e2e/linux/package-lock.json
A	.github/model-e2e/linux/package.json
M	.github/workflows/ci.yml
M	.github/workflows/codeql.yml
M	.github/workflows/extended-ci.yml
M	.github/workflows/model-e2e.yml
M	.github/workflows/release.yml
M	.github/workflows/runner-image.yml
M	.github/workflows/workflow-security.yml
M	AGENTS.md
M	CHANGELOG.md
M	Makefile
M	README.md
M	README.zh.md
M	action/entry.sh
A	action/entry_test.py
M	docs/design/custom-engine.md
M	docs/guide/ci-maintenance.md
M	docs/guide/cli-reference.md
M	docs/guide/getting-started.md
M	docs/guide/migration.md
M	docs/guide/writing-evals.md
M	docs/zh/guide/cli-reference.md
M	docs/zh/guide/getting-started.md
M	docs/zh/guide/migration.md
M	docs/zh/guide/writing-evals.md
M	e2e/agent_test.go
M	e2e/cli_test.go
M	e2e/contract_test.go
A	e2e/mock_engine_test.go
A	e2e/testdata/import-skill/SKILL.md
R090	e2e/testdata/evals.json	e2e/testdata/import-skill/evals/evals.json
A	e2e/testdata/import-skill/evals/files/input.txt
M	e2e/testdata/mock-engine/engine.sh
A	examples/code-stats/evals/cases/agent-judge-file.yaml
A	examples/code-stats/evals/eval-agent-judge-file.yaml
M	go.mod
M	go.sum
M	internal/agent/agent.go
M	internal/agent/claude_code_test.go
M	internal/agent/codex.go
M	internal/agent/codex_test.go
M	internal/agent/custom.go
M	internal/agent/custom_local.go
M	internal/agent/custom_test.go
M	internal/agent/mcp_test.go
M	internal/agent/qodercli.go
M	internal/agent/qodercli_test.go
A	internal/cli/compare.go
A	internal/cli/compare_test.go
M	internal/cli/import.go
M	internal/cli/import_test.go
M	internal/cli/root.go
M	internal/cli/run.go
M	internal/cli/run_test.go
A	internal/compare/compare.go
A	internal/compare/compare_test.go
A	internal/compare/gates.go
A	internal/compare/input.go
A	internal/compare/render.go
A	internal/compare/render_test.go
A	internal/compare/set.go
A	internal/compare/set_test.go
A	internal/compare/templates/compare.html
A	internal/compare/templates/set.html
A	internal/compare/text.go
M	internal/config/defaults.go
M	internal/config/defaults.yaml
A	internal/config/judge_output_test.go
M	internal/config/judge_plan_test.go
M	internal/config/loader.go
M	internal/config/loader_test.go
M	internal/config/schema.go
M	internal/config/validator.go
M	internal/config/validator_test.go
M	internal/credential/README.md
M	internal/credential/credential.go
M	internal/credential/credential_test.go
M	internal/evaluator/evaluator.go
M	internal/evaluator/evaluator_test.go
M	internal/evaluator/fixtures.go
M	internal/evaluator/fixtures_test.go
M	internal/evaluator/multi_judge.go
M	internal/evaluator/multi_judge_test.go
M	internal/judge/README.md
M	internal/judge/agent_judge.go
A	internal/judge/agent_judge_file.go
A	internal/judge/agent_judge_file_test.go
M	internal/judge/agent_judge_test.go
M	internal/judge/e2e_test.go
M	internal/judge/expect_test.go
M	internal/judge/factory.go
M	internal/judge/factory_test.go
M	internal/judge/helpers_test.go
M	internal/judge/judge.go
M	internal/mcp/provisioner.go
M	internal/mcp/provisioner_test.go
M	internal/report/grouped_evaluation_test.go
M	internal/report/html.go
A	internal/report/html_comparison_test.go
M	internal/report/reporter.go
M	internal/report/reporter_test.go
M	internal/report/templates/report.html
M	internal/runner/runner.go
M	internal/runner/runner_test.go
M	internal/runtime/docker_test.go
M	internal/runtime/opensandbox_test.go
M	internal/runtime/runtime.go
M	internal/userconfig/apply.go
M	internal/userconfig/apply_test.go
M	package-lock.json
M	package.json
M	plugins/dsh-skill-up/package-lock.json
M	plugins/dsh-skill-up/package.json
M	skills/skill-upper/SKILL.md
A	skills/skill-upper/evals/cases/review-evolution-evidence.yaml
M	skills/skill-upper/evals/eval.yaml
M	skills/skill-upper/evals/fixtures/scripts/assert-localized-regressions.sh
M	skills/skill-upper/evals/test_regression_scripts.py
M	skills/skill-upper/references/judge-types.md
```

## v0.15.0..v0.16.0

### diff --stat

```text
 .github/codex-compat/0.169.0/package-lock.json | 135 ++++++++
 .github/codex-compat/0.169.0/package.json      |   7 +
 .github/codex-compat/0.80.0/package-lock.json  |  25 ++
 .github/codex-compat/0.80.0/package.json       |   7 +
 .github/workflows/ci.yml                       |  97 +++++-
 .github/workflows/codeql.yml                   |   4 +-
 .github/workflows/model-e2e.yml                |  69 +++-
 .github/workflows/runner-image.yml             |   4 +-
 .github/workflows/workflow-security.yml        |   4 +-
 CHANGELOG.md                                   | 101 +++++-
 CONTRIBUTING.md                                |  15 +-
 docs/guide/cli-reference.md                    |   6 +
 docs/guide/writing-evals.md                    | 114 ++++++-
 docs/zh/guide/cli-reference.md                 |   5 +
 docs/zh/guide/writing-evals.md                 |  99 +++++-
 e2e/codex_compat_test.go                       | 372 +++++++++++++++++++++
 go.mod                                         |   6 +-
 go.sum                                         |  76 ++---
 internal/agent/README.md                       |   2 +-
 internal/agent/agent.go                        |  31 +-
 internal/agent/capabilities.go                 |   1 +
 internal/agent/capabilities_test.go            |  15 +
 internal/agent/claude_code.go                  | 114 ++++++-
 internal/agent/claude_code_test.go             | 215 ++++++++++++
 internal/agent/cli.go                          |   2 +-
 internal/agent/cli_test.go                     |  97 ++++++
 internal/agent/codex.go                        | 234 +++++++++++--
 internal/agent/codex_test.go                   | 438 ++++++++++++++++++++++++-
 internal/agent/kwargs.go                       |   3 +
 internal/agent/mcp.go                          |   2 +
 internal/agent/qodercli.go                     |  23 +-
 internal/agent/qodercli_test.go                | 179 ++++++++++
 internal/agent/session_cleanup.go              | 263 +++++++++++++++
 internal/agent/session_cleanup_test.go         |  82 +++++
 internal/cli/cleanup_sessions_flag_test.go     |  34 ++
 internal/cli/run.go                            |  20 +-
 internal/cli/run_test.go                       |  11 +
 internal/cli/validate.go                       |  17 +
 internal/cli/validate_test.go                  |  64 ++++
 internal/config/cleanup_sessions_test.go       |  27 ++
 internal/config/judge_plan_test.go             |  85 +++++
 internal/config/loader.go                      |  14 +
 internal/config/schema.go                      |  14 +-
 internal/config/validator.go                   |  31 ++
 internal/config/validator_test.go              |  35 ++
 internal/evaluator/evaluator.go                | 155 ++++++++-
 internal/evaluator/evaluator_test.go           | 345 +++++++++++++++++++
 internal/evaluator/multiturn.go                |  36 +-
 internal/evaluator/multiturn_test.go           | 145 +++++++-
 internal/judge/judge_skill.go                  |   5 +-
 internal/judge/judge_skill_test.go             |  15 +
 internal/mcp/mock_server.go                    |  73 ++++-
 internal/mcp/mock_server_test.go               | 265 +++++++++++++++
 internal/mcp/provisioner.go                    |  46 ++-
 internal/mcp/provisioner_test.go               |  46 +++
 internal/runner/cleanup_sessions_test.go       |  29 ++
 internal/runner/runner.go                      |  37 ++-
 internal/runner/runner_test.go                 |  40 +++
 internal/runtime/none.go                       |   4 +
 internal/runtime/opensandbox.go                |   7 +-
 internal/runtime/opensandbox_test.go           |   9 +-
 internal/runtime/runtime.go                    |  26 +-
 skills/skill-upper/references/eval-yaml.md     |   1 +
 63 files changed, 4297 insertions(+), 186 deletions(-)
```

### diff --name-status

```text
A	.github/codex-compat/0.169.0/package-lock.json
A	.github/codex-compat/0.169.0/package.json
A	.github/codex-compat/0.80.0/package-lock.json
A	.github/codex-compat/0.80.0/package.json
M	.github/workflows/ci.yml
M	.github/workflows/codeql.yml
M	.github/workflows/model-e2e.yml
M	.github/workflows/runner-image.yml
M	.github/workflows/workflow-security.yml
M	CHANGELOG.md
M	CONTRIBUTING.md
M	docs/guide/cli-reference.md
M	docs/guide/writing-evals.md
M	docs/zh/guide/cli-reference.md
M	docs/zh/guide/writing-evals.md
A	e2e/codex_compat_test.go
M	go.mod
M	go.sum
M	internal/agent/README.md
M	internal/agent/agent.go
M	internal/agent/capabilities.go
M	internal/agent/capabilities_test.go
M	internal/agent/claude_code.go
M	internal/agent/claude_code_test.go
M	internal/agent/cli.go
M	internal/agent/cli_test.go
M	internal/agent/codex.go
M	internal/agent/codex_test.go
M	internal/agent/kwargs.go
M	internal/agent/mcp.go
M	internal/agent/qodercli.go
M	internal/agent/qodercli_test.go
A	internal/agent/session_cleanup.go
A	internal/agent/session_cleanup_test.go
A	internal/cli/cleanup_sessions_flag_test.go
M	internal/cli/run.go
M	internal/cli/run_test.go
M	internal/cli/validate.go
M	internal/cli/validate_test.go
A	internal/config/cleanup_sessions_test.go
M	internal/config/judge_plan_test.go
M	internal/config/loader.go
M	internal/config/schema.go
M	internal/config/validator.go
M	internal/config/validator_test.go
M	internal/evaluator/evaluator.go
M	internal/evaluator/evaluator_test.go
M	internal/evaluator/multiturn.go
M	internal/evaluator/multiturn_test.go
M	internal/judge/judge_skill.go
M	internal/judge/judge_skill_test.go
M	internal/mcp/mock_server.go
M	internal/mcp/mock_server_test.go
M	internal/mcp/provisioner.go
M	internal/mcp/provisioner_test.go
A	internal/runner/cleanup_sessions_test.go
M	internal/runner/runner.go
M	internal/runner/runner_test.go
M	internal/runtime/none.go
M	internal/runtime/opensandbox.go
M	internal/runtime/opensandbox_test.go
M	internal/runtime/runtime.go
M	skills/skill-upper/references/eval-yaml.md
```

