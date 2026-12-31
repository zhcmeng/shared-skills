# 默认修复全部 Minor，涉及上游文档时停下问用户

Type: grilling
Status: resolved
Blocked by: （无）

## Question

1. 「minors」指哪类问题？
2. 什么情况停下来问用户？
3. Minor 怎么修、修完要不要复审？规则写在哪里？
4. 用户选择不处理的 Minor 怎么记？

## Answer

- minors 指开发阶段执行实施计划时，`superpowers:executing-plans` / `superpowers:subagent-driven-development` 的任务评审与最终评审（task review / final review）报出的 Minor 等级发现；原文把它们记 `minor (deferred)`、永不进修复轮。
- 默认修掉全部 Minor。只有修某个 Minor 需要改上游文档时，停下问用户是否处理，用户可只处理其中一部分：
  - 需要改 `requirements.md` 或 `nonfunctional-requirements.md`（按现行规则退回 `needs-info`，重新交用户确认）；
  - 需要改已冻结的 `architecture-design.md` 或高层设计文档（`high-level-design.md`、`high-level-design/stage-N.md`）：① 档退回 `draft` 重新批准，或 ② 档保持 `frozen` 的同步修订、重新交用户批准。
  修当前实施子阶段设计文档 `stages/stage-design-<子编号>.md`、实施计划、代码或测试的，不问，直接修。
- 修复方式照 superpowers 原文的修复 pass（一次 pass，能测的修复走 TDD，不派二次复审）；`coding-workflow` 不重述这些细节，只写与原文不同的规则：默认修掉全部 Minor；涉及上游文档时停下问用户。
- 用户选择不处理的 Minor（含全部不选时）照原文记 `minor (deferred)`、列入收尾的「Deferred minors」清单，不转成 `Ruling:`。
