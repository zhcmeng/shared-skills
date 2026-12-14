# 阶段 3 实施计划：跑测纪律与相关文档

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** 按 `stages/stage-design-3.md` 把「调试跑」与「正式验收跑」分开的规则写进 `skill-up` 的跑测纪律与 `/skill-upper` 第 6 步，同步到 `test-case-design` 的跑测文档、模板、示例与实施方案规格说明的路由句；交付前把 shared-skills 版本号抬到 `1.45.3`。

**Architecture:** `run-discipline.md` 是规则的唯一出处（英文），`SKILL.md` 第 6 步与 `test-case-design` 的文档指向它；`test-case-design` 的四份中文文档分别补调试/验收区分、模板与示例、路由句。不改 `skill-up` 代码、不改 `evals/` 与已安装副本。

**Tech Stack:** Markdown 文档（英文与中文）；Python 脚本与 shell 只用于验证。

**Spec:** `.scratch/eval-debug-subset-runs/stages/stage-design-3.md`

## Global Constraints

- 只改这八样：`C:\Study\skill-up\skills\skill-upper\references\run-discipline.md`、`C:\Study\skill-up\skills\skill-upper\SKILL.md`、`plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`、`plugin/skills/test-case-design/references/文档模板.md`、`plugin/skills/test-case-design/references/文档示例.md`、`plugin/skills/test-case-design/references/实施方案规格说明.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`。
- 不改 `skill-up` 代码与 CLI；不改 `evals/coding-workflow-rules/` 下任何文件；不改 `~/.claude/skills/skill-upper/` 已安装副本；不改 `plugin/skills/coding-workflow/`；不改 `test-case-design` 的 `SKILL.md` 与六份通用稿的栏目、格式、用词规矩；不改 `check_docs.py`、`check_landing.py` 与测试代码。
- 正式验收三遍规则不变；调试跑不计入验收；调试跑与正式批次输出目录不共用；正式验收失败修完后新开时间戳目录跑三遍。
- 事实口径：`--include-case-name` 按用例 `id` 用 Go `path.Match` 匹配，可重复；`--iteration 0` 在同一输出目录已有最大的 `iteration-N/` 后追加；调试目录是 `runs/<yyyy-MM-dd-HHmm>-debug/`；正式批次目录是 `runs/<yyyy-MM-dd-HHmm>/`。
- 文件语言：`skill-up` 的两份文档英文，新增文字照现有 Markdown 风格；`test-case-design` 的四份文档中文。
- 版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处从 `1.45.2` 一起改为 `1.45.3`，两处一致。
- 行号以实施时为准，改前先读那一段；提交与否由用户决定，提交信息不加 AI 署名。

## Review Focus

- `run-discipline.md`：保留原 `## Running` 的三遍规则与所有既有条目，只改名 `## Acceptance runs`、补新批次规则与调试跑新节；调试跑命令带 `--include-case-name`、`--iteration 0` 与 `-debug` 目录。
- `SKILL.md` 第 6 步：开头那句改成同时涵盖调试跑与验收跑；表后的新段落指向 `references/run-discipline.md`，不把规则全文复制进来；不改第 7、8 步。
- `方案说明.md` 第四节：新增段落放在现有 TMP/TEMP 命令附近，不改 TMP/TEMP 的既有结论；调试命令也带 `TMP`、`TEMP` 与 `--iteration 0`。
- `文档模板.md` 第十节与 `文档示例.md` 第七节：新增「调试跑与验收跑怎么分」与 `-debug` 报告位置，不改原有第 1–7 条/小节标题与六份通用稿的禁用词边界；范本拆开后仍能过 `check_docs.py`。
- `实施方案规格说明.md` 入口一：只改第 13 行路线句，入口二不动。
- `evals/` 全程一个文件都不动；版本号两处一致。

---

### Task 1: `skill-up` 的跑测纪律与第 6 步说明

**Files:**
- Modify: `C:\Study\skill-up\skills\skill-upper\references\run-discipline.md`
- Modify: `C:\Study\skill-up\skills\skill-upper\SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-3.md` 的「改动一」「改动二」。
- Produces: `run-discipline.md` 的 `## Debugging runs` 与 `## Acceptance runs` 规则；`SKILL.md` 第 6 步的同步说明。Task 3 的文档口径以这里为准。

- [x] **Step 1: 读待改的两份文件**

读 `C:\Study\skill-up\skills\skill-upper\references\run-discipline.md` 第 1–100 行（全文），读 `C:\Study\skill-up\skills\skill-upper\SKILL.md` 第 290–330 行（Step 6）。行号以实施时为准。

- [x] **Step 2: `run-discipline.md` 新增 `## Debugging runs`**

在 `## Configuring for the run` 与 `## Running` 之间插入下面一节（英文，格式与现有条目一致）：

```markdown
## Debugging runs

**While fixing a failing case or changing the skill under test, do not rerun the
whole batch.** Run only the failed or changed cases as a debugging run:

```
skill-up run <path to eval.yaml> --include-case-name <case-id> --iteration 0 --output-dir evals/<skill>/runs/<yyyy-MM-dd-HHmm>-debug
```

- **Select cases by `id`.** A failed case's `case_id` in the latest
  `result.json` is the case's `id` in its YAML file. `--include-case-name` takes
  a Go `path.Match` glob and can be repeated: pass one flag per failed or changed
  case, or a pattern that covers them. `--dry-run` lists the selected cases
  before an agent starts.
- **Keep debugging runs out of the acceptance batch.** Give them their own
  `-debug` output directory. They are not part of a batch and do not count
  toward the three passes.
- **Run only the failed or changed cases first, whichever side changed.** This
  holds whether the fix changes a case's criteria or configuration, or the skill
  under test. If a change plainly affects every case, going straight to an
  acceptance batch is allowed; the acceptance runs are what recheck the full set.
- **Debugging runs do not pass or fail a batch.** Any `status` other than
  `PASS` in a debugging run is not a pass; keep fixing and rerun the relevant
  cases. `--iteration 0` appends `iteration-N/` inside the `-debug` directory as
  usual.
```

- [x] **Step 3: `run-discipline.md` 改 `## Running` 与结果处理段**

1. 把 `## Running` 标题改为 `## Acceptance runs`。
2. 把开头句改为：

   ```markdown
   **One pass at a time**, each with `--iteration 0` and the same `--output-dir`
   across the three passes of one batch:
   ```

3. 在「Look at the result before starting the next pass」之后加一条：

   ```markdown
   - **A failed acceptance batch stays as it is.** After fixing a case or the
     skill, start a new acceptance batch in a new timestamp directory and run
     three fresh passes from the first. Do not append the rerun to the failed
     batch directory, and do not mix debugging runs into it.
   ```

4. 在 `## Reading results and handling them` 末段，把「One failed pass means...」那一条替换为：

   ```markdown
   - **One failed pass means the batch has not passed.** Record which case, which
     pass, which criterion. Whether to change the criterion or the skill is a
     separate decision for the user; after they decide, fix and start a new
     acceptance batch with three fresh passes.
   ```

其余条目不动。

- [x] **Step 4: `SKILL.md` 第 6 步改两处**

1. 把 `### Step 6: Run the evaluation` 下第一句改为：

   ```markdown
   This project's run discipline — debugging runs for failed or changed cases, and the three full acceptance passes with what counts as passing — is in `references/run-discipline.md`. Read it before the first run.
   ```

2. 在 Step 6 命令表之后、`Exit `0` = all passed` 之前加一段：

   ```markdown
   While fixing a failing case or changing the skill under test, run only the failed or changed cases as a debugging run: `--include-case-name <case-id>` (repeatable; matches the case's `id`) with output under a separate `runs/<yyyy-MM-dd-HHmm>-debug/` directory. Debugging runs do not count toward acceptance. Acceptance still runs the full selected suite three times, one pass at a time, in a fresh `runs/<yyyy-MM-dd-HHmm>/` directory; after a failed acceptance pass, fix and start a new timestamp directory for three fresh passes. See `references/run-discipline.md` for the commands and rules.
   ```

表里的 `Subset` 行保留，Step 7、8 不改。

- [x] **Step 5: 验证 Task 1**

Run: `grep -n "^## " "C:/Study/skill-up/skills/skill-upper/references/run-discipline.md"`

Expected: 有 `## Debugging runs` 与 `## Acceptance runs`，没有旧 `## Running`。

Run: `grep -n "include-case-name\|-debug\|new timestamp directory\|three fresh passes\|go path.Match\|Go" "C:/Study/skill-up/skills/skill-upper/references/run-discipline.md" "C:/Study/skill-up/skills/skill-upper/SKILL.md"`

Expected: 两份文档都有调试跑与验收跑关键句。

Run: `git -C C:/Study/skill-up status --short`

Expected: 只有 `skills/skill-upper/references/run-discipline.md` 与 `skills/skill-upper/SKILL.md` 两处改动。

---

### Task 2: `test-case-design` 的四份文档

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`
- Modify: `plugin/skills/test-case-design/references/文档模板.md`
- Modify: `plugin/skills/test-case-design/references/文档示例.md`
- Modify: `plugin/skills/test-case-design/references/实施方案规格说明.md`

**Interfaces:**
- Consumes: Task 1 的规则口径；`stages/stage-design-3.md` 的「改动三」至「改动六」。
- Produces: `方案说明.md` 第四节的调试/验收区分与命令示例；`文档模板.md` 第十节与 `文档示例.md` 第七节的对应内容；`实施方案规格说明.md` 入口一的路线句。Task 3 的验证覆盖这些文档。

- [x] **Step 1: 读待改的四份文件**

读 `C:\Study\shared-skills\plugin\skills\test-case-design\references\评测方案\skill-up\方案说明.md` 第 41–65 行；读 `plugin/skills/test-case-design/references/文档模板.md` 第 370–440 行；读 `plugin/skills/test-case-design/references/文档示例.md` 第 270–290 行；读 `plugin/skills/test-case-design/references/实施方案规格说明.md` 第 1–20 行。行号以实施时为准。

- [x] **Step 2: 改 `方案说明.md` 第四节**

在现有第一个命令块之后补：

```markdown
跑测分两种：调试跑与正式验收跑，细则见 `/skill-upper` 的 `references/run-discipline.md`。

- **调试跑**：修一条或几条 TC，或改被测技能后，先用 `--include-case-name <失败用例 id>` 只跑失败或改动的用例，输出目录用 `<eval 根>/runs/<yyyy-MM-dd-HHmm>-debug`。失败用例 id 从最近 `result.json` 的 `case_id` 取，可重复传多个 `--include-case-name`；调试跑结果不计入验收。改动明显会影响全部用例时，可直接进正式验收。
- **正式验收跑**：在 `runs/<yyyy-MM-dd-HHmm>/` 里用 `--iteration 0` 一遍一遍全量跑三遍；任一遍有非 `PASS`（含 `ERROR`）就停下，修完后新开时间戳目录重跑三遍，原失败批次保留。调试跑与验收跑的输出目录不能共用，同一目录下 `--iteration 0` 会接着追加 `iteration-N`。

调试跑的命令行（`TMP`、`TEMP` 同上）：

```bash
TMP='<干净目录>' TEMP='<干净目录>' \
  skill-up run <eval.yaml 的路径> --include-case-name <失败用例 id> \
    --iteration 0 --output-dir <eval 根>/runs/<yyyy-MM-dd-HHmm>-debug
```
```

现有 TMP/TEMP 两条命令及相关说明不变。

- [x] **Step 3: 改 `文档模板.md` 第十节**

1. 在「**说明**——散文写清这套方案怎么落地：」的「这一批能不能并发」条目之后加：

   ```markdown
   - **调试跑与验收跑怎么分**：调试期只跑失败或改动的用例，用 `--include-case-name <失败用例 id>`，输出另放 `runs/<yyyy-MM-dd-HHmm>-debug/`，不计入验收；正式验收仍在 `runs/<yyyy-MM-dd-HHmm>/` 全量跑三遍，任一遍不是 `PASS`（含 `ERROR`）就停下，修完新开时间戳目录从第一遍重跑三遍；两种输出目录不能共用。跑法见 `/skill-upper` 技能里的跑测纪律
   ```

2. 把 `**报告落在哪**` 一句改为：

   ```markdown
   **报告落在哪**：`runs/<yyyy-MM-dd-HHmm>`（一批一个时间戳；调试跑另放 `runs/<yyyy-MM-dd-HHmm>-debug`，不计入验收），`runs/` 不进 git；跑法与 `--output-dir` 怎么传见 `/skill-upper` 技能里的跑测纪律。
   ```

3. 在 `runs/` 目录树中，正式批次之前加：

   ```text
   │   ├── 2026-09-30-1410-debug/ 调试跑（只跑失败或改动的用例，不计入验收）
   │   │   └── iteration-1/
   ```

- [x] **Step 4: 改 `文档示例.md` 第七节**

1. 在 `#### 1.2 说明` 的 `**7. 跑不了原样的那几条**` 之后、`**报告落在哪**` 之前加：

   ```markdown
   **8. 调试跑与验收跑怎么分**

   修单条 TC 时，用 `--include-case-name <失败用例 id>` 只跑失败或改动的用例，输出放 `runs/<yyyy-MM-dd-HHmm>-debug/`，不计入验收；正式验收在 `runs/<yyyy-MM-dd-HHmm>/` 里全量跑三遍，任一遍不是 `PASS`（含 `ERROR`）就停下，修完新开时间戳目录重跑三遍；两种输出目录不能共用。
   ```

2. 把示例的 `**报告落在哪**` 一句改为：

   ```markdown
   **报告落在哪**：`runs/<yyyy-MM-dd-HHmm>`（一批一个时间戳；调试跑另放 `runs/<yyyy-MM-dd-HHmm>-debug`，不计入验收），`runs/` 不进 git；跑法与 `--output-dir` 怎么传见 `/skill-upper` 技能里的跑测纪律。
   ```

- [x] **Step 5: 改 `实施方案规格说明.md` 入口一**

第 13 行里，在「方案说明第四节写跑测命令怎么带 `TMP`、`TEMP`（运行目录放到用户主目录和仓库之外）」之后补「以及调试跑与正式验收跑的区分（`--include-case-name`、`-debug` 输出目录、失败后新开批次）」，其余文字与入口二不动。

- [x] **Step 6: 验证 Task 2**

Run: `grep -n "调试跑\|验收跑\|include-case-name\|-debug\|iteration 0\|新开时间戳" "C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md" "C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md" "C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md" "C:/Study/shared-skills/plugin/skills/test-case-design/references/实施方案规格说明.md"`

Expected: 四份文档都有相关命中；`方案说明.md` 第四节有调试命令示例。

Run: `grep -n "调试跑与验收跑怎么分" "C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md" "C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md"`

Expected: 模板与示例各命中一处。

Run: `git -C C:/Study/shared-skills status --short`

Expected: 除 `.scratch/eval-debug-subset-runs/` 外，只有四份目标文档改动；`evals/` 下没有改动。

---

### Task 3: 版本号、检查与交付报告

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`
- 不改其他文件；验证产物放 `.tmp/` 时用完删除。

**Interfaces:**
- Consumes: Task 1、2 的改动。
- Produces: 验收口径第 1–5 条的验证记录与最终报告。

- [x] **Step 1: 两处版本号从 `1.45.2` 改为 `1.45.3`**

读 `plugin/.claude-plugin/plugin.json` 第 4 行与 `.claude-plugin/marketplace.json` 第 9 行，各改 `"version": "1.45.2"` 为 `"version": "1.45.3"`；两处保持一致。

- [x] **Step 2: 跑版本一致性与文档测试**

Run: `cd C:/Study/shared-skills && bash checks/verify.d/70-version-consistency.sh`

Expected: 退出码 0，两处版本一致。

Run: `cd C:/Study/shared-skills && python -I -X utf8 tests/test-case-design/test_check_docs.py`

Expected: 全部通过。

Run: `cd C:/Study/shared-skills && python -I -X utf8 tests/test-case-design/test_example.py`

Expected: 全部通过（含模板/范本契约、禁用词与 `runs/` 检查）。

- [x] **Step 3: 跑全量检查并记录外部失败**

Run: `cd C:/Study/shared-skills && bash checks/verify.sh`

Expected: 若全部通过则记通过；若出现与本次无关的外部失败（例如 `evals/coding-workflow-rules/eval.local.yaml` 的 `skill-up validate` 引用缺失用例文件），如实记录失败内容，不与本次改动混淆；本次改动自身的检查应为通过。

- [x] **Step 4: 核对范围与事实**

Run: `git -C C:/Study/shared-skills diff --name-only`

Expected: 只有目标文档、两份版本文件与 `.scratch/eval-debug-subset-runs/` 下的本批文档；没有 `evals/` 下改动。

Run: `git -C C:/Study/skill-up diff --name-only`

Expected: 只有 `skills/skill-upper/references/run-discipline.md` 与 `skills/skill-upper/SKILL.md`。

Run: `grep -rn "include-case-name" "C:/Study/skill-up/skills/skill-upper/references/run-discipline.md" "C:/Study/skill-up/skills/skill-upper/SKILL.md" "C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md" "C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md"`

Expected: 规则处与引用处都能查到；无对 `evals/` 的改动。

- [x] **Step 5: 报告**

报告写明：改了哪些文件（含新建版本号改动）、验证命令与结果、`evals/` 下的任何外部失败、`~/.claude/skills/skill-upper/` 与 `evals/coding-workflow-rules/` 未改。提交与否待用户决定，提交信息不加 AI 署名。
