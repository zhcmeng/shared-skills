# ── 离线包白名单完整性 ────────────────────────────────────────────
# include.json 决定离线包打什么：plugin/rules 与 plugin/skills 是逐个列出的。
# 加一项忘加一项，离线包会静默缺内容——装到另一台机器上才发现少了技能或规则。
# 这里校验两个方向：plugin/rules/*.md 与 plugin/skills/* 都在清单里；清单里列出的
# 这些路径都在盘上存在（删了没删清单）。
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
const listed = new Set(manifest);
const problems = [];
for (const name of fs.readdirSync(path.join(root, 'plugin/rules')).filter((n) => n.endsWith('.md'))) {
  const p = 'plugin/rules/' + name;
  if (!listed.has(p)) problems.push('白名单缺 ' + p);
}
for (const name of fs.readdirSync(path.join(root, 'plugin/skills'))) {
  const p = 'plugin/skills/' + name;
  if (!listed.has(p)) problems.push('白名单缺 ' + p);
}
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
