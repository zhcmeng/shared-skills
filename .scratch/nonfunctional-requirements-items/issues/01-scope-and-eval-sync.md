# 改动范围与评测同步

Type: grilling
Status: resolved
Blocked by: （无）

## Question

这次改动改哪些文件、评测与测评怎么处理：

- 只改 `plugin/skills/nonfunctional-requirements/` 技能包内的文件，还是也要联动别处；
- `evals/nonfunctional-requirements/` 的用例与测试设计文档是否同步改；
- 是否建测评阶段、是否跑测。

## Answer

用户定下（2026-12-31）：

- 只改 `plugin/skills/nonfunctional-requirements/` 技能包：`references/checklist.md`、`references/nonfunctional-requirements-template.md`、`SKILL.md`（`README.md` 已是一句话、无计数，不改）。
- `evals/nonfunctional-requirements/` 不动：用例与测试设计文档这次不改（用例里多处写死旧计数），列为范围外。
- 不建测评阶段、不跑测。
- 交付前按仓库约定，把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致。
