# 阶段 3 实施计划：在 coding-workflow 流程中增加术语与 ADR 维护

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按七张决策票改 `plugin/skills/coding-workflow/SKILL.md` 与旧记录两处：第 3 节总流程图四处调用行、第 4 节需求环节第 10 条、第 5 节架构设计/高层设计/开发各一条调用条目、第 6 节树外说明与读侧合并句、第 4 节总则的通用不可用规则，删掉 skill-judge 专有的两处不可用处理，并修订旧记录两处。

**Architecture:** 先改第 3 节总流程图（调用顺序的唯一来源），再按图改第 4–6 节正文与旧记录两处；最后全文核对关键词、跑链接检查与仓库检查。

**Tech Stack:** Markdown（`SKILL.md` 与旧记录文本）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/coding-workflow-term-adr/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `plugin/skills/coding-workflow/SKILL.md`、`.scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md`、`.scratch/coding-guidance-skills/map.md` 第 42 行；不改 `references/`、`docs/agents/domain.md`、常驻规则、`evals/`、`checks/`、旧 effort 的其它文件。
- 四处调用条目只写「通过 Skill 工具发起 `mattpocock-skills:domain-modeling`……按它的说明使用」；不写该技能的判据、触发条件、格式或产物路径（如 `GLOSSARY.md`、`docs/adr/`）。
- 逐处文字照 `stages/stage-design-3.md`「逐处改动」的原文写入；先改第 3 节总流程图，再按图改正文；图与正文用同一关键词 `mattpocock-skills:domain-modeling`；不新增校验脚本。
- 第 6 节产物树（`.scratch/<effort>/` 代码块，第 187–204 行）保持原样；不写多上下文细节。
- 本阶段不改版本号（阶段 4 抬 1.46.1 → 1.46.2）。
- 本次改动是 Markdown 文档，不涉及代码，没有适用的 `language-idioms` 条目，不引用语言判据。

## Review Focus

- 编号顺延改漏：架构设计、高层设计插入新第 2 条后编号是 1–9，开发插入新第 3 条后是 1–10；逐节检查无重复、无缺号。
- 「不适用」位置被错加了调用：第 3 节阶段 1、阶段 2 的「不适用」分支没有调用行；第 5 节两条「不适用」条目里写的是「不调用 `mattpocock-skills:domain-modeling`」。
- 第 4 节需求环节第 10 条的空行位置错：第 10 条紧跟第 9 条末项（不空行），之后空一行接「需求环节不派子代理：需求由用户核对意图。」。
- 第 6 节产物树被改：`git diff` 里产物树代码块没有任何增删。
- 旧记录改到别处：旧地图只有第 42 行行末多一个括注，issue 21 只有 `## Comments` 之后多一个列表项，`Status` 与旧 effort 三个历史文档未动。

---

### Task 1: 第 3 节总流程图四处加调用行

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 3 节总流程图，第 43、52、59、64 行附近）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 1 节 (a)–(d)；决策票 02 的 Answer。
- Produces: 第 3 节图里 4 行 `mattpocock-skills:domain-modeling` 调用行；Task 6 的全文核对依赖它。

- [ ] **Step 1: 需求环节块末尾加一行**

在「要定的方面照它的说明」（第 42 行）之后、`   ▼`（第 43 行）之前加一行：

```text
   │  术语与 ADR：两份需求文档写完后、判定完成条件前，通过 Skill 工具发起 mattpocock-skills:domain-modeling
```

- [ ] **Step 2: 阶段 1「适用」分支加一行**

在 `   │             → 写 architecture-design.md`（第 51 行）与 `   │             → builder check → 用户批准 → Status: frozen`（第 52 行）之间加一行：

```text
   │             → 通过 Skill 工具发起 mattpocock-skills:domain-modeling
```

- [ ] **Step 3: 阶段 2「适用」分支加一行**

在 `   │             → 写 high-level-design.md`（第 58 行）与 `   │             → builder check → 用户批准 → Status: frozen`（第 59 行）之间加同一行：

```text
   │             → 通过 Skill 工具发起 mattpocock-skills:domain-modeling
```

- [ ] **Step 4: 开发阶段加一行**

在 `   │     → 写 stages/stage-design-N.md`（第 63 行）与 `   │     → builder check → 用户批准`（第 64 行）之间加一行：

```text
   │     → 通过 Skill 工具发起 mattpocock-skills:domain-modeling
```

「不适用」分支不加；图下不加共同行。

- [ ] **Step 5: 核对图里恰好 4 处、位置正确**

Run: `grep -n "mattpocock-skills:domain-modeling" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: 恰好 4 行命中，都在第 3 节图内；「不适用」分支与图下没有命中。

- [ ] **Step 6: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/coding-workflow/SKILL.md
git -C C:/Study/shared-skills commit -m "docs(coding-workflow): 总流程图补术语与 ADR 四处调用行" -- plugin/skills/coding-workflow/SKILL.md
```

### Task 2: 第 4 节正文（总则通用规则、需求环节第 10 条、删 skill-judge 专有处理）

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 4 节：第 90 行后、第 110–112 行、第 130 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 2–5 节；决策票 01、06、07 的 Answer。
- Produces: 第 4 节总则的通用不可用规则、需求环节第 10 条、两处 skill-judge 专有处理的删除；Task 6 的全文核对依赖它。

- [ ] **Step 1: 第 4 节总则末尾加通用不可用规则**

在第 90 行总则段（以「……完成后回到发现缺口的节点。」结尾）之后空一行另起一段：

```text
本流程用到的任一技能不可用（缺失或文件不可读）时，直说哪个技能不可用及原因，停止这一步，不静默跳过。
```

改后这段与下一行 `**`mattpocock-skills:wayfinder`**` 之间空一行。

- [ ] **Step 2: 删掉第 9 条末尾的 skill-judge 不可用整段及其前面的空行**

把

```text
   - 不触发：只改技能包内 `README.md`、删除技能、非技能改动，都不读判据。

   判据读不到（skill-judge 技能缺失或文件不可读）时，直说原因，停止本次核对或复查这一步，不静默跳过；与技能包无关的改动照常推进，技能类需求在补做完成前不进入 `plan.md`、不交付，skill-judge 可用后补做。

需求环节不派子代理：需求由用户核对意图。
```

改为

```text
   - 不触发：只改技能包内 `README.md`、删除技能、非技能改动，都不读判据。

需求环节不派子代理：需求由用户核对意图。
```

- [ ] **Step 3: 在第 9 条末项之后直接加第 10 条**

在上一步留下的「   - 不触发：……都不读判据。」之后直接加一行（与第 9 条之间不空行）：

```text
10. **术语与 ADR**：两份需求文档写完后、判定完成条件（Status 转 `ready`）前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`，按它的说明使用。不留记录：设计文档与产物里不加字段、不建文件。
```

改后该段的结构是：第 9 条末项 → 第 10 条（紧接）→ 空行 → 第 91 行后的「需求环节不派子代理：需求由用户核对意图。」。

- [ ] **Step 4: 第 4 节交付前复查末尾删句**

第 130 行末尾的「问题清单在对话里出，不落盘；判据读不到时按第 9 条末尾处理。」改为「问题清单在对话里出，不落盘。」（分号及后面的句子删掉，分号改句号）。

- [ ] **Step 5: 核对删除干净、新增到位**

Run: `grep -n "判据读不到\|skill-judge 技能缺失\|本流程用到的任一技能不可用\|术语与 ADR" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: `判据读不到` 与 `skill-judge 技能缺失` 无命中；`本流程用到的任一技能不可用` 命中 1 处（第 4 节总则）；`术语与 ADR` 命中 2 处（第 3 节图 1 处、第 4 节第 10 条 1 处；第 5 节三处 Task 3 才加）。

- [ ] **Step 6: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/coding-workflow/SKILL.md
git -C C:/Study/shared-skills commit -m "docs(coding-workflow): 第 4 节补术语与 ADR 调用条目与通用不可用规则" -- plugin/skills/coding-workflow/SKILL.md
```

### Task 3: 第 5 节三处调用条目与「不适用」条目

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 5 节：架构设计第 140–147 行、高层设计第 151–158 行、开发第 162–170 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 6–8 节；决策票 01 的 Answer。
- Produces: 第 5 节架构设计、高层设计、开发各一条调用条目，原条目编号顺延；两条「不适用」条目加「不调用 `mattpocock-skills:domain-modeling`」；Task 6 的全文核对依赖它。

三处新增条目用同一段文字，只有开头的编号不同：

```text
术语与 ADR：写设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），按它的说明使用。调用引发的设计文档用词修改在进入技术检查前改完；技术检查通过、用户批准后不为此重走；之后若还要改设计文档，按各阶段现行的退回规则处理（阶段 1、2 退回 `draft` 重走技术检查与用户批准；开发阶段按既有规则重走检查与批准）。不留记录：设计文档与产物里不加字段、不建文件。
```

- [ ] **Step 1: 架构设计插入新第 2 条，原第 2–8 条顺延为第 3–9 条**

在第 1 条（第 140 行）之后、原第 2 条「技术检查」（第 141 行）之前插入：

```markdown
2. 术语与 ADR：写设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），按它的说明使用。调用引发的设计文档用词修改在进入技术检查前改完；技术检查通过、用户批准后不为此重走；之后若还要改设计文档，按各阶段现行的退回规则处理（阶段 1、2 退回 `draft` 重走技术检查与用户批准；开发阶段按既有规则重走检查与批准）。不留记录：设计文档与产物里不加字段、不建文件。
```

原第 2–8 条依次改成第 3–9 条（「技术检查」到「职责清单」）。

- [ ] **Step 2: 架构设计「不适用」条目（顺延后为第 6 条）加「不调用」**

把该条目里的

```text
不跑开发阶段的设计流程与实施计划流程、不派 builder check、不执行。
```

改为

```text
不跑开发阶段的设计流程与实施计划流程、不派 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行。
```

- [ ] **Step 3: 高层设计插入新第 2 条，原第 2–8 条顺延为第 3–9 条**

在第 1 条（第 151 行）之后、原第 2 条「技术检查」（第 152 行）之前插入与 Step 1 相同的第 2 条文字；原第 2–8 条依次改成第 3–9 条。

- [ ] **Step 4: 高层设计「不适用」条目（顺延后为第 6 条）加「不调用」**

同 Step 2，把该条目里的「不跑开发阶段的设计流程与实施计划流程、不派 builder check、不执行。」改为「不跑开发阶段的设计流程与实施计划流程、不派 builder check、不调用 `mattpocock-skills:domain-modeling`、不执行。」

- [ ] **Step 5: 开发插入新第 3 条，原第 3–9 条顺延为第 4–10 条**

在条目 2（第 163 行）之后、原条目 3「技术检查」（第 164 行）之前插入：

```markdown
3. 术语与 ADR：写设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），按它的说明使用。调用引发的设计文档用词修改在进入技术检查前改完；技术检查通过、用户批准后不为此重走；之后若还要改设计文档，按各阶段现行的退回规则处理（阶段 1、2 退回 `draft` 重走技术检查与用户批准；开发阶段按既有规则重走检查与批准）。不留记录：设计文档与产物里不加字段、不建文件。
```

原条目 3–9（「技术检查」到「谁写文档谁维护状态」）依次改成条目 4–10。

- [ ] **Step 6: 核对三处条目与编号**

Run: `sed -n '/^### 架构设计/,/^### 测评/p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md | grep "^[0-9]"`

Expected: 依次出现架构设计 1–9、高层设计 1–9、开发 1–10 共 28 个编号条目，编号连续无重复；架构设计、高层设计的第 2 条与开发的第 3 条都是「术语与 ADR：……」且文字相同（编号除外）；架构设计、高层设计的第 6 条「不适用」含「不调用 `mattpocock-skills:domain-modeling`」。

- [ ] **Step 7: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/coding-workflow/SKILL.md
git -C C:/Study/shared-skills commit -m "docs(coding-workflow): 第 5 节三处补术语与 ADR 调用条目并顺延编号" -- plugin/skills/coding-workflow/SKILL.md
```

### Task 4: 第 6 节产物树外的说明与读侧合并句

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`（第 6 节第 208–209 行）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 9 节；决策票 03 的 Answer。
- Produces: 第 6 节树外说明一条、读侧合并句一条；Task 6 的全文核对依赖它。

- [ ] **Step 1: 加树外说明一条**

在第 208 行「测评设计文档不在本树内：六份按 `shared-skills:test-case-design` 的产出表，第七份按需；目录在发起该技能时由用户指定、没给就先问。」之后、第 209 行「读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`，按它的约定建地图与决策 ticket。」之前插入：

```markdown
- 术语表与 ADR 不在本树内：由 `mattpocock-skills:domain-modeling` 维护，位置与格式按它的规则。
```

- [ ] **Step 2: 读侧一条改为带两个指针的合并句**

第 209 行整句改为：

```markdown
- 读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`，按它的约定建地图与决策 ticket；探索代码前读 `docs/agents/domain.md`，按两份文件的约定做。
```

- [ ] **Step 3: 核对产物树未动、没有多上下文细节**

Run: `git -C C:/Study/shared-skills diff -- plugin/skills/coding-workflow/SKILL.md`

Expected: 改动只有第 6 节两行（一增一改）；第 6 节产物树代码块（第 187–204 行）没有任何增删；正文里没有 `GLOSSARY-MAP.md` 或 `src/<context>/docs/adr/`。

- [ ] **Step 4: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/coding-workflow/SKILL.md
git -C C:/Study/shared-skills commit -m "docs(coding-workflow): 第 6 节补术语表与 ADR 的树外说明与读侧指针" -- plugin/skills/coding-workflow/SKILL.md
```

### Task 5: 旧记录两处修订

**Files:**
- Modify: `.scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md`（`## Comments` 之后）
- Modify: `.scratch/coding-guidance-skills/map.md`（第 42 行行末）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」第 10–11 节；决策票 04 的 Answer。
- Produces: issue 21 的 Comments 修订列表项、旧地图第 42 行行末括注；Task 6 的检查覆盖它。

- [ ] **Step 1: issue 21 的 `## Comments` 之后空一行追加列表项**

在文件末尾（最后一行是 `## Comments`）追加空行与该列表项：

```markdown
- 2026-12-21 修订（用户澄清）：2026-12-15 的修订针对的是术语表的位置（原计划把 `glossary.md` 放进 `.scratch/<effort>/` 的产物树，位置不对），不是禁止 `coding-workflow` 处理术语、ADR。上面「修订（2026-12-15，用户）」里「coding-workflow 完全不涉及术语表」「不再写什么时候调 `domain-modeling`」两句作废；其余（`glossary.md` 不进 `.scratch/<effort>/` 产物树、术语表由 `mattpocock-skills:domain-modeling` 维护、位置按它的规则）仍有效。`coding-workflow` 恢复在流程中调用 `domain-modeling`，见新地图 `.scratch/coding-workflow-term-adr/map.md`。
```

`Status: resolved` 与其它行不动。

- [ ] **Step 2: 旧地图第 42 行行末追加括注**

在第 42 行末尾「见 [issues/21-glossary-follow-domain-modeling.md](issues/21-glossary-follow-domain-modeling.md)。」之后直接追加（不加空格、不换行）：

```markdown
（2026-12-21 修订：`coding-workflow` 恢复在流程中调用 `domain-modeling`；「coding-workflow 不涉及术语表，正文与产物都不提它」作废，位置仍按 `domain-modeling` 的规则；见[新地图](../coding-workflow-term-adr/map.md)。）
```

旧地图其它行不动；不加 `Status` 行。

- [ ] **Step 3: 核对旧记录只动了这两处、历史文档未动**

Run: `git -C C:/Study/shared-skills diff -- .scratch/coding-guidance-skills/`

Expected: issue 21 只多一条列表项；`map.md` 只有第 42 行行末多一个括注；`requirements.md`、`plan.md`、`stages/stage-design-16.md` 没有改动。

- [ ] **Step 4: 提交**

```bash
git -C C:/Study/shared-skills add .scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md .scratch/coding-guidance-skills/map.md
git -C C:/Study/shared-skills commit -m "docs(coding-workflow): 旧记录补 2026-12-21 术语与 ADR 修订" -- .scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md .scratch/coding-guidance-skills/map.md
```

### Task 6: 全文核对与仓库检查

**Files:**
- 只检查，不改文件（发现问题时回到对应 Task 修）。

**Interfaces:**
- Consumes: Task 1–5 完成后的工作区。
- Produces: 全文核对结果与两个检查命令通过的结果；Task 7 的完成记录依赖它。

- [ ] **Step 1: 全文搜关键词并核对四处调用点齐全**

Run: `grep -n "mattpocock-skills:domain-modeling" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: 共 11 处命中：第 3 节图 4 处；第 4 节需求环节第 10 条 1 处；第 5 节架构设计第 2 条 1 处与「不适用」条目「不调用」1 处；高层设计第 2 条 1 处与「不适用」条目「不调用」1 处；开发第 3 条 1 处；第 6 节「术语表与 ADR」说明 1 处。

- [ ] **Step 2: 确认两处 skill-judge 专有处理已删干净**

Run: `grep -n "判据读不到\|skill-judge 技能缺失\|skill-judge 可用后补做" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

Expected: 无命中（退出码 1）。

- [ ] **Step 3: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`

Expected: 无坏链，退出码 0。

- [ ] **Step 4: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh --changed`

Expected: 全部通过，退出码 0。

- [ ] **Step 5: 确认工作区没有遗漏的改动**

Run: `git -C C:/Study/shared-skills status --short`

Expected: `plugin/skills/coding-workflow/` 与 `.scratch/coding-guidance-skills/` 的改动都已在 Task 1–5 提交，这两个路径下没有未提交改动；工作区若还有改动，只可能是 `.scratch/coding-workflow-term-adr/` 下的流程文档。

### Task 7: 补 `plan.md` 的阶段完成记录

**Files:**
- Modify: `.scratch/coding-workflow-term-adr/plan.md`（阶段 1、2、3 的标题与标题下的引用块）

**Interfaces:**
- Consumes: Task 1–5 的提交号；阶段 1、2 结论文档的提交 `6fd5ae6`。
- Produces: `plan.md` 阶段 1、2、3 标题带「（已完成）」与完成记录。

- [ ] **Step 1: 给阶段 1、2 的标题补「（已完成）」与完成记录**

阶段 1 标题改为「### 阶段 1：架构设计（不适用）（已完成）」，标题下加引用块：

```markdown
> 完成记录：结论文档 [architecture-design.md](architecture-design.md) 正文只写「本层不适用」与依据，`Status: frozen`；用户已确认。提交 6fd5ae6。
```

阶段 2 标题改为「### 阶段 2：高层设计（不适用）（已完成）」，标题下加引用块：

```markdown
> 完成记录：结论文档 [high-level-design.md](high-level-design.md) 正文只写「本层不适用」与依据，`Status: frozen`；用户已确认。提交 6fd5ae6。
```

- [ ] **Step 2: 给阶段 3 的标题补「（已完成）」与完成记录**

阶段 3 标题改为「### 阶段 3：改 coding-workflow 技能正文与旧记录（已完成）」，标题下加引用块：

```markdown
> 完成记录：提交 <Task 1–5 的提交号>；`plugin/skills/coding-workflow/SKILL.md` 按七张决策票改四处调用条目、第 3 节图、第 6 节说明、通用不可用规则并删两处 skill-judge 专有处理；旧记录两处已修订；`check_links.py` 无坏链，`bash checks/verify.sh --changed` 通过。
```

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add .scratch/coding-workflow-term-adr/plan.md
git -C C:/Study/shared-skills commit -m "docs(coding-workflow): 补齐阶段 1–3 的计划完成记录与提交号" -- .scratch/coding-workflow-term-adr/plan.md
```
