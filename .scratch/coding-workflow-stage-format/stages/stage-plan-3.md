# 阶段 3 实施计划：规则句与副本同步

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 `coding-workflow` 规则中加入三条要求句、第 4 条测评阶段说明与流程图测评分支，同步两份副本，核对插件版本号，检查通过。

**Architecture:** 直接编辑 `plugin/rules/coding-workflow.md` 的两处锚点；把同样的改动应用到 `.claude/rules/coding-workflow.md`；两处版本号文件同时抬到 1.43.6；用仓库检查确认副本一致与规则链通过。

**Tech Stack:** Markdown、Git Bash、仓库检查脚本 `checks/verify.sh`。

**Spec:** `.scratch/coding-workflow-stage-format/stages/stage-design-3.md`

## Global Constraints

- 三句原文照设计文档，不改字。
- 第一句放第 3 节开头；第二、三句放第 1 节第 3 条末尾，第二句在前、第三句紧接。
- 只写「按技能」与技能名，不抄技能栏目或流程。
- 版本号两处一致，`1.43.5` → `1.43.6`，只抬最后一位。
- 第 4 条末尾补测评阶段说明；流程图阶段 3..N 之后补「测评（有测评时）」分支。
- 不改规则文件的其他内容。

## Review Focus

- 第二、三句是否都带「有测评时」的条件，没有写成无条件。
- 两份规则副本是否逐字一致。
- 两处版本号是否一致且只抬最后一位。
- 规则句是否混入技能内部细节。

---

### Task 1: 第一句加入第 3 节开头

**Files:**
- Modify: `plugin/rules/coding-workflow.md`

**Interfaces:**
- Produces: 第 3 节标题下第一段为第一句，供 Task 3 复制到副本。

- [ ] **Step 1: 插入第一句**

在 `## 3. 设计阶段的技术检查与文档状态` 标题后的空行之后插入：

```text
每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写，实施计划按 `superpowers:writing-plans` 写。
```

- [ ] **Step 2: 核对位置与原文**

Run: `grep -n "每个适用的设计阶段" C:/Study/shared-skills/plugin/rules/coding-workflow.md`

Expected: 输出一行，行号在 `## 3. 设计阶段的技术检查与文档状态` 之后，整句与设计文档一致。

### Task 2: 第二、三句加入第 1 节第 3 条末尾

**Files:**
- Modify: `plugin/rules/coding-workflow.md`

**Interfaces:**
- Consumes: Task 1 完成后的文件。
- Produces: 第 1 节第 3 条末尾含第二、三句，顺序固定。

- [ ] **Step 1: 插入第二、三句**

在第 1 节第 3 条末尾「不适用时走图里的「不适用」分支，写法见第 3 节。」之后，另起一段插入：

```text
有测评时，测评独立成一个阶段，不与开发混在一个阶段。有测评时，测评按 `shared-skills:test-case-design` 设计，不因改动大小而省略。
```

- [ ] **Step 2: 核对原文与顺序**

Run: `grep -n "有测评时" C:/Study/shared-skills/plugin/rules/coding-workflow.md`

Expected: 输出一行（两句在同一段同一行），第二句「测评独立成一个阶段」在第三句「按 `shared-skills:test-case-design` 设计」之前；行号在第 1 节第 3 条范围内。

### Task 3: 同步 `.claude/rules/coding-workflow.md`

**Files:**
- Modify: `.claude/rules/coding-workflow.md`

**Interfaces:**
- Consumes: Task 1、Task 2 完成后的 `plugin/rules/coding-workflow.md`。
- Produces: 两份规则副本逐字一致。

- [ ] **Step 1: 在两处同样插入三句**

用与 Task 1、Task 2 相同的锚点与原文，把三句插入 `.claude/rules/coding-workflow.md`。

- [ ] **Step 2: 核对两份逐字一致**

Run: `diff C:/Study/shared-skills/plugin/rules/coding-workflow.md C:/Study/shared-skills/.claude/rules/coding-workflow.md`

Expected: 无输出。

### Task 4: 抬版本号

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`

**Interfaces:**
- Produces: 两处版本号都是 `1.43.6`。

- [ ] **Step 1: 改 `plugin/.claude-plugin/plugin.json`**

把 `"version": "1.43.5"` 改为 `"version": "1.43.6"`。

- [ ] **Step 2: 改 `.claude-plugin/marketplace.json`**

把 `"version": "1.43.5"` 改为 `"version": "1.43.6"`。

- [ ] **Step 3: 核对两处一致**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`

Expected: 两行都输出 `1.43.6`。

### Task 5: 跑检查

**Files:**
- 无改动。

**Interfaces:**
- Consumes: Task 1～4 的产物。
- Produces: 规则链与全量检查通过。

- [ ] **Step 1: 跑规则同步检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh rules`

Expected: 通过，无失败项。

- [ ] **Step 2: 跑全量检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`

Expected: 通过，无失败项。

- [ ] **Step 3: 按需求验收口径核对**

逐条核对 `requirements.md` 的验收口径中与本阶段有关的部分：三句在规则文本中、两份副本一致、版本号两处一致且已抬最后一位。评测相关条目归阶段 4。

### Task 6: 第 4 条末尾补测评阶段说明

**Files:**
- Modify: `plugin/rules/coding-workflow.md`
- Modify: `.claude/rules/coding-workflow.md`

**Interfaces:**
- Consumes: 当前工作区已含前三句与版本号 `1.43.6` 的文件。
- Produces: 第 1 节第 4 条末尾含测评阶段补充句。

- [ ] **Step 1: 在两份文件第 4 条末尾插入**

在第 1 节第 4 条末尾「技术检查与批准见第 3 节。」之后插入：

```text
测评阶段不跑本条的设计技能，直接按 `shared-skills:test-case-design` 设计；设计文档经用户确认后执行。
```

- [ ] **Step 2: 核对原文**

Run: `grep -n "测评阶段不跑本条的设计技能" C:/Study/shared-skills/plugin/rules/coding-workflow.md C:/Study/shared-skills/.claude/rules/coding-workflow.md`

Expected: 两行，两份文件各一处。

### Task 7: 流程图补「测评（有测评时）」分支

**Files:**
- Modify: `plugin/rules/coding-workflow.md`
- Modify: `.claude/rules/coding-workflow.md`

**Interfaces:**
- Consumes: Task 6 完成后的两份文件。
- Produces: 流程图阶段 3..N 与测评分支并列。

- [ ] **Step 1: 调整流程图**

把阶段 3..N 的 `└──` 改为 `├──`，子行前缀改为 `   │     `；在其后新增最后一条：

```text
   └── 测评（有测评时）：shared-skills:test-case-design
         → 用户确认设计文档 → 执行
```

- [ ] **Step 2: 核对分支**

Run: `grep -n "测评（有测评时）" C:/Study/shared-skills/plugin/rules/coding-workflow.md C:/Study/shared-skills/.claude/rules/coding-workflow.md`

Expected: 两行，两份文件各一处；其上一行是阶段 3..N 的收尾行。

### Task 8: 核对版本号与重跑检查

**Files:**
- 无改动。

**Interfaces:**
- Consumes: Task 6、7 的产物。
- Produces: 版本号 `1.43.6` 一致，检查通过。

- [ ] **Step 1: 核对两处版本号仍是 `1.43.6`**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`

Expected: 两行都是 `1.43.6`。

- [ ] **Step 2: 比对两份副本一致**

Run: `diff C:/Study/shared-skills/plugin/rules/coding-workflow.md C:/Study/shared-skills/.claude/rules/coding-workflow.md`

Expected: 无输出。

- [ ] **Step 3: 跑规则链与全量检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh rules`

Expected: 通过。

Run: `bash C:/Study/shared-skills/checks/verify.sh`

Expected: 通过。
