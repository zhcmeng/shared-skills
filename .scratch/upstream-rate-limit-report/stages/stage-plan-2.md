# 评测分三遍跑，出错即停 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** 评测从「一次命令跑完三遍」改成「一遍一遍跑，任一遍有 FAIL 或 ERROR 就停下报告」，口径不变。

**Architecture:** 只改文字。规则文件第 15–16 行的跑法段换成两段，项目级副本逐字同步；`文档模板.md` 与 `文档示例.md` 里提到 `--iteration 3` 的三处改成三遍分跑。不改 skill-up 工具，不改口径，不抬版本号。

**Tech Stack:** Markdown、Git、`checks/verify.sh`。

**Spec:** [阶段 2 设计](stage-design-2.md)

## Global Constraints

全阶段都遵守：

- 文字照设计文档里写的原文落，不改写、不增删。
- 改文件用 Edit / Write，不用 Bash 改写。
- 正文不用 emoji 这类非 BMP 字符。
- 规则文件的两份副本 `plugin/rules/skill-up-run-pass-criteria.md` 与 `.claude/rules/skill-up-run-pass-criteria.md` 必须逐字一致；`paths:` 声明不动。
- 口径不变：第 13 行「默认跑 3 遍……这一批才算通过」与第 22–24 行不动。
- 版本号不抬：阶段 1 已把两处抬到 1.39.1，这批内容共用这一个号。
- **提交里不要带 `checks/` 下的文件**：`80-module-picker.sh` 的修正还没合进 main，提交时碰到 `checks/` 会让 80 模块在提交前钩子里再跑一次，把仓库配置改坏。本计划改的五个文件都不在 `checks/` 下。
- 提交要用户授权。没有授权就不提交，在 `plan.md` 阶段 2 注明「未提交」。
- 主工作目录停在 main 分支，不切分支、不建 worktree。

## Review Focus

下面五种易错情形，各由所属任务的步骤验证：

1. 规则文件第 13 行的口径、第 22–24 行或末尾四段被顺手改掉：任务 1 步骤 3 用 `git diff` 核对。
2. 项目级副本漏改或改得不一样：`checks/verify.sh rules` 会判失败：任务 1 步骤 5。
3. `文档示例.md` 的命令块只改了 `--iteration 3` 那一行、没补成三行：任务 2 步骤 6 用 `git diff` 核对。
4. `文档模板.md` 第 427 行那段后面的「改完重新跑 3 遍」或 ERROR 那句被误删：任务 2 步骤 6 用 `git diff` 核对。
5. `usage-notes.md`、`README.md`、`plugin.json` 被顺手改：任务 3 步骤 1 用 `git diff --name-only` 核对。

---

### Task 1：规则文件跑法段与项目级副本

**文件**

- 修改 `plugin/rules/skill-up-run-pass-criteria.md` 第 15–16 行
- 修改 `.claude/rules/skill-up-run-pass-criteria.md` 第 15–16 行

**输入与产出：** 输入是阶段设计的「规则文件」一节。产出是两份逐字一致的规则文件，第 15–16 行换成设计里的两段。

- [ ] **步骤 1：读现在的规则文件。** 用 Read 读 `C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md`，确认第 15–16 行是现在这两行：

  ```markdown
  跑法是 `skill-up run <配置路径> --iteration 3`：三个样本落进 `iteration-1` 到 `iteration-3`，终端给每条用例一行汇总，
  形如 `case_a: 3 trials, 2 PASS, 1 FAIL -> flaky`。判定就看这些行——有一条用例不是 3 次全 PASS，这一批就不算通过。
  ```

- [ ] **步骤 2：把第 15–16 行换成下面两段。** 用 Edit 改 `C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md`，old_string 是步骤 1 那两行，new_string 是下面六行：

  ```markdown
  **分三遍跑，一遍一遍来。**每遍跑 `skill-up run <配置路径> --iteration 0 --output-dir <这一批的目录>`，三遍用同一个 `--output-dir`。
  `--iteration 0` 会接在目录里已有的 `iteration-N` 后面，所以三次分别落进 `iteration-1`、`iteration-2`、`iteration-3`。
  不用 `--iteration 3`：那条命令跑完三遍才返回，中间出了错停不下来。

  **每遍跑完先看结果，有错就停。**读 `<这一批的目录>/iteration-N/result.json` 的 `case_results`，只要有一条 `status` 不是 `PASS`，
  这一批就是没通过：停下，不跑下一遍。FAIL 照实记下哪条用例、哪条判据没过；ERROR 报报错原文、已经收集到的证据、可选做法。都等用户决定。
  ```

- [ ] **步骤 3：核对口径与别的段落没动。**

  运行：

  ```bash
  git -C C:/Study/shared-skills diff -- plugin/rules/skill-up-run-pass-criteria.md
  ```

  预期：diff 里只有第 15–16 行换成步骤 2 那六行。第 1–9 行的 `paths:` 声明、第 13 行、第 22–24 行、第 26–32 行都不出现在 diff 里。

- [ ] **步骤 4：把整份文件复制到项目级副本。** 用 Read 读改完的 `plugin/rules/skill-up-run-pass-criteria.md` 全文，用 Write 把同样内容写进 `C:/Study/shared-skills/.claude/rules/skill-up-run-pass-criteria.md`。两份逐字一致。

- [ ] **步骤 5：跑规则同步检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh rules
  ```

  预期：末尾一行是「全部通过」，退出码 0。失败信息里若出现「`.claude/rules/skill-up-run-pass-criteria.md` 与 `plugin/rules/skill-up-run-pass-criteria.md` 内容不一致」，回到步骤 4 重做。

- [ ] **步骤 6：提交（需用户授权）。** 授权后运行：

  ```bash
  git -C C:/Study/shared-skills add plugin/rules/skill-up-run-pass-criteria.md .claude/rules/skill-up-run-pass-criteria.md
  git -C C:/Study/shared-skills commit -m "fix(rules): 评测改为分三遍跑，有错即停"
  ```

  提交信息不加任何署名行。

### Task 2：两处技能文档

**文件**

- 修改 `plugin/skills/test-case-design/references/文档模板.md` 第 427 行
- 修改 `plugin/skills/test-case-design/references/文档示例.md` 第 287、290、294 行

**输入与产出：** 输入是阶段设计的两个小节。产出是三处不再出现 `--iteration 3`，改成分三遍跑的写法。

- [ ] **步骤 1：读三处的原文。** 用 Read 读 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md` 第 427 行，读 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md` 第 281–294 行，确认现在文字与设计文档里「现在」那一栏一致。

- [ ] **步骤 2：改文档模板。** 用 Edit 改 `文档模板.md`：

  - old_string：`**同一批默认跑 3 遍，3 遍都 100% 通过才算通过。**跑法是 \`skill-up run <配置路径> --iteration 3\`：3 个样本落进 \`iteration-1\` 到 \`iteration-3\`。`
  - new_string：`**同一批默认跑 3 遍，3 遍都 100% 通过才算通过。**跑法是分三遍跑：每遍 \`skill-up run <配置路径> --iteration 0 --output-dir <这一批的目录>\`，三遍用同一个 \`--output-dir\`，三次分别落进 \`iteration-1\` 到 \`iteration-3\`；每遍跑完读 \`<这一批的目录>/iteration-N/result.json\` 的 \`case_results\`，有哪条 \`status\` 不是 \`PASS\` 就停下报告，不跑下一遍。`

- [ ] **步骤 3：改文档示例的命令块。** 用 Edit 改 `文档示例.md`：

  - old_string：
    ````
    skill-up run evals/login/eval.yaml --iteration 3 --output-dir "evals/login/runs/$ts"
    ````
  - new_string：
    ````
    skill-up run evals/login/eval.yaml --iteration 0 --output-dir "evals/login/runs/$ts"
    skill-up run evals/login/eval.yaml --iteration 0 --output-dir "evals/login/runs/$ts"
    skill-up run evals/login/eval.yaml --iteration 0 --output-dir "evals/login/runs/$ts"
    ````

- [ ] **步骤 4：改文档示例第 290 行。** 用 Edit 改 `文档示例.md`：

  - old_string：`底下 \`iteration-1/\` 到 \`iteration-3/\` 是 skill-up 自己追加的——这一批里跑的第几回就是几。`
  - new_string：`底下 \`iteration-1/\` 到 \`iteration-3/\` 是 skill-up 自己追加的——\`--iteration 0\` 接在已有的编号后面，三次命令分别落进 1、2、3。每跑完一遍先读那一遍的 \`result.json\`，有哪条不是 \`PASS\` 就停下，不跑下一遍。`

- [ ] **步骤 5：改文档示例第 294 行。** 用 Edit 改 `文档示例.md`，这一段里改两处：

  - 第一处 old_string：`**同一批默认跑 3 遍，3 遍都 100% 通过才算通过**（\`--iteration 3\`）。`
  - 第一处 new_string：`**同一批默认跑 3 遍，3 遍都 100% 通过才算通过**（分三遍跑，每遍 \`--iteration 0\`）。`
  - 第二处 old_string：`有一遍没过，这一批就是没通过：照实记下哪条用例、哪一遍、哪条判据没过，`
  - 第二处 new_string：`有一遍没过就停下，不跑下一遍，这一批就是没通过：照实记下哪条用例、哪一遍、哪条判据没过，`

- [ ] **步骤 6：核对改动范围。**

  运行：

  ```bash
  git -C C:/Study/shared-skills diff -- plugin/skills/test-case-design/
  ```

  预期：`文档模板.md` 只有第 427 行那一段开头变了，后面的「改完重新跑 3 遍」与 ERROR 那句还在；`文档示例.md` 的命令块是三行 `--iteration 0`，第 290、294 行按步骤 4、5 变了；`usage-notes.md` 不在 diff 里。

- [ ] **步骤 7：跑技能检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh test-case-design
  ```

  预期：末尾一行是「全部通过」，退出码 0。

- [ ] **步骤 8：提交（需用户授权）。** 授权后运行：

  ```bash
  git -C C:/Study/shared-skills add plugin/skills/test-case-design/references/文档模板.md plugin/skills/test-case-design/references/文档示例.md
  git -C C:/Study/shared-skills commit -m "fix(test-case-design): 文档里的跑法改成分三遍跑"
  ```

  提交信息不加任何署名行。

### Task 3：整批验收

**文件**

- 修改 `.scratch/upstream-rate-limit-report/plan.md`：阶段 2 末尾记一行结果

**输入与产出：** 输入是任务 1、2 的改动。产出是验收全部通过、`plan.md` 里记下结果。

- [ ] **步骤 1：确认 `--iteration 3` 在 `plugin/` 下没有残留，且没碰到别的文件。**

  运行：

  ```bash
  grep -rn -- "--iteration 3" C:/Study/shared-skills/plugin/
  ```

  预期：没有输出，退出码 1。

  再运行：

  ```bash
  git -C C:/Study/shared-skills -c core.quotePath=false diff --name-only
  ```

  预期：只有这七个文件——`.claude-plugin/marketplace.json`、`.claude/rules/skill-up-run-pass-criteria.md`、`plugin/.claude-plugin/plugin.json`、`plugin/rules/skill-up-run-pass-criteria.md`、`plugin/skills/test-case-design/references/文档模板.md`、`plugin/skills/test-case-design/references/文档示例.md`、`plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`，外加不属于本计划的 `.scratch/plain-language-term-safety/map.md`。`README.md`、`usage-notes.md`（阶段 2 不改它）、`checks/` 下任何文件都不在列表里。

- [ ] **步骤 2：检查改过的文件里没有码点大于 U+FFFF 的字符。**

  运行：

  ```bash
  cd C:/Study/shared-skills && python -c "
  files = ['plugin/rules/skill-up-run-pass-criteria.md', '.claude/rules/skill-up-run-pass-criteria.md', 'plugin/skills/test-case-design/references/文档模板.md', 'plugin/skills/test-case-design/references/文档示例.md']
  hits = 0
  for f in files:
      with open(f, encoding='utf-8') as fh:
          for n, line in enumerate(fh, 1):
              bad = [c for c in line if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
              if bad:
                  hits += 1
                  print(f'{f}:{n}: {bad!r}')
  print('命中行数:', hits)
  "
  ```

  预期：只打印「命中行数: 0」。

- [ ] **步骤 3：跑本次改动碰到的全部检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh --changed
  ```

  预期：末尾一行是「全部通过」，退出码 0。会跑到的模块里有 `25-rules-sync.sh`、`70-version-consistency.sh`、`90-test-case-design.sh`。

- [ ] **步骤 4：在 `plan.md` 阶段 2 记下结果。** 用 Edit 在 `.scratch/upstream-rate-limit-report/plan.md` 的阶段 2 末尾加一行，写清：规则文件与副本、两处技能文档已改；`verify.sh rules`、`verify.sh test-case-design`、`verify.sh --changed` 全部通过；版本号未抬（沿用阶段 1 的 1.39.1）；提交号或「未提交」。

- [ ] **步骤 5：提交（需用户授权）。** 授权后运行：

  ```bash
  git -C C:/Study/shared-skills add .scratch/upstream-rate-limit-report/
  git -C C:/Study/shared-skills commit -m "docs: 阶段 2 设计、实施计划与完成记录入库"
  ```

  提交信息不加任何署名行。

## 自检

- 设计文档的每一条都有任务落它：规则文件两段新文字与项目级副本在任务 1，`文档模板.md` 与 `文档示例.md` 三处在任务 2，口径与 `paths:` 不动由任务 1 步骤 3 验证，不带 `checks/` 下文件由任务 3 步骤 1 的文件名单验证，非 BMP 字符由任务 3 步骤 2 验证。
- 每个步骤只做一件事，结果可查。
- Review Focus 的五条各落在任务 1 步骤 3、任务 1 步骤 5、任务 2 步骤 6、任务 2 步骤 6、任务 3 步骤 1。
- 计划里没有留待定项：文字照设计原文，版本号不抬。
