# 回退旧改造并用入口重走

Type: task
Status: resolved
Blocked by: 04

## Question

按用户决定，把 `architecture-design-doc-format` 这次改造回退到设计阶段重新过一遍，并用新的 `/coding-workflow` 入口当第一次使用：

- `git stash` 保存对 `plugin/`、`evals/`、版本号的改动（可恢复），工作区回到 HEAD；
- 保留 `.scratch/architecture-design-doc-format/` 的地图、票与范例作为设计输入；
- 用户调用 `/coding-workflow`，按完整流程重走：需求环节（`requirements.md`、`nonfunctional-requirements.md`）→ `plan.md` → 设计阶段 → builder check → 用户批准 → `writing-plans` → 执行；执行时可从 stash 取回原改动作对照。

## Answer

- 用户决定不做回退重走（2026-12-13），改为直接走完本地图剩余流程。本票取消，转入地图的「Out of scope」。
