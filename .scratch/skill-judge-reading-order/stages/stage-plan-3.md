# 阶段 3 实施计划：skill-judge 的「结构」条目并入阅读顺序判据

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 `plugin/skills/skill-judge/SKILL.md` 组 7「跨面」的「结构」条目里并入阅读顺序判据，使审查、创建或编辑技能时按「读者要不要回翻」的门槛检查内容的排列顺序。

**Architecture:** 只改 `SKILL.md` 的一条列表项（第 202 行）：保留原有「该有的节」判据，在同一行后并入阅读顺序判据（原则、五种典型情形、判定门槛、等级与归属、适用文件）。其余条目、五条设计建议表、其它面与脚本不动。改完跑链接检查与仓库检查，提交后补 `plan.md` 的完成记录。

**Tech Stack:** Markdown（`SKILL.md` 判据文本）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/skill-judge-reading-order/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `plugin/skills/skill-judge/SKILL.md` 组 7「跨面」的「结构」条目（第 202 行）一条；组 7 其它条目、「对好技能的五条设计建议」表与其它面一个字不动。
- 原有「该有的节」判据原文不丢：「有没有「常见错误」这类该有的节（只在技能确实有明显可犯错误时才算问题）」。
- 并入的判据照 `stage-design-3.md`「逐处改动」：原则（按一般人理解的先后顺序组织，便于人阅读）、五种典型情形（先概念后步骤、总述先于细节、主线先于例外与边界、被引用的定义先于引用它的地方、同一主题的内容不拆散）、判定门槛（读者要回翻或先知道后文才读得懂当前这段才算问题；不合审查者习惯的不算）、记低、顺序错乱导致模型照做会出错的归面 3 记高且不重复记这条、适用文件（`SKILL.md` 与正文要求读的 `references/`，`README.md` 不算）。
- 面 3 的引文与 `SKILL.md:107` 原文一致：「关键步骤顺序错了或漏了会导致产出不可用」。
- 不改 `plugin/skills/skill-judge/scripts/`、`README.md`、其它技能；不改「评估时不要做」；不修需求环节 5 条未挑中的旧问题。
- 版本号本阶段不动（阶段 4 再抬 1.46.0 → 1.46.1）。
- 本次改动是 Markdown 正文，没有目标语言代码，没有适用的 `language-idioms` 条目，不引用语言判据。

## Review Focus

- 误改组 7 其它条目或其它面：`git diff` 必须只有第 202 行一处变化。
- 原「该有的节」判据被改写或丢失：改后行开头仍是原句。
- 面 3 引文与 `SKILL.md:107` 不一致：逐字比对「关键步骤顺序错了或漏了会导致产出不可用」。
- 适用文件写成整个技能包（含 `README.md`）：改后文本只写 `SKILL.md` 与正文要求读的 `references/`，不出现 `README.md`。
- 判定门槛写成「不合习惯也算问题」或漏掉「不用回翻的就不算问题」：改后文本逐句核对判定门槛一句。

---

### Task 1: 改写组 7「结构」条目

**Files:**
- Modify: `plugin/skills/skill-judge/SKILL.md`（第 202 行，组 7「结构」条目）

**Interfaces:**
- Consumes: `stages/stage-design-3.md`「逐处改动」的改前与改后文本；`requirements.md`「范围内」各条。
- Produces: `SKILL.md` 组 7「结构」条目含阅读顺序判据的五个要素；没有后续任务依赖。

- [ ] **Step 1: 改写 `plugin/skills/skill-judge/SKILL.md` 第 202 行的「结构」条目**

把

```markdown
- 结构：有没有「常见错误」这类该有的节（只在技能确实有明显可犯错误时才算问题）。
```

改为

```markdown
- 结构：有没有「常见错误」这类该有的节（只在技能确实有明显可犯错误时才算问题）；`SKILL.md` 与正文要求读的 `references/` 是否按一般人理解的先后顺序组织，便于人阅读——先概念后步骤，总述先于细节，主线先于例外与边界，被引用的定义先于引用它的地方，同一主题的内容不拆散。判定只看一条：读者要不要回翻、要不要先知道后文才读得懂当前这段；要，记低；不用回翻、不用先知道后文就能读懂的，不算问题（不合审查者习惯的不算）。顺序错乱导致模型照做会出错的，归面 3「关键步骤顺序错了或漏了会导致产出不可用」记高，不重复记这条。
```

标点与连接词可按组 7 现有条目的写法微调，不改变内容与门槛。

- [ ] **Step 2: 核对只有这一行变动，且改后文本与设计一致**

Run: `git -C C:/Study/shared-skills diff --stat` 与 `git -C C:/Study/shared-skills diff -- plugin/skills/skill-judge/SKILL.md`

Expected: 只有 `plugin/skills/skill-judge/SKILL.md` 一处改动，diff 只有第 202 行一变一增。改后行同时含：原「该有的节」句；`SKILL.md` 与正文要求读的 `references/`（不出现 `README.md`）；五种典型情形；判定门槛（要回翻或先知道后文才读懂记低，不用回翻的读得懂不算问题，不合审查者习惯的不算）；「关键步骤顺序错了或漏了会导致产出不可用」（与 `SKILL.md:107` 逐字一致）；「归面 3」与「记高」、不重复记这条。

- [ ] **Step 3: 跑链接检查**

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/skill-judge`

Expected: 无坏链，退出码 0。

- [ ] **Step 4: 跑仓库检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh --changed`

Expected: 全部通过，退出码 0。

- [ ] **Step 5: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/skill-judge/SKILL.md
git -C C:/Study/shared-skills commit -m "docs(skill-judge): 组 7「结构」条目并入阅读顺序判据" -- plugin/skills/skill-judge/SKILL.md
```

### Task 2: 补 `plan.md` 的阶段完成记录

**Files:**
- Modify: `.scratch/skill-judge-reading-order/plan.md`（阶段 1、2、3 的标题与标题下的引用块）

**Interfaces:**
- Consumes: Task 1 Step 5 的提交号；阶段 1、2 的既有提交 `2e47358`。
- Produces: `plan.md` 阶段 1、2、3 标题带「（已完成）」与完成记录。

- [ ] **Step 1: 给阶段 1、2 的标题补「（已完成）」与完成记录**

阶段 1 标题改为「### 阶段 1：架构设计（不适用）（已完成）」，标题下加引用块：

```markdown
> 完成记录：结论文档 [architecture-design.md](architecture-design.md) 正文只写「本层不适用」与依据，`Status: frozen`；用户已确认。提交 2e47358。
```

阶段 2 同样处理，引用块写：

```markdown
> 完成记录：结论文档 [high-level-design.md](high-level-design.md) 正文只写「本层不适用」与依据，`Status: frozen`；用户已确认。提交 2e47358。
```

- [ ] **Step 2: 给阶段 3 的标题补「（已完成）」与完成记录**

阶段 3 标题改为「### 阶段 3：写入阅读顺序判据（已完成）」，标题下加引用块：

```markdown
> 完成记录：提交 <Task 1 的提交号>；`plugin/skills/skill-judge/SKILL.md` 组 7「结构」条目并入阅读顺序判据；`check_links.py` 无坏链，`bash checks/verify.sh --changed` 通过。
```

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add .scratch/skill-judge-reading-order/plan.md
git -C C:/Study/shared-skills commit -m "docs(skill-judge): 补齐阶段 1–3 的计划完成记录与提交号" -- .scratch/skill-judge-reading-order/plan.md
```
