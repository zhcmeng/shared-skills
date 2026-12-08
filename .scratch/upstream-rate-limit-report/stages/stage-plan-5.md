# 评测用例默认并发跑 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** 规则文件里加一条并发规则：`cases.parallelism` 取 `min(用例中最大可并行的数量, 8)`，互相扰的那几条算一条并发的位置，要真错开就拆到另一份 `eval.yaml` 取 1 单独跑。

**Architecture:** 只改文字。规则文件在 `pass_threshold` 那段后面插一段并发规则，项目级副本逐字同步，两处版本号抬最后一位。不改存量配置，不改技能文档。

**Tech Stack:** Markdown、Git、`checks/verify.sh`。

**Spec:** [阶段 5 设计](stage-design-5.md)

## Global Constraints

全阶段都遵守：

- 文字照设计文档里写的原文落，不改写、不增删。
- 改文件用 Edit / Write，不用 Bash 改写。
- 正文不用 emoji 这类非 BMP 字符。
- 规则文件的两份副本 `plugin/rules/skill-up-run-pass-criteria.md` 与 `.claude/rules/skill-up-run-pass-criteria.md` 必须逐字一致；`paths:` 声明不动。
- 规则文件其余各段不动。
- 不改 `evals/` 下任何配置；不改 `plugin/skills/` 下任何文件。
- 版本号 1.40.1 抬到 1.40.2，两处一起抬。
- 提交要用户授权。没有授权就不提交，在 `plan.md` 阶段 5 注明「未提交」。
- 主工作目录停在 main 分支，不切分支、不建 worktree。

## Review Focus

下面四种易错情形，各由所属任务的步骤验证：

1. 规则文件其余各段或 `paths:` 声明被顺手改：任务 1 步骤 3 用 `git diff` 核对。
2. 项目级副本漏改或改得不一样：`checks/verify.sh rules` 会判失败：任务 1 步骤 5。
3. 并发段插错位置（应插在 `pass_threshold` 那段之后、「有一遍没过」那段之前）：任务 1 步骤 3 的 diff 核对。
4. 版本号只改了一处：`checks/verify.sh version-consistency` 会判失败：任务 2 步骤 2。

---

### Task 1：规则文件与项目级副本

**文件**

- 修改 `plugin/rules/skill-up-run-pass-criteria.md`：在 `pass_threshold` 那段后面插入一段
- 修改 `.claude/rules/skill-up-run-pass-criteria.md`：同样位置

**输入与产出：** 输入是阶段设计的「规则文件」一节。产出是两份逐字一致的规则文件，多出并发段。

- [ ] **步骤 1：读现在的规则文件。** 用 Read 读 `C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md`，确认 `pass_threshold` 那段的最后一行是 `跑完发现阈值不是 \`1.0\`，这一批不算通过；改配置属测试设计，报告用户后等决定。`，它的下一段开头是 `**有一遍没过，这一批就是没通过。**`。

- [ ] **步骤 2：在两段之间插入并发段。** 用 Edit 改 `C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md`：

  - old_string：
    ````
    跑完发现阈值不是 `1.0`，这一批不算通过；改配置属测试设计，报告用户后等决定。

    **有一遍没过，这一批就是没通过。**
    ````
  - new_string：
    ````
    跑完发现阈值不是 `1.0`，这一批不算通过；改配置属测试设计，报告用户后等决定。

    **一批用例默认并发跑。**`cases.parallelism` 取 `min(用例中最大可并行的数量, 8)`：几条用例互不相扰时不要取 1，串行的代价按用例数翻倍。
    互相扰的那几条（共用一处写死的路径、共用一个环境、共用一份夹具）算一条并发的位置；skill-up 的调度不感知用例之间的依赖，要让它们真的错开，就把那几条拆到另一份 `eval.yaml` 里取 `parallelism: 1` 单独跑，并写明扰在哪、降到几、凭什么。

    **有一遍没过，这一批就是没通过。**
    ````

- [ ] **步骤 3：核对插入位置与其余各段。**

  运行：

  ```bash
  git -C C:/Study/shared-skills diff -- plugin/rules/skill-up-run-pass-criteria.md
  ```

  预期：diff 里只有新增的三行（并发段两行加一个空行），插在 `跑完发现阈值不是 \`1.0\`……` 那行之后、`**有一遍没过，这一批就是没通过。**` 那行之前；没有被删除的行，第 1–9 行的 `paths:` 声明不出现在 diff 里。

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
- 修改 `.scratch/upstream-rate-limit-report/plan.md`：阶段 5 末尾记一行结果

**输入与产出：** 输入是任务 1 的改动与阶段设计的「版本号」一节。产出是两处版本号一致、验收全部通过、`plan.md` 里记下结果。

- [ ] **步骤 1：把两处版本号抬最后一位。** 用 Read 读两个文件确认现在是 1.40.1，再用 Edit 各改一次：`plugin/.claude-plugin/plugin.json` 的 `"version": "1.40.1",` 改成 `"version": "1.40.2",`；`.claude-plugin/marketplace.json` 的 `"version": "1.40.1",` 改成 `"version": "1.40.2",`。两个文件里的 `description` 不改。

- [ ] **步骤 2：跑版本一致检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh version-consistency
  ```

  预期：末尾一行是「全部通过」，退出码 0。

- [ ] **步骤 3：确认并发段的三样都在。**

  运行：

  ```bash
  grep -c "min(用例中最大可并行的数量, 8)\|算一条并发的位置\|拆到另一份 \`eval.yaml\` 里取 \`parallelism: 1\` 单独跑" C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md
  ```

  预期：输出 `3`。

- [ ] **步骤 4：确认没碰存量配置与技能文档。**

  运行：

  ```bash
  git -C C:/Study/shared-skills -c core.quotePath=false diff --name-only -- evals/ plugin/skills/
  ```

  预期：没有输出，退出码 0。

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

- [ ] **步骤 7：在 `plan.md` 阶段 5 记下结果。** 用 Edit 在 `.scratch/upstream-rate-limit-report/plan.md` 的阶段 5 末尾加一行，写清：规则文件与副本已改；版本号从 1.40.1 抬到 1.40.2；全量 `verify.sh` 是否通过；提交号或「未提交」。

- [ ] **步骤 8：提交（需用户授权）。** 授权后运行：

  ```bash
  git -C C:/Study/shared-skills add plugin/rules/skill-up-run-pass-criteria.md .claude/rules/skill-up-run-pass-criteria.md plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json .scratch/upstream-rate-limit-report/
  git -C C:/Study/shared-skills commit -m "feat(rules): 评测用例默认并发跑，parallelism 取 min(可并行数, 8)"
  ```

  提交信息不加任何署名行。

## 自检

- 设计文档的每一条都有任务落它：并发段正文与项目级副本在任务 1；版本号与整批验收在任务 2。插入位置与其余各段不动由任务 1 步骤 3 验证，存量配置与技能文档不动由任务 2 步骤 4 验证。
- 每个步骤只做一件事，结果可查。
- Review Focus 的四条各落在任务 1 步骤 3、任务 1 步骤 5、任务 1 步骤 3、任务 2 步骤 2。
- 计划里没有留待定项：文字照设计原文，版本号按读到的实际值抬最后一位。
