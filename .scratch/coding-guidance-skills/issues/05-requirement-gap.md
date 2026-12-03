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

2026-12-03 当前结论：

- 不调用第三方 `to-spec`，不产出 `spec.md`。
- 功能需求与范围边界需要独立的纯需求文档，文件名、产出方式和进入设计前的检查规则由本票继续确定。
- `shared-skills:requirement-clarification` 只提供非功能约束检查清单；由宿主按本票确定的方式整理需求约束文档。
- 设计阶段发现需求缺口时，停止当前设计，回到需求决策处理，不由设计技能自行补写需求。

**仍待确认**

1. 功能与边界是否由 `superpowers:brainstorming` 直接整理，还是由宿主整理成独立纯需求文档？
2. 纯需求文档的文件名、格式和状态是什么？
3. 进入设计前如何检查纯需求文档和非功能约束是否完整？
4. 设计阶段发现需求缺口时，具体回到哪个流程节点？
