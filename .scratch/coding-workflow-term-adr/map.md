# 地图：在 coding-workflow 流程中增加术语与 ADR 维护

Label: wayfinder:map

## Destination

在 `plugin/skills/coding-workflow/SKILL.md` 的流程中增加术语与 ADR 的维护：四处调用 `mattpocock-skills:domain-modeling` 的调用点、写法与第 6 节约定定下，足以交给后续 coding-workflow 进入需求与实施。本轮只做决策，不改技能文件。

后续追加：修掉交付前复查列出的 4 条旧 skill-judge 问题（description 缺 WHEN、禁令没写原因、第 5 节重复段落、「写 plan.md」引用职责清单要往后翻），作为阶段 4.1；不抬版本号。

## Notes

- 用户 2026-12-21 澄清：`.scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md` 里 2026-12-15 的决定针对术语表的**位置**（原计划把 `glossary.md` 放进 `.scratch/<effort>/` 产物树，位置不对），不是禁止 `coding-workflow` 处理术语、ADR。这次恢复流程里对 `mattpocock-skills:domain-modeling` 的调用与它不冲突。
- 已确认前提（2026-12-21，用户）：
  - 范围：只改 `plugin/skills/coding-workflow/SKILL.md`（必要时含它引用的 `references/`）；另外修订旧记录两处：`.scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md` 的 `## Comments` 追加 2026-12-21 修订说明、`.scratch/coding-guidance-skills/map.md:42` 行末加括注。旧 effort 的 `requirements.md`、`plan.md`、`stages/stage-design-16.md` 的历史字句不动。
  - 调用点四处，只写「通过 Skill 工具发起 `mattpocock-skills:domain-modeling`」，不写该技能的判据、触发条件、格式或产物路径（票 25：引用其他技能的内容时只写读哪门技能、哪一节或哪个文件，不复述内容）：
    1. 第 4 节需求环节新增一条（两份需求文档定稿前）；
    2. 第 5 节架构设计「适用」分支冻结前；
    3. 第 5 节高层设计「适用」分支冻结前；
    4. 第 5 节开发阶段设计文档用户批准前。
  - 不加测评阶段，不加交付前复查。
  - 调用时机：需求环节与各设计阶段中按 `mattpocock-skills:domain-modeling` 的说明使用它；冻结/批准前必须通过 Skill 工具发起一次（不管过程中有没有调过）。
  - 第 3 节总流程图同步更新（票 23：调用顺序以图为核心，第 1 节的调用顺序图是顺序的唯一来源，改流程先改图）。
  - 第 6 节产物树保持原样；树外加「术语表与 ADR 由 `mattpocock-skills:domain-modeling` 维护，位置与格式按它的规则」；读侧把「探索代码前读 `docs/agents/domain.md`」并进现有的「读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`」约定，只加一个指针，不写两份文件的规则内容。
  - 不改 `docs/agents/domain.md`、常驻规则（`plugin/rules/mattpocock-skills.md` 与 `.claude/rules/` 的同步副本）、`evals/coding-workflow-rules/`、`checks/verify.d/95-coding-workflow-skill.sh`；评测与校验留到后续 coding-workflow 的测评阶段处理。
- 环境事实：`evals/coding-workflow-rules/eval.yaml` 的 `skills:` 清单目前没有装 `mattpocock-skills:domain-modeling`；后续测评阶段若为四处调用加评测，需要把它加进清单。
- 相关技能：`mattpocock-skills:domain-modeling`（`SKILL.md`、`GLOSSARY-FORMAT.md`、`ADR-FORMAT.md`）、`shared-skills:skill-judge`。相关文件：`plugin/skills/coding-workflow/SKILL.md`、`docs/agents/domain.md`。
- 触发：用户要求把术语与 ADR 的维护加进 `coding-workflow` 流程。
- 已确认前提（2026-12-22，用户）：把交付前复查列出的 4 条旧 skill-judge 问题并入本需求，新增阶段 4.1 修复；不抬版本号；修法见 [交付前复查 4 条旧问题的修法](issues/08-fix-old-review-issues.md)。

## Decisions so far

- [四处调用点在 SKILL.md 正文里的写法、位置与顺序](issues/01-call-site-wording-and-order.md): 第 4 节需求环节新增第 10 条（写两份文档后、判定完成条件前）；第 5 节架构设计、高层设计、开发各新增一条编号条目（写设计文档后、技术检查前），顺序为写设计文档 → 调 `domain-modeling` → 技术检查 → 用户批准 → 冻结 / `writing-plans`；统一句式为「通过 Skill 工具发起 `mattpocock-skills:domain-modeling`…按它的说明使用」；调用引发的用词修改在技术检查前改完，之后不为此重走；不留记录。
- [第 3 节总流程图怎么标出四处调用点](issues/02-flow-diagram.md): 需求环节块末尾加一行「术语与 ADR：两份需求文档写完后、判定完成条件前，通过 Skill 工具发起 mattpocock-skills:domain-modeling」；阶段 1、阶段 2 的「适用」分支写文档与 builder check 之间各加一行；开发阶段写设计文档与 builder check 之间加一行；四处写在各自位置，不写在图下的共同行；图与正文用同一关键词，改顺序先改图再对齐正文，不加校验脚本。
- [第 6 节产物树外的说明与读侧约定怎么写](issues/03-section6-conventions.md): 「测评设计文档不在本树内」之后加一条「术语表与 ADR 不在本树内：由 `mattpocock-skills:domain-modeling` 维护，位置与格式按它的规则」；读侧一条并成「读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`，按它的约定建地图与决策 ticket；探索代码前读 `docs/agents/domain.md`，按两份文件的约定做」；多上下文细节不写。
- [旧决定（issue 21 与旧地图）的修订文字](issues/04-old-decision-amendments.md): issue 21 的 `## Comments` 追加 2026-12-21 修订（「完全不涉及术语表」「不再写什么时候调 domain-modeling」作废，位置规则仍有效，指向新地图）；旧地图第 42 行行末加括注（恢复调用 domain-modeling，位置仍按它的规则，链接新地图）；两处 Status 保持原值；旧 effort 5 处历史字句不动。
- [domain-modeling 缺失或不可读时怎么办](issues/05-domain-modeling-unavailable.md): 不为 `domain-modeling` 单写不可用规则；上游 `wayfinder` 已依赖同一个 `mattpocock-skills` 插件；通用规则见下。
- [去掉 skill-judge 缺失或文件不可读的处理](issues/06-remove-skill-judge-unavailable.md): 删掉第 4 节第 9 条末尾关于 skill-judge 技能缺失或文件不可读的整段（`SKILL.md:112`）与交付前复查末尾的「判据读不到时按第 9 条末尾处理。」（`SKILL.md:130`）；不可用处理改由通用规则覆盖。
- [skill 不可用时按统一表述](issues/07-unavailable-skill-generic-rule.md): 第 4 节总则末尾加一条通用规则「本流程用到的任一技能不可用（缺失或文件不可读）时，直说哪个技能不可用及原因，停止这一步，不静默跳过。」；适用于本流程用到的任一技能；不写逐技能的阻塞后果，不写补做。
- [交付前复查 4 条旧问题的修法](issues/08-fix-old-review-issues.md): description 只补「什么时候用」与边界；删掉「不通过 Skill 工具发起开发阶段的设计流程与实施计划流程」「不产出 `stages/stage-design-1/2.md` 与对应实施计划」与「不新增停止条件」；三处技术检查的「不新增流程节点，不新增审查技能」补原因；第 5 节技术检查、状态、不适用的公共规则抽到第 5 节开头、各节引用并保留差异；架构层与高层层职责清单写到第 4 节「写 `plan.md`」一条，删掉第 5 节两条「职责清单」条目。

## Not yet specified

（暂无）

## Out of scope

- 改 `plugin/skills/coding-workflow/SKILL.md`（及 `references/`）之外的文件：`docs/agents/domain.md`、`plugin/rules/mattpocock-skills.md`（含 `.claude/rules/` 副本）、其他技能。
- 改 `evals/coding-workflow-rules/` 与 `checks/verify.d/95-coding-workflow-skill.sh`：留到后续 coding-workflow 的测评阶段。
- 改旧 effort 的历史文档（`.scratch/coding-guidance-skills/requirements.md`、`plan.md`、`stages/stage-design-16.md`）。
- 在测评阶段或交付前复查加调用点。
- 改其他技能里调用 `domain-modeling` 的流程（`wayfinder`、`improve-codebase-architecture`、`grill-with-docs`、`triage` 等）。
