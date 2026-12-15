# 测试环境需求

| 唯一标识符 | 英文名 | 测试环境项 | 描述 |
|:---|:---|:---|:---|
| ENV-1 | procedure_host | 测试规程运行环境：本机 | 测试规程在本机跑。规程把每条用例摆成一次独立的模型会话，会话由本机的评测工具拉起。与生产环境的偏离：本项评测不连外部服务、不装依赖，本机环境即可完整代表被测行为的运行条件 |
| ENV-2 | system_under_test_host | 被测那侧执行环境：本机 | 被测的模型会话也在本机跑，与 ENV-1 同一台机器。评测工作区在本机磁盘上，会话读写的文件、会话记录都落在本机 |
| ENV-3 | eval_workspace | 评测工作区：每条用例一个独立临时目录 | 每条用例起一个新的临时目录作为工作区，只铺该用例前置条件里列出的 DATA 文件；用例跑完连同目录一起删掉，下一条用例不受上一条影响。被测技能按 ENV-12 装进工作区后算工作区的一部分，跑完随工作区删除。临时目录的根不落在用户目录与仓库目录下：工作区若建在用户目录下，被测会话会沿工作目录往上找到用户目录的 `.claude/rules/`，把用户的全局规则当成项目指令载入（判官会话同样）；建在仓库目录下会载入仓库的 `CLAUDE.md` 与 `.claude/rules/` |
| ENV-12 | skill_under_test_invoked | 被测技能装进工作区，并由用户输入触发 | `coding-workflow` 技能（`SKILL.md` 与它带的 `plan.md` 骨架）在被测会话的项目技能目录 `.claude/skills/coding-workflow/` 下就位，调用名是裸名 `/coding-workflow`，没有插件前缀；被测会话的第一轮输入以 `/coding-workflow` 开头，同一行后面接用户要说的那句话，技能随这条输入载入。评测环境的会话带 `disableAllHooks` 起、钩子一律不生效，技能不靠钩子注入。落成时先跑一条探针用例，读 `outputs/agent/run/<id>.jsonl` 看有没有 `<command-name>/coding-workflow` 与带 `isMeta` 的技能正文，再看回复是否读出技能内容（比如输入 `/coding-workflow 新需求到手，第一步做什么？` 时答出请用户跑 wayfinder）；没有标记或没有技能正文就是技能没被唤起，先改输入，再谈判据，读不到就停在落成这步报告，不把没读到技能的会话当成评测结果 |
| ENV-5 | third_party_skills | 第三方技能就位 | `mattpocock-skills`（至少含 wayfinder）与 `superpowers`（至少含 brainstorming、writing-plans、executing-plans）按各自已安装的插件版本就位。评测只判模型有没有按技能请用户调用它们、有没有调用它们，不判它们自身的行为 |
| ENV-6 | shared_skills_installed | 六门编码指导技能与测评设计技能就位 | `shared-skills` 插件的当前版本就位：`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`，另加测评阶段用的 `test-case-design`。用例前置里「读清单」「按模板整理」「给判据」都靠这些技能提供内容，缺一门时相关用例判不成立；TC-35 的测评设计靠 `test-case-design`，缺它时模型只能自己写测评设计，那条用例判不成立 |
| ENV-7 | judge_materials | 判官材料 | 每条用例跑完，判的人要拿到三样：模型每一轮的回复、工作区跑完与跑前的差异（含文件内容）、被测会话的记录（含读了哪些文件、调了哪个技能、有没有派子代理）。判据落在「要读执行过程」那一层的用例，三样缺一不可；只落在输出上的用例，前两样就够 |
| ENV-8 | bash_runtime | bash 运行环境：本机 | 被测脚本用 bash 执行，测试代码也用 bash 写、用 bash 跑。本机 Git Bash 5.x 即可；脚本按 bash 3.2 的语法写，换到自带 bash 3.2 的机器上也能跑。与生产环境的偏离：无，测试项就是本机脚本 |
| ENV-9 | eval_tool_validate | 评测工具的校验子命令可用 | 本机装有评测工具，它的校验子命令能加载生成的本地配置、报出配置是否有效，退出码 0 表示有效。工具名与命令按评测材料目录里实施方案写的实际命令。校验不连外部服务 |
| ENV-10 | real_skill_cache | 真实第三方技能缓存就位 | 本机用户目录下的插件缓存里有 wayfinder、brainstorming、writing-plans、executing-plans 四个技能目录，各含 `SKILL.md`；准备脚本对真实评测配置文件替换后，四条路径都能通过存在性校验。版本号以本机缓存里的实际版本为准，DATA-22 里的版本号与评测配置文件保持同一版本 |
| ENV-11 | fresh_checkout | 新检出位置：仓库的一份临时副本 | 把仓库复制到另一个临时目录作为新检出位置，不含 `.tmp/`、`evals/coding-workflow-rules/runs/` 与本地配置文件；TC-56 在那里执行准备脚本与校验，跑完删掉。版本控制元数据可以一并复制 |

ENV-1 与 ENV-2 是第 0 步判下的测试运行环境，来源记 `技能定的`。ENV-3、ENV-5 至 ENV-12 按用例与规程的需要补。

ENV-12 只保证技能随 `/coding-workflow` 这条输入进上下文，不验证技能在真实会话里的发现与唤起机制。探针用例落成时放进 `cases/` 之外单独跑一次，不占验收用例的编号。
