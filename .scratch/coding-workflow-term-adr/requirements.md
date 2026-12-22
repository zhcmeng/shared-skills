# 需求：在 coding-workflow 流程中增加术语与 ADR 维护

## Status

needs-info

（2026-12-22 追加：新增阶段 4.1「修 4 条旧 skill-judge 问题」的范围，原范围外的 4 条旧问题移入范围内；待用户核对后恢复 `ready`。）

## 范围内

| 项 | 内容 |
|:---|:---|
| 四处调用点 | `plugin/skills/coding-workflow/SKILL.md` 在四处通过 Skill 工具发起 `mattpocock-skills:domain-modeling`：第 4 节需求环节新增第 10 条（两份需求文档写完后、判定完成条件前）；第 5 节架构设计「适用」分支冻结前；第 5 节高层设计「适用」分支冻结前；第 5 节开发阶段设计文档用户批准前。 |
| 调用时机与句式 | 需求环节与各设计阶段中按 `mattpocock-skills:domain-modeling` 的说明使用它；冻结/批准前必须通过 Skill 工具发起一次，不管过程中有没有调过。第 5 节三处统一句式：「术语与 ADR：写设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），按它的说明使用。」需求环节的句子：「术语与 ADR：两份需求文档写完后、判定完成条件前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`，按它的说明使用。」 |
| 调用后的用词修改 | 调用引发的设计文档用词修改在进入技术检查前改完；技术检查通过、用户批准后不为此重走；之后若还要改设计文档，按各阶段现行的退回规则处理（阶段 1、2 退回 `draft` 重走技术检查与用户批准；开发阶段按既有规则重走检查与批准）。不留记录：设计文档与产物里不加字段、不建文件。 |
| 第 3 节总流程图 | 四处写在各自位置：需求环节块末尾 1 行（`术语与 ADR：两份需求文档写完后、判定完成条件前，通过 Skill 工具发起 mattpocock-skills:domain-modeling`）；阶段 1、阶段 2「适用」分支的写文档与 builder check 之间各 1 行；开发阶段的写设计文档与 builder check 之间 1 行；不写在图下的共同行。图与正文用同一关键词 `mattpocock-skills:domain-modeling`；不新增校验脚本。 |
| 第 6 节产物与读侧 | 产物树不改；「测评设计文档不在本树内」之后加一条「术语表与 ADR 不在本树内：由 `mattpocock-skills:domain-modeling` 维护，位置与格式按它的规则。」；读侧一条并成「读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`，按它的约定建地图与决策 ticket；探索代码前读 `docs/agents/domain.md`，按两份文件的约定做。」；不写多上下文细节。 |
| 旧记录修订 | 在 `.scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md` 的 `## Comments` 追加 2026-12-21 修订说明；在 `.scratch/coding-guidance-skills/map.md` 第 42 行行末（链接之后）加括注；文字按决策票《旧决定（issue 21 与旧地图）的修订文字》的 Answer。两处 Status 保持原值；旧 effort 的 `requirements.md`、`plan.md`、`stages/stage-design-16.md` 同句不动。 |
| 删除 skill-judge 不可用处理 | 删掉 `SKILL.md:112` 第 4 节需求环节第 9 条末尾关于 skill-judge 技能缺失或文件不可读的整段，以及 `SKILL.md:130` 交付前复查末尾的「判据读不到时按第 9 条末尾处理。」。 |
| 通用不可用规则 | 第 4 节「总则」末尾加一条：「本流程用到的任一技能不可用（缺失或文件不可读）时，直说哪个技能不可用及原因，停止这一步，不静默跳过。」适用于本流程用到的任一技能；不写逐技能的阻塞后果，不写「可用后补做」。 |
| 修复旧问题 1：description 补使用场景与边界 | `SKILL.md:3` 的 description 补「什么时候用」与边界，其余不动；具体措辞按阶段 4.1 设计。 |
| 修复旧问题 2：删遗留禁令并补原因 | 删掉 `SKILL.md:145`、`157` 末尾的「不通过 Skill 工具发起开发阶段的设计流程与实施计划流程，不产出 `stages/stage-design-1.md` 与对应实施计划」（高层设计同，对应 `stage-design-2.md`）与 `SKILL.md:176` 的「不新增停止条件，」；三处技术检查（`147`、`159`、`172`）的「不新增流程节点，不新增审查技能」补原因：技术检查借用 brainstorming 的 builder check，不另设环节或技能。 |
| 修复旧问题 3：第 5 节公共规则合并 | 把技术检查、状态（阶段 1、2 共用）、不适用（阶段 1、2 共用）三类公共规则各写一次到第 5 节开头；三个阶段小节里的条目改为一句话指向公共段，只保留各节差异（阶段 1、2 是冻结前做、开发是 `writing-plans` 之前做；各自的职责维度）。 |
| 修复旧问题 4：职责清单提前 | 把架构层与高层层的职责清单写到第 4 节「写 `plan.md`」那一条里就地定义；删掉第 5 节两节末尾的「职责清单」条目；状态一段里对职责维度的列举改为引用这份定义。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 超出技能正文的改动 | 不改 `docs/agents/domain.md`、常驻规则（`plugin/rules/mattpocock-skills.md` 与 `.claude/rules/` 副本）、`evals/coding-workflow-rules/`、`checks/verify.d/95-coding-workflow-skill.sh`；不新建技能或命令。 |
| 旧 effort 历史文档 | 不改 `.scratch/coding-guidance-skills/requirements.md`、`plan.md`、`stages/stage-design-16.md` 的同句。 |
| 其他调用点 | 不在测评阶段或交付前复查加调用点；不改 `wayfinder`、`improve-codebase-architecture`、`grill-with-docs`、`triage` 等技能里调用 `domain-modeling` 的流程。 |
| 不可用处理 | 不为 `domain-modeling` 单写不可用规则；不写逐技能阻塞后果或「可用后补做」。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 用户运行 `/shared-skills:coding-workflow` 主持需求 | 走到需求环节与三个阶段（架构设计、高层设计、开发的「适用」路径）时，按四处调用点通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；第 3 节的图与第 6 节的读侧约定同时生效。 |
| 本流程用到的任一技能不可用 | 触发第 4 节总则的通用规则：直说哪个技能不可用及原因，停止这一步，不静默跳过。 |

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 输入 | 本需求没有输入。 |
| 改动的文件 | `plugin/skills/coding-workflow/SKILL.md`；旧记录两处：`.scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md`、`.scratch/coding-guidance-skills/map.md` 第 42 行。 |
| 适用技能范围 | 「任一技能」指本流程用到的全部技能（`shared-skills:*`、`mattpocock-skills:*`、`superpowers:*` 等）。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| 技能类需求判断 | 本需求是技能类需求：修改已有技能 `plugin/skills/coding-workflow/`（改 `SKILL.md`）。已按 `shared-skills:skill-judge` 判据核对现状出问题清单（4 条）；4 条旧问题在阶段 4.1 修（见范围内）。 |
| `plugin/skills/coding-workflow/SKILL.md` | 按范围内各项修改第 3、4、5、6 节与第 4 节第 9 条末尾、交付前复查末尾；只写「通过 Skill 工具发起 `mattpocock-skills:domain-modeling`」，不写该技能的判据、触发条件、格式或产物路径；不新增阶段类型，不改 `plan.md` 的阶段结构；「适用」分支才调用，不适用分支不调。 |
| `references/` | 本次不改 `references/`。 |
| 旧记录两处 | 只改 issue 21 的 `## Comments` 与旧地图第 42 行行末括注，文字按对应决策票的 Answer；别处不动。 |
| 阶段 4.1 | 按决策票《交付前复查 4 条旧问题的修法》（`issues/08-fix-old-review-issues.md`）与范围内 4 条修法改 `SKILL.md`；类型为开发；不改版本号。 |
| 版本号 | 原阶段 4 已按仓库约定把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 抬到 1.46.2（一致）；阶段 4.1 不再抬版本号（用户 2026-12-22 定）。 |
| 交付前复查 | 阶段 3 改完按 `shared-skills:skill-judge` 复查（本次新引入的问题必须修掉，4 条旧问题记入阶段 4.1）；阶段 4.1 改完再按同判据复查：这 4 条旧问题不再成立，且新引入的问题为零。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 走到需求环节 | 两份需求文档写完后、判定完成条件前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`，按它的说明使用。 |
| 走到阶段 1、2 的「适用」分支 | 写完设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），再进 builder check → 用户批准 → 冻结。 |
| 走到开发阶段 | 写完 `stages/stage-design-N.md` 后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`，再进 builder check → 用户批准 → `writing-plans`。 |
| 看第 3 节图与第 6 节 | 图里四处调用点齐全；产物树外有术语表与 ADR 的说明；读侧有一条带两个指针的约定。 |
| 读旧记录 | issue 21 的 Comments 与旧地图第 42 行有 2026-12-21 修订说明，指向新地图。 |
| 本流程用到的任一技能不可用 | 直说哪个技能不可用及原因，停止这一步，不静默跳过。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 调用后术语表或 ADR 牵动设计文档用词 | 在进入技术检查前改完；技术检查通过、用户批准后不为此重走；之后若还要改设计文档，按各阶段现行退回规则处理。 |
| 阶段 1、2 判为不适用 | 不调用 `mattpocock-skills:domain-modeling`。 |
| 任一技能不可用 | 直说哪个技能不可用及原因，停止这一步，不静默跳过。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 正文四处调用点与通用规则 | `SKILL.md` 第 4 节需求环节新增第 10 条、第 5 节架构设计/高层设计/开发各新增一条编号条目、第 4 节总则末尾有通用不可用规则；统一句式与对应决策票的 Answer 一致；不写 `domain-modeling` 的判据、触发条件、格式或产物路径。 |
| 第 3 节图 | 四处调用点按决策票《第 3 节总流程图怎么标出四处调用点》的 Answer 写入图的对应位置，图与正文用同一关键词。 |
| 第 6 节与删除项 | 树外说明与读侧合并句按决策票《第 6 节产物树外的说明与读侧约定怎么写》的 Answer；`SKILL.md:112` 整段与 `SKILL.md:130` 句尾已删。 |
| 旧记录 | issue 21 与旧地图修订按决策票《旧决定（issue 21 与旧地图）的修订文字》的 Answer 写入；旧 effort 5 处历史字句未动。 |
| 检查 | `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow` 无坏链；`bash checks/verify.sh --changed` 通过。 |
| 交付前复查 | 按 `shared-skills:skill-judge` 判据复查改动后的技能包：本次新引入的问题为零。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号一致并已抬升（最后一位）。 |
| 阶段 4.1 旧问题 1–4 | `SKILL.md` 按决策票《交付前复查 4 条旧问题的修法》的 Answer 修完：description 含「什么时候用」与边界；两处遗留禁令与「不新增停止条件，」已删；三处技术检查含原因；第 5 节公共规则在第 5 节开头各写一次、三节条目引用并保留差异；职责清单在第 4 节「写 `plan.md`」一条、第 5 节两节不再有「职责清单」条目。 |
| 阶段 4.1 复查 | 按 `shared-skills:skill-judge` 判据复查改动后的技能包：4 条旧问题不再成立，且本次新引入的问题为零。 |
| 阶段 4.1 检查 | `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow` 无坏链；`bash checks/verify.sh --changed` 通过。 |
| 阶段 4.1 版本号 | 版本号保持 1.46.2 不变。 |
