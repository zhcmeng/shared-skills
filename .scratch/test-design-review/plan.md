# 测评方案独立复查改进 阶段计划

## 目标

按 `.scratch/test-design-review/requirements.md` 把 `test-case-design` 第 6 步独立复查改成「主流程脚本机械核对 + 派 `criteria-checker` 按 `references/review-criteria.md` 判据文件复查」的完整流程，四段判据全包只留 `review-criteria.md` 一份；同步取消 `coding-workflow` 测评阶段「用户确认设计文档」停顿点。交付物是 `plugin/` 下的技能与 agent 文本、只读脚本改动，不设测评阶段。

## 前提

- `.scratch/test-design-review/` 决策票 01–08 全部 resolved，`map.md` 无待定项。
- `requirements.md` 与 `nonfunctional-requirements.md` 均为 `ready`。
- `测评: 不进行`：不设测评阶段；`skill-judge: 进行`：现状旧问题用户选择「先跳过」，交付前只复查改动后的技能包。
- 本机有 Python 3（脚本不依赖第三方库）；产出目录在 git 仓库内；非 git 仓库不考虑。
- 主工作目录停在 `main`；不改 `.claude/plugins/cache/`、第三方 `superpowers`、`evals/**/runs/`。

## 阶段

### 阶段 1：架构设计（不适用）（已完成）

> 结果：不适用结论文档 `architecture-design.md` 已写明不适用判断与依据，`Status: frozen`，经用户确认；随提交 `40327a5` 入库并推送 `origin/main`。

**类型**：架构设计

**目的**

判断不适用：按架构层职责（系统边界、模块划分、依赖方向、变化范围、技术与部署约束），本需求只在既有 `test-case-design` 技能内新增判据文件与只读脚本、改主流程规则文本，并取消 `coding-workflow` 测评阶段一个停顿点；不新增组件、不改模块划分与依赖方向、不改部署约束，架构层没有要定的事项。本阶段写不适用结论文档，经用户确认后冻结，不要求技术检查。

**改哪些文件**

- `.scratch/test-design-review/architecture-design.md`（新建，按 `shared-skills:architecture-design` 模板的「不适用模板」写）

**关键实现点**

- 写不适用结论文档 `architecture-design.md`；`Status` 走 `draft` → 用户确认后 `frozen`；不跑技术检查、不调用 `mattpocock-skills:domain-modeling`、不执行开发流程。

**完成判据**

- `architecture-design.md` 写明不适用判断与依据、`Status: frozen`，并经用户确认。

### 阶段 2：高层设计（不适用）（已完成）

> 结果：不适用结论文档 `high-level-design.md` 已写明不适用判断与依据，`Status: frozen`，经用户确认；随提交 `40327a5` 入库并推送 `origin/main`。

**类型**：高层设计

**目的**

判断不适用：按高层设计层职责（跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界），本需求只有技能内部顺序步骤与本地只读脚本调用，没有跨组件数据流、通信协议、持久化或事务边界，高层设计层没有要定的事项。本阶段写不适用结论文档，经用户确认后冻结，不要求技术检查。

**改哪些文件**

- `.scratch/test-design-review/high-level-design.md`（新建，按 `shared-skills:high-level-design` 模板的「不适用模板」写）

**关键实现点**

- 写不适用结论文档 `high-level-design.md`；`Status` 走 `draft` → 用户确认后 `frozen`；不跑技术检查、不调用 `mattpocock-skills:domain-modeling`、不执行开发流程。

**完成判据**

- `high-level-design.md` 写明不适用判断与依据、`Status: frozen`，并经用户确认。

### 阶段 3：机械核对与只读脚本扩展（已完成）

> 结果：`check_docs.py` 并入 13 项硬检查与 2 项窄检查并同步 `--rules`，新建只读 `review_prep.py`（`prefilter`、`scan-legacy`、`diff`），`numbering.json` 补齐六份悬空引用文档，`numbering.py` 剥离成对圆括号说明；阶段 3 设计与实施计划经批准并执行完毕，样本回归 0 错 0 提示；随提交 `40327a5` 入库并推送 `origin/main`（后续阶段 4 与交付前复查对括号正则做了同步修正，当前在工作区未提交）。

**类型**：开发

**目的**

为第 6 步独立复查提供可调用的机械检查与机械材料：把票 03 定下的硬检查、窄检查并入 `check_docs.py` 默认检查，并新增独立只读脚本负责候选预筛、旧口径残留扫描、变更条目清单与 diff 文本提取；让阶段 4 的规则文本能引用确定的脚本命令与输出格式。

**改哪些文件**

- `plugin/skills/test-case-design/scripts/check_docs.py`
- `plugin/skills/test-case-design/numbering.json`
- `plugin/skills/numbering-manager/scripts/numbering.py`
- `plugin/skills/test-case-design/scripts/review_prep.py`（新建）

**关键实现点**

- `check_docs.py`：按票 06 栏 B 清单并入硬检查 13 项（B5～B15、B18、B19；B10 宽口径：填了就按格式与 TC 英文名核对，空着不报错）与窄检查 2 项（B17、B20：命中固定句式才判）到默认检查；沿用「六份缺一即跳过跨文档项」机制，不另加开关；新增检查同步写进 `print_rules()` 与 `--rules` 输出；不改现有检查语义与退出码语义；票 03／06 列出的脚本漏洞一并修正（如 TP 漏排误判、位次污染、英文名漏检等，以阶段设计为准）。
- `numbering.json`：B5 七个系列 `checks.dangling_documents` 补齐六份文档文件名，其余配置不动。
- `numbering.py`：B9 只改 `ordered_refs` 剥离成对圆括号说明，与 `check_docs.py` 的 `proc_cases` 同规则，接口与退出码不变。
- `review_prep.py`（只读、自包含）：三个子命令 `prefilter`（候选预筛 B1～B4、B16、C10 字面值预筛、C2、C8 对照视图，只输出候选文本，不报错、不改退码）、`scan-legacy --keyword`（旧口径残留扫描，报命中位置）、`diff`（调用 `git diff` 输出变更条目清单、未归入条目的变更、引用旧条目编号清单与 diff 文本）；只在第 6 步由主流程调用，不参与退码、不进第 7 步门禁；显式 `encoding="utf-8"`，不输出非 BMP 与 `U+FE0F` 字符，报错带文档名与条目编号；不引用 `.scratch` 或本机绝对路径。
- 按流程走 `superpowers:brainstorming` + `shared-skills:detailed-design` 写阶段设计文档、技术检查、`superpowers:writing-plans` 写实施计划。

**完成判据**

- `check_docs.py` 新增硬检查与窄检查在默认运行中生效、`--rules` 输出与检查同源；对现有合格样本 `evals/test-case-design/` 的六份测评方案跑 `check_docs.py` 仍退 0、无新增误报；六份缺一份仍沿用跳过跨文档项机制。
- `review_prep.py` 三类功能跑通：对样例输入分别输出候选清单文本、旧口径命中位置、变更条目清单与 diff 文本，退出码 0 且不修改任何文件；输出不含非 BMP 与 `U+FE0F`。
- 现有 `tests/` 单测按需求范围外不在本阶段同步；其中与新硬检查冲突的旧夹具留待测评阶段更新。
- 阶段设计文档经用户批准，实施计划按流程确认后执行完毕。

### 阶段 4：判据文件与第 6 步规则文本（已完成）

> 结果：新建判据文件 `references/review-criteria.md`（判据唯一来源，四段全量迁入＋依据核对＋两类语义一致性＋覆盖率独立重算与结果段）；`test-case-design/SKILL.md` 第 6 步改写为机械核对＋派 `criteria-checker` 独立复查全流程；`文档模板.md`、`覆盖率与完成准则.md`、`criteria-checker.md` 同步，`coding-workflow` 测评阶段「用户确认设计文档」停顿点已取消；`check_coverage` 空表放行并新增单测用例（116 例全过）；两处版本号抬至 `1.46.12`。阶段 4 设计（本地提交 `db4a564`）与计划（`stages/stage-plan-4.md`）已批准并执行完毕；交付前 `skill-judge` 对 `test-case-design`、`coding-workflow`、`numbering-manager` 复查并修完再复查，三包本次新引入剩余问题均为 0（未挑中旧问题只记录不修，已列在对话报告）。按用户全局规则与计划约束，本阶段代码与文档产物改动当前全部留在工作区未提交（阶段 4 设计文档提交 `db4a564` 已推送到 `origin/main`）。

**类型**：开发

**目的**

把 `test-case-design` 第 6 步独立复查改写成「主流程脚本机械核对 + 派 `criteria-checker` 按 `review-criteria.md` 判据文件复查」的完整规则，四段判据全包只留一份；同步调整 `criteria-checker` 的输入与返回通用规则、模板与覆盖率说明，取消 `coding-workflow` 测评阶段「用户确认设计文档」停顿点，并完成版本号提升。

**改哪些文件**

- `plugin/skills/test-case-design/references/review-criteria.md`（新建）
- `plugin/skills/test-case-design/SKILL.md`
- `plugin/skills/test-case-design/references/文档模板.md`
- `plugin/skills/test-case-design/references/覆盖率与完成准则.md`
- `plugin/agents/criteria-checker.md`
- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `plugin/skills/test-case-design/scripts/check_docs.py`（仅 `check_coverage` 空表放行一处，用户选定方案 A 后加入）
- `tests/test-case-design/test_check_docs.py`（同步新增空表放行用例）

**关键实现点**

- `review-criteria.md`：按 `criteria-checker` 判据文件形制（总则 + 编号条目「要回答／合格」）写入原四段全量条目（豁免／边界条款保留）、依据核对（只读源码、禁执行被测程序）、两类语义一致性（限本次变更条目）、覆盖率独立重算与完成准则达标判定（由子代理判并出不符合项，主流程只写表与按缺口回改）及结果段格式（每门技术一行 `技术（档位）｜覆盖项编号｜T｜N｜C`，无不符合项也给）；总则写明机械项由主流程脚本负责、旧口径残留扫描由主流程做。
- `SKILL.md` 第 6 步：改写第 57 行第 6 行、113、115 行，删去 117–123 行并指向 `review-criteria.md`；写明派 `criteria-checker`（`Agent` 工具，`subagent_type: "shared-skills:criteria-checker"`，传六份路径与判据文件路径）、`model` 规则（不传，用户当次明确指定才覆盖，注明别名映射随机器而异）；补提交规则、输入包 8 项、5 条防发散硬边界、核实分拣、改后回归与条件复检、第 6 步完成判据与简短汇报；覆盖率不再由主流程自检；引用阶段 3 定下的脚本命令、参数与输出格式。
- `文档模板.md` 第四节第 116–119 行删去与四段判据重复的文字、改为指向 `review-criteria.md`，保留栏目填写规则与「判据落在哪一层」两个取值定义；`覆盖率与完成准则.md` 第四节改为「子代理算、主流程写入」。
- `criteria-checker.md`：输入参数第 1、2 项措辞泛化、删去设计层专有说明；返回格式节加「判据文件要求计算结果段时按格式附末尾」的通用规则；`tools`、`model` 与其余判定规则不改。
- `coding-workflow/SKILL.md` 流程图第 77 行与「测评」段第 3 条取消「用户确认设计文档」；其它批准点与测评分流条款不动。
- `check_docs.py` 的 `check_coverage`：只在块在、表在、表头齐而 `body` 为空时记通过项并返回，块缺失、表缺失或表头缺栏仍报错，填入数据行后原有检查不动；`test_check_docs.py` 的 `CASES` 同步新增一条空表放行用例。
- 第 6 步提交与 `diff` 基线：第一次提交前先记基线提交号 `B0`（`git rev-parse HEAD`），再作普通本地提交；第 6 步内回第 4/5 步修改后再作普通本地提交（不 `--amend`），`review_prep.py diff` 显式传 `--base <B0> --head HEAD`。
- 交付前按 `CLAUDE.md` 在两处同步抬版本号最后一位。
- 按流程走 `superpowers:brainstorming` + `shared-skills:detailed-design` 写阶段设计文档、技术检查、`superpowers:writing-plans` 写实施计划。

**完成判据**

- `review-criteria.md` 形制正确、条目齐全（四段 + 三组新增 + 结果段格式 + 总则机械项声明）；全包检索四段判据只在 `review-criteria.md` 一份，`SKILL.md`、`文档模板.md`、`覆盖率与完成准则.md` 只有指向句、无复述。
- `SKILL.md` 第 6 步新规则齐全（派单、`model`、输入包、硬边界、核实分拣、改后回归、复检、完成判据、汇报、提交规则）且与阶段 3 脚本命令一致；`criteria-checker.md` 两处调整完成且 `tools`、`model` 未变；`coding-workflow/SKILL.md` 只改两处停顿点文字。
- `check_coverage` 对「块与表头齐、0 行数据」放行且对已填数据行严检不变，`test_check_docs.py` 全部通过，`check_docs.py` 对现有合格样本仍退 0。
- 版本号在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致并已抬最后一位。

## 依赖关系

- 阶段 1、阶段 2 在开发阶段前完成（不适用结论文档经用户确认并冻结）；判不适用不阻塞开发阶段。
- 阶段 4 依赖阶段 3：`SKILL.md` 第 6 步要引用的脚本命令、参数与输出格式在阶段 3 的设计中定下。
- 阶段 3、阶段 4 内部按 `superpowers:brainstorming`、`shared-skills:detailed-design`、`superpowers:writing-plans` 流程走；不设测评阶段（`测评: 不进行`）；全部阶段执行完后走交付前 `skill-judge` 复查（`skill-judge: 进行`）。

## 范围外

- 非 git 仓库的降级写法（不考虑）。
- 测评阶段与测试资产同步：`evals/test-case-design/` 的同步、`cases/*.yaml` 新增或修改、`tests/` 单测、存量 `numbering.json` 拷贝、新旧规则对照试跑。
- `skill-judge` 旧问题 6 条（用户选「先跳过」，只记录不修）：`test-case-design` 3 条、`coding-workflow` 3 条。
- C12 通用稿泄露落地方式名不脚本化。
- 不改六份测评方案的产物形态与份数，不改 `test-case-design/README.md`、`coding-workflow/references/criteria-checker-dispatch.md`，不调整 `effort`。
- 不取消或放宽 `coding-workflow` 测评阶段本身及其它测评分流条款，不改其它批准点。
- 不改第三方插件缓存、第三方 `superpowers` 源码、历史跑测产物 `evals/**/runs/`；设计审核与 builder check 技术检查改进归姊妹图。
