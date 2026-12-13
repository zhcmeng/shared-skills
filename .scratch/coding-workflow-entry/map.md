# coding-workflow 入口命令

## Destination

新增 `/coding-workflow` 入口 slash 命令：用户调用即授权模型按 `coding-workflow` 规则走完整流程（wayfinder → 需求环节 → `plan.md` → 设计阶段 → builder check → `writing-plans` → 执行），不得跳过环节；命令同时放进插件命令目录与本仓库自用命令目录。

## Notes

- 制图前已定（来自 grill）：
  - 命令名 `coding-workflow`，调用方式 `/coding-workflow`。
  - 调用即要求模型一路执行完；wayfinder 仍由用户输入（该技能声明了 `disable-model-invocation: true`，模型不能自行调用）；缺输入就问用户；跳过整段或某个环节只在用户明确批准时发生。
  - 落点两处：`plugin/commands/coding-workflow.md`（随插件发给所有工程，调用名 `/shared-skills:coding-workflow`）与 `.claude/commands/coding-workflow.md`（本仓库自用，调用名 `/coding-workflow`）。
  - 旧改造的回退重走排在入口建成之后，用这个入口当第一次使用。
- 现有规则：`plugin/rules/coding-workflow-trigger.md` 写「模型不能自行调用 wayfinder」；`plugin/rules/coding-workflow.md` 写完整顺序与各环节产物。入口的授权声明要与这两份规则不冲突。
- 新增命令属于新增功能，版本号抬中间位。
- 用户明确不要的方向：不往常驻规则里加「任何工作都算需求、模型不得自行归类」的主防线；不把 README 的维护节当作规则依据。
- 已查证：插件随包分发 `plugin/commands/`；`include.json` 列 `plugin/commands`，`checks/verify.d/75-include-manifest.sh` 覆盖该目录。

## Decisions so far

- [入口 slash 命令的正文与两处落点](issues/01-command-body.md)：`.claude/commands/` 为源，插件命令由检查脚本同步；正文定稿；trigger 规则删「模型不能自行调用」半句，保留用户输入 wayfinder 的要求。
- [实现入口命令](issues/04-implement-entry.md)：入口命令两处落地，产物由 `26-commands-sync.sh` 从源同步（代改、幂等、删源清产物）；trigger 规则两处一致；离线包清单与 75 检查覆盖命令目录。
- [发布与检查](issues/03-release.md)：版本号 1.44.0 两处一致；README 技能表格不适用（新增的是命令）；离线包清单与 75 的报错路径实测通过；全量检查通过。

## Not yet specified


## Out of scope

- 回退 `architecture-design-doc-format` 改造并用入口重走（[票](issues/02-rebuild-old-change.md)）：用户明确不需要（2026-12-13）。
- 改 README 的维护节。
- 在常驻规则里加「模型不得自行归类」的主防线（用户选了入口方案）。
- 改 `coding-workflow` 规则里的环节顺序与产物要求。
