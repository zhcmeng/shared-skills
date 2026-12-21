# 第 3 节总流程图怎么标出四处调用点

Type: grilling
Status: resolved
Blocked by: 01

## Question

票 23 定下「调用顺序以图为核心，第 1 节的调用顺序图是顺序的唯一来源；以后改流程先改图」。四处调用点（需求环节、架构设计、高层设计、开发阶段）按「四处调用点在 SKILL.md 正文里的写法、位置与顺序」定下的先后，怎么写进第 3 节总流程图：

1. 分别画在需求环节哪一行之后、阶段 1 和阶段 2 分支的哪两步之间、开发阶段分支的哪两步之间？
2. 图上写全称行「通过 Skill 工具发起 `mattpocock-skills:domain-modeling`」，还是写在分支下的共同一行？
3. 图与正文中这四处表述怎么保证一致（改其中一处时另一处怎么核对）？

## Answer

- 需求环节：在「核对『改动项与改动边界』时判断是否技能类需求」整块之后、`▼` 进入 `plan.md` 之前加一行：`│  术语与 ADR：两份需求文档写完后、判定完成条件前，通过 Skill 工具发起 mattpocock-skills:domain-modeling`。
- 阶段 1 架构设计、阶段 2 高层设计：只在「适用」分支加一行，位置在 `→ 写 architecture-design.md` / `→ 写 high-level-design.md` 与 `→ builder check → 用户批准 → Status: frozen` 之间：`→ 通过 Skill 工具发起 mattpocock-skills:domain-modeling`；「不适用」分支不加。
- 开发阶段：在 `→ 写 stages/stage-design-N.md` 与 `→ builder check → 用户批准` 之间加同一行 `→ 通过 Skill 工具发起 mattpocock-skills:domain-modeling`。
- 四处都写在各自位置，不写在图下的共同一行（图是调用顺序的唯一来源，票 23）。
- 图与正文一致：图和正文使用同一个关键词 `mattpocock-skills:domain-modeling`；改顺序时按票 23 先改图、再全文搜该关键词逐处对齐正文；交付前按技能包复查时核对。不新增校验脚本。
