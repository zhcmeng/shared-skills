# 阶段 5 设计：知识落点、运行时事实与三处指向

依赖：`architecture-design.md`（frozen，本层不适用）、`high-level-design.md`（frozen，本层不适用）、`requirements.md`（ready，「补『仅用户调用的技能』的测评设计知识」一节与验收口径第 7–11 条）、`nonfunctional-requirements.md`（ready，不涉及非功能约束）、`stages/stage-probe-3.md`（六条实测事实，2026-12-14，skill-up 0.17.0-14-gbe783e8，Claude Code 2.1.331）、`issues/07-run-dir-routing.md`（三处指向已定）。

## 意图

仅用户调用的技能（frontmatter 带 `disable-model-invocation: true`）在测评里有一条机制事实：模型看不到它，靠触发词唤不起；第一轮输入以 `/技能名` 开头才会载入。技能里以前没有这条，设计人员只能查外部资料或在产出里标「待确认」。

这次把探针实测的事实补进 `runtime-behavior.md` 一处；跟具体评测方案相关的设计知识全部写进 `references/评测方案/skill-up/方案说明.md`，其他技能文件只留指向它的路线句；test-case-design 不复制运行时事实。

同一批修 issue 07 指出的断点：通往 `方案说明.md` 第四节的路线不在任何必读路径上。

## 目标与不做的事

**目标**

1. `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`（源仓库那份）：更正启动命令、补提示词交付与钩子实测细节、补 `hooks/hooks.json` 不加载；新开 `## User invocation` 一节写斜杠调用、参数、`disable-model-invocation: true` 与会话记录标记。
2. `references/评测方案/skill-up/方案说明.md` 新开第六节「仅用户调用的技能」，写全与具体评测方案相关的四处设计知识（环境项写法、「输入」栏写法、落点与探针、TMP/TEMP 见第四节）；第一节的事实表补一行。事实指到 `runtime-behavior.md` 的具体节。
3. `references/实施方案规格说明.md` 的两处入口与 `SKILL.md` 第 65 行补指向：读方案说明的第二、四、六节，写 1.2 的跑测命令之前必读第四节。只指路，不写知识。
4. 六份通用稿的模板 `references/文档模板.md` 不动：它不认任何评测方案，方案相关的知识只放 `方案说明.md`。
5. 产出格式与用词规矩不变。
6. 验收口径第 7–11 条能跑通。

**不做的事**

- 不改 `references/文档模板.md`。
- 不动已安装副本 `~/.claude/skills/skill-upper/`（issue 04：补源仓库那份）。
- 不动 `evals/coding-workflow-rules/` 下的任何文件；需要跟着改的只列进报告。
- 不动 `plugin/skills/coding-workflow/`。
- 不补另外两个同类缺口（判官材料里有没有工具调用；「Claude Code 自身的行为」没有出处），只列进报告。
- 不改六份产出文档的栏目、格式与用词规矩；不改 `check_docs.py`、`check_landing.py`。
- 不把运行时事实复制第二份到 test-case-design。
- 不新增探针实测：六条事实之外没有新的要测。

## 方案取舍

- **采用：方案相关的知识只放 `方案说明.md`。** 环境项写法、「输入」栏写法、落点与探针、TMP/TEMP 都写进 `方案说明.md` 第六节（TMP/TEMP 在第四节）；事实指到 `runtime-behavior.md` 的具体节。
- **不采用：把环境项与「输入」栏的写法写进 `文档模板.md` 第四、七节。** 那两节是六份通用稿的模板，通用稿不认任何评测方案；方案相关的内容只放 `方案说明.md`。
- **采用：其他技能文件只留路线句。** `SKILL.md` 第 65 行与 `实施方案规格说明.md` 的两处入口只写「读方案说明的第几节」，不写内容——issue 07 核清的断点是路线不通，不是内容缺位。
- **采用：`runtime-behavior.md` 新开 `## User invocation` 一节**，放在 `Skill installation` 之后、`Windows` 之前。斜杠调用的话题成组、有独立节名，方案说明能指到具体节；启动命令与钩子的更正补在 `How a run starts`，`hooks/hooks.json` 不加载补在 `Skill installation`。
- **不采用：斜杠调用补进 `Skill installation`。** 那节讲安装，补进去主题变宽，指「具体那一节」也不好指。
- **采用：`方案说明.md` 新开第六节「仅用户调用的技能」。** 现有五节各有主题，第六节集中写仅用户调用技能的四处知识。

## 改动一：`C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`

文件是英文，新增文字照现有风格：条目开头加粗结论，括号里标实测日期与版本。本批实测日期 2026-12-14，skill-up v0.17.0-14-gbe783e8，Claude Code 2.1.331。

### 1. `How a run starts`：启动命令与提示词交付

第 17 行的命令行改为实测到的：

```
claude --settings '{"disableAllHooks":true}' --session-id <id> -p --permission-mode=bypassPermissions --model sonnet
```

- 注明 `--model sonnet` 在 v0.17.0 有；v0.14.0（2026-11-04 的实测）没有这个参数（measured 2026-12-14, skill-up v0.17.0-14-gbe783e8）。
- 提示词交付补一条：命令行上没有提示词；skill-up 把它写进 `<workspace>/.skill-up/prompts/prompt.txt`，日志有一行 `prompt delivery mode=file bytes=<n> threshold=0`；会话记录第一条用户消息的内容与该文件一致（measured 2026-12-14）。

### 2. `How a run starts`：钩子实测细节

在「Hooks never fire」条下补三小条，原句保留：

- 项目 `.claude/settings.json` 的 `SessionStart` 钩子：skill-up 起的会话里不生效；同一份工作区不加 `--settings` 直接起会话时生效（measured 2026-12-14）。
- 技能 frontmatter 的 `PostToolUse` 钩子：同样不生效（measured 2026-12-14）。
- 技能 frontmatter 的 `SessionStart` 钩子：两种起法都不生效——技能钩子在技能被调用之后才注册（official docs）。

### 3. `Skill installation`：`hooks/hooks.json` 不加载

补一条：

- A skill directory's `hooks/hooks.json` is the plugin layout and is not loaded for a project skill; a skill's hooks belong in the `SKILL.md` frontmatter (measured 2026-12-14).

### 4. 新节 `## User invocation`

放在 `Skill installation` 之后、`Windows` 之前。内容照下面几组：

- **A leading `/name` in the prompt invokes the skill under `-p`.** The slash command must be at the start of the prompt; `/name` in the middle of a sentence is plain text and invokes nothing (measured 2026-12-14). Leading whitespace still invokes when the session is started directly; skill-up strips leading whitespace before delivery, so `prompt.txt` never starts with it (d2/d3 in the 2026-12-14 probe).
- **`disable-model-invocation: true` blocks only model-initiated invocation.** The skill does not appear in the model's skill list; a `Skill` tool call is rejected with:

  > Skill <name> cannot be used with Skill tool due to disable-model-invocation. Ask the user to run /<name> themselves — it cannot be invoked via the Skill tool. Do not replicate this skill's workflow by other means — it is reserved for explicit user invocation.

  A control skill without the flag was invoked by the model on the same trigger wording (measured 2026-12-14).
- **Arguments.** Text on the same line after the command name is the argument. Text on following lines after the command name is also the argument; the newline right after the command name is not kept. Newlines inside the argument are kept. With no argument, there is no `<command-args>` block and no `ARGUMENTS:` line (measured 2026-12-14).
- **Session record markers.** A user slash invocation appears as two consecutive `type: user` records. The first is not a meta message; its content is:

  ```
  <command-message><name></command-message>
  <command-name>/<name></command-name>
  <command-args>...</command-args>
  ```

  The second has `isMeta: true` and carries the skill body: it starts with `Base directory for this skill: <workspace>\.claude\skills\<name>` and ends with `ARGUMENTS: ...` (no `ARGUMENTS:` line when there is no argument). The skill body is injected as a user message. A model-initiated invocation differs: an assistant `Skill` tool call (`Skill {"args": ..., "skill": ...}`), a tool result `Launching skill: <name>`, then the same `isMeta: true` skill body record (measured 2026-12-14).

### 5. `Skill installation` 现有条目的核对

现有「invoked by bare name」「`evals/` subtree is always skipped」「Installed is not the same as invoked」三条与实测一致，不改。`disable-model-invocation: true` 下模型看不到技能，是「Installed is not the same as invoked」的更强情形，写在 `User invocation` 节里。

## 改动二：`references/评测方案/skill-up/方案说明.md`

### 1. 第一节的六条事实表补一行

表头不动，加第七行：

| 事实（细节见 `/skill-upper`） | 对设计的后果 |
|:---|:---|
| 仅用户调用的技能（`disable-model-invocation: true`）：模型看不到它，靠触发词唤不起；用户斜杠调用（`-p` 下以 `/技能名` 开头）才载入；会话记录里留 `<command-name>` 与带 `isMeta` 的技能正文 | 第一轮输入必须以 `/技能名` 开头；装进去不等于被唤起仍适用；判据可以落在会话记录里的斜杠调用标记上 |

### 2. 新开第六节「六、仅用户调用的技能」

放在第五节之后。开头一句：机制事实见 `/skill-upper` 的 `references/runtime-behavior.md` 的 `## User invocation` 与 `## Skill installation` 两节，这一节写设计知识。下面写全四处：

**一、测试环境需求的环境项怎么写**

环境项要写清被测技能怎么进到被测会话里：

- **装在哪**：框架把技能装进被测会话工作区的 `.claude/skills/<技能名>/` 下；技能目录里的 `evals/` 子树跳过；调用名是裸名 `/技能名`，没有插件前缀。
- **怎么触发**：第一轮输入以 `/技能名` 开头才会被用户调用；frontmatter 带 `disable-model-invocation: true` 的技能模型看不到它，只在用户斜杠调用时载入，模型不会自己唤起。
- **哪些是已确认的事实**：斜杠调用触发、参数规则、`disable-model-invocation: true` 只挡模型自主调用、装进去不等于会被唤起——实测出处为 `runtime-behavior.md` 的 `## User invocation` 与 `## Skill installation`，写环境项时照那两节，不照印象写。
- **哪些留到落成时用探针核实**：技能确实被唤起了没有——落成时跑一条只有输入的用例，读会话记录里的斜杠调用标记（见本节的探针核实）；确认前不把没读到技能的会话当成评测结果。

**二、测试用例规格说明的「输入」栏怎么写**

- 第一轮输入以 `/技能名` 开头；命令名必须在开头，写在句子里不触发。
- 参数可带可不带；带的话接在命令名之后：同一行或换行都可以，参数内部的换行保留。
- 输入栏写用户会说的那句话本身，不写成转述（第六份的通用规矩照旧）。

**三、实施方案规格说明里的落点与探针**

- **落到配置的哪一处**：技能写进 `eval.yaml` 的 `skills` 列表（`skills` 只在 eval 级，写进 case 会报错；一批里只有部分用例装技能时拆成两份配置）。
- **探针怎么跑**：落成后先跑一条只有输入的用例，读 `outputs/agent/run/<id>.jsonl`，看有没有 `<command-name>/<技能名>` 与带 `isMeta` 的技能正文；没有就是技能没被唤起，先改输入再谈判据。
- **判据可以落在会话记录里的斜杠调用标记上**（技能被唤起这件事）；「装进去不等于被唤起」仍成立，模型自主行为要用别的判据。

**四、写第七份「说明」块的跑测命令**

跑测命令带 `TMP`、`TEMP`，见本节前文第四节。

## 改动三：`references/实施方案规格说明.md`

入口一（第 13 行）末句改为：

> 核完再读 `references/评测方案/skill-up/方案说明.md` 的第二、四、六节与 `/skill-upper` 的 `references/runtime-behavior.md`（工作区怎么起这类实况；斜杠调用见 `## User invocation` 节），把落点与折扣写准。**写第七份「说明」块的跑测命令之前必读方案说明第四节**（运行目录放到用户主目录和仓库之外）；测试项是仅用户调用的技能时读第六节。

入口二（第 15 行）「照入口一读的那几份核对」已覆盖，不改。

## 改动四：`SKILL.md` 第 65 行

现：「**用户点名要第七份时，读 `references/实施方案规格说明.md`。**」

改为：「**用户点名要第七份时，读 `references/实施方案规格说明.md`。**它会指到 `references/评测方案/skill-up/方案说明.md` 的第二、四、六节——写 1.2 的跑测命令之前必读第四节。」

## 验证

1. **路由走查**（验收 7、11）：从 `SKILL.md` 出发，按主流程表与第 65 行的指向走一遍，四处信息逐处记下来源文件与节：
   - 环境项写法：第 65 行 → `实施方案规格说明.md` → `方案说明.md` 第六节第一块 → 事实出处 `runtime-behavior.md` 的 `## User invocation` 与 `## Skill installation`。
   - 「输入」栏写法：同一条路线 → `方案说明.md` 第六节第二块。
   - 落点与探针：同一条路线 → `方案说明.md` 第六节第三块。
   - TMP/TEMP：第 65 行 → `实施方案规格说明.md` → `方案说明.md` 第四节。
2. **事实只有一处**（验收 8）：机制名词与指向句可以出现在 `方案说明.md`（`disable-model-invocation: true`、`/技能名`、`.claude/skills/<技能名>/`、`<command-name>`、`isMeta`、`skills` 这些是设计知识的指代）；事实的描述与证据只在 `runtime-behavior.md`——在 `plugin/skills/test-case-design/` 里 grep 报错原文片段（`cannot be used with Skill tool`）、实测日期（`2026-12-14`）、`prompt delivery mode`、`<command-message>`、`ARGUMENTS:`，命中为零。
3. **检查器**（验收 9）：
   - 主验收目录：`python -I plugin/skills/test-case-design/scripts/check_docs.py evals/coding-workflow-rules/test-case-design`，以实施时当场跑为准，如实记录 1 处外部错误（`Decision Basis.md` 的 DEC-84 含 `skill-up`，另一个会话写在产出里的，与本次改动无关）。
   - 干净副本：把 `evals/coding-workflow-rules/` 整个目录复制到 `.tmp/stage5-verify/`，在副本的 `test-case-design/Decision Basis.md` 里去掉 DEC-84 含 `skill-up` 的那一行，再跑 `python -I plugin/skills/test-case-design/scripts/check_docs.py .tmp/stage5-verify/test-case-design`，确认 0 错。
   - `check_landing.py` 的成品路径按当前目录算，要在评测根下跑：原目录 `cd evals/coding-workflow-rules && python -I <仓库根绝对路径>/plugin/skills/test-case-design/scripts/check_landing.py test-case-design` 确认 0 错；副本 `cd .tmp/stage5-verify && python -I <仓库根绝对路径>/plugin/skills/test-case-design/scripts/check_landing.py test-case-design` 确认 0 错。在仓库根下跑会报 4 处成品路径读不到，不是检查器的问题。
   - `bash checks/verify.sh`（全量，需求验收 9 原文）通过；若别的会话的改动引出无关失败，如实记进报告并与本次改动区分。
4. **跑测命令**（验收 11）：按改动三、四的路线能读到第四节；照第四节写的跑测命令带 `TMP`、`TEMP`，指向用户主目录与仓库之外的干净目录。
5. **`python tests/test-case-design/test_check_docs.py` 仍通过**（本次不改代码，防回归）。

## 验收口径的承接

- 第 7、11 条由验证第 1、4 条承接；第 8 条由验证第 2 条承接；第 9 条由验证第 3、5 条承接；第 10 条由最终报告承接，「不改、只写进报告」两节已列。
- 第 12 条（版本号）整批最后一步，本阶段不抬。

## 详细层判据逐条

| 判据 | 回答 |
|:---|:---|
| 1 设计范围 | `方案说明.md`、`实施方案规格说明.md`、`SKILL.md` 三份技能文档与 `/skill-up` 的 `runtime-behavior.md`，对应需求二四处知识。两份全局设计本层不适用。 |
| 2 上层约束的承接 | 两份全局设计文档的结论是本层不适用，没有与本模块有关的边界、依赖方向或数据流约束。本设计不改模块边界。 |
| 3 公开接口清单 | 不涉及代码接口。技能的对外接口是 `SKILL.md` 的主流程路由与产出文档格式：路由结构不改，只在第 65 行补一句指向；产出格式不改。 |
| 4 输入输出契约 | 产出文档的栏目、格式与用词规矩不变；新增的是 `方案说明.md` 里的设计知识与三处路线句。 |
| 5 错误表达 | 不涉及：没有代码，新增的是文档。 |
| 6 并发安全 | 不涉及：没有可共享的可变状态。 |
| 7 接口宽度 | 不适用：没有代码。 |
| 8 数据结构 | 不涉及：本设计只改技能文档与 `runtime-behavior.md` 的说明文字，不新增代码、接口签名里的结构、承载状态的结构，也没有编码解码或存盘的结构。 |
| 9 状态与转换 | 无。 |
| 10 算法与判断顺序 | 不适用：没有处理入口。 |
| 11 错误处理 | 不适用：没有代码。 |
| 12 模块内部抽象 | 不适用：没有代码内部抽象。 |
| 13 非功能约束的详细层应对 | `nonfunctional-requirements.md` 写明本需求不涉及非功能约束，本层没有要满足的条目。 |
| 14 只写意图，模式写代价 | 文档里没有出现模式名或设计手法名。 |
| 15 层级分界 | 不改模块边界与依赖方向；不补需求；不写语言规则；不写代码与测试。 |

## 不改、只写进报告的发现

1. **`evals/coding-workflow-rules/` 下需要跟着改的**（只列不改；实施后再扫一遍核对）：
   - `test-case-design/Implementation Specification.md` 第 102 行：「钩子一律不生效……本机版本待确认」——探针已实测，可改为已实测（2026-12-14，v0.17.0-14-gbe783e8）。
   - 同文件第 103 行：「无头模式下以 `/技能名` 开头的提示词触发技能，命令名之后同一行的文字是参数……本机版本待确认，落成时用探针核」——已实测；换行参数也成立，可一并改。
   - 同文件第 61 行「被测技能怎么载入」段：与实测一致；核实法写的是「确认被测会话的回复体现了技能内容」，可补上更直接的做法——看会话记录里有没有 `<command-name>/<coding-workflow>` 与带 `isMeta` 的技能正文。
   - 同文件第 44、87 行「判官材料里有没有工具调用，待确认」与第 75 行：属于另一个缺口（issue 05 第 1 条），这次不改，列在报告里。
2. **另外两个同类缺口**（issue 05）：判官材料里有没有工具调用；「Claude Code 自身的行为」这类事实没有出处。这次不改。
3. 运行时事实只在 `runtime-behavior.md` 一处；方案相关的设计知识只在 `方案说明.md` 一处，其他技能文件只留路线句。

## 留给实施者的

- `runtime-behavior.md` 是英文文件，新增文字用英文，报错原文一字不差；其余三份是中文。
- 行号以实施时的文件为准；改前先读那一段。
- `runtime-behavior.md` 在另一个仓库 `C:\Study\skill-up`（分支 main），只改源仓库那份，不改已安装副本 `~/.claude/skills/skill-upper/`；提交与否由用户决定，提交信息不加署名。
- `evals/` 下的文件一个都不动。
- 主验收目录有 1 处外部错误（DEC-84 含 `skill-up`），验证时在 `.tmp/` 的干净副本上确认 0 错，别改原目录。
