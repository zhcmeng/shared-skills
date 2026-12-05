# 测试环境需求

| 唯一标识符 | 英文名 | 测试环境项 | 描述 |
|:---|:---|:---|:---|
| ENV-1 | run_machine | 设备：跑测的机器 | 测试规程在这台机器上跑，报告也落在这台机器上。来源是技能定的默认口径：测试运行环境默认本机 |
| ENV-2 | agent_session | 被测那侧：Claude Code 会话 | 每条用例各起一轮 Claude Code 会话，在本机执行。来源是技能定的默认口径：被测那侧也在本机执行 |
| ENV-3 | skill_install_dir | 软件：`requirements-doc` 技能 | 技能按使用者机器上装好的样子装进每条用例的工作区，落在 `.claude/skills/requirements-doc/` 下，`SKILL.md` 与模板文件都在 |
