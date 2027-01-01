# 实施子阶段 5-5 设计：结构化差异、复审转派与收尾

本设计开头精确引用它依赖的定稿：

- `.scratch/test-case-design-json-sources/requirements.md` 的 `Status` 节、`范围内` 节「机械检查脚本」「审核模式」「全量审核 N+1」「语义判据」「备料」「复审」「复审循环」「复审报告」「审核运行材料」各行、`输入与取值范围` 节「退出码」「复审降级阈值」「临时材料目录」行、`正常结果` 节「审前备料与对账」「有不符合项」「误报未采纳条目复核」「降级全量」行、`异常结果` 节「`prep-rereview` 命中降级全量」「复审范围外观察」行、`怎么算做完` 节「语义审核体系」「测试材料同步」行；
- `.scratch/test-case-design-json-sources/issues/08-semantic-criteria-groups.md` 第 3.1 节 `diff` 与 `prep-rereview` 子命令契约、第 6.1 节、第 6.2 节复审任务与报告结构、第 6.3 节基线 `FIX_BASE`、`S` 精确算法、降级全量触发器与跨条目口径对照附表；
- `.scratch/test-case-design-json-sources/issues/09-fix-and-rereview-loop.md` 的 `已确认的子决策` 第 1～9 条、`票 08 定稿移交输入` 第 1～3 条与 `Answer` 节「修复与复审循环定稿摘要」；
- `.scratch/test-case-design-json-sources/issues/10-review-runtime-and-model-params.md` 的 `已确认的子决策` 第 1～3 条与 `Answer` 节「审核运行材料、台账、模型参数与第 6/7 步衔接定稿摘要」；
- `.scratch/test-case-design-json-sources/issues/04-mechanical-script-one-pass.md` 的 `Question` 节「已确认的子决策」第 8 条脚本文件组织与子命令契约；
- `.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束`、`模块清单与职责`（脚本入口、`loader`、`vocab`、`report`、`diff`、`rereview` 各行）、`依赖方向`、`跨模块抽象`、`技术选型与部署形态`、`架构原则与跨阶段约束` 各节；
- `.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）；
- `.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节（整份不适用）；
- `.scratch/test-case-design-json-sources/stages/stage-design-5-1.md` 的 `公开接口清单（判据 3）` 节（`tcd.loader`、`tcd.report`、`scripts/check_docs.py`）；
- `.scratch/test-case-design-json-sources/stages/stage-design-5-4.md` 的 `公开接口清单（判据 3）`、`输入输出契约（判据 4）`、`错误表达（判据 5）`、`数据结构（判据 8）`、`处理逻辑与判断顺序（判据 10）`（含「模型元素展开函数（共享）」「上下文索引口径」）、`模块内部抽象（判据 12）` 各节；
- `.scratch/test-case-design-json-sources/plan.md` 的「实施子阶段 5-5」小节；
- `plugin/skills/test-case-design/references/review-criteria.md` 的 `总则` 节、`判据组 1` 至 `判据组 8` 各节、`整体审查判据` 节、`复审判据与报告格式` 节；
- `plugin/skills/test-case-design/references/文档模板.md` 的 `三、测试模型规格说明` 至 `九、决策依据` 各节字段表与 `填写口径`；
- `plugin/skills/test-case-design/references/文档示例.md` 的六节 JSON 代码块；
- `plugin/skills/test-case-design/numbering.json`（当前内容 `{"extra_series": []}`）；
- 现行待改文件与只读参照：`plugin/skills/test-case-design/scripts/check_docs.py`（追加 `diff`、`prep-rereview` 解析与分派，更新 `USAGE`）、`plugin/skills/test-case-design/scripts/tcd/vocab.py`（追加复审材料与差异常量）、`plugin/skills/test-case-design/scripts/tcd/checks/_rules.py`（只改用法与退出码说明段）、`plugin/skills/test-case-design/scripts/tcd/loader.py`、`report.py`、`prepare.py`、`review.py`（只读参照，不改）、`plugin/skills/test-case-design/scripts/review_prep.py`（只作旧行为对照，本子阶段删除）、`tests/test-case-design/` 中本子阶段新增与同步的测试、`checks/verify.d/90-test-case-design.sh`（只读验证脚本）。

## Intent and the why

本实施子阶段收口阶段 5，交付三件互相衔接的事：

1. **`diff` 结构化差异**：按六个 JSON 文件名用 `git show` 读取基线与目标两版（目标可为提交或当前工作区，文件不存在按空结构处理），`json.loads` 后按主键 `id`（`DEC` 合并两数组按 `id`）做字段级深比较，写出固定结构的 `diff.json`：各系列新增/删除/改动 `id`、每个改动 `id` 的字段级前后值、`cov_changed_tcs`、`coverage_map` 变化行与新旧 `tc_refs` 并集、`common_preconditions` 变化、`model_trace` 变化涉及的 `TM`、`base_rev` 与 `empty_tree` 标注。不再使用旧 `review_prep.py` 的 Markdown 行号归条目逻辑。
2. **`prep-rereview` 复审范围与转派**：在主控制修复并提交之后运行，先以 `--base <FIX_BASE>` 与当前 `HEAD` 调 `diff` 算结构化差异，再按票 08 第 6.3 节机械算出复审应审清单 `S` 与降级全量三触发器。命中任一触发器时不生成 `rereview-brief.md`，输出 `reroute_to_full: true` 与全部命中原因并退 3；未命中时写出复审 brief（含判据读取说明、`S` 纯列表、`changed_fields` 差异表、跨条目上下文表、改动锚点口径对照附表）与只含 `S` 的 `## reconcile 应审键清单`，并写出本轮 `diff.json`，退 0。
3. **收尾**：删除 `scripts/review_prep.py`；同步 `check_docs.py` 入口、`vocab.py`、`_rules.py` 的用法与退出码（含 `prep-rereview` 退 3 与降级阈值公示）；重写 `tests/test-case-design/test_example.py` 按六节 JSON 校验 `文档示例.md` 与 `numbering.json`；补齐 `diff`、`prep-rereview` 与入口测试，使 `tests/test-case-design/test_*.py` 与 `checks/verify.d/90-test-case-design.sh` 的测试部分全过，且不在 `plugin/skills/test-case-design/` 下留测试材料。

为什么现在做：

1. 5-4 已交付全量审核的备料、对账与表 A；修复循环所需的「相对上一次审核看到的提交，改了什么」「哪些对象必须重新审」「改动太大或全局前提变了要不要降级全量」还没有脚本承载。没有这两个子命令，`S` 和降级判定只能靠主控制手估，容易漏审或误走单代理复审。
2. 票 08 第 6.3 节已把 `S` 的来源集合、一跳关联、订正链相邻、三个降级触发器与口径对照附表的匹配规则定死；票 09/10 已把 `FIX_BASE` 时序、复审报告四段结构与临时材料文件清单定死。本子阶段把这些条款落成可验证的 `diff.py` 与 `rereview.py`。
3. 旧 `scripts/review_prep.py` 仍留在插件目录，与新入口、六个 JSON 结构和 `--rules` 并存会给出过期口径；阶段 5 的测试（尤其 `test_example.py`）也仍按旧 `.md` 检查，必须在本子阶段同步清除，才能收口阶段 5。

## Goals, Non-Goals, Anti-Goals

### 设计范围（判据 1）

- 模块：`architecture-design.md` 的 `模块清单与职责` 节中的 `diff`、`rereview`、`脚本入口`、`vocab` 四个模块；`checks/_rules.py` 只改用法与退出码说明段。`loader`、`report`、`checks`、`numbering`、`prepare`、`review` 的代码本子阶段不改；高层设计不适用（`high-level-design.md` 的 `适用性` 节，`Status: frozen`），本份不按场景步骤写，不新建、不修改高层子文档。
- 处理范围：`requirements.md` 的 `范围内` 节「机械检查脚本」的 `diff`/`prep-rereview` 子命令契约、「复审」各行、「审核运行材料」复审轮追加文件行、`输入与取值范围` 节「退出码」「复审降级阈值」行、`正常结果` 与 `异常结果` 节对应的复审与降级行、`怎么算做完` 节「语义审核体系」「测试材料同步」行；票 08 第 3.1、6.2、6.3 节；票 09 第 1～9 条与票 08 移交第 1～3 条；票 10 第 1～3 条；`plan.md` 的「实施子阶段 5-5」小节。
- 输入：`diff` 接收产出目录、`--base`、可选 `--head`、`--out` 文件；`prep-rereview` 接收产出目录、`--base <FIX_BASE>`、`--out` 目录、至少一个 `--basis`、可选 `--src`/`--findings`/`--fix-notes`/`--user-summary`。两者只读六个 JSON、git 历史与指定输入文件；`rereview` 读 `references/review-criteria.md` 校验节标题并给出路径。
- 输出：`diff` 写指定文件的结构化差异 JSON；`prep-rereview` 写 `<out>/diff.json`，未命中触发器时再写 `<out>/rereview-brief.md`，命中时只在 stdout 输出转派字段与原因；`vocab.py` 追加复审材料常量；`check_docs.py` 与 `_rules.py` 更新用法与退出码；删除 `scripts/review_prep.py`；同步测试与 `test_example.py`。不写六个 JSON、不写产出目录、不写 `ledger.md`、不写 `report-rereview.md`、不生成 `findings.md`/`fix-notes.md`、不改 `shared.md`/`brief-1..8.md`/`report-1..8.md`。

### Goals

1. `diff` 的快照读取：`snapshot(root, rev)` 支持工作区（`rev is None`）与任意 git 提交/树（`rev` 为字符串）；工作区按六个固定文件名直接读文件，缺失按空结构；提交按仓库内相对路径用 `git show <rev>:<路径>` 读，文件不存在按空结构，文件存在但读不了、不是 UTF-8、不是合法 JSON、顶层不是对象均报输入/环境错。`rev` 无法解析为树对象时报错退 2，不得当空集。
2. `diff` 的结构化比较：七个系列（`TM`、`TCOV`、`TC`、`TP`、`DATA`、`ENV`、`DEC`；`DEC` 合并 `user_decisions` 与 `model_decisions` 按 `id` 先出现者为准）分别输出 `added`/`deleted`/`changed`；`changed_ids` 与 `changed_fields` 给出每个改动 `id` 的字段级前后值；所有数组按序列顺序比较（含 `ordered_tc_refs`）；`coverage_map` 按 `tcov` 比较 `tc_refs` 集合，输出变化行（含旧值、新值、并集）与当前存在 TC 组成的 `cov_changed_tcs`；输出 `changed_TM`（含 `model_trace.tm_refs` 变化涉及项）、`changed_TCOV`（含 `coverage_map` 变化行 `tcov`）、`global_precond_changed`、`common_preconditions` 新旧值、`model_trace` 变化标记与涉及 `TM`、`base_rev`、`empty_tree`。
3. `diff` 的输出与退出码：结果写 `--out` 指定文件（原子写，UTF-8 无 BOM、LF、末尾换行、非 BMP 安全）；成功退 0；用法、输入、环境或写入错误退 2；不写半截文件。
4. `prep-rereview` 的输入与校验：`--base`、`--out` 必需；`--basis` 至少一个；`--findings` 默认 `<out>/findings.md`、`--fix-notes` 默认 `<out>/fix-notes.md`；`<out>/rules.txt` 必须已存在；`<out>` 不能等于或位于产出目录内；`review-criteria.md` 必须存在且含 `## 总则`、`## 判据组 1`～`判据组 8`、`## 复审判据与报告格式` 各恰好一次；任一输入/环境/用法错误退 2，不写任何文件。
5. `prep-rereview` 的 `S`：按票 08 第 6.3 节全部来源计算——上轮不符合项文本中出现的全部内建编号（区间展开、按完整编号边界）、本轮 `changed_ids`、`cov_changed_tcs`、直接波及集 `Imp`（`DATA`/`ENV`/运行态 TC/`TCOV`/`TM`/`TP`/`DEC` 一源扇出，不二次扩散）、一跳紧邻（`TP` 下全部 TC、TC 在宿主 TP 中的前后邻、`DEC` 文本互提与订正链直接相邻），最后与当前六个 JSON 中实际存在且符合内建编号格式的条目编号取交集；按 `vocab.BUILTIN_PREFIXES` 前缀顺序与数字升序输出。
6. `prep-rereview` 的降级全量触发器：`common_preconditions` 变化、任一 `TM` 的 `model_form` 变化（含带 `model_form` 字段的新增/删除 `TM`，仅其它字段变化的已存在 `TM` 不触发）、或 `|S ∩ 当前全部 TC| > min(20, ceil(0.25 × 当前 TC 总数))`；命中任一即不生成 `rereview-brief.md`，向 stdout 输出 `reroute_to_full: true`、`命中原因：` 与全部命中原因，退 3；`<out>/diff.json` 仍写出。
7. `prep-rereview` 的复审 brief：未命中触发器时写 `<out>/rereview-brief.md` 并退 0；固定包含 `## 判据读取说明`、`## 材料绝对路径`、`## reconcile 应审键清单`（只含 `S`，空写 `（无）`，供 `reconcile --brief ... --report ...` 直接读取）、`## changed_fields 差异表`、`## 跨条目上下文表`（`S` 内条目的原文与直接引用对象：`DATA`/`ENV` 原文、`pre_tc_refs` 闭包前置 TC 摘要、`TCOV` 展开模型元素原文、所在 `TP` 信息、相关 `DEC` 摘录）、`## 改动锚点口径对照附表`（基准为 `input`/`expected` 变化或 `cov_changed_tcs` 的当前 TC，按 `data_refs` 交集、非空旗标交集、同 `TM` 且退出码/错误码交集从全库当前 TC 筛出对照 `TC`，列出其 `id`/`input`/`preconditions`/`expected` 原文并声明旧 `TC` 不进 `S`、不进已核对清单）。
8. 入口与用法：`check_docs.py` 登记 `diff`、`prep-rereview` 的参数解析与分派；`USAGE` 与 `_rules.py` 的用法段列出两个子命令、各自退出码含义（含 `prep-rereview` 退 3）与降级阈值 `min(20, ceil(0.25 × 当前 TC 总数))`；删除「其余子命令在后续子阶段提供。」；保留既有全部用法行与退出码行。
9. 收尾：删除 `scripts/review_prep.py`；重写 `tests/test-case-design/test_example.py`：从 `文档示例.md` 的六个文件节各取唯一 `json` 代码块，写成六个固定文件名 JSON 并复制 `numbering.json`，运行默认机械检查断言退 0 且 `0 个错误，0 个提示`，并校验 `numbering.json` 只为合法 `extra_series` 对象；删除旧版「全文不得出现 `被测对象`」与「全文不得出现环境名 `WSL2`/`Docker`/`本机 Windows`」两项全局文字检查（`review-criteria.md` 自身引用这些词，全局文本匹配会误报；脚本判定与文案检查归阶段 6 与语义审核）；新增 `test_diff.py`、`test_rereview.py`，同步 `test_check_docs.py`、`test_checks_legacy.py`、`test_tcd_foundation.py`；全量测试与验证脚本测试部分通过。

### Non-Goals

- 不修改 `loader.py`、`report.py`、`checks/`（含 `_rules.py` 的规则、词表、字段与阈值输出，只改用法与退出码段）、`numbering.py`、`prepare.py`、`review.py`；不修正 5-4 范围复审留下的非阻塞 minor（`prepare._tcov_section_lines` 只遍历 `ctx.tcovs`、`review.cmd_aggregate_reports` 的不可达兜底），不属本子阶段改动。
- 不改 `SKILL.md`、`references/` 下任何文件（含 `review-criteria.md`、`文档模板.md`、`文档示例.md`）、`README.md`、`numbering.json`、`plugin.json`、`marketplace.json`、`requirements.md`、`issues/` 或其他阶段文档；主控制如何调用子命令、如何写 `ledger.md`、复审报告由哪个子代理写、`Agent` 的 `model: "sonnet"` 等流程文字归阶段 6。
- 不做语义审查，不判断不符合项真伪，不生成复审报告，不解析 `findings.md` 的固定块结构（只提取其中出现的编号），不校验 `fix-notes.md` 内容质量；不生成或修改 `findings.md`、`fix-notes.md`、`report-rereview.md`、`ledger.md`、`rules.txt`、`shared.md`、全量 brief 或报告。
- 不实现基于 Markdown 行号或旧 `.md` 文件名的差异，不读取 `review_prep.py` 的任何代码、常量或数据结构；不在 `plugin/skills/test-case-design/` 下放测试材料；不执行被测程序、不运行测试项源码。
- 不新增外部依赖、配置文件、状态文件或后台进程；不写产出目录或 git 状态。

### Anti-Goals

- 在 `diff.py`、`rereview.py`、`check_docs.py` 中硬编码第二次文件名、固定标题、块标签或阈值字面量；文件名、标题、附注、转派输出固定串与阈值只在 `vocab.py` 定义（`diff.py` 按 `architecture-design.md` 的依赖表不得导入 `vocab`，所需六个文件名只用 `loader.SIX_FILES` 与 `loader.FILE_*` 常量）。
- 让 `diff` 导入 `vocab`/`prepare`/`checks`，或让 `rereview` 导入 `prepare`/`checks`/`review`/`numbering`；用反向导入、子进程调入口或复制整套 `prepare` 绕过架构依赖方向。
- 在 `diff` 中把基线/目标提交读不到、文件不是 UTF-8、JSON 解析失败或顶层不是对象静默当空集；把 `git show` 失败与非存在路径混为一谈后吞错；用工作区替代 `prep-rereview` 要求的当前 `HEAD` 快照；使用 `HEAD~1` 当基线。
- 把 `S` 写成不含一源扇出或含二次扩散的近似集；把 `coverage_map` 仅换序当作变化行；把 `CovChanged` 的旧 `TC`、已删除编号或不存在的编号放进 `S`；把口径对照附表的对照旧 `TC` 并进 `S` 或 `## 应审键清单`；把全量 `brief-1..8.md` 的应审键复用到复审对账。
- 命中降级全量触发器时仍生成或覆盖 `rereview-brief.md`，或退 0/2 代替 3；把三条触发器只报第一条原因；把 `reroute_to_full: true` 输出到文件而不是 stdout。
- 在材料、报告路径或错误文本里输出码点大于 U+FFFF 的字符或 U+FE0F；用时间戳、随机数、目录遍历顺序或字典无序迭代制造不稳定输出；写出半截文件后再报错。
- 把 `test_example.py` 改成跳过或只解析 JSON 不跑机械检查；在测试里把临时仓库建在仓库工作树内或提交测试产物。

## Constraints

### 上层约束的承接（判据 2）

| 上层约束（来源） | 本设计做法 |
|:---|:---|
| 外部强加：`plugin/` 整目录拷贝，测试材料、临时文件不得放入 `plugin/skills/test-case-design/`（`architecture-design.md` 的 `外部强加的约束` 节） | 测试只放 `tests/test-case-design/`；`plugin/skills/test-case-design/` 下只新增 `scripts/tcd/diff.py`、`rereview.py`，修改入口、`vocab.py`、`_rules.py` 并删除 `scripts/review_prep.py` |
| 外部强加：脚本在用户本机用 Python 3 运行，依赖本地 `git` 命令读取提交历史（`architecture-design.md` 的 `外部强加的约束` 节） | 只用标准库（`json`、`math`、`os`、`re`、`subprocess`、`tempfile`、`pathlib`、`dataclasses`）；`git` 调用经 `subprocess.run` 列表传参，不拼 shell；不引入第三方依赖 |
| 外部强加：技能文本与脚本输出不得出现码点大于 U+FFFF 的字符与 U+FE0F（`architecture-design.md` 的 `外部强加的约束` 节） | `diff` 的 JSON 写文件与 stdout 摘要经 `report.write_json`/`report.emit`；`rereview` 的 brief 与 stdout 全部经 `report.safe_text`/`report.emit`；错误消息只用中文与 BMP 符号；测试断言不含非 BMP 字符（测试输入可用 `chr(0x1F600)` 构造） |
| 架构：脚本入口只做参数解析、子命令分派、用法/`--rules` 输出与退出码映射（`architecture-design.md` 的 `模块清单与职责` 节） | `check_docs.py` 只新增 `_run_diff` 与 `_run_prep_rereview` 两个参数解析段、两行分派和 `USAGE` 文本；差异计算、`S`、触发器和 brief 渲染全部在 `diff.py`/`rereview.py` |
| 架构：依赖单向，`diff` 依赖 `loader`、`report`（`architecture-design.md` 的 `依赖方向` 节） | `diff.py` 只导入 `loader`、`report` 与标准库；不导入 `vocab`，六个文件名用 `loader.SIX_FILES` 与 `loader.FILE_*`；报告/退出码用 `report.EXIT_*` |
| 架构：`rereview` 依赖 `loader`、`vocab`、`report`、`diff`（`architecture-design.md` 的 `依赖方向` 节） | `rereview.py` 只导入 `loader`、`vocab`、`report`、`diff` 与标准库；不导入 `prepare`/`checks`/`review`/`numbering`；元素展开与字面特征提取在 `rereview.py` 内按 5-4 设计同规则私有实现，不复制 `prepare` 整模块 |
| 架构：`diff` 的结构化差异结果是 `rereview` 复用的对外接口，不重复实现 JSON 比较逻辑（`architecture-design.md` 的 `跨模块抽象` 节） | `rereview` 调 `diff.compute(root, base, "HEAD")` 取结构化差异，调 `diff.snapshot(root, base)` 与 `diff.snapshot(root, "HEAD")` 取两版 `loader.Docs` 计算 `Imp` 与上下文；不自行比较 JSON 版本 |
| 架构：`vocab` 是规则编号、词表、枚举与阈值唯一取数处（`architecture-design.md` 的 `架构原则与跨阶段约束` 节） | 复审文件名、brief 标题、附注、转派固定输出串、阈值全部在 `vocab.py` 定义；`rereview.py` 只引用常量；降级阈值继续用既有 `vocab.REROUTE_TC_LIMIT=20` 与 `vocab.REROUTE_TC_RATIO=0.25` |
| 架构：语义判据文件按固定标题分节，脚本按组节定位（`architecture-design.md` 的 `架构原则与跨阶段约束` 节） | `rereview` 校验 `review-criteria.md` 的 `## 总则`、8 个 `## 判据组 N`、`## 复审判据与报告格式` 存在且唯一，brief 给出该文件绝对路径与读取节说明；不复制判据正文 |
| 架构：所有子命令只读六个 JSON、不改产出目录；审核材料只写调用方传入的临时材料目录或指定文件（`architecture-design.md` 的 `架构原则与跨阶段约束` 节） | `diff` 只写 `--out` 文件；`prep-rereview` 只写 `--out` 下的 `diff.json` 与 `rereview-brief.md`，拒绝 `--out` 等于或位于产出目录内；不改 root、git 状态、`rules.txt`、`findings.md`、`fix-notes.md`、`shared.md` 或全量材料 |
| 架构：退出码全局 0 成功、1 机械错或对账未过、2 用法/输入/环境错、3 仅 `prep-rereview` 降级全量转派（`architecture-design.md` 的 `架构原则与跨阶段约束` 节、`requirements.md` 的 `输入与取值范围` 节「退出码」行） | `diff` 退 0/2；`prep-rereview` 退 0/2/3；本子阶段其余命令不变；`USAGE` 与 `--rules` 写明各自退出码含义 |
| 需求：`diff` 用 `git show <rev>:<六 JSON 文件名>` 读取两版，文件不存在按空结构，按 `id` 深比较，`base` 读取/解析失败退 2，合法空树标 `empty_tree: true`，禁止旧 `.md` 行号逻辑（`requirements.md` 的 `范围内` 节「机械检查脚本」行、票 08 第 3.1 节） | `diff.snapshot` 按仓库根相对路径读取六个 `.json` 文件，用 `git ls-tree -r --name-only -z --full-name <tree>` 判定文件是否存在（`--full-name` 使产出目录为仓库子目录时输出的仍是仓库根相对路径），存在才 `git show`；缺失置空结构 `{}`；`base` 提交无法解析、存在文件读/解析失败、顶层非对象退 2；`empty_tree` 为基线六个文件全不存在 |
| 需求：`prep-rereview` 先算 `S` 与三触发器；命中不生成复审 brief、输出 `reroute_to_full: true` 与全部原因、退 3；未命中生成复审 brief 与只含 `S` 的对账清单、退 0（`requirements.md` 的 `范围内` 节「机械检查脚本」「复审」行、票 08 第 6.3 节） | `cmd_prep_rereview` 完成全部校验与 `S` 计算后再写；命中写 `diff.json`、不触碰 `rereview-brief.md`、打印转派字段与全部原因、退 3；未命中写 `diff.json` 与 `rereview-brief.md`、退 0 |
| 需求：`FIX_BASE` 恒为上一次派出的语义审核看到的 `HEAD`，`prep-rereview` 以 `--base <FIX_BASE>` 与当前已提交干净 `HEAD` 比较（`requirements.md` 的 `范围内` 节「复审」行、票 09 第 3 条与票 08 第 6.3 节第 1 点） | `prep-rereview` 固定以 `diff.compute(root, base, "HEAD")` 比较 `--base` 与当前 `HEAD`，不读工作区，不用 `HEAD~1`；`--base` 由调用方传入旧 `FIX_BASE`；滚动由主控制/阶段 6 流程负责，脚本不改台账 |
| 需求：复审 `reconcile` 只对 `S` 对账，不复用全量 brief 清单（`requirements.md` 的 `范围内` 节「复审」行、票 09 票 08 移交第 3 条） | `rereview-brief.md` 含 `## reconcile 应审键清单` 且只写 `S`；`review.cmd_reconcile` 已支持 `--brief <rereview-brief.md> --report <report-rereview.md>` 单对模式，本子阶段不改其行为，只在测试中验证可对接 |
| 需求：临时材料目录、扩展名与最小文件集合（`requirements.md` 的 `范围内` 节「审核运行材料」行、票 10 第 1 条） | 复审写入 `diff.json`（机器格式）与 `rereview-brief.md`（Markdown）；`findings.md`、`fix-notes.md`、`rules.txt` 由主控制准备且只读；`report-rereview.md` 路径写进 brief 交给子代理写，脚本不创建 |
| 需求：严格枚举全等、非 BMP 安全、变更材料写固定规则（`requirements.md` 的 `输入与取值范围` 节「枚举与值域」「数值与规模边界」行） | `rereview` 用 `vocab.DEC_CORRECTION_RE`/`DEC_REVOKE_RE` 匹配订正前缀，用 `vocab.LITERAL_PATTERNS` 提取引号字面量，用 `loader.ref_numbers` 展开编号区间；所有文本经 `safe_text`；不执行被测代码 |

### 非功能约束的详细层应对（判据 13）

`nonfunctional-requirements.md` 为整份不适用结论文档，本设计无适用约束；本子阶段不新增并发、超时、重试或性能上限需求。仅沿用「一次运行只读处理、无网络调用、无后台进程、有限集合遍历有显式终止条件」的脚本形态；`S` 的闭包与一跳查找用已访问集合防环，编号区间展开受 `loader.RANGE_SPAN_MAX` 限制。

## Approaches

- 方案 A（采用）：`diff.py` 提供快照读取 `snapshot(root, rev)`、比较 `compute(root, base, head)` 与命令行执行 `cmd_diff`；`rereview.py` 通过 `diff.compute` 取结构化差异、通过 `diff.snapshot` 取基线与当前 `HEAD` 的 `loader.Docs` 计算 `Imp`、一跳与上下文，自己渲染 `diff.json` 与 `rereview-brief.md`。`rereview` 不能导入 `prepare`（架构依赖表无该边），因此元素展开、命令/旗标/退出码/错误码/字面量提取、订正链与闭包等私有辅助在 `rereview.py` 内按 5-4 设计同规则实现，不另建共享模块。代价是 `rereview` 内有一份与 `prepare` 口径相同但私有实现的展开与特征提取代码；换来依赖方向不改，`diff` 的 JSON 比较逻辑只实现一处。
- 方案 B（不采用）：把元素展开、特征提取抽到 `loader.py` 或新 `tcd/common.py`，两边共用。可少一份实现，但前者把展示性展开塞进只负责读入与索引的 `loader`，后者新增架构表未列的模块，都要退回 `architecture-design.md` 重审；且本子阶段改 `prepare.py` 会触及已验收的 5-4 文件。按「不改变架构模块边界」取舍，不采用。
- 方案 C（不采用）：让 `rereview` 直接导入 `prepare` 的私有展开与特征函数。代码最少，但违反 `architecture-design.md` 的依赖方向（`rereview` 只能依赖 `loader`、`vocab`、`report`、`diff`）和「功能模块互不导入」，不采用。
- 方案 D（不采用）：`prep-rereview` 不调 `diff` 模块，只读主控制事先用 `diff` 子命令写好的 `diff.json`。少一次读取，但主控制可能忘记重算或复用上一轮旧文件，且 `S` 与 `diff.json` 可能来自不同基线；架构明确 `rereview` 复用 `diff` 的结构化结果。改为 `prep-rereview` 用 `--base` 自行算并覆盖写出本轮 `diff.json`，保证两者同源；`diff` 子命令仍独立可供主控制查看或给全量组 8 准备基线差异。
- 方案 E（不采用）：`diff` 输出整份新旧六个 JSON 快照给 `rereview`。`rereview` 不必再读 git，但 `diff.json` 变成两份方案副本，文件大且与结构化差异混在一起；`snapshot` 接口直接返回 `loader.Docs` 更清楚，`diff.json` 只留差异事实。
- 候选实现选择：`diff` 的基线/目标文件存在性用 `git ls-tree -r --name-only -z --full-name <tree>` 一次取仓库根相对的路径集合判定，而不是对每份文件用 `git cat-file -e` 猜测退出码含义；缺失与读取失败因此能明确区分。`git` 调用全部用 `subprocess.run([...], capture_output=True)`，不触发 shell。`test_example.py` 按 `文档示例.md` 的二级标题里的文件名定位六节，而不是按旧顺序或旧 `.md` 名称映射。

## 模块职责与依赖

```text
scripts/check_docs.py（改：新增 diff / prep-rereview 解析与分派，更新 USAGE）
   ├── tcd/diff.py（新增）      结构化差异、按提交/工作区读取六个 JSON 快照
   ├── tcd/rereview.py（新增）  S、降级触发器、复审 brief 与 diff.json 写出
   ├── tcd/vocab.py（追加）     复审文件名、固定标题、附注、转派固定串
   └── tcd/checks/_rules.py（只改用法与退出码段）
        loader / report（不改；rereview 用 loader.Docs 与 vocab 常量）
        scripts/review_prep.py（删除）
```

- `diff.py`：对外 `snapshot`、`compute`、`cmd_diff`；内部按 `loader.SIX_FILES` 读工作区或 git 树、按七个系列建 `loader.Docs` 与 id 映射、规范化深比较、生成 `coverage_map` 变化行与 `changed_TM`/`changed_TCOV`、原子写 JSON 与打印摘要。
- `rereview.py`：对外 `PrepRereviewRequest`、`cmd_prep_rereview`；内部校验输入与判据标题、读取 findings/fix-notes、构建当前与基线索引、算 `Imp`/一跳/`S`、判断三触发器、渲染 `changed_fields` 差异表/上下文表/口径对照附表、原子写文件与输出转派原因。
- `vocab.py`：追加复审与差异文件名、brief 固定标题、附注、转派固定输出串；不复制已有 `BRIEF_KEYS_HEADING`、`CHECKED_HEADING`、`EMPTY_LIST_MARK`、`REROUTE_TC_LIMIT`、`REROUTE_TC_RATIO`。
- `checks/_rules.py`：只把 `_USAGE_LINES` 与 `_usage_section` 补上 `diff`/`prep-rereview` 用法、退出码与阈值说明，与 `check_docs.USAGE` 逐行一致；不改规则与词表输出。
- 入口 `check_docs.py`：只解析参数、调用 `diff.cmd_diff` 或 `rereview.cmd_prep_rereview`、返回退出码；不实现差异、`S` 或 brief 逻辑。
- 删除 `scripts/review_prep.py`：其 `scan-legacy` 已并入默认检查、`prefilter` 候选扫描已在 5-4 并入 `prep-review` 附件、`diff` 由本子阶段重构替代；仓库内不得留下对该文件的导入、引用或测试断言。

依赖方向：`check_docs.py → diff / rereview → loader / report`；`rereview → vocab`、`rereview → diff`；`diff` 不导入 `vocab`，`rereview` 不导入 `prepare`/`checks`/`review`/`numbering`；两者互不反向依赖。

## 公开接口清单（判据 3）

#### `scripts/check_docs.py` 命令行

```text
check_docs.py diff <产出目录> --base <提交> [--head <提交或工作区>] --out <文件>
check_docs.py prep-rereview <产出目录> --base <FIX_BASE> --out <临时材料目录>
    --basis <依据文件> [--basis <依据文件> ...]
    [--src <源码路径> ...] [--findings <文件>] [--fix-notes <文件>] [--user-summary <文件>]
```

- `diff`：位置参数恰好一个产出目录；`--base` 必填且只出现一次；`--head` 可选且只出现一次；`--out` 必填且只出现一次；不接受其他选项或多于一个位置参数；退 0/2。
- `prep-rereview`：位置参数恰好一个产出目录；`--base`、`--out` 各必填且只出现一次；`--basis` 至少一次、可重复；`--src` 可重复、可为 0 次；`--findings`、`--fix-notes`、`--user-summary` 各至多一次；不接受其他选项或多于一个位置参数；退 0/2/3。
- `USAGE` 与 `_rules.py` 的 `_USAGE_LINES`：在现有全部行之后、删除「其余子命令在后续子阶段提供。」，加入上两行用法、`diff` 退出码行、`prep-rereview` 退出码行（含 0/2/3 含义）与阈值说明行；两处文本逐行一致。

#### `tcd.diff`

```python
def snapshot(root: Path, rev: Optional[str]) -> loader.Docs: ...
def compute(root: Path, base: str, head: Optional[str] = None) -> dict[str, Any]: ...
def cmd_diff(root: Path, base: str, head: Optional[str], out: Path) -> int: ...
```

- `snapshot`：`rev is None` 读 `root` 工作区六份文件；`rev` 为字符串时读 git 该版本的六份文件；成功返回 `loader.Docs`（六份解析结果、`present` 标记与按来源数组建立的 `Entry` 索引）；任何读不到、不是 UTF-8、JSON 非法、顶层不是对象、提交不是合法树均抛 `loader.InputError`。只读，不写文件。
- `compute`：用 `snapshot(root, base)` 与 `snapshot(root, head if head not in (None, "工作区") else None)` 计算并返回固定结构的差异字典；`base_rev` 记 `base` 原文，`head_rev` 记 `head` 原文，`head` 为 `None` 时记 `"工作区"`；`empty_tree` 为基线六份文件全部不存在；任何快照错误抛 `loader.InputError`。
- `cmd_diff`：检查参数非空后调 `compute`，把结果写 `out`（`report.write_json` 原子写）并打印摘要；成功返回 `report.EXIT_OK`，输入/环境错误打印 `diff 输入错误：<原因>` 返回 `report.EXIT_USAGE`，写入失败打印 `写不了结构化差异：<out>（<原因>）` 返回 `report.EXIT_USAGE`。

#### `tcd.rereview`

```python
@dataclass(frozen=True)
class PrepRereviewRequest:
    root: Path
    out_dir: Path
    base: str
    basis: tuple[Path, ...]
    sources: tuple[Path, ...] = ()
    findings: Optional[Path] = None
    fix_notes: Optional[Path] = None
    user_summary: Optional[Path] = None

def cmd_prep_rereview(request: PrepRereviewRequest) -> int: ...
```

- `cmd_prep_rereview`：完成全部校验、差异计算、`S` 与触发器判断、文本渲染后写文件并打印结果；退 0（已生成 brief 与 diff.json）、3（降级全量转派）、2（用法/输入/环境/写文件错误）。`findings is None` 时用 `<out_dir>/findings.md`，`fix_notes is None` 时用 `<out_dir>/fix-notes.md`。

#### `tcd.vocab` 追加常量

| 常量 | 值 / 说明 |
|:---|:---|
| `DIFF_JSON` | `"diff.json"` |
| `FINDINGS_MD` | `"findings.md"` |
| `FIX_NOTES_MD` | `"fix-notes.md"` |
| `REREVIEW_BRIEF_MD` | `"rereview-brief.md"` |
| `REPORT_REREVIEW_MD` | `"report-rereview.md"` |
| `REREVIEW_TITLE` | `"# 复审 brief"` |
| `REREVIEW_CRITERIA_HEADING` | `"## 复审判据与报告格式"` |
| `REREVIEW_CRITERIA_SECTION` | `"## 判据读取说明"` |
| `REREVIEW_PATHS_SECTION` | `"## 材料绝对路径"` |
| `REREVIEW_DIFF_SECTION` | `"## changed_fields 差异表"` |
| `REREVIEW_CONTEXT_SECTION` | `"## 跨条目上下文表"` |
| `REREVIEW_SCOPE_SECTION` | `"## 改动锚点口径对照附表"` |
| `REREVIEW_SCOPE_NOTE` | 固定附注：`附表按字面特征聚类，不宣称语义完备；附表内旧 TC 只作只读对照，不进 S、不进 ## 已核对条目；只核对本轮改动 TC 与附表中相同输入条件与前置状态下旧 TC 是否直接口径矛盾，有则报在本轮改动 TC，判据填 R.1-口径，关联条目写旧 TC。` |
| `REROUTE_TO_FULL_LINE` | `"reroute_to_full: true"` |
| `REROUTE_REASONS_HEADING` | `"命中原因："` |
| `REROUTE_PRECOND_REASON` | `"common_preconditions 发生变化"` |
| `BRIEF_KEYS_HEADING`、`CHECKED_HEADING`、`EMPTY_LIST_MARK`、`RULES_TXT`、`USER_SUMMARY_MD` | 沿用 5-4 已有常量，不复制新值 |

降级阈值不另设包装常量：`rereview` 直接由既有的 `vocab.REROUTE_TC_LIMIT` 与 `vocab.REROUTE_TC_RATIO` 计算，不写第二份数字。

## 输入输出契约（判据 4）

### `diff` 输入

- `<产出目录>`：必须存在且为目录；读取提交版本时必须是 git 工作区内的目录（用 `git -C <产出目录> rev-parse --is-inside-work-tree` 输出 `true` 判定），并用 `git -C <产出目录> rev-parse --show-prefix` 得到相对仓库根的前缀，六个文件名按「前缀 + 固定文件名」定位；前缀为空时直接用文件名。
- `--base <提交>`：必填、非空字符串；按 git 树对象解析（`git -C <root> rev-parse --verify --quiet <base>^{tree}`），解析成功才允许读取；可以是提交、树对象或空树哈希。解析失败退 2，不能当空集。
- `--head <提交或工作区>`：可选、非空字符串；给出 `"工作区"` 或未给出时读工作区当前六个文件（直接用 `root / 文件名` 读盘）；给出其他字符串时按 git 树对象解析并读该版本。解析或读取失败退 2。
- `--out <文件>`：必填、非空路径；父目录必须存在且为目录、目标不能是目录；写入失败退 2；成功时覆盖已有文件。
- 文件存在性判定：对 git 版本使用 `git -C <root> ls-tree -r --name-only -z --full-name <tree>` 取仓库根相对路径集合（`--full-name` 保证产出目录是仓库子目录时输出也不带目录前缀裁剪，与 `prefix + name` 同口径）；某六个文件不在集合内 → 该文件按空结构 `{}`，`present` 记 `False`；在集合内 → `git -C <root> show <tree>:<仓库内相对路径>` 读字节，按 UTF-8 解码，`json.loads` 解析，顶层必须是 JSON 对象（字典），否则输入/环境错退 2。工作区读取：路径不存在 → 空结构 `{}`；存在但读不了、不是 UTF-8、JSON 非法或顶层不是对象 → 退 2。六个文件允许部分存在；`empty_tree` 仅当基线六个文件全部不存在时为真。
- 六个文件名与读写顺序按 `loader.SIX_FILES`；不读其他文件、不执行 git 写操作。

### `diff` 输出 JSON

UTF-8 无 BOM、`ensure_ascii=False`、缩进 2、换行 `\n`、末尾一个换行；所有字符串经 `report.safe_text`；键序固定如下：

| 顶层键 | 类型 | 内容 |
|:---|:---|:---|
| `base_rev` | string | `--base` 原文 |
| `head_rev` | string | `--head` 原文；未给出时 `"工作区"` |
| `empty_tree` | bool | 基线六个文件全部不存在时为 `true` |
| `series` | object | 七个固定键 `TM`、`TCOV`、`TC`、`TP`、`DATA`、`ENV`、`DEC`；每个值为 `{"added": [id...], "deleted": [id...], "changed": [id...]}`，三列表各自按 `id` 前缀内数字升序（无法解析按字符串兜底） |
| `changed_ids` | string[] | 七个系列 `added`、`deleted`、`changed` 的并集，按系列顺序 `TM, TCOV, TC, TP, DATA, ENV, DEC`，同系列按数字升序，不重复 |
| `changed_fields` | object | 键为每个 `changed_ids` 中的 `id`；值为「字段名 → `{"before": 旧值或 null, "after": 新值或 null}`」；只列两版中至少一侧存在且值不同的字段；字段在另一版缺失或条目新增/删除时该侧值为 `null`；字段名按字典序输出 |
| `changed_TM` | string[] | `series.TM` 三个列表的并集 + `model_trace.changed_tm_refs`，按 `TM` 编号升序去重 |
| `changed_TCOV` | string[] | `series.TCOV` 三个列表的并集 + `coverage_map.changed_rows` 的每个 `tcov`，按 `TCOV` 编号升序去重 |
| `cov_changed_tcs` | string[] | 所有变化 `coverage_map` 行的 `union` 中、在当前版本 `TC` 条目集合里的编号，去重按数字升序 |
| `coverage_map` | object | 仅一个键 `changed_rows`，为数组；每项 `{"tcov": str, "before": 旧 tc_refs 或 null, "after": 新 tc_refs 或 null, "union": [str...]}`；行按 `tcov` 数字升序；`before`/`after` 为 `null` 表示该版本没有该 `tcov` 行；`union` 为旧 `tc_refs` 去重保序后接新 `tc_refs` 中未出现者 |
| `global_precond_changed` | bool | 两版 `common_preconditions` 字符串是否不同（缺失或非字符串按空串） |
| `common_preconditions` | object | `{"before": str, "after": str}`，缺失或非字符串记空串 |
| `model_trace` | object | `{"changed": bool, "changed_tm_refs": string[]}`；两版 `model_trace` 规范化深比较不同时 `changed=true`，`changed_tm_refs` 为两版 `model_trace[]` 各条目 `tm_refs` 字符串并集按 `TM` 编号升序；未变化时为空数组 |

- 七个系列的来源：`TM`←`Test Model Specification.json` 的 `models[]`；`TCOV`←`Test Case Specification.json` 的 `coverage_items[]`；`TC`←同文件的 `cases[]`；`TP`←`Test Procedure Specification.json` 的 `procedures[]`；`DATA`←`Test Data Requirements.json` 的 `data_items[]`；`ENV`←`Test Environment Requirements.json` 的 `environment_items[]`；`DEC`←`Decision Basis.json` 的 `user_decisions[]` 与 `model_decisions[]` 合并。只取数组中的对象且 `id` 为字符串的条目，同系列同 `id` 多次出现以先出现者为准；六个数组之外的顶层字段不参与按 `id` 比较（`coverage_map`、`model_trace`、`common_preconditions` 单独比较）。
- 字段值相等的判定：把两侧值按 `json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))` 规范化后比较字符串是否相等；数组顺序参与比较，对象键顺序不参与。`null` 只用于表示字段在该版本缺失或条目新增/删除侧不存在（合法六 JSON 的字段值不为 `null`）。
- `coverage_map` 比较：两版各按 `coverage_map[]` 顺序建立 `tcov` → `tc_refs`（只取字符串元素，去重与否按原数组；同一 `tcov` 重复行先出现者为准）。某 `tcov` 两版都无行则跳过；两版都有行且 `set(旧 tc_refs) == set(新 tc_refs)` 不算变化（仅换序不算）；只要一版有行另一版无行，或两边集合不同，即为变化行。`series.TCOV` 的变化仍按对象字段比较独立计算。
- `changed_TC`、`changed_TP`、`changed_DATA`、`changed_ENV`、`changed_DEC` 不另设顶层键；由使用方从 `series` 对应三个列表取并集（`rereview` 与测试按此计算）。

### `prep-rereview` 输入

- `<产出目录>`：必须存在且为目录；git 工作区前置由 `diff` 快照校验（不在 git 工作区内退 2）；六个 JSON 的当前版本按 `HEAD` 快照读取（调用 `diff.snapshot(root, "HEAD")`），不读工作区未提交文件；缺文件按空结构（与 `diff` 一致），文件存在但读/解析/顶层对象校验失败退 2。
- `--base <FIX_BASE>`：必填、非空字符串；交给 `diff.compute(root, base, "HEAD")` 与 `diff.snapshot(root, base)`；基线读不到、解析失败或非对象退 2。
- `--out <临时材料目录>`：不能等于或位于产出目录内（`Path.resolve()` 比较）；存在时必须是目录，不存在时逐级创建；创建或写入失败退 2。
- `--basis <文件>`：至少一个；每个必须是存在、可读的 UTF-8 文件（不接受目录）；按传入顺序记绝对路径写进 brief；读不了退 2。
- `--src <路径>`：可选、可多个；每个必须存在（文件或目录）；按传入顺序记绝对路径；不存在退 2。未提供时 brief 统一写「未提供源码路径，对照测试依据审，不因未查源码报不符合」。
- `--findings <文件>`：可选；缺省为 `<out>/findings.md`；必须存在、可读 UTF-8 普通文件，内容可为任意 Markdown 文本（不要求固定块结构，空文件允许）；读不了或不是 UTF-8 退 2。用于提取上轮不符合项编号并原路径列进 brief。
- `--fix-notes <文件>`：可选；缺省为 `<out>/fix-notes.md`；必须存在、可读 UTF-8 普通文件；内容不参与 `S` 计算，只原路径列进 brief 供复审子代理阅读；读不了退 2。
- `--user-summary <文件>`：可选；给出时必须存在、可读 UTF-8 普通文件，绝对路径列进 brief；未给出时 brief 写「未提供用户输入摘要」；不复制文件。
- `<out>/rules.txt`：必须已存在且为文件（由主控制用 `check_docs.py --rules` 写出）；缺失退 2；不读取、不改写其内容。
- 判据文件：按脚本所在位置定位 `plugin/skills/test-case-design/references/review-criteria.md`；必须存在、可读 UTF-8，并按行检查二级标题：`## 总则` 恰好一次；`## 判据组 N：`（N=1..8，行以 `## 判据组 N：` 开头）每个恰好一次；`## 复审判据与报告格式` 恰好一次；缺、重复或读不了退 2。
- 输入文件之间允许路径重合（例如 `--findings` 指向 `<out>/findings.md`）；所有输入只读，脚本不创建、不删除、不改写它们。

### `prep-rereview` 输出：stdout 与退出码

- 命中降级全量触发器（退出码 3，顺序固定）：
  ```text
  reroute_to_full: true
  命中原因：
  - <原因 1>
  - <原因 2>
  ```
  原因顺序固定为：① `common_preconditions 发生变化`（若命中）；② 每个 `model_form` 变化的 `TM` 按 `TM` 编号升序各一行，格式 `模型形态发生变化：TM-n（旧值 → 新值）`（新增写 `新增，model_form=<值>`，删除写 `删除，原 model_form=<值>`，旧/新值缺失显示 `（无）`）；③ 阈值原因 `波及 TC 条数 <K> 超过降级阈值 <T>（min(<20>, ceil(<0.25> × 当前 TC 总数 <N>))）`，数字按常量实际值输出（`20`、`0.25`）。全部命中原因都要列出。
- 未命中（退出码 0）：`已生成复审材料：diff.json、rereview-brief.md（S 共 <K> 键；目录：<out 绝对路径>）`。
- 输入/环境/写文件错误（退出码 2）：`prep-rereview 输入错误：<原因>` 或 `写不了复审材料：<路径>（<原因>）`。所有 stdout 经 `report.emit`。

### `prep-rereview` 输出：`<out>/diff.json`

与 `diff` 子命令 `--head HEAD` 写出的结构完全相同（同一 `diff.compute` 结果、同一 `report.write_json` 序列化与 `head_rev` 字段值 `"HEAD"`）。每轮运行按 `--base` 重算并原子覆盖；即使命中降级全量也写出。该文件不在命中降级时被跳过。

### `prep-rereview` 输出：`<out>/rereview-brief.md`

UTF-8 无 BOM、LF、末尾一个换行，全文经 `report.safe_text`；固定章节顺序如下，标题用 `vocab` 常量原文写出：

1. `# 复审 brief`
2. `## 判据读取说明`
   - 判据文件绝对路径（`review-criteria.md`）；明确要求读取 `## 总则`、`## 判据组 1` 至 `## 判据组 8`、`## 复审判据与报告格式`，说明 `## 整体审查判据` 不适用于复审；
   - 复审范围是 `S` 内每个对象，应用 1～8 组全部适用判据，机械项一律不查不报；`S` 由脚本机械算出，旧 `TC` 不进 `S` 与 `## 已核对条目`；
   - 报告写到 `<out>/report-rereview.md`（绝对路径，唯一允许写的文件），四段结构照 `## 复审判据与报告格式`：`## 上轮不符合项复核`、`## 新引入问题与波及核对不符合项`、`## 范围外观察`、最后的 `## 已核对条目`；`## 已核对条目` 每行一个 `S` 内完整编号，须覆盖 `S` 全集；
   - `R.1-口径` 用法（报在本轮改动 TC 上，`关联条目` 写对照旧 TC）；
   - 工具硬边界：只读六个 JSON、依据文件、brief 给定材料、`review-criteria.md`、源码路径与报告路径；不改六个 JSON 与 git 状态；不派子代理；不执行被测程序；不运行临时脚本验证被测行为；只写自己的报告文件。
3. `## 材料绝对路径`
   - 六个 JSON 的绝对路径（按 `loader.SIX_FILES` 顺序，逐行）；
   - `review-criteria.md` 绝对路径；
   - `findings` 实际路径与 `fix-notes` 实际路径（绝对路径）；
   - `<out>/diff.json` 绝对路径；
   - `<out>/rules.txt` 绝对路径；
   - `--basis` 每个文件的绝对路径（按传入顺序）；
   - `--src` 每个路径的绝对路径（按传入顺序）或未提供源码路径说明；
   - `--user-summary` 绝对路径或「未提供用户输入摘要」；
   - `<out>/report-rereview.md` 绝对路径（标为唯一可写文件）。
4. `## reconcile 应审键清单`
   - 本段只写 `S` 的纯列表：标题后到下一个 `## ` 标题前，每行一个完整编号或单个 `（无）`；键序按 `vocab.BUILTIN_PREFIXES` 的前缀顺序（`TM, TCOV, TC, TP, DATA, ENV, DEC`）再按数字升序；不写列表符号、说明或其他文字。`review.cmd_reconcile` 按既有解析规则读此段，差集对象就是 `S` 全集。
5. `## changed_fields 差异表`
   - `### 条目字段变化`：Markdown 表头 `| 条目 | 变更 | 字段 | 旧值 | 新值 |`；对 `changed_ids` 按系列顺序逐条输出，每条状态由 `series` 判定为 `新增`/`删除`/`修改`；每个变化字段一行，字段按字典序；值用单行 JSON 文本（字符串带引号，数组/对象按 JSON，`null` 写 `（无）`），表格单元里的 `|` 转义为 `\|`、换行不会出现（JSON 已转义）；无任何变化写 `（无）`。
   - `### coverage_map 变化`：表头 `| tcov | 旧 tc_refs | 新 tc_refs | 并集 |`；按 `coverage_map.changed_rows` 顺序输出；`null` 或空列表写 `（无）`，列表用 `、` 连接；无变化写 `（无）`。
   - `### 顶层字段变化`：两行固定格式 `common_preconditions：<有变化/无变化>`（有变化时随后给出旧值与新值原文，代码块或引用块）与 `model_trace：<有变化/无变化>`（有变化时列出 `changed_tm_refs` 或 `（无）`）。
6. `## 跨条目上下文表`
   - 按 `S` 排序逐条输出 `### <id>`；先列该条目当前完整原文（`json.dumps(..., ensure_ascii=False, indent=2)` 代码块，按原字段；找不到写 `（未找到）`）；再按条目类型输出下表内容，空列表或缺失写 `（无）`：
     | 条目类型 | 必列直接关联上下文 |
     |:---|:---|
     | `TC` | `引用的 DATA 原文`（按 `data_refs` 顺序列完整 DATA 对象）、`引用的 ENV 原文`（按 `env_refs`）、`pre_tc_refs 传递闭包前置 TC 摘要`（每个前置 `TC-x：goal=…；preconditions=…；input=…；expected=…`，压缩连续空白）、`覆盖的 TCOV 与模型元素展开`（每个覆盖 TCOV 的完整对象 + 逐 `trace_refs` 按所属模型展开元素，口径照 5-4 设计「模型元素展开函数（共享）」）、`所在 TP 信息`（每个宿主 TP 完整对象 + 位次）、`相关 DEC 摘录`（`decision`/`alternatives`/`rationale` 文本提到该 TC 的当前 DEC，列 `DEC-n｜step｜decision｜rationale`） |
     | `TCOV` | `trace_refs 元素展开`（逐 `tm_ref` 与 `element_ids` 展开）、`覆盖它的 TC 摘要`（`coverage_map` 中该 TCOV 的当前 TC 行，`TC-x：goal=…；input=…；expected=…`） |
     | `TP` | `下辖 TC 摘要`（按 `ordered_tc_refs` 顺序）、`引用的 DATA/ENV 原文`（按 `data_refs`/`env_refs` 列完整对象） |
     | `DATA` | `引用它的 TC 摘要`、`引用它的 TP 编号`（按 `data_refs`） |
     | `ENV` | `引用它的 TC 摘要`、`引用它的 TP 编号`（按 `env_refs`） |
     | `TM` | `引用它的 TCOV 与展开`（当前 `trace_refs` 含该 `TM` 的 TCOV 完整对象与元素展开） |
     | `DEC` | `订正链直接相邻 DEC`（它订正的或订正它的当前 DEC）、`文本提及的 DEC`（`decision`/`alternatives`/`rationale` 中提及的当前 DEC，列 `DEC-n｜decision`） |
   - 展开规则以 5-4 设计同节为准，`rereview.py` 私有实现同口径（不导入 `prepare`）：状态转移全状态为 `状态「元素」`，其余按转换展开；判定表按规则与桩展开；分类树沿父链路径；等价类按类字段；组合原样；边界值按区间与 `Decimal(str(x))` 计算点值集；场景按角色与步骤展开。摘要里的原文压缩连续空白但不改字；完整对象保留原文。
7. `## 改动锚点口径对照附表`
   - 先原样输出 `vocab.REREVIEW_SCOPE_NOTE`。
   - 基准 TC 集合 = 当前 `TC` 中满足任一条件的条目：`"input"` 或 `"expected"` 出现在 `changed_fields[TC]` 的字段里；或该 `TC` 属于 `cov_changed_tcs`。按 `TC` 数字升序；空时写 `（无）`。
   - 每个基准 TC 一块 `### <TC-id>`，先列出脚本从当前条目提取的特征：`命令主词`（`input` 压缩空白后第一个匹配 `^[A-Za-z][A-Za-z0-9_.-]*$` 的词，无写 `（无）`）、`旗标`（按 `(?:^|\s)--?[A-Za-z][\w-]*` 提取、去首尾空白、去重按原文排序）、`data_refs`（去重保序）、`退出码`（`expected` 按 `退出码[为是]?\s*(\d+)`、`exit(?:\s+code)?\s*[=:]?\s*(\d+)`、`exit\s+(\d+)` 提取）、`错误码`（`expected` 按 `\b[A-Z][A-Z0-9_]{2,}\b` 提取）、`引号字面量`（`expected` 按 `vocab.LITERAL_PATTERNS` 提取并去首尾定界符）、`所属 TM`（该 TC 覆盖的 TCOV 的 `trace_refs[].tm_ref` 并集，按 `TM` 编号升序）。
   - 匹配对象 = 全库当前 `TC` 中除基准 TC 自身外的所有当前 `TC`（含 `S` 外未改旧 TC）；命中至少一项强特征：① 与基准的 `data_refs` 集合有非空交集；② 双方旗标集合均非空且有交集；③ 与基准有共同 `TM` 且双方 `退出码 ∪ 错误码` 集合有非空交集。命中列表按 `TC` 数字升序，每条写命中的特征说明（如 `data_refs 交集：DATA-1`、`旗标交集：--dry-run`、`同 TM=TM-1 且代码交集：0`），并列出该对照 TC 的 `id`、`input`、`preconditions`、`expected` 原文（代码块，不改字）；无命中写 `（无）`。
   - 附表只读；匹配到的 TC 只写入附表，不加入 `S`、不写入 `## reconcile 应审键清单`、不改变任何其他输出。

### `check_docs.py --rules` 与 `USAGE` 输出

- `USAGE` 新增：
  - `  check_docs.py diff <产出目录> --base <提交> [--head <提交或工作区>] --out <文件>`
  - `  check_docs.py prep-rereview <产出目录> --base <FIX_BASE> --out <临时材料目录> --basis <依据文件> [--basis <依据文件> ...] [--src <路径> ...] [--findings <文件>] [--fix-notes <文件>] [--user-summary <文件>]`
  - `diff 退出码：0 结构化差异已写出；2 用法、输入或环境错误（含基线/目标提交读不到或 JSON 解析失败）。`
  - `prep-rereview 退出码：0 已生成复审 brief 与对账清单；3 命中降级全量（输出 reroute_to_full: true 与命中原因，不生成复审 brief）；2 用法、输入或环境错误。`
  - `复审降级阈值：S 内 TC 条数大于 min(20, ceil(0.25 × 当前 TC 总数)) 时转全量审核。`（其中 `20`、`0.25` 由 `vocab.REROUTE_TC_LIMIT`、`REROUTE_TC_RATIO` 格式化生成，不写死第二份数字。）
- 删除 `其余子命令在后续子阶段提供。`；保留原有全部行。`_rules._USAGE_LINES` 与 `check_docs.USAGE` 逐行一致；`_rules._usage_section` 可把 `--base` 说明改为「默认检查的 `--base`：…」以区分两个新子命令的 `--base`，不改变规则与词表输出。

## 错误表达（判据 5）

- 所有面向调用方的结果、错误与摘要经 `report.emit`；退出码用 `report.EXIT_OK`/`EXIT_USAGE`/`EXIT_REROUTE`；不向 stderr 另写内容。
- 入口参数错误（未知选项、缺值、重复单值选项、空值、位置参数个数不对、必填选项缺失、`--basis` 未给）：打印具体原因一行与 `check_docs.USAGE`，退 2。错误文案沿用现有风格：`不认识的参数：<token>`、`<opt> 后面要跟一个<label>。`、`<opt> 只能出现一次。`、`<opt> 不能是空串。`、`diff 需要恰好一个位置参数：<产出目录>。`、`prep-rereview 需要恰好一个位置参数：<产出目录>。`、`diff 需要 --base <提交>。`、`diff 需要 --out <文件>。`、`prep-rereview 需要 --base <FIX_BASE>。`、`prep-rereview 需要 --out <临时材料目录>。`、`prep-rereview 至少需要一个 --basis <依据文件>。`
- `diff`：
  - 输入/环境类（`loader.InputError`）：打印 `diff 输入错误：<原因>`，退 2。原因来自 `diff.snapshot`：`读不到目录：<root>`、`产出目录不在 git 工作区内：<root>`、`读不到提交或不是合法树：<rev>`、`读不了文件：<name>（读不到或不是 UTF-8）`、`<name> 不是合法 JSON：<原因>`、`<name> 顶层不是对象`、`读取提交 <rev> 的 <name> 失败：<git stderr 或原因>`、`读取提交 <rev> 的文件列表失败：<原因>`。
  - 写入失败（`OSError`）：打印 `写不了结构化差异：<out>（<原因>）`，退 2。
  - 成功：打印 `已写出结构化差异：<out 绝对路径>（changed_ids <N>，base_rev=<base>，empty_tree=<true/false>）`，退 0。
- `prep-rereview`：
  - 校验/输入/环境错误（含 `diff` 抛出的 `loader.InputError`）：打印 `prep-rereview 输入错误：<原因>`，退 2。典型原因：`--out 不能等于或位于产出目录内：<out>`、`规则文件缺失：<out>/rules.txt（先用 check_docs.py --rules 写出）`、`读不了文件：<path>（读不到或不是 UTF-8）`、`判据文件不可用：<原因>`。
  - 写入失败：打印 `写不了复审材料：<路径>（<原因>）`，退 2。`diff.json` 先写、`rereview-brief.md` 后写；后者失败时前者可能已替换（文档化，不写半截文件）。
  - 命中降级全量：按「`prep-rereview` 输出：stdout 与退出码」打印，退 3。
  - 成功：打印摘要，退 0。
- 内部不变量破坏（例如 `diff.compute` 已返回但必要键缺失、正则假设失效）不吞掉：不写宽泛 `except Exception`，让异常上抛；只有已识别的 `loader.InputError` 与 `OSError` 转为退出码 2。

## 并发安全（判据 6）

- `diff.snapshot`：**是**。只读六个 JSON 或 git 仓库，无模块级可变状态，每次调用独立构造 `loader.Docs`。
- `diff.compute`：**是**。两个快照加纯内存比较，无共享可变状态。
- `diff.cmd_diff`：**否**（同一 `--out` 路径并发写由调用方串行；不同 `--out` 可并发；写文件用同目录临时文件 + `os.replace`，不产生半截文件）。
- `rereview.cmd_prep_rereview`：**否**。同一 `--out` 目录不可并发（会互相覆盖 `diff.json` 与 `rereview-brief.md`）；调用方按一次复审一轮串行调用。不同 `--out` 并发时只读 git 与输入文件，无模块级共享状态。
- 写文件均采用「同目录临时文件写出后 `os.replace` 到目标」；失败时删除本次临时文件；不引入锁，不写产出目录或其他系统位置。

## 接口宽度（判据 7）

| 公开函数 / 类型 | 参数个数 | 说明 |
|:---|:---|:---|
| `diff.snapshot(root: Path, rev: Optional[str]) -> loader.Docs` | 2 | 无万能类型 |
| `diff.compute(root: Path, base: str, head: Optional[str] = None) -> dict[str, Any]` | 3 | 返回 JSON 结果；`dict[str, Any]` 的 `Any` 是 `json.loads` 得到的未类型化 JSON 值，结构由本文固定，不是裸万能参数 |
| `diff.cmd_diff(root: Path, base: str, head: Optional[str], out: Path) -> int` | 4 | 刚好 4 个；入口直接传参，不再包请求对象 |
| `rereview.cmd_prep_rereview(request: PrepRereviewRequest) -> int` | 1 | 参数收进请求对象，避免 8 个散参数；无万能类型 |
| `rereview.PrepRereviewRequest` | 8 个字段 | 字段均为 `Path`、`str`、`tuple[Path, ...]` 或 `Optional[...]`；不含 `Any` |

内部私有函数允许在读取 JSON 后使用 `Any` 承载未类型化值；不暴露裸 `Any` 参数或返回值。

## 数据结构（判据 8）

### `PrepRereviewRequest`

| 字段 | 类型 | 可选 | 缺省 / 说明 | 创建后可变 |
|:---|:---|:---|:---|:---|
| `root` | `Path` | 否 | 产出目录；必须为目录 | 否（frozen） |
| `out_dir` | `Path` | 否 | 临时材料目录；不能等于或位于 `root` 内 | 否 |
| `base` | `str` | 否 | `FIX_BASE` 原文；按 git 树解析 | 否 |
| `basis` | `tuple[Path, ...]` | 否 | 至少一个；按传入顺序 | 否 |
| `sources` | `tuple[Path, ...]` | 是 | 缺省空元组；每个存在 | 否 |
| `findings` | `Optional[Path]` | 是 | `None` 表示 `<out_dir>/findings.md` | 否 |
| `fix_notes` | `Optional[Path]` | 是 | `None` 表示 `<out_dir>/fix-notes.md` | 否 |
| `user_summary` | `Optional[Path]` | 是 | `None` 表示未提供 | 否 |

### `diff` 结果结构（`diff.json`）

- 顶层键、类型、缺省与语义见「`diff` 输出 JSON」表；共 13 个顶层键，未超过 15 个；采用一个扁平对象而不是拆成多文件，因为 `diff.json` 是 `diff` 与 `rereview` 的单一结构化接口，拆分会引入多个需同步的文件。
- `series` 的固定顺序为 `TM`、`TCOV`、`TC`、`TP`、`DATA`、`ENV`、`DEC`；每个系列对象 3 个键。
- `coverage_map` 对象 1 个键 `changed_rows`；每行 4 个键：`tcov`（string）、`before`（string[] 或 null）、`after`（string[] 或 null）、`union`（string[]）。
- `model_trace` 对象 2 个键：`changed`（bool）、`changed_tm_refs`（string[]）。
- `common_preconditions` 对象 2 个键：`before`、`after`（string）。
- `changed_fields` 是动态映射：键为条目 id，值为字段名到 `{"before": JSON 值或 null, "after": JSON 值或 null}` 的映射；不固定字段数，按实际变化字段生成。
- 序列化：`json.dumps(data, ensure_ascii=False, indent=2)` 后 `report.safe_text`，加一个末尾 `\n`，UTF-8 无 BOM；键序按本设计的定义顺序插入；未知字段无（diff 不复制未知顶层键）。版本兼容不在本 JSON 内设版本键；旧字段只增不改时新键追加在末尾。

### 内部结构（不在公开接口）

- `diff` 内部：`_Snapshot` 不需要单独类型，直接使用 `loader.Docs`；系列来源表为 `(系列键, 文件名, 来源数组名)` 的固定元组；`_SeriesMap` 为 `dict[str, Any]` 的 `old`/`new` 映射。`rereview` 内部：`_Index` 一次性构造的当前/基线条目映射（按类型分字典、保持声明顺序、过滤合法内建编号）；特征表 `_TcFeatures`（`tc_id`、`command`、`flags`、`data_refs`、`exit_codes`、`error_codes`、`literals`、`tm_ids`），只在内存中使用，不序列化。内部结构均创建后只读（用元组/集合并避免修改）。
- 报告文件 `report-rereview.md` 由复审子代理写，脚本不解析、不生成；本子阶段不定义其内部解析结构，只依赖 `review.cmd_reconcile` 既有读取 `## 已核对条目` 的规则。

### 输出文件格式与序列化

- `diff.json`：按上节序列化规则；`report.write_json` 原子写；覆盖已有文件；不写 BOM。
- `rereview-brief.md`：UTF-8 无 BOM、`\n` 换行、末尾一个 `\n`；全文经 `report.safe_text`；不存在时间戳、随机值；所有列表按固定排序；原文代码块围栏长度大于内容中连续反引号最大长度（至少 3 个反引号）；表格单元里的 `|` 转义为 `\|`。
- 所有绝对路径用 `Path.resolve()` 的字符串形式；Windows 下统一由 `Path` 输出，不做手工字符串替换。

## 处理逻辑与判断顺序（判据 10）

### `diff.snapshot(root, rev)`

1. `root = Path(root)`；若 `not root.is_dir()` 抛 `loader.InputError("读不到目录：<root>")`。
2. 若 `rev is None`（工作区）：按 `loader.SIX_FILES` 顺序逐个处理：文件不存在 → `data[name] = {}`、`present[name] = False`；存在则读 UTF-8（`OSError`/`UnicodeDecodeError` → `InputError("读不了文件：<name>（读不到或不是 UTF-8）")`）、`json.loads`（`JSONDecodeError` → `InputError("<name> 不是合法 JSON：<exc>")`）、顶层必须 `dict`（否则 `InputError("<name> 顶层不是对象")`），`present[name] = True`。
3. 若 `rev` 为字符串（git 版本）：
   1. `subprocess.run(["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True, encoding="utf-8", errors="replace")`；非 0 或 stdout.strip() != "true" → `InputError("产出目录不在 git 工作区内：<root>")`；`FileNotFoundError`/`OSError` 启动 git → `InputError("运行 git 失败：<原因>")`。
   2. `git -C root rev-parse --show-prefix` 取仓库内相对路径前缀，去尾部换行，反斜杠转 `/`，非空时末尾补 `/`；失败 → `InputError("读取仓库内相对路径失败：<stderr>")`。
   3. `git -C root rev-parse --verify --quiet <rev>^{tree}` 解析树对象；非 0 或输出空 → `InputError("读不到提交或不是合法树：<rev>")`；得 `tree`（去掉换行）。
   4. `git -C root ls-tree -r --name-only -z --full-name <tree>` 取全部仓库根相对路径，按 `\0` 切分、按 UTF-8 解码（替换非法字节），存集合；失败 → `InputError("读取提交 <rev> 的文件列表失败：<stderr>")`。
   5. 按 `loader.SIX_FILES` 顺序：计算 `rel = prefix + name`；若 `rel` 不在路径集合 → `data[name] = {}`、`present[name] = False`；否则 `git -C root show <tree>:<rel>` 取字节；非 0 → `InputError("读取提交 <rev> 的 <name> 失败：<stderr>")`；UTF-8 解码/JSON 解析/顶层字典校验同工作区，错误文案带文件名。
4. 用与 `loader.load` 相同的来源顺序扫描 `data`：`(Model, models)`、`(Case, coverage_items)`、`(Case, cases)`、`(Proc, procedures)`、`(Data, data_items)`、`(Env, environment_items)`、`(Decision, user_decisions)`、`(Decision, model_decisions)`，对每个列表中的字典且 `id` 为字符串的元素生成 `loader.Entry(id, array, file, f"{array}[{index}]", raw)`；返回 `loader.Docs(root, data, present, entries)`。扫描顺序与 `loader.load` 一致，使 `entry(id)` 先出现者语义一致。

### `diff.compute(root, base, head)`

1. 调 `old_docs = snapshot(root, base)`；`head_value = "工作区" if head in (None, "工作区") else head`；调 `new_docs = snapshot(root, None if head_value == "工作区" else head)`。
2. 为每个系列按来源数组建立 `old_map`/`new_map`：仅取列表中的字典且 `id` 为字符串的元素，同 id 先出现者为准；`DEC` 依次合并 `user_decisions`、`model_decisions`。
3. 对七个系列按固定顺序：`added = sorted(new_ids - old_ids)`、`deleted = sorted(old_ids - new_ids)`、`changed = sorted(id in both 且规范化 JSON 不相等)`；排序按 id 末尾数字升序、无法解析按字符串。生成 `series`。
4. 生成 `changed_ids`：每个系列取 `added`、`deleted`、`changed` 的并集，按 id 末尾数字升序（无法解析按字符串）去重排序，再按系列顺序拼接。
5. 生成 `changed_fields`：每个 `changed_ids` 的 id，取 `old_raw = old_map.get(id, {})`、`new_raw = new_map.get(id, {})`；字段名集合为两侧键并集按字典序；若字段只在一边出现，或两边规范化 JSON 不相等，记录 `{"before": old_raw.get(字段), "after": new_raw.get(字段)}`（缺失侧 `None`）。`old_raw`/`new_raw` 不是字典时按空字典（正常情况下不会出现）。只为条目新增/删除/改动生成字段条目；`coverage_map`/`model_trace` 不放进 `changed_fields`。
6. `coverage_map`：取 `old_case = old_docs.raw(FILE_CASE)`、`new_case`；若为 dict，取其 `coverage_map` 列表中的字典且 `tcov` 为字符串的行，按顺序建立 `tcov -> tc_refs`（只保留字符串元素；同 tcov 先出现者为准）。对两版 tcov 并集按数字升序逐个判断：若只有一版有行，或两边 `set(tc_refs)` 不同 → 变化行；`before` 为旧 `tc_refs` 列表（旧无行时 `None`），`after` 类似，`union` 为旧列表去重后接新列表未出现元素（旧无行时从空开始、新无行时到旧结束）。收集 `union` 中属于 `new_map_TC` 的 id 为 `cov_changed_tcs`（去重数字升序）。
7. `common_preconditions`：取两版 `FILE_CASE` 文档（非 dict 按空字典）的 `common_preconditions`，仅当为字符串时采用，否则空串；`before`/`after`；`global_precond_changed = before != after`。
8. `model_trace`：取两版 `FILE_MODEL` 文档的 `model_trace`（非列表按空列表）；`changed = 规范化 JSON 不相等`；若 changed，从两版列表的字典条目中取 `tm_refs` 字符串（若为列表）并入集合，排序得到 `changed_tm_refs`；否则空列表。
9. `changed_TM` = `series.TM` 三列表并集 ∪ `model_trace.changed_tm_refs`，去重按 `TM` 编号排序；`changed_TCOV` = `series.TCOV` 三列表并集 ∪ 所有 `coverage_map.changed_rows` 的 `tcov`，去重按 `TCOV` 编号排序。
10. `empty_tree = not any(old_docs.present.values())`；`base_rev = base`；`head_rev = "工作区" if head in (None, "工作区") else head`。按顶层键固定顺序组装字典返回。

### `diff.cmd_diff(root, base, head, out)`

1. `base` 若为空串或 `out` 为空路径等参数错误由入口拦截；模块内仍再次校验 `str(base).strip() != ""` 与 `str(out).strip() != ""`，不满足打印 `diff 输入错误：<具体>` 退 2。
2. 调 `compute`；`loader.InputError` → 打印 `diff 输入错误：<msg>`，退 2。
3. 调 `report.write_json(out, result)`；`OSError` → 打印 `写不了结构化差异：<out>（<exc>）`，退 2；成功不删除已有内容，直接覆盖。
4. 打印摘要 `已写出结构化差异：<out.resolve()>（changed_ids <N>，base_rev=<result["base_rev"]>，empty_tree=<true/false>）`，返回 0。

### `prep-rereview` 校验、计算与写文件顺序

`cmd_prep_rereview` 严格按以下顺序执行；第 1～9 步任一步失败都不写任何输出文件：

1. 校验 `request`：`root` 是目录；`out_dir` 的 `resolve()` 不等于且不位于 `root.resolve()` 下；`out_dir` 存在时是目录，不存在则 `mkdir(parents=True, exist_ok=True)`（失败退 2）。校验失败抛输入错。
2. 校验 `rules.txt`：`out_dir / vocab.RULES_TXT` 是文件；否则抛输入错（提示先用 `check_docs.py --rules` 写出）。
3. 校验并读取路径输入：`basis` 至少一个且每个为存在可读 UTF-8 文件；`sources` 每个存在；`user_summary` 给出时存在可读 UTF-8 文件；`findings_path = request.findings or (out_dir / vocab.FINDINGS_MD)` 与 `fix_notes_path = request.fix_notes or (out_dir / vocab.FIX_NOTES_MD)` 各自存在、可读 UTF-8 普通文件，读出文本（findings 内容供提编号，fix-notes 只保存路径）；任何失败抛输入错。
4. 校验判据文件：定位 `Path(__file__).resolve().parents[2] / "references" / "review-criteria.md"`；读 UTF-8；按行 strip 后检查 `## 总则` 出现 1 次、每个 `## 判据组 N：`（N=1..8，行前缀匹配）出现 1 次、`## 复审判据与报告格式` 出现 1 次；缺失/重复/读取失败抛输入错（`判据文件不可用：...`）。
5. 调 `diff.compute(root, request.base, "HEAD")` 得到 `diff_result`；再调 `old_docs = diff.snapshot(root, request.base)`、`new_docs = diff.snapshot(root, "HEAD")`；任一 `loader.InputError` 透传，统一按输入错退 2。
6. 提取 `finding_ids`：对 `vocab.BUILTIN_PREFIXES` 每个前缀 `p`，取 `loader.ref_numbers(findings_text, p)`，生成 `f"{p}{n}"`（区间展开，防前缀误配）；只保留匹配内建完整编号正则 `^(TM|TCOV|TC|TP|DATA|ENV|DEC)-[1-9]\d*$` 的编号。
7. 计算 `S`（见下节），按 `vocab.BUILTIN_PREFIXES` 顺序与数字升序排序。
8. 计算降级触发器原因列表（见下节）。
9. 在当前 `new_docs` 上构建上下文索引与特征索引；生成 `rereview-brief.md` 文本（仅在无触发原因时渲染；命中降级时不渲染 brief 文本）与 `diff.json` 数据；所有文本先经 `safe_text` 完成。**注意：`S`、触发器和附表各自计算时互不修改；附表匹配结果不并入 `S`。**
10. 写文件：无论是否命中降级，先 `report.write_json(out_dir / vocab.DIFF_JSON, diff_result)`（`OSError` → `写不了复审材料：<路径>（<原因>）` 退 2）。若命中降级：不创建、不修改、不删除 `out_dir / vocab.REREVIEW_BRIEF_MD`；依次 `report.emit(vocab.REROUTE_TO_FULL_LINE)`、`report.emit(vocab.REROUTE_REASONS_HEADING)`、对每条原因 `report.emit("- " + 原因)`，返回 `report.EXIT_REROUTE`。若未命中：用同目录临时文件 + `os.replace` 写 `out_dir / vocab.REREVIEW_BRIEF_MD`（失败删除临时文件并打印 `写不了复审材料：<路径>（<原因>）` 退 2）；打印成功摘要，返回 `report.EXIT_OK`。
11. 入口捕获 `loader.InputError`（由模块内抛到 `cmd_prep_rereview` 统一打印 `prep-rereview 输入错误：<msg>`）或模块直接捕获打印，保持消息带命令前缀；不吞未识别异常。

### `S` 计算

记 `current_ids` 为 `new_docs` 中 id 匹配内建完整编号正则的全部条目编号集合（`loader.Docs.all_entries` 中取，覆盖 `TM`、`TCOV`、`TC`、`TP`、`DATA`、`ENV`、`DEC` 七类；`TC-0` 等非法格式不在内）。

1. **Finding 编号**：`finding_ids` 来自第 6 步；含正文字段与关联条目点名，不区分主条目/关联条目，取并集；区间按 `loader.ref_numbers` 展开，`TC-5` 不会因前缀匹配误伤 `TC-50`（数字整体捕获）。
2. **直接扇出 `Imp`**（只从真实改动源头出发，不把 `Imp` 新加入的 TC 当新源头二次扩散）：
   - 辅助集合：`changed_ids = set(diff_result["changed_ids"])`；`changed_<X>` 对 `TC`/`TP`/`DATA`/`ENV`/`DEC` 取 `series[X]` 三列表并集；`changed_TM = set(diff_result["changed_TM"])`；`changed_TCOV = set(diff_result["changed_TCOV"])`；`cov_changed_tcs = set(diff_result["cov_changed_tcs"])`。
   - `changed_DATA`：对每个 DATA id，收集当前 `cases[]` 的 `data_refs` 含该 id 的 TC 编号，以及当前与基线 `procedures[]` 的 `data_refs` 含该 id 的规程的 `ordered_tc_refs`（两版并集）；加入 `Imp`。
   - `changed_ENV`：同法沿 `env_refs`（TC 与 TP 两处）加入 `Imp`。
   - `changed_TC`：对每个 TC id，取 `fields = changed_fields.get(id, {})`；`runtime_changed = id in series["TC"]["deleted"] or any(f in fields for f in ("input","preconditions","pre_tc_refs","data_refs","env_refs"))`。仅当 `runtime_changed` 为真时传导：① 用当前与基线 `cases[]` 的 `pre_tc_refs` 建反向边 `前置 -> 依赖者`（两版边并集），从 id 出发广度优先沿反向边收集全部后代的当前编号（不含起点自身；用已访问集合防环）；② 对当前与基线 `procedures[]`，凡 `ordered_tc_refs` 含 id 的规程，收集其中排在 id 之后（位置严格大于）的全部 TC 编号（两版并集）；两者加入 `Imp`。`runtime_changed` 为假（仅 `expected`/`goal` 等判定文本变）时不向后续 TC 传导，该 id 只通过 `changed_ids` 进 `S`。
   - `changed_TCOV`：对每个 TCOV id，取当前与基线 `coverage_map[]` 中 `tcov == id` 的行之 `tc_refs` 并集，加入 `Imp`。
   - `changed_TM`：对每个 TM id，在当前与基线 `coverage_items[]` 中找 `trace_refs[]` 任意项 `tm_ref == id` 的 TCOV，收集这些 TCOV id；再把当前与基线 `coverage_map[]` 中这些 TCOV 行的 `tc_refs` 并集加入 `Imp`。
   - `changed_TP`：对每个 TP id，取当前与基线 `procedures[]` 中同 id 规程的 `ordered_tc_refs` 并集，加入 `Imp`。
   - `changed_DEC`：对每个 DEC id，取当前与基线 `user_decisions[]`、`model_decisions[]` 中同 id 条目的 `decision` 与 `rationale` 字符串拼接文本，用 `loader.ref_numbers(text, "TC-")` 取数字，生成 `TC-<n>` 加入 `Imp`。
   - 上述每个集合最终只保留 `current_ids` 内的编号（可先收集再在汇总时统一与 `current_ids` 取交；实现时避免让基线的已删编号影响后续判断）。
3. **一跳紧邻与订正链关联 `onehop`**：
   - 当前 `TP` 来源 = `(finding_ids | changed_TP) ∩ 当前 TP 编号`；对每个来源 TP，取其当前 `ordered_tc_refs` 全部编号加入 `onehop`。
   - 当前 `TC` 来源 = `(finding_ids | changed_TC) ∩ 当前 TC 编号`；对每个来源 TC，遍历当前 `procedures[]` 每个规程的 `ordered_tc_refs`，找到该 TC 的每个出现位置，分别取其紧邻前一条（位置 > 0 时）与紧邻下一条（位置 + 1 < 长度 时）加入 `onehop`；同一 TC 在多个 TP 有位置时都取；前后邻本身不再向外扩散。
   - 当前 `DEC` 来源 = `(finding_ids | changed_DEC) ∩ 当前 DEC 编号`；先基于当前 `DEC` 条目建立订正关系：对每条当前 DEC 的 `decision` 字符串，若匹配 `vocab.DEC_CORRECTION_RE` 或 `vocab.DEC_REVOKE_RE`，记该条「订正/撤销目标」为 `vocab.PREFIX_DEC + 捕获数字`，并记反向「被谁订正」。对每个来源 DEC：① 其 `decision`、`alternatives`、`rationale` 文本中出现的 `DEC-` 编号（`loader.ref_numbers(text, "DEC-")`，区间展开）加入 `onehop`；② 若它有订正目标，把目标加入 `onehop`；③ 若有其他当前 DEC 以它为订正目标，把这些来源 DEC 加入 `onehop`。只取直接相邻，不沿链递归；最终与 `current_ids` 取交。
4. **汇总**：`S = (finding_ids | changed_ids | cov_changed_tcs | Imp | onehop) ∩ current_ids`；去重后按 `vocab.BUILTIN_PREFIXES` 的前缀顺序再按数字升序排序。`S` 可含七类编号；`S` 为空时仍合法，brief 清单写 `（无）`。
5. 不计入 `S` 的内容：口径对照附表筛出的旧 TC（即使与基准共享特征）、仅由 `Imp` 产生的 TC 再引用的其它条目、未被点名的 `DEC`/`TM`/`DATA`/`ENV`、基线存在但当前已删除的编号。

### 降级全量触发器

对排序后的 `S` 与当前文档判断，按固定顺序收集原因：

1. `diff_result["global_precond_changed"] is True` → 加入 `vocab.REROUTE_PRECOND_REASON`。
2. 模型形态变化：只取 `series["TM"]` 的 `added + deleted + changed` 中 `changed_fields.get(id, {})` 含 `"model_form"` 的 TM id（按 `TM` 编号升序去重；仅 `goal`/`strategy` 等其它字段变化的已存在 TM 不触发）；对每个 id 取 `changed_fields.get(id, {}).get("model_form")` 的 `before`/`after`：
   - 若 id 在 `series["TM"]["added"]`：原因 `模型形态发生变化：<id>（新增，model_form=<after 或（无）>）`；
   - 若 id 在 `series["TM"]["deleted"]`：原因 `模型形态发生变化：<id>（删除，原 model_form=<before 或（无）>）`；
   - 否则：原因 `模型形态发生变化：<id>（<before 或（无）> → <after 或（无）>）`。
   每个变化的 TM 各一条原因，按 id 排序。
3. 波及 TC 超阈值：`N_TC = 当前 TC 编号总数`（`new_docs` 中合法 `TC-` 条目数）；`S_TC = S 中属于当前 TC 集合的条数`；`threshold = min(vocab.REROUTE_TC_LIMIT, math.ceil(vocab.REROUTE_TC_RATIO * N_TC))`；若 `S_TC > threshold`，加入 `波及 TC 条数 <S_TC> 超过降级阈值 <threshold>（min(<20>, ceil(<0.25> × 当前 TC 总数 <N_TC>))）`（`20`、`0.25` 用常量值格式化）。
4. 原因列表非空 → 命中降级全量，走前述退 3 分支；列表为空 → 未命中，走生成 brief 分支。

### `rereview-brief.md` 渲染顺序

1. 标题行 `vocab.REREVIEW_TITLE`。
2. `vocab.REREVIEW_CRITERIA_SECTION`：说明文字与判据文件绝对路径；列出必读节、不适用节、机械项不查、`report-rereview.md` 路径、报告四段结构、`R.1-口径`、工具硬边界。
3. `vocab.REREVIEW_PATHS_SECTION`：按「材料绝对路径」顺序列标签与绝对路径；每行固定前缀 `- <标签>：<绝对路径或说明>`；源码与用户摘要按是否提供切换固定说明句。
4. `vocab.BRIEF_KEYS_HEADING`：`S` 每行一个；空写 `vocab.EMPTY_LIST_MARK`。
5. `vocab.REREVIEW_DIFF_SECTION`：渲染三个子小节（条目字段变化、coverage_map 变化、顶层字段变化），规则见输入输出契约；无变化写 `（无）`。
6. `vocab.REREVIEW_CONTEXT_SECTION`：按 `S` 排序每项渲染 `### <id>` + 原文 + 类型对应上下文；`S` 为空写 `（无）`。
7. `vocab.REREVIEW_SCOPE_SECTION`：先写 `vocab.REREVIEW_SCOPE_NOTE`，再按基准 TC 数字升序逐块渲染特征、命中特征与对照原文；无基准写 `（无）`。
8. 全文经 `report.safe_text`，确保末尾一个 `\n`。

### 上下文与展开规则

- 所有当前文档读取都走 `new_docs` 的 `loader.Entry` 或原始数组；找不到引用对象时写 `（未找到）`，不抛异常。
- `pre_tc_refs` 传递闭包：以当前 `cases[]` 的 `pre_tc_refs` 为边广度优先；不含自身、已访问不再展开（防环）；结果按 TC 数字升序；摘要取每个前置 TC 当前的 `goal`/`preconditions`/`input`/`expected`，压缩连续空白。
- 关联 `DEC` 查找：对当前 `DEC` 的 `decision`、`alternatives`、`rationale` 字符串，用 `loader.ref_numbers(text, "TC-")` 判断是否含该 TC 编号（区间展开、数字整体匹配）。
- 元素展开按 5-4 设计「模型元素展开函数（共享）」的规则，`rereview` 私有实现：按 `model_form` 与 `variant` 分支（组合取 `strength`、分类树取 `variant`、状态转移取合法 `variant`、其余要求 `variant == ""`）；边界点值用 `Decimal(str(x))` 按二值/三值规则计算；`target_value` 有值时列出。展开文本使用 `safe_text` 后写入代码块或列表行。

### 改动锚点口径对照附表生成

1. 基准集合：遍历当前 `TC` 条目，若 id 属于 `cov_changed_tcs`，或 `changed_fields.get(id, {})` 含 `"input"` 或 `"expected"`（含新增 TC 的字段全量变化），列入；不包含已删除 TC（不在当前）。
2. 为全库当前 TC 建立特征表（对每个当前 TC 计算命令主词、旗标、data_refs、退出码、错误码、引号字面量、所属 TM）；`所属 TM` 通过当前 `coverage_map[]` 找到覆盖该 TC 的 TCOV，再取这些 TCOV 的 `trace_refs[].tm_ref` 字符串并集，按 `TM` 数字升序。
3. 对每个基准 TC，按「输入输出契约」的三条强特征逐一遍历其他当前 TC（排除自身，按 TC 数字升序判定）；命中即加入该基准的对照列表并记录命中原因；对照列表只影响附表文本，不回写 `S`。
4. 渲染时先输出固定附注，再输出各基准块；对照 TC 的 `input`/`preconditions`/`expected` 用原文代码块（不压缩、不截断）；特征列表中的列表值用 `、` 连接，空写 `（无）`。

### 入口解析

- `_run_diff(rest)`：按顺序扫描 token：`--base`/`--head`/`--out` 各自只出现一次、后接一个非空值（值可为以 `-` 开头的字符串，与既有 `prep-review` 参数取值规则一致）；其余以 `-` 开头的 token 报 `不认识的参数：<token>`；非选项 token 收集为位置参数，多于一个报位置参数错误；结束后校验 root、`--base`、`--out` 必备；调用 `diff.cmd_diff`。所有参数错误调用 `_usage_error` 打印原因与 `USAGE` 退 2。
- `_run_prep_rereview(rest)`：同样按 token 扫描；标签 `--out`（临时材料目录）、`--base`（提交号）、`--basis`（依据文件路径）、`--src`（源码路径）、`--findings`（上轮不符合项文件路径）、`--fix-notes`（修复说明文件路径）、`--user-summary`（用户输入摘要文件路径）；`--basis`/`--src` 可重复；其余单值选项重复报错；校验位置参数恰好一个、`--out`/`--base` 存在、`--basis` 至少一个；构造 `PrepRereviewRequest` 并调用 `rereview.cmd_prep_rereview`；不触碰文件系统。

## 状态与转换（判据 9）

无。两个子命令都是独立的一次性批处理，不保存跨调用的模块状态，不维护状态机：

- `diff` 每次按参数读取两版快照、比较、覆盖写 `--out`；
- `prep-rereview` 每次重新计算差异与 `S`，覆盖写 `<out>/diff.json`；未命中时覆盖写 `<out>/rereview-brief.md`；命中时保持 `rereview-brief.md` 原样（不创建、不删除、不改写）。`ledger.md`、`findings.md`、`fix-notes.md`、`rules.txt` 均由主控制维护，脚本只读或仅检查存在。
- `FIX_BASE` 的滚动时机（正式派单时更新为当前 `HEAD`）由主控制按票 08/09/10 写入 `ledger.md`，脚本只接收 `--base` 传入值，不保存也不修改基线记录。

## 错误处理（判据 11）

| 来源 | 发现 | 处理 | 出错后状态 |
|:---|:---|:---|:---|
| 用法参数错误 | 入口解析 | 打印原因与 `USAGE`，退 2 | 不读不写任何文件 |
| 产出目录不存在/不是目录 | `diff.snapshot` 或 `prep-rereview` 校验 | 打印输入错，退 2 | 不写文件；可能已创建空 `out` 目录（不删除用户目录） |
| 不在 git 工作区、提交/树解析失败 | `diff.snapshot` 的 `git rev-parse` | 抛 `loader.InputError`，调用方打印退 2 | 不写文件 |
| 基线/目标文件读取失败、非法 UTF-8、JSON 解析失败、顶层非对象 | `diff.snapshot` | 抛 `loader.InputError`（带文件与版本），退 2 | 不写文件；不当空集 |
| `git ls-tree`/`git show`/`git rev-parse` 启动失败或非零 | `diff` 的 git 辅助 | 抛 `loader.InputError`（带 git stderr 摘要）或 `运行 git 失败`，退 2 | 不写文件 |
| 输入路径缺失（rules/findings/fix-notes/basis/src/user-summary）、判据缺节或重复、`--out` 位于产出目录内 | `prep-rereview` 逐步校验 | 抛 `loader.InputError`，打印 `prep-rereview 输入错误：...` 退 2 | 不写输出文件；已建空 `out` 目录保留 |
| `diff --out` 写入失败 | `report.write_json` 原子写抛 `OSError` | 删除本次临时文件，打印 `写不了结构化差异：<out>（<原因>）` 退 2 | 不写半截文件；已有目标文件保留原样 |
| 写 `diff.json`/`rereview-brief.md` 失败 | `report.write_json` 或原子写抛 `OSError` | 删除本次临时文件，打印 `写不了复审材料：<路径>（<原因>）` 退 2 | 前一个已成功替换的文件保留；不写半截文件；重跑可覆盖 |
| 命中降级全量 | 触发器原因非空 | 写 `diff.json`，不写 brief，打印转派与原因，退 3 | `rereview-brief.md` 保持原样；`diff.json` 已更新 |
| 输入内容本身不可解析（findings 不是 UTF-8、fix-notes 读不了） | 读取时 | 输入错退 2 | 不写文件 |
| 内部不变量破坏（未预期异常） | 不设宽泛 `except Exception` | 让异常上抛，不伪装退 2/0 | 可能已写 `diff.json`；调用方看到非零退出与 traceback |

不设重试、超时或退避；`nonfunctional-requirements.md` 整份不适用。

## 模块内部抽象（判据 12）

本份新增的公开符号与使用者：

| 公开符号 | 使用者与数量 | 收益 / 保留理由 |
|:---|:---|:---|
| `diff.snapshot` | 1 个外部模块：`rereview`（另被 `diff.compute` 内部调用） | 把「工作区或 git 版本的六个 JSON 读取、缺失按空结构、解析校验、Entry 索引」收在一处；`rereview` 的 `Imp` 与上下文需要两版 `loader.Docs`，复用后不必再写一份 git 读取与错误文案；测试也可直接验证快照行为 |
| `diff.compute` | 2 个调用方：`diff.cmd_diff`（经入口）、`rereview.cmd_prep_rereview` | 结构化比较逻辑只实现一次，`diff` 子命令与 `prep-rereview` 共用同一结果，避免两处比较口径漂移 |
| `diff.cmd_diff` | 1 个调用方：`check_docs._run_diff` | 将差异写出与错误/退出码收在一个可测试入口，入口不承担文件写入 |
| `rereview.PrepRereviewRequest` | 2 处：`check_docs._run_prep_rereview` 构造、`rereview.cmd_prep_rereview` 读取 | 把 8 个输入收成不可变请求对象，避免入口与模块间 8 个散参数 |
| `rereview.cmd_prep_rereview` | 1 个调用方：`check_docs._run_prep_rereview` | 全部复核计算、渲染、写出与退 3 分支集中，入口只负责解析 |

下划线私有辅助不登记跨模块使用者，只在各自模块内复用：

| 私有辅助（模块） | 职责 |
|:---|:---|
| `diff._run_git(root, args)` / `_git_text` / `_git_bytes` | 统一 `subprocess.run` 调用、捕获 stderr、把失败转成 `loader.InputError` |
| `diff._build_docs(root, data, present)` | 按八个来源数组构造 `loader.Docs` 与 `Entry` 索引 |
| `diff._series_maps(docs)` / `_deep_equal(a, b)` | 七系列 id 映射与规范化 JSON 比较 |
| `diff._compare_series` / `_compare_coverage` / `_compare_top` | 计算 `series`/`changed_ids`/`changed_fields`、`coverage_map` 变化行、`common_preconditions` 与 `model_trace` |
| `rereview._read_text` / `_check_criteria` | 读取 UTF-8 输入与校验判据节标题 |
| `rereview._ids_in_text` / `_valid_id_re` | 从文本提内建编号（区间展开）与当前合法编号过滤 |
| `rereview._index_docs` / `_coverage_refs` / `_reverse_pre_closure` / `_tp_after` | 当前/基线索引、coverage 引用、前置反向闭包与同 TP 后继 |
| `rereview._direct_impact` / `_one_hop` / `_compute_scope` | `Imp`、一跳与 `S` 计算（一源扇出、不二次扩散） |
| `rereview._trigger_reasons` | 三触发器判断与原因格式化 |
| `rereview._expand_element` / `_expand_tcov` / `_tree_path` / `_boundary_points` | 上下文表所需元素展开，按 5-4 设计同规则私有实现 |
| `rereview._tc_features` / `_match_reasons` / `_scope_basis` | 口径对照附表特征提取、三条强特征匹配与基准集合 |
| `rereview._render_brief` / `_render_diff_section` / `_render_context_section` / `_render_scope_section` | 复审 brief 各节文本渲染（原文不删减、固定排序、经 `safe_text`） |
| `rereview._write_text_atomic(path, text)` | 同目录临时文件 + `os.replace` 写 brief；失败清理，不复用 `prepare` 私有函数 |

没有新增预留扩展点；`diff` 不读取 `.md` 或旧 `review_prep.py`，`rereview` 不解析不符合块或报告固定段（`report-rereview.md` 的解析归 `review.cmd_reconcile`）。

## 只写意图与层级分界（判据 14、15）

- 本设计写的是 `diff` 与 `prep-rereview` 的行为契约：差异 JSON 的字段与取值、`S` 的集合来源与算法、三触发器的判定与输出、brief 的固定章节与内容来源、错误与退出码、测试验收点。具体 Python 行文、临时文件命名细节、循环写法由实现者决定，只要满足上述输入输出契约、排序、固定标题与退出码。
- 不使用模式名代替说明；不改变 `architecture-design.md` 的模块边界、依赖方向、对外暴露面或部署形态；不新增高层场景步骤（高层设计不适用结论已冻结）；不补需求、不改语义判据正文、不写阶段 6 的主流程文字；不写函数体和测试代码（测试代码由实施计划给出）。
- 所有引用到 5-4 设计、判据文件、需求与票据的地方写到精确路径与小节名；本份不重复抄写 `review-criteria.md` 的判据正文，不重复定义 `loader`/`report`/`review` 已有接口。

### 测试与验收要点

- **新增 `tests/test-case-design/test_diff.py`**（用 `unittest`，临时 git 仓库放 `tempfile.TemporaryDirectory()`，不写仓库工作树）：
  - 夹具：在临时目录 `git init`、配置本地 `user.name`/`user.email`，写入六份合法 JSON 并提交作基线；修改后提交作 HEAD；`diff` 默认读工作区、`--head <提交>` 读提交、`--head 工作区` 读工作区。
  - 基础比较：两版相同 → `series` 七键空列表、`changed_ids=[]`、`changed_fields={}`、`coverage_map.changed_rows=[]`、`cov_changed_tcs=[]`、`global_precond_changed=false`、`model_trace.changed=false`、`empty_tree=false`；`base_rev`/`head_rev` 保留原文；`--base` 空树哈希或六文件均不存在的提交 → `empty_tree=true`，原基线条目全进 `added`。
  - 系列与字段：七类各有新增、删除、同 id 字段修改；`DEC` 合并 `user_decisions` 与 `model_decisions` 后按 id 比较，旧 `model_decisions` 新增/修改与 `user_decisions` 修改都体现在 `changed_DEC` 推导集合中；新增条目 `changed_fields` 全字段 `before=null`，删除条目 `after=null`；字段值类型变化（如 bool→int）判为变化；数组换序（如 `ordered_tc_refs`）判为变化，`changed_fields` 给前后列表；`changed_ids` 按系列顺序与数字升序。
  - `coverage_map`：仅 `tc_refs` 换序不算变化行；增删条目或 tc_refs 增删算变化行；`before`/`after` 缺行为 `null`，`union` 为旧序去重加新元素；`cov_changed_tcs` 只含新版本仍存在的 TC（被引用的已删除 TC 不算）；`changed_TCOV` 包含变化行 tcov 与 TCOV 对象变化 id。
  - `model_trace`/顶层：改 `model_trace` 的 `note` 或 `tm_refs` → `model_trace.changed=true` 且 `changed_TM` 含两版涉及 TM；改 `common_preconditions` → `global_precond_changed=true` 且前后值正确；未改时 `changed_tm_refs=[]`。
  - 错误：`--base` 不存在/非树/空串 → 退 2；基线某文件存在但不是合法 JSON、顶层是数组、非 UTF-8 → 退 2 且不写输出；基线某文件缺失 → 按空结构且 `empty_tree=false`（其余文件存在时）；工作区目标文件非法 JSON → 退 2；root 不存在或不在 git 工作区（读提交时）→ 退 2；`--out` 父目录不存在或目标是目录 → 退 2；输出文件内容为合法 JSON、UTF-8 无 BOM、LF、末尾换行；非 BMP 字符写进值后被替换为 `<U+...>`（`report.write_json`）。
  - 模块接口：`diff.snapshot` 工作区缺失文件 `present=False`，git 版本路径前缀在产出目录是仓库子目录时正确映射。
- **新增 `tests/test-case-design/test_rereview.py`**：
  - 夹具：临时 git 仓库六份 JSON 基线提交，修改后提交 HEAD；`out` 目录含 `rules.txt`、`findings.md`、`fix-notes.md`；`--basis` 文件；运行 `rereview.cmd_prep_rereview` 与 `check_docs.main` 两条路径。所有夹具保证当前机械检查合法（或允许的轻量夹具），不依赖真实插件参考文档以外的文件。
  - `S` 来源：
    - findings 文本中的主条目与关联条目（含 `TC-1 至 TC-3` 区间展开、`TC-5` 不误配 `TC-50`、非内建编号忽略），当前不存在的编号被交集过滤；
    - `changed_ids` 新增/修改/删除：新增进 `S`，删除不进 `S`；`cov_changed_tcs` 加入当前 TC；
    - `Imp` 七类扇出：DATA 变化（TC data_refs + 基线/当前 TP data_refs 的 ordered_tc_refs）、ENV 同理；TC 运行态字段变化经当前/基线 `pre_tc_refs` 反向边闭包 + 同 TP 后继（只改 `expected`/`goal` 不传导）；TCOV 对象变化经 coverage_map 的当前/基线 tc_refs 并集；TM 对象变化经引用 TCOV 与 coverage_map 展开；TP 变化经当前/基线 ordered_tc_refs；DEC 文本中 `TC-` 编号（含区间）；验证被 `Imp` 拉入的 TC 不会再作为源头拉入其后续 TC（一源扇出）；
    - 一跳：findings/changed TP 下全部当前 TC；findings/changed TC 在宿主 TP 中的紧邻前/后（多 TP 均取，边界只取存在侧）；findings/changed DEC 的文本互提 DEC 与订正/撤销链直接相邻（目标与被谁订正），不递归扩到两跳；删除或不在当前的关联编号不进 `S`；
    - 最终 `S` 排序（前缀顺序 + 数字升序）写进 `## reconcile 应审键清单`，`S` 为空写 `（无）`。
  - 触发器与退出码：
    - 三触发器各自命中：`common_preconditions` 变化；`TM.model_form` 变化（含带 `model_form` 的新增/删除 TM，并验证仅 `goal` 变化的已有 TM 不触发、不误转全量）；`S_TC > min(20, ceil(0.25 × N_TC))` 边界（小方案 `N_TC=8`：2 条通过、3 条转派；大方案 `N_TC=100`：20 条通过、21 条转派）；多条同时命中时 stdout 按固定顺序列出全部原因；
    - 命中时不生成/不覆盖 `rereview-brief.md`（预先放一份旧文件断言字节不变），`diff.json` 仍写出且内容与 `diff.compute(root, base, "HEAD")` 一致，退 3；stdout 以 `reroute_to_full: true` 开头、含 `命中原因：` 与每条原因；
    - 未命中退 0，stdout 含摘要与 `S` 键数，`diff.json` 与 `rereview-brief.md` 生成。
  - brief 内容：
    - 固定章节顺序与标题；`## reconcile 应审键清单` 只含 `S`；用 `review.cmd_reconcile(out, brief=out/"rereview-brief.md", report_path=out/"report-rereview.md")` 在报告 `## 已核对条目` 覆盖 `S` 时退 0，缺键/多报退 1，直接验证并轨；全量 `reconcile --out` 仍只看 8 份 brief 不受影响；
    - `## 判据读取说明` 含 `review-criteria.md` 绝对路径、8 组与复审判据节名、不读整体审查节、`report-rereview.md` 路径与只读边界；
    - `## 材料绝对路径` 含六个 JSON、判据、findings、fix-notes、`diff.json`、`rules.txt`、basis、src（未提供时固定说明）、user-summary（未提供时固定说明）与报告路径；
    - `## changed_fields 差异表` 显示条目新增/删除/修改及字段前后值、coverage_map 变化行、common_preconditions 与 model_trace 变化；空差异写 `（无）`；
    - `## 跨条目上下文表` 覆盖各类型：TC 条目列出引用 DATA/ENV 原文、前置闭包摘要、覆盖 TCOV 展开元素、宿主 TP 对象与位次、提及它的 DEC 摘录；TCOV/TP/DATA/ENV/TM/DEC 各自的直接关联内容；找不到引用写 `（未找到）` 或 `（无）`；
    - `## 改动锚点口径对照附表`：基准含 `input`/`expected` 变化 TC 与 `cov_changed_tcs`；命中规则分别覆盖共享 `data_refs`、非空旗标交集、同 TM 且退出码/错误码交集；不命中不列；对照条目列 `id`/`input`/`preconditions`/`expected` 原文；确认附表对照 TC 不在 `S`、不在应审清单；附注原文含 `vocab.REREVIEW_SCOPE_NOTE`；无基准写 `（无）`；
    - 非 BMP 输入（findings/fix-notes/JSON）在 brief 中替换为 `<U+...>`；产物 UTF-8 无 BOM、LF、末尾换行；运行前后 root 文件列表与内容不变、`git status --porcelain` 不变。
  - 错误：缺 `rules.txt`、findings/fix-notes 缺失或非 UTF-8、basis 缺失/空/目录、src 不存在、user-summary 不存在、判据文件缺节（用可替换的临时判据？通过 monkeypatch 路径或构造私有辅助调用；至少验证真实判据通过）、root 不存在、`--out` 等于或位于 root 内、非 git 目录、base 不存在/非法 JSON、HEAD 某文件非法 JSON、`--out` 写不进去 → 退 2 且不写输出文件；`rereview-brief.md` 已存在时失败不被破坏。
- **`tests/test-case-design/test_example.py` 重写**：
  - 从 `文档示例.md` 按标题行中的 `（<文件名>）` 定位六节（`loader.SIX_FILES` 六个文件名各恰好一次），每节恰好一个 `json` 围栏代码块，解析为 JSON 对象，写到临时目录对应的六个 `.json` 文件中，并把技能目录的 `numbering.json` 复制到临时目录；调用 `check_docs.main([str(root)])`（或等价 argv）断言退 0，stdout 含 `机械检查：0 个错误，0 个提示。`；断言六节不生成旧 `.md` 文件。
  - 校验 `numbering.json`：存在且合法 JSON 对象，只含 `extra_series` 键，值为字符串数组，每项匹配 `vocab.EXTRA_PREFIX_RE`、不重复、不与 `vocab.BUILTIN_PREFIXES` 冲突；技能自带文件具体为空数组。
  - 旧版的两项全局文字检查（`被测对象` 禁用词、`WSL2`/`Docker`/`本机 Windows` 环境名）随重写删除，不再实现：`review-criteria.md` 引用这些词或它们在语义层判定，全文匹配会误报；阶段 5 的 `test_example.py` 只校验六个 JSON 节与 `numbering.json`。
- **同步既有测试**：
  - `test_check_docs.py`：新增 `diff`、`prep-rereview` 的入口用法错误（未知选项、缺 `--base`/`--out`、重复选项、`--basis` 未给、多位置参数、空值）、分派（mock `diff.cmd_diff`/`rereview.cmd_prep_rereview` 断言调用参数与返回码）；`USAGE` 新增行存在、不再含「其余子命令在后续子阶段提供。」；`--rules` 输出含全部新增用法行与两个退出码行、阈值行，且 `USAGE.splitlines() == list(_rules._USAGE_LINES)` 继续成立。
  - `test_checks_legacy.py`：`RulesTextTests` 增补 `diff`/`prep-rereview` 用法、退出码 3、阈值说明断言；保留既有规则、词表与阈值断言不变。
  - `test_tcd_foundation.py`：如有模块清单或入口命令断言，补 `diff`/`rereview` 模块可导入与 `scripts/review_prep.py` 已删除的断言；不改 `loader`/`report`/`vocab` 既有行为断言。
  - 确认测试目录之外无须改测试；不把任何测试夹具、临时仓库或脚本复制进 `plugin/skills/test-case-design/`。
- **验收命令**：
  - `python tests/test-case-design/test_diff.py`、`python tests/test-case-design/test_rereview.py`、`python tests/test-case-design/test_example.py` 各自退 0；
  - 逐个运行 `tests/test-case-design/test_*.py` 全部退 0；
  - `bash checks/verify.d/90-test-case-design.sh` 的测试部分（含每个 `test_*.py` 与插件目录测试材料检查）通过；如本机装有 `skill-up`，其批次配置校验也须通过；
  - `python plugin/skills/test-case-design/scripts/check_docs.py --rules` 退 0，输出含两个新子命令用法、退出码 3 与阈值 `20`、`0.25`；`scripts/review_prep.py` 不存在；`git status` 中无测试材料进入 `plugin/`。
