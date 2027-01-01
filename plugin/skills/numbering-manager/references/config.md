# 配置说明

配置是一份或多份 JSON 文件（UTF-8，键名 `snake_case`），由业务方提供。本技能不内置任何编号系列，也不带默认配置。每份配置的顶层字段都可选，按合并结果校验。

## 顶层字段

| 字段 | 类型 | 必填 | 缺省或含义 |
|:---|:---|:---|:---|
| `documents` | 字符串数组 | 否 | 文档文件名，缺省空数组；读 `<根目录>/<文件名>`，缺哪份不算错 |
| `series` | 对象数组 | 否 | 系列定义，缺省空数组；同一 `prefix` 在所有配置合起来只能出现一次 |
| `landing` | 对象 | 否 | 落成侧规则，见下；所有配置里合计只能出现一次 |
| `strict_series` | 布尔 | 否 | 缺省 `false`；为 `true` 时 `issue` 的前缀不在合并后已声明的 `series` 里直接报退 2（不发号），为 `false` 时未声明前缀按默认 Markdown 识别规则发号。多份配置取「或」（任一份为 `true` 即生效） |

合并后 `series` 为空时，任何子命令都返回退出码 2「配置里没有任何系列定义」；只写 `landing` 的那份配置文件本身合法。

## 系列定义（`series` 的每一项）

| 字段 | 类型 | 必填 | 缺省或含义 |
|:---|:---|:---|:---|
| `prefix` | 字符串 | 是 | 系列名与幂等键，如 `XX-` |
| `number_format` | 字符串 | 否 | 缺省 `"plain"`：前缀 + 数字，不补零；别的值报配置错误 |
| `define` | 对象 | 否 | 定义处识别，缺省值见下 |
| `checks` | 对象 | 否 | 检查规则，缺省值见下 |
| `watermark` | 对象 | 否 | 发号与 `overview` 额外水位来源（`json_refs`、`text_documents`），见下；不配时只按定义处算水位 |
| `derive` | 对象 | 否 | 派生名字模板；配了就必须写全；所有配置里只能有一个系列配它 |

### `define`

| 字段 | 类型 | 缺省 | 含义 |
|:---|:---|:---|:---|
| `headings` | 布尔 | `true` | 标题行（`#` 到 `######`）里出现「前缀 + 数字」算定义处（只作用于非 `.json` 文件） |
| `bold` | 布尔 | `true` | 加粗标签（`**…前缀数字…**`）算定义处（只作用于非 `.json` 文件） |
| `table_columns` | 字符串数组 | `[]` | 非空：表头含齐这些栏名的表才算数，表首格恰为「前缀 + 数字」的行算定义处；空：任何表的表首格都算（只作用于非 `.json` 文件） |
| `json` | 对象 | 见下 | JSON 文档里的定义处识别，字段见下 |

`define.json` 字段：

| 字段 | 类型 | 缺省 | 含义 |
|:---|:---|:---|:---|
| `locations` | 对象数组 | `[]` | 每项 `{document, array, field}`：`document` 为 `.json` 文件名，`array` 为条目数组的键路径（点号分层，如 `"a.b"`），`field` 为存编号的字段名（缺省 `"id"`）。数组元素的该字段值是字符串且匹配 `<前缀><数字>` 时计入定义处；非字符串或不合 `<前缀><数字>` 的值不进定义处（后者另由 `check` 的 `format` 报形制错误） |
| `scan_strings` | 布尔 | `false` | 为 `true` 时，把 `.json` 文件所有字符串值里出现的该前缀编号（不扫键名、展开区间）也算作定义处；一般用于没有固定条目数组的编号池，此时不宜同时开 `dangling` |

Markdown 来源（`headings`/`bold`/`table_columns`）只扫非 `.json` 文件，`.json` 文件只按 `define.json` 识别，两类来源互不串。

### `checks`

| 字段 | 类型 | 缺省 | 含义 |
|:---|:---|:---|:---|
| `require_nonempty` | 布尔 | `true` | 一个编号都没有时报错 |
| `duplicate` | 布尔 | `true` | 重复定义报错。`json.locations` 非空时数 `locations` 里的 JSON 条目（按数字值合并计数）；否则 `table_columns` 非空只数表首格、为空只数标题（加粗标签不数） |
| `contiguous` | 布尔 | `false` | 定义处的编号数字集合须覆盖 `1` 到最大号无缺号、且不含 `0` 这类小于 1 的号（重复与补零分别由 `duplicate`、`format` 报，空集合跳过）。哪些系列要求连续由业务方给 |
| `dangling_documents` | 字符串数组 | `[]` | 在这些文档里出现该前缀的编号算引用，必须指得到定义处；空数组表示不查悬空。列出的文件必须存在，缺任一文件 `check` 退 2 |
| `expand_ranges` | 布尔 | `false` | `dangling` 扫引用时把区间 `a 至 b` / `a~b` / `a～b` 展开（两侧都写全前缀，跨度上限 10000，超出不展开）；为 `false` 时只收文本里直接写出的单号 |

引用编号识别有词边界：前缀前紧邻 ASCII 字母、数字或下划线时不算（如 `DTC-50` 不算 `TC-50`、`CODEC-12` 不算 `DEC-12`），数字取完整连续段（`TC-5` 不在 `TC-50` 里命中）。

`check` 的 `format`（形制）检查：`json.locations` 非空时，逐条检查 `locations` 数组元素的字符串 `field`（`id`）是否全串匹配 `^<前缀>[1-9]\d*$`（不补零、不为 0；非字符串值跳过）；此外对未走 JSON 条目来源的定义处与引用文本查数字补零（如 `TC-01` 报「编号补了零」）。

加载校验：`duplicate` 为 `true` 时，`define.headings` 为 `true`、`define.table_columns` 非空、`define.json.locations` 非空三者至少要有一个，否则退出码 2。

### `watermark`

只影响 `issue` 的发号与 `overview` 的 `next`（以及提示文案），不改变 `check` 规则：

| 字段 | 类型 | 缺省 | 含义 |
|:---|:---|:---|:---|
| `json_refs` | 对象数组 | `[]` | 每项 `{document, path}`：`document` 为 `.json` 文件名，`path` 为非空字符串数组（键路径，末段是字段名，前面各段逐层展开对象数组，如 `["coverage_map", "tc_refs"]` 表示顶层 `coverage_map` 数组每项里的 `tc_refs`）。取到的值是字符串、或字符串数组里的每个字符串，全串严格匹配 `<前缀><数字>`（不补零、不展开区间）时计入水位 |
| `text_documents` | 字符串数组 | `[]` | 在这些文档里找编号计入水位：`.json` 文件扫全部字符串值（不扫键名），非 `.json` 文件扫全文；带前缀词边界并展开区间（跨度上限 10000） |

发号水位 = `max(定义处最大号, 全部 json_refs 命中值的最大号, 全部 text_documents 提取编号的最大号, 0)`，下一号为水位 + 1。`watermark` 里列出的文档文件不存在时跳过，不报错。

### `derive`

配了则下列顶层字段必填，缺一项退出码 2：

| 字段 | 类型 | 含义 |
|:---|:---|:---|
| `template` | 字符串 | 目录名模板，占位符 `{procedure}`、`{position}`、`{case}`、`{name}`，可带 `:02d` 这类格式说明；其他占位符或非法格式说明在加载时报错 |
| `procedure_series` | 字符串 | 规程号的系列前缀，如 `AA-` |
| `order_field` | 字符串 | 规程里数位次的字段名（Markdown 模式为栏目名，JSON 模式为键名），如「有序执行测试用例」 |
| `case_series` | 字符串 | 用例号的系列前缀，如 `BB-` |
| `name_field` | 字符串 | 用例里取名字的字段名（Markdown 模式为栏名，JSON 模式为键名） |
| `case_columns` | 字符串数组 | Markdown 模式下用例表的表头要含齐这些栏名；JSON 模式下不读表，给 `[]` |
| `json` | 对象 | 可选；给了它 `names` 走 JSON 数组来源（见 `derive.json`），不给走原 Markdown 标题/表格来源 |

占位符的取值：`procedure` 是规程号（整数），`position` 是位次（整数，从 1 起），`case` 是用例号（整数，不带前缀），`name` 是用例 `name_field` 字段的英文名。前缀要写在模板里就写成字面文本，例如 `aa{procedure:02d}-{position:02d}-BB-{case}-{name}`。数值占位符带位宽说明的格式说明（如 `:02d`、`:>2d`）时，数值超过位宽报「位宽装不下」，退出码 2（JSON 模式 `auto_width` 开启时见下）。

`derive.json` 字段（配了 `derive.json` 时前四项必填）：

| 字段 | 类型 | 缺省 | 含义 |
|:---|:---|:---|:---|
| `procedure_document` | 字符串 | 必填 | 规程所在 `.json` 文件名；文件不存在退 2「缺文件：…」 |
| `procedure_array` | 字符串 | 必填 | 规程数组键路径（点号分层）；取不到数组退 2 |
| `case_document` | 字符串 | 必填 | 用例所在 `.json` 文件名；文件不存在退 2 |
| `case_array` | 字符串 | 必填 | 用例数组键路径；取不到数组退 2 |
| `skip` | 对象 | 无 | `{"field": 字段名, "values": [字符串...]}`：规程该项字段值落在 `values` 里时，该规程 `dir_name` 输出 `[]`（仍占它的顺序位置） |
| `auto_width` | 布尔 | `false` | 为 `true` 且模板中 `{procedure}`、`{position}` 未自带格式说明时，自动给它们补 `0Wd` 格式，其中 `W = max(2, len(str(M)))`，`M` 为全部规程中最大规程数字号与单规程最大用例条数 `len(refs)` 的较大者（用全部规程算，不受单规程过滤影响） |
| `value_field` | 字符串 | 无 | JSON 输出每项里额外带上的字段键名，值取规程 `value_field` 字段的值（例如配 `"executor"` 则输出 `"executor": ...`）；不配则不输出这一键 |

JSON 模式下条目合法性要求（违反即退 2，整批不输出）：用例 `id` 匹配 `<case_series><正整数>` 且不重复、`name_field` 为非空字符串；规程 `id` 匹配 `<procedure_series><正整数>` 且不重复、`order_field` 为字符串数组且每个元素指向已定义用例；配了 `skip` 时其 `field` 的值须为字符串。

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

`documents`、`define.json.locations.document`、`watermark` 里的文档名、`checks.dangling_documents`、`landing.infeasible.document`、`landing.anchors.document` 列出的名字都从 `<根目录>/<名字>` 读：

- `documents` 里缺哪份不算错（`check`/`reconcile` 仍要求 `documents` 至少有一份读到）；`watermark` 里列的文档缺哪份也跳过不算错；`checks.dangling_documents` 与 `landing` 里列的文档读不到返回退出码 2，指出文件名。文档不是 UTF-8 或读不了也返回退出码 2。
- 定义处只从 `documents` 与各系列 `define.json.locations.document` 里列出的文档读（后一类自动并入读取名单，不必重复写进 `documents`；Markdown 来源只认其中非 `.json` 文件）。
- 各子命令的读盘范围：`overview`、`issue` 读 `documents` 加上各系列 `locations.document` 与 `watermark` 涉及的文档；`names` 在 Markdown 模式读 `documents`，在 JSON 模式只读 `derive.json` 指定的 `case_document` 与 `procedure_document`；`check` 读 `documents`、各系列 `locations.document` 与 `dangling_documents`；`reconcile` 读全部文档与成品。`check`、`reconcile` 在 `documents` 一份都读不到时返回退出码 2。

## 成品里编号的写法（内置）

成品（落下来的代码、配置等）里，前缀的分隔符写成连字符或下划线都认，数字不补零：`XX-30` 写成 `XX_30` 认，`XX_030` 不认。数字后面不接数字，`XX-1` 不会在 `XX-15` 里命中。

## 合并规则

- `documents`：按首次出现去重并集。
- `series`：按 `prefix` 判重，第二份同前缀返回退出码 2「系列重复定义：<prefix>」。
- `landing`：两份都有返回退出码 2。
- `strict_series`：任一份为 `true` 即为 `true`。
- 任何层级的未知字段与未知的 `number_format` 值返回退出码 2，提示里写出那个字段名。

## 加载校验（退出码 2）

- 没有 `--config`；配置文件读不到、不是合法 JSON 或不是 UTF-8。
- 未知字段（顶层、系列、`define`、`define.json`、`locations` 项、`checks`、`watermark`、`json_refs` 项、`derive`、`derive.json`、`skip`、`landing`、`infeasible`、`anchors` 任一层级）；字段类型不对（布尔字段不是布尔、字符串字段不是非空字符串、数组字段不是字符串数组；显式写 `null` 也按类型不对处理，不当作缺省）。
- 合并后 `series` 为空；系列重复定义；`landing` 出现两次；`derive` 配在多个系列上；`strict_series` 不是布尔。
- `duplicate` 打开但 `define` 没有可数的来源（`headings` 为假、`table_columns` 为空且 `json.locations` 为空）。
- 前缀引用（`derive.procedure_series`、`derive.case_series`、`landing.forward_series`、`landing.backward_series`、`landing.infeasible.series`、`landing.infeasible.case_series`）在合并后的 `series` 里没有定义。
- `derive.template` 有四个占位符之外的占位符，或格式说明非法。
- `watermark.json_refs` 的 `path` 为空数组或含非字符串项。
