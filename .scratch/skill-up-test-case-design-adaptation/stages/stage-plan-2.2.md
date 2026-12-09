# 阶段 2.2 实施计划：把运行与配置知识迁进 skill-upper

> **状态：已执行完毕（2026-12-09）。** 本计划里的 `C:/Study/skill-up-2.2` 是当时的 worktree，现已删除；改动已合进 `C:/Study/skill-up` 的 `main` 并推送到 `zhcmeng/skill-up`。重跑任何步骤时把路径换成 `C:/Study/skill-up`。

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 `skill-upper` 里新增三份 reference，把 skill-up 的运行与配置知识、落成流程、跑测纪律搬进去，`test-case-design` 随后才能删掉自己那份。

**Architecture:** 只新增文件。`runtime-behavior.md` 记工具事实，`landing.md` 记落成步骤，`run-discipline.md` 记跑测纪律。`SKILL.md` 只做五处增量插入（不超过十行）。七个原有 reference 一字不改，`scripts/` 与 `evals/cases/` 不新增任何文件。

**Tech Stack:** Markdown；`skill-up` CLI（`validate --skill`）；git。

**Spec:** `c:\Study\shared-skills\.scratch\skill-up-test-case-design-adaptation\stages\stage-design-2.2.md`

## Global Constraints

- **仓库**：`C:\Study\skill-up`（用户 fork，`origin` → `zhcmeng/skill-up`，`upstream` → `alibaba/skill-up`）。
- **只新增文件**：`install.md`、`cli.md`、`eval-yaml.md`、`case-yaml.md`、`judge-types.md`、`migrate-anthropic.md`、`observations.md` 七个文件的 `git diff` 必须为空。
- **`SKILL.md` 只增量**：五处插入，总计不超过十行，不删行、不改句。
- **新增文件用英文**，与现有 references 一致。
- **不加 live 评测用例**，`evals/cases/` 与 `evals/eval.yaml` 不动。
- **不迁 `check_landing.py`**，`scripts/` 下不新增文件。
- **`landing.md` 与 `runtime-behavior.md` 里不出现 `test-case-design`、`check_landing` 字样**——skill-upper 不知道设计侧的存在。依赖方向只有设计侧 → 执行侧。
- **不向上游 `alibaba/skill-up` 发任何东西**。
- 提交信息用 Conventional Commits，正文中文（跟阶段 2.1 一致）。

## Review Focus

- **原有文件被动过**：任何一次 commit 后跑 `git diff main --stat -- skills/skill-upper/install.md skills/skill-upper/references/`，输出必须为空（三份新文件除外）。
- **依赖方向反了**：`grep -rn 'test-case-design\|check_landing' skills/skill-upper/references/` 必须无输出。
- **新增 reference 没被 `SKILL.md` 引用**：`skill-up validate --skill` 抓不到这个——它只查被引用的路径是否存在，不查孤儿文件。要自己 grep `SKILL.md` 确认三份文件名都在。
- **`SKILL.md` 插入超量**：`git diff --numstat skills/skill-upper/SKILL.md` 的第一个数（新增行数）应 ≤ 10，第二个数（删除行数）应为 0。

---

## File Structure

| 文件 | 职责 |
|:---|:---|
| `skills/skill-upper/references/runtime-behavior.md` | **新增**。skill-up 跑起来的实况：怎么起、工作区、装技能、Windows、字段行为、`setup_steps`、路径解析；外加 Corrections 一节 |
| `skills/skill-upper/references/landing.md` | **新增**。拿第七份实施方案规格说明，把配置摆到盘上并校验；含凭据配置 |
| `skills/skill-upper/references/run-discipline.md` | **新增**。跑几遍、什么算通过、发现问题怎么处置 |
| `skills/skill-upper/SKILL.md` | **改**。五处插入：Step 6 指针、Step 7 指针、落成入口、版本要求、References 清单三行 |
| `CHANGELOG.md` | **改**。`[Unreleased]` 加 Added 条 |

---

### Task 0: 准备分支与工作目录

**Files:** 无（git 操作）

**Interfaces:**
- Consumes: 阶段 2.1 的分支 `fix/session-id-lookup`（5 个提交，已推 `origin`）
- Produces: worktree `C:\Study\skill-up-2.2`，分支 `feat/skill-upper-landing`，从 `main` 切出

**为什么用 worktree**：用户规则要求主工作目录 `C:\Study\skill-up` 始终停在 `main`，不许切到别的分支。阶段 2.2 要在一个分支上改，所以另开一个 worktree 做，用完删掉。

**本任务之后的所有任务，工作目录都是 `C:\Study\skill-up-2.2`**，不是 `C:\Study\skill-up`。

- [ ] **Step 1: 确认工作区干净**

Run: `cd C:/Study/skill-up && git status --porcelain`
Expected: 无输出。若有 `bin/skill-up.exe` 之类的产物，先确认它在 `.gitignore` 里，不要提交。

- [ ] **Step 2: 把主目录切回 main**

Run: `cd C:/Study/skill-up && git checkout main && git branch --show-current`
Expected: `main`

- [ ] **Step 3: 更新 main 到上游**

Run: `cd C:/Study/skill-up && git fetch upstream && git merge --ff-only upstream/main && git log --oneline -1`
Expected: 快进到 `7bf272c` 或更新的上游提交。**不用 `reset --hard`**；若非快进（本地 main 有上游没有的提交），先 `git log --oneline upstream/main..main` 看清楚那几个提交是什么，再决定。

- [ ] **Step 4: 把阶段 2.1 的改动合进 main**

Run: `cd C:/Study/skill-up && git merge --ff-only fix/session-id-lookup && git log --oneline -3`
Expected: 快进，能看到 `6d748cc`（2.1 的修复提交）。这样 `v0.17.2` 的标签历史不会绕开 `v0.17.1`。

- [ ] **Step 5: 开 worktree**

Run: `cd C:/Study/skill-up && git worktree add C:/Study/skill-up-2.2 -b feat/skill-upper-landing main && cd C:/Study/skill-up-2.2 && git branch --show-current`
Expected: `feat/skill-upper-landing`，且 `C:/Study/skill-up` 仍在 `main` 上

- [ ] **Step 6: 确认 worktree 里有上游的全部内容**

Run: `cd C:/Study/skill-up-2.2 && ls skills/skill-upper/references/ | wc -l && git log --oneline -1`
Expected: `7`（原有七份 reference）；最新提交是合并后的 main

---

### Task 1: 新增 `references/runtime-behavior.md`

**Files:**
- Create: `skills/skill-upper/references/runtime-behavior.md`

**Interfaces:**
- Consumes: `shared-skills` 仓库的 `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`（135 行，作为内容来源，读它）
- Produces: 一份英文 reference，含七块事实加一节 Corrections

- [ ] **Step 1: 读来源**

Run: `cd C:/Study/shared-skills && cat plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`
同时读 `C:/Study/skill-up-2.2/skills/skill-upper/references/eval-yaml.md`、`case-yaml.md`、`judge-types.md`、`cli.md`、`install.md`，确认哪些已经写过、哪些没写——只写没写的。

- [ ] **Step 2: 确认两处纠正的准确说法**

Run: `C:/Users/Administrator/.local/bin/skill-up.exe run --help | grep -- '--output-dir'`
Expected: `Default: <skill-name>-workspace alongside the skill directory`

Windows 支持：`install.md` 第 10 行说「macOS and Linux only」，那是官方安装脚本的平台限制；`skill-up.exe` 本身在 Windows 上直接运行（本机即如此）。这一条不需要额外命令验证——本机 `skill-up --version` 能跑就是证据。

- [ ] **Step 3: 写文件**

创建 `skills/skill-upper/references/runtime-behavior.md`，英文，按下面的结构组织（每块内容取自 `usage-notes.md`，按设计第 1 节列的七块 + Corrections 归类）：

```markdown
# skill-up runtime behavior

What `skill-up` actually does when it runs — behaviors and limits that the
field references in this directory do not cover. Facts here come from real runs
and from reading the source; each one says how it was established.

## How a run starts
## Workspace
## Skill installation
## Windows
## Field behavior
## `setup_steps`
## Path resolution

## Corrections to the other references

Where the rest of this directory and this file disagree, this file wins. The
differences are known and deliberate:

- **Windows.** `install.md` and `SKILL.md` say macOS/Linux only. That is the
  official installer script; the `skill-up` binary itself runs on Windows.
- **`--output-dir` default.** `cli.md` says "Directory containing `eval.yaml`".
  The binary reports `<skill-name>-workspace alongside the skill directory`
  (`skill-up run --help`, checked 2026-12-09 on v0.17.1).
- **Credentials under `agent_home: temporary`.** It reads environment variables
  only; `~/.skill-up/credentials.yaml` is not consulted in that mode.
```

写法要求：
- 每条尽量带依据：`(measured <date>, skill-up vX.Y.Z)` 或 `(source analysis, vX.Y.Z)`。
- **不写**「你应该怎么做」——那是 `landing.md` 与 `run-discipline.md` 的事。
- **不写**对测试设计的影响判断（例如「所以靠钩子触发的用例跑不了原样」），那留在设计侧。
- **不出现** `test-case-design`、`check_landing` 字样。

- [ ] **Step 4: 确认没写错东西**

Run: `cd C:/Study/skill-up-2.2 && grep -n 'test-case-design\|check_landing' skills/skill-upper/references/runtime-behavior.md; wc -l skills/skill-upper/references/runtime-behavior.md`
Expected: grep 无输出；行数在 80–140 之间（覆盖七块但不抄 `usage-notes.md` 的 135 行全文）

- [ ] **Step 5: 提交**

```bash
git add skills/skill-upper/references/runtime-behavior.md
git commit -m "docs(skill-upper): add the runtime behavior reference"
```

---

### Task 2: 新增 `references/run-discipline.md`

**Files:**
- Create: `skills/skill-upper/references/run-discipline.md`

**Interfaces:**
- Consumes: `shared-skills` 仓库的 `plugin/rules/skill-up-run-pass-criteria.md`（49 行）；13 号票的结论「命令行允许、改配置禁止」
- Produces: 一份英文 reference，四块：通过口径、配置时定什么、怎么跑、结果怎么读怎么处置

- [ ] **Step 1: 读来源**

Run: `cd C:/Study/shared-skills && cat plugin/rules/skill-up-run-pass-criteria.md`
同时读 `skills/skill-upper/references/cli.md` 的 `--iteration` 一行，确认它在讲 CLI 的客观含义（`run-discipline.md` 讲本仓库用哪个值）。

- [ ] **Step 2: 写文件**

创建 `skills/skill-upper/references/run-discipline.md`，英文，四块：

```markdown
# Run discipline

How a batch is run, what counts as passing, and what to do when a run comes
back wrong. `cli.md` documents what each flag means; this file says which
values this project uses and why.

## What counts as passing
## Configuring for the run
## Running
## Reading results and handling them
```

必须覆盖的内容（来自规则文件八条，加 13 号票的结论）：

**What counts as passing**
- 三遍；每遍每条用例都 `PASS`、每条用例的每条判据都成立，这一批才算通过。
- `pass_threshold: 1.0` 在批次层与用例层都显式写；`agent_judge` 的每个判官各一份；不写时取默认 `0.7`，那不算 100% 通过。
- 只有 `agent_judge` 看这个字段；`script` 与 `rule_based` 不看。

**Configuring for the run**
- **配置在生成阶段定稿，跑测时不改配置文件**：命令行参数允许，改 `eval.yaml` 与 `cases/*.yaml` 禁止。
- `cases.parallelism` 取用例中最大可并行的数量；互扰的几条（共用写死路径、共用环境、共用夹具）写明扰在哪、降到几、凭什么。
- `environment.agent_home: temporary` 及其支持条件（`runtime none` + 本地 Claude Code/Codex + 显式凭据）。
- 开跑前先清掉评审留下的 Minor；跑测只跑最终版。

**Running**
- 每遍 `--iteration 0`、同一个 `--output-dir`、一批一个时间戳。
- 不用 `--iteration 3`：那条命令跑完三遍才返回，中间出错停不下来。
- 每遍跑完先读 `iteration-N/result.json` 的 `case_results`，有非 `PASS` 就停，不跑下一遍。

**Reading results and handling them**
- 判据级明细在 `grading.assertion_results`；一条用例配多个判官时，每个判官的明细在 `judge_results[].result.assertion_results`。
- 同一批跑了好几回时怎么分辨：`result.json` 的 `start_time` 与 `requested_configuration`，用例目录名带规程号与用例号。
- 有一遍没过就停，照实记哪条用例、哪一遍、哪条判据；改判据还是改被测的技能等用户决定。
- ERROR 不是「被测那边没过」，是这一遍没拿到结论，同样不算通过；先判归谁——模型自己的自己修，上游或用户的报告并等决定，判不出来按报告处理。
- 上游限流属于「报告用户」那一类；降并发、串行这类做法不起作用。

写法要求：英文，命令式，取值写具体数字（`1.0`、`0`、`300`）。**不出现** `test-case-design`、`check_landing`。

- [ ] **Step 3: 确认没写错东西**

Run: `cd C:/Study/skill-up-2.2 && grep -n 'test-case-design\|check_landing' skills/skill-upper/references/run-discipline.md; grep -c '^## ' skills/skill-upper/references/run-discipline.md`
Expected: 第一个 grep 无输出；第二个输出 `4`（四个二级标题）

- [ ] **Step 4: 提交**

```bash
git add skills/skill-upper/references/run-discipline.md
git commit -m "docs(skill-upper): add the run discipline reference"
```

---

### Task 3: 新增 `references/landing.md`

**Files:**
- Create: `skills/skill-upper/references/landing.md`

**Interfaces:**
- Consumes: `shared-skills` 的 `references/实施方案与落成.md` 第二、三、五节；同目录 `credentials.md`（52 行）
- Produces: 一份英文 reference，六块

- [ ] **Step 1: 读来源**

Run: `cd C:/Study/shared-skills && sed -n '19,62p' plugin/skills/test-case-design/references/实施方案与落成.md && cat plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md`

- [ ] **Step 2: 写文件**

创建 `skills/skill-upper/references/landing.md`，英文，六块：

```markdown
# Landing a design

Turning an implementation specification (the seventh document, produced by the
design side) into evaluation configuration on disk.

## What to read
## Write the configuration
## Validate before anything else
## Fill the landing table
## Check the landing
## Record deviations

## Credentials
```

每块的要求：

**What to read** — 四样：the six general documents、the seventh document、`references/runtime-behavior.md`、`references/cli.md` 与 `eval-yaml.md` 的字段表。**先读 `runtime-behavior.md` 的 Corrections 一节**，指出 `cli.md` 与 `install.md` 有已知不符之处、以 Corrections 为准。

**Write the configuration** — 按第七份「编号落到哪」那张表点名的路径摆 `eval.yaml`、用例配置、夹具；编号照抄（连字符写不成换下划线、数字不补零、一条一个号不写成范围）；取值按第七份的「说明」块，不在这里重新决定。

**Validate before anything else** — 每写出一份 `eval.yaml` 就跑 `skill-up validate <path>`，看到 `✓ eval.yaml is valid` 再往下；报错就回到配置修，不往下走。

**Fill the landing table** — 回来补第七份方案节末尾的「成品落点」表，一行一个成品路径。

**Check the landing** — 自检两样：配置过 `validate`；「成品落点」表每一行都指得到盘上的文件。**不提任何外部脚本**。

**Record deviations** — 哪几条没照原样落、偏在哪、为什么，写进第七份的「说明」块。

**Credentials** — 凭据怎么配（文件位置、`providers` 写法、自建网关 `base_url`、`agent_home: temporary` 只认环境变量、没有显式凭据时退 `inherited` 及其代价、不写进仓库 `.env`、不提交 `credentials.yaml`、怎么确认配通）。**只写怎么配，不写怎么读**：不打开、不打印 `credentials.yaml`；确认时只检查环境变量是否非空（与 `SKILL.md` Step 5 的安全要求一致）。

**硬要求**：全文不出现 `test-case-design`、`check_landing`；也不提「设计侧」「design side」这类说法——skill-upper 不知道有谁在用它。

- [ ] **Step 3: 确认没写错东西**

Run: `cd C:/Study/skill-up-2.2 && grep -n 'test-case-design\|check_landing\|design side' skills/skill-upper/references/landing.md; grep -c '^## ' skills/skill-upper/references/landing.md`
Expected: 第一个 grep 无输出；第二个输出 `7`（六个落成块加 Credentials）

- [ ] **Step 4: 提交**

```bash
git add skills/skill-upper/references/landing.md
git commit -m "docs(skill-upper): add the landing reference"
```

---

### Task 4: `SKILL.md` 五处插入

**Files:**
- Modify: `skills/skill-upper/SKILL.md`

**Interfaces:**
- Consumes: Task 1–3 的三份新文件
- Produces: `SKILL.md` 里出现三份新文件的引用与一条落成入口

- [ ] **Step 1: 找五处插入点**

Run: `cd C:/Study/skill-up-2.2 && grep -n 'Step 6: Run the evaluation\|Step 7: Interpret the report\|Choose the requested workflow\|skill-up --version\|^## References' skills/skill-upper/SKILL.md`
Expected: 五个行号，记下来。若某个 grep 打空了（比如标题措辞不同），先 `grep -n '^##'` 看实际标题再定位置。

- [ ] **Step 2: 插入五处**

每处都**贴着现有小标题放，插到段落中间之外**，只加行不改句。内容：

1. **Step 6 标题下、现有正文之前**，一行：
   `Run discipline for this project — three passes, one at a time, and what counts as passing — is in \`references/run-discipline.md\`. Read it before the first run.`

2. **Step 7 标题下、现有正文之前**，一行：
   `Where criterion-level detail lives and how to tell several runs of one batch apart: \`references/run-discipline.md\`.`

3. **`Choose the requested workflow` 小节**，一个小项（两行）：
   `**Landing a design** — the user has an implementation specification and wants it turned into runnable evaluation configuration: `references/landing.md`.`

4. **Step 0 的版本检查行附近**，一行：
   `This project requires `skill-up` 0.17.1 or later (judge session lookup by session id).`

5. **`## References` 清单末尾**，三行（与现有条目同格式）：
   ```
   - `references/runtime-behavior.md`
   - `references/landing.md`
   - `references/run-discipline.md`
   ```

- [ ] **Step 3: 确认只增不改**

Run: `cd C:/Study/skill-up-2.2 && git diff --numstat skills/skill-upper/SKILL.md`
Expected: 第一个数（新增）≤ 10，第二个数（删除）为 `0`

- [ ] **Step 4: 确认七个原有 reference 没被动过**

Run: `cd C:/Study/skill-up-2.2 && git status --porcelain skills/skill-upper/`
Expected: 只有 `SKILL.md` 是 ` M`，三个新文件是 `??`，`references/` 下的七份原有文件**不出现**

- [ ] **Step 5: 提交**

```bash
git add skills/skill-upper/SKILL.md
git commit -m "docs(skill-upper): point at the runtime, landing and discipline references"
```

---

### Task 5: CHANGELOG、验证、版本与安装

**Files:**
- Modify: `CHANGELOG.md`

- [ ] **Step 1: 加 CHANGELOG 条目**

在 `## [Unreleased]` 下加 `### Added` 段（若已有 Added 段就接在后面）：

```markdown
### Added

- Three references for running evaluations with this project's conventions:
  `references/runtime-behavior.md` (what skill-up actually does at runtime and
  where the other references are out of date), `references/landing.md` (turning
  an implementation specification into configuration), and
  `references/run-discipline.md` (three passes, `pass_threshold: 1.0`, and how
  to handle a failed run). `SKILL.md` points at all three.
```

- [ ] **Step 2: 跑技能内容校验**

Run: `cd C:/Study/skill-up-2.2 && skill-up validate --skill skills/skill-upper`
Expected: 通过，无缺失路径报错

- [ ] **Step 3: 跑现有回归**

Run: `cd C:/Study/skill-up-2.2 && python3 skills/skill-upper/evals/test_regression_scripts.py`
Expected: `OK`

- [ ] **Step 4: 最终检查：原有文件一字未动**

Run: `cd C:/Study/skill-up-2.2 && git diff main --stat -- skills/skill-upper/`
Expected: 只有 `SKILL.md` 与三份新文件出现在输出里；`install.md`、`cli.md`、`eval-yaml.md`、`case-yaml.md`、`judge-types.md`、`migrate-anthropic.md`、`observations.md` **一个都不出现**

- [ ] **Step 5: 提交 CHANGELOG 并打标签**

```bash
cd C:/Study/skill-up-2.2
git add CHANGELOG.md
git commit -m "docs: note the skill-upper reference additions"
git tag v0.17.2
```

- [ ] **Step 6: 同步本机安装副本**

```bash
cp -r ~/.claude/skills/skill-upper ~/.claude/skills/skill-upper.bak-$(date +%Y%m%d)
cp -r C:/Study/skill-up-2.2/skills/skill-upper/. ~/.claude/skills/skill-upper/
ls ~/.claude/skills/skill-upper/references/ | grep -E 'runtime-behavior|landing|run-discipline'
```
Expected: 三份新文件都在。`cp -r` 只覆盖和新增、不删旧文件，本阶段只新增文件所以够用。

- [ ] **Step 7: 推送（推送前须经用户确认）**

```bash
cd C:/Study/skill-up-2.2
git push -u origin feat/skill-upper-landing
git push origin v0.17.2
```

- [ ] **Step 8: 清理 worktree**

**推送成功之后**再做这一步。

```bash
cd C:/Study/skill-up
git worktree remove C:/Study/skill-up-2.2
git worktree list
```
Expected: 只剩 `C:/Study/skill-up` 一个，且它在 `main` 上。若 `git worktree remove` 因残留文件拒绝，先看它列出的文件，不要直接 `-f` 强删。

---

## Self-Review

**Spec coverage：**

| 设计里的要求 | 落在哪个任务 |
|:---|:---|
| `runtime-behavior.md` 七块 + Corrections | Task 1 |
| `run-discipline.md` 八条纪律 + 配置在生成阶段定稿 | Task 2 |
| `landing.md` 六块 + Credentials | Task 3 |
| `landing.md` 有独立的 validate 步骤 | Task 3 Step 2 |
| `SKILL.md` 五处插入、≤ 10 行 | Task 4 |
| 七个原有 reference 不动 | Task 4 Step 4、Task 5 Step 4 |
| 不加 live 用例、不迁脚本 | Global Constraints；Task 4 Step 4 检查 `references/` 不动 |
| 依赖方向单向 | Task 1–3 各自的 grep 检查 |
| `CHANGELOG` | Task 5 Step 1 |
| 版本 `v0.17.2` | Task 5 Step 5 |
| 本机安装副本同步 | Task 5 Step 6 |

**Step scan：** 每个 Step 都有可检查的产物（grep 输出、行数、`git diff --numstat`、`validate` 结果）。没有「TBD」「视情况」。

**Type consistency：** 三份文件名在 Task 1–4 与 CHANGELOG 里一致：`runtime-behavior.md`、`landing.md`、`run-discipline.md`。

**Review Focus 逐条有检查：** 原有文件被动过 → Task 4 Step 4 与 Task 5 Step 4；依赖方向反了 → Task 1–3 的 grep；新增 reference 没被引用 → Task 4 Step 5 的 `validate --skill`；`SKILL.md` 超量 → Task 4 Step 3 的 `--numstat`。

**Proportion：** 计划长度与设计相当；三份文档给的是每一块必须覆盖的要点清单，不是成品全文。
