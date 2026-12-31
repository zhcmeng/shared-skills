# coding-workflow-doc-contents 阶段计划

## 目标

给 `plugin/skills/detailed-design/references/criteria.md` 判据 10「算法与判断顺序」补核心算法的表现形式要求：在「合格」里补「按算法的特点选取合适的形式给出，用图或表时写明读法」，附五行对照表与「拣货任务超时未确认时回收」样例（三种形式定稿一种），保留原有「只对本份设计新增或改动到的处理入口」限定与其余既有要求；经 skill-judge 复审；抬版本号（`1.46.27` → `1.46.28`）。需求依据见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`，已在需求环节经用户核对。
- `requirements.md`「改动项与改动边界」栏中 `skill-judge` 为「进行」、`测评` 为「不进行」：建 skill-judge 阶段，不设测评阶段，不做测试设计、落成与跑测。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.27`；本次改 `plugin/` 下技能文件，版本号抬最后一位至 `1.46.28`，两处保持一致。
- 工作区未提交改动（`.scratch/test-design-redesign/`）不属于本需求，本计划各阶段本地提交一律排除；只本地提交，不推送到远端。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次只改 `plugin/skills/detailed-design/references/criteria.md` 判据 10 的文本并抬插件版本号；不改变系统边界、模块划分、依赖方向，不引入新的技术与部署约束，也不改变插件分发方式（`shared-skills` 插件仍原样拷贝 `plugin/` 分发）。改技能判据文本不影响架构层要素。

结果：用户确认不适用判断后，按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/coding-workflow-doc-contents/architecture-design.md` 结论文档，`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-doc-contents/architecture-design.md`（新建）。

**关键实现点**

写前读 `shared-skills:architecture-design` 模板的「不适用模板」一节，按模板写「本层不适用」与五项依据（系统边界、模块划分、依赖方向、变化范围、技术与部署约束）；本阶段不跑设计流程、不派 `criteria-checker` 或 builder check、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；阶段 1 不适用不给 skill 建议，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`architecture-design.md` 按「不适用模板」写明五项不适用依据，不适用判断与依据经用户确认，`Status: frozen`。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 2：高层设计（全局）

**类型**：高层设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界变化；改动落点是 `detailed-design` 判据文件的判据 10 文本与版本号，属于单一开发阶段内的一次文档文本修改，无跨阶段场景步骤段需要高层总文档或子文档约束。

结果：用户确认不适用判断后，按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/coding-workflow-doc-contents/high-level-design.md` 结论文档（总文档，不建子文档），`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-doc-contents/high-level-design.md`（新建）；不建 `.scratch/coding-workflow-doc-contents/high-level-design/` 目录及任何子文档。

**关键实现点**

写前读 `shared-skills:high-level-design` 模板的「不适用模板」一节；本阶段不跑高层设计流程、不派 `criteria-checker`、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；阶段 2 不适用不给 skill 建议，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`high-level-design.md` 按「不适用模板」写明不适用依据，不适用判断与依据经用户确认，`Status: frozen`；未建任何高层子文档。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 3：开发（判据 10 补核心算法的表现形式）（已完成）

> 2026-12-31 实施子阶段 3-1 按 `superpowers:brainstorming` 原文 small change 档位完成（短设计文档经 `criteria-checker` 判据核对通过并获用户批准，实施计划经用户确认）；`criteria.md` 判据 10 补形式要求、五行对照表、时间轴示例与读法，两处版本号 `1.46.28` 落盘；最终评审（opus 子代理）判定 Ready to merge: Yes、无 Critical/Important、2 条 Minor 记 deferred；`checks/verify.sh` 的 `70-version-consistency.sh`、`75-include-manifest.sh` 通过，`90-test-case-design.sh` 既有失败经用户确认用 `--no-verify` 提交；提交 3cbb422。

**类型**：开发

**目的**

交付本需求唯一一个改动结果：给 `plugin/skills/detailed-design/references/criteria.md` 判据 10「算法与判断顺序」补核心算法的表现形式要求（「合格」补按算法的特点选取合适的形式给出、用图或表时写明读法；附五行对照表；附「拣货任务超时未确认时回收」样例，三种形式定稿一种），保留原有「只对本份设计新增或改动到的处理入口」限定与其余既有要求，并抬版本号至 `1.46.28`。

高层设计不适用，无场景步骤段编号；本开发阶段对应的需求改动范围是 `requirements.md`「改动项与改动边界」栏所列全部交付改动。本阶段设 1 个实施子阶段 3-1，覆盖本阶段全部需求改动范围，按子编号顺序执行。

**改哪些文件**

高层不适用，不建 `high-level-design/stage-3.md`（本项按写法说明注明）。预期交付文件：

- `plugin/skills/detailed-design/references/criteria.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行。高层设计不适用（依阶段 2 已冻结不适用结论，不建高层子文档、不写「无需补写」子文档）。
- 本阶段设 1 个实施子阶段 3-1（覆盖本阶段全部需求改动范围），按子编号顺序执行。
- 核心实现要点（供实施子阶段设计承接，完整口径以 `requirements.md` 为准）：
  - 判据 10「合格」补「按算法的特点选取合适的形式给出，用图或表时写明读法」；
  - 附「算法的特点 → 合适的形式」五行对照表：按时间先后推进（等待、超时、重试间隔、阶段切换）→ 时间轴；多个判断分叉出多条路径 → 流程图；多个参与者按先后顺序调用或发消息 → 时序图；条件分段、多条件对应结果 → 表格；按顺序执行、分支少 → 编号步骤；不列线段图；
  - 附样例「拣货任务超时未确认时回收」（下发后 30 秒未回执重推一次、5 分钟未回执回收重新分配），时间轴、表格、流程图三种形式定稿一种；时间轴画成一条时间线段上的时间点；
  - 保留「只对本份设计新增或改动到的处理入口」限定与原有其余要求；「要回答」、总则与其它 14 条判据不变；
  - 版本号同步 `1.46.27` → `1.46.28`，两处一致。

**完成判据**

本阶段高层侧前置已满足（阶段 2 已按不适用规则完成且结论文档 `Status: frozen`）；下属全部实施子阶段完成且合起来覆盖本阶段全部需求改动范围（即 `requirements.md`「改动项与改动边界」所列全部交付文件改动）；`requirements.md`「怎么算做完」中属于开发交付的验收条件（含 `bash checks/verify.sh`）满足。

**补充技能清单**

- mattpocock-skills:writing-for-agents：改写技能判据文本时，按给模型写文档的写法把关
- superpowers:writing-skills：编辑既有技能时的写法与部署前自检指引

#### 实施子阶段 3-1：判据 10 补核心算法的表现形式并抬版本号（已完成）

> 2026-12-31 短设计文档（small change 档位）与实施计划经用户批准；交付 `plugin/skills/detailed-design/references/criteria.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；最终评审判定无 Critical/Important，2 条 Minor 记 deferred；提交 3cbb422。

**类型**：开发

**目的**

覆盖 `requirements.md`「改动项与改动边界」全部交付改动：给 `plugin/skills/detailed-design/references/criteria.md` 判据 10 补核心算法的表现形式要求、五行对照表与「拣货任务超时未确认时回收」样例，保留原有限定与其余既有要求，并把两处版本号抬至 `1.46.28`。高层设计不适用，对应需求改动范围即本实施子阶段全部范围。

**改哪些文件**

- `plugin/skills/detailed-design/references/criteria.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `stages/stage-design-3-1.md`、`stages/stage-plan-3-1.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段范围即「目的」所列条目，与阶段 3 全部需求改动范围一致；高层设计不适用，不新建、不修改高层子文档，实施产物引用阶段 2 已冻结高层不适用结论（`high-level-design.md`）。按 `requirements.md`「改动项与改动边界」改：`criteria.md` 判据 10 的「合格」补「按算法的特点选取合适的形式给出，用图或表时写明读法」，附五行对照表与样例「拣货任务超时未确认时回收」（时间轴、表格、流程图三种中定稿一种；时间轴画成一条时间线段上的时间点），保留「只对本份设计新增或改动到的处理入口」限定与其余既有要求，不改「要回答」、总则与其它 14 条判据；两处版本号 `1.46.27` → `1.46.28`。按 `superpowers:brainstorming` 原文规模分档走对应档位流程，并做开发自带验证（改后判据文本核对、其余文件无 diff、两处版本号一致、`bash checks/verify.sh` 通过）。不改 `evals/`。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`criteria.md` 判据 10 改动满足 `requirements.md`「怎么算做完」中属于开发交付的验收条件；`plugin.json` 与 `marketplace.json` 版本号均为 `1.46.28`；`bash checks/verify.sh` 通过。

### 阶段 4：skill-judge（已完成）

> 2026-12-31 派一个 `general-purpose` 子代理加载 `shared-skills:skill-judge` 审 `plugin/skills/detailed-design/`（`SKILL.md` 与 `references/criteria.md`）：首轮报 6 条问题（中 3 条：description 未覆盖检查场景、关键规则压成长嵌套单句、`SKILL.md` 与 `criteria.md` 重复定义且摘要漏细节；低 3 条：判据 14、15 范围表述不清、术语与技能名写法不统一、前置位置与总则无标题）；主代理逐条修复后经 `SendMessage` 交同一子代理复审三轮（第二轮报 1 条新引入的架构约束去向缺失已修，第三轮报 1 条低等级表述歧义已修），第四轮判定没发现问题；`checks/verify.sh` 的 `70-version-consistency.sh`、`75-include-manifest.sh` 通过，`90-test-case-design.sh` 既有失败同前；提交 96e0f92。

**类型**：skill-judge

**目的**

派一个通用子代理触发 `shared-skills:skill-judge`，审本次全部目标（技能包 `detailed-design`），当前会话修复，同一子代理复审直到没有问题。

**改哪些文件**

按复审发现的问题修改 `plugin/skills/detailed-design/references/criteria.md`（必要时含本次其它目标文件）。

**关键实现点**

照 `shared-skills:coding-workflow` 第 5 节 skill-judge 与 `references/skill-judge-dispatch.md` 派单与复审；问题范围含本次改动新引入的问题与目标原有的旧问题，不交用户挑；本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段；不调用 `mattpocock-skills:domain-modeling`、`superpowers:brainstorming`、`superpowers:writing-plans`、`shared-skills:detailed-design` 与 `criteria-checker`。

**完成判据**

同一子代理复审判定没有问题。

**补充技能清单**

- mattpocock-skills:writing-for-agents：修复复审问题时，按给模型写文档的写法把关
- superpowers:writing-skills：编辑既有技能时的写法与部署前自检指引

## 依赖关系

- 阶段 1（架构设计）与阶段 2（高层设计）为全局设计判断阶段：均判不适用，各自写结论文档并经用户确认冻结后，开发阶段（阶段 3）才开始实施子阶段流程。
- 阶段 4（skill-judge）依赖阶段 3 全部实施子阶段完成。
- 测评不进行：不设测评阶段，阶段 4 完成后直接进入交付（按用户指示决定是否推送）。

## 范围外

- 其它技能与判据 10 以外的内容：不改 `requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`coding-workflow` 与第三方技能；不改 `detailed-design/SKILL.md`、`criteria.md` 总则与其它 14 条判据、判据 10 的「要回答」。
- 其它位置的两类图：`requirements.md`「核心流程」流程图与高层设计场景步骤段子文档的时序图（判据 3）不动。
- 线段图：对照表不列。
- 其它文件：不改 `evals/`、`GLOSSARY.md`、`checks/`。
- 测评：不进行：不设测评阶段，不做测试设计、落成与跑测。
- 推送到远端（`git push`）与创建 PR：本流程各阶段只做本地提交，何时推送由用户决定。
- 其它工作的未提交改动：工作区中不属于本需求的未提交改动（如 `.scratch/test-design-redesign/`）不纳入各阶段提交。
