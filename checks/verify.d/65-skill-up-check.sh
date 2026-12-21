# ── 调用 skill-up 前的版本检查 ─────────────────────────────────────
# 脚本在临时目录的插件副本里跑：假 skill-up、假 HOME、只含假 skill-up 的 PATH。
# 声明写在假 HOME 的 .claude/skills/skill-upper/compat.env；CLAUDE_CONFIG_DIR 的用例另放一份。
# 断言不跟着开发机装没装 skill-up 变。
# watch: plugin/hooks/skill-up-check plugin/hooks/hooks.json plugin/hooks/run-hook.cmd checks/verify.d/65-skill-up-check.sh checks/module-env.sh

_mod_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${_mod_dir}/../module-env.sh"
init_env

bash_bin="$(command -v bash)"
fx="$(scratch_dir)"
# worker 组各用自己的组目录；顶层目录留给主 shell 的串行块
fx_base="$fx"

ev() { node -e 'process.stdout.write(JSON.stringify({hook_event_name:"PreToolUse",tool_name:"Bash",tool_input:{command:process.argv[1]}}))' "$1"; }

# fixture <声明版本|缺> <技能目录: 在|缺>
fixture() {
    rm -rf "${fx:?}/plugin" "${fx:?}/bin" "${fx:?}/empty" "${fx:?}/home" "${fx:?}/config"
    mkdir -p "$fx/plugin/hooks" "$fx/bin" "$fx/empty" "$fx/home/.claude/skills"
    cp "${HOOKS_DIR}/skill-up-check" "${HOOKS_DIR}/run-hook.cmd" "$fx/plugin/hooks/"
    if [ "$2" = "在" ]; then
        mkdir -p "$fx/home/.claude/skills/skill-upper"
        [ "$1" != "缺" ] && printf 'skill_up_cli=%s\n' "$1" > "$fx/home/.claude/skills/skill-upper/compat.env"
    fi
    # FAKE_SKILL_UP_TO_STDERR=1：把版本写到 stderr（有的 CLI 就是这么输出的）
    printf '#!%s\n[ -n "${FAKE_SKILL_UP_RC:-}" ] && exit "$FAKE_SKILL_UP_RC"\n[ "${FAKE_SKILL_UP_TO_STDERR:-}" = 1 ] && exec 1>&2\nprintf "%%s\\n" "${FAKE_SKILL_UP_OUT:-skill-up version 0.14.0}"\n' \
        "$bash_bin" > "$fx/bin/skill-up"
    chmod +x "$fx/bin/skill-up"
    return 0
}

# _capture <stdin-json> <命令…>：跑一条命令，把结果拆成三份存进模块变量——
#   out：stdout，尾部的换行原样留着。$( ) 会把尾部换行全删掉，hook 只吐一个换行也会被
#        当成「空输出」，所以在命令替换里补一个哨兵 x 再剥掉；
#   err：stderr，原样读进来（read -d '' 读到 EOF 才停），assert_out 一并断言它是空的——
#        hook 往 stderr 写东西同样会污染会话；
#   rc ：退出码。管道里取不到（$( ) 里 $? 已经是哨兵 printf 的了），写进文件再读。
_capture() {
    local stdin="$1"
    shift
    out="$(printf '%s' "$stdin" | "$@" 2>"$fx/stderr.txt"; printf '%s\n' "$?" >"$fx/rc.txt"; printf 'x')"
    rc="$(<"$fx/rc.txt")"
    out="${out%x}"
    err=''
    IFS= read -r -d '' err <"$fx/stderr.txt" || true
}

# run_check <stdin-json> <PATH 目录> <环境赋值…>
# 环境赋值那串不能带外层引号：带了就展开成一个空参数（${1+word} 在 $1 未设时替换成空串），
# env 把空参数当成命令名，一个环境赋值都不传时退出码是 127。不带外层引号才是 0 个参数，
# 赋值里有空格和通配符时照样原样穿过。
run_check() {
    local stdin="$1" bin="$2"
    shift 2
    _capture "$stdin" env -i PATH="$bin" HOME="$fx/home" ${1+"$@"} "$bash_bin" "$fx/plugin/hooks/skill-up-check"
}

# run_wrapped <stdin-json> <PATH 目录> <环境赋值…>：经 run-hook.cmd 的 bash 分支调脚本。
# 与 run_check 的差别只在命令：run-hook.cmd 会再 exec 一次 bash 找脚本，所以 PATH 里
# 得带上 bash 所在的目录。
run_wrapped() {
    local stdin="$1" bin="$2"
    shift 2
    _capture "$stdin" env -i PATH="$bin" HOME="$fx/home" ${1+"$@"} "$bash_bin" "$fx/plugin/hooks/run-hook.cmd" skill-up-check
}

# assert_out <empty|deny|warn> <子串…>；name 由调用处先设好
assert_out() {
    local mode="$1"
    shift
    [ "$rc" -eq 0 ] || { fail "$name：退出码是 $rc"; return 0; }
    [ -z "$err" ] || { fail "$name：stderr 不该有内容，实际是「${err}」"; return 0; }
    local node_err
    node_err="$(printf '%s' "$out" | node -e '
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
    [ -n "$node_err" ] && fail "$name：$node_err"
    return 0
}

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
name="认命令-cmd 后缀"
[ "$(skill_up_args 'skill-up.cmd run x')" = "$(printf 'run\nx')" ] || fail "$name"
# Windows 反斜杠路径：反斜杠后面跟的是普通字符时不当转义，路径里的反斜杠得留着
name="认命令-反斜杠路径"
[ "$(skill_up_args 'C:\Users\Administrator\.local\bin\skill-up.exe run x')" = "$(printf 'run\nx')" ] || fail "$name"
name="认命令-反斜杠路径无后缀"
[ "$(skill_up_args 'C:\Users\Administrator\.local\bin\skill-up run x')" = "$(printf 'run\nx')" ] || fail "$name"
name="认命令-双引号里的反斜杠路径"
[ "$(skill_up_args '"C:\Users\Administrator\.local\bin\skill-up.exe" run x')" = "$(printf 'run\nx')" ] || fail "$name"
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
name="认命令-单引号里的反斜杠不转义"
[ "$(skill_up_args "skill-up run --note 'a\\' --flag")" = "$(printf 'run\n--note\na\\\n--flag')" ] || fail "$name"
# 同一条命令带上 --version：单引号里的反斜杠不转义时，'a\' 收尾后 --version 是独立的一个参数；
# 把它当转义的话，--version 会被吞进 --note 的值里，sub_args 的输出就成了
# `a\' --version` 一个词。这条原本整段跑脚本、期望放行；纯查询改成「第一个参数是开关」之后，
# 这条命令的第一个参数是 run，放行那一侧再也验不出切词对不对，改成直接钉切词结果。
name="认命令-单引号里的反斜杠不转义（带 --version）"
[ "$(skill_up_args "skill-up run --note 'a\\' --version")" = "$(printf 'run\n--note\na\\\n--version')" ] || fail "$name"
# 尾部空参数：$( ) 会把尾部换行删掉，所以两边都补一个哨兵 x 再比
name="认命令-尾部空参数"
[ "$(skill_up_args 'skill-up run ""'; printf x)" = "$(printf 'run\n\nx')" ] || fail "$name"
name="认命令-引号里不算"
skill_up_args 'echo "skill-up run"' >/dev/null && fail "$name"
name="认命令-引号里的分号不算"
skill_up_args 'git commit -m "x; skill-up run"' >/dev/null && fail "$name"
name="认命令-转义引号不算"
skill_up_args 'echo \"skill-up run\"' >/dev/null && fail "$name"
name="认命令-无关命令"
skill_up_args 'ls -la' >/dev/null && fail "$name"

# 已知边界（不要求认出来）：命令名前面挂了别的东西时，sub_args 只看第一个词。
# 钉住现状，免得以后有人改切词规则时悄悄把这条边界挪了位置。
for _edge in 'sudo skill-up run x' 'env skill-up run x' 'time skill-up run x' \
             'nohup skill-up run x' 'npx skill-up run x' 'bash -c "skill-up run x"'; do
    name="已知边界-${_edge%% *}"
    skill_up_args "$_edge" >/dev/null && fail "$name"
done
unset _edge

# main 里取参数用的是 $( )：它会把尾部的换行删掉，skill-up run "" 的最后一个空参数就没了。
# 这个差别在放行还是拦住上看不出来（空参数不是开关），所以只能钉住实现：
# main 必须在命令替换里补一个哨兵，再把它剥掉。
# 这一条是回归标记，钉的是源码里那行字、不是行为——行为由上面「认命令-尾部空参数」那条
# 直接单测 skill_up_args 的输出来保证。
name="main-尾部空参数不丢"
grep -q 'skill_up_args "$cmd" && printf x' "${HOOKS_DIR}/skill-up-check" || fail "$name"

# config_dir：CLAUDE_CONFIG_DIR 优先 → 退回 $HOME/.claude → 两者都空则输出空。
# 赋值放在子 shell 里：直接写 CLAUDE_CONFIG_DIR=… config_dir 会把赋值留在模块的 shell 里。
name="config_dir-优先 CLAUDE_CONFIG_DIR"
[ "$( (CLAUDE_CONFIG_DIR=/x/config HOME=/x/home; config_dir) )" = "/x/config" ] || fail "$name"
name="config_dir-退回 HOME"
[ "$( (CLAUDE_CONFIG_DIR= HOME=/x/home; config_dir) )" = "/x/home/.claude" ] || fail "$name"
name="config_dir-两者都空"
[ -z "$( (CLAUDE_CONFIG_DIR= HOME=; config_dir) )" ] || fail "$name"

# 还原转义：单测 json_unescape
name="转义-引号";   [ "$(json_unescape 'a\"b')" = 'a"b' ] || fail "$name"
name="转义-反斜杠"; [ "$(json_unescape 'a\\nb')" = 'a\nb' ] || fail "$name"
name="转义-换行";   [ "$(json_unescape 'a\nb')" = "$(printf 'a\nb')" ] || fail "$name"
name="转义-斜杠";   [ "$(json_unescape 'a\/b')" = 'a/b' ] || fail "$name"

# ── 三组整段跑脚本的断言 ──────────────────────────────────────────
# 慢的全在跑脚本，分三组并行子 shell：各用独立的组目录与失败数文件，主 shell 汇总。
worker_a() {
    fx="$fx_base/a"; mkdir -p "$fx"; fails=0

# 放行路径：整段跑脚本，期望空输出
name="放行-无关命令";     fixture 0.16.0 在; run_check "$(ev 'ls -la')" "$fx/bin"; assert_out empty
name="放行-引号里";       fixture 0.16.0 在; run_check "$(ev 'echo "skill-up run"')" "$fx/bin"; assert_out empty
name="放行-引号里的分号"; fixture 0.16.0 在; run_check "$(ev 'git commit -m "x; skill-up run"')" "$fx/bin"; assert_out empty
name="放行-查版本";       fixture 0.16.0 在; run_check "$(ev 'skill-up --version')" "$fx/bin"; assert_out empty
name="放行-看帮助";       fixture 0.16.0 在; run_check "$(ev 'skill-up --help')" "$fx/bin"; assert_out empty
name="放行-短选项";       fixture 0.16.0 在; run_check "$(ev 'skill-up -v')" "$fx/bin"; assert_out empty
name="放行-坏 JSON";      fixture 0.16.0 在; run_check '不是 JSON' "$fx/bin"; assert_out empty
name="放行-没有 command"; fixture 0.16.0 在; run_check '{"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{}}' "$fx/bin"; assert_out empty

# 多子命令：一条命令里先查版本再跑评测，版本核对不能被跳过
# （查完版本确认能用、紧接着跑评测，这么写是常见做法——版本核对别被前面的查询带过去）。
# 纯查询只认「这个子命令的第一个参数是开关」：开关出现在 --note 的值里、第二个参数上、
# 或者注释里，这个子命令都是跑评测，版本照样要核对。
name="多子命令-先查版本再跑评测"; fixture 0.16.0 在; run_check "$(ev 'skill-up --version && skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
name="多子命令-先跑评测再查版本"; fixture 0.16.0 在; run_check "$(ev 'skill-up run x && skill-up --version')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
name="多子命令-全是查询";         fixture 0.16.0 在; run_check "$(ev 'skill-up --version; skill-up --help')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out empty
name="多子命令-单条查询";         fixture 0.16.0 在; run_check "$(ev 'skill-up --version')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out empty
name="多子命令-单条跑评测";       fixture 0.16.0 在; run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
name="开关在参数值里";            fixture 0.16.0 在; run_check "$(ev 'skill-up run --note "--version"')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
name="开关在第二个参数";          fixture 0.16.0 在; run_check "$(ev 'skill-up run evals/eval.yaml --tag -v')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
name="开关在注释里";              fixture 0.16.0 在; run_check "$(ev 'skill-up run x # --version')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0

# 注释吞掉的是这一行的剩余部分，注释里的 ; & | 不再切子命令：
# `skill-up --version # 备注; skill-up run x` 在 shell 里只跑查版本，不该被当成跑评测拦住。
name="注释里的分号不算子命令";    fixture 0.16.0 在; run_check "$(ev 'skill-up --version # 备注; skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out empty
# 同一行没有注释时，分号照旧切子命令，后半段跑评测照样核对版本。
name="分号后跑评测";              fixture 0.16.0 在; run_check "$(ev 'skill-up --version; skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
# 注释只吞到行尾：下一行照旧切子命令，多行命令里第二行的 skill-up 照样核对版本。
name="注释换行后照旧切";          fixture 0.16.0 在; run_check "$(ev "$(printf 'skill-up --version # 备注\nskill-up run x')")" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0

# 裸 skill-up 不带任何参数：它只打印帮助，不是跑评测，不该拦住。
name="裸调用-空输出";             fixture 0.16.0 在; run_check "$(ev 'skill-up')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out empty
# 但一条命令里前面是裸调用、后面跑评测，版本照样要核对。
name="裸调用-后面接着跑评测";     fixture 0.16.0 在; run_check "$(ev 'skill-up && skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
# 带一个空参数不是裸调用：参数在，只是不为空。
name="裸调用-空参数不算";          fixture 0.16.0 在; run_check "$(ev 'skill-up ""')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0

# 命令替换的输出就是 skill-up 的参数：裸调用后面紧跟反引号或 $( 时，它跑的不是查询。
name="命令替换算参数-反引号";      fixture 0.16.0 在; run_check "$(ev 'skill-up `echo run`')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
name="命令替换算参数-反引号查版本"; fixture 0.16.0 在; run_check "$(ev 'skill-up `echo --version`')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
name="命令替换算参数-美元括号";    fixture 0.16.0 在; run_check "$(ev 'skill-up $(echo run)')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0

# # 只有在词首才是注释。紧贴反引号、$( ) 的右括号、闭合引号之后的 # 是词的一部分，
# 后面的 skill-up 照旧执行；真实 shell 实测这几条都执行了 skill-up。
name="紧贴反引号的井号不算注释";   fixture 0.16.0 在; run_check "$(ev 'echo `date`#x; skill-up run y')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
name="紧贴右括号的井号不算注释";   fixture 0.16.0 在; run_check "$(ev 'echo $(date)#x; skill-up run y')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
name="紧贴闭合引号的井号不算注释"; fixture 0.16.0 在; run_check "$(ev 'echo "a"#x; skill-up run y')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
name="词中的井号不算注释";          fixture 0.16.0 在; run_check "$(ev 'skill-up run a#b; skill-up run y')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny 0.14.0
# 词首的 # 是注释，注释吞掉行尾：后面的 skill-up 根本不会执行，不该拦。
# 真实 shell 实测这两条都不执行 skill-up。
name="词首的井号是注释";            fixture 0.16.0 在; run_check "$(ev 'echo a #x; skill-up run y')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out empty
name="分组后的井号是注释";          fixture 0.16.0 在; run_check "$(ev '(true)#x; skill-up run y')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out empty
    printf '%s\n' "$fails" > "$fx_base/a.fails"
}

worker_b() {
    fx="$fx_base/b"; mkdir -p "$fx"; fails=0

# 版本核对：整段跑脚本，期望空输出 / deny / warn
name="相等-静默";         fixture 0.16.0 在; run_check "$(ev 'skill-up run evals/eval.yaml --iteration 3')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out empty
name="相等-赋值前缀";     fixture 0.16.0 在; run_check "$(ev 'SKILL_UP_VERSION=0.16.0 skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out empty
name="相等-路径前缀";     fixture 0.16.0 在; run_check "$(ev '~/.local/bin/skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out empty
name="相等-exe 后缀";     fixture 0.16.0 在; run_check "$(ev 'skill-up.exe run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out empty
name="相等-and 之后";     fixture 0.16.0 在; run_check "$(ev 'cd /tmp && skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out empty
name="相等-命令替换里";   fixture 0.16.0 在; run_check "$(ev 'echo $(skill-up run x)')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out empty
name="相等-版本带前后缀"; fixture 0.16.0 在; run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0 (commit abc123)'; assert_out empty

# 声明文件带 CR 行尾（Windows 编辑器写回的）：值要去掉行尾的 \r，否则版本号认不出。
# 判别力在「拦住」这一侧：声明 0.16.0\r、本机报 0.14.0，不去掉 CR 的话理由里是
# 「SKILL_UP_VERSION=0.16.0\r curl」，下面那个子串就对不上。原来的「相等-静默」写法
# 两种情况都过，等于没验。
name="声明带 CR-拦住"
fixture 0.16.0 在
printf 'skill_up_cli=0.16.0\r\n' > "$fx/home/.claude/skills/skill-upper/compat.env"
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'
assert_out deny 0.14.0 0.16.0 'SKILL_UP_VERSION=0.16.0 curl'

# 声明值外面带成对引号：去掉引号后照合法值用，不按「格式不对」拦。
name="声明带双引号-拦住"
fixture 0.16.0 在
printf 'skill_up_cli="0.16.0"\n' > "$fx/home/.claude/skills/skill-upper/compat.env"
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'
assert_out deny 0.14.0 0.16.0 'SKILL_UP_VERSION=0.16.0 curl'

name="声明带单引号-拦住"
fixture 0.16.0 在
printf "skill_up_cli='0.16.0'\n" > "$fx/home/.claude/skills/skill-upper/compat.env"
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'
assert_out deny 0.14.0 0.16.0 'SKILL_UP_VERSION=0.16.0 curl'

# 声明格式不对：值不是三段数字，按「声明格式不对」拦，文案点名 compat.env 与合法形式，不嵌原始值。
name="声明格式不对-字母";       fixture abc 在;      run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out deny compat.env 数字.数字.数字
case "$out" in *abc*) fail "$name：文案里嵌了原始值" ;; esac
name="声明格式不对-两段";       fixture 0.16 在;     run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out deny compat.env 数字.数字.数字
case "$out" in *0.16*) fail "$name：文案里嵌了原始值" ;; esac
name="声明格式不对-带 v 前缀";  fixture v0.16.0 在;  run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out deny compat.env 数字.数字.数字
case "$out" in *v0.16*) fail "$name：文案里嵌了原始值" ;; esac

# 声明值是空的、或者只是引号：去掉引号后为空，按「读不到声明」拦。
# 本机版本与假声明值相等，声明要是被当成读到了，这两条就一声不吭地放过去了。
name="声明为空-拦住"
fixture 0.16.0 在
printf 'skill_up_cli=\n' > "$fx/home/.claude/skills/skill-upper/compat.env"
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'
assert_out deny 读不到 compat.env

name="声明只有引号-拦住"
fixture 0.16.0 在
printf 'skill_up_cli=""\n' > "$fx/home/.claude/skills/skill-upper/compat.env"
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'
assert_out deny 读不到 compat.env

name="旧-拦住"
fixture 0.16.0 在
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'
assert_out deny 0.14.0 0.16.0 'SKILL_UP_VERSION=0.16.0 curl -fsSL https://raw.githubusercontent.com/alibaba/skill-up/main/install.sh | bash'

name="旧-带前缀与赋值"
fixture 0.16.0 在
run_check "$(ev 'SKILL_UP_VERSION=0.16.0 ~/.local/bin/skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'
assert_out deny 0.14.0 0.16.0 'SKILL_UP_VERSION=0.16.0 curl -fsSL https://raw.githubusercontent.com/alibaba/skill-up/main/install.sh | bash'

name="新-警告";       fixture 0.16.0 在; run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.17.0'; assert_out warn 0.17.0 0.16.0 这次照跑
name="缺命令";       fixture 0.16.0 在; run_check "$(ev 'skill-up run x')" "$fx/empty"; assert_out deny 没找到 skill-up 命令 SKILL_UP_VERSION=0.16.0
# 声明读不到、命令也找不到：两者同时成立时给不出版本号。
# 这时不能照抄那条带版本的安装命令——SKILL_UP_VERSION= 空着，后面直接跟 curl，
# 安装脚本会装最新版，与 test-case-design 声明的配套版本对不上。
name="缺命令且声明缺"
fixture 缺 在
run_check "$(ev 'skill-up run x')" "$fx/empty"
assert_out deny 没找到 skill-up 命令
case "$out" in
    *'SKILL_UP_VERSION= curl'*) fail "$name：理由里出现了空版本的安装命令" ;;
esac
name="版本认不出";   fixture 0.16.0 在; run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT=skill-up; assert_out deny 认不出版本号
name="版本命令失败"; fixture 0.16.0 在; run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_RC=1; assert_out deny 认不出版本号
name="声明缺";       fixture 缺 在;     run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out deny compat.env
name="技能目录缺";   fixture 0.16.0 缺; run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out deny skill-upper codeload.github.com/alibaba/skill-up
case "$out" in
    *读不到*) fail "$name：技能目录缺时不该再报读不到声明" ;;
esac
name="旧且技能目录缺"; fixture 0.16.0 缺; run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'; assert_out deny skill-upper codeload.github.com/alibaba/skill-up

# 原始输出整段嵌进文案里没有长度上限：CLI 崩了吐几百行堆栈时，理由会没法读。
# 截到前 200 个字符——理由里不该出现第 201 个字符起的那一串。
name="版本输出过长-截断"
fixture 0.16.0 在
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT="$(node -e 'process.stdout.write("x".repeat(300))')"
assert_out deny 认不出版本号
case "$out" in
    *"$(node -e 'process.stdout.write("x".repeat(201))')"*) fail "$name：原始输出没截到 200 个字符" ;;
esac

# 版本写在 stderr：有的 CLI 就是这么输出的，不能把 stderr 丢掉当成「认不出版本号」。
name="版本写在 stderr-拦住"
fixture 0.16.0 在
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_TO_STDERR=1 FAKE_SKILL_UP_OUT='skill-up version 0.14.0'
assert_out deny 0.14.0 0.16.0

# 版本输出带 ANSI 颜色码：ESC 这类控制字符直接嵌进 JSON 会让输出不是合法 JSON，
# 嵌进文案前得剔掉。
name="版本输出带 ANSI 颜色码-拦住"
fixture 0.16.0 在
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT="$(printf '\033[31mskill-up\033[0m')"
assert_out deny 认不出版本号
    printf '%s\n' "$fails" > "$fx_base/b.fails"
}

worker_c() {
    fx="$fx_base/c"; mkdir -p "$fx"; fails=0

# 技能目录路径里带 &：文案是拼出来的，& 在 bash 的 ${t//<DIR>/$dir} 里是「匹配到的文本」。
name="技能目录路径含 &-拦住"
fixture 0.16.0 缺
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0' "CLAUDE_CONFIG_DIR=$fx/home/a&b"
assert_out deny "mkdir -p \"$fx/home/a&b/skills/skill-upper/..\""

# 配置目录拿不到（CLAUDE_CONFIG_DIR 与 HOME 都空）：拼出来的 /skills/skill-upper 没有意义，
# 退成字面路径 ~/.claude/skills/skill-upper，文案里也用它。
name="配置目录为空-拦住"
fixture 0.16.0 在
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0' HOME=
assert_out deny '~/.claude/skills/skill-upper'

# 声明在 CLAUDE_CONFIG_DIR 下：优先于 HOME 下的声明（HOME 下放 0.15.0 作对照）。
name="CLAUDE_CONFIG_DIR-放行"
fixture 0.15.0 在
mkdir -p "$fx/config/skills/skill-upper"
printf 'skill_up_cli=0.16.0\n' > "$fx/config/skills/skill-upper/compat.env"
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0' "CLAUDE_CONFIG_DIR=$fx/config"
assert_out empty

name="CLAUDE_CONFIG_DIR-版本旧"
fixture 0.15.0 在
mkdir -p "$fx/config/skills/skill-upper"
printf 'skill_up_cli=0.16.0\n' > "$fx/config/skills/skill-upper/compat.env"
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0' "CLAUDE_CONFIG_DIR=$fx/config"
assert_out deny 0.14.0 0.16.0

# CLAUDE_CONFIG_DIR 下没有 skill-upper：报那里的安装提示，不退回 HOME 下那份。
# 断言路径的相对部分：`$fx` 开头的路径经 node 时会被 MSYS 改写成盘符形式，对不上 hook 的输出；
# 退回 HOME 的话输出里是 home/.claude/skills/skill-upper，不含 config/skills/skill-upper。
name="CLAUDE_CONFIG_DIR-技能目录缺"
fixture 0.16.0 在
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0' "CLAUDE_CONFIG_DIR=$fx/config"
assert_out deny config/skills/skill-upper skill-upper

# 拦住这条路径的形状：退出码 0、输出是合法 JSON、hookSpecificOutput.permissionDecision 是 deny。
# Claude Code 把这次拦截显示成 `PreToolUse:Bash hook error: <理由>`——那是它给 deny 打的标签，
# 不是脚本出错；理由原文已经通过 permissionDecisionReason 带到模型。
name="拦住-输出形状"
fixture 0.16.0 在
run_check "$(ev 'skill-up list-cases')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'
assert_out deny 0.14.0

# polyglot 包装：run-hook.cmd 的两个分支（bash 与 Windows 上的 cmd 批处理）输出都得与直接调用一致
name="经 run-hook.cmd"
fixture 0.16.0 在
run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'
assert_out deny 0.14.0
direct="$out"
wrap_bin="$fx/bin:$(dirname "$bash_bin")"
run_wrapped "$(ev 'skill-up run x')" "$wrap_bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0'
[ "$rc" -eq 0 ] || fail "$name：bash 分支退出码是 $rc"
[ -z "$err" ] || fail "$name：bash 分支不该往 stderr 写东西，实际是「${err}」"
[ "$out" = "$direct" ] || fail "$name：run-hook.cmd 的 bash 分支输出与直接调用不一致"

case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*)
    # 先按名字找；找不到就退到 %SYSTEMROOT%\System32 下那个（PATH 里不带 System32 的 shell 用名字找不到它）
    cmd_exe="$(command -v cmd.exe || true)"
    if [ -z "$cmd_exe" ]; then
        cand="$(cygpath -u "${SYSTEMROOT:-C:\\Windows}" 2>/dev/null || true)/System32/cmd.exe"
        [ -x "$cand" ] && cmd_exe="$cand"
    fi
    if [ -z "$cmd_exe" ]; then
        fail "$name：在 MSYS/MINGW 环境下找不到 cmd.exe，无法校验批处理分支"
    else
        cmd_bin="$cmd_exe"
        command -v timeout >/dev/null 2>&1 && cmd_bin="timeout 20 $cmd_exe"
        # 必须在副本的 plugin 目录下跑（批处理分支用相对路径 hooks 下的 run-hook.cmd）。
        # MSYS_NO_PATHCONV=1 必需：Git Bash 会把 /c 当路径改写，cmd.exe 于是丢掉 /c 开关、进交互模式。
        # stdin 用管道喂 JSON，不能像 10 那样接 < /dev/null——那会把 JSON 顶掉，脚本读到空输入。
        # env -i：批处理分支会继承外层环境，开发机上的 CLAUDE_CONFIG_DIR、FAKE_SKILL_UP_* 之类
        # 一旦漏进去，这条断言的结论就取决于跑校验的那台机器。只补 cmd.exe 与 Git Bash 要用的几个：
        # PATH（批处理里 where bash 找 bash 用）、HOME（脚本算配置目录用）、
        # SYSTEMROOT 与 WINDIR（cmd.exe 自己要）、MSYS_NO_PATHCONV（见上）。
        # 批处理分支的输出同样用哨兵收尾再剥：直接调用那份 out 留着尾部换行，这边不补哨兵
        # 就对不上（$( ) 会把尾部换行删掉）。
        cmd_out="$(cd "$fx/plugin" && printf '%s' "$(ev 'skill-up run x')" | env -i PATH="$wrap_bin" HOME="$fx/home" MSYS_NO_PATHCONV=1 SYSTEMROOT="${SYSTEMROOT:-C:\\Windows}" WINDIR="${WINDIR:-C:\\Windows}" $cmd_bin /c 'hooks\run-hook.cmd skill-up-check' 2>/dev/null; printf '%s\n' "$?" >"$fx/cmd-rc.txt"; printf 'x')"
        cmd_rc="$(<"$fx/cmd-rc.txt")"
        cmd_out="${cmd_out%x}"
        [ "$cmd_rc" -eq 0 ] || fail "$name：cmd.exe 走批处理分支退出码是 ${cmd_rc}（应为 0）"
        [ "$cmd_out" = "$direct" ] || fail "$name：cmd.exe 走批处理分支的输出与直接调用不一致"
    fi
    ;;
  *)
    echo "（非 Windows：跳过 cmd.exe 批处理分支检查。此处的生产路径就是 bash 分支，上面那条对比已覆盖）"
    ;;
esac

    printf '%s\n' "$fails" > "$fx_base/c.fails"
}

# 三个 worker 并行起，主 shell 等全部结束再读各组的失败数汇总
_pids=()
for _w in a b c; do
    ( "worker_$_w" ) &
    _pids+=("$!")
done
for _pid in "${_pids[@]}"; do
    wait "$_pid"
done
for _w in a b c; do
    _n="$(cat "$fx_base/${_w}.fails" 2>/dev/null)"
    case "$_n" in
        ''|*[!0-9]*) fail "${_w} 未正常结束" ;;
        *) fails=$((fails + _n)) ;;
    esac
done
unset _pids _pid _w _n
