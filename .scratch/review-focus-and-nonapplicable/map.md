# 地图：写文档后列出最多 3 个章节标题与不适用文档不找用户确认

Label: wayfinder:map

## Destination

定下两个需求决策：四门技能（`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`）写完文档后，在对话里列出最多 3 个章节标题，供用户只审这几项；不适用的文档不再需要用户确认。本轮只做决策，不改技能文件，交给后续 coding-workflow 的需求与实施阶段。

## Notes

- 范围（用户确认，2026-12-31）：四门技能只在各自 `SKILL.md` 加提示规则，判据与模板不动；`coding-workflow` 只改不适用相关的用户确认，其它流程与 `references/` 不动；`detailed-design` 与其它文件不动。
- 相关技能：`shared-skills:requirements-doc`、`shared-skills:nonfunctional-requirements`、`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:coding-workflow`。
- 相关文件：`plugin/skills/requirements-doc/SKILL.md`、`plugin/skills/nonfunctional-requirements/SKILL.md`、`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/coding-workflow/SKILL.md`。
- 出发点：文档成品信息量太多，用户要么不看、要么不知道看什么；以及 coding-workflow 里不适用的结论文档还要用户确认后才继续。

## Decisions so far

- [写文档后列出最多 3 个章节标题](issues/01-review-focus-sections.md)：四门技能写完文档后在对话里列出最多 3 个章节标题，挑「用户读完就能决定这份文档是否通过」的章节（带标题），不凑数；不适用时写的结论文档不给；只改四门技能的 `SKILL.md`。
- [不适用文档不找用户确认](issues/02-nonapplicable-no-confirm.md)：阶段 1、2 不适用时的结论文档、非功能约束整份不适用的结论文档、改判为不适用，都不再找用户确认，结论文档直接冻结或标 `ready`，也不单独确认适用性判断；`plan.md` 写完后停下来交用户确认（用户可调整某个阶段）；只改五份 `SKILL.md`。

## Not yet specified

（暂无）

## Out of scope

- 改技能文件本身（`plugin/skills/` 下的正文、判据、模板）：本轮只做决策，改动留到后续 coding-workflow 需求与实施阶段。
- `detailed-design`、`coding-workflow` 的 `references/`、`checks/`、`evals/`、`GLOSSARY.md` 等其它文件。
- 抬版本号：等技能文件真正要改、交付前再抬。
