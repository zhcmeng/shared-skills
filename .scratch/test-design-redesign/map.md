# 地图：测评方案格式、独立复查、范围与落成对账重设计

Label: wayfinder:map

## Destination

为 `test-case-design` 的测评方案载体、第 6 步独立复查、测试范围对账与落成对账做一套彼此一致的重设计，全部决策定完（`Not yet specified` 清空、全部子票 `Status: resolved`），交给后续 coding-workflow 写需求文档、设计与实施。本图只定决策与维护原型，不直接修改 `plugin/` 下的技能文件。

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
- **讨论与提问原则（用户已定，沿用旧图）**：用户提出的方案想法默认是带进 map 讨论的设想，除非用户明确说已定案；模型按需求效果独立分析给推荐，不拿「用户说过」或「省事」当选型依据。处理 grilling 票时调用 `mattpocock-skills:grilling` 与 `mattpocock-skills:domain-modeling`；本流程每次只问一个问题、等回答再问下一个、每题给推荐答案（用户一次答了后几题则记下已答部分接着问）。
- **旧图 `.scratch/test-design-review/` 的继承与废弃**（旧图已交付为 1.46.12，本图不修改旧图历史文件）：
  - 可复用（若票内未推翻）：`criteria-checker` 工具硬锁 `Read, Grep, Glob` 无 Bash 无 Write（票 08/04 实测生效）、4 行块与「判据核对通过」返回契约、`model` 默认不传（`criteria-checker` frontmatter 为 `sonnet`，用户明确指定才覆盖）的规则、判据唯一来源一份不在 `SKILL.md` 复述、`criteria-checker.md` 通用规则不耦合具体技能。
  - 明确废弃：8 项路径 + 行号区间的输入包、全量 `prefilter.txt`/`diff.txt` 给子代理读、子代理每次重算覆盖率并带结果段、「手上已经有一组用例」旁路入口（「不重出这几份文档」「另一条入口不套这八步」）。（2026-12-29 票 07 的 Q6 推翻了原列于此的「固定 `--base B0` 不随轮次更新的 git 增量」「`B0` 存在与否判首轮全量/增量」「第 6 步反复普通提交」三项：第 6 步改走 SDD 式 git 版本链与本地提交，见第 4 条。）

## 资产与材料（全部已迁移到本目录，持久保存）

- **原型**：`prototype/`（随本目录入库；重跑产生的 `sandbox/` 与 `__pycache__/` 由 `prototype/.gitignore` 忽略）
  - 原型页面（按步骤 1–19 节组织，每步「做什么 → 谁动手 → 产物 → 产物内容 → 运行输出 → 下一步」）：
    [prototype.html](prototype/prototype.html)、[prototype.md](prototype/prototype.md)
  - 生成脚本：`prototype/proto.py`（JSON 方案的单入口 `check_docs`（结构 + 范围对账 + 覆盖率 + DEC git 基线 + 不可行项结构）/ `packet_run` 按 git 版本链生成审查包 / `landing_check` / `render_all_markdown`）、
    `prototype/build_demo.py`（搭沙盒与跑 16 个场景）、`prototype/render_steps.py`（渲染页面）
  - 在 `prototype/` 目录下运行 `python build_demo.py && python render_steps.py` 可重跑并重建 `sandbox/`、`records.json` 与页面；已在本目录重跑验证通过。方案产出目录 `sandbox/design-out` 是独立 git 仓库（第 6 步版本链：空 base、rev-1、rev-2 提交）。
  - 预生成示例产物：`prototype/sample-output/`（六份 JSON、六份渲染 `.md`、`scope-baseline.json`、`landing-map.json`、`packet-round1.md`、`packet-round2.md`、`rules.md`）。
  - 原型中的模拟说明：只有两处子代理返回文本为模拟（首轮 3 个 4 行块、复检「判据核对通过」），其余命令、退出码、数字、文件均为真实运行结果。原型页标注为模拟。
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

- 只改自有仓库 `C:/Study/shared-skills` 下的资产；不改 `.claude/plugins/cache/` 缓存副本、不改第三方 `superpowers` 源码、不改 `evals/**/runs/` 历史跑测产物；不调整 `effort`。
- 主工作目录始终停在 `main`（要开分支另开 `git worktree`）；`plugin/` 下会打包分发，草稿、原型只放 `.scratch/`。
- 交接给 coding-workflow：读本图 `Decisions so far` 与各票 `## Answer` 作为需求环节输入；仍按 `coding-workflow` 规则补齐 `requirements.md`、`nonfunctional-requirements.md`、`plan.md` 与后续阶段；进入需求环节时按 coding-workflow 询问 `skill-judge` 与 `测评`（本图不预设这两项取舍）。
- 版本号：改动动到 `plugin/` 时在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致地抬；推远端前跑 `bash checks/verify.sh`。
- 提交（遵守 coding-workflow 总则与用户规则）：每个阶段结束才做一次本地 `git commit`，**wayfinder 阶段内不逐票提交，等整张地图完成（阶段结束）再一起本地提交，不 push**；提交信息不加 `Co-Authored-By` 等任何署名。map、票、`prototype/`、`context/` 都是本地仓库文件，不入 `plugin/`。整张地图完成前这些文件处于未提交状态（`git status` 显示 `?? .scratch/test-design-redesign/`），换会话不影响它们留在磁盘上；期间不要对 `.scratch/test-design-redesign/` 执行 `git checkout --`、`git clean` 或删除操作。

## 当前进度与跨会话接续（每轮推进后更新本节）

- **原始问题背景**（诊断报告 `C:/Users/Administrator/.superpowers/diagnosing-superpowers/b3dc91e2-6a35-49f2-9558-34264f70be1e/report.md`，被测项目为 `C:/Study/work` 下 xlsx-merge 阶段 11）：
  1. 第 6 步子代理慢：三轮 `criteria-checker` 串行共 1844.5 秒，单轮 455–734 秒。
  2. 复查名为增量实为全量：三轮 `--base` 固定 `8a992940` 不变，子代理整份读六份方案、`diff.txt`（约 1950 行）、`prefilter.txt`（约 800 行）、模板与 8 份 stage-design。
  3. 用例漏大块：首次落成只改两处，漏 10 个测试文件、297 个 unittest 方法，用户追问三次才补（原因核实见 `context/verify-git-scope.md`：模型在设计取舍时按需求验收条件手挑 19 个测试文件，且第 6 步只 diff 六份方案文档，结构上查不出方案外漏项）。
  4. 压缩后重注入旧 handoff 参数导致岔路（harness 层行为，已列 `Out of scope`）。
- **当前 frontier（可直接推进的票）**：只有 [测评方案格式与流程原型评审](issues/01-prototype-review.md)（`Status: claimed`）。其余阻塞关系：02 被 01 阻塞；03、04 被 02 阻塞；05 被 03、04 阻塞；06 被 05 阻塞；差距票 07–16（2026-12-29 建）：07 被 03、04 阻塞，08、09、10、15 被 02、03 阻塞，11 被 02、03、10 阻塞，12 被 04 阻塞，13、14 被 05 阻塞，16 被 02、06 阻塞。差距票 07 于 2026-12-29 被用户点名先行讨论，已 resolved（见 Decisions so far 与票 07 `## Answer`；阻塞关系仍记 03、04，涉及 03、04 的口径以票 04 等后续结论为准）。地图完成条件：全部子票 `Status: resolved` 且 `Not yet specified` 清空。
- **差距票 07 已 resolved（2026-12-29，过程见票 07 `## Comments`，结论见票 07 `## Answer` 与上节 Decisions so far）**：用户点名先讨论「机械能判定都归脚本」，逐题拍板 Q1–Q8：Q1 机械判定分界线（中间态不落显式字段，用基准）；Q2 完成准则固定 100%；Q3 覆盖率整块归脚本；Q4 DEC 保留只增不改与 1 起连号、改走脚本 git diff；Q5 用户决策、模型决策两块都保留；Q6 机制放 test-case-design 自身、照 SDD（主控记 BASE、送审版本提交、审查包 `BASE..HEAD`/`FIX_BASE..HEAD`、全量起始..HEAD），地图口径以 Q6 为准，与 coding-workflow 的冲突已定处理（改 `:98` 只留阶段结束提交、`:147` 记区间）；Q7 机械检查合进 `check_docs.py` 一个入口；Q8 不可行项结构归脚本、理由留语义判据。票 03/10 已按版本链改写。**票 07 结论已并入 01/02/03/04/05/06/08/09/10/11/12/15/16**；**票 01 原型已按票 07 重写并重跑通过**（19 步，design-out 独立 git 仓库，BASE/rev-1/rev-2 送审提交，check 单入口，完成准则固定 100%）。仍待定的机制问题：源码/依据内容变化如何触发复审（票 08/10）。
- **正在等用户回答、尚未拍板的问题**（按 `map.md` Notes 规则每次只问一个、给推荐答案；用户一次答了多个就记下已答部分接着问）。**当前顺序**（2026-12-29 用户指出「原型我还没确认」后调整）：先按票 01 确认清单 1→6 逐项确认原型，票 03 的方向 A/B 挪到清单问完后：
  1. **票 01 确认清单第 1 项：原型整体步骤划分（19 节，已按票 07 重写）与每步产物是否认可**（用户 2026-12-29 指出「原型我还没确认」，先确认原型；评审中用户已问两项：第 0 步测试依据是否向用户要、scope-baseline.json 三种源码全集口径是否合适，讨论与建议见票 01 `## Comments`；另讨论了第 6 步子代理要判断的内容（现行 7 条判据、首轮全量与增量范围）与理想模型，记录见票 03 `## Comments`；用户尚未拍板）。
  2. **Q2 源码全集口径**（票 01 确认清单第 2 项）：`dir-all`（推荐）/ `git-range` / `basis`。用户问过「划分口径的作用」，解释已记录在 [04-scope-baseline.md](issues/04-scope-baseline.md) 底部 `## Comments`，用户尚未拍板。
  3. **票 01 确认清单其余未答项**（清单见票 01 正文，按清单 1→6 顺序逐项问完，已答的 Q2 不重复问）：
     - 第 3 项：JSON 键名英文 snake_case（推荐）还是中文。
     - 第 4 项：是否保留同名 `.md` 渲染视图及是否严格按旧模板表头渲染（推荐保留并严格按旧模板表头，兼容 `skill-upper`）。
     - 第 5 项：`scope-baseline.json` 常驻产出目录还是临时目录（推荐常驻产出目录，随送审提交进版本链）。
     - 第 6 项：`landing-map.json` 作为落成阶段常驻产物是否认可（推荐认可）。
  4. **第 6 步语义复查总方向 A/B**（原第 1 条，等票 01 确认后再问）：A = 全量机械检查与对账 + 把受影响存量条目一并放进包的语义增量（**推荐 A**；基准以票 07 Q6 的 git 版本链送审版本为准，`BASE` / 送审版本 / `FIX_BASE`）；B = 全量机械检查与对账 + 每次全量语义复查（删掉增量跳过，仍用自包含审查包与脚本算覆盖率）。选项全文、推荐理由与「增量和存量关联」的完整讨论见 [03-review-step-redesign.md](issues/03-review-step-redesign.md) 底部 `## Comments`。用户答了先写进票 03 `## Comments`（标「用户已答」），等票 03 解锁处理时写进它的 `## Answer`（票 03 未解锁前不要把 `map.md` 的 `Decisions so far` 加上它）。
- **原型代码与最新讨论的差距（重要）**：`prototype/proto.py` 已按票 07 重写（完成准则固定 100%、check 单入口含范围对账/覆盖率/DEC git 基线、packet 按 git 版本链生成），但仍只实现「变更条目 + 直接引用旧条目（一层向下引用）」；票 03/08/10 讨论的补法——反向引用索引、同一 `TCOV` 核查组、`coverage_map` 对应行变化纳入范围、源码/依据变化触发复审、`check` 查正文编号必须写进引用字段——**尚未写进原型代码**。若用户要求把补法加进原型再评审，改 `prototype/` 下脚本并重跑 `build_demo.py`、`render_steps.py`；否则在票 03/04 决策时定，落地交给 coding-workflow。
- **评审素材（2026-12-29 新增）**：`context/ideal-review-and-gaps.md`（第 6 步独立复查的理想模型、现行做法、差距对照，未拍板）。
- **差距票（2026-12-29 建，未拍板）**：对应 `context/ideal-review-and-gaps.md` 差距 1–10，建票 `issues/07`–`16`，每票的问题、子问题、现状分析与推荐在各自正文与 `## Comments`：07=差距1 机械能判定的检查归脚本；08=差距2 口径一致的语义判据；09=差距3 取舍有记录与不可行项理由；10=差距4 增量按被改动波及的条目；11=差距5 自包含审查包与子代理输入契约；12=差距6 源码与测试全集的范围对账；13=差距7 已有用例入口的漏项兜底；14=差距8 落成对账（验收侧）；15=差距9 可判判据覆盖全部用例；16=差距10 模型驱动修改与检查不绑载体。
- **新会话接手步骤**：
  1. 读本文件（`map.md`）全文，再读票 01 全文与票 03、04 底部 `## Comments`。不必重读旧会话 transcript；原始事实核查需要时源会话 jsonl 在 `C:/Users/Administrator/.claude/projects/C--Study-work/b3dc91e2-6a35-49f2-9558-34264f70be1e.jsonl`。
  2. 从上节「正在等用户回答」里最先未答的一题接着问（一次一题、给推荐答案），不重复问已答的。
  3. 票类型为 `grilling` 的处理时按规则调用 `mattpocock-skills:grilling` 与 `mattpocock-skills:domain-modeling`（提问频率仍按本流程每次一题）。wayfinder 规则「一个会话最多 resolve 一张票（research 票除外）」照常遵守：用户换会话继续时，每个新会话推进并最多关闭一张票；关闭时在该票写 `## Answer`、改 `Status: resolved`，并在本文件 `Decisions so far` 追加一行「[票标题](链接)：一句话结论」。新能精确提问的 fog 从 `Not yet specified` 毕业成新票（先建票、后写 `Blocked by`）。
  4. 未拍板的讨论、用户回答进度一律追加到对应票文件底部的 `## Comments`（仓库 issue tracker 约定，见 `docs/agents/issue-tracker.md:11`），并同步更新本节；不要写进 `Decisions so far`。

## Decisions so far

（暂无已关闭的票；已关闭的票按「[票标题](issues/NN-slug.md)：一句话结论」追加在本节，详情只存在各票 `## Answer` 里。）
- [差距 1：机械能判定的检查归脚本](issues/07-gap-01-mechanical-checks.md)：机械可判的检查全归 `check_docs.py` 一个入口——完成准则固定 100%、脚本算 T/N 判 `N == T` 并删判据 7 与子代理结果段协议；DEC 只增不改保留（两块都留、编号 1 起连号）并改走 SDD 式 git 版本链（主控记 BASE、每轮送审前本地提交、审查包 `BASE..HEAD`/`FIX_BASE..HEAD`）；范围对账与不可行项结构归脚本、不可行理由留票 09。配套：coding-workflow 改「阶段结束提交、删阶段内不提交」与引用块记区间；票 03/10 的已审快照由版本链取代。

## Not yet specified

（属于本图范围、目前还不能精确成票的问题，随 frontier 推进毕业成票，毕业一个就从本节删掉对应项。）

- 判据文件 `review-criteria.md` 在去掉覆盖率重算条目后，各条对 JSON 字段、引用字段、审查包段名的具体改写，以及与 `文档模板.md` 中「判据落在哪一层」定义的分工（依赖票 02、03）。
- `文档模板.md`、`文档示例.md`、`流程.md`、`异常处理.md`、`README.md`（若含约定）与根 `GLOSSARY.md` 术语在 JSON 源 / 渲染视图下的同步范围与表述（依赖票 02）。
- 子代理 `model` 规则是否延续现行（默认 sonnet、用户指定才覆盖），以及重设计后的效果验收指标（包大小、子代理请求数/墙钟/读取文件数的对照口径，依赖票 03）。
- 若渲染视图不严格兼容旧模板，`skill-upper` 的 `SKILL.md`/`references/landing.md` 与 `coding-workflow` 测评分流条款要跟着改哪些句（依赖票 02、05）。
- 非标准项目布局下范围基线的配置方式：测试目录不叫 `tests`、源码目录不固定为 `src`、多语言测试项或测试文件命名非 `test_*.py`（依赖票 04）。
- 第 6 步临时材料目录放哪（现行系统临时目录与全局规则「临时文件统一放仓库根 `.tmp/`」的冲突怎么落）（依赖票 03）。

## Out of scope

- 在现行第 6 步方案上做局部补丁（只把 `--base` 改成上一轮提交、只改派单提示词要求定点读、只补一个测试文件清单检查等）——用户明确排除，要求重新设计。
- 压缩后 harness 重注入旧 handoff 参数导致岔路（诊断报告中的岔路事件，属 harness 层行为，不在本图改）。
- 修改第三方插件缓存、第三方 `superpowers` 源码、`evals/**/runs/` 历史跑测产物；调整 `effort`。
- 在本图内直接修改 `plugin/` 下的技能文件、agent 提示词或脚本（落地交给 coding-workflow 后续流程）。
