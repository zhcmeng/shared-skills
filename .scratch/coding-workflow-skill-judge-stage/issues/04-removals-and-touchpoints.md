# 旧规则删除、测评跳过与改动落点

Type: grilling
Status: resolved

## Question

原 coding-workflow 里与 skill-judge 相关的四处规则（询问、现状核对出清单与挑选、设计与实施按判据改与新增技能创建用法、交付前复查）怎么处置？测评的跳过方式是什么？规则改哪些文件、哪些不改？

## Answer

2026-12-27 建图时与用户逐题确认（Q3、Q14、Q18）。

1. **删除**（详见 [skill-judge 阶段的目标与触发](01-targets-and-trigger.md)）：
   - 需求环节「修改已有技能：按判据核对现状、出问题清单、交用户挑选」；
   - 「设计与实施时按判据改」「新增技能按创建用法创建、草稿自查」；
   - 第 4 节「交付前复查」整条，以及第 3 节总流程图里的「交付前复查」段。
2. **测评（`shared-skills:test-case-design`）**：按用户 Q14 选 A，两处都一刀切——需求环节只问一次「本次是否进行测评」（进行 / 不进行）；不再按测试项或目标「跳过某一个」（用户最初提的「可跳过某个或全部」里的按项跳过取消，维持现行问法）。测评阶段本身不变，顺序移到 `skill-judge` 阶段之后（见 [skill-judge 阶段的数量、类型、顺序与跳过](02-stage-shape.md)）。
3. **改动落点**：
   - `plugin/skills/coding-workflow/SKILL.md`：
     - 第 1 节适用范围里「改动落在技能包内影响模型使用的文件上的需求，按第 4 节需求环节第 9 条与交付前复查一条处理」这类句子；
     - 第 3 节总流程图：需求环节的 skill-judge 分支改为按目标判断 + 问一次是否进行（进行 → 建一个 `skill-judge` 阶段）；阶段序列加 `skill-judge` 阶段（全部开发阶段之后、测评阶段之前）；删除交付前复查段；
     - 第 4 节需求环节第 9 条改写为目标判断与一次询问（「技能类需求」不再使用）；第 10 条测评保持；「写 `plan.md`」一条改阶段类型六类和 `skill-judge` 阶段的位置与依赖；删除「交付前复查」整条；
     - 第 5 节新增「skill-judge」段（按票 [skill-judge 阶段的数量、类型、顺序与跳过](02-stage-shape.md)、[skill-judge 阶段的执行：子代理、修复与复审](03-execution.md) 的规则）；「其它」段仍只用于无法归入其它类别的工作；
     - 全文所有「技能类需求」「交付前复查」「按判据改」「创建用法」「草稿自查」等旧表述一并处理。
   - 新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`。
   - 版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致并抬（`plugin/` 有实际变动时交付前抬）。
   - 不改：`plugin/skills/skill-judge/SKILL.md`、`plugin/skills/test-case-design/`、`plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、第三方 `superpowers` 与 `mattpocock-skills` 技能（只引用）。
