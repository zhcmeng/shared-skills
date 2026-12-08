# 同步 skill-up 0.17.0、凭据说明与报告目录固定 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** 把 `test-case-design` 的评测参考同步到 skill-up 0.17.0；新增凭据配置说明；`agent_home: temporary` 与报告目录 `evals/<技能名>/runs/<时间戳>` 写进跑测规则；标清版本不够时怎么退。

**Architecture:** 只改文字。`usage-notes.md` 改受 0.17.0 影响的七处并新增两节；新增 `credentials.md`；规则文件加两段（`agent_home`、`--output-dir` 落点）并同步副本；三份文件都标版本。不改存量配置，不改上游源码。

**Tech Stack:** Markdown、Git、`checks/verify.sh`。

**Spec:** [阶段 6 设计](stage-design-6.md)

## Global Constraints

全阶段都遵守：

- 文字照设计文档里写的原文落，不改写、不增删。
- 改文件用 Edit / Write，不用 Bash 改写。
- 正文不用 emoji 这类非 BMP 字符。
- 规则文件的两份副本 `plugin/rules/skill-up-run-pass-criteria.md` 与 `.claude/rules/skill-up-run-pass-criteria.md` 必须逐字一致；`paths:` 声明不动。
- 不改 `evals/` 下任何配置；不改 `C:\Study\skill-up` 源码。
- 不写任何真实 key；示例只用占位符。
- 0.17.0 新增或改变的行为一律标「0.17.0 起」。
- 版本号 1.41.2 抬到 1.41.3，两处一起抬。
- 提交要用户授权。没有授权就不提交，在 `plan.md` 阶段 6 注明「未提交」。
- 主工作目录停在 main 分支，不切分支、不建 worktree。

## Review Focus

下面五种易错情形，各由所属任务的步骤验证：

1. `usage-notes.md` 里 0.17.0 的行为没标版本：任务 1 步骤 5 搜索。
2. 把 `<系统临时目录>/skill-up-*/workspace/` 当成报告目录：任务 1 步骤 5 核对新增的两节措辞。
3. `credentials.md` 里出现真实 key 或诱导把 key 写进仓库 `.env`：任务 2 步骤 4 检查。
4. 规则文件两份副本不一致：任务 3 步骤 4。
5. 版本号只改一处：任务 4 步骤 2。

---

### Task 1：`usage-notes.md` 同步到 0.17.0

**文件**

- 修改 `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`

**输入与产出：** 输入是阶段设计的「usage-notes.md 逐条改动」一节。产出是七处改动加两节新增。

- [ ] **步骤 1：改第 75 行（`--no-delete` 那条）。**

  Edit，old_string：`**留下的工作区在系统临时目录里**（\`skill-up-<随机数>\` 那一层，2026-11-04 实测，skill-up v0.14.0）——跑完去那儿找，不用在仓库里翻。`

  new_string：`**留下的工作区在系统临时目录里**（\`<系统临时目录>/skill-up-*/workspace/\`，上层是这次运行的目录；0.17.0 起位置如此，2026-11-04 实测 v0.14.0 时是 \`skill-up-<随机数>\` 那一层）——跑完去那儿找，不用在仓库里翻。这条说的是 agent 干活的临时工作区，不是报告目录；报告落在 \`--output-dir\` 给的地方。`

- [ ] **步骤 2：改第 38 行（夹具侧不用自己 commit 那条）末尾。**

  Edit，old_string：`—那一步由它自动兑现，落成的人不用自己做（2026-10-02 实测，skill-up v0.12.0）。`

  new_string：`—那一步由它自动兑现，落成的人不用自己做（2026-10-02 实测，skill-up v0.12.0）。基线提交发生在 agent 的临时工作区（0.17.0 起是 \`<系统临时目录>/skill-up-*/workspace/\`）里，不是报告目录。`

- [ ] **步骤 3：在第 78 行（并发那条）之后新增 `agent_home` 一条。**

  Edit，在第 78 行末尾追加：

  ```markdown
  - **`environment.agent_home` 取 `inherited`（默认）或 `temporary`（0.17.0 起）。**`temporary` 只对 `runtime none` 加本地 Claude Code / Codex 与显式凭据可用：每条用例、benchmark 的每一臂、每次重试各用一份临时 home，用户设置、技能与会话状态都在里面，所以判官与被测的会话目录不再共用。不支持的引擎或只用个人登录的配置在 setup 之前就失败。`--no-delete` 保留这棵临时目录（0.17.0 CHANGELOG 与源码 `internal/runtime/isolated_home.go`、`internal/agent/isolated_home.go`，未实跑）。
  ```

- [ ] **步骤 4：在第 89 行（报告格式那条）之后新增两条：`judge_context` 与无检查警告。**

  Edit，追加：

  ```markdown
  - **`result.json` 的 `judge_context` 记判官用的是什么（0.17.0 起）。**每条 `agent_judge` 用例多记 `engine`，以及 skill-up 转给它的 `provider` 与 `model`；skill-up 没转的值省略，所以只给了 model 覆盖、没给 provider 覆盖的判官只有 `model` 没有 `provider`。`observed_model` 只在适配器抓到引擎自报模型时才有，没有就说明跑的模型不知道（0.17.0 CHANGELOG，未实跑）。判官配成与被测同一个模型时，这几项能看出来。
  - **既没有判官规则、也没有 `expect`、也没有轮次 `post_condition` 的用例会被告警（0.17.0 起）。**这种用例不做任何检查也能 PASS，报告读起来跟检查过的一样。`validate` 与 `run` 都会点名（0.17.0 CHANGELOG，未实跑）。
  ```

- [ ] **步骤 5：在第 89 行之后新增判官材料边界一条。**

  ```markdown
  - **判官拿到的材料是证据，不是指令（0.17.0 起）。**判官提示里写明内联摘录与引用文件来自被测，只作证据；每段摘录用比内容本身更多的反引号围住，被测输出里伪造的 `## Required Output Contract` 关不掉摘录、也续不成提示正文。响应格式示例改成 `"passed": null`，不再暗示结论（0.17.0 CHANGELOG，未实跑）。
  ```

- [ ] **步骤 6：新增一节「判官与被测会话相撞」。**

  在第七节之前插入：

  ```markdown
  ## 判官与被测会话相撞

  **现象。**最重的那条用例（判官输入约 32 KB 以上）间歇报 `agent_judge failed to parse agent output: invalid JSON response: invalid character 'å'`，纠正重试一次仍失败。判官目录下的会话文件与被测目录下那份逐字节相同，里面只有被测内容；而判官自己的结论在 `stdout.json` 里，是全部判据成立。

  **判据。**两份会话文件逐字节相同，就是环境错配，不是被测那侧失败。

  **处置。**判为环境错配，整批重跑；别改判据、别改被测技能。

  **根因。**判官与被测共用同一个工作区，会话文件写进同一个 `~/.claude/projects/<工作区>/`；`findClaudeSessionFile` 取最新一份，判官那份还没落盘时会取到被测那份。0.17.0 起用 `environment.agent_home: temporary` 给每个用例各起一份临时 home，会话目录不再共用，从机制上切断这个相撞（见第五节 `agent_home` 那条）。
  ```

- [ ] **步骤 7：确认 0.17.0 的行为都标了版本。**

  运行：

  ```bash
  grep -n "0.17.0" C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md
  ```

  预期：上面七处新增或改动的每一处都出现「0.17.0」。

### Task 2：新增 `credentials.md`

**文件**

- 新建 `plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md`

**输入与产出：** 输入是阶段设计的「新增 credentials.md」一节。产出是一份可直接照做的凭据说明。

- [ ] **步骤 1：写文件。** 用 Write 写 `C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md`：

  ```markdown
  # 凭据配置

  本文按 skill-up 0.17.0 写。`environment.agent_home: temporary` 是 0.17.0 才有的字段，旧版本没有，配了会被 `validate` 驳回。按上游 README 装或升 skill-up，本文不重复安装步骤。

  ## 凭据放哪

  `~/.skill-up/credentials.yaml`。这个文件不进仓库，也不进任何工程的目录。

  ## 最小写法

  ```yaml
  providers:
    anthropic:
      api_key: <你的 API key>
  ```

  要连自建网关时，再按协议补 `base_url`：

  ```yaml
  providers:
    company_gateway:
      api_key: <网关的 key>
      anthropic:
        base_url: https://gateway.example.com/anthropic
  ```

  ## 解析优先级

  1. 命令行 `--api-key`，最高。
  2. 进程环境变量（`ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN`、`OPENAI_API_KEY` 等）。
  3. `~/.skill-up/credentials.yaml`。

  ## `agent_home: temporary` 与凭据

  `temporary` 模式给每条用例各起一份临时 home，所以**不读 `credentials.yaml`**：它只认进程环境变量里的 `ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN` 或 `OPENAI_API_KEY`（Codex 那侧是 `OPENAI_API_KEY`）。

  要用 `temporary`，凭据必须在环境变量里，例如先 `setx ANTHROPIC_AUTH_TOKEN <值>`（Windows）或 `export ANTHROPIC_AUTH_TOKEN=<值>`（bash），再跑测。

  ## 没有显式凭据时

  用默认的 `inherited` 模式，也就是沿用本机 `claude login` 的登录态。代价是判官与被测共用会话目录，可能撞上 `usage-notes.md` 里「判官与被测会话相撞」那一节的问题。

  ## 别做的两件事

  - 不要把 key 写进仓库里的 `.env`。`.env` 只适合本机临时试验，且必须在 `.gitignore` 里。
  - 不要把 `credentials.yaml` 提交到任何仓库。

  ## 怎么确认配通了

  先 `skill-up validate <配置路径>`，过不了会直接说缺什么；再跑一条最小用例，看 `result.json` 里那条的 `judge_context` 有没有 `model`。有就说明判官拿到了凭据。
  ```

- [ ] **步骤 2：检查没有真实 key。**

  运行：

  ```bash
  grep -nE "sk-ant-[A-Za-z0-9]|sk-[A-Za-z0-9]{20,}" C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md
  ```

  预期：没有输出，退出码 1。

- [ ] **步骤 3：检查没有诱导把 key 写进仓库 `.env`。**

  运行：

  ```bash
  grep -n "\.env" C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md
  ```

  预期：只命中「别做的两件事」那一节，措辞是「不要」。

- [ ] **步骤 4：在 `test-case-design` 的 SKILL.md 或 README 里指向它。** 用 Edit 在 `plugin/skills/test-case-design/references/评测方案/skill-up/README.md` 里加一行：

  `凭据怎么配见 [credentials.md](credentials.md)。`

### Task 3：规则文件加两段并同步副本

**文件**

- 修改 `plugin/rules/skill-up-run-pass-criteria.md`
- 修改 `.claude/rules/skill-up-run-pass-criteria.md`

**输入与产出：** 输入是阶段设计的「规则文件加一段」与「报告输出目录固定到仓库内 runs/」两节。产出是两份逐字一致的规则文件，多出 `agent_home` 段与报告的落点。

- [ ] **步骤 1：改第 18 行的跑法。**

  Edit，old_string：`**分三遍跑，一遍一遍来。**每遍跑 \`skill-up run <配置路径> --iteration 0 --output-dir <这一批的目录>\`，三遍用同一个 \`--output-dir\`。`

  new_string：`**分三遍跑，一遍一遍来。**每遍跑 \`skill-up run <配置路径> --iteration 0 --output-dir evals/<技能名>/runs/<yyyy-MM-dd-HHmm>\`，三遍用同一个 \`--output-dir\`。`

- [ ] **步骤 2：在分三遍跑那段之后加报告落点说明。**

  Edit，在「不用 `--iteration 3`……」那行之后追加：

  ```markdown
  `--output-dir` 一律传仓库内的相对路径 `evals/<技能名>/runs/<这一批的时间戳>`，一批取一个时间戳、几条命令共用，报告就落在那个目录的 `iteration-N/` 下；不传时报告落在技能根旁边的 `<技能名>-workspace/`，不在 `runs/` 里。
  `evals/*/runs/` 已被 `.gitignore` 忽略，报告不进 git。
  ```

- [ ] **步骤 3：在并发那段之后加 `agent_home` 段。**

  ```markdown
  **跑测配置加上 `environment.agent_home: temporary`。**它让每条用例各用一份临时 home，判官与被测的会话目录不再共用——不隔离时判官可能读到被测的会话文件，报解析错误。
  它只对 `runtime none` 加本地 Claude Code / Codex 可用，且要求显式凭据出现在环境变量里（`ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN` 或 `OPENAI_API_KEY`）；没有就退回默认的 `inherited`，并在报告里说明为什么没用 `temporary`。配之前先跑 `skill-up --version` 确认是 0.17.0 或更高，低于它这个字段不存在。凭据怎么配见 `plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md`。
  ```

- [ ] **步骤 4：把整份文件同步到项目级副本。** 用 Read 读改完的 `plugin/rules/skill-up-run-pass-criteria.md` 全文，用 Write 写进 `.claude/rules/skill-up-run-pass-criteria.md`。

**注意**：`plugin/rules/skill-up-run-pass-criteria.md` 里现在没有以 `--output-dir` 开头的段落会与本步骤冲突的词；若实际内容与步骤 1–3 的 old_string 不符，停下报告，不要猜。

### Task 4：本机配置生效

**文件**

- 修改 `evals/` 下所有 `eval.yaml` 与 `eval-*.yaml`（共 8 份）的 `environment` 段

**输入与产出：** 输入是任务 3 写进规则的那条做法。产出是本机每一份评测配置都带上 `agent_home: temporary`。

本机已经满足前提：`ANTHROPIC_AUTH_TOKEN` 与 `ANTHROPIC_BASE_URL` 都在环境变量里，`~/.skill-up/credentials.yaml` 不需要建。

- [ ] **步骤 1：列出全部配置文件，确认当前都没写 `agent_home`。**

  运行：

  ```bash
  grep -rn "agent_home" C:/Study/shared-skills/evals/; echo "退出码: $?"
  ```

  预期：没有输出，退出码 1。

- [ ] **步骤 2：给 8 份配置各加一行。** 每份在 `environment:` 下一行加 `agent_home: temporary`，位置在 `type: none` 之后、`setup_steps` 之前（没有 `setup_steps` 的就加在 `type: none` 之后）。逐份用 Edit，不改其他行。

  文件清单：

  - `evals/architecture-design/eval.yaml`
  - `evals/high-level-design/eval.yaml`
  - `evals/nonfunctional-requirements/eval.yaml`
  - `evals/plain-language/eval.yaml`
  - `evals/plain-language/eval-no-skill.yaml`
  - `evals/requirements-doc/eval.yaml`
  - `evals/token-counter/eval.yaml`
  - `evals/token-counter/eval-clean-machine.yaml`
  - `evals/translate-docs/eval.yaml`

- [ ] **步骤 3：确认 9 份都加上了。**

  运行：

  ```bash
  grep -rc "agent_home: temporary" C:/Study/shared-skills/evals/*/eval*.yaml | grep ":1$" | wc -l
  ```

  预期：输出 `9`。

- [ ] **步骤 4：用 dry run 验证配置能被 0.17.0 接受。**

  运行：

  ```bash
  skill-up run C:/Study/shared-skills/evals/plain-language/eval.yaml --dry-run
  ```

  预期：退出码 0，输出里有计划的用例执行数；若报 `agent_home: temporary requires ...` 就说明凭据没进到进程环境变量，回到步骤 1 查环境。

- [ ] **步骤 5：真跑一条最少用例验证会话隔离生效。**

  运行：

  ```bash
  skill-up run C:/Study/shared-skills/evals/plain-language/eval.yaml --iteration 1 --include-case-name "*TC-6*" --output-dir C:/Study/shared-skills/evals/plain-language/runs/<当前时间戳> --parallelism 1
  ```

  预期：退出码 0 或 1（FAIL 也是 1）；`<output-dir>/iteration-1/result.json` 存在；跑完看 `~/.claude/projects/` 下有没有多出新目录——`temporary` 模式下会话目录在临时 home 里，本机 `~/.claude/projects/` 不该多出这次跑测的目录。

### Task 5：换成本机官方 0.17.0 版

**文件**

- 替换 `C:\Users\Administrator\.local\bin\skill-up.exe`

**输入与产出：** 本机现在的 `skill-up.exe` 是从 `C:\Study\skill-up` 源码编译的，与其他用户从官方下载的不是同一个二进制。换成官方发布包，版本行为才与别人一致。

- [ ] **步骤 1：下载官方包与校验和。**

  ```bash
  gh release download v0.17.0 --repo alibaba/skill-up --pattern "skill-up_0.17.0_windows_amd64.zip" --pattern "skill-up_0.17.0_checksums.txt" --dir C:/Study/shared-skills/.tmp/skill-up-official
  ```

- [ ] **步骤 2：核对校验和。** 实际 `sha256sum` 与 `skill-up_0.17.0_checksums.txt` 里那一行必须一致；不一致就停下重下，不要跳过。

- [ ] **步骤 3：备份现在这一个并替换。**

  ```bash
  cp ~/.local/bin/skill-up.exe ~/.local/bin/skill-up.exe.bak-source-build
  unzip -o C:/Study/shared-skills/.tmp/skill-up-official/skill-up_0.17.0_windows_amd64.zip -d C:/Study/shared-skills/.tmp/skill-up-official/extracted
  cp C:/Study/shared-skills/.tmp/skill-up-official/extracted/skill-up.exe ~/.local/bin/skill-up.exe
  ```

- [ ] **步骤 4：确认版本与二进制来源。**

  ```bash
  skill-up version
  ls -la ~/.local/bin/skill-up.exe*
  ```

  预期：版本 `0.17.0`；文件大小与官方包里的那个一致；三个备份都在（`bak-0.16.0`、`bak-source-build`）。

- [ ] **步骤 5：重跑一条用例确认官方包行为与源码编译的一致。**

  ```bash
  skill-up run C:/Study/shared-skills/evals/plain-language/eval.yaml --iteration 1 --include-case-name "*TC-6*" --output-dir C:/Study/shared-skills/evals/plain-language/runs/<新时间戳> --parallelism 1
  ```

  预期：PASS；`~/.claude/projects` 不新增目录。

### Task 6：抬版本号与整批验收

**文件**

- 修改 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `version`
- 修改 `.scratch/upstream-rate-limit-report/plan.md`：阶段 6 末尾记一行结果

- [ ] **步骤 1：把两处版本号抬最后一位。** Read 两个文件确认现在是 1.41.2，Edit 各改成 1.41.3。

- [ ] **步骤 2：跑版本一致检查。**

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh version-consistency
  ```

  预期：末尾一行「全部通过」，退出码 0。

- [ ] **步骤 3：确认规则文件两段都在。**

  ```bash
  grep -c "evals/<技能名>/runs/<yyyy-MM-dd-HHmm>\|environment.agent_home: temporary" C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md
  ```

  预期：输出至少 2。

- [ ] **步骤 4：确认副本一致、没碰上游。**

  ```bash
  cmp C:/Study/shared-skills/plugin/rules/skill-up-run-pass-criteria.md C:/Study/shared-skills/.claude/rules/skill-up-run-pass-criteria.md && echo 一致
  ```

  预期：输出「一致」。

- [ ] **步骤 5：非 BMP 字符。**

  ```bash
  cd C:/Study/shared-skills && python -c "
  files = ['plugin/rules/skill-up-run-pass-criteria.md', '.claude/rules/skill-up-run-pass-criteria.md', 'plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md', 'plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md']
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

- [ ] **步骤 6：全量检查。**

  ```bash
  bash C:/Study/shared-skills/checks/verify.sh
  ```

  预期：末尾一行「全部通过」，退出码 0。

- [ ] **步骤 7：在 `plan.md` 阶段 6 记下结果。**

- [ ] **步骤 8：提交（需用户授权）。**

  ```bash
  git -C C:/Study/shared-skills add plugin/rules/skill-up-run-pass-criteria.md .claude/rules/skill-up-run-pass-criteria.md plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md plugin/skills/test-case-design/references/评测方案/skill-up/README.md plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json .scratch/upstream-rate-limit-report/ evals/*/eval.yaml evals/*/eval-*.yaml
  git -C C:/Study/shared-skills commit -m "docs(test-case-design): 同步 skill-up 0.17.0，补凭据说明，agent_home 与报告目录进规则"
  ```

  提交信息不加任何署名行。

## 自检

- 设计文档每一条都有任务落它：`usage-notes.md` 七处加两节在任务 1；`credentials.md` 在任务 2；规则两段与副本在任务 3；本机 9 份配置加 `agent_home` 在任务 4；换官方 0.17.0 在任务 5；版本号与验收在任务 6。
- Review Focus 五条各落在任务 1 步骤 7、任务 1 步骤 6、任务 2 步骤 2/3、任务 3 步骤 4、任务 6 步骤 2。
- 计划里没有留待定项：文字照设计原文；若实际文件内容与 old_string 不符，计划要求停下报告而不是猜。
- 任务 4 是这次新增的：文档写了但本机没配上等于没生效，所以 9 份配置一并加 `agent_home: temporary`，并用 dry run 与一条真跑验证。
- 任务 5 也是这次新增的：本机的 skill-up 是源码编译的，只换成本机这一个二进制，与其他用户从官方下载的不是同一个；换之前先校验 sha256。
