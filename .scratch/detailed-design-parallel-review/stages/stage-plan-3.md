# 阶段 3 实施计划：详细设计技术检查的审核子代理并发

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `stages/stage-design-3.md` 与 `requirements.md`，把开发阶段（详细设计）技术检查的两个审核子代理从线性先后改为并发执行：改 `plugin/skills/coding-workflow/SKILL.md` 第 73、165、166 行并在同节新增一条子项（统一处理顺序、交用户轮次、冲突处理、不重派不复检），并抬两处版本号。

**Architecture:** 按文件分 3 个改动任务：先改 `coding-workflow/SKILL.md` 第 73 行流程图，再改第 165、166 行并在第 166 行后新增一条子项，最后改两处版本号；第 4 个任务做全文核对与仓库校验。

**Tech Stack:** Markdown（`SKILL.md`）；JSON（`plugin.json`、`marketplace.json`）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/detailed-design-parallel-review/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `plugin/skills/coding-workflow/SKILL.md`（第 73、165、166 行与同节新增一条子项）与 `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；不改 `plugin/skills/detailed-design/SKILL.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/agents/criteria-checker.md`、各层 `criteria.md`、`language-idioms` 判据文件、第三方 skill 缓存、`evals/`、`docs/`、`checks/`、`GLOSSARY.md` 与其它技能。
- 新文本逐字照 `stages/stage-design-3.md`「逐处改动」的「改」列写入；旧文本逐字照「原」列替换；保持原文件的全角 / 半角标点与缩进。
- 只做「开发阶段（详细设计）两个审核子代理从线性改为并发」一件事；不另立冲突条款、不新增流程节点、不新增审查技能、不加复检或重派规则；阶段 1、2 与小改档位不涉及并发，不动。
- 不建测评阶段、不跑测、不改 `evals/`；用户明确不进行 `skill-judge`，不做交付前复查；未获指示不 commit。

## Review Focus

- 新增子项的位置与缩进：在改后的第 166 行之后、原第 167 行「不另存审查报告，不建 `reviews/` 目录。」之前，行首为三个空格加 `- `，与第 166 行一致；缩进错了会变成另一层列表。
- 第 165 行只改「其中原文要求 builder check 的，照原文做 builder check」这一句，该行其余文字（「不新增流程节点，不新增审查技能」「按它做不符合项的分拣与判据导出」等）逐字不动。
- 第 166 行改后保留「`criteria-checker` 只派一次核对」「不以 `判据核对通过` 为通过依据」「原文要求 builder check 的档位还须完成 builder check 原文的流程」原文。
- 第 73 行以外、阶段 1、2 的流程图节点（第 59、67 行）与第 169 行「不派 `criteria-checker` 或 builder check」不动。
- 版本号两处一致 1.46.11；不动 `include.json`（本次无新增文件）。

---

### Task 1: 改 `plugin/skills/coding-workflow/SKILL.md` 第 73 行

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 1 节。
- Produces: 第 73 行流程图改为并发表述。

- [ ] **Step 1: 改第 73 行**

把：

```
   │     → 按原文规模分档做技术检查：builder check → criteria-checker → 用户批准
```

改为：

```
   │     → 按原文规模分档做技术检查：原文要求 builder check 的档位，builder check 与 criteria-checker 同一条消息同时派出，两边都回来统一处理；其余写了设计文档的档位只派 criteria-checker → 用户批准
```

- [ ] **Step 2: 核对**

Run: `sed -n '73p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 行首为 `   │     → 按原文规模分档做技术检查：原文要求 builder check 的档位，builder check 与 criteria-checker 同一条消息同时派出，两边都回来统一处理；其余写了设计文档的档位只派 criteria-checker → 用户批准`

Run: `grep -n 'builder check → criteria-checker' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出

### Task 2: 改 `plugin/skills/coding-workflow/SKILL.md` 第 165、166 行并新增子项

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 2、3、4 节。
- Produces: 第 165 行补「同一条消息同时派出」；第 166 行补「两边都回来后统一处理、不重派不复检」；第 166 行后新增一条子项（统一处理顺序、交用户轮次、冲突处理）。

- [ ] **Step 1: 改第 165 行**

把该行中的：

```
其中原文要求 builder check 的，照原文做 builder check。做技术检查时读
```

改为：

```
其中原文要求 builder check 的，照原文做 builder check，并与 `criteria-checker` 同一条消息同时派出。做技术检查时读
```

该行其余文字逐字不动。

- [ ] **Step 2: 改第 166 行**

把：

```
   - 阶段 1、2 与开发阶段有设计文档的档位，`criteria-checker` 只派一次核对，不符合项按分拣规则处理完后交用户批准，不以 `判据核对通过` 为通过依据；原文要求 builder check 的档位还须完成 builder check 原文的流程。
```

改为：

```
   - 阶段 1、2 与开发阶段有设计文档的档位，`criteria-checker` 只派一次核对，不符合项按分拣规则处理完后交用户批准，不以 `判据核对通过` 为通过依据；原文要求 builder check 的档位还须完成 builder check 原文的流程，两边都回来后统一处理、不重派不复检。
```

- [ ] **Step 3: 在第 166 行后新增一条子项（原第 167 行之前）**

插入以下一行（行首为三个空格加 `- `，与第 166 行一致）：

```
   - 开发阶段原文要求 builder check 的档位统一处理：先按原文把 builder check 的问题分三堆（已回答的写进文档、Minor 主模型自己定并在文档里标注、Theirs 留作问题），再按分拣规则处理 `criteria-checker` 的不符合项；两边的文档修改合并写入 `stages/stage-design-N.md`。之后先一条消息把 Theirs 问题连同主模型自己定的事项、`criteria-checker` 的处理说明交用户，用户回答后把答案与余下修改一起落进文档，再交最终文档与修改清单请求批准（Theirs 为空时跳过这一步，直接交最终文档与修改清单请求批准）。同一处两边说法不一致时，按判据与依据定，并在修改清单里写明取舍与理由。
```

- [ ] **Step 4: 核对**

Run: `sed -n '165,168p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 第 165 行含「同一条消息同时派出」；第 166 行含「不重派不复检」；第 167 行为新增子项（以 `   - 开发阶段原文要求 builder check 的档位统一处理：` 开头）；第 168 行为 `   - 不另存审查报告，不建 `reviews/` 目录。`

Run: `grep -n '同一条消息同时派出' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中第 73 行与第 165 行

Run: `grep -n '不重派不复检' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中第 166 行

Run: `grep -n '不派 `criteria-checker` 或 builder check' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中第 170 行（原第 169 行，插入一行后下移），该句原样保留

### Task 3: 改两处版本号

**Files:**
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: 无。
- Produces: 两处版本号 1.46.11。

- [ ] **Step 1: `plugin.json` 版本号 1.46.10 → 1.46.11**

- [ ] **Step 2: `marketplace.json` 版本号 1.46.10 → 1.46.11**

- [ ] **Step 3: 核对**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`
Expected: 两处均为 `"version": "1.46.11"`

### Task 4: 全文核对与仓库校验

**Files:**
- Verify: `plugin/skills/coding-workflow/SKILL.md` + 两个版本文件

**Interfaces:**
- Consumes: Task 1–3 的改动结果。
- Produces: 阶段 3 完成判据所需的核对结果。

- [ ] **Step 1: 核对旧表述消失、新表述在位**

Run: `grep -n 'builder check → criteria-checker' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出

Run: `grep -n '同一条消息同时派出\|不重派不复检\|统一处理' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中第 73、165、166、167 行

- [ ] **Step 2: 确认改动范围**

Run: `git -C C:/Study/shared-skills status --short`
Expected: 只列出改动的 3 个已跟踪文件（`plugin/skills/coding-workflow/SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）与 `.scratch/`；不含 `detailed-design/SKILL.md`、`criteria-checker-dispatch.md`、`criteria-checker.md`、`criteria.md`、`evals/`、`docs/`、`checks/`、`GLOSSARY.md` 或其它技能

- [ ] **Step 3: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`
Expected: 没有坏链，0 条占位符

- [ ] **Step 4: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`
Expected: 全部通过，输出里没有 `FAIL`

- [ ] **Step 5: 报告结果**

在对话里报告 Task 1–4 的核对结果（哪些检查通过、改了哪几处）；阶段 3 完成后再更新 `plan.md` 的阶段 3 完成记录。
