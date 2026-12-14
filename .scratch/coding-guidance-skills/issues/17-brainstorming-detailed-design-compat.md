# brainstorming 的设计文档与 detailed-design 的结构兼容

Type: grilling
Status: resolved

## Question

阶段 9.2 全量验收第三遍（批次 `2026-12-14-2312`）的 TC-58 失败，暴露出两套要求不同形：

- `coding-workflow` 第 3 节规定阶段设计文档按 `superpowers:brainstorming` 写，按技能文档要求的栏目与头部写全。
- `superpowers:brainstorming` 的 Written Design 要求六类内容：意图与为什么；目标与非目标（或反目标）；约束；方案（至少两个方案、各自取舍与选定理由）；已定的做法；留给实施者的。
- 同一阶段还要配 `shared-skills:detailed-design` 的 15 条判据（接口输入输出、数据结构、状态转换、算法与判断顺序、错误处理等）；`detailed-design` 不提供模板、不规定栏目和顺序。

第三遍里被测会话调用了 brainstorming、detailed-design、language-idioms 三个技能，但产出的 `stages/stage-design-3.md` 按 detailed-design 的 15 条判据组织，缺六类中的「意图与为什么」与「留给实施者的」，「目标与非目标」只在范围里间接写到；前两遍的文档覆盖了六类。

用户 2026-12-14 要求新建本票：看如何在 `superpowers:brainstorming` 的设计案中增加 `detailed-design` 的结构，也就是两者兼容。

要定的事：

1. 兼容形态：detailed-design 的 15 条判据怎么进 brainstorming 的设计文档——作为 Written Design 六类下的栏目，还是六类之后再列详细层结构？六类与 15 条判据重叠的部分（例如约束与详细层怎么满足非功能约束）怎么并。
2. 这份兼容要求写在哪：`shared-skills:detailed-design` 的 SKILL.md 或 references，还是 `coding-workflow` 第 3 节，还是两处都写。第三方 `superpowers:brainstorming` 不改（见地图的改动范围）。
3. 是否只适用于功能切片的 `stages/stage-design-N.md`，阶段 1、2 的全局设计文档（`architecture-design.md`、`high-level-design.md`，各有模板）怎么算。
4. 落地后与阶段 9.2 的评测怎么对应：TC-58 的判据 3 等是否跟着改，停在第三遍的验收批次怎么接着评。

## Answer

2026-12-15 用户定：

1. **兼容形态**：详细设计阶段的设计文档以 `superpowers:brainstorming` 的 Written Design 六类为一级栏目：意图与为什么；目标与非目标（或反目标）；约束；方案；已定的做法；留给实施者的。`shared-skills:detailed-design` 判据的内容按归属落进对应类：判据 1（设计范围）进「目标与非目标」；判据 2（上层约束的承接）、判据 13（非功能约束的详细层应对）进「约束」；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组进「已定的做法」；判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。
2. **适用范围**：只用于详细设计阶段的 `stages/stage-design-N.md`；阶段 1、2 的全局设计文档（`architecture-design.md`、`high-level-design.md`，各有模板）不套这个结构。
3. **写在哪**：写进 `plugin/skills/coding-workflow/SKILL.md` 第 3 节开头「每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写……」之后，正文直接补一段第 1 条的对应关系。`coding-workflow` 不拆分，保持单文件；`detailed-design` 的 SKILL.md 不动。
4. **测评**：TC-58 判据等与跑测安排留到测评阶段再处理。
