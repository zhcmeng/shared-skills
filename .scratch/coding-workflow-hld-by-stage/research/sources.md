# 来源清单（hld-rework）

访问日期统一为 2026-12-28。所有 `C:\Study\work` 下的文件与 git 仓库只读访问，未做任何写操作。

## 1. git 仓库与提交版本（`C:\Study\work`，当前分支 `master`，HEAD `9b8d72488a8ed422fe428c9776e004900badc58b`）

触及 `.scratch/xlsx-merge-compare` 的全部 14 个提交（`git log -- .scratch/xlsx-merge-compare` 与 `git log --all` 结果一致）：

- `7d94cadc`（2026-12-26 22:01:03 +0800）：`docs(xlsx-merge): 归档对比能力决策地图与 bc 能力审核记录`（新增 `map.md`、`issues/01`）
- `3e9912b6`（2026-12-26 22:01:36 +0800）：`docs(xlsx-merge): 补归档对比能力决策票与原型`（新增 `issues/02`–`06` 与 3 个原型）
- `eed62450`（2026-12-27 10:12:34 +0800）：`docs(xlsx-merge): 解决对比能力决策票、简化指针与 TSV 方案`（改票 01/02/05/06，新增票 07–10 与指针原型）
- `19f09ed3`（2026-12-27 19:54:31 +0800）：`feat(xlsx-merge): 合并两工具并完成阶段 4 设计`（**首次入库** `architecture-design.md`、`high-level-design.md`、`requirements.md`、`nonfunctional-requirements.md`、`plan.md`、`stage-design-3/4.md`、`stage-plan-3.md`、票 11–14，并同时包含阶段 3 两工具合并的全部代码搬迁；删除 2 个旧原型）
- `40ccd18a`（2026-12-27 20:00:38 +0800）：`docs(xlsx-merge): 添加阶段 4 实施计划`（新增 `stage-plan-4.md`）
- `7db3e3d2`（2026-12-27 22:50:19 +0800）：`docs(xlsx-merge): 阶段计划标记阶段 1 至 4 已完成`（`plan.md` 一次性补标阶段 1–4 已完成）
- `e26cdaea`（2026-12-28 00:07:54 +0800）：`docs(xlsx-merge): 阶段 5 对比能力设计与实施计划`（**第 2 版 HLD**，同时改 `architecture-design.md`，新增 `stage-design-5.md`、`stage-plan-5.md`）
- `c3a15860`（2026-12-28 00:08:00 +0800）：`docs(xlsx-merge): 阶段计划标记阶段 5 已完成`
- `6060b860`（2026-12-28 10:15:58 +0800）：`feat(xlsx-merge): 阶段 6 bc 层数据 TSV 生成与解析`（**第 3 版 HLD**，同时入库 `stage-design-6.md`、`stage-plan-6.md` 与阶段 6 代码）
- `932d8a44`（2026-12-28 11:43:52 +0800）：`feat(xlsx-merge): 阶段 7 BC 桥接打开链与对比 / 合并两种模式`（**第 4 版 HLD**，同时改 `architecture-design.md`、`plan.md`，入库阶段 7 设计/计划/代码）
- `b729cb09`（2026-12-28 12:02:44 +0800）：`feat(xlsx-merge): 阶段 8 快速比较模式`（未改 HLD；改 `plan.md`：标阶段 7 完成、首次把测评移出阶段 8–10 开发范围，入库阶段 8 设计/计划/代码）
- `0cce579b`（2026-12-28 15:04:20 +0800）：`feat(xlsx-merge): 阶段 9 合并模式保存链`（**第 5 版 HLD**，同时改 `architecture-design.md`，入库阶段 9 设计/计划/代码）
- `b543f9c8`（2026-12-28 16:54:25 +0800）：`feat(xlsx-merge): 阶段 10 复制落成`（**第 6 版 HLD（当前版）**，同时改 `architecture-design.md`、`plan.md`、`requirements.md`，入库阶段 10 设计/计划/代码）
- `5c48b7c6`（2026-12-28 18:24:16 +0800）：`test(xlsx-merge): 阶段 11 测评补齐并同步断言`（仅改 `plan.md` 及测评相关代码/文档，未改 HLD）

未改 `.scratch`、但记录开发阶段代码提交的 commit：

- `dd3727cb`（2026-12-27 22:50:17 +0800）：`feat(xlsx-merge): 主键不能重复校验与内存统一校验`（阶段 4 代码提交，`plan.md` 记为 `dd3727cbd`）
- `7a2f01c8`（2026-12-28 00:07:56 +0800）：`feat(xlsx-merge): 对比能力公开函数与两侧对比校验`（阶段 5 代码提交，`plan.md` 记为 `7a2f01c8d`）
- `9f21e7a0`（reflog，2026-12-27 12:59:10 +0800）：`pull --tags origin master: Merge made by the 'ort' strategy`（解释一批文件 mtime 为 12-27 12:59:10 的原因）
- `5faa927f`（reflog，2026-12-28 09:30:09 +0800）：`pull --tags origin master: Fast-forward`（解释 `stage-design-5.md` / `stage-plan-5.md` mtime 同为 12-28 09:30:09.793 的原因；这两个文件内容自 `e26cdaea` 后未再改）

## 2. `C:\Study\work\.scratch\xlsx-merge-compare\` 当前工作区文件（内容等于 `5c48b7c6` 提交态）

- `C:\Study\work\.scratch\xlsx-merge-compare\map.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\requirements.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\nonfunctional-requirements.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\architecture-design.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\high-level-design.md`（访问日期 2026-12-28；行号引用按当前磁盘 666 行版本）
- `C:\Study\work\.scratch\xlsx-merge-compare\plan.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\01-bc-excel-merge-capability-audit.md`（访问日期 2026-12-28；用于历史版本比对的 commit 为 `eed62450` 与 `19f09ed3`）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\02-compare-surface-and-output.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\03-compare-key-and-default-primary-key.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\04-header-rows-in-display.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\05-value-comparison.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\06-bc-reference-and-bundle.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\07-compare-output-json-and-error-codes.md`（访问日期 2026-12-28；历史版本 `eed62450`）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\08-compare-module-layout.md`（访问日期 2026-12-28；历史版本 `eed62450`）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\09-pointer-variants-simplification.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\10-data-tsv-export-interface.md`（访问日期 2026-12-28；历史版本 `eed62450`）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\11-merge-two-tools-into-one.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\12-merge-editable-side.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\13-primary-key-uniqueness-validation.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\issues\14-tsv-ownership.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-design-3.md`（访问日期 2026-12-28；自 `19f09ed3` 后未改）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-design-4.md`（访问日期 2026-12-28；自 `19f09ed3` 后未改）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-design-5.md`（访问日期 2026-12-28；自 `e26cdaea` 后未改）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-design-6.md`（访问日期 2026-12-28；自 `6060b860` 后未改）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-design-7.md`（访问日期 2026-12-28；自 `932d8a44` 后未改）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-design-8.md`（访问日期 2026-12-28；自 `b729cb09` 后未改）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-design-9.md`（访问日期 2026-12-28；自 `0cce579b` 后未改）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-design-10.md`（访问日期 2026-12-28；自 `b543f9c8` 后未改）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-plan-3.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-plan-4.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-plan-5.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-plan-6.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-plan-7.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-plan-8.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-plan-9.md`（访问日期 2026-12-28）
- `C:\Study\work\.scratch\xlsx-merge-compare\stages\stage-plan-10.md`（访问日期 2026-12-28）

另对 `prototype/` 下 6 个 `.html` 做了存在性与大小/mtime 清点（内容仅作原型名称引用，未逐行分析）。

## 3. 补充只读来源（在 `.scratch/xlsx-merge-compare` 目录之外、`C:\Study\work` 之内）

以下属于本次需求的 SDD 实施台账（ledger），目录中只残存阶段 6、7、8 三份，用于核对实施期是否有回改高层设计的裁决：

- `C:\Study\work\.superpowers\sdd\stage-plan-6\progress.md`（mtime 2026-12-28 10:10:29；访问日期 2026-12-28，全文 32 行已读）
- `C:\Study\work\.superpowers\sdd\stage-plan-7\progress.md`（mtime 2026-12-28 11:43:01；访问日期 2026-12-28，前 40 行已读）
- `C:\Study\work\.superpowers\sdd\stage-plan-8\progress.md`（mtime 2026-12-28 12:01:50；访问日期 2026-12-28，已按 Ruling/高层 检索）

## 4. 机制解释用参照（`C:\Study\shared-skills` 本仓库规则文件与提交，非需求目录证据）

用于解释「为什么详细设计发现问题必须回改冻结的高层设计」「为什么退回 draft」「判据 1/判据 14 指什么」：

- `C:\Study\shared-skills\plugin\skills\detailed-design\references\criteria.md`（访问日期 2026-12-28；判据 1 第 9–11 行、判据 2 第 13–15 行）
- `C:\Study\shared-skills\plugin\skills\high-level-design\references\criteria.md`（访问日期 2026-12-28；判据 4 第 25–27 行、判据 5 第 29–31 行、判据 12 第 65–67 行、判据 13 第 69–71 行、判据 14 第 73–75 行；该文件最后一次修改是 `b96fd7d`，2026-12-26 21:42:04）
- `C:\Study\shared-skills\plugin\skills\coding-workflow\SKILL.md`（访问日期 2026-12-28；同时用 `git show 8905691:plugin/skills/coding-workflow/SKILL.md` 核对需求运行当时（2026-12-27 19:25 版本）的第 4 节第 6、8 条与第 5 节状态规则，二者关于退回 `needs-info` / `draft`、重走检查与批准、不加版本标记的规定一致）
- `shared-skills` 提交 `0a4e6e9`（2026-12-28 17:49:29，`docs(coding-workflow): skill-judge 改为改动后的后置阶段并新增每阶段提交规则`）、`385be46`（2026-12-28 17:21:04，`划清开发阶段与测评阶段边界`）、`3100e49`（2026-12-28 18:35:52，`阶段拆分改为按改动结果判`）——仅作「规则后续变化」旁证，不计入需求目录内证据。
