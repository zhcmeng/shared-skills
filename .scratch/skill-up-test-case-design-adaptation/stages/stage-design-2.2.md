# 阶段 2.2 设计：把运行与配置知识迁进 skill-upper

## 意图与目标

按 17 号票与用户 2026-12-09 的职责划分：**skill-up 的一切事实归 `skill-upper`，测试设计的一切归 `test-case-design`。**

- `skill-upper` 管：这个工具能落成什么、怎么配、跑起来实际什么样、跑测纪律。
- `test-case-design` 管：测什么、怎么设计、七份文档长什么样。
- 接口是第七份：`test-case-design` 决定它长什么样，`skill-upper` 提供往里填的事实。

划这条线的依据是「谁知道这件事」：skill-up 的能力与实况是**关于工具的事实**，最了解的是一向为它写说明书的 skill-upper；「钩子不生效意味着哪类用例跑不了」是**关于测试设计的判断**，归 test-case-design。原来的垫片把工具事实放在设计方，是职责错位——工具一变，改动落在不负责这个工具的技能里。

依据：[把「如何运行、如何配置」迁到 skill-upper](../issues/17-migrate-runtime-config-to-skill-upper.md)、[判官与被测会话相撞在 0.17.0 是否已解决](../issues/15-judge-session-collision.md)、[配置在生成时定好、运行时不再改](../issues/13-config-fixed-at-generation.md)。

## 现状

**`skill-upper` 是什么**：一个 Agent Skill，随 `skill-up` 仓库发布，源在 `skills/skill-upper/`，安装时拷到 `~/.claude/skills/skill-upper/`。**它与 `skill-up` 这个 CLI 同仓库但不同物**。

- `SKILL.md` 401 行，Step 0-8（装 → 定目标 → 写配置 → 校验 → 配凭据 → 跑 → 看报告 → 改技能）。
- `references/` 七份：`install.md`、`eval-yaml.md`、`case-yaml.md`、`judge-types.md`、`cli.md`、`migrate-anthropic.md`、`observations.md`。
- 全英文，命令式，表格多。README 写明「The canonical Skill instructions and references are in English」。
- 自带 12 个评测用例与 `evals/test_regression_scripts.py`，`make test-plugin` 跑后者。

**要迁的内容**：

| 来源 | 内容 | 进哪份新文档 |
|:---|:---|:---|
| `test-case-design/references/评测方案/skill-up/usage-notes.md`（135 行） | skill-up 的实况：一次运行怎么起、工作区、技能怎么装、Windows、字段与行为、`setup_steps`、路径 | `runtime-behavior.md` |
| 同目录 `credentials.md`（52 行） | 凭据怎么配 | `landing.md`（落成时才配凭据） |
| `test-case-design/references/实施方案与落成.md` 第二、三、五节与第四节一半 | 落成流程 | `landing.md` |
| `plugin/rules/skill-up-run-pass-criteria.md`（八条） | 跑测纪律 | `run-discipline.md` |

**不迁的**：`test-case-design/scripts/check_landing.py` 与它的测试**留在原处**（用户 2026-12-09 定）。理由：它依赖 `check_docs.py` 的文档格式契约——六份文档的文件名、各类编号的栏位表头、编号定义识别、第七份方案节与成品落点块解析、不可行覆盖项排除、报告输出。那是设计侧的领域知识，skill-upper 没有也不该有。搬过去的代价只有两种：把 `check_docs.py` 一并搬（skill-upper 于是要知道六份文档长什么样），或在 skill-upper 里重建一套解析（同一契约两处实现，漂移不报错）。两者都违反「一个事实一个出处」。

**留给 `test-case-design` 的**：一份 `references/评测方案/skill-up/方案说明.md`（用户 2026-12-09 定）。它**只写设计判断与指路，不存工具事实**：

- 写第七份的方案节时，要拿 skill-up 的哪些事实来判断「这条设计能不能原样落成」；
- 每条事实对应什么设计后果——「钩子不生效 → 靠钩子触发的用例跑不了原样」「装进去不等于会被唤起 → 判据要落在技能自己的触发词上」「`workspace_diff` 在非 git 工作区静默省略 → 差集类判据会落空」「多轮只收 `user` → 拿不到被测上一轮的回答」；
- 方案节的「说明」块该写哪几栏、怎么从这些事实推出「跑不了原样」那几条。

每条事实后面写「详见 `/skill-upper` 的 `references/runtime-behavior.md`」，不抄事实本身。skill-up 变更时这份通常不用动；只有设计判断本身变了才改。

**三份新文档的分工**：

| 文件 | 回答什么 | 什么时候读 |
|:---|:---|:---|
| `references/runtime-behavior.md` | 这个工具实际是什么样：能配什么、跑起来什么样、有什么限制 | 写第七份时（判断能落成什么）、落成时（查字段） |
| `references/landing.md` | 拿到第七份，怎么把配置摆出来并校验 | 落成时 |
| `references/run-discipline.md` | 跑几遍、什么算通过、发现问题怎么处置 | 跑之前、跑之后 |

**这次不碰 `skill-upper` 的任何现有文件**（用户 2026-12-09 定）。这是最强的约束，理由是同步成本：`skill-upper` 的源头是 `alibaba/skill-up` 仓库，将来 `git rebase upstream/main` 时，改动过的原有文件每一处都要手工合并；只新增文件则不产生冲突。已知的文档不准确处（Windows 说法、`--output-dir` 默认值），靠 `runtime-behavior.md` 里的「以本节为准」声明覆盖，不改原文。

## 不做

- 不改 `skill-up` 的 Go 代码（那是阶段 2.1 的范围）。
- 不改 `skills/skill-upper/` 之外的任何上游文件，除了 `CHANGELOG.md`。
- **不修改 skill-upper 已有文件的正文**（用户 2026-12-09 定）：`install.md`、`cli.md`、`eval-yaml.md`、`case-yaml.md`、`judge-types.md`、`migrate-anthropic.md`、`observations.md` 一字不动。`SKILL.md` 只做最小插入——加指针行、加一条入口、加版本说明，约十行，不动任何现有段落。这样后续从上游同步时冲突面最小。
- 现有文档里已知不准确的地方（`install.md` 与 `SKILL.md` 第 171 行的 Windows 说法、`cli.md` 的 `--output-dir` 默认值）**不在原处改**，改为在 `runtime-behavior.md` 里显式写「这几处以本文为准」，并列出正确说法与出处（`skill-up run --help` 实测）。原文件留着，靠新文件的权威声明覆盖。
- 不把中文内容原样搬过去——新文件用英文，与现有 references 一致（用户 2026-12-09 定）。**例外**：`test-case-design` 里保留的 `方案说明.md` 仍用中文，与本仓库其他技能文档一致。
- **不新增 live 评测用例**（用户 2026-12-09 定）：不加 `evals/cases/*.yaml`，`evals/eval.yaml` 不动。迁移结果用确定性脚本测试与配置校验验证。
- 不向上游 `alibaba/skill-up` 发任何东西。
- 不改 `skill-upper` 的触发词与 Step 0-5、Step 8 的内容。
- **不动 `test-case-design`**：本阶段只改 `skill-up` 仓库；本仓库那边留到阶段 3。

## 考虑过的做法

| 做法 | 取舍 |
|:---|:---|
| **只新增文件 + `SKILL.md` 最小插入（已选）** | 三份新 reference 承载全部新知识；`SKILL.md` 只加十行指针。上游更新时冲突面最小，`install.md`、`cli.md` 等七份一字不动 |
| 改现有 references 的正文 | 能消除 Windows 与 `--output-dir` 那两处不准的说法，但每次同步上游都要手工合；改为在新文件里声明「以本节为准」 |
| 全补进现有七份 references | 会把 `eval-yaml.md` 那几份变成大杂烩，且改动面落在上游文件上 |
| 全写进 `SKILL.md` | 已有 401 行，再加两百多行会淹没 Step 0-8 的主线，且改动面最大 |

## 详细设计

### 1. 新增 `references/runtime-behavior.md`

**职责**：skill-up 跑起来**实际是什么样**——不是字段表（那在 `eval-yaml.md`、`case-yaml.md`、`judge-types.md`），而是实跑与读源码得到的、那几份没写的行为与限制。

内容按七块，来源是 `usage-notes.md` 与 `credentials.md`：

| 块 | 写什么 |
|:---|:---|
| **How a run starts** | 被测那边实际跑的命令、`disableAllHooks`、权限全开、`--resume`；常驻上下文只能走工作区根的 `CLAUDE.md` |
| **Workspace** | 临时工作区怎么建；`workspace_diff` 在非 git 工作区静默省略；夹具权限位；点文件不跳过；工作区外文件要主动补 |
| **Skill installation** | 装到 `.claude/skills/`、走本地技能道、目录名取自 frontmatter `name`；跳过 `evals/` 子树；装进去不等于会被唤起 |
| **Windows** | 原生支持（`install.md` 的「不支持」指的是它自己的安装脚本）；script judge 按扩展名分派；`.sh` 判官的 bash 查找顺序；`.ps1` 只在 Windows 目标 |
| **Field behavior** | `--workspace`、`--no-delete`、`--cleanup-sessions`、`agent_home`、`judge.context.profile`、`judge.output.mode`、mocked MCP、`expect` 门控、`report.formats`、`--output-dir` 默认值——`/skill-upper` 原来那几份没写全的，与实测对不上的 |
| **`setup_steps`** | 在 `type: none` 下照样跑；固定次序；批次级每条跑一遍 |
| **Path resolution** | 相对路径的基准是技能根；找不到时退让到 `eval.yaml` 上一层的规则与警告；多轮只收 `user` 角色 |
| **Corrections to the existing references** | 现有文档里不准确、但按「不改原文件」原则保留的几处，在这里写正确说法并声明「以本节为准」：① Windows——官方安装脚本只支持 macOS/Linux，但 `skill-up` 本身可在 Windows 上运行；② `--output-dir` 默认值是技能目录旁的 `<skill-name>-workspace`（`skill-up run --help` 实测），不是 `eval.yaml` 所在目录；③ 凭据：`agent_home: temporary` 只认环境变量，不读 `credentials.yaml`。每条标出处与核对日期 |

**写法**：英文，事实陈述。每条尽量带「怎么知道的」——实测日期加版本，或源码分析的版本。不写「你应该怎么做」，那是 `landing.md` 与 `run-discipline.md` 的事。

**不写**：对测试设计的影响判断。例如「钩子不生效」这条事实写在 `runtime-behavior.md`；「所以靠钩子触发的用例跑不了原样」这条判断写在 `test-case-design` 的第七份写作指导里。

**与现有文档的关系**：不重复 `eval-yaml.md`、`case-yaml.md`、`judge-types.md` 已写清的字段说明，只写它们没写到的行为与限制。冲突处在 Corrections 一节里点名。

### 2. 新增 `references/landing.md`

**职责**：回答「手上有一份第七份实施方案规格说明，怎么把它变成盘上能跑的配置」。

内容按六块：

| 块 | 写什么 |
|:---|:---|
| **What to read** | 读四样：六份通用稿、第七份、本技能的 `runtime-behavior.md`、`references/cli.md` 与 `eval-yaml.md` 的字段表。**先读 `runtime-behavior.md` 的 Corrections 一节**——`cli.md` 与 `install.md` 里有几处与实际不符（Windows 支持、`--output-dir` 默认值），那几处以 Corrections 为准 |
| **Write the configuration** | `eval.yaml`、用例配置、夹具落到第七份「编号落到哪」那张表点名的路径；编号照抄（连字符写不成换下划线、不补零、一条一个号）；配置取值按第七份的「说明」块，不在这里重新决定 |
| **Validate before anything else** | 每写出一份 `eval.yaml` 就跑 `skill-up validate <path>`，看到 `✓ eval.yaml is valid` 再往下。加载期或校验期报错时回到配置修，不往下走 |
| **Fill the landing table** | 回来补第七份方案节末尾的「成品落点」表，一行一个成品路径 |
| **Check the landing** | 落成后自检：配置能过 `skill-up validate`、第七份的「成品落点」表每一行都指得到盘上的文件。**不涉及任何外部脚本**——skill-upper 不知道有谁在用它 |
| **Record deviations** | 落成时哪几条没照原样落、偏在哪、为什么，写进第七份的「说明」块 |

**凭据配置**：从 `credentials.md` 迁入，作为 `landing.md` 的一节。**只写怎么配，不写怎么读**：不打开、不打印 `credentials.yaml`，需要确认时只检查相关环境变量是否非空（与 `SKILL.md` Step 5 的安全要求一致）。

**依赖**：字段细节指 `eval-yaml.md`、`case-yaml.md`、`judge-types.md`；运行时行为指 `runtime-behavior.md`。不抄一遍。

### 3. 不迁 `check_landing.py`，也不在 skill-upper 里提它

见「要迁的内容」一节末段：它绑定 `check_docs.py` 的文档格式契约，留在 `test-case-design/scripts/` 不动，脚本与测试都不迁。

`landing.md` 里**一个字都不提**这个脚本，也不提 `test-case-design` 这个技能名。依赖方向只能是「设计侧知道执行侧」，反过来就错了。落成对照是设计侧对自己产物的自检，写在 `test-case-design` 那边（阶段 3 处理）。

### 4. `SKILL.md` 的最小插入

**原则：只加行，不改句。**插入总量控制在十行内，且每处都是独立的一行或一个小标题下的两三行，不与现有段落混排——这样上游改 `SKILL.md` 时几乎是纯追加冲突，好合。

| 位置 | 插入什么 |
|:---|:---|
| Step 6 标题下、现有正文之前 | 一行：跑之前先读 `references/run-discipline.md` |
| Step 7 标题下、现有正文之前 | 一行：判据明细与同一批多回的区分见 `references/run-discipline.md` |
| 「Choose the requested workflow」小节 | 一个小项：**Landing a design** —— 手上有实施方案规格说明、要落成评测配置时，走 `references/landing.md` |
| Step 0 的版本检查行之后 | 一行：需要 `skill-up` 0.17.1 或更高 |
| 末尾 References 清单 | 三行，列出 `references/runtime-behavior.md`、`references/landing.md`、`references/run-discipline.md` |

**不改**：Step 0-5、Step 8 的任何现有句子；`description`；现有 References 的七行。

### 5. 测试与验证（不加 live 评测用例）

**不加** `evals/cases/*.yaml`，`evals/eval.yaml` 不动（用户 2026-12-09 定）。**也不迁 `check_landing.py` 及其测试**（见第 3 节）。迁移结果用两项验证：

| 验证 | 做法 |
|:---|:---|
| **新增文件能被引用** | `skill-up validate --skill skills/skill-upper` 通过——它查正文引用的 `references/`、`scripts/` 路径是否都在盘上。三份新 reference 与 `SKILL.md` 的插入正好是它管的范围 |
| **现有测试不回退** | `python3 skills/skill-upper/evals/test_regression_scripts.py` 通过；`make test-plugin` 通过 |

**不需要**新的测试文件：本阶段只加文档，没有可执行逻辑。

### 6. 版本与分支

- 前置：阶段 2.1 的 `fix/session-id-lookup` 合进 `main`（当前 `main` 落后 `origin/main`，先 `git fetch` 再切）。
- 从 `main` 切 `feat/skill-upper-landing`。
- `CHANGELOG.md` 的 `[Unreleased]` 加 Added 条：三份新 reference、落成入口。
- 打标签 `v0.17.2`。
- 本机 `~/.claude/skills/skill-upper/` 从仓库的 `skills/skill-upper/` 同步一份过去。

## 完成判据

- `skills/skill-upper/references/runtime-behavior.md`、`landing.md` 与 `run-discipline.md` 存在，全英文。
- `runtime-behavior.md` 含七块事实加一节 Corrections；不夹带设计判断。
- `run-discipline.md` 含八条纪律加「配置在生成阶段定稿」。
- `landing.md` 含六块，其中有独立的 validate 步骤；全文**零** `test-case-design`、`check_landing` 字样——skill-upper 不知道设计侧的存在。
- `SKILL.md` 只有五处插入，总量不超过十行；`git diff` 里没有删行或改句。
- **`install.md`、`cli.md`、`eval-yaml.md`、`case-yaml.md`、`judge-types.md`、`migrate-anthropic.md`、`observations.md` 七个文件 `git diff` 为空。**
- **`scripts/` 下没有新增文件**：`check_landing.py` 留在 `test-case-design`，不迁。
- `evals/cases/` 与 `evals/eval.yaml` 无改动；`evals/` 下没有新增测试文件。
- `skill-up validate --skill skills/skill-upper` 通过。
- 版本 `v0.17.2` 已打、已推 `origin`。
- 本机 `~/.claude/skills/skill-upper/` 是新版（三份新 reference 都在）。
- **本阶段不动本仓库**：`shared-skills` 的 `git status` 里不应有 `plugin/` 下的改动；`方案说明.md` 留到阶段 3 写。

## 留给实施者的

- `runtime-behavior.md`、`landing.md`、`run-discipline.md` 内部的小节顺序与措辞。
- Corrections 一节的具体措辞与出处标注格式。
- `SKILL.md` 五处插入的确切位置（贴着现有小标题放，别插到段落中间）。
