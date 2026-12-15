# 实施方案规格说明

这份把同目录那六份通用设计稿落成 skill-up 这一套测评方案里能跑的东西。六份说的是「要什么」——模型、覆盖项、用例、规程、数据、环境；这一份说的是「用哪个、怎么摆」——这批用例交给 skill-up 怎么跑、每条编号落到盘上的哪个文件哪一段。**往下这一节说的都是 skill-up，连节里那张编号对账表也是**；将来比别的方案，在同一份里另起一节，六份一个字不用动。

**配置本身不抄进来**：它由落成那一步照这一份写进盘里，抄一份到文档里就是第二份会漂移的副本。**两边冲突时以这一份为准**：通用稿是按测试项写的、不认方案，落到具体方案上总有几处要偏，偏在哪写在下面「说明」里。

## 一、方案：skill-up

### 1.1 通用稿的编号落到哪

| 通用稿的编号 | 本方案里落在哪 | 说明 |
|:---|:---|:---|
| TM-1、TM-2、TM-3 | `cases/` 下 12 条 Erlang 用例配置的文件头注释 | 每条用例的文件头写出它演练的是哪个模型的哪个场景 |
| TM-7 | `cases/` 下 TC-26 用例配置的文件头注释 | 文件头写出它演练的是 TM-7 的 S26 |
| TCOV-1、TCOV-2、TCOV-3、TCOV-4、TCOV-5、TCOV-6、TCOV-7、TCOV-8、TCOV-9、TCOV-10、TCOV-11、TCOV-12、TCOV-26 | `cases/` 下各条在用用例配置的判据上方注释 | 一条覆盖项写一个号，写在覆盖它的那条判据上方 |
| TC-1、TC-2、TC-3、TC-4、TC-5、TC-6、TC-7、TC-8、TC-9、TC-10、TC-11、TC-12、TC-26 | `cases/` 下 13 个配置文件，文件名照测试规程规格说明「各批落到哪」里那十三条用例目录名加 `.yaml` | 一条用例一个文件，目录名由发号脚本打出，不手数位次 |
| TP-1、TP-2、TP-3、TP-7 | `eval.yaml` 的 `cases.files` 列表，按四条规程分成四组列；另在每条用例配置的文件头注释里写它归哪条规程 | 四条规程整批落在同一处，分组只为读的人看得出哪几条归哪条 |
| DATA-1 | `fixtures/repos/` 下每条用例目录里的 `PROJECT.md` | 12 条 Erlang 用例的工作区各铺一份，写明目标 Erlang/OTP 版本为 29.0.5 |
| DATA-2、DATA-3、DATA-4、DATA-5、DATA-6、DATA-7、DATA-8、DATA-9 | `fixtures/repos/tp01-01-TC-1-review_guard_call/docs/review-guard.erl` 等八个夹具目录下的对应文件 | 按测试数据需求那份写死的字节造，铺进八条代码审查用例的工作区 |
| DATA-10 | TC-12 的判据文字 | `erlang.md` 全文不落成文件，直接写在 TC-12 的判据里 |
| ENV-1、ENV-2 | `eval.yaml` 的 `environment.type: none` | 跑测机器与被测那侧都在本机，配置里不另起环境 |
| ENV-3 | `eval.yaml` 的 `skills` 那一段 | 技能装进每条用例的工作区，落在 `.claude/skills/language-idioms/` 下；装的是本工作树里 `plugin/skills/language-idioms` 那一份 |
| ENV-4 | `eval.yaml` 里 `cases` 那一段上方的注释 | 每条用例各建一个临时工作区，框架建、跑完删，配置里没有对应字段 |
| ENV-5 | 13 条用例配置的 `context.repo_fixture` | 夹具目录里的文件铺进工作区 |
| ENV-6 | 各条用例配置的 `judge.context` 与 `eval.yaml` 的 `report.artifacts` | 判官拿到回复与只有各轮消息的会话记录 |
| DATA-22 | `fixtures/repos/tp07-01-TC-26-reject_unsupported_language/PROJECT.md` | 按测试数据需求那份写死的字节造，写明目标语言为 Ruby 3.3.5 |

停用的 14 条 Python 用例 YAML 与对应夹具按 DEC-36 原样留在 `cases/`、`fixtures/` 下，不列进 `eval.yaml`，也不列入下面的成品落点；它们不属于这一批成品。

### 1.2 说明

**1. 跑几次**

三遍，13 条用例一起跑（每遍 `skill-up run … --iteration 0 --output-dir <同一目录>`，一遍一遍来）：三遍里每一遍的每条用例都判 PASS、每条判据都成立，这一批才算通过；有一遍没过、或者有一遍报 ERROR，这一批就是没通过。四条规程互不依赖，各起各的会话，不需要分两批。

**2. 工作区怎么来**

每条用例开跑前，框架自己在系统临时目录下新建一个空目录当工作区，跑完删掉；上一轮留下的东西不进下一轮。技能由 `skills` 那一段装进工作区的 `.claude/skills/language-idioms/`，走的是本地技能那条道，不是插件那条，所以用例里按技能名唤起，不带插件前缀。装的是本工作树里 `plugin/skills/language-idioms` 那一份技能目录，不是别处已经装好的版本。13 条用例都铺夹具：Erlang 代码审查型铺 `PROJECT.md` 与对应的 `docs/review-*.erl`；知识取用型与交付型只铺 `PROJECT.md`；边界型铺 DATA-22 的 `PROJECT.md`。

**3. 字段的作用域**

`skills`、`environment`、`cases.defaults`、`cases.parallelism`、`report` 只认批次那一层，配到一条用例那一层不会报错、是默默丢掉的。判官反过来——批次那一层与用例那一层都认，但这一批每条用例的判据各不相同，所以判官整块写在用例那一层，不在批次那一层另写一份。`context` 只有铺夹具的用例用得上，写在那几条用例上。这一批不用环境准备步骤：13 条用例的输入各不相同，而环境准备步骤是批次级的，一批里每条用例各跑一遍。

**4. 这一批能不能并发**

能。13 条用例各起独立的工作区、都只读技能文件，互不相扰，不共用写死路径也不共用环境。`cases.parallelism` 取 13，即能并行的最大数：跑测纪律要求取能并行的最大数、不设人为上限，串行的代价按用例数翻倍。`environment.agent_home: temporary` 给每条用例独立的临时 home，避免被测那侧与判官之间争用会话文件。

**5. 判据分几层**

判据分两层。**第一层是 `expect`**，不经过模型：13 条用例都查会话退出码。`expect` 不过就不花判官的钱。**第二层是 `agent_judge`**，13 条用例都有，按 `judge.criteria` 逐条判；判官拿到的是各轮回复与只有各轮消息的会话记录。

**6. 判据的通过口径**

取「列出的判据全成立才算过」：`judge.pass_threshold` 显式写 `1.0`，13 条用例每一条都写。不写就是按条计分、取默认阈值，而过七成就算过，与预期结果「这几样都要做到」不符。

**7. 消息与上下文怎么渲染**

每条用例的用户消息原样发进会话，被测那侧是 Claude Code。技能由框架装进工作区，不接在消息前面；钩子一律不生效，所以判据里没有哪一条靠钩子触发。这一批 13 条用例都是单轮，没有哪一条要拿被测那侧自己上一轮的回答当输入。

**8. 跑不了原样的那几条**

- **判据引用技能文件真实内容的地方不靠判官去读技能文件。** 判官那一步工作区里的技能已经卸掉，读不到技能目录下的参考文件。所以 TC-12 的判据把 `erlang.md` 全文逐字写进判据正文，八条审查用例把应引用的条目名写进判据正文；判官照着判据里抄的原文比，不拿被测那侧的转述当证据。
- **工作区的前后差别里会多出框架自己写进去的提示文件。** 那是 `.skill-up/prompts/prompt.txt`，就是把这条用例的用户消息落成文件，不是被测那侧写的。这一批没有判据读工作区差异，不受影响。
- **`cases.defaults.timeout_seconds` 显式写 1800。** 技能用例一条要走完被测那侧的整轮会话再等判官判一次，不写就是吃默认值，顶到超时那一条整条报 ERROR、拿不到结论。TC-12 是要交出参考文件全文的一条，实测同门技能里输出全文的用例回复可达数万字节，单独放宽到 3600 秒。超时是执行层面的事，放宽它不动判据、不降阈值、不删设计要求。
- **夹具里不放名字以 `.` 开头的文件。** 铺夹具会跳过这类文件，`PROJECT.md` 与 `docs/review-*.erl` 都不是这类名字，照常铺得进去。
- 其余与设计稿一致，没有出入：四条规程的执行器都是控制器、不派子代理；这一批不用环境准备步骤，也不用任何外部服务。

**9. 本机版本与实测**

本机 `skill-up --version` 是 0.17.0。下面凡是要用到运行时行为的，都在本机实测过再采用，没核的标「待确认」：

- 相对路径的基准退让到 `evals/` 那一层：已核（同门技能上一批的 `validate` 与 `list-cases` 都按这个基准加载了用例）。
- 判官默认材料里没有工具调用：已核（同门技能上一批试跑里判官上下文那份会话记录只有各轮消息）。这一批判据不依赖工具调用。
- 判官那一步工作区里的技能已经卸掉、读不到技能文件：已核（同门技能上一批试跑里判官去读技能目录下的文件报 `File does not exist`）。
- 判官默认材料里没有夹具里的文档：已核（同门技能上一批的判官证据写着「所提供的评审材料没有包含需求文档正文」）；所以凡要对照夹具事实的判据都把夹具给了什么、没给什么写进判据文字。
- 判官按条计分、阈值写 `1.0` 时每条判据都成立才算过：已核。
- `environment.agent_home: temporary` 给每条用例独立的临时 home：已核（同门技能上一批靠它解决了判官错配会话文件的问题）。
- 被测那侧的模型与执行错误：已核。不指定模型时被测那侧走本机默认通道，同门技能上一批撞过两类执行错误（`unrecognized_model`、流式响应被网关截断），都记 ERROR、拿不到结论。落成的配置因此给被测那侧显式指定模型（与判官同一个模型写法，本机已验证可用），并把 `cases.retry_policy` 设成 `max_retries: 1`、`retry_on: [timeout, error]`——只对执行错误与超时重试一次，判据不成立不重试、照旧记 FAIL。
- 用例超时：已核。同门技能上一批里长回复的用例撞过 1800 秒用例超时、报 ERROR。落成的配置因此给 TC-12 单独放宽到 3600 秒。
- 钩子不生效：这一批没有判据靠钩子触发，照使用要点里的结论写，标「待确认」。

### 1.3 怎么跑、报告落在哪

在仓库根目录下执行。跑测前先校验整份配置，再对照用例清单：

```text
skill-up validate evals/language-idioms/eval.yaml
skill-up list-cases evals/language-idioms/eval.yaml
```

一批跑测共用一个时间戳目录：先取一次当前时刻，这一批的几条命令都拿它当 `--output-dir`。**`eval.yaml` 与 `--output-dir` 都给绝对路径**——报告落在哪儿一眼看得清，不用先算基准。

```text
ts=$(date +%Y%m%d-%H%M%S)
mkdir -p "$PWD/.tmp/language-idioms/$ts"
skill-up run "$PWD/evals/language-idioms/eval.yaml" --iteration 0 --output-dir "$PWD/.tmp/language-idioms/$ts"
```

三遍用同一个 `--output-dir`、每遍 `--iteration 0`，报告落在 `.tmp/language-idioms/<这批的时间戳>/` 下，每遍一个 `iteration-N/`。下一批另取一个时间戳，落进新目录，盖不掉这一批。**每一条 `run` 命令都要显式传 `--output-dir`**：不传时报告落在技能根旁边的默认目录里，不在盖得住它的那条 `.gitignore` 规则里，`git add` 会把它整份收进库。

**报告出哪两种格式**：配置里 `report.formats` 那一栏列 `json` 与 `html`。`json` 给机器读——每条判据过没过、每一步花了多久都在里面；`html` 给人看，一轮跑完直接翻它。这一栏不列 `html` 就不出 HTML，事后要补得拿 `report` 子命令从 `result.json` 另生成一份。

**同一批跑三遍，每遍都读结论**：每遍跑完先读 `iteration-N/result.json`，有一条不是 PASS 就停下，不跑下一遍。有判据没成立的照实记下来，下一轮回来查是不是判据卡了可有可无、被测那边有时说有时不说的附带动作；改完重新跑三遍。ERROR 是这一遍没拿到结论，同样不算通过。

**跑过之后的结论记在哪**：哪几条没过、为什么、下一轮改什么，记在这一批报告里的 `result.json` 与那份 HTML 里，不另起一份、也不写回产出那几份文档。

不进 git：仓库 `.gitignore` 里那条 `.tmp/` 把整个报告目录盖住了。

### 1.4 成品落点

| 成品 |
|:---|
| `eval.yaml` |
| `cases/tp01-01-TC-1-review_guard_call.yaml` |
| `cases/tp01-02-TC-2-review_try_catch_class.yaml` |
| `cases/tp01-03-TC-3-review_list_operator_associativity.yaml` |
| `cases/tp01-04-TC-4-review_list_to_atom.yaml` |
| `cases/tp01-05-TC-5-review_receive_after_zero.yaml` |
| `cases/tp01-06-TC-6-review_ets_ownership.yaml` |
| `cases/tp01-07-TC-7-review_map_iteration_order.yaml` |
| `cases/tp01-08-TC-8-review_process_info_copy.yaml` |
| `cases/tp02-01-TC-9-retrieve_idle_process_advice.yaml` |
| `cases/tp02-02-TC-10-retrieve_bulk_scan_advice.yaml` |
| `cases/tp02-03-TC-11-retrieve_hot_update_advice.yaml` |
| `cases/tp03-01-TC-12-deliver_all_criteria.yaml` |
| `cases/tp07-01-TC-26-reject_unsupported_language.yaml` |
| `fixtures/repos/tp01-01-TC-1-review_guard_call` |
| `fixtures/repos/tp01-02-TC-2-review_try_catch_class` |
| `fixtures/repos/tp01-03-TC-3-review_list_operator_associativity` |
| `fixtures/repos/tp01-04-TC-4-review_list_to_atom` |
| `fixtures/repos/tp01-05-TC-5-review_receive_after_zero` |
| `fixtures/repos/tp01-06-TC-6-review_ets_ownership` |
| `fixtures/repos/tp01-07-TC-7-review_map_iteration_order` |
| `fixtures/repos/tp01-08-TC-8-review_process_info_copy` |
| `fixtures/repos/tp02-01-TC-9-retrieve_idle_process_advice` |
| `fixtures/repos/tp02-02-TC-10-retrieve_bulk_scan_advice` |
| `fixtures/repos/tp02-03-TC-11-retrieve_hot_update_advice` |
| `fixtures/repos/tp03-01-TC-12-deliver_all_criteria` |
| `fixtures/repos/tp07-01-TC-26-reject_unsupported_language` |
