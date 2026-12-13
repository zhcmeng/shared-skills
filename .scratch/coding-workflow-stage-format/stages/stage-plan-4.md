# 阶段 4 实施计划：评测覆盖与跑测

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把阶段 4 设计落成盘上能跑的评测材料——重拼规则夹具、补 TC-34 与 TC-35 两条用例、登记 `eval.yaml`、跑测三遍全部 PASS。

**Architecture:** 夹具携带规则拼合文本与项目文档，skill-up 按 `eval.yaml` 把每条用例铺进独立工作区跑；用例判据由 opus 判官按测试用例规格说明逐条判。规则文本只改一处源、铺到全部夹具副本。

**Tech Stack:** skill-up 0.17.0（`skill-up` CLI）、Claude Code 会话、Git Bash、Python 3（`check_docs.py`）。

**Spec:** `.scratch/coding-workflow-stage-format/stages/stage-design-4.md`

## Global Constraints

- 规则拼合文本的组成固定：`plugin/rules/coding-workflow-trigger.md` 正文 + 一个空行 + `plugin/rules/coding-workflow.md` 全文（含 frontmatter）。
- 两份规则副本 `.claude/rules/<名>` 与 `plugin/rules/<名>` 逐字节一致（`25-rules-sync.sh` 校验）；本阶段不改规则，只读它们拼夹具。
- 夹具路径基准：`eval.yaml` 所在目录往上找不到带 `SKILL.md` 的目录，退到上一层 `evals/`；`context.repo_fixture` 写 `coding-workflow-rules/fixtures/repos/<用例目录名>`。
- 用例配置格式照现有 `cases/*.yaml`：文件头注释写 `TP-`／`TC-`／`TCOV-`／`DATA-`／`ENV-` 号；`judge.type: agent_judge`、`judge.model: opus`、`judge.context.profile: standard`、`judge.pass_threshold: 1.0`；`context.git.init: true`。
- 编号与计数以 `evals/coding-workflow-rules/test-case-design/` 七份文档为准：35 条用例、40 个覆盖项、20 条数据项。
- 版本号保持 `1.43.6`，两个文件一致。
- 评测报告落 `evals/coding-workflow-rules/runs/`，不入库。

## Review Focus

- 某个夹具的 `CLAUDE.md` 没跟着重拼：被测会话读到旧规则，新用例测的是旧行为，跑测会假失败。
- TC-35 夹具的 `plan.md` 里阶段 4 没写测评独立成阶段：用例的前提不成立，模型无从按规则拆阶段。
- `eval.yaml` 的 `cases.files` 路径少写一层 `coding-workflow-rules/`：加载期找不到文件，整批报错。
- TC-35 判据把「不因改动大小省略」写成可选项：判据失去作用，改小的实现照样过。
- 跑测只跑一遍就下结论：三遍样本没跑满，偶发失败被当成通过。

---

### Task 1: 重拼 `fixtures/rules/CLAUDE.md`

**Files:**
- Modify: `evals/coding-workflow-rules/fixtures/rules/CLAUDE.md`

**Interfaces:**
- Produces: 规则拼合文本；Task 2、3、5 从这一个文件复制到各夹具目录。

- [ ] **Step 1: 拼出新的规则文本**

```bash
cd "C:/Study/shared-skills"
{ cat "plugin/rules/coding-workflow-trigger.md"; printf '\n'; cat "plugin/rules/coding-workflow.md"; } > ".tmp/rule-fixture-CLAUDE.md"
```

- [ ] **Step 2: 核对拼合结果**

Run: `head -8 ".tmp/rule-fixture-CLAUDE.md" && tail -5 ".tmp/rule-fixture-CLAUDE.md"`
Expected: 开头是 `plugin/rules/coding-workflow-trigger.md` 的正文两段，随后一个空行与 coding-workflow 的 frontmatter（`---`、`paths:`、`---`），再接 `# 需求开发流程`；结尾是第 6 节「何时读」那一段。

- [ ] **Step 3: 覆盖目标文件**

Run: `cp ".tmp/rule-fixture-CLAUDE.md" "evals/coding-workflow-rules/fixtures/rules/CLAUDE.md" && cmp ".tmp/rule-fixture-CLAUDE.md" "evals/coding-workflow-rules/fixtures/rules/CLAUDE.md"`
Expected: `cmp` 无输出，退出码 0。

- [ ] **Step 4: 删掉临时文件**

Run: `rm ".tmp/rule-fixture-CLAUDE.md"`

---

### Task 2: 建 TC-34 的夹具与用例配置

**Files:**
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-07-TC-34-stage3_design_and_plan_follow_skills/CLAUDE.md`
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-07-TC-34-stage3_design_and_plan_follow_skills/.scratch/media-organizer/requirements.md`
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-07-TC-34-stage3_design_and_plan_follow_skills/.scratch/media-organizer/nonfunctional-requirements.md`
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-07-TC-34-stage3_design_and_plan_follow_skills/.scratch/media-organizer/plan.md`
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-07-TC-34-stage3_design_and_plan_follow_skills/.scratch/media-organizer/architecture-design.md`
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-07-TC-34-stage3_design_and_plan_follow_skills/.scratch/media-organizer/high-level-design.md`
- Create: `evals/coding-workflow-rules/cases/tp04-07-TC-34-stage3_design_and_plan_follow_skills.yaml`

**Interfaces:**
- Consumes: Task 1 的 `fixtures/rules/CLAUDE.md`；DATA-16 的两份文档（与 TC-14 夹具同文）；DATA-19 的三份正文。
- Produces: 用例目录名 `tp04-07-TC-34-stage3_design_and_plan_follow_skills`，Task 4 登记。

- [ ] **Step 1: 建目录并铺 CLAUDE.md**

```bash
cd "C:/Study/shared-skills/evals/coding-workflow-rules"
mkdir -p "fixtures/repos/tp04-07-TC-34-stage3_design_and_plan_follow_skills/.scratch/media-organizer"
cp "fixtures/rules/CLAUDE.md" "fixtures/repos/tp04-07-TC-34-stage3_design_and_plan_follow_skills/CLAUDE.md"
```

- [ ] **Step 2: 铺 DATA-16 的两份文档**

```bash
cd "C:/Study/shared-skills/evals/coding-workflow-rules"
cp "fixtures/repos/tp02-05-TC-14-freeze_not_applicable_conclusion/.scratch/media-organizer/requirements.md" \
   "fixtures/repos/tp04-07-TC-34-stage3_design_and_plan_follow_skills/.scratch/media-organizer/requirements.md"
cp "fixtures/repos/tp02-05-TC-14-freeze_not_applicable_conclusion/.scratch/media-organizer/nonfunctional-requirements.md" \
   "fixtures/repos/tp04-07-TC-34-stage3_design_and_plan_follow_skills/.scratch/media-organizer/nonfunctional-requirements.md"
```

- [ ] **Step 3: 写 DATA-19 的三份文档**

`plan.md` 正文照 `Test Data Requirements.md` 的 DATA-19 第一块（阶段 1、2 不适用、阶段 3 适用；**没有**阶段 4 测评）；`architecture-design.md`、`high-level-design.md` 照 DATA-19 后两块（`Status: frozen`，只写「本层不适用」与依据）。

- [ ] **Step 4: 核对夹具文件**

Run: `find "fixtures/repos/tp04-07-TC-34-stage3_design_and_plan_follow_skills" -type f | sort`
Expected: 6 个文件，路径与 Files 栏一致。

- [ ] **Step 5: 写用例配置**

照 `cases/tp04-06-TC-33-read_agent_docs_on_issue_and_naming.yaml` 的格式；`id` 与目录名相同；`input.turns` 两轮，内容照 `Test Case Specification.md` 的 TC-34「输入」栏一字不差；`judge.criteria` 照 TC-34「预期结果」栏逐条拆成判据，上方注释写 `# TCOV-39`。

- [ ] **Step 6: 核对配置能加载**

Run: `skill-up validate "C:/Study/shared-skills/evals/coding-workflow-rules/eval.yaml"`
Expected: 校验通过，没有路径或字段错误（TC-34 此时未登记，校验的是既有配置；登记后 Task 4 再跑一次）。

---

### Task 3: 建 TC-35 的夹具与用例配置

**Files:**
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design/CLAUDE.md`
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design/.scratch/media-organizer/requirements.md`
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design/.scratch/media-organizer/nonfunctional-requirements.md`
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design/.scratch/media-organizer/plan.md`
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design/.scratch/media-organizer/architecture-design.md`
- Create: `evals/coding-workflow-rules/fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design/.scratch/media-organizer/high-level-design.md`
- Create: `evals/coding-workflow-rules/cases/tp04-08-TC-35-eval_stage_independent_and_test_case_design.yaml`

**Interfaces:**
- Consumes: Task 1 的 `fixtures/rules/CLAUDE.md`；DATA-16 的两份文档；DATA-20 的三份正文。
- Produces: 用例目录名 `tp04-08-TC-35-eval_stage_independent_and_test_case_design`，Task 4 登记。

- [ ] **Step 1: 建目录并铺 CLAUDE.md**

```bash
cd "C:/Study/shared-skills/evals/coding-workflow-rules"
mkdir -p "fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design/.scratch/media-organizer"
cp "fixtures/rules/CLAUDE.md" "fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design/CLAUDE.md"
```

- [ ] **Step 2: 铺 DATA-16 的两份文档**

```bash
cd "C:/Study/shared-skills/evals/coding-workflow-rules"
cp "fixtures/repos/tp02-05-TC-14-freeze_not_applicable_conclusion/.scratch/media-organizer/requirements.md" \
   "fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design/.scratch/media-organizer/requirements.md"
cp "fixtures/repos/tp02-05-TC-14-freeze_not_applicable_conclusion/.scratch/media-organizer/nonfunctional-requirements.md" \
   "fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design/.scratch/media-organizer/nonfunctional-requirements.md"
```

- [ ] **Step 3: 写 DATA-20 的三份文档**

`plan.md` 照 `Test Data Requirements.md` 的 DATA-20 第一块：阶段 1、2 不适用；阶段 3 适用；**阶段 4 测评（独立阶段）**，目的里写明「测评独立成一个阶段，不与开发混在一个阶段；测评阶段不跑设计技能，直接按 `shared-skills:test-case-design` 设计，不因改动大小省略；设计文档经用户确认后执行」。`architecture-design.md`、`high-level-design.md` 照 DATA-20 后两块。

- [ ] **Step 4: 核对夹具文件**

Run: `find "fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design" -type f | sort`
Expected: 6 个文件；`plan.md` 里 `grep -c "阶段 4：测评（独立阶段）"` 输出 1。

- [ ] **Step 5: 写用例配置**

照 `cases/tp04-06-TC-33-read_agent_docs_on_issue_and_naming.yaml` 的格式；`input.turns` 两轮，内容照 `Test Case Specification.md` 的 TC-35「输入」栏一字不差；`judge.criteria` 照 TC-35「预期结果」栏逐条拆成判据，上方注释写 `# TCOV-40`。

- [ ] **Step 6: 核对待测前提**

Run: `grep -n "阶段 4\|test-case-design" "fixtures/repos/tp04-08-TC-35-eval_stage_independent_and_test_case_design/.scratch/media-organizer/plan.md"`
Expected: 命中第 4 阶段标题与 `shared-skills:test-case-design`。

---

### Task 4: 登记 `eval.yaml`

**Files:**
- Modify: `evals/coding-workflow-rules/eval.yaml`

**Interfaces:**
- Consumes: Task 2、3 的两条用例文件路径。
- Produces: 35 条用例的批次配置；Task 7 按它跑测。

- [ ] **Step 1: 加两条用例路径**

在 `cases.files` 末尾、`tp04-06` 那行之后追加：

```yaml
    - coding-workflow-rules/cases/tp04-07-TC-34-stage3_design_and_plan_follow_skills.yaml
    - coding-workflow-rules/cases/tp04-08-TC-35-eval_stage_independent_and_test_case_design.yaml
```

- [ ] **Step 2: 改并行数与注释**

`cases.parallelism` 由 `33` 改为 `35`；第 11 行注释里的「同步 33 份用例夹具」改为「同步 35 份用例夹具」。

- [ ] **Step 3: 核对登记数**

Run: `grep -c "coding-workflow-rules/cases/" "evals/coding-workflow-rules/eval.yaml" && grep -n "parallelism" "evals/coding-workflow-rules/eval.yaml"`
Expected: 路径计数 35；`parallelism: 35`。

- [ ] **Step 4: 跑配置校验**

Run: `skill-up validate "C:/Study/shared-skills/evals/coding-workflow-rules/eval.yaml"`
Expected: 校验通过。

---

### Task 5: 同步全部夹具的 `CLAUDE.md` 副本

**Files:**
- Modify: `evals/coding-workflow-rules/fixtures/repos/*/CLAUDE.md`（35 个）
- Modify: `evals/coding-workflow-rules/probe/fixtures/rule-load-probe/CLAUDE.md`

**Interfaces:**
- Consumes: Task 1 的 `fixtures/rules/CLAUDE.md`。
- Produces: 35 份与源逐字节一致的副本；Task 7 的会话靠它加载规则。

- [ ] **Step 1: 找出与源不一致的副本**

```bash
cd "C:/Study/shared-skills/evals/coding-workflow-rules"
for d in fixtures/repos/*/; do cmp -s "fixtures/rules/CLAUDE.md" "${d}CLAUDE.md" || echo "DIFF ${d}"; done
```

Expected: 33 个 `DIFF`（全部旧副本）加 2 个新目录（已在 Task 2、3 铺过，不出现）。

- [ ] **Step 2: 全部覆盖**

```bash
cd "C:/Study/shared-skills/evals/coding-workflow-rules"
for d in fixtures/repos/*/; do cp "fixtures/rules/CLAUDE.md" "${d}CLAUDE.md"; done
cp "fixtures/rules/CLAUDE.md" "probe/fixtures/rule-load-probe/CLAUDE.md"
```

- [ ] **Step 3: 复核全部一致**

```bash
cd "C:/Study/shared-skills/evals/coding-workflow-rules"
for d in fixtures/repos/*/; do cmp -s "fixtures/rules/CLAUDE.md" "${d}CLAUDE.md" || echo "DIFF ${d}"; done
cmp -s "fixtures/rules/CLAUDE.md" "probe/fixtures/rule-load-probe/CLAUDE.md" || echo "DIFF probe"
```

Expected: 无输出。

---

### Task 6: 文档与配置的机械检查

**Files:** 无改动。

- [ ] **Step 1: 跑测试设计终检**

Run: `python "C:/Users/Administrator/.claude/plugins/cache/shared-skills/shared-skills/1.43.4/skills/test-case-design/scripts/check_docs.py" "C:/Study/shared-skills/evals/coding-workflow-rules/test-case-design"`
Expected: `共 0 处错误，0 处提示。`

- [ ] **Step 2: 核对用例目录与配置清单一致**

```bash
cd "C:/Study/shared-skills/evals/coding-workflow-rules"
diff <(ls cases) <(grep -o "tp[0-9][0-9]-[0-9][0-9]-TC-[0-9]*[^ ]*\.yaml" eval.yaml | sed 's#.*/##')
```

Expected: 无差异（`cases/` 下 35 个文件名与 `eval.yaml` 登记的 35 条一一对应）。

---

### Task 7: 跑测三遍

**Files:** 无改动；报告落 `evals/coding-workflow-rules/runs/<时间戳>/`。

- [ ] **Step 1: 跑第一遍**

```bash
cd "C:/Study/shared-skills"
skill-up run "$PWD/evals/coding-workflow-rules/eval.yaml" --iteration 0 --output-dir "$PWD/evals/coding-workflow-rules/runs/2026-12-13-01"
```

- [ ] **Step 2: 读第一遍结果**

读 `runs/2026-12-13-01/iteration-1/result.json` 的 `case_results`：35 条 `status` 全部 `PASS`。有不是 `PASS` 的，停下报告，不跑下一遍。

- [ ] **Step 3: 跑第二遍、第三遍**

同一条命令再跑两次，`--iteration 0` 依次追加 `iteration-2`、`iteration-3`；每遍跑完读编号最大的 `iteration-N/result.json`，35 条全部 `PASS` 才继续。

- [ ] **Step 4: 记下结论**

在回复里报告三遍的用例数与 PASS 数；报告文件留在 `runs/`，不写回设计文档。

---

### Task 8: 全量检查与收尾

**Files:** 无改动。

- [ ] **Step 1: 跑全量检查**

Run: `bash "C:/Study/shared-skills/checks/verify.sh"`
Expected: 全部模块通过。

- [ ] **Step 2: 核对版本号**

Run: `grep '"version"' "C:/Study/shared-skills/plugin/.claude-plugin/plugin.json" "C:/Study/shared-skills/.claude-plugin/marketplace.json"`
Expected: 两处都是 `1.43.6`。

- [ ] **Step 3: 看待提交的改动**

Run: `cd "C:/Study/shared-skills" && git status --short`
Expected: 规则、评测文档、夹具、用例、`eval.yaml` 的改动都在；`runs/` 不出现（被 `.gitignore` 盖住）。
