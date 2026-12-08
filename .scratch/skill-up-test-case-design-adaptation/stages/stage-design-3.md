# 阶段 3 设计：统一 test-case-design 的文档、模板和评测规格（v0.17.0）

## 意图与目标

让 `/shared-skills:test-case-design` 的文档与 `skill-up v0.17.0`、本仓库跑测规则完全一致：

- 跑测纪律只在规则文件一处，技能文档用指针引用，不再手抄；
- 第七份实施方案从四块改三块，删「怎么跑、报告落在哪」；
- 三处版本锁定统一 `v0.17.0`；
- v0.17.0 的配置校验补进 `usage-notes.md` 第五节。

背景：`plan.md` 阶段 3 原定的第一项（三处「默认跑一遍」改 3 遍）已由提交 `53cc58b` 完成。2026-12-08 上游发布 v0.17.0，提交 `1586858`、`7d219f2` 已把参考资料、规则文件、评测配置的主体适配做完。本阶段收口剩余不一致。

依据：[阶段 2 设计](stage-design-2.md)确立的版本锁定体例、提交 `1586858` 与 `7d219f2` 的适配、用户 2026-12-08 的决定（[06](../issues/06-run-discipline-and-rule-supplement.md)、[07](../issues/07-target-v0.17-and-stock-outputs.md)、[08](../issues/08-usage-notes-source-notation.md)、[09](../issues/09-runtime-support-boundary.md) 号票）。

## 不做

- 不把规则文件迁进技能、不改成技能（用户 2026-12-08 决定：「按需命中」由 `paths:` 已实现）。规则文件本身要补两处，见「已定的做法」第 3 节末尾：删「怎么跑」块后，「同一批多回怎么分辨」在技能里没有别处可落；另有一处字段名与 skill-up 实际产物不符。
- 不改 `SKILL.md` 的职责边界。
- 不改 `evals/` 下的存量产出（用户 2026-12-08 定）：七份 `Implementation Specification.md`、六份 `Decision Basis.md` 等是历史快照，不是技能指导文件，不受本次结构改动影响。它们内部的旧结构（1.3 跑法块、1.4 成品落点）、旧的跑几遍说法、「判据明细在 `judge_results`」的旧说法都留原样。连带的地不动：`evals/translate-docs/eval.yaml` 第 5 行注释、requirements-doc 的 `Decision Basis.md` 第 44 行小节引用都不改——1.3 与 1.4 在存量里仍然成立。`90-test-case-design.sh` 本来就不查 `evals/` 下的产出，改不改都不影响检查链。
- 不改评测配置的字段与值（`agent_home: temporary` 等已由 `1586858` 加好）。
- 不实跑模型评测。阶段 4 只跑 `validate`、测试与检查；代表性 `run` 仍受认证条件限制，按 plan.md 阶段 4 的判据记录。
- 不改 `usage-notes.md` 里标 0.16.0 及更早的**实测记录**的句末标注（日期与版本是那一条自己的实测）。同一批条目里「源码分析」类的标注按新体例改写——去掉文件名与「未实跑」。
- 不补 v0.17.0 与 test-case-design 无关的能力（`judge.metrics` 只写一句点明存在，不展开；各类引擎修复、OpenAI SDK 升级不写）。

## 考虑过的做法

| 做法 | 取舍 |
|:---|:---|
| 删「怎么跑」块、技能文档只留指针（已选） | 跑法纪律只有一个版本；规则改跑法时技能文档零改动 |
| 留块、内容换成「按规则执行」加本批安排 | 块名与「规则管跑」语义重复，本批安排与「说明」块的并发条目两处相近，写法每份还得重定一次 |
| 只删块内纪律句、留空壳块 | 写第七份的人还会犹豫该不该往里写东西，空壳块没有用途 |

| 做法 | 取舍 |
|:---|:---|
| 跑法纪律迁进一个新技能（用户提出过） | 已否：rules 的 `paths:` 本来就是按需命中，且按文件路径命中是确定性的；技能按语义命中，含糊场景（「看看 result.json 为什么全过」）可能不命中，纪律漏场。50 行纪律撑不起一个技能 |
| 规则文件瘦身、事实细节挪回 usage-notes | 已否：执行时要跳文件查数字，规则不能独立执行 |

## 已定的做法

### 1. 分工原则（用户 2026-12-08 定）

- **规则文件是跑测纪律的唯一权威**：跑 3 遍、`--iteration 0` 逐遍停、`pass_threshold: 1.0`、并发原则、`agent_home`、ERROR 判归谁、`--output-dir` 约定、跑完怎么看结果（判据明细在哪、同一批多回怎么分辨）。
- **技能文档写设计写法与本批落成安排**：规程怎么分批、并发数取几、超时多少、报告出哪几种格式。不抄纪律。
- **引用方向单向**：技能 → 规则。第七份的「说明」块给一个指针，写清使用者到哪儿找。反向只有既有一处——规则文件第 40 行引 `credentials.md`（凭据怎么配属于配置方法，归技能的事实文档），保留不动。

指针措辞原则：装了本插件的人，规则同步在 `~/.claude/rules/skill-up-run-pass-criteria.md`，碰到评测配置与结果文件时自动加载。技能文档的指针照这个写，不写本仓库的 `plugin/rules/` 路径（使用者机器上没有）。

### 2. 第七份结构：四块改三块

删「怎么跑、报告落在哪」块。剩余三块，次序不变：**编号落到哪 → 说明 → 成品落点**。

内容去向：

| 现在「怎么跑」块里的内容 | 去哪 |
|:---|:---|
| 命令行写法、`--output-dir` 约定、`iteration-N/` 追加、报告目录、不进 git | 规则文件（已在，一个字不用加） |
| 跑几遍、逐遍停、阈值口径、ERROR 处理 | 规则文件（已在） |
| 报告出哪几种格式（`report.formats` 列 json、html） | 「说明」块——这是本批配置值 |
| 跑过之后结论记在哪 | 「说明」块——这是写作规范（设计文档不回收跑测结论），不是跑法 |
| 同一批里跑了好几回时怎么分辨哪回是哪回 | 规则文件（方法）——补一条：`result.json` 的 `start_time` 与 `requested_configuration` 记着跑的是哪份配置，每条用例的目录名带着规程号与用例号。本批的具体映射仍写「说明」块 |

「说明」块原有的「跑几次」小节保留，措辞限定为**这一批分几条命令、每条命令跑哪几条规程、为什么这么分**——回答的是本批的落成安排；跑几遍不在这里写。

连带改动：

- `check_docs.py`：`IMPL_BLOCKS` 从四元组改三元组 `("编号落到哪", "说明", "成品落点")`；文件头第 23 行与第 160-162 行的注释同步；`--rules` 的帮助文案同步（1419 行 docstring、1452、1459、1461 行的「四块」、1613 行的「每节四块」）；`impl` 检查实现按三元组核对。
- 模板 404 行那句「在『说明』里起一个带『怎么跑』的小标题，脚本会把它当成『怎么跑』那一块」的陷阱说明随块删除——三元组里没有「怎么跑」，这个陷阱不存在了。
- 已核：六份设计稿（`Test Case Specification.md` 等）与 `eval*.yaml`、`cases/*.yaml` 都不引第七份的「1.3」，删块没有外部引用要改。`check_landing.py` 按 `### N.M 标题` 认小节，不认块名，结构识别不受影响。

### 3. 改动清单

#### README.md

第 49 行复述了第七份的四块结构。改：结构描述改三块；「同一批默认跑 3 遍且 3 遍都 100% 通过才算通过（判据按条计分，过线比例写 `1.0`）」删掉换指针；「报告出哪几种格式」移到说明块那一句里。

#### 文档模板.md（第十节）

- 323 行：结构总表「方案节的四块」行改三块，删「怎么跑」，删「『说明』里别写带『怎么跑』的小标题」那句。
- 366 行：「`### 1.4 成品落点`」改「`### 1.3 成品落点`」；「排在『怎么跑、报告落在哪』后面」删掉。
- 404 行：块次序说明改「编排号落到哪 → 说明」两块 + 成品落点；小节号改 1.1、1.2；删「怎么跑」小标题陷阱那句。
- 410 行「跑几次」条目：措辞改为只写本批分几条命令、每条跑哪几条规程、为什么这么分。
- 421-425 行：整段删（命令行、输出目录、报告格式、结论记在哪的规范）。报告格式与结论记在哪两条并入「说明」块的规范。
- 427 行：跑 3 遍整段删（它现在是 `--iteration 0` 逐遍停的全文复述，与规则文件重复）。换成指针：跑法与通过口径按仓库跑测规则 `skill-up-run-pass-criteria.md` 执行，规则在哪、怎么找到，照第 1 节的原则写。

#### 文档示例.md

- 1.1 表 DATA-4 行：落点从 `cases/tp02-03-TC-4-….yaml` 的 `environment.setup_steps` 改为 `evals/login/eval.yaml` 的 `environment.setup_steps`，说明补「配在批次层，三条用例每条都跟着做一遍」（用户 2026-12-08 定）。
- 1.2 第 1 小节「跑几次」：现在的「一次」改成本批命令只有一条的表述——TP-2 落成评测用例、TP-1 归脚本批，不与「跑几遍」混淆。
- 1.2 第 4 小节：「不显式写就是按条计分、过半数就算过」→「不显式写就是按条计分、取默认阈值 0.7」。
- 1.2 第 5 小节：在 ENV-3 夹具那段代价之后补 DATA-4 的代价——复位动作配在批次层，三条用例每条各做一遍。
- 第 269 行：「配到一条用例那一层不会报错，是默默丢掉的」→ 加载期直接失败，报 `yaml: unmarshal errors:` 加 `line N: field <字段> not found in type config.CaseConfig`。
- 1.3 整节删；报告格式（json 与 html）挪进 1.2。
- 小节号：1.1、1.2 不变，1.3 消失。

#### plugin/rules/skill-up-run-pass-criteria.md

补两处，其余不动（用户 2026-12-08 问「规则不需要调整吗、迁移的内容是否已全部涵盖」后核实——技能里「怎么跑」块的纪律规则已全覆盖，只缺这两处）：

- **第 27 行判据明细的字段名改对**：现在写「判据级明细在那一条的 `judge_results` 里」，单判官配置下这个字段根本不出现。v0.17.0 源码：`case_results[]` 每行必有 `grading`（`internal/report/reporter.go:146`，`json:"grading"` 无 `omitempty`），判据明细在 `grading.assertion_results`（`internal/judge/judge.go:180`）；`judge_results` 是 `omitempty`，只有一条用例配了多个判官时才出现（`internal/evaluator/multi_judge.go:76`），那一层每个判官的独立结果在 `judge_results[].result.assertion_results`。high-level-design 的 v0.16.0 实测（整批 13 行没有 `judge_results`）与此一致。plain-language 的 1.3 同一句也错，但它在存量产出里，按「不改存量」留原样。
- **第 22 行后补「同一批多回怎么分辨」一条**：`result.json` 的 `start_time` 与 `requested_configuration` 记着跑的是哪份配置，每条用例的目录名带着规程号与用例号。这条从 plain-language 的 1.3 迁入——删块后技能里没有别处通用记录。第 22 行的 `<yyyy-MM-dd-HHmm>` 后补取法括注（PowerShell 的 `Get-Date -Format "yyyy-MM-dd-HHmm"`、bash 的 `date +%Y-%m-%d-%H%M`），模板里原有取法，删块后同样只剩这一处。

#### usage-notes.md

第 5 行版本行 → `skill-up v0.17.0（2026-12-08）`。

**开头补一条适用范围（用户 2026-12-08 定）**：本技能只用 `none` runtime（命令在宿主机上跑），不走 docker 与 OpenSandbox 沙箱；写第七份时不要往这两档配。下文提到这两档的条目只是 skill-up 的能力记录。只写在这一处，别的文档不重复。连带两处收口：第四节「能用的」列表里 `opensandbox runtime` 那条后补「（本技能不用，只用 `none`）」；第 40 行末尾「`docker` 与 `opensandbox` 两档没验证，要保险仍可走用例配置的 `context.files` 逐条写，不指夹具目录」删掉——本技能不用这两档，留着会引导去考虑它们。

**来源标注改体例（用户 2026-12-08 定）**：技能正文不留上游源码路径，也不写「未实跑」——结论直接作为事实写，跑下来有问题再改技能。文件名与行号归维护者文档 3.3 的核验索引（不随插件发出）。

- 第 7 行「或源码分析的版本与文件名」→「或源码分析的版本」。
- 第 9 行三类来源里「当前支持版本的源码分析（写文件名，不写行号）」→「当前支持版本的源码分析（只标版本，不写文件名与行号）」。
- 现有 13 处带「未实跑」的标注：「v0.16.0 源码 `internal/...go`，未实跑」→「v0.16.0 源码分析」；官方文档加源码的混合标注保留官方文档部分、源码部分改「源码分析」；只标「CHANGELOG，未实跑」的去掉「未实跑」，改「CHANGELOG」。
- 维护者文档 3.3 的核验索引照旧：源码类条目写文件名与行号、记「未实跑」（核验状态是给维护者的，不在技能正文）。0.17.0 六条里的源码类条目要补进 3.3；3.1 与 42 行的体例示例同步改成新写法。

第五节补 v0.17.0 的校验与能力，合并成六条，每条句末标「（0.17.0 起）」与来源（CHANGELOG 或「源码分析」，不写文件名）：

1. **路径与取值校验**：case `id` 必须是安全路径片段（ASCII 字母、数字、`_`、`-`，字母或数字开头，≤64 字符）；`cases.files` 必须是相对路径、不含 `..`、不得出技能目录；`cases.parallelism` 越界（1–256）被拒；eval 层的 `mcp.servers` 也查空名、重名与 `mode` 拼错；`--include-case-name`/`--exclude-case-name` 的非法 glob 在加载用例前就被拒。
2. **`rule_based` 规则校验**：一个规则项只能写一个 matcher，写多个被拒——以前只判第一个、其余静默忽略；matcher 持有空值（`output_contains: {all: []}`、空对象、空串）被拒，空串会匹配所有响应。
3. **阈值与重试**：`.nan` 不能作 `pass_threshold`；`cases.retry_policy.retry_on` 拼错（如 `timeouts`）被拒。
4. **`repo_fixture` 必须是目录**：指向文件报 `repo_fixture "<路径>" is not a directory`；目录符号链接会复制内容（`none` 档），不再静默铺空。
5. **mocked MCP 可返回失败调用**：工具可写 `is_error: true`，MCP 以 `isError: true` 返回，用例能判「工具跑了但失败」时技能怎么办。另有一句：script judge 可声明命名指标 `judge.metrics`，目前只支持本地脚本判官（`none` runtime）。
6. **`skill-up validate --skill <目录>` 单查一个技能的内容完整性**：源码级检查，与评测配置校验互不相干——`SKILL.md` 开头要有闭合的 YAML frontmatter，`name` 与 `description` 非空；正文里引用的 `references/`、`assets/`、`scripts/` 路径必须在盘上存在（正文按 CommonMark 解析：散文引用、链接与图片目标、行内代码里写的路径都查，代码块、远程 URL、原始 HTML 不算）；`--uncited` 另报这些目录里没被正文引到的孤儿文件；默认只打警告、不改退出码，`--strict` 升级为失败。它看不到 `skills.include`/`skills.exclude` 过滤后装进工作区的是什么，只看盘上的源文件。

第二节「工作区」另补一条 0.17.0 的行为事实：

- **判官看到的 `workspace_diff` 排除框架自己写进去的 prompt 文件**（引擎用文件投递提示时）；同目录的其它文件照旧可见。判「工作区里没有多余文件」时，不用把这一个文件算进去。

这些校验的触发面：九份评测配置在 0.16.0 时代跑过 `validate` 全部通过（那时还没加 `agent_home`）；本机升到 0.17.0 后重跑一遍，确认没有踩中新校验（见第 4 节）。

#### docs/maintainers/test-case-design.md

- 第 42 行与 3.1 第 50 行的来源体例示例改成新写法：正文只标版本，文件名与行号记 3.3 的核验索引。
- 3.3 核验索引补 0.17.0 六条里的源码类条目（文件名与行号；核验状态照旧写「未实跑」）。

#### plan.md 与 map.md

- `plan.md`：标题、目标、前提、阶段 3、阶段 4、依赖关系说明、范围外按 `v0.17.0` 重写。其中「默认使用 `--iteration 3`」「五份批次配置」「核对规则不需要改动」「除非出现与 v0.16.0 实际行为直接冲突的新证据」是旧方案，不是单纯的版本号错误，按规则文件与本设计改写。阶段 1、2 的已执行记录保留原样（0.16.0 是当时的事实）；前提里的「本机当前是 0.16.0，阶段 3 升到 0.17.0」写的是现状与计划。
- `map.md`：标题、Destination、Notes 的目标版本、主要证据（五个 tag：v0.13.0 至 v0.17.0）、本机状态、验收边界改 `v0.17.0`；验收边界里「`--iteration 3`」是旧方案，按规则文件改写；Destination 里「当前阶段只做决策」是已过时的状态，改为「阶段 1、2 已执行，阶段 3、4 按阶段设计与计划执行」；Decisions so far 的 v0.16.0 条目保留并加括注；Notes 补一句 1586858/7d219f2 的适配记录。
- `issues/` 五份票与阶段 1、2 的设计/计划是历史记录，0.16.0 保留原样；`stage-design-3.md` 内其余 0.16.0 引用都是历史事实（实测结论、升级前状态），保留。

### 4. 本机 skill-up 升到 0.17.0

本机 `~/.local/bin/skill-up.exe` 是 0.16.0（2026-12-05 装的）。九份评测配置已带 `environment.agent_home: temporary`，用 0.16.0 跑 `validate` 会报 `yaml: unmarshal errors: line N: field agent_home not found in type config.Environment`，所以 `bash checks/verify.sh test-case-design` 在升级前必然失败。

做法：从官方 GitHub Releases 下载 v0.17.0 的 Windows amd64 发布包，校验 sha256，替换 `~/.local/bin/skill-up.exe`；装完 `skill-up --version` 确认，逐份重跑九份 `validate`。不从 `.tmp/research/` 的源码副本构建（`plan.md` 前提：不运行上游源码或构建工具）。

九份配置在 0.16.0 时代跑过 `validate` 全部通过（那时还没加 `agent_home`）；升 0.17.0 后重跑，确认没有踩中 v0.17.0 的加严校验。

### 5. 版本锁定与插件版本

- 三处版本锁定：`usage-notes.md` 第 5 行改 `v0.17.0`（另两处 `skill-up/README.md` 第 13 行与 `VENDOR_PIN` 已是 `v0.17.0`）。
- 插件版本 `1.41.3` → `1.41.4`。改了 `plugin/` 下内容，按仓库 `CLAUDE.md` 的规则抬最后一位。

## 产物

- 本文件。
- 改动：三份文档（README、文档模板、文档示例）、`plugin/rules/skill-up-run-pass-criteria.md`、`usage-notes.md`、`docs/maintainers/test-case-design.md`、`check_docs.py`、`tests/test-case-design/test_check_docs.py`、`tests/test-case-design/test_check_landing.py`、两处版本号、`plan.md`、`map.md`。

## 完成判据

- 三份文档（README、模板、示例）里**跑测遍数语境**零出现：`--iteration 3`、「同一批默认跑一遍」「每批至少跑两遍」「同一批至少跑两遍」「三遍，……一起跑」这类。合理用法不动——「跑一遍脚本就有结论」（存量 token-counter 第 48 行的脚本批，不改）、「跑一遍落成对照」（README 第 64、72 行）、模板与示例里的脚本语境。
- 「默默丢掉」「过半数」在模板与示例里零出现（这两类没有合理用法，一刀切）；存量产出里的留原样。
- 模板与示例里的第七份是三块结构；`bash tests/run.sh test-case-design` 与 `bash checks/verify.sh test-case-design` 通过。
- 本机 `skill-up --version` 是 `0.17.0`。
- `usage-notes.md` 第 5 行是 `v0.17.0`，三处版本锁定一致。
- 第五节有第 3 节列的六条 v0.17.0 条目，每条标版本与来源。
- 九份 `eval*.yaml` 全部 `skill-up validate` 通过（0.17.0）。
- 规则文件两处到位：第 27 行判据明细指向 `grading.assertion_results`，并写清多判官时在 `judge_results[].result.assertion_results`；第 22 行附近有一句同一批多回怎么分辨。
- `usage-notes.md` 正文零 `internal/` 源码路径、零「未实跑」；来源标注是「（vX.Y.Z 源码分析）」或「（vX.Y.Z CHANGELOG）」。
- `usage-notes.md` 开头写明本技能只用 `none` runtime、不走 docker 与 OpenSandbox；`opensandbox` 条目带「本技能不用」，第 40 行不再出现「两档没验证」的尾巴。
- 维护者文档 3.3 有 0.17.0 六条源码类条目的文件名与行号。
- 插件版本两处一致且是 `1.41.4`。
- 非 BMP 字符 0 个。

## 留给实施者的

- 各文件的具体措辞，只要保留本设计列的事实与指针。
- 第五节六条条目内部的次序与合并粒度。

这几项不影响结果，实施者自行决定。
