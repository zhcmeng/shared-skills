# 阶段 3 设计：coding-workflow 与 test-case-design 的测评落成与跑测分流

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；非功能：[nonfunctional-requirements.md](../nonfunctional-requirements.md)（`ready`）。

## Intent and the why

按 `requirements.md` 与已定的分流口径，把 `coding-workflow`、`test-case-design` 里「测评的落成与跑测一律走 `/skill-upper`」的表述改为按测试项区分：测试项是技能、规则等给模型使用的内容时，由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`。

要解决的问题是非技能、规则类测试项的测评也会白调一次 `/skill-upper`。本次只改三个 Markdown 文件的对应句子，用「测试项」不用「被测对象」，不写「直接执行」；版本号同步核对。不改 `evals/`，不建测评阶段；用户明确跳过 `skill-judge` 核对与交付前复查。

## Goals, non-goals, anti-goals

**Goals**

- `plugin/skills/coding-workflow/SKILL.md` 第 3 节总流程图测评阶段行与第 5 节「测评」第 3 条按测试项分流：测试项是技能、规则等给模型使用的内容时，由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`。
- `plugin/skills/test-case-design/SKILL.md` 的 description 与第 35 行（「管到哪为止」一节）按同一口径改。
- `plugin/skills/test-case-design/README.md` 第 5、18、68 行按同一口径改。
- 统一用「测试项」；其它测试项只说「不调用 `/skill-upper`」，不写「直接执行」。
- 版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 从 1.46.5 抬到最后一位 1.46.6，两处一致（工作区已改，复核一致）。

**设计范围**（判据 1）

本次设计的是 `plugin/skills/coding-workflow/` 与 `plugin/skills/test-case-design/` 两个技能包内三份 Markdown 文件的文字改动。`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有场景与步骤可对应；这是文档改动，没有代码模块、接口与数据结构。

**Non-goals**

- 不改 `evals/coding-workflow-rules/` 与其它 `evals/`；不建测评阶段、不跑测。
- 不按 `shared-skills:skill-judge` 核对现状、不修旧问题、不做交付前复查。
- 不改 `plugin/skills/coding-workflow/references/plan.md`、`plugin/skills/test-case-design/references/`、`plugin/skills/test-case-design/scripts/check_docs.py`、`plugin/skills/test-case-design/numbering.json`、`checks/`、`docs/` 与其它技能。
- 不改「有测评时测评独立成阶段」、阶段类型五种取值与判定、开发阶段不涉及测评等既有规则；不改 `skill-upper` 技能本身。

**Anti-goals**

- 把「其它测试项」写成「按 `plan.md` 直接执行」。
- 仍用「被测对象」，或把 `/skill-upper` 写成仍适用于所有测试项。
- 三份文件之间或同一文件各处说法不一致（例如某处仍是「落成与跑测都在 `/skill-upper`」）。
- 改动超出上列句子与范围。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接；本设计不修改全局设计文档。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 是 `Status: ready` 的不适用结论文档，没有数据规模、性能上限、并发与超时、资源边界、失败与重试的约束要应对。
- 语言判据：本次改的是 Markdown 文档，不涉及代码，`shared-skills:language-idioms` 无适用条目，设计不引用语言判据。
- 措辞口径：「测试项是技能、规则等给模型使用的内容」三份文件逐字一致；其它测试项只写「不调用 `/skill-upper`」；用「测试项」，不用「被测对象」；平白表述。
- 判据 14（只写意图，模式写代价）：文中不出现模式名或设计手法名。
- 判据 15（层级分界）：不补需求，不改全局设计，不写别层内容，不写函数体与测试代码。
- 行号：以下行号指当前工作区的三份待改文件。

## Approaches

**做法 A（采用）：按已定口径直接在原句上改三份文件的对应句子。**

只替换涉及 `/skill-upper` 适用范围的句子与子句，其余文字保持原文。理由：改动只涉及措辞与范围条件，原句位置清楚；不新增节、不新增文件，三份文件用同一句口径即可对齐。

**做法 B（不采用）：在 `coding-workflow` 的测评段落加一张「测试项类型 → 落成方式」表。**

不取：需求与 `plan.md` 限定只改现有两处句子，加表会引入新结构，而且 `test-case-design` 与 README 无法共用该表，反而多出两处要对齐。

**做法 C（不采用）：只改 `coding-workflow`，`test-case-design` 维持原文。**

不取：wayfinder 已定把 `test-case-design` 的同样写法一并改；否则调用该技能时仍会把全部测评引向 `/skill-upper`。

**落点：仓库工作区。** 改上列三份文件；本阶段只产出设计文档与实施计划在 `.scratch/coding-workflow-skill-upper-routing/stages/` 下。

## The parts of the how they decided, as they decided them

**接口**

不适用。判据 3（公开接口清单）、判据 4（输入输出契约）、判据 5（错误表达）、判据 6（并发安全）、判据 7（接口宽度）均不适用：本次改的是 Markdown 文字，没有代码接口、公开符号或跨模块调用。

**数据结构与状态**

不适用。判据 8（数据结构）、判据 9（状态与转换）不适用：没有数据结构、没有状态机，也不改 `Status` 字段的取值。

**处理逻辑与错误**

判据 10（算法与判断顺序）——实施顺序：

1. 改 `plugin/skills/coding-workflow/SKILL.md` 第 3 节总流程图测评阶段行（第 71–74 行）。
2. 改 `plugin/skills/coding-workflow/SKILL.md` 第 5 节「测评」第 3 条（第 193 行）。
3. 改 `plugin/skills/test-case-design/SKILL.md` description 的最后一句（第 3 行）。
4. 改 `plugin/skills/test-case-design/SKILL.md` 第 35 行（「管到哪为止」一节）第一段。
5. 改 `plugin/skills/test-case-design/README.md` 第 5、18、68 行。
6. 复核版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 1.46.6。
7. 全文搜索核对：三份文件中不再出现「被测对象」（`test-case-design/SKILL.md:170` 的术语表避免列除外）；`coding-workflow/SKILL.md` 的测评段落不再出现「直接执行」；`test-case-design` 中不再出现「改被测技能」「落成与跑测都在 `/skill-upper`」这类无条件的说法。
8. 跑 `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow`、`python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/test-case-design` 与 `bash checks/verify.sh`。

判据 11（错误处理）不适用：文档文字改动没有运行时错误、重试与状态；改完以搜索与检查脚本核对。

**抽象**

判据 12（模块内部抽象）不适用：没有代码抽象、没有预留扩展点、没有配置项。

**逐处改动**

### 1. `plugin/skills/coding-workflow/SKILL.md` 第 3 节总流程图（第 71–74 行）

原：

```text
   ├── 测评阶段（有测评时）：shared-skills:test-case-design
   │     → 用户确认设计文档
   │     → 被测对象是技能、规则等：/skill-upper 落成与跑测
   │     → 其它对象：按 plan.md 直接执行
```

改为：

```text
   ├── 测评阶段（有测评时）：shared-skills:test-case-design
   │     → 用户确认设计文档
   │     → 测试项是技能、规则等给模型使用的内容：/skill-upper 落成与跑测
   │     → 其它测试项：不调用 /skill-upper
```

### 2. `plugin/skills/coding-workflow/SKILL.md` 第 5 节「测评」第 3 条（第 193 行）

原：

```text
3. 设计文档经用户确认后落成与跑测：被测对象是技能、规则等时，由 `/skill-upper` 落成与跑测；其它对象不调用 `/skill-upper`，按 `plan.md` 里该阶段的目的、改哪些文件、关键实现点、完成判据直接执行。
```

改为：

```text
3. 设计文档经用户确认后落成与跑测：测试项是技能、规则等给模型使用的内容时，由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`。
```

### 3. `plugin/skills/test-case-design/SKILL.md` description 的最后一句（第 3 行）

原句：

```text
照设计稿落成评测配置、跑测、按跑测结果改被测技能，都用 /skill-upper。
```

改为：

```text
测试项是技能、规则等给模型使用的内容时，照设计稿落成评测配置、跑测、按跑测结果改测试项，用 /skill-upper；其它测试项不调用 /skill-upper。
```

### 4. `plugin/skills/test-case-design/SKILL.md` 第 35 行（「管到哪为止」一节）

原：

```text
**落成与跑测都不在这门技能里，用 `/skill-upper`。**落成是把设计稿变成盘上能跑的评测配置，跑测是跑起来看结果、照结论改判据——两件都在那边。这门技能到文档为止：用户直接点名要能跑的用例、手上还没有文档时，照旧先把六份出完，出完告诉他下一步用 `/skill-upper`。
```

改为：

```text
**落成与跑测都不在这门技能里；测试项是技能、规则等给模型使用的内容时，用 `/skill-upper`。**落成是把设计稿变成盘上能跑的评测配置，跑测是跑起来看结果、照结论改判据——两件都在那边。这门技能到文档为止：用户直接点名要能跑的用例、手上还没有文档时，照旧先把六份出完；测试项是技能、规则等给模型使用的内容时，出完告诉他下一步用 `/skill-upper`，其它测试项不调用 `/skill-upper`。
```

### 5. `plugin/skills/test-case-design/README.md` 第 5 行

原：

```text
三句分工：本技能只设计六份测评方案（六份通用测试设计文档）；`/skill-upper` 负责落成、跑测、按跑测结果改被测技能；两边交接的是六份测评方案，操作细节见 `SKILL.md`。
```

改为：

```text
三句分工：本技能只设计六份测评方案（六份通用测试设计文档）；测试项是技能、规则等给模型使用的内容时，`/skill-upper` 负责落成、跑测、按跑测结果改测试项，其它测试项不调用 `/skill-upper`；两边交接的是六份测评方案，操作细节见 `SKILL.md`。
```

### 6. `plugin/skills/test-case-design/README.md` 第 18 行

原：

```text
**跑某个技能已有的评测用例、或照跑出来的结果改那个技能，不在这里**——那是 `/skill-upper` 的活。这门技能只管设计用例；落成与跑测都在 `/skill-upper`。
```

改为：

```text
**跑某个技能已有的评测用例、或照跑出来的结果改那个技能，不在这里**——那是 `/skill-upper` 的活。这门技能只管设计用例；测试项是技能、规则等给模型使用的内容时，落成与跑测在 `/skill-upper`，其它测试项不调用 `/skill-upper`。
```

### 7. `plugin/skills/test-case-design/README.md` 第 68 行

原：

```text
**能跑的那些（可跑测试、评测用例）是从这六份推出来的**：成品里每条条目的编号都要搜得回文档里的那一条，评测用例的目录名照测试规程的编号与位次编。**落成与跑测都不在这门技能里**——照设计稿把配置摆到盘上、跑起来看结果、照结论改判据，都用 `/skill-upper`。这门技能到文档为止：你直接点名要能跑的用例、手上还没有文档时，Claude 照旧先把这六份出完，出完告诉你下一步用 `/skill-upper`。
```

改为：

```text
**能跑的那些（可跑测试、评测用例）是从这六份推出来的**：成品里每条条目的编号都要搜得回文档里的那一条，评测用例的目录名照测试规程的编号与位次编。**落成与跑测都不在这门技能里**——测试项是技能、规则等给模型使用的内容时，照设计稿把配置摆到盘上、跑起来看结果、照结论改判据，都用 `/skill-upper`，其它测试项不调用 `/skill-upper`。这门技能到文档为止：你直接点名要能跑的用例、手上还没有文档时，Claude 照旧先把这六份出完；测试项是技能、规则等给模型使用的内容时，出完告诉你下一步用 `/skill-upper`，其它测试项不调用 `/skill-upper`。
```

### 8. 不改的地方

- `coding-workflow/SKILL.md` 其余段落、`test-case-design/SKILL.md` 其余段落、README 其余行不改。
- 不改 `evals/` 与上列 Non-goals 里的文件。
- 版本号已从 1.46.5 改到 1.46.6（两处一致），本阶段只复核，不再改。

## What's left to the builder

- 逐处改动的引文与替换文本逐字照上面的代码块；替换时保持原行缩进与行内标点。
- 改完检查 `git diff` 只含这几处文本改动（外加本阶段设计文档与实施计划的入盘文件）。
- 按实施顺序第 6–8 步做复核与校验，都应通过。
- 不改其它文件；不建测评阶段、不跑测；不做 `skill-judge` 复查。
