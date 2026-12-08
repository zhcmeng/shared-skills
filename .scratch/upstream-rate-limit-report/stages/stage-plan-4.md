# pass_threshold 严格按 1.0 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** 规则里把 `pass_threshold: 1.0` 从建议改成硬要求：写评测配置时一律显式写 `1.0`；不写时 skill-up 取默认 0.7，与写 0.7 一样不算 100% 通过。

**Architecture:** 只改文字。规则文件第 24–26 行三句换成两句，项目级副本逐字同步，两处版本号抬最后一位。不加跑测前检查，不改存量配置，不改技能文档。

**Tech Stack:** Markdown、Git、`checks/verify.sh`。

**Spec:** [阶段 4 设计](stage-design-4.md)

## Global Constraints

全阶段都遵守：

- 文字照设计文档里写的原文落，不改写、不增删。
- 改文件用 Edit / Write，不用 Bash 改写。
- 正文不用 emoji 这类非 BMP 字符。
- 规则文件的两份副本 `plugin/rules/skill-up-run-pass-criteria.md` 与 `.claude/rules/skill-up-run-pass-criteria.md` 必须逐字一致；`paths:` 声明不动。
- 规则文件第 1–23 行与第 27 行以后不动：口径、分三遍跑、有错就停、有一遍没过、职责判据。
- 不改 `evals/plain-language/cases/` 下九条 `pass_threshold: 0.7`：存量由用户自己改。
- 不改 `plugin/skills/test-case-design/` 下任何文件。
- 版本号 1.39.3 抬到 1.39.4，两处一起抬。
- 提交要用户授权。没有授权就不提交，在 `plan.md` 阶段 4 注明「未提交」。
- 主工作目录停在 main 分支，不切分支、不建 worktree。

## Review Focus

下面五种易错情形，各由所属任务的步骤验证：

1. 规则文件第 1–23 行、第 27 行以后或 `paths:` 声明被顺手改：任务 1 步骤 3 用 `git diff` 核对。
2. 项目级副本漏改或改得不一样：`checks/verify.sh rules` 会判失败：任务 1 步骤 5。
3. 旧句子「新落成的评测配置按 `1.0` 写」没删干净：任务 2 步骤 1 的搜索。
4. 版本号只改了一处：`checks/verify.sh version-consistency` 会判失败：任务 2 步骤 3。
5. `evals/` 或 `plugin/skills/` 下的文件被顺手改：任务 2 步骤 2 的文件名单。

---

### Task 1：规则文件与项目级副本

**文件**

- 修改 `plugin/rules/skill-up-run-pass-criteria.md` 第 24–26 行
- 修改 `.claude/rules/skill-up-run-pass-criteria.md` 第 24–26 行

**输入与产出：** 输入是阶段设计的「规则文件」一节。产出是两份逐字一致的规则文件，第 24–26 行换成设计里的两句。

- [ ] **步骤 1：读现在的规则文件。** 用 Read 读 `C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md`，确认第 24–26 行是现在这三行：

  ```markdown
  **判据按条计分，`pass_threshold` 是过线的比例。**要每条判据都成立才算过，写 `pass_threshold: 1.0`。
  写成 0.7 这类值时，得分到了 0.7 就判 PASS，也就是允许有判据不成立，那不算 100% 通过。
  新落成的评测配置按 `1.0` 写。
  ```

- [ ] **步骤 2：把第 24–26 行换成两句。** 用 Edit 改 `C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md`，old_string 是步骤 1 那三行，new_string 是下面两行：

  ```markdown
  **判据按条计分，`pass_threshold` 是过线的比例。**写评测配置时一律显式写 `pass_threshold: 1.0`：每条判据都成立才算过。
  不写时 skill-up 取默认 0.7；写成 0.7 这类值时，得分到了 0.7 就判 PASS——两种都允许有判据不成立，那不算 100% 通过。
  ```

- [ ] **步骤 3：核对别的段落没动。**

  运行：

  ```bash
  git -C C:/Study/shared-skills diff -- plugin/rules/skill-up-run-pass-criteria.md
  ```

  预期：diff 里只有第 24–26 行换成步骤 2 那两行。第 1–9 行的 `paths:` 声明、第 11–23 行、第 27 行以后都不出现在 diff 里。

- [ ] **步骤 4：把整份文件复制到项目级副本。** 用 Read 读改完的 `plugin/rules/skill-up-run-pass-criteria.md` 全文，用 Write 把同样内容写进 `C:/Study/shared-skills/.claude/rules/skill-up-run-pass-criteria.md`。两份逐字一致。

- [ ] **步骤 5：跑规则同步检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh rules
  ```

  预期：末尾一行是「全部通过」，退出码 0。

### Task 2：抬版本号与整批验收

**文件**

- 修改 `plugin/.claude-plugin/plugin.json` 的 `version`
- 修改 `.claude-plugin/marketplace.json` 的 `version`
- 修改 `.scratch/upstream-rate-limit-report/plan.md`：阶段 4 末尾记一行结果

**输入与产出：** 输入是任务 1 的改动与阶段设计的「版本号」一节。产出是两处版本号一致、验收全部通过、`plan.md` 里记下结果。

- [ ] **步骤 1：确认旧句子删干净、新句子在。**

  运行：

  ```bash
  grep -n "新落成的评测配置" C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md; echo "退出码: $?"
  ```

  预期：没有匹配行，退出码 1。

  再运行：

  ```bash
  grep -c "写评测配置时一律显式写\|不写时 skill-up 取默认 0.7" C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md
  ```

  预期：输出 `2`。

- [ ] **步骤 2：确认改动只落在该落的文件上。**

  运行：

  ```bash
  git -C C:/Study/shared-skills -c core.quotePath=false diff --name-only -- plugin/ evals/ .claude/rules/ .claude-plugin/
  ```

  预期：只有这四个文件——`plugin/rules/skill-up-run-pass-criteria.md`、`.claude/rules/skill-up-run-pass-criteria.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`。`evals/` 与 `plugin/skills/` 下没有任何文件出现。

- [ ] **步骤 3：把两处版本号抬最后一位。** 用 Read 读两个文件确认现在是 1.39.3，再用 Edit 各改一次：`plugin/.claude-plugin/plugin.json` 的 `"version": "1.39.3",` 改成 `"version": "1.39.4",`；`.claude-plugin/marketplace.json` 的 `"version": "1.39.3",` 改成 `"version": "1.39.4",`。两个文件里的 `description` 不改。

- [ ] **步骤 4：跑版本一致检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh version-consistency
  ```

  预期：末尾一行是「全部通过」，退出码 0。

- [ ] **步骤 5：检查改过的文件里没有码点大于 U+FFFF 的字符。**

  运行：

  ```bash
  cd C:/Study/shared-skills && python -c "
  files = ['plugin/rules/skill-up-run-pass-criteria.md', '.claude/rules/skill-up-run-pass-criteria.md']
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

- [ ] **步骤 6：跑全量检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh
  ```

  预期：末尾一行是「全部通过」，退出码 0。

- [ ] **步骤 7：在 `plan.md` 阶段 4 记下结果。** 用 Edit 在 `.scratch/upstream-rate-limit-report/plan.md` 的阶段 4 末尾加一行，写清：规则文件与副本已改；版本号从 1.39.3 抬到 1.39.4；全量 `verify.sh` 是否通过；提交号或「未提交」。

- [ ] **步骤 8：提交（需用户授权）。** 授权后运行：

  ```bash
  git -C C:/Study/shared-skills add plugin/rules/skill-up-run-pass-criteria.md .claude/rules/skill-up-run-pass-criteria.md plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json .scratch/upstream-rate-limit-report/
  git -C C:/Study/shared-skills commit -m "fix(rules): pass_threshold 一律显式写 1.0，抬版本号到 1.39.4"
  ```

  提交信息不加任何署名行。

## 自检

- 设计文档的每一条都有任务落它：规则文件那两句与项目级副本在任务 1；版本号与整批验收在任务 2。口径与 `paths:` 不动由任务 1 步骤 3 验证，存量配置与技能文档不动由任务 2 步骤 2 验证。
- 每个步骤只做一件事，结果可查。
- Review Focus 的五条各落在任务 1 步骤 3、任务 1 步骤 5、任务 2 步骤 1、任务 2 步骤 4、任务 2 步骤 2。
- 计划里没有留待定项：文字照设计原文，版本号按读到的实际值抬最后一位。
