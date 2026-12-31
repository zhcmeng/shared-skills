# 需求：删除三个设计技能中重复的语言判据描述

## Status

ready

## 范围内

| 项 | 内容 |
|:---|:---|
| 删除设计技能分界句中的语言判据描述 | 从 `architecture-design`、`high-level-design`、`detailed-design` 三个设计技能 `SKILL.md` 的「与其它技能的分界」段删去语言判据这一分句（「语言判据归当前已选定的编码规范类技能（无已选定的编码规范类技能时不指定外部语言判据来源），用到条目时引用写 `<技能名> <条目名或小节名>`；」）。<br>语言判据来源、无来源口径与引用格式只在主流程 `coding-workflow` 通用规则第 5 条与 `detailed-design/references/criteria.md` 第 7 行保留，设计技能不重复。 |
| 删除 architecture-design description 中的语言判据表述 | `architecture-design/SKILL.md` 的 description 删去「，不负责语言判据（归已选定的编码规范类技能）」。 |
| 保留判据总则的语言判据定义 | `detailed-design/references/criteria.md` 第 7 行原样保留：判据 5、6、15 正文使用「语言判据」，总则给出这个词的定义、无来源时的豁免与引用格式；它不是对主流程候选 skill 建议的重复。 |
| 其余内容不动 | `coding-workflow/SKILL.md`（含第 5 节补充技能清单、通用规则第 5 条、架构设计第 8 条、开发第 1 条与第 9 条等）、`GLOSSARY.md`、`language-idioms/SKILL.md`、三个设计技能的判据与模板（除上述 SKILL.md 改动）均不改。 |
| 版本号 | 本次修改 `plugin/` 下原有技能内容，按仓库规则把版本号最后一位抬高（`1.46.21` → `1.46.22`），`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处保持一致。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 主流程语言判据规则 | 不改 `coding-workflow/SKILL.md` 第 5 节补充技能清单、通用规则第 5 条「语言判据依据」及各处对其的引用。 |
| `detailed-design` 判据总则第 7 行与判据 5、6、15 正文 | 不改；判据 5、6、15 的合格标准与引用格式保持原样。 |
| 术语表 | 不改 `GLOSSARY.md` 的「补充技能清单」「编码规范类技能」「语言判据」词条。 |
| `language-idioms` 技能 | 不改 `language-idioms/SKILL.md`（含其第 24 行自述用途的句子）与 `references/`。 |
| 架构、高层设计的判据与模板 | 不改 `architecture-design`、`high-level-design` 的判据文件与模板文件。 |
| 删除后的替代条款 | 不新增指路句、不新增引用主流程的句子，只做删除。 |
| 测评 | 不进行：不设测评阶段，不做测试设计、更新、落成与跑测，记入范围外。 |
| 既有测评与落成配置 | 不改 `evals/` 下任何文件，不更新既有测评方案。 |
| 其它工作的未提交改动 | 工作区原有的 `.scratch/test-case-design-json-sources/` 与 `.scratch/test-design-redesign/` 改动不属于本需求，各阶段提交时不纳入。 |
| 推送到远端 | 只做本地提交，不推送。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 维护设计技能文本时 | 主流程 `coding-workflow` 已统一规定补充技能清单（含编码规范类技能作语言判据来源），发现三个设计技能 `SKILL.md` 的 description 与「与其它技能的分界」段仍重复描述语言判据，触发这次清理。 |
| 详细设计判据需要语言判据定义时 | 判据 5、6、15 使用「语言判据」一词，定义由 `detailed-design/references/criteria.md` 第 7 行给出。 |

## 核心流程

```mermaid
flowchart TD
  读设计技能["读三个设计技能 SKILL.md（description 与与其它技能的分界段）"] --> 有描述{"是否含语言判据描述？"}
  有描述 -->|"是"| 删除["删去分界段语言判据分句与 description 中不负责语言判据一项"]
  有描述 -->|"否"| 保持["保持原样"]
  删除 --> 检查["核对分界段其余项完整、判据总则第 7 行未动"]
  检查 --> 正常["三个设计技能不再含语言判据描述"]
```

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 被删的句子范围 | 三个设计技能分界段中「语言判据归……；」这一分句（到分号为止，含括注与引用格式）；`architecture-design` description 中「，不负责语言判据（归已选定的编码规范类技能）」这一段。不删分界段其它分句，不删其它文件内容。 |
| 保留的句子 | `detailed-design/references/criteria.md` 第 7 行整段；`coding-workflow` 等主流程文件中的语言判据规则。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| `plugin/skills/architecture-design/SKILL.md` | description 删除「，不负责语言判据（归已选定的编码规范类技能）」（第 3 行）；「与其它技能的分界」段（第 42 行）删除「语言判据归当前已选定的编码规范类技能（无已选定的编码规范类技能时不指定外部语言判据来源），用到条目时引用写 `<技能名> <条目名或小节名>`；」；其余不动。 |
| `plugin/skills/high-level-design/SKILL.md` | 「与其它技能的分界」段（第 42 行）删除同一分句；其余不动。 |
| `plugin/skills/detailed-design/SKILL.md` | 「与其它技能的分界」段（第 60 行）删除同一分句；其余不动。 |
| `plugin/skills/detailed-design/references/criteria.md` | 不改，第 7 行与 15 条判据原样保留。 |
| 版本号文件 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `version` 同步由 `1.46.21` 改为 `1.46.22`。 |
| skill-judge | 改动落在技能包（`architecture-design`、`high-level-design`、`detailed-design`），触发 skill-judge 规则。 |
| skill-judge | 进行 |
| 测评 | 不进行 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 三个设计技能 SKILL.md 改后 | 分界段保留其它分界项并语法通顺，不再含语言判据分句；`architecture-design` description 不再含「语言判据」；三份 SKILL.md 中「语言判据」字样为 0。 |
| 详细设计判据文件 | `detailed-design/references/criteria.md` 第 7 行原样保留，判据 5、6、15 正文与 15 条判据计数不变。 |
| 主流程与术语表 | `coding-workflow` 语言判据规则、`GLOSSARY.md` 词条、`language-idioms` 技能均未改动。 |
| 版本号 | `plugin.json` 与 `marketplace.json` 两处版本号均为 `1.46.22`。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 删除分句后分界句语法不通或误删其它分界项 | 不符合验收；须保证删后句子通顺、其它项保留。 |
| 改动波及 `criteria.md` 第 7 行或主流程文件 | 超出改动边界，回到需求环节确认；本次不做。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 三份设计技能 SKILL.md 删除到位 | `grep -n 语言判据` 在 `architecture-design/SKILL.md`、`high-level-design/SKILL.md`、`detailed-design/SKILL.md` 无命中；`architecture-design` description 无「语言判据」；分界段其它分句完整。 |
| 保留项未变 | `detailed-design/references/criteria.md` 第 7 行与改前一致、判据 15 条计数不变；`coding-workflow/SKILL.md`、`GLOSSARY.md`、`language-idioms/SKILL.md` 无 diff。 |
| 版本与仓库检查 | 两处版本号 `1.46.22` 一致；`bash checks/verify.sh` 全部通过；交付改动只涉及 3 个 SKILL.md 与 2 个版本号文件。 |
| 审查与测评按选择完成 | 按用户确认的 `skill-judge` 与 `测评` 值走完对应阶段；未选进行的项目记入范围外且未执行。 |
