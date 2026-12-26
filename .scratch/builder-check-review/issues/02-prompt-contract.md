# 技术检查 prompt 契约与检查职责边界

Type: grilling
Status: resolved
Blocked by: 01

## Question

自有技能给技术检查（builder check）子代理的派发 prompt 具体写什么：查什么、不查什么、按什么格式返回、返回多长？

**范围注记（2026-12-26）**：本票只定 **阶段 3 详细设计** builder check 子代理的 prompt 契约（详细设计 15 条判据、15 条以外的实施计划问题怎么组合）。阶段 1/2 的审核形态与 prompt 契约归 [阶段 1/2 设计审核形态与契约](06-stage12-review-skill.md) 决定。下文架构/高层的实测对比数据保留作决策依据。

**票 01 结论对本票的影响（2026-12-26，票 01 已 resolved）**：票 01 第 5 条已定阶段 3 判据核对交 `criteria-checker`（15 条详细层判据 + 语言判据），builder check 照 `superpowers:brainstorming` 原文、不塞判据；第 3 条已定「按 brainstorming 原文规则，不改它、不重复它」。据此本票原第 2 问（是否拆出判据核对）已由票 01 定掉；第 1、3、4、5 问（收窄模拟承建者问题、是否脱离第三方 prompt 文本、另定返回格式、单轮耗时约束）在本会话按「照 brainstorming 原文、不改写、不重复」逐题确认。

处理前先读本图 [map.md](../map.md)、[技术检查适用范围与复检触发规则](01-scope-and-rerun.md)（读它的 `## Answer`），以及 `../context/prompts-and-rules.md`（含第三方 `builder-check-prompt.md` 原文与今天 7 次实际派发 prompt 全文）和 [完整统计报告](../context/stats-report.md) 第 5 节。本票为 HITL（grilling）决策票，与用户对话确认。

需要定的子问题：

1. **模拟承建者问题留多少、怎么收窄**：第三方原模板让子代理扮演「拿到设计文档去制定实施计划、且联系不到作者的工程师」，列出「需要靠猜且猜错会影响计划的问题」。分轮核实后的实测（`../context/builder-check-rounds.json`）：首轮平均输出 **53,923 token（其中 thinking 49,591，占 92.0%）**，首轮报告平均 **1,903 字**——报告本身不短，但「模拟制定实施计划」与「14/15 条判据逐条核对」两个任务混在同一轮里推演，且合格判据也逐条写理由，导致思考量很大；尤其在架构阶段 builder 提问回 `nothing important left`、高层阶段 3 个 builder 提问全被判定归详细设计（详见 [map.md](../map.md) 首轮对比），而在详细设计首轮 builder 提问抓到 6 个会导致实现/验收错误的硬冲突。候选改写方向：
   - A：保留「站在无上下文接手者立场找歧义」视角，但明令「不要写出或模拟制定实施步骤、不要推演任务拆分，只指出会导致实现返工的具体设计缺口」，并列出硬缺口类型（例如接口/函数签名未定、数据结构或状态归属未定、外部错误码/输出契约缺失、与已冻结上层结论矛盾、必要边界行为未规定）；
   - B：连「模拟写计划」视角都放弃，直接改成针对本阶段判据中「可实施性」相关条目的定向核对清单；
   - 或混合方案（哪些条目进清单、怎么防止重新滑回大规模推演）。
2. **阶段 3 判据核对（15 条）与 builder check 的关系**：`detailed-design` `SKILL.md` 第 39 行和 `coding-workflow` 第 165 行都要求把详细判据 15 条整条交 builder check 子代理核对，并让它读 4 份上游文档。实测判据核对使子代理跑了大量 Read 和 Bash（平均 Read 15.1 次、Bash 18.1 次、读回 122 KB）并在 thinking 里逐条论证。对**阶段 3** 的选项：
   - A：判据合规自审归主模型（设计文档本来就是主模型按判据逐条写的，第 36 行已要求主模型逐条回答「要回答」并按「合格」自检），阶段 3 builder check 子代理不再收判据全文、不再做 15 条判据核对，只做独立视角找歧义；
   - B：判据核对保留给子代理但大幅收窄（例如只核对子代理发现的问题是否违反 15 条判据，而不是 15 条从头逐条写理由跑一遍）；
   - C：维持判据整条交付子代理（若选 C，需说明靠什么压住输出与轮数）。
   注：若选 A 或 B 导致 `detailed-design` 第 39 行「判据交给 builder check」的表述改变，需同步写明对 `detailed-design` 的 `tp05-02-TC-11-hand_full_criteria_to_builder_check.yaml` 与对应 `TCOV` 的预期处理方向（并在落地测评阶段顺手修正该文件里已过期的 1 条判据原文）。
3. **是否彻底脱离第三方 `builder-check-prompt.md` 文本**：在自有技能里直接给出完整自包含 prompt（不引用 `builder-check-prompt.md` 文件，避免第三方升级把旧文案带回来），还是仍以它开头再叠加约束？按用户边界「不改第三方缓存」，推荐由自有技能自持完整 prompt；需定写在 `coding-workflow/SKILL.md` 正文里还是 `coding-workflow/references/` 下新增模板文件（若写入文件路径，注意仓库 `CLAUDE.md`「`plugin/` 下文件会发出去」与「每门技能自包含」约束，以及 `detailed-design` 侧是否也要指向同一规则——若跨技能共享文件需特别说明打包落点与路径解析方式）。
4. **返回格式与输出契约**：子代理最终回复给主模型的文本要定成什么结构？候选：固定条目格式（例如每条一行或固定四字段：严重度 / 文档位置或栏目 / 歧义或缺失点 / 为什么会导致实现返工），明令「不输出推理与推演过程、不复述设计文档原文、不超过 N 条或 N 字、空结果固定回一句话」，严重度分级是否沿用高/中/低或保持原三堆口径（与票 05 分拣规则对齐，本票只定子代理交回的字段结构）。
5. **单轮耗时控制是否写进 prompt 规则**：能否在 prompt 里要求子代理「优先在一次读取后集中思考作答，非必要不反复跑检索」，以及是否设定 API/工具轮数上限或硬超时提示（若写轮数上限，需考虑写少了查不全、写多了无约束力，给出可执行表述）。

## Answer

2026-12-26 结论（票 01 已 resolved；本票无剩余待定）：

1. **builder check 的 prompt 照 `superpowers:brainstorming` 原文**：`coding-workflow` 只引用 `superpowers:brainstorming` 的 builder check（用它自带的 `builder-check-prompt.md` 与 `SKILL.md` 的 Builder check 规则），不复制其模板、不改写模板、不复述其规则、不加额外约束（不收窄「模拟承建者问题」、不另定返回格式与字数、不加单轮耗时约束）。
2. **判据核对不在 builder check 内**：阶段 3 的 15 条详细层判据（及目标语言对应的 `language-idioms` 判据）核对按票 01 第 5 条交 `criteria-checker`（4 项路径参数、形制分支路由与返回格式按票 06 已确认契约），不放进 builder check 子代理（原第 2 问由此定掉）。
3. **原第 1、3、4、5 问的归宿**：按「第三方 skill 只引用，不重复、不覆盖、不修改」统一消解——不自写 builder check prompt、不脱离原文另造、不另定返回格式、不加耗时约束。
4. **落地改动点**：`coding-workflow` 第 165 行涉及 builder check 的部分只保留对 `superpowers:brainstorming` 的引用（删去「把四门技能的判据作额外输入」与重复/冲突的自写句，见票 01 第 3 条）；`detailed-design/SKILL.md` 第 36、39 行的判据交付说明按票 01 第 5 条改为交 `criteria-checker`，不再写「把判据交给 builder check」。
5. **测评牵动**：按本次不动测评，`evals/detailed-design/cases/tp05-02-TC-11-hand_full_criteria_to_builder_check.yaml` 已记入 map `Out of scope`（票 01 第 7 条）。
