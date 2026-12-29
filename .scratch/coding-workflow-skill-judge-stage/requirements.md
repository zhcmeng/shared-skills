# 需求：coding-workflow 的 skill-judge 后置阶段与每阶段提交版本规则

## Status

ready

2026-12-27 用户核对通过，状态改为 `ready`；同日回答 `skill-judge`：不进行；测评：不进行。同日需求变更：并入「每个阶段处理完后提交一次版本」的通用规则（决策票 05），退回 `needs-info`。2026-12-28 用户核对通过，恢复 `ready`。

## 范围内

| 项 | 内容 |
|:---|:---|
| 目标范围 | 本次改动落在以下任一类文件上，即为 skill-judge 的目标：<br>① 技能包：`plugin/skills/<技能>/` 内影响模型使用的文件（`SKILL.md`、`references/`、`scripts/`、`assets/` 与正文要求读取的其它文件；只排除 `README.md`）；一个包内文件合在一起作为一个目标。<br>② 规则文件：`plugin/rules/` 与 `.claude/rules/` 下的规则文件。<br>③ agent 提示词：`plugin/agents/*.md`。<br>`plugin/hooks/`、普通代码、文档（`docs/` 等）不算。 |
| 触发判断 | 需求环节核对「改动项与改动边界」时，判断本次改动是否落在上述目标上。有即触发本规则，只约束涉及目标的部分，同一需求里的其它改动照原流程。只改技能包内 `README.md`、删除技能、不落在目标上的改动不触发。不再使用「技能类需求」判断与叫法；判断在需求级做一次，不按阶段重判。 |
| 询问是否进行 skill-judge | 触发后询问一次「本次是否进行 skill-judge」，选项「进行」（默认）与「不进行」；用户没明确回答按「进行」。回答写进 `requirements.md` 的「改动项与改动边界」栏（项名 `skill-judge`，值明确写「进行」或「不进行」）。「进行」→ 在 `plan.md` 建一个 `skill-judge` 阶段；「不进行」→ 不建该阶段、不读 skill-judge 判据、设计与实施时不按判据改，记入 `requirements.md` 的范围外。 |
| 阶段数量与跳过 | 只新增一个 `skill-judge` 阶段，本次全部目标（技能包、规则文件、agent 提示词）都在这一个阶段里审、修、复审；不按目标拆阶段、不逐目标确认、不按目标跳过某一个（一刀切：按上面的询问答「进行」或「不进行」）。 |
| 阶段类型 | `plan.md` 阶段类型取值从五个改为六个，新增 `skill-judge`，与调用的技能 `shared-skills:skill-judge` 同名。类型判断规则补一条：涉及三类 skill-judge 目标的审查与修复阶段标 `skill-judge`，不归「开发」（该阶段修复时会改动这些文件，类型仍标 `skill-judge`）。 |
| 阶段顺序与依赖 | 排在全部开发阶段完成之后、测评阶段之前（全部开发阶段 → `skill-judge` 阶段 → 测评阶段，后两个按是否进行）。`skill-judge` 阶段依赖全部开发阶段；测评阶段依赖 `skill-judge` 阶段（答「不进行」时直接依赖全部开发阶段）。 |
| 阶段执行 | 用 `Agent` 工具派一个通用子代理（`subagent_type: "general-purpose"`），一个阶段只派一个，负责全部目标。子代理用 Skill 工具加载/触发 `shared-skills:skill-judge`，按它的评估用法与报告格式对全部目标出问题清单，只读不改文件。主代理按问题清单修复；修完用 `SendMessage` 给同一个子代理，说明修了什么，请它重读目标复审（报剩余问题与新引入的问题）；循环直到同一个子代理判定没有问题。阶段完成判据就是这一条。 |
| 问题范围 | 审出的问题全部修到没有问题：本次改动新引入的问题与目标原有的旧问题不区分，不交用户挑；原「未挑中的旧问题只记录、记入范围外」规则取消。所有目标合在一个阶段、由同一个子代理反复复审，跨目标的影响也由复审覆盖。 |
| 判据适用 | 同一套 skill-judge 判据：技能包按七个组全查；规则文件与 agent 提示词只查能对上的条目（知识差、流程、边界、完成、精简、一致、结构、术语等）；没有 frontmatter 不算问题；技能包专属条目不适用不查。派单时告诉子代理每个目标的类型（技能包 / 规则文件 / agent 提示词）。 |
| 派发提示词文件 | 新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`，写清第一轮派单提示词（目标清单含路径与目标类型、让子代理用 Skill 工具触发 `shared-skills:skill-judge`、按报告格式出问题清单、只读不改文件）、主代理修复后用 `SendMessage` 给同一个子代理的复审消息、结束条件（同一个子代理复审判定没有发现问题）。 |
| 阶段规则 | 不写设计文档、不写实施计划、不做技术检查、不设状态字段（不调用 domain-modeling、brainstorming、writing-plans）。第 5 节新增「skill-judge」一段写这些规则，不套第 5 节「其它」段的「直接执行」写法。 |
| 删掉的旧规则 | 删除：需求环节「修改已有技能：按判据核对现状、出问题清单，交用户挑选本次要修的问题」；「设计与实施时按判据改」；「新增技能：设计或实施前按创建用法创建、草稿落盘后按判据自查」；第 4 节「交付前复查」整条与第 3 节总流程图「交付前复查」段。保留的只有上面「询问是否进行 skill-judge」这一处。 |
| 测评（`shared-skills:test-case-design`） | 维持需求环节问一次「本次是否进行测评」（进行 / 不进行）；测评阶段本身不变，顺序移到 `skill-judge` 阶段之后（进行时）；不按测试项或目标「跳过某一个」。 |
| 改动落点 | `plugin/skills/coding-workflow/SKILL.md`：第 1 节适用范围的相关句子；第 3 节总流程图；第 4 节需求环节第 9 条改写、第 10 条保持、「写 `plan.md`」一条改阶段类型与顺序、删「交付前复查」整条；第 5 节新增「skill-judge」段。另改 `plugin/skills/coding-workflow/references/plan.md` 第 11 行的阶段类型骨架，新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`，并抬 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处版本号。 |
| 提交版本通用规则 | 每个阶段处理完后做一次本地版本提交（`git commit`）：必须提交，提交哪些文件由模型判断（不是判断是否需要提交）；本次需求 `.scratch/<effort>/` 下的地图（`map.md`）、决策票（`issues/`）与其它需求产物属于需求的一部分，不得遗漏。提交信息写清做了什么、为什么，不加 AI 署名。只本地提交，不推送；不新增校验步骤（现有推送前跑 `checks/verify.sh` 照旧）。规则写进 `SKILL.md` 第 4 节总则，不指定具体阶段；不新增阶段类型、不改流程图与 `plan.md` 阶段结构。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 本次需求的 skill-judge | 用户 2026-12-27 回答「不进行」：不读 `shared-skills:skill-judge` 的判据、不出问题清单、不挑旧问题、不建 `skill-judge` 阶段、设计与实施时不按判据改。 |
| 本次需求的测评 | 用户 2026-12-27 回答「不进行」：不设测评阶段，不做测试设计、落成与跑测；不改 `evals/`。 |
| `shared-skills:skill-judge` 技能本身 | 不改 `plugin/skills/skill-judge/SKILL.md`；只调用它的判据与评估用法。 |
| 其它技能与配置 | 不改 `plugin/skills/test-case-design/`、`plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、第三方 `superpowers` 与 `mattpocock-skills` 技能。 |
| 其它文件 | `plugin/hooks/`、普通代码、文档（`docs/` 等）不算 skill-judge 目标；不改 `evals/`、`checks/`、`tests/`、`plugin/rules/`。 |
| 按目标建多个阶段 / 逐目标确认 / 跳过某一个 | 不按目标拆阶段、不逐目标确认要不要、不按目标或测试项「跳过某一个」。 |
| 「技能类需求」概念 | 不再使用这个词与对应判断。 |
| 旧规则 | 不保留需求环节现状核对与旧问题挑选、交付前复查、设计与实施按判据改、新增技能按创建用法创建。 |
| 提交阶段类型与流程图 | 不新增「提交」阶段类型、不改第 3 节总流程图、不改 `plan.md` 阶段结构；只加一条通用规则。 |
| 推送与提交前校验 | 提交只做本地 `git commit`，不 `git push`；不新增提交前校验步骤。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 需求改动落在三类目标上 | 需求环节核对「改动项与改动边界」时发现改动落在技能包、规则文件或 agent 提示词上 → 询问一次是否进行 skill-judge（默认进行）。 |
| 答「进行」skill-judge 且改动落在目标上 | 写 `plan.md` 时在全部开发阶段之后、测评阶段之前建一个 `skill-judge` 阶段。 |
| 全部开发阶段完成 | 进入 `skill-judge` 阶段：派一个通用子代理触发 `shared-skills:skill-judge` 审全部目标 → 主代理修复 → 同一子代理复审，直到没有问题。 |
| 需求答「不进行」skill-judge 或改动不落在目标上 | 不建 `skill-judge` 阶段；后续照原流程，测评（若进行）直接依赖全部开发阶段。 |
| 需求答「进行」测评 | 测评阶段在 `skill-judge` 阶段之后设（未建 `skill-judge` 阶段时直接排在全部开发阶段之后）。 |
| 每个阶段处理完 | 做一次本地 `git commit`：模型判断提交哪些文件；本次需求 `.scratch/<effort>/` 的地图、决策票与其它需求产物不得遗漏。 |

## 核心流程

```mermaid
flowchart TD
  开始["需求环节核对改动项与改动边界"] --> 判断{"改动落在技能包、规则文件或 agent 提示词上？"}
  判断 -->|"否"| 不触发["不触发：不询问是否进行 skill-judge，照原流程"]
  判断 -->|"是"| 问{"询问一次：本次是否进行 skill-judge（默认进行）"}
  问 -->|"不进行"| 不建["不建 skill-judge 阶段，记入范围外"]
  问 -->|"进行"| 建["写 plan.md：全部开发阶段之后建一个 skill-judge 阶段"]
  建 --> 开发["全部开发阶段完成"]
  不建 --> 开发
  开发 --> 审["派一个通用子代理触发 shared-skills:skill-judge，对全部目标出问题清单"]
  审 --> 修["主代理修复"]
  修 --> 复审["同一个子代理复审"]
  复审 --> 过{"复审判定没有问题？"}
  过 -->|"否"| 修
  过 -->|"是"| 阶段完成["skill-judge 阶段完成"]
  阶段完成 --> 测评{"本次需求是否进行测评？"}
  测评 -->|"是"| 测["测评阶段"]
  测评 -->|"否"| 交付["交付"]
  测 --> 交付
```

提交版本通用规则作用于每个阶段处理完之后（不改变上面的阶段流程）：

```mermaid
flowchart TD
  阶段完["任一阶段处理完"] --> 提交["本地 git commit：模型判断提交哪些文件；本次需求 .scratch/<effort>/ 的地图、决策票与产物不得遗漏"]
  提交 --> 继续["照原流程继续"]
```

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 需求来源 | `.scratch/coding-workflow-skill-judge-stage/map.md` 与五张决策票（`issues/01-targets-and-trigger.md` 至 `05-stage-commit.md`）的 `## Answer` 为唯一来源。 |
| 目标范围 | 技能包（`plugin/skills/<技能>/` 内影响模型使用的文件，只排除 `README.md`）、规则文件（`plugin/rules/`、`.claude/rules/`）、agent 提示词（`plugin/agents/*.md`）。 |
| 待改文件 | `plugin/skills/coding-workflow/SKILL.md`（第 1、3、4、5 节相关段落与第 4 节总则）；`plugin/skills/coding-workflow/references/plan.md`（阶段类型骨架）；新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处版本号。 |
| 运行时输入 | 本需求没有输入。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| skill-judge 目标判断 | 改动落在 skill-judge 目标上：技能包 `plugin/skills/coding-workflow/`（`SKILL.md`、`references/plan.md` 与新增的 `references/skill-judge-dispatch.md`）；未改规则文件与 agent 提示词。`skill-judge`：不进行（用户 2026-12-27 回答）——不读判据、不出问题清单、不建 `skill-judge` 阶段、设计与实施时不按判据改。 |
| 测评 | 不进行（用户 2026-12-27 回答）：不设测评阶段，不做测试设计、落成与跑测；不改 `evals/`。 |
| `plugin/skills/coding-workflow/SKILL.md` | 第 1 节适用范围的相关句子；第 3 节总流程图：需求环节 skill-judge 分支改为按目标判断加一次询问，阶段序列加 `skill-judge` 阶段（全部开发阶段之后、测评阶段之前），删交付前复查段；第 4 节需求环节第 9 条改写（目标判断与一次询问）、第 10 条保持、「写 `plan.md`」一条改阶段类型六类与 `skill-judge` 阶段位置与依赖、删「交付前复查」整条；第 5 节新增「skill-judge」段；全文所有「技能类需求」「交付前复查」「按判据改」「创建用法」「草稿自查」等旧表述一并处理。 |
| 新增派发提示词文件 | `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`：第一轮派单提示词（目标清单含路径与类型、触发 `shared-skills:skill-judge`、按报告格式、只读）、`SendMessage` 复审消息、结束条件。 |
| 提交版本通用规则 | `plugin/skills/coding-workflow/SKILL.md` 第 4 节总则加一条通用规则（每个阶段处理完后本地提交一次版本；模型判断提交哪些文件，本次需求 `.scratch/<effort>/` 的地图、决策票与其它需求产物不得遗漏；提交信息写清做了什么、为什么；不加 AI 署名；不推送）。不新增阶段类型、不改流程图。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致并抬最后一位（1.46.14 → 1.46.15）。 |
| 不改动 | `plugin/skills/skill-judge/SKILL.md`、`plugin/skills/test-case-design/`、`plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、第三方技能、`plugin/hooks/`、普通代码、文档（`docs/` 等）、`evals/`、`checks/`、`tests/`、`plugin/rules/`。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 改动落在三类目标上，答「进行」skill-judge | 需求环节记录「进行」；`plan.md` 在全部开发阶段之后、测评阶段之前建一个 `skill-judge` 阶段；阶段内派一个通用子代理触发 `shared-skills:skill-judge` 对全部目标出问题清单，主代理修复，同一个子代理复审，循环到没有问题；阶段完成。 |
| 改动落在三类目标上，答「不进行」skill-judge | 记录「不进行」；不建 `skill-judge` 阶段，不读判据、不按判据改，记入 `requirements.md` 的范围外。 |
| 改动不落在三类目标上（含只改 `README.md`、删除技能） | 不触发：不询问、不出问题清单、不建阶段，照原流程。 |
| 子代理审出问题 | 本次改动新引入的问题与目标原有的旧问题都修，不区分新旧、不交用户挑；主代理修完由同一子代理复审，直到没有问题。 |
| 目标类型不同 | 技能包按 skill-judge 七个组全查；规则文件与 agent 提示词按适用条目查；没有 frontmatter 不算问题。 |
| 同一需求还有非目标改动 | 只约束涉及目标的部分，其它改动照原流程。 |
| 答「进行」测评 | 测评阶段排在 `skill-judge` 阶段之后；未建 `skill-judge` 阶段时，测评阶段依赖全部开发阶段。 |
| 阶段完成之后 | 有测评且进行时进入测评阶段；否则交付。 |
| 任一阶段处理完 | 做一次本地 `git commit`（必须提交）；模型判断提交哪些文件；本次需求 `.scratch/<effort>/` 的地图、决策票与其它需求产物不得遗漏；不推送、不新增校验步骤。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 子代理无法加载或调用 `shared-skills:skill-judge` | 照总则：直说哪个技能不可用及原因，停止这一步，不静默跳过。 |
| 子代理读不到某个目标文件 | 按 skill-judge 的规则写明未覆盖的文件、不出完整结论；主流程停下并说明。 |
| 需求答「不进行」skill-judge | 不建 `skill-judge` 阶段，不读判据、不按判据改，记入 `requirements.md` 的范围外。 |
| 需求答「不进行」测评 | 不设测评阶段（沿用现行）。 |
| 改动不落在三类目标上（含只改 `README.md`、删除技能） | 不触发：不询问、不建阶段。 |
| 同一需求还有非目标改动 | 只约束涉及目标的部分，其它改动照原流程。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 规则已改 | `plugin/skills/coding-workflow/SKILL.md` 第 1、3、4、5 节按 `coding-workflow-skill-judge-stage` 五张票的 `## Answer` 改好：目标判断与一次询问、六个阶段类型（新增 `skill-judge`）、阶段顺序（全部开发阶段之后、测评阶段之前）、第 5 节「skill-judge」段；全文不再出现「技能类需求」「交付前复查」等旧写法。 |
| 提交规则已写 | `plugin/skills/coding-workflow/SKILL.md` 第 4 节总则有一条通用规则：每个阶段处理完后做本地 `git commit`，模型判断提交哪些文件，本次需求 `.scratch/<effort>/` 的 map、决策票与产物不得遗漏；未新增阶段类型、未改流程图、未改 `plan.md` 阶段结构。 |
| 派发文件已建 | `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 写好第一轮派单提示词、`SendMessage` 复审消息与结束条件。 |
| 类型骨架一致 | `plugin/skills/coding-workflow/references/plan.md` 第 11 行的阶段类型骨架为六类（含 `skill-judge`）。 |
| 未越界 | 范围外列出的文件（`skill-judge`、`test-case-design`、`criteria-checker`、`criteria-checker-dispatch.md`、第三方技能等）未改动；未按目标拆阶段、未逐目标确认。 |
| 版本一致 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号一致（1.46.15）。 |
| 仓库校验 | `bash checks/verify.sh` 通过。 |
| 本次选择已执行 | `skill-judge` 不进行：未建 `skill-judge` 阶段、未出问题清单、未按判据改；测评不进行：未建测评阶段、未跑测、未改 `evals/`。 |
| 用户确认 | 用户确认改后的 `SKILL.md` 与派发文件符合本需求。 |
