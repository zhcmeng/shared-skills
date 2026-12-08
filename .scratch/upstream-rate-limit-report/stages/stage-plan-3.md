# 出错按职责判 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** `test-case-design` 技能与评测跑测规则里，出错时的处理从「按能不能修、试过几轮分」改成按职责判：模型自己的自己修，上游或用户的报告用户，判不出来按报告处理。

**Architecture:** 只改文字。规则文件第 22 行一句与末尾四段换成两段，项目级副本逐字同步；`SKILL.md` 第 40 行换成原则正文；`异常处理.md` 整份重写，从 19 行表加 8 条要点降到 6 条要点加 2 条脚本退出码含义；两处版本号抬最后一位。

**Tech Stack:** Markdown、Git、`checks/verify.sh`。

**Spec:** [阶段 3 设计](stage-design-3.md)

## Global Constraints

全阶段都遵守：

- 文字照设计文档里写的原文落，不改写、不增删。
- 改文件用 Edit / Write，不用 Bash 改写。
- 正文不用 emoji 这类非 BMP 字符。
- 规则文件的两份副本 `plugin/rules/skill-up-run-pass-criteria.md` 与 `.claude/rules/skill-up-run-pass-criteria.md` 必须逐字一致；`paths:` 声明不动。
- 规则文件第 1–29 行不动：口径、分三遍跑、有错就停、`pass_threshold`、有一遍没过。
- `SKILL.md` 第 42、44 行不动；`异常处理.md` 里符合原则的要点保留。
- 不改 `test-case-design` 与 `plugin/rules/skill-up-run-pass-criteria.md` 以外的任何技能。
- 版本号 1.39.2 抬到 1.39.3，两处一起抬。
- 提交要用户授权。没有授权就不提交，在 `plan.md` 阶段 3 注明「未提交」。
- 主工作目录停在 main 分支，不切分支、不建 worktree。

## Review Focus

下面五种易错情形，各由所属任务的步骤验证：

1. 规则文件第 1–29 行或 `paths:` 声明被顺手改：任务 1 步骤 4 用 `git diff` 核对。
2. 项目级副本漏改或改得不一样：`checks/verify.sh rules` 会判失败：任务 1 步骤 6。
3. `异常处理.md` 重写时把符合原则的要点丢了（外部依赖不自动安装、缺开工输入只问缺的那几样、不删用户文件）：任务 2 步骤 5 逐条核对。
4. `SKILL.md` 第 42、44 行被误改：任务 2 步骤 5 用 `git diff` 核对。
5. 版本号只改了一处：`checks/verify.sh version-consistency` 会判失败：任务 3 步骤 2。

---

### Task 1：规则文件与项目级副本

**文件**

- 修改 `plugin/rules/skill-up-run-pass-criteria.md` 第 22 行与第 30–37 行
- 修改 `.claude/rules/skill-up-run-pass-criteria.md` 同样位置

**输入与产出：** 输入是阶段设计的「原则正文」与「规则文件」两节。产出是两份逐字一致的规则文件，第 22 行指向原则，末尾四段换成两段。

- [ ] **步骤 1：读现在的规则文件。** 用 Read 读 `C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md`，确认第 22 行是 `ERROR 先查原因，按下面三种情况处理。读不到 \`result.json\`（命令自己失败）就按 ERROR 处理：报报错原文，等用户决定。`，第 30–37 行是现在这四段：

  ```markdown
  **ERROR 不是被测那边没过，是这一遍没拿到结论，同样不算通过。**ERROR 是结果，不是原因；先查原因，再决定怎么办。

  **原因在上游：报告用户并等用户决定。**上游返回限流或额度上限、HTTP 529 容量不足，都属于这一种。限流来自上游服务提供商，降并发、串行这类绕开它的做法根本不起作用，还浪费时间。

  **原因在自己这边：只修报错原文明确指向自己写错的地方。**脚本有 bug、命令的参数或路径写错，自己修。改运行配置（并发数、超时、重试次数这类）、改测试设计（拆用例、合用例、改判据这类）、重跑，都不在自己修的范围里。

  **拿不出证据说明原因在哪：报告用户。**把报错原文、已经收集到的证据、可选做法摆出来，等用户决定。不预先授权后续改动（「若还失败就……」这类话不说）。
  ```

- [ ] **步骤 2：改第 22 行。** 用 Edit 改 `C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md`：

  - old_string：`ERROR 先查原因，按下面三种情况处理。读不到 \`result.json\`（命令自己失败）就按 ERROR 处理：报报错原文，等用户决定。`
  - new_string：`ERROR 先判归谁，按下面这条原则处理。读不到 \`result.json\`（命令自己失败）就按 ERROR 处理：报报错原文，等用户决定。`

- [ ] **步骤 3：把末尾四段换成两段。** 用 Edit 改同一份文件，old_string 是步骤 1 那四段，new_string 是下面两段：

  ```markdown
  **ERROR 不是被测那边没过，是这一遍没拿到结论，同样不算通过。**

  **出错先判归谁，再决定怎么办。**属于模型自己的（脚本有 bug、命令的参数或路径写错）——自己修。
  属于上游或用户的（上游服务故障、运行配置、测试设计、用户机器环境）——报告用户，把报错原文、已经收集到的证据、可选做法摆出来，等用户决定；不预先授权后续改动（「若还失败就……」这类话不说）。
  判不出来归哪边，按报告处理。限流来自上游服务提供商，降并发、串行这类绕开它的做法根本不起作用，还浪费时间。
  ```

- [ ] **步骤 4：核对第 1–29 行与 `paths:` 没动。**

  运行：

  ```bash
  git -C C:/Study/shared-skills diff -- plugin/rules/skill-up-run-pass-criteria.md
  ```

  预期：diff 里只有第 22 行那一句和末尾四段换成两段。第 1–9 行的 `paths:` 声明、第 11–29 行都不出现在 diff 里。

- [ ] **步骤 5：把整份文件复制到项目级副本。** 用 Read 读改完的 `plugin/rules/skill-up-run-pass-criteria.md` 全文，用 Write 把同样内容写进 `C:/Study/shared-skills/.claude/rules/skill-up-run-pass-criteria.md`。两份逐字一致。

- [ ] **步骤 6：跑规则同步检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh rules
  ```

  预期：末尾一行是「全部通过」，退出码 0。

- [ ] **步骤 7：提交（需用户授权）。** 授权后运行：

  ```bash
  git -C C:/Study/shared-skills add plugin/rules/skill-up-run-pass-criteria.md .claude/rules/skill-up-run-pass-criteria.md
  git -C C:/Study/shared-skills commit -m "fix(rules): 评测出错的处理改成按职责判"
  ```

  提交信息不加任何署名行。

### Task 2：test-case-design 的两份文档

**文件**

- 修改 `plugin/skills/test-case-design/SKILL.md` 第 40 行
- 重写 `plugin/skills/test-case-design/references/异常处理.md`

**输入与产出：** 输入是阶段设计的「原则正文」与「异常处理.md」两节。产出是 `SKILL.md` 第 40 行换成原则正文，`异常处理.md` 整份换成设计里的精简版。

- [ ] **步骤 1：读 `SKILL.md` 第 38–44 行。** 用 Read 读 `C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md` 第 38–44 行，确认第 40 行是 `**先自己修，不问用户。**同一处修过一轮还是失败，才告诉用户；说清三样：报错原文、已经试过的修法、还需要用户做什么。`

- [ ] **步骤 2：换 `SKILL.md` 第 40 行。** 用 Edit 改 `SKILL.md`：

  - old_string：`**先自己修，不问用户。**同一处修过一轮还是失败，才告诉用户；说清三样：报错原文、已经试过的修法、还需要用户做什么。`
  - new_string：`**出错先判归谁，再决定怎么办。**属于模型自己的（脚本有 bug、命令的参数或路径写错）——自己修。属于上游或用户的（上游服务故障、运行配置、测试设计、用户机器环境）——报告用户，把报错原文、已经收集到的证据、可选做法摆出来，等用户决定；不预先授权后续改动（「若还失败就……」这类话不说）。判不出来归哪边，按报告处理。`

- [ ] **步骤 3：读 `异常处理.md` 全文。** 用 Read 读 `C:/Study/shared-skills/plugin/skills/test-case-design/references/异常处理.md`，确认现在是 33 行：8 条要点、19 行表、一句收尾。

- [ ] **步骤 4：整份重写 `异常处理.md`。** 用 Write 把下面这份写进 `C:/Study/shared-skills/plugin/skills/test-case-design/references/异常处理.md`：

  ```markdown
  # 异常处理

  - **出错先判归谁，再决定怎么办。**属于模型自己的（脚本有 bug、命令的参数或路径写错）——自己修。属于上游或用户的（上游服务故障、运行配置、测试设计、用户机器环境）——报告用户，把报错原文、已经收集到的证据、可选做法摆出来，等用户决定；不预先授权后续改动（「若还失败就……」这类话不说）。判不出来归哪边，按报告处理。
  - **异常处理只在出错时走**，不是每一步开头预检。
  - **缺测试依据、缺风险信息、用户还没说产出放哪儿是正常开工输入**，照旧只问缺的那几样；不要为了不问而编。
  - **不删用户文件、不覆盖没读过的产出、不擅自换产出目录。**产出目录不可写或被同名文件占着：报告路径与报错，请用户指定另一个目录。
  - **外部依赖不自动安装**：`/skill-upper`、Python 3、`skill-up` 这类要装到用户机器上的东西，先找现成的、用已有命令兜底，不擅自装；找不到时告诉用户缺什么。**写第七份缺 `skill-up` 是硬停**：问用户要不要帮装，同意才装，默认装全局（用户级）、不进项目目录（`/skill-upper` 装到 `~/.claude/skills/skill-upper/`），装好 `skill-up --version` 确认后再继续；不装或装不上就终止第七份。
  - **技能或 `/skill-upper` 的参考文件缺失**：安装不完整，报告缺哪份、哪个版本，请重装；不用别的文件或别的章节兜底。

  ## 脚本的两个退出码含义

  - `check_landing.py` 退 3：**不是错**，这一批还没落成，跳过。
  - `check_landing.py` 说某个文件不是 UTF-8、跳过了：不当错误；样本文件本来就可能不是 UTF-8。如果那正是成品：告诉用户哪份文件，请转成 UTF-8。

  **这一节不是新的流程步骤**：`SKILL.md` 的主流程照旧，异常处理只在撞见问题时查；不要把它当每一步开头的检查清单。
  ```

- [ ] **步骤 5：核对两份文档的改动范围。**

  运行：

  ```bash
  git -C C:/Study/shared-skills diff -- plugin/skills/test-case-design/SKILL.md plugin/skills/test-case-design/references/异常处理.md
  ```

  预期：`SKILL.md` 只有第 40 行变了，第 42、44 行不动。`异常处理.md` 的 diff 里删掉的是 19 行表和开头两条「能自己修的先自己修」「同一处修过一轮还是失败」；保留下来的是这五条要点里的字句——「异常处理只在出错时走」「缺测试依据、缺风险信息、用户还没说产出放哪儿是正常开工输入」「不删用户文件、不覆盖没读过的产出、不擅自换产出目录」「外部依赖不自动安装」「写第七份缺 `skill-up` 是硬停」——以及最后一句「这一节不是新的流程步骤」。

- [ ] **步骤 6：跑技能检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh test-case-design
  ```

  预期：末尾一行是「全部通过」，退出码 0。

- [ ] **步骤 7：提交（需用户授权）。** 授权后运行：

  ```bash
  git -C C:/Study/shared-skills add plugin/skills/test-case-design/SKILL.md plugin/skills/test-case-design/references/异常处理.md
  git -C C:/Study/shared-skills commit -m "fix(test-case-design): 异常处理改成按职责判，删掉按能不能修分的表"
  ```

  提交信息不加任何署名行。

### Task 3：抬版本号与整批验收

**文件**

- 修改 `plugin/.claude-plugin/plugin.json` 的 `version`
- 修改 `.claude-plugin/marketplace.json` 的 `version`
- 修改 `.scratch/upstream-rate-limit-report/plan.md`：阶段 3 末尾记一行结果

**输入与产出：** 输入是任务 1、2 的改动与阶段设计的「版本号」一节。产出是两处版本号一致、验收全部通过、`plan.md` 里记下结果。

- [ ] **步骤 1：把两处版本号抬最后一位。** 用 Read 读两个文件确认现在是 1.39.2，再用 Edit 各改一次：`plugin/.claude-plugin/plugin.json` 的 `"version": "1.39.2",` 改成 `"version": "1.39.3",`；`.claude-plugin/marketplace.json` 的 `"version": "1.39.2",` 改成 `"version": "1.39.3",`。两个文件里的 `description` 不改。

- [ ] **步骤 2：跑版本一致检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh version-consistency
  ```

  预期：末尾一行是「全部通过」，退出码 0。

- [ ] **步骤 3：确认旧说法在 `plugin/` 下没有残留。**

  运行：

  ```bash
  grep -rn "能自己修的先自己修\|同一处修过一轮还是失败\|修不好才告诉用户\|先自动怎么修\|三种情况\|原因在上游\|原因在自己这边\|拿不出证据" C:/Study/shared-skills/plugin/
  ```

  预期：没有输出，退出码 1。

- [ ] **步骤 4：确认 `异常处理.md` 的结构。**

  运行：

  ```bash
  grep -c "^|" C:/Study/shared-skills/plugin/skills/test-case-design/references/异常处理.md
  ```

  预期：输出 `0`（文件里没有表）。

- [ ] **步骤 5：检查改过的文件里没有码点大于 U+FFFF 的字符。**

  运行：

  ```bash
  cd C:/Study/shared-skills && python -c "
  files = ['plugin/rules/skill-up-run-pass-criteria.md', '.claude/rules/skill-up-run-pass-criteria.md', 'plugin/skills/test-case-design/SKILL.md', 'plugin/skills/test-case-design/references/异常处理.md']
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

- [ ] **步骤 7：在 `plan.md` 阶段 3 记下结果。** 用 Edit 在 `.scratch/upstream-rate-limit-report/plan.md` 的阶段 3 末尾加一行，写清：规则文件与副本、`SKILL.md`、`异常处理.md` 已改；版本号从 1.39.2 抬到 1.39.3；全量 `verify.sh` 是否通过；提交号或「未提交」。

- [ ] **步骤 8：提交（需用户授权）。** 授权后运行：

  ```bash
  git -C C:/Study/shared-skills add plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json .scratch/upstream-rate-limit-report/
  git -C C:/Study/shared-skills commit -m "chore: 抬版本号到 1.39.3，阶段 3 文档入库"
  ```

  提交信息不加任何署名行。

## 自检

- 设计文档的每一条都有任务落它：规则文件第 22 行与末尾两段、项目级副本在任务 1；`SKILL.md` 第 40 行与 `异常处理.md` 整份在任务 2；版本号与整批验收在任务 3。口径与 `paths:` 不动由任务 1 步骤 4 验证，符合原则的要点没丢由任务 2 步骤 5 验证。
- 每个步骤只做一件事，结果可查。
- Review Focus 的五条各落在任务 1 步骤 4、任务 1 步骤 6、任务 2 步骤 5、任务 2 步骤 5、任务 3 步骤 2。
- 计划里没有留待定项：文字照设计原文，版本号按读到的实际值抬最后一位。
