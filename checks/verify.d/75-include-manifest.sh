# ── 离线包白名单路径存在性 ────────────────────────────────────────
# include.json 决定离线包打什么：列出的路径才进包。
# 这里校验清单里列出的 plugin/rules 与 plugin/skills 路径都在盘上存在（删了没删清单）；
# 不要求所有技能与规则都列进清单——不在清单里的技能与规则不进离线包，是允许的。
# 用 node 解析 JSON：换个缩进、换个字段顺序，grep 就会骗人（70 那块同一理由）。
# fail 由 module-env.sh 提供；SCRIPT_DIR 指 checks/。
# watch: plugin/rules/ plugin/skills/ .claude/skills/package-offline-kit/include.json checks/verify.d/75-include-manifest.sh checks/module-env.sh
_mod_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${_mod_dir}/../module-env.sh"
init_env

inc_root="$(cd "${SCRIPT_DIR}/.." && pwd)"
inc_problems="$(node - "${inc_root}" <<'NODE'
const fs = require('fs');
const path = require('path');
const root = process.argv[2];
const manifest = JSON.parse(
  fs.readFileSync(path.join(root, '.claude/skills/package-offline-kit/include.json'), 'utf8')
).include;
const problems = [];
for (const p of manifest) {
  if (!p.startsWith('plugin/rules/') && !p.startsWith('plugin/skills/')) continue;
  if (!fs.existsSync(path.join(root, p))) problems.push('白名单列了盘上不存在的 ' + p);
}
process.stdout.write(problems.join('\n'));
process.exit(problems.length ? 1 : 0);
NODE
)" || {
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done <<< "$inc_problems"
}
