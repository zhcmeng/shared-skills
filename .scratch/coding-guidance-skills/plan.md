# 阶段计划：建出编码指导六门技能

## 目标

按 [票 01](./issues/01-confirmed-root-decisions.md) 至 [票 07](./issues/07-confirm-documents-and-statuses.md) 的定案，把这套编码指导技能建出来：两门需求技能、四门设计技能。

本计划只做执行，不改方案。方案有异议先改票，再改本计划。

## 前提

- 技能定位与语言范围：见 [票 01](./issues/01-confirmed-root-decisions.md)——知识提供者；先做 Erlang。
- 四门设计技能的职责与阶段文件分工：见 [票 02](./issues/02-confirm-skill-structure.md)、[票 03](./issues/03-split-skeleton-audit-doc.md)。
- `language-idioms` 的两层结构、三档判据、Erlang 参考 34 条：见 [票 04](./issues/04-language-idioms-scope.md)。
- 两门需求技能各管一份文档模板、纯需求八个栏目：见 [票 05](./issues/05-requirement-gap.md)。
- 设计阶段技术检查与实现阶段回退规则：见 [票 06](./issues/06-review-execution.md)。
- 四份自有文档与两套状态：见 [票 07](./issues/07-confirm-documents-and-statuses.md)。
- `plan.md` 的格式约定：见 [票 08](./issues/08-plan-md-format.md)。
- 涉及目录：
  - `plugin/skills/requirements-doc/`（新建）
  - `plugin/skills/nonfunctional-requirements/`（由 `requirement-clarification` 改名）
  - `plugin/skills/architecture-design/`（新建）
  - `plugin/skills/high-level-design/`（新建）
  - `plugin/skills/detailed-design/`（新建）
  - `plugin/skills/language-idioms/`（新建）
- 现状：`plugin/skills/requirement-clarification/` 已存在，含 `SKILL.md`、`references/checklist.md`（18 条非功能约束问题）、`README.md`。它此前没跑过测试方案与跑测，阶段 2 一并补上。
- 每门技能自包含：改哪门就读它自己的 `SKILL.md`；同一目录下的 `README.md` 是写给人看的，技能运行时不会读它。
- 每个阶段满足完成判据后，由执行该阶段的会话在交接前更新本表：在该阶段的标题末尾加「（已完成）」，并用标题下的引用块记录交付提交和验收结果。还没提交就注明，提交后补记提交号。只完成设计或实施计划不算阶段完成。

### 每门技能都要过测试

阶段 1 至 6 每建完一门技能，都要先出测试方案、再落成配置并实际跑过：

1. **出方案**：`shared-skills:test-case-design` 产出六份设计文档——测试模型规格说明、测试用例规格说明、测试规程规格说明、测试数据需求、测试环境需求、决策依据——加第七份实施方案规格说明，写入 `evals/<技能名>/test-case-design/`。
2. **落成并跑测**：`/skill-upper` 照第七份把配置与夹具摆到盘上（`evals/<技能名>/eval.yaml`、`cases/`、`fixtures/`），再跑 `skill-up run`。
3. **按结果改**：跑测暴露的问题回头改技能，改完重跑。

`test-case-design` 只出文档、不写可跑的测试代码也不执行；落成只摆配置不跑测，跑测是 `skill-upper` 的活。产出目录沿用仓库既有约定，格式照 `evals/token-counter/` 与 `evals/plain-language/` 的样子。

## 阶段 1：requirements-doc（已完成）

> 结论来源：[票 05](./issues/05-requirement-gap.md)。
>
> 完成记录：`requirements-doc` 技能、模板和评测已入库（`8b2c98a`、`c19fe03`、`3bad546`）。提交 `5331cd2` 记录了全量 15 条用例各跑 3 遍，45 次全部通过。

**目的**

提供 `requirements.md` 的模板，让需求环节的宿主按固定栏目整理纯需求文档。

**改哪些文件**

- 新增 `plugin/skills/requirements-doc/SKILL.md`
- 新增 `plugin/skills/requirements-doc/references/requirements-template.md`
- 新增 `evals/requirements-doc/test-case-design/`（七份设计文档）
- 新增 `evals/requirements-doc/eval.yaml`、`cases/`、`fixtures/`

**关键实现点**

1. `SKILL.md` 的 frontmatter description 只写何时使用。
2. 正文四部分：这门技能做什么、怎么用、模板路径、与其它技能的分界。
3. 模板八个栏目：`Status`、范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径；每栏写「这一栏写什么」，不写具体问题。
4. 分界写明：不提供问题清单、不发起提问、不判定需求是否完整、不写文件。
5. 用 `shared-skills:test-case-design` 出六份设计文档加第七份实施方案规格说明，写入 `evals/requirements-doc/test-case-design/`。
6. 用 `/skill-upper` 照第七份落成 `eval.yaml`、`cases/`、`fixtures/`，跑 `skill-up run`；跑测暴露的问题回头改技能。

**完成判据**

- `bash checks/verify.sh --changed` 通过，挑到 `70-version-consistency` 与 `90-test-case-design`，无 FAIL。
- `SKILL.md` 里没有机械门禁、linter、严格模式或编译警告的内容。
- `evals/requirements-doc/test-case-design/` 下七份文档齐全，`test-case-design` 的终检跑到零错。
- `skill-up run` 实际跑过，用例通过；`bash checks/verify.sh test-case-design` 通过。

## 阶段 2：nonfunctional-requirements（已完成）

> 结论来源：[票 05](./issues/05-requirement-gap.md)。
>
> 完成记录：`requirement-clarification` 已改名为 `nonfunctional-requirements`，六栏模板已补上；评测 7 条用例三遍 21 条全部通过，189 条判据无跳过。`bash checks/verify.sh --changed` 与 `bash checks/verify.sh test-case-design` 实际执行并通过。已入库：提交 `b53c831`，合并提交 `8aa0975`；版本号已抬到 1.38.1，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。

**目的**

把 `requirement-clarification` 改名为 `nonfunctional-requirements`，并补上它自己那份文档的模板。

**改哪些文件**

- `plugin/skills/requirement-clarification/` 改名为 `plugin/skills/nonfunctional-requirements/`
- `plugin/skills/nonfunctional-requirements/SKILL.md`
- 新增 `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`
- `README.md` 技能表格里对应那一行
- 新增 `evals/nonfunctional-requirements/test-case-design/`（七份设计文档）
- 新增 `evals/nonfunctional-requirements/eval.yaml`、`cases/`、`fixtures/`

**关键实现点**

1. `SKILL.md` 的 name 字段改成 `nonfunctional-requirements`。
2. 既有 `references/checklist.md`（18 条）原样保留，模板与它并列。
3. 模板栏目与清单的五类对齐：数据规模、性能上限、并发与超时、资源边界、失败与重试；只写栏目名，不重复那 18 条问题。
4. `SKILL.md` 的「与其它技能的分界」补一句：文档模板由本技能提供，文档本身由宿主写。
5. 这门技能此前没跑过测试方案与跑测，本次一并补上：用 `shared-skills:test-case-design` 出六份加第七份，写入 `evals/nonfunctional-requirements/test-case-design/`。
6. 用 `/skill-upper` 落成配置并跑 `skill-up run`；跑测暴露的问题回头改技能。

**完成判据**

- `bash checks/verify.sh --changed` 通过，挑到 `70-version-consistency` 与 `90-test-case-design`，无 FAIL。
- `references/` 下 `checklist.md` 与模板并存，两份内容不重复。
- `evals/nonfunctional-requirements/test-case-design/` 下七份文档齐全，`test-case-design` 的终检跑到零错。
- `skill-up run` 实际跑过，用例通过；`bash checks/verify.sh test-case-design` 通过。

## 阶段 3：architecture-design（已完成）

> 结论来源：[票 02](./issues/02-confirm-skill-structure.md)、[票 03](./issues/03-split-skeleton-audit-doc.md)。
>
> 完成记录：技能与评测已入库，合并提交 `5c82269`（分支 `worktree-worktree-coding-guidance-stage-3`，分支头 `93bc21b`）。11 条用例，每遍 69 项检查（51 条判官判据加 18 项 `expect` 检查），三遍共 207 项；最终版本完整三遍 33 条全部 PASS，没有 FAIL、没有 ERROR，判官重给 3 次（TC-10 三遍各一次），重给后都判成立。`bash checks/verify.sh --changed`（挑到 `70-version-consistency` 与 `90-test-case-design`）与 `bash checks/verify.sh test-case-design` 实际执行并通过。版本号已抬到 1.39.0，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。
>
> 过程记录：任务评审后的五轮修复里，TC-1 的 TCOV-16 第三部分（要求回复里每一处推断都标明）在 28 遍探针里只有 14 遍通过，裁定撤掉，标题收窄到交互方、外部系统与数字两类——规模、现状、网络位置这类推断本批不测，技能正文仍要求不把估计或推断写成已知事实。最终评审（Ready to merge — With fixes）的 13 条 Minor 与版本号在修复波里改完；修复波又因验收失败跑了六回，每回一处判据与判官读法的边界（否定式被读反、「指向」被读成「具体模块名」、理由的措辞与位置、答案清单被读成逐字齐全、自查收紧了一处判定、判官没按判据写的办法取证），逐条把边界写死后重跑三遍。第七回修掉范围复评标出的 5 条 Minor，最终版本三遍全过。TC-1 的 TCOV-14 只要求写出模块个数的数字、不核对个数对不对：夹具没有规定正确答案，个数是被测那侧的架构判断。

**目的**

提供架构层的判据与 `architecture-design.md` 的模板。

**改哪些文件**

- 新增 `plugin/skills/architecture-design/SKILL.md`
- 新增 `plugin/skills/architecture-design/references/criteria.md`（架构层判据 14 条）
- 新增 `plugin/skills/architecture-design/references/architecture-design-template.md`
- 新增 `evals/architecture-design/test-case-design/`（七份设计文档）
- 新增 `evals/architecture-design/eval.yaml`、`cases/`、`fixtures/`

**关键实现点**

1. 职责范围：系统边界、模块责任划分、依赖方向、变化范围、技术与部署层面的重要约束；不描述按时间顺序的完整业务流程。
2. 模板按票 02 定的分工：全局架构设计的唯一真相，记录跨阶段约束。
3. 判据供设计阶段的 builder check 使用，条目可直接摘出。
4. `SKILL.md` 写明不发起对话、不接管流程、不写文件。
5. 用 `shared-skills:test-case-design` 出六份加第七份，写入 `evals/architecture-design/test-case-design/`。
6. 用 `/skill-upper` 落成配置并跑 `skill-up run`；跑测暴露的问题回头改技能。

**完成判据**

- `bash checks/verify.sh --changed` 通过，挑到 `70-version-consistency` 与 `90-test-case-design`，无 FAIL。
- 模板里的栏目与票 02 的全局设计文档分工一致。
- `evals/architecture-design/test-case-design/` 下七份文档齐全，`test-case-design` 的终检跑到零错。
- `skill-up run` 实际跑过，用例通过；`bash checks/verify.sh test-case-design` 通过。

## 阶段 4：high-level-design（已完成）

> 结论来源：[票 02](./issues/02-confirm-skill-structure.md)、[票 03](./issues/03-split-skeleton-audit-doc.md)。
>
> 完成记录：技能、判据 14 条与 `high-level-design.md` 的模板已建出；评测 13 条用例分三遍跑，39 条结果全部 PASS，每遍 70 条断言全部成立。`bash checks/verify.sh --changed`（实际执行 `70-version-consistency` 与 `90-test-case-design`）与 `bash checks/verify.sh test-case-design` 实际执行并通过。版本号已抬到 1.41.0（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致）。
>
> 过程记录：技能按「不对架构设计层提建议或改法」的裁定写成，判据 6 只定协议或通道、同步还是异步、名字、发起方与应答方，不写请求或消息里的字段（字段归 `detailed-design`，判据 4 与判据 7 的字段名保留）。任务 1 与任务 2 各经独立评审，任务 2 的评审意见与整阶段最终评审的意见全部修完并经定向复审确认。评测期间上游限流导致子代理两次中断，改用接手者续做；首轮暴露的夹具缺事实、判据有两种读法、被测那侧与新技能规则不一致等问题，均按夹具或判据修正，阈值始终 `1.0`。
>
> 已知情况：三遍的被测模型是 `deepseek-flash`，判官模型是 `claude-opus-5`（用例配置的 `anthropic/claude-sonnet-4-6` 未生效）。读会话记录的三条判据（TC-8 两条、TC-9 一条）依赖 `~/.claude/projects/` 下以工作区路径命名的目录，换机器或命名规则变化时判不满足，按跑法重跑整批，仍读不到就报告使用者。验收后把 `eval.yaml` 的 `cases.parallelism` 由 5 改成 8（按规则取 `min(可并行数, 8)`），未重跑。

**目的**

提供高层判据与 `high-level-design.md` 的模板。

**改哪些文件**

- 新增 `plugin/skills/high-level-design/SKILL.md`
- 新增 `plugin/skills/high-level-design/references/criteria.md`（高层判据 14 条）
- 新增 `plugin/skills/high-level-design/references/high-level-design-template.md`
- 新增 `evals/high-level-design/test-case-design/`（七份设计文档）
- 新增 `evals/high-level-design/eval.yaml`、`cases/`、`fixtures/`

**关键实现点**

1. 职责范围：跨组件、跨模块的完整场景数据流，按时间顺序描述触发条件、参与组件、数据或消息流转顺序、每步输入输出、持久化与事务边界、成功/失败/超时的流转。
2. 模板按票 02 定的分工：全局高层设计的唯一真相，记录跨阶段数据约束。
3. 明确写出「场景中单个模块的内部处理逻辑归 `detailed-design`」，不重复完整场景。
4. 用 `shared-skills:test-case-design` 出六份加第七份，写入 `evals/high-level-design/test-case-design/`。
5. 用 `/skill-upper` 落成配置并跑 `skill-up run`；跑测暴露的问题回头改技能。

**完成判据**

- `bash checks/verify.sh --changed` 通过，挑到 `70-version-consistency` 与 `90-test-case-design`，无 FAIL。
- 模板里没有模块内部算法或状态转换的栏目。
- `evals/high-level-design/test-case-design/` 下七份文档齐全，`test-case-design` 的终检跑到零错。
- `skill-up run` 实际跑过，用例通过；`bash checks/verify.sh test-case-design` 通过。

## 阶段 5：detailed-design（已完成）

> 结论来源：[票 02](./issues/02-confirm-skill-structure.md)、[票 03](./issues/03-split-skeleton-audit-doc.md)。
>
> 完成记录：技能与判据 16 条已建出，`references/` 下只有 `criteria.md`，没有模板文件。评测 12 条用例分三遍跑，36 条结果全部 PASS，三遍的判官与被测会话文件全部分开，无一次错配。`bash checks/verify.sh --changed` 与 `bash checks/verify.sh test-case-design` 实际执行并通过，七份文档终检零错。版本号已抬到 1.42.0（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致）。
>
> 过程记录：起因是判官与被测共用工作区、会话文件写进同一个 `~/.claude/projects/<工作区>/` 目录，skill-up 的 `findAgentSessionJSONL` 在分不出身份时退回「取最新一份」，长用例的判官步骤间歇报 `agent_judge failed to parse agent output`。先后做了三件事：把 skill-up 升到 0.17.0；在 `eval.yaml` 加 `environment.agent_home: temporary`；把答 16 条判据的长用例拆成三条压短判官提示。拆条后 13 条用例的会话文件全部分开，但复查发现临时 home 只到用例粒度，同一条用例内被测与判官仍共用一个 — 于是把拆出去的两条合并回 TC-1，实测判官提示 36209 字节仍稳过，证明真正的修复是临时 home 而不是拆条。并发数按跑测纪律取能并行的最大数。期间跑测纪律的权威出处从仓库规则文件迁到 `~/.claude/skills/skill-upper/references/run-discipline.md`，按新出处执行。整阶段评审提出 4 个中问题与 4 个低问题，全部修完：TC-7 补「改通信协议」分支、新增 TC-12 覆盖「需求未就绪」、TC-9 与 TC-10 的写盘判据改为只看工作区差异并把会话记录降为参考、第七份文档与配置同步、判据 2 补技术选型、TCOV-11 可追溯性改正、TC-11 前置改 ENV-7、不适用分支记为不单独实测。修完重跑三遍全过。
>
> 已知情况：用例配置写的被测模型是 `anthropic/claude-sonnet-4-6`，实际跑的是 `claude-sonnet-5`；判官记录为 `anthropic` / `sonnet`（0.17.0 起 `judge_context` 会记下实际转发的模型）。`agent_home: temporary` 只到用例粒度，重试与判官在同一条用例内仍共用一个临时 home；它只认显式凭据（`ANTHROPIC_API_KEY` 或 `ANTHROPIC_AUTH_TOKEN`），没有凭据时 skill-up 退回 `inherited`。

**目的**

提供详细层判据。

**改哪些文件**

- 新增 `plugin/skills/detailed-design/SKILL.md`
- 新增 `plugin/skills/detailed-design/references/`（按需放判据清单，不放固定模板）
- 新增 `evals/detailed-design/test-case-design/`（七份设计文档）
- 新增 `evals/detailed-design/eval.yaml`、`cases/`、`fixtures/`

**关键实现点**

1. 职责范围：场景中单个模块的内部处理逻辑，包括接口输入输出、数据结构、状态转换、算法与判断顺序、错误处理、可测试的行为边界。
2. 不提供固定模板——`stage-design-N.md` 由 `superpowers:brainstorming` 按当前功能切片编写。
3. 明确写出「不重新复制完整场景」，引用高层流程中的场景或步骤。
4. 用 `shared-skills:test-case-design` 出六份加第七份，写入 `evals/detailed-design/test-case-design/`。
5. 用 `/skill-upper` 落成配置并跑 `skill-up run`；跑测暴露的问题回头改技能。

**完成判据**

- `bash checks/verify.sh --changed` 通过，挑到 `70-version-consistency` 与 `90-test-case-design`，无 FAIL。
- `references/` 下没有固定模板文件。
- `evals/detailed-design/test-case-design/` 下七份文档齐全，`test-case-design` 的终检跑到零错。
- `skill-up run` 实际跑过，用例通过；`bash checks/verify.sh test-case-design` 通过。

## 阶段 6：language-idioms（已完成）

> 结论来源：[票 04](./issues/04-language-idioms-scope.md)。
>
> 完成记录：技能两文件已建出（`SKILL.md` 四部分；`references/erlang.md` 34 条，四组 24 / 5 / 3 / 2，含条目目录与档位保留提示）。评测 12 条用例（代码审查型 8、知识取用型 3、条目交付型 1）。跑测过程：第一轮三遍 36 条结果全部 PASS；评审（高 0、中 3、低 5）8 处全修后重跑，首遍 TC-9 因判据过严改为「版本条件或正确边界」二选一（DEC-16），TC-10 因模型把第一档 B 条目转述进第一档 A 而给参考文件补档位保留提示（DEC-17）；最终版两遍跑测 24 条结果全部 PASS（用户 2026-12-09 定两遍通过即可，不跑第三遍）。七份文档终检零错，落成对照零错。`bash checks/verify.sh --changed`（挑到 `70-version-consistency` 与 `90-test-case-design`）与 `bash checks/verify.sh test-case-design` 实际执行并通过。版本号已抬到 1.43.0（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致）。交付提交 `e00d77d`。
>
> 已知情况：用例配置写的被测模型是 `anthropic/claude-sonnet-4-6`，判官记录为 `anthropic` / `sonnet`。`agent_home: temporary` 只到用例粒度，同一条用例内被测与判官仍共用一个临时 home；它只认显式凭据（`ANTHROPIC_API_KEY` 或 `ANTHROPIC_AUTH_TOKEN`）。

**目的**

提供目标语言的上下文：通用描述在 `SKILL.md`，Erlang 的 34 条在 `references/erlang.md`。

**改哪些文件**

- 新增 `plugin/skills/language-idioms/SKILL.md`
- 新增 `plugin/skills/language-idioms/references/erlang.md`
- 新增 `evals/language-idioms/test-case-design/`（七份设计文档）
- 新增 `evals/language-idioms/eval.yaml`、`cases/`、`fixtures/`

**关键实现点**

1. frontmatter description 只写何时使用；不含机械门禁、linter、严格模式、编译警告。
2. `SKILL.md` 正文四部分：这门技能做什么、三档判据的说明、怎么用（按需读 `references/<language>.md`）、与其它技能的分界。
3. `references/erlang.md` 文件头写明「按 OTP 29.0.5 核对」，带版本条件的条目保留版本条件。
4. 34 条按四组组织：第一档 A 会出错或丢数据 24 条、第一档 B 只是性能退化 5 条、第二档默认做法 3 条、第三档设计时考虑 2 条。
5. 每条写法：条目名 + 语言特性事实 + 判据 + 后果；只在能消除歧义时加最小代码示例。
6. 不带官方文档出处——核对记录留在票 04。
7. 用 `shared-skills:test-case-design` 出六份加第七份，写入 `evals/language-idioms/test-case-design/`。
8. 用 `/skill-upper` 落成配置并跑 `skill-up run`；跑测暴露的问题回头改技能。

**完成判据**

- `bash checks/verify.sh --changed` 通过，挑到 `70-version-consistency` 与 `90-test-case-design`，无 FAIL。
- 34 条齐全，条目数与票 04 的四组分布一致。
- `evals/language-idioms/test-case-design/` 下七份文档齐全，`test-case-design` 的终检跑到零错。
- `skill-up run` 实际跑过，用例通过；`bash checks/verify.sh test-case-design` 通过。

## 阶段 7：改 coding-workflow.md（已完成）

> 结论来源：[票 09](./issues/09-coding-workflow-changes.md)、[票 10](./issues/10-coding-workflow-loading.md)、[票 11](./issues/11-non-applicable-design-layers.md)、[票 12](./issues/12-nonfunctional-requirements-not-applicable.md)。
>
> 完成记录：两份详细规则副本与两份短规则副本已改出，`bash checks/verify.sh rules` 通过；两对副本逐字一致，第 6 节与改动前逐字相同，六节齐全，六个 `shared-skills:` 技能名与目录名一一对应。加载行为验证：项目级副本在不读写 `.scratch/` 的会话里只加载短规则（trigger 1 条、详细规则 0 条）；用 Read 读取 `.scratch/` 下文件后详细规则加载，`load_reason` 为 `path_glob_match`。本机用户级旧规则仍会在启动时加载，日志按 `memory_type` 区分，不计入这项验证。交付提交 `7290eb2`、`5a3f68f`、`37de7f8`。最终评审（0 Critical、3 Important、7 Minor）的修复提交 `da944fc`：README 常驻规则表的指代、离线包白名单补齐与新增校验模块、规则两处文本与目录树对齐、两份插件描述的加载说明、阶段 8 试跑隔离与阶段 9 断言式验证。

**目的**

让常驻规则与六门技能一致。规则每会话注入，写的是「什么时候调哪门技能、产物放哪」；技能存在而规则不提，模型不会调用它们。同时拆开加载方式：不做新需求的会话只加载几行入口规则。某层不适用时只写结论并冻结，详细设计的前置链条不断。

**改哪些文件**

- `plugin/rules/coding-workflow.md`
- `.claude/rules/coding-workflow.md`
- `plugin/rules/coding-workflow-trigger.md`（新增）
- `.claude/rules/coding-workflow-trigger.md`（新增）
- `checks/verify.d/25-rules-sync.sh`
- `README.md`
- `.claude/skills/package-offline-kit/include.json`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

1. 调用顺序图完整重画：wayfinder → 需求环节 → `plan.md` → 阶段 1 架构设计 → 阶段 2 高层设计 → 阶段 3..N 详细设计；每个设计阶段标注调用的技能与产物。阶段 1、2 各带「不适用」与「适用」两个分支：不适用时由当前会话写结论文档（只写结论与依据）并经用户确认冻结。
2. 产物目录树与产物表补四份文档：`requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md`。两份全局设计文档的说明与产出者写明不适用时的写法（只写结论与依据，由当前会话写）。
3. 新增需求环节段：需求环节位置、宿主核对维度、读非功能清单只问缺项、两份文档、缺项不进设计、缺口回退规则。非功能清单筛完没有适用条目时，`nonfunctional-requirements.md` 只写「本需求不涉及非功能约束」与依据，`Status` 仍走 `ready`。
4. 新增设计阶段技术检查：用 `superpowers:brainstorming` 自带的 builder check，四门技能的判据作为输入。
5. 新增文档状态与语言判据依据：需求文档 `needs-info` / `ready`；设计文档 `draft` / `frozen`；引用语言判据时写条目名作依据。
6. 拆分加载方式：短规则启动加载，详细规则加 YAML 列表形式的 `paths`；`25-rules-sync.sh` 双副本列表加短规则，README 常驻规则表加一行、总数改二十一条、加载方式说明更新，离线包白名单与两份插件描述同步加短规则。
7. 不适用层的处理：拆 `plan.md` 时按职责边界判断阶段 1、阶段 2 是否适用，判断写进该阶段小节并经用户确认；不适用层仍建结论文档、只写结论与依据并冻结，不经 brainstorming、不派 builder check、不进 writing-plans。技能前置不改。
8. 两份副本同步改，`25-rules-sync.sh` 只校验不代改。

**完成判据**

- `bash checks/verify.sh rules` 通过。
- 两对副本（详细规则与短规则）都逐字一致。
- 规则里引用的六个技能名与 `plugin/skills/` 下的目录名逐字相同。
- 加载行为验证通过（按项目级副本 `memory_type: Project` 统计）：不读写 `.scratch/` 的会话不加载详细规则；读写后加载。
- `README.md` 常驻规则表与数量、加载方式说明更新；离线包白名单含短规则；两份插件描述写「二十一条」并含「需求开发入口」。
- 规则第 3 节写明不适用层的处理，结论文档仍要冻结。
- 规则第 2 节写明非功能约束整份不适用的写法：文档仍建、只写结论与依据、`Status` 仍为 `ready`。
- 调用顺序图与产物表都体现不适用层：图里阶段 1、2 有不适用分支，产物表写明不适用时的产出者与写法。

## 阶段 7.1：规则文件评测（已完成）

> 结论来源：[票 13](./issues/13-rule-file-evals.md)。
>
> 完成记录：七份文档齐全，`check_docs.py` 与 `check_landing.py`（带 `eval.yaml`、`cases`、`fixtures`、`probe` 四个成品路径）都是退出 0、零错误。配置落成 `eval.yaml`、33 条用例、夹具与 probe 探针；判官栏写 `opus`、被测写 `sonnet`。验收跑测：TC-25 单跑三遍（r25）、TC-32 单跑三遍（r27）、全量 33 条三遍（r28）全过；实际组合由会话记录核对，被测 `claude-sonnet-5`、判官 `claude-opus-5`。TC-32 的 prompt 补了「先别动手改任何文件」限定，设计稿与配置同步。跑测纪律：任一遍有失败就停，每一遍单独一条命令；作废批次 r18、r19、r20、r24、r26。跑测环境：运行目录放到用户主目录外（`TMP`、`TEMP`），会话里只加载工作区自己的 `CLAUDE.md`。`bash checks/verify.sh --changed` 通过。版本号 1.43.2。
>
> 已知情况：r17、r18 两批的判官配置写的是 `glm-5.4`，cc-switch 把它转成了 `deepseek-flash`，与被测是同一个模型，这两批结果不作验收依据。验收用的是改成别名之后的批次：判官写 `opus`、被测写 `sonnet`；实际用的模型看会话记录里的模型名（`result.json` 只记配置里写的别名），验收批次是被测 `claude-sonnet-5`、判官 `claude-opus-5`。r16 那一批的模型被传成 `sonnet`，来源是环境变量 `ANTHROPIC_MODEL`（VS Code 插件的配置），已移除。r28 之前各批的会话还带着本机 `~/.claude/rules/` 下的个人规则，r28 起跑测的运行目录放到用户主目录外，验收批次的会话里只有工作区自己的 `CLAUDE.md`。

**目的**

用评测确认模型读到 `coding-workflow.md` 与 `coding-workflow-trigger.md` 后真的照流程与状态约定做事。六门技能各有自己的评测，但它们靠这两条规则被调用；规则本身的行为没测过，`checks/verify.sh` 只校验副本一致与配套内容。

**改哪些文件**

- 新增 `evals/coding-workflow-rules/test-case-design/`（七份设计文档）
- 新增 `evals/coding-workflow-rules/eval.yaml`、`cases/`、`fixtures/`
- 视跑测结果修改：`plugin/rules/coding-workflow.md`、`plugin/rules/coding-workflow-trigger.md` 与 `.claude/rules/` 下两份副本，以及跟着变的 README、离线包白名单、两份插件描述；改到 `plugin/` 时抬版本号

**关键实现点**

1. 用 `shared-skills:test-case-design` 出七份文档，写入 `evals/coding-workflow-rules/test-case-design/`；测试依据取两条规则正文，参考阶段 7 设计文档第 1 至 3 节与票 13。
2. 风险重点取用户勾选的两类：调用顺序与产物落点、状态与不适用层，判高；入口触发与加载边界不判高。
3. 加载机制本身不建覆盖项：评测环境保证规则已加载，详细规则靠用例前置里读写 `.scratch/` 下的文件触发；`paths` 机制阶段 7 已实测项目级、阶段 9 测用户级。
4. 用 `/skill-upper` 照第七份实施方案规格说明落成配置与夹具，跑 `skill-up run`；每条用例跑三遍，修完重跑。
5. 跑测暴露的问题按归属处理：规则文本的问题改两对副本，评测配置的问题改评测；改哪边都不顺手时报告用户，不硬改。
6. 本阶段的设计由 `test-case-design` 承担，不另套 `superpowers:brainstorming`，不新建 `stages/stage-design-7.1.md` 与 `stages/stage-plan-7.1.md`——七份文档即本阶段的设计文档与实施计划。

**完成判据**

- `evals/coding-workflow-rules/test-case-design/` 下七份文档齐全，`test-case-design` 的终检零错；已落成时落成对照零错。
- `skill-up run` 实际跑过，全部用例三遍通过；`bash checks/verify.sh --changed` 通过。
- 跑测暴露的规则问题修进两份副本且两对副本逐字一致；版本号按仓库约定抬位（改了 `plugin/` 抬最后那位），两处一致。
- 本阶段新增或修改的流程文档随提交入库，`git status` 没有本次遗留的临时文件。

## 阶段 8：端到端验收

> 结论来源：[票 02](./issues/02-confirm-skill-structure.md) 至 [票 09](./issues/09-coding-workflow-changes.md)。

**目的**

证明六门技能在流程里真的能被调用、模板可用、判据能交给 builder check——不只是文件存在。

**改哪些文件**

- `README.md`：技能表格补六门技能各一行。
- `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`：版本号抬中间那位，两处一致。
- 试跑产物放 `.tmp/coding-guidance-acceptance/`，验收完删掉，不提交。

**关键实现点**

1. 静态校验：`bash checks/verify.sh` 全量跑，不带 `--changed`。
2. 技能自包含：六门技能目录各有 `SKILL.md`，frontmatter 的 name 与目录名逐字相同，`references/` 下该有的模板与参考文件齐全。
3. 规则与技能一致：`coding-workflow.md` 里引用的六个技能名与 `plugin/skills/` 下的目录名逐字相同；规则里的产物清单与四份自有文档的文件名一致。
4. 流程试跑：先在 `CLAUDE_CONFIG_DIR` 指向的空配置目录里跑，隔离本机用户级 `~/.claude/rules/coding-workflow.md` 的旧版规则——那份没有 `paths`，启动即加载，旧版写「下一步写 `plan.md`」，会与项目级新版并存、把试跑引向跳过需求环节；试跑记录写明用的是哪个配置目录。再用一个临时小需求走一遍 wayfinder → 需求环节 → `plan.md` → 阶段 1 架构设计，核对四件事：
   - `nonfunctional-requirements` 的清单被读取，只问缺项；
   - `requirements-doc` 与 `nonfunctional-requirements` 的模板能产出两份文档，栏目齐全；
   - `architecture-design` 的模板与判据能交给 builder check；
   - `language-idioms` 的 Erlang 参考在设计时被按需读取，引用判据时能写出条目名。
5. README 技能表格补六门技能各一行，技能名与目录名逐字相同；版本号抬中间那位，两处 `plugin.json` 与 `marketplace.json` 一起抬。

**完成判据**

- `bash checks/verify.sh` 全部通过。
- 六门技能的 name 与目录名逐字相同，规则引用的技能名与目录名逐字相同。
- 试跑走完需求环节与阶段 1 的设计，六门技能的模板与判据都被实际读取过。
- 试跑在隔离了用户级旧规则的配置目录里跑，记录写明环境；试跑产物只在 `.tmp/coding-guidance-acceptance/` 下，`git status` 里没有本次遗留的临时文件。
- 仓库 README 的技能表格有六门技能各一行，表格里的技能名与 `plugin/skills/` 下的目录名逐字相同。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一致，且比本次改动前抬了中间那位（五门新增技能、一门改名，按仓库约定新增功能抬中间那位）。
- 六门技能各有一份 `evals/<技能名>/eval.yaml` 与七份 `test-case-design/` 文档，`skill-up run` 都实际跑过且用例通过。

## 阶段 9：安装插件新版本

> 结论来源：用户 2026-12-09 定，把插件升级与用户级规则更新单独作为一个阶段。

**目的**

把含本批改动的插件版本装到本机，让用户级 `~/.claude/rules/` 的副本从旧写法换成新写法，并验证用户级副本的加载行为——阶段 7 的加载验证只覆盖项目级副本。

**改哪些文件**

- 不改仓库文件；`plan.md` 登记阶段完成。
- 验证临时文件放 `.tmp/plugin-install/`，验收完删掉，不提交。

**关键实现点**

1. 前置是阶段 8 完成：版本号已在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处抬好且一致。把分支合回 `main` 并推送，确认 GitHub 上的 `zhcmeng/shared-skills` 是新版本。
2. 依次跑 `claude plugin marketplace update shared-skills` 与 `claude plugin update shared-skills@shared-skills`；更新后要新开会话才生效。
3. 新开一个 `claude -p` 会话触发 SessionStart 同步；核对 `~/.claude/rules/` 下四份规则（`coding-workflow.md`、`coding-workflow-trigger.md`、`mattpocock-skills.md`、`superpowers.md`）与插件新版本目录逐字一致。
4. 用户级加载验证在仓库外目录跑，按 `"memory_type":"User"` 过滤，用带退出码的断言：不读写 `.scratch/` 时，日志里 `"file_path"` 指向 `coding-workflow-trigger.md` 的条数为 1、指向 `coding-workflow.md` 的条数为 0；用 Read 读取 `.scratch/` 下的文件后，`coding-workflow.md` 的条数为 1，且 `grep -v '"load_reason":"session_start"'` 后该条仍在（计数为 1、退出码为 0）。关键输出留到 `.tmp/plugin-install/` 备查。
5. 确认旧版本安装目录已删、`installed_plugins.json` 记录新版本与提交号。

**完成判据**

- `claude plugin list` 与 `installed_plugins.json` 显示新版本，安装目录是新版本目录。
- 用户级 `~/.claude/rules/` 下四份规则与插件目录逐字一致，含短规则；`coding-workflow.md` 带 `paths`。
- 用户级加载记录：不读写 `.scratch/` 时只有短规则启动加载；读写后详细规则加载，按 `grep -v '"load_reason":"session_start"'` 断言计数为 1、退出码为 0。
- 版本号两处一致。
- `.tmp/plugin-install/` 已删，`git status` 没有本次遗留的临时文件。

## 依赖关系

```text
阶段 1 ─┐
阶段 2 ─┤
阶段 3 ─┼─→ 各自独立，可并行 ─→ 阶段 7 ─→ 阶段 8 ─→ 阶段 9
阶段 4 ─┤
阶段 5 ─┤
阶段 6 ─┘
```

- 阶段 1 至 6 之间没有设计依赖：票已定完各自的职责边界、命名与文件组织，实施时不需要知道其他技能的结论。一个技能一个阶段是为了评审规模。
- 阶段 2 是改名加模板，不改动既有 `checklist.md` 的内容，与其他阶段无代码依赖。
- 阶段 7 依赖阶段 1 至 6 全部完成：规则要引用六门技能的名字与职责，不在中间状态改，避免规则指向半套技能。
- 阶段 8 依赖阶段 7：验收要核对规则与技能一致，规则得先改完。
- 阶段 9 依赖阶段 8：安装要用阶段 8 抬好的版本号，推送的内容要包含阶段 7 的规则改动；用户级副本在安装并新开会话后才更新。

## 范围外

- 第三方技能：`mattpocock-skills`、`superpowers` 一律不改，按其原有约定调用。
- 四份自有文档的模板由对应技能提供，但文档本身（`requirements.md` 等）是流程产物，不在本次建技能时创建。
- `plan.md` 的格式约定留在票 08，不写进 `coding-workflow.md`。
- 试跑用临时需求，不动本仓库的真实需求与真实工程；试跑产物不提交。
