# 阶段 1、2 适用时不走 brainstorming 与 writing-plans，技术检查用其 builder check

Type: grilling
Status: resolved

## Question

阶段 1、2 在适用的情况下，是否调用 `superpowers:brainstorming` 与 `superpowers:writing-plans`？是否产出 `stages/stage-design-1/2.md` 与 `stages/stage-plan-1/2.md`？如果不走，全局设计文档由谁写、`Status` 由谁维护，技术检查由谁做？

## Answer

### 已定（2026-12-15，用户）

- 阶段 1/2 适用时不调用 `superpowers:brainstorming` 技能来做设计；技术检查另用它的 builder check 子代理，见下。
- 不调用 `superpowers:writing-plans`。
- 不产出 `stages/stage-design-1.md` / `stages/stage-design-2.md`。
- 据此，`stages/stage-plan-1.md` / `stages/stage-plan-2.md` 也不产出；阶段在全局设计文档 `Status: frozen` 时结束。

### 补充决定（2026-12-15，用户）

1. **全局设计文档由 coding-workflow（当前会话）维护**：按对应设计技能的模板与判据写，`Status` 由它维护；两门设计技能保留单独使用时的默认行为，并加一句「宿主流程另有规定时按宿主流程」。
2. **技术检查调用 brainstorming 的 builder check 子代理**：用其 `builder-check-prompt.md`，四门技能的判据作为额外输入；不调用 brainstorming 技能做设计。coding-workflow 不因此修改 brainstorming 技能本身。

### 本票修订的既有决定

- 票 02：所有阶段都产出阶段设计与实施计划 → 本票改为阶段 1/2 不产出 `stage-design-1/2` 与 `stage-plan-1/2`。
- 票 06：设计阶段的技术检查复用 brainstorming 的 builder check → 阶段 1/2 仍用这个 builder check，但不再先经过 brainstorming 技能；检查由 coding-workflow 直接发起。
- 票 07：两份全局设计文档的 `Status` 归 `superpowers:brainstorming` → 改为 coding-workflow（当前会话）。
- 票 11：只有不适用层跳过 brainstorming 技能；本票让适用层也跳过该技能，但仍用其 builder check 做技术检查。适用与不适用的差别改为：适用层写完整设计并做技术检查，不适用层只写结论并由用户确认。
- 地图「改动范围」：第三方技能不改、不覆盖。本票不修改 brainstorming 与 writing-plans 本身，只使用 brainstorming 的 builder check 子代理；两门自有全局设计技能的默认作者与下一步由 coding-workflow 覆盖，边界仍成立。

## Comments