# 阶段 3 设计：requirements-template.md 加入核心流程栏目与表格分行

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；非功能：[nonfunctional-requirements.md](../nonfunctional-requirements.md)（`ready`）。

## Intent and the why

按 `requirements.md` 的范围内与改动项，改 `plugin/skills/requirements-doc/references/requirements-template.md`：新增「核心流程」栏目（位于「触发条件」之后、「输入与取值范围」之前，mermaid flowchart，只描述需求），并把表格内容的写法改为每条要点一行、`<br>` 换行；模板顶部说明与示例同步改。本次只改这一份模板文件，`SKILL.md` 的同步与 skill-judge 三条旧问题在阶段 4 处理。

## Goals, non-goals, anti-goals

**Goals**

- 模板成为十个栏目：新增「核心流程」栏，位置在「触发条件」之后、「输入与取值范围」之前，含该栏说明与 mermaid flowchart 示例（沿用报表导出的示例）。
- 图只描述需求：节点用需求方看得懂的业务语言，不出现模块、组件、接口、数据表、调用顺序、状态机这类实现概念；图上节点名与表格「情形」「项」两列用同一个词；图做总览，细节在表格里；只有一条路径也画单线图；没有流程时该栏写「本需求没有流程」；其他栏目不配图。
- 表格规则：同一个「项」或「情形」有多条要点时，每条要点占一行表格行，第一列每行写同一个项名；一条要点内部需要分段或分点时用 `<br>` 换行；要点内可用行内 Markdown（加粗、行内代码、链接）；示例表格按新格式改写，至少给出一处同一项多行、格内带 `<br>` 换行的示范。
- 顶部说明同步：九栏改十栏，写清核心流程栏用 mermaid flowchart、其他栏目用表格与表头，写清表格分行与 `<br>` 规则。
- 其余栏目的标题、顺序与说明文字不动。

**设计范围**（判据 1）

本次设计的是 `plugin/skills/requirements-doc/references/requirements-template.md` 的模板改动。`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有场景与步骤可对应；这是文档改动，没有代码模块、接口与数据结构。

**Non-goals**

- 不改 `plugin/skills/requirements-doc/SKILL.md`（阶段 4 处理）。
- 不改 `nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`coding-workflow` 等其他技能的模板与正文；其他模板的表格格式不按新格式改。
- 不改 `evals/`、`checks/`、已有 `.scratch/` 文档；不回溯改写已有的 `requirements.md`；不改版本号（阶段 5 统一 1.46.3 → 1.46.4）；不建测评阶段、不跑测评。

**Anti-goals**

- 新增栏目却把图写成实现视角（模块、组件、接口、时序、状态机）。
- 只加栏目与示例，不把图与表的分工、节点命名、单路径与无流程的写法写成规则。
- 把多条要点仍挤在一格的一段里；把 `<br>` 或行内 Markdown 当成可选示例而不写进规则。
- 改动其余栏目的结构与说明文字。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接；本设计不修改全局设计文档。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 是 `Status: ready` 的不适用结论文档，没有数据规模、性能上限、并发与超时、资源边界、失败与重试的约束要应对。
- 语言判据：本次改的是 Markdown 模板，不涉及代码，`shared-skills:language-idioms` 无适用条目，设计不引用语言判据。
- 模板文本用平白中文；术语沿用需求文档的用词（「核心流程」「触发条件」「正常结果」「异常结果」）；不出现模式名或设计手法名（判据 14）。
- 判据 15（层级分界）：不补需求，不改全局设计，不写别层内容，不写函数体与测试代码。
- 行号：以下引用的行号指改动前的 `plugin/skills/requirements-doc/references/requirements-template.md`（共 72 行）。

## Approaches

**做法 A（采用）：在 `requirements-template.md` 内按现有栏目格式插入「核心流程」栏，改写顶部说明与「范围内」示例表格。**

新栏目沿用现有栏目的三段结构（栏目标题、这一栏写什么、表格或代码块示例）；表格分行规则写进顶部说明，「范围内」示例表格给出同一项多行与格内 `<br>` 换行的示范。理由：与模板现有写法一致；规则与示例在同一份模板文件里，读书的人一次看全；文件结构与栏目顺序除插入一栏外不变。

**做法 B（不采用）：核心流程图放在「触发条件」栏里，不新增栏目。**

不取：需求已定新增独立栏目，位置在「触发条件」之后；放「触发条件」栏会使该栏变成两套写法，且九栏以外的位置不利于发现。

**做法 C（不采用）：表格不拆行，只在单元格内用 `<br>` 换行。**

不取：需求已定每条要点占一行表格行、第一列每行写同一个项名；单靠 `<br>` 仍把多个要点放在一个单元格里。

**落点：仓库工作区。** 改 `plugin/skills/requirements-doc/references/requirements-template.md`；本阶段的设计文档与实施计划放在 `.scratch/requirements-doc-flow-diagram/stages/` 下。

## The parts of the how they decided, as they decided them

**接口**

不适用。判据 3（公开接口清单）、判据 4（输入输出契约）、判据 5（错误表达）、判据 6（并发安全）、判据 7（接口宽度）均不适用：本次改的是 Markdown 模板的文字，没有代码接口、公开符号或跨模块调用。

**数据结构与状态**

不适用。判据 8（数据结构）、判据 9（状态与转换）不适用：没有数据结构、没有状态机；模板不改 `Status` 栏的写法规则。

**处理逻辑与错误**

判据 10（算法与判断顺序）——实施顺序：

1. 改顶部说明段（第 3 行），按下面「逐处改动」第 1 条写入新文本。
2. 在「触发条件」栏（第 25–32 行）之后、「输入与取值范围」栏（第 33 行）之前，按「逐处改动」第 2 条插入「核心流程」栏与 mermaid 示例。
3. 「范围内」示例表格（第 13–15 行）按「逐处改动」第 3 条改写，示范同一项多行、格内 `<br>` 换行与行内 Markdown。
4. 核对：`grep -n '九个' plugin/skills/requirements-doc/references/requirements-template.md` 无结果；`grep -n '^## ' 该文件` 得到十个栏目且顺序为 Status、范围内、范围外、触发条件、核心流程、输入与取值范围、改动项与改动边界、正常结果、异常结果、怎么算做完；「核心流程」栏内有一个 ```mermaid 代码块；「范围内」示例表有两行「日期范围上限」，其中一格含 `<br>`。
5. 跑 `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/requirements-doc` 与 `bash checks/verify.sh --changed`。

判据 11（错误处理）不适用：文档文字改动没有运行时错误、重试与状态；措辞照设计定稿，不自行加内容。

**抽象**

判据 12（模块内部抽象）不适用：没有代码抽象、没有预留扩展点、没有配置项。

**逐处改动**

### 1. 顶部说明段（第 3 行）

原句：

```text
纯需求文档按下面九个栏目写，每栏只写这一栏该写的内容。除 Status 外，每个内容栏目以表格给出，表头照各栏给的列名；示例行是占位，换成实际内容时一并换掉；九个栏目标题与顺序不动。
```

改为：

```text
纯需求文档按下面十个栏目写，每栏只写这一栏该写的内容。「核心流程」栏用 mermaid flowchart 画出从触发到正常与异常结果的路径，其他栏目不配图；其余内容栏目以表格给出，表头照各栏给的列名。表格里同一个「项」或「情形」有多条要点时，每条要点占一行表格行，第一列每行写同一个项名；一条要点内部需要分段或分点时用 `<br>` 换行，要点内可用行内 Markdown（加粗、行内代码、链接）。示例是占位，换成实际内容时一并换掉；十个栏目标题与顺序不动。
```

### 2. 新增「核心流程」栏（插在第 32 行空行之后、第 33 行 `## 输入与取值范围` 之前）

```markdown
## 核心流程

这一栏用 mermaid flowchart 画出本需求的流程：什么情形触发、按什么条件分叉、各自走到什么正常或异常结果。节点用需求方看得懂的业务语言，不写模块、组件、接口、数据表这类实现概念；节点名与表格「情形」「项」两列用同一个词；图做总览，细节在「触发条件」「正常结果」「异常结果」的表里。只有一条路径也画单线图；没有流程时，这一栏写「本需求没有流程」。

```mermaid
flowchart TD
  触发["用户在报表页点「导出」"] --> 判断{"日期范围超过 90 天？"}
  判断 -->|"否：日期范围不超过 90 天"| 正常["浏览器下载到包含订单号、下单时间、门店、金额四列的 Excel 文件"]
  判断 -->|"是：日期范围超过 90 天"| 异常["提示「一次最多导出 90 天」，并且不生成文件"]
```
```

### 3. 「范围内」示例表格（第 13–15 行）

原表：

```text
| 项 | 内容 |
|:---|:---|
| 日期范围上限 | 报表页导出接口的日期范围上限从 30 天放宽到 90 天。 |
```

改为：

```text
| 项 | 内容 |
|:---|:---|
| 日期范围上限 | 报表页导出接口的日期范围上限从 30 天放宽到 90 天。 |
| 日期范围上限 | 日期范围按自然日计算：<br>① 开始日期与结束日期都算在 90 天内；<br>② 选同一天也算 1 天。 |
| 导出列 | 导出的列与 `order_id` 字段**不变**。 |
```

### 4. 不改的地方

- `## Status` 到 `## 范围外` 的其余说明文字与示例表格行、`## 输入与取值范围` 到 `## 怎么算做完` 的栏目与示例不改（第 3、2 条列出改的除外）。
- `SKILL.md`、其他技能模板与正文、`evals/`、`checks/`、版本号不改。
- 不回溯改写已有的 `requirements.md`。

## What's left to the builder

- 第 1、2、3 条的文本照上面的定稿逐字写入（标点、反引号、`<br>`、mermaid 节点文字与连线标签不改字）；第 2 条的示例代码块用三个反引号包住 `mermaid`。
- 第 2 条插在「触发条件」整栏之后、`## 输入与取值范围` 之前；其余栏目行的位置不动。
- `grep -n '^## '` 检查十个栏目的标题与顺序；`grep -n '九个'` 应无结果；确认「范围内」示例表有三行数据且第二行第一列仍写「日期范围上限」。
- 跑 `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/requirements-doc` 与 `bash checks/verify.sh --changed`，都应通过。
- 改完检查 `git diff` 只含 `plugin/skills/requirements-doc/references/requirements-template.md` 的改动（外加本阶段的阶段设计与实施计划文件）。
