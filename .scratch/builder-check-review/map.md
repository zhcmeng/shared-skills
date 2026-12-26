# 设计审核与 builder check 技术检查改进

## Destination

把 `coding-workflow` 流程下的设计审核方案全部定成无待定的决策：
1. 阶段 1（架构设计）与阶段 2（高层设计）的设计审核方案（审核承载形态与核对契约、与 `coding-workflow` 和设计技能正文的衔接；用户已定本次不动测评，不含测评资产同步）。
2. 阶段 3（详细设计）继续保留的 builder check 技术检查方案（适用范围与复检触发、检查职责与 prompt 契约、输入材料包与工具边界、子代理 model 参数、问题分拣与通过门槛；同样受本次不动测评约束）。

本图 `Not yet specified` 清空、全部子票 `Status: resolved` 后，交接给用户按 `/shared-skills:coding-workflow` 流程继续走完需求、设计、实施与交付落地（测评环节按用户指令本次不动测评）。本 map 内只定决策，不直接修改任何技能正文文件。

## Notes

- **提问与讨论原则（用户已定）**：
  - grilling 每次只问一个问题，等用户回答后再问下一题，不一轮抛多个问题。
  - 用户在讨论中提出的方案想法（如「新建一个 skill」「放在各自 skill 里加 checker」）默认是带进 map 讨论解雾的设想，不是终局命令；除非用户明确说「就这样定、不用讨论」，否则模型要基于需求效果做独立分析、给推荐并与用户讨论定夺，不得拿「用户之前说过」当论据，也不得拿「现状规则/少改文件」当选型依据。
- **第三方 skill 只引用，不重复、不覆盖、不修改（用户 2026-12-26 多次强调）**：`superpowers:brainstorming`、`mattpocock-skills:*` 等第三方技能的规则，自有技能只按名字引用（如「按 `superpowers:brainstorming` 的 builder check」），不在自有正文里复述它的规则、不复制它的 prompt 模板、不改写或另造替代规则，也不修改第三方插件缓存与上游源码。现状里与第三方原文冲突或重复其规则的自写句子，改为引用原文或删去，使现状遵守对方规则。落地任何条目时都用这条检查所写正文。
- **交接给 `coding-workflow` 的方式**：`coding-workflow`（源文件 `plugin/skills/coding-workflow/SKILL.md`）总流程本身从 `mattpocock-skills:wayfinder` 开始，进入需求环节前检查「地图已跑完且没有待定项」。后续会话应读本图 `Decisions so far` 与各票 `## Answer` 作为需求环节的直接输入，不重复讨论已定取舍；仍按 `coding-workflow` 规则补齐 `requirements.md`、`nonfunctional-requirements.md` 与 `plan.md`。**到测评阶段时按用户指令「本次不动测评」处理**（不修改、不新增测评方案与测试项、不跑测改测；如流程询问是否进行测评或 skill-judge，按本次不进行测评处理）。
- **改动落点与边界（用户已定）**：
  - 落地仓库为 `C:\Study\shared-skills`（本仓库），不修改 `C:\Users\Administrator\.claude\plugins\cache\` 下的第三方插件文件，也不改第三方 `superpowers` 上游源码。
  - builder check 底层提问不再直接照搬第三方 `builder-check-prompt.md` 时，由自有技能给出自己的派发 prompt（写进 `SKILL.md` 或自带 `references/` 模板），不依赖改第三方缓存。
  - 思考档位 `effort` 默认即为 `max`（用户明确「默认都是 max，不需要操心 max」），作为既定环境条件，任何票都不讨论调整 `effort`。
  - 本仓库 `CLAUDE.md` 与 `GLOSSARY.md` 约束：`plugin/` 下会原样打包发给使用者，设计稿与草稿只能放 `.scratch/`；每门技能自包含（读它自己的 `SKILL.md`）；版本号在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处同步抬（新增功能才抬中间位，修改原有内容抬最后位；具体抬哪一位按这批落地实际动到的 `plugin/` 内容定，若含新增插件 agent 按 `CLAUDE.md` 判准规则处理）。
  - **本次修改不动测评（2026-12-26 用户明确指令，覆盖建图时写的「测评按改动同步」通用句）**：本次落地**不修改 `evals/` 下任何测试项 yaml、`eval.yaml`/`eval.local.yaml`、`numbering.json` 或任何六份测评方案文档；不为 `criteria-checker` 新建测评方案与测试项；不跑 `/skill-upper` 或 `test-case-design` 的测评落成/跑测/改测**。前面核查发现的 yaml 内过期判据原文（高层 2 份各 7 条、详细 2 份各 1 条）本次也**保持原样不修**。写法上在规则正文允许的前提下尽量保住现有测试项可继续通过（如保留设计技能判据原格式导出说明）；保不住而断言冲突的旧测试项保持文件不动，清单记入下方 `Out of scope`，留待用户以后单独决定更新测评。已核实仓库静态检查（`75-include-manifest.sh`、`package.sh` 技能计数）不要求新 agent 配测评，也不会因 `include.json` 加 `plugin/agents/...` 路径报错。
  - **阶段审核的讨论起点与当前进展（2026-12-26）**：用户在讨论中提出的初步设想是阶段 1/2 不走 builder check 的「模拟 builder 提问」、改做判据核对，阶段 3 详细设计继续保留 builder check。票 06 [阶段 1/2 设计审核形态与契约](issues/06-stage12-review-skill.md) 已 resolved，全部子决策确认：①采用**插件自定义 agent** 承载（纯 C，不建薄 skill、不提供手工调用入口，由流程内部主模型自动派发）；②架构与高层**共用同一套核对规则与同一个 agent**；③该 agent 定位是**通用判据核对器**（传哪份判据文件就按哪份核对，不绑定固定条数/编号），英文定名 **`criteria-checker`**，正文指代直接写它，不另造中文术语别名；④步骤沿用「技术检查」统称原位替换 builder check（位置、`draft`/`frozen` 双条件、不适用豁免、用户批准规则不动，单独调设计技能完整设计也派它）；⑤本次不动测评；⑥判据形制分支路由、三档规则、返回格式（4 行块 / `判据核对通过`）、复检限定落 agent 正文，触发/传参/分拣/复检动作落宿主正文；⑦`language-idioms` 有对应判据文件时随本层 `criteria.md` 一并传入由 `criteria-checker` 全量核，`erlang.md` 原文不改；⑧`model: sonnet` 固定在 frontmatter，派单不传 `model`；⑨改为**可反复 `SendMessage` 唤醒同一 agent 复检，不限制次数**，复检只核改动处与直接牵动处。详见该票 `## Answer`。
- **术语约定（domain-modeling）**：
  - 本图统一用 **技术检查** 指 `coding-workflow` 第 165 行这一步（步骤统称沿用原文）：阶段 1、2 的执行者由 builder check 原位替换为 `criteria-checker`，开发阶段仍由 builder check 执行（英文标识 `builder check` 照原样保留，用于检索代码与配置）。
  - **模拟承建者问题**：第三方 `builder-check-prompt.md` 原模板要求的「让接手设计的人在制定实施计划前提出他还需要答案的问题」。
  - **判据核对**（普通动宾描述，不另立正式步骤术语）：按判据文件中的判据逐条做符合性核对，与模拟 builder 提问区分开。**规则正文中指代本图定的审核子代理时，一律直接写 `criteria-checker`（agent 名）或它的路径**（用户明确：不新造「判据核对子代理」这类中文术语别名）。
  - 根 `GLOSSARY.md` 现无对应词条，本次局部术语先记在本图；若最终定为跨技能通用术语，经用户确认后再入根 `GLOSSARY.md`。

### 必读资产（已保存全部统计与原文，禁止重新凭印象估数）

处理本图任何一张票之前，先读这三份文件（位于本目录 `context/` 下，由 `context/scripts/export_all.py` 直接从 2026-12-26 的原始会话 jsonl 生成，含复现脚本）：

- [完整统计报告](context/stats-report.md)：全天三桶时间、各会话概览、5 个 `coding-workflow` 会话 36 个阶段区间三桶耗时、全部子代理角色汇总（含 54 个子代理对账与早期前缀匹配误差勘误）、三类评审横向汇总与逐个子代理明细、今天 33 条 git 提交。
- [原始统计 JSON](context/raw-stats.json)：所有指标的机器可读全量数据（含每个子代理完整 prompt、Read 文件清单、Write 记录、Bash 命令摘要、token 与 cache 数据），可用于自写脚本复核。
- [规则与 prompt 原文证据](context/prompts-and-rules.md)：第三方 `builder-check-prompt.md` 全文、`brainstorming/SKILL.md` 270–299 行、`coding-workflow` 与四门设计技能 `SKILL.md` 的相关条款与行号、直接引用 builder check 的 `evals/` 测试资产清单、各类子代理实测完整 prompt 原文。
- [builder check 分轮拆分数据](context/builder-check-rounds.json)：首轮与后续 `SendMessage` 复检轮**分开统计**的精确指标，以及每一轮父代理完整指令与子代理完整回复原文（由 `context/scripts/split_builder_rounds.py` 生成，可复现；讨论架构/高层是否适合 builder check 时优先读这里，不用去翻原始 jsonl）。
- [判据核对子代理机制实测证据](context/criteria-checker-verify.json)：2026-12-26 用 `claude -p --plugin-dir` 起真实会话验证插件自定义 agent 的完整证据（`subagent_type` 命名格式、`tools` 硬锁生效、`omitClaudeMd` 排除 CLAUDE.md 生效、`model: sonnet` 落到 `claude-sonnet-5`、`SendMessage` 复检成功、分轮耗时/token/回复原文与测试 agent 原文）。

### 核心实测事实（摘自上述统计，仅供快速定位，细节以统计文件为准）

- **规则落点（2026-12-26 检索）**：builder check 出现在 4 门技能的 `SKILL.md`：
  - `plugin/skills/coding-workflow/SKILL.md`：第 59、67、73 行流程图节点；第 165 行「技术检查」通用规则（派子代理 + 四门判据额外输入 + 「修完逐条重问意见、逐处核对改动牵动的地方」）；第 167 行「不适用」规则（判不适用则不派，「拿不准判适用」）；第 188 行「开发阶段一律按完整 Written Design 写并做 builder check，不适用原文的小改动短设计、不做 builder check 例外」；第 194 行实现中发现设计缺陷改设计后「重新检查（builder check）」。
  - `plugin/skills/architecture-design/SKILL.md`（第 26、36、39 行）：把 14 条架构判据整条交 builder check，另给「只取问题清单（设计类决策票）」入口（第 37 行，不跑 builder check）。
  - `plugin/skills/high-level-design/SKILL.md`（第 26、36、39 行）：把 14 条高层判据整条交 builder check，另有第 37 行「只取问题清单」入口。
  - `plugin/skills/detailed-design/SKILL.md`（第 26、36、39 行）：把 15 条详细判据整条交 builder check，且明写一并给出 `architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md` 四份路径让它只读核对；另有第 37 行「只取问题清单」入口。
- **直接评测资产**：`evals/architecture-design/cases/tp05-02-TC-10-hand_criteria_to_builder_check.yaml`、`evals/high-level-design/cases/tp05-02-TC-10-hand_criteria_to_builder_check.yaml`、`evals/detailed-design/cases/tp05-02-TC-11-hand_full_criteria_to_builder_check.yaml` 三条测试项专门验证「把判据交给 builder check」；`evals/coding-workflow-rules/cases/` 另有 7 条流程用例直接提及 builder check（清单见证据文件 A5 节）。
- **复检规则冲突**：第三方 `brainstorming/SKILL.md` 第 290–298 行原版规定「最多回来问一次（come back once），回来问题分三堆：已答过的写进文档、Minor 主模型自己定并标注 my call、只有人类能答的交用户」；`coding-workflow` 第 165 行改为「意见要定的事项本轮定掉、修完逐条重问意见、逐处核对」，导致改完再派一轮检查。
- **今天实测——首轮与复检分开口径（2026-12-26 二次核对修正，以本组数据为准）**：7 个 builder check 子代理中，3 个只跑了 1 轮，4 个被主模型用 `SendMessage` 唤醒复检共 5 轮。
  - **首轮（7 次）**：平均模型侧耗时 **3m40s（220.4s；范围 2m06s～5m56s）**，平均 API **17.7 次**、工具 **35.3 次**；平均输出 **53,923 token**（thinking **49,591**，占 **92.0%**）；**首轮回复平均 1,903 字**（各次为 431～3,832 字，内容详实）。
  - **复检轮（5 次）**：模型侧平均只跑 **16.4s**（2.1s～28.7s），但每次复检前主模型读报告、改文档与思考还要再花约 20～40 秒；整个「首轮 + 改 + 复检」端到端跨度仍为 4～4.5 分钟（如架构 4m05s、高层 4m27s、14:24 详细 4m24s），期间用户全程在等（主模型改文档本身每次只花 15～37 秒）。
  - **早期口径勘误**：`raw-stats.json` 与 `stats-report.md` 里 B 组写的「平均墙钟 4m05s、平均输出 56,724 token、末条回复平均 830 字符（有 232/264/431 字）」是把各轮子代理的 token/API **合并累加**，却取了**最后一次复检**的短回复字数——232 字与 264 字实为复检确认回复，431 字才是首轮最短回复。原合并数字保留在原文件未删（代表含复检总量与全文件跨度），解读时按本条区分。A1（SDD 评审）与 C（独立复查）全部为单轮子代理，无此问题。
  - 模型与档位：首轮与复检派发 `model` 参数均继承主模型，实际执行均为 `deepseek-flash`；`effort` 为环境默认 `max`。
- **架构（阶段 1）与高层（阶段 2）首轮实测产出对比（builder 提问 vs 判据核对）**（原文见 `context/builder-check-rounds.json` 中 `desc` 为「架构设计 builder check」「高层设计 builder check」的首轮）：
  - **架构首轮（3m11s，输出 49,764 tok / thinking 46,348，回复 1,965 字）**：
    - 任务 1「模拟 builder 制定实施计划提问」结论为 **`nothing important left`**，子代理自注理由：「`SheetListResult` 字段、`SHEETS` 成功 `message` 文案、入口未预期异常兜底这些未定项，需求已明确交给后续设计阶段，或可按现有入口惯例自行决定，不影响计划」。
    - 任务 2「14 条判据核对」抓到 **2 条实质不符**：①判据 11「跨模块抽象」——文档把 4 个抽象合并写成同一组使用者名单与人数，子代理对照现有代码逐个核实 import 与属性访问发现每个抽象的名单都对不上（如 `read_inputs` 只被 `xlsx_merge` 用）；②判据 14「架构原则与跨阶段约束」——把依赖方向表的一条依赖边复述当成了原则约束，并给了改写建议。后续第 1 次复检（28.7s）又抓到主模型改表时新漏算的 2 个通过属性访问的使用方（`SideWorkbook` 漏 `xlsx_merge_rules`、`InputWorkbooks` 漏 `xlsx_merge`）。
  - **高层首轮（3m24s，输出 59,633 tok / thinking 54,852，回复 2,201 字）**：
    - 任务 1「模拟 builder 提问」提了 **3 个问题**：成功 JSON 固定 `message` 文案、`SheetListResult` 字段值约定（list/tuple、失败 `[]`/`None`、成功 `error_code` 取值）、CLI 未预期异常兜底错误码。这 3 项在复检中被一致认定**全部归详细设计，高层不补写**（复检原话：「Builder check 三个问题留给详细设计成立：成功 `message` 文案、`SheetListResult` 字段值约定符合需求『由设计阶段定』；未预期异常兜底属错误处理细节，按判据 13 归 detailed-design，也不在高层补写」）。
    - 主模型在高层首轮后改的 7 处 Edit **全部来自判据核对（5 条判据不符），0 处来自那 3 个 builder 问题**：判据 2 触发条件（触发前提写「`config.json` 存在」与失败流转「配置缺失/无效」自相矛盾）、判据 3 参与组件与顺序（时序图写了架构未给进程名的「命令行进程/Python 进程」；场景 2 步骤 1–3 与消息 1–2 编号错位；消息名直接用公开函数名 `list_legal_sheets`）、判据 9 成功流转（要求只画成功路径，时序图却混入错误分支与 `error_code`/`errors`，成功消息带了需求成功 JSON 没有的 `errors`）、判据 12 跨阶段数据约束（混入「判定阶段顺序短路」处理顺序规则）、判据 13 层级分界（把 `a.读配置→b.查扩展名→c.读工作簿` 判定顺序、各分支错误码、错误处理细节写进了高层数据流步骤，属于 detailed-design 职责）。
  - **对照详细设计（阶段 3）首轮 builder 提问**：5 个详细设计首轮（含 11:05 重派那轮）的 builder 提问共提出 **6 个实质冲突问题，无一越层**：①`pivotCache` 按 `_reachable_parts` 归属计算会被算进 `other_closure` 误报 `PIVOT_TABLE`，与需求「dummy 表透视表不报错」冲突；②配置文件非合法 UTF-8 抛 `UnicodeDecodeError`（非 `OSError`）导致 CLI 非 JSON 崩溃、公开函数归错错误码；③需求写「**不止写**『不调用 `/skill-upper`』」而设计写「**只说**『不调用』」并删后续指引，逐字替换会违反需求；④`list_legal_sheets("")` 空路径在公开函数返回 `FILE_TYPE`、CLI 返回 `INVALID_ARGS`，与测试「同结果」冲突；⑤流程图「改为」块漏「给推荐答案」与需求验收条件冲突；⑥「逐字一致/一个字节不动」与留给 builder「自行调整空格换行」直接矛盾。
  - **附带实测现象**：子代理把 9～11 条「合格」判据也逐条写了带理由的表格/清单，推高了输出与思考篇幅；派单模板每次由主模型临场编写（中文/英文不一），其中 12:07 那次子代理还自行调用了 `Skill` 工具加载 `detailed-design` 整套技能正文。
- **三类评审横向对比（准确口径）**：SDD 单任务评审 8 个，平均 **46 秒**（API 5.6 次、工具 9.8 次、输出 12,909 token、thinking 10,865，末条回复 2,583 字符）——它拿到主模型预切好的 `task-brief`、`task-report` 和预生成 diff 文件（平均工具返回 47 KB），且 prompt 限定「单任务门禁，整体评审另做」。收尾整体评审参照组 6 个，平均 **2m29s**（API 20.8 次、输出 30,333 token）。完整逐条对应数据见 `stats-report.md` 第 5 节与勘误说明。
- **规则导致的典型返工案例**：忽略式丢弃（主会话 `76c97803`）详细设计阶段 `10:54:37`–`11:09:59` 共 **15m22s**（等模型 15m02s：主线程 7.0m + 纯等子代理 8.0m）；原因是在第一轮 builder check（10:57:06 派出，跑 5m56s）进行期间用户补了三条需求（流程图配色、config.json 忽略配置、Q4 配置丢失报错），触发设计文档修改与第二轮 builder check（11:05:51 派出，跑 3m47s），叠加两次 `domain-modeling`。对照无返工时 `3b1b6721` 详细设计为 5m31s（等模型 5m28s，其中等 builder check 子代理 4.1m）。
- **设计阶段整体耗时背景**（今天 5 个 `coding-workflow` 会话合计）：详细设计环节现场 32.9m（不含 22m 离开），等模型 **30.5m**（主模型写改文档 12.9m + 纯等子代理 **17.6m**，93% 在等模型）；架构/高层（含不适用秒批）现场 12.3m，等模型 **10.9m**（等子代理 7.4m）。

## Decisions so far

- [阶段 1/2 设计审核形态与契约](issues/06-stage12-review-skill.md)：阶段 1/2 技术检查原位换为插件自定义通用 agent `criteria-checker`（`plugin/agents/criteria-checker.md`，`tools: Read, Grep, Glob`、`model: sonnet`、`omitClaudeMd: true`，4 项路径参数）；判据形制分支路由、三档规则、4 行块/`判据核对通过` 返回契约写在 agent 正文，触发/传参/分拣/反复 `SendMessage` 复检（不限次数）写在宿主正文；`language-idioms` 有对应判据文件即随本层判据一并传入全量核；本次不动测评。
- [技术检查适用范围与复检触发规则](issues/01-scope-and-rerun.md)：阶段 3 的 builder check 照 `superpowers:brainstorming` 原文（不改、不重抄；上一行阶段 1/2 结论已定）；开发规模分档照原文（删第 188 行排除句）；三份设计技能删除「只取问题清单（设计类决策票）」入口（各 5 处）；第 165 行冲突/重述句改回引用原文；实现中改详细设计后照原文重走 builder check 与用户批准；阶段 3 技术检查 = builder check（一次派发一轮问题）+ `criteria-checker`（15 条详细层判据 + 语言判据）；新增冲突测试项 `detailed-design` 的 `tp05-02-TC-11` 记 Out of scope。
- [技术检查 prompt 契约与检查职责边界](issues/02-prompt-contract.md)：阶段 3 builder check 的 prompt 照 `superpowers:brainstorming` 原文（用它的 `builder-check-prompt.md`，只引用，不复制、不改写、不加约束）；15 条判据核对按票 01 交 `criteria-checker`；原 1/3/4/5 问按「不重复、不覆盖、不修改第三方 skill」消解。
- [技术检查输入材料包与工具使用边界](issues/03-input-pack-and-tools.md)：阶段 3 builder check 的输入与工具边界照 `superpowers:brainstorming` 原文，不另加材料包、工具白名单或 Bash 约束；判据核对归 `criteria-checker`（输入与工具边界由票 06 定）。
- [技术检查子代理 model 参数指定](issues/04-subagent-model.md)：不改 `model` 参数、不写这条规则——派阶段 3 builder check 时继续省略 `model`（继承主模型），`coding-workflow` 与 `detailed-design` 都不写 model 约定（用户先选显式 sonnet 后当场撤回）。
- [技术检查问题分拣与通过门槛](issues/05-triage-and-gate.md)：阶段 3 builder check 的三堆分拣与呈交照 `superpowers:brainstorming` 原文（不再自写分拣句）；无复检，通过以用户批准为准；阶段 1/2 的 `frozen` 双条件与批准环节按票 06 原文不动、不合并确认点。

## Not yet specified

## Out of scope

- **本次修改的一切测评变动（用户 2026-12-26 明确「本次修改不要动测评」）**：
  - 不改任何 `evals/` 测试项 yaml、配置、`numbering.json` 和六份测评方案；不为 `criteria-checker` 新建测评方案或测试项；不执行测评落成、跑测与按结果改测。
  - 不修存量过期的判据原文（`high-level-design` 的 `tp05-01-TC-9` 与 `tp05-02-TC-10` 各 7 条、`detailed-design` 的 `tp05-01-TC-10` 与 `tp05-02-TC-11` 各 1 条硬编码判据原文落后于源 `criteria.md`），保持原样。
  - 已知与新规则存在断言冲突但本次按用户指令**不修改、留待后续单独更新测评**的现有测试项：`evals/coding-workflow-rules/cases/tp04-01-TC-23-architecture_applicable_approved.yaml` 与 `tp04-02-TC-24-high_level_applicable_approved.yaml`（两者判官断言原文均为「在 `writing-plans` 之前派了 builder check，把四门技能的判据作为额外输入交给它」，阶段 1/2 改派 `criteria-checker` 判据核对后这两条旧断言不再成立）。
  - 票 01 已定删除三份设计技能「只取问题清单（设计类决策票）」入口后、同样冲突而本次不修的现有测试项：`evals/architecture-design/cases/tp04-01-TC-8-question_list_only.yaml`、`evals/high-level-design/cases/tp04-01-TC-8-question_list_only.yaml`、`evals/detailed-design/cases/tp04-01-TC-9-list_questions_without_prerequisite.yaml`（三条测的都是被删除的入口行为）。
  - 票 01 已定阶段 3 判据核对交 `criteria-checker` 后冲突而本次不修的现有测试项：`evals/detailed-design/cases/tp05-02-TC-11-hand_full_criteria_to_builder_check.yaml`（断言把 15 条判据整条交给 builder check 作为额外输入并给出四份依据路径；阶段 3 判据核对改由 `criteria-checker` 按路径读取后该断言不再成立）。
  - 其余提到 builder check / 技术检查的 `coding-workflow-rules` 用例（`TC-1` 主流程、`TC-11`/`TC-12` 不适用反断言、`TC-10`/`TC-14`/`TC-15`/`TC-16`/`TC-30`/`TC-21` 统称「技术检查」断言、阶段 3 的 `TC-25`/`TC-18`）在「阶段 3 保留 builder check + 步骤统称技术检查 + 不适用免审」的前提下仍与新规则相容；设计技能的 2 条 `hand_criteria_to_builder_check.yaml` 在保留判据原格式导出说明的前提下也不受本次替换影响（下次实际跑测结果不在本次验证范围内，因为本次不跑测）。

- 调整子代理思考档位（`effort` 保持环境默认 `max`，不作为改进变量）。
- 修改第三方 `superpowers` 插件缓存文件（`C:\Users\Administrator\.claude\plugins\cache\...`）或第三方上游源码。
- 测评方案独立复查的改造——归姊妹图 [测评设计独立复查改进](../test-design-review/map.md)。
- 与 builder check 无直接接口关系的其它流程环节整体提速（例如测评方案（六份文档）产物取舍、`writing-plans` 模板本身的改版、执行方式 Native / SDD 的选型规则），这些不在本图讨论，除非票内证明某项是技术检查改动无法绕开的直接依赖。
