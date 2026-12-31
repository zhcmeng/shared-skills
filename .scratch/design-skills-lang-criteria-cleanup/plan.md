# design-skills-lang-criteria-cleanup 阶段计划

## 目标

删除 `architecture-design`、`high-level-design`、`detailed-design` 三个设计技能 `SKILL.md` 中与主流程 `coding-workflow` 及 `detailed-design/references/criteria.md` 重复的语言判据描述（三个「与其它技能的分界」段的语言判据分句与 `architecture-design` description 的「不负责语言判据（归已选定的编码规范类技能）」），保持判据总则第 7 行、主流程规则、术语表与其余内容不变；按仓库规则把版本号从 `1.46.21` 抬到最后一位的 `1.46.22`。需求依据见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`，已在需求环节经用户核对；用户在需求环节选择 `skill-judge` 进行、测评不进行。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.21`（上一需求 `557a24f` 抬起，本地未推送）；本次改 `plugin/` 下原有技能内容，版本号抬最后一位至 `1.46.22`，两处保持一致。
- 工作区原有的 `.scratch/test-case-design-json-sources/` 与 `.scratch/test-design-redesign/` 未提交改动不属于本需求，本计划各阶段本地提交一律排除它们，也不推送到远端。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 2026-12-31 结论文档 [architecture-design.md](architecture-design.md) 按「不适用模板」写五项依据、`Status: frozen`，用户确认；随阶段 3 提交（913bc09）。

**类型**：架构设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次只删去三个设计技能 `SKILL.md` 中重复的语言判据描述，并抬插件版本号；不改变系统边界、模块划分、依赖方向，不引入新的技术与部署约束，也不改变插件分发方式（`shared-skills` 插件仍原样拷贝 `plugin/` 分发）。删除技能提示词里的分句不影响架构层要素。

结果：用户确认不适用判断后，按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/design-skills-lang-criteria-cleanup/architecture-design.md` 结论文档，`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/design-skills-lang-criteria-cleanup/architecture-design.md`（新建）。

**关键实现点**

写前读 `shared-skills:architecture-design` 模板的「不适用模板」一节，按模板写「本层不适用」与五项依据（系统边界、模块划分、依赖方向、变化范围、技术与部署约束）；本阶段不跑设计流程、不派 `criteria-checker` 或 builder check、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；按目标规则「阶段 1 不适用不给 skill 建议」，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`architecture-design.md` 按「不适用模板」写明五项不适用依据，不适用判断与依据经用户确认，`Status: frozen`。

### 阶段 2：高层设计（全局）（已完成）

> 2026-12-31 结论文档 [high-level-design.md](high-level-design.md) 按「不适用模板」写四项依据、`Status: frozen`，用户确认；随阶段 3 提交（913bc09）。

**类型**：高层设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界变化；改动落点是三个设计技能 `SKILL.md` 的提示词文本与版本号，属于单一开发阶段内的一次文档文本删除，无跨阶段场景步骤段需要高层总文档或子文档约束。

结果：用户确认不适用判断后，按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/design-skills-lang-criteria-cleanup/high-level-design.md` 结论文档（总文档，不建子文档），`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/design-skills-lang-criteria-cleanup/high-level-design.md`（新建）；不建 `.scratch/design-skills-lang-criteria-cleanup/high-level-design/` 目录及任何子文档。

**关键实现点**

写前读 `shared-skills:high-level-design` 模板的「不适用模板」一节；本阶段不跑高层设计流程、不派 `criteria-checker`、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；按目标规则「阶段 2 不适用不给 skill 建议」，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`high-level-design.md` 按「不适用模板」写明不适用依据，不适用判断与依据经用户确认，`Status: frozen`；未建任何高层子文档。

### 阶段 3：开发（删除三个设计技能重复的语言判据描述）（已完成）

> 2026-12-31 实施子阶段 3-1 按 `superpowers:brainstorming` 原文「整篇改动可一条消息展示」档位完成（用户同意后直接改，无设计文档与实施计划）；验证通过（三份 SKILL.md 无「语言判据」、判据总则与主流程无 diff、`bash checks/verify.sh` 全部通过、版本号 1.46.22 两处一致）；提交 913bc09。

**类型**：开发

**目的**

交付本需求唯一一个改动结果：删去 `architecture-design`、`high-level-design`、`detailed-design` 三个设计技能 `SKILL.md` 中重复的语言判据描述，保留 `detailed-design/references/criteria.md` 第 7 行与主流程规则不变，并抬版本号至 `1.46.22`。

高层设计不适用，无场景步骤段编号；本开发阶段对应的需求改动范围是 `requirements.md`「改动项与改动边界」栏所列交付改动。实施子阶段与串行顺序到阶段 3 开工时（高层不适用处理完成后、首个实施子阶段发起 `superpowers:brainstorming` 之前）按切分标准划分并补入内层小节。

**改哪些文件**

高层不适用，不建 `high-level-design/stage-3.md`（本项按写法说明注明）。预期交付文件：

- `plugin/skills/architecture-design/SKILL.md`
- `plugin/skills/high-level-design/SKILL.md`
- `plugin/skills/detailed-design/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行。高层设计不适用（依阶段 2 已冻结不适用结论，不建高层子文档、不写「无需补写」子文档）。
- 实施子阶段划分（已在阶段 3 开工时、发起 `superpowers:brainstorming` 前按切分标准划定并补入下方内层小节）：只有 1 个实施子阶段 `3-1`，对应本阶段唯一改动结果，单独串行执行。
- 核心实现要点（供实施子阶段设计承接，完整口径以 `requirements.md` 为准）：
  - `architecture-design/SKILL.md`：description 删去「，不负责语言判据（归已选定的编码规范类技能）」；第 42 行「与其它技能的分界」删去「语言判据归当前已选定的编码规范类技能（无已选定的编码规范类技能时不指定外部语言判据来源），用到条目时引用写 `<技能名> <条目名或小节名>`；」，其余分界项不动。
  - `high-level-design/SKILL.md` 第 42 行、`detailed-design/SKILL.md` 第 60 行：删去同一分句，其余不动。
  - `detailed-design/references/criteria.md` 第 7 行与判据 5、6、15 正文不改；`coding-workflow/SKILL.md`、`GLOSSARY.md`、`language-idioms/SKILL.md`、架构与高层的判据模板不改。
  - `plugin.json` 与 `marketplace.json` 版本号同步 `1.46.21` → `1.46.22`。
  - 不新增指路句或替代条款；只删不改其它文字。
  - 开发自带验证：`grep` 核对三份 SKILL.md 无「语言判据」、`detailed-design/references/criteria.md` 未变、`bash checks/verify.sh` 通过、两处版本号一致；不改 `evals/`。

**完成判据**

本阶段高层侧前置已满足（阶段 2 已按不适用规则完成且结论文档 `Status: frozen`）；下属全部实施子阶段完成（各实施子阶段设计已批准或按原文规模分档完成相应确认、实现与开发自带验证通过）且合起来覆盖本阶段全部需求改动范围（即 `requirements.md`「改动项与改动边界」所列全部交付文件改动）；`requirements.md`「怎么算做完」中属于开发交付的验收条件全部满足。

#### 实施子阶段 3-1：删除三个设计技能重复的语言判据描述并抬版本号（已完成）

> 2026-12-31 改动获用户同意（showed whole 档位，不写设计文档与实施计划），文本断言 RED→GREEN；交付 5 个文件（`architecture-design/SKILL.md`、`high-level-design/SKILL.md`、`detailed-design/SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）；提交 913bc09。

**类型**：开发

**目的**

删去 `architecture-design`、`high-level-design`、`detailed-design` 三个设计技能 `SKILL.md` 分界段中的语言判据分句与 `architecture-design` description 的「不负责语言判据（归已选定的编码规范类技能）」，并把版本号由 `1.46.21` 抬至 `1.46.22`（高层设计不适用，对应需求条目为 `requirements.md`「改动项与改动边界」中 `plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`、版本号文件四项）。

**改哪些文件**

- `plugin/skills/architecture-design/SKILL.md`
- `plugin/skills/high-level-design/SKILL.md`
- `plugin/skills/detailed-design/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

本实施子阶段范围即「目的」所列条目，与阶段 3 全部需求改动范围一致；高层不适用，不新建、不修改高层子文档，实施产物引用阶段 2 已冻结高层不适用结论（`high-level-design.md`）。只按 `requirements.md`「改动项与改动边界」列出的位置删除原句：`architecture-design/SKILL.md` 第 3 行 description 与第 42 行、`high-level-design/SKILL.md` 第 42 行、`detailed-design/SKILL.md` 第 60 行；不改 `detailed-design/references/criteria.md` 第 7 行与判据 5、6、15 正文，不改 `coding-workflow`、`GLOSSARY.md`、`language-idioms`、判据与模板；两处版本号同步 `1.46.21` → `1.46.22`；不新增指路句或替代条款。按 `superpowers:brainstorming` 原文规模分档（改动可在一条消息完整展示）走对应档位流程，并做开发自带文本验证（Grep 三份 SKILL.md 无「语言判据」、判据文件未变、`bash checks/verify.sh` 通过、两处版本号一致）。

**完成判据**

本实施子阶段按对应规模档位完成设计确认与实现，开发自带验证通过：三份设计技能 `SKILL.md` 无「语言判据」字样、分界段其余分句完整通顺；`detailed-design/references/criteria.md` 第 7 行与 15 条判据未变；`coding-workflow/SKILL.md`、`GLOSSARY.md`、`language-idioms/SKILL.md` 无改动；`plugin.json` 与 `marketplace.json` 版本号均为 `1.46.22`；`evals/` 未被改动。

### 阶段 4：skill-judge 审查与修复（已完成）

> 2026-12-31 同一个子代理审查 architecture-design、high-level-design、detailed-design 三个技能包，首轮均未发现问题（七个组全查、无坏链、无占位符）；无交付改动、无需修复与复审；本次记录随本条提交。

**类型**：skill-judge

**目的**

对本次改动涉及的全部 skill-judge 目标按 `shared-skills:skill-judge` 判据审查并修到没有问题（一个阶段覆盖全部目标，不按目标拆阶段）。

**改哪些文件**

按子代理问题清单需要修复的目标文件：`plugin/skills/architecture-design/`、`plugin/skills/high-level-design/`、`plugin/skills/detailed-design/`（三个技能包内影响模型使用的文件，排除各包 `README.md`）；不新建设计文档、实施计划或审查报告文件。

**关键实现点**

派单、复审与结束条件照 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 执行（到本阶段开始时读该文件与第 5 节 skill-judge 段）：用 `Agent` 工具派一个 `general-purpose` 子代理负责全部目标，由其通过 Skill 工具加载 `shared-skills:skill-judge` 审各目标出问题清单（只审不改），主代理按清单修复后用 `SendMessage` 交同一个子代理复审，循环直到该子代理判定没有问题；本次新引入与原有旧问题不区分，全部修到没有问题，不交用户挑。本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段，不调用 `mattpocock-skills:domain-modeling`、`superpowers:brainstorming`、`superpowers:writing-plans`、`shared-skills:detailed-design` 或 `criteria-checker`；问题清单只在对话里出，不落盘。

**完成判据**

同一个子代理复审判定全部目标没有问题；本阶段改动已随本阶段结束本地提交（仅本地提交，不推送）。

## 依赖关系

- 阶段 1（架构设计）与阶段 2（高层设计）为全局设计判断阶段：均判不适用，各自写结论文档并经用户确认冻结后，开发阶段（阶段 3）才开始本阶段高层处理与实施子阶段流程。
- 阶段 3 是唯一开发阶段，无开发阶段之间的外部依赖。
- `skill-judge` 阶段（阶段 4）依赖全部开发阶段（即阶段 3）完成；`测评` 为「不进行」，不设测评阶段，`skill-judge` 完成后直接进入交付（按需运行仓库推送前检查、按用户指示决定是否推送）。

## 范围外

- 测评：不设测评阶段，不做测试设计、更新、落成与跑测；不修改 `evals/` 下任何文件。
- 主流程 `coding-workflow` 语言判据规则、`detailed-design/references/criteria.md` 第 7 行与判据 5、6、15 正文、`GLOSSARY.md` 词条、`language-idioms` 技能、架构与高层设计的判据与模板：均不在本次范围。
- 删除后的替代条款（指路句、引用主流程的句子）：不做。
- 推送到远端（`git push`）与创建 PR：本流程各阶段只做本地提交，何时推送由用户决定。
