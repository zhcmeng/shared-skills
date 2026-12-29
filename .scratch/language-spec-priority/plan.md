# language-spec-priority 阶段计划

## 目标

把 `coding-workflow` 的语言判据环节改为「项目自己的编码规范类技能优先，`shared-skills:language-idioms` 只在没有时保底」：需要语言判据时，当前可用技能里与当前项目或目标语言相关的编码规范类技能（一个或多个）整体优先；引用写 `<技能名> <条目名或小节名>`；`criteria-checker` 技术检查与报告格式同步切换，对方规范文件形制不被它识别时不硬交、由主模型按该规范核对并在派单里说明。同步改 `coding-workflow/SKILL.md`、`coding-workflow/references/criteria-checker-dispatch.md`、`plugin/agents/criteria-checker.md`、三个设计技能的语言判据分界与 `detailed-design/references/criteria.md` 判据 5、6、15、`language-idioms/SKILL.md`，交付前抬插件版本号最后一位。需求见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 Status 都是 `ready`；「改动项与改动边界」栏里 `skill-judge` 为「进行」、`测评` 为「不进行」。
- 本次是技能类需求，改动落在五个技能包（`coding-workflow`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`）与 agent 提示词 `plugin/agents/criteria-checker.md`，均为 skill-judge 目标；`plan.md` 里建一个 `skill-judge` 阶段，排在全部开发阶段之后；`测评` 为「不进行」，不设测评阶段。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.18`，交付前一起抬最后一位（`1.46.19`）。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 2026-12-29 结论文档 [architecture-design.md](architecture-design.md) 按「不适用模板」写五项依据、`Status: frozen`，用户确认；提交 e704e85。

**类型**：架构设计

**目的**

判断：不适用。依据：本次只改技能包里的规则文本、判据与 agent 提示词（`coding-workflow`、三个设计技能、`language-idioms`、`criteria-checker`），不新增或改动软件系统的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

结果：按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/language-spec-priority/architecture-design.md`，用户确认后 `Status` 为 `frozen`。

**改哪些文件**

`.scratch/language-spec-priority/architecture-design.md`（新建）。

**关键实现点**

按模板的「不适用模板」写：正文只写「本层不适用」与五项依据表（系统边界、模块划分、依赖方向、变化范围、技术与部署约束），`Status` 照 `draft` → `frozen` 走；用户确认后冻结，不要求技术检查；不调用 `mattpocock-skills:domain-modeling`，不派 `criteria-checker` 或 builder check。

**完成判据**

`architecture-design.md` 存在、五项均标「不适用」并写明依据，`Status` 为 `frozen`（用户确认后）。

### 阶段 2：高层设计（全局）（已完成）

> 2026-12-29 结论文档 [high-level-design.md](high-level-design.md) 按「不适用模板」写四项依据、`Status: frozen`，用户确认；提交 e704e85。

**类型**：高层设计

**目的**

判断：不适用。依据：本次没有跨组件、跨模块的完整场景数据流、通信协议、持久化或事务边界；改的是技能文档里的规则文本、判据与 agent 提示词。

结果：按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/language-spec-priority/high-level-design.md`，用户确认后 `Status` 为 `frozen`。

**改哪些文件**

`.scratch/language-spec-priority/high-level-design.md`（新建）。

**关键实现点**

按模板的「不适用模板」写：正文只写「本层不适用」与四项依据表（场景数据流、通信协议、持久化、事务边界），不画图；`Status` 照 `draft` → `frozen` 走；用户确认后冻结，不要求技术检查。

**完成判据**

`high-level-design.md` 存在、四项均标「不适用」并写明依据，`Status` 为 `frozen`（用户确认后）。

### 阶段 3：语言判据来源改为编码规范类技能优先（已完成）

> 2026-12-29 按 `stages/stage-plan-3.md` 执行完 5 个任务，本阶段结束的本地提交。结果：改 `coding-workflow/SKILL.md` 六处（流程图三处、第 5 节开头、各阶段通用规则第 5 条、开发第 1 条）、`coding-workflow/references/criteria-checker-dispatch.md` 第 11 行、`plugin/agents/criteria-checker.md` 第 63、67 行、三个设计技能 `SKILL.md` 的分界段、`detailed-design/references/criteria.md`（总则与判据 5、6、15）、`language-idioms/SKILL.md`「怎么用」、两处版本号 `1.46.18` → `1.46.19`；设计检查 `criteria-checker` 判据核对通过、builder check 无问题；全阶段审阅 Critical 0、Important 0、Minor 2（deferred）；`bash checks/verify.sh` 全部通过。

**类型**：开发

**目的**

落地 `requirements.md`「范围内」与「改动项与改动边界」全部规则：语言判据来源改为「当前可用技能里与当前项目或目标语言相关的编码规范类技能（一个或多个）整体优先，没有才用 `shared-skills:language-idioms` 保底」；引用写 `<技能名> <条目名或小节名>`；`criteria-checker` 技术检查同步切换（对方规范文件形制不被它识别时不硬交，由主模型按该规范核对并在派单里说明）；`language-idioms` 自身写明保底定位。设计文档：`stages/stage-design-3.md`；实施计划：`stages/stage-plan-3.md`（按 `superpowers:brainstorming` 原文的规模分档决定写不写、做不做技术检查与实施计划）。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`（流程图三处、第 5 节开头「六门编码指导技能」、各阶段通用规则第 5 条、开发第 1 条）。
- `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`（派单一节第 11 行）。
- `plugin/agents/criteria-checker.md`（返回格式与禁令里 `language-idioms` 的两处写法）。
- `plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`（「与其它技能的分界」里的语言判据来源）。
- `plugin/skills/detailed-design/references/criteria.md`（判据 5、6、15）。
- `plugin/skills/language-idioms/SKILL.md`（「怎么用」写明保底定位）。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`（版本号 `1.46.18` → `1.46.19`）。
- `.scratch/language-spec-priority/stages/stage-design-3.md`、`stages/stage-plan-3.md`（按 `superpowers:brainstorming` 原文分档写或不写）。

**关键实现点**

- 按 `superpowers:brainstorming` 原文的规模分档走开发流程，配 `shared-skills:detailed-design`；语言判据按本次新规则取用（有项目自己的编码规范类技能时优先，否则 `shared-skills:language-idioms`）。写了设计文档的档位走 `mattpocock-skills:domain-modeling`、技术检查（按原文分档）与用户批准后，用 `superpowers:writing-plans` 写实施计划并执行。
- 改 `coding-workflow/SKILL.md`：流程图三处「按需读 shared-skills:language-idioms 的条目」、第 5 节开头六门编码指导技能的表述、各阶段通用规则第 5 条（语言判据依据：优先用当前可用、与当前项目或目标语言相关的编码规范类技能，没有才读 `shared-skills:language-idioms`；引用写 `<技能名> <条目名或小节名>`）、开发第 1 条；把编码规范类技能优先与 `language-idioms` 保底的规则写清楚，流程图与各处一致；其余规则不动。
- 改 `coding-workflow/references/criteria-checker-dispatch.md` 第 11 行：对方有编码规范类技能时把对方的规范文件随本层 `criteria.md` 一并给出；没有才给 `language-idioms` 参考文件；对方规范文件格式不是 `criteria-checker` 的两种形制之一时不硬交，由主模型按该规范核对并在派单里说明。
- 改 `plugin/agents/criteria-checker.md`：第 63 行「判据来自 `language-idioms` 的条目时写 `判据：language-idioms <条目名>`」改为「判据来自语言规范类技能的条目时写 `判据：<技能名> <条目名>`」；第 67 行禁令里的 `language-idioms` 改为语言规范类技能。
- 改三个设计技能的分界段与 `detailed-design/references/criteria.md` 判据 5、6、15：把「语言惯例归 `language-idioms`」改为「编码规范类技能（当前项目有就优先用，没有才用 `language-idioms`），引用时写 `<技能名> <条目名或小节名>`」。
- 改 `language-idioms/SKILL.md` 的「怎么用」：当前项目有自己的编码规范类技能时优先用对方的，本技能只作没有时的保底。
- 完成后按 `coding-workflow` 总则做本地提交（阶段结束一次提交）；`evals/` 不改。

**完成判据**

- `requirements.md`「范围内」「改动项与改动边界」各项在五类位置都有对应条文，各处口径一致。
- 在 `plugin/` 下搜 `language-idioms`，没有仍把它当唯一语言判据来源的表述。
- `bash checks/verify.sh` 通过。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号均为 `1.46.19` 且一致。
- `evals/` 与本次范围外的技能、规则文件未被改动。

### 阶段 4：skill-judge 审查与修复（已完成）

> 2026-12-29 同一个通用子代理按 `shared-skills:skill-judge` 审查五个技能包（`coding-workflow`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`）与 agent 提示词 `plugin/agents/criteria-checker.md`，共三轮：第一轮报中 4、低 5；第二轮报中 1（本次修复新引入）、低 1；第三轮六个目标均报没发现问题。主代理按清单修复：`skill-judge` 不触发时 `requirements.md` 的 `skill-judge` 项写「不触发」、缺省按「进行」只在触发时适用；skill-judge 派单、复审、结束条件与判据适用只留在 `references/skill-judge-dispatch.md`，正文与他处改为指向；通用规则第 1 条与 ②档另派去掉与 `references/criteria-checker-dispatch.md`、high-level 判据重复的展开；外部技能名写全名；写死的判据条数编号改为条目名；`architecture-design` 与 `language-idioms` 的 `description` 补反向边界与保底条件；`high-level-design`「怎么用」补依据文档清单；`language-idioms` 版本低于最低支持版本时停在说明；`criteria-checker` 判据行改为 `<技能名> <条目名或小节名>`。`bash checks/verify.sh` 全部通过，五个技能包 `check_links.py` 无坏链。

**类型**：skill-judge

**目的**

对本次涉及的目标（`plugin/skills/coding-workflow/`、`plugin/skills/architecture-design/`、`plugin/skills/high-level-design/`、`plugin/skills/detailed-design/`、`plugin/skills/language-idioms/` 五个技能包与 agent 提示词 `plugin/agents/criteria-checker.md`）按 `shared-skills:skill-judge` 判据审查，修到没有问题。

**改哪些文件**

按子代理问题清单需要修复的目标文件（上述五个技能包与 `plugin/agents/criteria-checker.md`）；不新建设计文档、实施计划或报告文件。

**关键实现点**

按第 5 节 skill-judge 段与 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 执行：用 `Agent` 工具派一个 `general-purpose` 子代理负责全部目标，子代理用 Skill 工具加载 `shared-skills:skill-judge` 按七个组全查（技能包）与对应条目（agent 提示词）出问题清单，只读不改；主代理按清单修复后用 `SendMessage` 给同一个子代理复审，循环直到该子代理判定没有问题。审出的问题全部修到没有问题（本次新引入与原有旧问题不区分，不交用户挑）。本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段；问题清单在对话里出，不落盘。

**完成判据**

同一个子代理复审后判定五个技能包与 `criteria-checker` 提示词按 skill-judge 判据没有问题。

## 依赖关系

- 阶段 1 → 阶段 2：高层设计（或它的不适用结论文档）以架构结论为前置；两者均按「不适用」分支由用户确认冻结。
- 阶段 1、2 → 阶段 3：全局结论（不适用结论与需求基线）是开发阶段的输入。
- 阶段 3 → 阶段 4：`skill-judge` 阶段在全部开发阶段完成后执行。
- `测评` 为「不进行」，不设测评阶段。

## 范围外

与 `requirements.md`「范围外」一致：不改对方的编码规范类技能；不改 `language-idioms/references/erlang.md` 的条文字句；不把规则文件或项目文档当作对方的开发规范来源；不改设计技能与 `criteria-checker` 除语言判据来源以外的规则；不改 `evals/`；不做测评；不改与语言判据来源无关的技能与规则；不回溯改写已有项目的流程产物。
