# 入口 slash 命令的正文与两处落点

Type: grilling
Status: resolved

## Question

定下 `/coding-workflow` 入口 slash 命令的正文与落点：

- 正文写什么：何时用（用户调用时）；调用即授权模型自行加载 wayfinder 等后续技能；完整顺序（wayfinder → 需求环节 → `plan.md` → 设计阶段 → builder check → `writing-plans` → 执行）；缺输入怎么办；跳过环节只在用户明确批准时发生。
- 两处落点：插件命令目录与本仓库 `.claude/commands/coding-workflow.md`；两处是复制一份、各写一份，还是以其中一份为准。
- 与现有规则的关系：`plugin/rules/coding-workflow-trigger.md` 的「模型不能自行调用 wayfinder」是否要为入口授权补一句；`plugin/rules/coding-workflow.md` 是否要提一句入口。
- 命令的 frontmatter 与参数占位符怎么写。

产出：定稿的正文结构与落点决定。

## Answer

- **落点**：`plugin/commands/coding-workflow.md`（调用名 `/shared-skills:coding-workflow`）与 `.claude/commands/coding-workflow.md`（调用名 `/coding-workflow`），两处都是命令文件，逐字一致。
- **正文（定稿）**：

  ```text
  调用本命令即要求你按 `coding-workflow` 规则走完整流程。先确认当前需求是否已经跑过 wayfinder：没有，就要求用户输入 `/mattpocock-skills:wayfinder` 并等待，不能代替用户输入或自行调用该技能；已经跑过，就从需求环节继续。之后依次完成 `plan.md`、设计阶段（builder check 与用户批准）、`writing-plans` 与执行；缺输入向用户提问，未经用户明确批准不得跳过任何环节。
  ```

- **frontmatter**：`description` 说明入口用途；`disable-model-invocation: true`，只有用户输入命令才触发；`argument-hint: "[需求描述]"`。
- **两份副本**：`.claude/commands/coding-workflow.md` 是源；`plugin/commands/coding-workflow.md` 是随插件分发的产物，由 `checks/verify.d/26-commands-sync.sh` 从源同步（内容一致跳过，源里删掉的命令产物也删）。检查脚本代改产物，与 `25-rules-sync.sh` 的「只校验不代改」不同。
- **修订（2026-12-13）**：原先定的是「两处各存一份逐字相同的文件，检查脚本只比对」，用户改为「`.claude/commands/` 为源，插件命令由脚本同步」。
- **trigger 规则**：`plugin/rules/coding-workflow-trigger.md` 删掉「模型不能自行调用，」半句，保留「需求到手后先请用户输入 `/mattpocock-skills:wayfinder`」。原因：wayfinder 的 `SKILL.md` 声明了 `disable-model-invocation: true`，模型不能自行调用是 Claude Code 层面的限制，规则里不必再写。项目级副本 `.claude/rules/coding-workflow-trigger.md` 同步。
- **`coding-workflow` 规则**：不改。命令正文已经指向规则，规则不需要反向知道入口。
- **查实的事实**：`C:\Users\Administrator\.claude\skills\wayfinder\SKILL.md` 的 frontmatter 有 `disable-model-invocation: true`；入口不能承诺代替用户调用 wayfinder。
