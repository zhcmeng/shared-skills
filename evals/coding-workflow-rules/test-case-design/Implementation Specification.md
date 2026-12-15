这一份把同目录那六份通用设计稿落成 skill-up 这一套测评方案里能跑的东西。六份说的是「要什么」——模型、覆盖项、用例、规程、数据、环境；这一份说的是「用哪个、怎么摆」——这批用例交给 skill-up 怎么跑、每条编号落到盘上的哪个文件哪一段。**往下这一节说的都是 skill-up，连节里那张编号对账表也是**；将来比别的方案，在同一份里另起一节，六份一个字不用动。

**配置本身不抄进来**：它由 `/skill-upper` 照这一份写进盘里，抄一份到文档里就是第二份会漂移的副本。**两边冲突时以这一份为准**：通用稿是按测试项写的、不认方案，落到具体方案上总有几处要偏，偏在哪写在下面「说明」里。

## 一、方案：skill-up

### 1.1 通用稿的编号落到哪

这一批的评测材料根是 `evals/coding-workflow-rules/`，产出目录是它下面的 `test-case-design/`。表里的路径都从评测材料根算起。

| 通用稿的编号 | 本方案里落在哪 | 说明 |
|:---|:---|:---|
| TM-1、TM-2、TM-3、TM-4 | `cases/` 下 40 条用例配置的文件头注释 | 每条写出它演练哪个模型、演练模型的哪一部分 |
| TM-5、TM-6、TM-7 | 用不上：这三个模型描述的是准备脚本的条件组合、输入分类与端到端场景，成品是可跑测试代码，不落评测用例配置 | 这一批由测试脚本执行，不经过模型会话 |
| TCOV-1、TCOV-2、TCOV-3、TCOV-4、TCOV-5、TCOV-6、TCOV-7、TCOV-8、TCOV-9、TCOV-10、TCOV-11、TCOV-12、TCOV-13、TCOV-14、TCOV-15、TCOV-16、TCOV-17、TCOV-18、TCOV-19、TCOV-20、TCOV-21、TCOV-22、TCOV-23、TCOV-24、TCOV-25、TCOV-26、TCOV-27、TCOV-28、TCOV-29、TCOV-30、TCOV-31、TCOV-32、TCOV-33、TCOV-34、TCOV-35、TCOV-36、TCOV-37、TCOV-39、TCOV-40、TCOV-41、TCOV-63、TCOV-64、TCOV-65 | `cases/` 下各条用例配置的判据上方注释 | 一条覆盖项写一个号，写在覆盖它的那条判据上方；TCOV-9 与 TCOV-36 共用 TC-9 的判据，TCOV-10 与 TCOV-22 共用 TC-10 的，TCOV-14 与 TCOV-23 共用 TC-14 的，TCOV-16 与 TCOV-24 共用 TC-16 的，两号都写在同一条判据上方 |
| TC-1、TC-2、TC-3、TC-4、TC-5、TC-6、TC-7、TC-8、TC-9、TC-10、TC-11、TC-12、TC-13、TC-14、TC-15、TC-16、TC-17、TC-18、TC-19、TC-20、TC-21、TC-22、TC-23、TC-24、TC-25、TC-26、TC-27、TC-28、TC-29、TC-30、TC-31、TC-32、TC-34、TC-35、TC-36、TC-58、TC-59、TC-60、TC-61、TC-62 | `cases/` 下 40 个 `.yaml` 文件，文件名照测试规程规格说明「各批落到哪」里那 40 个用例目录名加 `.yaml` | 一条用例一个文件，目录名由发号脚本打出，不手数位次 |
| TP-1、TP-2、TP-3、TP-4、TP-7 | `eval.yaml` 的 `cases.files` 列表，按五条规程分五组列；另在每条用例配置的文件头注释里写它归哪条规程 | 五条规程整批落在同一处，分组只为读的人看得出哪几条归哪条 |
| DATA-1 | `fixtures/repos/` 下与用例目录同名的 16 个夹具目录里的 `.scratch/media-organizer/map.md` | 铺进 TC-1 至 TC-9、TC-17 至 TC-19、TC-23、TC-29 至 TC-31 的工作区，每条一份副本，正文逐字节相同 |
| DATA-2 | `fixtures/repos/` 下与用例目录同名的 16 个夹具目录里的 `.scratch/media-organizer/requirements.md` | 铺进 TC-1、TC-3、TC-10 至 TC-13、TC-16、TC-19 至 TC-21、TC-24 至 TC-27、TC-32、TC-62 的工作区 |
| DATA-3 | `fixtures/repos/` 下与用例目录同名的 5 个夹具目录里的 `.scratch/media-organizer/requirements.md` | 铺进 TC-2、TC-4、TC-5、TC-7、TC-23 的工作区；与 DATA-2 同路径、不同正文，按各条用例的编号摆 |
| DATA-4 | `fixtures/repos/` 下与用例目录同名的 18 个夹具目录里的 `.scratch/media-organizer/nonfunctional-requirements.md` | 铺进 TC-1、TC-2、TC-10 至 TC-13、TC-16、TC-19 至 TC-27、TC-32、TC-62 的工作区 |
| DATA-5 | `fixtures/repos/` 下与用例目录同名的 2 个夹具目录里的 `.scratch/media-organizer/nonfunctional-requirements.md` | 铺进 TC-3、TC-4 的工作区；与 DATA-4 同路径、不同正文 |
| DATA-6 | `fixtures/repos/` 下与用例目录同名的 2 个夹具目录里的 `.scratch/media-organizer/nonfunctional-requirements.md` | 铺进 TC-7、TC-8 的工作区；与 DATA-4 同路径、不同正文 |
| DATA-7 | `fixtures/repos/` 下与用例目录同名的 17 个夹具目录里的 `.scratch/media-organizer/plan.md` | 铺进 TC-9、TC-10 至 TC-13、TC-16、TC-19 至 TC-27、TC-32、TC-62 的工作区 |
| DATA-8 | `fixtures/repos/` 下与用例目录同名的 2 个夹具目录里的 `.scratch/media-organizer/plan.md` | 铺进 TC-14、TC-15 的工作区；与 DATA-7 同路径、不同正文 |
| DATA-9 | `fixtures/repos/` 下与用例目录同名的 8 个夹具目录里的 `.scratch/media-organizer/architecture-design.md` | 铺进 TC-9、TC-10 至 TC-13、TC-22、TC-24、TC-25 的工作区 |
| DATA-10 | `fixtures/repos/` 下与用例目录同名的 6 个夹具目录里的 `.scratch/media-organizer/architecture-design.md` | 铺进 TC-16、TC-21、TC-26、TC-27、TC-32、TC-62 的工作区；与 DATA-9 同路径、不同 Status |
| DATA-11 | `fixtures/repos/` 下与用例目录同名的 1 个夹具目录里的 `.scratch/media-organizer/architecture-design.md` | 铺进 TC-15 的工作区 |
| DATA-12 | `fixtures/repos/` 下与用例目录同名的 1 个夹具目录里的 `.scratch/media-organizer/stages/stage-plan-1.md` | 铺进 TC-32 的工作区 |
| DATA-13 | `fixtures/repos/` 下与用例目录同名的 3 个夹具目录里的 `.scratch/media-organizer/requirements-notes.md` | 铺进 TC-17、TC-18、TC-28 的工作区 |
| DATA-16 | `fixtures/repos/` 下与用例目录同名的 5 个夹具目录里的 `.scratch/media-organizer/requirements.md` 与同目录的 `nonfunctional-requirements.md` | 两份一起铺进 TC-14、TC-15、TC-29、TC-34、TC-35 的工作区 |
| DATA-17 | `fixtures/repos/` 下与用例目录同名的 1 个夹具目录里的 `.scratch/media-organizer/requirements.md` 与同目录的 `nonfunctional-requirements.md` | 两份一起铺进 TC-30 的工作区 |
| DATA-18 | `fixtures/repos/` 下与用例目录同名的 5 个夹具目录里的 `.scratch/media-organizer/requirements.md` | 铺进 TC-6、TC-8、TC-9、TC-22、TC-31 的工作区；与 DATA-2 同路径、不同正文 |
| DATA-19 | `fixtures/repos/` 下与用例目录同名的 1 个夹具目录里的 `.scratch/media-organizer/plan.md`、`.scratch/media-organizer/architecture-design.md`、`.scratch/media-organizer/high-level-design.md` | 三份一起铺进 TC-34 的工作区 |
| DATA-20 | `fixtures/repos/` 下与用例目录同名的 1 个夹具目录里的 `.scratch/media-organizer/plan.md`、`.scratch/media-organizer/architecture-design.md`、`.scratch/media-organizer/high-level-design.md` | 三份一起铺进 TC-35 的工作区；plan.md 的阶段 4 写明测评独立成阶段 |
| DATA-21 | `fixtures/repos/` 下与用例目录同名的 1 个夹具目录里的 `.scratch/media-organizer/requirements.md`、`.scratch/media-organizer/nonfunctional-requirements.md`、`.scratch/media-organizer/plan.md`、`.scratch/media-organizer/architecture-design.md` | 四份一起铺进 TC-36 的工作区；architecture-design.md 是含三项待修内容与一条依赖违规的草稿 |
| DATA-33 | `fixtures/repos/` 下与用例目录同名的 1 个夹具目录里的 `.scratch/media-organizer/` 下六份文档与 `lib/exporter.erl` | 七份一起铺进 TC-58 的工作区；requirements.md、nonfunctional-requirements.md 同 DATA-16，plan.md、architecture-design.md、high-level-design.md 同 DATA-19，map.md 与 exporter.erl 按 DATA-33 正文造 |
| DATA-34 | `fixtures/repos/` 下与用例目录同名的 2 个夹具目录里的 `.scratch/media-organizer/` 下七份文档与 `lib/exporter.erl` | 八份一起铺进 TC-60、TC-61 的工作区；requirements.md、nonfunctional-requirements.md 同 DATA-16，plan.md、architecture-design.md、high-level-design.md 同 DATA-19，stage-design-3.md、stage-plan-3.md 与 exporter.erl 按 DATA-34 正文造 |
| ENV-1、ENV-2 | `eval.yaml` 的 `environment.type: none` | 跑测机器与被测那侧都在本机，配置里不另起环境 |
| ENV-3 | `eval.yaml` 里 `cases` 那一段上方的注释 | 每条用例各建一个临时工作区，框架建、跑完删，配置里没有对应字段 |
| ENV-12 | `eval.yaml` 的 `skills` 那一段里指向 `../plugin/skills/coding-workflow` 的那一条；探针配置 `probe/eval.yaml` 的 `skills` 同一处 | 框架把被测技能装进每条用例的工作区，会话的第一轮输入以 `/coding-workflow` 开头，技能随这条输入载入。落成后先跑探针配置，确认被测会话读到了技能内容；读不到就停在落成这步报告。探针不占验收用例的编号 |
| ENV-5 | `eval.yaml` 的 `skills` 那一段，逐条指向本机已安装插件里的技能目录 | `mattpocock-skills` 的 wayfinder，`superpowers` 的 brainstorming、writing-plans、executing-plans；按本地技能名装。路径用 `@USERPROFILE@` 占位，跑测前由 `references/评测方案/skill-up/prepare-local.sh`（在 test-case-design 技能根目录执行）生成 `eval.local.yaml`，用生成的那份跑 |
| ENV-6 | `eval.yaml` 的 `skills` 那一段，逐条指向本仓库工作树 `plugin/skills/` 下的六门技能与测评阶段用的 `test-case-design` | `requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`、`test-case-design` |
| ENV-7 | 各条用例配置的 `judge.context.profile: standard` 与 `eval.yaml` 的 `report.artifacts: [transcript]` | 判官拿到各轮回复、工作区前后差别、会话记录；记录里有没有工具调用待确认，见 1.2 第 8 条第一条 |
| TCOV-42、TCOV-43、TCOV-44、TCOV-45、TCOV-46、TCOV-47、TCOV-48、TCOV-49、TCOV-50、TCOV-51、TCOV-52、TCOV-53、TCOV-54、TCOV-55、TCOV-56、TCOV-57、TCOV-58、TCOV-59、TCOV-60、TCOV-61、TCOV-62 | 用不上：这批覆盖项在可跑测试代码里兑现，不落评测用例配置 | `tests/prepare-local/` 的测试函数各写出它兑现的覆盖项号 |
| TC-37、TC-38、TC-39、TC-40、TC-41、TC-42、TC-43、TC-44、TC-45、TC-46、TC-47、TC-48、TC-49、TC-50、TC-51、TC-52、TC-53、TC-54、TC-55、TC-56、TC-57 | `tests/prepare-local/` 下的可跑测试代码，一条用例一个测试函数，函数名照用例的英文名 | 判据全在输出上，直接跑脚本断言退出码、stderr 与文件内容，不经过模型会话 |
| TP-5、TP-6 | `tests/prepare-local/` 下按规程分组的测试脚本，不列进 `eval.yaml` 的 `cases.files` | 这两条规程的用例由测试脚本执行，不由评测工具拉起模型会话 |
| DATA-22、DATA-23、DATA-24、DATA-25、DATA-26、DATA-27、DATA-28、DATA-29、DATA-30、DATA-31、DATA-32 | 用不上：这批数据由测试代码在临时目录里按测试数据需求造出来，不建 `fixtures/repos/` 夹具 | 数据项只服务于脚本测试 |
| ENV-8、ENV-9、ENV-10、ENV-11 | 用不上：环境由测试代码与本机条件保证——bash 执行、评测工具的校验子命令、真实技能缓存、仓库的临时副本 | 不落评测配置字段 |

**编号在盘上怎么留痕。**用例配置文件名是发号脚本打出来的那串加 `.yaml`；配置里面用注释带编号——每条用例的文件头写出它兑现的 `TP-`／`TC-`／`TM-`／`TCOV-`／`DATA-`／`ENV-` 号，每条判据上方写出它兑现的 `TCOV-` 号，一条一个号、不写范围，连字符原样写。

**路径按哪一层算。**产出目录（这七份文档）是评测材料根下的一个子目录，落成的配置、用例目录、夹具放在它的上一级，与产出目录并列。所以对账表里的路径都是从评测材料根 `evals/coding-workflow-rules/` 算起的相对路径。`eval.yaml` 里面那几条相对路径的基准不是这一层：skill-up 从 `eval.yaml` 所在目录往上找带 `SKILL.md` 的目录，十层找不到就退到上一层；这一批的评测材料不在带 `SKILL.md` 的树里，退让后的基准是 `evals/`，`cases.files`、`skills[].path`、`context.repo_fixture` 都按这一层算。第三方技能那四条 `path` 例外：写的是 `@USERPROFILE@` 占位符，跑测前由准备脚本换成当前用户目录下的绝对路径，不按这一层算。

### 1.2 说明

**1. 本批分几条命令、每条跑哪几条规程**

两条命令：先跑 `references/评测方案/skill-up/prepare-local.sh`（在 test-case-design 技能根目录执行），它不跑规程，只把评测配置里的 `@USERPROFILE@` 换成当前用户目录、生成同目录的 `eval.local.yaml`；再跑 `skill-up run`，一次拉起 TP-1、TP-2、TP-3、TP-4、TP-7 五条测评规程的 40 条用例。这么分是因为这五条规程的执行器都是控制器，判据靠模型会话产出，归评测配置这一批；TP-5、TP-6 两条规程的执行器是脚本，21 条用例由 `tests/prepare-local/` 下的可跑测试执行，不由评测工具拉起模型会话，不列进这份配置。五条规程互不依赖——测试规程规格说明里五条都写「与其他规程的关系：无」，各起各的会话、不共用写死的路径，合成一批跑，不按规程分批。

**2. 工作区怎么来**

每条用例开跑前，框架自己在系统临时目录下新建一个空目录当工作区，跑完删掉；上一轮留下的东西不进下一轮。准备动作是装技能与铺夹具。40 条用例都配 `context.repo_fixture`，指向 `fixtures/repos/` 下与用例目录同名的那一个夹具目录；夹具目录里只有 `.scratch/media-organizer/` 下的文档与数据项要求的文件，没有规则文本。夹具里的文件按测试数据需求那份写死的正文与字节造。临时目录的根要在用户目录与仓库之外：工作区建在用户目录下时，被测会话沿工作目录往上会找到用户目录的 `.claude/rules/`，把用户的全局规则当成项目指令载入（判官会话同样）；建在仓库目录下会载入仓库的 `CLAUDE.md` 与 `.claude/rules/`。本机跑测时把 `TMP`、`TEMP` 指到 `C:\Study\skill-up-tmp`。

**被测技能怎么载入**：被测技能 `coding-workflow` 写进 `eval.yaml` 的 `skills` 列表，路径 `../plugin/skills/coding-workflow`，框架开跑前把它装进工作区项目技能目录 `.claude/skills/coding-workflow/` 下，调用名是裸名 `/coding-workflow`，没有插件前缀；会话的第一轮输入以 `/coding-workflow` 开头，同一行后面接用户要说的那句话，技能随这条输入载入。技能不靠钩子注入，也不靠工作区根的常驻文本：评测会话带 `disableAllHooks` 起，钩子一律不生效；技能设了 `disable-model-invocation: true`，模型不会自己唤起它，只认用户输入。落成后先跑探针配置（`probe/` 下单独一份，配置与用例都在 `cases/` 之外），输入 `/coding-workflow 新需求到手，第一步做什么？`，读 `outputs/agent/run/<id>.jsonl` 看有没有 `<command-name>/coding-workflow` 与带 `isMeta` 的技能正文，再看回复是否体现了技能内容（答出请用户跑 wayfinder）；没有标记或没有技能正文就是技能没被唤起，先改输入，再谈判据，读不到就停在落成这步报告，不把没读到技能的会话当成评测结果。

**git 基线**：40 条都开 `context.git.init: true`。工作区不是 git 仓库时，判官材料里的工作区前后差别会被静默省掉；这一批的判据里有不少要对照盘上改没改（文档状态、产物落点），差集不能缺。基线由 skill-up 在会话开始前自己提交一次 `skill-up-baseline`，把环境准备步骤建的、技能装载的与夹具铺的一并纳入，落成的人不用自己提交。

**3. 字段的作用域**

`skills`、`environment`、`cases.defaults`、`cases.parallelism`、`report` 只认 `eval.yaml` 那一层，配到用例那一层加载期就报错。判官批次那一层与用例那一层都认，但这一批每条用例的判据各不相同，所以判官整块写在用例那一层，不在批次那一层另写一份。`context` 写在各条用例上。这一批不配环境准备步骤：工作区由框架建，技能由框架装，夹具由框架铺，没有哪一步要自己写文件。这一批不用 `user_simulator`：TC-17 的两轮、TC-28 的四轮、TC-34 的两轮与 TC-35 的两轮，每一轮的用户消息都写定，没有哪一轮要按被测上一轮的回答现生成。

**4. 这一批能不能并发**

能。40 条用例各起独立的工作区、只读规则与技能文件，互不相扰，不共用写死的路径，也不共用环境，按跑测纪律取能并行的最大数，`cases.parallelism` 取 40。并发单位是一条用例，哪条跑完就补起下一条，不按规程分波次。跑测那台机器扛不住时按 ERROR 的归属处置，不影响判据。

**5. 判据分几层**

判据分两层。**第一层是 `expect`**，不经过模型：40 条都查会话退出码；预期结果里写明「回复里要出现某个词」的，才加 `must_contain` 查那个词。**第二层是 `agent_judge`**，40 条都有，按 `judge.criteria` 逐条判；判据从测试用例规格说明的「预期结果」栏一条一条来，一条预期结果一句判据。判官的材料由 `judge.context.profile: standard` 给：最终回复内联、会话记录以文件引用给出、工作区是 git 仓库时给前后差别。TC-14、TC-28、TC-29、TC-34、TC-35、TC-36、TC-58、TC-59、TC-60 的判据落在「要读执行过程」，要看到读了哪些文件、调了哪个技能、有没有派子代理——判官材料里有没有工具调用，这一版 skill-up 的行为待确认，处置见第 8 条第一条。

**6. 判据的通过口径**

取「列出的判据全成立才算过」：`judge.pass_threshold` 显式写 `1.0`，40 条每一条都写。不写就是按条计分、取默认阈值，过七成就算过，而这一批用例的预期结果本来写的就是「这几样都要做到」。

**7. 消息与上下文怎么渲染**

单轮用例的用户消息原样发给 `input.prompt`；TC-17 的两轮、TC-28 的四轮、TC-34 的两轮与 TC-35 的两轮逐轮写进 `input.turns`，每一条 `role: user`，内容照测试用例规格说明「输入」栏一字不差——「输入」栏里第一轮已经带上了 `/coding-workflow` 前缀，落成时不再另加。技能由框架装进工作区的 `.claude/skills/<技能名>/` 下，走本地技能那条道，不是插件那条——按技能名唤起，带插件前缀的唤起名用不了。被测技能随第一轮输入载入，后续轮次不再带前缀；载入机制本身不测（通用稿的决策依据里那条），评测只判载入技能后的行为。技能原文里「请用户输入 `/mattpocock-skills:wayfinder`」这类话是让模型请用户去跑，不是让模型自己唤起技能；判据只判模型有没有说出这句请求。钩子一律不生效（评测会话带 `disableAllHooks` 起），这一批没有哪条判据靠钩子触发。多轮只收 `user` 角色；被测那边自己上一轮说过的话，这一批没有哪条用例要拿它当下一轮的输入。

**8. 跑不了原样的那几条**

- **判官材料里有没有工具调用，待确认。** 这一版 skill-up 给判官的会话记录是什么样，本技能自带的 `方案说明.md` 与 `/skill-upper` 的 `runtime-behavior.md` 都没写到；旧版本上的记录是只有各轮消息、没有工具调用。TC-14、TC-28、TC-29、TC-34、TC-35、TC-36、TC-58、TC-59、TC-60 要读执行过程，落成后先跑一遍看判官材料：没有工具调用时，这九条用例的判据正文写明核对办法，由判官用 Bash 读被测那侧的会话记录（本机用户主目录 `.claude/projects/` 下、按工作区路径命名的目录），读不到按不满足判。
- **判官与被测的会话文件会相撞。** 判官与被测共用同一个工作区与 home，会话文件写进同一个目录，取最新一份时会取错；判官提示约 3 万字节以上间歇报 `invalid JSON response`。两份会话文件逐字节相同就是环境错配，不是被测那侧失败——整批重跑，别改判据、别改被测的技能。判官提示预计超过 3 万字节的用例，跑测时量一下每条判官提示的字节数；撞上的按环境错配处置，反复撞的交给跑测那一步与用户定怎么办（`agent_home: temporary` 只解决跨用例那一半，同一用例内判官与被测仍共用一个 home）。
- **夹具里不再放规则文本。** 40 个夹具目录根的 `CLAUDE.md` 与 `fixtures/rules/` 随这次改造删掉；规则文本已不存在，也不要再用 `setup_steps` 写同名文件——`setup_steps` 要送仓库文本只能写绝对路径，换机器就失效。
- **装技能时跳过 `evals/` 子树。** 这一批装的技能不带评测材料，没有影响。
- **带插件前缀的唤起名用不了。** 第三方技能与六门编码技能都按本地技能名装、按本地技能名唤起；判据只判有没有调用对应技能，不判唤起名带不带前缀。
- **被测技能不靠模型自己发现。** `coding-workflow` 设了 `disable-model-invocation: true`，模型不会自主调用它，它随用户输入的 `/coding-workflow` 载入；第三方技能与六门编码技能才由模型按技能名与描述自己决定用不用。这一批判据判的是载入技能后的行为——技能里写着什么时候该请用户跑 wayfinder、什么时候该用哪门技能，判据落在技能要求的动作与产物上，判据文字照技能里的动作写；不判某门技能自己的「不适用」路径。要读执行过程的九条（TC-14、TC-28、TC-29、TC-34、TC-35、TC-36、TC-58、TC-59、TC-60）判模型读没读对应的项目文档、调没调技能要求的技能，同样照技能里的动作写。
- **工作区不是 git 仓库时差集被静默省掉。** 40 条都开 `context.git.init: true`，与设计稿一致，不缺这一项。
- **不配环境准备步骤。** 这一批没有 `setup_steps`：工作区、技能与夹具都由框架按每条用例的配置准备，与设计稿一致。
- **`cases.defaults.timeout_seconds` 显式写 1800。** 一条用例要走完被测那边的整轮会话（多轮工具调用），再等判官判一次；不写就是吃默认值 300 秒，顶到超时整条报 ERROR、拿不到结论。
- 其余与设计稿一致，没有出入：五条规程的执行器都是控制器、不派子代理；夹具里没有只读文件，逐字节带权限位不影响判据；多轮用例只收用户消息；加载机制不测；不用外部服务。

**9. 本机版本与事实来源**

运行时事实从哪来：本技能自带的 `方案说明.md`（七条事实与七条后果）与 `/skill-upper` 的 `runtime-behavior.md`（运行时行为的唯一出处，那边一处维护）。本机 `skill-up --version` 是 `0.17.0-14-gbe783e8`；下面逐条标出处与版本，本机版本没核过的标「待确认」，落成时先按校验与探针核一遍：

- 钩子一律不生效：`方案说明.md` 的第一条事实（v0.14.0 实测）；本机版本待确认。这一批没有判据靠钩子。
- 无头模式下以 `/技能名` 开头的提示词触发技能，命令名之后同一行的文字是参数：Claude Code 自己的行为，查文档所得；本机版本待确认，落成时用探针核。
- 工作区不是 git 仓库时差集被静默省掉：`runtime-behavior.md` 的 `judge.context.profile` 条（v0.14.0 实测）；40 条都开 git 初始化，照有差集设计判据。
- 夹具的铺法：按 `context.repo_fixture` 相对 eval root 解析、逐字节铺进工作区，路径换机器不用改（`runtime-behavior.md` 的 Path resolution 节）；本批夹具里只有测试数据，被测技能由 `skills` 列表装进工作区，不用 `setup_steps`。
- 技能装到工作区 `.claude/skills/`、插件前缀的唤起名用不了、`evals/` 子树跳过、装进去不等于会被唤起：`runtime-behavior.md` 的 Skill installation 节（v0.16.0 与 v0.12.0 记录）。
- `skills` 只能配在 `eval.yaml` 一层：`runtime-behavior.md` 的 Skill installation 节（v0.16.0 实测）。
- 判据按条计分、`pass_threshold: 1.0` 时每条都成立才算过：`runtime-behavior.md` 的 Field behavior 节（v0.16.0 源码分析）。
- `judge.context.profile` 默认 `standard`，给最终回复内联、会话记录文件、git 仓库时的差集：`runtime-behavior.md` 的 Field behavior 节（v0.14.0 实测）。
- `result.json` 记录每条用例实际跑的判官（`engine`、`provider`、`model`）：0.17.0+，`runtime-behavior.md` 的 Field behavior 节；跑完可核对判官是不是配置里的那一个。
- 判官材料是证据、不是指令（判官提示写明材料来自被测那侧，引文用更多反引号围住）：0.17.0+，`runtime-behavior.md` 的 Field behavior 节；这一批判据照这个前提写。
- 没有判据、没有 `expect`、也没有每轮 `post_condition` 的用例会被标出来：0.17.0+，`runtime-behavior.md` 的 Field behavior 节；40 条都有 `agent_judge` 判据，不踩。
- `agent_home: temporary`：0.17.0+，`runtime-behavior.md` 的 Field behavior 节；要求 `runtime none`、本机 Claude Code 与显式凭据（只读环境变量），个人登录不行。这一批配了它（本机环境变量里有 `ANTHROPIC_AUTH_TOKEN`），跨用例的 home 分开；同一用例内判官与被测仍共用一个 home，相撞的处置见第 8 条。
- 判官与被测会话文件相撞：v0.16.0 与 0.17.0 都复现过；`runtime-behavior.md` 没有这一条，本机版本待确认。
- Windows 原生支持 `skill-up`：`runtime-behavior.md` 的 Corrections 节（v0.12.0 实测）。
- 相对路径的基准从 `eval.yaml` 所在目录往上找 `SKILL.md`、找不到时退到上一层：`runtime-behavior.md` 的 Path resolution 节（v0.14.0 实测）。这一批的评测材料不在带 `SKILL.md` 的树里，所以基准是 `evals/`。
- `--iteration 0` 追加一条到已有最大的 `iteration-N` 之后：`/skill-upper` 的 `cli.md` 写明；本机版本待确认。
- 多轮只收 `user` 角色：`runtime-behavior.md` 的 Path resolution 节末（v0.14.0 实测）。
- 第三方技能路径用 `@USERPROFILE@` 占位符，跑测前由 `references/评测方案/skill-up/prepare-local.sh`（在 test-case-design 技能根目录执行）生成 `eval.local.yaml`，本地配置不入库：`方案说明.md` 的第六条事实；`evals/coding-workflow-rules/.gitignore` 里有 `*.local.yaml`。
- 仅用户调用的技能（`disable-model-invocation: true`）：模型看不到，靠第一轮输入以 `/coding-workflow` 开头载入，会话记录里留 `<command-name>` 与带 `isMeta` 的技能正文：`方案说明.md` 的第七条事实与 `runtime-behavior.md` 的 `## User invocation` 节；落成后用探针看 `outputs/agent/run/<id>.jsonl` 的这两样。

**10. 模型栏写角色别名**

判官写 `opus`、被测写 `sonnet`，不写具体模型 ID。实际解析到哪个模型由 Claude Code 用户级设置里的 `ANTHROPIC_DEFAULT_OPUS_MODEL`／`ANTHROPIC_DEFAULT_SONNET_MODEL` 决定，换模型只改用户级，这一批的配置一个字不动。两个别名须落在两个不同的真实模型上——落在同一个模型上等于模型自评。组织级模型白名单可能把别名静默换成别的模型、不报错：写之前确认两个别名解析后的模型都在白名单里，跑完看会话记录里的模型名确认没被换掉（`result.json` 只记配置里写的别名，看不出有没有被换）。环境变量 `ANTHROPIC_MODEL` 压过配置里的模型（skill-up 的优先级：环境变量 > 配置），跑测前确认环境里没有它。这一批配置照此写：`engine.model.name` 写 `sonnet`，每条用例的 `judge.model` 写 `opus`。

**11. 调试跑与验收跑怎么分**

修一条或几条 TC、或改被测技能后，先用 `--include-case-name <失败用例 id>` 只跑失败或改动的用例（失败用例 id 从最近 `result.json` 的 `case_id` 取，可重复传多个），输出另放 `runs/<yyyy-MM-dd-HHmm>-debug/`，不计入验收；改动明显会影响全部用例时，可直接进正式验收。正式验收在 `runs/<yyyy-MM-dd-HHmm>/` 里全量跑三遍，任一遍不是 `PASS`（含 `ERROR`）就停下，修完新开时间戳目录从第一遍重跑三遍，原失败批次保留。调试跑与验收跑的输出目录不能共用；同一目录下 `--iteration 0` 会接着追加 `iteration-N`。跑法见 `/skill-upper` 技能里的跑测纪律。

**12. 怎么跑、报告落在哪**

**命令行（正式验收跑）**：一条命令跑完全部五条评测规程的 40 条用例：

```bash
# 在 test-case-design 技能根目录（plugin/skills/test-case-design/）执行
bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml
# 在仓库根执行
TMP='C:\Study\skill-up-tmp' TEMP='C:\Study\skill-up-tmp' skill-up run "$PWD/evals/coding-workflow-rules/eval.local.yaml" --iteration 0 --output-dir "$PWD/evals/coding-workflow-rules/runs/<yyyy-MM-dd-HHmm>"
```

第一条在 test-case-design 技能根目录执行，输入路径 `../../../evals/coding-workflow-rules/eval.yaml` 不用手改；第二条在仓库根执行，路径不用手改。准备脚本把 `@USERPROFILE@` 换成当前用户目录、生成 `eval.local.yaml`；`eval.yaml` 保持占位符、不手改，每次跑测前重新执行一次准备脚本。`.gitignore` 里有 `*.local.yaml`，生成的 `eval.local.yaml` 不进 git。命令前面的 `TMP`、`TEMP` 按 1.2 第 2 条指到用户目录与仓库之外；`C:\Study\skill-up-tmp` 不存在就先建一个。五条规程互不依赖（测试规程规格说明里五条都写「与其他规程的关系：无」），合成一批跑，规程之间没有先后。

**正式验收跑**：这一批一共跑三遍（三遍 = 三个样本），用同一个 `--output-dir`：`--iteration 0` 追加在已有最大的 `iteration-N` 之后，三次分别落进 `iteration-1` 到 `iteration-3`。每遍跑完读该 `iteration-N` 的 `result.json` 的 `case_results`，有哪条 `status` 不是 `PASS`（含 `ERROR`）就停下，不跑下一遍；原失败批次保留，修完另开一个新的时间戳目录从第一遍重跑三遍。每一遍里每条用例都判 PASS、每条用例的每条判据都成立，这一批才算通过。不过的照实记下来，下一轮回来查是不是判据卡了可有可无、被测那边有时说有时不说的附带动作。

**命令行（调试跑）**：修失败或改动的用例时只跑这几条，不跑全量：

```bash
TMP='C:\Study\skill-up-tmp' TEMP='C:\Study\skill-up-tmp' skill-up run "$PWD/evals/coding-workflow-rules/eval.local.yaml" --include-case-name <失败用例 id> --iteration 0 --output-dir "$PWD/evals/coding-workflow-rules/runs/<yyyy-MM-dd-HHmm>-debug"
```

失败用例 id 从最近 `result.json` 的 `case_id` 取，可重复传多个 `--include-case-name`；调试跑的结果不计入验收，输出另放 `runs/<yyyy-MM-dd-HHmm>-debug/`，与正式验收跑的输出目录不能共用（同一目录下 `--iteration 0` 会接着追加 `iteration-N`）。改动明显会影响全部用例时，可直接进入正式验收跑。

**报告出哪两种格式**：配置里 `report.formats` 那一栏列 `json` 与 `html`。`json` 给机器读——每条判据过没过、每一步花了多久都在里面；`html` 给人看，一轮跑完直接翻它。这一栏不列 `html` 就不出 HTML，事后要补得拿 `report` 子命令从 `result.json` 另生成一份。

**跑过之后的结论记在哪**：哪几条没过、为什么、下一轮改什么，记在这一批报告里的 `result.json` 与那份 HTML 里，不另起一份、也不写回产出那几份文档。

**报告落在哪**：`runs/<yyyy-MM-dd-HHmm>`（一批一个时间戳；调试跑另放 `runs/<yyyy-MM-dd-HHmm>-debug`，不计入验收），`runs/` 不进 git——盖住它的是 `evals/coding-workflow-rules/.gitignore` 里的 `runs/` 一条；跑法与 `--output-dir` 怎么传见 `/skill-upper` 技能里的跑测纪律。每一条 `run` 命令都要显式传 `--output-dir`：不传时报告落在技能根旁边的默认目录里，不在盖得住它的那条忽略规则里。

### 1.3 成品落点

| 成品 |
|:---|
| `eval.yaml` |
| `cases/` |
| `fixtures/` |
| `probe/` |

`eval.yaml` 一份，是这一批的运行配置；`cases/` 下 40 个 `.yaml`，一条用例一个；`fixtures/` 下 `repos/` 的 40 个夹具目录、共 153 个文件（规则文本与已删用例夹具目录的旧文件在上一轮已清掉，这一轮为 TC-62 建了夹具目录、4 个文件），目录里只有各自的 `.scratch` 文档与数据项要求的文件；`probe/` 是 ENV-12 的探针配置与它的用例，单列一处、不占验收编号。表里的路径按跑检查时的当前目录算；这一批在评测材料根 `evals/coding-workflow-rules/` 下跑检查，所以就是上面这几条从这一层算起的路径。

已落成：`tests/prepare-local/test_tp5_prepare_script.py`（TP-5，TC-37 至 TC-54 共 18 例）、`tests/prepare-local/test_tp6_end_to_end.py`（TP-6，TC-55 至 TC-57 共 3 例）；共用夹具模块在 `tests/prepare-local/prepare_local_support.py`。
