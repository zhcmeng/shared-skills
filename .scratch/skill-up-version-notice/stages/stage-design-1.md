# 阶段 1 设计：调用 skill-up 前检查版本

## 意图与目标

模型要调用 skill-up 时，hook 先核对几件事：test-case-design 声明的配套版本读得到、本机 `skill-up --version` 认得出版本、两者相等、`~/.claude/skills/skill-upper/` 在。任何一项不成立就拦住这次调用，说清缺什么、怎么补。本机版本新于声明时放行并警告。不调用 skill-up 时不发生任何检查。

## 不做

- 不在会话启动时检查。
- 不自动升级：不下载、不替换、不改用户文件。
- 不判断 skill-upper 技能的版本；只看目录在不在。
- 不留「照旧跑」的出口：被拦住时只能照提示补齐后重跑。
- 不做 test-case-design 从 v0.14.0 对到 v0.16.0 的适配（实施期间这份适配已由另一条线合进 main，声明文件跟上它的锁定版本）。

## 约束

- 脚本自己出异常（读不出命令等）时静默退出，不阻塞会话，也不阻塞命令。
- 认得出这是 skill-up 调用之后，拿不到确切版本一律拦：读不到声明、找不到命令、`--version` 认不出版本、技能目录缺，都不让跑。本机版本旧于声明也拦；新于声明不拦，只警告。
- `plugin/hooks/run-hook.cmd` 只有 ASCII 字符，不改它。新脚本是无扩展名的 bash 脚本，经 `run-hook.cmd skill-up-check` 调起。
- hooks.json 的 `if` 字段一条规则只写一个工具名，Bash 与 PowerShell 各要一条 handler。
- `if` 是尽力而为：命令拆不成子命令时 hook 照跑，所以脚本自己还要判断命令里是不是 skill-up。
- 提示文案按说人话规则写，中文，不含 emoji 这类非 BMP 字符。
- 动了 `plugin/` 下的东西，交付前抬版本号。

## 考虑过的做法

1. **SessionStart hook 每次会话检查**（最初方案）。否决：绝大部分会话不跑评测，每次启动白等约 0.3 秒。
2. **PreToolUse hook 不用 `if`**，每次 Bash、PowerShell 调用都启动脚本。否决：每次调用多约 140 毫秒，对不跑评测的人也是代价。
3. **PreToolUse hook 加 `if: "Bash(*skill-up*)"`**。选用：命令里没有 skill-up 时 Claude Code 不启动 hook 进程，检查正好发生在调用前。最初写的是 `Bash(skill-up *)`，实测匹配范围太窄，按实测放宽（见下）。
4. **只靠常驻规则**，让模型调用前自己先跑检查命令。没选：靠模型自觉，忘了就不检查。hook 能保证检查一定发生，而 `if` 过滤后没有额外代价。

## 已定的做法

### hooks.json：两条 PreToolUse handler

在 PreToolUse 下加两条，都调 `"${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd" skill-up-check`，`shell: "bash"`，`async: false`：

| matcher | if |
|:---|:---|
| `Bash` | `Bash(*skill-up*)` |
| `PowerShell` | `PowerShell(*skill-up*)` |

`if` 的取值是实测后改的。设计时写的是 `skill-up *`，实测它只认命令开头：带路径前缀（`~/.local/bin/skill-up run`）、`.exe` 与 `.cmd` 后缀、命令里换行后才是 skill-up（`skill-up` 换行 `list-cases`）、反斜杠绝对路径，这几种写法都不匹配，hook 不启动。放宽成 `*skill-up*` 后这些写法全部被拦，`ls -la` 仍不启动 hook。

代价：命令里出现 skill-up 字样但不是调它（`skill-upper`、`skill-up.md`）也会启动一次 hook，脚本认不出就静默退出。是否调用 skill-up 由脚本自己判。

### 脚本 `plugin/hooks/skill-up-check`

读 stdin 的 JSON，先认命令，再收集问题。

**第一步：认命令。** 认不出就退出 0、一个字都不写。

| 情况 | 行为 |
|:---|:---|
| stdin 不是合法 JSON，或取不出 `tool_input.command` | 退出 0，不输出 |
| 命令里没有作为命令出现的 `skill-up`（含 `skill-up.exe`、`skill-up.cmd`、路径前缀） | 退出 0，不输出 |
| 命令里每个 skill-up 子命令都是纯查询（不带参数，或第一个参数是 `--version`、`-v`、`--help`、`-h`） | 退出 0，不输出 |

这一步只放行「认不出是不是 skill-up 调用」和「纯查询」的情况。解析出错时若去拦，会把不相干的命令也拦住。一条命令里有多个 skill-up 子命令时逐个核对，只要有一个不是纯查询就往下走。

**第二步：收集问题。** 每一项成立就往清单里加一条，带原因和补法。

| 检查 | 成立时加进清单的话 |
|:---|:---|
| `${CFG_DIR}/skills/skill-upper` 不在 | 没找到 skill-upper 技能目录 + 装法 |
| `command -v skill-up` 找不到 | 没找到 skill-up 命令 + 安装命令 |
| `skill-up --version` 的输出里认不出 `数字.数字.数字` | 版本认不出，带上原始输出 |
| `${PLUGIN_ROOT}/skills/*/compat.env` 里读不到 `skill_up_cli`，或多于一份声明 | 读不到 test-case-design 声明的配套版本；多于一份时理由里列出文件名 |
| 本机版本旧于声明 | 两个版本 + 升级命令 |

`CFG_DIR` 用 hook 现有的 `config_dir()` 逻辑：设了 `CLAUDE_CONFIG_DIR` 就用它，否则 `$HOME/.claude`。

**第三步：决定。**

| 清单 | 行为 |
|:---|:---|
| 非空 | `permissionDecision: "deny"`，`permissionDecisionReason` 是清单逐条列出；顶层 `systemMessage` 同一句给用户 |
| 空，本机版本新于声明 | 不拦；`systemMessage` 与 `hookSpecificOutput.additionalContext` 写警告 |
| 空，版本相等 | 不拦，不输出 |

- **JSON 解析用纯 bash，不依赖 jq**。现有 `notify` hook 用 jq 读 stdin，jq 不在就整段静默退出；版本检查不该因为缺 jq 而失效。要取的只有一个字符串字段 `tool_input.command`：取出后还原转义（`\"`、`\\`、`\/`、`\n`、`\t`），按 `;`、`&&`、`||`、`|`、换行、`(` 切成子命令，看有没有子命令的第一个词是 `skill-up`（去掉路径前缀和 `.exe`）。
- **版本比较**：去掉开头的 `v`，按 `.` 切成数字逐段比，段数不够补 0。`0.16.0` 与 `0.14.0` 比的是 16 和 14，不是字符串。

### 声明文件 `compat.env`

位置 `plugin/skills/test-case-design/compat.env`。内容：

```text
# test-case-design 配套的 skill-up 版本。
# 改这里时，另外三处要一起改：
#   references/评测方案/skill-up/README.md 的「锁定版本」
#   references/评测方案/skill-up/usage-notes.md 顶部的「对着的版本」
#   tests/test-case-design/test_example.py 的 VENDOR_PIN
skill_up_cli=0.16.0
```

初始值取实施时的锁定版本 v0.16.0（test-case-design 的 README、usage-notes 与 `VENDOR_PIN` 三处已是这个版本）。以 `#` 开头的行和空行，脚本跳过。脚本只认 `skill_up_cli` 这个键；值剥掉外层引号后为空算读不到。`plugin/skills/*/` 下多于一份 `compat.env` 时按读不到处理，理由里列出文件名——不按文件名取第一份，免得以后别的技能加了声明把这份顶替掉。

### 提示文案

实施时照抄；`<本机>`、`<声明>`、`<技能目录>`、`<原始输出>` 由脚本换成实际值。清单有几条就列几条。

拦住，本机旧于声明：

```text
skill-up 本机是 <本机>，test-case-design 按 <声明> 写，这次没跑。
先升级再跑：
SKILL_UP_VERSION=<声明> curl -fsSL https://raw.githubusercontent.com/alibaba/skill-up/main/install.sh | bash
```

拦住，没找到 skill-up 命令：

```text
没找到 skill-up 命令（test-case-design 按 <声明> 写），这次没跑。
装过的话，可能是 PATH 里没有 ~/.local/bin。
安装：
SKILL_UP_VERSION=<声明> curl -fsSL https://raw.githubusercontent.com/alibaba/skill-up/main/install.sh | bash
```

拦住，版本认不出：

```text
skill-up --version 的输出认不出版本号：<原始输出>
没法确认本机版本，这次没跑。
```

拦住，声明读不到：

```text
读不到 test-case-design 声明的配套版本（插件里 skills/test-case-design/compat.env 缺 skill_up_cli），没法确认本机版本，这次没跑。
插件可能没装完整，重装或更新 shared-skills 插件后再跑。
```

拦住，缺技能目录：

```text
没找到 <技能目录>/，这次没跑。跑评测靠这个技能指导配置和命令，缺了结果不可信。
装法：
tmp="$(mktemp -d)" && curl -fsSL https://codeload.github.com/alibaba/skill-up/tar.gz/refs/heads/main | tar -xz -C "$tmp" && mkdir -p "<技能目录>/.." && cp -R "$tmp/skill-up-main/skills/skill-upper" "<技能目录>"
```

这条只在目录不存在时出现，所以命令里没有删除或覆盖的步骤。

警告，本机新于声明：

```text
skill-up 本机是 <本机>，test-case-design 按 <声明> 写，这次照跑。
文档里涉及运行时行为的结论可能对不上。
```

### 不加常驻规则

检查和提示都由 hook 完成，不加 `plugin/rules/` 下的规则：规则靠模型自觉，hook 是确定的。也不加盯升级命令的 hook：模型把 skill-up 装成别的版本后，下一次跑评测会被这里的检查拦住，并给出装回声明版本的命令。

### 校验

新增 `checks/verify.d/65-skill-up-check.sh`，`# watch:` 盯 `plugin/hooks/skill-up-check`、`plugin/hooks/hooks.json`、`plugin/skills/test-case-design/compat.env`。

每个用例在临时目录里摆一份插件副本（`hooks/skill-up-check`、`hooks/run-hook.cmd`、`skills/test-case-design/compat.env`），PATH 前面放一个假的 `skill-up`（按用例输出指定版本），假的 HOME（有或没有 `.claude/skills/skill-upper`），喂 stdin JSON，用 node 解析输出断言：

| 用例 | 期望 |
|:---|:---|
| 命令是 `ls -la` | 空输出，退出 0 |
| 命令是 `skill-up --version` | 空输出 |
| 命令是 `echo "skill-up run"` | 空输出（不在命令位置） |
| stdin 不是 JSON | 空输出，退出 0 |
| 命令是 `SKILL_UP_VERSION=0.16.0 skill-up run evals/eval.yaml --iteration 3`，版本相等，技能目录在 | 空输出 |
| 同上，命令写成 `~/.local/bin/skill-up run x`、`skill-up.exe run x` | 空输出 |
| 版本相等，技能目录缺 | `deny`，理由含 skill-upper 与装法 |
| 本机旧 | `deny`，理由含两个版本和升级命令，`systemMessage` 是同一句 |
| 本机新 | 无 `permissionDecision`，`systemMessage` 含两个版本 |
| 假 `skill-up` 不在 PATH | `deny`，理由含安装命令 |
| `--version` 输出认不出 | `deny`，理由含原始输出 |
| 声明文件缺 | `deny`，理由提到 compat.env |
| 本机旧且技能目录缺 | `deny`，理由两条都有 |
| 经 `run-hook.cmd` 调用 | 输出与直接调用一致；Windows 上再跑 cmd 批处理分支，照 `10-session-start.sh` 的做法 |

`checks/verify.d/60-wiring.sh` 加两条 handler 的断言（matcher、`if`、命令、`async: false`）。`10-session-start.sh` 不动。

### README 与清单

- README「维护」一节：模块名单加 `65-skill-up-check`。
- 规则条数不动。本轮不加规则，README 与两处清单里的条数保持原样（它们现在三处对不上，不在本轮范围内）。

### 版本号

新增 hook，按 README 的规则抬中间位：1.39.0 抬到 1.40.0，两处一起抬。阶段 2 只动 `checks/` 与 `.scratch/`，按规则不抬。

## 验收

- 真实机器上把声明临时改成比本机新的版本：模型跑 `skill-up run` 被拦住，理由和 `systemMessage` 都带两个版本与升级命令；声明改回一致后放行。
- 把技能目录临时改名：被拦住，理由带装法；改回后放行。
- 本机比声明新时照跑，并有警告。
- 平时跑别的 Bash 命令，hook 进程不启动（`if` 过滤）。
- `bash checks/verify.sh --changed` 通过；`bash checks/verify.sh` 全量通过。
- 提示文案不含 emoji 这类非 BMP 字符。

## 留给实施者的

- 带路径前缀与 `.exe` 后缀的写法 `if` 是否匹配，要实测；不匹配就加 handler。这一项的规则已写死，实测只是决定加不加。
- 脚本里变量与函数的具体命名、注释怎么写，不影响结果，实施者自行决定。
