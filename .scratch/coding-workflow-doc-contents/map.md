# 地图：coding-workflow 详细设计的核心算法表现形式怎么写

Label: wayfinder:map

## Destination

定下核心算法（处理逻辑与判断顺序）的表现形式怎么写：放哪份文档哪一栏、按算法特点选什么形式、改哪个技能的哪个文件，足以交给后续 coding-workflow 流程进入需求与实施。本轮只做决策，不改技能文件。

## Notes

- 范围（用户确认，2026-12-31 按 1.46.27 校正并收窄到只做核心算法）：只改 `detailed-design` 的 `references/criteria.md` 判据 10；`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`coding-workflow` 与第三方技能不改。
- 版本基线：1.46.27（2026-12-31）。现行详细设计判据 1–15 条，判据按实施子阶段收敛、只审本份新增或改动；核心算法是判据 10「算法与判断顺序」，在「处理逻辑与错误」一组。
- 原型（讨论用，已随仓库提交）：[core-algorithm-preview.md](prototype/core-algorithm-preview.md)。
- 相关技能：`shared-skills:detailed-design`、`shared-skills:coding-workflow`；`superpowers:brainstorming` 的 Written Design 栏目结构。
- 相关文件：`plugin/skills/detailed-design/references/criteria.md`。
- 触发：用户提出 `plugin/skills/coding-workflow/` 缺少核心算法（含表现形式，如时间轴、流程图、时序图、表格、编号步骤等），问放到哪些文档中合适。

## Decisions so far

- [核心算法的表现形式怎么规定](issues/04-core-algorithm-forms.md)：`detailed-design` 判据 10 的「合格」补按算法特点选形式的要求与对照表（时间轴、流程图、时序图、表格、编号步骤；不含线段图），写进 `stages/stage-design-<子编号>.md` 的「处理逻辑与错误」一组；补写时保留判据 10 原有的「只对本份设计新增或改动到的处理入口」限定。

## Not yet specified

（暂无）

## Out of scope

- 改技能文件本身（`plugin/skills/` 下的正文、判据）：本轮只做决策，改动留到后续 coding-workflow 需求与实施阶段。
- 核心算法以外的设计文档内容：2026-12-31 用户决定本地图收窄到只做核心算法。
- 改 `requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`coding-workflow` 与第三方技能（`superpowers:brainstorming`、`superpowers:writing-plans`）。
- 抬版本号：等技能文件真正要改、交付前再抬。
