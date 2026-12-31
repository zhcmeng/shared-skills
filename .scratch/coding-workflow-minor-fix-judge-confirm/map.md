# 地图：默认修复全部 Minor 与 skill-judge 反馈后交用户确认

Label: wayfinder:map

## Destination

定下两条对 `coding-workflow` 的规则改动：开发阶段执行实施计划时，评审报出的 Minor 默认全部修掉；只有修 Minor 需要改上游文档（需求文档、非功能需求文档要重新确认；已冻结的架构设计、高层设计要解冻或重新批准）时才停下问用户，用户可只处理其中一部分。skill-judge 返回反馈后不再自动修改，交用户确认修哪些，用户可只修一部分或全不修。本轮只做决策，不改技能文件，交给后续 coding-workflow 的需求与实施阶段。

## Notes

- 范围（用户确认，2026-12-31）：只改 `plugin/skills/coding-workflow/` 下的规则文本；不改 `superpowers` 第三方技能原文，也不改其它技能与文件。
- 现状：`coding-workflow` 1.46.29。开发阶段执行实施计划走 `superpowers:executing-plans` / `superpowers:subagent-driven-development` 原文，评审报出的 Minor 记 `minor (deferred)`、永不进修复轮，收尾列进「Deferred minors」；skill-judge 阶段规则在 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`，现在是「审出的问题全部修到没有问题……不交用户挑」，当前会话自动修、同一子代理复审到没有问题。
- 相关技能：`shared-skills:coding-workflow`、`superpowers:executing-plans`、`superpowers:subagent-driven-development`、`shared-skills:skill-judge`。
- 相关文件：`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/skill-judge-dispatch.md`。
- 出发点：最近几个需求的最终评审都出现「2 条 Minor 记 deferred」；用户提出这两条改动。

## Decisions so far

- [默认修复全部 Minor，涉及上游文档时停下问用户](issues/01-default-fix-minors.md)：开发阶段评审报出的 Minor 默认全部修掉；只有修它要改上游文档（需求文档、非功能需求文档要重新确认；架构设计、高层设计的 ① 档退回 `draft` 或 ② 档保持 `frozen` 的同步修订）才停下问用户、用户可只处理其中一部分；修复方式照 superpowers 原文，不重写；用户不处理的记 deferred、列收尾清单。
- [skill-judge 反馈后交用户确认](issues/02-judge-feedback-user-confirm.md)：问题清单交用户，用户按编号选要修的问题（可只修一部分或全不修）；阶段完成判据改为用户选中的都修完且复审判定没有待定的新引入问题；复审报的新引入问题同样交用户确认。

## Not yet specified

（暂无）

## Out of scope

- 改技能文件本身（`plugin/skills/` 下的正文）：本轮只做决策，改动留到后续 coding-workflow 需求与实施阶段。
- 改 `superpowers` 第三方技能原文（`executing-plans`、`subagent-driven-development`）：只在 `coding-workflow` 写覆盖它的规则。
- 改 `coding-workflow` 的其它规则、其它技能、`checks/`、`evals/`、`GLOSSARY.md`。
- 抬版本号：等技能文件真正要改、交付前再抬。
