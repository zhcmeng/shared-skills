#!/usr/bin/env bash
# 检查模块的共享运行环境。模块 source 它后调用 init_env，再执行自己的断言。
# 入口只 source 它取路径变量，不调用 init_env：入口有自己的运行目录与收集逻辑。
#
# 这里提供：路径变量（REPO_ROOT、SCRIPT_DIR、PLUGIN_DIR、HOOKS_DIR、RULES_FILE、
# rules_src、RUN_HOOK_CMD_WIN）、失败计数（fail）、临时设施（scratch_dir、
# scratch_file）、替身 HOME（test_home），以及退出处理：把失败数与原退出码写进
# VERIFY_RESULT_DIR 下的结果文件，再按「原退出码优先，否则有失败取 1」退出。
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
PLUGIN_DIR="${REPO_ROOT}/plugin"
HOOKS_DIR="${PLUGIN_DIR}/hooks"
RULES_FILE="${PLUGIN_DIR}/skills/plain-language/rules.md"
rules_src="${PLUGIN_DIR}/rules"
# cmd.exe 的批处理分支要从仓库根用相对路径调它（见 10 里那段说明）
RUN_HOOK_CMD_WIN='plugin\hooks\run-hook.cmd'

fails=0
fail() { echo "FAIL: $1" >&2; fails=$((fails + 1)); }

_menv_scratch_list=""
_menv_own_test_home=0
test_home=""

scratch_dir() {
  local d
  d="$(mktemp -d)" || { echo "FAIL: 无法创建临时文件" >&2; return 1; }
  printf '%s\n' "$d" >> "$_menv_scratch_list"
  printf '%s' "$d"
}

scratch_file() {
  local f
  f="$(mktemp)" || { echo "FAIL: 无法创建临时文件" >&2; return 1; }
  printf '%s\n' "$f" >> "$_menv_scratch_list"
  printf '%s' "$f"
}

_menv_exit() {
  local code=$? final p
  if [ "$code" -ne 0 ]; then
    final="$code"
  elif [ "$fails" -gt 0 ]; then
    final=1
  else
    final=0
  fi

  if [ -n "${VERIFY_RESULT_DIR:-}" ]; then
    printf 'fails=%s\n' "$fails" > "${VERIFY_RESULT_DIR}/${0##*/}.fails" 2>/dev/null \
      || echo "提示：无法写结果文件 ${VERIFY_RESULT_DIR}/${0##*/}.fails" >&2
    printf '%s\n' "$final" > "${VERIFY_RESULT_DIR}/${0##*/}.exit" 2>/dev/null \
      || echo "提示：无法写结果文件 ${VERIFY_RESULT_DIR}/${0##*/}.exit" >&2
  fi

  if [ "$_menv_own_test_home" -eq 1 ] && [ -n "$test_home" ]; then
    rm -rf "$test_home"
  fi
  if [ -n "$_menv_scratch_list" ]; then
    while IFS= read -r p; do
      [ -n "$p" ] && rm -rf "$p"
    done < "$_menv_scratch_list"
    rm -f "$_menv_scratch_list"
  fi
  exit "$final"
}

init_env() {
  command -v mktemp >/dev/null 2>&1 || { echo "FAIL: 需要 mktemp" >&2; exit 1; }
  fails=0
  _menv_scratch_list="$(mktemp)" || { echo "FAIL: 无法创建临时文件" >&2; exit 1; }
  # 先装 trap 再建替身 HOME：后者失败时 EXIT trap 还在，登记表能清掉
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM
  trap _menv_exit EXIT
  if [ -n "${VERIFY_TEST_HOME:-}" ]; then
    test_home="$VERIFY_TEST_HOME"
    _menv_own_test_home=0
  else
    test_home="$(mktemp -d)" || { echo "FAIL: 无法创建临时文件" >&2; exit 1; }
    _menv_own_test_home=1
  fi
}
