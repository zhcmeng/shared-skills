# 阶段 3：探针实测记录

实测日期 2026-12-14。本机 skill-up 0.17.0-14-gbe783e8，Claude Code 2.1.331，Windows 11。

## 怎么测的

- 搭了三个一次性技能，放在 `.tmp/test-case-design-probe/`：
  - `probe-user-only`：frontmatter 带 `disable-model-invocation: true`。
  - `probe-auto`：同样的正文，不带这个标记。
  - `probe-hooks`：frontmatter 里带 `SessionStart` 与 `PostToolUse` 两个钩子。
- 四个评测配置共 11 个用例，都由 skill-up 真实拉起被测会话，配置与产出在 `out-a` 到 `out-d`。
- 两个对照会话不经 skill-up，直接用 `claude -p` 起在同样的工作区里，钩子开启。
- 证据有三处：每个用例的会话记录（`outputs/agent/run/<id>.jsonl`）、工作区里技能写下的标记文件、skill-up 运行日志。

## 六条事实的实测结果

### 1. 被测会话的启动命令；钩子不生效

实测到的命令行（抓自运行中的进程）：

```
claude.exe --settings "{\"disableAllHooks\":true}" --session-id <id> -p --permission-mode=bypassPermissions --model sonnet
```

- 比 `runtime-behavior.md` 里记的多一个 `--model sonnet`（v0.17.0）。
- 命令行上没有提示词。skill-up 把提示词写进 `<workspace>/.skill-up/prompts/prompt.txt`，日志里有一行 `prompt delivery mode=file bytes=35 threshold=0`。会话记录里第一条用户消息的内容与该文件一致。
- 钩子：
  - 项目 `.claude/settings.json` 的 `SessionStart` 钩子：skill-up 起的会话里没有写出标记文件；同一份工作区内容直接起会话（不加 `--settings`）时写出了。
  - 技能 frontmatter 的 `PostToolUse` 钩子：同样，skill-up 下没写出，直接起会话时写出了。
  - 技能 frontmatter 的 `SessionStart` 钩子：两种起法都没写出。官方文档写明技能钩子在技能被调用之后才注册。

### 2. 技能装进 `<workspace>/.claude/skills/<name>/`；`evals/` 子树跳过

- 工作区里出现 `.claude/skills/probe-user-only/`，里面有 `SKILL.md` 和 `hooks/hooks.json`。
- 技能自带的 `evals/marker.txt` 没有装进去。
- 调用名是裸名 `/probe-user-only`，没有插件前缀。

### 3. 装进去不等于被唤起

- 消息「请执行探针口令。回答末尾带上 OK。」（与技能 description 的触发词一致，不带斜杠）：会话记录里没有任何工具调用，技能没被唤起，工作区里没有标记文件。
- 被测的技能带 `disable-model-invocation: true` 时，模型连技能名都看不到（见第 4 条）。

### 4. `-p` 下以 `/技能名` 开头触发技能；`disable-model-invocation: true` 只挡模型自主调用

- 六个以 `/probe-user-only` 开头的用例（a1、a2、a3、d1、d2、d3）技能都被唤起。
- 带标记的技能，模型用 Skill 工具调用时被拒绝。a5 的会话记录里模型发出了 `Skill {"skill": "probe-user-only"}`，工具返回的报错原文是：

  > Skill probe-user-only cannot be used with Skill tool due to disable-model-invocation. Ask the user to run /probe-user-only themselves — it cannot be invoked via the Skill tool. Do not replicate this skill's workflow by other means — it is reserved for explicit user invocation.

  在 a5、d4 两个用例里，模型的思考都写着技能列表里没有这个技能。
- 不带标记的对照技能 `probe-auto`，同一句触发词，模型自己调用了它（b1）。

### 5. 命令名后同一行的文字是参数；技能内容以 user message 注入

以 a1（`/probe-user-only 同一行参数XYZ`）为例，会话记录里连着两条 `type: user` 记录。

第一条不是元消息，内容是字符串：

```
<command-message>probe-user-only</command-message>
<command-name>/probe-user-only</command-name>
<command-args>同一行参数XYZ</command-args>
```

第二条带 `isMeta: true`，内容是技能正文：

```
Base directory for this skill: <workspace>\.claude\skills\probe-user-only

# 探针技能（仅用户调用）

……（SKILL.md 正文）……

ARGUMENTS: 同一行参数XYZ
```

只有命令名、没有参数（a3）时：第一条里没有 `<command-args>` 这一段，第二条末尾也没有 `ARGUMENTS:` 那一行。

模型自主调用（b1）时，标记方式不同：先是助手的一条工具调用 `Skill {"args": "执行探针口令", "skill": "probe-auto"}`，工具返回 `Launching skill: probe-auto`，然后才是那条带 `isMeta: true` 的技能正文消息。

### 6. 命令名后换行再接的文字算不算参数；用户斜杠调用在会话记录里怎么标记

- 算参数。a2 的提示词是 `/probe-user-only` 换行 `换行参数XYZ`，记录里是 `<command-args>换行参数XYZ</command-args>`，换行本身没有保留。
- 参数内部的换行保留。d1 的提示词是 `/probe-user-only 第一行` 换行 `第二行`，记录里是 `<command-args>第一行` 换行 `第二行</command-args>`，`ARGUMENTS:` 后面同样是两行。
- 斜杠命令名必须在开头。d4 的提示词是「请执行 /probe-user-only 中间参数。……」，技能没被唤起，整句作为普通文字交给模型。
- 开头有空白也能触发。直接起会话时传 ` /probe-user-only 前导空格参数`（前面一个空格），技能被唤起。skill-up 在交付前把提示词开头的空白去掉了：d2、d3 写进 `prompt.txt` 的内容都没有开头的空格或换行。
- 怎么标记见第 5 条。

## 与现有文档、另一个会话的线索不一致的地方

1. 启动命令多了 `--model sonnet`；提示词走工作区里的文件，不在命令行上。
2. `runtime-behavior.md` 记的「装进去不等于被唤起」成立；带 `disable-model-invocation: true` 的技能更彻底，模型看不到它。
3. 另一个会话的线索「命令名后同一行文字是参数」成立；文档没写的两处也测到了：换行后的文字同样是参数，参数内部的换行保留。
4. 另一个会话的线索「`-p` 下以 `/技能名` 开头触发技能」成立；补充两点：开头有空白也触发，不在开头就不触发。

## 附带观察（不在六条之内）

- 技能目录下的 `hooks/hooks.json` 是插件的写法，项目技能不加载它。技能自带的钩子要写在 `SKILL.md` 的 frontmatter 里。
- 被测会话继承了本机的用户级配置（`environment.agent_home` 默认 `inherited`）：a4 的思考里引用了本机用户级规则里的一句话。
- 探针会话实际由 deepseek-flash 应答（命令行要的是 sonnet，本机把它映射成了 deepseek-flash，映射方式没有查）。b1「模型会自主调用」是模型行为，换模型结果可能不同；a5 的拒绝是机制层面的报错，与模型无关。

## 没有测到的

- 提示词文件是怎么送进会话的（经 stdin 还是别的通道）：只看到命令行上没有提示词、文件写在 `.skill-up/prompts/prompt.txt`。
- 多轮会话（`--resume`）里斜杠调用是否同样有效。
- 钩子只测了 `SessionStart`（项目）与 `PostToolUse`（技能 frontmatter）两种事件。
- `environment.agent_home: temporary` 下的表现。

## 原始证据

`.tmp/test-case-design-probe/` 下：`out-a`（a1–a5）、`out-b`（b1）、`out-c`（c1）、`out-d`（d1–d4），各有会话记录、提示词与回答；`run-a.log` 到 `run-d.log` 是运行日志；`docs/hooks.md` 是取来的官方钩子文档。任务做完按约定整个目录删除，需要长期保留的原文已抄进上面的正文。
