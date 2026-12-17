# test-case-design-substance-judging 实施计划

## 目标

按 `test-case-design` 设计出的判据，判被测技能要求的那件事有没有做到——按产物形态判（工作区状态、会话记录里的工具调用、生成的文档），不再把「回复里必须说出某句话」当判据。同步修改本技能的测评并全量跑测，以跑测结果为准。改完抬插件版本号。

## 前提

- 需求两份文档已就绪：[requirements.md](requirements.md)、[nonfunctional-requirements.md](nonfunctional-requirements.md)，Status 都是 `ready`。
- wayfinder 三张票已决：[宽版原则落在哪几处](issues/01-substance-rule-placement.md)、[现有测评判据的同步边界](issues/02-existing-eval-criteria-sync.md)、[全量跑测的验收口径](issues/03-verification-and-acceptance.md)。
- 不动 `evals/coding-workflow-rules/` 下任何文件，不重跑那批评测。
- 跑测用既有 skill-up 流程：准备脚本生成 local 配置，`TMP`、`TEMP` 指向仓库与用户目录之外。

## 阶段

### 阶段 1：架构设计（不适用）（已完成）

**类型**：架构设计

> 完成记录：结论文档为 `architecture-design.md`（`Status: frozen`），随提交 c20109c 入库。

**目的**

本层不适用。依据：本次只改一个技能内的三段文字、一处方案说明与一套既有测评的判据，不改变系统边界（技能集合与使用者的关系不变）、模块划分（不新增、不拆分技能）、依赖方向（不新增或改变技能间调用关系）、变化范围（限于技能文档与评测配置）、技术与部署约束（不新增技术、不改交付方式）。架构层五项职责逐项核对都不变。

**改哪些文件**

`architecture-design.md`（本次新建，正文只写「本层不适用」与依据）。

**关键实现点**

不套技能模板栏目；正文一段结论加依据；Status 走 `draft` → 用户确认 → `frozen`；不派 builder check。

**完成判据**

用户确认判断与依据，`architecture-design.md` 的 Status 为 `frozen`。

**结论来源**

用户对「阶段 1、2 是否适用」的确认（本计划提交时）。

---

### 阶段 2：高层设计（不适用）（已完成）

**类型**：高层设计

> 完成记录：结论文档为 `high-level-design.md`（`Status: frozen`），随提交 c20109c 入库。

**目的**

本层不适用。依据：本次没有跨组件、跨模块的完整场景数据流，没有通信协议，没有持久化与事务边界；改动是技能文档措辞与评测判据，不涉及运行时的数据流动。

**改哪些文件**

`high-level-design.md`（本次新建，正文只写「本层不适用」与依据）。

**关键实现点**

不套技能模板栏目；正文一段结论加依据；Status 走 `draft` → 用户确认 → `frozen`；不派 builder check。

**完成判据**

用户确认判断与依据，`high-level-design.md` 的 Status 为 `frozen`。

**结论来源**

用户对「阶段 1、2 是否适用」的确认（本计划提交时）。

---

### 阶段 3.1：改技能规则与方案说明（已完成）

**类型**：开发

> 完成记录：提交 c20109c；`SKILL.md` 第 6 步、`文档模板.md` 两处与 `方案说明.md` 一条按设计改完；测评同步（TC-1 判据改判、TC-46 新增与覆盖项）一并落成。存量编号缺口当时未发现，留到阶段 4。

**目的**

把宽版判据原则写进技能三处与方案说明，并抬插件版本号。宽版原则：判据判被测技能要求的那件事有没有做到，按产物形态判——工作区里文档的状态与内容、会话记录里的工具调用、生成的文档；回复有没有复述不单列判据；只有技能本身要求的就是「向用户说明/报告」时，回复内容才算判据；析取写法（「产物 X 成立，或回复里明确说明 Y」）必须有产物路径，不能只有回复这一条路径。

**改哪些文件**

- `plugin/skills/test-case-design/SKILL.md`：第 6 步加一段并列的自检。
- `plugin/skills/test-case-design/references/文档模板.md`：第四节「预期结果」栏加第四条写法规矩；同节「判据落在哪一层」栏补一句「回复里的措辞不是判据的落点」。
- `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`：第 116 行旁补一句「判据也不要求被测回复里出现某句话」，指向主规则，不复制全文。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`：核对版本号为 `1.45.16`（并行会话已抬号，两批共用）；本批不改这两个文件。

**关键实现点**

- 新规则与「翻得成做到了/没做到」「翻得回依据」「写下的数要算过」并列，不合并。
- 不改 `SKILL.md` 第 4 步、`references/流程.md` 第四节（GB/T 38634 标准原文摘录）、`references/文档示例.md`。
- 不在 `tests/test-case-design/` 新增机械断言。
- 措辞平白：用「判被测做没做到」而不是自造压缩词；技能里已有的术语照旧用。

**完成判据**

三处技能文件与方案说明改完，内容与宽版原则一致；版本号两处都是 1.45.16；`bash checks/verify.sh --changed` 通过。

**设计文档**

`stages/stage-design-3.1.md`：按 `superpowers:brainstorming` 写，判据来自 `shared-skills:detailed-design` 与 `shared-skills:language-idioms`；builder check 与用户批准后，用 `superpowers:writing-plans` 写 `stages/stage-plan-3.1.md` 再执行。

**结论来源**

地图根决策与票 01；需求文档「改动项与改动边界」。

---

### 阶段 3.2：测评同步修改与全量跑测

**类型**：测评

**目的**

按 `shared-skills:test-case-design` 的「手上已经有一组用例」入口同步修改本技能的测评：补新规则对应的覆盖项，改冲突的判据，新增一条自检类用例，落成后全量跑测 14 条加新增，以跑测结果为准。

**改哪些文件**

- `evals/test-case-design/test-case-design/`：六份设计文档按新原则过一遍，只改冲突条目；补新规则的覆盖项与新增用例、对应数据项与环境项（如需要）。
- `evals/test-case-design/cases/`：改 TC-1 的「回复里没有执行测试、没有建测试目录、没有写可跑测试代码、没有事件报告」为判会话记录与工作区；新增一条自检类用例的 case 配置。
- `evals/test-case-design/fixtures/repos/`：新增一条自检类用例的夹具（埋一条「判据要求被测回复里说出某句话」的问题）。
- `evals/test-case-design/eval*.yaml`：新增用例挂进相应配置；四份配置的 `cases.defaults.timeout_seconds` 由 300 改为 600（用户 2026-12-17 定）。

**关键实现点**

- 按技能顺序：先第 3 步补覆盖项 → 第 4 步改判据与新增用例 → 第 6 步重算覆盖率；不跳步、不倒序。
- 现有判据窄改：只改 TC-1 那一条；其余「回复报告/说明/询问」类判据保留——技能要求的行为就是说话。
- 新增用例独立新增，不动 TC-11 的夹具与判据；从零设计类这次不加。
- 设计文档 43 条全过一遍、只改冲突条目；覆盖项 TCOV-57 不改。
- 落成对照：`python plugin/skills/test-case-design/scripts/check_landing.py`，产出目录 `evals/test-case-design/test-case-design`，成品为四份 `eval*.yaml`、`cases/`、`fixtures/` 与 `tests/prepare-local/test_prepare_local.py`，要求 0 处错误、退出码 0（存量 61 条缺口由阶段 4 补齐）。
- 全量跑测按方案说明第四节：四份配置的 14 条加新增，正式验收跑三遍，任一遍非 PASS（含 ERROR）即停；修完新开时间戳目录重跑三遍，原失败批次保留；不跑调试跑，直接进正式验收。
- 超时取 600 秒，只限本套四份配置；理由：历史跑测里从零设计类用例需 370~500 秒，300 秒会把正常工作的会话截断（2026-12-17-1234 批次 7 条 ERROR）；不改 `方案说明.md` 的 300 秒默认规则。
- 并发降到 4（执行裁定）：600 秒批次在默认并发 8 下 skill-up 中途退出、没有错误输出（2026-12-17-1241 批次），降到 4 减少同时运行的会话数；原批次保留。
- 跑测产物放 `evals/test-case-design/runs/<yyyy-MM-dd-HHmm>/`，不入库。

**完成判据**

设计文档与 cases 改完、新增用例落成；落成对照 0 处错误、退出码 0；四份配置全量三遍全部 PASS；`bash checks/verify.sh --changed` 通过。

**设计文档**

测评设计按 `shared-skills:test-case-design` 的产出（六份设计文档，已有，按「手上已经有一组用例」入口修改），不套 `superpowers:brainstorming`。

**结论来源**

地图票 02、票 03；需求文档「范围内」与「怎么算做完」。

---

### 阶段 4：补齐落成代码的存量编号缺口（已完成）

**类型**：开发

> 完成记录：2026-12-17 工作区改动（未提交，提交与否由用户决定）；`tests/prepare-local/test_prepare_local.py` 补 61 条编号标注（TM-5~8、TCOV 50 条、DATA-16~20、ENV-12/13），只改注释与 docstring；`python tests/prepare-local/test_prepare_local.py` 29 例全过、落成对照 0 处错误、`bash checks/verify.sh --changed` 通过；独立评审无 Critical 与 Important，1 条 Minor（文件头未列 TCOV/DATA 全量清单）已按用户要求修掉，补了覆盖项与数据项两类总览。

**目的**

修掉落成对照暴露的 61 条存量编号缺口：在 `tests/prepare-local/test_prepare_local.py` 补模型 TM-5~8（4 条）、覆盖项 TCOV 50 条（86、87、88、98~109、111~144、146）、数据项 DATA-16~20（5 条）、环境项 ENV-12/13（2 条）的编号标注，让落成对照全量 0 处错误。只补标注，不改测试逻辑与断言。

**改哪些文件**

- `tests/prepare-local/test_prepare_local.py`：在注释与文档字符串里补编号标注。

**关键实现点**

- TCOV 按设计文档里覆盖项到用例的对应表标到对应测试函数（文件底部对表给出每条 TC 对应的函数）；TM 按四个测试模型的范围标到对应批（TM-5 迁移交付面 → TP-5；TM-6 调用目录与相对路径、TM-8 调用走法 → TP-6；TM-7 准备脚本行为 → TP-7）；DATA-16~20 标到各自夹具构造处；ENV-12/13 标到对应环境依赖处。
- 标注惯例照 `tests/token-counter/test_count_tokens.py` 与本文件既有写法：文件头 docstring 列模型、覆盖项、数据项、环境项四类总览；测试函数 docstring 写「覆盖 TCOV-…」；数据项注释写在夹具旁；环境依赖写进对应函数的 docstring。
- 不改 `tests/prepare-local/` 下其它文件；不改函数逻辑、断言与输出格式。
- `python tests/prepare-local/test_prepare_local.py` 全部通过。

**完成判据**

落成对照全量 0 处错误、退出码 0；`python tests/prepare-local/test_prepare_local.py` 全部通过；`bash checks/verify.sh --changed` 通过。

**设计文档**

`stages/stage-design-4.md`：按 `superpowers:brainstorming` 写，判据来自 `shared-skills:detailed-design` 与 `shared-skills:language-idioms`；builder check 与用户批准后，用 `superpowers:writing-plans` 写 `stages/stage-plan-4.md` 再执行。

**结论来源**

用户 2026-12-17 的指示「将所有存量缺口都修复掉」；需求文档「范围内」的「存量编号缺口修复」。

## 依赖关系

- 阶段 1、2 判为不适用，不执行，只产出结论文档。
- 阶段 3.1 必须在阶段 3.2 之前：测评测的是改后的技能。
- 阶段 4 必须在阶段 3.2 的落成对照之前：落成对照要等缺口补齐才谈得上 0 处错误；阶段 3.2 的全量跑测与阶段 4 互不依赖。
- 阶段 3.2 内部顺序：补覆盖项 → 改判据与新增用例 → 落成对照 → 全量跑测 → 仓库校验。
- 各阶段之外的版本号与仓库校验都在 3.1、3.2、4 的完成判据里，不另开阶段。

## 范围外

- `evals/coding-workflow-rules/` 下任何文件：不改、不重跑。
- `plugin/skills/coding-workflow/`：不改。
- 已安装副本：插件缓存与 `~/.claude/skills/skill-upper/` 不改。
- `tests/test-case-design/` 新增机械断言：不加。
- 从零设计类的新增用例：这次不加。
- `tests/prepare-local/` 的其它文件（`test_tp5_prepare_script.py`、`test_tp6_end_to_end.py`、`prepare_local_support.py`）：不改；`test_prepare_local.py` 只补编号标注，不改测试逻辑与断言。