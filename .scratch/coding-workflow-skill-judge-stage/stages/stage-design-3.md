# 阶段 3 设计：coding-workflow 的 skill-judge 后置阶段

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；非功能：[nonfunctional-requirements.md](../nonfunctional-requirements.md)（`ready`）。

## Intent and the why

按 `.scratch/coding-workflow-skill-judge-stage` 地图四张票的 `## Answer`，把 `plugin/skills/coding-workflow/SKILL.md` 的 skill-judge 用法从「需求环节按判据核对现状、出问题清单交用户挑」与「交付前复查」改为改动完成后的一个后置阶段：

- 需求环节核对改动是否落在 skill-judge 目标（技能包、规则文件、agent 提示词）上；有就问一次是否进行 skill-judge（默认进行）。
- 答「进行」时在 `plan.md` 建一个 `skill-judge` 阶段（新增第六类阶段类型），覆盖本次全部目标，排在全部开发阶段之后、测评阶段之前。
- 阶段内由通用子代理触发 `shared-skills:skill-judge` 审全部目标，主代理修复，同一子代理复审到没有问题；新旧问题全部修，不交用户挑。
- 删除需求环节的现状核对与旧问题挑选、设计与实施按判据改、新增技能按创建用法创建、交付前复查；不再用「技能类需求」；测评仍在需求环节问一次，排在 `skill-judge` 阶段之后。
- 新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`；两处版本号 1.46.14 → 1.46.15。

## Goals, non-goals, anti-goals

**Goals**

- `plugin/skills/coding-workflow/SKILL.md`：第 1 节适用范围改按三类目标表述；第 3 节总流程图改需求环节分支、加 `skill-judge` 阶段、删交付前复查段；第 4 节需求环节第 9 条改写为目标判断与一次询问（删现状核对、旧问题挑选、按判据改、创建用法、草稿自查），第 10 条去掉「技能类与非技能类」称谓，「写 `plan.md`」一条加 `skill-judge` 阶段与六类阶段类型，删「交付前复查」整条；第 5 节新增「skill-judge」段并更新「其它」段；第 6 节产物删掉旧问题挑选的表述。
- `plugin/skills/coding-workflow/references/plan.md`：第 11 行阶段类型骨架加 `skill-judge`。
- 新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`：第一轮派单提示词、`SendMessage` 复审消息、结束条件。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`：版本号 1.46.14 → 1.46.15，两处一致。

**设计范围**（判据 1）

本次设计的是 `plugin/skills/coding-workflow/SKILL.md` 的文字改动、`plugin/skills/coding-workflow/references/plan.md` 第 11 行的类型骨架、新增的 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`，以及两处版本号。`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有场景与步骤可对应；这是技能文本改动，没有代码模块、接口与数据结构。

**Non-goals**

- 不改 `plugin/skills/skill-judge/SKILL.md`：只调用它的判据与评估用法。
- 不改 `plugin/skills/test-case-design/`、`plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、第三方 `superpowers` 与 `mattpocock-skills` 技能。
- 不改 `plugin/hooks/`、普通代码、文档（`docs/` 等）、`evals/`、`checks/`、`tests/`、`plugin/rules/`。
- 不按目标拆多个 `skill-judge` 阶段、不逐目标确认、不按目标或测试项「跳过某一个」。
- 不建 `skill-judge` 阶段与测评阶段（本次需求 `skill-judge` 与测评均「不进行」）。

**Anti-goals**

- 保留需求环节的按判据核对现状、出问题清单、挑旧问题，或保留交付前复查。
- 让 `skill-judge` 阶段写设计文档、写实施计划、做技术检查或调 `criteria-checker`/builder check。
- 在页面或链接里引用不存在的文件路径；引入新的技能或 agent。
- 改动范围外文件。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 是「本层不适用」的 `Status: frozen` 结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接；本设计不修改全局设计文档。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 是 `ready` 的不适用结论文档，五类约束均无适用条目，无需应对。
- 需求与四张票是唯一依据（`.scratch/coding-workflow-skill-judge-stage/requirements.md`、`issues/01`–`04` 的 `## Answer`）；本设计不补需求。
- 引用 `shared-skills:skill-judge` 的判据与评估用法，不重抄它的报告规则与审查条目。
- 判据 14（只写意图，模式写代价）：文中不出现模式名或设计手法名。
- 判据 15（层级分界）：不补需求、不改全局设计、不写别层内容、不写函数体与测试代码。
- 行号：以下行号均指改动前的 `plugin/skills/coding-workflow/SKILL.md`（1.46.14）。

## Approaches

**做法 A（采用）**：照四张票改 `plugin/skills/coding-workflow/SKILL.md` 的相关段落，新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`（照 `criteria-checker-dispatch.md` 的位置先例），抬两处版本号。流程规则归 `coding-workflow`，派单细则归它自己的 `references/`。

**做法 B（不采用）**：把 `skill-judge` 阶段的规则写进 `skill-judge/SKILL.md`，或单独新增一个技能承载。票 04 定不改 `skill-judge` 技能；阶段类型、顺序、跳过都属于 `coding-workflow` 的流程规则，写在它自己身上。

**做法 C（不采用）**：保留需求环节的现状核对/旧问题挑选与交付前复查，只追加一个阶段。票 01、04 明确删除旧规则，避免同一套判据在改动前后判两次。

## The parts of the how they decided, as they decided them

**接口**

不适用。判据 3（公开接口清单）、判据 4（输入输出契约）、判据 5（错误表达）、判据 6（并发安全）、判据 7（接口宽度）不适用：本次改的是技能文本与一份派发参考文件，没有代码接口、公开符号或跨模块调用。

**数据结构与状态**

不适用。判据 8（数据结构）、判据 9（状态与转换）不适用：没有编程语言的数据结构与状态机；`Status` 字段的取值规则不改。

**处理逻辑与错误**

判据 10（算法与判断顺序）——实施顺序：

1. 改 `SKILL.md` 第 12 行「适用范围」。
2. 改第 3 节总流程图的需求环节分支（第 38–44 行）。
3. 改第 3 节总流程图的阶段序列与尾部（第 76–87 行）：加 `skill-judge` 阶段、删交付前复查段。
4. 改第 4 节需求环节第 9 条（第 119–125 行）与第 10 条（第 126 行）的称谓。
5. 改第 4 节「写 `plan.md`」：第 144 行后插入 `skill-judge` 阶段一段；第 146 行改六个类型并补 `skill-judge` 阶段编号建议；第 148 行类型判断补 `skill-judge` 归属。
6. 删第 4 节「交付前复查」整条（第 152–154 行）。
7. 第 5 节「开发」段后插入 `### skill-judge` 段（第 200 行之后、第 202 行 `### 测评` 之前）。
8. 改第 5 节「其它」段（第 211–212 行）。
9. 改第 6 节产物列表第 237 行。
10. 改 `plugin/skills/coding-workflow/references/plan.md` 第 11 行：阶段类型骨架加 `skill-judge`。
11. 新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`。
12. 改两处版本号（`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）为 1.46.15。
13. 核对与校验：
    - `grep -n "技能类" plugin/skills/coding-workflow/SKILL.md` 无命中；
    - `grep -n "交付前复查\|创建用法\|草稿自查\|挑中的" plugin/skills/coding-workflow/SKILL.md` 无命中；
    - `grep -n "取值六个" plugin/skills/coding-workflow/SKILL.md` 命中；
    - `grep -n "### skill-judge" plugin/skills/coding-workflow/SKILL.md` 命中；
    - `grep -n "skill-judge" plugin/skills/coding-workflow/references/plan.md` 命中；
    - `bash checks/verify.sh` 通过；
    - `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow` 无坏链（`python` 不可用时换 `python3`）；
    - `git diff --stat` 只含上列改动文件（外加本阶段设计文档与实施计划）。

判据 11（错误处理）——适用，两类错误（见逐处改动 10 第 5 条）：
- 依赖失败：子代理无法加载或调用 `shared-skills:skill-judge`（技能缺失或文件不可读）。发现：子代理回报无法加载或调用。处理：主代理直说哪个技能不可用及原因，停止这一步，不静默跳过。停下后的状态：`skill-judge` 阶段未完成，后续阶段不开始，等用户处理。
- 输入不合法：子代理读不到某个目标文件。发现：子代理回报读不到该目标文件。处理：按 skill-judge 的规则写明未覆盖的文件、不出完整结论，主代理停下并说明。停下后的状态：`skill-judge` 阶段未完成，后续阶段不开始，等用户处理。

**抽象**

判据 12（模块内部抽象）不适用：没有代码抽象、扩展点、配置项。

## 逐处改动

### 1. `plugin/skills/coding-workflow/SKILL.md` 第 12 行

| 行 | 原 | 改 |
|:---|:---|:---|
| 12 | `……其中，改动落在技能包内影响模型使用的文件上的需求，按第 4 节需求环节第 9 条与交付前复查一条处理。` | `……其中，改动落在技能包、规则文件或 agent 提示词上的需求，按第 4 节需求环节第 9 条与第 5 节 skill-judge 段处理。` |

只改这一句，该行其余文字不变。

### 2. 第 3 节总流程图：需求环节 skill-judge 分支（第 38–44 行）

把第 38–44 行替换为：

```text
   │  核对「改动项与改动边界」时判断改动是否落在 skill-judge 目标（技能包、规则文件、agent 提示词，见第 4 节需求环节第 9 条）：
   │    否 → 不触发，不询问 skill-judge，不建 skill-judge 阶段
   │    是 → 询问是否进行 skill-judge（选项进行、不进行，默认进行，只问一次）：
   │         进行   → 在 plan.md 建一个 skill-judge 阶段（见第 5 节 skill-judge 段）
   │         不进行 → 不建 skill-judge 阶段，不读判据、不按判据改，记入范围外
```

### 3. 第 3 节总流程图：阶段序列与尾部（第 76–87 行）

把第 76–87 行替换为：

```text
   ├── skill-judge 阶段（全部开发阶段之后，改动落在 skill-judge 目标且选择进行时，见第 5 节 skill-judge 段）
   │     → 派一个通用子代理触发 shared-skills:skill-judge 审全部目标，出问题清单
   │     → 主代理按清单修复 → 同一子代理复审 → 直到没有问题
   ├── 测评阶段（有测评且选择进行时）：shared-skills:test-case-design
   │     → 测试项是技能、规则等给模型使用的内容：/skill-upper 落成与跑测
   │     → 其它测试项：不调用 /skill-upper
   └── 其它阶段（有其它类型时）：直接执行
         → 按 plan.md 的目的、改哪些文件、关键实现点、完成判据做
   │
   ▼
交付
```

### 4. 第 4 节需求环节第 9 条（第 119–125 行）

把第 119–125 行替换为：

```markdown
9. **skill-judge 目标与询问**：核对「改动项与改动边界」时，对全需求的改动文件做一次判断：是否有落在以下三类目标上的文件——技能包（`plugin/skills/<技能>/` 内影响模型使用的文件：`SKILL.md`、`references/`、`scripts/`、`assets/` 与正文要求读取的其它文件，只排除 `README.md`；一个包内文件合在一起作为一个目标）、规则文件（`plugin/rules/` 与 `.claude/rules/` 下的规则文件）、agent 提示词（`plugin/agents/*.md`）。有即本需求触发本规则，只约束涉及目标的部分；同一需求里的编码、文档等其它改动照原流程。判断在需求级做一次，不按阶段重判；判断结果写进 `requirements.md` 的「改动项与改动边界」栏；执行中途新增落在这些目标上的改动，按第 6 条缺口回退处理，回需求环节更新文档后重新判断、重新询问。
   - 不触发：只改技能包内 `README.md`、删除技能、不落在三类目标上的改动，都不询问 skill-judge、不建 skill-judge 阶段、不读判据。
   - 询问：触发后询问用户本次是否进行 skill-judge，选项为「进行」（默认）与「不进行」；全需求只问这一次。用户没明确回答的按「进行」处理。回答写进 `requirements.md` 的「改动项与改动边界」栏（项名 `skill-judge`，值明确写「进行」或「不进行」）。
   - 进行：在 `plan.md` 建一个 `skill-judge` 阶段，覆盖本次全部目标；执行规则见第 5 节 skill-judge 段。
   - 不进行：不建 `skill-judge` 阶段，不读 `shared-skills:skill-judge` 的判据，设计与实施时不按判据改；记入 `requirements.md` 的范围外。
```

### 5. 第 4 节需求环节第 10 条（第 126 行）称谓

| 行 | 原 | 改 |
|:---|:---|:---|
| 126 | `……所有需求（技能类与非技能类）都问；……` | `……所有需求都问；……` |

只替换这一处短语，该行其余文字不变。

### 6. 第 4 节「写 `plan.md`」：`skill-judge` 阶段段落（第 144 行后插入）

在第 144 行（「测评按 `requirements.md`……各类阶段怎么做见第 5 节。」）之后、第 146 行之前插入一段：

```markdown
`skill-judge` 阶段按 `requirements.md` 的「改动项与改动边界」栏里 `skill-judge` 的回答分两路：选择「进行」的，不管本次改动落在几个目标上，只建一个 `skill-judge` 阶段，排在全部开发阶段之后、测评阶段之前；`plan.md` 里为它写一个阶段小节，类型标 `skill-judge`，四项照填，内容到该阶段再细化；它依赖全部开发阶段，测评阶段（进行时）依赖 `skill-judge` 阶段，`skill-judge` 不进行时测评阶段直接依赖全部开发阶段。选择「不进行」的，不建 `skill-judge` 阶段。栏内该项缺失或值不是「进行」「不进行」的，按「进行」处理并说明记载缺失。各类阶段怎么做见第 5 节。
```

### 7. 第 4 节「写 `plan.md`」：阶段类型取值（第 146 行）

| 行 | 原 | 改 |
|:---|:---|:---|
| 146 | `……取值五个：架构设计、高层设计、开发、测评、其它；必填，不留空。……` | `……取值六个：架构设计、高层设计、开发、skill-judge、测评、其它；必填，不留空。……` |
| 146 | ``……没有测评的切片保留整数编号。位次是建议……`` | ``……没有测评的切片保留整数编号；`skill-judge` 阶段排在全部开发阶段之后，用下一个可用整数编号。位次是建议……`` |

改两处短语，该行其余文字不变。

### 8. 第 4 节「写 `plan.md`」：类型判断（第 148 行）

| 行 | 原 | 改 |
|:---|:---|:---|
| 148 | `类型按阶段的主要动作判：落成或改动交付物（代码、技能、规则、文档等）的实施阶段算「开发」，涉及编码、技能调整的一律算「开发」，不能标成「其它」；架构设计、高层设计、测评阶段按各自的类型标，产出设计文档不算「开发」；既有测评方案随实现更新与按既有测评方案编排的测试运行器归测评阶段，不标「开发」；只有检查、复查、准备、记录这类不产出交付物改动的阶段，才用「其它」。` | `类型按阶段的主要动作判：落成或改动交付物（代码、技能、规则、文档等）的实施阶段算「开发」，涉及编码、技能调整的一律算「开发」，不能标成「其它」；其中改动落在 skill-judge 目标（技能包、规则文件、agent 提示词）上的审查与修复阶段标 `skill-judge`，不归「开发」；架构设计、高层设计、测评阶段按各自的类型标，产出设计文档不算「开发」；既有测评方案随实现更新与按既有测评方案编排的测试运行器归测评阶段，不标「开发」；只有检查、复查、准备、记录这类不产出交付物改动的阶段，才用「其它」。` |

### 9. 删第 4 节「交付前复查」（第 152–154 行）

删除以下整段（含标题行及其后的空行）：

```markdown
**交付前复查**

技能类需求按 `requirements.md` 的「改动项与改动边界」栏确认：选择「不进行」skill-judge 的，不做本条复查；选择「进行」skill-judge 的，在全部阶段执行完、交付前，对改动后的每个技能包按 `shared-skills:skill-judge` 的判据复查。本次改动新引入的问题必须修掉；挑中的旧问题确认修好、留在范围内；未挑中的旧问题只记录、不修，记入 `requirements.md` 的范围外。修完再复查。栏内无 `skill-judge` 记录但按第 9 条应询问的，或该项值不是「进行」「不进行」的，按「进行」处理并说明记载缺失。问题清单在对话里出，不落盘。
```

### 10. 第 5 节新增 `### skill-judge` 段（第 200 行之后、第 202 行 `### 测评` 之前）

插入：

```markdown
### skill-judge

1. 触发与位置：按第 4 节需求环节第 9 条判断触发并在 `plan.md` 建了 `skill-judge` 阶段时，在全部开发阶段完成后执行本阶段；一个阶段覆盖本次全部目标（技能包、规则文件、agent 提示词），不按目标拆阶段。
2. 执行：用 `Agent` 工具派一个通用子代理（`subagent_type: "general-purpose"`），一个阶段只派一个，负责全部目标；派单、复审与结束条件照 [references/skill-judge-dispatch.md](references/skill-judge-dispatch.md)。子代理用 Skill 工具加载/触发 `shared-skills:skill-judge`，按它的评估用法与报告格式（七个组、编号、严重等级、证据、改法）对全部目标出问题清单，只读不改文件。主代理按清单修复；修完用 `SendMessage` 给同一个子代理，说明修了什么，请它重读目标复审（报剩余问题与新引入的问题）；循环直到同一个子代理判定没有问题。阶段完成判据就是这一条。
3. 判据与问题范围：技能包按 skill-judge 七个组全查；规则文件与 agent 提示词只查能对上的条目（知识差、流程、边界、完成、精简、一致、结构、术语等），没有 frontmatter 不算问题，技能包专属条目不适用不查；派单时给出每个目标的类型（技能包 / 规则文件 / agent 提示词）。审出的问题全部修到没有问题：本次改动新引入的问题与目标原有的旧问题不区分，不交用户挑。
4. 本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段；不调用 `mattpocock-skills:domain-modeling`、`superpowers:brainstorming`、`superpowers:writing-plans`、`shared-skills:detailed-design` 与 `criteria-checker`，不照「各阶段通用规则」执行。
5. 错误处理：子代理回报无法加载或调用 `shared-skills:skill-judge`（技能缺失或文件不可读）时，照第 4 节总则：主代理直说哪个技能不可用及原因，停止这一步，不静默跳过；子代理回报读不到某个目标文件时，按 skill-judge 的规则写明未覆盖的文件、不出完整结论，主流程停下并说明。两种情形下 `skill-judge` 阶段都未完成，后续阶段不开始，等用户处理。
```

### 11. 第 5 节「其它」段（第 211–212 行）

| 行 | 原 | 改 |
|:---|:---|:---|
| 211 | `1. 只用于无法归入架构设计、高层设计、开发、测评四类的工作。直接执行。……` | `1. 只用于无法归入架构设计、高层设计、开发、skill-judge、测评的工作。直接执行。……` |
| 212 | `2. 不先出设计文档或实施计划，不套架构设计、高层设计、开发、测评四类阶段的技能。` | `2. 不先出设计文档或实施计划，不套架构设计、高层设计、开发、skill-judge、测评阶段的技能。` |

### 12. 第 6 节产物列表（第 237 行）

| 行 | 原 | 改 |
|:---|:---|:---|
| 237 | `- 技能类需求的问题清单在对话里出，不落盘；本次新引入的问题修掉，挑中的旧问题记入 requirements.md 的范围内，未挑中的旧问题记入范围外，不新建产物文件。`（原文 `requirements.md` 带反引号） | `- skill-judge 阶段的问题清单在对话里出，不落盘；不新建产物文件。` |

### 13. `plugin/skills/coding-workflow/references/plan.md` 第 11 行

| 行 | 原 | 改 |
|:---|:---|:---|
| 11 | `**类型**：<架构设计 | 高层设计 | 开发 | 测评 | 其它>` | `**类型**：<架构设计 | 高层设计 | 开发 | skill-judge | 测评 | 其它>` |

### 14. 新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`

全文：

````markdown
# skill-judge 阶段的派单与复审

`skill-judge` 阶段派子代理、修复后复审时照本文。

## 派单

- 用 `Agent` 工具，`subagent_type: "general-purpose"`；一个阶段只派一次，一个子代理负责本次全部目标。
- 不传 `model` 参数，只有用户当次明确指定别的模型时，才在 `Agent` 调用里显式传 `model`。
- 派单消息给出：
  - 目标清单：每个目标的路径与目标类型（技能包 / 规则文件 / agent 提示词）。
  - 让子代理先用 Skill 工具加载 `shared-skills:skill-judge`，按它的评估用法与报告格式（七个组、编号、严重等级、证据、改法）对全部目标出问题清单。
  - 判据适用：技能包按七个组全查；规则文件与 agent 提示词只查能对上的条目（知识差、流程、边界、完成、精简、一致、结构、术语等）；没有 frontmatter 不算问题；技能包专属条目不适用不查。
  - 只读不改文件；问题清单在回复里给，不写文件。
- 派单消息模板：

```text
按 shared-skills:skill-judge 的评估用法审查以下目标，只读不改文件。
先用 Skill 工具加载 shared-skills:skill-judge，按它的报告规则输出问题清单（七个组、编号、严重等级、证据、改法）。
目标类型为技能包的按七个组全查；目标类型为规则文件或 agent 提示词的只查能对上的条目（知识差、流程、边界、完成、精简、一致、结构、术语等），没有 frontmatter 不算问题，技能包专属条目不适用不查。
目标：
- <路径>（<技能包 | 规则文件 | agent 提示词>）
- <路径>（<技能包 | 规则文件 | agent 提示词>）
```

## 复审

- 主代理修复后，用 `SendMessage` 发给同一个子代理（同一个 agent 名或 ID）。
- 复审消息说明本轮修了什么，请它重读全部目标，按 skill-judge 的改后复审报剩余问题和新引入的问题；仍只读不改文件。
- 复审消息模板：

```text
本轮修改如下：
- <改了什么>
请重读上述全部目标，按 shared-skills:skill-judge 的改后复审报剩余问题和新引入的问题，只读不改文件。
```

## 结束条件

- 同一个子代理复审判定没有发现问题时，`skill-judge` 阶段完成。
- 还有剩余问题或新引入的问题时，主代理继续修复，再用 `SendMessage` 让同一子代理复审，直到没有问题。
````

### 15. 版本号

- `plugin/.claude-plugin/plugin.json`：`"version": "1.46.14"` → `"version": "1.46.15"`。
- `.claude-plugin/marketplace.json`：`"version": "1.46.14"` → `"version": "1.46.15"`。

两处一致，抬最后一位（对原有内容的修改）。

## What's left to the builder

- 照「逐处改动」的引文与替换文本改，保持原文件的全角 / 半角标点与缩进。
- 新增文件照第 14 条的全文写入；`SKILL.md` 内的链接 `[references/skill-judge-dispatch.md](references/skill-judge-dispatch.md)` 要与实际路径一致。
- 改完做实施顺序第 13 步的核对与校验：grep 符合预期、`bash checks/verify.sh` 通过、`check_links.py` 无坏链、`git diff --stat` 只含上列改动文件（外加本阶段设计文档与实施计划）。
- 不改其它文件；不建 `skill-judge` 阶段、不建测评阶段、不跑测；不做 `skill-judge` 复查。
