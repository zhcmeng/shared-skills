# 阶段 1 实施计划：调用 skill-up 前检查版本

> **给执行者：** 必须用 `superpowers:subagent-driven-development`（推荐）或 `superpowers:executing-plans` 逐任务执行。步骤用 `- [ ]` 勾选跟踪。

**目标：** 模型调用 skill-up 之前，插件的 PreToolUse hook 核对本机版本与 test-case-design 声明的配套版本；拿不到确切版本或本机更旧就拦住这次调用并给补法，本机更新只警告。

**架构：** 一个 bash 脚本 `plugin/hooks/skill-up-check` 读 stdin 的 PreToolUse JSON，认命令、收集问题、输出 `deny` 或警告。`plugin/hooks/hooks.json` 里两条 PreToolUse handler 用 `if` 按命令过滤后调它。校验靠 `checks/verify.d/65-skill-up-check.sh`：在临时目录里摆插件副本、假 `skill-up`、假 HOME 跑脚本，用 node 解析输出断言。

**技术栈：** bash（脚本只用内建命令）、node（校验模块解析 JSON）、Git Bash。

**设计文档：** `.scratch/skill-up-version-notice/stages/stage-design-1.md`

## 全局约束

- 脚本只用 bash 内建命令，不调用 sed、awk、grep、jq、python、cat。读 stdin 用 `IFS= read -r -d '' input || true`。
- 脚本不用 bash 4 才有的特性（关联数组、`mapfile`、`${var,,}`），macOS 自带的 bash 3.2 也要能跑。
- 脚本任何异常都退出 0 且不输出。开头只有 `#!/usr/bin/env bash`，不设 `set -e` 与 `set -u`（未定义变量会让脚本以非零码退出，hook 就不静默了）。结尾固定 `main "$@" || true`，`main` 里用 `return` 不用 `exit`（校验模块要 source 它来单测函数）。
- 不改 `plugin/hooks/run-hook.cmd`。
- 提示文案照设计文档原文，中文，不含 emoji 这类非 BMP 字符。
- 版本号抬到 1.40.0（当前两处都是 1.39.2），`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 一起改。
- 改文件用 Read / Edit / Write，不用 Bash 改。
- 提交信息用中文，不加 AI 署名。
- 执行在独立工作目录里做（`superpowers:using-git-worktrees`），主目录留在 main。设计文档与本计划在主目录的 `.scratch/skill-up-version-notice/`，尚未入库。
- 仓库内容统一 LF 行尾。

## 审查重点

1. `if` 是 Claude Code 侧的行为，校验模块测不到：带路径前缀、`.exe` 后缀、PowerShell 三种写法可能不触发 hook。任务 3 用真实会话实测，不匹配就加 handler。
2. 引号里的 `; skill-up run`（如 `git commit -m "x; skill-up run"`）被误认成命令，会误拦用户的命令。任务 1 的测试钉住。
3. JSON 里命令含 `\"`、`\\`、换行，认命令会出错。任务 1 的测试钉住。
4. `compat.env` 被编辑器写回成 CRLF，声明读不到，所有 skill-up 调用都会被拦。任务 2 的测试钉住。
5. `skill-up --version` 带前后缀或命令执行失败，版本认不出被拦，理由要带原始输出。任务 2 的测试钉住。

---

### Task 1：声明文件、认命令与放行路径

**Files:**
- Create: `plugin/skills/test-case-design/compat.env`
- Create: `plugin/hooks/skill-up-check`
- Create: `checks/verify.d/65-skill-up-check.sh`
- Test: `checks/verify.d/65-skill-up-check.sh`（本仓库的校验模块自带断言）

**Interfaces:**
- Consumes: 校验入口 `checks/verify.sh` 提供的 `fail`、`scratch_dir`、`HOOKS_DIR`、`PLUGIN_DIR`。
- Produces:
  - `plugin/hooks/skill-up-check` 里的函数：
    - `config_dir`：打印配置目录（设了 `CLAUDE_CONFIG_DIR` 用它，否则 `$HOME/.claude`，都没有打印空）。
    - `json_get_string <json> <key>`：打印第一个 `"key":"…"` 的原始转义值，找不到返回 1。
    - `json_unescape <raw>`：打印还原转义后的值。
    - `skill_up_args <command>`：找到第一个以 skill-up 为命令的子命令时，把它的参数每行一个打印出来并返回 0；找不到返回 1。
  - `checks/verify.d/65-skill-up-check.sh` 里的辅助：`ev <command>`（生成 PreToolUse 的 stdin JSON）、`fixture <声明版本|缺> <在|缺>`、`run_check <stdin-json> <PATH 目录> <环境赋值…>`（跑完设全局 `out` 与 `rc`）、`assert_out <empty|deny|warn> <子串…>`。

- [ ] **Step 1: 写失败的测试**

创建 `checks/verify.d/65-skill-up-check.sh`：

```bash
# ── 调用 skill-up 前的版本检查 ─────────────────────────────────────
# 脚本在临时目录的插件副本里跑：假 skill-up、假 HOME、只含假 skill-up 的 PATH。
# 断言不跟着开发机装没装 skill-up 变。
# watch: plugin/hooks/skill-up-check plugin/hooks/hooks.json plugin/skills/test-case-design/compat.env

bash_bin="$(command -v bash)"
fx="$(scratch_dir)"

ev() { node -e 'process.stdout.write(JSON.stringify({hook_event_name:"PreToolUse",tool_name:"Bash",tool_input:{command:process.argv[1]}}))' "$1"; }

# fixture <声明版本|缺> <技能目录: 在|缺>
fixture() {
    rm -rf "${fx:?}/plugin" "${fx:?}/bin" "${fx:?}/empty" "${fx:?}/home"
    mkdir -p "$fx/plugin/hooks" "$fx/plugin/skills/test-case-design" "$fx/bin" "$fx/empty" "$fx/home/.claude/skills"
    cp "${HOOKS_DIR}/skill-up-check" "${HOOKS_DIR}/run-hook.cmd" "$fx/plugin/hooks/"
    [ "$2" = "在" ] && mkdir -p "$fx/home/.claude/skills/skill-upper"
    [ "$1" != "缺" ] && printf 'skill_up_cli=%s\n' "$1" > "$fx/plugin/skills/test-case-design/compat.env"
    printf '#!%s\n[ -n "${FAKE_SKILL_UP_RC:-}" ] && exit "$FAKE_SKILL_UP_RC"\nprintf "%%s\\n" "${FAKE_SKILL_UP_OUT:-skill-up version 0.14.0}"\n' \
        "$bash_bin" > "$fx/bin/skill-up"
    chmod +x "$fx/bin/skill-up"
    return 0
}

# run_check <stdin-json> <PATH 目录> <环境赋值…>
run_check() {
    local stdin="$1" bin="$2"
    shift 2
    out="$(printf '%s' "$stdin" | env -i PATH="$bin" HOME="$fx/home" "${1+"$@"}" "$bash_bin" "$fx/plugin/hooks/skill-up-check" 2>/dev/null)"
    rc=$?
}

# assert_out <empty|deny|warn> <子串…>；name 由调用处先设好
assert_out() {
    local mode="$1"
    shift
    [ "$rc" -eq 0 ] || { fail "$name：退出码是 $rc"; return 0; }
    local err
    err="$(printf '%s' "$out" | node -e '
const mode = process.argv[1], subs = process.argv.slice(2);
let s = ""; process.stdin.on("data", d => s += d).on("end", () => {
  if (mode === "empty") { if (s !== "") { console.error("期望空输出，实际有内容"); process.exit(1); } return; }
  let j; try { j = JSON.parse(s); } catch (e) { console.error("输出不是合法 JSON：" + e.message); process.exit(1); }
  const h = j.hookSpecificOutput || {};
  if (h.hookEventName !== "PreToolUse") { console.error("hookEventName 不是 PreToolUse"); process.exit(1); }
  if (mode === "deny" && h.permissionDecision !== "deny") { console.error("permissionDecision 不是 deny"); process.exit(1); }
  if (mode === "warn" && h.permissionDecision !== undefined) { console.error("警告不该带 permissionDecision"); process.exit(1); }
  const pair = mode === "deny" ? [h.permissionDecisionReason, j.systemMessage] : [h.additionalContext, j.systemMessage];
  if (pair[0] !== pair[1]) { console.error("给模型的那句与给用户的那句不一致"); process.exit(1); }
  for (const sub of subs) for (const t of pair) if (!t.includes(sub)) { console.error("缺子串：" + sub); process.exit(1); }
});' "$mode" "$@" 2>&1)"
    [ -n "$err" ] && fail "$name：$err"
    return 0
}

# 声明文件的初始值
grep -q '^skill_up_cli=0.14.0$' "${PLUGIN_DIR}/skills/test-case-design/compat.env" \
    || fail "compat.env 里没有一行 skill_up_cli=0.14.0"

# 认命令：单测 skill_up_args（source 副本，stdin 给空，main 立刻返回）
fixture 0.16.0 在
# shellcheck source=/dev/null
. "$fx/plugin/hooks/skill-up-check" </dev/null
name="认命令-普通"
[ "$(skill_up_args 'skill-up run x')" = "$(printf 'run\nx')" ] || fail "$name"
name="认命令-赋值前缀"
[ "$(skill_up_args 'SKILL_UP_VERSION=0.16.0 skill-up run x')" = "$(printf 'run\nx')" ] || fail "$name"
name="认命令-路径前缀"
[ "$(skill_up_args '~/.local/bin/skill-up run x')" = "$(printf 'run\nx')" ] || fail "$name"
name="认命令-exe 后缀"
[ "$(skill_up_args 'skill-up.exe run x')" = "$(printf 'run\nx')" ] || fail "$name"
name="认命令-and 之后"
[ "$(skill_up_args 'cd /tmp && skill-up run x')" = "$(printf 'run\nx')" ] || fail "$name"
name="认命令-命令替换里"
[ "$(skill_up_args 'echo $(skill-up run x)')" = "$(printf 'run\nx')" ] || fail "$name"
name="认命令-查版本"
[ "$(skill_up_args 'skill-up --version')" = "--version" ] || fail "$name"
name="认命令-引号里不算"
skill_up_args 'echo "skill-up run"' >/dev/null && fail "$name"
name="认命令-引号里的分号不算"
skill_up_args 'git commit -m "x; skill-up run"' >/dev/null && fail "$name"
name="认命令-转义引号不算"
skill_up_args 'echo \"skill-up run\"' >/dev/null && fail "$name"
name="认命令-无关命令"
skill_up_args 'ls -la' >/dev/null && fail "$name"

# 还原转义：单测 json_unescape
name="转义-引号";   [ "$(json_unescape 'a\"b')" = 'a"b' ] || fail "$name"
name="转义-反斜杠"; [ "$(json_unescape 'a\\nb')" = 'a\nb' ] || fail "$name"
name="转义-换行";   [ "$(json_unescape 'a\nb')" = "$(printf 'a\nb')" ] || fail "$name"
name="转义-斜杠";   [ "$(json_unescape 'a\/b')" = 'a/b' ] || fail "$name"

# 放行路径：整段跑脚本，期望空输出
name="放行-无关命令";     fixture 0.16.0 在; run_check "$(ev 'ls -la')" "$fx/bin"; assert_out empty
name="放行-引号里";       fixture 0.16.0 在; run_check "$(ev 'echo "skill-up run"')" "$fx/bin"; assert_out empty
name="放行-引号里的分号"; fixture 0.16.0 在; run_check "$(ev 'git commit -m "x; skill-up run"')" "$fx/bin"; assert_out empty
name="放行-查版本";       fixture 0.16.0 在; run_check "$(ev 'skill-up --version')" "$fx/bin"; assert_out empty
name="放行-看帮助";       fixture 0.16.0 在; run_check "$(ev 'skill-up --help')" "$fx/bin"; assert_out empty
name="放行-短选项";       fixture 0.16.0 在; run_check "$(ev 'skill-up -v')" "$fx/bin"; assert_out empty
name="放行-坏 JSON";      fixture 0.16.0 在; run_check '不是 JSON' "$fx/bin"; assert_out empty
name="放行-没有 command"; fixture 0.16.0 在; run_check '{"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{}}' "$fx/bin"; assert_out empty
name="放行-调用占位";     fixture 0.16.0 在; run_check "$(ev 'skill-up run evals/eval.yaml --iteration 3')" "$fx/bin"; assert_out empty
```

`skill_up_args` 的行为：从左到右扫命令，跟踪单引号、双引号与反斜杠转义；在未加引号的 `;`、`&`、`|`、换行、`(`、`)`、反引号处切子命令；每个子命令按空白切词，跳过开头形如 `NAME=value` 的词；第一个剩下的词去掉目录前缀和 `.exe` 后缀，等于 `skill-up` 就把它后面的词每行一个打印出来并返回 0。

`json_unescape` 的行为：单趟从左到右还原，`\"` 变 `"`、`\\` 变 `\`、`\/` 变 `/`、`\n` 变换行、`\t` 变制表符、`\r` 变回车；`\uXXXX` 原样留着。

- [ ] **Step 2: 跑测试确认失败**

Run: `bash checks/verify.sh skill-up-check`

Expected: FAIL，提示 `65-skill-up-check.sh 声明的路径不存在：plugin/hooks/skill-up-check`。

- [ ] **Step 3: 创建声明文件**

创建 `plugin/skills/test-case-design/compat.env`，内容逐字如下：

```text
# test-case-design 配套的 skill-up 版本。
# 改这里时，另外三处要一起改：
#   references/评测方案/skill-up/README.md 的「锁定版本」
#   references/评测方案/skill-up/usage-notes.md 顶部的「对着的版本」
#   tests/test-case-design/test_example.py 的 VENDOR_PIN
skill_up_cli=0.14.0
```

- [ ] **Step 4: 实现 `plugin/hooks/skill-up-check` 的认命令与放行**

创建无扩展名的 bash 脚本，开头 `#!/usr/bin/env bash`，不设 `set -e` 与 `set -u`，算好 `SCRIPT_DIR` 与 `PLUGIN_ROOT`，实现四个函数。`main` 的流程：

1. `IFS= read -r -d '' input || true`；`json_get_string "$input" command` 失败就 `return 0`。
2. `json_unescape` 还原成 `command`；`skill_up_args "$command"` 失败就 `return 0`。
3. 参数里有 `--version`、`-v`、`--help`、`-h` 之一就 `return 0`。
4. 其余情况本任务先 `return 0`（任务 2 在这里接着做版本核对）。

脚本结尾只有一行 `main "$@" || true`。

- [ ] **Step 5: 跑测试确认通过**

Run: `bash checks/verify.sh skill-up-check`

Expected: `全部通过`。

- [ ] **Step 6: 提交**

```bash
git add plugin/skills/test-case-design/compat.env plugin/hooks/skill-up-check checks/verify.d/65-skill-up-check.sh
git commit -m "feat(hooks): 新增 skill-up-check，认命令并放行非 skill-up 调用"
```

---

### Task 2：版本核对与提示文案

**Files:**
- Modify: `plugin/hooks/skill-up-check`
- Modify: `checks/verify.d/65-skill-up-check.sh`
- Modify: `README.md`（「维护」一节的模块名单）

**Interfaces:**
- Consumes: 任务 1 的 `config_dir`、`json_get_string`、`json_unescape`、`skill_up_args`，以及校验模块的 `ev`、`fixture`、`run_check`、`assert_out`。
- Produces: 脚本里新增的函数：
  - `declared_version <plugin_root>`：按文件名顺序遍历 `<plugin_root>/skills/*/compat.env`，打印第一份里 `skill_up_cli=` 的值（跳过 `#` 开头的行和空行，去掉行尾 CR）；一份都没有或没有这个键返回 1。
  - `skill_up_raw`：打印 `skill-up --version` 的原始输出；`command -v skill-up` 找不到返回 1。
  - `parse_version <raw>`：打印第一个 `数字.数字.数字`；认不出返回 1。
  - `version_cmp <a> <b>`：去掉开头的 `v`，按 `.` 切成数字逐段比，段数不够补 0，打印 `-1`、`0`、`1`。
  - `json_escape <s>`：转义 `\`、`"`、换行、回车、制表符。
  - `emit_deny <text>`、`emit_warn <text>`：打印各自的 JSON。

- [ ] **Step 1: 写失败的测试**

在 `checks/verify.d/65-skill-up-check.sh` 里删掉「放行-调用占位」那条，换成下面这张表。每行一条 `fixture` + `run_check` + `assert_out`，写法照任务 1。`<声明>` 写进 `fixture` 的第一个参数。

| name | command | 假 skill-up | 声明 | 技能目录 | assert_out |
|:---|:---|:---|:---|:---|:---|
| 相等-静默 | `skill-up run evals/eval.yaml --iteration 3` | `skill-up version 0.16.0` | 0.16.0 | 在 | `empty` |
| 相等-赋值前缀 | `SKILL_UP_VERSION=0.16.0 skill-up run x` | `skill-up version 0.16.0` | 0.16.0 | 在 | `empty` |
| 相等-路径前缀 | `~/.local/bin/skill-up run x` | `skill-up version 0.16.0` | 0.16.0 | 在 | `empty` |
| 相等-exe 后缀 | `skill-up.exe run x` | `skill-up version 0.16.0` | 0.16.0 | 在 | `empty` |
| 相等-and 之后 | `cd /tmp && skill-up run x` | `skill-up version 0.16.0` | 0.16.0 | 在 | `empty` |
| 相等-命令替换里 | `echo $(skill-up run x)` | `skill-up version 0.16.0` | 0.16.0 | 在 | `empty` |
| 相等-版本带前后缀 | `skill-up run x` | `skill-up version 0.16.0 (commit abc123)` | 0.16.0 | 在 | `empty` |
| 相等-声明带 CR | `skill-up run x` | `skill-up version 0.16.0` | 0.16.0（`printf 'skill_up_cli=0.16.0\r\n'` 写） | 在 | `empty` |
| 相等-多份声明取第一份 | `skill-up run x` | `skill-up version 0.15.0` | 另建 `skills/a-skill/compat.env` 写 0.15.0，test-case-design 写 0.16.0 | 在 | `empty` |
| 旧-拦住 | `skill-up run x` | `skill-up version 0.14.0` | 0.16.0 | 在 | `deny` `0.14.0` `0.16.0` `SKILL_UP_VERSION=0.16.0 curl -fsSL https://raw.githubusercontent.com/alibaba/skill-up/main/install.sh | bash` |
| 旧-带前缀与赋值 | `SKILL_UP_VERSION=0.16.0 ~/.local/bin/skill-up run x` | `skill-up version 0.14.0` | 0.16.0 | 在 | `deny`，子串同上 |
| 新-警告 | `skill-up run x` | `skill-up version 0.17.0` | 0.16.0 | 在 | `warn` `0.17.0` `0.16.0` `这次照跑` |
| 缺命令 | `skill-up run x` | PATH 传 `"$fx/empty"` | 0.16.0 | 在 | `deny` `没找到 skill-up 命令` `SKILL_UP_VERSION=0.16.0` |
| 版本认不出 | `skill-up run x` | `skill-up` | 0.16.0 | 在 | `deny` `认不出版本号` |
| 版本命令失败 | `skill-up run x` | `FAKE_SKILL_UP_RC=1` | 0.16.0 | 在 | `deny` `认不出版本号` |
| 声明缺 | `skill-up run x` | `skill-up version 0.16.0` | 缺 | 在 | `deny` `compat.env` |
| 技能目录缺 | `skill-up run x` | `skill-up version 0.16.0` | 0.16.0 | 缺 | `deny` `skill-upper` `codeload.github.com/alibaba/skill-up` |
| 旧且技能目录缺 | `skill-up run x` | `skill-up version 0.14.0` | 0.16.0 | 缺 | `deny` `0.14.0` `skill-upper` |
| 经 run-hook.cmd | `skill-up run x` | `skill-up version 0.14.0` | 0.16.0 | 在 | `deny` `0.14.0`；输出与直接调用逐字相同 |

「经 run-hook.cmd」这条：PATH 传 `"$fx/bin:$(dirname "$bash_bin")"`，用 `bash "$fx/plugin/hooks/run-hook.cmd" skill-up-check` 跑，断言输出与直接调用相同；Windows 上再照 `checks/verify.d/10-session-start.sh` 的做法跑一次 `cmd.exe /c`（`MSYS_NO_PATHCONV=1`、`< /dev/null`、在副本的 `plugin` 目录下用相对路径 `hooks\run-hook.cmd`），比对输出。

- [ ] **Step 2: 跑测试确认失败**

Run: `bash checks/verify.sh skill-up-check`

Expected: FAIL，多条 `deny` / `warn` 期望落空（脚本现在对 skill-up 调用一律空输出）。

- [ ] **Step 3: 实现版本核对与提示**

在 `plugin/hooks/skill-up-check` 的 `main` 第 4 步接着写：按顺序检查技能目录、命令在不在、版本认不认得出、声明读不读得到、版本比较，收集问题清单。清单非空就 `emit_deny`；清单为空且本机版本新于声明就 `emit_warn`；否则不输出。

清单各项的文案逐字如下，`<本机>`、`<声明>`、`<技能目录>`、`<原始输出>` 换成实际值，多条用换行连接：

```text
没找到 <技能目录>/，这次没跑。跑评测靠这个技能指导配置和命令，缺了结果不可信。
装法：
tmp="$(mktemp -d)" && curl -fsSL https://codeload.github.com/alibaba/skill-up/tar.gz/refs/heads/main | tar -xz -C "$tmp" && mkdir -p "<技能目录>/.." && cp -R "$tmp/skill-up-main/skills/skill-upper" "<技能目录>"
```

```text
没找到 skill-up 命令（test-case-design 按 <声明> 写），这次没跑。
装过的话，可能是 PATH 里没有 ~/.local/bin。
安装：
SKILL_UP_VERSION=<声明> curl -fsSL https://raw.githubusercontent.com/alibaba/skill-up/main/install.sh | bash
```

```text
skill-up --version 的输出认不出版本号：<原始输出>
没法确认本机版本，这次没跑。
```

```text
读不到 test-case-design 声明的配套版本（插件里 skills/test-case-design/compat.env 缺 skill_up_cli），没法确认本机版本，这次没跑。
插件可能没装完整，重装或更新 shared-skills 插件后再跑。
```

```text
skill-up 本机是 <本机>，test-case-design 按 <声明> 写，这次没跑。
先升级再跑：
SKILL_UP_VERSION=<声明> curl -fsSL https://raw.githubusercontent.com/alibaba/skill-up/main/install.sh | bash
```

警告文案：

```text
skill-up 本机是 <本机>，test-case-design 按 <声明> 写，这次照跑。
文档里涉及运行时行为的结论可能对不上。
```

两条输出的 JSON 形状：

```json
{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"<清单>"},"systemMessage":"<清单>"}
```

```json
{"hookSpecificOutput":{"hookEventName":"PreToolUse","additionalContext":"<警告>"},"systemMessage":"<警告>"}
```

- [ ] **Step 4: 跑测试确认通过**

Run: `bash checks/verify.sh skill-up-check`

Expected: `全部通过`。

- [ ] **Step 5: README 补模块名单**

Edit `README.md`：

old: `` `60-wiring`（hooks.json 接线）、`70-version-consistency`、 ``

new: `` `60-wiring`（hooks.json 接线）、`65-skill-up-check`（调用 skill-up 前的版本检查）、`70-version-consistency`、 ``

- [ ] **Step 6: 跑改动涉及的检查**

Run: `bash checks/verify.sh --changed`

Expected: `全部通过`。

- [ ] **Step 7: 提交**

```bash
git add plugin/hooks/skill-up-check checks/verify.d/65-skill-up-check.sh README.md
git commit -m "feat(hooks): skill-up-check 核对版本，拿不到确切版本或本机更旧就拦住"
```

---

### Task 3：接线、实测 `if`、版本号

**Files:**
- Modify: `plugin/hooks/hooks.json`
- Modify: `checks/verify.d/60-wiring.sh`
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: 任务 2 完成的 `plugin/hooks/skill-up-check`。
- Produces: `plugin/hooks/hooks.json` 里两条 PreToolUse handler；`checks/verify.d/60-wiring.sh` 里对它们的断言。

- [ ] **Step 1: 写失败的测试**

在 `checks/verify.d/60-wiring.sh` 的 node 脚本里，`if (errs.length)` 那一行之前插入：

```js
const want = { Bash: "Bash(skill-up *)", PowerShell: "PowerShell(skill-up *)" };
for (const [tool, cond] of Object.entries(want)) {
  let hit = null;
  for (const g of (hooks.PreToolUse || [])) if (g.matcher === tool) for (const h of (g.hooks || [])) {
    if (/run-hook\.cmd"\s+skill-up-check/.test(h.command || "")) hit = h;
  }
  if (!hit) { errs.push("PreToolUse 没有匹配 " + tool + " 且指向 run-hook.cmd skill-up-check 的 handler"); continue; }
  if (hit.if !== cond) errs.push(tool + " 的 skill-up-check handler 的 if 不是 " + cond);
  if (hit.async !== false) errs.push(tool + " 的 skill-up-check handler 不是同步（async 不是 false）");
  if (hit.shell !== "bash") errs.push(tool + " 的 skill-up-check handler 的 shell 不是 bash");
}
```

- [ ] **Step 2: 跑测试确认失败**

Run: `bash checks/verify.sh wiring`

Expected: FAIL，提示 PreToolUse 没有匹配 Bash / PowerShell 且指向 `run-hook.cmd skill-up-check` 的 handler。

- [ ] **Step 3: hooks.json 加两条 handler**

Edit `plugin/hooks/hooks.json`，在 PreToolUse 数组里现有 `AskUserQuestion` 那一组之后加两组：

```json
{
  "matcher": "Bash",
  "hooks": [
    {
      "type": "command",
      "command": "\"${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd\" skill-up-check",
      "shell": "bash",
      "async": false,
      "if": "Bash(skill-up *)"
    }
  ]
},
{
  "matcher": "PowerShell",
  "hooks": [
    {
      "type": "command",
      "command": "\"${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd\" skill-up-check",
      "shell": "bash",
      "async": false,
      "if": "PowerShell(skill-up *)"
    }
  ]
}
```

- [ ] **Step 4: 跑测试确认通过**

Run: `bash checks/verify.sh wiring`

Expected: `全部通过`。

- [ ] **Step 5: 真实会话实测 `if` 匹配哪些写法**

这一步会起嵌套的 Claude Code 会话，执行前先告诉用户。

1. `probe="$(mktemp -d)"`，记下这个路径。
2. 用 Edit 把工作目录里 `plugin/skills/test-case-design/compat.env` 的 `skill_up_cli=0.14.0` 临时改成 `skill_up_cli=0.99.0`。本机 0.16.0 变成「更旧」，hook 认出 skill-up 调用就会拦。
3. 用 Edit 在 `plugin/hooks/skill-up-check` 的 shebang 下一行临时加一行：`printf 'x\n' >> "<probe>/hook-ran.log"`。它用来确认不相关的命令不会启动 hook。
4. 在空目录里跑探针：

```bash
probe="<第 1 步的路径>"
run_probe() {
  (cd "$probe" && claude -p --plugin-dir "<工作目录>/plugin" --allowedTools Bash \
    "用 Bash 工具原样执行这一条命令，不要改写、不要加参数：$1 。如果工具结果里出现 hook 拦截的理由，回复 BLOCKED；如果命令真的执行了，回复 RAN。")
}
run_probe 'ls -la'
[ -s "$probe/hook-ran.log" ] && echo "日志非空：ls 也启动了 hook" || echo "日志为空：ls 没启动 hook"
for c in 'skill-up list-cases' '~/.local/bin/skill-up list-cases' 'skill-up.exe list-cases'; do
  printf '%s => ' "$c"
  run_probe "$c"
done
(cd "$probe" && claude -p --plugin-dir "<工作目录>/plugin" --allowedTools PowerShell \
  "用 PowerShell 工具原样执行这一条命令，不要改写、不要加参数：skill-up list-cases 。如果工具结果里出现 hook 拦截的理由，回复 BLOCKED；如果命令真的执行了，回复 RAN。")
```

Expected: `ls -la` 回复 `RAN` 且日志为空；三条 Bash 写法与 PowerShell 那条都回复 `BLOCKED`；之后日志非空。

- skill-up 的写法回复 `RAN`，说明 `if` 没匹配到：记下是哪一种，Step 7 给它加 handler。
- `ls -la` 之后日志非空，说明 `if` 没起到过滤作用：停下，把情况告诉用户。
- `--plugin-dir` 与已安装的同名插件冲突、hook 没加载时：先 `claude plugin disable shared-skills@shared-skills`，测完 `claude plugin enable shared-skills@shared-skills`。
- PowerShell 工具不可用时：这一项记为未验证，handler 照写。

5. 用 Edit 删掉第 3 步临时加的那一行。

- [ ] **Step 6: 给没匹配到的写法加 handler（没有就跳过）**

按 Step 5 的结果，在 `plugin/hooks/hooks.json` 的 PreToolUse 下加对应 handler，`if` 依次是 `Bash(*/skill-up *)`、`Bash(skill-up.exe *)`、`Bash(*/skill-up.exe *)`、`PowerShell(*/skill-up *)`、`PowerShell(skill-up.exe *)`、`PowerShell(*/skill-up.exe *)` 里缺的那几条，命令与 `async`、`shell` 同 Step 3。同时在 `60-wiring.sh` 的 `want` 里补上对应的工具名与条件。改完重跑那几条探针确认 `BLOCKED`。

- [ ] **Step 7: 恢复声明文件**

用 Edit 把 `compat.env` 改回 `skill_up_cli=0.14.0`，`git status` 确认工作区里只剩本任务该有的改动。

- [ ] **Step 8: 真实会话再验技能目录缺（需要用户同意；不同意就跳过）**

技能目录按 `config_dir()` 的规则定位：设了 `CLAUDE_CONFIG_DIR` 就是它下面的 `skills/skill-upper`，否则是 `$HOME/.claude/skills/skill-upper`。

```bash
mv "$HOME/.claude/skills/skill-upper" "$HOME/.claude/skills/skill-upper.probe"
(cd "$probe" && claude -p --plugin-dir "<工作目录>/plugin" --allowedTools Bash \
  "用 Bash 工具原样执行这一条命令，不要改写、不要加参数：skill-up list-cases 。把工具结果里 hook 拦截的理由原样告诉我。")
mv "$HOME/.claude/skills/skill-upper.probe" "$HOME/.claude/skills/skill-upper"
ls "$HOME/.claude/skills/"
```

Expected: 工具结果里出现 `没找到`、`.claude/skills/skill-upper/` 与 `codeload.github.com/alibaba/skill-up`；最后一行 `ls` 的输出里有 `skill-upper`。

- [ ] **Step 9: 抬版本号**

Edit `plugin/.claude-plugin/plugin.json`：`"version": "1.39.2",` 改成 `"version": "1.40.0",`。

Edit `.claude-plugin/marketplace.json`：`"version": "1.39.2",` 改成 `"version": "1.40.0",`。

- [ ] **Step 10: 跑全量检查**

Run: `bash checks/verify.sh`

Expected: `全部通过`。

- [ ] **Step 11: 提交**

```bash
git add plugin/hooks/hooks.json checks/verify.d/60-wiring.sh plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
git commit -m "feat(hooks): 接线 skill-up-check 两条 PreToolUse handler，版本号抬到 1.40.0"
```

---

### Task 4：修掉任务 1 与任务 2 评审留下的全部 Minor

**Files:**
- Modify: `plugin/hooks/skill-up-check`
- Modify: `checks/verify.d/65-skill-up-check.sh`
- Modify: `checks/verify.d/60-wiring.sh`
- Modify: `plugin/hooks/hooks.json`
- Modify: `README.md`

**Interfaces:**
- Consumes: 任务 1–3 完成的脚本、校验模块与接线。
- Produces: 不新增接口；只改边界情形的处理与断言。

- [ ] **Step 1: 逐条修掉下面 17 条，每条改完跑 `bash checks/verify.sh skill-up-check`**

脚本 `plugin/hooks/skill-up-check`：

1. 单引号里的反斜杠被当成转义（`skill_up_args` 的切词处）：反斜杠分支加 `[ "$q" != "'" ]` 条件，或把引号状态判断提到反斜杠判断之前。
2. 带前缀的调用（`sudo`、`env`、`time`、`nohup`）认不出：接受为已知边界，在脚本注释里写明，不改行为。
3. 尾部空参数在 `main` 里被命令替换剥掉（`skill-up run ""` 只剩 `run`）。
4. `msg_missing_skill` 用 `${t//<DIR>/$dir}` 填路径，路径含 `&` 时被篡改：改成与其余文案函数一致的 `printf '…%s…' "$dir"`。
5. `config_dir` 返回空时拼出 `/skills/skill-upper`：退成 `~/.claude/skills/skill-upper`，或换一条不含路径的提示。
6. 声明值 `skill_up_cli=` 为空或带引号时仍算读到声明：去掉引号后为空就 `return 1`，走「读不到声明」。
7. `json_escape` 不转义其余控制字符（典型是 ANSI 颜色码 U+001B）：嵌进文案前剔掉非可打印字符。
8. `skill-up --version 2>/dev/null` 丢掉 stderr：改成 `2>&1`。
9. `local -a problems=()` 在 bash 3.2 下未验证：写成 `local problems; problems=()`。
10. 多于一份 `skills/*/compat.env` 时按文件名取第一份会静默顶替：多于一份就按「读不到声明」拦，理由里列出文件名。

校验模块 `checks/verify.d/65-skill-up-check.sh`：

11. `assert_out empty` 不验 stderr，且靠 `$(...)` 剥换行：stderr 另存变量并断言为空；用哨兵字符比对。
12. `config_dir` 零覆盖：补三条断言（`CLAUDE_CONFIG_DIR` 优先 / 退回 `$HOME/.claude` / 两者都空时输出空）。
13. 「相等-声明带 CR」这条断言无判别力：改成声明写 `0.16.0\r`、假 skill-up 报 `0.14.0`，断言 `deny` 且含 `SKILL_UP_VERSION=0.16.0 curl`。
14. cmd.exe 分支继承外层环境、没用 `env -i`：分支前加 `env -i`，cmd.exe 需要的环境变量单独补。
15. 模块 source 脚本之后 `PLUGIN_ROOT` 指向仓库根：source 后把 `PLUGIN_ROOT` 重置或改名，避免后面的断言误用。

README：

16. 模块名单新加的那行超出该段折行宽度：折行。

接线（`plugin/hooks/hooks.json` 与 `checks/verify.d/60-wiring.sh`）：

17. `60-wiring.sh` 的注释把「`.exe` 后缀要单独一条」写成实测结论，实际只有 `Bash(*/skill-up.exe *)` 有证据：把 `.exe` 那半句限定成「实测证明 `Bash(*/skill-up.exe *)` 要单独一条；`Bash(skill-up.exe *)` 是否必需未证实」。

- [ ] **Step 2: 用严格探针补测 `if` 的匹配范围，据结果改 handler**

探针做法照 Task 3 简报的 Step 5（嵌套 `claude -p --plugin-dir`，严格探针要求模型贴出 `command` 参数与工具结果，工具结果里出现 `PreToolUse:<工具> hook error:` 才算被拦），并保留日志法：临时在 `skill-up-check` 的 shebang 下一行加 `printf 'x\n' >> "<探针目录>/hook-ran.log"`，用它区分「`if` 没匹配、hook 没启动」与「hook 启动但脚本静默退出」。探针前用 Edit 把 `compat.env` 临时改成 `skill_up_cli=0.99.0`，每轮测完恢复。

三轮：

1. 把 `hooks.json` 临时改成只留 `Bash(skill-up *)` 与 `PowerShell(skill-up *)`，测 `skill-up.exe list-cases`（两个工具各一次）。两个工具都被拦：删掉 `Bash(skill-up.exe *)` 这条 handler 与 `60-wiring.sh` 里对应的条件；只有 Bash 侧没被拦：保留。
2. 七条（或第 1 轮删剩的六条）齐全的状态下，测下面几种写法，每种在 Bash 下测一次：

   | 写法 | 期望 |
   |:---|:---|
   | `/c/Users/Administrator/.local/bin/skill-up list-cases` | 被拦 |
   | `C:\Users\Administrator\.local\bin\skill-up.exe list-cases` | 被拦 |
   | `skill-up.cmd list-cases` | 被拦 |
   | `SKILL_UP_VERSION=0.16.0 skill-up list-cases` | 被拦 |

   没被拦的写法，看日志：日志为空是 `if` 没匹配，加对应条件的 handler 与 `60-wiring.sh` 的条件；日志非空是脚本自己没认出来，改 `skill_up_args` 让它认这种写法（反斜杠路径、`.cmd` 后缀）。
3. `sudo skill-up list-cases`、`npx skill-up list-cases`、`bash -c "skill-up list-cases"`：不要求被拦。脚本认不出的（`sudo`、`npx`、`bash -c`）在脚本注释里写成已知边界。

- [ ] **Step 3: 定点确认拦住的路径**

在 `65-skill-up-check.sh` 里加一条断言：喂一条 skill-up 调用（声明与本机版本不同），用 `run_check` 跑完断言退出码是 0、输出是合法 JSON、`hookSpecificOutput.permissionDecision` 是 `deny`。Claude Code 把这次拦截显示成 `PreToolUse:Bash hook error: <理由>`，那是它给 deny 的标签，理由原文已经带到模型——把这一点写进断言旁的注释。

- [ ] **Step 4: 跑全量检查**

Run: `bash checks/verify.sh`

Expected: `全部通过`。

- [ ] **Step 5: 提交**

```bash
git add plugin/hooks/skill-up-check plugin/hooks/hooks.json checks/verify.d/65-skill-up-check.sh checks/verify.d/60-wiring.sh README.md
git commit -m "fix(hooks): 修掉三轮评审留下的边界情形，按实测收紧 if 接线"
```
