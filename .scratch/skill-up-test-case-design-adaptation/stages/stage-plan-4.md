# 阶段 4 实施计划：验证规则、测试和端到端配置

> **给执行者：** REQUIRED SUB-SKILL：用 superpowers:executing-plans 按任务逐条执行本计划。步骤用 `- [ ]` 勾选。

**Goal:** 证明阶段 3 收缩后的两个技能与现有检查链相容，并用 `plain-language` 按 `skill-upper` 的跑测纪律完成三遍端到端跑测。

**Architecture:** 纯验证，不改技能与评测配置。任务 1 跑静态检查，任务 2 逐条核对跑测纪律，任务 3 分三遍跑端到端，任务 4 汇总结果并提交阶段文档。任何需要改文件的修复先停下，回到设计补一条再执行。

**Tech Stack:** skill-up 0.17.x（本机 `0.17.0-14-gbe783e8`）、bash、Python 3。

**Spec:** `.scratch/skill-up-test-case-design-adaptation/stages/stage-design-4.md`

## Global Constraints

- 本仓库是七份批次配置：`architecture-design`、`high-level-design`、`nonfunctional-requirements`、`plain-language`、`requirements-doc`、`token-counter`、`translate-docs`。
- 端到端只跑 `evals/plain-language/eval.yaml`（12 条用例）。
- 跑测纪律：每遍 `--iteration 0`，三遍共用同一个 `--output-dir`；不用 `--iteration 3`；每遍读编号最大的 `iteration-N/result.json` 的 `case_results`，任一条非 `PASS` 就停下，不跑下一遍。
- 跑测期间不改 `eval.yaml` 与 `cases/*.yaml`。
- FAIL / SKIP 与 ERROR 都先判归属，属测试设计、上游或用户的报告后等决定；不擅自改配置、不擅自重跑。
- 跑测报告落在 `evals/plain-language/runs/<时间戳>/`，不进 git。

## Review Focus

- 第一遍出现非 `PASS` 时是否真的停下：读的是刚写出的那一遍结果，不是上一批的旧报告。
- 读的 `result.json` 是编号最大的 `iteration-N`，不是目录里最早那份。
- `verify.sh --changed` 在干净工作区可能挑不出模块；它的「通过」不能单独当证据，要看实际跑过的模块。
- 报告目录不误提交：`evals/*/runs/` 被 `.gitignore` 盖住，提交时只加阶段文档。
- 三遍共用同一个时间戳目录；不另起目录，也不换配置。

---

### Task 1: 静态检查

**Files:** 无修改；结果记入 `.superpowers/sdd/stage-plan-4-stages/progress.md`。

**Interfaces:**
- Consumes: 阶段 3 的最终状态（提交 `89b2509` 与 `28755f6`）。
- Produces: 静态检查结论（通过/失败与原文）。

- [ ] **Step 1: 校验七份评测配置**

Run:
```bash
cd C:/Study/shared-skills
for f in evals/*/eval.yaml; do skill-up validate "$f" || echo "FAIL: $f"; done
```
Expected: 七行 `✓ eval.yaml is valid`，无 `FAIL`。WARNING 关于 `SKILL.md not found ... falling back` 是既有布局，不影响。

- [ ] **Step 2: 跑技能测试**

Run:
```bash
cd C:/Study/shared-skills
bash tests/run.sh test-case-design
```
Expected: 末尾 `全部通过`，退出码 0。

- [ ] **Step 3: 跑三个检查模块**

Run:
```bash
cd C:/Study/shared-skills
bash checks/verify.sh test-case-design
bash checks/verify.sh rules-sync
bash checks/verify.sh skill-up-check
```
Expected: 三次都 `全部通过`，无 `FAIL`。

- [ ] **Step 4: 跑按改动挑选的入口**

Run:
```bash
cd C:/Study/shared-skills
bash checks/verify.sh --changed
```
Expected: `全部通过`；若打印「本次改动没有匹配到任何检查模块」，如实记下，不能当作静态检查已覆盖的证据。

- [ ] **Step 5: 记录结果**

把四条命令的结论与任何失败原文写进 `.superpowers/sdd/stage-plan-4-stages/progress.md` 的 Task 1 条目。

---

### Task 2: 核对跑测纪律

**Files:** 无修改；结果记入台账。

**Interfaces:**
- Consumes: `C:\Study\skill-up\skills\skill-upper\references\run-discipline.md`。
- Produces: 八条纪律的逐条核对结论。

- [ ] **Step 1: 读纪律文件**

Run:
```bash
sed -n '1,120p' "C:/Study/skill-up/skills/skill-upper/references/run-discipline.md"
```
Expected: 文件可读，包含 `What counts as passing`、`Configuring for the run`、`Running`、`Reading results and handling them` 四节。

- [ ] **Step 2: 逐条点名八条纪律**

按设计第「已核对的现状」一节的八条，逐条在文件里找到对应句子并记下位置（行号或小节名）：三遍全 PASS、按条计分且写 `1.0`、配置生成后不改、并发取最大、`agent_home: temporary`、跑前清评审项、一遍一遍跑、判据明细读 `grading.assertion_results`。

- [ ] **Step 3: 确认判据明细的字段名**

Run:
```bash
grep -n "grading.assertion_results" "C:/Study/skill-up/skills/skill-upper/references/run-discipline.md"
```
Expected: 至少一行，且上下文说的是单判官与多判官两种读法。

- [ ] **Step 4: 记录结论**

把每条命中的行号与一句结论写进台账 Task 2 条目。

---

### Task 3: 端到端跑测 plain-language

**Files:** 不修改配置；报告写入 `evals/plain-language/runs/<时间戳>/`。

**Interfaces:**
- Consumes: `evals/plain-language/eval.yaml`（12 条用例、`agent_home: temporary`、`parallelism: 12`、用例层 `pass_threshold: 1.0`、engine `claude_code`）。
- Produces: 三遍 `iteration-N/result.json` 与通过/未通过结论。

- [ ] **Step 1: 开跑前核对**

Run:
```bash
cd C:/Study/shared-skills
skill-up --version
grep -n "agent_home\|parallelism\|name: claude_code" evals/plain-language/eval.yaml
for f in evals/plain-language/cases/*.yaml; do grep -q "pass_threshold: 1.0" "$f" || echo "MISSING: $f"; done
for v in ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN OPENAI_API_KEY; do if [ -n "${!v:-}" ]; then echo "$v=set"; else echo "$v=unset"; fi; done
```
Expected: 版本 `0.17.0` 或更高；`agent_home: temporary`、`parallelism: 12`、`name: claude_code` 都在；没有 `MISSING` 行——每份用例都写了 `pass_threshold: 1.0`（只查是否写了非 `1.0` 的值会漏掉没写的，没写时默认 `0.7`）；至少一个凭据变量 `set`。只用「非空」判断，不打印值。

- [ ] **Step 2: 取这一批的时间戳**

Run:
```bash
cd C:/Study/shared-skills
ts=$(date +%Y-%m-%d-%H%M); echo "$ts"
```
Expected: 打印一个 `yyyy-MM-dd-HHmm` 形式的时间戳。三遍共用这一个值。

- [ ] **Step 3: 跑第 1 遍**

Run:
```bash
cd C:/Study/shared-skills
skill-up run evals/plain-language/eval.yaml --iteration 0 --output-dir "evals/plain-language/runs/<Step 2 的时间戳>"
```
Expected: 命令正常结束，目录下出现 `iteration-1/result.json`。单遍跑完终端不出汇总行，属正常。

- [ ] **Step 4: 读第 1 遍结果**

Run:
```bash
python -X utf8 -c "import json,sys; d=json.load(open(sys.argv[1],encoding='utf-8')); print([(c.get('case_id') or c.get('id'), c.get('status')) for c in d.get('case_results',[])])" "evals/plain-language/runs/<时间戳>/iteration-1/result.json"
```
Expected: 12 条用例、每条 `PASS`。任一条不是 `PASS`：停下，不跑第 2 遍，记录哪条用例、哪一遍、哪条判据，按设计「失败时怎么办」判归属。

- [ ] **Step 5: 跑第 2 遍**

Run:
```bash
cd C:/Study/shared-skills
skill-up run evals/plain-language/eval.yaml --iteration 0 --output-dir "evals/plain-language/runs/<时间戳>"
```
Expected: 出现 `iteration-2/result.json`；读 `iteration-2/result.json` 的 `case_results`（不是 `iteration-1`），全部 `PASS` 才继续。

- [ ] **Step 6: 跑第 3 遍**

Run:
```bash
cd C:/Study/shared-skills
skill-up run evals/plain-language/eval.yaml --iteration 0 --output-dir "evals/plain-language/runs/<时间戳>"
```
Expected: 出现 `iteration-3/result.json`；读 `iteration-3/result.json` 的 `case_results`，全部 `PASS`。

- [ ] **Step 7: 记录三遍结论**

把每一遍的用例数、非 `PASS` 条目（若有）、判据明细位置（`grading.assertion_results` 或 `judge_results[].result.assertion_results`）写进台账 Task 3 条目。三遍都全 `PASS` 才写「通过」；否则写清未通过的事实，不用「配置校验通过」代替。

---

### Task 4: 汇总与提交阶段文档

**Files:**
- Create: `.scratch/skill-up-test-case-design-adaptation/stages/stage-design-4.md`（已存在）
- Create: `.scratch/skill-up-test-case-design-adaptation/stages/stage-plan-4.md`（本文件）
- Modify: `.superpowers/sdd/stage-plan-4-stages/progress.md`（台账，已被 git 忽略）
- 不提交：`evals/plain-language/runs/` 下的报告。

**Interfaces:**
- Consumes: Task 1–3 的结论。
- Produces: 阶段 4 的验证结论与入库的阶段文档。

- [ ] **Step 1: 汇总验证结论**

在台账末尾写一条阶段结论：静态检查、纪律核对、端到端跑测各是什么结果；未运行或阻塞的项单列，不许用「通过」笼统带过。

- [ ] **Step 2: 提交阶段文档**

Run:
```bash
cd C:/Study/shared-skills
git add .scratch/skill-up-test-case-design-adaptation/stages/stage-design-4.md .scratch/skill-up-test-case-design-adaptation/stages/stage-plan-4.md
git diff --cached --name-only
git commit -m "docs(scratch): 补阶段 4 的验证设计与计划"
```
Expected: 暂存区只有这两个文件；提交成功。不推送。

- [ ] **Step 3: 核对报告没被带上**

Run:
```bash
cd C:/Study/shared-skills
git ls-tree -r --name-only HEAD -- evals | grep "runs/" || echo "报告未进 git"
```
Expected: `报告未进 git`。`git status` 只能看工作区，报告若已被提交它不会显示；这里查的是提交内容。
