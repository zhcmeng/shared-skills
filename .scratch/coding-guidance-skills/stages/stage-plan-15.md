# 阶段 15 实施计划：详细设计阶段的设计文档结构兼容 brainstorming 与 detailed-design

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 `coding-workflow` 第 3 节补一段详细设计文档的结构要求，并把版本号抬最后一位。

**Architecture:** 先改 `plugin/skills/coding-workflow/SKILL.md` 第 3 节：在第一段之后插入设计里逐字定下的那段文字；再把两份插件描述的版本号从 `1.45.3` 抬到 `1.45.4`；最后跑仓库校验。

**Tech Stack:** Markdown、JSON、git、bash（`checks/verify.sh`）。

**Spec:** `.scratch/coding-guidance-skills/stages/stage-design-15.md`；依赖的全局设计 `.scratch/coding-guidance-skills/architecture-design.md`、`.scratch/coding-guidance-skills/high-level-design.md`（本层不适用）；决策 `.scratch/coding-guidance-skills/issues/17-brainstorming-detailed-design-compat.md`；需求 `.scratch/coding-guidance-skills/requirements.md`。

## Global Constraints

- 只改三处：`plugin/skills/coding-workflow/SKILL.md` 第 3 节新增一段；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号 `1.45.3` 改 `1.45.4`。
- 新增段落的插入位置：第 3 节第一段「每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写，按技能文档要求的栏目与头部写全；实施计划按 `superpowers:writing-plans` 写。」之后、「**技术检查**」之前，另起一段。
- 新增段落逐字（普通段落，不加粗，不加 `>` 引用符，不新增标题或列表）：

  > 详细设计阶段（`stages/stage-design-N.md`）的设计文档以 `superpowers:brainstorming` 的 Written Design 六类为一级栏目：意图与为什么；目标与非目标（或反目标）；约束；方案；已定的做法；留给实施者的。`shared-skills:detailed-design` 判据的内容按归属落进对应类：判据 1（设计范围）进「目标与非目标」；判据 2（上层约束的承接）、判据 13（非功能约束的详细层应对）进「约束」；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组进「已定的做法」；判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。阶段 1、2 的全局设计文档（`architecture-design.md`、`high-level-design.md`，各有模板）不套这个结构。

- 不改 `shared-skills:detailed-design` 的 `SKILL.md`，不改 `superpowers:brainstorming` 等第三方技能，不改第 3 节第一段原文与第 3 节其它段落，不改其它节。
- 正文不用 emoji 与非 BMP 字符。
- 提交信息不加 `Co-Authored-By:` 或「Generated with Claude Code」；主工作目录不切分支。本计划不含提交步骤，提交时机由用户定。

## Review Focus

1. **插入位置不对**：段落落在第一段之前、或被塞进第一段末尾。Task 1 Step 4 用 `sed` 看第 3 节开头三块内容的顺序钉住它。
2. **文字与设计不一致**：漏字、改词、把判据归属写错类。Task 1 Step 3 用 `grep -F` 整行核对逐字文本。
3. **误带引用符或加粗**：把设计文档里的 `>` 引用符一起抄进正文。Task 1 Step 4 核对新增行行首是「详细设计阶段」、没有 `>` 或 `**`。
4. **两处版本号只改了一处**：70 模块会报不一致，但 Task 2 Step 3 仍先看两处原文。
5. **改了别的文件**：`detailed-design` 或第 3 节其它内容被顺手改动。Task 1 Step 5 用限定路径的 `git diff --stat` 钉住。

---

### Task 1: 技能正文新增一段

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: 无。
- Produces: `plugin/skills/coding-workflow/SKILL.md` 第 3 节新增一段；Task 2 与最终校验读它。

- [ ] **Step 1: 确认新增文字当前不在正文里。**

  Run: `grep -n -F "Written Design 六类为一级栏目" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

  Expected: 无输出（退出码 1）。

- [ ] **Step 2: 在第 3 节第一段之后插入新增段落。** 锚点是「实施计划按 `superpowers:writing-plans` 写。」这一句所在行的行尾；在该行后空一行插入 Global Constraints 里的逐字文本，再空一行接原来的「**技术检查**」。只做这一处插入，不改其它行。

- [ ] **Step 3: 核对逐字文本。**

  Run:

  ```bash
  grep -n -F "详细设计阶段（\`stages/stage-design-N.md\`）的设计文档以 \`superpowers:brainstorming\` 的 Written Design 六类为一级栏目：意图与为什么；目标与非目标（或反目标）；约束；方案；已定的做法；留给实施者的。\`shared-skills:detailed-design\` 判据的内容按归属落进对应类：判据 1（设计范围）进「目标与非目标」；判据 2（上层约束的承接）、判据 13（非功能约束的详细层应对）进「约束」；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组进「已定的做法」；判据 14（只写意图，模式写代价）、判据 15（层级分界）不设栏目，是全文要求。阶段 1、2 的全局设计文档（\`architecture-design.md\`、\`high-level-design.md\`，各有模板）不套这个结构。" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md
  ```

  Expected: 输出 1 行，行号在 79 与 81 之间。

- [ ] **Step 4: 核对位置与行首。**

  Run: `sed -n '77,83p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

  Expected: 顺序是第 3 节标题下的第一段、空行、新增段落、空行、`**技术检查**`；新增段落行首是「详细设计阶段」，没有 `>` 或 `**`。

- [ ] **Step 5: 核对 diff 只新增这一段。**

  Run: `git -C C:/Study/shared-skills diff --stat -- plugin/skills/coding-workflow/SKILL.md`

  Expected: 只有这一个文件，`1 insertion(+)`（或只多一行）。再用 `git -C C:/Study/shared-skills diff -- plugin/skills/coding-workflow/SKILL.md` 看内容：没有删除行，新增行就是该段。

### Task 2: 版本号抬最后一位，跑校验

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 1 改好的 `plugin/skills/coding-workflow/SKILL.md`。
- Produces: 两处 `version` 为 `1.45.4`；仓库校验通过。

- [ ] **Step 1: 看两处当前版本号。**

  Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`

  Expected: 两处都是 `1.45.3`。

- [ ] **Step 2: 两处都改为 `1.45.4`。** 只改版本号的值，其它字段不动；`marketplace.json` 只改 `plugins[0].version`。

- [ ] **Step 3: 核对两处一致。**

  Run: `grep -n '"version": "1.45.4"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`

  Expected: 两行命中，各文件一行。

- [ ] **Step 4: 跑仓库校验。**

  Run: `bash C:/Study/shared-skills/checks/verify.sh --changed`

  Expected: 全部通过，退出码 0（含 70 版本号一致性模块与 95 coding-workflow 技能模块）。
