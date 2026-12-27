# 阶段 3 实施计划：criteria-checker 核对资料目录与移除复检

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `stages/stage-design-3.md` 与 `requirements.md`，把 criteria-checker 输入参数第 4 项由「代码根目录」改为「核对资料目录」（代码、skill 等），dispatch 文档派单节相应改写，并移除复检及其连带句中「复检」「以 `判据核对通过` 为通过依据」的表述；抬两处版本号。

**Architecture:** 按文件分 5 个改动任务：先改 `criteria-checker.md`，再改 `criteria-checker-dispatch.md`、`coding-workflow/SKILL.md`、三份设计技能第 34 行，最后改两处版本号；第 6 个任务做全文核对与仓库校验。

**Tech Stack:** Markdown（`SKILL.md`、agent 定义）；JSON（`plugin.json`、`marketplace.json`）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/criteria-checker-code-check/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；不改 `evals/`、各层 `criteria.md`、`language-idioms` 判据文件、第三方 skill 缓存、`docs/`、`checks/`、`GLOSSARY.md` 与其它技能。
- 新文本逐字照 `stages/stage-design-3.md`「逐处改动」的「改」列写入；旧文本逐字照「原」列替换；保持原文件的全角 / 半角标点与缩进。
- 只做两件事（核对资料目录改名 + 移除复检）；不加新的规则、返回格式、报缺行、核对规则；`SendMessage` 不再出现于 `criteria-checker` 流程。
- 不建测评阶段、不跑测、不改 `evals/`；用户明确不进行 `skill-judge`，不做交付前复查；未获指示不 commit。

## Review Focus

- 第 20 行只改末尾句：「代码根目录未给，……不查代码。」改成「核对资料目录未给，或给了但不存在、读不到时，按未给处理，不查。」；前半句「缺少被审文档、判据文件或依据文档的路径，……不猜、不核对。」整段不动。
- 删「复检」节时边界：`criteria-checker.md` 删的是 `## 复检` 一节（第 68–70 行），上一节「返回格式」的禁令段逐字保留；dispatch 文档删的是 `## 复检` 一节（第 21–23 行），「不符合项的分拣」与「判据导出」两节保留。
- `coding-workflow/SKILL.md` 第 166 行整行重写后，仍保留「原文要求 builder check 的档位还须完成 builder check 原文的流程。」；`判据核对通过` 字样仍出现在新句（「不以 `判据核对通过` 为通过依据」）与 `criteria-checker.md` 返回格式里，不要删掉。
- 三个设计技能第 34 行只删「复检、」三字，其前后的「不符合项的分拣」「与判据导出」和后面的「照 `shared-skills:coding-workflow` 的「各阶段通用规则」第 1 条」不动。
- 版本号两处一致 1.46.9；不动 `include.json`（本次无新增文件）。
- 改到范围外文件：`git status --short` 只多出上列 8 个已跟踪文件与 `.scratch/`（未跟踪）；`evals/`、`criteria.md`、`language-idioms` 无改动。

---

### Task 1: 改 `plugin/agents/criteria-checker.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/agents/criteria-checker.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 1 节。
- Produces: 输入参数第 4 项为「核对资料目录」的 agent 正文；第 68–70 行「复检」节已删除。

- [ ] **Step 1: 改第 18 行**

原：

```
4. 代码根目录（可选；给了才用 Read、Grep、Glob 查代码事实，没给不查）。
```

改为：

```
4. 核对资料目录（可选；代码、skill 等，由调用方决定给哪些；给了才用 Read、Grep、Glob 查，没给不查）。
```

- [ ] **Step 2: 改第 20 行末尾句**

把第 20 行里的「代码根目录未给，或给了但不存在、读不到时，按未给处理，不查代码。」改为「核对资料目录未给，或给了但不存在、读不到时，按未给处理，不查。」；该行前半句（「缺少被审文档、判据文件或依据文档的路径，……不猜、不核对。」）不动。

- [ ] **Step 3: 删第 68–70 行「复检」节**

删除以下整节（连同前后的多余空行）：

```markdown
## 复检

收到复检消息时，只重读消息指明的改动处与直接牵动处，按同一套格式回复：通过只回 `判据核对通过`；仍有不符合项按 4 行块只列未满足项，不重复列已改好的条目。不重开首轮全量核对。
```

- [ ] **Step 4: 核对**

Run: `grep -n '代码根目录\|复检' C:/Study/shared-skills/plugin/agents/criteria-checker.md`
Expected: 无输出

Run: `grep -n '核对资料目录' C:/Study/shared-skills/plugin/agents/criteria-checker.md`
Expected: 第 18、20 行两处

Run: `tail -5 C:/Study/shared-skills/plugin/agents/criteria-checker.md`
Expected: 末行为「禁令」段（不列 `language-idioms` 判不适用的条目），其后无「复检」节

### Task 2: 改 `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 2 节。
- Produces: 标题、第 10 行改名；`## 复检` 节删除。

- [ ] **Step 1: 改第 1 行标题**

`# criteria-checker 的派单、分拣、复检与判据导出` → `# criteria-checker 的派单、分拣与判据导出`

- [ ] **Step 2: 改第 10 行**

`- 代码根目录可选，给了才查。` → `- 核对资料目录可选（代码、skill 等），按被审文档由主模型自行决定给哪些，给了才查。`

- [ ] **Step 3: 删第 21–23 行「复检」节**

删除以下整节（连同前后的多余空行）：

```markdown
## 复检

每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。
```

- [ ] **Step 4: 核对**

Run: `grep -n '代码根目录\|复检\|SendMessage' C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`
Expected: 无输出

Run: `grep -n '核对资料目录' C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`
Expected: 第 10 行一处

Run: `grep -n '^## ' C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`
Expected: `## 派单`、`## 不符合项的分拣`、`## 判据导出` 三节（无 `## 复检`）

### Task 3: 改 `plugin/skills/coding-workflow/SKILL.md` 第 165、166 行

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 3 节。
- Produces: 第 165 行短语改「不符合项的分拣与判据导出」；第 166 行重写为一次派发、分拣后交用户批准、不以 `判据核对通过` 为通过依据。

- [ ] **Step 1: 改第 165 行短语**

把该行「按它做不符合项的分拣、复检与判据导出」改为「按它做不符合项的分拣与判据导出」，该行其余文字逐字不动。

- [ ] **Step 2: 重写第 166 行**

把：

```
   - 阶段 1、2 的技术检查以 `判据核对通过` 为通过依据；开发阶段有设计文档的档位，判据核对以 `判据核对通过` 为通过依据，原文要求 builder check 的档位还须完成 builder check 原文的流程。
```

改为：

```
   - 阶段 1、2 与开发阶段有设计文档的档位，`criteria-checker` 只派一次核对，不符合项按分拣规则处理完后交用户批准，不以 `判据核对通过` 为通过依据；原文要求 builder check 的档位还须完成 builder check 原文的流程。
```

- [ ] **Step 3: 核对**

Run: `grep -n '复检' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出

Run: `sed -n '165,166p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 第 165 行含「不符合项的分拣与判据导出」；第 166 行含「只派一次核对」「不以 `判据核对通过` 为通过依据」「原文要求 builder check 的档位还须完成 builder check 原文的流程」

### Task 4: 改三份设计技能 `SKILL.md` 第 34 行

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
- Modify: `C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
- Modify: `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 4–6 节。
- Produces: 三份技能第 34 行「不符合项的分拣、复检与判据导出」→「不符合项的分拣与判据导出」。

- [ ] **Step 1: 三份各改第 34 行**

每份的第 34 行把「派单方式、不符合项的分拣、复检与判据导出照」改为「派单方式、不符合项的分拣与判据导出照」，该行其余文字逐字不动（包括各自的依据文档清单）。

- [ ] **Step 2: 核对**

Run: `grep -rn '复检' C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: 无输出

Run: `grep -n '不符合项的分拣与判据导出' C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: 三个文件各 1 处（均在第 34 行）

### Task 5: 改两处版本号

**Files:**
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: 无。
- Produces: 两处版本号 1.46.9。

- [ ] **Step 1: `plugin.json` 版本号 1.46.8 → 1.46.9**

- [ ] **Step 2: `marketplace.json` 版本号 1.46.8 → 1.46.9**

- [ ] **Step 3: 核对**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`
Expected: 两处均为 `"version": "1.46.9"`

### Task 6: 全文核对与仓库校验

**Files:**
- Verify: 六个正文文件 + 两个版本文件

**Interfaces:**
- Consumes: Task 1–5 的改动结果。
- Produces: 阶段 3 完成判据所需的核对结果。

- [ ] **Step 1: 核对旧词消失、新词在位**

Run: `grep -rn '复检' C:/Study/shared-skills/plugin/`
Expected: 无输出

Run: `grep -rn '代码根目录' C:/Study/shared-skills/plugin/`
Expected: 无输出

Run: `grep -rn '核对资料目录' C:/Study/shared-skills/plugin/`
Expected: `plugin/agents/criteria-checker.md` 第 18、20 行与 `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 第 10 行

Run: `grep -rn '判据核对通过' C:/Study/shared-skills/plugin/`
Expected: `plugin/agents/criteria-checker.md`（返回格式与 description）与 `plugin/skills/coding-workflow/SKILL.md` 第 166 行新句（「不以 `判据核对通过` 为通过依据」）

- [ ] **Step 2: 确认改动范围**

Run: `git -C C:/Study/shared-skills status --short`
Expected: 只列出改动的 8 个已跟踪文件（`plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）与 `.scratch/`；不含 `evals/`、`criteria.md`、`language-idioms` 或其它技能

- [ ] **Step 3: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`
Expected: 没有坏链，0 条占位符；余同三份设计技能各跑一次

- [ ] **Step 4: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`
Expected: 全部通过，输出里没有 `FAIL`

- [ ] **Step 5: 报告结果**

在对话里报告 Task 1–6 的核对结果（哪些检查通过、改了哪几处）；阶段 3 完成后再更新 `plan.md` 的阶段 3 完成记录。
