# eval-debug-subset-runs 实施计划

## 目标

给跑测定一条「调试跑」与「验收跑」分开的做法：修 TC 或改被测技能时，先用 `--include-case-name` 只跑失败或改动的用例，产物放 `runs/<时间>-debug/`；正式验收仍在独立的新时间戳批次目录里全量跑三遍。把规则写进 `C:\Study\skill-up` 的跑测纪律与 `/skill-upper` 技能说明，以及 `plugin/skills/test-case-design/` 里讲跑测的文档；不改 `skill-up` 代码，不改 `evals/coding-workflow-rules/` 下的现成文件。

## 前提

- `requirements.md` 的 Status 为 ready。
- `nonfunctional-requirements.md` 的 Status 为 ready。
- `architecture-design.md` 与 `high-level-design.md` 的 Status 为 frozen。
- `evals/coding-workflow-rules/` 只读，不改其中任何文件。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**：本层不适用。依据：需求只改两个源仓库里的 Markdown 规则与说明文档，不新增或修改运行中的程序，也不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。

**改哪些文件**：`architecture-design.md`（只写结论与依据）。

**关键实现点**：结论文档一段，不套模板栏目。

**完成判据**：用户确认后 `Status` 为 frozen。

### 阶段 2：高层设计（全局）

**类型**：高层设计

**目的**：本层不适用。依据：交付物只是规则与说明文档，没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。

**改哪些文件**：`high-level-design.md`（只写结论与依据）。

**关键实现点**：同阶段 1。

**完成判据**：用户确认后 `Status` 为 frozen。

### 阶段 3：开发（跑测纪律与相关文档）（已完成）

> 完成记录：按 `stages/stage-design-3.md` 与 `stages/stage-plan-3.md` 改完并验证：`C:\Study\skill-up\skills\skill-upper\references\run-discipline.md` 新增 `## Debugging runs`、`## Running` 改为 `## Acceptance runs` 并补失败后新开批次；`skills\skill-upper\SKILL.md` 第 6 步同步；`plugin/skills/test-case-design/references/` 下 `方案说明.md` 第四节、`文档模板.md` 第十节、`文档示例.md` 第七节、`实施方案规格说明.md` 入口一同步；两个版本文件从 `1.45.2` 抬到 `1.45.3`。验证：`tests/test-case-design/test_check_docs.py`、`test_example.py`、`checks/verify.d/70-version-consistency.sh` 全部通过；`bash checks/verify.sh` 唯一失败是既有外部问题 `evals/coding-workflow-rules/eval.local.yaml` 的 `skill-up validate` 引用了不在盘上的 case 文件。独立最终评审无 Critical/Important，4 条 Minor 已全部修掉（模板与示例补「改动明显影响全部用例时可直接进正式验收」、`run-discipline.md` 补配置改动、`SKILL.md` 明确全量不带过滤器、目录树说明补调试目录）。

**类型**：开发

**目的**：把已批准的规则写成两个仓库文档里的明确做法：`run-discipline.md` 里调试跑与验收跑各怎么跑、命令怎么写、输出目录怎么分；`skill-upper/SKILL.md` 第 6 步怎么同步说明；`test-case-design` 里讲跑测命令与实施方案规格说明的文档、模板、示例怎么带上这套规则；并定出验证方式。

**改哪些文件**：`stages/stage-design-3.md`（设计文档）；随后 `stages/stage-plan-3.md`（实施计划）。执行时改 `C:\Study\skill-up\skills\skill-upper\references\run-discipline.md`、`C:\Study\skill-up\skills\skill-upper\SKILL.md`，以及 `plugin/skills/test-case-design/` 下讲跑测的文档（具体文件与节由设计定）；交付前把 shared-skills 版本号从 `1.45.2` 抬到 `1.45.3`（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致）。不改 `evals/coding-workflow-rules/` 与 `~/.claude/skills/skill-upper/` 已安装副本。

**关键实现点**：调试跑用 `--include-case-name` 只跑失败或改动的用例，输出落 `runs/<yyyy-MM-dd-HHmm>-debug/`；正式验收仍在独立批次目录 `runs/<yyyy-MM-dd-HHmm>/` 全量跑三遍；同一输出目录 `--iteration 0` 会接着追加，调试跑与正式批次必须分目录；正式验收任一遍非 PASS（含 ERROR）停下，修完从第一遍起新开时间戳批次重跑三遍；三遍规则不变；不新增 `skill-up` 代码或 CLI 功能。

**完成判据**：设计文档经 builder check 与用户批准；`superpowers:writing-plans` 写出 `stages/stage-plan-3.md`；执行后 `requirements.md` 的验收口径第 1–5 条通过。

## 依赖关系

阶段 3 依赖阶段 1、2 的结论（不适用也照常冻结）。本需求只有一个开发阶段，没有其他阶段依赖。版本号：前序改动已用掉 `1.45.2`，本次动到 `plugin/`，交付前两处一起抬到 `1.45.3`。

## 范围外

同 `requirements.md` 的「范围外」：`evals/coding-workflow-rules/` 下的任何文件、`skill-up` 代码与 CLI、`~/.claude/skills/skill-upper/` 已安装副本、放宽三遍规则、其他技能或流程文档；提交与否由用户决定，提交信息不加 AI 署名。
