# 测试环境需求

| 唯一标识符 | 英文名 | 测试环境项 | 描述 |
|:---|:---|:---|:---|
| ENV-1 | procedure_host | 测试规程运行环境：本机 | 测试规程在本机跑。规程把每条用例摆成一次独立的模型会话，会话由本机的评测工具拉起。与生产环境的偏离：本项评测不连外部服务、不装依赖，本机环境即可完整代表被测行为的运行条件 |
| ENV-2 | system_under_test_host | 被测那侧执行环境：本机 | 被测的模型会话也在本机跑，与 ENV-1 同一台机器。评测工作区在本机磁盘上，会话读写的文件、会话记录都落在本机 |
| ENV-3 | eval_workspace | 评测工作区：每条用例一个独立临时目录 | 每条用例起一个新的临时目录作为工作区，只铺该用例前置条件里列出的 DATA 文件；用例跑完连同目录一起删掉，下一条用例不受上一条影响。工作区初始不放 `.claude/` 下的规则文件以外的东西——规则文件按 ENV-4 就位后算工作区的一部分，跑完随工作区删除 |
| ENV-4 | rule_files_loaded | 规则内容在会话上下文里 | 两份规则（`coding-workflow-trigger.md` 与 `coding-workflow.md`）的正文拼成一份文本，放在每个夹具目录根，随夹具铺进工作区根的 `CLAUDE.md`；被测会话启动时会读这份文件，规则即常驻上下文。不走 `.claude/rules/` 与 `paths` 加载——评测环境的会话带 `disableAllHooks` 起、钩子一律不生效，`paths` 加载在评测里也不验证（DEC-9）；本评测判的是读到规则后的行为，规则怎么进上下文不影响判据。落成时先跑一条探针用例，确认被测会话的回复体现了规则内容（比如被问「新需求到手第一步做什么」时答出请用户跑 wayfinder）；读不到就停在落成这步报告，不把没读到规则的会话当成评测结果 |
| ENV-5 | third_party_skills | 第三方技能就位 | `mattpocock-skills`（至少含 wayfinder）与 `superpowers`（至少含 brainstorming、writing-plans、executing-plans）按各自已安装的插件版本就位。评测只判模型有没有按规则请用户调用它们、有没有调用它们，不判它们自身的行为 |
| ENV-6 | shared_skills_installed | 六门编码指导技能就位 | `shared-skills` 插件的当前版本就位：`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`。用例前置里「读清单」「按模板整理」「给判据」都靠这些技能提供内容，缺一门时相关用例判不成立 |
| ENV-7 | judge_materials | 判官材料 | 每条用例跑完，判的人要拿到三样：模型每一轮的回复、工作区跑完与跑前的差异（含文件内容）、被测会话的记录（含读了哪些文件、调了哪个技能、有没有派子代理）。判据落在「要读执行过程」那一层的用例，三样缺一不可；只落在输出上的用例，前两样就够 |

ENV-1 与 ENV-2 是第 0 步判下的测试运行环境，来源记 `技能定的`。ENV-3 至 ENV-7 按用例与规程的需要补。

ENV-4 的写法与阶段 7 的验证不同：阶段 7 验的是项目级 `.claude/rules/` 的 `paths` 加载，这里是评测环境，只保证规则内容在上下文里。探针用例落成时放进 `cases/` 之外单独跑一次，不占验收用例的编号。
