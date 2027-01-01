# 实施子阶段 6-1 设计：技能主流程改写与异常处理同步

本设计开头精确引用它依赖的定稿：

- `.scratch/test-case-design-json-sources/requirements.md` 的 `Status` 节、`范围内` 节（`产出本体` 前两行、`编号自管` 各行、`机械检查脚本` 各行、`机械检查范围` 各行、`覆盖率 100%`、`审核模式`、`全量审核 N+1` 四行、`语义判据`、`备料`、`复审` 四行、`复审循环`、`复审报告` 两行、`审核运行材料` 五行、`模型参数`、`待办清单与终检` 五行）、`范围外` 节、`触发条件` 节、`核心流程` 节、`输入与取值范围` 节、`改动项与改动边界` 节（`plugin/skills/test-case-design/SKILL.md` 行、`references/异常处理.md` 行、`测评` 行、`skill-judge` 行）、`正常结果` 节、`异常结果` 节、`怎么算做完` 节（`产出六个 JSON`、`机械检查脚本`、`流程与台账` 三行）；
- `.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节（含该节下「本需求不涉及非功能约束」正文与四行维度表，`Status: ready`）；
- `.scratch/test-case-design-json-sources/architecture-design.md` 的 `系统边界` 节、`外部强加的约束` 节、`模块清单与职责` 节（`技能主流程`、`参考文档`、`语义判据文件`、`脚本入口` 各行）、`依赖方向` 节（`技能主流程` 行）、`非功能约束的架构应对` 节、`技术选型与部署形态` 节、`架构原则与跨阶段约束` 节；
- `.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）；
- `.scratch/test-case-design-json-sources/plan.md` 的 `阶段 6：开发（技能主流程改写与发布收尾）` 节与 `实施子阶段 6-1：技能主流程改写与异常处理同步` 节；
- `plugin/skills/test-case-design/references/文档模板.md` 的 `一、通用信息` 节、`二、唯一标识符与英文名` 节、`三、测试模型规格说明（Test Model Specification.json）` 节、`四、测试用例规格说明（Test Case Specification.json）` 节、`五、测试规程规格说明（Test Procedure Specification.json）` 节、`六、测试数据需求（Test Data Requirements.json）` 节、`七、测试环境需求（Test Environment Requirements.json）` 节、`八、对应表与追溯` 节、`九、决策依据（Decision Basis.json）` 节；
- `plugin/skills/test-case-design/references/流程.md` 的 `一、本过程的输入与产出` 节、`二、建测试模型（TD1）` 节、`三、识别测试覆盖项（TD2）` 节、`四、导出测试用例（TD3）` 节、`五、创建测试规程（TD4）` 节；
- `plugin/skills/test-case-design/references/覆盖率与完成准则.md` 的 `一、通则` 节、`二、分母速查` 节、`三、各技术的覆盖率要求` 节、`四、覆盖率的计算、判定与写入` 节；
- `plugin/skills/test-case-design/references/技术选型与组合.md` 的 `一、选哪几门技术` 节、`二、怎么组合` 节、`三、各建什么模型` 节、`四、做到什么程度` 节、`六、什么情况下该换别的技术` 节；
- `plugin/skills/test-case-design/references/review-criteria.md` 的 `总则` 节、`判据组 1：预期结果可判与判对地方` 节、`判据组 2：动作与夹具必要性` 节、`判据组 3：输入写法与指代` 节、`判据组 4：依据核对` 节、`判据组 5：模型忠实依据、不可行与风险选档相符` 节、`判据组 6：覆盖有效性` 节、`判据组 7：规程、执行器、层次、数据与环境合理性` 节、`判据组 8：DEC 自洽` 节、`整体审查判据` 节、`复审判据与报告格式` 节（含 `2.1`/`2.2` 内嵌保留豁免规则、`4.3`、`5.2`、`5.4`、`7.3-b`、`8.1`、`8.2`）；
- 阶段 5 已定稿脚本（核对命令行、参数必填性、退出码、固定文件名与 brief 内嵌说明）：`plugin/skills/test-case-design/scripts/check_docs.py`、`plugin/skills/test-case-design/scripts/tcd/prepare.py`、`plugin/skills/test-case-design/scripts/tcd/review.py`、`plugin/skills/test-case-design/scripts/tcd/rereview.py`、`plugin/skills/test-case-design/scripts/tcd/numbering.py`、`plugin/skills/test-case-design/scripts/tcd/loader.py`、`plugin/skills/test-case-design/scripts/tcd/vocab.py`；
- 现行待改文件：`plugin/skills/test-case-design/SKILL.md` 全文、`plugin/skills/test-case-design/references/异常处理.md` 全文。

## Intent and the why

`plugin/skills/test-case-design/SKILL.md` 的 frontmatter 已是新口径，但正文仍是旧体系：产出六份 Markdown、强制复制 `numbering.json` 并调 `numbering-manager` 的 `numbering.py`、第 6 步调已删除的 `scripts/review_prep.py`（`scan-legacy`/`diff`/`prefilter`）生成 `diff.txt`/`prefilter.txt`、派 1 个 `criteria-checker` 复查并让它重算覆盖率回写「覆盖率自检」表、靠 `B0`/`HEAD~1` 判基线并设「重跑至多 2 次 / 复检至多 1 次 / 覆盖率重算至多 1 次」硬上限。按现行 `SKILL.md` 跑第 6 步会直接失败。

`plugin/skills/test-case-design/references/异常处理.md` 只有 6 条通用原则，没有第 6 步新流程（退出码 0/1/2/3、`reconcile` 对账未过、降级全量、提交失败、非 git 前提、台账对账、无效返回与环境错误）的分流。

本实施子阶段把这两份文件改成阶段 3～5 定稿体系的主控制操作说明：主模型读完 `SKILL.md` 能按八步在产出目录写出六个 JSON，并在第 6 步只靠 `scripts/check_docs.py` 与 `Agent` 工具走完「机械零错 → 全量审核 N+1 → 统一核实分拣 → 复审循环（含降级全量）→ 干净收尾 → 第 7 步终检」。判据语义与脚本实现均已冻结，本设计不改判据、不改脚本命令行、不新增子命令，只把主控制侧的顺序、命令参数、退出码分支、台账字段、提交与基线规则、清理恢复规则定死。

## Goals, Non-Goals, Anti-Goals

### 设计范围（判据 1）

- 模块：`architecture-design.md` 的 `模块清单与职责` 节 `技能主流程` 行（对外暴露面为 `SKILL.md` 主流程提示词：八步步骤、子命令调用与审核运行规则）与 `参考文档` 行中的 `异常处理.md`（报错处理说明）。本次只改这两份 Markdown 文件。
- 高层设计不适用：`.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节写明「本层不适用」且 `Status: frozen`。本份不写场景步骤编号，不新建、不修改高层子文档。前置状态：`requirements.md` 的 `Status` 为 `ready`，`nonfunctional-requirements.md` 的 `Status` 为 `ready`（整份不适用），`architecture-design.md` 的 `Status` 为 `frozen`。
- 处理范围：`.scratch/test-case-design-json-sources/plan.md` 的 `实施子阶段 6-1：技能主流程改写与异常处理同步` 节；对应 `requirements.md` 的 `改动项与改动边界` 节 `plugin/skills/test-case-design/SKILL.md` 行与 `references/异常处理.md` 行，以及 `requirements.md` `范围内` 节、`触发条件` 节、`核心流程` 节、`输入与取值范围` 节、`正常结果` 节、`异常结果` 节、`怎么算做完` 节中的对应条目。版本号与 `README.md` 归 6-2，不在本实施子阶段。
- 输入：用户给的测试对象或需求、纯文本或路径形式的测试依据、风险信息、产出目录（未给先问）、可选测试项源码路径、可选用户裁决摘要、上一轮审核报告（复审时）；以及定稿的 `文档模板.md` 字段 schema、`review-criteria.md` 判据、`check_docs.py` 命令行契约与本地 git 状态。
- 输出：改写后的 `plugin/skills/test-case-design/SKILL.md`（frontmatter 不变，UTF-8 Markdown，无 BOM，换行 LF）与同步后的 `plugin/skills/test-case-design/references/异常处理.md`。两份文件都是给主模型读的提示词/参考文档，不新增可执行代码接口。

### Goals

1. 产出定义改为六个固定文件名 `.json`（中文名沿用 `文档模板.md` 开头表左列：测试模型规格说明、测试用例规格说明、测试规程规格说明、测试数据需求、测试环境需求、决策依据），写明六个 JSON 是唯一本体、不产六份 `.md`、不由脚本生成 Markdown 视图、不做存量旧 `.md` 测评方案文档迁移。
2. 编号自管收进 `check_docs.py`：写 `issue`/`overview`/`names` 命令、参数、输出与水位/目录名规则，完整覆盖 `文档模板.md` 指回 `SKILL.md` 的两处说明（`numbering.json` 写法、`names` 目录名格式与位次规则）；可选 `numbering.json` 只声明 `extra_series`，不强制复制（成品只写这条正面规则，不提其它旧编号配置文件名）。
3. `english_name` 写齐：六类对象条目（`TM`/`TCOV`/`TC`/`TP`/`DATA`/`ENV`）必填、`DEC` 与两张对应表（`model_trace`/`coverage_map`）不给；匹配 `^[a-z][a-z0-9_]*$`、不带编号、照 `goal`/`description` 取、**同类内唯一**（与 `check_docs.py --rules` 的 B7 和 `requirements.md` `机械检查范围` 基础项一致）。
4. 保留八步骨架名称（第 0 步定开工输入、第 1 步定技术方案、第 2 步 TD1 建测试模型、第 3 步 TD2 定测试覆盖项、第 4 步 TD3 导出测试用例、第 5 步 TD4 编测试规程、第 6 步自检与独立复查、第 7 步终检）与「手上已经有一组用例、不是从零设计时」入口（单独待办清单、不套八步、产出写六个 JSON、审核走全量审核）；保留技能既有边界与适用说明；保留被 `文档模板.md` 精确引用的节标题「六份里不许出现的东西」与被 `异常处理.md` 引用的节标题「手上已经有一组用例、不是从零设计时」。
5. 第 6 步写全：非 git 前提停止、临时材料目录定位与 `rules.txt` 前置、默认机械检查与 `--legacy-keyword`、台账 `ledger.md` 全部字段与更新时机、`FIX_BASE` 定义与滚动时机、全量审核 N+1（`prep-review` → 并行 8 组 `model: "sonnet"` → `reconcile` → `aggregate-reports` → 整体审查 → 统一核实分拣）、复审循环（机械零错与普通提交 → `findings.md`/`fix-notes.md` → `prep-rereview` → 退 3 降级全量或退 0 派 1 个复审子代理 → 复审 `reconcile` 与四段报告判读 → 范围外观察处理）、不设循环次数上限、不设 Minor 分级、误报未采纳交复审复核、`model_decisions` 只增不改用订正/撤销、第 6 步 5 条完成判据与第 7 步衔接。
6. 所有语义审核子代理统一 `Agent` 工具 `subagent_type: "general-purpose"`、`model: "sonnet"`，不另加例外；材料走文件、每个任务新派；给出与脚本 brief 内嵌说明一致的判据组、整体审查、复审三份派单 `prompt` 模板。
7. `references/异常处理.md` 保留通用原则并新增 `## 第 6 步报错分流` 节，把第 6 步报错按「现象与退出码 → 怎么处理 → 临时目录处理与去向」写清，与 `SKILL.md` 第 6 步口径一致。

### Non-Goals

- 不改阶段 3～5 已定稿文件：`文档模板.md`（其英文名节只写「自检只管形制」，与 B7 唯一性检查的差异按 `plan.md`「不改阶段 3～5 已定稿文件」约束在本阶段 `SKILL.md` 写全唯一性要求来解决，不回改模板）、`文档示例.md`、`流程.md`、`覆盖率与完成准则.md`、`技术选型与组合.md`、`技术/*.md`、`review-criteria.md`、`scripts/check_docs.py` 与 `scripts/tcd/`、`numbering.json`、测试文件。
- 不改 `README.md`、两处版本号文件（归 6-2）；不改 `plugin/agents/criteria-checker.md`（保留给 `coding-workflow` 用，本技能第 6 步不调用它）、`numbering-manager` 技能、`coding-workflow` 的「六份」措辞、仓库外 `skill-upper`、`GLOSSARY.md`（已在此前阶段处理，不在本实施子阶段范围）。
- 不改 `requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md`、`plan.md`；不写迁移脚本、不生成 Markdown 视图、不做测评设计与跑测。

### Anti-Goals

- 指令性残留旧流程：调用已删除的 `scripts/review_prep.py`（`scan-legacy`/`diff`/`prefilter`）、生成或依赖 `diff.txt`/`prefilter.txt`、把 `.md` 当产出名（如 `Test Model Specification.md`、`Decision Basis.md`）、运行 `../numbering-manager/scripts/numbering.py` 或传 `--config`、使用 `numbering.project.json`、用 `criteria-checker` 做本技能第 6 步语义复查、要求子代理重算覆盖率并写五段结果段回写「覆盖率自检」表、用 `B0`/`HEAD~1` 作审核基线、写「重跑至多 2 次 / 条件复检至多 1 次 / 覆盖率重算或数值复核至多 1 次」这类次数硬上限。
- 让语义子代理查机械项、重算 `T`/`N`/`C`、改六个 JSON、改 git 状态、建临时文件或派下级子代理；主控制汇总复述各组发现充当整体审查报告；要求整体审查写 `## 已核对条目` 或对它跑 `reconcile`。
- `reconcile` 未过就派下一环节或当通过；复审只看 `reconcile` 退 0 就判干净（不读 `## 上轮不符合项复核` 与 `## 新引入问题与波及核对不符合项`）；把 `## 范围外观察` 算作未解决项或单独触发修复轮；把误报未采纳条目排除在复审清单外；为了「干净」改旧 `model_decisions` 或在 `DEC` 里塞误报说明。
- 在 `prep-rereview` 退 3 时拿旧 `rereview-brief.md` 去派复审；在复审材料准备阶段提前滚动 `FIX_BASE`；非 git 仓库执行 `git init` 或降级继续第 6 步；对产出目录提交使用 `--amend`、`git push`、空提交、`--no-verify` 或 `git reset`/`git checkout` 丢弃改动；往产出目录写 `.md`、审核 brief 或报告。
- 正文、代码块、表格或注释出现码点大于 U+FFFF 的字符、U+FE0F 或 emoji；无解释地堆模式名（判据 14）；越界改字段 schema、判据语义或脚本命令行（判据 15）。

## Constraints

### 上层约束的承接（判据 2）

| 上层约束（精确位置） | 本设计的做法 |
|:---|:---|
| `architecture-design.md` 的 `模块清单与职责` 节 `技能主流程` 行：暴露面为八步步骤、子命令调用与审核运行规则 | `SKILL.md` 保留八步骨架名称，写明全部用到的 `check_docs.py` 子命令、参数与退出码分流，不新增脚本命令 |
| `architecture-design.md` 的 `模块清单与职责` 节 `脚本入口` 行与 `依赖方向` 节 `技能主流程` 行：技能主流程只依赖参考文档、语义判据文件、脚本入口 | 主流程只通过命令行 `check_docs.py` 调脚本（临时目录路径也按与其同一算法的纯标准库命令算出，不 import 内部模块），不让主流程改 `scripts/tcd/` 或绕过入口；判据由 `prep-review`/`prep-rereview` 从 `review-criteria.md` 整节抽取（复审由 brief 指路径让子代理读指定节），主控制不手抄判据进 prompt |
| `architecture-design.md` 的 `架构原则与跨阶段约束` 节：子命令只读六个 JSON、材料只写 `--out`；六文件名固定、`DATA.body` 唯一逐字照抄源；退出码 0/1/2/3 | 临时材料目录在系统临时目录下，`--out` 不传产出目录内路径，`names` 直接读 stdout 不传 `--out`，`diff`/`prep-review`/`prep-rereview`/`reconcile`/`aggregate-reports` 输出文件都放临时材料目录；`DATA.body` 口径引用 `文档模板.md` 第六节；按 0/1/2/3 分流 |
| `architecture-design.md` 的 `外部强加的约束` 节：`plugin/` 整目录分发不放测试材料、Python 3 与本地 git、非 git 第 6 步停止、无 U+FFFF 以上字符与 U+FE0F | 只改 `SKILL.md` 与 `references/异常处理.md`；第 6 步先跑 `git -C <产出目录> rev-parse --is-inside-work-tree`；写完两份文件用 grep 扫非 BMP 与 U+FE0F |
| `requirements.md` 的 `触发条件` 节与 `核心流程` 节：非复审语义审核走全量；机械退 1 修机械、退 2 或非 git 停下报告 | `SKILL.md` 在入口说明、`手上已经有一组用例` 节与第 6 步写明全量/复审触发条件；默认机械检查退 1 修到退 0（不设次数上限），退 2 与非 git 停下报告（删临时目录） |
| `requirements.md` 的 `模型参数` 行：`model: "sonnet"` 不另加例外 | 全文只写 `subagent_type: "general-purpose"`、`model: "sonnet"` 统一规则，不写任何换模型例外 |
| `requirements.md` 的 `复审循环` 行：不设次数上限、不设 Minor 分级 | 删除旧次数上限；判据 10 的「次数上限」项显式写「不设」并写清终止条件与外部不可修复故障的上报出口 |

### 非功能约束的详细层应对（判据 13）

无适用约束。依据：`nonfunctional-requirements.md` 的 `Status` 节为 `ready`、该节下正文写明「本需求不涉及非功能约束」，其下维度表四行均判「不适用」；`architecture-design.md` 的 `非功能约束的架构应对` 节也判不适用。本次只改提示词与参考文档，不新增性能、并发、超时或容量指标。

## Approaches

### 取舍 1：`SKILL.md` 写字段 schema 的粒度

- 方案 A（选中）：主流程表「写进产出」列写明该步的 JSON 文件名、顶层键与关键字段（含 `risk_level`/`strength`/`strategy.variant`/`coverage_map` 落点），字段白名单与枚举细节按精确位置引用 `文档模板.md` 对应节；只对 `文档模板.md` 明确指回 `SKILL.md` 的两处（`numbering.json` 写法、`names` 目录名规则）及机械检查有而模板漏写的 `english_name` 同类内唯一在 `SKILL.md` 展开。
  - 代价：模型仍需按表读 `文档模板.md`（现行主流程本来就如此要求）；好处是 schema 单一事实源在 `文档模板.md`，不制造第二份字段表。
- 方案 B：把六份字段表全抄进 `SKILL.md`。代价：双份维护、易漂移，违背 `architecture-design.md` 参考文档模块职责。
- 方案 C：只写「照 `文档模板.md`」不列每步落点。代价：模型容易把 `risk_level`、`coverage_map`、`DEC.step` 落错步，不满足 `requirements.md` `待办清单与终检`。
- 选 A。

### 取舍 2：第 6 步流程的呈现结构

- 方案 A（选中）：按主控制实际操作先后分小节编号步骤（前提与备料 → 全量 N+1 → 统一核实分拣 → 复审循环与降级全量），配一张主流程图（mermaid `flowchart TD`，标明分支判定）、一张子命令退出码/标志分流表和一张循环终止表，派单给可直接套用的 `prompt` 原文模板。
  - 代价：篇幅比纯散文长；好处是顺序、参数、退出码与循环出口都可逐项核对，不漏 `rules.txt` 前置、`aggregate-reports` 在整体审查之前、`FIX_BASE` 正式派出时才滚动等约束。
- 方案 B：只画一张流程图。代价：放不下参数组合、固定文件名和台账字段表。
- 方案 C：沿用旧第 6 步各小节标题替换名词。代价：旧骨架围绕单人复查与覆盖率写表设计，硬套会留下旧概念。
- 选 A。

### 取舍 3：`reconcile` 退 1 时的补派方式

- 方案 A（选中）：整组（复审为整轮）重派——新派 1 个对应子代理，附上轮 `reconcile` 失败摘要，完整重写报告文件且只在文件末尾保留一个 `## 已核对条目`，重跑 `reconcile` 至退 0。
  - 代价：重审该组/该 `S` 的全部键；好处是避开 `review.py` 遇两个 `## 已核对条目` 标题退 2、部分覆盖丢已审键两个出错点，`requirements.md` `异常结果` 节 `reconcile 未审全` 行明确允许「整组重派并重新对账」。
- 方案 B：只派差集键并合并进原报告。代价：要求子代理精确合并长报告且不能多建标题，主控制还要从文本输出摘键，失败面大。
- 选 A。

### 取舍 4：子命令退 2 的分流

- 方案 A（选中）：默认机械检查退 1 → 修到退 0（无次数上限）；默认机械检查退 2 → 删临时目录停下报告（对齐 `requirements.md` `核心流程` 图）。审核辅助子命令退 2 → 删临时目录停下报告；例外有两个：① `prep-review` 退 2 且输出含 `机械检查未退 0`（入口在未传 `--mech-report` 自跑机械未过时的固定输出），按机械错修到默认检查退 0 后重跑 `prep-review`；② `aggregate-reports` 首次退 2（其内部对账未过或有对账输入错也退 2），先跑一次 `reconcile --out` 分流（`reconcile` 退 2 停；`reconcile` 退 1 补未过组到退 0 后只重跑一次聚合；`reconcile` 已退 0 直接只重跑一次聚合；这唯一一次重跑仍退 2 则停下报告），详见 3.4 第 9 步。
  - 代价：主控制拼错参数也停下报告而不是自行重试；这是需求核心流程图定死的出口，报告附报错原文与证据即可由用户一句话继续。
- 方案 B：沿用旧流程「退 2 自己修输入后原地重跑」。代价：与 `requirements.md` `核心流程` 节流程图不一致。
- 选 A。

## 1. `SKILL.md` 骨架与外部引用锚点

### 1.1 frontmatter 与标题结构

- frontmatter 保持现行第 1～4 行一字不改：`name: test-case-design`，`description` 沿用现行字符串（不含 `.md` 或旧脚本名，无需改）。
- 文件不加 H1（现行文件 frontmatter 后直接 `##`），二级标题按以下顺序：

1. `## 这门技能做什么`
2. `## 管到哪为止：设计出文档，落成与跑测一概不做`
3. `## 撞见问题怎么办`
4. `## 主流程`
5. `## 第 0 步：定开工输入`
6. `## 第 1 步：四个决定，各自要有依据`
7. `## 第 6 步：自检与独立复查`（下设 `### 进入前提与临时材料目录`、`### 台账 ledger.md`、`### 全量审核 N+1`、`### 统一核实分拣`、`### 复审循环与降级全量`、`### 循环终止条件与次数上限`、`### 临时材料目录文件清单`、`### 完成判据、汇报、清理与恢复`）
8. `## 第 7 步：终检`
9. `## 写产出时的通用规矩`（下设 `### 写条目前先取号`、`### 用例目录名派生`、`### 产出里要有的东西`）
10. `## 必须照写的几个词`
11. `## 六份里不许出现的东西`
12. `## 方法上的几处边界`
13. `## 手上已经有一组用例、不是从零设计时`
14. `## 参考文件怎么读`

说明：第 2～5 步不另立二级节（沿用现行体例），它们在主流程表有完整名称行、待办清单有八步条目、做法由主流程表指向 `流程.md` 第二至第五节与选中技术文件；第 2～5 步涉及 JSON 落点、编号与 `english_name` 的通用规则写进 `写产出时的通用规矩`，主流程表「写进产出」列写明各步文件与键。

### 1.2 外部指向 `SKILL.md` 的反向引用落点

| 引用来源 | 被引用对象 | 新 `SKILL.md` 落点 |
|:---|:---|:---|
| `文档模板.md` 开头文件名表 | 六个中文叫法 | `这门技能做什么` 表左列六个中文名不变 |
| `文档模板.md` 第二节 `numbering.json` 写法见 `SKILL.md` | `extra_series` schema 与可选放置 | `写产出时的通用规矩` → `写条目前先取号` |
| `文档模板.md` 第四节 `expected` 引「六份里不许出现的东西」 | 精确节名 | `## 六份里不许出现的东西` 原样保留 |
| `文档模板.md` 第五节 `executor` 目录名格式与位次规则见 `SKILL.md` | 目录名格式与补零 | `写产出时的通用规矩` → `用例目录名派生` |
| `异常处理.md` 第 5 行「照 `SKILL.md` 开头那句建目录」 | 目录不存在就建 | `这门技能做什么` 保留该原句 |
| `异常处理.md` 第 9 行「手上已经有一组用例、不是从零设计时」入口 | 精确节名 | `## 手上已经有一组用例、不是从零设计时` 原样保留 |

## 2. `SKILL.md` 非第 6 步各章规格

### 2.1 开头三节

- `## 这门技能做什么`：
  - 保留首句「做法是从『要测什么』一路推到『按什么顺序测』：建测试模型、定覆盖项、导出用例、编测试规程。」
  - 「产出六个 JSON 文件，写入用户指定的目录」表格六行（左列中文名 → 右列文件名）：测试模型规格说明 → `Test Model Specification.json`；测试用例规格说明 → `Test Case Specification.json`；测试规程规格说明 → `Test Procedure Specification.json`；测试数据需求 → `Test Data Requirements.json`；测试环境需求 → `Test Environment Requirements.json`；决策依据 → `Decision Basis.json`。
  - 说明六个 JSON 是测评方案唯一本体，不产六份 `.md`，脚本也不从 JSON 生成 Markdown 视图；前五份记结论，`Decision Basis.json` 记过程（顶层 `user_decisions` 与 `model_decisions` 两数组，不是 Markdown 小节），写法引用 `文档模板.md` 的 `九、决策依据（Decision Basis.json）` 节。
  - 保留原句「目录由用户或调用本技能时给出；没给就先问，不猜默认路径；目录不存在就建」。
  - 命名与语言：文件名英文；JSON 键名英文 `snake_case`；文本值中文，枚举值按 `文档模板.md` 规定裸值；提到六份文件用上表左列中文名。
  - 保留「内容取自 GB/T 38634 系列标准的修订征求意见稿；技能文件没覆盖到的细节，直接问用户，不猜。」（技能说明文字，不写入产出 JSON）。
  - 范围外提示：不做旧六份 Markdown 测评方案迁移、不写 Markdown 转 JSON 脚本、不在旧 `.md` 测评方案文档上原地补改；手上已有一组用例要整理补齐成六个 JSON 的走 `手上已经有一组用例、不是从零设计时` 节。
- `## 管到哪为止：设计出文档，落成与跑测一概不做`：保留现行第 31～35 行边界内容，把「六份文档」等词改「六个 JSON」；补一句：产出里 `Test Data Requirements.json` 的 `data_items[].body` 只放逐字照抄原文（无逐字原文写 `""` 的边界照 `文档模板.md` 第六节），是下游落成逐字照抄的唯一来源；本技能不做落成，也不指定落成放到哪个文件/目录。
- `## 撞见问题怎么办`：保留现行第 39～43 行原则；末段改为：出错先判归谁、通用原则见 `references/异常处理.md`，第 6 步报错分流见该文件 `第 6 步报错分流` 节；只在撞见问题时读，不作每步开头检查清单。

### 2.2 `## 主流程` 表格与表后四段

主流程表四列 `步 | 做什么 | 读哪份文件 | 写进产出`，八行内容按下表定稿（写文件时整理为标准 Markdown 表格行，「做什么」列以八步名称原文开头）：

| 步 | 做什么 | 读哪份文件 | 写进产出 |
|:---|:---|:---|:---|
| 0 | 第 0 步 定开工输入：测试依据、风险信息向用户要；完成准则按所选档位 100% 口径自己定；测试运行环境默认本机；产出形式不问 | `references/覆盖率与完成准则.md` 第三、四节 ＋ 下文「第 0 步：定开工输入」 | `Decision Basis.json`（风险信息要点与风险等级判定依据、测试运行环境默认本机判定、完成准则口径） |
| 1 | 第 1 步 定技术方案：选哪几门技术、怎么组合、各建什么模型、做到什么程度，四个决定各有依据 | `references/技术选型与组合.md` ＋ `references/流程.md` 第一节 | `Decision Basis.json`（四个决定各一条 `DEC`，`step` 记 `第 1 步`） |
| 2 | 第 2 步 TD1 建测试模型：分析测试依据、按技术定模型形态并建模，记录依据到模型的追溯 | `references/流程.md` 第二节 ＋ 选中技术文件第一至四节 ＋ `references/文档模板.md` 第三、八节 | `Test Model Specification.json`（`models[]` 与 `model_trace[]`，模型含 `strategy` 与各形态专属字段）、`Decision Basis.json`（模型粒度） |
| 3 | 第 3 步 TD2 定测试覆盖项：导出覆盖项写 `trace_refs`/`infeasible_reason`，按风险选档定 `variant` | `references/流程.md` 第三节 ＋ 选中技术文件第二、四节 ＋ `references/文档模板.md` 第三、四节 | `Test Case Specification.json`（`coverage_items[]`）、`Test Model Specification.json`（三门有档位模型的 `models[].risk_level`，组合 `models[].strength`，分类树与状态转移 `models[].strategy.variant`）、`Decision Basis.json`（选档与覆盖项取全，`step` 记 `第 3 步`） |
| 4 | 第 4 步 TD3 导出测试用例：定 `preconditions`、`input`、`expected`、`assertion_layer` 并挂覆盖关系 | `references/流程.md` 第四节 ＋ 选中技术文件第三、四节 ＋ `references/文档模板.md` 第四、八节 | `Test Case Specification.json`（`cases[]`、`coverage_map[]` 与按需 `common_preconditions`）、`Decision Basis.json`（一对一/最小化与输入值选择） |
| 5 | 第 5 步 TD4 编测试规程：用例排序、`executor` 与 `change_scope`、测试数据与环境需求、`pre_tp_refs` 与 `stop_and_teardown` | `references/流程.md` 第五节 ＋ `references/文档模板.md` 第五、六、七节 | `Test Procedure Specification.json`（`procedures[]`）、`Test Data Requirements.json`（`data_items[]`）、`Test Environment Requirements.json`（`environment_items[]`，含两条运行位置项）、`Decision Basis.json`（排序、执行器与改动范围判定、数据环境收口） |
| 6 | 第 6 步 自检与独立复查：机械检查一次查完到零错；全量审核 N+1（8 个判据组 + 1 个整体审查）或基于上轮不符合项修复的复审循环；主控制核实自己修 JSON 并处理 `DEC` | `SKILL.md`「第 6 步：自检与独立复查」（判据由脚本写入 brief 或 brief 指定路径，不手抄） | 按审核结论回改的结论 JSON 与 `Decision Basis.json`（第 6 步触发的补用例、补覆盖项、判不可行 `DEC` 的 `step` 记 `第 6 步`；不产 `.md`，不写覆盖率数值进 JSON） |
| 7 | 第 7 步 终检：核对六个 `.json` 都在产出目录，终检机械检查零错 | — | — |

表后段落：

- 保留指向 `异常处理.md` 提示（注明第 6 步看其 `第 6 步报错分流` 节）。
- 完成标准：每步「写进产出」列对应 JSON 文件与字段已写入产出目录才算完成；每步随即写盘，中途压缩后读盘上六个 JSON 与 git 状态可续做；第 2～5 步做法在 `流程.md` 与技术文件，本文件不重述。
- 待办清单：开工时用待办工具列八步，名称依次 `第 0 步：定开工输入`、`第 1 步：定技术方案`、`第 2 步：TD1 建测试模型`、`第 3 步：TD2 定测试覆盖项`、`第 4 步：TD3 导出测试用例`、`第 5 步：TD4 编测试规程`、`第 6 步：自检与独立复查`、`第 7 步：终检`；不在正文打印清单了事；按完成标准推进状态；回走时把回去那步标为正在做（第 6 步内回第 4/5 步修改时把第 4 或第 5 步标正在做，改完回第 6 步再把第 6 步标正在做），后面已走过步骤的完成状态保留但文件以最新改动为准；「手上已经有一组用例」入口单独成清单不套八步。
- `DEC` 记录段：记决策判据（在几种做法里挑才记，执行性动作不记）、各步记什么引用 `文档模板.md` 第九节 `填写口径`；`user_decisions`（`source` 必为 `用户给的`，可直接改）与 `model_decisions`（`source` 取 `技能定的`/`从测试项推的`，既有条目一字不改，订正/撤销用新增条目加 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 前缀）；6 键 `{id, step, decision, alternatives, rationale, source}`，`id` 跨两数组 1 起连号；`step` 匹配 `^第 [0-6] 步$` 并按生产端规则填（第 6 步复查触发的补用例、补覆盖项、判不可行统一记 `第 6 步`；只有改第 0～5 步自身决定主题才写所改主题步号；回走照实写；脚本只查格式，语义组不审步骤号归属与单调性，见 `review-criteria.md` 组 8 字段说明）；`alternatives` 要求引用 `文档模板.md` 第九节与 `review-criteria.md` 的 `8.2`（禁空壳词、禁与 `decision` 相同，唯一做法写「只此一种」并说明原因）。

### 2.3 `## 第 0 步：定开工输入` 与 `## 第 1 步：四个决定，各自要有依据`

第 0 步：

- 删掉现行第 70 行强制复制两份编号配置文件的段落，换成（「换成」后引号内为写进 `SKILL.md` 的成品原文）：「编号规则内置在 `check_docs.py`；`numbering.json` 可选放产出目录、不强制复制，写法见 `写条目前先取号`。」（本括号说明不抄进成品：`numbering.project.json` 只属于本设计的实施者负面清单与现状对照，成品 `SKILL.md` 对它保持 0 命中。）
- 保留三样开工输入表（测试依据、风险信息、测试完成准则）与「拿到风险信息再开工、完成准则不问用户」；其中「测试完成准则」行的说明按 `流程.md` 第 19 行口径改写为（引号内成品原文）：「自己定：统一按所选档位全部可行覆盖项 100%，不设低于 100% 的档内子集档，不问用户；被测项目已有测试计划只作测试依据参考信息，不降低本技能 100% 完成准则。」（即删去现行第 78 行「被测项目已有测试计划的照计划取」旧句，成品不写该旧句。）补：用户主动给了测试项源码路径就记下路径供第 6 步 `--src` 传入，没给不专门追问（brief 会写明未提供源码路径，不因未查源码报不符合）。
- 纯文本依据原样落盘（`requirements.md` `输入与取值范围` 节 `测试设计输入` 行）：第 0 步拿到用户直接给的纯文本依据时，即按第 6 步同一公式算出临时材料目录并创建目录，把原文不改一字以 UTF-8 写入 `basis-<序号>.txt`（从 `basis-1.txt` 起，目录已有同名文件时先列目录看已有序号，从下一个未占用序号写，不覆盖未读文件）；第 6 步把这些文件的绝对路径逐个作为 `--basis` 传入。依据本身是盘上文件的，记下路径，第 6 步直接 `--basis <文件路径>`；多份依据各传一次 `--basis`（`--basis` 至少一次且可重复）。
- 测试运行环境：默认本机原则保留；第 0 步判下时在 `model_decisions` 记一条（`step` 为 `第 0 步`、`source` 为 `技能定的`），第 5 步把「测试规程在哪儿跑」「被测那侧在哪儿执行」两条写入 `environment_items` 前两条（`文档模板.md` 第七节口径；判据 `7.3-b` 按内容语义识别这两个运行位置项）。
- 完成准则：保留 100% 默认口径与按风险选档说明（不设低于 100% 的档内子集档）；写明覆盖率 `T`/`N`/`C` 与达标判定全部由 `check_docs.py` 给出（两层 100% 硬查见 `requirements.md` `范围内` 节 `覆盖率 100%` 行），主控制不自算覆盖率，语义子代理也不重算；完成准则与选档说明体现在 `strategy.note`（非空、非纯技术名拼接）与 `DEC`。
- 风险信息：保留现行第 84 行问法与「不问用户风险等级定几级，由你判」；写明 `risk_level` 只出现在 `分类树`/`组合`/`状态转移` 模型的 `models[].risk_level`（`高`/`中`/`低`），无档位四门模型与 `coverage_items`/`cases`/`procedures` 禁写该键；第 0 步定级口径记 `model_decisions`，第 3 步选档时落 `models[].risk_level`。
- 保留「只问缺的开工输入」段（三样：测试依据、风险信息、没给的产出目录，没有第四样；产出就是六个 JSON 不摆选项；入口由模型判不问用户；第 1 步四个决定不摆菜单）。

第 1 步：

- 四个决定表四行保留，「做到什么程度」行说明改为：测试完成准则按所选档位 100% 覆盖，档位按风险级别与 `references/技术选型与组合.md` 第四节选；选档改变识别覆盖项的广度，覆盖项只有技术上客观不可行才标 `infeasible_reason` 并写成立理由（`review-criteria.md` 的 `5.2` 审理由真实性，不能用「风险低不想测」当不可行理由）。选档与 `risk_level` 相符受判据 `5.4` 审。
- 补落点句：四个决定各记一条 `DEC`（`step` 为 `第 1 步`）；模型 `strategy`（`techniques`、`note`、`variant`）与组合 `strength`、三门 `risk_level` 在对应模型字段上按 `文档模板.md` 第三节写。
- 依据三来源表保留，补 `source` 对应：① → `技能定的`（`model_decisions`），② → `从测试项推的`（`model_decisions`，`rationale` 写明测试项出处），③ → `用户给的`（`user_decisions`）。保留「② 不摆挑、③ 不编、判断不等于编」三条。

### 2.4 `## 写产出时的通用规矩`（编号自管、`names`、`english_name`）

开头写通用命令约定：下文 `python scripts/check_docs.py` 指本技能目录下的 `scripts/check_docs.py`；实际运行写它的绝对路径（推荐）或先进入技能目录运行；机器上只有 `python3` 命令时写 `python3`。所有脚本子命令只读六个 JSON，不改产出目录里的六个 JSON。

`### 写条目前先取号`：

- 规则：条目编号用 `check_docs.py` 从产出目录六个 JSON 现推，不自己算下一号；写新条目前先跑 `issue` 取号，照打出的号写；补用例/回走新增条目前重新取号。
- 命令块：
  ```bash
  python scripts/check_docs.py overview <产出目录>
  python scripts/check_docs.py issue <产出目录> <前缀> --count <这批要几个>
  ```
  - `overview` 打出各前缀（内建七前缀加 `numbering.json` 声明的额外前缀）的 `A`/`B` 水位与下一号表格，供核对。
  - `issue` 只读发号：每行打印一个完整编号（如 `TC-9`），不写任何文件、不占号；`--count <n>` 可省，缺省 1，`n` 必须是正整数（`--count` 只能出现一次，否则退 2）。`--count` 给多了不占号。`issue` 用 `allow_missing=True` 读目录，产出目录还没写全六个 JSON 时也可取号（都没有从 1 起）。
  - 水位口径：内建前缀下一号为 `max(A, B) + 1`，`A` 为当前 JSON `id` 与结构化/冗余编号引用中的该前缀最大号，`B` 为 `Decision Basis.json` 全文（含区间展开）中该前缀最大号；`DEC-` 取当前 `DEC` 最大号 + 1（跨两数组连号）。前缀参数带横杠写（如 `TC-`、`DEC-`），漏写结尾 `-` 会退 2 并提示。
  - 内建前缀七个：`TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`（数据项与环境项不用 `TD`/`TE` 前缀）。编号发号不跳号、删掉的空号不回收（检查器容忍缺号）、生存周期内不改；`DEC` 跨 `user_decisions` 与 `model_decisions` 1 起连号（缺号报错）。
- `numbering.json`（可选，只声明额外前缀系列）：
  - 放产出目录根下，可选不强制：需要额外编号前缀时在产出目录放一个 `numbering.json`；不需要额外前缀时不放该文件，直接用内建七个前缀取号（这两句即成品正面表述，不提前文负面清单里的其它配置文件名）。
  - 内容为 JSON 对象，唯一允许的键是 `extra_series`（可省略，省略按 `[]`；建议显式写），值为字符串数组；每项匹配 `^[A-Za-z][A-Za-z0-9_]*-$`，不得与内建七前缀冲突、不得互相重复；出现未知键、非字符串、坏形制、与内建冲突或重复，`check_docs.py` 报输入错误退 2。示例：`{"extra_series": ["REQ-"]}`。
  - 额外前缀条目同样先跑 `issue <产出目录> <前缀>` 取号（额外前缀的 `A` 水位取前五份 JSON 全部字符串值里的该前缀最大号、`B` 取 `Decision Basis.json` 文本最大号，`max(A,B)+1`）；默认六个 JSON 的 schema 字段白名单仍按 `文档模板.md` 写，不因自定义前缀改动六类内建条目的字段结构。

`### 用例目录名派生`（承接 `文档模板.md` 第五节）：

- `procedures[]` 只有 12 个白名单键，**没有也不加「用例目录名」字段**；目录名由脚本派生供下游落成使用。
- 命令：`python scripts/check_docs.py names <产出目录>`（`names` 需要产出目录已有 `Test Procedure Specification.json` 与 `Test Case Specification.json`，缺文件或 `ordered_tc_refs` 引用未定义 TC、id/executor 不合法时报输入错误退 2）。直接读 stdout 的 JSON 数组，**不传 `--out`**（避免往产出目录写文件，也符合审核材料不把 `names` 输出放进临时材料目录的约定）。
- 输出形态与位次规则（在 `SKILL.md` 写全）：
  - stdout 是 JSON 数组，每个 `TP` 一项：`{"tp_ref": "<TP 编号>", "executor": "<executor>", "dir_name": [...]}`。
  - `executor == "脚本"` 时 `dir_name` 为 `[]`；`executor` 为 `控制器` 或 `子代理` 时，`dir_name` 是按 `ordered_tc_refs` 顺序排列的目录名数组。
  - 每个目录名格式：`tp<规程号段>-<位次段>-TC-<用例号>-<english_name>`；前两段补零宽度 `W = max(2, len(str(M)))`，`M` 为所有 TP 中最大 TP 数字号与单 TP 最大 `len(ordered_tc_refs)` 的较大者；位次从 1 按 `ordered_tc_refs` 顺序数；`TC-<用例号>` 不补零；`<english_name>` 取该 `TC` 的 `english_name` 原样。同一 `TC` 被多条规程排到各算各名。位次不自己数，用 `names` 输出。

`### 产出里要有的东西`：

- 照 `文档模板.md` 第三至第七节、第九节字段表填，严格遵守字段白名单（白名单外的键报未知字段机械错），各数组无内容按模板写 `[]`（`common_preconditions` 无则 `""`）；产出 JSON 里只写测试内容，不带技能节号、文件路径出处或 `GB/T`/`TD1` 等泄露词。
- `english_name`：除 `DEC` 外六类条目（`models`、`coverage_items`、`cases`、`procedures`、`data_items`、`environment_items` 各项）必填 `english_name`（string），匹配 `^[a-z][a-z0-9_]*$`（小写字母起头，只含小写字母、数字、下划线）；只写名字本身不带编号；照该条 `goal` 或 `description` 取（无 `goal` 的如 `DATA`/`ENV` 照 `description` 取）；**同一类条目内不得重复（同类内唯一，例如两条 `TC` 不能共用同一个 `english_name`；跨类各自查重）**——`check_docs.py` 规则 B7 会同时查形制与同类内唯一。`Decision Basis.json` 条目、`model_trace` 与 `coverage_map` 不写 `english_name`。

### 2.5 其余保留章

- `## 必须照写的几个词`：现行第 323～340 行表格原样保留（术语对照表，本技能用词规范）。
- `## 六份里不许出现的东西`：节标题保留。
  - 保留通用规则段「六份通用稿不认任何落地方式——不写落地方式的名字、它自己的配置文件名、它给判据留的目录名。这一条不举具体工具名，也不是机械检查项，靠人看。」（改「六份」指六个 JSON 即可）。
  - 保留 `WSL2`、`Docker`、`本机 Windows` 三行禁用具体环境名表（这三词是禁用词表列项，作为「禁写进产出的词」说明）；检查范围改 `Decision Basis.json`（写「除 `Decision Basis.json` 外的五个 JSON」），命中由 `check_docs.py` 报错（`err`）不降提示。
  - 泄露词说明：`LEAKED` 泄露词（`references/`、`GB/T`、`TD1`～`TD4`）由 `check_docs.py` 对六个 JSON 全查（含 `Decision Basis.json`）；禁用词右列一般禁用错词同样对 `Decision Basis.json` 不豁免（对齐 `requirements.md` 机械检查范围文本与词表行）。
  - `--legacy-keyword` 说明：默认检查可选参数 `--legacy-keyword 词1 词2 …`（一个选项后跟至少一个词，空白分隔，词含空格用引号，到下一个 `-` 开头选项或命令行末尾为止；`-` 开头词、空串或纯空白词报用法错退 2；重复去重；不传不扫）；由主控制从本次改动挑易残留的旧词传入，只扫 `Decision Basis.json` 外五个 JSON 的全部字符串值（不扫键名），区分大小写字面子串，命中按 `err` 计退 1。
  - 编号检查归属改写（「改为」后引号内为写进 `SKILL.md` 的成品原文）：删去现行第 354 行外部编号技能说法，改为「编号非空、重复、连号、形制、悬空引用与六类前缀规则由 `check_docs.py` 自管检查，完整规则与词表跑 `python scripts/check_docs.py --rules` 查看」。
- `## 方法上的几处边界`：第一条保留（七门技术文件只覆盖 TD1–TD3 的方法细节）；第二条按 `流程.md` 第 19 行口径改写为（「为」后引号内成品原文）：「测试计划那一层（管理级）只作接口：已有测试计划可作测试依据参考，风险信息给不出时向用户问一句（见第 0 步）；测试方针、测试计划的编写、测试执行、事件报告都不在本技能范围内；测试完成准则统一按所选档位 100% 由本技能定，不因已有测试计划降低。」（即删去现行第 360 行「完成准则优先从被测项目已有的测试计划里取」旧句，成品不写该旧句。）第三条保留（七门之外的技术只告知不代做），引用位置写 `references/技术选型与组合.md` 的 `六、什么情况下该换别的技术` 节（即该文件讲七门之外技术的末节）。
- `## 手上已经有一组用例、不是从零设计时`：节标题保留；正文重写：
  - 定位：这是设计入口之一，不套八步待办清单，单独列一份待办清单（按实际步骤：确认测试依据、风险信息、产出目录三样开工输入 → 盘点已有用例与其覆盖项/模型对应 → 缺模型与覆盖项按第 1～3 步补齐 → 缺用例按第 4 步补并挂 `coverage_map` → 规程/数据/环境按需补到第 5 步对应 JSON → 第 6 步自检与独立复查（全量审核 N+1）→ 第 7 步终检）。
  - 三样开工输入（测试依据、风险信息、产出目录）照样要，完成准则按 100% 口径，缺什么只问什么。
  - 已有用例没有测试覆盖项清单或模型时，先按第 1～3 步补出模型与 `coverage_items`（含 `trace_refs`），缺的用例按第 4 步补（补之前跑 `issue <产出目录> TC- --count <n>` 重新取号），同步维护 `coverage_map` 与 `ordered_tc_refs`。
  - 落点与改动边界：用例写 `Test Case Specification.json` 的 `cases[]`、覆盖项写 `coverage_items[]`、对应关系写 `coverage_map[]`，其余 JSON 在已有结论基础上按需更新或补齐；不推倒重编已有用例、不为了套流程把已有条目全部重排号（编号生存周期内不改），六个 JSON 最终都在产出目录且机械检查退 0；`model_decisions` 只往后追加，`user_decisions` 按用户给的输入处理，`DEC.step` 按生产端规则填。
  - 语义审核形态（对齐 `requirements.md` `审核模式` 与 `触发条件` 行）：拿到带证据的修改要求（用户给的修改、`skill-upper` 传来的跑测失败证据与受影响条目、需求补充、局部修改）也走本节改对应 JSON；改完进入第 6 步时**一律走全量审核 N+1**，不走复审（复审只在第 6 步上一次审核报了不符合项且主控制完成修复后发生）。手上已有一组用例整理成测评方案同理，第 6 步首次审核走全量审核。
  - 若用户拿来的是旧六份 `.md` 测评方案文档要求原地迁移/补改：说明本技能不做存量 Markdown 测评方案迁移，不原地改旧 `.md`；用户要用新格式需按本技能重新设计/整理产出六个 JSON（与用户确认后再动手，不擅自覆盖旧文件）。
- `## 参考文件怎么读`：保留「按节读，不整份读」原则与四处常用节指引（`文档模板.md` 第九节写 `DEC` 时读、`文档示例.md` 拿不准字段形态时读——说明 `文档示例.md` 内六节 JSON 可对照参考、技术文件第五节算例）；七门技术文件目录说明保留；末尾改为（「改为」后引号内为写进 `SKILL.md` 的成品原文）：「`scripts/` 下命令行入口是 `scripts/check_docs.py`，按命令行调用即可，不用读脚本源码。编号取号、水位、目录名派生与全部机械检查、审核备料、对账、聚合、差异、复审备料都由 `check_docs.py` 子命令完成。」`python`/`python3` 说明保留（成品不提内部实现包目录名与任何旧脚本名、旧外部编号工具名）。

## 3. `SKILL.md` 第 6 步完整规格（`## 第 6 步：自检与独立复查`）

第 6 步开头先写三句定位（对齐 `requirements.md` 的 `审核模式` 行与 `全量审核 N+1`、`模型参数` 行）：

1. 本步语义审核只有两种形态：**全量审核 N+1**与**基于上轮不符合项修复的复审**。除「上一次审核报了不符合项、且主控制已完成修复」外，一切语义审核都走全量审核（从零设计、需求补充、往已有六个 JSON 增删改条目、按跑测失败证据改测评方案、用户局部修改、手上已有用例整理补齐、复审命中降级全量触发器）。上一次审核没有不符合项则直接过、不派复审。复审不设次数上限、不设 Minor 分级（只有符合/不符合，所有符合判据的报出项都处理）。
2. 所有语义子代理都是 `Agent` 工具新派实例：`subagent_type: "general-purpose"`、`model: "sonnet"`（每次显式传，不另加例外）。子代理不继承主控制或其它子代理会话历史；材料走文件；子代理只读六个 JSON、依据、源码（若给）与 brief 材料，只写自己的报告文件，不改六个 JSON、不改 git 状态、不建临时文件、不执行被测程序或临时验证脚本、不派子代理、不查不报 `--rules` 机械项、不重算覆盖率。
3. 本步机械项与覆盖率由 `scripts/check_docs.py` 检查；语义审核用 `Agent` 工具的 `general-purpose` 子代理（`model: "sonnet"`）按 brief 与 `references/review-criteria.md` 判据审查，审核材料与结论以各子代理写出的报告文件和主控制核实为准。（本句即写进 `SKILL.md` 的成品原文，纯正面表述。）

以下各小节写进 `SKILL.md` 的对应三级标题下。

### 3.1 `### 进入前提与临时材料目录` 与 `rules.txt`、依据与机械检查准备

按编号步骤写进 `SKILL.md`：

1. **验 git 前提**：运行 `git -C <产出目录> rev-parse --is-inside-work-tree`（也可先确认六个 JSON 所属仓库根，以产出目录为 `-C` 目录）。退出码为 0 且 stdout 去空白后等于 `true` 才继续。不是 git 工作树（非 git 仓库）：**停止第 6 步、不降级、不执行 `git init`**；若临时材料目录已建则整目录删除，向用户说明「产出目录不在 git 工作树内，第 6 步无法做基线差异与复审，已停止」，不进入第 7 步。
2. **算临时材料目录并建目录**：路径为 `<系统临时目录>/tcd-review-<短哈希>/`，不在产出目录内；短哈希算法与阶段 5 脚本算临时材料目录的规则逐字一致（算法与参数在此写全，执行时直接跑下面的命令即可，不用读脚本源码）：对产出目录路径做 `os.path.normcase(os.path.realpath(...))` 规范化后 UTF-8 编码取 `sha256` 十六进制摘要前 12 位，前缀 `tcd-review-`。在 `SKILL.md` 给出可直接运行打印该路径的一行命令（纯标准库）：
   ```bash
   python -c "import os,hashlib,tempfile,pathlib; n=os.path.normcase(os.path.realpath(r'<产出目录路径>')); print(pathlib.Path(tempfile.gettempdir()) / ('tcd-review-' + hashlib.sha256(n.encode('utf-8')).hexdigest()[:12]))"
   ```
   拿到路径后创建该目录（已存在则复用，先读盘上内容判断是否是上次中断留下的材料，按 `完成判据、汇报、清理与恢复` 小节的恢复规则处理；同一产出目录每次算出同一路径）。后续所有子命令 `--out` 都传这个 `<临时材料目录>`；**绝不允许 `--out` 等于或位于产出目录内**（脚本对此退 2）。
3. **落 `rules.txt`**：运行 `python scripts/check_docs.py --rules`（退 0），把 stdout 原样以 UTF-8 写到 `<临时材料目录>/rules.txt`（`prep-review` 与 `prep-rereview` 都强制要求该文件已存在，缺了退 2）。
4. **写初始 `ledger.md` 并记台账字段**：按下文 `### 台账 ledger.md` 建/更新 `<临时材料目录>/ledger.md`；若第 0 步已在此目录落过 `basis-*.txt`，保留不删，台账里记下各依据文件路径。
5. **整理审核输入参数**（备料命令用）：
   - `--basis <依据文件>`：必填且至少一个，可重复传多个，每个必须是已存在可读 UTF-8 文件。第 0 步落盘的纯文本 `basis-<序号>.txt` 逐个传；用户给文件路径的依据直接传该文件绝对路径。若依据是目录或多个散落文件且不适合逐文件传，主控制把测试依据原文/出处整理写成一个 `<临时材料目录>/basis-<序号>.txt` 再传它（保证 `--basis` 至少一个且子代理读得到）。
   - `--src <路径>`：用户给了可用源码路径才逐个传（`prep-review` 与 `prep-rereview` 都会校验 `--src` 路径存在，不存在退 2；目录或文件路径均可按 brief 静态索引处理），未给不传（brief 自动写「未提供源码路径，对照测试依据审，不因未查源码报不符合」）。
   - `--user-summary <文件>`：可选。有用户关键补充说明、裁决或偏好摘要需要子代理知道时（特别是 `user_decisions` 与依据含糊用户确认场景），写到 `<临时材料目录>/user-summary.md`（UTF-8）后传 `--user-summary <该路径>`；没有则不传。
   - 机械报告参数 `--mech-report`：**统一不传**。不传时 `check_docs.py prep-review` 会在系统临时目录自动生成一个临时机械检查 JSON、检查 `err` 列表为空后抽 `warn` 写 `<临时材料目录>/warn.txt`，并在用完后自动删除该临时文件——满足 `requirements.md` `审核运行材料` 行「`mech-report.txt`/`mech-report.json` 不放进临时材料目录」。若用户或主控制想留档 `--json-report`，也只能写系统临时目录单独文件并在备料完成后删除，不写进产出目录，也不必放进 `<临时材料目录>`。
6. **机械检查到零错（全量/复审共用前置）**：
   - 首次建立 `FIX_BASE` 之前：运行 `python scripts/check_docs.py <产出目录>`（挑了旧词时加 `--legacy-keyword 词1 词2 ...`）。
   - 已有生效 `FIX_BASE` 之后（复审修复轮、二次全量准备轮）：运行 `python scripts/check_docs.py <产出目录> --base <当前FIX_BASE>`（同样按需加同一批 `--legacy-keyword`）。默认检查的 `--base` 会读取基线提交中的 `model_decisions` 与当前按 `id` 深比较查只增不改（基线读取/解析失败退 2）；由于每一轮都相对上一轮审核基线检查，逐轮归纳保证自初始 `FIX_BASE` 以来任何历史 `model_decisions` 都没被改。`prep-review` 内部自跑的机械检查由脚本固定不带 `--base` 只用于抽 `warn`，与主控制前置带 `--base` 的检查不冲突。
   - `--legacy-keyword` 每次运行按本次改动挑词传入，机械修复重跑时保持同一批词直到退出码 0，不悄悄撤词掩盖命中。
   - 退 0（`warn` 提示不挡退出码）：机械关通过；`warn` 由 `prep-review` 写进 `warn.txt` 供子代理参考（仅提示不产生不符合）。
   - 退 1（有机械错，含 `--legacy-keyword` 命中、覆盖率两层 100% 缺口、结构/引用/枚举/词表/非 BMP/`model_decisions` 被改等）：主控制按统一报告（哪个 JSON、条目编号/字段位置、什么问题、期望怎么改）自己改六个 JSON，再重跑，循环到退 0。终止条件：机械检查退 0；次数上限：不设。若判定属主控制修不动的脚本 bug/外部环境故障（按 `异常处理.md` 出错归谁原则），删临时目录停下报告用户，不进入语义审核。
   - 退 2（用法、参数或环境错误，如 `--legacy-keyword` 给了 `-` 开头词/空串、`numbering.json` 不合法、`--base` 基线提交读取失败或 JSON 解析失败、`N-switch` 枚举超 10 万）：删除临时材料目录（若已建），停下向用户报告退出码、报错原文与所用命令，不跳过机械检查、不进入第 6 步后续审核与第 7 步（对齐 `requirements.md` `核心流程` 节流程图「退出码 2 → 停下报告」）。

### 3.2 `### 台账 ledger.md`

写进 `SKILL.md` 的要求：

- 位置与格式：`<临时材料目录>/ledger.md`，人/模型读的文档用 `.md`（扩展名规则：原样输出与机器格式 `.txt`/`.json`，人/模型读的文档材料一律 `.md`）。由主控制用 Write 维护（不进 JSON，脚本不读写它）。
- 必含字段（逐项列出，一个不少，对齐 `requirements.md` `范围内` 节 `审核运行材料` 行中的台账字段项）：
  1. 当前阶段：取值只写 `机械检查` / `全量判据组` / `整体审查` / `第 N 次复审`（写具体次数，如 `第 1 次复审`）/ `收尾` 五类之一（降级转全量时写 `全量判据组`，不往该值里加括号后缀；「降级全量」写在下一项触发场景字段里）。复审报告回来后的核实与改 JSON 期间当前阶段写 `机械检查`，下一次复审正式派出时写 `第 N 次复审`（N 为更新后的次数）。
  2. 触发场景：主分类词只写 `初次全量`、`复审`、`降级全量` 三值之一（非首次但因用户新要求或局部修改触发的全量写 `初次全量`）；主分类词后可另用括号附一句具体触发说明（如 `初次全量（用户局部修改触发）`），不另设其它字段。
  3. `FIX_BASE` 与滚动记录：单独一行写当前生效的 `FIX_BASE`（完整提交哈希），另起一个小节「FIX_BASE 滚动记录」按时间顺序追加每次设置/滚动记录（旧值 → 新值、时间顺序号、原因：首次全量记录 / 第 N 次复审正式派出 / 降级全量正式派出）。
  4. 当前提交号：最近确认的六个 JSON 所在提交 `git rev-parse HEAD` 完整哈希（机械检查/提交后更新）。
  5. 已派各组与报告路径：组 1～8、整体审查（以及各次复审）每次派出的子代理序号/轮次与对应报告文件绝对路径（`report-1.md`…`report-8.md`、`report-overall.md` 或复审的 `report-rereview.md`）。
  6. 每组是否已通过 `reconcile`：组 1～8 分别记 `是`/`否`（附最近对账结论与未过时缺/多键数）；复审记最近一次 `reconcile` 单对是否退 0。
  7. `aggregate-reports` 是否已跑：记 `否` 或 `是（table-a.md 绝对路径）`。
  8. 整体审查是否已派回：记 `未派` / `已派未回` / `已回（report-overall.md 路径）`。
  9. 已进行的复审次数：整数计数（从 0 起，正式派出一轮复审加 1；进度记录，不设上限）。
  10. 未解决项计数：最近一轮核实分拣后未解决/未关闭的不符合项条数（含属实待修与待复审独立复核的误报未采纳项分别计数写清，便于核对）。
  11. 降级全量记录及命中原因：每次 `prep-rereview` 退 3 的命中原因逐条记录（stdout 的 `- <原因>` 原样抄录）与对应转全量轮次；未发生写「无」。
- 更新时机（在 `SKILL.md` 写死）：**每次派单前**与**收到返回后**立即更新 `ledger.md`；每次 `reconcile` 得出结果后、`aggregate-reports` 跑完后、发生降级转全量或滚动 `FIX_BASE` 后立即更新。先把台账写盘再派子代理（保证中断恢复时 `ledger.md` 已反映已派状态——注意：若先写台账再派单，派单失败子代理未返回时状态为「已派未回」，恢复规则能按「文件是否已存在且对账过」判断，不会误当通过；这是正确顺序）。

### 3.3 `FIX_BASE` 与普通提交规则（放 `### 全量审核 N+1` 前的共用规则段或并入 `全量审核 N+1` 开头）

为避免标题超计划清单，把这段写进 `### 进入前提与临时材料目录` 末尾或 `### 全量审核 N+1` 开头的共用块（本设计定：放在 `### 全量审核 N+1` 开头「基线与普通提交规则」段，并在 `### 复审循环与降级全量` 引用该段规则名，两处规则文字只在 `全量审核 N+1` 小节展开写一次，复审小节按编号引用它）：

- `FIX_BASE` 含义：恒为「上一次派出的语义审核看到的 `HEAD`」。
  - 首次全量：在正式派出首次全量审核的 8 组子代理**之前**，确认六个 JSON 已提交干净，取当时 `git rev-parse HEAD` 作为初始 `FIX_BASE` 写进 `ledger.md`（含滚动记录首条「初始 FIX_BASE = 首次全量 HEAD」）。
  - 准备期间不动：修复后准备本轮复审材料期间（跑默认机械检查、`diff`、`prep-rereview`、写 `findings.md`/`fix-notes.md`）保持 `FIX_BASE` 不变，所有 `--base` 都传这个值，使它覆盖一轮修复中的全部提交（而不是只比上一个中间提交）。
  - 滚动时机：**本轮复审正式派出时**或**降级全量正式派出时**（即真正向 `Agent` 工具发出该轮子代理调用的那一刻之前、六个 JSON 已提交干净的状态下），把 `FIX_BASE` 更新为当前 `HEAD` 并写进 `ledger.md` 的当前 `FIX_BASE` 与滚动记录。派 8 组全量（含降级全量与非首次全量）子代理正式派出时同样把 `FIX_BASE` 滚动/确认为当前 `HEAD`。
  - 基线读取失败或 JSON 解析失败：`diff`/`prep-rereview` 退 2，绝不当成空差异继续派单，按退 2 规则处理。
- 六个 JSON 的普通提交规则（用于首次全量前提交、复审前提交与任何需要保持 `HEAD` 与盘上六个 JSON 一致的时点）：
  - 先看 `git status --porcelain -- <六个JSON路径>`（可带 `--` 加六个文件路径或产出目录；为精确只提六个 JSON，用 `git -C <产出目录> status --porcelain -- <六个文件名逐个列出>`）。**有未提交改动才提交、不空提交**；`git add` 只显式加这六个 JSON 路径（不 `git add -A`、不把别的工程文件捎进去）。
  - 提交命令形如 `git -C <产出目录> commit -m "test: update six JSON specifications"`（或合适中文说明的固定前缀信息），**不 `--amend`、不 `git push`、不加 `--no-verify` 绕过钩子、不用 `git reset` 或 `git checkout` 丢弃修改**。若产出目录所在 git 仓库有预先约定提交规范则跟随。
  - 提交失败（含 pre-commit 钩子拒绝）：先删除临时材料目录（`ledger.md` 所在目录；若提交失败需要保留现场给用户看则报告里附上 `git status` 与钩子输出原文），停下向用户报告报错原文与当前 `git status` 状态，不重试绕过、不进入下一步。
  - 基线提交读取失败或解析失败（`diff`/`prep-rereview` 退 2）：不静默当空集，按子命令退 2 分流（删临时目录停下报告）。

### 3.4 `### 全量审核 N+1` 执行顺序

写进 `SKILL.md` 的编号步骤（1～12）：

1. **前置确认**：六个 JSON 已写到产出目录；git 前提为 `true`；`ledger.md` 与 `rules.txt` 已在临时材料目录（不在则按 3.1 先建）；按 3.1 跑默认机械检查（含选定 `--legacy-keyword`）到退 0。随后按「六个 JSON 的普通提交规则」确保六个 JSON 已提交干净（有未提交改动先普通提交，`git status --porcelain` 对六个 JSON 为空）。
2. **备料前记录当前阶段**：`ledger.md` 当前阶段写 `全量判据组`、触发场景写 `初次全量`/`降级全量`（复审转全量时写 `降级全量`）、当前提交号写最新 `HEAD`、`aggregate-reports` 写 `否`、整体审查是否已派回写 `未派`、8 组 `reconcile` 状态全部置 `否`。
3. **准备 `--baseline-diff`（组 8 可选基线）**：
   - **首次全量审核**（该测评方案在本技能下第一次跑全量审核，无上一轮语义审核基线）：**不传** `--baseline-diff`（brief 会写「未提供基线 diff（全量首轮或空树全量不因缺 diff 报不符合）」，与判据 `8.1-③c` 一致）。
   - **降级全量**：`prep-rereview` 退 3 时已按 `--base <旧 FIX_BASE>` 把 `<临时材料目录>/diff.json` 写好；直接复用该文件传 `--baseline-diff <临时材料目录>/diff.json`（不重跑 `prep-rereview`；若担心被覆盖也可先用 `diff` 按同一 `--base <FIX_BASE>` 重写到该路径，结果相同）。
   - **其它非首次全量**（如第 6 步外用户插入新需求改动触发全量且此前跑过语义审核）：先跑 `python scripts/check_docs.py diff <产出目录> --base <当前 FIX_BASE> --head HEAD --out <临时材料目录>/diff.json`（退 0 才往下；退 2 按退 2 规则删临时目录停下报告），再传 `--baseline-diff <临时材料目录>/diff.json`。
   - `diff` 子命令：`diff <产出目录> --base <提交> [--head <提交或工作区>] --out <文件>` 对两版六个 JSON 按 `id` 做结构化比较，把差异 JSON 写到 `--out`（含 `base_rev`、`empty_tree` 基线标注与按系列/字段/覆盖映射的变化集合）；`--head` 不给时比工作区，`--head HEAD` 比 `HEAD` 提交；`--base` 必填且基线提交读取失败或 JSON 解析失败退 2（不静默当空集），`--out` 写入失败退 2。`--out` 统一写 `<临时材料目录>/diff.json`，主控制不手改其内容。
4. **跑 `prep-review` 生成备料**：命令（不传 `--mech-report`）：
   ```bash
   python scripts/check_docs.py prep-review <产出目录> --out <临时材料目录> --basis <依据1> [--basis <依据2> ...] [--src <源码路径>]... [--user-summary <临时材料目录>/user-summary.md] [--baseline-diff <临时材料目录>/diff.json]
   ```
   每次 `prep-review` 都传同一组 `--basis`（至少一个）、按需 `--src` 与 `--user-summary`（这样 brief 内材料路径列表每次都完整）。退出码分流：
   - 退 0：生成 `shared.md`、`warn.txt`、`brief-1.md`…`brief-8.md`、`overall-brief.md`（附件已内嵌各 brief，不另出附件文件）；往下走第 5 步。
   - 退 2 且输出含 `机械检查未退 0`（`机械检查未退 0，未生成审核材料。`）：回到第 1 步机械检查修复到退 0（期间不派语义子代理），再重跑 `prep-review`；`FIX_BASE` 不变（尚未正式派单）。此循环终止条件为 `prep-review` 退 0；次数上限：不设（外部不可修复故障按出错归谁停下报告）。
   - 其它退 2（用法/输入/环境错、判据文件标题结构不符、`rules.txt` 缺失、参考文档缺失、`--src` 路径不存在、`--out` 在产出目录内等）：先删除临时材料目录，再停下向用户报告报错原文与所传路径证据，不自行绕过或改判据文件，不进入后续派单与第 7 步（`prep-review` 退 2 不属于 `requirements.md` `核心流程` 节里画的是默认机械检查退 2 的那一格，本条按需求「用法/输入/环境错退 2」与「出错处理」统一规定为清理后停下报告）。
5. **正式派出 8 组前清理旧报告、更新台账并固定/滚动 `FIX_BASE`**：
   - 先删除 `<临时材料目录>/report-1.md`…`report-8.md`、`report-overall.md`、`table-a.md`（存在才删，首次全量没有则不删；不删 `rules.txt`、`basis-*.txt`、`ledger.md` 与本轮 `diff.json`）。理由：`reconcile` 只按 `已核对条目` 键集合对账，若某组本轮漏写报告而上一轮同名 `report-N.md` 残留且应审键恰好相同，会被误判通过；先删旧报告后缺报告必退 1。
   - 首次全量：把第 1 步确认的 `HEAD` 写入 `FIX_BASE`（初始值），记滚动记录「首次全量派出前记录」。
   - 降级全量或其它非首次全量：此时把 `FIX_BASE` 滚动为当前 `HEAD`（全量审核看到的是当前已提交的六个 JSON）。
   - 当前阶段写 `全量判据组`，8 组记为「已派待回」、各报告绝对路径写入台账，保存 `ledger.md`。
6. **同一条消息并行直派 8 个判据组子代理**：用 `Agent` 工具，`subagent_type: "general-purpose"`、`model: "sonnet"`，8 个调用放在同一条消息里并行发出，全部直接由主控制派出。每个子代理 `prompt` 用以下模板（只替换 `N` 与两个绝对路径；组 6 提示里保留组 6 键样例，所有组模板文字统一用「键格式照 brief 应审清单原样」一句覆盖）：
   ```text
   你是 test-case-design 第 N 判据组的独立审核子代理。
   1. 用 Read 完整读取审核 brief：<临时材料目录>/brief-N.md（写绝对路径）。brief 内含总则与本组判据原文、## reconcile 应审键清单、各判据适用子清单、材料绝对路径与本组专属附件。
   2. 只对 brief 的「## reconcile 应审键清单」内对象出不符合块（为判断清单内对象可按 brief 附件与材料阅读关联上下文；不得对清单外对象另开不符合块）。严格遵守 brief 的只读与工具硬边界：只用 Read/Grep/Glob 读指定材料；不改六个 JSON、不改 git 状态、不建临时文件、不执行被测程序、不运行临时脚本、不派子代理；不查不报 check_docs.py --rules 列出的机械项，不重算覆盖率 T/N/C。附件已提供的事实优先读附件。
   3. 把完整报告用 Write 写到：<临时材料目录>/report-N.md（写绝对路径，这是你唯一允许写的文件）。格式严格按 brief 中的「## 总则」：有不符合项按七行固定标签块（- 判据 / - 条目 / - 覆盖项 / - 字段 / - 问题与依据 / - 改法要点 / - 关联条目，可空栏冒号后留空）逐块写，无不符合项写一行「判据核对通过」；文件末尾写独立一行「## 已核对条目」，其后每行写一个你实际逐项核对完的对账键（照 brief 的「## reconcile 应审键清单」键格式写原文：组 6 为 TC-<n>|TCOV-<m> 半角竖线对键，其余组为完整带前缀编号；不加列表符号、括号说明或表格）。整个报告文件只出现这一个「## 已核对条目」标题。
   4. 完成后只向主控制回复三行：结论（通过 或 有不符合项）、不符合项条数（整数）、报告文件绝对路径。不要在回复里贴报告全文。
   ```
7. **收齐 8 组返回并更新台账**：8 组都返回后才进入对账（未收齐前主控制不改六个 JSON——全量 8 组审核期间主控制同样不改六个 JSON，避免子代理读到不同版本；只有等收齐后统一分拣时才改）。收到一组返回更新 `ledger.md` 该组报告路径与状态；忽略已经推进后迟到的重复回调（只对当前确实派出且在等的那一轮回调做处理）。
   - **子代理返回后的统一判定入口（子代理正常返回与「子代理无效返回或环境错误」的唯一分界）**：Agent 调用正常完成并返回最终消息时（哪怕回复缺三行结论、自报「通过」或自报未完成），一律不以回复文本判成败，直接进第 8 步跑 `reconcile` 判定——报告文件已写出且对账过就继续；缺报告文件、缺 `## 已核对条目` 段或键差集非空都会使该组 `reconcile` 退 1，按第 8 步退 1 分支整组重派。只有 Agent 工具/运行环境层失败（Agent 工具调用本身报错、子代理进程异常终止或运行环境错误导致该次任务未能正常完成返回最终消息）才判「子代理无效返回或环境错误」：删除临时材料目录，停下向用户汇报报错原文与所涉路径，不自动重派、不进入第 7 步（对应 `requirements.md` `异常结果` 节 `子代理无效返回或环境错误` 行）。
8. **跑 `reconcile` 对账（8 组）**：
   ```bash
   python scripts/check_docs.py reconcile --out <临时材料目录>
   ```
   `reconcile` 按各 brief 的 `## reconcile 应审键清单` 与对应 `report-N.md` 末尾 `## 已核对条目` 做完整字符串集合差集（多报也算不一致），整体审查不在其中。退出码分支：
   - 退 0（全部通过）：在 `ledger.md` 把组 1～8 `reconcile` 都记 `是`，往下走第 9 步。
   - 退 1（缺报告文件、缺 `## 已核对条目` 段或应审与已核对缺/多不一致，含子代理正常返回但未写出报告文件的情形）：判未过组「审核未完成」；在 `ledger.md` 记 `否` 与失败摘要。对该轮未过组**整组重派**：新派 1 个对应组子代理（`general-purpose`、`model: "sonnet"`），`prompt` 用第 6 步模板并加一段「上一轮报告未通过对账，原因：<reconcile 失败行原文>。请完整重审本组应审清单并重写覆盖 <report-N.md 绝对路径>，保证文件末尾只有一个 `## 已核对条目` 段且覆盖全部应审键、不多报清单外键」，随后重跑 `reconcile --out <临时材料目录>`。循环直到 8 组全部退 0；终止条件：8 组 `reconcile` 全退 0；次数上限：不设（每次只针对未过组重派，已通过组不重派，但注意：若只重派未过组、其它组 `report-N.md` 未变，`reconcile` 默认模式每次核全部 8 对，已通过组会继续通过）。循环期间主控制不改六个 JSON。
   - 退 2（用法/输入/环境错，如 `--out` 目录不存在、brief 缺应审段、报告 `## 已核对条目` 段重复）：先删临时材料目录，停下向用户报告报错原文（不降级跳过对账、不拿未对账报告往下走）。
9. **跑 `aggregate-reports` 生成表 A 与未结构化解析附注**：
   ```bash
   python scripts/check_docs.py aggregate-reports --out <临时材料目录>
   ```
   - 退 0：生成 `<临时材料目录>/table-a.md`（内容只有两部分：多组共指表 A，以及「## 未结构化解析」附注——解析失败或缺标准标签的条目在附注单列并标「未结构化解析」。跨条目全量一行总览表与高相关簇表由 `prep-review` 写在 `shared.md`，不在 `table-a.md`）。更新 `ledger.md` 的 `aggregate-reports` 为 `是`。
   - 首次退 2（`aggregate-reports` 内部 `_reconcile_pairs` 有未过对账或有对账输入错、报告读取失败、写 `table-a.md` 失败时都退 2，故先用 `reconcile` 分流）：先跑一次 `reconcile --out <临时材料目录>` 核实，按它的退出码走——① `reconcile` 退 2（对账输入/用法/环境错，如 brief 缺应审段、报告出现两个 `## 已核对条目` 段）：删临时材料目录停下报告用户；② `reconcile` 退 1（有未过组）：按第 8 步对未过组整组重派并循环重跑 `reconcile` 直到 8 组退 0（该补齐循环终止条件为 8 组 `reconcile` 退 0、次数上限不设，期间不改六个 JSON），随后只重跑一次 `aggregate-reports`；③ `reconcile` 已退 0（聚合前对账其实已过，属读文件/写文件等失败）：直接只重跑一次 `aggregate-reports`。这唯一一次重跑的 `aggregate-reports` 退 0 则更新 `ledger.md` 的 `aggregate-reports` 为 `是` 并继续第 10 步；仍退 2 则删除临时材料目录停下报告用户，不派整体审查（`aggregate-reports` 本身不做循环重试，只重跑这一次）。
10. **派 1 个整体审查子代理**：更新 `ledger.md`（当前阶段 `整体审查`、整体审查 `已派未回`）后，用 `Agent` 工具 `subagent_type: "general-purpose"`、`model: "sonnet"` 派 1 个新子代理；它与 8 组平级、互不隶属，不接收主控制改写的汇总，不由它派发、汇总或筛选各组报告。`prompt` 模板：
    ```text
    你是 test-case-design 的整体审查独立子代理，与 8 个判据组平级、互不隶属。
    1. 用 Read 完整读取整体审查 brief：<临时材料目录>/overall-brief.md（绝对路径）。brief 内含「## 总则」与「## 整体审查判据」（O.1 第①②③类）、材料绝对路径与只读硬边界。brief 中列出的 <临时材料目录>/table-a.md 已由 aggregate-reports 生成，report-1.md 至 report-8.md 也已生成，按 brief 给出的绝对路径只读使用。
    2. 只审 O.1 的三类：① 表 A 中同一条目被两组及以上报出且要求或改法逻辑上不能同时成立的冲突（不把「A 报 B 未报」当冲突，不重裁单组误报）；② 相同或依据不可区分输入与前置下跨条目 expected 直接矛盾（正常边界/等价类分支差异豁免）；③ 根因无法归入 1～8 组具体判据的整套级失效（严禁汇总、合并或换宏观措辞复述各组已报发现）。不报机械项，不重算覆盖率。
    3. 严格遵守只读与工具硬边界：只用 Read/Grep/Glob 读指定材料；不改六个 JSON、不改 git 状态、不建临时文件、不执行被测程序或临时脚本、不派子代理。你也不汇总各组原始报告、不替主控制筛选删改它们（主控制会自己读全部原始报告）。
    4. 把完整报告用 Write 写到：<临时材料目录>/report-overall.md（绝对路径，唯一允许写的文件）。有不符合项用七行固定不符合块（判据填 O.1，第②类关联条目写另一冲突 TC 编号），无不符合项写一行「判据核对通过」，并写明核对过的聚合表行/对照簇范围；不写「## 已核对条目」（不进 reconcile）。
    5. 完成后只向主控制回复三行：结论（通过 或 有不符合项）、不符合项条数（整数）、报告文件绝对路径。不要贴报告全文。
    ```
    整体审查运行期间主控制不改六个 JSON。整体审查不进 `reconcile`（不要求写 `## 已核对条目`），其返回后判定规则固定为：Agent 调用正常完成并返回最终消息时，主控制核对 `<临时材料目录>/report-overall.md` 已写出、非空且可读——满足则更新 `ledger.md`（整体审查写 `已回（绝对路径）`）并进第 11 步；正常返回但 `report-overall.md` 未写出、为空或不可读，属「子代理无效返回」，不自动重派，删临时材料目录停下报告用户，不进入第 7 步。若 Agent 工具/运行环境层失败（Agent 工具调用报错、子代理进程异常终止未正常返回最终消息），判「子代理无效返回或环境错误」，同样删临时材料目录停下报告用户，不进入第 7 步。
11. **进入统一核实分拣**：8 组已过 `reconcile` 且整体审查已返回，主控制把 `report-1.md`…`report-8.md`、`report-overall.md`、`table-a.md`（含未结构化解析附注）一起读入核实（见 `### 统一核实分拣`）。`prep-review`/`prep-rereview`/`diff` 都不写 `report-*.md`，报告只由各子代理写。

### 3.5 `### 统一核实分拣`

写进 `SKILL.md` 的规则：

- 时机与输入：主控制收齐全量（或降级全量）全部报告与 `table-a.md` 后统一处理，或每轮复审返回并通过对账后处理复审报告。逐条核实，不盲改；子代理之间互不替对方筛报告，整体审查也不替主控制筛报告。
- 每条不符合项分两类处理：
  1. **属实**（违反判据或确有依据支撑）：按问题所属回对应步骤改 JSON——用例字段/预期/前置回第 4 步、规程/数据/环境回第 5 步（`Test Case Specification.json` / `Test Procedure Specification.json` / `Test Data Requirements.json` / `Test Environment Requirements.json`）、覆盖项定义或不可行标注回第 3 步、模型结构回第 2 步；同步把待办清单回去那步重新标为正在做，改完把第 6 步标回正在做。改完立即写盘到对应 JSON。补了哪些、剔了哪些（不可行）、凭什么写进新增 `DEC`（只往后取号追加，`model_decisions` 既有条目一字不改，旧 `DEC` 错了用 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 起头新条目）。
     - `DEC.step`：第 6 步复查触发的补用例、补覆盖项、判不可行统一记 `第 6 步`；只有改第 0～5 步自身决定主题才写所改主题步号。
     - 必记 `DEC` 的情形：① 属实回改补/改/判不可行的记录（误报未采纳不记 `DEC`）；② `review-criteria.md` 组 2 保留豁免规则要求的保留理由 `DEC`（对确有必要保留的附带动作/无关动作：写一条 `DEC` 点名对应 `TC` 编号与保留对象，说明非留不可且理由锚定测试依据或测试必要性；属用户拍板事项时经用户确认记入 `user_decisions`，不用模型自写 `model_decisions` 给违背依据的加严发豁免）；③ `4.3` 依据含糊需用户拍板的口径：退回用户确认后记入 `user_decisions`（`source` 为 `用户给的`）；④ 主控制或用户确需整条废弃某条 `TC` 时（`2.2` 允许的改法）：同步清理 `coverage_map` 中相关 `tc_refs` 与所有 `procedures[].ordered_tc_refs`（并清理其它指向它的结构化引用如 `pre_tc_refs`，不留孤儿 `TC` 或悬空引用），并在新增 `DEC` 写明废弃原因与清理结果；被删 `TC` 编号空号保留不回收、不再发出（空号不触发机械错），新补的用例用 `issue` 取新号；`Decision Basis.json` 整份豁免文本编号必须在当前 JSON 有定义的机械检查（`requirements.md` 引用豁免与订正链行），所以在 `DEC` 里写旧 `TC-n` 说明订正/废弃不会触发悬空引用机械错，但 `DEC` 自身 `id` 格式与连号照查。
  2. **误报或越层**（判据没要求、超范围、属 `--rules` 机械项或事实判断不成立）：不改 JSON；写明未采纳理由（写进 `fix-notes.md` 并在给用户的汇报里给出未采纳条数与理由概述），**不记 `DEC`**（对齐旧口径精神与新需求：误报不污染决策依据，且复审通过 `fix-notes.md` 独立复核理由）。**未采纳条目仍列入上轮不符合项清单 `findings.md`**（原不符合块照列），交下一轮复审独立复核理由。
- 组 5 `5.4`/`5.2`、组 8 等特殊改法约束遵守 `review-criteria.md` 判据改法红线（例如组 4 依据含糊退用户确认或记 `user_decisions`，不能靠 `model_decisions` 自证用户拍板；不可行撤销需同步补挂 `TC` 或恢复覆盖，主控制改完跑机械检查 100% 两层硬查保证 `T`/`N`/`coverage_map` 一致）。

### 3.6 `### 复审循环与降级全量`

写进 `SKILL.md` 的内容（编号步骤 + 分支表）：

1. **什么时候进复审准备，什么时候直接过**：
   - 本轮审核（首次全量、或一轮复审回来）若**子代理报告的不符合项合计为 0**（全量：8 组报告与整体审查报告均无不符合块，且 `table-a.md` 无待处理附注问题；复审：报告 `## 新引入问题与波及核对不符合项` 为「无」且 `## 上轮不符合项复核` 每条都是 `已解决` 或 `已解决（未采纳理由成立）`），并且最后一次机械检查退 0、此后未改六个 JSON → 审核循环干净结束，走 `完成判据、汇报、清理与恢复`（全量 0 不符合项直接过，不派复审）。
   - 只要上一轮审核报出了不符合项（含全部判为误报未采纳的情形——误报未采纳项要交复审独立复核理由），或复审报告存在 `未解决` 项或新不符合块 → 进入下面修复与复审准备流程。**例外**：若上一轮是**复审报告**且本轮没有任何新改动（例如误报复核后又未改文件）——仍按「有上轮不符合项清单就派复审」走，因为误报未采纳项本来就需要一次复审独立复核；复审子代理若同意理由成立会写 `已解决（未采纳理由成立）`，下一轮即干净结束。
     - 检查死循环可能：若复审对同一个误报理由连续判「未解决」（理由不成立）→ 主控制收到 `未解决` 说明复审不认可该未采纳理由，不能无限重复写同一句理由：主控制应重新评估该条（复审给了证据后多半确有问题）——属实就改 JSON 修掉（之后 `findings.md` 里它转为已修项）；若主控制再次核对依据后仍认定是误报，把复审指出的新证据与复核反驳依据写进 `fix-notes.md` 交再下一轮独立复核（每次新派子代理）。循环没有次数上限，正常会收敛到「改对」或「理由成立」；若主控制判断分歧无法消解、涉及需求口径拍板（如依据含糊或加严取舍），按 `异常处理.md` 与开工原则请用户裁决（用户拍板记入 `user_decisions` 后改 JSON），不空转。把这条写进 `SKILL.md`，体现无次数上限不等于机械复读。
2. **循环内每一轮修复与送审准备**（按顺序执行）：
   - 步骤 A：把 `ledger.md` 当前阶段改为修复说明（写 `机械检查`），按 `统一核实分拣` 结果完成 JSON 回改（无属实改动而只有误报未采纳时，JSON 可不变；若已有未提交 JSON 改动照常按下面提交规则处理）。待办清单按回走更新。
   - 步骤 B：跑默认机械检查（含本次选定的 `--legacy-keyword`，如有）到**退 0**；有机械错修到退 0（循环终止条件退 0、次数上限不设；默认机械退 2 删临时目录停下报告）。此后准备复审材料期间不再改六个 JSON（若再改必须重跑机械检查到退 0 并重新普通提交）。
   - 步骤 C：按「六个 JSON 的普通提交规则」提交：有未提交的六个 JSON 改动才普通提交，不空提交、不 `--amend`、不 `push`、不加 `--no-verify`；提交失败先删临时材料目录再停下报告用户。提交后用 `git rev-parse HEAD` 更新 `ledger.md` 的当前提交号。
   - 步骤 D：写两个文件（UTF-8，用 Write 覆盖写，供本轮备料用）：
     - `<临时材料目录>/findings.md`：**上轮不符合项清单**。逐条列出上一轮审核进入处理清单的全部不符合项（含误报未采纳项）：能拿到原不符合块的按 `review-criteria.md` 总则七行块原样抄录（七行标签 `- 判据`、`- 条目`、`- 覆盖项`、`- 字段`、`- 问题与依据`、`- 改法要点`、`- 关联条目` 齐全，可空栏冒号后留空），来自未结构化附注且核实属实的按同一七行块格式整理；块间空一行。误报未采纳项也照原块写进清单（脚本从 `findings.md` 全文提取内建编号参与 `S` 计算，所以相关条目编号与关联编号要写在 `findings.md` 里；`findings.md` 不写 `## 已核对条目` 段）。
     - `<临时材料目录>/fix-notes.md`：主控制逐条处理说明（按 `findings.md` 条目顺序）：属实已改的写清改了哪个 JSON 哪个字段/条目、怎么改、新增了哪些 `DEC` 号；误报未采纳的写明「未采纳」、具体未采纳理由与依据位置（供复审独立复核）；另简述本轮其它同步改动（如有）。此文件写给人/模型读，脚本只校验其存在且可读 UTF-8、不抽编号。
   - 步骤 E：确认 `rules.txt` 在 `<临时材料目录>/rules.txt`（在；万一被外部删掉，重跑 `check_docs.py --rules` 写回后再继续——这是修复缺失前置而非忽略报错）。**确认当前 `FIX_BASE` 与 `ledger.md` 一致，且在 `prep-rereview` 阶段保持不滚动**。
   - 步骤 F：先删除 `<临时材料目录>/rereview-brief.md`（若存在；脚本退 3 时不写也不删它，先删可彻底防拿上一轮残留 brief 派复审）。再跑 `prep-rereview`（`--findings` 与 `--fix-notes` 不传，默认读 `<out>/findings.md` 与 `<out>/fix-notes.md`，少传参数避免路径不一致；`--basis`、`--src`、`--user-summary` 与全量备料保持同一套）：
     ```bash
     python scripts/check_docs.py prep-rereview <产出目录> --base <当前FIX_BASE> --out <临时材料目录> --basis <依据1> [--basis <依据2> ...] [--src <源码路径>]... [--user-summary <临时材料目录>/user-summary.md]
     ```
     三条退出分支（核心分流表）：
     - **退 0**（未命中降级全量）：已生成 `<临时材料目录>/diff.json`（按 `--base FIX_BASE` 比 `HEAD` 算，覆盖本轮修复全部提交）与 `<临时材料目录>/rereview-brief.md`（含判据读取说明、材料路径、`## reconcile 应审键清单` 即 `S` 纯列表、changed_fields 差异表、跨条目上下文表、改动锚点口径对照附表）。进入下面第 3 步「派复审子代理」。若 `S` 为空（`## reconcile 应审键清单` 下只有空列表标记 `（无）`）：`prep-rereview` 仍退 0，照常派复审子代理复核上轮不符合项并写四段报告；`reconcile` 对 `S` 为空时按空集对账（已核对段为空段或单行 `（无）` 均按空集解析），`reconcile` 退 0 后仍须看报告前两段判全部 `已解决` 且无新不符合项才算干净。
     - **退 3**（命中降级全量触发器）：stdout 首行 `reroute_to_full: true`、次行 `命中原因：`、随后逐条 `- <原因>`；脚本已写 `<临时材料目录>/diff.json`（`--base FIX_BASE` 对 `HEAD` 的差异）但**不生成（也不覆盖）`rereview-brief.md`**。主控制处理：
       1. 把全部命中原因与 `reroute_to_full: true` 逐条抄进 `ledger.md` 的「降级全量记录及命中原因」；本轮尚未派复审，不增加「已进行的复审次数」，不滚动 `FIX_BASE`。
       2. 判定触发器（写进 `SKILL.md` 供主控制理解为什么转全量，数值由脚本判）：① `common_preconditions` 变化；② 任一 `TM.model_form` 变化；③ `S` 内当前 TC 条数大于 `min(20, ceil(0.25 × N_TC))`（`N_TC` 为当前 TC 总数）。命中任一即转全量。
       3. 不派复审子代理、不读旧 `rereview-brief.md` 派单；改走 `### 全量审核 N+1` 全流程（触发场景记 `降级全量`；把上一步已生成并按当前 `FIX_BASE` 重算/已有的 `diff.json` 作为 `--baseline-diff` 传给 `prep-review`；`prep-review` 前要按 `全量审核 N+1` 规则删除旧 `report-1..8.md`/`report-overall.md`/`table-a.md`，**不要删 `diff.json`**，因为它正是 `--baseline-diff` 的输入！）。降级全量正式派出 8 组时 `FIX_BASE` 滚动为当前 `HEAD` 并记台账。降级全量回来后走全量统一分拣与循环规则（不脱离审核循环）：全量报 0 不符合项则干净过；报不符合项则核实处理、机械零错、普通提交后再走本轮 `prep-rereview` 判复审/降级。
     - **退 2**（用法/输入/环境错，如基线提交读不到或 JSON 解析失败、`rules.txt` 缺、`basis`/`findings`/`fix-notes` 缺失或不可读）：删除临时材料目录（若已建），停下向用户报告报错原文与参数，不把基线当空集、不跳过复审直接进第 7 步。

3. **派复审子代理（`prep-rereview` 退 0 分支）**：
   - 派单前准备：先删除 `<临时材料目录>/report-rereview.md`（若存在，防旧报告残留）；在 `ledger.md` 把当前阶段写 `第 N+1 次复审`、触发场景写 `复审`、`已进行的复审次数` 加 1（本次第几次）、该轮报告路径记 `<临时材料目录>/report-rereview.md` 绝对路径、复审 `reconcile` 记 `否`、未解决项计数更新；**正式派出这一刻滚动 `FIX_BASE` 为当前 `HEAD`**（写当前 `FIX_BASE` 字段与滚动记录：`旧 FIX_BASE → 新 HEAD，第 N 次复审正式派出`），更新当前提交号。`ledger.md` 先写盘。
   - 用 `Agent` 工具 `subagent_type: "general-purpose"`、`model: "sonnet"` 每次新派 **1 个**复审子代理，`prompt` 模板：
     ```text
     你是 test-case-design 的复审独立子代理（本次新派，不继承此前审核会话）。
     1. 用 Read 完整读取复审 brief：<临时材料目录>/rereview-brief.md（绝对路径）。brief 内含判据读取说明、材料绝对路径、## reconcile 应审键清单（即复审范围 S）、changed_fields 差异表、跨条目上下文表与改动锚点口径对照附表。
     2. 按 brief 的判据读取说明，读取判据文件 <技能包 references/review-criteria.md 的绝对路径> 的「## 总则」、判据组 1 至判据组 8 各节与「## 复审判据与报告格式」节（「## 整体审查判据」节不用于复审）。限范围不限判据：只对 S 内对象应用 1～8 组中适用于该对象类型的全部判据；逐条复核 findings 清单中的上轮不符合项是否已解决（误报未采纳项独立复核 fix-notes 中的未采纳理由），并对照改动锚点口径对照附表做 R.1-口径 窄核对（判据填 R.1-口径 报在本轮改动 TC 上、关联条目写对照旧 TC）。旧 TC 不进 S、不进已核对条目。机械项一律不查不报，不重算覆盖率。
     3. 严格遵守工具硬边界：只用 Read/Grep/Glob 读 brief 与判据列出的材料；不改六个 JSON、不改 git 状态、不建临时文件、不执行被测程序或临时验证脚本、不派子代理。
     4. 用 Write 把完整复审报告写到：<临时材料目录>/report-rereview.md（绝对路径，唯一允许写的文件）。严格按「## 复审判据与报告格式」依次写四段：「## 上轮不符合项复核」（逐条写 已解决 / 已解决（未采纳理由成立） / 未解决 及证据）、「## 新引入问题与波及核对不符合项」（七行固定不符合块，无则写「无」）、「## 范围外观察」（每条写位置与观察事实、不按不符合块格式，无则写「无」）、最后一行独立标题「## 已核对条目」（其后每行一个 S 内完整编号，不带列表符号与说明，须覆盖 S 全集；整个文件只此一个「## 已核对条目」标题）。
     5. 完成后只向主控制回复三行：结论（通过 或 有不符合项/未解决）、未解决与新不符合项合计条数（整数）、报告文件绝对路径。不要贴报告全文。
     ```
   - 复审期间主控制不改六个 JSON。复审子代理返回后走与全量一致的分界规则：Agent 调用正常完成并返回最终消息时，不以回复文本判成败，直接走下面对账分支——`report-rereview.md` 未写出、缺 `## 已核对条目` 段或 `S` 差集非空都会使单对 `reconcile` 退 1，按退 1 整轮重派处理。只有 Agent 工具/运行环境层失败（Agent 工具调用报错、子代理进程异常终止未正常返回最终消息）才判「子代理无效返回或环境错误」：删临时材料目录停下报告用户，不自动重派、不进入第 7 步。

4. **复审对账与结果判读**（复审回来两步都过才算干净）：
   - 第一步对账：`python scripts/check_docs.py reconcile --out <临时材料目录> --brief <临时材料目录>/rereview-brief.md --report <临时材料目录>/report-rereview.md`（**注意 `--out` 即使单对模式也必填**，`--brief` 与 `--report` 必须同时给出）。它只对 brief 中 `S` 键集合与报告末尾 `## 已核对条目` 键集合做差集（不读前两段判通过）：
     - 退 0：`S` 对账通过，更新台账复审 `reconcile` 为 `是`，进第二步判读。
     - 退 1（缺 `report-rereview.md` 文件/缺 `## 已核对条目` 段/`S` 差集非空）：判本轮复审未完成，补派重派同一轮审核——新派 1 个复审子代理整轮重派（同复审模板，prompt 末尾附本轮 `reconcile` 失败行原文，要求完整覆盖重写 `report-rereview.md` 且只含一个末尾 `## 已核对条目` 段并覆盖 `S` 全集）。补派重派同一轮审核期间：`FIX_BASE` 不滚动（保持本轮首次派出时已滚到的 `HEAD`，因为本轮 `rereview-brief.md` 与 `diff.json` 按它生成，补派只是补齐同一份审核）、六个 JSON 不改、「已进行的复审次数」不重复累加（计数只在每次完整新一轮复审首次派出时加 1）。重跑同一 `reconcile` 命令直到退 0；终止条件：复审 `reconcile` 退 0；次数上限：不设。
     - 退 2：先删临时材料目录，停下向用户报告报错原文。
   - 第二步主控制读报告内容判干净（`reconcile` 不做这步）：
     - 读 `## 上轮不符合项复核`：每条结论是否都是 `已解决` 或 `已解决（未采纳理由成立）`（`已解决` 涵盖改对与误报理由成立两种）。
     - 读 `## 新引入问题与波及核对不符合项`：是否为「无」/无不符合块。
     - 同时确认机械检查最后一次运行为退 0 且此后未改六个 JSON（期间若因顺手修范围外观察改过 JSON，重跑机械到退 0 并普通提交后需再走一轮复审，不能直接沿用旧复审结论——见范围外观察处理）。
     - `## 范围外观察` 段：不计入未解决项或新不符合项，不影响本轮复审是否通过，`reconcile` 也不对账；主控制仍要逐条核实并在汇报中向用户交代：① 属于本次修复 diff 直接引起或直接相关的，可顺手修掉——改后重跑机械检查到零错、按普通提交规则提交六个 JSON，**并再派一轮复审**（不能修完直接进第 7 步）；② 属于未改动条目的新问题，不在复审里扩范围修，写进给用户的汇报（说明用户要处理可按全量审核另走一轮）。
   - **循环去向**：
     - 干净（上轮不符合项全部 `已解决`（含理由成立）+ 无新引入/波及不符合项 + 复审 `reconcile` 退 0 + 机械检查退 0 且此后未改 JSON）：进入第 6 步完成判据核对，随后进第 7 步。
     - 不干净（存在 `未解决` 或新引入/波及不符合块）：把本轮 `report-rereview.md` 中 `## 新引入问题与波及核对不符合项` 的不符合块与上轮仍未解决项合并作为新的「上轮不符合项清单」，回到本小节第 2 步「循环内每一轮修复与送审准备」步骤 A 继续主控制核实修改（含顺手修的范围外项若有也一并进入新一轮修复记录）；若复审上一轮报的全是误报类争议项但主控制仍判误报，也照新清单写 `findings.md`/`fix-notes.md` 派下一轮（每次新派 1 个复审子代理）。终止条件：某一轮复审满足上述「干净」全部条件；次数上限：**不设**（依据 `requirements.md` `复审循环` 行）。同时每轮都先经 `prep-rereview` 判降级全量触发器，命中退 3 就转全量 N+1，转全量不脱离循环。

### 3.7 `### 循环终止条件与次数上限`

在 `SKILL.md` 放一张汇总表（让主模型一眼看到没有任何次数硬上限，又知道每个循环什么时候停）：

| 循环 | 每轮做什么 | 终止条件 | 次数上限 |
|:---|:---|:---|:---|
| 机械检查修复循环 | 按 `check_docs.py` 报告改六个 JSON 后重跑默认检查 | 退出码 0（`warn` 不挡） | 不设（出现主控制修不动的脚本/环境故障时按出错归谁停下报告） |
| 全量组对账补齐循环 | 对 `reconcile` 未过组整组重派并再跑 `reconcile --out` | 8 组全部退 0 | 不设 |
| 复审/全量审核主循环 | 核实分拣 → 修 JSON/写理由 → 机械零错 → 普通提交 → `prep-rereview`（退 3 转全量，退 0 派复审）→ 对账与判读 | 全量 0 不符合项直接过；或复审全部 `已解决`（含理由成立）、无新不符合项、`reconcile` 退 0 且机械退 0 此后未改 | 不设（需求明确不设复审循环次数上限；不设 Minor 分级） |
| 复审对账补齐循环 | 复审 `reconcile` 单对退 1 时整轮重派重写报告 | 复审 `reconcile` 退 0 | 不设 |
| 范围外观察顺手修循环 | 修本次 diff 直接相关的范围外观察 → 机械零错 → 普通提交 → 再派一轮复审 | 修后再派复审并达到复审干净条件 | 不设 |
| 设计步骤回走循环 | 第 2～7 步或第 6 步发现第 0～5 步某项产出需改：把待办清单回去那步重新标为正在做 → 回该步改 JSON 并按生产端规则记/订正 `DEC` → 顺序向下更新所有受影响步骤的 JSON → 重进第 6 步 | 回去那步及之后所有受影响步骤的 JSON 已写入产出目录且默认机械检查退 0；若由第 6 步审核触发回走，还须走到第 6 步 5 条完成判据全部满足 | 不设（出现修不动的外部环境故障时停下报告） |
| 已有用例入口补缺循环 | 按 `coverage_map` 与两层 100% 差距补模型、覆盖项、用例与规程/数据/环境对应项并挂接引用 | 六个 JSON 齐全、引用完整且默认机械检查退 0（随后进第 6 步审核，第 6 步内部各循环按本表其它行终止条件结束） | 不设 |

并写明（「写明」后引号内为写进 `SKILL.md` 的成品原文）：「上述所有循环均不设次数上限，各自跑到表列终止条件为止；循环的外部中断只有前提、环境或输入硬错误按报错分流停下报告用户，以及需要用户拍板口径时请用户确认后继续。」（旧流程各条次数硬上限只在本设计 5.1 节说明废弃，成品里不写那些旧上限原句。）

### 3.8 `### 临时材料目录文件清单`

写进 `SKILL.md` 的表（对齐 `requirements.md` 第 61、62 行，并标明每个文件谁生成）：

| 文件名 | 扩展名依据 | 生成者 | 何时有 |
|:---|:---|:---|:---|
| `ledger.md` | `.md` 台账文档 | 主控制写 | 每次审核必有 |
| `rules.txt` | `.txt` 原样输出 | 主控制跑 `check_docs.py --rules` 把 stdout 写入 | 每次审核必有（`prep-review`/`prep-rereview` 前置） |
| `shared.md` | `.md` 材料文档 | `prep-review` 生成 | 每次全量必有（共享对照：六 JSON 与依据路径、硬边界、TC↔TCOV↔模型元素展开与反向映射、TC 宿主 TP 与位次、`common_preconditions` 原文与 `pre_tc_refs` 闭包摘要、跨条目全量一行总览表、高相关簇表等，以脚本实际内容为准） |
| `warn.txt` | `.txt` 提示输出 | `prep-review` 生成（从机械报告抽 `warn`） | 每次全量必有 |
| `brief-1.md`…`brief-8.md` | `.md` 材料文档 | `prep-review` 生成（判据节原文、应审键清单、适用子清单、材料路径、内嵌专属附件，不另出附件文件） | 每次全量必有 |
| `report-1.md`…`report-8.md` | `.md` 报告文档 | 8 个判据组子代理各写一份 | 全量派出后有 |
| `table-a.md` | `.md` 聚合文档 | `aggregate-reports` 生成（多组共指表 A 与「## 未结构化解析」附注，不含总览表与高相关簇表） | 全量 8 组过对账后生成，供整体审查 |
| `overall-brief.md` | `.md` 材料文档 | `prep-review` 生成 | 每次全量必有（`table-a.md` 路径在 brief 内，文件于聚合后存在） |
| `report-overall.md` | `.md` 报告文档 | 整体审查子代理写 | 整体审查返回后有 |
| `findings.md` | `.md` 清单文档 | 主控制写（上轮不符合项七行块清单，含误报未采纳项） | 复审轮追加（含触发复审前的准备轮） |
| `fix-notes.md` | `.md` 说明文档 | 主控制写（逐条修复说明与未采纳理由） | 复审轮追加 |
| `diff.json` | `.json` 机器格式 | `prep-rereview` 写（退 0 与退 3 都写）；非首次非降级全量也可由 `diff` 命令写 | 复审轮每次按 `--base <FIX_BASE>` 重算；全量轮给组 8 的基线 diff 也用它（放本目录） |
| `rereview-brief.md` | `.md` 材料文档 | `prep-rereview` 退 0 时写（含 `S` 纯列表、判据说明、差异表、上下文表、改动锚点口径对照附表）；退 3 不写 | 进入复审派出时必有（注意退 3 时可能有上一轮旧文件残留，靠「退 3 绝不派复审」与主控制只在退 0 分支读它防误用） |
| `report-rereview.md` | `.md` 报告文档 | 复审子代理写 | 每轮复审派出后有 |
| `basis-<序号>.txt` | `.txt` 原样依据 | 主控制把用户纯文本依据原样写入 | 按需（第 0 步收到纯文本依据即可先落盘） |
| `user-summary.md` | `.md` 摘要文档 | 主控制写（用户关键输入/裁决摘要），传给 `--user-summary` | 按需 |

并写「不放进本目录」清单（`requirements.md` 第 61 行）：`mech-report.txt`/`mech-report.json`（脚本内部临时文件自建自删，主控制若另存也放系统临时目录别处用完即删）、`names` 输出（直接读 stdout，不传 `--out` 落盘到本目录）、原始 diff 文本（按需才留，且留也只放系统临时目录别处，用完删；复审用的结构化 `diff.json` 是上述规定放进本目录的例外）。扩展名规则：原样输出与机器格式用 `.txt`/`.json`（`rules.txt`、`warn.txt`、`basis-<序号>.txt`、`diff.json`），其余人/模型读的文档与材料一律 `.md`。

补一条关于旧 `rereview-brief.md` 的必做防呆：主控制每次跑 `prep-rereview` **之前**，若 `<临时材料目录>/rereview-brief.md` 已存在（上一轮留下的）先删除它！这样若本轮 `prep-rereview` 退 3，目录里根本没有旧 `rereview-brief.md`，从物理上杜绝拿旧 brief 派复审的可能（`prep-rereview` 退 3 本来就不触碰 `rereview-brief.md`，提前删掉旧文件后未命中时它退 0 会重新生成）。写进 `SKILL.md` 步骤 F 前置：`跑 prep-rereview 前先删除旧的 rereview-brief.md（若存在）`；同理复审前删旧 `report-rereview.md`，保证目录里不会残留上一轮的旧 brief。

### 3.9 `### 完成判据、汇报、清理与恢复`

写进 `SKILL.md` 的四块：

1. **第 6 步完成判据**（进入第 7 步前逐条核对，5 条全满足，对齐 `requirements.md` `待办清单与终检` 第 6 步完成判据行）：
   - [ ] 机械检查最后一次运行 `check_docs.py <产出目录>` 退 0，且此后未改六个 JSON（此后若再改须重跑机械检查到零错并按规则普通提交、重新完成所需审核）。
   - [ ] 全量审核（含降级触发的全量重审）8 组全部通过 `reconcile` 且整体审查已完成，并已统一核实分拣处理（指最近一次完整全量审核已走完该流程；后续修复若在复审循环内完成修复并通过复审，由最后一条与第 ⑤ 条覆盖；若最近一次审核形态为复审循环收敛，同样满足——写法直接采用需求原文表述：「全量审核（含降级触发的全量重审）8 组全部过 `reconcile` 且整体审查已完成并统一分拣处理」，并在实现时保证循环确实先跑过一轮全量再进复审）。
   - [ ] 不符合项逐条处理（属实已改到盘上 JSON、误报已写明未采纳理由且未记 `DEC` 误报记录）。
   - [ ] 该追加的 `DEC` 已追加且跨两数组 1 起连号（`model_decisions` 旧条目未改，误报未记 `DEC`）。
   - [ ] 触发的复审循环（含降级转全量）走到干净（无未解决或新增不符合项；含误报理由经复审复核成立）。
2. **汇报内容**：第 6 步完成后向用户简短汇报：审核形态（全量 N+1、经历几轮复审、是否发生过降级全量及命中原因）、报出不符合项条数、属实采纳已改条数、误报未采纳条数及一句理由概述、机械检查最后零错结论（各模型覆盖率 100% 达标情况以脚本报告为准，不自己编 `T`/`N`/`C` 数字）；范围外观察中属未改动条目新问题的观察清单与位置单列给用户（说明可按全量审核另走一轮）。全部 0 问题且一次过时一两句话带过。
3. **清理时机**：正常完成进入第 7 步前，把临时材料目录**整目录删除**（连 `rules.txt`、`shared.md`、`warn.txt`、`brief-*.md`、`report-*.md`、`table-a.md`、`overall-brief.md`、`findings.md`、`fix-notes.md`、`diff.json`、`rereview-brief.md`、`ledger.md`、按需 `basis-*.txt`/`user-summary.md` 一起删；注意第 0 步落的 `basis-*.txt` 也在这个目录里，所以正常完成前别提前删 `basis-*.txt`，复审与降级全量备料还会用到）。因「子代理无效返回或环境错误」、非 git 前提不满足、子命令退 2（含按规则停止的 `aggregate-reports` 重跑仍退 2）、提交失败等停下汇报前也先整目录删除（未建则不用删）再向用户说明，不进入第 7 步。
4. **恢复规则（上下文压缩或会话中断后重回第 6 步）**：
   - 先按同一算法重算临时材料目录路径；读 `ledger.md`（不存在或读不到时结合目录内实际文件判断，不能确认任何审核已完成则视为未开始本轮审核）与盘上现有文件清单。
   - 跑 `git status --porcelain -- <六个JSON路径>` 与 `git rev-parse HEAD` 对账（判断是否有台账未记的未提交改动或新提交），同时跑默认机械检查确认当前六个 JSON 退 0；若台账里记录的 `FIX_BASE` 或当前提交号指向的提交在 git 里不存在（`git -C <产出目录> cat-file -e <sha>^{commit}` 失败）或 `ledger.md` 记录必需的文件已丢失导致状态对不上：**删除临时材料目录并停下向用户说明当前状态与已完成步骤**，不盲目重派或当作通过，不进入第 7 步。
   - 状态对得上时按台账与盘上证据续做，不重复派已确认完成的组：
     - 某组报告文件存在且该组已通过 `reconcile`（可重跑 `reconcile --out` 现核确认）：确认通过的组不重派；8 组报告已齐但 `reconcile` 未确认过或未过：补跑 `reconcile --out`，对未过组按对账规则整组重派，不带未审完的组往下走。
     - 台账记 8 组已过对账但 `aggregate-reports` 未跑或 `table-a.md` 不存在：先重跑 `reconcile` 确认仍退 0，再跑 `aggregate-reports`（若 `aggregate-reports` 退 2，按 3.4 第 9 步首次退 2 的同一核实规则处理）。
     - 8 组对账已过且 `table-a.md` 在，但 `ledger.md` 记整体审查 `已派未回` 且 `report-overall.md` 不存在（本条属会话中断恢复续做场景，不是运行时子代理正常返回后的判定）：重派整体审查子代理（新派 `model: "sonnet"`）写 `report-overall.md`；若 `report-overall.md` 已存在且非空可确认是本轮产物则读入使用（不能确认属本轮——如修改时间早于本轮 `table-a.md` 或对应旧轮——删后重派整体审查）。恢复后这次新派的子代理再返回时，按 3.4 第 10 步正常返回判定规则处理。
     - 已进入复审循环且 `ledger.md` 记本轮复审已派出未回：看 `report-rereview.md` 是否存在且能通过 `reconcile` 单对（用当前 `rereview-brief.md`）：能过对账就读入判读；不能则新派复审子代理补齐（沿用当前 `FIX_BASE` 不滚动，因为本轮复审材料的 `--base` 差异已按原 `FIX_BASE` 生成在 `diff.json` 与 `rereview-brief.md` 中——**注意**：恢复续派本轮未完成的复审时，`FIX_BASE` 不滚动，保持本轮 brief 所用的 `FIX_BASE`，直到下一轮新复审正式派出再滚动；这样 brief 里 `diff.json` 与 `FIX_BASE` 含义始终一致）。
   - 迟到与重复返回：只处理当前确实派出并在等待的那一轮返回；已处理并推进到下一步后收到的迟到或重复回调直接忽略，不重复改 JSON 或重复改台账计数。任何时候发现六个 JSON 有未提交改动且准备推进派单，先按普通提交规则提交（不 `git reset`/`git checkout` 丢弃）。

## 4. `SKILL.md` 第 7 步与 `references/异常处理.md` 规格

### 4.1 `## 第 7 步：终检`

写进 `SKILL.md`（保留标题 `## 第 7 步：终检`）：

- 核对产出目录里六个固定文件名的 `.json` 全部都在（六个名字逐个列出），没有要求产出的 `.md` 文档（不产 Markdown 视图，终检也不要求任何 Markdown）；若按用户自定义前缀配置放了可选 `numbering.json`，它是编号配置文件不是第七份测评方案文档——为避免和「产出目录正好六个固定文件名的 `.json`」验收口径打架，`SKILL.md` 表述为「核对六个固定文件名的 `.json` 都在产出目录，不产出任何 `.md` 测评方案文件」。
- 机械检查终检：
  - 第 6 步结束到第 7 步之间未改六个 JSON：直接沿用第 6 步最后一次零错结果，不用重跑。
  - 第 6 步结束到第 7 步之间改过六个 JSON：重跑 `python scripts/check_docs.py <产出目录>`（如需 `--legacy-keyword` 沿用同一批词）到零错再往下；有机械错先改到零错，改后若属于内容实质变动需回第 6 步语义审核（不能把带新问题的测评方案直接交出去——写明「终检机械检查发现需改 JSON 时，先改到机械零错；改动涉及判据语义内容时回第 6 步重新走审核循环确认干净后再回第 7 步」）。
- 提醒完整词表与规则跑 `python scripts/check_docs.py --rules` 查看（禁用词、泄露词、模糊词、转述词、占位词、枚举、字段与阈值等都在 `--rules` 里），写一份或改一处后随时跑默认检查比攒到最后省事；`--rules` 与默认机械检查由脚本从同一份规则常量取数，不用读脚本源码。
- `DEC` 连号与只增不改提醒：`DEC` 编号跨两数组 1 起连号（缺号或多余编号报错）；`model_decisions` 只增不改由 `check_docs.py` 按 `id` 与基线提交深比较检查（默认检查 `--base <提交>` 指定基线提交；连号/格式/`source` 归属不传 `--base` 也始终查），写法见 `references/文档模板.md` 第九节。第 7 步需要重跑机械检查时，直接沿用第 6 步最后一次零错运行的完整命令参数原样重跑（含同一 `--base` 与 `--legacy-keyword`，若有），不自换基线。
- 终检通过后第 6 步临时材料目录已在进第 7 步前删除；第 7 步本身不需要临时材料目录。「手上已经有一组用例」入口同样走到本节终检。

### 4.2 `plugin/skills/test-case-design/references/异常处理.md` 同步规格

全文保持短文档、出错才查的定位，改动严格如下：

1. 标题 `# 异常处理` 保留。
2. 现行第 3～8 行六条通用 bullet 原样保留（出错先判归谁、异常处理只在出错时走、缺测试依据/风险信息/产出目录是正常开工输入且「照 `SKILL.md` 开头那句建目录」、不删用户文件不覆盖未读产出、外部依赖不自动安装、本技能参考文件缺失请重装）。核对：新 `SKILL.md` 开头保留了「目录不存在就建」原句，第 5 行引用仍成立。
3. 现行第 9 行「改测评方案只在这边做」保留入口指向与补用例说法，把后半句同步为与新审核模式和 JSON 一致的口径：照 `SKILL.md` 的「手上已经有一组用例、不是从零设计时」入口走——改对应 JSON 条目、缺的覆盖项与用例按第 3/4 步补（取号用 `check_docs.py issue`）、`model_decisions` 只往后加且既有条目不改（`user_decisions` 按用户输入处理）、已有条目在原有基础上改/补不推倒重来、六个 JSON 都补齐到产出目录；改完进入第 6 步审核时按全量审核 N+1 走（只有第 6 步审核报不符合项且主控制已修复后才走复审）。
4. 在末尾总结句之前新增二级节 `## 第 6 步报错分流`：开头一句「只在第 6 步撞见下表情况时查。`check_docs.py` 指本技能 `scripts/check_docs.py`（运行用绝对路径）；下表『删临时目录』指整目录删除第 6 步临时材料目录（未建不用删），删后向用户报告时附报错原文、涉及路径与当前 `git status` 信息（相关时），均不进入第 7 步、不把未过环节当成通过。」随后一张三列表（`情形与发现方式` | `怎么处理` | `临时目录处理与去向`），共 16 行，逐行内容：

| 情形与发现方式 | 怎么处理 | 临时目录处理与去向 |
|:---|:---|:---|
| 默认机械检查退 1（机械错、`--legacy-keyword` 命中、覆盖率两层 100% 未达、结构/引用/枚举/词表/非 BMP 违规、`--base` 下 `model_decisions` 被改） | 主控制按统一报告改 JSON 后原地重跑到退 0，不设次数上限；期间不派语义子代理；机械项不甩给语义子代理查 | 保留临时目录；退 0 后继续第 6 步 |
| 默认机械检查退 2（参数用法错如 `--legacy-keyword` 为 `-` 开头或空词、`numbering.json` 非法、`--base` 基线提交读不到或 JSON 解析失败、`N-switch` 超 10 万枚举） | 不派语义子代理、不跳过机械检查 | 删临时目录，停下向用户报告并结束本轮第 6 步 |
| `prep-review` 退 2 且输出含 `机械检查未退 0`（脚本自跑机械未过） | 按机械错处理：回默认机械检查修到退 0 再重跑 `prep-review`；`FIX_BASE` 不变；不设次数上限（主控制修不动的外部故障按出错归谁原则停下报告） | 保留临时目录；修到 `prep-review` 退 0 继续 |
| `prep-review` 其它退 2（缺 `rules.txt`、`--basis` 空或文件缺、`--src` 路径不存在、判据文件固定节缺失或重复、参考文档缺失、`--out` 在产出目录内等输入/环境错） | 不自行修改判据文件或拿其它文件兜底；按输入/环境错误停下报告 | 删临时目录，停下向用户报告并结束本轮第 6 步 |
| `prep-rereview` 退 2（`--base` 基线读不到或 JSON 解析失败、`rules.txt`/`basis`/`findings`/`fix-notes` 缺失不可读、参数错等） | 不把基线差异当空集、不跳过复审直接派单或进第 7 步 | 删临时目录，停下向用户报告并结束本轮第 6 步 |
| `diff` 子命令退 2（基线/`--head` 提交读不到或 JSON 解析失败、`--out` 写失败等） | 不把差异当空集 | 删临时目录，停下向用户报告并结束本轮第 6 步 |
| 非 git 仓库或 `git -C <产出目录> rev-parse --is-inside-work-tree` 非 `true` | 停止第 6 步、不降级走无基线审核、不执行 `git init` | 删临时目录（未建不用删），停下向用户报告并结束本轮第 6 步 |
| 六个 JSON 普通提交失败（pre-commit 等钩子拒绝、git 错误） | 不加 `--no-verify` 绕过、不 `--amend`、不空提交、不 `git push`；保留工作区改动不用 `git reset`/`git checkout` 丢弃 | 删临时目录，停下向用户报告提交报错原文与 `git status` 并结束本轮第 6 步 |
| 全量 `reconcile --out` 退 1（缺报告文件、缺 `## 已核对条目`、应审与已核对缺/多不一致；含子代理正常返回但未写出报告文件） | 判该组「审核未完成」；对未过组整组重派（新派 `general-purpose`、`model: "sonnet"`，附失败原因完整重写 `report-N.md` 且只留一个末尾 `## 已核对条目`）并重跑 `reconcile`；循环不设次数上限；不改六个 JSON；不带未过组派下一环节 | 保留临时目录；8 组全过退 0 才继续 |
| 全量 `reconcile` 退 2；或 `aggregate-reports` 首次退 2（含 8 组未全过对账、对账输入错、报告读取或 `table-a.md` 写入失败） | `reconcile` 退 2：不降级跳过对账，直接停止。`aggregate-reports` 首次退 2：先跑一次 `reconcile --out <临时材料目录>`——它退 2 则停止；它退 1 则按上一行对未过组整组重派循环到 `reconcile` 退 0（不改 JSON、次数上限不设），随后只重跑一次 `aggregate-reports`；它已退 0 则直接只重跑一次 `aggregate-reports`。这唯一一次重跑的 `aggregate-reports` 退 0 继续进整体审查，仍退 2 则停止（聚合本身不循环重试） | 补对账与唯一一次重跑期间保留临时目录；停止时删临时目录，报告用户并结束本轮第 6 步 |
| 复审单对 `reconcile --out ... --brief ... --report ...` 退 1（含子代理正常返回但未写出 `report-rereview.md`）；或复审 `reconcile` 退 2 | 退 1：本轮复审未完成；不改六个 JSON、`FIX_BASE` 不滚动、不重复累加复审次数，新派 1 个复审子代理重写 `report-rereview.md` 后重跑同一命令，不设次数上限。退 2：不补派，按输入/环境错误处理 | 退 1 保留临时目录续补对账；退 2 删临时目录停下报告并结束本轮第 6 步 |
| `prep-rereview` 退 3（降级全量转派，非错误：stdout 首行 `reroute_to_full: true`，次行 `命中原因：`，随后逐条原因） | 不派复审、不拿残留旧 `rereview-brief.md` 派单；命中原因逐条记入 `ledger.md`；转全量 N+1（`--baseline-diff` 用本轮 `diff.json`；`prep-review` 后派 8 组前删旧组报告但保留 `diff.json`；正式派 8 组时滚动 `FIX_BASE` 并记台账）；不增加复审计数；降级全量不脱离审核循环 | 保留临时目录；转全量流程，回来后按全量结果继续循环 |
| 子代理无效返回或环境错误（两种且只有两种：① Agent 工具调用本身报错或子代理进程异常终止、运行环境错误导致未正常完成返回最终消息；② 整体审查 Agent 正常返回但 `report-overall.md` 未写出、为空或不可读） | 判「子代理无效返回或环境错误」：不自动重派、不改插件内判据文件或 agent 定义、不改脚本。（判据组与复审在 Agent 正常返回后的缺报告或键差集非空不属于本行，走上面对应 `reconcile` 退 1 行整组/整轮重派。） | 删临时目录，停下向用户报告子代理返回/报错原文与路径并结束本轮第 6 步 |
| 台账与盘上状态对不上（恢复时 `FIX_BASE` 或当前提交号指向的提交不存在、`ledger.md` 记录必需文件丢失、台账状态与 git/文件互相矛盾无法确认） | 不盲目重派、不把未完成项当已通过 | 删临时目录，停下向用户说明当前已完成与不一致处并结束本轮第 6 步 |
| 主控制核实为误报（审核业务判定，不是命令报错） | 不改 JSON、不记 `DEC`；未采纳理由写进 `fix-notes.md`（并在用户汇报中说明），原不符合块仍写进 `findings.md` 交复审独立复核；复审复核理由不成立判 `未解决` 时，主控制结合复审证据重新评估：属实改 JSON，仍有依据支撑的写明针对新证据的理由再交下一轮独立复核，不机械复读同一句话；涉及需求口径拍板请用户确认记 `user_decisions` | 保留临时目录；按复审循环继续 |
| 复审 `## 范围外观察` 非空（报告段落，非命令报错） | 不计未解决项或新不符合项、不影响本轮复审通过、不单独触发修复轮。属本次修复 diff 直接引起或直接相关的可顺手修：修后重跑机械检查到零错、普通提交六个 JSON，并再派一轮复审；属未改动条目的新问题不在本轮扩范围，写进给用户的汇报（用户要处理可按全量审核另走一轮） | 顺手修并再派复审期间保留临时目录；仅汇报未改动条目问题时按正常完成规则处理 |

- 末尾原第 11 行改为：`**本文不是新的流程步骤**：SKILL.md 的主流程照旧，异常处理只在撞见问题时查；不要把它当每一步开头的检查清单。`
- 全文自检：与 `SKILL.md` 同样遵守 What's Left to the Builder 第 4 步禁用串 0 命中规则（该清单全部条目在 `SKILL.md` 与 `异常处理.md` 两份成品里都 0 命中；旧工具名只留在本设计文档作对照与负面清单，不抄进成品）及非 BMP/U+FE0F 零命中。

## 5. 现行 `SKILL.md` 内容去向与需求覆盖对照

### 5.1 现行各段去向

| 现行位置（行号按改前文件） | 处理 | 去向与理由 |
|:---|:---|:---|
| frontmatter（1～4 行） | 原样保留 | `name` 与 `description` 已是新口径 |
| `这门技能做什么`（6～27 行） | 改写 | 六个 `.json` 文件名表、中文名与 `文档模板.md` 一致、JSON 唯一本体不产 `.md`、目录规则原句保留、`DEC` 两数组、范围外旧 `.md` 迁移说明 |
| `管到哪为止`（29～35 行） | 保留并换词 | 保留边界，`六份文档` 改 `六个 JSON`，补 `DATA.body` 逐字照抄源 |
| `撞见问题怎么办`（37～43 行） | 保留 | 通用原则不动，补指向 `异常处理.md` 的 `第 6 步报错分流` |
| `主流程` 表（45～60 行） | 改写表行 | 八步名称按 `requirements.md` 保留，落点改 JSON 文件/键，`读哪份文件` 改 `文档模板.md` 对应 JSON 节与 `check_docs.py`，第 6 步写 N+1 与复审循环 |
| `主流程` 表后四段（62～66 行） | 改写 | 完成标准改对应 JSON 已写盘；待办八步名称不变、回走重标正在做、已有用例入口单独清单；`DEC` 段改 `user_decisions`/`model_decisions`、`source`、`step` 生产端与订正前缀 |
| `第 0 步`（68～88 行） | 部分删改 | 删第 70 行强制复制 `numbering.json`/`numbering.project.json`；保留三输入表、默认本机、100% 口径、风险问法、只问缺的；补纯文本 `basis-<序号>.txt` 落盘、`risk_level` 三门限定、覆盖率由脚本判 |
| `第 1 步`（90～109 行） | 保留微调 | 四决定表落 `DEC` 与 `strategy`/档位字段；完成程度行对齐 100% 与选档；三来源映射 `source` 三值 |
| `第 6 步` 全部（111～284 行） | 整段重写 | 旧脚本预筛、结果段写覆盖率表、单人复查派单、旧基线变量与各次数硬上限全部废弃，按本设计第 3 节重写（成品里不点名旧工具） |
| `第 7 步`（286～288 行） | 改写 | 按 `requirements.md` 第 69 行写六个 `.json` 齐、零错沿用或重跑、不产 Markdown、`--rules` 查词表、`model_decisions` 只增不改基线 |
| `写产出时的通用规矩`（290～317 行） | 改写 | 取号换 `check_docs.py issue`/`overview`，`names` 目录名规则写全且不写进 `procedures` 字段，`english_name` 补同类内唯一；字段照 `文档模板.md` 白名单 |
| `必须照写的几个词`（323～340 行） | 原样保留 | 术语规范不变 |
| `六份里不许出现的东西`（342～354 行） | 保留标题与表格、改说明 | `Decision Basis.md` 改 `Decision Basis.json`，补泄露词与禁用词豁免口径、`--legacy-keyword` 规则、编号由 `check_docs.py` 自管；删第 354 行外部编号技能说法 |
| `方法上的几处边界`（356～362 行） | 保留一、三条，改写第二条 | 第一条与第三条保留，第三条引用点明 `什么情况下该换别的技术` 节；第二条删去「完成准则优先从被测项目已有的测试计划里取」，改为已有测试计划只作参考、完成准则统一按所选档位 100% 由本技能定 |
| `手上已经有一组用例、不是从零设计时`（319～321 行） | 重写正文保留节标题 | 单独待办清单、三样输入、补模型/覆盖项/用例落 JSON 不推倒重编、最终六 JSON 齐、`model_decisions` 只增、修改要求走本节且第 6 步一律全量审核、旧 `.md` 迁移不做 |
| `参考文件怎么读`（364～370 行） | 微调末段 | 保留按节读与技术文件列表；末段写 `check_docs.py` 命令行入口、不用读脚本源码与各子命令分工，不提旧脚本名、内部实现包路径或外部编号工具 |

### 5.2 关键需求行到 `SKILL.md` 落点对照

| `requirements.md` 条目（节与行首关键词） | `SKILL.md` 落点小节 |
|:---|:---|
| `范围内` `产出本体`（两个 `.json` 文件与位置规则） | `这门技能做什么`、`主流程` 表与完成标准 |
| `范围内` `编号自管`（4 行） | `写产出时的通用规矩` 的 `写条目前先取号`、`用例目录名派生` |
| `范围内` `机械检查脚本`（子命令契约、退出码、`--rules`、`--legacy-keyword`、`--json-report`） | `第 6 步` 各小节命令块与分流表（含 `--json-report` 说明）、`六份里不许出现的东西`、`第 7 步` |
| `范围内` `机械检查范围`（100% 两层、`english_name` 唯一、子代理不查机械、主控制不自算覆盖率） | 第 0 步完成准则段、`产出里要有的东西`、第 6 步开头三句与派单模板 |
| `范围内` `审核模式`、`触发条件`、`核心流程` | 第 6 步开头三句、`手上已经有一组用例` 末节、第 6 步流程图与分支表 |
| `范围内` `全量审核 N+1`（4 行） | `全量审核 N+1`、`统一核实分拣` |
| `范围内` `备料` | `全量审核 N+1` 第 3～4 步（`prep-review` 参数、共享文件与各 brief 内容概述、组 4 源码索引只在给 `--src` 时生成、组 8 基线 diff 可选） |
| `范围内` `复审`（4 行）、`复审循环`、`复审报告`（2 行） | `复审循环与降级全量`、`循环终止条件与次数上限`、`统一核实分拣`（误报与 `DEC`） |
| `范围内` `审核运行材料`（5 行） | `进入前提与临时材料目录`、`台账 ledger.md`、`临时材料目录文件清单`、`完成判据、汇报、清理与恢复` |
| `范围内` `模型参数` | 第 6 步开头三句与三份派单模板说明 |
| `范围内` `待办清单与终检`（5 行） | `主流程` 表与待办清单段、第 0～5 步落点、`统一核实分拣` `DEC.step`、`第 6 步` 完成判据、`第 7 步` |

实施补写位置（定死一处，避免两处重复）：`--json-report` 的说明写在 `进入前提与临时材料目录` 第 6 步「机械检查到零错」正文里——格式为一句：「默认检查可选加 `--json-report <文件>` 输出机器可读 JSON 报告（含 `issues` 数组，每条问题含文件、条目 id、字段路径、规则编号、等级 `err`/`warn`、消息六项，stdout 仍输出人读报告）；文件路径放系统临时目录单独文件，不写进产出目录；主流程默认不传它（`prep-review` 不传 `--mech-report` 时会内部自跑机械检查并抽取 `warn`），需要留机器报告时才传」。

## 6. 接口、数据结构与状态（判据 3～12）

### 6.1 接口（公开接口清单、输入输出契约、错误表达、并发安全、接口宽度，判据 3～7）

- **无新增或改签名的代码函数/公开 Python 接口，也无新增 `check_docs.py` 子命令**。本份改动的是提示词文档 `SKILL.md` 与参考文档 `异常处理.md`；它们对外暴露的是给主模型执行的流程文本契约：二级标题骨架（见 1.1）、三份派单 `prompt` 模板（见 3.4、3.6）、`ledger.md` 字段清单（见 3.2）与 `check_docs.py` 既有子命令调用方式。这些与 `architecture-design.md` 的 `模块清单与职责` 节 `脚本入口` 行对外暴露面完全一致，不改变模块对外暴露面本身，不触及退回 `architecture-design.md` 的架构约束（判据 1 架构约束检查：不触及模块边界、依赖方向、对外暴露面变更）。
- 主流程会在 `SKILL.md` 写明调用的命令行契约（既有定稿接口，此处按判据 3～5 集中核对名称、参数类型/可选/缺省、输出与错误表达）：

| 命令（均经 `check_docs.py`） | 参数（名称：类型，必填性，缺省） | 正常输出形态 | 退出码与对应错误情形 |
|:---|:---|:---|:---|
| 默认检查 `check_docs.py <产出目录>` | `<产出目录>`：路径字符串，必填；`--legacy-keyword 词...`：多词字符串选项，可选，缺省不扫；`--json-report <文件>`：路径，可选，缺省不写；`--base <提交>`：字符串，可选，缺省不查基线 `model_decisions` | stdout 人读统一报告（`warn` 不影响退 0）；给了 `--json-report` 另写 JSON（含 `issues` 数组，每条含中文六要素「文件、条目 id、字段路径、规则编号、等级、消息」对应字段） | 0 无机械错；1 有机械错（含 `--legacy-keyword` 命中）；2 用法/输入/环境错（含参数非法、`--base` 基线读取/解析失败） |
| `--rules` | 无参数 | stdout 打出全部机械规则与词表与阈值常量 | 0 成功 |
| `issue` | `<产出目录>` 路径必填；`<前缀>` 字符串必填（内建七前缀带 `-` 或 `extra_series` 前缀）；`--count <n>` 整数可选，缺省 1，须 ≥1 | stdout 每行一个完整编号字符串（共 `n` 行），不写文件 | 0 成功；2 前缀不认识、`--count` 非正整数/重复/缺值、参数多余 |
| `overview` | `<产出目录>` 路径必填 | stdout Markdown 表（前缀、A 水位、B 水位、下一号） | 0 成功；2 `numbering.json` 非法等输入错 |
| `names` | `<产出目录>` 路径必填；`--out <文件>` 路径可选（`SKILL.md` 规定不传） | stdout JSON 数组 `[{"tp_ref","executor","dir_name"}]`（或传 `--out` 写该 JSON） | 0 成功；2 缺规程/用例 JSON、id/`executor`/`ordered_tc_refs` 不合法、引用未定义 TC、写失败 |
| `prep-review` | `<产出目录>` 必填；`--out` 目录必填；`--basis` 文件可重复至少 1；`--src` 可重复可选；`--user-summary` 可选；`--mech-report` 可选（主流程不传）；`--baseline-diff` 可选 | stdout 生成摘要；在 `--out` 写 `warn.txt`、`shared.md`、`brief-1..8.md`、`overall-brief.md`（传入外部 `--user-summary` 且路径不同则另写本目录 `user-summary.md`） | 0 成功；2 用法/输入/环境错、机械检查未退 0（未传 `--mech-report` 时自跑机械未过，输出含 `机械检查未退 0`）、缺 `rules.txt`、判据节缺失 |
| `reconcile` | `--out` 目录必填；`--brief` 与 `--report` 文件可选但必须成对同时给或都不给（都不给核 8 组；给了单对只核该对） | stdout 逐组或单对结果行与总结行 | 0 应审与已核对一致；1 缺报告/缺已核对段/差集非空（对账未过）；2 用法/输入/环境错（含参数未成对、缺 `--out`、brief 不可读/缺应审段、报告重复已核对段） |
| `aggregate-reports` | `--out` 目录必填 | stdout 摘要；在 `--out` 写 `table-a.md`（多组共指表 A 与 `## 未结构化解析` 附注） | 0 成功（未结构化解析只附注）；2 用法/环境错、对账输入错或 8 组未全部通过对账（脚本统一退 2 并打 `8 组尚未全部通过对账` 或对应输入/写文件原因） |
| `diff` | `<产出目录>` 必填；`--base` 提交字符串必填；`--head` 字符串可选（不给为工作区）；`--out` 文件必填 | stdout 简要结果；在 `--out` 写结构化差异 JSON（`base_rev`、`head_rev`、`empty_tree` 等键） | 0 已写出；2 用法/输入/环境错（含基线/目标提交读取或 JSON 解析失败、`--out` 写失败） |
| `prep-rereview` | `<产出目录>` 必填；`--base`（即 `FIX_BASE`）必填；`--out` 必填；`--basis` 至少 1 可重复；`--src` 可重复可选；`--findings`/`--fix-notes` 文件可选（缺省读 `<out>/findings.md`、`<out>/fix-notes.md`）；`--user-summary` 可选 | stdout：退 0 为生成材料摘要，退 3 首行 `reroute_to_full: true`、次行 `命中原因：` 加逐条 `- <原因>`；写 `diff.json`（退 0、3 均写）与 `rereview-brief.md`（仅退 0 写，退 3 不写） | 0 生成复审 brief 与对账清单；3 命中降级全量三触发器之一；2 用法/输入/环境错（含基线读取/解析失败、输入文件缺或不可读、缺 `rules.txt`） |

- **错误表达（判据 5）补充**：除上表退出码外，脚本错误原因以中文文本打印到 stdout（`report.emit` 输出到 stdout，非 stderr 栈跟踪；各模块文案不保证统一前缀——有的带 `prep-review 输入错误：` 之类说明，有的直接打原因句，因此不得靠统一错误前缀猜分支）。这条约定同时写进 `SKILL.md` 第 6 步命令通用说明一句（成品原文）：「所有子命令先按退出码分流，错误原因看 stdout 中文输出；只在两处核对固定输出——`prep-review` 退 2 时看输出是否含 `机械检查未退 0`，`prep-rereview` 退 3 时从 stdout 抄 `命中原因：` 下面各 `- <原因>` 行。」语言判据：本实施子阶段补充技能清单无编码规范类技能，判据 5「按语言判据写 / 引用 `<技能名> <条目名>`」按判据总则豁免，不适用。
- **并发安全（判据 6）**：答「是，在规定的文件分工下可并发」。`check_docs.py` 各子命令每次独立进程运行，只读六个 JSON（不改产出目录），写各自 `--out` 文件，无跨进程共享可变状态；主控制对同一 `<临时材料目录>` 的脚本调用与 `ledger.md` 编辑串行执行（同一时刻只跑一个写该目录的脚本，不并发跑两个 `prep-review`）；8 个判据组子代理并行时各写各自唯一的 `report-N.md`，不写 `ledger.md`、不写共享文件；整体审查写 `report-overall.md`，复审写 `report-rereview.md`，运行期间主控制不改六个 JSON。主控制不并发派两个写同一报告路径的子代理（同一组整组重派也是上一轮彻底结束并确认不再返回后才发——若无法确认旧实例已彻底停止，不在同一报告路径并发覆盖，停下排查或等待其退出）。无共享可变内存结构，不需要锁或复制责任划分。并发原语语言判据要求同样不适用（无编码规范类技能）。
- **接口宽度（判据 7）**：无新增或改签名的公开函数，写「无」。命令行多值参数用重复 `--basis`/`--src` 或单选项 `--legacy-keyword` 多词承载，没有超过 4 个位置参数的函数签名；无万能类型参数。

### 6.2 数据结构与状态（数据结构、状态与转换，判据 8～9）

- **数据结构（判据 8）**：
  - 六个产出 JSON 的字段结构本份不新增、不改动：按精确引用并入 `references/文档模板.md` 的 `三、测试模型规格说明（Test Model Specification.json）` 节、`四、测试用例规格说明（Test Case Specification.json）` 节、`五、测试规程规格说明（Test Procedure Specification.json）` 节、`六、测试数据需求（Test Data Requirements.json）` 节、`七、测试环境需求（Test Environment Requirements.json）` 节、`九、决策依据（Decision Basis.json）` 节；可选 `numbering.json` 结构在 2.4 已定（顶层对象仅允许 `extra_series` 键，`string[]` 类型，可选省略按 `[]`，创建后可按需改、UTF-8 JSON、序列化标准 JSON、未知键或不合法前缀报输入错退 2，无版本字段向后兼容问题）。
  - 本份主流程负责生成/维护、承载运行状态的文本结构（主控制编码写盘）：
    - `ledger.md`：UTF-8 Markdown 文本，换行 LF；字段即 3.2 的 11 项（顶层字段 11 个，未超 15；「已派各组与报告路径」「每组是否已通过 reconcile」是两项集合字段，内部组 1～8 行是同一字段的逐组子项，不拆成多个台账文件——拆开会扩大半更新窗口，恢复时必须一次读齐）。各字段类型与零值/初值：当前阶段字符串（枚举词见 3.2），触发场景字符串（`初次全量`/`复审`/`降级全量` 三主词，可括号附说明），`FIX_BASE` 与当前提交号为 40 位十六进制提交哈希字符串（初始未设写 `未设置`），已派报告路径为「轮次/组号 → 绝对路径字符串」列表文本，各组 `reconcile` 与整体审查状态为 `是`/`否`（整体审查为 `未派`/`已派未回`/`已回`）枚举文本，`aggregate-reports` 是否已跑为 `否` 或 `是`，复审次数与未解决项计数为十进制非负整数字符串（初值 `0`），降级记录为逐条原因字符串列表（无写 `无`）。创建后由主控制先读后整体覆盖更新（避免追加出相互矛盾的两段旧状态），不对外开放编码协议（只供主控制与会话恢复读），无跨版本兼容问题。
    - `findings.md`：UTF-8 Markdown、LF；若干七行固定不符合块，7 个标签字面固定为 `- 判据`、`- 条目`、`- 覆盖项`、`- 字段`、`- 问题与依据`、`- 改法要点`、`- 关联条目`（7 个字段，固定顺序，每行一个 `- 标签：值`），块间空行；可空栏（`覆盖项`/`字段`/`关联条目`）冒号后留空不删标签；每轮复审准备整体重写为本轮清单（不追加多轮旧块导致范围膨胀）；非机器 schema 解析对象（脚本只抽内建编号），格式给复审子代理逐条阅读对齐。
    - `fix-notes.md`：UTF-8 Markdown、LF；自由中文段落/列表（按 `findings.md` 顺序写处理说明与未采纳理由），每轮复审准备整体重写。
    - 其余文件（`rules.txt`、`warn.txt`、`shared.md`、`brief-*.md`、`overall-brief.md`、`table-a.md`、`diff.json`、`rereview-brief.md`）与报告文件（`report-*.md`）：由脚本或子代理按已定稿格式生成，UTF-8 编码、换行统一 `\n`、脚本写文件用临时文件后 `os.replace` 原子替换；格式契约未改动，精确引用 `requirements.md` `范围内` 节 `审核运行材料` 行与阶段 5 定稿脚本 `prepare.py`/`rereview.py`/`review.py`。
- **状态与转换（判据 9）**：
  - 本步有需要记住的状态：当前阶段、8 组对账是否过、`aggregate-reports` 是否跑、整体审查是否回、当前复审次数、`FIX_BASE` 与未解决项计数。状态持有者：主控制（主模型会话）；落盘位置：`<临时材料目录>/ledger.md`（落盘格式见 3.2，恢复规则见 3.9；需求依据为 `requirements.md` `范围内` 节 `审核运行材料` 行）。
  - 「当前阶段」状态迁移表（每个状态由什么事件触发迁移到哪个状态、迁移时做什么）：

| 当前状态 | 触发事件（判定条件） | 下一状态 | 迁移时做什么 |
|:---|:---|:---|:---|
| （未开始 / 进入第 6 步） | git 前提为 `true`，临时目录已建、`rules.txt` 已落盘 | `机械检查` | 写初始 `ledger.md`（当前阶段 `机械检查`、触发场景、当前提交号） |
| （未开始 / 进入第 6 步） | `git rev-parse --is-inside-work-tree` 非 `true` | （流程外停止，不进第 7 步） | 不 `git init`、不降级；删临时目录（若已建）报告用户 |
| `机械检查` | 默认检查退 0 且六个 JSON 提交干净、首次或全量送审前备料启动 | `全量判据组`（备料与派 8 组） | 首次记初始 `FIX_BASE`（非首次按全量规则滚动在正式派 8 组前），跑 `prep-review` 退 0，清旧组报告、台账写 8 组待回后并行派 8 组 |
| `机械检查` | 默认检查退 1（或 `prep-review` 报机械未退 0 退 2） | `机械检查`（自循环） | 改 JSON 重跑默认检查（次数上限不设），期间不派语义子代理 |
| 任意第 6 步状态 | 出现本表其它行未专门列出的停止情形：默认检查退 2、除 `prep-review` 机械未退 0 退 2 与 `aggregate-reports` 首次退 2 外的子命令退 2、全量或复审 `reconcile` 退 2、提交失败、非 git、台账对不上、「子代理无效返回或环境错误」（定义见 4.2 表对应行，判据组/复审正常返回缺报告不属于它） | （流程外停止，不进第 7 步） | 删临时材料目录、停下报告用户（优先匹配本表专用迁移行的分支走对应专用行，不走本行） |
| `全量判据组` | 8 组返回后 `reconcile` 退 1（含正常返回但缺报告文件的组） | `全量判据组`（自循环） | 只对未过组整组重派并重跑 `reconcile`（不改 JSON、不动 `FIX_BASE`；次数上限不设） |
| `全量判据组` | 首次 `aggregate-reports` 退 2 | 按核实结果三分支：回 `全量判据组`（对账补齐后重跑一次聚合）/ 转 `整体审查`（重跑一次聚合退 0）/ 转（流程外停止，不进第 7 步） | 先跑一次 `reconcile --out`：退 2 直接删临时目录停下报告；退 1 对未过组整组重派到 `reconcile` 退 0（不改 JSON、次数上限不设）后只重跑一次 `aggregate-reports`；已退 0 直接只重跑一次 `aggregate-reports`。重跑这一次退 0 记台账 `aggregate-reports` 为 `是` 并进整体审查派单准备；仍退 2 删临时材料目录停下报告（聚合本身不循环重试） |
| `全量判据组` | 8 组 `reconcile` 退 0 且 `aggregate-reports` 退 0、派出整体审查前 | `整体审查` | 台账记各组 `reconcile` 为 `是`、`aggregate-reports` 为 `是`、整体审查 `已派未回` 并保存后派整体审查 |
| `整体审查` | 整体审查 Agent 正常返回且 `report-overall.md` 已写出、非空可读（正常返回但报告缺失/为空/不可读，或 Agent 工具环境层失败，走上方通用停止行到流程外停止） | `收尾`（核实分拣归入 `收尾` 阶段内第一步：主控制先统一核实全部报告，核实有需处理项再转回 `机械检查`） | 台账整体审查写 `已回（路径）`、当前阶段写 `收尾`（表示进入结果核实与收尾判定阶段） |
| `收尾`（核实分拣后） | 全量/本轮报告 0 不符合项且机械零错且 5 条完成判据满足 | （离开第 6 步，进第 7 步） | 汇报、整目录删临时材料目录、待办标第 6 步完成第 7 步正在做 |
| `收尾`（核实分拣后） | 有不符合项或误报未采纳需处理，或复审回来不干净需回改 | `机械检查`（修复轮） | 更新未解决项计数与处理记录，回走待办标正在做，进入 3.6 步骤 A～F |
| `机械检查`（复审循环修复轮） | 修后机械零错、普通提交完成、写好 `findings.md`/`fix-notes.md`、删旧 `rereview-brief.md` 后 `prep-rereview` 退 3 | `全量判据组`（触发场景 `降级全量`） | 台账记命中原因、保留 `diff.json`、跑 `prep-review`、清旧组报告（保留 `diff.json`）、滚动 `FIX_BASE` 为当前 `HEAD` 后派 8 组 |
| `机械检查`（复审循环修复轮） | `prep-rereview` 退 0，复审正式派出前 | `第 N 次复审`（N 为加 1 后的新次数） | 删旧 `report-rereview.md`、复审次数 +1、`FIX_BASE` 滚动为当前 `HEAD` 写入台账并保存后派复审 |
| `第 N 次复审` | 复审单对 `reconcile` 退 1（含正常返回但缺 `report-rereview.md`） | `第 N 次复审`（自循环，补派） | 不改 JSON、`FIX_BASE` 不滚动、次数不加；新派 1 个复审子代理重写报告后重跑 `reconcile`（次数上限不设） |
| `第 N 次复审` | 复审 `reconcile` 退 0 且前两段干净、机械退 0 此后未改 JSON | `收尾` | 台账当前阶段写 `收尾`，更新未解决项计数为 0 |
| `第 N 次复审` | 复审 `reconcile` 退 0 但未干净（有 `未解决` 或新不符合块） | `机械检查`（下一轮修复）或保持准备下一轮复审（纯误报争议无 JSON 改动时也走 `机械检查` 核零错但不空提交） | 合并新清单更新未解决项计数，写新 `findings.md`/`fix-notes.md`；无 JSON 改动不空提交，仍走 `prep-rereview` 判降级后派新复审 |

  - 注：上表 `收尾` 兼作「报告已齐、主控制统一核实与收尾判定」阶段（对应 `requirements.md` 第 63 行 `当前阶段` 枚举里第 5 个值 `收尾`，这样不发明 `机械检查` 以外的第 6 个阶段枚举词）。`requirements.md` 63 行 `当前阶段` 取值正好五个：`机械检查` / `全量判据组` / `整体审查` / `第几次复审` / `收尾`；复审返回但未干净回第 4/5 步修 JSON 时把当前阶段写回 `机械检查`（或 `第 N 次复审` 保持到再次派出新复审——为更贴合字面，**复审回来核实与回改期间 `当前阶段` 写 `机械检查`，再派下一轮复审时写 `第 N+1 次复审`**，上表末行即按此执行）。这样五个枚举值原样使用，没有第六个阶段名。
  - 不在状态迁移表里的事件到来时怎么处理：
    - 迟到或重复子代理返回（当前已不在等该轮返回，或该轮已处理推进）：**忽略**，不改 JSON、不改台账计数与状态。
    - 与当前第 6 步无关的通知：忽略。
    - 用户等待子代理返回途中发来新修改要求：不立刻改六个 JSON（避免子代理读到半新版本）；先记录用户要求，当前轮收齐并对账完成后作为非针对上轮修复的改动转全量审核（状态从当前转到 `全量判据组` 重新备料，触发场景写 `初次全量` 并括号注「用户新要求触发全量」，迁移前若有未提交改动按普通提交规则先提交或先保留并报告——规定先不丢弃，完成当前轮对账后统一处理并提交）。
    - 恢复时读到表外非法状态词或 `ledger.md` 被外部改坏：拒绝继续（视为状态对不上），删临时材料目录停下向用户说明，不猜状态往下走。
  - 对照 `requirements.md` 正常结果与异常结果核对无遗漏：机械退 1 循环、机械退 2 停止、非 git 停止、全量 N+1 完成、0 不符合直接进终检、有不符合修复后复审、误报未采纳复核、降级全量退 3 转全量且不脱离循环、提交失败停止、`子代理无效返回或环境错误` 删目录报告、台账不一致停止、范围外观察两类处理均在上表或 4.2 表覆盖。

### 6.3 处理逻辑与错误（算法与判断顺序、错误处理，判据 10～11）

- **算法与判断顺序（判据 10）**：
  - 处理入口 1：`SKILL.md` 第 6 步主处理入口（本次新改顺序与分支）。先查项顺序固定：git 前提 → 临时目录与 `rules.txt` 与初始 `ledger.md` → 默认机械检查零错与提交干净 → `prep-review` 备料（退 2 先判是否 `机械检查未退 0`）→ 清旧报告、定/滚 `FIX_BASE`、台账落盘后派 8 组 → 收齐 8 组跑 `reconcile`（退 1 只重派未过组、退 2 停、退 0 往下）→ `aggregate-reports`（首次退 2 先跑 `reconcile` 分流，只重跑一次聚合）→ 派整体审查 → 统一核实分拣（先读全 8 组报告与整体报告及 `table-a.md` 附注，再逐条判属实/误报，先改 JSON 写 `DEC` 后跑机械零错）→ 循环去向判定。详细编号步骤见 3.1、3.4、3.5、3.6、3.9（本处流程图与那些编号步骤同一顺序，不另造第二套顺序）。
  - 流程图（写进 `SKILL.md` 第 6 步开头说明后；读法：从上往下按箭头执行，菱形/带标签边按当前命令退出码或文字条件选路，`c1`/`c2` 判并补齐提交干净，`r5`/`s5b` 处理首次聚合退 2 的核实与唯一一次重跑，`s4r` 只重派未过组，`s12b` 只补派复审不改基线，退 3 走 `s11` 转全量不脱离循环）：

    ```mermaid
    flowchart TD
      s0["验 git 前提、建临时目录、落 rules.txt、写初始台账"] --> s1["跑默认机械检查"]
      s0 -->|"非 git"| stop1["删临时目录停下报告（不进第 7 步）"]
      s1 -->|"退 1"| f1["主控制修 JSON 后重跑（次数上限不设）"]
      f1 --> s1
      s1 -->|"退 2"| stop1
      s1 -->|"退 0"| c1{"六个 JSON 已提交干净?"}
      c1 -->|"否"| c2["按普通提交规则提交六个 JSON"]
      c2 -->|"提交成功"| s2["按全量规则准备 diff.json 并跑 prep-review"]
      c2 -->|"提交失败"| stop1
      c1 -->|"是"| s2
      s2 -->|"退 2 含机械未退 0"| f1
      s2 -->|"其它退 2"| stop1
      s2 -->|"退 0"| s3["清旧组报告、定或滚动 FIX_BASE、台账写已派后派 8 组"]
      s3 --> s4["reconcile --out 对 8 组对账"]
      s4 -->|"退 1"| s4r["只对未过组整组重派"]
      s4r --> s4
      s4 -->|"退 2"| stop1
      s4 -->|"退 0"| s5["aggregate-reports 生成 table-a.md"]
      s5 -->|"退 2"| r5{"重跑 reconcile 结果"}
      r5 -->|"退 2"| stop1
      r5 -->|"退 1：补派未过组至 reconcile 退 0 后"| s5b["只重跑一次 aggregate-reports"]
      r5 -->|"退 0"| s5b
      s5 -->|"退 0"| s6["派 1 个整体审查子代理（期间不改 JSON）"]
      s5b -->|"退 0"| s6
      s5b -->|"仍退 2"| stop1
      s6 --> s7["统一核实分拣各组、整体报告与 table-a 附注"]
      s7 -->|"0 不符合项"| s8["核第 6 步 5 条完成判据并汇报"]
      s7 -->|"有不符合项或误报未采纳"| s9["改 JSON 写 DEC 或写未采纳理由，机械零错，普通提交"]
      s9 --> s10["写 findings 与 fix-notes、删旧 brief 后跑 prep-rereview"]
      s10 -->|"退 2"| stop1
      s10 -->|"退 3 降级全量"| s11["记命中原因、保留 diff.json 转全量备料"]
      s11 --> s2
      s10 -->|"退 0"| s12["首次派本轮复审：滚动 FIX_BASE、次数加 1、派复审"]
      s12 --> s13["单对 reconcile 对 S 对账"]
      s13 -->|"退 1"| s12b["不动 FIX_BASE 不加次数，重派复审重写报告"]
      s12b --> s13
      s13 -->|"退 2"| stop1
      s13 -->|"退 0"| s14{"上轮全部已解决且无新不符合且机械零错"}
      s14 -->|"否"| s9
      s14 -->|"是（含理由成立）"| s8
      s8 --> s15["进第 7 步前整目录删临时材料目录"]
    ```

    读法补充：全量回来后 `0 不符合项` 直接到 `s8`（不派复审）；有误报未采纳也算「有不符合项/误报未采纳」走 `s9`（JSON 不必改，写 `fix-notes.md` 后照常走 `s10`）；`s7` 到 `s9` 之间主控制先改 JSON 并把待办回走标正在做，`s14` 判「是」要求上一轮不符合项在 `## 上轮不符合项复核` 中全部为 `已解决` 或 `已解决（未采纳理由成立）` 且 `## 新引入问题与波及核对不符合项` 为「无」且机械检查退 0 后未改 JSON；顺手修 `范围外观察` 的改动同样从 `s9` 重走一遍复审。`s2` 是「首次或非首次全量」共用的 `prep-review` 备料节点：从 `s11` 降级全量转来前已按全量规则备好本轮 `diff.json` 并作 `--baseline-diff`（见 3.6），`prep-review` 成功后派 8 组前按全量规则定或滚动 `FIX_BASE`。子代理「正常返回但缺报告」不进本图的停止分支——判据组与复审照常汇入 `s4`/`s13` 对账，由退 1 边整组/整轮重派；只有「子代理无效返回或环境错误」（含整体审查正常返回但报告无效）与 `s6` 后 `report-overall.md` 无效时到 `stop1`（图上 `s6 --> s7` 边仅在该报告有效写出时走通）。
  - 处理入口 2：第 0～5 步设计主循环（含回走）。顺序：第 0 步备齐三输入（纯文本依据即落 `basis-<序号>.txt`，可选 `numbering.json` 规则知悉）→ 第 1 步四个决定记 `DEC` → 第 2 步模型与 `model_trace` → 第 3 步 `coverage_items` 与选档字段（`risk_level`、`strength`/`variant`）→ 第 4 步 `cases`/`coverage_map`/`common_preconditions` → 第 5 步 `procedures`/`data_items`/`environment_items` → 第 6 步。每步内固定顺序：先读主流程表指定的参考节 → 需新条目先跑 `issue` 取号 → 按 `文档模板.md` 字段写盘（含同类内唯一 `english_name`）→ 先记该条 `DEC` 再执行对应动作或同步写 `DEC`（决策在几种做法里挑时先记后做）→ 核对该步完成标准 → 待办标完成与下一步正在做。第 2～5 步内部的建模、导出覆盖项、导出用例、编规程具体技术算法未改，精确引用 `references/流程.md` 的 `二、建测试模型（TD1）` 节、`三、识别测试覆盖项（TD2）` 节、`四、导出测试用例（TD3）` 节、`五、创建测试规程（TD4）` 节并入，不重写其步骤。
    - 设计步骤回走（触发条件、动作、终止条件、次数上限四件写全，对应 3.7 表「设计步骤回走循环」行）：
      - 触发条件：第 2～5 步后序步骤执行中或第 6 步机械/语义审核发现第 0～5 步某项既有产出本身需修改（例如：模型形态或粒度要调、覆盖项选档或覆盖项集合要增减、用例前置/输入/预期要改、规程排序或 `executor` 要改、`common_preconditions` 要改）。注意区分：第 6 步内主控制直接修复个别 JSON 字段属于 3.5/3.6 的修复轮；只有改动回退到第 0～5 步的建模、覆盖项识别、用例结构或规程框架决策时才走本回走（两者都要重跑默认机械检查，回走后重进第 6 步时按审核模式规则走全量审核 N+1——因为这不是「上一次审核报不符合项后的同范围复审修复」，而是主控制对上游设计步骤的主动改动；若该改动本身是在第 6 步不符合项修复轮里为修复该不符合项而回改上游步骤，则仍属该轮复审修复，修复完照常走 `prep-rereview` 判复审或降级全量，不强制改走全量）。
      - 动作顺序：把待办清单「回去那步」重新标为正在做（其前步骤保持已完成，其后步骤回退为待做）→ 回该步改对应 JSON 字段，新增条目先 `issue` 取号，并按 `DEC.step` 生产端规则新记 `DEC`（既有 `model_decisions` 不改，需纠正用 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 新条目）→ 按第 0～5 步顺序向下检查并更新所有受影响步骤的 JSON（引用、覆盖项映射、`ordered_tc_refs`、规程、数据与环境项同步对齐）→ 重跑默认机械检查 → 重进第 6 步或回到触发的修复轮。
      - 终止条件：回去那步及之后所有受影响步骤的 JSON 已写入产出目录且默认机械检查退 0；若属第 6 步审核触发后需重进审核的回走，还须继续走到第 6 步 5 条完成判据全部满足（或回到该复审修复轮并按复审干净条件结束）。
      - 次数上限：不设（`requirements.md` 允许中途回走与各步迭代，循环表统一列「不设」；外部前提/环境故障停下报告用户）。
  - 处理入口 3：「手上已经有一组用例、不是从零设计时」入口（单独清单）。判断顺序：先确认三样开工输入齐不齐（不齐只问缺的）→ 再判已有用例有无覆盖项清单与模型（无则先按第 1～3 步补模型与 `coverage_items`；有则沿用）→ 按 `coverage_map` 与两层 100% 差距补缺的用例（补前 `issue` 取号）并同步 `procedures`/`data_items`/`environment_items` → 核对六个 JSON 齐全与机械退 0 → 进第 6 步**全量审核** → 第 7 步终检。本入口进第 6 步前的循环只有「已有用例入口补缺循环」：终止条件为六个 JSON 齐全且默认机械检查退 0（若盘点已有用例发现模型/用例框架本身要改，触发处理入口 2 的设计步骤回走，两循环终止条件各自如上、上限均不设）；进入第 6 步后的一切循环按第 6 步各循环终止条件结束。
  - 所有循环的终止条件与次数上限：全部循环就是 3.7 表列出的 7 行（机械检查修复循环、全量组对账补齐循环、复审/全量审核主循环、复审对账补齐循环、范围外观察顺手修循环、设计步骤回走循环、已有用例入口补缺循环），3.7 表逐行给出了终止条件与次数上限（均显式写「不设」）；此外不存在其它循环（`aggregate-reports` 首次退 2 后只重跑一次聚合，是固定一次的分支不是循环）。
- **错误处理（判据 11）**：按实际会发生的来源分四类（自定义超时不存在，不列）：
  - 输入不合法/前置缺失：默认机械退 1、参数/`numbering.json`/基线读取退 2、`rules.txt`/`basis` 等文件缺失、`--out` 位置非法。发现方式：子命令退出码与 stdout 原因文本（先按退出码分流，固定输出核对仅限 6.1 列的两处）。处理：机械退 1 主控制自改 JSON 原地重跑（次数上限不设）；其余退 2 不自行绕过、不降级跳过，按 4.2 表对应行处理（`prep-review` 机械未退 0 退 2 与 `aggregate-reports` 首次退 2 走 4.2 各自专用分支，只有分支内判停的情形才停下）。处理完状态：恢复成功的回 `机械检查`，停止的停在「流程外停止（未过第 6 步）」。半成品清理：脚本产物由脚本临时文件原子替换不留半截文件；主控制写的 `ledger.md`/`findings.md`/`fix-notes.md` 用 Write 整份覆盖；停止时删整个临时材料目录；盘上六个 JSON 不 `git reset`/`git checkout` 丢弃，保留现状并在汇报里说明（若改到一半有机械错，如实告知用户哪些文件处于未通过机械检查状态）。与判据 9 表外事件处理一致。
  - 依赖失败：git 命令失败/提交钩子失败、基线提交读取失败、参考文件或 `review-criteria.md` 缺失、Python 不可用。发现：git/脚本非零退出与错误文本。处理：不 `push`、不 `--no-verify`、不 `git init`、不自动安装依赖、不拿其它文件兜底；提交失败不反复空提交重试。状态停在流程外停止态；处理完删临时目录、保留用户与盘上已有文件、报告用户等决定。重试次数/退避/超时数字：本流程不设超时或退避秒数（需求明确循环次数上限为「不设」；正常内容修复靠 3.7 表各循环终止条件收敛，外部故障靠停下报告出口；`aggregate-reports` 本身只重跑一次不是循环，也不设退避秒数），涉及的阈值常数均照抄需求与脚本（`20`、`0.25`、12 位短哈希、30 字符 `body` 阈值、10 万 `N-switch` 上限，不另定数字）。
  - 子代理返回与对账失败（与 3.4 第 7～10 步、3.6 第 3～4 步、4.2 表完全同一套规则）：先看是否 Agent 工具/运行环境层失败（Agent 工具调用本身报错、子代理进程异常终止或运行环境错误导致未正常完成返回最终消息）——是则判「子代理无效返回或环境错误」，删临时目录停在流程外停止态（不自动重派、不进第 7 步）。否则属 Agent 正常返回，不以回复文本判成败：判据组直接跑全量 `reconcile`、复审直接跑单对 `reconcile`——退 0 继续（复审再按四段内容判干净），退 1（含缺报告文件、缺 `## 已核对条目` 段、键差集非空）判「审核未完成」，整组（复审整轮新派 1 个）重派循环直到 `reconcile` 退 0（次数上限不设，状态留对账自循环，临时目录保留，期间不改六个 JSON，复审补派 `FIX_BASE` 不滚动且复审次数不重复累加），退 2 删临时目录停在流程外停止态。整体审查不进 `reconcile`：正常返回时核对 `report-overall.md` 已写出、非空可读，满足则继续；正常返回但未写出/为空/不可读属「子代理无效返回」，删临时目录停在流程外停止态。所有上述分支与判据 9 状态迁移表「状态对不上不盲目重派」「迟到返回忽略」一致。
  - 内部状态不一致（`ledger.md` 与 git 提交或盘文件对不上、提交号在仓库中不存在）：恢复对账时发现；处理：不盲目重派、不当通过；状态停流程外停止态；清理：删除临时材料目录并向用户说明已完成与不一致详情。

### 6.4 抽象（模块内部抽象，判据 12）

无。本份只改两份 Markdown 提示词/参考文档，不新增或改动供其它代码使用的接口、回调、类型参数或配置项；`FIX_BASE`、临时材料目录、`S`、`ledger.md` 阶段名均为 `requirements.md` 已定概念名，不是新造代码扩展点（`FIX_BASE` 被 `diff`/`prep-rereview`/默认检查 `--base` 多处使用，临时材料目录被全部审核子命令使用，无零使用者的预留项）。

## 7. 全文要求（判据 14、15）

- 判据 14（只写意图，模式写代价）：本设计只写状态字段取值怎么变、各分支判断条件与处理顺序，不以任何设计模式名或设计手法名充当说明或要求。`N+1`、`FIX_BASE`、`S`、`R.1-口径`、`O.1` 是 `requirements.md` 或 `review-criteria.md` 已定义的口径名，照原名使用；`SKILL.md` 成品同样只写操作步骤与判断条件，不引入设计模式名。
- 判据 15（层级分界）：本设计不改模块边界、依赖方向（技能主流程仍只调 `check_docs.py` 命令行、读参考文档与 brief 路径）、跨组件数据流、通信协议与存储结构；不把高层场景从头抄写（高层不适用）；不写语言编码规则、不引用外部语言规范条目（补充技能清单无编码规范技能）；不补需求（`1.46.31` 属计划版本目标值随现状修订，语义仍是 `requirements.md` 版本号行「抬最后一位、两处一致」；`english_name` 同类内唯一直接来自 `requirements.md` `机械检查范围` 行「英文名形制与唯一性」与定稿 B7 规则，不是新需求）；不写函数体与测试代码（文中 `python -c`、`git`、`check_docs.py` 命令行均为写给主模型执行的命令说明）。若实施中发现 `requirements.md` 六个核对维度整项缺失或未规定导致多解的需求缺口，按流程停下回需求环节处理，不自行在 `SKILL.md` 里定需求。

## What's Left to the Builder

实施者按以下顺序与清单改两份交付文件，不改其它 `plugin/` 文件或测试文件：

1. 先核对定稿原文与 USAGE（不凭记忆）：读 `references/文档模板.md` 第一至第九节中本设计引用的节标题与字段表、`references/流程.md` 第二至第五节标题、`references/覆盖率与完成准则.md` 第三、四节、`references/技术选型与组合.md` 的 `六、什么情况下该换别的技术` 标题、`references/review-criteria.md` 的 `总则`、组 8 字段说明与 `8.1`/`8.2`、`复审判据与报告格式` 节；运行 `python plugin/skills/test-case-design/scripts/check_docs.py`（无参）看 USAGE 与子命令退出码行原文。
2. 改写 `plugin/skills/test-case-design/SKILL.md`：
   - frontmatter 第 1～4 行一字不动；正文按 1.1 的 14 个二级标题顺序组织（`## 第 6 步：自检与独立复查` 下设 8 个三级小节，标题字面见 1.1 第 7 项，把各小节内容对应到 3.1～3.9：其中 3.3 的 `FIX_BASE` 与普通提交规则放在 `### 全量审核 N+1` 开头的「基线与普通提交规则」段，复审小节引用它；`## 写产出时的通用规矩` 下设 3 个三级小节）。
   - 非第 6 步各章按第 2 节写全（主流程表八行与表后四段、第 0/1 步、`写条目前先取号` 含 `numbering.json` schema、`用例目录名派生` 完整格式与 `W` 规则、`产出里要有的东西` 含同类内唯一、`六份里不许出现的东西` 保留标题、`手上已经有一组用例、不是从零设计时` 保留标题且第 6 步全量审核、`参考文件怎么读`）。
   - 第 6 步按 3.1～3.9 写全全部命令、参数、`ledger.md` 11 字段与更新时机、`FIX_BASE` 与提交规则、组 8 `--baseline-diff` 三情形、删旧报告防呆（全量清 `report-1..8.md`/`report-overall.md`/`table-a.md`；复审跑 `prep-rereview` 前先删旧 `rereview-brief.md`，派复审前删旧 `report-rereview.md`）、三份派单 `prompt` 模板原文（组 1～8 用同一模板只换 N 和路径，模板里保留组 6 键格式提示句对所有组无害——各组照 brief 键格式写）、`统一核实分拣` 的 `DEC` 必记边界与废弃 TC 处理、复审 4 段判读与 `范围外观察` 处理、`FIX_BASE` 滚动与补派不滚动不加次数规则、循环终止表、临时材料文件清单表、5 条完成判据、清理与恢复细节；`--json-report` 说明按 5.2 末尾指定位置写一次。
   - 第 6 步流程图按 6.3 的 mermaid 原样写入（含 `c1`/`c2` 提交干净确认、`r5`/`s5b` 聚合首次退 2 核实与唯一一次重跑、`s4r` 只重派未过组、`s12b` 补派不动基线各节点与边）；图后补 6.3 的读法补充句。`ledger.md` 当前阶段只写 `机械检查`、`全量判据组`、`整体审查`、`第 N 次复审`、`收尾` 五个枚举值（复审回来核实与改 JSON 期间写 `机械检查`，重派下一轮复审首次派出时写 `第 N+1 次复审`；`当前阶段` 值不带括号后缀，降级信息写 `触发场景` 字段，与 3.2 和 6.2 一致）。
   - 第 7 步按 4.1 写。
3. 改写 `plugin/skills/test-case-design/references/异常处理.md`：按 4.2 执行（保留前 6 条通用 bullet、微调第 9 行、插入 `## 第 6 步报错分流` 16 行三列表、改末句为「本文不是新的流程步骤」）。
4. 成品表述纪律（`SKILL.md` 与 `异常处理.md` 两份文件内）：正面写新工具新流程，不写旧工具名的否定句。下列字符串在两份成品里 grep 均应 0 命中（本清单只给实施自检，不抄进成品）：`review_prep`、`scan-legacy`、`prefilter`、`diff.txt`、`criteria-checker`、`numbering-manager`、`numbering.py`、`numbering.project.json`、`Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Decision Basis.md`、`## 用户决策`、`## 模型决策`、`覆盖率自检`、`结果段`、`B0`、`HEAD~1`、`至多 1 次`、`至多 2 次`、`条件复检`。（`SKILL.md` 自身文件名、合法的 `.md` 参考文件名、`scripts/check_docs.py` 子命令名与参数均正常保留；「第 6 步：自检与独立复查」的「自检」保留。）
5. 实施自带验证（开发自带验证，不属测评）：
   - 非 BMP 与 U+FE0F 扫描：`grep -nP '[^\x00-\x{FFFF}]|\x{FE0F}' plugin/skills/test-case-design/SKILL.md plugin/skills/test-case-design/references/异常处理.md` 无输出。
   - 第 4 步禁用串列表逐个 grep 两份成品，均 0 命中。
   - 反向引用与节标题核验：`文档模板.md` 指向的 `六份里不许出现的东西`、开头建目录句、`numbering.json` 写法说明、`names` 目录名格式说明都在 `SKILL.md` 中；`异常处理.md` 指向的 `手上已经有一组用例、不是从零设计时` 与 `第 6 步报错分流` 标题分别在两文件真实存在且字面一致；`SKILL.md` 里引用的 `references/*.md` 文件都存在；`SKILL.md` 中所有 `check_docs.py` 命令行参数与无参 USAGE 输出一致。
   - 跑 `bash checks/verify.d/90-test-case-design.sh` 通过；跑 `python plugin/skills/test-case-design/scripts/check_docs.py --rules` 退 0，抽核 `SKILL.md` 写的阈值与参数规则无冲突。
   - `git status --porcelain` 确认本实施子阶段只改了 `SKILL.md`、`异常处理.md` 及所属 `stages/`、`plan.md` 文档；`plugin/skills/test-case-design/` 下没有新增目录、测试文件或临时材料；临时脚本/产物只放仓库根 `.tmp/` 下任务子目录并在完成后删除。
6. 不做的事：不改 `README.md` 和两处版本号文件（留给 6-2）；不改 `文档模板.md` 等阶段 3～5 定稿文件（`文档模板.md` 英文名节未写唯一性的差异只在 `SKILL.md` 写全，不回改模板）；不改 `plan.md` 实施子阶段划分；不在成品里写 `vocab.py`/`tcd` 内部模块名（主流程只用 `check_docs.py` 命令行，4.1 已按此写）。
