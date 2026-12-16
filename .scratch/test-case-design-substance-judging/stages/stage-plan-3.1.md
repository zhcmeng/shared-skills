# 阶段 3.1 改技能规则与方案说明 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把宽版判据原则写进 `test-case-design` 技能三处与方案说明一句，核对版本号 `1.45.16`，跑仓库校验。

**Architecture:** 先改技能正文 `SKILL.md` 第 6 步与 `文档模板.md` 第四节两处，再补 `方案说明.md` 一句，最后核对两处版本号并跑 `bash checks/verify.sh --changed`。改动都是 Markdown 文字，不改代码、测试与评测配置。

**Tech Stack:** Markdown、Bash、Claude Code 插件。

**Spec:** `.scratch/test-case-design-substance-judging/stages/stage-design-3.1.md`

## Global Constraints

- 版本号两批共用 `1.45.16`；本批核对 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处，不改这两个文件。
- 本批不自动提交；提交与否由用户决定。
- 正文中文、平白；术语照技能既有叫法（判据、预期结果、判据落在哪一层、测试项、测试依据）。
- 不改 `SKILL.md` 第 4 步、`references/流程.md` 第四节、`references/文档示例.md`。
- 不在 `tests/test-case-design/` 新增断言。
- 不改 `evals/coding-workflow-rules/`、`plugin/skills/coding-workflow/`、已安装副本。
- 实施后 `bash checks/verify.sh --changed` 必须通过。

## Review Focus

- 新规则写成「禁止判回复」的一刀切：技能要求「向用户说明/报告/询问」时，回复内容就是交付物；改完后要能读出例外。
- 新段落与现有「翻得成」「翻得回依据」「数要算过」三条混在一起或互相矛盾：四件事必须并列、各自独立可读。
- 判层栏补语与「落在输出上」「要读执行过程」两个现有定义重复或冲突：补语只补「回复文字不算落点」，不改两个取值的定义。
- 方案说明的补语复制了主规则全文：只写一句并指向主规则。
- 版本号文件被误改：本批不改这两个文件。

---

### Task 1: SKILL.md 第 6 步加自检段

**Files:**
- Modify: `plugin/skills/test-case-design/SKILL.md`

**Interfaces:**
- Consumes: 无。
- Produces: 第 6 步自检的第二段规则文字，供 Task 2、3 的补语指向；阶段 3.2 的测评用例核对其行为。

- [ ] **Step 1: 定位插入点，确认现状**

Run:
```bash
grep -n "判据落在「要读执行过程」那一层的用例" plugin/skills/test-case-design/SKILL.md
grep -n "「输入」栏写的是用户会说的那句话的用例" plugin/skills/test-case-design/SKILL.md
grep -c "回复" plugin/skills/test-case-design/SKILL.md
```
Expected: 前两条各命中一行；第三条输出 `0`（技能正文现状没有「回复」二字）。

- [ ] **Step 2: 在两段之间插入新段**

在「判据落在『要读执行过程』那一层的用例……」那段之后、「『输入』栏写的是用户会说的那句话的用例……」那段之前，插入：

```markdown
**判据要判被测技能要求的那件事有没有做到，不要求被测回复里说出某句话。** 逐条用例问一遍：「这一条要求的是被测回复里说出某个词、某句话，还是它做没做到某件事？」要求回复措辞的，看技能要求的那件事有没有产物形态——工作区里文档的状态与内容、会话记录里的工具调用、生成的文档；有就改成判产物，回复有没有复述不影响判定。技能本身要求的就是「向用户说明」「向用户报告」「向用户询问」时，回复内容就是交付物，照判；判据写成「产物 X 成立，或回复里明确说明 Y」也可以，但不能只有回复这一条路径。
```

- [ ] **Step 3: 改后验证**

Run:
```bash
grep -n "不要求被测回复里说出某句话" plugin/skills/test-case-design/SKILL.md
grep -n "^## 第 [0-9]" plugin/skills/test-case-design/SKILL.md
```
Expected: 第一条命中新段；第二条列出 `## 第 0 步` 至 `## 第 7 步` 各节，节结构未变。

- [ ] **Step 4: 不提交**

本批不自动提交；不改版本号文件。

---

### Task 2: 文档模板.md 第四节两处

**Files:**
- Modify: `plugin/skills/test-case-design/references/文档模板.md`

**Interfaces:**
- Consumes: 无。
- Produces: 「预期结果」栏的第四条写法规矩与「判据落在哪一层」栏的补语，供 Task 3 的补语指向；阶段 3.2 的测评用例核对其行为。

- [ ] **Step 1: 定位两处锚点**

Run:
```bash
grep -n "写下的数要算过" plugin/skills/test-case-design/references/文档模板.md
grep -n "判据只核对判这条预期结果用得上的东西" plugin/skills/test-case-design/references/文档模板.md
```
Expected: 各命中一行，都在第四节。

- [ ] **Step 2: 在「预期结果」栏末尾加第四条写法规矩**

在「写下的数要算过」那一句之后、该列表项结束之前，追加：

```markdown
**第四条：判据要判被测技能要求的那件事有没有做到，不要求被测回复里说出某句话。** 逐条问一遍「这一条要求的是回复里说出某个词、某句话，还是它做没做到某件事」；要求回复措辞的，看这件事有没有产物形态——工作区里文档的状态与内容、会话记录里的工具调用、生成的文档——有就判产物，不要求复述。技能本身要求的就是「向用户说明／报告／询问」时，回复内容就是交付物，照判。判据可以写成「产物 X 成立，或回复里明确说明 Y」，但必须有产物路径，不能只有回复这一条路径。
```

- [ ] **Step 3: 在「判据落在哪一层」栏末尾补一句**

在该列表项现有文字之后追加：

```markdown
**两个取值都指行为与产物，回复里的措辞不算判据的落点**：`落在输出上` 看的是命令输出、退出码与盘上文件，`要读执行过程` 看的是工具调用与工作区改动，不是回复文字。
```

- [ ] **Step 4: 改后验证**

Run:
```bash
grep -n "第四条：判据要判被测技能要求的那件事" plugin/skills/test-case-design/references/文档模板.md
grep -n "回复里的措辞不算判据的落点" plugin/skills/test-case-design/references/文档模板.md
grep -c "^- \*\*" plugin/skills/test-case-design/references/文档模板.md
```
Expected: 前两条各命中一行；第三条输出与改前一致的列表项数（插入不新增列表项，`grep -c "^- \*\*"` 的数值与改前比较，没有增减）。

- [ ] **Step 5: 不提交**

本批不自动提交；不改版本号文件。

---

### Task 3: 方案说明.md 补一句

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`

**Interfaces:**
- Consumes: Task 1 与 Task 2 的主规则落点（`SKILL.md` 第 6 步、`文档模板.md` 第四节）。
- Produces: 方案说明第七节的一条补语，指向主规则。

- [ ] **Step 1: 定位锚点**

Run:
```bash
grep -n "判据不写出无关的核对动作" plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md
```
Expected: 命中一条，在第七节。

- [ ] **Step 2: 在该条之后新起一条**

在该列表项之后、「落成前逐条复核」那条之前，插入：

```markdown
- **判据不要求被测回复里出现某句话。** 判据判的是被测做没做到；技能要求的就是「向用户说明／报告／询问」时，回复内容才算交付物。写法见 `SKILL.md` 第 6 步与 `文档模板.md` 第四节的主规则。
```

- [ ] **Step 3: 改后验证**

Run:
```bash
grep -n "判据不要求被测回复里出现某句话" plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md
sed -n '/## 七、别让被测和判官做无关的事/,/## 八/p' plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md | grep -c "^- \*\*"
```
Expected: 第一条命中新条目；第二条输出比改前多 1（该节多一条列表项）。

- [ ] **Step 4: 不提交**

本批不自动提交；不改版本号文件。

---

### Task 4: 核对版本号与仓库校验

**Files:**
- 只读核对：`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`
- 只读运行：`bash checks/verify.sh --changed`

**Interfaces:**
- Consumes: Task 1–3 的改动。
- Produces: 校验结论，供阶段 3.2 开始前的基线使用。

- [ ] **Step 1: 核对两处版本号**

Run:
```bash
grep '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
```
Expected: 两处都是 `1.45.16`；文件未被本批修改（`git status --short` 里这两处的状态与动手前一致）。

- [ ] **Step 2: 跑仓库校验**

Run:
```bash
bash checks/verify.sh --changed
```
Expected: 全部模块通过，退出码 0；输出里包含 `90-test-case-design`（本次改动的技能目录被 watch）。

- [ ] **Step 3: 核对改动范围**

Run:
```bash
git status --short -- plugin/skills/test-case-design .claude-plugin plugin/.claude-plugin
```
Expected: 本批修改的三个文件为 `M`（`SKILL.md`、`references/文档模板.md`、`references/评测方案/skill-up/方案说明.md`）；版本号两处保持并行会话留下的 `M`，本批没有再次改动它们。

- [ ] **Step 4: 不提交**

本批不自动提交；把校验结果连同改动清单交给用户，由用户决定是否提交与提交哪些文件。