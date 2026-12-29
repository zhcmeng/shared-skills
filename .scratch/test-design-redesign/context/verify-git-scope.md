# 核实：问题 3（用例漏大块代码、10 个测试文件 297 方法没进方案）是否由「基于 git 的方式」导致

来源会话：`C:/Users/Administrator/.claude/projects/C--Study-work/b3dc91e2-6a35-49f2-9558-34264f70be1e.jsonl`（下文所有 `L<数字>` 均指该文件行号）。核实范围 L14786–L18085（阶段 11 窗口）。本文只做记录核实，不改原报告；引用原文按记录原样保留。

核实脚本与原始提取输出（同目录）：`verify_git_scope.py`、`verify_git_scope2.py`、`verify_git_scope3.py`、`verify_git_scope4.py`，输出 `verify-git-scope-out.txt`、`verify-git-scope-out2.txt`、`verify-git-scope-out3.txt`、`verify-git-scope-out4.txt`。

## 总结论

支持「根因是入口/范围口径，git 只是间接因素」的判断，且比原判断更强：阶段 11 首次方案设计与落成（第 1–5 步、`taskId 9` 落成）没有用 git 来定范围；漏掉的测试文件在 `ls`（14820）和后来的 git diff（17186）里都出现过，是模型按「需求验收条件」取舍时没有把它们写进方案。git 口径真正起作用的环节只有第 6 步「增量复查」的 B0 判定与 `review_prep.py diff`，它决定的是「复查哪些方案文档条目」，不是「盘点哪些代码与测试」。

---

## 1. 阶段 11 里模型对测评「范围」的判定口径，以及第 4/5 步与落成时的行号

**结论：用的是「需求验收条件 + 非功能约束」口径，辅以读旧六份方案与手工挑部分测试文件查看；不是 git diff 口径，也不是把 `tests/` 目录全量纳入方案的口径。** 该口径被写进了方案自带的决策记录。

- 范围决策原文（在 `Decision Basis.md` 的 grep 结果里，L15868、L17145 两处内容相同）：
  - `DEC-20`（第 0 步，来源「用户给的」）：「阶段 11 测评范围：按 `requirements.md`「怎么算做完」全部验收条件与非功能约束出 / 更新六份测评方案，并同步 `tests/run_tests.py` 与六份文档」；依据写「`plan.md` 阶段 11「目的」「关键实现点」「完成判据」（用户批准的计划）」。
  - `DEC-27`（第 4 步，来源「用户给的」）：「阶段 7 的『六份文档只覆盖 bc 层』作废（订正 DEC-6）：覆盖范围扩到 `requirements.md`「怎么算做完」全部验收条件（两工具合并、对比能力、TSV 归属与数据 TSV 生成、主键不能重复校验、展示 TSV 与缺表空表、快速比较、保存链、复制落成、BC 能力去向、回归）及非功能约束」。（旧 `DEC-6` 是阶段 7 写的「六份测试设计文档只覆盖 bc 层运行器用例与 bc 层单元测试；根模块（`test_compare.py` 等）的单元测试不在内」，见 L14827 旧 Decision Basis 读取结果；重写后它作为历史条目仍列在文档里，但已被 DEC-27 明文订正作废。）
- 测试依据的读取：requirements.md 全文（L14867）、nonfunctional-requirements.md 全文（L14869）、旧六份方案（L14826/14845/14847/14989/14991/14993/15050/15052/15065）、plan.md（L14798、L15120）、README 与源码片段（L15141/15154/15167/15269）。模型的 thinking（L17214）自述：「本轮测评设计是把已有测试按需求和设计映射成 TC（DEC-35 等），并非对全部 13,385 行改动逐提交/逐分支做覆盖验证」；L17215 对用户也写「测评依据是 `requirements.md`、`nonfunctional-requirements.md` 和 `stage-design-3.md`～`stage-design-10.md`（DEC-17、DEC-20、DEC-27），不是某几个提交」。
- 测试目录枚举：有做过，但没有因此把全部文件写进方案。
  - L14818 `ls tools/xlsx-merge/tests/` → 结果 **L14820**（结果在这条 JSONL 行）列出 29 个 `test_*.py`，其中包括后来漏掉的 `test_memory_validate.py`、`test_validation_scan.py`、`test_rules.py`、`test_rules_edges.py`、`test_ignored_sheet.py`、`test_sheet_model.py` 等。
  - 手挑部分文件 grep 测试方法名：L15105 列 8 个文件（`test_compare.py` 等）逐个 `grep -n "def test_"`；L15193 列 9 个文件（`test_cli.py`、`test_check_cli.py`、`test_sheets_cli.py`、`test_validate.py`、`test_rules.py`、`test_xlsx_table_convert.py`、`test_make_bundle.py`、`test_bcxlsx_replace.py`、`test_bcxlsx_open.py`）。其中 `test_rules.py` 被 grep 过，但最终不在方案规程的 19 个文件名单里。
  - 规程里实际写了哪些测试文件，来源是模型第 5 步写 `Test Procedure Specification.md` 时自己选定的 TP 文件清单（L15836 写入），不是某次 git 或目录枚举的直接输出。
- 第 4/5 步落成时的行号（模型自建 9 个待办：L14905–14919 建「第 0 步」～「第 7 步」8 条，`taskId 1–8` 对应之；L14921 另建第 9 条 `落成与跑测`，`taskId 9`）：
  - 技能第 3–5 步（TD2/TD3/TD4）集中在 `taskId 4–6` 段完成，模型没有逐个拆开标 `in_progress`：L15506 `taskId 4` 标 `in_progress`，随后写文档，L15904/L15906/L15908 把 `taskId 4、5、6` 一起标 `completed`（09:10:39）。
  - 该段内的产物写入：L15626 `Write` `Test Case Specification.md`（第 4 步产物，用例与 TCOV 对应表），后续多次 Edit（L15638–15726）；L15802 `Write` `Test Data Requirements.md`、L15814 `Write` `Test Environment Requirements.md`；L15836 `Write` `Test Procedure Specification.md`（第 5 步产物，TP 与测试文件清单在这份文件里确定），L15854 Edit。
  - 「落成」（模型自建待办 `taskId 9`）：L16434 标 `in_progress`；首次实际改动测试代码在 **L16477–16484**（`run_tests.py` 的 TC-298 等断言改动 3 处、`test_bcxlsx_save.py` 补 `timeout_ms` 断言 1 处，模型自己在 L17110 总结为「只改了两处（TC-298 的 3A 断言、TC-322 的 `timeout_ms=5000`）」）；L16498 跑 `run_tests.py` 通过、L16507 全量 unittest 665 项 OK；L16527 把 plan.md 阶段 11 标为「（已完成）」、L16531 `taskId 9` 标 `completed`、L16555 宣布「阶段 11 测评完成」。
  - 说明：技能的八步里没有叫「落成」的一步——第 4 步是「TD3 导出测试用例」写 `Test Case Specification.md`，第 5 步是「TD4 编测试规程」写 `Test Procedure / Data / Environment`（技能注入文本 L14802 内部表格，case 目录 `skill_14802.txt` 第 52–53 行）；「落成与跑测」来自 `plan.md` 阶段 11 与模型自建的第 9 个待办。
- 第 1–5 步与首次落成期间没有用 git 定范围：L14786–L16555 内全部含 `git` 的命令只有 L15376 `git log -25`（这是 L15312 压缩后误读旧 handoff 引起的岔路，用来分析「开发阶段为何不自动提交」，见 L15352 thinking）、L15912/15926/15969/15975/15993/16228/16363/16401（第 6 步的方案文档提交与 B0/diff 材料，见第 5 节）、L16417 `git status`。落成前的 L16533 `git status --porcelain && git log --oneline -5`（结果 L16540）只显示未提交文件与最近 5 条本次会话的 `docs(test-design)` 提交。

## 2. 17110、17215、17230 前后的 git 命令、基线与「19 个测试文件」来源

**结论：17110 前没跑过枚举测试文件或提交范围的 git 命令；17117 追问后才大量用 git，但都是 `--stat` / `git log` 层面的统计，不是逐提交 diff 核对；「19 个」清单来自对新版 `Test Procedure Specification.md` 的文件名 grep 去重，不是 git。**

- 17110 前（上轮落成到承认不完整之间）：无 `git log`/`git diff`/`git show` 用于枚举测试或提交；模型补断言靠的是 `ls tests/`（L16662）、`grep def test_`（L16647、L16795、L16880、L16917、L16939 等）和 `sed`/`cat` 读测试文件（L16669–16976）。L17110 全文确认它补的是「10 条 TC 的断言缺失」，改了 8 个测试文件（`test_bcxlsx_replace.py`、`test_make_bundle.py`、`test_xlsx_quick_compare.py`、`test_xlsx_save_patch.py`、`test_xlsx_save_materialize.py`、`test_bcxlsx_save.py`、`test_bcxlsx_open.py`、`test_bcxlsx_session.py`），unittest 665→676。
- 用户 L17117（原文：「本map这么大规模的修改，对应的测评就这么点吗？是基于部分提交做的测评吗？」）之后、L17215 之前，模型跑的 git 命令（全部）：
  - L17131（结果 L17133）：`git log --oneline -- tools/xlsx-merge/docs/test-design | tail -20`、`git log --diff-filter=A ... -- Test Case Specification.md`（查文档历史，first add 为 `19f09ed3`）、`git status`。
  - L17158（结果 L17159）：`git log ... 8a992940 -30`、`git rev-parse 8a992940`、`git ls-tree -r --name-only 8a992940 -- tools/xlsx-merge/docs/test-design`、`git log --before="2026-12-28" -15`。
  - L17166（结果 L17173）：`git log --oneline --reverse -- .scratch/xlsx-merge-compare/plan.md | head -5`、`git diff --stat 2c618b38 8a992940 -- tools/xlsx-merge`（尾部显示「54 files changed, 13385 insertions(+), 572 deletions(-)」）、`git log --oneline 2c618b38..8a992940 -- tools/xlsx-merge`。
  - L17185（结果 L17186）：`git diff --stat 2c618b38 8a992940 -- tools/xlsx-merge/tests`（尾部「21 files changed, 8298 insertions(+), 98 deletions(-)」）、`git diff --name-status 2c618b38 8a992940 -- tools/xlsx-merge/tests | head -50`（列出 21 个变更测试文件，含 `A test_memory_validate.py`、M 的 `test_rules.py`/`test_rules_edges.py`/`test_sheet_model.py` 等）、源码 `--stat`（尾部「27 files changed, 4406 insertions(+), 474 deletions(-)」）。
  - L17204（结果 L17205）：`head -40 tests/test_memory_validate.py` + `git diff --stat 2c618b38 8a992940 --` 4 个测试文件。
  - **基线**：这段 git 对账用的两个基线是 `8a992940`（= HEAD，阶段 10 实现提交 `b543f9c8` 之后只改 README 的提交）和 `2c618b38`（2026-12-26 的 `docs(xlsx-merge): 归档合法 sheet 页名单阶段 3.2 完成状态`，map 之前的提交，见 L17159/L17533）。注意这里基线 `8a992940` 与第 6 步 B0 同值，但用途不同（这里是「map 前后代码变化量」对账，第 6 步 B0 是「方案文档增量」基线）。
  - 在 L17215 之前，模型没有对任何单个提交跑过 `git show`（`git show` 首次出现在 L17235，已在 17230 之后）。
- 「19 个测试文件 / 379 方法 / 10 个文件 297 方法」的来源（全部非 git）：
  - L17196 命令：`for f in tests/test_*.py; do n=$(grep -c "    def test_" "$f"); echo "$n $f"; done | sort -rn; grep -o "tests/test_[a-z_]*\.py" "docs/test-design/Test Procedure Specification.md" | sort -u`。结果在 **L17198**（不是 L17197；L17197 是 `call-started` 类记录）：
    - 前半列了 29 个 `tests/test_*.py` 及各自的 `def test_` 计数（最高 `test_validation_scan.py` 74、`test_rules.py` 49）。
    - `=== listed files in procedure ===` 段列了 19 个文件：`test_bcxlsx_open`、`test_bcxlsx_replace`、`test_bcxlsx_save`、`test_bcxlsx_session`、`test_check_cli`、`test_cli`、`test_compare`、`test_data_tsv`、`test_display_tsv`、`test_duplicate_key`、`test_make_bundle`、`test_sheets_cli`、`test_validate`、`test_xlsx_cell_value`、`test_xlsx_quick_compare`、`test_xlsx_save_apply`、`test_xlsx_save_materialize`、`test_xlsx_save_patch`、`test_xlsx_table_convert`。这 19 个是从 `Test Procedure Specification.md` 里 grep 出的文件名，即「规程里提到了哪些文件」。
  - 「379」与「297」是模型 thinking 里手算出来的：L17202 thinking 原文片段「TP-7 listed cli files counts: cli 27 + check 19 + sheets 23 + make_bundle 3 + validate 37 = 109 tests. Sum 177+93+109=379 tests in listed files. Unlisted files count 723 - 47 runner - 379 = 297 tests」。L17214 thinking 与 L17215 正文沿用这两个数，并在 L17215 补充列出漏掉的文件里 `test_memory_validate.py`（本 map 新增）与 `test_rules.py`、`test_rules_edges.py`、`test_sheet_model.py`（map 期间改过）。

## 3. L16519「实施时按文档全量核对」的来源、执行情况与技能入口

- 来源：L16519 是 `Read` `plan.md`（L16518 `offset=285 limit=40`）的 tool_result 行，原文是 `C:/Study/work/.scratch/xlsx-merge-compare/plan.md` 第 304 行（阶段 11「关键实现点」第 2 条）：
  「2. 同步更新 `tools/xlsx-merge/docs/test-design/` 六份测评设计文档中的旧口径条目（已知至少 `Test Case Specification.md` 的 TCOV-3 与 `Test Model Specification.md` 的 TM-1 判定表仍写「缺表或任一侧空表时 `build_display_tsv` 返回 `("","")`」、`Test Case Specification.md` 中复制落成未接通占位拒绝等，实施时按文档全量核对），使其与 `requirements.md`（含 3A 修订）和最终代码一致。」
  这句话在阶段 11 开始时就已经在 plan.md 里：窗口第一条读取 plan.md 的结果 L14799 就含同一行（L17091 第三次重读 plan.md 的结果 L17092 也有）。它是项目计划文件（DEC-20 注明的「用户批准的计划」）对「旧口径条目同步」的要求，不是 `test-case-design` 技能的要求。该段括号里的「已知至少 TCOV-3、TM-1、复制落成未接通占位拒绝」本身就把「全量核对」的语境限定在「文档中的旧口径条目」。
- 模型的理解与执行：
  - 模型在 L15064 thinking 里专门讨论过这句：「"按文档全量核对" suggests update the docs in full to final behavior, not necessarily expand scope to root modules?」，随后看到第 3 条「覆盖需求验收条件…」后决定覆盖全部验收条件，但把它落成「文档全量改对 + 需求验收主线」两件事。
  - 执行上是**整份重写六份文档**：L15220 `Write` `Decision Basis.md`、L15297 `Write` `Test Model Specification.md`、L15626 `Write` `Test Case Specification.md`、L15802/15814/15836 `Write` 另外三份。L15069 thinking 明确意识到冲突：「It says don't reissue the six docs from scratch, but we must update them to current format and add missing coverage.」
  - 重写的是「文档条目」，执行动作仍是「把已有测试映射成 TC/TP」：L17110 自述 46 条新 TC（TC-300～345）大多挂在已有 unittest 方法上、按「有对应模块测试」认作已覆盖；L17202 thinking 也说「本轮测评设计是把已有测试按需求和设计映射成 TC（DEC-35 等）」。所以「按文档全量核对」被执行为「把六份文档更新到最终需求口径」，没有先做「源码/提交/测试文件全量清单」再去核对。
- 技能「手上已经有一组用例、不是从零设计时」入口（技能注入文本 L14802，case 目录 `skill_14802.txt` 第 316–318 行，逐字要点）：
  - 「先看这组用例有没有测试覆盖项清单。有，就照第 6 步算覆盖率、按 `references/覆盖率与完成准则.md` 判够不够，缺的覆盖项按第 4 步补用例（补之前重新取号）；没有，就先按第 1–3 步补出模型与覆盖项，再回到第 6 步。」
  - 「**不重出这几份文档，也不为了套流程把已有用例推倒重来**；决策依据那份只往后加。」
  - 技能主流程说明（`skill_14802.txt` 第 61 行）：「**另一条入口不套这八步**——手上已经有一组用例的，照下面「手上已经有一组用例、不是从零设计时」那一节的步骤。列表跟着那一步实际要做的活走。」
  - 入口判定：技能第 0 步（同文件 L83）写「技能自己那几条入口（从零设计、手上已经有一组用例）走哪条，由你判，不问用户」。
- 模型是否按入口走：**判定了走「手上已经有一组用例」入口，但没有按该入口的流程约束执行。**
  - 判定入口的原文（thinking）：L14817「所以这次是『手上已经有一组用例』入口（或更新已有六份）」；L14844「Also the skill's "手上已经有一组用例、不是从零设计时" section applies: we already have six docs and cases」；L15069 再次引用入口「we already have 47 runner cases + unittest suite」。
  - 未按入口执行的两处具体证据：① 待办按八步建（L14905–14919 的 subject 为「第 0 步：定开工输入」…「第 7 步：终检」，L14921 再加自建第 9 条「落成与跑测」），与「另一条入口不套这八步」不符；模型自己在 L14881 曾按入口想过流程（第 0 步 → 1–3 步 → 4 → 5 → 6 → 7），但实际建单用了八步名。② 整份重写六份文档（L15220/15297/15626/15802/15814/15836），与入口「不重出这几份文档」不符，模型在 L15069 自知但仍重写。
  - 入口本身是否要求「全量核对」：**入口没有要求按代码/提交做全量核对**。它的核对机制是「照第 6 步算覆盖率、判够不够」，而第 6 步覆盖率的 T（分母）来自方案自己的覆盖项清单、N 来自「覆盖项 ↔ 用例对应表」（`skill_14802.txt` L112「覆盖率数值重算与达标判定都由子代理做」，以及 `analyst-request-conflicts.md` 第 93 行对判据第 7 条的分析：T 是测试覆盖项清单的分母，不拿源码或提交清单去核 TCOV 是否取全）。所以走这个入口，「够不够」只会检查「已设计出的覆盖项是否都有用例覆盖」，结构上就不会去发现「方案外的测试文件/代码分支漏立了覆盖项」。
  - 另外入口是否适用本身也值得注意：模型 L15069 thinking 认为已有「47 runner cases + unittest suite」是用例，但旧方案的「覆盖项清单」与旧 TC 只覆盖 bc 层（DEC-6），覆盖项清单本身就不含根模块的验收点；入口的「有清单就照第 6 步」对「清单本身不全」的情形没有兜底。

## 4. L17230 之后「按阶段 3–10 的 8 个实现提交逐段核对」实际做了什么

**结论：「17238 是 git show --stat 总览」「只有 dd3727cb 与 b543f9c8 做了 diff 级 git show、其余 6 个没有」两点都属实。但要区分「没做逐提交 diff 核对」与「完全没核对」：模型做了大量非 git 的当前源码/测试核对与未命中行统计，最后据此补了方案与测试。18084 说「逐个核对了 8 个提交的源码与测试」在「按提交」这一层证据不足。**

- 8 个实现提交的哈希与先后（按提交时间正序；与 L17215、L17235 列表顺序一致，日期见 L15379、L17159）：
  1. `19f09ed3`（2026-12-27，`feat(xlsx-merge): 合并两工具并完成阶段 4 设计`）
  2. `dd3727cb`（2026-12-27 22:50，`feat(xlsx-merge): 主键不能重复校验与内存统一校验`，完整时间见 L17330）
  3. `7a2f01c8`（2026-12-28 00:07，`feat(xlsx-merge): 对比能力公开函数与两侧对比校验`）
  4. `6060b860`（2026-12-28 10:15，`feat(xlsx-merge): 阶段 6 bc 层数据 TSV 生成与解析`）
  5. `932d8a44`（2026-12-28 11:43，`feat(xlsx-merge): 阶段 7 BC 桥接打开链与对比 / 合并两种模式`）
  6. `b729cb09`（2026-12-28 12:02，`feat(xlsx-merge): 阶段 8 快速比较模式`）
  7. `0cce579b`（2026-12-28 15:04，`feat(xlsx-merge): 阶段 9 合并模式保存链`）
  8. `b543f9c8`（2026-12-28 16:54，`feat(xlsx-merge): 阶段 10 复制落成`）
- L17235 命令与 L17238 结果（结果 L17238，7606 字符，`has_diff_git=False`）：
  `for c in 19f09ed3 dd3727cb 7a2f01c8 6060b860 932d8a44 b729cb09 0cce579b b543f9c8; do echo "===== $c ====="; git show --stat --format="%h %ad %s" --date=short $c -- tools/xlsx-merge | sed -n '1,60p'; done`
  范围＝每个提交在 `tools/xlsx-merge` 路径下的文件级统计（文件路径 + 增删行数，没有 diff 内容）。8 段齐全，每段都带 `N files changed` 汇总行，未触发 `sed -n '1,60p'` 截断（各段非空行 29/13/6/6/23/5/22/15）：`19f09ed3` 27 files（13398 insertions）、`dd3727cb` 11 files、`7a2f01c8` 4 files、`6060b860` 4 files、`932d8a44` 21 files、`b729cb09` 3 files、`0cce579b` 20 files、`b543f9c8` 13 files。
- diff 级 `git show` 核实（全窗口含 `git show` 的 Bash 命令一共只有 4 条：L17235、L17329、L17532、L17560；另 L17381 内含 `git show` 但被管道 grep 过滤）：
  - L17329：`git show dd3727cb -- tools/xlsx-merge/xlsx_merge_rules.py tools/xlsx-merge/xlsx_sheet_model.py | sed -n '1,240p'` → 结果 L17330（含 `diff --git` 与完整补丁上下文，只限这 2 个源文件）。
  - L17381：`git -C C:/Study/work show dd3727cb -- tools/xlsx-merge/tests/test_sheet_model.py tools/xlsx-merge/tests/test_rules.py tools/xlsx-merge/tests/test_rules_edges.py | grep -E "^\+.*def test_|^\+.*raise|^\+.*assert|^-.*def test_"` → 结果 L17382（只保留 +/- 形式的 def/assert 行，共 2984 字符；属于测试断言的 diff 级筛选，不是全文 diff）。
  - L17560：`git show b543f9c8 -- tools/xlsx-merge/xlsx_save_apply.py tools/xlsx-merge/bc-excel-merge/bcxlsx_table.py | sed -n '1,260p'` → 结果 L17561（含 `diff --git` 完整补丁，只限这 2 个文件）。
  - L17532：`git ls-tree -r --name-only 2c618b38 -- tools/xlsx-merge/tests`（取 map 前测试目录清单对照）+ `git show --stat --format="%h %s" 2c618b38 | head -10`（`2c618b38` 不是 8 个实现提交之一）。
  - 其余 6 个提交（`19f09ed3`、`7a2f01c8`、`6060b860`、`932d8a44`、`b729cb09`、`0cce579b`）在窗口内没有任何 diff 级 `git show`（含 `--stat` 之外的 git show），也没有 `git diff <c>^ <c>` 形式的命令（全窗口 `git diff` 只有 L17166、L17185 两组，都是 `2c618b38 8a992940` 跨 map 的区间 diff，不是逐提交）。
- 模型实际做的其它核对（非按提交 diff）：
  - L17276 写 `.tmp/stage-audit/trace_unittest.py`（用 `sys.settrace` 跑全量 unittest，统计 `tools/xlsx-merge` 与 `bc-excel-merge` 下各 `.py` 源码的未命中语句行，输出 `.tmp/stage-audit/unhit.txt`）；L17290 运行，L17296/17301/17312/17317 读取未命中段落。
  - 当前源码与测试的定点阅读（`nl -ba`/`sed`/`grep`）：L17334（`test_memory_validate.py` 方法名）、L17351（`xlsx_cell_value.py` + 测试）、L17362（`xlsx_merge_rules.py` 多段）、L17369（`test_cli.py` 与 `test_rules.py`）、L17386（多段源码）、L17403（`bcxlsx_tsv.py` + `test_data_tsv.py`）、L17414（`bcxlsx_save.py`）、L17419/17430/17498/17503（`xlsx_save_apply.py` 与测试）、L17477/17482（`bcxlsx_table.py` + `test_display_tsv.py`）、L17515/17553（直接 python 调用函数验证返回）、L17520（`test_bcxlsx_save.py`）、L17605/17611（`bcxlsx_open.py`）、L17641/17653（`xlsx_merge_validate.py`）；L17658–17674 又用 Read 读 6 个测试文件片段。
  - 文档侧：L17255 grep 三份文档标题、L17446/17460/17540/17572/17578/17594 读方案段落，L17764–17788 读文档对应片段。
  - 补测与补文档：L17688–17724 与 L17803 改 9 个测试文件补断言，L17740 跑全量 unittest（682 项 OK），L17753 用 `numbering.py issue` 取新号，L17817–17823 改 `Test Model Specification.md`（TM-18），L17838–17862 改 `Test Case Specification.md`（TCOV-110～112、TC-346～350、覆盖率表），L17952–17967 改 `Test Procedure Specification.md`（93→98 条、TP-5 改 33 条），L17989/L18023/L18032 改 `Decision Basis.md`（DEC-43）与错词。L18041 `check_docs.py` exit=0（L18044），L18043 `run_tests.py` 47 条全部通过（L18047），L18045 unittest `Ran 682 tests ... OK`（L18054）。L18076 删除 `.tmp/stage-audit`。L18084 汇报（自述含「仍有少量防御性分支未纳入断言…未单独补测。本轮改动未提交、未推送」）。
  - 全程 T8 没有再派 `criteria-checker`（第 6 步复查仍是 16000/16234/16379 三次）。

## 5. 是否存在「基于 git 的枚举」本身就漏掉的证据，或 git 口径与用户期望口径的冲突原文

**结论：没有发现「git 枚举本身漏掉测试文件或提交」的证据。窗口内没有 `git ls-files`（0 次）；3 次 `git ls-tree` 中 2 次查 `docs/test-design`（B0 判定，L15993、L17158），1 次查 `2c618b38` 的 tests（L17532，作 map 前对照）。真正用来枚举测试文件的是 `ls`、`for f in tests/test_*.py`、`grep`，不是 git。而窗口里按 git 取得的提交/测试变更清单是准的，与目录枚举对得上。**

- git 枚举本身没漏的证据（命令里有限定路径/截断，但未造成漏项）：
  - `sed -n '1,60p'`（L17235）：上面已核，8 段都完整输出到 summary 行，未截断。
  - `| tail -8`（L17185 `git diff --stat … -- tests | tail -8`）：stat 列表只显示最后 7 个文件加合计行，但同一命令后面的 `--name-status | head -50` 完整列出 21 行，合计 21 个文件也未超 head -50，所以信息没丢。
  - `| tail -5`（L17166 `git diff --stat 2c618b38 8a992940 -- tools/xlsx-merge | tail -5`）：只显示 stat 末尾 4 个源文件 + 合计行（54 files），模型若只凭这 4 行会看不到完整源码文件清单——这是**窗口内唯一一处「命令本身只给了部分文件清单、结果里又没有完整列表」的地方**（L17173 该段只有 `xlsx_save_apply.py`、`xlsx_save_materialize.py`、`xlsx_save_patch.py`、`xlsx_sheet_model.py` 和合计行）。但它只是 `--stat` 的源码改动量展示，模型并未用它当测试文件清单；测试文件清单来自同窗口的完整 `--name-status`（L17186）。
  - `-- tools/xlsx-merge`（L17235 `git show --stat`、L17166 `git diff --stat`）：限定只看 `tools/xlsx-merge` 目录下的改动。8 个实现提交对测试文件的改动都在 `tools/xlsx-merge/tests/` 内（`test_*.py` 没有落在该目录之外的情况：`bc-excel-merge` 在 `tools/xlsx-merge` 下），所以不影响测试文件枚举；但会排除 `.scratch/` 下的计划/设计文档（模型在 L17173 的提交列表里能看到这些 `docs(xlsx-merge)` 提交，知道其存在）。
  - `2c618b38` 基线起点：它是 2026-12-26 的归档提交（`docs(xlsx-merge): 归档合法 sheet 页名单阶段 3.2 完成状态`），早于阶段 3 实现提交 `19f09ed3`，因此 `2c618b38..8a992940` 的 diff 覆盖了 map 全部源码与测试改动（54 文件 13385 行 / 测试 21 文件 8298 行）。选这个起点没有漏掉阶段 3 的变更；反过来说，`8a992940`（HEAD）作为「代码基线」包含阶段 3–10 全部实现提交这一点在 L17158/L17159、L17215 都被确认。
- 更直接说明「不是 git 枚举漏了」的对照：
  - 模型在 L14820 就通过 `ls` 看到全部 29 个测试文件名（含全部 10 个漏掉文件）；L17186 又通过 `git diff --name-status` 看到 `test_memory_validate.py` 是 map 新增（`A`）、`test_rules.py` 等在 map 期间改过（`M`）。信息给到了，模型在 T1 写方案时没把它们写进 TP 文件表（L15836）——这是设计取舍，不是枚举手段漏数据。
  - 模型自己在 L17157 thinking 里把缺口归因写得很清楚：「原测评设计是在开发完成后把已有测试分组映射成 TC，设计本身不是从零独立推导所有代码路径，可能漏掉测试没有覆盖的分支」；L17202 thinking：「本轮测评设计是把已有测试按需求和设计映射成 TC（DEC-35 等），并非对全部 13,385 行改动逐提交/逐分支做覆盖验证」。
- git 口径与用户期望口径的冲突原文（按时间顺序）：
  - 模型第 6 步 B0 与增量判定（git 口径本体）：L15912 确认 `HEAD=8a992940…` 且六份文档均为 `M` → 按技能规则 B0 取 HEAD；L15926 先提交六份（`82844320`）；L15993 `git ls-tree -r --name-only 8a992940 -- "tools/xlsx-merge/docs/test-design"` 输出六份全在（L15994）→ 判「增量」（L15903 thinking「They exist (old docs committed). So 增量: range = diff entries plus referenced old items」；L15992 thinking「since B0 has six docs existing, it's 增量」）；L15975 `review_prep.py diff "…/docs/test-design" --base 8a992940… --head HEAD`（结果 L15976，`== 变更条目 ==` 全是 `Test Model Specification.md｜TM-1` 这类文档条目）。第 1 轮派单 L16000 范围行照此写「增量：只查 diff.txt 变更条目清单与引用旧条目编号清单中的条目…」。
  - 用户 L16557：「测评方案这么多改动，落成只有这么点吗？」→ 模型 L17110 承认「按『有对应模块测试』就认作已覆盖…结果只改了两处」。
  - 用户 L17117：「本map这么大规模的修改，对应的测评就这么点吗？是基于部分提交做的测评吗？」→ 模型 L17215：「不是基于部分提交做的，但现在的测评范围确实没有覆盖本 map 的全部改动和全部测试。」以及「第 6 步独立复查按技能规则判定为『增量』：因为 `B0` 中已有旧六份文档，`criteria-checker` 只查了本轮 diff 涉及的条目和直接引用条目，没有对全部 93 条 TC 和所有阶段提交做全量复查。」
  - 用户 L17217：「本次的测评是基于阶段10？」→ 模型 L17222：「代码基线是阶段 10 完成后的状态…问题在于覆盖粒度——方案的规程只列了 19 个测试文件、93 条 TC，独立复查又因旧六份文档已在基线中而按增量范围执行，没有对阶段 3–10 全部提交逐条全量核对。」
  - 用户 L17230：「按阶段 3–10 的提交逐段核对并补齐测评。」
  - 模型 thinking 里对口径差异的原话：L17130「测评方案依据需求与设计文档，不依赖 commit；但第 6 步独立复查按 skill 判定是增量/全量，可能只复查了本轮 diff 条目。落成跑测跑的是全量运行器和全量 unittest」；L17184「测评对象不是 commit 集合，而是 requirements + stage-design 3-10 的全部条款和最终源码」。

## 对「根因」判断的可核实表述（供对方参考口径）

可下结论的事实链：
1. 漏测发生在方案设计阶段（T1–T5），范围口径 = requirements 验收条件（DEC-20/DEC-27）+ 把已有测试映射成 TC；模型手上有 `tests/` 全目录（14820），但只把选定需求主线的测试文件写进 TP，没有按提交或按测试文件清单做覆盖核对。git 在这一步不参与。
2. 第 6 步的 git「增量」口径（B0=HEAD 8a992940、`git ls-tree` 见六份已在、`review_prep.py diff` 只 diff 六份文档）使独立复查只看本轮改动的文档条目；它与第 1 点叠加，让「方案漏掉 10 个测试文件」在三轮复查里都没被发现（子代理在第 2、3 轮还整份读了 `stage-design-3…10` 与部分源码，但派单范围把它们限定为「增量条目 + 引用旧条目」）。这一层是 git 口径起间接作用的地方。
3. 用户追问后，模型才引入「按提交核对」的口径（17185/17215 的 git 对账）。17230 之后它只做了 2 个提交的 diff 级 `git show` 加当前源码/覆盖率脚本的片段式核对；最终补测结果是：L17967 一次 Edit 把缺的 10 个测试文件全部加进了 `Test Procedure Specification.md` 的文件清单（new_string 比 old_string 多出的恰好是 `test_memory_validate.py`、`test_rules.py`、`test_rules_edges.py`、`test_sheet_model.py`、`test_validation_scan.py`、`test_layer1_workspace.py`、`test_out_of_range.py`、`test_read.py`、`test_write.py`、`test_ignored_sheet.py` 这 10 个，与 L17198 的 19+10=29 完全对应），并新增 TM-18、TCOV-110～112、TC-346～350（补的是行为与分支级增量，unittest 676→682）；同时 L18084 仍保留边界自述「仍有少量防御性分支未纳入断言…未单独补测」。这次补测没有把每个提交都做逐段 diff 核对，但 10 个文件清单上的漏项已补上。
