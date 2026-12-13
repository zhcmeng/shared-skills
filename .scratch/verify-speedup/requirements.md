# 需求：全量检查提速

Status: ready

## 范围内

1. 让 `bash checks/verify.sh` 的全量跑得更快：去掉不需要的检查，剩余检查模块并行跑。
2. 停用检查模块 `20-statusline-sync`、`30-statusline-smoke`、`40-notify`、`50-notify-render`：注释掉、入口不进入，文件保留。
3. 去掉运行时钩子：`plugin/hooks/hooks.json` 里 `UserPromptSubmit`、`Stop`、`PreToolUse`/`AskUserQuestion`、`PostToolUse`、`Notification` 五条指向 `notify` 的接线；`session-start` 里的状态栏同步注释掉，规则注入保留。
4. `60-wiring` 改为只验 `SessionStart` 存在与 `skill-up-check` 的 `Bash`、`PowerShell` 两条接线，去掉通知相关断言。
5. 剩余检查模块并行跑：`10-session-start` 与 `25-rules-sync` 共用同一个替身 HOME，串行成一组；其余模块同时跑，不设并发上限。
6. 保留 `10-session-start`、`25-rules-sync`、`26-commands-sync`、`60-wiring`、`65-skill-up-check`、`70-version-consistency`、`75-include-manifest`、`80-module-picker`、`90-test-case-design`；`skill-up-check` 的 `Bash`、`PowerShell` 两条钩子保留。
7. 第二轮：所有保留检查模块统一按需执行——无参数与 `--changed` 都只按改动挑选，不再有手动全跑入口；`--list` 与子串筛选保留。
8. 删除「`checks/` 下任何改动跑全套」规则：各模块只按自己的 watch 挑选。
9. 所有保留模块的 watch 补齐：加上 `checks/verify.d/<自己>.sh` 与 `checks/module-env.sh`；65 另补 `plugin/hooks/run-hook.cmd`。按需挑选准确是这套方案成立的前提。
10. 65 内部重构照做：fixture 改为并行子 shell，各用独立临时目录，失败数写文件后汇总，让按需命中时（含提交钩子）也快；检查项与判定标准一条不减。
11. 第二轮只改 `checks/` 下检查实现与调度：允许模块内部并行、减少进程启动；不允许跨运行缓存（每次真跑挑中的全部断言）。
12. 工作区没有改动、挑中 0 个模块时，打印「本次改动没有匹配到任何检查模块」并退出 0，不打印「全部通过」。

## 范围外

- 删除停用的检查模块文件与通知、状态栏相关代码：只停入口，文件保留。
- 改动 `tests/run.sh`。
- 修改通知判定与状态栏脚本本身的功能实现。
- 设置全量耗时上限或模块统一超时。
- 第二轮不优化 `80-module-picker`（41.2s）、`25-rules-sync`（34.4s）、`90-test-case-design`（10.9s）的内部逻辑：统一按需后它们只在被挑中时跑；内部耗时后续按需发起。
- 按文件变更缓存检查结果。
- 保留手动全跑入口（`--all` 一类）：不设，改成按需后不保留。
- 设置额外的兜底规则：不设；只有「改 `module-env.sh` 时因每个模块都 watch 它而挑中全部」这类按需挑选的自然结果。

## 触发条件

开发者在本地手动跑 `bash checks/verify.sh`（无参数，全量）时。

## 输入边界

入口参数保持现有形态：无参数跑全量；`--changed` 只跑被本次改动影响的模块；`--list` 只列出会跑哪些模块、不真跑；一个子串按模块文件名筛选。`--changed` 的改动范围（暂存、未暂存、未跟踪新文件）保持不变。

## 正常结果

全量并行跑完，按模块输出结果；全部通过时打印「全部通过」并退出 0。`--changed`、`--list`、子串筛选按原行为工作。

## 异常结果

任一模块失败时输出 `FAIL: ...`；其他模块继续跑完，最后汇总失败数并以非零退出；失败不重试。

## 验收口径

- `bash checks/verify.sh` 全量能跑完并给出汇总；`20`、`30`、`40`、`50` 四个模块不再执行。
- 通知与状态栏相关的运行时钩子不再运行；`SessionStart` 的规则注入仍正常；`skill-up-check` 两条钩子仍生效。
- 剩余模块并行执行：`10` 与 `25` 串行成一组，其余同时跑；不设并发上限。
- 失败汇总与非零退出行为保持不变；不重试。
- 保留的检查（`10`、`25`、`26`、`60`、`65`、`70`、`75`、`80`、`90`）照常通过。
- 全量耗时上限不设；认为慢时另行发起优化。
- 第二轮：无参数与 `--changed` 只跑按改动挑中的模块；`--list` 与子串筛选照常；干净工作区挑中 0 个时打印无匹配并退出 0。
- 第二轮：改某个检查模块的脚本只跑它自己；改 `module-env.sh` 跑全部 9 个；改入口只跑 watch 命中它的 `80`；「`checks/` 改动跑全套」不再存在。
- 第二轮：9 个保留模块的 watch 补齐各自实现与 `module-env.sh`，65 另补 `run-hook.cmd`；65 的检查项与判定标准一条不减，改后照常通过。
- 第二轮：65 按需命中时的耗时明显低于改造前的 91.3s，不设具体目标数字。
