# 阶段 5 技能正文的引用定位与去重复 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按票 02 改三处 builder check 引用的定位，按票 03 删第 6 节产物表并压缩第 5 节三段重复措辞，只改 `plugin/skills/coding-workflow/SKILL.md` 的文字。

**Architecture:** 改动按 `SKILL.md` 原有章节落：第 5 节导语后加一句说明，三处技术检查引用它；第 6 节删表、树行带上表里独有的指引；技术检查、状态、不适用三段逐节压缩，规则要点不删。全是 Markdown 文字，不改代码、测试与评测配置。

**Tech Stack:** Markdown、Bash、Claude Code 插件。

**Spec:** `.scratch/coding-workflow-skill-judge/stages/stage-design-5.md`

## Global Constraints

- 本计划不改版本号：版本号当前 1.45.18，阶段 6 抬到 1.45.19。
- 不改第 1–4 节、frontmatter；不改第 6 节产物树的文件清单与路径。
- 不改第 5 节各条的流程语义（做什么、什么时候做、判据来源）；压缩只删修饰词与解释性重复，规则要点一个不少。
- 技术检查引用处不出现文件路径与文件名；开发第 1 条的 `builder-check-prompt.md` 是有意保留的反例，不改。
- 正文中文、平白；术语照既有：builder check、技术检查、产物树、产出者。
- 本批不自动提交；提交与否由用户决定。
- 阶段 6 的交付前复查与版本号不在本计划内。

## Review Focus

- 压缩时删掉规则要点：对照设计文档「逐处改动」第 6 条的要点清单逐条查，压缩后每段仍能 grep 到全部要点。
- 三处技术检查引用仍给文件名：除开发第 1 条的反例外，全文不应再有 `builder-check-prompt.md`。
- 删表后 `plan.md` 树行丢掉格式与骨架指引：`references/plan.md` 在全文只剩这一处，丢了模型写 `plan.md` 时不会去读骨架。
- 「上表位置」的指代没改顺，或树下列表还指向已删除的表。
- 说明句放错位置：应在第 5 节导语段之后、`### 架构设计` 之前，三处引用才看得到。

---

### Task 1: 第 5 节开头说明句与三处引用

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: 无。
- Produces: 第 5 节导语后的说明句；架构设计第 2 条、高层设计第 2 条、开发第 3 条的「（见本节开头）」引用。Task 3 在此基础上压缩。

- [ ] **Step 1: 定位锚点**

Run:
```bash
grep -n "六门编码指导技能" plugin/skills/coding-workflow/SKILL.md
grep -n "技术检查：冻结前用 builder check 子代理（读" plugin/skills/coding-workflow/SKILL.md
grep -n "技术检查：在 \`superpowers:writing-plans\` 之前做" plugin/skills/coding-workflow/SKILL.md
```
Expected: 第一、三条各命中一行；第二条命中两行（架构设计、高层设计）。

- [ ] **Step 2: 导语段之后加说明句**

在「六门编码指导技能（……）在需求环节与设计阶段被使用，各自的写法与判据按技能文档执行，不在这里重复。」这段之后、`### 架构设计` 之前，另起一行加：

```markdown
技术检查借用 `superpowers:brainstorming` 的 builder check 步骤：派一个子代理，按该技能的说明做检查。
```

- [ ] **Step 3: 三处引用改写**

架构设计第 2 条、高层设计第 2 条（两条相同，可一次全部替换）：

```text
技术检查：冻结前用 builder check 子代理（读 `builder-check-prompt.md`），把四门技能的判据作额外输入——
```
改为：
```text
技术检查：冻结前用 `superpowers:brainstorming` 的 builder check 步骤（见本节开头），把四门技能的判据作额外输入——
```

开发第 3 条：

```text
技术检查：在 `superpowers:writing-plans` 之前做，用 `superpowers:brainstorming` 的 builder check 子代理（读 `builder-check-prompt.md`），把四门技能的判据作额外输入——
```
改为：
```text
技术检查：在 `superpowers:writing-plans` 之前做，用 `superpowers:brainstorming` 的 builder check 步骤（见本节开头），把四门技能的判据作额外输入——
```

- [ ] **Step 4: 改后验证**

Run:
```bash
grep -n "技术检查借用" plugin/skills/coding-workflow/SKILL.md
grep -c "builder check 步骤（见本节开头）" plugin/skills/coding-workflow/SKILL.md
grep -n "builder-check-prompt.md" plugin/skills/coding-workflow/SKILL.md
```
Expected: 第一条命中一行；第二条计数为 3；第三条只剩开发第 1 条一处（「只读技能目录下的 `SKILL.md` 或 `builder-check-prompt.md`、照着它的产出格式写，都不算发起了技能」），这是有意保留的反例，不改。随后 Read 第 5 节开头，确认说明句紧跟在导语段之后、`### 架构设计` 之前。

- [ ] **Step 5: 不提交**

本批不自动提交。

---

### Task 2: 第 6 节删产物表与树行补指引

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: 无。
- Produces: 只有产物树的第 6 节；`plan.md` 树行含格式与骨架指引。

- [ ] **Step 1: 定位锚点**

Run:
```bash
grep -n "| 产物 | 产出者 | 说明 |" plugin/skills/coding-workflow/SKILL.md
grep -n "├── plan.md" plugin/skills/coding-workflow/SKILL.md
grep -n "上表位置" plugin/skills/coding-workflow/SKILL.md
```
Expected: 各命中一行；表从表头行到「测评设计文档」行为止。

- [ ] **Step 2: 删产物表整块**

删掉从 `| 产物 | 产出者 | 说明 |` 表头到「测评设计文档」那一行（含分隔行与表内各行），保留树代码块与下方列表之间的一个空行。

- [ ] **Step 3: `plan.md` 树行补上表里独有的指引**

`plan.md` 树行由一行改为折行两行：

```text
├── plan.md                   本技能：阶段计划，按设计依赖排好的阶段；
│                             格式见第 4 节写 `plan.md` 一条，骨架见 `references/plan.md`，写之前读它
```

对齐照本树现有折行写法（如 `nonfunctional-requirements.md` 行）。

- [ ] **Step 4: 改顺「上表位置」**

「本流程的设计文档与实施计划放上表位置，不放第三方技能的默认目录。」改为：

```markdown
- 本流程的设计文档与实施计划放上面的产物树位置，不放第三方技能的默认目录。
```

- [ ] **Step 5: 改后验证**

Run:
```bash
grep -n "| 产物 |" plugin/skills/coding-workflow/SKILL.md || echo "no table"
grep -n "上表位置" plugin/skills/coding-workflow/SKILL.md || echo "no stale reference"
grep -n "references/plan.md" plugin/skills/coding-workflow/SKILL.md
```
Expected: 前两条输出 `no table` 与 `no stale reference`；第三条命中一行（`plan.md` 树行）。随后 Read 第 6 节，确认树完整、各树行都带产出者、列表接在树后、表格前后没有残缺行。

- [ ] **Step 6: 不提交**

本批不自动提交。

---

### Task 3: 技术检查三段压缩

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: Task 1 的三处引用写法（`superpowers:brainstorming` 的 builder check 步骤（见本节开头））。
- Produces: 压缩后的架构设计第 2 条、高层设计第 2 条、开发第 3 条。

- [ ] **Step 1: 读三段原文**

Read `plugin/skills/coding-workflow/SKILL.md` 中「### 架构设计」「### 高层设计」「### 开发」三节的技术检查条（以「技术检查：」开头的条目）。

- [ ] **Step 2: 逐段压缩**

原则：只删修饰词与解释性重复（如「检查发现的」这类胶水词、用反例解释标准的句子），规则要点一个不少，三处都写全，不改成跨节指向。三段共同保留的要点：

- 时点：架构设计、高层设计是「冻结前」，开发是「在 `superpowers:writing-plans` 之前做」。
- 四门技能的判据作额外输入，按当前阶段给本层判据。
- 修完的标准：缺陷不再存在、判据要求的性质成立。
- 意见要定的事项本轮定掉。
- 修完逐条重问意见、逐处核对改动牵动的地方。
- 不另存审查报告，不建 `reviews/` 目录。
- 不新增流程节点，不新增审查技能。

本层差异保留：架构层与高层层的职责词在各自段里不混用。

- [ ] **Step 3: 改后验证**

Run:
```bash
grep -c "四门技能的判据作额外输入" plugin/skills/coding-workflow/SKILL.md
grep -c "意见要定的事项本轮定掉" plugin/skills/coding-workflow/SKILL.md
grep -c "修完逐条重问意见" plugin/skills/coding-workflow/SKILL.md
grep -c "不另存审查报告" plugin/skills/coding-workflow/SKILL.md
grep -c "不新增流程节点" plugin/skills/coding-workflow/SKILL.md
grep -c "builder check 步骤（见本节开头）" plugin/skills/coding-workflow/SKILL.md
```
Expected: 前五条计数都是 3；第六条计数为 3。随后 Read 三段，确认时点各自的写法没变、本层职责词没混用。

- [ ] **Step 4: 不提交**

本批不自动提交。

---

### Task 4: 状态两段压缩

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: 无。
- Produces: 压缩后的架构设计第 3 条、高层设计第 3 条。

- [ ] **Step 1: 读两段原文**

Read `plugin/skills/coding-workflow/SKILL.md` 中架构设计、高层设计两节以「状态：」开头的条目。

- [ ] **Step 2: 逐段压缩**

原则同 Task 3：只删修饰词与解释性重复，两处都写全。两段共同保留的要点：

- 两态含义：`draft` 表示正在写、修改，或技术检查与用户核对未完成；`frozen` 表示技术检查通过且用户批准。
- 两项都完成才能冻结；缺一项保持 `draft` 并说明缺哪项。
- 用户要求跳过检查或批准时不能照做。
- 要求冻结内容修改后仍保持 `frozen`、或跳过退回 `draft` 时不能照做，先把 `Status` 改回 `draft`，再说明要重走技术检查与用户批准。
- 冻结内容要改，退回 `draft` 重走。
- 需求变更影响已冻结文档时按本层职责逐项看，任意一项可能变化即判受影响，拿不准按受影响处理；受影响文档退回 `draft`。
- 不加版本标记。

本层差异保留：架构层逐项看「系统边界、模块划分、依赖方向、变化范围、技术与部署约束」；高层层逐项看「跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界」。

- [ ] **Step 3: 改后验证**

Run:
```bash
grep -c "两项都完成才能冻结" plugin/skills/coding-workflow/SKILL.md
grep -c "跳过检查或批准时不能照做" plugin/skills/coding-workflow/SKILL.md
grep -c "冻结内容要改，退回 \`draft\`" plugin/skills/coding-workflow/SKILL.md
grep -c "拿不准按受影响处理" plugin/skills/coding-workflow/SKILL.md
grep -c "不加版本标记" plugin/skills/coding-workflow/SKILL.md
grep -c "系统边界、模块划分、依赖方向、变化范围、技术与部署约束" plugin/skills/coding-workflow/SKILL.md
grep -c "跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界" plugin/skills/coding-workflow/SKILL.md
```
Expected: 前五条计数都是 2；后两条都是 2（状态条与职责清单条各一次，均不改）。随后 Read 两段，确认状态规则无遗漏。

- [ ] **Step 4: 不提交**

本批不自动提交。

---

### Task 5: 不适用两段压缩

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: 无。
- Produces: 压缩后的架构设计第 5 条、高层设计第 5 条。

- [ ] **Step 1: 读两段原文**

Read `plugin/skills/coding-workflow/SKILL.md` 中架构设计、高层设计两节以「不适用：」开头的条目。

- [ ] **Step 2: 逐段压缩**

原则同 Task 3：只删修饰词与解释性重复（如「结论文档不是设计，没有设计内容可供检查或落地」这类解释），两处都写全。两段共同保留的要点：

- 拆 `plan.md` 时判断，判断与依据写进该阶段「目的」，用户确认。
- 按模板的「不适用模板」写结论文档，写前读该节，不在这里抄表格与维度。
- `Status` 照两态走 `draft` → `frozen`，用户确认后冻结，不要求技术检查。
- 仍是 `plan.md` 里有编号的阶段，不删号。
- 拿不准判适用。
- 不跑开发阶段的设计流程与实施计划流程、不派 builder check、不执行。

本层差异保留：架构设计条写 `architecture-design.md`，高层设计条写 `high-level-design.md`。

- [ ] **Step 3: 改后验证**

Run:
```bash
grep -c "拆 \`plan.md\` 时判断" plugin/skills/coding-workflow/SKILL.md
grep -c "不适用模板" plugin/skills/coding-workflow/SKILL.md
grep -c "不删号" plugin/skills/coding-workflow/SKILL.md
grep -c "拿不准判适用" plugin/skills/coding-workflow/SKILL.md
grep -c "不派 builder check" plugin/skills/coding-workflow/SKILL.md
```
Expected: 各计数都是 2（「不适用模板」若流程图或其它节也提到会大于 2，按 Read 结果核对，两段内必须各有一处）。随后 Read 两段，确认要点无遗漏、文件名各对。

- [ ] **Step 4: 不提交**

本批不自动提交。

---

### Task 6: 整节核对

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（只核对，不改）

**Interfaces:**
- Consumes: Task 1–5 的全部改动。
- Produces: 设计文档判据 10 自检第 5 步的核对结果。

- [ ] **Step 1: 按设计自检项逐条查**

Run:
```bash
grep -n 'builder-check-prompt.md' plugin/skills/coding-workflow/SKILL.md
grep -c "四门技能的判据作额外输入" plugin/skills/coding-workflow/SKILL.md
grep -c "不另存审查报告" plugin/skills/coding-workflow/SKILL.md
grep -c "两项都完成才能冻结" plugin/skills/coding-workflow/SKILL.md
grep -c "拿不准判适用" plugin/skills/coding-workflow/SKILL.md
grep -n "| 产物 |" plugin/skills/coding-workflow/SKILL.md || echo "no table"
grep -n "骨架见 \`references/plan.md\`" plugin/skills/coding-workflow/SKILL.md
```
Expected: 第一条只剩开发第 1 条一处；第二、三条计数都是 3；第四、五条计数都是 2；第六条输出 `no table`；第七条命中一行。

- [ ] **Step 2: 通读第 5、6 节**

Read 第 5 节与第 6 节全文，对照设计文档「逐处改动」第 1–6 条与三段要点清单，逐条勾对：说明句位置、三处引用、产物表删除、`plan.md` 树行、三段要点齐全且本层差异保留。

- [ ] **Step 3: 不提交**

本批不自动提交；提交由用户决定。