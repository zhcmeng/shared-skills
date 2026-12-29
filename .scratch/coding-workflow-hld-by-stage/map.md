# 地图：coding-workflow 高层设计按阶段给出

## Destination

定下 `coding-workflow` 高层设计「按阶段给出」的全部关键取舍：是否改、按什么单位与什么时点分批给、每批产出什么高层设计内容、与现有全局 `high-level-design.md` 及阶段 1、2 的关系、跨场景共用部分怎么管、后续改动影响前面已写内容时怎么处理、判据、状态、检查与要改哪些技能文件。

终点是决策集（2026-12-28 建图时用户选 A）：本图只出决策，不改技能正文；所有票 resolved、`Not yet specified` 清空后，回 `shared-skills:coding-workflow` 需求环节（写 `requirements.md` 与 `nonfunctional-requirements.md`，把本图与票的 Answer 作为已定决策输入）继续走后续设计与实施。

## Notes

- **用户原始诉求（2026-12-28）**：「@plugin/skills/coding-workflow\ 中的高层设计，是否可以按阶段给出，现在一次性给出太庞大，而且经常出现后面的改动影响前面的设计导致高层设计返工、修正的情况」。
- **流程与提问约定**：
  - 本图建在 `shared-skills:coding-workflow` 流程的 wayfinder 阶段内。wayfinder 阶段由用户输入 `/mattpocock-skills:wayfinder` 推进；提问每次只问一个问题、等回答再问下一个、每题给推荐答案（`grilling` 要求一轮问完 frontier 时，在本流程里拆开逐题问）。一次会话只解决一个非 research 类型的票。
  - 语言与格式：思考和回答用中文；正文不用 emoji、不用非 BMP 字符与变体选择符 U+FE0F；行文平白，不用比喻说法。git 提交信息不加任何 AI 署名（`Co-Authored-By` 等一律不写）；主工作目录保持 `main`。
- **当前状态与接续方法（换机器新会话从这里看）**：
  - 进度（截至 2026-12-29）：
    1. 终点已定（问题 1，用户选 A，见 `Destination`）。
    2. 已派子代理做完 `xlsx-merge-compare` 实例盘点，回答了问题 2（痛点来源与返工机制，摘要见下）。
    3. `issues/01-change-scope.md` 已 resolved（2026-12-29）：用户明确要的是效果、不考虑修改成本，允许按需改 `coding-workflow`、`high-level-design`、`detailed-design` 及必须同步的文件，不按改动面设限（见 `Decisions so far`）。
    4. `issues/02-hld-depth-and-shared.md` 已 resolved（2026-12-29 用户采纳推荐）；同日用户追问收紧：高层连少量识别字段（消息核心参数、持久化关键字段）也不写，高层全文不出现字段名（见 `Decisions so far`）。
    5. `issues/03-hld-staging-shape.md` 已 resolved（2026-12-29 用户采纳推荐；第 3 点改为总文档 + `high-level-design/stage-N.md` 子文档，同日修订为每阶段子文档只写本阶段场景步骤段；见 `Decisions so far`）。
    6. `issues/04-inconsistency-and-rework.md` 已 resolved（2026-12-29 用户采纳推荐；含错误码归层澄清：①档的「外部协议或错误码」指对外可见的错误码与错误输出协议；见 `Decisions so far`）。
    7. `issues/05-artifacts-plan-and-checks.md` 已 resolved（2026-12-29 用户采纳推荐；含「审核只针对本次新建或修改的文档、判据按适用文档分工」及同日补充的 `plan.md` 写法与拆阶段核对；见 `Decisions so far`）。
    8. **地图完成**：5 张票全部 resolved，`Not yet specified` 清空，没有待定项。下一步回 `shared-skills:coding-workflow` 需求环节：写 `.scratch/coding-workflow-hld-by-stage/requirements.md` 与 `nonfunctional-requirements.md`（模板来自 `shared-skills:requirements-doc` 与 `shared-skills:nonfunctional-requirements`），把本图与 5 张票的 Answer 当已定决策输入；`skill-judge` 与「测评」是否进行由需求环节按规则询问（默认进行）。
  - 新会话接手步骤：
    1. 用户在新机器仓库根目录输入 `/mattpocock-skills:wayfinder` 并指明本图 `.scratch/coding-workflow-hld-by-stage/map.md`（或直接说继续这张地图）。读本 `map.md` 即可恢复上下文，需要细节再读 `research/notes.md`。
    2. 按 frontier 顺序处理：从 `Status: open` 且 `Blocked by` 全 resolved 的票里取编号最小的一张，先把它的 `Status` 改成 `claimed`，再把票里的 `## Question` 与「建图时给出的推荐答案」向用户重述（每次只问这一个问题、给推荐答案，等回答再问下一票）。用户回答后写 `## Answer`、`Status: resolved`，在 `Decisions so far` 加一行 gist，再处理下一张。已 `claimed` 未 resolved 的票直接接着问或等用户答案，不重复问已答部分。
    3. 每解决一票：在票里追加 `## Answer`、改 `Status: resolved`，在本图 `Decisions so far` 加一行「标题链接：一句话结论」，并按该答案把 `Not yet specified` 里已成形的条目落成新票或直接并入相关票。
    4. 全部票 resolved 且 `Not yet specified` 清空后，告知用户可回 `coding-workflow` 需求环节。两件事**由需求环节按 `coding-workflow` 原规则询问、本图不预设**：`skill-judge`（改 `plugin/skills/` 下技能包即触发询问，默认进行）与「测评」（默认进行）。
- **实例调研素材（来源：`C:\Study\work\.scratch\xlsx-merge-compare`，证据全文在 [research/notes.md](research/notes.md)，来源与 commit 清单在 [research/sources.md](research/sources.md)）**：
  - 两份素材文件已随 git 提交在本目录 `research/` 下，**内容自包含**（含关键原文摘录、行号、commit hash、场景×开发阶段×共用部分对照表）：新机器上没有 `C:\Study\work` 也能读完所有证据。只有要打开原文件或跑 `git show` 复核时，才需要另一台机器有 `work` 仓库且含 `research/sources.md` 列出的那 14 个 commit（原仓库路径 `C:\Study\work`，本地是否已推送到远端未核实，依赖原仓库复核前自行确认）。
  - **体量**：`high-level-design.md` 初稿 642 行、69.6 KB（LF）；当前 666 行、81,347 字节（磁盘 CRLF）。7 个场景、7 张时序图（92 条消息）、26 张表。其中场景 5、6、7 是范围外既有入口、没有对应开发阶段，却写了 152 行正文和 3 张时序图，从未改过。
  - **改了几轮**：HLD 入库于 `19f09ed3`（2026-12-27 19:54），入库前已被决策票 14（TSV 归 bc）改过一次；入库后场景数未变，但在阶段 5、6、7、9、10 的 5 个提交（`e26cdaea`、`6060b860`、`932d8a44`、`0cce579b`、`b543f9c8`）里改了 5 轮。场景 1 改 4 轮，场景 2、3 各改 3 轮（场景 3 在阶段 10 从 23 步重写成 26 步），场景 4 在阶段 8 完成后的阶段 9 提交里被改。跨场景持久化表改 4 轮，跨阶段数据约束改 2 轮，`architecture-design.md` 也在阶段 5、7、9、10 被回改 4 次。
  - **主因 A（覆盖全部 5 轮后续修改）**：后面开发阶段做详细设计时，发现高层定的调用链、接口参数、文件字段与模块实际职责或需求给定的入口冲突。例：阶段 5 发现单路径校验把合法缺表报 `KEY_INVALID`、高层步骤 7–10 与需求给定的 `compare_workbooks(路径, --key)` 形态冲突（`stage-design-5.md:11,99`）；阶段 6 高层让 `render_data_tsv` 返回它产不出的 `missing_sheet_flags`，被详细设计 `criteria-checker` 判据 1 打回（`stage-design-6.md:30,85`）；阶段 10 高层让 converter 读内容侧数据传给 `save_sheet`，违背架构职责边界、第 3 参数含义冲突且参数数超过 4 个上限，方案被推翻、场景 3 重写（`stage-design-10.md:65,140`）。
  - **主因 B（伴随 A 高频发生）**：改跨场景共用部分牵连多个场景一起回改——`.keys.json` 加 `workbook` 字段（阶段 7）、`.data.tsv` 从只读快照改为保存后滚动更新（阶段 9）、`.bcxlsx`/`%s` 读写方（阶段 9）、`save_sheet` 从 4 个参数加到 5 个并改第 2、3 参数语义（阶段 9、10）、`AlignmentResult` 字段扩写（阶段 5）。从没改过的是外部固定约束（BC 回调协议、错误码、配置顺序）三行跨阶段约束。
  - **主因 C（用户拍板改判，次数少但单轮改动大）**：票 14 用户改判 TSV 归 bc，连带改需求、架构、高层（`issues/14-tsv-ownership.md:8,17`）；阶段 10 用户选 3A（缺/空表展示口径），明文走「退回 `draft` → 修改 → 一次 `criteria-checker` 核对 → 用户批准恢复 `frozen`」，同时改 `requirements.md`（核对后恢复 `ready`）、架构变化场景表、阶段 7 已实现的 `build_display_tsv` 与测试，并重写阶段 10 范围（`stage-design-10.md:37,65,161`）。
  - **放大返工的规则**（都在 `shared-skills` 仓库现行版本里）：
    - `detailed-design/references/criteria.md:11`（判据 1）：要用到高层那一步没提供的数据、或要产出高层没有产出的数据才算不一致，「这时写明哪一处不一致、要回高层设计改什么」（同条也写明：把一个输入拆成多个参数、收窄类型、增加调用时要用的句柄，都算细化，不算不一致）。
    - `detailed-design/references/criteria.md:13-15`（判据 2「上层约束的承接」，第 15 行）：「本设计要改其中任何一条时，不在本设计里改：写明要改哪一份全局文档的哪一处，停下回对应阶段改全局文档、重新检查并冻结，再回来更新本设计」。
    - `detailed-design/references/criteria.md:77`（判据 15 层级分界）：不改跨组件数据流、通信协议、数据库结构，「要改时按『上层约束的承接』处理」。
    - `coding-workflow/SKILL.md` 第 5 节「各阶段通用规则」第 2 条（1.46.16）：「冻结内容要改，退回 `draft` 重走」「受影响的文档退回 `draft`，重新走技术检查与用户批准。不加版本标记」。
    - `high-level-design/references/criteria.md` 判据 12：「后续阶段要改先回高层阶段改这份文档并重新检查」；判据不分档；判据 1 要求场景清单给全；判据 3、4 要求每个场景配 Mermaid 时序图、消息第一行写「步骤号. 消息名（核心参数）」（核心参数至少写到字段名）；判据 7 要求持久化写表与字段名和表关系；判据 10 要求每个可能失败的步骤一行；判据 11 要求 `nonfunctional-requirements.md` 每条约束逐条对应、不漏；判据 13 规定模块内部接口签名与参数、内部数据结构、状态转换、错误处理细节归 `detailed-design`。
    - `high-level-design/SKILL.md:12,14`：前置要求两份需求 `ready`、`architecture-design.md` `frozen`；写明「只约束完整高层设计」「这里说的完整高层设计，指从头为一个系统做高层设计」。
    - `coding-workflow/references/criteria-checker-dispatch.md`：`criteria-checker` 只按传入的整份本层 `criteria.md` 逐条核对被审文档，无按场景或按条目子集核对的机制。
    - 叠加效果：高层提前写死的消息参数和文件字段一有微调，详细设计判据 1、2 不允许自行变通，必须停下、整份高层退回 `draft`、全篇 `criteria-checker`、用户重新批准 `frozen`、再回来改详细设计。因恢复后 `Status` 又是光秃秃的 `frozen` 且不加版本标记，文档表面看不出返工。
  - **改一漏一的实证**：场景 4 正文已删「或调用方」（`high-level-design.md:405`），场景清单第 12 行没改（`:12` 与 `:405` 不一致）；场景 2 时序图漏画换文件步骤，直到阶段 10 才补。
  - **切分难点（关键结构事实，做 02、03、04 决策都要用）**：
    - 本需求共 11 个计划阶段：1 架构、2 高层、3–10 共 8 个开发阶段、11 测评。开发阶段按模块层横切（校验 → 对比 → TSV 编解码 → 打开链 → 保存 → 落成），与按端到端场景写的 HLD 是**多对多**：场景 1 拆进 5 个开发阶段（3、4、5、6、7，另被阶段 10 回改）；场景 2、3 共用一个 `save_sheet`（阶段 9、10），并分别依赖前序阶段的校验、TSV 编解码与文件格式；场景 4 主实现是阶段 8。
    - 返工最多的内容全部位于跨场景、跨阶段共用部分（`.keys.json`、`.data.tsv`、`.bcxlsx`、`save_sheet` 签名与分流、展示 TSV 网格口径、`AlignmentResult`），全是工具内部自定义接口与文件格式；外部固定协议一次没改。
    - 直接推论：**无论按「开发阶段」还是按「场景」拆高层设计，都会把共用部分分给不同阶段，写方和读方分开落地，后落地的阶段一核定界面就得回头改先写的部分**；若高层仍写死字段与参数、且详细设计不一致必须回高层重新冻结的规则不变，按阶段给出后仍会重现返工。
    - 未发生的情况：编码阶段因 bug 回改高层（D 类）未找到直接证据，实施期偏差在 SDD `Ruling` 内部消化；也没有「因太长或越界被整体精简返工」的记录，但有补判据 14 不适用表、以及判据 1 打回改接口的实例。
  - 完整证据（逐条行号与原文摘录、提交时间线、场景→阶段对照表、共用部分矩阵）见 [research/notes.md](research/notes.md) 第 3、4 节。
- **交接给 `coding-workflow` 需求环节时建议核对的事项**（本图不重复定）：
  - `skill-judge`：改 `plugin/skills/` 下技能包即触发，按第 4 节需求环节第 9 条询问（默认进行）。
  - `测评`：按第 4 节需求环节第 10 条询问（默认进行）。建议把「用 `xlsx-merge-compare` 的 5 轮真实返工场景回放检验新规则」作为测评或 `requirements.md`「怎么算做完」栏的候选素材：要看新规则能否减少整份高层退回 `draft` 重冻结的次数，同时仍能拦住真正改跨模块职责、外部协议或已冻结共用数据契约的偏离。
  - 版本号：若最终改了 `plugin/` 下内容，交付前按根 `CLAUDE.md` 把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 一起抬版本号（两处一致；改原有内容抬最后一位，新增技能/功能才抬中间那位）。

## Decisions so far

- [本次允许改动的技能与文件范围](issues/01-change-scope.md)：为达到消除返工的效果不按改动面设限；允许按需改 `coding-workflow`、`high-level-design`、`detailed-design` 及必须同步的 `references/`、校验脚本与版本号（用户 2026-12-29：要的是效果，不需要考虑修改成本）。
- [高层设计的内容深度与跨场景共用部分的归属](issues/02-hld-depth-and-shared.md)：高层写跨组件职责交接、外部协议、已定的共用数据契约与读写方，不写任何字段名（消息不带核心参数，持久化不写字段，字段清单与序列化规则归 `detailed-design` 判据 8）；范围外既有场景不展开完整场景节；共享文件与数据约定提前在全局定一次、后续引用不重定义；持久化表与跨阶段数据约束表作共用部分的唯一来源（用户 2026-12-29 采纳推荐并收紧为高层不写字段名）。
- [高层设计按什么单位、在什么时点分批给出](issues/03-hld-staging-shape.md)：全局阶段 2 写总文档 `high-level-design.md`（场景清单含各场景子文档预定路径与步骤起止、全局共用约定、非功能的高层应对），一次冻结；每个开发阶段在 `superpowers:brainstorming` 前新建 `high-level-design/stage-N.md` 子文档，只写本阶段改动结果涉及的场景步骤段（后续阶段的步骤段由后续阶段子文档接着写并引用前段），总文档与子文档各自 `draft`/`frozen`，过技术检查与用户批准后冻结；不新增阶段类型，小档位不单独写完整场景节（用户 2026-12-29 采纳推荐并确认改为子文档目录方案；同日修订为按阶段步骤段）。
- [详细设计与后续改动碰到高层不一致时的处理与回退规则](issues/04-inconsistency-and-rework.md)：不一致分两档——① 改场景清单与起止、参与组件、流转顺序或分工、跨组件数据内容、协议或同步异步、存储增删或表名表关系、共享文件格式或共享入口签名与分流、事务起止或一致性手段、失败归属模块、跨阶段数据约束、外部协议或对外可见错误码、需求给定公开入口形态 → 停下回对应层改，只退受影响的文档回 `draft` 重走；② 步骤局部拆分与判断顺序、状态转换细节、模块内部错误消化（对外可见不变）、持久化表补表或补读写方说明、消息文字说明补全、非功能应对的详细层落地 → 详细设计里定、定稿前同步改高层对应位置、随本开发阶段设计检查与批准，不整份退 `draft`，子文档保持已冻结并记录修订；判据 1、2、15、12 与通用规则第 2 条按此改；重查按效果定（可加按场景或按子文档派单）；domain-modeling 保留每份文档一次；已实施代码被波及与需求变更仍走现行规则（用户 2026-12-29 采纳推荐）。
- [改动落点清单：产物文件、模板判据、plan.md、流程图与校验脚本](issues/05-artifacts-plan-and-checks.md)：按清单逐项改 `coding-workflow/SKILL.md`（流程图、写 `plan.md`、通用规则、高层设计、开发第 7、8 条、产物树加 `high-level-design/`）、`high-level-design` 的 SKILL、判据与模板（判据按适用文档分工、子文档模板）、`detailed-design` 判据 1、2、15、`coding-workflow/references/`（`plan.md` 骨架、`criteria-checker-dispatch.md`）、`checks/verify.d/` 与两处版本号；审核只针对本次新建或修改的文档；阶段 1、2 适用性保留现行口径；不新增阶段类型、不加版本标记、`evals/` 默认不改（用户 2026-12-29 采纳推荐）。

## Not yet specified

（无）

## Out of scope

- 在 wayfinder 地图内直接改技能正文或代码：本图只定决策（问题 1 用户选 A），实施交回 `coding-workflow`。
- 与高层设计拆分、内容深度、不一致回退无关的技能、规则与评测重构；`evals/` 是否同步默认不改，由后续需求环节按测评回答决定。
- 是否进行 `skill-judge` 与测评：按 `coding-workflow` 规则留给需求环节询问，不在本图决定。
