# 地图：requirement-clarification 技能

Label: wayfinder:map

## Destination

把 requirement-clarification 技能规格所需的决策定完，交给下一个会话写 `SKILL.md` 并建进 shared-skills。本次只建图与票，不写规格、不建技能。

## Notes

- 技能定位：独立的「需求澄清」技能，把功能、边界、非功能约束纳入需求。范围限《工程-软件生命周期信息模型》§2.2。
- 工作形态：先审已有需求、标出缺的项、只问缺的那几项；追问到底，不给默认值或常见档位——非功能数字是需求的一部分。
- 产出形态：仅作为模型的上下文，不独立出文档；出文档靠用户环境已有的工作流。
- 名称与触发：目录名 `requirement-clarification`；自动触发加手动调用；description 写明与 `test-case-design` 的分界（它管从已有需求写测试用例）。
- 不写验证字段：验证是测试环节的事，留给 `test-case-design`。
- 来源文档 `C:\Study\work\pages\工程-软件生命周期信息模型.md` 不在仓库内，不能引用这个本机路径；§2.2 的要点内联进技能正文。
- 落地时按仓库约定：`plugin/skills/requirement-clarification/SKILL.md`、README 表格加一行、版本号抬中间位（新增技能）、跑 `bash checks/verify.sh --changed`。
- 产物目录按 `C:\investment\.claude\rules\coding-workflow.md` 划分：本目录放 `map.md` 与 `issues/`；票解完、Not yet specified 清空后写 `plan.md`；每个阶段的设计与计划放 `stages/stage-design-N.md`、`stages/stage-plan-N.md`，子阶段用小数编号；`glossary.md` 按需建。流程为 wayfinder 解票 → `plan.md` 拆阶段 → 每阶段依次 `superpowers:brainstorming`（设计获批）与 `superpowers:writing-plans`（计划确认）后执行。

## Decisions so far

<!-- 还没有解掉的票；已定的目的地与范围在上面两节。 -->

## Not yet specified

- 技能正文的最终措辞、示例与文件结构：等下面几张票答完再写。

## Out of scope

- 技能建成后的测评：交给 `skill-upper` 与 `skill-judge`，不在本次建技能的范围内。
- 做成常驻规则：用户要的是 skill，不是 `plugin/rules/` 下的规则。
- §2.2 以外的生命周期环节（开发、测试、发布、部署、排查、维护）：超出「需求澄清」的技能范围。
