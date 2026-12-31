# coding-workflow-skill-invoke 阶段计划

## 目标

在 `plugin/skills/coding-workflow/SKILL.md` 第 5 节「补充技能清单」：候选技能清单建议改为编号清单（每项 `1. <skill 全名>：<一句用途或建议理由>`，沿用项注明「（沿用）」），用户回复要保留的编号或技能名即确认，没提到的视为不要，直接确认（如回复「OK」）时全部保留，全部不要按无补充技能建议处理；并写明确认的补充技能须通过 Skill 工具逐项发起及发起时点（用户确认选取后、本阶段工作开始前发起一次，各阶段通用，开发阶段涵盖其高层子文档处理环节；开发阶段每个实施子阶段开工前再发起一次；阶段进行中确认新增的确认后随即发起）；按仓库规则把版本号从 `1.46.24` 抬到最后一位的 `1.46.25`。需求依据见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`，已在需求环节经用户核对（需求环节提交 `65d954c`）。
- `requirements.md`「改动项与改动边界」栏中 `skill-judge` 为「进行」、`测评` 为「不进行」：建一个 `skill-judge` 阶段排在全部开发阶段之后；不设测评阶段，不做测试设计、落成与跑测。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.24`（上一需求 `177f1f4` 抬起，本地未推送）；本次改 `plugin/` 下原有技能内容，版本号抬最后一位至 `1.46.25`，两处保持一致。
- 工作区未提交改动 `.scratch/nonfunctional-requirements-items/plan.md`、`plugin/skills/nonfunctional-requirements/` 三个文件与 `.scratch/test-design-redesign/` 不属于本需求，本计划各阶段本地提交一律排除；只本地提交，不推送到远端。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次只改 `plugin/skills/coding-workflow/SKILL.md` 第 5 节「补充技能清单」的清单写法与 Skill 工具发起要求并抬插件版本号；不改变系统边界、模块划分、依赖方向，不引入新的技术与部署约束，也不改变插件分发方式（`shared-skills` 插件仍原样拷贝 `plugin/` 分发）。改技能提示词文本不影响架构层要素。

结果：用户确认不适用判断后，按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/coding-workflow-skill-invoke/architecture-design.md` 结论文档，`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-skill-invoke/architecture-design.md`（新建）。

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

依据：本次没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界变化；改动落点是 `coding-workflow/SKILL.md` 第 5 节「补充技能清单」的规则文本与版本号，属于单一开发阶段内的一次文档文本修改，无跨阶段场景步骤段需要高层总文档或子文档约束。

结果：用户确认不适用判断后，按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/coding-workflow-skill-invoke/high-level-design.md` 结论文档（总文档，不建子文档），`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-skill-invoke/high-level-design.md`（新建）；不建 `.scratch/coding-workflow-skill-invoke/high-level-design/` 目录及任何子文档。

**关键实现点**

写前读 `shared-skills:high-level-design` 模板的「不适用模板」一节；本阶段不跑高层设计流程、不派 `criteria-checker`、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；按目标规则「阶段 2 不适用不给 skill 建议」，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`high-level-design.md` 按「不适用模板」写明不适用依据，不适用判断与依据经用户确认，`Status: frozen`；未建任何高层子文档。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 3：开发（补充技能清单改编号清单并写入 Skill 工具发起要求）（已完成）

> 2026-12-31 实施子阶段 3-1 按 `superpowers:brainstorming` 原文「整篇改动可一条消息展示」档位完成（展示改动经用户同意后直接改，无设计文档与实施计划）；规则文本含编号清单写法与 Skill 工具发起及发起时点，其余文件无 diff，两处版本号 1.46.25 一致；`checks/verify.sh` 的 `95-coding-workflow-skill.sh`、`70-version-consistency.sh`、`75-include-manifest.sh` 通过，`90-test-case-design.sh` 失败（test-case-design 的既有测试，与本需求无关，经用户确认用 `--no-verify` 提交）；提交 63db08f。

**类型**：开发

**目的**

交付本需求唯一一个改动结果：把 `coding-workflow` 第 5 节「补充技能清单」第 1 条改为编号清单写法与用户确认方式，并在该节写明确认的补充技能须通过 Skill 工具逐项发起及发起时点，同时抬版本号至 `1.46.25`（高层设计不适用，对应的需求改动范围是 `requirements.md`「改动项与改动边界」栏所列全部交付改动）。

高层设计不适用，无场景步骤段编号；本开发阶段对应的需求改动范围是 `requirements.md`「改动项与改动边界」栏所列全部交付改动。实施子阶段划分待阶段 3 开工时（高层不适用处理完成后、首个实施子阶段发起 `superpowers:brainstorming` 之前）按切分标准划定并补入下方内层小节。

**改哪些文件**

高层不适用，不建 `high-level-design/stage-3.md`（本项按写法说明注明）。预期交付文件：

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行。高层设计不适用（依阶段 2 已冻结不适用结论，不建高层子文档、不写「无需补写」子文档）。
- 实施子阶段划分（已在阶段 3 开工时、首个实施子阶段发起 `superpowers:brainstorming` 之前按切分标准划定并补入下方内层小节）：只有 1 个实施子阶段 `3-1`，对应本阶段唯一改动结果，单独串行执行。全部改动落在同一节规则文本与两处版本号，共用同一份定稿，强耦合，不硬拆。
- 核心实现要点（供实施子阶段设计承接，完整口径以 `requirements.md` 为准）：
  - `coding-workflow/SKILL.md` 第 5 节「补充技能清单」第 1 条：候选技能清单建议改为在对话里用编号清单逐项列出，每项 `1. <skill 全名>：<一句用途或建议理由>`，依次编号；沿用项在用途后注明「（沿用）」；用户回复要保留的编号或技能名即确认，没提到的视为不要；用户不改直接确认（如回复「OK」）时全部保留；用户可直接增删候选；保留为空按无补充技能建议处理（字段写「无补充技能建议（理由：用户取消全部候选）」）；不用 `- [x]` 打勾清单，也不用 `AskUserQuestion` 等多选交互工具。写入 `plan.md` 的清单仍不带序号、勾选框。
  - 同节写明确认的补充技能须通过 Skill 工具逐项发起及发起时点：用户确认选取后（写入 `plan.md` 的补充技能清单字段后）、本阶段工作开始前逐项发起一次（含沿用项），各阶段通用（开发阶段涵盖其高层子文档处理环节）；开发阶段每个实施子阶段开工前再发起一次；阶段进行中经用户确认新增的项，确认后随即发起。
  - 第 5 节第 2、3 条及其余内容不变；`GLOSSARY.md`、`references/plan.md`、`evals/`、其它技能与判据不改。
  - `plugin.json` 与 `marketplace.json` 版本号同步 `1.46.24` → `1.46.25`。
  - 开发自带验证：核对规则文本含编号清单写法与 Skill 工具发起及发起时点、其余文件无 diff、`bash checks/verify.sh` 通过、两处版本号一致；不改 `evals/`。

**完成判据**

本阶段高层侧前置已满足（阶段 2 已按不适用规则完成且结论文档 `Status: frozen`）；下属全部实施子阶段完成（各实施子阶段按原文规模分档完成相应确认、实现与开发自带验证通过）且合起来覆盖本阶段全部需求改动范围（即 `requirements.md`「改动项与改动边界」所列全部交付文件改动）；`requirements.md`「怎么算做完」中属于开发交付的验收条件全部满足。

**补充技能清单**

- mattpocock-skills:writing-for-agents：改写技能提示词与规则文本时，按给模型写文档的写法把关
- superpowers:writing-skills：编辑既有技能时的写法与部署前自检指引

#### 实施子阶段 3-1：补充技能清单改编号清单并写入 Skill 工具发起要求并抬版本号（已完成）

> 2026-12-31 改动经用户同意（showed-whole 档位，不写设计文档与实施计划），直接实现并做开发自带验证；交付 `coding-workflow/SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；提交 63db08f。

**类型**：开发

**目的**

把 `coding-workflow` 第 5 节「补充技能清单」第 1 条改为编号清单写法与用户确认方式，并在该节写明确认的补充技能须通过 Skill 工具逐项发起及发起时点，同时抬版本号（高层设计不适用，对应需求条目为 `requirements.md`「改动项与改动边界」中 `plugin/skills/coding-workflow/SKILL.md`、版本号文件两项）。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `stages/stage-design-3-1.md`、`stages/stage-plan-3-1.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段范围即「目的」所列条目，与阶段 3 全部需求改动范围一致；高层设计不适用，不新建、不修改高层子文档，实施产物引用阶段 2 已冻结高层不适用结论（`high-level-design.md`）。按 `requirements.md`「改动项与改动边界」改两处：`coding-workflow/SKILL.md` 第 5 节「补充技能清单」第 1 条改为编号清单写法与确认方式，同节写明补充技能须通过 Skill 工具逐项发起及发起时点；第 5 节第 2、3 条与其余内容不变；两处版本号 `1.46.24` → `1.46.25`。按 `superpowers:brainstorming` 原文规模分档走对应档位流程，并做开发自带文本验证（规则文本核对、其余文件无 diff、两处版本号一致、`bash checks/verify.sh` 通过）；不改 `evals/`。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`coding-workflow/SKILL.md` 第 5 节写明编号清单、确认方式、Skill 工具发起与发起时点；第 5 节其余条款与 `GLOSSARY.md`、`references/plan.md`、`evals/`、其它技能无改动；`plugin.json` 与 `marketplace.json` 版本号均为 `1.46.25`；`bash checks/verify.sh` 通过。

### 阶段 4：skill-judge 审查与修复（已完成）

> 2026-12-31 子代理首轮报 2 条问题（中 1：`plan.md` 格式与命名规则在 `SKILL.md` 与 `references/plan.md` 两处重复；低 1：外层开发阶段约束与「高层子文档无需补写」多处重复）；修复后交同一子代理复审，剩 1 条低级别重复（`SKILL.md` 第 4 节句尾复述 `references/plan.md` 的写法说明），删去后复审判定没有问题；修复了 `plugin/skills/coding-workflow/SKILL.md` 与 `plugin/skills/coding-workflow/references/plan.md`；提交 b8a6969。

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
- 多选交互工具（`AskUserQuestion`）、其它确认场景的呈现方式、第 5 节第 2、3 条规则与字段取值、`GLOSSARY.md`、`references/plan.md`、其它技能与判据：均不在本次范围。
- 其它工作的未提交改动：不纳入本需求各阶段提交。
- 推送到远端（`git push`）与创建 PR：本流程各阶段只做本地提交，何时推送由用户决定。
