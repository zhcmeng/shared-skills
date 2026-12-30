# 是否进行 skill-judge

Type: grilling
Status: resolved
Blocked by:

## Question

本次改动落在技能包上（按已定票 10、01、08，改动 `plugin/skills/coding-workflow/` 与 `plugin/skills/detailed-design/`；高层 `plugin/skills/high-level-design/` 不改——最终以需求环节确定的改动清单为准），均为 `coding-workflow` 第 4 节需求环节第 9 条定义的技能包目标，触发询问：本次是否进行 `skill-judge`？选项为「进行」（默认）与「不进行」，全需求只问这一次。

选「进行」时在全部开发阶段之后、测评阶段（如进行）之前建一个 `skill-judge` 阶段，一个阶段覆盖本次全部技能包目标。

**推荐答案**：

- 进行（默认）。

## Answer

2026-12-30 用户明确回答「做 skill-judge」，拍板为**进行**：

- 需求环节在 `requirements.md`「改动项与改动边界」栏写「skill-judge：进行」，判断在需求级做一次。
- skill-judge 目标：按已定改动落点，本次改动的技能包为两个包目标——`plugin/skills/coding-workflow/` 与 `plugin/skills/detailed-design/`（一个包内改动文件合为一个目标）。根目录 `GLOSSARY.md`、`.scratch/` 需求产物、两处版本号文件（`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）不属于第 9 条的三类目标；`high-level-design/` 不改。需求环节定稿时按最终改动文件清单复核一次；若执行中途新增落在三类目标上的文件，按第 6 条缺口回退与第 9 条重判、重问。
- 按写 `plan.md` 一条与第 5 节 skill-judge 段建**一个** `skill-judge` 阶段（类型标 `skill-judge`），排在全部开发阶段之后（本次不进行测评，无测评阶段，因此无需排在测评之前）；`plan.md` 四项照填，一个阶段覆盖上述全部目标包。
- 执行规则按 `references/skill-judge-dispatch.md`：派通用子代理触发 `shared-skills:skill-judge` 审全部目标，出问题清单 → 主代理修复 → 同一子代理复审，直到没有问题；本次新引入与目标原有旧问题一并修到没有问题；本阶段不做设计/计划/`criteria-checker` 等。
