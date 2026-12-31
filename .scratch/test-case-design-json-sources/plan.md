# test-case-design-json-sources 阶段计划

## 目标

把 `plugin/skills/test-case-design/` 的测评方案产出从六份 Markdown 改为六个 JSON 源：六个 JSON 成为方案唯一本体（不产出 Markdown 视图）；机械能判定的检查全部收进唯一入口 `scripts/check_docs.py`（实现拆到同目录 `scripts/tcd/` 模块包）一次查完；语义复查改为全量审核 N+1（8 个判据组通用子代理 + 1 个整体审查子代理）与基于审核修改的复审循环，主控制核实后自己修，复审不设次数上限；并落实编号自管、审核运行材料与台账、`model: "sonnet"`、八步待办清单与第 7 步终检衔接、`GLOSSARY.md` 术语更新与插件版本号抬位。需求依据见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`，已在需求环节经用户核对（需求环节提交 `541be6e`）。
- `requirements.md`「改动项与改动边界」栏中 `skill-judge` 为「进行」、`测评` 为「不进行」：建一个 `skill-judge` 阶段排在全部开发阶段之后；不设测评阶段，不做测试设计、落成与跑测。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.22`；本批修改 `plugin/` 原有内容，版本号抬最后一位至 `1.46.23`，两处保持一致。
- 工作区未跟踪目录 `.scratch/test-design-redesign/` 不属于本需求，本计划各阶段本地提交一律排除；只本地提交，不推送到远端。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 2026-12-31 架构设计文档 [architecture-design.md](architecture-design.md)（适用：系统边界、13 个模块职责、依赖方向、变化场景、跨模块抽象、技术选型与部署形态、非功能约束应对、架构原则）经 `criteria-checker` 核对（2 条不符合项属实已改：`diff` 被依赖数 1→2、稳定模块变化点补 `diff` 一条）并经用户批准，`Status: frozen`；提交 fe36eb5。

**类型**：架构设计

**目的**

判断：适用（此判断与依据写于此，需用户确认）。

依据：本次新增 `scripts/tcd/` 模块包并把 `scripts/check_docs.py` 改为唯一入口，产生新的模块划分与依赖方向（入口 → 功能模块 → `loader`/`vocab`/`report`，功能模块互不导入）；技能包（提示词、判据文档、脚本）与使用方、git 仓库、产出目录六个 JSON、系统临时材料目录之间有明确的系统边界与交互内容，并涉及技术选型（Python 标准库、随插件分发）与变化场景（增删检查项、增删判据组、调整子命令），属架构层范围。

结果：按 `shared-skills:architecture-design` 的模板与判据写 `.scratch/test-case-design-json-sources/architecture-design.md`，`Status` 经 `draft` 到技术检查与用户批准后标 `frozen`。

**改哪些文件**

`.scratch/test-case-design-json-sources/architecture-design.md`（新建）。

**关键实现点**

- 写前读 `shared-skills:architecture-design` 的 `references/criteria.md` 与 `references/architecture-design-template.md`，逐条回答「要回答」并按「合格」自检（判据适用的写出正式表格；不存在的项写不适用并给理由）。
- 系统边界以交互方表与上下文图给出（使用方主模型会话/用户、git 仓库、产出目录六个 JSON、系统临时材料目录等）；模块清单与职责列技能文档包与脚本模块（`check_docs.py` 入口、`tcd` 的 `loader`/`vocab`/`report`/`checks/`/`numbering`/`prepare`/`review`/`diff`/`rereview`）；依赖方向按单向依赖与规则常量唯一取数 `vocab.py` 写；技术选型写 Python 标准库脚本、无第三方依赖、随插件分发在本机运行；变化场景表写增删机械检查项、增删判据组或改判据分节、增删子命令、改字段格式等；非功能约束整份不适用，写「本层不处理」。
- 按「各阶段通用规则」第 1 条派 `criteria-checker` 核对（判据文件 `plugin/skills/architecture-design/references/criteria.md`，依据文档 `requirements.md`、`nonfunctional-requirements.md`），处理不符合项后交用户批准；按第 4 条通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；按第 2 条写 `Status`（`draft` → `frozen`）。
- 阶段开工前按第 5 节「补充技能清单」提出候选技能清单建议交用户确认，确认后写入本小节 `补充技能清单` 字段再开始本阶段。

**完成判据**

`architecture-design.md` 按模板与 14 条判据写成，`criteria-checker` 核对的不符合项处理完并经用户批准，`Status: frozen`。

**补充技能清单**

无补充技能建议（理由：本阶段只按 shared-skills:architecture-design 的模板与判据写架构设计文档，所需技能已由 coding-workflow 流程指定，无其它已安装且相关的补充技能）

### 阶段 2：高层设计（全局）（已完成）

> 2026-12-31 结论文档 [high-level-design.md](high-level-design.md) 按「不适用模板」写四项依据（场景数据流、通信协议、持久化、事务边界均不适用）、`Status: frozen`，用户确认；提交 78df4ea。

**类型**：高层设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次没有跨组件、跨模块按时间顺序的场景步骤段需要高层总文档约束；改动落在技能提示词、判据与文档的字段口径（归详细设计的字段名、类型、数据结构）以及本地脚本模块内部的算法、判断顺序与错误处理；脚本模块之间只有函数调用，无网络通信协议，无数据库或持久化结构变化（六个 JSON 文件是产出文档的字段格式，已在需求与详细设计定义），无事务边界。场景数据流、通信协议、持久化、事务边界四项均不适用。

结果：用户确认不适用判断后，按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/test-case-design-json-sources/high-level-design.md` 结论文档（总文档，不建子文档），`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/test-case-design-json-sources/high-level-design.md`（新建）；不建 `.scratch/test-case-design-json-sources/high-level-design/` 目录及任何子文档。

**关键实现点**

写前读 `shared-skills:high-level-design` 模板的「不适用模板」一节，按模板写「本层不适用」与四项依据（场景数据流、通信协议、持久化、事务边界）；本阶段不跑高层设计流程、不派 `criteria-checker`、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；阶段 2 判为不适用，不列补充技能清单建议。

**完成判据**

`high-level-design.md` 按「不适用模板」写明四项不适用依据，不适用判断与依据经用户确认，`Status: frozen`；未建任何高层子文档。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 3：开发（六个 JSON 格式与技能参考文档口径落地）（已完成）

> 2026-12-31 阶段 3 三个实施子阶段全部完成并经技术检查、用户批准与终审：3-1 文档模板提交 `76c7be5..5175f55`（7 笔）；3-2 文档示例与流程提交 `6d35cad..738d96a`（6 笔，含终审修复）；3-3 覆盖率与完成准则及技术文件提交 `032aa42..1ba5689`（含 1 笔 `流程.md` 第一节注的 3-2 补丁与终审修复，终审由 opus 审、修复轮复审通过）。

**类型**：开发

**目的**

交付改动结果：把 `test-case-design` 的格式与技术参考文档按六个 JSON 口径改写落地——六个 JSON 字段 schema 与填写口径、示例、流程与技术文件说法、覆盖率与完成准则、编号配置文件，使技能文档不再以六份 Markdown 为产出、各模型与字段口径与 `requirements.md`「范围内」的格式条目一致。

高层设计不适用（依阶段 2 已冻结不适用结论），对应需求改动范围为 `requirements.md`「改动项与改动边界」中 `references/文档模板.md`、`references/文档示例.md`、`references/流程.md`、`references/覆盖率与完成准则.md`、`references/技术选型与组合.md` 与 `references/技术/*.md` 各项。实施子阶段划分待本阶段开工后按切分标准写入下方内层小节。

**改哪些文件**

- `plugin/skills/test-case-design/references/文档模板.md`
- `plugin/skills/test-case-design/references/文档示例.md`
- `plugin/skills/test-case-design/references/流程.md`
- `plugin/skills/test-case-design/references/覆盖率与完成准则.md`
- `plugin/skills/test-case-design/references/技术选型与组合.md`
- `plugin/skills/test-case-design/references/技术/*.md`（分类树方法、判定表测试、场景测试、状态转移测试、等价类划分、组合测试、边界值分析 7 份）

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行。高层设计不适用，不建高层子文档。
- 实施子阶段划分（已按切分标准在首个实施子阶段发起 `superpowers:brainstorming` 前统一划分并补入下方内层小节，随首个实施子阶段设计提交用户批准时一并说明）：
  - 实施子阶段 `3-1`（六个 JSON 字段 schema 与文档模板）：改 `references/文档模板.md`，先定死六个 JSON 的字段 schema、枚举与填写口径、`DEC.step` 归属与订正前缀、第 0 步运行环境口径。
  - 实施子阶段 `3-2`（文档示例与流程文档）：改 `references/文档示例.md` 与 `references/流程.md`，引用 `3-1` 已批准定稿的字段 schema。
  - 实施子阶段 `3-3`（覆盖率与完成准则及技术参考文档）：改 `references/覆盖率与完成准则.md`、`references/技术选型与组合.md` 与 `references/技术/*.md`，引用 `3-1` 已批准定稿的字段名。
  - 串行顺序：先执行 `3-1`，`3-1` 全部完成后再执行 `3-2`，`3-2` 完成后再执行 `3-3`；`3-2` 与 `3-3` 只依赖已完成的 `3-1` 定稿，各自设计、实现与验证独立，内容各自内聚。实施子阶段不新建、不修改高层子文档。
- 核心要点（完整口径以 `requirements.md` 为准）：
  - 六个 JSON 的确切文件名、通用特征、各对象字段白名单与枚举值域（`model_form` 七值、`strength`/`variant`、`executor` 裸三值、`change_scope`、`assertion_layer`、`risk_level`、`source`、`english_name`）、`strategy` 3 键与 `model_variant_of`、`risk_level` 只在三门有档位模型、覆盖率 100% 两层硬查；
  - 判定表 5 键与桩键完备、状态转移 `events`/`valid`/四档 `E`、等价类 1 类 1 TCOV 双射、场景双射与分类树最小化/最大化、组合结构与 `forbid`、边界值 `param`/`target_value`/点值生成与 `P`；
  - `procedures[]` 12 键（`pre_tp_refs`、`stop_and_teardown`、`goal`/`startup`）、`data_items[]` 5 键含 `body` 与内联检查口径、`DEC` 两数组/6 字段/连号/订正与撤销前缀；
  - `文档模板.md` 第九节 `DEC.step` 生产端归属规则（第 6 步复查触发的补用例/补覆盖项/判不可行统一记 `第 6 步`，具体选档与覆盖项取全的 `DEC` 归第 3 步）与订正前缀写法、第 0 步测试运行环境口径、第五节落成形态说明并进 `executor` 栏；
  - `流程.md` 改 JSON 键名与对应关系、去按落点分批、排序只按依赖与状态隔离、覆盖子集段按风险选档 + 该档 100% 覆盖、TD2 等价类示例 1 类 1 TCOV 双射；
  - `覆盖率与完成准则.md` 完成准则统一为所选档位全部可行覆盖项 100% 由脚本检测、`risk_level` 只驱动模型选档、保留 `C=N÷T`、各门 `T` 算式补齐；
  - `技术选型与组合.md` 与 `references/技术/*.md` 引用产出文件名/栏名处改 JSON 字段名，算例简表注明产出照 JSON schema；`文档示例.md` 以原型基线六份 JSON 为底改写为新格式示例。
- 本阶段不改 `review-criteria.md`（阶段 4）、`scripts/` 与 `numbering.json`（阶段 5）、`SKILL.md` 与异常处理（阶段 6）；只做开发自带验证（文本一致性核对、字段名与枚举自查等）。

**完成判据**

高层侧前置已满足（阶段 2 不适用结论文档 `Status: frozen`）；下属全部实施子阶段完成且合起来覆盖本阶段全部需求改动范围；`requirements.md`「怎么算做完」中字段与格式落实的文档侧验收条件满足。

**补充技能清单**

- mattpocock-skills:writing-for-agents：本阶段重写技能参考文档（文档模板、流程、覆盖率准则等），参照它写清给模型读的技能文档

#### 实施子阶段 3-1：六个 JSON 字段 schema 与文档模板

**类型**：开发

**目的**

落地六个 JSON 的字段模板与填写口径（`references/文档模板.md` 改写）：按 `requirements.md`「范围内」格式条目写六个文件名、通用特征、各对象字段白名单与枚举值域、`strategy` 3 键与 `model_variant_of`、`risk_level` 只在三门有档位模型、覆盖率 100% 两层硬查、判定表桩键完备、状态转移 `events`/`valid`/四档 `E`、等价类 1 类 1 TCOV 双射、场景与分类树、组合结构与 `forbid`、边界值 `param`/`target_value`/点值生成与 `P`、`procedures[]` 12 键（`pre_tp_refs`、`stop_and_teardown`、`goal`/`startup`）、`data_items[]` 5 键含 `body`、`DEC` 两数组/6 字段/连号/订正与撤销前缀、`DEC.step` 生产端归属规则、第 0 步测试运行环境口径、第五节落成形态并进 `executor` 栏。高层设计不适用，对应需求条目为 `requirements.md`「改动项与改动边界」中 `references/文档模板.md` 项。

**改哪些文件**

- `plugin/skills/test-case-design/references/文档模板.md`
- `stages/stage-design-3-1.md`、`stages/stage-plan-3-1.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段需求范围即「目的」所列条目（与 `3-2`、`3-3` 合起来正好覆盖开发阶段 3 全部需求改动范围）；高层设计不适用，不新建、不修改高层子文档。写前读 `superpowers:brainstorming` 的 The Written Design 一节与 `shared-skills:detailed-design` 判据；本阶段补充技能清单含 `mattpocock-skills:writing-for-agents`，写文档时参照它（写清给模型读的技能文档）；语言判据来源按通用规则第 5 条（清单中无编码规范类技能，不指定外部语言判据来源）；写后按档位做技术检查（写文档档位派 `criteria-checker`，达 builder check 档位同消息并派 builder check）并交用户批准，随后 `superpowers:writing-plans` 写计划确认后执行。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`文档模板.md` 的六个 JSON 字段 schema、白名单、枚举与填写口径与 `requirements.md` 格式条目一致，`DEC.step` 生产端归属与订正前后缀、第 0 步运行环境口径、第五节 `executor` 落成形态写清；本实施子阶段未改动 `3-2`、`3-3` 负责的文件。

#### 实施子阶段 3-2：文档示例与流程文档

**类型**：开发

**目的**

引用 `3-1` 已批准定稿的字段 schema，改 `references/文档示例.md` 为六个 JSON 新格式示例（以原型基线六份 JSON 为底），改 `references/流程.md` 的「栏/表/对应表/覆盖率自检表」等说法为 JSON 键名与对应关系、落点只标 `executor` 决定落成形态、排序只按依赖与状态隔离、覆盖子集段按风险选档 + 该档 100% 覆盖、TD2 等价类合并示例按 1 类 1 TCOV 双射重写。高层设计不适用，对应需求条目为 `references/文档示例.md` 与 `references/流程.md` 项。

**改哪些文件**

- `plugin/skills/test-case-design/references/文档示例.md`
- `plugin/skills/test-case-design/references/流程.md`
- `stages/stage-design-3-2.md`、`stages/stage-plan-3-2.md`（写文档档位填此两份产物；若属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段需求范围即「目的」所列条目；引用 `3-1` 已批准定稿的字段 schema（精确引用格式为「`<文档路径>` 的 `<小节标题 / 条目名>`」），不改 `3-1` 已落定的字段定义；高层设计不适用，不新建、不修改高层子文档。写前读 `superpowers:brainstorming` 与 `shared-skills:detailed-design` 判据，参照本阶段补充技能清单中的 `mattpocock-skills:writing-for-agents`；写后按档位做技术检查并交用户批准，再 `superpowers:writing-plans` 写计划确认后执行。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`文档示例.md` 与 `流程.md` 已按 `3-1` 字段 schema 与 `requirements.md` 对应条目改写，未残留旧「栏/表/覆盖率自检表」说法；本实施子阶段未改动 `3-1`、`3-3` 负责的文件。

#### 实施子阶段 3-3：覆盖率与完成准则及技术参考文档

**类型**：开发

**目的**

引用 `3-1` 已批准定稿的字段名，改 `references/覆盖率与完成准则.md`（完成准则为所选档位全部可行覆盖项 100% 由脚本检测、`risk_level` 只驱动模型选档、保留 `C=N÷T`、各门 `T` 算式补齐）、`references/技术选型与组合.md` 与 `references/技术/*.md`（引用产出文件名/栏名处改 JSON 字段名，算例简表注明产出照 JSON schema）。高层设计不适用，对应需求条目为 `references/覆盖率与完成准则.md`、`references/技术选型与组合.md` 与 `references/技术/*.md` 项。

**改哪些文件**

- `plugin/skills/test-case-design/references/覆盖率与完成准则.md`
- `plugin/skills/test-case-design/references/技术选型与组合.md`
- `plugin/skills/test-case-design/references/技术/*.md`（分类树方法、判定表测试、场景测试、状态转移测试、等价类划分、组合测试、边界值分析）
- `stages/stage-design-3-3.md`、`stages/stage-plan-3-3.md`（写文档档位填此两份产物；若属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段需求范围即「目的」所列条目；引用 `3-1` 已批准定稿的字段名（精确引用格式为「`<文档路径>` 的 `<小节标题 / 条目名>`」），不改 `3-1` 已落定的字段定义；高层设计不适用，不新建、不修改高层子文档。写前读 `superpowers:brainstorming` 与 `shared-skills:detailed-design` 判据，参照本阶段补充技能清单中的 `mattpocock-skills:writing-for-agents`；写后按档位做技术检查并交用户批准，再 `superpowers:writing-plans` 写计划确认后执行。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`覆盖率与完成准则.md` 完成准则与各门 `T` 算式按 `requirements.md` 改写，`技术选型与组合.md` 与技术文件引用字段名改为 JSON 字段名并与 `3-1` 一致；本实施子阶段未改动 `3-1`、`3-2` 负责的文件。

### 阶段 4：开发（语义判据文件重写）（已完成）

> 2026-12-31 阶段 4-1 完成并经技术检查、用户批准与终审：详细设计与实施计划提交 bfb7570；`review-criteria.md` 重写提交 42857b4，终审由 opus 判 Ready to merge Yes，3 条 Minor 修复提交 6a0cd63 后 scoped re-review 通过。

**类型**：开发

**目的**

交付改动结果：把 `references/review-criteria.md` 重写为纯语义判据文件——8 个判据组节 + 整体审查判据节 + 复审判据与报告格式节，判据编号统一用标准字符串（组 1～8 的有效编号、整体审查 `O.1`、复审跨条目口径冲突 `R.1-口径`），组 8 判据不审 `step` 归属与单调性；内容与 `requirements.md`「语义判据」「全量审核 N+1」「复审报告」各行一致。依赖阶段 3 已定稿的字段与格式口径。高层设计不适用。

**改哪些文件**

- `plugin/skills/test-case-design/references/review-criteria.md`

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行；高层设计不适用，不建高层子文档。
- 实施子阶段划分（已按切分标准在首个实施子阶段发起 `superpowers:brainstorming` 前统一划分并补入下方内层小节，随首个实施子阶段设计提交用户批准时一并说明）：本开发阶段只有一个改动结果、一份文件，划为 1 个实施子阶段 `4-1`（语义判据文件重写）：改 `references/review-criteria.md`；高层设计不适用，不新建、不修改高层子文档。
- 按固定标题分节（8 组各一节 + 整体审查节 + 复审判据与报告格式节），供脚本按组节整节抽取判据原文写进 `brief-1..8.md`；组 2 的共用豁免段内嵌组 2 节内；复审判据节写明复审子代理可读 1～8 组全部判据节。
- 各节内容按 `requirements.md`「全量审核 N+1」「语义判据」「复审报告」「复审」各行覆盖：报告不符合块固定标签、`## 已核对条目` 对账键、整体审查 `O.1` 只审三类、复审判据 `R.1-口径` 窄核对与报告四段顺序等；机械项不进入语义判据（语义子代理不查不报 `--rules` 已列项）。
- 写前读现有 `review-criteria.md` 与 `requirements.md` 相关条目；不写脚本（阶段 5）、不改格式文档（阶段 3）。
- 阶段开工前按第 5 节「补充技能清单」提出候选技能清单建议交用户确认（含沿用项）。

**完成判据**

高层侧前置已满足；下属全部实施子阶段完成且覆盖本阶段需求改动范围；`requirements.md`「怎么算做完」中语义审核体系的判据文件侧验收条件满足（分节结构、判据编号、`5.3`/`8.3` 留空不复用、组 2 内嵌段、`O.1` 与 `R.1-口径` 均在）。

**补充技能清单**

无补充技能建议（理由：用户取消全部候选）

#### 实施子阶段 4-1：语义判据文件重写

**类型**：开发

**目的**

把 `references/review-criteria.md` 重写为纯语义判据文件：8 个判据组节 + 整体审查判据节 + 复审判据与报告格式节，判据编号统一用标准字符串（组 1～8 的有效编号、`O.1`、`R.1-口径`），组 8 判据不审 `step` 归属与单调性，机械项不进入语义判据；内容与 `requirements.md`「语义判据」「全量审核 N+1」「复审报告」「复审」各行一致，供阶段 5 的 `prep-review`/`prep-rereview` 按固定标题分节整节抽取判据原文，并引用阶段 3 已批准定稿的字段与格式口径。高层设计不适用，对应需求条目为 `references/review-criteria.md` 项。

**改哪些文件**

- `plugin/skills/test-case-design/references/review-criteria.md`
- `stages/stage-design-4-1.md`、`stages/stage-plan-4-1.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段需求范围即「目的」所列条目；引用阶段 3 已批准定稿的字段与格式口径（精确引用格式为「`<文档路径>` 的 `<小节标题 / 条目名>`」），不改阶段 3 定稿文件；高层设计不适用，不新建、不修改高层子文档。写前读 `superpowers:brainstorming` 的 The Written Design 一节与 `shared-skills:detailed-design` 判据；本阶段补充技能清单为「无补充技能建议（理由：用户取消全部候选）」，语言判据来源按通用规则第 5 条不指定外部语言判据来源；写后按档位做技术检查并交用户批准，再 `superpowers:writing-plans` 写计划确认后执行。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`review-criteria.md` 按固定标题分节（8 组各一节 + 整体审查节 + 复审判据与报告格式节），判据编号与 `requirements.md`「语义判据」行逐一对应（`5.3`/`8.3` 留空不复用、组 2 内嵌共用豁免段、`O.1` 与 `R.1-口径` 均在），组 8 写明 `step` 只由脚本查格式、语义组不审归属与单调性，机械项不进入判据；本实施子阶段未改动阶段 3 负责的文件与 `review-criteria.md` 之外的文件。

### 阶段 5：开发（机械检查与审核辅助脚本重写）

**类型**：开发

**目的**

交付改动结果：重写 `scripts/check_docs.py` 为唯一入口并新建 `scripts/tcd/` 模块包，一次查完全部机械检查项，提供 `--rules`、`issue`、`overview`、`names`、`prep-review`、`reconcile`、`diff`、`aggregate-reports`、`prep-rereview` 全部子命令与退出码约定（0/1/2/3），规则常量唯一取数 `vocab.py`；删除 `scripts/review_prep.py`；精简 `numbering.json`；同步 `tests/test-case-design/` 中依赖旧 `.md` 检查的测试断言。依赖阶段 3 的字段与格式口径、阶段 4 的判据分节结构。高层设计不适用。

**改哪些文件**

- `plugin/skills/test-case-design/scripts/check_docs.py`（重写为唯一入口）
- `plugin/skills/test-case-design/scripts/tcd/`（新建模块包：`loader`、`vocab`、`report`、`checks/`、`numbering`、`prepare`、`review`、`diff`、`rereview`，模块名详细设计可调）
- `plugin/skills/test-case-design/scripts/review_prep.py`（删除）
- `plugin/skills/test-case-design/numbering.json`（精简）
- `tests/test-case-design/`（同步断言与用例，使 `checks/verify.d/90-test-case-design.sh` 跑的 `test_*.py` 通过）

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行；高层设计不适用，不建高层子文档。
- 按 `requirements.md`「机械检查脚本」「机械检查范围」「编号自管」「审核运行材料」「复审」「备料」各行实现：
  - 默认检查一次查完全部机械项并输出统一报告与退出码；`--rules` 从 `vocab.py` 打出全部规则与词表；`--legacy-keyword 词1 词2 …` 参数规则；`--json-report <文件>` 六要素；
  - 机械检查范围（基础项 + 结构与引用一致性 + 文本与词表类 + 引用豁免与订正链）全部并入并写进 `--rules`；
  - 子命令契约与退出码：`issue` 水位规则、`overview` 水位输出、`names` 输出数组、`prep-review` 共享文件与 `brief-1..8.md`（附件内嵌）、`reconcile` 完整字符串差集（退 0/1/2）、`diff` 结构化 JSON、`aggregate-reports` 表 A 与未结构化解析附注、`prep-rereview` 降级全量三触发器与 `S` 算法（退 0/2/3 + `reroute_to_full: true`）；所有子命令只读六个 JSON、不改产出目录、材料写 `--out`；
  - `tcd` 模块依赖单向（入口 → 功能模块 → `loader`/`vocab`/`report`），功能模块互不导入；规则常量唯一取数 `vocab.py`；
  - 只改脚本与测试；不改 `SKILL.md`、`review-criteria.md`、`文档模板.md` 等（如发现上游文档口径缺漏，按缺口回退流程回对应阶段，不自行在文档侧改）。
- 开发自带验证：运行 `tests/test-case-design/test_*.py`（或 `bash checks/verify.d/90-test-case-design.sh` 的测试部分）确认通过；按 `requirements.md` 与 `checks/verify.d/90-test-case-design.sh` 约束不在 `plugin/skills/test-case-design/` 下遗留测试材料。
- 阶段开工前按第 5 节「补充技能清单」提出候选技能清单建议交用户确认（含沿用项）。

**完成判据**

高层侧前置已满足；下属全部实施子阶段完成且覆盖本阶段需求改动范围；`requirements.md`「怎么算做完」中机械检查脚本与字段检查相关验收条件满足；`scripts/review_prep.py` 已删除；`tests/test-case-design/` 测试通过。

**补充技能清单**

无补充技能建议（理由：用户取消全部候选）

### 阶段 6：开发（技能主流程改写与发布收尾）

**类型**：开发

**目的**

交付改动结果：把 `SKILL.md` 按新体系改写（六个 JSON 产出、机械检查一次查完、编号自管、全量审核 N+1、复审循环、临时材料目录与 `ledger.md`、`model: "sonnet"`、八步待办清单与第 6/7 步终检衔接、`DEC.step` 生产端规则），同步 `references/异常处理.md`，精简 `README.md` 为一句话，并把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号抬至 `1.46.23`。依赖阶段 3、4、5 已定稿的格式文档、判据与脚本契约。高层设计不适用。

**改哪些文件**

- `plugin/skills/test-case-design/SKILL.md`
- `plugin/skills/test-case-design/references/异常处理.md`
- `plugin/skills/test-case-design/README.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行；高层设计不适用，不建高层子文档。
- `SKILL.md` 按 `requirements.md`「待办清单与终检」「复审循环」「复审报告」「审核运行材料」「模型参数」「审核模式」「全量审核 N+1」各行与阶段 3/4/5 定稿的文件名、字段名、子命令、判据编号重写；保留八步骨架名称（第 0 步定开工输入、第 1 步定技术方案、第 2 步 TD1 建测试模型、第 3 步 TD2 定测试覆盖项、第 4 步 TD3 导出测试用例、第 5 步 TD4 编测试规程、第 6 步自检与独立复查、第 7 步终检）与「手上已经有一组用例」入口单独清单；保留技能既有边界与适用说明。
- `references/异常处理.md` 第 6 步报错分流按新流程同步；`README.md` 按仓库全局规则只留一句话；两处版本号同为 `1.46.23`。
- 不改阶段 3～5 已定稿文件（发现缺口按缺口回退流程回对应阶段）。

**完成判据**

高层侧前置已满足；下属全部实施子阶段完成且覆盖本阶段需求改动范围；`requirements.md`「怎么算做完」中流程与台账、文件与版本相关验收条件满足，两处版本号一致且为 `1.46.23`。

**补充技能清单**

无补充技能建议（理由：用户取消全部候选）

### 阶段 7：skill-judge 审查与修复

**类型**：skill-judge

**目的**

对本次涉及的全部 skill-judge 目标按 `shared-skills:skill-judge` 判据审查并修到没有问题（一个阶段覆盖全部目标，不按目标拆阶段）。

**改哪些文件**

按子代理问题清单需要修复的目标文件：`plugin/skills/test-case-design/`（技能包内影响模型使用的文件：`SKILL.md`、`references/`、`scripts/`、`numbering.json`，只排除 `README.md`）；不新建设计文档、实施计划或审查报告文件。

**关键实现点**

派单、复审与结束条件照 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 执行（到本阶段开始时读该文件与 coding-workflow 第 5 节 skill-judge 段）：用 `Agent` 工具派一个通用子代理负责全部目标，由其通过 Skill 工具加载 `shared-skills:skill-judge` 审各目标出问题清单（只审不改），主代理按清单修复后用 `SendMessage` 交同一个子代理复审，循环直到该子代理判定没有问题；本次新引入与原有旧问题不区分，全部修到没有问题，不交用户挑。本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段，不调用 `domain-modeling`、`brainstorming`、`writing-plans`、`detailed-design` 或 `criteria-checker`；问题清单只在对话里出，不落盘。

**完成判据**

同一个子代理复审判定全部目标没有问题；本阶段改动已随本阶段结束本地提交（仅本地提交，不推送）。

**补充技能清单**

无补充技能建议（理由：用户取消全部候选）

## 依赖关系

- 阶段 1（架构设计）适用、阶段 2（高层设计）判不适用：阶段 1 冻结后阶段 2 写不适用结论文档并经用户确认冻结；两阶段完成后才进入阶段 3。
- 阶段 3 无开发阶段之间的外部依赖（依赖阶段 1、2 完成）。
- 阶段 4 依赖阶段 3（引用其已定稿的字段与格式口径）。
- 阶段 5 依赖阶段 3（字段与词表口径）与阶段 4（判据文件分节结构，供 `prep-review` 按组节抽取）。
- 阶段 6 依赖阶段 3、4、5（引用其定稿的格式文档、判据与脚本子命令契约）。
- `skill-judge` 阶段（阶段 7）依赖全部开发阶段（阶段 3、4、5、6）完成；`测评` 为「不进行」，不设测评阶段；`skill-judge` 完成后交付（按需运行仓库推送前检查，推送由用户决定）。

## 范围外

- 存量旧方案迁移：不做旧六份 Markdown 方案的迁移，不写 Markdown 转 JSON 转换脚本，不在旧 Markdown 方案上原地补改。
- `numbering-manager` 技能：不改它本身（编号自管收进 `test-case-design` 自己的脚本）。
- `criteria-checker` agent：不删除、不修改 `plugin/agents/criteria-checker.md`。
- 第三方与历史产物：不碰第三方插件源码、插件缓存目录、历史跑测产物 `evals/**/runs/`。
- 仓库外 `skill-upper`：本次不同步 `C:\Users\Administrator\.agents\skills\skill-upper\`（其写死六个 `.md` 文件名与 `DATA.body` 契约的同步留给用户后续决定）。
- Markdown 视图：不由脚本从 JSON 生成 Markdown 视图或六份 `.md` 交付物；产出目录只产出六个 JSON。
- 测评：不进行，不设测评阶段，不做测试设计、落成与跑测。
- 推送到远端（`git push`）与创建 PR：本流程各阶段只做本地提交，何时推送由用户决定。
