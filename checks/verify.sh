#!/usr/bin/env bash
# 校验脚本的入口：查依赖、挑模块、按任务组并行调度 verify.d/ 下的模块、汇总结果。
# 每个模块只校验一件事，入口不掺业务逻辑。
#
#   bash checks/verify.sh                    跑全部
#   bash checks/verify.sh session-start      只跑文件名里带该词的模块
#   bash checks/verify.sh --changed          只跑被本次改动影响到的模块（按工作区与暂存区一起挑，改完自己跑用）
#   bash checks/verify.sh --changed --list   只列出会跑哪些模块，不真跑
#
# 模块现在是独立进程：入口按任务组启动它们，收集 VERIFY_RESULT_DIR 下的
# .fails / .exit 与输出缓存后汇总。公共设施在 checks/module-env.sh。
set -uo pipefail

# 提交前钩子里 git 会设 GIT_DIR、GIT_INDEX_FILE、GIT_WORK_TREE、GIT_PREFIX（外加作者与
# 提交者那几个）。带着它们跑模块，模块里任何 git 命令都落在真实仓库上：80 在临时目录里
# git init / git config / git add / git commit，会把仓库改成 bare、覆盖 user 段，还在当前
# 分支上提交一个删光跟踪文件的 init 提交（2026-12-07 踩过）。入口先把它们清掉，模块才只
# 认自己所在的目录。
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_PREFIX GIT_COMMON_DIR \
      GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_NAMESPACE \
      GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_AUTHOR_DATE \
      GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL GIT_COMMITTER_DATE

# 入口只取路径变量，不调用 init_env：自己的运行目录自己建、自己清。
# shellcheck source=/dev/null
source "$(cd "$(dirname "$0")" && pwd)/module-env.sh"
VERIFY_D="${SCRIPT_DIR}/verify.d"

# rules.md 带 CR 时字节数会和文档记录的对不上，多半是编辑器写回的。只是提示，不算失败——
# 仓库内容应统一 LF，见 .gitattributes。
# 用 tr 数 CR，别用 grep。Git Bash 的 grep 在文本模式下匹配不到 CR，两条死路都会骗人：
# CR 取自变量时 grep "$CR" 恒为 0；grep -c $'\r' 这种写法取输出时 $'\r' 会退化成空模式，
# 返回的其实是**行数**——看着像「检测到了 CR」，其实每行都算命中
# （实测：3 行 1 个 CR 的文件返回 3，全 LF 的 3 行文件也返回 3）。
# 文件不在时别让重定向的报错漏到 stderr（先判可读，判定语义不变）。
if [ -r "$RULES_FILE" ] && [ "$(LC_ALL=C tr -dc '\r' < "$RULES_FILE" | wc -c)" -gt 0 ]; then
  echo "提示：rules.md 含 CR 行尾，字节数与文档记录对不上（多半是编辑器写回的）。仓库内容应统一 LF，见 .gitattributes"
fi

# 解析注入文本要用 node，接住它的报错要用 mktemp，比对同步过去的脚本要用 cmp。缺了就直接说清楚，别把「工具没装」误报成「JSON 不合法」
for dep in node mktemp cmp; do
  if ! command -v "$dep" >/dev/null 2>&1; then
    echo "FAIL: 需要 ${dep} 才能校验 hook" >&2
    exit 1
  fi
done

# 停用的检查模块：文件原样保留，入口不跑、不校验它们的 watch 声明。
disabled_modules=(
  20-statusline-sync.sh
  30-statusline-smoke.sh
  40-notify.sh
  50-notify-render.sh
)
is_disabled() {
  local n="$1" m
  for m in "${disabled_modules[@]}"; do
    [ "$n" = "$m" ] && return 0
  done
  return 1
}

# 入口的退出处理：终止仍活着的子进程，删除本次运行目录。run_dir 为空表示还没建。
run_dir=""
out_dir=""
group_pid=0
pids_set=0
declare -A pids
declare -A wait_status
declare -A module_fails

_entry_exit() {
  local code=$? pid name
  if [ "$pids_set" -eq 1 ]; then
    for name in "${!pids[@]}"; do
      pid="${pids[$name]}"
      kill "$pid" 2>/dev/null
      wait "$pid" 2>/dev/null
    done
  fi
  if [ "$group_pid" -ne 0 ]; then
    kill "$group_pid" 2>/dev/null
    wait "$group_pid" 2>/dev/null
  fi
  if [ -n "$run_dir" ] && [ -d "$run_dir" ]; then
    rm -rf "$run_dir" || echo "提示：无法删除运行目录 ${run_dir}" >&2
  fi
  exit "$code"
}
trap _entry_exit EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# ── 参数 ───────────────────────────────────────────────────────────
by_changed=0
list_only=0
filter=""
for arg in "$@"; do
  case "$arg" in
    --changed) by_changed=1 ;;
    --list)    list_only=1 ;;
    -*) echo "FAIL: 不认识的参数「${arg}」" >&2; exit 1 ;;
    *)  if [ -n "$filter" ]; then
          echo "FAIL: 只接受一个筛选子串，多给了「${arg}」" >&2; exit 1
        fi
        filter="$arg" ;;
  esac
done

mods_all=("$VERIFY_D"/*.sh)
if [ ! -e "${mods_all[0]}" ]; then
  echo "FAIL: ${VERIFY_D} 下没有校验模块" >&2
  exit 1
fi

# 过滤掉停用模块。之后所有挑选、watch 校验、--list 都只针对保留模块。
_kept=()
for mod in "${mods_all[@]}"; do
  is_disabled "${mod##*/}" || _kept+=("$mod")
done
if [ "${#_kept[@]}" -eq 0 ]; then mods_all=(); else mods_all=("${_kept[@]}"); fi
unset _kept

# ── watch 声明 ─────────────────────────────────────────────────────
# 每个模块都必须在文件头写一行 `# watch: <路径> [<路径>...]`，路径以仓库根为基准；
# 以 / 结尾的按目录前缀匹配，否则按整条路径相等匹配。
#
# 这一行只能「读」出来，不能靠 source 拿——模块一被 source 就会跑起来
# （10 第 9 行就执行了 session-start），必须在决定跑不跑之前就用读文本的方式拿到。
watch_of() { sed -n 's/^# watch:[[:space:]]*//p' "$1" | head -1; }

# 声明站不住就直接报错，不静默跳过——静默跳过等于这个模块永远不会跑，
# 而人以为检查过了。这是本仓库其他模块一直在防的那类失败。
for mod in "${mods_all[@]}"; do
  _name="${mod##*/}"
  _w="$(watch_of "$mod")"
  if [ -z "$_w" ]; then
    echo "FAIL: ${_name} 没有声明 watch（文件头缺一行「# watch: 路径」）" >&2
    exit 1
  fi
  for _p in $_w; do
    case "$_p" in
      */) [ -d "${REPO_ROOT}/${_p%/}" ] || { echo "FAIL: ${_name} 声明的目录不存在：${_p}" >&2; exit 1; } ;;
      *)  [ -e "${REPO_ROOT}/${_p}" ]   || { echo "FAIL: ${_name} 声明的路径不存在：${_p}" >&2; exit 1; } ;;
    esac
  done
done
unset _name _w _p

# ── 按改动挑模块 ───────────────────────────────────────────────────
# 一条声明路径是否命中一个改动文件。目录声明按前缀，文件声明按整条相等。
# 后半条不能省：`plugin/hooks/notify` 若按前缀匹配，会把 `plugin/hooks/notify.ps1`
# 也吃进来，白白多跑 51 秒。
watch_hits() {
  case "$1" in
    */) case "$2" in "$1"*) return 0 ;; esac ;;
    *)  [ "$2" = "$1" ] && return 0 ;;
  esac
  return 1
}

mods=("${mods_all[@]}")
if [ "$by_changed" -eq 1 ]; then
  if [ -n "${VERIFY_CHANGED_FROM:-}" ]; then
    changed="$(cat "$VERIFY_CHANGED_FROM" 2>/dev/null)"
  else
    # 这三条是并集，缺一条就有整类改动看不见。原先只有第一条（暂存过的），后两条
    # 没有，表现是「改完自己跑 --changed」在还没 git add 的时候报「本次改动没有匹配到
    # 任何检查模块」、放行退出 0 —— 而那时候手上恰恰全是这两类改动，静默，正是这个仓库
    # 一直在防的那类失败。
    #
    # -c core.quotePath=false 不能省：git 默认把非 ASCII 路径转义成
    # "plugin/hooks/\344\270\255\346\226\207.txt"（带引号、八进制），声明的路径是
    # 原样中文，一条都对不上——表现是改了中文名文件却一个模块都不跑、放行退出 0。
    # 本仓库中文文件名很多，这个坑踩得到（80 里造了小仓库钉住它）。
    #
    #   diff --cached   暂存过的
    #   diff            改了还没暂存的
    #   ls-files --others --exclude-standard   从没进过 git 的新文件（新技能、新产出一整批
    #                   就是这种）。--exclude-standard 不能省：少了它 runs/、__pycache__
    #                   这些被忽略的目录会涌进来，--changed 就退化成跑全套。
    changed="$(
      {
        git -C "$REPO_ROOT" -c core.quotePath=false diff --cached --name-only
        git -C "$REPO_ROOT" -c core.quotePath=false diff --name-only
        git -C "$REPO_ROOT" -c core.quotePath=false ls-files --others --exclude-standard
      } 2>/dev/null
    )"
  fi

  # 夹具自己被动过（入口、模块，任何 checks/ 下的东西）：跑全套，不是只跑某一个。
  # 夹具的问题会波及所有模块，挑着跑会有漏网的。
  run_all=0
  while IFS= read -r _f; do
    case "$_f" in checks/*) run_all=1 ;; esac
  done <<EOF
$changed
EOF
  unset _f

  picked=()
  for mod in "${mods_all[@]}"; do
    if [ "$run_all" -ne 1 ]; then
      _w="$(watch_of "$mod")"
      _hit=0
      while IFS= read -r _f; do
        [ -n "$_f" ] || continue
        for _p in $_w; do
          watch_hits "$_p" "$_f" && _hit=1
        done
      done <<EOF
$changed
EOF
      unset _f
      [ "$_hit" -eq 1 ] || continue
    fi
    picked+=("$mod")
  done
  unset _w _p _hit
  # 空数组在 set -u 下的写法：先判长度再展开，bash 4.2 到 5.x 都安全
  if [ "${#picked[@]}" -eq 0 ]; then mods=(); else mods=("${picked[@]}"); fi
fi

# ── 子串筛选 ───────────────────────────────────────────────────────
if [ -n "$filter" ]; then
  _kept=()
  for mod in "${mods[@]}"; do
    case "${mod##*/}" in
      *"$filter"*) _kept+=("$mod") ;;
    esac
  done
  if [ "${#_kept[@]}" -eq 0 ]; then mods=(); else mods=("${_kept[@]}"); fi
  unset _kept
fi

# ── 空结果与 --list ────────────────────────────────────────────────
if [ "${#mods[@]}" -eq 0 ]; then
  # --changed 挑不出模块是常态（改 README 就属于这种），放行不报错。
  # 带子串筛选却一个都没匹配上则是用错了，按原来的规矩报错。
  if [ "$by_changed" -eq 1 ]; then
    [ "$list_only" -eq 1 ] || echo "本次改动没有匹配到任何检查模块"
    exit 0
  fi
  echo "FAIL: 没有模块匹配「${filter}」（可用的：${mods_all[*]##*/}）" >&2
  exit 1
fi

# --list 只打印，不创建任何临时设施。
if [ "$list_only" -eq 1 ]; then
  for mod in "${mods[@]}"; do
    echo "${mod##*/}"
  done
  exit 0
fi

# ── 调度准备 ───────────────────────────────────────────────────────
# 运行目录用绝对路径：相对路径会跟着调用者的当前目录走，从别处启动或仓库有多个副本时会写错位置。
if ! run_dir="$(mktemp -d)"; then
  echo "FAIL: 无法创建运行目录" >&2
  exit 1
fi
run_dir="$(cd "$run_dir" && pwd)" || { echo "FAIL: 无法创建运行目录" >&2; exit 1; }
out_dir="${run_dir}/out"
VERIFY_RESULT_DIR="${run_dir}/result"
if ! mkdir -p "$VERIFY_RESULT_DIR" "$out_dir"; then
  echo "FAIL: 无法创建运行目录" >&2
  exit 1
fi
export VERIFY_RESULT_DIR

# 10 与 25 串行成一组，共用一个替身 HOME；其余模块各自 init_env 自建。
serial_group=0
serial_home=""
has_mod() {
  local n="$1" m
  for m in "${mods[@]}"; do
    [ "${m##*/}" = "$n" ] && return 0
  done
  return 1
}
if has_mod 10-session-start.sh && has_mod 25-rules-sync.sh; then
  serial_group=1
  serial_home="${run_dir}/test-home-serial"
  if ! mkdir -p "$serial_home"; then
    echo "FAIL: 无法创建运行目录" >&2
    exit 1
  fi
fi

path_of() {
  local n="$1" m
  for m in "${mods[@]}"; do
    [ "${m##*/}" = "$n" ] && { printf '%s' "$m"; return 0; }
  done
  return 1
}

parallel_mods=()
for mod in "${mods[@]}"; do
  case "${mod##*/}" in
    10-session-start.sh|25-rules-sync.sh)
      [ "$serial_group" -eq 1 ] && continue
      ;;
  esac
  parallel_mods+=("$mod")
done

# ── 启动 ───────────────────────────────────────────────────────────
# 后台启动的 $? 不可靠，不检测启动失败；模块没跑起来时结果文件缺失，汇总时兜底。
for mod in "${parallel_mods[@]}"; do
  name="${mod##*/}"
  bash "$mod" > "${out_dir}/${name}.out" 2> "${out_dir}/${name}.err" &
  pids["$name"]=$!
  pids_set=1
done

if [ "$serial_group" -eq 1 ]; then
  {
    cur=""
    trap 'kill "$cur" 2>/dev/null; exit 143' TERM
    trap 'kill "$cur" 2>/dev/null; exit 130' INT
    VERIFY_TEST_HOME="$serial_home" bash "$(path_of 10-session-start.sh)" \
      > "${out_dir}/10-session-start.sh.out" 2> "${out_dir}/10-session-start.sh.err" &
    cur=$!
    wait "$cur"
    VERIFY_TEST_HOME="$serial_home" bash "$(path_of 25-rules-sync.sh)" \
      > "${out_dir}/25-rules-sync.sh.out" 2> "${out_dir}/25-rules-sync.sh.err" &
    cur=$!
    wait "$cur"
  } > /dev/null 2>&1 &
  group_pid=$!
fi

# ── 等待与汇总 ─────────────────────────────────────────────────────
for mod in "${parallel_mods[@]}"; do
  name="${mod##*/}"
  rc=0
  wait "${pids[$name]}" || rc=$?
  wait_status["$name"]="$rc"
done

if [ "$group_pid" -ne 0 ]; then
  wait "$group_pid" 2>/dev/null || true
fi

name_list="$(printf '%s\n' "${mods[@]##*/}" | sort)"

while IFS= read -r name; do
  [ -n "$name" ] || continue
  echo "── ${name}"
  for ext in out err; do
    f="${out_dir}/${name}.${ext}"
    if [ -r "$f" ]; then
      cat "$f"
    else
      echo "（无输出）"
    fi
  done
done <<EOF
$name_list
EOF

total=0
while IFS= read -r name; do
  [ -n "$name" ] || continue

  base=0
  if [ -n "${wait_status[$name]+x}" ] && [ "${wait_status[$name]}" -ne 0 ]; then
    base=1
  else
    exit_file="${VERIFY_RESULT_DIR}/${name}.exit"
    if [ ! -r "$exit_file" ]; then
      base=1
    else
      ev="$(head -n 1 "$exit_file" 2>/dev/null)"
      case "$ev" in
        ''|*[!0-9]*) base=1 ;;
        *) [ "$ev" -eq 0 ] || base=1 ;;
      esac
    fi
  fi

  fails_file="${VERIFY_RESULT_DIR}/${name}.fails"
  n=""
  if [ -r "$fails_file" ]; then
    n="$(sed -n 's/^fails=\([0-9][0-9]*\)$/\1/p' "$fails_file" | head -n 1)"
  fi
  if [ -z "$n" ]; then
    n=1
  elif [ "$n" -lt "$base" ]; then
    n="$base"
  fi
  module_fails["$name"]="$n"
  total=$((total + n))
done <<EOF
$name_list
EOF

echo
if [ "$total" -eq 0 ]; then
  echo "全部通过"
else
  echo "${total} 项失败" >&2
  exit 1
fi
