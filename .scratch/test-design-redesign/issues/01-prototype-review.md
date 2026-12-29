# 测评方案格式与流程原型评审

Type: prototype
Status: claimed
Blocked by: （无）

## Question

审原型：按步骤看新方案每一步做什么、产出什么文件、文件内容长什么样、跑脚本得到什么结果，判断这套产物形态与流程是否可行，并在原型上拍板下面列出的选择。原型不是最终契约，最终契约由票 02–06 定；本票负责把用户对原型形态与关键取舍的拍板收敛清楚后关闭。

原型当前展示的候选方案（均为假设，未经用户在原型上确认的不算已定）：

- 载体：六个 JSON 源（键英文 snake_case、值中文）+ 六个同名 `.md` 渲染视图（文件头注明脚本生成勿手改）；取消「用户直接改文档」（前提已写进 map Notes）。编号 `TM/TCOV/TC/TP/DATA/ENV/DEC` 与 DEC 只增不改保留，订正用 `supersedes` 字段；引用只走结构化字段（`model_refs`/`tcov_refs`/`data_refs`/`env_refs`/`item_refs`），TCOV 新增 `source_files`（关联源码文件）、TP 用 `test_files`（执行/落点测试文件），策略摘要带 `scope_exclusions`（`kind`/`path`/`reason`）。
- 范围对账（硬门禁，第 5 步后）：`scope-baseline.json`（三口径清单都记录，主线选 `dir-all`）+ `scope-check`（源码全集每个文件必须在某 TCOV 的 `source_files` 或有非空排除理由；测试文件全集每个文件必须在某 TP 的 `test_files` 或有非空排除理由；空排除理由报错 `SCOPE-EXC-001`）。
- 第 6 步：`check`（机械检查）到 0 → `coverage` 脚本算 T/N/C（未达标不写表、退 1 报缺口；达标写 `coverage_check`）→ `packet` 按条目内容哈希对比 `review-snapshot.json` 生成自包含 `packet.md`（无快照全量；之后增量 = 变更条目全文 + 直接引用旧条目全文 + 相关对应表行 + 判据全文内嵌 + 已算覆盖率 + 策略摘要 + 模板取值要点）→ 派 1 个 `criteria-checker`（只给包路径 + 源码目录）→ 有效返回后 `snapshot-apply` 确认送审版快照（打包后改过文档则拒绝）→ 主流程核实回改（误报不改写理由）→ 重跑 check/scope-check/coverage；有未审变更则再出增量复检包。
- 落成对账（测评阶段，不属 test-case-design）：`landing-map.json`（每条 TC → 测试文件::方法）+ `landing-check`（LAND-001 未映射、LAND-002 方法无断言、LAND-003 文件/方法不存在、LAND-TEST-001 unittest 失败、LAND-COV-001 行覆盖未命中且无不可行理由）。
- 已实跑结果（均在本目录 `prototype/` 重跑复核过）：
  - 方案目录放在 git 仓库外（`sandbox/design-out`）跑完第 6 步全程，0 次 git 命令、0 次提交。
  - 范围对账 S1 报 4 处（util_log 空理由、report.py 未关联、2 个新测试文件未落 TP），补齐后 S2 通过；引用 `DATA-99` 时 `check` 退 1。
  - 覆盖率未达标算 4/5 = 80% 缺口 TCOV-3 不写表；补 TC-7 后 5/5 = 100% 写表。
  - 首轮审查包 546 行 / 8554 字符（24 条变更条目）；复检增量包 209 行 / 3806 字符（3 条变更：TC-2、TC-8、DEC-5；4 条直接引用旧条目）。
  - 打包后偷改文档再 `snapshot-apply` 被退 1 拒绝；条目改后又改回原值判无未审变更，不派子代理。
  - 落成对账首次 8 处失败（TC-5～8 未映射、TC-3 映射到无断言方法 `test_touch_only`、3 个源文件共 10 行未命中行覆盖），补齐测试断言与映射后通过：unittest 13 项全过，`merge_core` 13/13、`report` 7/7、`validate` 13/13 行命中。

### Assets

- [prototype.html](../prototype/prototype.html)（按步骤 1–20 节，含目录与「下一步」锚点链接）
- [prototype.md](../prototype/prototype.md)（同内容 Markdown 版）
- 原型脚本：[proto.py](../prototype/proto.py)、[build_demo.py](../prototype/build_demo.py)、[render_steps.py](../prototype/render_steps.py)；在 `../prototype/` 下跑 `python build_demo.py && python render_steps.py` 可重跑并重建 `sandbox/`
- 预生成示例产物快照：`../prototype/sample-output/`（其中 `sample-output/design-out/` 为跑完第 6 步后的六份 JSON 与渲染 `.md`）
- 原型里的模拟项：子代理返回文本两处（首轮 3 个 4 行块、复检「判据核对通过」）为模拟，其余为脚本实跑。原型里 TC-6 的 `expected` 写成「test_conflict_raises 断言通过」属于为凑落点写的元描述（不是被测行为），评审时应指出这类「测试文件落点」与「TC→方法映射」的关系需由票 05 定。

## 处理本票时要跟用户逐项确认的清单（每次只问一个问题，给推荐答案）

1. 原型的整体步骤划分与每一步产物是否认可；要删、合并或调顺序的步骤。
2. Q2 源码全集口径：`dir-all`（推荐，源码目录全量 + 非空排除理由，不依赖 git）/ `git-range` 只读区间 diff / `basis` 依据点名。
3. JSON 键名：英文 snake_case（推荐）还是中文键名。
4. 是否保留同名 `.md` 渲染视图（推荐保留，供人阅读并兼容 `skill-upper` 等读 Markdown 的下游），以及是否必须按旧模板文件名与表头严格渲染（见 `../context/format-and-downstream-notes.md` 第 2、5 节）。
5. `review-snapshot.json` 与 `scope-baseline.json` 放在产出目录常驻（推荐）还是临时目录；`review-snapshot.json` 是否随产出提交。
6. `landing-map.json` 作为落成阶段的常驻产物是否认可。

## Comments

### 2026-12-29 原型评审过程记录（跨会话接续用）

用户已提过的评审反馈与处理结果（均已落地，新会话不要重做）：

1. 「出个原型，我看下流程和每个阶段的产物（带示例）」→ 建可运行原型并生成页面。
2. 过程中用户插话「为什么需要带真实git提交？新方案还需要git提交吗？」→ 已明确：第 6 步与范围对账主线都不需要 git 提交、也不要求方案目录在 git 仓库内；原型把方案目录放到 git 仓库外（`sandbox/design-out`）跑通全程。源码全集是否用 git 只读区间 diff 保留为 Q2 候选（见票 04）。已写入 `map.md` Notes 前提第 4 条。
3. 「重新组织下格式，我需要看到每一步做什么，有什么产物，内容是怎样的等。看完一步再看下一步」→ 改为 `render_steps.py` 生成按步骤 1–20 节的 `prototype.html` / `prototype.md`，每步按「做什么 → 谁动手 → 产物 → 产物内容 → 运行输出 → 下一步」组织。
4. 「将原型迁移回map」→ 原型已从临时目录迁入 `.scratch/test-design-redesign/prototype/`，脚本内路径改为相对脚本所在目录，已在本目录重跑验证通过。`C:/Study/shared-skills/.tmp/tcd-json-proto/` 是迁移前旧副本，不要再改那边、也不要在那边跑（本机会话 cwd 若显示为该 `.tmp` 目录，属迁移前残留，所有命令请用 `.scratch/test-design-redesign/prototype/` 的全路径）。
5. 用户问「源码侧三种候选口径，划分口径的作用？」→ 解释已记录在票 04 `## Comments`（推荐 `dir-all`）；用户尚未拍板 Q2（即本票确认清单第 2 项）。
6. 用户问「增量测评能达到预期吗？是否增量部分和之前的存量会有冲突、关联等关系？」→ 分析、四种关系补法与 A/B 方向选择已记录在票 03 `## Comments`（推荐 A）；**用户尚未回答 A/B**。注意：这些补法（反向引用、同组核查组、源码内容哈希并入条目哈希、`coverage_map` 入哈希、正文编号必须进引用字段）目前只在票 03 文字里，**尚未写进 `proto.py`**，用户在原型页上看到的仍是「变更条目 + 一层向下引用旧条目」。
7. 用户随后要求「先把这些讨论记录下来，因为我可能会换一个会话继续，避免丢失」→ 本次把上述未落盘的讨论、待答问题与接续步骤写入 `map.md`「当前进度与跨会话接续」节及票 01/03/04 的 `## Comments`（未提交 git，遵守 wayfinder 阶段内不提交规则）。

本票确认清单当前回答状态（截至 2026-12-29）：

- 第 1 项（整体步骤划分与产物）：未明确拍板。
- 第 2 项（Q2 口径）：未拍板，已解释三口径作用，推荐 `dir-all`。
- 第 3、4、5、6 项：均未拍板。
- 另有一个跨票问题先挂在前面等用户答：票 03 的语义复查方向 A/B（推荐 A，详见票 03 `## Comments`）。
- 全部 6 项（以及用户主动给的相关方向意见）都有明确答案后，才在本票写 `## Answer`、改 `Status: resolved` 并在 `map.md` 的 `Decisions so far` 加索引行；按 wayfinder 规则一个会话最多 resolve 这一张票。
