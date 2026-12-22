# 阶段 4.1 实施计划：修复 coding-workflow 技能包的 4 条旧 skill-judge 问题

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按决策票《交付前复查 4 条旧问题的修法》与 `stages/stage-design-4.1.md` 改 `plugin/skills/coding-workflow/SKILL.md`：description 整行替换为「当……时使用」的什么时候用与边界；第 4 节「写 `plan.md`」一条写入各层职责边界；第 5 节新增 `### 各阶段通用规则` 并改写架构设计、高层设计、开发三节；删遗留禁令与「不新增停止条件，」。

**Architecture:** 先改单点文字（description、第 4 节职责边界），再改第 5 节结构（新增通用规则小节、三节条目改为引用、删两条职责清单）；最后全文核对、跑链接与仓库检查、按 skill-judge 复查，并补 `plan.md` 的阶段 4.1 完成记录。

**Tech Stack:** Markdown（`SKILL.md`）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/coding-workflow-term-adr/stages/stage-design-4.1.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `plugin/skills/coding-workflow/SKILL.md` 与 `.scratch/coding-workflow-term-adr/plan.md`（Task 5）；不改 `references/`、`docs/agents/domain.md`、常驻规则、`evals/`、`checks/`、旧记录。
- description 整行替换为 `description: "当用户要按流程开发一个需求时使用；不适用于单点事实问答、资料检索整理、一次性命令、没有交付物的讨论。"`，原有内容全部删掉，只留这一句。
- 逐处文字照 `stages/stage-design-4.1.md`「逐处改动」的原文写入；除改动点外，其它文字不动；`SKILL.md:109`、`123` 两处原有向后引用不改。
- `### 各阶段通用规则` 节首写「本小节只适用于架构设计、高层设计、开发三节。」；第 2、3 条带「（阶段 1、2）」；第 3 条保留「不调用 `mattpocock-skills:domain-modeling`」。
- 第 5 节两节删掉第 9 条「职责清单」后，前面条目编号不变（架构设计 1–8、高层设计 1–8、开发 1–10、通用规则 1–3）。
- 不抬版本号（两处保持 1.46.2）。
- 本次改动是 Markdown 文档，不涉及代码，没有适用的 `language-idioms` 条目，不引用语言判据。

## Review Focus

- description 仍保留原句（「主持一个需求……」「触发方式：/coding-workflow。」）或漏了「不适用于」四项中的一项：必须整行只有 `description: "当用户要按流程开发一个需求时使用；不适用于单点事实问答、资料检索整理、一次性命令、没有交付物的讨论。"`。
- `### 各阶段通用规则` 漏写节首限定句，或被读成也适用于测评、其它两节：节首必须有「本小节只适用于架构设计、高层设计、开发三节。」。
- 共享状态规则里仍写「按架构层职责」或「按高层设计层职责」分别列举：必须写「按本层职责逐项看（职责边界见第 4 节写 `plan.md` 一条）」，两层职责只在第 4 节定义一次。
- 合并规则时丢掉差异：架构设计、高层设计的第 3 条保留「冻结前做」，开发第 4 条保留「在 `superpowers:writing-plans` 之前做」；不适用条目各自写明结论文档名 `architecture-design.md` / `high-level-design.md`。
- 遗留句没删干净或误删：「见本节开头」「不新增停止条件」「不通过 Skill 工具发起」「不产出 `stages/stage-design-1.md`」「不产出 `stages/stage-design-2.md`」「职责清单」都应为 0 处；`SKILL.md:109`、`123` 的「按第 5 节架构设计段、高层设计段」两处保留。
- 改到 4 条以外的文件或版本号：`git diff --name-only` 只应有 `SKILL.md` 与流程文档；版本号保持 1.46.2。

---

### Task 1: description 整行替换

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 3 行）

**Interfaces:**
- Consumes: `stages/stage-design-4.1.md`「逐处改动」第 1 节。
- Produces: 新的 description 行；Task 4 的核对依赖它。

- [ ] **Step 1: 整行替换第 3 行**

用 Edit 把第 3 行整行替换为：

```text
description: "当用户要按流程开发一个需求时使用；不适用于单点事实问答、资料检索整理、一次性命令、没有交付物的讨论。"
```

原有「主持一个需求从需求到实施的完整开发流程……」「mattpocock-skills:wayfinder 由用户自己输入……」「六门编码指导技能……」「缺输入向用户提问……」「触发方式：/coding-workflow。」全部删掉，不保留任何其它句子。

- [ ] **Step 2: 核对 description 只剩一句**

Run: `sed -n '3p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: 恰好一行，输出为 `description: "当用户要按流程开发一个需求时使用；不适用于单点事实问答、资料检索整理、一次性命令、没有交付物的讨论。"`。

Run: `grep -c '主持一个需求从需求到实施的完整开发流程\|六门编码指导技能各自的写法与判据不在这门里\|触发方式：/coding-workflow' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `0`（退出码 1）。

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/coding-workflow/SKILL.md
git -C C:/Study/shared-skills commit -m "docs(coding-workflow): description 改为只写什么时候用与边界" -- plugin/skills/coding-workflow/SKILL.md
```

### Task 2: 第 4 节「写 `plan.md`」写入各层职责边界

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 4 节「写 `plan.md`」一条，原第 123 行）

**Interfaces:**
- Consumes: `stages/stage-design-4.1.md`「逐处改动」第 2 节。
- Produces: 第 4 节里的「各层职责边界：……」一句；Task 3 共享状态规则的「职责边界见第 4 节写 `plan.md` 一条」依赖它。

- [ ] **Step 1: 插入各层职责边界定义**

在该段「……（一份设计文档、一份实施计划、一次评审）。」之后、「拆阶段时同时按各层职责边界判断阶段 1、阶段 2 是否适用：」之前，插入一句：

```text
各层职责边界：架构层是系统边界、模块划分、依赖方向、变化范围、技术与部署约束；高层设计层是跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。
```

- [ ] **Step 2: 核对定义位置与原有引用**

Run: `grep -n '各层职责边界：架构层是' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: 恰好 1 行命中，位于第 123 行的那一段；该句前有「（一份设计文档、一份实施计划、一次评审）。」，后有「拆阶段时同时按各层职责边界判断阶段 1、阶段 2 是否适用：」。

Run: `grep -c '按第 5 节架构设计段、高层设计段' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `2`（第 4 节第 6 条的缺口回退一处、写 `plan.md` 一条一处，均未改动）。

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/coding-workflow/SKILL.md
git -C C:/Study/shared-skills commit -m "docs(coding-workflow): 写 plan.md 一条就地定义各层职责边界" -- plugin/skills/coding-workflow/SKILL.md
```

### Task 3: 第 5 节新增 `### 各阶段通用规则` 并改写三节

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 5 节，原第 137–178 行）

**Interfaces:**
- Consumes: `stages/stage-design-4.1.md`「逐处改动」第 3–6 节；Task 2 写在第 4 节的职责边界定义。
- Produces: `### 各阶段通用规则`（3 条）；架构设计、高层设计（各 1–8 条）、开发（1–10 条）的引用改写；Task 4 的核对依赖它。

- [ ] **Step 1: 删除原第 141 行的技术检查段**

删除第 5 节开头两段中的第二段整段：

```text
技术检查借用 `superpowers:brainstorming` 的 builder check 步骤：派一个子代理，按该技能的说明做检查。
```

- [ ] **Step 2: 在 `### 架构设计` 之前插入 `### 各阶段通用规则`**

与上一段（六门编码指导技能那一段）之间空一行，插入：

```markdown
### 各阶段通用规则

本小节只适用于架构设计、高层设计、开发三节。

1. 技术检查：借用 `superpowers:brainstorming` 的 builder check 步骤，派一个子代理，按该技能的说明做检查；把四门技能的判据作额外输入——`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design` 按当前阶段给本层判据，`shared-skills:language-idioms` 给语言判据；不新增流程节点，不新增审查技能（技术检查用 brainstorming 自带的 builder check，不另设环节或技能）。问题按意见的意图修：修完的标准是缺陷不再存在、判据要求的性质成立；意见要定的事项本轮定掉；修完逐条重问意见、逐处核对改动牵动的地方；不另存审查报告，不建 `reviews/` 目录。
2. 状态（阶段 1、2）：Status 每次只填一个值；`draft` 表示正在写、修改，或技术检查与用户核对未完成；`frozen` 表示技术检查通过且用户批准。两项都完成才能冻结；缺一项保持 `draft` 并说明缺哪项。用户要求跳过检查或批准、要求冻结内容修改后仍保持 `frozen`、或要求跳过退回 `draft` 时都不能照做；后两个情形先把 `Status` 改回 `draft`，再说明要重走技术检查与用户批准。冻结内容要改，退回 `draft` 重走；需求变更影响已冻结的文档时，按本层职责逐项看（职责边界见第 4 节写 `plan.md` 一条），任意一项可能变化即判受影响，拿不准按受影响处理；受影响的文档退回 `draft`，重新走技术检查与用户批准。不加版本标记。
3. 不适用（阶段 1、2）：拆 `plan.md` 时判断，判断与依据写进该阶段「目的」，用户确认；按模板的「不适用模板」写本层结论文档，写前读该节，不在这里抄表格与维度；`Status` 照两态走 `draft` → `frozen`，用户确认后冻结，不要求技术检查；仍是 `plan.md` 里有编号的阶段，不删号；拿不准判适用；不跑开发阶段的设计流程与实施计划流程、不派 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行。
```

- [ ] **Step 3: 改写架构设计节（原第 143–153 行）**

第 1 条整条改为（删掉原尾句「；不通过 Skill 工具发起开发阶段的设计流程与实施计划流程，不产出 `stages/stage-design-1.md` 与对应实施计划」）：

```text
1. 适用时由当前会话按 `shared-skills:architecture-design` 的模板与判据写 `architecture-design.md`，写前读模板。
```

第 2 条不变。第 3、4、6 条整条分别改为：

```text
3. 技术检查：冻结前做，照「各阶段通用规则」第 1 条。
```

```text
4. 状态：照「各阶段通用规则」第 2 条。
```

```text
6. 不适用：照「各阶段通用规则」第 3 条，结论文档写 `architecture-design.md`。
```

第 5 条不变；第 7、8 条不变，编号仍为 7、8。删掉第 9 条整条：

```text
9. 职责清单：系统边界、模块划分、依赖方向、变化范围、技术与部署约束。
```

- [ ] **Step 4: 改写高层设计节（原第 155–165 行）**

第 1 条整条改为（删掉原尾句「；不通过 Skill 工具发起开发阶段的设计流程与实施计划流程，不产出 `stages/stage-design-2.md` 与对应实施计划」）：

```text
1. 适用时由当前会话按 `shared-skills:high-level-design` 的模板与判据写 `high-level-design.md`，写前读模板。
```

第 2 条不变。第 3、4、6 条整条分别改为：

```text
3. 技术检查：冻结前做，照「各阶段通用规则」第 1 条。
```

```text
4. 状态：照「各阶段通用规则」第 2 条。
```

```text
6. 不适用：照「各阶段通用规则」第 3 条，结论文档写 `high-level-design.md`。
```

第 5 条不变；第 7、8 条不变，编号仍为 7、8。删掉第 9 条整条：

```text
9. 职责清单：跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。
```

- [ ] **Step 5: 改写开发节（原第 167–178 行）**

第 1–3 条不变。第 4 条整条改为：

```text
4. 技术检查：在 `superpowers:writing-plans` 之前做，照「各阶段通用规则」第 1 条。
```

第 5–7 条不变。第 8 条删掉「不新增停止条件，」，整条开头改为（从「七项判据是」到句末原文不动）：

```text
8. 实现中发现设计缺陷：按 `superpowers:executing-plans` 与 `superpowers:subagent-driven-development` 原文处理。七项判据是公开接口、模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、状态转换，在 `Ruling:` 里写明改了哪一项，并据此判断是否已到执行技能的停止条件；停下后改设计、重新检查（builder check）、用户批准、更新实施计划、继续。
```

第 9、10 条不变，编号仍为 1–10。

- [ ] **Step 6: 核对第 5 节结构、引用与残留词**

Run: `grep -n '各阶段通用规则' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: 8 行命中：小节标题 1 行；架构设计第 3、4、6 条 3 行；高层设计第 3、4、6 条 3 行；开发第 4 条 1 行。

Run: `grep -c '本小节只适用于架构设计、高层设计、开发三节。' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `1`。

Run: `grep -c '不新增审查技能（技术检查用 brainstorming 自带的 builder check，不另设环节或技能）' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `1`。

Run: `grep -c '按本层职责逐项看（职责边界见第 4 节写 `plan.md` 一条）' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `1`。

Run: `grep -c '技术检查：冻结前做，照「各阶段通用规则」第 1 条。' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `2`（架构设计、高层设计各 1 条）。

Run: `grep -c '技术检查：在 `superpowers:writing-plans` 之前做，照「各阶段通用规则」第 1 条。' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `1`（开发）。

Run: `grep -c '不适用：照「各阶段通用规则」第 3 条，结论文档写 `architecture-design.md`。' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `1`。

Run: `grep -c '不适用：照「各阶段通用规则」第 3 条，结论文档写 `high-level-design.md`。' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `1`。

Run: `grep -c '见本节开头\|不新增停止条件\|不通过 Skill 工具发起\|不产出 `stages/stage-design-1.md`\|不产出 `stages/stage-design-2.md`\|职责清单' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `0`（退出码 1）。

Run: `sed -n '/^### 各阶段通用规则/,/^### 架构设计/p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md | grep -c '^[0-9]\+\. '`

Expected: `3`。

Run: `sed -n '/^### 架构设计/,/^### 高层设计/p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md | grep -c '^[0-9]\+\. '`

Expected: `8`。

Run: `sed -n '/^### 高层设计/,/^### 开发/p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md | grep -c '^[0-9]\+\. '`

Expected: `8`。

Run: `sed -n '/^### 开发/,/^### 测评/p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md | grep -c '^[0-9]\+\. '`

Expected: `10`。

Run: `grep -c '按第 5 节架构设计段、高层设计段' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `2`。

- [ ] **Step 7: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/coding-workflow/SKILL.md
git -C C:/Study/shared-skills commit -m "docs(coding-workflow): 第 5 节公共规则并入各阶段通用规则并精简三节条目" -- plugin/skills/coding-workflow/SKILL.md
```

### Task 4: 全文核对、仓库检查与 skill-judge 复查

**Files:**
- 只检查，不改 `SKILL.md`（发现问题时回到 Task 1–3 修）。

**Interfaces:**
- Consumes: Task 1–3 完成后的工作区。
- Produces: 检查结果；Task 5 的完成记录依赖它。

- [ ] **Step 1: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`

Expected: 无坏链，退出码 0。

- [ ] **Step 2: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh --changed`

Expected: 全部通过，退出码 0。

- [ ] **Step 3: 核对版本号未变**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`

Expected: 两处均为 `"version": "1.46.2"`。

- [ ] **Step 4: 确认改动只在允许的文件**

Run: `git -C C:/Study/shared-skills status --short`

Expected: `plugin/skills/coding-workflow/SKILL.md` 的改动已在 Task 1–3 提交；未提交改动只可能在 `.scratch/coding-workflow-term-adr/` 下的流程文档。

Run: `git -C C:/Study/shared-skills diff --stat HEAD~3 HEAD`

Expected: 只涉及 `plugin/skills/coding-workflow/SKILL.md`（三次 Task 提交）与 `.scratch/coding-workflow-term-adr/` 流程文档（若已提交）；不含 `references/`、`docs/agents/domain.md`、`evals/`、`checks/`、版本号文件。

- [ ] **Step 5: 按 skill-judge 判据复查**

读 `plugin/skills/skill-judge/SKILL.md`，按七组判据复查 `plugin/skills/coding-workflow/`。Expected: 交付前复查列出的 4 条旧问题不再成立（description 有「什么时候用」与边界；遗留禁令已删、三处技术检查有原因；技术检查、状态、不适用公共规则只写在 `### 各阶段通用规则`、三节只引用并保留差异；职责清单只在第 4 节写 `plan.md` 一条、第 5 节无「职责清单」条目），本次新引入的问题为 0。

### Task 5: 补 `plan.md` 的阶段 4.1 完成记录

**Files:**
- Modify: `.scratch/coding-workflow-term-adr/plan.md`（阶段 4.1 小节）

**Interfaces:**
- Consumes: Task 1–3 的提交号；Task 4 的检查结果。
- Produces: `plan.md` 阶段 4.1 标题带「（已完成）」与完成记录；阶段 4.1 目的与关键实现点里的 description 措辞更正为「只写什么时候用与边界」。

- [ ] **Step 1: 同步 description 措辞**

把阶段 4.1 小节「目的」里的「description 补什么时候用与边界」与「关键实现点」里的「description 只补「什么时候用」与边界」改成「description 只写「什么时候用」与边界」。

- [ ] **Step 2: 标题补「（已完成）」与完成记录**

阶段 4.1 标题改为「### 阶段 4.1：修复 4 条旧 skill-judge 问题（已完成）」，标题下加引用块：

```markdown
> 完成记录：提交 <Task 1–3 的提交号>；`plugin/skills/coding-workflow/SKILL.md` 按决策票《交付前复查 4 条旧问题的修法》改 description（只写什么时候用与边界）、第 4 节职责边界、第 5 节 `### 各阶段通用规则` 与三节条目；按 skill-judge 复查 4 条旧问题不再成立、新引入问题为 0；`check_links.py` 无坏链，`bash checks/verify.sh --changed` 通过；版本号保持 1.46.2。
```

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add .scratch/coding-workflow-term-adr/plan.md
git -C C:/Study/shared-skills commit -m "docs(coding-workflow): 补齐阶段 4.1 的计划完成记录与提交号" -- .scratch/coding-workflow-term-adr/plan.md
```
