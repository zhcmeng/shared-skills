# coding-workflow 实施子阶段拆分与详细设计收敛 阶段计划

## 目标

把 `coding-workflow` 的开发流程规则改为「每个开发阶段统一设至少 1 个实施子阶段」，并让 `detailed-design` 的产物命名、派单依据与判据文件按本实施子阶段增量与精确引用收敛；抬插件版本号至 1.46.20 并过 `bash checks/verify.sh`；完成一个覆盖全部目标技能包的 `skill-judge` 阶段。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`（用户已核对）。
- wayfinder 地图全部票已关闭，`Not yet specified` 为「（无）」；实施依据为 `map.md` `Decisions so far` 所列 7 张有效决策票（01、02、03、04、05、08、10）的 `Answer` 与 `Out of scope`。票 06、07、09 为作废或停用留档票，不作为实施依据。
- 根 `GLOSSARY.md` 已有「改动结果」「实施子阶段」「功能切片」词条；实施与文档中统一使用这三个术语，不使用「主模块」，不把「独立有用性」写进「改动结果」定义。
- 本需求实施期间宿主会话加载的 `shared-skills` 插件缓存仍是改动前版本（1.46.19）。实施时照样通过 Skill 工具发起要求的技能（`brainstorming`、`detailed-design`、`domain-modeling` 等）并按原文规模分档做检查与批准，但设计内容与条文改动以已批准的 `requirements.md`、本计划、阶段设计文档与上述已定票为准；遇到旧判据对纯文本规则改动不适用的条目，按该判据文件允许的不适用写法处理，不篡改判据条文以迎合，也不跳过技能调用。
- 工作区隔离：只改动 `plan.md` 列出的文件与 `.scratch/coding-workflow-main-module-stages/` 下本需求产物；仓库中其它未提交改动（如 `.scratch/test-design-redesign/` 等）不纳入本需求提交。主工作目录保持 `main`。
- 每个阶段结束时做一次本地 `git commit`（只本地、不推送，提交信息不加 AI 署名）；版本号在全部开发阶段内统一抬一次到 `1.46.20`（两处一致，后续同一批 `skill-judge` 修复不重复抬号）。
- 交付前复核：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本均为 `1.46.20`，`bash checks/verify.sh` 退出码为 0。

## 阶段

### 阶段 1：架构设计（已完成）

> 结果：架构设计不适用结论经用户确认，`architecture-design.md` `Status: frozen`；未派技术检查。
> 提交：`1a149f7`（本地提交，未推送）。


**类型**：架构设计

**目的**

交付架构层结论：判断阶段 1 架构设计**不适用**并写 `architecture-design.md` 结论文档。
判断依据（按 `architecture-design` 模板「不适用模板」五项）：本次只修改既有两个技能包内已有的规则与判据文本并抬版本号——系统边界不变（宿主模型、使用者与插件包边界不动）；模块划分不变（不新增、删除或拆分模块、技能包或包内文件）；依赖方向不变（`coding-workflow` 与 `detailed-design` 等既有调用关系不增减）；变化范围归属不变（不把外部变化改配到别的模块/技能包吸收）；技术与部署约束不变（仍是 Markdown 技能包文件与插件版本号分发）。

**改哪些文件**

- `.scratch/coding-workflow-main-module-stages/architecture-design.md`（新建，不适用结论文档）

**关键实现点**

- 写前读 `plugin/skills/architecture-design/references/architecture-design-template.md` 的「不适用模板」节现文，按其五项三列表格（项、判断、依据）写「本层不适用」与逐项依据。
- 按通用规则第 3 条：`Status` 走 `draft` → `frozen`，不派 `criteria-checker`、不跑 `domain-modeling`、不做实施；用户确认后标 `frozen`。
- 用户核对本计划时先确认阶段 1 适用性判断。

**完成判据**

`architecture-design.md` 按不适用模板写完、适用性判断与依据经用户确认、`Status` 为 `frozen`。

### 阶段 2：高层设计（已完成）

> 结果：高层设计不适用结论经用户确认，`high-level-design.md` `Status: frozen`；未派技术检查，后续开发阶段不建高层子文档。
> 提交：`33c55c1`（本地提交，未推送）。

**类型**：高层设计

**目的**

交付高层设计层结论：判断阶段 2 高层设计**不适用**并写 `high-level-design.md` 结论文档。
判断依据（按 `high-level-design` 模板「不适用模板」四项）：本次改的是给模型读的提示词流程规则与判据条目文本——场景数据流不适用（不改跨组件运行时的数据流与模块间数据传递，只约定 Markdown 规则怎么写）；通信协议不适用（不定义或修改任何通信协议、消息格式与外部调用契约）；持久化不适用（无数据库、文件持久化结构或存储事务设计）；事务边界不适用（无事务、回滚或并发一致性边界设计）。
判不适用后，各开发阶段不建高层子文档、不派子文档 `criteria-checker`、不做子文档 `domain-modeling`，在开工后直接按统一规则划分至少 1 个实施子阶段写入 `plan.md` 再逐个子阶段开发（与票 10「高层设计不适用时」分支一致）。

**改哪些文件**

- `.scratch/coding-workflow-main-module-stages/high-level-design.md`（新建，总文档不适用结论文档；不建 `high-level-design/` 目录与任何子文档）

**关键实现点**

- 写前读 `plugin/skills/high-level-design/references/high-level-design-template.md` 的「不适用模板」节现文，按场景数据流、通信协议、持久化、事务边界四项三列表格（项、判断、依据）写「本层不适用」与依据。
- `Status` 走 `draft` → `frozen`，用户确认后标 `frozen`；不派 `criteria-checker`、不跑 `domain-modeling`、不执行。
- 用户核对本计划时先确认阶段 2 适用性判断（若改判适用，回写本计划并补做完整高层总文档）。

**完成判据**

`high-level-design.md` 按不适用模板写完、适用性判断与依据经用户确认、`Status` 为 `frozen`。

### 阶段 3：detailed-design 判据文件与派单产出对齐（已完成）

> 结果：实施子阶段 3-1 设计（含实现后整体评审发现的 Important 与 Minor 退回修订版）经重走检查与用户批准、实施计划确认后按 Native 完成；`criteria.md` 收敛为只审本实施子阶段增量并支持精确引用并入（去公开符号 20 计数，判据 14/15 与判据格式保留），`detailed-design/SKILL.md` 五处对齐 `stage-design-<子编号>.md` 与新派单依据；全部评审 Minor 已修，判据格式与保护行核对及 `checks/verify.sh` 均通过。
> 提交：`c64f9bf`（本地提交，未推送）。

**类型**：开发

**目的**

交付一个改动结果：`detailed-design` 技能包的审查口径与产物派单约定按「以实施子阶段为单位、只写增量并精确引用定稿」收敛，改完该技能包两个指定文件并各自通过审查与用户批准。

**改哪些文件**

- `plugin/skills/detailed-design/references/criteria.md`
- `plugin/skills/detailed-design/SKILL.md`
- 本阶段实施子阶段产物（位于 `.scratch/coding-workflow-main-module-stages/` 下）：`stages/stage-design-3-1.md`、`stages/stage-plan-3-1.md`（本子阶段对应产物由其详细设计明确是否产生，走写设计文档与实施计划档位时按此名落盘）。

**关键实现点**

- 本开发阶段实施子阶段划分（2026-12-30 于阶段 2 冻结后定）：共 1 个实施子阶段，即 `3-1`，顺序为 `3-1`；全部改动范围由该子阶段覆盖。
- 阶段 2 结论冻结后、第一个实施子阶段发起 `brainstorming` 前，在本小节下按票 10 切分标准统一划分至少 1 个实施子阶段（`#### 实施子阶段 3-1` 等，五字段照填），全部子阶段合起来覆盖下列全部改动点且不遗漏、不重叠；划分随第一个子阶段设计提交用户批准时一并说明。
- 改动点（对应范围）：
  1. `criteria.md` 判据收敛（票 01、票 08）：第 5 行去「公开符号 20 个」；总则范围段写只审本份（本实施子阶段）改动、依据文档是对照非重列清单、符合格式的精确引用并入视为已写且增量与定稿须一致；引用格式写死「`<文档路径>` 的 `<小节标题 / 条目名 / 接口名或步骤号>`」，「同前」「见前文」不合格；判据 1 补高层不适用合格句、高层适用引用所属开发阶段已冻结子文档场景名与步骤编号；判据 3 改为与架构暴露面对应项不冲突、只列本份新增或改动接口；判据 7 去 20 上限只查本份新增或改签名公开函数的参数个数（超 4 收参数对象或写理由）与万能类型（有则说明理由）；判据 12 只登记本份新引入或改动的对外抽象使用者名单与数量（私有函数与私有常量不登记，已冻结前序抽象不因本条直接删）；判据 2 限本份相关约束；判据 4、5、6、8、9、10、11、13 限定为本份新增或改动项；判据 14、15 文字保留。
  2. `detailed-design/SKILL.md` 五处（票 02 第 2 小项 + 票 01、08）：第 8、14 行改「实施子阶段」；第 12 行高层子文档冻结条件改为所属开发阶段已冻结那份（实施子阶段不另建子文档）；第 18 行产出改为 `stages/stage-design-<子编号>.md`；第 34 行被审文档改为当前子阶段详细设计路径、依据文档保留四个固定路径并补所属开发阶段已冻结子文档（适用时）与本设计引用到的全部定稿文档路径。
- 保留 `criteria.md` 供 `criteria-checker` 核对的判据文件格式（每条含「要回答」「合格」与总则格式），避免触发「判据文件格式不支持核对」。
- 每个实施子阶段各自发起 `superpowers:brainstorming` 与 `detailed-design`，按原文规模分档做技术检查与用户批准、`writing-plans` 并执行；批准前调整后续未批准子阶段划分并同步本 `plan.md`，已批准或已执行完的不重拆。

**完成判据**

本阶段全部实施子阶段均完成（各写设计文档档位的详细设计已批准且实现验证完成，走不写设计文档档位的按原文完成与验证）；两个目标文件内容与票 01、02、08 的 `Answer` 一致；`criteria.md` 保持判据文件格式。

#### 实施子阶段 3-1：detailed-design 判据文件与派单产出对齐

**类型**：开发

**目的**

完成 `plugin/skills/detailed-design/references/criteria.md` 判据收敛与 `plugin/skills/detailed-design/SKILL.md` 五处对齐，覆盖阶段 3 全部改动范围（对应 `requirements.md`「范围内」中的「`detailed-design` 判据文件收敛」「`detailed-design/SKILL.md` 对齐」「精确引用与检查、执行并入」「子阶段编号与产物命名」条目；高层设计不适用已冻结于 `high-level-design.md`）。

**改哪些文件**

- `plugin/skills/detailed-design/references/criteria.md`
- `plugin/skills/detailed-design/SKILL.md`
- `.scratch/coding-workflow-main-module-stages/stages/stage-design-3-1.md`（写设计文档档位时）
- `.scratch/coding-workflow-main-module-stages/stages/stage-plan-3-1.md`（写实施计划档位时）

**关键实现点**

- 本开发阶段只划 1 个实施子阶段（3-1），串行顺序即本子阶段本身；依据：判据文件中的「引用定稿并入核对」与 `SKILL.md` 第 34 行「派单依据给齐被引用定稿路径」是同一契约的两面，且产物命名 `<子编号>` 同时写在两文件里，拆成两份设计会互相等对方口径，属强耦合不硬拆。
- 引用 `high-level-design.md`（不适用，`Status: frozen`）、`requirements.md` 与 `nonfunctional-requirements.md`（均 `ready`）、票 01、票 02 第 2 小项、票 08 的 `Answer` 作为设计依据。
- 详细设计文档按 `superpowers:brainstorming` 原文 Written Design 栏目结构写，写明本子阶段新增或改动的具体文字与精确引用定稿位置；按原文规模分档做技术检查（按现行规则派 `criteria-checker` 时依据文档给齐上述文件路径），经用户批准后用 `superpowers:writing-plans` 写 `stages/stage-plan-3-1.md` 并执行。

**完成判据**

`stages/stage-design-3-1.md` 经现行分档技术检查处理并获用户批准（或按原文不写设计文档档位完成相应确认）；`criteria.md` 与 `detailed-design/SKILL.md` 按批准内容改完，判据文件格式保持受支持，`criteria.md` 与 `SKILL.md` 之间的产物命名和依据文档口径一致。

### 阶段 4：coding-workflow 实施子阶段流程规则与版本收敛（已完成）

> 结果：实施子阶段 4-1 设计（含 Final Review 后按评审 8 条 Minor 修订的修订版）经重走技术检查（builder check 与 `criteria-checker`）与用户批准、实施计划更新后按 Native 完成；`coding-workflow/SKILL.md` 按 A1–A22 应用实施子阶段统一规则，两处版本号抬到 `1.46.20` 且一致，全套断言与回归、`checks/verify.sh` 均通过。
> 提交：`0b8d1bb`（本地提交，未推送）。

**类型**：开发

**目的**

交付一个改动结果：`coding-workflow` 开发流程统一按实施子阶段组织并抬版本到 1.46.20，改完 `coding-workflow/SKILL.md` 与两处版本号文件并通过仓库静态检查。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- 本阶段实施子阶段产物（位于 `.scratch/coding-workflow-main-module-stages/` 下）：`stages/stage-design-4-1.md`、`stages/stage-plan-4-1.md`（实施子阶段 4-1 对应产物）。高层设计不适用已冻结于 `high-level-design.md`，本阶段不建 `high-level-design/stage-N.md`。

**关键实现点**

- 本开发阶段实施子阶段划分（2026-12-30 于阶段 3 完成、开工时定）：共 1 个实施子阶段，即 `4-1`，串行顺序即 `4-1`；全部改动范围（`coding-workflow/SKILL.md` 规则改写与两处版本号抬升）由 `4-1` 完整覆盖，不遗漏、不重叠；本开发阶段在 `plan.md` 中作为分组小节，负责统筹下属实施子阶段（高层设计不适用，无需另建高层子文档），本身不直接写详细设计或实施计划、不直接执行。
- 按票 10 `Answer` 第 7 条改 `coding-workflow/SKILL.md` 落点：写 `plan.md` 一条（保留「每个开发阶段只放一个改动结果」，写统一父子小节结构、命名、依赖写法与完成判据归属）、第 135 行四条核对衔接句、第 143 与 147 行编号与父子小节规则、高层设计第 2 条衔接句（第 186 行，子文档内容/检查/冻结规则不动）、通用规则第 1 与第 4 条（子阶段检查与 `domain-modeling` 单位）、开发第 1–8 条（开发第 1–7 条在第 193–199 行，先处理子文档再划子阶段、逐个子阶段走开发内循环、第 7 条 `Spec` 与引用及顺引用读入；第 8 条以实施子阶段设计文档为对象）、第 3 节流程图（第 70 行等处）与第 6 节产物目录树（第 240–245 行）。
- 术语与现行定义保持：第 129 行「每个开发阶段只放一个改动结果（能单独设计、单独验证的结果）」、功能切片定义句与编号建议、第 3 节流程图括号保持原文不改（票 02 第 1 小项）。
- 静态检查兼容：确保 `SKILL.md` 仍含 `high-level-design/stage-N.md`、`stage-design-N.md`、`stage-plan-N.md` 字样（目录树/对照句保留）及五个阶段字段名；`references/plan.md`、`checks/`、`criteria-checker-dispatch.md` 一律不改。
- 版本号在本阶段开发任务内抬一次：`plugin.json` 与 `marketplace.json` 的 `version` 均改为 `1.46.20`（批次内后续 `skill-judge` 修复不再抬号）。
- 跑 `bash checks/verify.sh` 至退出码为 0。
- 子阶段 `4-1` 各自发起 `superpowers:brainstorming` 与 `detailed-design`（写设计后、技术检查前发起 `mattpocock-skills:domain-modeling`），按原文规模分档做技术检查与用户批准、`writing-plans` 写计划确认并执行。

**完成判据**

高层设计不适用结论已冻结于 `high-level-design.md`（`Status: frozen`，不建子文档）；本阶段唯一实施子阶段 4-1 完成（详细设计经分档技术检查与用户批准、实现与验证通过），下属产物合起来覆盖本阶段全部改动范围；`coding-workflow/SKILL.md` 内容与票 10、02 的 `Answer` 一致；两处版本号为 `1.46.20` 且一致；`bash checks/verify.sh` 退出码为 0。

#### 实施子阶段 4-1：coding-workflow 流程规则与版本号统一收敛

**类型**：开发

**目的**

完成 `plugin/skills/coding-workflow/SKILL.md` 统一实施子阶段规则改写与两处插件版本号抬升至 `1.46.20`（覆盖阶段 4 全部改动范围，对应 `requirements.md`「范围内」的「开发阶段内统一设实施子阶段」「`plan.md` 父子小节与依赖写法」「子阶段编号与产物命名」「实施子阶段开发内循环」「`coding-workflow/SKILL.md` 条文落点」「已完成部分与版本号」条目；高层设计不适用已冻结于 `high-level-design.md`，本实施子阶段不建高层子文档）。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `.scratch/coding-workflow-main-module-stages/stages/stage-design-4-1.md`（写设计文档档位时）
- `.scratch/coding-workflow-main-module-stages/stages/stage-plan-4-1.md`（写实施计划档位时）

**关键实现点**

- 本开发阶段只划 1 个实施子阶段（4-1）。切分依据：横杠编号 `<子编号>`、`stages/stage-design-<子编号>.md` 与 `stage-plan-<子编号>.md` 命名、父子小节五字段、共用冻结高层子文档与引用链口径在写 `plan.md` 条、高层第 2 条、通用规则第 1/4 条、开发第 1–8 条与流程图、目录树中交叉引用，拆开会让两份设计互相等对方命名与结构才能写清，属强耦合不硬拆；版本号抬到 `1.46.20` 是本批技能规则改动交付的必要组成（不单独形成另一交付物），且版本抬升规则简单独立、与 SKILL 规则文字无设计依赖等待，放同一内聚子阶段一并交付与验证。
- 引用 `high-level-design.md`（不适用，`Status: frozen`）、`architecture-design.md`（不适用，`Status: frozen`）、`requirements.md` 与 `nonfunctional-requirements.md`（均 `ready`）、票 10 `Answer`（尤其第 1–8 条）、票 02 `Answer` 第 1 项、票 08 引用并入与已完成的阶段 3 定稿（`plugin/skills/detailed-design/SKILL.md` 与 `references/criteria.md` 已改后内容、`stages/stage-design-3-1.md`）作为依据。
- 保留现行句与静态检查字面硬约束：第 129 行「改动结果（能单独设计、单独验证的结果）」括号定义、功能切片定义与编号建议、流程图「改动结果」括号不改；`SKILL.md` 保留 `high-level-design/stage-N.md`、`stage-design-N.md`、`stage-plan-N.md` 字样与 `类型`、`目的`、`改哪些文件`、`关键实现点`、`完成判据` 五个字段名（供 `95-coding-workflow-skill.sh` 的 `cw_has` 词边界匹配）。
- 详细设计按 `superpowers:brainstorming` 原文 Written Design 写并精确引用上述定稿位置；写后、技术检查前通过 Skill 发起 `mattpocock-skills:domain-modeling`；按 `brainstorming` 原文规模分档做技术检查（`criteria-checker` 判据按已拍定阶段 3 收敛口径对照，宿主旧判据不适用条目写明不适用理由）并经用户批准；批准后通过 Skill 发起 `superpowers:writing-plans` 写 `stages/stage-plan-4-1.md` 并确认后执行。

**完成判据**

`stages/stage-design-4-1.md` 经分档技术检查处理并获用户批准（或按原文对应档位完成相应确认）；`coding-workflow/SKILL.md` 按批准设计改完且保留现行定义句与静态检查所需字面，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `version` 均为 `1.46.20`，`bash checks/verify.sh` 退出码为 0，实现验证（文本断言与仓库检查）通过。

### 阶段 5：skill-judge 审查与修复（已完成）

> 结果：按 `skill-judge-dispatch.md` 派一个通用子代理触发 `shared-skills:skill-judge` 审 `coding-workflow` 与 `detailed-design` 两个技能包；首轮 6 条问题（两条禁令补原因、精简长段并把 `plan.md` 字段细则下沉 `references/plan.md`、补内层小节骨架、`detailed-design/SKILL.md` 章节重排、`criteria.md` 总则与判据 1 拆条、统一「高层子文档」称谓）全部修复，复审续报 2 条低（`references/plan.md` 写法说明标注、`criteria-checker-dispatch.md` 旧叫法）修复后同一子代理复审「没发现问题」；两处版本保持 `1.46.20`，`checks/verify.sh` 通过。
> 提交：`<PENDING>`（本地提交，未推送）。

**类型**：skill-judge

**目的**

对本次改动涉及的两个技能包目标做一次 `skill-judge` 审查并修复到复审无问题。

**改哪些文件**

- `plugin/skills/coding-workflow/` 内被审查出问题且需修复的文件
- `plugin/skills/detailed-design/` 内被审查出问题且需修复的文件
（仅改审查发现的问题文件，不扩展到其它技能包。）

**关键实现点**

- 写实施计划/派单前读 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 现文，照其派单模板派一个通用子代理触发 `shared-skills:skill-judge` 审上述两个目标包（一个包合为一个目标）。
- 主代理按问题清单修复（本次新引入问题与目标原有旧问题都修），交同一个子代理复审，循环到没有问题。
- 本阶段不写设计文档与实施计划（外层阶段不写；按 skill-judge 段规则直接执行）、不派 `criteria-checker`、不做 `domain-modeling`、不抬版本号；交付前由主流程在「前提」复核版本与 `bash checks/verify.sh`。

**完成判据**

同一个负责审查的子代理对本次两个目标包复审判定没有问题。

## 依赖关系

- 阶段 2 依赖阶段 1（先确认架构层结论，再按顺序完成高层层结论；两者均不适用时为先后写结论文档）。
- 阶段 3 依赖阶段 2（全局结论已定，阶段 3 开工时在阶段 2 结论已冻结的前提下划分本阶段实施子阶段并展开详细设计）。
- 阶段 4 依赖阶段 3（阶段 4 改 `coding-workflow/SKILL.md` 时必须使用阶段 3 已定稿的 `stage-design-<子编号>.md` 命名、`criteria.md` 引用与判据口径、`detailed-design/SKILL.md` 派单依据口径；实施子阶段 4-1 在阶段 3 全部实施子阶段完成后开工）。
- 阶段 5 依赖阶段 3、4（依赖全部开发阶段完成；本次不进行测评，不设测评阶段，`skill-judge` 排在全部开发阶段之后）。
- 各开发阶段内部的实施子阶段按 `<子编号>` 序号串行执行（顺序写各阶段小节「关键实现点」）。

## 范围外

- 测评：不进行测评、不设测评阶段、不做测试设计与落成跑测、不改 `evals/`（开发自带的 TDD 与单元测试照做）。
- 旧产物回溯：不回溯改写任何既有项目或本仓库其它 `.scratch/<其它需求>/` 下产物，已冻结旧文档不退回、不重写。
- 高层设计技能与规则：不改 `plugin/skills/high-level-design/` 下任何文件（含模板与 `criteria.md`），不改高层生成、判据与冻结规则。
- 骨架与检查脚本：不改 `plugin/skills/coding-workflow/references/plan.md` 骨架；不改 `checks/` 下静态检查脚本；不改 `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`。
- 其它技能与档位规则：不改 `architecture-design`、`language-idioms`、`requirements-doc`、`nonfunctional-requirements`、`skill-judge`、`test-case-design` 等技能正文；不改 `superpowers:brainstorming` 各档位规则。
- 阈值与术语：不设行数、符号数或步骤数规模硬阈值；不引入「主模块」术语。
