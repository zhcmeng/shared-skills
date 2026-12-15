# 判据原样交付并暂时屏蔽 Python 入口实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 改 `SKILL.md`，让用户索要判据时原样交出参考文件全文并暂时屏蔽 Python 入口；把 `references/python.md` 移出插件；抬插件版本号。

**Architecture:** 只改 `SKILL.md` 两行文字、移动一个参考文件、抬两处版本号；不新增脚本，不改 `erlang.md`。

**Tech Stack:** Markdown；git；`bash checks/verify.sh --changed`；插件版本号（`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）。

**Spec:** `c:/Study/shared-skills/.scratch/language-idioms-python/stages/stage-design-6.md`

## Global Constraints

- `SKILL.md` 的 `description` 与「怎么用」新增句逐字按设计文档「已定的做法」；其它段落不改。
- `references/python.md` 只移动不改内容，移到 `.scratch/language-idioms-python/shelved/python.md`；`references/erlang.md` 不动。
- 不新增任何脚本。
- 插件版本号两处以实施时当前版本号为基抬最后一位，两处一致；若版本文件在工作区已有不属于本任务的未提交改动，停下向用户报告，不要修改或提交。
- 正文不用非 BMP 字符；提交信息不加 AI 署名。
- 提交只加本次改动的文件，不带入工作区其它未提交改动。
- 交付前运行 `bash checks/verify.sh --changed`。

## Review Focus

- 文本越界：`SKILL.md` 除 `description` 与「怎么用」那一句外被改动，或 `references/erlang.md` 被改动。
- 新句缺失或改写：`SKILL.md`「怎么用」没有「把该语言参考文件的全文原样交给用户，不自行数条数、不改写、不另加摘要」，或仍出现 Python。
- 文件移动出错：`plugin/skills/language-idioms/references/` 仍有 `python.md`，或 shelved 文件内容与移前不一致。
- 版本号不同步：两处只改一处、没抬最后一位，或把另一会话在版本文件里的未提交改动一起带进提交。
- 非 BMP 字符混入改动文件。

---

### Task 1: 改 `SKILL.md`

**Files:**
- Modify: `c:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md`（第 3 行、第 20 行）

**Interfaces:**
- Consumes: 无
- Produces: `SKILL.md` 的新 `description` 与「怎么用」段落

- [ ] **Step 1: 改 `description`，去掉 Python**

old_string：

```text
description: 当要按目标语言的机制事实与惯例写代码、判断某种写法会不会出错或只是性能退化时使用；当前语言：Erlang（OTP 29）、Python（3.13）。
```

new_string：

```text
description: 当要按目标语言的机制事实与惯例写代码、判断某种写法会不会出错或只是性能退化时使用；当前语言：Erlang（OTP 29）。
```

- [ ] **Step 2: 在「怎么用」第 20 行插入原样交付那一句**

old_string：

```text
读之前先确认参考文件头写的最低支持版本：项目实际使用的版本不低于它时直接使用；低于它时说明最低支持版本，不直接按该文件给判据。设计文档与实施计划引用条目时写条目名，不写编号。
```

new_string：

```text
读之前先确认参考文件头写的最低支持版本：项目实际使用的版本不低于它时直接使用；低于它时说明最低支持版本，不直接按该文件给判据。用户索要某语言的判据时，把该语言参考文件的全文原样交给用户，不自行数条数、不改写、不另加摘要。设计文档与实施计划引用条目时写条目名，不写编号。
```

该段前后两句保持原文。

- [ ] **Step 3: 验证新文本在、Python 已删、只改这两行**

Run：

```bash
grep -n '当前语言：Erlang（OTP 29）。' c:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md
grep -n '用户索要某语言的判据时，把该语言参考文件的全文原样交给用户，不自行数条数、不改写、不另加摘要。' c:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md
grep -n 'Python' c:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md
git -C c:/Study/shared-skills diff -- plugin/skills/language-idioms/SKILL.md
```

Expected：前两条各一行命中（第 3 行、第 20 行）；第三条无输出、退出码 1；`git diff` 只有这两行变化，其它段落无删改。

- [ ] **Step 4: 检查非 BMP 字符**

Run：

```bash
python - c:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md <<'EOF'
import pathlib, sys
p = pathlib.Path(sys.argv[1])
bad = [(i, c) for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) for c in line if ord(c) > 0xFFFF]
print("bad:", bad)
sys.exit(1 if bad else 0)
EOF
```

Expected：输出 `bad: []`，退出码 0。

### Task 2: 把 `python.md` 移到 `.scratch/language-idioms-python/shelved/`

**Files:**
- Move: `c:/Study/shared-skills/plugin/skills/language-idioms/references/python.md` → `c:/Study/shared-skills/.scratch/language-idioms-python/shelved/python.md`

**Interfaces:**
- Consumes: 无
- Produces: `plugin/skills/language-idioms/references/` 只剩 `erlang.md`；shelved 有内容不变的 `python.md`

- [ ] **Step 1: 确认移动前 `python.md` 没有未提交改动**

Run：

```bash
git -C c:/Study/shared-skills status --short -- plugin/skills/language-idioms/references/python.md
```

Expected：无输出、退出码 0。若有输出，停在此步向用户报告。

- [ ] **Step 2: 移动文件**

Run：

```bash
mkdir -p c:/Study/shared-skills/.scratch/language-idioms-python/shelved
git -C c:/Study/shared-skills mv plugin/skills/language-idioms/references/python.md .scratch/language-idioms-python/shelved/python.md
```

- [ ] **Step 3: 验证移动结果与内容一致**

Run：

```bash
ls c:/Study/shared-skills/plugin/skills/language-idioms/references
test -f c:/Study/shared-skills/.scratch/language-idioms-python/shelved/python.md && echo ok
cmp <(git -C c:/Study/shared-skills show HEAD:plugin/skills/language-idioms/references/python.md) c:/Study/shared-skills/.scratch/language-idioms-python/shelved/python.md && echo identical
git -C c:/Study/shared-skills status --short -- plugin/skills/language-idioms/references .scratch/language-idioms-python/shelved
```

Expected：`ls` 只列出 `erlang.md`；输出 `ok` 与 `identical`；`git status` 显示 `python.md` 的删除与新路径的添加，或显示为改名。

### Task 3: 抬版本号、跑检查并提交

**Files:**
- Modify: `c:/Study/shared-skills/plugin/.claude-plugin/plugin.json`（第 4 行）
- Modify: `c:/Study/shared-skills/.claude-plugin/marketplace.json`（第 9 行）

**Interfaces:**
- Consumes: Task 1 的 `SKILL.md`、Task 2 的 `python.md` 移动
- Produces: 两处 `version` 同为改动前版本号最后一位加 1；一次只含本次改动的提交

- [ ] **Step 1: 确认版本文件在工作区没有其它未提交改动**

Run：

```bash
git -C c:/Study/shared-skills status --short -- plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
grep -n '"version"' c:/Study/shared-skills/plugin/.claude-plugin/plugin.json c:/Study/shared-skills/.claude-plugin/marketplace.json
```

Expected：第一条无输出；第二条两个文件的版本号相同（当前为 `1.45.10`）。若第一条有输出（其它会话正在改这两个文件），停在此步向用户报告，不要修改或提交。

- [ ] **Step 2: 改两处版本号**

把 `plugin.json` 与 `marketplace.json` 的 `"version"` 从上一步读到的当前值改为最后一位加 1（当前 `1.45.10` → `1.45.11`）。

- [ ] **Step 3: 验证两处一致且只改版本号**

Run：

```bash
grep -n '"version"' c:/Study/shared-skills/plugin/.claude-plugin/plugin.json c:/Study/shared-skills/.claude-plugin/marketplace.json
git -C c:/Study/shared-skills diff -- plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
```

Expected：两处 `"version"` 相同且为 Step 1 的值最后一位加 1；`git diff` 每个文件只有 `version` 一行变化。

- [ ] **Step 4: 跑仓库检查**

Run：

```bash
bash c:/Study/shared-skills/checks/verify.sh --changed
```

Expected：退出码 0，所有受影响模块通过。

- [ ] **Step 5: 提交**

```bash
git -C c:/Study/shared-skills add -- plugin/skills/language-idioms/SKILL.md plugin/skills/language-idioms/references/python.md .scratch/language-idioms-python/shelved/python.md plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
git -C c:/Study/shared-skills commit -m "docs(language-idioms): 判据原样交付并暂时屏蔽 Python 入口" -- plugin/skills/language-idioms/SKILL.md plugin/skills/language-idioms/references/python.md .scratch/language-idioms-python/shelved/python.md plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
git -C c:/Study/shared-skills show --stat --oneline HEAD
```

提交信息不加 AI 署名；只提交这五个路径。Expected：提交只含 `SKILL.md`、`python.md` 的移动（Git 显示为改名、相似度 100%）、两处 `version`；不带入工作区其它未提交改动。
