# 阶段 3 实施计划：coding-workflow 的 skill-judge 后置阶段

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `stages/stage-design-3.md` 与 `requirements.md`，把 coding-workflow 的 skill-judge 用法改为改动后的一个后置阶段：改 `plugin/skills/coding-workflow/SKILL.md` 第 12 行、第 3 节总流程图、第 4 节需求环节第 9 条与第 10 条称谓、「写 `plan.md`」三处、第 5 节「其它」段与第 6 节产物列表，第 5 节新增 `skill-judge` 段，删「交付前复查」；改 `plugin/skills/coding-workflow/references/plan.md` 第 11 行类型骨架；新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`；抬两处版本号 1.46.14 → 1.46.15。

**Architecture:** 单文件 `SKILL.md` 的改动按位置从上到下分 5 个任务（任务 1 第 12 行；任务 2 第 3 节总流程图两处；任务 3 需求环节第 9、10 条；任务 4「写 `plan.md`」三处与删「交付前复查」；任务 5 第 5 节新段、「其它」段与第 6 节产物列表），任务 6 改 `references/plan.md` 并新建派发参考文件，任务 7 抬版本号，任务 8 全文核对与仓库校验。行号都指改动前的 1.46.14 文件，只作定位参考；定位一律用原文文本匹配（前面任务增删行会改变后面的行号）。

**Tech Stack:** Markdown（`SKILL.md`、`references/plan.md`、新增 `references/skill-judge-dispatch.md`）；JSON（`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/coding-workflow-skill-judge-stage/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/plan.md`，新增 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`，改 `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；不改 `plugin/skills/skill-judge/`、`plugin/skills/test-case-design/`、`plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、第三方技能、`plugin/hooks/`、`docs/`、`evals/`、`checks/`、`tests/`、`plugin/rules/`。
- 新文本逐字照 `stages/stage-design-3.md`「逐处改动」写入；旧文本逐字替换；保持原文件的全角 / 半角标点与缩进。
- 引用旧行号均指改动前的 `plugin/skills/coding-workflow/SKILL.md`（1.46.14）；定位用原文文本匹配，不用行号。
- 本次 `skill-judge` 与测评均「不进行」：不建 `skill-judge` 阶段、不建测评阶段、不跑测、不改 `evals/`。
- 未获指示不 commit。

## Review Focus

- 删「交付前复查」整段时，连同标题行、标题后的空行、正文行与正文后的空行一起删掉，让它前面的空行直接接 `## 5. 各个阶段如何进行`，`## 5.` 之前恰好一个空行；多删或少删会留下连续两个空行或把 `## 5.` 顶到正文行后。
- 第 3 节总流程图替换原第 76–87 行后，`交付` 行前的 `   │` 与 `   ▼` 两行都在，`交付` 之后原有的空行与「任意节点发现需要用户定夺的缺口」段（同一代码块内）保持原样。
- 新增 `### skill-judge` 段插在第 5 节「开发」段第 10 条之后、`### 测评` 之前，段前空一行、段后空一行；5 条用 `1.` 到 `5.` 数字列表，不套子列表。
- 第 9 条新文本的 4 个子项行首是三个空格加 `- `（与原文件列表缩进一致）；第 5 节的链接写作 `[references/skill-judge-dispatch.md](references/skill-judge-dispatch.md)`，与实际新建文件路径一致。
- 版本号两处一致 1.46.15；不改 `include.json`（本次无新增技能或规则文件）。

---

### Task 1: 改 `SKILL.md` 第 12 行「适用范围」

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 1。
- Produces: 第 12 行末句改为按 skill-judge 目标表述。

- [ ] **Step 1: 改第 12 行的最后一句**

把该行中的：

```
其中，改动落在技能包内影响模型使用的文件上的需求，按第 4 节需求环节第 9 条与交付前复查一条处理。
```

改为：

```
其中，改动落在技能包、规则文件或 agent 提示词上的需求，按第 4 节需求环节第 9 条与第 5 节 skill-judge 段处理。
```

该行其余文字逐字不动。

- [ ] **Step 2: 核对**

Run: `grep -n '改动落在技能包、规则文件或 agent 提示词上的需求' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中第 12 行

Run: `grep -n '按第 4 节需求环节第 9 条与交付前复查一条处理' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出

### Task 2: 改第 3 节总流程图两处

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 2、3。
- Produces: 需求环节 skill-judge 分支改为按 skill-judge 目标判断加一次询问；阶段序列加 `skill-judge` 阶段、删交付前复查段。

- [ ] **Step 1: 替换需求环节 skill-judge 分支（原第 38–44 行）**

把：

```text
   │  核对「改动项与改动边界」时判断是否技能类需求（见第 4 节需求环节第 9 条）：
   │    否 → 不读判据，不询问 skill-judge
   │    是 → 询问是否进行 skill-judge（选项进行、不进行，默认进行，只问一次）：
   │         进行   → 修改已有技能：按 shared-skills:skill-judge 的判据核对现状出问题清单，
   │                  交用户挑选，挑中的写入范围内、未挑中的写入范围外；
   │                  新增技能：设计或实施前按创建用法创建，草稿自查归交付前复查
   │         不进行 → 不读判据、不出清单、不按判据创建，记入范围外
```

改为：

```text
   │  核对「改动项与改动边界」时判断改动是否落在 skill-judge 目标（技能包、规则文件、agent 提示词，见第 4 节需求环节第 9 条）：
   │    否 → 不触发，不询问 skill-judge，不建 skill-judge 阶段
   │    是 → 询问是否进行 skill-judge（选项进行、不进行，默认进行，只问一次）：
   │         进行   → 在 plan.md 建一个 skill-judge 阶段（见第 5 节 skill-judge 段）
   │         不进行 → 不建 skill-judge 阶段，不读判据、不按判据改，记入范围外
```

- [ ] **Step 2: 替换阶段序列与尾部（原第 76–87 行）**

把：

```text
   ├── 测评阶段（有测评且选择进行时）：shared-skills:test-case-design
   │     → 测试项是技能、规则等给模型使用的内容：/skill-upper 落成与跑测
   │     → 其它测试项：不调用 /skill-upper
   └── 其它阶段（有其它类型时）：直接执行
         → 按 plan.md 的目的、改哪些文件、关键实现点、完成判据做
   │
   ▼
交付前复查（技能类需求且选择进行 skill-judge，见第 4 节交付前复查一条）
   │  按 shared-skills:skill-judge 的判据复查改动后的技能包：
   │    本次新引入的问题与挑中的旧问题必须修掉，未挑中的只记录；修完再复查
   ▼
交付
```

改为：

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

- [ ] **Step 3: 核对**

Run: `sed -n '26,95p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md | grep -n '技能类需求\|交付前复查\|创建用法\|挑中的\|用户确认设计文档'`
Expected: 无输出

Run: `grep -n '├── skill-judge 阶段' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中总流程图内 1 行

Run: `grep -n '任意节点发现需要用户定夺的缺口' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中 2 行（第 3 节流程图一处、第 4 节总则一处），流程图内该段仍在代码块内、`交付` 之后有空行

### Task 3: 改第 4 节需求环节第 9 条与第 10 条称谓

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 4、5。
- Produces: 第 9 条改写为「skill-judge 目标与询问」；第 10 条去「技能类与非技能类」称谓。

- [ ] **Step 1: 替换第 9 条（原第 119–125 行）**

把：

```markdown
9. **技能类需求**：核对「改动项与改动边界」时，对全需求的改动文件做一次判断：是否有落在某个技能包（`SKILL.md` 与其所在目录）内影响模型使用的文件上——`SKILL.md`、`references/`、`scripts/`、`assets/` 与正文要求读取的其它文件都算，只排除 `README.md`。有即本需求为技能类需求，触发以下规则，只约束涉及技能包的部分；同一需求里的编码、文档、规则等其它改动照原流程。判断在需求级做一次，不按阶段重判；判断结果写进 `requirements.md` 的「改动项与改动边界」栏；执行中途新增技能改动，按第 6 条缺口回退处理，回需求环节更新文档后重新判断、重新询问。
   - 不触发：只改技能包内 `README.md`、删除技能、非技能改动，都不读判据，不询问 skill-judge。
   - 询问：判断为技能类需求后，询问用户本次是否进行 skill-judge，选项为「进行」（默认）与「不进行」；全需求只问这一次，对修改已有技能与新增技能都生效。用户没明确回答的按「进行」处理。回答写进 `requirements.md` 的「改动项与改动边界」栏（项名 `skill-judge`，值明确写「进行」或「不进行」）。
   - 进行：按以下两条执行；修改与新增同时存在时，两条路分别走。
     - 修改已有技能：对每个被改技能包按 `shared-skills:skill-judge` 的判据核对一次现状，出问题清单（格式与严重等级按 skill-judge 的报告规则），交用户挑选本次要修的问题；挑中的写进 `requirements.md` 的范围内，未挑中的写进范围外。设计或实施时按判据改。
     - 新增技能：设计或实施前按 `shared-skills:skill-judge` 的创建用法创建，要定的方面照它的说明；草稿落盘后按判据自查，归入交付前复查。
   - 不进行：本次需求不读 `shared-skills:skill-judge` 的判据，不出问题清单、不挑选旧问题；新增技能不按判据创建；设计与实施时不按判据改；交付前不做复查。这些检查记入 `requirements.md` 的范围外。
```

改为：

```markdown
9. **skill-judge 目标与询问**：核对「改动项与改动边界」时，对全需求的改动文件做一次判断：是否有落在以下三类目标上的文件——技能包（`plugin/skills/<技能>/` 内影响模型使用的文件：`SKILL.md`、`references/`、`scripts/`、`assets/` 与正文要求读取的其它文件，只排除 `README.md`；一个包内文件合在一起作为一个目标）、规则文件（`plugin/rules/` 与 `.claude/rules/` 下的规则文件）、agent 提示词（`plugin/agents/*.md`）。有即本需求触发本规则，只约束涉及目标的部分；同一需求里的编码、文档等其它改动照原流程。判断在需求级做一次，不按阶段重判；判断结果写进 `requirements.md` 的「改动项与改动边界」栏；执行中途新增落在这些目标上的改动，按第 6 条缺口回退处理，回需求环节更新文档后重新判断、重新询问。
   - 不触发：只改技能包内 `README.md`、删除技能、不落在三类目标上的改动，都不询问 skill-judge、不建 skill-judge 阶段、不读判据。
   - 询问：触发后询问用户本次是否进行 skill-judge，选项为「进行」（默认）与「不进行」；全需求只问这一次。用户没明确回答的按「进行」处理。回答写进 `requirements.md` 的「改动项与改动边界」栏（项名 `skill-judge`，值明确写「进行」或「不进行」）。
   - 进行：在 `plan.md` 建一个 `skill-judge` 阶段，覆盖本次全部目标；执行规则见第 5 节 skill-judge 段。
   - 不进行：不建 `skill-judge` 阶段，不读 `shared-skills:skill-judge` 的判据，设计与实施时不按判据改；记入 `requirements.md` 的范围外。
```

- [ ] **Step 2: 改第 10 条称谓（原第 126 行）**

把该行中的：

```
所有需求（技能类与非技能类）都问
```

改为：

```
所有需求都问
```

该行其余文字逐字不动。

- [ ] **Step 3: 核对**

Run: `grep -n 'skill-judge 目标与询问' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中 1 行

Run: `grep -n '技能类与非技能类\|修改已有技能\|新增技能：设计或实施前' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出

Run: `sed -n '/^10\. \*\*测评\*\*/,+0p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 含「所有需求都问」，不含「技能类」

### Task 4: 改第 4 节「写 `plan.md`」三处并删「交付前复查」

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 6、7、8、9。
- Produces: 插入 `skill-judge` 阶段段落；阶段类型取值六个与编号建议；类型判断补 skill-judge 归属；删「交付前复查」整条。

- [ ] **Step 1: 插入 `skill-judge` 阶段段落（原第 144 行之后、第 146 行之前）**

在「测评按 `requirements.md` 的……各类阶段怎么做见第 5 节。」一段之后、「`plan.md` 每个阶段小节标出类型，取值五个……」（原第 146 行）之前插入以下一段，前后各留一个空行：

```markdown
`skill-judge` 阶段按 `requirements.md` 的「改动项与改动边界」栏里 `skill-judge` 的回答分两路：选择「进行」的，不管本次改动落在几个目标上，只建一个 `skill-judge` 阶段，排在全部开发阶段之后、测评阶段之前；`plan.md` 里为它写一个阶段小节，类型标 `skill-judge`，四项照填，内容到该阶段再细化；它依赖全部开发阶段，测评阶段（进行时）依赖 `skill-judge` 阶段，`skill-judge` 不进行时测评阶段直接依赖全部开发阶段。选择「不进行」的，不建 `skill-judge` 阶段。栏内该项缺失或值不是「进行」「不进行」的，按「进行」处理并说明记载缺失。各类阶段怎么做见第 5 节。
```

- [ ] **Step 2: 改阶段类型取值（原第 146 行）**

把该行中的：

```
……取值五个：架构设计、高层设计、开发、测评、其它；必填，不留空。……
```

改为：

```
……取值六个：架构设计、高层设计、开发、skill-judge、测评、其它；必填，不留空。……
```

再把该行中的：

```
……没有测评的切片保留整数编号。位次是建议……
```

改为：

```
……没有测评的切片保留整数编号；`skill-judge` 阶段排在全部开发阶段之后，用下一个可用整数编号。位次是建议……
```

（两处都只是该行内的短语替换；其余文字逐字不动，含行末「类型只看类型字段。」）

- [ ] **Step 3: 改类型判断整行（原第 148 行）**

把：

```
类型按阶段的主要动作判：落成或改动交付物（代码、技能、规则、文档等）的实施阶段算「开发」，涉及编码、技能调整的一律算「开发」，不能标成「其它」；架构设计、高层设计、测评阶段按各自的类型标，产出设计文档不算「开发」；既有测评方案随实现更新与按既有测评方案编排的测试运行器归测评阶段，不标「开发」；只有检查、复查、准备、记录这类不产出交付物改动的阶段，才用「其它」。
```

改为：

```
类型按阶段的主要动作判：落成或改动交付物（代码、技能、规则、文档等）的实施阶段算「开发」，涉及编码、技能调整的一律算「开发」，不能标成「其它」；其中改动落在 skill-judge 目标（技能包、规则文件、agent 提示词）上的审查与修复阶段标 `skill-judge`，不归「开发」；架构设计、高层设计、测评阶段按各自的类型标，产出设计文档不算「开发」；既有测评方案随实现更新与按既有测评方案编排的测试运行器归测评阶段，不标「开发」；只有检查、复查、准备、记录这类不产出交付物改动的阶段，才用「其它」。
```

- [ ] **Step 4: 删「交付前复查」整段（原第 152–154 行与随后的空行）**

删除以下整段，连同正文行之后的那一个空行（让它前面的空行直接接 `## 5. 各个阶段如何进行`）：

```markdown
**交付前复查**

技能类需求按 `requirements.md` 的「改动项与改动边界」栏确认：选择「不进行」skill-judge 的，不做本条复查；选择「进行」skill-judge 的，在全部阶段执行完、交付前，对改动后的每个技能包按 `shared-skills:skill-judge` 的判据复查。本次改动新引入的问题必须修掉；挑中的旧问题确认修好、留在范围内；未挑中的旧问题只记录、不修，记入 `requirements.md` 的范围外。修完再复查。栏内无 `skill-judge` 记录但按第 9 条应询问的，或该项值不是「进行」「不进行」的，按「进行」处理并说明记载缺失。问题清单在对话里出，不落盘。
```

- [ ] **Step 5: 核对**

Run: `grep -n '交付前复查' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出

Run: `grep -n '取值六个\|skill-judge 阶段排在全部开发阶段之后\|其中改动落在 skill-judge 目标' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 三条各命中 1 行（同属「写 `plan.md`」段）

Run: `grep -n -B2 '^## 5\. 各个阶段如何进行' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `## 5.` 前两行依次为「`plan.md` 有五个栏目：……」（「写 `plan.md`」段最后一行）与一个空行

Run: `grep -n 'skill-judge` 阶段按' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中 1 行

### Task 5: 第 5 节新增 `### skill-judge` 段、改「其它」段与第 6 节产物列表

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 10、11、12。
- Produces: 第 5 节新增 `### skill-judge` 段；「其它」段两条改五类；第 6 节产物清单一条改写。

- [ ] **Step 1: 插入 `### skill-judge` 段（原第 200 行之后、第 202 行 `### 测评` 之前）**

在第 5 节「开发」段第 10 条「10. 谁写文档谁维护状态：设计文档归 `superpowers:brainstorming`；技能只提供判据，不写状态字段。」之后、`### 测评` 之前插入以下内容，前后各留一个空行：

```markdown
### skill-judge

1. 触发与位置：按第 4 节需求环节第 9 条判断触发并在 `plan.md` 建了 `skill-judge` 阶段时，在全部开发阶段完成后执行本阶段；一个阶段覆盖本次全部目标（技能包、规则文件、agent 提示词），不按目标拆阶段。
2. 执行：用 `Agent` 工具派一个通用子代理（`subagent_type: "general-purpose"`），一个阶段只派一个，负责全部目标；派单、复审与结束条件照 [references/skill-judge-dispatch.md](references/skill-judge-dispatch.md)。子代理用 Skill 工具加载/触发 `shared-skills:skill-judge`，按它的评估用法与报告格式（七个组、编号、严重等级、证据、改法）对全部目标出问题清单，只读不改文件。主代理按清单修复；修完用 `SendMessage` 给同一个子代理，说明修了什么，请它重读目标复审（报剩余问题与新引入的问题）；循环直到同一个子代理判定没有问题。阶段完成判据就是这一条。
3. 判据与问题范围：技能包按 skill-judge 七个组全查；规则文件与 agent 提示词只查能对上的条目（知识差、流程、边界、完成、精简、一致、结构、术语等），没有 frontmatter 不算问题，技能包专属条目不适用不查；派单时给出每个目标的类型（技能包 / 规则文件 / agent 提示词）。审出的问题全部修到没有问题：本次改动新引入的问题与目标原有的旧问题不区分，不交用户挑。
4. 本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段；不调用 `mattpocock-skills:domain-modeling`、`superpowers:brainstorming`、`superpowers:writing-plans`、`shared-skills:detailed-design` 与 `criteria-checker`，不照「各阶段通用规则」执行。
5. 错误处理：子代理回报无法加载或调用 `shared-skills:skill-judge`（技能缺失或文件不可读）时，照第 4 节总则：主代理直说哪个技能不可用及原因，停止这一步，不静默跳过；子代理回报读不到某个目标文件时，按 skill-judge 的规则写明未覆盖的文件、不出完整结论，主流程停下并说明。两种情形下 `skill-judge` 阶段都未完成，后续阶段不开始，等用户处理。
```

- [ ] **Step 2: 改「其它」段两条（原第 211–212 行）**

把：

```
1. 只用于无法归入架构设计、高层设计、开发、测评四类的工作。直接执行。按 `plan.md` 里的目的、改哪些文件、关键实现点、完成判据做。
2. 不先出设计文档或实施计划，不套架构设计、高层设计、开发、测评四类阶段的技能。
```

改为：

```
1. 只用于无法归入架构设计、高层设计、开发、skill-judge、测评的工作。直接执行。按 `plan.md` 里的目的、改哪些文件、关键实现点、完成判据做。
2. 不先出设计文档或实施计划，不套架构设计、高层设计、开发、skill-judge、测评阶段的技能。
```

- [ ] **Step 3: 改第 6 节产物列表（原第 237 行）**

把：

```
- 技能类需求的问题清单在对话里出，不落盘；本次新引入的问题修掉，挑中的旧问题记入 `requirements.md` 的范围内，未挑中的旧问题记入范围外，不新建产物文件。
```

改为：

```
- skill-judge 阶段的问题清单在对话里出，不落盘；不新建产物文件。
```

- [ ] **Step 4: 核对**

Run: `grep -n '^### skill-judge\|^### 测评\|^### 其它' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 依次为 `### skill-judge`、`### 测评`、`### 其它`

Run: `grep -n '循环直到同一个子代理判定没有问题\|错误处理：子代理回报' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 各命中 1 行（都在 `### skill-judge` 段内）

Run: `grep -n '只用于无法归入架构设计、高层设计、开发、skill-judge、测评的工作\|不套架构设计、高层设计、开发、skill-judge、测评阶段的技能' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 各命中 1 行

Run: `grep -n '技能类需求' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出

### Task 6: 改 `references/plan.md` 第 11 行并新建 `references/skill-judge-dispatch.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md`
- Create: `C:/Study/shared-skills/plugin/skills/coding-workflow/references/skill-judge-dispatch.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 13、14。
- Produces: `plan.md` 类型骨架六类；新建派发与复审参考文件全文。

- [ ] **Step 1: 改 `references/plan.md` 第 11 行**

把：

```
**类型**：<架构设计 | 高层设计 | 开发 | 测评 | 其它>
```

改为：

```
**类型**：<架构设计 | 高层设计 | 开发 | skill-judge | 测评 | 其它>
```

- [ ] **Step 2: 新建 `references/skill-judge-dispatch.md`，写入全文**

全文如下：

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

- [ ] **Step 3: 核对**

Run: `grep -n 'skill-judge' C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md`
Expected: 命中第 11 行

Run: `grep -n '^# \|^## ' C:/Study/shared-skills/plugin/skills/coding-workflow/references/skill-judge-dispatch.md`
Expected: 依次为 `# skill-judge 阶段的派单与复审`、`## 派单`、`## 复审`、`## 结束条件`

Run: `grep -n '让同一子代理复审，直到没有问题' C:/Study/shared-skills/plugin/skills/coding-workflow/references/skill-judge-dispatch.md`
Expected: 命中 1 行

### Task 7: 抬两处版本号

**Files:**
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 逐处改动 15。
- Produces: 两处 `"version": "1.46.15"`。

- [ ] **Step 1: `plugin.json` 版本号 1.46.14 → 1.46.15**

把 `plugin/.claude-plugin/plugin.json` 第 4 行的 `"version": "1.46.14"` 改为 `"version": "1.46.15"`。

- [ ] **Step 2: `marketplace.json` 版本号 1.46.14 → 1.46.15**

把 `.claude-plugin/marketplace.json` 第 9 行的 `"version": "1.46.14"` 改为 `"version": "1.46.15"`。

- [ ] **Step 3: 核对**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`
Expected: 两处均为 `"version": "1.46.15"`

### Task 8: 全文核对与仓库校验

**Files:**
- Verify: `plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/plan.md`、`plugin/skills/coding-workflow/references/skill-judge-dispatch.md`、两处版本文件

**Interfaces:**
- Consumes: Task 1–7 的改动结果。
- Produces: 阶段 3 完成判据所需的核对结果。

- [ ] **Step 1: 旧表述无残留**

Run: `grep -n '技能类需求\|交付前复查\|创建用法\|草稿自查\|挑中的\|技能类与非技能类' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出

Run: `grep -n '按判据创建\|不读判据，不询问\|交用户挑选\|挑中的' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出

- [ ] **Step 2: 新内容在位**

Run: `grep -n '取值六个' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中 1 行（「写 `plan.md`」段）

Run: `grep -n '^### skill-judge' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中 1 行

Run: `grep -n 'skill-judge 目标与询问' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中 1 行

Run: `grep -n 'skill-judge' C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md`
Expected: 命中第 11 行

Run: `grep -n '## 派单\|## 复审\|## 结束条件' C:/Study/shared-skills/plugin/skills/coding-workflow/references/skill-judge-dispatch.md`
Expected: 命中 3 行

- [ ] **Step 3: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`
Expected: 没有坏链（`python` 不可用时换成 `python3`）

- [ ] **Step 4: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`
Expected: 全部通过，输出里没有 `FAIL`

- [ ] **Step 5: 确认改动范围**

Run: `git -C C:/Study/shared-skills status --short`
Expected: 只列 `plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/plan.md`（M）、新增的 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`（??）、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（M），以及 `.scratch/coding-workflow-skill-judge-stage/` 下的文档；不含 `skill-judge/`、`test-case-design/`、`criteria-checker.md`、`criteria-checker-dispatch.md`、`evals/`、`checks/`、`tests/`、`plugin/rules/` 或 `docs/`

- [ ] **Step 6: 报告结果**

在对话里报告 Task 1–8 的核对结果（哪些检查通过、改了哪几处）；阶段 3 完成后再更新 `plan.md` 的阶段 3 完成记录。
