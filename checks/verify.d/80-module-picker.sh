# ── 挑模块 ─────────────────────────────────────────────────────────
# 入口按「本次改了哪些文件」挑模块。挑错了表现是静默的：该跑的没跑，一路绿灯，
# 而人以为检查过了。所以这里喂几组写死的改动清单进去，看它挑出来的是不是该挑的。
#
# 两个为这一步留的口子：VERIFY_CHANGED_FROM 指一个文件，入口就从那里读改动清单
# 而不是问 git；--list 只列出会跑哪些模块、不真跑。有了这两个，这份检查才是确定
# 的——不依赖当前暂存区里恰好有什么。
#
# 本模块 watch 入口、module-env.sh 与自身实现：改入口或改本模块都会挑中它，
# 改其它模块不会连带挑中它；它仍以夹具钉住入口的挑模块行为。
# watch: checks/verify.sh checks/module-env.sh checks/verify.d/80-module-picker.sh

_mod_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${_mod_dir}/../module-env.sh"
init_env

entry="${SCRIPT_DIR}/verify.sh"

# 喂一份改动清单进去，要回它会挑哪些模块（一行一个）
pick() {
  local list; list="$(scratch_file)"
  printf '%s\n' "$1" > "$list"
  VERIFY_CHANGED_FROM="$list" bash "$entry" --changed --list 2>/dev/null
}

# 同上，但不带 --changed：无参数与 --changed 等价，--list 单独使用等价于 --list --changed
pick_plain() {
  local list; list="$(scratch_file)"
  printf '%s\n' "$1" > "$list"
  VERIFY_CHANGED_FROM="$list" bash "$entry" --list 2>/dev/null
}

expect_pick() {   # expect_pick <说明> <改动清单> <该挑中的模块名...>
  local desc="$1" files="$2"; shift 2
  local out; out="$(pick "$files")"
  local m
  for m in "$@"; do
    case "$out" in
      *"$m"*) ;;
      *) fail "${desc}：没挑中 ${m}（实际挑了：${out:-无}）" ;;
    esac
  done
}

expect_not_pick() {   # expect_not_pick <说明> <改动清单> <不该挑中的模块名...>
  local desc="$1" files="$2"; shift 2
  local out; out="$(pick "$files")"
  local m
  for m in "$@"; do
    case "$out" in
      *"$m"*) fail "${desc}：不该挑 ${m} 却挑了（实际挑了：${out}）" ;;
    esac
  done
}

# 停用模块不再被挑中：文件保留，入口不跑它们
expect_not_pick "改 plugin/hooks/notify" "plugin/hooks/notify" "40-notify.sh" "50-notify-render.sh" "30-statusline-smoke.sh"
expect_not_pick "改 plugin/hooks/notify.ps1" "plugin/hooks/notify.ps1" "40-notify.sh" "50-notify-render.sh"
expect_not_pick "改 statusline 脚本" "scripts/statusline/statusline.py" "20-statusline-sync.sh" "30-statusline-smoke.sh"

# 改 session-start：10 与 25 都要跑（它们都靠它把东西同步出去）；20 已停用
expect_pick "改 session-start" "plugin/hooks/session-start" "10-session-start.sh" "25-rules-sync.sh"
expect_not_pick "改 session-start" "plugin/hooks/session-start" "20-statusline-sync.sh" "30-statusline-smoke.sh"

# 改插件根之外的文档：一个都不跑。这是常态，不是异常
expect_not_pick "改 README" "README.md" "10-session-start.sh" "40-notify.sh"
expect_not_pick "改 docs" "docs/superpowers/plans/x.md" "60-wiring.sh"

# 暂存区是空的（空提交、只改了被忽略的文件）：挑不出任何模块，不该报错
out_empty="$(pick "")"
if [ -n "$out_empty" ]; then
  fail "改动清单为空时不该挑中任何模块，实际挑了：${out_empty}"
fi

# 改动清单里含被删除的文件（git mv 之后的提交就是这么显示的）：
# 文件没了正是最该跑检查的时候，照样要挑中。
# 输入和上面「改 notify」那条字面一样，因为入口从 git 拿到的只有路径、看不出是改是删——
# 这一条要钉的就是「删除也照样出现在清单里、也照样挑得中」，别把它当成重复的删掉。
expect_not_pick "被删掉的 notify" "plugin/hooks/notify" "40-notify.sh"
expect_pick "被删掉的 skill-up-check" "plugin/hooks/skill-up-check" "65-skill-up-check.sh"

# 改入口自己：只挑中 80。入口的改动不再触发全套，挑中谁只看各模块的 watch
expect_pick "改入口自己" "checks/verify.sh" "80-module-picker.sh"
expect_not_pick "改入口自己" "checks/verify.sh" "10-session-start.sh" "60-wiring.sh" "40-notify.sh"

# checks/ 下的改动不再触发全套：与任何模块的 watch 都不沾边的文件，一个都不挑
_out_notes="$(pick "checks/notes.txt")"
[ -z "$_out_notes" ] || fail "改 checks 下无关文件：不该挑中任何模块，实际挑了：${_out_notes}"
unset _out_notes

# 改 module-env.sh：每个保留模块都 watch 它，全部挑中；停用模块不在其中
_out_env="$(pick "checks/module-env.sh")"
for _f in "${SCRIPT_DIR}/verify.d"/*.sh; do
  _n="${_f##*/}"
  case "$_n" in
    20-*|30-*|40-*|50-*) continue ;;
  esac
  case "$_out_env" in
    *"$_n"*) ;;
    *) fail "改 module-env.sh：没挑中 ${_n}（实际挑了：${_out_env:-无}）" ;;
  esac
done
for _n in 20-statusline-sync.sh 30-statusline-smoke.sh 40-notify.sh 50-notify-render.sh; do
  case "$_out_env" in
    *"$_n"*) fail "改 module-env.sh：不该挑停用模块 ${_n} 却挑了（实际挑了：${_out_env}）" ;;
  esac
done
unset _f _n _out_env

# 改一个模块的脚本：只挑中它自己，不连带 80，也不连带别的模块
expect_pick "改 70 的脚本" "checks/verify.d/70-version-consistency.sh" "70-version-consistency.sh"
expect_not_pick "改 70 的脚本" "checks/verify.d/70-version-consistency.sh" "80-module-picker.sh" "65-skill-up-check.sh"

# 无参数与 --changed 是同一件事：同一份改动清单，两边挑出来的必须逐字一样
for _lst in "plugin/hooks/session-start" "README.md" "checks/verify.sh" ""; do
  _a="$(pick "$_lst")"
  _b="$(pick_plain "$_lst")"
  [ "$_a" = "$_b" ] || fail "无参数与 --changed 挑的模块不一致（清单：${_lst:-空}）：「${_a}」对「${_b}」"
done
unset _lst _a _b

# 空结果的退出码按路径分：按改动无匹配放行退出 0，子串单独无匹配报错退出 1
_empty_src="$(scratch_file)"
out="$(VERIFY_CHANGED_FROM="$_empty_src" bash "$entry" 没有这个词 2>/dev/null)"; _rc=$?
[ "$_rc" -eq 1 ] || fail "子串单独无匹配应退出 1，实际退出 ${_rc}（输出：${out:-无}）"
out="$(VERIFY_CHANGED_FROM="$_empty_src" bash "$entry" --changed 没有这个词 2>/dev/null)"; _rc=$?
[ "$_rc" -eq 0 ] || fail "--changed 与子串同用无匹配应退出 0，实际退出 ${_rc}（输出：${out:-无}）"
out="$(VERIFY_CHANGED_FROM="$_empty_src" bash "$entry" --list 没有这个词 2>/dev/null)"; _rc=$?
[ "$_rc" -eq 1 ] || fail "--list 与子串同用无匹配应退出 1，实际退出 ${_rc}"
[ -z "$out" ] || fail "--list 与子串同用无匹配时不该打印，实际打印了：${out}"

# 无参数 + 空改动：打印「本次改动没有匹配到任何检查模块」并退出 0（--list 会把这句吞掉）
out="$(VERIFY_CHANGED_FROM="$_empty_src" bash "$entry" 2>/dev/null)"; _rc=$?
[ "$_rc" -eq 0 ] || fail "无参数且改动清单为空时应退出 0，实际退出 ${_rc}"
case "$out" in
  *"本次改动没有匹配到任何检查模块"*) ;;
  *) fail "无参数且改动清单为空时应打印「本次改动没有匹配到任何检查模块」，实际输出：${out:-无}" ;;
esac

# VERIFY_CHANGED_FROM 指向的文件读不到：按空清单处理，不报错
out="$(VERIFY_CHANGED_FROM="${_empty_src}.没有这个文件" bash "$entry" --changed --list 2>/dev/null)"; _rc=$?
[ "$_rc" -eq 0 ] || fail "VERIFY_CHANGED_FROM 指向不存在的文件时应退出 0，实际退出 ${_rc}"
[ -z "$out" ] || fail "VERIFY_CHANGED_FROM 指向不存在的文件时应按空清单、不挑模块，实际挑了：${out}"
unset _empty_src _rc

# ── 真 git 那条路径 ────────────────────────────────────────────────
# 上面那些走的是 VERIFY_CHANGED_FROM，绕开了 git。真实那条路要单独验一次，因为它有
# 自己的坑：git 默认把非 ASCII 路径转义成 "plugin/hooks/\344\270\255\346\226\207.txt"
# （带引号、八进制），而声明的路径是原样的中文，一条都对不上。表现是改了中文名文件却
# 一个模块都不跑、放行退出 0 —— 静默，正是这个仓库一直在防的那类失败。
# 本仓库中文文件名很多（技能名就是中文），所以这个坑踩得到。
#
# 没拿真仓库试：得往暂存区里塞东西，会搅乱当时正要提交的内容。这里造个小仓库、把真
# 入口拷进去，跑的是同一份代码。
#
# 三种改动分开验，一种一个模块，互不干扰（改动落在各自 watch 的目录下）：
#   一、改了并暂存     —— 原先只有这一条路能看见
#   二、改了没暂存     —— 只读 diff --cached 时整批看不见
#   三、从没进过 git 的新文件 —— 同上；新技能、新产出一整批就是这种
# 二与三是最要紧的：「改完自己跑 --changed」的时候，手上恰恰全是这两类，还没 git add。
# 看不见的表现是打印「本次改动没有匹配到任何检查模块」然后退出 0，一路绿灯。
if ! command -v git >/dev/null 2>&1; then
  echo "提示：没找到 git，跳过真 git 挑模块的验证"
else
  # 真 git 路径要真的去问 git：外部环境若设了 VERIFY_CHANGED_FROM（例如调用者拿它喂入口跑全量），
  # 不摘掉的话入口会读那份清单而不是小仓库的改动，下面四条全落空。
  unset VERIFY_CHANGED_FROM
  gits="$(scratch_dir)"
  mkdir -p "${gits}/checks/verify.d" "${gits}/plugin/hooks" "${gits}/src" "${gits}/docs"
  cp "$entry" "${gits}/checks/verify.sh"
  cp "${SCRIPT_DIR}/module-env.sh" "${gits}/checks/module-env.sh"
  printf '# watch: plugin/\n' > "${gits}/checks/verify.d/10-a.sh"
  printf '# watch: src/\n'    > "${gits}/checks/verify.d/20-b.sh"
  printf '# watch: docs/\n'   > "${gits}/checks/verify.d/30-c.sh"
  printf 'x\n' > "${gits}/plugin/hooks/中文.txt"
  printf 'x\n' > "${gits}/src/中文.txt"
  (
    cd "$gits" || exit 1
    git init -q .
    git config user.email t@example.com
    git config user.name t
    git add -A
    git commit -qm init
  ) >/dev/null 2>&1

  git_pick() {   # 在小仓库里跑真入口，要回它会挑哪些模块
    ( cd "$gits" && bash checks/verify.sh --changed --list 2>&1 )
  }
  git_change() {   # git_change <文件> <内容> [--stage]
    local f="$1" body="$2"
    ( cd "$gits" && printf '%s\n' "$body" > "$f" && { [ "${3:-}" != "--stage" ] || git add "$f"; } ) >/dev/null 2>&1
  }

  # 一、改了并暂存：中式文件名没被转义，声明按原样对得上
  git_change "plugin/hooks/中文.txt" y --stage
  out_git="$(git_pick)"
  case "$out_git" in
    *10-a.sh*) ;;
    *) fail "改了并暂存（非 ASCII 路径）：没挑中 10-a.sh（实际挑了：${out_git:-无}）" ;;
  esac

  # 二、改了没暂存
  git_change "src/中文.txt" y
  out_git="$(git_pick)"
  case "$out_git" in
    *20-b.sh*) ;;
    *) fail "改了没暂存：没挑中 20-b.sh（实际挑了：${out_git:-无}）" ;;
  esac

  # 三、从没进过 git 的新文件
  git_change "docs/新文件.txt" z
  out_git="$(git_pick)"
  case "$out_git" in
    *30-c.sh*) ;;
    *) fail "未跟踪的新文件：没挑中 30-c.sh（实际挑了：${out_git:-无}）" ;;
  esac

  # 被忽略的文件不该把模块勾起来：--exclude-standard 少了这一条，runs/、__pycache__
  # 这些会涌进来，--changed 就退化成跑全套（那还不如直接跑全套，至少不假装挑过）。
  # 先把上一条留下的未跟踪文件收掉，让 docs/ 底下只剩这一个被忽略的文件——
  # 不收掉的话 30-c.sh 会因为上一条被勾中，这一条就问不出想问的事。
  rm -f "${gits}/docs/新文件.txt"
  printf 'docs/被忽略的.txt\n' > "${gits}/.gitignore"
  git_change "docs/被忽略的.txt" w
  ( cd "$gits" && git add .gitignore ) >/dev/null 2>&1
  out_git="$(git_pick)"
  case "$out_git" in
    *30-c.sh*) fail "被忽略的文件不该勾中 30-c.sh，却勾中了（实际挑了：${out_git:-无}）" ;;
  esac

  # 四、带着提交前钩子的环境变量跑：git 在钩子里会设 GIT_DIR、GIT_INDEX_FILE。入口不把它们
  # 清掉的话，下面这条会落到别处去，挑不出模块——而钩子里跑 80 时，落到的是真仓库。
  git_change "src/中文.txt" v
  out_git="$( cd "$gits" && GIT_DIR="${gits}/没有这个目录" GIT_INDEX_FILE="${gits}/没有这个索引" \
      bash checks/verify.sh --changed --list 2>&1 )"
  case "$out_git" in
    *20-b.sh*) ;;
    *) fail "带着 GIT_DIR 跑：没挑中 20-b.sh（实际挑了：${out_git:-无}）" ;;
  esac
fi

# 声明本身必须站得住（模块缺 watch 就报错、声明了不存在的路径就报错）这一条不在
# 这里验：入口遇到这种声明会硬失败，一跑就撞上，不是静默的。任务 3 Step 7 手工验一次。
