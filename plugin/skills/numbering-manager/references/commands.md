# 命令说明

脚本是 `scripts/numbering.py`，只有命令行接口。`--config <文件>` 必给，可重复；配置字段见 [config.md](config.md)。示例里的 `scripts/numbering.py` 指本技能目录下的脚本；根目录、`--config` 与成品路径都按调用时的当前目录解析，建议写绝对路径，或先进入业务目录再用脚本的完整路径调用。

## 输入

| 输入 | 类型与格式 | 必填 | 缺省 |
|:---|:---|:---|:---|
| 根目录 | 存在的目录路径 | 是 | — |
| 前缀 | 字符串，含分隔符（如 `XX-`）；不在已有系列里时按默认识别规则（标题、加粗标签、任何表首格）认定义处 | `issue` 必填 | — |
| 规程号 | `<procedure_series><数字>`（如 `AA-1`），只取该规程；格式不符算用法错误 | 否 | 全部规程 |
| `--count` | 正整数 | 否 | 1 |
| 成品路径 | 文件或目录路径，可多个；目录递归，跳过以 `.` 开头的目录段 | `reconcile` 必填（`--landing-status not-yet` 时不需要） | — |
| `--landing-status` | `landed`、`partial`、`not-yet` 之一 | 否 | `landed` |
| `--json` | 开关 | 否 | 关闭，输出人读文本 |

## 五个子命令

```text
python scripts/numbering.py overview <根目录> --config <文件>... [--json]
python scripts/numbering.py issue <根目录> <前缀> [--count N] --config <文件>... [--json]
python scripts/numbering.py names <根目录> [规程号] --config <文件>... [--json]
python scripts/numbering.py check <根目录> --config <文件>... [--json]
python scripts/numbering.py reconcile <根目录> [成品路径 ...] [--landing-status landed|partial|not-yet] --config <文件>... [--json]
```

### overview

列出每个系列已用到几号（定义处编号的最大值，没有则 0）、下一个可用几号（已用到 + 1），有悬空引用时加提示。

JSON 形状：`{"root": 字符串, "series": [{"prefix": 字符串, "max_defined": 整数, "next": 整数, "hint": 字符串或 null}]}`。

退出码：0；输入错误 2。

### issue

从盘上已定义的条目推号，按 `--count` 连续打出从最大号 + 1 起的号，一行一个。配置里有这个前缀按它的 `define` 认定义处，没有按默认识别规则认。前缀看起来漏了结尾的分隔符（盘上用的是带 `-` 的写法）时返回退出码 2，本次不发号。悬空引用提示同 `overview`。

JSON 形状：`{"prefix": 字符串, "numbers": [字符串], "hint": 字符串或 null}`。

退出码：0；输入错误 2。

### names

按配置里 `derive` 的系列找规程与用例：

1. 用 `procedure_series` 前缀在 `documents` 里找以「前缀 + 数字」起头的标题，切出每条规程块（标题到下一个标题）；标题没以编号起头但含编号返回退出码 2「标题没以编号起头」。
2. 规程号只取指定那一条；格式不符或盘上没有返回退出码 2；没给规程号而盘上一条规程都没有返回退出码 2「一条规程都没有」。
3. 位次按规程块里 `order_field` 栏的引用顺序数：加粗字段 `**<字段>**：…` 与两列表行 `| <字段> | … |` 两种写法都认。数之前先把栏里成对的圆括号说明（全角 `（…）` 或半角 `(…)`，从内层往外逐层剥；全角与半角混配等不配对括号、跨行括号不剥、原样保留）连同括号内文字一起去掉，括号里提到的 `case_series` 编号不计入位次；去掉括号说明后栏里没有 `case_series` 编号时（含编号只写在括号说明里的情况），同样按「栏里没有编号」处理。规程块里没有这一栏，或栏里没有 `case_series` 编号时返回退出码 2。
4. 名字取用例表（表头含齐 `case_columns`）里 `name_field` 栏的值。
5. 按 `template` 替换 `{procedure}`、`{position}`、`{case}`、`{name}`；规程号、位次或用例号超出格式说明的位宽时返回退出码 2「位宽装不下」；引的用例查不到定义或英文名为空也返回退出码 2。

任一处不对整批不输出，列出全部问题；全部通过时每条规程一行「`<规程号>：目录名、目录名`」。

JSON 形状：`{"procedures": [{"procedure": 字符串, "names": [字符串]}]}`。

退出码：0；输入错误 2。

示例：

```text
$ python scripts/numbering.py names 根目录 --config numbering.json
AA-1：aa01-01-BB-6-first_case、aa01-02-BB-1-second_case
```

### check

对每个系列按固定顺序查（非空 → 重复 → 连号 → 悬空 → 形制）：

1. `require_nonempty`：一个编号都没有 → 错误。
2. `duplicate`：按系列类型数定义处——`table_columns` 非空只数表首格，为空只数标题（加粗标签不数）。同一编号出现两处 → 错误「编号重复定义」。
3. `contiguous`：编号集合须为 `1..n`；缺号、多出 → 错误「编号不是从 1 起连续」。
4. `dangling_documents`：在列出的文档里扫引用，引用没有定义处 → 错误「引用了没有定义处的 <前缀><号>」。
5. 形制：定义处与 `dangling_documents` 里扫到的引用里，数字以 `0` 开头且长度大于 1（补了零）→ 错误「编号补了零」；正文里只出现前缀、后面没有数字的不算编号。

`documents` 一份都读不到，或 `dangling_documents` 里的文档读不到，返回退出码 2。有错误返回 1，通过返回 0。

人读输出每行一个问题，末行汇总，例如：

```text
[YY-] contiguous：编号不是从 1 起连续（缺号：YY-2）
校验不通过：1 个错误，0 个提示
```

JSON 形状：`{"ok": 布尔, "errors": [问题], "warnings": [问题]}`。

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

校验与对账的问题对象固定为：

```json
{"series": "字符串或 null", "rule": "字符串", "message": "字符串", "where": "字符串或 null"}
```

`rule` 取值：`require_nonempty`、`duplicate`、`contiguous`、`dangling`、`format`（`check`）；`forward`、`backward`、`anchor`（`reconcile`）；`skipped`、`too_large`、`unreadable`（跳过文件的提示，在 `warnings` 里）。

## 退出码

| 退出码 | 含义 | 触发情形 |
|:---|:---|:---|
| 0 | 正常 | 校验通过，或对账一致 |
| 1 | 校验不通过 / 对账不一致 | `check` 发现重复、悬空、连号、形制、缺号；`reconcile` 正向、反向或锚点有问题（`partial` 时正向缺失只算提示，不算错） |
| 2 | 用法或输入错误 | 参数不对（含 `issue` 空前缀、`--count` 不是正整数、`--landing-status` 取值不对）、根目录不存在、配置缺失或不是合法 JSON、配置里有不认识的字段或字段类型不对（含字符串字段为空串、显式 `null`）、配置文件或文档不是 UTF-8、合并后没有任何系列定义、系列重复定义、`landing` 重复、`derive` 配在多个系列上、`duplicate` 打开但 `define` 没有可数的来源、前缀漏结尾分隔符、配置里没有配 `derive` 的系列、规程标题含编号但不是以编号起头、规程块里没有 `order_field` 栏或栏里没有用例编号、盘上没有指定的规程、一条规程都没有、规程号或位次或用例号超位宽、引的用例查不到、英文名为空、引用的文档读不到、成品路径缺失或读不到、一份成品都没读到 |
| 3 | 尚未落成 | `reconcile` 的落成状态是 `not-yet`；不是错，调用方跳过 |

## 错误输出

提示一律写标准输出。人读时逐行打印中文提示；加 `--json` 时：

- 退出码 2：`{"ok": false, "errors": ["字符串", ...]}`。
- 退出码 3：`{"ok": false, "not_landed": true, "errors": ["字符串", ...]}`。

有多个问题（如 `names` 多处校验不过、多个成品路径读不到）时全部列在 `errors` 里。退出码 0 或 1 时 stdout 只有一份对应子命令的 JSON；退出码 1 的 `--json` 输出的仍带 `ok: false` 与各问题列表。
