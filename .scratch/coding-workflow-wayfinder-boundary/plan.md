# coding-workflow-wayfinder-boundary 阶段计划

## 目标

在 `plugin/skills/coding-workflow/SKILL.md` 中把 wayfinder 阶段的界线写为「wayfinder 只管需求（方向、范围、规格）」：wayfinder 阶段只定需求层决策，写法、组织、落地层的方案留给后续设计阶段；同步调整地图完成条件与两处回退规则的限定，并抬版本号（`1.46.26` → `1.46.27`）。需求依据见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`，已在需求环节经用户核对（需求环节提交 `bef0bb9`）。
- `requirements.md`「改动项与改动边界」栏中 `skill-judge` 为「不进行」、`测评` 为「不进行」：不建 skill-judge 阶段，不设测评阶段，不做测试设计、落成与跑测。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.26`；本次改 `plugin/` 下原有技能内容，版本号抬最后一位至 `1.46.27`，两处保持一致。
- 工作区未提交改动（`.scratch/test-design-redesign/`）不属于本需求，本计划各阶段本地提交一律排除；只本地提交，不推送到远端。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次只改 `plugin/skills/coding-workflow/SKILL.md` 的 wayfinder 界线与相关表述并抬插件版本号；不改变系统边界、模块划分、依赖方向，不引入新的技术与部署约束，也不改变插件分发方式（`shared-skills` 插件仍原样拷贝 `plugin/` 分发）。改技能提示词文本不影响架构层要素。

结果：用户确认不适用判断后，按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/coding-workflow-wayfinder-boundary/architecture-design.md` 结论文档，`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-wayfinder-boundary/architecture-design.md`（新建）。

**关键实现点**

写前读 `shared-skills:architecture-design` 模板的「不适用模板」一节，按模板写「本层不适用」与五项依据（系统边界、模块划分、依赖方向、变化范围、技术与部署约束）；本阶段不跑设计流程、不派 `criteria-checker` 或 builder check、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；阶段 1 不适用不给 skill 建议，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`architecture-design.md` 按「不适用模板」写明五项不适用依据，不适用判断与依据经用户确认，`Status: frozen`。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 2：高层设计（全局）

**类型**：高层设计

**目的**

判断：不适用（此判断与依据写于此，需用户确认）。

依据：本次没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界变化；改动落点是 `coding-workflow/SKILL.md` 的规则文本与版本号，属于单一开发阶段内的一次文档文本修改，无跨阶段场景步骤段需要高层总文档或子文档约束。

结果：用户确认不适用判断后，按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/coding-workflow-wayfinder-boundary/high-level-design.md` 结论文档（总文档，不建子文档），`Status` 经 `draft` 到用户确认后标 `frozen`。

**改哪些文件**

`.scratch/coding-workflow-wayfinder-boundary/high-level-design.md`（新建）；不建 `.scratch/coding-workflow-wayfinder-boundary/high-level-design/` 目录及任何子文档。

**关键实现点**

写前读 `shared-skills:high-level-design` 模板的「不适用模板」一节；本阶段不跑高层设计流程、不派 `criteria-checker`、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；阶段 2 不适用不给 skill 建议，本阶段不列补充技能清单建议；用户确认结论文档后 `Status` 标 `frozen`。

**完成判据**

`high-level-design.md` 按「不适用模板」写明不适用依据，不适用判断与依据经用户确认，`Status: frozen`；未建任何高层子文档。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 3：开发（wayfinder 只管需求界线）（已完成）

> 2026-12-31 实施子阶段 3-1 按 `superpowers:brainstorming` 原文 small change 档位完成（短设计文档经 `criteria-checker` 核对 1 条不符合项已修并获用户批准，实施计划经用户确认）；`SKILL.md` 五处、两处版本号 `1.46.27` 落盘，最终评审（opus 子代理）判定 Ready to merge: Yes、无 Critical/Important；`checks/verify.sh` 的 `95-coding-workflow-skill.sh`、`70-version-consistency.sh`、`75-include-manifest.sh` 通过，`90-test-case-design.sh` 失败（test-case-design 的既有测试，与本需求无关，经用户确认用 `--no-verify` 提交）；提交 2399075。

**类型**：开发

**目的**

交付本需求唯一一个改动结果：在 `coding-workflow` 中写明 wayfinder 阶段只管需求（方向、范围、规格），按需求层判地图完成条件，回退规则只把需求缺口送回 wayfinder，并同步相关表述、抬版本号至 `1.46.27`。

高层设计不适用，无场景步骤段编号；本开发阶段对应的需求改动范围是 `requirements.md`「改动项与改动边界」栏所列全部交付改动。实施子阶段划分待阶段 3 开工时（高层不适用处理完成后、首个实施子阶段发起 `superpowers:brainstorming` 之前）按切分标准划定并补入下方内层小节。

**改哪些文件**

高层不适用，不建 `high-level-design/stage-3.md`（本项按写法说明注明）。预期交付文件：

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行。高层设计不适用（依阶段 2 已冻结不适用结论，不建高层子文档、不写「无需补写」子文档）。
- 实施子阶段划分待阶段 3 开工时（高层不适用处理完成后、首个实施子阶段发起 `superpowers:brainstorming` 之前）按切分标准划定并补入下方内层小节。
- 核心实现要点（供实施子阶段设计承接，完整口径以 `requirements.md` 为准）：
  - `SKILL.md` 的 `mattpocock-skills:wayfinder` 一节写界线：wayfinder 阶段（含地图上的决策票与 grilling 提问）只定需求层（方向、范围、规格）的决策；写法、组织、落地层的方案留给后续设计阶段；含判据一句与括号两边的代表类目。
  - 写明凡走 wayfinder 的地方都只管需求（不区分首次发起与后续补票）；哪些地方用 wayfinder 按原有规则。
  - 第 4 节总则与需求环节第 6 条把回 wayfinder 的「需要用户定夺的缺口」限定为需求缺口；设计阶段（含阶段 1、2）的实现层取舍不回 wayfinder，留给当前设计阶段按自己的流程交用户选。
  - 地图完成条件按需求层判（第 3 节流程图与 wayfinder 一节一致）：需求层决策都已定、没有待定的需求项即可进入需求环节；实现层待定项不进 wayfinder、不纳入完成条件。
  - 四处表述一致、不互相冲突；不动第三方技能、`references/`、其它流程节点。
  - 版本号同步 `1.46.26` → `1.46.27`。

**完成判据**

本阶段高层侧前置已满足（阶段 2 已按不适用规则完成且结论文档 `Status: frozen`）；下属全部实施子阶段完成（各实施子阶段按原文规模分档完成相应确认、实现与开发自带验证通过）且合起来覆盖本阶段全部需求改动范围（即 `requirements.md`「改动项与改动边界」所列全部交付文件改动）；`requirements.md`「怎么算做完」中属于开发交付的验收条件全部满足。

**补充技能清单**

- mattpocock-skills:writing-for-agents：改写技能提示词与规则文本时，按给模型写文档的写法把关
- superpowers:writing-skills：编辑既有技能时的写法与部署前自检指引

#### 实施子阶段 3-1：wayfinder 只管需求界线并抬版本号（已完成）

> 2026-12-31 短设计文档（small change 档位）与实施计划经用户批准；交付 `plugin/skills/coding-workflow/SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；最终评审判定无 Critical/Important，2 条 Minor 记 deferred；提交 2399075。

**类型**：开发

**目的**

在 `coding-workflow` 的 `SKILL.md` 中写明 wayfinder 阶段只管需求（方向、范围、规格）的界线，同步地图完成条件与回退规则限定，并抬版本号（高层设计不适用，对应需求条目为 `requirements.md`「改动项与改动边界」中 `plugin/skills/coding-workflow/SKILL.md` 与版本号文件两项）。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `stages/stage-design-3-1.md`、`stages/stage-plan-3-1.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段范围即「目的」所列条目，与阶段 3 全部需求改动范围一致；高层设计不适用，不新建、不修改高层子文档，实施产物引用阶段 2 已冻结高层不适用结论（`high-level-design.md`）。按 `requirements.md`「改动项与改动边界」改：`SKILL.md` 第 3 节流程图 wayfinder 行的地图完成条件口径、第 4 节总则「任意节点发现需要用户定夺的缺口」、第 4 节 `mattpocock-skills:wayfinder` 一节（界线本体、判据、适用入口、地图完成条件）、第 4 节需求环节第 6 条「需要用户定夺的缺口」的限定；两处版本号 `1.46.26` → `1.46.27`。按 `superpowers:brainstorming` 原文规模分档走对应档位流程，并做开发自带文本验证（规则文本核对、其余文件无 diff、两处版本号一致、`bash checks/verify.sh` 通过）；不改 `evals/`。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`coding-workflow/SKILL.md` 的规则改动满足 `requirements.md`「怎么算做完」中属于开发交付的验收条件；`plugin.json` 与 `marketplace.json` 版本号均为 `1.46.27`；`bash checks/verify.sh` 通过。

## 依赖关系

- 阶段 1（架构设计）与阶段 2（高层设计）为全局设计判断阶段：均判不适用，各自写结论文档并经用户确认冻结后，开发阶段（阶段 3）才开始本阶段高层处理与实施子阶段流程。
- 阶段 3 是唯一开发阶段，无开发阶段之间的外部依赖。
- `skill-judge` 与 `测评` 均为「不进行」：不建 skill-judge 阶段、不设测评阶段，阶段 3 完成后直接进入交付（按用户指示决定是否推送）。

## 范围外

- 第三方技能：不改 `mattpocock-skills:wayfinder`、`mattpocock-skills:grilling` 两个第三方技能本身。
- 模板与其他流程节点：不改 `plugin/skills/coding-workflow/references/` 下的模板（含 `references/plan.md`）与其他流程节点。
- skill-judge：不进行：不建 skill-judge 阶段，不读判据，设计与实施时不按判据改。
- 测评：不设测评阶段，不做测试设计、落成与跑测；不修改 `evals/` 下任何文件。
- `GLOSSARY.md`、`checks/`、其它技能与判据：不在本次范围。
- 其它工作的未提交改动：不纳入本需求各阶段提交。
- 推送到远端（`git push`）与创建 PR：本流程各阶段只做本地提交，何时推送由用户决定。
