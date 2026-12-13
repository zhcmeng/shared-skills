# 需求：全量检查提速

Status: ready

## 范围内

1. 让 `bash checks/verify.sh` 的全量跑得更快：去掉不需要的检查，剩余检查模块并行跑。
2. 停用检查模块 `20-statusline-sync`、`30-statusline-smoke`、`40-notify`、`50-notify-render`：注释掉、入口不进入，文件保留。
3. 去掉运行时钩子：`plugin/hooks/hooks.json` 里 `UserPromptSubmit`、`Stop`、`PreToolUse`/`AskUserQuestion`、`PostToolUse`、`Notification` 五条指向 `notify` 的接线；`session-start` 里的状态栏同步注释掉，规则注入保留。
4. `60-wiring` 改为只验 `SessionStart` 存在与 `skill-up-check` 的 `Bash`、`PowerShell` 两条接线，去掉通知相关断言。
5. 剩余检查模块并行跑：`10-session-start` 与 `25-rules-sync` 共用同一个替身 HOME，串行成一组；其余模块同时跑，不设并发上限。
6. 保留 `10-session-start`、`25-rules-sync`、`26-commands-sync`、`60-wiring`、`65-skill-up-check`、`70-version-consistency`、`75-include-manifest`、`80-module-picker`、`90-test-case-design`；`skill-up-check` 的 `Bash`、`PowerShell` 两条钩子保留。

## 范围外

- 删除停用的检查模块文件与通知、状态栏相关代码：只停入口，文件保留。
- 改动 `tests/run.sh`。
- 修改通知判定与状态栏脚本本身的功能实现。
- 设置全量耗时上限或模块统一超时。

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
