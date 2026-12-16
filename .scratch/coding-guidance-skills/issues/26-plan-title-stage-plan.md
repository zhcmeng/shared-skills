# plan.md 的骨架标题改为“阶段计划”，与 stage-plan-N.md 的“实施计划”分开

Type: grilling
Status: resolved

## Question

`plan.md` 的骨架标题是“实施计划”，`stages/stage-plan-N.md` 也叫“实施计划”。同一个叫法指两样东西，怎么写才不混？

## Answer

### 决定（2026-12-15，用户选 A）

`plan.md` 叫“阶段计划”；`stages/stage-plan-N.md` 保留“实施计划”。

- 骨架标题：`references/plan.md` 第 1 行改成 `# <effort 英文短名> 阶段计划`。
- 技能正文产物树：`SKILL.md` 第 147 行 `plan.md` 的说明改成“本技能：阶段计划，按设计依赖排好的实施阶段”。
- 产物表第 161 行不改：它描述的是内容（已定决策按设计依赖排成阶段），没有和“实施计划”撞名。
- 评测夹具里的 `plan.md` 标题已经是“阶段计划：<effort 名>”，不要求改；标题写法以骨架为准。
- 检查脚本 `checks/verify.d/95-coding-workflow-skill.sh` 不核对骨架标题，不需要跟着改。

### 叫法

- `plan.md` = 阶段计划：effort 级，按设计依赖排好的阶段。
- `stages/stage-plan-N.md` = 阶段 N 的实施计划：`superpowers:writing-plans` 的产出。
- 以后新增文字统一用这两个叫法，不再用“实施计划”指 `plan.md`。

## Comments