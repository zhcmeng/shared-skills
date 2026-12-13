# 规则文本与落点

Type: grilling
Status: resolved

## Question

在 `coding-workflow` 规则里加一句，要求每个适用的设计阶段按两个技能出设计与计划。定：

- 加在哪一节、原句怎么写。
- 不适用层、需求环节、wayfinder 是否受影响。
- 两份副本与检查。

## Answer

- 加在第 3 节「设计阶段的技术检查与文档状态」开头。
- 原句：「每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写，实施计划按 `superpowers:writing-plans` 写。」
- 只写「按技能」，不抄 `brainstorming` 的栏目或 `writing-plans` 的头部与任务结构。
- 不适用层保持现状：只写结论文档，不跑两个技能；需求环节与 wayfinder 不受影响。
- 两份副本同步，`25-rules-sync.sh` 校验一致；版本号抬最后一位。
