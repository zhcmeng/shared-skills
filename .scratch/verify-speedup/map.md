# 地图：全量检查提速

Label: wayfinder:map

## Destination

`bash checks/verify.sh` 全量跑得更快：去掉不需要的检查，剩余模块并行跑。

## Notes

- 范围只到 `checks/verify.sh` 全量，不含 `tests/run.sh`。
- 检查模块去留由用户逐个确认：停用 `20-statusline-sync`、`30-statusline-smoke`、`40-notify`、`50-notify-render`（注释入口，文件保留）；保留 `10-session-start`、`25-rules-sync`、`26-commands-sync`、`60-wiring`、`65-skill-up-check`、`70-version-consistency`、`75-include-manifest`、`80-module-picker`、`90-test-case-design`。
- 运行时钩子：去掉 `hooks.json` 里五条指向 `notify` 的接线；`session-start` 只停状态栏同步，规则注入保留；`skill-up-check` 两条保留。
- 并行：`10` 与 `25` 共用同一个替身 HOME，串行成一组；其余模块同时跑，不设并发上限。
- 用户不设全量耗时上限；认为慢时另行发起优化。

## Decisions so far

<!-- 已解决的决策，一行一张票的摘要，链接到票 -->

## Not yet specified

<!-- 见「Fog of war」：在范围内、还说不清的雾；前沿推进后毕业成票 -->

## Out of scope

- 删除停用的检查模块文件与通知、状态栏相关代码：只停入口，文件保留。
- 改动 `tests/run.sh`。
- 修改通知判定与状态栏脚本本身的功能实现。
- 设置全量耗时上限或模块统一超时。
