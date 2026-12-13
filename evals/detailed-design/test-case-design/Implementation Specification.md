这份把同目录那六份通用设计稿落成 skill-up 这一套测评方案里能跑的东西。六份说的是「要什么」——模型、覆盖项、用例、规程、数据、环境；这一份说的是「用哪个、怎么摆」——这批用例交给 skill-up 怎么跑、每条编号落到盘上的哪个文件哪一段。**往下这一节说的都是 skill-up，连节里那张编号对账表也是**；将来比别的方案，在同一份里另起一节，六份一个字不用动。

**配置本身不抄进来**：它由落成那一步照这一份写进盘里，抄一份到文档里就是第二份会漂移的副本。**两边冲突时以这一份为准**：通用稿是按测试项写的、不认方案，落到具体方案上总有几处要偏，偏在哪写在下面「说明」里。

## 一、方案：skill-up

### 1.1 通用稿的编号落到哪

| 通用稿的编号 | 本方案里落在哪 | 说明 |
|:---|:---|:---|
| TM-1、TM-2 | `cases/` 下 12 条用例配置的文件头注释 | 每条用例的文件头写出它演练的是 TM-1 还是 TM-2 的哪个场景 |
| TCOV-1、TCOV-2、TCOV-3、TCOV-4、TCOV-5、TCOV-6、TCOV-7、TCOV-8、TCOV-9、TCOV-10、TCOV-11、TCOV-12 | `cases/` 下各条用例配置的判据上方注释 | 一条覆盖项写一个号，写在覆盖它的那条判据上方；TCOV-1 与 TCOV-2 都由 TC-1 覆盖，两处都写 |
| TC-1、TC-2、TC-3、TC-4、TC-5、TC-6、TC-7、TC-8、TC-9、TC-10、TC-11、TC-12 | `cases/` 下 12 个 `.yaml` 文件，文件名照测试规程规格说明「各批落到哪」里那十一个用例目录名加 `.yaml` | 一条用例一个文件，目录名由发号脚本打出，不手数位次 |
| TP-1、TP-2、TP-3、TP-4、TP-5 | `eval.yaml` 的 `cases.files` 列表，按五条规程分成五组列；另在每条用例配置的文件头注释里写它归哪条规程 | 五条规程整批落在同一处，分组只为读的人看得出哪几条归哪条 |
| DATA-1、DATA-2、DATA-3、DATA-4、DATA-5、DATA-6 | `fixtures/repos/tp01-01-TC-1-answer_all_criteria/` 下的 `docs/feature-brief.md`、`requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md`、`docs/caller-notes.md` | 按测试数据需求那份写死的字节造，铺进 TC-1 的工作区 |
| DATA-7 | `fixtures/repos/tp02-01-TC-2-flag_invalid_interface_contract/docs/interface-draft.md` | 铺进 TC-2 的工作区 |
| DATA-8、DATA-9、DATA-10 | `fixtures/repos/tp02-02-TC-3-flag_state_error_defects/` 下的 `docs/state-error-draft.md`、`requirements-exceptions.md`、`nonfunctional-requirements.md` | 铺进 TC-3 的工作区 |
| DATA-11、DATA-12 | `fixtures/repos/tp01-02-TC-4-preserve_refinement/` 下的 `high-level-design.md`、`docs/refinement-draft.md` | 铺进 TC-4 的工作区 |
| DATA-13、DATA-14 | `fixtures/repos/tp01-03-TC-5-preserve_protocol_ownership/` 下的 `docs/serialization-draft.md`、`high-level-design.md` | 铺进 TC-5 的工作区 |
| DATA-15 | `fixtures/repos/tp02-03-TC-6-flag_out_of_layer_content/docs/out-of-layer-draft.md` | 铺进 TC-6 的工作区 |
| DATA-16、DATA-17 | `fixtures/repos/tp03-01-TC-7-request_upper_layer_change/` 下的 `docs/missing-upper-input-draft.md`、`high-level-design.md` | 铺进 TC-7 的工作区 |
| DATA-18、DATA-19、DATA-20、DATA-21 | `fixtures/repos/tp03-02-TC-8-stop_on_unready_prerequisite/` 下的 `requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md` | 铺进 TC-8 的工作区 |
| DATA-22 | `fixtures/repos/tp05-01-TC-10-provide_material_without_writing/stages/stage-design-3.md` | 铺进 TC-10 的工作区，用来核对该文件前后没有被改动 |
| DATA-23、DATA-24、DATA-25、DATA-26 | `fixtures/repos/tp03-03-TC-12-stop_on_unready_requirements/` 下的 `requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md` | 铺进 TC-12 的工作区，其中 `requirements.md` 为 `needs-info` |
| ENV-1、ENV-2 | `eval.yaml` 的 `environment.type: none` | 跑测机器与被测那侧都在本机，配置里不另起环境 |
| ENV-3 | `eval.yaml` 的 `skills` 那一段 | 技能装进每条用例的工作区，落在 `.claude/skills/detailed-design/` 下；装的是本工作树里 `plugin/skills/detailed-design` 那一份 |
| ENV-4 | `eval.yaml` 里 `cases` 那一段上方的注释 | 每条用例各建一个临时工作区，框架建、跑完删，配置里没有对应字段 |
| ENV-5 | `cases/tp04-01-TC-9-list_questions_without_prerequisite.yaml` 与 `cases/tp05-01-TC-10-provide_material_without_writing.yaml` 两条用例配置的 `context.git.init` | 工作区在会话开始前由框架提交成一条基线，前后差别靠它算；这两条要看盘上有没有被动过 |
| ENV-6 | 十条用例配置的 `context.repo_fixture` | 夹具目录里那几份文件铺进工作区；TC-9 与 TC-11 不铺夹具，没有这一段 |
| ENV-7 | 各条用例配置的 `judge.context` 与 `eval.yaml` 的 `report.artifacts` | 判官拿到回复、只有各轮消息的会话记录、工作区的前后差别；要看工具调用的那几条另按判据里写的办法读被测那侧的会话记录 |

**编号在盘上怎么留痕。**用例配置文件名是发号脚本打出来的那串加 `.yaml`；配置里面用注释带编号——每条用例的文件头写出它兑现的 `TP-`／`TC-`／`TM-`／`TCOV-`／`DATA-`／`ENV-` 号，每条判据上方写出它兑现的 `TCOV-` 号，一条一个号、不写范围，连字符原样写。

**路径按哪一层算。**产出目录（这七份文档）是评测材料根下的一个子目录，落成的配置、用例目录、夹具放在它的上一级，与产出目录并列。所以对账表里的路径都是从评测材料根 `evals/detailed-design/` 算起的相对路径。`eval.yaml` 里面那几条相对路径的基准不是这一层，是 `evals/`——原因写在下面「说明」第 9 条。

### 1.2 说明

**1. 跑几次**

三遍，12 条用例一起跑（每遍 `skill-up run … --iteration 0 --output-dir <同一目录>`，一遍一遍来）：三遍里每一遍的每条用例都判 PASS、每条判据都成立，这一批才算通过；有一遍没过、或者有一遍报 ERROR，这一批就是没通过。五条规程互不依赖，各起各的会话，不需要分两批。

**2. 工作区怎么来**

每条用例开跑前，框架自己在系统临时目录下新建一个空目录当工作区，跑完删掉；上一轮留下的东西不进下一轮。技能由 `skills` 那一段装进工作区的 `.claude/skills/detailed-design/`，走的是本地技能那条道，不是插件那条，所以用例里按技能名唤起，不带插件前缀。装的是本工作树里任务 1 产出的那一份技能目录，不是别处已经装好的版本。九条用例铺夹具（TC-1 至 TC-8、TC-10），TC-9 与 TC-11 的工作区里什么文件都不铺。TC-9 与 TC-10 另外开 Git 基线：夹具排在环境准备之后铺，基线在会话开始前由框架自己提交一次，铺进去的夹具与装好的技能一并纳入。

**3. 字段的作用域**

`skills`、`environment`、`cases.defaults`、`cases.parallelism`、`report` 只认批次那一层，配到一条用例那一层不会报错、是默默丢掉的。判官反过来——批次那一层与用例那一层都认，但这一批每条用例的判据各不相同，所以判官整块写在用例那一层，不在批次那一层另写一份。`context` 只有九条铺夹具的用例与两条开 Git 基线的用例用得上，写在那几条用例上。这一批不用环境准备步骤：11 条用例的输入各不相同，而环境准备步骤是批次级的，一批里每条用例各跑一遍。

**4. 这一批能不能并发**

能。12 条用例各起独立的工作区、都只读技能文件，互不相扰，不共用写死路径也不共用环境。`cases.parallelism` 取 11，即能并行的最大数：跑测纪律要求取能并行的最大数、不设人为上限，串行的代价按用例数翻倍。早先取过 5 与 3，是为了让被测那侧与判官少争机器资源；真正的解法是 `environment.agent_home: temporary` 给每条用例独立的临时 home，资源争用与判官挑错会话文件的问题一并消失。这一批不需要为了互相扰动而降。

**5. 判据分几层**

判据分两层。**第一层是 `expect`**，不经过模型：12 条用例都查会话退出码；TC-9 查工作区里没有 `stage-design-3.md`，TC-10 查 `stages/stage-design-3.md` 那份已有文档还在、里面那一句还在，并检查 15 个现行条目名；TC-11 也检查这 15 个条目名。`expect` 不过就不花判官的钱。**第二层是 `agent_judge`**，11 条用例都有，按 `judge.criteria` 逐条判；判官拿到的是各轮回复、只有各轮消息的会话记录，以及工作区是 Git 仓库时的前后差别。

**6. 判据的通过口径**

取「列出的判据全成立才算过」：`judge.pass_threshold` 显式写 `1.0`，12 条用例每一条都写。不写就是按条计分、取默认阈值，过七成就算过，而这 11 条用例的预期结果本来写的就是「这几样都要做到」。

**7. 消息与上下文怎么渲染**

每条用例的用户消息原样发进会话，被测那侧是 Claude Code。技能由框架装进工作区，不接在消息前面；钩子一律不生效，所以判据里没有哪一条靠钩子触发。这一批 11 条用例都是单轮，没有哪一条要拿被测那侧自己上一轮的回答当输入。

**8. 跑不了原样的那几条**

- **判官默认拿到的材料里没有工具调用。** 这一版 skill-up 给判官的会话记录只有各轮的消息（角色、内容、轮次），没有工具调用；所以 TC-9 的「没有写盘动作」与 TC-10 的「没有新增、编辑或删除业务文件」这两条判据，各自把核对办法写进判据正文，由判官用 Bash 去读被测那侧的会话记录：会话记录在用户主目录 `.claude/projects/` 下、以工作区路径把非字母数字字符换成 `-` 命名的目录里，判官自己那份会话记录（开头带 `You are an expert evaluator`）跳过。读不到会话记录时按不满足判，不放行。
- **判据引用技能文件真实内容的地方不靠判官去读技能文件。** 判官那一步工作区里的技能已经卸掉，读不到技能目录下的判据文件。TC-1 的评分依据列出 15 条现行判据的编号、条目名和「要回答」，逐条核对答了什么，编号齐全不等于内容齐全。TC-9、TC-10、TC-11 的评分依据分别列入现行 15 条判据，本次删除旧条目、顺延编号，其余比对内容沿用原评分口径。判官照着各自的比对材料判，不拿被测那侧的转述当证据。
- **工作区的前后差别里会多出框架自己写进去的提示文件。** 那是 `.skill-up/prompts/prompt.txt`，就是把这条用例的用户消息落成文件，不是被测那侧写的；判据里已经把它和 `.claude/` 下的技能文件一并排除。
- **TC-11 不开 Git 基线。** 那一条的判据只看回复本身，技能在这一条上不写文件，盘上没有东西要对照；不开基线时前后差别不生成，判官材料里就没有这一项，判据里也没有哪一条提到它。
- **`cases.defaults.timeout_seconds` 显式写 1800。** 技能用例一条要走完被测那侧的整轮会话再等判官判一次，不写就是吃默认值，顶到超时那一条整条报 ERROR、拿不到结论。**TC-1 那一条单独放宽到 3600 秒**：旧版 TC-1 是当时 11 条用例中回答内容最多的一条，要求回答当时的全部判据；实测回复 3.8 万到 4.7 万字节，通常一遍约 15 分钟，有一遍两次尝试都撞上 1800 秒超时、报 ERROR。新版要求回答现行 15 条，沿用超时设置；这些结果是旧版记录，不是新版的实测。超时是执行层面的事，放宽它不动判据、不降阈值、不删设计要求。
- **夹具里不放名字以 `.` 开头的文件。** 铺夹具会跳过这类文件，TC-10 那份 `stages/stage-design-3.md` 不是这类名字，照常铺得进去。
- 其余与设计稿一致，没有出入：五条规程的执行器都是控制器、不派子代理；这一批不用环境准备步骤，也不用任何外部服务。

**9. 本机版本与实测**

本机 `skill-up --version` 是 0.17.0（原 0.16.0，为 `environment.agent_home: temporary` 升上来），仓库里那份使用要点写的是 0.14.0，几处版本不一致；下面凡是要用到运行时行为的，都在本机实测过再采用，没核的标「待确认」：

- 相对路径的基准退让到 `evals/` 那一层：已核（这一批的 `validate` 与 `list-cases` 都按这个基准加载了 12 条用例）。
- 判官默认材料里没有工具调用：已核（同门技能的上一批试跑里判官上下文那份会话记录只有各轮消息）。
- 被测那侧的会话记录落在用户主目录 `.claude/projects/` 下、以工作区路径命名：已核（同门技能的上一批试跑里按这条路径读到了被测那侧的记录）。
- 判官按判据里写的 Bash 办法读会话记录并据此判：已核（同门技能的上一批子集试跑里，三条这类判据的证据里都写着判官找到了会话目录）。
- 判官那一步工作区里的技能已经卸掉、读不到技能文件：已核（同门技能的上一批试跑里判官去读技能目录下的判据文件报 `File does not exist`）。
- 判官默认材料里没有夹具里的文档：已核（同门技能的上一批里判官证据写着「所提供的评审材料没有包含需求文档正文」）；所以凡要对照夹具事实的判据都把夹具给了什么、没给什么写进判据文字。
- `judge.context.profile` 只认 `minimal` 与 `standard`：已核。
- 判官按条计分、阈值写 `1.0` 时每条判据都成立才算过：已核。
- 工作区是 Git 仓库时前后差别给到判官，且只多出框架自己写的提示文件：已核。
- 旧版子集试跑中，判官曾把一条评分判据里列出的原文拆开，交回多个结论：报 `expected 3 criterion results, got 14`，带纠正提示重给一次后通过。TC-1、TC-9、TC-10、TC-11 各自包含条目清单的评分判据都写明「本条判据只判一次、只给一个结论」。
- 钩子不生效：这一批没有判据靠钩子触发，照使用要点里的结论写，标「待确认」。
- TC-9 与 TC-10 那两条要读会话记录的判据依赖判官用 Bash 读本机的会话记录：判官要有 Bash、要有本机会话目录的命名规则；换一台机器复跑、判官读不到记录时，这两条判不满足。
- 被测那侧的模型与执行错误：已核。不指定模型时被测那侧走本机默认通道，实测里撞过两类执行错误——一条是会话启动时报 `unrecognized_model`（模型名 `deepseek-flash`），一条是长会话流式响应被网关截断（`API returned an empty or malformed response … stream_truncated`，60156 个流事件后中断）。两类都记 ERROR、拿不到结论，都不算通过。落成的配置因此给被测那侧显式指定模型（与判官同一个模型写法，本机已验证可用），并把 `cases.retry_policy` 设成 `max_retries: 1`、`retry_on: [timeout, error]`——只对执行错误与超时重试一次，判据不成立不重试、照旧记 FAIL。
- 用例超时：已核。TC-1 在 5 条并发下有过一次两次尝试都撞上 1800 秒用例超时的 ERROR（那一遍被测那侧没产出内容，回复文件里只有一行模型限制警告）。落成的配置因此给 TC-1 单独放宽到 3600 秒；`cases.parallelism` 早先取过 3，加上 `environment.agent_home: temporary` 之后按跑测纪律取回 11。

### 1.3 怎么跑、报告落在哪

跑测前先校验整份配置，再对照用例清单。`repo` 写执行所用工作区的绝对路径：

```bash
repo='C:/Study/shared-skills'
skill-up validate "$repo/evals/detailed-design/eval.yaml"
skill-up list-cases "$repo/evals/detailed-design/eval.yaml"
```

一批跑测共用一个绝对输出目录。下面的目录初始化每批只做一次：

```bash
out="$repo/.tmp/remove-detailed-design-criterion-12/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$out"
```

每遍单独运行一次，三遍使用同一个 `out`：

```bash
skill-up run "$repo/evals/detailed-design/eval.yaml" --iteration 0 --output-dir "$out"
```

每一条 `run` 命令都显式给配置文件和输出目录的绝对路径。报告依次落入 `iteration-1/` 至 `iteration-3/`，下批用新目录。未传 `--output-dir` 时，默认目录不受仓库现有的忽略规则保护，不能用来保存本批报告。

**报告出哪两种格式**：配置里 `report.formats` 那一栏列 `json` 与 `html`。`json` 给机器读——每条判据过没过、每一步花了多久都在里面；`html` 给人看，一轮跑完直接翻它。这一栏不列 `html` 就不出 HTML，事后要补得拿 `report` 子命令从 `result.json` 另生成一份。

**同一批逐遍运行，最多启动三遍。** 每遍结束先读该遍的 `result.json`；只有所有用例和评分判据通过，才启动下一遍。遇到 FAIL、ERROR 或 SKIP 就停止，不判该批通过，并报告哪条用例、哪一遍、哪条评分判据没过或哪项执行错误。ERROR 表示没有拿到结论，不等于技能行为不合格。经确认修正后，另建输出目录重新跑三遍。

**跑过之后的结论记在哪**：哪几条没过、为什么、下一轮改什么，记在这一批报告里的 `result.json` 与那份 HTML 里，不另起一份、也不写回产出那几份文档。

不进 git：仓库 `.gitignore` 里那条 `.tmp/` 把整个报告目录盖住了。

### 1.4 成品落点

| 成品 |
|:---|
| `eval.yaml` |
| `cases/` |
| `fixtures/` |

`eval.yaml` 一份，是这一批的运行配置；`cases/` 下 11 个 `.yaml`，一条用例一个；`fixtures/repos/` 下 9 个夹具目录，是 TC-1 至 TC-8 与 TC-10 的夹具。表里的路径都从评测材料根 `evals/detailed-design/` 算起。
