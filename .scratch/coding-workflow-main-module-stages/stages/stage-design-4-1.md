# 实施子阶段 4-1 设计：coding-workflow 流程规则与版本号统一收敛

> 所在目录：`C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/stages/`。
> 依赖的全局设计：`C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/architecture-design.md` 的 `## 适用性`（本层不适用，`Status: frozen`）、`C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/high-level-design.md` 的 `## 适用性`（本层不适用，`Status: frozen`，无高层子文档）。
> 需求与非功能：`C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/requirements.md` 的 `## Status`（`ready`）与 `## 范围内` 相关条目；`C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/nonfunctional-requirements.md` 的 `## Status`（`ready`，整份不适用）。
> 精确引用定稿清单（格式：「`<文档路径>` 的 `<小节标题 / 条目名 / 接口名或步骤号>`」，下列定稿均已冻结或经用户批准，本设计只引用不重抄）：
> - `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/requirements.md` 的 `## 范围内` 中「开发阶段内统一设实施子阶段」「实施子阶段划分时机与标准」「`plan.md` 父子小节与依赖写法」「子阶段编号与产物命名」「实施子阶段开发内循环」「`coding-workflow/SKILL.md` 条文落点」「已完成部分与版本号」各行；
> - `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/requirements.md` 的 `## 范围外` 中「骨架、静态脚本与派单模板」行，以及 `## 改动项与改动边界` 中「版本号」「静态检查兼容」「工作区隔离」各行，以及 `## 异常结果` 中「引用不精确或增量与定稿冲突」「派单缺必需路径」「实施子阶段设计未获用户批准」「实施子阶段划分需调整」各行；
> - `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/issues/10-split-within-stage.md` 的 `## Answer` 第 1、2、3、4、5、6、7、8 项；
> - `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/issues/02-term-change-result.md` 的 `## Answer` 第 1 项；
> - `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/issues/08-reference-part-of-design.md` 的 `## Answer` 第 1、2、3、4 项；
> - `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/issues/01-criteria-7-12-scope.md` 的 `## Answer` 中「范围同步」段与第 4 项；
> - `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/plan.md` 的 `## 阶段` 下 `### 阶段 4：coding-workflow 实施子阶段流程规则与版本收敛` 及其内 `#### 实施子阶段 4-1：coding-workflow 流程规则与版本号统一收敛` 各字段、`## 前提` 与 `## 依赖关系`；
> - `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/stages/stage-design-3-1.md` 的 `## The parts of the how they decided, as they decided them` 下 `逐处改动 A` 的 `A2`（引用格式、检查并入与一致性口径来源）；
> - `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md` 的 `## 怎么用` 下派 `criteria-checker` 段（阶段 3 已改定稿的派单依据口径）与 `## 产出` 段；
> - `C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md` 的第 9 行总则范围段（`本判据只审被审详细设计所属改动单位…` 整段）、`### 1. 设计范围`、`### 2. 上层约束的承接` 的 `- 合格：` 行（本子阶段设计与派单判据口径）；
> - `C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md` 的 `## 阶段`（骨架仅含外层阶段小节的事实依据）；
> - `C:/Study/shared-skills/checks/verify.d/95-coding-workflow-skill.sh` 的 `cw_has()` 函数定义与 `for cw_name in …`、`for cw_status in …`、`for cw_field in …` 循环（静态检查字面边界规则依据）；
> - `C:/Study/shared-skills/GLOSSARY.md` 的 `## 术语` 中「改动结果」「实施子阶段」「功能切片」词条。

## Intent and the why

本实施子阶段（4-1）负责把流程宿主 `plugin/skills/coding-workflow/SKILL.md` 从「每个开发阶段直接写一份详细设计、一份实施计划、一次技术检查」改为「开发阶段只按现行规则处理并冻结高层子文档（或完成高层不适用处理），随后统一划分至少 1 个实施子阶段写入 `plan.md`，每个实施子阶段共用冻结子文档、各自写增量详细设计并精确引用定稿、各自走完整开发内循环」，并把插件版本号抬到 `1.46.20`。

为什么由本子阶段做这部分：使用方在 1.46.19 跑出 900 多行 `stage-design-4.1.md` 的直接诱因是开发阶段只产出一份大设计文档。阶段 3 已把 `detailed-design` 的判据与派单口径收敛到实施子阶段（定稿见上方精确引用）；本份让宿主 `coding-workflow` 的开发流程真正按这个单位运转，使 `coding-workflow`、`detailed-design` 两个技能包说同一套语言，避免宿主仍派阶段级大文档导致收敛失效。

## Goals, non-goals, anti-goals

**Goals**

- `plugin/skills/coding-workflow/SKILL.md`：按票 10 `Answer` 第 7 条落点清单与下方「逐处改动 A」改写流程图开发框、写 `plan.md` 一条（含切分标准与父子小节格式）、高层设计第 2 条衔接句、通用规则第 1、4 条（及第 2 条②档归属单位）、开发第 1、2、4、5、7、8 条、第 6 节产物目录树与命名对照说明。
- 版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `"version"` 均改为 `"1.46.20"`（改动 `plugin/` 下的文本规则修订，抬最后那位补丁号，两处一致）。
- 交付验证：`bash checks/verify.sh` 退出码为 0；关键新规则句断言、三处保持不动定义句断言与 `cw_has` 边界字面断言全部通过。

**设计范围**

按 `C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md` 的 `### 1. 设计范围` 高层不适用分支作答：

- 高层设计不适用且已冻结在总文档 `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/high-level-design.md`（按「不适用模板」写「本层不适用」，`Status: frozen`）中，因此本份不引用高层场景步骤编号、不走①②档针对高层场景步骤段的判断（除下方改写条文本身要描述①②档流程规则外，本份自身实施不改高层文件）。
- 本次改动涉及的模块名（文件载体）：`coding-workflow` 技能包正文（`plugin/skills/coding-workflow/SKILL.md`）、插件与分发清单元数据（`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`）。处理范围精确引用上方「精确引用定稿清单」所列 `requirements.md` 的 `## 范围内` 七行条目位置，不超出这些条目。
- 本份「输入」：宿主模型在执行 `coding-workflow` 时读到的现行 `SKILL.md` 条文与两个版本文件里的 `"1.46.19"` 字符串；「输出」：改后的 `coding-workflow/SKILL.md` 规则条文与两处 `"1.46.20"` 版本值。输入与输出和 `requirements.md` `## 范围内` 上述条目描述一致（外层开发阶段管统筹与子文档、内层实施子阶段管详细设计与执行，产物命名横杠子编号，版本统一 `1.46.20`）。

**Non-goals**

- 不改 `plugin/skills/high-level-design/` 下任何文件，不改高层总文档与各类子文档的生成、判据、检查、冻结与两档清单本身。
- 不改 `plugin/skills/coding-workflow/references/plan.md` 骨架（骨架仍只放外层阶段小节）、不改 `checks/` 下任何脚本、不改 `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、不改 `plugin/agents/criteria-checker.md`。
- 不改 `plugin/skills/detailed-design/`（已在阶段 3 定稿）、`architecture-design`、`nonfunctional-requirements`、`requirements-doc`、`language-idioms`、`skill-judge`、`test-case-design` 等其它技能包文件。
- 不改 `coding-workflow/SKILL.md` 的三处定义与编号原句（票 02 第 1 项）及流程图第 44 行 `plan.md` 框括号原文（见下方「保持不动硬清单」）。
- 不建测评阶段、不做测评设计与跑测、不回溯改写既有 `.scratch` 其它需求产物、不推送 git。

**Anti-goals**

- 改完后 `95-coding-workflow-skill.sh` 找不到 `high-level-design/stage-N.md`、`stage-design-N.md`、`stage-plan-N.md` 任一字面（或找不到五个阶段字段名）导致 `verify.sh` 失败。
- `coding-workflow/SKILL.md` 内部出现两套并存规则：外层开发阶段仍被指示直接写 `stage-design-N.md`、直接做技术检查或直接执行，与子阶段内循环冲突。
- 实施子阶段编号写成小数 `4.2`（与开发子阶段混淆）或子阶段再去建/改高层子文档；或 `plan.md`「依赖关系」栏改成写子阶段依赖而丢掉开发阶段间外部依赖。
- 夹带未拍板的行数/接口数/步骤数阈值，或把「主模块」写进 `coding-workflow/SKILL.md`。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 均为「本层不适用」且 `Status: frozen` 的结论文档（见文首精确引用其 `## 适用性` 位置），无模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署约束需要承接；本份不改动这两份文档。适用的上层约束来自 `requirements.md` `## 改动项与改动边界` 与仓库根 `C:/Study/shared-skills/CLAUDE.md` 的版本号规则：
  - 版本号判据照 `CLAUDE.md`：改动落在 `plugin/` 下（本次改 `plugin/skills/coding-workflow/SKILL.md`），属规则修改与判据补充类（非新增技能/新增 hook/状态栏新功能），抬最后一位版本号：`1.46.19` → `1.46.20`，`plugin.json` 与仓库根 `.claude-plugin/marketplace.json` 两处一致；本批后续阶段 5 `skill-judge` 修复不重复抬号。
  - 本设计不改上述任何上层约束条目，不存在需要退架构 `draft` 或回需求变更的情况。
- **非功能约束的详细层应对**（判据 13）：`C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/nonfunctional-requirements.md` 为整份不适用结论文档（`Status: ready`），无适用性能、并发、超时、资源或数据规模约束，本层写「无适用约束」，依据是该文件的不适用结论及本份只改 Markdown 规则与 JSON 版本字符串。文本与流程约束（非数字阈值）按 `requirements.md` `## 怎么算做完` 的「文本规范」行与 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md` 总则的本地提交规则执行：无 emoji/非 BMP/U+FE0F、提交信息无 AI 署名、只本地提交不推送、只精确 `git add` 本需求文件、主工作目录保持 `main`。
- **静态检查与骨架约束**（本份改后必须持续成立的外部契约）：
  - `C:/Study/shared-skills/checks/verify.d/95-coding-workflow-skill.sh` 的 `cw_has()` 函数用边界正则 `(^|[^[:alnum:]-])名字([^[:alnum:]-]|$)` 匹配，要求 `high-level-design/stage-N.md`、`stage-design-N.md`、`stage-plan-N.md` 等名字在 `SKILL.md` 中出现且两侧不紧贴字母、数字或连字符；`stage-design-<子编号>.md` 不满足 `stage-design-N.md`，必须另有旧名对照字面。
  - 同脚本对 `类型`、`目的`、`改哪些文件`、`关键实现点`、`完成判据` 用 `grep -F` 查存在，并查 `references/plan.md` 的五个 `##` 栏目与五个 `**字段**`。因骨架文件不改，正文第 147 行须写明骨架只给外层小节、内层子阶段小节按正文格式在划分时补入，消除使用者疑惑。
- **语言判据**：本份只改 Markdown 流程规则文本与 JSON `"version"` 字符串值，不涉及任何编程语言代码写法，判据 5、6、15 中的语言判据不适用（不适用理由：无编程语言代码条目可引用）；因此派 `criteria-checker` 时不另附语言判据文件，并在派单消息中说明本份无适用语言判据。
- **行号与替换基准**：下文「第 N 行」均指当前未修改的 `plugin/skills/coding-workflow/SKILL.md`（与 `c64f9bf` 中该文件一致，即 1.46.19 原版）行号，已逐行 Read 核对：44 为流程图 `plan.md` 框、62–74 为流程图开发框（其中 68–74 为详细设计起至执行行）、129 为「每个开发阶段只放一个改动结果…」段、131 为「阶段划分按四条核对：」、135 为四条核对第 4 条、143 为编号建议段、147 为五栏目与文件名段、157 为通用规则第 1 条主段、158–159 为其前两个子项、166 为通用规则第 2 条②档子项、169 为通用规则第 4 条、186 为高层设计第 2 条、193–200 为开发第 1–8 条、240 为目录树 `stage-N.md` 行、243–245 为目录树 `stages/` 三行、248 为「- 本流程的设计文档与实施计划放上面的产物树位置…」行。

## Approaches

- **方案 A（已选）：定点子串替换为主、复杂整段整行替换为辅，父子格式集中在写 `plan.md` 条写死，命名对照句集中保留旧字面供静态脚本匹配。** 大部分单行内改动用「第 N 行内子串替换」（给精确 old 子串与 new 子串），改动交错多的第 147、169、193、197、199、200 行与流程图 68–74 行块、目录树块用整行/整块替换。取舍：未列行与同行未改子句零风险保留，diff 清晰；代码块需给出完整替换文本但每处都有唯一锚点。
- **方案 B（不取）：整节重写「各阶段通用规则」或「开发」全节。** 不取理由：会把票 10 明确保持不动的通用规则第 5 条、高层设计第 3、4、5 条、开发第 6、9、10 条与状态第 1、3、5 段也卷进重写范围，无谓扩大偏差面，违背 `requirements.md` `## 范围外` 对现行档位与高层规则不动的约束。
- **方案 C（不取）：保留现行开发第 1–8 条不动，另增一节「实施子阶段规则」补充说明。** 不取理由：旧条文仍写开发阶段写一份 `stage-design-N.md`、外层直接写计划和执行，新旧两套并列必让模型二选一走错，违背票 10 第 2 条「统一单分支、不设不拆第二套分支」。

方案比选说明：流程落点、父子结构、编号与保留定义句已在 wayfinder 票 10、票 02 经用户逐项拍定（how 已由上游给定），此处比选的是落字组织方式，按方案 A 执行。

## The parts of the how they decided, as they decided them

**接口**

按新判据总则「新增或改动按各条核对对象判断」作答（精确引用 `C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md` 的总则范围段）：

- 判据 3–6（公开接口清单、输入输出契约、错误表达、并发安全）：无。本份只改 Markdown 规则条文与两个 JSON 文件中的版本字符串，不新增或改动任何代码对外接口契约（无函数签名、参数取值、代码错误码或并发调用约定变化）。本份对使用者的流程契约变化体现为文档规则文字本身——新的产物路径格式 `stages/stage-design-<子编号>.md`、`stages/stage-plan-<子编号>.md` 与 `plan.md` 内 `#### 实施子阶段 <子编号>：<名>` 小节格式——其完整定义就在下方逐处改动 A 的新增文字里，不在本节另造代码接口表。
- 判据 7（接口宽度）：无。本份无新增或改签名的公开函数。

**数据结构与状态**

- 判据 8（数据结构）：本份新增或改动的「结构」只有 `plan.md` 文档的父子小节文本结构（非代码数据结构、非序列化结构）：
  - 外层开发阶段小节：标题 `### 阶段 N：<阶段名>`（小数开发子阶段如 `### 阶段 4.1：<阶段名>`），字段顺序固定为 `类型`（值 `开发`）、`目的`、`改哪些文件`、`关键实现点`、`完成判据` 五项，与 `C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md` 的 `## 阶段` 骨架一致。
  - 内层实施子阶段小节：位于外层开发阶段小节内部（下一个外层 `### ` 或一级/其它阶段标题之前），标题 `#### 实施子阶段 <子编号>：<名>`，字段顺序同样为 `类型`（值 `开发`）、`目的`、`改哪些文件`、`关键实现点`、`完成判据` 五项，外加可选说明字段照现行规则。各字段允许写的内容范围与必填/可选约束全部写进下方 A6（第 147 行）替换文字（哪些字段必填、写什么、哪些文件不列入「改哪些文件」均在该段规定）；缺省规则：不预先拆分时开发阶段小节内暂无内层小节，到划分时机统一补入至少 1 个。创建后修改规则：某子阶段设计批准前可改未批准子阶段小节，已批准或已执行的子阶段不重拆（精确引用 `requirements.md` `## 异常结果` 的「实施子阶段划分需调整」行）。
  - 两个版本 JSON 文件仅改 `"version"` 字段的字符串值：字段名 `version` 不变、不可选（必须存在）、非零值含义为语义化版本字符串、允许且必须改为固定值 `"1.46.20"`，JSON 其它字段不增删不改。
- 判据 9（状态与转换）：无。本份不新增或改动运行时状态、迁移或事件（高层与架构 `Status` 状态规则在 `coding-workflow/SKILL.md` 第 161–167 行，本份只改第 166 行②档同步批准的单位归属半句，不改 `draft`/`frozen` 取值与两态转换规则）。

**处理逻辑与错误**

1. 判据 10（改后模型执行开发阶段的判断顺序，即本份写进 `coding-workflow/SKILL.md` 的流程语义）：
   - 外层开发阶段开工（对编号为 `N` 的开发阶段，`N` 可为整数或小数 `N.1`）：
     1. 先判高层是否适用：适用时按现行高层第 2、3 条处理本开发阶段子文档 `high-level-design/stage-N.md`（新建或按小档位最小子文档；本阶段不改场景步骤、无需补写时写明依据不建子文档），建了子文档的过子文档 `domain-modeling`（新建时）、`criteria-checker`（适用判据）与用户批准至 `Status: frozen`；高层不适用时按现行第 4 条不建子文档、不派子文档检查（高层不适用结论文档已在阶段 2 冻结）。
     2. 子文档处理完成后、第一个实施子阶段发起 `superpowers:brainstorming` 前，按切分标准把本开发阶段范围划分为 `M` 个实施子阶段（`M >= 1` 整数；切分三条全部满足才拆细，强耦合留在同一子阶段），以 `#### 实施子阶段 <子编号>` 小节写入 `plan.md` 对应开发阶段小节内，并在关键实现点写串行顺序；不单独派 `criteria-checker`、不设 `Status`、不加单独审批节点。
     3. 串行循环遍历第 `i = 1` 到第 `M` 个实施子阶段（按编号顺序）——终止条件：第 `M` 个实施子阶段完成；次数上限：`M` 次（恰等于本阶段划分出的实施子阶段个数），前一个未完成不进入下一个（子阶段间设计顺序依赖或高层退回未恢复时不启动后一个）。每次迭代（单个子阶段 `<子编号>`）按序做：
        - 发起技能：通过 Skill 工具发起 `superpowers:brainstorming` 与 `shared-skills:detailed-design`，按需读语言判据。
        - 判该子阶段自身规模档位：若为 `brainstorming` 原文不写设计文档的档位 → 在已发起 `superpowers:brainstorming` 的基础上照原文完成展示并征得同意后直接实现并做开发自带验证，不写 `stages/stage-design-<子编号>.md`、不发起 `mattpocock-skills:domain-modeling`、不做技术检查、不写实施计划，结束后结束本次迭代；否则走下面写设计文档档位分支。
        - 写增量设计：写 `stages/stage-design-<子编号>.md`（Written Design 英文栏目照现行开发第 2 条落位，引用定稿写精确格式），随后通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（每次写文档子阶段技术检查前一次）。
        - 分档技术检查：原文要求 builder check 的档位同一条消息同时派 builder check 与 `criteria-checker`、两边回来统一处理不重派不复检；其余写文档档位只派 `criteria-checker`。派 `criteria-checker` 时依据文档按定稿 `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md` 的 `## 怎么用` 派 `criteria-checker` 段给齐（四个固定路径 + 适用且已建的所属开发阶段子文档路径 + 沿引用链收集去重后的全部定稿路径，派单前核对存在可读）。把精确引用定稿并入核对（视同已写、查一致性）由判据文件规定，检查端照 `criteria-checker` 与 `criteria.md` 执行。
        - 用户批准：未获批准 → 停在本子阶段改设计、按现行规则重走检查与批准，不进入实施计划（精确引用 `requirements.md` `## 异常结果` 的「实施子阶段设计未获用户批准」行）；批准 → 下一步。
        - 计划与执行：用 `superpowers:writing-plans` 写 `stages/stage-plan-<子编号>.md` 并确认 → 执行（`superpowers:executing-plans` 或 `superpowers:subagent-driven-development`），写计划与执行顺精确引用读入定稿内容一并执行（不只读增量文字）→ 本子阶段实现与验证通过后本次迭代结束。
     4. 全部 `M` 个子阶段完成且合起来覆盖本开发阶段范围后，外层开发阶段完成（在外层标题标「（已完成）」并记录提交与结果）。
   - 本流程对 `coding-workflow/SKILL.md` 文本本身的改动步骤（实施者执行顺序）：先备份基准认知（行号按文首 Constraints 核对）→ 按逐处改动 A 子串/整行做 Edit → 用 `git diff` 与断言函数核对未列行未动、`cw_has` 字面齐全 → 改版本 B1、B2 → 跑 `bash checks/verify.sh`。
2. 判据 11（错误处理，仅列本份规则执行与文本改动会发生的错误来源）：
   - 静态检查不满足（来源：改后 `SKILL.md` 缺 `cw_has` 要求的字面或五字段名、或骨架文件被误改）：发现方式为 `bash checks/verify.sh` 输出 `fail` 说明；处理方式为对照下方「保持不动硬清单」补回遗漏字面或恢复误改文件后重跑 `verify.sh` 至退出码 0；处理完状态停在「检查未通过、不得提交」，不触发外部副作用。
   - 子阶段设计缺陷或需改高层子文档（来源：实现中发现子阶段增量设计与已定稿/高层冲突）：发现方式按 `superpowers:executing-plans` / `subagent-driven-development` 与七项判据；处理方式写进开发第 8 条新文（① 档退受影响高层文档 `draft` 并暂停后续未批准子阶段、重走检查批准冻结后继续；② 档在本子阶段设计定并同步改高层保持 `frozen`、随本子阶段重检查批准）；处理完状态回到「重新检查批准通过的子阶段设计」后继续执行，不留半改文档混入执行。
   - 引用格式不精确或引用定稿不可读（来源：子阶段增量设计里写了「同前」或漏传被引用定稿路径）：发现方式为派单前自检与 `criteria-checker` 核对；处理方式按阶段 3 定稿判据与 `requirements.md` `## 异常结果` 对应两行——引用不精确或冲突回不符合项分拣处理，派单依据路径不存在/读不到按 `criteria-checker` 既有 `缺路径` 规则处理并补齐后再派（不静默跳过检查）；处理完状态回到「派单清单齐整可核对」。数字阈值（重试次数、退避、超时）来自 `nonfunctional-requirements.md`，该文档整份不适用，本份不新定任何数字。
3. 逐处改动如下（每个替换项给出锚点与替换后完整文字；子串替换项实施时先核对 `old_string` 在当前文件中恰好出现 1 次再替换，不唯一时把锚点前后各多带一句原文上下文使其唯一，但替换范围绝不超出指定行）：

**抽象**

- 判据 12（模块内部抽象）：无。本份只修改 Markdown 流程规则文本与两个 JSON 文件的版本字符串值，不新引入或改动供其它代码使用的抽象（无接口、回调、类型参数，以及有外部调用方的扩展配置项），也无新增私有辅助函数或私有常量需要说明。既有 `detailed-design` 判据与上游决策票属已冻结或已批准的前序定稿（按文首精确引用定稿清单引用，不重列使用者名单），不因本条被要求在本份直接删改，涉及其条文的改动按本份批准范围执行。

### 逐处改动 A：`plugin/skills/coding-workflow/SKILL.md`

未在 A1–A22 列出的行与段落（含第 1–67 行流程图除第 65 行括号内该子串与开发框后续外的全部行、第 44 行 `plan.md` 框、第 127–128、130–134、136–142、144–146、148–156、160–165、167–168、170–185、187–192、195、198、201 行至文末其余未列行）全部保持原样不动。特别注意第 168 行（通用规则第 3 条）与第 187、188 行（高层设计第 3、4 条）按票 10 保持现行不动，其与实施子阶段划分的衔接统一在 A13（开发第 1 条）里写明。

#### A1. 流程图开发阶段框内循环部分：第 68–74 行整段替换（第 62–67 行高层子文档部分除 A22 外不动）

替换范围：以 `   │     superpowers:brainstorming + shared-skills:detailed-design` 开头、以 `   │       （按 superpowers:executing-plans 或 superpowers:subagent-driven-development）` 结尾的连续 7 行（第 68–74 行）。第 65 行括号内「② 档改动随阶段设计一并处理」里的「阶段设计」按 A22 改为「当前实施子阶段设计」。

替换为以下 11 行（框线前缀与缩进照原图风格对齐）：
```text
   │     → 子文档处理完成后、发起首个实施子阶段 brainstorming 前：统一划分本开发阶段至少 1 个实施子阶段写入 plan.md
   │       （横杠编号 <开发阶段编号>-<序号> 如 4-1、4.1-1；高层不适用时直接划分；规则见第 4 节写 plan.md 一条）
   │     → 按子编号顺序逐个实施子阶段依次执行（外层开发阶段本身不写详细设计/计划、不直接执行）：
   │       superpowers:brainstorming + shared-skills:detailed-design（通过 Skill 工具发起）
   │       （按需读语言判据：有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 shared-skills:language-idioms 的条目）
   │       → 写本实施子阶段 stages/stage-design-<子编号>.md（原文不写设计文档的档位照第 5 节「开发」第 1 条在已发起技能后按原文确认并直接做、验证）
   │       → 通过 Skill 工具发起 mattpocock-skills:domain-modeling（写设计文档的档位）
   │       → 按该实施子阶段自身改动大小的原文规模分档做技术检查：原文要求 builder check 的档位，builder check 与 criteria-checker 同一条消息同时派出，两边都回来统一处理；其余写了设计文档的档位只派 criteria-checker → 用户批准
   │       → superpowers:writing-plans → 计划确认 → 执行（顺引用读入定稿）
   │         （按 superpowers:executing-plans 或 superpowers:subagent-driven-development）
   │       → 做完当前实施子阶段再做下一个；全部实施子阶段完成且覆盖本阶段范围后本开发阶段完成
```

#### A2. 第 129 行子串替换（首句定义括号保留不动）

将第 129 行内的子串：
```text
，一份设计文档、一份实施计划、一次技术检查与用户批准。
```
替换为：
```text
；每个开发阶段下设至少 1 个实施子阶段，每个实施子阶段各一份设计文档、各一份实施计划、各一次技术检查与用户批准（`superpowers:brainstorming` 原文不写设计文档的档位按第 5 节「开发」第 1 条执行）。开发阶段在 `plan.md` 中作为分组小节，负责按现行规则处理并冻结本阶段高层子文档并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行；实施子阶段共用所属开发阶段已冻结的高层子文档（只引用不改）或高层不适用结论，在开发阶段内各自走开发内循环。
```

#### A3. 在切分标准段位置插入新段（第 129 行段与第 131 行之间）

将锚点子串（`不受这条限制。` 与下一段「阶段划分按四条核对：」之间的空行）：
```text
不受这条限制。

阶段划分按四条核对：
```
替换为（中间插入新段，前后各空一行）：
```text
不受这条限制。

实施子阶段切分标准与划分时机：切分发生在本开发阶段高层子文档按现行处理完成之后（高层适用时已写好并冻结，含小档位无需补写不建子文档的处理；高层不适用时已完成不适用处理）、第一个实施子阶段发起 `superpowers:brainstorming` 之前；最初写 `plan.md` 时只排开发阶段小节，不预先拆实施子阶段，到该时机统一把至少 1 个实施子阶段小节写入 `plan.md`。每个实施子阶段是「能独立写清详细设计、独立实现、独立验证的内聚改动」，三条须同时满足：设计能独立写清（只需依据本阶段已冻结高层子文档或需求范围与已定稿文档，不等本阶段其它未完成实施子阶段先定设计）；实现与验证能独立做（改动与验证只对应本实施子阶段，不以其它未完成实施子阶段为前提）；内容内聚不拼盘（同一段处理链路或直接相关的接口/数据改动）。强耦合不硬拆（拆开会让两份详细设计互相等对方才能写清时留在同一实施子阶段），允许一个实施子阶段跨层；不设行数、接口数、步骤条数阈值；不要求实施子阶段单独对最终使用者完整有用（对外交付仍由开发阶段承担）。划分由当前会话写入 `plan.md`，不单独派 `criteria-checker`、不设 `Status`、不新增单独审批节点；划分后在第一个实施子阶段提交设计给用户批准时一并列出说明，随设计批准把关。某实施子阶段设计批准前可调整后续未批准实施子阶段划分并同步改 `plan.md`；已批准或已执行完的实施子阶段不重拆，后续改动引用其定稿写增量。

阶段划分按四条核对：
```

#### A4. 第 135 行（四条核对第 4 条）句末子串替换

将子串：
```text
（必要时用 N.1、N.2 子阶段）。
```
替换为：
```text
（必要时用 N.1、N.2 子阶段，这里的小数子阶段是开发子阶段而非实施子阶段）。开发阶段下设的全部实施子阶段合起来对应所属开发阶段整段场景步骤段（高层设计不适用时为对应的需求改动范围），不遗漏、不重叠。
```

#### A5. 第 143 行子串替换（编号建议句保留）

将第 143 行内的子串：
```text
位次是建议，不是类型的判据：
```
替换为：
```text
实施子阶段编号统一为 `<开发阶段编号>-<序号>`：开发阶段 `4` 下为 `4-1`、`4-2`，开发子阶段 `4.1` 下为 `4.1-1`（最少为 `4-1` 或 `4.1-1`）；横杠编号专指实施子阶段，小数 `N.1`、`N.2` 只指最初排 `plan.md` 时的开发子阶段。位次是建议，不是类型的判据：
```

#### A6. 第 147 行整行替换（五栏目字段保留，写父子小节格式、产物命名与骨架关系）

替换后整行：
```text
`plan.md` 有五个栏目：目标、前提、阶段、依赖关系、范围外。阶段栏里每个阶段一个小节，字段是类型加四项：类型放在最前，然后是目的、改哪些文件、关键实现点、完成判据；四项照填，内容可以粗，到该阶段再细化；另可附设计文档与结论来源两项。「依赖关系」栏只写开发阶段之间的外部依赖（保持开发阶段编号原样，不把实施子阶段写进外部依赖）；同一开发阶段内的实施子阶段按 `<子编号>` 序号串行执行，顺序写在该开发阶段小节的「关键实现点」。已完成的阶段在标题标「（已完成）」，并用引用块记录提交与结果（实施子阶段属开发阶段内部单位，按总则「每个阶段结束时做一次本地 `git commit`：阶段内不提交」在所属开发阶段结束时统一提交，实施子阶段不单独提交）。阶段 2 的「目的」写总文档 `high-level-design.md`（场景清单、全局共用约定、持久化、非功能约束的高层应对、跨阶段数据约束）。开发阶段分内外两层小节：外层开发阶段小节标题保持 `### 阶段 N：<阶段名>`（小数开发子阶段如 `### 阶段 4.1：<阶段名>`），五字段为类型 `开发`、目的、改哪些文件、关键实现点、完成判据：「类型」字段值只填 `开发`，并在「关键实现点」注明「本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行」；「目的」与「关键实现点」写本开发阶段场景步骤段起止（高层设计不适用时写需求改动范围）、高层子文档路径（高层适用且已建子文档时）以及划分后补入的实施子阶段清单（各实施子阶段编号、步骤号起止或需求范围、串行顺序）；「改哪些文件」含本阶段 `high-level-design/stage-N.md`（高层适用且已建该子文档时；高层适用但按现行规则无需补写未建子文档时不列该文件并注明未建与无需补写依据位置，高层不适用时不列该文件并注明高层不适用）并注明各实施子阶段实际改动文件见下属小节；「完成判据」为本阶段高层侧前置已满足（高层适用且已建子文档时该子文档 `Status: frozen`；高层适用但未建子文档时已写明无需补写依据；高层不适用时已按现行不适用规则完成）加下属全部实施子阶段完成且合起来覆盖本阶段全部步骤段（或需求改动范围）。内层实施子阶段小节写在所属开发阶段小节之内（标题用 `####`，外层用 `###`），标题为 `#### 实施子阶段 <子编号>：<名>`（如 `#### 实施子阶段 4.1-1：……`），五字段为类型 `开发`、目的、改哪些文件、关键实现点、完成判据：「类型」字段值只填 `开发`；「目的」与「关键实现点」写本实施子阶段负责的场景步骤号起止与改动内容（高层不适用时写需求条目范围，全部实施子阶段合起来正好覆盖所属开发阶段范围；高层适用且已建子文档时注明「引用已冻结 `<高层子文档路径>` 步骤 x–y，不改该文件」；高层适用但未建子文档时写明无需补写依据的精确引用位置与总文档场景清单对应行位置，总文档有步骤编号的再精确引用实际承载步骤段的已冻结高层子文档路径与步骤号（可为前序开发阶段子文档），总文档标为「既有入口，本次不改，不展开」等无步骤编号行的写场景名与清单行位置并引用需求条目位置与既有定稿契约位置），实施子阶段不新建、不修改高层子文档；「改哪些文件」只写本实施子阶段实际交付文件及 `stages/stage-design-<子编号>.md`、`stages/stage-plan-<子编号>.md`（写设计文档与实施计划的档位填对应产物；走不写文档档位按原文不产出的不列对应未产出文件；高层子文档不改，不列进这里）；「完成判据」为本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过，不写高层子文档前置（由外层开发阶段完成判据负责）。开发子阶段在最初排 `plan.md` 时用小数编号（如 `3.1`）；实施子阶段产物文件名统一为 `stages/stage-design-<子编号>.md` 与 `stages/stage-plan-<子编号>.md`，不再直接以原开发阶段级 `stage-design-N.md`、`stage-plan-N.md` 作实施产物文件名（此处保留旧名字面作命名对照）。`references/plan.md` 骨架只给外层阶段小节骨架（骨架文件本身不改），内层 `#### 实施子阶段 <子编号>` 小节在划分时按本段格式补写到对应开发阶段小节内。
```

#### A7. 通用规则第 1 条主段（第 157 行）子串替换

将子串：
```text
开发阶段照 `superpowers:brainstorming` 原文的规模分档做技术检查：
```
替换为：
```text
开发阶段的技术检查以各实施子阶段的设计文档为单位分别进行（外层开发阶段本身不做详细设计技术检查），实施子阶段照 `superpowers:brainstorming` 原文的规模分档（按该实施子阶段自身改动大小判定）做技术检查：
```

#### A8. 通用规则第 1 条第一个子项（第 158 行）两处子串替换

第一处子串：
```text
每份阶段设计文档各自一次
```
替换为：
```text
每份实施子阶段设计文档各自一次
```

第二处子串（该行末尾）：
```text
两边都回来后统一处理、不重派不复检。
```
替换为：
```text
两边都回来后统一处理、不重派不复检。开发阶段派 `criteria-checker` 时，判据文件、被审文档与依据文档清单按 `shared-skills:detailed-design` 的「怎么用」派单说明给齐（含所属开发阶段已冻结高层子文档路径——高层适用且已建时给，以及本设计引用到的全部定稿文档具体路径），派单前核对每个传入路径存在可读；核对时按 `shared-skills:detailed-design` 的 `references/criteria.md` 把精确引用的定稿并入被审设计核对并核对一致性。
```

#### A9. 通用规则第 1 条第二个子项（第 159 行）子串替换

将子串：
```text
两边的文档修改合并写入 `stages/stage-design-N.md`。
```
替换为：
```text
两边的文档修改合并写入当前实施子阶段的设计文档 `stages/stage-design-<子编号>.md`。
```

#### A10. 通用规则第 2 条②档子项（第 166 行）子串替换

将子串：
```text
随本开发阶段设计一起过技术检查与用户批准
```
替换为：
```text
随当前实施子阶段设计一起过技术检查与用户批准
```
（依据：`requirements.md` `## 异常结果`「实施子阶段划分需调整」行明确②档同步修订保持 `frozen`，且票 10 `## Answer` 第 2 项规定外层开发阶段本身不写详细设计；该句其余「定稿前同步改高层对应位置」「`Status` 保持 `frozen`」「修订记录」规则均不动。）

#### A11. 通用规则第 4 条（第 169 行）整行替换

替换后整行：
```text
4. 术语与 ADR：架构设计阶段与高层设计阶段（总文档）在写设计文档后、技术检查前，通过 Skill 工具发起 `mattpocock-skills:domain-modeling`（不论过程中有没有发起过，本阶段必须发起一次），按它的说明使用；开发阶段写设计文档的档位以实施子阶段为单位分别发起：每个实施子阶段在自己的详细设计文档写完后、技术检查前各发起一次（每个写设计文档的实施子阶段必须发起一次；原文不写设计文档的小档位不发起）；每个开发阶段开工前新建的本阶段子文档，在写完子文档后、子文档技术检查前发起一次；②档同步修订的高层文档（总文档或子文档）内容有变，随当前实施子阶段写设计文档后、技术检查前的那次一并处理，不另发一次。调用引发的设计文档用词修改在进入技术检查前改完；技术检查通过、用户批准后不为此重走；之后若还要改设计文档，按各阶段现行的退回规则处理（阶段 1 退回 `draft` 重走技术检查与用户批准；阶段 2 的高层文档按第 2 条两档处理；开发阶段下实施子阶段按既有规则重走检查与批准）。不留记录同第 4 节需求环节第 11 条。
```

#### A12. 高层设计第 2 条（第 186 行）两处子串替换（子文档内容/检查/冻结与后续段衔接规则不动）

第一处子串：
```text
`high-level-design/stage-N.md`（与 `stages/stage-plan-N.md` 同编号；小数子阶段同样）
```
替换为：
```text
`high-level-design/stage-N.md`（与所属开发阶段编号一致，小数开发子阶段如 `4.1` 对应 `high-level-design/stage-4.1.md`）
```

第二处子串：
```text
写完过技术检查与用户批准后冻结，再写 `stages/stage-design-N.md`。
```
替换为：
```text
写完过技术检查与用户批准后冻结；冻结后先按写 `plan.md` 一条划分本开发阶段至少 1 个实施子阶段并写入 `plan.md`，再由各实施子阶段依次发起 `superpowers:brainstorming` 写各自的 `stages/stage-design-<子编号>.md`（实施子阶段共用本冻结子文档，只引用不改）。
```

#### A13. 开发第 1 条（第 193 行）整行替换

替换后整行：
```text
1. 外层开发阶段先处理高层子文档并统一划分实施子阶段，本身不直接写详细设计或实施计划、不直接执行：高层设计适用时，开发阶段开工前按「高层设计」第 2、3 条写本阶段子文档 `high-level-design/stage-N.md` 并冻结（按现行规则无需补写而不建子文档时写明依据即可）；高层设计不适用时按「高层设计」第 4 条不建子文档。随后（高层子文档处理完成之后、发起首个实施子阶段 `superpowers:brainstorming` 之前）统一按第 4 节写 `plan.md` 一条划分至少 1 个实施子阶段并写入 `plan.md`。之后以实施子阶段为单位、按子编号顺序依次执行下述开发内循环，做完一个再做下一个（「高层设计」第 4 条「直接进入 `superpowers:brainstorming`」与「各阶段通用规则」第 3 条「开发阶段照常走 `superpowers:brainstorming` 与 `superpowers:writing-plans`」均指外层不经过子文档环节，统一先完成上述实施子阶段划分，再进入各实施子阶段的技能流程）。每个实施子阶段一律先通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`，按需读语言判据（有与当前项目或目标语言相关的编码规范类技能就按对方的规范，没有才读 `shared-skills:language-idioms` 的条目，见「各阶段通用规则」第 5 条），再按 `superpowers:brainstorming` 原文对该实施子阶段自身改动大小判定规模档位。原文不写设计文档的档位，在已发起上述技能并按原文完成展示与确认（征得同意）后照原文直接实现并做开发自带验证，不写 `stages/stage-design-<子编号>.md`、不发起 `mattpocock-skills:domain-modeling`、不做技术检查、不写实施计划（`shared-skills:detailed-design` 的完整详细设计前置与判据只约束完整详细设计，该档位不做完整详细设计）。写设计文档的档位继续依次走第 2–7 条。这里的「跑」与「发起」均指通过 Skill 工具发起；只读技能目录下的 `SKILL.md` 或 `builder-check-prompt.md`、照着它的产出格式写，都不算发起了技能。设计在前面阶段已经实现过、产出形态已经由决策 ticket 确认，或者从计划的中途接着走，都不免除该实施子阶段的技能调用。
```

#### A14. 开发第 2 条（第 194 行）两处子串替换

第一处子串（行首）：
```text
2. 设计文档 `stages/stage-design-N.md` 写之前
```
替换为：
```text
2. 当前实施子阶段的设计文档 `stages/stage-design-<子编号>.md` 写之前
```

第二处子串：
```text
开发阶段的设计文档照 `superpowers:brainstorming` 原文的规模分档与 Written Design 写，并按「各阶段通用规则」第 1 条做技术检查；
```
替换为：
```text
实施子阶段的设计文档照 `superpowers:brainstorming` 原文按该实施子阶段自身改动大小的规模分档与 Written Design 写，只写本实施子阶段增量，引用既有定稿必须写到「`<文档路径>` 的 `<小节标题 / 条目名 / 接口名或步骤号>`」精确位置（「同前」「见前文」「沿用前面」不合格），并按「各阶段通用规则」第 1 条做技术检查；
```

#### A15. 开发第 4 条（第 196 行）子串替换

将子串：
```text
有设计文档的档位在 `superpowers:writing-plans` 之前做。
```
替换为：
```text
各实施子阶段有设计文档的档位以实施子阶段为单位在各自的 `superpowers:writing-plans` 之前做。
```

#### A16. 开发第 5 条（第 197 行）整行替换

替换后整行：
```text
5. 实施子阶段写了设计文档的档位，该实施子阶段设计文档经用户批准后，用 `superpowers:writing-plans` 写本实施子阶段实施计划，计划确认后执行；实施子阶段设计文档不设状态字段，以用户批准为准；实施计划路径为 `stages/stage-plan-<子编号>.md`（如 `stages/stage-plan-4-1.md`），不套状态字段（不再以开发阶段级 `stage-plan-N.md` 作实施产物名，旧名对照见第 4 节写 `plan.md` 一条）。
```

#### A17. 开发第 7 条（第 199 行）整行替换

替换后整行：
```text
7. 实施子阶段实施计划的 `Spec` 字段写当前实施子阶段的设计文档 `stages/stage-design-<子编号>.md`；该设计文档在开头按「`<文档路径>` 的 `<小节标题 / 条目名 / 接口名或步骤号>`」精确引用它依赖的 `architecture-design.md`、高层设计总文档 `high-level-design.md`、所属开发阶段已冻结高层子文档（`high-level-design/stage-N.md` 或 `stage-N.1.md` 等；高层适用且按现行规则已建子文档时引用该子文档，所属开发阶段未建子文档时引用实际承载步骤段的前序已冻结子文档（总文档标为「既有入口，本次不改，不展开」等无步骤编号行写场景名与清单行位置并引用需求条目与既有定稿契约位置），高层不适用时写高层不适用依据与需求条目位置）以及引用到的前序已批准实施子阶段详细设计定稿，执行技能顺着引用读这些设计文档与定稿，不把它们都塞进 `Spec` 字段。宿主在发起 `superpowers:writing-plans` 与执行技能（`superpowers:executing-plans` 或 `superpowers:subagent-driven-development`）时，须说明或提供当前实施子阶段详细设计文档内精确引用的定稿文档路径与具体小节/条目位置（沿本设计及被引用定稿中的引用关系收集引用链上实际引用到的定稿、去重后写具体文件路径），使写计划方与执行方把被引用定稿当作本设计的正式内容读取并执行，不只读当前设计文档的增量文字（引用位置格式与并入核对口径同 `shared-skills:detailed-design` 判据总则）。
```

#### A18. 开发第 8 条（第 200 行）整行替换

替换后整行：
```text
8. 实现中发现设计缺陷（对象为当前实施子阶段的设计文档 `stages/stage-design-<子编号>.md`）：按 `superpowers:executing-plans` 与 `superpowers:subagent-driven-development` 原文处理。七项判据是公开接口、模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、状态转换，在 `Ruling:` 里写明改了哪一项，并据此判断是否已到执行技能的停止条件；发现要改高层设计时先按「各阶段通用规则」第 2 条的两档处理，退回或同步修订所属开发阶段那份已冻结高层子文档（`high-level-design/stage-N.md` 或 `stage-N.1.md` 等；涉及总文档时按现行规则处理对应总文档）：① 档停下回对应层改、退受影响的那份高层文档 `draft` 重走技术检查与批准，退回期间暂停本开发阶段尚未批准的后续实施子阶段（已开始实现的本实施子阶段同样停下等高层重新冻结），重新检查批准并冻结后再继续；② 档在当前实施子阶段设计里定并同步改高层对应位置（该高层文档 `Status` 保持 `frozen`），随本实施子阶段设计重新检查、批准。停下后改当前实施子阶段设计、重新检查（照「各阶段通用规则」第 1 条）、用户批准、更新本实施子阶段实施计划、继续；本实施子阶段修订完成后，后续未批准实施子阶段按新定稿继续。实施子阶段不写设计文档的档位不适用本条。
```

#### A19. 第 6 节目录树 `stage-N.md` 行（第 240 行）整行替换

替换后整行：
```text
│   └── stage-N.md            每个开发阶段按现行写一次并冻结（实施子阶段只引用不新建；与所属开发阶段编号一致，小数如 stage-4.1.md）
```
（该行前一行 `├── high-level-design/` 与后两行 `├── plan.md` 说明行不动；`high-level-design/stage-N.md` 完整字面在本文件多处及 A21 对照句保留。）

#### A20. 第 6 节目录树 `stages/` 三行（第 243–245 行）整段替换

替换范围（第 243–245 行三行）：
```text
└── stages/                   开发阶段展开（按需）
    ├── stage-design-N.md     superpowers:brainstorming：开发阶段 N 的设计文档
    └── stage-plan-N.md       superpowers:writing-plans：开发阶段 N 的实施计划
```
替换为：
```text
└── stages/                   实施子阶段设计文档与实施计划（按需，按实施子阶段各一份）
    ├── stage-design-<子编号>.md  superpowers:brainstorming：实施子阶段 <子编号> 的设计文档（如 stage-design-4.1-1.md）
    └── stage-plan-<子编号>.md    superpowers:writing-plans：实施子阶段 <子编号> 的实施计划（如 stage-plan-4.1-1.md）
```

#### A21. 第 248 行后插入命名对照说明（保留静态脚本 `cw_has` 旧名边界匹配字面）

将子串：
```text
- 本流程的设计文档与实施计划放上面的产物树位置，不放第三方技能的默认目录。
```
替换为：
```text
- 本流程的设计文档与实施计划放上面的产物树位置，不放第三方技能的默认目录。
- 实施产物命名对照：实施子阶段产物统一用横杠子编号 `stages/stage-design-<子编号>.md` 与 `stages/stage-plan-<子编号>.md`，不再直接使用原开发阶段级 `stage-design-N.md`、`stage-plan-N.md` 作实施产物文件名（本句保留 `stage-design-N.md`、`stage-plan-N.md` 旧名字面供静态检查匹配与对照阅读）；高层子文档仍按开发阶段编号命名 `high-level-design/stage-N.md`（小数开发子阶段如 `high-level-design/stage-4.1.md`），实施子阶段只引用不新建。
```

#### A22. 第 65 行括号内子串替换（② 档旧称「阶段设计」改「当前实施子阶段设计」）

将第 65 行内的子串：
```text
② 档改动随阶段设计一并处理
```
替换为：
```text
② 档改动随当前实施子阶段设计一并处理
```

**保持不动硬清单**（实施与验证时逐条比对 `git show HEAD:plugin/skills/coding-workflow/SKILL.md` 或对应原句存在性）：
- 第 44 行整行（流程图 `plan.md` 框，含「每个开发阶段一个改动结果（定义见第 4 节写 plan.md 一条）」）逐字不动。
- 「每个开发阶段只放一个改动结果（能单独设计、单独验证的结果）」连续原句在（A2 子串替换从逗号后开始，不动此前文字）。
- 「功能切片（能独立设计、实施、验收的改动单元）可以由多个开发阶段组成，每个开发阶段是一个改动结果」与「每个功能切片占一个整数族 N」逐字不动（第 129、143 行未改到的子句）。
- 通用规则第 2 条除第 166 行指定半句外的段落（第 161–165、167 行）、第 3 条（第 168 行）、第 5 条（第 170 行）、高层设计第 1、3、4、5 条（第 185、187、188、189 行）、开发第 3、6、9、10 条（第 195、198、201、202 行）逐字不动（因为本设计用子串替换或定点整行替换，这些行不在替换范围内）。

### 逐处改动 B：版本号文件（B1、B2）

- **B1**：`C:/Study/shared-skills/plugin/.claude-plugin/plugin.json` 第 4 行整行由 `"version": "1.46.19",` 改为：
```text
  "version": "1.46.20",
```
- **B2**：`C:/Study/shared-skills/.claude-plugin/marketplace.json` 第 9 行（`plugins` 数组中 `name` 为 `shared-skills` 的唯一插件条目的 `version` 字段）整行由 `"version": "1.46.19",` 改为：
```text
      "version": "1.46.20",
```
两文件其余字节（含缩进空格数）均不变，不新增字段。

> 技术检查合并处理记录（builder check 与 `criteria-checker` 按 project 档同一条消息各派一次；判据文件用阶段 3 已提交的新 `criteria.md`；两边回来统一合并，不重派不复检；不建审查报告文件）：
> - `criteria-checker` 不符合 1（漏「抽象」组与判据 12 作答）：属实，已在 `处理逻辑与错误` 后补 `**抽象**` 组并按判据 12 写「无」及理由。
> - `criteria-checker` 不符合 2 与 builder 问题 3（A6「类型」字段「『类型』或正文注明」与第 143 行六取值冲突）：属实，A6 改为内外层「类型」字段值都只填 `开发`，外层分组职责句按票 10 允许的落点固定写在外层「关键实现点」（与本需求 `plan.md` 实际写法一致，避免自造字段外说明块）。
> - `criteria-checker` 不符合 3 与 builder 问题 1（A13 把发起 `brainstorming` 限定为写设计文档子阶段，与 `requirements.md`「实施子阶段开发内循环」行、票 10 第 6 项、本设计 A1 与判据 10 顺序冲突）：属实，A13 改为「每个实施子阶段一律先通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design` 与按需读语言判据，再按原文分档」；不写设计文档档位明确「在已发起技能并按原文完成展示与确认（征得同意）后照原文直接实现并验证」（守住 `brainstorming` 原文 HARD-GATE，避免未加载原文时漏掉用户确认）；Spec 判据 10 步骤与 A1 流程图括号已同步同一口径。
> - builder 问题 2（A6 漏「高层适用但按现行规则无需补写而未建子文档」分支，会要求填不存在子文档路径与不可达 `frozen` 判据）：属实，A6 外层「目的/关键实现点」「改哪些文件」「完成判据」与内层「目的/关键实现点」「完成判据」均补齐三分支（已建子文档 / 未建子文档 / 高层不适用），未建子文档分支的引用去向与阶段 3 已定稿 `criteria.md` 判据 1、`detailed-design/SKILL.md` 第 12、34 行逐字对齐；A17 同步补「不展开」无步骤编号行口径。
> - builder 问题 4（A6 多加的「子阶段标（已完成）并引用块记录」与第 98 行「阶段内不提交」边界不清）：根因是 Spec 初稿在票 10 五字段之外自行加了子阶段「（已完成）」与引用块要求。删去该自行加出的标记句，改为写明「实施子阶段属开发阶段内部单位，在所属开发阶段结束时按总则统一本地提交，实施子阶段不单独提交」（不改第 98 行原文，不新增子阶段提交节点；与本需求 3-1 已执行做法一致）。

## What's left to the builder

以下内容留给实施者按规则独立处理，不需再向设计作者追问：
- Edit 调用的先后顺序与是否并行（对同一文件的多个互不重叠 Edit 可顺序执行；每次 Edit 前确认 `old_string` 在目标文件中唯一匹配，若某个通用子串出现多于一次，按 A 段说明把 `old_string` 向该行前后各扩一句原文使其唯一，替换范围仍不超出指定行，并在 `Global Constraints` 外不改任何未列行）。
- 验证方式：不新建代码测试文件，在 Bash 内定义文本断言函数（检查关键新规则句、`cw_has` 边界字面、五字段名、三处保持不动定义句与第 44 行及未改保留行 `git diff` 对比、版本两处均为 `1.46.20` 且 JSON 解析有效）先跑出 RED（当前未改时失败）再落 Edit 跑出 GREEN，并运行 `bash checks/verify.sh` 确认退出码为 0。开发自带验证属 TDD 文本断言，非测评阶段产物。
- 本子阶段实施完成后按宿主规则做一次本地 `git commit`（提交哪些文件：两个版本文件、`plugin/skills/coding-workflow/SKILL.md`、本设计文档、`stages/stage-plan-4-1.md` 以及本需求已更新的 `plan.md`（阶段 3 哈希回填与阶段 4 子阶段划分），精确 `git add` 不纳入其它目录未提交改动；无 AI 署名、不推送；临时执行账本放 `.tmp/stage-4-1/` 并在收尾收集 Ruling 后删除）。
