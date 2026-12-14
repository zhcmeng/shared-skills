# 阶段 5 设计：知识落点、运行时事实与写前必读

依赖：`architecture-design.md`（frozen，本层不适用）、`high-level-design.md`（frozen，本层不适用）、`requirements.md`（ready，「补『仅用户调用的技能』的测评设计知识」一节与验收口径第 7–11 条）、`nonfunctional-requirements.md`（ready，不涉及非功能约束）、`stages/stage-probe-3.md`（六条实测事实，2026-12-14，skill-up 0.17.0-14-gbe783e8，Claude Code 2.1.331）、`issues/07-run-dir-routing.md`（跑测目录与指向的原定案；本设计的改动四取代其中的指向部分）、`issues/09-harness-adaptation-dir.md`（Claude Code 适配抽成独立目录与按需加载的定案）。

## 意图

仅用户调用的技能（frontmatter 带 `disable-model-invocation: true`）在测评里有一条机制事实：模型看不到它，靠触发词唤不起；第一轮输入以 `/技能名` 开头才会载入。技能里以前没有这条，设计人员只能查外部资料或在产出里标「待确认」。

这次把探针实测的事实补进 `runtime-behavior.md` 一处。设计知识按归属分三处放：Claude Code 的平台适配（斜杠调用、参数、`disable-model-invocation: true` 的效果，以及由它定出的「输入」栏、环境项写法）放进独立的 `references/harness/claude-code/说明.md`，一个 harness 一个目录、一个说明文件，以后别的 harness 用同构目录；用到时才读靠 `references/文档模板.md` 第四、七节各一句条件指向（六份第 4、5 步「读哪份文件」一栏本来就列着这两节），`文档模板.md` 本身不写 Claude Code 适配内容。skill-up 的落成做法（技能装在哪、落到配置哪一处、探针怎么跑、跑测命令带什么）只写进 `references/评测方案/skill-up/方案说明.md` 第六节，随第七份读，并指到 harness 适配文件。test-case-design 不复制运行时事实。

同一批修 issue 07 指出的断点：通往 `方案说明.md` 第四节的路线不在任何必读路径上。

## 目标与不做的事

**目标**

1. `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`（源仓库那份）：更正启动命令、补提示词交付与钩子实测细节、补 `hooks/hooks.json` 不加载；新开 `## User invocation` 一节写斜杠调用、参数、`disable-model-invocation: true` 与会话记录标记。
2. 新建 `references/harness/claude-code/说明.md`，写 Claude Code 机制的设计知识：第一节「输入」栏写测试项是仅用户调用的 Claude Code 技能时第一轮输入的写法（`/技能名` 开头、命令名必须在开头、参数规则）；第二节「测试环境需求」写这类技能的环境项怎么写（装在哪、怎么触发、哪些是已确认的事实、哪些留到落成时核实）。只写 Claude Code 的机制与测试项自身的运行条件，不写 skill-up 的方案名、配置文件、落点与落成做法；环境项里保留「哪些留到落成时用探针核实」这句通用提示，不写探针怎么跑；不改六份的栏目与用词规矩。
3. `references/文档模板.md` 第四、七节各加一句条件指向：测试项是某个运行平台（harness）里的技能时，先读 `harness/<harness名>/说明.md`；不写 Claude Code 适配内容，也不写 skill-up 的落成做法。
4. `references/评测方案/skill-up/方案说明.md` 第六节只留 skill-up 的落成侧：skill-up 把技能装进被测会话工作区的 `.claude/skills/<技能名>/` 下、技能目录里的 `evals/` 子树跳过；落到配置的哪一处（`eval.yaml` 的 `skills`）；探针怎么跑（读会话记录）；判据可以落在哪里；写「说明」块的跑测命令见第四节。原第六节第一、二块的 Claude Code 通用知识移到 `references/harness/claude-code/说明.md`（改动二），不在方案说明里重复；第六节开头指到 harness 适配文件；第一节的事实表第 7 行保留。事实指到 `runtime-behavior.md` 的具体节。
5. `references/实施方案规格说明.md` 把「写之前整份读完 `references/评测方案/skill-up/方案说明.md`」定为写前必读动作：入口一第一句「写之前读……」的列表加上方案说明全文（不按节挑读）；原来列节号的路线句改成写对应部分时照哪一节。只指路，不写知识。`SKILL.md` 不改。
6. `README.md` 的「文件结构」树补 `references/harness/claude-code/说明.md` 一行（README 是给人看的，技能运行不读，只保持结构树准确）。
7. 产出格式与用词规矩不变；六份产出里仍不出现禁用词表里的词，也不写 skill-up 的落成做法。
8. 验收口径第 7–11 条能跑通。

**不做的事**

- 不改 `SKILL.md`：不在它里面新增方案说明或 harness 适配的章节指向（在 `SKILL.md` 里新增特定指向太突兀）。
- 不改 `references/流程.md` 与 `references/文档示例.md`：按需指向写在六份第 4、5 步本来就必读的 `文档模板.md` 第四、七节，范本不动。
- 不在 `文档模板.md` 第一至九节写 Claude Code 的机制内容（`disable-model-invocation`、斜杠调用、`.claude/skills/` 等）或 skill-up 的落成做法，只留条件指向 `harness/<harness名>/说明.md` 的句子。
- 不在 `references/harness/` 下建除 `claude-code/说明.md` 以外的 harness 目录或占位文件。
- 不动已安装副本 `~/.claude/skills/skill-upper/`（issue 04：补源仓库那份）。
- 不动 `evals/coding-workflow-rules/` 下的任何文件；需要跟着改的只列进报告。
- 不动 `plugin/skills/coding-workflow/`。
- 不补另外两个同类缺口（判官材料里有没有工具调用；「Claude Code 自身的行为」没有出处），只列进报告。
- 不改六份产出文档的栏目、格式与用词规矩；不改 `check_docs.py`、`check_landing.py`。
- 不把运行时事实复制第二份到 test-case-design。
- 不新增探针实测：六条事实之外没有新的要测。

## 方案取舍

- **采用：设计知识按归属分三处放。** Claude Code 的平台适配（仅用户调用技能的斜杠触发、参数、`disable-model-invocation: true` 的效果，以及它定出的「输入」栏写法与环境项写法）放进独立的 `references/harness/claude-code/说明.md`，一个 harness 一个目录、一个说明文件，后续 harness 用同构目录；skill-up 的落成做法（装进工作区 `.claude/skills/<技能名>/`、`evals/` 子树跳过、`eval.yaml` 的 `skills`、探针读会话记录、TMP/TEMP）只写进 `references/评测方案/skill-up/方案说明.md` 第六节，随第七份读；运行时事实指到 `runtime-behavior.md` 的具体节。
- **采用：Claude Code 适配靠 `文档模板.md` 第四、七节的条件指向用的时候才读。** 两节本来就是六份第 4、5 步必读的文件，各加一句「测试项是某个 harness 里的技能时，先读 `harness/<harness名>/说明.md`」；写别的测试项时不会读这个目录；`方案说明.md` 第六节也指到新文件；`SKILL.md` 不动。
- **采用：按需加载。** 它解决的是通用模板不被各 harness 的机制内容占满，同时六份阶段遇到某个 harness 的测试项时仍能读到对应的适配写法。代价是多一次条件判断与文件读取，`文档模板.md` 与 `方案说明.md` 各有一条指向随 harness 目录维护。替代做法是直接写进 `文档模板.md` 第四、七节（不采用，见下），或在 `SKILL.md` 加指向（不采用，见下）。什么时候该移除：只剩一种 harness 且不再扩展，或适配内容对所有测试项都成立时，撤掉条件指向，把内容并回通用文档。
- **不采用：把 Claude Code 的机制知识直接写进 `文档模板.md` 第四、七节。** 后续还要支持其他 harness，通用模板会把各 harness 的机制内容混在一起；用户要求抽成独立目录、用到时才读。
- **不采用：把 Claude Code 的机制知识放在 `方案说明.md` 第六节。** 它挂在 `references/评测方案/skill-up/` 下，只在写第七份的路线里被读到；写六份第 4、5 步读不到，「输入」栏与环境项写不了这条知识（原第六节第一、二块就落在这里，本轮移走）。
- **不采用：把 skill-up 的落成做法写进 `文档模板.md` 或 harness 适配目录。** 技能装进工作区 `.claude/skills/`、`evals/` 子树跳过、`eval.yaml` 的 `skills`、探针读会话记录、TMP/TEMP 只属于第七份的落成与跑测，六份通用稿不认；用户已定「针对 skill-up 的只能进入第 7 份」。
- **采用：其他技能文件只留路线句。** `实施方案规格说明.md` 的入口一写「写之前读什么、写对应部分时照方案说明哪一节」，不写方案知识——issue 07 核清的断点是路线不通，不是内容缺位。
- **采用：在 `实施方案规格说明.md` 里把「写之前整份读完 `方案说明.md`」定为写前必读动作。** 方案说明只有七节，整份读完没有取舍，也不按节挑读；入口二「照入口一读的那几份核对」自动覆盖；不用维护节号清单，方案说明以后增删节也不会漏。
- **不采用：在 `SKILL.md` 第 65 行补一句指向方案说明的第二、四、六节。** 在 `SKILL.md` 里新增特定章节的指向太突兀；写前必读的可靠性靠写第七份的必读文档里的写前动作保证。
- **不采用：在 `实施方案规格说明.md` 里单列「写前必读」小节与逐条自检清单。** 节号清单要随方案说明增删维护，而且列了节号，读者仍可能只挑列出的几节读。
- **采用：`runtime-behavior.md` 新开 `## User invocation` 一节**，放在 `Skill installation` 之后、`Windows` 之前。斜杠调用的话题成组、有独立节名，方案说明能指到具体节；启动命令与钩子的更正补在 `How a run starts`，`hooks/hooks.json` 不加载补在 `Skill installation`。
- **不采用：斜杠调用补进 `Skill installation`。** 那节讲安装，补进去主题变宽，指「具体那一节」也不好指。
- **采用：`方案说明.md` 第六节收窄为 skill-up 落成侧。** 第一节事实表第 7 行与开头的事实指路保留；第一、二块（环境项与「输入」栏写法）移进 `references/harness/claude-code/说明.md` 后从第六节删除，第六节开头指到新文件；同一段设计知识不在两处并存。

## 改动一：`C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`

文件是英文，新增文字照现有风格：条目开头加粗结论，括号里标实测日期与版本。本批实测日期 2026-12-14，skill-up v0.17.0-14-gbe783e8，Claude Code 2.1.331。

### 1. `How a run starts`：启动命令与提示词交付

第 17 行的命令行改为实测到的：

```
claude --settings '{"disableAllHooks":true}' --session-id <id> -p --permission-mode=bypassPermissions --model sonnet
```

- 命令行里多出 `--model sonnet`：2026-12-14 在 skill-up v0.17.0-14-gbe783e8 实测到（measured 2026-12-14, skill-up v0.17.0-14-gbe783e8）；本文原先记的命令行里没有这个参数。
- 提示词交付补一条：命令行上没有提示词；skill-up 把它写进 `<workspace>/.skill-up/prompts/prompt.txt`，日志有一行 `prompt delivery mode=file bytes=<n> threshold=0`；会话记录第一条用户消息的内容与该文件一致（measured 2026-12-14, skill-up v0.17.0-14-gbe783e8）。

### 2. `How a run starts`：钩子实测细节

在「Hooks never fire」条下补三小条，原句保留：

- 项目 `.claude/settings.json` 的 `SessionStart` 钩子：skill-up 起的会话里不生效；同一份工作区不加 `--settings` 直接起会话时生效（measured 2026-12-14, skill-up v0.17.0-14-gbe783e8）。
- 技能 frontmatter 的 `PostToolUse` 钩子：skill-up 起的会话里不生效；同一份工作区直接起会话时生效（measured 2026-12-14, skill-up v0.17.0-14-gbe783e8）。
- 技能 frontmatter 的 `SessionStart` 钩子：两种起法都不生效——技能钩子在技能被调用之后才注册（official docs）。

### 3. `Skill installation`：`hooks/hooks.json` 不加载

补一条：

- A skill directory's `hooks/hooks.json` is the plugin layout and is not loaded for a project skill; a skill's hooks belong in the `SKILL.md` frontmatter (measured 2026-12-14, skill-up v0.17.0-14-gbe783e8).

### 4. 新节 `## User invocation`

放在 `Skill installation` 之后、`Windows` 之前。内容照下面几组：

- **A leading `/name` in the prompt invokes the skill under `-p`.** The slash command must be at the start of the prompt; `/name` in the middle of a sentence is plain text and invokes nothing (measured 2026-12-14, skill-up v0.17.0-14-gbe783e8). Leading whitespace still invokes when the session is started directly; skill-up strips leading whitespace before delivery, so `prompt.txt` never starts with it (d2/d3 in the 2026-12-14 probe, skill-up v0.17.0-14-gbe783e8).
- **`disable-model-invocation: true` blocks only model-initiated invocation.** The skill does not appear in the model's skill list; a `Skill` tool call is rejected with (the probe skill's name `probe-user-only` and `/probe-user-only` are replaced by `<name>` and `/<name>`, all other wording and punctuation verbatim):

  > Skill <name> cannot be used with Skill tool due to disable-model-invocation. Ask the user to run /<name> themselves — it cannot be invoked via the Skill tool. Do not replicate this skill's workflow by other means — it is reserved for explicit user invocation.

  A control skill without the flag was invoked by the model on the same trigger wording (measured 2026-12-14, skill-up v0.17.0-14-gbe783e8).
- **Arguments.** Text on the same line after the command name is the argument. Text on following lines after the command name is also the argument; the newline right after the command name is not kept. Newlines inside the argument are kept. With no argument, there is no `<command-args>` block and no `ARGUMENTS:` line (measured 2026-12-14, skill-up v0.17.0-14-gbe783e8).
- **Session record markers.** A user slash invocation appears as two consecutive `type: user` records. The first is not a meta message; its content is:

  ```
  <command-message><name></command-message>
  <command-name>/<name></command-name>
  <command-args>...</command-args>
  ```

  The second has `isMeta: true` and carries the skill body: it starts with `Base directory for this skill: <workspace>\.claude\skills\<name>` and ends with `ARGUMENTS: ...` (no `ARGUMENTS:` line when there is no argument). The skill body is injected as a user message. A model-initiated invocation differs: an assistant `Skill` tool call (`Skill {"args": ..., "skill": ...}`), a tool result `Launching skill: <name>`, then the same `isMeta: true` skill body record (measured 2026-12-14, skill-up v0.17.0-14-gbe783e8).

### 5. `Skill installation` 现有条目的核对

现有「invoked by bare name」「`evals/` subtree is always skipped」「Installed is not the same as invoked」三条与实测一致，不改。`disable-model-invocation: true` 下模型看不到技能，是「Installed is not the same as invoked」的更强情形，写在 `User invocation` 节里。

## 改动二：新建 `references/harness/claude-code/说明.md`，并给 `references/文档模板.md` 第四、七节加指向

### 1. 新文件 `references/harness/claude-code/说明.md`

新建目录与文件，正文写中文：

```markdown
# Claude Code 适配说明

测试项是 Claude Code 里的技能时，写「输入」栏与测试环境需求照这份写。

## 一、测试用例规格说明的「输入」栏怎么写

**测试项是 Claude Code 里的技能，且 `SKILL.md` 的 frontmatter 带 `disable-model-invocation: true` 时，第一轮输入以 `/技能名` 开头。** 这个技能模型看不到，靠触发词唤不起，只在用户消息以 `/技能名` 开头时由用户斜杠调用载入；命令名必须在消息开头，写在句子里不触发；参数可带可不带，带的话接在命令名之后，同一行或换行都可以，参数内部的换行保留。第一轮输入不这样写，技能载入不了。

## 二、测试环境需求的环境项怎么写

**测试项是 Claude Code 里的技能，且 `SKILL.md` 的 frontmatter 带 `disable-model-invocation: true` 时，环境项要写清被测技能怎么进到被测会话里。** 装在哪：被测技能在被测会话的项目技能目录 `.claude/skills/<技能名>/` 下就位，调用名是裸名 `/技能名`，没有插件前缀。怎么触发：这个技能模型看不到，靠触发词唤不起，只在用户消息以 `/技能名` 开头时由用户斜杠调用载入，第一轮输入按本文件第一节写。哪些是已确认的事实、哪些留到落成时用探针核实：斜杠调用触发、参数规则、`disable-model-invocation: true` 只挡模型自主调用、装进去不等于被唤起，这几条是已确认的事实，照它们写，不照印象写；技能是不是真的被唤起留到落成时用探针核实，核实前不把没读到技能的会话当成评测结果。
```

只写 Claude Code 的机制与测试项自身的运行条件；不写 skill-up 的方案名、配置文件、落点与落成做法；环境项里保留「哪些留到落成时用探针核实」这句通用提示，不写探针怎么跑；不改六份的栏目与用词规矩。

### 2. `references/文档模板.md` 第四、七节（加指向句）

改动前先读这两节原文，行号以实施时为准。

- 第四节「测试用例规格说明」的「输入」条：在「……要限定被测这一轮只做什么、不做什么，就写进这句话里。」后面加一段：

  > **测试项是某个运行平台（harness）里的技能时，先读 `harness/<harness名>/说明.md`（当前有 `harness/claude-code/说明.md`），照它写第一轮输入。**

- 第七节「测试环境需求」：在第 0 步测试运行环境那一段之后、「有意不收这两栏」之前加一段：

  > **测试项是某个运行平台（harness）里的技能时，先读 `harness/<harness名>/说明.md`（当前有 `harness/claude-code/说明.md`），照它写环境项。**

第一至九节里不出现 Claude Code 的机制内容（`disable-model-invocation`、斜杠调用、`.claude/skills/` 等）、skill-up 的方案名、配置文件、落点、探针与落成做法；只有这两句条件指向。

### 3. `README.md` 文件结构树

在 `README.md` 的 `references/` 树里、`技术/` 之前补 harness 目录：

```text
│   ├── harness/                Claude Code 等运行平台（harness）的适配
│   │   └── claude-code/        Claude Code 一个平台一个目录
│   │       └── 说明.md         测试用例规格说明「输入」栏与测试环境需求环境项的写法
```

README 是给人看的文件结构说明，技能运行不读；只保持结构树准确。

## 改动三：`references/评测方案/skill-up/方案说明.md` 第六节（已随 `7e8bec4` 入库，本轮修订）

第六节已随 `7e8bec4` 入库；盘上文本与先前设计稿有两处小措辞差异（「见本节第三块『探针怎么跑』」与「见本文件第四节」），以盘上文本为准。本轮按归属拆分：第一、二块（环境项怎么写、「输入」栏怎么写）是 Claude Code 通用知识，移到 `references/harness/claude-code/说明.md`（改动二）并从第六节删除；第六节只留 skill-up 落成侧，开头指到新文件。第一节事实表第 7 行（仅用户调用的技能）与开头指到 `/skill-upper` 的两节不变。

第六节改成：

```markdown
## 六、仅用户调用的技能（落成侧）

机制事实见 `/skill-upper` 的 `references/runtime-behavior.md` 的 `## User invocation` 与 `## Skill installation` 两节；Claude Code 的机制与「输入」栏、环境项怎么写，见 `references/harness/claude-code/说明.md`。这一节写 skill-up 落成侧的设计知识。

- **装在哪**：skill-up 把技能装进被测会话工作区的 `.claude/skills/<技能名>/` 下；技能目录里的 `evals/` 子树跳过。
- **落到配置的哪一处**：技能写进 `eval.yaml` 的 `skills` 列表（`skills` 只在 eval 级，写进 case 会报错；一批里只有部分用例装技能时拆成两份配置）。
- **探针怎么跑**：落成后先跑一条只有输入的用例，读 `outputs/agent/run/<id>.jsonl`，看有没有 `<command-name>/<技能名>` 与带 `isMeta` 的技能正文；没有就是技能没被唤起，先改输入再谈判据。技能是不是真的被唤起留到这一步核实，确认前不把没读到技能的会话当成评测结果。
- **判据可以落在会话记录里的斜杠调用标记上**（技能被唤起这件事）；「装进去不等于被唤起」仍成立，模型自主行为要用别的判据。
- **写第七份「说明」块的跑测命令**：带 `TMP`、`TEMP`，见本文件第四节。
```

原第六节写的「调用名是裸名 `/技能名`，没有插件前缀」归到改动二的新文件第二节（Claude Code 的项目技能按裸名调用），第六节不再重述。

## 改动四：`references/实施方案规格说明.md`

入口一（第 13 行）改两处：

1. 第一句「写之前读 `references/文档模板.md` 第十节（契约）与 `references/文档示例.md` 第七节（填写示例）；」改为：

   > 写之前读 `references/文档模板.md` 第十节（契约）、`references/文档示例.md` 第七节（填写示例）与 `references/评测方案/skill-up/方案说明.md` 全文（不按节挑读）；

2. 末句「核完再读 `references/评测方案/skill-up/方案说明.md` 的第二、四、六、七节与 `/skill-upper` 的 `references/runtime-behavior.md`（工作区怎么起这类实况；斜杠调用见 `## User invocation` 节），把落点与折扣写准。**写第七份「说明」块的跑测命令之前必读方案说明第四节**（运行目录放到用户主目录和仓库之外）；测试项是仅用户调用的技能时读第六节。设计「输入」栏与夹具之前读第七节（别让被测和判官做无关的事）。」改为：

   > 核完再读 `/skill-upper` 的 `references/runtime-behavior.md`（工作区怎么起这类实况；斜杠调用见 `## User invocation` 节），把落点与折扣写准。方案说明第四节写跑测命令怎么带 `TMP`、`TEMP`（运行目录放到用户主目录和仓库之外），第六节写仅用户调用的技能在 skill-up 落成侧的装法、落点与探针，第七节写别让被测和判官做无关的事——写「说明」块、设计「输入」栏与夹具时照这几节。

入口二（第 15 行）「照入口一读的那几份核对」已覆盖「写之前读……方案说明全文」这一步，不改。

## 不改 `SKILL.md`

原设计改 `SKILL.md` 第 65 行补一句指向方案说明的章节，用户不认同并已回退：在 `SKILL.md` 里新增特定章节的指向太突兀。`SKILL.md` 第 65 行保持原句「**用户点名要第七份时，读 `references/实施方案规格说明.md`。**」。

## 验证

1. **路由走查**（验收 7、11）：
   - 六份阶段写「输入」栏（第 4 步）：`SKILL.md` 主流程表第 4 步「读哪份文件」→ `references/文档模板.md` 第四、八节 → 第四节「输入」条的条件指向 → `references/harness/claude-code/说明.md` 第一节（第一轮输入以 `/技能名` 开头、命令名必须在开头、参数规则）。
   - 六份阶段写测试环境需求（第 5 步）：`SKILL.md` 主流程表第 5 步「读哪份文件」→ `references/文档模板.md` 第五、六、七节 → 第七节的条件指向 → `references/harness/claude-code/说明.md` 第二节（装在哪、怎么触发、已确认事实与留到落成时核实）。
   - 第七份阶段落成侧（装在哪、落点与探针）：`SKILL.md` 第 65 行 → `references/实施方案规格说明.md` 入口一「写之前读…… `方案说明.md` 全文」→ `方案说明.md` 第六节 → 事实出处 `runtime-behavior.md` 的 `## User invocation` 与 `## Skill installation`；Claude Code 的机制与「输入」栏、环境项写法按第六节指向 `references/harness/claude-code/说明.md`。
   - TMP/TEMP：`SKILL.md` 第 65 行 → `references/实施方案规格说明.md` 入口一「写之前读…… `方案说明.md` 全文」→ `方案说明.md` 第四节。
   - 归属核对：`文档模板.md` 第一至九节没有 skill-up 的方案名、配置文件、落点、探针与落成做法（不出现 `skill-up`、`/skill-upper`、`eval.yaml`、`case.yaml`、`outputs/agent`、`.skill-up`、`TMP`、`TEMP`），也没有 Claude Code 的机制内容（`disable-model-invocation`、斜杠调用、`.claude/skills/` 等），只有两句指向 `harness/<harness名>/说明.md` 的条件句；`方案说明.md` 第六节只写 skill-up 落成侧，不再重复「输入」栏与环境项的通用写法；`references/harness/claude-code/说明.md` 只写 Claude Code 适配与「留到落成时用探针核实」这句通用提示，不写探针怎么跑与 skill-up 落成做法（不出现 `eval.yaml`、`case.yaml`、`outputs/agent`、`.skill-up`、`TMP`、`TEMP`）；`README.md` 的文件结构树列出 `references/harness/claude-code/说明.md`。
2. **事实只有一处**（验收 8）：机制名词与指向句可以出现在 `文档模板.md` 第四、七节、`references/harness/claude-code/说明.md` 与 `方案说明.md`（`disable-model-invocation: true`、`/技能名`、`.claude/skills/<技能名>/`、`<command-name>`、`isMeta`、`skills` 这些是设计知识的指代）；事实的描述与证据只在 `runtime-behavior.md`——在 `plugin/skills/test-case-design/` 里 grep 报错原文片段（`cannot be used with Skill tool`）、实测日期（`2026-12-14`）、`prompt delivery mode`、`<command-message>`、`ARGUMENTS:`，命中为零。
3. **检查器**（验收 9）：
   - 主验收目录：`python -I plugin/skills/test-case-design/scripts/check_docs.py evals/coding-workflow-rules/test-case-design`，以实施时当场跑为准，如实记录外部错误（`Decision Basis.md` 含禁用词 `skill-up`，另一个会话写在产出里的，与本次改动无关）。
   - 干净副本：把 `evals/coding-workflow-rules/` 整个目录复制到 `.tmp/stage5-verify/`，在副本的 `test-case-design/Decision Basis.md` 里去掉含 `skill-up` 的那一行，再跑 `python -I plugin/skills/test-case-design/scripts/check_docs.py .tmp/stage5-verify/test-case-design`，确认 0 错。
   - `check_landing.py` 的成品路径按当前目录算，要在评测根下跑：原目录 `cd evals/coding-workflow-rules && python -I <仓库根绝对路径>/plugin/skills/test-case-design/scripts/check_landing.py test-case-design` 确认 0 错；副本 `cd .tmp/stage5-verify && python -I <仓库根绝对路径>/plugin/skills/test-case-design/scripts/check_landing.py test-case-design` 确认 0 错。在仓库根下跑会报 4 处成品路径读不到，不是检查器的问题。
   - `bash checks/verify.sh`（全量，需求验收 9 原文）通过；若别的会话的改动引出无关失败，如实记进报告并与本次改动区分。
4. **跑测命令**（验收 11）：按改动四的路线能读到第四节；照第四节写的跑测命令带 `TMP`、`TEMP`，指向用户主目录与仓库之外的干净目录。
5. **技能自己的测试仍通过**：`python -I -X utf8 tests/test-case-design/test_check_docs.py` 与 `python -I -X utf8 tests/test-case-design/test_example.py` 通过（本次不改代码，防回归；`test_example.py` 会扫技能自己的文字里的禁用词、具体环境名与模板契约）。

## 验收口径的承接

- 第 7、11 条由验证第 1、4 条承接；第 8 条由验证第 2 条承接；第 9 条由验证第 3、5 条承接；第 10 条由最终报告承接，「不改、只写进报告」两节已列。
- 第 15 条（版本号）：版本号已在 `9f2dfd1` 抬到 `1.45.1`，本次交付前两处一起再抬到最后一位 `1.45.2`；两处一致。

## 详细层判据逐条

| 判据 | 回答 |
|:---|:---|
| 1 设计范围 | `references/harness/claude-code/说明.md`（新建）、`文档模板.md`（第四、七节各一句条件指向）、`方案说明.md`（第六节）、`实施方案规格说明.md`（入口一）、`README.md`（文件结构树一行）五份技能文档与 `/skill-up` 的 `runtime-behavior.md`（`SKILL.md` 不改），对应需求二四处知识。两份全局设计本层不适用。 |
| 2 上层约束的承接 | 两份全局设计文档的结论是本层不适用，没有与本模块有关的边界、依赖方向或数据流约束。本设计不改模块边界。 |
| 3 公开接口清单 | 不涉及代码接口。技能的对外接口是 `SKILL.md` 的主流程路由与产出文档格式：路由结构不改，`SKILL.md` 也不改；六份第 4、5 步读的 `文档模板.md` 第四、七节加条件指向 `references/harness/claude-code/说明.md`，Claude Code 机制知识住在新目录；写前必读放在 `实施方案规格说明.md` 入口一；产出格式不改。 |
| 4 输入输出契约 | 本设计不涉及代码接口，产出文档的栏目、格式与用词规矩不变；新增的是 `references/harness/claude-code/说明.md` 的 Claude Code 适配知识、`文档模板.md` 第四、七节的条件指向、`方案说明.md` 第六节的 skill-up 落成侧知识（原第六节已随 `7e8bec4` 入库，本轮按归属拆分并指到新文件）、`实施方案规格说明.md` 入口一的两处修改、`README.md` 文件结构树一行与 `runtime-behavior.md` 的说明文字。 |
| 5 错误表达 | 不涉及：没有代码，新增的是文档。 |
| 6 并发安全 | 不涉及：没有可共享的可变状态。 |
| 7 接口宽度 | 不适用：没有代码。 |
| 8 数据结构 | 不涉及：本设计只改技能文档与 `runtime-behavior.md` 的说明文字，不新增代码、接口签名里的结构、承载状态的结构，也没有编码解码或存盘的结构。 |
| 9 状态与转换 | 无。 |
| 10 算法与判断顺序 | 不适用：没有处理入口。 |
| 11 错误处理 | 不适用：没有代码。 |
| 12 模块内部抽象 | 不适用：没有代码内部抽象。 |
| 13 非功能约束的详细层应对 | `nonfunctional-requirements.md` 写明本需求不涉及非功能约束，本层没有要满足的条目。 |
| 14 只写意图，模式写代价 | 方案取舍里对「按需加载」一处写清了它解决的问题、代价、替代做法与移除时机；其余地方按意图写「用到时才读」，没有别的模式名或设计手法名。 |
| 15 层级分界 | 不改模块边界与依赖方向；不补需求；不写语言规则；不写代码与测试。 |

## 不改、只写进报告的发现

1. **`evals/coding-workflow-rules/` 下需要跟着改的**（只列不改；实施后再扫一遍核对）：
   - `test-case-design/Implementation Specification.md` 第 102 行：「钩子一律不生效……本机版本待确认」——探针已实测，可改为已实测（2026-12-14，v0.17.0-14-gbe783e8）。
   - 同文件第 103 行：「无头模式下以 `/技能名` 开头的提示词触发技能，命令名之后同一行的文字是参数……本机版本待确认，落成时用探针核」——已实测；换行参数也成立，可一并改。
   - 同文件第 61 行「被测技能怎么载入」段：与实测一致；核实法写的是「确认被测会话的回复体现了技能内容」，可补上更直接的做法——看会话记录里有没有 `<command-name>/<coding-workflow>` 与带 `isMeta` 的技能正文。
   - 同文件第 44、87 行「判官材料里有没有工具调用，待确认」与第 75 行：属于另一个缺口（issue 05 第 1 条），这次不改，列在报告里。
   - `test-case-design/Test Environment Requirements.md` 的 ENV-12 写了 `disableAllHooks`、评测工作区里的技能安装与探针用例——按本轮归属（skill-up 落成侧只进第七份）这些属落成侧内容；产出不按新规矩回改，只列报告。
2. **另外两个同类缺口**（issue 05）：判官材料里有没有工具调用；「Claude Code 自身的行为」这类事实没有出处。这次不改。
3. 运行时事实只在 `runtime-behavior.md` 一处；设计知识按归属分三处：Claude Code 适配在 `references/harness/claude-code/说明.md`，`文档模板.md` 第四、七节只留条件指向；skill-up 落成侧在 `方案说明.md` 第六节（无关工作量在 `方案说明.md` 第七节）。

## 留给实施者的

- `runtime-behavior.md` 是英文文件，新增文字用英文，报错原文照探针记录、只把实测技能名替换为 `<name>` 占位，其余字句与标点一字不差；其余五份（`references/harness/claude-code/说明.md`、`文档模板.md`、`方案说明.md`、`实施方案规格说明.md`、`README.md`）是中文；新建 `references/harness/claude-code/说明.md` 时一并建目录，这次只建 `claude-code` 一个 harness 目录。
- 行号以实施时的文件为准；改前先读那一段。
- `runtime-behavior.md` 在另一个仓库 `C:\Study\skill-up`（分支 main），只改源仓库那份，不改已安装副本 `~/.claude/skills/skill-upper/`；提交与否由用户决定，提交信息不加署名。
- `evals/` 下的文件一个都不动。
- 主验收目录有外部错误（`Decision Basis.md` 含 `skill-up`），验证时在 `.tmp/` 的干净副本上确认 0 错，别改原目录。
- `文档模板.md` 第一至九节不写 skill-up 的方案名、配置文件、落点、探针与落成做法，也不写 Claude Code 的机制内容，只留指向 `harness/<harness名>/说明.md` 的两句条件句；`references/harness/claude-code/说明.md` 只写 Claude Code 适配，不写 skill-up 落成做法；`方案说明.md` 第六节不重复写「输入」栏与环境项的通用写法，只指到新文件。
