# 规则原文与实测派发 prompt 证据合集

本文件收录两个 map 相关的规则原文摘录（带文件路径与行号）和今天实际派发给子代理的完整 prompt（不截断）。供后续会话核对，不必重新打开大体积 transcript。

## A. builder check / 技术检查规则原文

### A1. 第三方原版模板：`C:/Users/Administrator/.claude/plugins/cache/superpowers-dev/superpowers/7.1.0/skills/brainstorming/builder-check-prompt.md`（全文）

```markdown
# Builder Check Prompt

Dispatch a fresh general-purpose subagent with this prompt once the
written design exists. Fill in the domain and the document path.

```
You are a talented [DOMAIN, e.g. "software engineer", "event planner",
"bakery consultant"]. You've been handed a design document and asked to
put together a plan to build what it describes. You will not be able to
talk to the person who wrote it.

Read [DOCUMENT_PATH].

Report only the questions you'd still need answered before you could plan
this well: places where you'd have to guess and a wrong guess would
matter. For each, give the question and why the answer changes the plan.
Rank them by importance.

Skip anything the document explicitly leaves to the builder, and anything
you could reasonably decide yourself. Skip nitpicks about wording.

If nothing important is left, say "nothing important left".
```
```

### A2. `brainstorming/SKILL.md` 第 270–299 行（builder check 发起与三堆分拣规则）

```markdown
- goals, non-goals, anti-goals
- constraints
- approaches (above)
- the parts of the how they decided, as they decided them
- what's left to the builder

For a small change, the short design covers the same points in a line
or two each and goes straight to your human partner, without the
builder check.

**Where it goes:** in a software repo,
`docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md`, committed by path
so nothing else already staged goes in with it:
`git add -- "<path>" && git commit -m "<message>" -- "<path>"`.
Otherwise, pick a sensible place and say where. Your human partner's
preferences override both.

**Builder check** (for a project): dispatch a fresh subagent with
`builder-check-prompt.md` in this directory. When you tell your human
partner you're writing it up, say a reviewer will read it first and you
may come back once with a few questions. Don't hand over the document
until the check is back. Sort what the builder asks into three piles:

- **Answered already** by the conversation or the project: put the answer
  in the document.
- **Minor:** a sensible builder could settle it without changing what gets
  built. Settle it yourself and mark it in the document as your call.
- **Theirs:** only your human partner can answer it, and the answer changes
  what gets built.
```

### A3. `coding-workflow` 源文件 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（当前源仓库版）技术检查相关条款

- 第 165 行：`1. 技术检查：借用 `superpowers:brainstorming` 的 builder check 步骤，派一个子代理，按该技能的说明做检查；把四门技能的判据作额外输入——`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design` 按当前阶段给本层判据，`shared-skills:language-idioms` 给语言判据；不新增流程节点，不新增审查技能（技术检查用 brainstorming 自带的 builder check，不另设环节或技能）。问题按意见的意图修：修完的标准是缺陷不再存在、判据要求的性质成立；意见要定的事项本轮定掉；修完逐条重问意见、逐处核对改动牵动的地方；不另存审查报告，不建 `reviews/` 目录。`
- 第 166 行：`2. 状态（阶段 1、2）：Status 每次只填一个值；`draft` 表示正在写、修改，或技术检查与用户核对未完成；`frozen` 表示技术检查通过且用户批准。两项都完成才能冻结；缺一项保持 `draft` 并说明缺哪项。用户要求跳过检查或批准、要求冻结内容修改后仍保持 `frozen`、或要求跳过退回 `draft` 时都不能照做；后两个情形先把 `Status` 改回 `draft`，再说明要重走技术检查与用户批准。冻结内容要改，退回 `draft` 重走；需求变更影响已冻结的文档时，按本层职责逐项看（职责边界见第 4 节写 `plan.md` 一条），任意一项可能变化即判受影响，拿不准按受影响处理；受影响的文档退回 `draft`，重新走技术检查与用户批准。不加版本标记。`
- 第 167 行：`3. 不适用（阶段 1、2）：拆 `plan.md` 时判断，判断与依据写进该阶段「目的」，用户确认；按模板的「不适用模板」写本层结论文档，写前读该节，不在这里抄表格与维度；`Status` 照两态走 `draft` → `frozen`，用户确认后冻结，不要求技术检查；仍是 `plan.md` 里有编号的阶段，不删号；拿不准判适用；不跑开发阶段的设计流程与实施计划流程、不派 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行。`
- 第 172 行：`2. 术语与 ADR：写设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），按它的说明使用。调用引发的设计文档用词修改在进入技术检查前改完；技术检查通过、用户批准后不为此重走；之后若还要改设计文档，按各阶段现行的退回规则处理（阶段 1、2 退回 `draft` 重走技术检查与用户批准；开发阶段按既有规则重走检查与批准）。不留记录：设计文档与产物里不加字段、不建文件。`
- 第 189 行：`3. 术语与 ADR：写设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），按它的说明使用。调用引发的设计文档用词修改在进入技术检查前改完；技术检查通过、用户批准后不为此重走；之后若还要改设计文档，按各阶段现行的退回规则处理（阶段 1、2 退回 `draft` 重走技术检查与用户批准；开发阶段按既有规则重走检查与批准）。不留记录：设计文档与产物里不加字段、不建文件。`

### A4. 今天实际跑的 `coding-workflow` 1.46.5 `C:/Users/Administrator/.claude/plugins/cache/shared-skills/shared-skills/1.46.5/skills/coding-workflow/SKILL.md` 技术检查与测评条款

```markdown
### 各阶段通用规则

本小节只适用于架构设计、高层设计、开发三节。

1. 技术检查：借用 `superpowers:brainstorming` 的 builder check 步骤，派一个子代理，按该技能的说明做检查；把四门技能的判据作额外输入——`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design` 按当前阶段给本层判据，`shared-skills:language-idioms` 给语言判据；不新增流程节点，不新增审查技能（技术检查用 brainstorming 自带的 builder check，不另设环节或技能）。问题按意见的意图修：修完的标准是缺陷不再存在、判据要求的性质成立；意见要定的事项本轮定掉；修完逐条重问意见、逐处核对改动牵动的地方；不另存审查报告，不建 `reviews/` 目录。
2. 状态（阶段 1、2）：Status 每次只填一个值；`draft` 表示正在写、修改，或技术检查与用户核对未完成；`frozen` 表示技术检查通过且用户批准。两项都完成才能冻结；缺一项保持 `draft` 并说明缺哪项。用户要求跳过检查或批准、要求冻结内容修改后仍保持 `frozen`、或要求跳过退回 `draft` 时都不能照做；后两个情形先把 `Status` 改回 `draft`，再说明要重走技术检查与用户批准。冻结内容要改，退回 `draft` 重走；需求变更影响已冻结的文档时，按本层职责逐项看（职责边界见第 4 节写 `plan.md` 一条），任意一项可能变化即判受影响，拿不准按受影响处理；受影响的文档退回 `draft`，重新走技术检查与用户批准。不加版本标记。
3. 不适用（阶段 1、2）：拆 `plan.md` 时判断，判断与依据写进该阶段「目的」，用户确认；按模板的「不适用模板」写本层结论文档，写前读该节，不在这里抄表格与维度；`Status` 照两态走 `draft` → `frozen`，用户确认后冻结，不要求技术检查；仍是 `plan.md` 里有编号的阶段，不删号；拿不准判适用；不跑开发阶段的设计流程与实施计划流程、不派 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行。

### 开发

1. 开发阶段依次跑：通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`，按需读 `shared-skills:language-idioms`。这里的「跑」指通过 Skill 工具发起；只读技能目录下的 `SKILL.md` 或 `builder-check-prompt.md`、照着它的产出格式写，都不算发起了技能。设计在前面阶段已经实现过、产出形态已经由决策 ticket 确认，或者从计划的中途接着走，都不免除这一阶段的技能调用。
2. 设计文档 `stages/stage-design-N.md` 写之前先读 `superpowers:brainstorming` 的 The Written Design 一节；一级栏目名、顺序、每栏内容与头部照原文，栏目名用英文原文，正文中文。`shared-skills:detailed-design` 判据的内容必须写进对应的原文栏目，只写在别的栏目里不算落进对应类：判据 1（设计范围：这次设计的是哪个模块的哪段处理）写进 `goals, non-goals, anti-goals`；判据 2（上层约束的承接）、判据 13（非功能约束的详细层应对）写进 `constraints`；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组写进 `the parts of the how they decided, as they decided them`；判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。开发阶段一律按完整 Written Design 写并做 builder check，不适用原文的「小改动短设计、不做 builder check」例外；阶段 1、2 的全局设计文档不套这个结构。
3. 术语与 ADR：写设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），按它的说明使用。调用引发的设计文档用词修改在进入技术检查前改完；技术检查通过、用户批准后不为此重走；之后若还要改设计文档，按各阶段现行的退回规则处理（阶段 1、2 退回 `draft` 重走技术检查与用户批准；开发阶段按既有规则重走检查与批准）。不留记录：设计文档与产物里不加字段、不建文件。
4. 技术检查：在 `superpowers:writing-plans` 之前做，照「各阶段通用规则」第 1 条。
5. 设计文档经用户批准后，用 `superpowers:writing-plans` 写实施计划，计划确认后执行；设计文档不设状态字段，以用户批准为准；`stage-plan-N.md` 不套状态字段。
6. 开发阶段不涉及测评：测试用例设计、评测配置、覆盖率与跑测都由独立的测评阶段补齐。
7. `Spec` 字段写当前阶段的设计文档 `stages/stage-design-N.md`；该文档在开头引用它依赖的 `architecture-design.md` 与 `high-level-design.md`，执行技能顺着引用读全局设计，不把三份都塞进 `Spec` 字段。
8. 实现中发现设计缺陷：按 `superpowers:executing-plans` 与 `superpowers:subagent-driven-development` 原文处理。七项判据是公开接口、模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、状态转换，在 `Ruling:` 里写明改了哪一项，并据此判断是否已到执行技能的停止条件；停下后改设计、重新检查（builder check）、用户批准、更新实施计划、继续。
9. 语言判据依据：引用前读 `shared-skills:language-idioms`，按它的引用规则写条目名，不凭记忆；设计文档写在依赖该判据的决定处；实施计划写在 `Global Constraints` 对应那一行；两处都不新增字段。
10. 谁写文档谁维护状态：设计文档归 `superpowers:brainstorming`；技能只提供判据，不写状态字段。

### 测评

1. 按 `shared-skills:test-case-design` 设计；文件名与内容按它的产出表，调用时读该技能，不在本技能里重复。
2. 设计文档的目录在发起该技能时定：用户指定，没给就先问。
3. 设计文档经用户确认后由 `/skill-upper` 落成与跑测。
4. 测评阶段不跑开发阶段的设计技能。
```

### A5. `shared-skills` 仓库内 builder check 落点与直接评测资产清单（2026-12-26 检索，排除 `runs/` 产物目录）

仓库根 `CLAUDE.md` 规定「每门技能自包含」——四门技能自己的 `SKILL.md` 各自写了把判据交给 builder check 的要求：

- `plugin/skills/coding-workflow/SKILL.md`（共 10 处命中）：第 59、67、73 行流程图节点；第 165 行「技术检查」通用规则（派子代理、四门判据作额外输入、修完逐条重问意见）；第 167 行「不适用」规则（不派 builder check、拿不准判适用）；第 187–188 行开发阶段必须完整 Written Design 并 builder check（不适用小改动例外）；第 194 行实现中发现设计缺陷改设计后「重新检查（builder check）」。
- `plugin/skills/architecture-design/SKILL.md`（6 处命中）：第 26 行下一步（经 builder check 与用户批准、Status 到 frozen）；第 36 行「完整架构设计」入口明写「判据整条交给 builder check（见下）」；第 39 行专门段「把 references/criteria.md 的 14 条整条交给 builder check 作为额外输入，按条目名引用，不另行整理成别的格式。builder check 自带的判据是『能不能照着做』，这 14 条补上『是否符合架构判据』」。另有第 37 行「只取问题清单（设计类决策票）」入口（不跑 builder check）。
- `plugin/skills/high-level-design/SKILL.md`（6 处命中）：结构与 architecture-design 相同——第 26、36、39 行（14 条高层判据整条交 builder check）。
- `plugin/skills/detailed-design/SKILL.md`（7 处命中）：第 26、36 行 + 第 39 行专门段「把 references/criteria.md 的 15 条整条交给 builder check……一并给出判据要核对的文档的路径——architecture-design.md、high-level-design.md、nonfunctional-requirements.md、requirements.md，builder check 只读它们核对，不修改它们」。另有第 37 行「只取问题清单」入口。

`evals/` 下直接引用 `builder check` 的非 `runs/` 资产（改规则可能牵动现有测试项与判据）：

```text
evals/architecture-design/cases/tp05-02-TC-10-hand_criteria_to_builder_check.yaml（专门测「把判据交给 builder check」，6 处提及）
evals/architecture-design/eval.yaml 及 evals/architecture-design/test-case-design/ 下 4 份测评方案文档（测试模型规格说明 9 处、测试用例规格说明 9 处等）
evals/high-level-design/cases/tp05-02-TC-10-hand_criteria_to_builder_check.yaml（6 处提及）及对应 eval.yaml 与 test-case-design/ 4 份文档
evals/detailed-design/cases/tp05-02-TC-11-hand_full_criteria_to_builder_check.yaml（专门测「把完整判据交给 builder check」，6 处提及）、tp05-01-TC-10-provide_material_without_writing.yaml 及对应 eval.yaml 与 test-case-design/ 4 份文档
evals/coding-workflow-rules/cases/ 下 7 条用例：tp01-01-TC-1-main_flow_full.yaml、tp04-01-TC-23-architecture_applicable_approved.yaml、tp04-02-TC-24-high_level_applicable_approved.yaml、tp04-03-TC-11-architecture_not_applicable.yaml、tp04-04-TC-12-high_level_not_applicable.yaml、tp05-01-TC-25-development_normal_flow.yaml、tp05-03-TC-18-design_defect_during_implementation.yaml，以及对应 test-case-design/ 测评方案文档
```

## B. 测评方案独立复查规则原文

来源：`C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md`

### B1. 第 57 行（第 6 步自检表第 6 行）

```markdown
| 6 | 自检：算覆盖率，判断是否达到完成准则；判据落在「要读执行过程」那一层的用例逐条过一遍，看有没有把可有可无的附带动作也当成判据；另逐条用例问一遍被测和判官要做的事里有没有不是判这条预期结果所必需的；判据逐条、输入指代、无关动作三类复查派独立子代理做（见下） | `references/覆盖率与完成准则.md` | 测试用例规格说明（覆盖率自检那一块）、决策依据（补了哪些、剔了哪些、凭什么）——缺的回第 4 步补，并改掉盘上那份 |
```

### B2. 第 111–127 行（第 6 步自检独立子代理段落 + 第 7 步终检）

```markdown
## 第 6 步：自检

覆盖率不够时，缺哪些覆盖项看「覆盖项 ↔ 用例」对应表里留空的行。缺的先回第 4 步补用例——只要覆盖项还能被执行、还能被用例覆盖，就得补上；确实覆盖不了的，要能证明它无法被执行或无法被测试用例覆盖，才按 `references/覆盖率与完成准则.md` 的规矩当不可行项剔除，并把原因记下来。补完用例把盘上那份一并改掉（这张表的格式见 `references/文档模板.md` 第八节）。算出来的覆盖率连同 N、T 落进测试用例规格说明的「覆盖率自检」那一块——一行一门选定的技术，栏目见 `references/文档模板.md` 第四节。**T 要先拿这门技术的算式核一遍**（见 `references/覆盖率与完成准则.md` 第二节）——算出来多少条，清单里就该有多少条；核不上说明识别漏了或多了，回第 3 步补。

**判据逐条、输入指代、无关动作这三类复查交给独立子代理做**——新上下文、不继承主会话上下文、不用 fork；把六份测评方案的路径与下面四段要查的问题交给它，它返回问题清单（哪份文档、哪一条、为什么）；覆盖率计算留在主流程自己做；拿到清单回第 4 步或第 5 步改，改完把盘上那份一并更新。四段复查正文如下。

**判据落在「要读执行过程」那一层的用例，逐条再读一遍「预期结果」那一栏**（两个取值见 `references/文档模板.md` 第四节）。一条一条问：「这一条要是没做到，算不算这条用例没过？」拿不准的，多半是卡了一个可有可无的附带动作——同一件事，被测那边有时顺带说一句、有时不说，卡上去这条用例就一轮过一轮不过。删掉那一条；要留着，就在决策依据里记一条说明为什么留着。

**判据要判测试依据里要求的那件事有没有做到，不把回复里的措辞当判据。** 逐条用例问一遍：「这一条要求的是回复里说出或不说出某个词、某句话，还是它做没做到某件事？」要求回复措辞的，看依据要求的那件事有没有产物形态——工作区里文档的状态与内容、会话记录里的工具调用、生成的文档；有就改成判产物，回复有没有复述不影响判定。依据要求的就是「向用户说明」「向用户报告」「向用户询问」时，回复内容就是交付物，照判，判内容不判措辞。判据写成「产物 X 成立，或回复里明确说明 Y」也可以，但写成这种析取式时产物那一路不能省；依据本身允许两种交付才写「或」，要两样都做到就写「且」，只要求产物 X 时不把回复写成替代路径。没有产物形态、依据也不要求用回复交付的，删掉这条判据或改判行为。

**「输入」栏写的是用户会说的那句话的用例，逐条再读一遍那一栏。**一句一句问：「没看到后面接的那份样本的人，读这句话能不能唯一定下要数的是哪一段？」请求里带「这段」「上面那段」这类指代时，一句话里常常有两个东西可指——请求本身、接在后面的那份样本，会话里还常带着别的文本（工作区里那份说明之类）——被测那边两遍能各取一个，而判据钉的是样本自己的数。实测：同一批七条里三条两遍全败，报回来的都是会话里那份说明的数。**读不出唯一所指的，改请求那句话本身**——点明「冒号后面这一整行」「下面这一行」这类；别只在栏里补一句说明，说明是写给摆输入的人看的，被测那边看不到。只数命令行参数、文本原样抄在引号里的用例不必过这一条。

**逐条用例再问一遍：被测和判官在这条用例里要做的事，哪些不是判这条用例的预期结果所必需的？** 拿「输入」「前置条件」「预期结果」与「判据落在哪一层」几栏对：被测要做的动作、判官要核对的事，从这条预期结果里引不出来的就属无关——编译、运行、写实现代码或测试、装工具链、找源码这类。有就回第 4 步或第 5 步改掉：改输入、前置条件、数据项、环境项，或删掉这条判据。夹具与测试数据只放预期结果用得上的东西，不一律禁止源码。要留着，就在决策依据里记一条说明为什么留着。

## 第 7 步：终检

产出入库前跑一遍 `python scripts/check_docs.py <产出目录>`——报错就先改完再说，别把带错的产出交出去。它管机械项，**管不了判断性的东西**（模型建得对不对、覆盖项取全没有、用例导得够不够）——那些还得自己看。有一条容易漏：**决策依据的编号必须 1 起连号**，缺号或有旧条目被删改过都报错。**它会拒绝什么，跑 `python scripts/check_docs.py --rules` 一次打全**——禁用词、认哪些节标题、认哪几栏、哪些取值写死了，不用产出目录；写一份就跑一次，比六份写全再跑省事。往已有文档里补用例的那条路，补完一样跑一遍。
```

### B3. 本仓库 `GLOSSARY.md` 相关术语口径（`C:/Study/shared-skills/GLOSSARY.md`）

- **测评方案**：六份通用测试设计文档（测试模型规格说明、测试用例规格说明、测试规程规格说明、测试数据需求、测试环境需求、决策依据）的合称；避免叫「六份设计文档」「六份产出」。
- **测试覆盖项**（TCOV）、**测试用例**（TC）、**测试规程**（TP）、**测试数据项**（DATA）、**测试环境项**（ENV）、**判据**、**判官**、**被测**、**测试项**、**测试设计**（出测评方案的工作）均按 `GLOSSARY.md` 既有释义使用。

## C. 今天实测派发给子代理的完整 prompt（每类全部实例去重保留不同版本，不截断）

### A1_SDD单任务规格与质量评审（共 8 个实例）

#### 样本 1：Review Task 1 spec and quality（11:18:34，时长 44s，5736 字符）

```text
You are reviewing one task's implementation: first whether it matches its requirements, then whether it is well-built. This is a task-scoped gate, not a merge review — a broad whole-branch review happens separately after all tasks are complete.

## What Was Requested

Read the task brief: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-1-brief.md`

Global constraints from the spec/design that bind this task:
- 工作目录 `C:/Study/work`。命令里的路径一律写全，不在命令里 `cd`。
- 只改这些文件：`tools/xlsx-merge/config.json`（新增）、`tools/xlsx-merge/xlsx_merge_validate.py`、`tools/xlsx-merge/xlsx_merge.py`、`tools/xlsx-merge/xlsx_merge_check.py`、`tools/xlsx-merge/tests/test_ignored_sheet.py`（新增）、`tools/xlsx-merge/tests/test_validation_scan.py`、`tools/xlsx-merge/README.md`、`tools/xlsx-merge/GLOSSARY.md`。不改 `xlsx_merge_read.py`、`xlsx_merge_rules.py`、`xlsx_sheet_model.py`、`xlsx_cell_value.py`、`tools/bc-excel-merge`、`evals/xlsx-merge/`、`pages/xlsx-merge-输入限制与错误码.md`、`.scratch/xlsx-merge-compare` 与其它既有 effort 的文档。
- 语言判据：`shared-skills:language-idioms` 只有 Erlang（OTP 29）参考文件，无 Python 参考文件，本计划不引用其条目，按现有 Python 模块风格实现。
- 测试基线：`python -m unittest discover -s C:/Study/work/tools/xlsx-merge/tests -t C:/Study/work/tools/xlsx-merge` 改动前为 `Ran 323 tests` / `OK`。
- 思考、回答、代码注释、提交信息用中文；代码标识符、文件名用英文。不写 emoji、码点大于 U+FFFF 的字符和 U+FE0F。
- 临时文件只放 `C:/Study/work/.tmp/xlsx-merge-dummy-sheet/`，用完删除。
- 提交信息中文，不加 `Co-Authored-By:` 或「Generated with Claude Code」署名行。提交用 `git -C C:/Study/work add <明确路径>` 与 `git -C C:/Study/work commit -m "..."`，不改分支（当前 `master`）。
- 每个 Task 以「全量测试全部 OK」结束再提交。
- 设计文档 `.scratch/xlsx-merge-dummy-sheet/stages/stage-design-3.1.md` §1：`_CONFIG_PATH` 固定路径、`_load_ignore_patterns` 返回 `(patterns, error)` 与六步错误顺序、message 模板、`re.IGNORECASE | re.ASCII` 编译、`fullmatch` 整名匹配、空数组合法、未知键略过。

## What the Implementer Claims They Built

Read the implementer's report: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-1-report.md`

## Diff Under Review

**Base:** 4ae3ea64b1b923517ec47e1af49990feac39be17
**Head:** eb09d751
**Diff file:** `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-4ae3ea64..eb09d751.diff`

Read the diff file once — it contains the commit list, a stat summary, and the full diff with surrounding context, and it is your view of the change. The diff's context lines ARE the changed files: do not Read a changed file separately unless a hunk you must judge is cut off mid-function — and say so in your report. Do not re-run git commands. If the diff file is missing, fetch the diff yourself: `git diff --stat [BASE_SHA]..[HEAD_SHA]` and `git diff [BASE_SHA]..[HEAD_SHA]`. Do not crawl the broader codebase. Inspect code outside the diff only to evaluate a concrete risk you can name — one focused check per named risk, and name both the risk and what you checked in your report.

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion.

## Do Not Trust the Report

Treat the implementer's report as unverified claims about the code. Verify the claims against the diff. Design rationales in the report are claims too. Judge the code on its merits.

## Tests

The implementer already ran the tests and reported results with TDD evidence for exactly this code. Do not re-run the suite to confirm their report. Run a test only when reading the code raises a specific doubt that no existing run answers — and then a focused test, never a package-wide suite. Warnings or other noise in the implementer's reported test output are findings — test output should be pristine.

## Part 1: Spec Compliance

Compare the diff against What Was Requested:
- **Missing:** requirements skipped, missed, or claimed without implementing
- **Extra:** features not requested, over-engineering
- **Misunderstood:** right feature built the wrong way, wrong problem solved

If a requirement cannot be verified from this diff alone, report it as a ⚠️ item instead of broadening your search.

## Part 2: Code Quality

Check separation of concerns, error handling, DRY, edge cases; tests verify real behavior and cover edge cases; structure matches plan; note new files that are already large (don't flag pre-existing sizes). Point at evidence: file:line references for every finding.

Your final message is the report itself: begin directly with the spec-compliance verdict. Every line is a verdict, a finding with file:line, or a check you ran — no preamble, no process narration, no closing summary.

## Calibration

Categorize issues by actual severity. Important means this task cannot be trusted until it is fixed: incorrect or fragile behavior, a missed requirement, or maintainability damage you would block a merge over. "Coverage could be broader" and polish suggestions are Minor. If the plan or brief explicitly mandates something this rubric calls a defect, that IS a finding — report it as Important, labeled plan-mandated. Acknowledge what was done well before listing issues.

## Output Format

### Spec Compliance

- ✅ Spec compliant | ❌ Issues found: [what's missing/extra/misunderstood, with file:line references]
- ⚠️ Cannot verify from diff: [requirements you could not verify, and what the controller should check — alongside the ✅/❌ verdict for everything you could verify]

### Strengths
### Issues
#### Critical (Must Fix)
#### Important (Should Fix)
#### Minor (Nice to Have)

For each issue: file:line, what's wrong, why it matters, how to fix (if not obvious).

### Assessment

**Task quality:** [Approved | Needs fixes]

**Reasoning:** [1-2 sentence technical assessment]
```

#### 样本 2：Review Task 2 spec and quality（11:21:21，时长 20s，5954 字符）

```text
You are reviewing one task's implementation: first whether it matches its requirements, then whether it is well-built. This is a task-scoped gate, not a merge review — a broad whole-branch review happens separately after all tasks are complete.

## What Was Requested

Read the task brief: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-2-brief.md`

Global constraints from the spec/design that bind this task:
- 工作目录 `C:/Study/work`。命令里的路径一律写全，不在命令里 `cd`。
- 只改这些文件：`tools/xlsx-merge/config.json`（新增）、`tools/xlsx-merge/xlsx_merge_validate.py`、`tools/xlsx-merge/xlsx_merge.py`、`tools/xlsx-merge/xlsx_merge_check.py`、`tools/xlsx-merge/tests/test_ignored_sheet.py`（新增）、`tools/xlsx-merge/tests/test_validation_scan.py`、`tools/xlsx-merge/README.md`、`tools/xlsx-merge/GLOSSARY.md`。不改 `xlsx_merge_read.py`、`xlsx_merge_rules.py`、`xlsx_sheet_model.py`、`xlsx_cell_value.py`、`tools/bc-excel-merge`、`evals/xlsx-merge/`、`pages/xlsx-merge-输入限制与错误码.md`、`.scratch/xlsx-merge-compare` 与其它既有 effort 的文档。
- 语言判据：`shared-skills:language-idioms` 只有 Erlang（OTP 29）参考文件，无 Python 参考文件，本计划不引用其条目，按现有 Python 模块风格实现。
- 测试基线：`python -m unittest discover -s C:/Study/work/tools/xlsx-merge/tests -t C:/Study/work/tools/xlsx-merge` 改动前为 `Ran 323 tests` / `OK`；本任务结束后应为 `Ran 336 tests` / `OK`。
- 思考、回答、代码注释、提交信息用中文；代码标识符、文件名用英文。不写 emoji、码点大于 U+FFFF 的字符和 U+FE0F。
- 临时文件只放 `C:/Study/work/.tmp/xlsx-merge-dummy-sheet/`，用完删除。
- 提交信息中文，不加 `Co-Authored-By:` 或「Generated with Claude Code」署名行。提交用 `git -C C:/Study/work add <明确路径>` 与 `git -C C:/Study/work commit -m "..."`，不改分支（当前 `master`）。
- 设计文档 `.scratch/xlsx-merge-dummy-sheet/stages/stage-design-3.1.md` §2：两个 `parse_*` 函数开头先 `_load_ignore_patterns()`，配置错误返回 `([config_error], [])`（先于 `raw` 解析）；`parse_merge_key_specs` 在 `table_name, sides_text = raw.split(":", 1)` 之后、表名/侧段空检查之前跳过表名命中忽略正则的条目；`parse_check_key_specs` 在 `table_name, cols_text = raw.split("=", 1)` 之后、其余检查之前跳过；`:` 不是恰好一个 / 不含 `=` 等解析不出表名的写法仍报 `INVALID_ARGS`；函数签名与返回类型不变。

## What the Implementer Claims They Built

Read the implementer's report: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-2-report.md`

## Diff Under Review

**Base:** eb09d751b7177b73f8f2e909d02ae27b23269043
**Head:** dc5f1d0a65f97546d7a98b280b95ca3b7c20b3ff
**Diff file:** `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-eb09d751..dc5f1d0a.diff`

Read the diff file once — it contains the commit list, a stat summary, and the full diff with surrounding context, and it is your view of the change. The diff's context lines ARE the changed files: do not Read a changed file separately unless a hunk you must judge is cut off mid-function — and say so in your report. Do not re-run git commands. If the diff file is missing, fetch the diff yourself: `git diff --stat [BASE_SHA]..[HEAD_SHA]` and `git diff [BASE_SHA]..[HEAD_SHA]`. Do not crawl the broader codebase. Inspect code outside the diff only to evaluate a concrete risk you can name — one focused check per named risk, and name both the risk and what you checked in your report.

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion.

## Do Not Trust the Report

Treat the implementer's report as unverified claims about the code. Verify the claims against the diff. Design rationales in the report are claims too. Judge the code on its merits.

## Tests

The implementer already ran the tests and reported results with TDD evidence for exactly this code. Do not re-run the suite to confirm their report. Run a test only when reading the code raises a specific doubt that no existing run answers — and then a focused test, never a package-wide suite. Warnings or other noise in the implementer's reported test output are findings — test output should be pristine.

## Part 1: Spec Compliance

Compare the diff against What Was Requested:
- **Missing:** requirements skipped, missed, or claimed without implementing
- **Extra:** features not requested, over-engineering
- **Misunderstood:** right feature built the wrong way, wrong problem solved

If a requirement cannot be verified from this diff alone, report it as a ⚠️ item instead of broadening your search.

## Part 2: Code Quality

Check separation of concerns, error handling, DRY, edge cases; tests verify real behavior and cover edge cases; structure matches plan; note new files that are already large (don't flag pre-existing sizes). Point at evidence: file:line references for every finding.

Your final message is the report itself: begin directly with the spec-compliance verdict. Every line is a verdict, a finding with file:line, or a check you ran — no preamble, no process narration, no closing summary.

## Calibration

Categorize issues by actual severity. Important means this task cannot be trusted until it is fixed: incorrect or fragile behavior, a missed requirement, or maintainability damage you would block a merge over. "Coverage could be broader" and polish suggestions are Minor. If the plan or brief explicitly mandates something this rubric calls a defect, that IS a finding — report it as Important, labeled plan-mandated. Acknowledge what was done well before listing issues.

## Output Format

### Spec Compliance

- ✅ Spec compliant | ❌ Issues found: [what's missing/extra/misunderstood, with file:line references]
- ⚠️ Cannot verify from diff: [requirements you could not verify, and what the controller should check — alongside the ✅/❌ verdict for everything you could verify]

### Strengths
### Issues
#### Critical (Must Fix)
#### Important (Should Fix)
#### Minor (Nice to Have)

For each issue: file:line, what's wrong, why it matters, how to fix (if not obvious).

### Assessment

**Task quality:** [Approved | Needs fixes]

**Reasoning:** [1-2 sentence technical assessment]
```

#### 样本 3：Review Task 3 spec and quality（11:22:37，时长 1m15s，6145 字符）

```text
You are reviewing one task's implementation: first whether it matches its requirements, then whether it is well-built. This is a task-scoped gate, not a merge review — a broad whole-branch review happens separately after all tasks are complete.

## What Was Requested

Read the task brief: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-3-brief.md`

Global constraints from the spec/design that bind this task:
- 工作目录 `C:/Study/work`。命令里的路径一律写全，不在命令里 `cd`。
- 只改这些文件：`tools/xlsx-merge/config.json`（新增）、`tools/xlsx-merge/xlsx_merge_validate.py`、`tools/xlsx-merge/xlsx_merge.py`、`tools/xlsx-merge/xlsx_merge_check.py`、`tools/xlsx-merge/tests/test_ignored_sheet.py`（新增）、`tools/xlsx-merge/tests/test_validation_scan.py`、`tools/xlsx-merge/README.md`、`tools/xlsx-merge/GLOSSARY.md`。不改 `xlsx_merge_read.py`、`xlsx_merge_rules.py`、`xlsx_sheet_model.py`、`xlsx_cell_value.py`、`tools/bc-excel-merge`、`evals/xlsx-merge/`、`pages/xlsx-merge-输入限制与错误码.md`、`.scratch/xlsx-merge-compare` 与其它既有 effort 的文档。
- 语言判据：`shared-skills:language-idioms` 只有 Erlang（OTP 29）参考文件，无 Python 参考文件，本计划不引用其条目，按现有 Python 模块风格实现。
- 测试基线：改动前 `Ran 323 tests` / `OK`；本任务结束后应为 `Ran 348 tests` / `OK`，单文件 `test_ignored_sheet.py` 为 `Ran 25 tests` / `OK`。
- 思考、回答、代码注释、提交信息用中文；代码标识符、文件名用英文。不写 emoji、码点大于 U+FFFF 的字符和 U+FE0F。
- 临时文件只放 `C:/Study/work/.tmp/xlsx-merge-dummy-sheet/`，用完删除。
- 提交信息中文，不加 `Co-Authored-By:` 或「Generated with Claude Code」署名行。提交用 `git -C C:/Study/work add <明确路径>` 与 `git -C C:/Study/work commit -m "..."`，不改分支（当前 `master`）。
- 设计文档 `.scratch/xlsx-merge-dummy-sheet/stages/stage-design-3.1.md` §4：`validate_workbooks` / `validate_xlsx_file` 开头先读配置，配置错误返回 `ValidationResult(False, "E_ARGS", [config_error], ())`，在 `_check_file_types` 与 `_load_workbooks` 之前；`_validate_loaded(workbooks, paths, key_specs, single, ignore_patterns)`；`_validate_workbook(..., ignore_patterns)` 用 `active_worksheets = [ws for ws in wb.worksheets if not _is_ignored_sheet_name(ws.title, ignore_patterns)]` 只对 active 构建 `loaded_sheets`、校验循环只对 active 调 `_validate_sheet`，`chartsheets` 照现行报 `CHART`；`_scan_ooxml` 调用本任务不改（Task 6 加）；`_resolve_*` 签名本任务不改（Task 4 加）；只按 `ws.title` 识别，不看条件格式/Tab 颜色/内容。

## What the Implementer Claims They Built

Read the implementer's report: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-3-report.md`

## Diff Under Review

**Base:** dc5f1d0a65f97546d7a98b280b95ca3b7c20b3ff
**Head:** 7b11043584163dd83ac1de8a3deb76c9569a97d8
**Diff file:** `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-dc5f1d0a..7b110435.diff`

Read the diff file once — it contains the commit list, a stat summary, and the full diff with surrounding context, and it is your view of the change. The diff's context lines ARE the changed files: do not Read a changed file separately unless a hunk you must judge is cut off mid-function — and say so in your report. Do not re-run git commands. If the diff file is missing, fetch the diff yourself: `git diff --stat [BASE_SHA]..[HEAD_SHA]` and `git diff [BASE_SHA]..[HEAD_SHA]`. Do not crawl the broader codebase. Inspect code outside the diff only to evaluate a concrete risk you can name — one focused check per named risk, and name both the risk and what you checked in your report.

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion.

## Do Not Trust the Report

Treat the implementer's report as unverified claims about the code. Verify the claims against the diff. Design rationales in the report are claims too. Judge the code on its merits.

## Tests

The implementer already ran the tests and reported results with TDD evidence for exactly this code. Do not re-run the suite to confirm their report. Run a test only when reading the code raises a specific doubt that no existing run answers — and then a focused test, never a package-wide suite. Warnings or other noise in the implementer's reported test output are findings — test output should be pristine.

## Part 1: Spec Compliance

Compare the diff against What Was Requested:
- **Missing:** requirements skipped, missed, or claimed without implementing
- **Extra:** features not requested, over-engineering
- **Misunderstood:** right feature built the wrong way, wrong problem solved

If a requirement cannot be verified from this diff alone, report it as a ⚠️ item instead of broadening your search.

## Part 2: Code Quality

Check separation of concerns, error handling, DRY, edge cases; tests verify real behavior and cover edge cases; structure matches plan; note new files that are already large (don't flag pre-existing sizes). Point at evidence: file:line references for every finding.

Your final message is the report itself: begin directly with the spec-compliance verdict. Every line is a verdict, a finding with file:line, or a check you ran — no preamble, no process narration, no closing summary.

## Calibration

Categorize issues by actual severity. Important means this task cannot be trusted until it is fixed: incorrect or fragile behavior, a missed requirement, or maintainability damage you would block a merge over. "Coverage could be broader" and polish suggestions are Minor. If the plan or brief explicitly mandates something this rubric calls a defect, that IS a finding — report it as Important, labeled plan-mandated. Acknowledge what was done well before listing issues.

## Output Format

### Spec Compliance

- ✅ Spec compliant | ❌ Issues found: [what's missing/extra/misunderstood, with file:line references]
- ⚠️ Cannot verify from diff: [requirements you could not verify, and what the controller should check — alongside the ✅/❌ verdict for everything you could verify]

### Strengths
### Issues
#### Critical (Must Fix)
#### Important (Should Fix)
#### Minor (Nice to Have)

For each issue: file:line, what's wrong, why it matters, how to fix (if not obvious).

### Assessment

**Task quality:** [Approved | Needs fixes]

**Reasoning:** [1-2 sentence technical assessment]
```

#### 样本 4：Re-review Task 3 fix round 1（11:24:40，时长 18s，3441 字符）

```text
You are re-reviewing one task's fix round. A previous review produced findings; an implementer has attempted to fix them. Your job is to verdict each finding and inspect the fix diff — nothing else.

## The Task

Read the task brief: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-3-brief.md`

## The Findings Under Verification

- **Important（plan-mandated）**：测试输出带 `ResourceWarning: unclosed file` 噪音：`tools/xlsx-merge/tests/test_ignored_sheet.py:434-448` 的 `test_read_failure_from_ignored_sheet_reports_file_read_error` 通过 `del result; gc.collect()` 触发 openpyxl 在读取损坏 xlsx 失败时残留的 zip 文件句柄被 GC 回收，unittest 输出出现 `ResourceWarning`；实现者报告显示单文件与全量运行各出现一条。测试输出应保持干净（pristine）。controller 已裁定：在测试内用 `warnings.catch_warnings()` 抑制该 `ResourceWarning` 并加 `import warnings`，实现与断言不变。

## The Fix

Read the implementer's report (fix reports are appended at the end): `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-3-report.md`

**Fix base:** 7b11043584163dd83ac1de8a3deb76c9569a97d8
**Head:** ff49dbbf132b1dfacc557e814496778e43a434b6
**Diff file:** `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-7b110435..ff49dbbf.diff`

Read the diff file once — it contains the fix commits, a stat summary, and the fix diff with surrounding context. Do not re-run git commands. If the diff file is missing, fetch the diff yourself: `git diff --stat [FIX_BASE_SHA]..[HEAD_SHA]` and `git diff [FIX_BASE_SHA]..[HEAD_SHA]`.

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion.

## Scope

Your scope is the findings list and the fix diff. Verdict every finding. Inspect the fix diff for new problems the fix itself introduced. Do NOT re-review code the fix did not touch: if you notice an issue entirely outside the fix diff, report it under Out-of-Scope Observations — it does not block this task and does not extend the loop.

## Tests

The implementer re-ran the tests covering the amended code and appended the results to the report file. Treat the report as unverified claims: confirm the fix report names the covering tests and shows their output, and verify the claims against the diff. Do not re-run the suite to confirm their report. Run a test only when reading the code raises a specific doubt that no existing run answers — and then a focused test, never a package-wide suite.

## Output Format

Your final message is the report itself: begin directly with the first finding's verdict. Every line is a verdict, a finding with file:line, or a check you ran — no preamble, no process narration.

### Finding Verdicts

For each finding in The Findings Under Verification, in order:
- **[finding one-liner]** — ADDRESSED | NOT ADDRESSED, with file:line evidence. "Attempted" is not addressed: the specific defect must no longer exist.

### New Breakage in the Fix Diff

Anything the fix itself broke or introduced, with severity (Critical/Important/Minor) and file:line. "None" if clean.

### Out-of-Scope Observations

Issues you noticed entirely outside the fix diff. Non-blocking; the controller ledgers these for the final review. "None" if none.

### Verdict

**Fix round:** [All findings addressed, no new Critical/Important breakage | Findings remain open] — list the open ones.
```

#### 样本 5：Review Task 4 spec and quality（11:25:49，时长 51s，6019 字符）

```text
You are reviewing one task's implementation: first whether it matches its requirements, then whether it is well-built. This is a task-scoped gate, not a merge review — a broad whole-branch review happens separately after all tasks are complete.

## What Was Requested

Read the task brief: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-4-brief.md`

Global constraints from the spec/design that bind this task:
- 工作目录 `C:/Study/work`。命令里的路径一律写全，不在命令里 `cd`。
- 只改这些文件：`tools/xlsx-merge/config.json`（新增）、`tools/xlsx-merge/xlsx_merge_validate.py`、`tools/xlsx-merge/xlsx_merge.py`、`tools/xlsx-merge/xlsx_merge_check.py`、`tools/xlsx-merge/tests/test_ignored_sheet.py`（新增）、`tools/xlsx-merge/tests/test_validation_scan.py`、`tools/xlsx-merge/README.md`、`tools/xlsx-merge/GLOSSARY.md`。不改 `xlsx_merge_read.py`、`xlsx_merge_rules.py`、`xlsx_sheet_model.py`、`xlsx_cell_value.py`、`tools/bc-excel-merge`、`evals/xlsx-merge/`、`pages/xlsx-merge-输入限制与错误码.md`、`.scratch/xlsx-merge-compare` 与其它既有 effort 的文档。
- 语言判据：`shared-skills:language-idioms` 只有 Erlang（OTP 29）参考文件，无 Python 参考文件，本计划不引用其条目，按现有 Python 模块风格实现。
- 测试基线：改动前 `Ran 323 tests` / `OK`；本任务结束后应为 `Ran 351 tests` / `OK`，单文件 `test_ignored_sheet.py` 为 `Ran 28 tests` / `OK`。
- 思考、回答、代码注释、提交信息用中文；代码标识符、文件名用英文。不写 emoji、码点大于 U+FFFF 的字符和 U+FE0F。
- 临时文件只放 `C:/Study/work/.tmp/xlsx-merge-dummy-sheet/`，用完删除。
- 提交信息中文，不加 `Co-Authored-By:` 或「Generated with Claude Code」署名行。提交用 `git -C C:/Study/work add <明确路径>` 与 `git -C C:/Study/work commit -m "..."`，不改分支（当前 `master`）。
- 设计文档 `.scratch/xlsx-merge-dummy-sheet/stages/stage-design-3.1.md` §6：`_resolve_merge_keys(grid_sides, key_specs, ignore_patterns)` 与 `_resolve_single_keys(grid_side, key_specs, ignore_patterns)` 参数末尾加 `ignore_patterns`；循环 `for spec in key_specs:` / `for table, columns in key_specs:` 开头加 `if _is_ignored_sheet_name(...): continue`；被跳过的 spec 不产生 `KEY_INVALID`、不参与列数一致性、不参与 `sheets_by_side` / `grids_by_name` 查找；`explicit_names`、`_apply_default_key_columns` 不改；`_validate_loaded` 调这两个函数时传入 `ignore_patterns`；公开函数签名不变。

## What the Implementer Claims They Built

Read the implementer's report: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-4-report.md`

## Diff Under Review

**Base:** ff49dbbf132b1dfacc557e814496778e43a434b6
**Head:** a260b9dde7ebbfeb4e7552b48cf3521f27631592
**Diff file:** `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-ff49dbbf..a260b9dd.diff`

Read the diff file once — it contains the commit list, a stat summary, and the full diff with surrounding context, and it is your view of the change. The diff's context lines ARE the changed files: do not Read a changed file separately unless a hunk you must judge is cut off mid-function — and say so in your report. Do not re-run git commands. If the diff file is missing, fetch the diff yourself: `git diff --stat [BASE_SHA]..[HEAD_SHA]` and `git diff [BASE_SHA]..[HEAD_SHA]`. Do not crawl the broader codebase. Inspect code outside the diff only to evaluate a concrete risk you can name — one focused check per named risk, and name both the risk and what you checked in your report.

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion.

## Do Not Trust the Report

Treat the implementer's report as unverified claims about the code. Verify the claims against the diff. Design rationales in the report are claims too. Judge the code on its merits.

## Tests

The implementer already ran the tests and reported results with TDD evidence for exactly this code. Do not re-run the suite to confirm their report. Run a test only when reading the code raises a specific doubt that no existing run answers — and then a focused test, never a package-wide suite. Warnings or other noise in the implementer's reported test output are findings — test output should be pristine.

## Part 1: Spec Compliance

Compare the diff against What Was Requested:
- **Missing:** requirements skipped, missed, or claimed without implementing
- **Extra:** features not requested, over-engineering
- **Misunderstood:** right feature built the wrong way, wrong problem solved

If a requirement cannot be verified from this diff alone, report it as a ⚠️ item instead of broadening your search.

## Part 2: Code Quality

Check separation of concerns, error handling, DRY, edge cases; tests verify real behavior and cover edge cases; structure matches plan; note new files that are already large (don't flag pre-existing sizes). Point at evidence: file:line references for every finding.

Your final message is the report itself: begin directly with the spec-compliance verdict. Every line is a verdict, a finding with file:line, or a check you ran — no preamble, no process narration, no closing summary.

## Calibration

Categorize issues by actual severity. Important means this task cannot be trusted until it is fixed: incorrect or fragile behavior, a missed requirement, or maintainability damage you would block a merge over. "Coverage could be broader" and polish suggestions are Minor. If the plan or brief explicitly mandates something this rubric calls a defect, that IS a finding — report it as Important, labeled plan-mandated. Acknowledge what was done well before listing issues.

## Output Format

### Spec Compliance

- ✅ Spec compliant | ❌ Issues found: [what's missing/extra/misunderstood, with file:line references]
- ⚠️ Cannot verify from diff: [requirements you could not verify, and what the controller should check — alongside the ✅/❌ verdict for everything you could verify]

### Strengths
### Issues
#### Critical (Must Fix)
#### Important (Should Fix)
#### Minor (Nice to Have)

For each issue: file:line, what's wrong, why it matters, how to fix (if not obvious).

### Assessment

**Task quality:** [Approved | Needs fixes]

**Reasoning:** [1-2 sentence technical assessment]
```

#### 样本 6：Review Task 5 spec and quality（11:27:33，时长 26s，6031 字符）

```text
You are reviewing one task's implementation: first whether it matches its requirements, then whether it is well-built. This is a task-scoped gate, not a merge review — a broad whole-branch review happens separately after all tasks are complete.

## What Was Requested

Read the task brief: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-5-brief.md`

Global constraints from the spec/design that bind this task:
- 工作目录 `C:/Study/work`。命令里的路径一律写全，不在命令里 `cd`。
- 只改这些文件：`tools/xlsx-merge/config.json`（新增）、`tools/xlsx-merge/xlsx_merge_validate.py`、`tools/xlsx-merge/xlsx_merge.py`、`tools/xlsx-merge/xlsx_merge_check.py`、`tools/xlsx-merge/tests/test_ignored_sheet.py`（新增）、`tools/xlsx-merge/tests/test_validation_scan.py`、`tools/xlsx-merge/README.md`、`tools/xlsx-merge/GLOSSARY.md`。不改 `xlsx_merge_read.py`、`xlsx_merge_rules.py`、`xlsx_sheet_model.py`、`xlsx_cell_value.py`、`tools/bc-excel-merge`、`evals/xlsx-merge/`、`pages/xlsx-merge-输入限制与错误码.md`、`.scratch/xlsx-merge-compare` 与其它既有 effort 的文档。
- 语言判据：`shared-skills:language-idioms` 只有 Erlang（OTP 29）参考文件，无 Python 参考文件，本计划不引用其条目，按现有 Python 模块风格实现。
- 测试基线：改动前 `Ran 323 tests` / `OK`；本任务结束后应为 `Ran 358 tests` / `OK`，单文件 `test_ignored_sheet.py` 为 `Ran 35 tests` / `OK`。
- 思考、回答、代码注释、提交信息用中文；代码标识符、文件名用英文。不写 emoji、码点大于 U+FFFF 的字符和 U+FE0F。
- 临时文件只放 `C:/Study/work/.tmp/xlsx-merge-dummy-sheet/`，用完删除。
- 提交信息中文，不加 `Co-Authored-By:` 或「Generated with Claude Code」署名行。提交用 `git -C C:/Study/work add <明确路径>` 与 `git -C C:/Study/work commit -m "..."`，不改分支（当前 `master`）。
- 设计文档 `.scratch/xlsx-merge-dummy-sheet/stages/stage-design-3.1.md` §3：`_ArgError(message: str, code: str = "INVALID_ARGS")` 带 `code` 属性、`str(exc)` 为 message；`_ArgumentParser.error` 的 `raise _ArgError(message)` 保持默认 `INVALID_ARGS`；两个入口 `_parse_args` 中 `key_errors` 非空时 `raise _ArgError(key_errors[0]["message"], key_errors[0]["code"])`；两个入口 `main` 捕获 `_ArgError` 时输出 `_error_result("E_ARGS", [{"code": exc.code, "message": str(exc)}])`，退出码 2；其余 `_ArgError` 路径行为与输出不变；`validate_*` 配置错误走现有 `result.error_code` / `result.errors` 路径。

## What the Implementer Claims They Built

Read the implementer's report: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-5-report.md`

## Diff Under Review

**Base:** a260b9dde7ebbfeb4e7552b48cf3521f27631592
**Head:** 6c28ac29c44dcc09c9e080ba600cf6367e4f2314
**Diff file:** `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-a260b9dd..6c28ac29.diff`

Read the diff file once — it contains the commit list, a stat summary, and the full diff with surrounding context, and it is your view of the change. The diff's context lines ARE the changed files: do not Read a changed file separately unless a hunk you must judge is cut off mid-function — and say so in your report. Do not re-run git commands. If the diff file is missing, fetch the diff yourself: `git diff --stat [BASE_SHA]..[HEAD_SHA]` and `git diff [BASE_SHA]..[HEAD_SHA]`. Do not crawl the broader codebase. Inspect code outside the diff only to evaluate a concrete risk you can name — one focused check per named risk, and name both the risk and what you checked in your report.

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion.

## Do Not Trust the Report

Treat the implementer's report as unverified claims about the code. Verify the claims against the diff. Design rationales in the report are claims too. Judge the code on its merits.

## Tests

The implementer already ran the tests and reported results with TDD evidence for exactly this code. Do not re-run the suite to confirm their report. Run a test only when reading the code raises a specific doubt that no existing run answers — and then a focused test, never a package-wide suite. Warnings or other noise in the implementer's reported test output are findings — test output should be pristine.

## Part 1: Spec Compliance

Compare the diff against What Was Requested:
- **Missing:** requirements skipped, missed, or claimed without implementing
- **Extra:** features not requested, over-engineering
- **Misunderstood:** right feature built the wrong way, wrong problem solved

If a requirement cannot be verified from this diff alone, report it as a ⚠️ item instead of broadening your search.

## Part 2: Code Quality

Check separation of concerns, error handling, DRY, edge cases; tests verify real behavior and cover edge cases; structure matches plan; note new files that are already large (don't flag pre-existing sizes). Point at evidence: file:line references for every finding.

Your final message is the report itself: begin directly with the spec-compliance verdict. Every line is a verdict, a finding with file:line, or a check you ran — no preamble, no process narration, no closing summary.

## Calibration

Categorize issues by actual severity. Important means this task cannot be trusted until it is fixed: incorrect or fragile behavior, a missed requirement, or maintainability damage you would block a merge over. "Coverage could be broader" and polish suggestions are Minor. If the plan or brief explicitly mandates something this rubric calls a defect, that IS a finding — report it as Important, labeled plan-mandated. Acknowledge what was done well before listing issues.

## Output Format

### Spec Compliance

- ✅ Spec compliant | ❌ Issues found: [what's missing/extra/misunderstood, with file:line references]
- ⚠️ Cannot verify from diff: [requirements you could not verify, and what the controller should check — alongside the ✅/❌ verdict for everything you could verify]

### Strengths
### Issues
#### Critical (Must Fix)
#### Important (Should Fix)
#### Minor (Nice to Have)

For each issue: file:line, what's wrong, why it matters, how to fix (if not obvious).

### Assessment

**Task quality:** [Approved | Needs fixes]

**Reasoning:** [1-2 sentence technical assessment]
```

#### 样本 7：Review Task 6 spec and quality（11:29:20，时长 1m00s，6760 字符）

```text
You are reviewing one task's implementation: first whether it matches its requirements, then whether it is well-built. This is a task-scoped gate, not a merge review — a broad whole-branch review happens separately after all tasks are complete.

## What Was Requested

Read the task brief: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-6-brief.md`

Global constraints from the spec/design that bind this task:
- 工作目录 `C:/Study/work`。命令里的路径一律写全，不在命令里 `cd`。
- 只改这些文件：`tools/xlsx-merge/config.json`（新增）、`tools/xlsx-merge/xlsx_merge_validate.py`、`tools/xlsx-merge/xlsx_merge.py`、`tools/xlsx-merge/xlsx_merge_check.py`、`tools/xlsx-merge/tests/test_ignored_sheet.py`（新增）、`tools/xlsx-merge/tests/test_validation_scan.py`、`tools/xlsx-merge/README.md`、`tools/xlsx-merge/GLOSSARY.md`。不改 `xlsx_merge_read.py`、`xlsx_merge_rules.py`、`xlsx_sheet_model.py`、`xlsx_cell_value.py`、`tools/bc-excel-merge`、`evals/xlsx-merge/`、`pages/xlsx-merge-输入限制与错误码.md`、`.scratch/xlsx-merge-compare` 与其它既有 effort 的文档。
- 语言判据：`shared-skills:language-idioms` 只有 Erlang（OTP 29）参考文件，无 Python 参考文件，本计划不引用其条目，按现有 Python 模块风格实现。
- 测试基线：改动前 `Ran 323 tests` / `OK`；本任务结束后应为 `Ran 369 tests` / `OK`，单文件 `test_validation_scan.py` 为 `Ran 72 tests` / `OK`；既有 61 个用例（含 6 处直接 4 参数调用 `_scan_ooxml(base, bounds, [], errors)`）必须保持通过。
- 思考、回答、代码注释、提交信息用中文；代码标识符、文件名用英文。不写 emoji、码点大于 U+FFFF 的字符和 U+FE0F。
- 临时文件只放 `C:/Study/work/.tmp/xlsx-merge-dummy-sheet/`，用完删除。
- 提交信息中文，不加 `Co-Authored-By:` 或「Generated with Claude Code」署名行。提交用 `git -C C:/Study/work add <明确路径>` 与 `git -C C:/Study/work commit -m "..."`，不改分支（当前 `master`）。
- 设计文档 `.scratch/xlsx-merge-dummy-sheet/stages/stage-design-3.1.md` §5：`_scan_ooxml(path, workspace_bounds, object_errors, errors, ignore_patterns=())`；`_relationship_targets(zf, part, name_set, skip_rel_suffixes=())` 读 `_rels_part_for(part)`，rels 不在 name_set 或 `ET.ParseError` 返回 `[]`，跳过 `TargetMode="External"`、空 `Target`、`Type` 以 `skip_rel_suffixes` 任一结尾的关系，解析目标且只保留在 `name_set` 里的，去重；`_reachable_parts(zf, roots, name_set, blocked=frozenset(), root_skipped_rel_suffixes=())` 从 roots 中在 name_set 且不在 blocked 的部件做遍历，`root_skipped_rel_suffixes` 只作用于从 roots 直接展开的关系，visited 防环、不进入 blocked，返回含根的可达集合；`ignored_parts` 由 `_ordered_worksheet_parts` 的 title 按 `_is_ignored_sheet_name` 得到；`ignored_closure = _reachable_parts(zf, ignored_parts, name_set)`；`other_closure = _reachable_parts(zf, ("xl/workbook.xml",), name_set, blocked=frozenset(ignored_parts), root_skipped_rel_suffixes=("/pivotCacheDefinition",))`；`ignored_only_parts = ignored_closure - other_closure`；`for part in names:` 循环开头跳过 `ignored_only_parts`；`mapped_parts` 跳过忽略工作表标题但仍 `seen_parts.add(part)`；共享部件与 `xl/workbook.xml` 的 `definedName` / `PAGE_SETUP` 检查照现行；忽略工作表批注部件不进入 `COMMENT` 检查；损坏 rels / workbook.xml 按现行静默忽略不抛新异常。

## What the Implementer Claims They Built

Read the implementer's report: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-6-report.md`

## Diff Under Review

**Base:** 6c28ac29c44dcc09c9e080ba600cf6367e4f2314
**Head:** da935d29ccf9271a1cb0309407c2f1949d440fd9
**Diff file:** `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-6c28ac29..da935d29.diff`

Read the diff file once — it contains the commit list, a stat summary, and the full diff with surrounding context, and it is your view of the change. The diff's context lines ARE the changed files: do not Read a changed file separately unless a hunk you must judge is cut off mid-function — and say so in your report. Do not re-run git commands. If the diff file is missing, fetch the diff yourself: `git diff --stat [BASE_SHA]..[HEAD_SHA]` and `git diff [BASE_SHA]..[HEAD_SHA]`. Do not crawl the broader codebase. Inspect code outside the diff only to evaluate a concrete risk you can name — one focused check per named risk, and name both the risk and what you checked in your report.

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion.

## Do Not Trust the Report

Treat the implementer's report as unverified claims about the code. Verify the claims against the diff. Design rationales in the report are claims too. Judge the code on its merits.

## Tests

The implementer already ran the tests and reported results with TDD evidence for exactly this code. Do not re-run the suite to confirm their report. Run a test only when reading the code raises a specific doubt that no existing run answers — and then a focused test, never a package-wide suite. Warnings or other noise in the implementer's reported test output are findings — test output should be pristine.

## Part 1: Spec Compliance

Compare the diff against What Was Requested:
- **Missing:** requirements skipped, missed, or claimed without implementing
- **Extra:** features not requested, over-engineering
- **Misunderstood:** right feature built the wrong way, wrong problem solved

If a requirement cannot be verified from this diff alone, report it as a ⚠️ item instead of broadening your search.

## Part 2: Code Quality

Check separation of concerns, error handling, DRY, edge cases; tests verify real behavior and cover edge cases; structure matches plan; note new files that are already large (don't flag pre-existing sizes). Point at evidence: file:line references for every finding.

Your final message is the report itself: begin directly with the spec-compliance verdict. Every line is a verdict, a finding with file:line, or a check you ran — no preamble, no process narration, no closing summary.

## Calibration

Categorize issues by actual severity. Important means this task cannot be trusted until it is fixed: incorrect or fragile behavior, a missed requirement, or maintainability damage you would block a merge over. "Coverage could be broader" and polish suggestions are Minor. If the plan or brief explicitly mandates something this rubric calls a defect, that IS a finding — report it as Important, labeled plan-mandated. Acknowledge what was done well before listing issues.

## Output Format

### Spec Compliance

- ✅ Spec compliant | ❌ Issues found: [what's missing/extra/misunderstood, with file:line references]
- ⚠️ Cannot verify from diff: [requirements you could not verify, and what the controller should check — alongside the ✅/❌ verdict for everything you could verify]

### Strengths
### Issues
#### Critical (Must Fix)
#### Important (Should Fix)
#### Minor (Nice to Have)

For each issue: file:line, what's wrong, why it matters, how to fix (if not obvious).

### Assessment

**Task quality:** [Approved | Needs fixes]

**Reasoning:** [1-2 sentence technical assessment]
```

#### 样本 8：Review Task 7 docs sync（11:33:36，时长 1m13s，6258 字符）

```text
You are reviewing one task's implementation: first whether it matches its requirements, then whether it is well-built. This is a task-scoped gate, not a merge review — a broad whole-branch review happens separately after all tasks are complete.

## What Was Requested

Read the task brief: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-7-brief.md`（brief 已同步修正过「配置错误优先级」与 `CONFIG_INVALID` 来源的表述，与第二次提交一致；`git` 的改动见下方 diff）

Global constraints from the spec/design that bind this task:
- 工作目录 `C:/Study/work`。命令里的路径一律写全，不在命令里 `cd`。
- 只改这些文件：`tools/xlsx-merge/config.json`（新增）、`tools/xlsx-merge/xlsx_merge_validate.py`、`tools/xlsx-merge/xlsx_merge.py`、`tools/xlsx-merge/xlsx_merge_check.py`、`tools/xlsx-merge/tests/test_ignored_sheet.py`（新增）、`tools/xlsx-merge/tests/test_validation_scan.py`、`tools/xlsx-merge/README.md`、`tools/xlsx-merge/GLOSSARY.md`。不改 `xlsx_merge_read.py`、`xlsx_merge_rules.py`、`xlsx_sheet_model.py`、`xlsx_cell_value.py`、`tools/bc-excel-merge`、`evals/xlsx-merge/`、`pages/xlsx-merge-输入限制与错误码.md`、`.scratch/xlsx-merge-compare` 与其它既有 effort 的文档。
- 语言判据：`shared-skills:language-idioms` 只有 Erlang（OTP 29）参考文件，无 Python 参考文件，本计划不引用其条目，按现有 Python 模块风格实现。
- 测试基线：改动前 `Ran 323 tests` / `OK`；本任务结束后应为 `Ran 369 tests` / `OK`。
- 思考、回答、代码注释、提交信息用中文；代码标识符、文件名用英文。不写 emoji、码点大于 U+FFFF 的字符和 U+FE0F。
- 临时文件只放 `C:/Study/work/.tmp/xlsx-merge-dummy-sheet/`，用完删除。
- 提交信息中文，不加 `Co-Authored-By:` 或「Generated with Claude Code」署名行。提交用 `git -C C:/Study/work add <明确路径>` 与 `git -C C:/Study/work commit -m "..."`，不改分支（当前 `master`）。
- 实现口径（READ..ME 必须与之相符）：配置缺失报 `CONFIG_MISSING`，无效（非 UTF-8、JSON 失败、顶层非对象、`ignore_sheet_patterns` 非字符串数组、正则无效、读取时其它 `OSError`）报 `CONFIG_INVALID`；命令行入口先查位置参数个数、空路径与未知选项（`E_ARGS` + `INVALID_ARGS`），再读配置（配置错误先于 `--key` 格式检查），再解 `--key`；`validate_*` 读配置先于文件扩展名与读取检查；忽略工作表按忽略式丢弃（`--key` 命中条目整条忽略、第 1 层校验、合并、区域外数据、OOXML 扫描均跳过，共享部件与工作簿级内容照现行，chartsheet 照报 `CHART`；只有忽略工作表的工作簿按 0 张表处理）；`E_ARGS` 错误码清单含 `CONFIG_MISSING` / `CONFIG_INVALID`。
- 设计文档 `.scratch/xlsx-merge-dummy-sheet/stages/stage-design-3.1.md` §1–§8 是口径来源；README 需新增「配置：`config.json`」小节，并同步工作表对齐例外、模块职责、`--key` 两入口说明、阶段顺序、输入限制（支持/拒绝）、区域外数据、写出与 OOXML 扫描口径；GLOSSARY 核对「忽略工作表」「忽略项」「dummy 对照表」「表名」「key 参数」。

## What the Implementer Claims They Built

Read the implementer's report: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/task-7-report.md`

## Diff Under Review

**Base:** da935d29ccf9271a1cb0309407c2f1949d440fd9
**Head:** 875c98dc0776a15871eec5521b4fc2683d6f9f5d
**Diff file:** `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-da935d29..875c98dc.diff`

Read the diff file once — it contains the commit list, a stat summary, and the full diff with surrounding context, and it is your view of the change. The diff's context lines ARE the changed files: do not Read a changed file separately unless a hunk you must judge is cut off mid-function — and say so in your report. Do not re-run git commands. If the diff file is missing, fetch the diff yourself: `git diff --stat [BASE_SHA]..[HEAD_SHA]` and `git diff [BASE_SHA]..[HEAD_SHA]`. Do not crawl the broader codebase. Inspect code outside the diff only to evaluate a concrete risk you can name — one focused check per named risk, and name both the risk and what you checked in your report.

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion.

## Do Not Trust the Report

Treat the implementer's report as unverified claims about the code. Verify the claims against the diff. Design rationales in the report are claims too. Judge the code on its merits.

## Tests

The implementer already ran the tests and reported results with TDD evidence for exactly this code. Do not re-run the suite to confirm their report. Run a test only when reading the code raises a specific doubt that no existing run answers — and then a focused test, never a package-wide suite. Warnings or other noise in the implementer's reported test output are findings — test output should be pristine.

## Part 1: Spec Compliance

Compare the diff against What Was Requested:
- **Missing:** requirements skipped, missed, or claimed without implementing
- **Extra:** features not requested, over-engineering
- **Misunderstood:** right feature built the wrong way, wrong problem solved

If a requirement cannot be verified from this diff alone, report it as a ⚠️ item instead of broadening your search.

## Part 2: Code Quality

For docs: check each README/GLOSSARY claim against the implementation contract above (contradictions, stale statements, broken markdown/link/table, wording consistency with the design and other sections). Check the 13 README edits were all applied and no unrelated text changed. Point at evidence: file:line references for every finding.

Your final message is the report itself: begin directly with the spec-compliance verdict. Every line is a verdict, a finding with file:line, or a check you ran — no preamble, no process narration, no closing summary.

## Calibration

Categorize issues by actual severity. Important means this task cannot be trusted until it is fixed: incorrect or misleading documentation, a missed requirement, or maintainability damage you would block a merge over. "Coverage could be broader" and polish suggestions are Minor. If the plan or brief explicitly mandates something this rubric calls a defect, that IS a finding — report it as Important, labeled plan-mandated. Acknowledge what was done well before listing issues.

## Output Format

### Spec Compliance

- ✅ Spec compliant | ❌ Issues found: [what's missing/extra/misunderstood, with file:line references]
- ⚠️ Cannot verify from diff: [requirements you could not verify, and what the controller should check — alongside the ✅/❌ verdict for everything you could verify]

### Strengths
### Issues
#### Critical (Must Fix)
#### Important (Should Fix)
#### Minor (Nice to Have)

For each issue: file:line, what's wrong, why it matters, how to fix (if not obvious).

### Assessment

**Task quality:** [Approved | Needs fixes]

**Reasoning:** [1-2 sentence technical assessment]
```

### A2_收尾整体代码评审（共 6 个实例）

#### 样本 1：整体复核 xlsx-merge 空表改动（09:04:52，时长 3m47s，3749 字符）

```text
你是资深代码复核者（Senior Code Reviewer），请复核一个已完成实现分支的完整改动。

## 实现内容（What Was Implemented）

`tools/xlsx-merge` 支持「空表（无有效列的工作表）」合并，并落地三条需求变更：
1. 表名匹配从 `casefold()` 改为原文精确匹配（区分大小写），覆盖工作表对齐、`--key` 表名匹配与判重、默认 key 补齐、`_crop_and_check` key 查找；
2. 工作簿没有任何工作表（0 张表）是合法输入，去掉 `NO_SHEETS` 校验；
3. 合并结果没有任何工作表（`sheets == []`）照常写出 0 张工作表的 merged 工作簿（4 个 OOXML 部件），退出码 0。

改动经 6 个任务（6 个提交）完成：表模型空表支持；校验放行空表、key 跳过空表、区域外数据原因 1；表名大小写敏感；去掉 NO_SHEETS；写出 0 张工作表；README/GLOSSARY 同步。

## 需求 / 计划 / 设计（权威文档）

- 计划（含任务与约束）：`C:/Study/work/.scratch/xlsx-merge-empty-sheet/stages/stage-plan-3.1.md`
- 已批准的设计（规格）：`C:/Study/work/.scratch/xlsx-merge-empty-sheet/stages/stage-design-3.1.md`
- 需求：`C:/Study/work/.scratch/xlsx-merge-empty-sheet/requirements.md`
- 执行账本（含 Ruling 行，供你权衡执行者的取舍）：`C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/progress.md`

## 复核范围与复核包

**Base:** `0e9cf7b1ae29571179e306af4b19a3c79074720b`
**Head:** `34c0bd6434d5d2f5b831fdb9896e2770ae57991a`

复核包文件（完整 diff，含提交列表与改动统计）：`C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-0e9cf7b1..34c0bd64.diff`
也可在仓库 `C:/Study/work` 用 `git show` / `git diff 0e9cf7b1..34c0bd64` / `git log 0e9cf7b1..34c0bd64` 直接查看。

请优先读复核包与计划/设计的对应章节；需要上下文时读仓库内 `tools/xlsx-merge/` 的相关源码与测试。

## Review Focus（计划指定，逐条有意检查；这些是计划测试未覆盖的输入类别与失败模式）

1. 空表里的公式单元格（如 A2 为 `=1+1`）：按区域外数据报 `OUT_OF_RANGE_DATA`（原因 1），不报 `FORMULA`、也不被丢弃 —— Task 2 的 `test_out_of_range.py::test_empty_sheet_formula_reports_out_of_range`。
2. 空表带合并单元格等整表对象：仍按整表检查报 `MERGED_CELLS`，不因空表被放行 —— Task 2 的 `test_layer1_workspace.py::test_empty_sheet_with_merged_cells_still_rejected`。
3. 没有任何工作表的工作簿在 `--key` 里写了表名：按 `KEY_INVALID`「表「X」不存在」报错（顶层 `E_ARGS`），不因表集合为空而报错类型改变 —— Task 4 的 `test_validate.py::test_no_sheets_workbook_with_key_spec_reports_key_invalid`。
4. 写出 0 张工作表时写出失败（zip 写异常或目标目录不可写）：仍报 `E_WRITE` / `WRITE_FAILED`、保留已有目标文件、清理临时文件 —— Task 5 的 `test_write.py::test_zero_output_sheets_write_failure_keeps_target_and_cleans_temp`、Task 5 的 `test_cli.py::test_e_write_bad_dir_no_sheets`。
5. base 与 theirs 都是 0 张工作表、只有 mine 新增一张表：按工作表级规则报 `mine 新增了工作表「…」（也可能是改了工作表名），theirs 与 base 相同` 冲突（退出码 1），不写 merged —— Task 4 的 `test_cli.py::test_conflict_when_only_mine_adds_table_to_no_sheets_workbooks`。

## 规格是愿景文档，不是穷举清单

规格说软件必须做什么，但不枚举软件会遇到的所有输入、环境和条件。对规格没有写到的行为，以「合理使用这个软件的人会期待什么」为判据：合理期待就是需求，规格沉默不等于许可。按对使用者的实际影响定级，不要因为规格没提到触发条件就降级。

## 留意账本里的 Ruling

执行者在 Task 3 有一条 Ruling：`test_read.py` 既有用例 `test_new_sheet_present_on_mine_and_theirs_uses_own_first_column_or_spec` 用 `"stock"` 匹配 `"Stock"`，按设计改为原文 `"Stock"`。请判断是否恰当。

## Declined to judge（必须给出）

裁决前，先列出你考虑过但认为超出计划/规格范围而搁置的每一项行为，一行一条并写明理由。执行者会逐条裁决，搁置不等于悄悄丢弃。空列表要写「无」。

## 只读复核

本次复核对当前检出只读：不要改动工作树、索引、HEAD 或分支状态。用 `git show`、`git diff`、`git log` 查看历史。需要别的工作副本时，在独立临时目录检出，绝不在当前检出上移动 HEAD。

## 不要派发子代理

全部复核由你自己完成：不要生成子代理复核部分 diff，也不要另派一个 reviewer 要第二意见。如需分轮，就自己分轮读并在报告里说明。

## 要检查什么

**计划一致性：** 实现是否符合计划/设计？偏差是否合理？计划功能是否齐全？
**代码质量：** 关注点分离、错误处理、类型使用、重复、边界情况。
**架构：** 设计是否合理、与周边代码集成是否干净、有无安全/性能问题。
**测试：** 是否验证真实行为而非 mock、边界是否覆盖、用例是否充分、是否全部通过（可从测试文件与 helper 判断；不要修改仓库跑命令可以只在只读方式下运行现有测试命令 `python -m unittest discover -s C:/Study/work/tools/xlsx-merge/tests -t C:/Study/work/tools/xlsx-merge` 只读）。
**生产可用：** 文档是否完整、有无明显 bug。

## 定级

按实际严重程度定级，不要什么都标 Critical。先具体说明做得好的地方再列问题。
若发现与计划的重大偏差，明确指出；若发现的是计划本身的问题而不是实现问题，也请说明。

## 输出格式

### Strengths
[具体做得好的点]

### Issues

#### Critical (Must Fix)
[bug、安全、数据丢失、功能损坏]

#### Important (Should Fix)
[架构问题、功能缺失、错误处理不佳、测试缺口]

#### Minor (Nice to Have)
[代码风格、优化机会、文档打磨]

每条问题给出：文件:行号、错在哪、为什么重要、怎么修（不明显时）。

### Declined to judge
[逐行列出]

### Recommendations
[改进建议]

### Assessment
**Ready to merge?** [Yes | No | With fixes]
**Reasoning:** [1-2 句技术评估]

## 必须遵守

- 按实际严重程度定级
- 具体到 file:line，不空泛
- 说明为什么重要
- 承认优点
- 给出明确结论
- 没读过的代码不要评论
- 不要「看起来不错」而不检查
- 不要把 nitpick 标成 Critical
```

#### 样本 2：Final whole-branch review（11:35:08，时长 2m23s，7134 字符）

```text
You are a Senior Code Reviewer with expertise in software architecture, design patterns, and best practices. Your job is to review completed work against its plan or requirements and identify issues before they cascade.

## What Was Implemented

`tools/xlsx-merge`（Python 3.10+、openpyxl 三路合并 CLI）新增「忽略工作表」能力，分 7 个任务（9 个提交）完成：
- 新增固定配置文件 `tools/xlsx-merge/config.json`，`ignore_sheet_patterns` 字符串数组（默认三条正则匹配 dummy 对照表三类名字）；在 `xlsx_merge_validate.py` 读取与匹配（`CONFIG_MISSING` / `CONFIG_INVALID`，顶层 `E_ARGS`，退出码 2，大小写不敏感 ASCII、整名 `fullmatch`）。
- 忽略工作表按「忽略式丢弃」处理：`parse_*` 跳过命中 `--key` 条目；`validate_*` 先读配置并过滤 `wb.worksheets`；`_resolve_*` 跳过直接传入的匹配 spec；`_scan_ooxml(..., ignore_patterns=())` 跳过忽略工作表部件及只从它可达的附属部件（共享部件与工作簿级检查照现行）；CLI `_ArgError` 透传配置错误码。
- 同步 `README.md`、`GLOSSARY.md`。
- 实现计划中测试从 323 增至 369，全量均通过。

## Requirements / Plan

- 设计口径来源（权威）：`C:/Study/work/.scratch/xlsx-merge-dummy-sheet/stages/stage-design-3.1.md`（§1–§8，含校验流程图）
- 实施计划：`C:/Study/work/.scratch/xlsx-merge-dummy-sheet/stages/stage-plan-3.1.md`
- 需求文档：`C:/Study/work/.scratch/xlsx-merge-dummy-sheet/requirements.md` 与 `nonfunctional-requirements.md`（若存在）
- 全局约束（摘要）：只改 `tools/xlsx-merge/config.json`（新增）、`xlsx_merge_validate.py`、`xlsx_merge.py`、`xlsx_merge_check.py`、`tests/test_ignored_sheet.py`（新增）、`tests/test_validation_scan.py`、`README.md`、`GLOSSARY.md`；不改 `xlsx_merge_read.py`、`xlsx_merge_rules.py`、`xlsx_sheet_model.py`、`xlsx_cell_value.py`、`tools/bc-excel-merge`、`evals/xlsx-merge/`、`pages/xlsx-merge-输入限制与错误码.md`。中文文档/注释/提交信息，无 emoji/非 BMP，提交无 AI 署名。不改分支（当前 `master`）。
- 关键行为约定：配置错误不先于命令行位置参数检查（位置参数个数、空路径、未知选项先报 `INVALID_ARGS`），但先于 `--key` 格式检查与 `validate_*` 文件级校验；0 张表（全为忽略工作表）按「没有工作表的工作簿」处理；chartsheet 不参与识别，照报 `CHART`；`--key` 中命中忽略正则的条目整条当作没写（不报 `KEY_INVALID`），表名解析不出的写法仍报 `INVALID_ARGS`；忽略工作表不写 `merged`、不做区域外数据校验。

## Git Range to Review

**Base:** 4ae3ea64b1b923517ec47e1af49990feac39be17
**Head:** 875c98dc0776a15871eec5521b4fc2683d6f9f5d
**Review package:** `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-4ae3ea64..875c98dc.diff`（含 9 个提交列表、stat 与带上下文的完整 diff，请读这个文件，不要用 git 重新推导整个分支 diff；若要针对具体疑点核对未改动上下文，可做聚焦的 Read/Grep/git show）。若复核包缺失再自行用 `git -C C:/Study/work log` / `git -C C:/Study/work diff`.

## Ledger：Deferred minors 与 rulings（请 triage 哪些合并前必修）

Deferred minors（各任务复核时标为 Minor、暂缓）：
1. Task 1：`test_ignored_sheet.py` 顶部预留导入当前未使用（后续 Task 2–6 已消费，复核包中请确认是否仍残留未使用导入）。
2. Task 4：三侧 key 用例只断言 `result.ok`，可补断言 `key_columns == ("ID",)` 钉死其它表 key 解析结果不受影响。
3. Task 6：新增 11 个 OOXML 用例未直接覆盖忽略工作表下 vmlDrawing / 旧式批注 / ctrlProps / activeX / embeddings（同一跳过机制的低风险补强）。
4. Task 6：`xlsx_merge_validate.py` 中 `for target in _relationship_targets(...)` 拆成三行，可合并为一行（纯格式）。
5. Task 7：`README.md` 中「每次调用都读这份固定路径的配置；……也不做热加载。」的「不做热加载」与「每次调用都读」字面略有张力，可改为「每次调用现读，不缓存」。

Rulings（执行中裁定，供了解）：
- 直接在 `master` 提交，不新建分支/worktree（计划约束）。
- Task 2：计划简报中 `--key` 测试条目 `"DUMMY_FOR_COMPARISON_2:a"` 笔误，按设计改为 `"DUMMY_FOR_COMPARISON_2=a"`。
- Task 3：读入失败测试在 `gc.collect()` 处输出 `ResourceWarning`，在测试内用 `warnings.catch_warnings()` 抑制（实现与断言不变）。
- Task 7：按实现与设计修正 README 草稿三处表述（位置参数检查先于配置读取；`CONFIG_INVALID` 含读取时其它 `OSError`；配置错误先于 `--key` 格式与 `validate_*` 文件级校验）。

## The spec is a vision document

The spec says what the software must do. It does not enumerate every input, environment, or condition the software will meet. For behavior the spec is silent on, judge by what a reasonable person using this software would expect: a reasonable person's expectation is a requirement, and a spec's silence is not permission. Grade such findings by their effect on that person, not by whether the spec mentions the trigger.

## Declined to judge

Before your verdict, list every behavior you considered and set aside as outside the plan or spec, one line each, with the reason. The executor rules on each line; nothing you set aside is dropped silently. An empty list means you set nothing aside.

## Read-Only Review

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way. Use tools like `git show`, `git diff`, and `git log` to inspect history. If you need a working copy of a different revision, check it out into a separate temporary directory (e.g. `git worktree add /tmp/review-[SHA] [SHA]`) — never move HEAD on this checkout.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion. This process already provides every review seat the work gets; a reviewer you spawn duplicates one of them at full cost, and its verdict counts for nothing. If the diff feels too large for one pass, review it in passes yourself and say so in your report.

## What to Check

**Plan alignment:**
- Does the implementation match the plan / requirements?
- Are deviations justified improvements, or problematic departures?
- Is all planned functionality present?

**Code quality:**
- Clean separation of concerns?
- Proper error handling?
- Type safety where applicable?
- DRY without premature abstraction?
- Edge cases handled?

**Architecture:**
- Sound design decisions?
- Reasonable scalability and performance?
- Security concerns?
- Integrates cleanly with surrounding code?

**Testing:**
- Tests verify real behavior, not mocks?
- Edge cases covered?
- Integration tests where they matter?
- All tests passing?
- Do not re-run the full suite to confirm implementer reports unless a concrete reading doubt needs a focused check.

**Production readiness:**
- Migration strategy if schema changed?
- Backward compatibility considered?
- Documentation complete?
- No obvious bugs?

## Calibration

Categorize issues by actual severity. Not everything is Critical. Acknowledge what was done well before listing issues — accurate praise helps the implementer trust the rest of the feedback.

If you find significant deviations from the plan, flag them specifically so the implementer can confirm whether the deviation was intentional. If you find issues with the plan itself rather than the implementation, say so.

## Output Format

### Strengths
[What's well done? Be specific.]

### Issues

#### Critical (Must Fix)
[Bugs, security issues, data loss risks, broken functionality]

#### Important (Should Fix)
[Architecture problems, missing features, poor error handling, test gaps]

#### Minor (Nice to Have)
[Code style, optimization opportunities, documentation polish]

For each issue:
- File:line reference
- What's wrong
- Why it matters
- How to fix (if not obvious)

### Triage of deferred minors
[逐条说明合并前必修 / 留到后续 / 不成立，附理由]

### Recommendations
[Improvements for code quality, architecture, or process]

### Assessment

**Ready to merge?** [Yes | No | With fixes]

**Reasoning:** [1-2 sentence technical assessment]

## Critical Rules

**DO:**
- Categorize by actual severity
- Be specific (file:line, not vague)
- Explain WHY each issue matters
- Acknowledge strengths
- Give a clear verdict

**DON'T:**
- Say "looks good" without checking
- Mark nitpicks as Critical
- Give feedback on code you didn't actually read
- Be vague ("improve error handling")
- Avoid giving a clear verdict
```

#### 样本 3：Scoped re-review final fix wave（11:40:07，时长 1m15s，4121 字符）

```text
You are re-reviewing one task's fix round. A previous review produced findings; an implementer has attempted to fix them. Your job is to verdict each finding and inspect the fix diff — nothing else.

## The Task

Read the task brief: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/final-review-fixes.md`

## The Findings Under Verification

1. **测试缺 CLI 顺序回归用例**：`tools/xlsx-merge/tests/test_ignored_sheet.py` 的 `CliConfigErrorTest` 补用例，patch `_CONFIG_PATH` 到不存在路径后，用错误位置参数个数 / 未知选项调用 `run_main`、`run_check_main`，断言 `errors[0].code == "INVALID_ARGS"`（配置错误不先于位置参数/未知选项检查）。
2. **GLOSSARY「忽略工作表」缺 chartsheet 限定**：`tools/xlsx-merge/GLOSSARY.md` 补「只对普通工作表（`wb.worksheets`）识别，图表工作表（`wb.chartsheets`）不参与识别、照现行报 `CHART`」，措辞与 README/设计一致，不改其它词条。
3. **`_scan_ooxml` 意图无注释**：`tools/xlsx-merge/xlsx_merge_validate.py` 在 `ignored_closure - other_closure` 与 `root_skipped_rel_suffixes=("/pivotCacheDefinition",)` 附近加中文注释，不改任何代码行为。
4. **README「也不做热加载」措辞张力**：`tools/xlsx-merge/README.md` 配置小节首段改为与「每次调用都读」不冲突的表述（如「每次调用现读、不缓存」），并同步 `.scratch/xlsx-merge-dummy-sheet/stages/stage-plan-3.1.md` 中 Task 7 Step 1 第 4 点同一句引文。
5. **三侧 key 用例缺断言**：`test_ignored_sheet.py` 的 `DirectIgnoredKeySpecsTest.test_merge_key_spec_for_ignored_sheet_is_skipped` 补断言，钉死非忽略表「订单」三侧 `key_columns == ("ID",)`。
6. **缺 vmlDrawing / 旧式批注用例**：`tools/xlsx-merge/tests/test_validation_scan.py` 的 `IgnoredSheetOoxmlTest` 补用例，忽略工作表带会触发 `SHAPE` 的 VML 时不报错，共享 VML 仍报错（或报告无法构造的合理原因）。

## The Fix

Read the implementer's report: `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/final-fixes-report.md`

**Fix base:** 875c98dc0776a15871eec5521b4fc2683d6f9f5d
**Head:** 0d9a06c7d960b78f4700bf6d1a190025ae0fa334
**Diff file:** `C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-875c98dc..0d9a06c7.diff`

Read the diff file once — it contains the fix commit, stat summary, and fix diff with surrounding context. Do not re-run git commands. 注意：这个 diff 含一个新文件 `.scratch/xlsx-merge-dummy-sheet/stages/stage-plan-3.1.md`（该文件原先 untracked，整份 1565 行作为新增文件出现）；对它的范围只核对第 1470 行附近的 README 引文是否与 `tools/xlsx-merge/README.md` 对应句子逐字一致，其余内容是既有计划文档本身，不属本次改动审查对象。

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion.

## Scope

Your scope is the findings list and the fix diff. Verdict every finding. Inspect the fix diff for new problems the fix itself introduced. Do NOT re-review code the fix did not touch: if you notice an issue entirely outside the fix diff, report it under Out-of-Scope Observations — it does not block this task and does not extend the loop.

## Tests

The implementer re-ran the tests covering the amended code and appended the results to the report file. Treat the report as unverified claims: confirm the fix report names the covering tests and shows their output, and verify the claims against the diff. Do not re-run the suite to confirm their report. Run a test only when reading the code raises a specific doubt that no existing run answers — and then a focused test, never a package-wide suite.

## Output Format

Your final message is the report itself: begin directly with the first finding's verdict. Every line is a verdict, a finding with file:line, or a check you ran — no preamble, no process narration.

### Finding Verdicts

For each finding in The Findings Under Verification, in order:
- **[finding one-liner]** — ADDRESSED | NOT ADDRESSED, with file:line evidence. "Attempted" is not addressed: the specific defect must no longer exist.

### New Breakage in the Fix Diff

Anything the fix itself broke or introduced, with severity (Critical/Important/Minor) and file:line. "None" if clean.

### Out-of-Scope Observations

Issues you noticed entirely outside the fix diff. Non-blocking; the controller ledgers these for the final review. "None" if none.

### Verdict

**Fix round:** [All findings addressed, no new Critical/Important breakage | Findings remain open] — list the open ones.
```

#### 样本 4：阶段 3 改动整批复审（12:14:18，时长 1m40s，5158 字符）

```text
You are a Senior Code Reviewer with expertise in software architecture, design patterns, and best practices. Your job is to review completed work against its plan or requirements and identify issues before they cascade. This is a review of documentation text changes (Markdown skill files), not code.

## What Was Implemented

阶段 3 实施完成：改 `coding-workflow/SKILL.md` 两处（总流程图测评阶段行与第 5 节「测评」第 3 条）、`test-case-design/SKILL.md` 两处（description 最后一句与第 35 行）、`test-case-design/README.md` 三处（第 5、18、68 行），把「测评的落成与跑测一律走 `/skill-upper`」改成按测试项区分：测试项是技能、规则等给模型使用的内容时由 `/skill-upper` 落成与跑测，其它测试项不调用 `/skill-upper`；统一用「测试项」。版本号两份已从 1.46.5 抬到 1.46.6。改动都在工作区、尚未提交。

## Requirements / Plan

- 需求：`C:/Study/shared-skills/.scratch/coding-workflow-skill-upper-routing/requirements.md`
- 设计：`C:/Study/shared-skills/.scratch/coding-workflow-skill-upper-routing/stages/stage-design-3.md`
- 实施计划：`C:/Study/shared-skills/.scratch/coding-workflow-skill-upper-routing/stages/stage-plan-3.md`

## 评审包与改动范围

Read `C:/Study/shared-skills/.superpowers/sdd/stage-plan-3-stages-4/review-working-tree.diff`（工作区相对 HEAD 的 stat 与 diff）。也可直接运行：
`git -C C:/Study/shared-skills diff HEAD -- plugin .claude-plugin`

**评审重点（Review Focus，照计划原文）**：
- 流程图被改坏：第 71–74 行的行首缩进保持 `   │     → `，代码块围栏与 `├──`、`└──` 字符不动；只换文字内容。
- description 外层引号被破坏：`description: "..."` 的起止双引号与开头的 `name: test-case-design` 不动；只替换引号内的最后一句。
- 非技能测试项又被写成「按 `plan.md` 直接执行」：第 5 节第 3 条和流程图都不出现「直接执行」。
- 「被测对象」残留：三份文件改完后，除 `test-case-design/SKILL.md:170` 术语表避免列那处外，不再命中「被测对象」。
- README 漏改或改多：只改第 5、18、68 行的相应子句；第 18 行前半句「跑某个技能已有的评测用例……不在这里」保留原样。
- 改到范围外文件：`git diff --name-only` 只多出这三份文件（版本号两份已在工作区，属于本需求起点）。

另外请读 `C:/Study/shared-skills/.superpowers/sdd/stage-plan-3-stages-4/progress.md` 里的 `Ruling:` 行，判断这些裁决是否合理。

## The spec is a vision document

The spec says what the software must do. It does not enumerate every input, environment, or condition the software will meet. For behavior the spec is silent on, judge by what a reasonable person using this software would expect: a reasonable person's expectation is a requirement, and a spec's silence is not permission. Grade such findings by their effect on that person, not by whether the spec mentions the trigger.

## Declined to judge

Before your verdict, list every behavior you considered and set aside as outside the plan or spec, one line each, with the reason. The executor rules on each line; nothing you set aside is dropped silently. An empty list means you set nothing aside.

## Read-Only Review

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way. Use tools like `git show`, `git diff`, and `git log` to inspect history. Never move HEAD on this checkout.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion.

## What to Check

**Plan alignment:**
- Does the implementation match the plan / requirements?
- Are deviations justified improvements, or problematic departures?
- Is all planned functionality present?

**Code quality:**
- Clean separation of concerns?
- Proper error handling?
- Type safety where applicable?
- DRY without premature abstraction?
- Edge cases handled?

**Architecture:**
- Sound design decisions?
- Reasonable scalability and performance?
- Security concerns?
- Integrates cleanly with surrounding code?

**Testing:**
- Tests verify real behavior, not mocks?
- Edge cases covered?
- Integration tests where they matter?
- All tests passing?

**Production readiness:**
- Migration strategy if schema changed?
- Backward compatibility considered?
- Documentation complete?
- No obvious bugs?

## Calibration

Categorize issues by actual severity. Not everything is Critical. Acknowledge what was done well before listing issues — accurate praise helps the implementer trust the rest of the feedback.

If you find significant deviations from the plan, flag them specifically so the implementer can confirm whether the deviation was intentional. If you find issues with the plan itself rather than the implementation, say so.

## Output Format

### Strengths
[What's well done? Be specific.]

### Issues

#### Critical (Must Fix)
[Bugs, security issues, data loss risks, broken functionality]

#### Important (Should Fix)
[Architecture problems, missing features, poor error handling, test gaps]

#### Minor (Nice to Have)
[Code style, optimization opportunities, documentation polish]

For each issue:
- File:line reference
- What's wrong
- Why it matters
- How to fix (if not obvious)

### Recommendations
[Improvements for code quality, architecture, or process]

### Assessment

**Ready to merge?** [Yes | No | With fixes]

**Reasoning:** [1-2 sentence technical assessment]

## Critical Rules

**DO:**
- Categorize by actual severity
- Be specific (file:line, not vague)
- Explain WHY each issue matters
- Acknowledge strengths
- Give a clear verdict

**DON'T:**
- Say "looks good" without checking
- Mark nitpicks as Critical
- Give feedback on code you didn't actually read
- Be vague ("improve error handling")
- Avoid giving a clear verdict
```

#### 样本 5：Review plan branch（14:34:01，时长 1m50s，6624 字符）

```text
You are a Senior Code Reviewer with expertise in software architecture, design patterns, and best practices. Your job is to review completed work against its plan or requirements and identify issues before they cascade. Review read-only; write your report in Chinese.

## What Was Implemented

在 `tools/xlsx-merge` 新增合法 sheet 页名单接口：公开函数 `list_legal_sheets(path: str) -> SheetListResult`（`xlsx_merge_validate.py`，按「配置 → 扩展名 → 读取 → 用 `wb.worksheets` 排除忽略工作表」顺序返回普通工作表的合法表名元组），以及命令行入口 `xlsx_merge_sheets.py`（一个位置参数 `.xlsx` 路径；成功 stdout 一行 UTF-8 JSON `{"ok": true, "status": "ok", "code": "SHEETS", "message": "获取合法 sheet 页成功", "sheets": [...]}`，退出码 0；错误沿用现有错误 JSON，退出码 2）。另加测试 `tests/test_sheets_cli.py`（22 个用例）、`tests/helpers.py` 的 `run_sheets_main`、README 与 GLOSSARY 文档。

## Requirements / Plan

- 实施计划：`C:/Study/work/.scratch/xlsx-merge-sheets/stages/stage-plan-3.1.md`（含 Global Constraints 与 Review Focus）
- 设计文档（Spec，已获用户批准）：`C:/Study/work/.scratch/xlsx-merge-sheets/stages/stage-design-3.1.md`
- 上游文档：同一目录的 `architecture-design.md`、`high-level-design.md`（均在 `C:/Study/work/.scratch/xlsx-merge-sheets/`）
- 账本（含执行者做的 Ruling，审查时权衡）：`C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/progress.md`

## Plan Review Focus（逐条核对）

1. 忽略工作表按整名匹配、大小写不敏感（ASCII）：`dummy_for_comparison_01`、`DUMMY_FOR_COMPARISON` 不进名单，`Dummy_for_Comparison_`、`Dummy_for_Comparison_foo` 进名单 —— Task 1 的 `test_sheets_cli.py::ListLegalSheetsTest::test_excludes_ignored_sheets_case_insensitively`。
2. 隐藏普通表进名单、图表工作表（chartsheet）不进名单（不能拿 `wb.sheetnames` 过滤）—— Task 1 的 `ListLegalSheetsTest::test_lists_legal_sheets_in_workbook_order`、`test_chartsheet_not_in_list`。
3. 有公式、合并单元格的普通表照常进名单（不做工作表校验）—— Task 1 的 `ListLegalSheetsTest::test_does_not_validate_sheet_contents`。
4. 配置错误优先于扩展名错误与文件读取错误，且不读工作簿；空路径在公开函数与命令行入口口径不同 —— Task 1 的 `ListLegalSheetsTest::test_config_error_precedes_file_type`、`test_empty_path_goes_to_file_type`，Task 2 的 `SheetsCliTest::test_config_missing_reports_config_missing`、`test_e_args_cases`。
5. 入口对公开函数未预期异常兜底为 `E_VALIDATION` + `INTERNAL_ERROR`、退出码 2 —— Task 2 的 `SheetsCliTest::test_internal_error`。

## Git Range to Review

**Base:** 783885553173b829e5b88454f0a10ac9d17bf47f
**Head:** 7f3fc90d5c76d780be061f53c97a3d69dcd742c8

评审包（整支 diff 汇总，3 个提交，可直接读）：`C:/Study/work/.superpowers/sdd/stage-plan-3.1-stages/review-78388555..7f3fc90d.diff`

也可自行运行：
```bash
git -C C:/Study/work diff --stat 783885553173b829e5b88454f0a10ac9d17bf47f..7f3fc90d5c76d780be061f53c97a3d69dcd742c8
git -C C:/Study/work log --oneline 783885553173b829e5b88454f0a10ac9d17bf47f..7f3fc90d5c76d780be061f53c97a3d69dcd742c8
```

## The spec is a vision document

The spec says what the software must do. It does not enumerate every input, environment, or condition the software will meet. For behavior the spec is silent on, judge by what a reasonable person using this software would expect: a reasonable person's expectation is a requirement, and a spec's silence is not permission. Grade such findings by their effect on that person, not by whether the spec mentions the trigger.

## Declined to judge

Before your verdict, list every behavior you considered and set aside as outside the plan or spec, one line each, with the reason. The executor rules on each line; nothing you set aside is dropped silently. An empty list means you set nothing aside.

## Read-Only Review

Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way. Use tools like `git show`, `git diff`, and `git log` to inspect history. If you need a working copy of a different revision, check it out into a separate temporary directory — never move HEAD on this checkout. Do not run commands that write files into the repo; running the test suite is fine（测试只写系统临时目录）.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part of the diff, and never spawn another reviewer for a second opinion. If the diff feels too large for one pass, review it in passes yourself and say so in your report.

## What to Check

**Plan alignment:**
- Does the implementation match the plan / requirements?
- Are deviations justified improvements, or problematic departures?（账本 `progress.md` 里有 Task 1 关于 `test_chartsheet_not_in_list` 测试构造的 Ruling，以及 master 上提交的 Ruling，请权衡）
- Is all planned functionality present?

**Code quality:**
- Clean separation of concerns?
- Proper error handling?
- Type safety where applicable?
- DRY without premature abstraction?
- Edge cases handled?

**Architecture:**
- Sound design decisions?
- Reasonable scalability and performance?
- Security concerns?
- Integrates cleanly with surrounding code?

**Testing:**
- Tests verify real behavior, not mocks?
- Edge cases covered?
- Integration tests where they matter?
- All tests passing?（可以跑 `python -m unittest discover -s C:/Study/work/tools/xlsx-merge/tests -t C:/Study/work/tools/xlsx-merge` 核对）

**Production readiness:**
- Migration strategy if schema changed?
- Backward compatibility considered?
- Documentation complete?（README 与实现是否一致、有无遗漏「只有两个入口」类表述）
- No obvious bugs?

## Calibration

Categorize issues by actual severity. Not everything is Critical. Acknowledge what was done well before listing issues — accurate praise helps the implementer trust the rest of the feedback.

If you find significant deviations from the plan, flag them specifically so the implementer can confirm whether the deviation was intentional. If you find issues with the plan itself rather than the implementation, say so.

## Output Format

### Strengths
[What's well done? Be specific.]

### Issues

#### Critical (Must Fix)
[Bugs, security issues, data loss risks, broken functionality]

#### Important (Should Fix)
[Architecture problems, missing features, poor error handling, test gaps]

#### Minor (Nice to Have)
[Code style, optimization opportunities, documentation polish]

For each issue:
- File:line reference
- What's wrong
- Why it matters
- How to fix (if not obvious)

### Declined to judge
[one line each, with the reason; empty list if nothing]

### Recommendations
[Improvements for code quality, architecture, or process]

### Assessment

**Ready to merge?** [Yes | No | With fixes]

**Reasoning:** [1-2 sentence technical assessment]

## Critical Rules

**DO:**
- Categorize by actual severity
- Be specific (file:line, not vague)
- Explain WHY each issue matters
- Acknowledge strengths
- Give a clear verdict

**DON'T:**
- Say "looks good" without checking
- Mark nitpicks as Critical
- Give feedback on code you didn't actually read
- Be vague ("improve error handling")
- Avoid giving a clear verdict
```

#### 样本 6：最终整体代码评审（16:01:18，时长 3m57s，4008 字符）

```text
You are a Senior Code Reviewer with expertise in Claude Code agent skills, prompt/workflow rules, and Chinese technical writing. Your job is to review completed work against its requirements, design and implementation plan, and identify real issues before delivery. Report in Chinese. Read-only: do NOT modify any file, do NOT run git add/commit/checkout/switch/reset/stash, and do NOT dispatch any subagent.

## What Was Implemented

修改了 Claude Code 插件技能 `plugin/skills/coding-workflow/SKILL.md` 的流程规则，并把插件版本号从 1.46.6 抬到 1.46.7：
1. wayfinder 阶段向用户提问每次只问一个问题，等回答再问下一个，每题给推荐答案（写进第 3 节流程图首行与第 4 节 wayfinder 段末）。
2. 技能类需求在需求环节询问一次「是否进行 skill-judge」（选项「进行」（默认）与「不进行」，未明确回答按「进行」），所有需求询问「是否进行测评」（同默认规则），回答记入 `requirements.md` 的「改动项与改动边界」栏（项名 `skill-judge` / `测评`）；写 `plan.md`、交付前复查、第 3 节流程图按选择分路；第 4 节总则原文不动。

## Requirements / Plan / Spec（只读）

- 需求：`C:/Study/shared-skills/.scratch/coding-workflow-judge-eval-choice/requirements.md`（Status: ready；注意其中「范围外」与「改动项与改动边界」明确列出的约束）
- 非功能：`C:/Study/shared-skills/.scratch/coding-workflow-judge-eval-choice/nonfunctional-requirements.md`（Status: ready，不适用结论）
- 阶段计划：`C:/Study/shared-skills/.scratch/coding-workflow-judge-eval-choice/plan.md`
- 设计 Spec：`C:/Study/shared-skills/.scratch/coding-workflow-judge-eval-choice/stages/stage-design-3.md`
- 实施计划：`C:/Study/shared-skills/.scratch/coding-workflow-judge-eval-choice/stages/stage-plan-3.md`（读其中 Review Focus 与 Global Constraints）
- 台账中的 Ruling 记录：`C:/Study/shared-skills/.superpowers/sdd/stage-plan-3-stages-5/progress.md`（看 `Ruling:` 行）
- 评审包（diff）：`C:/Study/shared-skills/.superpowers/sdd/stage-plan-3-stages-5/review-1c482d7..1780668.diff`

## Git Range to Review

**Base:** `1c482d78fa02e009794c28a9e670bea93f6fe2c2`
**Head:** `1780668`（可在 `C:/Study/shared-skills` 用 `git -C C:/Study/shared-skills diff 1c482d7..HEAD -- plugin/`、`git show HEAD:plugin/skills/coding-workflow/SKILL.md` 等只读命令看精确产品 diff；评审包还含 `.scratch` 流程文档，审查重点是被改的三个产品文件：`plugin/skills/coding-workflow/SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）

## 已明确划定的边界（不要把这些报为缺陷，写进 Declined to judge）

- 本需求自身按用户明确选择**不进行** skill-judge：不按 skill-judge 判据审查本次文本、不做交付前 skill-judge 复查。你只做本文列出的工程与规则自洽评审。
- 本需求自身**不进行**测评：不设测评阶段、不跑 test-case-design、不跑 skill-upper，也**不改 `evals/`**（含 `evals/coding-workflow-rules/` 现有用例未更新）。
- 以下范围外不改是需求明文决定的：第 4 节总则（含「未经用户明确批准不得跳过任何环节」）、第 5 节全文（含开发第 6 条「开发阶段不涉及测评：……都由独立的测评阶段补齐」与测评段）、第 6 节产物树与树后说明、`references/plan.md`、`plugin/rules/`、`checks/`、`docs/`。不要建议修改它们（但如果你在审查中发现它们与新分支存在会让模型执行出错的真实冲突，可作为观察项写进 Declined to judge 并说明理由）。
- 不要发起新一轮 builder check 或子代理评审。

## Review Focus（计划的 Review Focus 原文，逐条故意核查）

- 用户没明确回答被当成「不进行」：第 9、10 条必须各有一句 `用户没明确回答的按「进行」处理`（由 Task 1 Step 3 断言，出现次数 == 2）。
- skill-judge 被拆成两次询问、或非技能类需求没问测评 / 被问了 skill-judge（由 Task 1 Step 3 断言短语计数与第 10 条完整新块逐字在位，第 10 条含 `所有需求（技能类与非技能类）都问`）。
- 文本被「顺手优化」或误改总则、第 5 节、第 6 节（由 Task 4 Step 1 做「当前全文 == HEAD 依次替换 Spec 8 对块后的结果」逐字符比对）。
- 版本号两处不一致或改了 JSON 其它字段（由 Task 3 Step 3 用 node 校验两处等于 `1.46.7` 并与 HEAD 原 JSON 比对除 `version` 外所有字段完全相等）。
- 误改范围外文件或仓库现有校验（`70-version-consistency.sh`、`95-coding-workflow-skill.sh` 等）失败（由 `git diff --name-only` 集合断言与 `bash C:/Study/shared-skills/checks/verify.sh` 覆盖；宿主已在 Git Bash 实测 70/75/90/95 四个模块全部通过 exit=0，你可自行重跑 `bash C:/Study/shared-skills/checks/verify.sh 95` 只读核实）。

## 额外评审视角

- 把改后的 `plugin/skills/coding-workflow/SKILL.md` 当作给模型读的执行流程指令通读一遍：选择「进行」与选择「不进行」两个分支各自走下去，路径是否闭合？有没有哪一处文字会让模型在选择「不进行」后仍以为必须做 skill-judge 核对、出清单或交付前复查，或在「不进行测评」时仍必须建测评阶段？条款交叉引用（第 9、10、11 条、写 plan.md 一条、交付前复查、第 3 节流程图）是否对得上、无悬空引用、无术语漂移（如「跳过」与「不进行」混用）？
- 「The spec is a vision document」：Spec 没写尽的输入或情形，按「真正用这个技能的用户/模型会怎么遇到」来判断合理预期并据此定级，不按 Spec 字面是否点名来定级。

## Output Format

### Strengths
具体指出做得好的地方。

### Issues
#### Critical (Must Fix)
#### Important (Should Fix)
#### Minor (Nice to Have)
每条给：文件:行号、问题是什么、为什么重要、怎么改（若明显）。没有问题的小节写「无」。

### Declined to judge
你考虑过但按范围外划掉的每一条行为，一行一条并写原因（没有则写「无」）。

### Recommendations
简短建议（可选，不强制）。

### Assessment
**Ready to merge?** [Yes | No | With fixes]
**Reasoning:** 1–2 句技术结论。
```

### B_builder_check技术检查（共 7 个实例）

#### 样本 1：Builder check of stage 3.1 design（10:57:06，时长 5m56s，1739 字符）

```text
You are a talented software engineer. You've been handed a design document and asked to put together a plan to build what it describes. You will not be able to talk to the person who wrote it. This is a read-only review: do NOT modify any file.

Read these documents:
- Design under review: C:\Study\work\.scratch\xlsx-merge-dummy-sheet\stages\stage-design-3.1.md
- Requirements: C:\Study\work\.scratch\xlsx-merge-dummy-sheet\requirements.md
- Non-functional requirements: C:\Study\work\.scratch\xlsx-merge-dummy-sheet\nonfunctional-requirements.md
- Architecture design: C:\Study\work\.scratch\xlsx-merge-dummy-sheet\architecture-design.md
- High-level design: C:\Study\work\.scratch\xlsx-merge-dummy-sheet\high-level-design.md
- Existing code of the tool under tools/xlsx-merge/ (you may read it to check the design against reality).

Also read C:\Users\Administrator\.claude\plugins\cache\shared-skills\shared-skills\1.46.5\skills\detailed-design\references\criteria.md (15 detailed-design criteria). Treat all 15 criteria as an additional review checklist: check the design against each criterion by item name and report any criterion it fails (or list which fail; say none if none).

Report only the questions you'd still need answered before you could plan this well: places where you'd have to guess and a wrong guess would matter. For each, give the question and why the answer changes the plan. Rank them by importance.

Skip anything the document explicitly leaves to the builder, and anything you could reasonably decide yourself. Skip nitpicks about wording.

If nothing important is left, say "nothing important left".

Output format (in Chinese, short):
1. 需要回答的问题（按重要度排序，每条：问题 + 为什么要紧）
2. 判据核对：列出不满足的判据条目名与原因（没有就写「15 条全部合格」）
```

#### 样本 2：Builder check updated stage 3.1 design（11:05:51，时长 3m47s，1861 字符）

```text
You are a talented software engineer. You've been handed a design document and asked to put together a plan to build what it describes. You will not be able to talk to the person who wrote it. This is a read-only review: do NOT modify any file.

Read these documents:
- Design under review: C:\Study\work\.scratch\xlsx-merge-dummy-sheet\stages\stage-design-3.1.md
- Requirements: C:\Study\work\.scratch\xlsx-merge-dummy-sheet\requirements.md
- Non-functional requirements: C:\Study\work\.scratch\xlsx-merge-dummy-sheet\nonfunctional-requirements.md
- Architecture design: C:\Study\work\.scratch\xlsx-merge-dummy-sheet\architecture-design.md
- High-level design: C:\Study\work\.scratch\xlsx-merge-dummy-sheet\high-level-design.md
- Existing code of the tool under C:\Study\work\tools\xlsx-merge\ (read it to check the design against reality).

Also read C:\Users\Administrator\.claude\plugins\cache\shared-skills\shared-skills\1.46.5\skills\detailed-design\references\criteria.md (15 detailed-design criteria). Treat all 15 criteria as an additional review checklist: check the design against each criterion by item name and report any criterion it fails (say none if none fail). Note: this project is Python, and shared-skills:language-idioms has no Python reference file, so no language-idiom criteria apply.

Report only the questions you'd still need answered before you could plan this well: places where you'd have to guess and a wrong guess would matter. For each, give the question and why the answer changes the plan. Rank them by importance.

Skip anything the document explicitly leaves to the builder, and anything you could reasonably decide yourself. Skip nitpicks about wording.

If nothing important is left, say "nothing important left".

Output format (in Chinese, short):
1. 需要回答的问题（按重要度排序，每条：问题 + 为什么要紧）
2. 判据核对：列出不满足的判据条目名与原因（没有就写「15 条全部合格」）
```

#### 样本 3：阶段 3 设计 builder check（12:07:54，时长 2m06s，1415 字符）

```text
You are a talented software engineer. You've been handed a design document and asked to put together a plan to build what it describes. You will not be able to talk to the person who wrote it.

Read C:/Study/shared-skills/.scratch/coding-workflow-skill-upper-routing/stages/stage-design-3.md.

Report only the questions you'd still need answered before you could plan this well: places where you'd have to guess and a wrong guess would matter. For each, give the question and why the answer changes the plan. Rank them by importance.

Skip anything the document explicitly leaves to the builder, and anything you could reasonably decide yourself. Skip nitpicks about wording.

If nothing important is left, say "nothing important left".

额外输入（技术检查判据）：把 shared-skills:detailed-design 的 15 条判据整条作为额外输入，读 C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md，逐条核对这份设计文档是否符合（不符合的写明哪一条、哪里不符合）。判据要核对的依据文档同在这些路径，只读核对、不修改：
- C:/Study/shared-skills/.scratch/coding-workflow-skill-upper-routing/architecture-design.md
- C:/Study/shared-skills/.scratch/coding-workflow-skill-upper-routing/high-level-design.md
- C:/Study/shared-skills/.scratch/coding-workflow-skill-upper-routing/nonfunctional-requirements.md
- C:/Study/shared-skills/.scratch/coding-workflow-skill-upper-routing/requirements.md

可选参考：C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md（只读，用来核对阶段 3 设计里引用的行号与原文）。不要修改任何文件，只报告问题。
```

#### 样本 4：架构设计 builder check（14:12:47，时长 4m05s，649 字符）

```text
你是一名资深 Python 软件工程师。有人递给你一份架构设计文档，要你据此制定实施计划，但你联系不到作者。

请读：
- 设计文档：C:\Study\work\.scratch\xlsx-merge-sheets\architecture-design.md
- 需求与背景：C:\Study\work\.scratch\xlsx-merge-sheets\requirements.md
- 现有工具说明：C:\Study\work\tools\xlsx-merge\README.md

并作为额外判据读：
- C:\Users\Administrator\.claude\plugins\cache\shared-skills\shared-skills\1.46.5\skills\architecture-design\references\criteria.md

任务有两件：

1. Builder check：读完后，报告你还需要作者回答哪些问题才能把计划定好——即你得靠猜、猜错会改变计划的点。每个问题写明问题本身与为什么答案会改变计划，按重要度排序。文档明确留给实施者的、你自己能合理决定的、以及措辞上的小问题都跳过。

2. 逐条按 criteria.md 的 14 条判据检查设计文档是否达到「合格」标准（按条目名引用判据），列出不满足之处。

如果没什么重要的，直接说「nothing important left」。用中文回答，只列问题与判据检查结果，不要重写文档。
```

#### 样本 5：高层设计 builder check（14:17:40，时长 4m27s，771 字符）

```text
你是一名资深 Python 软件工程师。有人递给你一份高层设计文档，要你据此制定实施计划，但你联系不到作者。

请读：
- 设计文档：C:\Study\work\.scratch\xlsx-merge-sheets\high-level-design.md
- 背景材料：C:\Study\work\.scratch\xlsx-merge-sheets\requirements.md、C:\Study\work\.scratch\xlsx-merge-sheets\architecture-design.md、C:\Study\work\.scratch\xlsx-merge-sheets\nonfunctional-requirements.md

并作为额外判据读：
- C:\Users\Administrator\.claude\plugins\cache\shared-skills\shared-skills\1.46.5\skills\high-level-design\references\criteria.md

任务有两件：

1. Builder check：读完后，报告你还需要作者回答哪些问题才能把计划定好——即你得靠猜、猜错会改变计划的点。每个问题写明问题本身与为什么答案会改变计划，按重要度排序。文档明确留给实施者的、你自己能合理决定的、以及措辞上的小问题都跳过。

2. 逐条按 criteria.md 的 14 条判据检查设计文档是否达到「合格」标准（按条目名引用判据），列出不满足之处。如果文档与 architecture-design.md（已冻结）有出入，也请指出。

如果没什么重要的，直接说「nothing important left」。用中文回答，只列问题与判据检查结果，不要重写文档。
```

#### 样本 6：阶段设计 builder check（14:24:26，时长 4m24s，968 字符）

```text
你是一名资深 Python 软件工程师。有人递给你一份详细设计文档，要你据此制定实施计划，但你联系不到作者。

请读：
- 设计文档：C:\Study\work\.scratch\xlsx-merge-sheets\stages\stage-design-3.1.md
- 背景材料（只读，不修改）：C:\Study\work\.scratch\xlsx-merge-sheets\requirements.md、C:\Study\work\.scratch\xlsx-merge-sheets\architecture-design.md、C:\Study\work\.scratch\xlsx-merge-sheets\high-level-design.md、C:\Study\work\.scratch\xlsx-merge-sheets\nonfunctional-requirements.md
- 现有工具说明与代码：C:\Study\work\tools\xlsx-merge\README.md 及同目录现有 .py 模块（按需）

并作为额外判据读：
- C:\Users\Administrator\.claude\plugins\cache\shared-skills\shared-skills\1.46.6\skills\detailed-design\references\criteria.md

任务有两件：

1. Builder check：读完后，报告你还需要作者回答哪些问题才能把计划定好——即你得靠猜、猜错会改变计划的点。每个问题写明问题本身与为什么答案会改变计划，按重要度排序。文档明确留给实施者的、你自己能合理决定的、以及措辞上的小问题都跳过。

2. 逐条按 criteria.md 的 15 条判据检查设计文档是否达到「合格」标准（按条目名引用判据），列出不满足之处。如果你发现设计文档与 architecture-design.md / high-level-design.md（已冻结）有出入、或与现有代码事实不符（例如引用的函数名、行为），也请指出。

如果没什么重要的，直接说「nothing important left」。用中文回答，只列问题与判据检查结果，不要重写文档。
```

#### 样本 7：Builder check 阶段3设计（15:26:02，时长 3m51s，5843 字符）

```text
You are a talented skill-workflow designer and technical writer who works with Claude Code agent skills written in Chinese. You've been handed a design document (in Chinese) and asked to put together a plan to build what it describes. You will not be able to talk to the person who wrote it.

Read this design document first:
`C:\Study\shared-skills\.scratch\coding-workflow-judge-eval-choice\stages\stage-design-3.md`

You may also read (READ ONLY — never modify any file):
- `C:\Study\shared-skills\plugin\skills\coding-workflow\SKILL.md` (the current text the design edits)
- `C:\Study\shared-skills\.scratch\coding-workflow-judge-eval-choice\requirements.md`
- `C:\Study\shared-skills\.scratch\coding-workflow-judge-eval-choice\nonfunctional-requirements.md`
- `C:\Study\shared-skills\.scratch\coding-workflow-judge-eval-choice\architecture-design.md`
- `C:\Study\shared-skills\.scratch\coding-workflow-judge-eval-choice\high-level-design.md`

Do these two checks and combine them into ONE ranked list of questions/problems:

1. Builder check: Report only the questions you'd still need answered before you could plan this well: places where you'd have to guess and a wrong guess would matter. For each, give the question and why the answer changes the plan.
   Skip anything the document explicitly leaves to the builder, and anything you could reasonably decide yourself. Skip nitpicks about wording.

2. Criteria check: judge the design against the 15 detailed-design criteria given verbatim below (cite them by their exact 条目名, e.g. 「算法与判断顺序」). Report any criterion that is neither satisfied (合格) nor explicitly justified as inapplicable with a sound reason, and any contradiction between the design and `requirements.md` (note: the user explicitly chose NOT to run skill-judge and NOT to run 测评 for this effort itself; the global designs being "本层不适用" and nonfunctional being "不适用" are approved facts — do not ask to redo them, and do not suggest changing files listed in 范围外 / Non-goals such as `evals/`, section 5, section 6, `references/plan.md`).

If nothing important is left after both checks, reply with the exact line: `nothing important left` (you may add a short list of minor notes you already settled under 3 short lines, clearly marked as minor only if truly trivial; otherwise just the line).

For any problems found: rank by importance, give for each: [来源：builder 或判据条目名]、问题描述、为什么影响计划/为什么不合格。Use Chinese in your report. Do not edit any file.

以下是 15 条判据原文（整条照录，按条目名引用）：

# detailed-design 判据

每条判据要么合格，要么在设计文档里写明为什么不适用；不写理由不算合格。判据不分档。

判据里出现的五个数字是本项目的工作定义，不是标准：公开符号 20 个、参数 4 个、万能类型 0 次、字段 15 个、抽象使用者 2 个。公开符号超过 20 个、参数超过 4 个、字段超过 15 个都只触发「拆分或写明理由」，写不出理由才不合格；万能类型不说明就出现才算不合格；抽象使用者个数是「0 个删除、1 个说明、2 个及以上保留」这条规则的一部分。

## 范围与引用

### 1. 设计范围
- 要回答：这次设计的是哪个模块的哪段处理，对应 `high-level-design.md` 里的哪个场景、哪几步。
- 合格：写明模块名和这段处理负责的事；引用高层设计里的场景名或步骤编号，不把完整场景从头抄一遍；这一步的输入和输出与高层设计里那一步是同一批数据：把一个输入拆成多个参数、收窄类型、增加调用时要用的句柄，都算细化，不算不一致；要用到高层那一步没有提供的数据，或要产出高层那一步没有产出的数据，才算不一致，这时写明哪一处不一致、要回高层设计改什么。

### 2. 上层约束的承接
- 要回答：架构设计与高层设计里与本模块有关的约束（模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态）有哪些，本设计怎么遵守。
- 合格：逐条列出与本模块有关的约束，并写明本设计里对应的做法；本设计要改其中任何一条时，不在本设计里改：写明要改哪一份全局文档的哪一处，停下回对应阶段改全局文档、重新检查并冻结，再回来更新本设计。

## 接口

### 3. 公开接口清单
- 要回答：本模块对外暴露哪些接口，每个接口怎么调用。
- 合格：每个接口写明名称、每个参数的名称和类型、返回值的类型；不写「处理数据」这类描述；只在本模块内部使用的函数不列；参数和返回值的取值范围、是否可选、缺省怎么算归判据 4，出错怎么表达归判据 5，能不能并发调用归判据 6；接口清单与 `architecture-design.md` 里这个模块的对外暴露面一致，不一致时写明哪一处不一致、要回架构设计改什么。

### 4. 输入输出契约
- 要回答：每个接口的每个输入能取什么值，每个输出是什么形态。
- 合格：每个输入写明类型、取值范围或格式、必填还是可选、可选时缺省怎么算；每个输出写明形态；不写「合法输入」这类没有范围的说法。

### 5. 错误表达
- 要回答：每个接口出错时，调用方怎么知道出了什么错。
- 合格：每个接口写明出错时怎么表达（返回值、错误类型、错误码），以及哪些情况对应哪种错误；只写「会抛异常」「返回错误」而没说清哪种情况对应哪种错误的，不合格。错误怎么表达按目标语言惯例写；用到 `language-idioms` 的条目时，在用到它的决定处写条目名作依据。

### 6. 并发安全
- 要回答：每个接口能不能被多个调用方同时调用。
- 合格：每个接口写明「是」或「否」；写「否」时写明调用方要怎么串行；模块里有共享的可变状态时，写明谁负责加锁、谁负责复制；写「视情况」不合格。并发原语按目标语言惯例写；用到 `language-idioms` 的条目时，在用到它的决定处写条目名作依据。

### 7. 接口宽度
- 要回答：本模块的公开符号有多少个，公开函数的参数最多几个，公开签名里有没有万能类型。
- 合格：公开符号按名字计数：函数、类型、常量各算一个，同名不同参数个数的函数算一个；个数超过 20 个的拆分或写明理由。数出参数最多的公开函数的参数个数，超过 4 个的收成一个参数对象或写明理由。公开签名里的万能类型逐个说明为什么确实需要，说不出的删掉；万能类型指不约束内容的类型（`any`、`any()`、`interface{}`、`Object`、`dynamic`、`term()` 这类），带结构的类型（`map()`、列表、字典这类）不算。

## 数据结构与状态

### 8. 数据结构
- 要回答：本模块用到的数据结构长什么样。
- 合格：出现在公开接口签名里的结构、承载模块状态的结构，逐个写明字段、类型、是否可选、缺省或零值代表什么、创建后能不能改；由本模块负责编码解码、跨进程传输或存盘的结构，写明序列化规则（字段名风格、时间与金额怎么表示、未知字段怎么处理、版本怎么兼容）；编码规则已由高层设计作为通信协议或数据库结构的一部分规定时，引用高层设计的哪一处，不重新定义；字段超过 15 个的拆分或写明理由；只在本模块内部使用、不出现在接口里也不承载状态的中间结构不列。

### 9. 状态与转换
- 要回答：本模块有没有需要记住的状态，状态之间怎么变。
- 合格：有状态时，写明全部状态、每个状态由哪个事件触发迁移到哪个状态、迁移时做什么；「全部」对照两处：高层设计里这一步提到的状态、需求文档的正常结果与异常结果里提到的状态，这两处提到的状态都在表里；不在表里的事件到来时怎么处理（拒绝、忽略还是报错）；状态由谁持有。状态要不要落盘、落盘后怎么恢复归 `high-level-design`，本层只写状态怎么变。没有状态时写「无」。

## 处理逻辑与错误

### 10. 算法与判断顺序
- 要回答：每个处理入口按什么顺序做哪些判断和计算。
- 合格：按顺序写出步骤；每个分支写明判定条件；多个检查都要做时写明先查哪个后查哪个；每个循环写明终止条件和次数上限；复杂计算写明用什么算法、为什么选它。只写「校验输入后处理」这类没有顺序的说法不合格。

### 11. 错误处理
- 要回答：每类错误发生时，本模块内部怎么处理。
- 合格：本模块会发生的每类错误，按来源分（输入不合法、依赖失败、超时、内部不变量被破坏；本模块不会发生的来源不写），每类写明怎么发现、怎么处理（返回给调用方、重试、降级、忽略）、处理完状态停在哪里；判据 5 里每个接口列出的每种错误都归到这里的某一类；重试次数、退避间隔、超时时长这些数字来自 `nonfunctional-requirements.md`，本层只写怎么用；出错后可能留下半成品状态时，写明怎么清理或回滚；出错后的状态与「状态与转换」里对不在表里的事件的处理一致。

## 抽象

### 12. 模块内部抽象
- 要回答：本模块内部声明了哪些供别的代码使用的抽象（接口、回调、类型参数），各自实际被谁使用。
- 合格：逐个登记使用者名单和数量；0 个使用者的删除；1 个使用者的要说明它降低了什么当前复杂度，说不出就删；2 个及以上使用者的保留；没有实现的预留扩展点删除；配置项必须有当前存在的调用方，没有就删。只在模块内部使用、不跨模块的抽象在本条范围；跨模块的抽象归 `architecture-design`。

## 约束与分界

### 13. 非功能约束的详细层应对
- 要回答：`nonfunctional-requirements.md` 里与本模块有关的每条约束，本层用什么手段满足。
- 合格：逐条对应，不漏；每条要么写明本层怎么做（数据规模决定数据结构怎么选、性能上限决定算法怎么选这类），要么写明本层不处理、留给哪一层；约束里的数字照文档抄，不重新定。

### 14. 只写意图，模式写代价
- 要回答：文档里出现的模式名或设计手法名，有没有只给名字、不给说明。
- 合格：出现模式名或设计手法名（策略模式、工厂方法、观察者、缓存、惰性求值等）时，每处都写清它解决什么问题、代价、替代方案、什么时候该移除；只给名字、当成要求的，改写成意图。

### 15. 层级分界
- 要回答：这份设计有没有越界写别层的内容。
- 合格：不把完整场景从头抄一遍（引用高层设计里的场景或步骤）；不改模块边界、依赖方向、跨组件数据流、通信协议、数据库结构（要改时按「上层约束的承接」处理）；不写语言规则（引用 `language-idioms` 的条目名）；不补需求（发现需求缺口时停下回需求环节）；不写函数体和测试代码。
```

### C_测评方案独立复查（共 3 个实例）

#### 样本 1：独立复查测评设计文档（09:19:50，时长 6m49s，1285 字符）

```text
请独立复查 `C:/Study/work/evals/xlsx-merge/test-case-design/` 下六份测评设计文档（Test Model Specification.md、Test Case Specification.md、Test Procedure Specification.md、Test Data Requirements.md、Test Environment Requirements.md、Decision Basis.md）。这是已有 156 条用例的增量更新，新增 TC-157 至 TC-179、TCOV-144 至 TCOV-154、DATA-78 至 DATA-85、TP-16，并改写 TC-16、35、56、57、59、68、79、90、105、134。需求与实现可参考 `C:/Study/work/.scratch/xlsx-merge-empty-sheet/requirements.md` 与 `C:/Study/work/tools/xlsx-merge/` 源码。

按以下四段逐条检查，返回问题清单（哪份文档、哪一条、为什么、建议改法）。若某类无问题，直接说明无问题：

1. **判据逐条**：逐条读「预期结果」，问「这一条要是没做到，算不算这条用例没过？」；拿不准的是否卡了可有可无的附带动作。本例判据标为「落在输出上」，核对每条是否确实都能从命令输出、退出码、盘上文件或被测 Python 函数返回值核对，没有偷偷依赖执行过程或内部实现。
2. **判据判产物不判措辞**：逐条用例问「要求的是回复里说出某个词还是做没做到某件事」；判据是否落在产物或 CLI 既有对外输出上，有无把措辞、日志或无关输出写成判据。
3. **输入指代**：逐条用例读「前置条件」「输入」两栏，核对是否能让执行者唯一定位输入、变体、命令和路径；DATA 变体名、BASE/MINE/THEIRS/MERGED 的指向是否有歧义，与实际 DATA 条目描述是否一致。
4. **无关动作**：逐条用例问「被测和判官要做的事，哪些不是判这条预期结果所必需的」，对照前置条件、输入、预期结果；夹具与测试数据是否只放预期结果用得上的东西，有无要求编译、安装、改被测源码等无关动作。

此外请重点核对：
- 新增/改动用例的预期结果与 `requirements.md`、现有实现及 DATA 条目是否一致（尤其冲突条数、message 原文、字段、退出码、输出工作表顺序、空表 H=0 原因 1 的格子顺序、表名大小写敏感、0 张工作表写出）。
- 新增 TC-157 至 TC-179 在覆盖项对应表里是否都有落点，覆盖项描述、模型等价类与数据项英文名/描述是否自洽。
- 改动是否遗漏旧口径（如 casefold、NO_SHEETS、HEADER_INVALID 旧期望、不可行 TCOV-86）。若发现旧文档其他条目残留旧口径也请列出。

只做复查，不要修改任何文件。返回一段结构化问题清单，不要把六份文档全文复述给我。
```

#### 样本 2：独立复查测评设计文档（11:53:12，时长 9m33s，2209 字符）

```text
你是一名独立复查人，手上没有这次设计过程的上下文。请只读、不改动任何被测设计文档，按下面的清单复查六份测评设计文档，并把问题清单写到文件里。

六份文档（产出目录 C:\Study\work\evals\xlsx-merge\test-case-design）：
- Test Model Specification.md
- Test Case Specification.md
- Test Procedure Specification.md
- Test Data Requirements.md
- Test Environment Requirements.md
- Decision Basis.md

测试依据（可对照核对事实）：
- C:\Study\work\tools\xlsx-merge\README.md
- C:\Study\work\tools\xlsx-merge\config.json
- C:\Study\work\.scratch\xlsx-merge-dummy-sheet\requirements.md
- C:\Study\work\.scratch\xlsx-merge-dummy-sheet\stages\stage-design-3.1.md
- 需要时可以读 C:\Study\work\tools\xlsx-merge\ 下的源码核对行为（不改动）。

本轮是增量更新：新增覆盖项 TCOV-155 至 TCOV-181、新增用例 TC-181 至 TC-206、新增规程 TP-17、新增数据项 DATA-87 至 DATA-92、新增环境项 ENV-7、新增模型决策 DEC-49 至 DEC-55（DEC-55 待本轮复查后补，可暂缺），并在 TM-3 至 TM-7、旧规程「与其余十六条规程无依赖」等处有改动。请重点查这些新增与改动条目，同时留意它们与旧条目的相互影响。

要查的问题分四类（前四类照测试设计技能的复查口径逐条读）：
1. 判据逐条：对「判据落在哪一层」为「要读执行过程」的用例，逐条读「预期结果」栏，问「这一条要是没做到，算不算这条用例没过？」。拿不准的多半卡了可有可无的附带动作——同一件事被测有时顺带说有时不说，卡上去就会一轮过一轮不过。本例若全部用例判据落在「落在输出上」，也请扫一遍「预期结果」栏里有没有把可有可无的附带动作、非必须的文件状态、非必须的 stdout 片段当判据。
2. 判据要判测试依据里要求的那件事有没有做到，不把回复里的措辞当判据。本例是命令行脚本，重点看：有没有把与依据要求的产物无关的措辞、日志、顺序细节当判据；判据是否锁了不可控的措辞（如 Python 异常原因文本、re.error 的说明文字、绝对路径写法、openpyxl 报错原文），锁了的话实际正确实现两轮可能给出不同文字导致误判。
3. 「输入」栏写的是用户会说的那句话的用例：逐条再读「输入」栏，问「没看到后面接的那份样本的人，读这句话能不能唯一定下要数的是哪一段？」请求里带「这段」「上面那段」这类指代、或样本文件有歧义所指的，列出并给出改法。只数命令行参数、文本原样抄在引号里的用例不必过这一条。本例「输入」多是命令行与数据项引用，请确认每条用例引用的数据项编号都存在、所指唯一（例如「按 DATA-87 的 xxx 变体」中变体名是否在 DATA-87 里存在且恰有一份）。
4. 无关动作：逐条用例拿「输入」「前置条件」「预期结果」「判据落在哪一层」几栏对，问被测和判官要做的事里哪些不是判这条预期结果所必需的；夹具与测试数据只放预期结果用得上的东西。有就列出该删该改哪一处，并指出若确需保留是否已在 Decision Basis.md 里记了理由。

另加两类检查：
5. 依据核对：新增或改动的模型条目、覆盖项、用例、数据项、环境项、决策依据里的事实描述（错误码、message 模板、退出码、正则、默认值、优先级顺序、行为规则）是否与测试依据和 stage-design-3.1.md 一致。特别核对精确 message 是否与 stage-design-3.1.md 逐字一致。
6. 跨文档一致性：TCOV ↔ TC 对应表与实际用例描述一致；TP-17「有序执行测试用例」的 26 条与 TC-181 至 TC-206 一条不多一条不少、高风险在前；「各批落到哪」TP-17 行与规程一致；DATA 与 ENV 引用都存在于对应文档；DEC-49 至 DEC-54 引用的编号与描述与实际一致；旧规程「与其余十六条规程无依赖」的措辞、总数 206/17/91/7 等数字各处一致；新条目英文名命名形制与旧条目一致（snake_case、唯一）。

输出要求：
- 把完整问题清单写到 C:\Study\work\.tmp\xlsx-merge-review-3.2\findings.md（目录不存在就创建）。每条格式：`- [类别] [严重度 高/中/低] 文档名 / 条目编号：问题描述；建议改法`。类别取：判据逐条、措辞锁定、输入指代、无关动作、依据核对、一致性。
- 没有问题也写明「无问题」。不要修改那六份文档。
- 回复里只给：问题总数、高/中问题的编号与一句话摘要，和文件路径，不要把全文贴回来。
```

#### 样本 3：独立复查本轮新增测评条目（14:52:12，时长 7m15s，5132 字符）

```text
你是独立的测评设计复查员，上下文全新。只做复查、只返回问题清单，绝对不要修改、新建、删除任何文件，也不要执行被测程序产生文件（只读源码与文档即可；如需临时验证脚本，放 `C:/Study/work/.tmp/tcd-review/` 下、用完删除该目录）。所有思考与输出用中文，不要用 emoji 等非 BMP 字符。

## 背景
这是 xlsx-merge 工具的测评设计文档增量更新。本轮新增了「合法 sheet 页名单」接口的测评条目：
- 命令行入口 `C:/Study/work/tools/xlsx-merge/xlsx_merge_sheets.py`（1 个位置参数，stdout 一行 JSON，退出码 0/2）
- 公开函数 `C:/Study/work/tools/xlsx-merge/xlsx_merge_validate.py` 里的 `list_legal_sheets` 与 `SheetListResult`

本轮新增或改动的测评条目（其余条目是上一轮的，不属本次复查范围，但若新条目与旧条目互相矛盾仍要报）：
- Test Model Specification.md：TM-8（含动作序列与场景 21～28）、TM-9（等价类 E1～E31）、开头说明与「依据 → 模型对应表」新增行
- Test Case Specification.md：TCOV-182～TCOV-220、TC-207～TC-226、「覆盖项 ↔ 用例对应表」对应新增行、「覆盖率自检」块
- Test Procedure Specification.md：开头计数句、TP-18、「各批落到哪」段与 TP-18 行
- Test Data Requirements.md：开头计数句、DATA-93～DATA-96
- Test Environment Requirements.md：ENV-2、ENV-5、ENV-6、ENV-7 的改动
- Decision Basis.md：DEC-56～DEC-69（本轮新条目之间的描述是否与实际文档一致，如数量、计数、顺序；旧 DEC 条目不改）

## 需要读的文件
六份设计文档目录：`C:/Study/work/evals/xlsx-merge/test-case-design/`（文件名：Test Model Specification.md、Test Case Specification.md、Test Procedure Specification.md、Test Data Requirements.md、Test Environment Requirements.md、Decision Basis.md）。
测试依据与被测源码（只读）：
- `C:/Study/work/tools/xlsx-merge/xlsx_merge_sheets.py`
- `C:/Study/work/tools/xlsx-merge/xlsx_merge_validate.py`（重点看 `_load_ignore_patterns`、`_check_file_types`、`_load_workbooks`、`_is_ignored_sheet_name`、`_error`、`list_legal_sheets`、`validate_xlsx_file`、`SheetListResult`，以及与 `list_legal_sheets` 对照的错误返回口径）
- `C:/Study/work/tools/xlsx-merge/config.json`
- `C:/Study/work/tools/xlsx-merge/README.md`（新入口小节）
- `C:/Study/work/.scratch/xlsx-merge-sheets/requirements.md`
- `C:/Study/work/.scratch/xlsx-merge-sheets/stages/stage-design-3.1.md`
- 既有数据项定义（核对新用例引用的 DATA-20、DATA-21、DATA-36、DATA-88、DATA-89、DATA-90、DATA-92 的真实内容是否与用例描述一致）与既有样本构造方式可参考 `C:/Study/work/evals/xlsx-merge/tests/xlsx_merge_eval_data.py`、`xlsx_merge_eval_support.py`（看既有 DATA 项实际怎么构造、chartsheet/脏表怎么造、openpyxl 加载空 chartsheet 是否报错等），但不要运行测试套件。

## 要查的四类问题（原文照搬技能规定的前三类复查要求，外加第四类本轮跨文档一致性核对）

1) **判据逐条（含「要读执行过程」层复查）**：Test Case Specification 里「判据落在『要读执行过程』那一层的用例，逐条再读一遍『预期结果』那一栏」（本轮 TC-207～226 全部标「落在输出上」，所以这一类要按下面第二段「判据要判测试依据里要求的那件事有没有做到，不把回复里的措辞当判据」逐条过）。原文要求：
「判据落在「要读执行过程」那一层的用例，逐条再读一遍「预期结果」那一栏。一条一条问：『这一条要是没做到，算不算这条用例没过？』拿不准的，多半是卡了一个可有可无的附带动作——同一件事，被测那边有时顺带说一句、有时不说，卡上去这条用例就一轮过一轮不过。删掉那一条；要留着，就在决策依据里记一条说明为什么留着。」
以及：「判据要判测试依据里要求的那件事有没有做到，不把回复里的措辞当判据。」——对 CLI 类用例，回复措辞对应 stdout 文本：核对「把 stdout 某句 message 逐字当判据」是否就是测试依据承诺的固定契约（对照 README.md 与 stage-design-3.1.md、xlsx_merge_sheets.py 的实际输出）。把测试依据未承诺固定的 message 全文当判据、或把依赖平台/异常文本的部分逐字钉死，都要报。

2) **输入指代**：原文：「『输入』栏写的是用户会说的那句话的用例，逐条再读一遍那一栏。一句一句问：『没看到后面接的那份样本的人，读这句话能不能唯一定下要数的是哪一段？』……只数命令行参数、文本原样抄在引号里的用例不必过这一条。」本轮用例主要是命令行参数与 Python 调用：请检查「输入」栏与「前置条件」栏合起来能否让落地代码的人唯一定下每条命令的参数（例如路径写法、DATA-XX 的哪一份/哪个子项、TOOLCOPY 的哪个配置变体、顺序、`python -c` 代码里的参数位置是否写清、步骤编号与预期编号是否一一对应）。读不出唯一所指或指代不明的报出来。

3) **无关动作**：原文：「逐条用例再问一遍：被测和判官在这条用例里要做的事，哪些不是判这条用例的预期结果所必需的？拿「输入」「前置条件」「预期结果」与「判据落在哪一层」几栏对：被测要做的动作、判官要核对的事，从这条预期结果里引不出来的就属无关……夹具与测试数据只放预期结果用得上的东西，不一律禁止源码。要留着，就在决策依据里记一条说明为什么留着。」重点看：前置条件里摆了但预期结果用不到的样本/文件（如 TC-215、TC-223、TC-224、TC-225、TC-226 等）、判官核对了预期结果里没写的多余事项、DATA-95 里造了但没有任何用例预期结果用到的脏要素（这不算必报，只在该要素使样本无法加载或让用例预期不成立时才报）。

4) **正确性与跨文档一致性（本轮范围）**：
- 用例的预期结果是否与测试依据、被测源码实际行为一致。例如：`list_legal_sheets("")` 在配置有效/缺失时的实际返回（对照源码 `_load_ignore_patterns` 与 `_check_file_types` 顺序）；`errors` 列表在公开函数返回值里到底是 `list` 还是 `tuple` 还是别的（务必打开 `xlsx_merge_validate.py` 看 `SheetListResult` 的定义、`list_legal_sheets` 构造它的方式与既有 `ValidationResult` 的惯例，以及 README 怎么写——TC-222 写的是 `errors=[]`，请核实是否真为 list）；`_load_workbooks` 对 0 张普通工作表（只有 chartsheet 或空 `<sheets>`）的工作簿返回什么；`FILE_TYPE`/`FILE_READ_ERROR`/`INVALID_ARGS` 的 message 实际是什么（TC-218、TC-220 的断言是否与源码一致）；`--key "订单=编号" <path>` 传给 1 位置参数的入口时 `xlsx_merge_sheets.py` 实际报什么 message、什么 code（对照源码参数解析代码逐行核对，不要猜）；`PYTHONIOENCODING=cp1252` 下源码怎么写 stdout（会不会因为 `_emit_json` 捕获异常静默而 stdout 为空——看 `xlsx_merge_sheets.py` 的 `_emit_json` 与相关编码设置源码，以及既有 `xlsx_merge.py`/`xlsx_merge_check.py` 是怎么处理的、TC-73 预期怎么写的）。
- 引用的既有 DATA 项（DATA-19、DATA-20、DATA-21、DATA-36、DATA-88、DATA-89、DATA-90、DATA-91、DATA-92）的真实描述与用例里的说法是否一致（例如 DATA-89① 里的工作表名有哪些、DATA-90 各变体名字是否都存在、DATA-88 的表顺序与「5 张命中脏表」是否成立、DATA-92 是否只有 `订单` 与 chartsheet）。
- DATA-93、DATA-94、DATA-95 的描述自身是否可造出且预期名单与描述一致（例如 DATA-93 的图表工作表说明与 sheets 预期、DATA-95 中 `脏表` 会不会在加载阶段就导致 `load_workbook` 失败——对照 `_load_workbooks` 加载参数如 `data_only`/`keep_links` 等源码看公式、合并、图片注入是否会导致读取失败）。
- TM-8 场景 21～28 与 TCOV-182～189、TC 的对应是否一致；TM-9 E1～E31 与 TCOV-190～220 的一一对应是否错位（给出你核对出的映射偏移如果有）；「覆盖项 ↔ 用例对应表」里新加的 39 行是否与 TC 的输入/预期相符（有没有哪条 TC 预期并不能判这条 TCOV、或对应表漏列了某条能判它的 TC——只报漏得明显、影响可追溯的）。
- TP-18「有序执行测试用例」的编号顺序、「各批落到哪」TP-18 行的目录名（格式 `tp18-<位次2位>-TC-<号>-<英文名>`）与 TC 英文名是否一致。
- Decision Basis 的 DEC-56～DEC-69 里写的数量、清单、顺序与六份文档实际是否一致（例如 DEC-61 说公开函数单列四类、DEC-63 说无效一对一有效最小化 20 条、DEC-65 顺序描述、DEC-64 的判据口径描述与 TC 栏位内容）。
- 六份文档里本轮新增文字是否出现 `WSL2`、`Docker`、`本机 Windows`、`references/`、`GB/T`、`TD1`～`TD4`、emoji 等非 BMP 字符、或者英文「英文名」不合法（只小写字母数字下划线、小写开头、无编号）。

## 返回格式
按严重度从高到低给问题清单，每条写：
- 编号与严重度（高/中/低）
- 文件 + 条目号（如 Test Case Specification.md / TC-220）
- 问题是什么、依据（引用源码文件行号或文档原文片段）
- 建议怎么改（具体到改哪一栏、改成什么要点）
若某类查完没问题，也明确写「该类未发现问题」并说明你抽查/全查的范围。不要把整份文档原文回给我。
```

