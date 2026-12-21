# 阶段 3 设计：通用编号管理技能 numbering-manager

依赖的全局设计：[architecture-design.md](../architecture-design.md)、[high-level-design.md](../high-level-design.md)。

## intent and the why

新建一门独立的技能 `plugin/skills/numbering-manager/`，把原先散在 `test-case-design` 三个脚本里的编号能力收拢成一套命令：发号（原 `issue_ids.py`）、文档内编号校验（原 `check_docs.py` 的编号部分）、落成对账与引用锚点（原 `check_landing.py`）、按模板派生名字（原 `issue_ids.py --case-dirs`）。这项技能只懂编号这套机制，不认识任何具体业务的编号系列：系列定义、文档集合、检查规则、落成侧规则都写在调用方传入的 JSON 配置里。

之所以抽出来，是因为 `test-case-design` 收缩为只出六份测评方案、落成与跑测归 `skill-upper` 之后，两边都要用同一套编号规则，而两个技能装在不同位置，不能相互 import；后续其他需要管理编号的技能也能直接调用。

## goals, non-goals, anti-goals

**判据 1（设计范围）**：这次设计的是 `numbering-manager` 模块的全部处理——五个子命令（`overview`、`issue`、`names`、`check`、`reconcile`）、JSON 配置的合并与校验、编号识别与检查、落成对账与引用锚点、派生名字。对应高层设计：本层不适用，没有场景与步骤编号可引；输入与输出是盘上的 Markdown 文档、配置文件和命令行输出，与架构设计里模块表给 `numbering-manager` 的职责一致，没有不一致要回高层设计改。

**目标**：

- 五个子命令各有明确的输入、输出与退出码，人读与 `--json` 两种输出。
- 配置由调用方传入，可多份按顺序合并；脚本不内置任何业务系列，不带默认配置。
- 纯标准库 Python 3，只读盘上文件（除标准输出外不写任何文件），Windows 与 POSIX 都能跑。

**非目标**：

- 不生成配置，不校验某一份具体配置的内容是否符合某个业务（如「六份测评方案应该有哪七类」）。
- 不读落地方案的成品落点表，不判断「产出里是否写着还没落成」——落成状态由 `skill-upper` 读出后经参数传入。
- 不检查文档栏目、禁用词、枚举这些契约（留 `test-case-design` 的 `check_docs.py`），不检查落地方案的结构（留 `skill-upper` 的落地方案自检）。
- 不改 `skill-up` CLI 的 Go 代码。

**反目标**：

- 脚本里出现 `TM-`、`TC-`、`TCOV-` 这类业务前缀或六份文档的文件名（写成测试夹具不算）。
- 配置缺失时静默跳过检查。
- 同一份规则在脚本里与配置里各写一套、两头可能不一致。

## constraints

**判据 2（上层约束的承接）**：

| 架构约束 | 本设计的做法 |
|:---|:---|
| 系统边界：模型与调用方通过命令行调用，读技能正文与脚本 | 技能入口 `SKILL.md` 写明五个子命令与调用示例；脚本对模型与人对同一种输出 |
| 模块划分与职责：按配置管理文档与成品里的编号；对外暴露 `SKILL.md`、五个子命令、JSON 配置格式 | 技能目录只放 `SKILL.md`、`references/`、`scripts/numbering.py`、`README.md`；不依赖别的技能目录，不 import 其它技能脚本 |
| 依赖方向：不依赖任何其它模块；被 `test-case-design`、`skill-upper`、开发期验证材料依赖 | 脚本不导入 `check_docs.py` 等任何外部模块；所有规则从配置与自身的判定函数来 |
| 编号配置不内置任何业务系列，不带默认配置；配置可多份合并，按前缀判重，落成侧按前缀引用不参与判重 | 配置 schema（见下）把「系列定义」与「全局规则」分开；合并逻辑只按前缀判重系列定义；没有内置配置 |
| 落成侧配置约定（成品写法、正向/反查系列名单、引用锚点、不可行覆盖项排除、部分落成判定、要读的文档名与栏目名） | 配置的 `landing` 块表达这些；正向/反查名单按前缀引用系列 |
| 只有成品落点表由 `skill-upper` 读；编号技能不内建落地方案格式，引用锚点按配置识别 | 锚点文档名由 `landing.anchors.document` 给出；锚点与引用的三种写法内置在脚本里（它们是编号技能的写法名，不是文档业务），文档名不内置 |
| 技能正式内容不出现也不指向 `README`；`plugin/` 下不放测试材料 | `SKILL.md`、`references/` 不写 `README` 字样；测试放仓库根 `tests/numbering-manager/` |
| 纯标准库 Python 3、只读、Windows 与 POSIX | 只用 `re`, `sys`, `json`, `pathlib`, `argparse`（或手写 argv 解析）等标准库；不写盘 |
| 技能之间不读对方内部实现，只通过约定的文件与命令行交接 | 输入是配置给出的文件路径与成品路径，输出是标准输出 |
| 引用 `shared-skills:language-idioms` 的语言判据 | 当前 `language-idioms` 只挂 Erlang（`references/erlang.md`），本次是 Python 与 Markdown，没有可引用的语言条目；按 Python 标准库的通行写法写 |

本设计不改动架构设计里的任何一条约束；不满足的已写明并停下，这里没有这种情况。

**判据 13（非功能约束的详细层应对）**：`nonfunctional-requirements.md` 写明本需求不涉及非功能约束，没有逐条可对应的约束，本层无应对项。

## approaches

配置格式的三种做法（已经与用户确认取第一种）：

- **A. 配置里写内置写法名（采用）**：JSON 里每个系列选 `headings`、`bold`、`table` 这类写法名，正则与判定在脚本里。配置短、可读，写错写法名在加载时能报出来；新增一种从未见过的写法要改脚本。
- B. 配置里写正则：最通用，不用改脚本；配置难写难查，正则写错只会静默漏检。
- C. 配置是 Python 文件：最灵活；配置变成可执行代码，与「配置是数据、脚本只读」冲突。

命令与脚本结构（已经与用户确认）：

- 一个脚本 `scripts/numbering.py`，五个子命令；`--config` 可重复、按顺序合并；失败用退出码区分四类。
- 不拆多文件：技能目录跟着插件安装、随技能目录搬动，一个脚本便于整包搬；测试用 `importlib` 加载这个文件。

## the parts of the how they decided, as they decided them

### 接口

**判据 3（公开接口清单）**：对外只有命令行接口，五个子命令。脚本不暴露 Python 库接口；测试直接改 `sys.argv` 调 `main()`。

| 子命令 | 作用 |
|:---|:---|
| `overview` | 总览：列出每个系列已用到几号、下一个可用几号，有悬空引用时加提示 |
| `issue` | 发号：从盘上已定义的条目推号，给指定前缀打出下一个可用的号（可要多个） |
| `names` | 按模板派生名字：给每条规程排出它的评测用例目录名 |
| `check` | 文档内编号校验：查非空、重复、连号、悬空、形制 |
| `reconcile` | 落成对账：文档与成品双向核对、引用锚点检查、部分落成与未落成的处理 |

每个子命令的调用形式：

```text
python scripts/numbering.py overview <根目录> [--config <文件>]... [--json]
python scripts/numbering.py issue <根目录> <前缀> [--count N] [--config <文件>]... [--json]
python scripts/numbering.py names <根目录> [规程号] [--config <文件>]... [--json]
python scripts/numbering.py check <根目录> [--config <文件>]... [--json]
python scripts/numbering.py reconcile <根目录> [成品路径 ...] [--landing-status landed|partial|not-yet] [--config <文件>]... [--json]
```

与 `architecture-design.md` 的对外暴露面一致（`SKILL.md` 与子命令 `overview`、`issue`、`names`、`check`、`reconcile`、JSON 配置格式），没有不一致。

**判据 4（输入输出契约）**：

| 输入 | 类型与格式 | 必填 | 缺省 |
|:---|:---|:---|:---|
| 根目录 | 存在的目录路径 | 是 | — |
| 前缀 | 字符串，含分隔符，如 `TC-`；可以不在已有系列里，按默认识别规则（标题、加粗标签、任何表首格）认定义处 | `issue` 必填；`names` 可省 | — |
| 规程号 | `<procedure_series><数字>`（配置的 `procedure_series` 是 `TP-` 时即 `TP-1`），只取该规程；格式不符算用法错误 | 否 | 全部规程 |
| `--config` | JSON 文件路径，可重复；至少一份 | 是（没有配置无法识别任何系列） | — |
| `--count` | 正整数 | 否 | 1 |
| 成品路径 | 文件或目录路径，可多个；目录递归，跳过以 `.` 开头的目录段 | `reconcile` 必填（`--landing-status not-yet` 时不需要） | — |
| `--landing-status` | `landed`、`partial`、`not-yet` 之一 | 否 | `landed` |
| `--json` | 开关 | 否 | 关闭，输出人读文本 |

每个子命令的输出形态（`--json` 关闭时输出人读文本；开启时 stdout 只有一份 JSON）：

- `overview`：每个系列一行「已用到 / 下一个可用」；有悬空引用时加提示。JSON：`{"root": 字符串, "series": [{"prefix": 字符串, "max_defined": 整数, "next": 整数, "hint": 字符串或 null}]}`。
- `issue`：每行一个号；有悬空引用时加提示。JSON：`{"prefix": 字符串, "numbers": [字符串], "hint": 字符串或 null}`。
- `names`：每条规程一行「`<规程号>：目录名、目录名`」。JSON：`{"procedures": [{"procedure": 字符串（完整规程号，如 `TP-1`）, "names": [字符串]}]}`。
- `check`：错误与提示列表，末行汇总。JSON：`{"ok": 布尔, "errors": [问题], "warnings": [问题]}`。
- `reconcile`：正向、反向、引用锚点三段结果与汇总。JSON：`{"ok": 布尔, "partial": 布尔, "forward": [问题], "backward": [问题], "anchors": [问题], "warnings": [问题]}`。

问题对象固定为 `{"series": 字符串或 null, "rule": 字符串, "message": 字符串, "where": 字符串或 null}`；`rule` 取值限于 `require_nonempty`、`duplicate`、`contiguous`、`dangling`、`format`（`check`）、`forward`、`backward`、`anchor`（`reconcile`）、`skipped`、`too_large`、`unreadable`（跳过文件的提示）。`reconcile` 跳过文件、跳过的产物目录文档都记在 `warnings` 里。

出错与未落成时（不论人读还是 `--json`）：提示一律写标准输出。`--json` 时退出码 2 输出 `{"ok": false, "errors": [字符串]}`，退出码 3 输出 `{"ok": false, "not_landed": true, "errors": [字符串]}`；有多个问题（如 `names` 多处校验不过、多个成品路径读不到）时全部列在 `errors` 里。人读时逐行打印中文提示。

退出码（判据 5 的错误表达与判据 11 的错误处理共用这一套）：

| 退出码 | 含义 | 触发情形 |
|:---|:---|:---|
| 0 | 正常 | 校验通过，或对账一致 |
| 1 | 校验不通过 / 对账不一致 | `check` 发现重复、悬空、连号、形制、缺号；`reconcile` 正向、反向或锚点有问题（`partial` 时正向缺失只算提示，不算错） |
| 2 | 用法或输入错误 | 参数不对、根目录不存在、配置缺失或不是合法 JSON、配置里有不认识的字段、合并后没有任何系列定义、系列重复定义、`landing` 重复、`derive` 配在多个系列上、`duplicate` 打开但 `define` 没有可数的来源（`headings` 为假且 `table_columns` 为空）、前缀漏结尾 `-`、规程号或位次超位宽、引的用例查不到、英文名为空、差引用的文档读不到、成品路径缺失或读不到、一份成品都没读到 |
| 3 | 尚未落成 | `reconcile` 的落成状态是 `not-yet`；不是错，调用方跳过 |

**判据 6（并发安全）**：五个子命令都能被多个调用方同时调用（是）；脚本只读盘上文件，不写文件，没有共享可变状态。

**判据 7（接口宽度）**：公开接口是 5 个命令行子命令与 1 份 JSON 配置格式，没有公开函数与公开类型；命令行位置参数最多 2 个（根目录、前缀），选项 4 个以内（`--config`、`--json`、`--count`、`--landing-status`），没有万能类型；配置字段见下，单个对象字段均不超过 15 个。

### 数据结构与状态

**判据 8（数据结构）**：配置是 JSON 文件，UTF-8，键名 `snake_case`。每份配置文件的顶层字段都可选，按**合并结果**校验；顶层字段：

| 字段 | 类型 | 必填 | 缺省或含义 |
|:---|:---|:---|:---|
| `documents` | 字符串数组 | 否 | 文档文件名，缺省空数组；读 `<根目录>/<文件名>`，缺哪份不算错 |
| `series` | 对象数组 | 否 | 系列定义，缺省空数组；同一 `prefix` 只能出现一次（跨所有配置文件） |
| `landing` | 对象 | 否 | 落成侧规则，见下表；所有配置文件里合计只能出现一次 |

合并后 `series` 为空时，任何子命令都返回退出码 2「配置里没有任何系列定义」；只写 `landing` 的那份配置文件本身合法。

系列定义对象：

| 字段 | 类型 | 必填 | 缺省或含义 |
|:---|:---|:---|:---|
| `prefix` | 字符串 | 是 | 系列名与幂等键，如 `TC-` |
| `number_format` | 字符串 | 否 | 缺省 `"plain"`：前缀 + 数字，不补零；别的值报配置错误 |
| `define` | 对象 | 否 | 定义处识别，缺省值见下 |
| `checks` | 对象 | 否 | 检查规则，缺省值见下 |
| `derive` | 对象 | 否 | 派生名字模板；配了就必须写全；全部配置里只能有一个系列配它 |

`define` 子字段与缺省：`headings`（布尔，缺省 `true`，标题里出现前缀算定义）、`bold`（布尔，缺省 `true`，加粗标签算定义）、`table_columns`（字符串数组，缺省 `[]`；空数组表示任何表的表首格算定义，非空表示表头含齐这些栏名的表才认）。

`checks` 子字段与缺省：`require_nonempty`（布尔，缺省 `true`，一个编号都没有时报错）、`duplicate`（布尔，缺省 `true`）、`contiguous`（布尔，缺省 `false`，要求从 1 连续；哪些系列允许空洞、哪些系列要求连续，由业务方在配置里给出——删条目腾出的空号不回收，只有配了 `true` 的系列才查缺号，本需求各系列的取值由阶段 4 的配置写）、`dangling_documents`（字符串数组，缺省 `[]`；在这些文档里出现该前缀就算引用，必须指得到定义处；空数组表示不查悬空）。加载校验：`duplicate` 为 `true` 时，`define.headings` 必须为 `true` 或 `table_columns` 非空，否则退出码 2。

`derive` 字段（配了则每项必填，缺一项退出码 2）：`template`（字符串，占位符 `{procedure}`、`{position}`、`{case}`、`{name}`，可带 `:02d` 这类格式说明）、`procedure_series`（前缀）、`order_field`（规程块里的栏目名，如「有序执行测试用例」）、`case_series`（前缀）、`name_field`（用例表的栏目名，如「英文名」）、`case_columns`（字符串数组，用例表的表头要含齐这些栏名）。

`landing` 对象：

| 字段 | 类型 | 必填 | 含义 |
|:---|:---|:---|:---|
| `forward_series` | 字符串数组 | 否 | 缺省 `[]`；正向检查的系列前缀名单（定义了要在成品里出现） |
| `backward_series` | 字符串数组 | 否 | 缺省 `[]`；反向检查的系列前缀名单（成品里出现要有定义处） |
| `infeasible` | 对象 | 否 | 不可行覆盖项排除；配了就必须写全：`document`（文档名）、`id_column`（对应表的编号列名）、`case_column`（对应表的用例列名）、`series`（被排除的编号前缀，如 `TCOV-`）、`case_series`（用例号前缀，如 `TC-`）、`marker`（标记词，如「不可行」） |
| `anchors` | 对象 | 否 | 引用锚点；配了就必须给 `document`（锚点文档名）。写法固定为 `### X.Y 标题`、`**N. 标题**`、`**第 N 条：标题**`，引用写法为 `X.Y 第 N 小节第 M 条`、`X.Y 第 N 小节`，不带节号的只在锚点文档自己里认 |
| `partial_marker` | 字符串 | 否 | 缺省「还没落成」；部分落成时正向缺失降成提示，提示里引用这句话 |

成品里编号的写法内置、不配置：前缀的分隔符在成品里写成连字符或下划线都认，数字不补零（`TC-30` 写成 `TC_30` 认，`TC_030` 不认）。

文档名的来源：`documents`、`checks.dangling_documents`、`landing.infeasible.document`、`landing.anchors.document` 列出的名字都从 `<根目录>/<名字>` 读。`documents` 里缺哪份不算错；其余文档名读不到 → 退出码 2，指出文件名；它们不必出现在 `documents` 里。「全部文档」指这些名字按首次出现去重后的集合。各子命令的读盘范围：`overview`、`issue`、`names` 只读 `documents`；`check` 读 `documents` 与 `dangling_documents`；`reconcile` 读全部文档与成品，成品扫描按文档名排除全部文档（同一文档只扫一次）。

序列化规则：配置只读不写；任何层级的未知字段（顶层、系列、`define`、`checks`、`derive`、`landing`、`infeasible`、`anchors`）与未知的 `number_format` 值都在加载时报退出码 2，提示里写出那个字段名。JSON 输出按 `ensure_ascii=False`、UTF-8 写标准输出。

**判据 9（状态与转换）**：无状态。每个子命令现读盘上文档与配置，算完输出就退出，不落盘任何中间结果，不另存台账。

### 处理逻辑与错误

**判据 10（算法与判断顺序）**：

**配置加载与合并**（每个子命令第一步）：

1. 读全部 `--config` 文件；文件不存在或不是合法 JSON → 退出码 2，指出文件路径。
2. 按顺序合并：`documents` 按首次出现去重并集；`series` 按 `prefix` 判重，第二份同前缀 → 退出码 2「系列重复定义：<prefix>」；两份都有 `landing` → 退出码 2；未知字段 → 退出码 2。
3. 没有配置 → 退出码 2，提示要给 `--config`。
4. 合并后校验：`series` 为空 → 退出码 2「配置里没有任何系列定义」；配了 `derive` 的系列多于一个 → 退出码 2；`duplicate` 打开而 `define` 没有可数来源 → 退出码 2；任何前缀引用（`derive.procedure_series`、`derive.case_series`、`landing.forward_series`、`landing.backward_series`、`landing.infeasible.series`、`landing.infeasible.case_series`）在合并后的 `series` 里没有定义 → 退出码 2，指出那个前缀。

**文档读取**：读配置里 `documents` 列出的文件，缺哪份跳过、不算错；一份都没有时，`overview`、`issue` 按空目录处理（从 1 起），`check`、`reconcile` 返回退出码 2「一份文档都没读到」。

**定义处识别**（`defined`）：定义处只在 `documents` 列出的文档里认（`dangling_documents`、`infeasible.document`、`anchors.document` 只用来扫引用、读对应表、读锚点，不在那里认定义处）。对每个系列，按 `define` 的开关在文档正文里找：标题行（`^#{1,6}` 行内含 `前缀+数字`）、加粗标签（`**…前缀数字…**`）、表首格（表头含齐 `table_columns` 的表里，首格恰为 `前缀+数字` 的行）；`table_columns` 为空时任何表的表首格都认。定义处集合用于发号、校验、对账。

**引用扫描**（`referenced`）：在指定文档里找 `前缀+\d+` 的所有出现，得到引用集合；悬空 = 引用集合 − 定义处集合。

**`overview`**：对每个系列，已用到 = 定义处编号的最大值（没有则 0），下一个可用 = 已用到 + 1；悬空引用里最大的号大于已用到的，给出提示「文档里出现过 X 但只有引用、没有定义处」。

**`issue`**：

1. 前缀结尾不是分隔符（通常 `-`）而盘上存在 `前缀-` 开头编号时 → 退出码 2，提示「是不是漏了结尾的 `-`？本次不发号」。
2. 起始 = 该前缀已定义的最大号 + 1（配置里有该系列按它的 `define` 认，没有按默认识别规则认）；连续打 `--count` 个号，一行一个。
3. 悬空引用提示同 `overview`。

**`check`**：对每个系列按 `checks` 依次查（顺序固定：非空 → 重复 → 连号 → 悬空 → 形制）：

1. `require_nonempty`：一个编号都没有 → 错误。
2. `duplicate`：按系列类型数定义处——`table_columns` 非空的只数各表 body 首格；`table_columns` 为空的只数标题（加粗标签不数，避免正文强调误报）。同一编号出现两处 → 错误「编号重复定义」。
3. `contiguous`：编号集合必须是 `1..n`；缺号、多出 → 错误「编号不是从 1 起连续」。
4. `dangling_documents`：在列出的文档里扫引用，引用没有定义处 → 错误「引用了没有定义处的 <前缀><号>」。
5. 形制：查定义处与 `dangling_documents` 里扫到的引用这两类编号（`前缀` 后紧接数字），数字以 `0` 开头且长度大于 1（补了零）→ 错误「编号补了零，应为 前缀+数字不补零」；`dangling_documents` 为空时只查定义处；正文里光出现前缀（如「`TC-` 前缀」这样的说明）不算编号，不查。

每类问题带系列、规则名、位置（文档名、行号或行首文字）。有错 → 退出码 1；只有提示 → 0。

**`names`**（按 `derive` 的系列找规程与用例）：

1. 规程块：配置里配了 `derive` 的系列，用其 `procedure_series` 的前缀在 `documents` 里找以该前缀数字起头的标题，切出每条规程块（标题到下一个标题）；标题没以前缀数字起头但含编号 → 退出码 2「标题没以编号起头」。
2. 规程号筛选：给了规程号只处理那一条，格式是 `<procedure_series><数字>`，格式不符或盘上没有 → 退出码 2；没给规程号而盘上一条规程都没有 → 退出码 2「一条规程都没有」。
3. 位次：规程块里的 `order_field`（加粗字段 `**有序执行测试用例**：…` 或两列表行 `| 有序执行测试用例 | … |`）的引用顺序，数出位次。
4. 名字：`case_series` 的用例表（表头含齐 `case_columns`）里的 `name_field` 栏值。
5. 模板替换：`template` 按 Python 格式化语法替换，`procedure`（规程号，整数）、`position`（位次，整数）、`case`（用例号，整数）、`name`（英文名）填进占位符；占位符带 `:0Nd` 这类位宽说明时，数值超过位宽即装不下。
6. 校验：规程号或位次超过模板占位符的位宽 → 退出码 2「位宽装不下」；引的用例查不到定义 → 退出码 2；英文名为空 → 退出码 2。
7. 任一处不对整批不输出（退出码 2，列出全部问题）；全部通过时每条规程一行输出。

**`reconcile`**：

1. `--landing-status not-yet` → 在配置加载与合并（含校验）通过后直接打印说明、退出码 3，不读文档与成品；这样还没有落地方案（锚点文档尚未存在）时也返回 3 而不是 2。
2. 先判成品路径：没给且状态是 `partial` 或 `landed` → 退出码 2，提示给成品路径；成品路径读不到 → 退出码 2，指出路径；一份成品都没读到 → 退出码 2。
3. 成品扫描：文件直接读；目录递归读所有文件，跳过任何一段以 `.` 开头的目录；跳过大于 8 MB 的文件并提示；非 UTF-8 或读失败跳过并提示；根目录里列出的文档与锚点文档不计入成品（跳过并提示跳了几份）。
4. 正向（`landing.forward_series`）：系列的定义集合减去不可行覆盖项（读 `infeasible.document` 里表头含 `id_column` 与 `case_column` 的表，`id_column` 列的值匹配 `infeasible.series` 前缀加数字、且 `case_column` 列含 `infeasible.marker` 且不含 `infeasible.case_series` 前缀加数字的行，其编号算不可行）；在成品里按内置写法（分隔符 `-` 或 `_`、数字不补零）找编号；缺的报错；`partial` 时报提示并写明 `partial_marker`，已经落成的那几处漏了才算错。
5. 反向（`landing.backward_series`）：成品里出现的编号减去定义集合，多出的报错「成品里出现了产出里没有定义处的编号」。
6. 引用锚点（配了 `anchors` 时）：解析锚点文档的 `### X.Y`、`**N. 标题**`、`**第 N 条：标题**`；在「全部文档」与成品里找引用，指不到的报错（同一个引用多处出现时按引用归并、写明处数）；不带节号的引用只在锚点文档自己里认。锚点文档读不到已在读盘时按退出码 2 处理。
7. 汇总：有错误 → 退出码 1；否则 0。

**判据 11（错误处理）**：

| 来源 | 怎么发现 | 怎么处理 |
|:---|:---|:---|
| 输入不合法：参数不对、根目录不存在、配置缺失或不是合法 JSON、未知字段、合并后没有系列定义、系列重复、`landing` 重复、`derive` 多处、`duplicate` 没有可数来源、前缀漏 `-`、规程号或位次超位宽、引的用例查不到、英文名为空、悬空引用的文档读不到、成品路径缺失或读不到（`reconcile` 给路径但一份没读到） | 参数解析、配置加载、文档读取、成品扫描时 | 退出码 2，打印一句中文提示指出文件、字段或位置；不写文件，没有半成品要清理 |
| 依赖失败 | 无外部依赖 | 不适用 |
| 超时 | 不访问网络、不调外部命令 | 不适用 |
| 内部不变量被破坏（如配置校验通过后仍取不到字段） | 断言风格检查 | 当作输入错误返回退出码 2，打印「配置不完整：<字段>」，不抛未处理的异常堆栈 |
| 校验不通过 / 对账不一致 | 检查过程 | 退出码 1，问题逐条列出（系列、规则、位置） |
| 尚未落成 | `--landing-status not-yet` | 退出码 3，打印说明，不算错 |

出错后状态：脚本不写盘，没有需要清理或回滚的东西；退出即结束。

### 抽象

**判据 12（模块内部抽象）**：脚本内部只有一组按职责分开的函数：命令行解析、配置加载与合并、文档读取与表格解析、定义处识别、引用扫描、各子命令处理、输出格式化。它们都在脚本内被 `main` 与子命令函数调用，使用者名单与数量：

| 内部函数组 | 使用者 | 数量 | 处置 |
|:---|:---|:---|:---|
| 配置加载与合并 | `overview`、`issue`、`names`、`check`、`reconcile` | 5 | 保留 |
| 表格解析与定义处识别 | `overview`、`issue`、`check`、`reconcile`、`names` | 5 | 保留 |
| 引用扫描 | `overview`、`issue`、`check`、`reconcile` | 4 | 保留 |
| 输出格式化（人读与 JSON） | 五个子命令 | 5 | 保留 |

配置项的使用方：`documents`、`series`、`landing` 的每个字段都被本需求的 `test-case-design` 与 `skill-upper` 两份配置用到（没有当前使用方的字段不留；成品写法内置一种，不配开关）。不设预留扩展点。

**判据 14（只写意图，模式写代价）**：本文不把任何模式名或设计手法名当要求提；配置里「内置写法名」是具体做法（见 approaches），给的是写法名本身与它的代价。

**判据 15（层级分界）**：本文不写完整业务流程、通信协议、数据库结构；不写函数体与测试代码；不补需求；不引用 `language-idioms` 的条目（没有适用条目，已写明）。

## what's left to the builder

- 按本设计写 `SKILL.md`、`references/`（配置字段说明、五个子命令的用法与示例）、`scripts/numbering.py`、`README.md`。
- `SKILL.md` 的 description 与触发语按 `shared-skills:skill-judge` 的创建用法写，写明做什么、何时用、反向边界（不用于非编号的文档检查）。
- 技能目录里不出现本机绝对路径；本地链接都要有效。
- 测试放 `tests/numbering-manager/`：五个子命令、`--json`、四个退出码、配置合并与判重、项目前缀默认识别，各有可重复用例。
- 两份业务配置（`test-case-design/numbering.json` 与 `skill-upper/numbering.json`）的内容与迁移由阶段 4 写；本阶段只保证命令能按本设计读它们。
