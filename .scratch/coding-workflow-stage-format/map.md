# coding-workflow 阶段产物格式

## Destination

`coding-workflow` 规则明确要求：每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写，实施计划按 `superpowers:writing-plans` 写；有测评时，测评独立成一个阶段，不与开发混在一个阶段，并按 `shared-skills:test-case-design` 设计，不因改动大小而省略。

## Notes

- 规则只写「按技能」，不抄 `brainstorming` 的栏目或 `writing-plans` 的头部细节。
- 改 `plugin/rules/coding-workflow.md` 与 `.claude/rules/coding-workflow.md` 两份副本，由 `25-rules-sync.sh` 校验一致。
- 不适用层保持现状：仍只写结论文档，不跑两个技能。
- 需求环节与 wayfinder 不受影响。
- 改的是原有内容，版本号抬最后一位。
- 评测材料 `evals/coding-workflow-rules/` 在本次范围内：补评测用例覆盖新规则，同步测试设计文档与全部夹具，按实施方案规格说明跑测。

## Decisions so far

- [规则文本与落点](issues/01-rule-text.md)：在第 3 节开头加一句「每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写，实施计划按 `superpowers:writing-plans` 写」；不适用层、需求环节、wayfinder 都不动。
- [评测独立成阶段](issues/02-eval-stage.md)：规则新增——有测评时，测评独立成一个阶段，不与开发混在一个阶段；测评按 `shared-skills:test-case-design` 设计，不因改动大小而省略。

## Not yet specified

（暂无。）

## Out of scope

- 取消不适用层，让阶段 1、2、3..N 全部执行。
- 改需求环节或 wayfinder 的流程。
- 改各设计技能的文档（`architecture-design` 等）。
- 改 `brainstorming` 或 `writing-plans` 技能本身。
- 不改 `skill-up` 跑测框架、判官模型或评测运行环境；不放宽现有用例判据。
