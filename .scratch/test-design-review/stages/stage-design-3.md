# 阶段 3 设计：机械核对与只读脚本扩展

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；非功能：[nonfunctional-requirements.md](../nonfunctional-requirements.md)（`ready`）。

## Intent and the why

按 `.scratch/test-design-review` 决策票 03 与票 06 的 `## Answer`，把第 6 步独立复查里能由确定性规则判定的核对从 `criteria-checker` 手里移走，并补齐现有脚本的漏检与解析漏洞：

- 把栏 B 的硬检查 13 项（B5～B15、B18、B19）与窄检查 2 项（B17、B20，命中固定句式才判）并入 `plugin/skills/test-case-design/scripts/check_docs.py` 的默认检查，沿用「六份缺一即跳过编号检查与跨文档项」的机制，不另加开关；修复票 03 点名的漏洞：TP 漏排误判（B8）、`order_field` 位次污染（B9）、英文名列表写法漏检（B7）、模型/规程字段全文粗查与执行器顺序错配（B14）、跨来源重复定义盲区（B6）。
- B5 通过 `plugin/skills/test-case-design/numbering.json` 的 `dangling_documents` 配置补全，不改 `numbering.py` 的检查入口。
- B9 的「括号说明里的 TC 不算位次」必须同时作用于 `check_docs.py` 的 `proc_cases` 与 `numbering-manager/scripts/numbering.py` 的 `ordered_refs`，否则派生目录名的位次与漏排/层次核对会各算各的；本阶段对 `numbering.py` 只改 `ordered_refs` 这一个函数，接口与退出码不变。
- 新增单个只读脚本 `plugin/skills/test-case-design/scripts/review_prep.py`，提供 `prefilter`、`scan-legacy`、`diff` 三个子命令，负责候选预筛（B1～B4、B16；外加 C10 字面值预筛、C2、C8 对照视图）、旧口径残留扫描、变更条目清单与 diff 文本；只在第 6 步由主流程调用，只输出文本，不参与退码，不进第 7 步门禁。

本阶段只交付脚本与配置的改动；`SKILL.md` 第 6 步规则、`references/review-criteria.md`、`references/文档模板.md`、`references/覆盖率与完成准则.md`、`criteria-checker.md`、`coding-workflow/SKILL.md` 与版本号归阶段 4，本阶段不改。

## Goals, non-goals, anti-goals

**Goals**

- 改 `plugin/skills/test-case-design/scripts/check_docs.py`：并入硬检查 13 项与窄检查 2 项；修正 B6～B9、B14 的解析与判定；同步 `print_rules()`／`--rules`；原有检查的语义与退出码语义不变，原有输出消息保持可认（如「模型缺栏目：英文名」「规程缺栏目：英文名」「编号重复定义：…」「「执行器」栏写了 0 个」）。
- 改 `plugin/skills/test-case-design/numbering.json`：七个系列的 `checks.dangling_documents` 都补齐六份文档文件名（B5）；`contiguous`、`define`、`derive` 与其它配置不变。
- 改 `plugin/skills/numbering-manager/scripts/numbering.py`：只改 `ordered_refs` 在提取 `TC-\d+` 前剔除圆括号说明（B9），不改 `names`、`check`、`reconcile`、`overview`、`issue` 与配置 schema。
- 新增 `plugin/skills/test-case-design/scripts/review_prep.py`：三个子命令的 CLI 契约、输出段落与候选规则见「逐处改动」第 4 节。

**设计范围**（判据 1）

本设计针对 `test-case-design` 技能脚本层的三段处理：`check_docs.py` 对六份测评方案的机械解析与默认检查、`numbering.py` 对规程「有序执行测试用例」栏的编号提取、新增 `review_prep.py` 对同一组文档的只读候选与变更材料准备。`high-level-design.md` 是 `Status: frozen` 的「本层不适用」结论文档，没有场景与步骤可对应；上述处理对应 `requirements.md`「核心流程」中第 6 步的机械核对、旧口径残留扫描、变更材料与候选预筛四段，以及「正常结果」「异常结果」中与这三处脚本有关的行。

**Non-goals**

- 不改 `test-case-design/SKILL.md`、`references/` 下任何文件、`plugin/agents/criteria-checker.md`、`coding-workflow/SKILL.md`（阶段 4）。
- 不改 `check_docs.py` 的 CLI 形态（仍只有 `<产出目录>` 与 `--rules`），不新增参数或开关，不改其默认运行在六份齐全时的调用链：仍依次调用 `numbering.py check` 与 `numbering.py names`。
- 不改既有检查已确定的判断口径（例如模型/规程的编号空号容忍、覆盖项不可行写法、孤儿 DATA/ENV 只提示不报错、`C12` 不脚本化）；不改 `numbering.py` 的 `find_procedures` 切块规则（B18 在 `check_docs.py` 预检报错）。
- 不改 `evals/`、`tests/`、`cases/*.yaml`、`fixtures/`、产出目录里的 `numbering.json` 存量拷贝、`README.md`、`coding-workflow/references/`、第三方缓存与 `superpowers` 源码；不调整 `effort`；不做新旧规则对照试跑。
- 不新增第三方依赖；脚本不写盘、不落临时文件、不执行被测程序。

**Anti-goals**

- 把候选预筛的结果变成 `check_docs.py` 的报错或改变其退出码；或让 `review_prep.py` 承担门禁。
- 在 `review_prep.py` 里重写一份 Markdown 表格解析或字段提取；必须复用 `check_docs.py` 的解析函数与常量。
- 在 `check_docs.py` 里新建第二套输出格式、状态文件或缓存；或把错误吞掉后继续退出 0。
- 让 `numbering.py` 与 `check_docs.py` 对括号说明的识别规则分叉，或在 `test-case-design` 里 import 别的技能包的脚本。
- 输出非 BMP 字符或 `U+FE0F`（包括把输入文档里的原有字符原样回显到错误信息或候选清单里）。
- 在 `plugin/` 下的脚本里写死 `.scratch` 路径或本机绝对路径。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 均为「本层不适用」的 `Status: frozen` 结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接，也不修改这两份全局文档。脚本仍留在各自技能目录：`review_prep.py` 只 import 同目录的 `check_docs.py`；`test-case-design` 调 `numbering-manager` 仍走命令行子进程（`numbering.py check`、`names`），不 import 对方源码；`numbering.py` 不依赖 `test-case-design`，括号剥离规则在两个技能里各写一份，这是两个技能各自独立分发所要求的。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 是 `ready` 的不适用结论文档，五类约束均无适用条目，没有数字要承接。沿用仓库 Python 脚本的既有约定：显式 `encoding="utf-8"` 读写；标准库实现；只读；输出被重定向时按 UTF-8 吐字节（复用 `prefer_utf8`）；报错带文件名与条目编号；所有输出经过非 BMP／`U+FE0F` 过滤。
- **兼容与范围外**：`tests/` 单测同步归测评阶段，本次不改。现有单测中与新硬检查冲突的旧夹具会失败，例如 `BATCH_MODEL` 把评测批行替换进 TP 块「执行器」仍为「脚本」的文档，B11 的行执行器与块执行器一致检查会报错；这类断言留待测评阶段同步。本阶段验收按 `requirements.md`「怎么算做完」：对 `evals/test-case-design/` 的六份方案跑 `check_docs.py` 仍退 0、无新增误报。`evals` 样本自带的 `numbering.json` 是存量拷贝，不由本次修改覆盖；B5 的配置效果在把技能默认 `numbering.json` 复制进产出目录的新产出上生效。
- **保存原有口径**：现有检查的通过/报错/提示归属不改；新增检查只在 B 项点名的条件下报错，窄检查未命中固定句式时跳过；`--rules` 必须与检查同源，不能打出一份与实现不符的清单。
- 文中行号与函数名均指当前工作区的文件；本设计不写函数体，不写测试代码。

## Approaches

**做法 A（采用，用户已选）**：`check_docs.py` 原地扩展并复用现有解析函数；`numbering.json` 只补 `dangling_documents`；B9 同步改 `numbering.py` 的 `ordered_refs`；新增单个只读脚本 `review_prep.py` 承担三类预筛与准备命令。这样硬检查与第 7 步共用同一个入口、同一份 `--rules` 来源；预筛命令只读、只输出文本，与门禁隔离；表解析和字段正则只有 `check_docs.py` 一份，`review_prep.py` 直接调用。

**做法 B（不采用）**：为预筛、扫描、diff 各建独立脚本并各自写解析；或把 B 项全部另做成一个独立检查脚本。这会形成两份表解析与两套字段提取，规则改动时分叉且难以发现；也脱离 `--rules` 同源输出。

**做法 C（不采用）**：只改 `numbering.json` 配置、不写新检查代码。配置只能查「引用 → 定义」的悬空与补零，不能查 B6～B20 所需的逐块字段、集合对账、固定句式与字符扫描；候选预筛、旧口径扫描与 diff 提取也无配置能力承接。

**本设计的自定事项**：新脚本文件名取 `review_prep.py`（Python 文件名用下划线，与同目录 `check_docs.py` 一致）；三个子命令名为 `prefilter`、`scan-legacy`、`diff`；`prefilter` 的依据文件参数为可重复的 `--basis`；`scan-legacy` 的关键词参数为可重复的 `--keyword`；`diff` 的基线与目标参数为 `--base`、`--head`。这些是 CLI 契约的一部分，阶段 4 的 `SKILL.md` 按这里写命令。

## The parts of the how they decided, as they decided them

### 接口（判据 3～7）

**对外入口**

| 接口 | 调用方式 | 输入 | 输出 |
|:---|:---|:---|:---|
| `check_docs.py` 默认检查 | `python check_docs.py <产出目录>` | 产出目录路径（位置参数 1 个） | 既有格式的 stdout 文本：`[错误]`、`[提示]`、`[通过]`、末尾计数与结论；既有错误消息与新增 B 项错误消息 |
| `check_docs.py --rules` | `python check_docs.py --rules` | 无 | 既有规则清单全文 + 新增检查条目；不读产出目录 |
| `numbering.py ordered_refs` | 模块内函数调用（`numbering.py names` 内部、`check_docs` 不直接调） | `(block_text: str, order_field: str, case_prefix: str)`，三个必填字符串 | `list[str]`：按先后顺序的用例号数字串，保持旧有返回形态 |
| `review_prep.py prefilter` | `python review_prep.py prefilter <产出目录> [--basis <路径> ...]` | 位置参数 1 个；`--basis` 可重复 0 次或多次，取文件或目录路径 | stdout 按固定段落标题输出的候选文本；不写文件 |
| `review_prep.py scan-legacy` | `python review_prep.py scan-legacy <产出目录> --keyword <词> [--keyword <词> ...]` | 位置参数 1 个；`--keyword` 至少 1 次，可重复，每个为字面字符串 | stdout 每处命中一行 `文件名:行号：关键词`；无命中打 `未命中` |
| `review_prep.py diff` | `python review_prep.py diff <产出目录> [--base <git 修订>] [--head <git 修订>]` | 位置参数 1 个；`--base` 缺省 `HEAD~1`，`--head` 缺省 `HEAD`；HEAD 无父提交且 `--base` 缺省时基取空树 | stdout 四个段落：变更条目、未归入条目的变更、引用旧条目编号清单、diff 文本 |

**`check_docs.py` 的模块接口**（同目录 import，`review_prep.py` 把脚本目录加进 `sys.path` 后 `import check_docs`；下表前一组是 `review_prep.py` 实际复用的名称与常量，后一组是本设计改签名的公开函数，其余既有 `check_*` 签名不变、只在本模块内使用）：

| 名称 | 签名／类型 | 返回值／取值 |
|:---|:---|:---|
| `DOCS` | `list[str]` | 六份文件名，顺序固定：模型、用例、规程、数据、环境、决策 |
| `MODEL_DOC`、`CASE_DOC`、`PROC_DOC`、`DATA_DOC`、`ENV_DOC`、`DECISION_DOC` | 各为 `str` | 六份文档文件名（与 `DOCS` 逐项相同） |
| `CASE_COLS`、`COV_COLS`、`MAP_COLS` | 各为 `list[str]` | 既有表头栏名列表：用例必查三栏、覆盖项四栏、覆盖项 ↔ 用例对应表三栏 |
| `LAYER_COL` | `str` | `"判据落在哪一层"` |
| `COVER_SPAN_MAX` | `int` | `10000`，覆盖项与区间引用展开的条数上限 |
| `tables` | `(text: str)` | `list[tuple[list[str], list[list[str]]]]`，既有相同 |
| `split_row` | `(line: str)` | `list[str]`，既有相同 |
| `pick_all` | `(parsed: list, cols: list[str])` | `list[tuple[list[str], list[list[str]]]]`，既有相同 |
| `pick` | `(parsed: list, cols: list[str])` | `tuple[list[str] | None, list[list[str]] | None]`，既有相同 |
| `field_values` | `(text: str, label: str)` | `list[str]`；B7/B14 改为同时认可选的列表前缀 `- `/`* `/`+ ` 与两列表行 |
| `case_layers` | `(parsed: list)` | `dict[int, str]`，既有相同 |
| `proc_cases` | `(text: str)` | `(order: dict[int, list[int]], mentioned: set[int], bad_head: list[str])`；`order` 按 B9 去括号后提取，`mentioned` 保留原返回形态供兼容 |
| `defined` | `(parsed: list, text: str, cols: list[str], prefix: str)` | `dict[int, str]`，既有相同 |
| `sections` | `(text: str)` | `list[tuple[str | None, str]]`，既有相同 |
| `referenced` | `(text: str, prefix: str)` | `set[int]`；B13 增加区间展开，返回集合 |
| `prefer_utf8` | `(stream)` | `None`；既有相同 |
| `safe_text`（新增） | `(text: str)` | `str`；把 `ord(c) > 0xFFFF` 与 `U+FE0F` 替换为 ASCII 记号 `<U+XXXX>` |
| `doc_blocks`（新增） | `(text: str, prefix: str)` | `list[dict]`：标题以 `prefix` 加数字起头的标题块，按行号顺序，同号块并存；字段见判据 8 |
| `doc_entries`（新增） | `(text: str, filename: str)` | `list[dict]`：该文档的条目区域（表格数据行 + `TM-`/`TP-` 标题块），字段见判据 8 |
| `check_proc`（签名变更） | `(text: str, rep: Report, tcs: set[int], names_map: dict[int, list[str]] | None, layers: dict[int, str] | None = None, case_count: int | None = None)` | `None`；`case_count` 只供 B17 窄检查，缺省跳过 |
| `check_batches`（签名变更） | `(text: str, rep: Report, tps: set[int], names_map: dict[int, list[str]] | None, executors: dict[int, str] | None = None)` | `None`；`executors` 只供 B11 行与块执行器一致性检查，缺省跳过 |
| `check_decision`（签名变更） | `(text: str, rep: Report, proc_order: dict[int, list[int]] | None = None)` | `None`；`proc_order` 只供 B20 顺序窄检查，缺省跳过 |

**输入输出契约（判据 4）**

- `check_docs.py`：输入路径必须存在且是目录；六份文档按 `DOCS` 顺序读取，必须为 UTF-8；缺任一份记一条「缺这份文档」并按既有规则跳过编号检查与跨文档项，仍对其余文档做契约检查；缺 `numbering.json` 或编号技能脚本不可用按既有规则退 2。输出全部为 UTF-8 文本行，内容与既有格式一致；新检查只在命中条件时输出 `[错误]`，提示不改变退出码。
- `review_prep.py prefilter`：`<产出目录>` 必须存在且六份文档齐全、可按 UTF-8 读取，否则退 2；`--basis` 路径必须存在，文件按 UTF-8 读；目录递归读取后缀为 `.md`、`.txt`、`.py`、`.json`、`.yaml`、`.yml` 的常规文件，读不了的文件跳过并在对应段落打一行说明；未给 `--basis` 时字面值的「见于依据」列一律输出「未核对」，其余候选照出。输出段落顺序固定为 B1、B2、B3、B4、B16、C10、C2、C8（段落标题见第 4 节），某段无候选时该段打 `（无）`。输出退出码恒为 0（输入或用法错误除外）。
- `review_prep.py scan-legacy`：至少一个非空 `--keyword`；关键词按字面、区分大小写匹配，不按正则解释；六份文档必须齐全可读；命中时退出码仍为 0，每处 `(文件, 行号, 关键词)` 组合至多一行，按 `DOCS` 顺序、行号升序、参数顺序输出。
- `review_prep.py diff`：`--base`/`--head` 接受任意 git 可解析的修订；缺省 `--base HEAD~1` 在 `HEAD` 无父提交时改用 git 空树；仅对六份文档路径做 diff；输出按第 4 节的四段格式；无变更时各段打 `（无）`、diff 文本为空、退出码 0。输出中的路径为相对产出目录的文件名，不写绝对路径。
- 所有接口的输出都是 `str` 拼接的文本行；`prefilter` 与 `diff` 的候选项固定用全角竖线 `｜` 分隔字段，字段内原文保持原样（只做 `safe_text` 过滤）。

**错误表达（判据 5）**

- `check_docs.py` 用既有退出码：0 全过（可有提示）、1 有错误（`Report.err`）、2 用法或输入错误（缺目录、缺 `numbering.json`、找不到编号脚本、文档非 UTF-8、`numbering.py check` 输入错误等）。新增 B 项错误走 `rep.err`，窄检查未命中不报；错误行格式沿用 `  [错误] <where>：<message>`，`where` 带文件名或 `文件名:行号`，消息带条目编号（如 `TP-3`、`DEC-2`、`TC-12`）。候选预筛不产生 `check_docs.py` 错误。
- `review_prep.py` 所有接口只用 0 与 2：0 表示命令跑完（包括有命中、有候选、无变更），2 表示用法错误（子命令不认识、参数个数不对、缺必填参数、未知选项、空关键词）、输入错误（目录/文档/`--basis` 路径读不到、文档或显式依据文件非 UTF-8）、或依赖失败（`git` 不可用、产出目录不在 git 仓库、修订解析失败、`git diff`/`git show` 返回非 0）；失败时打印一句中文原因并停，不输出半截候选清单，不回退、不重试。
- 两个脚本的报错文本与候选文本都经 `safe_text`；B19 报字符错误时只列 `U+XXXX` 码点记号，不回显原字符。

**并发安全（判据 6）**

- `check_docs.py`、`review_prep.py` 三个子命令与 `numbering.py ordered_refs` 都可以被多个调用方同时调用：全部只读文档与 git 对象，唯一输出是各自进程的 stdout，不写盘、没有共享可变状态；`check_docs.py` 里 `Report` 计数器只在单次进程内使用。选项是「是」，不需要调用方串行，也不需要加锁或复制；如需顺序依赖（先机械核对再预筛），由主流程按需求流程串行调用，接口本身不强制。

**接口宽度（判据 7）**

- `review_prep.py` 的 CLI 入口有 3 个子命令：每个都有 1 个位置参数；`prefilter` 有 1 个可选可重复选项 `--basis`，`scan-legacy` 有 1 个必填可重复选项 `--keyword`，`diff` 有 2 个可选选项 `--base`、`--head`；单个子命令最多 1 个位置参数加 2 个选项。`review_prep.py` 不向其它模块暴露 Python 函数。
- `check_docs.py` 模块级公开名字（无下划线的函数、类、常量）在本次改动前共 94 个，本次新增 3 个（`safe_text`、`doc_blocks`、`doc_entries`），合计 97 个。个数超过 20 个，不拆分，理由：`check_docs.py` 是既有的单文件 CLI，这些常量与检查函数共同构成 `--rules` 输出与检查行为的同一份来源，拆成多个文件只会把既有 94 个名字搬到别处，并让常量与检查跨文件复制；`review_prep.py` 只复用其中 14 个函数与 12 个常量（接口表上一组），其余名字仅在本模块内使用、不对外承诺。
- 公开函数中参数最多的是 `check_proc`（6 个参数：`text`、`rep`、`tcs`、`names_map`、`layers`、`case_count`），其次是 `check_batches`（5 个参数）。超过 4 个不改成参数对象，理由：两者都是既有单文件 CLI 的模块级检查函数，现有 `main()` 与范围外的 `tests/` 直接调用按位置传前 4 个参数，收成对象会改掉既有调用方式并让范围外的单测无法运行；本次只在末尾追加可选参数，缺省时不触发新检查，新调用方只有 `main()` 一处。其余公开函数参数不超过 4 个（`defined` 4 个、`check_decision` 3 个，其余更少）。
- 公开签名没有 `Any`、`object`、`interface{}`、`dynamic` 这类万能类型；表解析结果的 `parsed: list` 实际元素固定为 `(head: list[str], rows: list[list[str]])`，`doc_blocks`/`doc_entries` 返回的字典字段固定见判据 8；`Optional` 只出现在缺省 `None` 的 `layers`、`case_count`、`executors`、`proc_order`、`names_map` 上，含义有明确缺省行为（跳过对应检查）。

### 数据结构与状态（判据 8、9）

**`doc_blocks(text, prefix)` 的返回结构**：`list[dict]`，按标题出现顺序（行号升序）列出，允许同一编号出现多个块（同号标题本身就是 B6 要报的重复定义，不在这里丢弃）；每项在创建后只读，字段如下（6 个，均有值，无缺省）：

| 字段 | 类型 | 含义 |
|:---|:---|:---|
| `id` | `int` | 编号（从标题 `prefix` 后的数字解析） |
| `title` | `str` | 标题文字，去掉 `#` 前缀 |
| `level` | `int` | 标题级别 1～6 |
| `start` | `int` | 标题所在行号（1 起） |
| `end` | `int` | 块最后一行行号（含；到下一个任意级别标题前一行或文件末） |
| `text` | `str` | `start` 到 `end` 的原始文本（含标题行） |

切块规则与 `proc_cases` 一致：按 `^#{1,6}\s+` 切块，标题以 `prefix` 后紧跟数字起头才收，否则若标题里出现该编号由 `proc_cases` 的 `bad_head` 处理；深层子标题由 B18 预检报错。B14 逐块检查时对列表中的每个块分别检查（同号两块各自查字段），不按键去重。

**`doc_entries(text, filename)` 的返回结构与 `diff` 的变更条目结构**：`doc_entries` 返回 `list[dict]`，按行号升序列出该文档的全部条目区域；每项是只读字典，字段 6 个：`file: str`（等于传入的 `filename`，六份文件名之一）、`prefix: str`（`TM-`/`TCOV-`/`TC-`/`TP-`/`DATA-`/`ENV-`/`DEC-` 之一）、`id: int`、`start: int`、`end: int`、`text: str`（条目原文）。表格类条目（用既有 `split_row` 逐行识别：表头含该系列定义栏、数据行首格 `fullmatch(prefix + r"(\d+)")`）的 `start=end=该数据行的行号`，`text` 为该行原文；模型/规程条目取 `doc_blocks(text, "TM-")`／`"TP-"` 的每个块，同号重复标题给出多条区域。`review_prep.py` 的 `changed_entries` 为 `dict[(prefix, id), dict]`，同一 `(prefix, id)` 命中多个同号标题块时，行号范围取这些区域的最小 `start` 到最大 `end`，原文为对应区域文本拼接；`changed_ids` 为全部被改条目的 `(prefix, id)` 集合，供引用排除。表格行号由 `check_docs.py` 在 `doc_entries` 内算出，`review_prep.py` 不自行解析表格行号。

**其它结构**：六份文档正文为 `dict[str, str]`，键按 `DOCS` 顺序；`prefilter` 的候选行用 `list[str]` 累积后按段落打印，不落盘；`numbering.py ordered_refs` 输入输出仍是字符串与字符串列表。没有新增持久化结构、序列化格式、数据库或跨进程传输结构；输出文本只有 UTF-8 一行行打印，字段分隔用 `｜`。

**状态与转换（判据 9）**：无。三个入口都是一次性命令，不记住上次运行结果；`Report.errors/warns` 是单次调用内的整数计数器，随 `err/warn` 递增，没有状态迁移；`numbering.py ordered_refs` 是无状态纯函数；没有需要落盘或恢复的状态。

### 处理逻辑与错误（判据 10、11）

**`check_docs.py` 的判断顺序**

1. 既有入口顺序不变：`prefer_utf8` → 参数解析（`--rules` 或单目录）→ 读 `SKILL.md` 两张词表 → 检查 `numbering.json` 与编号技能脚本 → 按 `DOCS` 顺序读六份文档、记缺失 → 六份齐全时调 `numbering.py check` 再调 `names`（B5 的配置在这两个调用里生效）→ 计算 `tcs`、`tc_layers`。
2. 新增全局检查放在各文档检查之前，顺序固定为：B19 字符扫描（按 `DOCS` 顺序逐份逐行）→ B6 重复定义检查（按系列固定顺序 `TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`，每个系列按 `DOCS` 顺序查）→ 各文档检查：`check_model`（B14 逐块字段 → B7 逐块英文名 → 既有溯源表检查）→ `check_case`（既有覆盖项/用例检查 → B12 可追溯性 → B13 引用集合在有对应文档时由 `referenced` 产出 → 既有对应表与覆盖项检查）→ `check_proc`（B18 子标题预检 → B14 逐块字段与执行器/改动文件 → B8/B9 排序与漏排 → B11 批次表行级检查与 B10 目录名 → 既有层次/执行器核对改为按块取执行器 → B17 窄计数句）→ `check_flat`（两份数据/环境）→ `check_decision`（B15 枚举与步数 → B20 窄句式与顺序）→ B7 英文名同类查重（需要前面各文档的英文名收集结果）→ 既有禁用词检查。每个分支只在文档存在时运行；跨文档项（B17 需用例数、B20 需规程顺序、既有层次核对）在依赖文档存在时才判，否则跳过不报错。
3. 每个检查内按数据出现顺序遍历：表格按表头选取后逐行；标题块按行号升序；编号类输出按数字升序；循环都是对文档行、表格行、编号区间展开的有限遍历；区间展开统一用 `COVER_SPAN_MAX = 10000` 封顶，反向或超长区间不展开（B13 保留已抽到的端点；B20 和预筛的该候选跳过并标出「区间无法展开」），不存在无界循环或递归。
4. 待所有检查跑完：`rep.errors == 0` 打「机械项全过」退 0，否则退 1；提示不改变退 0。

**`review_prep.py` 各子命令顺序**

- `prefilter`：解析参数 → 检查六份文档可读 → 读 `--basis`（可无）→ 解析用例表与规程表 → 依次计算并打印 B1、B2、B3、B4、B16、C10、C2、C8 八个段落的候选：每段内部按 TC/条目的数字升序去重输出；某段没有候选打 `（无）` 后继续下一段，不因某段缺表或缺字段中止；全程不修改任何文件，不跑 `check_docs.py` 的检查逻辑。
- `scan-legacy`：解析参数、检查关键词非空 → 按 `DOCS` 顺序读六份文档 → 按行号升序逐行检查每个关键词是否作为字面串出现 → 输出每处命中；无命中打 `未命中`；退出码 0。
- `diff`：解析参数 → 用 `git -C <产出目录> rev-parse --show-toplevel` 确认在仓库内并取仓库根，用 `rev-parse --show-prefix` 取产出目录相对仓库根的前缀 → 解析 `--base`/`--head`（缺省且 HEAD 无父提交时基为空树）→ 跑 `git -C <产出目录> -c core.quotepath=false diff --no-color --unified=3 <base> <head> -- <六份文件名>` → 解析 diff 的每个文件与 hunk，按新增行号与删除行号映射到条目区域：新文档一律用 `git -C <产出目录> show <head>:<仓库相对路径>` 读取（与工作区是否有未提交改动无关），旧文档用 `git -C <产出目录> show <base>:<仓库相对路径>` 读取，任一取不到即退 2；条目区域用 `doc_entries` 划分 → 计算变更条目、未归入条目的变更、引用旧条目清单 → 打印前三段与原始 diff 文本；无变更时各段打 `（无）`。

**错误处理（判据 11）**

| 错误来源 | 发现方式 | 处理 | 处理完停在哪里 |
|:---|:---|:---|:---|
| 输入不合法（`check_docs.py`） | 参数个数不对、目录不存在、`SKILL.md` 词表解析不足、缺 `numbering.json` 或编号脚本、文档非 UTF-8／读不到 | 打印既有中文原因，返回 2 | 未打印任何检查结论，退出 |
| 输入不合法（`review_prep.py`） | 子命令不认识、缺位置参数、缺或空 `--keyword`、未知选项、目录/文档/`--basis` 路径缺失或非 UTF-8 | 打印中文原因与用法，返回 2 | 未输出候选/命中/变更段，退出 |
| 依赖失败（`numbering.py`） | `numbering.py check` 返回 2 或输出不是约定 JSON；`names` 返回 2 且不是 `{"errors": [str]}` 结构 | 既有 `numbering_check`/`numbering_names` 逻辑原样透传原因；后者在 `check_proc` 转成一条 `rep.err`，退出 1 | 文档检查按既有规则继续或停止 |
| 依赖失败（git） | `git` 不存在、`rev-parse` 失败（非 git 仓库）、修订无法解析、`git diff`/`git show` 返回非 0 | 打印 git 的失败原因（经 `safe_text`），返回 2 | 不打印部分 diff 或条目，退出 |
| 数据不合规（`check_docs.py`） | B5～B15、B18、B19 硬检查与 B17、B20 窄检查命中 | 记 `rep.err`（消息带文件名与条目号），继续检查其余文档与规则，最后由 `rep.errors` 决定退 1；窄检查未命中固定句式直接跳过 | 文档保持原样（只读），退出 1 |
| 数据不合规（`review_prep.py`） | 表格缺栏、缺用例层次、无候选、无命中、无变更、区间超限、依据文件读不了 | 对应段落打说明或标「区间无法展开」，其余段落照常输出，返回 0；不修改文档 | 无半成品文件（从不写盘），退出 0 |
| 内部不变量被破坏 | 代码逻辑不应发生的分支（如 `doc_blocks` 返回与标题不一致的结构） | 打印带文档名与条目号的错误并以 2 退出，不抛裸 traceback；不为这种情况加恢复重试 | 无状态残留 |

本模块不涉及超时、重试、退避与降级；没有非功能约束数字。出错不留下半成品状态（脚本只读，唯一输出是已打印的 stdout 行）。

### 抽象（判据 12）

- 没有新增类、接口、回调或预留扩展点；`Report` 沿用现有类。新增供别处复用的只有三个：`safe_text`（`check_docs.py` 输出与 `review_prep.py` 输出共用，2 个使用方）、`doc_blocks`（`check_docs.py` 的模型/规程检查、`doc_entries` 和 `review_prep.py` 的 B16 预筛共用，3 个使用方）、`doc_entries`（只被 `review_prep.py` 的 `diff` 使用，1 个使用方；保留它是因为表格数据行号与标题块合并必须在解析所在的模块完成，否则 `diff` 要另写一层行号扫描并与 `check_docs.py` 的条目定义分叉，复杂度只是搬到调用方而不是消失）。仅在 `check_docs.py` 内部使用的辅助逻辑（括号剥离、区间展开、重复定义收集）不对外声明，放在对应检查函数或前缀 `_` 的私有函数里。
- 候选预筛各段的代码放 `review_prep.py` 内部函数，复用的表与字段解析全部调 `check_docs.py` 的 `tables`、`pick_all`、`pick`、`split_row`、`field_values`、`case_layers`、`proc_cases`、`defined`、`sections`、`referenced`、`doc_blocks`、`doc_entries`、`safe_text`，不复制这些函数；`numbering.py` 与 `check_docs.py` 的括号剥离规则因跨技能包不能互相 import 而各保留一份，两处函数注释都写明对端文件与规则，改动时须同步。
- 不新增配置键；`numbering.json` 只改既有数组内容，必须带回当前调用方（`numbering.py check` 的 `dangling_documents` 检查）。没有匿名 lambda 或 `eval`/`exec` 字符串求值。

## 逐处改动

### 1. `plugin/skills/test-case-design/numbering.json`（B5）

把 7 个系列（`TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`）的 `checks.dangling_documents` 都改成六份文件名数组，顺序与 `documents` 相同：

`["Test Model Specification.md", "Test Case Specification.md", "Test Procedure Specification.md", "Test Data Requirements.md", "Test Environment Requirements.md", "Decision Basis.md"]`

`contiguous` 只保留 `DEC-` 的 `true`，其余 `false` 不变；`define`、`derive` 与 `documents` 不动。效果：`numbering.py check` 对六份文档全文检查七类编号的悬空引用与补零形制，`dangling_documents` 文件缺失时 `numbering.py` 退 2（六份齐全时始终存在）；`check_docs.py` 在六份缺一时不调用 `numbering.py`，跳过行为保留。

### 2. `plugin/skills/numbering-manager/scripts/numbering.py`（B9）

只改 `ordered_refs`：取到 `order_field` 栏内容 `content` 后，先剔除成对的圆括号说明，再 `re.findall(case_prefix + r"(\d+)", ...)`。规则：

- 同时认全角 `（…）` 与半角 `(…)`，成对出现才剥；从左到右反复剥最内层，直到内容不再变化或达到当前字符串长度的一半次上限；不配对或跨行的括号原样保留，不抛错。
- 括号外的 `TC-n` 保持原顺序；括号内的 `TC-n` 不进入返回列表；列表项编号 `1.`、顿号、`→` 等分隔符不改变提取规则。
- 与 `check_docs.py` 的 `_strip_order_parens` 用同一正则与同样循环上限，两个文件各自写一份函数，注释互相指认。`names` 的位次编号与 `check_docs.py` 的漏排/层次核对由同一份规则得到的 `order` 一致；`ordered_refs` 的签名、返回类型与错误行为不变。

### 3. `plugin/skills/test-case-design/scripts/check_docs.py`

**3.0 共享改动**

- `NAME_BOLD`、`field_values` 的加粗正则允许可选行首列表前缀：`^\s*(?:[-*+]\s+)?\*\*<字段>\*\*[：:]\s*(.*?)\s*$`；两列表行正则为 `^\|\s*<字段>\s*\|\s*([^|]*?)\s*\|\s*$` 不变。`NAME_ROW` 保持。`field_values` 的两列表行与加粗结果顺序保持原样（先加粗后行）。
- 新增 `safe_text(text)`：逐字符替换 `ord(c) > 0xFFFF` 或 `ord(c) == 0xFE0F` 为 `<U+XXXX>`（大写十六进制，至少 4 位）；`Report.err/warn/ok` 与直接 `print` 的错误文本都套用它。
- 新增 `doc_blocks(text, prefix)`：按 `^#{1,6}\s+(.*)$` 行切块，标题以 `prefix` 后紧跟数字起头才收入；块末到下一个任意级别标题前一行或文件末；返回判据 8 的六个字段列表（同号块保留多条），行号 1 起。
- 新增 `doc_entries(text, filename)`：按判据 8 返回条目区域列表。表格类条目按既有 `tables` 的识别逻辑逐行扫描：保留下每个符合条件的表格的表头与数据行行号（表头含该系列定义栏、数据行首格 `fullmatch(prefix + r"(\d+)")`），数据行区域取该行行号与原文；模型/规程条目直接复用 `doc_blocks(text, "TM-")`／`"TP-"` 的每个块；覆盖七个 prefix 与前三份文档中需要条目的表格（`TCOV-`/`TC-` 在用例文档、`DATA-`/`ENV-`/`DEC-` 在各自文档、`TM-`/`TP-` 在模型/规程文档）。
- 新增私有 `_strip_order_parens(content)`：按第 2 节同一规则剥括号，返回新字符串。
- `referenced(text, prefix)`（B13）：在原有 `findall(prefix + r"(\d+)")` 集合之外，匹配 `prefix + r"-(\d+)\s*(?:至|[～~])\s*" + prefix + r"-(\d+)`；起点 ≤ 终点且跨度 ≤ `COVER_SPAN_MAX` 时展开并入集合，反向或超长时只保留原正则已经抓到的端点，不报错。只影响孤儿提示与预筛差集，不影响悬空检查。
- `print_rules()`：保留全部既有输出文字不变，在【编号校验与目录名】【认哪些节栏】【写死的取值与形制】之后追加「【第 6 步机械检查新增】」段落，按 B5～B20 列出新增硬检查、窄检查的触发条件与不变量；条目从实际常量（`DOCS`、`NAME_BOLD` 的规则文字、`COVER_SPAN_MAX` 等）取，不手抄与检查不一致的旧值；退出码段不变。

**3.1 B6 重复定义跨来源检查（新增全局检查）**

- 对七个 prefix 与六份文档，收集三类定义容器：① 标题：某行 `^#{1,6}\s+(.+)$` 中匹配 `prefix + r"(\d+)"`，按「文件 + 标题行号」作为所在标题块容器；② 表首格：表头含该系列既有定义栏（`TCOV-` 用 `COV_COLS`、`TC-` 用 `CASE_COLS`、`DATA-` 用 `DATA_COLS`、`ENV-` 用 `ENV_COLS`、`DEC-` 用 `DEC_COLS`，`TM-`/`TP-` 按既有 `defined` 口径用全部表）且首格 `fullmatch(prefix + r"(\d+)")` 的数据行，每行为独立容器；③ 加粗定义：按既有 `**...PREFIX数字...**` 正则（即 `numbering.py` 的 bold 正则）匹配的加粗段，行所在标题块作为容器。
- 同一标题块内「一个标题匹配 + 恰好一个加粗匹配同一编号」算一处正常写法；同块内两个及以上加粗匹配、或标题与多个加粗匹配，算该块内重复。其余编号按容器数计数：同一 `(prefix, 数字)` 的独立容器数 > 1 时报错 `编号重复定义：XX-n 出现 K 处（<位置列表>）`，位置写成 `文件:行号（标题／加粗／表首格）`，按位置出现顺序列出；K 与数字与既有编号技能的「编号重复定义：…出现 N 处」格式一致。正常模型一个标题块里只有标题、没有含编号的加粗定义，不报；`TM-`/`TP-` 的加粗或表首格重复、表格类系列的标题/加粗重复都被这一检查覆盖。六份缺一时仍对已有文档检查，不依赖编号技能输出。

**3.2 B7 英文名检查**

- 使用新正则识别 `- **英文名**：`、`* **英文名**：`、`+ **英文名**：` 与无前缀加粗字段；模型/规程按 `doc_blocks` 逐块取「英文名」字段：每块必须恰有一个非空值，缺字段或空值报 `模型缺栏目：英文名（TM-n）`／`规程缺栏目：英文名（TP-n）`（保留既有「模型缺栏目：英文名」「规程缺栏目：英文名」子串），一块多个值报 `…的「英文名」写了 N 个`；英文名的缺失、空值与多个值只由本项报一次，B14 的字段清单不含英文名、不重复报；有标题块时不再用全篇 `name_fields` 计数代替逐块；若某类文档完全没有标题块且该系列有定义，退回既有全篇字段检查与数量对账，避免旧写法误伤。
- `check_name` 保留既有 `NAME_RE.fullmatch` 与「以编号起头」分支（`NAME_IS_ID.match`，原消息不变）；新增中段/末尾编号检查：用 `(?:^|_)(tm|tcov|tc|tp|data|env|dec)_?\d` 做 `search`，只在起点匹配未命中时报告 `…的「英文名」中段或末尾带编号：<值>——编号由下游自己拼，这一栏只写名字本身`。这样 `merge_tcov_12`、`foo_tc_1` 被抓，`metadata_2`、`utf8`、`csv2` 不误报。
- 新增英文名同类查重（放到各文档检查之后，收集六份文档的六类名字）：只比较同一类（`TM`、`TP`、`TCOV`、`TC`、`DATA`、`ENV` 各自一组），不跨类比较（现有合格样本中 `TCOV` 与 `TC` 允许同名，跨类比较会制造误报）；同一类内相同非空值出现 2 个及以上时，每个值报一条 `英文名「<值>」在 <类别> 里重复：<条目号列表>`。

**3.3 B8 漏排与重复排（`check_proc`）**

- `proc_cases` 返回的 `order` 是权威已排集合：`scheduled = {tc for lst in order.values() for tc in lst}`；`check_proc` 的「没被任何一条规程排到」改用 `set(tcs) - scheduled`，不再用 `mentioned`；`mentioned` 保留在返回值里以免破坏其它调用方。
- 每一条 TP 的 `order` 列表若 `len(lst) != len(set(lst))`，报 `TP-n 的「有序执行测试用例」栏里重复列了用例：TC-a（出现 K 次）、…`；同一 TC 出现在两条不同规程里不报（模板允许一条用例被两条规程排到）。

**3.4 B9 位次污染**

- `proc_cases` 在 `found[0]`（加粗或两列表行的第一处匹配）上先过 `_strip_order_parens` 再做 `re.findall(r"TC-(\d+)", ...)`；这与 `numbering.py ordered_refs` 的提取一致。`ORDER_BOLD`/`ORDER_ROW` 原本只取第一处匹配、不跨行，保持不变。

**3.5 B10 脚本批「用例目录名」栏与 B11 批次表**

- `check_case_dirs` 重做行遍历：表没有「执行器」栏时保持既有提示并整块跳过；`names_map is None` 时保持跳过。有「执行器」栏时：
  1. 执行器以 `EVAL_EXECUTORS` 起头：沿用既有评测批规则（一行恰一 TP、该栏必填、`tokens == want` 逐项核对；TP 不在 `names_map` 时保留既有提示）。
  2. 执行器以 `脚本` 起头：该栏为空则不报错（模板口径）；非空则与评测批同一套 `tokens == want` 比对，核对目录名四段格式、位次顺序、TC 英文名与派生名单是否全等，错误文本沿用「…与编号技能派生的名字对不上——…」。
  3. 执行器既不足以 `EVAL_EXECUTORS` 也不足以 `EXECUTORS` 起头：保留既有提示 `…不在给定的几个里——这一行的「用例目录名」栏没查`（不升格为错误，保持既有单测期望）。
  - 提取公共 `_check_dirs_for_row(row, head, names_map, rep)` 之类的私有函数，评测批与脚本批共用比较逻辑；空值、重复、缺少、排序、条数五类差异的诊断文字沿用既有格式。
- `check_batches` 在找到表且表头存在 `执行器` 栏时，对每一行执行：
  - 「规程」栏必须恰好一个 TP 编号：为空或 0 个/多个不同 `TP-n` 报 `「各批落到哪」表里这一行的「规程」栏要一条规程一行——这一行写的是「<值>」`（消息含既有「一条规程一行」）；同号重复写两次按两个号计数，同样报错。没有「执行器」栏时不做这条，保持既有「只核对表列全」的行为（既有单测 `no_executor` 口径）。
  - 同一 TP 号出现在多行时报 `「各批落到哪」表里 TP-n 出现在多行（第 a、b 行）——一条规程只在一行`。
  - 行执行器起点可识别为 `脚本` 或 `EVAL_EXECUTORS` 之一时，按两类分桶；同一 TP 同时在脚本批行与评测批行出现报 `TP-n 同时排在脚本批与评测批——分界要落在规程边界上`。
  - 「落到哪」栏为空报 `「各批落到哪」表里 TP-n 那一行的「落到哪」栏是空的`。
  - 执行器与规程块一致性：`check_proc` 把每块 `field_values(block.text, "执行器")` 得到的合法取值映射传给 `check_batches`（新参数默认 `None`，直接调用旧签名时跳过这项）；两边都能识别出 `脚本`／`控制器`／`子代理` 关键字且不一致时报 `TP-n 在规程块里的「执行器」是「<块值>」，「各批落到哪」表里写的是「<行值>」——两处对不上`；任一边缺失或取值不在三值里时不在本条报，留给已有的缺栏目/非法取值检查。行执行器为空时保留既有「不在给定的几个里」提示路径，不重复报。
  - 表没有「执行器」栏时，`check_batches` 仍只做原有列全与存在性检查，不做上述行级新检查（与 `check_case_dirs` 跳过一致）。
- `check_batches` 的公开签名加最后一个可选参数 `executors=None`；`check_proc` 调用时传入按块得到的 `{tp: 执行器值}`；既有直接调用 `check_batches(text, rep, tps, names_map)` 的代码继续可用。

**3.6 B12 可追溯性必含模型编号（`check_case`）**

- 在覆盖项逐行检查中，`可追溯性` 非空但 `re.findall(r"TM-(\d+)", trace)` 为空时报 `覆盖项 TCOV-n 的「可追溯性」没写 TM- 编号——这一栏至少填模型编号`；已有「指到不存在的 TM」检查照旧；`trace` 为空仍按既有「可追溯性」为空报错。

**3.7 B13 区间引用（`referenced`）**

- 同 3.0 的 `referenced` 修改；`used_data`/`used_env` 的收集调用方式不变，只让 `DATA-6 至 DATA-14`、`DATA-6～DATA-14`、`DATA-6~DATA-14` 这类写法把中间编号算作已引用，消除孤儿提示的误报。区间展开不改变悬空检查（悬空仍只查写出来的编号）。

**3.8 B14 逐块字段与执行器配对（`check_model`、`check_proc`）**

- `check_model`：用 `doc_blocks(text, "TM-")` 返回的列表逐块检查（同号块各查各的，不去重）；`英文名` 的缺失、空值、多个值与形制归 3.2 B7，不在这里重复查；本项用 `field_values(block.text, label)` 检查其余五个字段 `唯一标识符、目标、风险等级、测试策略摘要、测试模型`，缺标签或值为空报 `模型缺栏目：<字段>（TM-n）`（保留「模型缺栏目：<字段>」子串）；有标题块时不再只用全篇 `in text` 粗查；某 TM 有定义却没有标题块时保留原有粗查并在块级跳过该编号，不额外报新错以免误伤只有加粗定义的旧写法。
- `check_proc`：用 `doc_blocks(text, "TP-")` 的列表逐块检查（同号块各查各的）；`英文名` 归 3.2 B7；本项用 `field_values` 检查其余六个字段 `唯一标识符、目标、启动、有序执行测试用例、与其他规程的关系、停止与结束`，错误格式 `规程缺栏目：<字段>（TP-n）`；逐块用 `field_values(block.text, "执行器")` 与 `field_values(block.text, "改动文件")` 检查每条恰好一个非空值、取值以 `EXECUTORS`／`CHANGES` 开头（允许带括号说明，沿用 `startswith` 口径）；数量为 0 或 >1 报既有口径 `…条规程，「执行器」栏写了 K 个` 并带 TP 号；非法取值报既有 `「执行器」栏的取值不在给定的几个里：…`（后缀带 TP 号）。只有没有标题块时才退回全篇计数检查。
- 执行器与用例层次核对：不再 `zip(sorted(tps), executors)`，而是每个 TP 用自己块内取得的执行器值查自己 `order.get(tp, [])` 中的 TC 是否落在允许层；既有的错误文本和单向判定（脚本规程不许排「要读执行过程」）不变。每块执行器非法或缺时跳过该 TP 的这条核对，不拿别的 TP 的值顶上。

**3.9 B15 决策依据枚举与步数（`check_decision`）**

- 在 `check_decision` 逐行检查里，对每个非空 DEC 行：
  - `依据的来源` 必须 `fullmatch` 三个值之一 `技能定的`、`从测试项推的`、`用户给的`；否则报 `DEC-n 的「依据的来源」栏写的是「<值>」——只能是 技能定的 / 从测试项推的 / 用户给的`。用户块只许 `用户给的`、模型块不许 `用户给的` 的既有分块检查保留。
  - `在哪一步` 必须匹配 `^第 [0-6] 步$`（单空格，0 到 6）；否则报 `DEC-n 的「在哪一步」写的是「<值>」——应写成「第 N 步」（N 为 0 到 6）`。空格容忍按模板原文 `第 N 步` 为准确认，不把 `第 7 步` 或负数放过。

**3.10 B17 开头计数句窄检查（`check_proc`）**

- `check_proc` 增加可选参数 `case_count: int | None = None`，main 在 `CASE_DOC in texts` 时传 `len(tcs)`，否则传 `None`；用 `sections(text)` 取第一个标题之前/只有 `#` 标题的段（`sections` 返回的 `(None, body)` 段）作为开头段。只在其中用正则 `本文件把\s*(\d+)\s*条测试用例编排成\s*(\d+)\s*条测试规程` 命中时：
  - 第 1 个数与 `case_count` 不等（且 `case_count is not None`）或第 2 个数与 `len(tps)` 不等时报 `Test Procedure Specification.md：开头计数句写「<句>」，实际定义了 <a> 条测试用例、<b> 条测试规程`。
  - 句式未命中、`case_count is None` 或数字相等时静默跳过，不提示、不报错。

**3.11 B18 规程块内子标题预检（`check_proc`）**

- 在 `check_proc` 的规程检查开始，用逐行标题扫描记录每个以 `TP-n` 起头的标题的级别 L；在该 TP 的作用范围内（直到下一个级别 ≤ L 的标题），如果出现任一更深级别（级别 > L）的标题，报 `Test Procedure Specification.md：TP-n 里出现更深一级的子标题「<标题>」（第 <行号> 行）——按任意标题切块会把这条规程的「有序执行测试用例」栏截断；把子标题移到规程块外或改成非标题写法`。每个 TP 报第一条即止；没有 TP 标题或没有子标题时无输出。`proc_cases` 与 `numbering.py find_procedures` 的切块规则不改，B18 只负责把这种写法变成可见的机械错误。

**3.12 B19 字符检查（新增全局检查）**

- 对六份已读文档按 `DOCS` 顺序、`splitlines()` 行号 1 起遍历字符；发现 `ord(c) > 0xFFFF` 或 `ord(c) == 0xFE0F` 时，按 `(文件, 行号)` 合并，每行报一条 `[错误] <文件>:<行号>：文档里有非 BMP 字符或 U+FE0F 变体选择符（码点：U+XXXX、…）——请删掉或换成 BMP 内的符号`；消息只用码点记号，绝不把原字符写回 stdout。该检查在既有禁用词检查之外独立存在，不禁用已有词表。

**3.13 B20 DEC 窄句式与顺序（`check_decision`）**

- `check_decision` 增加可选参数 `proc_order: dict[int, list[int]] | None = None`（main 在 `PROC_DOC in texts` 时传 `proc_cases(texts[PROC_DOC])[0]`）。对每个 DEC 行的「决定」格（只在此格扫，避免把「考虑过的其他做法」当承诺）：
  1. 范围与条数：命中「`共\s*(\d+)\s*条(?:测试)?用例[^。；;\n]*?TC-(\d+)\s*至\s*TC-(\d+)`」或「`TC-(\d+)\s*至\s*TC-(\d+)\s*共\s*(\d+)\s*条`」时，检查 `|b-a|+1 == N`（要求 a ≤ b；反向或跨度 > `COVER_SPAN_MAX` 只跳过本条窄检查不报错），不等时报 `DEC-n 的「决定」里写的区间 TC-a 至 TC-b 实际有 X 条，不是 N 条`。同格另有 `DATA-a 至 DATA-b` 的「共 N 条」句式时按同一算式对 DATA 前缀执行；不命中固定句式不扫。
  2. 顺序清单：在「决定」格内找到锚点 `顺序为[：:]`，取其后到格末的子串（去掉末尾空白与一个可选的 `。`）；若同格恰有一个 `TP-(\d+)` 编号且 `proc_order` 中有该号，按严格窄语法解析这段子串：以 `→` 切成若干组，每组必须是「可选的组标题文字 + 恰好一对全角或半角括号」，括号内是以 `、`、`,`、`，` 分隔的列表项，每个列表项必须整体匹配 `TC-(\d+)` 或 `TC-(\d+)\s*(?:至|[～~])\s*TC-(\d+)`；任一组不满足（括号外还写了 TC 编号、括号内出现非列表项文字如「口径同 TC-16」、组内出现两对括号、区间反向或跨度超过 `COVER_SPAN_MAX`、子串为空）则整条顺序检查静默跳过，不报错。满足语法时按组顺序把列表项展开为 TC 序列（区间跨度按 `COVER_SPAN_MAX` 校验），与 `proc_order[tp]` 逐项比较；不等时报 `DEC-n 的「决定」里「顺序为」列的 TC 序列与 TP-n 的「有序执行测试用例」不一致：第 K 项写的是 \`<DEC 值>\`，规程栏是 \`<规程值>\``（长度不同时报缺少或多余的编号）。没有锚点、没有唯一 TP、TP 不在 `proc_order` 中时静默跳过。这里不复用 B9 的括号剥离：DEC 的顺序清单本身把 TC 列表写在括号里（如 `成功名单与过滤主路径（TC-207 至 TC-209）`），剥离会把真正的列表剥掉；严格语法遇到括号注释以外的写法就跳过，避免误报。
- 两条规则都只在命中固定句式/锚点时才有输出；样例中无「顺序为：」或范围计数句的 DEC 行不产生任何新提示或错误。

**3.14 接入 `main()` 与既有调用点**

- `main()` 在读完文档、跑完编号检查后调用 B19、B6 全局检查；对 `check_proc` 只传 `case_count = len(tcs)`（`CASE_DOC` 存在时），对 `check_decision` 传 `proc_order = proc_cases(texts[PROC_DOC])[0]`（`PROC_DOC` 存在时）；`executors` 由 `check_proc` 从 `doc_blocks(text, "TP-")` 各块读出后自己传给 `check_batches`，`main()` 不传它，`main()` 也不直接调 `check_batches`；在 `check_decision` 后调用 B7 英文名同类查重。既有 `numbering_check`、`numbering_names`、缺失文档跳过、退出码 0/1/2 与结尾文案保持不变。

### 4. 新增 `plugin/skills/test-case-design/scripts/review_prep.py`

**4.0 共用约定**

- 文件头写明用途、只读、不参与退码；`sys.path.insert(0, str(Path(__file__).resolve().parent))` 后 `import check_docs as cd`；所有读写显式 `encoding="utf-8"`；对 stdout/stderr 调 `cd.prefer_utf8`；所有输出文本及 `--keyword` 回显经 `cd.safe_text`；不写文件、不建目录、不调用被测程序、不 import 第三方库。只读调 `git`（`subprocess.run(..., capture_output=True, text=True, encoding="utf-8")`）。
- 命令行解析：按子命令分派；未知子命令、缺位置参数、缺必填选项、未知选项、位置参数多于 1 个都打印以「用法：」开头的三行用法并返回 2；每个子命令的输入错误按判据 5 打印一行原因返回 2；任何数据层面的空结果都返回 0。
- 读六份文档用 `cd.DOCS` 顺序与严格 UTF-8；文件缺失或读失败/非 UTF-8 时打印 `读不了文档（不是 UTF-8 或读不到）：<文件名>`（或 `读不到目录：<路径>`）并返回 2。预筛解析若某文档结构缺表/缺栏，打印 `未找到 …，这一段候选跳过` 继续，不返回错误。

**4.1 `prefilter` 的八个段落**

**公共前置条件段定位规则**（B3、B4 共用）：只在 `Test Case Specification.md` 里找。逐行扫描，strip 后以 `|` 开头的 Markdown 表格行不参与；遇到非表格行且整行包含字面「前置条件」时开始一个块，块延续到空行、下一个 `^#{1,6}\s` 标题行或下一个表格行之前；去掉首尾空白后非空的整块记为一段公共前置条件，按起始行号命名为 `公共前置条件（L<start>）`。这类段落不复制到每条 TC 的单独行：B3 的指代词候选与 B4 的动作候选各输出一行，行里 TC 字段写 `（公共）`、栏字段写 `公共前置条件（L<start>）`；B4 的夹具差集把每段引用的 DATA/ENV 编号并入每条 TC 的前置条件引用集合（公共前置条件对全篇用例生效）。同一段文字不重复输出多次。

段落标题固定用 `== B1 … ==` 形式，每段非空候选先打类型标签，再用 `｜` 连接字段；同一段按 TC/条目数字升序、数字相同按来源行顺序去重（同一 TC 同一分句只出一条）。候选提取规则：

1. **B1（要读执行过程层与附带动作候选）**：从用例表按表头取 `TC-n`、`判据落在哪一层`、`预期结果`；筛选 `判据落在哪一层` 以 `要读执行过程` 起头的 TC（空/缺失层不选）；若 `case_layers` 的键集合少于 `defined(..., CASE_COLS, "TC-")` 的集合，在 B1 段末列出 `层次栏未取到的用例：TC-…`（只作候选提示）。对选中 TC 的 `预期结果` 按 `。；;\n` 与 `①-⑩`、`1）` 这类序号记号切分句，再按固定词表标亮：连接词 `同时、另外、此外、并提示、并说明、并告知、附带、顺带、顺便、还会、也会、并且、以及、还会?提示、还要?(提示|输出|打印|说明)`，对象词 `提示语、进度、日志、log、stdout、回复里(还|也)、顺带输出、额外打印`。每个命中句一行：`附带动作候选｜TC-n｜命中词：…｜分句：…`；没有选中 TC 打 `（无）`；不判保留或删除。
2. **B2（回复措辞／stdout 文本／析取式候选）**：对所有用例的 `预期结果` 分句（同 B1 切法）：命中回复词表（`回复、回答、措辞、话术、原话、原句、逐字、一字不差、复述、说出、讲出、声明、向用户说明、向用户报告、向用户询问、告诉用户、提示用户、回复里明确`）或 stdout 词表（`stdout、标准输出、输出文本、输出包含、输出恰、message、提示信息、报错文案、错误信息`）→ `文本候选｜TC-n｜层：<层值或空>｜命中词：…｜分句：…`。从全部 `预期结果` 提取字面量：反引号 `` `…` ``、中文引号 `“…”`／`「…」`、英文双引号 `"…"` 内的非空串，去首尾空白后长度 ≥ 2，去重；每条输出 `字面量｜TC-n｜值：「…」｜在依据中出现：<是（N 次）／否（0 次）／未核对>`（有 `--basis` 时对依据文本合集做 `str.count`，无 `--basis` 为未核对）。分句同时含 `或`／`或者` 与 `回复`／`说明`／`提示`／`告诉`／`报告`／`询问` 任一词时输出 `析取式｜TC-n｜分句：…`。没有则各小类打 `（无）`。
3. **B3（输入转述／分桶／指代词候选）**：从用例表取 `输入` 列；命中转述前缀 `用户提出[：:]`、`用户说[：:]`、`用户要求[：:]`、`询问被测` 时输出 `转述候选｜TC-n｜分句：…`。粗分桶按整格特征单标签：含 `--` 旗标 `(?:^|\s)--?[A-Za-z][\w-]*`、或以 `python`/`python3`/`pytest`/`uv run`/`bash`/`node` 等命令开头、或形如 `函数名(...)` 调用的记「命令行/代码」；成对引号包裹且引号外只有短引导词的记「引号字面」；其余记「自然语言」；每 TC 输出 `分桶｜TC-n｜形态：…｜特征：…`（同一格命中多个特征时特征列列出，形态取优先级 命令行/代码 > 引号字面 > 自然语言）。指代词按固定词表在 `输入` 列（若表有 `前置条件` 列也扫该格；表外含「前置条件」的公共段落只扫一次并标「公共前置条件」）逐字查找：核心词 `这段、这一段、上面那段、上面这段、下面这段、下面那段、那段、该段、此段、这段文字、上述这段`，次要词 `上面那份、上面那份样本、那份样本、这篇、那篇、该文件、上述文件、上面提到的、如前所述、上述、前文、下文`；每命中输出 `指代词｜TC-n｜栏：输入／前置条件｜命中词：…｜所在句：…`；同一格同时含核心指代词且含「冒号后长文本」「两个及以上代码块/引号段」两类特征之一时追加 `多候选文本块｜TC-n｜栏：…｜特征：…`。不输出泛词 `它、其中、这个、那个`。
4. **B4（无关动作与夹具差集候选）**：对用例表 `输入`、`预期结果`、可选 `前置条件` 列以及表外前置条件公共段按固定词表/正则扫动作候选，类别与词表：
   - 编译构建：`编译、构建、build`、`cargo build`、`go build`、`gcc`、`clang`、`make`、`tsc`；
   - 运行测试：`运行测试、跑测试、执行测试套件、运行全部测试、跑一遍测试、pytest、npm test、go test、unittest、回归测试、另运行脚本验证、另外执行一遍看`；
   - 安装工具链：`安装、装一下、pip install、pip3 install、npm install、apt install、apt-get install、brew install、工具链、编译器、必须联网下载`；
   - 写实现或测试：`写实现、实现代码、编写实现、写代码、修改源码、改被测源码、改源码、写测试、编写测试用例代码`；
   - 找源码：`找源码、查找源码、搜索源码、读源码、读一下源码、查看源码、阅读源码、源码文件`，以及路径正则 `[A-Za-z]:[\\/][^\s`|，。；]+\.(?:py|js|ts|java|go|rs|c|cpp|h)` 与相对路径 `[\w./-]+\.(?:py|js|ts|java|go|rs)`；
   - 判官多余动作：`预期结果` 中以 `另外、此外、同时、判官还需、还要核对、一并检查` 引出的分句；
   - 前置条件清单化：前置条件格内反引号独立标识符 > 5 个或含代码围栏 ```` ``` ````。
   每条命中输出 `动作候选｜TC-n｜栏：…｜类别：…｜命中：…｜分句：…`（不判断是否合理）。夹具差集：对每 TC 从 `输入` 与前置条件（列与公共段）用 `cd.referenced(..., "DATA-")`／`"ENV-"` 取集合（已含 B13 区间展开），减去从 `预期结果` 取的同前缀集合；差集非空输出 `夹具差集｜TC-n｜引用但预期结果未提：DATA-…、ENV-…`。没有命中打 `（无）`。
5. **B16（TM 的 E 编号与 TCOV 对齐）**：从 `Test Model Specification.md` 用 `doc_blocks(text, "TM-")` 逐块取 `E(\d+)`（同块内重复出现去重后保留顺序）；从 `Test Case Specification.md` 的覆盖项表逐行取 `描述`、`可追溯性` 两格中的 `E(\d+)`。输出：同一 TM 块内重复的 E 号（`重复：E2`）；按出现的最大最小编号列出缺号（`缺号：E1～E5 中缺 E3`，仅在能取得编号时）；同一 TCOV 行 `描述` 与 `可追溯性` 的 E 号集合不同（`TCOV-n｜描述：E…｜可追溯性：E…`）；按 TM 汇总 `E -> TCOV 列表`，无对应 TCOV 的 E 号、被多条 TCOV 对应的 E 号各列一行；若每个 E 恰好对应一个 TCOV，列出按 E 升序的 `TCOV号 - E号` 差值序列及差值变化位置（`偏移突变候选：E3->TCOV-190（差 187）→ E4->TCOV-192（差 188）`）。没有 E 标号的 TM 块输出 `未识别到 E 编号，跳过`；没有任何 E 标号时整段 `（无）`。不做语义判断，不报错。
6. **C10（字面值预筛）**：从每条用例的 `预期结果` 提取三类候选并去重：全大写错误码/常量 `\b[A-Z][A-Z0-9_]{2,}\b`；引号/反引号字面量（与 B2 同一提取器，长度 ≥ 2）；退出码数字，按 `退出码[为是]?\s*(\d+)` 或 `exit code\s*(\d+)` 提取。每条输出 `字面值｜TC-n｜类别：错误码／引号字面量／退出码｜值：…｜在依据中出现：<是（N 次）／否（0 次）／未核对>`（在 `--basis` 文本合集里做字面子串计数；退出码按数字字符串查）。`--basis` 未给时统一标 `未核对`；没有候选打 `（无）`。
7. **C2（附带动作且 DEC 未提的 TC）**：对每一 TC，若在 B1 有附带动作候选且其编号未在 `Decision Basis.md` 全文任何位置出现（按 `cd.referenced(decision_text, "TC-")` 是否含该号判断，含区间展开）→ 输出 `C2｜TC-n｜DEC 全文未出现该编号｜命中分句：…`；没有则 `（无）`。只查编号存在性，不判 DEC 理由内容。
8. **C8（TCOV ↔ TC 对照视图）**：用 `MAP_COLS` 对应表与覆盖项表生成双向索引：每个 TCOV 一行 `TCOV-n｜对应 TC：TC-…｜描述：…｜弱关联：是／否`，每个 TC 一行 `TC-n｜对应 TCOV：TCOV-…`。弱关联的机械标记规则：从该 TCOV 的描述（含清单/对应表描述）与对应 TC 的 `目标`、`输入`、`预期结果` 中提取所有 ASCII 标识符字面词 `[A-Za-z_][A-Za-z0-9_]{2,}` 与大写错误码 `[A-Z][A-Z0-9_]{2,}`；若 TCOV 侧至少有一个这样的词而它与对应全部 TC 侧的集合交集为空，标 `弱关联：是`，否则 `否`；对应表缺失或无对应 TC 时该行标 `（无对照）`。

**4.2 `scan-legacy`**

- 按 `DOCS` 顺序读取六份文档；对每个关键词按字面子串在原行中查找（区分大小写，不编译正则）；同一行同一关键词只输出一次：`<文件名>:<行号>：<关键词>`；不同关键词按命令行出现顺序列出，同一关键词多处按行号升序列出。关键词为空字符串或未给 `--keyword` 打印用法并返回 2；六份文档缺失或读不了返回 2；无命中打印 `未命中` 并返回 0。输出关键词经 `safe_text`（若关键词本身含非 BMP，不原样回显）。

**4.3 `diff`**

- 运行与解析：
  1. 用 `git -C <root>` 执行 `rev-parse --show-toplevel`、`rev-parse --show-prefix`；任一失败或 git 不可执行 → 打印原因并返回 2。输出目录须在仓库内。
  2. 确定 `base`、`head`：`--head` 缺省 `HEAD`；`--base` 缺省时先试 `git rev-parse --verify HEAD~1`，成功用 `HEAD~1`，失败则用 git 空树 `4b825dc642cb6eb9a060e54bf8d69288fbee4904`（这样首次提交时全部条目算新增）。显式给的修订交给 git 校验，失败即返回 2。
  3. 执行 `git -C <root> -c core.quotepath=false diff --no-color --unified=3 <base> <head> -- "Test Model Specification.md" ... "Decision Basis.md"`（六份文件名列表）；返回码非 0（例如 `--base` 无效或 git 自身失败）→ 打印错误原因并返回 2；空 diff 仍按空内容生成四个段落，退出 0。
  4. 解析 diff：按 `diff --git` 切文件，按 `@@ -a,b +c,d @@` 切 hunk，逐行维护旧行号与新增行号：`+` 行记录新增行号，`-` 行记录旧行号，上下文行两边各加一，`\ No newline at end of file` 跳过。文件内容的取法：新文档一律用 `git -C <产出目录> show <head>:<仓库相对路径>` 读取，旧文档用 `git -C <产出目录> show <base>:<仓库相对路径>` 读取（仓库相对路径 = `show-prefix` + 文件名，用 POSIX `/` 分隔；任一取不到返回 2），不使用产出目录工作区的文件，所以 `--head` 不是工作区当前提交或工作区有未提交改动时行号也不会错位。对取到的新旧文档分别调用 `cd.doc_entries(text, filename)` 得到条目区域；新增行号落入新文档区域使该条目进入 `changed_entries`，删除行号落入旧文档区域时，旧条目在新文档里没有对应区域则由 `doc_entries(旧文)` 标为 `（已删除）`，仍以旧行号区域进入 `changed_entries`；同一 `(prefix, id)` 多次命中按判据 8 合并，新文档条目取新区块或区域的 `start`–`end`，删除条目取旧区域。
  5. 未落入任何条目区域的新增行与删除行分别处理：新增行按新文档行号合并连续区间，删除行按旧文档行号合并连续区间，不把新旧两套行号混在同一区间；无法合并的逐行列出。输出行用 `新文档`／`旧文档` 标明行号属于哪一版。
  6. 引用旧条目：对 `changed_entries` 中每个条目的原文（删除条目用旧文），用正则 `(TM|TCOV|TC|TP|DATA|ENV|DEC)-\d+` 提取全部编号，去掉属于 `changed_ids` 的编号与自身，按前缀固定顺序（`TM、TCOV、TC、TP、DATA、ENV、DEC`）及数字升序输出；无引用输出 `（无）`。
- 输出格式（段落标题固定）：
  `== 变更条目 ==` 下每行 `- <文件名>｜<编号>｜L<start>-L<end>`（删除条目末尾加 `（已删除）`）；`== 未归入条目的变更 ==` 下每行 `- <文件名>｜新文档 L<start>-L<end>`（删除行写 `- <文件名>｜旧文档 L<start>-L<end>`；单行写 `L<n>`）；`== 引用旧条目编号清单 ==` 下每行 `- <编号>｜<引用编号列表，顿号分隔>`；`== diff 文本 ==` 下打印完整 git diff 文本（逐行 `safe_text`，保留原样）。没有任何内容的段落打 `（无）`；`diff 文本` 无变更时留空。除 diff 原文外，全部输出可被后续阶段按行稳定读取。

## What's left to the builder

- 按「逐处改动」顺序实施：先改 `numbering.json` 与 `numbering.py ordered_refs`，再改 `check_docs.py`（先加 `safe_text`、`doc_blocks`、`doc_entries`、括号剥离、`referenced` 区间、`field_values` 列表前缀，再按 B5～B20 接入检查与 `print_rules`），最后新增 `review_prep.py` 并复用 `check_docs.py` 的解析函数。不要改任何 `SKILL.md`、`references/`、`tests/`、`evals/` 或其它文件。
- 保持既有错误消息中测试和用户已认得的子串（「模型缺栏目：英文名」「规程缺栏目：英文名」「编号重复定义：…出现 N 处」「「执行器」栏写了 0 个」「「执行器」栏的取值不在给定的几个里：…」「…与编号技能派生的名字对不上——…」等）；新增输出统一 `[错误] 文件名：…` 或 `[错误] 文件名:行号：…`，文案用中文、带条目号，并全程经 `safe_text`。
- 验证命令与预期：
  - `python -B plugin/skills/test-case-design/scripts/check_docs.py evals/test-case-design/test-case-design` 仍退出 0、0 个错误、0 个提示（现有合格样本无新增误报；注意样本目录自带的 `numbering.json` 是存量拷贝，不因本次修改而改变）。
  - `python -B plugin/skills/test-case-design/scripts/check_docs.py --rules` 输出包含既有全部词表、六份文件名与执行器/改动文件取值，并包含新增 B 项说明。
  - 以小段样例（可放在 `.tmp/` 下、用完删除）验证 `review_prep.py` 三个子命令：`prefilter` 八个段落齐全、空段输出 `（无）`、退出 0、不改任何文件；`scan-legacy --keyword <词>` 命中输出 `文件:行号：词`、无命中输出 `未命中`、退出 0；`diff` 在临时 git 仓库的提交上输出四个段落与完整 diff 文本、无变更时各段 `（无）`、非 git 或坏修订退出 2。
  - 以样例验证 B 项触发：缺字段/列表前缀英文名/同号跨来源/括号位次/重复排/脚本批目录名/批次一致性/可追溯性无 TM/区间孤儿消误报/DEC 枚举与步数/子标题截断/非 BMP 与 `U+FE0F`/开头计数句/区间与顺序句式各至少一例报错或消提示，未命中窄句式的正常样例不报；`review_prep.py` 输出与 `check_docs.py` 输出都不含码点 > U+FFFF 或 `U+FE0F` 的字符。
- 交付时同步更新 `.scratch/test-design-review/requirements.md`「改动项与改动边界」与 `plan.md` 阶段 3「改哪些文件」，补上本设计新增的 `numbering.json` 与 `numbering-manager/scripts/numbering.py`（若按流程需要，向用户一并说明 `numbering-manager` 属于被改技能包）；阶段 4 再写规则文本与版本号。
- 已知范围外：现有 `tests/test-case-design/test_check_docs.py` 中与新硬检查冲突的旧夹具（如 `BATCH_MODEL` 替换进执行器为「脚本」的 TP 块后，B11 一致性会报错；以及旧测试把非法执行器仅当提示的断言）本次不改，留待测评阶段同步；不要为了让旧测试变绿而删掉 B11 的一致性检查。
