# 配置说明

配置是一份或多份 JSON 文件（UTF-8，键名 `snake_case`），由业务方提供。本技能不内置任何编号系列，也不带默认配置。每份配置的顶层字段都可选，按合并结果校验。

## 顶层字段

| 字段 | 类型 | 必填 | 缺省或含义 |
|:---|:---|:---|:---|
| `documents` | 字符串数组 | 否 | 文档文件名，缺省空数组；读 `<根目录>/<文件名>`，缺哪份不算错 |
| `series` | 对象数组 | 否 | 系列定义，缺省空数组；同一 `prefix` 在所有配置合起来只能出现一次 |
| `landing` | 对象 | 否 | 落成侧规则，见下；所有配置里合计只能出现一次 |

合并后 `series` 为空时，任何子命令都返回退出码 2「配置里没有任何系列定义」；只写 `landing` 的那份配置文件本身合法。

## 系列定义（`series` 的每一项）

| 字段 | 类型 | 必填 | 缺省或含义 |
|:---|:---|:---|:---|
| `prefix` | 字符串 | 是 | 系列名与幂等键，如 `XX-` |
| `number_format` | 字符串 | 否 | 缺省 `"plain"`：前缀 + 数字，不补零；别的值报配置错误 |
| `define` | 对象 | 否 | 定义处识别，缺省值见下 |
| `checks` | 对象 | 否 | 检查规则，缺省值见下 |
| `derive` | 对象 | 否 | 派生名字模板；配了就必须写全；所有配置里只能有一个系列配它 |

### `define`

| 字段 | 类型 | 缺省 | 含义 |
|:---|:---|:---|:---|
| `headings` | 布尔 | `true` | 标题行（`#` 到 `######`）里出现「前缀 + 数字」算定义处 |
| `bold` | 布尔 | `true` | 加粗标签（`**…前缀数字…**`）算定义处 |
| `table_columns` | 字符串数组 | `[]` | 非空：表头含齐这些栏名的表才算数，表首格恰为「前缀 + 数字」的行算定义处；空：任何表的表首格都算 |

定义处只在 `documents` 列出的文档里认。

### `checks`

| 字段 | 类型 | 缺省 | 含义 |
|:---|:---|:---|:---|
| `require_nonempty` | 布尔 | `true` | 一个编号都没有时报错 |
| `duplicate` | 布尔 | `true` | 重复定义报错。`table_columns` 非空的系列只数表首格，为空的只数标题（加粗标签不数） |
| `contiguous` | 布尔 | `false` | 编号须从 1 起连续。哪些系列允许空洞、哪些要求连续，由业务方在这里给 |
| `dangling_documents` | 字符串数组 | `[]` | 在这些文档里出现该前缀的编号也算引用，必须指得到定义处；空数组表示不查悬空 |

加载校验：`duplicate` 为 `true` 时，`define.headings` 必须为 `true` 或 `define.table_columns` 非空，否则退出码 2。

### `derive`

配了则每项必填，缺一项退出码 2：

| 字段 | 类型 | 含义 |
|:---|:---|:---|
| `template` | 字符串 | 目录名模板，占位符 `{procedure}`、`{position}`、`{case}`、`{name}`，可带 `:02d` 这类格式说明；其他占位符或非法格式说明在加载时报错 |
| `procedure_series` | 字符串 | 规程号的系列前缀，如 `AA-` |
| `order_field` | 字符串 | 规程块里数位次的栏目名，如「有序执行测试用例」 |
| `case_series` | 字符串 | 用例号的系列前缀，如 `BB-` |
| `name_field` | 字符串 | 用例表里取名字的栏名 |
| `case_columns` | 字符串数组 | 用例表的表头要含齐这些栏名 |

占位符的取值：`procedure` 是规程号（整数），`position` 是位次（整数，从 1 起），`case` 是用例号（整数，不带前缀），`name` 是用例表 `name_field` 栏的英文名。前缀要写在模板里就写成字面文本，例如 `aa{procedure:02d}-{position:02d}-BB-{case}-{name}`。数值占位符带位宽说明的格式说明（如 `:02d`、`:>2d`）时，数值超过位宽报「位宽装不下」，退出码 2。

## `landing` 对象

| 字段 | 类型 | 必填 | 缺省或含义 |
|:---|:---|:---|:---|
| `forward_series` | 字符串数组 | 否 | 缺省 `[]`；正向检查的系列前缀名单（定义了要在成品里出现） |
| `backward_series` | 字符串数组 | 否 | 缺省 `[]`；反向检查的系列前缀名单（成品里出现要有定义处） |
| `infeasible` | 对象 | 否 | 不可行覆盖项排除；配了就必须写全，见下 |
| `anchors` | 对象 | 否 | 引用锚点；配了就必须给 `document`（锚点文档名） |
| `partial_marker` | 字符串 | 否 | 缺省「还没落成」；部分落成时正向缺失降成提示，提示里引用这句话 |

`infeasible` 的字段（六项齐全）：`document`（文档名）、`id_column`（对应表的编号列名）、`case_column`（对应表的用例列名）、`series`（被排除的编号前缀，如 `CC-`）、`case_series`（用例号前缀，如 `BB-`）、`marker`（标记词，如「不可行」）。判定：表头含齐 `id_column` 与 `case_column` 的表里，`id_column` 列的值恰为 `series` 前缀加数字、且 `case_column` 列含 `marker` 而不含 `case_series` 前缀加数字的行，其编号算不可行，正向检查不查它（反向检查照旧）。

引用锚点的写法固定，不配置：锚点文档用 `### 1.2 标题` 写小节、`**4. 标题**` 写小节里的小节、`**第 3 条：标题**` 写条；引用写成 `1.2 第 4 小节第 3 条` 或 `1.2 第 4 小节`。不带节号的「第 4 小节」（「第 4 小节第 3 条」）只在锚点文档自己里认。

## 文档名与读盘范围

`documents`、`checks.dangling_documents`、`landing.infeasible.document`、`landing.anchors.document` 列出的名字都从 `<根目录>/<名字>` 读：

- `documents` 里缺哪份不算错；其余文档名读不到返回退出码 2，指出文件名；它们不必出现在 `documents` 里。文档不是 UTF-8 或读不了也返回退出码 2。
- 定义处只在 `documents` 列出的文档里认。
- 各子命令的读盘范围：`overview`、`issue`、`names` 只读 `documents`；`check` 读 `documents` 与 `dangling_documents`；`reconcile` 读全部文档与成品。`check`、`reconcile` 在 `documents` 一份都读不到时返回退出码 2。

## 成品里编号的写法（内置）

成品（落下来的代码、配置等）里，前缀的分隔符写成连字符或下划线都认，数字不补零：`XX-30` 写成 `XX_30` 认，`XX_030` 不认。数字后面不接数字，`XX-1` 不会在 `XX-15` 里命中。

## 合并规则

- `documents`：按首次出现去重并集。
- `series`：按 `prefix` 判重，第二份同前缀返回退出码 2「系列重复定义：<prefix>」。
- `landing`：两份都有返回退出码 2。
- 任何层级的未知字段与未知的 `number_format` 值返回退出码 2，提示里写出那个字段名。

## 加载校验（退出码 2）

- 没有 `--config`；配置文件读不到、不是合法 JSON 或不是 UTF-8。
- 未知字段（顶层、系列、`define`、`checks`、`derive`、`landing`、`infeasible`、`anchors` 任一层级）；字段类型不对（布尔字段不是布尔、字符串字段不是非空字符串、数组字段不是字符串数组；显式写 `null` 也按类型不对处理，不当作缺省）。
- 合并后 `series` 为空；系列重复定义；`landing` 出现两次；`derive` 配在多个系列上。
- `duplicate` 打开但 `define` 没有可数的来源（`headings` 为假且 `table_columns` 为空）。
- 前缀引用（`derive.procedure_series`、`derive.case_series`、`landing.forward_series`、`landing.backward_series`、`landing.infeasible.series`、`landing.infeasible.case_series`）在合并后的 `series` 里没有定义。
- `derive.template` 有四个占位符之外的占位符，或格式说明非法。
