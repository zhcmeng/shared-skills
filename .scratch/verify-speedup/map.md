# 地图：全量检查提速

Label: wayfinder:map

## Destination

`bash checks/verify.sh` 全量持续变快。第一轮（停用模块、模块并行）已完成；第二轮先解决大头 `65-skill-up-check`（91s，占全量九成），之后按需处理 80、25、90。

## Notes

- 范围只到 `checks/verify.sh` 全量，不含 `tests/run.sh`。
- 检查模块去留由用户逐个确认：停用 `20-statusline-sync`、`30-statusline-smoke`、`40-notify`、`50-notify-render`（注释入口，文件保留）；保留 `10-session-start`、`25-rules-sync`、`26-commands-sync`、`60-wiring`、`65-skill-up-check`、`70-version-consistency`、`75-include-manifest`、`80-module-picker`、`90-test-case-design`。
- 运行时钩子：去掉 `hooks.json` 里五条指向 `notify` 的接线；`session-start` 只停状态栏同步，规则注入保留；`skill-up-check` 两条保留。
- 并行：`10` 与 `25` 共用同一个替身 HOME，串行成一组；其余模块同时跑，不设并发上限。
- 用户不设全量耗时上限；认为慢时另行发起优化。
- 第二轮（统一按需）：所有保留模块统一按需执行，无参数与 `--changed` 都按改动挑选，不再有手动全跑入口；`--list` 与子串筛选保留。删除「`checks/` 改动跑全套」规则；各模块 watch 补 `checks/verify.d/<自己>.sh` 与 `checks/module-env.sh`（65 另补 `run-hook.cmd`）。检查项与判定标准一项不减；不允许跨运行缓存；65 内部重构为并行 fixture，按需命中时也快。

## Decisions so far

- 第二轮范围：只改 `checks/` 下检查实现与调度，检查项与判定标准一项不减。
- 第二轮缓存：不允许跨运行缓存，提速只来自单次运行内的并行与减少进程启动。
- 第二轮 65 重构：接受把 fixture 改为并行子 shell，断言不变。
- 第二轮顺序：先解决大头 65。
- 第二轮触发方式：所有保留模块统一按需执行；无参数与 `--changed` 等价于按改动挑选；不保留手动全跑入口；删除「`checks/` 改动跑全套」规则，各模块 watch 补自身实现与 `module-env.sh`；65 另补 `run-hook.cmd`。
- 第二轮空结果：挑中 0 个模块时打印「本次改动没有匹配到任何检查模块」并退出 0，不打印「全部通过」。
- 模块单独耗时（并行测，含争用）：65 91.3s、80 41.2s、25 34.4s、90 10.9s、10 6.4s、26/60/70/75 各 1.4–1.6s。

## Not yet specified

<!-- 见「Fog of war」：在范围内、还说不清的雾；前沿推进后毕业成票 -->

## Out of scope

- 删除停用的检查模块文件与通知、状态栏相关代码：只停入口，文件保留。
- 改动 `tests/run.sh`。
- 修改通知判定与状态栏脚本本身的功能实现。
- 设置全量耗时上限或模块统一超时。
