# 阶段 4 实施计划：每阶段提交版本的通用规则

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `stages/stage-design-4.md` 与票 05 的 `## Answer`，在 `plugin/skills/coding-workflow/SKILL.md` 第 4 节总则加一条每阶段提交版本的通用规则（每个阶段处理完做一次本地 `git commit`，模型判断提交哪些文件，本次需求 `.scratch/<effort>/` 的地图、决策票与其它需求产物不得遗漏；提交信息写清做了什么、为什么，不加 AI 署名；不推送、不新增校验步骤），并做一次本地提交（含阶段 3 与阶段 4 的全部改动与 `.scratch/coding-workflow-skill-judge-stage/` 产物）。

**Architecture:** 两个任务：Task 1 在 `SKILL.md` 第 4 节总则插入一段并核对；Task 2 核对工作区清单后做一次本地 `git commit`（不推送）并核对提交范围。

**Tech Stack:** Markdown（`SKILL.md`）；Git（本地 commit）；Python 3（`check_links.py`）；Bash（`checks/verify.sh`）。

**Spec:** `.scratch/coding-workflow-skill-judge-stage/stages/stage-design-4.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `frozen` 文档）。

## Global Constraints

- 只改 `plugin/skills/coding-workflow/SKILL.md` 第 4 节「总则」（第 99 行段之后、`mattpocock-skills:wayfinder` 小节标题之前）与 `.scratch/coding-workflow-skill-judge-stage/` 下的本阶段文档；不改其它文件（不改第 3 节总流程图、阶段类型、`references/plan.md` 骨架与 `plan.md` 阶段结构，不改 `plugin/skills/commit/SKILL.md`、`checks/verify.sh`、`plugin/hooks/`）。
- 新文本逐字照 `stages/stage-design-4.md`「逐处改动」写入；保持原文件的全角 / 半角标点与缩进。
- 行号均指改动前的 `plugin/skills/coding-workflow/SKILL.md`（1.46.15，含阶段 3 改动）；定位用原文文本匹配。
- 不改两处版本号（已是 1.46.15，同一批不重复抬）。
- 不跑测、不做 `skill-judge` 复查。
- 阶段处理完后做一次本地 `git commit`（不推送）：提交阶段 3 与阶段 4 的全部改动与 `.scratch/coding-workflow-skill-judge-stage/` 的产物（含 `map.md`、`issues/`、需求文档与各阶段文档）；提交信息写清做了什么、为什么，不加 AI 署名。

## Review Focus

- 新段插在第 4 节总则第 99 行段（「本流程用到的任一技能不可用……」）之后、`mattpocock-skills:wayfinder` 小节标题之前，前后各空一行；不要插到第 3 节总流程图或其它段落。
- 新段是一整段普通段落，不带列表或编号；插入后 `**总则**` 下共三段（原两段加新段），`mattpocock-skills:wayfinder` 小节标题仍紧跟其后。
- 不改两处版本号（仍 1.46.15）、不改阶段类型与 `references/plan.md` 骨架。
- 提交只包含 `git status --short` 列出的阶段 3 与本阶段文件，不带入其它目录的改动；提交信息不加 AI 署名。
- 提交后 `git status --short` 无剩余改动（`.superpowers/` 等被忽略的除外）。

---

### Task 1: 在 `SKILL.md` 第 4 节总则插入通用规则

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-4.md` 逐处改动 1。
- Produces: 第 4 节总则新增一段「每个阶段处理完后做一次本地 `git commit`……」规则。

- [ ] **Step 1: 插入新段**

在第 99 行段（「本流程用到的任一技能不可用（缺失或文件不可读）时，直说哪个技能不可用及原因，停止这一步，不静默跳过。」）之后、`mattpocock-skills:wayfinder` 小节标题（`**`mattpocock-skills:wayfinder`**`）之前插入以下一段，前后各留一个空行：

```markdown
每个阶段处理完后做一次本地 `git commit`：必须提交，提交哪些文件由模型判断（不是判断是否需要提交）。本次需求 `.scratch/<effort>/` 下的地图（`map.md`）、决策票（`issues/`）与其它需求产物属于需求的一部分，不得遗漏，不要留给用户提交。提交信息写清做了什么、为什么，不加 AI 署名。只做本地提交，不推送；不新增校验步骤，推送前跑 `checks/verify.sh` 照旧。
```

- [ ] **Step 2: 核对**

Run: `grep -n '每个阶段处理完后做一次本地' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中 1 行（第 4 节总则段内）

Run: `grep -n '不新增校验步骤' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 命中 1 行

Run: `grep -n '交付前复查\|技能类需求' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: 无输出

Run: `sed -n '93,108p' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
Expected: `**总则**` 下依次为第 97 行段、第 99 行段、新段，随后是 `mattpocock-skills:wayfinder` 小节标题；新段前后各一个空行

Run: `bash C:/Study/shared-skills/checks/verify.sh`
Expected: 全部通过，没有 `FAIL`

Run: `python C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow`
Expected: 没有坏链（`python` 不可用时换成 `python3`）

Run: `git -C C:/Study/shared-skills status --short`
Expected: 只列阶段 3 与本阶段的文件：`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/plan.md`、`plugin/skills/coding-workflow/references/skill-judge-dispatch.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json` 与 `.scratch/coding-workflow-skill-judge-stage/` 下的文档

### Task 2: 本地提交阶段 3 与阶段 4 的改动

**Files:**
- Commit: 阶段 3 与阶段 4 的全部改动与 `.scratch/coding-workflow-skill-judge-stage/` 产物

**Interfaces:**
- Consumes: Task 1 的插入与核对结果。
- Produces: 一次本地 `git commit`（不推送）。

- [ ] **Step 1: 核对提交清单**

Run: `git -C C:/Study/shared-skills status --short`
Expected: 恰为阶段 3 与本阶段的文件（见 Task 1 最后一条 Expected），无其它路径

- [ ] **Step 2: 暂存清单内的路径**

Run:

```bash
git -C C:/Study/shared-skills add \
  .scratch/coding-workflow-skill-judge-stage \
  plugin/skills/coding-workflow/SKILL.md \
  plugin/skills/coding-workflow/references/plan.md \
  plugin/skills/coding-workflow/references/skill-judge-dispatch.md \
  plugin/.claude-plugin/plugin.json \
  .claude-plugin/marketplace.json
```

Expected: 无输出

- [ ] **Step 3: 本地提交（不推送，不加 AI 署名）**

Run:

```bash
git -C C:/Study/shared-skills commit -m "$(cat <<'EOF'
docs(coding-workflow): skill-judge 改为改动后的后置阶段并新增每阶段提交规则

按 .scratch/coding-workflow-skill-judge-stage 的五张决策票：
- 需求环节按 skill-judge 目标判断并询问一次是否进行 skill-judge；plan.md 新增第六类阶段 skill-judge，排在全部开发阶段之后、测评阶段之前
- 第 5 节新增 skill-judge 段：通用子代理触发 shared-skills:skill-judge 审全部目标，主代理修复，同一子代理复审到没有问题；新增 references/skill-judge-dispatch.md
- 删除需求环节现状核对与旧问题挑选、设计与实施按判据改、新增技能创建用法、交付前复查
- 第 4 节总则新增通用规则：每个阶段处理完后做一次本地 git commit，提交哪些文件由模型判断，本次需求 .scratch/<effort>/ 的地图、决策票与产物不得遗漏，提交信息写清做了什么、为什么，不推送、不新增校验步骤
- 两处版本号 1.46.15
EOF
)"
```

Expected: 输出一条 commit 结果（`[main ...] docs(coding-workflow): skill-judge 改为改动后的后置阶段并新增每阶段提交规则`）

- [ ] **Step 4: 核对提交范围与工作区**

Run: `git -C C:/Study/shared-skills show --stat HEAD`
Expected: 列出 Step 2 的全部路径（含 `.scratch/coding-workflow-skill-judge-stage/` 下的需求、计划、设计与实施计划）；`map.md`、`issues/` 已在更早的 `1b00feb` 入库、本次提交未改动，故不在清单里；不出现 `.superpowers/` 或其它目录

Run: `git -C C:/Study/shared-skills status --short`
Expected: 无输出

Run: `git -C C:/Study/shared-skills log --oneline -1`
Expected: 首行为本次提交 `docs(coding-workflow): skill-judge 改为改动后的后置阶段并新增每阶段提交规则`

- [ ] **Step 5: 报告结果**

在对话里报告 Task 1–2 的核对结果（哪些检查通过、提交的 commit hash 与文件清单）；阶段 4 完成后再更新 `plan.md` 的阶段 4 完成记录。
