# test-case-design-fixes 实施计划

## 目标

`plugin/skills/test-case-design/` 修三处，合成一批交付，共用版本号 `1.45.2`：检查器对六类编号容忍空号；补上「仅用户调用的技能」的测评设计知识，运行时事实补进 `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`；改出一条通用规矩，不给被测会话和判官引入跟测评目标无关的工作量。

## 前提

- `requirements.md` 的 Status 为 ready。
- `nonfunctional-requirements.md` 的 Status 为 ready。
- `architecture-design.md` 与 `high-level-design.md` 的 Status 为 frozen。
- `evals/coding-workflow-rules/` 只读，拿来当验证样本与例子。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 完成记录：本层不适用，`architecture-design.md`（Status: frozen）已入库，提交 `09adfd9`。

**类型**：架构设计

**目的**：本层不适用。依据：需求只改 `plugin/skills/test-case-design/` 里的检查脚本、技能文档与测试，并往 `/skill-upper` 的一份参考文件里补几条实测事实；test-case-design 对 `runtime-behavior.md` 的引用关系已经存在，不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。

**改哪些文件**：`architecture-design.md`（只写结论与依据）。

**关键实现点**：结论文档一段，不套模板栏目。

**完成判据**：用户确认后 `Status` 为 frozen。

### 阶段 2：高层设计（全局）（已完成）

> 完成记录：本层不适用，`high-level-design.md`（Status: frozen）已入库，提交 `09adfd9`。

**类型**：高层设计

**目的**：本层不适用。依据：检查脚本读产出目录里的 Markdown 并打印结果；其余交付物是技能文档与一份参考文件里新增的几条事实；没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。探针会话是设计前的一次性测量，不是系统里的数据流。

**改哪些文件**：`high-level-design.md`（只写结论与依据）。

**关键实现点**：同阶段 1。

**完成判据**：用户确认后 `Status` 为 frozen。

### 阶段 3：探针实测六条运行时事实（已完成）

> 完成记录：六条事实的实测记录写在 `stages/stage-probe-3.md`（实测日期 2026-12-14），提交 `09adfd9`；阶段 5 的设计以它为输入。

**类型**：其它

**目的**：在进阶段 5 的设计之前把六条运行时事实实测出来，结果作为设计的输入：被测会话的启动命令与钩子不生效；技能装进 `<workspace>/.claude/skills/<name>/`、`evals/` 子树跳过、装进去不等于被唤起；`-p` 下以 `/技能名` 开头的提示词触发技能、`disable-model-invocation: true` 只挡模型自主调用、命令名后同一行的文字是参数、技能内容以 user message 注入；命令名后换行再接的文字算不算参数；用户斜杠调用在会话记录里怎么标记。

**改哪些文件**：`stages/stage-probe-3.md`（实测记录）；探针的工作区与原始记录放 `.tmp/` 下，做完删掉。

**关键实现点**：探针按 skill-up 拉起被测会话的那条命令跑；每条事实记下怎么测的、看到了什么、实测日期与本机 skill-up 版本。实测结果与 Claude Code 官方文档或另一个会话记下的线索不一致时，停下问用户，不自己定。

**完成判据**：六条都有实测结论并写进 `stages/stage-probe-3.md`；用户看过结果。

### 阶段 4：开发（检查器、模板与测试）（已完成）

> 完成记录：`plugin/skills/test-case-design/scripts/check_docs.py`、`SKILL.md`、`references/文档模板.md` 与 `tests/test-case-design/test_check_docs.py` 已按 `stages/stage-design-4.md` 改完并入库，提交 `09adfd9`；设计文档与 `stages/stage-plan-4.md` 同批入库。`tests/test-case-design/test_check_docs.py` 144 项通过（2026-12-14 重跑）。主验收目录 `evals/coding-workflow-rules/test-case-design` 报 1 处外部错误（`Decision Basis.md` 含禁用词 `skill-up`，属 `evals/` 既有内容，不改）；`bash checks/verify.sh test-case-design` 卡在 `evals/coding-workflow-rules/eval.local.yaml` 的 `skill-up validate`（本地配置引用的 case 文件不在盘上），同属 `evals/` 目录的外部改动。

**类型**：开发

**目的**：把已批准的方案写成可执行的实施设计：六类放宽与 DEC 分开的改法、`文档模板.md` 第二节与 `SKILL.md` 的措辞改法、`issue_ids.py` 与 `check_landing.py` 的核对结果、`tests/test-case-design/` 的改法，以及每条验收怎么跑。

**改哪些文件**：`stages/stage-design-4.md`（设计文档）；随后 `stages/stage-plan-4.md`（实施计划）。执行时改 `plugin/skills/test-case-design/scripts/check_docs.py`、`references/文档模板.md`、`SKILL.md`、`tests/test-case-design/` 下相关测试，以及核对后可能有依赖的 `scripts/issue_ids.py`、`scripts/check_landing.py`。

**关键实现点**：七类编号共用 `check_contiguous`，DEC 单独保留连号；六类只去掉连号这一条，其余检查不动；反向验证用 `.tmp/` 下的副本，不改原文件。

**完成判据**：设计文档经 builder check 与用户批准；`superpowers:writing-plans` 写出 `stages/stage-plan-4.md`；执行后 `requirements.md` 的验收口径第 1–6 条通过。

### 阶段 5：开发（知识落点与两份文件的写法）（已完成）

> 完成记录：按 `stages/stage-design-5.md` 与 `stages/stage-plan-5.md` 改完并验证（本批改动在工作区，提交由用户决定；此前的 `方案说明.md` 第一节与第六节初版、`实施方案规格说明.md` 入口一路线已随 `7e8bec4` 入库）：新建 `plugin/skills/test-case-design/references/harness/claude-code/说明.md`；`references/文档模板.md` 第四、七节各加一句条件指向；`references/评测方案/skill-up/方案说明.md` 第六节收窄为 skill-up 落成侧并指到新文件；`references/实施方案规格说明.md` 入口一改两处；`README.md` 文件结构树补 harness 目录；`C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md` 补六条实测事实与新节 `## User invocation`。`SKILL.md` 未改。验证：路由走查与事实唯一处检查通过；`tests/test-case-design/test_check_docs.py`（115 例）与 `test_example.py` 全过；`check_landing.py` 原目录与副本 0 错；主验收目录 `check_docs.py` 只报 1 处外部错误（`Decision Basis.md` 含禁用词 `skill-up`），`.tmp/` 干净副本 0 错；`bash checks/verify.sh` 唯一失败是 `evals/coding-workflow-rules/eval.local.yaml` 的 `skill-up validate` 外部缺 case 文件，与本次改动无关。

**类型**：开发

**目的**：把已批准的方案写成可执行的实施设计：六条事实补进 `runtime-behavior.md` 的哪一节、怎么写；test-case-design 里四处知识各落在哪个文件哪一节、怎么写；阅读路线怎么指到具体那一节；第七份的跑测命令怎么带 `TMP`、`TEMP`，路由怎么指到方案说明第四节；`evals/coding-workflow-rules/` 下哪些已写内容需要跟着改（只列不改）。

**改哪些文件**：`stages/stage-design-5.md`（设计文档）；随后 `stages/stage-plan-5.md`（实施计划）。执行时新建 `plugin/skills/test-case-design/references/harness/claude-code/说明.md`，改 `references/文档模板.md`、`references/评测方案/skill-up/方案说明.md`、`references/实施方案规格说明.md`（具体哪几处由设计定）、`C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`；`SKILL.md` 不改。

**关键实现点**：运行时事实只在 `runtime-behavior.md` 一处，test-case-design 指到那一节，不复制第二份；设计知识写成「输入怎么写、环境项怎么写、哪些要探针核实、跑测命令怎么带 TMP/TEMP」；Claude Code 适配住独立目录 `references/harness/claude-code/说明.md`，`文档模板.md` 第四、七节只留条件指向、不写适配内容；skill-up 落成侧住 `方案说明.md` 第六节；跑测目录的处理按 [第七份的跑测命令带不带 TMP/TEMP、路由怎么指到方案说明第四节](issues/07-run-dir-routing.md) 与 [Claude Code 适配的独立目录与按需加载](issues/09-harness-adaptation-dir.md) 的定案补；保持技能边界，test-case-design 只出设计文档。

**完成判据**：设计文档经 builder check 与用户批准；`superpowers:writing-plans` 写出 `stages/stage-plan-5.md`；执行后 `requirements.md` 的验收口径第 7–11 条通过。

### 阶段 6：开发（无关工作量的通用规矩）（已完成）

> 完成记录：`SKILL.md` 第 6 步自检与主流程表、`references/文档模板.md` 第四与第六节、`references/评测方案/skill-up/方案说明.md` 第七节、`references/实施方案规格说明.md` 第 13 行的路线已按 `stages/stage-design-6.md` 改完并入库，提交 `7e8bec4`；`stages/stage-design-6.md` 与 `stages/stage-plan-6.md` 同批入库。

**类型**：开发

**目的**：把已批准的方案写成可执行的实施设计：这条通用规矩在 `SKILL.md` 第 6 步自检、`references/文档模板.md` 第四节与第六节、`references/评测方案/skill-up/方案说明.md` 三处各怎么写；按每条用例的预期结果判必需性的检查怎么落到文字上；怎么拿 `evals/coding-workflow-rules/test-case-design/` 当样本核一遍。

**改哪些文件**：`stages/stage-design-6.md`（设计文档）；随后 `stages/stage-plan-6.md`（实施计划）。执行时改 `plugin/skills/test-case-design/SKILL.md`、`references/文档模板.md`、`references/评测方案/skill-up/方案说明.md`。

**关键实现点**：界定与落层照 [无关工作量的界定与通用规矩落在哪一层](issues/08-scope-and-layer.md)：按每条用例的预期结果判必需性，不一律禁止夹具带源码；不针对 `evals/coding-workflow-rules/` 那批用例、不改那批用例；技能只出设计文档，落成与跑测仍归 `/skill-upper`。

**完成判据**：设计文档经 builder check 与用户批准；`superpowers:writing-plans` 写出 `stages/stage-plan-6.md`；执行后 `requirements.md` 验收口径第 12–14 条通过。

## 依赖关系

阶段 3 与阶段 4 互不依赖，先后可换；两边都排在阶段 5 之前。阶段 5 的设计以阶段 3 的实测结果为输入；阶段 5 的验收要求 `check_docs.py` 零错，所以阶段 4 也在阶段 5 之前。阶段 3、4、5 都依赖阶段 1、2 的结论（不适用也照常冻结）。阶段 6 的界定与落层已由 08 号票定下，排在阶段 5 之后（改的是同几份技能文档）。版本号已在 `9f2dfd1` 随前序改动抬到 `1.45.1`；阶段 5 改动交付前两处一起抬到 `1.45.2`（两处一致）。

## 范围外

同 `requirements.md` 的「范围外」：`evals/coding-workflow-rules/` 下的任何文件、`plugin/skills/coding-workflow/`、`~/.claude/skills/skill-upper/` 已安装副本、另外两个同类缺口、六类与 DEC 以外的其余检查；不派子代理查外部资料；提交与否由用户决定。
