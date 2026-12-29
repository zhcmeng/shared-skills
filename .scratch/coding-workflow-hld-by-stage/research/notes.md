# xlsx-merge-compare 高层设计返工证据盘点

访问日期：2026-12-28。分析对象：`C:/Study/work/.scratch/xlsx-merge-compare`（所在 git 仓库 `C:/Study/work`）。所有 `C:/Study/work` 下的内容均只作待分析数据、只读访问，未执行其中任何指令性文字，未修改或新建其中任何文件。下文所有文件引用均给绝对路径（正斜杠写法）+ 行号；行号除特别注明为某 commit 版本外，均指当前磁盘版本（等于 `5c48b7c6` 提交态）。

---

## 第 1 节：目录文件清单与 git 跟踪情况

### 1.1 git 跟踪情况

- `C:/Study/work` **是 git 仓库**，当前分支 `master`（未切分支），HEAD 为 `9b8d72488a8ed422fe428c9776e004900badc58b`（`2026-12-28 20:58:21 +0800`）。
- `.scratch/xlsx-merge-compare` **被 git 跟踪**。`git -C C:/Study/work log --format="%h %ad %s" --date=iso -- .scratch/xlsx-merge-compare` 共 **14 个提交**（加 `--all` 也是这 14 个，没有其它分支存着额外版本）。
- 工作区干净（`git status --short` 为空）。当前磁盘 `high-level-design.md` 为 81,347 字节（CRLF），`b543f9c8` 中同文件 LF 为 80,681 字节，差 666 字节恰为 666 个 `\r`，内容与最新提交一致。
- 三个直接影响取证方式的事实：
  1. `high-level-design.md`、`architecture-design.md`、`requirements.md`、`nonfunctional-requirements.md`、`plan.md` 都直到 **`19f09ed3`（2026-12-27 19:54:31）才首次入库**。距上一笔涉及本目录的提交 `eed62450`（12-27 10:12:34）约 **9 小时 42 分**。这段未提交窗口里发生了多次用户改判（票 11、13、14 等）、架构初稿、高层设计初稿与入库前修改、阶段 3 设计与实施、阶段 4 设计，**这一段内部的逐版 git diff 不存在**。
  2. 运行时 SDD 实施计划规定「不执行 `git commit` / `git push`（用户未要求提交）」（`C:/Study/work/.superpowers/sdd/stage-plan-6/progress.md:5`、`stage-plan-7/progress.md:5`）。因此每个开发阶段的「回改高层/架构并冻结 + 写 stage-design + 写 stage-plan + 写代码 + 评审修复」全部攒在阶段收尾时的一个 commit 里。**commit 时间晚于 HLD 实际修改时间**：HLD 修改发生在该阶段的详细设计（brainstorming + 判据核对）环节、写代码之前（各 `stage-design-N.md` 有明文）。
  3. mtime 有批量刷新：reflog 显示本机于 `2026-12-27 12:59:10` 执行 `pull --tags origin master`（merge，`9f21e7a0`）、于 `2026-12-28 09:30:09` 执行 `pull --tags origin master`（Fast-forward，`5faa927f`）。因此 `stage-design-5.md` 与 `stage-plan-5.md` 的 mtime 精确到微秒相同（`2026-12-28 09:30:09.793320600`），但 `git log` 证明它们自 `e26cdaea` 后内容未变。下文时间线以 git commit 时间、reflog 与文档内自述日期为准，mtime 只作旁证。

### 1.2 完整文件清单（当前磁盘共 42 个文件）

根目录与子目录本身 mtime：目录根 `2026-12-28 18:20:47.431`、`issues/` `2026-12-27 18:14:20.972`、`prototype/` `2026-12-27 17:04:10.382`、`stages/` `2026-12-28 16:52:49.515`。
下列文件全部位于绝对目录 `C:/Study/work/.scratch/xlsx-merge-compare/` 下（表内「相对路径」拼上该目录即完整绝对路径）：

| 相对路径（绝对目录 `C:/Study/work/.scratch/xlsx-merge-compare/`） | 字节数 | 最后修改时间（mtime） | 备注 |
|:---|---:|:---|:---|
| `architecture-design.md` | 32,889 | 2026-12-28 16:08:03.214 | 跟踪；`19f09ed3` 首次入库，后在 `e26cdaea`、`932d8a44`、`0cce579b`、`b543f9c8` 共改 4 次 |
| `high-level-design.md` | 81,347 | 2026-12-28 16:21:28.244 | 跟踪；`19f09ed3` 首次入库（642 行），后改 5 次（共 6 个提交版本） |
| `map.md` | 10,877 | 2026-12-27 18:14:18.117 | 跟踪；`7d94cadc`、`eed62450`、`19f09ed3` 共 3 个版本 |
| `nonfunctional-requirements.md` | 2,288 | 2026-12-27 17:35:14.968 | 跟踪；仅 `19f09ed3` 入库一次，此后从未修改（Status 始终 `ready`） |
| `plan.md` | 34,841 | 2026-12-28 18:20:47.411 | 跟踪；`19f09ed3` 首次入库（300 行），后在 `7db3e3d2`、`c3a15860`、`932d8a44`、`b729cb09`、`b543f9c8`、`5c48b7c6` 改 6 次 |
| `requirements.md` | 25,746 | 2026-12-28 16:02:43.293 | 跟踪；`19f09ed3` 首次入库，仅 `b543f9c8` 改 1 次（3A 口径，Status 始终 `ready`） |
| `issues/01-bc-excel-merge-capability-audit.md` | 45,750 | 2026-12-27 17:10:54.513 | 跟踪；`7d94cadc` A，`eed62450` M，`19f09ed3` M |
| `issues/02-compare-surface-and-output.md` | 1,851 | 2026-12-27 17:16:37.441 | 跟踪；`3e9912b6` A，`eed62450` M，`19f09ed3` M |
| `issues/03-compare-key-and-default-primary-key.md` | 1,235 | 2026-12-26 09:12:45.769 | 跟踪；`3e9912b6` A，此后未改 |
| `issues/04-header-rows-in-display.md` | 855 | 2026-12-25 21:42:22.834 | 跟踪；`3e9912b6` A，此后未改（mtime 早于首次入库，属未提交期痕迹） |
| `issues/05-value-comparison.md` | 825 | 2026-12-27 12:59:10.883 | 跟踪；`3e9912b6` A，`eed62450` M（mtime 受 12:59 pull 刷新） |
| `issues/06-bc-reference-and-bundle.md` | 2,293 | 2026-12-27 12:59:10.884 | 跟踪；`3e9912b6` A，`eed62450` M（mtime 受 pull 刷新）；后被票 11 取消配置方案 |
| `issues/07-compare-output-json-and-error-codes.md` | 3,070 | 2026-12-27 17:16:33.371 | 跟踪；`eed62450` A，`19f09ed3` M |
| `issues/08-compare-module-layout.md` | 2,403 | 2026-12-27 17:16:42.490 | 跟踪；`eed62450` A，`19f09ed3` M |
| `issues/09-pointer-variants-simplification.md` | 7,964 | 2026-12-27 12:59:10.886 | 跟踪；`eed62450` A（mtime 受 pull 刷新），此后未改 |
| `issues/10-data-tsv-export-interface.md` | 3,066 | 2026-12-27 18:14:20.296 | 跟踪；`eed62450` A，`19f09ed3` M（按票 14 改判） |
| `issues/11-merge-two-tools-into-one.md` | 4,730 | 2026-12-27 17:16:44.891 | 跟踪；`19f09ed3` A |
| `issues/12-merge-editable-side.md` | 14,808 | 2026-12-27 17:25:38.699 | 跟踪；`19f09ed3` A |
| `issues/13-primary-key-uniqueness-validation.md` | 10,721 | 2026-12-27 18:14:20.963 | 跟踪；`19f09ed3` A |
| `issues/14-tsv-ownership.md` | 2,883 | 2026-12-27 18:14:14.773 | 跟踪；`19f09ed3` A（TSV 归属改判） |
| `prototype/blank-side-materialize.html` | 26,856 | 2026-12-27 16:53:55.494 | 跟踪；`19f09ed3` A |
| `prototype/other-save-rejections.html` | 18,508 | 2026-12-27 17:04:10.356 | 跟踪；`19f09ed3` A |
| `prototype/pointer-mapping.html` | 40,986 | 2026-12-27 12:59:10.889 | 跟踪；`eed62450` A（mtime 受 pull 刷新） |
| `prototype/primary-key-uniqueness-validation.html` | 22,655 | 2026-12-27 16:39:19.371 | 跟踪；`19f09ed3` A |
| `prototype/row-order-guard.html` | 15,711 | 2026-12-27 16:10:07.190 | 跟踪；`19f09ed3` A（行序守卫后来作废，改为允许 reorderRows） |
| `prototype/save-patch-algorithm.html` | 50,861 | 2026-12-27 15:57:34.128 | 跟踪；`3e9912b6` A，`19f09ed3` M |
| `stages/stage-design-3.md` | 59,831 | 2026-12-27 19:11:11.922 | 跟踪；仅 `19f09ed3` A，此后未改 |
| `stages/stage-design-4.md` | 54,874 | 2026-12-27 19:53:21.201 | 跟踪；仅 `19f09ed3` A，此后未改 |
| `stages/stage-design-5.md` | 60,886 | 2026-12-28 09:30:09.793 | 跟踪；仅 `e26cdaea` A，此后未改（mtime 被 09:30 pull 刷新） |
| `stages/stage-design-6.md` | 45,840 | 2026-12-28 09:52:40.173 | 跟踪；仅 `6060b860` A，此后未改 |
| `stages/stage-design-7.md` | 97,461 | 2026-12-28 11:07:08.591 | 跟踪；仅 `932d8a44` A，此后未改 |
| `stages/stage-design-8.md` | 20,507 | 2026-12-28 12:01:18.522 | 跟踪；仅 `b729cb09` A，此后未改 |
| `stages/stage-design-9.md` | 81,317 | 2026-12-28 14:43:03.750 | 跟踪；仅 `0cce579b` A，此后未改 |
| `stages/stage-design-10.md` | 127,911 | 2026-12-28 16:52:40.832 | 跟踪；仅 `b543f9c8` A，此后未改 |
| `stages/stage-plan-3.md` | 26,971 | 2026-12-27 19:14:19.722 | 跟踪；仅 `19f09ed3` A，此后未改 |
| `stages/stage-plan-4.md` | 48,193 | 2026-12-27 19:59:49.890 | 跟踪；仅 `40ccd18a` A，此后未改 |
| `stages/stage-plan-5.md` | 68,694 | 2026-12-28 09:30:09.793 | 跟踪；仅 `e26cdaea` A，此后未改（mtime 被 pull 刷新） |
| `stages/stage-plan-6.md` | 32,263 | 2026-12-28 09:56:01.237 | 跟踪；仅 `6060b860` A，此后未改 |
| `stages/stage-plan-7.md` | 48,204 | 2026-12-28 11:13:15.207 | 跟踪；仅 `932d8a44` A，此后未改 |
| `stages/stage-plan-8.md` | 21,540 | 2026-12-28 12:01:46.660 | 跟踪；仅 `b729cb09` A，此后未改 |
| `stages/stage-plan-9.md` | 65,276 | 2026-12-28 14:43:32.482 | 跟踪；仅 `0cce579b` A，此后未改（内容含「执行后评审补登」回填，见第 2 节说明） |
| `stages/stage-plan-10.md` | 111,986 | 2026-12-28 16:52:49.507 | 跟踪；仅 `b543f9c8` A，此后未改 |

补充：git 历史里还短暂存在过 `prototype/save-rejections-cases.html` 与 `prototype/virtual-column-cases.html`（`3e9912b6` 新增、`19f09ed3` 删除），当前磁盘已无。`stages/` 下只有 `stage-design-3` 至 `10` 与 `stage-plan-3` 至 `10`，没有 1、2 号——因为 `plan.md` 里阶段 1、2 分别是架构设计、高层设计，直接产出 `architecture-design.md` 与 `high-level-design.md`（`C:/Study/work/.scratch/xlsx-merge-compare/plan.md:20,48`）。

### 1.3 提交时间线简表（触及本目录的 14 个提交 + 2 个关键代码提交 + 2 次 pull）

| 时间（commit date，均 +0800） | commit | 类型/说明 | 对 `high-level-design.md` 的动作 |
|:---|:---|:---|:---|
| 2026-12-26 22:01:03 | `7d94cadc` | 归档 `map.md`、票 01 | 未涉及（尚不存在） |
| 2026-12-26 22:01:36 | `3e9912b6` | 归档票 02–06 与 3 个原型 | 未涉及 |
| 2026-12-27 10:12:34 | `eed62450` | 改票 01/02/05/06，新增票 07–10 与指针原型 | 未涉及 |
| 2026-12-27 12:59:10 | `9f21e7a0`（reflog） | `pull --tags origin master` merge | 刷新部分文件 mtime |
| **2026-12-27 19:54:31** | **`19f09ed3`** | **首次入库全部全局文档、票 11–14、`plan.md`、阶段 3 设计/计划/代码实施、阶段 4 设计** | **A（初稿可见版：642 行、7 场景、Status: frozen）** |
| 2026-12-27 20:00:38 | `40ccd18a` | 添加 `stage-plan-4.md` | 未改 |
| 2026-12-27 22:50:17 | `dd3727cb` | 阶段 4 代码提交（未动 `.scratch`） | 未改 |
| 2026-12-27 22:50:19 | `7db3e3d2` | `plan.md` 一次性标阶段 1–4 已完成（阶段 1/2/3 记提交 `19f09ed32`） | 未改 |
| **2026-12-28 00:07:54** | **`e26cdaea`** | 阶段 5 设计与实施计划提交（同时改 `architecture-design.md`） | **M（第 2 版，649 行）** |
| 2026-12-28 00:07:56 | `7a2f01c8` | 阶段 5 代码提交（晚 2 秒） | 未改 |
| 2026-12-28 00:08:00 | `c3a15860` | `plan.md` 标阶段 5 已完成 | 未改 |
| 2026-12-28 09:30:09 | `5faa927f`（reflog） | `pull --tags origin master` Fast-forward（拉入 `dd3727cb`/`e26cdaea` 等已推远端提交） | 未改内容，刷新部分 mtime |
| **2026-12-28 10:15:58** | **`6060b860`** | 阶段 6 设计/计划/代码与 HLD 同提交 | **M（第 3 版，650 行）** |
| **2026-12-28 11:43:52** | **`932d8a44`** | 阶段 7 设计/计划/代码与 HLD、架构、`plan.md` 同提交 | **M（第 4 版，650 行）** |
| 2026-12-28 12:02:44 | `b729cb09` | 阶段 8 设计/计划/代码提交；`plan.md` 标阶段 7 完成并首次移出测评范围 | 未改（场景 4 不一致延后到下一提交才改） |
| **2026-12-28 15:04:20** | **`0cce579b`** | 阶段 9 设计/计划/代码与 HLD、架构同提交 | **M（第 5 版，651 行）** |
| **2026-12-28 16:54:25** | **`b543f9c8`** | 阶段 10 设计/计划/代码与 HLD、架构、`requirements.md`、`plan.md` 同提交 | **M（第 6 版即当前版，666 行）** |
| 2026-12-28 18:24:16 | `5c48b7c6` | 阶段 11 测评补齐（`plan.md` 标阶段 11 完成） | 未改 |

`high-level-design.md` 的 `Status` 行在全部 6 个入库版本中**都写的是 `frozen`**（第 3 行）。中间退回 `draft` 的过程发生在工作树内、恢复 `frozen` 后才提交，因此 git 的 `Status` 快照看不到退回动作，只能靠 `stage-design-*.md` 的文字记录还原。

---

## 第 2 节：重建的时间线

### 阶段 0：前置基础与决策票阶段（12-22 至 12-27 10:12）

1. **既有工具与场景 5/6/7 的来源**：在 12-25 至 12-26 期间，`tools/xlsx-merge` 的三路合并（`xlsx_merge.py`）、独立校验（`xlsx_merge_check.py`）已存在，合法 sheet 页名单（`list_legal_sheets`、`xlsx_merge_sheets.py`）在 `631b05d5`（12-26 14:31:43）、`b5f2154b`（12-26 14:32:23）落地，原型/需求归档于 `.scratch` 下其它需求目录（`0432e4b3` 等）。这三个入口后来作为场景 5、6、7 被写进本需求的高层设计，但属于本需求的范围外既有行为（`C:/Study/work/.scratch/xlsx-merge-compare/requirements.md:51`：「不改三路合并入口与独立校验入口的现行行为（除票 13 新增的『主键不能重复』校验随通用校验在各入口生效带来的变化）」）。
2. **原始需求（wayfinder 地图）**：`C:/Study/work/.scratch/xlsx-merge-compare/map.md:10` 记需求原文：「`tools\xlsx-merge` 需要增加对比能力，按 `tools\bc-excel-merge` 的对比规则。检测、裁剪工作区等还是按前者，后者只作为对比规则。并且需要将后者改为引用前者，即只是做成前者和 bc 的桥接。」另加「bc-excel-merge 的能力也不要丢失，需要都列出来供我审核」。`map.md:15` 记 2026-12-26 用户定的原则：bc-excel-merge 只保留与 BC 打交道的部分，数据规则归 xlsx-merge。
3. **12-26 22:01 首批归档（`7d94cadc`、`3e9912b6`）**：`map.md` 与票 01（bc 能力审核）、票 02–06 入库。此时票 06 的方案还是「按 JSON 配置 `xlsx-merge.json` 找 xlsx-merge、分发包不带 xlsx-merge 模块」（`map.md:27`）。

### 阶段 A：未提交的需求改判与初稿写作窗口（12-27 10:12:34 之后 至 19:54:31 之前，git 无内部 diff）

这一窗口内的先后顺序由决策票 Comments、自述日期与入库前内容交叉还原（精确时分不可全部复原）：

4. **10:12（`eed62450`）**：票 07–10 入库。用户 2026-12-27 新增票 10「第 4 个对外接口：数据 TSV 导出」，并选 (b) 只出 Python 公开函数（`C:/Study/work/.scratch/xlsx-merge-compare/issues/10-data-tsv-export-interface.md:13,25`）。用户另改判取消对比命令行 `xlsx_compare.py` 与差异清单（票 07，`C:/Study/work/.scratch/xlsx-merge-compare/map.md:25,33`）。
5. **用户提出「两工具合二为一」（票 11）**：`C:/Study/work/.scratch/xlsx-merge-compare/map.md:16`「2026-12-27 用户提出：将 `tools/bc-excel-merge` 与 `tools/xlsx-merge` 合二为一」；票 11 取消票 06 刚定的 `xlsx-merge.json` 配置导入、分发包改带全部模块（`map.md:29`；`C:/Study/work/.scratch/xlsx-merge-compare/issues/11-merge-two-tools-into-one.md:28-29`）。票 11 文件 mtime `12-27 17:16:44`。
6. **用户提出「主键不能重复」（票 13）**：`C:/Study/work/.scratch/xlsx-merge-compare/issues/13-primary-key-uniqueness-validation.md:8`「来由（2026-12-27）：保存补丁原型……B2 卡……实测 xlsx-merge 校验不查主键重复、直接放行。用户用 wayfinder 提出方向：『xlsx-merge 校验里增加 sheet 中的主键不能重复』——即改 xlsx-merge 的校验本身，而不是让 bc-excel-merge 另加保存检查」。后果：票 01 的「同主键第 k 次配第 k 次」失效、`#25` 行序守卫作废改为 `reorderRows`（`map.md:30-31`），且范围外条款被改写（`issues/13:51`）。用户选 A 时已确认「原本含重复主键的 xlsx 在打开对比窗口、三路合并、独立校验都会被拒」（`issues/13:46`）。
7. **票 12 拍板合并模式可编辑侧**：用户选 (a) 沿用 2 栏 Table Compare、左 = theirs 只读、右 = mine 可编辑（`C:/Study/work/.scratch/xlsx-merge-compare/issues/12-merge-editable-side.md:61`、`map.md:36`；票 12 mtime `17:25:38`）。
8. **架构初稿与高层初稿写出后，用户审阅时提出「TSV 归属改判」（票 14）——直接改了高层设计**：
   - `C:/Study/work/.scratch/xlsx-merge-compare/issues/14-tsv-ownership.md:8`：「来由（2026-12-27）：**审阅架构设计 / 高层设计时，用户提出**「TSV 是给 BC 使用的，自然应该相关逻辑都放在 BC 这一侧，其实 xlsx-merge 都不应该处理 TSV」；讨论后用户确认「按这个方向走」。此前架构设计把关 TSV 相关的 `xlsx_tsv_codec.py`、`xlsx_data_tsv.py` 放在 xlsx-merge 根目录，把保存规则 `bcxlsx_patch.py`、`bcxlsx_materialize.py`、`bcxlsx_values.py` 放在 bc-excel-merge 子目录，两处都与票 10、票 01「规则归 xlsx-merge」不一致。」
   - `issues/14-tsv-ownership.md:14-17`：改判票 10（取消刚定的第 4 个接口）、TSV 转内存由 bc 做后调 xlsx 校验、「入参是内存模型与改后的网格结构化数据，不是 TSV 文本」、以及「**连带修改**：需求文档、GLOSSARY「数据 TSV」定义、架构设计、高层设计按本票改判；架构设计退回 `draft` 重走核对与批准」。票 14 mtime `18:14:14`，`nonfunctional-requirements.md` mtime `17:35:14`。
   - 即：高层设计在最初定稿（首次提交）**之前就已经经历了一次用户方向改判引起的连带修改**；但因未提交，这次修改前后的高层设计文本差异无法从 git 恢复。
9. **阶段 3 详细设计、实施与阶段 4 详细设计也在本窗口完成**：
   - `stage-design-3.md` mtime `19:11:11`、`stage-plan-3.md` mtime `19:14:19`；阶段 3 代码（目录搬迁）最终与 HLD 同挂在 `19f09ed3`。
   - `stage-design-4.md` mtime `19:53:21`（仅比 `19f09ed3` 早 1 分 10 秒），其中 `:23` 已写明发现初版高层步骤 7–8 与架构公开入口不一致（详见 Q2-A）。
   - `plan.md` 在 `19f09ed3` 首次入库时就有完整 11 个阶段（300 行），且阶段 1–11 标题全部未标完成——阶段计划与执行记录是滚动/补记写成的。

### 阶段 B：阶段 1–4 完成补记与阶段 5–11 开发过程（12-27 19:54 至 12-28 18:24）

10. **`19f09ed3`（12-27 19:54:31）**：混合大提交。首次入库 `architecture-design.md`（375 行）、`high-level-design.md`（642 行，7 场景，Status: frozen）、`requirements.md`（158 行，Status: ready）、`nonfunctional-requirements.md`（40 行，ready）、`plan.md`（300 行）、`stage-design-3/4.md`、`stage-plan-3.md`、票 11–14 与 4 个新原型；同时包含阶段 3「两工具合并」的全部代码搬迁（`tools/bc-excel-merge/` 移入 `tools/xlsx-merge/bc-excel-merge/`）。这 642 行版本就是 git 可见的「初稿」。
11. **`40ccd18a`（20:00:38）→ `dd3727cb`（22:50:17）→ `7db3e3d2`（22:50:19）**：先补交阶段 4 实施计划；22:50:17 提交阶段 4 代码（`dd3727cb`），2 秒后 `7db3e3d2` 在 `plan.md` 把阶段 1、2、3、4 **一次性全部标为已完成**，阶段 1（架构）、阶段 2（高层）、阶段 3（开发）三者的完成提交都记为 `19f09ed32`（`C:/Study/work/.scratch/xlsx-merge-compare/plan.md:18,46,74`），阶段 4 记为 `dd3727cbd`（`:103`）。说明阶段 1、2 的「冻结完成」与阶段 3 实施在计划记录层面是事后一起补记的。此间 HLD 未改。
12. **阶段 5（对比能力公开函数）：HLD 第 2 次版本，改场景 1 步骤 7–10 调用链**（实际修订写于 12-27 深夜，commit `e26cdaea` 于 `12-28 00:07:54`）：
    - `C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-5.md:3` 标注 `high-level-design.md`（frozen；`2026-12-27 修订场景 1 步骤 7–10`）；`:98` 记「A（选中，用户 2026-12-27 在方案选择中确定）……为此先把 `high-level-design.md` 场景 1 步骤 7–10 改成这一调用顺序，并在 `architecture-design.md` 补登公开校验入口 `validate_xlsx_pair`……两者都重走技术检查并经用户批准后冻结（已完成）」。
    - HLD 改动：步骤 7 由「`bcxlsx_open` 调 `xlsx_merge_validate`」改为「`bcxlsx_open` 调 `compare_workbooks(left_path, right_path, key_specs)`，由它内部调 `validate` 校验两份 xlsx」；`AlignmentResult` 增加 `ok`、`error_code`、`errors`、`sides`、`key_columns` 字段；同步改场景 1 步骤 15c 引用（「步骤 8 校验返回」→「步骤 10 对比结果带回」）、场景 1 失败流转表步骤号与处理人、跨场景持久化表键列记录行的步骤引用、场景清单场景 3 触发条件措辞，并在末尾新增「判据不适用项」表（判据 14 模式代价判不适用）。
    - `00:07:54` 提交 `e26cdaea`（HLD + 架构 + `stage-design-5` + `stage-plan-5`），2 秒后 `00:07:56` 提交阶段 5 代码 `7a2f01c8`，`00:08:00` `c3a15860` 在 `plan.md` 标阶段 5 已完成（`C:/Study/work/.scratch/xlsx-merge-compare/plan.md:127` 记 Final Review 有 1 项 Important 已修复）。
13. **阶段 6（bc 层数据 TSV 生成与解析）：HLD 第 3 次版本，改场景 1 步骤 12**（commit `6060b860`，`12-28 10:15:58`）：
    - 阶段 6 写详细设计时，详细设计的 `criteria-checker` 判据 1 核对出高层让 `bcxlsx_tsv.py` 返回缺表标记 `missing_sheet_flags` 不符合模块职责与数据产出边界（`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-6.md:85`：「修订前的『`bcxlsx_tsv.py` 返回缺表标记』已按 criteria-checker 判据 1 的不符合项改掉，本设计只返回数据 TSV 文本」）。
    - HLD 改动：仅场景 1 步骤 12 消息与文字（去掉返回值 `missing_sheet_flags`，增加 `:95` a 条「缺表标记由 `bcxlsx_open.py` 按对齐结果判定」）。
    - 实施期按规则不提交、留工作树（`C:/Study/work/.superpowers/sdd/stage-plan-6/progress.md:5`），评审包靠手工 `git diff` 生成且包含未提交的 `high-level-design.md`（`progress.md:11`）；实施期 Ruling 只动模块内部与测试（`progress.md:6,8,14-16`），没有再改 HLD。台账 mtime `10:10:29`，提交 `10:15:58` 一并包含 `high-level-design.md`、`stage-design-6.md`、`stage-plan-6.md` 与代码（`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-plan-6.md:489` 也列明提交清单含 `high-level-design.md`）。`plan.md` 的阶段 6 完成状态直到 `932d8a44`（阶段 7 提交）才补标。
14. **阶段 7（BC 桥接打开链与对比/合并两种模式）：HLD 第 4 次版本，改跨场景键列记录格式**（commit `932d8a44`，`12-28 11:43:52`）：
    - 用户 12-28 做两个决定：默认模式 = 默认对比（compare），工作簿路径存放 = 方案 A（`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-7.md:20`）。
    - HLD 改动：场景 1 步骤 15c、场景 2 步骤 2、场景 3 步骤 2 及跨场景持久化表「临时目录键列记录文件」行的字段从 `sheet`、`key_columns` 增为 **`workbook`、`sheet`、`key_columns`**（兼作工作簿关联记录）。
    - 同一提交还因判据 2 检查结果先改了 `architecture-design.md`（`stage-design-7.md:147` 记：依赖方向表、依赖图、跨模块抽象表、`install_session.py` 暴露面加 `settings_path` 等，「修订后重走技术检查与用户批准」）。`stage-design-7.md:18` 标「高层设计（2026-12-28 修订场景 1 步骤 15 c、场景 2 / 3 步骤 2 后 frozen）」。
    - 台账 mtime `11:43:01`，`11:43:52` 提交 `932d8a44`（HLD + 架构 + `plan.md` 标阶段 6 完成 + 阶段 7 全部产物）。实施台账里的 Ruling 均未改 HLD（见 Q2-D）。
15. **阶段 8（快速比较模式）：HLD 未改，但发生首次测评范围移出**（commit `b729cb09`，`12-28 12:02:44`）：
    - 阶段 8 详细设计声明「本设计不改任何一条上层约束；不需要回改 architecture-design 或 high-level-design」（`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-8.md:82`）。
    - **用户中途调整测评范围（第一次）**：`b729cb09` 的 `plan.md` diff 删除阶段 9、10「改哪些文件」里的 `docs/test-design/`，范围外新增「阶段 8 及后续开发阶段（阶段 9、10）不包含测评内容：不改 `docs/test-design/` 六份测评设计文档，其更新归阶段 11 测评阶段（用户 2026-12-28 决定）」（当前 `plan.md:321` 处的前身）。
    - 台账 mtime `12:01:50`，`12:02:44` 提交 `b729cb09`（补标阶段 7 完成）。`plan.md` 的阶段 8 完成标记留到了 `b543f9c8` 才补。
16. **阶段 9（合并模式保存链）：HLD 第 5 次版本，改保存入参、连续保存快照与回滚事务，并波及场景 3、4**（commit `0cce579b`，`12-28 15:04:20`）：
    - 用户 12-28 选定「保存后展示 TSV 的更新以改后的展示网格为形状」（`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-9.md:134`）；主键列改名用新列名（`:138`）。
    - `stage-design-9.md:501` 记：「本次需要的两处全局文档修订（architecture 的 `update_display_tsv` 与依赖、high-level 的键列记录更新与恢复）已回阶段 1、2 改完、通过核对并冻结」。`:114` 记「architecture-design 与 high-level-design 的本次修订已在 2026-12-28 重新检查并冻结」。
    - HLD 改动明细：
      - 场景 2：保存请求消息加参数 `sheet`（`high-level-design.md:176` 时序图与 `:203` 步骤 2c）；步骤 17a 新增展示 TSV 更新形状规则；步骤 19 改为同时更新数据 TSV 快照与主键改名时的 `key_columns`，19b 与事务表、失败表回滚范围扩为展示 TSV + 数据 TSV + 键列记录三份文件；
      - 场景 3（当时属阶段 10、**尚未开始详细设计**）：同步改了步骤 2（`sheet` 参数）与步骤 17a、19、事务边界表与失败流转表的回滚描述；
      - 场景 4：触发条件表与步骤 1 删掉「或调用方」（当前版为 `C:/Study/work/.scratch/xlsx-merge-compare/high-level-design.md:405` 与 `:429`），**但场景清单第 12 行未同步改**；
      - 跨场景：持久化表的数据 TSV、键列记录、`%s`/`%o` 三行读写方重写；跨阶段数据约束的「保存输入固定为……」一行扩成含快照滚动与展示形状的约束（当前 `high-level-design.md:654`）。
    - `15:04:20` 一次提交 HLD + 架构 + `stage-design-9.md` + `stage-plan-9.md` + 代码。注意 `stage-plan-9.md:23` 含「执行后评审补登至 17 个，见 ledger Final Ruling」字样，证明 `stage-plan-9.md` 入库版也已包含执行后回填。阶段 9 的 `plan.md` 完成标记同样留到 `b543f9c8` 补。阶段 9 的 SDD ledger 已被清理，不在 `.superpowers/sdd/` 中。
17. **阶段 10（复制落成）：HLD 第 6 次版本（最大一次改写），同时改 `requirements.md` 与架构、回改前两阶段已实施代码**（commit `b543f9c8`，`12-28 16:54:25`）：
    - 阶段 10 详细设计提出方案 A/B/C 与 1A/2A/3A 选项给用户，用户于 2026-12-28 选定方案 A（即 1A）并确认 4 项实现细节（`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-10.md:133,166-171`）、选定 3A 空侧展示口径（`:37,159`）、2A 目标表检查归 `apply_materialized_sheet`（`:117`）。
    - **明文记录退回状态与重审流程**：`stage-design-10.md:65`「已写进冻结的 `high-level-design.md` 场景 3 步骤 2、步骤 7 与持久化表对应行（**用户选 1A 后走退回 `draft` → 修改 → 一次 `criteria-checker` 核对处理 → 用户批准恢复 `frozen` 完成**）」；需求侧 `:161`「用户在核对需求修订时已确认恢复 `ready`」、`:541`「方案 A 分工、目标表检查归属与空侧展示口径均已先回全局文档修改并获批恢复 `frozen` / `ready` 后落进本设计」。
    - HLD 改动明细（`0cce579b..b543f9c8` diff：147 行变动，+108/−82 含其他文件，其中 HLD 净增 15 行至 666 行，92 条时序图消息）：
      - **场景 3 整条数据流重写**：时序图消息由 20 条增为 24 条、编号步骤由 23 步重排为 26 步；保存请求第 2 参数由「内容侧数据 TSV 文本 `content_data_tsv`」改为「mine 侧 `data_tsv_snapshot_path`」，键列改传 mine 侧 `key_columns` 并以其为空作分流条件（`high-level-design.md:293-298` 区段）；内容侧数据 TSV 与键列改由 `bcxlsx_save.py` 在保存锁内到同级 `a/` 目录读取（步骤 7）；新增先用 `validate_workspace_sheets` 整理内容侧工作区模型的步骤 10–11；`materialize_sheet`（步骤 12–13，含类型沿用与生成 `sheet_rows`）与 `apply_materialized_sheet`（步骤 14–15，含 D5/D6 目标表检查）职责重新划分；步骤 22 写临时文件并更新三份临时文件（含原本无 `.data.tsv` 时新建与回滚删除规则）；步骤 23–26 换文件与回传；事务边界表与失败与超时流转表全部按新步骤号重写（步骤 22、23–24、26 与 12–13、14–15、16–17 等新拆分行）。
      - **场景 2 补漏**：时序图补 `participant replace as bcxlsx_replace.py` 与 `20. 换文件请求`、`21. 换文件结果` 两条消息（当前 `high-level-design.md:174,193-194` 区段；原图从 18 直接跳到 22），步骤 19 补 `temp_workbook_path` 路径记号。
      - **场景 1 改展示口径（3A）**：步骤 13c 从「缺表侧与空表侧的两侧展示 TSV 都是 0 行空白占位」改为「一侧缺表或空表时，缺/空侧展示 TSV 为 0 行空白占位、另一侧有内容的表按其全部列与行正常生成展示 TSV（两侧都缺表或都空表时两侧都是 0 行空白占位）」（`high-level-design.md:99`）；跨场景持久化表展示 TSV 行（`:625`）与跨阶段数据约束展示 TSV 行（`:652`）同步改，`:652` 来源栏明写「（含 2026-12-28 空侧展示口径修订）」。
      - 跨场景持久化表与跨阶段约束同步写入场景 3 锁内读 `a/` 目录、复制落成后更新 `key_columns` 为内容侧主键列等读写关系（`:623-624,654`）。
    - **`requirements.md` 同步修改**（`0cce579b..b543f9c8` diff）：第 28 行「缺表 / 空表」、第 128 行「怎么算做完」、第 156 行「合并模式可编辑侧」验收三处改为 3A 口径；`Status` 行未在 diff 中出现，入库前后都是 `ready`（退回非 `ready` 发生在提交前工作树）。
    - **用户中途调整测评范围（第二次、扩大）**：`plan.md` 新增「开发阶段只保留 TDD……用户 2026-12-28 决定『只保留 TDD，其余测评相关一律移到测评环节』」（`C:/Study/work/.scratch/xlsx-merge-compare/plan.md:281`）与范围外「用户 2026-12-28 明确『将所有的测评相关的内容迁移到测评环节，开发环节一律不做测评』并选定『只保留 TDD』」（`:321`），把 `tests/run_tests.py`（TC 用例）的修改与运行也从开发阶段全部移到阶段 11，明确 `TC-298` 在阶段 10 后失败属预期（`:285`）。
    - **代码与测试层面回改前期成果**：修改阶段 7 交付的 `build_display_tsv`（`bcxlsx_table.py`）及其阶段 7 测试断言（`test_display_tsv.py` 3 处断言改期望，`test_bcxlsx_open.py` 的 `test_missing_sheet_hint` 断言由 0 字节改为 `> 0`，见 `stage-design-10.md:568,584-585`）；修改阶段 9 刚交付的 `bcxlsx_save.py`（+139/−...，该文件 stat 为 139 行变动）、`xlsx_save_apply.py`（88 行变动）。
    - `16:54:25` 提交 `b543f9c8`，其中 `plan.md` 补标阶段 8、9、10 为「（已完成）」，但阶段 10 结果引用块原文是「**> 未提交**；结果：复制落成接通……」（`plan.md:262,264`）——`> 未提交` 字样至今保留在已提交的 `plan.md` 里。
18. **阶段 11（测评）**：`82844320`（17:10:42，六份测评方案按新模板重写）、`6f55cbcc`（17:11:39）、`2e07298b` / `9c5f027b` / `d61f7553`（17:25–17:43 独立复查与覆盖率重算）至 `5c48b7c6`（18:24:16）。`C:/Study/work/.scratch/xlsx-merge-compare/plan.md:311` 记录最终补了上一轮 TC-298 的 3A 断言及 TC-308、TC-310、TC-311、TC-316、TC-319、TC-329、TC-331、TC-337、TC-340、TC-345 的断言，全量 unittest 682 项通过、`run_tests.py` 47 条通过；`plan.md` 标阶段 11 完成。HLD 与 `requirements.md` 未再改（`requirements.md` mtime 停在 `16:02:43`）。

> 旁证（来自 `shared-skills` 仓库 git log，非本需求目录内证据）：本需求刚收尾的 12-28 傍晚，`coding-workflow` 连续被修改：`385be46`（17:21:04，`划清开发阶段与测评阶段边界`）、`0a4e6e9`（17:49:29，`新增每阶段提交规则`：「每个阶段处理完后做一次本地 `git commit`：必须提交……本次需求 `.scratch/<effort>/` 下的……其它需求产物属于需求的一部分，不得遗漏」）、`3100e49`（18:35:52，`阶段拆分改为按改动结果判`）。这与本需求暴露出的「测评混入开发、多阶段/计划补记漏提交、按模块层切片返工」现象在时间上紧接，仅作背景参照。

---

## 第 3 节：Q1–Q4 逐条回答（附证据与缺口）

### Q1：`high-level-design.md` 最初一次性写了哪些场景？后面有没有新增、重写场景、改表字段 / 协议消息 / 事务边界？各发生在什么时间 / 哪个阶段？

**结论要点**：
- git 可见的最初版本是 `19f09ed3`（2026-12-27 19:54:31），642 行、7 个场景、`Status: frozen`。它在首次提交时就是一次给出的完整 7 场景高层设计（但其动笔初稿在当天 10:12–19:54 未提交窗口内已因票 14 改判被连带修改过一次）。
- 后续**没有新增或删除场景**（始终是同样 7 个场景，编号 1–7 未变），但**改了 5 轮**（对应 5 个后续 commit 版本），7 个场景中**前 4 个（场景 1、2、3、4）被修改过，场景 5、6、7 自初稿起一字未改**。改的内容覆盖协议消息与参数、`AlignmentResult` 返回字段、临时目录持久化文件字段（`.keys.json`）与读写方、保存快照滚动更新、事务边界与失败回滚表、跨场景持久化表与跨阶段数据约束。
- 各轮修改都发生在对应开发阶段的**详细设计环节**（在写该阶段代码之前先改高层并重新冻结，最后与代码一起提交），具体见下表。

初稿（`19f09ed3`）的 7 个场景（按 `19f09ed3` 行号；括号为当前版行号）：

| 场景 | 场景名 | 初稿行区间 / 当前行区间 | 后续是否被改 | 被哪些提交改 |
|:---|:---|:---|:---|:---|
| 场景清单 | 7 行场景表 | L5–16 / L5–16 | 是（仅场景 3 触发条件措辞 1 处） | `e26cdaea` |
| 场景 1 | 打开两份 xlsx（对比模式 / 合并模式） | L17–148（132 行）/ L17–150（134 行） | **大改 4 轮** | `e26cdaea`（阶段 5）、`6060b860`（阶段 6）、`932d8a44`（阶段 7）、`b543f9c8`（阶段 10） |
| 场景 2 | 合并模式保存 mine 的改动 | L149–266（118 行）/ L151–271（121 行） | **改了 3 轮** | `932d8a44`（阶段 7 预改步骤 2）、`0cce579b`（阶段 9 主改）、`b543f9c8`（阶段 10 补时序图漏项与步骤 19 记号） |
| 场景 3 | 合并模式复制落成 | L267–380（114 行）/ L272–398（127 行） | **改了 3 轮，末轮整条数据流重写** | `932d8a44`（阶段 7 预改步骤 2）、`0cce579b`（阶段 9 预改 17a/19 与事务失败表）、`b543f9c8`（阶段 10 全场景重写） |
| 场景 4 | 快速比较两份 xlsx | L381–441（61 行）/ L399–459（61 行） | **改了 1 轮（触发方收窄，且在阶段 8 已实施完之后）** | `0cce579b`（阶段 9 提交中回改） |
| 场景 5 | 三路合并 | L442–501（60 行）/ L460–519（60 行） | 从未改 | 无 |
| 场景 6 | 独立校验 | L502–547（46 行）/ L520–565（46 行） | 从未改 | 无 |
| 场景 7 | 合法 sheet 页名单 | L548–593（46 行）/ L566–611（46 行） | 从未改 | 无 |
| 跨场景 | 持久化 / 非功能约束的高层应对 / 跨阶段数据约束（后增判据不适用项） | L594–642（49 行）/ L612–666（55 行） | **改了 4 轮（5、7、9、10 阶段）** | 见下表 |

各轮修改明细（diff 均用 `git diff <prev> <commit> -- .scratch/xlsx-merge-compare/high-level-design.md` 核实）：

1. **`19f09ed3` → `e26cdaea`（2026-12-28 00:07:54，阶段 5「对比能力」设计与实施计划提交；HLD 上标注修订日 2026-12-27）**
   - 协议/数据流与返回结构：场景 1 时序图步骤 7–10 由 `open->>validate`（步骤 7 校验请求）→ `validate->>open`（步骤 8 校验结果）→ `open->>compare`（步骤 9 对齐请求）→ `compare->>open`（步骤 10 对齐结果 `sheet_pairs、column_maps、row_slots、unique_rows、unique_columns`），改为 `open->>compare`（步骤 7 对比请求 `left_path、right_path、key_specs`）→ `compare->>validate`（步骤 8 两侧校验请求）→ `validate->>compare`（步骤 9 两侧校验结果 `errors、sides、key_columns`）→ `compare->>open`（步骤 10 `AlignmentResult` 新增 `ok、error_code、errors、sides、key_columns` 并带回工作区模型）。正文步骤 7–10 同步重写并新增 `e.` 子条（当前版 `C:/Study/work/.scratch/xlsx-merge-compare/high-level-design.md:77-90`）。
   - 持久化表字段引用：场景 1 步骤 15c 与跨场景持久化表「临时目录键列记录文件」行由「步骤 8 校验返回的主键列」改为「步骤 10 对比结果带回的主键列」。
   - 失败流转表：场景 1 失败表两行合并改写（「步骤 7–8 配置错误……校验不通过」改为「步骤 7–9……由 `xlsx_merge_compare.py` 带回」；「步骤 9–14 对齐……失败」改「步骤 10–14」）。
   - 场景清单：场景 3 起点文字改写（「mine 侧缺表或空表的右栏展示 TSV 填了内容后保存」→「用户在 BC 合并模式右栏给缺表或空表的展示 TSV 填内容后保存」，当前 `:11`）。
   - 判据栏目补充：文末新增 `### 判据不适用项` 表（`| 只写意图，模式写代价 | 不适用 | 本文档没有出现模式名或风格名。 |`，当前 `high-level-design.md:662-666`）。此外同提交修改了 `architecture-design.md`（给 `xlsx_merge_validate.py` 暴露面补登 `validate_xlsx_pair` 并改依赖表/跨模块抽象表使用者名单）。

2. **`e26cdaea` → `6060b860`（2026-12-28 10:15:58，阶段 6「bc 层数据 TSV 生成与解析」提交）**
   - 协议消息参数：场景 1 时序图步骤 12 消息由「数据 TSV 文本（`data_tsv_by_sheet`、`missing_sheet_flags`）」改为「数据 TSV 文本（`data_tsv_by_sheet`）」（当前 `high-level-design.md:54`）；正文步骤 12 去掉返回 `missing_sheet_flags`，新增 `a.` 条写明「缺表标记（`missing_sheet_flags`）由 `bcxlsx_open.py` 按对齐结果（`sheet_pairs` 中为 `None` 的一侧、`key_columns` 中为 `None` 的侧）判定，不由 `bcxlsx_tsv.py` 返回」（当前 `:94-95`）。
   - 只改这 2 处，未动持久化表与事务表；`stage-design-6.md:85` 说明这是被 `criteria-checker` 判据 1 不符合项打回后改的。

3. **`6060b860` → `932d8a44`（2026-12-28 11:43:52，阶段 7「BC 桥接打开链与对比 / 合并两种模式」提交）**
   - **持久化文件字段变更（跨 3 个场景 + 跨场景表）**：「临时目录键列记录文件」（后定名 `<主干>.keys.json`）字段由 `sheet`、`key_columns` 改为 **`workbook`、`sheet`、`key_columns`**，含义增加「该侧工作簿绝对路径 `workbook`……兼作这份展示 TSV、数据 TSV 与该侧工作簿的关联记录」（当前 `high-level-design.md:104,624`）。
   - 同步改写场景 1 步骤 15 与 15c（`:101-104`）、场景 2 步骤 2a/2b（`:201-202`，mine 工作簿路径改从键列记录读出而非按命名约定定位）、场景 3 步骤 2a/2b（当时约 `:315-316`：由内容侧键列记录读 `key_columns`、mine 侧键列记录读 `workbook` 与 `sheet`）。
   - 未改事务表结构；同提交修改 `architecture-design.md`（37 行变动：`bcxlsx_open.py` 依赖去 `xlsx_merge_validate.py`、加 `install_session.py` 与 `settings_path`，`bcxlsx_session.py`/`bcxlsx_pair.py` 补依赖 `bcxlsx_lock.py`、`bcxlsx_replace.py` 等）。

4. **`932d8a44` → `0cce579b`（2026-12-28 15:04:20，阶段 9「合并模式保存链」提交）**
   - 协议参数与数据流：场景 2 保存请求消息参数增加 `sheet`（`edited_display_tsv、data_tsv_snapshot_path、key_columns、sheet、mine_workbook_path`），并明确读 `%s`（当前 `high-level-design.md:200-203`）；场景 3 步骤 2 同步加 `sheet`。
   - **展示与快照滚动规则（新规则）**：场景 2 新增 17a「新展示网格以改后的展示网格为形状……空槽位行、空名列保持为空；被删的行、列不再占槽位」（`high-level-design.md:233`）；步骤 19 由只「更新临时目录的展示 TSV 文件」改为同时更新**数据 TSV 文件（作为下一次保存的快照）与主键列改名时的键列记录 `key_columns`**（`:235`）。场景 3 同步加 17a 并扩写步骤 19（含 mine 侧原本没有数据 TSV 文件时新建写出）。
   - **事务边界改写**：场景 2、3 事务边界表「更新临时目录展示 TSV 文件」行扩为「更新临时目录展示 TSV 文件、数据 TSV 文件与键列记录文件」，一致性手段由只保留/恢复原展示 TSV 扩为保留/恢复**三份文件原文**（新建 `.data.tsv` 失败时删除）；「替换 mine 工作簿」与「一次保存整体」两行的生效内容与回滚补偿同步改写（当前 `high-level-design.md:251-255`及场景 3 对应区段）。
   - **失败与超时流转改写**：场景 2、3 失败表中「步骤 19 写临时工作簿或更新展示 TSV 失败」与「步骤 20–21 换文件……」两行的回滚补偿列同步扩为三份文件恢复。
   - **跨场景栏目改写**：持久化表改 3 行（数据 TSV 写方加 `bcxlsx_save.py` 保存后更新、读方改法、`%s`/`%o` 写方改为 Beyond Compare 5 写 `%s`、读方明确为 `xlsx_table_convert.py` 读 `%s` 提交等，当前 `:623,624,626`）；跨阶段数据约束「保存输入固定为……」一行大幅扩写并加原因「同一窗口可连续保存」（当前 `:654`）。
   - **回改已完成的场景 4**：场景 4 触发条件表触发方由「Beyond Compare 5 的快速比较命令或调用方调 `xlsx_quick_compare.py`」改为「Beyond Compare 5 的快速比较命令调 `xlsx_quick_compare.py`」，步骤 1 同步删「或调用方」（当前 `:405` 已删；但 `:12` 场景清单未删）。

5. **`0cce579b` → `b543f9c8`（2026-12-28 16:54:25，阶段 10「复制落成」提交）**
   - **场景 1 数据流口径改写**：步骤 13c 缺/空表展示由「两侧都是 0 行空白占位」改为 3A 口径（一侧缺/空时该侧空白、另一侧有内容正常生成全部列与行；两侧都缺/空才两侧空白）（`high-level-design.md:99`），跨场景持久化表展示 TSV 行（`:625`）与跨阶段数据约束展示 TSV 行（`:652`）同步改。
   - **场景 2 补时序图漏项**：补画 `replace` 参与者与步骤 20、21 两条换文件消息（原图 18 后直接跳 22），步骤 19 补 `temp_workbook_path`（`high-level-design.md:174,193-194,235` 附近）。
   - **场景 3 整条数据流、协议参数、事务边界、失败流转全面重写**：保存请求第 2 参数由 `content_data_tsv` 改为 `data_tsv_snapshot_path`（mine 侧快照路径），键列改传 mine 侧 `key_columns` 并作为普通保存/复制落成分流条件；内容侧文件读取从 converter 移到 `bcxlsx_save.py` 锁内读同级 `a/` 目录（新增步骤 7）；新增内容侧统一校验整理步骤 10–11；`materialize_sheet`（步骤 12–13）与 `apply_materialized_sheet`（步骤 14–15）职责重划；后续步骤由 18–23 重编号为 18–26（含步骤 22 写存储「不画进时序图」）；时序图消息由 20 条增至 24 条；事务边界表 5 行全部按新步骤号（22、22、23–24、26、22–24）重写；失败与超时流转表由 9 行数据行扩为 10 行，步骤区间与责任模块全改（如拆出「步骤 10–11 内容侧模型整理校验不通过」「步骤 12–13 复制落成规则被拒」「步骤 14–15 目标表状态被拒或应用落成内容失败」）。
   - **跨阶段数据约束与持久化表同步改**：跨阶段约束「保存输入固定为……」（`high-level-design.md:654`）加入复制落成数据 TSV 取内容侧快照的说明，并在「主键列改名时更新 `key_columns`」后补上「或复制落成成功时更新为内容侧主键列」；持久化表 `:623-624` 同步写入锁内读 `a/` 侧、复制落成更新键列等。

### Q2：返工或修正分别由什么触发？按 A–E 归类给出实例

#### A 类：后面开发阶段做详细设计时，发现前面高层设计的数据流 / 协议 / 事务 / 表结构做不到或要改（最主要、覆盖全部 5 轮后续修改）

这一类是本次需求 HLD 返工的主线。5 轮 HLD 修改全部发生在各开发阶段的详细设计（brainstorming + `criteria-checker` 判据核对）环节，没有任何一轮是空闲期重审改出来的。典型实例：

- **A-1（阶段 5 改场景 1 步骤 7–10：单路径校验语义与对比缺表冲突，且高层原写法与需求给定的公开函数形态冲突）**
  - 证据 1（做不到的原因）：`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-5.md:11`：「没有『两份 xlsx、共用一份 key』的校验入口：**单路径校验会把「`--key` 里写的表在这一份里找不到」报成 `KEY_INVALID`，而对比里只在一边有的表是合法的缺表**。本阶段在 `xlsx_merge_validate.py` 新增公开校验入口 `validate_xlsx_pair` 承担两侧校验。」
  - 证据 2（原高层方案与需求/完成判据冲突导致方案 B 被否）：`stage-design-5.md:99`：「**B（不选）**：保持高层步骤 7–10 原样，`compare_workbooks` 只吃已校验的两侧工作区模型与 key 列做纯对齐、不返回业务错误。**与需求『公开函数输入左、右两份 xlsx 与 `--key`』、阶段 5 完成判据与错误码清单不符**；选它就要改需求或另加一个公开校验入口（改架构对外暴露面）。」（需求原文见 `C:/Study/work/.scratch/xlsx-merge-compare/requirements.md:17`「Python 公开函数（左、右两份 xlsx，`--key`……）」。说明初稿 HLD 把打开入口画成先校验再传 `sides` 给对比，本身就没对上需求给定的公开函数入参。）
  - 证据 3（用户选 A 后先改 HLD 冻结）：`stage-design-5.md:98`：「A（选中，用户 2026-12-27 在方案选择中确定）……**为此先把 `high-level-design.md` 场景 1 步骤 7–10 改成这一调用顺序**，并在 `architecture-design.md` 补登公开校验入口 `validate_xlsx_pair`、更新依赖与跨模块抽象使用者名单，**两者都重走技术检查并经用户批准后冻结（已完成）**」。`stage-design-5.md:54` 随即在 Non-goals 里写「不改全局设计（`high-level-design.md` 场景 1 步骤 7–10 的修订已在阶段 2 完成并冻结，本设计不再改）」——这里的「已在阶段 2 完成」实际是回阶段 2 重开修订后完成，不是最初阶段 2 一次写成。
  - 前置预警：这个问题在**阶段 4 详细设计时（12-27 19:53）就已经被发现**，但当时选择不改：`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-4.md:23`「这里有一处高层设计与现行公开入口形态的不一致：高层步骤 7 写校验请求为 `left_path`、`right_path`、`key_specs`，步骤 8 返回两侧 `sides`；架构登记的公开校验入口只有单路径的 `validate_xlsx_file` 与三路径的 `validate_workbooks`……要等阶段 7 打开链设计时先回 `high-level-design.md` 对齐……本阶段不改高层设计，也不替阶段 7 决定组合方式」；`:82` 又重复「场景 1 的差异在阶段 7 设计前回 `high-level-design.md` 对齐」。结果没等到阶段 7，阶段 5 做对比模块设计时就先改了。

- **A-2（阶段 6 改场景 1 步骤 12：高层让数据 TSV 生成函数返回它产不出的 `missing_sheet_flags`，被详细设计判据 1 打回）**
  - 证据：`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-6.md:85`：「修订前的『`bcxlsx_tsv.py` 返回缺表标记』**已按 criteria-checker 判据 1 的不符合项改掉**，本设计只返回数据 TSV 文本。」
  - 为什么产不出：`stage-design-6.md:30`「缺表标记（`missing_sheet_flags`）由 `bcxlsx_open.py` 按对齐结果判定（高层设计场景 1 步骤 12，2026-12-28 修订），**不由本模块产出：缺表侧没有该侧的工作区模型，不调用 `render_data_tsv`**；空表侧有空白数据 TSV 文本、缺表侧没有，两者由此区分。」即高层设计让逐表纯函数 `render_data_tsv` 汇总返回缺表标记，但缺表侧根本没有输入模型、根本不会调它。
  - 触发环节说明：这是开发阶段派给详细设计的 `criteria-checker`（拿 `detailed-design` 判据核对 `stage-design-N.md` 与 HLD 的一致性）在详细设计阶段拦下的，属于「高层写的接口返回值与模块实际职责/产出对不上」。

- **A-3（阶段 7 改键列记录格式加 `workbook`：保存回调凭 `%o` 与命名约定找不到 mine 工作簿绝对路径，打开链设计倒逼改共享文件结构）**
  - 证据：`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-7.md:20`「用户 2026-12-28 的两个决定：默认模式 = 默认对比……；**工作簿路径存放 = 方案 A（键列记录加 `workbook` 字段，与 `sheet`、`key_columns` 一起）**」；`:167` 记对比方案取舍「再写一份只放工作簿路径的关联文件（多一个文件、多一处命名与清理），或把工作簿路径写进展示 TSV 文件头（会进入 BC 表格内容，破坏固定网格）」均不如加字段。
  - 定位约束：`stage-design-7.md:59`「场景 2 / 3 步骤 2 读键列记录与数据 TSV 的定位属于阶段 9；**本阶段只定下键列记录的内容与同主干命名，使阶段 9 能从展示 TSV 路径（`%o`）换后缀定位**」。而临时目录是 `%TEMP%\bcxlsx-<随机>\` 下的 `a/`、`b/` 子目录（`stage-design-7.md:155,350,436`），文件名主干又经过非法字符清洗、同名加 `-左`/`-右`，原高层步骤 2a「按临时目录命名约定定位……mine 工作簿路径」在阶段 7 落实具体布局时不够用，必须把 `workbook` 显式写进文件，于是连带改了场景 1、2、3 与持久化表。

- **A-4（阶段 9 改保存入参、快照滚动与事务恢复：连续保存、主键改名与展示更新在高层原设计里走不通）**
  - 证据：`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-9.md:138`「主键列改名后的主键列名：用补丁改名后的列名（选定）：`renameColumn` 把主键列 `from` 改成 `to` 时，统一校验的 `key_specs` 用 `to`，校验后才能通过（否则 `KEY_INVALID`），并且**保存成功后把键列记录的 `key_columns` 改成 `to`（否则下一次保存 `parse_data_tsv` 按旧列名找不到 key 列）**。原型 A15 允许改主键列的列名……替代（用打开时的旧列名校验）：A15 会被 `KEY_INVALID` 拒绝，与原型矛盾。不选。」
  - `stage-design-9.md:134-135`：展示 TSV 更新以改后网格为形状（2026-12-28 用户选定）；替代方案（保留保存前原槽位）被否因为「需要把保存补丁的列/行配对映射传给更新函数（改名时无法只凭原/改后网格判断），且换序、加行本来就会改变行序」。为此 `update_display_tsv` 与 `bcxlsx_table -> xlsx_sheet_model` 依赖要先回架构补登（`stage-design-9.md:99-100,501`），`high-level-design` 的键列记录更新与失败恢复也要先回阶段 2 改完冻结（`:501`）。
  - 结果：阶段 9 自己在详细设计里声明「本设计不改任何一条上层约束（architecture-design 与 high-level-design 的本次修订已在 2026-12-28 重新检查并冻结）」（`stage-design-9.md:114`）——这里的「不改」是指详细设计定稿后不再改，而它之前刚回阶段 1、2 改完冻结了一轮。

- **A-5（阶段 10 大改场景 3：原高层给复制落成的分工与架构边界、参数个数上限冲突，详细设计多方案推翻重来）**
  - 原高层（`19f09ed3` 至 `0cce579b` 版）场景 3 让 `xlsx_table_convert.py` 在调 `save_sheet` 前读好内容侧数据 TSV 文本 `content_data_tsv` 并作为参数传入。阶段 10 做详细设计时把它作为「方案 B」重新评估并否决：
  - `C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-10.md:140`：「**方案 B（未选）**：由 converter 读内容侧 `.data.tsv` 文本与内容侧 `key_columns`，作为参数传给 `save_sheet`……未选原因：(a) **违背 `architecture-design.md`「converter 只是协议入口、具体保存流程在 `bcxlsx_save.py`」的职责边界**，且要在阶段 9 刚落地的 converter 里加内容侧键列 JSON 定位、匹配 `sheet`、读快照与缺失处理；**(b) 若把内容侧 `key_columns` 放进第 3 参数，则与场景 2 第 3 参数（mine 键列）含义冲突，`save_sheet` 无法稳定分流**；(c) 若保持 `key_columns` 为 mine 键列再额外加传 `content_data_tsv` 与内容侧键列，**`save_sheet` 参数变成 7 个（超 4 需收参数对象，又会新增架构未登记的公开类型），且要改阶段 9 测试**……」
  - 选定方案 A 后回改高层并走完整退回流程（`stage-design-10.md:65`「退回 `draft` → 修改 → 一次 `criteria-checker` 核对处理 → 用户批准恢复 `frozen`」，原文见 C 类引用）；目标表检查（D5/D6）也从原高层步骤 10（`materialize_sheet`）挪到步骤 14（`apply_materialized_sheet`），连 `architecture-design.md` 的变化场景表也拆成两行重改（`git diff 0cce579b b543f9c8 -- architecture-design.md` 与 `stage-design-10.md:117`）。

- **机制层面的强制放大器（解释为什么「一点参数对不上」就会演变成高层返工）**：
  - 详细设计判据 1（`C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md:11`）：「这一步的输入和输出与高层设计里那一步是同一批数据……要用到高层那一步没有提供的数据，或要产出高层那一步没有产出的数据，才算不一致，**这时写明哪一处不一致、要回高层设计改什么**。」
  - 详细设计判据 2（同文件 `:15`）：「本设计要改其中任何一条时，**不在本设计里改：写明要改哪一份全局文档的哪一处，停下回对应阶段改全局文档、重新检查并冻结，再回来更新本设计**。」
  - 工作流状态规则（运行期 `shared-skills` `8905691` 版 `coding-workflow/SKILL.md` 第 169 行，与现行版第 163 行一致）：「**冻结内容要改，退回 `draft` 重走**……受影响的文档退回 `draft`，重新走技术检查与用户批准。不加版本标记。」
  - 这套规则组合使「高层提前写死了消息参数与持久化字段」和「详细设计判据 1/2 禁止偏离高层那一步的数据」正面相撞：一旦后面阶段发现接口参数或文件字段定得不合适，详细设计不允许自行变通，必须停下、回改冻结的高层（退回 `draft` → 改 → `criteria-checker` → 用户批准 `frozen`）、再回来改自己的详细设计。同时，由于禁止「版本标记」，每次改完 `Status` 又变回光秃秃的 `frozen`，表面看不出返工。

#### B 类：后面的改动改到跨场景共享的表 / 字段 / 协议消息 / 公共模块约束，牵连前面已写好的场景（高频伴随 A 类发生）

- **B-1：`.keys.json` 键列记录加 `workbook`（阶段 7 改文件格式，牵连场景 1、2、3 与跨场景持久化表）**
  - 证据：`git diff 6060b860 932d8a44 -- .scratch/xlsx-merge-compare/high-level-design.md` 显示同一字段改动同步落在场景 1 步骤 15c、场景 2 步骤 2b、场景 3 步骤 2b 和跨场景持久化表行（当前 `C:/Study/work/.scratch/xlsx-merge-compare/high-level-design.md:104,202,624`）。`stage-design-7.md:18` 明确把「场景 1 步骤 15 c、场景 2 / 3 步骤 2」并列为一次修订。
  - 跨阶段方向是「双向牵连」：阶段 7 写文件时定了格式，阶段 9 和阶段 10 读文件时又在 `:623-624` 反过来改了它的写方（加 `bcxlsx_save.py` 主键改名或复制落成时更新）与读方（加 `bcxlsx_save.py` 写前读原文用于恢复、锁内读 `a/` 侧取内容侧键列）。

- **B-2：数据 TSV 快照从「打开时写一次、之后只读」改成「每次保存后滚动更新」（阶段 9 改场景 2，直接牵连尚未开发的场景 3 的半成品高层）**
  - 证据：`git diff 932d8a44 0cce579b -- .scratch/xlsx-merge-compare/high-level-design.md` 中，场景 3（复制落成）的步骤 2、17a、19、事务边界表、失败流转表被阶段 9 一并改掉，尽管 `stage-design-10.md` 要到 14:43 之后才写出来（阶段 9 提交是 15:04，阶段 10 设计当时尚未定稿）。随后阶段 10 又把场景 3 的步骤 22（含新建 `.data.tsv` 与恢复规则）重改一遍（`high-level-design.md` 场景 3 区段）。

- **B-3：公共模块一处设计，牵动多个场景的数据流步骤**
  - `bcxlsx_tsv.py`（阶段 6）：一份模块同时承接 4 个场景的 8 处步骤——`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-6.md:25-28` 列出场景 1 步骤 11–12、场景 2 步骤 5–6 与 15–16、场景 3 步骤 7–8 与 15–16、场景 4 步骤 4–5 与 8–9。阶段 6 改它的返回约定时，场景 2、3、4 虽本次恰好兼容，但同属一个接口契约面。
  - `validate_workspace_sheets` 与判重（阶段 4）：`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-4.md:82` 列出「与场景 2、3 步骤 13–14、场景 4 步骤 2–3 / 6–7、场景 5 步骤 3–4、场景 6 步骤 2–3 的输入输出一致」。阶段 10 复制落成重写时又把它加进了场景 3 的内容侧整理步骤 10–11（改动了原先只有「落成后步骤 13–14 调一次校验」的设计）。
  - 同一 `save_sheet` 函数与公共写尾段被阶段 9、阶段 10 两个开发阶段先后实现：阶段 9 在 `bcxlsx_save.py` 写普通保存，阶段 10 又改 `bcxlsx_save.py`（139 行变动）把复制落成塞进去并「普通保存与复制落成共用同一段写临时文件/提交/恢复尾段」（`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-10.md:152-154`）。

#### C 类：用户中途提需求变更、追加功能或缩小/扩大范围，导致需求 / 高层退回重改

**（C-1）初稿首次提交前的用户改判潮（12-27 白天，发生在需求与高层写作/审阅窗口内；高层有连带修改记录，但退回态逐版 diff 因未提交不可见）**

- **用户提出 TSV 归属改判（票 14），直接改需求、架构、高层与票 10/13**：
  - `C:/Study/work/.scratch/xlsx-merge-compare/issues/14-tsv-ownership.md:8`（用户审阅架构/高层时提出）：「审阅架构设计 / 高层设计时，用户提出『TSV 是给 BC 使用的，自然应该相关逻辑都放在 BC 这一侧，其实 xlsx-merge 都不应该处理 TSV』……此前架构设计把关 TSV 相关的 `xlsx_tsv_codec.py`、`xlsx_data_tsv.py` 放在 xlsx-merge 根目录，把保存规则 `bcxlsx_patch.py`、`bcxlsx_materialize.py`、`bcxlsx_values.py` 放在 bc-excel-merge 子目录，两处都与票 10、票 01『规则归 xlsx-merge』不一致。」
  - `issues/14-tsv-ownership.md:17`：「**连带修改**：需求文档、GLOSSARY「数据 TSV」定义、架构设计、高层设计按本票改判；**架构设计退回 `draft` 重走核对与批准**。」`C:/Study/work/.scratch/xlsx-merge-compare/map.md:35` 同样记「架构设计、高层设计、需求文档、GLOSSARY 相应修改，架构设计退回 draft」。`:17` 只明文写了架构退回 `draft`，未逐字写高层退回 `draft`，但明确写了高层按本票改判。
  - 票 10 随之作废（`C:/Study/work/.scratch/xlsx-merge-compare/issues/10-data-tsv-export-interface.md:27`：「2026-12-27 按 TSV 归属改判改判：取消本票的『xlsx-merge 数据 TSV 导出公开函数』接口；数据 TSV 改由 bc 层从 xlsx-merge 的工作区模型生成文本并写进临时目录」）；票 13 也追记改判（`issues/13-primary-key-uniqueness-validation.md:57`：TSV 转内存改由 bc 执行后调 xlsx 校验）。这一条把需求范围（第 4 个接口取消）、模块归属、校验入口与保存入参（从 TSV 文本改为内存模型）全改了。

- **用户提出两工具合并、取消对比命令行、新增主键查重（均在 12-27 初稿定稿前后改变需求范围与设计前提）**：
  - 合并两工具改判引用与部署：`C:/Study/work/.scratch/xlsx-merge-compare/map.md:16,29`（「2026-12-27 用户提出：将 `tools/bc-excel-merge` 与 `tools/xlsx-merge` 合二为一」；「取消票 06 的 `xlsx-merge.json` 与模板」）。票 06 的配置导入方案是 12-26 刚写进 `map.md:27` 的，不到一天即被推翻。
  - 取消独立对比命令行与差异清单：`map.md:25,33`（「2026-12-27 用户改判：取消独立命令行 `xlsx_compare.py` 与差异清单」），范围外也随之新增「取消独立对比命令行 `xlsx_compare.py` 与差异清单（票 07）」（`C:/Study/work/.scratch/xlsx-merge-compare/requirements.md:55`）。
  - 追加「主键不能重复」通用校验：`C:/Study/work/.scratch/xlsx-merge-compare/issues/13-primary-key-uniqueness-validation.md:8,51`（用户用 wayfinder 提出），导致范围外从「不改现行校验」改写为允许票 13 例外（`issues/13:51`「Out of scope 两条相应改写（允许本票新增的校验）」）、三路合并与对比的「同主键第 k 次」配对失效、`#25` 行序守卫作废（`map.md:30-31`），并直接促成独立开发阶段 4 与场景 5/6/4/1/2/3 的校验约束。

**（C-2）开发阶段进行中的用户选择/变更，直接触发高层退回 `draft` 与需求修订**

- **3A 修订（空/缺表展示口径）与 1A/2A（复制落成分工与目标表检查）——用户拍板后，高层明文退回 `draft` 并恢复 `frozen`，需求核对后恢复 `ready`**：
  - 高层退回 `draft` 的原文证据：`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-10.md:65`「方案 A 的跨组件分工……已写进冻结的 `high-level-design.md` 场景 3 步骤 2、步骤 7 与持久化表对应行（**用户选 1A 后走退回 `draft` → 修改 → 一次 `criteria-checker` 核对处理 → 用户批准恢复 `frozen` 完成**）」。
  - 需求修订与恢复 `ready` 的原文证据：`stage-design-10.md:37`「`build_display_tsv`：按 **3A 口径（用户选定，已写入 `requirements.md` 第 28 行与 128 行、`high-level-design.md` 场景 1 步骤 13c 及跨阶段约束）** 改为……对比模式与合并模式统一按此显示（用户选 3A 时未要求区分模式，3A 推荐项即统一生效）」；`:161`「用户在**核对需求修订时已确认恢复 `ready`**」；`:541`「均已先回全局文档修改并获批恢复 `frozen` / `ready` 后落进本设计」。
  - 3A 改的是**已经冻结并实现完的需求与代码行为**：原需求与高层规定「缺表侧与空表侧的两侧展示 TSV 都是 0 行空白占位」（初稿 HLD 步骤 13c 与跨阶段约束），阶段 7 已按此实现 `build_display_tsv` 和测试；阶段 10 为了让复制落成时「左栏 theirs 有内容可供复制到右栏空白 mine」改成 3A，回头改了 `requirements.md` 第 28、128、156 行、HLD 场景 1 步骤 13c 和跨场景约束，并回头改了阶段 7 的 `bcxlsx_table.py` 与 `test_display_tsv.py` 3 处既有断言、`test_bcxlsx_open.py` 断言（`stage-design-10.md:484,568,585`），还造成既有测评用例 TC-298 预期失败、连同 6 份测评文档旧口径（TCOV-3、TM-1）留给阶段 11 返工（`C:/Study/work/.scratch/xlsx-merge-compare/plan.md:264,285,303-304`）。
  - 关于 `needs-info` 字样的严谨说明：目录中**没有**找到 `requirements.md` 明文写 `Status: needs-info` 或退回 `needs-info` 的记录（git 各版本第 5 行都是 `ready`）。`requirements-doc` 的状态两态由 `coding-workflow` 第 4 节第 8 条规定为 `needs-info` / `ready`（「出现缺口或需求变更时，受影响的那一份退回 `needs-info`……经用户核对后才能恢复 `ready`」，运行时 `8905691` 版 `SKILL.md:118`），因此「核对需求修订后恢复 `ready`」按规则对应的退回态是 `needs-info`，但文档里只写了「恢复 `ready`」未写「退回 `needs-info`」四字。`nonfunctional-requirements.md` 全程未改（git 仅 `19f09ed3` 一个版本）。

- **用户中途两次调整测评范围（扩大阶段 11 范围、收缩开发阶段自测范围）——改了 `plan.md`，未改高层设计**：
  - 第一次（阶段 8 提交 `b729cb09`，12:02:44）：`plan.md` 删除阶段 9、10 的 `docs/test-design/`，范围外加「阶段 8 及后续开发阶段（阶段 9、10）不包含测评内容……（用户 2026-12-28 决定）」（`git diff 932d8a44 b729cb09 -- .scratch/xlsx-merge-compare/plan.md`）。
  - 第二次（阶段 10 期间，随 `b543f9c8` 提交）：`C:/Study/work/.scratch/xlsx-merge-compare/plan.md:281`「这些测评内容全部移到阶段 11 测评环节（用户 2026-12-28 决定『只保留 TDD，其余测评相关一律移到测评环节』）」；`:321`「用户 2026-12-28 明确『将所有的测评相关的内容迁移到测评环节，开发环节一律不做测评』并选定『只保留 TDD』」。这次把 `tests/run_tests.py` 的 TC 修改也移出开发阶段，直接扩大了阶段 11 的工作（`plan.md:303`、`:311` 列出一长串要补改的 TC 断言）。此变更只改 `plan.md` 和后续测评产物，没有改 HLD。

- **缩小触发方范围：场景 4 快速比较删掉「或调用方」（原因未注明是用户决定还是模型对齐）**
  - 证据：`0cce579b` diff 将场景 4 触发条件由「Beyond Compare 5 的快速比较命令或调用方调 `xlsx_quick_compare.py`」改为「Beyond Compare 5 的快速比较命令调 `xlsx_quick_compare.py`」（当前 `C:/Study/work/.scratch/xlsx-merge-compare/high-level-design.md:405`），但场景清单 `:12` 仍保留「或调用方」。未找到用户要求改触发方的原话记录，归入「范围/口径收窄改动（触发者未明）」而非确证的用户需求变更。

#### D 类：实现中发现设计缺陷（代码层面的判据或 bug）停下回改设计，连带改高层设计

**结论：未找到 D 类（代码实施/测试/评审中发现缺陷并连带回改 `high-level-design.md`）的直接证据。** 查过的证据如下：

- 各阶段 Final Review 确实修过 Important/Critical，但都在本阶段代码与测试内部消化，未连带改 HLD：
  - `C:/Study/work/.scratch/xlsx-merge-compare/plan.md:127`（阶段 5：Final Review 1 项 Important 已修复新增 2 个测试）——阶段 5 的 HLD 修改在 `e26cdaea`（代码提交 `7a2f01c8` 前 2 秒）已作为详细设计成果入库，`stage-design-5.md:98` 明确 HLD 修订在详细设计方案选择后即完成冻结。
  - `plan.md:151`（阶段 6：Final Review 1 项 Important 与 1 项重判的 Important 已修复新增 4 个测试）——对应 SDD 台账 `C:/Study/work/.superpowers/sdd/stage-plan-6/progress.md:14-16`：修的是测试覆盖缺口与 `timedelta` 超范围抛 `OverflowError` 改捕获为 `ValueError`（在 `_decode_cell` 内改异常捕获），不涉及 HLD。
  - `plan.md:178`（阶段 7：3 项 Important 已修复新增 3 个 unittest）——对应 `C:/Study/work/.superpowers/sdd/stage-plan-7/progress.md:20-22`：三处全是补测试用例，「生产代码无需改（行为本就正确，测试直接通过）」，更未改 HLD。
  - `plan.md:233`（阶段 9：Final Review 的 Critical（错误码文本绕过校验）、2 项 Important 与全部 5 条 Minor 均已修复，另 1 项 Important（列物理顺序）裁决为维持原型 `applyOps` 行为并修正文档不变量表述）——`0cce579b` 的 `high-level-design.md` diff 全部是详细设计内容（接口 `sheet` 参数、17a 展示形状、快照更新与回滚、场景 4 触发方），没有「错误码文本绕过校验」对应的改动；`stage-design-9.md:114,501` 说明 HLD 与架构修订是在写详细设计时先回阶段 1、2 改完冻结的，实施期未再改 HLD（注：阶段 9 的 SDD ledger 已删，无法逐 Task 复核，但 HLD diff 内容与 `stage-design-9.md` 自述能对应上）。
- 实施期发现设计与实际不符时，处理机制是记 SDD ledger 的 `Ruling` 做内部最小调整，**不回改高层**：
  - 阶段 6 Task 1：`C:/Study/work/.superpowers/sdd/stage-plan-6/progress.md:6`「`_encode_cell(value)` 只接收值，而设计文档『输入不合法』表要求值类型错误的 `ValueError` 消息写明行号、列名与值的类型 — 新增内部助手 `_encode_line`……代价：多一个内部函数，**无对外影响**」。
  - 阶段 7 Task 2：`C:/Study/work/.superpowers/sdd/stage-plan-7/progress.md:8`「设计写 `csv.reader(...)` 默认 strict=False 下未闭合引号不报错，而判据 5 错误表达表……要求『引号没闭合 → ValueError』— 实现用 `strict=True`……代价：比宽松解析拒绝 `"x"y` 这类不规范写法」。仅改模块内解析参数，未回改高层。
  - 阶段 8 Final Rulings（`C:/Study/work/.superpowers/sdd/stage-plan-8/progress.md:10-20`）：如「数值 10 与 10.0 数据 TSV 文本不同判 1……设计已定」「隐藏工作表不在比较范围……沿用 xlsx-merge 工作区口径」，均按既定设计/口径接受，不改 HLD。
- 最接近的一处「细节缺陷修补」M1 也明确不改高层：`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-10.md:162-164`（首尾空白列名导致 `update_display_tsv` 报错）「做法：先按原字符串 `column` 在 `post_columns` 精确查找……不改签名、不新增私有函数、不改提示原文」、「属展示 TSV 生成模块内部的匹配细化，**不改高层『按写回后的数据刷新列名、表头与值』口径**」。它同样发生在阶段 10 详细设计阶段，而非编码中途。

#### E 类：高层设计自身写得庞大 / 粒度不合适 / 写得太细越界（写到 detailed-design 层）被要求返工精简或改判据

**结论：有「判据核对迫使修改 HLD」与「HLD 提前写死接口参数/字段导致粒度越界冲突」的确切证据，但没有找到「因高层设计太长或写得太细越界而被要求整体精简返工」或直接修改 HLD 判据文件的记录。** 细分如下：

- **有据可查的判据核对痕迹**：
  1. HLD 在首次入库后第一次修改（`e26cdaea`，阶段 5 提交）时补加了文末「判据不适用项」表（判据 14「只写意图，模式写代价」判「不适用」，当前 `C:/Study/work/.scratch/xlsx-merge-compare/high-level-design.md:662-666`）。初稿 `19f09ed3` 虽然已通过「技术检查与用户批准」（`plan.md:46`）并标 `frozen`，却没有这张判据总则要求的表（判据总则要求不适用项逐条写理由并用三列表格给出，`C:/Study/shared-skills/plugin/skills/high-level-design/references/criteria.md:3-5`），说明初稿的技术检查存在漏项，后面才补上。
  2. 阶段 6 的步骤 12 修改由详细设计的 `criteria-checker` 判据 1 不符合项触发（`stage-design-6.md:85`），属判据驱动的接口职责修正，但改的方向是改高层数据流去适配模块，不是精简高层篇幅。
- **粒度矛盾的结构性证据（高层提前写了本属于详细设计的接口参数，导致后面每调一次接口都要返工高层）**：
  - HLD 判据自身的张力：判据 4 要求「时序图的每条消息写明……承载它的字段名（至少一个，写在消息名后的括号里，即核心参数）」（`C:/Study/shared-skills/plugin/skills/high-level-design/references/criteria.md:27`），判据 12 要求写跨阶段数据约束（`:65-67`）；但判据 13 又规定「不写场景中单个模块的内部处理逻辑：**接口签名与参数**、模块内部的数据结构……（归 `detailed-design`）」（同文件 `:71`）。
  - 实际结果：HLD 在消息括号里写死了参数清单（如保存请求 5 个参数 `edited_display_tsv、data_tsv_snapshot_path、key_columns、sheet、mine_workbook_path`，`high-level-design.md:176`），在步骤里写死了临时文件定位方式（如 `stage-design-10.md:137` 引述高层步骤 7a 的「按临时目录 `b/`、`a/` 子目录命名约定到同级 `a/` 目录按 `"sheet"` 定位内容侧键列记录与快照」）。而详细设计判据又规定「参数超过 4 个触发拆分或写明理由」（`C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md:5`）。于是阶段 10 出现「按高层传 `content_data_tsv` 就会让 `save_sheet` 参数变 7 个超 4，且第 3 参数含义与场景 2 冲突」（`stage-design-10.md:140`）这种典型冲突——本质就是高层写了具体参数签名，详细设计按参数/职责判据一核算就得推翻重签，再回改高层。
  - 跨阶段约束栏写成数据流复述：`high-level-design.md:654`（「保存输入固定为……」一格）单行长度达 **477 个字符**，把普通保存与复制落成的快照来源、解析转换、三份临时文件更新、键列记录更新、展示 TSV 更新形状、被删行列槽位、只写 mine 等具体流程规则全塞进了「跨阶段数据约束」表，而判据 12 明文要求「写的是约束本身，不是数据流或表结构的复述」（`high-level-design/references/criteria.md:67`）。这是粒度膨胀的实例。
- **未发生改 HLD 判据文件本身**：`shared-skills` 中 `high-level-design/references/criteria.md` 最后一次提交是 `b96fd7d`（`2026-12-26 21:42:04`，`阶段 1/2 技术检查改用 criteria-checker 并统一判据核对`），在本需求动笔（12-27）**之前**。即本需求用的是 12-26 晚刚改版定型的 HLD 判据，本需求返工期间判据本身未再改；未找到因本需求返工而当场改判据或要求精简 HLD 的记录。

### Q3：高层设计体量有多大？评审（criteria-checker、用户）与后续阅读对负担有没有文字记录？

#### 体量量化（用脚本对 git blob 精确统计）

| 指标 | 初稿可见版 `19f09ed3`（2026-12-27 19:54） | 当前版 `b543f9c8`（磁盘同内容） |
|:---|---:|---:|
| 总行数 | 642 行 | 666 行 |
| 字节数（git LF / 磁盘 CRLF） | 69,636 字节（LF） | 80,681 字节（LF）/ 81,347 字节（CRLF） |
| 字符数（不含换行统计口径） | 未单独换算 | 全文约 45,245 个字符，其中非空白字符 39,796 个 |
| 场景数 | 7 个 | 7 个 |
| Markdown 表格数（按表头分隔行计） | 25 张 | 26 张 |
| Mermaid 时序图数（`sequenceDiagram` / ```` ```mermaid ````） | 7 张 / 7 个 mermaid 块 | 7 张 / 7 个 mermaid 块（无其它类型图） |
| 时序图箭头消息数（`->>`） | 86 条 | 92 条 |
| 编号步骤主行数（`^\d+\.\s`） | 97 行（不含 a./b./c. 子条） | 100 行（不含 a./b./c. 子条） |

结构密度：每个场景固定含 4 个三级小节（触发条件、数据流、事务边界、失败与超时流转）+ 时序图后的编号步骤与子条；每个场景占 3 张表（触发条件表、事务边界表、7 列的失败与超时流转宽表）加 1 张时序图。仅场景 1、2、3 三个场景就占 121–134 行/个、各含 20–24 条时序图消息。跨场景部分 55 行含 4 张表：持久化表（14 行存储条目，单行很长，如 `C:/Study/work/.scratch/xlsx-merge-compare/high-level-design.md:623,624` 的「写方」「读方」「表之间关系」单元格各塞有多段分工说明）、非功能约束的高层应对表、跨阶段数据约束表（8 条约束，`high-level-design.md:651-658`，其中第 654 行单格 477 字符）、判据不适用项表（`:664-666`）。

**模式代价栏目情况**：当前 HLD 每个场景下只有触发条件/数据流/事务边界/失败与超时流转 4 个小节，没有「模式代价」表；文末判据不适用项把判据 14（只写意图，模式写代价）整项判为「不适用」，依据为「本文档没有出现模式名或风格名」（`high-level-design.md:666`；全文检索确无「幂等」等模式名用词，重试约束写成「同一临时文件反复替换同一目标文件，成功即返回」）。

#### 评审与阅读负担的文字记录

1. **直接抱怨「高层设计太长 / 太庞大 / 读不完」的原话：未找到。** 用 `太长`、`庞大`、`篇幅`、`读不完`、`上下文`（只命中「上下文管理器」）等词全文检索了目录内全部 Markdown 文件，没有用户或 `criteria-checker` 写「高层设计太长/负担重」的文字记录。
2. **能看到评审返工机制反复运转的记录（每次改 HLD 都要重走完整检查与批准）**：
   - `C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-10.md:65`：「退回 `draft` → 修改 → 一次 `criteria-checker` 核对处理 → 用户批准恢复 `frozen`」。
   - `C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-5.md:98`：「两者都重走技术检查并经用户批准后冻结（已完成）」；`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-7.md:147`：「architecture-design 2026-12-28 按判据 2 的检查结果修订后重走技术检查与用户批准」；`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-9.md:114,501`：「已在 2026-12-28 重新检查并冻结」「已回阶段 1、2 改完、通过核对并冻结」。
   - 按 `stage-design` 头部注记与 `git log`，8 个开发阶段（阶段 3–10）中有 **5 个（5、6、7、9、10）**在详细设计时回改了 HLD 并重新冻结（占 62.5%）；另有 1 个（阶段 8）本阶段声明不改、但场景 4 文字在下一阶段提交中被回改；仅阶段 3 明确完全没碰 HLD（`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-3.md:33`「本阶段不需要改高层设计」），阶段 4 发现了不一致但推迟处理（`stage-design-4.md:23,82`）。
3. **后续阅读/承接负担与「改一漏一」的具体实例**：
   - **同一份 HLD 内部改了一处漏改另一处（至今存在的不一致）**：`C:/Study/work/.scratch/xlsx-merge-compare/high-level-design.md:12` 场景清单「快速比较两份 xlsx」起点仍写「**Beyond Compare 5 或调用方**请求快速比较两个 xlsx」，但同一文件 `:405`（场景 4 触发条件表）已在 `0cce579b` 中改成「**Beyond Compare 5 的快速比较命令**调 `xlsx_quick_compare.py`」（删掉了「或调用方」）。阶段 8 详细设计（`stage-design-8.md:7`）写的也是「调用方以快速比较比较两份 xlsx 时」，并在 `:82` 声明高层没问题——说明高层场景清单与场景 4 正文、详细设计三者之间已经出现口径漂移。
   - **初稿时序图与步骤脱节、评审没拦住，后期才发现补画**：场景 2 初稿及 `0cce579b` 之前版本的时序图画到第 18 步后直接跳到第 22 步（`save->>converter: 22`），漏了文字步骤里已有的第 20–21 步 `bcxlsx_replace.py` 换文件环节；直到阶段 10 才在 `b543f9c8` 补上参与者与两条消息（当前 `:174,193-194`）。阶段 9 刚把场景 2 修订并重新走检查冻结过一次，这个漏画仍未被当时的技术检查拦住，到下一阶段又被改一次。
   - **跨文档步骤号与旧口径的连锁维护**：各阶段 `stage-design-N.md` 大量用「对应高层步骤 N–M」做对照表，高层步骤重排时所有引用都要跟着核对。例如场景 3 在 `b543f9c8` 从 23 步改到 26 步后，详细设计里写着「步骤 1–26 的承接（**步骤号与冻结后的高层一一对应**）」（`C:/Study/work/.scratch/xlsx-merge-compare/stages/stage-design-10.md:45`）以及交接表 `high-level-design.md` 步骤引用（`stage-design-10.md:101,110,113,116-117`）；而历史阶段的 `stage-design` 保留旧口径（如 `stage-design-7.md:144` 仍写「缺表 / 空表两侧展示 TSV 都是 0 行空白占位」、`stage-design-4.md:23` 仍描述初版步骤 7–8 校验接口）——入库后不再改 `stage-design`，后续若跨阶段回读只能看到当时快照。
   - **状态快照掩盖返工**：`plan.md` 阶段 2 只记一行最终结果「提交 `19f09ed32`；结果：`high-level-design.md` 存在、Status 为 `frozen`，技术检查与用户批准已完成」（`C:/Study/work/.scratch/xlsx-merge-compare/plan.md:46`），HLD 自身第 3 行永远是 `Status: frozen` 且「不加版本标记」。因此事后只读 `plan.md` 或 `high-level-design.md` 会以为高层设计一次通过、从未返工；返工事实只能从 5 个 `stage-design-N.md` 头部的修订注记（如 `stage-design-5.md:3,15`、`stage-design-6.md:15`、`stage-design-7.md:18`、`stage-design-9.md:21`）和 git diff 里拼出来。
   - **`plan.md` 自身维护错位的记录**：阶段 1–4 在 22:50 一次性补标完成（`7db3e3d2`）；阶段 6 状态在阶段 7 commit 补标、阶段 7 状态在阶段 8 commit 补标、阶段 8 与 9 状态在阶段 10 commit 补标；阶段 10 已随 `b543f9c8` 提交入库，`plan.md:264` 引用块却至今写着「> 未提交」。另 `plan.md:311` 的完成记录末尾也留着「本轮六份方案的改动、`numbering.json`、`run_tests.py`、测试文件与 `plan.md` 的改动待提交」（实际已随 `5c48b7c6` 提交）。

### Q4：开发阶段怎么拆？高层「场景」与开发阶段是什么对应关系？按什么单位拆高层设计会不会切到共享部分？

#### 开发阶段拆分

`C:/Study/work/.scratch/xlsx-merge-compare/plan.md:16-311` 共 **11 个阶段**：
- 阶段 1：架构设计（全局，产物 `architecture-design.md`）；
- 阶段 2：高层设计（全局，产物 `high-level-design.md`）；
- **阶段 3–10：8 个开发阶段**（编号为连续整数 3、4、5、6、7、8、9、10，无 `N.1` 子阶段）；
- 阶段 11：测评阶段（无 `stage-design-11.md`）。

依赖关系见 `plan.md:315-317`：「阶段 1 → 阶段 2 → 阶段 3–10：全局设计的结论是所有开发阶段的输入」「阶段 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10：按代码依赖与设计依赖串行」。

每个开发阶段的改动结果（代码/模块粒度）：
- 阶段 3：两工具合并（目录搬迁、同仓库导入、打包安装、README/GLOSSARY 合并）——提交记为 `19f09ed32`（`plan.md:74`）。
- 阶段 4：主键不能重复校验与内存统一校验（`xlsx_merge_validate.py` 加 `DUPLICATE_KEY` 与 `validate_workspace_sheets`）——提交 `dd3727cbd`（`plan.md:103`）。
- 阶段 5：对比能力公开函数（新增 `xlsx_merge_compare.py` 的 `compare_workbooks` 与 `AlignmentResult`、校验加 `validate_xlsx_pair`）——提交 `7a2f01c8d`（`plan.md:127`）。
- 阶段 6：bc 层数据 TSV 生成与解析（新增 `bcxlsx_tsv.py` 的 `render_data_tsv`/`parse_data_tsv`）——提交 `6060b860`（`plan.md:151`）。
- 阶段 7：BC 桥接打开链与对比/合并两种模式（`bcxlsx_table.py` 展示 TSV、`bcxlsx_open.py` 开窗链、会话/租约/清理、临时目录布局与 `.keys.json`）——提交 `932d8a44`（`plan.md:178`）。
- 阶段 8：快速比较模式（改 `xlsx_quick_compare.py` 走数据 TSV 比较）——提交 `b729cb09`（`plan.md:209`）。
- 阶段 9：合并模式保存链（`xlsx_save_patch.py`、`xlsx_save_apply.py`、`bcxlsx_save.py` 的 `save_sheet` 普通保存、`update_display_tsv`）——提交 `0cce579b`（`plan.md:233`）。
- 阶段 10：复制落成（`xlsx_save_materialize.py`、`apply_materialized_sheet`、`save_sheet` 分流与公共写尾段、`build_display_tsv` 3A 调整）——提交 `b543f9c8`（`plan.md:264`）。

可见开发阶段是按**模块层 / 可交付代码单元**横切的（校验模块 → 对比模块 → TSV 编解码模块 → 展示 TSV 与打开链 → 快速比较脚本 → 保存补丁与编排 → 复制落成编排），而不是按业务端到端场景切的。

#### 场景与开发阶段的对应关系：多对多、一对多、跨阶段共用三种形态同时存在

1. **一对多（一个高层场景被拆到多个开发阶段实现，且每个阶段都要回改该场景的高层描述）**：
   - **场景 1（打开两份 xlsx）**被拆进 **至少 4–5 个开发阶段**：阶段 3（目录/入口搬迁，`stage-design-3.md:28,33`）、阶段 4（校验规则与单路径/内存接口，`stage-design-4.md:23`）、阶段 5（`compare_workbooks` 对应场景 1 步骤 7–10，`stage-design-5.md:23`）、阶段 6（`bcxlsx_tsv` 对应步骤 11–12，`stage-design-6.md:25`）、阶段 7（组装整条打开链步骤 1–24，`stage-design-7.md:18,35`）。此外阶段 10 的 3A 又回头改场景 1 步骤 13c 及阶段 7 代码。
   - **场景 2（合并模式保存）**主实现阶段是阶段 9，但它的输入快照 `.data.tsv` 与 `.keys.json` 由阶段 7 写入（`stage-design-7.md:59,350`）、解析靠阶段 6 的 `parse_data_tsv`、展示解析与更新靠阶段 7 建/阶段 9 补的 `bcxlsx_table.py`、校验靠阶段 4；它的步骤 2 在阶段 7 被预改（`932d8a44`），主体在阶段 9 被改（`0cce579b`），时序图漏项在阶段 10 又被补改（`b543f9c8`）。
   - **场景 3（复制落成）**名义对应阶段 10，但其依赖的 `save_sheet` 函数与写盘/锁/恢复尾段在阶段 9 已落地、左栏可复制内容的展示 `build_display_tsv` 在阶段 7 已落地；它的未实施版高层在阶段 7、9 被提前改了两轮，阶段 10 又把场景 1 的展示行为回头改了。

2. **多对一（多个场景共用一个模块/开发阶段）**：
   - 阶段 6（`bcxlsx_tsv.py`）同时对应场景 1、2、3、4 共 **4 个场景**的 8 处步骤（`stage-design-6.md:25-28`）。
   - 阶段 4（统一校验 `validate_workspace_sheets` 与主键查重）同时影响场景 **1、2、3、4、5、6 共 6 个场景**（`stage-design-4.md:82`）。
   - 阶段 9 与阶段 10 两个开发阶段改**同一个函数 `bcxlsx_save.save_sheet`** 与同一段事务写尾段（`stage-design-10.md:135-137,152-154`；`bcxlsx_save.py` 在 `0cce579b` 新增 149 行，在 `b543f9c8` 又改 139 行）。

3. **有场景无对应开发阶段（范围外既有能力被写成完整高层场景）**：
   - 场景 5（三路合并）、场景 6（独立校验）、场景 7（合法 sheet 页名单）是既有 CLI/函数，需求范围外明文「不改三路合并入口与独立校验入口的现行行为」（`C:/Study/work/.scratch/xlsx-merge-compare/requirements.md:51-52`、`plan.md:322`）。
   - 它们在 8 个开发阶段中**没有任何一个以交付它们为目标**：场景 5、6 只是被动承接阶段 4 通用校验新增的 `DUPLICATE_KEY`（`stage-design-4.md:82` 顺带核对输入输出一致），场景 7 只在阶段 3 设计里被顺带提一句入口不变（`stage-design-3.md:33`）。
   - 但它们各占完整一套高层模板（场景 5：60 行 + 1 张 8 消息时序图；场景 6：46 行 + 1 张 4 消息时序图；场景 7：46 行 + 1 张 4 消息时序图），合计 **152 行场景正文、3 张时序图（占全部 7 张时序图的 43%）、16 条消息（初稿占 86 条的 19%）**。这直接加重了「一次性给出」的篇幅，而这些场景从初稿到交付一行未改。

#### 按什么单位拆高层设计会不会切到共享部分？——会，无论按场景切还是按开发阶段切都会切到共享部分

- **按开发阶段（模块层）拆，切到共享部分的位置正是返工发生的位置**：
  - 场景 1 被按模块层横切成「校验（阶段 4）→ 对比（阶段 5）→ 数据 TSV（阶段 6）→ 展示 TSV/打开（阶段 7）」四段。每段详细设计时都要把上一段留下的接口参数、返回字段、文件格式落到实处，结果段段回头改场景 1（阶段 5 改步骤 7–10，阶段 6 改步骤 12，阶段 7 改步骤 15 布局与 `.keys.json`，阶段 10 又改步骤 13c）。这证明问题不只是「文档太大一次读不完」，更是**高层按端到端时序写死了跨模块交接参数与中间文件格式，而开发阶段按模块层先后落地、在每个落地点重新核定接口**。
- **按场景拆同样切到共享部分**：
  - 场景 2（普通保存）与场景 3（复制落成）共享 `save_sheet` 入口、保存锁、临时文件三件套与恢复尾段（`stage-design-10.md:140` 方案 B 失败的核心原因之一就是「场景 2 与场景 3 的第 3 参数含义冲突，`save_sheet` 无法稳定分流」）。如果把高层拆成「场景 2 一块、场景 3 一块」分开冻结，场景 3 块里定「第 3 参数传内容侧键列」就会直接撞碎已冻结的场景 2 块里的「第 3 参数是 mine 键列」——这正是原高层场景 3 初稿犯的错误（阶段 9 的场景 3 写 `key_columns`，阶段 10 才澄清是 mine 侧 `key_columns` 并靠其空值分流，`high-level-design.md` 场景 3 步骤 2）。
  - 场景 1 写出的 `.keys.json`、`.data.tsv`、`.bcxlsx` 是场景 2 和场景 3 的输入；场景 1 的展示口径（3A）同时决定场景 3 复制时左栏显示什么、场景 2 保存后 `update_display_tsv` 的形状。拆开写任何一块都无法独立冻结，最后还是要改跨场景共享表（`.keys.json` 与 `.data.tsv` 的持久化表行在 4 轮修改里被改了 3–4 次，跨阶段约束 `:652-654` 也被反复改写）。

### 查过但没找到的内容与无法确认的缺口（汇总）

1. **高层设计动笔初稿及其在 12-27 10:12–19:54 窗口内的逐版修改无法从 git 还原**：`high-level-design.md` 首次入库就是 19:54 的 `19f09ed3`（642 行）。此前票 11/12/13/14 改判（含票 14 明文写的「高层设计按本票改判」）对 HLD 造成了什么具体增删，无 commit 可查；只能从票 14 反推出入库前 HLD 模块分工/TSV 归属相关描述与票 14 后版本不同（例如票 14 前的架构把 `xlsx_tsv_codec.py`、`xlsx_data_tsv.py` 放根目录，而 `19f09ed3` 版 HLD 已写「bc 从 xlsx-merge 工作区模型生成数据 TSV」）。
2. **未找到 `requirements.md` 退回 `needs-info` 的字面记录**：git 各版本 `requirements.md` 第 5 行与当前文件第 5 行都是 `ready`；只有 `stage-design-10.md:161,541` 的「恢复 `ready`」与「核对需求修订时已确认恢复 `ready`」。`nonfunctional-requirements.md` 自始至终只有一个版本（Status `ready`）。`needs-info` 只能按 `coding-workflow` 两态规则推定，不能当原文事实引用。
3. **未找到 D 类（实现中因 bug/代码判据停下并回改 `high-level-design.md`）的直接证据**：阶段 6、7、8 的 SDD 台账显示实施期问题走 ledger `Ruling` 内部消化；阶段 5、9 无 SDD 台账留存（见下条），但其 HLD diff 均能与详细设计自述对应。
4. **SDD 实施台账（ledger）缺失**：`C:/Study/work/.superpowers/sdd/` 下现存子目录只有 `stage-plan-3.1`（上一个旧需求的，2026-12-24 mtime）与本次需求的 `stage-plan-6`、`stage-plan-7`、`stage-plan-8`；**阶段 3、4、5、9、10 的实施台账已不存在**。因此阶段 9 实施期逐 Task 的 Ruling（如 `stage-plan-9.md:23` 提到的 `Final Ruling`、`:685` 提到的 `Task 6 Ruling`）只能看到残句，无法读台账原文。
5. **未找到 criteria-checker 或用户直接说「高层设计太长/太庞大/读不完」或要求「精简高层设计篇幅/压缩场景」的文字记录**：`review-package.md`（阶段 7 达 981 KB）未逐字通读（核对了对应 `progress.md` 的 Final review 结论行），不排除评审包中曾嵌有 HLD diff，但结论行未记 HLD 篇幅问题。
6. **未找到因高层「越界写 detailed-design 内容」被判据 13 直接判不合格并要求删减 HLD 的记录**：只找到阶段 6 按**详细设计**判据 1 改 HLD 步骤 12、以及 `e26cdaea` 补判据 14 不适用表两处判据驱动的 HLD 修改。
7. **各次高层退回 `draft` 的具体起止时刻不可知**：按规则「不加版本标记」且提交前恢复 `frozen`，所有 `draft` 时段都在未提交工作树里。只能确定每轮修订发生在该阶段 `stage-design-N.md` 定稿之前、阶段 commit 之前（精确到分钟可参照 `stage-design` mtime，但部分 mtime 受 pull 刷新，故只对未被 pull 刷新的 `stage-design-6.md`（09:52 早于 10:15 提交）、`stage-design-7.md`（11:07 早于 11:43 提交）、`stage-design-9.md`（14:43 早于 15:04 提交）等作时间旁证）。
8. **场景 4 触发方删掉「或调用方」的原因未明**：在 `stage-design-9.md`、`plan.md`、commit message（`0cce579b` 只写「阶段 9 合并模式保存链」）中均未见解释，且场景清单第 12 行漏改。
9. **`plan.md` 最初版本是否在阶段 1 开始前就写好不可证**：`plan.md` 首次入库在 `19f09ed3`（与阶段 3 实施、阶段 4 设计同提交），阶段 1–4 的完成标记在 `7db3e3d2` 才一次性补上。可能先前在工作树里已起草，也可能阶段 1–4 完成后才补写 `plan.md`，git 无法区分。

---

## 第 4 节：高层设计场景清单 vs 开发阶段清单对照表

### 4.1 场景 → 开发阶段对照表（含 HLD 行号区间与回改轮次）

下表 HLD 行号均指当前 `C:/Study/work/.scratch/xlsx-merge-compare/high-level-design.md`；开发阶段定义见 `C:/Study/work/.scratch/xlsx-merge-compare/plan.md:16-311`。

| HLD 场景（行号区间） | 对应开发阶段（按模块/代码交付关系） | 对应方式 | 该场景高层被改的时间/提交与阶段 | 与其他场景共享的表、文件、消息或约束 |
|:---|:---|:---|:---|:---|
| **场景 1**：打开两份 xlsx（对比模式 / 合并模式）（L17–150，134 行，20 条时序图消息） | **阶段 3**（搬迁入口/打包，引用不改流，`stage-design-3.md:28`）；**阶段 4**（校验规则，原定步骤 7–8，`stage-design-4.md:23`）；**阶段 5**（`compare_workbooks`/`AlignmentResult`/`validate_xlsx_pair` = 步骤 7–10，`stage-design-5.md:23`）；**阶段 6**（`bcxlsx_tsv` = 步骤 11–12，`stage-design-6.md:25`）；**阶段 7**（展示 TSV、会话、租约、清理、临时目录写入 = 打开链步骤 1–24 总装，`stage-design-7.md:18,35`）。此外 **阶段 10** 回头改其步骤 13c 与阶段 7 的 `build_display_tsv`（3A） | **一对多（拆进 5 个开发阶段，另被阶段 10 回改）** | 4 轮：① `e26cdaea`（12-28 00:07，阶段 5 详细设计，改步骤 7–10 调用链与返回字段、15c、失败表）；② `6060b860`（10:15，阶段 6 详细设计，改步骤 12 去 `missing_sheet_flags`）；③ `932d8a44`（11:43，阶段 7 详细设计，改步骤 15c `.keys.json` 加 `workbook`）；④ `b543f9c8`（16:54，阶段 10 详细设计，3A 改步骤 13c） | `AlignmentResult`（`ok/error_code/errors/sides/key_columns` 等）、`WorkspaceSheet`/`SideWorkbook`（`sides`）、`config.json` 忽略正则（先判配置错误，L651、658）、展示 TSV 网格口径（含 3A 缺/空表展示，L652）、数据 TSV 文件（`.data.tsv`）、展示 TSV 文件（`.bcxlsx`）与 `%t`、`.keys.json`（L623–625）、临时目录命名约定（L653）、BC 回调协议（L657）、`BCSessions.xml`（`alignNone`、L629） |
| **场景 2**：合并模式保存 mine 的改动（L151–271，121 行，22 条时序图消息） | **主实现：阶段 9**（`compute_save_patch`/`apply_save_patch`/`save_sheet`/`update_display_tsv`）。**前置依赖跨阶段**：阶段 4（`validate_workspace_sheets` 步骤 13–14）、阶段 6（`parse_data_tsv`/`render_data_tsv` 步骤 5–6、15–16）、阶段 7（`.data.tsv`/`.keys.json` 文件写入方、`bcxlsx_table.py` 的 `DisplaySheet`/`parse_display_tsv`，`stage-design-7.md:125`）。**阶段 10** 又改 `save_sheet` 公共写尾段并给本场景时序图补 20–21 步 | **多对一主实现 + 前置跨阶段共享 + 被阶段 10 补改** | 3 轮：① `932d8a44`（11:43，阶段 7 详细设计预改步骤 2，从 `.keys.json` 读 `workbook`）；② `0cce579b`（15:04，阶段 9 详细设计主改：加 `sheet` 参数、17a 展示形状、19 滚动更新 `.data.tsv` 与 `key_columns`、事务与失败回滚扩三份文件）；③ `b543f9c8`（16:54，阶段 10 详细设计补时序图 `replace` 与 20、21 消息、19 补 `temp_workbook_path`） | 与场景 3 **共享同一个 `save_sheet` 函数、保存锁（5 秒超时）、临时工作簿与换文件重试（1 秒×3）尾段**；共享 `.data.tsv` 快照（读写规则 L623）、`.keys.json`（L624）、`.bcxlsx` 与 `%s`/`%o`/`%t`（L625–627，L657）、`validate_workspace_sheets`（L228）、`coerce` 类型回写、错误输出协议（L656）、保存补丁操作集合（L655）、保存输入与快照滚动约束（L654） |
| **场景 3**：合并模式复制落成（L272–398，127 行，24 条时序图消息） | **主实现：阶段 10**（`xlsx_save_materialize.py` 的 `materialize_sheet`、`apply_materialized_sheet`）。**前置/交叉依赖**：阶段 7（`build_display_tsv` 空侧/非空侧展示、`.data.tsv`/`.keys.json` 写入）、阶段 9（`save_sheet` 签名与分流、公共写恢复尾段，`stage-design-10.md:137,152-154`）。本场景高层在阶段 7、9 尚未开始本阶段设计时就被预改 | **多对一交叉实现（与场景 2 共享函数，依赖场景 1 展示与文件布局）** | 3 轮：① `932d8a44`（11:43，阶段 7 预改步骤 2 读取 `workbook`/`sheet`）；② `0cce579b`（15:04，阶段 9 预改步骤 2 加 `sheet`、17a/19、事务与失败表）；③ `b543f9c8`（16:54，阶段 10 主改全场景：参数改 mine `data_tsv_snapshot_path`、锁内读 `a/` 侧内容侧快照、增内容侧整理校验步骤 10–11、重划 `materialize_sheet`/`apply_materialized_sheet`、23 步重排为 26 步、事务与失败表重写） | 与场景 2 共享 `save_sheet` 5 参数签名与分流条件（mine `key_columns` 为空则复制落成，`high-level-design.md:297,323-326`）、保存锁、`validate_workspace_sheets`、写盘恢复尾段；与场景 1 共享 3A 展示口径（左栏 theirs 有内容可复制）、`.keys.json`（写后 `key_columns` 改为内容侧键列）、`.data.tsv`（内容侧快照读取与写后新建）、`.bcxlsx`/`%t`（L623–625,654） |
| **场景 4**：快速比较两份 xlsx（L399–459，61 行，10 条时序图消息） | **主实现：阶段 8**（`xlsx_quick_compare.py` 两侧 `validate_xlsx_file` + `render_data_tsv` 比较，`stage-design-8.md:25,33-38`）。依赖阶段 4 的 `validate_xlsx_file` 与阶段 6 的 `render_data_tsv` | 一对一主实现（但消费前序模块，且高层在下一阶段被回改） | 1 轮：`0cce579b`（12-28 15:04，**在阶段 8 已提交 3 小时之后**的阶段 9 提交里改触发条件与步骤 1，删「或调用方」，未改场景清单导致 `:12` 与 `:405` 不一致） | 与场景 1/2/3 共用 `render_data_tsv`（`stage-design-6.md:28`）与数据 TSV 格式约束（L651）；共用 `config.json` 忽略正则与配置先判约束（L658）；退出码 0/1/2 静默约束（L656） |
| **场景 5**：三路合并（L460–519，60 行，8 条时序图消息） | **无专属开发阶段**（范围外既有入口不改，仅受 **阶段 4** 通用校验新增 `DUPLICATE_KEY` 影响，`stage-design-4.md:82`） | 无对应开发阶段（间接被阶段 4 波及） | 从未改（初稿 `19f09ed3` 后 5 次 diff 均未触及 L442–501 区段） | 与场景 1/4/6 共享 `validate` 校验规则与主键查重口径、`config.json` 忽略配置约束（L658）、错误输出协议 `E_VALIDATION`/`E_ARGS`/`E_READ` 退出码 2（L656） |
| **场景 6**：独立校验（L520–565，46 行，4 条时序图消息） | **无专属开发阶段**（同场景 5，仅受阶段 4 通用校验影响，`stage-design-4.md:82`） | 无对应开发阶段（间接被阶段 4 波及） | 从未改 | 同上：共享校验规则、`config.json`、错误输出协议（L656,658） |
| **场景 7**：合法 sheet 页名单（L566–611，46 行，4 条时序图消息） | **无对应开发阶段**（12-26 已上线的既有入口；阶段 3 设计仅在 `stage-design-3.md:33` 提一句入口只依赖模块名与命令行协议、不受搬迁影响） | 无对应开发阶段（仅阶段 3 顺带引用入口不变） | 从未改 | 共享 `config.json` 忽略正则约束（L658） |
| **跨场景栏目**（L612–666，55 行，4 张表） | 被所有开发阶段承接（各 `stage-design-N.md` 判据 2 逐条核对）；其中持久化表读写关系在阶段 7、9、10 被反复改写 | **跨阶段全局共享面** | 持久化表改 4 轮（`e26cdaea` 改 1 处步骤引用、`932d8a44` 改键列字段、`0cce579b` 改 3 行读写方、`b543f9c8` 改 3 行读写方与展示口径）；跨阶段数据约束改 2 轮（`0cce579b` 改 L654 保存输入，`b543f9c8` 改 L652/L654）；判据不适用项表在 `e26cdaea` 新增 | 本身是共享载体清单：`.xlsx`、`merged`、mine 临时工作簿、`config.json`、`.data.tsv`、`.keys.json`、`.bcxlsx`、`%s/%o`、`%t`、租约、`BCSessions.xml` 及备份、`BCFileFormats.xml`（L618–631） |

### 4.2 开发阶段 → 场景与全局文档回改总表

| 阶段（`plan.md` 行号） | 类型与改动结果 | 完成/代码 commit 时间 | `plan.md` 标完成时间（commit） | 本阶段是否改 `high-level-design.md` | 是否改其它全局文档 |
|:---|:---|:---|:---|:---|:---|
| 阶段 1（:16） | 架构设计（全局） | 挂 `19f09ed32`（12-27 19:54:31） | `7db3e3d2`（12-27 22:50:19，事后补标） | — | `architecture-design.md` 初稿入库；后续在 5/7/9/10 阶段被回改 4 次（`e26cdaea`、`932d8a44`、`0cce579b`、`b543f9c8`） |
| 阶段 2（:44） | 高层设计（全局） | 挂 `19f09ed32`（12-27 19:54:31） | `7db3e3d2`（12-27 22:50:19，事后补标） | 初稿 642 行入库（入库前已被票 14 连带改过一次） | — |
| 阶段 3（:72） | 开发：两工具合并 | `19f09ed3`（12-27 19:54:31） | `7db3e3d2`（12-27 22:50:19） | 否（`stage-design-3.md:93` 明文不改） | 否 |
| 阶段 4（:101） | 开发：主键查重与内存统一校验 | `dd3727cb`（12-27 22:50:17） | `7db3e3d2`（12-27 22:50:19，2 秒后） | 否（发现步骤 7–8 不一致但留待后续，`stage-design-4.md:23`） | 否 |
| 阶段 5（:125） | 开发：对比能力公开函数 | 设计 `e26cdaea`（00:07:54）+ 代码 `7a2f01c8`（00:07:56） | `c3a15860`（00:08:00） | **是**（场景 1 步骤 7–10 重写、15c、失败表、场景清单 1 行、判据不适用表） | 改 `architecture-design.md`（加 `validate_xlsx_pair` 与依赖/抽象名单） |
| 阶段 6（:149） | 开发：bc 层数据 TSV 生成解析 | `6060b860`（12-28 10:15:58） | `932d8a44`（12-28 11:43:52，下一个阶段提交里补标） | **是**（场景 1 步骤 12 去 `missing_sheet_flags`） | 否（架构已在上一阶段加过 `bcxlsx_tsv.py`） |
| 阶段 7（:176） | 开发：BC 打开链与两种模式 | `932d8a44`（12-28 11:43:52） | `b729cb09`（12-28 12:02:44，下一阶段提交补标） | **是**（场景 1 步骤 15c、场景 2/3 步骤 2 加 `workbook`、持久化表改字段） | **改 `architecture-design.md`**（依赖表、依赖图、跨模块抽象、`install_session` 暴露面） |
| 阶段 8（:207） | 开发：快速比较模式 | `b729cb09`（12-28 12:02:44） | `b543f9c8`（12-28 16:54:25，下两个阶段提交补标） | 本阶段未改（但场景 4 正文在下一阶段提交 `0cce579b` 被改） | **改 `plan.md`**：用户首次决定测评移出开发阶段（:321 前身） |
| 阶段 9（:231） | 开发：合并模式保存链 | `0cce579b`（12-28 15:04:20） | `b543f9c8`（12-28 16:54:25，下一阶段提交补标） | **是**（场景 2 主改 + 预改场景 3 多处 + 改场景 4 触发方 + 持久化 3 行 + 跨阶段约束 1 行） | 改 `architecture-design.md`（`update_display_tsv` 与依赖） |
| 阶段 10（:262） | 开发：复制落成（+ 3A 改打开链） | `b543f9c8`（12-28 16:54:25） | `b543f9c8`（自身提交里标已完成，但结果写「> 未提交」） | **是（最大返工）**：场景 3 整条重写、场景 2 补漏、场景 1 步骤 13c 3A、持久化 3 行、跨阶段约束多处；明文走过退回 `draft` → `criteria-checker` → 恢复 `frozen`（`stage-design-10.md:65`） | **改 `requirements.md`**（3A 三处，核对后恢复 `ready`）、**改 `architecture-design.md`**（2A 拆变化场景行）、**大改 `plan.md`**（阶段 10 范围按方案 A/2A/3A 重写、用户第二次决定测评全部移出只做 TDD） |
| 阶段 11（:289） | 测评（无 stage-design） | `5c48b7c6`（12-28 18:24:16；另有 82844320 等前置测评提交） | `5c48b7c6`（自身提交） | 否 | 改 `plan.md` 完成记录；改 `tests/run_tests.py` 与六份测评文档（承接 3A 与各阶段口径变化） |

### 4.3 跨场景、跨开发阶段共享的持久化、协议与约束矩阵（切分时最容易被切中的共享面）

| 共享对象 | 写方（场景 / 开发阶段） | 读方（场景 / 开发阶段） | 高层被改情况（返工点） |
|:---|:---|:---|:---|
| **`.keys.json` 键列记录文件**（`<主干>.keys.json`，临时目录 `a/`、`b/` 下） | 打开时 `bcxlsx_open.py` 写（场景 1 / **阶段 7**）；保存后 `bcxlsx_save.py` 在主键改名（普通保存）或复制落成成功时更新 `key_columns`（场景 2、3 / **阶段 9、10**）（`high-level-design.md:624`） | save 回调 `xlsx_table_convert.py` 读 mine 侧传 `save_sheet`（场景 2、3 / **阶段 9**）；`bcxlsx_save.py` 写前读原文用于回滚、复制落成时锁内读 `a/` 侧取内容侧 `key_columns`（场景 2、3 / **阶段 9、10**）（L624） | **格式在阶段 7 改（加 `workbook` 字段，`932d8a44`）；读写方在阶段 9、10 连续两轮扩写（`0cce579b`、`b543f9c8`）**。横跨场景 1、2、3 与开发阶段 7、9、10，按任一场景或阶段切都会切开它的写读双方 |
| **`.data.tsv` 数据 TSV 文件**（打开时快照 → 滚动快照） | 打开时 `bcxlsx_open.py` 写（场景 1 / 阶段 7）；每次保存成功后 `bcxlsx_save.py` 写入写回后的数据 TSV，原本无文件时新建（场景 2、3 / **阶段 9、10**）（`high-level-design.md:623`） | 普通保存读 mine 侧；复制落成在锁内读同级 `a/` 目录内容侧快照，经 `parse_data_tsv` 解析（场景 2、3 / 阶段 9、10）（L623） | **读写语义在阶段 9 改变（从「只读打开快照」改为「保存后滚动更新 + 失败恢复原快照」，`0cce579b`），阶段 10 又扩写新建与锁内跨侧读规则（`b543f9c8`）**；影响事务与失败回滚表同步改 |
| **`.bcxlsx` 展示 TSV 文件、`%s`/`%o` 快照副本、`%t` 输出文件** | `.bcxlsx`：`bcxlsx_open.py` 写（场景 1）、`bcxlsx_save.py` 保存后更新（场景 2、3）（L625）；`%s`：BC 写（L626）；`%o` 指向展示 TSV；`%t`：转换器写（L627） | `xlsx_table_convert.py` load/save 回调（场景 1、2、3）、`bcxlsx_save.py`（写前读 `%o` 恢复、读 `%s` 提交） | 读写方在 `0cce579b`（阶段 9）集中改了一轮（L626 行 `%s` 由 BC 写，原稿写的是转换器写/读）；展示 TSV 内容口径在阶段 10 的 3A 又改（L625「缺/空侧 0 行空白、有内容侧正常展示网格」） |
| **展示 TSV 网格口径（标题 + 4 表头 + 槽位、3A 缺/空展示、保存后更新形状）** | 打开时 `build_display_tsv`（阶段 7 实现，场景 1）；保存后 `update_display_tsv`（阶段 9 实现，场景 2、3） | 场景 1 打开显示、场景 2/3 保存后 BC 重载、场景 3 从左侧复制粘贴来源 | **跨阶段约束 L652 在阶段 10 被 3A 修订改掉并回改阶段 7 已实施代码**；保存后更新形状规则（以改后网格为形状、删行列不留槽）在阶段 9 才补进高层（L233、L654） |
| **保存入口 `bcxlsx_save.save_sheet` 签名与分流规则** | converter save 回调调用（场景 2、3 / 阶段 9 建、阶段 10 改内部） | 阶段 9 普通保存与阶段 10 复制落成共用 | 保存请求参数从 4 个（`edited_display_tsv、data_tsv_snapshot_path、key_columns、mine_workbook_path`）加到 5 个（+`sheet`，`0cce579b`）；第 2、3 参数语义在阶段 10 定死为 mine 侧快照路径与 mine 侧键列（以其空值分流，场景 3 原设计传内容侧数据被推翻，`b543f9c8`） |
| **`AlignmentResult` / `WorkspaceSheet`（`sides`）/ `SheetGrid` 内存模型** | 阶段 5 `compare_workbooks` 产出 `AlignmentResult`（含阶段 4 校验产出的工作区模型） | 场景 1 内 `bcxlsx_open`（步骤 11 取 `sides` 生成数据 TSV、步骤 12 判 `missing_sheet_flags`、步骤 15c 取 `key_columns` 写 `.keys.json`）；场景 4、6、7 另走 `validate_xlsx_file`/`list_legal_sheets` | `AlignmentResult` 字段清单在阶段 5 扩了 `ok/error_code/errors/sides/key_columns` 并改消息流向（`e26cdaea`），连带后续数据 TSV 与键列记录的数据来源说明全改 |
| **统一校验 `validate_workspace_sheets` 与 `DUPLICATE_KEY`** | 阶段 4 实现（校验模块） | 场景 1（经 `validate_xlsx_pair` 间接）、场景 2 步骤 13–14、场景 3 新增步骤 10–11 与 16–17、场景 4、场景 5、场景 6 | 阶段 4 设计时（`stage-design-4.md:82`）只列了场景 2/3 的「13–14」一处校验；阶段 10 复制落成又在场景 3 锁内新增了「内容侧模型整理校验（步骤 10–11）」，重排了后面所有校验步骤号（L397 失败表拆出独立行） |
| **配置与错误输出协议、BC 回调协议** | 所有入口读 `config.json`；错误顶层 `E_VALIDATION`/`E_ARGS`/`E_READ`；BC `load`/`save` 回调参数约定（L656–658） | 场景 1–7 全部涉及（跨全部阶段） | 这 3 行跨阶段数据约束**从未被改**（稳定的外部/底层约束），说明返工集中在**本工具内部自定义的模块接口、临时文件格式与保存状态更新规则**上 |

### 4.4 由对照表直接得出的判断（供修改 coding-workflow 高层设计流程参考的事实依据）

1. 本次需求里 HLD 返工最多的内容（`AlignmentResult` 与调用顺序、`.keys.json` 字段与读写方、`.data.tsv` 快照滚动、`save_sheet` 参数与分流、保存后展示更新与回滚）**全部位于跨场景/跨阶段共享的交接面**，而非单个场景内部的孤立细节；而且全是工具内部自定义接口/文件格式，外部固定协议（BC 回调、错误码、配置顺序）一次没改。
2. 开发阶段是按模块层串行落地的（校验 → 对比 → TSV 编解码 → 展示/开窗 → 保存 → 落成），与按「端到端场景」写的 HLD 天然正交：一个场景跨 4–5 个阶段，一个模块/阶段又横跨 4–6 个场景。因此**「按开发阶段切高层」会把共享接口和共享文件切给先后不同的阶段去落地，后落地的阶段一核定接口就回改先冻结的切片**；**「按场景切高层」又切不开共享的 `save_sheet`（场景 2/3 共函数）和共享的临时目录文件格式（场景 1 写、场景 2/3 读）**。
3. 判据机制把「偏离高层那一步的数据」定义为不一致并要求停下回高层改、且 HLD 判据要求消息写字段名、约束后续不得推翻，这使得高层一旦提前写了接口参数/文件字段，后续任何参数微调都会触发「退回 `draft` → 全篇 `criteria-checker` → 用户重新批准 → 恢复 `frozen` → 更新详细设计步骤对照表」的整套返工，而不是在当阶段详细设计里就地调整。
