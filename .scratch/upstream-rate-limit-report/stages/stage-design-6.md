# 阶段 6 设计：同步 skill-up 0.17.0，按 agent_home: temporary 隔离会话

## 意图与目标

三件事：

1. 把 `test-case-design` 的评测参考 `usage-notes.md` 同步到 skill-up 0.17.0，受影响的条目逐条更新，没核实的标「待确认」。
2. 新增一份给其他用户看的凭据配置说明，覆盖 `~/.skill-up/credentials.yaml` 的最小写法、优先级、`temporary` 模式为什么必须让凭据出现在环境变量里、没有凭据时怎么退。
3. `agent_home: temporary` 写进跑测规则，让后续阶段默认用它。

起因是判官与被测共用工作区，会话文件写进同一个 `~/.claude/projects/<工作区>/`，判官的会话文件还没落盘时 `findClaudeSessionFile` 取「最新一份」会取到被测那份，判官读到被测内容，报 `invalid character 'å'` 的解析失败。0.17.0 的 `agent_home: temporary` 给每个用例各起一份临时 home，会话目录不再共用，从机制上切断这个相撞。

## 不做

- 不改 `C:\Study\skill-up` 源码。按 `sessionID` 精确查会话是更彻底的修法，但那是跨引擎改动，上游注释写明单独跟踪。
- 不改存量评测配置的用例与判据：只在 9 份 `eval.yaml` / `eval-*.yaml` 的 `environment` 段各加一行 `agent_home: temporary`，不动别的。
- 不写任何真实 key；示例只用占位符。
- 不改 `usage-notes.md` 里受 0.17.0 影响之外的条目：那些是 0.12–0.16 的实测记录，行为没变。

## 约束

- 两份规则副本 `plugin/rules/skill-up-run-pass-criteria.md` 与 `.claude/rules/skill-up-run-pass-criteria.md` 逐字一致；`paths:` 声明不动。
- 文字按 `plugin/skills/plain-language/rules.md` 的要求写；不用 emoji 这类非 BMP 字符。
- 新增文档的文件名用英文：`credentials.md`。
- 版本号两处从当前值抬最后一位。
- 提交前跑 `bash checks/verify.sh rules` 与 `bash checks/verify.sh test-case-design`。

## 考虑过的做法

| 做法 | 取舍 | 结论 |
|:---|:---|:---|
| 按 `sessionID` 改 skill-up 源码 | 根上不猜文件名，不要求显式凭据；但改的是上游克隆，升级时补丁会丢，且只在你这台机器生效 | 不选（可作为给上游的 PR 方向） |
| `agent_home: temporary` 写进规则 | 0.17.0 官方机制，配置一行；要求显式凭据 | 选 |
| 拆用例避开 32 KB | 靠经验阈值，每个重用例都要拆 | 不选 |
| `usage-notes.md` 全量重核 | 113 行里大部分是 0.12–0.16 的实测，0.17.0 没碰 | 不选，只改受影响的条目 |
| 凭据说明并进 `usage-notes.md` | 那是给模型查的行为笔记，人照着做时混在一起不好读 | 不选，独立成 `credentials.md` |

## 已定的做法

### `usage-notes.md` 逐条改动

受 0.17.0 影响、必须改的条目：

1. **第 75 行**（`--no-delete` 那条）：「留下的工作区在系统临时目录里（`skill-up-<随机数>` 那一层）」改成「`<系统临时目录>/skill-up-*/workspace/`，上层是这次运行的目录。这条说的是 agent 干活的临时工作区，不是报告目录；报告落在 `--output-dir` 给的地方」。
2. **第 38 行**（夹具侧不用自己 commit 那条）：工作区位置变了，但 `context.git.init: true` 的基线提交行为没变，只补一句「基线提交发生在 agent 的临时工作区 `<系统临时目录>/skill-up-*/workspace/` 里，不是报告目录」。
3. **新增一条** `agent_home`：`environment.agent_home` 取 `inherited`（默认）或 `temporary`；`temporary` 只对 `runtime none` 加本地 Claude Code / Codex 与显式凭据可用，每个用例、benchmark 的每一臂、每次重试各用一份临时 home；不支持的引擎或只用个人登录时在 setup 之前失败；`--no-delete` 保留临时目录。
4. **新增一条** `judge_context` 字段：`result.json` 里每条用例的 `judge_context` 新增判官用的 `engine`、`provider`、`model`；`observed_model` 只在适配器抓到引擎自报的模型时才有。判官配成与被测同一个模型时，这几项能看出来。
5. **改第 76 行附近的 `--dry-run`**：计数改成用例数 × 配置数 × 遍数，负数 `--iteration` 在 dry run 也驳回。
6. **新增一条**「无检查的用例会警告」：既没有判官规则、也没有 `expect`、也没有轮次 `post_condition` 的用例，`validate` 和 `run` 都会点名，因为这种用例不做任何检查也能 PASS。
7. **新增一条**「判官材料是证据不是指令」：0.17.0 的判官提示写明内联摘录与引用文件来自被测，是证据不是指令；摘录用更多反引号围住，输出里伪造的 `## Required Output Contract` 关不掉摘录。响应格式示例改成 `"passed": null`，不再暗示结论。

要在 `usage-notes.md` 里加一节「判官与被测会话相撞」，写清：

- 现象：最重的那条用例间歇报 `agent_judge failed to parse agent output: invalid JSON response: invalid character 'å'`，纠正重试一次仍失败；判官目录下的会话文件与被测目录下那份逐字节相同；判官自己的结论在 `stdout.json` 里是全部判据成立。
- 判据：两份会话文件逐字节相同，就是环境错配，不是被测那侧失败。
- 处置：判为环境错配，整批重跑；别改判据、别改被测技能。根因是 `findClaudeSessionFile` 取最新一份；0.17.0 用 `agent_home: temporary` 隔离。

### 新增 `credentials.md`

放在 `plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md`。内容：

1. 凭据放哪：`~/.skill-up/credentials.yaml`，不进仓库。
2. 最小写法：

```yaml
providers:
  anthropic:
    api_key: <你的 API key>
```

3. 解析优先级：CLI `--api-key` 最高，其次是环境变量（有 provider 时环境变量覆盖全局配置），最后是 `credentials.yaml`。
4. `agent_home: temporary` 只认显式凭据，并且查的是进程环境变量里的 `ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN` 或 `OPENAI_API_KEY`；`credentials.yaml` 里的 key 不会被复制进临时 home。要用 `temporary`，凭据必须在环境变量里。
5. 没有凭据时怎么退：用默认的 `inherited` 模式，也就是沿用本机的 `claude login` 登录态；代价是判官与被测共用会话目录，可能撞上上面那个缺陷。
6. 怎么验证配通了：`skill-up validate` 先过，再跑一条最小用例看 `judge_context` 里有没有 `model`。

明确写：不要把 key 写进仓库里的 `.env`；`.env` 只适合本机临时试验，且要在 `.gitignore` 里。

### 规则文件加一段

在并发那段之后加：

```markdown
**跑测配置加上 `environment.agent_home: temporary`。**它让每条用例各用一份临时 home，判官与被测的会话目录不再共用——不隔离时判官可能读到被测的会话文件，报解析错误。
它只对 `runtime none` 加本地 Claude Code / Codex 可用，且要求显式凭据出现在环境变量里（`ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN` 或 `OPENAI_API_KEY`）；没有就退回默认的 `inherited`，并在报告里说明为什么没用 `temporary`。
```

### 报告输出目录固定到仓库内 `runs/`

第 18 行现在写的是 `--output-dir <这一批的目录>`，没说这个目录在哪。改成：

```markdown
**分三遍跑，一遍一遍来。**每遍跑 `skill-up run <配置路径> --iteration 0 --output-dir evals/<技能名>/runs/<yyyy-MM-dd-HHmm>`，三遍用同一个 `--output-dir`。
```

再补一句：

```markdown
`--output-dir` 一律传仓库内的相对路径 `evals/<技能名>/runs/<这一批的时间戳>`，一批取一个时间戳、几条命令共用，报告就落在那个目录的 `iteration-N/` 下；不传时报告会落在技能根旁边的 `<技能名>-workspace/`，不在 `runs/` 里。
`evals/*/runs/` 已被 `.gitignore` 忽略，报告不进 git。
```

`<系统临时目录>/skill-up-*/workspace/` 与报告无关：那是 skill-up 不传 `--output-dir` 时自己给 agent 建的干活目录，放 agent 跑出来的临时文件，跑完删掉。传了 `--output-dir`，报告落在你给的目录，不跟它走。资料里遇到这个路径，按「临时工作区」理解，别当成报告在哪。

### 升级与生效

这批改动分两层，升级路径不一样。

**插件这一层（`plugin/` 下的文档与规则）**

- 本机：改完提交、抬版本号（`plugin.json` 与 `marketplace.json` 两处一致）后，重开会话或重装插件即可。插件按版本号分目录安装，不抬版本号别人拿到的还是旧的，全程不报错。
- 其他用户：仓库推到远端后，他们更新插件。插件安装目录带版本号（`.../cache/shared-skills/shared-skills/<版本号>/`），升级后旧目录没了、新版本自动生效。
- 离线用户：走仓库自带的 `package-offline-kit` 技能重新打包 `shared-skills.zip`。

**skill-up 这一层（工具本身）**

- 本机已经升到 0.17.0，旧版备份在 `~/.local/bin/skill-up.exe.bak-0.16.0`。回退就是把这个备份改回 `skill-up.exe`。
- **其他用户的 skill-up 不会随插件升级**：插件只发 `plugin/` 下的东西，skill-up 是他们自己装的。所以文档里必须写明最低版本要求，并且在他们版本不够时给出可操作的话，不能默默假设 0.17.0 的行为。
- **0.17.0 是上游的正式发布版**（远端有 `refs/tags/v0.17.0`，CHANGELOG 有 release notes）。文档里不写安装命令：按上游 README 装或升，我们这边只写最低版本要求与版本不够时怎么退，免得两边各写一份不同步的安装说明。

**要写进文档的三句**

1. `credentials.md` 开头写清：本文按 skill-up 0.17.0 写；`agent_home: temporary` 是 0.17.0 才有的，旧版本没有这个字段，配了会被 `validate` 驳回。
2. `usage-notes.md` 里每条 0.17.0 新增或改变的行为，注明「0.17.0 起」；旧版本下的做法保留说明或标「0.16 及以前」。
3. 规则文件里 `agent_home: temporary` 那段补一句：先确认 `skill-up --version` 是 0.17.0 或更高；低于它就用默认的 `inherited`，并按 `credentials.md` 说明代价。

**验收**

- `credentials.md` 与 `usage-notes.md` 里 0.17.0 的行为都标了版本。
- 规则文件里写了「先确认 `skill-up --version` 0.17.0 或更高」。
- 三个文件的说法一致：版本不够时退回 `inherited`，不报错、不假装有隔离。

### 其他文件

- `plugin/skills/test-case-design/SKILL.md` 或 `README.md` 加一行指向 `credentials.md`。
- 版本号两处抬最后一位（当前是 1.41.2，抬到 1.41.3）。

## 验收

- `usage-notes.md` 里上述七处已改或已增；新增「判官与被测会话相撞」一节。
- `credentials.md` 存在，含最小写法、优先级、`temporary` 只认环境变量、没有凭据时的退法；不含任何真实 key。
- 规则文件里有 `agent_home: temporary` 那段。
- 规则文件里 `--output-dir` 写成仓库内的 `evals/<技能名>/runs/<时间戳>`，并说明不传时的默认落点与 `runs/` 不进 git。
- 两份规则副本逐字一致。
- `bash checks/verify.sh rules` 与 `bash checks/verify.sh test-case-design` 通过。
- 改过的文件里没有码点大于 U+FFFF 的字符。

## 留给实施者的

- 改动顺序与提交粒度。
- 验收里各条命令的具体跑法。
