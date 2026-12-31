# 需求：coding-workflow 默认修复全部 Minor 与 skill-judge 反馈后交用户确认

## Status

ready

## 范围内

| 项 | 内容 |
|:---|:---|
| 默认修复全部 Minor | 开发阶段执行实施计划时（`superpowers:executing-plans` / `superpowers:subagent-driven-development`），任务评审与最终评审报出的 Minor 等级发现默认全部修掉；不再照原文记 `minor (deferred)` 不修。 |
| 停下问用户的条件 | 只有修某个 Minor 需要改上游文档时才停下问用户是否处理：<br>① 需要改 `requirements.md` 或 `nonfunctional-requirements.md`（按现行规则退回 `needs-info`、重新交用户确认）；<br>② 需要改已冻结的 `architecture-design.md` 或高层设计文档（`high-level-design.md`、`high-level-design/stage-N.md`）：① 档退回 `draft` 重新批准，或 ② 档保持 `frozen` 的同步修订、重新交用户批准。 |
| 用户可只处理其中一部分 | 停下问用户时，用户可逐个 Minor 选择只处理其中一部分；选中的处理，没选的照原文记 `minor (deferred)`、列入收尾的「Deferred minors」清单，不转成 `Ruling:`。 |
| 其余 Minor 直接修 | 修当前实施子阶段设计文档 `stages/stage-design-<子编号>.md`、实施计划、代码或测试的 Minor，不问用户，直接修。 |
| 修复方式照原文 | 修复方式照 superpowers 原文的修复 pass（一次 pass，能测的修复走 TDD，不派二次复审）；`coding-workflow` 不重述这些细节。 |
| skill-judge 反馈后交用户确认 | skill-judge 子代理返回问题清单后不自动修改：把问题清单交用户，用户按编号选要修哪些（可只修其中一部分，或全部不修）；当前会话只修用户选中的问题。 |
| skill-judge 阶段完成判据 | 用户选中的问题都修完，且复审判定没有待定的新引入问题；用户没选的问题不要求修、不卡完成。用户全不选时不用修复，阶段即完成。 |
| 复审的新引入问题 | 复审报出修复带出来的新问题，同样交用户确认再修（仍可只选一部分或不修）；修完再复审，直到复审不再有新引入的问题，或用户选择都不修。 |
| 落点 | 改 `plugin/skills/coding-workflow/SKILL.md`（开发阶段的 Minor 修复规则）与 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`（skill-judge 阶段规则、复审与结束条件）。 |
| 版本号 | 本次修改 `plugin/` 下的技能文件，按仓库规则把版本号最后一位抬高（`1.46.29` → `1.46.30`），`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处保持一致。 |
| skill-judge | 改动落在技能包（`coding-workflow` 的 `SKILL.md` 与 `references/skill-judge-dispatch.md`），触发 skill-judge 规则；进行。 |
| 测评 | 不进行。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| superpowers 第三方技能原文 | 不改 `superpowers:executing-plans`、`superpowers:subagent-driven-development` 原文；只在 `coding-workflow` 写覆盖它的规则。 |
| 其它技能与文件 | 不改 `coding-workflow` 以外的技能、`checks/`、`evals/`、`GLOSSARY.md`。 |
| coding-workflow 的其它规则 | 不改 Minor 修复与 skill-judge 反馈确认以外的流程规则；`references/` 下其它文件不动。 |
| 测评 | 不进行：不设测评阶段，不做测试设计、落成与跑测。 |
| 推送到远端 | 只做本地提交，不推送；是否推送由用户决定。 |
| 其它工作的未提交改动 | 工作区中不属于本需求的未提交改动（如 `.scratch/test-design-redesign/`）不纳入各阶段提交。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 任务评审或最终评审报出 Minor | 开发阶段执行实施计划时，`superpowers:executing-plans` / `superpowers:subagent-driven-development` 的任务评审与最终评审报出 Minor 等级发现，进入默认修复。 |
| 修 Minor 需要改上游文档 | 停下问用户是否处理，用户可只处理其中一部分。 |
| skill-judge 子代理返回问题清单 | 把问题清单交用户，用户按编号选要修哪些。 |
| 复审报出修复带出来的新问题 | 同样交用户确认再修。 |

## 核心流程

```mermaid
flowchart TD
  评审["任务评审或最终评审报出 Minor"] --> 判断{"修它需要改上游文档？"}
  判断 -->|"否：改当前实施子阶段设计文档、实施计划、代码或测试"| 直接修["直接修掉"]
  判断 -->|"是：要改需求文档、非功能需求文档，或要改已冻结的架构设计、高层设计"| 停下问["停下问用户是否处理"]
  停下问 --> 用户选["用户逐个选，可只处理其中一部分"]
  用户选 -->|"选中"| 处理["处理选中的 Minor"]
  用户选 -->|"没选"| 记延后["照原文记 deferred，列入收尾的「Deferred minors」"]
  反馈["skill-judge 子代理返回问题清单"] --> 交用户["把问题清单交用户"]
  交用户 --> 用户挑选["用户按编号选要修的，可只修一部分或全不修"]
  用户挑选 -->|"选中"| 修复["只修选中的问题"]
  用户挑选 -->|"全不选"| 完成1["不用修复，阶段即完成"]
  修复 --> 复审["同一子代理复审"]
  复审 -->|"没有待定的新引入问题"| 完成["阶段完成"]
  复审 -->|"报出新引入的问题"| 再问["同样交用户确认再修"]
  再问 -->|"选中"| 修复
  再问 -->|"都不选"| 完成
```

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 本需求没有输入 | 只修改技能文档中的规则文本，没有运行时输入。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| `plugin/skills/coding-workflow/SKILL.md` | 开发阶段加「执行实施计划时评审报出的 Minor 默认全部修复；修它要改上游文档时停下问用户」规则；不改其它流程。 |
| `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` | 改「问题范围」（不交用户挑 → 交用户挑）、「复审」与「结束条件」：反馈后交用户确认，只修选中的，完成判据改为「选中的都修完且复审判定没有待定的新引入问题」。 |
| 版本号文件 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号由 `1.46.29` 改为 `1.46.30`。 |
| skill-judge | 改动落在技能包（`coding-workflow` 的 `SKILL.md` 与 `references/skill-judge-dispatch.md`），触发 skill-judge 规则；进行。 |
| 测评 | 不进行。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 评审报出 Minor，修它不改上游文档 | 直接修掉（修复方式照 superpowers 原文的修复 pass）。 |
| 评审报出 Minor，修它要改上游文档 | 停下问用户；用户选中的处理，没选的照原文记 `minor (deferred)` 并列入收尾的「Deferred minors」清单。 |
| skill-judge 返回问题清单 | 交用户按编号选；只修选中的；修完交同一子代理复审；选中的都修完且复审判定没有待定的新引入问题，阶段完成。 |
| 用户全不选 skill-judge 的问题 | 不用修复，阶段完成。 |
| 复审报出新引入的问题 | 同样交用户确认再修，直到没有新引入的问题或用户选择都不修。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 修 Minor 需要改上游文档却直接改（退回 `needs-info`、解冻 `draft` 或同步修订高层） | 不符合；必须先停下问用户。 |
| Minor 一律照原文 deferred、不修 | 不符合；除涉及上游文档且用户不处理的之外，默认全部修掉。 |
| skill-judge 返回反馈后当前会话自动修改 | 不符合；必须先交用户确认。 |
| 用户选了只修一部分，仍去修没选的 | 不符合。 |
| 用户全不选时仍要求修复或卡阶段完成 | 不符合；阶段即完成。 |
| 复审报新引入问题不交用户直接修 | 不符合；同样交用户确认。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| Minor 默认修复规则 | `coding-workflow/SKILL.md` 写明开发阶段评审报出的 Minor 默认全部修掉；修它要改上游文档（需求文档、非功能需求文档要重新确认；已冻结的架构设计、高层设计 ① 档或 ② 档）时停下问用户、用户可只处理其中一部分；其余直接修；用户不处理的记 deferred 列收尾清单。 |
| skill-judge 反馈确认规则 | `coding-workflow/references/skill-judge-dispatch.md` 写明 skill-judge 返回问题清单后交用户按编号选要修的（可只修一部分或全不修）、只修选中的；阶段完成判据改为「用户选中的都修完，且复审判定没有待定的新引入问题」；复审报出的新引入问题同样交用户确认。 |
| 边界守住 | 只改 `coding-workflow/SKILL.md`、`references/skill-judge-dispatch.md` 与两个版本号文件；其它技能、文件无 diff。 |
| 版本号 | `plugin.json` 与 `marketplace.json` 两处版本号均为 `1.46.30`。 |
| skill-judge | skill-judge 阶段按新规则完成（用户选中的问题都修完，同一子代理复审判定没有待定的新引入问题）。 |
| 校验 | `bash checks/verify.sh` 通过；既有且与本需求无关的失败如实报告并经用户确认。 |
