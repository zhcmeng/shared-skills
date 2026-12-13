# 需求：coding-workflow 入口命令

Status: ready

## 范围内

- 新增 `/coding-workflow` 入口 slash 命令，让用户主动调用后，模型按 `coding-workflow` 规则走完整流程。
- 两个落点：
  - `.claude/commands/coding-workflow.md`：源文件，本仓库自用，调用名 `/coding-workflow`。
  - `plugin/commands/coding-workflow.md`：随插件分发，调用名 `/shared-skills:coding-workflow`；由检查脚本从源同步，不手工维护。
- 命令 frontmatter：`description`、`disable-model-invocation: true`、`argument-hint: "[需求描述]"`。
- 命令正文：调用后要求模型按 `coding-workflow` 规则走完整流程；先确认当前需求是否已经跑过 wayfinder，没有就要求用户输入 `/mattpocock-skills:wayfinder` 并等待，不能代替用户输入或自行调用；已经跑过就从需求环节继续；之后依次完成 `plan.md`、设计阶段（builder check 与用户批准）、`writing-plans` 与执行；缺输入向用户提问；未经用户明确批准不得跳过任何环节。
- 修改 `plugin/rules/coding-workflow-trigger.md` 与 `.claude/rules/coding-workflow-trigger.md`：删掉「模型不能自行调用，」半句，保留「需求到手后先请用户输入 `/mattpocock-skills:wayfinder`」，两份逐字一致。
- 检查与离线包：`include.json` 加 `plugin/commands`；`checks/verify.d/26-commands-sync.sh` 把 `.claude/commands/` 同步到 `plugin/commands/`；`75-include-manifest.sh` 覆盖 `plugin/commands`。

## 范围外

- 不改 `plugin/rules/coding-workflow.md` 的环节顺序与产物要求。
- 不在常驻规则里加「模型不得自行归类」的主防线。
- 不把 README 的维护节当作规则依据；不改 README 的维护节。
- 入口不代替用户输入 wayfinder：wayfinder 的 `SKILL.md` 有 `disable-model-invocation: true`，模型不能自行调用。

## 触发条件

- 用户在本仓库输入 `/coding-workflow`。
- 用户安装插件后输入 `/shared-skills:coding-workflow`。

## 输入边界

- 命令后可以带可选的需求描述（`argument-hint` 为 `[需求描述]`）。
- 不带参数时，模型向用户提问需求。
- 当前需求是否已经跑过 wayfinder，由模型确认；具体判定方式需求里没有给。

## 正常结果

- 模型按 `coding-workflow` 规则依次完成需求环节、`plan.md`、设计阶段（builder check 与用户批准）、`writing-plans` 与执行。
- 模型不跳过任何环节。

## 异常结果

- 当前需求还没跑过 wayfinder：模型要求用户输入 `/mattpocock-skills:wayfinder` 并等待，不代替用户输入，也不自行调用该技能。
- 缺少输入：模型向用户提问。
- 用户要求跳过某个环节：没有用户明确批准时不跳，批准后才可跳。

## 验收口径

- 本仓库输入 `/coding-workflow` 可以触发命令；插件安装后输入 `/shared-skills:coding-workflow` 可以触发。
- 命令 frontmatter 有 `disable-model-invocation: true`，模型不能自行调用。
- 跑检查后，`plugin/commands/coding-workflow.md` 与 `.claude/commands/coding-workflow.md` 内容一致；源里删掉的命令，插件目录里的副本也删掉。
- 两份 `coding-workflow-trigger.md` 逐字一致，且不再含「模型不能自行调用」。
- `bash checks/verify.sh` 通过。
- 用这个入口重走 `architecture-design-doc-format` 改造时，模型从需求环节开始，不跳过环节。
