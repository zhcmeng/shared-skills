# test-case-design 维护者文档

这份文档在 `plugin/` 外，不随插件发出。安装后的技能目录是只读的：使用者只能改自己的产出，改不了技能文件。维护者改的是 `plugin/skills/test-case-design/` 与 `checks/` 下的文件；改完跑 `bash checks/verify.sh test-case-design`。

## 一、谁能维护

- **维护者**：本工程（`C:\Study\shared-skills`）下的作者。技能文件、参考文档、检查脚本都归他改。
- **使用者**：装了这个插件的人。技能装在 `~/.claude/skills/` 或插件缓存里，那一份是只读的；他能改的只有自己的产出目录（六份通用稿与按需的第七份）。
- 使用者撞见文档里说得不对的地方，不能自己回写；只能把偏离写进第七份的「说明」，或告诉维护者。

## 二、文件地图

下表路径相对 `plugin/skills/test-case-design/`。

| 想改什么 | 动哪个文件 |
|:---|:---|
| 流程本身、开工要哪几样、用词纪律、什么时候读哪份参考、产出边界（设计只出文档，落成只摆配置） | `SKILL.md` |
| 四步各自的任务条目与要记录的可追溯性、完整示例 | `references/流程.md` |
| 产出的栏名、编号方案、模型本体怎么写（判定表要逐条列出规则）、对应表格式、第七份方案节里的成品落点那一块、评测用例的目录名怎么编、编号与英文名怎么落到成品里、决策依据怎么记、实施方案规格说明那一份的结构约定与对账表 | `references/文档模板.md` |
| 产出的填写示例 | `references/文档示例.md` |
| 覆盖率怎么算（含各档 T 怎么算出来）、各技术的要求、算完够不够怎么判、算完的数落在哪 | `references/覆盖率与完成准则.md` |
| 选型与组合（含七门各拿什么当模型、建它时依据里要有什么）、做到什么程度、七门之外的换用告知 | `references/技术选型与组合.md` |
| 某一门技术的内容 | `references/技术/<那门>.md` |
| 产出自检查哪些机械项 | `scripts/check_docs.py`。决策依据那份「只增不改」与两块的分法就是靠它查的：编号断了报错，你定的那几条没单独在前一块也报错。用例那一栏「判据落在哪一层」也查：取值不是那两类里的、留空的，都报错；「执行器」写着「脚本」的规程排到了「要读执行过程」的用例，也报错——脚本读不回「它跑起来一路做了什么」，那样的判据它判不了。用例表的「目标」「输入」「预期结果」三栏逐行查空——空着一格是静默的，读的人当它「没写」，落成的人当它「随便」。产出目录里有第七份时另起一组查它：结构、两块齐不齐与次序、六类编号两个方向对不对得上——「六类是哪六类」写在脚本的 `IMPL_CLASSES` 里 |
| 产出与成品怎么对上号（成品里编号怎么写、六类要不要都在成品里出现） | `references/文档模板.md` 第二节的「落成约定」＋ `scripts/check_landing.py`。它认「哪些号已经定义过」用的是 `check_docs.py` 的判定，第七份方案节里那张成品落点表的表头也从那边取，两边别分叉 |
| 写条目前的取号 | `scripts/issue_ids.py`。它认「哪些号已经用过」用的是 `check_docs.py` 里的判定，两边别分叉；`--case-dirs` 另照「有序执行测试用例」栏打出整条目录名，它数的位次与自检认的是同一份判定 |
| 第七份（实施方案规格说明）什么时候出、走哪条路 | `references/实施方案与落成.md` 第一节 |
| 落成那一步怎么走（读哪四样、摆什么、补哪张表、跑哪个校验、偏离写回哪儿） | `references/实施方案与落成.md` 第二、三、四节 |
| 撞见报错先怎么修、修不好怎么交代 | `references/异常处理.md` |
| 六份里不许出现哪些词 | `SKILL.md` 的两张表（「必须照写的几个词」的右列、「六份里不许出现的东西」的左列）＋ `scripts/check_docs.py` 按它们查。档位（哪几个词不查决策依据）写在脚本里，词本身只在 SKILL.md 一处，脚本现解析——那张表写法变到解析不出来时脚本直接报错退出，不会静默放过 |
| 某个测评方案实际跑起来是什么样、做不到什么、哪里要挑 | `references/评测方案/<方案名>/usage-notes.md`——本技能自己写的实际使用说明；对着的版本看它顶部 |
| 某个测评方案的配置字段、命令参数 | **不在本技能里**，在 `/skill-upper` 技能下（`~/.claude/skills/skill-upper/` 的 `SKILL.md` 与它 `references/` 那几份）。写第七份之前先确认它装着——这条写在 `references/实施方案与落成.md` 第一节里 |

另有几条写文件时的经验：

- **复述别处事实的地方要跟着改**：README 里复述别处事实的地方（开工要哪几样、六份产出的名字与内容、文件结构、来源与效力这些），那边改了这边要跟着改。拿不准就把你改掉的说法在 README 里搜一遍。
- **改文件名要改两种写法**：文件之间互相引用，多数用 Markdown 相对链接，`SKILL.md` 与 `references/文档模板.md` 里是反引号包着的路径（那是给 Claude 照着读的指令，不是给人点的链接）。改文件名时两种都要一起改——稳妥的办法是拿文件名全文搜一遍，只搜 `](` 会漏掉反引号那一类。
- **主流程表「读哪份文件」一栏要列全**（2026-10-02 实测）：Claude 把这一栏当穷举清单执行，不跟随文内交叉引用——`references/文档模板.md` 第三节正文写着「对应表格式见第八节」，只读材料的样本都没去读，而第 2 步要写的正是那张表，一直要到第 7 步跑 `check_docs.py` 才报错。列清单的依据是各步「写进产出」一栏：这一步要写哪一份文档，那一份的栏目与格式来源就要在清单里。反过来，每步都要用的节不逐步骤列（第九节决策依据就是每步都用），靠主流程表下方那段说明——真正写入产出时读得到，同一次实测里验过。

## 三、skill-up 两份文档

`references/评测方案/skill-up/` 下的 `usage-notes.md` 与 `README.md` 都是本技能自己写的，不是上游原文。来源有三类：`~/.claude/skills/skill-upper/references/*.md`（写文件名与小节名）、CLI 实跑（写日期与版本）、当前支持版本的源码分析（正文写文件名，行号记在 3.3 的核验索引里）。

### 3.1 落成时撞见的新折扣往哪儿写

落成那一步撞见的、`usage-notes.md` 里没写的折扣（哪一样铺不进去、哪一处路径算歪了、哪一条其实落不成原样），照下面写回来：

- **写进 `usage-notes.md` 对应那一节**，不另起一节：工作区与夹具的事写第二节，命令与字段的事写第五节，Windows 的事写第四节。
- **句末标实测日期与版本**，体例：`（YYYY-MM-DD 实测，skill-up vX.Y.Z）`。
- **源码分析出来的条目标版本与文件名**，体例：`（v0.16.0 源码 `internal/judge/agent_judge_file.go`，未实跑）`。行号不写正文，记在 3.3 的核验索引里。
- **在本文 3.3 的核验索引里补一笔**——哪一条、什么时候、在哪个版本上核的。
- **只有实测过的才写成事实**。没实测的标「待确认」——这一份旧了不会报错，只会说错话。

写回之后，第七份「说明」那一块里引到这一份的话跟着核一遍：那里写着「与设计稿一致，没有出入」的条目，可能已经不是了。

### 3.2 换版本之后怎么重核

1. 跑 `skill-up --version`，确认装的是哪个发布版；发布那个号和 `main` 的头会各走各的，别当成对得上。
2. 按 3.3 的核验索引逐条重核。来源用 `/skill-upper` 的 `references/`、CLI 实跑与当前支持版本的源码；不读非支持版本（比如未发布的 `main`）的源码，不翻公网文档站与 GitHub 的 CHANGELOG、release。
3. 对不上的照实改 `usage-notes.md`，并改它顶部的版本行与同目录 `README.md` 里的锁定版本（两处一起改）。
4. 跑 `bash checks/verify.sh test-case-design`。

### 3.3 核验索引

| 条目 | 核验方式 | 上次核验 |
|:---|:---|:---|
| 路径退让与 `falling back` 警告 | 拿一份上方 10 层内没有 `SKILL.md` 的配置跑 `skill-up validate`，看警告 | 2026-11-04（v0.14.0） |
| 多轮只收 `user` 角色 | 拿一份 `role: assistant` 的用例跑 `skill-up validate`，看驳回 | 2026-11-04（v0.14.0） |
| `judge.model` / `judge.engine` 二选一与互斥 | 两种写法各跑一次 `skill-up validate`，看通过／驳回 | 2026-11-04（v0.14.0） |
| `report.formats` 不写就不出 HTML | 跑一条用例，看输出目录里有没有 `report.html` | 原有记录 |
| 钩子不生效、装技能跳过 `evals/`、`setup_steps` 与夹具次序 | 跑 `.tmp/skill-up-probe/` 那一批（`type: none`、`--no-delete`），看工作区里三样标记文件 | 2026-11-04（v0.14.0） |
| `--workspace`、`--no-delete`、`judge.context`、评分口径 | `--workspace` 与 `--no-delete` 看 `skill-up run --help`；`judge.context` 与评分口径各跑一条用例，看 `judge/context` 与 `result.json` | 2026-11-04（v0.14.0） |
| 相对 `--output-dir` 已可用 | 用一条 agent_judge 用例、`--output-dir` 传相对路径跑，看判分是否正常 | 2026-11-04（v0.14.0） |
| `judge` 与 `judges` 不能同时写 | 两个都写上跑 `skill-up validate`，看驳回 | 2026-11-04（v0.14.0） |
| `judge.context` 的 `standard` / `minimal` 材料 | 跑一条 agent_judge 用例，看 `judge/context/manifest.json` | 2026-11-04（v0.14.0） |
| `expect` 失败时判官记 `skipped` | 跑一条 `expect` 必失败的用例，看 `result.json` 里的断言状态 | 2026-11-04（v0.14.0） |
| `.ps1`／`.cmd`／`.sh` 判官分派 | 三个脚本判官放进同一个 `judges` 数组跑，看是否都判过 | 2026-11-04（v0.14.0） |
| 用例级 `skills` 与 `setup_steps` 现在加载期报错 | 在用例里写这两个字段跑 `skill-up validate`，看驳回与报错文本 | 2026-12-06（v0.16.0） |
| 判官拆到两层被驳回 | `type`／`model` 放 eval 层、`criteria`／`pass_threshold` 放用例层跑 `skill-up validate`，看驳回 | 2026-11-04（v0.14.0） |
| 严格解析的报错文本（加载期与校验期） | 七份最小配置各跑 `skill-up validate`，看完整报错 | 2026-12-06（v0.16.0） |
| 铺夹具是否跳过点文件 | `type: none` 加 `engine.custom` 本地脚本加 `rule_based` 的 `files_exist`，跑三遍并做反向对照 | 2026-12-06（v0.16.0） |
| 技能安装目录名用 frontmatter `name` | v0.16.0 源码 `internal/runtime/runtime.go:238-247`、`internal/evaluator/evaluator.go:1447-1468,1470-1474`、`internal/agent/agent.go:345-351`（未实跑） | 2026-12-06（v0.16.0） |
| `pass_threshold` 默认 0.7 | v0.16.0 源码 `internal/judge/agent_judge.go:24-25`（未实跑） | 2026-12-06（v0.16.0） |
| 判官回话接受一层 ```json 围栏 | v0.16.0 源码 `internal/judge/agent_judge.go:636-651,753-769,943`（未实跑） | 2026-12-06（v0.16.0） |
| `judge.output.mode: file` | v0.16.0 源码 `internal/judge/agent_judge_file.go`、`internal/judge/agent_judge.go:932-946`（未实跑） | 2026-12-06（v0.16.0） |
| MCP 工具名 `mcp__<server>__<tool>` | 官方 `judge-types.md:27,37` 加 v0.16.0 源码 `internal/judge/rule_based.go:324-331`、`internal/agent/claude_code.go:1163`（未实跑） | 2026-12-06（v0.16.0） |
| 退出码 0 与 1 | 实跑全 PASS 与 FAIL 各一次，看退出码与 `Error:` 那行；ERROR 那行看 v0.16.0 源码 `internal/cli/run.go:366-390` | 2026-12-06（v0.16.0） |
| `repo_fixture` 基准是 eval root | 把 `SKILL.md` 放在不同层跑 `skill-up validate`，看 `cases.files` 解析到哪 | 2026-12-06（v0.16.0） |
| mock MCP 只支持 stdio | v0.16.0 源码 `internal/mcp/mock_server.go` 的 `buildMockedRuntimeServerConfig` | 2026-12-06（v0.16.0） |
| `--cleanup-sessions` | v0.16.0 源码 `internal/config/schema.go:42-46`、`internal/cli/run.go:125,425-431` | 2026-12-06（v0.16.0） |
| mocked MCP 的 `tools` 与响应模板 | v0.16.0 源码 `internal/mcp/mock_server.go` 的 `mockedToolDefinitions` | 2026-12-06（v0.16.0） |
| `report.formats` 只接受 json、junit、html | 写 `report.formats: [markdown]` 跑 `skill-up validate`，看驳回 | 2026-12-06（v0.16.0） |

其余已有实测条目保留原来的核验方式与日期，来源写成一句话。源码类条目写文件与行号，实测类条目写日期与版本。

### 3.4 版本号

`usage-notes.md` 顶部的版本行与 `skill-up/README.md` 里的锁定版本一起改，两处必须一致。`tests/test-case-design/test_example.py` 里的 `VENDOR_PIN` 是第三处，三处一起改。`usage-notes.md` 那行是使用者读文档前自查的地方；`checks/` 里不做比对。

## 四、检查与插件版本号

- `bash checks/verify.sh test-case-design` 跑两件事：`tests/test-case-design/test_*.py`，以及 `evals/*/eval.yaml` 的 `skill-up validate`（本机没有 `skill-up` 时只跑前一件）。
- 升级 skill-up 后按 3.3 的核验索引重核，并改 `usage-notes.md` 顶部的版本行（版本自查在使用者侧，`checks/` 里不做比对）。
- 插件版本在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处，一起抬、必须一致。新增功能抬中间那位；新增常驻规则、对原有内容的修改抬最后一位。只在 `plugin/` 有实际变动时抬——仓库根下的 `checks/`、`docs/`、`evals/`、`tests/` 不随插件发出，改了不抬。

## 五、不随插件发出

`docs/` 不在 `plugin/` 下，插件安装只拷 `plugin/` 整个目录。技能目录里的文件不写这个路径；使用者看不到它，也不需要。
