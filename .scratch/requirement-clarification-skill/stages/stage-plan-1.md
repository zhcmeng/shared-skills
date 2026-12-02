# 阶段 1 实施计划：requirement-clarification 技能正文

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 新建 requirement-clarification 技能的 `SKILL.md` 与 `references/checklist.md`。

**Architecture:** 两个文件。`SKILL.md` 写定位、筛选规则、完成判据、停止规则、答案要求与技能分界；`references/checklist.md` 放全量 18 条问题清单，由 SKILL.md 指向。

**Tech Stack:** Markdown；Claude Code 插件技能。

**Spec:** `.scratch/requirement-clarification-skill/stages/stage-design-1.md`

## Global Constraints

- 正文用中文，文件名用英文。
- 技能目录：`plugin/skills/requirement-clarification/`。
- description 只写使用场景，不写内部机制与排除项。
- 不引用仓库外路径。
- 清单 18 条，顺序：数据规模 → 性能上限 → 并发与超时 → 资源边界 → 失败与重试。
- 答案要求「必须 / 禁止 + 数字或口径」，不写「尽量」「注意」。

## Review Focus

- description 抢活：不能出现「写测试用例」「压力测试」这类会误触发的词。
- 筛选规则被写成固定全问，或漏掉「筛出的全部答完」。
- 停止规则漏掉「先从业务事实引导一次」「用户补上数字后接着问」。
- 清单编号不连续、顺序错。
- 正文引用仓库外路径。

---

### Task 1: 写 references/checklist.md

**Files:**
- Create: `plugin/skills/requirement-clarification/references/checklist.md`

**Interfaces:**
- Produces: 全量 18 条问题清单，编号 1–18，五组；`SKILL.md` 指向这个文件。

- [ ] **Step 1: 创建文件并写开头说明**

开头写明：这份清单供宿主技能读取；答案落成「必须 / 禁止 + 数字或口径」，不写「尽量」「注意」；筛出的条目全部有答案才算完成。

- [ ] **Step 2: 按票 04 的清单写五组 18 条**

照 `.scratch/requirement-clarification-skill/issues/04-checklist-contents.md` 的 Answer 逐条抄录，组标题用「1. 数据规模」「2. 性能上限」「3. 并发与超时」「4. 资源边界」「5. 失败与重试」，条目编号 1–18 连续。

- [ ] **Step 3: 自查清单结构与编号**

Run: `grep -c '^[0-9]\+\. ' plugin/skills/requirement-clarification/references/checklist.md`
Expected: `18`

Run: `grep '^## ' plugin/skills/requirement-clarification/references/checklist.md`
Expected: 五个组标题，顺序为数据规模、性能上限、并发与超时、资源边界、失败与重试。

### Task 2: 写 SKILL.md

**Files:**
- Create: `plugin/skills/requirement-clarification/SKILL.md`

**Interfaces:**
- Consumes: Task 1 的 `references/checklist.md`。
- Produces: 技能入口；frontmatter 的 `name` 与 `description`；五节正文。

- [ ] **Step 1: 写 frontmatter**

```yaml
---
name: requirement-clarification
description: 当需求需要检查性能上限、并发与超时、失败与重试、资源边界、数据规模这些非功能约束是否定清时使用。触发语：检查非功能约束、补性能上限、并发和超时定多少、数据规模多大、开工前把非功能需求过一遍。
---
```

- [ ] **Step 2: 写「这门技能做什么」**

内容：只做非功能约束，作为上下文提供给宿主；不发起对话、不接管询问；宿主读取 `references/checklist.md`，按自己的方式问；手动调用时当前对话的模型充当宿主。

- [ ] **Step 3: 写「怎么用」**

内容：宿主按程序形态（服务端、CLI、批处理）、有无数据库、有无外部调用、部署环境筛选清单，不展示筛选过程；筛出的每条都要问；筛出的全部有答案才算完成。

- [ ] **Step 4: 写「用户答不出时」**

内容：先从业务事实引导一次（用户规模、数据量、调用场景）；用户仍说不知道，或明确说现阶段定不了、先跳过，算坚持；声明需求不完整、指出缺哪项、停止追问其余项、声明不应进入开发或测试；只说缺哪项，不解释后果；用户补上数字后接着问完剩余项；宿主有自己的询问规则时以宿主为准。

- [ ] **Step 5: 写「与其它技能的分界」**

内容：不写测试用例（归 `test-case-design`）；不做压力测试（归 `grilling`）；不发起功能探索（归 `brainstorming`）；本技能只提供非功能约束清单。

- [ ] **Step 6: 自查与验收**

Run: `grep -n 'test-case-design\|grilling\|brainstorming' plugin/skills/requirement-clarification/SKILL.md`
Expected: 只出现在「与其它技能的分界」一节，不在 description 里。

Run: `grep -n 'C:\\\\Study' plugin/skills/requirement-clarification/SKILL.md`
Expected: 无输出。

人工核对：五节齐全；description 只写使用场景；筛选、完成判据、停止规则、答案要求都在。

### Task 3: 阶段 1 验收

**Files:**
- Read: `plugin/skills/requirement-clarification/SKILL.md`
- Read: `plugin/skills/requirement-clarification/references/checklist.md`

- [ ] **Step 1: 对照设计文档的验收条目逐条检查**

对照 `.scratch/requirement-clarification-skill/stages/stage-design-1.md` 的「验收」一节：两个文件齐备；description 只写使用场景；清单 18 条齐全、编号连续、顺序正确；正文含筛选、完成判据、停止规则、答案要求、分界。

- [ ] **Step 2: 报告验收结果**

列出每条是否通过；不通过就改到通过为止。
