# 阶段 3 实施计划：coding-workflow 的语言判据来源改为编码规范类技能优先

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `coding-workflow` 的语言判据环节改为「当前项目自己的编码规范类技能优先，`shared-skills:language-idioms` 只在没有这类技能时保底」，并同步改 `criteria-checker` 派单与提示词、三个设计技能的分界与 `detailed-design` 判据、`language-idioms` 自身与两处版本号。

**Architecture:** 按设计文档「逐处改动」第 1–10 节逐文件替换规则文本：8 个文件、10 处文本改动加两处版本号。每个任务改一类文件并用 grep 核对新句在位；最后跑 `checks/verify.sh` 做全阶段验收，阶段结束做一次本地提交。

**Tech Stack:** Markdown（`SKILL.md`、`criteria.md`、agent 提示词）；Bash（`checks/verify.sh`、grep）。

**Spec:** `.scratch/language-spec-priority/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只按设计文档「逐处改动」第 1–10 节改文本；改前改后的字句照设计文档，标点与连接词可按原文件相邻条文微调，不改内容。
- 只改 8 个文件：`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/agents/criteria-checker.md`、`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`、`plugin/skills/detailed-design/references/criteria.md`、`plugin/skills/language-idioms/SKILL.md`；另改两处版本号文件 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`。
- 不改 `language-idioms/references/erlang.md`、`plugin/rules/`、`.claude/rules/`、`evals/`、`docs/`、`checks/` 与其它技能文件。
- 版本号两处都是 `1.46.18` → `1.46.19`，一致。
- 阶段内不 commit；本阶段完成后按 `coding-workflow` 总则做一次本地提交（提交信息不加 AI 署名）。
- 改后正文中文、不用非 BMP 字符（emoji 等）。

## Review Focus

- 原文片段因空白或标点对不上导致替换漏掉：每处改完都用 `grep -n` 确认新句在位、旧句无残留。
- 语义改歪：各处统一为「有与当前项目或目标语言相关的编码规范类技能就整体用对方的规范，没有才用 `shared-skills:language-idioms` 保底」，不出现逐项混用。
- `criteria-checker.md` 判据行与禁令两处与判据文件不匹配：报告写 `判据：<技能名> <条目名>`，禁令写编码规范类技能或 `language-idioms`。
- 三个设计技能分界句有一处没改到：三个文件的片段原文相同，用同一条新句替换三处。
- `language-idioms/SKILL.md` 留着「引用条目写条目名」：改为 `language-idioms <条目名>`，并加保底定位句。

---

### Task 1: 改 `coding-workflow/SKILL.md` 六处

**Files:**
- Modify: `plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: 设计文档「逐处改动」第 1–4 节。
- Produces: `coding-workflow/SKILL.md` 的流程图三处、第 5 节开头、通用规则第 5 条、开发第 1 条的新文本。

- [ ] **Step 1: 改流程图三处（第 54、62、73 行）**

文本替换（三处正文相同，一次替换三处）：

改前：

```text
（按需读 shared-skills:language-idioms 的条目）
```

改后：

```text
（按需读语言判据：有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 shared-skills:language-idioms 的条目）
```

- [ ] **Step 2: 改第 5 节开头（第 159 行）**

整行改为：

```text
六门编码指导技能（`shared-skills:requirements-doc`、`shared-skills:nonfunctional-requirements`、`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design`、`shared-skills:language-idioms`）在需求环节与设计阶段被使用，各自的写法与判据按技能文档执行，不在这里重复；其中 `shared-skills:language-idioms` 只在当前项目没有自己的编码规范类技能时保底，语言判据的来源与引用按「各阶段通用规则」第 5 条。
```

- [ ] **Step 3: 改各阶段通用规则第 5 条（第 178 行）**

整行改为：

```text
5. 语言判据依据：需要语言判据时，看当前可用技能里有没有与当前项目或目标语言相关的编码规范类技能（一个或多个，哪些算由当时的模型判断）；有就整体用对方的规范，不再读 `shared-skills:language-idioms`；一个都没有才读 `shared-skills:language-idioms` 保底。引用前读所用的规范，不凭记忆；引用写 `<技能名> <条目名或小节名>`（对方规范没有条目名时写它的条目或小节标题）；设计文档写在依赖该判据的决定处；实施计划写在 `Global Constraints` 对应那一行；两处都不新增字段。
```

- [ ] **Step 4: 改开发第 1 条（第 201 行）里的句子**

改前：

```text
开发阶段依次跑：通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`，按需读 `shared-skills:language-idioms`。
```

改后：

```text
开发阶段依次跑：通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`，按需读语言判据（有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 `shared-skills:language-idioms` 的条目，见「各阶段通用规则」第 5 条）。
```

- [ ] **Step 5: 核对**

Run: `grep -n "按需读语言判据\|有就整体用对方的规范\|只在当前项目没有自己的编码规范类技能时保底" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中 5 行（流程图三处 + 第 5 节开头 + 通用规则第 5 条）；`grep -n "按需读 \`shared-skills:language-idioms\`" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md` 无输出。

---

### Task 2: 改 `criteria-checker-dispatch.md` 与 `criteria-checker.md`

**Files:**
- Modify: `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`（第 11 行）
- Modify: `plugin/agents/criteria-checker.md`（第 63、67 行）

**Interfaces:**
- Consumes: 设计文档「逐处改动」第 5、6 节。
- Produces: `criteria-checker` 派单与报告格式的新文本。

- [ ] **Step 1: 改 `criteria-checker-dispatch.md` 第 11 行**

改前：

```text
- 目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时，把该文件路径随本层 `criteria.md` 一并给出。
```

改后：

```text
- 有与当前项目或目标语言相关的编码规范类技能时，把对方规范文件的路径随本层 `criteria.md` 一并给出；对方的规范文件不是 `criteria-checker` 认的两种判据文件形制（带档位分组的判据文件、总则加编号条目的判据文件）之一时，不把它当判据文件交，改为在派单消息里说明由主模型按该规范核对。没有这类技能时，目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时，把该文件路径随本层 `criteria.md` 一并给出。
```

- [ ] **Step 2: 改 `criteria-checker.md` 第 63 行**

改前：

```text
- 判据来自 `language-idioms` 的条目时写 `判据：language-idioms <条目名>`。
```

改后：

```text
- 判据来自编码规范类技能或 `language-idioms` 的条目时写 `判据：<技能名> <条目名>`。
```

- [ ] **Step 3: 改 `criteria-checker.md` 第 67 行**

改前：

```text
禁令：不写核对过程、不复述判据原文、不大段摘抄被审文档原文、不逐条给合格判据写理由、不加合格总结、不列 `language-idioms` 判不适用的条目。
```

改后：

```text
禁令：不写核对过程、不复述判据原文、不大段摘抄被审文档原文、不逐条给合格判据写理由、不加合格总结、不列编码规范类技能或 `language-idioms` 判不适用的条目。
```

- [ ] **Step 4: 核对**

Run: `grep -n "编码规范类技能\|<技能名> <条目名>" C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md C:/Study/shared-skills/plugin/agents/criteria-checker.md`
Expected: 两份文件都命中新句；`grep -n "判据：language-idioms" C:/Study/shared-skills/plugin/agents/criteria-checker.md` 无输出。

---

### Task 3: 改三个设计技能的分界与 `detailed-design/references/criteria.md`

**Files:**
- Modify: `plugin/skills/architecture-design/SKILL.md`（第 42 行）
- Modify: `plugin/skills/high-level-design/SKILL.md`（第 42 行）
- Modify: `plugin/skills/detailed-design/SKILL.md`（第 42 行）
- Modify: `plugin/skills/detailed-design/references/criteria.md`（总则加段，判据 5、6、15）

**Interfaces:**
- Consumes: 设计文档「逐处改动」第 7、8 节。
- Produces: 三个设计技能分界段与 detailed-design 判据的新文本。

- [ ] **Step 1: 改三个设计技能的分界段（各第 42 行）**

三个文件里同一片段：

改前：

```text
语言惯例归 `language-idioms`，引用时写条目名；
```

改后：

```text
语言判据归当前项目自己的编码规范类技能（一个都没有才归 `language-idioms`），引用时写 `<技能名> <条目名或小节名>`；
```

- [ ] **Step 2: `detailed-design/references/criteria.md` 总则加一段**

在第 5 行（「判据里出现的五个数字……」那段）之后新起一段：

```text
判据 5、6、15 里的「语言判据」指目标语言里「怎么写不会出错、哪些是默认做法」的条目与判据，由编码规范类技能或 `shared-skills:language-idioms` 提供：当前可用技能里有与当前项目或目标语言相关的编码规范类技能（一个或多个）时整体用对方的规范，一个都没有才用 `shared-skills:language-idioms`。引用语言判据的条目时写 `<技能名> <条目名或小节名>`（对方规范没有条目名时写它的条目或小节标题）。
```

- [ ] **Step 3: 改判据 5（第 32 行）**

改前：

```text
错误怎么表达按目标语言惯例写；用到 `language-idioms` 的条目时，在用到它的决定处写条目名作依据。
```

改后：

```text
错误怎么表达按语言判据写；用到语言判据的条目时，在用到它的决定处写 `<技能名> <条目名或小节名>` 作依据。
```

- [ ] **Step 4: 改判据 6（第 36 行）**

改前：

```text
并发原语按目标语言惯例写；用到 `language-idioms` 的条目时，在用到它的决定处写条目名作依据。
```

改后：

```text
并发原语按语言判据写；用到语言判据的条目时，在用到它的决定处写 `<技能名> <条目名或小节名>` 作依据。
```

- [ ] **Step 5: 改判据 15（第 80 行）**

改前：

```text
不写语言规则（引用 `language-idioms` 的条目名）；
```

改后：

```text
不写语言规则（引用语言判据的条目，写 `<技能名> <条目名或小节名>`）；
```

- [ ] **Step 6: 核对**

Run: `grep -rn "语言判据归当前项目自己的编码规范类技能" C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
Expected: 三个文件各命中 1 行

Run: `grep -n "语言判据\|<技能名> <条目名或小节名>" C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`
Expected: 总则一段与判据 5、6、15 命中；`grep -n "language-idioms" C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md` 只剩总则里的 `shared-skills:language-idioms` 两处。

---

### Task 4: 改 `language-idioms/SKILL.md` 的「怎么用」

**Files:**
- Modify: `plugin/skills/language-idioms/SKILL.md`（第 20 行）

**Interfaces:**
- Consumes: 设计文档「逐处改动」第 9 节。
- Produces: `language-idioms/SKILL.md`「怎么用」的新文本。

- [ ] **Step 1: 改「怎么用」段**

整段改为：

```text
当前项目有自己的编码规范类技能时优先用对方的规范，本技能只作没有这类技能时的保底。按当前项目的目标语言读 `references/<language>.md`；没有该语言的参考文件时，说明当前不支持这门语言并停下。读之前先确认参考文件头写的最低支持版本：项目实际使用的版本不低于它时直接使用；低于它时说明最低支持版本，不直接按该文件给判据。用户索要某语言的判据时，把该语言参考文件的全文原样交给用户，不自行数条数、不改写、不另加摘要。设计文档与实施计划引用条目时写 `language-idioms <条目名>`，不写编号。
```

- [ ] **Step 2: 核对**

Run: `grep -n "编码规范类技能\|language-idioms <条目名>" C:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md`
Expected: 两处新句都命中，且 `grep -n "引用条目时写条目名" C:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md` 无输出。

---

### Task 5: 版本号与全阶段验收

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`（第 4 行）
- Modify: `.claude-plugin/marketplace.json`（第 9 行）

**Interfaces:**
- Consumes: Task 1–4 的改动结果。
- Produces: 两处版本号 `1.46.19` 与阶段 3 的验收结果。

- [ ] **Step 1: 两处版本号改为 1.46.19**

把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `"version": "1.46.18"` 都改为 `"version": "1.46.19"`。

- [ ] **Step 2: 核对版本号**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`
Expected: 两处均为 `"version": "1.46.19"`。

- [ ] **Step 3: `plugin/` 下 `language-idioms` 的剩余出现处都要是保底或历史说明**

Run: `grep -rn "language-idioms" C:/Study/shared-skills/plugin --include="*.md"`
Expected: 剩余出现处只是「有编码规范类技能则优先对方、没有才用 `language-idioms`」的保底说明或 `language-idioms` 技能自身（含 `references/erlang.md`）；没有仍把它当唯一语言判据来源的语句（如「引用前读 `shared-skills:language-idioms`」独占）。

- [ ] **Step 4: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`
Expected: 全部通过，输出里没有 `FAIL`。

- [ ] **Step 5: 非 BMP 字符检查**

Run: `grep -nP '[^\x00-\x{FFFF}]'` 对本次改过的 10 个文件（见 `git status --short`）。
Expected: 无输出。

- [ ] **Step 6: 确认改动范围**

Run: `git -C C:/Study/shared-skills status --short`
Expected: 只列出 Task 1–5 的 10 个文件与 `.scratch/language-spec-priority/stages/stage-design-3.md`、`stage-plan-3.md`；其它文件不在列表中。

- [ ] **Step 7: 报告结果并做阶段结束的本地提交**

在对话里报告验收结果，然后按 `coding-workflow` 总则做一次本阶段的本地提交，提交范围含上述 10 个文件与 `.scratch/language-spec-priority/stages/` 下两份文档；提交信息不加 AI 署名。阶段 3 的完成记录在提交后补进 `plan.md`。
