# 需求：语言判据优先使用项目自己的编码规范类技能

## Status

ready

## 范围内

| 项 | 内容 |
|:---|:---|
| 语言判据来源优先级 | 需要语言判据时，当前可用技能里有与当前项目或目标语言相关的编码规范类技能（一个或多个）就整体用对方的规范，不再读 `shared-skills:language-idioms`；一个都没有才读 `shared-skills:language-idioms` 保底。 |
| 判定口径 | 哪些技能算「编码规范类技能」、是否与当前项目或目标语言相关，由当时的模型自行判断；相关的编码规范类技能可以有一个或多个，全部作为优先来源。 |
| 引用来源写法 | 引用语言判据时写 `<技能名> <条目名或小节名>`：对方规范有条目名就写条目名，没有条目名就写它的条目或小节标题；`criteria-checker` 报告写 `判据：<技能名> <条目名>`。 |
| 技术检查切换 | `criteria-checker` 也按「对方优先」：对方有编码规范类技能时按对方规范核对，派单时给对方的规范文件；没有才照现状给 `language-idioms` 参考文件。 |
| 技术检查的格式分支 | 对方的规范文件格式不是 `criteria-checker` 认的两种判据文件形制之一时，不把它当判据文件硬交，由主模型按该规范核对，并在派单里说明。 |
| 设计技能与语言判据的分界 | 三个设计技能的「与其它技能的分界」与 `detailed-design/references/criteria.md` 判据 5、6、15 中提到 `language-idioms` 的说法，统一改为编码规范类技能（对方优先，没有才用 `language-idioms`）。 |
| `language-idioms` 自身 | `language-idioms/SKILL.md` 写明：当前项目有自己的编码规范类技能时优先用对方的，本技能只作没有时的保底。 |
| 保留语言判据环节 | 需要语言判据时读判据、在设计文档依赖该判据的决定处引用、在实施计划 `Global Constraints` 对应那一行引用，这些环节保留。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 对方编码规范类技能的内容 | 不改对方的编码规范类技能。 |
| `language-idioms` 的判据内容 | 不改 `language-idioms/references/erlang.md` 的条文字句。 |
| 其它规范来源 | 不把规则文件（`CLAUDE.md`、`.claude/rules/` 等）或项目文档当作对方的开发规范来源；对方的开发规范只认编码规范类 skill。 |
| 其余流程规则 | 不改设计技能与 `criteria-checker` 除语言判据来源以外的规则。 |
| 测评 | 不进行测评：不设测评阶段，不做测试设计、落成与跑测。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 设计或实施需要语言判据时 | 架构设计、高层设计、开发阶段走到需要语言判据的地方（现在「按需读 `shared-skills:language-idioms` 的条目」的位置）。 |
| 技术检查派 `criteria-checker` 时 | 给被审文档派 `criteria-checker` 核对判据、需要随判据文件给出语言规范的场合。 |

## 核心流程

```mermaid
flowchart TD
  触发["设计或实施需要语言判据"] --> 判断{"当前可用技能里有没有与当前项目或目标语言相关的编码规范类技能？"}
  判断 -->|"有：一个或多个"| 对方["整体用对方的编码规范：读它的规范，按 `<技能名> <条目名或小节名>` 引用"]
  判断 -->|"没有"| 保底["读 shared-skills:language-idioms 保底，照现状引用条目名"]
  对方 --> 格式{"技术检查给的对方规范文件是 criteria-checker 认的形制？"}
  格式 -->|"是"| 正常1["criteria-checker 按对方规范核对"]
  格式 -->|"否"| 正常2["不硬交判据文件，由主模型按该规范核对并在派单里说明"]
  保底 --> 正常3["criteria-checker 按 language-idioms 参考文件核对"]
```

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 当前可用的编码规范类技能 | 由当时的模型从当前可用技能里判断，与当前项目或目标语言相关的都算；数量可为 0 个、1 个或多个。 |
| 需要语言判据的时机 | 架构设计、高层设计、开发阶段按需读取语言判据时；派 `criteria-checker` 做技术检查时。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| `plugin/skills/coding-workflow/SKILL.md` | 流程图三处「按需读 shared-skills:language-idioms 的条目」、第 5 节开头「六门编码指导技能」、各阶段通用规则第 5 条、开发第 1 条，改为「有对方编码规范类技能就优先用对方，没有才用 language-idioms 保底」；其余流程规则不变。 |
| `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` | 第 11 行改为对方编码规范类技能优先派单；对方规范文件形制不被 `criteria-checker` 识别时不硬交，由主模型核对并在派单里说明。 |
| `plugin/agents/criteria-checker.md` | 第 63、67 行的 `language-idioms` 写法泛化为 `<技能名> <条目名>` 与不列语言规范类技能判不适用的条目。 |
| 三个设计技能 | `architecture-design`、`high-level-design`、`detailed-design` 的「与其它技能的分界」与 `detailed-design/references/criteria.md` 判据 5、6、15 的语言判据来源改为编码规范类技能（对方优先）。 |
| `plugin/skills/language-idioms/SKILL.md` | 写明对方有编码规范类技能时优先用对方的，本技能只作保底；不改编判据条目。 |
| skill-judge 触发判断 | 是：改动落在技能包与 agent 提示词，触发 skill-judge。 |
| skill-judge | 进行 |
| 测评 | 不进行 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 有对方编码规范类技能 | 设计或实施按对方规范执行，引用写 `<技能名> <条目名或小节名>`；技术检查按对方规范核对（规范文件形制不被 `criteria-checker` 识别时由主模型按该规范核对并在派单里说明）。 |
| 没有对方编码规范类技能 | 读 `shared-skills:language-idioms` 保底，引用条目名，照现状执行。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 对方的编码规范类技能不可用（文件读不到） | 按 `coding-workflow` 既有总则：直说哪个技能不可用及原因，停止这一步，不静默跳过。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 五类位置改完 | `plugin/` 下提到 `language-idioms` 的五类引用位置都按新规则改完：`coding-workflow/SKILL.md`、`coding-workflow/references/criteria-checker-dispatch.md`、`agents/criteria-checker.md`、三个设计技能与 `detailed-design/references/criteria.md`、`language-idioms/SKILL.md`。 |
| 规则一致 | 各处都表达「有与当前项目或目标语言相关的编码规范类技能（一个或多个）就整体用对方的；没有才用 `shared-skills:language-idioms` 保底；引用写 `<技能名> <条目名或小节名>`」；流程、派单与 `criteria-checker` 报告格式一致。 |
| 无遗漏 | 在 `plugin/` 下搜 `language-idioms`，剩余出现处都是保底来源或历史说明，没有仍把它当唯一语言判据来源的表述。 |
