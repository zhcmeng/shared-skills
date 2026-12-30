# 地图：test-case-design 改六个 JSON 源与机械/语义复查重构

## Destination

把 `plugin/skills/test-case-design/` 的这次优化的全部决策定成无待定的决策：测评方案本体从六份 Markdown 换成六个 JSON 源；机械能判定的检查尽可能全部收给脚本一次查完；语义复查只保留全量审核和基于审核的修改的复审两种形态，交给照 SDD（`superpowers:subagent-driven-development`）方式工作的通用子代理执行。

本图 `Not yet specified` 清空、全部子票 `Status: resolved` 后，交接给用户按 `/shared-skills:coding-workflow` 流程继续走完需求、设计、实施、测评与交付落地。本 map 内只定决策，不直接修改任何技能正文文件（`plugin/` 下的文件）。

## Notes

### 术语（本图统一叫法）

- **测评方案 / 六个 JSON 源**：`test-case-design` 产出的六份方案文件，原为六份 Markdown，现定为六个 JSON（见票 02）。提到六份整体用「六个 JSON」或「测评方案」，避免写「六份 Markdown」指代新产出。
- **主控制**：调用 `test-case-design` 技能执行流程的当前会话主模型（即原 `SKILL.md` 里的「主流程」）。审核发现问题由主控制修复（不派修复子代理）。
- **通用子代理**：`Agent` 工具 `subagent_type: "general-purpose"` 派出的子代理，不再使用 `criteria-checker` 专用 agent 做测评方案复查。
- **全量审核**：范围为六个 JSON 全部条目的语义审核（按判据组拆成 N 个通用子代理 + 1 个整体审查子代理，见票 07）。
- **复审**：只指「基于审核的修改的复审」——上一次审核（全量审核或上一轮复审）报了不符合项、主控制修复后的复查（增量，用 git diff，只派 1 个新通用子代理）。不叫「增量审核」作独立场景，避免和需求补充混淆（见票 06）。
- **SDD**：`superpowers:subagent-driven-development`（本地参考版本路径 `C:/Users/GameZ/.claude/plugins/cache/superpowers-dev/superpowers/7.1.0/skills/subagent-driven-development/`，只作参考阅读，不修改它）。参考到的要点：每个任务新派子代理、不继承会话上下文；材料通过文件交接（brief、报告、diff 文件），子代理完整报告写文件、只回简短结论；子代理不派子代理；控制器负责派审查与裁决；修复后派收窄范围的复审（`re-review-prompt.md`）。

### 贯穿原则（用户原话）

- 审核效果优先于审核效率。
- 修改成本、实现工作量、文件数、耗时都不作选型依据，只看能不能真正满足需求。
- 把机械能判定的检查全部收给脚本（尽可能纳入脚本，不限于最初列举的几类）；语义复查交给照 SDD 方式工作的通用子代理。

### 提问与讨论方式

- 本图处于 `coding-workflow` 流程的 wayfinder 阶段：向用户提问**每次只问一个问题**，等用户回答后再问下一个，每题给推荐答案；用户一次回答了后面几题时，记下已答部分，从未答的问题接着问。
- 用户提出的方案想法默认是带进图讨论的设想，除非用户明确说已定案；推荐要基于审核效果独立分析。

### 新会话接续方法（用户将换会话继续）

1. 用户在新会话输入 `/mattpocock-skills:wayfinder`（`coding-workflow` 规定 wayfinder 必须由用户输入发起），并指明本图路径 `.scratch/test-case-design-json-sources/map.md`。本图已建好，进入 wayfinder 的 **Work through the map** 模式，处理 `Status: open` 的票。
2. **上次会话停在哪**：上一句对用户发出的问题还没得到回答——**语义判据 8 组与复审「限范围、不限判据」**（即票 [语义判据分组与全量/复审判据用法](issues/08-semantic-criteria-groups.md) 的待确认问题）。新会话开始时应先请用户回答这一题（若用户开场已经主动回答，按用户回答核对记录，不重复追问已答部分），写入票 08 的 `## Answer` 并把票 08 标 `Status: resolved`；同时按 wayfinder 规则把答案一行 gist 加进本文件 `Decisions so far`。
3. 处理完票 08 后，按 frontier（`Status: open` 且所有 `Blocked by` 列出的票都已 `resolved`）顺序处理剩余 open 票：03、04（票 03 resolved 后解锁）、09（票 08 resolved 后解锁）、10（票 09 resolved 后解锁）。
4. wayfinder 原文规则是「一次会话最多 resolve 一张票（research 票除外）」；**若用户明确指示在一个会话里连续处理多张 open 票，按用户当次指示办**。每票解决时：把答案写在票尾 `## Answer` 下、`Status` 改 `resolved`，并在本文件 `Decisions so far` 追加一行链接索引；过程中新浮现的精确问题建新票（先建票再连 blocking 边），不能精确成票的写进 `Not yet specified`。
5. 全部票 `resolved` 且 `Not yet specified` 无待定项后，向用户报告地图完成，交接回 `/shared-skills:coding-workflow` 需求环节（需求环节仍按 `coding-workflow` 规则写 `requirements.md` 与 `nonfunctional-requirements.md`，并向用户询问 skill-judge 与测评是否进行，本图不代答这两项）。两张需求文档要把本图各票 `## Answer` 作为已定决策输入，不重复问用户已拍板的事项。

### 防上下文污染规则（用户明确要求）

- **禁止读取 `git log` 中关于 `3cfc5e8`（提交哈希 `3cfc5e89594c7391f38d57f38b73b38a23bdb30d`）的提交说明、删除内容、被删的地图与 `issues/`、以及原型 HTML 里除六份 JSON 之外的正文/设计说明**。用户明确说过这会污染上下文。
- 唯一允许参考的来源：被删原型中那 **6 份基线 JSON 的格式**（已抽好放在 [context/prototype-json-formats.md](context/prototype-json-formats.md)，含字段表和最小骨架示例）。
- 如确需核对某个 JSON 原文细节：派子代理用 `git -C C:/Study/shared-skills show 3cfc5e89594c7391f38d57f38b73b38a23bdb30d~1:.scratch/test-design-redesign/prototype-7tech/prototype.html` 只定点抽取 `<summary>` 为 `model`/`case`/`proc`/`data`/`env`/`dec` 的 `<pre>` 块 JSON，只回格式，不带回其它任何内容。不要去读 `issues/`、`map.md` 或页面其它部分。

### 已定边界与不碰清单

- 只改 `C:\Study\shared-skills` 仓库内自有资产。不碰第三方插件源码（含 `superpowers`）、插件缓存目录（`C:\Users\GameZ\.claude\plugins\cache\`）、历史跑测产物 `evals/**/runs/`。
- **不管存量、只管后面新的，不写转换脚本**（用户原话）：技能不做旧六份 Markdown 方案的迁移、不在旧 Markdown 方案上原地补改；产出只写新的六个 JSON。用户手上已有一组用例时，把用例当输入材料按新格式整理成六个 JSON（属从零/补齐成新 JSON，不是编辑存量 Markdown 文件）。
- **不改 `numbering-manager` 技能本身**（票 05 已定，`test-case-design` 编号自管）。
- **不删除、不修改 `plugin/agents/criteria-checker.md`**：`coding-workflow` 阶段 1/2 技术检查仍在用这个 agent，只是 `test-case-design` 不再派它。
- 术语与 ADR：按 `coding-workflow` 规则后续在需求环节/设计阶段发起 `mattpocock-skills:domain-modeling`。本图阶段不擅自改根 `GLOSSARY.md`（除非用户明确要求）。根 `GLOSSARY.md` 既有词汇（测评方案、测试覆盖项 TCOV、测试用例 TC、测试规程 TP、判据、判官、被测、测试项等）沿用；六份 JSON 的文档中文名仍叫「测试模型规格说明、测试用例规格说明、测试规程规格说明、测试数据需求、测试环境需求、决策依据」。

### 周边资产事实（本图核对过，供后续 coding-workflow 参考）

- `plugin/skills/coding-workflow/SKILL.md`：只有 3 处顺带写了字面「六份」（约第 149、214、274 行：「既有测评方案的随实现更新（六份）」「`test-case-design` 的六份」「六份按 `test-case-design` 的产出表」），其余写的是「按 `shared-skills:test-case-design` 设计；文件名与内容按它的产出表，调用时读该技能，不在本技能里重复」。改成六个 JSON 后「六份」数量不变，该技能基本无需改动（若改个别措辞属连带改动，由 `coding-workflow` 判断）。
- `plugin/skills/nonfunctional-requirements/SKILL.md` 只在分工处提一句 `test-case-design`，与产出格式无关，不用改。
- `numbering-manager` 现状：`scripts/numbering.py` 读配置 `documents`（六个 `.md` 名）并按 `define`（`headings`/`bold`/`table_columns`）解析 Markdown 认编号定义处。改为 JSON 后它读不到条目，故票 05 定为 `test-case-design` 编号自管。
- 仓库现有引用六个 `.md` 文件名的资产（按用户「不管存量」与流程分工，技能侧不做迁移；测试断言与脚本单测随实现怎么改，归后续 `coding-workflow` 的开发/测评阶段）：
  - `tests/test-case-design/test_check_docs.py`、`tests/test-case-design/test_example.py`；
  - `evals/test-case-design/`（`eval.yaml`、若干 `eval.*.yaml`、`cases/*.yaml` 断言含 `.md` 文件名，以及 `test-case-design/` 目录下的六份 `.md` 与 `numbering.json`）；
  - `evals/architecture-design/test-case-design/Decision Basis.md`、`evals/requirements-doc/test-case-design/Decision Basis.md`。
- `checks/verify.d/90-test-case-design.sh`：跑 `tests/test-case-design/test_*.py`（要求至少一份测试）、有 `skill-up` 时对 `evals/*/*.yaml` 跑 `skill-up validate`、禁止测试材料进 `plugin/skills/*/`、检查 `evals/*/test-case-design/` 存在时同批 `eval.yaml` 必须存在。
- 技能包 README：按用户全局规则 `readme-purpose-only.md`，技能 README 只留一句话写清作用；后续实施涉及 `plugin/skills/test-case-design/README.md` 时照此精简到一句话（它不属于 skill-judge 目标）。
- 版本号：按仓库 `CLAUDE.md`，改动 `plugin/` 下内容要抬版本号；本次产出文件名与格式改变属于对原有内容的修改（非新增技能/hook/状态栏功能），抬最后那位；交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处版本号一起抬一致，一批内容共用一个号。
- 技能内预计随 JSON 化同步修改的文件（地图只记范围事实，具体行文归 `coding-workflow` 设计与实施）：`SKILL.md`、`references/文档模板.md`（改为六份 JSON 字段 schema 与各字段填写口径，保留原栏目对「前置条件/输入/预期结果」等写法要求——它们是语义判据的依据）、`references/文档示例.md`（可用原型基线六份 JSON 为底改写）、`references/流程.md`（「栏/表/对应表/覆盖率自检表」等说法改 JSON 键名与对应关系）、`references/覆盖率与完成准则.md`（保留 C=N÷T、各门 N/T 算式与 100% 准则口径供脚本实现，删「独立复查子代理计算与返回结果段、写入覆盖率自检表」等流程描述）、`references/review-criteria.md`（重写为纯语义判据文件）、`references/异常处理.md`（第 6 步报错分流同步）、`references/技术选型与组合.md` 与 `references/技术/*.md`（核对引用产出文件名/栏名处改 JSON 字段名；技术文件算例简表注明产出照 JSON schema）、`scripts/check_docs.py`、`scripts/review_prep.py`、`numbering.json`。
- 提交规范：本地 `git commit` 提交信息写中文，不加 `Co-Authored-By` 等 AI 署名；只本地提交，不 `push`。

## Decisions so far

- [地图终点与改动边界](issues/01-goal-and-scope-boundary.md): 地图只定决策、交后续 coding-workflow 落地；主体改 test-case-design；不管存量、不写转换脚本，不碰第三方与缓存。
- [方案本体换成六个 JSON、Markdown 不留](issues/02-json-only-six-deliverables.md): 产出只有六个 JSON，一一对应原六份文档；Markdown 不作交付也不作生成件。
- [编号在 test-case-design 内自管](issues/05-numbering-self-managed.md): 取号/查号/派目录名收进 test-case-design 自己的脚本直接读 JSON 的 id，不改 numbering-manager；目录名不存进 JSON。
- [全量审核与复审两种场景](issues/06-full-review-and-rereview-modes.md): 语义审核只有全量审核与基于审核修改的复审两种；需求补充、按跑测证据改等非复审修改一律全量审。
- [全量审核采用主控制直派的 N+1 结构](issues/07-full-review-n-plus-1.md): 主控制直派 N 个判据组子代理加 1 个整体审查子代理，文件交接、脚本差集对账查漏审，整体审查回来前主控制不改 JSON。

## Not yet specified

暂无尚未能精确写成票的模糊决策：当前已知未决项均已建成 open 票（03、04、08、09、10），其解锁关系见各票 `Blocked by`。若处理 open 票时浮现新的模糊领域，再写入本节；该节清空且全部票 resolved 后地图完成。

## Out of scope

- 旧六份 Markdown 方案的迁移工具、Markdown 转 JSON 转换脚本、在旧 Markdown 文件上原地维护的功能（用户明确「不管存量，只管后面新的。不写转换脚本」）。
- 具体脚本代码实现、模块内函数划分、`SKILL.md` 与各 `references/` 的具体行文改写（属后续 `coding-workflow` 的设计与开发阶段，不在本图内写交付物）。
- 对本技能在 coding-workflow 中的 skill-judge 是否进行、测评是否进行的取舍（由后续 coding-workflow 需求环节按流程询问用户）。
