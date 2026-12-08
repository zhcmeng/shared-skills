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
//
// if 是拿解析过的命令（跳过赋值前缀的命令名加参数）去匹配 glob 的，每个工具一条 `*skill-up*`：
// 原来 Bash 侧那三条都要求 skill-up 后面跟一个空格，实测 `skill-up` 换行 `list-cases` 这种写法
// hook 根本没启动（日志为空，命令照跑）；PowerShell 侧 `C:\…\skill-up.exe list-cases`
// 同样没启动（PowerShell(skill-up *) 与两条 */skill-up* 都不匹配反斜杠路径）。
// 放宽成 `*skill-up*` 之后，脚本自己认命令、认不出就静默退出。
//
// 实测（嵌套会话严格探针，声明临时改成比本机新的版本）：两个工具各一条就盖住
// 裸名、正斜杠路径、反斜杠绝对路径、.exe 与 .cmd 后缀、赋值前缀、换行分两行、续行反斜杠；
// `ls -la` 不启动 hook。任务 3 那轮八种 Bash 写法的实测结论与此不冲突，
// 其余靠超集关系覆盖（`skill-up` 后面有没有空格都落在 `*skill-up*` 里）。
//
// 副作用：命令里出现 skill-up 字样但不是调它（`git commit -m "修 skill-up 的 hook"`）
// 也会启动 hook，脚本认不出就静默退出，只是多一次进程。
const want = {
  Bash: ["Bash(*skill-up*)"],
  PowerShell: ["PowerShell(*skill-up*)"]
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
// 只查「该有的有」不够：多出来的 handler 会在同一次调用上把 hook 跑两遍，
// 两条 deny 一起回来行为不好说。所以数量必须正好——want 里有多少条条件，hooks.json 里
// 就有多少条指向 skill-up-check 的 handler。
const allHits = [];
for (const g of (hooks.PreToolUse || [])) for (const h of (g.hooks || [])) {
  if (/run-hook\.cmd"\s+skill-up-check/.test(h.command || "")) allHits.push({ matcher: g.matcher, h });
}
const wantTotal = Object.values(want).reduce((n, conds) => n + conds.length, 0);
if (allHits.length !== wantTotal) {
  const extra = allHits
    .filter((x) => !Object.entries(want).some(([tool, conds]) => tool === x.matcher && conds.includes(x.h.if)))
    .map((x) => (x.matcher || "（没有 matcher）") + " 的 " + (x.h.if || "（没有 if）"));
  errs.push("PreToolUse 指向 run-hook.cmd skill-up-check 的 handler 有 " + allHits.length +
    " 条，want 里一共 " + wantTotal + " 条" + (extra.length ? "；want 之外的：" + extra.join("、") : ""));
}
if (errs.length) { console.error(errs.join("；")); process.exit(1); }
' "${HOOKS_DIR}/hooks.json" 2>&1)" || fail "hooks.json 接线不对：${hook_err}"
