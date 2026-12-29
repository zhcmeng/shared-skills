# 测评方案独立复查改进

## Destination

把 `test-case-design` 第 6 步「独立复查」（用户原话「测评设计独立复查」）的检查类别归属、子代理 model 参数、机械对账与脚本核对剥离方式、输入材料包与审查范围、产出契约与改后流程全部定成无待定的决策。本图 `Not yet specified` 清空、全部子票 `Status: resolved` 后，交接给用户按 `/shared-skills:coding-workflow` 流程继续走完需求、设计、实施、测评与交付落地。本 map 内只定决策，不直接修改任何技能正文文件。

## Notes

- **术语与范围对齐（遵循根 `GLOSSARY.md`）**：
  - 本图统一用 **独立复查** 指 `plugin/skills/test-case-design/SKILL.md` 第 6 步（第 111–123 行）交给独立子代理做的那一步复查，即用户所说的「测评设计独立复查」。
  - 六份通用测试设计文档（测试模型、测试用例、测试规程、测试数据、测试环境、决策依据）合称 **测评方案**（根 `GLOSSARY.md` 规定 Avoid「六份设计文档」「六份产出」；引用今日实测 prompt 原文时保留原字样并加引号）。
  - 测试覆盖项（TCOV）、测试用例（TC）、测试规程（TP）、测试数据项（DATA）、测试环境项（ENV）、判据、判官、被测、测试项、测试设计均按根 `GLOSSARY.md` 用法；决策依据条目编号前缀为 `DEC-`。
  - 第 6 步「三类 / 四段」口径说明：第 115 行写「判据逐条、输入指代、无关动作这三类」，同时写「下面四段」，第 117、119、121、123 行展开为四段正文（「判据逐条」类拆成第 117、119 两段）。本图统一写「三类口径（四段正文）」。
  - 处理 grilling 票时按 wayfinder 规则调用 `grilling` 与 `domain-modeling`；若某术语最终定为跨技能通用词再考虑写根 `GLOSSARY.md`，本图先不擅自改根 `GLOSSARY.md`。
- **提问与讨论原则（用户已定）**：grilling 每次只问一个问题，等用户回答后再问下一题；用户提出的方案想法默认是带进 map 讨论的设想，除非用户明确说已定案不用讨论，模型须基于需求效果独立分析给推荐，不拿「用户之前说过」或「现状省事」当选型依据。
- **交接给 `coding-workflow` 的方式**：后续会话读本图 `Decisions so far` 与各票 `## Answer` 作为需求环节直接输入，不重复取舍已定事项；仍按 `coding-workflow` 规则补齐 `requirements.md`、`nonfunctional-requirements.md`、`plan.md` 与后续阶段。
- **改动落点与既定边界（用户已定）**：
  - 只改自有仓库 `C:\Study\shared-skills` 下的资产（主要是 `plugin/skills/test-case-design/`，及票 03 若决定复用/改动配置时涉及的 `numbering.json` 或主流程调用方式），不改 `C:\Users\Administrator\.claude\plugins\cache\` 下任何缓存副本，不改第三方 `superpowers` 插件源码，不改历史跑测产物 `evals/**/runs/`。
  - 思考档位 `effort` 默认即为 `max`（用户明确「默认都是 max，不需要操心 max」），作为既定环境边界，任何票都不讨论调整 `effort`。
  - 本仓库 `CLAUDE.md` 硬约束：主工作目录始终停在 `main` 分支（要开分支另开 `git worktree`）；`plugin/` 下文件会打包分发，草稿/设计稿/临时文件只放 `.scratch/`；技能自包含（`test-case-design/SKILL.md` 自己要写清它执行时要遵守的规则，不能只写在 `coding-workflow` 里就算完）；修改原有内容后版本号最后一位在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处同步抬（新增功能抬中间位）；每门技能对应的 `evals/<技能>/` 测评方案与测试项、以及 `tests/test-case-design/` 脚本单测按实际改动同步；推送前跑 `bash checks/verify.sh`。

- **姊妹图 builder-check-review 已落地（2026-12-26～27，提交 `b96fd7d`、`617bb21`，产物在 `.scratch/builder-check-review/` 与 `.scratch/criteria-checker-code-check/`）与本图可复用的先例**：
  - 落地物：插件自定义 agent `plugin/agents/criteria-checker.md`（frontmatter `tools: Read, Grep, Glob`、`model: sonnet`、`omitClaudeMd: true`，宿主以 `subagent_type: "shared-skills:criteria-checker"` 派发，派单消息只给路径参数）、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`（派单、不符合项分拣、判据导出）；`coding-workflow` 阶段 1/2 技术检查改用 `criteria-checker`，开发阶段 builder check 照 `superpowers:brainstorming` 原文并按规模分档；三份设计技能删「只取问题清单」入口、判据核对改交 `criteria-checker`；`include.json` 加 `plugin/agents/criteria-checker.md`；版本 1.46.7 → 1.46.9。后来那张小图把第 4 项输入改为「核对资料目录」并移除了复检。
  - 已实测的机制事实（`.scratch/builder-check-review/context/criteria-checker-verify.json`）：插件自定义 agent 可按 `subagent_type: "shared-skills:<name>"` 派发；frontmatter `tools` 硬锁生效（Bash 不在可调工具列表里、无法调用）；`omitClaudeMd: true` 生效（子代理读不到项目 CLAUDE.md 与用户规则）；`model: sonnet` 固定在 frontmatter，调用方不传 `model` 时实跑 `claude-sonnet-5`（`CLAUDE_CODE_SUBAGENT_MODEL=haiku` 未影响）。别名到后端的映射因机器的代理路由而异。
  - 可复用的思路：①把检查执行体做成插件自定义 agent，能力与调用分开——判定规则与返回格式落 agent 正文，触发、传参、分拣、改后动作落宿主正文；②固定输出契约并写禁令（不写核对过程、不复述判据原文、不大段摘抄、不逐条给合格项写理由、不加合格总结）；③检查子代理只派一次、不复检，不符合项由主模型逐条核实、不盲改，误报或越层不改并交代依据，能按判据和依据定的事项本轮定掉，再交用户批准；④那次用户明确「本次修改不要动测评」。
  - 本图因此新增票 [独立复查的承载形态](issues/07-reviewer-agent-form.md)，票 02（model 参数）、04（工具边界）、05（输出契约与改后流程）改为等它定案；三张票正文已各补一段先例事实。

### 必读资产（全部统计、原文与脚本已保存在本目录 `context/` 下）

- [完整统计报告](context/stats-report.md)：全天三桶时间、各会话概览、5 个 `coding-workflow` 会话 36 个阶段区间明细、全部子代理角色汇总（含 54 个子代理全量对账与早期前缀匹配误差勘误）、四类评审横向汇总与逐个子代理明细。
- [原始统计 JSON](context/raw-stats.json)：机器可读全量数据（每个子代理完整 prompt、Read 文件列表、Write 记录、Bash 命令样本、token/cache/耗时明细），供写脚本复核。
- [规则与 prompt 原文证据](context/prompts-and-rules.md)：B 节为 `test-case-design/SKILL.md` 第 57 行与第 111–127 行原文、根 `GLOSSARY.md` 说明；C 节为 `C_测评方案独立复查` 三份完整实测派发 prompt 原文（第 1748 行起，样本 1 对应 09:19:50、样本 2 对应 11:53:12、样本 3 对应 14:52:12），A 节另含 SDD 评审与 builder check 对照数据与 prompt。
- [独立复查相关测评资产与脚本落点补充清单](context/eval-assets.md)：手工核查写入（不会被 `export_all.py` 覆盖），列出 `numbering.json` 配置、直接锁定第 6 步独立复查的 `TCOV-11`、`TCOV-37`～`TCOV-43`、`TCOV-92` 与 `DEC-3/4/11/17/20` 承诺、`cases/*.yaml` 检索结果（0 个 yaml 直接断言「独立子代理」，13 个 yaml 断言「`check_docs.py` 零报错」）及单测路径。
- [脚本核对能力调研详情](context/research-06-script-coverage.md)：票 [test-case-design 现有脚本核对能力盘点](issues/06-script-coverage-research.md) 的完整调研落盘（栏 A 已覆盖 / 栏 B 可纯脚本化 / 栏 C 须模型判断，附源码行号）。
- 复现脚本：`context/scripts/export_all.py`（及 `compare_reviewers.py`、`inspect_c_bash.py`、`by_stage.py`）。

### 核心实测事实（数据均从 `raw-stats.json` 重新逐项核对，精确到实例）

- **环节耗时背景**：今天 5 个 `coding-workflow` 会话中，测评设计（`test-case-design`）环节现场合计约 **56.0 分钟**，其中主模型写改测评方案约 **32.6m**、纯等独立复查子代理约 **23.3m**（主线程停着等的去重时长；见 `stats-report.md` 第 3 节）。今天共 3 次独立复查子代理派发，3 个自身墙钟合计 **23m38s**（与上面 23.3m 接近，差异来自桶去重口径与边界取整）。
- **独立复查（C 组，3 个）汇总均值**：平均墙钟 **472.5s（约 7m53s，中位 7m15s）**；平均 API 请求 **58.3 次**（范围 18~94），API 生成累计平均 7m32s、占墙钟 **95.5%**；平均输出 **106,175 token**，其中 thinking **86,906（80.8%）**、非思考估算约 **19,269**；末条回复给主模型的文本平均 **8,144 字符**；平均工具调用 **73.3 次**（Read **20.7**、Bash **49.7**，另有 Grep/Write），去重 Read 文件平均 **12.7 个**，工具返回内容平均 **329 KB**；上下文缓存中位均值 **190,460 token**（峰值均值 **289,280**，单实例峰值最高 **334,336**）；生成速率约 **235 tok/s**（与 builder check 的 250、SDD 评审的 280 属同一量级）。
- **三个实例精确对账（时长、`model` 参数、单次行为一一对应）**：
  1. **09:19:50～09:26:39，6m49s（409.5s）**：派单 `model` 未传（`None`），实跑 `deepseek-flash`；API **63 次**（生成累计 6m12s，单次 API 中位 2.4s / 最大 34s）；工具 74 次（Read 18 / Bash 56）；输出 99,006 tok（thinking 78,005）；末条回复 **6,796 字**；Write 0；cache 中位/峰值 234k/328k；工具返回 420KB。prompt 为「按以下四段逐条检查……此外请重点核对（预期与 requirements/现有实现/DATA 一致、新增 TC 落点、旧口径残留）」「只做复查，不要修改任何文件」。Bash 中多次用 `python` + `subprocess` 实际运行被测 `xlsx_merge.py` 验证空表/大小写行为，跑 `git diff HEAD` 看改动、`grep` 查旧口径残留。
  2. **11:53:12～12:02:45，9m33s（573.5s，三次中最慢）**：派单 `model: "sonnet"`，实跑 `claude-sonnet-5`；API **94 次**（生成累计 9m15s，单次中位 2.1s / 最大 57s）；工具 **99 次**（Read 21 / Bash 69 / Grep 8 / Write 1）；输出 **138,462 tok**（thinking **120,670**）；末条回复仅 **505 字**（另用 Write 把清单写进 `C:\Study\work\.tmp\xlsx-merge-review-3.2\findings.md`，4,594 字）；cache 中位/峰值 200k/334k；工具返回 327KB。prompt 明写「要查的问题分四类……另加两类检查：5. 依据核对、6. 跨文档一致性」并要求写 `findings.md` 文件、回复只给摘要。Bash 含 `git diff` 多份文档、`find` 搜技能安装目录本身、十几段临时 `python` 正则对账脚本。
  3. **14:52:12～14:59:27，7m15s（434.7s）**：派单 `model` 未传（`None`），实跑 `deepseek-flash`；API **18 次**（生成累计 7m10s，占墙钟 **98.9%**；单次 API 中位 9.4s / 最大 **107s**，平均每轮输出约 4,500 tok）；工具 47 次（Read 23 / Bash 24）；输出 81,057 tok（thinking 62,043）；末条回复 **17,131 字**（三次中最长）；Write 0；cache 中位/峰值 136k/204k；工具返回 241KB。prompt 为「四类问题（外加第四类本轮跨文档一致性核对）」且要求「若某类查完没问题，也明确写该类未发现问题并说明你抽查/全查的范围」。开头虽写「不要执行被测程序产生文件」，但紧接着允许「如需临时验证脚本，放 `.tmp/tcd-review/` 下、用完删除该目录」，子代理据此建临时目录用 openpyxl 构造 zip 内嵌图表测试、`rm -rf` 清理，还去 `site-packages` grep `openpyxl` 源码查图表工作表行为。
- **慢因结论（与 SDD 单任务评审对照）**：SDD 单任务评审（8 个）平均 **46s**（API 5.6 次、工具 9.8 次、输出 12,909 tok、cache 中位 54k、工具返回 47KB），快在「主模型预切 `task-brief`/`task-report`/diff 文件 + 明确单任务门禁 + 窄输出契约」。独立复查慢在四条叠加：①范围与对账清单开放，子代理自己做变更定位（`git diff`）与十几轮正则对账；②输入未预加工，自读测评方案、需求、设计、README、源码乃至第三方库源码，上下文涨到 13.6～23.4 万 cache；③非思考正文产出与思考量双高（平均 10.6 万输出 tok），部分轮次单轮生成极长（单次 API 最长 107s）；④「先跑源码实测验证依据」倾向带来大量 Bash 与子进程调用。注意**换 `sonnet` 并没有让它变快**（唯一 `sonnet` 实例 9m33s 最慢，因为它跑了 94 轮、14.6 万级输出），因此本图重点在收敛任务边界、机械项脚本化与输入/输出契约，而不是把希望寄托在换模型名上。
- **规则原文与实测偏差**：`SKILL.md` 第 115 行只要求传「六份测评方案的路径与下面四段要查的问题」、返回「问题清单（哪份文档、哪一条、为什么）」；没有「依据核对」「跨文档一致性」这两类新增检查项，没有严重度分级与「建议改法」字段要求，没有「该类没问题要汇报抽查范围」要求，也没有写 `findings.md` 的要求。三次实测主模型每次派单都自行扩写了这些要求，且三次的产出契约互不相同。

## Decisions so far

- [test-case-design 现有脚本核对能力盘点](issues/06-script-coverage-research.md)：查明 `check_docs.py` 与 `numbering.py` 已覆盖禁用词、英文名基本形制、编号悬空、DEC 连号、覆盖率表内 N/T 算式与对应表编号存在性等（今天子代理大量重复手工核对）；非 BMP/FE0F、脚本批目录名等未查，且存在 `mentioned` 漏排误判等 5 个实测漏洞；「旧条目删改报错」只是编号集合近似保护；四段正文的候选行可机械预筛后交子代理只审候选（完整源码证据见 [调研报告](context/research-06-script-coverage.md)）。
- [独立复查的承载形态](issues/07-reviewer-agent-form.md)：复用现有 `criteria-checker`；四段复查正文改写为 `test-case-design/references/review-criteria.md` 判据文件（唯一来源，`SKILL.md` 第 117–123 行删去），第 6 步派 `criteria-checker` 传入六份测评方案路径与判据文件；返回沿用 4 行块与 `判据核对通过`；`criteria-checker.md` 只泛化输入参数第 1、2 项措辞。
- [子代理只允许部分 Bash 命令的机制](issues/08-subagent-bash-restriction.md)：`tools` 不支持命令级 Bash 限定（实测 `Bash(git diff:*)` 仍可任意 Bash）；settings 的 permissions 规则能按命令匹配但整个会话生效、不能按 agent 区分；只有插件 `hooks/hooks.json` 的 PreToolUse 脚本能按 `agent_type` + 命令拦截（本机 2.1.358 实测）。用户已定不给子代理 Bash，结论存档。
- [独立复查的检查类别归属](issues/01-review-categories.md)：三类口径（四段正文）全量保留并迁入 `references/review-criteria.md`；独立复查子代理（`criteria-checker`、无 Bash）新增负责依据核对（只读源码、不执行被测程序）、两类语义一致性（限定本次变更条目）、覆盖率独立重算；纯机械对账与旧口径残留扫描归脚本（旧口径关键词主流程给、主流程调脚本）；主流程第 6 步前提交一次并用 `git diff` 生成变更条目清单与 diff 文本作输入；覆盖率由子代理算好、主流程写入、不再自检。
- [独立复查子代理 model 参数指定](issues/02-subagent-model.md)：照 `criteria-checker` 先例——派单不传 `model`（frontmatter `model: sonnet` 固定，本机实跑 `claude-sonnet-5`），用户当次明确指定别的模型时才显式传 `model` 覆盖；写进 `test-case-design/SKILL.md` 第 6 步并注明别名映射随机器而异。
- [机械对账与脚本核对剥离方案](issues/03-script-automation.md)：栏 A 直接跑 `check_docs.py`；栏 B 20 项全脚本化——13 项硬检查 + 2 项窄检查并入 `check_docs.py` 默认检查，5 项候选预筛（外加上 C10/C2/C8 预筛）、旧口径残留扫描（主流程给关键词）、变更条目清单与 diff 提取走新增独立只读脚本；流程串行（第 4/5 步改完 → 机械核对到零错 → 旧口径扫描 → 变更材料 → 预筛 → 派 `criteria-checker`），改后必须再跑机械核对；测试归测评阶段。
- [独立复查输入包与审查范围](issues/04-input-pack-scope.md)：增量范围＝`git diff` 命中的变更条目 + 机械提取的直接引用旧条目（新旧矛盾只在核查时顺带发现才报；首轮全量派 1 个 `criteria-checker` 查六份）；输入包 8 项（六份路径、`review-criteria.md`、文档模板与覆盖率完成准则路径、测试依据、被测源码、变更条目清单+diff 文本+引用旧条目编号、预筛候选清单、机械项边界+`--rules` 输出文件）；工具 `Read`/`Grep`/`Glob` 硬锁；派单模板 5 条防发散硬边界。
- [独立复查产出契约与改后流程](issues/05-output-and-rerun.md)：沿用 `criteria-checker` 4 行块与 `判据核对通过`（无严重度，改法要点即建议改法）；`criteria-checker.md` 加通用规则「判据文件要求计算结果段时附末尾」，`review-criteria.md` 定覆盖率重算条目与结果段格式；直接回复不写文件；逐条核实不盲改、误报不记 DEC；改后重跑 `check_docs.py`，触覆盖关系或改增 TC 超 10 条时条件复检（至多一次）；第 6→7 步不停顿，`coding-workflow` 测评阶段的「用户确认设计文档」停顿点也取消。

## Not yet specified

（无）

## Out of scope

- 新旧规则对照试跑（prototype）的样本与判据：用存量测评方案目录做「旧规则派单 vs 新规则派单」的对照试跑，比较耗时、token、轮次与真实问题检出是否倒退——用户定划出本图范围，归后续 `coding-workflow` 测评阶段做效果验证，不立 `prototype` 票。
- 改动后自身测评方案（`evals/test-case-design/`）的同步：`TCOV-11`、`TCOV-37`～`TCOV-43`、`TCOV-92` 与相关 `TC` 的改写、新增 `cases/*.yaml` 回归测试项与自评回归——用户定「归测评阶段，现在不判断」，由后续 `coding-workflow` 测评阶段处理。
- 脚本改动的测试资产同步（`tests/` 单测、`evals/test-case-design/cases/*.yaml`、存量 `numbering.json` 拷贝等）：用户定「测试走测评阶段，现在不做决定」，本图不判断。
- 调整思考档位（`effort` 保持环境默认 `max`，不作为改进变量）。
- 取消测评方案（六份文档）或减少其份数、改变六份文档的产物形态（本图只改第 6 步独立复查的做法，不改出六份测评方案这一产物本身）。
- 取消或放宽 `coding-workflow` 测评阶段本身（包括「非技能测试项不设测评阶段」「非技能测试项不强制六份测评方案」等上游流程取舍，涉及 `coding-workflow/SKILL.md` 测评分流条款的改动均不在本图范围）。（2026-12-28 例外：用户定取消测评阶段「用户确认设计文档」停顿点，见票 [独立复查产出契约与改后流程](issues/05-output-and-rerun.md)。）
- 修改第三方插件缓存（`C:\Users\Administrator\.claude\plugins\cache\...`）、第三方 `superpowers` 源码，以及修改 `evals/**/runs/` 下已归档的历史跑测产物。
- 设计阶段审核（builder check 技术检查与阶段 1/2 独立审核）的改进——归姊妹图 [设计审核与 builder check 技术检查改进](../builder-check-review/map.md)。
