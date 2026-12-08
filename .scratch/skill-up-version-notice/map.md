# 地图：skill-up 版本不匹配时提示

Label: wayfinder:map

## Destination

shared-skills 插件的 hook 在模型调用 skill-up 之前，检测本机 skill-up CLI 与 test-case-design 声明的配套版本是否一致。不一致就当场说出来：本机旧于声明，拦住这次调用并给升级命令；本机新于声明，放行并警告。不自动升级。不调用 skill-up 时不发生任何检查。

做完之后，用户机器上「CLI 版本与声明不一致」这件事在跑评测前会被主动说出来并挡住，不再靠人自己想到去跑 `skill-up --version`。

## Notes

- 领域：Claude Code 插件 hook、Agent Skill、skill-up 评测 CLI。涉及的仓库文件在 `plugin/hooks/`、`plugin/rules/`、`plugin/skills/test-case-design/`、`checks/verify.d/`、`tests/test-case-design/`。
- 动手前先读 `plugin/hooks/session-start` 与 `plugin/hooks/hooks.json`：hook 现在是同步执行，脚本里写明任何异常都静默退出、不阻塞会话，新增的检测段要守这条。
- 写给人看的文字按 `plugin/skills/plain-language/rules.md` 的要求写，提示文案也一样。
- 动了 `plugin/` 下的东西，交付前按仓库 README「维护」一节抬版本号。
- 留给阶段设计定的两处（不影响目的地，实现时定）：提示里「取上游 skill-upper 技能」那条命令的具体写法；提交前检查并入 `checks/verify.d/90-test-case-design.sh` 还是新开一块。
- 本轮全部决定来自 2026-12-07 的对话，票里记的是当时的选择与理由。检测点在这一天从会话启动改为调用 skill-up 之前。

## Decisions so far

- [检测放在哪、拿什么当基准](issues/01-detect-where-and-baseline.md): 插件的 PreToolUse hook 在调用 skill-up 之前检测；基准是 test-case-design 声明的配套 CLI 版本，写在技能根的 `compat.env`；拿不到确切版本或本机旧于声明就拦住，新于声明只警告。
- [提示怎么显示、提示什么](issues/02-notify-what-and-how.md): 拦住时 `deny`，理由给模型，同一句用 `systemMessage` 给用户；本机新于声明不拦只警告；提示带补法或升级命令。
- [动作边界：只提示，不升级](issues/03-action-boundary.md): 不自动升级、不改用户文件；hook 唯一的动作是拦住那一次调用（拿不到确切版本或旧于声明）。备份覆盖、后台执行、升级后校验、关闭开关、失败重试全部作废。
- [上游技能版本管不管](issues/04-skill-version-tracking.md): 不判断技能版本，只看 `~/.claude/skills/skill-upper/` 在不在。
- [与 0.16.0 适配计划的衔接](issues/05-coordination-with-adaptation.md): 适配不并进本图；适配阶段 2 要一并改声明文件；加一道四处版本一致的提交前检查。
- [常驻规则](issues/06-standing-rule.md): 不加。检查和提示都由 hook 完成，规则靠模型自觉。

## Not yet specified

（空）

## Out of scope

- test-case-design 从 v0.14.0 对到 v0.16.0：已有自己的地图与四阶段计划，见 [skill-up v0.16.0 适配 test-case-design](../skill-up-test-case-design-adaptation/map.md)，四个阶段都还没开始。
