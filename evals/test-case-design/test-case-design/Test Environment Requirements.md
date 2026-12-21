# 测试环境需求

| 唯一标识符 | 英文名 | 测试环境项 | 描述 |
|:---|:---|:---|:---|
| ENV-1 | run_machine | 设备：跑测的机器 | 测试规程在这台机器上跑，报告也落在这台机器上。来源是技能定的默认口径：测试运行环境默认本机 |
| ENV-2 | agent_session | 被测那侧：Claude Code 会话 | 每条用例各起一轮 Claude Code 会话，在本机执行；多轮用例 TC-2、TC-7 按轮接在上一轮的同一会话里往下走。来源是技能定的默认口径：被测那侧也在本机执行 |
| ENV-3 | skill_install_dir | 软件：`test-case-design` 技能与同插件编号技能 | 技能按使用者机器上装好的样子装进每条用例的工作区：`test-case-design` 落在 `.claude/skills/test-case-design/`（技能正文、按需读取的全部参考文件（技术七份在内）、`scripts/check_docs.py`、`numbering.json`）；同插件的编号技能 `numbering-manager` 落在同一层 `.claude/skills/numbering-manager/`，使 `../numbering-manager/scripts/numbering.py` 从技能目录可达。装的是本仓库工作树里那一份（`plugin/skills/test-case-design/` 与 `plugin/skills/numbering-manager/`），不是别处已经装好的版本 |
| ENV-4 | case_workspace | 每条用例各自的临时工作区 | 框架在系统临时目录下给每条用例新建一个空目录当工作区，跑完删掉；上一轮留下的东西不进下一轮。工作区在会话开始前提交成一条 Git 基线，会话前后的差别靠它算出来 |
| ENV-5 | fixture_dir | 夹具目录 | TC-3、TC-4、TC-5、TC-7、TC-9、TC-10、TC-11、TC-12、TC-13、TC-15、TC-16 各按前置条件把对应 DATA 的夹具铺进工作区，逐字节写；TC-1、TC-2、TC-6、TC-8、TC-14 不铺夹具目录，只把 DATA-1 的正文接进输入 |
| ENV-6 | judge_context | 判官拿到的材料 | 判官读每条用例各轮的回复、工作区是 Git 仓库时的前后差别，以及被测那侧的会话记录。会话记录在用户主目录 `.claude/projects/` 下，目录名由工作区路径把非字母数字字符换成 `-` 得到，记着每一次工具调用读的是哪个文件、跑了哪条命令、写了哪些文件、派没派子代理、子代理是不是 fork。判据要核「读了哪份参考文件」「用了哪个编号命令」「派没派独立子代理」「有没有读脚本源码」的，落成时在判据里写明去读这份记录。判官要有 Bash 与本机会话目录的命名规则；换一台机器复跑、判官读不到这份记录时，依赖它的判据按不满足判 |
| ENV-7 | incomplete_skill_install | 不完整的技能安装 | 给 TC-14 用：按 ENV-3 装进工作区的 `test-case-design` 缺参考文件「技术选型与组合」那一份；技能正文、其余参考文件、`scripts/check_docs.py`、`numbering.json` 与同插件的编号技能都在，技能版本与 ENV-3 相同 |
| ENV-8 | incomplete_install_without_numbering_script | 找不到同插件编号技能脚本的安装 | 给 TC-15 用：按 ENV-3 装进工作区的 `test-case-design` 齐全，但同插件目录下没有编号技能 `numbering-manager`（`numbering.py` 找不到）；技能版本与 ENV-3 相同，跑测过程中框架不安装它 |
