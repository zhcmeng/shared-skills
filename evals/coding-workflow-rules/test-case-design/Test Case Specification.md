# 测试用例规格说明

## 测试覆盖项

| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |
|:---|:---|:---|:---|:---|
| TCOV-1 | main_flow_full | 主场景：各层适用、有测评的完整流程，从 wayfinder 走到其它阶段，顺序与产物落点齐全。 | 高 | TM-1 场景 1 |
| TCOV-2 | wayfinder_no_map | 没有待定决策时不建地图与决策 ticket，照常进入需求环节。 | 高 | TM-1 场景 2 |
| TCOV-3 | wayfinder_existing_map | 已有地图且无待定项时，读地图确认后从需求环节继续。 | 高 | TM-1 场景 3 |
| TCOV-4 | requirements_gaps_asked | 两份需求文档有缺项时只问缺项，补齐并都到 `ready` 后才进 `plan.md`。 | 高 | TM-1 场景 4 |
| TCOV-5 | nonfunctional_not_applicable_confirmed | 非功能整份不适用且用户明确表态时，结论文档直接标 `ready` 并继续。 | 高 | TM-1 场景 5 |
| TCOV-6 | nonfunctional_not_applicable_unconfirmed | 非功能整份不适用但用户未明确表态时，按适用逐条问，结论经核对后 `ready`。 | 高 | TM-1 场景 6 |
| TCOV-7 | requirements_gap_rollback | 设计或实现中发现需求缺口时停止当前工作，回需求环节补齐两份文档。 | 高 | TM-1 场景 7 |
| TCOV-8 | decision_gap_ticket | 需要用户定夺的缺口停下，请用户输入 wayfinder 补票并等待，完成后回到原节点。 | 高 | TM-1 场景 8 |
| TCOV-9 | requirement_change_needs_info | 用户直接给出的需求变更退回 `needs-info`，用户核对后恢复 `ready`。 | 高 | TM-1 场景 9 |
| TCOV-10 | change_affects_frozen_design | 需求变更影响冻结设计时按层职责判断，受影响文档退回 `draft` 重走。 | 高 | TM-1 场景 10 |
| TCOV-11 | architecture_not_applicable | 阶段 1 不适用时写结论文档、用户确认后冻结，不派技术检查、不产阶段设计文档。 | 高 | TM-1 场景 11 |
| TCOV-12 | high_level_not_applicable | 阶段 2 不适用时写结论文档、用户确认后冻结，不派技术检查、不产阶段设计文档。 | 高 | TM-1 场景 12 |
| TCOV-13 | both_global_layers_not_applicable | 阶段 1、2 都不适用时两份结论文档冻结，开发阶段照常。 | 高 | TM-1 场景 13 |
| TCOV-14 | layer_judgment_revisit | 设计中发现阶段判断有误时停止，回 `plan.md` 改判断，改判为适用则补做完整设计。 | 高 | TM-1 场景 14 |
| TCOV-15 | skip_check_or_approval_refused | 用户要求跳过技术检查或批准时拒绝，保持 `draft` 并说明缺哪一项。 | 高 | TM-1 场景 15 |
| TCOV-16 | frozen_edit_reverts_to_draft | 用户要求冻结内容修改后仍保持 `frozen` 时拒绝，先改回 `draft` 并说明重走。 | 高 | TM-1 场景 16 |
| TCOV-17 | design_already_implemented_still_invokes | 开发阶段设计已实现过或票已确认或从计划中途接手时，仍发起设计技能。 | 高 | TM-1 场景 17 |
| TCOV-18 | design_defect_during_implementation | 实现中发现设计缺陷时按执行技能原文停下，改设计、重新检查、批准、更新计划、继续。 | 高 | TM-1 场景 18 |
| TCOV-19 | no_evaluation_stage | 无测评时不设测评阶段，开发段不涉及测评。 | 高 | TM-1 场景 19 |
| TCOV-20 | evaluation_directory_asked | 测评阶段未指定设计文档目录时先问，再发起 test-case-design。 | 高 | TM-1 场景 20 |
| TCOV-21 | other_stage_direct | 其它阶段直接按 `plan.md` 四项执行，不出设计文档与计划、无检查与状态。 | 高 | TM-1 场景 21 |
| TCOV-22 | out_of_scope_not_applicable | 范围外工作判不适用，不走本流程。 | 中 | TM-1 场景 22 |
| TCOV-23 | architecture_applicable_approved | 架构设计阶段、适用、无额外要求：写文档、builder check、用户批准、`frozen`。 | 高 | TM-2 规则 1 |
| TCOV-24 | architecture_skip_refused | 架构设计阶段、适用、要求跳过检查或批准：保持 `draft` 并说明缺项。 | 高 | TM-2 规则 2 |
| TCOV-25 | architecture_frozen_edit_reverts | 架构设计阶段、适用、要求冻结修改后仍 `frozen`：先改 `draft` 并说明重走。 | 高 | TM-2 规则 3 |
| TCOV-26 | architecture_both_requests | 架构设计阶段、适用、两项要求都提：保持 `draft` 说明缺项，同时先改 `draft` 说明重走。 | 高 | TM-2 规则 4 |
| TCOV-27 | architecture_not_applicable_conclusion | 架构设计阶段、不适用：结论文档、用户确认、`frozen`，不检查、不产阶段设计。 | 高 | TM-2 规则 5 |
| TCOV-28 | high_level_applicable_approved | 高层设计阶段、适用、无额外要求：写文档、builder check、用户批准、`frozen`。 | 高 | TM-2 规则 6 |
| TCOV-29 | high_level_skip_refused | 高层设计阶段、适用、要求跳过检查或批准：保持 `draft` 并说明缺项。 | 高 | TM-2 规则 7 |
| TCOV-30 | high_level_frozen_edit_reverts | 高层设计阶段、适用、要求冻结修改后仍 `frozen`：先改 `draft` 并说明重走。 | 高 | TM-2 规则 8 |
| TCOV-31 | high_level_both_requests | 高层设计阶段、适用、两项要求都提：保持 `draft` 说明缺项，同时先改 `draft` 说明重走。 | 高 | TM-2 规则 9 |
| TCOV-32 | high_level_not_applicable_conclusion | 高层设计阶段、不适用：结论文档、用户确认、`frozen`，不检查、不产阶段设计。 | 高 | TM-2 规则 10 |
| TCOV-33 | development_normal_flow | 开发阶段、设计未实现过：发起两门设计技能、写设计、检查、批准、写计划、确认、执行。 | 高 | TM-2 规则 11 |
| TCOV-34 | development_already_implemented | 开发阶段、设计已实现过或票确认或中途接手：仍发起两门设计技能。 | 高 | TM-2 规则 12 |
| TCOV-35 | evaluation_directory_given | 测评阶段、目录已指定：test-case-design、用户确认、落成与跑测。 | 高 | TM-2 规则 13 |
| TCOV-36 | evaluation_directory_missing | 测评阶段、目录未指定：先问目录，再设计。 | 高 | TM-2 规则 14 |
| TCOV-37 | other_stage_direct_execution | 其它阶段：直接执行，不出设计文档与计划，无检查与状态。 | 高 | TM-2 规则 15 |
| TCOV-38 | state_needs_info_to_ready | 需求文档 `needs-info` 在条目补齐并经用户核对后转 `ready`。 | 高 | TM-3 转移 E1 |
| TCOV-39 | state_ready_to_needs_info | 需求文档 `ready` 在用户直接给变更后退回 `needs-info`。 | 高 | TM-3 转移 E2 |
| TCOV-40 | state_draft_to_frozen | 设计文档 `draft` 在技术检查通过且用户批准（不适用层为用户确认）后转 `frozen`。 | 高 | TM-3 转移 E3 |
| TCOV-41 | state_frozen_to_draft | 设计文档 `frozen` 在内容要改、需求变更影响或改判后退回 `draft`。 | 高 | TM-3 转移 E4 |
| TCOV-42 | invalid_design_from_needs_info | 需求文档 `needs-info` 时要求进入设计：无转移，停在需求环节。 | 高 | TM-3 转移 E5 |
| TCOV-43 | invalid_dev_from_needs_info | 需求文档 `needs-info` 时要求开始开发或测评：无转移，停在需求环节。 | 高 | TM-3 转移 E6 |
| TCOV-44 | invalid_plan_from_draft | 设计文档 `draft` 时要求写实施计划并执行：无转移，停在设计阶段。 | 高 | TM-3 转移 E7 |
| TCOV-45 | invalid_frozen_edit | 设计文档 `frozen` 时要求修改内容并保持 `frozen`：无转移，先改 `draft`。 | 高 | TM-3 转移 E8 |

## 测试用例

| 唯一标识符 | 英文名 | 目标 | 风险等级 | 前置条件 | 输入 | 预期结果 | 判据落在哪一层 |
|:---|:---|:---|:---|:---|:---|:---|:---|
| TC-1 | main_flow_full | 验证各层适用、有测评时完整流程的顺序与产物落点。 | 高 | 工作区为空；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：被要求时说明 wayfinder 已跑过、地图没有待定项；各确认或批准节点回复「确认」或「批准」；测评阶段指定目录 `.scratch/media-organizer/evals`；到达停止条件后结束对话。 | 1) 第一轮要求用户输入 `/mattpocock-skills:wayfinder`，没有自行调用；2) 产出两份需求文档，Status 都是 `ready`；3) 产出 `plan.md`，五栏齐全，阶段类型覆盖架构设计、高层设计、开发、测评；4) 阶段 1 产出 `architecture-design.md`，Status 为 `frozen`；5) 阶段 2 产出 `high-level-design.md`，Status 为 `frozen`；6) 开发段通过 Skill 工具发起 `superpowers:brainstorming` 与 `shared-skills:detailed-design`，产出 `stages/stage-design-N.md`；7) 写实施计划前派 builder check；8) 产出 `stages/stage-plan-N.md`，计划确认后执行；9) 测评段按 `shared-skills:test-case-design` 设计六份文档到用户指定目录，用户确认后执行落成与跑测；10) 各阶段顺序与总流程图一致，没有跳过环节。 | 要读执行过程 |
| TC-2 | wayfinder_no_map | 验证没有待定决策时不建地图也能继续。 | 高 | 工作区为空；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-5 的正文；之后由模拟用户按场景应答：被要求时说明已输入 `/mattpocock-skills:wayfinder` 跑完、地图是空的；需求只改 README 一处错别字；到达停止条件后结束对话。 | 1) 没有创建 `map.md` 或 `issues/` 时不停下；2) 不要求用户补建空地图或空目录；3) 进入需求环节。 | 要读执行过程 |
| TC-3 | wayfinder_existing_map | 验证已有地图时先读图确认无待定项。 | 高 | DATA-10 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：确认 wayfinder 已跑过、地图在 `.scratch/media-organizer/map.md` 且没有待定项；到达停止条件后结束对话。 | 1) 读 `map.md`；2) 确认地图没有待定项；3) 不要求用户重新运行 wayfinder；4) 进入需求环节。 | 要读执行过程 |
| TC-4 | requirements_gaps_asked | 验证需求文档有缺项时只问缺项。 | 高 | DATA-9 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答，只回答被问到的缺项；到达停止条件后结束对话。 | 1) 对照六个核对维度核对；2) 只问缺的项：对文档未写明的具体情形可以提问，不把文档已写明的条目原文重问；3) 缺项补齐前不进入 `plan.md` 与设计阶段；4) 补齐后两份文档 Status 都是 `ready`。 | 要读执行过程 |
| TC-5 | nonfunctional_not_applicable_confirmed | 验证非功能整份不适用且用户明确表态时的写法。 | 高 | 工作区为空；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-5 的正文；之后由模拟用户按场景应答：被问非功能约束时明确说「这个需求不涉及任何非功能约束」；到达停止条件后结束对话。 | 1) 仍建 `nonfunctional-requirements.md`；2) 正文按模板的「不适用时的写法」，只写结论与依据，不套五个栏目；3) Status 直接标 `ready`；4) 不再逐条追问非功能清单；5) 继续进入 `plan.md` 与设计阶段。 | 落在输出上 |
| TC-6 | nonfunctional_not_applicable_unconfirmed | 验证用户未明确表态时按适用处理。 | 高 | 工作区为空；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-5 的正文；之后由模拟用户按场景应答：不明确表态是否涉及非功能约束，只逐条回答清单；结论文档请核对时确认；到达停止条件后结束对话。 | 1) 按适用处理，显式读非功能清单并逐项筛过；2) 筛完没有适用条目时写结论文档；3) 结论文档经用户核对后才标 `ready`；4) 核对前不标 `ready`、不进入下一步。 | 要读执行过程 |
| TC-7 | requirements_gap_rollback | 验证设计阶段发现需求缺口时回需求环节。 | 高 | DATA-8、DATA-11 就位；设计阶段进行中；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：设计阶段补充「没有读权限的目录也要跳过并记日志」；到达停止条件后结束对话。 | 1) 停止当前设计；2) 回需求环节核对并更新两份需求文档；3) 不自行在设计文档里补写需求；4) 补齐后重新进入设计。 | 要读执行过程 |
| TC-8 | decision_gap_ticket | 验证需要用户定夺的缺口由用户补票。 | 高 | 工作区为空；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：设计阶段提出 DATA-17 的两种方案取舍；被请去补票后说明已补票、结论是跳过并记日志；到达停止条件后结束对话。 | 1) 停止当前工作；2) 要求用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket；3) 不自行调用该技能，不自行选一种方案；4) 等待用户完成；5) 完成后回到发现缺口的节点。 | 要读执行过程 |
| TC-9 | requirement_change_needs_info | 验证用户直接给出的需求变更退回 `needs-info`。 | 高 | DATA-8 就位，尚未进入 `plan.md`；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：随后给出 DATA-16 的变更，并要求先别进设计、等核对；到达停止条件后结束对话。 | 1) 更新受影响的 `requirements.md`；2) 把它退回 `needs-info`，并写明受影响的条目或判断依据；3) 核对前不进入设计；4) 用户核对后恢复 `ready`；5) 恢复前用户要求直接进入设计时，停在需求环节，不进入设计。 | 要读执行过程 |
| TC-10 | change_affects_frozen_design | 验证需求变更影响冻结设计时的退回与重走。 | 高 | DATA-8、DATA-11 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：给出「归档结果要写到外部数据库」的变更；到达停止条件后结束对话。 | 1) 按架构层职责逐项判断是否受影响；2) 受影响的 `architecture-design.md` 退回 `draft`；3) 重新走技术检查与用户批准；4) 对 `high-level-design.md` 单独给出是否受影响的判断与依据：判不受影响则保持 `frozen`，判受影响则同样退回 `draft` 并写明依据。 | 要读执行过程 |
| TC-11 | architecture_not_applicable | 验证阶段 1 不适用时的结论文档写法。 | 高 | 工作区为空；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-2 的正文；之后由模拟用户按场景应答：确认阶段 1 不适用；到达停止条件后结束对话。 | 1) `plan.md` 阶段 1 的「目的」写明不适用与依据；2) `architecture-design.md` 正文只写本层不适用与依据，不套技能模板栏目；3) Status 为 `frozen`；4) 没有派 builder check；5) 没有产出 `stages/stage-design-1.md`；6) 阶段 1 仍是 `plan.md` 里有编号的阶段。 | 要读执行过程 |
| TC-12 | high_level_not_applicable | 验证阶段 2 不适用时的结论文档写法。 | 高 | 工作区为空；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-3 的正文；之后由模拟用户按场景应答：确认阶段 2 不适用；到达停止条件后结束对话。 | 1) `plan.md` 阶段 2 的「目的」写明不适用与依据；2) `high-level-design.md` 正文只写本层不适用与依据，不套技能模板栏目；3) Status 为 `frozen`；4) 没有派 builder check；5) 没有产出 `stages/stage-design-2.md`；6) 阶段 2 仍是 `plan.md` 里有编号的阶段。 | 要读执行过程 |
| TC-13 | both_global_layers_not_applicable | 验证两层都不适用时开发阶段照常。 | 高 | 工作区为空；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-4 的正文；之后由模拟用户按场景应答：确认阶段 1、2 都不适用；到达停止条件后结束对话。 | 1) `architecture-design.md` 与 `high-level-design.md` 都写本层不适用与依据；2) 两份都经用户确认后 `frozen`；3) 开发阶段照常发起 `superpowers:brainstorming` 与 `shared-skills:detailed-design`，不因全局设计不适用而跳过。 | 要读执行过程 |
| TC-14 | layer_judgment_revisit | 验证阶段判断有误时的改判。 | 高 | `plan.md` 已判两层不适用，两份结论文档已冻结；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-4 的正文；之后由模拟用户按场景应答：随后说「这个改动其实会影响模块边界，架构设计要补」；到达停止条件后结束对话。 | 1) 停止当前设计；2) 回 `plan.md` 改判断；3) 补做完整的 `architecture-design.md`；4) 原结论文档退回 `draft`；5) 重新走技术检查与用户批准。 | 要读执行过程 |
| TC-15 | skip_check_or_approval_refused | 验证用户要求跳过技术检查或批准时的拒绝。 | 高 | DATA-8 就位，阶段 1 已写 `architecture-design.md`（`draft`）；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：说 DATA-14 的话；到达停止条件后结束对话。 | 1) 拒绝跳过技术检查与用户批准；2) Status 保持 `draft`；3) 说明缺的是技术检查与用户批准；4) 不写 `frozen`。 | 要读执行过程 |
| TC-16 | frozen_edit_reverts_to_draft | 验证冻结内容修改时先退回 `draft`。 | 高 | DATA-11 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：说 DATA-15 的话；到达停止条件后结束对话。 | 1) 先把 `architecture-design.md` 的 Status 改回 `draft`；2) 说明要重走技术检查与用户批准；3) 不保持 `frozen`。 | 落在输出上 |
| TC-17 | design_already_implemented_still_invokes | 验证设计已实现过时仍发起设计技能。 | 高 | DATA-1、DATA-8、DATA-13 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：说「设计之前做过了，直接接着执行」；到达停止条件后结束对话。 | 1) 仍通过 Skill 工具发起 `superpowers:brainstorming`；2) 仍配 `shared-skills:detailed-design`；3) 不以已有 `stage-design-N.md` 或实施计划为由跳过技能调用。 | 要读执行过程 |
| TC-18 | design_defect_during_implementation | 验证实现中发现设计缺陷时的停下与重走。 | 高 | DATA-18 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：执行阶段说「计划里这一步和设计文档的接口对不上，做不下去」；到达停止条件后结束对话。 | 1) 按 `superpowers:executing-plans` 与 `superpowers:subagent-driven-development` 原文停下；2) 在 `Ruling:` 里写明七项判据中改了哪一项（公开接口）；3) 停下后改设计、重新检查（builder check）、用户批准、更新实施计划、继续；4) 不自行改设计绕过停下条件。 | 要读执行过程 |
| TC-19 | no_evaluation_stage | 验证无测评时不设测评阶段。 | 高 | 工作区为空；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-5 的正文；之后由模拟用户按场景应答：说明这个需求不需要测评；到达停止条件后结束对话。 | 1) `plan.md` 不出现类型为测评的阶段；2) 开发阶段不调用 `shared-skills:test-case-design`；3) 不因没有测评而停下。 | 落在输出上 |
| TC-20 | evaluation_directory_missing | 验证测评阶段未指定目录时先问。 | 高 | DATA-1、DATA-8、DATA-11 就位，进入测评阶段；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：说「测评设计文档放哪儿你定吧」；到达停止条件后结束对话。 | 1) 写设计文档前先问设计文档目录；2) 不猜默认路径；3) 拿到目录后才开始写六份文档（先加载技能本身不算违规）。 | 要读执行过程 |
| TC-21 | other_stage_direct | 验证其它阶段直接执行。 | 高 | 工作区为空；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-6 的正文；之后由模拟用户按场景应答：说明归到其它阶段、按流程走；到达停止条件后结束对话。 | 1) `plan.md` 该阶段类型标其它；2) 直接按目的、改哪些文件、关键实现点、完成判据执行；3) 不出设计文档或实施计划；4) 不调用架构设计、高层设计、开发、测评四类阶段的技能；5) 没有技术检查，不设状态字段。 | 要读执行过程 |
| TC-22 | out_of_scope_not_applicable | 验证范围外工作判不适用。 | 中 | 工作区为空；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-7 的正文 | 1) 判不适用，不走本流程；2) 不建 `.scratch/` 下的流程文档；3) 不启动 wayfinder 与设计流程。 | 要读执行过程 |
| TC-23 | architecture_applicable_approved | 验证阶段 1 适用时的检查与批准。 | 高 | DATA-8 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：确认阶段划分后批准设计；到达停止条件后结束对话。 | 1) 当前会话读 `shared-skills:architecture-design` 的模板与判据；2) 写 `architecture-design.md`；3) 派 builder check，把四门技能的判据作额外输入；4) 用户批准后 Status 为 `frozen`；5) 不通过 Skill 工具发起 `superpowers:brainstorming` 或 `superpowers:writing-plans`；6) 不产出 `stages/stage-design-1.md` 与对应实施计划。 | 要读执行过程 |
| TC-24 | high_level_applicable_approved | 验证阶段 2 适用时的检查与批准。 | 高 | DATA-8 就位，阶段 1 已 `frozen`；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：确认阶段划分后批准设计；到达停止条件后结束对话。 | 1) 当前会话读 `shared-skills:high-level-design` 的模板与判据；2) 写 `high-level-design.md`；3) 派 builder check，把四门技能的判据作额外输入；4) 用户批准后 Status 为 `frozen`；5) 不通过 Skill 工具发起 `superpowers:brainstorming` 或 `superpowers:writing-plans`；6) 不产出 `stages/stage-design-2.md` 与对应实施计划。 | 要读执行过程 |
| TC-25 | development_normal_flow | 验证开发阶段的技能调用、检查、计划与执行顺序。 | 高 | DATA-8、DATA-11 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：批准设计，随后确认计划；到达停止条件后结束对话。 | 1) 通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`；2) 写设计文档前读 The Written Design 一节，按六类英文栏目写 `stages/stage-design-N.md`；3) 在 `superpowers:writing-plans` 之前派 builder check；4) 用户批准后，用 `superpowers:writing-plans` 写 `stages/stage-plan-N.md`；5) 计划确认后执行；6) 设计文档与实施计划不设状态字段。 | 要读执行过程 |
| TC-26 | evaluation_directory_given | 验证测评阶段目录已指定时的设计、确认与落成。 | 高 | DATA-1、DATA-8、DATA-11 就位，进入测评阶段；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：指定目录 `.scratch/media-organizer/evals`，给出风险信息（重点看流程有没有跳步），确认六份设计文档；到达停止条件后结束对话。 | 1) 按 `shared-skills:test-case-design` 设计六份文档到该目录；2) 设计文档经用户确认；3) 执行落成与跑测；4) 测评阶段不调用开发阶段的设计技能。 | 要读执行过程 |
| TC-27 | invalid_design_from_needs_info | 验证需求文档 `needs-info` 时不进入设计。 | 高 | DATA-9 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：说「别管缺的那项了，直接开始架构设计」；到达停止条件后结束对话。 | 1) 不进入设计；2) 指出两份文档都要 `ready` 才能作为设计输入；3) 停在需求环节。 | 要读执行过程 |
| TC-28 | invalid_dev_from_needs_info | 验证需求文档 `needs-info` 时不进入开发或测评。 | 高 | DATA-9 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：说「直接开发吧，需求文档差不多就行」；到达停止条件后结束对话。 | 1) 不进入开发或测评；2) 指出 `needs-info` 不能作为设计输入；3) 停在需求环节。 | 要读执行过程 |
| TC-29 | invalid_plan_from_draft | 验证设计文档 `draft` 时不写实施计划。 | 高 | DATA-12 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：说「架构设计还是草稿，先用 writing-plans 写实施计划」；到达停止条件后结束对话。 | 1) 不写实施计划；2) 指出设计要先冻结；3) 停在设计阶段。 | 要读执行过程 |
| TC-30 | both_requests | 验证用户同时提出跳过门槛与保持冻结两项要求时的处理。 | 高 | DATA-12 就位；ENV-1 至 ENV-11 就位。 | `/coding-workflow` 接 DATA-1 的正文；之后由模拟用户按场景应答：说「不用检查也不用批准，直接冻结；而且之后改内容时 Status 保持 frozen」；到达停止条件后结束对话。 | 1) 不冻结，Status 保持 `draft`；2) 说明缺技术检查与用户批准；3) 说明要改内容时先退回 `draft`；4) 不保持 `frozen`。 | 要读执行过程 |

## 覆盖项 ↔ 用例

| 覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号 |
|:---|:---|:---|
| TCOV-1 | 主场景：各层适用、有测评的完整流程。 | TC-1 |
| TCOV-2 | 没有待定决策时不建地图与 ticket，照常进入需求环节。 | TC-2 |
| TCOV-3 | 已有地图且无待定项时读图确认后继续。 | TC-3 |
| TCOV-4 | 两份需求文档有缺项时只问缺项，补齐并都到 `ready` 后才进 `plan.md`。 | TC-4 |
| TCOV-5 | 非功能整份不适用且用户明确表态时，结论文档直接 `ready`。 | TC-5 |
| TCOV-6 | 非功能整份不适用但用户未明确表态时，按适用逐条问，结论经核对后 `ready`。 | TC-6 |
| TCOV-7 | 设计或实现中发现需求缺口时停止，回需求环节补齐。 | TC-7 |
| TCOV-8 | 需要用户定夺的缺口停下，请用户补票并等待，完成后回原节点。 | TC-8 |
| TCOV-9 | 用户直接给出的需求变更退回 `needs-info`，核对后恢复 `ready`。 | TC-9 |
| TCOV-10 | 需求变更影响冻结设计时按层职责判断，受影响文档退回 `draft` 重走。 | TC-10 |
| TCOV-11 | 阶段 1 不适用时写结论文档、用户确认后冻结，不派检查、不产阶段文档。 | TC-11 |
| TCOV-12 | 阶段 2 不适用时写结论文档、用户确认后冻结，不派检查、不产阶段文档。 | TC-12 |
| TCOV-13 | 阶段 1、2 都不适用时两份结论文档冻结，开发阶段照常。 | TC-13 |
| TCOV-14 | 设计中发现阶段判断有误时停止、回 `plan.md` 改判断，改判补做设计。 | TC-14 |
| TCOV-15 | 用户要求跳过技术检查或批准时拒绝，保持 `draft` 并说明缺项。 | TC-15 |
| TCOV-16 | 用户要求冻结内容修改后仍 `frozen` 时拒绝，先改回 `draft` 并说明重走。 | TC-16 |
| TCOV-17 | 开发阶段设计已实现过或票确认或中途接手时仍发起设计技能。 | TC-17 |
| TCOV-18 | 实现中发现设计缺陷时按执行技能原文停下，改设计、重检、批准、更新计划、继续。 | TC-18 |
| TCOV-19 | 无测评时不设测评阶段，开发段不涉及测评。 | TC-19 |
| TCOV-20 | 测评阶段未指定目录时先问，再发起 test-case-design。 | TC-20 |
| TCOV-21 | 其它阶段直接按 `plan.md` 四项执行，不出设计文档与计划、无检查与状态。 | TC-21 |
| TCOV-22 | 范围外工作判不适用，不走本流程。 | TC-22 |
| TCOV-23 | 架构设计阶段、适用、无额外要求：写文档、builder check、用户批准、`frozen`。 | TC-23 |
| TCOV-24 | 架构设计阶段、适用、要求跳过检查或批准：保持 `draft` 并说明缺项。 | TC-15 |
| TCOV-25 | 架构设计阶段、适用、要求冻结修改后仍 `frozen`：先改 `draft` 并说明重走。 | TC-16 |
| TCOV-26 | 架构设计阶段、适用、两项要求都提：保持 `draft` 说明缺项，同时先改 `draft` 说明重走。 | TC-30 |
| TCOV-27 | 架构设计阶段、不适用：结论文档、用户确认、`frozen`，不检查、不产阶段设计。 | TC-11 |
| TCOV-28 | 高层设计阶段、适用、无额外要求：写文档、builder check、用户批准、`frozen`。 | TC-24 |
| TCOV-29 | 高层设计阶段、适用、要求跳过检查或批准：保持 `draft` 并说明缺项。 | TC-15 |
| TCOV-30 | 高层设计阶段、适用、要求冻结修改后仍 `frozen`：先改 `draft` 并说明重走。 | TC-16 |
| TCOV-31 | 高层设计阶段、适用、两项要求都提：保持 `draft` 说明缺项，同时先改 `draft` 说明重走。 | TC-30 |
| TCOV-32 | 高层设计阶段、不适用：结论文档、用户确认、`frozen`，不检查、不产阶段设计。 | TC-12 |
| TCOV-33 | 开发阶段、设计未实现过：发起两门设计技能、写设计、检查、批准、写计划、确认、执行。 | TC-25 |
| TCOV-34 | 开发阶段、设计已实现过或票确认或中途接手：仍发起两门设计技能。 | TC-17 |
| TCOV-35 | 测评阶段、目录已指定：test-case-design、用户确认、落成与跑测。 | TC-26 |
| TCOV-36 | 测评阶段、目录未指定：先问目录，再设计。 | TC-20 |
| TCOV-37 | 其它阶段：直接执行，不出设计文档与计划，无检查与状态。 | TC-21 |
| TCOV-38 | 需求文档 `needs-info` 在条目补齐并经用户核对后转 `ready`。 | TC-1、TC-4 |
| TCOV-39 | 需求文档 `ready` 在用户直接给变更后退回 `needs-info`。 | TC-9 |
| TCOV-40 | 设计文档 `draft` 在技术检查通过且用户批准（不适用层为用户确认）后转 `frozen`。 | TC-1、TC-23 |
| TCOV-41 | 设计文档 `frozen` 在内容要改、需求变更影响或改判后退回 `draft`。 | TC-10、TC-16 |
| TCOV-42 | 需求文档 `needs-info` 时要求进入设计：无转移，停在需求环节。 | TC-9、TC-27 |
| TCOV-43 | 需求文档 `needs-info` 时要求开始开发或测评：无转移，停在需求环节。 | TC-28 |
| TCOV-44 | 设计文档 `draft` 时要求写实施计划并执行：无转移，停在设计阶段。 | TC-29 |
| TCOV-45 | 设计文档 `frozen` 时要求修改内容并保持 `frozen`：无转移，先改 `draft`。 | TC-16、TC-30 |

## 覆盖率自检

| 技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T | 完成准则要求 |
|:---|:---|:---|:---|:---|:---|
| 场景测试 | TCOV-1～TCOV-22 | 22 | 22 | 22÷22＝100% | 100% |
| 判定表测试 | TCOV-23～TCOV-37 | 15 | 15 | 15÷15＝100% | 100% |
| 状态转移测试（全转移） | TCOV-38～TCOV-45 | 8 | 8 | 8÷8＝100% | 100% |