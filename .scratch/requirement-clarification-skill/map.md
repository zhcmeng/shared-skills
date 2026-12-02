# 地图：requirement-clarification 技能

Label: wayfinder:map

## Destination

把 requirement-clarification 技能规格所需的决策定完，交给下一个会话写 `SKILL.md` 并建进 shared-skills。本次只建图与票，不写规格、不建技能。

## Notes

- 技能定位：只做非功能约束（性能上限、并发与超时、失败与重试、资源边界、数据规模）的澄清清单，作为上下文提供给发起澄清的技能或流程。范围限《工程-软件生命周期信息模型》§2.2；功能需求与边界不由本技能负责。
- 工作形态：提供检查清单与缺口判据，由发起澄清的技能或流程读取，按发起方自己的方式追问；「先审已有需求、标出缺的项、只问缺的那几项」「追问到底，不给默认值或常见档位」写进正文供发起方采用。
- 产出形态：仅作为模型的上下文，不独立出文档；出文档靠用户环境已有的工作流。
- 名称与触发：目录名 `requirement-clarification`；自动触发加手动调用；description 只写使用场景，内部机制与排除项写进正文。
- 不写验证字段：验证是测试环节的事，留给 `test-case-design`。
- 来源文档 `C:\Study\work\pages\工程-软件生命周期信息模型.md` 不在仓库内，不能引用这个本机路径；§2.2 的要点内联进技能正文。
- 落地时按仓库约定：`plugin/skills/requirement-clarification/SKILL.md`、README 表格加一行、版本号抬中间位（新增技能）、跑 `bash checks/verify.sh --changed`。
- 产物目录按 `C:\investment\.claude\rules\coding-workflow.md` 划分：本目录放 `map.md` 与 `issues/`；票解完、Not yet specified 清空后写 `plan.md`；每个阶段的设计与计划放 `stages/stage-design-N.md`、`stages/stage-plan-N.md`，子阶段用小数编号；`glossary.md` 按需建。流程为 wayfinder 解票 → `plan.md` 拆阶段 → 每阶段依次 `superpowers:brainstorming`（设计获批）与 `superpowers:writing-plans`（计划确认）后执行。

## Decisions so far

- **票 01：用户答不出非功能数字时的终止行为**。先从业务事实引导一次（用户规模、数据量、调用场景）；用户仍说不知道，或明确说现阶段定不了、先跳过，才算坚持，随即停止追问、声明需求不完整并声明不应进入开发或测试。缺口只说缺哪项，不解释后果（目标用户是程序员，属常识）。用户补上数字后接着问完剩余项。已确认部分的呈现归票 03。见 [issues/01-termination-when-values-unknown.md](issues/01-termination-when-values-unknown.md)。
- **票 02：与 grilling、brainstorming、test-case-design 的触发边界**。本技能不发起询问、不接管对话，只提供非功能约束的上下文；发起澄清的技能或流程（不限于 brainstorming）读取清单后按自己的方式问。范围收窄为只做非功能约束，功能需求与边界不再涉及。票 01 的追问与终止规则写进正文，发起技能有自己规则时以其为准；description 只写使用场景。见 [issues/02-trigger-boundaries.md](issues/02-trigger-boundaries.md)。
- **票 03：对话内的澄清结果怎么呈现**。本技能不规定呈现形态，逐项问答还是分段整理全归宿主；手动调用时当前对话的模型充当宿主，按清单与规则问，呈现随当前对话。对话里整理出的内容算宿主的输出，本技能不写文件、不独立出文档。见 [issues/03-conversation-output-shape.md](issues/03-conversation-output-shape.md)。
- **票 04：清单的条目与措辞**。全量 18 条问题清单，宿主按程序形态、有无数据库、有无外部调用、部署环境自行筛选（不展示筛选过程），筛出的必须全部答完；有一条没答案且用户坚持不答，按票 01 停止。答案落成「必须 / 禁止 + 数字或口径」，顺序为数据规模 → 性能上限 → 并发与超时 → 资源边界 → 失败与重试。见 [issues/04-checklist-contents.md](issues/04-checklist-contents.md)。

## Not yet specified

<!-- 四张票均已解答，无遗留决策；下一步按流程写 plan.md 拆阶段。 -->

## Out of scope

- 技能建成后的测评：交给 `skill-upper` 与 `skill-judge`，不在本次建技能的范围内。
- 做成常驻规则：用户要的是 skill，不是 `plugin/rules/` 下的规则。
- §2.2 以外的生命周期环节（开发、测试、发布、部署、排查、维护）：超出「需求澄清」的技能范围。
