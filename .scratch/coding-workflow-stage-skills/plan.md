# coding-workflow-stage-skills 阶段计划

## 目标

在 `coding-workflow` 中统一落地「补充技能清单」规则：六类阶段（架构设计、高层设计、开发、`skill-judge`、测评、`其它`）开工前由模型从对方环境可用 skill 中提出候选技能清单建议（排除 `coding-workflow` 正文与 `references/` 提及的技能；仅阶段 1、2 判为不适用时不给建议），用户确认、可增删后作为「补充技能清单」写入 `plan.md` 该阶段小节新增的 `补充技能清单` 字段再开始本阶段工作；沿用项默认保留、只重点审新增，空建议写明理由直接开工；不限定阶段内调用时点与工具，不加额外核查或拦截措施。同时移除 `language-idioms` 在 `coding-workflow` 中的全部调用与「编码规范类技能优先顶替、`language-idioms` 保底」旧规则，语言判据统一取自本阶段补充技能清单里确认的编码规范类 skill（无则不指定外部来源），并同步清理相关设计技能、判据与 `criteria-checker` 提示词中的旧表述、更新 `GLOSSARY.md` 与插件版本号。需求依据见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`，已在需求环节经用户核对（需求环节提交 `26e62a6`）。
- `requirements.md`「改动项与改动边界」栏中 `skill-judge` 为「进行」、`测评` 为「不进行」：建一个 `skill-judge` 阶段排在全部开发阶段之后；不设测评阶段，不更新 `evals/`。
- 版本号现状：`origin/main` 已为 `1.46.20`（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 一致），本批修改 `plugin/` 原有内容，版本号抬最后一位至 `1.46.21`，两处保持一致。
- 工作区原有的 `.scratch/test-case-design-json-sources/` 与 `.scratch/test-design-redesign/` 未提交改动不属于本需求，本计划各阶段本地提交一律排除它们，也不推送到远端。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 2026-12-31 结论文档 [architecture-design.md](architecture-design.md) 按「不适用模板」写五项依据、`Status: frozen`，用户确认；提交 607db22。

**类型**：架构设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次只修改插件内现有技能包的规则文本、判据模板与 agent 提示词，并在 `GLOSSARY.md` 增改术语词条、抬版本号；不改变软件系统的系统边界、模块划分、依赖方向，不引入新的技术与部署约束，也不改变插件分发方式（`shared-skills` 插件仍原样拷贝 `plugin/` 分发）。`plan.md` 新增一个字段属于流程产物模板字段约定，不改变系统架构边界或模块依赖方向。

结果：用户确认不适用判断后，按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/coding-workflow-stage-skills/architecture-design.md` 结论文档，`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-stage-skills/architecture-design.md`（新建）。

**关键实现点**

写前读 `shared-skills:architecture-design` 模板的「不适用模板」一节，按模板写「本层不适用」与五项依据（系统边界、模块划分、依赖方向、变化范围、技术与部署约束）；本阶段不跑设计流程、不派 `criteria-checker` 或 builder check、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；按目标规则「阶段 1 不适用不给 skill 建议」，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`architecture-design.md` 按「不适用模板」写明五项不适用依据，不适用判断与依据经用户确认，`Status: frozen`。

### 阶段 2：高层设计（全局）（已完成）

> 2026-12-31 结论文档 [high-level-design.md](high-level-design.md) 按「不适用模板」写四项依据、`Status: frozen`，用户确认；提交 480f9d2。

**类型**：高层设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界变化；改动落点是技能文档内的流程规则条文、`plan.md` 模板字段与判据引用说明，属于单一开发阶段内的一次文档规则调整，无跨阶段场景步骤段需要高层总文档或子文档约束。

结果：用户确认不适用判断后，按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/coding-workflow-stage-skills/high-level-design.md` 结论文档（总文档，不建子文档），`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-stage-skills/high-level-design.md`（新建）；不建 `.scratch/coding-workflow-stage-skills/high-level-design/` 目录及任何子文档。

**关键实现点**

写前读 `shared-skills:high-level-design` 模板的「不适用模板」一节；本阶段不跑高层设计流程、不派 `criteria-checker`、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；按目标规则「阶段 2 不适用不给 skill 建议」，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`high-level-design.md` 按「不适用模板」写明不适用依据，不适用判断与依据经用户确认，`Status: frozen`；未建任何高层子文档。

### 阶段 3：开发（补充技能清单规则落地与 `language-idioms` 旧规则移除）（已完成）

> 2026-12-31 实施子阶段 3-1、3-2 完成；全阶段终审（3-1 + 3-2 全部交付改动）Critical 0 / Important 0 / Minor 1（`criteria.md` 第 7 行无来源豁免句已补全）；`bash checks/verify.sh` 全部通过；提交 557a24f。

**类型**：开发

**目的**

交付本需求唯一一个改动结果：在 `coding-workflow` 及配套设计技能、判据、提示词中统一落地「补充技能清单」机制并移除 `language-idioms` 调用与旧语言判据顶替规则，使阶段补充技能清单成为各阶段引入对方环境 skill（含语言判据所需的编码规范类 skill）的唯一入口。

该结果只设一个的原因：新清单规则与语言判据来源切换互为条件——若只加清单不删旧规则，就会出现用户已明确否定的「两套并存、旧规则绕开新清单」状态；若只删 `language-idioms` 而不同步接入新清单来源，判据 5/6/15 的语言判据来源就会悬空。两者强耦合于同一个接口（`plan.md` 阶段小节的 `补充技能清单` 字段与 `coding-workflow` 第 5 节总述段规则），不能单独拆开交付，留在一个开发阶段统一设计。

高层设计不适用，无场景步骤段编号；本开发阶段对应的需求改动范围是 `requirements.md`「改动项与改动边界」栏所列全部交付改动。下设两个串行实施子阶段：`3-1`（补充技能清单规则与 `plan.md` 字段模板，负责需求清单本体与 `plan.md` 字段相关条目）→ `3-2`（移除 `language-idioms` 调用与旧顶替规则并统一语言判据来源，负责旧规则清理、语言判据切换、`GLOSSARY.md` 与版本号条目）；实施子阶段 `3-1` 完成后执行 `3-2`。

**改哪些文件**

高层不适用，不建 `high-level-design/stage-3.md`（本项按写法说明注明）。预期交付文件如下（具体归到哪个实施子阶段，待本阶段划分实施子阶段后写入下属内层小节，内层「改哪些文件」只写各自实际交付文件与设计/实施计划产物）：

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/skills/coding-workflow/references/plan.md`
- `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`
- `plugin/agents/criteria-checker.md`
- `plugin/skills/architecture-design/SKILL.md`
- `plugin/skills/high-level-design/SKILL.md`
- `plugin/skills/detailed-design/SKILL.md`
- `plugin/skills/detailed-design/references/criteria.md`
- `plugin/skills/language-idioms/SKILL.md`
- `GLOSSARY.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`（仓库根下；与 `plugin.json` 版本号同步抬至 `1.46.21`）

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行。高层设计不适用（依阶段 2 已冻结不适用结论，不建高层子文档、不写「无需补写」子文档）。
- 实施子阶段划分（已按切分标准在首个实施子阶段发起 `superpowers:brainstorming` 前统一划分并补入下方内层小节，随首个实施子阶段设计提交用户批准时一并说明）：
  - 实施子阶段 `3-1`（补充技能清单规则与 `plan.md` 字段模板）：只改 `coding-workflow/SKILL.md` 的第 4 节「写 `plan.md`」字段规则段与第 5 节新增 `### 补充技能清单` 小节（位于 `### 各阶段通用规则` 之前），以及 `coding-workflow/references/plan.md`。先定死公共接口（字段名 `补充技能清单`、字段位置、三种取值、外层写内层共用的规则、总述小节标题 `### 补充技能清单` 与其全部规则条文）。
  - 实施子阶段 `3-2`（移除 `language-idioms` 调用与旧顶替规则并统一语言判据来源）：只改 `coding-workflow/SKILL.md` 的流程图三处语言判据括号、「六门」改「五门」句、通用规则第 5 条、开发第 1 条语言判据括号（以上位置与 `3-1` 改动位置不重叠），以及 `criteria-checker-dispatch.md`、`criteria-checker.md`、三个设计技能 `SKILL.md`、`detailed-design/references/criteria.md`、`language-idioms/SKILL.md`、`GLOSSARY.md` 与两个版本号文件；引用 `3-1` 已批准定稿的字段与小节位置。
  - 串行顺序：先执行 `3-1`，`3-1` 全部完成后再执行 `3-2`；`3-2` 只依赖已完成的 `3-1` 定稿，两者设计、实现与验证各自独立，内容各自内聚。实施子阶段不新建、不修改高层子文档。
- 核心实现要点（供各实施子阶段设计承接，完整口径以 `requirements.md` 为准）：
  - 补充技能清单主规则集中放在 `coding-workflow` 第 5 节 `## 5. 各个阶段如何进行` 标题下、`### 各阶段通用规则` 之前的总述段，明确适用于全部六类阶段（含 `skill-judge` 与「其它」），唯一例外是阶段 1、2 判为不适用时不给建议；不在 `skill-judge`、测评、「其它」小节加任何特殊补丁，也不放「各阶段通用规则」编号列表里以免撞上「不照各阶段通用规则执行」的排除句。
  - `plan.md` 顶层保持五栏目；第 4 节「写 `plan.md`」与 `references/plan.md` 骨架/写法说明增加 `补充技能清单` 字段（在类型 + 四项之后，与附列项同位置）：值为完整确认清单（`<skill 全名>：<一句用途或建议理由>`，沿用项注明沿用）、「无补充技能建议（理由：…）」或「阶段不适用，不列补充技能建议」；开发清单写在外层开发阶段小节，内层实施子阶段小节不重复写字段、沿用外层清单。
  - 规则语气只写「建议 → 用户确认（可增删、可手动加任意 skill、可指定沿用）→ 写入 `plan.md` 本阶段小节 → 开始本阶段」；候选池排除 `coding-workflow`（含 `references/`）提及的技能且只列已安装可用 skill；空建议写理由直接开工；不写死阶段内调用时点、次数，不写「通过 `Skill` 工具调用」，不在完成判据里加清单核查条款，不加 hook、脚本或 `criteria-checker` 核查任务。
  - 移除 `language-idioms` 调用与旧顶替规则：流程图删三处「按需读语言判据…」括号（可留一句总述指向第 5 节清单规则）；「六门编码指导技能」改「五门」并去掉 `language-idioms` 及保底尾句；通用规则第 5 条保留条号、改为「本阶段补充技能清单中确认的编码规范类 skill 作语言判据来源，无则不指定外部语言判据来源，引用格式 `<技能名> <条目名或小节名>`」一句（保证架构第 8 条、开发第 9 条、高层第 5 条的条号引用不变）；架构设计第 8 条、开发第 1 条中的旧「按需读语言判据（有编码规范类技能…）」括号同步改为引用第 5 条。
  - 清理 `criteria-checker-dispatch.md` 第 11 行（整条删除）与 `criteria-checker.md` 第 63、67 行（去 `language-idioms` 专名、保留通用外部规范条目表述）；三个设计技能分界段（含 `architecture-design` description）与 `detailed-design/references/criteria.md` 总则段去 `language-idioms` 与旧顶替表述、写「当前已选定的编码规范类技能（无则不指定外部来源）」且不写死 `plan.md` 路径，保留判据 5/6/15 主体要求与引用格式；`language-idioms/SKILL.md` 只删 description 与第 20 行的顶替/保底句。
  - `GLOSSARY.md` 新增「补充技能清单」词条（格式同现有词条，含 `_Avoid_`），更新「编码规范类技能」「语言判据」；`plugin.json` 与 `marketplace.json` 版本号同步改为 `1.46.21`。
  - 开发阶段不做测评：不改 `evals/` 下任何文件、不更新既有测评六份与 `eval.yaml` 配置、不跑测评用例；只做开发自带的文本核对验证（如 Grep 核对残留引用、核对条号引用一致、链接与 JSON 有效性检查、`bash checks/verify.sh` 或仓库适用的检查脚本按技能流程执行）。

**完成判据**

本阶段高层侧前置已满足（阶段 2 已按不适用规则完成且结论文档 `Status: frozen`）；下属全部实施子阶段完成（各实施子阶段详细设计已批准或按原文档位完成确认、实现与开发自带验证通过）且合起来覆盖本阶段全部需求改动范围（即覆盖 `requirements.md`「改动项与改动边界」所列全部交付文件改动）；`requirements.md`「怎么算做完」中属于开发交付的验收条件（清单规则统一生效、只写清单无多余约束、旧语言判据与顶替规则清除、语言判据来源统一、模板与字段自洽、术语与版本一致）全部满足。

#### 实施子阶段 3-1：补充技能清单规则与 `plan.md` 字段模板（已完成）

> 2026-12-31 设计 [stages/stage-design-3-1.md](stages/stage-design-3-1.md)（小改动档位，`criteria-checker` 核对通过并处理不符合项）与计划 [stages/stage-plan-3-1.md](stages/stage-plan-3-1.md) 经用户批准后执行，终审 Critical 0 / Important 0 / Minor 0；交付 `plugin/skills/coding-workflow/SKILL.md` 与 `plugin/skills/coding-workflow/references/plan.md`；提交 557a24f。

**类型**：开发

**目的**

落地补充技能清单的规则本体与 `plan.md` 字段约定（高层不适用，对应需求条目为 `requirements.md`「改动项与改动边界」中 `coding-workflow/SKILL.md` 的补充技能清单主规则与字段部分、`coding-workflow/references/plan.md` 项，以及清单内容、候选池、用户增删权限、提出时点与覆盖阶段、沿用、空建议、落盘位置与格式、阶段内使用方式、不加额外保证措施各需求项）。只写本实施子阶段增量，不处理 `language-idioms` 清理（归 `3-2`）。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`（仅：第 4 节「写 `plan.md`」中 `plan.md` 字段规则段；第 5 节在 `### 各阶段通用规则` 之前新增 `### 补充技能清单` 小节）
- `plugin/skills/coding-workflow/references/plan.md`
- `stages/stage-design-3-1.md`、`stages/stage-plan-3-1.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列，本实施子阶段为多文件流程规则修改，预期属写文档档位）

**关键实现点**

本实施子阶段需求范围即「目的」所列全部需求条目，与 `3-2` 合起来正好覆盖开发阶段 3 全部需求改动范围；高层不适用，不新建、不修改高层子文档，实施产物引用阶段 2 已冻结高层不适用结论（`high-level-design.md`）。写前读 `superpowers:brainstorming` 的 The Written Design 一节与 `shared-skills:detailed-design` 判据；按「各阶段通用规则」第 5 条现行规则判断是否需要语言判据（本实施子阶段只写中文流程规则文本，不涉及错误码、并发原语等代码语言判据，说明不需引用外部语言判据条目的理由即可）；写后按档位做技术检查（写文档档位派 `criteria-checker`，达 builder check 档位同消息并派 builder check）并交用户批准，随后 `superpowers:writing-plans` 写计划确认后执行。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`coding-workflow` 存在独立的 `### 补充技能清单` 小节（位于 `### 各阶段通用规则` 之前，覆盖六类阶段、仅阶段 1/2 不适用除外），第 4 节字段规则与 `references/plan.md` 骨架写法同步含 `补充技能清单` 且外层开发阶段写、内层实施子阶段共用外层清单的口径一致，未新增 hook、强制工具调用或完成判据核查条款；本实施子阶段内未改动 `3-2` 负责的段落与文件。

#### 实施子阶段 3-2：移除 `language-idioms` 调用与旧顶替规则并统一语言判据来源（已完成）

> 2026-12-31 设计 [stages/stage-design-3-2.md](stages/stage-design-3-2.md)（完整档位，builder check「nothing important left」、`criteria-checker`「判据核对通过」）与计划 [stages/stage-plan-3-2.md](stages/stage-plan-3-2.md) 经用户批准后执行；交付 11 个文件（`coding-workflow/SKILL.md`、`coding-workflow/references/criteria-checker-dispatch.md`、`criteria-checker.md`、`architecture-design/SKILL.md`、`high-level-design/SKILL.md`、`detailed-design/SKILL.md`、`detailed-design/references/criteria.md`、`language-idioms/SKILL.md`、`GLOSSARY.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）；与 3-1 合并全阶段终审 Critical 0 / Important 0 / Minor 1（已修）；提交 557a24f。

**类型**：开发

**目的**

引用已批准实施子阶段 `3-1` 的补充技能清单接口，移除 `coding-workflow` 对 `language-idioms` 的调用与全部旧语言判据顶替/保底规则，把语言判据来源统一为已选定的编码规范类 skill（在 `coding-workflow` 内为本阶段补充技能清单中确认者），同步清理配套文件、术语表与版本号（高层不适用，对应需求条目为 `requirements.md`「改动项与改动边界」中移除 `language-idioms` 调用与顶替规则、保留语言判据引用格式、`language-idioms` 技能包保留但去除顶替描述、术语表同步、版本号，以及各对应文件项）。全部需求范围与 `3-1` 合起来正好覆盖开发阶段 3 范围。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`（仅：第 3 节流程图三处语言判据括号；第 5 节开头「六门编码指导技能」段；通用规则第 5 条「语言判据依据」；开发第 1 条中的「按需读语言判据（有编码规范类技能…）」括号）
- `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`
- `plugin/agents/criteria-checker.md`
- `plugin/skills/architecture-design/SKILL.md`
- `plugin/skills/high-level-design/SKILL.md`
- `plugin/skills/detailed-design/SKILL.md`
- `plugin/skills/detailed-design/references/criteria.md`
- `plugin/skills/language-idioms/SKILL.md`
- `GLOSSARY.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `stages/stage-design-3-2.md`、`stages/stage-plan-3-2.md`（写文档档位填此两份产物；若按原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段需求范围即「目的」所列条目（与 `3-1` 合起来正好覆盖开发阶段 3 全部需求改动范围）；引用 `3-1` 已批准设计/实施定稿中的 `### 补充技能清单` 小节与 `补充技能清单` 字段定义（精确引用格式为「`<文档路径>` 的 `<小节标题 / 条目名>`」），不改 `3-1` 已落定的规则条文，不新建、不修改高层子文档。保持通用规则第 5 条条号不变，使架构设计第 8 条、开发第 9 条、高层设计第 5 条原引用无需改号；设计技能正文不写死 `plan.md` 路径。写后按档位做技术检查并交用户批准，再 `superpowers:writing-plans` 写计划确认后执行；只做开发自带文本验证（Grep 残留核对、JSON 与链接检查等），不改 `evals/`。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：旧 `language-idioms` 调用与顶替规则在清单所列全部位置移除干净（剩余 `language-idioms` 字样仅限技能包自身内部），语言判据来源统一指向已选定的编码规范类 skill（`coding-workflow` 内由通用规则第 5 条衔接本阶段补充技能清单），引用条号无错位，`GLOSSARY.md` 词条格式合规，两处版本号均为 `1.46.21`；`evals/` 未被改动。

### 阶段 4：skill-judge 审查与修复（已完成）

> 2026-12-31 同一个子代理首轮审出 10 条（中 2、低 8）并全部修复，复审判定六个目标没有问题、未引入新问题；`bash checks/verify.sh` 全部通过；提交 30e46a6。

**类型**：skill-judge

**目的**

对本次涉及的全部 skill-judge 目标按 `shared-skills:skill-judge` 判据审查并修到没有问题（一个阶段覆盖全部目标，不按目标拆阶段）。

**改哪些文件**

按子代理问题清单需要修复的目标文件：`plugin/skills/coding-workflow/`（影响模型使用的文件，排除 `README.md`）、`plugin/skills/architecture-design/`、`plugin/skills/high-level-design/`、`plugin/skills/detailed-design/`、`plugin/skills/language-idioms/`（仅本次改动落到的或按判据属于目标包的审查范围文件）与 `plugin/agents/criteria-checker.md`；不新建设计文档、实施计划或审查报告文件。

**关键实现点**

派单、复审与结束条件照 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 执行（到本阶段开始时读该文件与第 5 节 skill-judge 段）：用 `Agent` 工具派一个通用子代理负责全部目标，由其通过 Skill 工具加载 `shared-skills:skill-judge` 审各目标出问题清单（只审不改），主代理按清单修复后用 `SendMessage` 交同一个子代理复审，循环直到该子代理判定没有问题；本次新引入与原有旧问题不区分，全部修到没有问题，不交用户挑。本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段，不调用 `domain-modeling`、`brainstorming`、`writing-plans`、`detailed-design` 或 `criteria-checker`；问题清单只在对话里出，不落盘。

**完成判据**

同一个子代理复审判定全部目标没有问题；本阶段改动已随本阶段结束本地提交（仅本地提交，不推送）。

## 依赖关系

- 阶段 1（架构设计）与阶段 2（高层设计）为全局设计判断阶段：均判不适用，各自写结论文档并经用户确认冻结后，开发阶段（阶段 3）才开始本阶段高层处理与实施子阶段流程。
- 阶段 3 是唯一开发阶段，无开发阶段之间的外部依赖。
- `skill-judge` 阶段（阶段 4）依赖全部开发阶段（即阶段 3）完成；`测评` 为「不进行」，不设测评阶段，`skill-judge` 完成后直接进入交付（按需运行仓库推送前检查、按用户指示决定是否推送）。

## 范围外

- 测评与既有测评更新：不设测评阶段，不做测试设计、六份测评方案更新、落成与跑测；不修改 `evals/coding-workflow-rules/`（含 `eval.yaml`、`eval.local.yaml`、测试环境与测试模型文档）及 `evals/detailed-design/cases/` 中内嵌旧判据文字的 yaml。已知遗留影响：这些既有测评项仍绑旧 `language-idioms` 与判据 5/6/15 表述，本次之后若运行它们可能按旧口径判失败，由后续专项需求另行处理。
- `plugin/skills/language-idioms/` 目录、`references/erlang.md` 判据与 `evals/language-idioms/` 的删除：不在本次范围，技能包保留供单独调用。
- `shared-skills:skill-judge` 判据与 `skill-judge-dispatch.md` 派单复审机制、`criteria-checker` 核对机制主体的修改：不在本次范围。
- hook、脚本硬校验、强制 `Skill` 工具调用凭证检查、`criteria-checker` 对补充技能清单的调用核查：均不做。
- 推送到远端（`git push`）与创建 PR：本流程各阶段只做本地提交，何时推送由用户决定。
