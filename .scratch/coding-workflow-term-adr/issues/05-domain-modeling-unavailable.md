# domain-modeling 缺失或不可读时怎么办

Type: grilling
Status: resolved
Blocked by: （无）

## Question

第 4 节第 9 条对 `shared-skills:skill-judge` 写了「判据读不到时直说原因、停止本步、不静默跳过」。新增的 `mattpocock-skills:domain-modeling` 调用没有对应的不可用处理。要定：

1. `mattpocock-skills:domain-modeling` 缺失或文件不可读时，是否照 skill-judge 的写法：直说原因、停止本次调用这一步、不静默跳过？与技能包无关的改动是否照常推进？
2. 还是因为 `coding-workflow` 的上游（`mattpocock-skills:wayfinder`，用户发起）已经依赖 mattpocock-skills 插件，不另写这条？
3. 若写，写在第 4 节需求环节条目里还是第 5 节统一写一句？

## Answer

不为 `mattpocock-skills:domain-modeling` 单写不可用处理规则。`coding-workflow` 上游的 `mattpocock-skills:wayfinder` 已经依赖同一个 `mattpocock-skills` 插件。

2026-12-21 补充：另立通用规则《skill 不可用时按统一表述》（`issues/07-unavailable-skill-generic-rule.md`），适用于本流程用到的任一技能。
