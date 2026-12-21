# 需求：skill-up 与 test-case-design 的边界重划与通用编号管理技能

## Status

ready

## 范围内

| 项 | 内容 |
|:---|:---|
| 两侧职责边界（票 01、02） | `test-case-design` 只产出测评方案（六份通用测试设计文档），不认落地方式；`skill-upper` 负责读六份测评方案、写落地方案（第七份 `Implementation Specification.md`）、落成、跑测、按跑测结果改被测技能，以及原有的观察捕获与审查、迁移、安装等与 `test-case-design` 无交集的功能。两侧接口是测评方案（六份），单向交接。 |
| 入口与直达通道（票 01） | 增、删、改测评（六份中的模型、覆盖项、测试用例、规程、测试数据需求、测试环境需求、决策依据）先走 `test-case-design` 改文档，再由 `skill-upper` 按改好的文档重新落成；落地方案在 `skill-upper` 的增删改范围内。`skill-upper` 的 Step 2 scaffold、Step 3 直接增改用例、观察直接转回归用例不再作为直接建／改配置的入口：没有测评方案时停下并提示先走 `test-case-design`；观察转回归经 `test-case-design` 的「手上已经有一组用例」入口补进测评方案。落成前提是六份测评方案与落地方案齐全，缺哪份就停下并提示先走 `test-case-design`。 |
| 入口与触发语（票 01） | `test-case-design`：description 保留设计侧触发语（测试用例设计、覆盖够不够、改这组设计用例），「给这个技能写测试用例」保留但写明产出是六份测评方案文档；保留「落成、跑测、按跑测结果改技能用 `/skill-upper`」。`skill-upper`：description 与 When to trigger 写明边界——要正式测试设计（测评方案）用 `test-case-design`，本技能按测评方案与落地方案落成、跑测、按结果改被测技能；去掉「直接给技能加测试用例／回归用例」的承诺，改为经 `test-case-design`。两边 `SKILL.md` 都写明分工与交接。 |
| 设计 → 落成的接口（票 03） | `skill-upper` 的 `landing.md` 与 `SKILL.md` 点名 `shared-skills:test-case-design` 为六份测评方案产出者；产出目录由用户给或调用时指定，不猜默认路径；按六个固定文件名读（`Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Decision Basis.md`）；缺任何一份停下并提示先走 `test-case-design`。落地方案由 `skill-upper` 读六份后、写配置前，照迁入的模板自己写；`landing.md` 加一步「写落地方案」。成品落点表由 `skill-upper` 写完配置后回填；`check_landing.py` 随落地方案迁到 `skill-upper` 的 `scripts/`，落成后立即跑；`check_docs.py` 不重跑（六份的契约检查是 `test-case-design` 第 7 步的事，`skill-upper` 落成前只确认六份在、读得到）；原 `check_docs.py` 对第七份的结构检查随落地方案迁到 `skill-upper`，落成前先跑它自检落地方案。落成后顺序：`skill-up validate` → 落地方案自检 → 编号对账。 |
| 落成偏差（票 03、05） | 落地方案「说明」块里单列一节「落成偏差」，一行一条：哪条编号或哪个字段、设计的写法、落成的做法、为什么偏、代价是什么；「跑不了原样」那几条保留原样，不算偏差；落地方案模板补这一节的定义，文档示例的说明块补一条落成偏差示例（随第七份示例迁到 `skill-upper`）；`landing.md` 的 Record deviations 指向这一节。设计缺陷不记作落成偏差：回 `test-case-design` 改测评方案，`skill-upper` 跟着更新落地方案受影响条目，偏差列表里不留它；两侧文档写明这条区分。 |
| 互引方式（票 03） | 两侧互引只写技能名与被引的文件名、节名，不写版本号；不写跨技能的「以哪份为准」（各自管自己的文件，没有同一内容的两个副本）；「与六份冲突时以落地方案为准」留在落地方案模板内部。`test-case-design` 指 `/skill-upper`（落成、跑测、按结果改被测技能），`skill-upper` 指 `shared-skills:test-case-design`（六份测评方案）与自己的 `references/`。 |
| 资产迁移（票 02、04） | `test-case-design` 的 `references/评测方案/skill-up/方案说明.md` 整份、`references/harness/claude-code/说明.md`（迁到 `skill-upper/references/harness-claude-code.md`，机制事实改指 `runtime-behavior.md` 的 Skill installation／User invocation，只留设计规则）、`references/评测方案/skill-up/prepare-local.sh`（迁到 `skill-upper/scripts/prepare-local.sh`，命令以 `skill-upper` 技能根为基准）、`references/实施方案规格说明.md`、`文档模板.md` 第二节下的「落成约定」子节与第十节、`文档示例.md` 第七节、`check_docs.py` 的第七份检查组、`scripts/check_landing.py` 迁到或归 `skill-upper`；`test-case-design/references/评测方案/` 整个目录消失；`文档模板.md` 输入栏与环境需求两句 harness 指引删掉；`test-case-design` 只留六份测评方案的通用设计知识（技术文件、流程、覆盖率与完成准则、文档模板与示例、`check_docs.py` 六份检查），不再出现任何 skill-up 相关的用法说明与指针（六份产出禁用词表除外，见「改动边界」）；原「事实与后果」总表与两侧同步约定不再需要。 |
| 异常处理拆分（票 04） | `references/异常处理.md` 拆开：通用的（出错先判归谁、不删用户文件、缺输入正常）留 `test-case-design`；与方案、落成有关的（`/skill-upper` 与 `skill-up` 的安装与硬停、`check_landing.py` 退 3 与非 UTF-8 不算错）迁到 `skill-upper` 的异常处理说明。 |
| 通用编号管理技能（票 02、04） | 新建通用技能 `plugin/skills/numbering-manager/`，配置驱动、可复用于后续其他需要管理编号的地方：编号系列配置（前缀、数字格式、定义处识别、检查规则、写法、派生模板）；发号（从盘上推号、不跳号、空号不回收、不另存台账）；扫描定义与引用；校验（重复、悬空、连号、形制）；落成／成品对账（双向、部分落成、引用锚点）；按模板派生名字；人读输出与 `--json`；统一退出码（0 正常、1 校验不通过、2 用法或输入错误、3 尚未落成）；只读、跨平台、纯标准库 Python。`issue_ids.py` 的取号能力、文档内编号定义与引用检查、`check_landing.py` 的编号对账规则与能力归它；`skill-upper` 读落地方案的成品落点表、把成品路径传给编号技能的对账命令并把结果写进落成结果（读落地方案表的部分归 `skill-upper`，不在编号技能里内建落地方案格式）；`test-case-design` 的 `check_docs.py` 六份检查里的编号部分改调编号技能。编号技能不内置任何业务编号系列，也不带默认配置；配置由业务方在提出需求时传入，可多份按顺序合并，同一系列重复定义报输入错误。业务方各自维护自己的配置：`test-case-design` 的配置随产出目录交给下游，`skill-upper` 的落成侧配置放在自己的技能目录（成品写法、引用锚点、不可行覆盖项排除、部分落成判定）。 |
| 跑测失败回灌（票 05） | 五类失败（被测技能缺陷、测评方案缺陷、落地方案或落成缺陷、执行与环境错误、不稳定）各有识别方式与去向：被测技能缺陷走 `skill-upper` Step 8（只在用户要求时）；测评方案缺陷回 `test-case-design` 改六份再重新落成；落地方案或落成缺陷由 `skill-upper` 自己改落地方案与配置；执行与环境错误按跑测纪律的 ERROR 归属规则；不稳定多半是判据问题，归测评方案缺陷回 `test-case-design`。失败分析派独立子代理：`skill-upper` 把 `result.json`、`grading.json`、transcript、产物路径交给新上下文（不继承主会话上下文、不用 fork）的子代理，分类与去向写进它的诊断汇报，不写进测评方案文档；改判据还是改技能由用户定。判定是设计缺陷后，派独立子代理带证据与受影响条目（编号与失败表现）调用 `/shared-skills:test-case-design` 走修改，`skill-upper` 不直接改六份，改完重新落成并从头跑三遍验收；`test-case-design` 的回走规则不扩到跑测结果，「手上已经有一组用例」入口承接带证据的修改。 |
| 独立子代理（票 05、08） | 五处：跑测失败分析、设计缺陷回改测评方案、`skill-upper` Step 8 改被测技能（与诊断子代理分开，只给被测技能路径、诊断证据、允许改动的范围，保留原技能与跑测产物，不碰测评方案与配置）、落成（读六份、写落地方案、写配置、`skill-up validate`、回填落点表、对账、记偏差；主会话只给路径约束、收结果与待问问题）、`test-case-design` 第 6 步自检（独立子代理逐条复查判据、输入指代、无关动作，返回问题清单，主流程回第 4、5 步改）。不走子代理：发号、编号对账、`check_docs`、`skill-up validate`、跑测命令、三遍验收跑、凭据检查、落成缺陷改配置。 |
| 术语（票 01、06） | 仓库根 `GLOSSARY.md` 补齐中英对应（18 条）；接口名词以 `test-case-design` 的中文固定叫法为准，`skill-upper` 保留英文术语与工具字段名（`eval.yaml`、`case.yaml`、`judge`、`criteria` 等不翻译），交叉处注明中文对应；「测试设计」只在 `test-case-design`，「评测、跑测」在 `skill-upper`；`case`（评测用例）与「测试用例（TC）」不是一一对应；「测试项」与「被测」区分；现有文本里指具体工具组合的「测评方案」改称「落地方式」；`skill-upper` 的 `landing.md` 交叉处补中文叫法。 |
| 两侧 README（票 07） | 两侧 README 各加一小段分工叙述（三句：本技能负责什么、对方负责什么、交接在哪），不写流程细节；README 只写概述与分工，规则以 `SKILL.md` 为准；两边 README 点名对方技能；`skill-upper` 的 `README.md` 与 `README.zh.md` 内容保持一致；旧说法按清单清理（`test-case-design/README.md` 删第七份／落地方案／评测方案／harness／`check_landing`／`issue_ids` 叙述，文件结构与「三个脚本的脾气」跟改；`skill-upper` 两份 README 的 What it does／When to use 删 Scaffold、add or strengthen eval cases、观察转回归用例直接承诺，改为经 `test-case-design`）。`SKILL.md`、`references/` 等技能正式内容不得出现或指向 `README`。 |
| skill-up 版本声明与 hook（票 04） | `compat.env` 从 `test-case-design/` 迁到 `skill-upper`（`C:\Study\skill-up\skills\skill-upper/compat.env`，安装副本 `~/.claude/skills/skill-upper/compat.env`），`test-case-design/compat.env` 删除；`plugin/hooks/skill-up-check` 改为读安装的 `skill-upper` 技能目录里的声明（`$CLAUDE_CONFIG_DIR/skills/skill-upper/` 或 `$HOME/.claude/skills/skill-upper/`）；`checks/verify.d/65-skill-up-check.sh` 的夹具与断言跟着改；`tests/test-case-design/test_example.py` 相关断言跟着改；`tests/prepare-local/` 等引用迁移后路径的测试跟着改。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| skill-up CLI 代码 | 不改 `C:\Study\skill-up` 的 Go 代码（CLI 行为不在本次范围）。 |
| `skill-upper` 原有无关功能 | 观察捕获与审查、迁移、安装等与 `test-case-design` 没有交集的功能不重新设计（只按边界改接口、触发语与 README）。 |
| 非技能对象的测试 | 需求、功能、代码、脚本等非技能对象的测试落成方式（不经过 skill-up）。 |
| 12-09 已定分工 | 不重开 12-09 已定且未被本次边界订正取代的分工（如落成与跑测归 `skill-upper`）。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 用户要正式测试设计 | 给需求、功能、技能、提示词、代码设计测试用例、问覆盖够不够、改这组设计用例 → `test-case-design`，产出六份测评方案。 |
| 用户要落地方案、落成、跑测、按跑测结果改被测技能 | → `skill-upper`；前提是产出目录有六份测评方案（落成还需落地方案）。 |
| 用户要增、删、改测评（模型、覆盖项、用例、规程、数据、环境、决策依据） | 先走 `test-case-design` 改六份测评方案，再由 `skill-upper` 重新落成；包括跑测失败查出的设计缺陷与从观察来的补充。 |
| 落成时发现六份测评方案缺某一份 | `skill-upper` 停下并提示先走 `test-case-design`。 |
| 跑测失败或落成发现设计问题 | `skill-upper` 派独立子代理按五类归因；设计缺陷回 `test-case-design`。 |
| 模型要调用 `skill-up` 命令 | `skill-up-check` hook 在 PreToolUse 触发，核对本机版本与安装的 `skill-upper` 的 `compat.env` 声明。 |
| 使用方需要发号、查编号定义与引用、对账成品编号、按模板派生名字 | 调用通用编号管理技能（`test-case-design` 的 `check_docs.py`、`skill-upper` 落成流程、后续其他需要编号的地方）。 |
| 用户把批准的观察转成回归用例 | 经 `test-case-design` 的「手上已经有一组用例」入口补进测评方案，再落成。 |

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 六份测评方案的文件名 | 固定六个：`Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Decision Basis.md`。 |
| 落地方案文件名 | `Implementation Specification.md`（不带方案名）。 |
| 产出目录 | 由用户给或调用时指定，不猜默认路径；目录不存在就建。目录里有六份测评方案与 `test-case-design` 的编号配置（`numbering.json`）；这份配置是编号技能的输入，不算测评方案的一部分。 |
| 编号系列 | 前缀：`TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`；项目已有编号惯例就跟随（如 `Lid-`）；编号格式为前缀 + 数字，不补零。 |
| 编号管理技能的名称 | `numbering-manager`，目录 `plugin/skills/numbering-manager/`。 |
| 编号管理技能的接口 | 子命令 `overview`（总览：各系列已用到几号、下一个可用）、`issue`（发号）、`names`（按模板派生名字，对应现 `--case-dirs`）、`check`（文档内编号校验：重复、悬空、连号、形制）、`reconcile`（落成对账：文档 ↔ 成品双向、部分落成、引用锚点）；所有子命令支持 `--json`；退出码 0 正常、1 校验不通过、2 用法或输入错误、3 尚未落成。 |
| 编号管理技能的配置 | JSON 配置文件（纯标准库可直接读），由业务方随需求给出，经 `--config <file>` 传入；可传多份，按顺序合并，同一系列重复定义报输入错误。内容含文档集合与编号系列（前缀、数字格式、定义处识别、检查规则、写法、派生模板）以及落成侧规则（成品写法、引用锚点、不可行覆盖项排除、部分落成判定）。`test-case-design` 的配置随产出目录，`skill-upper` 的落成侧配置放在自己的技能目录；编号技能不带默认配置、不内置任何业务系列。 |
| 失败分析输入 | `result.json`、`grading.json`、transcript、产物路径；受影响条目的编号与失败表现。 |
| 落成输入 | 评测材料根、成品路径、六份测评方案 + 落地方案。 |
| 验收跑 | 全量三遍，每遍所有用例 `PASS` 才算通过；调试跑只跑失败或改动用例、不计入验收（详见 `skill-upper` 的 `run-discipline.md`）。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| 技能类需求判断 | 本需求是技能类需求：修改 `plugin/skills/test-case-design/` 与 `C:\Study\skill-up\skills\skill-upper/`，并新增 `plugin/skills/numbering-manager/`。 |
| `plugin/skills/test-case-design/` | 改 `SKILL.md`、`references/`（流程、覆盖率与完成准则、技术选型与组合、文档模板、文档示例、异常处理）、`scripts/check_docs.py`（六份检查留、编号部分改调编号技能、第七份检查组迁出）、`README.md`；新增 `numbering.json`（六份编号系列与派生模板，随产出目录交给下游；`SKILL.md` 写明调用编号技能的方式与配置来源）；删 `references/评测方案/`、`references/harness/`、`references/实施方案规格说明.md`、`scripts/issue_ids.py`、`scripts/check_landing.py`、`compat.env`。 |
| `plugin/skills/numbering-manager/`（新增） | 新建通用编号管理技能（`SKILL.md`、`references/`、`scripts/`、`README.md`），按 skill-judge 的创建用法创建，草稿落盘后自查，归入交付前复查。 |
| `C:\Study\skill-up\skills\skill-upper/` | 改 `SKILL.md`、`references/landing.md` 等 references、`assets/`（落地方案模板与落成偏差定义）、`README.md`、`README.zh.md`；新增 `references/harness-claude-code.md`、原 `方案说明.md`（迁入本技能 references，改写对 `/skill-upper` 内部路径的指路）、`scripts/prepare-local.sh`、`scripts/check_landing.py`、落地方案自检脚本、`compat.env`、落成侧编号配置 `numbering.json`（成品写法、引用锚点、不可行覆盖项排除、部分落成判定）；`landing.md` 加「写落地方案」一步、编号对账传两份配置、Record deviations 指向「落成偏差」。 |
| 本仓库配套 | `plugin/hooks/skill-up-check`（读安装的 `skill-upper/compat.env`）；`checks/verify.d/65-skill-up-check.sh`（夹具与断言改到安装的 `skill-upper` 目录）；`checks/verify.d/90-test-case-design.sh`（注释里旧脚本名）；`tests/test-case-design/` 中各脚本测试随实现归属重新分配（`check_landing` 对账、`issue_ids` 发号测试随脚本迁移；`test_example.py` 不再钉 `references/评测方案/`）；`tests/prepare-local/` 引用被迁移文件与用法，迁移后同步改引用或随之迁走；`tests/numbering-manager/` 新增测试；`GLOSSARY.md`（已建，补齐对照）。 |
| 版本号 | 交付前按仓库约定抬插件版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 一致。 |
| 六份禁用词表（按新职责精简） | `SKILL.md` 的「六份里不许出现的东西」表删去落地方式相关的四个词（`skill-up`、`eval.yaml`、`case.yaml`、`graders/`），改为一条不举具体工具名的通用规则（六份通用稿不认任何落地方式：不写落地方式的名字、它自己的配置文件名、它给判据留的目录名）；保留 `WSL2`、`Docker`、`本机 Windows` 三个具体环境名（仍不查 `Decision Basis.md`）与 `LEAKED`（`references/`、`GB/T`、`TD1`～`TD4`）检查；`check_docs.py` 的 scheme 词解析下限（现 `SCHEME_WORDS_MIN=6`）与相关测试跟着改。落地方式词不再由 `test-case-design` 机械检查，也不在 `skill-upper` 侧补兜底检查；靠 `test-case-design` 自己的后续测评发现。 |
| skill-judge 收尾审查（用户定） | 开发前不挑选现状问题清单；先按本需求完成开发，开发完成后作为收尾阶段，按 `shared-skills:skill-judge` 的判据审查改动后的 `test-case-design`、`skill-upper` 与 `numbering-manager`，出问题清单（格式与严重等级按 skill-judge 报告规则）；本次新引入的问题修掉，其余交用户定。 |
| 不改动 | 不改 `skill-up` CLI 的 Go 代码；不改 `plugin/skills/test-case-design/references/技术/` 七份的领域内容；不改 `skill-upper` 的观察捕获、迁移、安装等功能内部实现；不改 `skill-judge`、`coding-workflow` 等其它技能。 |
| 技能正式内容 | `SKILL.md`、`references/`、`scripts/`、`assets/` 不得出现或指向 `README`。 |
| 技能包发布边界 | `plugin/` 下不放测试材料（`evals/`、`tests/` 等）；测试放 `tests/` 下。 |
| 约束 | 脚本只读、跨平台（Windows 与 POSIX）、纯标准库 Python；`skill-upper` 凭据规则不变（不打印、不拷贝、不打开 `~/.skill-up/credentials.yaml`，不把原始密钥写进评测 YAML 或 `.env`）。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 用 `test-case-design` 做测试设计 | 产出六份测评方案（Markdown，正文中文、文件名英文），填入用户指定目录；不出现任何工具、方案、平台相关的词与指针。 |
| 用 `skill-upper` 落成与跑测 | 读六份测评方案 → 写落地方案 → 写配置 → `skill-up validate` → 落地方案自检 → 编号对账 → 回填成品落点表 → 跑测 → 报告解读；落成偏差写进落地方案「落成偏差」一节。 |
| 跑测失败 | 独立子代理读证据，按五类给出每条失败的类别与证据；被测技能缺陷经用户同意后由独立子代理改被测技能；设计缺陷由独立子代理调用 `test-case-design` 改六份 → `skill-upper` 重新落成并从头跑三遍验收；落地方案或落成缺陷由 `skill-upper` 修配置；执行与环境错误按跑测纪律处理；不稳定按判据问题回 `test-case-design`。 |
| 通用编号管理技能被调用 | 发号打出下一组可用编号（从盘上推、不跳号、空号不回收）；校验列出重复、悬空、连号、形制问题；对账出文档 ↔ 成品双向结果（含部分落成、引用锚点）；按模板打出派生名字；`--json` 给出机读结果；退出码 0 正常、1 校验不通过、2 用法或输入错误、3 尚未落成。 |
| `skill-up-check` hook | 模型调用 `skill-up` 前读取安装的 `skill-upper/compat.env` 的 `skill_up_cli`，与当前版本比对，不符或缺声明就拦下并提示升级/安装。 |
| 两侧 README 与术语 | 两份 README 各带三句分工叙述并点名对方；`GLOSSARY.md` 的 18 个词条与两侧文档用词一致；`skill-upper` 交叉处注明中文固定叫法。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| `skill-upper` 拿到的产出目录缺某一份测评方案，或目录里没有六份 | 停下，指出缺哪一份，提示先走 `test-case-design`；不猜路径、不直接建用例。 |
| `skill-upper` 被直接要求加／改用例或把观察转回归用例 | 提示先走 `test-case-design` 补测评方案，再回来落成。 |
| 跑测出现设计缺陷 | `skill-upper` 不直接改六份测评方案；派独立子代理调用 `test-case-design` 改，改完重新落成并从头跑三遍验收。 |
| 落成后发现六份测评方案要改 | 停下回 `test-case-design` 改测评方案；不记作落成偏差。 |
| 编号技能：配置缺、路径读不到、多份配置里同一系列重复定义、前缀漏分隔符或目录名打不全 | 退出码 2，打印可直接照做的中文提示（如「是不是漏了结尾的 `-`？这次不发号」）。 |
| 编号技能：校验不合格 / 对账不一致 | 退出码 1，列出问题与位置；部分落成时「定义了却没在成品里出现」降成提示；产出里写着「还没落成」或没有落地方案时退出码 3（不是错，调用方跳过）。 |
| `check_landing.py` 退 3 或遇非 UTF-8 文件跳过 | 不是错：这一批还没落成则跳过；非 UTF-8 文件不当错误，若那正是成品则告诉用户哪份文件并请转成 UTF-8（规则迁到 `skill-upper`）。 |
| `skill-up-check` hook 读不到声明、声明格式不对、版本旧、技能目录缺 | 拦下（deny）并提示；版本旧提示升级，技能目录缺提示安装 `skill-upper`。 |
| 验收跑某遍有失败或 `ERROR` | 该批不算通过；修完新开时间戳目录从第一遍重跑三遍；调试跑不计入验收；「三遍过两遍」不当通过率。 |
| 缺少六份以外的开工输入（测试依据、风险信息、产出目录） | `test-case-design` 照旧只问缺的那几样，不编。 |
| 判据读不到（skill-judge 缺失） | 直说原因，停止核对或复查步骤，不静默跳过；技能类需求补做完成前不进 `plan.md`、不交付。 |
| 独立子代理缺输入或改动越界 | 只给规定输入（路径、证据、允许改动范围），越界不改；待问问题回到主流程问用户。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 边界与入口 | `test-case-design` 的 `SKILL.md`、`references/`、`scripts/` 不再出现 skill-up 相关用法说明与指针；六份禁用词表精简后仍生效（具体环境名与来源泄露）；`skill-upper` 的 `SKILL.md` 与 `landing.md` 点名 `shared-skills:test-case-design` 与六个固定文件名，落成遇缺份会停；Step 2／3 直达入口与观察直接转回归用例已去掉。 |
| 资产迁移 | `test-case-design` 下不再有 `references/评测方案/`、`references/harness/`、`references/实施方案规格说明.md`、`scripts/issue_ids.py`、`scripts/check_landing.py`、`compat.env`；对应内容在 `skill-upper` 就位并可运行（`prepare-local.sh` 以技能根为基准）。 |
| 通用编号管理技能 | 新技能按 skill-judge 判据创建并通过交付前复查；五项能力（配置、发号、校验、对账、派生名字）在测试上有可重复的通过用例；编号技能不内置任何业务系列、不带默认配置，配置由两份业务配置（`test-case-design` 随产出目录、`skill-upper` 技能目录）按顺序合并传入；`check_docs.py` 的编号部分与 `skill-upper` 对账走它的命令。 |
| 回灌与子代理 | `skill-upper` 与 `test-case-design` 的相应文档写明五类失败、独立子代理五处、落成偏差与设计缺陷的区分；`test-case-design` 第 6 步自检写明用独立子代理。 |
| 术语与 README | `GLOSSARY.md` 与两侧文档用词一致；两份 README 有分工段并点名对方；技能正式内容不出现或指向 `README`。 |
| 测试与检查 | 本仓库 `bash tests/run.sh test-case-design`、`bash tests/run.sh numbering-manager` 与全量 `bash tests/run.sh` 通过；迁到 skill-up 仓库的 prepare-local 测试在其 `make test-plugin` 里通过；`checks/verify.d/65-skill-up-check.sh`、`checks/verify.d/90-test-case-design.sh` 通过；两个技能包 `check_links.py` 无坏链；65 的夹具覆盖「声明在安装的 `skill-upper/compat.env`」后的 deny/allow 行为与声明格式不对的 deny。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一致并已抬升。 |
| skill-judge 收尾审查 | 开发完成后收尾阶段按 `shared-skills:skill-judge` 判据审查三个技能包，出问题清单；本次新引入的问题全部修掉并复查通过；其余问题按用户对清单的处理结果落实。 |
