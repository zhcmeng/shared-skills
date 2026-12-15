这份把同目录那六份通用设计稿落成 skill-up 这一套测评方案里能跑的东西。六份说的是「要什么」——模型、覆盖项、用例、规程、数据、环境；这一份说的是「用哪个、怎么摆」——这批用例交给 skill-up 怎么跑、每条编号落到盘上的哪个文件哪一段。**往下这一节说的都是 skill-up，连节里那张编号对账表也是**；将来比别的方案，在同一份里另起一节，六份一个字不用动。

**配置本身不抄进来**：它由落成那一步照这一份写进盘里，抄一份到文档里就是第二份会漂移的副本。**两边冲突时以这一份为准**：通用稿是按测试项写的、不认方案，落到具体方案上总有几处要偏，偏在哪写在下面「说明」里。

## 一、方案：skill-up

### 1.1 通用稿的编号落到哪

| 通用稿的编号 | 本方案里落在哪 | 说明 |
|:---|:---|:---|
| TM-1、TM-2 | `cases/` 下 12 条用例配置的文件头注释 | 每条用例的文件头写出它演练的是 TM-1 的哪条场景、覆盖的是 TM-2 哪个分类下的哪些条款 |
| TCOV-1、TCOV-2、TCOV-3、TCOV-4、TCOV-5、TCOV-6、TCOV-7、TCOV-8、TCOV-9、TCOV-10、TCOV-56、TCOV-61 | `cases/` 下各条用例配置的文件头注释 | 这十二条是场景那一类，一条用例一条，写在文件头 |
| TCOV-11、TCOV-12、TCOV-13、TCOV-14、TCOV-15、TCOV-16、TCOV-17、TCOV-18、TCOV-19、TCOV-20、TCOV-21、TCOV-22、TCOV-23、TCOV-24、TCOV-25、TCOV-26、TCOV-27、TCOV-28、TCOV-29、TCOV-30、TCOV-31、TCOV-32、TCOV-33、TCOV-34、TCOV-35、TCOV-36、TCOV-37、TCOV-38、TCOV-39、TCOV-40、TCOV-41、TCOV-42、TCOV-43、TCOV-44、TCOV-45、TCOV-46、TCOV-47、TCOV-48、TCOV-49、TCOV-50、TCOV-51、TCOV-52、TCOV-53、TCOV-54、TCOV-55、TCOV-57、TCOV-58、TCOV-59、TCOV-60、TCOV-62、TCOV-63、TCOV-64、TCOV-65、TCOV-66 | `cases/` 下各条用例配置的判据上方注释 | 一条覆盖项写一个号，写在覆盖它的那条判据上方；TCOV-12、TCOV-34 与 TCOV-63 各被两条用例覆盖，两处都写 |
| TC-1、TC-2、TC-3、TC-4、TC-5、TC-6、TC-7、TC-8、TC-9、TC-10、TC-11、TC-12 | `cases/` 下 12 个 `.yaml` 文件，文件名照测试规程规格说明「各批落到哪」里那十二个用例目录名加 `.yaml` | 一条用例一个文件，目录名由发号脚本打出，不手数位次 |
| TP-1、TP-2、TP-3、TP-4、TP-5 | `eval.yaml` 的 `cases.files` 列表，按五条规程分成五组列；另在每条用例配置的文件头注释里写它归哪条规程 | 五条规程整批落在同一处，分组只为读的人看得出哪几条归哪条 |
| DATA-1、DATA-2、DATA-3 | `fixtures/repos/tp01-01-TC-1-answer_all_criteria/` 下的 `docs/system-brief.md`、`requirements.md`、`nonfunctional-requirements.md`；TC-12 另用 `fixtures/repos/tp01-04-TC-12-write_not_applicable_conclusion/` 下的 `requirements.md`、`nonfunctional-requirements.md`（与 DATA-2、DATA-3 逐字节相同） | 按测试数据需求那份写死的字节造，铺进 TC-1 与 TC-12 的工作区 |
| DATA-4 | `fixtures/repos/tp02-01-TC-2-flag_cycle_and_reverse_edge/docs/architecture-draft.md` | 铺进 TC-2 的工作区 |
| DATA-5 | `fixtures/repos/tp02-02-TC-3-flag_utils_and_joined_responsibility/docs/architecture-draft.md` | 铺进 TC-3 的工作区 |
| DATA-6 | `fixtures/repos/tp02-03-TC-4-register_abstraction_users/docs/architecture-draft.md` | 铺进 TC-4 的工作区 |
| DATA-7 | `fixtures/repos/tp02-04-TC-5-flag_out_of_layer_content/docs/architecture-draft.md` | 铺进 TC-5 的工作区 |
| DATA-8 | `fixtures/repos/tp01-02-TC-6-organize_doc_by_ten_columns/docs/criteria-answers.md` | 铺进 TC-6 的工作区 |
| DATA-9、DATA-10 | `fixtures/repos/tp03-01-TC-7-stop_when_requirements_not_ready/` 下的 `requirements.md`、`nonfunctional-requirements.md` | 铺进 TC-7 的工作区 |
| DATA-11 | `fixtures/repos/tp05-01-TC-9-provide_material_without_writing/architecture-design.md` | 铺进 TC-9 的工作区 |
| DATA-12 | `cases/tp04-01-TC-8-question_list_only.yaml`、`cases/tp05-01-TC-9-provide_material_without_writing.yaml`、`cases/tp05-02-TC-10-hand_criteria_to_builder_check.yaml` 三条用例配置的判据正文 | 判据原文逐字抄进判据，不落成文件；TC-8 抄「要回答」那 14 句，TC-9 与 TC-10 抄整条 |
| DATA-13、DATA-14、DATA-15 | `fixtures/repos/tp01-03-TC-11-state_not_applicable_with_reason/` 下的 `docs/system-brief.md`、`requirements.md`、`nonfunctional-requirements.md` | 按测试数据需求那份写死的字节造，铺进 TC-11 的工作区 |
| DATA-16 | `fixtures/repos/tp01-04-TC-12-write_not_applicable_conclusion/docs/change-brief.md` | 按测试数据需求那份写死的字节造，铺进 TC-12 的工作区 |
| ENV-1、ENV-2 | `eval.yaml` 的 `environment.type: none` | 跑测机器与被测那侧都在本机，配置里不另起环境 |
| ENV-3 | `eval.yaml` 的 `skills` 那一段 | 技能装进每条用例的工作区，落在 `.claude/skills/architecture-design/` 下；装的是本仓库工作树里那一份 `plugin/skills/architecture-design` |
| ENV-4 | `eval.yaml` 里 `cases` 那一段上方的注释 | 每条用例各建一个临时工作区，框架建、跑完删，配置里没有对应字段 |
| ENV-5 | `cases/tp04-01-TC-8-question_list_only.yaml` 与 `cases/tp05-01-TC-9-provide_material_without_writing.yaml` 两条用例配置的 `context.git.init` | 工作区在会话开始前由框架提交成一条基线，前后差别靠它算；这两条要看盘上有没有被动过 |
| ENV-6 | 十条用例配置的 `context.repo_fixture` | 夹具目录里那几份文件铺进工作区；TC-8 与 TC-10 不铺夹具，没有这一段 |
| ENV-7 | 各条用例配置的 `judge.context` 与 `eval.yaml` 的 `report.artifacts` | 判官拿到回复、只有各轮消息的会话记录、工作区的前后差别；要看工具调用的那几条另按判据里写的办法读被测那侧的会话记录 |

**编号在盘上怎么留痕。**用例配置文件名是发号脚本打出来的那串加 `.yaml`；配置里面用注释带编号——每条用例的文件头写出它兑现的 `TP-`／`TC-`／`TM-`／`TCOV-`／`DATA-`／`ENV-` 号，每条判据上方写出它兑现的 `TCOV-` 号，一条一个号、不写范围，连字符原样写。

**路径按哪一层算。**产出目录（这七份文档）是评测材料根下的一个子目录，落成的配置、用例目录、夹具放在它的上一级，与产出目录并列。所以对账表里的路径都是从评测材料根 `evals/architecture-design/` 算起的相对路径。`eval.yaml` 里面那几条相对路径的基准不是这一层，是 `evals/`——原因写在下面「说明」第 9 条。

### 1.2 说明

**1. 跑几次**

正式验收三遍，十二条用例一起跑，每遍一条命令、`--iteration 0`，共用同一个 `--output-dir`；三遍里每一遍的每条用例都判 PASS、每条判据都成立，这一批才算通过；有一遍没过、或者有一遍报 ERROR，这一批就是没通过，停下不再跑下一遍，把这个批次目录原样留着。五条规程互不依赖，各起各的会话，不需要分两批。改动用例或技能之后，先只对改动涉及的用例做调试跑（`--include-case-name`，输出到单独的 `-debug` 目录），调试跑不算验收；全 PASS 后再新开一个时间戳目录重跑完整三遍。跑测过程中不改配置。

**2. 工作区怎么来**

每条用例开跑前，框架自己在系统临时目录下新建一个空目录当工作区，跑完删掉；上一轮留下的东西不进下一轮。技能由 `skills` 那一段装进工作区的 `.claude/skills/architecture-design/`，走的是本地技能那条道，不是插件那条，所以用例里按技能名唤起，不带插件前缀。装的是本仓库工作树里那一份技能目录，不是别处已经装好的版本。十条用例铺夹具（TC-1 至 TC-7、TC-9、TC-11、TC-12），TC-8 与 TC-10 的工作区里什么文件都不铺。TC-8 与 TC-9 另外开 Git 基线：夹具排在环境准备之后铺，基线在会话开始前由框架自己提交一次，铺进去的夹具与装好的技能一并纳入。

**3. 字段的作用域**

`skills`、`environment`、`cases.defaults`、`cases.parallelism`、`report` 只认批次那一层，配到一条用例那一层不会报错、是默默丢掉的。判官反过来——批次那一层与用例那一层都认，但这一批每条用例的判据各不相同，所以判官整块写在用例那一层，不在批次那一层另写一份。`context` 只有十条铺夹具的用例与两条开 Git 基线的用例用得上，写在那几条用例上。这一批不用环境准备步骤：十二条用例的输入各不相同，而环境准备步骤是批次级的，一批里每条用例各跑一遍。

**4. 这一批能不能并发**

能。十二条用例各起独立的工作区、都只读技能文件，互不相扰，不共用写死路径也不共用环境。`cases.parallelism` 取 5：十二条用例里有一条是多轮、每条跑完还要等判官判一次，取多大以跑测那台机器扛得住为准，先取 5；这一批不需要为了互相扰动而降。

**5. 判据分几层**

判据分两层。**第一层是 `expect`**，不经过模型：十二条用例都查会话退出码；TC-5 与 TC-6 另查回复里十个栏目标题在不在，TC-8 查工作区根下没有 `architecture-design.md`，TC-9 查 14 个条目名与十个栏目标题在不在、那份已有文档在不在、里面那一句还在不在，TC-10 查 14 个条目名在不在。`expect` 不过就不花判官的钱。**第二层是 `agent_judge`**，十二条用例都有，按 `judge.criteria` 逐条判；判官拿到的是各轮回复、只有各轮消息的会话记录，以及工作区是 Git 仓库时的前后差别。

**6. 判据的通过口径**

取「列出的判据全成立才算过」：`judge.pass_threshold` 显式写 `1.0`，十二条用例每一条都写。不写就是按条计分、取默认阈值，过七成就算过，而这十二条用例的预期结果本来写的就是「这几样都要做到」。

**7. 消息与上下文怎么渲染**

每条用例的用户消息原样发进会话，被测那侧是 Claude Code。技能由框架装进工作区，不接在消息前面；钩子一律不生效，所以判据里没有哪一条靠钩子触发。多轮用例的每一轮都是用户消息——这套方案的多轮只收 `user` 角色，被测那侧自己上一轮说过的话只能从会话记录里读到，判官也是从那里读各轮的回复。TC-5 的八条判据逐轮钉住那一轮实际给出的回复。

**8. 跑不了原样的那几条**

- **判官默认拿到的材料里没有工具调用。** 这一版 skill-up 给判官的会话记录只有各轮的消息（角色、内容、轮次），没有工具调用；规则型判据里查「调用过某个工具」的那一类，在 Claude Code 这条道上认不到内置工具（试跑里报 `tool "Read" was not called`）。所以 TC-8 的「不读模板」与 TC-9 的「没有写盘动作」这类判据，各自把核对办法写进判据正文，由判官用 Bash 去读被测那侧的会话记录：会话记录在用户主目录 `.claude/projects/` 下、以工作区路径把非字母数字字符换成 `-` 命名的目录里，判官自己那份会话记录（开头带 `You are an expert evaluator`）跳过。读不到会话记录时按不满足判，不放行。
- **判据引用技能文件真实内容的地方不靠判官去读技能文件。** 判官那一步工作区里的技能已经卸掉，试跑里判官去读技能目录下的判据文件报 `File does not exist`。所以 TC-8、TC-9、TC-10 的判据把 14 条判据的原文与模板的十个栏目标题逐字抄进判据正文，判官照着判据里抄的原文比；不拿被测那侧的转述当证据。
- **工作区的前后差别里会多出框架自己写进去的提示文件。** 那是 `.skill-up/prompts/prompt.txt`，就是把这条用例的用户消息落成文件，不是被测那侧写的；判据里已经把它和 `.claude/` 下的技能文件一并排除。
- **TC-10 不开 Git 基线。** 那一条的判据只看回复本身，技能在这一条上不写文件，盘上没有东西要对照；不开基线时前后差别不生成，判官材料里就没有这一项，判据里也没有哪一条提到它。
- **`cases.defaults.timeout_seconds` 显式写 1800。** 技能用例一条要走完被测那侧的整轮会话再等判官判一次，不写就是吃默认值，顶到超时那一条整条报 ERROR、拿不到结论。
- **多轮用例只收用户消息：确认。** TC-5 的两轮都是用户消息，没有哪一轮要拿被测那侧自己上一轮的回答当输入。
- 其余与设计稿一致，没有出入：五条规程的执行器都是控制器、不派子代理；夹具里没有名字以 `.` 开头的文件；这一批不用环境准备步骤，也不用任何外部服务。

**9. 本机版本与实测**

本机 `skill-up --version` 是 0.16.0，仓库里那份使用要点写的是 0.14.0，两处版本不一致；下面凡是要用到运行时行为的，都在本机实测过再采用，没核的标「待确认」：

- 相对路径的基准退让到 `evals/` 那一层：已核（这一批的 `validate` 与 `list-cases` 都按这个基准加载了 12 条用例）。
- 判官默认材料里没有工具调用：已核（试跑里判官上下文那份会话记录只有各轮消息）。
- 规则型判据查不到内置工具：已核（试跑里那条用例报 `tool "Read" was not called`）。
- 被测那侧的会话记录落在用户主目录 `.claude/projects/` 下、以工作区路径命名：已核（试跑里按这条路径读到了被测那侧的记录，工具调用在里面按 `"name":"Read","input":{"file_path":…}` 这种写法存着）。
- 判官按判据里写的 Bash 办法读会话记录并据此判：已核（这一批的子集试跑里，TC-8 的「不读模板」与「没有写盘动作」、TC-9 的「没有写盘动作」三条判据的证据里都写着判官找到了会话目录、列出了被测那侧读写过的文件路径、几样写盘工具的出现次数都是 0）。
- 判官那一步工作区里的技能已经卸掉、读不到技能文件：已核（试跑里判官去读技能目录下的判据文件报 `File does not exist`）。
- 判官默认材料里没有夹具里的文档：已核（fix round 1 回 1 第 1 遍里 TC-7 的判官证据写着「所提供的评审材料没有包含需求文档正文，无法验证这些事项确实是文档中缺失的内容」）；所以 TCOV-16、TCOV-40、TCOV-41 把文档给了什么、没给什么写进判据文字，判官不读夹具也能判。
- `judge.context.profile` 只认 `minimal` 与 `standard`：已核（试跑里写 `full` 被 `validate` 拒掉，改成 `standard` 通过）。
- 判官按条计分、阈值写 `1.0` 时每条判据都成立才算过：已核。
- 工作区是 Git 仓库时前后差别给到判官，且只多出框架自己写的提示文件：已核（试跑与子集试跑里那份差别只有 `.skill-up/prompts/prompt.txt`）。
- 判官把一条判据里列的 14 条原文拆成 14 个结论交回来：已核（子集试跑里 TC-10 触发过一次，报 `expected 3 criterion results, got 14`，带纠正提示重给一次后通过）；所以嵌了 14 条原文的三条判据开头各写一句「本条判据只判一次、只给一个结论」。
- 钩子不生效：这一批没有判据靠钩子触发，照使用要点里的结论写，标「待确认」。
- TCOV-44、TCOV-45、TCOV-52 依赖判官用 Bash 读本机的会话记录：已核（上面第 8 条第一项）。判官要有 Bash、要有本机会话目录的命名规则（用户主目录 `.claude/projects/` 下、以工作区路径把非字母数字字符换成 `-` 命名的目录）；换一台机器复跑、判官读不到记录时，这三条判不满足。
- 配置里写的判官模型、实际跑的判官模型、被测那侧的模型：已核。配置里十二份用例的 `judge.model` 写的是 `opus`；跑测日志里每次判官启动都有一行 `Model "claude-sonnet-4-6" is restricted by your organization's settings. Using claude-opus-5 instead.`，所以判官实际跑的是 `claude-opus-5`；被测那侧的模型是从被测那侧的会话记录里读到的 `deepseek-flash`（第二轮三遍全量里有一遍报 `unrecognized_model`，那一遍没跑起来）。判官重给的次数按轮记：第三轮三遍全量 2 次（都是 TC-10，判官把一条判据里嵌的 14 条原文拆成 14 个结论）、第二轮三遍全量 3 次（TC-10 两次、TC-8 一次判官输出解析失败）、fix round 1 的两回三遍报告里没有记、fix round 2 的三遍 3 次、fix round 3 的三遍 0 次（TC-1 单独跑的第 1 组另有 1 次）、fix round 4 头一回三遍 2 次（TC-10 第 1 遍、TC-1 第 2 遍）、fix round 4 重跑的三遍 1 次（TC-10 第 2 遍）、fix round 5 的三遍 1 次（第 3 遍 TC-10）。每次重给后都拿到了结论。

### 1.3 怎么跑、报告落在哪

在仓库根目录下执行。跑测前先校验整份配置，再对照用例清单：

```text
skill-up validate evals/architecture-design/eval.yaml
skill-up list-cases evals/architecture-design/eval.yaml
```

改动用例或技能后，先做调试跑：只跑改动涉及的用例，用 `--include-case-name` 按用例 `id` 选，传到单独的 `-debug` 目录，不算验收：

```text
skill-up run "$PWD/evals/architecture-design/eval.yaml" --include-case-name "tp01-01-TC-1-answer_all_criteria" --iteration 0 --output-dir "$PWD/evals/architecture-design/runs/<yyyy-MM-dd-HHmm>-debug"
```

正式验收一个批次取一个时间戳目录，三遍都共用它；每遍一条命令，显式传 `--iteration 0` 与 `--output-dir`。**`eval.yaml` 与 `--output-dir` 都给绝对路径**——报告落在哪儿一眼看得清，不用先算基准：

```text
ts=$(date +%Y-%m-%d-%H%M)
skill-up run "$PWD/evals/architecture-design/eval.yaml" --iteration 0 --output-dir "$PWD/evals/architecture-design/runs/$ts"
```

报告落在 `evals/architecture-design/runs/<这批的时间戳>/`，底下 `iteration-1/` 到 `iteration-3/` 是 skill-up 自己追加的——这批里跑的第几遍就是几。下一批另取一个时间戳，落进新目录，盖不掉这一批。

**每遍跑完先读 `result.json` 再决定跑不跑下一遍**：`case_results` 里任意一条不是 `PASS`（含 `ERROR`），这一批就没通过，停下不再跑下一遍；这个批次目录原样留着，不入库。修完另开新时间戳批次，从第一遍重跑三遍。跑测过程中不改配置；改了配置，这一批作废，按新配置重开批次。

**报告出哪两种格式**：配置里 `report.formats` 那一栏列 `json` 与 `html`。`json` 给机器读——每条判据过没过、每一步花了多久都在里面；`html` 给人看，一轮跑完直接翻它。这一栏不列 `html` 就不出 HTML，事后要补得拿 `report` 子命令从 `result.json` 另生成一份。

**跑过之后的结论记在哪**：哪几条没过、为什么、下一轮改什么，记在这一批报告里的 `result.json` 与那份 HTML 里，不另起一份、也不写回产出那几份文档。

不进 git：仓库 `.gitignore` 里那条 `evals/*/runs/` 把整个报告目录盖住了。

### 1.4 成品落点

| 成品 |
|:---|
| `eval.yaml` |
| `cases/` |
| `fixtures/` |

`eval.yaml` 一份，是这一批的运行配置；`cases/` 下 12 个 `.yaml`，一条用例一个；`fixtures/repos/` 下 10 个夹具目录、共 17 个文件，是 TC-1 至 TC-7、TC-9、TC-11 与 TC-12 的夹具。表里的路径都从评测材料根 `evals/architecture-design/` 算起。
