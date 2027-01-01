# 实施子阶段 6-1 实施计划：技能主流程改写与异常处理同步

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `plugin/skills/test-case-design/SKILL.md` 整份改写为六个 JSON 产出、编号自管、机械检查一次查完、全量审核 N+1 与复审循环的新流程，并同步 `plugin/skills/test-case-design/references/异常处理.md` 的第 6 步报错分流。

**Architecture:** 只改两份 Markdown 文档，不改任何脚本、判据、模板定稿、README 或版本号文件。先改 `异常处理.md`（它引用的两个 `SKILL.md` 锚点在新旧 `SKILL.md` 中都存在，改完即独立成立）；再整份重写 `SKILL.md`（引用 Task 1 已落盘的 `第 6 步报错分流` 节名）。每个任务先用 Python 断言脚本在现行旧文件上跑出失败（红），写入新文档后跑出通过（绿），再跑仓库既有校验脚本后提交。

**Tech Stack:** Markdown 文档；开发自带验证用 Python 3 标准库（`re`、`subprocess`、`sys`、`pathlib`）内联 heredoc 运行与 bash 调 `checks/verify.sh`，不新增任何入库脚本或测试文件。

**Spec:** `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-6-1.md`

**执行前必读的定稿与位置（沿设计的引用链收集，全部为 worktree 内绝对路径）：**

- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-6-1.md` 全文（本计划的直接设计依据；各节要写什么、命令参数、退出码、派单模板、表格行内容、mermaid 源码以它为准）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/requirements.md` 的 `Status` 节、`范围内` 节（`产出本体` 前两行、`编号自管` 各行、`机械检查脚本` 各行、`机械检查范围` 各行、`覆盖率 100%`、`审核模式`、`全量审核 N+1` 四行、`语义判据`、`备料`、`复审` 四行、`复审循环`、`复审报告` 两行、`审核运行材料` 五行、`模型参数`、`待办清单与终检` 五行）、`范围外` 节、`触发条件` 节、`核心流程` 节、`输入与取值范围` 节、`改动项与改动边界` 节、`正常结果` 节、`异常结果` 节、`怎么算做完` 节。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节（含其下「本需求不涉及非功能约束」正文与四行维度表）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/architecture-design.md` 的 `系统边界` 节、`外部强加的约束` 节、`模块清单与职责` 节（`技能主流程`、`参考文档`、`语义判据文件`、`脚本入口` 各行）、`依赖方向` 节（`技能主流程` 行）、`非功能约束的架构应对` 节、`技术选型与部署形态` 节、`架构原则与跨阶段约束` 节。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`；实施子阶段不另建高层子文档）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/plan.md` 的 `阶段 6：开发（技能主流程改写与发布收尾）` 节与 `实施子阶段 6-1：技能主流程改写与异常处理同步` 节（含版本号目标改 `1.46.31` 的前提说明；6-1 本身不改版本号文件）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/文档模板.md` 的 `一、通用信息` 节、`二、唯一标识符与英文名` 节、`三、测试模型规格说明（Test Model Specification.json）` 节、`四、测试用例规格说明（Test Case Specification.json）` 节、`五、测试规程规格说明（Test Procedure Specification.json）` 节、`六、测试数据需求（Test Data Requirements.json）` 节、`七、测试环境需求（Test Environment Requirements.json）` 节、`八、对应表与追溯` 节、`九、决策依据（Decision Basis.json）` 节，以及开头文件名表与 `expected` 栏引用 `SKILL.md` 处、目录名格式引用 `SKILL.md` 处。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/流程.md` 的 `一、本过程的输入与产出` 节、`二、建测试模型（TD1）` 节、`三、识别测试覆盖项（TD2）` 节、`四、导出测试用例（TD3）` 节、`五、创建测试规程（TD4）` 节（重点核对第 19 行 100% 口径与第 29 行只写六个 `.json`）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/覆盖率与完成准则.md` 的 `一、通则` 节、`二、分母速查` 节、`三、各技术的覆盖率要求` 节、`四、覆盖率的计算、判定与写入` 节。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/技术选型与组合.md` 的 `一、选哪几门技术` 节、`二、怎么组合` 节、`三、各建什么模型` 节、`四、做到什么程度` 节、`六、什么情况下该换别的技术` 节。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/review-criteria.md` 的 `总则` 节、`判据组 1：预期结果可判与判对地方` 节、`判据组 2：动作与夹具必要性` 节、`判据组 3：输入写法与指代` 节、`判据组 4：依据核对` 节、`判据组 5：模型忠实依据、不可行与风险选档相符` 节、`判据组 6：覆盖有效性` 节、`判据组 7：规程、执行器、层次、数据与环境合理性` 节、`判据组 8：DEC 自洽` 节、`整体审查判据` 节、`复审判据与报告格式` 节（核对派单模板里写的判据节名与判据编号，如 `2.1`/`2.2` 豁免、`4.3`、`5.2`、`5.4`、`7.3-b`、`8.1`、`8.2`、`O.1`、`R.1-口径`）。
- 阶段 5 已定稿脚本（核对命令行、参数必填性、退出码、stdout 固定输出与文件名常量，只读不改）：
  `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/check_docs.py`，
  以及 `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/` 下的 `prepare.py`、`review.py`、`rereview.py`、`numbering.py`、`loader.py`、`vocab.py`。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/GLOSSARY.md`（`测评方案` 与 `测试设计` 词条及其 `_Avoid_`：指代产出时用「测评方案」，不单独用「方案/本方案」）。
- 现行待改文件（只读参照）：`C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/SKILL.md` 全文（frontmatter 第 1～4 行、`## 必须照写的几个词` 下的表、禁用具体环境名表等要原样保留的部分从这里取原文）、`C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/异常处理.md` 全文。

## Global Constraints

- **工作目录与 git 边界**：所有操作在 worktree `C:/Study/shared-skills/.claude/worktrees/stage-5`（分支 `stage-5`）内进行，命令里路径写全（或 `git -C`）；不动主仓库 `C:/Study/shared-skills` 工作区、不让主目录切分支、不用 `git stash`/`git stash pop`、不 `git push`、不 `--amend`、不改仓库 git 配置与钩子文件。
- **改动范围白名单**：整个 6-1 只修改两份文件——`plugin/skills/test-case-design/references/异常处理.md`（仅 Task 1 改）与 `plugin/skills/test-case-design/SKILL.md`（仅 Task 2 改，Task 1 不得改它）。不改 `README.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（版本号保持 `1.46.26`，归 6-2）、`文档模板.md` 等全部阶段 3～4 定稿 `references/*.md`、`scripts/` 下所有文件、`numbering.json`、`tests/`、`checks/`、`evals/`；不在 `plugin/` 下新增或删除任何文件或目录；不新建入库文档或测试。
- **不 `git add` 非本任务文件**：工作区预先存在的 `M .scratch/test-case-design-json-sources/plan.md`、`?? .scratch/test-case-design-json-sources/stages/`（设计与本计划文档）、`?? .scratch/test-design-redesign/` 等一律不 `git add`；禁用 `git add -A`、`git add .`；每个任务只提交本任务那一行写明的显式文件路径。
- **开发仓库提交规则（用户既定规则）**：每个任务提交带 `--no-verify`，并在任务完成报告里显式注明「本次提交按既定开发规则使用了 `--no-verify`，提交前已跑完本计划验证步骤」；提交信息正文用中文、写清做了什么与为什么，不加 `Co-Authored-By:`、`Generated with` 等任何 AI 署名。注意：这是开发仓库本身的提交规则；写进 `SKILL.md` 给技能使用者规定的「六个 JSON 普通提交」规则恰好相反——使用者普通提交**不加 `--no-verify`**、不 `--amend`、不空提交、不 `git push`、失败删临时材料目录停下报告，两者不可混写。
- **`SKILL.md` 骨架逐字固定**：frontmatter 第 1～4 行与 HEAD 版本一字不动；正文无 `#` 一级标题；14 个二级标题按设计 `1.1` 逐字与顺序排列（字面列表见 Task 2 Step 2 断言 `expected_h2`）；`## 第 6 步：自检与独立复查` 下恰有 8 个三级标题，顺序为 `进入前提与临时材料目录`、`台账 ledger.md`、`全量审核 N+1`、`统一核实分拣`、`复审循环与降级全量`、`循环终止条件与次数上限`、`临时材料目录文件清单`、`完成判据、汇报、清理与恢复`；`## 写产出时的通用规矩` 下恰有 `写条目前先取号`、`用例目录名派生`、`产出里要有的东西` 3 个三级标题。除上述之外不另设任何 `##` 或 `###` 标题（各节内部小点用粗体段首或有序/无序列表）。三份 `prompt` 模板按设计原文放进 ` ```text ` 围栏代码块（标题断言脚本先剔除围栏代码块再统计，模板内容照抄设计即可）。
- **外部反向引用锚点必须成立**：
  - `文档模板.md` 开头文件名表左列六个中文名原样作 `SKILL.md` 第一张表左列：测试模型规格说明、测试用例规格说明、测试规程规格说明、测试数据需求、测试环境需求、决策依据，右列对应六个 `.json` 固定文件名。
  - `SKILL.md` 开头保留原句「目录由用户或调用本技能时给出；没给就先问，不猜默认路径；目录不存在就建」（供 `异常处理.md` 第 5 行引用）。
  - 保留二级标题 `## 六份里不许出现的东西`（`文档模板.md` 精确引用）与 `## 手上已经有一组用例、不是从零设计时`（`异常处理.md` 第 9 行引用）。
  - `### 写条目前先取号` 写明 `python scripts/check_docs.py issue` 取号与 `numbering.json`（`extra_series`）写法；`### 用例目录名派生` 写明 `names` 命令、`tp<规程号段>-<位次段>-TC-<用例号>-<english_name>` 格式与位次/补零 `W` 规则（供 `文档模板.md` 两处指回）。
  - `异常处理.md` 新增二级标题逐字为 `## 第 6 步报错分流`（`SKILL.md` 的 `## 撞见问题怎么办` 与第 6 步分流处按这个名字引用它）。
- **产出与完成准则口径**：只产六个固定文件名 `.json` 作为测评方案唯一本体，不产六份 `.md`、不由脚本生成 Markdown 视图、不做存量旧 `.md` 原地迁移；指代产出用「测评方案」（不单独用「方案/本方案」）。测试完成准则统一按所选档位全部可行覆盖项 100%，不设低于 100% 的档内子集档、不问用户；已有测试计划只作测试依据参考，第 0 步「测试完成准则」行与 `## 方法上的几处边界` 第二条都不保留「照测试计划取完成准则/完成准则优先从已有测试计划取」旧句。`english_name` 六类对象条目必填、匹配 `^[a-z][a-z0-9_]*$`、不带编号、照 `goal` 或 `description` 取、**同类内唯一**，`DEC` 条目与 `model_trace`/`coverage_map` 不写。
- **第 6 步审核与运行契约**（两份成品一致，细节按设计 3.1～3.9、4.2、6.1～6.3）：
  - 语义审核只有全量审核 N+1 与基于上轮不符合项修复的复审两种形态；所有语义子代理 `subagent_type: "general-purpose"` 且每次显式传 `model: "sonnet"`；子代理不改六个 JSON、不改 git、不查不报 `--rules` 机械项、不重算覆盖率。
  - `ledger.md` 含设计 `3.2` 的 11 个字段，`当前阶段` 只写 `机械检查`/`全量判据组`/`整体审查`/`第 N 次复审`（具体次数）/`收尾` 五类值；`触发场景` 主分类词为 `初次全量`/`复审`/`降级全量`；每次派单前与收到返回后立即更新台账。
  - 临时材料目录算式与脚本一致：`tempfile.gettempdir()` 下 `tcd-review-<sha256(os.path.normcase(os.path.realpath(prod_dir)).encode("utf-8")).hexdigest()[:12]>`，不在产出目录内；跑 `prep-review`/`prep-rereview` 前先跑 `check_docs.py --rules` 落 `rules.txt` 到该目录；`names` 不传 `--out` 直接读 stdout；`prep-review` 的 `--mech-report` 主流程统一不传；`--json-report` 说明按设计 `5.2` 末尾指定位置写一次（放 `机械检查到零错` 段，不重复）。
  - 全部先按退出码分流，不假定统一错误前缀；仅核对两处固定输出：`prep-review` 退 2 看输出是否含 `机械检查未退 0`；`prep-rereview` 退 3 看 `reroute_to_full: true`（首行）、`命中原因：`（次行）并逐条抄 `- <原因>`。
  - `aggregate-reports` 首次退 2 唯一规则：先跑一次 `reconcile --out`——它退 2 删临时目录停下报告；它退 1 对未过组整组重派到 `reconcile` 退 0（不改 JSON、次数上限不设）后只重跑一次 `aggregate-reports`；它已退 0 直接只重跑一次 `aggregate-reports`；这唯一一次重跑退 0 继续，仍退 2 删临时目录停下报告（聚合本身不循环重试）。
  - 子代理返回分界唯一规则：Agent 正常完成并返回最终消息时，判据组/复审不以回复文本判成败，直接跑 `reconcile`（全量 `reconcile --out` 或复审单对 `reconcile --out ... --brief ... --report ...`），退 0 继续、退 1（含缺报告文件）整组（复审整轮新派 1 个）重派循环到退 0（次数上限不设，不改六个 JSON；复审补派 `FIX_BASE` 不滚动、复审次数不重复累加），退 2 删临时目录停。只有两种情形判「子代理无效返回或环境错误」走删临时目录停下报告且不自动重派：① Agent 工具/运行环境层失败（调用报错、子代理进程异常终止未正常返回最终消息）；② 整体审查正常返回但 `report-overall.md` 未写出、为空或不可读（整体审查不进 `reconcile`）。会话中断恢复续做时的补派按设计 `3.9` 单独写清，不与运行时判定混淆。
  - 文件内容归属准确：`table-a.md` 只含多组共指表 A 与「## 未结构化解析」附注（未结构化解析条目标注「未结构化解析」）；跨条目全量一行总览表与高相关簇表在 `shared.md`，不写进 `table-a.md`。
  - 循环次数上限：7 类循环（机械检查修复、全量组对账补齐、复审/全量审核主循环、复审对账补齐、范围外观察顺手修、设计步骤回走、已有用例入口补缺）终止条件与次数上限照设计 `3.7` 表逐行写，次数上限均为「不设」；不写任何「重跑至多 N 次」「重派一次仍失败」式硬上限。
- **成品 0 命中禁用串与文本纪律**：下列字符串在 `SKILL.md` 和 `异常处理.md` 两份成品里都必须 grep 0 命中（清单本身不抄进成品）：
  `review_prep`、`scan-legacy`、`prefilter`、`diff.txt`、`criteria-checker`、`numbering-manager`、`numbering.py`、`numbering.project.json`、`Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Decision Basis.md`、`## 用户决策`、`## 模型决策`、`覆盖率自检`、`结果段`、`B0`、`HEAD~1`、`至多 1 次`、`至多 2 次`、`条件复检`；
  以及内部实现/元话语/旧准则残留：`scripts/tcd`、`tcd/`、`vocab.py`、`本设计`、`stage-design`、`stage-plan`、`实施子阶段`、`被测项目已有测试计划的照计划取`、`完成准则优先从被测项目已有的测试计划里取`（注意 `tcd-review-` 临时目录前缀合法，不要禁裸词 `tcd`）。
  两份成品全部字符码点 ≤ U+FFFF 且不含 U+FE0F（不用 emoji、不用变体选择符）；正文平白直叙中文，键名/命令/路径/枚举原样放反引号；不用「闭环」「咬人」「留白」「坑」等比喻说法；成品里不出现「可选增强」式商量语，按设计定为必做的规则一律写成明确指令。
- **无需求/设计缺口留白**：按 Global Constraints 与本计划执行；若实现中发现设计或定稿事实冲突（七项判据：公开接口、模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、状态转换），按 SDD 原文写 `Ruling:` 或停下报告，不自行改定稿文件、不补写需求。

## Review Focus

- **旧工具名/旧上限以「不再使用……」否定句或括号注形式混入成品**，或旧「照测试计划取完成准则」句漏删：两个任务脚本都断言完整 `banned` 禁用串列表（含旧工具名、旧上限词、旧完成准则两句、`重派一次仍失败`）在各自成品 0 命中（Task 1 Step 2/Step 4 脚本，Task 2 Step 2/Step 5 脚本）覆盖。
- **命令参数写错、漏必填参数或编造参数**（典型：`reconcile` 单对漏 `--out`、`prep-rereview` 漏必填 `--base`/`--basis`、`issue` 前缀漏结尾 `-`、`names` 误传 `--out` 落临时材料目录）：两个任务脚本都从实跑 `check_docs.py` 无参 `USAGE` 提取合法 `--flag` 集合对命令片段做差集断言，并各自断言关键参数/命令短语存在（Task 1 脚本断言 16 行表内 `机械检查未退 0`、`reroute_to_full: true` 等行标记；Task 2 脚本 `must_have` 断言全部 `--basis`/`--src`/`--out`/`--base`/`--brief`/`--report` 等参数短语），并由审查者对照设计 `3.1`/`3.4`/`3.6` 命令块核对漏写项（Task 1 Step 2/4、Task 2 Step 2/5）覆盖。
- **`table-a.md` 与 `shared.md` 内容张冠李戴、`aggregate-reports` 首次退 2 被写成「循环重跑聚合直到退 0」**：Task 2 脚本断言 `s_full`（全量审核小节）含 `aggregate-reports`、`只重跑一次`、`reconcile` 且不含 `重跑至退 0`/`重跑聚合直到`，`must_have` 断言两份材料文件名都在，审查者再对照设计 `3.4` 第 9 步、`3.8` 文件表与 `4.2` 对应行核对 `table-a.md` 只含表 A 与未结构化附注（Task 2 Step 2/5 脚本与审查覆盖）。
- **子代理分流前后矛盾**（正常返回缺报告被送进删目录停止，或工具环境失败被写成自动重派）：Task 1 脚本断言第 13 行「子代理无效返回或环境错误」行含「不自动重派」、第 9/11 行对账退 1 行独立成重派行；Task 2 脚本断言 `s6`（第 6 步）与 `err_md`（`异常处理.md`）都同时含 `子代理无效返回或环境错误` 和 `不自动重派` 且全文不含 `重派一次仍失败`（Task 1 Step 2/4、Task 2 Step 2/5 脚本覆盖）。
- **骨架/锚点断链或混入非 BMP、emoji、设计元话语**：Task 1 脚本断言去围栏 H2 恰为 `['第 6 步报错分流']`、`git show HEAD:` 前 6 条 bullet 逐行保留、非 BMP/U+FE0F 为 0；Task 2 脚本断言 frontmatter 前 4 行与 HEAD 逐字相等、去围栏后 14 个 H2 与两组 H3 精确列表、`expected_h2` 与 `must_have` 覆盖全部反向锚点短语与非 BMP/U+FE0F 为 0；Task 2 脚本还断言 mermaid 节点全已声明与 `c1`/`c2`/`r5`/`s5b`/`s4r`/`s12b` 等关键节点存在及跨文件 `异常处理.md` 新节存在（Task 1 Step 2/4、Task 2 Step 2/5 脚本覆盖）。

---

### Task 1: 同步改写 `references/异常处理.md`

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/异常处理.md`
- Test: 无入库测试文件；用 Step 2 与 Step 4 的内联 Python 自查脚本（同一脚本跑两次：先红后绿）与 Step 4 的仓库校验命令

**Interfaces:**
- Consumes: 设计 `stage-design-6-1.md` 的 `4.2` 节（五步改动与 16 行三列表逐行原文）、`3.4` 第 7～10 步、`3.6` 第 3～4 步、`6.1` 错误表达段；`requirements.md` 的 `异常结果` 节与 `审核运行材料` 行；现行 `异常处理.md` 第 3～8 行六条通用 bullet（从 `git show HEAD:` 取基线逐字核对）。
- Produces: 改写后的 `异常处理.md`，对后续 Task 2 与审查提供这些确定事实：二级标题恰有且仅有 `## 第 6 步报错分流`；其下三列表表头逐字为 `| 情形与发现方式 | 怎么处理 | 临时目录处理与去向 |`，数据行恰 16 行；第 9 行口径与全量审核 N+1/复审触发一致；前 6 条通用 bullet 一字未动；末尾总结句含 `本文不是新的流程步骤`；全文禁用串 0 命中。

- [ ] **Step 1: 读现行文件、设计对应节与定稿脚本退出码**

  用 Read 读取：
  - `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/异常处理.md` 全文（11 行）；
  - `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-6-1.md` 的 `3.4`（第 7～10 步对账与聚合规则）、`3.6`（第 3～4 步复审对账）、`4.2`（五步改动与 16 行表）、`6.1`（错误表达段）；
  - `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/requirements.md` 的 `异常结果` 节与 `核心流程` 节；
  - 必要时用 Grep 查 `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/check_docs.py` 与各 `tcd/` 模块确认 16 行表里的退出码与固定输出串与脚本一致（只读，不改）。

- [ ] **Step 2: 写好自查脚本并在现行旧文件上跑出失败（红）**

  原样运行下面这段内联脚本（路径已写全，在哪个目录跑都一样）。它应在现行 11 行旧文件上退出码非 0，失败信息指向缺 `## 第 6 步报错分流`（若失败来自脚本语法错误或 `git show` 路径错误，先修脚本再跑到「确因缺新内容而失败」为止）：

```bash
python -X utf8 - <<'PY'
import re
import subprocess
import sys
from pathlib import Path

WT = Path("C:/Study/shared-skills/.claude/worktrees/stage-5")
REL = "plugin/skills/test-case-design/references/异常处理.md"
P = WT / REL
t = P.read_text(encoding="utf-8")
skill_now = (WT / "plugin/skills/test-case-design/SKILL.md").read_text(encoding="utf-8")

def strip_fences(text):
    out = []
    fence = None
    for line in text.splitlines():
        s = line.lstrip()
        if fence is None:
            if s.startswith("```") or s.startswith("~~~"):
                ch = s[0]
                n = len(s) - len(s.lstrip(ch))
                fence = ch * n
                continue
            out.append(line)
        else:
            if s.startswith(fence) and set(s.strip()) <= {fence[0]}:
                fence = None
    return "\n".join(out)

assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F], "含非 BMP 或 FE0F"
assert t.splitlines()[0].strip() == "# 异常处理", "首行标题不对"
head = subprocess.run(
    ["git", "-C", str(WT), "show", "HEAD:" + REL],
    capture_output=True, text=True, encoding="utf-8", check=True,
).stdout.splitlines()
for line in head[2:8]:
    assert line and line in t.splitlines(), f"前 6 条通用 bullet 未原样保留: {line[:30]}"

clean = strip_fences(t)
h2 = re.findall(r"^## (.+)$", clean, flags=re.M)
assert h2 == ["第 6 步报错分流"], f"二级标题应恰为 ['第 6 步报错分流']，实际: {h2}"
assert "本文不是新的流程步骤" in t, "缺末尾『本文不是新的流程步骤』"
assert "目录不存在就建" in skill_now and "## 手上已经有一组用例、不是从零设计时" in skill_now, "SKILL.md 锚点缺失"

sec = t.split("## 第 6 步报错分流", 1)[1]
tlines = [l for l in sec.splitlines() if l.strip().startswith("|")]
assert tlines, "报错分流表不存在"
header_cols = [c.strip() for c in tlines[0].strip().strip("|").split("|")]
assert header_cols == ["情形与发现方式", "怎么处理", "临时目录处理与去向"], header_cols
for l in tlines:
    cols = [c.strip() for c in l.strip().strip("|").split("|")]
    assert len(cols) == 3, f"不是三列: {l[:40]}"
rows = tlines[2:]
assert len(rows) == 16, f"数据行应 16 行，实际 {len(rows)}"

row_marks = [
    ["默认机械检查退 1"],
    ["默认机械检查退 2"],
    ["prep-review", "机械检查未退 0"],
    ["prep-review", "其它退 2"],
    ["prep-rereview", "退 2"],
    ["diff", "退 2"],
    ["非 git"],
    ["普通提交失败"],
    ["全量", "reconcile", "退 1"],
    ["aggregate-reports", "首次退 2", "只重跑一次"],
    ["复审单对", "reconcile", "退 1"],
    ["prep-rereview", "退 3", "reroute_to_full: true"],
    ["子代理无效返回或环境错误", "不自动重派"],
    ["台账与盘上状态对不上"],
    ["误报"],
    ["范围外观察"],
]
for idx, (row, marks) in enumerate(zip(rows, row_marks), 1):
    for m in marks:
        assert m in row, f"第 {idx} 行缺关键词 {m}: {row[:80]}"

banned = [
    "review_prep", "scan-legacy", "prefilter", "diff.txt", "criteria-checker",
    "numbering-manager", "numbering.py", "numbering.project.json",
    "Test Model Specification.md", "Test Case Specification.md",
    "Test Procedure Specification.md", "Test Data Requirements.md",
    "Test Environment Requirements.md", "Decision Basis.md",
    "## 用户决策", "## 模型决策", "覆盖率自检", "结果段", "B0", "HEAD~1",
    "至多 1 次", "至多 2 次", "条件复检",
    "scripts/tcd", "tcd/", "vocab.py", "本设计", "stage-design", "stage-plan",
    "实施子阶段", "被测项目已有测试计划的照计划取",
    "完成准则优先从被测项目已有的测试计划里取", "重派一次仍失败",
    "闭环", "咬人", "留白",
]
for b in banned:
    assert b not in t, f"命中禁用串: {b}"

proc = subprocess.run(
    [sys.executable, str(WT / "plugin/skills/test-case-design/scripts/check_docs.py")],
    capture_output=True, text=True, encoding="utf-8",
)
assert proc.returncode == 2, f"无参 check_docs.py 应退 2，实际 {proc.returncode}"
allowed = set(re.findall(r"--[a-z][a-z0-9-]*", proc.stdout))
frags = re.findall(r"`([^`\n]*check_docs\.py[^`\n]*)`", t)
used = set()
for f in frags:
    used.update(re.findall(r"--[a-z][a-z0-9-]*", f))
assert not (used - allowed), f"不认识的 check_docs.py 参数: {sorted(used - allowed)}"

print("PASS 异常处理.md 全部自查通过")
PY
```

  Expected: 退出码非 0，报 `AssertionError: 二级标题应恰为 ['第 6 步报错分流']，实际: []`。

- [ ] **Step 3: 按设计 `4.2` 用 Edit 改写 `异常处理.md`**

  用 Edit（不要 Write 整份重抄前 6 条，避免改动未要求改的字）按设计 `4.2` 五步修改 `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/异常处理.md`：

  1. 第 1 行 `# 异常处理` 不动。
  2. 第 3～8 行六条通用 bullet 一字不动（`git show HEAD:` 第 3～8 行逐行仍在文件中，Step 2 脚本会核）。
  3. 第 9 行按设计 `4.2` 第 3 步改写后半句：保留入口指向「改测评方案只在这边做」类入口语与补用例说法，明确照 `SKILL.md` 的「手上已经有一组用例、不是从零设计时」节走（可用反引号写节名 `手上已经有一组用例、不是从零设计时`，不带 `##` 以免 grep 混淆），写清：改对应 JSON 条目、缺的覆盖项与用例按第 3/4 步补（取号用 `check_docs.py issue`）、`model_decisions` 只往后加且既有条目不改（`user_decisions` 按用户输入处理）、已有条目在原有基础上改/补不推倒重来、六个 JSON 都补齐到产出目录；改完进入第 6 步审核时按全量审核 N+1 走（只有第 6 步审核报不符合项且主控制已修复后才走复审）。指代产出用「测评方案」。
  4. 在末尾总结句之前插入二级节 `## 第 6 步报错分流`：先写设计 `4.2` 第 4 步那句引导话（说明只在第 6 步撞见下表时查、`check_docs.py` 指本技能 `scripts/check_docs.py` 运行用绝对路径、『删临时目录』指整目录删除第 6 步临时材料目录且未建不用删、删后报告附报错原文/涉及路径/相关时 `git status`、均不进入第 7 步不把未过环节当成通过），随后原样放入设计 `4.2` 的那张三列表（表头 `情形与发现方式 | 怎么处理 | 临时目录处理与去向`，16 行数据行，内容逐行照设计 `4.2` 表格写全，不缩写省略括号里的规则，不改行序、不加行、不删行）。注意第 3 行保留固定串 ``机械检查未退 0``，第 10 行写全 `aggregate-reports` 首次退 2 先跑 `reconcile` 分流与「只重跑一次」、仍退 2 停止，第 12 行写全 `reroute_to_full: true` 与 `命中原因：`，第 13 行写全「子代理无效返回或环境错误」只含两类情形（Agent 工具/环境层失败未正常返回；整体审查正常返回但报告未写出/为空/不可读）、含「不自动重派」，并写明判据组/复审正常返回缺报告走上面对应 `reconcile` 退 1 行重派。
  5. 原末尾第 11 行改为（照设计 `4.2` 第 5 步）：`**本文不是新的流程步骤**：SKILL.md 的主流程照旧，异常处理只在撞见问题时查；不要把它当每一步开头的检查清单。`
  6. 通读一遍成品：确认没有任何「设计」「实施子阶段」字样，没有单独用「方案」指代测评方案（「改测评方案」是复合词允许），没有非 BMP/U+FE0F 字符。

- [ ] **Step 4: 重跑自查脚本确认通过（绿），并跑仓库相关校验**

  1. 原样重跑 Step 2 的同一段 `python -X utf8 - <<'PY' ... PY` 脚本。
     Expected: 退出码 0，最后一行输出 `PASS 异常处理.md 全部自查通过`。
  2. 跑仓库校验模块（Task 1 改了 `plugin/skills/` 下文件，pre-commit 会选中 `70`、`75`、`90` 三个模块，这里预先手动跑确认全过）：

     Run:
```bash
   git -C "C:/Study/shared-skills/.claude/worktrees/stage-5" status --porcelain -- plugin/ tests/ checks/
   bash "C:/Study/shared-skills/.claude/worktrees/stage-5/checks/verify.sh" 70-version
   bash "C:/Study/shared-skills/.claude/worktrees/stage-5/checks/verify.sh" 75-include
   bash "C:/Study/shared-skills/.claude/worktrees/stage-5/checks/verify.sh" 90-test-case-design
```
     Expected: 第一条 `git status` 只输出 ` M plugin/skills/test-case-design/references/异常处理.md`（无 `plugin/` 新增文件、无其它 `plugin/` 或 `tests/` 改动）；三条 `verify.sh` 都以退出码 0 结束并输出「全部通过」（`70` 对未抬版本只允许提示，不允许失败）。

- [ ] **Step 5: 只提交 `异常处理.md`**

```bash
git -C "C:/Study/shared-skills/.claude/worktrees/stage-5" add -- "plugin/skills/test-case-design/references/异常处理.md"
git -C "C:/Study/shared-skills/.claude/worktrees/stage-5" commit --no-verify -m "docs(test-case-design): 同步异常处理第 6 步报错分流" -- "plugin/skills/test-case-design/references/异常处理.md"
git -C "C:/Study/shared-skills/.claude/worktrees/stage-5" show --stat --format=fuller HEAD
git -C "C:/Study/shared-skills/.claude/worktrees/stage-5" status --porcelain
```

  Expected: `git show --stat` 显示本次提交只有 `plugin/skills/test-case-design/references/异常处理.md` 一个文件，作者行无 AI 署名、`Co-Authored-By` 不存在；`git status --porcelain` 里不再有 `异常处理.md`，只剩 `plan.md` 修改与 `.scratch/` 既有未跟踪项。在任务报告中写明本次提交使用了 `--no-verify`，且 Step 4 的脚本自查与 `70`/`75`/`90` 三个模块已手动跑通。

---

### Task 2: 整份重写 `SKILL.md`

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/SKILL.md`
- Test: 无入库测试文件；用 Step 2 与 Step 5 的内联 Python 自查脚本（先红后绿）与 Step 5 的仓库校验命令

**Interfaces:**
- Consumes:
  - Task 1 已提交落盘的 `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/异常处理.md`（含 `## 第 6 步报错分流` 节；Task 2 只读它核对交叉引用，不改它）；
  - 设计 `stage-design-6-1.md` 全文：`1.1`/`1.2`（骨架与锚点）、`2.1`～`2.5`（非第 6 步各章）、`3.1`～`3.9`（第 6 步八小节）、`4.1`（第 7 步）、`5.2` 末尾（`--json-report` 说明唯一落点）、`6.3`（mermaid 源码、读法补充、处理入口 2 回走段）；
  - 本计划头部「执行前必读的定稿与位置」列出的全部定稿节（尤其 `文档模板.md` 各字段白名单与第九节 `DEC.step` 归属、`流程.md` 第 19/29 行、`review-criteria.md` 判据节名与编号、`check_docs.py` 实际命令行参数）。
- Produces: 重写后的 `SKILL.md`：frontmatter 第 1～4 行不变；14 个二级标题按 1.1 顺序；`第 6 步` 下 8 个三级小节、`写产出时的通用规矩` 下 3 个三级小节；含完整八步主流程与待办清单、第 0/1 步新口径、取号与 `numbering.json` 规则、目录名派生规则、`english_name` 同类内唯一、第 6 步全流程（临时目录与哈希算式、`rules.txt`、`ledger.md` 11 字段、`FIX_BASE` 与普通提交规则、全量 N+1、三份 `prompt` 模板、统一核实分拣与 `DEC` 规则、复审循环与 `prep-rereview` 降级全量、7 行循环表、文件清单表与「不放进本目录」清单、5 条完成判据与汇报/清理/恢复、mermaid 图与读法补充）、第 7 步终检、保留的三个术语/边界节与「手上已经有一组用例」入口、`参考文件怎么读`。

- [ ] **Step 1: 按头部清单读设计全文与定稿、现行 `SKILL.md` 保留段**

  用 Read 读取（长文件按节读，不要一次硬塞无关内容）：
  - `stage-design-6-1.md` 全文（它是唯一设计底稿，必须完整读完，尤其 `2.1`～`2.5`、`3.1`～`3.9`、`4.1`、`6.3` 的 mermaid 代码块原文与读法补充）；
  - 现行 `SKILL.md` 全文（拿 frontmatter 第 1～4 行、`## 必须照写的几个词` 下整张表、`## 六份里不许出现的东西` 里禁用具体环境名三行表与通用规则段、各保留句原话）；
  - Task 1 已改好的 `references/异常处理.md`（确认 `## 第 6 步报错分流` 标题字面）；
  - `文档模板.md` 第一节文件名表与 `二、唯一标识符与英文名` 节（英文名形制）、`五、测试规程规格说明（Test Procedure Specification.json）`（确认无目录名字段）、`六、测试数据需求（Test Data Requirements.json）`（`body` 逐字照抄边界）、`九、决策依据（Decision Basis.json）`（`DEC` 字段与 `step` 归属）；
  - `流程.md` 第一～五节（确认主流程表第 1～5 步指向的小节名与 100% 口径）、`覆盖率与完成准则.md` 四节、`技术选型与组合.md` 指定五节；
  - `review-criteria.md` 的 11 个二级标题行（`grep -n "^## " references/review-criteria.md`）与 `总则` 节七行标签、复审四段名（核对三份 `prompt` 模板里写的节名/编号字面一致）；
  - 若对某命令参数/退出码/stdout 固定串拿不准，Read/Grep `scripts/check_docs.py` 与 `scripts/tcd/` 对应实现核实（只读）。

- [ ] **Step 2: 写好 `SKILL.md` 自查脚本并在现行旧文件上跑出失败（红）**

  原样运行下面这段内联脚本（约 200 行断言，覆盖骨架、frontmatter 基线不变、锚点、禁用串、USAGE 参数契约、循环表 7 行、完成判据、台账字段、mermaid 结构）。它在现行旧 `SKILL.md` 上必须因 H2 骨架不符等非脚本错误原因失败：

```bash
python -X utf8 - <<'PY'
import re
import subprocess
import sys
from pathlib import Path

WT = Path("C:/Study/shared-skills/.claude/worktrees/stage-5")
REL = "plugin/skills/test-case-design/SKILL.md"
P = WT / REL
t = P.read_text(encoding="utf-8")
err_md = (WT / "plugin/skills/test-case-design/references/异常处理.md").read_text(encoding="utf-8")

def strip_fences(text):
    out = []
    fence = None
    for line in text.splitlines():
        s = line.lstrip()
        if fence is None:
            if s.startswith("```") or s.startswith("~~~"):
                ch = s[0]
                n = len(s) - len(s.lstrip(ch))
                fence = ch * n
                continue
            out.append(line)
        else:
            if s.startswith(fence) and set(s.strip()) <= {fence[0]}:
                fence = None
    return "\n".join(out)

# 1. 非 BMP / FE0F
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F], "SKILL.md 含非 BMP 或 FE0F"

# 2. frontmatter 与 HEAD 一字不动
old = subprocess.run(
    ["git", "-C", str(WT), "show", "HEAD:" + REL],
    capture_output=True, text=True, encoding="utf-8", check=True,
).stdout
assert t.splitlines()[:4] == old.splitlines()[:4], "frontmatter 前 4 行被改动"
assert t.splitlines()[0] == "---" and t.splitlines()[3] == "---", "frontmatter 边界不对"

# 3. 骨架（去代码围栏统计）
clean = strip_fences(t)
h2 = re.findall(r"^## (.+)$", clean, flags=re.M)
expected_h2 = [
    "这门技能做什么",
    "管到哪为止：设计出文档，落成与跑测一概不做",
    "撞见问题怎么办",
    "主流程",
    "第 0 步：定开工输入",
    "第 1 步：四个决定，各自要有依据",
    "第 6 步：自检与独立复查",
    "第 7 步：终检",
    "写产出时的通用规矩",
    "必须照写的几个词",
    "六份里不许出现的东西",
    "方法上的几处边界",
    "手上已经有一组用例、不是从零设计时",
    "参考文件怎么读",
]
assert h2 == expected_h2, f"H2 骨架不符: {h2}"
assert not re.search(r"^# ", clean, flags=re.M), "出现了 H1"

s6 = t.split("## 第 6 步：自检与独立复查", 1)[1].split("## 第 7 步：终检", 1)[0]
h3_6 = re.findall(r"^### (.+)$", strip_fences(s6), flags=re.M)
expected_h3_6 = [
    "进入前提与临时材料目录",
    "台账 ledger.md",
    "全量审核 N+1",
    "统一核实分拣",
    "复审循环与降级全量",
    "循环终止条件与次数上限",
    "临时材料目录文件清单",
    "完成判据、汇报、清理与恢复",
]
assert h3_6 == expected_h3_6, f"第 6 步 H3 不符: {h3_6}"

s_rule = t.split("## 写产出时的通用规矩", 1)[1].split("## 必须照写的几个词", 1)[0]
h3_rule = re.findall(r"^### (.+)$", strip_fences(s_rule), flags=re.M)
assert h3_rule == ["写条目前先取号", "用例目录名派生", "产出里要有的东西"], f"通用规矩 H3 不符: {h3_rule}"

# 4. 禁用串 0 命中（两份成品都查）
banned = [
    "review_prep", "scan-legacy", "prefilter", "diff.txt", "criteria-checker",
    "numbering-manager", "numbering.py", "numbering.project.json",
    "Test Model Specification.md", "Test Case Specification.md",
    "Test Procedure Specification.md", "Test Data Requirements.md",
    "Test Environment Requirements.md", "Decision Basis.md",
    "## 用户决策", "## 模型决策", "覆盖率自检", "结果段", "B0", "HEAD~1",
    "至多 1 次", "至多 2 次", "条件复检",
    "scripts/tcd", "tcd/", "vocab.py", "本设计", "stage-design", "stage-plan",
    "实施子阶段", "被测项目已有测试计划的照计划取",
    "完成准则优先从被测项目已有的测试计划里取", "重派一次仍失败",
    "闭环", "咬人", "留白",
]
for name, txt in [("SKILL.md", t), ("异常处理.md", err_md)]:
    for b in banned:
        assert b not in txt, f"{name} 命中禁用串: {b}"
assert "重派一次仍失败" not in t, "残留重派一次仍失败硬上限"

# 5. 必备短语、锚点与契约
must_have = [
    # 六个中文名与六个 JSON
    "测试模型规格说明", "测试用例规格说明", "测试规程规格说明",
    "测试数据需求", "测试环境需求", "决策依据",
    "Test Model Specification.json", "Test Case Specification.json",
    "Test Procedure Specification.json", "Test Data Requirements.json",
    "Test Environment Requirements.json", "Decision Basis.json",
    # 反向锚点与编号
    "目录不存在就建", "issue", "overview", "names", "numbering.json", "extra_series",
    "--count", "max(2", "len(str(M))",
    # 英文名
    "english_name", "^[a-z][a-z0-9_]*$", "同类内唯一",
    # 100% 与风险选档
    "不设低于 100%", "risk_level", "infeasible_reason",
    # 第 6 步命令、材料、台账、基线
    "check_docs.py", "--rules", "--legacy-keyword", "--base", "--json-report",
    "--mech-report", "--baseline-diff", "rules.txt", "warn.txt", "shared.md",
    "overall-brief.md", "table-a.md", "brief-", "report-",
    "report-overall.md", "findings.md", "fix-notes.md", "diff.json",
    "rereview-brief.md", "report-rereview.md", "ledger.md",
    "tcd-review-", "sha256", "normcase", "realpath",
    "FIX_BASE", "model_decisions", "user_decisions",
    # 命令与参数
    "prep-review", "reconcile", "aggregate-reports", "diff", "prep-rereview",
    "--out", "--basis", "--src", "--user-summary", "--brief", "--report",
    "--findings", "--fix-notes", "--head",
    # 子代理与模型参数
    "general-purpose", 'model: "sonnet"', "全量审核 N+1",
    # 分流固定串与规则
    "机械检查未退 0", "reroute_to_full: true", "命中原因：",
    "只重跑一次", "不自动重派", "子代理无效返回或环境错误",
    "已核对条目", "判据核对通过", "R.1-口径", "O.1",
    # 版本控制与临时目录纪律
    "git push", "--no-verify", "--amend", "git init",
    # 参考与分流交叉引用
    "第 6 步报错分流", "误报", "范围外观察", "未解决",
]
for m in must_have:
    assert m in t, f"缺少必备内容: {m}"

# 台账 11 字段关键词
s_ledger = s6.split("### 台账 ledger.md", 1)[1].split("### 全量审核 N+1", 1)[0]
for kw in ["当前阶段", "触发场景", "FIX_BASE", "当前提交号", "已派各组与报告路径",
           "reconcile", "aggregate-reports", "整体审查", "复审次数", "未解决项计数", "降级全量记录"]:
    assert kw in s_ledger, f"台账字段缺: {kw}"

# 循环表：7 行且每行写次数上限「不设」
s_loop = s6.split("### 循环终止条件与次数上限", 1)[1].split("### 临时材料目录文件清单", 1)[0]
trows = [l for l in s_loop.splitlines()
         if l.strip().startswith("|") and "---" not in l and "循环" != l.strip().strip("|").split("|")[0].strip()]
assert len(trows) == 7, f"循环表数据行应 7 行，实际 {len(trows)}"
for r in trows:
    assert "不设" in r, f"循环行未写不设: {r[:60]}"
for cname in ["机械检查修复循环", "全量组对账补齐循环", "复审/全量审核主循环", "复审对账补齐循环",
              "范围外观察顺手修循环", "设计步骤回走循环", "已有用例入口补缺循环"]:
    assert cname in s_loop, f"循环表缺行: {cname}"

# aggregate-reports 段分流规则一致性（对应 Review Focus 第 3、4 条）
s_full = s6.split("### 全量审核 N+1", 1)[1].split("### 统一核实分拣", 1)[0]
assert "aggregate-reports" in s_full and "只重跑一次" in s_full and "reconcile" in s_full, "aggregate-reports 段缺只重跑一次或 reconcile 核实"
assert "重跑至退 0" not in s_full and "重跑聚合直到" not in s_full, "aggregate-reports 被写成循环重跑聚合"
for sub in [s6, err_md]:
    assert "子代理无效返回或环境错误" in sub and "不自动重派" in sub, "两份成品未统一子代理无效返回叫法与不自动重派"

# 完成判据 5 条
s_done = s6.split("### 完成判据、汇报、清理与恢复", 1)[1]
s_done_clean = strip_fences(s_done)
assert s_done_clean.count("- [ ]") == 5, f"完成判据 checkbox 应 5 条，实际 {s_done_clean.count('- [ ]')}"

# mermaid 结构与关键节点
mblocks = re.findall(r"```mermaid\n(.*?)```", t, re.S)
assert len(mblocks) == 1, f"mermaid 块应 1 个，实际 {len(mblocks)}"
mb = mblocks[0]
assert "flowchart TD" in mb, "mermaid 不是 flowchart TD"
declared = set(re.findall(r"\b([A-Za-z0-9_]+)\s*(?=\[|\{)", mb))
used = set()
for line in mb.splitlines():
    line = line.strip()
    if not line or line.startswith("flowchart"):
        continue
    clean_line = re.sub(r"-->\|.*?\|", "-->", line)
    for part in clean_line.split("-->"):
        m_end = re.search(r"([A-Za-z0-9_]+)\s*$", part.strip())
        m_start = re.match(r"^([A-Za-z0-9_]+)", part.strip())
        if m_end:
            used.add(m_end.group(1))
        if m_start:
            used.add(m_start.group(1))
assert not (used - declared), f"mermaid 存在未声明节点: {sorted(used - declared)}"
for nid in ["s0", "s1", "f1", "c1", "c2", "s2", "s4", "s4r", "s5", "r5", "s5b",
            "s6", "s7", "s8", "s9", "s10", "s11", "s12", "s12b", "s13", "s14", "s15", "stop1"]:
    assert nid in declared, f"mermaid 缺节点: {nid}"
for line in mb.splitlines():
    assert line.count('"') % 2 == 0, f"mermaid 引号不成对: {line}"

# 参考文件引用存在性：反引号内 references/*.md 引用都真实存在（含 * 的目录通配写法跳过）
for ref in set(re.findall(r"`(references/[^`\s]+\.md)`", t)):
    if "*" in ref:
        continue
    assert (WT / "plugin/skills/test-case-design" / ref).is_file(), f"引用的参考文件不存在: {ref}"

# check_docs.py 参数契约：命令片段里出现的 flag 必须都在真实 USAGE 里
proc = subprocess.run(
    [sys.executable, str(WT / "plugin/skills/test-case-design/scripts/check_docs.py")],
    capture_output=True, text=True, encoding="utf-8",
)
assert proc.returncode == 2, f"无参 check_docs.py 应退 2，实际 {proc.returncode}"
allowed = set(re.findall(r"--[a-z][a-z0-9-]*", proc.stdout))
frags = re.findall(r"`([^`\n]*check_docs\.py[^`\n]*)`", t)
for block in re.findall(r"```(?:bash|sh|shell)\n(.*?)```", t, re.S):
    for line in block.splitlines():
        if "check_docs.py" in line or line.strip().startswith("--"):
            frags.append(line)
used_flags = set()
for f in frags:
    used_flags.update(re.findall(r"--[a-z][a-z0-9-]*", f))
assert not (used_flags - allowed), f"编造或写错 check_docs.py 参数: {sorted(used_flags - allowed)}"

# 异常处理.md 未被 Task 2 改坏
assert "## 第 6 步报错分流" in err_md

print("PASS SKILL.md 全部自查通过")
PY
```

  Expected: 退出码非 0，报 `AssertionError: H2 骨架不符: [...]`（旧文件只有 11 个左右的旧 H2）。

- [ ] **Step 3: 用 Write 整份重写 `SKILL.md`**

  先想好全文骨架再一次用 Write 写全 `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/SKILL.md`（不要在文件里留「待补」「见后文补充」「本节由……写入」之类过程话）。各章与设计对应关系严格如下，设计里写明「保留」的段落从现行 `SKILL.md` 取原文（只按设计改「六份文档→六个 JSON」等指定处），设计写明引号内成品原文的句子照抄引号内文字（不带设计括号说明）：

  1. **frontmatter（第 1～4 行）**：从现行文件原样照抄前 4 行（第 1 行 `---`、第 4 行 `---`），不加 H1。
  2. **`## 这门技能做什么`**：按设计 `2.1` 写——保留首句做法说明；六行表左列六个中文名、右列六个 `.json` 文件名；六个 JSON 是测评方案唯一本体、不产六份 `.md`、脚本不生成 Markdown 视图、不做存量旧 `.md` 原地迁移；保留原句「目录由用户或调用本技能时给出；没给就先问，不猜默认路径；目录不存在就建」；命名与语言（文件名英文、键名 `snake_case`、文本值中文、枚举裸值按 `文档模板.md`、提到六份文件用上表左列中文名）；GB/T 38634 说明句保留；末尾范围外提示按设计写（不做旧六份 Markdown 测评方案迁移、不写转换脚本、不在旧 `.md` 上原地补改，已有用例走 `手上已经有一组用例、不是从零设计时`）。
  3. **`## 管到哪为止：设计出文档，落成与跑测一概不做`** 与 **`## 撞见问题怎么办`**：按设计 `2.1` 对应两条写（`data_items[].body` 逐字照抄与不做落成边界；保留现行撞见问题原则，`异常处理.md` 的 `第 6 步报错分流` 节按名引用、出错才查不作每步开头检查清单）。
  4. **`## 主流程`**：按设计 `2.2` 原样写全：主流程表四列表头为 `| 步 | 做什么 | 读哪份文件 | 写进产出 |`，八行数据行内容逐行采用设计 `2.2` 表第 0～7 行（整理为标准 Markdown 表格行，「做什么」列以八步名称原文开头），不改列数、不合并单元格；表后四段按设计 `2.2`「表后段落」的 4 条 bullet 写全（指向 `异常处理.md` 并注明第 6 步看 `第 6 步报错分流` 节；完成标准与中途压缩续做；八步待办清单名称依次为 `第 0 步：定开工输入`、`第 1 步：定技术方案`、`第 2 步：TD1 建测试模型`、`第 3 步：TD2 定测试覆盖项`、`第 4 步：TD3 导出测试用例`、`第 5 步：TD4 编测试规程`、`第 6 步：自检与独立复查`、`第 7 步：终检` 及回走标正在做规则；`DEC` 记录段含 `user_decisions`/`model_decisions` 规则、6 键与 `step` 正则 `^第 [0-6] 步$` 及生产端归属、`alternatives` 与 `8.2` 要求）。
  5. **`## 第 0 步：定开工输入`** 与 **`## 第 1 步：四个决定，各自要有依据`**：按设计 `2.3` 全部条目写全——第 0 步删旧强制复制编号配置文件段、测试完成准则 100% 新句、源码路径记 `--src`、纯文本依据落 `<临时材料目录>/basis-<序号>.txt` 规则、测试运行环境默认本机记 `model_decisions`（`step` 为 `第 0 步`、`source` 为 `技能定的`）与第 5 步 `environment_items` 前两条、`strategy.note` 与覆盖率脚本算、风险信息问法与 `risk_level` 字段白名单、「只问缺的开工输入」段；第 1 步四个决定表「做到什么程度」行按 100% 口径写、选档与 `risk_level` 相符及 `infeasible_reason` 真实性说明、`DEC` 记录规则等 `2.3` 列出的全部点。
  6. **`## 第 6 步：自检与独立复查`**：开头先写设计 `3.` 开头三句定位（照抄第 1～3 句正文，不带第 3 句末尾的设计括号注）；随后**原样嵌入设计 `6.3` 的 mermaid `flowchart TD` 代码块**（` ```mermaid ` 围栏，源码逐行照抄 `6.3`）与 `6.3` 的读法补充段（把读法补充写成给执行者看的自然段，去掉「图上 `s6 --> s7` 边仅在该报告有效写出时走通」这类只对设计审查者说的解释括号可保留语义改写为「`s6 --> s7` 在 `report-overall.md` 有效写出时执行，否则到 `stop1`」）。然后按顺序写 8 个三级小节：
     - `### 进入前提与临时材料目录`：按设计 `3.1` 写全（git 前提检查与非 git 停止不 `git init`、临时目录哈希算式与 `--out` 位置限制、`rules.txt` 先用 `check_docs.py --rules` 落盘、`--basis`/`--src`/`--user-summary` 参数规则、`--mech-report` 统一不传、机械检查到零错含 `--base` 查 `model_decisions` 只增不改与 `--legacy-keyword` 保持同一批词与退 0/1/2 分流、`--json-report` 说明按 `5.2` 末尾只写在这里一次；末尾接 `### 台账 ledger.md` 之前的普通提交与 `FIX_BASE` 共用规则按设计 `3.3` 指定的位置——设计 `3.3` 定的是放 `### 全量审核 N+1` 开头「基线与普通提交规则」段，照 `3.3` 落位）。
     - `### 台账 ledger.md`：按 `3.2` 写 11 个字段与 `当前阶段` 五值、`触发场景` 三主分类词与更新时机（先写盘再派单）。
     - `### 全量审核 N+1`：按 `3.3` + `3.4` 第 1～11 步写全（基线 `FIX_BASE` 初值与普通提交规则、`prep-review` 完整命令与参数、备料产物与组 8 `--baseline-diff` 三情形、`--src` 与组 4 源码索引、正式派 8 组前清旧 `report-1..8.md`/`report-overall.md`/`table-a.md` 但保留规定文件、定/滚 `FIX_BASE` 与台账落盘、并行派 8 个 `general-purpose` `model: "sonnet"` 子代理与组 1～8 同一 `prompt` 模板原文、`reconcile --out` 三分支与未过组整组重派、`aggregate-reports` 及首次退 2 先跑 `reconcile` 且只重跑一次聚合、整体审查 `prompt` 模板与 `report-overall.md` 判定规则、进统一核实分拣）。
     - `### 统一核实分拣`：按 `3.5` 写全（先读全部原始报告与 `table-a.md` 含未结构化附注再逐条判属实/误报；属实改 JSON 与 `DEC` 规则、`DEC.step` 生产端规则、废弃 `TC` 同步清 `coverage_map`/`ordered_tc_refs` 并记 `DEC`、误报不记 `DEC` 写未采纳理由且仍进 `findings.md`、`model_decisions` 只增不改用 `订正 DEC-<n>：`/`撤销 DEC-<n>：`、0 不符合项直接进完成判据不派复审）。
     - `### 复审循环与降级全量`：按 `3.6` 步骤 A～F 与复审第 3～4 步写全（回走待办标正在做、机械零错、普通提交、写 `findings.md` 七行块与 `fix-notes.md`、删旧 `rereview-brief.md` 后跑 `prep-rereview` 完整命令——`--findings` 与 `--fix-notes` 按设计 `3.6` 说明不传、走默认 `<out>/findings.md` 与 `<out>/fix-notes.md`，把这条「不传」规则写进正文说明；退 3 降级全量命中原因抄台账、`diff.json` 保留、转全量 N+1 不脱离循环不重复累加复审计数；退 0 删旧 `report-rereview.md`、复审次数加 1、正式派出时滚动 `FIX_BASE`、派 1 个复审子代理 `prompt` 模板原文与复审期间不改 JSON；单对 `reconcile` 带 `--out` 的三分支与补派不滚动基线不加次数规则；主控制读前两段判干净与 `范围外观察` 两类处理）。
     - `### 循环终止条件与次数上限`：放设计 `3.7` 的 7 行汇总表（每行「循环 / 每轮做什么 / 终止条件 / 次数上限」四列，7 行循环名与 `3.7` 完全一致）与表后那句正面话（所有循环不设次数上限、外部中断只有硬错误停下报告或用户拍板后继续）。
     - `### 临时材料目录文件清单`：放设计 `3.8` 的文件表（文件名列全设计 `3.8` 列出的文件，含 `user-summary.md` 按需项）与「不放进本目录」清单（`mech-report.txt`/`mech-report.json`、`names` 输出、原始 diff 文本的安置规则）。
     - `### 完成判据、汇报、清理与恢复`：按 `3.9` 写四块——5 条完成判据写成 5 行 `- [ ] ` 开头列表（第 ② 条直接用需求原文「全量审核（含降级触发的全量重审）8 组全部过 `reconcile` 且整体审查已完成并统一分拣处理」，第 ①～⑤ 条括号细节按设计但去掉解释性过程话，本节只出现这 5 个 `- [ ]`）；汇报内容；清理时机（进第 7 步前与因错误停下汇报前都整目录删临时材料目录）；恢复规则（先重算路径读 `ledger.md`、跑 `git status` 与机械检查核对、`FIX_BASE` 或提交号不存在/必需文件丢失删目录停下、按台账续做不重派已确认通过组、复审恢复 `FIX_BASE` 不滚动、迟到重复回调忽略）。
  7. **`## 第 7 步：终检`**：按设计 `4.1` 写全六条 bullet（六个固定 `.json` 核对与不产 `.md` 表述、机械终检沿用零错或重跑与实质语义改动回第 6 步、`--rules` 提醒与不用读源码、`DEC` 连号与 `model_decisions` 基线检查说明及第 7 步重跑沿用第 6 步最后一次完整参数含 `--base`、临时目录已删与「手上已经有一组用例」入口同走本节）。
  8. **`## 写产出时的通用规矩`**：按设计 `2.4` 写三个三级小节 `### 写条目前先取号`（`issue`/`overview` 命令、`--count` 规则、水位 `max(A,B)+1` 与 `DEC` 特殊水位、内建七前缀 `TM-`/`TCOV-`/`TC-`/`TP-`/`DATA-`/`ENV-`/`DEC-` 与不用 `TD`/`TE`、不跳号/空号不回收/生存期不改号、`numbering.json` 可选只放 `extra_series` 的 schema 与示例 `{"extra_series": ["REQ-"]}` 与额外前缀取号水位）、`### 用例目录名派生`（12 键无目录名字段、`names` 不传 `--out` 直接读 stdout JSON 数组、`tp_ref`/`executor`/`dir_name` 结构、`脚本` 为 `[]`、`tp<规程号段>-<位次段>-TC-<用例号>-<english_name>` 与 `W = max(2, len(str(M)))` 补零及位次从 1 规则）、`### 产出里要有的东西`（字段白名单、空数组 `[]`/`common_preconditions` 为 `""`、不写技能节号/出处/`GB/T`/`TD1` 等泄露词、`english_name` 六类必填形制与同类内唯一及 `DEC`/映射表不写）。
  9. **`## 必须照写的几个词`**：现行该节标题下表格原样保留。
  10. **`## 六份里不许出现的东西`**：按设计 `2.5` 该节全部 bullet 写（通用规则段改「六个 JSON」指代、保留 `WSL2`/`Docker`/`本机 Windows` 三行禁用环境名表、检查范围改除 `Decision Basis.json` 外五个 JSON 且 `err`、`LEAKED` 与禁用错词不豁免 `Decision Basis.json` 的口径、`--legacy-keyword` 完整规则与 `err` 计退 1、编号由 `check_docs.py` 自管检查的正面句）。
  11. **`## 方法上的几处边界`**：按设计 `2.5` 三条写（第一条保留、第二条按给定引号内 100% 新句、第三条保留并引用 `references/技术选型与组合.md` 的 `六、什么情况下该换别的技术` 节）。
  12. **`## 手上已经有一组用例、不是从零设计时`**：按设计 `2.5` 该节 6 个 bullet 写全（单独待办清单不套八步、三样开工输入 100% 口径、补模型/覆盖项/用例先 `issue` 取号并同步 `coverage_map` 与 `ordered_tc_refs`、落点与不改号边界、修改要求与第 6 步一律全量审核 N+1、旧六份 `.md` 不做原地迁移需重新设计并经用户确认）。
  13. **`## 参考文件怎么读`**：按设计 `2.5` 末条写（按节读与四处常用节指引、`文档示例.md` 六节 JSON 对照、七门技术文件目录说明、末段用给定引号内 `check_docs.py` 正面句、`python`/`python3` 说明保留）。
  14. **三份 `prompt` 模板写法注意**：组 1～8 模板（设计 `3.4` 第 6 步代码块）、整体审查模板（`3.4` 第 10 步代码块）、复审模板（`3.6` 第 3 步代码块）各自放在 ` ```text ` 围栏代码块里照设计原文写全，模板内引用的判据节名与 `review-criteria.md` 实际标题一致（围栏代码块内的行不会计入 H2/H3 标题断言）。

- [ ] **Step 4: 对照 Global Constraints 通读自检一遍成品**

  自己通读刚写的 `SKILL.md` 一遍，专查：
  - 有没有把设计里的括号说明（如「（本句即写进 `SKILL.md` 的成品原文……）」「（本括号说明不抄进成品……）」「判据 10」「本设计」）抄进成品；
  - `异常处理.md` 侧指向的「照 `SKILL.md` 开头那句建目录」与「手上已经有一组用例、不是从零设计时」都还在；`文档模板.md` 指回的「六份里不许出现的东西」、`numbering.json` 写法、`names` 目录名格式与六个中文名都在；
  - 有没有单独用「方案」指代测评方案（逐个 grep 「方案」，确认每处都是「测评方案」「技术方案」「方案」作普通词组非指代测评方案）；
  - `reconcile` 单对处写了 `--out`，`prep-rereview` 命令行写了 `--base` 与 `--basis` 与 `--out`；
  - 表后循环、派单模板、复审四段判读、`DEC.step` 规则、`--json-report` 只出现一次完整说明。

- [ ] **Step 5: 重跑自查脚本确认通过（绿），跑仓库校验与 `--rules`**

  1. 原样重跑 Step 2 的同一段 `python -X utf8 - <<'PY' ... PY` 脚本。
     Expected: 退出码 0，最后一行输出 `PASS SKILL.md 全部自查通过`。
  2. 跑仓库校验与机械规则输出：

     Run:
```bash
   git -C "C:/Study/shared-skills/.claude/worktrees/stage-5" status --porcelain -- plugin/ tests/ checks/
   python "C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/check_docs.py" --rules > /dev/null && echo "RULES_OK"
   bash "C:/Study/shared-skills/.claude/worktrees/stage-5/checks/verify.sh" 70-version
   bash "C:/Study/shared-skills/.claude/worktrees/stage-5/checks/verify.sh" 75-include
   bash "C:/Study/shared-skills/.claude/worktrees/stage-5/checks/verify.sh" 90-test-case-design
```
     Expected: `git status` 在 `plugin/ tests/ checks/` 范围内只显示 ` M plugin/skills/test-case-design/SKILL.md`（`异常处理.md` 在 Task 1 已提交，此处应干净；无 `plugin/` 新增文件）；打印 `RULES_OK`；三条 `verify.sh` 均退出码 0 并输出「全部通过」。

- [ ] **Step 6: 只提交 `SKILL.md`**

```bash
git -C "C:/Study/shared-skills/.claude/worktrees/stage-5" add -- "plugin/skills/test-case-design/SKILL.md"
git -C "C:/Study/shared-skills/.claude/worktrees/stage-5" commit --no-verify -m "docs(test-case-design): 重写 SKILL.md 为六个 JSON 与 N+1/复审流程" -- "plugin/skills/test-case-design/SKILL.md"
git -C "C:/Study/shared-skills/.claude/worktrees/stage-5" show --stat --format=fuller HEAD
git -C "C:/Study/shared-skills/.claude/worktrees/stage-5" status --porcelain
```

  Expected: `git show --stat` 显示本次提交只有 `plugin/skills/test-case-design/SKILL.md` 一个文件，无 AI 署名/`Co-Authored-By`；`git status --porcelain` 中 `plugin/` 与 `tests/` 下全部干净（只剩 `plan.md` 修改与 `.scratch/` 下未跟踪设计/计划等既有项）。任务报告中注明本次提交使用了 `--no-verify`，并附上 Step 5 自查脚本与三个 `verify.sh` 模块的真实通过结果。
