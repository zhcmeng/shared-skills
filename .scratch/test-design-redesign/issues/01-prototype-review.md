# 测评方案格式与流程原型评审

Type: prototype
Status: claimed
Blocked by: （无）

## Question

审原型：按步骤看新方案每一步做什么、产出什么文件、文件内容长什么样、跑脚本得到什么结果，判断这套产物形态与流程是否可行，并在原型上拍板下面列出的选择。原型不是最终契约，最终契约由票 02–06 定；本票负责把用户对原型形态与关键取舍的拍板收敛清楚后关闭。

原型当前展示的候选方案（已按票 07 的结论重写；均为假设，未经用户在原型上确认的不算已定）：

- 载体：六个 JSON 源（键英文 snake_case、值中文）+ 六个同名 `.md` 渲染视图（文件头注明脚本生成勿手改）；取消「用户直接改文档」（前提已写进 map Notes）。编号 `TM/TCOV/TC/TP/DATA/ENV/DEC` 与 DEC 只增不改保留，订正用 `supersedes` 字段；引用只走结构化字段（`model_refs`/`tcov_refs`/`data_refs`/`env_refs`/`item_refs`），TCOV 新增 `source_files`（关联源码文件）、`infeasible_reason`（不可行原因），TP 用 `test_files`（执行/落点测试文件），策略摘要带 `scope_exclusions`（`kind`/`path`/`reason`）；完成准则固定 100%，不再是策略摘要里的字段。
- 机械检查一个入口 `check`：结构/编号 + 范围对账（`scope-baseline.json`，主线选 `dir-all`；源码全集每个文件须在某 TCOV 的 `source_files` 或带非空理由的排除项；测试文件全集每个文件须在某 TP 的 `test_files` 或带非空理由的排除项；空排除理由报 `SCOPE-EXC-001`）+ 覆盖率判定（脚本算 T（扣不可行项）、N，完成准则固定 100% 判 `N == T`；未达标不写表、退 1 报缺口；达标写 `coverage_check`）+ DEC 只增不改（`--base <BASE>` 用 `git show BASE:./Decision Basis.json` 比模型决策旧条：旧条被删报 `DEC-DEL-001`、被改报 `DEC-MOD-001`，新增与用户决策块改动放行；无基线跳过并打印说明）+ 不可行项结构（原因非空、对应表 `status: infeasible` 且无 `tc_refs`、T 剔除）。退出码 0 通过 / 1 有不符合项 / 2 输入或参数错；`--rules` 列出全部规则。
- 第 6 步版本链按 `superpowers:subagent-driven-development` 放 test-case-design 自身：主控记 `BASE = git rev-parse HEAD`；每轮送审前把当前六份做一次本地提交（送审版本 `rev-1`、`rev-2`）；审查包由脚本按 `BASE..HEAD`（首轮）或 `FIX_BASE..HEAD`（复检，`FIX_BASE` = 上一轮审查看到的 HEAD）生成：开头是 SDD 式提交列表、`git diff --stat`、`git diff -U10`（六份 JSON 源），后面是自包含的判据全文（临时内嵌）、变更条目全文、直接引用旧条目全文、相关对应表片段、已算覆盖率、策略摘要、模板取值要点；工作区有未提交改动时拒绝生成；派 1 个 `criteria-checker`（只给包路径 + 源码目录），主流程核实回改（误报不改写理由），回改后提交 `rev-2` 出复检包；已审版本之后无新提交则判空变更、不派子代理。判据 7 与子代理覆盖率结果段协议删除。
- 落成对账（测评阶段，不属 test-case-design）：`landing-map.json`（每条 TC → 测试文件::方法）+ `landing-check`（LAND-001 未映射、LAND-002 方法无断言、LAND-003 文件/方法不存在、LAND-TEST-001 unittest 失败、LAND-COV-001 行覆盖未命中且无不可行理由）。
- 已实跑结果（均在本目录 `prototype/` 重跑复核过）：
  - 方案目录 `sandbox/design-out` 是独立 git 仓库；第 0 步打空提交作为进入第 6 步前的 HEAD（`BASE`）；第 6 步在方案目录做 2 次本地送审提交（`rev-1`、`rev-2`）。首轮审查包区间 `BASE..REV-1`；复检包 `FIX_BASE=REV-1..REV-2`。
  - 第一次 check 退 1：范围对账 4 处 + 覆盖率 3/4=75%（缺口 TCOV-3）+ DEC 旧条跳过（BASE 空提交）；补范围后 check 退 1 只剩覆盖率 4/5=80%；补 TC-7 后 check 退 0、覆盖率 5/5=100% 写入 `coverage_check`。
  - 引用 `DATA-99` 时 check 退 1；不可行项 TCOV-6 的 `infeasible_reason` 清空时 check 退 1；临时副本里改旧模型决策 DEC-2 的理由，以 `--base REV-1` 检查报 `DEC-MOD-001`，同批新增的 DEC-5、DEC-6 放行；工作区有未提交改动时 `packet` 退 1 拒绝。
  - 首轮审查包 1076 行 / 20028 字符（25 条变更条目）；复检包 345 行 / 6853 字符（3 条变更：TC-2、TC-8、DEC-5；4 条直接引用旧条目）。
  - 条目改后又改回原值、工作区干净且相对 `rev-2` 无新提交，以 `rev-2` 为起点生成审查包判空变更，不派子代理。
  - 落成对账首次 8 处失败（TC-5～8 未映射、TC-3 映射到无断言方法 `test_touch_only`、3 个源文件共 10 行未命中行覆盖），补齐测试断言与映射后通过：unittest 13 项全过，`merge_core` 13/13、`report` 7/7、`validate` 13/13 行命中。

### Assets

- [prototype.html](../prototype/prototype.html)（按步骤 1–19 节，含目录与「下一步」锚点链接）
- [prototype.md](../prototype/prototype.md)（同内容 Markdown 版）
- 原型脚本：[proto.py](../prototype/proto.py)、[build_demo.py](../prototype/build_demo.py)、[render_steps.py](../prototype/render_steps.py)；在 `../prototype/` 下跑 `python build_demo.py && python render_steps.py` 可重跑并重建 `sandbox/`、`records.json` 与页面
- 预生成示例产物快照：`../prototype/sample-output/`（其中 `sample-output/design-out/` 为跑完第 6 步后的六份 JSON、六份渲染 `.md`、`scope-baseline.json`、`landing-map.json`；另有 `packet-round1.md`、`packet-round2.md`、`rules.md`）
- 原型里的模拟项：子代理返回文本两处（首轮 3 个 4 行块、复检「判据核对通过」）为模拟，其余为脚本实跑。原型里 TC-6 的 `expected` 写成「test_conflict_raises 断言通过」属于为凑落点写的元描述（不是被测行为），评审时应指出这类「测试文件落点」与「TC→方法映射」的关系需由票 05 定。

## 处理本票时要跟用户逐项确认的清单（每次只问一个问题，给推荐答案）

1. 原型的整体步骤划分（19 节）与每一步产物是否认可；要删、合并或调顺序的步骤。
2. Q2 源码全集口径：`dir-all`（推荐，源码目录全量 + 非空排除理由，不依赖 git）/ `git-range` 只读区间 diff / `basis` 依据点名。
3. JSON 键名：英文 snake_case（推荐）还是中文键名。
4. 是否保留同名 `.md` 渲染视图（推荐保留，供人阅读并兼容 `skill-upper` 等读 Markdown 的下游），以及是否必须按旧模板文件名与表头严格渲染（见 `../context/format-and-downstream-notes.md` 第 2、5 节）。
5. `scope-baseline.json` 放在产出目录常驻（推荐，随送审提交进版本链）还是临时目录。
6. `landing-map.json` 作为落成阶段的常驻产物是否认可。

## Comments

### 2026-12-29 原型评审过程记录（跨会话接续用）

用户已提过的评审反馈与处理结果（均已落地，新会话不要重做）：

1. 「出个原型，我看下流程和每个阶段的产物（带示例）」→ 建可运行原型并生成页面。
2. 过程中用户插话「为什么需要带真实git提交？新方案还需要git提交吗？」→ 票 07 Q6 已定：第 6 步走 SDD 式 git 版本链（主控记 BASE、每轮送审前本地提交送审版本、审查包按 `BASE..HEAD` / `FIX_BASE..HEAD`、DEC 只增不改用 `check --base BASE` 比旧文件），机制放 test-case-design 自身，已写入 map Notes 前提第 4 条；原型已按此重写。源码全集是否用 git 只读区间 diff 仍保留为 Q2 候选（见票 04），范围对账主线 `dir-all` 不依赖 git。
3. 「重新组织下格式，我需要看到每一步做什么，有什么产物，内容是怎样的等。看完一步再看下一步」→ 用 `render_steps.py` 生成按步骤 1–19 节的 `prototype.html` / `prototype.md`，每步按「做什么 → 谁动手 → 产物 → 产物内容 → 运行输出 → 下一步」组织。
4. 「将原型迁移回map」→ 原型已从临时目录迁入 `.scratch/test-design-redesign/prototype/`，脚本内路径改为相对脚本所在目录，已在本目录重跑验证通过。`C:/Study/shared-skills/.tmp/tcd-json-proto/` 是迁移前旧副本，不要再改那边、也不要在那边跑（本机会话 cwd 若显示为该 `.tmp` 目录，属迁移前残留，所有命令请用 `.scratch/test-design-redesign/prototype/` 的全路径）。
5. 用户问「源码侧三种候选口径，划分口径的作用？」→ 解释已记录在票 04 `## Comments`（推荐 `dir-all`）；用户尚未拍板 Q2（即本票确认清单第 2 项）。
6. 用户问「增量测评能达到预期吗？是否增量部分和之前的存量会有冲突、关联等关系？」→ 分析已记录在票 03 `## Comments` 与票 08/10（推荐 A；基准按票 07 Q6 改为 git 版本链）。原型只实现了「变更条目 + 直接引用旧条目（一层向下引用）」；反向引用、同 TCOV 核查组、`coverage_map` 对应行变化等补法在票 03/10 讨论，**尚未写进 `proto.py`**。
7. 用户随后要求「先把这些讨论记录下来，因为我可能会换一个会话继续，避免丢失」→ 把未落盘的讨论、待答问题与接续步骤写入 `map.md`「当前进度与跨会话接续」节及票 01/03/04 的 `## Comments`（未提交 git，遵守 wayfinder 阶段内不提交规则）。

本票确认清单当前回答状态（截至 2026-12-29）：

- 第 1 项（整体步骤划分与产物）：未明确拍板（原型已按票 07 重写为 19 节）。
- 第 2 项（Q2 口径）：未拍板，已解释三口径作用，推荐 `dir-all`。
- 第 3、4、5、6 项：均未拍板。
- 另有一个跨票问题先挂在前面等用户答：票 03 的语义复查方向 A/B（推荐 A，基准按 git 版本链，详见票 03 `## Comments`）。
- 全部 6 项（以及用户主动给的相关方向意见）都有明确答案后，才在本票写 `## Answer`、改 `Status: resolved` 并在 `map.md` 的 `Decisions so far` 加索引行；按 wayfinder 规则一个会话最多 resolve 这一张票。

### 2026-12-29 接续：确认顺序调整（用户指出「原型我还没确认」）

- 本次用 `/shared-skills:coding-workflow .scratch\test-design-redesign` 接续时，按 `map.md`「正在等用户回答」先问了票 03 的语义复查方向 A/B；用户未作答并指出「原型我还没确认」。
- 确认顺序改为：先按本票确认清单第 1→6 项逐项确认原型（先问第 1 项：原型整体步骤划分与每步产物），票 03 的 A/B 挪到原型确认完后再问。
- 本票确认清单第 1–6 项目前均为未拍板。

### 2026-12-29 评审讨论：第 0 步的测试依据需要向用户要吗（用户尚未拍板）

- 用户问：「流程第 0 步：开工输入 + 范围基线 中，测试依据需要向用户要吗？」
- 模型回答要点：现行 `test-case-design` 第 0 步（`plugin/skills/test-case-design/SKILL.md:76`）写的是「用户给的那个对象：给的是路径、技能名、代码或需求文本，就去读它……没给就问，不猜要测什么」——有依据对象就直接读，没给才问。原型第 0 步（`prototype/prototype.md` 第 2 步）写「第 0 步仍向用户要两样：测试依据（requirements.md）与风险信息」，沿用了现行三样开工输入的清单写法，没有区分「上游已有依据」与「独立使用时缺依据」。
- 在 `coding-workflow` 测评阶段调用本技能时，上游已有 `.scratch/<effort>/requirements.md` 与设计文档，可直接作为测试依据读，不必再向用户要；只有脱离流程独立使用、或上游产物不足以说明「要测什么」时才向用户要。风险信息上游产物里没有，仍须向用户要。
- 模型建议：原型第 0 步把测试依据改成「调用上下文已有依据对象（上游需求文档、设计文档，或用户给的路径、文本、技能名、代码）就直接读；没有才向用户要」，风险信息仍向用户要。是否按此调整原型第 0 步，待用户拍板。

### 2026-12-29 评审讨论：scope-baseline.json 三种源码全集口径是否合适、能否起作用（用户尚未拍板）

- 用户问：「scope-baseline.json 这三种分法合适吗？是否可以真正起到作用？」
- 模型回答要点：
  - `dir-all` 合适（推荐）：目录枚举源码全集，不依赖 git；每个文件须进某 TCOV 的 `source_files` 或写非空排除理由。check 里的范围对账（`SCOPE-SRC-001`/`SCOPE-TST-001`）会硬拦原会话那种「测试文件全集里有文件没进任何 TP.test_files、也没排除理由」的漏法（`verify-git-scope.md` 已核实漏的 10 个测试文件在 `ls` 与 `git diff --name-status` 中都出现过，根因是模型按依据手挑、不是 git 枚举漏）。
  - `git-range` 不合适：漏改了又改回的文件、漏没改但受影响的关联老文件、要求 git 仓库与固定起点；范围对账要的源码全集口径与票 07 Q6 的第 6 步版本链无关（版本链只管方案目录的送审版本与审查包区间）。
  - `basis` 不合适：原型实跑只点名 `src/merge_core.py`，漏掉 `src/report.py`，重现原会话按依据手挑的漏法。
  - 正式契约只保留选定口径的全集（`source_mode` + `source_files` + `test_files`）；`source_files_by_mode` 三份并存是原型对照用，正式格式应去掉；选 dir-all 时 `scope_start_commit` 也不需要。
  - 能否真正起作用取决于配套条件：全集由脚本枚举；范围对账真跑并退 1 硬拦；排除清单要露给用户看（非空理由可以敷衍，需票 04 定汇报方式）；每次 check 现场重枚举目录（第 0 步写一次后只读会漏后续新增的测试文件，票 04 子问题 5）；目录发现规则覆盖非标准布局（票 04 fog 项）；校验 `TCOV.source_files` 里的路径真实存在且在全集内（票 04 子问题 1）。边界：文件级对账只抓整文件漏，文件内函数/分支漏靠落成对账的行覆盖（`LAND-COV-001`）兜底。
  - 模型推荐 Q2 选 `dir-all`。用户尚未拍板。

### 2026-12-29 原型已按票 07 重写（旧快照方案已移除）

- 票 07 `## Answer`（2026-12-29）的结论已写进原型并重跑验证：完成准则固定 100%、覆盖率整块归脚本（判 `N == T`）、`check` 一个入口（结构 + 范围对账 + 覆盖率 + DEC 只增不改 + 不可行项结构，`--rules` 列全部规则）、不可行项结构归脚本；第 6 步改走 SDD 式 git 版本链（`sandbox/design-out` 是独立 git 仓库，主控记 BASE、每轮送审前本地提交送审版本、审查包按 `BASE..HEAD` / `FIX_BASE..HEAD` 生成、DEC 只增不改用 `check --base BASE` 比旧条）。
- 原型的 `review-snapshot.json`、`snapshot-apply`、按条目哈希对比快照生成增量包、零 git 提交等相关表述与场景已删除；确认清单第 5 项只剩 `scope-baseline.json` 的存放问题。
- 原型页面与示例产物已重新生成：`prototype/prototype.html`、`prototype/prototype.md`、`prototype/records.json`、`prototype/sample-output/`。
