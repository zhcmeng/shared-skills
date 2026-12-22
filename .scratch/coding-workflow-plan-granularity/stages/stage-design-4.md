# 阶段 4 设计：清理三条旧问题（重复定义、阶段称呼、功能切片定义提前）

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；决策：[map.md](../map.md)；现状问题见阶段 3 之前的 skill-judge 报告。

## Intent and the why

按 `requirements.md` 范围内「清理三条旧问题」修 skill-judge 问题 1、2、3：

1. 消除重复定义：第 4 节总则与「`mattpocock-skills:wayfinder`」一节重复的 wayfinder 要求留一处；第 5 节架构设计、高层设计两节的重复条目合并，只在两处保留差异（模板、技能名、结论文档名）。
2. 统一阶段称呼：第 5 节开发第 6 条的「详细设计阶段」改为「开发阶段」。
3. 功能切片定义提前：第 3 节总流程图第一次出现「功能切片」的 `plan.md` 行补上定义指针；「各功能切片的开发阶段」行的括号补上指向第 4 节「写 `plan.md`」一条的定义指针。

要解决的问题是同一套规则在多处重复，改一处容易漏另一处（问题 1），以及同一阶段有两个叫法（问题 2）、「功能切片」第一次出现时读者不知道指什么（问题 3）。只改 `plugin/skills/coding-workflow/SKILL.md`；不改阶段 3 已改的拆分判据文本，不改其它文件。

## Goals, non-goals, anti-goals

**Goals**

- 第 4 节总则的 wayfinder 要求改为指向下面的「`mattpocock-skills:wayfinder`」一节；完整规则只写在该节，保留「用户输入发起、模型不能代替用户输入或自行调用、没跑过要求用户输入并等待、跑过且有地图时先读地图确认无待定项、可能不建地图或决策 ticket、不要求空 `map.md` 或 `issues/`、决策 ticket 由 wayfinder 建」全部信息。
- 第 5 节高层设计第 2–8 条合并成一条引用「架构设计」第 2–8 条，并写明第 6 条的结论文档写 `high-level-design.md`；架构设计第 1–8 条原文不动。
- 第 5 节开发第 6 条的「详细设计阶段」改为「开发阶段」。
- 第 3 节总流程图 `plan.md` 行在「每个开发阶段一个功能切片」后补「（定义见第 4 节写 plan.md 一条）」；「各功能切片的开发阶段」行的括号改为「（功能切片的定义与编号见第 4 节写 plan.md 一条）」。
- 只改这五处文本，其余正文与文件不动。

**设计范围**

本次设计的是 `plugin/skills/coding-workflow/SKILL.md` 的文档改动（第 3 节流程图两行、第 4 节总则与 wayfinder 一节、第 5 节高层设计小节、第 5 节开发第 6 条）。`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有场景与步骤可对应；这是文档改动，没有代码模块、接口与数据结构。

**Non-goals**

- 不改阶段 3 的拆分判据文本；第 3 节流程图 `plan.md` 行只补定义指针，其余文字不动；不改第 4 节「写 `plan.md`」其余段落。
- 不改 `plugin/skills/coding-workflow/references/plan.md`、`checks/verify.d/95-coding-workflow-skill.sh`、`evals/coding-workflow-rules/`、其他技能与 `docs/`。
- 不改阶段类型五个取值与判定、阶段编号编排建议、测评独立成阶段、阶段 1、2 的适用性判断规则；不回溯改写已有的 `plan.md`。
- 不改版本号（阶段 5 交付前统一从 1.46.2 抬到 1.46.3）；不建测评阶段、不跑测评。

**Anti-goals**

- 去重时删掉原有规则信息，或改变规定的行为与流程顺序。
- 把「功能切片」的定义复制到第 3 节流程图，制造新的重复定义。
- 动到架构设计小节原文、开发阶段其它条目或第 4 节其它段落。
- 新增校验脚本、模板字段或产物文件；改动范围外文件。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接；本设计不修改全局设计文档。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 是 `Status: ready` 的不适用结论文档，没有数据规模、性能上限、并发与超时、资源边界、失败与重试的约束要应对。
- 语言判据：本次改的是 Markdown 文档，不涉及代码，`shared-skills:language-idioms` 无适用条目，设计不引用语言判据。
- 去重只合并文字，不删规则内容；高层设计引用架构设计第 2–8 条时，除第 6 条的文件名外不改任何规则内容。
- 第 3 节流程图只加定义指针，定义仍只在第 4 节第一段写一处。
- 判据 14（只写意图，模式写代价）：文中不出现模式名或设计手法名。
- 判据 15（层级分界）：不补需求，不改全局设计，不写别层内容，不写函数体与测试代码。
- 行号：以下引用的行号指阶段 3 改完后的 `plugin/skills/coding-workflow/SKILL.md`（第 45、63、94、100、169–178、187 行）。

## Approaches

**做法 A（采用）：总则只留指针，完整规则放 wayfinder 一节；高层设计引用架构设计第 2–8 条并覆盖第 6 条的文件名；第 3 节流程图两处出现「功能切片」的行都只补定义指针。**

第 4 节总则改为「每个需求都从 `mattpocock-skills:wayfinder` 开始，规则见下面的『`mattpocock-skills:wayfinder`』一节」；该节写完整规则。高层设计保留第 1 条，第 2–8 条压成「其余同『架构设计』第 2–8 条；其中第 6 条的结论文档写 `high-level-design.md`」。第 3 节流程图在第一次出现「功能切片」的 `plan.md` 行与「各功能切片的开发阶段」行补指针，定义只留在第 4 节第一段。理由：完整规则与定义都只有一处，差异集中在一句里，架构设计原文不动，改动面清楚。

**做法 B（不采用）：把两节共用条目抽到「各阶段通用规则」。**

不取：会连开发阶段小节一起改，超出本次清理范围；且技术检查、谁写文档谁维护状态等条目在三个阶段间有差异，抽出后还要再写差异对照。

**做法 C（不采用）：保留两节完整内容，只在高层设计每行加「同架构设计第 N 条」。**

不取：字句仍重复，没有解决「同一内容两处定义」的问题。

**做法 D（不采用）：在第 3 节第一次出现处就地复制「功能切片」的定义。**

不取：同一个定义出现两处，改一处容易漏另一处，与问题 1 的清理方向相反。

**落点：仓库工作区。** 改 `plugin/skills/coding-workflow/SKILL.md`；本阶段只产出设计文档与实施计划在 `.scratch/coding-workflow-plan-granularity/stages/` 下。

## The parts of the how they decided, as they decided them

**接口**

不适用。判据 3（公开接口清单）、判据 4（输入输出契约）、判据 5（错误表达）、判据 6（并发安全）、判据 7（接口宽度）均不适用：本次改的是技能正文文字，没有代码接口、公开符号或跨模块调用。

**数据结构与状态**

不适用。判据 8（数据结构）、判据 9（状态与转换）不适用：没有数据结构、没有状态机，也不改 `Status` 字段的取值。

**处理逻辑与错误**

判据 10（算法与判断顺序）——实施顺序：

1. 改第 3 节总流程图 `plan.md` 行（第 45 行）与「各功能切片的开发阶段」行（第 63 行）：按「逐处改动」第 1 条改。
2. 改第 4 节总则的 wayfinder 段（第 94 行）与「`mattpocock-skills:wayfinder`」一节（第 100 行）：按「逐处改动」第 2 条改。
3. 改第 5 节高层设计小节（第 169–178 行）：按「逐处改动」第 3 条改。
4. 改第 5 节开发第 6 条（第 187 行）：按「逐处改动」第 4 条改。
5. 核对旧句消失与新句在位：`grep -F -c "详细设计阶段"` 应为 0；`grep -F -c "每个开发阶段一个功能切片（定义见第 4 节写 plan.md 一条）"` 应为 1；`grep -F -c "功能切片的定义与编号见第 4 节写 plan.md 一条"` 应为 1；`grep -F -c "规则见下面的「`mattpocock-skills:wayfinder`」一节"` 应为 1；`grep -F -c "不能代替用户输入或自行调用"` 应为 1；`grep -F -c "已经跑过，有地图时读它，按"` 应为 1。
6. 跑 `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow` 与 `bash checks/verify.sh --changed`。

判据 11（错误处理）不适用：文档文字改动没有运行时错误、重试与状态；措辞以本设计与 `requirements.md` 为准，不自行加内容。

**抽象**

判据 12（模块内部抽象）不适用：没有代码抽象、没有预留扩展点、没有配置项。

**逐处改动**

### 1. 第 3 节总流程图 `plan.md` 行（第 45 行）与「各功能切片的开发阶段」行（第 63 行）

第 45 行原行：

```text
plan.md（阶段计划：按设计依赖排阶段，每个开发阶段一个功能切片；同时判断阶段 1、阶段 2 是否适用）
```

改为：

```text
plan.md（阶段计划：按设计依赖排阶段，每个开发阶段一个功能切片（定义见第 4 节写 plan.md 一条）；同时判断阶段 1、阶段 2 是否适用）
```

第 63 行原行：

```text
   ├── 各功能切片的开发阶段（编号见第 4 节写 plan.md 一条）
```

改为：

```text
   ├── 各功能切片的开发阶段（功能切片的定义与编号见第 4 节写 plan.md 一条）
```

### 2. 第 4 节总则（第 94 行）与 wayfinder 一节（第 100 行）

第 94 行原段：

```text
调用本技能即要求你按以下各节走完整流程。调用顺序见第 3 节的图。每个需求都从 `mattpocock-skills:wayfinder` 开始：先确认当前需求是否已经跑过 mattpocock-skills:wayfinder，没有就要求用户输入 `/mattpocock-skills:wayfinder` 并等待，不能代替用户输入或自行调用该技能；已经跑过，也先读地图，按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定项，再从需求环节继续。缺输入向用户提问，未经用户明确批准不得跳过任何环节。任意节点发现需要用户定夺的缺口，停止当前工作，请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket 并等待，完成后回到发现缺口的节点。
```

改为：

```text
调用本技能即要求你按以下各节走完整流程。调用顺序见第 3 节的图。每个需求都从 `mattpocock-skills:wayfinder` 开始，规则见下面的「`mattpocock-skills:wayfinder`」一节。缺输入向用户提问，未经用户明确批准不得跳过任何环节。任意节点发现需要用户定夺的缺口，停止当前工作，请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket 并等待，完成后回到发现缺口的节点。
```

第 100 行原段：

```text
每个需求都先跑，由用户输入 `/mattpocock-skills:wayfinder` 发起，模型不能自行调用；没有待定决策时可能不建地图或决策 ticket，照常进入下一步；本技能不要求空的 `map.md` 或 `issues/`，直接进入需求环节。有地图时读它，按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定项。决策 ticket 由 `mattpocock-skills:wayfinder` 建，有需要定夺的决策才建。
```

改为：

```text
每个需求都先跑，由用户输入 `/mattpocock-skills:wayfinder` 发起，模型不能代替用户输入或自行调用。先确认当前需求是否已经跑过 `mattpocock-skills:wayfinder`：没有，就要求用户输入 `/mattpocock-skills:wayfinder` 并等待；已经跑过，有地图时读它，按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定项，再从需求环节继续。没有待定决策时可能不建地图或决策 ticket，照常进入下一步；本技能不要求空的 `map.md` 或 `issues/`，直接进入需求环节。决策 ticket 由 `mattpocock-skills:wayfinder` 建，有需要定夺的决策才建。
```

### 3. 第 5 节高层设计小节（第 169–178 行）

把第 171–178 行（原第 1–8 条）中的第 2–8 条压缩为一条引用，第 1 条不变；改后整节为：

```markdown
### 高层设计

1. 适用时由当前会话按 `shared-skills:high-level-design` 的模板与判据写 `high-level-design.md`，写前读模板。
2. 其余同「架构设计」第 2–8 条；其中第 6 条的结论文档写 `high-level-design.md`。
```

### 4. 第 5 节开发第 6 条（第 187 行）

原行：

```text
6. 详细设计阶段不涉及测评：测试用例设计、评测配置、覆盖率与跑测都由独立的测评阶段补齐。
```

改为：

```text
6. 开发阶段不涉及测评：测试用例设计、评测配置、覆盖率与跑测都由独立的测评阶段补齐。
```

### 5. 不改的地方

- 第 5 节架构设计小节（第 158–167 行）不改。
- 第 5 节开发其余条目、第 4 节其它段落、第 3 节流程图其它行不改。
- `plugin/skills/coding-workflow/references/plan.md`、`checks/verify.d/95-coding-workflow-skill.sh`、`evals/coding-workflow-rules/` 不改。
- 不改版本号。

## What's left to the builder

- 第 4 节总则替换段时保留「缺输入向用户提问，未经用户明确批准不得跳过任何环节。」与「任意节点发现需要用户定夺的缺口……回到发现缺口的节点。」两句。
- wayfinder 一节的新段要把两段原有规则合并完整，不丢「不能代替用户输入或自行调用」「没跑过要求用户输入并等待」「跑过且有地图时先读地图确认无待定项」「可能不建地图或决策 ticket」「不要求空 `map.md` 或 `issues/`」「决策 ticket 由 wayfinder 建」。
- 高层设计小节只保留 1、2 两条编号；第 6 条的文件名替换要在引用句里写明。
- 第 3 节第 45 行只在「每个开发阶段一个功能切片」后补「（定义见第 4 节写 plan.md 一条）」；第 63 行与第 5 节第 187 行只改括号文字与四个字，行首缩进、树形符号与其它文字不动。
- 改完检查 `git diff` 只含上述五处文本改动（外加阶段设计文档与实施计划的入盘文件）。
- 跑 `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow` 与 `bash C:/Study/shared-skills/checks/verify.sh --changed`，都应通过。
- 不改其它文件；版本号在阶段 5 抬；本阶段不建测评阶段、不改 `evals/`。