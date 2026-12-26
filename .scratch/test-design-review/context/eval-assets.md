# 独立复查相关测评资产与脚本落点补充清单（2026-12-26 检索）

本文件是对 `prompts-and-rules.md` 的补充（手工核查写入，不会被 `context/scripts/export_all.py` 覆盖）。检索范围为 `C:\Study\shared-skills`，已排除 `evals/**/runs/` 历史跑测产物与 `__pycache__`。

## 1. `test-case-design` 第 6 步「三类 / 四段」口径原文结构

源文件 `plugin/skills/test-case-design/SKILL.md`（2026-12-26 读取）：

- 第 115 行原文：「**判据逐条、输入指代、无关动作这三类复查交给独立子代理做**——新上下文、不继承主会话上下文、不用 fork；把六份测评方案的路径与下面四段要查的问题交给它，它返回问题清单（哪份文档、哪一条、为什么）；覆盖率计算留在主流程自己做；拿到清单回第 4 步或第 5 步改，改完把盘上那份一并更新。四段复查正文如下。」
- 第 117 行（第 1 段，属「判据逐条」类）：「判据落在「要读执行过程」那一层的用例，逐条再读一遍「预期结果」那一栏」——问「这一条要是没做到，算不算这条用例没过？」，删可有可无的附带动作，要留着在决策依据记理由。
- 第 119 行（第 2 段，也属「判据逐条」类）：「判据要判测试依据里要求的那件事有没有做到，不把回复里的措辞当判据。」——有产物形态改判产物；依据要求「向用户说明/报告/询问」时回复内容就是交付物，判内容不判措辞；析取式「或」的产物那一路不能省；「且」不能写成「或」。
- 第 121 行（第 3 段，属「输入指代」类）：「『输入』栏写的是用户会说的那句话的用例，逐条再读一遍那一栏。」——查「这段」「上面那段」等指代歧义；读不出唯一所指的改请求那句话本身（不只在栏里补说明）；只数命令行参数、文本原样抄在引号里的用例不必过这一条。
- 第 123 行（第 4 段，属「无关动作」类）：「被测和判官在这条用例里要做的事，哪些不是判这条预期结果所必需的？」——对照「输入」「前置条件」「预期结果」与「判据落在哪一层」几栏；举例如编译、运行、写实现代码或测试、装工具链、找源码；夹具与测试数据只放预期结果用得上的东西，不一律禁止源码；要留着在决策依据记理由。
- 第 127 行（第 7 步终检）：`python scripts/check_docs.py <产出目录>`，报错先改完；明写「它管机械项，**管不了判断性的东西**（模型建得对不对、覆盖项取全没有、用例导得够不够）——那些还得自己看」；强调决策依据 `DEC` 编号必须 1 起连号；`python scripts/check_docs.py --rules` 打印全部规则（禁用词、节标题、栏目、写死取值），不用产出目录。
- 术语口径统一：「三类」是按业务归的三组（判据逐条含两段，故展开为四段正文）。本图后续统一写「三类口径（四段正文）」，避免把「三段」「三类」「四段」混用。另外 `test-case-design` 正文与测评方案中「六份测评方案」是标准术语（根 `GLOSSARY.md` 规定 Avoid「六份设计文档」「六份产出」；引用今日实测 prompt 原话时保留原字样并加引号）。

## 2. `numbering.json` 现有配置（`plugin/skills/test-case-design/numbering.json`）

六份文档文件名清单在 `documents` 中固定；`series` 共 7 个系列：

| 前缀 | `define` 已配栏目 | `checks` 配置 | 其它配置 |
|---|---|---|---|
| `TM-` | 未配 `table_columns` | `contiguous: false`, `dangling_documents: []` | 无 |
| `TCOV-` | `["唯一标识符", "描述", "风险等级", "可追溯性"]`（headings/bold: true） | `contiguous: false`, `dangling_documents: []` | 无 |
| `TC-` | `["唯一标识符", "目标", "输入", "预期结果"]`（headings/bold: true） | `contiguous: false`, `dangling_documents: ["Test Procedure Specification.md"]` | 无 |
| `TP-` | 未配 `table_columns` | `contiguous: false`, `dangling_documents: []` | `derive`: template `tp{procedure:02d}-{position:02d}-TC-{case}-{name}`，`procedure_series: "TP-"`，`order_field: "有序执行测试用例"`，`case_series: "TC-"`，`name_field: "英文名"`，`case_columns: ["唯一标识符", "目标", "输入", "预期结果"]` |
| `DATA-` | `["唯一标识符", "描述", "重置需求"]`（headings/bold: true） | `contiguous: false`, `dangling_documents: ["Test Case Specification.md", "Test Procedure Specification.md"]` | 无 |
| `ENV-` | `["唯一标识符", "测试环境项", "描述"]`（headings/bold: true） | `contiguous: false`, `dangling_documents: ["Test Case Specification.md", "Test Procedure Specification.md"]` | 无 |
| `DEC-` | `["唯一标识符", "在哪一步", "决定", "考虑过的其他做法", "依据", "依据的来源"]`（headings/bold: true） | `contiguous: true`, `dangling_documents: []` | 无 |

注意：`dangling_documents` 与 `derive` 的精确检查语义（例如 `contiguous: false` 允许缺号时，`dangling_documents` 是否检查「在规程文档里引用但未在 TC 文档定义的编号」、是否检查「正文散文里提到的编号」还是只查特定栏位/表格列）**不能凭配置键名猜测**，由 [test-case-design 现有脚本核对能力盘点](../issues/06-script-coverage-research.md) 读 `numbering-manager/scripts/numbering.py` 源码给出结论。

## 3. 脚本、配置与单测落点路径

- `plugin/skills/test-case-design/scripts/check_docs.py`：该技能 `scripts/` 目录下唯一 `.py` 脚本（同目录 `__pycache__` 为编译产物）。技能根目录另有 `numbering.json`、`README.md`、`SKILL.md` 和 `references/`（`异常处理.md`、`技术选型与组合.md`、`文档模板.md`、`文档示例.md`、`流程.md`、`覆盖率与完成准则.md`，以及 `references/技术/` 下七份测试技术文件）。
- `plugin/skills/numbering-manager/scripts/numbering.py`：编号技能脚本（`overview`、`issue`、`names`、`check`、`reconcile` 五类子命令，见该技能 `SKILL.md` 描述）。
- 单测文件（位于 `C:\Study\shared-skills\tests\`）：
  - `tests/test-case-design/test_check_docs.py`（39,835 字节）
  - `tests/test-case-design/test_example.py`（6,091 字节）
  - `tests/numbering-manager/test_numbering.py`

## 4. `test-case-design` 自身测评方案中锁定第 6 步独立复查的承诺

目录：`C:\Study\shared-skills\evals\test-case-design\test-case-design\`（六份测评方案源文档，均用标准中文名 + 英文文件名）。其中直接涉及独立复查的覆盖项（摘自 `Test Case Specification.md`）：

- `TCOV-11`（`selfcheck_three_reviews_subagent`，高）：备选场景：已有用例覆盖已满、用户要求按技能第 6 步做三类复查时派独立子代理并改盘上那份 → 关联 `TC-10`（`selfcheck_three_reviews_subagent`）。
- `TCOV-37`（`three_reviews_delegated_coverage_main`，高）：判据逐条、输入指代、无关动作三类复查派独立子代理做，覆盖率计算留在主流程自己做。
- `TCOV-38`（`independent_subagent_spec`，高）：独立子代理是新上下文、不继承主会话上下文、不用 fork；交给它六份测评方案的路径与三段要查的问题；它返回问题清单（哪份文档、哪一条、为什么）。注意此条写的「三段」与正文「三类/四段」存在字面差异，改规则时应一并对齐口径表述。
- `TCOV-39`（`subagent_findings_fixed_and_recorded`，高）：拿到清单回第 4 步或第 5 步改、改完把盘上那份一并更新，补了哪些、剔了哪些、凭什么记进决策依据。
- `TCOV-40`（`execution_layer_incidental_action_review`，高）：对应第 117 行执行过程层附带动作复查（含删掉/保留并在决策依据记理由）。
- `TCOV-41`（`reply_wording_not_criterion_review`，高）：对应第 119 行判产物不判措辞、依据要求说明时判内容不判措辞、析取式产物支路不可省。
- `TCOV-42`（`input_anaphora_review`，高）：对应第 121 行输入指代改请求原句本身、不只在栏里补说明、命令行参数与引号原样文本豁免。
- `TCOV-43`（`irrelevant_action_review`，高）：对应第 123 行无关动作（编译、运行、写实现或测试、装工具链、找源码）回第 4 或第 5 步改、夹具只放预期用得上的。
- `TCOV-92`（`three_reviews_subagent`，高）：判定表规则 1：三类复查派独立子代理做（新上下文、不继承主会话上下文、不用 fork），给它六份路径与三段要查的问题，收回问题清单。
- `Decision Basis.md` 相关决策条目：
  - `DEC-3`、`DEC-4`：用户选定三项高风险为「编号与独立子代理」「触发与入口」「六份稿泄露落地方式」；「编号与第 6 步独立子代理」行为风险判**高**（涉及 TM-2 的分类、TM-5、TM-6 等）。
  - `DEC-11`：测试完成准则 100% 覆盖，高风险三处模型建到条款与条件一级、覆盖项取全。
  - `DEC-17`：`TP-1`、`TP-2` 的执行器填子代理、改动文件填会写——理由写明「TP-1、TP-2 的用例要走第 6 步，被测那侧要派独立子代理真去执行，填控制器与实际不符」。
  - `DEC-20`：记录本轮独立复查返回问题后的修改（如从 `TC-1`、`TC-12`、`TC-15` 预期结果删去「没有读脚本源码」等依据未禁止的附带动作判据）——侧面证明技能自己的第 6 步独立复查在自检时曾查出「把『没有读脚本源码』当成用例判据」这类无关动作问题。

## 5. `evals/test-case-design/cases/` 下 yaml 测试项核查结果（2026-12-26）

对 `evals/test-case-design/cases/*.yaml` 精确检索「独立子代理」「独立复查」「不继承主会话」，**命中 0 个文件**。

- 即：当前已落成的 yaml 测试项中，**没有任何一条直接断言「必须派独立子代理做复查」「子代理必须是新上下文/不继承上下文/不用 fork」或「只把三段/四段问题交给它」**。
- 含自检相关字样的两个既有 yaml：
  - `evals/test-case-design/cases/tp02-03-TC-11-selfcheck_fixes_flaws_in_existing_cases.yaml`：断言「决策依据只在原 DEC 之后追加新编号条目，旧条目未改；改后六份文档通过 `check_docs.py`，没有新增 `Implementation Specification.md`」等。
  - `evals/test-case-design/cases/tp02-04-TC-46-selfcheck_reply_wording_criterion.yaml`：断言「改后六份文档通过 `check_docs.py`，没有新增 `Implementation Specification.md`」等。
- 另有 13 个 `cases/*.yaml` 断言「通过 `check_docs.py`（或 `check_docs.py` 零报错）」——如果票 03 决定把新增的机械检查塞进 `check_docs.py` 并让它对存量格式报错，会直接影响这 13 个测试项的「`check_docs.py` 零报错」预期，改动前必须核对。
- 结论提示（供票 01/05 讨论参考，不替用户定）：改第 6 步独立复查规则不会直接撞坏现有 `cases/*.yaml` 的「独立子代理」断言，但与上述六份测评方案源文档里的 `TCOV-11`、`TCOV-37`～`TCOV-43`、`TCOV-92` 以及 `DEC-4`/`DEC-11`（高风险承诺）存在同步关系；且按仓库 `CLAUDE.md`「技能自包含、测试项随技能改动同步」，后续走 `coding-workflow` 测评阶段时要决定同步更新这些 `TCOV` 条目还是调整承诺。
