# 阶段 15 设计：详细设计阶段的设计文档结构兼容 brainstorming 与 detailed-design

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（`frozen`）、[high-level-design.md](../high-level-design.md)（`frozen`，本层不适用）。
> 需求：[requirements.md](../requirements.md)（`ready`），阶段 15 的需求见其「阶段 15 的需求」。决策：[票 17](../issues/17-brainstorming-detailed-design-compat.md)。

## 意图与为什么

阶段 9.2 全量验收第三遍（批次 `2026-12-14-2312`）的 TC-58 失败：被测会话调用了 `brainstorming`、`detailed-design`、`language-idioms`，但产出的 `stages/stage-design-3.md` 按 detailed-design 的 15 条判据组织，缺 Written Design 六类中的「意图与为什么」与「留给实施者的」，「目标与非目标」只在范围里间接写到；前两遍的文档覆盖了六类。

规则现状：`coding-workflow` 第 3 节规定阶段设计文档按 `superpowers:brainstorming` 写，按技能文档要求的栏目与头部写全；同一阶段还要配 `shared-skills:detailed-design` 的 15 条判据，但 `detailed-design` 不提供模板、不规定栏目和顺序。两套要求不同形。

用户 2026-12-15 在票 17 定：详细设计阶段的设计文档以 `brainstorming` 的 Written Design 六类为一级栏目，`detailed-design` 判据的内容按归属落进对应类，写进 `coding-workflow` 第 3 节。

## 目标与非目标

**目标**

- 在 `plugin/skills/coding-workflow/SKILL.md` 第 3 节开头第一段之后补一段：写明详细设计阶段 `stages/stage-design-N.md` 的设计文档以 Written Design 六类为一级栏目、`detailed-design` 判据的内容按归属落进对应类，以及阶段 1、2 的全局设计文档不套这个结构。
- 版本号抬最后一位，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致：`1.45.3` 改为 `1.45.4`。

**非目标**

- 不改 `shared-skills:detailed-design` 的 `SKILL.md` 与判据文件。
- 不改 `superpowers:brainstorming` 等第三方技能。
- 不拆分 `coding-workflow`，保持单文件。
- 不改阶段 1、2 全局设计文档的模板与写法。
- 不改阶段 9.2 的评测判据、用例与跑测安排（票 17 第 4 条：留到测评阶段处理）。

**反目标**

- 把 `detailed-design` 的 15 条判据改写成一套模板栏目，或在六类之外另起一套并列的详细层结构——两套结构并存时模型仍可能只按判据组织文档，回到 TC-58 的失败。
- 把结构要求写进 `detailed-design` 的 `SKILL.md` 或第三方 `brainstorming`；`detailed-design` 只给判据、不规定栏目和顺序，`brainstorming` 不改（票 17 第 3 条）。
- 顺带改第 3 节里与本次无关的规则，或改技能名、frontmatter、产物表。

**设计范围（detailed-design 判据 1）**

- 本设计覆盖的模块是 `plugin/skills/coding-workflow/SKILL.md` 的第 3 节：这段处理负责在「设计文档按 `brainstorming` 写」的规则之后补上详细设计阶段文档的结构要求。另有 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号字段随本段改动同步抬一位。
- `high-level-design.md` 本层不适用，没有场景或步骤编号可对应。本设计不涉及数据流，没有用到高层没有提供的数据，也没有产出高层没有产出的数据。

## 约束

**架构设计约束的承接（detailed-design 判据 2）**

| 架构设计里的约束 | 本设计的做法 |
|:---|:---|
| 流程正文放 `skills/`，`disable-model-invocation: true` 的技能只由用户输入名字触发 | 只改 `plugin/skills/coding-workflow/SKILL.md` 正文；frontmatter 不动 |
| `skills` 模块的对外暴露面是各 `SKILL.md` 的 `name` | 不改技能名与目录名 |
| `plugin/` 下的东西都会随插件发给每个使用者 | 只加一段流程说明文字，不带测试用例、设计稿或临时内容 |
| 两份插件描述的 `version` 两处一致 | 两处同抬最后一位：`1.45.3` 改为 `1.45.4` |
| 修改原有内容抬版本号最后一位 | 按此抬 |

本设计不改架构设计里的任何一条。

**非功能约束（detailed-design 判据 13）**

`nonfunctional-requirements.md` 的结论是本需求不涉及非功能约束，不适用。

**其它约束**

- 新增文字只放在第 3 节开头，不改第 3 节的其它段落，不改其它节的条号与内容。
- 本次不改代码，不使用 `language-idioms` 的条目。

## 方案

**做法 A（采用）：六类为一级栏目，detailed-design 判据的内容按归属落进对应类。** 用户 2026-12-15 在票 17 定：一级栏目是意图与为什么；目标与非目标（或反目标）；约束；方案；已定的做法；留给实施者的。判据 1 进「目标与非目标」；判据 2、13 进「约束」；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组进「已定的做法」；判据 14、15 不设栏目，是全文要求。一套栏目同时满足两套要求。

**做法 B（不采用）：六类之后再列详细层结构。** 文档里并列两套结构，模型仍可能只写其中一套；判据 2、13 与「约束」重叠，判据 1 与「目标与非目标」重叠，同样的内容要写两遍。

**落点：`coding-workflow` 第 3 节（采用）。** 第 3 节本来就规定设计文档按 `brainstorming` 写；`detailed-design` 只提供判据、不规定栏目和顺序，`brainstorming` 是第三方不改（票 17 第 3 条）。

**写法：新起一段。** 放在第 3 节第一段「每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写，按技能文档要求的栏目与头部写全；实施计划按 `superpowers:writing-plans` 写。」之后，不改第一段原文，不改节标题。

## 已定的做法

### 新增的一段

位置：`plugin/skills/coding-workflow/SKILL.md` 第 3 节，第一段「每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写，按技能文档要求的栏目与头部写全；实施计划按 `superpowers:writing-plans` 写。」之后，另起一段。

新增文字（普通段落，不加粗，不新增标题或列表）：

> 详细设计阶段（`stages/stage-design-N.md`）的设计文档以 `superpowers:brainstorming` 的 Written Design 六类为一级栏目：意图与为什么；目标与非目标（或反目标）；约束；方案；已定的做法；留给实施者的。`shared-skills:detailed-design` 判据的内容按归属落进对应类：判据 1（设计范围）进「目标与非目标」；判据 2（上层约束的承接）、判据 13（非功能约束的详细层应对）进「约束」；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组进「已定的做法」；判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。阶段 1、2 的全局设计文档（`architecture-design.md`、`high-level-design.md`，各有模板）不套这个结构。

### 接口（detailed-design 判据 3–7）

- 判据 3 公开接口清单：不适用。改动只是技能正文的一段文字；技能名 `coding-workflow` 与 frontmatter 字段不变，没有公开接口或调用参数变化。
- 判据 4 输入输出契约：不适用。没有接口，没有输入输出契约。
- 判据 5 错误表达：不适用。技能是文本，不提供运行时返回值或错误码；写错由阶段的校验或评审发现，见「留给实施者的」。
- 判据 6 并发安全：不适用。只读文本，没有可并发调用的接口，也没有共享可变状态。
- 判据 7 接口宽度：不适用。没有新增公开符号；`skills` 模块的对外暴露面仍是各 `SKILL.md` 的 `name`。

### 数据结构与状态（detailed-design 判据 8–9）

- 判据 8 数据结构：不适用。不新增或修改任何数据结构。
- 判据 9 状态与转换：不适用。本段不持有状态；文档的 `Status` 规则不改。

### 处理逻辑与错误（detailed-design 判据 10–11）

- 判据 10 算法与判断顺序：不适用。没有处理入口、分支或循环。
- 判据 11 错误处理：不适用。没有运行时错误来源与处理逻辑。

### 抽象（detailed-design 判据 12）

- 判据 12 模块内部抽象：不适用。没有声明接口、回调或类型参数。

### 版本号

| 文件 | 原值 | 新值 |
|:---|:---|:---|
| `plugin/.claude-plugin/plugin.json` 的 `version` | `1.45.3` | `1.45.4` |
| `.claude-plugin/marketplace.json` 的 `plugins[0].version` | `1.45.3` | `1.45.4` |

### 全文要求（detailed-design 判据 14、15）

- 判据 14：本文没有模式名或设计手法名。
- 判据 15：不抄高层设计（高层不适用）；不改架构设计定的模块边界、依赖方向、技术选型；不写语言规则；不补需求；不写函数体与测试代码。

## 留给实施者的

- 按「已定的做法」里的位置与文字插入一段，只改这一处正文；两处版本号同步改为 `1.45.4`。
- 完成后运行 `bash checks/verify.sh --changed`，期望全部通过。
- 不改 `detailed-design`、`brainstorming`、阶段 1、2 的全局设计文档与第 3 节的其它内容；执行步骤与验证命令由 `superpowers:writing-plans` 写进 `stages/stage-plan-15.md`。
