# 地图：测评方案格式、独立复查、范围与落成对账重设计

Label: wayfinder:map

## Destination

为 `test-case-design` 的测评方案载体、第 6 步独立复查、测试范围对账与落成对账做一套彼此一致的重设计，全部决策定完（`Not yet specified` 清空、全部子票 `Status: resolved`），交给后续 coding-workflow 写需求文档、设计与实施。本图只定决策，不直接修改 `plugin/` 下的技能文件。

## Notes

- **术语与范围对齐**（遵循根 `GLOSSARY.md`）：
  - **测评方案** 现指六份通用测试设计文档（测试模型规格说明、测试用例规格说明、测试规程规格说明、测试数据需求、测试环境需求、决策依据）的合称；改载体后该术语表述是否调整归票 [测评方案载体格式与读写契约](issues/02-format-contract.md) 决定。
  - **落成**、**落地方案**、**落地方式**、**测试覆盖项**、**测试用例**、**测试规程**、**测试数据项**、**测试环境项**、**测试模型**、**判据**、**判据文件**、**测试项**、**被测**、**判官** 均按根 `GLOSSARY.md` 用法；不把「测试用例」与 `skill-upper` 落成的「评测用例（case）」混用。
  - **独立复查** 指 `test-case-design` 第 6 步交给 `criteria-checker` 做的那一步；**第 6 步自检与独立复查** 是这一步所在的流程步骤名。
- **用户已定的前提（不再单独立票讨论，直接作为各票边界）**：
  1. 移除「用户直接改文档」规则（用户 2026-12-29 wayfinder 原话：「用户直接改文档。这个规则移除掉，因为实际上并不会也改不动。都是驱动模型修改」）：方案文档一律由模型驱动修改；`Decision Basis.md`「用户决策块可直接改」及相关写法、测试与 evals 断言一并删除（出现位置清单见 `context/format-and-downstream-notes.md` 第 4 节）。
  2. 地图目的地范围选 **B**（用户 2026-12-29 答 Q1）：测评方案载体格式 + 第 6 步独立复查 + 测试范围对账 + 落成对账放进同一张地图一次定完；「移除用户直接改文档规则」直接写入，不单独立票。
  3. **不在现行第 6 步方案上打补丁**（用户原话：「我的建议是不基于当前的打补丁，而是重新设计方案」），废弃现行方案的骨架，重新设计。
  4. **第 6 步的版本链走 git 提交（2026-12-29 用户定：「本Map的口径都以 Q6 我定的为准」，取代原「第 6 步与范围对账不依赖 git 提交」）**：机制放 test-case-design 技能自身，照 `superpowers:subagent-driven-development` 的做法——主控记 `BASE`；每轮送审前把当前六份做本地提交（送审版本）；审查包用 `BASE..HEAD`（复检 `FIX_BASE` = 上一轮审查看到的 HEAD，区间 `FIX_BASE..HEAD`）；全量/整支用起始..HEAD；DEC 只增不改用固定的 `BASE` 比。coding-workflow 配套改：`SKILL.md:98` 只规定每个阶段结束时做一次本地提交，移除「阶段内不提交」；`:147` 阶段完成引用块记提交区间（起点..最后一笔）。范围对账的源码全集口径仍按票 04。
  5. **skill-upper 纳入本次需求一并处理，不作为限制条件**（2026-12-30 用户原话：「skill-upper也纳入本次需求一并处理，不作为限制条件」）：`skill-upper` 不再要求产出目录有六份固定英文文件名的 `.md`——它可以跟着改读 JSON 源（含它的 `SKILL.md`、`references/landing.md`、`numbering.json`、`scripts/check_landing.py`）。允许改动的仓库随之扩大到 skill-upper 源仓库 `C:/Study/skill-up/skills/skill-upper`；本机安装副本 `C:/Users/Administrator/.agents/skills/skill-upper`（以及指向它的符号链接 `C:/Users/Administrator/.claude/skills/skill-upper`）不是源仓库，落地时如何同步到本机生效由实施阶段定，不直接改 `.claude` 下的安装副本或插件缓存。因此「是否保留六份 `.md` 渲染视图」只看需求本身需要，不再为兼容 `skill-upper` 保留。
  6. **审核效果优先于审核效率，不对承担复查的模型做过多的取证限制**（2026-12-30 用户原话：「达到效果 > 模型审核效率。不能为了效率影响效果，包括对模型做过多限制。」）：审查包内容、语义送审范围、判据边界与派单限制的取舍，先看能否让承担语义复查的子代理审全、审准、不漏判，达成独立复查的目的（预期不错、覆盖不虚、判得出来、彼此不冲突、取舍有记录，以及该由它审的建模/漏项语义判断）；包大小、读取文件数、token 消耗与耗时只作观察参考，不作为砍材料、缩送审范围或限制子代理读取证据手段的理由。两条边界要分清：① 机械可判检查归脚本（票 07）是职责划分，不靠禁止子代理读取方案源文件来实现——子代理不重查机械项、不重算覆盖率由判据范围约束，而非封锁原始文件；② 复查子代理只读、不改方案文件、不执行被测程序属于审查独立性保障，不属于为效率限制模型，继续保留。涉及 `criteria-checker.md` 通用规则或输入契约是否调整时，仍守「通用规则不耦合具体技能」（见下条沿用项）。
- **讨论与提问原则（用户已定，沿用旧图）**：用户提出的方案想法默认是带进 map 讨论的设想，除非用户明确说已定案；模型按需求效果独立分析给推荐，不拿「用户说过」或「省事」当选型依据。**修改成本、实现工作量、文件数/改动面大小都不作为选型依据，以能达到的效果为目的（2026-12-30 用户原话：「修改成本不要作为考虑因素。以能达到的效果为目的。」）**。处理 grilling 票时调用 `mattpocock-skills:grilling` 与 `mattpocock-skills:domain-modeling`；本流程每次只问一个问题、等回答再问下一个、每题给推荐答案（用户一次答了后几题则记下已答部分接着问）。
- **旧图 `.scratch/test-design-review/` 的继承与废弃**（旧图已交付为 1.46.12，本图不修改旧图历史文件）：
  - 可复用（若票内未推翻）：`criteria-checker` 工具硬锁 `Read, Grep, Glob` 无 Bash 无 Write（票 08/04 实测生效）、4 行块与「判据核对通过」返回契约、`model` 默认不传（`criteria-checker` frontmatter 为 `sonnet`，用户明确指定才覆盖）的规则、判据唯一来源一份不在 `SKILL.md` 复述、`criteria-checker.md` 通用规则不耦合具体技能。
  - 明确废弃：8 项路径 + 行号区间的输入包、全量 `prefilter.txt`/`diff.txt` 给子代理读、子代理每次重算覆盖率并带结果段、「手上已经有一组用例」旁路入口（「不重出这几份文档」「另一条入口不套这八步」）。（2026-12-29 票 07 的 Q6 推翻了原列于此的「固定 `--base B0` 不随轮次更新的 git 增量」「`B0` 存在与否判首轮全量/增量」「第 6 步反复普通提交」三项：第 6 步改走 SDD 式 git 版本链与本地提交，见第 4 条。）

## 资产与材料（全部已迁移到本目录，持久保存）

- **原型**：`prototype/` 现为 **2026-12-30 新建的新原型**（六个 JSON 源、无 `.md` 视图，归票 [测评方案载体格式与读写契约](issues/02-format-contract.md) 确认字段契约）。展示页 [prototype.html](prototype/prototype.html) 与 [prototype.md](prototype/prototype.md)；在 `prototype/` 下跑 `python build_demo.py && python render_steps.py` 可重跑重建沙盒与页面；`sample-output/` 有六个基线 JSON 与三份审查包样例、`rules.txt`。旧原型与票 01 已于 2026-12-30 早些时候按用户要求删除；各票正文里提到旧原型的表述只作历史背景，不是方案依据。
  - T1（TM 模型本体存法）专题探索原型（按讨论先后排列）：`prototype-t1/`（方案 2 通用 elements vs 方案 3 技术结构 vs 方案 4 混合分支三栏对照，后确认方案 4 违反票 07 职责线，见票 02 Comments）；**`prototype-7tech/`（当前候选：7 门技术结构全部写进代码并实跑，`model_form` 限 7 值并按 `model_form` 执行模型顶层字段白名单——未声明字段报 `MODEL-UNKNOWN-FIELD`，不设历史废字段黑名单；模型不存来源路径字段，`model_trace` 照旧保留；7 门结构细则与豁免把关仍待拍）**，展示页 `prototype-7tech/prototype.html` 与 `.md`（第 2 节含 148 条字段零遗漏校验的含义字典，末节目列已拍与待拍）；同目录另有审查包格式专题原型 `prototype-7tech/packet-format.html` 与 `.md`（生成器 `packet_proto.py`、实跑脚本 `build_packet_demo.py`）。**注意：该审查包原型是 v2（7 节预连接证据卡版），其核心做法（预切证据卡与条目全文塞包、`ds[:12]` 与 120 字截断简表、独立豁免专节 S2、正则抠 diff 算连带、禁读六份 JSON 与封口条款、事后回滚设想等）已在后续讨论中被用户否决或撤回（C1–C12、K1 已批，K2 撤回预切），仅作历史对照保留，不要再拿它当待批方案或按它继续改**。当前审查包新方向为照 SDD 模式（`general-purpose` 子代理、task brief 简报文件 + 完整原始 `git diff -U10` 文件 + 判据文件路径，子代理自读源 JSON 原文），差异清单 D6–D13 正待用户审核；审完后再出 v3 原型，流程骨架归票 03、包与输入形态归票 11、语义判据条目归票 08/09/15（交接详情见票 02 `## Comments` 末尾「跨会话交接快照」）。
- **格式与下游盘点**：`context/format-and-downstream-notes.md`（原 `C:/Study/shared-skills/.tmp/research/tcd-json-source/notes.md`，499 行，每条带路径行号）。关键事实：
  - `skill-upper` 按六个固定英文文件名直接读六份 `.md` 全文写落地方案；它的 `check_landing.py` 经 `numbering.py reconcile` 间接依赖 `Test Case Specification.md` 的对应表。
  - `check_docs.py`、`review_prep.py`、`numbering.py` 解析硬绑 Markdown 表头与块标题（`*_COLS` 常量、`numbering.json` 的 `documents`/`define`/`derive`/`checks`）。
  - 「用户直接改文档」规则位置：`SKILL.md:21,66,239,321`、`文档模板.md` 多处、`文档示例.md`、`流程.md`、`异常处理.md`、`check_docs.py` 及 `tests`、`evals` 断言。
  - 「DEC 只增不改」目前没有代码检查，只有连号、栏目、分块检查。
  - 存量：`evals/` 下六份 `.md` 共 96 份（`evals/test-case-design/` 15 条用例、5 套夹具），断言大量依赖六份文件名与 `check_docs.py`。
- **问题 3 原会话核实记录**：`context/verify-git-scope.md`（来源 `C:/Users/Administrator/.superpowers/diagnosing-superpowers/b3dc91e2-6a35-49f2-9558-34264f70be1e/verify-git-scope.md`）。要点：漏掉的 10 个测试文件在 `ls`（L14820）和 git `--name-status`（L17186）中都给到了模型；模型按 requirements 验收条件（DEC-20/DEC-27）手挑 19 个文件写进规程（L15836）；第 6 步 `review_prep.py diff` 只 diff 六份方案文档（L15975），结构上查不出方案外漏项；模型判了走「手上已经有一组用例」入口却按八步建待办并整份重写六份（L14817、L15069）；17230 后只 2 个提交做了 diff 级 `git show`，真正补漏的是 `sys.settrace` 未命中行统计（L17276/L17290）；补后 10 个文件进了规程清单（L17967）但 unittest 只增 6 项（L18084）。
- **理想模型与差距对照**：`context/ideal-review-and-gaps.md`（2026-12-29 评审讨论整理，未拍板）。内容：第 6 步独立复查的理想模型（分工、六条判据、首轮全量/后续增量范围、自包含输入、输出）；现行 `test-case-design` 1.46.19 第 6 步的 7 条判据、范围判定与输入包；理想要求与现行做法及 `context/` 材料的逐项差距表（含「已做到」部分）；按需求效果排序的缺口与出处行号。据此建差距票 07–16。
- **诊断报告**：`C:/Users/Administrator/.superpowers/diagnosing-superpowers/b3dc91e2-6a35-49f2-9558-34264f70be1e/report.md`（外部目录，只读引用，不入本仓库）。

## 工程与流程约束

- 只改自有仓库 `C:/Study/shared-skills` 下的资产，以及 skill-upper 源仓库 `C:/Study/skill-up/skills/skill-upper`（2026-12-30 用户纳入）；不改 `.claude/plugins/cache/` 缓存副本、不改本机安装副本（`.agents/skills/skill-upper` 与 `.claude/skills/` 链接）、不改第三方 `superpowers` 源码、不改 `evals/**/runs/` 历史跑测产物；不调整 `effort`。
- 主工作目录始终停在 `main`（要开分支另开 `git worktree`）；`plugin/` 下会打包分发，草稿只放 `.scratch/`。
- 交接给 coding-workflow：读本图 `Decisions so far` 与各票 `## Answer` 作为需求环节输入；仍按 `coding-workflow` 规则补齐 `requirements.md`、`nonfunctional-requirements.md`、`plan.md` 与后续阶段；进入需求环节时按 coding-workflow 询问 `skill-judge` 与 `测评`（本图不预设这两项取舍）。
- 版本号：改动动到 `plugin/` 时在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致地抬；推远端前跑 `bash checks/verify.sh`。
- 提交（遵守 coding-workflow 总则与用户规则）：每个阶段结束才做一次本地 `git commit`，**wayfinder 阶段内不逐票提交，等整张地图完成（阶段结束）再一起本地提交，不 push**；提交信息不加 `Co-Authored-By` 等任何署名。map、票、`context/` 都是本地仓库文件，不入 `plugin/`。整张地图完成前这些文件处于未提交状态（`git status` 显示 `?? .scratch/test-design-redesign/`），换会话不影响它们留在磁盘上；期间不要对 `.scratch/test-design-redesign/` 执行 `git checkout --`、`git clean` 或删除操作。

## 当前进度与跨会话接续（每轮推进后更新本节）

- **原始问题背景**（诊断报告 `C:/Users/Administrator/.superpowers/diagnosing-superpowers/b3dc91e2-6a35-49f2-9558-34264f70be1e/report.md`，被测项目为 `C:/Study/work` 下 xlsx-merge 阶段 11）：
  1. 第 6 步子代理慢：三轮 `criteria-checker` 串行共 1844.5 秒，单轮 455–734 秒。
  2. 复查名为增量实为全量：三轮 `--base` 固定 `8a992940` 不变，子代理整份读六份方案、`diff.txt`（约 1950 行）、`prefilter.txt`（约 800 行）、模板与 8 份 stage-design。
  3. 用例漏大块：首次落成只改两处，漏 10 个测试文件、297 个 unittest 方法，用户追问三次才补（原因核实见 `context/verify-git-scope.md`：模型在设计取舍时按需求验收条件手挑 19 个测试文件，且第 6 步只 diff 六份方案文档，结构上查不出方案外漏项）。
  4. 压缩后重注入旧 handoff 参数导致岔路（harness 层行为，已列 `Out of scope`）。
- **当前 frontier（可直接推进的票）**：[测评方案载体格式与读写契约](issues/02-format-contract.md)（`Status: claimed`；票 01 与原型已于 2026-12-30 按用户要求删除，02 不再被 01 阻塞）。阻塞关系：03、04 被 02 阻塞；05 被 03、04 阻塞；06 被 05 阻塞；差距票 07–16（2026-12-29 建）：07 已 resolved（阻塞关系仍记 03、04；见 Decisions so far 与票 07 `## Answer`，涉及 03、04 的口径以票 04 等后续结论为准），08、09、10、15 被 02、03 阻塞，11 被 02、03、10 阻塞，12 被 04 阻塞，13、14 被 05 阻塞，16 被 02、06 阻塞。地图完成条件：全部子票 `Status: resolved` 且 `Not yet specified` 清空。
- **差距票 07 已 resolved（2026-12-29，过程见票 07 `## Comments`，结论见票 07 `## Answer` 与上节 Decisions so far）**：用户点名先讨论「机械能判定都归脚本」，逐题拍板 Q1–Q8：Q1 机械判定分界线（中间态不落显式字段，用基准）；Q2 完成准则固定 100%；Q3 覆盖率整块归脚本；Q4 DEC 保留只增不改与 1 起连号、改走脚本 git diff；Q5 用户决策、模型决策两块都保留；Q6 机制放 test-case-design 自身、照 SDD（主控记 BASE、送审版本提交、审查包 `BASE..HEAD`/`FIX_BASE..HEAD`、全量起始..HEAD），地图口径以 Q6 为准，与 coding-workflow 的冲突已定处理（改 `:98` 只留阶段结束提交、`:147` 记区间）；Q7 机械检查合进 `check_docs.py` 一个入口；Q8 不可行项结构归脚本、理由留语义判据。票 03/10 已按版本链改写。**票 07 结论已并入 02/03/04/05/06/08/09/10/11/12/15/16**（票 01 与原型 2026-12-30 已删除）。仍待定的机制问题：源码/依据内容变化如何触发复审（票 08/10）。
- **待处理与未拍板的讨论**（按 `map.md` Notes 规则每次只问一个、给推荐答案；用户一次答了多个就记下已答部分接着问）。2026-12-30 原型与票 01 删除后，票 02 解锁成为 frontier；票 01 确认清单的六项随票一起作废，其中源码全集口径（第 2 项）在票 04 的 `## Comments` 里仍有完整讨论与推荐（`dir-all`）。
  - **票 02 子问题 1/2/3 视图部分已定（2026-12-30）**：用户原话「按推荐定：六个 JSON 源，不常驻 .md，不需要导出。先出个原型」——六个 JSON 源（旧六个英文名 `.json`）作唯一真相源，不产 `.md` 视图也不做导出脚本；`skill-upper` 纳入范围改读 JSON（见前提 5）。现按用户要求在 `prototype/` 新建原型辅助定子问题 4（字段结构）与子问题 5（读写方与工具兼容），子问题 4/5 定完后连同 Q1 一起写进票 02 的 `## Answer`。
  - **第 6 步语义复查总方向 A/B：用户已答（2026-12-30，选 A）**。用户原话：「我的想法是整个skill按git做增量（全量也一样用GIT），按07中已有的决策」——选 A（全量机械检查与对账 + 带关联纳入的语义增量，基准为票 07 Q6 的 git 版本链送审版本 `BASE` / 送审版本 / `FIX_BASE`），并把口径扩大到整个 `test-case-design` 技能的增量（全量也用 git 区间 起始..HEAD）；记录见 [03-review-step-redesign.md](issues/03-review-step-redesign.md) 底部 `## Comments`。等票 03 解锁处理时写进它的 `## Answer`（票 03 未解锁前不要把 `map.md` 的 `Decisions so far` 加上它）。
  - **当前正在进行、未审完的支线：第 6 步语义复查子代理与审查包交接方式（2026-12-30，用户准备换会话）**：
    - **已拍原则**：「达到效果 > 模型审核效率。不能为了效率影响效果，包括对模型做过多限制。」（已写入 Notes 前提 6，各票共同边界）。
    - **已拍结论（本支线内用户明确 OK）**：审查包子代理选型与交接采用 `general-purpose` 照 SDD 思路（用户原话「SDD实际跑起来挺好的，并且对方也没有工具层的只读硬锁」「思路对，但是需要微调」，不要工具层只读锁，也不做事后 git 回滚）；C1–C12（12 项砍多余机制）与 K1（机械门禁与覆盖率归脚本、不过不派语义子代理）已获用户明确批 OK；K2 用户指示撤回预切证据卡、按 task brief 方式让子代理自己读源 JSON。
    - **正等用户拍板的问题**：差异清单表 B 八项（D6–D13，`model` 默认 `sonnet` 可覆盖、diff 照 SDD 不限路径原样出、三路径交接无 report 且约束放 brief、brief 四段装分组清单与路径而非条目全文且子代理自读源 JSON、禁执行被测且不自跑 git 兜底、返回格式 4 行块 + 复检销项 + 两个非阻塞栏且无 Strengths/Minor 延后且全过回「判据核对通过」、复检上限后不 park 放行报用户、不建 ledger）。完整清单与全部已拍/作废口径见 [02-format-contract.md](issues/02-format-contract.md) `## Comments` 最末尾「跨会话交接快照（2026-12-30）」。
- **评审素材（2026-12-29 新增）**：`context/ideal-review-and-gaps.md`（第 6 步独立复查的理想模型、现行做法、差距对照，未拍板）。
- **差距票（2026-12-29 建，未拍板）**：对应 `context/ideal-review-and-gaps.md` 差距 1–10，建票 `issues/07`–`16`，每票的问题、子问题、现状分析与推荐在各自正文与 `## Comments`：07=差距1 机械能判定的检查归脚本；08=差距2 口径一致的语义判据；09=差距3 取舍有记录与不可行项理由；10=差距4 增量按被改动波及的条目；11=差距5 自包含审查包与子代理输入契约；12=差距6 源码与测试全集的范围对账；13=差距7 已有用例入口的漏项兜底；14=差距8 落成对账（验收侧）；15=差距9 可判判据覆盖全部用例；16=差距10 模型驱动修改与检查不绑载体。
- **新会话接手步骤**：
  1. 读本文件（`map.md`）全文，然后**先读当前 frontier 票（02）`## Comments` 最末尾的「跨会话交接快照（2026-12-30）」段**（当前工作重心的自包含快照，含已拍、待拍 D6–D13、已作废勿重提清单与执行顺序），再按需读票 02 其余部分与票 03、04 底部 `## Comments`。**票 02 Comments 是按讨论时间叠加的过程稿，旧方案段落（审查包 v2、证据卡、回滚兜底、黑名单、单包合并等）多已作废；凡与最新交接快照冲突的一律以交接快照为准**。不必重读旧会话 transcript；本段会话 transcript（可选考古）：`C:/Users/Administrator/.claude/projects/C--Study-shared-skills/d0f42505-a4c8-4c59-8aca-5d0ccbec7c1d.jsonl`（更早原始会话 jsonl 为 `C:/Users/Administrator/.claude/projects/C--Study-work/b3dc91e2-6a35-49f2-9558-34264f70be1e.jsonl`）。
  2. 从当前 frontier 票（按编号先到先得，现为 02）接着推进；若用户新会话首条消息就是回答交接快照里待审的 D6–D13 差异清单，直接按快照第五节执行落盘与原型 v3 重跑，不重复问已答的；若用户另起话题先响应用户。其余提问照一次一题、给推荐答案，不重复问已答的。
  3. 票类型为 `grilling` 的处理时按规则调用 `mattpocock-skills:grilling` 与 `mattpocock-skills:domain-modeling`（提问频率仍按本流程每次一题）。wayfinder 规则「一个会话最多 resolve 一张票（research 票除外）」照常遵守：用户换会话继续时，每个新会话推进并最多关闭一张票；关闭时在该票写 `## Answer`、改 `Status: resolved`，并在本文件 `Decisions so far` 追加一行「[票标题](链接)：一句话结论」。新能精确提问的 fog 从 `Not yet specified` 毕业成新票（先建票、后写 `Blocked by`）。
  4. 未拍板的讨论、用户回答进度一律追加到对应票文件底部的 `## Comments`（仓库 issue tracker 约定，见 `docs/agents/issue-tracker.md:11`），并同步更新本节；不要写进 `Decisions so far`。

## Decisions so far

（暂无已关闭的票；已关闭的票按「[票标题](issues/NN-slug.md)：一句话结论」追加在本节，详情只存在各票 `## Answer` 里。）
- [差距 1：机械能判定的检查归脚本](issues/07-gap-01-mechanical-checks.md)：机械可判的检查全归 `check_docs.py` 一个入口——完成准则固定 100%、脚本算 T/N 判 `N == T` 并删判据 7 与子代理结果段协议；DEC 只增不改保留（两块都留、编号 1 起连号）并改走 SDD 式 git 版本链（主控记 BASE、每轮送审前本地提交、审查包 `BASE..HEAD`/`FIX_BASE..HEAD`）；范围对账与不可行项结构归脚本、不可行理由留票 09。配套：coding-workflow 改「阶段结束提交、删阶段内不提交」与引用块记区间；票 03/10 的已审快照由版本链取代。

## Not yet specified

（属于本图范围、目前还不能精确成票的问题，随 frontier 推进毕业成票，毕业一个就从本节删掉对应项。）

- 判据文件 `review-criteria.md` 在去掉覆盖率重算条目后，各条对 JSON 字段、引用字段、审查包段名的具体改写，以及与 `文档模板.md` 中「判据落在哪一层」定义的分工（依赖票 02、03）。
- `文档模板.md`、`文档示例.md`、`流程.md`、`异常处理.md`、`README.md`（若含约定）与根 `GLOSSARY.md` 术语在 JSON 源 / 渲染视图下的同步范围与表述（依赖票 02）。
- 子代理 `model` 规则是否延续现行（默认 sonnet、用户指定才覆盖），以及重设计后的效果验收指标（包大小、子代理请求数/墙钟/读取文件数的对照口径，依赖票 03；按前提 6 只作观察参考指标，不作为砍材料、缩送审范围或限制子代理取证手段的依据）。
- 若渲染视图不严格兼容旧模板，`skill-upper` 的 `SKILL.md`/`references/landing.md` 与 `coding-workflow` 测评分流条款要跟着改哪些句（依赖票 02、05）。
- 非标准项目布局下范围基线的配置方式：测试目录不叫 `tests`、源码目录不固定为 `src`、多语言测试项或测试文件命名非 `test_*.py`（依赖票 04）。
- 第 6 步临时材料目录放哪（现行系统临时目录与全局规则「临时文件统一放仓库根 `.tmp/`」的冲突怎么落）（依赖票 03）。

## Out of scope

- 在现行第 6 步方案上做局部补丁（只把 `--base` 改成上一轮提交、只改派单提示词要求定点读、只补一个测试文件清单检查等）——用户明确排除，要求重新设计。
- 压缩后 harness 重注入旧 handoff 参数导致岔路（诊断报告中的岔路事件，属 harness 层行为，不在本图改）。
- 修改第三方插件缓存、第三方 `superpowers` 源码、`evals/**/runs/` 历史跑测产物；调整 `effort`。
- 在本图内直接修改 `plugin/` 下的技能文件、agent 提示词或脚本（落地交给 coding-workflow 后续流程）。
