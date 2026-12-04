# 阶段计划：建出编码指导六门技能

## 目标

按 [票 01](./issues/01-confirmed-root-decisions.md) 至 [票 07](./issues/07-confirm-documents-and-statuses.md) 的定案，把这套编码指导技能建出来：两门需求技能、四门设计技能。

本计划只做执行，不改方案。方案有异议先改票，再改本计划。

## 前提

- 技能定位与语言范围：见 [票 01](./issues/01-confirmed-root-decisions.md)——知识提供者；先做 Erlang。
- 四门设计技能的职责与阶段文件分工：见 [票 02](./issues/02-confirm-skill-structure.md)、[票 03](./issues/03-split-skeleton-audit-doc.md)。
- `language-idioms` 的两层结构、三档判据、Erlang 参考 37 条：见 [票 04](./issues/04-language-idioms-scope.md)。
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
- 现状：`plugin/skills/requirement-clarification/` 已存在，含 `SKILL.md`、`references/checklist.md`（18 条非功能约束问题）、`README.md`。
- 每门技能自包含：改哪门就读它自己的 `SKILL.md`；同一目录下的 `README.md` 是写给人看的，技能运行时不会读它。

## 阶段 1：requirements-doc

> 结论来源：[票 05](./issues/05-requirement-gap.md)。

**目的**

提供 `requirements.md` 的模板，让需求环节的宿主按固定栏目整理纯需求文档。

**改哪些文件**

- 新增 `plugin/skills/requirements-doc/SKILL.md`
- 新增 `plugin/skills/requirements-doc/references/requirements-template.md`

**关键实现点**

1. `SKILL.md` 的 frontmatter description 只写何时使用。
2. 正文四部分：这门技能做什么、怎么用、模板路径、与其它技能的分界。
3. 模板八个栏目：`Status`、范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径；每栏写「这一栏写什么」，不写具体问题。
4. 分界写明：不提供问题清单、不发起提问、不判定需求是否完整、不写文件。

**完成判据**

- `bash checks/verify.sh requirements-doc` 通过。
- `SKILL.md` 里没有机械门禁、linter、严格模式或编译警告的内容。

## 阶段 2：nonfunctional-requirements

> 结论来源：[票 05](./issues/05-requirement-gap.md)。

**目的**

把 `requirement-clarification` 改名为 `nonfunctional-requirements`，并补上它自己那份文档的模板。

**改哪些文件**

- `plugin/skills/requirement-clarification/` 改名为 `plugin/skills/nonfunctional-requirements/`
- `plugin/skills/nonfunctional-requirements/SKILL.md`
- 新增 `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`
- `README.md` 技能表格里对应那一行

**关键实现点**

1. `SKILL.md` 的 name 字段改成 `nonfunctional-requirements`。
2. 既有 `references/checklist.md`（18 条）原样保留，模板与它并列。
3. 模板栏目与清单的五类对齐：数据规模、性能上限、并发与超时、资源边界、失败与重试；只写栏目名，不重复那 18 条问题。
4. `SKILL.md` 的「与其它技能的分界」补一句：文档模板由本技能提供，文档本身由宿主写。

**完成判据**

- `bash checks/verify.sh nonfunctional-requirements` 通过。
- `references/` 下 `checklist.md` 与模板并存，两份内容不重复。

## 阶段 3：architecture-design

> 结论来源：[票 02](./issues/02-confirm-skill-structure.md)、[票 03](./issues/03-split-skeleton-audit-doc.md)。

**目的**

提供架构层的判据与 `architecture-design.md` 的模板。

**改哪些文件**

- 新增 `plugin/skills/architecture-design/SKILL.md`
- 新增 `plugin/skills/architecture-design/references/architecture-design-template.md`

**关键实现点**

1. 职责范围：系统边界、模块责任划分、依赖方向、变化范围、技术与部署层面的重要约束；不描述按时间顺序的完整业务流程。
2. 模板按票 02 定的分工：全局架构设计的唯一真相，记录跨阶段约束。
3. 判据供设计阶段的 builder check 使用，条目可直接摘出。
4. `SKILL.md` 写明不发起对话、不接管流程、不写文件。

**完成判据**

- `bash checks/verify.sh architecture-design` 通过。
- 模板里的栏目与票 02 的全局设计文档分工一致。

## 阶段 4：high-level-design

> 结论来源：[票 02](./issues/02-confirm-skill-structure.md)、[票 03](./issues/03-split-skeleton-audit-doc.md)。

**目的**

提供高层判据与 `high-level-design.md` 的模板。

**改哪些文件**

- 新增 `plugin/skills/high-level-design/SKILL.md`
- 新增 `plugin/skills/high-level-design/references/high-level-design-template.md`

**关键实现点**

1. 职责范围：跨组件、跨模块的完整场景数据流，按时间顺序描述触发条件、参与组件、数据或消息流转顺序、每步输入输出、持久化与事务边界、成功/失败/超时的流转。
2. 模板按票 02 定的分工：全局高层设计的唯一真相，记录跨阶段数据约束。
3. 明确写出「场景中单个模块的内部处理逻辑归 `detailed-design`」，不重复完整场景。

**完成判据**

- `bash checks/verify.sh high-level-design` 通过。
- 模板里没有模块内部算法或状态转换的栏目。

## 阶段 5：detailed-design

> 结论来源：[票 02](./issues/02-confirm-skill-structure.md)、[票 03](./issues/03-split-skeleton-audit-doc.md)。

**目的**

提供详细层判据。

**改哪些文件**

- 新增 `plugin/skills/detailed-design/SKILL.md`
- 新增 `plugin/skills/detailed-design/references/`（按需放判据清单，不放固定模板）

**关键实现点**

1. 职责范围：场景中单个模块的内部处理逻辑，包括接口输入输出、数据结构、状态转换、算法与判断顺序、错误处理、可测试的行为边界。
2. 不提供固定模板——`stage-design-N.md` 由 `superpowers:brainstorming` 按当前功能切片编写。
3. 明确写出「不重新复制完整场景」，引用高层流程中的场景或步骤。

**完成判据**

- `bash checks/verify.sh detailed-design` 通过。
- `references/` 下没有固定模板文件。

## 阶段 6：language-idioms

> 结论来源：[票 04](./issues/04-language-idioms-scope.md)。

**目的**

提供目标语言的上下文：通用描述在 `SKILL.md`，Erlang 的 37 条在 `references/erlang.md`。

**改哪些文件**

- 新增 `plugin/skills/language-idioms/SKILL.md`
- 新增 `plugin/skills/language-idioms/references/erlang.md`

**关键实现点**

1. frontmatter description 只写何时使用；不含机械门禁、linter、严格模式、编译警告。
2. `SKILL.md` 正文四部分：这门技能做什么、三档判据的说明、怎么用（按需读 `references/<language>.md`）、与其它技能的分界。
3. `references/erlang.md` 文件头写明「按 OTP 29.0.5 核对」，带版本条件的条目保留版本条件。
4. 37 条按四组组织：第一档 A 会出错或丢数据 27 条、第一档 B 只是性能退化 5 条、第二档默认做法 3 条、第三档设计时考虑 2 条。
5. 每条写法：条目名 + 语言特性事实 + 判据 + 后果；只在能消除歧义时加最小代码示例。
6. 不带官方文档出处——核对记录留在票 04。

**完成判据**

- `bash checks/verify.sh language-idioms` 通过。
- 37 条齐全，条目数与票 04 的四组分布一致。

## 阶段 7：改 coding-workflow.md

> 结论来源：[票 09](./issues/09-coding-workflow-changes.md)。

**目的**

让常驻规则与六门技能一致。规则每会话注入，写的是「什么时候调哪门技能、产物放哪」；技能存在而规则不提，模型不会调用它们。

**改哪些文件**

- `plugin/rules/coding-workflow.md`
- `.claude/rules/coding-workflow.md`

**关键实现点**

1. 调用顺序图完整重画：wayfinder → 需求环节 → `plan.md` → 阶段 1 架构设计 → 阶段 2 高层设计 → 阶段 3..N 详细设计；每个设计阶段标注调用的技能与产物。
2. 产物目录树与产物表补四份文档：`requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md`。
3. 新增需求环节段：需求环节位置、宿主核对维度、读非功能清单只问缺项、两份文档、缺项不进设计、缺口回退规则。
4. 新增设计阶段技术检查：用 `superpowers:brainstorming` 自带的 builder check，四门技能的判据作为输入。
5. 新增文档状态与语言判据依据：需求文档 `needs-info` / `ready`；设计文档 `draft` / `frozen`；引用语言判据时写条目名作依据。
6. 两份副本同步改，`25-rules-sync.sh` 只校验不代改。

**完成判据**

- `bash checks/verify.sh rules` 通过。
- 两份副本内容一致。
- 规则里引用的六个技能名与 `plugin/skills/` 下的目录名逐字相同。

## 依赖关系

```text
阶段 1 ─┐
阶段 2 ─┤
阶段 3 ─┼─→ 各自独立，可并行 ─→ 阶段 7
阶段 4 ─┤
阶段 5 ─┤
阶段 6 ─┘
```

- 阶段 1 至 6 之间没有设计依赖：票已定完各自的职责边界、命名与文件组织，实施时不需要知道其他技能的结论。一个技能一个阶段是为了评审规模。
- 阶段 2 是改名加模板，不改动既有 `checklist.md` 的内容，与其他阶段无代码依赖。
- 阶段 7 依赖阶段 1 至 6 全部完成：规则要引用六门技能的名字与职责，不在中间状态改，避免规则指向半套技能。

## 范围外

- 第三方技能：`mattpocock-skills`、`superpowers` 一律不改，按其原有约定调用。
- 四份自有文档的模板由对应技能提供，但文档本身（`requirements.md` 等）是流程产物，不在本次建技能时创建。
- `plan.md` 的格式约定留在票 08，不写进 `coding-workflow.md`。
- 仓库 README 的技能表格在各阶段完成后统一补；版本号在全部阶段完成后抬一次中间那位。
