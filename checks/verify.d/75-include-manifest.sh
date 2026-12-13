# ── 离线包白名单完整性 ────────────────────────────────────────────
# include.json 决定离线包打什么：plugin/rules 与 plugin/skills 是逐个列出的，
# plugin/commands 按目录列出。加一项忘加一项，离线包会静默缺内容——装到另一台机器上
# 才发现少了技能、规则或命令。这里校验两个方向：plugin/rules/*.md、plugin/skills/* 与
# plugin/commands/*.md 都在清单里；清单里列出的这些路径都在盘上存在（删了没删清单）。
# 用 node 解析 JSON：换个缩进、换个字段顺序，grep 就会骗人（70 那块同一理由）。
# fail 由 module-env.sh 提供；SCRIPT_DIR 指 checks/。
# watch: plugin/rules/ plugin/skills/ plugin/commands/ .claude/skills/package-offline-kit/include.json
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
const commandsDir = path.join(root, 'plugin/commands');
if (fs.existsSync(commandsDir)) {
  for (const name of fs.readdirSync(commandsDir).filter((n) => n.endsWith('.md'))) {
    const p = 'plugin/commands/' + name;
    if (!listed.has('plugin/commands') && !listed.has(p)) problems.push('白名单缺 ' + p);
  }
} else if (listed.has('plugin/commands')) {
  problems.push('白名单列了盘上不存在的 plugin/commands');
}
for (const p of manifest) {
  if (!p.startsWith('plugin/rules/') && !p.startsWith('plugin/skills/') && !p.startsWith('plugin/commands/')) continue;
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
