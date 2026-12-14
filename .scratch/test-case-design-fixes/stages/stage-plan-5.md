# 阶段 5 实施计划：运行时事实、Claude Code 适配目录与写前必读

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `.scratch/test-case-design-fixes/stages/stage-design-5.md` 把六条实测运行时事实补进 `runtime-behavior.md`，把 Claude Code 的平台适配抽进 `references/harness/claude-code/说明.md`，由 `文档模板.md` 第四、七节按需指向；`方案说明.md` 第六节只留 skill-up 落成侧并指到新文件；`实施方案规格说明.md` 入口一改为写前读方案说明全文并更新路线句。

**Architecture:** 运行时事实只在 `runtime-behavior.md` 一处（英文）；Claude Code 平台适配只在 `references/harness/claude-code/说明.md`（中文），一个 harness 一个目录、一个说明文件；六份阶段靠 `文档模板.md` 第四、七节的条件指向按需读到；skill-up 落成侧只在 `方案说明.md` 第六节，随第七份读；`实施方案规格说明.md` 只留写前必读与路线句；`SKILL.md` 不改。

**Tech Stack:** Markdown 文档（英文与中文）；Python 脚本只用于验证。

**Spec:** `.scratch/test-case-design-fixes/stages/stage-design-5.md`

## Global Constraints

- 只改或新建这几份：`C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`（源仓库那份）、`plugin/skills/test-case-design/references/harness/claude-code/说明.md`（新建）、`plugin/skills/test-case-design/references/文档模板.md`、`plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`、`plugin/skills/test-case-design/references/实施方案规格说明.md`、`plugin/skills/test-case-design/README.md`（文件结构树一行）。
- 不改 `SKILL.md`；不改 `references/流程.md` 与 `references/文档示例.md`；不改 `plugin/skills/test-case-design/scripts/` 与 `tests/`；不动 `evals/coding-workflow-rules/` 下任何文件（只读当验证样本）；不动 `plugin/skills/coding-workflow/`；不动已安装副本 `C:\Users\GameZ\.claude\skills\skill-upper/`。
- 运行时事实只在 `runtime-behavior.md` 一处；test-case-design 里不出现实测日期、版本号、报错原文、`prompt delivery mode`、`<command-message>`、`ARGUMENTS:` 这些证据细节。
- 归属：Claude Code 适配只写进 `references/harness/claude-code/说明.md`；`文档模板.md` 第一至九节不写 Claude Code 机制内容（`disable-model-invocation`、斜杠调用、`.claude/skills/` 等），也不写 skill-up 的方案名、配置文件、落点、探针与落成做法，只留两句条件指向；skill-up 落成侧只写进 `方案说明.md` 第六节。新文件里保留「哪些留到落成时用探针核实」这句通用提示，不写探针怎么跑。
- `runtime-behavior.md` 是英文文件，新增文字用英文；报错原文照探针记录，只把实测技能名 `probe-user-only` / `/probe-user-only` 替换为 `<name>` / `/<name>` 占位，其余字句与标点一字不差；本批实测日期 2026-12-14，skill-up v0.17.0-14-gbe783e8，Claude Code 2.1.331。其余五份新增或修改的文档（含 `README.md`）是中文。
- 命令在仓库根 `C:\Study\shared-skills` 执行；`check_landing.py` 在评测根下跑。
- 版本号已在 `9f2dfd1` 抬到 `1.45.1`，本次交付前两处一起抬到最后一位 `1.45.2`；两处一致。

## Review Focus

- 报错原文照 `stages/stage-probe-3.md` 第 48 行抄，只把实测技能名 `probe-user-only` 替换为 `<name>`（`/probe-user-only` 替换为 `/<name>`）；其余字句、标点、破折号一字不差，不改写、不截断。
- `文档模板.md` 第四、七节只加条件指向，别把 Claude Code 的机制内容写回来；路径写 `harness/<harness名>/说明.md`（相对 `references/` 目录）。
- `方案说明.md` 第六节只留 skill-up 落成侧：原第一、二块（环境项写法、「输入」栏写法）要删干净，不重复通用写法；第六节开头指到 `references/harness/claude-code/说明.md`；第一节事实表第 7 行保留。
- `实施方案规格说明.md` 第 13 行只改两处（第一句读什么、末段路线句），入口二「照入口一读的那几份核对」不动；`SKILL.md` 一个字不改。
- 新建的 `references/harness/claude-code/说明.md` 只写 Claude Code 适配，不写 skill-up 落成做法（不出现 `eval.yaml`、`case.yaml`、`outputs/agent`、`.skill-up`、`TMP`、`TEMP`）；只建 `claude-code` 一个 harness 目录。
- `runtime-behavior.md` 只改源仓库 `C:\Study\skill-up` 那份，不改已安装副本；两个仓库的提交都由用户决定。

---

### Task 1: `runtime-behavior.md` 补六条实测事实

**Files:**
- Modify: `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`

**Interfaces:**
- Consumes: `stages/stage-probe-3.md` 第 15–88 行的六条实测结果。
- Produces: `How a run starts` 的命令行与钩子细节更新；新节 `## User invocation`；后续任务引用的节名 `## User invocation` 与 `## Skill installation`。

- [ ] **Step 1: 读待改的两处**

读 `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md` 第 11–43 行（`How a run starts`）、第 79–102 行（`Skill installation`）。行号以实施时为准。

- [ ] **Step 2: 改 `How a run starts` 的启动命令与提示词交付**

第 17 行命令行改为：

```
claude --settings '{"disableAllHooks":true}' --session-id <id> -p --permission-mode=bypassPermissions --model sonnet
```

在该条下补：

- 命令行里多出 `--model sonnet`：2026-12-14 在 skill-up v0.17.0-14-gbe783e8 实测到（measured 2026-12-14, skill-up v0.17.0-14-gbe783e8）；本文原先记的命令行里没有这个参数。
- 提示词不在命令行上：skill-up 把它写进 `<workspace>/.skill-up/prompts/prompt.txt`，日志有一行 `prompt delivery mode=file bytes=<n> threshold=0`；会话记录第一条用户消息的内容与该文件一致（measured 2026-12-14, skill-up v0.17.0-14-gbe783e8）。

- [ ] **Step 3: 在「Hooks never fire」条下补钩子实测细节**

原句保留，补三小条：

- 项目 `.claude/settings.json` 的 `SessionStart` 钩子：skill-up 起的会话里不生效；同一份工作区不加 `--settings` 直接起会话时生效（measured 2026-12-14, skill-up v0.17.0-14-gbe783e8）。
- 技能 frontmatter 的 `PostToolUse` 钩子：skill-up 起的会话里不生效；同一份工作区直接起会话时生效（measured 2026-12-14, skill-up v0.17.0-14-gbe783e8）。
- 技能 frontmatter 的 `SessionStart` 钩子：两种起法都不生效——技能钩子在技能被调用之后才注册（official docs）。

- [ ] **Step 4: `Skill installation` 补 `hooks/hooks.json` 不加载**

加一条：

- A skill directory's `hooks/hooks.json` is the plugin layout and is not loaded for a project skill; a skill's hooks belong in the `SKILL.md` frontmatter (measured 2026-12-14, skill-up v0.17.0-14-gbe783e8).

现有「invoked by bare name」「`evals/` subtree is always skipped」「Installed is not the same as invoked」三条与实测一致，不改。

- [ ] **Step 5: 新开 `## User invocation` 节**

放在 `Skill installation` 之后、`Windows` 之前，写四组：

1. **A leading `/name` in the prompt invokes the skill under `-p`.** The slash command must be at the start of the prompt; `/name` in the middle of a sentence is plain text and invokes nothing (measured 2026-12-14, skill-up v0.17.0-14-gbe783e8). Leading whitespace still invokes when the session is started directly; skill-up strips leading whitespace before delivery, so `prompt.txt` never starts with it (d2/d3 in the 2026-12-14 probe, skill-up v0.17.0-14-gbe783e8).
2. **`disable-model-invocation: true` blocks only model-initiated invocation.** The skill does not appear in the model's skill list; a `Skill` tool call is rejected with (the probe skill's name `probe-user-only` and `/probe-user-only` are replaced by `<name>` and `/<name>`, all other wording and punctuation verbatim):

   > Skill <name> cannot be used with Skill tool due to disable-model-invocation. Ask the user to run /<name> themselves — it cannot be invoked via the Skill tool. Do not replicate this skill's workflow by other means — it is reserved for explicit user invocation.

   A control skill without the flag was invoked by the model on the same trigger wording (measured 2026-12-14, skill-up v0.17.0-14-gbe783e8).
3. **Arguments.** Text on the same line after the command name is the argument. Text on following lines after the command name is also the argument; the newline right after the command name is not kept. Newlines inside the argument are kept. With no argument, there is no `<command-args>` block and no `ARGUMENTS:` line (measured 2026-12-14, skill-up v0.17.0-14-gbe783e8).
4. **Session record markers.** A user slash invocation appears as two consecutive `type: user` records. The first is not a meta message; its content is:

   ```
   <command-message><name></command-message>
   <command-name>/<name></command-name>
   <command-args>...</command-args>
   ```

   The second has `isMeta: true` and carries the skill body: it starts with `Base directory for this skill: <workspace>\.claude\skills\<name>` and ends with `ARGUMENTS: ...` (no `ARGUMENTS:` line when there is no argument). The skill body is injected as a user message. A model-initiated invocation differs: an assistant `Skill` tool call (`Skill {"args": ..., "skill": ...}`), a tool result `Launching skill: <name>`, then the same `isMeta: true` skill body record (measured 2026-12-14, skill-up v0.17.0-14-gbe783e8).

- [ ] **Step 6: 验证改动**

Run: `grep -n "^## " "C:/Study/skill-up/skills/skill-upper/references/runtime-behavior.md"`

Expected: `## User invocation` 出现在 `## Skill installation` 与 `## Windows` 之间。

Run: `grep -n "model sonnet\|prompt delivery mode=file\|hooks/hooks.json\|command-args\|disable-model-invocation" "C:/Study/skill-up/skills/skill-upper/references/runtime-behavior.md"`

Expected: 五处都有命中。

Run: `git -C C:/Study/skill-up status --short`

Expected: 只有 `skills/skill-upper/references/runtime-behavior.md` 一处改动；不改已安装副本。

---

### Task 2: 新建 `references/harness/claude-code/说明.md`，`文档模板.md` 第四、七节加条件指向

**Files:**
- Create: `plugin/skills/test-case-design/references/harness/claude-code/说明.md`
- Modify: `plugin/skills/test-case-design/references/文档模板.md`
- Modify: `plugin/skills/test-case-design/README.md`（文件结构树）

**Interfaces:**
- Consumes: `stages/stage-design-5.md` 的「改动二」。
- Produces: `references/harness/claude-code/说明.md`（两节：测试用例规格说明的「输入」栏怎么写、测试环境需求的环境项怎么写）；`文档模板.md` 第四节「输入」条与第七节「测试环境需求」各一句指向它的条件句；Task 3 的 `方案说明.md` 第六节引用它的路径。

- [ ] **Step 1: 读待改的两节**

读 `C:\Study\shared-skills\plugin\skills\test-case-design\references\文档模板.md` 第 133–139 行（第四节「输入」条）与第 211–223 行（第七节「测试环境需求」）。行号以实施时为准。

- [ ] **Step 2: 新建 `plugin/skills/test-case-design/references/harness/claude-code/说明.md`**

新建目录 `plugin/skills/test-case-design/references/harness/claude-code/` 与文件 `说明.md`，正文写：

```markdown
# Claude Code 适配说明

测试项是 Claude Code 里的技能时，写「输入」栏与测试环境需求照这份写。

## 一、测试用例规格说明的「输入」栏怎么写

**测试项是 Claude Code 里的技能，且 `SKILL.md` 的 frontmatter 带 `disable-model-invocation: true` 时，第一轮输入以 `/技能名` 开头。** 这个技能模型看不到，靠触发词唤不起，只在用户消息以 `/技能名` 开头时由用户斜杠调用载入；命令名必须在消息开头，写在句子里不触发；参数可带可不带，带的话接在命令名之后，同一行或换行都可以，参数内部的换行保留。第一轮输入不这样写，技能载入不了。

## 二、测试环境需求的环境项怎么写

**测试项是 Claude Code 里的技能，且 `SKILL.md` 的 frontmatter 带 `disable-model-invocation: true` 时，环境项要写清被测技能怎么进到被测会话里。** 装在哪：被测技能在被测会话的项目技能目录 `.claude/skills/<技能名>/` 下就位，调用名是裸名 `/技能名`，没有插件前缀。怎么触发：这个技能模型看不到，靠触发词唤不起，只在用户消息以 `/技能名` 开头时由用户斜杠调用载入，第一轮输入按本文件第一节写。哪些是已确认的事实、哪些留到落成时用探针核实：斜杠调用触发、参数规则、`disable-model-invocation: true` 只挡模型自主调用、装进去不等于被唤起，这几条是已确认的事实，照它们写，不照印象写；技能是不是真的被唤起留到落成时用探针核实，核实前不把没读到技能的会话当成评测结果。
```

- [ ] **Step 3: 在 `文档模板.md` 第四节「输入」条末加条件指向**

在第四节「输入」条「……要限定被测这一轮只做什么、不做什么，就写进这句话里。」之后接上：

> **测试项是某个运行平台（harness）里的技能时，先读 `harness/<harness名>/说明.md`（当前有 `harness/claude-code/说明.md`），照它写第一轮输入。**

- [ ] **Step 4: 在 `文档模板.md` 第七节加条件指向**

在第七节第 0 步测试运行环境那一段（「第 0 步判下的**测试运行环境**……其余各条再按用例与规程的需要往外补。」）之后、「有意不收这两栏」之前另起一段：

> **测试项是某个运行平台（harness）里的技能时，先读 `harness/<harness名>/说明.md`（当前有 `harness/claude-code/说明.md`），照它写环境项。**

- [ ] **Step 5: 在 `README.md` 文件结构树补 harness 目录**

读 `plugin/skills/test-case-design/README.md` 第 86–115 行（`## 文件结构`）。在 `references/` 树里、`技术/` 之前补：

```text
│   ├── harness/                Claude Code 等运行平台（harness）的适配
│   │   └── claude-code/        Claude Code 一个平台一个目录
│   │       └── 说明.md         测试用例规格说明「输入」栏与测试环境需求环境项的写法
```

- [ ] **Step 6: 验证**

Run: `grep -n "^#\|^## " "C:/Study/shared-skills/plugin/skills/test-case-design/references/harness/claude-code/说明.md"`

Expected: 出现 `# Claude Code 适配说明`、`## 一、测试用例规格说明的「输入」栏怎么写`、`## 二、测试环境需求的环境项怎么写`。

Run: `grep -n "harness/<harness名>/说明.md" "C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md"`

Expected: 命中 2 处，一处在第四节「输入」条，一处在第七节。

Run: `awk '/^## 十、/{exit} {print}' "C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md" | grep -n "disable-model-invocation\|/技能名\|\.claude/skills\|skill-up\|/skill-upper\|eval.yaml\|case.yaml\|outputs/agent\|\.skill-up\|TMP\|TEMP"`

Expected: 无命中（第一至九节只留条件指向，不写机制内容与 skill-up 落成做法；按第十节标题截断，加段后仍覆盖完整的第一至九节）。

Run: `grep -n "eval.yaml\|case.yaml\|outputs/agent\|\.skill-up\|TMP\|TEMP" "C:/Study/shared-skills/plugin/skills/test-case-design/references/harness/claude-code/说明.md"`

Expected: 无命中（新文件只写 Claude Code 适配，不写 skill-up 落成做法）。

Run: `grep -n "harness/\|claude-code/\|说明.md.*环境项的写法" "C:/Study/shared-skills/plugin/skills/test-case-design/README.md"`

Expected: 命中 3 处，位于 `## 文件结构` 的 `references/` 树里（`harness/`、`claude-code/`、`说明.md` 三行）。

---

### Task 3: `方案说明.md` 第六节收窄，`实施方案规格说明.md` 入口一改两处

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`
- Modify: `plugin/skills/test-case-design/references/实施方案规格说明.md`

**Interfaces:**
- Consumes: Task 2 的 `references/harness/claude-code/说明.md`；`方案说明.md` 既有第四节（`TMP`、`TEMP` 的写法）；第一节事实表第 7 行。
- Produces: `方案说明.md` 第六节只留 skill-up 落成侧，开头指到 `references/harness/claude-code/说明.md` 与 `runtime-behavior.md` 两节；`实施方案规格说明.md` 入口一第一句要求写前读 `方案说明.md` 全文，末段路线句改指各节用途。

- [ ] **Step 1: 读待改的两处**

读 `C:\Study\shared-skills\plugin\skills\test-case-design\references\评测方案\skill-up\方案说明.md` 第 83–110 行（第六节）与第 1–22 行（第一节事实表，确认第 7 行保留）；读 `C:\Study\shared-skills\plugin\skills\test-case-design\references\实施方案规格说明.md` 第 13 行。行号以实施时为准。

- [ ] **Step 2: 把 `方案说明.md` 第六节整节换成下面这节**

把从 `## 六、仅用户调用的技能` 到 `## 七、别让被测和判官做无关的事` 之前的整节内容换成：

```markdown
## 六、仅用户调用的技能（落成侧）

机制事实见 `/skill-upper` 的 `references/runtime-behavior.md` 的 `## User invocation` 与 `## Skill installation` 两节；Claude Code 的机制与「输入」栏、环境项怎么写，见 `references/harness/claude-code/说明.md`。这一节写 skill-up 落成侧的设计知识。

- **装在哪**：skill-up 把技能装进被测会话工作区的 `.claude/skills/<技能名>/` 下；技能目录里的 `evals/` 子树跳过。
- **落到配置的哪一处**：技能写进 `eval.yaml` 的 `skills` 列表（`skills` 只在 eval 级，写进 case 会报错；一批里只有部分用例装技能时拆成两份配置）。
- **探针怎么跑**：落成后先跑一条只有输入的用例，读 `outputs/agent/run/<id>.jsonl`，看有没有 `<command-name>/<技能名>` 与带 `isMeta` 的技能正文；没有就是技能没被唤起，先改输入再谈判据。技能是不是真的被唤起留到这一步核实，确认前不把没读到技能的会话当成评测结果。
- **判据可以落在会话记录里的斜杠调用标记上**（技能被唤起这件事）；「装进去不等于被唤起」仍成立，模型自主行为要用别的判据。
- **写第七份「说明」块的跑测命令**：带 `TMP`、`TEMP`，见本文件第四节。
```

原第六节第一、二块（环境项怎么写、「输入」栏怎么写）不再保留；第一节事实表第 7 行与开头指到 `/skill-upper` 的两节不改。

- [ ] **Step 3: 改 `实施方案规格说明.md` 入口一的两处**

第 13 行改两处，其余文字不动：

1. 第一句：

   原句：

   > 写之前读 `references/文档模板.md` 第十节（契约）与 `references/文档示例.md` 第七节（填写示例）；

   改为：

   > 写之前读 `references/文档模板.md` 第十节（契约）、`references/文档示例.md` 第七节（填写示例）与 `references/评测方案/skill-up/方案说明.md` 全文（不按节挑读）；

2. 末段路线句：

   原句：

   > 核完再读 `references/评测方案/skill-up/方案说明.md` 的第二、四、六、七节与 `/skill-upper` 的 `references/runtime-behavior.md`（工作区怎么起这类实况；斜杠调用见 `## User invocation` 节），把落点与折扣写准。**写第七份「说明」块的跑测命令之前必读方案说明第四节**（运行目录放到用户主目录和仓库之外）；测试项是仅用户调用的技能时读第六节。设计「输入」栏与夹具之前读第七节（别让被测和判官做无关的事）。

   改为：

   > 核完再读 `/skill-upper` 的 `references/runtime-behavior.md`（工作区怎么起这类实况；斜杠调用见 `## User invocation` 节），把落点与折扣写准。方案说明第四节写跑测命令怎么带 `TMP`、`TEMP`（运行目录放到用户主目录和仓库之外），第六节写仅用户调用的技能在 skill-up 落成侧的装法、落点与探针，第七节写别让被测和判官做无关的事——写「说明」块、设计「输入」栏与夹具时照这几节。

入口二（第 15 行）「照入口一读的那几份核对」不改。

- [ ] **Step 4: 验证**

Run: `grep -n "^## " "C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md"`

Expected: 有 `## 六、仅用户调用的技能（落成侧）`，位于 `## 五、超时取半小时` 之后、`## 七、别让被测和判官做无关的事` 之前。

Run: `grep -n "测试环境需求的环境项怎么写\|测试用例规格说明的「输入」栏怎么写\|2026-12-14\|cannot be used with Skill tool\|prompt delivery mode\|command-message\|ARGUMENTS:" "C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md"`

Expected: 无命中（第六节只留落成侧，不重复通用写法，也不抄实测证据）。

Run: `grep -n "方案说明.md.*全文（不按节挑读）\|方案说明第四节写跑测命令\|第六节写仅用户调用的技能" "C:/Study/shared-skills/plugin/skills/test-case-design/references/实施方案规格说明.md"`

Expected: 入口一命中这两处改动。

Run: `git -C C:/Study/shared-skills diff --stat -- plugin/skills/test-case-design/SKILL.md plugin/skills/test-case-design/references/流程.md plugin/skills/test-case-design/references/文档示例.md`

Expected: 无输出（这三份不改）。

---

### Task 4: 验证与报告清单

**Files:**
- 不改文件；跑验证、记结果。需要副本时放 `.tmp/stage5-verify/`，做完删掉。

**Interfaces:**
- Consumes: Task 1–3 的改动。
- Produces: 验收口径第 7–11 条的验证记录与报告条目。

- [ ] **Step 1: 路由走查（验收 7、11）**

顺 `SKILL.md` 与 `references/实施方案规格说明.md` 的路线走一遍，逐处记下出处：

| 要写的信息 | 出处 |
|:---|:---|
| 「输入」栏怎么写 | `SKILL.md` 第 4 步 → `references/文档模板.md` 第四、八节 → 第四节「输入」条的条件指向 → `references/harness/claude-code/说明.md` 第一节 |
| 测试环境需求的环境项怎么写 | `SKILL.md` 第 5 步 → `references/文档模板.md` 第五、六、七节 → 第七节的条件指向 → `references/harness/claude-code/说明.md` 第二节 |
| 落点与探针 | `SKILL.md` 第 65 行 → `references/实施方案规格说明.md` 入口一写前读 `方案说明.md` 全文 → 方案说明第六节 → `runtime-behavior.md` 的 `## User invocation` 与 `## Skill installation`；Claude Code 通用写法按第六节指向 `references/harness/claude-code/说明.md` |
| TMP/TEMP | `SKILL.md` 第 65 行 → `references/实施方案规格说明.md` 入口一写前读 `方案说明.md` 全文 → 方案说明第四节 |

Expected: 四处都能在技能自己的文件里找到，并写清出处。

- [ ] **Step 2: 事实只有一处（验收 8）**

Run: `grep -rn "2026-12-14\|cannot be used with Skill tool\|prompt delivery mode\|command-message\|ARGUMENTS:" "C:/Study/shared-skills/plugin/skills/test-case-design/"`

Expected: 没有命中（机制名词与指向句可以有，实测证据细节只在 `runtime-behavior.md`）。

Run: `grep -n "eval.yaml\|case.yaml\|outputs/agent\|\.skill-up\|TMP\|TEMP" "C:/Study/shared-skills/plugin/skills/test-case-design/references/harness/claude-code/说明.md"`

Expected: 无命中。

- [ ] **Step 3: 检查器与测试（验收 9）**

主验收目录：

Run: `cd C:/Study/shared-skills && python -I plugin/skills/test-case-design/scripts/check_docs.py evals/coding-workflow-rules/test-case-design`

Expected: 如实记录 1 处外部错误（`Decision Basis.md` 含禁用词 `skill-up`，另一个会话写在产出里的）；其余零错。

干净副本：

Run: `mkdir -p C:/Study/shared-skills/.tmp/stage5-verify && cp -r C:/Study/shared-skills/evals/coding-workflow-rules/. C:/Study/shared-skills/.tmp/stage5-verify/`

在 `.tmp/stage5-verify/test-case-design/Decision Basis.md` 里删掉含 `skill-up` 的那一行（只改副本，不改原目录），再跑：

Run: `cd C:/Study/shared-skills && python -I plugin/skills/test-case-design/scripts/check_docs.py .tmp/stage5-verify/test-case-design`

Expected: 0 处错误，退出码 0。

`check_landing.py` 在评测根下跑：

Run: `cd C:/Study/shared-skills/evals/coding-workflow-rules && python -I C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_landing.py test-case-design`

Expected: 0 处错误。

Run: `cd C:/Study/shared-skills/.tmp/stage5-verify && python -I C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_landing.py test-case-design`

Expected: 0 处错误。

Run: `cd C:/Study/shared-skills && python -I -X utf8 tests/test-case-design/test_check_docs.py`

Expected: 全部通过（本次不改代码，防回归）。

Run: `cd C:/Study/shared-skills && python -I -X utf8 tests/test-case-design/test_example.py`

Expected: 全部通过（会扫技能自己的文字里的禁用词、具体环境名与模板契约）。

Run: `cd C:/Study/shared-skills && bash checks/verify.sh`

Expected: 按需求验收 9 原文跑全量；若别的会话的改动引出无关失败（如 `evals/coding-workflow-rules/eval.local.yaml` 的外部失败），如实记进报告并与本次改动区分。

- [ ] **Step 4: 扫 `evals/coding-workflow-rules/` 需要跟着改的（只列不改）**

Run: `grep -rn "待确认\|/技能名\|disable-model-invocation\|钩子一律不生效" C:/Study/shared-skills/evals/coding-workflow-rules/`

把命中里因本次事实更新或新归属口径而需要跟着改的条目列进报告（只列不改）：

- `test-case-design/Implementation Specification.md` 第 102 行（钩子不生效，本机版本待确认）。
- 同文件第 103 行（斜杠调用与同行参数，已实测，补换行参数）。
- 同文件第 61 行（被测技能怎么载入，核实法可改为看会话记录标记）。
- 同文件第 44、87、75 行「判官材料里有没有工具调用」属于另一个缺口，只列。
- `test-case-design/Test Environment Requirements.md` 的 ENV-12 含 `disableAllHooks`、评测工作区里的技能安装与探针用例——按本轮归属（skill-up 落成侧只进第七份）这些属落成侧内容；产出不按新规矩回改，只列报告。

Expected: 清单与设计文档「不改、只写进报告的发现」一致。

- [ ] **Step 5: 清理与报告**

Run: `rm -rf C:/Study/shared-skills/.tmp/stage5-verify`

报告写明：改了哪些文件、验证结果、路由走查四处出处、`evals/coding-workflow-rules/` 下需要跟着改的清单（只列不改）、另外两个同类缺口（判官材料里有没有工具调用；「Claude Code 自身的行为」没有出处）、主验收那 1 处外部错误的说明。报告里说明 `references/harness/claude-code/说明.md` 是新建，`SKILL.md` 未改，`runtime-behavior.md` 只改了源仓库那份。
