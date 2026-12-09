# 把「如何运行、如何配置」迁到 skill-upper

Type: grilling
Status: resolved

## Question

用户 2026-12-09 定：把「如何运行、如何配置」的知识，以及 `test-case-design` 垫片（`references/评测方案/skill-up/` 三份）里同类的知识，**迁到 `skill-upper`**；用户打算自己 fork 并修改它。

要定的是这七件事：

**一、边界怎么切。** 垫片里的内容不全是「如何运行、如何配置」，有些是**设计时的约束**。按内容分三类：

| 类 | 例子 | 该去哪 |
|:---|:---|:---|
| 纯运行/配置 | `agent_home` 怎么配、`judge.output.mode` 怎么写、`timeout_seconds`、报告格式、凭据怎么配 | skill-upper |
| 设计约束 | 「钩子一律不生效」「装进去不等于会被唤起」「判官读不到 workspace 外文件」——这些影响**判据怎么写** | 留在 test-case-design |
| 坑与实测 | 「夹具不跳过点文件」「工作区不是 git 时差集静默省略」 | 两边都可能要；按它是「配置时要知道」还是「设计要知道」判 |

这条分界线要划清：不是整个垫片搬走，是按类拆。

**二、迁到 skill-upper 的哪个位置。** 三个选项：

- A：补进现有 `references/` 的对应文件（`eval-yaml.md` 补字段行为、`cli.md` 补命令细节、`install.md` 补凭据）。
- B：新增一份 `references/runtime-notes.md`，集中放运行时的实际行为与坑。
- C：补进 `SKILL.md` 正文。

**三、规则文件怎么办。** `plugin/rules/skill-up-run-pass-criteria.md` 里的内容有两类：

- **纪律**：跑 3 遍逐遍停、`pass_threshold: 1.0`、并发原则、清 Minor、ERROR 归谁——这是**本仓库的交付口径**，不是 skill-up 的通用事实。
- **做法**：`--output-dir` 取时间戳、`--iteration 0` 的用法、判据明细在 `grading.assertion_results`——这些是「如何运行」。

纪律留在规则文件；做法要迁吗？迁走之后规则文件只剩「跑几遍、什么算通过」，具体命令还得回头找。

**四、迁完之后 test-case-design 剩什么。** 11 号票定的边界是「指导怎么写、不指导怎么跑」。按本票迁完之后：

- `references/评测方案/skill-up/` 三份文件还留吗？留的话只剩「设计约束」类内容。
- 12 号票的清理清单是在「垫片留运行知识」前提下做的，**要重做**。
- `SKILL.md` 第 36、165 行「跑起来看结果照结论改判据是 `/skill-upper` 的活」要不要改？（11 号票判不改，本票可能要重开）

**五、13 号票那四处怎么办。** 13 号票要把规则文件里的「跑完再改配置」四处改成「生成时定好」。如果运行知识整体迁去 skill-upper，这四处的落点可能要变。

**六、怎么改 skill-upper。** 已知事实：

- `skill-upper` 就在 `skill-up` 仓库里（`skills/skill-upper/`），**不用再 fork 一次**——阶段 2.1 已经 fork 了 `zhcmeng/skill-up`。
- 安装副本在 `~/.claude/skills/skill-upper/`，没有 `.git`，是拷贝出去的，改完要同步。
- 它自带 12 个评测用例（`skills/skill-upper/evals/cases/`）与 `skills/skill-upper/evals/test_regression_scripts.py`，`make test-plugin` 会跑后者。
- 版本号沿用 `skill-up` 仓库的 tag（`v0.17.1` 已在本地），改 skill-upper 要不要再打一个 tag、抬到 `v0.17.2`？
- 改动要不要加评测用例（改的是技能正文，按它自己的纪律应该加回归）？

**七、和阶段 2.1 的关系。** 阶段 2.1 的分支 `fix/session-id-lookup` 还没合进 `main`。本票的改动从哪切分支、要不要等它合入？

## Evidence

- 用户 2026-12-09 定：「将如何运行、如何配置及 test-case-design 中垫片中如何运行、如何配置的迁移到 skill-upper，我打算自己 fork 并修改。」
- `skill-upper` 的 `SKILL.md` 401 行、`references/` 七份共 1347 行；Step 5 凭据、Step 6 跑、Step 7 报告是它的运行说明。
- `test-case-design/references/评测方案/skill-up/` 三份：`usage-notes.md` 135 行、`credentials.md` 52 行、`README.md` 15 行。
- 12 号票的清理清单（`issues/12-cleanup-inventory.md`，83 条）是在「垫片保留运行知识」前提下做的。
- 11 号票判「技能边界不改」；本票可能推翻。
- 阶段 2.1 已 fork `zhcmeng/skill-up`，分支 `fix/session-id-lookup`，标签 `v0.17.1`。

## 待定

上面七条。其中第一条（边界怎么切）决定后面所有事，先定它。

## Answer

**用户 2026-12-09 定：运行与配置知识全部迁进 `skill-upper`；`test-case-design` 只出文档。**

前提：`skill-upper` 是用户自己 fork 维护的（`zhcmeng/skill-up` 仓库的 `skills/skill-upper/`），不考虑其他使用者，所以本仓库的交付口径可以写进去。

### 新的分工

| | `test-case-design` | `skill-upper` |
|:---|:---|:---|
| 管什么 | 测什么、怎么设计、怎么排规程 | 怎么用 skill-up：配置格式、命令、落成、跑测、报告、按失败改技能 |
| 产出 | 六份设计文档 + 第七份实施方案规格说明 | 盘上可跑的配置 + 跑测结果 |
| 落成 | **不做** | 读第七份，把它变成配置 |
| 跑测 | **不做** | 按纪律跑、判、报告 |
| 评测方案 | 第七份保留「每个方案一节」的多方案结构（用户 2026-12-09 定，不简化） | 读第七份时先认方案节名 |

接口是**第七份文档**：`test-case-design` 写「应该落成什么样」，`skill-upper` 照它做。

### 迁进 skill-upper 的内容

**新增 `references/landing.md`**：「从设计稿落成配置」的完整流程——读哪几样、摆什么、补哪张表、跑哪个对照。内容来自：

- `test-case-design/references/实施方案与落成.md` 的第二、三、五节；
- 同文件第四节里「落成对照」那一半（「成品落点」的形制留设计侧）；
- `test-case-design/scripts/check_landing.py`（508 行）与它的测试 `tests/test-case-design/test_check_landing.py`；
- 垫片里的配置知识：`agent_home`、`judge.output.mode`、`judge.context.profile`、报告格式、`skills` 层级、`setup_steps` 次序、路径基准、凭据写法。

**新增 `references/run-discipline.md`**：跑测纪律，内容来自 `plugin/rules/skill-up-run-pass-criteria.md` 的全部八条——跑 3 遍逐遍停、清 Minor、`pass_threshold: 1.0`、并发原则、`agent_home`、ERROR 归谁、判据明细在哪、同一批多回怎么分辨。加上 13 号票的结论「命令行允许、改配置禁止」与「配置在生成阶段定稿」。

**`SKILL.md` 改动**：

- Step 6（跑）与 Step 7（报告）各加一句指向 `references/run-discipline.md`；
- 新增一条落成入口，指 `references/landing.md`；
- 版本说明写明需要 skill-up 0.17.1 或更高。

**评测**：加回归用例（用户 2026-12-09 定），验「照第七份落成」与「跑测纪律在场」。现有 12 个用例与 `test_regression_scripts.py` 不回归。

### `test-case-design` 删到什么程度

- `references/评测方案/skill-up/` 三份垫片**整个目录删**。
- `references/实施方案与落成.md` 只剩「只出实施方案那一份」，文件名去掉「与落成」。
- `scripts/check_landing.py` 与其测试迁走。
- `description`、`SKILL.md` 第 30-36、61、65、69、89、126、161-167、204 行的落成表述全部删掉或改写。
- 第七份保留，多方案结构不变。

### 规则文件

`plugin/rules/skill-up-run-pass-criteria.md` **删除**。连带：

- `.claude/rules/skill-up-run-pass-criteria.md` 同步副本删除；
- `checks/verify.d/25-rules-sync.sh` 第 72 行的双副本检查列表去掉它；
- 之前各票里「规则文件怎么改」的结论全部作废，内容以 `references/run-discipline.md` 为准。

### 分支与版本

- `skill-upper` 在 `skill-up` 仓库里（`skills/skill-upper/`），与阶段 2.1 改的 `internal/agent/` 同仓库不同目录，不要混为一谈。
- 先把阶段 2.1 的 `fix/session-id-lookup` 合进 `main`，从 `main` 切 `feat/skill-upper-landing`。
- 版本抬到 `v0.17.2`。

### 对已有票与阶段的影响

| 对象 | 原结论 | 现在 |
|:---|:---|:---|
| 11 号票（技能边界） | 不改，维持「指导怎么写、不指导怎么跑」 | 方向对，但**落成也迁走**，比原结论更彻底 |
| 12 号票（垫片清理清单 83 条） | 按「删／留部分／留」清理 | **作废**：不是清理，是三份全删、内容迁走 |
| 13 号票（改四处） | 改规则文件 33、36 行与 `usage-notes` 95、107 行 | 规则文件删了，内容改为写进 `references/run-discipline.md` |
| 14 号票（生成阶段怎么定值） | 并发用现有判据、超时默认 300、第七份「说明」块定死 | 结论保留，落点从规则文件改为 `references/run-discipline.md` |
| 阶段 3 设计 | 改本仓库的文档、模板、规则、垫片 | **大部分作废**，要按本票重写 |
| 新增阶段 2.2 | — | 改 `skill-upper`：新增两份 reference、改 `SKILL.md`、迁脚本、加评测用例、抬 `v0.17.2` |

## 补充：执行期间改掉的四处（2026-12-09）

原 Answer 写完之后，讨论与实施中又定了四件事，与上文不符。**以下文为准。**

### 1. `check_landing.py` 不迁

原计划把它和测试迁进 `skill-upper`。**改为留在 `test-case-design`。**

理由：它依赖 `check_docs.py` 的文档格式契约——六份文档的文件名、各类编号的栏位表头、编号定义识别、第七份方案节与成品落点块解析、不可行覆盖项排除、报告输出。那是设计侧的领域知识。搬过去只有两条路：把 `check_docs.py` 一并搬（`skill-upper` 于是要知道六份文档长什么样），或在 `skill-upper` 里重建一套解析（同一契约两处实现，漂移不报错）。两者都违反「一个事实一个出处」。

**依赖方向只能是「设计侧知道执行侧」**：`landing.md` 里一个字都不提这个脚本，也不提 `test-case-design` 这个技能名。落成对照写进设计侧的 `文档模板.md` 第十节，作为交付前自检。

### 2. 垫片目录保留一份 `方案说明.md`

原计划「三份垫片整个目录删」。**改为删掉 `usage-notes.md`、`credentials.md`、`README.md` 三份，新增一份 `方案说明.md`。**

理由：第七份支持多方案，skill-up 只是其中一种；「怎么写这一份的 skill-up 方案节」是设计知识，需要一个落点。这份只写判断与指路，不存工具事实——每条事实后面写「详见 `/skill-upper` 的 `references/runtime-behavior.md`」。skill-up 变更时它通常不用动，只有设计判断本身变了才改。

### 3. 不加 live 评测用例

原计划加两个用例验「照第七份落成」与「跑测纪律在场」。**改为不加。**

理由：`evals/cases/` 与 `evals/eval.yaml` 不动。迁移结果用 `skill-up validate --skill` 与 `git diff` 验证——本阶段只加文档，没有可执行逻辑，不需要新测试。

### 4. 不替换本机安装

原计划在完成判据里写「本机 `~/.claude/skills/skill-upper/` 同步为新版」。**改为只打离线包，不碰本机安装。**

理由：用户 2026-12-09 定。安装由 `C:/Study/offline-kit/skills/skill-upper.zip` 承担；本机那份保持原样。

### 修正后对阶段的影响

| 对象 | 上文写的 | 实际 |
|:---|:---|:---|
| 阶段 2.2 | 新增两份 reference、迁脚本、加评测用例 | 新增**三份** reference（`runtime-behavior.md`、`landing.md`、`run-discipline.md`）、**不迁脚本**、**不加用例** |
| 阶段 3 | 删整个垫片目录、迁走脚本与测试 | 删三份、**新增 `方案说明.md`**、脚本与测试**不动** |
| 阶段 2.3 | — | 新增：打离线包 `skill-upper.zip`，排除 `evals/` |
