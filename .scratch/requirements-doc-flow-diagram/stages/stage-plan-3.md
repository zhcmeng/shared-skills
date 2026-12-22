# 阶段 3 实施计划：requirements-template.md 加入核心流程栏目与表格分行

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `stages/stage-design-3.md` 的「逐处改动」，改 `plugin/skills/requirements-doc/references/requirements-template.md` 三处：顶部说明段改十栏与表格分行规则，在「触发条件」与「输入与取值范围」之间插入「核心流程」栏与 mermaid 示例，「范围内」示例表格按新格式改写。

**Architecture:** 三处各自独立的文本替换/插入：先改顶部说明，再插入核心流程栏，再改写范围内示例表格，最后用 grep、链接检查与仓库校验核对结果。

**Tech Stack:** Markdown（`requirements-template.md`）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/requirements-doc-flow-diagram/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`；不改 `SKILL.md`（阶段 4）、其他技能模板与正文、`evals/`、`checks/`、版本号、已有 `.scratch/` 文档。
- 新文本逐字照 `stages/stage-design-3.md`「逐处改动」第 1–3 条写入；其余栏目的标题、顺序与说明文字不动。
- 本阶段不改版本号（阶段 5 抬 1.46.3 → 1.46.4）；不建测评阶段、不跑测评。
- 本次改 Markdown 模板，不涉及代码，没有适用的 `language-idioms` 条目，不引用语言判据。
- 行号按改动前的 `requirements-template.md`（共 72 行）看：第 3 行是顶部说明段，第 13–15 行是「范围内」示例表，第 25–32 行是「触发条件」栏，第 33 行是 `## 输入与取值范围`。

## Review Focus

- 核心流程图混进实现概念：节点或连线标签里不得出现模块、组件、接口、数据表、调用顺序、状态机；节点文字要用业务语言，与表格「情形」「项」列同一个词。
- 示例单元格里的 `<br>` 写成了转义或行内代码：示例行里的换行必须是字面的 `<br>`（不带反引号、不转义），`<br>` 规则说明里才用反引号。
- mermaid 代码块写坏：三个反引号加 `mermaid` 围栏，节点语法含引号与中文冒号要完整，节点之间用 `-->` 连接。
- 插入核心流程栏后栏目顺序被改乱或漏掉空行：十个 `## ` 栏目标题顺序必须是 Status、范围内、范围外、触发条件、核心流程、输入与取值范围、改动项与改动边界、正常结果、异常结果、怎么算做完。
- 顶部说明仍残留「九个」或改了别处示例：旧词 `九个` 在模板里应为 0 次；除三处改动外的内容不变。
- 改到范围外文件：`git diff --name-only` 只应列出 `plugin/skills/requirements-doc/references/requirements-template.md`。

---

### Task 1: 改顶部说明段（第 3 行）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`（第 3 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 1 条。
- Produces: 顶部说明段（十个栏目、核心流程栏用 mermaid、其他栏目用表格、表格多要点分行与 `<br>` 规则）；Task 4 核对依赖它。

- [ ] **Step 1: 把第 3 行整行替换为下面的新说明段**

原句：

```text
纯需求文档按下面九个栏目写，每栏只写这一栏该写的内容。除 Status 外，每个内容栏目以表格给出，表头照各栏给的列名；示例行是占位，换成实际内容时一并换掉；九个栏目标题与顺序不动。
```

改为：

```text
纯需求文档按下面十个栏目写，每栏只写这一栏该写的内容。「核心流程」栏用 mermaid flowchart 画出从触发到正常与异常结果的路径，其他栏目不配图；其余内容栏目以表格给出，表头照各栏给的列名。表格里同一个「项」或「情形」有多条要点时，每条要点占一行表格行，第一列每行写同一个项名；一条要点内部需要分段或分点时用 `<br>` 换行，要点内可用行内 Markdown（加粗、行内代码、链接）。示例是占位，换成实际内容时一并换掉；十个栏目标题与顺序不动。
```

- [ ] **Step 2: 核对新说明在位、旧词消失**

Run: `grep -F -c "纯需求文档按下面十个栏目写" C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`
Expected: `1`

Run: `grep -F -c "九个" C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`
Expected: `0`

---

### Task 2: 插入「核心流程」栏与 mermaid 示例

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`（在第 32 行空行之后、第 33 行 `## 输入与取值范围` 之前插入）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 2 条。
- Produces: 「核心流程」栏目（栏目说明 + mermaid flowchart 示例）；Task 4 核对依赖它。

- [ ] **Step 1: 在「触发条件」整栏之后、`## 输入与取值范围` 之前插入核心流程栏**

插入以下内容（末尾保留一个空行再接 `## 输入与取值范围`）：

````markdown
## 核心流程

这一栏用 mermaid flowchart 画出本需求的流程：什么情形触发、按什么条件分叉、各自走到什么正常或异常结果。节点用需求方看得懂的业务语言，不写模块、组件、接口、数据表这类实现概念；节点名与表格「情形」「项」两列用同一个词；图做总览，细节在「触发条件」「正常结果」「异常结果」的表里。只有一条路径也画单线图；没有流程时，这一栏写「本需求没有流程」。

```mermaid
flowchart TD
  触发["用户在报表页点「导出」"] --> 判断{"日期范围超过 90 天？"}
  判断 -->|"否：日期范围不超过 90 天"| 正常["浏览器下载到包含订单号、下单时间、门店、金额四列的 Excel 文件"]
  判断 -->|"是：日期范围超过 90 天"| 异常["提示「一次最多导出 90 天」，并且不生成文件"]
```
````

- [ ] **Step 2: 核对十个栏目与顺序、mermaid 块在位**

Run: `grep -n "^## " C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`
Expected: 10 行，顺序为 Status、范围内、范围外、触发条件、核心流程、输入与取值范围、改动项与改动边界、正常结果、异常结果、怎么算做完

Run: `grep -F -c '```mermaid' C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`
Expected: `1`

Run: `grep -F -c "本需求没有流程" C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`
Expected: `1`

---

### Task 3: 改写「范围内」示例表格

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`（第 13–15 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 3 条。
- Produces: 「范围内」示例表格的三行写法（同一项多行、格内 `<br>` 换行与行内 Markdown 示范）；Task 4 核对依赖它。

- [ ] **Step 1: 把「范围内」原示例表替换为新表**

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

- [ ] **Step 2: 核对示例表格式**

Run: `grep -F -c "| 日期范围上限 |" C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`
Expected: `2`

Run: `grep -F -c "<br>" C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`
Expected: `2`（两个 `<br>` 都在示例单元格里，字面出现，不带反引号）

Run: `grep -F -c '`order_id` 字段**不变**' C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`
Expected: `1`

---

### Task 4: 全文核对与仓库校验

**Files:**
- Verify: `C:/Study/shared-skills/plugin/skills/requirements-doc/references/requirements-template.md`

**Interfaces:**
- Consumes: Task 1、Task 2、Task 3 的改动结果。
- Produces: 阶段 3 完成判据所需的核对结果。

- [ ] **Step 1: 确认改动只落在 `requirements-template.md`**

Run: `git -C C:/Study/shared-skills diff --name-only -- plugin/skills/requirements-doc`
Expected: 只输出 `plugin/skills/requirements-doc/references/requirements-template.md`

Run: `git -C C:/Study/shared-skills diff -- plugin/skills/requirements-doc/references/requirements-template.md`
Expected: 只有顶部说明、核心流程栏插入、「范围内」示例表三处 hunk；其余内容未改；`SKILL.md` 无改动

- [ ] **Step 2: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/requirements-doc`
Expected: `检查了 2 个 Markdown 文件、1 条本地链接：没有坏链，0 条占位符（跳过）。`

- [ ] **Step 3: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh --changed`
Expected: 全部通过，输出里没有 `FAIL`

- [ ] **Step 4: 报告结果**

在对话里报告 Task 1–4 的核对结果（哪些检查通过、diff 是哪三处）；阶段 3 完成后更新 `plan.md` 的阶段 3 完成记录。
