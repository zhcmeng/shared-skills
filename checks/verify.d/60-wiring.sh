# ── hooks.json 接线 ────────────────────────────────────────────────
# 四条通知 hook 少一条，对应那个时刻就再也不提醒，而且不报错。
# 用 node 解析而不是 grep —— JSON 换个缩进、换个字段顺序，grep 就会骗人。
# watch: plugin/hooks/hooks.json
hook_err="$(node -e '
const fs = require("fs");
const j = JSON.parse(fs.readFileSync(process.argv[1], "utf8"));
const errs = [];
const hooks = j.hooks || {};
if (!hooks.SessionStart) errs.push("SessionStart 那条被改没了");
const events = ["UserPromptSubmit", "Stop", "PreToolUse", "Notification"];
for (const ev of events) {
  const groups = hooks[ev];
  if (!Array.isArray(groups) || groups.length === 0) { errs.push("缺 " + ev); continue; }
  let hit = null;
  for (const g of groups) for (const h of (g.hooks || [])) {
    if (/run-hook\.cmd"\s+notify/.test(h.command || "")) hit = h;
  }
  if (!hit) { errs.push(ev + " 没有指向 run-hook.cmd notify"); continue; }
  if (hit.async !== true) errs.push(ev + " 没挂后台（async 不是 true），会挡住操作");
}
let pre = false;
for (const g of (hooks.PreToolUse || [])) if (g.matcher === "AskUserQuestion") pre = true;
if (!pre) errs.push("PreToolUse 没有匹配 AskUserQuestion（弹选择题那一刻接不住）");
// skill-up-check 的 handler 少了，模型调 skill-up 就没人核对版本，而且不报错。
// 所以按 matcher + if 逐条点名，而不是只看「有没有一条」。
// if 是拿解析过的命令（跳过赋值前缀的命令名加参数）去匹配 glob 的：`*skill-up *` 一条就盖住
// 裸名与正斜杠、反斜杠路径（带不带引号都行），后缀各要单独一条。真实会话实测：三条齐全时
// 十一种 Bash 写法全被拦（裸名、正斜杠路径、反斜杠路径、赋值前缀，以及 .exe、.cmd 的裸名与
// 路径写法），`ls -la` 不启动 hook。只有 `Bash(skill-up *)` 那阵，`skill-up.exe list-cases`
// 的 hook 根本没启动（日志为空），所以 .exe 那条省不掉。
// PowerShell 三条是任务 3 实测出来的，没按 Bash 的结论合并：两个工具的匹配规则不一样
// （PowerShell 的 `PowerShell(skill-up *)` 实测能拦 `skill-up.exe`，Bash 的 `Bash(skill-up *)` 不能）。
const want = {
  Bash: ["Bash(*skill-up *)", "Bash(*skill-up.exe *)", "Bash(*skill-up.cmd *)"],
  PowerShell: ["PowerShell(skill-up *)", "PowerShell(*/skill-up *)", "PowerShell(*/skill-up.exe *)"]
};
for (const [tool, conds] of Object.entries(want)) {
  const hits = [];
  for (const g of (hooks.PreToolUse || [])) if (g.matcher === tool) for (const h of (g.hooks || [])) {
    if (/run-hook\.cmd"\s+skill-up-check/.test(h.command || "")) hits.push(h);
  }
  for (const cond of conds) {
    const hit = hits.find((h) => h.if === cond);
    if (!hit) { errs.push("PreToolUse 没有匹配 " + tool + " 且 if 为 " + cond + " 的 skill-up-check handler"); continue; }
    if (hit.async !== false) errs.push(tool + " 的 skill-up-check handler（" + cond + "）不是同步（async 不是 false）");
    if (hit.shell !== "bash") errs.push(tool + " 的 skill-up-check handler（" + cond + "）的 shell 不是 bash");
  }
}
if (errs.length) { console.error(errs.join("；")); process.exit(1); }
' "${HOOKS_DIR}/hooks.json" 2>&1)" || fail "hooks.json 接线不对：${hook_err}"
