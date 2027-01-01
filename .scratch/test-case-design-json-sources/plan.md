# test-case-design-json-sources 阶段计划

## 目标

把 `plugin/skills/test-case-design/` 的测评方案产出从六份 Markdown 改为六个 JSON 源：六个 JSON 成为方案唯一本体（不产出 Markdown 视图）；机械能判定的检查全部收进唯一入口 `scripts/check_docs.py`（实现拆到同目录 `scripts/tcd/` 模块包）一次查完；语义复查改为全量审核 N+1（8 个判据组通用子代理 + 1 个整体审查子代理）与基于审核修改的复审循环，主控制核实后自己修，复审不设次数上限；并落实编号自管、审核运行材料与台账、`model: "sonnet"`、八步待办清单与第 7 步终检衔接、`GLOSSARY.md` 术语更新与插件版本号抬位。需求依据见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`，已在需求环节经用户核对（需求环节提交 `541be6e`）。
- `requirements.md`「改动项与改动边界」栏中 `skill-judge` 为「进行」、`测评` 为「不进行」：建一个 `skill-judge` 阶段排在全部开发阶段之后；不设测评阶段，不做测试设计、落成与跑测。
- 版本号：本批修改 `plugin/` 原有内容，版本号抬最后一位、两处保持一致（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`）。制定计划时两处均为 `1.46.22`（原记目标 `1.46.23`）；阶段 6 开工时核实分支基线已含 `1.46.26`、`main` 已到 `1.46.30`，写 `1.46.23` 会降版本，按 `requirements.md`「抬最后一位、两处一致」与仓库 `CLAUDE.md` 版本规则，目标改为 `1.46.31`（高于当前 `main` 的 `1.46.30`）；最终本地合并 `main` 后再复核一次，确保两处一致且高于合并前两边版本。进展补充：阶段 6-2 已将两处抬至 `1.46.31`（提交 `f6f5492`），其后 `main` 被另一会话推进至 `1.46.31`（提交 `a03e501`）；最终本地合并 `main` 前将两处一致抬至高于两边的新版本（计划 `1.46.32`，执行前再查 `main` 版本复核，若 `main` 更高则取两边较高者最后一位 + 1）。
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

> 2027-01-01 阶段 5 五个实施子阶段全部完成并经技术检查、用户批准与终审：机械检查唯一入口 `check_docs.py` 与 `tcd` 包全部子命令（`--rules`、`issue`、`overview`、`names`、`prep-review`、`reconcile`、`diff`、`aggregate-reports`、`prep-rereview`）就绪，`review_prep.py` 已删除，`numbering.json` 已精简，`tests/test-case-design/` 不再依赖旧 `.md` 检查，全量测试与 `90-test-case-design.sh` 通过。

**类型**：开发

**目的**

交付改动结果：重写 `scripts/check_docs.py` 为唯一入口并新建 `scripts/tcd/` 模块包，一次查完全部机械检查项，提供 `--rules`、`issue`、`overview`、`names`、`prep-review`、`reconcile`、`diff`、`aggregate-reports`、`prep-rereview` 全部子命令与退出码约定（0/1/2/3），规则常量唯一取数 `vocab.py`；删除 `scripts/review_prep.py`；精简 `numbering.json`；同步 `tests/test-case-design/` 中依赖旧 `.md` 检查的测试断言。依赖阶段 3 的字段与格式口径、阶段 4 的判据分节结构。高层设计不适用。本开发阶段划分为 5 个实施子阶段，按 5-1 → 5-2 → 5-3 → 5-4 → 5-5 顺序串行执行，见下文各实施子阶段小节。

**改哪些文件**

- `plugin/skills/test-case-design/scripts/check_docs.py`（重写为唯一入口）
- `plugin/skills/test-case-design/scripts/tcd/`（新建模块包：`loader`、`vocab`、`report`、`checks/`、`numbering`、`prepare`、`review`、`diff`、`rereview`，模块名详细设计可调）
- `plugin/skills/test-case-design/scripts/review_prep.py`（删除）
- `plugin/skills/test-case-design/numbering.json`（精简）
- `tests/test-case-design/`（同步断言与用例，使 `checks/verify.d/90-test-case-design.sh` 跑的 `test_*.py` 通过）

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行；高层设计不适用，不建高层子文档。
- 实施子阶段（按序串行）：5-1 基础模块、入口框架与编号自管子命令；5-2 默认机械检查：基础项、引用与文本词表类；5-3 默认机械检查：模型结构、覆盖率与跨项一致性；5-4 审核备料、对账与聚合；5-5 结构化差异、复审转派与收尾。每个实施子阶段各自的详细设计、实施计划与本子阶段改动文件见下方小节。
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

#### 实施子阶段 5-1：基础模块、入口框架与编号自管子命令

> 2026-12-31 实施子阶段 5-1 完成并经技术检查、用户批准与终审：详细设计与实施计划见 `stages/stage-design-5-1.md`、`stages/stage-plan-5-1.md`；代码提交 768c3a0（基础模块）、aafaecd（编号子命令）、dee1933（入口与测试），终审 opus 指出 1 项 Important（补回 `report.prefer_utf8` 编码职责）并清理 minor 提交 4677c1d，scoped re-review 发现 `procedures` 非 dict 项校验回归后修正提交 378f700；三份测试 14+14+8 项全过。

**类型**：开发

**目的**

交付脚本重写的基础层与编号自管能力：`scripts/tcd/` 的 `loader`、`vocab`、`report` 基础接口，`scripts/check_docs.py` 唯一入口的参数解析、子命令分派、用法与退出码映射骨架，以及 `issue`、`overview`、`names` 子命令和精简后的 `numbering.json`。覆盖 `requirements.md` 的「编号自管」全部行、脚本组织与退出码全局约定，以及 `architecture-design.md` 中脚本入口、`loader`、`vocab`、`report`、`numbering` 的职责与依赖方向。高层设计不适用，需求范围为脚本基础层与编号功能，不含默认机械检查规则与审核辅助材料。

**改哪些文件**

- `plugin/skills/test-case-design/scripts/check_docs.py`
- `plugin/skills/test-case-design/scripts/tcd/__init__.py`
- `plugin/skills/test-case-design/scripts/tcd/loader.py`
- `plugin/skills/test-case-design/scripts/tcd/vocab.py`
- `plugin/skills/test-case-design/scripts/tcd/report.py`
- `plugin/skills/test-case-design/scripts/tcd/numbering.py`
- `plugin/skills/test-case-design/numbering.json`
- `tests/test-case-design/`（本子阶段对应的基础层与编号测试，替换旧 `.md` 入口测试）
- `stages/stage-design-5-1.md`
- `stages/stage-plan-5-1.md`

**关键实现点**

- `loader` 读六个固定文件名 JSON、建立各顶层数组与 `DEC` 两数组的条目索引、提供字段路径定位与跨引用共用的数据访问能力；读入错误与缺失文件按退出码 2 报输入/环境错。
- `vocab` 集中定义规则编号、词表、枚举、阈值与前缀常量，本子阶段先落编号前缀、基础枚举与公共常量；后续子阶段只向它追加，机械检查与 `--rules` 最终同取一份。
- `report` 定义问题条目（文件、条目 id、字段路径、规则编号、等级 `err`/`warn`、消息）与文本/JSON 报告、`warn` 段、退出码映射。
- `check_docs.py` 只做参数解析、子命令分派、用法提示与退出码映射；所有子命令只读六个 JSON、不改产出目录。
- `numbering.json` 精简为只声明项目自定义额外编号前缀系列的新 schema，默认前缀与前缀规则内置；产出目录不强制放该文件。
- `issue <产出目录> <前缀> [--count <n>]` 按只读发号水位 `max(A, B) + 1` 打印建议号（A 为当前 JSON 的 id 与冗余编号引用字符串最大号，B 为 `Decision Basis.json` 全文含区间展开的最大号；都没有从 1 起；`DEC-` 取当前最大 DEC 号 + 1），不写文件、不回收空号；`overview` 打出各前缀与 `Decision Basis.json` 的 A/B 水位；`names` 按 `procedures[].executor` 输出 JSON 数组，每 TP 一项 `{tp_ref, executor, dir_name}`，`脚本` 给 `[]`，其余按 `ordered_tc_refs` 顺序给 `tp<号段>-<位次段>-TC-<用例号>-<english_name>`（宽度 `W = max(2, len(str(M)))`，TC 号不补零，english_name 原样，同一 TC 在多 TP 各算各名）。
- 本子阶段测试覆盖编号水位、`issue`/`overview`/`names` 输出与 `numbering.json` 新 schema；不全量重写后续子阶段才产生的测试。

**完成判据**

本实施子阶段详细设计已批准加实现与验证通过：`issue`、`overview`、`names` 按上述规则输出且退出码符合约定，`numbering.json` 已精简，入口分派与基础模块测试通过，且未改动 `SKILL.md`、`review-criteria.md`、`文档模板.md` 等非本子阶段文件。

#### 实施子阶段 5-2：默认机械检查：基础项、引用与文本词表类

> 2026-12-31 实施子阶段 5-2 完成并经技术检查、用户批准与终审：详细设计与实施计划见 `stages/stage-design-5-2.md`、`stages/stage-plan-5-2.md`；代码提交 2936b45（报告与词表常量）、046a61c（字段白名单与编号基础检查）、577596e（悬空引用与共享辅助）、1a7f788（决策依据与只增不改）、aa8c870（文本词表与字符；另 0ac685a 修复 B16 只剥中文句号）、b193b79（旧口径扫描、规则输出与命令层）、e254b60（入口接入与 `--rules`），终审 opus 结论可合并（0 Critical / 0 Important），minor 清理提交 8fa8e4f 并经定点复审全部处理；九份测试 14+14+8+15+8+10+12+12+14 项全过。

**类型**：开发

**目的**

交付默认机械检查的基础与文本类部分：字段白名单与必填/非空、枚举与值域、英文名形制与唯一性、重复定义、编号引用与悬空检查（含 `Decision Basis.json` 的 B5 豁免、B20 订正链末端过滤、`model_decisions` 只增不改）、文本与词表类检查、`--legacy-keyword`、`--json-report` 与 `--rules` 对应部分，并接入 `check_docs.py` 默认检查的统一报告与退出码。覆盖 `requirements.md`「机械检查脚本」「机械检查范围」中基础项、文本与词表类、引用豁免与订正链各行及 `--rules`/`--json-report`/`--legacy-keyword` 契约；供阶段 5-3 在其上补模型结构、覆盖率与跨项一致性检查。

**改哪些文件**

- `plugin/skills/test-case-design/scripts/check_docs.py`
- `plugin/skills/test-case-design/scripts/tcd/checks/`（`__init__.py` 与基础项、编号引用、文本词表、旧口径关键词扫描等子模块）
- `plugin/skills/test-case-design/scripts/tcd/vocab.py`
- `plugin/skills/test-case-design/scripts/tcd/loader.py`（如需补充引用解析、区间展开、订正链等跨模块数据访问）
- `plugin/skills/test-case-design/scripts/tcd/report.py`（如需补充报告格式）
- `tests/test-case-design/`（本子阶段对应测试）
- `stages/stage-design-5-2.md`
- `stages/stage-plan-5-2.md`

**关键实现点**

- 默认检查一次运行输出统一报告，报告写清哪个 JSON、条目编号/字段路径、规则编号、等级、问题与期望怎么改；`err` 计退出码 1，`warn` 只进提示段；用法/输入/环境错退 2；`--rules` 从 `vocab.py` 同源打出本子阶段规则与词表；`--json-report <文件>` 每条含文件、条目 id、字段路径、规则编号、等级、消息六项，stdout 仍输出人读报告。
- 基础项：顶层与各对象字段白名单、必填与非空、`english_name` 形制 `^[a-z][a-z0-9_]*$` 与唯一性、重复定义、枚举严格全等（`model_form`、`executor` 裸三值、`change_scope`、`assertion_layer`、`risk_level` 条件白名单、`variant`/`strength`、`source` 等）、非 BMP 与 U+FE0F 字符扫描、禁用词右列全表与泄露词（仅具体环境名对 `Decision Basis.json` 豁免）。
- 编号与引用：`TM`/`TCOV`/`TC`/`TP`/`DATA`/`ENV`/`DEC` id 形制、重复与空号容忍、`DEC` 跨两数组 1 起连号；`DEC` 栏位非空、`step` 全串 `^第 [0-6] 步$`、`alternatives` 空壳词与同 `decision` 相同、来源枚举与两数组归属；其余五份 JSON 的结构化引用与文本编号全量查悬空（区间展开与编号边界规则），`Decision Basis.json` 整份豁免 B5；B20「区间+共 N 条」与「顺序为：…」按订正链末端有效条目核对 `TP.ordered_tc_refs`（同一订正链函数供后续复用）；`model_decisions` 只增不改按 `id` 结构化深比较（`--base <FIX_BASE>`，基线读取/解析失败退 2，合法空树基线通过）。
- 文本与词表：模糊词只作用 `expected` 并先剥离成对同行字面量；固定转述词查 `input` 开头；`input` 占位词；`infeasible_reason` 空/非空统一函数、空壳词与借口词整串 `fullmatch`；`strategy.note` 纯技术名拼接空壳；`DATA.description` 空壳指代；`DATA.body` 整份内联检查（规范化后长度阈值 30）；禁用词/泄露词扫描规则。
- `--legacy-keyword 词1 词2 …`：一个选项后跟一个或多个空白分隔关键词直到下一个 `-` 开头选项或行尾，`-` 开头词、空串或纯空白词报用法错退 2，重复去重；传了才扫且只扫除 `Decision Basis.json` 外五份 JSON 的全部字符串值、不扫键名，区分大小写字面子串；命中按 `err` 计入退出码 1 并写文件、条目 id、字段路径、命中词与片段；`--rules` 写明参数、匹配口径与豁免。
- 本子阶段测试覆盖以上每类规则的命中与不误报、`--legacy-keyword` 参数边界、`--json-report` 六要素与 `--rules` 一致性；不触碰阶段 5-3 的结构与覆盖率规则。

**完成判据**

本实施子阶段详细设计已批准加实现与验证通过：默认检查可运行并输出统一报告与约定退出码，基础项、引用与文本词表类规则及 `--legacy-keyword`/`--json-report`/`--rules` 在本子阶段范围按 `requirements.md` 与票 03、04、08 定稿落实，对应测试通过，未改动非本子阶段文件。

#### 实施子阶段 5-3：默认机械检查：模型结构、覆盖率与跨项一致性

> 2026-12-31 实施子阶段 5-3 完成并经技术检查、用户批准与终审：详细设计与实施计划见 `stages/stage-design-5-3.md`、`stages/stage-plan-5-3.md`；代码提交 b78c152（规则常量、覆盖率报告与共享辅助）、e9b9316（按设计恢复 `N_SWITCH_RE` 与 `--rules` 展示）、5b0ce41（B30–B34 模型公共检查）、daa6b4f（B35–B37 状态转移与 N-switch）、aeaa7b1（B38–B40 判定表）、8b760cd（B41–B42 分类树与等价类）、028680b（B45–B47 组合）、902a7e9（B48–B49 边界值）、200ce34（B43–B44 场景与 B50–B52 覆盖率）、06c6b3f（B53–B58 与 W1）、d781618（接入编排与夹具适配）；终审 opus 结论「With fixes」（0 Critical / 1 Important：`model_scenario` 畸形 `element_ids` 守卫），终审修复提交 5536a32 并经定点复审全部 11 项 ADDRESSED、无新 Critical/Important；20 份测试 181 项全过（不含 5-5 重写的 `test_example.py`）。

**类型**：开发

**目的**

交付默认机械检查余下的全部结构与一致性部分：各 `model_form` 的结构与元素核对、`trace_refs` 与模型内部元素 id 存在性/唯一性、两两双射与期望键集、覆盖率两层 100% 硬查与 `T`/`N`/`C` 计算、判定表桩与规则值域、组合不可行与 `forbid`、边界值 `param` 与 `target_value` 点值全集、`pre_tc_refs`/`pre_tp_refs` 顺序与无环、`ordered_tc_refs` 与孤儿 TC、`executor`/`assertion_layer` 单向配对、`DATA`/`ENV` 未引用 `warn`、互斥挂载等，并补全 `--rules` 与默认报告汇总。覆盖 `requirements.md`「机械检查范围」结构与引用一致性行、覆盖率行与「机械检查脚本」中一次查完全部机械项的验收条件。

**改哪些文件**

- `plugin/skills/test-case-design/scripts/check_docs.py`
- `plugin/skills/test-case-design/scripts/tcd/checks/`（状态转移、判定表、等价类、分类树、组合、边界值、场景、覆盖率、跨项一致性等子模块）
- `plugin/skills/test-case-design/scripts/tcd/vocab.py`
- `plugin/skills/test-case-design/scripts/tcd/loader.py`（如需模型元素展开等共享访问）
- `plugin/skills/test-case-design/scripts/tcd/report.py`
- `tests/test-case-design/`（本子阶段对应测试）
- `stages/stage-design-5-3.md`
- `stages/stage-plan-5-3.md`

**关键实现点**

- 字段白名单、必填/类型/文本非空、固定枚举、条目 id 形制、重复定义、英文名形制与唯一、DEC 连号、文本与词表类及 B5/B20 已由 5-2 交付（规则 B1–B29，见 `stages/stage-design-5-2.md`）；本子阶段只核对取值、唯一性、结构、双射、覆盖率与跨项关系，不重定义白名单与枚举。
- 模型内部元素 id 唯一性与存在性：`transitions`/`rules`/`boundaries`/`scenarios`/`steps`/`actors`/`parameters` 在所属模型内唯一非空，`classes` 在等价类/边界值内唯一、分类树全树节点 id 唯一，`states`/`events`/`condition_stubs[].values`/`parameters[].values` 数组非空且内部不重复；`trace_refs` 每一项 `element_ids` 在自身 `tm_ref` 指向的模型内存在、一条 TCOV 不跨不同 `model_form`。
- 状态转移：`from`/`to` ∈ `states`、`event` ∈ `events`、`(states × events)` 格子完备；`全状态`/`0-switch`/`全转移`/`N-switch` 各档期望键集 `E`、`T` 与双射/合法序列核对，`N-switch` 在 `valid == true` 转换上 DFS 枚举 `N+1` 步有序 id 序列（超 10 万退 2），`element_ids` 内部重复仅 `N-switch` 豁免，`valid:false` 不作不可行。
- 判定表：`condition_stubs`/`action_stubs` 非空、桩键完备（缺/多键列桩 id，不自动补 `"-"`）、`conditions` 值域与 `merged_note` 条件非空、按可行性收紧的 `actions` 值域、按声明顺序元组查重、不可行通配覆盖可行规则、`R_ok` 与 TCOV 双射、不可行规则不被 `trace_refs` 指向、`T = len(R_ok)`。
- 等价类 1 类 1 TCOV 双射与 `T`；场景与 `scenarios[].id` 双射及 `step_ids`/`actor` 存在；分类树 `最小化` 叶双射、`最大化` 按顶层分类叶集笛卡尔积核对；组合结构前提（`parameters` 非空、参数名非空唯一不含 `=`、`values` 非空不重复、`成对` 参数数 `>=2`、`base_values` 键集）、单条 TCOV 形状、全部 TCOV 键集等于档位全集 `E`、撞 `forbid` 必标不可行、`T = |E| − 不可行 TCOV 条数`；边界值 `min <= max`/`step > 0`、`boundaries` 端点等式与重复、按 `二值`/`三值` 生成点值并按 `param` 分组去重得 `P`、`target_value ∈ points(B)`（含存在条件）、`(param, target_value)` 与 `P` 一一双射、`Decimal(str(x))` 精确比较、`T = |P| − 不可行 TCOV 条数`。
- 覆盖率两层：第①层不可行 TCOV `tc_refs == []`、每条可行 TCOV `tc_refs` 非空；第②层全部模型按 `model_variant_of(m)` 核对可行 TCOV 键集等于期望键集去不可行键集，`N` = 可行且 `tc_refs` 非空的 TCOV 行数、`T` 按各形态公式、`C = N÷T` 百分数一位小数半位取偶且整数不写 `.0`，结果只进脚本报告不写 JSON；`coverage_map` 与 `coverage_items` 一一对应、`tc_refs` 无悬空、每条 TC 至少出现在一行 `coverage_map.tc_refs`。
- 规程与跨项：`ordered_tc_refs` 非空无重复且无孤儿 TC、`pre_tp_refs` 存在/非自身/不重复/依赖图无环、`pre_tc_refs` 存在/无自引用/无环（含跨 TP 前置）与同 TP 先后位次及传递前序豁免、`executor == "脚本"` 时下属 TC 全为 `落在输出上`；`model_trace` 引用与每个 `TM` 至少被引用、`tm_refs` 数组内不重复；`coverage_map`/`data_refs`/`env_refs` 等引用存在；组合/分类树互斥挂载只对规定形态报；`DATA`/`ENV` 字段零引用只报 `warn` 且提示语为「`data_refs`/`env_refs` 字段未引用（文本是否提及见对照材料）」；`TCOV.technique`/`variant` 与模型 `model_form`/`model_variant_of(m)` 一致。
- 完成后 `--rules` 列出全部机械规则、词表与阈值（含 `20`、`0.25`、`30`、`10 万`），默认检查一次查完全部机械项；本子阶段测试覆盖全部模型形态正反例、两层覆盖率与退出码。

**完成判据**

本实施子阶段详细设计已批准加实现与验证通过：默认检查一次查完全部机械项并输出统一报告与退出码，`--rules` 完整列出全部机械规则与词表，结构与引用一致性及覆盖率两层规则按 `requirements.md` 与票 03、04、08 定稿落实，对应测试通过，未改动非本子阶段文件。

#### 实施子阶段 5-4：审核备料、对账与聚合

> 2026-12-31 实施子阶段 5-4 完成并经技术检查、用户批准与终审：详细设计与实施计划见 `stages/stage-design-5-4.md`、`stages/stage-plan-5-4.md`；代码提交 e389405（审核材料常量与用法/退出码）、9e07cc9（`prepare` 校验、共享材料与 brief 骨架）、564ac82（标题改引用 `vocab` 常量）、7a3be7c（高相关簇与组 1～3 附件）、e6fd62d（DEC 反向索引空标记改引用常量）、76e062e（组 4～6 附件）、c6c3a69（组 7～8 附件）、559f78f（`review` 对账、报告解析与表 A）、6dae2ee（入口三子命令解析、分派与临时机械报告）、4ef2d5e（对账状态改结构化结果并拒绝同行重复标签）、682b151（字面值顺序、空段标记、空白口径与附件修正）、898fe10（`--out` 缺值文案与未用导入清理）；终审 opus 结论「With fixes」（0 Critical / 1 Important：对账计数靠消息子串，已随修复波改为结构化状态），修复波经范围复审 18/18 项 ADDRESSED、无新 Critical/Important；`test_prepare.py` 40 项、`test_review.py` 17 项、`test_check_docs.py` 20 项、`test_checks_legacy.py` 15 项及 22 份非 `test_example.py` 测试全过。

**类型**：开发

**目的**

交付审核辅助的三个子命令：`prep-review` 生成共享对照文件、`warn.txt` 与 `brief-1..8.md` 及各组内嵌附件；`reconcile` 按完整字符串做应审清单差集对账；`aggregate-reports` 解析 8 份报告生成多组共指不符合聚合表及整体审查所需的总览表与高相关簇表材料。覆盖 `requirements.md`「备料」「审核运行材料」脚本侧与「全量审核 N+1」相关行以及票 08 第 3 节附件清单、3.1 子命令时序；为阶段 5-5 的复审材料提供共用事实与判据节抽取能力。

**改哪些文件**

- `plugin/skills/test-case-design/scripts/check_docs.py`
- `plugin/skills/test-case-design/scripts/tcd/prepare.py`
- `plugin/skills/test-case-design/scripts/tcd/review.py`
- `plugin/skills/test-case-design/scripts/tcd/vocab.py`
- `plugin/skills/test-case-design/scripts/tcd/loader.py`（如需共享引用提取、传递闭包、订正链末端等访问）
- `tests/test-case-design/`（本子阶段对应测试）
- `stages/stage-design-5-4.md`
- `stages/stage-plan-5-4.md`

**关键实现点**

- `prep-review <产出目录> --out <临时材料目录>` 可接收依据路径、可选源码路径、用户输入摘要与机械报告路径等参数（参数名详细设计定）：确认机械检查退 0（或读入已确认退 0 的机械报告抽 `warn` 段），不在未过时继续；只往 `--out` 写材料、不改产出目录；生成 `shared.md`（六个 JSON 与依据绝对路径、工具硬边界、`TC ↔ TCOV ↔ 模型元素` 展开与反向映射、TC 宿主 TP 列表含 `executor` 与位次、`common_preconditions` 原文与 `pre_tc_refs` 传递闭包摘要、跨条目全量一行总览表、高相关簇表）与 `warn.txt`。
- 从 `review-criteria.md` 按固定二级标题整节抽取组 1～8 判据原文写入 `brief-1.md` … `brief-8.md`，每份含本组 `reconcile` 应审键清单（组 1/2/4 全部 `TC-n`；组 3 全部 `TC-n` ∪ 全部 `TP-n`；组 5 全部 `TM-n` ∪ 全部 `TCOV-n`；组 6 全部可行 `(TC, TCOV)` 对键 `TC-<n>|TCOV-<m>`；组 7 全部 `TP-n` ∪ `TC-n` ∪ `DATA-n` ∪ `ENV-n`；组 8 全部 `DEC-n`）、各判据适用子清单、材料绝对路径清单与各组专属附件（附件直接内嵌进 brief，不另出附件文件）；附件按票 08 第 3.2/3.3 节全部清单生成，组 4 源码静态索引仅在给了源码路径时生成（不执行被测代码），组 7 含 `direct_successors`、TP 对矩阵（一方 `pre_tp_refs` 含另一方或双方 `pre_tp_refs` 有交集）、数据复位相邻对、文本与 refs 差集、ENV 清单与第 0 步 DEC，组 8 含订正链末端对照表与按条件提供的基线 diff；原 `prefilter` 候选扫描按组定向并入对应组附件（转述/指代候选只进组 3、字面值与源码索引只进组 4、前置文本提及候选只进组 7 等），脚本对附件一律不报错、不进退出码。
- 生成整体审查 brief `overall-brief.md`（含整体审查判据节与材料路径清单），或按详细设计把整体审查材料生成归入 `aggregate-reports`；保证 `shared.md` 的全量总览表与高相关簇表可作为整体审查输入路径提供。
- `reconcile` 读 brief 的应审键清单与对应报告 `## 已核对条目` 做完整字符串集合差集，支持空应审集合与组 6 `TC-<n>|TCOV-<m>` 对键；全部覆盖退 0，缺报告或差集非空退 1，用法/输入/环境错退 2；支持指定全量 brief 或复审 brief 的应审清单（复审由阶段 5-5 接入）。
- `aggregate-reports --out <临时材料目录>` 在 8 组全过 `reconcile` 后运行：解析 8 份报告固定不符合块（`判据`、`条目`、`覆盖项`、`字段`、`问题与依据`、`改法要点`、`关联条目`），生成 `table-a.md`（只列被 ≥2 个不同判据组判不符合的主条目编号，每行含涉及组与判据编号、各条问题与依据及改法要点原文，同条目同字段相邻排列，并附注「某组未报某条目 ≠ 该组主张其合格」）；解析失败或缺标准标签的条目附注单列并标「未结构化解析」，不静默丢发现。
- 本子阶段测试覆盖 `prep-review` 各 brief 的判据节抽取、应审键清单、附件关键内容与只读约束，`reconcile` 的 0/1/2 与空集合/组 6 对键，`aggregate-reports` 的表 A、聚合与未结构化解析附注。

**完成判据**

本实施子阶段详细设计已批准加实现与验证通过：`prep-review`、`reconcile`、`aggregate-reports` 按契约输出材料与退出码，所有输出只写 `--out` 指定目录、不改产出目录，对附件不报错，对应测试通过，未改动非本子阶段文件。

#### 实施子阶段 5-5：结构化差异、复审转派与收尾

> 2027-01-01 实施子阶段 5-5 完成并经技术检查、用户批准与终审：详细设计与实施计划见 `stages/stage-design-5-5.md`、`stages/stage-plan-5-5.md`；代码提交 959e6c3（复审常量与用法）、d8ee7a9（`diff` 快照与结构化比较）、667a6c6（`prep-rereview` 的 `S`、三触发器与 `diff.json`）、60805e1（判据说明、材料路径与差异表）、890676a（跨条目上下文表）、28ccfb3（改动锚点口径对照附表）、3074d44（`diff` 与 `prep-rereview` 入口分派）、b70dee7（删除 `review_prep.py`、重写 `test_example.py` 与模块测试）、d6b4287（清理终审与复审 minor）；终审 opus 结论 Ready to merge（0 Critical / 0 Important / 2 Minor），minor 清理后定点复审 12/12 ADDRESSED、无新增 Critical/Important；25 份 `test_*.py` 全过，`checks/verify.d/90-test-case-design.sh` 退 0。`loader.py` 未改（`diff.snapshot` 自带快照读取与 `Entry` 索引，无需改 `loader`）。

**类型**：开发

**目的**

交付 `diff` 结构化差异子命令、`prep-rereview` 复审范围 `S` 与降级全量三触发器及复审 brief，删除旧 `scripts/review_prep.py`，并同步 `tests/test-case-design/` 全部测试（含 `test_example.py`）使阶段 5 全量验证通过。覆盖 `requirements.md`「复审」全部行、「审核运行材料」复审轮追加文件与「机械检查脚本」`diff`/`prep-rereview` 子命令契约；收口阶段 5 的完成判据。

**改哪些文件**

- `plugin/skills/test-case-design/scripts/check_docs.py`
- `plugin/skills/test-case-design/scripts/tcd/diff.py`
- `plugin/skills/test-case-design/scripts/tcd/rereview.py`
- `plugin/skills/test-case-design/scripts/tcd/vocab.py`
- `plugin/skills/test-case-design/scripts/tcd/loader.py`（如需共享基线读取访问）
- `plugin/skills/test-case-design/scripts/review_prep.py`（删除）
- `tests/test-case-design/`（全部测试同步与旧 `.md` 断言清理，含 `test_example.py`）
- `stages/stage-design-5-5.md`
- `stages/stage-plan-5-5.md`

**关键实现点**

- `diff <产出目录> --base <提交> [--head <提交或工作区>] --out <文件>`：用 `git -C <产出目录> show <rev>:<六个 JSON 文件名>` 读取两版 JSON（文件不存在按空结构处理），`json.loads` 后按 `id`（`DEC` 合并两数组按 `id`）结构化深比较，输出各系列新增/删除 `id`、字段级前后值变化（有序数组如 `ordered_tc_refs` 按序列比）、`changed_fields`、`coverage_map` 按 `tcov` 比 `tc_refs` 的变化行与新旧 `tc_refs` 并集，写含 `base_rev` 与 `empty_tree` 标注的 JSON 文件；`base` 提交读取失败退 2，不得静默当空集；不使用旧 `review_prep.py` 的 `.md` 路径与行号归属逻辑。
- `prep-rereview <产出目录> --base <FIX_BASE> --out <临时材料目录>`：读取上轮不符合项文件与修复说明等输入（参数名详细设计定），按票 08 第 6.3 节先算 `S` 与三触发器：`common_preconditions` 变化、任一 `TM.model_form` 变化、`|S ∩ 全部 TC| > min(20, ceil(0.25 × N_TC))`；命中任一则不生成复审 brief，输出 `reroute_to_full: true` 与全部命中原因并退约定码 3；未命中则生成 `rereview-brief.md`（含 1～8 组判据读取说明、`S` 纯列表、`changed_fields` 差异表、跨条目上下文表、改动锚点口径对照附表，附表旧 TC 不进 `S`、不进 `已核对条目`）与复审专用对账清单（只含 `S`，不复用全量 brief 应审清单），退 0；输入/环境/用法错退 2；`S` 按 `changed_ids`、`cov_changed_tcs`、`Imp` 一源扇出（同 TP 后继、`pre_tc_refs` 反向闭包、`DATA`/`ENV`/`pre_tp_refs` 等）、一跳紧邻与 `DEC` 订正链相邻算法并与当前存在编号求交，常数 `20`、`0.25` 在 `--rules`/帮助公示。
- 删除 `scripts/review_prep.py`；全量同步 `tests/test-case-design/`：替换旧 Markdown 检查断言，覆盖新增模块与子命令，重写 `test_example.py` 以按六个 JSON 节校验 `文档示例.md` 与 `numbering.json`，最终运行 `tests/test-case-design/test_*.py` 与 `checks/verify.d/90-test-case-design.sh` 的测试部分通过；不留测试材料在 `plugin/skills/test-case-design/` 下。
- 如发现旧测试/示例与阶段 3 已定稿 `文档示例.md` 或 `review-criteria.md` 冲突，属上游文档缺口按缺口回退流程处理，不自行改 `SKILL.md`、`review-criteria.md`、`文档模板.md` 等非本阶段文件。

**完成判据**

本实施子阶段详细设计已批准加实现与验证通过：`diff` 与 `prep-rereview` 按契约输出结构化结果、`S`、复审 brief 与退出码 0/2/3，`scripts/review_prep.py` 已删除，`tests/test-case-design/` 全部测试通过且不再依赖旧 `.md` 检查，阶段 5 完成判据满足。

### 阶段 6：开发（技能主流程改写与发布收尾）（已完成）

**类型**：开发

**目的**

交付改动结果：把 `SKILL.md` 按新体系改写（六个 JSON 产出、机械检查一次查完、编号自管、全量审核 N+1、复审循环、临时材料目录与 `ledger.md`、`model: "sonnet"`、八步待办清单与第 6/7 步终检衔接、`DEC.step` 生产端规则），同步 `references/异常处理.md`，精简 `README.md` 为一句话，并把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号抬最后一位（当前目标 `1.46.31`，合并 `main` 后复核高于两边且一致）。依赖阶段 3、4、5 已定稿的格式文档、判据与脚本契约。高层设计不适用。

**改哪些文件**

- `plugin/skills/test-case-design/SKILL.md`
- `plugin/skills/test-case-design/references/异常处理.md`
- `plugin/skills/test-case-design/README.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- 高层设计不适用，不列高层子文档；各实施子阶段实际改动文件见下属小节。

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行；高层设计不适用，不建高层子文档。
- 需求改动范围：`requirements.md` 的「产出本体」产出文件规则、「编号自管」、「机械检查脚本」子命令与退出码调用契约、「审核模式」、「全量审核 N+1」、「备料」、「复审」、「复审循环」、「复审报告」、「审核运行材料」、「模型参数」、「待办清单与终检」各行，以及「改动项与改动边界」中 `SKILL.md`、`references/异常处理.md`、`README.md` 与版本号四行。实施子阶段清单（串行 `6-1` → `6-2`）：
  - `6-1`：改写 `SKILL.md` 主流程并同步 `references/异常处理.md` 第 6 步报错分流；
  - `6-2`：核对 `README.md` 为一句话并按需精简，把两处版本号一致抬至 `1.46.31`（合并 `main` 前再复核）。
- `SKILL.md` 按 `requirements.md`「待办清单与终检」「复审循环」「复审报告」「审核运行材料」「模型参数」「审核模式」「全量审核 N+1」各行与阶段 3/4/5 定稿的文件名、字段名、子命令、判据编号重写；保留八步骨架名称（第 0 步定开工输入、第 1 步定技术方案、第 2 步 TD1 建测试模型、第 3 步 TD2 定测试覆盖项、第 4 步 TD3 导出测试用例、第 5 步 TD4 编测试规程、第 6 步自检与独立复查、第 7 步终检）与「手上已经有一组用例」入口单独清单；保留技能既有边界与适用说明。
- `SKILL.md` 写 `english_name` 时同时写明形制 `^[a-z][a-z0-9_]*$` 与同类内唯一（对齐机械检查 B7 与 `requirements.md`「机械检查范围」基础项），不改阶段 3 已定稿的 `文档模板.md`。
- `references/异常处理.md` 第 6 步报错分流按新流程同步；`README.md` 按仓库全局规则只留一句话；两处版本号一致抬最后一位（当前目标 `1.46.31`）。
- 不改阶段 3～5 已定稿文件（发现缺口按缺口回退流程回对应阶段）。

**完成判据**

高层侧前置已满足（高层设计不适用已确认）；下属全部实施子阶段完成且覆盖本阶段需求改动范围；`requirements.md`「怎么算做完」中流程与台账、文件与版本相关验收条件满足，两处版本号一致且抬最后一位（阶段内目标 `1.46.31`，合并 `main` 后高于合并前两边版本）。

**补充技能清单**

无补充技能建议（理由：用户取消全部候选）

#### 实施子阶段 6-1：技能主流程改写与异常处理同步

> 2027-01-01 实施子阶段 6-1 完成并经技术检查、用户批准与终审：详细设计与实施计划见 `stages/stage-design-6-1.md`、`stages/stage-plan-6-1.md`；提交 `62719e7`（`references/异常处理.md` 同步第 6 步报错分流，16 行情形分流表）、`930e027`（`SKILL.md` 整份重写为六个 JSON、机械检查一次查完、编号自管、全量审核 N+1 与复审循环，14 个 H2 骨架，651 行）、`f14287c`（终审后唯一修复波，仅改 `SKILL.md` 24 处行内替换，行数仍 651）。任务审查两份均 Spec ✅ / Approved；整体终审（`opus`，范围 `1b788fc..930e027`）结论 With fixes（0 Critical、2 Important `I-1`/`I-2`、7 新 Minor `F-m1`～`F-m7`，3 条 deferred Minor `M2-1`～`M2-3` 全有效），修复波定点复审 12 组 findings 全部 ADDRESSED、无新增 Critical/Important 破坏、范围外观察无、deferred minor 清零（用户规则「执行完计划后修掉剩余 minor」已执行）。关键 Ruling（原 SDD 台账已随收尾清理，在此留存）：① 开发提交按规则带 `--no-verify`、提交前已手动跑验证（原 GREEN 脚本、`--rules` 退 0、`70-version`/`75-include`/`90-test-case-design` 三模块全部通过），成品给使用者的普通提交规则仍不加 `--no-verify`；② 任务审查 Minor 按 `fix-loop.md` 先记 deferred、再与终审 findings 合并进唯一一个修复子代理统一修；③ 终审审查包基线取 `1b788fc`（6-1 起点）而非 `merge-base main HEAD`，避免混入阶段 1～5 已定稿改动；④ `I-1`（恢复续派复审时台账 `FIX_BASE` 保持本轮首次派出已滚到的 `HEAD`、不改回 `diff.json.base_rev`）与 `I-2`（在台账 11 个编号字段之外加一行不编号「备料参数附记」记 `--basis`/`--src`/`--user-summary`/`--legacy-keyword`，恢复时结合 brief/`shared.md` 材料路径节交叉核对补齐）在成品 `SKILL.md` 消歧、不回改已批准 Spec（七项判据公开接口/模块边界/依赖方向/跨组件数据流/通信协议/数据库结构/状态转换均未变；Spec 3.9 恢复续派旧句与台账字段说明以成品 `SKILL.md` 及本记录为准）；⑤ 终审修复严格用 Edit 逐对替换，不用脚本写文件。提交均本地、无 AI 署名、未 push。

**类型**：开发

**目的**

交付改写后的 `plugin/skills/test-case-design/SKILL.md` 与同步后的 `plugin/skills/test-case-design/references/异常处理.md`：主流程以六个 JSON 为本体、用 `check_docs.py` 做机械检查与编号自管（`issue`/`overview`/`names`）、第 6 步改为全量审核 N+1 与基于上轮不符合项的复审循环（含降级全量、`reconcile` 对账、`ledger.md` 台账、临时材料目录与清理恢复规则、不设次数上限、`model: "sonnet"`），`异常处理.md` 承接新第 6 步的报错分流。覆盖 `requirements.md` 中「产出本体」（产出目录与文件名规则）、「编号自管」、「机械检查脚本」子命令契约与退出码、「审核模式」、「全量审核 N+1」、「备料」、「复审」、「复审循环」、「复审报告」、「审核运行材料」、「模型参数」、「待办清单与终检」各行，以及「输入与取值范围」「正常结果」「异常结果」「怎么算做完」中对应行；引用 `architecture-design.md` 的「模块清单与职责」中技能主流程职责与「架构原则与跨阶段约束」。高层设计不适用，不新建、不修改高层子文档。范围不含 `README.md` 与两处版本号文件。

**改哪些文件**

- `plugin/skills/test-case-design/SKILL.md`
- `plugin/skills/test-case-design/references/异常处理.md`
- `stages/stage-design-6-1.md`（若按 `superpowers:brainstorming` 规模分档属写设计文档档位）
- `stages/stage-plan-6-1.md`（若按分档写实施计划）

**关键实现点**

- 保留 frontmatter `name` 与现行 `description`、八步骨架名称与顺序、「手上已经有一组用例、不是从零设计时」入口（单独成待办清单，不套八步；其产出与审核口径同样落到六个 JSON 与新第 6 步）、「管到哪为止」「方法上的几处边界」「必须照写的几个词」「六份里不许出现的东西」等技能既有边界与适用说明（其中指向 `.md` 文件名、栏名、`numbering-manager` 与旧脚本处改为六个 JSON 字段与 `check_docs.py`）。
- 主流程表、各步完成标准（对应 JSON 已写入产出目录）、第 0～5 步落点（JSON 文件与字段）、`DEC` 两数组归属与 `step` 生产端规则（第 6 步复查触发的补用例/补覆盖项/判不可行统一记 `第 6 步`）、`english_name` 形制与同类内唯一、可选 `numbering.json`（只含 `extra_series` 字符串数组声明额外前缀，不强制复制进产出目录，不用 `numbering.project.json`）按 `文档模板.md` 各节与 `check_docs.py --rules` 口径写。
- 第 6 步写清完整链路：进入第 6 步前确认产出目录在 git 工作树内（非 git 停止第 6 步、不降级、不 `git init`）；临时材料目录用 `prepare.review_dir`（`sha256` 前 12 位、`tcd-review-` 前缀、系统临时目录下）定位；先跑机械检查到退 0 并落 `rules.txt`（及按需 `--legacy-keyword`、`diff` 基线差异）、写 `ledger.md`（需求 63 行全部字段）与首次全量 `FIX_BASE`（首次全量派出前 `HEAD` 且六个 JSON 已提交干净）；`prep-review` 生成材料后并行直派 8 个 `general-purpose`、`model: "sonnet"` 判据组子代理（只给 brief 与报告路径等最小指令）→ 收齐 `reconcile` 对账（未过补派补齐，不带未审完的组往下走）→ `aggregate-reports` 生成 `table-a.md` → 直派 1 个整体审查子代理（不进 `reconcile`）→ 主控制统一核实分拣（属实回第 4/5 步改 JSON 并追加 `DEC`、误报写未采纳理由且仍列入上轮不符合项、`model_decisions` 只增不改用订正/撤销前缀）→ 有不符合项时机械零错、普通提交六个 JSON（不空提交、不 `--amend`、不 `push`、不加 `--no-verify`、失败停下报告），写 `findings.md` 与 `fix-notes.md`，跑 `prep-rereview`（退 3 输出 `reroute_to_full: true` 时记命中原因转全量 N+1 且不脱离循环；退 0 派 1 个新复审子代理，`reconcile --brief rereview-brief.md --report report-rereview.md` 对 `S` 对账 + 主控制读报告前两段判全部 `已解决` 且无新不符合项，`范围外观察` 按需求 59 行处理）；循环到干净且机械零错才完成第 6 步，不设次数上限、不设 Minor 分级；`FIX_BASE` 只在本轮复审或降级全量正式派出时滚动为当前 `HEAD`。
- 第 6 步完成判据按需求 68 行 5 条写；第 7 步终检按需求 69 行写；正常完成进入第 7 步前与异常停下汇报前删除整个临时材料目录；恢复时按需求 64 行先读 `ledger.md` 与盘上文件、用 `git status --porcelain` 对账；子代理派单统一 `model: "sonnet"`、不另加例外。
- `references/异常处理.md` 在保留通用原则与「手上已经有一组用例」入口既有说明（核对其中「不重出六份」等措辞与 `requirements.md` 46 行审核模式口径一致）的基础上，同步新流程报错分流：机械检查/子命令退出码 1、2、3 各自处理、非 git 仓库停止第 6 步、提交失败停下报告、子代理无效返回或环境错误先删临时材料目录再汇报、`ledger.md` 与盘上状态对不上删除临时目录并停下说明、不删用户文件不覆盖未读产出。
- 只改本小节「改哪些文件」中的交付文件，不改阶段 3～5 已定稿的参考文档、判据、脚本与测试；不在 `plugin/skills/test-case-design/` 下建测试或临时材料。

**完成判据**

本实施子阶段按 `superpowers:brainstorming` 分档完成设计/确认（写设计文档档位则详细设计已批准并完成技术检查）且实现与开发自带验证通过：`SKILL.md` 与 `异常处理.md` 不再引用已删除的 `review_prep.py`、旧 `.md` 产出文件名、`numbering-manager` 命令、`criteria-checker` 复查派单、覆盖率结果段写表与次数硬上限等旧流程口径（技能外对 `numbering-manager` 的提及仅限边界说明或不提）；全量审核 N+1、复审循环、台账字段、临时材料文件集合与清理恢复、`model: "sonnet"`、八步待办清单与第 6/7 步衔接、`DEC.step` 生产端规则均写全；非 BMP 与 U+FE0F 扫描无命中；`bash checks/verify.d/90-test-case-design.sh` 通过。

#### 实施子阶段 6-2：README 核对与版本号抬位

> 2027-01-01 实施子阶段 6-2 完成，阶段 6 收口：经用户批准整条展示（`superpowers:brainstorming`「A change you showed whole」档位，不写设计文档与实施计划、不做 domain-modeling 与技术检查），提交 `f6f5492`（`chore(test-case-design): 更新 README 一句话并将版本抬至 1.46.31`）。`README.md` 原句「六份测评方案文档（模型、用例、规程、数据、环境、决策依据）」改为「给需求、功能、技能、提示词或代码设计测试用例，产出测评方案（六个 JSON 文件）。」，对齐 `GLOSSARY.md`「测评方案」为六个 JSON 合称的定义与 README 一句话规则。版本号取分支 `1.46.26` 与提交时 `main` `1.46.30` 较高者的最后一位 +1 为 `1.46.31`，已写入 `plugin/.claude-plugin/plugin.json` 的 `version` 与 `.claude-plugin/marketplace.json` 的 `plugins[0].version`，断言两处一致、严格高于 `1.46.26` 与 `1.46.30`、与 `HEAD` 深比较仅 `version` 变化、非 BMP 与 U+FE0F 为 0；本提交未走 SDD 未加 `--no-verify`，pre-commit 钩子实跑 `70-version`、`75-include`、`90-test-case-design` 输出「全部通过」。合并 `main` 时按阶段 6 完成判据再次复核版本高于合并前两边且两处一致。提交本地、无 AI 署名、未 push。

**类型**：开发

**目的**

交付发布收尾核对：`plugin/skills/test-case-design/README.md` 符合仓库「README 只留一句话写清作用」规则，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处版本号一致抬最后一位（目标 `1.46.31`，并在提交前复核不低于当前 `main` 版本 + 最后一位抬升）。覆盖 `requirements.md`「怎么算做完」的「文件与版本」行与「改动项与改动边界」的版本号行。高层设计不适用，不新建、不修改高层子文档。

**改哪些文件**

- `plugin/skills/test-case-design/README.md`（仅在现文不符合一句话规则时改）
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

- 核对 `README.md`：只含标题与一句话作用说明，不写用法、参数、文件结构、测试或背景；现文若已符合则不改并在验证中记录结论。
- 读取修改时 `main` 分支 `plugin/.claude-plugin/plugin.json` 的版本号与本分支版本号，取两者中较高者的最后一位 + 1 作为目标版本（预期 `1.46.31`），把两处 JSON 的 `version` 字段改为同一字符串，不动其它键。
- 不单独写设计文档或实施计划（按 `superpowers:brainstorming` 原文小档位判定；若原文判定需写设计文档则按原文补走），实施子阶段产物路径如有产出按 `stages/stage-design-6-2.md`、`stages/stage-plan-6-2.md` 命名。

**完成判据**

本实施子阶段按 `superpowers:brainstorming` 分档完成确认/设计与实现验证：`python -c` 解析两处 JSON 断言 `version` 相等、严格高于 `1.46.26` 与查询时的 `main` 版本，且差异仅限 `version` 字段（与 `HEAD` 对比 diff）；`README.md` 为一句话作用说明；非 BMP 与 U+FE0F 扫描无命中。

### 阶段 7：skill-judge 审查与修复（已完成）

> 2027-01-01 阶段 7 完成（按用户 `/reload-plugins` 后重载的新版 `coding-workflow` 与 `references/skill-judge-dispatch.md` 规则执行，插件缓存版本 `1.46.31`）：唯一一个 `general-purpose` 子代理（`ae1dabc5b0d7d3175`）负责全部审查与改后复审，加载新版 `shared-skills:skill-judge`（七个组、六条原则，共享参考 `mattpocock-skills:writing-for-agents`）并跑只读 `check_links.py`（0 坏链）；只读审查 worktree 的 `plugin/skills/test-case-design/`（排除 `README.md` 与 `__pycache__/`），问题清单只在对话给出、未建审查报告文件、未写设计或实施计划文档。首轮报 22 项问题（高 2、中 15、低 5），交用户挑选后用户选「中级及以上都修复掉」，修 #1～#17，#18～#22 由用户明确选择不修（按规则不卡完成、不计待定）；改后复审确认 #1～#17 原问题全部修好。后续复审报出的新引入问题与示例残余缺口均先交用户挑选再修：第二轮用户选「都修」修二-1、二-2、一-附；第二轮复审报 1 条新引入中等问题（`DEC-6`/`DEC-7` 的 `rationale` 写入技能参考文件名与节号），用户选「修这 1 项」，修后第三轮复审结论为「用户选中的问题均已修完，且无待定新引入问题：是」。经用户选 #3/#9 批准调整的两处既定约定：`SKILL.md` frontmatter `description` 补「只设计并产出测评方案，不落成可执行测试配置、不执行测试；测试项是技能、规则等给模型使用的内容时，后续落成与跑测用 `/skill-upper`」边界（131 字符）；`reconcile` 报告存在但读不了或非 UTF-8 由 5-4 原设计的退 2 改判该组/该对未完成退 1（brief 缺失/读不了/结构非法等仍退 2），已同步 `review.py`、`SKILL.md`、`异常处理.md` 与测试。#13 保留 `requirements.md` 第 67 行写盘完成标准原句不动，并列补第 0～5 步可观察内容完成条件。其它主要修复：`B28` 扩展 7 类内部引用数组元素纯编号格式校验（未新增或重排 B 编号常量）；`loader.py` `ref_numbers` 单点与区间正则加左边界（中文前导可识别、`TC-5` 不误中 `TC-50`）；复审 brief 新增 `## 判据附件对照表`（抽共用渲染模块 `scripts/tcd/brief_tables.py`）且组 8 brief 明列本轮新增/修改 `DEC` 清单，口径对照附表只收 `S` 外纯对照旧 TC；`review-criteria.md` 对齐复审附件读取依据、`1.2-b` 内联豁免、`8.1-③a` 清单来源与第二段 `条目`/`关联条目` 填写归属；`SKILL.md` 统一第 1/2/3 步建模与选档时间线、补七门之外只告知不建模分支、循环汇总表补齐 8 行且去掉绝对穷举句、终检写含原 `--base` 与 `--legacy-keyword` 原样重跑、回走范围与终止条件对齐；`文档示例.md` 重排 `TP-1`/`TP-2` 顺序与 `pre_tc_refs`、改 `DATA-1.reset_requirement` 与 `ENV-3` 日累计初始化、`TCOV-36` 改可行挂 `TC-30`（45 条全可行）、44 条 `assertion_layer` 统一 `落在输出上`、`TP-2.executor` 为 `脚本`、`DEC` 增至 14 条（第 0 步 3 条、第 1 步恰好 4 条对应四个决定，跨两数组 `1..14` 连号且 `rationale` 不含技能文件名/节号）。新增 `scripts/tcd/brief_tables.py` 与 `tests/test-case-design/test_skill_judge_fixes.py`，`tests/test-case-design/` 共 27 份 `test_*.py`；`checks/verify.sh` 的 `70-version`、`75-include`、`90-test-case-design` 全部通过，`SKILL.md` 14 个二级标题、11 个三级标题与 mermaid 代码块未变，`review-criteria.md` 二级标题集合与顺序未变，全部改动文件非 BMP 与 U+FE0F 字符为 0。按 coding-workflow 总则在本阶段结束时本地提交一次（显式路径 `git add`、提交信息无 AI 署名、不 push、不 `--amend`、不 stash，正常跑 pre-commit 钩子）；本提交之后、合并 `main` 之前再将两处版本号一致抬至高于合并前两边的新版本（计划 `1.46.32`）。

**类型**：skill-judge

**目的**

对本次涉及的全部 skill-judge 目标按 `shared-skills:skill-judge` 判据审查并修到没有问题（一个阶段覆盖全部目标，不按目标拆阶段）。

**改哪些文件**

按子代理问题清单需要修复的目标文件：`plugin/skills/test-case-design/`（技能包内影响模型使用的文件：`SKILL.md`、`references/`、`scripts/`、`numbering.json`，只排除 `README.md`）；不新建设计文档、实施计划或审查报告文件。

**关键实现点**

派单、复审与结束条件照 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 执行（本阶段执行时用户已 `/reload-plugins` 并要求重载技能后按新版规则继续，实际执行以缓存 `1.46.31` 的新版 `skill-judge-dispatch.md` 为准）：用 `Agent` 工具派一个 `general-purpose` 子代理负责全部目标，由其通过 Skill 工具加载 `shared-skills:skill-judge` 审各目标出问题清单（只审不改）；拿到首轮问题清单后不自动修改，交用户按编号挑选（可全选、部分选或全不修），只修用户选中的问题；修完用 `SendMessage` 交同一个子代理改后复审，复审报出的新引入问题同样交用户确认再修，直到用户选中的都修完且复审判定没有待定的新引入问题（用户没选的问题不要求修、不卡完成）。本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段，不调用 `domain-modeling`、`brainstorming`、`writing-plans`、`detailed-design` 或 `criteria-checker`；问题清单只在对话里出，不落盘。

**完成判据**

同一个子代理复审判定用户选中的问题均已修完且没有待定的新引入问题（按实际执行的新版 `skill-judge-dispatch.md` 结束条件；用户没选的问题不要求修、不卡完成）；本阶段改动已随本阶段结束本地提交（仅本地提交，不推送）。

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
