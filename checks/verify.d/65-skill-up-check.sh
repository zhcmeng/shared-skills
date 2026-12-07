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
# 环境赋值那串不能带外层引号：带了就展开成一个空参数（${1+word} 在 $1 未设时替换成空串），
# env 把空参数当成命令名，一个环境赋值都不传时退出码是 127。不带外层引号才是 0 个参数，
# 赋值里有空格和通配符时照样原样穿过。
run_check() {
    local stdin="$1" bin="$2"
    shift 2
    out="$(printf '%s' "$stdin" | env -i PATH="$bin" HOME="$fx/home" ${1+"$@"} "$bash_bin" "$fx/plugin/hooks/skill-up-check" 2>/dev/null)"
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
name="认命令-双引号里的参数不切"
[ "$(skill_up_args 'skill-up run --note "x -v y"')" = "$(printf 'run\n--note\nx -v y')" ] || fail "$name"
name="认命令-单引号里的参数不切"
[ "$(skill_up_args "skill-up run --note 'a  b'")" = "$(printf 'run\n--note\na  b')" ] || fail "$name"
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
