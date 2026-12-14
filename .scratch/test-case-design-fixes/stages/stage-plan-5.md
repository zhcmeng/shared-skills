# 阶段 5 实施计划：知识落点、运行时事实与三处指向

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `.scratch/test-case-design-fixes/stages/stage-design-5.md` 把六条实测运行时事实补进 `runtime-behavior.md` 一处，把跟具体评测方案相关的四处设计知识写进 `references/评测方案/skill-up/方案说明.md`，并在 `references/实施方案规格说明.md` 与 `SKILL.md` 补指向它的路线句。

**Architecture:** 事实、设计知识、路线分三层：`runtime-behavior.md` 只放机制事实（英文）；`方案说明.md` 新开第六节写四处设计知识（中文），事实指到 `runtime-behavior.md` 具体节；`实施方案规格说明.md` 与 `SKILL.md` 只留路线句。`文档模板.md` 不改。

**Tech Stack:** Markdown 文档（英文与中文）；Python 脚本只用于验证。

**Spec:** `.scratch/test-case-design-fixes/stages/stage-design-5.md`

## Global Constraints

- 跟具体评测方案相关的知识只写进 `references/评测方案/skill-up/方案说明.md`；`references/文档模板.md` 不改。
- 运行时事实只在 `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md` 一处；不改已安装副本 `C:\Users\Administrator\.claude\skills\skill-upper\`。
- `实施方案规格说明.md` 与 `SKILL.md` 只改路线句，不写方案知识。
- `runtime-behavior.md` 是英文文件，新增文字用英文；报错原文一字不差；本批实测日期 2026-12-14，skill-up v0.17.0-14-gbe783e8，Claude Code 2.1.331。
- 不动 `evals/` 下任何文件；`plugin/skills/coding-workflow/` 不动。
- 命令在仓库根 `C:\Study\shared-skills` 执行；`check_landing.py` 在评测根下跑。
- 版本号本阶段不抬；整批最后一步两处一起抬到 `1.45.1`。
- 提交与否由用户决定；做完后报告，不自行提交；提交信息不加署名。

## Review Focus

- 报错原文照 `stages/stage-probe-3.md` 第 48 行抄，引号、破折号一字不差。
- `方案说明.md` 第六节只写设计后果与写作要求，不抄实测日期、版本号、会话记录的完整格式与报错原文。
- `方案说明.md` 第六节的输入规则写「参数可带可不带」，不能写成必须带参数（实测 a3：只有命令名也唤起）。
- `SKILL.md` 只加路线句，第 65 行原句不动。
- `check_landing.py` 在评测根下跑（原目录 `evals/coding-workflow-rules`，副本 `.tmp/stage5-verify`）；在仓库根下跑会报 4 处成品路径读不到。

---

### Task 1: `runtime-behavior.md` 补六条实测事实

**Files:**
- Modify: `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`

**Interfaces:**
- Consumes: `stages/stage-probe-3.md` 第 15–88 行的六条实测结果。
- Produces: `How a run starts` 的命令行与钩子细节更新；新节 `## User invocation`；后续任务引用的节名 `## User invocation` 与 `## Skill installation`。

- [ ] **Step 1: 读待改的三处**

读 `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md` 第 11–43 行（`How a run starts`）、第 79–102 行（`Skill installation`）。行号以实施时为准。

- [ ] **Step 2: 改 `How a run starts` 的启动命令与提示词交付**

第 17 行命令行改为：

```
claude --settings '{"disableAllHooks":true}' --session-id <id> -p --permission-mode=bypassPermissions --model sonnet
```

在该条下补：

- `--model sonnet` 在 v0.17.0 出现；v0.14.0（2026-11-04 实测）没有这个参数（measured 2026-12-14, skill-up v0.17.0-14-gbe783e8）。
- 提示词不在命令行上：skill-up 把它写进 `<workspace>/.skill-up/prompts/prompt.txt`，日志有一行 `prompt delivery mode=file bytes=<n> threshold=0`；会话记录第一条用户消息的内容与该文件一致（measured 2026-12-14）。

- [ ] **Step 3: 在「Hooks never fire」条下补钩子实测细节**

原句保留，补三小条：

- 项目 `.claude/settings.json` 的 `SessionStart` 钩子：skill-up 起的会话里不生效；同一份工作区不加 `--settings` 直接起会话时生效（measured 2026-12-14）。
- 技能 frontmatter 的 `PostToolUse` 钩子：同样不生效（measured 2026-12-14）。
- 技能 frontmatter 的 `SessionStart` 钩子：两种起法都不生效——技能钩子在技能被调用之后才注册（official docs）。

- [ ] **Step 4: `Skill installation` 补 `hooks/hooks.json` 不加载**

加一条：

- A skill directory's `hooks/hooks.json` is the plugin layout and is not loaded for a project skill; a skill's hooks belong in the `SKILL.md` frontmatter (measured 2026-12-14).

现有「invoked by bare name」「`evals/` subtree is always skipped」「Installed is not the same as invoked」三条与实测一致，不改。

- [ ] **Step 5: 新开 `## User invocation` 节**

放在 `Skill installation` 之后、`Windows` 之前，写四组：

1. **A leading `/name` in the prompt invokes the skill under `-p`.** The slash command must be at the start of the prompt; `/name` in the middle of a sentence is plain text and invokes nothing (measured 2026-12-14). Leading whitespace still invokes when the session is started directly; skill-up strips leading whitespace before delivery, so `prompt.txt` never starts with it (d2/d3 in the 2026-12-14 probe).
2. **`disable-model-invocation: true` blocks only model-initiated invocation.** The skill does not appear in the model's skill list; a `Skill` tool call is rejected with:

   > Skill <name> cannot be used with Skill tool due to disable-model-invocation. Ask the user to run /<name> themselves — it cannot be invoked via the Skill tool. Do not replicate this skill's workflow by other means — it is reserved for explicit user invocation.

   A control skill without the flag was invoked by the model on the same trigger wording (measured 2026-12-14).
3. **Arguments.** Text on the same line after the command name is the argument. Text on following lines after the command name is also the argument; the newline right after the command name is not kept. Newlines inside the argument are kept. With no argument, there is no `<command-args>` block and no `ARGUMENTS:` line (measured 2026-12-14).
4. **Session record markers.** A user slash invocation appears as two consecutive `type: user` records. The first is not a meta message; its content is:

   ```
   <command-message><name></command-message>
   <command-name>/<name></command-name>
   <command-args>...</command-args>
   ```

   The second has `isMeta: true` and carries the skill body: it starts with `Base directory for this skill: <workspace>\.claude\skills\<name>` and ends with `ARGUMENTS: ...` (no `ARGUMENTS:` line when there is no argument). The skill body is injected as a user message. A model-initiated invocation differs: an assistant `Skill` tool call (`Skill {"args": ..., "skill": ...}`), a tool result `Launching skill: <name>`, then the same `isMeta: true` skill body record (measured 2026-12-14).

- [ ] **Step 6: 验证改动**

Run: `grep -n "^## " "C:/Study/skill-up/skills/skill-upper/references/runtime-behavior.md"`

Expected: `## User invocation` 出现在 `## Skill installation` 与 `## Windows` 之间。

Run: `grep -n "model sonnet\|prompt delivery mode=file\|hooks/hooks.json\|command-args\|disable-model-invocation" "C:/Study/skill-up/skills/skill-upper/references/runtime-behavior.md"`

Expected: 五处都有命中。

---

### Task 2: `方案说明.md` 补事实表一行与新开第六节

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`

**Interfaces:**
- Consumes: Task 1 写进 `runtime-behavior.md` 的节名 `## User invocation` 与 `## Skill installation`。
- Produces: 第六节「六、仅用户调用的技能」，含四处知识：环境项写法、「输入」栏写法、落点与探针、TMP/TEMP 指向第四节。

- [ ] **Step 1: 读文件**

读 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 全文（约 80 行），确认第一节表格与第五节的结尾位置。

- [ ] **Step 2: 第一节事实表补一行**

在第一节表格末尾加第七行：

| 事实（细节见 `/skill-upper`） | 对设计的后果 |
|:---|:---|
| 仅用户调用的技能（`disable-model-invocation: true`）：模型看不到它，靠触发词唤不起；用户斜杠调用（`-p` 下以 `/技能名` 开头）才载入；会话记录里留 `<command-name>` 与带 `isMeta` 的技能正文 | 第一轮输入必须以 `/技能名` 开头；装进去不等于被唤起仍适用；判据可以落在会话记录里的斜杠调用标记上 |

- [ ] **Step 3: 新开第六节「六、仅用户调用的技能」**

放在第五节之后。开头一句：机制事实见 `/skill-upper` 的 `references/runtime-behavior.md` 的 `## User invocation` 与 `## Skill installation` 两节，这一节写设计知识。然后写四块：

**一、测试环境需求的环境项怎么写**

- **装在哪**：框架把技能装进被测会话工作区的 `.claude/skills/<技能名>/` 下；技能目录里的 `evals/` 子树跳过；调用名是裸名 `/技能名`，没有插件前缀。
- **怎么触发**：第一轮输入以 `/技能名` 开头才会被用户调用；frontmatter 带 `disable-model-invocation: true` 的技能模型看不到它，只在用户斜杠调用时载入，模型不会自己唤起。
- **哪些是已确认的事实**：斜杠调用触发、参数规则、`disable-model-invocation: true` 只挡模型自主调用、装进去不等于会被唤起——出处为 `runtime-behavior.md` 的 `## User invocation` 与 `## Skill installation`，写环境项时照那两节，不照印象写。
- **哪些留到落成时用探针核实**：技能确实被唤起了没有——落成时跑一条只有输入的用例，读会话记录里的斜杠调用标记，确认技能被唤起；确认前不把没读到技能的会话当成评测结果。

**二、测试用例规格说明的「输入」栏怎么写**

- 第一轮输入以 `/技能名` 开头；命令名必须在开头，写在句子里不触发。
- 参数可带可不带；带的话接在命令名之后：同一行或换行都可以，参数内部的换行保留。
- 输入栏写用户会说的那句话本身，不写成转述。

**三、实施方案规格说明里的落点与探针**

- **落到配置的哪一处**：技能写进 `eval.yaml` 的 `skills` 列表（`skills` 只在 eval 级，写进 case 会报错；一批里只有部分用例装技能时拆成两份配置）。
- **探针怎么跑**：落成后先跑一条只有输入的用例，读 `outputs/agent/run/<id>.jsonl`，看有没有 `<command-name>/<技能名>` 与带 `isMeta` 的技能正文；没有就是技能没被唤起，先改输入再谈判据。
- **判据可以落在会话记录里的斜杠调用标记上**（技能被唤起这件事）；「装进去不等于被唤起」仍成立，模型自主行为要用别的判据。

**四、写第七份「说明」块的跑测命令**

跑测命令带 `TMP`、`TEMP`，见本文件第四节。

- [ ] **Step 4: 验证**

Run: `grep -n "^## " "C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md"`

Expected: 多出 `## 六、仅用户调用的技能`，在 `## 五、超时取半小时` 之后。

Run: `grep -n "2026-12-14\|cannot be used with Skill tool\|prompt delivery mode\|command-message\|ARGUMENTS:" "C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md"`

Expected: 没有命中（实测证据细节不抄进方案说明）。

---

### Task 3: `实施方案规格说明.md` 与 `SKILL.md` 补路线句

**Files:**
- Modify: `plugin/skills/test-case-design/references/实施方案规格说明.md`
- Modify: `plugin/skills/test-case-design/SKILL.md`

**Interfaces:**
- Consumes: Task 2 的第六节与既有第四节。
- Produces: 从 `SKILL.md` 第 65 行经 `实施方案规格说明.md` 到方案说明第二、四、六节的路线。

- [ ] **Step 1: 改 `实施方案规格说明.md` 入口一末句**

读第 13 行，把「核完再读 `references/评测方案/skill-up/方案说明.md`（哪几类用例跑不了原样）与 `/skill-upper` 的 `references/runtime-behavior.md`（工作区怎么起这类实况），把落点与折扣写准。」改为：

> 核完再读 `references/评测方案/skill-up/方案说明.md` 的第二、四、六节与 `/skill-upper` 的 `references/runtime-behavior.md`（工作区怎么起这类实况；斜杠调用见 `## User invocation` 节），把落点与折扣写准。**写第七份「说明」块的跑测命令之前必读方案说明第四节**（运行目录放到用户主目录和仓库之外）；测试项是仅用户调用的技能时读第六节。

入口二（第 15 行）「照入口一读的那几份核对」不改。

- [ ] **Step 2: 改 `SKILL.md` 第 65 行**

现：「**用户点名要第七份时，读 `references/实施方案规格说明.md`。**」

改为：「**用户点名要第七份时，读 `references/实施方案规格说明.md`。**它会指到 `references/评测方案/skill-up/方案说明.md` 的第二、四、六节——写 1.2 的跑测命令之前必读第四节。」

- [ ] **Step 3: 验证**

Run: `grep -n "方案说明.md" "C:/Study/shared-skills/plugin/skills/test-case-design/references/实施方案规格说明.md" "C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md"`

Expected: 实施方案规格说明.md 的入口句命中「第二、四、六节」；SKILL.md 第 65 行命中「第二、四、六节」。

Run: `git -C C:/Study/shared-skills diff --stat -- plugin/skills/test-case-design/references/文档模板.md`

Expected: 无输出（文档模板.md 未改）。

---

### Task 4: 验证与报告清单

**Files:**
- 不改文件；跑验证、记结果。需要副本时放 `.tmp/stage5-verify/`，做完删掉。

**Interfaces:**
- Consumes: Task 1–3 的改动。
- Produces: 验收口径第 7–11 条的验证记录与报告条目。

- [ ] **Step 1: 路由走查（验收 7、11）**

顺 `SKILL.md` 第 65 行 → `references/实施方案规格说明.md` 第 13 行 → `方案说明.md` 第四、六节走一遍，逐处记下出处：

| 要写的信息 | 出处 |
|:---|:---|
| 环境项怎么写 | `方案说明.md` 第六节第一块 → `runtime-behavior.md` 的 `## User invocation` 与 `## Skill installation` |
| 「输入」栏怎么写 | `方案说明.md` 第六节第二块 |
| 落点与探针 | `方案说明.md` 第六节第三块 |
| TMP/TEMP | `方案说明.md` 第四节 |

Expected: 四处都能找到，并写清出处。

- [ ] **Step 2: 事实唯一处（验收 8）**

Run: `grep -rn "2026-12-14\|cannot be used with Skill tool\|prompt delivery mode\|command-message\|ARGUMENTS:" "C:/Study/shared-skills/plugin/skills/test-case-design/"`

Expected: 没有命中（机制名词与指向句可以有，实测证据细节只在 `runtime-behavior.md`）。

- [ ] **Step 3: 检查器（验收 9）**

主验收目录：

Run: `python -I plugin/skills/test-case-design/scripts/check_docs.py evals/coding-workflow-rules/test-case-design`

Expected: 如实记录 1 处外部错误（`Decision Basis.md` 的 DEC-84 含 `skill-up`，另一个会话写在产出里的）；其余条目零错。

干净副本：

Run: `mkdir -p .tmp/stage5-verify && cp -r evals/coding-workflow-rules/. .tmp/stage5-verify/`

在 `.tmp/stage5-verify/test-case-design/Decision Basis.md` 里删掉 DEC-84 含 `skill-up` 的那一行，再跑：

Run: `python -I plugin/skills/test-case-design/scripts/check_docs.py .tmp/stage5-verify/test-case-design`

Expected: 0 处错误，退出码 0。

`check_landing.py` 在评测根下跑：

Run: `cd evals/coding-workflow-rules && python -I C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_landing.py test-case-design`

Expected: 0 处错误。

Run: `cd .tmp/stage5-verify && python -I C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_landing.py test-case-design`

Expected: 0 处错误。

Run: `python tests/test-case-design/test_check_docs.py`

Expected: 全部通过（本次不改代码，防回归）。

Run: `bash checks/verify.sh`

Expected: 全部通过；若别的会话的改动引出无关失败，如实记进报告并与本次改动区分。

- [ ] **Step 4: 扫 `evals/coding-workflow-rules/` 需要跟着改的（只列不改）**

Run: `grep -rn "待确认\|/技能名\|disable-model-invocation\|钩子一律不生效" evals/coding-workflow-rules/`

把命中里因本次事实更新而需要跟着改的条目列进报告：`test-case-design/Implementation Specification.md` 第 102 行（钩子不生效，本机版本待确认）、第 103 行（斜杠调用与同行参数，已实测，补换行参数）、第 61 行（被测技能怎么载入，核实法可改为看会话记录标记）；第 44、87、75 行「判官材料里有没有工具调用待确认」属于另一个缺口，只列。

Expected: 清单与设计文档「不改、只写进报告的发现」一致。

- [ ] **Step 5: 清理与报告**

删 `.tmp/stage5-verify/`。报告写明：改了哪些文件、验证结果、路由走查四处出处、`evals/coding-workflow-rules/` 下需要跟着改的清单（只列不改）、另外两个同类缺口、主验收那 1 处外部错误的说明。
