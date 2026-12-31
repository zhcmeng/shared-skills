# 实施子阶段 3-1 补充技能清单规则与 plan.md 字段 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 `coding-workflow` 中落地补充技能清单的规则本体与 `plan.md` 字段模板（`SKILL.md` 新增 `### 补充技能清单` 小节与字段规则句，`references/plan.md` 同步骨架与写法说明）。

**Architecture:** 只修改 2 个 Markdown 文件的 5 处固定位置：规则集中在第 5 节 `### 各阶段通用规则` 之前独立成节，字段在阶段小节四项之后出现（开发写外层、内层不写），字段取值严格三种且未确认前留空。不触碰本实施子阶段外的任何文字，为 `3-2` 提供已定稿的小节标题与字段接口。

**Tech Stack:** Markdown、Edit 工具（精确子串/锚点替换与插入）、Git Bash `grep`（验证）。

**Spec:** `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/stages/stage-design-3-1.md`（已批准；执行时须先读该文，并按其开头引用读入下列定稿的对应小节，把它们当作本设计的正式内容）

执行时须顺引用读取的定稿（`Spec` 开头已列，绝对路径列出供执行方直接读取）：
- `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/requirements.md` 的 `## 范围内`（「两个术语与关系」「清单内容」「模型建议的候选池」「用户增删权限」「提出时点与覆盖阶段」「沿用机制」「空建议处理」「落盘位置与格式」「阶段内使用方式」「不加额外保证措施」行）与 `## 输入与取值范围`（「`补充技能清单` 字段取值」「清单项字段取值」行）；
- `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/nonfunctional-requirements.md`（`Status: ready`，整份不适用）；
- `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/architecture-design.md` 与 `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/high-level-design.md` 的 `## 适用性`（均 `Status: frozen`，不适用）；
- `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/plan.md` 的 `## 阶段`（阶段 3 外层与实施子阶段 `3-1` 内层小节）。

## Global Constraints

- 只改 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md` 的 A1、A2 两处与 `C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md` 的 B1、B2、B3 三处；替换文本一字不差照 `Spec` 的 `### 逐处改动 A` 与 `### 逐处改动 B` 执行。
- 不改 `plugin/skills/coding-workflow/SKILL.md` 中归 `3-2` 的位置：流程图三处「按需读语言判据…」括号、第 5 节引言段「六门编码指导技能」、通用规则第 5 条「语言判据依据」、开发第 1 条语言判据括号；它们在本实施子阶段完成后仍保持原文字样（`3-2` 再改）。
- `补充技能清单` 字段取值只有三种：完整清单列表（`<skill 全名>：<一句用途或建议理由>`，沿用项注明沿用且含本阶段全部沿用项）、「无补充技能建议（理由：…）」、「阶段不适用，不列补充技能建议」；未确认前留空，禁止任何第 4 种占位值。
- 草稿称「候选技能清单建议」，确认后写入 `plan.md` 的叫「补充技能清单」，不混称。
- 不新建清单文件、不改 `plugin/` 下其它文件、不改 `evals/`、不改版本号文件、不新增拦截脚本或自动核查规则。
- 本实施子阶段不单独 `git commit`：按 `coding-workflow` 总则与 `plan.md` 写法说明，所有改动留到所属开发阶段 3 结束时统一本地提交，不推送到远端；不使用 `git switch` / `git checkout` 切走主目录分支。

## Review Focus

- `A1` 行后半段被误删：第 157 行含「开发阶段分内外两层小节」的原文必须保留 → Task 1 Step 6 验证命令 5 核对。
- 越界改了 `3-2` 负责的条文（流程图括号、「六门」句、通用规则第 5 条、开发第 1 条）→ Task 1 Step 6 验证命令 6、7 核对它们原样存在。
- `### 补充技能清单` 插入位置错误（落到 `### 各阶段通用规则` 之后或别处）→ Task 1 Step 6 验证命令 1 核对三处标题行号严格递增。
- `references/plan.md` 内层骨架被多加字段，或 `SKILL.md` / 模板里残留「待本阶段开工前建议并经用户确认后填写」第 4 种取值 → Task 1 Step 6 验证命令 2、3、4 核对。
- 工作区其它任务的未提交改动被误改或误提交 → 全程不用 `git add`/`git commit`/`git checkout` 触碰 `.scratch/test-case-design-json-sources/` 与 `.scratch/test-design-redesign/`（Step 6 命令 8 核对）。

---

### Task 1: 落地补充技能清单规则与模板字段

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md`

**Interfaces:**
- Consumes: 现行 `SKILL.md` 第 157 行字段子串与第 163 行 `### 各阶段通用规则` 标题锚点；现行 `references/plan.md` 骨架 `**完成判据**` 与 `#### 实施子阶段` 相邻锚点及第 41–42 行相邻锚点。
- Produces（供实施子阶段 `3-2` 精确引用定稿）：
  - `plugin/skills/coding-workflow/SKILL.md` 中的三级小节标题 `### 补充技能清单`（位于 `### 各阶段通用规则` 之前）；
  - 同一文件第 4 节字段规则中的字段名 `` `补充技能清单` ``；
  - `plugin/skills/coding-workflow/references/plan.md` 中的字段名 `补充技能清单` 及其写法说明条目。

- [x] **Step 1: 按 Spec A1 执行 `SKILL.md` 第 4 节字段子串替换**

用 Edit 工具，文件 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`，`old_string` 与 `new_string` 照 `Spec` 的 `#### A1` 代码块原样复制（`replace_all` 不设，保持默认只替换唯一一处）。若 `old_string` 报不唯一或未匹配，先停下重读该行核对，不改其它文字。

- [x] **Step 2: 按 Spec A2 在 `### 各阶段通用规则` 之前插入 `### 补充技能清单` 小节**

用 Edit 工具，`file_path` 为 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`：
- `old_string` 用：
  ```text
  ### 各阶段通用规则

  本小节只适用于架构设计、高层设计、开发三节。
  ```
- `new_string` 用：`Spec` 的 `#### A2` 插入代码块完整文本，紧随其后空一行，再接上面的两行 `### 各阶段通用规则` 原文（不改动上方第 5 节引言段，即「六门」句）。

- [x] **Step 3: 按 Spec B1 在 `references/plan.md` 骨架外层四项后加字段**

用 Edit 工具，文件 `C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md`，按 `Spec` 的 `#### B1` 代码块替换 `**完成判据**\n\n#### 实施子阶段 <子编号>：<名>` 为中间含 `**补充技能清单**` 的三段。内层 `#### 实施子阶段` 骨架字段不加此项。

- [x] **Step 4: 按 Spec B2 替换 `references/plan.md` 写法说明字段总述句**

用 Edit 工具，同一文件，按 `Spec` 的 `#### B2` 替换第 41 行整行（在四项后加 `补充技能清单` 项指向「写法见下一条」）。

- [x] **Step 5: 按 Spec B3 在 B2 之后插入「补充技能清单」写法条目**

用 Edit 工具，同一文件：
- `old_string` 为 B2 替换后的那一整行，加上紧接其后的原第 42 行行首完整一行（`- 「依赖关系」栏只写开发阶段之间的外部依赖（保持开发阶段编号原样，不把实施子阶段写进外部依赖）；同一开发阶段内的实施子阶段按 \`<子编号>\` 序号串行执行，顺序写在该开发阶段小节的「关键实现点」。`——执行时先 Read 该行核对原文一字不差再用）；
- `new_string` 为 B2 行 + 换行 + `Spec` `#### B3` 插入行 + 换行 + 原第 42 行。中间不插空行（`references/plan.md` 写法说明为连续列表项）。

- [x] **Step 6: 运行开发自带文本验证（以下 8 条命令逐条运行，全部符合期望；任一不符先修正再重跑）**

在 Git Bash 中逐条运行（均为只读检查）：

1. 核对 `SKILL.md` 标题顺序与唯一性：
   - Run: `grep -n -E "^## 5\. 各个阶段如何进行$|^### 补充技能清单$|^### 各阶段通用规则$" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
   - Expected: 恰好 3 行，从上到下依次是 `## 5. 各个阶段如何进行`、`### 补充技能清单`（只出现这 1 次）、`### 各阶段通用规则`。
2. 核对 `SKILL.md` 无占位取值：
   - Run: `grep -c "待本阶段开工前建议" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
   - Expected: 输出 `0`。
3. 核对 `references/plan.md` 骨架只加 1 处字段：
   - Run: `grep -c "^\*\*补充技能清单\*\*$" C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md`
   - Expected: 输出 `1`。
4. 核对 `references/plan.md` 无占位取值且写明内层不写规则：
   - Run: `grep -n -E "待本阶段开工前建议|内层 \`#### 实施子阶段\` 小节不写此字段" C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md`
   - Expected: 恰好 1 行，含「内层 `#### 实施子阶段` 小节不写此字段」，不含「待本阶段开工前建议」。
5. 核对 A1 行后半段与新增字段说明在同一行共存：
   - Run: `grep -n "补充技能清单.*开发阶段分内外两层小节：外层标题" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
   - Expected: 恰好 1 行。
6. 核对「六门」句与通用规则第 5 条原文未改（留给 `3-2`）：
   - Run: `grep -c "六门编码指导技能" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md && grep -c "5. 语言判据依据：需要语言判据时，看当前可用技能里" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
   - Expected: 两行依次输出 `1`、`1`。
7. 核对流程图三处语言判据括号原文未改（留给 `3-2`）：
   - Run: `grep -c "按需读语言判据：有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 shared-skills:language-idioms 的条目" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
   - Expected: 输出 `3`。
8. 核对工作区状态与未触碰范围：
   - Run: `git -C C:/Study/shared-skills status --short`
   - Expected: 除 `.scratch/coding-workflow-stage-skills/` 下文件外，本次新增修改只有 `plugin/skills/coding-workflow/SKILL.md` 与 `plugin/skills/coding-workflow/references/plan.md`；`plugin.json`、`marketplace.json`、`evals/` 不在列表中；`.scratch/test-case-design-json-sources/` 与 `.scratch/test-design-redesign/` 仍为原有未提交/未跟踪状态，暂存区无其它任务的文件。

本实施子阶段不设 commit 步骤：按 `coding-workflow` 总则，以上改动统一留到开发阶段 3 结束时做本地提交。
