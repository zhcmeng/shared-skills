---
description: 按 coding-workflow 规则走完整流程：需求环节、plan.md、设计阶段（builder check 与用户批准）、writing-plans 与执行；wayfinder 仍由用户输入，不跳过任何环节。
disable-model-invocation: true
argument-hint: "[需求描述]"
---

调用本命令即要求你按 `coding-workflow` 规则走完整流程。先确认当前需求是否已经跑过 wayfinder：没有，就要求用户输入 `/mattpocock-skills:wayfinder` 并等待，不能代替用户输入或自行调用该技能；已经跑过，就从需求环节继续。之后依次完成 `plan.md`、设计阶段（builder check 与用户批准）、`writing-plans` 与执行；缺输入向用户提问，未经用户明确批准不得跳过任何环节。
