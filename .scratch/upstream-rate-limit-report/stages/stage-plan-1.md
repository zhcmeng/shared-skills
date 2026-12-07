# 上游限流时停下报告 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** 让跑评测时遇到上游限流、容量不足或 ERROR 就报告并等用户决定，并删掉全仓四处「重跑一遍通常就有结论」。

**Architecture:** 只改文字，不改结构。规则文件末尾那段 ERROR 换成两段新文字，并复制到项目级副本；三处技能文档各改一句；两处版本号抬最后一位。

**Tech Stack:** Markdown、Git、`checks/verify.sh`。

**Spec:** [阶段 1 设计](stage-design-1.md)

## Global Constraints

全阶段都遵守：

- 文字照设计文档里写的原文落，不改写、不增删。设计里的四段正文就是最终文字。
- 改文件用 Edit / Write，不用 Bash 改写。
- 正文不用 emoji 这类非 BMP 字符。
- 规则文件的两份副本 `plugin/rules/skill-up-run-pass-criteria.md` 与 `.claude/rules/skill-up-run-pass-criteria.md` 必须逐字一致。
- 规则文件的 `paths:` 声明不动。
- 版本号 1.39.0 抬到 1.39.1，两处一起抬。若 `skill-up-version-notice` 那个 effort 先交付，按交付时的实际版本抬最后一位，不写死 1.39.1。
- 提交要用户授权。没有授权就不提交，在 `plan.md` 阶段 1 注明「未提交」。
- 主工作目录停在 main 分支，不切分支、不建 worktree。

## Review Focus

下面五种易错情形，各由所属任务的步骤验证：

1. 规则文件的 `paths:` 声明被顺手改动：任务 1 步骤 3 用 `git diff` 核对。
2. `.claude/rules/` 下的项目级副本漏改或改得不一样：`checks/verify.sh rules` 会判失败：任务 1 步骤 5。
3. 三处技能文档里漏改一处，「重跑一遍通常就有结论」还在：任务 2 步骤 5 全目录搜索。
4. usage-notes 那条的实测记录（日期、版本、条数）被一起删掉：任务 2 步骤 4 用 `git diff` 核对。
5. 版本号只改了一处：`checks/verify.sh version-consistency` 会判失败：任务 3 步骤 3。

---

### Task 1：规则文件与项目级副本

**文件**

- 修改 `plugin/rules/skill-up-run-pass-criteria.md` 第 26–27 行
- 修改 `.claude/rules/skill-up-run-pass-criteria.md` 第 26–27 行

**输入与产出：** 输入是阶段设计的「规则文件」一节。产出是两份逐字一致的规则文件，其中末尾是设计里的两段新文字。

- [ ] **步骤 1：读现在的规则文件。** 用 Read 读 `C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md`，确认第 26–27 行是现在这段：

  ```markdown
  **报告里的 ERROR 不是「被测那边没过」，而是这一遍没拿到结论**：判官那次回话没解析成 JSON，或赶上了用例超时。
  没拿到结论同样不算通过，重跑一遍通常就有结论。
  ```

- [ ] **步骤 2：把第 26–27 行整段换成下面两段。** 用 Edit 改 `C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md`，old_string 是步骤 1 那两行，new_string 是下面六行：

  ```markdown
  **ERROR 不是被测那边没过，是这一遍没拿到结论，同样不算通过。**ERROR 是结果，不是原因；先查原因，再决定怎么办。

  **原因在上游：报告用户并等用户决定。**上游返回限流或额度上限、HTTP 529 容量不足，都属于这一种。限流来自上游服务提供商，降并发、串行这类绕开它的做法根本不起作用，还浪费时间。

  **原因在自己这边：只修报错原文明确指向自己写错的地方。**脚本有 bug、命令的参数或路径写错，自己修。改运行配置（并发数、超时、重试次数这类）、改测试设计（拆用例、合用例、改判据这类）、重跑，都不在自己修的范围里。

  **拿不出证据说明原因在哪：报告用户。**把报错原文、已经收集到的证据、可选做法摆出来，等用户决定。不预先授权后续改动（「若还失败就……」这类话不说）。
  ```

- [ ] **步骤 3：核对 `paths:` 没动、文件没有别的改动。**

  运行：

  ```bash
  git -C C:/Study/shared-skills diff -- plugin/rules/skill-up-run-pass-criteria.md
  ```

  预期：diff 里只有第 26–27 行换成步骤 2 那六行；第 1–9 行的 `paths:` 声明和第 11–24 行都没有出现在 diff 里。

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
  git -C C:/Study/shared-skills commit -m "fix(rules): 上游限流或评测 ERROR 时报告并等用户决定"
  ```

  提交信息不加任何署名行。

### Task 2：三处技能文档

**文件**

- 修改 `plugin/skills/test-case-design/references/文档模板.md` 第 427 行
- 修改 `plugin/skills/test-case-design/references/文档示例.md` 第 294 行
- 修改 `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md` 第 84 行

**输入与产出：** 输入是阶段设计的三个小节。产出是三处各改一句，仓库里不再有「重跑一遍通常就有结论」。

- [ ] **步骤 1：读三处的原文。** 用 Read 读下面三个文件的指定行附近，确认现在文字与设计文档里「现在」那一栏一致：

  - `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md` 第 420–430 行
  - `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md` 第 290–296 行
  - `C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md` 第 80–88 行

- [ ] **步骤 2：改文档模板。** 用 Edit 改 `文档模板.md`：

  - old_string：`同样不算通过，重跑一遍通常就有结论。记在哪、留给谁看，跟上面那条落在一处写明。`
  - new_string：`同样不算通过；ERROR 是结果不是原因，先查原因：原因在上游就报告用户并等用户决定，不自行重跑、不自行改运行配置；原因在自己这边、报错原文明确指向自己写错的地方才自己修。记在哪、留给谁看，跟上面那条落在一处写明。`

- [ ] **步骤 3：改文档示例。** 用 Edit 改 `文档示例.md`：

  - old_string：`报告里的 ERROR 是这一遍没拿到结论，同样不算通过，重跑一遍通常就有结论。`
  - new_string：`报告里的 ERROR 是这一遍没拿到结论，同样不算通过；ERROR 是结果不是原因，先查原因：原因在上游就报告用户并等用户决定，不自行重跑、不自行改运行配置；原因在自己这边、报错原文明确指向自己写错的地方才自己修。`

- [ ] **步骤 4：改 usage-notes。** 用 Edit 改 `usage-notes.md`：

  - old_string：`整条用例拿不到结论而已，重跑一遍通常就有结论了（2026-10-02 实测，skill-up v0.12.0：头一轮里一条 ERROR、另有两条第一次失败而重试通过）。`
  - new_string：`整条用例拿不到结论而已（2026-10-02 实测，skill-up v0.12.0：头一轮里一条 ERROR、另有两条第一次失败而重试通过）。**ERROR 是结果不是原因，先查原因：原因在上游就报告用户并等用户决定，不自行重跑、不自行改运行配置；原因在自己这边、报错原文明确指向自己写错的地方才自己修。**`

- [ ] **步骤 5：确认全仓搜不到那句话，并核对实测记录还在。**

  运行：

  ```bash
  grep -rn "重跑一遍通常就有结论" C:/Study/shared-skills/plugin/
  ```

  预期：没有输出，退出码 1。

  再运行：

  ```bash
  git -C C:/Study/shared-skills diff -- plugin/skills/test-case-design/
  ```

  预期：三处改动都在；usage-notes 的 diff 里 `2026-10-02 实测，skill-up v0.12.0：头一轮里一条 ERROR、另有两条第一次失败而重试通过` 这段没有被删掉的行。

- [ ] **步骤 6：跑技能检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh test-case-design
  ```

  预期：末尾一行是「全部通过」，退出码 0。

- [ ] **步骤 7：提交（需用户授权）。** 授权后运行：

  ```bash
  git -C C:/Study/shared-skills add plugin/skills/test-case-design/references/文档模板.md plugin/skills/test-case-design/references/文档示例.md plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md
  git -C C:/Study/shared-skills commit -m "fix(test-case-design): 文档里去掉「重跑一遍通常就有结论」"
  ```

  提交信息不加任何署名行。

### Task 3：抬版本号并跑全量检查

**文件**

- 修改 `plugin/.claude-plugin/plugin.json` 的 `version`
- 修改 `.claude-plugin/marketplace.json` 的 `version`

**输入与产出：** 输入是阶段设计的「版本号」一节。产出是两处版本号一致，本次改动碰到的检查模块全部通过。

- [ ] **步骤 1：读两处现在的版本号。** 用 Read 读 `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json` 与 `C:/Study/shared-skills/.claude-plugin/marketplace.json`，记下 `version` 的值。

- [ ] **步骤 2：把两处版本号抬最后一位。** 用 Edit 各改一次：1.39.0 改成 1.39.1。若步骤 1 读到的不是 1.39.0（比如 `skill-up-version-notice` 已经交付过），按读到的值抬最后一位。两个文件里的 `description` 不改。

- [ ] **步骤 3：跑版本一致检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh version-consistency
  ```

  预期：末尾一行是「全部通过」，退出码 0。

- [ ] **步骤 4：跑本次改动碰到的全部检查。**

  运行：

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh --changed
  ```

  预期：末尾一行是「全部通过」，退出码 0。会跑到的模块里有 `25-rules-sync.sh`、`70-version-consistency.sh`、`90-test-case-design.sh`。

- [ ] **步骤 5：检查改过的文件里没有码点大于 U+FFFF 的字符。**

  运行：

  ```bash
  grep -nP '[^\x00-\x{FFFF}]' C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md C:/Study/shared-skills/.claude/rules/skill-up-run-pass-criteria.md C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md
  ```

  预期：没有输出，退出码 1。

- [ ] **步骤 6：在 `plan.md` 阶段 1 记下结果。** 用 Edit 在 `.scratch/upstream-rate-limit-report/plan.md` 的阶段 1 末尾加一行，写清：四处文字已改、版本号从多少抬到多少、检查是否通过、提交号或「未提交」。

- [ ] **步骤 7：提交（需用户授权）。** 授权后运行：

  ```bash
  git -C C:/Study/shared-skills add plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json .scratch/upstream-rate-limit-report/
  git -C C:/Study/shared-skills commit -m "chore: 抬版本号到 1.39.1"
  ```

  提交信息不加任何署名行。

## 自检

- 设计文档的每一条都有任务落它：规则文件两段新文字在任务 1，三处技能文档在任务 2，版本号在任务 3，`paths:` 不动与两份副本一致由任务 1 步骤 3、5 验证，不用 emoji 这类非 BMP 字符由任务 3 步骤 5 验证。
- 每个步骤只做一件事，结果可查。
- Review Focus 的五条各落在任务 1 步骤 3、任务 1 步骤 5、任务 2 步骤 5、任务 2 步骤 5、任务 3 步骤 3。
- 计划里没有留待定项：文字照设计原文，版本号按读到的实际值抬最后一位。
