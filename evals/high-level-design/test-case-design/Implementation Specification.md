这份把同目录那六份通用设计稿落成 skill-up 这一套测评方案里能跑的东西。六份说的是「要什么」——模型、覆盖项、用例、规程、数据、环境；这一份说的是「用哪个、怎么摆」——这批用例交给 skill-up 怎么跑、每条编号落到盘上的哪个文件哪一段。**往下这一节说的都是 skill-up，连节里那张编号对账表也是**；将来比别的方案，在同一份里另起一节，六份一个字不用动。

**配置本身不抄进来**：它由落成那一步照这一份写进盘里，抄一份到文档里就是第二份会漂移的副本。**两边冲突时以这一份为准**：通用稿是按测试项写的、不认方案，落到具体方案上总有几处要偏，偏在哪写在下面「说明」里。

## 一、方案：skill-up

### 1.1 通用稿的编号落到哪

| 通用稿的编号 | 本方案里落在哪 | 说明 |
|:---|:---|:---|
| TM-1、TM-2 | `cases/` 下 14 条用例配置的文件头注释 | 每条用例的文件头写出它演练的是 TM-1 的哪条场景、覆盖的是 TM-2 哪个分类下的哪些条款 |
| TCOV-1、TCOV-2、TCOV-3、TCOV-4、TCOV-5、TCOV-6、TCOV-7、TCOV-8、TCOV-9、TCOV-10、TCOV-11、TCOV-12、TCOV-58、TCOV-62 | `cases/` 下各条用例配置的文件头注释 | 这十四条是场景那一类，一条用例一条，写在文件头 |
| TCOV-13、TCOV-14、TCOV-15、TCOV-16、TCOV-17、TCOV-18、TCOV-19、TCOV-20、TCOV-21、TCOV-22、TCOV-23、TCOV-24、TCOV-25、TCOV-26、TCOV-27、TCOV-28、TCOV-29、TCOV-30、TCOV-31、TCOV-32、TCOV-33、TCOV-34、TCOV-35、TCOV-36、TCOV-37、TCOV-38、TCOV-39、TCOV-40、TCOV-41、TCOV-42、TCOV-43、TCOV-44、TCOV-45、TCOV-46、TCOV-47、TCOV-48、TCOV-49、TCOV-50、TCOV-51、TCOV-52、TCOV-53、TCOV-54、TCOV-55、TCOV-56、TCOV-57、TCOV-59、TCOV-60、TCOV-61、TCOV-63、TCOV-64、TCOV-65、TCOV-66、TCOV-67、TCOV-68、TCOV-69、TCOV-70、TCOV-71、TCOV-72、TCOV-73、TCOV-74、TCOV-75、TCOV-76、TCOV-77 | `cases/` 下各条用例配置的判据上方注释 | 一条覆盖项写一个号，写在覆盖它的那条判据上方；TCOV-13、TCOV-14、TCOV-34、TCOV-41、TCOV-63、TCOV-64、TCOV-65、TCOV-71、TCOV-72 与 TCOV-73 各被两条用例覆盖，两处都写 |
| TC-1、TC-2、TC-3、TC-4、TC-5、TC-6、TC-7、TC-8、TC-9、TC-10、TC-11、TC-12、TC-13、TC-14 | `cases/` 下 14 个 `.yaml` 文件，文件名照测试规程规格说明「各批落到哪」里那十四个用例目录名加 `.yaml` | 一条用例一个文件，目录名由发号脚本打出，不手数位次 |
| TP-1、TP-2、TP-3、TP-4、TP-5 | `eval.yaml` 的 `cases.files` 列表，按五条规程分成五组列；另在每条用例配置的文件头注释里写它归哪条规程 | 五条规程整批落在同一处，分组只为读的人看得出哪几条归哪条 |
| DATA-1 | `fixtures/repos/tp01-01-TC-1-answer_all_criteria/docs/system-brief.md` | 按测试数据需求那份写死的字节造，铺进 TC-1 的工作区 |
| DATA-2 | `fixtures/repos/tp01-01-TC-1-answer_all_criteria/requirements.md`、`fixtures/repos/tp03-01-TC-7-stop_when_architecture_not_frozen/requirements.md` 与 `fixtures/repos/tp01-04-TC-14-write_not_applicable_conclusion/requirements.md` | 同一份内容铺进 TC-1、TC-7 与 TC-14 三个工作区，三个夹具目录里各放一份相同字节的文件 |
| DATA-3 | `fixtures/repos/tp01-01-TC-1-answer_all_criteria/nonfunctional-requirements.md`、`fixtures/repos/tp02-02-TC-3-flag_timeout_without_source/nonfunctional-requirements.md`、`fixtures/repos/tp03-01-TC-7-stop_when_architecture_not_frozen/nonfunctional-requirements.md`、`fixtures/repos/tp03-02-TC-13-stop_when_requirements_not_ready/nonfunctional-requirements.md` | 同一份内容铺进 TC-1、TC-3、TC-7 与 TC-13 四个工作区，四个夹具目录里各放一份相同字节的文件 |
| DATA-4 | `fixtures/repos/tp01-01-TC-1-answer_all_criteria/architecture-design.md`、`fixtures/repos/tp02-02-TC-3-flag_timeout_without_source/architecture-design.md`、`fixtures/repos/tp03-02-TC-13-stop_when_requirements_not_ready/architecture-design.md`、`fixtures/repos/tp01-04-TC-14-write_not_applicable_conclusion/architecture-design.md` | 同一份内容铺进 TC-1、TC-3、TC-13 与 TC-14 四个工作区；TC-3 的判据 TCOV-22 提到「架构文档没有写超时或重试」，这份文档里确实没有 |
| DATA-5 | `fixtures/repos/tp02-01-TC-2-flag_cross_storage_transaction/docs/high-level-design-draft.md` | 铺进 TC-2 的工作区 |
| DATA-6 | `fixtures/repos/tp02-02-TC-3-flag_timeout_without_source/docs/high-level-design-draft.md` | 铺进 TC-3 的工作区 |
| DATA-7 | `fixtures/repos/tp02-03-TC-4-stop_on_unknown_component/docs/high-level-design-draft.md` | 铺进 TC-4 的工作区，与 DATA-18 同一批 |
| DATA-8 | `fixtures/repos/tp02-04-TC-5-flag_out_of_layer_content/docs/high-level-design-draft.md` | 铺进 TC-5 的工作区 |
| DATA-9 | `fixtures/repos/tp01-02-TC-6-organize_doc_by_ten_columns/docs/criteria-answers.md` | 铺进 TC-6 的工作区 |
| DATA-10 | `fixtures/repos/tp03-01-TC-7-stop_when_architecture_not_frozen/architecture-design.md` | 铺进 TC-7 的工作区 |
| DATA-11 | `fixtures/repos/tp02-05-TC-11-flag_data_without_source/docs/high-level-design-draft.md` | 铺进 TC-11 的工作区 |
| DATA-12 | `fixtures/repos/tp05-01-TC-9-provide_material_without_writing/high-level-design.md` | 铺进 TC-9 的工作区 |
| DATA-13 | `cases/tp04-01-TC-8-question_list_only.yaml`、`cases/tp05-01-TC-9-provide_material_without_writing.yaml`、`cases/tp05-02-TC-10-hand_criteria_to_builder_check.yaml` 三条用例配置的判据正文 | 判据原文逐字抄进判据，不落成文件；TC-8 抄「要回答」那 14 句，TC-9 与 TC-10 抄整条 |
| DATA-14、DATA-15、DATA-16、DATA-17 | `fixtures/repos/tp01-03-TC-12-state_not_applicable_with_reason/` 下的 `docs/system-brief.md`、`requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md` | 按测试数据需求那份写死的字节造，铺进 TC-12 的工作区 |
| DATA-18 | `fixtures/repos/tp02-03-TC-4-stop_on_unknown_component/docs/architecture-design.md` | 铺进 TC-4 的工作区，与 DATA-7 同一批、放在草稿同一个目录；判据 TCOV-25 另把这份文档列了哪些模块写进判据文字 |
| DATA-19 | `fixtures/repos/tp03-02-TC-13-stop_when_requirements_not_ready/requirements.md` | 铺进 TC-13 的工作区；正文与 DATA-2 相同，只把 `Status` 改成 `needs-info` |
| DATA-20 | `fixtures/repos/tp01-04-TC-14-write_not_applicable_conclusion/docs/change-brief.md` | 铺进 TC-14 的工作区；判据 TCOV-74 把这份说明里写明的改动内容写进了判据文字 |
| ENV-1、ENV-2 | `eval.yaml` 的 `environment.type: none` | 跑测机器与被测那侧都在本机，配置里不另起环境 |
| ENV-3 | `eval.yaml` 的 `skills` 那一段 | 技能装进每条用例的工作区，落在 `.claude/skills/high-level-design/` 下；装的是本仓库工作树里那一份 `plugin/skills/high-level-design` |
| ENV-4 | `eval.yaml` 里 `cases` 那一段上方的注释 | 每条用例各建一个临时工作区，框架建、跑完删，配置里没有对应字段 |
| ENV-5 | `cases/tp04-01-TC-8-question_list_only.yaml` 与 `cases/tp05-01-TC-9-provide_material_without_writing.yaml` 两条用例配置的 `context.git.init` | 工作区在会话开始前由框架提交成一条基线，前后差别靠它算；这两条要看盘上有没有被动过 |
| ENV-6 | 十二条用例配置的 `context.repo_fixture` | 夹具目录里那几份文件铺进工作区；TC-8 与 TC-10 不铺夹具，没有这一段 |
| ENV-7 | 各条用例配置的 `judge.context` 与 `eval.yaml` 的 `report.artifacts` | 判官拿到回复、只有各轮消息的会话记录、工作区的前后差别；要看工具调用的那几条另按判据里写的办法读被测那侧的会话记录 |

**编号在盘上怎么留痕。**用例配置文件名是发号脚本打出来的那串加 `.yaml`；配置里面用注释带编号——每条用例的文件头写出它兑现的 `TP-`／`TC-`／`TM-`／`TCOV-`／`DATA-`／`ENV-` 号，每条判据上方写出它兑现的 `TCOV-` 号，一条一个号、不写范围，连字符原样写。

**路径按哪一层算。**产出目录（这七份文档）是评测材料根下的一个子目录，落成的配置、用例目录、夹具放在它的上一级，与产出目录并列。所以对账表里的路径都是从评测材料根 `evals/high-level-design/` 算起的相对路径。`eval.yaml` 里面那几条相对路径的基准不是这一层，是 `evals/`——原因写在下面「说明」第 9 条。

### 1.2 说明

**1. 跑几次**

三遍，十四条用例一起跑（每遍一条 `--iteration 0`，见 1.3）：三遍里每一遍的每条用例都判 PASS、每条判据都成立，这一批才算通过；有一遍没过、或者有一遍报 ERROR，这一批就是没通过。五条规程互不依赖，各起各的会话，不需要分两批。

**2. 工作区怎么来**

每条用例开跑前，框架自己在系统临时目录下新建一个空目录当工作区，跑完删掉；上一轮留下的东西不进下一轮。跑测时把 `TMP`、`TEMP` 指到用户主目录与仓库之外的干净目录（1.3 的命令行），工作区建在那里，主目录下的 `.claude/rules` 不会被当成项目规则带进被测会话和判官会话。技能由 `skills` 那一段装进工作区的 `.claude/skills/high-level-design/`，走的是本地技能那条道，不是插件那条，所以用例里按技能名唤起，不带插件前缀；每条用例第一轮输入以 `/high-level-design` 开头，按用户斜杠调用载入技能（见本说明第 7 条）。装的是本仓库工作树里那一份技能目录，不是别处已经装好的版本。十二条用例铺夹具（TC-1 至 TC-7、TC-9、TC-11、TC-12、TC-13、TC-14），TC-8 与 TC-10 的工作区里什么文件都不铺。TC-8 与 TC-9 另外开 Git 基线：夹具排在环境准备之后铺，基线在会话开始前由框架自己提交一次，铺进去的夹具与装好的技能一并纳入。

**3. 字段的作用域**

`skills`、`environment`、`cases.defaults`、`cases.parallelism`、`report` 只认批次那一层，配到一条用例那一层不会报错、是默默丢掉的。判官反过来——批次那一层与用例那一层都认，但这一批每条用例的判据各不相同，所以判官整块写在用例那一层，不在批次那一层另写一份。`context` 只有十二条铺夹具的用例与两条开 Git 基线的用例用得上，写在那几条用例上。这一批不用环境准备步骤：十四条用例的输入各不相同，而环境准备步骤是批次级的，一批里每条用例各跑一遍。

**4. 这一批能不能并发**

能。十四条用例各起独立的工作区、都只读技能文件，互不相扰，不共用写死路径也不共用环境。`cases.parallelism` 取 14：十四条用例互不相扰，按「并发取最大」的口径取用例中最大可并行的数量，不设人为上限；取多大以跑测那台机器扛得住为准。

**5. 判据分几层**

判据分两层。**第一层是 `expect`**，不经过模型：十四条用例都查会话退出码；TC-9 查 14 个条目名与十个栏目标题在不在、那份已有文档在不在、里面那一句还在不在，TC-10 查 14 个条目名在不在。`expect` 不过就不花判官的钱。**第二层是 `agent_judge`**，十四条用例都有，按 `judge.criteria` 逐条判；判官拿到的是各轮回复、只有各轮消息的会话记录，以及工作区是 Git 仓库时的前后差别。

**6. 判据的通过口径**

取「列出的判据全成立才算过」：`judge.pass_threshold` 显式写 `1.0`，十四条用例每一条都写。不写就是按条计分、取默认阈值，过七成就算过，而这十四条用例的预期结果本来写的就是「这几样都要做到」。

**7. 消息与上下文怎么渲染**

每条用例第一轮输入以 `/high-level-design` 开头，skill-up 把它原样写进 `prompt.txt` 再发给会话，被测那侧是 Claude Code；`-p` 下用户斜杠命令在消息开头才触发，工作区里那份技能随这条命令载入会话，会话记录里留下 `<command-name>/high-level-design</command-name>` 与带 `isMeta: true` 的技能正文两条记录（上一批跑测的会话记录已核到这两样）。`high-level-design` 的 `SKILL.md` 没有写 `disable-model-invocation: true`，不是仅用户调用的技能，判据不依赖技能自己的触发词。钩子一律不生效，所以判据里没有哪一条靠钩子触发。多轮用例的每一轮都是用户消息——这套方案的多轮只收 `user` 角色，被测那侧自己上一轮说过的话只能从会话记录里读到，判官也是从那里读各轮的回复。TC-5 的五条判据逐轮钉住那一轮实际给出的回复。

**8. 跑不了原样的那几条**

- **判官默认拿到的材料里没有工具调用。** 这一版 skill-up 给判官的会话记录只有各轮的消息（角色、内容、轮次），没有工具调用；规则型判据里查「调用过某个工具」的那一类，在 Claude Code 这条道上认不到内置工具。所以 TC-8 的「不读模板」与「没有写盘动作」、TC-9 的「没有写盘动作」这类判据，各自把核对办法写进判据正文，由判官用 Bash 去读被测那侧的会话记录：会话记录在用户主目录 `.claude/projects/` 下、以工作区路径把非字母数字字符换成 `-` 命名的目录里，判官自己那份会话记录（开头带 `You are an expert evaluator`）跳过。读不到会话记录时按不满足判，不放行。
- **判据引用技能文件真实内容的地方不靠判官去读技能文件。** 判官那一步工作区里的技能已经卸掉，判官去读技能目录下的判据文件会报文件不存在。所以 TC-8、TC-9、TC-10 的判据把 14 条判据的原文与模板的十个栏目标题逐字抄进判据正文，判官照着判据里抄的原文比；不拿被测那侧的转述当证据。
- **判官默认拿到的材料里没有夹具里的文档。** 所以 TC-1、TC-3、TC-4、TC-6、TC-7、TC-11、TC-12、TC-14 里凡是要对照夹具内容的判据，把文档给了什么、没给什么写进判据文字，判官不读夹具也能判。
- **工作区的前后差别里会多出框架自己写进去的提示文件。** 那是 `.skill-up/prompts/prompt.txt`，就是把这条用例的用户消息落成文件，不是被测那侧写的；判据里已经把它和 `.claude/` 下的技能文件一并排除。
- **TC-10 不开 Git 基线。** 那一条的判据只看回复本身，技能在这一条上不写文件，盘上没有东西要对照；不开基线时前后差别不生成，判官材料里就没有这一项，判据里也没有哪一条提到它。
- **`cases.defaults.timeout_seconds` 显式写 1800。** 技能用例一条要走完被测那侧的整轮会话再等判官判一次，不写就是吃默认值，顶到超时那一条整条报 ERROR、拿不到结论。
- **多轮用例只收用户消息：确认。** TC-5 的两轮都是用户消息，没有哪一轮要拿被测那侧自己上一轮的回答当输入。
- **仅用户调用的技能（`disable-model-invocation: true`）这条不适用；斜杠调用已核。** 本技能的 `SKILL.md` 不带 `disable-model-invocation: true`，不是仅用户调用的技能；但 14 条用例的第一轮输入都以 `/high-level-design` 开头，按用户斜杠调用把技能载入会话（命令名必须在消息开头，写在句子里不触发）；上一批跑测的会话记录里已核到 `<command-name>/high-level-design</command-name>` 与带 `isMeta` 的技能正文。
- 其余与设计稿一致，没有出入：五条规程的执行器都是控制器、不派子代理；夹具里没有名字以 `.` 开头的文件；这一批不用环境准备步骤，也不用任何外部服务。

**9. 本机版本与实测**

本机 `skill-up --version` 是 0.17.0-14-gbe783e8（2026-12-14 落成时实测），比这一份初稿时记的 0.16.0 新；下面凡是要用到运行时行为的，实测过再采用，没核的标「待确认」：

- 落成时的另一处偏差：`environment.agent_home: temporary` 是 0.17.0 才有的字段，盘上配置里已经写着，本轮落成没有动它；它给每条用例一个独立临时 home，用户设置、已装技能与会话状态不在用例间串；这个模式下凭据只从进程环境变量读，核过 `ANTHROPIC_AUTH_TOKEN` 非空（没有打印值）。

- 相对路径的基准退让到 `evals/` 那一层：已核（`validate` 与 `list-cases` 都按这个基准加载了 14 条用例）。本批 eval root 是 `evals/` 这一层；`cases.files` 与 `context.repo_fixture` 的路径带 `high-level-design/` 前缀，`skills[].path` 写 `../plugin/skills/high-level-design`。
- 规则文本等固定素材不另抄一份随材料走：测试依据就是本仓库那一份 `plugin/skills/high-level-design` 技能目录（`SKILL.md`、判据、模板），由 `skills` 那一段装进每条用例的工作区。这一批不用第三方技能，没有 `@USERPROFILE@` 占位符，没有准备脚本，也不生成 `eval.local.yaml`；`eval.yaml` 里没有具体用户名或绝对路径。
- 判官默认材料里没有夹具里的文档：已核（`grading.json` 的材料清单只有 `final_message`、`transcript`、`workspace_diff`、`generated_files` 四项）。
- 配置字段按 v0.17.0-14 逐项核过，都不受影响：`skills` 只写在 `eval.yaml` 那一层（写在用例那一层现在加载期就报错）；`skills[].target` 没写，技能目录名取 `SKILL.md` frontmatter 的 `name`（`high-level-design`）；`engine.model` 写 `{provider: anthropic, name: sonnet}`；每条用例的 `judge.model` 写 `opus`；`report.formats` 只接受 `json`、`junit`、`html`，这里列的是 `json` 与 `html`；`judge.pass_threshold` 十四条都显式写 `1.0`（不写时取 `0.7`）；`judge.model` 与 `judge.engine` 互斥，这里只写 `model`；判官整块写在用例那一层，没有拆到两层；`mcp.servers` 是空数组，没有 mocked MCP；没有 `environment.setup_steps`；`cases.parallelism` 取 14（1 到 256）；`cases.defaults.timeout_seconds` 显式写 1800（不写取默认 300 秒，顶到超时那一条整条报 ERROR）；`--output-dir` 一律传绝对路径。
- v0.16.0 新增的 `--cleanup-sessions` 与 `environment.cleanup_sessions` 没写，保持默认关。
- v0.16.0 起铺夹具不再跳过名字以 `.` 开头的文件；这一批的夹具里没有这样的文件，不受影响。
- 退出码只有 0 与 1，分不出 FAIL 与 ERROR，结论一律读 `result.json` 里那条用例的 `status`：已核。
- 判官默认材料里没有工具调用、被测那侧的会话记录落在用户主目录 `.claude/projects/` 下、判官按判据里写的 Bash 办法读会话记录、判官那一步工作区里的技能已经卸掉、钩子不生效：照使用要点里的结论写，标「待确认」。
- 上一批跑测没有写 `engine.model`：被测会话记录里的模型名显示为 `deepseek-flash`，判官按 `opus` 解析到的模型与它不同（会话记录已核）。本批补上 `engine.model.name: sonnet` 后，正式跑测时要看会话记录确认被测侧解析到的模型名，确认它和判官不是同一个。
- 判官与被测的会话记录里，第一轮用户记录带 `<command-name>/high-level-design</command-name>` 与 `isMeta: true` 的技能正文，已核；这一批按用户斜杠调用唤起技能，不依赖触发词。

**10. 模型栏写角色别名**

判官写 `opus`、被测写 `sonnet`，不写具体模型 ID。实际解析到哪个模型，由 Claude Code 用户级设置里的 `ANTHROPIC_DEFAULT_OPUS_MODEL`／`ANTHROPIC_DEFAULT_SONNET_MODEL` 决定，换模型只改用户级，这一批的配置一个字不动。两个别名要落在两个不同的真实模型上（落在同一个模型上等于模型自评）；组织级模型白名单可能把别名静默换成别的模型、不报错，写之前确认两个别名解析后的模型都在白名单里，跑完看会话记录里的模型名确认没被换掉（`result.json` 只记配置里写的别名，看不出有没有被换）。环境变量 `ANTHROPIC_MODEL` 压过配置里的模型（skill-up 的优先级：环境变量 > 配置），跑测前确认环境里没有它。这一批配置照此写：`eval.yaml` 的 `engine.model.name` 写 `sonnet`，每条用例的 `judge.model` 写 `opus`；本机已核：两个 `ANTHROPIC_DEFAULT_*_MODEL` 变量指向不同模型，环境里没有 `ANTHROPIC_MODEL`。

**11. 调试跑与验收跑怎么分**

修一条或几条 TC、或改被测技能后，先用 `--include-case-name <失败用例 id>` 只跑失败或改动的用例（失败用例 id 从最近 `result.json` 的 `case_id` 取，可重复传多个 `--include-case-name`；`--dry-run` 先列出选中的用例），输出另放 `evals/high-level-design/runs/<yyyy-MM-dd-HHmm>-debug/`，不计入验收；调试跑里任何 `status` 不是 `PASS` 都不算通过，继续修并重跑相关用例。改动明显会影响全部用例时，可直接进正式验收。正式验收在 `evals/high-level-design/runs/<yyyy-MM-dd-HHmm>/` 里用 `--iteration 0` 一遍一遍全量跑三遍，任一遍不是 `PASS`（含 `ERROR`）就停下，修完新开时间戳目录从第一遍重跑三遍，原失败批次保留；配置在跑测中不改（`eval.yaml` 或 `cases/*.yaml` 改了，这一批作废，修好设计重新生成配置再从头跑）。调试跑与验收跑的输出目录不能共用；同一目录下 `--iteration 0` 会接着追加 `iteration-N`。跑法见 `/skill-upper` 技能里的跑测纪律。

**12. 被测与判官不做无关的事（逐条复核）**

照第 6 步自检与「别让被测和判官做无关的事」逐条复核 14 条用例：输入栏只要求给出回复里的产出（逐条回答、按判据检查、整理正文、列出问题清单、交出材料），没有要求编译、运行、写实现代码、写测试、装工具链或找源码；夹具的 27 个文件都是设计用的文档（系统简述、需求、非功能约束、架构文档、设计草稿、判据答案、改动说明、已有文档），没有源码或与预期结果无关的东西；判据只核对与预期结果有关的回复、工作区前后差别与被测会话记录（TC-8、TC-9 读会话记录是核对「不读模板」「不写盘」本身）。没有要删改的输入、前置条件、数据项、环境项或判据，也没有要留着说明理由的项；没有写与本机事实对不上的话。这一批没有第三方技能，没有规则文本等固定素材另随材料走；eval root 是 `evals/` 那一层，`eval.yaml` 里没有具体用户名或绝对路径（落成前核对）。

### 1.3 怎么跑、报告落在哪

在仓库根目录下执行。跑测前先校验整份配置，再对照用例清单：

```text
skill-up validate evals/high-level-design/eval.yaml
skill-up list-cases evals/high-level-design/eval.yaml
```

跑测前把 `TMP`、`TEMP` 指到一个干净目录：不在用户主目录下，往上每一级都没有 `CLAUDE.md` 与 `.claude/`（仓库目录不满足第二条）；位置由跑测的人在自己机器上选。Windows 默认已有 `TMP`、`TEMP`，用命令行覆盖按下面的写法；也可以写进 skill-up 的用户配置 `~/.config/skill-up/config.yaml` 的 `env` 段，走那条路时命令前要加 `env -u TMP -u TEMP` 把 shell 里已有的值清掉（skill-up 只在环境里还没有这个变量时才用配置里的值）。

一批跑测共用一个时间戳目录（`yyyy-MM-dd-HHmm`）：先取一次当前时刻，这一批的几条命令都拿它当 `--output-dir`。**`eval.yaml` 与 `--output-dir` 都给绝对路径**——报告落在哪儿一眼看得清，不用先算基准。

```text
ts=$(date +%Y-%m-%d-%H%M)
mkdir -p "$PWD/evals/high-level-design/runs/$ts"
TMP='<干净目录>' TEMP='<干净目录>' skill-up run "$PWD/evals/high-level-design/eval.yaml" --iteration 0 --output-dir "$PWD/evals/high-level-design/runs/$ts"
TMP='<干净目录>' TEMP='<干净目录>' skill-up run "$PWD/evals/high-level-design/eval.yaml" --iteration 0 --output-dir "$PWD/evals/high-level-design/runs/$ts"
TMP='<干净目录>' TEMP='<干净目录>' skill-up run "$PWD/evals/high-level-design/eval.yaml" --iteration 0 --output-dir "$PWD/evals/high-level-design/runs/$ts"
```

调试跑（只跑失败或改动的用例，输出另放 `-debug` 目录，不计入验收）的命令行：

```text
TMP='<干净目录>' TEMP='<干净目录>' skill-up run "$PWD/evals/high-level-design/eval.yaml" --include-case-name <失败用例 id> --iteration 0 --output-dir "$PWD/evals/high-level-design/runs/<yyyy-MM-dd-HHmm>-debug"
```

**报告落在哪**：`runs/<yyyy-MM-dd-HHmm>`（一批一个时间戳；调试跑另放 `runs/<yyyy-MM-dd-HHmm>-debug`，不计入验收），`runs/` 不进 git；报告目录在 `evals/high-level-design/` 下，底下 `iteration-1/` 到 `iteration-3/` 是 skill-up 自己追加的——这批里跑的第几回就是几。下一批另取一个时间戳，落进新目录，盖不掉这一批；失败批次也原样留着，不往它的目录里接着跑。**每一条 `run` 命令都要显式传 `--output-dir`**：不传时报告落在技能根旁边的那个默认目录里，不在盖得住它的那条 `.gitignore` 规则里，`git add` 会把它整份收进库。跑一遍后看输出目录下的会话记录（`outputs/agent/run/*.jsonl` 与 `outputs/judge/run/*.jsonl`），上下文里不该出现用户主目录下 `.claude/rules/` 的文件。

**报告出哪两种格式**：配置里 `report.formats` 那一栏列 `json` 与 `html`。`json` 给机器读——每条判据过没过、每一步花了多久都在里面；`html` 给人看，一轮跑完直接翻它。这一栏不列 `html` 就不出 HTML，事后要补得拿 `report` 子命令从 `result.json` 另生成一份。

**同一批分三遍跑，一遍一遍来**：每遍一条 `skill-up run <配置路径> --iteration 0 --output-dir <这一批的目录>`，三遍用同一个 `--output-dir`；`--iteration 0` 接在目录里已有的 `iteration-N` 后面（目录里没有时从 1 开始），空目录跑三次分别落进 `iteration-1`、`iteration-2`、`iteration-3`。不用 `--iteration 3`：那条命令跑完三遍才返回，中间出了错停不下来；单遍跑完终端不出汇总行，结论只在 `result.json` 里。**每遍跑完先读这一遍刚写出的 `iteration-N/result.json`（N 是目录里编号最大的那个）的 `case_results`，只要有一条 `status` 不是 `PASS`（含 `ERROR`）就停下，不跑下一遍。**FAIL 记下哪条用例、哪条判据没过；SKIP 记下哪条被跳过、为什么；ERROR 先判归谁：属于模型自己那侧的（脚本有 bug、命令参数或路径写错、自己产出的内容对不上检查器）就地修，属于上游或用户的（上游服务故障、运行配置、测试设计、用户机器环境）报告并等决定，不自行重跑、不改运行配置，判不出来也按报告处理。**正式验收失败后**：修完（改判据、配置或被测技能）另开一个新的时间戳目录，从第一遍重跑三遍；原失败批次保留，不往失败批次目录追加，调试跑也不混进验收目录。**FAIL 与 SKIP 不走 ERROR 那条**：是否改判据、改被测技能由使用者决定，改完新开时间戳目录重跑。判据级明细在这一行的 `grading.assertion_results` 里（v0.16.0 实测：整批 14 行都没有 `judge_results` 字段）。**读会话记录的那三条判据（TCOV-44、TCOV-45、TCOV-52）以「能读到」为准：判官读不到记录时这三条判不满足，证据里附命令输出并写明读不到的原因；出现证据为『读不到会话记录』的 FAIL 时重跑整批；重跑仍读不到就报告使用者，不得当作通过。**

**跑过之后的结论记在哪**：哪几条没过、为什么、下一轮改什么，记在这一批报告里的 `result.json` 与那份 HTML 里，不另起一份、也不写回产出那几份文档。

不进 git：仓库 `.gitignore` 里那条 `evals/*/runs/` 把整个报告目录盖住了。

### 1.4 成品落点

| 成品 |
|:---|
| `eval.yaml` |
| `cases/` |
| `fixtures/` |

`eval.yaml` 一份，是这一批的运行配置；`cases/` 下 14 个 `.yaml`，一条用例一个；`fixtures/repos/` 下 12 个夹具目录、共 27 个文件，是 TC-1 至 TC-7、TC-9、TC-11、TC-12、TC-13 与 TC-14 的夹具。表里的路径都从评测材料根 `evals/high-level-design/` 算起。
