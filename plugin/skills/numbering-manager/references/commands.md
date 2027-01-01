# 命令说明

脚本是 `scripts/numbering.py`，只有命令行接口。`--config <文件>` 必给，可重复；配置字段见 [config.md](config.md)。示例里的 `scripts/numbering.py` 指本技能目录下的脚本；根目录、`--config` 与成品路径都按调用时的当前目录解析，建议写绝对路径，或先进入业务目录再用脚本的完整路径调用。

## 输入

| 输入 | 类型与格式 | 必填 | 缺省 |
|:---|:---|:---|:---|
| 根目录 | 存在的目录路径 | 是 | — |
| 前缀 | 字符串，含分隔符（如 `XX-`）；配置 `strict_series` 为 `false` 且不在已有系列里时按默认 Markdown 识别规则（标题、加粗标签、任何表首格）认定义处；`strict_series` 为 `true` 时未声明前缀报退 2 | `issue` 必填 | — |
| 规程号 | `<procedure_series><数字>`（如 `AA-1`），只取该规程；格式不符算用法错误 | 否 | 全部规程 |
| `--count` | 正整数 | 否 | 1 |
| 成品路径 | 文件或目录路径，可多个；目录递归，跳过以 `.` 开头的目录段 | `reconcile` 必填（`--landing-status not-yet` 时不需要） | — |
| `--landing-status` | `landed`、`partial`、`not-yet` 之一 | 否 | `landed` |
| `--json` | 开关 | 否 | 关闭，输出人读文本 |
| `--with-locations` | 开关，**只允许 `check` 用**，其它子命令给了退 2 | 否 | 关闭 |

## 五个子命令

```text
python scripts/numbering.py overview <根目录> --config <文件>... [--json]
python scripts/numbering.py issue <根目录> <前缀> [--count N] --config <文件>... [--json]
python scripts/numbering.py names <根目录> [规程号] --config <文件>... [--json]
python scripts/numbering.py check <根目录> --config <文件>... [--json] [--with-locations]
python scripts/numbering.py reconcile <根目录> [成品路径 ...] [--landing-status landed|partial|not-yet] --config <文件>... [--json]
```

### overview

列出每个系列已用到几号（定义处编号的最大值 `max_defined`，没有则 0）、下一个可用几号（`next`），有悬空引用时加提示。未配 `watermark` 的系列 `next = max_defined + 1`；配了 `watermark` 的系列 `next = max(定义处最大号, watermark 各来源最大号, 0) + 1`（水位高于 `max_defined` 时提示里会说明）。

人读表格为 `| 前缀 | 已用到 | 下一个可用 |`（`已用到` 列是带前缀的定义处最大号，没有时写 `无`）。

JSON 形状：`{"root": 字符串, "series": [{"prefix": 字符串, "max_defined": 整数, "next": 整数, "hint": 字符串或 null}]}`。

退出码：0；输入错误 2。

### issue

按定义处与系列 `watermark`（未配 `watermark` 时只按定义处）算出水位，按 `--count` 连续打出从水位 + 1 起的号，一行一个（若有悬空引用提示，提示另起段落在最后，以「提示：」起头，不是编号）。配置里有这个前缀按它的 `define` 与 `watermark` 算；没有时若 `strict_series` 为 `true` 返回退出码 2（提示可用前缀，漏写结尾 `-` 时另提示是不是漏了 `-`），否则按默认 Markdown 识别规则发号（此时若前缀漏了结尾 `-` 且盘上用的是带 `-` 的写法同样返回退出码 2）。只读不写、不占号；`--config` 指向的文档有缺份时跳过缺份文件照常发号。悬空引用提示同 `overview`。

JSON 形状：`{"prefix": 字符串, "numbers": [字符串], "hint": 字符串或 null}`。

退出码：0；输入错误 2。

### names

`derive` 带 `json` 对象时走 **JSON 模式**，不带 `json` 时走 **Markdown 模式**。两者都不写任何文件（没有 `--out` 参数，传了报「不认识的选项」退 2；要落盘由调用方把 stdout 重定向到目标文件），出错时整批不输出结果。

#### JSON 模式（`derive.json`）

1. 读 `derive.json.case_document`（取 `case_array` 数组）与 `procedure_document`（取 `procedure_array` 数组）；文件不存在、不是合法 JSON 或对应字段不是数组返回退出码 2。
2. 用例校验：`id` 须全串匹配 `<case_series>[1-9]\d*` 且不重复，`name_field` 键须为非空字符串；不合则退 2。
3. 规程校验：每项须为对象，`id` 须全串匹配 `<procedure_series>[1-9]\d*` 且不重复，`order_field` 键须为字符串数组且每个元素指向已定义用例；配了 `skip` 时其 `field` 的值须为字符串。收集全部问题一次列出，退 2。字段的业务枚举取值是否合法不归 `names` 管，由业务方自己的字段检查负责。
4. 位置参数给了 `规程号` 时只保留该条规程：`规程号` 不合 `<procedure_series>[1-9]\d*` 报「规程号格式不对」退 2，盘上没有该号报「盘上没有 … 这条规程」退 2（盘上本身有校验错误时先报校验错误）。
5. 位次按该规程 `order_field` 数组的元素顺序从 1 数起；目录名按 `template` 替换 `{procedure}`、`{position}`、`{case}`、`{name}`，`auto_width` 为 `true` 时给未带格式说明的 `{procedure}`、`{position}` 自动补 `0Wd`（`W` 算法见 `config.md`）；位宽装不下时报错退 2。规程 `skip.field` 值落在 `skip.values` 里时该规程 `dir_name` 为 `[]`。

人读输出：每条保留的规程一行 `<tp_ref>：<目录名1>、<目录名2>`（`dir_name` 为空时冒号后为空）。

JSON 形状：数组，每条保留的规程一项，键顺序为 `tp_ref`、（配了 `value_field` 时）`value_field` 指定的键、`dir_name`：

```json
[{"tp_ref": "TP-1", "executor": "控制器", "dir_name": ["tp01-01-TC-1-login_ok"]}]
```

退出码：0；输入错误 2。

#### Markdown 模式（无 `derive.json`）

1. 用 `procedure_series` 前缀在 `documents` 里找以「前缀 + 数字」起头的标题，切出每条规程块（标题到下一个标题）；标题没以编号起头但含编号返回退出码 2「标题没以编号起头」。
2. 规程号只取指定那一条；格式不符或盘上没有返回退出码 2；没给规程号而盘上一条规程都没有返回退出码 2「一条规程都没有」。
3. 位次按规程块里 `order_field` 栏的引用顺序数：加粗字段 `**<字段>**：…` 与两列表行 `| <字段> | … |` 两种写法都认。数之前先把栏里成对的圆括号说明（全角 `（…）` 或半角 `(…)`，从内层往外逐层剥；全角与半角混配等不配对括号、跨行括号不剥、原样保留）连同括号内文字一起去掉，括号里提到的 `case_series` 编号不计入位次；去掉括号说明后栏里没有 `case_series` 编号时（含编号只写在括号说明里的情况），同样按「栏里没有编号」处理。规程块里没有这一栏，或栏里没有 `case_series` 编号时返回退出码 2。
4. 名字取用例表（表头含齐 `case_columns`）里 `name_field` 栏的值。
5. 按 `template` 替换 `{procedure}`、`{position}`、`{case}`、`{name}`；规程号、位次或用例号超出格式说明的位宽时返回退出码 2「位宽装不下」；引的用例查不到定义或英文名为空也返回退出码 2。

人读输出与 JSON 形状同前（Markdown 模式 JSON 为 `{"procedures": [{"procedure": 字符串, "names": [字符串]}]}`）。

退出码：0；输入错误 2。

示例：

```text
$ python scripts/numbering.py names 根目录 --config numbering.json
AA-1：aa01-01-BB-6-first_case、aa01-02-BB-1-second_case
```

### check

对每个系列按固定顺序查（非空 → 重复 → 连号 → 悬空 → 形制）：

1. `require_nonempty`：一个编号都没有 → 错误。
2. `duplicate`：按系列定义处来源计数——`define.json.locations` 非空时数 JSON 条目（按编号数字值合并，故 `TC-1` 与 `TC-01` 同算 `1`）；否则 `table_columns` 非空只数表首格，为空只数标题（加粗标签不数）。同一编号出现两处 → 错误。
3. `contiguous`：定义处编号数字集合须覆盖 `1..max` 无缺号且不含 `<1` 的号（空集合跳过；重复与补零分别归 `duplicate` 与 `format`）→ 有缺号或小于 1 的号时报「编号不是从 1 起连续（缺号：…／多出：…）」。
4. `dangling_documents`：在列出的文档里扫引用（`.json` 文件扫全部字符串值、不扫键名，非 `.json` 文件扫文本行；带前缀词边界，`expand_ranges` 为 `true` 时展开区间），引用没有定义处 → 错误。JSON 文档里每条问题按字段位置给出；非 JSON 文档按文件位置归并给出。
5. `format`（形制）：`define.json.locations` 非空时，字符串类型的条目编号字段须全串匹配 `^<前缀>[1-9]\d*$`（`TC-0`、`TC-01`、`TC-abc` 报错；非字符串 `id` 跳过）；同时对非 JSON 条目来源的定义处与引用查补零 → 错误「编号补了零」。正文里只出现前缀、后面没有数字的不算编号；超过 `int` 位数上限的超长数字不崩溃、跳过数字转换。

`documents` 一份都读不到，或 `dangling_documents` 里的文档有任一读不到，返回退出码 2。有错误返回 1，通过返回 0。

人读输出每行一个问题，末行汇总，例如：

```text
[YY-] contiguous：编号不是从 1 起连续（缺号：YY-2）
校验不通过：1 个错误，0 个提示
```

JSON 形状：`{"ok": 布尔, "errors": [问题], "warnings": [问题]}`。默认每个问题固定四个键；加 `--with-locations` 时每个问题额外带 `file`（字符串，来源文件名）、`entry_id`（字符串，所属条目 id，无则空串）、`field`（字符串，字段路径如 `cases[0].input` 或位置说明）三个键，供调用方映射到自己的规则编号与报告结构。

### reconcile

1. `--landing-status not-yet`：配置加载与合并（含校验）通过后直接返回退出码 3，不读文档与成品。
2. 没给成品路径，或给的路径不存在，或一份成品都没读到 → 退出码 2。
3. 成品扫描：文件直接读；目录递归，跳过以 `.` 开头的目录段；大于 8 MB 的文件跳过并记 `too_large`；非 UTF-8 或读失败跳过并记 `unreadable`；全部文档与锚点文档不计入成品，跳过记 `skipped`（都记在 `warnings` 里）。
4. 正向（`forward_series`）：定义集合减不可行覆盖项，在成品里按内置写法找编号；缺的进 `forward`；`--landing-status partial` 时缺的进 `warnings` 并写明 `partial_marker`。
5. 反向（`backward_series`）：成品里出现的编号减去定义集合，多出的进 `backward`。
6. 引用锚点（配了 `anchors` 时）：解析锚点文档的 `### X.Y`、`**N. 标题**`、`**第 N 条：标题**`；在全部文档与成品里找 `X.Y 第 N 小节第 M 条`、`X.Y 第 N 小节` 引用，指不到的进 `anchors`（同一引用多处出现时归并、写明处数）；不带节号的只在锚点文档自己里认。
7. 有错误返回退出码 1，否则 0。

JSON 形状：`{"ok": 布尔, "partial": 布尔, "forward": [问题], "backward": [问题], "anchors": [问题], "warnings": [问题]}`。

## 问题对象

校验与对账的问题对象默认固定为四个键：

```json
{"series": "字符串或 null", "rule": "字符串", "message": "字符串", "where": "字符串或 null"}
```

`check` 加 `--with-locations` 时，上面 `errors` 与 `warnings` 里的每个对象额外多 `file`、`entry_id`、`field` 三个字符串键（共七键）；`reconcile` 不接受 `--with-locations`。

`rule` 取值：`require_nonempty`、`duplicate`、`contiguous`、`dangling`、`format`（`check`）；`forward`、`backward`、`anchor`（`reconcile`）；`skipped`、`too_large`、`unreadable`（跳过文件的提示，在 `warnings` 里）。

## 退出码

| 退出码 | 含义 | 触发情形 |
|:---|:---|:---|
| 0 | 正常 | 校验通过，或对账一致 |
| 1 | 校验不通过 / 对账不一致 | `check` 发现非空、重复、悬空、连号、形制问题；`reconcile` 正向、反向或锚点有问题（`partial` 时正向缺失只算提示，不算错） |
| 2 | 用法或输入错误 | 参数不对（含 `issue` 空前缀、`--count` 不是正整数、`--landing-status` 取值不对、`--with-locations` 用在非 `check` 上、`names` 传 `--out` 等不认识的选项）、根目录不存在、配置缺失或不是合法 JSON、配置里有不认识的字段或字段类型不对（含字符串字段为空串、显式 `null`）、配置文件或文档不是 UTF-8、合并后没有任何系列定义、系列重复定义、`landing` 重复、`derive` 配在多个系列上、`duplicate` 打开但 `define` 没有可数的来源、`strict_series` 下前缀未声明、前缀漏结尾分隔符、配置里没有配 `derive` 的系列、规程标题含编号但不是以编号起头、规程块里没有 `order_field` 栏或栏里没有用例编号、盘上没有指定的规程、一条规程都没有、规程号或位次或用例号超位宽、引的用例查不到、英文名为空、`names` JSON 模式文件缺失或字段不合法、`dangling_documents` 列出的文档读不到、成品路径缺失或读不到、一份成品都没读到 |
| 3 | 尚未落成 | `reconcile` 的落成状态是 `not-yet`；不是错，调用方跳过 |

## 错误输出

提示一律写标准输出。人读时逐行打印中文提示；加 `--json` 时：

- 退出码 2：`{"ok": false, "errors": ["字符串", ...]}`。
- 退出码 3：`{"ok": false, "not_landed": true, "errors": ["字符串", ...]}`。

有多个问题（如 `names` 多处校验不过、多个成品路径读不到）时全部列在 `errors` 里。退出码 0 或 1 时 stdout 只有一份对应子命令的 JSON；退出码 1 的 `--json` 输出的仍带 `ok: false` 与各问题列表。

所有子命令的标准输出（含人读文本与 JSON 字符串值）都会把码点大于 U+FFFF 或等于 U+FE0F 的字符替换成 `<U+XXXX>`（四位十六进制大写，如 `<U+1F600>`），避免 UTF-16 环境按码元处理时劈开代理对；`check_docs` 之类的调用方若自己做 JSON 解析，解析出的字符串里对应位置也是这个记号文本。
