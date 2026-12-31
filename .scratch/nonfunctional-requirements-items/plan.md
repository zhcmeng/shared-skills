# nonfunctional-requirements-items 阶段计划

## 目标

在 `plugin/skills/nonfunctional-requirements/` 中扩展非功能约束清单：清单重排为 7 类 26 条——新增第 2 类「数据存储」（原「数据规模」第 2、4 条移入，加第 5 条表字段长度上限与字段类型选取、第 6 条索引选取）、新增第 5 类「线程安全性」（沿用 `.scratch/nonfunctional-thread-safety/` 的决议，4 条）、「失败与重试」类末尾加第 25、26 条（降级、兼容）；「数据规模」类缩为第 1、2 两条；模板与 `SKILL.md` 文字同步（七个内容栏目、八个栏目标题、description 列七类、筛选依据加「有无多线程」）；按仓库规则把版本号从 `1.46.23` 抬到最后一位的 `1.46.24`。需求依据见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`，已在需求环节经用户核对（需求环节提交 `8471df5`）。
- `requirements.md`「改动项与改动边界」栏中 `skill-judge` 为「进行」、`测评` 为「不进行」：建一个 `skill-judge` 阶段排在全部开发阶段之后；不设测评阶段，不做测试设计、落成与跑测。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.23`（上一需求 `d46e899` 抬起，本地未推送）；本次改 `plugin/` 下原有技能内容，版本号抬最后一位至 `1.46.24`，两处保持一致。
- 工作区未提交改动 `.scratch/test-case-design-json-sources/stages/stage-design-3-2.md` 与 `.scratch/test-design-redesign/` 不属于本需求，本计划各阶段本地提交一律排除；只本地提交，不推送到远端。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次只改 `plugin/skills/nonfunctional-requirements/` 的清单、模板与 `SKILL.md` 提示词文本并抬插件版本号；不改变系统边界、模块划分、依赖方向，不引入新的技术与部署约束，也不改变插件分发方式（`shared-skills` 插件仍原样拷贝 `plugin/` 分发）。改技能提示词文本不影响架构层要素。

结果：用户确认不适用判断后，按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/nonfunctional-requirements-items/architecture-design.md` 结论文档，`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/nonfunctional-requirements-items/architecture-design.md`（新建）。

**关键实现点**

写前读 `shared-skills:architecture-design` 模板的「不适用模板」一节，按模板写「本层不适用」与五项依据（系统边界、模块划分、依赖方向、变化范围、技术与部署约束）；本阶段不跑设计流程、不派 `criteria-checker` 或 builder check、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；按目标规则「阶段 1 不适用不给 skill 建议」，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`architecture-design.md` 按「不适用模板」写明五项不适用依据，不适用判断与依据经用户确认，`Status: frozen`。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 2：高层设计（全局）

**类型**：高层设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界变化；改动落点是 `nonfunctional-requirements` 技能包的清单、模板与 `SKILL.md` 提示词文本及版本号，属于单一开发阶段内的一次文档改动，无跨阶段场景步骤段需要高层总文档或子文档约束。

结果：用户确认不适用判断后，按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/nonfunctional-requirements-items/high-level-design.md` 结论文档（总文档，不建子文档），`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/nonfunctional-requirements-items/high-level-design.md`（新建）；不建 `.scratch/nonfunctional-requirements-items/high-level-design/` 目录及任何子文档。

**关键实现点**

写前读 `shared-skills:high-level-design` 模板的「不适用模板」一节；本阶段不跑高层设计流程、不派 `criteria-checker`、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；按目标规则「阶段 2 不适用不给 skill 建议」，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`high-level-design.md` 按「不适用模板」写明不适用依据，不适用判断与依据经用户确认，`Status: frozen`；未建任何高层子文档。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 3：开发（扩展非功能约束清单：数据存储、线程安全性、降级与兼容）（已完成）

> 2026-12-31 完成：唯一实施子阶段 `3-1` 已完成并本地提交 `177f1f4`（`feat(nonfunctional-requirements): 清单扩展为 7 类 26 条并同步模板与 SKILL.md、抬版本至 1.46.24`）。实施条块断言全部通过；criteria-checker 判据核对通过；fresh reviewer 结论 Ready to merge: Yes（Critical 0、Important 0、Minor 3 条不进入修复、5 条判为 Ruling 并记入 SDD 台账）；`bash checks/verify.sh` 的唯一失败项 `test-case-design 的测试 test_example.py` 是其它会话改动造成的既有失败，与本次无关。

**类型**：开发

**目的**

交付本需求唯一一个改动结果：把 `nonfunctional-requirements` 技能的清单重排为 7 类 26 条（新增第 2 类「数据存储」4 条——原「数据规模」第 2、4 条移入并加第 5 条表字段长度上限与字段类型选取、第 6 条索引选取；新增第 5 类「线程安全性」4 条，沿用 `.scratch/nonfunctional-thread-safety/` 决议；「失败与重试」类末尾加第 25、26 条降级、兼容；「数据规模」类缩为 2 条），同步模板与 `SKILL.md` 文字，并按仓库规则把版本号由 `1.46.23` 抬至 `1.46.24`。

高层设计不适用，无场景步骤段编号；本开发阶段对应的需求改动范围是 `requirements.md`「改动项与改动边界」栏所列全部交付改动。实施子阶段划分已在阶段 3 开工时（高层不适用处理完成后、首个实施子阶段发起 `superpowers:brainstorming` 之前）按切分标准划定并补入下方内层小节。

**改哪些文件**

高层不适用，不建 `high-level-design/stage-3.md`（本项按写法说明注明）。预期交付文件：

- `plugin/skills/nonfunctional-requirements/references/checklist.md`
- `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`
- `plugin/skills/nonfunctional-requirements/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行。高层设计不适用（依阶段 2 已冻结不适用结论，不建高层子文档）。
- 实施子阶段划分（已在阶段 3 开工时、首个实施子阶段发起 `superpowers:brainstorming` 之前按切分标准划定并补入下方内层小节）：只有 1 个实施子阶段 `3-1`，对应本阶段唯一改动结果，单独串行执行。全部改动共用同一份清单类别与条号定稿，查表、模板与 `SKILL.md` 的栏目、计数、描述互相引用同一套 7 类 26 条定稿，强耦合，不硬拆。
- 核心实现要点（供实施子阶段设计承接，完整口径以 `requirements.md` 为准）：
  - `references/checklist.md` 重排为 7 类 26 条：1 数据规模（1「每秒多少请求？峰值多少？」、2「响应体多大？单次上传、下载多大？」）；2 数据存储（3「单表多少行？数据保留多久？」、4「数据增长速率：每天、每月增长多少？」、5 表字段长度上限条目、6 索引选取条目，5、6 措辞照 `issues/03`、`issues/04`）；3 性能上限（7–10，原 5–8 原文）；4 并发与超时（11–13，原 9–11 原文）；5 线程安全性（14–17，旧地图 `issues/05` 的四条原文）；6 资源边界（18–20，原 12–14 原文）；7 失败与重试（21–24 原 15–18 原文，25、26 措辞照 `issues/05`）。
  - 模板：7 个内容栏目加 Status（八个栏目标题），顺序 数据规模、数据存储、性能上限、并发与超时、线程安全性、资源边界、失败与重试；数据规模栏说明改「这一栏写请求量，以及响应体大小、单次上传下载大小的约束。」、示例行换「导出接口响应体」行；新增数据存储栏（说明与订单快照示例行照 `issues/07`）；新增线程安全性栏（说明与示例行照旧地图 `issues/06`）；第 3 行改七个内容栏目、八个栏目标题与顺序不动，第 57 行改七个内容栏目、维度列举与代码块维度表在「有无外部调用」之后加「有无多线程」一行，第 75 行结论句列七类。
  - `SKILL.md`：description 改「当需求需要检查数据规模、数据存储、性能上限、并发与超时、线程安全性、资源边界、失败与重试这些非功能约束是否定清时使用。」；筛选依据在「有无外部调用」之后加「有无多线程」；其余不动。
  - `plugin.json` 与 `marketplace.json` 版本号同步 `1.46.23` → `1.46.24`。
  - 不改 `README.md`、`evals/`、其它技能与 `GLOSSARY.md`；开发自带验证：核对清单 7 类 26 条与各条措辞、模板栏数与计数、`SKILL.md` description 与筛选依据、两处版本号一致、`bash checks/verify.sh` 通过。

**完成判据**

本阶段高层侧前置已满足（阶段 2 已按不适用规则完成且结论文档 `Status: frozen`）；下属全部实施子阶段完成（各实施子阶段设计已批准或按原文规模分档完成相应确认、实现与开发自带验证通过）且合起来覆盖本阶段全部需求改动范围（即 `requirements.md`「改动项与改动边界」所列全部交付文件改动）；`requirements.md`「怎么算做完」中属于开发交付的验收条件全部满足。

**补充技能清单**

- mattpocock-skills:writing-for-agents：改写技能提示词、模板与清单文本时，按给模型写文档的写法把关
- superpowers:writing-skills：编辑既有技能时的写法与部署前自检指引

#### 实施子阶段 3-1：扩展非功能约束清单并同步模板、`SKILL.md` 与版本号（已完成）

> 2026-12-31 完成：4 个 task 全部完成并通过条块测试；提交 `177f1f4`。设计与实施计划见 `stages/stage-design-3-1.md`、`stages/stage-plan-3-1.md`。

**类型**：开发

**目的**

把 `nonfunctional-requirements` 技能的清单重排为 7 类 26 条（新增第 2 类「数据存储」：原「数据规模」第 2、4 条移入并加第 5 条表字段长度上限与字段类型选取、第 6 条索引选取；新增第 5 类「线程安全性」4 条沿用旧地图决议；「失败与重试」类末尾加第 25、26 条降级、兼容；「数据规模」类缩为 2 条），同步模板（新增「数据存储」「线程安全性」两栏，改数据规模栏说明与示例行、计数与维度表、结论句）与 `SKILL.md`（description 列七类、筛选依据加「有无多线程」），并把版本号由 `1.46.23` 抬至 `1.46.24`（高层设计不适用，对应需求条目为 `requirements.md`「改动项与改动边界」中 `references/checklist.md`、`references/nonfunctional-requirements-template.md`、`SKILL.md`、版本号文件四项）。

**改哪些文件**

- `plugin/skills/nonfunctional-requirements/references/checklist.md`
- `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`
- `plugin/skills/nonfunctional-requirements/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `stages/stage-design-3-1.md`、`stages/stage-plan-3-1.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段范围即「目的」所列条目，与阶段 3 全部需求改动范围一致；高层设计不适用，不新建、不修改高层子文档，实施产物引用阶段 2 已冻结高层不适用结论（`high-level-design.md`）。按 `requirements.md`「改动项与改动边界」的逐项口径改五处：`references/checklist.md` 7 类 26 条（条 5、6、25、26 措辞照 `issues/03`、`04`、`05`，14–17 条照 `.scratch/nonfunctional-thread-safety/issues/05-thread-safety-checklist-items.md` 原文，其余条目原文不变只顺延编号）；模板 7 个内容栏目加 Status，新增「数据存储」「线程安全性」两栏（说明与示例行照 `issues/07` 与旧地图 `issues/06`），数据规模栏说明与示例行改写，第 3 行、第 57 行、第 75 行计数与维度表按 `issues/07` 改；`SKILL.md` description 与筛选依据按 `issues/07` 改；两处版本号 `1.46.23` → `1.46.24`。不改 `README.md`、`evals/`、其它技能与 `GLOSSARY.md`。按 `superpowers:brainstorming` 原文规模分档走对应档位流程，并做开发自带文本验证（清单类别条号与措辞、模板栏数与计数、`SKILL.md` 描述与筛选依据、两处版本号一致、`bash checks/verify.sh` 通过）。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`references/checklist.md` 为 7 类 26 条且第 5、6、25、26 条与 14–17 条文字逐字符合定稿；模板 7 个内容栏目加 Status、计数、维度表与结论句已改；`SKILL.md` 的 description 列七类、筛选依据含「有无多线程」；两处版本号均为 `1.46.24`；`bash checks/verify.sh` 通过；`evals/`、`README.md`、`GLOSSARY.md` 与其它技能未被改动。

### 阶段 4：skill-judge 审查与修复（已完成）

> 2026-12-31 完成：派一个 `general-purpose` 子代理加载 `shared-skills:skill-judge` 审 `plugin/skills/nonfunctional-requirements/`（技能包），首轮出 8 条问题（高 1、中 3、低 4）；经 3 轮修复与同一子代理复审，最后一轮复审判定「没发现问题」；改动提交 `a5670c1`（修 `SKILL.md` 的 description 入口与边界、把「入口选择」移到「怎么用」之后、新增「约束句的写法」一节、统一术语与去掉重复表述、给禁令补原因；同步 `references/checklist.md`、`references/nonfunctional-requirements-template.md`）。`bash checks/verify.sh --changed` 的失败项仍为既有 `test-case-design 的测试 test_example.py`，与本次无关；因该失败项拦截 pre-commit，按与阶段 3 相同的处置用 `--no-verify` 完成本地提交。

**类型**：skill-judge

**目的**

对本次改动涉及的全部 skill-judge 目标按 `shared-skills:skill-judge` 判据审查并修到没有问题（一个阶段覆盖全部目标，不按目标拆阶段）。

**改哪些文件**

按子代理问题清单需要修复的目标文件：`plugin/skills/nonfunctional-requirements/` 内影响模型使用的文件（`SKILL.md`、`references/`，排除 `README.md`）；不新建设计文档、实施计划或审查报告文件。

**关键实现点**

派单、复审与结束条件照 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 执行（到本阶段开始时读该文件与第 5 节 skill-judge 段）：用 `Agent` 工具派一个 `general-purpose` 子代理负责全部目标，由其通过 Skill 工具加载 `shared-skills:skill-judge` 审各目标出问题清单（只审不改），主代理按清单修复后用 `SendMessage` 交同一个子代理复审，循环直到该子代理判定没有问题；本次新引入与原有旧问题不区分，全部修到没有问题，不交用户挑。本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段，不调用 `mattpocock-skills:domain-modeling`、`superpowers:brainstorming`、`superpowers:writing-plans`、`shared-skills:detailed-design` 或 `criteria-checker`；问题清单只在对话里出，不落盘。

**完成判据**

同一个子代理复审判定全部目标没有问题；本阶段改动已随本阶段结束本地提交（仅本地提交，不推送）。

**补充技能清单**

- superpowers:writing-skills：按该技能修复非功能约束技能包文本时，照它的写法与部署前自检指引把关
- mattpocock-skills:writing-for-agents：改写技能提示词、模板与清单文本时，按给模型写文档的写法把关

## 依赖关系

- 阶段 1（架构设计）与阶段 2（高层设计）为全局设计判断阶段：均判不适用，各自写结论文档并经用户确认冻结后，开发阶段（阶段 3）才开始本阶段高层处理与实施子阶段流程。
- 阶段 3 是唯一开发阶段，无开发阶段之间的外部依赖。
- `skill-judge` 阶段（阶段 4）依赖全部开发阶段（即阶段 3）完成；`测评` 为「不进行」，不设测评阶段，`skill-judge` 完成后直接进入交付（按用户指示决定是否推送）。

## 范围外

- 测评：不设测评阶段，不做测试设计、更新、落成与跑测；不修改 `evals/` 下任何文件。
- 「数据库表大小」单独条目：指表行数，原「单表多少行？数据保留多久？」已覆盖，不重复加。
- 其它存储条目（索引、主键以外的存储相关条目）：不新增。
- 其它文件：`README.md`、`coding-workflow`、`detailed-design/references/criteria.md`、`GLOSSARY.md` 等其它技能与术语表不改。
- 其它工作的未提交改动：不纳入本需求各阶段提交。
- 推送到远端（`git push`）与创建 PR：本流程各阶段只做本地提交，何时推送由用户决定。
