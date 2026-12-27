# 独立复查的承载形态

Type: grilling
Status: resolved

## Question

第 6 步独立复查现在由主模型当场写一份派单 prompt、用 `Agent` 工具派一个通用子代理执行，能加的工具约束只有 prompt 里的文字。姊妹图 `builder-check-review` 已把阶段 1、2 的技术检查改成插件自定义 agent `criteria-checker` 承载并通过实测验证。本票定：第 6 步独立复查是否也改成插件自定义 agent 承载，还是复用 `criteria-checker`，还是维持现状？

处理前必读：
- 本图 [map.md](../map.md) 的 Notes 里「姊妹图 builder-check-review 已落地」一条；
- `../../../plugin/agents/criteria-checker.md`（插件 agent 现状：frontmatter、输入参数、返回格式）；
- `../../../plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`（宿主侧派单、分拣、判据导出）；
- 姊妹图 [阶段 1/2 设计审核形态与契约](../../builder-check-review/issues/06-stage12-review-skill.md) 的「已确认的子决策」与 `## Answer`（形态选型与机制实测）。

### 已核实的先例与机制事实

- `criteria-checker` 是插件自定义 agent（`plugin/agents/criteria-checker.md`）：frontmatter 写死 `tools: Read, Grep, Glob`、`model: sonnet`、`omitClaudeMd: true`；宿主用 `Agent` 工具的 `subagent_type: "shared-skills:criteria-checker"` 派发，派单消息只给路径参数与判据文件路径，不传 `model`。
- 实测（`../../builder-check-review/context/criteria-checker-verify.json`）：`tools` 硬锁生效（子代理可调工具列表里没有 Bash，无法调用）；`omitClaudeMd: true` 生效（子代理读不到项目 `CLAUDE.md` 与用户规则）；`model: sonnet` frontmatter 生效（调用方不传 `model` 时实跑 `claude-sonnet-5`，`CLAUDE_CODE_SUBAGENT_MODEL=haiku` 未影响它）。别名到后端的映射因机器的代理路由而异。
- `criteria-checker` 定位是通用判据核对器：能力与调用分开，传哪份判据文件就按哪份核对；它只认两种判据文件形制（带档位分组、总则 + 编号条目「要回答/合格」），其它形制回一行「判据文件格式不支持核对」并停下。
- 提交 `617bb21` 移除了它的复检：只派一次，不符合项分拣后交用户批准。
- 它的返回契约：有不符合项只输出 4 行块（判据 / 位置 / 问题与依据 / 改法要点），不设严重度；全部合格只回一行 `判据核对通过`；不写核对过程、不复述判据原文、不大段摘抄原文、不逐条给合格项写理由、不加合格总结。

### 已确认的子决策（逐轮与用户确认）

1. **承载形态（用户回 `OK` 确认）**：复用现有 `criteria-checker`（候选 B）。把四段复查正文整理为一份判据文件（总则 + 编号条目「要回答 / 合格」），第 6 步派 `criteria-checker` 按该判据文件核对六份测评方案；不新建 agent。
2. **四段复查正文的落点（用户回「A，但是不要出现重复，也需要注意能被引用到」确认）**：新建 `plugin/skills/test-case-design/references/review-criteria.md` 放四段改写后的条目；`test-case-design/SKILL.md` 第 117–123 行原文删去，不保留第二份，也不在 `SKILL.md` 里复述 `criteria-checker` 已有的规则；第 115 行与第 57 行主流程表第 6 行改为指向该文件并写明派 `criteria-checker`（`Agent` 工具，`subagent_type: "shared-skills:criteria-checker"`）、传六份测评方案路径与 `references/review-criteria.md`；覆盖率计算仍留主流程。文件放在技能自己的 `references/` 下，引用写法照 `test-case-design/SKILL.md` 现用的相对写法 `references/<文件名>`；`include.json` 已含 `plugin/skills/test-case-design` 整目录，新文件随包发出。判据文件的条目怎么切、原文取舍按票 01 的结论写，本票只定落点。

### 需要定的子问题

1. **承载形态**（本票核心，票 02、04、05 都等它的结论）：
   - A：新做一个插件自定义 agent（`plugin/agents/<英文名>.md`），专做第 6 步独立复查。工具硬锁（无 Bash、无 Write）、`model` 固定、`omitClaudeMd: true` 照 `criteria-checker` 先例。代价：新增一个 agent 文件、`include.json` 要加路径、要定 `name` 与 `description`。
   - B：复用现有 `criteria-checker`：把四段复查正文改写成它认得的判据文件形制（总则 + 编号条目「要回答/合格」），放进 `test-case-design/references/` 随派单传入。它的 4 行块返回格式与独立复查要的「哪份文档、哪一条、为什么」接近，工具与 `model` 也已固定。代价：四段复查正文是写给「逐条读着问」的连续文字，要改写成条目形制，「判据/位置/问题与依据/改法要点」字段与独立复查所需「哪份文档、哪一条、为什么」要对齐，还要确认它的 `description` 与定位不会被「独立复查」的用途撑歪。
   - C：维持现状（主模型当场写派单 prompt 派通用子代理），只把派单模板与工具禁令写死在 `test-case-design` 正文里。代价：放弃工具硬锁与固定 `model`，票 04 的候选 A（禁用 Bash）只能靠 prompt 文字，实测已有被绕过的先例。
2. **若选 A 或 B：第 6 步规则文本与返回格式落哪**：
   - 四段复查正文（`SKILL.md` 第 117～123 行）留在 `test-case-design/SKILL.md`，还是搬进 `test-case-design/references/` 新建的检查文件，还是搬进 agent 正文？三处各写一份会重复且容易走样（姊妹图的文件归属约定：判定规则与返回格式落 agent 正文，触发、传参、分拣、改后动作落宿主正文）。
   - 返回格式沿用 `criteria-checker` 的固定形制（无严重度、全无问题一句固定字样、禁写检查过程与范围），还是按独立复查另定固定格式。
   - `SKILL.md` 第 115 行「把六份测评方案的路径与下面四段要查的问题交给它」以及「新上下文、不继承主会话上下文、不用 fork」是否随新形态改写。
3. **若选 A：新 agent 的命名与注册**：
   - 英文 `name`（中文叫法与英文标识）、`description` 的触发措辞、`subagent_type` 注册名（`shared-skills:<name>`）。
   - 除 `test-case-design/SKILL.md` 外，是否要同步改 `coding-workflow` 的测评段或 `test-case-design` 的 `README.md`。
4. **若选 C：工具与模型约束改由谁定**：票 02 的 `model` 参数与票 04 的禁用 Bash 将退回「在 `SKILL.md` 写死 prompt 约束与 `Agent` 的 `model` 参数」的路线；如实写明这放弃了什么。
5. **版本与分发**：若新增 agent，`include.json` 加 `plugin/agents/<name>.md` 的路径，版本号按 `CLAUDE.md` 规则抬（姊妹图新增 agent 时抬的是最后一位：1.46.7 → 1.46.8）；若改写 `test-case-design` 正文，同样按 `CLAUDE.md` 规则抬版本。

本票是 HITL（grilling）决策票，与用户逐题确认后把结论写进 `## Answer`。

## Answer

已逐题与用户确认（见「已确认的子决策」），结论：

1. **承载形态**：复用现有 `criteria-checker`，不新建 agent。第 6 步派 `criteria-checker`，按新判据文件核对六份测评方案。
2. **规则文本落点**：新建 `plugin/skills/test-case-design/references/review-criteria.md`，把 `SKILL.md` 第 117–123 行的四段复查正文改写为判据文件形制（总则 + 编号条目「要回答 / 合格」）；`SKILL.md` 第 117–123 行删去，不在 `SKILL.md` 留第二份，也不复述 `criteria-checker` 已有的通用规则；第 115 行与第 57 行主流程表第 6 行改为指向该文件，并写明派 `criteria-checker`（`Agent` 工具，`subagent_type: "shared-skills:criteria-checker"`）、传六份测评方案路径与 `references/review-criteria.md`；覆盖率计算仍留主流程，拿到不符合项回第 4 步或第 5 步改、改完更新盘上那份。引用用 `references/review-criteria.md` 相对写法；`include.json` 已含 `plugin/skills/test-case-design` 整目录，无需新增路径。判据文件的条目怎么切、原文取舍按票 01 的结论写。
3. **返回格式**：沿用 `criteria-checker` 的 4 行块（判据 / 位置 / 问题与依据 / 改法要点，不设严重度）、全合格 `判据核对通过`、禁令，不改格式；文档名与条目编号写在「位置」，「判据」字段写 `review-criteria.md` 的条目名。
4. **`criteria-checker.md` 的改动**：只把输入参数第 1、2 项措辞泛化——第 1 项改为「被审文档（一份或多份）」，第 2 项改为「判据文件（一份或多份，由调用方指定）」，删去设计层专有说明（本层 `criteria.md`、`language-idioms` 等；该说明留在 `criteria-checker-dispatch.md`）；判定规则、形制分支、返回格式不动，`criteria-checker-dispatch.md` 不改。
5. **子问题 3、4 不适用**：不新建 agent，也没有选 C 退回 prompt 派发。
6. **版本**：本批改动落在 `plugin/` 下的 `test-case-design` 技能与 `criteria-checker` agent 上，按 `CLAUDE.md` 对原有内容的修改抬最后一位，交付前在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处同步抬（当前 1.46.10）。`test-case-design` 的 `README.md` 未提及这一步，不改。
7. **后续依赖**：票 02 解除阻塞；票 04、05 仍等票 01、03。

## Comments

- 2026-12-28（票 01 Q3 讨论中用户定）：`criteria-checker` 放开 Bash（frontmatter `tools` 加 `Bash`），供第 6 步独立复查子代理自行运行 `check_docs.py --rules`、`check_docs.py <产出目录>` 等核对脚本；票 07 原结论第 4 条「`criteria-checker.md` 的改动只泛化输入参数第 1、2 项措辞」相应扩为同时改 `tools`。放开 Bash 后「不修改任何文件、不执行被测程序」改由提示词与判据约束（frontmatter 无法按命令设白名单）；此改动对 `criteria-checker` 的其它调用场景（阶段 1/2 技术检查、开发阶段设计文档核对）同样生效，落地时需检查这些调用处对「无 Bash、只读硬锁」的表述。
