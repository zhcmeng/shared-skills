# skill-up v0.16.0：eval YAML、judge、Windows 与 judge.output 文档原文

来源：https://github.com/alibaba/skill-up/tree/v0.16.0（本地副本 versions/v0.16.0/）。

## skills/skill-upper/references/eval-yaml.md（全文）

```md
# eval.yaml field reference (skill-up)

`eval.yaml` is the evaluation entry point. It specifies the environment, Agent Engine, cases, judge, and reports. See the [writing evaluations guide](https://alibaba.github.io/skill-up/guide/writing-evals.html).

## Full configuration example

```yaml
schema_version: v1alpha1

environment:
  type: none                      # none | opensandbox | docker

mcp:
  servers:
    - name: github
      mode: real                  # real; mocked is reserved
      transport: http             # http | stdio; inferred from endpoint/command when omitted
      config_ref: evals/fixtures/mcp/github.yaml

skills:
  - source: local_path
    path: .
    include: [SKILL.md, "references/**", "scripts/**"]  # Optional; all files by default
    exclude: [".qoder/repowiki/**"]                     # Optional; exclude takes priority

engine:
  name: opencode                  # claude_code | codex | opencode | qodercli (qoder-cli also accepted) | qwen_code
  model:
    provider: dashscope
    name: qwen3.8-max
    base_url: https://dashscope.aliyuncs.com/compatible-mode/v1

cases:
  files:
    - evals/cases/a.yaml
  defaults:
    timeout_seconds: 300
    max_turns: 12
    collect_artifacts:          # Optional: workspace files selected by glob
      - "**/*.json"
      - "report/**"
    expect:                     # Optional: gate checks for every case
      exit_code: 0
      must_not_contain:
        - "TODO"
        - "I cannot"
  parallelism: 2
  retry_policy:
    max_retries: 1
    retry_on: [timeout, error]

judge:
  type: agent_judge
  model: dashscope/qwen3.8-max
  skills:                         # Optional: rubric Skills installed only for the judge
    - source: local_path
      path: evals/fixtures/judge-rubric
  criteria:
    - "Apply the scoring rules in judge-rubric to assess the output"

benchmark:
  enabled: false

report:
  formats: [json, html]
  artifacts: [transcript]
```

`skill-up run --parallelism N` temporarily overrides `cases.parallelism` (1–256). `skill-up run --baseline` temporarily sets `benchmark.enabled: true`.

`collect_artifacts`, defined in `cases.defaults` or a case file, selects workspace files using [doublestar](https://github.com/bmatcuk/doublestar) globs (`*` within one directory; `**` across directories). Matching files are downloaded with relative paths to `<output-dir>/<case>/<config>/outputs/workspace/` even if the agent fails or times out. Default and case patterns form a deduplicated union. This is separate from `report.artifacts` (artifact types) and the git diff string passed to `agent_judge`.

`skills[].include` and `skills[].exclude` use doublestar globs relative to `skills[].path`, with `/` separators. An empty `include` selects all files; `exclude` is applied afterward and takes priority. `evals/` is never installed. An explicit `include` must contain `SKILL.md`. `judge.skills` supports the same filters.

`judge.skills` is supported only with `judge.type: agent_judge`. These reusable rubric Skills install for the judge, not the run agent. Top-level `skills` are not automatically installed for the judge. Both `with_skill` and `without_skill` benchmark runs install judge Skills because they are scoring tools. Paths are resolved relative to the Skill root. Installation requires native Skill support in the selected Agent adapter; do not paste Skill contents into `criteria`.

`judge.engine` selects an independent judge agent using the same schema as `engine`. It requires `name`, `model.provider`, and `model.name` and is mutually exclusive with legacy `judge.model`; runner CLI/model/kwargs/connection settings do not flow into it. See [judge-types.md](judge-types.md) for configuration and runtime requirements.

## Execution environments

| Type | Use | Requirements |
| --- | --- | --- |
| `none` | Text I/O without a required sandbox | Fastest startup |
| `opensandbox` | Remote sandbox for files and commands | `OPENSANDBOX_API_KEY`; service settings in `environment.kwargs` or `OPENSANDBOX_BASE_URL` |
| `docker` | Local container isolation | Docker CLI and daemon; pull the image beforehand |

### OpenSandbox example

```yaml
environment:
  type: opensandbox
  image: registry.example.com/your-org/sandbox-base:latest
  workspace_mount: /workspace
  ready_timeout_seconds: 300
  kwargs:
    base_url: https://agent-sandbox.example.com
    extensions: '{"profile":"ci"}'
    request_timeout_seconds: "900"
    file_transfer_parallelism: "8"
```

Common `kwargs` include `base_url`, `extensions` (a JSON string), `request_timeout_seconds`, and `file_transfer_parallelism`. Authentication comes from `OPENSANDBOX_API_KEY`.

### Docker example

```yaml
environment:
  type: docker
  image: node:22                    # Required; pull the image first
  workspace_mount: /workspace       # Default: /workspace
  env:
    NPM_CONFIG_REGISTRY: https://registry.npmmirror.com
  setup_steps:
    - run: npm install -g typescript
  entrypoint: ["sleep", "infinity"] # Default: sleep infinity
```

Docker CLI and daemon are required. `network_policy: deny_all` creates a container with `--network=none`; `allow_declared` is not yet supported.

## MCP

- `mode: real` installs a real MCP server for the agent.
- HTTP MCP may be configured inline or with `config_ref` pointing to `evals/fixtures/mcp/*.yaml`.
- Stdio MCP accepts `command` and `args`.
- A mocked `config_ref` fixture declares tools under `tools`: each entry has a required `response` (its `default` key, or the whole value, is returned on every call; `null` is allowed) and optional `description` and `input_schema` (a mapping with `type: object`) advertised in `tools/list`, never enforced on calls. The older `tool_responses` map (name to response) still works; a name may not appear in both maps.
- Environment references use `${VAR}` or a whole-value `$VAR`; `required_env` injects variables into the agent environment.
- Evaluation-level `mcp` provides defaults. A case may declare `mcp.servers` (currently `mode: mocked` only), replacing a same-named server as a whole to swap mocked fixtures under the same server and tool names. `config_ref` remains relative to the Skill root.

## Engine and model

- `engine.model` is optional; if omitted, the engine chooses its local default model.
- CLI model IDs combine `provider` and `name`, such as `dashscope/qwen3.8-max` or `openai/gpt-4`.
- `qodercli` usually needs no `model` configuration.

### Independent user simulator model

Add this block only when a case has `user_simulator.scenario`. It selects a
separate model for simulated user messages; neither `engine.model` nor
`judge.model` supplies its configuration.

The model ID below is a placeholder, not a runnable configuration. For a
live-tested local OpenCode/DashScope configuration, see
[the user simulator example](https://github.com/alibaba/skill-up/tree/main/examples/user-simulator).

```yaml
user_simulator:
  provider: simulation
  protocol: openai
  model: your-chat-completions-model
  timeout_seconds: 30
```

The simulator supports `protocol: openai` (Chat Completions) and
`protocol: anthropic` (Messages). With the separate
`simulation` provider, configure `SIMULATION_API_KEY` and
`SIMULATION_BASE_URL`, or the `simulation` entry in
`~/.skill-up/credentials.yaml`. Alternatively, `provider: openai` uses
`OPENAI_API_KEY`, optional `OPENAI_BASE_URL`, and the standard OpenAI endpoint
when no base URL is set. The agent's `--api-key` override does not configure
the simulator. With `provider: anthropic` and `protocol: anthropic`, use
`ANTHROPIC_API_KEY` and optional `ANTHROPIC_BASE_URL` (official endpoint fallback).
Custom providers require an explicit base URL matching the selected protocol.
Anthropic replies use 1024 output tokens with thinking disabled; truncation and
tool calls are rejected. Do not write secret values in `eval.yaml`.

Set `cases.defaults.max_turns` as the suite default, and override it with
`constraints.max_turns` for a particular case. The evaluator, rather than the
simulator model, enforces this ceiling. A simulated case needs an engine with
session resumption; validate the configuration before running it.

### `engine.kwargs`: engine-specific switches

`engine.kwargs` is a map of string keys and values. Each agent reads only keys it recognizes; unknown keys are ignored and reported at DEBUG level with `-v` (useful for typos such as `bypas_sandbox`). The repeatable CLI equivalent is `--engine-kwarg key=value` or `--ek key=value`. Priority: CLI option > `engine.kwargs` > default.

```yaml
engine:
  name: codex
  kwargs:
    bypass_sandbox: "true"
```

| Key | Agent | Behavior when true | Default or false |
| --- | --- | --- | --- |
| `bypass_sandbox` | `codex` | Forces `--dangerously-bypass-approvals-and-sandbox`, overriding the runtime-derived sandbox flag. Useful where the host kernel lacks Landlock support, such as some CI containers. | `none` uses `--sandbox workspace-write`; other runtimes already bypass the sandbox. |
| `bypass_sandbox` | `claude_code` | No-op; Claude already uses `--permission-mode=bypassPermissions`. | No-op. |
| `bypass_sandbox` | `qodercli` | No-op; qoder CLI has no corresponding flag. | No-op. |

## Common errors

- `opensandbox` without authentication or `base_url`: runtime failure.
- `engine.model` incompatible with the gateway: connection error.
- Missing `cases.files` path: validation failure.
- All relative paths are relative to the **Skill root**, the directory containing `SKILL.md`.
```

## skills/skill-upper/references/judge-types.md（全文）

```md
# Choose and configure a judge (skill-up)

skill-up evaluates in two stages: `expect` (inexpensive gate checks) and `judge` or `judges` (quality evaluation). A failed `expect` skips all judges, so use it for straightforward checks first. Use a singular `judge` for one strategy or `judges` for several independent scores from the same agent run.

## Choose a judge

1. Can keywords, files, exit codes, or tool calls determine success? Use **rule_based**.
2. Does structured output need a custom check? Use **script**.
3. Does the result require semantic judgment? Use **agent_judge**, which has the highest cost.

## rule_based: deterministic rules

```yaml
judge:
  type: rule_based
  success:
    - output_contains:
        all: ["bug", "null"]
        any: ["suggest a fix", "recommend a change"]
        not: ["LGTM"]
    - output_matches:
        all: ["(?m)^## Status$", "(?m)^## Evidence$"]
        any: ["(?i)pass", "(?i)success"]
        not: ["(?i)api[_-]?key\\s*="]
    - exit_code: 0
    - tool_called:
        name: "mcp__github__create_pull_request"
        args:
          title: "Fix null check"
  failure:
    - output_contains:
        any: ["no changes needed", "code is correct"]
```

`failure` has priority: any matching failure assertion immediately fails the case. Otherwise, every `success` assertion must hold.

`tool_called` matches `name` exactly. Claude Code, Codex, and Qoder CLI record MCP tools as `mcp__<server>__<tool>`, where `<server>` is the server `name` from `mcp.servers`.

Supported matchers: `output_contains`, `output_matches` (Go regexp with `all`, `any`, and `not`), `exit_code`, `tool_called`, `files_exist`, and `files_not_exist`.

## agent_judge: LLM evaluation

```yaml
judge:
  type: agent_judge
  model: dashscope/qwen3.8-max
  skills:
    - source: local_path
      path: evals/fixtures/judge-rubric
      include: [SKILL.md, "references/**"]
      exclude: ["references/drafts/**"]
  criteria:
    - "Identify a real bug and follow the judge-rubric scoring rules"
    - "Do not report correct code as a bug"
    - "Provide actionable recommendations rather than generic advice"
  pass_threshold: 0.7
```

- This model example requires the OpenCode/DashScope engine and endpoint configuration in [eval-yaml.md](eval-yaml.md). Legacy `judge.model` uses the eval engine with provider-scoped connection resolution.
- This consumes additional tokens and takes longer.
- Make criteria specific and verifiable. Put deterministic checks in `expect` or `rule_based` where possible.
- Put long or reusable domain rubrics in `judge.skills`. These Skills install only for the judge agent, never the agent under test. Installation requires native Skill support in the chosen Agent adapter; their contents are not appended to the prompt as a fallback.
- `judge.skills[].include` and `exclude` use the same doublestar glob rules as top-level `skills`, relative to `path`, with `exclude` taking priority.

For an independent agent, use `judge.engine` instead of `judge.model`:

```yaml
judge:
  type: agent_judge
  engine:
    name: claude_code
    model:
      provider: anthropic
      name: claude-sonnet-4-6
  criteria: ["The result satisfies the task"]
```

The block uses the run engine schema, with required `name`, `model.provider`, and `model.name`. It does not inherit runner model, kwargs, version, custom config, or connection. Resolve credentials by its provider/protocol; never infer an engine from the provider. Case-level engine/model selections replace the eval selection. In `none`, preinstall the judge CLI. Docker/OpenSandbox install and check it during judging. Multiple judges reuse the same case runtime sequentially with fresh sessions and shared filesystem state.

## script: custom check

```yaml
judge:
  type: script
  script_path: evals/fixtures/scripts/check-quality.sh
  timeout_seconds: 30
```

The script runs from the case workspace root. Exit code `0` means PASS; any other code means FAIL. Available environment variables include `$EVAL_FINAL_MESSAGE`, `$EVAL_EXIT_CODE`, and `$EVAL_TRANSCRIPT_PATH` when available.

## judges: combine reusable checks and semantic review

```yaml
judges:
  - id: functional
    type: script
    script_path: evals/fixtures/scripts/check-quality.sh
  - id: semantic
    type: agent_judge
    model: dashscope/qwen3.8-max
    criteria:
      - "The result satisfies the user intent"
```

Judges evaluate one agent run sequentially in the same runtime (`none`, Docker or OpenSandbox). Every Agent judge starts a fresh session. Filesystem changes are shared and visible to later judges; use read-only checks when unchanged output is required. No snapshot API is needed. The case passes only if every judge passes. `evaluation.json` contains grouped results, and `grading.json` reports one top-level assertion per judge. Artifacts and verdicts remain separate by member ID.

## Relative cost

| Check | Cost | Use |
| --- | --- | --- |
| `expect` | None | First gate for simple checks |
| `rule_based` | Very low | Default judge |
| `script` | Low, depending on script | Custom checks |
| `agent_judge` | High | Semantic judgment |
```

## docs/guide/writing-evals.md：SKILL_UP_VARIANT 段（行 519-536）

```md
`--no-delete` wins: the workspace and the sessions are both preserved, and the run reports that cleanup was skipped. Cleanup also does not run for an externally owned workspace (`--workspace`), when the runtime keeps the workspace, or when ownership cannot be proven. Ownership is parsed from each transcript's recorded working directory, not searched for as a string, so a path inside a tool argument never counts; a directory is removed only when every transcript in it records this workspace, and it is kept when the transcripts disagree, do not parse, or record nothing. Two workspaces whose paths differ only in punctuation share one project directory, so it is left untouched. For an agent that does not implement cleanup the run reports that it is unsupported; `qwen_code` falls in that group because its chat files record no working directory, so ownership cannot be proven.

#### Branching setup by experiment group

The framework injects `SKILL_UP_VARIANT` before setup and keeps it available to subsequent runtime commands in `none`, Docker, and OpenSandbox. It identifies the scheduled execution configuration: currently `with_skill` or `without_skill`. Non-benchmark runs use `with_skill`, even when the Skill list is empty; this does not prove that a Skill was installed or invoked. Future configurations may use other names (for example, `v1.0` or `v1.1`); custom groups are not enabled by this variable alone.

`SKILL_UP_VARIANT` is reserved: defining it in `environment.env` is an error, including an empty or matching value. The framework overrides an inherited host value and any MCP-provided value with the actual task configuration, without changing the host process environment. Cases, variants, retries, and iterations receive their own runtime environment.

```yaml
environment:
  type: none
  setup_steps:
    - run: |
        case "$SKILL_UP_VARIANT" in
          with_skill)    bash /opt/eval/init-with.sh ;;
          without_skill) bash /opt/eval/init-without.sh ;;
          *) exit 1 ;;
        esac
```

## docs/guide/writing-evals.md：agent judge result files / judge.output.mode 段（行 1625-1665）

```md

Use `expect` for fast, zero-cost gating (file existence, keyword presence). Use `judge` for richer quality grading. They compose well — when `expect` fails, `judge` is skipped, saving time and tokens.

### Agent judge result files

Set `judge.output.mode: file` to have the Judge edit a framework-created JSON
file instead of returning JSON in its final chat message. The default remains
`final_message`. This requires an agent with file tools and a shared runtime
workspace; built-in none, Docker, and OpenSandbox runtimes provide file transfer.

```yaml
judge:
  type: agent_judge
  engine:
    name: qodercli
    model:
      provider: qoder
      name: fast
  output:
    mode: file
  criteria:
    - The implementation satisfies the required behavior with concrete evidence.
```

Each attempt receives a fresh runtime path and a template with stable criterion
IDs, `passed: null`, and empty evidence/failure arrays. The Judge must replace all
placeholders. The framework reads only that file, validates the existing strict
result contract, and retries correction once if needed. Final chat prose is
preserved for diagnosis but never used as a fallback verdict. A valid failing
verdict does not trigger correction. Retries share the original timeout budget.

Unchanged, incomplete, missing, fenced, or malformed files remain errors after
correction. File output improves delivery reliability; it does not guarantee
better evaluation accuracy. The framework saves `result-attempt-1.json` and,
when downloaded, `result-attempt-2.json` beside the original
`raw-response-attempt-*.txt` chat artifacts. No sample result is used as a backup
score. Case-level agent judges inherit the global output setting; explicitly set
`mode: final_message` to override it. Explicit `judges` members are independent.
See `examples/code-stats/evals/eval-agent-judge-file.yaml` for a runnable example.

A validated file can be recovered after a non-cancellation engine error even if
```

## docs/guide/windows.md：Known limitations（行 88-120）

```md
```powershell
go build -o bin/skill-up.exe ./cmd/skill-up
go test -race ./...
```

## Known limitations

- **Long prompts with Git Bash** — MSYS2 can truncate quoted command arguments
  near 8 KiB when launched by a native Windows process. Built-in CLI agents use
  prompt files for Windows runtime targets, including `agent_judge` invocations;
  `SKILL_UP_PROMPT_INLINE_MAX_BYTES` cannot enable inline prompts on those targets.
  Linux sandbox targets retain their configured threshold. On older releases,
  set `$env:SKILL_UP_PROMPT_INLINE_MAX_BYTES = "0"` in PowerShell before running
  skill-up to force file delivery.

- **Running real agents natively** — Claude Code / Codex / Qoder CLI are
  launched through a bash-based Node/nvm bootstrap. That bootstrap does not
  run under `cmd.exe`. To run full agent evals on Windows, either install
  Node.js and the agent CLIs yourself beforehand, or use WSL2.
- **`.ps1` script judges require a Windows target** — when the runtime target
  is POSIX (for example the `opensandbox` Linux sandbox), only `.sh` scripts
  are supported.
- **`cmd.exe` expands `%VAR%` inside arguments** — when no bash is discovered
  and the `cmd /d /s /c` fallback shell runs, literal `%NAME%` substrings
  inside command arguments are still expanded by cmd. There is no reliable
  command-line escape for this. Do not interpolate untrusted strings into
  shell commands. Install Git Bash (which skill-up auto-discovers) to avoid
  the cmd fallback entirely.

## Recommended workflow

- **Authoring and running script-judge evals** — native Windows works well.
  Prefer `.ps1` script judges, or install Git for Windows for `.sh` support.
```
