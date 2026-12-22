# 阶段 3 设计：在 coding-workflow 流程中增加术语与 ADR 维护

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；决策：[map.md](../map.md) 与七张决策票。

## Intent and the why

按用户已定的七张决策票，在 `plugin/skills/coding-workflow/SKILL.md` 的流程里增加术语与 ADR 的维护：第 4 节需求环节新增第 10 条，第 5 节架构设计、高层设计、开发各新增一条编号条目，四处通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；第 3 节总流程图在同样四处画出调用行；第 6 节在产物树外写一条说明，并把读 `docs/agents/domain.md` 并进现有的读侧约定；第 4 节总则加一条通用不可用规则，删掉 skill-judge 专有的两处不可用处理；旧记录两处（issue 21 的 `## Comments`、旧地图第 42 行括注）补上 2026-12-21 修订。

只写「通过 Skill 工具发起 `mattpocock-skills:domain-modeling`……按它的说明使用」，不写该技能的判据、触发条件、格式或产物路径（票 25）。本轮不改 `plugin/skills/coding-workflow/references/`、`docs/agents/domain.md`、常驻规则、`evals/` 与 `checks/`。

## Goals, non-goals, anti-goals

**Goals**

- 四处调用点按票 01 的位置与统一句式写入 `SKILL.md`：第 4 节需求环节新增第 10 条；第 5 节架构设计、高层设计、开发各新增一条编号条目，原条目编号顺延；「适用」分支才调用，不适用不调。
- 第 3 节总流程图按票 02 在四处加调用行，与正文用同一个关键词 `mattpocock-skills:domain-modeling`。
- 第 6 节按票 03 加「术语表与 ADR 不在本树内」一条，读侧一条并成带两个指针的句子；产物树不改。
- 第 4 节总则末尾加票 07 的通用不可用规则；删掉 `SKILL.md:112` 与 `SKILL.md:130` 的两处 skill-judge 不可用处理（票 06）。
- 旧记录两处按票 04 的文字修订；旧 effort 的 5 处历史字句不动。
- 调用引发的设计文档用词修改与「不留记录」两句（票 01）写进调用条目（做法 A）。

**设计范围**

本次设计的是 `plugin/skills/coding-workflow/SKILL.md` 的文档规则改动（第 3、4、5、6 节与两处删除）与旧记录两处的修订文字。高层设计为不适用结论文档，没有场景与步骤可对应；这是文档改动，没有代码模块、接口与数据结构。

**Non-goals**

- 不修需求环节核对的 4 条未挑中的 skill-judge 现状问题（问题见 `requirements.md` 范围外）。
- 不改 `plugin/skills/coding-workflow/references/`、`docs/agents/domain.md`、常驻规则、`evals/coding-workflow-rules/`、`checks/verify.d/95-coding-workflow-skill.sh`。
- 不改 `.scratch/coding-guidance-skills/requirements.md`、`plan.md`、`stages/stage-design-16.md` 的历史字句，也不改 issue 21 的 `Status` 或旧地图其它行。
- 不改 `plan.md` 的阶段结构与阶段类型；不在测评阶段或交付前复查加调用点。

**Anti-goals**

- 复述 `mattpocock-skills:domain-modeling` 的内容：判据、触发条件、格式、产物路径（如 `GLOSSARY.md`、`docs/adr/`）。
- 为 `domain-modeling` 或 skill-judge 单写不可用处理规则；不可用只按第 4 节总则的一条通用规则。
- 在图上加「图下共同行」，或在「不适用」分支加调用行。
- 在「不适用」阶段仍调用 `mattpocock-skills:domain-modeling`。
- 写「可用后补做」；只停下来。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 的 `Status` 是 `ready` 的不适用结论文档，没有数据规模、性能上限、并发与超时、资源边界、失败与重试的约束要应对。
- 语言判据：本次改的是 Markdown 文档，不涉及代码，`shared-skills:language-idioms` 无适用条目，设计不引用语言判据。
- 引用第三方技能时只写「通过 Skill 工具发起 `mattpocock-skills:domain-modeling`……按它的说明使用」，不写该技能的任何判据、触发条件、格式或产物路径（票 25）。
- 第 3 节的图是调用顺序的唯一来源：先改图，再按图改正文；图与正文用同一关键词 `mattpocock-skills:domain-modeling`；不新增校验脚本（票 02、23）。
- 第 6 节产物树保持原样，不写多上下文细节（票 03）。
- 版本号：当前 1.46.1，阶段 4 交付前抬最后一位到 1.46.2，两处一致；本阶段不改版本号。
- 正文中文、平白表述；不写比喻、自造压缩词。

## Approaches

**做法 A（采用）：四处调用条目各自完整；共用规则写进条目。**

第 4 节第 10 条写需求环节的调用与「不留记录」；第 5 节三处新条目在统一句式之后，把票 01 的「调用引发的设计文档用词修改」与「不留记录」两句一并写进同一条目。三处条目文字相同，与现有三个阶段的「技术检查」「状态」「不适用」等条目各自完整、逐段重复的写法一致。读者读到条目就知道完整规则，不必回翻。

**做法 B（不采用）：第 5 节开头写共用说明段，三处条目只留统一句式。**

把「用词修改」「不留记录」放在第 5 节开头的公共段落，三处新条目只写统一句式。不取：第 5 节开头现有两段是「六门编码指导技能」与「技术检查借用」的引出，不是阶段规则本身；需求环节的「不留记录」也覆盖不到；与各阶段条目各自完整的现有写法不一致。

**做法 C（不采用）：把「不留记录」放进第 4 节总则。**

把「不留记录」当全局规则写进总则，第 4 节第 10 条与第 5 节三处条目不重复。不取：票 07 已把总则末尾留给通用不可用规则，且总则写的是全流程总原则，写入单技能的规则不合适。

**落点：仓库工作区。** 改 `plugin/skills/coding-workflow/SKILL.md` 与 `.scratch/coding-guidance-skills/` 下的旧记录两处；不新增文件、不新建技能目录。

## The parts of the how they decided, as they decided them

**接口**

不适用。判据 3（公开接口清单）、判据 4（输入输出契约）、判据 5（错误表达）、判据 6（并发安全）、判据 7（接口宽度）均不适用：本次改的是技能正文与旧记录文字，没有代码接口、公开符号或跨模块调用。

**数据结构与状态**

不适用。判据 8（数据结构）、判据 9（状态与转换）不适用：没有数据结构、没有状态机，也不改 `Status` 字段的取值。

**处理逻辑与错误**

判据 10（判断顺序）——实施顺序：

1. 先改第 3 节总流程图：需求环节块末尾、阶段 1 适用分支、阶段 2 适用分支、开发阶段，四处各加一行（票 02）。
2. 按图改正文：第 4 节总则末尾加通用不可用规则；第 4 节需求环节删第 9 条末尾段、加第 10 条；第 5 节三处各加一条调用条目并顺延编号、阶段 1、2 的「不适用」条加「不调用 `mattpocock-skills:domain-modeling`」；第 4 节交付前复查末尾删句；第 6 节加一条说明并合并读侧一条。
3. 改旧记录两处：issue 21 的 `## Comments`、旧地图第 42 行行末括注。
4. 全文搜 `mattpocock-skills:domain-modeling`，核对图与正文的四处一致；搜 `判据读不到`、`skill-judge 技能缺失`，确认已删干净。
5. 跑 `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow` 与 `bash checks/verify.sh --changed`。

判据 11（错误处理）不适用：文档改动没有运行时错误、重试与状态；措辞拿不准时回对应决策票的 Answer 核对，不自行加内容。

**抽象**

判据 12（模块内部抽象）不适用：没有代码抽象、没有预留扩展点、没有配置项。

**逐处改动**

以下行号指改动前的 `plugin/skills/coding-workflow/SKILL.md`。

### 1. 第 3 节总流程图（第 28–84 行）

(a) 需求环节块：在「要定的方面照它的说明」（第 42 行）之后、`   ▼`（第 43 行）之前加一行：

```text
   │  术语与 ADR：两份需求文档写完后、判定完成条件前，通过 Skill 工具发起 mattpocock-skills:domain-modeling
```

(b) 阶段 1 适用分支：在 `   │             → 写 architecture-design.md`（第 51 行）与 `   │             → builder check → 用户批准 → Status: frozen`（第 52 行）之间加一行：

```text
   │             → 通过 Skill 工具发起 mattpocock-skills:domain-modeling
```

(c) 阶段 2 适用分支：在 `   │             → 写 high-level-design.md`（第 58 行）与 `   │             → builder check → 用户批准 → Status: frozen`（第 59 行）之间加同一行：

```text
   │             → 通过 Skill 工具发起 mattpocock-skills:domain-modeling
```

(d) 开发阶段：在 `   │     → 写 stages/stage-design-N.md`（第 63 行）与 `   │     → builder check → 用户批准`（第 64 行）之间加一行：

```text
   │     → 通过 Skill 工具发起 mattpocock-skills:domain-modeling
```

「不适用」分支不加；图下不加共同行。

### 2. 第 4 节总则（第 90 行之后）

在第 90 行总则段之后空一行另起一段，加票 07 的原文：

```text
本流程用到的任一技能不可用（缺失或文件不可读）时，直说哪个技能不可用及原因，停止这一步，不静默跳过。
```

### 3. 第 4 节需求环节第 9 条末尾（第 111–112 行）

删掉第 112 行整段与第 111 行的空行：

```text
   判据读不到（skill-judge 技能缺失或文件不可读）时，直说原因，停止本次核对或复查这一步，不静默跳过；与技能包无关的改动照常推进，技能类需求在补做完成前不进入 `plan.md`、不交付，skill-judge 可用后补做。
```

删后第 110 行列表项之后隔着第 113 行的空行接「需求环节不派子代理：需求由用户核对意图。」（第 114 行）。

### 4. 第 4 节需求环节新增第 10 条

在第 9 条的最后一项（第 110 行）之后直接加第 10 条，与第 9 条之间不空行；第 113 行的空行保留，后面接第 114 行「需求环节不派子代理：需求由用户核对意图。」：

```text
10. **术语与 ADR**：两份需求文档写完后、判定完成条件（Status 转 `ready`）前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`，按它的说明使用。不留记录：设计文档与产物里不加字段、不建文件。
```

### 5. 第 4 节交付前复查（第 130 行）

行末「问题清单在对话里出，不落盘；判据读不到时按第 9 条末尾处理。」改为「问题清单在对话里出，不落盘。」（删掉「；判据读不到时按第 9 条末尾处理」并把分号改句号）。

### 6. 第 5 节架构设计（第 140–147 行）

(a) 在第 1 条（第 140 行）之后、原第 2 条（第 141 行）之前插入新的第 2 条，原第 2–8 条顺延为第 3–9 条：

```text
2. 术语与 ADR：写设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），按它的说明使用。调用引发的设计文档用词修改在进入技术检查前改完；技术检查通过、用户批准后不为此重走；之后若还要改设计文档，按各阶段现行的退回规则处理（阶段 1、2 退回 `draft` 重走技术检查与用户批准；开发阶段按既有规则重走检查与批准）。不留记录：设计文档与产物里不加字段、不建文件。
```

(b) 原第 5 条「不适用」（顺延后为第 6 条，第 144 行）里的「不跑开发阶段的设计流程与实施计划流程、不派 builder check、不执行。」改为「不跑开发阶段的设计流程与实施计划流程、不派 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行。」

### 7. 第 5 节高层设计（第 151–158 行）

(a) 同第 6 节 (a)：在第 1 条（第 151 行）之后、原第 2 条（第 152 行）之前插入新的第 2 条（文字与第 6 节 (a) 相同），原第 2–8 条顺延为第 3–9 条。

(b) 原第 5 条「不适用」（顺延后为第 6 条，第 155 行）里的「不跑开发阶段的设计流程与实施计划流程、不派 builder check、不执行。」改为「不跑开发阶段的设计流程与实施计划流程、不派 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行。」

### 8. 第 5 节开发（第 162–170 行）

在条目 2（第 163 行）之后、原条目 3「技术检查」（第 164 行）之前插入新的条目 3（文字与第 6 节 (a) 相同），原条目 3–9 顺延为 4–10。

### 9. 第 6 节（第 206–210 行）

(a) 在「测评设计文档不在本树内：……」（第 208 行）之后、「读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`……」（第 209 行）之前插入一条：

```markdown
- 术语表与 ADR 不在本树内：由 `mattpocock-skills:domain-modeling` 维护，位置与格式按它的规则。
```

(b) 第 209 行整句改为：

```markdown
- 读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`，按它的约定建地图与决策 ticket；探索代码前读 `docs/agents/domain.md`，按两份文件的约定做。
```

产物树（第 187–204 行）不改；多上下文细节不写。

### 10. 旧记录：issue 21 的 `## Comments`

在 `.scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md` 的 `## Comments`（第 34 行）之后空一行追加一条列表项：

```markdown
- 2026-12-21 修订（用户澄清）：2026-12-15 的修订针对的是术语表的位置（原计划把 `glossary.md` 放进 `.scratch/<effort>/` 的产物树，位置不对），不是禁止 `coding-workflow` 处理术语、ADR。上面「修订（2026-12-15，用户）」里「coding-workflow 完全不涉及术语表」「不再写什么时候调 `domain-modeling`」两句作废；其余（`glossary.md` 不进 `.scratch/<effort>/` 产物树、术语表由 `mattpocock-skills:domain-modeling` 维护、位置按它的规则）仍有效。`coding-workflow` 恢复在流程中调用 `domain-modeling`，见新地图 `.scratch/coding-workflow-term-adr/map.md`。
```

`Status: resolved` 与其它行不动。

### 11. 旧记录：旧地图第 42 行行末

在 `.scratch/coding-guidance-skills/map.md` 第 42 行行末（「……见 [issues/21-glossary-follow-domain-modeling.md](issues/21-glossary-follow-domain-modeling.md)。」之后）追加：

```markdown
（2026-12-21 修订：`coding-workflow` 恢复在流程中调用 `domain-modeling`；「coding-workflow 不涉及术语表，正文与产物都不提它」作废，位置仍按 `domain-modeling` 的规则；见[新地图](../coding-workflow-term-adr/map.md)。）
```

不加 `Status` 行；旧地图其它行不动。

## What's left to the builder

- 三处新条目插进去后，原条目编号顺延要逐条改到位：架构设计、高层设计 2–8 变 3–9，开发 3–9 变 4–10；正文里没有别处引用这些条目编号。
- 第 4 节需求环节删第 112 行时连同它前面的空行（第 111 行）一起删；第 10 条紧跟第 9 条末项（不空行），第 10 条之后保持空一行接「需求环节不派子代理」。
- 旧记录追加与括注按各自文件现有格式落地（Comments 用列表项；旧地图括注接在句末链接之后）。
- 旧 effort 5 处历史字句不动：`requirements.md:335`、`:372`，`plan.md:598`、`:613`，`stages/stage-design-16.md:32`。
- 跑 `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow` 与 `bash checks/verify.sh --changed`，都应通过。
- 不改其它任何文件；版本号在阶段 4 抬；本阶段不提交（提交由后续步骤决定）。
