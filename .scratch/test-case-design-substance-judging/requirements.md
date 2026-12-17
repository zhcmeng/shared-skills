# 需求：test-case-design 的判据判实质规则与测评同步

## Status

ready

## 范围内

| 项 | 内容 |
|:---|:---|
| 判据写法规则 | `SKILL.md` 第 6 步加一段自检；`references/文档模板.md` 第四节「预期结果」栏加第四条写法规矩；同节「判据落在哪一层」栏补一句「回复里的措辞不是判据的落点」。规则用宽版：判据判被测技能要求的那件事有没有做到，按产物形态判；回复有没有复述不单列判据；只有技能本身要求的就是「向用户说明/报告」时，回复内容才算判据；析取写法必须有产物路径。 |
| 方案说明补一句 | `references/评测方案/skill-up/方案说明.md` 第 116 行旁补一句「判据也不要求被测回复里出现某句话」，指向主规则，不复制全文。 |
| 测评同步修改 | `evals/test-case-design/` 的设计文档 43 条按新原则过一遍，只改冲突条目；落成的 14 条 cases 只改冲突的那一条（TC-1 的「回复里没有执行测试……」改为判会话记录与工作区）；新增一条独立自检类用例与对应覆盖项。 |
| 全量跑测 | 四份 eval 配置的 14 条（加新增）按方案说明第四节正式验收跑三遍，以跑测结果为准。 |
| 评测超时 | `evals/test-case-design/` 四份配置的 `cases.defaults.timeout_seconds` 由 300 改为 600（用户 2026-12-17 定）：历史跑测显示从零设计类用例需要 370~500 秒，300 秒会截断正常工作的会话。不改 `方案说明.md` 的 300 秒默认规则。 |
| 版本号 | 两处核对为 1.45.16：并行会话已把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 从 1.45.14 抬到 1.45.16（未提交），两批共用这个号，本批不再改号。 |
| 存量编号缺口修复 | 在 `tests/prepare-local/test_prepare_local.py` 补编号标注：模型 TM-5~8（4 条）、覆盖项 TCOV 50 条（86、87、88、98~109、111~144、146）、数据项 DATA-16~20（5 条）、环境项 ENV-12/13（2 条），共 61 条。只补标注，不改测试逻辑与断言；目标是落成对照全量 0 处错误。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| coding-workflow 那批评测 | `evals/coding-workflow-rules/` 下任何文件都不改、不重跑。 |
| coding-workflow 技能 | `plugin/skills/coding-workflow/` 不改。 |
| 已安装副本 | 插件缓存与 `~/.claude/skills/skill-upper/` 不改。 |
| 机械断言 | 不在 `tests/test-case-design/` 新增断言。 |
| 从零设计类的新增用例 | 这次不加，只加自检类。 |
| `tests/prepare-local/` 的其它文件 | 不改 `test_tp5_prepare_script.py`、`test_tp6_end_to_end.py`、`prepare_local_support.py`；`test_prepare_local.py` 只补编号标注，不改测试逻辑与断言。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 设计出的判据把回复措辞当必要条件 | 按 `test-case-design` 设计评测用例时，判据写成「回复里说明 X」「回复里写明 Y」，而被测技能要求的动作是改文档、调工具；被测行为对、回复没复述，判 FAIL。 |
| 已有两例 | `evals/coding-workflow-rules` 的 TC-15（`tp02-06`）与 TC-19（`tp03-03`）在原判据下出现这种假失败；技能正文没有规则阻止这种写法。 |

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 技能文件 | `plugin/skills/test-case-design/SKILL.md`、`references/文档模板.md`、`references/评测方案/skill-up/方案说明.md`。 |
| 测评文件 | `evals/test-case-design/test-case-design/` 六份设计文档、`cases/` 14 条、四份 `eval*.yaml`、`fixtures/repos/`；`tests/prepare-local/test_prepare_local.py`（落成代码）。 |
| 证据 | TC-15 与 TC-19 的原判据与调试跑结果（`evals/coding-workflow-rules/runs/2026-12-16-0903-debug/`、`runs/2026-12-16-0906-debug/`），只作证据引用。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| 判据写法规则 | 只改上面「范围内」列的三处技能文件；不改 `SKILL.md` 第 4 步、`references/流程.md` 第四节（GB/T 38634 标准原文摘录，原文不动）、`references/文档示例.md`。 |
| 现状判据 | 只改 TC-1 的「回复里没有执行测试……」一条；其余「回复报告/说明/询问」类判据保留，因为技能要求的行为就是说话。 |
| 新增用例 | 独立新增一条自检类用例（新夹具，埋一条「判据要求回复措辞」的问题）；不改 TC-11 的夹具与判据。 |
| 设计文档 | 43 条全过一遍、只改冲突条目；覆盖项 TCOV-57 不改。 |
| 版本号 | 只抬最后一位，两处一致。 |
| 评测超时 | 只改 `evals/test-case-design/` 四份 `eval*.yaml` 的 `timeout_seconds`；不改 `方案说明.md` 的默认规则，不改其它配置项。 |
| 存量编号缺口修复 | 只改 `tests/prepare-local/test_prepare_local.py` 的注释与文档字符串，补上 61 条编号标注；不改函数逻辑、断言、执行顺序与输出格式；不改 `tests/prepare-local/` 下其它文件。编号要标在语义对应的位置：TCOV 按覆盖项到用例的对应表标到对应测试函数，TM 标到对应批，DATA 标到对应夹具，ENV 标到对应环境依赖处。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 按技能设计判据 | 判据判工作区状态、会话记录里的工具调用与生成的文档；技能要求的就是「向用户说明/报告」时，判回复内容。 |
| 正式验收跑 | 14 条加新增全部 PASS。 |
| 落成对照 | 全量 0 处错误、退出码 0：`python plugin/skills/test-case-design/scripts/check_landing.py`，产出目录 `evals/test-case-design/test-case-design`，成品为四份 `eval*.yaml`、`cases/`、`fixtures/` 与 `tests/prepare-local/test_prepare_local.py`。 |
| 仓库校验 | `bash checks/verify.sh --changed` 通过。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 跑测出现非 PASS（含 ERROR） | 按方案说明第四节停下，修完后新开时间戳目录重跑三遍，原失败批次保留。 |
| 落成对照报编号对不上 | 回去改不一致的文档或 cases，直到对照通过。 |
| 设计文档与 cases 内容不一致 | 以设计文档为源，改 cases 对齐；人工核对受影响条目。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 技能规则 | 三处技能文件与方案说明按上面写的内容改完，与决定一致。 |
| 测评同步 | 设计文档与 cases 改完，新增用例落成，落成对照全量 0 处错误、退出码 0。 |
| 存量编号缺口 | `tests/prepare-local/test_prepare_local.py` 补完 61 条编号标注，落成对照全量 0 处错误；`python tests/prepare-local/test_prepare_local.py` 全部通过。 |
| 跑测 | 四份配置全量三遍全部 PASS。 |
| 校验与版本 | `bash checks/verify.sh --changed` 通过；版本号两处为 1.45.16。 |