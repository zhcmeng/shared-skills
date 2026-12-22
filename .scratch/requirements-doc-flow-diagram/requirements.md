# 需求：requirements-doc 模板加入核心流程栏目与表格内容分行

## Status

ready

## 范围内

| 项 | 内容 |
|:---|:---|
| 新增「核心流程」栏目 | `references/requirements-template.md` 增加第十个栏目「核心流程」，位置在「触发条件」之后、「输入与取值范围」之前；栏目骨架含栏目名、该栏写什么、mermaid flowchart 示例。 |
| 核心流程图的画法 | 图只描述需求：画什么情形触发、按什么条件分叉、各自得到什么正常或异常结果；节点用需求方看得懂的业务语言；不出现模块、组件、接口、数据表、调用顺序、状态机这类实现概念。图做总览，表格做逐条细节；图上节点名与表格「情形」「项」一致。用 mermaid flowchart 代码块。有流程就画图（单一路径画单线图）；没有流程时该栏写「本需求没有流程」。除「核心流程」栏外，其他栏目不配图。 |
| 核心流程示例 | 模板示例沿用现行报表导出示例，在「核心流程」栏补一张 mermaid flowchart：触发（用户在报表页选好日期范围与门店后点「导出」）→ 判断（日期范围是否超过 90 天）→ 正常结果（浏览器下载到四列 Excel 文件）/ 异常结果（提示「一次最多导出 90 天」并且不生成文件）。 |
| 表格内容分行 | 模板说明增加规则：同一个「项」「情形」有多条要点时，每条要点各占一行表格行，第一列每行写同一个项名；一条要点内部需要分段或分点时用 `<br>` 换行；要点内可用行内 Markdown（加粗、行内代码、链接）。模板的示例表格按此格式改写，至少给出一处同一项多行、格内带 `<br>` 换行的示范。 |
| SKILL.md 同步改动 | 「怎么用」的规则同步：「除 Status 外，每栏按模板给的表头以表格给出」改为「核心流程栏用 mermaid 流程图，其余栏目按模板给的表头以表格给出」。 |
| 修复旧问题 1：description 补反向边界 | `SKILL.md` 的 description 补反向边界：不整理非功能约束，非功能约束归 `nonfunctional-requirements`。 |
| 修复旧问题 2：正文不写死栏目数量 | `SKILL.md` 第 8 行「九个栏目」与第 14 行「按它的九个栏目」两处不写死数字，改成按模板的栏目说（例如「按模板的栏目整理」）。 |
| 修复旧问题 3：删重复的模板路径 | 删掉 `SKILL.md`「模板路径」一节（第 24–26 行），模板路径只在「怎么用」里出现一次。 |
| 版本号 | 交付前按仓库约定把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 其他模板与技能 | 不改 `nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`coding-workflow` 等技能的模板与正文；其他模板的表格格式不按新格式改。 |
| 设计文档已有的图 | 不改 `architecture-design` 的交互方上下文图、依赖方向图与 `high-level-design` 的数据流时序图。 |
| 已有需求文档 | 不回溯改写 `.scratch/` 下已有的 `requirements.md`。 |
| 测评 | 不做测评，不建测评阶段，不改 `evals/`，不跑测评。 |
| 仓库校验脚本 | 不改 `checks/` 下的校验脚本。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 用 `requirements-doc` 模板整理 `requirements.md` | 宿主按十个栏目整理；「核心流程」栏画从触发到正常/异常结果的 mermaid 流程图；表格的要点按每条占一行、`<br>` 换行写。 |

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 输入 | 本需求没有输入。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| 技能类需求判断 | 本需求是技能类需求：修改已有技能 `plugin/skills/requirements-doc/`（改 `SKILL.md` 与 `references/requirements-template.md`）。已按 `shared-skills:skill-judge` 判据核对现状并出问题清单 3 条（中 2 条、低 1 条），3 条都选入范围内。 |
| `plugin/skills/requirements-doc/references/requirements-template.md` | 按范围内各项改：新增「核心流程」栏目与示例、表格分行与 `<br>` 换行规则与示例改写；其余栏目的标题与顺序不动。 |
| `plugin/skills/requirements-doc/SKILL.md` | 按范围内各项改：栏目数表述、核心流程用图的规则、description 反向边界、删「模板路径」一节；其余正文不动。 |
| 不改的文件 | 其他技能、`evals/`、`checks/`、已有 `.scratch/` 文档都不改。 |
| 版本号 | 交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 写 `requirements.md` 的核心流程 | 文档有「核心流程」栏目，位于「触发条件」之后、「输入与取值范围」之前；图是 mermaid flowchart，只画需求视角的触发、分支、正常/异常结果，节点名与表格「情形」「项」一致，不出现实现概念；单一路径也画；没有流程时该栏写「本需求没有流程」；其他栏目不配图。 |
| 写 `requirements.md` 的表格 | 同一个「项」「情形」有多条要点时，每条要点占一行表格行，第一列写同一个项名；一条要点内需要分段或分点时用 `<br>` 换行；要点内可用行内 Markdown；不再把多条要点挤在一格的一段里。 |
| 读 `requirements-doc` 的 `SKILL.md` | description 写了反向边界（不整理非功能约束）；正文不写死栏目数量，按模板的栏目说；核心流程栏用图、其余栏目按表头用表格；模板路径只出现一次。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 无 | 本需求不涉及异常情形。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 模板与技能改动 | `requirements-template.md` 有十个栏目，新增的「核心流程」栏含 mermaid flowchart 示例，表格分行与 `<br>` 换行规则与示例到位；`SKILL.md` 的四组改动到位，模板路径只出现一次。 |
| 仓库校验 | `bash checks/verify.sh` 通过。 |
| 交付前复查 | 按 `shared-skills:skill-judge` 判据复查改动后的 `requirements-doc` 技能包：新引入的问题全部修掉；3 条旧问题确认不再成立。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号一致并已抬最后一位。 |
| 测评 | 本次不做测评，不建测评阶段。 |
