# ── 入口命令两处副本 ────────────────────────────────────────────────
# 插件命令与项目级命令各存一份：plugin/commands/ 随插件发出去，
# .claude/commands/ 给本仓库自己用。两份内容必须逐字一致，
# 改一处漏一处会让本工程用的和插件发出去的变成两套。
# fail 由 module-env.sh 提供；REPO_ROOT 指仓库根。
# watch: plugin/commands/ .claude/commands/
_mod_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${_mod_dir}/../module-env.sh"
init_env

cmd_found=0
for cmd_src in "${REPO_ROOT}"/plugin/commands/*.md; do
  [ -f "$cmd_src" ] || continue
  cmd_found=1
  cmd_name="${cmd_src##*/}"
  cmd_local="${REPO_ROOT}/.claude/commands/${cmd_name}"
  if [ ! -f "$cmd_local" ]; then
    fail "缺项目级副本 .claude/commands/${cmd_name}"
  elif ! git -C "$REPO_ROOT" ls-files --error-unmatch ".claude/commands/${cmd_name}" >/dev/null 2>&1; then
    fail ".claude/commands/${cmd_name} 还没入库——干净检出上没有这份副本，检查与提交钩子都会失败"
  elif ! cmp -s "$cmd_src" "$cmd_local"; then
    fail ".claude/commands/${cmd_name} 与 plugin/commands/${cmd_name} 内容不一致——改一处时把另一处一起改"
  fi
done
if [ "$cmd_found" -eq 0 ]; then
  fail "仓库里缺 plugin/commands/*.md"
fi
