# 阶段 3 实施计划：high-level-design 技能按场景组织与新形态

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按阶段 3 设计整份替换 high-level-design 的模板与判据、改 `SKILL.md` 第 36 行一句、抬版本号，让产出文档按场景组织并带上新的时序图与步骤写法。

**Architecture:** 三份 Markdown 的改动全文已由设计文档定稿，实施是照定稿整份替换与定点改一句，再用 `grep`、`git diff`、`check_links.py`、`checks/verify.sh` 核对。不改 `evals/`、`checks/` 与其它技能。

**Tech Stack:** Markdown；核对用 grep、git diff；检查脚本 `python plugin/skills/skill-judge/scripts/check_links.py`、`bash checks/verify.sh`。

**Spec:** `.scratch/high-level-design-flow-diagram/stages/stage-design-3.md`

## Global Constraints

- 设计文档「改动后的全文」是唯一依据，文字照抄，不自行增删改。
- `evals/high-level-design/`、`checks/`、其它技能、其它 `.scratch/` 文档不改。
- 判据 14 条的条数、编号、条目名不变；判据 1、7、8、10、11、12、13 的正文不改。
- `SKILL.md` 只换第 36 行里的那一句，其余文字不动（「14 条」等引用照旧）。
- 版本号 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处都从 `1.46.4` 改为 `1.46.5`。
- 本次改动是 Markdown 正文，没有目标语言代码，不引用 `language-idioms` 条目。

## Review Focus

- 模板与判据对同一写法的口径逐字一致：判据 3「不写输入、输出、去向三行」与模板「数据流」说明；判据 9 的成功输出口径与模板「场景清单」的「终点」列（Task 4）。
- 已删的表与列没有残留：三份文件里 `步骤表`、`输入列`、`输出列`、`「通信协议与消息」栏`、`成功流转表`、`跨组件数据表` 均无结果（判据条目名「通信协议与消息」「成功流转」仍在，不算）（Task 3、Task 4）。
- 判据 14 条的编号与条目名不变、未改的判据正文不动：`grep -c '^### [0-9]'` 为 14，`git diff` 里没有标题行的改动，改动只落在判据 2、3、4、5、6、9、14 与总则（Task 2）。
- `SKILL.md` 第 36 行只换一句，`git diff` 只有一行变更（Task 3）。
- 版本号两处一致为 `1.46.5`（Task 4）。

### Task 1: 整份替换 high-level-design 模板

**Files:**
- Modify: `plugin/skills/high-level-design/references/high-level-design-template.md`

**Interfaces:**
- Consumes: `stage-design-3.md`「改动后的全文」第 1 节（第 97 行起）里 `markdown` 代码块的正文，即第 100–226 行的全文，不含第 99 行与第 227 行的围栏。
- Produces: 新模板文件；Task 2 的判据对照与 Task 4 的骨架核对都以它为准。

- [ ] **Step 1: 整份替换模板文件**

先 Read `plugin/skills/high-level-design/references/high-level-design-template.md`，再用 Write 把 `stage-design-3.md` 第 100–226 行的全文原样写入（整份替换）。

- [ ] **Step 2: 核对模板骨架**

Run: `grep -n '^## \|^### \|^#### ' plugin/skills/high-level-design/references/high-level-design-template.md`

Expected: 按顺序出现 `## 适用模板`、`### Status`、`### 场景清单`、`### 场景 1：拣货任务下发`、`#### 触发条件`、`#### 数据流`、`#### 事务边界`、`#### 模式代价`、`#### 失败与超时流转`、`### 跨场景`、`#### 持久化`、`#### 非功能约束的高层应对`、`#### 跨阶段数据约束`、`## 不适用模板`、`## 适用性`；最后一行的 `## 适用性` 在不适用模板的 `text` 示例块里，属预期。

- [ ] **Step 3: 提交**

```bash
git add plugin/skills/high-level-design/references/high-level-design-template.md
git commit -m "docs(high-level-design): 模板改为按场景组织并删三张被包含的表"
```

### Task 2: 整份替换 high-level-design 判据

**Files:**
- Modify: `plugin/skills/high-level-design/references/criteria.md`

**Interfaces:**
- Consumes: `stage-design-3.md`「改动后的全文」第 2 节（第 229 行起）里 `markdown` 代码块的正文，即第 232–306 行的全文，不含第 231 行与第 307 行的围栏。
- Produces: 新判据文件（14 条，编号与条目名不变）；Task 4 的口径对照与最终核对都以它为准。

- [ ] **Step 1: 整份替换判据文件**

先 Read `plugin/skills/high-level-design/references/criteria.md`，再用 Write 把 `stage-design-3.md` 第 232–306 行的全文原样写入（整份替换）。

- [ ] **Step 2: 核对判据条数、条目名与未改的判据**

Run: `grep -c '^### [0-9]' plugin/skills/high-level-design/references/criteria.md`
Expected: `14`

Run: `git diff -- plugin/skills/high-level-design/references/criteria.md | grep '^[-+]### [0-9]'`
Expected: 无输出（14 条编号与条目名都没动）。

Run: `git diff -- plugin/skills/high-level-design/references/criteria.md`
Expected: 改动只落在总则与判据 2、3、4、5、6、9、14；判据 1、7、8、10、11、12、13 没有改动行。

- [ ] **Step 3: 提交**

```bash
git add plugin/skills/high-level-design/references/criteria.md
git commit -m "docs(high-level-design): 判据改写为按场景组织与新步骤写法"
```

### Task 3: 改 `SKILL.md` 第 36 行一句

**Files:**
- Modify: `plugin/skills/high-level-design/SKILL.md`（第 36 行）

**Interfaces:**
- Consumes: `stage-design-3.md`「改动后的全文」第 3 节（第 309–321 行）的原句与改后句。
- Produces: `SKILL.md` 第 36 行里换成新句，其余文字不动。

- [ ] **Step 1: 用 Edit 换掉第 36 行里的那一句**

Read `plugin/skills/high-level-design/SKILL.md`，用 Edit 把下面子串替换（只换子串，不整行重打）：

- 原：`适用的正式内容才按「合格」里写明的表格与图给出；照已有草稿整理时草稿整栏没有给出内容的，写明缺什么即可，也不用表格；`
- 新：`适用的正式内容才按「合格」写明的要求、照模板的栏目形态给出；照已有草稿整理时草稿整栏没有给出内容的，写明缺什么即可，也不用按模板的栏目形态写；`

- [ ] **Step 2: 核对只有一行改动**

Run: `git diff -- plugin/skills/high-level-design/SKILL.md`
Expected: 只有一行 `-` 与一行 `+`，都在第 36 行；其余没有改动。

- [ ] **Step 3: 提交**

```bash
git add plugin/skills/high-level-design/SKILL.md
git commit -m "docs(high-level-design): SKILL.md 第 36 行改为指向模板栏目形态"
```

### Task 4: 抬版本号并做全量核对

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`（第 4 行 `version`）
- Modify: `.claude-plugin/marketplace.json`（第 9 行 `version`）

**Interfaces:**
- Consumes: Task 1 的模板、Task 2 的判据、Task 3 的 `SKILL.md`。
- Produces: 两处版本号同为 `1.46.5`；三份文档通过全量核对与检查脚本。

- [ ] **Step 1: 两处版本号 `1.46.4` → `1.46.5`**

先 Read 两个文件，再用 Edit 分别把 `1.46.4` 换成 `1.46.5`。

- [ ] **Step 2: 核对版本号一致**

Run: `grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json`
Expected: 两处都是 `1.46.5`。

- [ ] **Step 3: 核对已删表与列的残留、判据条数**

Run: `grep -n '步骤表\|输入列\|输出列\|「通信协议与消息」栏\|成功流转表\|跨组件数据表' plugin/skills/high-level-design/SKILL.md plugin/skills/high-level-design/references/criteria.md plugin/skills/high-level-design/references/high-level-design-template.md`
Expected: 无输出。

Run: `grep -c '^### [0-9]' plugin/skills/high-level-design/references/criteria.md`
Expected: `14`。

- [ ] **Step 4: 逐条对照模板与判据的口径**

读模板「数据流」说明与「场景清单」栏，对照判据 3 与判据 9 的「合格」。
Expected: 模板「数据流」写明写存储的写明写哪个存储（哪张表）、不写输入、输出、去向三行，判据 3 写同样的要求；判据 9 的成功输出口径（消息名、写存储步骤写明写入哪个存储与哪张表、每个场景的最终产出写在「场景清单」的「终点」列）与模板一致，且模板场景清单有「终点」列。

- [ ] **Step 5: 跑链接检查与全仓校验**

Run: `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/high-level-design`
Expected: 退出码 0，没有坏链。

Run: `bash checks/verify.sh`
Expected: 全部通过。

- [ ] **Step 6: 提交版本号**

```bash
git add plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
git commit -m "chore(high-level-design): 版本号抬到 1.46.5"
```

- [ ] **Step 7: 提交本阶段的过程文档**

```bash
git add .scratch/high-level-design-flow-diagram
git commit -m "docs(high-level-design): 记录高层设计流程的需求、设计与实施计划"
```
