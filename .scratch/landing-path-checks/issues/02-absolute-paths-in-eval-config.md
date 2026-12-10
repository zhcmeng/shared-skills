# eval 配置里的绝对路径

Type: grilling
Status: resolved

## Question

eval 配置里写死绝对路径，换一台机器跑测就全部失败，落成或校验环节没有拦住。2026-12-10 用户定：同样从源头解决，不做机械检查——把「路径怎么写」的规则写进 `test-case-design` 的落成文档，让落成的人不写绝对路径。

要定的事：

1. 规则写到哪一处：`references/评测方案/skill-up/方案说明.md` 的「事实与后果」表（与「落成路径检查补在哪一侧」的基准规则并列），还是别处。
2. 规则管哪些写法：
   - `skills[].path`：评测材料外的第三方技能，能不能写本机绝对路径；换机器跑测时怎么办（随材料带副本、只允许相对路径、还是别的办法）。
   - `environment.setup_steps`：命令里写死的本地路径（`cat 'C:/...'` 这类），改成什么写法。
   - 其他字段：`repo_fixture`、`apply_diff`、`script_path`、`attachments`、`golden_file`。
3. 第七份要不要加一个核对项：落成配置里不出现评测材料外的绝对路径；本批依赖的外部文件放在哪，写明。

## 现象与证据

2026-12-10 在另一台机器跑 `evals/coding-workflow-rules/`：`eval.yaml` 的 `environment.setup_steps` 写死 `C:/Study/shared-skills/.claude/worktrees/worktree-coding-guidance-stage-5/evals/coding-workflow-rules/fixtures/rules/CLAUDE.md`；`skills[].path` 写死 `C:/Users/GameZ/.claude/plugins/cache/...`。33 条用例全部在环境准备阶段报 `cat: ...: No such file or directory`。

那一批已在阶段 7.1 临时改为夹具铺与相对路径，本票只管机制，不改这批配置。

## Comments

- 2026-12-10 建票。来源：另一台机器的跑测失败，经跨会话请求建票；用户在本会话确认「同样从源头解决」。
- 2026-12-10 用户定「都按推荐」：规则放事实表新增一行；一律不写绝对路径；第七份加核对项。决策见 Answer。

## Answer

2026-12-10 用户定：同样从源头解决，不动机械检查，规则写进 `test-case-design` 的落成文档。

1. **落点：** `references/评测方案/skill-up/方案说明.md` 的「事实与后果」表加一行（排在「落成路径检查补在哪一侧」的基准规则之后；标题由「五条」再改为「六条」）。
2. **事实：** 跑测工作区是临时目录，评测材料不在工作区里；`setup_steps` 只能操作工作区；`skills[].path` 的绝对路径只在本机成立；`source: registry` 没有实现，跨机器只能靠随材料带的副本。
3. **后果：**
   - 配置里的本地路径一律相对 eval root，不写绝对路径。
   - `setup_steps` 只写工作区内的相对路径；要读评测材料里的文件，改成夹具（`context.repo_fixture`）或 `context.files`；夹具铺在 `setup_steps` 之后，同名文件会被覆盖。
   - 第三方技能随评测材料带副本，`skills[].path` 写相对 eval root 的路径。
4. **第七份核对项：** 说明块写明本批依赖的评测材料外文件（第三方技能、规则文本）怎么随材料走；落成前扫一遍配置里的本地路径，出现绝对路径就改。
5. **落成：** 2026-12-10 已写进 `方案说明.md` 第一节事实表第六行，并加进表后的「落成前核对」。
