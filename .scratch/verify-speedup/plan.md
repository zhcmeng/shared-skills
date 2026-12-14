# plan：全量检查提速

按设计依赖拆成四个阶段。阶段 1、2 是全局设计，阶段 3、4 的详细设计依赖它们的结论；入口改造与运行时钩子改动设计上无关，合并在阶段 3。第一轮的阶段 3 已执行完；第二轮（统一按需与 65 内部并行重构）更新阶段 1、2 的全局设计，并新增阶段 4。

## 阶段 1：架构设计（全局）

- **目的与适用性**：适用。依据：检查模块从「被入口 source 进同一个 shell、共享 `fail`、`scratch_dir`、`scratch_file`、`test_home` 等变量」改为独立进程并行执行，模块划分、模块与入口的依赖方向、入口的调度职责都变了；停用模块的机制也落在入口。涉及架构层职责中的模块划分、依赖方向、变化范围。
- **产物**：`architecture-design.md`（`superpowers:brainstorming` + `shared-skills:architecture-design` + `shared-skills:language-idioms`），Status 走到 `frozen`。
- **要定的事**：模块与入口的接口（独立进程怎么拿到临时目录、替身 HOME 一类设施）；失败数与输出怎么汇总；`10`/`25` 串行组怎么表达；停用模块的机制（跳过名单放在哪、注释成什么形式）；`80-module-picker` 怎么适配入口改动。
- **第二轮更新**：入口参数契约从「无参数 = 全量」改为「无参数与 `--changed` 都按改动挑选」；删除「`checks/` 改动跑全套」。涉及架构层职责中的入口参数契约与变化范围。文档退回 `draft`，重新走技术检查与用户批准。
- **第二轮要定的事**：按需挑选对 `80-module-picker` 的复制夹具与「入口参数是既有契约」这条外部约束的表述怎么改；删除 `checks/` 跑全套后，兜底行为只由各模块 watch 承担这一点怎么落进架构约束。
- **验收**：技术检查（builder check）通过；用户批准；`architecture-design.md` 的 Status 为 `frozen`。

## 阶段 2：高层设计（全局）

- **目的与适用性**：适用。依据：一次全量检查从入口启动、挑模块、并行执行到汇总退出，是横跨入口与各模块进程的完整场景数据流；模块把结果汇报给入口属于新的通信协议。
- **产物**：`high-level-design.md`（`superpowers:brainstorming` + `shared-skills:high-level-design` + `shared-skills:language-idioms`），Status 走到 `frozen`。
- **要定的事**：全量检查的完整数据流；并行调度的时序与结果收集；输出顺序；失败汇总与退出码；`--changed`、`--list`、子串筛选在新入口下的行为。
- **第二轮更新**：「全量检查」场景取消，无参数与 `--changed` 合并为「按改动挑选」一个场景；数据流删除 `mode=full` 与 `checks/` 前缀跑全套的分支；空结果处理按需求改为「挑中 0 个打印无匹配并退出 0」。文档退回 `draft`，重新走技术检查与用户批准。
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

## 阶段 4：详细设计（第二轮：统一按需与 65 内部并行重构）

- **目的**：把第二轮决策落到入口、各模块 watch 与 `65` 的内部实现。详细设计依赖阶段 1、2 第二轮更新后的结论。
- **产物**：`stages/stage-design-4.md`（`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms`）、`stages/stage-plan-4.md`（`superpowers:writing-plans`）。
- **改的文件**：
  - `checks/verify.sh`：无参数与 `--changed` 都按改动挑选模块；删除「`checks/` 改动跑全套」；挑中 0 个时打印「本次改动没有匹配到任何检查模块」并退出 0；`--list` 单独使用按改动列出（等价 `--list --changed`）；子串筛选保持原行为。
  - 9 个保留检查模块（`10`、`25`、`26`、`60`、`65`、`70`、`75`、`80`、`90`）的 `# watch:` 行：补 `checks/verify.d/<自己>.sh` 与 `checks/module-env.sh`；`65` 另补 `plugin/hooks/run-hook.cmd`。
  - `checks/verify.d/65-skill-up-check.sh`：fixture 改为并行子 shell，各用独立临时目录，失败数写文件后汇总；检查项与判定标准一条不减。
  - `checks/verify.d/80-module-picker.sh`：断言适配按需挑选（无参数不再触发全量），watch 收窄为入口、`module-env.sh` 与自身实现。
  - `README.md`、`CLAUDE.md`：把「无参数跑全部模块」的描述改为「无参数与 `--changed` 都按改动挑选」；另把「全量按需手动跑」这类已不成立的说法一并改掉（`.githooks/pre-commit` 的注释、`nonfunctional-requirements.md` 的「性能上限」两条）。
  - 执行记录（任务 4）：执行时 `README.md` 已精简为版本、技能与常驻规则清单、安装三节，`CLAUDE.md` 也只剩插件发布规则，两处描述无参数行为与「全量」的句子已不在；按计划不新增描述。`.githooks/pre-commit` 第 5 行已改为「不跑 \`tests/run.sh\`——技能测试按需手动跑。」
- **要定的事**：入口怎么把无参数与 `--changed` 合并成同一条挑选路径；空结果的打印与退出；`# watch:` 行的补法；`65` 并行 fixture 的分组、临时目录分配与失败汇总；`80` 的断言怎么跟着改。
- **验收**：干净工作区无参数跑 → 挑中 0 个、打印无匹配、退出 0；改某个检查模块只跑它自己；改 `module-env.sh` 跑全部 9 个；改入口只跑 watch 命中它的 `80`；`--changed`、`--list` 与子串筛选照常；`65` 按需命中时耗时明显低于 91.3s，检查项与判定标准一项不减且通过；提交钩子照常工作。

## 交付

- 第一轮：动了 `plugin/hooks/hooks.json` 与 `plugin/hooks/session-start`，`plugin/` 有实际变动，`plugin/.claude-plugin/plugin.json` 与仓库根 `.claude-plugin/marketplace.json` 一起抬最后那位。
- 第二轮：只改 `checks/` 下实现与调度，`plugin/` 无实际变动，不抬版本号。
- **验收**：`bash checks/verify.sh version-consistency` 通过。
