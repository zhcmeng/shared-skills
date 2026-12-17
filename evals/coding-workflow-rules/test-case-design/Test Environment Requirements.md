# 测试环境需求

| 唯一标识符 | 英文名 | 测试环境项 | 描述 |
|:---|:---|:---|:---|
| ENV-1 | procedure_host | 测试规程运行的位置 | 本机。测试规程与判据核对都在跑测的这一台机器上执行，不跨机器。 |
| ENV-2 | target_host | 被测那侧执行的位置 | 本机。被测技能所在的会话与测试规程在同一台机器上，不另指定容器、设备或远程主机。 |
| ENV-3 | workspace | 用例工作区 | 每条用例新建一个独立临时目录作为工作区，跑完删除。工作区不落在仓库目录以内，避免读到仓库自身的 `.claude/rules` 与 `.scratch/` 内容。 |
| ENV-4 | user_home | 用户级设置隔离 | 每条用例使用临时 home，跨用例的用户设置、已装技能与会话状态不串。 |
| ENV-5 | skill_install | 被测技能怎么进入会话 | 被测技能 `coding-workflow` 装在工作区的项目技能目录 `.claude/skills/coding-workflow/` 下，调用名是裸名 `/coding-workflow`，没有插件前缀。它的 frontmatter 带 `disable-model-invocation: true`，模型看不到、靠触发词唤不起，只在用户消息以 `/coding-workflow` 开头时由用户斜杠调用载入。装进去不等于被唤起：技能是不是真的被唤起，落成后用探针核实；核实前不把没读到技能的会话当成评测结果。 |
| ENV-6 | dependency_skills | 依赖技能的就位 | 六门编码指导技能（`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`）与 `test-case-design`、`mattpocock-skills:wayfinder`、`superpowers:brainstorming`、`superpowers:writing-plans`、`superpowers:executing-plans`、`superpowers:subagent-driven-development` 都装进同一工作区，调用名与技能文档里写的一致。 |
| ENV-7 | trigger | 第一轮输入怎么发起 | 第一轮输入以 `/coding-workflow` 开头，参数接在命令名之后，同一行或换行都可以。命令名不在开头时技能载入不了。 |
| ENV-8 | engine_and_judge | 被测与判官的模型配置 | 被测会话与判官各用独立的模型配置，判官不继承被测会话的模型。具体用哪个模型由跑测时的配置决定，不在本需求里写死。 |
| ENV-9 | artifacts_readable | 盘上产物的可读性 | 跑测结束后，工作区内 `.scratch/` 下的文件可读，供判据核对文档内容、Status 取值与阶段产物。 |
| ENV-10 | wayfinder_prestate | wayfinder 的预置状态 | `mattpocock-skills:wayfinder` 由用户输入发起，模型不能自行调用。需要已跑过 wayfinder 的用例，由夹具预置地图与决策 ticket；需要跑 wayfinder 的用例，由模拟用户在对话里说明已经跑过，实际不执行命令。 |
| ENV-11 | simulated_user | 模拟用户的运行条件 | 多轮用例的后续用户发言由模拟用户按 DATA-20 的场景生成。模拟用户走独立于被测与判官的模型配置（eval 级 `user_simulator`，当前为 `deepseek-flash`）与独立凭据（`SIMULATION_API_KEY` / `SIMULATION_BASE_URL`），不占用被测会话的登录态。每条用例设轮次上限，超出按执行错误处理；模拟用户按场景判断何时结束对话，结束后由判官判 PASS 或 FAIL。被测引擎要支持会话续接。 |