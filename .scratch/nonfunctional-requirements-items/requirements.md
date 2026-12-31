# 需求：非功能约束清单扩展（数据存储、线程安全性、降级与兼容）

## Status

ready

## 范围内

| 项 | 内容 |
|:---|:---|
| 新增「数据存储」类（第 2 类） | `references/checklist.md` 新增 `## 2. 数据存储` 类 4 条（编号 3–6）：原第 2 条「单表多少行？数据保留多久？」、原第 4 条「数据增长速率：每天、每月增长多少？」移入（文字不变）；新增第 5 条（表字段长度上限与字段类型选取）、第 6 条（索引选取），措辞照 `issues/03-field-length-item.md` 与 `issues/04-index-selection-item.md`。 |
| 数据规模类缩为 2 条 | 「数据规模」类保留原第 1 条「每秒多少请求？峰值多少？」与原第 3 条「响应体多大？单次上传、下载多大？」，编号 1–2。 |
| 新增「线程安全性」类（第 5 类，条 14–17） | 内容沿用 `.scratch/nonfunctional-thread-safety/` 地图的 7 张决议票：4 条条目原文、模板「线程安全性」栏的说明与示例行、筛选依据补「有无多线程」；类序号、条号与计数按本次重排。 |
| 失败与重试类加 2 条（编号 25–26） | 第 25 条降级处理、第 26 条兼容处理，措辞照 `issues/05-degrade-and-compat-items.md`。 |
| 清单重排为 7 类 26 条 | 类别顺序与条号照 `issues/06-placement-and-renumbering.md`：数据规模 1–2、数据存储 3–6、性能上限 7–10、并发与超时 11–13、线程安全性 14–17、资源边界 18–20、失败与重试 21–26。 |
| 模板同步 | `references/nonfunctional-requirements-template.md`：新增「数据存储」栏（数据规模之后）与「线程安全性」栏（并发与超时之后）；数据规模栏说明与示例行改写；计数改七个内容栏目、八个栏目标题；「整份不适用」维度表与代码块维度表加「有无多线程」；结论句改七类。 |
| `SKILL.md` 同步 | `SKILL.md` 的 `description` 类别列举改七类；「筛选」一步的筛选依据在「有无外部调用」之后加「有无多线程」。 |
| 版本号 | 本次修改 `plugin/` 下技能内容，按仓库规则把版本号最后一位抬高（`1.46.23` → `1.46.24`），`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 评测同步 | 不改 `evals/nonfunctional-requirements/` 的用例与测试设计文档（用例里写死旧计数）；不建测评阶段、不跑测。 |
| 「数据库表大小」单独条目 | 指表行数，原「单表多少行？数据保留多久？」已覆盖，不重复加。 |
| 其它存储条目 | 数据存储类不再加索引、主键以外的存储相关条目。 |
| 其它文件 | `README.md`（一句话、无计数）不改；`coding-workflow`、`detailed-design/references/criteria.md` 等其它技能文件不改；`GLOSSARY.md` 不改。 |
| 其它工作的未提交改动 | 工作区原有的 `.scratch/test-case-design-json-sources/` 与 `.scratch/test-design-redesign/` 改动不属于本需求，各阶段提交不纳入。 |
| 推送到远端 | 只做本地提交，不推送。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 用 `nonfunctional-requirements` 清单核对涉及数据库或并发的需求时 | 清单缺「数据存储」类（字段长度与字段类型、索引）与「线程安全性」类，降级与兼容没有默认规则；需要补齐并重排。 |
| 维护 `nonfunctional-requirements` 模板与 `SKILL.md` 说明时 | 类别数、栏目数、description 与筛选依据按新类别同步。 |

## 核心流程

```mermaid
flowchart TD
  开始["改动 nonfunctional-requirements 技能包"] --> 清单["references/checklist.md 重排为 7 类 26 条（新增数据存储类 4 条、线程安全性类 4 条、失败与重试类加 2 条）"]
  清单 --> 模板["references/nonfunctional-requirements-template.md 新增数据存储、线程安全性两栏，改数据规模栏、计数与维度表"]
  模板 --> SKILL["SKILL.md 的 description 列七类、筛选依据加有无多线程"]
  SKILL --> 版本["plugin.json 与 marketplace.json 版本号 1.46.23 → 1.46.24"]
  版本 --> 检查{"checks/verify.sh 是否通过？"}
  检查 -->|"是"| 正常["清单、模板、SKILL.md 与版本号同步完成，两处版本号一致"]
  检查 -->|"否"| 异常["停下修复后重新检查"]
```

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 本需求没有运行时输入 | 只改技能包文本与版本号，没有运行时输入。 |
| 被改文件范围 | 只改 `plugin/skills/nonfunctional-requirements/` 的 `SKILL.md`、`references/checklist.md`、`references/nonfunctional-requirements-template.md`，加 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处版本号。 |
| 类别与条号 | 7 类 26 条，类别顺序与条号照 `issues/06-placement-and-renumbering.md` 定稿；既有条目的原文不改，只顺延编号。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| `plugin/skills/nonfunctional-requirements/references/checklist.md` | 重排为 7 类 26 条：新增 `## 2. 数据存储` 类（3「单表多少行？数据保留多久？」、4「数据增长速率：每天、每月增长多少？」、5「表字段的长度上限是多少？主持方按字段实际存放内容的极限情况算出最大长度（不是预估），交用户确认后选能装下的字段类型与长度；提示：存序列化内容（如 Erlang term 转 binary、JSON）时，按元素个数上限 × 单个元素编码后的最大字节数 + 编码开销计算。」、6「索引怎么选：哪些字段建索引、建什么类型？按实际查询（过滤、连接、排序）列出每个索引的列、列顺序与类型；提示：主键必须有；没有对应查询的字段不建索引；索引列的类型与长度按字段长度上限选。」）；`## 1. 数据规模` 只留 1、2 两条；新增 `## 5. 线程安全性` 类 4 条（14–17，原文照 `.scratch/nonfunctional-thread-safety/issues/05-thread-safety-checklist-items.md`）；`## 7. 失败与重试` 原 4 条为 21–24（原文不变），加 25「哪些失败允许降级处理？默认禁止降级，出错必须直接报错；例外只有需求明确要求并写明触发条件、降级后的行为与可接受后果的。没有例外必须答「没有」。」与 26「哪些旧格式、旧版本必须兼容？默认禁止兼容处理，遇到不兼容必须直接报错；例外只有数据或接口迁移的过渡期，并写明结束时间。没有例外必须答「没有」。」；性能上限 7–10、并发与超时 11–13、资源边界 18–20 原文不变只顺延编号。 |
| `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md` | 7 个内容栏目加 Status（八个栏目标题），顺序：数据规模、数据存储、性能上限、并发与超时、线程安全性、资源边界、失败与重试；数据规模栏说明改「这一栏写请求量，以及响应体大小、单次上传下载大小的约束。」，示例行换成 `\| 导出接口响应体 \| 响应体必须不超过 10 MB；单次上传必须不超过 5 MB，单次下载必须不超过 50 MB。 \|`；新增数据存储栏（说明「这一栏写单表行数、数据保留时长、数据增长速率，以及表字段长度上限与字段类型选取、索引选取的约束。」，示例行用订单快照字段 200 × 1024 + 64 = 204864 字节选 MEDIUMBLOB 那条）；新增线程安全性栏（说明与示例行照 `.scratch/nonfunctional-thread-safety/issues/06-template-and-text-sync.md`）；第 3 行改七个内容栏目、八个栏目标题与顺序不动，第 57 行改七个内容栏目并在维度列举与代码块维度表「有无外部调用」之后加「有无多线程」（`\| 有无多线程 \| 不适用 \| <事实> \|`），第 75 行结论句列七类。 |
| `plugin/skills/nonfunctional-requirements/SKILL.md` | `description` 改「当需求需要检查数据规模、数据存储、性能上限、并发与超时、线程安全性、资源边界、失败与重试这些非功能约束是否定清时使用。」；「筛选」一步的筛选依据改为「程序形态（服务端、CLI、批处理）、有无数据库、有无外部调用、有无多线程、部署环境」；其余不动。 |
| 版本号文件 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `version` 同步由 `1.46.23` 改为 `1.46.24`。 |
| skill-judge | 改动落在技能包（`plugin/skills/nonfunctional-requirements/`），触发 skill-judge 规则。 |
| skill-judge | 进行 |
| 测评 | 不进行 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 清单改完 | `references/checklist.md` 为 7 类 26 条，类别顺序、条号与条目文字与 `issues/06-placement-and-renumbering.md` 定稿一致；第 5、6、25、26 条措辞与 `issues/03`、`04`、`05` 定稿一致。 |
| 模板改完 | 模板为 7 个内容栏目加 Status；「数据存储」「线程安全性」两栏存在且位置正确；计数为七个内容栏目、八个栏目标题；维度表有「有无多线程」；结论句列七类。 |
| `SKILL.md` 改完 | `description` 列七类；筛选依据含「有无多线程」；`README.md` 未改。 |
| 版本号 | 两处版本号均为 `1.46.24`。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 类别、条号或条目文字与定稿不一致 | 不符合验收；按 `issues/03`–`06` 的定稿改回。 |
| 改了范围外文件（`evals/`、其它技能、`README.md`、`GLOSSARY.md`） | 超出改动边界；撤回。 |
| `bash checks/verify.sh` 失败 | 停下修复后重新检查。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 清单 | `references/checklist.md` 有 7 个 `## ` 类标题与 1–26 连续条号，第 5、6、25、26 条与 `issues/03`–`05` 定稿逐字一致，14–17 条与旧地图决议逐字一致。 |
| 模板 | 7 个内容栏目加 Status（八个栏目标题）；计数、维度表、结论句已改；数据存储栏与线程安全性栏的说明与示例行齐全。 |
| `SKILL.md` | `description` 列七类，筛选依据含「有无多线程」。 |
| 版本与仓库检查 | 两处版本号均为 `1.46.24` 且一致；`bash checks/verify.sh` 全部通过；改动只涉及上述 3 个技能文件与 2 个版本号文件。 |
| 审查与测评按选择完成 | `skill-judge` 按「进行」走完 skill-judge 阶段；`测评` 按「不进行」不设测评阶段、未执行。 |
