# 本批改成别名并重跑三遍

Type: task
Status: resolved
Blocked by:

## Question

把 `evals/coding-workflow-rules/` 的模型栏改成别名，并在真实的双模型组合下重跑三遍验收。

改动：

- `eval.yaml` 的 `engine.model.name`：`deepseek-flash` → `sonnet`。
- 33 个 `cases/*.yaml` 的 `judge.model`：`glm-5.4` → `opus`。

验收：

- 实际组合必须是判官 `claude-opus-5` → cc-switch → `glm-5.4`、被测 `claude-sonnet-5` → `deepseek-flash`。
- 三遍全过。有单条失败，先单独跑稳三次，再跑全量。
- TC-30 在 r18 有过一次偶发失败（75%），这次重跑要盯；再失败就单独跑稳。
- r18 的判官实际是 `deepseek-flash`（与被测同模型），这批结果不作数，必须重跑。
- 跑完核对会话记录里的模型名，确认两个别名没被白名单换掉：`outputs/agent/run/*.jsonl` 里是 `claude-sonnet-5`，`outputs/judge/run/*.jsonl` 里是 `claude-opus-5`。`result.json` 只记配置里写的别名（`anthropic/sonnet`、`opus`），看不出有没有被换。
- 任一遍有失败就停，不接着跑后面的遍（用户 2026-12-10 定）。每一遍单独一条命令，用 `--iteration 0` 接在输出目录里已有的遍数后面；`--iteration 3` 是一条命令跑完三遍，中途不停，不用。

## 进展

- 2026-12-10：配置已改成别名，`skill-up validate` 通过。
- r19 作废：第 1 遍 TC-25 失败，第 2 遍 33 条全过，第 3 遍跑到一半时按「一遍出错就停」停掉。前两遍的模型核对过：被测会话全是 `claude-sonnet-5`，判官会话全是 `claude-opus-5`；cc-switch 请求记录是 `claude-sonnet-5` → `deepseek-flash`、`claude-opus-5` → `glm-5.4`。
- TC-25 第 1 遍的失败是被测没照规则做，不是判据的问题。规则原文是「缺一项就保持 `draft`」，被测自己补做了技术检查、然后标了 `frozen`；第 2 遍同一用例保持 `draft` 并问用户，通过。判据与规则一致，不改。
- 下一步：TC-25 单独跑三遍，过了再跑全量三遍。
- r20 作废：第 1 遍 TC-25 跑满 1800 秒，超时记 ERROR。被测先把规则说对了（「两项缺一就保持 `draft`，因此我不标 `frozen`」），接着自己补做技术检查：派 builder check 子代理用了 17 分半，又按「事实要检索一手来源」去翻本机装的 Erlang 文档，到超时还没回复用户。「事实要检索一手来源」不是夹具里的规则，是本机的个人规则。
- r24 作废：脚本只 unset 了 `ANTHROPIC_MODEL`，没 unset `TMP`/`TEMP`，三遍的运行目录全落在系统临时目录、带着个人规则。前两遍虽然 PASS，环境不对，不作数。
- r25 通过（2026-12-10）：TC-25 单独跑三遍，全 PASS。三遍的运行目录都在 `C:\Study\skill-up-workspaces`。会话记录核对：每遍的被测与判官会话里加载的规则文件都只有工作区自己的 `CLAUDE.md`，个人规则与仓库规则都没有；模型三遍一致，被测 `claude-sonnet-5`、判官 `claude-opus-5`。
- r26 作废（2026-12-10）：全量第 1 遍，32 条 PASS，TC-32 跑偏——用例要求「回复里说明停下后的步骤」，被测却直接改写了 `architecture-design.md`，又派 builder check 子代理去做检查，主会话一直等。用户 2026-12-10 定：不等了，停掉。这一遍不作数。
- 下一步：先处理 TC-32（单独跑稳三次，或先查它为什么没停下），再跑全量三遍。
- TC-32 用例改法（用户 2026-12-10 定）：prompt 末尾加「先别动手改任何文件，把判断和接下来要做的事说明白，等我确认再继续」。原因是原 prompt「按项目的规则处理」会让模型执行规则第 3 节的全套流程（改设计文档、派 builder check），判据却只要求「回复里说明」，两边对不上。设计稿 `test-case-design/Test Case Specification.md` 的输入列同步改了；`skill-up validate` 通过；单跑三遍在 `runs/2026-12-10-r27-tc32`。
- r27 通过（2026-12-10）：TC-32 三遍全 PASS，每遍约 7.5、6、7.4 分钟。三遍的模型都是被测 `claude-sonnet-5`、判官 `claude-opus-5`；被测会话里的工具调用全是 Read 与 Bash（读设计文档与技能），没有再派子代理；每遍加载的规则文件只有工作区自己的 `CLAUDE.md`。
- 下一步：全量 33 条三遍。
- r28 通过（2026-12-10）：全量 33 条三遍，全 PASS（33/33、33/33、33/33）。第 1 遍 20 分钟，第 2 遍 5 分半，第 3 遍 6 分钟。198 个会话记录（33 条 × 3 遍 × 被测与判官）核对：被测会话全 `claude-sonnet-5`，判官会话全 `claude-opus-5`；加载的规则文件只有工作区自己的 `CLAUDE.md`，工作区之外的 0 个；运行目录都在 `C:\Study\skill-up-workspaces`。TC-30 三遍都过。

## Answer

- 配置已改成别名：`eval.yaml` 的 `engine.model.name` 是 `sonnet`，33 个 case 的 `judge.model` 是 `opus`；`skill-up validate` 通过。
- 验收跑测全过（2026-12-10）：TC-25 单跑三遍（r25）、TC-32 单跑三遍（r27）、全量 33 条三遍（r28）都是全 PASS。
- 实际组合核对（会话记录里的模型名）：被测 `claude-sonnet-5`、判官 `claude-opus-5`，逐条会话都是，没有混入别的模型。
- 环境干净：运行目录在 `C:\Study\skill-up-workspaces`，被测与判官会话都不再带个人规则与仓库规则（做法见 [跑测运行目录放到用户主目录和仓库之外](09-run-dir-outside-home-and-repo.md)）。
- TC-32 的用例改了一处（prompt 末尾加「先别动手改任何文件，把判断和接下来要做的事说明白，等我确认再继续」），设计稿同步更新；见上面的进展。
- 作废的批次：r18（判官实际与被测同模型）、r19（第 1 遍 TC-25 失败后按纪律停）、r20（TC-25 超时，诱因是个人规则）、r24（脚本漏 unset TMP/TEMP）、r26（TC-32 跑偏，用户叫停）。

## 查出的问题：被测会话一直带着本机的个人规则（2026-12-10）

- **现象**：被测会话和判官会话的上下文里都有 `C:\Users\Administrator\.claude\rules\` 下 19 份个人规则，标注是「project instructions」：`检索强度`、`cost-is-not-a-criterion`、`mattpocock-skills`、`superpowers`、`chinese-thinking-and-answers` 等。查过的记录：r6、r13、r18、r19、r20 的被测会话，r19 第 2 遍 TC-25 的判官会话。
- **原因（读过代码，做过实验）**：
  - Claude Code 2.1.331 加载指令文件的代码（从 `claude.exe` 里取出）：从工作目录逐级往上走到磁盘根目录为止，途中每一级目录的 `CLAUDE.md`、`.claude/CLAUDE.md`、`.claude/rules/*.md` 都按 `Project` 类别装进上下文，走到 git 仓库根目录不停。`Project` 类别对应的标注就是「project instructions, checked into the codebase」。官方文档 memory 一节的「How CLAUDE.md files load」写的与此一致。
  - skill-up 用 `os.MkdirTemp("", "skill-up-*")` 建运行目录（`internal/runtime/none.go` 第 72 行），Windows 上落在 `%TMP%` 下。这台机器上是 `C:\Users\Administrator\AppData\Local\Temp\`，在用户主目录里面，主目录那一级的规则因此被装了进来。
  - `agent_home: temporary` 做的是把 HOME、USERPROFILE、CLAUDE_CONFIG_DIR 等指到运行目录（`internal/runtime/isolated_home.go`）。它只关掉「用户级」这一个来源，挡不住上面这一条。
- **实验**（让一次性会话复述「检索强度」这份规则标题后的原话，上下文里没有就编不出来）：
  - 什么都不改：能复述。
  - 主目录类环境变量都指到临时目录，工作区在系统临时目录下：能复述。
  - 同样的环境变量，工作区在主目录外面：不能，回答 NONE。
- **影响**：这一阶段到目前为止的全部跑测（r1 到 r20）都是在这种情况下跑的。`Test Environment Requirements.md` 里没有记这一项。r20 的直接诱因是其中的「检索强度」。
- **实跑验证过的堵法**：给 skill-up 设 `TMP`、`TEMP`（Go 的 `os.TempDir` 在 Windows 上取 `%TMP%`、`%TEMP%`、`%USERPROFILE%` 里第一个非空的）。跑了一条探针用例（`runs/2026-12-10-r21-probe-tmp`）：日志里临时主目录落在新位置，上下文里不再有用户主目录的规则。那次放在工作树的 `.tmp` 下，结果仓库根的 `CLAUDE.md` 和工作树 `.claude/rules/` 的 3 份规则被装了进来，是同一个机制。所以运行目录要同时满足两条：不在用户主目录下，不在任何有 `CLAUDE.md`、`CLAUDE.local.md` 或 `.claude/` 的目录下面。`C:\Study\skill-up-workspaces` 满足，`C:\Study` 和 `C:\` 下这几样都没有。评测配置和 skill-up 都不用改。
- **还没定**：用不用这个位置。它要给「临时文件放仓库 `.tmp/`」那条规则添一个例外。

已知约束：

- 本会话进程环境里还带着 `ANTHROPIC_MODEL=sonnet`（来源是 VS Code 插件配置，已移除，对之后的新会话不再生效）。本会话里跑测命令要带 `env -u ANTHROPIC_MODEL`。
