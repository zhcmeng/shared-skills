# 评测出错时停下报告

## 目标

跑评测时遇到上游限流（额度上限、HTTP 529 容量不足）或评测出现 ERROR，模型把报错原文、已有证据和可选做法报给用户，等用户决定。不自行改运行配置，不改测试设计，不预授权后续改动。

评测分三遍跑，任一遍出现 FAIL 或 ERROR 就停下报告，不跑下一遍；三遍都全过才算通过。

test-case-design 技能与评测跑测规则里，出错时的处理一律按职责判：属于模型自己的（脚本有 bug、命令的参数或路径写错）自己修；属于上游或用户的（上游服务故障、运行配置、测试设计、用户机器环境）报告用户；判不出来按报告处理。只给原则，不列例外清单。

写评测配置时 `pass_threshold` 一律显式写 `1.0`；不写时 skill-up 取默认 0.7，与写 0.7 一样允许有判据不成立，不算 100% 通过。

## 前提

- 决策来源：2026-12-07 的对话。没有待定决策，所以没有 `map.md` 与 `issues/`。
- 落点：不新增规则文件，只改 [../../plugin/rules/skill-up-run-pass-criteria.md](../../plugin/rules/skill-up-run-pass-criteria.md)。
- `paths:` 保持不变，约束只在碰到评测配置文件与结果文件时加载；评测以外的场景不归它管。
- 规则正文要写死的内容：
  - 报告三样：报错原文、已有证据、可选做法。
  - 禁止三样：改运行配置、改测试设计、预授权后续改动。
- 现有最后一段对 ERROR 的说明：整段压成一句，并进新加的那段。
- 版本号：对原有内容的修改，按 README「维护」一节抬最后一位，1.39.0 抬到 1.39.1，两处一起抬。
- 提交前检查：`bash checks/verify.sh rules`（盯 `plugin/rules/`）与 `bash checks/verify.sh test-case-design`（盯 `plugin/skills/`）。
- 另一个 effort [skill-up-version-notice](../skill-up-version-notice/plan.md) 也在抬版本号（新增 hook，抬中间位）。两边同时存在时，以交付时实际版本为准，不写死 1.39.1。
- 本阶段按仓库流程走：先 `brainstorming` 出设计文档（`stages/stage-design-1.md`），设计获批后 `writing-plans` 出实施计划（`stages/stage-plan-1.md`），确认后执行。
- 阶段 2 的决策同样来自 2026-12-07 的对话，事实依据是本机 skill-up 0.16.0 的行为：
  - `--iteration 0` 扫 `--output-dir` 里已有的 `iteration-N` 目录，取最大编号加一；目录不存在或里面没有 `iteration-N` 时取 1（`C:\Study\skill-up\internal\runner\runner.go:891`）。所以三次都跑 `--iteration 0` 加同一个 `--output-dir`，分别落进 iteration-1、2、3。
  - 每遍的结果在 `<output-dir>/iteration-N/result.json`，`case_results` 里每条有 `status`，取值 `PASS` / `FAIL` / `ERROR`。
  - `--iteration` 大于 1 时才打印汇总行，所以分遍跑要读 `result.json` 判断这一遍有没有出错。
- 阶段 3 的决策来自 2026-12-08 的对话。判据是职责二分，不按「能不能修」「试过几轮」分；写原则，不列例外清单（清单总会有遗漏，模型会拿「不在清单里」当台阶）。
- 阶段 3 的范围只限 test-case-design 技能与 `plugin/rules/skill-up-run-pass-criteria.md`；其他技能按用户判断是正确的，不动。盘点明细在 `.tmp/research/duty-boundary-audit/notes.md`。
- 阶段 4 的决策来自 2026-12-08 的对话：不管 skill-up 的默认值 0.7，`pass_threshold` 严格按 `1.0`。约束落在写评测配置的时候，不加跑测前检查；存量配置由用户自己改。skill-up 默认 0.7 的依据是 `C:\Study\skill-up\internal\judge\agent_judge.go:25` 的 `DefaultPassThreshold = 0.7`。

## 阶段

### 阶段 1：规则正文

- **目的**：让「上游限流、容量不足、评测 ERROR 时停下报告」成为跑评测时生效的约束，并去掉全仓四处把它往重跑上推的话。
- **设计文档**：[stages/stage-design-1.md](stages/stage-design-1.md)
- **改哪些文件**：
  - [../../plugin/rules/skill-up-run-pass-criteria.md](../../plugin/rules/skill-up-run-pass-criteria.md)：末尾一段换成两段
  - [../../.claude/rules/skill-up-run-pass-criteria.md](../../.claude/rules/skill-up-run-pass-criteria.md)：整份复制成与上一份逐字一致
  - [../../plugin/skills/test-case-design/references/文档模板.md](../../plugin/skills/test-case-design/references/文档模板.md)：第 427 行那段末尾
  - [../../plugin/skills/test-case-design/references/文档示例.md](../../plugin/skills/test-case-design/references/文档示例.md)：第 294 行那段末尾
  - [../../plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md](../../plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md)：第 84 行那条
  - [../../plugin/.claude-plugin/plugin.json](../../plugin/.claude-plugin/plugin.json) 与 [../../.claude-plugin/marketplace.json](../../.claude-plugin/marketplace.json)：版本号
- **阶段设计要定的事**：
  - 规则文件新加的两段正文。
  - 三处技能文档里那句改写成什么。
  - 规则正文与技能文档都按 [../../plugin/skills/plain-language/rules.md](../../plugin/skills/plain-language/rules.md) 的要求写。
- **完成判据**：
  - `plugin/` 下搜不到「重跑一遍通常就有结论」。
  - 规则文件末尾是四段：ERROR 是结果不是原因、原因在上游、原因在自己这边、拿不出证据。
  - 规则文件的 `paths:` 声明与现在一致。
  - `bash checks/verify.sh rules` 与 `bash checks/verify.sh test-case-design` 通过。
  - 两处版本号一致。
  - 正文不含 emoji 这类非 BMP 字符。
- **执行结果**：规则文件与项目级副本、三处技能文档共五处文字已改，版本号 1.39.0 抬到 1.39.1；`verify.sh rules`、`verify.sh test-case-design`、`verify.sh version-consistency`、`verify.sh --changed` 全部通过；未提交。

### 阶段 2：分遍跑，出错即停

- **目的**：评测不再一次跑完三遍。分三遍跑，任一遍出现 FAIL 或 ERROR 就停下报告，不跑下一遍。口径不变：三遍都全过才算通过。
- **设计文档**：[stages/stage-design-2.md](stages/stage-design-2.md)
- **改哪些文件**：
  - [../../plugin/rules/skill-up-run-pass-criteria.md](../../plugin/rules/skill-up-run-pass-criteria.md)：跑法那段
  - [../../.claude/rules/skill-up-run-pass-criteria.md](../../.claude/rules/skill-up-run-pass-criteria.md)：整份复制成与上一份逐字一致
  - [../../plugin/skills/test-case-design/references/文档模板.md](../../plugin/skills/test-case-design/references/文档模板.md)、[文档示例.md](../../plugin/skills/test-case-design/references/文档示例.md)、[评测方案/skill-up/usage-notes.md](../../plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md)：三处提到跑法的地方
  - 版本号阶段 1 已抬过，阶段 2 不再抬：一批内容共用一个号。
- **阶段设计要定的事**：
  - 规则里跑法那段写成什么：三次都跑 `skill-up run <配置路径> --iteration 0 --output-dir <同一目录>`，每遍后读 `<目录>/iteration-N/result.json` 的 `case_results`，有哪条 `status` 不是 `PASS` 就停下。
  - 停下后 FAIL 与 ERROR 各报告什么：FAIL 照实记下哪条用例、哪条判据没过；ERROR 报报错原文、已有证据、可选做法。都等用户决定。
  - 三处技能文档里的跑法怎么改。
- **完成判据**：
  - 规则与三处技能文档里不再出现 `--iteration 3`。
  - 规则里写明分遍跑的命令、每遍后读 `result.json`、有非 `PASS` 就停。
  - 口径「三遍都全过才算通过」与现在一致。
  - 两份规则副本逐字一致。
  - `bash checks/verify.sh rules` 与 `bash checks/verify.sh test-case-design` 通过。
  - 正文不含 emoji 这类非 BMP 字符。
- **执行结果**：规则文件与项目级副本、两处技能文档（`文档模板.md`、`文档示例.md`）已改并提交（`24fdb69`、`5d61f3d`）。整批评审后修了 4 条 Important 与 5 条 Minor（`16add71`、`4b0862a`），版本号抬到 1.39.2。全量 `verify.sh` 全部通过。

### 阶段 3：出错按职责判

- **目的**：把 test-case-design 技能与评测跑测规则里「按能不能修、试过几轮分」的说法，全部换成按职责分：模型自己的自己修，上游或用户的报告用户，判不出来按报告处理。
- **设计文档**：[stages/stage-design-3.md](stages/stage-design-3.md)
- **改哪些文件**：
  - [../../plugin/rules/skill-up-run-pass-criteria.md](../../plugin/rules/skill-up-run-pass-criteria.md)：触发信号那段
  - [../../.claude/rules/skill-up-run-pass-criteria.md](../../.claude/rules/skill-up-run-pass-criteria.md)：整份复制成与上一份逐字一致
  - [../../plugin/skills/test-case-design/SKILL.md](../../plugin/skills/test-case-design/SKILL.md)：第 40 行那段
  - [../../plugin/skills/test-case-design/references/异常处理.md](../../plugin/skills/test-case-design/references/异常处理.md)：开头两条、整张表的表头与各行
  - [../../plugin/.claude-plugin/plugin.json](../../plugin/.claude-plugin/plugin.json) 与 [../../.claude-plugin/marketplace.json](../../.claude-plugin/marketplace.json)：版本号抬最后一位
- **阶段设计要定的事**：
  - 原则那段正文怎么写：归模型自己的（脚本有 bug、命令的参数或路径写错）自己修；归上游或用户的（上游服务故障、运行配置、测试设计、用户机器环境）报告用户；判不出来按报告处理。
  - `异常处理.md` 那张表的新表头与每一行：表头加「属于谁」一栏，取值只有两种，判不出来的行归「上游或用户」。
  - 产出目录不可写、参考文件缺失、脚本报错这三类各改成什么。
- **完成判据**：
  - `plugin/` 下搜不到「能自己修的先自己修」「同一处修过一轮还是失败」「修不好才告诉用户」。
  - `异常处理.md` 的表有「属于谁」一栏。
  - 规则文件里不再有触发信号的枚举。
  - 两份规则副本逐字一致。
  - `bash checks/verify.sh rules` 与 `bash checks/verify.sh test-case-design` 通过。
  - 正文不含 emoji 这类非 BMP 字符。
- **执行结果**：规则文件与项目级副本、`SKILL.md`、`异常处理.md` 已改；`文档模板.md`、`文档示例.md`、`usage-notes.md` 里阶段 1 留下的三分写法一并改成原则；版本号 1.39.2 抬到 1.39.3；全量 `verify.sh` 全部通过；已提交并推送（`7d51e80`）。

### 阶段 4：pass_threshold 严格按 1.0

- **目的**：规则里把 `pass_threshold: 1.0` 从建议改成硬要求：写评测配置时一律显式写 `1.0`；不写时 skill-up 取默认 0.7，与写 0.7 一样不算 100% 通过。
- **设计文档**：[stages/stage-design-4.md](stages/stage-design-4.md)
- **改哪些文件**：
  - [../../plugin/rules/skill-up-run-pass-criteria.md](../../plugin/rules/skill-up-run-pass-criteria.md)：第 24–26 行那三句
  - [../../.claude/rules/skill-up-run-pass-criteria.md](../../.claude/rules/skill-up-run-pass-criteria.md)：整份复制成与上一份逐字一致
  - [../../plugin/.claude-plugin/plugin.json](../../plugin/.claude-plugin/plugin.json) 与 [../../.claude-plugin/marketplace.json](../../.claude-plugin/marketplace.json)：版本号抬最后一位
- **阶段设计要定的事**：
  - 那三句改成什么：写评测配置时一律显式写 `pass_threshold: 1.0`；不写时 skill-up 取默认 0.7；写 0.7 这类值时得分到了 0.7 就判 PASS；后两种都允许有判据不成立，不算 100% 通过。
- **完成判据**：
  - 规则文件里不再出现「新落成的评测配置按 `1.0` 写」。
  - 规则文件里写明「写评测配置时一律显式写 `pass_threshold: 1.0`」与「不写时 skill-up 取默认 0.7」。
  - 规则文件第 1–23 行与第 27 行以后与现在一致。
  - 两份规则副本逐字一致。
  - `bash checks/verify.sh rules` 通过。
  - 正文不含 emoji 这类非 BMP 字符。
- **执行结果**：规则文件与项目级副本第 24–26 行已改；版本号 1.39.3 抬到 1.39.4；全量 `verify.sh` 全部通过；已提交 `ce85175`，后来随版本提示那个分支合并抬到 1.40.0。

### 阶段 5：评测用例默认并发跑

- **目的**：规则文件里加一条并发规则：`cases.parallelism` 取 `min(用例中最大可并行的数量, 8)`，互相扰的那几条算一条并发的位置，要真错开就拆到另一份 `eval.yaml` 取 1 单独跑。
- **设计文档**：[stages/stage-design-5.md](stages/stage-design-5.md)
- **改哪些文件**：
  - [../../plugin/rules/skill-up-run-pass-criteria.md](../../plugin/rules/skill-up-run-pass-criteria.md)：`pass_threshold` 那段后面加一段
  - [../../.claude/rules/skill-up-run-pass-criteria.md](../../.claude/rules/skill-up-run-pass-criteria.md)：整份复制成与上一份逐字一致
  - [../../plugin/.claude-plugin/plugin.json](../../plugin/.claude-plugin/plugin.json) 与 [../../.claude-plugin/marketplace.json](../../.claude-plugin/marketplace.json)：版本号抬最后一位
- **阶段设计要定的事**：
  - 并发规则那段正文。
  - 「用例中最大可并行的数量」怎么算：互相扰的那一组整体只占一条并发的位置（15 条里 3 条互相扰算 13 条）。
  - 互相扰的那几条怎么落：skill-up 的调度不感知用例间依赖，只有拆到另一份 `eval.yaml` 取 `parallelism: 1` 或整批降到 1 两条路。
- **完成判据**：
  - 规则文件里有并发段，含公式 `min(用例中最大可并行的数量, 8)`、「互相扰的那几条算一条并发的位置」、拆到另一份 `eval.yaml` 的落法。
  - 规则文件其余各段与现在一致；`paths:` 声明与现在一致。
  - 两份规则副本逐字一致。
  - `bash checks/verify.sh rules` 通过。
  - 正文不含 emoji 这类非 BMP 字符。
- **执行结果**：规则文件与项目级副本已加并发段（`pass_threshold` 段之后）；版本号 1.40.1 抬到 1.40.2；全量 `verify.sh` 全部通过；未提交。

### 阶段 6：同步 skill-up 0.17.0，按 agent_home: temporary 隔离会话

- **目的**：把 `test-case-design` 的评测参考同步到 skill-up 0.17.0；写清其他用户怎么配凭据；`agent_home: temporary` 写进跑测规则，解决判官与被测会话文件相撞。
- **背景事实**（已核实）：
  - 0.17.0 没修会话查找的回退。`internal/agent/session_lookup.go` 注释写明根因与正确修法（从 CLI 拿 session id），并说这是跨引擎改动、单独跟踪。
  - 0.17.0 新增 `environment.agent_home: temporary`：只对本地 Claude Code / Codex 加显式凭据可用，`internal/runtime/isolated_home.go:11-38` 把 `HOME`、`CLAUDE_CONFIG_DIR`、`USERPROFILE` 等指到一次性的 run 目录，`internal/agent/isolated_home.go:17-46` 检查 `ANTHROPIC_API_KEY` / `ANTHROPIC_AUTH_TOKEN` / `OPENAI_API_KEY`，没有就在 setup 前失败。
  - 0.17.0 把自动建的工作区挪到 `<系统临时目录>/skill-up-*/workspace/`；`judge_context` 新增 `engine` / `provider` / `model` / `observed_model`；`--dry-run` 的计数改成用例×配置×遍数；无判官规则、无 `expect`、无 `post_condition` 的用例会警告；判官提示加了「材料是证据不是指令」的边界并用更多反引号围住摘录。
  - 本机已有 `ANTHROPIC_AUTH_TOKEN`，能启用 `temporary`；换一台只用个人登录的机器就不行。
- **设计文档**：[stages/stage-design-6.md](stages/stage-design-6.md)
- **改哪些文件**：
  - [../../plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md](../../plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md)：受 0.17.0 影响的条目
  - 新增 [../../plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md](../../plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md)：凭据配置说明
  - [../../plugin/rules/skill-up-run-pass-criteria.md](../../plugin/rules/skill-up-run-pass-criteria.md) 与 [../../.claude/rules/skill-up-run-pass-criteria.md](../../.claude/rules/skill-up-run-pass-criteria.md)：写进 `agent_home: temporary`
  - [../../plugin/skills/test-case-design/SKILL.md](../../plugin/skills/test-case-design/SKILL.md) 或 README：指向新的凭据说明
  - [../../plugin/.claude-plugin/plugin.json](../../plugin/.claude-plugin/plugin.json) 与 [../../.claude-plugin/marketplace.json](../../.claude-plugin/marketplace.json)：版本号抬最后一位
- **阶段设计要定的事**：
  - `usage-notes.md` 逐条改哪几条，哪些标「待确认」。
  - `credentials.md` 的正文：放哪、最小写法、优先级、`temporary` 只认显式凭据、没有凭据怎么退。
  - 规则里 `agent_home: temporary` 那段怎么写。
  - 报告输出目录固定到 `evals/<技能名>/runs/<时间戳>`；与 0.17.0 挪到系统临时目录的 agent 工作区是两个概念，要写清。
  - 升级与生效分两层：插件那层抬版本号后本机重开会话、其他用户更新插件或重打离线包；skill-up 那层不随插件升级，文档里要写最低版本与版本不够时怎么退。
- **完成判据**：
  - `usage-notes.md` 里受 0.17.0 影响的条目已更新，没核实的标「待确认」。
  - `credentials.md` 存在，含最小 YAML 写法、优先级、没有凭据时的退法，且不含任何真实 key。
  - 规则文件里有 `agent_home: temporary` 那段。
  - `credentials.md` 与 `usage-notes.md` 里 0.17.0 的行为都标了版本；规则文件里写了「先确认 `skill-up --version` 0.17.0 或更高」。
  - 两份规则副本逐字一致。
  - `bash checks/verify.sh rules` 与 `bash checks/verify.sh test-case-design` 通过。
  - 正文不含 emoji 这类非 BMP 字符。
- **执行结果**：`usage-notes.md` 同步 0.17.0 七处并新增第八节；新增 `credentials.md`；规则文件加 `--output-dir` 落点与 `agent_home: temporary` 两段并同步副本；README 锁定版本改 v0.17.0；9 份评测配置加 `agent_home: temporary`，dry run 与真跑各验证一次（跑测前后 `~/.claude/projects` 都是 940 个目录，隔离生效）；本机 skill-up 从源码编译版换成官方 0.17.0 发布包（sha256 校验通过，旧版备份 `skill-up.exe.bak-source-build`）；`tests/test-case-design/test_example.py` 的 `VENDOR_FILES` 与 `VENDOR_PIN` 同步；版本号 1.41.2 抬到 1.41.3；全量 `verify.sh` 全部通过；未提交。

## 评审修正（阶段 3、4 与 Minor 规则三批）

- 三批提交（`7d51e80`、`ce85175`、`69781d4`）补做了一轮独立评审：5 条 Important、10 条 Minor，没有 Critical。
- 全部 15 条已修：规则文件三处「谁说了算」划清（第 25 行读不到 `result.json` 也先判归谁；第 37 行限定只管 ERROR，FAIL 与 SKIP 不走这条；第 15 行删掉「决定不修的 Minor 记下理由」这一档，Minor 全部修掉）；`pass_threshold` 按源码补全层级与判官类型；`异常处理.md` 补回「自己产出的内容对不上检查器」「测试依据先找一遍」「目录不存在先建」；措辞与同步类全部处理。
- 版本号 1.40.0 抬到 1.40.1；全量 `verify.sh` 全部通过；未提交。

## 依赖关系

```text
阶段 1：规则正文（已完成）
   |
   v
阶段 2：分遍跑，出错即停（已完成）
   |
   v
阶段 3：出错按职责判（已完成）
   |
   v
阶段 4：pass_threshold 严格按 1.0（已完成）
   |
   v
阶段 5：评测用例默认并发跑（已完成）
   |
   v
阶段 6：同步 skill-up 0.17.0，按 agent_home: temporary 隔离会话
```

阶段 2 改的是阶段 1 改过的同一批文件的同一段，替换以阶段 1 的结果为起点。阶段 2 的设计不依赖阶段 1 里报告三样、禁止四样这些措辞。

阶段 3 改的规则文件那处是阶段 1、2 写下的文字，替换以它们的最终结果为起点。阶段 3 改的 `SKILL.md` 与 `异常处理.md` 此前没被这个 effort 动过。

阶段 4 改的规则文件那三句是阶段 1 写下的文字，替换以阶段 3 的最终结果为起点。阶段 4 不动技能文档。

阶段 5 在阶段 4 改完的 `pass_threshold` 段后面加一段，不改其余各段。阶段 5 不动技能文档与存量配置。

阶段 6 改的是阶段 1–5 写下的规则文件（新增 `agent_home` 段）、`test-case-design` 的评测参考（此前只被阶段 1 动过 `usage-notes.md` 一处）与一份新文件。阶段 6 不动存量配置。

## 范围外

- 不新增规则文件，不动规则条数。
- 不去掉 `paths:`，不管评测以外的场景。
- 不加 hook 拦配置修改：当时改的是评测配置和一句授权，hook 分不清哪次修改属于这种情况。
- 不改这四处以外的任何文字：test-case-design 技能里其他提到 ERROR、并发、重跑的地方保持原样。
- 不改 skill-up 工具本身：`C:\Study\skill-up` 是 alibaba/skill-up 的克隆，0.16.0 没有提前停止的选项；这次靠分遍跑实现早停。
- 不改 test-case-design 技能与 `plugin/rules/skill-up-run-pass-criteria.md` 以外的任何技能：`agent-desktop`、`install-missing-tools`、`install-agent-reach`、`token-counter`、`weread-book-export`、`pdf-to-md` 里盘点出的九处按用户判断是正确的，不在本次范围。
- 阶段 4 不加跑测前检查：约束落在写评测配置的时候。
- 阶段 4 不改存量配置：`evals/plain-language/cases/` 下九条 `pass_threshold: 0.7` 由用户自己改。
- 阶段 4 不改 `usage-notes.md` 第 88 行「不写时的默认值没试过」：那一处由 [skill-up-test-case-design-adaptation](../skill-up-test-case-design-adaptation/plan.md) 那个 effort 改。
- 阶段 5 不改存量配置：`evals/plain-language/eval.yaml`、`evals/requirements-doc/eval.yaml`、`evals/token-counter/` 下三份 `parallelism: 1` 保持原样，改不改由用户定。
- 阶段 5 不改技能文档：`文档模板.md:413` 那条「这一批能不能并发」是写测试方案时的指导，与规则文件这条不冲突。
- 阶段 6 不改 `C:\Study\skill-up` 源码：不按 `sessionID` 改上游的会话查找，那是跨引擎改动。
- 阶段 6 不改存量评测配置：是否给现有 8 份 `eval.yaml` 都加 `agent_home: temporary`，由用户定。
- 阶段 6 不写任何真实 key：凭据说明里只用占位符。
