# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.16.0] - 2026-11-17

### Added

- Mocked MCP fixtures accept a `tools` map that defines each tool in one
  place: a required `response`, plus an optional `description` and
  `input_schema` advertised in `tools/list`, so Agents see the same tool
  metadata as against the real server. A tool that leaves the metadata out
  keeps the placeholder description and open object schema; the schema is
  advertised only, not enforced on calls. Existing `tool_responses` fixtures
  keep working unchanged and may sit beside `tools` for other tool names.

- Remove the qodercli project directory a run creates under
  `~/.qoder/projects` (or `~/.qoder-cn/projects` for the CN edition) when
  session cleanup is requested. The directory is removed only when every
  transcript in it records this workspace, so the shared-directory and
  unproven-ownership safeguards apply to qodercli exactly as they do to Claude
  Code.

### Fixed
- Correct the contribution guide to describe the existing CLA Assistant process
  and employer-authorization considerations.
- Place Codex's `--output-last-message` before `resume` so resumed turns work
  with the default Codex 0.80.0 CLI. Custom providers now accept
  `engine.kwargs.wire_api: responses` for newer Codex versions that removed
  Chat Completions support. The default remains `chat` for 0.80.0 compatibility;
  selecting `responses` requires a Responses-capable endpoint.
- Check eval-level and case-level mocked MCP fixtures during `validate`, including
  missing files, YAML errors and invalid tool definitions, without starting servers.
- Warn when a non-empty case-level `judge` has no `type` and its fields are
  ignored in favor of the eval judge. `validate` and `run` preserve the
  existing fallback behavior; omitted, empty and null blocks inherit without
  a warning. Explicitly typed overrides and validation against an eval-level
  `judges` list are unchanged.
- Stop writing mocked MCP servers into the user's global Codex config. The
  `codex` engine now defines each mocked server on the `codex exec` command,
  including resumed turns, with `-c mcp_servers.<name>...` overrides, instead
  of running `codex mcp add`, which replaced a same-named server of the user's
  and left the mock in `~/.codex/config.toml` after the run. The mock's script
  is written to a temporary file per run. A run fails early when that config
  already has a server with the mocked server's name, when the config cannot
  be listed, or when the name is not a valid Codex config key. Real MCP servers
  are still installed with `codex mcp add`.
- Reject `report.formats` values other than `json`, `junit` and `html` during
  configuration validation. An unknown value used to pass validation and then be
  silently skipped by the runner, which still printed that the reports were
  saved, so a typo produced no report at all. The runner now also returns an
  error if an unsupported format reaches it without going through validation.
- Stop reporting a successful Claude Code answer as a provider rate-limit or
  authentication failure when its text mentions phrases such as "rate limit" or
  "authentication error". Answer text is scanned for these failures only when
  the run exits non-zero or the text is an error report; stderr, Claude Code
  `API Error:` output, JSON result events flagged `is_error`, and API errors
  recorded in the session are still detected.
- Preserve OpenSandbox stdout/stderr line boundaries when joining execution
  output messages. Multi-line commands such as artifact listing now split
  correctly, while messages that already carry a trailing newline are not
  double-spaced.
- Remove the Claude Code project directory a run creates under
  `~/.claude/projects` when `environment.cleanup_sessions: true` or
  `--cleanup-sessions` asks for it and the workspace is deleted, so eval
  sessions stop accumulating in the user's own history. Off by default; an
  explicit `--cleanup-sessions=false` overrides `cleanup_sessions: true`, and
  `--no-delete` keeps both and reports the skip. A directory is removed only
  when every transcript in it records this workspace, parsed from its identity
  fields rather than string-matched, and directories whose ownership is unclear
  are kept. An agent without support for cleanup is reported instead of
  silently skipped.
- Run judges when `post_condition.on_fail: skip_remaining` fails on the final conversation turn, including single-turn conversations.
- Install a Skill under the `name` declared in its `SKILL.md` frontmatter
  instead of its source folder's name, so the Agent lists and invokes it by its
  own name when the folder is named differently (for example a snapshot copy).
  A Skill without a usable declared name keeps the folder name. The agent judge
  prompt and reports name each judge Skill the same way. Two `skills` or
  `judge.skills` entries that would be installed into the same directory are
  now rejected instead of being merged.

### Changed
- Update the OpenAI Go SDK to 3.97.0 and pflag to 1.1.0.

### Upgrade notes and known limitations
- **Session cleanup is opt-in:** Claude Code and Qoder session directories are
  removed only when cleanup is requested and ownership can be established.
  `--no-delete` retains the workspace and session data.
- **Validation:** invalid report formats and mocked MCP fixture definitions now
  fail early. Non-empty case `judge` blocks without a `type` still inherit the
  eval judge, but now warn when their fields are ignored.
- **Skill names:** installation now uses the `SKILL.md` frontmatter name when
  available. Correct duplicate declared names that would share an installation
  directory before upgrading.
- **Codex wire API:** the default remains `chat` for Codex 0.80.0. For newer
  CLIs that removed Chat Completions, explicitly select
  `engine.kwargs.wire_api: responses` and use a Responses-capable endpoint.
- **GitHub Action availability:** this CLI release does not update the official
  Action's pinned runner image, which still bundles skill-up `0.7.0`. Its
  `skill-up-version` input does not override the preinstalled binary. Using these
  CLI features in the Action requires a separately updated or custom image.

## [0.15.0] - 2026-11-09

### Added
- Add `skill-up compare <result.json> <result.json>...` for offline
  comparison with self-contained HTML, shareable Markdown, text, and JSON
  reports, an overview and case matrix across all runs, per-candidate baseline
  comparisons, input paths as default labels, explicit label
  overrides, and optional regression and token-growth gates. HTML extends the
  existing report with a comparison tab and run selector, retaining the original
  case details and leaving existing report output unchanged. Comparison supports
  selecting any two input files and reviewing aligned prompts, responses, and
  grades side by side without changing CI gate references. Color-code pass rates,
  case statuses, and metric changes, with cost/time direction handled separately.
  Document primary-result selection for cross-file comparisons; use canonical
  primary cases in the interactive viewer, and keep dropdowns and multi-run
  tables readable with padding, wrapping, and horizontal scrolling. Align the
  Compare controls, collapse secondary explanations, and omit empty Benchmark
  tabs in comparison mode.
- Expose the framework-owned `SKILL_UP_VARIANT` execution group to setup and subsequent runtime commands across none, Docker, and OpenSandbox; reject the reserved name in `environment.env`.
- Add opt-in `judge.output.mode: file` for agent judges, with per-attempt JSON
  templates, strict validation, isolated correction retries, and result artifacts.

### Changed
- Strengthen `skill-upper` evolution with original/candidate comparisons,
  evidence-based acceptance and reversion, and regression checks. Keep the
  English and Chinese Quick Start prompts linked to that canonical workflow.
- Require Go 1.26 or later for source builds and update the Go CI toolchain.
- Update the OpenAI Go SDK to 3.86.0, Anthropic Go SDK to 1.84.0,
  OpenSandbox Go SDK to 1.1.1, OpenTelemetry to 1.47.0, and DeepSeek Harness
  packages to 0.1.5-rc.3 while retaining the required cordis 4.0.2.

### Fixed
- Reject API keys in custom-engine local file paths and working directories before
  filesystem operations, and redact workspace validation errors returned to callers.
- Reject Qoder CLI error envelopes and unfinished `tool_use` results even when
  the process exits zero, retaining session artifacts for diagnosis and valid
  file-verdict recovery. Reject reported model fallbacks and prevent agent judges
  from accepting a verdict from an unavailable requested model. Update the file
  judge example to the current Fast tier.
- Preserve multi-turn post-condition failure reasons in the HTML cross-run case comparison when judging was not reached.
- Use patched Vite/esbuild dependencies for the documentation site while
  retaining VitePress 1.x.
- Remove overflow-prone runtime kwargs preallocation while preserving
  eval-over-user precedence and independent merged maps.
- Avoid logging API key fragments and redact secrets in custom-engine
  output-file paths and errors without changing file operations or fallbacks.
- Expand full-value `$VAR` references in real MCP headers and OpenCode endpoints, matching the existing `${VAR}` form.
- Restore the Docker Action's temporary home ownership and owner permissions on exit so private engine state does not block self-hosted runner cleanup.
- Isolate `context.git.apply_diff` uploads per invocation so parallel cases cannot overwrite patches with the same filename. Remove the uploaded patch after applying it, including on failures and cancellation.
- Reject whitespace-only `input.prompt` and `input.turns[].content` during validation while preserving mutual-exclusion semantics and the original prompt bytes.
- Clarify nested YAML comments and keep `skill-upper` scaffolding focused on
  the requested cases and scoring contract. Accept read-only checksum queries
  in the localized-regression judge while rejecting checksum manifest modes.
  Keep credential-probe verification within the caller's allowed command profile.
- Add `case_results[].judge_recovery` metadata to reports when an agent judge verdict is recovered after a call error, distinguishing recovered output from a healthy judge call.
- Keep MCP tool calls and shell commands in Codex transcripts built from the session file, so `tool_called` matches calls that newer Codex CLIs make from their code tool. A failed Codex MCP call now keeps its error message as the tool result.
- Find Codex session files under `$CODEX_HOME/sessions` when `CODEX_HOME` is set, instead of always under `$HOME/.codex/sessions`.
- Let Codex call the MCP servers skill-up installs on the `none` runtime. Codex rejected these calls under `--sandbox workspace-write` with "approval policy is never"; skill-up now approves tool calls for those servers only, with the sandbox kept. Server names outside `^[A-Za-z0-9_-]+$` are not covered.
- Read the files listed in Anthropic `evals.json` entries from the Skill root during `skill-up import` and `skill-up run --auto`. Cases previously received each file's path as its content; a missing file or a path outside the Skill now fails with a clear error.
- Reject unknown YAML fields in eval and case configs, including nested fields and merged keys, using strict decoding. Case-name filters run before strict case decoding; merged judge blocks retain presence checks. This prevents misspelled judge blocks from silently passing with zero checks.

### Upgrade notes and known limitations
- **Source builds:** Go 1.26 or later is now required. Prebuilt CLI archives do
  not require a locally installed Go toolchain.
- **Strict YAML validation:** unknown fields, including nested fields and merged
  keys, now fail config loading. Remove obsolete keys and correct spelling before
  upgrading. Run `skill-up validate` on each suite to check all cases; case-name
  filters in `skill-up run` select cases before strict case decoding.
- **Qoder execution and scores:** error envelopes, unfinished `tool_use` results,
  and reported fallbacks from a requested model now fail even if the CLI exits
  zero. Previously accepted runs may therefore fail after upgrading. Check the
  retained artifacts, update the Qoder CLI, and select an available model as
  appropriate. File-mode verdict recovery does not accept an unavailable
  requested model.
- **Multi-turn evaluation:** a failed `post_condition` with
  `on_fail: skip_remaining` on the final turn (including a one-turn conversation)
  still forces FAIL and skips judging. The fix proposed in
  [#380](https://github.com/alibaba/skill-up/pull/380) is not included.
- **GitHub Action availability:** this CLI release does not update the official
  Action's pinned runner image, which still bundles skill-up `0.7.0`. Its
  `skill-up-version` input does not override the preinstalled binary. Using these
  CLI features in the Action requires a separately updated or custom image.

## [0.14.0] - 2026-10-20

### Added
- Support explicit `judge.engine` configuration independent of the evaluated agent,
  reusing engine/model connection resolution and provisioning the judge CLI in
  Docker and OpenSandbox runtimes. Detect known judge protocol mismatches before
  agent execution.
- Support sequential `judges` over one Agent execution in the same runtime,
  including Docker and OpenSandbox. Each Agent judge starts a fresh session;
  verdicts and artifacts remain separate while filesystem changes are shared.

### Changed
- Multi-judge evaluation uses a shared runtime for `none`, Docker and OpenSandbox,
  replacing the earlier `none`-only snapshot/fork implementation. Judge writes,
  installed dependencies, services and volumes can affect later judges and the
  original Agent workspace. Per-judge filesystem isolation remains future work
  tracked in [#308](https://github.com/alibaba/skill-up/issues/308).
- Corrected expect-gate and rule-based scoring can lower benchmark scores for
  unchanged evaluation inputs compared with earlier releases. Account for this
  scoring change when comparing results across versions.

### Fixed
- Preserve localized regression literals and unrelated existing cases in
  `skill-upper`; add read-only planning and external-evidence review paths,
  explicit field-comment guidance, and behavioral regression cases.
- Make `skill-upper` credential checks report configuration presence without
  printing secret values, and account for engine-specific authentication and
  saved credentials before treating a missing environment variable as a blocker.
- Reapply each OpenCode judge's resolved provider connection, including legacy
  `judge.model` members, so sequential judges do not inherit a sibling endpoint.
- Deliver built-in CLI agent prompts through files on Windows targets to avoid
  MSYS2 bash truncating quoted command arguments near 8 KiB, including long
  `agent_judge` prompts. Linux sandbox targets retain the configured inline
  threshold even when skill-up runs on a Windows host.
- Accept relative `--output-dir` paths for `agent_judge` cases. The judge context
  host directory is now resolved to an absolute path before materialization, so a
  relative output directory no longer fails with a misleading "escapes context
  dir" error. Path traversal remains rejected.
- Initialize independent OpenCode judges with their own provider endpoint and API-key binding,
  clearing runner-derived provider settings when the judge selects the default endpoint.
- Preserve skipped judge outcomes and grouped evaluation artifacts when a case
  exits before judging, including failed multi-turn post-conditions and execution errors.
- Keep configured single-judge assertions in the scoring denominator when an
  `expect` gate fails, assigning skipped assertions no credit and marking them
  with `skipped: true`. Debug judging uses the same expect scoring. Rule-based
  scoring now includes every configured failure and success rule, with success
  rules skipped after a failure rule matches. Case verdicts and agent-judge
  thresholds retain their existing semantics.
- Display skipped assertions separately from evaluated failures in HTML,
  Markdown, and benchmark Markdown reports, including HTML summary counts.
- Serve the DeepWiki badge from the repository in both READMEs to avoid broken
  images when the external badge endpoint is unavailable.

## [0.13.0] - 2026-10-09

### Added
- When a custom engine is killed by the case deadline before writing its
  session result (and stdout carries no usable result), skill-up synthesizes
  a minimal `session-result.json` with `exit_code` 124 and a stderr marker,
  and archives it directly into the per-case output directory at
  `outputs/agent/run/session-result.json`. The runtime workspace is never
  given a synthesized copy, and the file is not exposed to judges. A stdout
  fallback that parses as a session result is preserved instead of being
  replaced (an interrupted run still fails, with its exit code coerced
  non-zero).
- Add an `opencode` Agent Engine for local and isolated runtimes, including
  CLI installation, JSON event transcripts, multi-turn session resume, and
  runtime-scoped MCP and provider configuration. OpenCode treats slashed model
  IDs as opaque when no provider is specified; skill-up does not infer a
  provider from `--model`.
- Prepare OpenCode routing and CLI installation in the GitHub Action runner
  image, with live none-runtime and OpenSandbox model E2E coverage. The
  published Action image needs a compatible skill-up release before OpenCode
  is available to Action callers.
- Add scenario-driven simulated user replies for mixed fixed/model-generated
  turns and autonomous multi-turn evaluations, with an independent OpenAI Chat
  Completions or Anthropic Messages model connection and bounded execution. The canonical `skill-upper` guidance,
  templates, and regression case now cover both modes. The default example uses the
  live-tested local OpenCode/DashScope `qwen3.8-max` configuration; credential-gated
  model E2Es check both dialogue modes, session continuity, and actual
  `skill-upper` scaffolding with an explicitly configured judge. Simulator decisions accept
  complete JSON code fences while retaining strict field and policy validation.
  All simulator-backed follow-up turns require Agent session continuity, including
  fixed messages after generated turns.
- DSH's opt-in observer now links the next same-session user turn after a
  single completed Skill use as an unclassified follow-up candidate.
  `collect_skill_feedback` gathers recent observations and follow-ups for
  review before proposing a Skill change.
- Add a code-stats regression case that verifies project source counts exclude dependency directories.
- Tagged releases now attach self-contained Codex and DeepSeek Harness
  plugin archives assembled with the canonical `skill-upper` source, including
  checksums and attestations without publishing to an external registry. Plugin
  build output is generated under ignored `dist/` paths, so the repository no
  longer tracks a second copy of the Skill.
- Rename the Codex host plugin from `skill-up-observer` to `codex-skill-up`
  and move the observation schema and cross-host fixtures under
  `schemas/skill-observation`. Existing `plugin-data/skill-up-observer` storage
  remains unchanged so local observations survive the rename.
- Add an experimental DeepSeek Harness plugin bundle that exposes structured
  validation, background evaluation, report-summary, and before/after
  comparison tools together with the canonical `skill-upper` Skill. Its
  opt-in observer captures only explicitly invoked or successfully loaded
  Skills from durable DSH session events, applies local redaction, supports
  review and approval, and writes non-overwriting candidate cases with
  validation rollback.
- `skill-up run --workspace <dir>` can now evaluate a local `none` runtime in
  an existing, externally owned workspace when case parallelism is one. The
  workspace is always preserved; `--no-delete` also remains available to keep
  workspaces and containers created by skill-up. Agent-judge diff capture uses
  an isolated temporary Git repository, so skill-up does not commit, stage, or
  invoke repository-configured clean/process filters while taking its
  before/after snapshot. Selected cases, retries, and iterations intentionally
  share the directory sequentially, so setup and agent changes carry forward.
  Report directories that overlap the external workspace are rejected before
  cleanup, event logs must remain outside it, nested skill installation avoids
  recursively copying its own target, and snapshot paths are handled literally
  on POSIX shells.

### Changed
- Upgrade the GitHub Action runner image and live model E2E to QoderCLI 1.1.41,
  and run two QoderCLI self-eval cases concurrently.
- Publish the canonical `skill-upper` instructions and reference guides in
  English while retaining the Chinese overview and language-specific eval
  fixtures.
- Clarify in the English and Chinese READMEs that the evaluation CLI also
  supports agent-only and workspace evaluations without a Skill, alongside
  the Skill evolution workflow, and place its evaluation loop in the context
  of harness engineering. Describe per-case MCP installation and workspace
  fixture uploads.

### Fixed
- Compare structured tool arguments by JSON value in `tool_called` and
  `tool_called_in_turn`, preventing different arrays, objects, or scalar types
  with identical display text from being scored as matching arguments.
- `skill-up validate` (and the pre-run validation in `skill-up run`) now
  rejects `rule_based` assertions that set none of the supported matcher
  fields. Unknown matcher keys are silently dropped by non-strict YAML
  parsing, so a typo such as `output_not_contains` previously passed
  validation and then either failed late with `unknown_rule` in success
  position or silently no-oped in failure position, letting cases pass
  with zero assertions evaluated.
- `SessionInput` no longer carries the `custom.kwargs` map. The local transport
  writes that payload into the runtime workspace, so the map was readable by
  the agent under test, bypassing the config-time rule that already rejects
  `${kwargs}` / `${kwargs_json}` / `${session_input}` in command-line contexts
  because a kwarg value may be credential-shaped. Wire kwargs explicitly with
  `${kwargs.<key>}` in `custom.local.args` / `custom.env` /
  `custom.http.headers`, or with `${kwargs}` in `custom.http.request_body`.
- DeepSeek Harness plugin tests now use a committed lockfile and an exact
  `0.1.5-rc.2` host peer set, preventing newer release candidates from making
  CI dependency resolution nondeterministic.
- Qoder CLI now receives explicit model names and custom IDs in initial,
  stdin, and resumed calls instead of silently discarding values outside the
  historical five tiers. Model availability is validated by Qoder; failures
  retain model context without falling back to the default. Global/CN
  authentication and provider isolation are unchanged.

### Upgrade notes
- **Codex plugin rename:** disable or uninstall the earlier `skill-up-observer`
  plugin before installing `codex-skill-up` to avoid duplicate hooks. Install
  the self-contained `codex-skill-up_0.13.0.tar.gz` release bundle using your
  Codex host's plugin installation flow. Observations remain in
  `$CODEX_HOME/plugin-data/skill-up-observer`; no data move is needed. See the
  [Codex plugin guide](plugins/codex-skill-up/README.md).
- **Custom engine kwargs:** engines that read `SessionInput.kwargs` must instead
  receive their parameters explicitly. Use `${kwargs.<key>}` in
  `custom.local.args`, `custom.env`, or `custom.http.headers`; HTTP request
  bodies can also inject the whole map with `${kwargs}`. Keep credentials in
  the credential/environment configuration. See the
  [custom engine guide](docs/design/custom-engine.md#custom-parameters-kwargs).
- **Experimental DSH plugin:** the release archive version follows the CLI
  version; `0.13.0` does not change the plugin's experimental status. Plugin
  tests pin the DSH host peer set to `0.1.5-rc.2`; compatibility with newer
  hosts must be verified separately. See the
  [DSH plugin guide](plugins/dsh-skill-up/README.md).
- **GitHub Action availability:** this CLI release does not update the official
  Action's pinned runner image, which still bundles skill-up `0.7.0`. New CLI
  capabilities, including OpenCode and user simulation, require a separate
  runner-image upgrade. The `skill-up-version` input only provides a fallback
  for custom images without skill-up; it does not replace the CLI in the
  official image.

## [0.12.0] - 2026-09-18
