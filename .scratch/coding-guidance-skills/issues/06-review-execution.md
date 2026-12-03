# 审查由谁执行、报告放哪

Type: grilling
Status: open
Blocked by: 02, 03, 04

## Question

骨架审查文档要求实现前审骨架、模块完成后复审，其中外来写法审查明确要求「独立代理」。技能是知识提供者，不接管流程，所以要定审查这个动作由谁落。

### 已定边界（来自票 03）

- 不新增独立审查技能，也不新增本项目自己的实现后复审。
- 审查动作、审核子代理、修复循环和最终审核沿用 `superpowers:executing-plans` 与 `superpowers:subagent-driven-development` 的既有机制。
- 审查依据由四门技能分别提供：三门设计技能给设计判据，`language-idioms` 给语言判据。
- 不新增独立审查报告目录；`writing-plans` 实施计划不添加自定义状态或审查字段。

### 仍待确认

1. **设计阶段的检查由谁执行**：设计文档在 `writing-plans` 之前需要一次技术检查，但该时点没有第三方执行技能在场。候选：
   - A：由 `superpowers:brainstorming` 的 builder check 子代理承担，设计技能只提供判据；
   - B：由用户自己按设计技能提供的判据核对，不派子代理；
   - C：由宿主会话自己按判据检查。
2. **审查完成条件如何表达**：设计文档的 `Status`（票 07 的状态方案）是否就是设计检查的完成标志，还是需要额外记录检查结论。
3. **实现过程中发现设计缺陷时**：由 `executing-plans` / `subagent-driven-development` 的 `Ruling:` 机制记录，还是必须停在实现、回到设计阶段。票 03 已定「计划阶段发现会改变设计的语言问题回 brainstorming」，实现阶段的同类问题如何处理仍需确认。

## Answer

（待解）
