# coding-workflow-recheck-scope 阶段计划

## 目标

在 `plugin/skills/coding-workflow/SKILL.md` 与 `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 中放宽已冻结设计文档修改后的重核规则：已冻结的架构设计文档、高层文档（含需求变更引起的修改）要改时重新交用户批准，是否派 `criteria-checker`、全量还是限定范围由当前会话按改动判断（交批准时说明改动位置与所选检查方式，含不派理由）；首次冻结规则不变；高层 ①、② 档区分保留为职责边界；需求变更退回口径改为按改动实际影响判断受影响文档与退回范围；并同步相关表述、抬版本号（`1.46.25` → `1.46.26`）。需求依据见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`，已在需求环节经用户核对（需求环节提交 `a4bde0b`）。
- `requirements.md`「改动项与改动边界」栏中 `skill-judge` 为「进行」、`测评` 为「不进行」：建一个 `skill-judge` 阶段排在全部开发阶段之后；不设测评阶段，不做测试设计、落成与跑测。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.25`；本次改 `plugin/` 下原有技能内容，版本号抬最后一位至 `1.46.26`，两处保持一致。
- 工作区未提交改动（`.scratch/test-case-design-json-sources/stages/stage-design-4-1.md`、`.scratch/test-design-redesign/` 等）不属于本需求，本计划各阶段本地提交一律排除；只本地提交，不推送到远端。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次只改 `plugin/skills/coding-workflow/SKILL.md` 与 `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 的重审规则文本并抬插件版本号；不改变系统边界、模块划分、依赖方向，不引入新的技术与部署约束，也不改变插件分发方式（`shared-skills` 插件仍原样拷贝 `plugin/` 分发）。改技能提示词文本不影响架构层要素。

结果：用户确认不适用判断后，按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/coding-workflow-recheck-scope/architecture-design.md` 结论文档，`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-recheck-scope/architecture-design.md`（新建）。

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

依据：本次没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界变化；改动落点是 `coding-workflow/SKILL.md` 与 `references/criteria-checker-dispatch.md` 的规则文本与版本号，属于单一开发阶段内的一次文档文本修改，无跨阶段场景步骤段需要高层总文档或子文档约束。

结果：用户确认不适用判断后，按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/coding-workflow-recheck-scope/high-level-design.md` 结论文档（总文档，不建子文档），`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-recheck-scope/high-level-design.md`（新建）；不建 `.scratch/coding-workflow-recheck-scope/high-level-design/` 目录及任何子文档。

**关键实现点**

写前读 `shared-skills:high-level-design` 模板的「不适用模板」一节；本阶段不跑高层设计流程、不派 `criteria-checker`、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；阶段 2 不适用不给 skill 建议，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`high-level-design.md` 按「不适用模板」写明不适用依据，不适用判断与依据经用户确认，`Status: frozen`；未建任何高层子文档。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 3：开发（设计文档修改后的重核规则放宽）（已完成）

> 2026-12-31 实施子阶段 3-1 按 `superpowers:brainstorming` 原文 small change 档位完成（短设计文档经 `criteria-checker` 判据核对通过并获用户批准，实施计划经用户确认）；`SKILL.md` 九处、`criteria-checker-dispatch.md` 第 15 行与两处版本号 `1.46.26` 落盘，最终评审 2 处 Important（A1、A2 措辞）修复后重跑断言通过；`checks/verify.sh` 的 `95-coding-workflow-skill.sh`、`70-version-consistency.sh`、`75-include-manifest.sh` 通过，`90-test-case-design.sh` 失败（test-case-design 的既有测试，与本需求无关，经用户确认用 `--no-verify` 提交）；提交 bf65b71。

**类型**：开发

**目的**

交付本需求唯一一个改动结果：把 `coding-workflow` 中已冻结设计文档修改后的重核规则改为由当前会话判断技术检查方式（全量 / 限定范围 / 不派）、必须重新交用户批准，并同步需求变更退回口径与相关引用表述，抬版本号至 `1.46.26`。

高层设计不适用，无场景步骤段编号；本开发阶段对应的需求改动范围是 `requirements.md`「改动项与改动边界」栏所列全部交付改动。实施子阶段划分待阶段 3 开工时（高层不适用处理完成后、首个实施子阶段发起 `superpowers:brainstorming` 之前）按切分标准划定并补入下方内层小节。

**改哪些文件**

高层不适用，不建 `high-level-design/stage-3.md`（本项按写法说明注明）。预期交付文件：

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行。高层设计不适用（依阶段 2 已冻结不适用结论，不建高层子文档、不写「无需补写」子文档）。
- 实施子阶段划分（已在阶段 3 开工时、首个实施子阶段发起 `superpowers:brainstorming` 之前按切分标准划定并补入下方内层小节）：只有 1 个实施子阶段 `3-1`，对应本阶段唯一改动结果，单独串行执行。全部改动落在同一份规则文本、派单说明与两处版本号，共用同一份定稿，强耦合，不硬拆。
- 核心实现要点（供实施子阶段设计承接，完整口径以 `requirements.md` 为准）：
  - `coding-workflow/SKILL.md` 通用规则第 2 条改为：已冻结的架构设计文档、高层文档（含需求变更引起的修改）要改时，必须重新交用户批准；是否派 `criteria-checker`、派全量还是限定范围（只核被改位置）由当前会话按改动判断，交批准时说明改动位置与所选检查方式（含不派理由）；首次冻结规则不变（技术检查通过且用户批准，首次仍强制派 `criteria-checker`）；修改后 `frozen` 以用户批准为准，保留不能跳过用户批准、不能修改后仍保持 `frozen`、不能跳过退回 `draft`。
  - 保留高层 ①、② 档区分作为职责边界（① 档退回受影响的一份、无关文档不退回；② 档保持 `frozen`、修订写修订记录），两档重审走总则。
  - 需求变更退回口径改为按改动实际影响判断受影响文档与退回范围，删去「任意一项可能变化即判受影响、拿不准按受影响处理」。
  - 同步：「每份被审文档只派一次核对」、② 档另派、需求环节第 6 条、通用规则第 4 条括号引用，以及 `references/criteria-checker-dispatch.md` 的 ② 档另派一段。
  - 不动：开发第 8 条、不适用、改判、`GLOSSARY.md`、`evals/` 等。
  - 版本号同步 `1.46.25` → `1.46.26`。

**完成判据**

本阶段高层侧前置已满足（阶段 2 已按不适用规则完成且结论文档 `Status: frozen`）；下属全部实施子阶段完成（各实施子阶段按原文规模分档完成相应确认、实现与开发自带验证通过）且合起来覆盖本阶段全部需求改动范围（即 `requirements.md`「改动项与改动边界」所列全部交付文件改动）；`requirements.md`「怎么算做完」中属于开发交付的验收条件全部满足。

**补充技能清单**

- mattpocock-skills:writing-for-agents：改写技能提示词与规则文本时，按给模型写文档的写法把关
- superpowers:writing-skills：编辑既有技能时的写法与部署前自检指引

#### 实施子阶段 3-1：设计文档修改后的重核规则放宽并抬版本号（已完成）

> 2026-12-31 短设计文档（small change 档位）与实施计划经用户批准；交付 `plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；最终评审后修 2 处；提交 bf65b71。

**类型**：开发

**目的**

把 `coding-workflow` 的已冻结设计文档修改后的重核规则改为由当前会话判断技术检查方式（全量 / 限定范围 / 不派）并重新交用户批准，同步需求变更退回口径与相关引用表述，抬版本号（高层设计不适用，对应需求条目为 `requirements.md`「改动项与改动边界」中 `plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、版本号文件三项）。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `stages/stage-design-3-1.md`、`stages/stage-plan-3-1.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段范围即「目的」所列条目，与阶段 3 全部需求改动范围一致；高层设计不适用，不新建、不修改高层子文档，实施产物引用阶段 2 已冻结高层不适用结论（`high-level-design.md`）。按 `requirements.md`「改动项与改动边界」改：`coding-workflow/SKILL.md` 通用规则第 1 条（每份被审文档只派一次核对与 ② 档另派）、第 2 条（状态与冻结条件、架构设计要改、高层两档、需求变更退回口径）、第 4 条（术语与 ADR 中对退回规则的括号引用）、第 4 节需求环节第 6 条；`coding-workflow/references/criteria-checker-dispatch.md`「高层设计文档的派单」② 档另派一段与自行判断口径对齐；两处版本号 `1.46.25` → `1.46.26`。按 `superpowers:brainstorming` 原文规模分档走对应档位流程，并做开发自带文本验证（规则文本核对、其余文件无 diff、两处版本号一致、`bash checks/verify.sh` 通过）；不改 `evals/`。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`coding-workflow/SKILL.md` 与 `references/criteria-checker-dispatch.md` 的规则改动满足 `requirements.md`「怎么算做完」中属于开发交付的验收条件；`plugin.json` 与 `marketplace.json` 版本号均为 `1.46.26`；`bash checks/verify.sh` 通过。

### 阶段 4：skill-judge 审查与修复（已完成）

> 2026-12-31 派一个 `general-purpose` 子代理加载 `shared-skills:skill-judge` 审 `plugin/skills/coding-workflow/`（`SKILL.md` 与 `references/`，4 个 Markdown 文件），首轮报 4 条问题（中 2 条：跨面重复定义、关键禁令未写原因与施压应对；低 2 条：总流程图夹带正文规则与编号引用、交叉引用不明确）；主代理逐条修复后经 `SendMessage` 交同一子代理复审，判定无剩余问题、无新引入问题（`check_links.py` 无坏链）；`checks/verify.sh` 的 `95-coding-workflow-skill.sh`、`70-version-consistency.sh`、`75-include-manifest.sh` 通过；提交 b8a8742。

**类型**：skill-judge

**目的**

对本次改动涉及的全部 skill-judge 目标按 `shared-skills:skill-judge` 判据审查并修到没有问题（一个阶段覆盖全部目标，不按目标拆阶段）。

**改哪些文件**

按子代理问题清单需要修复的目标文件：`plugin/skills/coding-workflow/` 内影响模型使用的文件（`SKILL.md`、`references/`，排除 `README.md`）；不新建设计文档、实施计划或审查报告文件。

**关键实现点**

派单、复审与结束条件照 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 执行（到本阶段开始时读该文件与第 5 节 skill-judge 段）：用 `Agent` 工具派一个 `general-purpose` 子代理负责全部目标，由其通过 Skill 工具加载 `shared-skills:skill-judge` 审各目标出问题清单（只审不改），主代理按清单修复后用 `SendMessage` 交同一个子代理复审，循环直到该子代理判定没有问题；本次新引入与原有旧问题不区分，全部修到没有问题，不交用户挑。本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段，不调用 `mattpocock-skills:domain-modeling`、`superpowers:brainstorming`、`superpowers:writing-plans`、`shared-skills:detailed-design` 或 `criteria-checker`；问题清单只在对话里出，不落盘。

**完成判据**

同一个子代理复审判定全部目标没有问题；本阶段改动已随本阶段结束本地提交（仅本地提交，不推送）。

**补充技能清单**

- mattpocock-skills:writing-for-agents：修复审查问题时改写技能文本，按给模型写文档的写法把关（沿用）
- superpowers:writing-skills：修复审查问题时的写法与部署前自检指引（沿用）

## 依赖关系

- 阶段 1（架构设计）与阶段 2（高层设计）为全局设计判断阶段：均判不适用，各自写结论文档并经用户确认冻结后，开发阶段（阶段 3）才开始本阶段高层处理与实施子阶段流程。
- 阶段 3 是唯一开发阶段，无开发阶段之间的外部依赖。
- `skill-judge` 阶段（阶段 4）依赖全部开发阶段（即阶段 3）完成；`测评` 为「不进行」，不设测评阶段，`skill-judge` 完成后直接进入交付（按用户指示决定是否推送）。

## 范围外

- 测评：不设测评阶段，不做测试设计、更新、落成与跑测；不修改 `evals/` 下任何文件。
- 开发阶段实施子阶段的重审规则（SKILL.md「开发」第 8 条）、阶段 1、2 不适用与改判、首次冻结的技术检查：不在本次范围。
- `GLOSSARY.md`、`checks/`、其它技能与判据：不在本次范围。
- 其它工作的未提交改动：不纳入本需求各阶段提交。
- 推送到远端（`git push`）与创建 PR：本流程各阶段只做本地提交，何时推送由用户决定。
