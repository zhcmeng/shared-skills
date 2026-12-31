# 实施子阶段 3-1（四门技能写文档后列出最多 3 个章节标题）Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按已批准设计，在四门技能（`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`）的 `SKILL.md`「怎么用」节末尾各插入一段规则：写完文档后，在交用户核对（或批准）的对话回复里列出最多 3 个章节标题。

**Architecture:** 在四份 `SKILL.md` 的「怎么用」节末尾各插入同一段文字（Spec 逐处改动 A–D；`requirements-doc` 版不含「不适用时写的结论文档不给」，其余三份含该句）；随后用 grep 断言与 `git diff` 验证。

**Tech Stack:** Markdown 技能文档、Bash（grep 断言、`checks/verify.sh`）、Edit 工具。

**Spec:** `C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/stages/stage-design-3-1.md` 的「## The parts of the how they decided, as they decided them」中「逐处改动 A」「逐处改动 B」「逐处改动 C」「逐处改动 D」、「## Constraints」与「## What's left to the builder」；引用链上的定稿：`C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/requirements.md` 的「## 范围内」的「写文档后的章节提示」「章节的取值范围」「章节的挑选标准」「提示的适用场合」「落点」与「## 改动项与改动边界」「## 怎么算做完」、`C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/architecture-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/high-level-design.md` 的「## 适用性」、`C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/nonfunctional-requirements.md` 全文、`C:/Study/shared-skills/.scratch/review-focus-and-nonapplicable/issues/01-review-focus-sections.md` 的「## Answer」。

## Global Constraints

- 只改四个文件：`C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`、`C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/SKILL.md`、`C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`、`C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`；四门技能的判据与模板（`references/`）、`SKILL.md` 的其它小节、`coding-workflow`、`detailed-design`、`evals/`、`GLOSSARY.md`、`checks/` 不改。
- 插入文字以 Spec 逐处改动 A–D 给出的新增段落原文为唯一来源，不加字、不改字。
- 只改 Spec 列出的位置：四份 `SKILL.md` 的「怎么用」节末尾各插入一段；未列出的文字不动。
- `requirements-doc` 版不加「不适用时写的结论文档不给」句（该技能没有不适用结论文档）；其余三份加该句。
- 语言判据：本阶段补充技能清单（`mattpocock-skills:writing-for-agents`、`superpowers:writing-skills`）不含编码规范类技能，不指定外部语言判据来源；只改 Markdown 规则文本，不引用语言判据。
- 提交节奏：按宿主 `coding-workflow` 总则「阶段内不提交，到阶段结束才提交」，各 Task 均不单独 `git commit`；全部 Task 与验证通过后随阶段 3 结束做一次本地提交（不加 AI 署名，不推送，只 `git add` 本需求文件，主目录保持 `main`）。本条覆盖 `writing-plans` 默认的任务级提交步骤。
- 文本规范：改后文件不含非 BMP 字符与 U+FE0F。

## Review Focus

1. 插入位置偏了，把下一节标题或原段落吞掉 → Task 1 Step 6 断言四份文件原有的下一节标题仍在（`## 与其它技能的分界`、`## 约束句的写法`、两处 `## 判据与模板路径`），四份新增段各出现一次。
2. `requirements-doc` 误带「不适用时写的结论文档不给」或另三份漏带 → Task 1 Step 6 断言 `requirements-doc` 不含该句、另三份完整含该句。
3. 段文字与 Spec 不一致（改写、漏字、用词偏差）→ Task 1 Step 6 按 Spec 原文逐字 `grep -F` 断言。
4. 改动范围越界（判据、模板、`coding-workflow` 等其它文件被改）→ Task 1 Step 7 与 Task 2 Step 2 用 `git diff --stat` 断言只在四份 `SKILL.md`。
5. 写入非 BMP 字符或 U+FE0F → Task 1 Step 6 用 `grep -P '[^\x00-\x{FFFF}]'` 断言无输出。

---

### Task 1: 在四份 `SKILL.md` 的「怎么用」节末尾插入规则段（A–D）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/requirements-doc/SKILL.md`
- Modify: `C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/SKILL.md`
- Modify: `C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
- Modify: `C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
- Test: Bash grep 断言（不落测试文件）。

**Interfaces:**
- Consumes: Spec 逐处改动 A、B、C、D 的插入位置与新增段落原文。
- Produces: 改后的四份 `SKILL.md`；Task 2 不再改这些文件。

- [ ] **Step 1: 改动前核对行号与原文**

Run:

```bash
cd C:/Study/shared-skills
sed -n '20,22p' plugin/skills/requirements-doc/SKILL.md
sed -n '25,27p' plugin/skills/nonfunctional-requirements/SKILL.md
sed -n '34,36p' plugin/skills/architecture-design/SKILL.md
sed -n '34,36p' plugin/skills/high-level-design/SKILL.md
```

Expected: 与 Spec 逐处改动 A–D「插入位置」所列原文一致（`requirements-doc` 第 20 行 `- \`Status\` 栏……`、第 22 行 `## 与其它技能的分界`；`nonfunctional-requirements` 第 25 行 `   已确认某项不设上限时……`、第 27 行 `## 约束句的写法`；`architecture-design` 与 `high-level-design` 第 34 行 `派 \`criteria-checker\` 核对判据：……`、第 36 行 `## 判据与模板路径`）；有一处不一致就停下报告，不按猜测插入。

- [ ] **Step 2: 用 Edit 在 `requirements-doc/SKILL.md` 插入 A 段**

用 Edit 在「怎么用」节末尾插入 Spec 逐处改动 A 的新增段落：`old_string` 取第 20 行原文 + 空行 + 第 22 行 `## 与其它技能的分界`（三行），`new_string` 为第 20 行原文 + 空行 + 新增段落 + 空行 + 第 22 行 `## 与其它技能的分界`。匹配不到或匹配多处就停下报告并核对 Step 1。

- [ ] **Step 3: 用 Edit 在 `nonfunctional-requirements/SKILL.md` 插入 B 段**

用 Edit 插入 Spec 逐处改动 B 的新增段落：`old_string` 取第 25 行原文 + 空行 + 第 27 行 `## 约束句的写法`，`new_string` 在第 25 行与标题之间加空行 + 新增段落 + 空行。

- [ ] **Step 4: 用 Edit 在 `architecture-design/SKILL.md` 插入 C 段**

用 Edit 插入 Spec 逐处改动 C 的新增段落（同 B 的文字）：`old_string` 取第 34 行原文 + 空行 + 第 36 行 `## 判据与模板路径`，`new_string` 在第 34 行与标题之间加空行 + 新增段落 + 空行。

- [ ] **Step 5: 用 Edit 在 `high-level-design/SKILL.md` 插入 D 段**

用 Edit 插入 Spec 逐处改动 D 的新增段落（同 B 的文字）：`old_string` 取第 34 行原文 + 空行 + 第 36 行 `## 判据与模板路径`，`new_string` 在第 34 行与标题之间加空行 + 新增段落 + 空行。

- [ ] **Step 6: 验证改后文本**

Run:

```bash
cd C:/Study/shared-skills
R=plugin/skills/requirements-doc/SKILL.md
N=plugin/skills/nonfunctional-requirements/SKILL.md
A=plugin/skills/architecture-design/SKILL.md
H=plugin/skills/high-level-design/SKILL.md
COMMON='写完文档后，在交用户核对（或批准）的对话回复里列出最多 3 个章节标题：挑用户读完就能决定这份文档是否通过的章节；项是文档里带标题的章节（含子小节）；只在一两节里有实质内容就给 1–2 节，不凑数；只有复述、格式的章节不给。'
NOAPPLY='不适用时写的结论文档不给。'
TAIL='不加「如果只审 3 项」这句说明，不加理由与位置；提示只在对话里，不写进文档。'
grep -qF -- "$COMMON$TAIL" "$R" && \
! grep -qF -- "$NOAPPLY" "$R" && \
grep -qF -- "$COMMON$NOAPPLY$TAIL" "$N" && \
grep -qF -- "$COMMON$NOAPPLY$TAIL" "$A" && \
grep -qF -- "$COMMON$NOAPPLY$TAIL" "$H" && \
[ "$(cat $R $N $A $H | grep -c '^写完文档后，在交用户核对（或批准）的对话回复里列出最多 3 个章节标题：')" = "4" ] && \
grep -q '^## 与其它技能的分界$' "$R" && \
grep -q '^## 约束句的写法$' "$N" && \
grep -q '^## 判据与模板路径$' "$A" && \
grep -q '^## 判据与模板路径$' "$H" && \
! grep -qP '[^\x00-\x{FFFF}]' $R $N $A $H && \
echo TASK1_PASS || echo TASK1_FAIL
```

Expected: 输出 `TASK1_PASS`。出现 `TASK1_FAIL` 则按失败项对照 Spec 重新核对，改到通过。

- [ ] **Step 7: 改动范围核对**

Run:

```bash
git -C C:/Study/shared-skills diff --stat -- plugin/skills/
git -C C:/Study/shared-skills diff -- plugin/skills/
```

Expected: 只有四份 `SKILL.md` 各有新增（每份恰一处，其它行无 diff）。

---

### Task 2: 运行仓库校验与最终范围核对

**Files:**
- Test: Bash `checks/verify.sh`、`git status --short`、`git diff --stat`。

**Interfaces:**
- Consumes: Task 1 改后的四份 `SKILL.md`。
- Produces: 校验结果；不再改文件。

- [ ] **Step 1: 运行仓库校验**

Run:

```bash
cd C:/Study/shared-skills && bash checks/verify.sh
```

Expected: 与本次改动相关的检查通过；无关的既有测试失败记录输出、不改动它。

- [ ] **Step 2: 改动范围核对**

Run:

```bash
git -C C:/Study/shared-skills status --short
git -C C:/Study/shared-skills diff --stat -- plugin/ .claude-plugin/
```

Expected: `plugin/` 下已改文件只出现在四份 `SKILL.md`；`.claude-plugin/` 无 diff；其它未提交项属本需求产物或既有，不纳入。
