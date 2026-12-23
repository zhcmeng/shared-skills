# 改动范围与评测同步

Type: grilling
Status: resolved
Blocked by: （无）

## Question

这次改动改哪些文件、评测与测评怎么处理：

- 只改 `plugin/skills/nonfunctional-requirements/` 技能包内的文件，还是也要联动别处；
- `evals/nonfunctional-requirements/` 的 9 条用例与测试设计文档是否同步改；
- 是否建测评阶段、是否跑测。

## Answer

用户定下（2026-12-23）：

- 只改 `plugin/skills/nonfunctional-requirements/` 技能包：`references/checklist.md`、`references/nonfunctional-requirements-template.md`、`SKILL.md`、`README.md`。
- `evals/nonfunctional-requirements/` 不动：9 条用例与测试设计文档这次不改（用例里多处写死「18 条」「六个栏目」等，与改后的技能暂时对不上），列为范围外。
- 不建测评阶段、不跑测（评测材料没改，跑测说明不了改动对不对）。
- 交付前按仓库约定，把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致。
- 已查过没有其它联动：`coding-workflow` 的正文与 `detailed-design/references/criteria.md` 都不列非功能约束的类别。
