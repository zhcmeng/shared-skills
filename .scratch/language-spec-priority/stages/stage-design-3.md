# 阶段 3 设计：coding-workflow 的语言判据来源改为编码规范类技能优先

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；非功能：[nonfunctional-requirements.md](../nonfunctional-requirements.md)（`ready`）。

## Intent and the why

按用户反馈：在其他机器上使用时，通用的 `shared-skills:language-idioms`（当前语言写死为 Erlang OTP 29）会覆盖或影响项目自己的开发规范。已定的决策见 `requirements.md` 与 wayfinder 的 Q1–Q6：当前可用技能里有与当前项目或目标语言相关的编码规范类技能（一个或多个，由当时的模型判断）时整体用对方的规范，`shared-skills:language-idioms` 只在没有这类技能时保底；引用写 `<技能名> <条目名或小节名>`；`criteria-checker` 技术检查与报告格式一起切换；五类位置全改（`coding-workflow/SKILL.md`、`coding-workflow/references/criteria-checker-dispatch.md`、`plugin/agents/criteria-checker.md`、三个设计技能与 `detailed-design/references/criteria.md`、`language-idioms/SKILL.md`）。

## Goals, non-goals, anti-goals

**Goals**

- `plugin/skills/coding-workflow/SKILL.md`：流程图三处、第 5 节开头、各阶段通用规则第 5 条、开发第 1 条改为「有与当前项目或目标语言相关的编码规范类技能就整体用对方的规范，没有才读 `shared-skills:language-idioms` 保底；引用写 `<技能名> <条目名或小节名>`」。
- `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 第 11 行：有对方的编码规范类技能时把对方规范文件路径随本层 `criteria.md` 一并给出；对方规范文件不是 `criteria-checker` 认的两种判据文件形制之一时不把它当判据文件交，改为在派单消息里说明由主模型按该规范核对；没有这类技能时照现状给 `language-idioms` 参考文件。
- `plugin/agents/criteria-checker.md` 第 63、67 行：报告判据行改为 `判据：<技能名> <条目名>`，禁令泛化为编码规范类技能或 `language-idioms`。
- 三个设计技能（`architecture-design`、`high-level-design`、`detailed-design`）的「与其它技能的分界」与 `detailed-design/references/criteria.md` 判据 5、6、15：语言判据来源改为编码规范类技能优先；`detailed-design/references/criteria.md` 总则写明「语言判据」与引用写法。
- `plugin/skills/language-idioms/SKILL.md`：「怎么用」写明当前项目有自己的编码规范类技能时优先用对方的、本技能只作保底；引用条目写 `language-idioms <条目名>`。
- 交付前抬版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `1.46.18` → `1.46.19`，两处一致。

**设计范围**（判据 1）

本次设计的是五类位置共 8 个文件的规则文本：`coding-workflow/SKILL.md`（六处）、`coding-workflow/references/criteria-checker-dispatch.md`（一处）、`plugin/agents/criteria-checker.md`（两处）、三个设计技能的 `SKILL.md` 分界段（各一处）、`detailed-design/references/criteria.md`（总则一段与判据 5、6、15 三条）、`language-idioms/SKILL.md`（「怎么用」一段），以及两处版本号。`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有场景与步骤可对应；这是技能文本改动，没有代码模块、接口与数据结构。

**Non-goals**

- 不改 `language-idioms/references/erlang.md` 的条文字句。
- 不改三个设计技能与 `criteria-checker` 除语言判据来源以外的规则。
- 不改 `plugin/rules/`、`.claude/rules/`、`evals/`、`docs/`、`checks/`。
- 不把规则文件（`CLAUDE.md`、`.claude/rules/` 等）或项目文档当作对方的开发规范来源，对方的开发规范只认编码规范类 skill。
- 不改 `coding-workflow/references/plan.md` 与 `coding-workflow/references/skill-judge-dispatch.md`。
- 不做测评，不设测评阶段。

**Anti-goals**

- 有对方编码规范类技能时仍读 `shared-skills:language-idioms`，或逐项混用（对方没覆盖的主题用 `language-idioms` 补）。
- 把「编码规范类技能」扩大成规则文件、项目文档或别的不属于 skill 的来源。
- 对方规范文件形制不被 `criteria-checker` 识别时仍把它当判据文件硬交，让「判据文件格式不支持核对」把技术检查整个停下。
- 引用语言判据时不标来源，只写条目名。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 是「本层不适用」的 `Status: frozen` 结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接；本设计不修改全局设计文档。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 是 `ready` 的不适用结论文档，五类约束均无适用条目，无需应对。
- 依据只取 `requirements.md`「范围内」「改动项与改动边界」与 wayfinder Q1–Q6 的答案；本设计不补需求。
- 术语用 `GLOSSARY.md` 的「编码规范类技能」「语言判据」；「对方」指当前项目自己的编码规范类技能。
- 判据 14（只写意图，模式写代价）：不引入模式名。
- 判据 15（层级分界）：不补需求、不改全局设计、不写别层内容；不写函数体与测试代码。
- 语言判据：本次改的是 Markdown 文档，不涉及代码，没有适用的语言判据条目，设计不引用。
- 行号：以下行号均指改动前的文件（插件版本 1.46.18）。

## Approaches

**方案 A（已选）：全链一起切，五类位置同改。** 需要语言判据时、引用写法、`criteria-checker` 派单与报告、设计技能分界、`language-idioms` 自身都统一成「当前项目自己的编码规范类技能优先，`language-idioms` 保底」；对方规范文件不是 `criteria-checker` 认的形制时不硬交，由主模型按该规范核对并在派单消息里说明。用户 Q3、Q4 选定。

**方案 B：只改主模型读取语言判据的环节，`criteria-checker` 与设计技能分界不动。** 不取：设计阶段换了来源，技术检查仍按 `language-idioms` 挑毛病，仍会覆盖对方的规范（Q3 未选）。

**方案 C：只改 `coding-workflow/SKILL.md`，`language-idioms` 自身与设计技能分界不动。** 不取：单独使用 `language-idioms` 或在设计技能里按分界取语言判据时仍指向 `language-idioms`（Q4 未选）。

## The parts of the how they decided, as they decided them

**接口**

不适用。判据 3（公开接口清单）、判据 4（输入输出契约）、判据 5（错误表达）、判据 6（并发安全）、判据 7（接口宽度）均不适用：本次没有代码接口、公开符号与跨模块调用，产出是技能与 agent 提示词的规则文本。

**数据结构与状态**

不适用。判据 8（数据结构）、判据 9（状态与转换）不适用：没有数据结构与状态机。

**处理逻辑与错误**

判据 10（判断顺序）：本次改动定下的规则按下面的顺序执行：

1. 设计或实施需要语言判据时，看当前可用技能里有没有与当前项目或目标语言相关的编码规范类技能（一个或多个）；哪些算编码规范类技能、是否与当前项目或目标语言相关，由当时的模型判断。
2. 有：整体用对方的规范，不再读 `shared-skills:language-idioms`；引用写 `<技能名> <条目名或小节名>`（对方规范没有条目名时写它的条目或小节标题），设计文档写在依赖该判据的决定处，实施计划写在 `Global Constraints` 对应那一行。
3. 没有：读 `shared-skills:language-idioms` 保底，引用写 `language-idioms <条目名>`。
4. 派 `criteria-checker` 做技术检查时：有对方的编码规范类技能，就把对方规范文件的路径随本层 `criteria.md` 一并给出；对方规范文件不是 `criteria-checker` 认的两种判据文件形制（带档位分组的判据文件、总则加编号条目的判据文件）之一时，不把它当判据文件交，改为在派单消息里说明由主模型按该规范核对；没有这类技能时，目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时，把该文件路径随本层 `criteria.md` 一并给出。
5. `criteria-checker` 报告里的判据行：判据来自编码规范类技能或 `language-idioms` 的条目时写 `判据：<技能名> <条目名>`。

判据 11（错误处理）：不适用，规则文本没有运行时错误。对方的编码规范类技能不可用（文件读不到）时按 `coding-workflow` 既有总则处理（直说哪个技能不可用及原因，停止这一步，不静默跳过），不改总则。

判据 12（模块内部抽象）：不适用，没有代码抽象、预留扩展点与配置项。

## 逐处改动

### 1. `plugin/skills/coding-workflow/SKILL.md` 流程图三处（第 54、62、73 行）

原文（三处正文相同，缩进随所在行）：

```text
（按需读 shared-skills:language-idioms 的条目）
```

改为：

```text
（按需读语言判据：有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 shared-skills:language-idioms 的条目）
```

### 2. `plugin/skills/coding-workflow/SKILL.md` 第 159 行（第 5 节开头）

原文：

```text
六门编码指导技能（`shared-skills:requirements-doc`、`shared-skills:nonfunctional-requirements`、`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design`、`shared-skills:language-idioms`）在需求环节与设计阶段被使用，各自的写法与判据按技能文档执行，不在这里重复。
```

改为：

```text
六门编码指导技能（`shared-skills:requirements-doc`、`shared-skills:nonfunctional-requirements`、`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design`、`shared-skills:language-idioms`）在需求环节与设计阶段被使用，各自的写法与判据按技能文档执行，不在这里重复；其中 `shared-skills:language-idioms` 只在当前项目没有自己的编码规范类技能时保底，语言判据的来源与引用按「各阶段通用规则」第 5 条。
```

### 3. `plugin/skills/coding-workflow/SKILL.md` 第 178 行（各阶段通用规则第 5 条）

原文：

```text
5. 语言判据依据：引用前读 `shared-skills:language-idioms`，按它的引用规则写条目名，不凭记忆；设计文档写在依赖该判据的决定处；实施计划写在 `Global Constraints` 对应那一行；两处都不新增字段。
```

改为：

```text
5. 语言判据依据：需要语言判据时，看当前可用技能里有没有与当前项目或目标语言相关的编码规范类技能（一个或多个，哪些算由当时的模型判断）；有就整体用对方的规范，不再读 `shared-skills:language-idioms`；一个都没有才读 `shared-skills:language-idioms` 保底。引用前读所用的规范，不凭记忆；引用写 `<技能名> <条目名或小节名>`（对方规范没有条目名时写它的条目或小节标题）；设计文档写在依赖该判据的决定处；实施计划写在 `Global Constraints` 对应那一行；两处都不新增字段。
```

### 4. `plugin/skills/coding-workflow/SKILL.md` 第 201 行（开发第 1 条）里的句子

原文片段：

```text
开发阶段依次跑：通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`，按需读 `shared-skills:language-idioms`。
```

改为：

```text
开发阶段依次跑：通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`，按需读语言判据（有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 `shared-skills:language-idioms` 的条目，见「各阶段通用规则」第 5 条）。
```

### 5. `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 第 11 行

原文：

```text
- 目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时，把该文件路径随本层 `criteria.md` 一并给出。
```

改为：

```text
- 有与当前项目或目标语言相关的编码规范类技能时，把对方规范文件的路径随本层 `criteria.md` 一并给出；对方的规范文件不是 `criteria-checker` 认的两种判据文件形制（带档位分组的判据文件、总则加编号条目的判据文件）之一时，不把它当判据文件交，改为在派单消息里说明由主模型按该规范核对。没有这类技能时，目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时，把该文件路径随本层 `criteria.md` 一并给出。
```

### 6. `plugin/agents/criteria-checker.md` 第 63、67 行

原文（第 63 行）：

```text
- 判据来自 `language-idioms` 的条目时写 `判据：language-idioms <条目名>`。
```

改为：

```text
- 判据来自编码规范类技能或 `language-idioms` 的条目时写 `判据：<技能名> <条目名>`。
```

原文（第 67 行）：

```text
禁令：不写核对过程、不复述判据原文、不大段摘抄被审文档原文、不逐条给合格判据写理由、不加合格总结、不列 `language-idioms` 判不适用的条目。
```

改为：

```text
禁令：不写核对过程、不复述判据原文、不大段摘抄被审文档原文、不逐条给合格判据写理由、不加合格总结、不列编码规范类技能或 `language-idioms` 判不适用的条目。
```

### 7. 三个设计技能的「与其它技能的分界」（各第 42 行）

三个文件（`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`）里同一片段原文：

```text
语言惯例归 `language-idioms`，引用时写条目名；
```

改为：

```text
语言判据归当前项目自己的编码规范类技能（一个都没有才归 `language-idioms`），引用时写 `<技能名> <条目名或小节名>`；
```

### 8. `plugin/skills/detailed-design/references/criteria.md` 总则与判据 5、6、15

总则第 5 行后新增一段：

```text
判据 5、6、15 里的「语言判据」指目标语言里「怎么写不会出错、哪些是默认做法」的条目与判据，由编码规范类技能或 `shared-skills:language-idioms` 提供：当前可用技能里有与当前项目或目标语言相关的编码规范类技能（一个或多个）时整体用对方的规范，一个都没有才用 `shared-skills:language-idioms`。引用语言判据的条目时写 `<技能名> <条目名或小节名>`（对方规范没有条目名时写它的条目或小节标题）。
```

判据 5（第 32 行）原文片段：

```text
错误怎么表达按目标语言惯例写；用到 `language-idioms` 的条目时，在用到它的决定处写条目名作依据。
```

改为：

```text
错误怎么表达按语言判据写；用到语言判据的条目时，在用到它的决定处写 `<技能名> <条目名或小节名>` 作依据。
```

判据 6（第 36 行）原文片段：

```text
并发原语按目标语言惯例写；用到 `language-idioms` 的条目时，在用到它的决定处写条目名作依据。
```

改为：

```text
并发原语按语言判据写；用到语言判据的条目时，在用到它的决定处写 `<技能名> <条目名或小节名>` 作依据。
```

判据 15（第 80 行）原文片段：

```text
不写语言规则（引用 `language-idioms` 的条目名）；
```

改为：

```text
不写语言规则（引用语言判据的条目，写 `<技能名> <条目名或小节名>`）；
```

### 9. `plugin/skills/language-idioms/SKILL.md` 「怎么用」段（第 20 行）

原文：

```text
按当前项目的目标语言读 `references/<language>.md`；没有该语言的参考文件时，说明当前不支持这门语言并停下。读之前先确认参考文件头写的最低支持版本：项目实际使用的版本不低于它时直接使用；低于它时说明最低支持版本，不直接按该文件给判据。用户索要某语言的判据时，把该语言参考文件的全文原样交给用户，不自行数条数、不改写、不另加摘要。设计文档与实施计划引用条目时写条目名，不写编号。
```

改为：

```text
当前项目有自己的编码规范类技能时优先用对方的规范，本技能只作没有这类技能时的保底。按当前项目的目标语言读 `references/<language>.md`；没有该语言的参考文件时，说明当前不支持这门语言并停下。读之前先确认参考文件头写的最低支持版本：项目实际使用的版本不低于它时直接使用；低于它时说明最低支持版本，不直接按该文件给判据。用户索要某语言的判据时，把该语言参考文件的全文原样交给用户，不自行数条数、不改写、不另加摘要。设计文档与实施计划引用条目时写 `language-idioms <条目名>`，不写编号。
```

### 10. 版本号文件

- `plugin/.claude-plugin/plugin.json` 第 4 行：`"version": "1.46.18"` 改为 `"version": "1.46.19"`。
- `.claude-plugin/marketplace.json` 第 9 行：`"version": "1.46.18"` 改为 `"version": "1.46.19"`。

## What's left to the builder

- 改后文本里的标点、连接词与换行可按原文件相邻条文的写法微调，不改变上面已定的内容与判定。
- 行号以改动前的文件为准，改动时按字符串匹配定位，不只依赖行号。
- 改完跑 `bash checks/verify.sh`，应通过；在 `plugin/` 下搜 `language-idioms`，剩余出现处都是保底来源或历史说明，没有仍把它当唯一语言判据来源的表述。
- `evals/` 与范围外的文件不改。
