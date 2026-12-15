# 测试环境需求

| 唯一标识符 | 英文名 | 测试环境项 | 描述 |
|:---|:---|:---|:---|
| ENV-1 | run_machine | 设备：跑测的机器 | 测试规程在本机执行，报告落在本机工作树下的临时目录。来源是技能定的默认口径 |
| ENV-2 | agent_session | 被测那侧：Claude Code 会话 | 每条用例各起一轮 Claude Code 会话，在本机执行。来源是技能定的默认口径 |
| ENV-3 | skill_install_dir | 软件：`language-idioms` 技能 | 技能装进每条用例的工作区，落在 `.claude/skills/language-idioms/` 下，`SKILL.md` 与 `erlang.md` 都在（Python 参考文件已移出技能目录，不在安装内容里）；装的是本工作树里 `plugin/skills/language-idioms` 那一份，不是已安装插件里的版本 |
| ENV-4 | case_workspace | 每条用例各自的临时工作区 | 框架给每条用例新建一个空目录当工作区，跑完删掉；上一轮留下的东西不进下一轮 |
| ENV-5 | fixture_repo | 夹具目录 | 每条用例的夹具铺进工作区时逐字节写；铺夹具会跳过名字以 `.` 开头的文件，所以夹具里不放这类文件 |
| ENV-6 | judge_context | 判官拿到的材料 | 判官读每条用例的回复与只有各轮消息的会话记录；这一批没有判据要读工作区差异或工具调用 |
