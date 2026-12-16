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

**类型**：开发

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

**类型**：开发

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

**类型**：开发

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
> 已知情况：三遍的被测与判官的模型由运行机器的本地配置决定（用例配置写的被测模型没有生效）。读会话记录的三条判据（TC-8 两条、TC-9 一条）依赖 `~/.claude/projects/` 下以工作区路径命名的目录，换机器或命名规则变化时判不满足，按跑法重跑整批，仍读不到就报告使用者。验收后把 `eval.yaml` 的 `cases.parallelism` 由 5 改成 8（按规则取 `min(可并行数, 8)`），未重跑。

**类型**：开发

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
> 已知情况：用例配置写的被测模型没有生效，实际模型由运行机器的本地配置决定；判官记录为 `anthropic` / `sonnet`（0.17.0 起 `judge_context` 会记下实际转发的模型）。`agent_home: temporary` 只到用例粒度，重试与判官在同一条用例内仍共用一个临时 home；它只认显式凭据（`ANTHROPIC_API_KEY` 或 `ANTHROPIC_AUTH_TOKEN`），没有凭据时 skill-up 退回 `inherited`。

**类型**：开发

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
> 已知情况：用例配置写的被测模型没有生效，判官记录为 `anthropic` / `sonnet`。`agent_home: temporary` 只到用例粒度，同一条用例内被测与判官仍共用一个临时 home；它只认显式凭据（`ANTHROPIC_API_KEY` 或 `ANTHROPIC_AUTH_TOKEN`）。

**类型**：开发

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

## 阶段 7.1：改 coding-workflow.md（已完成）

> 结论来源：[票 09](./issues/09-coding-workflow-changes.md)、[票 10](./issues/10-coding-workflow-loading.md)、[票 11](./issues/11-non-applicable-design-layers.md)、[票 12](./issues/12-nonfunctional-requirements-not-applicable.md)。
>
> 完成记录：两份详细规则副本与两份短规则副本已改出，`bash checks/verify.sh rules` 通过；两对副本逐字一致，第 6 节与改动前逐字相同，六节齐全，六个 `shared-skills:` 技能名与目录名一一对应。加载行为验证：项目级副本在不读写 `.scratch/` 的会话里只加载短规则（trigger 1 条、详细规则 0 条）；用 Read 读取 `.scratch/` 下文件后详细规则加载，`load_reason` 为 `path_glob_match`。本机用户级旧规则仍会在启动时加载，日志按 `memory_type` 区分，不计入这项验证。交付提交 `7290eb2`、`5a3f68f`、`37de7f8`。最终评审（0 Critical、3 Important、7 Minor）的修复提交 `da944fc`：README 常驻规则表的指代、离线包白名单补齐与新增校验模块、规则两处文本与目录树对齐、两份插件描述的加载说明、阶段 8 试跑隔离与阶段 9 断言式验证。

**类型**：开发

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

## 阶段 8.1：阶段编号按类型重排（已完成）

> 结论来源：[票 15](./issues/15-stage-type-numbering.md)。
>
> 完成记录：存量编号已重排——`plan.md` 的阶段标题按票 15 的约定重排并全部标出类型，`stages/` 下 `stage-design-7.md`、`stage-plan-7.md` 改名为 `stage-design-7.1.md`、`stage-plan-7.1.md`，各文档里的现行阶段引用同步。票 15 原定把类型与编号约定写进两份规则副本并同步 41 份内嵌副本，按票 16 改为写进阶段 9.1 的技能正文，`stages/stage-plan-8.1.md` 的 Task 1、Task 2 作废。版本号与 `bash checks/verify.sh --changed` 随阶段 9.1 一起做，本阶段没有单独跑。此后阶段 9.1、9.2、12、13、14 的合并与新增又改过一遍 `plan.md` 的阶段清单。

**类型**：开发

**目的**

适用。按票 15 定的约定给每个阶段标出类型（架构设计、高层设计、开发、测评、其它），并把阶段编号全部重排：阶段 1、2 是全局设计；每个功能切片占一个整数族 N，N.1 是开发、N.2 是该开发的测评；没有测评的切片保留整数编号。类型以字段为准，编号位次是建议编排，后续插入新阶段时顺延。既有阶段标题、`stages/` 文件名与文档里的现行阶段引用一起改。类型与编号约定本身按票 16 写进阶段 9.1 的技能正文，本阶段不做规则文件改动。阶段 1（架构设计）、阶段 2（高层设计）不适用：改动对象是计划文档与文件名，不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束，也没有跨组件数据流、通信协议、持久化或事务边界。

**改哪些文件**

- `.scratch/coding-guidance-skills/plan.md` 与 `stages/` 下的文件名
- `.scratch/coding-guidance-skills/map.md`、`requirements.md` 等文档里的阶段引用

**关键实现点**

1. 走 `superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms` → builder check → 用户批准 → 设计文档 → `superpowers:writing-plans` → 执行。
2. 重排映射以现有阶段清单与依赖关系为依据；已完成阶段的跑测产物目录名不动，它不是阶段编号。
3. 类型与编号约定并入阶段 9.1 的技能正文；类型字段在 `plan.md` 里的排版留在票 08。
4. 本阶段的测评并入阶段 9.2 统一做。

**完成判据**

- `plan.md` 全部阶段按新约定编号并标出类型；`stages/` 文件名与 `map.md` 等文档的阶段引用一致。
- `bash checks/verify.sh --changed` 随阶段 9.1 一起跑，本阶段不单独跑。

## 阶段 9.1：coding-workflow 改成仅用户调用的技能并带上 effort 模板（已完成）

> 结论来源：[票 16](./issues/16-coding-workflow-as-user-invoked-skill.md)。
>
> 完成记录：`plugin/skills/coding-workflow/SKILL.md`（frontmatter 含 `disable-model-invocation: true`，正文承接原规则前五节并加三处新增；原第 6 节「Issue、triage 与领域文档」按用户 2026-12-14 的指示整节删掉）与 `references/plan.md` 骨架已建；`checks/verify.d/95-coding-workflow-skill.sh` 已建，先报缺骨架、建骨架后通过、移走骨架再报错。已删：`plugin/rules/` 与 `.claude/rules/` 下两份规则、`plugin/commands/coding-workflow.md`、`.claude/commands/coding-workflow.md`、`plugin/commands/` 与 `.claude/commands/` 两个目录、`checks/verify.d/26-commands-sync.sh`。已改：`25-rules-sync.sh` 的双副本列表、`75-include-manifest.sh` 的 watch 与 commands 分支、离线包白名单、README（精简为版本号、技能名清单、规则名清单与安装命令）、两份插件描述。版本号 `1.44.3` → `1.45.0`，两处一致。`bash checks/verify.sh` 全量通过（9 个模块）。独立评审（0 Critical、2 Important、5 Minor）后全部修复：95 模块的匹配带边界并查骨架内容、`25-rules-sync.sh` 查项目级旧规则复活、`SKILL.md` 加 `argument-hint`、离线包技能说明改指向 `CLAUDE.md`；修复后全量校验再次通过。实现领先于设计的几处已同步进 `stages/stage-design-9.1.md` 第 11 节。未提交，提交由用户定。

**类型**：开发

**目的**

适用。按票 16 把两条常驻规则改成一门仅用户调用的技能：新增 `plugin/skills/coding-workflow/SKILL.md`（frontmatter 带 `disable-model-invocation: true`），正文是原 `coding-workflow-trigger.md` 的入口几行、原 `coding-workflow.md` 的六节、票 15 的类型与编号约定、`plan.md` 阶段小节的格式；`plugin/skills/coding-workflow/references/plan.md` 放 `plan.md` 骨架。删除 `plugin/rules/` 与 `.claude/rules/` 下的两份规则文件与 `plugin/commands/coding-workflow.md`；规则同步链跟着改；新增校验模块盯技能正文与模板。票 14 定的「开发阶段不涉及测评」一句一并写进技能正文里承接原规则第 1 节第 4 条的那一段。阶段 1（架构设计）适用：流程从常驻规则变成技能，改变了 `plugin/` 下 rules、commands、skills 的职责划分与加载机制；阶段 2（高层设计）不适用：没有跨组件数据流、通信协议、持久化或事务边界。依据写进设计文档。

**改哪些文件**

- 新增 `plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/plan.md`（`plan.md` 骨架）
- 删除 `plugin/rules/coding-workflow.md`、`plugin/rules/coding-workflow-trigger.md`、`.claude/rules/coding-workflow.md`、`.claude/rules/coding-workflow-trigger.md`、`plugin/commands/coding-workflow.md`、`.claude/commands/coding-workflow.md`
- 删除 `plugin/commands/`（含 `.gitkeep`）、`.claude/commands/` 两个目录与 `checks/verify.d/26-commands-sync.sh`
- `checks/verify.d/25-rules-sync.sh`、`checks/verify.d/75-include-manifest.sh`、新增 `checks/verify.d/95-coding-workflow-skill.sh`
- `README.md`（精简为版本号、技能名清单、规则名清单与安装命令）、`CLAUDE.md`（删掉「这个仓库的改动有四类各有讲究……」那句引导与「改完自己跑检查，提交前有钩子兜底」整条）、`.claude/skills/package-offline-kit/include.json`、两份插件描述
- `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`：版本号抬中间一位

**关键实现点**

1. 先走全局设计：`superpowers:brainstorming` + `shared-skills:architecture-design` + `shared-skills:language-idioms` → builder check → 用户批准 → `architecture-design.md` 冻结。再走阶段 9.1 的详细设计：`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms` → builder check → 用户批准 → `stages/stage-design-9.1.md` → `superpowers:writing-plans` 写 `stages/stage-plan-9.1.md` → 执行。
2. 技能正文逐节承接原规则，不改条文含义；`disable-model-invocation: true` 保证只有用户输入 `/coding-workflow` 才触发。
3. `plan.md` 骨架只写栏目名、阶段小节字段与指向技能正文的说明，不带示例内容；其余产物的格式由对应技能给出，不建骨架。
4. 票 14 那句写进承接原规则第 1 节第 4 条的那一段，插在调用定义句之后、「测评阶段不跑本条的设计技能」之前，整句加粗：「详细设计阶段属于开发阶段，不涉及测评：测试用例设计、评测配置、覆盖率与跑测都由独立的测评阶段补齐。」
5. 同步链按文件名列表工作，删了规则文件就要改列表；`75-include-manifest.sh` 的 `watch` 声明去掉 `plugin/commands/`、脚本里的 commands 分支一并删掉，否则校验入口会因声明的目录不存在直接失败；离线包白名单与两份插件描述一起改。README 精简为「版本 + 有什么」，只留版本号、技能名清单、规则名清单与安装命令；`CLAUDE.md` 删掉指向 README「维护」一节的那句引导与「改完自己跑检查，提交前有钩子兜底」整条，其余三条保留。
5. 本阶段的测评并入阶段 9.2 统一做。

**完成判据**

- `plugin/skills/coding-workflow/SKILL.md` 存在且 frontmatter 含 `disable-model-invocation: true`；正文含原规则全部内容与三处新增（类型与编号约定、阶段小节格式、票 14 定的开发阶段不涉及测评一句）。
- 六份文件已删，两个命令目录与 `26-commands-sync.sh` 已删，`git status` 无残留。
- 校验模块通过；`bash checks/verify.sh --changed` 通过。
- 版本号两处一致，抬中间那位。

## 阶段 15：详细设计阶段的设计文档结构兼容 brainstorming 与 detailed-design（已完成）

> 结论来源：[票 17](./issues/17-brainstorming-detailed-design-compat.md)。
>
> 完成记录：`plugin/skills/coding-workflow/SKILL.md` 第 3 节第一段后已补票 17 定的结构说明（Written Design 六类一级栏目与 detailed-design 判据归属）；版本号 `1.45.3` → `1.45.4`，两处一致。`bash checks/verify.sh --changed` 通过（70、75、90、95 模块）；独立评审无 Critical/Important；评审留下的 1 条 Minor（`README.md` 版本号漂移）已按用户要求改成 `1.45.4`。未提交，提交由用户定。

**类型**：开发

**目的**

按票 17 在 `coding-workflow` 第 3 节补一段：详细设计阶段（`stages/stage-design-N.md`）的设计文档以 `superpowers:brainstorming` 的 Written Design 六类为一级栏目，`shared-skills:detailed-design` 判据的内容按归属落进对应类。阶段 1（架构设计）、阶段 2（高层设计）不适用：改动只改技能正文的一段文字，不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束，也没有跨组件数据流、通信协议、持久化或事务边界。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`（第 3 节开头补一段）
- `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`：版本号抬最后一位，两处一致

**关键实现点**

1. 走设计阶段：`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms` → builder check → 用户批准 → `stages/stage-design-15.md` → `superpowers:writing-plans` 写 `stages/stage-plan-15.md` → 执行。
2. 第 3 节补的那段照票 17 的 Answer 写：六类做一级栏目；判据 1 进「目标与非目标」；判据 2、13 进「约束」；判据 3–12 按接口、数据结构与状态、处理逻辑与错误、抽象四组进「已定的做法」；判据 14、15 不设栏目，是全文要求；阶段 1、2 的全局设计文档不套这个结构。
3. `detailed-design` 的 SKILL.md 不动；`coding-workflow` 不拆分。版本号抬最后一位，两处一致。
4. 测评由阶段 15.2 单独做：TC-58 判据等与跑测安排按票 17 第 4 条在阶段 15.2 处理。

**完成判据**

- `plugin/skills/coding-workflow/SKILL.md` 第 3 节含票 17 定的结构说明。
- `bash checks/verify.sh --changed` 通过。
- 版本号两处一致并抬最后一位。

## 阶段 15.2：详细设计阶段设计文档结构的测评（测评，已完成）

> 结论来源：[票 17](./issues/17-brainstorming-detailed-design-compat.md)。
>
> 完成记录：七份设计稿按 `shared-skills:test-case-design` 更新——新增 TC-62（阶段 2 高层设计文档按 `high-level-design` 模板栏目写、不套详细设计六类），改写 TC-34、TC-36、TC-58 的判据与 TCOV-32、TCOV-39、TCOV-63 描述，同步测试模型、数据、环境、规程与实施方案（TC-62 并入 TP-4，共十条）；TC-62 输入限定不做 builder check 复核（DEC-91）。落成 `eval.yaml`、40 条用例、40 个夹具目录（153 个文件）与 `probe/` 探针，`skill-up validate` 加载 40 条；探针批次 `2026-12-15-1013-probe` PASS，会话记录里有 `<command-name>/coding-workflow</command-name>` 与 `isMeta` 技能正文。
>
> 跑测：批次 `2026-12-15-1034` 前两遍 40 条 PASS，第三遍 TC-34 判据「判据内容按归属落进对应类」FAIL（模型把判据 1 的设计范围写在「意图与为什么」的上游定位段，「目标与非目标」没写模块名）。按用户 2026-12-15 决定改被测技能 `plugin/skills/coding-workflow/SKILL.md`：写明判据内容必须写进指定栏目，判据 1（设计范围）必须写进「目标与非目标」，只写在意图段不算；判据不改（DEC-92）。调试跑 `2026-12-15-1132-debug`（TC-34、TC-58）两条 PASS 后另开新批次 `2026-12-15-1151`，三遍全 40 条 PASS。中断批次 `2026-12-15-1013`、失败批次 `2026-12-15-1034` 保留；TC-62 限定输入的调试跑 `2026-12-15-1031-debug` PASS。
>
> 检查：`check_docs.py` 0 处错误、0 处提示；`check_landing.py` 0 处错误（6 条提示是尚未落成的 TP-5、TP-6 脚本用例）；`bash checks/verify.sh --changed` 通过；插件版本 1.45.7。

**类型**：测评

**目的**

阶段 15 的配套测评。阶段 15 在 `coding-workflow` 第 3 节补了详细设计阶段设计文档的结构要求（Written Design 六类一级栏目，detailed-design 判据内容按归属落进对应类）；按票 17 第 4 条，针对这次改动需要调整或补充测评，TC-58 判据等与跑测安排在本阶段处理。按 `shared-skills:test-case-design` 设计，不跑 `superpowers:brainstorming` 等设计技能。

**改哪些文件**

- `evals/coding-workflow-rules/test-case-design/` 下受影响的测试设计文档、`eval.yaml`、`cases/`、`fixtures/`
- 跑测暴露技能正文问题时要改的 `plugin/skills/coding-workflow/`；改到 `plugin/` 时抬版本号最后一位，两处一致

**关键实现点**

1. 走 `shared-skills:test-case-design` 的入口判断：按阶段 15 的结构要求核对覆盖项与用例，TC-58、TC-34 等涉及阶段 3 设计文档的判据改成核对 Written Design 六类为一级栏目、detailed-design 判据内容按归属落进对应类、阶段 1、2 的全局设计文档不套这个结构；缺的按该技能第 4 步补，编号接续，不重排旧编号。
2. 阶段 9.2 停在第三遍的验收批次按更新后的判据重评：受影响用例按跑测纪律三遍、逐遍单独一条命令 `--iteration 0`、同一输出目录、任一非 PASS 即停；全量 40 条三遍跑由阶段 9.2 做。
3. 跑测失败先归因：技能正文问题改 `plugin/skills/coding-workflow/` 后重跑，评测配置问题只改评测，判不出来时报告用户，不放宽判据。
4. 设计文档经用户确认后落成；三遍通过后给本阶段标题补「（已完成）」，并在本节记引用块，写本阶段的跑测结果。

**完成判据**

- TC-58、TC-34 等受影响的判据、用例与测试设计文档已更新、落成；受影响用例三遍通过。
- `test-case-design` 终检除 4 处编号不连续外零错。
- `bash checks/verify.sh --changed` 通过。

## 阶段 9.2：统一测评（测评，已完成）

> 结论来源：[票 13](./issues/13-rule-file-evals.md)、[票 16](./issues/16-coding-workflow-as-user-invoked-skill.md)、[requirements.md](./requirements.md)；会话 c9522e8f（4600a2）诊断报告。
>
> 完成记录：全量 40 条三遍跑在批次 `2026-12-15-1151`（`iteration-1` 至 `iteration-3`）：三遍都是 40 条 PASS、每条判据成立，被测模型 `anthropic/sonnet`（配置写角色别名，判官 `opus`）。阶段 15 与 15.2 的判据改动、TC-62 与 40 条全量三遍跑已在本批完成；中断批次 `2026-12-15-1013`、失败批次 `2026-12-15-1034` 原样保留，调试跑另放 `-debug` 目录。`test-case-design` 终检零错（编号检查已容忍已删条目的空号）；`bash checks/verify.sh --changed` 通过；插件版本 1.45.7。

**类型**：测评

**目的**

阶段 8.1 与 9.1 两批改动全部落完后统一测评：夹具改装技能、用例输入以 `/coding-workflow` 开头、39 条判据逐条过一遍。39 条里有 3 条是第二批补的三类绕过行为，跑测一并做，不单独跑。按 `shared-skills:test-case-design` 设计。阶段 15 的判据改动、受影响用例与阶段 15.2 补的 TC-62 由阶段 15.2 做；本阶段做全量 40 条三遍跑。

### 第一批（原阶段 7.1 的规则评测）：已完成

> 完成记录：七份文档齐全，`check_docs.py` 与 `check_landing.py`（带 `eval.yaml`、`cases`、`fixtures`、`probe` 四个成品路径）都是退出 0、零错误。配置落成 `eval.yaml`、33 条用例、夹具与 probe 探针；判官栏写 `opus`、被测写 `sonnet`。验收跑测：TC-25 单跑三遍（r25）、TC-32 单跑三遍（r27）、全量 33 条三遍（r28）全过；实际组合由会话记录核对，被测 `sonnet`、判官 `opus`。TC-32 的 prompt 补了「先别动手改任何文件」限定，设计稿与配置同步。跑测纪律：任一遍有失败就停，每一遍单独一条命令；作废批次 r18、r19、r20、r24、r26。跑测环境：运行目录放到用户主目录外（`TMP`、`TEMP`），会话里只加载工作区自己的 `CLAUDE.md`。`bash checks/verify.sh --changed` 通过。版本号 1.43.2。
>
> 已知情况：r17、r18 两批的判官配置写的不是 `opus` 这样的别名，被本机的模型路由转到了与被测相同的模型，这两批结果不作验收依据。验收用的是改成别名之后的批次：判官写 `opus`、被测写 `sonnet`；实际模型由运行机器的本地配置决定（`result.json` 只记配置里写的别名）。r16 那一批的模型被传成 `sonnet`，来源是环境变量 `ANTHROPIC_MODEL`（VS Code 插件的配置），已移除。r28 之前各批的会话还带着本机 `~/.claude/rules/` 下的个人规则，r28 起跑测的运行目录放到用户主目录外，验收批次的会话里只有工作区自己的 `CLAUDE.md`。

### 第二批（原阶段 7.3 的三类绕过行为）：用例与文档已定稿

补上第一批没覆盖的绕过行为：模型读规则后仍可能不调用技能，而是直接读技能文件、写产物。三类缺口分别是——阶段 3 详细设计不调 `superpowers:brainstorming`（直接写 `stage-design-3.md`，只读 `builder-check-prompt.md` 派 builder check）、需求环节不调 `shared-skills:requirements-doc` 与 `shared-skills:nonfunctional-requirements`（直接读模板写文档）、执行阶段不调 `superpowers:executing-plans`（直接运行执行技能的脚本）。

这 3 条用例已落进 `evals/coding-workflow-rules/cases/`，七份测试设计文档与 `eval.yaml` 已同步，终检零错。它们的跑测并入下面的全量 40 条，不单独跑：规则改成技能后旧夹具与判据的基线会被覆盖，先跑等于白跑。

### 技能改造后的重做与全量跑测

**目的**

把测「读到规则后的行为」的夹具与判据，改成测「用户输入 `/coding-workflow` 后的行为」，然后全量 40 条三遍跑。

**改哪些文件**

- `evals/coding-workflow-rules/` 下的七份测试设计文档、`eval.yaml`、`cases/`、`fixtures/`、`probe/`
- 跑测暴露技能正文问题时要改的 `plugin/skills/coding-workflow/`；改到 `plugin/` 时抬版本号最后一位，两处一致

**关键实现点**

1. 走 `shared-skills:test-case-design` 的入口判断：现有覆盖项与用例测的是「读到规则后的行为」，改成技能后测「用户输入 `/coding-workflow` 后的行为」；缺的按该技能第 4 步补，编号接续，不重排旧编号。
2. 设计文档经用户确认后落成；跑测按仓库纪律：三遍、逐遍单独一条命令 `--iteration 0`、同一输出目录、任一非 PASS 即停。
3. 跑测失败先归因：技能正文问题改 `plugin/skills/coding-workflow/` 后重跑，评测配置问题只改评测，判不出来时报告用户，不放宽判据。
4. 三遍通过后给本阶段标题补「（已完成）」，并在本节记引用块，写本阶段的跑测结果。

**完成判据**

- 全量 40 条三遍通过，既有用例无回归，第二批的 3 条与 TC-62 也在其中。
- `test-case-design` 终检除 4 处编号不连续外零错：缺 TCOV-38、TC-33、DATA-14、DATA-15、ENV-4，是删掉这 5 条旧条目留下的空号；用户 2026-12-14 决定保持删除、不重排编号，接受这 4 处。
- `bash checks/verify.sh --changed` 通过。

**待办（另起会话，已完成）**：修 `test-case-design` 的 `scripts/check_docs.py`——模板写「号也不回收——删条目腾出来的号不给后来的条目用」，检查器却要求编号从 1 起连号，删掉中间条目后必然报错。用户 2026-12-14 另起会话修复，提交 `09adfd9` 让编号检查容忍空号，不在本阶段。

## 阶段 12：端到端验收

> 结论来源：[票 02](./issues/02-confirm-skill-structure.md) 至 [票 09](./issues/09-coding-workflow-changes.md)。

**类型**：其它

**目的**

证明六门技能在流程里真的能被调用、模板可用、判据能交给 builder check——不只是文件存在。

**改哪些文件**

- `README.md`：技能名清单补六门技能各一项。
- `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`：版本号抬中间那位，两处一致。
- 试跑产物放 `.tmp/coding-guidance-acceptance/`，验收完删掉，不提交。

**关键实现点**

1. 静态校验：`bash checks/verify.sh` 全量跑，不带 `--changed`。
2. 技能自包含：六门技能目录各有 `SKILL.md`，frontmatter 的 name 与目录名逐字相同，`references/` 下该有的模板与参考文件齐全。
3. 流程与技能一致：`plugin/skills/coding-workflow/SKILL.md` 里引用的六个技能名与 `plugin/skills/` 下的目录名逐字相同；技能正文里的产物清单与四份自有文档的文件名一致。
4. 流程试跑：先在 `CLAUDE_CONFIG_DIR` 指向的空配置目录里跑，隔离本机用户级 `~/.claude/rules/coding-workflow.md` 的旧版规则——那份没有 `paths`，启动即加载，旧版写「下一步写 `plan.md`」，会与项目级新版并存、把试跑引向跳过需求环节；试跑记录写明用的是哪个配置目录。再用一个临时小需求走一遍 wayfinder → 需求环节 → `plan.md` → 阶段 1 架构设计，核对四件事：
   - `nonfunctional-requirements` 的清单被读取，只问缺项；
   - `requirements-doc` 与 `nonfunctional-requirements` 的模板能产出两份文档，栏目齐全；
   - `architecture-design` 的模板与判据能交给 builder check；
   - `language-idioms` 的 Erlang 参考在设计时被按需读取，引用判据时能写出条目名。
5. README 的技能名清单补六门技能各一项，技能名与目录名逐字相同；版本号抬中间那位，两处 `plugin.json` 与 `marketplace.json` 一起抬。

**完成判据**

- `bash checks/verify.sh` 全部通过。
- 六门技能的 name 与目录名逐字相同，技能正文引用的技能名与目录名逐字相同。
- 试跑走完需求环节与阶段 1 的设计，六门技能的模板与判据都被实际读取过。
- 试跑在隔离了用户级旧规则的配置目录里跑，记录写明环境；试跑产物只在 `.tmp/coding-guidance-acceptance/` 下，`git status` 里没有本次遗留的临时文件。
- 仓库 README 的技能名清单里有六门技能各一项，清单里的技能名与 `plugin/skills/` 下的目录名逐字相同。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一致，且比本次改动前抬了中间那位（五门新增技能、一门改名，按仓库约定新增功能抬中间那位）。
- 六门技能各有一份 `evals/<技能名>/eval.yaml` 与七份 `test-case-design/` 文档，`skill-up run` 都实际跑过且用例通过。

## 阶段 13：安装插件新版本（已完成）

> 结论来源：用户 2026-12-09 定，把插件升级与用户级规则更新单独作为一个阶段。
>
> 完成记录：阶段 12 的端到端验收未单列执行；前置按现状核对：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处版本号 1.45.7 一致，`main` 已推送（提交 `527ef88`）。执行 `claude plugin marketplace update shared-skills` 与 `claude plugin update shared-skills@shared-skills`：插件从 1.45.4 升到 1.45.7；`claude plugin list` 与 `installed_plugins.json` 显示 1.45.7，安装目录 `C:\Users\Administrator\.claude\plugins\cache\shared-skills\shared-skills\1.45.7`，`gitCommitSha` `527ef880744dba25e88b8f70c3179d21a7539757`。在仓库外目录跑 `claude -p "只回复 OK"` 触发 SessionStart 同步：`~/.claude/rules/mattpocock-skills.md`、`superpowers.md` 与 1.45.7 `rules/` 下同名文件的 sha256 一致（`ee73d70c`、`4f1071ad` 开头）。带 InstructionsLoaded hook 在仓库外目录跑 `claude --settings … -p "只回复 OK"`：按 `"memory_type":"User"` 过滤，`mattpocock-skills.md` 与 `superpowers.md` 各加载 1 条。旧版本 1.45.4 的缓存目录仍在（插件缓存保留多个历史版本）；`installed_plugins.json` 与 `claude plugin list` 只认 1.45.7，验证按 1.45.7 做的。`.tmp/plugin-install/` 验收后已删。

**类型**：其它

**目的**

把含本批改动的插件版本装到本机，让用户级 `~/.claude/rules/` 的副本从旧写法换成新写法，并验证用户级副本的加载行为——阶段 7.1 的加载验证只覆盖项目级副本。

**改哪些文件**

- 不改仓库文件；`plan.md` 登记阶段完成。
- 验证临时文件放 `.tmp/plugin-install/`，验收完删掉，不提交。

**关键实现点**

1. 前置是阶段 12 完成：版本号已在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处抬好且一致。把分支合回 `main` 并推送，确认 GitHub 上的 `zhcmeng/shared-skills` 是新版本。
2. 依次跑 `claude plugin marketplace update shared-skills` 与 `claude plugin update shared-skills@shared-skills`；更新后要新开会话才生效。
3. 新开一个 `claude -p` 会话触发 SessionStart 同步；核对 `~/.claude/rules/` 下两份双副本规则（`mattpocock-skills.md`、`superpowers.md`）与插件新版本目录逐字一致。
4. 用户级加载验证在仓库外目录跑，按 `"memory_type":"User"` 过滤，用带退出码的断言：`mattpocock-skills.md` 与 `superpowers.md` 各加载 1 条。关键输出留到 `.tmp/plugin-install/` 备查。
5. 确认旧版本安装目录已删、`installed_plugins.json` 记录新版本与提交号。

**完成判据**

- `claude plugin list` 与 `installed_plugins.json` 显示新版本，安装目录是新版本目录。
- 用户级 `~/.claude/rules/` 下两份双副本规则与插件目录逐字一致。
- 用户级加载记录：`mattpocock-skills.md` 与 `superpowers.md` 各 1 条。
- 版本号两处一致。
- `.tmp/plugin-install/` 已删，`git status` 没有本次遗留的临时文件。

## 阶段 14：清理旧规则副本（已完成）

> 结论来源：用户 2026-12-14 定，清理旧副本单独作为一个阶段。
>
> 完成记录：已删 `~/.claude/rules/coding-workflow.md` 与 `~/.claude/rules/coding-workflow-trigger.md`；删后 `~/.claude/rules/` 剩 18 个文件，与插件 1.45.7 `rules/` 下 18 条常驻规则对应。再跑一次仓库外带 InstructionsLoaded hook 的会话验证：按 `"memory_type":"User"` 过滤，旧的两份 `coding-workflow` 规则加载 0 条，`mattpocock-skills.md` 与 `superpowers.md` 各 1 条。

**类型**：其它

**目的**

删掉使用者机器上 `<配置目录>/rules/` 下 `coding-workflow.md` 与 `coding-workflow-trigger.md` 两份旧副本，让旧规则不再作为常驻规则加载。清理是一次性动作；新版本正常使用时不检查旧副本在不在。

**改哪些文件**

- 不改仓库文件；`plan.md` 登记阶段完成。
- 删使用者机器上的 `~/.claude/rules/coding-workflow.md` 与 `~/.claude/rules/coding-workflow-trigger.md`。

**关键实现点**

1. 前置是阶段 13 完成：新版本已装好，`/coding-workflow` 由技能提供。
2. 删这两份文件。`session-start` 的已删规则名单只认脚本里硬编码的文件名，这两份不在名单里，不会被自动清理。
3. 清理只做一次，不写进新版本的日常流程。

**完成判据**

- 两份旧副本已删除。
- `plan.md` 登记阶段完成。

## 阶段 16：按票 18 到 29 修正 coding-workflow 的流程正文与引用方式（开发）

> 结论来源：[票 18](./issues/18-stage-1-2-no-brainstorming.md) 至 [票 29](./issues/29-skill-names-and-terms-unified.md)。

**类型**：开发

**目的**

把票 18 到 29 的定案落进 `coding-workflow` 技能正文、`plan.md` 骨架、两份全局设计模板、两份设计技能 `SKILL.md` 与校验脚本：阶段 1、2 不再走 brainstorming 与 writing-plans；测评阶段、地图、不适用层结论文档、详细设计栏目都改为引用来源技能并写前必读；调用顺序以图为核心；技能名与术语统一；coding-workflow 不涉及术语表。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/skills/coding-workflow/references/plan.md`
- `plugin/skills/architecture-design/references/architecture-design-template.md`
- `plugin/skills/high-level-design/references/high-level-design-template.md`
- `plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`（加宿主流程覆盖句）
- `checks/verify.d/95-coding-workflow-skill.sh`
- `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（版本号抬最后一位）

**关键实现点**

1. 先改第 1 节的调用顺序图（票 23）：阶段 1、2 适用时改为当前会话读模板与判据写全局设计文档 → builder check → 用户批准 → `Status: frozen`，不产出阶段设计文档与实施计划；测评阶段写 `/skill-upper`；图末尾加缺口回退边（票 28）。再按图改第 1 节第 1 到 4 条与开头总述。
2. 正文按票 18 到 29 改：删掉对第三方技能内容的转述，改为写明读哪一节或哪个文件、写前读、不抄写（票 25）；详细设计栏目读 `superpowers:brainstorming` 的 Written Design 原文，栏目名用英文原文，判据落点用三个原文坐标（票 24）；不适用层结论文档指向两份模板的「不适用模板」一节（票 20）；地图按 `mattpocock-skills:wayfinder` 的规则（票 22）；coding-workflow 不涉及术语表（票 21）。
3. 产物树按票 21、22、26 改：删掉 `.scratch/<effort>/glossary.md`；`map.md`、`issues/` 标「可能不存在」；`plan.md` 叫「阶段计划」；`stage-design-N.md`、`stage-plan-N.md` 标开发阶段。产物表按票 26 只改产出者与「可能不存在」说明，`plan.md` 行说明保留原文。
4. 两份模板分成「适用模板」与「不适用模板」两个并列小节，维度表只保留一处（票 20）；`architecture-design/SKILL.md`、`high-level-design/SKILL.md` 各加一句「宿主流程另有规定时按宿主流程」（票 18）。
5. 校验脚本按正文最终写法调整产物文件名必检列表（票 21）。阶段 16 不改 `evals/`、不跑测；评测改动留到阶段 16.2。
6. 版本号抬最后一位，两处一致。

**完成判据**

- 票 18 到 29 的改动逐项落在 `SKILL.md`、`references/plan.md`、两份模板、两份设计技能 `SKILL.md` 与校验脚本里。
- 调用顺序图与第 1 节节点说明一致；阶段 1、2 不再产出 `stages/stage-design-1.md`、`stages/stage-design-2.md` 与对应实施计划。
- `bash checks/verify.sh --changed` 通过。
- 版本号两处一致，且比本次改动前抬了最后一位。

## 阶段 16.2：阶段 16 改动的测评（测评）

> 结论来源：[票 19](./issues/19-eval-stage-output-and-execution.md)、[票 25](./issues/25-reference-must-read-source.md)。

**类型**：测评

**目的**

对阶段 16 的正文、模板、两份设计技能 `SKILL.md` 与校验改动做测评，确认模型按新流程行动，且引用第三方内容时确实读了来源、产出与来源一致。

**改哪些文件**

- `evals/coding-workflow-rules/` 下的测试设计文档、`eval.yaml`、`cases/`、`fixtures/`。
- 测评设计文档与跑测产出的目录按 `shared-skills:test-case-design` 的规则：用户指定，没给就先问，不猜默认路径。

**关键实现点**

1. 读 `shared-skills:test-case-design`，按其产出表出六份设计文档；用户点名时加实施方案规格说明。
2. 用 `/skill-upper` 落成评测配置并跑测。
3. 重点核对：阶段 1、2 不调用 brainstorming 与 writing-plans；不适用层写前读了模板的「不适用模板」一节；详细设计栏目读了 brainstorming 的 Written Design 且栏目名用英文原文；技能名与术语按票 29 统一，正文内所有技能名带命名空间、不出现「票」这一叫法；缺口回 wayfinder 由用户发起；两份设计技能有宿主流程覆盖句；产物表有测评设计文档说明（票 19）。
4. 跑测暴露的问题按归属改：正文问题改阶段 16 的文件并重跑；评测配置问题只改评测。

**完成判据**

- 阶段 16 未改的评测在本阶段补齐；受影响的既有用例通过，无回归。
- 新增或调整的用例覆盖票 18、20、24、25、28、29 的关键行为。
- 跑测记录与产物落在用户指定的测评目录；`bash checks/verify.sh --changed` 通过。

## 阶段 17：按票 30 把 coding-workflow 的 SKILL.md 重排为六节（开发）

> 结论来源：[票 30](./issues/30-plan-stage-type-separation.md)。

**类型**：开发

**目的**

把票 30 的定案落进 `coding-workflow` 技能正文：正文按适用范围、目的、总流程图、逐流程描述、各个阶段如何进行、产物六节重排；写计划只拆阶段、标类型、四项照填可粗；各类阶段的做法集中到「各个阶段如何进行」一节，按架构设计、高层设计、开发、测评、其它五段写。

阶段 1（架构设计）判不适用：本次只改技能正文的章节结构，不碰系统边界、模块划分、依赖方向、变化范围、技术与部署约束。阶段 2（高层设计）判不适用：不涉及跨组件、跨模块的数据流、通信协议、持久化与事务边界。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/skills/coding-workflow/references/plan.md`（只改第 25 行注释里的旧节号）
- `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（版本号抬最后一位）

**关键实现点**

1. 动手前先读票 30 的 Answer 与现有正文，把现有每条规则列出去处；重排后逐条核对，确认没有规则丢失。
2. 六节按票 30 写：适用范围只按工作类型划，不按改动对象划；目的写流程被跳过、技能没加载、产物落点不一致三件事；总流程图用原第 1 节的图；逐流程描述留 wayfinder、需求环节（含需求文档两态与退回）、写 `plan.md` 三条；产物沿用原产物树与产物表。
3. 写 `plan.md` 一条只做三件事：拆阶段、标类型、四项照填但可以粗；不出现任何一类阶段的做法，也不出现测评阶段的技能名与目录规则；末尾指向第 5 节。
4. 第 5 节五段按票 30 的 Answer 写：架构设计、高层设计、开发、测评、其它。原第 3 节整节拆入各段；需求文档两态并回需求环节；不适用层共同规则在架构、高层两段各写一遍；语言判据依据在架构、高层、开发三段各写一遍；「其它」直接执行，不先出设计文档或实施计划，无技术检查与状态字段。
5. 原第 1 节第 4 条整条移入开发段；第 1 节第 3 条只留拆阶段与写计划。
6. 阶段 17 不改 `evals/`、不跑测；旧节号引用核对与跑测放到阶段 17.2。
7. 版本号抬最后一位，两处一致。

**完成判据**

- 正文六节齐全，顺序与票 30 的 Answer 一致。
- 现有正文的每条规则在新结构中有位置，逐条核对表过一遍，没有丢失。
- `bash checks/verify.sh --changed` 通过。
- 版本号两处一致，且比本次改动前抬了最后一位。

## 阶段 17.2：阶段 17 改动的测评（测评）

> 结论来源：[票 30](./issues/30-plan-stage-type-separation.md)。

**类型**：测评

**目的**

基于阶段 17 重排后的六节正文，完整重写测评：按 `shared-skills:test-case-design` 的八步重新建模型、定覆盖项、导用例、编规程，六份测试设计文档重出；评测配置、用例与夹具按新正文重建，不是对旧用例打补丁。

**改哪些文件**

- `evals/coding-workflow-rules/test-case-design/` 下的六份测试设计文档；用户点名要实施方案规格说明时加第七份。
- `evals/coding-workflow-rules/eval.yaml`、`cases/`、`fixtures/`。
- 测评设计文档与跑测产出的目录按 `shared-skills:test-case-design` 的规则：用户指定，没给就先问，不猜默认路径。

**关键实现点**

1. 按 `shared-skills:test-case-design` 八步从第 0 步重新做：测试依据换成阶段 17 后的正文，风险信息向用户要，完成准则按技能默认口径定。
2. 六份测试设计文档重出：测试模型、测试用例、测试规程、测试数据、测试环境、决策依据。旧文档不拿来当底稿；旧文档里仍然成立的结论可以重新写进去，但要按新正文重新核对。
3. 覆盖项与用例按六节结构与五类阶段重新识别；「写计划不带测评技能名与做法」「各类阶段按对应段执行」「适用范围与目的」这些新结构带来的行为要有用例。
4. 评测配置、用例与夹具按新设计重建；旧用例不逐条改，能复用的按新设计重新落。
5. 用 `/skill-upper` 跑测：先单跑关键用例，再整批三遍验收。
6. 跑测暴露的问题按归属改：正文问题回阶段 17 的文件并重跑；评测配置问题只改评测。

**完成判据**

- 六份测试设计文档完整重出，`bash checks/verify.sh --changed` 的测试设计检查通过。
- 用例覆盖阶段 17 的六节结构与五类阶段；「写计划不带测评技能名与做法」有专门用例。
- 评测配置、用例与夹具按新设计重建，`skill-up validate` 通过。
- 整批三遍全 PASS；跑测记录与产物落在用户指定的测评目录。
- `bash checks/verify.sh --changed` 通过。

## 依赖关系

```text
阶段 1 ─┐
阶段 2 ─┤
阶段 3 ─┼─→ 各自独立，可并行 ─→ 阶段 7.1 ─→ 阶段 8.1 ─→ 阶段 9.1 ─→ 阶段 15 ─→ 阶段 15.2 ─→ 阶段 9.2 ─→ 阶段 12 ─→ 阶段 13 ─→ 阶段 14 ─→ 阶段 16 ─→ 阶段 16.2 ─→ 阶段 17 ─→ 阶段 17.2
阶段 4 ─┤
阶段 5 ─┤
阶段 6 ─┘
```

- 阶段 1 至 6 之间没有设计依赖：票已定完各自的职责边界、命名与文件组织，实施时不需要知道其他技能的结论。一个技能一个阶段是为了评审规模。
- 阶段 2 是改名加模板，不改动既有 `checklist.md` 的内容，与其他阶段无代码依赖。
- 阶段 7.1 依赖阶段 1 至 6 全部完成：规则要引用六门技能的名字与职责，不在中间状态改，避免规则指向半套技能。
- 阶段 8.1 依赖阶段 7.1：8.1 只重排存量编号，不改规则文件。
- 阶段 9.1 依赖阶段 8.1：阶段编号先定下来，技能正文里的类型与编号约定按定下的编号写。
- 阶段 15 依赖阶段 9.1：改的是阶段 9.1 建出的 `coding-workflow` 技能正文。
- 阶段 15.2 依赖阶段 15：测的是阶段 15 改动后的 `coding-workflow` 技能正文，判据改动与受影响用例的跑测按票 17 第 4 条在此处理。
- 阶段 9.2 依赖阶段 8.1、9.1、15、15.2 全部完成：按票 16，改动落完后统一测评；原阶段 7.2 第二批的跑测并入本阶段。
- 阶段 12 依赖阶段 7.1、8.1、9.1、9.2：验收要核对流程技能正文与六门技能一致，技能得先改完，测评也要先通过。
- 阶段 13 依赖阶段 12：安装要用阶段 12 抬好的版本号，推送的内容要包含全部改动；用户级副本在安装并新开会话后才更新。
- 阶段 14 依赖阶段 13：新版本装好后再删旧副本，避免删了旧规则、新版本还没装上的中间状态。
- 阶段 16 依赖阶段 14：旧规则副本清理完，再改技能正文；阶段 16 只改仓库文件，不再动用户级规则。
- 阶段 16.2 依赖阶段 16：测的是阶段 16 改后的正文、模板与校验脚本。
- 阶段 17 依赖阶段 16.2：阶段 16 的测评收尾后再改正文结构，避免测评对着改了一半的正文。
- 阶段 17.2 依赖阶段 17：测的是重排后的正文。

## 范围外

- 第三方技能：`mattpocock-skills`、`superpowers` 一律不改，按其原有约定调用。
- 四份自有文档的模板由对应技能提供，但文档本身（`requirements.md` 等）是流程产物，不在本次建技能时创建。
- `plan.md` 的格式排版留在票 08；类型取值与编号约定写进 `plugin/skills/coding-workflow/SKILL.md`。
- 试跑用临时需求，不动本仓库的真实需求与真实工程；试跑产物不提交。
