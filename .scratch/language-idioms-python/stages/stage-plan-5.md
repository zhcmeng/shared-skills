# 技能标明最低支持版本实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 改 `SKILL.md`「怎么用」与两份参考文件头，标明最低支持版本并去掉旧版本条件与复核表述；抬插件版本号到 1.45.8。

**Architecture:** 只改三处 Markdown 的固定文字与两处版本号；参考文件正文、description 不动。

**Tech Stack:** Markdown；git；`bash checks/verify.sh --changed`；插件版本号（`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）。

**Spec:** `c:/Study/shared-skills/.scratch/language-idioms-python/stages/stage-design-5.md`

## Global Constraints

- 三处新文本逐字按设计文档「已定的做法」；只换 `SKILL.md` 第 20 行的中间一句、两份参考文件的第 3 行。
- 两份参考文件正文、`SKILL.md` 其它段落（含 `description`）不改。
- 插件版本号两处从 1.45.7 抬到 1.45.8，两处一致。
- 正文不用非 BMP 字符；提交信息不加 AI 署名。
- 提交只加本次改动的五个文件，不带入工作区其它未提交改动。
- 交付前运行 `bash checks/verify.sh --changed`。

## Review Focus

- 旧表述残留：三处文件改完仍出现「复核」「带版本条件的条目保留版本条件」「覆盖 3.11 及以上」。
- 误改参考文件正文：`python.md` 或 `erlang.md` 第 3 行以外的行被改动（版本条件被顺手删掉）。
- 改多了 `SKILL.md`：`description` 或「怎么用」之外段落被改动。
- 版本号不同步：两处只改了一处，或改成了 1.45.8 以外的值。
- 非 BMP 字符混入改动文件。

---

### Task 1: 改三处技能文档的版本表述

**Files:**
- Modify: `c:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md`（第 20 行）
- Modify: `c:/Study/shared-skills/plugin/skills/language-idioms/references/erlang.md`（第 3 行）
- Modify: `c:/Study/shared-skills/plugin/skills/language-idioms/references/python.md`（第 3 行）

**Interfaces:**
- Consumes: 无
- Produces: 三处最终文本（见各步）

- [ ] **Step 1: 改 `SKILL.md`「怎么用」中间一句**

old_string：

```text
读之前先确认参考文件头写的核对版本，与项目实际使用的版本不一致时，按文件头的复核要求处理。
```

new_string：

```text
读之前先确认参考文件头写的最低支持版本：项目实际使用的版本不低于它时直接使用；低于它时说明最低支持版本，不直接按该文件给判据。
```

该段前后两句保持原文。

- [ ] **Step 2: 改 `erlang.md` 文件头**

old_string（第 3 行整行）：

```text
按 OTP 29.0.5 核对；带版本条件的条目保留版本条件；其他版本使用前需复核。条目按组排列，每组对应 `SKILL.md` 三档判据的一档；转述或引用条目时保留它所在组的档位。
```

new_string：

```text
按 OTP 29.0.5 核对；最低支持 OTP 29。条目按组排列，每组对应 `SKILL.md` 三档判据的一档；转述或引用条目时保留它所在组的档位。
```

- [ ] **Step 3: 改 `python.md` 文件头**

old_string（第 3 行整行）：

```text
按 CPython 3.13.7 核对；带版本条件的条目保留版本条件；覆盖 3.11 及以上；其他版本使用前需复核。条目按组排列，每组对应 `SKILL.md` 三档判据的一档；转述或引用条目时保留它所在组的档位。
```

new_string：

```text
按 CPython 3.13.7 核对；最低支持 Python 3.13。条目按组排列，每组对应 `SKILL.md` 三档判据的一档；转述或引用条目时保留它所在组的档位。
```

- [ ] **Step 4: 验证新文本在、旧表述已删、正文未动**

Run（在 `c:/Study/shared-skills` 下）：

```bash
grep -n '最低支持' plugin/skills/language-idioms/SKILL.md plugin/skills/language-idioms/references/erlang.md plugin/skills/language-idioms/references/python.md
grep -rn '复核\|带版本条件的条目保留版本条件\|覆盖 3.11' plugin/skills/language-idioms/
git diff --stat -- plugin/skills/language-idioms/
git diff -- plugin/skills/language-idioms/
```

Expected：第一条三处各有命中（`SKILL.md:20`、`erlang.md:3`、`python.md:3`）；第二条无输出、退出码 1；`git diff` 显示 `SKILL.md` 只改第 20 行一句，两份参考文件只改第 3 行，正文无删改。

- [ ] **Step 5: 检查非 BMP 字符**

Run：

```bash
grep -nP '[^\x00-\x{FFFF}]' plugin/skills/language-idioms/SKILL.md plugin/skills/language-idioms/references/erlang.md plugin/skills/language-idioms/references/python.md
```

Expected：无输出、退出码 1。

### Task 2: 抬插件版本号并提交

**Files:**
- Modify: `c:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `c:/Study/shared-skills/.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: 无
- Produces: 两处 `version` 同为 `1.45.8`

- [ ] **Step 1: 改 `plugin.json` 版本号**

`"version": "1.45.7"` → `"version": "1.45.8"`。

- [ ] **Step 2: 改 `marketplace.json` 版本号**

`"version": "1.45.7"` → `"version": "1.45.8"`（第 9 行）。

- [ ] **Step 3: 验证两处一致**

Run：

```bash
grep -n '"version": "1.45.8"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
```

Expected：两个文件各一行命中。

- [ ] **Step 4: 跑仓库检查**

Run：

```bash
bash checks/verify.sh --changed
```

Expected：退出码 0，所有受影响模块通过。

- [ ] **Step 5: 提交**

```bash
git add -- plugin/skills/language-idioms/SKILL.md plugin/skills/language-idioms/references/erlang.md plugin/skills/language-idioms/references/python.md plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
git commit -m "docs(language-idioms): 标明最低支持版本并抬插件版本号" -- plugin/skills/language-idioms/SKILL.md plugin/skills/language-idioms/references/erlang.md plugin/skills/language-idioms/references/python.md plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
```

提交信息不加 AI 署名；只提交这五个文件。
