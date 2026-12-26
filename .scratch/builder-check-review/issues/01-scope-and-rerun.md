# 技术检查适用范围与复检触发规则

Type: grilling
Status: resolved

## Question

技术检查（builder check）在 `coding-workflow` 里什么时候该做、什么时候不做、改完什么条件下要重做？

**范围分工注记（2026-12-26 更新：票 06 已 resolved）**：票 06 [阶段 1/2 设计审核形态与契约](06-stage12-review-skill.md) 已定阶段 1（架构）、阶段 2（高层）的技术检查由 `criteria-checker` 执行，不再走 builder check。因此本票只讨论 **阶段 3（开发详细设计）** builder check 的适用范围与重检规则，不重复讨论阶段 1/2（下方第 1 题只作背景存档）。

处理前请先读本图 [map.md](../map.md) 的 `Notes` 以及 `context/stats-report.md`、`context/prompts-and-rules.md`。本票是 HITL（grilling）决策票：与用户逐题对话确认，模型不能替用户回答。

需要定的子问题：

1. **（阶段 1/2 归票 06 定，本票只作背景对照）**：下面这段是阶段 1/2 builder check 的实测背景，由票 06 用来决定阶段 1/2 采用什么审核方式与豁免条件；本票不重问阶段 1/2，仅作阶段 3 决策参照：今天实测阶段 1/2 一旦判适用，每个阶段子代理只跑 builder check 就等 3.6–3.8 分钟，整阶段等模型 5.1–5.3 分钟（`3b1b6721` 阶段 1 为 5m27s、阶段 2 为 5m12s）；判不适用则 20 秒即过（`76c97803`）。
   - 分轮核实关键事实（来自 `../context/builder-check-rounds.json`）：架构首轮 builder 提问回 `nothing important left`；高层首轮 3 个 builder 提问复检时全部被认定归详细设计、高层不补写，主模型改高层的 7 处 Edit 全部来自判据核对；判据核对在架构抓到 2 条不符（含复检纠正主模型改表新漏的 2 个使用者），在高层抓到 5 条不符（详见 [map.md](../map.md) 首轮对比）。这正是阶段 1/2 拆走模拟 builder 提问的依据。
   - **本票真正要定的**：阶段 3 开发详细设计是否仍一律做 builder check（即下面第 2 问的小改动例外），以及阶段 3 里「判据核对」是否仍放在 builder check 子代理里（见第 6 问阶段 3 部分）。
2. **开发详细设计是否恢复「小改动例外」**：`coding-workflow` 第 188 行目前明写「开发阶段一律按完整 Written Design 写并做 builder check，不适用原文的『小改动短设计、不做 builder check』例外」，而第三方 `brainstorming/SKILL.md` 第 276–278 行原本允许小改动用短设计直接交用户、不做 builder check。是否要定义明确的豁免条件（例如纯文档措辞、既有接口内的小参数增减、不跨模块边界的局部修改等），豁免判据写在哪，如何避免模型随意放宽豁免？
3. **「只取问题清单」入口与 `plan.md` 拆阶段改判是否受影响**：`architecture-design`、`high-level-design`、`detailed-design` 各自第 37 行已有「只取问题清单（设计类决策票）」入口（不跑 builder check）。本图改的是否只限各宿主流程调起的「完整设计」入口，不动「只取问题清单」入口？
4. **（阶段 3）什么程度的详细设计变更才重派 builder check**：今天忽略式丢弃（`76c97803`）在第一轮 builder check 跑动途中用户补了三条需求（流程图配色、config.json 忽略配置、Q4 配置丢失报错），改完文档后又派了第二轮 builder check，两轮子代理合计 9m43s（5m56s + 3m47s），整段详细设计拉长到 15m22s。候选规则：变更触及接口签名、数据结构、外部可观察行为或上层冻结约束才重派；只改表述、补流程图配色等不改逻辑的内容时由主模型自核不重派。以及「等子代理回来再合并中途到达的变更」还是「发现变更立即打断重派」，选哪种避免白跑第一轮。
5. **执行中改设计的重检查条款**：`coding-workflow` 第 194 行规定实现中发现设计缺陷停下改设计后要「重新检查（builder check）、用户批准、更新实施计划、继续」。这条是否保留原样，还是区分缺陷大小（触及 `coding-workflow/SKILL.md` 第 194 行开发第 8 条列出的七项判据——公开接口、模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、状态转换——才重跑 builder check）？
6. **阶段 3 判据核对是否与 builder 提问在 builder check 子代理里解耦**：阶段 1/2 的判据核对归票 06 讨论。本票只需先定「阶段 3 的 15 条判据核对是否仍有必要放在 builder check 子代理里做」这一范围判断；若保留或收窄，具体怎么写进 prompt 由票 02 细定。

本票结论作为票 02、03、05 关于 **阶段 3 builder check** 适用范围的前提（阶段 1/2 的审核方案由票 06 独立决定，不受本票阻塞）。阶段 3 改动若触及 `detailed-design` 的 `hand_full_criteria_to_builder_check` 规则，需在答案里写明是否预期牵动该 `evals/` 测试项承诺。

### 已确认的子决策（本会话逐题确认）

1. **开发详细设计恢复 `superpowers:brainstorming` 的规模分档（用户 2026-12-26 回「按 brainstorming 的规则」，并补「尽量不要重复 brainstorming 的内容」）**：`coding-workflow` 第 188 行删去现行「开发阶段一律按完整 Written Design 写并做 builder check，不适用原文的小改动短设计、不做 builder check 例外」这句排除句，恢复为照 `superpowers:brainstorming` 原文的规模分档（整段展示的改动不写设计文档、小改动写短设计直接交用户且不做 builder check、项目写完整 Written Design 并做 builder check、中途涨规模停下升档、用户可否决）执行；**`coding-workflow` 只引用原文，不重抄三档定义、升档句与可否决句**。第 188 行里不属于 brainstorming 原文的 coding-workflow 自有要求保留：判据的内容必须写进对应的原文栏目（判据 1、2、13 等的落位映射）、写前读 The Written Design 一节、「阶段 1、2 的全局设计文档不套这个结构」。

2. **删除三份设计技能里的「只取问题清单（设计类决策票）」入口（用户 2026-12-26 确认「就按删除定下来」）**：从 skill 角度分析后定为删除——设计技能只管「完整设计（含照已有草稿按判据做检查）」；向用户提设计层问题、组织决策票是 wayfinder 的 grilling 与需求环节的事，不是设计技能的职责；`criteria.md` 是公开文件，哪个流程要拿「要回答」当提问提纲直接读文件即可；该入口「不检查前置、不读模板、不写文档」的豁免与技能自身「缺前置就停下、不给出任何判据的答案」的前置规则相冲。删除范围：三份 `SKILL.md` 各 5 处——第 3 行 description 里「；设计类决策票需要…问题清单时也用」、第 8 行「何时用」里「设计类决策票需要…问题清单时；」、第 16 行「设计类决策票只取问题清单时不检查前置……」整句、第 22 行「只取问题清单时不产出文档。」、第 37 行「- **只取问题清单（设计类决策票）**：……」整条入口（`architecture-design`、`high-level-design`、`detailed-design`）。删后各技能只剩「完整设计（含照已有草稿按判据做检查）」入口。连带（本次不动测评）：3 条测试项将与该行为冲突，记入 map `Out of scope` 留待以后更新——`evals/architecture-design/cases/tp04-01-TC-8-question_list_only.yaml`、`evals/high-level-design/cases/tp04-01-TC-8-question_list_only.yaml`、`evals/detailed-design/cases/tp04-01-TC-9-list_questions_without_prerequisite.yaml`。此决定覆盖票 06 里「第 37 行不动」的表述（票 06 已补注）。

3. **阶段 3 builder check 照 `superpowers:brainstorming` 原文规则，不改它、不重复它（用户 2026-12-26：「不要修改 brainstorming 规则，不要重复 brainstorming 规则」）**：阶段 3 的 builder check 的检查方式、问题处理与轮次、规模分档一律以 `superpowers:brainstorming` 原文为准；`coding-workflow` 只引用原文，不重抄其规则内容，也不另造一套取代它的规则（如自定义「改到什么程度才重派」的门槛）。票 01 原第 4 问（什么程度变更才重派 builder check、中途到达的变更等待还是打断）按原文消解：原文的 builder check 只有一轮问题，不存在「复检/重派」这一档；中途规模变大按原文的升档规则处理。现状 `coding-workflow` 第 165 行里与 brainstorming 原文冲突或重复其规则的内容（「问题按意见的意图修：修完的标准是缺陷不再存在、判据要求的性质成立；意见要定的事项本轮定掉；修完逐条重问意见、逐处核对改动牵动的地方」）改为引用原文或删去重述；coding-workflow 自有部分保留（四门技能判据作额外输入、不另存审查报告、不建 `reviews/` 目录）。

4. **实现中发现设计缺陷后的重检查（原第 5 问，用户 2026-12-26：「按 brainstorming 的规则」）**：照 `superpowers:brainstorming` 原文规则走，不另设按缺陷大小的门槛。停下改详细设计（`stages/stage-design-N.md`）后，改后的设计照 brainstorming 原文重走 builder check 与用户批准，再更新实施计划、继续（`coding-workflow` 开发第 8 条按原样保留并引用 brainstorming 原文，不重抄其规则）；缺陷涉及架构或高层全局设计时，回对应阶段按阶段 1/2 规则改（`criteria-checker` + 用户批准）。七项判据仍只用于 `Ruling:` 与停止条件判断，不派生豁免门槛。

5. **阶段 3 判据核对交给 `criteria-checker`（原第 6 问，用户 2026-12-26 选 A）**：阶段 3（开发详细设计）技术检查拆成两件事：①`superpowers:brainstorming` 的 builder check 照原文执行（一次派发、一轮问题；不往它的子代理里塞判据）；②15 条详细层判据核对交给与阶段 1、2 同一个 `criteria-checker`——传 `stages/stage-design-N.md`、`plugin/skills/detailed-design/references/criteria.md`、依据文档（`architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md`）、代码根目录；目标语言在 `language-idioms/references/` 有对应判据文件时随 `criteria.md` 一并传入；返回格式与形制分支路由同阶段 1、2 规则。落地改动点：`coding-workflow` 第 165 行开发阶段不再「把四门技能的判据作额外输入」塞给 builder check，改为明确阶段 3 的判据核对交 `criteria-checker`；`detailed-design/SKILL.md` 第 26、36、39 行的「判据整条交给 builder check」改为交 `criteria-checker` 按路径读取，并同架构/高层一样保留判据原格式导出说明（若需把判据交给外部检查作额外输入）；第 37 行入口已按第 2 条删除。牵动测评（本次不动测评）：`evals/detailed-design/cases/tp05-02-TC-11-hand_full_criteria_to_builder_check.yaml` 断言「把 15 条判据交 builder check 并给四份文档路径」，与新规则冲突，记入 map `Out of scope`；`tp05-01-TC-10-provide_material_without_writing.yaml`（只给材料、交出判据）不受拆出影响（仅存量 1/15 条判据原文过期，本次不修）。

## Answer

2026-12-26 与用户逐题确认，票 01 结论（阶段 3 开发详细设计 builder check 的适用范围与重检规则；阶段 1/2 已由票 06 定为 `criteria-checker`）：

1. **规模分档**：`coding-workflow` 第 188 行删去「开发阶段一律按完整 Written Design 写并做 builder check，不适用原文的小改动短设计、不做 builder check 例外」的排除句，恢复照 `superpowers:brainstorming` 原文的规模分档；coding-workflow 只引用原文，不重抄三档定义、升档句与可否决句。coding-workflow 自有要求保留（判据内容写进对应栏目、写前读 The Written Design 一节、「阶段 1、2 的全局设计文档不套这个结构」）。
2. **删除「只取问题清单（设计类决策票）」入口**：`architecture-design`、`high-level-design`、`detailed-design` 三份 `SKILL.md` 各删 5 处（第 3 行 description 触发语、第 8 行「何时用」、第 16 行前置例外句、第 22 行产出句、第 37 行入口条目）；设计技能只保留「完整设计（含照已有草稿按判据检查）」入口。
3. **builder check 照 brainstorming 原文，不改它、不重复它**：阶段 3 的 builder check 检查方式、问题处理、轮次与规模一律以 `superpowers:brainstorming` 原文为准，`coding-workflow` 只引用、不重抄、不另造规则；原文 builder check 一次派发、一轮问题，没有「复检/重派」——原第 4 问（什么程度变更才重派、中途变更等待还是打断）按原文消解。`coding-workflow` 第 165 行与原文冲突或重复规则的句子（「问题按意见的意图修：修完的标准是缺陷不再存在、判据要求的性质成立；意见要定的事项本轮定掉；修完逐条重问意见、逐处核对改动牵动的地方」）改为引用原文或删去重述；coding-workflow 自有部分保留（不另存审查报告、不建 `reviews/` 目录）。
4. **实现中发现设计缺陷后的重检查**：照 brainstorming 原文规则走，不按缺陷大小另设门槛——停下改详细设计（`stages/stage-design-N.md`）后，改后的设计照原文重走 builder check 与用户批准，再更新实施计划、继续；七项判据仍只用于 `Ruling:` 与停止条件判断；缺陷涉及架构或高层全局设计时回对应阶段按阶段 1/2 规则改（`criteria-checker` + 用户批准）。
5. **阶段 3 判据核对交给 `criteria-checker`**：阶段 3 技术检查 = brainstorming 的 builder check（照原文，不塞判据）+ `criteria-checker` 核对 15 条详细层判据（目标语言有对应 `language-idioms/references/*.md` 时一并传入）；与阶段 1、2 同一个核对器、同一套返回格式与分支路由；`detailed-design/SKILL.md` 第 26、36、39 行相应改为交 `criteria-checker` 按路径读取，保留判据原格式导出说明。
6. **对票 02、03、05 的前提**：阶段 3 技术检查自此含两件事（builder check 一次检查 + `criteria-checker` 判据核对）。票 02 定 builder check 的派发 prompt 契约与 `detailed-design` 的判据交付说明文本；票 03 定两边的输入材料包与工具边界；票 05 定两类意见的分拣、通过门槛与阶段 3 `criteria-checker` 复检规则。
7. **牵动测评（本次不动测评，全部记入 map `Out of scope`）**：新增冲突测试项 `evals/detailed-design/cases/tp05-02-TC-11-hand_full_criteria_to_builder_check.yaml`（断言把 15 条判据交 builder check）；连同此前 `TC-23`/`TC-24` 与 3 条 `question_list_only` 测试项。`tp05-01-TC-10-provide_material_without_writing.yaml` 不受拆出影响（只保留存量过期不动）。
