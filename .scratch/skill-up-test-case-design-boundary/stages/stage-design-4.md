# 阶段 4 设计：两侧技能边界改造（test-case-design 收缩、skill-upper 接管）

依赖的全局设计：[architecture-design.md](../architecture-design.md)、[high-level-design.md](../high-level-design.md)。

## intent and the why

按入口分工票（01）、事实归属票（02）、落成接口票（03）、辅助资产票（04）、回灌边界票（05）、术语票（06）、README 票（07）、独立子代理票（08），把 `test-case-design` 收缩为只出六份测评方案，把原先住在它里面的落地方案、落成、跑测、按跑测结果改被测技能与相关资产迁到 `skill-upper`，把编号的发号、校验、对账与派生名字交给阶段 3 建成的 `numbering-manager`。两侧接口是六份固定文件名的测评方案，单向交接。

两边必须在一个阶段里设计：`skill-upper` 读六个固定文件名、写落地方案、传两份编号配置；`test-case-design` 产出六份与随产出的 `numbering.json`、校验时调编号技能。文件名、节名、命令、配置与退出码两边要对得上，分开设计会对不上。

## goals, non-goals, anti-goals

**判据 1（设计范围）**：这次设计的是两个技能包内的文件改动与它们在本仓库的脚本测试：

- `plugin/skills/test-case-design/`：`SKILL.md`、`references/流程.md`、`references/文档模板.md`、`references/文档示例.md`、`references/异常处理.md`、`scripts/check_docs.py`、新增 `numbering.json`、`README.md`；删除 `references/实施方案规格说明.md`、`references/评测方案/`（整目录）、`references/harness/`、`scripts/issue_ids.py`、`scripts/check_landing.py`、`compat.env`。`references/覆盖率与完成准则.md`、`references/技术选型与组合.md`、`references/技术/` 七份不改。
- `C:\Study\skill-up\skills\skill-upper\`：`SKILL.md`、`references/landing.md`、`references/run-discipline.md`、`README.md`、`README.zh.md`；新增 `references/harness-claude-code.md`、`references/skill-up-design.md`（原 `方案说明.md`）、`references/landing-exceptions.md`、`assets/implementation-spec-template.md`、`assets/implementation-spec-example.md`、`scripts/check_landing.py`、`scripts/check_landing_spec.py`、`scripts/prepare-local.sh`、`compat.env`、`numbering.json`。
- 本仓库测试：`tests/test-case-design/test_check_docs.py`、`tests/test-case-design/test_example.py` 按新边界改；`tests/test-case-design/test_issue_ids.py`、`tests/test-case-design/test_check_landing.py` 删除（`issue_ids.py`、`check_landing.py` 已删，它们的编号能力测试在 `tests/numbering-manager/test_numbering.py` 已有覆盖，缺口补进那一份）。
- 高层设计：本层不适用，没有场景编号与步骤可引；交接面是盘上 Markdown 文件、JSON 配置与命令行输出，与架构设计的模块表有一处对外暴露面不一致，见 constraints 的「上层约束的承接」。

**目标**：

- `test-case-design` 只产出六份测评方案与产出目录里的 `numbering.json`；不再有第七份、落地方案、落成、跑测的用法说明与指针。
- `skill-upper` 从 `shared-skills:test-case-design` 读六份测评方案，自己写落地方案；落成后依次 `skill-up validate` → 落地方案自检 → 编号对账，不重跑 `check_docs`。
- 编号的校验、派生名字、对账走 `numbering-manager` 的命令行；两份业务配置各归各：`test-case-design/numbering.json` 随产出目录，`skill-upper/numbering.json` 放技能目录。
- 失败归因五类、独立子代理五处、落成偏差与设计缺陷分开、两侧 README 分工段与术语对应落到文件上。

**非目标**：

- 不改 `skill-up` CLI 的 Go 代码与 `skill-upper` 的观察捕获、审查、迁移、安装功能内部实现。
- 不改 `numbering-manager`（阶段 3 已冻结）；不在编号技能里加落地方案格式或业务系列。
- 不改 `plugin/hooks/skill-up-check`、`checks/verify.d/`、`tests/prepare-local/`、安装副本；这些归阶段 5。
- 不改 `references/技术/` 七份领域内容，不改六份的文件名。

**反目标**：

- `test-case-design` 的技能正文、参考文件、脚本里再出现 `/skill-upper`、`skill-up`、落地方案、`check_landing`、`issue_ids` 这类用法说明与指针（六份禁用词表的检查项只剩具体环境名与出处词）。
- `check_docs.py` 在产出目录缺 `numbering.json` 时静默跳过编号检查。
- 两份脚本各写一套编号校验或派生名字规则；`skill-upper` 的落地方案自检去读编号配置或复刻六份契约。
- `skill-upper` 直接改六份测评方案，或把设计缺陷记成落成偏差。

## constraints

**判据 2（上层约束的承接）**：

| 架构约束 | 本设计的做法 |
|:---|:---|
| 六份测评方案只由 `test-case-design` 产出与修改；落成、跑测、按结果改被测技能只由 `skill-upper` 做 | `test-case-design` 删掉第七份与落成说明；`skill-upper` 的 `landing.md` 与 `SKILL.md` 只读六份、缺份停下；设计缺陷派独立子代理调用 `shared-skills:test-case-design` 改六份，不直接改 |
| 编号的发号、校验与对账只在 `numbering-manager` 里实现，其他模块调它的子命令 | `check_docs.py` 删掉非空、重复、连号、悬空、形制这些校验代码，改调 `numbering.py check --json` 与 `names --json`；`check_landing.py` 只读成品落点表、组装配置与参数，改调 `numbering.py reconcile`；两份脚本不再实现编号规则 |
| `numbering-manager` 不内置业务编号系列；两份业务配置各自维护，可多份合并；项目配置放产出目录、自动追加、只能新增系列 | `test-case-design/numbering.json` 写六份文档与七类系列定义；`skill-upper/numbering.json` 只写 `landing` 规则；`numbering.project.json` 是项目配置的文件名，存在才追加；`numbering-manager` 按前缀判重报错 |
| 调用方只传配置路径、不读配置内容 | `check_docs.py`、`check_landing.py` 只把配置文件路径传给编号技能，不解析 JSON；落地方案自检不读配置（见下） |
| 落成侧配置按前缀引用系列，不重复写系列定义 | `skill-upper/numbering.json` 的 `forward_series`、`backward_series`、`infeasible.series`、`infeasible.case_series` 只写前缀，合并时由编号技能校验引用是否在 `test-case-design/numbering.json` 里有定义 |
| 产出目录里的编号配置由 `test-case-design` 写出；缺了调用方停下报错 | `SKILL.md` 第 0 步建好产出目录后把本技能的 `numbering.json` 原样复制进去；`check_docs.py` 见不到它报输入错误（退出码 2） |
| 成品落点表只在 `skill-upper` 里读；对账时把落成状态与成品路径传给编号技能 | `skill-upper/scripts/check_landing.py` 解析 `Implementation Specification.md` 的成品落点块，算出 `landed`／`partial`／`not-yet` 与路径，传 `--landing-status` 与成品路径给 `reconcile` |
| `compat.env` 声明由 `skill-upper` 按 `skill-up-check` 的约定提供 | `compat.env` 迁到 `skill-upper/compat.env`，内容值 `skill_up_cli=0.17.0` 不变；`test-case-design/compat.env` 删除；hook 改读位置归阶段 5 |
| 技能正式内容不出现也不指向 `README`；`plugin/` 下不放测试材料；脚本纯标准库、只读、跨平台 | 两侧 `SKILL.md`、`references/`、`scripts/`、`assets/` 不写 `README` 字样；测试放本仓库 `tests/`；新脚本只用标准库、只读 |
| 技能之间只读约定的文件名与命令行 | `skill-upper` 按六个固定文件名读六份；跨技能调用只走 `test-case-design` 的产出文件与 `numbering-manager` 的命令行；不 import 对方脚本 |
| 部署形态：`plugin/` 整目录分发；`skill-upper` 装在 `~/.claude/skills/skill-upper` 或 `$CLAUDE_CONFIG_DIR/skills/skill-upper`，安装器排除 `evals/`；编号技能在插件的插件缓存里 | 新脚本、配置、主写作契约放 `skill-upper/scripts/`、`references/`、`assets/`，跟着 skill-up 的安装器走；测试与评测材料不进 `plugin/`、不进 `evals/`；`skill-upper` 与编号技能不在同一目录，所以 `check_landing.py` 要能接 `--numbering` 路径 |
| 六份测评方案的语言与文件名约定不变 | 六个文件名、正文中文、文件名英文都不动；模板与示例的改动只删第七份相关内容 |
| 引用 `shared-skills:language-idioms` 的语言判据 | 当前 `language-idioms` 只挂 Erlang（`references/erlang.md`），本次是 Python、bash 与 Markdown，没有可引用的条目；按 Python 标准库与既有脚本的写法写 |

除下面这一处外，本设计不改动架构设计里的任何一条约束。

**要回阶段 1 改的一处**：`architecture-design.md`「模块清单与职责」表里 `skill-upper` 的对外暴露面只列了 `SKILL.md`、`scripts/check_landing.py`、`scripts/prepare-local.sh`、`compat.env`、落成侧编号配置 `numbering.json`，没有列本设计按需求新增的落地方案自检脚本 `scripts/check_landing_spec.py`。已经按流程把 `architecture-design.md` 的 `Status` 退回 `draft`、在那一行的对外暴露面补上 `scripts/check_landing_spec.py`，重新走 builder check，等用户批准后冻结；冻结后再执行本设计。`test-case-design` 的暴露面 `SKILL.md`、六个固定文件名、`scripts/check_docs.py`、随产出目录的 `numbering.json` 与架构一致；`numbering.project.json` 是使用者放在产出目录的输入文件，不算该模块的对外暴露面，不算不一致。

**判据 13（非功能约束的详细层应对）**：`nonfunctional-requirements.md` 写明本需求不涉及非功能约束，没有逐条可对应的约束，本层无应对项。

## approaches

这一层需求与八张票没有指定，下面四处是本设计定的做法：

1. **`check_docs.py` 怎么调编号技能（采用 A）**
   - A. 子进程调 `numbering.py` 的 `check --json` 与 `names --json`（采用）：用公开命令行接口，两边可独立演进；代价是每次检查起子进程，脚本路径取同插件里的兄弟目录 `../numbering-manager/scripts/numbering.py`，找不到报输入错误。
   - B. `import` 编号技能的内部函数：省一次进程，但依赖内部实现、跨技能 import 与「只读约定文件名与命令行」冲突。
   - C. 把编号校验留在 `check_docs.py`：不用子进程，但两份实现迟早分叉，违反架构原则。
2. **落地方案自检查什么（采用 A）**
   - A. 只查结构（采用）：导语、落地方式节、三块次序、对账表在不在、成品落点块与表、出处词。它对应票 04 列的四项（导语、三块次序、对账表、成品落点），不读编号配置也不读六份的定义规则。代价：对账表有没有把六份里每个编号都写上，不由这个脚本机械核对，靠编号对账（六份 ↔ 成品）与作者遵守模板。
   - B. 复刻原 `check_impl` 的六类编号两向核对：要读六份定义或读产出目录的 `numbering.json`；前者重复六份契约检查、后者违反「调用方不读配置内容」。
   - C. 把该核对加进编号技能：阶段 3 已冻结，且编号技能不内建落地方案格式。
3. **`skill-upper` 调编号对账的入口（采用 A）**
   - A. `scripts/check_landing.py` 做薄包装（采用）：读成品落点表、判落成状态、拼两份配置路径、调 `reconcile`；落地方案格式的知识留在 `skill-upper`，编号规则留在编号技能。
   - B. 让模型每次直接跑 `numbering.py reconcile` 并手抄路径与状态：省一个脚本，但表怎么读、状态怎么判散在正文里，容易漏传配置或传错状态。
   - C. 把成品落点表的解析搬进编号技能：违反「编号技能不内建落地方案格式」的架构约束。
4. **编号技能脚本路径怎么找（采用 A）**
   - A. `check_docs.py` 用同插件的兄弟目录；`check_landing.py` 先看 `--numbering`，没给再试 `<skill-upper 技能根>/../numbering-manager/scripts/numbering.py`（两门技能拷在同一 `skills/` 目录时可用），都没有报输入错误并给出 `--numbering` 的用法（采用）。`skill-upper` 独立安装在 `~/.claude/skills/skill-upper`，与插件缓存里的编号技能不是兄弟，所以由模型从已加载的编号技能目录取路径传给 `--numbering`。
   - B. 在配置里写编号技能路径：配置里出现本机绝对路径，换机器就失效。
   - C. 扫描插件缓存取最新版本：版本目录不可控，找错版本不报错。

## the parts of the how they decided, as they decided them

### 接口

**判据 3（公开接口清单）**：对外只有命令行接口、固定的文件与配置约定；脚本不暴露 Python 库接口。命令行入口的签名（参数是字符串路径、路径列表是 0 个或多个路径、开关缺省为关；返回值是进程退出码整数）：

| 入口 | 签名 | 作用 |
|:---|:---|:---|
| `test-case-design/scripts/check_docs.py` | `check_docs.py <产出目录: 路径> [--rules: 开关]` | 六份契约检查 + 调编号技能做编号校验与目录名比对；`--rules` 打印判据 |
| `skill-upper/scripts/check_landing.py` | `check_landing.py <产出目录: 路径> [成品路径: 路径 ...] [--numbering: 路径]` | 读成品落点表、定落成状态、传两份配置调编号技能对账 |
| `skill-upper/scripts/check_landing_spec.py` | `check_landing_spec.py <产出目录: 路径>` | 落地方案自检：导语、落地方式节、三块次序、对账表在不在、成品落点、出处词 |
| `skill-upper/scripts/prepare-local.sh` | `prepare-local.sh <eval.yaml: 路径 ...>` | 生成同目录 `<配置名>.local.yaml`（原脚本迁入，命令以技能根为基准） |

数据文件接口（名称、作用、谁读谁写）：

| 文件 | 作用 | 读 / 写 |
|:---|:---|:---|
| `test-case-design/numbering.json` | 六份文件名与七类编号系列的定义、检查规则、派生名字模板 | 本技能维护；产出时复制进产出目录；编号技能与 `check_docs.py` 读 |
| `numbering.project.json` | 项目自己的编号系列（同 schema，只能新增系列的使用约定） | 使用者在产出目录提供，可选；调用方只传路径，编号技能读 |
| `skill-upper/numbering.json` | 落成侧编号规则（`landing` 块） | 本技能维护；对账时传给编号技能 |
| `skill-upper/compat.env` | skill-up 版本声明（`skill_up_cli=0.17.0`） | 本技能提供；`skill-up-check` hook 读（阶段 5 改读取位置） |
| `Implementation Specification.md` | 落地方案（落地方案的写作契约见模板） | `skill-upper` 在产出目录写；`check_landing.py`、`check_landing_spec.py`、编号技能的锚点检查读 |
| `skill-upper/assets/implementation-spec-template.md`、`implementation-spec-example.md` | 落地方案模板与填写示例 | 本技能维护；落成子代理写落地方案前读 |

与 `architecture-design.md` 的对外暴露面比对：`test-case-design` 的 `SKILL.md`、六个固定文件名、`check_docs.py`、`numbering.json` 一致；`skill-upper` 的 `SKILL.md`、`scripts/check_landing.py`、`scripts/check_landing_spec.py`、`scripts/prepare-local.sh`、`compat.env`、`numbering.json` 一致。`scripts/check_landing_spec.py` 原先不在架构文档的暴露面里，已按 constraints 的做法回阶段 1 补进架构文档并复核通过，文档退回 `draft`，待用户批准后恢复 `frozen`。`test-case-design` 的正文引用编号技能时写「编号技能 `numbering-manager`」与它脚本的相对路径 `../numbering-manager/scripts/numbering.py`（两门技能同装在 `skills/` 下）；`skill-upper` 点名 `shared-skills:test-case-design`（六份测评方案）与 `shared-skills:numbering-manager`（编号对账），只写技能名与被引文件名、节名，不写版本号。

**判据 4（输入输出契约）**：

| 接口 | 输入 | 输出与退出码 |
|:---|:---|:---|
| `check_docs.py <产出目录>` | 存在的目录；目录里有 `numbering.json`；六份测评方案；可选 `numbering.project.json` | 中文报告写标准输出：契约结果、一行编号技能检查结果（通过时打 `[通过] 编号技能检查通过：非空、重复、连号、悬空、形制`）、目录名比对结果与汇总。退出码 0 全过；1 有错误（契约错误、缺文档、编号问题、目录名对不上、禁用词）；2 用法或输入错误（参数不对、目录不存在、缺 `numbering.json`、编号技能脚本找不到、编号技能报输入错误、文档不是 UTF-8） |
| `check_docs.py --rules` | 无（不用产出目录） | 打印判据；退出码 0；从 `SKILL.md` 解析不到词表时退出码 2 |
| `check_landing.py` | 存在的产出目录；`Implementation Specification.md`（没有时按还没落成处理）；可选成品路径；`--numbering`；技能根下有 `numbering.json` | 由编号技能产出的对人阅读文本原样输出（正向、反向、引用锚点、提示、汇总）。退出码原样透传：0 一致；1 不一致；2 输入错误（含找不到编号技能、缺配置、没有路径且落点表也没写「还没落成」）；3 还没落成（没有落地方案，或成品落点表写着「还没落成」且没给成品路径；不是错，调用方跳过） |
| `check_landing_spec.py` | 存在的产出目录；目录里有 `Implementation Specification.md` | 中文报告写标准输出（错误、提示与汇总）。退出码 0 通过；1 有错；2 用法或输入错误（参数不对、目录不存在、缺落地方案） |
| `prepare-local.sh` | 一个或多个 `eval.yaml` 路径 | stdout 每个生成目标一行「已生成 <路径>」；stderr 提示以 `prepare-local: ` 开头（缺参数退 2，缺路径或技能目录退 1/2 同原脚本）；退出码 0/1/2 同原脚本 |

编号技能调用的输入输出按 `numbering-manager` 的 `references/commands.md`：`check` 的 JSON 形状 `{"ok": 布尔, "errors": [问题], "warnings": [问题]}`，`names` 的 JSON 形状 `{"procedures": [{"procedure": "TP-1", "names": [目录名, ...]}]}`，`reconcile` 用人读输出；退出码 2 的 JSON 是 `{"ok": false, "errors": [字符串]}`。问题对象仍是 `{"series", "rule", "message", "where"}`。

`check_docs.py` 把编号技能 `check --json` 的每条 `errors` 转成一条 `Report.err`：位置取问题对象的 `where`（为空时写「编号检查」），文字取 `message`；`check` 退出码 0 时打一行通过。`names` 的 `procedures` 里每项 `procedure` 是完整规程号（如 `TP-1`），按号对应到规程；`names` 退出码 2 时把它的 `errors` 逐条报成 `Procedure Specification.md` 的错误（配置是本技能自带的，走到这里只可能是文档内容不满足派生条件）。

**判据 5（错误表达）**：脚本的错误一律写标准输出、中文、一句说明可照做的动作，不抛未处理的异常堆栈。退出码含义见上表；`check_landing.py` 不改写编号技能的提示，只透传。`check_docs.py --rules` 打印更新后的规则（六份、禁用词两档、编号校验交给编号技能、派生名字调用 `names`）。

**判据 6（并发安全）**：四个命令行入口都能被多个调用方同时调用：是。三个 Python 脚本与 `prepare-local.sh` 都只读输入文件（`prepare-local.sh` 写各自的输出文件，沿用临时文件加改名的做法）；不写共享状态，不另存台账，没有要加锁或复制的共享可变状态。两个调用编号技能的脚本以 `subprocess.run(..., capture_output=True, text=True, encoding="utf-8")` 收结果，不共用临时文件。

**判据 7（接口宽度）**：公开接口是 4 个命令行入口与若干数据文件；按名字计 4 个（没有公开函数、公开类型与公开常量），不超过 20 个。入口参数（把可变长的「路径 ...」算作一个路径列表参数）：`check_docs.py` 1 个位置参数加 1 个开关（`--rules`），`check_landing.py` 2 个位置参数（产出目录、成品路径列表）加 1 个选项（`--numbering`），`check_landing_spec.py` 1 个位置参数，`prepare-local.sh` 1 个参数（eval.yaml 路径列表）；参数最多 2 个，选项最多 1 个，都不超过 4 个。公开签名里没有万能类型；数据文件是 JSON 与 Markdown，字段沿用编号技能的 schema（单个对象字段不超过 15 个）。

### 数据结构与状态

**判据 8（数据结构）**：

**1. `plugin/skills/test-case-design/numbering.json`**

```json
{
  "documents": [
    "Test Model Specification.md",
    "Test Case Specification.md",
    "Test Procedure Specification.md",
    "Test Data Requirements.md",
    "Test Environment Requirements.md",
    "Decision Basis.md"
  ],
  "series": [
    {
      "prefix": "TM-",
      "checks": {"contiguous": false, "dangling_documents": []}
    },
    {
      "prefix": "TCOV-",
      "define": {
        "headings": true,
        "bold": true,
        "table_columns": ["唯一标识符", "描述", "风险等级", "可追溯性"]
      },
      "checks": {"contiguous": false, "dangling_documents": []}
    },
    {
      "prefix": "TC-",
      "define": {
        "headings": true,
        "bold": true,
        "table_columns": ["唯一标识符", "目标", "输入", "预期结果"]
      },
      "checks": {"contiguous": false, "dangling_documents": ["Test Procedure Specification.md"]}
    },
    {
      "prefix": "TP-",
      "checks": {"contiguous": false, "dangling_documents": []},
      "derive": {
        "template": "tp{procedure:02d}-{position:02d}-TC-{case}-{name}",
        "procedure_series": "TP-",
        "order_field": "有序执行测试用例",
        "case_series": "TC-",
        "name_field": "英文名",
        "case_columns": ["唯一标识符", "目标", "输入", "预期结果"]
      }
    },
    {
      "prefix": "DATA-",
      "define": {
        "headings": true,
        "bold": true,
        "table_columns": ["唯一标识符", "描述", "重置需求"]
      },
      "checks": {
        "contiguous": false,
        "dangling_documents": ["Test Case Specification.md", "Test Procedure Specification.md"]
      }
    },
    {
      "prefix": "ENV-",
      "define": {
        "headings": true,
        "bold": true,
        "table_columns": ["唯一标识符", "测试环境项", "描述"]
      },
      "checks": {
        "contiguous": false,
        "dangling_documents": ["Test Case Specification.md", "Test Procedure Specification.md"]
      }
    },
    {
      "prefix": "DEC-",
      "define": {
        "headings": true,
        "bold": true,
        "table_columns": ["唯一标识符", "在哪一步", "决定", "考虑过的其他做法", "依据", "依据的来源"]
      },
      "checks": {"contiguous": true, "dangling_documents": []}
    }
  ]
}
```

- 七个系列都开 `require_nonempty` 与 `duplicate`（编号技能的缺省值，不写出来）；只有 `DEC-` 开连号（`contiguous: true`），其余六类容忍空号。
- 悬空引用只查三类：`TC-` 在测试规程规格说明里（规程排的用例要有定义处；对应表里的 `TC-` 由 `check_docs.py` 的对应表契约检查报，避免同一问题报两遍），`DATA-`、`ENV-` 在测试用例规格说明与测试规程规格说明里。其余系列的引用校验（覆盖项 ↔ 用例、追溯到模型、追溯表）留在契约检查里。
- 生成名字的模板与原 `--case-dirs` 一致：`tp<规程号两位>-<位次两位>-TC-<用例号>-<英文名>`。
- 定义处的识别口径与原 `check_docs.py` 相同：表格类（`table_columns` 非空）认表头含齐这些栏名的表首格，也认标题与加粗标签里的编号；`TM-`、`TP-` 不限定表格栏，沿用任何表的表首格、标题、加粗标签。
- 字段的类型、必填与缺省、未知字段的处理不在这里重定义，照 `numbering-manager` 的 `references/config.md` 与阶段 3 设计（未知字段、类型不对、没有系列定义、同前缀重复定义都由编号技能报退出码 2）；配置只读，脚本运行时不改它；没有版本字段，破坏性变更是两份业务配置（以及使用者的项目配置）与编号技能一起改。

**2. `C:\Study\skill-up\skills\skill-upper\numbering.json`**

```json
{
  "landing": {
    "forward_series": ["TM-", "TCOV-", "TC-", "TP-", "DATA-", "ENV-"],
    "backward_series": ["TM-", "TCOV-", "TC-", "TP-", "DATA-", "ENV-", "DEC-"],
    "infeasible": {
      "document": "Test Case Specification.md",
      "id_column": "覆盖项编号",
      "case_column": "覆盖它的用例编号",
      "series": "TCOV-",
      "case_series": "TC-",
      "marker": "不可行"
    },
    "anchors": {"document": "Implementation Specification.md"},
    "partial_marker": "还没落成"
  }
}
```

- 只有 `landing` 块：不带 `documents` 与 `series`，系列按前缀引用，合并时由编号技能检查它们在产出目录那份配置里有定义。单独传这一份给编号技能会因引用未定义与没有系列定义报退出码 2，说明两份配置必须一起传。
- 正向六类（定义了要在成品里出现），反向七类（成品里出现的号在六份里都要有定义处，`DEC-` 只反查）；不可行覆盖项按对应表剥掉，锚点文档是落地方案（`Implementation Specification.md`），部分落成的标记是「还没落成」。

**3. 项目配置 `numbering.project.json`**

放在产出目录、与主配置同级，文件名固定。内容与 `numbering.json` 同一 schema（字段、类型、必填与缺省、未知字段的拒绝都照 `numbering-manager/references/config.md`，未知字段由编号技能报退出码 2）；「只能新增系列」是写给使用者的约定，调用方不读配置内容，不另做校验。实际上编号技能按合并规则处理：项目配置里的 `series` 新增系列（与已有前缀重复时按「系列重复定义」报退出码 2），会被 `check_docs.py` 的编号校验按该系列的规则检查；对账时这些系列不在 `skill-upper/numbering.json` 的正向或反查名单里，不查它们，要查就把前缀加进落成侧配置的名单（架构设计：项目新增的系列要不要正向由落成侧配置决定）；项目配置里若写 `documents` 会并进文档集合，若写 `landing` 会在对账时与技能目录配置的 `landing` 冲突报退出码 2。`check_docs.py` 与 `check_landing.py` 检测到它存在就追加为第二份配置（对账时排在产出目录主配置之后、技能目录配置之前）；不存在就不传。

**4. 落地方案（`Implementation Specification.md`）的写作契约**

从原 `文档模板.md` 第十节与 `文档示例.md` 第七节迁到 `skill-upper/assets/`，文件名 `implementation-spec-template.md`（写作契约）与 `implementation-spec-example.md`（填写示例）。结构：一句导语；按落地方式分节（标题含「落地方式：」，如 `## 一、落地方式：skill-up`——「落地方式」是术语表给具体工具与环境组合的固定叫法，不用「方案」），每节三块按「通用稿的编号落到哪」（对账表）→「说明」→「成品落点」（表头一列「成品」，或那一块里的一句「还没落成」）的先后排。改动有三处：

- 「说明」块单列一节「落成偏差」：一行一条，写清五项——哪条编号或哪个字段、设计的写法、落成的做法、为什么偏、代价是什么；没有偏差也写明「无」。它记的是设计成立、只是落成摆法做不到原样的偏离；「跑不了原样」那几条保留原样，不算偏差；设计缺陷回 `test-case-design`，不记在这里。示例的说明块补一条落成偏差示例。
- 所有对 `/skill-upper` 的指路改成本技能内部文件（`references/skill-up-design.md`、`references/runtime-behavior.md`、`references/eval-yaml.md`、`references/case-yaml.md`、`references/landing.md`、`references/run-discipline.md`、`scripts/prepare-local.sh`），对 `test-case-design` 的指路写技能名与被引文件名、节名（不写版本号）。
- 模板里不再有「与六份通用稿冲突时以落地方案为准」以外的跨技能裁断规则；这一句留在导语里。

**5. 其它文件约定**

- 两侧新文件名与落点见「判据 1」的清单；`skill-upper/references/skill-up-design.md` 由原 `方案说明.md` 改名迁入并改内部指向；`references/harness-claude-code.md` 只留设计规则（输入栏第一轮以 `/技能名` 开头、多轮只在第一轮写、环境项写被测技能怎么进被测会话），机制事实改指 `runtime-behavior.md` 的 `## Skill installation` 与 `## User invocation`。
- 序列化：JSON 一律 UTF-8、键名 `snake_case`，脚本只读不写；Markdown 一律 UTF-8 中文正文。

**判据 9（状态与转换）**：脚本没有要记住的状态：无。每次调用现读现算，不落盘、不存台账。`check_landing.py` 把落地方案、成品落点块与命令行路径映射成传给编号技能的状态：

| 情形 | 成品路径 | `--landing-status` | 退出码 |
|:---|:---|:---|:---|
| 产出目录里没有落地方案 `Implementation Specification.md`（命令行给没给路径都一样） | 不传 | `not-yet` | 3（配置有错时 2） |
| 给得出成品路径：命令行给了就用命令行的，否则取成品落点表列出的；落点表同时列了路径又写着「还没落成」 | 传 | `partial`（正向缺失降成提示） | 透传（0/1） |
| 给得出成品路径，落点表没有同时列路径与「还没落成」（含落点表未列路径、命令行点了路径） | 传 | `landed` | 透传（0/1） |
| 没有成品路径且落点表块里写着「还没落成」 | 不传 | `not-yet` | 3（配置有错时 2） |
| 没有成品路径且落点表块里也没有「还没落成」（没表、或块缺失） | 不调编号技能，报「没拿到成品路径」 | — | 2 |

落点表把「还没落成」写进了「成品」栏那一格时，照原判法记成「有这句话」、不当路径；只记这一种、继续看别的节。

### 处理逻辑与错误

**判据 10（算法与判断顺序）**：

**A. `check_docs.py` 的处理顺序**

1. 解析参数：`--rules` 直接打印判据（见 B）；否则要一个产出目录。参数不对或目录不存在：退出码 2。
2. 从 `SKILL.md` 现解析两张词表：「必须照写的几个词」右列（下限 5 个）与「六份里不许出现的东西」左列（现在只有三个具体环境名，下限改为 `len(ENV_WORDS)` 即 3 个）。解析不够数 → 退出码 2，提示改表没改对。
3. 检查 `<产出目录>/numbering.json` 是普通文件；缺了 → 退出码 2，提示把本技能目录下的 `numbering.json` 原样复制进产出目录；项目另有编号惯例时另放 `numbering.project.json`。配置文件列表 = `[<产出目录>/numbering.json]`，`<产出目录>/numbering.project.json` 存在就追加。
4. 找编号技能脚本：`Path(__file__).resolve().parent.parent.parent / "numbering-manager" / "scripts" / "numbering.py"`；不存在 → 退出码 2，提示同插件安装不完整、重装。
5. 读六份文档：缺哪份记一条「缺这份文档」错误；一份都没有 → 打印旧有的提示并退出码 1；文件不是 UTF-8 或读不了 → 退出码 2。按原逻辑算 `defined` 集合（`defined` 只供契约检查按表取编号与比行数，不承担编号校验规则）。**六份不齐（有缺的）时**：编号校验与目录名比对整块跳过（编号技能在有文档缺失时会因差引用文档读不到报退出码 2，不能让它把「缺一份文档」的错误变成输入错误），打印一行提示「六份不齐，编号检查与目录名比对跳过——把缺的补齐再跑」，契约检查照旧对读到的文档做，最后退出码 1。
6. 六份齐全时跑编号校验：`[python, numbering.py, "check", <产出目录>, "--config", 每份配置..., "--json"]`。
   - 退出码 0：记一行通过 `rep.ok("编号技能检查通过：非空、重复、连号、悬空、形制")`。
   - 退出码 1：解析 JSON，`errors` 每条转一条 `Report.err`（位置 `where`，文字 `message`）。
   - 退出码 2：解析 JSON 的 `errors`（不是 JSON 就打印原文），逐行打印，立即停止后续检查，退出码 2。
   - 其它退出码或输出解析不了：按输入错误立即停止，退出码 2 并打印原文，不当成未处理异常。
7. 契约检查（保留的原六份检查组）：
   - 测试模型规格说明：栏目齐、英文名数量与形制、「依据 → 模型」对应表指得到每个模型；不再查模型编号的重复与非空（编号技能做）。
   - 测试用例规格说明：覆盖项表与用例表的栏目、英文名、必填三栏、判据落层取值；对应表覆盖项与用例两向核对、不可行与留空、孤儿用例；覆盖率自检表；顶层小节提示；不再查 `DATA-`／`ENV-` 悬空引用、覆盖项与用例的重复与非空（编号技能做）。
   - 测试规程规格说明：栏目、英文名、执行器与改动文件取值、执行器与判据落层的对应、「有序执行测试用例」切块、各批表列全规程、用例排全；用例目录名比对改走 `names`（见第 8 步）；不再查 `DATA-`／`ENV-` 悬空引用、`TC-` 悬空引用（编号技能做）、规程编号的重复与非空。
   - 测试数据需求、测试环境需求：表头、行数与编号数、空栏、英文名、定义了却没人引用的提示；不再查重复与非空。
   - 决策依据：两块分得对、栏目齐、行数、只增不改的那类行；不再查连续与重复（编号技能做）。
   - 禁用词与出处：从 `SKILL.md` 两表现解析；具体环境名查五份（不查 `Decision Basis.md`），`LEAKED` 六个词查六份；不再解析、不再查落地方式词。相关提示文案改为「没有禁用词，也没带技能的节号与出处」。
8. 派生目录名比对（六份齐全且测试规程规格说明存在时）：用同一组配置跑 `[python, numbering.py, "names", <产出目录>, "--config", ..., "--json"]`。
   - 退出码 0：解析 `procedures` 为 `{规程号: [目录名...]}`。对「各批落到哪」表里执行器是控制器或子代理的行（原判法不变）：这一行的规程栏必须恰好一条规程；「用例目录名」栏按顿号或逗号切开后，必须与 `names` 给出的那条规程的名单**逐项相同**（顺序、条数、每个名字），不一致时报出缺的、多的与对不上的条目；执行器是脚本的行不查；表里没有执行器栏时保留原提示。
   - 退出码 2：把 JSON 的 `errors` 逐条报成测试规程规格说明的错误（如规程没写「有序执行测试用例」栏、引的用例没有定义处、英文名为空、位次超位宽），跳过逐行比对。
9. 打印错误与提示数，退出码 0 或 1；summary 文案沿用原脚本并补上编号检查与目录名的结果。

10. 删掉的函数：`check_refs`、`check_numbered`、`check_contiguous`、`duplicate_defs`、`dup_brief`、第七份相关的 `check_impl`、`check_place`、`impl_scheme_sections`、`impl_block_heads`、`impl_place_block`、`without_notes`、以及只被它们用的常量（`IMPL_*`、`PLACE_*`、`NOT_YET`）。

**B. `check_docs.py --rules` 的更新**

打印内容按新口径改：六份文档；两张词表（必须照写的词；具体环境名三个，说明记过程的 `Decision Basis.md` 不查；`LEAKED` 六个）；「不认任何落地方式（不写落地方式的名字、它自己的配置文件名、它给判据留的目录名）」作为一条不举词的通用规则写出来，并说明后半条不是机械检查项；编号校验（非空、重复、连号、悬空、形制）由编号技能按产出目录的 `numbering.json`（与可选的 `numbering.project.json`）做、目录名由编号技能的 `names` 派生；认的栏目、节标题、写死的取值与形制不变；删掉第七份相关的几条；退出码 0 全过、1 有错、2 用法或输入错误（含缺编号配置）。

**C. `skill-upper/scripts/check_landing.py` 的处理顺序**

1. 解析参数：首个非选项参数是产出目录；其余非选项参数是成品路径；`--numbering` 接一个路径（编号技能目录，或直接是 `numbering.py` 文件）；未知选项、缺产出目录、目录不存在 → 退出码 2。
2. 定编号技能脚本：给了 `--numbering` 就用它（目录则拼 `scripts/numbering.py`），路径不存在 → 退出码 2 指出路径；没给就试 `<本脚本所在技能根>/../numbering-manager/scripts/numbering.py`，也不存在 → 退出码 2，提示用 `--numbering` 指定。
3. 定配置：`<产出目录>/numbering.json` 必须有；`<产出目录>/numbering.project.json` 存在就加在中间；`<技能根>/numbering.json` 必须有。缺哪份 → 退出码 2 指出文件。
4. 读 `<产出目录>/Implementation Specification.md`；不存在 → 不读落点块，按还没落成处理：直接走第 6 步的 `not-yet` 分支调 `reconcile --landing-status not-yet` 并透传退出码（配置有错时 2，否则 3）。
5. 解析各落地方式节（标题含「落地方式：」）的成品落点块（迁移原 `place_paths` 的规则，代码随脚本自包含、不 import `test-case-design`）：跳过「注：」说明行；认表头含「成品」的表，取「成品」栏，去掉包裹的反引号与空白；格子或块里出现「还没落成」记 `not_yet` 标志；表里那一格写着「还没落成」不当路径、同时记 `not_yet`。
6. 定路径与状态（见判据 9 的表）。没有路径且落点块写着「还没落成」时：跑 `numbering.py reconcile <产出目录> --landing-status not-yet --config ...`，原样打印输出并透传退出码（配置有错 2，否则 3）。没有路径、落点块也没有「还没落成」时：打印「没拿到成品路径」与原因（没表、块缺失等），退出码 2。
7. 有路径时：跑 `numbering.py reconcile <产出目录> <路径...> --landing-status <landed 或 partial> --config <产出目录>/numbering.json [--config <产出目录>/numbering.project.json] --config <技能根>/numbering.json`，原样打印输出并透传退出码（0/1/2；非 UTF-8 或超大的文件作为 `warnings` 由编号技能列出文件名，不当错误）。不解析 JSON。

**D. `skill-upper/scripts/check_landing_spec.py` 的处理顺序**

1. 解析参数：要一个产出目录；目录不存在、缺参数 → 退出码 2。
2. 读 `<产出目录>/Implementation Specification.md`；不存在 → 退出码 2。
3. 结构检查（沿用原 `check_impl` 与 `check_place` 的判法，去掉六类编号两向核对）：
   - 导语：第一个 `##` 之前有非标题、非空的行。
   - 至少一个标题含「落地方式：」的 `##` 节。
   - 每节的小标题（跳过围栏里的内容）里三块「编号落到哪」「说明」「成品落点」按这个先后出现（成品落点缺了由下一步单独报，不重复报缺块）。
   - 每节里「编号落到哪」的对账表在（表头含「通用稿的编号」「本方案里落在哪」）；「说明」块存在（其内容是否写全由人与模板核）。
   - 成品落点块：有块；表头含「成品」的表的每一行「成品」栏非空、且不写「还没落成」；没有表时块里必须写「还没落成」；有表但零行时也要求块里写「还没落成」，否则报空表。
   - 出处词：`LEAKED` 六个词（`references/`、`GB/T`、`TD1`～`TD4`）不出现。
4. 打印错误、提示与汇总，退出码 0 或 1。

**E. `test-case-design` 的文档改动**

- `SKILL.md`：
  - description 按票 01 改：保留设计侧触发语（给这个功能／这段代码／这个技能写测试用例、这组用例覆盖够吗、帮我改改这组用例），写明产出是六份测评方案（六份通用测试设计文档），保留「落成、跑测、按跑测结果改被测技能用 `/skill-upper`」；删「实施方案规格说明」与「只差一份实施方案」的说法。
  - 文件表只留六份；删「第七份按需产出」「成品落点」段；「管到哪为止」删第七份相关，保留「落成与跑测用 `/skill-upper`」；第 0 步删「用户点名要第七份」的出口，增加一句：建好产出目录后把本技能目录下的 `numbering.json` 原样复制进产出目录，项目另有编号惯例时另放 `numbering.project.json`（只能新增系列）。
  - 主流程表第 7 步改为只核对六份都在、把机械项跑到零错；删「用户点名要第七份时读……」；进度清单删「只出实施方案那一份」的第三条入口；「撞见问题怎么办」与 `references/异常处理.md` 只留通用异常（外部依赖不自动安装保留，但不再点名 `/skill-upper`、`skill-up`；删第七份硬停）。
  - 「写产出时的通用规矩」：取号与目录名命令改调编号技能（`overview`、`issue`、`names` 与 `--config <产出目录>/numbering.json`，产出目录有 `numbering.project.json` 时一并传）；编号规矩保留，删除对 `issue_ids.py` 的引用。
  - 删「第七份」整节；「六份里不许出现的东西」按用户决定精简：表里删去 `skill-up`、`eval.yaml`、`case.yaml`、`graders/` 四行，改为表前一条不举具体工具名的通用规则（六份通用稿不认任何落地方式：不写落地方式的名字、它自己的配置文件名、它给判据留的目录名；这条不是机械检查项）；表里保留 `WSL2`、`Docker`、`本机 Windows`，范围仍为除 `Decision Basis.md` 外的五份；`LEAKED` 仍由脚本查。「第七份反过来」那段删掉，改为一句：命名编号技能与产出目录里 `numbering.json` 的检查说明。
  - 第 6 步：写明用独立子代理（新上下文、不继承主会话上下文、不用 fork）把六份文档路径与第 6 步的三类复查项（判据逐条、输入指代、无关动作）交给它，返回问题清单；主流程回第 4、5 步改；覆盖率计算留在主流程。
  - 「手上已经有一组用例、不是从零设计时」：补一句承接带证据的修改（跑测失败证据、用户给的修改要求）：改对应条目、缺的覆盖项按第 4 步补、决策依据只往后加，不重出六份。
  - 「参考文件怎么读」：`scripts/` 只剩一个 `check_docs.py`；编号技能的命令行按本技能目录旁 `../numbering-manager/scripts/numbering.py` 写。
- `references/流程.md`：第 5 行 `issue_ids.py` 改指编号技能 `issue`。
- `references/文档模板.md`：
  - 第二节：发号句改指编号技能 `issue`（传产出目录的 `numbering.json`，有项目配置一并传）；删除「落成约定」整个子节（迁 `skill-upper/references/landing.md`）；项目惯例句改指 `numbering.project.json`。
  - 第四节「输入」栏与第七节「测试环境需求」删掉两句 harness 指引（「先读 `harness/<harness名>/说明.md`……」）。
  - 第五节：目录名由编号技能 `names` 打；「用例目录名」格式仍照旧；删「落成对照脚本」的指路；第五节里提到「落成约定」的两处改写（只讲编号与目录名，落成里的写法归 `skill-upper`）。
  - 第九节：补决策编号的取号命令改用编号技能 `issue`。
  - 删第十节整节；其余节里对第十节、第七份、`check_landing.py` 的指路删掉。
- `references/文档示例.md`：删第七节（迁到 `skill-upper/assets/implementation-spec-example.md`）；其余节里提到落成/第七份的注（如 DEC 行、注里的「落成」字样）只保留六份设计本身需要的表述，不指向 skill-up 或落地方案。
- `references/异常处理.md`：删 `/skill-upper`/`skill-up` 安装与硬停、删「技能或 `/skill-upper` 的参考文件缺失」里的 `/skill-upper`、删「脚本的两条不算错的情形」整节；其余通用条保留；补一句「改测评方案只在这边做；拿到修改要求照『手上已经有一组用例』入口走」。
- 删除文件：`references/实施方案规格说明.md`、`references/评测方案/`（含 `prepare-local.sh`、`方案说明.md`）、`references/harness/`、`scripts/issue_ids.py`、`scripts/check_landing.py`、`compat.env`。
- `README.md`：按票 07 删第七份／落地方案／评测方案／harness／`check_landing`／`issue_ids` 的叙述；加三句分工段并点名 `/skill-upper`；文件结构只列留下的文件；「三个脚本的脾气」改为「`check_docs.py` 与它调用的编号技能」；写明怎么用 `numbering.json` / `numbering.project.json`。

**F. `skill-upper` 的文档与资产改动**

- `SKILL.md`：
  - description 与 When to trigger：写明边界——要正式测试设计（六份测评方案）用 `shared-skills:test-case-design`；本技能读测评方案与落地方案、落成、跑测、按跑测结果改被测技能；去掉「直接给技能加测试用例／回归用例」的承诺，改为经 `test-case-design`；观察捕获与审查保留，观察转回归明确写「经 `shared-skills:test-case-design` 的『手上已经有一组用例』入口补进测评方案，再回来落成」。
  - Choose the requested workflow：删「Create or edit cases」这条直达入口，改为「Create or edit evaluation configuration → 先确认产出目录有六份测评方案；没有就停下提示先走 `shared-skills:test-case-design`」；「Land a design」写明落地方案由本技能读六份后照模板自己写，走 `references/landing.md`；「Evaluate」「Improve」保留，补一句增删改测评方案（模型、覆盖项、用例、规程、数据、环境、决策依据）都要回 `test-case-design`。
  - Step 1–3：Step 2「Scaffold」与 Step 3「Fill the gaps」不再是直接建／改配置的入口：改成检查六份测评方案与落地方案是否齐全，缺哪份停下指出并提示先走 `shared-skills:test-case-design`；有六份没有落地方案时走落成流程写落地方案；不再直接建 `eval.yaml`/`case.yaml`（`assets/*.tmpl` 仍给落成时用，改在 `landing.md` 的「写配置」一步说明）。Step 4–6 保留（校验、凭据、跑测）。
  - Step 7／Step 8 与跑测失败：指向 `references/run-discipline.md` 的五类失败与去向；Step 8 改被测技能写明派独立子代理（与诊断子代理分开，只给被测技能路径、诊断证据、允许改动的范围；保留原技能与跑测产物，不碰测评方案与配置；改完回主流程按纪律重跑）；写明失败分析也派独立子代理；不直接改六份。
  - 「Landing」的独立子代理、不走子代理的清单写在 `references/landing.md`，SKILL.md 的 Land a design 一句指向它。
  - References 列表补 `references/harness-claude-code.md`、`references/skill-up-design.md`、`references/landing-exceptions.md`，补 `scripts/check_landing.py`、`scripts/check_landing_spec.py`、`scripts/prepare-local.sh`、`numbering.json`、`assets/implementation-spec-template.md`、`assets/implementation-spec-example.md`。
- `references/landing.md`：按下列顺序重写（英文保持原风格，交叉处补中文叫法：测评方案 the six general documents、落地方案 implementation specification、落成 landing；不写版本号；不写跨技能「以哪份为准」）：
  1. 前置：点名 `shared-skills:test-case-design` 产出六份测评方案；产出目录由用户给或调用时指定，不猜默认路径；按六个固定文件名读（逐个列出）；缺任何一份停下，指出缺哪份并提示先走 `test-case-design`；不直接建用例。不重跑 `check_docs`；六份的契约检查是 `test-case-design` 第 7 步的事，这里只确认六份在、读得到。没有落地方案时先写落地方案；对账时没有落地方案或成品落点表写着「还没落成」且没给路径，编号对账退 3 不是错。
  2. 写落地方案（新的一步）：读六份后、写配置前，照 `assets/implementation-spec-template.md` 与 `assets/implementation-spec-example.md` 写 `<产出目录>/Implementation Specification.md`；六类编号与落点、说明块、成品落点块、落成偏差（定义与写法照模板）；配置原文不抄进去。
  3. 写配置：保留现有「Write the configuration」要点，把「Values come from the specification's notes block」等不变；编号照抄、路径基准、不贴配置；被测是 Claude Code 技能且只允许用户调用时，按 `references/harness-claude-code.md` 写说明块与配置；设计判断参照 `references/skill-up-design.md`。
  4. 校验、自检、对账与回填：写完配置后按这个顺序——① `skill-up validate` 每份 `eval.yaml`；② 落地方案自检 `python scripts/check_landing_spec.py <产出目录>`（修到通过；此时成品落点块可以还写着「还没落成」）；③ 编号对账 `python scripts/check_landing.py <产出目录> [成品路径 ...] --numbering <编号技能目录>/scripts/numbering.py`（首次对账把成品路径一条条点在命令行上；`check_landing.py` 读成品落点表判是否部分落成，传产出目录 `numbering.json`、可选 `numbering.project.json` 与技能根 `numbering.json` 两份业务配置，结果写进落成结果；退出码 3 不是错，见异常说明）；④ 对账通过后回填成品落点表（一格只写路径，还没落的那几处写「还没落成」；回填后再跑一遍自检确认表合形制）。分几批落成时，每落完一批先把这一批回填进表、留着「还没落成」那句话，对账按 partial 查；全部落完时，把表填全并去掉那句话，再跑一遍编号对账（这时按 landed 严格查，正向缺失算错误）并跑一遍自检。全程不重跑 `check_docs`。顺序是：validate → 落地方案自检 → 编号对账 → 回填成品落点表。
  5. Record deviations：指向落地方案的「落成偏差」一节；一项一行五项；「跑不了原样」不算偏差；设计缺陷回 `test-case-design` 改六份，不记作偏差；落地方案跟着更新受影响条目。
  6. 独立子代理：落成整段（读六份、写落地方案、写配置、`skill-up validate`、落地方案自检、编号对账、回填成品落点表、记落成偏差）由主会话派独立子代理做（新上下文、不继承主会话上下文、不用 fork）；主会话只给文件路径与约束（产出目录、评测材料根、成品路径）并收回落成结果与待问问题（缺值、缺凭据等）。`skill-up validate`、落地方案自检、编号对账这些命令由落成子代理在它的流程里直接跑，不再为每条命令另派子代理，主会话也不重跑。不走独立子代理的：发号（`test-case-design` 一侧的命令）、编号对账命令、`check_docs`（不调用）、`skill-up validate`、跑测命令、三遍验收跑、凭据检查（只看非空）、落成缺陷时改配置。
  7. `Check the landing` 的措辞改为「validate、落地方案自检、编号对账三样」；`Credentials` 保留。
- `references/run-discipline.md`：在「Reading results and handling them」后加一节「Failure classification and destinations」：五类失败表（被测技能缺陷→Step 8 改被测技能，只在用户要求时；测评方案缺陷→回 `test-case-design` 改六份再重新落成；落地方案或落成缺陷→本技能改落地方案与配置、重新校验落成；执行与环境错误→按本文件的 ERROR 归属规则；不稳定→多半是判据问题，归测评方案缺陷回 `test-case-design`），并写明：
  - 失败分析派独立子代理（新上下文、不继承主会话上下文、不用 fork），给 `result.json`、`grading.json`、transcript、产物路径；它按五类给每条失败归类与证据，写进诊断汇报，不写进测评方案文档；改判据还是改技能由用户定，本技能不擅自改被测技能。
  - 判定为测评方案缺陷后：本技能不直接改六份；派独立子代理带证据与受影响条目（编号与失败表现）调用 `/shared-skills:test-case-design` 走修改（「手上已经有一组用例」入口）；改完重新落成并从头跑三遍验收。
  - 修改被测技能（Step 8）另派独立子代理，输入与边界见 SKILL.md Step 8；不改测评方案与配置。
  - 不把五类写进 `test-case-design` 的回走规则。
- `references/harness-claude-code.md`：迁原 `harness/claude-code/说明.md`，改写为设计规则 + 指向本技能 `runtime-behavior.md`：被测技能是 Claude Code 技能且 frontmatter 带 `disable-model-invocation: true` 时，落地方案说明块与用例配置的第一轮输入以 `/技能名` 开头、多轮只在第一轮写、环境项写清被测技能装在哪（`.claude/skills/<技能名>/`）与怎么触发；机制事实（斜杠调用的拦法、消息开头、会话记录标记）以 `runtime-behavior.md` 的 `## Skill installation` 与 `## User invocation` 为准，不复述。
- `references/skill-up-design.md`：整份迁原 `references/评测方案/skill-up/方案说明.md`；内部指路改成本技能文件（`references/runtime-behavior.md`、`eval-yaml.md`、`case-yaml.md`、`judge-types.md`、`run-discipline.md`），`prepare-local.sh` 的路径改成 `scripts/prepare-local.sh`（以技能根为基准）；「第七份」改称「落地方案（implementation specification）」；判断法引用改成 `shared-skills:test-case-design` 的 `SKILL.md` 第 6 步自检与 `references/文档模板.md` 第四、六节；两处 `references/评测方案/<方案名>/方案说明.md` 改成本文件；保留「事实与后果」表与各节内容（落到 `runtime-behavior.md`）。
- `references/landing-exceptions.md`（新建）：从 `test-case-design/references/异常处理.md` 迁入与方案、落成有关的条目：
  - 外部依赖不自动安装：`/skill-upper`、Python 3、`skill-up` 这类先找现成的；写落地方案或落成缺 `skill-up` 是硬停——问用户要不要帮装，同意才装，默认装全局（用户级）、不进项目目录（`/skill-upper` 装到 `~/.claude/skills/skill-upper/`），装好 `skill-up --version` 确认后再继续；不装或装不上就终止落成。
  - 本技能的参考文件缺失：可能安装不完整，报告缺哪份、哪个版本，请重装；不用别的文件兜底。
  - 编号对账退 3 不是错：这一批还没落成——产出目录里还没有落地方案，或成品落点表里写着「还没落成」且没给成品路径；跳过。
  - 非 UTF-8 文件跳过不算错（样本文件可能不是 UTF-8，编号技能在提示里列出文件名）；如果那正是成品：告诉用户哪份文件，请转成 UTF-8。
  - `landing.md` 指向本文件；不在每一步开头预检。
- `assets/implementation-spec-template.md`、`assets/implementation-spec-example.md`：按上面「数据结构 4」迁写；模板含「落成偏差」一节的写法定义，示例补一条落成偏差示例。
- `scripts/prepare-local.sh`：原脚本迁入，只改用法行的脚本路径为 `scripts/prepare-local.sh`（以技能根为基准、从别处调用写 `<skill-upper 技能根>/scripts/prepare-local.sh`）；`@USERPROFILE@`、本地配置不入库等约定写在 `skill-up-design.md` 与落地方案模板里。
- `compat.env`：内容 `skill_up_cli=0.17.0`，注释改为 skill-upper 配套的 skill-up 版本声明。
- `README.md`、`README.zh.md`：两份同步改；各加三句分工段（本技能负责什么、`shared-skills:test-case-design` 负责什么、交接在六份测评方案），点名对方，写一句操作细节见 `SKILL.md`；What it does／功能概述与 When to use／使用场景删 Scaffold、add or strengthen eval cases、观察直接转回归的承诺，改为按测评方案与落地方案落成、跑测、按结果改被测技能，正式测试设计用 `test-case-design`，观察转回归经 `test-case-design` 补进测评方案；观察捕获与审查保留。

**G. 测试改动（本仓库）**

- `tests/test-case-design/test_check_docs.py`：
  - 测试夹具的产出目录先复制 `plugin/skills/test-case-design/numbering.json`；新增用例：缺 `numbering.json` 退出码 2 且提示复制；配置不是合法 JSON 时退出码 2；`numbering.project.json` 存在时自动追加（项目新增系列被检查，重复定义报错）；编号重复、悬空、`DEC-` 缺号、补零（`TC-01`）由编号技能报出并让 `check_docs.py` 退出码 1；`names` 派生与目录名不一致时报错；落地方式词（如 `skill-up`）不再报错，环境名与 `LEAKED` 仍报错且范围不变；`--rules` 输出不含第七份规则、说明编号校验交给编号技能。
  - 删除第七份相关断言与夹具；不再直接测试 `duplicate_defs`、`check_contiguous` 等已删函数。
- `tests/test-case-design/test_example.py`：示例文档按六份取（不再拆第七节）；删 `references/评测方案/`、`方案说明.md`、`check_landing.id_pattern`、第七份「跑不了原样」等断言；保留六份示例与模板的一致性检查与编号、栏目检查（照旧通过）。
- 删除 `tests/test-case-design/test_issue_ids.py` 与 `tests/test-case-design/test_check_landing.py`；它们覆盖的编号能力（issue、names、check、reconcile 的不可行、锚点、部分落成等）核对后在 `tests/numbering-manager/test_numbering.py` 已有或补一条，删前逐项对过。
- `tests/prepare-local/` 不改（迁后路径归阶段 5）。

**判据 11（错误处理）**：

| 来源 | 怎么发现 | 怎么处理 |
|:---|:---|:---|
| 输入不合法：参数不对、目录不存在、缺 `numbering.json`、`numbering.project.json` 不是合法配置、找不到编号技能脚本、`--numbering` 指不到脚本、`check_landing_spec.py` 缺落地方案、`check_docs.py` 读到非 UTF-8 文档 | 参数解析、前置检查、编号技能退出码 2 | 退出码 2，打印一句中文提示指出文件或路径与下一步动作；不写盘，没有半成品要清理 |
| 依赖失败：编号技能子进程退出码 2（配置、文档不可读、系列重复定义、引用未定义等） | 子进程输出的 JSON `errors` 或原文 | 退出码 2，逐行打印它给出的错误，立即停止后续检查；输出解析不了时打印原文同样退出码 2 |
| 依赖失败：编号技能子进程退出码不在 0/1/2/3 或输出不是合法 JSON | 解析结果 | 按输入错误退出码 2 打印原文，不抛堆栈 |
| 超时 | 不访问网络、不调远程服务；子进程不在脚本里设超时 | 不适用 |
| 六份里缺文档（`check_docs.py`） | 读六份文档时 | 缺哪份记一条「缺这份文档」错误；编号校验与目录名比对整块跳过并打印一行提示（不是静默跳过，缺文档本身已有错误）；契约检查照旧做，退出码 1 |
| 校验不通过：六份契约错误、编号问题、目录名不一致、落地方案结构错误、编号对账不一致、禁用词命中 | 检查过程 | 退出码 1，问题逐条列出；不打半截 |
| 尚未落成：`check_landing.py` 找不到落地方案，或成品落点表写着「还没落成」且没有成品路径 | 落成状态判定 | 调编号技能 `--landing-status not-yet`，退出码 3，不是错，调用方跳过（配置有错时 2） |
| 成品文件不是 UTF-8 或超过 8 MB | 编号技能 `reconcile` 扫描 | 记入提示（列出文件名），不算错；若那是真成品，按 `landing-exceptions.md` 告诉用户转成 UTF-8 |
| 写落地方案或落成缺 `skill-up` | 模型按 `landing-exceptions.md` 检查 | 硬停问用户；不自动安装；装不上终止落成（模型的流程，不是脚本行为） |
| 内部不变量被破坏（如编号技能通过但取不到字段） | 断言风格检查 | 当作输入错误退出码 2，打印说明，不抛未处理异常堆栈 |

出错后状态：脚本不写盘、不改文档、不删文件，退出即结束；`prepare-local.sh` 的临时文件清理行为不变。`check_docs.py` 的契约错误与后续检查并存时照常把后面查完再汇总（与现在一致）；输入错误（退出码 2）不论出现在开始（参数、缺配置、缺脚本）还是中途（编号技能报输入错误、读文档不是 UTF-8），都立即停止后续检查并返回 2。

### 抽象

**判据 12（模块内部抽象）**：脚本内部只有一组按职责分开、被多处调用的函数（见下表）；「供别的代码使用的抽象」只有这些，数量与使用者名单如下：

| 内部函数组 | 所在文件 | 使用者 | 数量 | 处置 |
|:---|:---|:---|:---|:---|
| `numbering_call(subcmd, root, configs, extra)` | `check_docs.py` | `check`、`names` 两处 | 2 | 保留 |
| `configs_for(root)`（主配置 + 可选项目配置） | `check_docs.py` | `check`、`names`、前置检查 | 2 | 保留 |
| `defined`（按表/标题读编号集合，供契约检查） | `check_docs.py` | 模型、用例、覆盖率、规程、数据、环境、决策、`main` | 7 | 保留（只认定义、不做校验规则） |
| `tables`、`pick`、`pick_all`、`split_row` | `check_docs.py` | 多个契约检查 | 多个 | 保留 |
| `duplicate_defs`、`check_contiguous`、`check_numbered`、`check_refs`、`dup_brief` | `check_docs.py` | 0 | 0 | 删除（规则归编号技能） |
| `check_impl`、`check_place`、`impl_scheme_sections`、`impl_block_heads`、`impl_place_block`、`without_notes` | `check_docs.py` | 0 | 0 | 删除；需要的 `impl_place_block`／`without_notes`／`tables` 在 `check_landing.py`、`check_landing_spec.py` 里各留一份自包含实现 |

`skill-upper` 两个脚本里按步骤拆的小函数（解析落点块、定编号脚本路径、组配置、调对账、结构逐项检查）只在各自脚本的 `main` 流程里按顺序调用，不为别的代码所用，不算供别的代码使用的抽象，不逐个登记；实现时哪一段只有一处调用又不降低可读性，就直接写在 `main` 里。两个脚本不共享内部模块，不 import 对方脚本。配置项的使用方：两份业务配置的字段都有当前调用方（编号技能与两侧调用脚本），没有无使用方的字段，不设预留扩展点。

模块边界与依赖方向不变：`test-case-design` 只通过子进程调编号技能；`skill-upper` 只通过子进程调编号技能、只读 `test-case-design` 的六份产出文件，不 import 对方脚本。`Implementation Specification.md` 的格式只在 `skill-upper/assets/implementation-spec-template.md` 一处定义；`test-case-design` 的 `文档模板.md` 不再留第十节，落成约定只写在 `skill-upper/references/landing.md`，没有同一内容的两个副本。

**判据 14（只写意图，模式写代价）**：本文没有把任何模式名或设计手法名当要求；四处做法（approaches）给的是具体做法与代价。

**判据 15（层级分界）**：本文不写完整业务流程、通信协议、数据库结构，不写函数体与测试代码，不补需求，不引用 `language-idioms` 的条目（没有适用条目，已写明）；`landing.md` 的步骤描述属于技能文件内容要求，落在「what's left to the builder」。

## what's left to the builder

- 按本设计改两个技能包的文件；`test-case-design` 的文案删掉所有对第七份、落地方案、落成、`check_landing.py`、`issue_ids.py`、`评测方案/`、`harness/` 的说明与指路（`SKILL.md` 里「用 `/skill-upper`」这一句以入口分工要求为准保留），改完用 `grep` 扫一遍。
- 写 `test-case-design/numbering.json` 与 `skill-upper/numbering.json`，逐字照本设计的两段 JSON；`check_docs.py` 按 A 改写，`check_landing.py`、`check_landing_spec.py` 按 C、D 写；`prepare-local.sh` 迁写并改用法行。
- 迁写落地方案模板与示例、`harness-claude-code.md`、`skill-up-design.md`、`landing-exceptions.md`；`skill-upper` 的 `landing.md`、`run-discipline.md`、`SKILL.md` 与两份 README 按 F 改；两份 README 内容互相对齐。
- 本仓库测试按 G 改：`bash tests/run.sh test-case-design` 通过；删旧测试前核对 `tests/numbering-manager/test_numbering.py` 覆盖（缺的补上）并保持 `bash tests/run.sh numbering-manager` 通过。`tests/prepare-local/` 的改指向归阶段 5，本阶段不动。
- 用临时目录里的最小六份与落地方案样例验证两个 `skill-upper` 脚本的行为与退出码（0、1、2、3；含 `--landing-status partial`、`--numbering` 缺失、缺落地方案），验证完删临时目录；产物不落进 `plugin/`。
- 技能正式内容不出现也不指向 `README`；本地链接都要有效（`check_links.py` 对两个包无坏链）；`skill-upper` 的 `SKILL.md` 与参考文件里不写本机绝对路径（模板示例里的路径占位写法除外）。
- 按技能目录的 `check_links.py` 与 `skill-up validate --skill C:\Study\skill-up\skills\skill-upper`（按工具实际用法）验证；不装、不改安装副本（阶段 5 同步）。
