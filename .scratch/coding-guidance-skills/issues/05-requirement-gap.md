# 需求前置的缺口

Type: grilling
Status: open
Blocked by: 02

## Question

`工程-软件生命周期信息模型.md` §2.2 的需求包括功能、边界、非功能约束三部分，但已有技能 `requirement-clarification` 只覆盖非功能约束。设计技能要按「先补齐需求，再按层级讨论设计」的顺序工作，入口处需要一个可执行的检查。

当前提案：

- 功能与边界由 `superpowers:brainstorming` 负责，不新增技能。理由：功能探索本来就是 brainstorming 的工作，再写一门会与它重叠。
- 非功能约束由 `requirement-clarification` 负责。
- 设计技能（`architecture-design` 等）的正文开头写前置条件：「功能与边界已定、非功能约束已过 checklist」。入口检查由宿主流程（brainstorming 或 wayfinder）做，缺了指向对应技能。
- 不扩展 `requirement-clarification` 覆盖功能与边界，保持它「只做非功能约束」的单一职责。

待确认：

1. 功能与边界确实由 brainstorming 负责吗？还是应该新增一门功能需求技能？
2. 「入口检查」具体写在哪——每门设计技能的前置条件里，还是单独一份流程说明？
3. 如果 brainstorming 走完了但功能需求仍有缺口，设计技能怎么发现并停下？

## Answer

2026-12-02 的对话中确认以下结论，未列出的点仍待确认。

1. **非功能约束的落盘**：独立文档 `.scratch/<effort>/nonfunctional-requirements.md`，不留在票里。
   - 票的 `## Answer` 只记决策结论；涉及非功能约束时写「见 nonfunctional-requirements.md」。
   - 文档顶部 `Status:` 两态：`ready`（筛出的条目全部有答案，可作为设计输入）、`needs-info`（至少一条没答案，文末列缺口，不进入设计）。
   - 只由 requirement-clarification 的宿主在需求票阶段写入；设计阶段只读，不补写。
   - 进入设计前发现文档不存在或不完整：先触发一次澄清，补齐后再进设计。
   - 设计过程中发现缺约束：停下，回 wayfinder 补票，不自行补写。
   - 设计自选带来的质量目标（例如引入消息队列后定积压上限）记在阶段设计文档里，算设计决策，不进需求清单。
   - 理由：一次澄清产出的是整张清单（数据规模、性能上限、并发与超时、资源边界、失败与重试），票是一问一答装不下；设计阶段的入口检查要读全量，散在多张票里会漏；不是每次澄清都有对应票。

**仍待确认**

- 问题 1：功能与边界是否确实由 brainstorming 负责（原提案）。
- 问题 2：入口检查写在每门设计技能的前置条件里，还是单独一份流程说明。提案：每门设计技能的前置条件读文档 `Status`。
- 问题 3：brainstorming 走完但功能需求仍有缺口时，设计技能怎么发现并停下。
