# 需求：criteria-checker 核对资料目录与移除复检

## Status

ready

2026-12-27 用户核对通过（含需求文档核对时收窄范围），状态改为 `ready`。

## 范围内

| 项 | 内容 |
|:---|:---|
| criteria-checker 输入参数第 4 项 | `plugin/agents/criteria-checker.md` 第 18 行「代码根目录（可选；给了才用 Read、Grep、Glob 查代码事实，没给不查）」改为「核对资料目录（可选；代码、skill 等，由调用方决定给哪些；给了才用 Read、Grep、Glob 查，没给不查）」。第 20 行「代码根目录未给，或给了但不存在、读不到时，按未给处理，不查代码」改为「核对资料目录未给，或给了但不存在、读不到时，按未给处理，不查」。 |
| dispatch 文档派单节 | `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 第 10 行「代码根目录可选，给了才查」改为：核对资料目录可选（代码、skill 等），按被审文档由主模型自行决定给哪些，给了才查。 |
| 移除复检 | 照 `superpowers:brainstorming` builder check 与主控制的交互方式：criteria-checker 只派一次；主模型对不符合项分拣（确属违反判据的按改法改，误报或越层不改并交代）后直接交用户批准，不再用 `SendMessage` 复检。 |
| 连带删改 | ① `criteria-checker.md` 删「复检」节（第 68–70 行）；② dispatch 文档删「复检」节与标题里的「复检」，「不符合项的分拣」节保留；③ `coding-workflow/SKILL.md` 第 165 行「按它做不符合项的分拣、复检与判据导出」改为「按它做不符合项的分拣与判据导出」，第 166 行「以 `判据核对通过` 为通过依据」的句子重写为：criteria-checker 派一次、不符合项分拣处理完后交用户批准，不再以 `判据核对通过` 为通过依据（字样保留为 criteria-checker 的返回格式）；④ 三个设计技能（architecture-design、high-level-design、detailed-design）「怎么用」第 34 行「不符合项的分拣、复检与判据导出」改为「不符合项的分拣与判据导出」。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致并抬最后一位（1.46.8 → 1.46.9）。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 新增规则 | 其他一律不加：不设「缺代码根目录」报缺行；不加「给了就要匹配核对」「对不上文字反馈」「通用核对规则加一条核对资料」等新规则、新返回格式；不加「对不上反馈处理」一节；`SendMessage` 随复检去掉。 |
| 测评 | 不进行（用户 2026-12-27 回答）：不设测评阶段，不做测试设计、落成与跑测；不改 `evals/` 下任何测试项 yaml、配置与测评方案。 |
| skill-judge | 不进行（用户 2026-12-27 回答）：不按 `shared-skills:skill-judge` 的判据核对现状、不出问题清单、不挑选旧问题，交付前不做复查。 |
| 票 01 范围之外的文字 | 三个设计技能「怎么用」与 `coding-workflow/SKILL.md` 里票 01 已定范围之外的其它内容不改。 |
| 判据文件 | 不改各层 `criteria.md` 与 `language-idioms` 判据文件。 |
| 工具与模型 | 不改 `criteria-checker` 的工具集（`tools: Read, Grep, Glob` 不变）与 `model` 参数。 |
| 第三方 skill | 不改第三方 `superpowers` 与 `mattpocock-skills` 技能；不重复、不覆盖、不修改其规则，自有技能只引用。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 技术检查派 criteria-checker 核对判据时 | `coding-workflow` 阶段 1、2 或开发阶段（有设计文档的档位）：主模型按被审文档决定给哪些核对资料目录（代码、skill 等）并随派单给出。 |
| criteria-checker 回不符合项后 | 主模型分拣（确属违反判据的按改法改，误报或越层不改并交代）后直接交用户批准；不复检。 |

## 核心流程

```mermaid
flowchart TD
  开始["技术检查派 criteria-checker 核对判据（主模型按需给核对资料目录）"] --> 结果{"criteria-checker 回什么"}
  结果 -->|"判据核对通过"| 批准["交用户批准"]
  结果 -->|"4 行块列不符合项"| 分拣["主模型分拣：确属违反判据的按改法改，误报或越层不改并交代"]
  分拣 --> 批准
  结果 -->|"缺必需路径或判据文件格式不支持核对"| 停止["只回一行并停止"]
```

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 需求来源 | `.scratch/criteria-checker-code-check/map.md` 与 2 张票（`issues/01-dispatch-code-root-rule.md`、`issues/02-agent-code-check-rules.md`）的 `## Answer` 为唯一来源。 |
| 现有文件 | 待改六个文件：`plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`；另抬两处版本号文件 `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`。 |
| criteria-checker 接收的路径 | 被审文档绝对路径、判据文件绝对路径（本层 `criteria.md`，有语言判据时一并给）、依据文档清单、核对资料目录（可选：代码、skill 等，由主控制决定给哪些）。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| 技能类需求判断 | 是技能类需求：改动落在 `plugin/skills/` 下技能包内影响模型使用的 `SKILL.md`、`references/`，以及插件 agent 文件 `plugin/agents/criteria-checker.md`。`skill-judge`：不进行（用户 2026-12-27 回答）——不读判据、不出问题清单、不做交付前复查。 |
| 测评 | 不进行（用户 2026-12-27 回答）：不设测评阶段，不建测评方案与测试项、不做落成与跑测。 |
| 改动文件范围 | 只改上列文件（六个正文文件 + 两处版本号），其余文件不动。 |
| 内容边界 | 只做「主控制给核对资料目录」与「移除复检」两件事，其他规则一律不加；不重复、不覆盖、不修改第三方 skill 的规则，只引用。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致并抬最后一位（1.46.8 → 1.46.9）。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 派单给了核对资料目录 | criteria-checker 按判据逐条核；全部符合只回一行 `判据核对通过`；有不符合项按 4 行块列出。 |
| 派单未给核对资料目录 | criteria-checker 不查核对资料，照旧按判据与文档、依据文档核对。 |
| 不符合项 | 主模型分拣（确属违反判据的按改法改，误报或越层不改并交代）后直接交用户批准，不复检。 |
| 判据文件形制 | 三份设计 `criteria.md` 走分支 B；`language-idioms/references/erlang.md` 走分支 A；形制之外回一行「判据文件格式不支持核对」。 |
| 仓库校验 | `bash checks/verify.sh` 通过；两处版本号一致。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 缺必需输入（被审文档、判据文件、依据文档） | criteria-checker 回一行 `缺路径：<缺少或读不到的路径>` 并停止。 |
| 判据文件形制不支持 | 回一行「判据文件格式不支持核对」并停下。 |
| 核对资料目录未给或读不到 | 按未给处理，不查（`criteria-checker.md` 第 20 行原文）。 |
| 检查中要求跳过检查或批准 | 按原文不能照做（`coding-workflow` 既有条款）。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 文件改动 | 六个文件按 2 张票 Answer 改好：`criteria-checker.md` 输入参数第 4 项改「核对资料目录」+ 删「复检」节；dispatch 文档派单节第 10 行改写 + 删「复检」节与标题里的复检；`coding-workflow/SKILL.md` 第 165、166 行按票改；三个设计技能第 34 行删「复检」。 |
| 未越界 | `evals/`、各层 `criteria.md`、`language-idioms` 判据文件、第三方插件缓存、其它未列文件均未改动；未加新的规则、返回格式或报缺行。 |
| 仓库校验 | `bash checks/verify.sh` 通过。 |
| 版本一致 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号一致（1.46.9）。 |
| 不做测评 | 未建测评阶段，未跑测、未改 `evals/`。 |
| 交付前复查 | 用户明确不进行 `skill-judge`，不做交付前复查。 |
