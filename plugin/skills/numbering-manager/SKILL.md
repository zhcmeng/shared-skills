---
name: numbering-manager
description: "管理文档与成品里的编号时使用。不用于：非编号的文档检查（栏目、禁用词、文档结构）。"
---

# numbering-manager

按调用方给的 JSON 配置管理文档与成品里的编号。脚本不认识具体业务：系列定义、文档集合、检查规则、落成侧规则全在配置里，本技能不内置任何编号系列。

## 什么时候用、什么时候不用

- 用：查下一个可用的号、给文档补号、校验文档内编号、对照文档与成品对账、检查引用锚点、按模板派生目录名。
- 不用：栏目是否齐全、禁用词、文档结构这类非编号检查——那是各文档自己的检查脚本的事。本技能只懂编号的机制。

## 五个子命令

脚本路径按本技能目录找（例如 `python <本技能目录>/scripts/numbering.py ...`）；`<根目录>` 与 `--config <配置>` 的路径都按调用时的当前目录解析，建议写绝对路径，或先进入业务目录再用脚本的完整路径调用。

```text
python scripts/numbering.py overview <根目录> --config <配置> [--json]
python scripts/numbering.py issue <根目录> <前缀> [--count N] --config <配置> [--json]
python scripts/numbering.py names <根目录> [规程号] --config <配置> [--json]
python scripts/numbering.py check <根目录> --config <配置> [--json] [--with-locations]
python scripts/numbering.py reconcile <根目录> [成品路径 ...] [--landing-status landed|partial|not-yet] --config <配置> [--json]
```

| 子命令 | 作用 |
|:---|:---|
| `overview` | 总览：列出每个系列定义处已用到几号、按水位口径下一个可用几号，有只有引用没有定义处的编号时加提示 |
| `issue` | 发号：按定义处与配置 `watermark`（未配 `watermark` 时只按定义处）推号，给指定前缀打出下一个可用的号（可要多个） |
| `names` | 按模板派生名字：给每条规程排出它的评测用例目录名（支持 Markdown 文档与 JSON 数组两种来源） |
| `check` | 编号校验：查非空、重复、连号、悬空引用、条目 id 形制与补零（支持 Markdown 与 JSON 文档）；`--with-locations` 让 JSON 输出附带 `file`/`entry_id`/`field` |
| `reconcile` | 落成对账：文档与成品双向核对、引用锚点检查、部分落成与未落成的处理 |

## 配置由调用方给

`--config <文件>` 必给，可重复多份，按给出的顺序合并；字段、缺省值与合并规则见 [references/config.md](references/config.md)。

配置由业务方提供（随根目录放一份，或由调用方点名用哪一份）；本技能不带默认配置。没有配置、配置有未知字段或校验不过时，脚本直接返回退出码 2，不猜系列。

## 输出与退出码

- 默认输出人读文本；加 `--json` 时标准输出只有一份 JSON（退出码 2、3 时也一样）。
- 退出码：`0` 正常；`1` 校验不通过或对账不一致；`2` 用法或输入错误；`3` 尚未落成（`reconcile --landing-status not-yet`，调用方跳过即可，不算错）。
- 输出被重定向到管道时按 UTF-8 写字节；码点大于 U+FFFF 或等于 U+FE0F 的字符在标准输出里替换为 `<U+XXXX>` 记号。
- 脚本只读不写：除标准输出外不动盘上的文件（`names` 也不提供 `--out`，要落盘由调用方自行重定向标准输出）。

五个子命令的输入、输出形态、JSON 形状与示例见 [references/commands.md](references/commands.md)。

## 工作约定

- 报出编号问题后照提示改文档或成品，再跑同一子命令确认退出码变成 0。
- `contiguous`、`duplicate` 与 `reconcile` 的正反向名单都由配置决定；脚本不替业务方决定哪些系列允许空洞。
- `issue` 默认只按定义处发号；系列配了 `watermark` 时把配置的水位来源一起算。文档里只有引用、没有定义处的编号会在提示（`hint`）里点出来。
