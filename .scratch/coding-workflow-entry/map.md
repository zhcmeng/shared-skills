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
- 仓库目前没有 `plugin/commands/` 与 `.claude/commands/` 目录，也没有 slash 命令先例；插件是否随包分发命令、清单与检查要不要覆盖，待查证。

## Decisions so far

- [入口 slash 命令的正文与两处落点](issues/01-command-body.md)：`.claude/commands/` 为源，插件命令由检查脚本同步；正文定稿；trigger 规则删「模型不能自行调用」半句，保留用户输入 wayfinder 的要求。

## Not yet specified

- 插件清单（`include.json`、`plugin.json`）与 `checks/verify.d/75-include-manifest.sh` 是否需要登记与检查命令，等查证后定。

## Out of scope

- 改 README 的维护节。
- 在常驻规则里加「模型不得自行归类」的主防线（用户选了入口方案）。
- 改 `coding-workflow` 规则里的环节顺序与产物要求。
