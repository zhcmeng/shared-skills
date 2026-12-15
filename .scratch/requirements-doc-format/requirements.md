# 需求：需求、非功能性需求文档的格式优化

## Status

ready

## 范围内

| 项 | 内容 |
|:---|:---|
| 产出文档 | 本需求优化 `coding-workflow` 需求环节产出的 `requirements.md` 与 `nonfunctional-requirements.md` 的格式与栏目标题，让模型和用户都好读。 |
| requirements.md 表格形态 | `requirements.md` 由八栏改为九栏（改名、新增见「改动项与改动边界」栏）；`Status` 仍是纯文本，其余八栏各以一张表格给出。 |
| nonfunctional-requirements.md 表格形态 | `nonfunctional-requirements.md` 的六个栏目不变，`Status` 仍是纯文本，五个内容栏目各以一张表给出（列为项、约束）；某栏没有适用约束时，该栏改用三列表格（列为项、判断、依据），「判断」列写「不适用」，「依据」列写理由；整份不适用时正文写「本需求不涉及非功能约束」，依据用三列表格（列为维度、判断、依据），「判断」列写「不适用」，「依据」列写事实。 |
| requirements.md 栏目标题 | 「输入边界」改名「输入与取值范围」，只写输入（来源、形态、取值范围）；新增「改动项与改动边界」一栏，写改动对象与边界约束；「验收口径」改名「怎么算做完」；其余栏目标题不变：Status、范围内、范围外、触发条件、正常结果、异常结果。 |
| nonfunctional-requirements.md 栏目标题 | 六个标题过完没有要改的，保持不变。 |
| 需求模板 | 改写 `plugin/skills/requirements-doc/references/requirements-template.md`：栏目改为调整后的九栏，开头加总则，每栏给表头列名与示例行；写法参照 `architecture-design-template.md`、`high-level-design-template.md`。 |
| 非功能模板 | 改写 `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`：五个内容栏目给表头列名与示例行；补某栏无适用约束、整份不适用两种写法的说明。 |
| 技能整理规则 | 同步更新 `plugin/skills/requirements-doc/SKILL.md`、`plugin/skills/nonfunctional-requirements/SKILL.md` 的整理规则与栏目名引用；`plugin/skills/coding-workflow/SKILL.md` 里引用模板、核对维度与不适用写法的地方，被表格化与改名牵动的同步更新；README 提到旧栏目名的一并更新。 |
| 版本号 | 交付前插件版本号两处一致抬起：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 评测同步 | 不改 `evals/requirements-doc/`、`evals/nonfunctional-requirements/` 的用例、夹具与测试设计文档；评测同步（含新的栏目标题）另开一个独立的测评阶段处理。 |
| 栏目结构 | 除本需求列出的标题调整（改名、新增一栏）外，不改两份文档的栏目结构：`requirements.md` 由八栏变为九栏，`nonfunctional-requirements.md` 六个栏目不变。 |
| 内容规则 | 不改「只写需求里已经写出的内容」「必须 / 禁止 + 数字或口径」等内容规则，只改格式、模板写法与栏目标题。 |
| 其它文档 | 不改其它技能产出的文档形态与模板。 |
| 流程步骤 | 不改 `coding-workflow` 的流程步骤与产物位置；其文字只在被表格化与改名牵动时同步。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 用户对现有格式不满意 | 用户认为 `coding-workflow` 产出的 `requirements.md` 与 `nonfunctional-requirements.md` 难以阅读；要求优化格式，并注意产出的文档模型和用户都会读。 |
| 用户对栏目标题不满意 | 用户读需求文档时觉得「输入边界」等标题费解，要求标题与内容匹配、改得直白：改动类内容不应放在叫「输入边界」的栏里。 |
| 用户确认新形态 | 用户看过按表格化改写的现有文档示例（`high-level-design-doc-format/requirements.md` 改写；`verify-speedup/nonfunctional-requirements.md` 改写与其整份不适用版）后确认形态可行。 |
| 2026-12-15 补充 | 本轮先不动评测，新增一个阶段专门处理评测。 |

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 输入 | 本需求没有系统输入；需求依据用户确认的表格形态示例与 wayfinder 答问。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| 改造对象 | 两份需求模板与两个技能的 `SKILL.md` 整理规则；`coding-workflow/SKILL.md` 若被牵动；插件版本号两处。 |
| requirements.md 栏目标题 | 由 Status、范围内、范围外、触发条件、输入与取值范围、改动项与改动边界、正常结果、异常结果、怎么算做完九栏组成，顺序如此；新增的「改动项与改动边界」放在「输入与取值范围」之后、「正常结果」之前。 |
| requirements.md 表格形态 | 除 `Status` 外八栏各一张表：范围内、范围外列为项、内容；触发条件列为情形、说明；输入与取值范围列为项、边界；改动项与改动边界列为项、边界；正常结果、异常结果列为情形、结果；怎么算做完列为项、验收条件。 |
| nonfunctional-requirements.md 表格形态 | 五个内容栏目各一张表，列为项、约束；「项」写被约束的对象，「约束」写「必须 / 禁止 + 数字或口径」的句子。某栏没有适用约束时，该栏改用三列表格（列为项、判断、依据），「判断」列写「不适用」，「依据」列写理由。 |
| 整份不适用的结论文档 | 正文写「本需求不涉及非功能约束」，依据用三列表格（列为维度、判断、依据）逐行写程序形态、有无数据库、有无外部调用、部署环境，「判断」列写「不适用」，「依据」列写事实；结论句放在表后。 |
| 模板写法 | 模板开头加总则（各内容栏目以表格给出、示例行是占位、栏目标题与顺序按调整后的不动），每栏给表头与示例行。 |
| 示例 | 需求示例 `.tmp/requirements-doc-format/sample-requirements.md`；非功能示例 `.tmp/requirements-doc-format/sample-nonfunctional-requirements.md` 与 `sample-nonfunctional-requirements-na.md`，均为临时文件。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 技能被调用时 | `requirements.md` 除 `Status` 外八栏以表格给出，栏目标题为新标题；`nonfunctional-requirements.md` 五栏以「项、约束」两列表给出，某栏没有适用约束时该栏改用「项、判断、依据」三列表给出；整份不适用时按「维度、判断、依据」三列表写结论文档。 |
| 模板与技能说明 | 两份模板、两个技能的 `SKILL.md`、`coding-workflow/SKILL.md` 对栏目标题与表格形态的要求一致。 |
| 交付 | `checks/verify.sh` 全量通过；插件版本号两处一致抬起。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 模板与技能说明不一致 | 逐条对照修正，不留下互相矛盾的两处。 |
| 检查不通过 | 修到通过再交付。 |
| 版本号两处不一致 | 以检查模块的报错为准，抬到一致。 |
| 旧评测与表格化模板不一致 | 本轮不改评测，由独立的测评阶段同步，不作为本轮失败。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 需求模板 | 九栏栏目按调整后的标题与表头给出，含新增的「改动项与改动边界」；除 `Status` 外每栏有表头与示例行。 |
| 非功能模板 | 五个内容栏目的表头与示例行齐全；补齐某栏无适用约束与整份不适用两种写法的说明。 |
| 技能整理规则 | 两个技能的 `SKILL.md` 与 `coding-workflow/SKILL.md` 中的栏目名、核对维度与表格形态描述一致；nonfunctional 六个标题未动。 |
| 检查与版本号 | `checks/verify.sh` 全量通过；插件版本号两处一致抬起。 |
| 评测 | 本轮未改 `evals/requirements-doc/`、`evals/nonfunctional-requirements/`；评测同步留给独立的测评阶段。 |
