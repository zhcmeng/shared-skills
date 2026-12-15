# language-idioms-python 实施计划

## 目标

让 `plugin/skills/language-idioms` 在用户索要判据时把参考文件全文原样交付，条目与分组确定；暂时屏蔽 Python 入口（`description` 只留 Erlang，`references/python.md` 移出插件）；`evals/language-idioms` 调整为 13 条在用用例并按新口径三遍验收全部通过。

## 前提

- 需求文档 `requirements.md`、`nonfunctional-requirements.md` 均为 `ready`（2026-12-15 按判据原样交付与暂时屏蔽 Python 口径更新；决策见 `map.md` 与 `issues/01-deliver-all-criteria-verbatim.md`、`issues/02-hide-python-entry.md`）。
- 阶段 3 已完成：`plugin/skills/language-idioms/references/python.md` 已落盘（127 条），`SKILL.md` description 已登记 Python 3.13（提交 6349e70、9c4d95b、0aabfb2、4a5ec2b、cd7b5af、0465683）；阶段 6 会把该文件移出 `plugin/`。
- 阶段 4 的测试设计文档与配置已落成（未提交）：`evals/language-idioms/test-case-design/` 七份文档、27 条用例 YAML 与夹具。
- 阶段 5 已完成：提交 2f6e966，最低支持版本口径已落盘。
- 阶段 1、2 的全局设计为不适用结论文档，`Status: frozen`；本次需求变更不改变其适用性判断。
- 原阶段 6（按最低支持版本调整测评并验收）未完成，已被 2026-12-15 需求变更取代；其未提交的用例与设计改动并入阶段 7 处理；旧验收批次全部作废。
- 本机可跑 `skill-up`；凭据 `ANTHROPIC_AUTH_TOKEN` 已配置。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

**类型**：架构设计

**目的**：判断本层是否适用。本层不适用。

依据：本次需求只给现有技能增加一个参考文件、修改 `SKILL.md` 的 description、增加评测用例。技能的系统边界、模块划分、依赖方向、变化范围、技术与部署约束都不变；新增内容都落在 `plugin/skills/language-idioms/` 与 `evals/language-idioms/` 之内。

**改哪些文件**：无（不适用层只写结论文档 `architecture-design.md`）。

**关键实现点**：无。

**完成判据**：`architecture-design.md` 写明本层不适用与依据，`Status: frozen`。

> 已完成：结论文档 `architecture-design.md`（`Status: frozen`），用户确认后冻结，随 00b97a7 归档。

### 阶段 2：高层设计（全局）（已完成）

**类型**：高层设计

**目的**：判断本层是否适用。本层不适用。

依据：本次需求不涉及跨组件、跨模块的数据流、通信协议、持久化与事务边界；没有需要设计的新交互。

**改哪些文件**：无（不适用层只写结论文档 `high-level-design.md`）。

**关键实现点**：无。

**完成判据**：`high-level-design.md` 写明本层不适用与依据，`Status: frozen`。

> 已完成：结论文档 `high-level-design.md`（`Status: frozen`），用户确认后冻结，随 00b97a7 归档。

### 阶段 3：详细设计（Python 参考文件）（已完成）

**类型**：开发

**目的**：设计 `references/python.md` 的条目清单——每条的事实、档位、版本条件、官方文档或 PEP 来源；设计 `SKILL.md` description 的改法。

**改哪些文件**：`plugin/skills/language-idioms/references/python.md`、`plugin/skills/language-idioms/SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`。

**关键实现点**：条目清单、结构同 `references/erlang.md`；`SKILL.md` description 加入 Python 3.13；插件版本号抬中间位。

**完成判据**：`stages/stage-design-3.md` 获批、`stages/stage-plan-3.md` 执行完成，提交通过仓库检查。

**设计文档与结论来源**：`stages/stage-design-3.md` → builder check → 用户批准 → `stages/stage-plan-3.md`。

> 已完成：提交 6349e70、9c4d95b、0aabfb2、4a5ec2b、cd7b5af、0465683；产出 `references/python.md` 127 条（第一档 A 88、第一档 B 8、第二档 13、第三档 18），`SKILL.md` description 加入 Python（3.13），插件版本号 1.45.7。设计文档与实施计划随 00b97a7 归档。

### 阶段 4：详细设计（Python 评测用例）（已完成）

**类型**：测评

**目的**：调用 `shared-skills:test-case-design`，为 Python 支持出一套完整的测试设计（六份设计文档；按需另加实施方案规格说明），按现有 TP-1、TP-2、TP-3 三条规程的形态组织，期望判定要指向阶段 3 定下的条目名。

**改哪些文件**：`evals/language-idioms/test-case-design/` 七份文档、`evals/language-idioms/cases/` 新增 15 条用例 YAML、`evals/language-idioms/fixtures/repos/` 新增 15 个夹具目录、`evals/language-idioms/eval.yaml`。

**关键实现点**：测试设计文档写到 `evals/language-idioms/test-case-design/`（用户指定）；用例配置按设计方案落成，判据嵌条目名；旧验收批次 20261215-140053、20261215-142651 作废，验收转入后续测评阶段。

**完成判据**：测试设计文档经用户确认、`check_docs.py` 与 `check_landing.py` 0 错；27 条用例 YAML 落成并通过 `skill-up validate`。

**设计文档与结论来源**：`evals/language-idioms/test-case-design/` 七份文档（经用户确认）。

> 已完成：测试设计七份文档与 27 条用例配置、夹具落成（未提交），机械检查 0 错。原验收批次因需求变更作废（20261215-140053 第三遍 TC-8 判据 1 未过，放宽措辞后 20261215-142651 第一遍 TC-25 判据 3 未过）；验收转入后续测评阶段（原阶段 6 已被 2026-12-15 需求变更由阶段 7 取代）。

### 阶段 5：开发（技能标明最低支持版本）（已完成）

**类型**：开发

**目的**：把「技能标明最低支持版本」落进技能：`SKILL.md`「怎么用」与 `references/erlang.md`、`references/python.md` 的文件头写明 Erlang 最低支持 OTP 29、Python 最低支持 3.13；项目目标版本不低于最低支持版本时直接使用，低于时说明最低支持版本、不直接按该文件给判据；去掉「带版本条件的条目保留版本条件」「其他版本使用前需复核」「覆盖 3.11 及以上」的表述。条目正文的版本事实保留原文。按各层职责边界判断阶段 1、2 是否受需求变更影响：系统边界、模块划分、依赖方向、变化范围、技术与部署约束不变，跨组件数据流与持久化不变，结论仍不适用，已冻结的结论文档保持 `frozen`。

**改哪些文件**：`plugin/skills/language-idioms/SKILL.md`、`plugin/skills/language-idioms/references/erlang.md`、`plugin/skills/language-idioms/references/python.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`。

**关键实现点**：具体新措辞由阶段设计定；三处文件对最低支持版本的表述一致；`description` 里的「Erlang（OTP 29）、Python（3.13）」与最低支持版本一致；参考文件正文里的版本条件不改；插件版本号按仓库规则抬最后一位（修改原有内容），两处一致。

**完成判据**：三处技能文件改完、口径一致；插件版本号抬最后一位且两处一致；`bash checks/verify.sh --changed` 通过。

**设计文档与结论来源**：`stages/stage-design-5.md` → builder check → 用户批准 → `stages/stage-plan-5.md` → 执行。

> 已完成：提交 2f6e966（`SKILL.md` 第 20 行、两份参考文件第 3 行、两处版本号 1.45.8）；builder check 无不合格项，最终评审 Ready to merge，`bash checks/verify.sh --changed` 通过。

### 阶段 6：开发（判据原样交付并暂时屏蔽 Python 入口）（已完成）

**类型**：开发

**目的**：判断阶段 1、2 是否受需求变更影响：改动只有技能文档措辞、参考文件移出插件与评测口径调整，系统边界、模块划分、依赖方向、变化范围、技术与部署约束不变，没有跨组件数据流、通信协议、持久化与事务边界变化，结论仍不适用，已冻结的结论文档保持 `frozen`。改 `SKILL.md`「怎么用」：用户索要某语言判据时，把参考文件全文原样交给用户，不自行数条数、不改写、不另加摘要。`SKILL.md` 的 `description` 只留 Erlang；`references/python.md` 移到插件外 `.scratch/language-idioms-python/shelved/python.md`，问 Python 走现有「不支持」规则。

**改哪些文件**：`plugin/skills/language-idioms/SKILL.md`；把 `plugin/skills/language-idioms/references/python.md` 移到 `.scratch/language-idioms-python/shelved/python.md`；改 `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`。

**关键实现点**：`SKILL.md` 的具体措辞由阶段设计定；不新增脚本；恢复步骤记在票 02；插件版本号以实施时当前版本号为基抬最后一位，两处一致。

**完成判据**：`stages/stage-design-6.md` 获批、`stages/stage-plan-6.md` 执行完成；`SKILL.md` 的 `description` 只列 Erlang、「怎么用」含原样交付全文的要求、全文不出现 Python；`plugin/` 下不再有 `python.md` 且 `.scratch/language-idioms-python/shelved/python.md` 存在；两处版本号一致；`bash checks/verify.sh --changed` 通过。

**设计文档与结论来源**：`stages/stage-design-6.md` → builder check → 用户批准 → `stages/stage-plan-6.md` → 执行。

> 已完成：提交 84d3feb（`SKILL.md` 第 3、20 行，`references/python.md` 移到 `.scratch/language-idioms-python/shelved/python.md`，两处版本号 1.45.11）；builder check 无不合格项，最终评审 Ready to merge（Minor 已补记台账），`bash checks/verify.sh --changed` 通过。

### 阶段 7：测评（按原样交付口径与 13 条范围调整测评并验收）（已完成）

**类型**：测评

**目的**：按 `shared-skills:test-case-design` 更新 `evals/language-idioms/test-case-design/` 设计文档与用例：按回复原样交出参考文件全文、不自行数条数或摘要的口径改写 TC-12 及相关模型、覆盖项、用例与规程描述；从 `evals/language-idioms/eval.yaml` 的 `cases` 列表移除 14 条 Python 相关用例（TC-13 至 TC-25、TC-27），YAML 与夹具原样保留在仓库、不再加载；保留 13 条在用用例（TC-1 至 TC-12、TC-26）；同步 TC-26 判据为参考文件只有 Erlang、去掉 `python.md` 提及；原阶段 6 中与新决定不冲突的调整并入本阶段（如 TC-9 的 gen_server 边界口径），冲突或作废的按新口径处理；设计文档经用户确认后落成到用例配置，13 条用例新批次三遍验收全部通过。

**改哪些文件**：`evals/language-idioms/test-case-design/` 七份文档、`evals/language-idioms/eval.yaml`、`evals/language-idioms/cases/tp03-01-TC-12-deliver_all_criteria.yaml`、`evals/language-idioms/cases/tp07-01-TC-26-reject_unsupported_language.yaml`，以及设计确认后受影响的在用用例 YAML（如 TC-9）；已停用的 Python 用例 YAML 与夹具保留原状、不加载。

**关键实现点**：设计文档与用例 YAML 同步改；覆盖率自检与用例规格说明按在用范围更新；改完跑 `check_docs.py`、`check_landing.py` 与 `skill-up validate`（应为 13 条）；验收在新时间戳目录一遍一遍跑三遍，每遍 `result.json` 全 PASS 才跑下一遍，跑测期间不改配置；旧批次与 20261215-145817 作废不续跑。

**完成判据**：设计文档经用户确认、机械检查 0 错；`eval.yaml` 列出 13 条；在用 13 条用例三遍验收全部 PASS；`bash checks/verify.sh --changed` 通过。

**设计文档与结论来源**：`evals/language-idioms/test-case-design/` 七份文档（经用户确认）。

> 已完成：七份设计文档经用户确认；`check_docs.py` 0 错 1 提示（DATA-10 故意不引用）、`check_landing.py` 0 错 0 提示；`skill-up validate` 加载 13 条；调试运行 TC-12、TC-26 均 PASS；验收批次 `20261215-162108` 三遍（`iteration-1` 至 `iteration-3`）13 条全部 PASS；`bash checks/verify.sh --changed` 通过。

## 依赖关系

- 阶段 1、2 为全局设计结论，先后于各开发、测评阶段；本次需求变更不改其结论。
- 阶段 3 的 Python 参考文件是阶段 4 测试设计的依据（判据要指向阶段 3 定下的条目名）；阶段 3、4、5 已完成。
- 阶段 6 依赖阶段 3、5 的现有技能文件；产出文档改动与 Python 入口屏蔽结果。
- 阶段 7 依赖阶段 6：TC-12 的原样交付口径与技能对 Python 的「不支持」行为依赖阶段 6 的产物。
- 阶段 6、7 均在阶段 4、5 的产物上修改；原阶段 6 的测评调整由阶段 7 取代。

## 范围外

- 恢复 Python 入口，以及修改 `references/python.md` 的内容。
- 新增 Python 用例或改动保留的 Python YAML 与夹具。
- 代码审核与设计判断本身。
- 非 CPython 实现与 Python 版本边界。
