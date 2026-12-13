# Python 参考文件实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为 `language-idioms` 技能新增 `references/python.md`（127 条按档分组的语言判据），并在 `SKILL.md` 的 description 里登记 Python 3.13。

**Architecture:** 内容是纯 Markdown 文档，按 `references/erlang.md` 的既有形态组织：文件头、条目目录、四个档位组、每条三段式。条目的事实、判据、后果、版本条件全部来自 `stages/stage-design-3.md`，本计划只规定转写规则、写入顺序与核对命令。

**Tech Stack:** Markdown；仓库检查脚本 `checks/verify.sh`；插件版本号（`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）。

**Spec:** `c:/Study/shared-skills/.scratch/language-idioms-python/stages/stage-design-3.md`

## Global Constraints

- 核对基准 CPython 3.13.7；覆盖 3.11 及以上；只覆盖 CPython。
- `python.md` 正文不写来源 URL；来源只记录在 `stage-design-3.md`。
- 四个组标题与 `references/erlang.md` 逐字一致：`## 第一档 A：会出错或丢数据`、`## 第一档 B：只是性能退化`、`## 第二档：默认做法`、`## 第三档：设计时考虑`。
- 每条正文三段，均从行首开始：`事实：`、`判据：`、`后果：`。版本条件不是「无」时，作为「事实：」段的第一句；不出现单独的「版本条件：」行。
- 条目名与条目目录一一对应，逐字相同。
- 正文不用 emoji 与非 BMP 字符；文件名、目录名用英文。
- 提交信息不加 AI 署名（不加 `Co-Authored-By:`、`Generated with Claude Code`）。
- 插件版本号抬中间位（新增语言支持属新增功能），`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。

## Review Focus

- 条目目录里的名字与正文 `###` 标题不一致：目录按设计文档复制，正文按设计文档标题复制，两处都逐字核对。
- 版本条件丢失或残留「版本条件：」行：58 条带版本条件，逐条确认已并入事实段首句。
- 来源链接混进 `python.md` 正文：产物里不出现 `http`。
- 档位错配：设计文档已把 10 条从第二档移入第一档 A，转写时按设计文档当前的组归属，不按旧记忆。
- `SKILL.md` 的 description 与版本号：description 只改一行；两处版本号必须相同。

---

### Task 1: 创建 `python.md`，写文件头、条目目录与第一档 A

**Files:**
- Create: `c:/Study/shared-skills/plugin/skills/language-idioms/references/python.md`
- 参考（只读）：`c:/Study/shared-skills/plugin/skills/language-idioms/references/erlang.md`
- 内容来源（只读）：`c:/Study/shared-skills/.scratch/language-idioms-python/stages/stage-design-3.md` 第 3、4、6 节「第一档 A」

**Interfaces:**
- Produces: `python.md` 的文件头、四组条目目录（含全部 127 个条目名）、第一档 A 的 86 条正文。后续任务只在该文件末尾追加组标题与正文，不改动本任务写下的内容。

- [ ] **Step 1: 读设计文档与格式范本**

读 `stage-design-3.md` 第 3 节（文档接口）、第 4 节（条目字段）、第 6 节「第一档 A：会出错或丢数据」；读 `erlang.md` 前 40 行，确认文件头与条目三段式的实际写法。

- [ ] **Step 2: 创建文件，写文件头与条目目录**

写入以下内容（文件头逐字照抄；条目目录从设计文档第 6 节各 `###` 标题复制，按组各占一行、用全角竖线「｜」分隔）：

```markdown
# Python

按 CPython 3.13.7 核对；带版本条件的条目保留版本条件；覆盖 3.11 及以上；其他版本使用前需复核。条目按组排列，每组对应 `SKILL.md` 三档判据的一档；转述或引用条目时保留它所在组的档位。

**条目目录**（按组；条目名就是各节标题）

- **第一档 A**：……
- **第一档 B**：……
- **第二档**：……
- **第三档**：……
```

目录必须包含全部 127 个条目名，即使对应正文尚未写入。

- [ ] **Step 3: 写第一档 A 的 86 条**

写入组标题 `## 第一档 A：会出错或丢数据`，然后按设计文档第 6 节「第一档 A」的顺序写 86 条。转换规则：

- 每条写成 `### 条目名`，标题逐字照抄设计文档。
- 正文三段：`事实：` 段把设计文档的「版本条件」与「事实」合并（版本条件不是「无」时放在段首，写成「3.12 起……」这类句子）；`判据：` 段照抄；`后果：` 段照抄。
- 不写「版本条件：」行，不写「来源：」行。
- 设计文档中代码块的写法保留：反引号照抄。

- [ ] **Step 4: 核对本组结构**

Run（在 `c:/Study/shared-skills` 下）：

```bash
awk '/^## 第一档 A/{g=1} /^## 第一档 B/{g=0} g && /^### /{c++} END{print c}' plugin/skills/language-idioms/references/python.md
grep -c '^事实：' plugin/skills/language-idioms/references/python.md
grep -c '^版本条件：' plugin/skills/language-idioms/references/python.md
grep -c 'http' plugin/skills/language-idioms/references/python.md
```

Expected: 第一条输出 `86`；第二条 `86`；第三、四条 `0`。

- [ ] **Step 5: Commit**

```bash
git add plugin/skills/language-idioms/references/python.md
git commit -m "docs(language-idioms): 新增 Python 参考文件，写入第一档 A 判据"
```

### Task 2: 追加第一档 B

**Files:**
- Modify: `c:/Study/shared-skills/plugin/skills/language-idioms/references/python.md`
- 内容来源（只读）：`stage-design-3.md` 第 6 节「第一档 B」

**Interfaces:**
- Consumes: Task 1 写下的文件头、目录与第一档 A 正文。
- Produces: `## 第一档 B：只是性能退化` 组与 9 条正文，位于第一档 A 之后、第二档之前。

- [ ] **Step 1: 写组标题与 9 条正文**

按设计文档「第一档 B」顺序写组标题 `## 第一档 B：只是性能退化` 与 9 条，转换规则同 Task 1 Step 3。

- [ ] **Step 2: 核对结构**

Run（在 `c:/Study/shared-skills` 下）：

```bash
awk '/^## 第一档 B/{g=1} /^## 第二档/{g=0} g && /^### /{c++} END{print c}' plugin/skills/language-idioms/references/python.md
grep -c '^事实：' plugin/skills/language-idioms/references/python.md
grep -c '^判据：' plugin/skills/language-idioms/references/python.md
grep -c '^后果：' plugin/skills/language-idioms/references/python.md
```

Expected: `9`，然后 `95`、`95`、`95`（86 + 9）。

- [ ] **Step 3: Commit**

```bash
git add plugin/skills/language-idioms/references/python.md
git commit -m "docs(language-idioms): 补充 Python 第一档 B 性能判据"
```

### Task 3: 追加第二档

**Files:**
- Modify: `c:/Study/shared-skills/plugin/skills/language-idioms/references/python.md`
- 内容来源（只读）：`stage-design-3.md` 第 6 节「第二档」

**Interfaces:**
- Consumes: Task 1、2 已写入的内容。
- Produces: `## 第二档：默认做法` 组与 14 条正文。

- [ ] **Step 1: 写组标题与 14 条正文**

按设计文档「第二档」顺序写组标题 `## 第二档：默认做法` 与 14 条。设计文档中该组条目已按最终归属确定，不要参考早先的分档记录。

- [ ] **Step 2: 核对结构**

Run（在 `c:/Study/shared-skills` 下）：

```bash
awk '/^## 第二档/{g=1} /^## 第三档/{g=0} g && /^### /{c++} END{print c}' plugin/skills/language-idioms/references/python.md
grep -c '^事实：' plugin/skills/language-idioms/references/python.md
```

Expected: `14`，然后 `109`（95 + 14）。

- [ ] **Step 3: Commit**

```bash
git add plugin/skills/language-idioms/references/python.md
git commit -m "docs(language-idioms): 补充 Python 第二档默认做法"
```

### Task 4: 追加第三档并核对全文件

**Files:**
- Modify: `c:/Study/shared-skills/plugin/skills/language-idioms/references/python.md`
- 内容来源（只读）：`stage-design-3.md` 第 6 节「第三档」

**Interfaces:**
- Consumes: Task 1 至 3 已写入的内容。
- Produces: `## 第三档：设计时考虑` 组、18 条正文，以及通过全部结构核对的 `python.md`。

- [ ] **Step 1: 写组标题与 18 条正文**

按设计文档「第三档」顺序写组标题 `## 第三档：设计时考虑` 与 18 条。

- [ ] **Step 2: 核对总数与三段完整性**

Run（在 `c:/Study/shared-skills` 下）：

```bash
grep -c '^### ' plugin/skills/language-idioms/references/python.md
grep -c '^事实：' plugin/skills/language-idioms/references/python.md
grep -c '^判据：' plugin/skills/language-idioms/references/python.md
grep -c '^后果：' plugin/skills/language-idioms/references/python.md
grep -c '^版本条件：' plugin/skills/language-idioms/references/python.md
grep -c 'http' plugin/skills/language-idioms/references/python.md
```

Expected: 依次为 `127`、`127`、`127`、`127`、`0`、`0`。

- [ ] **Step 3: 核对目录与正文标题一一对应**

Run（在 `c:/Study/shared-skills` 下）：

```bash
mkdir -p .tmp/python-idioms
awk '/^### /{sub(/^### /,""); print}' plugin/skills/language-idioms/references/python.md | sort > .tmp/python-idioms/headings.txt
awk '/^- \*\*第(一|二|三)档/{sub(/^- \*\*[^*]*\*\*：/,""); gsub(/｜/,"\n"); print}' plugin/skills/language-idioms/references/python.md | sort > .tmp/python-idioms/index.txt
diff .tmp/python-idioms/headings.txt .tmp/python-idioms/index.txt
```

Expected: `diff` 无输出（退出码 0）。有输出时按差集修正目录或标题。

- [ ] **Step 4: 核对四个组标题与 `erlang.md` 逐字一致**

Run（在 `c:/Study/shared-skills` 下）：

```bash
grep '^## ' plugin/skills/language-idioms/references/erlang.md
grep '^## ' plugin/skills/language-idioms/references/python.md
```

Expected: 两侧的四个组标题逐字相同。

- [ ] **Step 5: Commit**

```bash
git add plugin/skills/language-idioms/references/python.md
git commit -m "docs(language-idioms): 补全 Python 第三档设计判据"
```

### Task 5: 更新 `SKILL.md` 的 description、抬版本号并跑仓库检查

**Files:**
- Modify: `c:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md`
- Modify: `c:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `c:/Study/shared-skills/.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 1 至 4 完成的 `python.md`。
- Produces: description 含 Python、两处版本号一致的插件改动。

- [ ] **Step 1: 改 description**

把：

```
description: 当要按目标语言的机制事实与惯例写代码、判断某种写法会不会出错或只是性能退化时使用；当前语言：Erlang（OTP 29）。
```

改为：

```
description: 当要按目标语言的机制事实与惯例写代码、判断某种写法会不会出错或只是性能退化时使用；当前语言：Erlang（OTP 29）、Python（3.13）。
```

- [ ] **Step 2: 两处版本号抬中间位**

读 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `version`，把中间位加一、末位归零（例如 `1.43.4` → `1.44.0`），两处写成同一个值。

- [ ] **Step 3: 核对 description 与版本号**

Run（在 `c:/Study/shared-skills` 下）：

```bash
grep -n 'Python（3.13）' plugin/skills/language-idioms/SKILL.md
grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
```

Expected: 第一处输出 1 行；第二处输出两行且版本号相同。

- [ ] **Step 4: 跑仓库检查**

Run（在 `c:/Study/shared-skills` 下）：

```bash
bash checks/verify.sh --changed
```

Expected: 退出码 0，末尾无失败项。失败时按输出修到通过，不跳过。

- [ ] **Step 5: Commit**

```bash
git add plugin/skills/language-idioms/SKILL.md plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
git commit -m "docs(language-idioms): 登记 Python 语言支持并抬插件版本号"
```
