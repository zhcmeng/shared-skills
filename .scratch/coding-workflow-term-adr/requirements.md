# 需求：在 coding-workflow 流程中增加术语与 ADR 维护

## Status

ready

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

## 范围外

| 项 | 内容 |
|:---|:---|
| 未挑中的 skill-judge 现状问题 1 | 第 5 节技术检查（`SKILL.md:141`、`152`、`164`）、状态（`142`、`153`）、不适用（`144`、`155`）段落重复——未挑中，不修。 |
| 未挑中的 skill-judge 现状问题 2 | description 缺使用场景（WHEN，`SKILL.md:3`）——未挑中，不修。 |
| 未挑中的 skill-judge 现状问题 3 | 多处禁令没写原因（`SKILL.md:140`、`151`、`141`、`152`、`164`、`168`）——未挑中，不修。 |
| 未挑中的 skill-judge 现状问题 4 | 「写 `plan.md`」（`SKILL.md:118`）引用第 5 节职责清单（`SKILL.md:147`、`158`）、读到这里要往后翻——未挑中，不修。 |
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
| 技能类需求判断 | 本需求是技能类需求：修改已有技能 `plugin/skills/coding-workflow/`（改 `SKILL.md`）。已按 `shared-skills:skill-judge` 判据核对现状出问题清单（4 条），用户全部未挑中，记入范围外。 |
| `plugin/skills/coding-workflow/SKILL.md` | 按范围内各项修改第 3、4、5、6 节与第 4 节第 9 条末尾、交付前复查末尾；只写「通过 Skill 工具发起 `mattpocock-skills:domain-modeling`」，不写该技能的判据、触发条件、格式或产物路径；不新增阶段类型，不改 `plan.md` 的阶段结构；「适用」分支才调用，不适用分支不调。 |
| `references/` | 本次不改 `references/`。 |
| 旧记录两处 | 只改 issue 21 的 `## Comments` 与旧地图第 42 行行末括注，文字按对应决策票的 Answer；别处不动。 |
| 版本号 | 交付前按仓库约定抬插件版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 一致（抬最后一位）。 |
| 交付前复查 | 按 `shared-skills:skill-judge` 复查改动后的 coding-workflow 技能包：本次新引入的问题必须修掉；未挑中的旧问题只记录、不修。 |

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
