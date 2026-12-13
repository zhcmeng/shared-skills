# plan：全量检查提速

按设计依赖拆成三个阶段。阶段 1、2 是全局设计，阶段 3 的详细设计依赖它们的结论；入口改造与运行时钩子改动设计上无关，合并在阶段 3。

## 阶段 1：架构设计（全局）

- **目的与适用性**：适用。依据：检查模块从「被入口 source 进同一个 shell、共享 `fail`、`scratch_dir`、`scratch_file`、`test_home` 等变量」改为独立进程并行执行，模块划分、模块与入口的依赖方向、入口的调度职责都变了；停用模块的机制也落在入口。涉及架构层职责中的模块划分、依赖方向、变化范围。
- **产物**：`architecture-design.md`（`superpowers:brainstorming` + `shared-skills:architecture-design` + `shared-skills:language-idioms`），Status 走到 `frozen`。
- **要定的事**：模块与入口的接口（独立进程怎么拿到临时目录、替身 HOME 一类设施）；失败数与输出怎么汇总；`10`/`25` 串行组怎么表达；停用模块的机制（跳过名单放在哪、注释成什么形式）；`80-module-picker` 怎么适配入口改动。
- **验收**：技术检查（builder check）通过；用户批准；`architecture-design.md` 的 Status 为 `frozen`。

## 阶段 2：高层设计（全局）

- **目的与适用性**：适用。依据：一次全量检查从入口启动、挑模块、并行执行到汇总退出，是横跨入口与各模块进程的完整场景数据流；模块把结果汇报给入口属于新的通信协议。
- **产物**：`high-level-design.md`（`superpowers:brainstorming` + `shared-skills:high-level-design` + `shared-skills:language-idioms`），Status 走到 `frozen`。
- **要定的事**：全量检查的完整数据流；并行调度的时序与结果收集；输出顺序；失败汇总与退出码；`--changed`、`--list`、子串筛选在新入口下的行为。
- **验收**：技术检查通过；用户批准；Status 为 `frozen`。

## 阶段 3：详细设计（入口改造与运行时钩子）

- **产物**：`stages/stage-design-3.md`（`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms`）、`stages/stage-plan-3.md`（`superpowers:writing-plans`）。
- **改的文件**：
  - `checks/verify.sh`：停用模块的机制、并行执行、失败汇总、`10`/`25` 串行组、`module-env.sh` 的引入；`--changed`、`--list`、子串筛选保持原行为。
  - `checks/module-env.sh`（新建）：路径变量、`fail`、`scratch_dir`、`scratch_file`、`init_env`、退出处理与信号 trap。
  - 9 个保留检查模块（`10`、`25`、`26`、`60`、`65`、`70`、`75`、`80`、`90`）：改为 `source` `module-env.sh`、调用 `init_env`；`60` 去掉通知相关断言，保留 `SessionStart` 存在性与 `skill-up-check` 两条接线的校验；`80` 适配入口改动；各模块文件头注释同步。
  - `plugin/hooks/hooks.json`：去掉 `UserPromptSubmit`、`Stop`、`PreToolUse`/`AskUserQuestion`、`PostToolUse`、`Notification` 五条 `notify` 接线。
  - `plugin/hooks/session-start`：注释状态栏同步，规则注入保留，注释同步。
  - `README.md`、`CLAUDE.md`、`.githooks/pre-commit`：检查清单、耗时描述、安装说明、状态栏与通知相关旧表述按改动后的事实更新。
- **要定的事**：停用模块的注释形式与入口跳过方式；并行进程的失败收集与输出排序；`10`/`25` 串行组的实现；`60-wiring` 的断言集；`session-start` 注释掉的范围；`80` 的适配点；结果文件 `.fails`/`.exit` 的写出与读取。
- **验收**：`bash checks/verify.sh` 全量跑通并打印「全部通过」；`20`、`30`、`40`、`50` 不再执行；`--changed`、`--list`、子串筛选行为不变；规则注入正常；`skill-up-check` 两条钩子仍生效；`80` 通过；剩余模块并行执行。

## 交付

- 抬版本号：本次动了 `plugin/hooks/hooks.json` 与 `plugin/hooks/session-start`，`plugin/` 有实际变动，`plugin/.claude-plugin/plugin.json` 与仓库根 `.claude-plugin/marketplace.json` 一起抬最后那位。
- **验收**：`bash checks/verify.sh version-consistency` 通过。
