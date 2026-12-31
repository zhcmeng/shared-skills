# coding-workflow-minor-fix-judge-confirm 阶段计划

## 目标

`coding-workflow` 两条规则改动：开发阶段执行实施计划时，评审报出的 Minor 默认全部修复（修它要改上游文档时停下问用户，用户可只处理其中一部分）；skill-judge 返回问题清单后不再自动修改，交用户确认（可只修一部分或全不修）；经 skill-judge 复审；抬版本号（`1.46.29` → `1.46.30`）。需求依据见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`，已在需求环节经用户核对。
- `requirements.md`「改动项与改动边界」栏中 `skill-judge` 为「进行」、`测评` 为「不进行」：建 skill-judge 阶段，不设测评阶段，不做测试设计、落成与跑测。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.29`；本次改 `plugin/` 下技能文件，版本号抬最后一位至 `1.46.30`，两处保持一致。
- 工作区未提交改动（`.scratch/test-design-redesign/`）不属于本需求，本计划各阶段本地提交一律排除；只本地提交，不推送到远端。
- `plan.md`（本文件）写完后停下来交用户确认（用户可调整某个阶段），确认后才开始阶段 1。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

判断：不适用；判断与依据写进本阶段「目的」，不单独交用户确认。

依据：本次只改 `coding-workflow` 的规则文本并抬插件版本号；不改变系统边界、模块划分、依赖方向，不引入新的技术与部署约束，也不改变插件分发方式（`shared-skills` 插件仍原样拷贝 `plugin/` 分发）。改技能规则文本不影响架构层要素。

结果：按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/coding-workflow-minor-fix-judge-confirm/architecture-design.md` 结论文档，写完即 `Status: frozen`，不等用户确认，进入下一阶段。

**改哪些文件**

`.scratch/coding-workflow-minor-fix-judge-confirm/architecture-design.md`（新建）。

**关键实现点**

写前读 `shared-skills:architecture-design` 模板的「不适用模板」一节，按模板写「本层不适用」与五项依据（系统边界、模块划分、依赖方向、变化范围、技术与部署约束）；本阶段不跑设计流程、不派 `criteria-checker` 或 builder check、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；阶段 1 不适用不给 skill 建议，本阶段不列补充技能清单建议；写完即标 `Status: frozen`，不等用户确认，也不单独交用户确认适用性判断。

**完成判据**

`architecture-design.md` 按「不适用模板」写明五项不适用依据，`Status: frozen`；不单独向用户确认适用性判断与冻结。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 2：高层设计（全局）

**类型**：高层设计

**目的**

判断：不适用；判断与依据写进本阶段「目的」，不单独交用户确认。

依据：本次改动是 `coding-workflow` 两处规则文本修改与版本号，没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界变化；无跨阶段场景步骤段需要高层总文档或子文档约束。

结果：按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/coding-workflow-minor-fix-judge-confirm/high-level-design.md` 结论文档（总文档，不建子文档），写完即 `Status: frozen`，不等用户确认，进入下一阶段。

**改哪些文件**

`.scratch/coding-workflow-minor-fix-judge-confirm/high-level-design.md`（新建）；不建 `.scratch/coding-workflow-minor-fix-judge-confirm/high-level-design/` 目录及任何子文档。

**关键实现点**

写前读 `shared-skills:high-level-design` 模板的「不适用模板」一节；本阶段不跑高层设计流程、不派 `criteria-checker`、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；阶段 2 不适用不给 skill 建议，本阶段不列补充技能清单建议；写完即标 `Status: frozen`，不等用户确认，也不单独交用户确认适用性判断。

**完成判据**

`high-level-design.md` 按「不适用模板」写明不适用依据，`Status: frozen`；未建任何高层子文档；不单独向用户确认适用性判断与冻结。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 3：开发（Minor 默认修复与停问规则）（已完成）

> 2026-12-31 实施子阶段 3-1 完成：`coding-workflow/SKILL.md`「开发」第 5 条下加「评审 Minor 默认修复与上游文档停问规则」子项；设计经 `criteria-checker` 判据核对通过并获用户批准，实施计划经用户确认，按 Native 执行；最终评审（opus 子代理）判定 Ready to merge: Yes、无 Critical/Important、3 条 Minor 已按本需求规则默认修复（台账提交范围、实施计划 Expected 文字、验证脚本补 U+FE0F 断言）；`checks/verify.sh --changed` 的 `75-include-manifest.sh`、`95-coding-workflow-skill.sh` 通过，`90-test-case-design.sh` 既有失败经用户确认用 `--no-verify` 提交；提交 87a6737。

**类型**：开发

**目的**

交付改动结果一：给 `plugin/skills/coding-workflow/SKILL.md` 加规则——开发阶段执行实施计划时（`superpowers:executing-plans` / `superpowers:subagent-driven-development`），任务评审与最终评审报出的 Minor 等级发现默认全部修掉（不再照原文记 `minor (deferred)` 不修）；只有修某个 Minor 需要改上游文档时才停下问用户是否处理——需要改 `requirements.md` 或 `nonfunctional-requirements.md`（要退回 `needs-info`、重新交用户确认），或需要改已冻结的 `architecture-design.md` 或高层设计文档（`high-level-design.md`、`high-level-design/stage-N.md`：① 档退回 `draft`，或 ② 档保持 `frozen` 的同步修订）；用户可只处理其中一部分，选中的处理，没选的照原文记 `minor (deferred)`、列入收尾的「Deferred minors」清单、不转成 `Ruling:`；修当前实施子阶段设计文档、实施计划、代码或测试的 Minor 直接修、不问；修复方式照 superpowers 原文的修复 pass（TDD、不派二次复审），不在 `coding-workflow` 重述。

高层设计不适用，无场景步骤段编号；本开发阶段对应的需求改动范围是 `requirements.md`「改动项与改动边界」栏中 `plugin/skills/coding-workflow/SKILL.md` 的 Minor 修复规则部分。本阶段划分 1 个实施子阶段：实施子阶段 3-1（`plugin/skills/coding-workflow/SKILL.md` 的 Minor 修复规则；需求范围：`coding-workflow/SKILL.md` 的一行改动），按 3-1 执行。

**改哪些文件**

高层设计不适用，不建 `high-level-design/stage-3.md`（本项按写法说明注明）。预期交付文件，各实施子阶段实际改动文件见下属小节：

- `plugin/skills/coding-workflow/SKILL.md`

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档（高层不适用，不建）并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行。
- 实施子阶段清单：3-1（Minor 默认修复与停问规则；需求范围：`coding-workflow/SKILL.md` 的开发段规则），按 3-1 执行。
- 核心实现要点（供实施子阶段设计承接，完整口径以 `requirements.md` 为准）：
  - `coding-workflow/SKILL.md` 的开发段加「评审 Minor 默认修复」规则：默认全部修掉；修它要改上游文档时停下问用户（用户可只处理其中一部分）；其余直接修；用户不处理的照原文记 deferred、列「Deferred minors」清单；
  - 只写与 superpowers 原文不同的规则，不重述修复 pass、TDD、不派二次复审等原文细节；
  - 不改其它流程规则。

**完成判据**

本阶段高层侧前置已满足（高层不适用已按现行不适用规则完成）；下属全部实施子阶段完成且合起来覆盖本阶段全部需求改动范围（`coding-workflow/SKILL.md` 的 Minor 修复规则，验收见 `requirements.md`「怎么算做完」）。

**补充技能清单**

- mattpocock-skills:writing-for-agents：改写技能规则文本时，按给模型写文档的写法把关
- superpowers:writing-skills：编辑既有技能时的写法与部署前自检指引

#### 实施子阶段 3-1：Minor 默认修复与停问规则（已完成）

> 2026-12-31 短设计文档（small change 档位）经 `criteria-checker` 判据核对通过并获用户批准，实施计划经用户确认，按 Native 执行；交付 `plugin/skills/coding-workflow/SKILL.md`；最终评审判定无 Critical/Important、3 条 Minor 已修；提交 87a6737。

**类型**：开发

**目的**

覆盖 `requirements.md`「改动项与改动边界」中 `plugin/skills/coding-workflow/SKILL.md` 的改动：加「开发阶段评审报出的 Minor 默认全部修复；修它要改上游文档时停下问用户、用户可只处理其中一部分」规则（完整口径见 `requirements.md`「范围内」「正常结果」「异常结果」）。高层设计不适用，对应需求改动范围即本实施子阶段全部范围。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `stages/stage-design-3-1.md`、`stages/stage-plan-3-1.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段范围即「目的」所列条目；高层设计不适用，不新建、不修改高层子文档，实施产物引用阶段 2 已冻结高层不适用结论（`high-level-design.md`）。按 `requirements.md`「改动项与改动边界」改 `coding-workflow/SKILL.md` 的开发段：加「评审 Minor 默认修复」规则——默认全部修掉；修它要改上游文档（需求文档、非功能需求文档要重新确认；已冻结的架构设计、高层设计 ① 档或 ② 档）时停下问用户（用户可只处理其中一部分）；修当前实施子阶段设计文档、实施计划、代码或测试的 Minor 直接修、不问；用户不处理的照原文记 deferred、列「Deferred minors」清单、不转 `Ruling:`；修复方式照 superpowers 原文不重述；不改其它流程规则。按 `superpowers:brainstorming` 原文规模分档走对应档位流程，并做开发自带验证（改后规则文本对照 `requirements.md`「怎么算做完」核对、其它文件无 diff、`bash checks/verify.sh` 通过）。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`coding-workflow/SKILL.md` 的 Minor 修复规则满足 `requirements.md`「怎么算做完」中属于开发交付的验收条件；`bash checks/verify.sh` 相关检查通过。

### 阶段 4：开发（skill-judge 反馈后交用户确认）（已完成）

> 2026-12-31 实施子阶段 4-1 完成：`coding-workflow/references/skill-judge-dispatch.md` 四处改动（「阶段规则」第 2、3 条、「复审」、「结束条件」）与两处版本号抬至 `1.46.30`；设计经 `criteria-checker` 判据核对通过并获用户批准，实施计划经用户确认，按 Native 执行；最终评审（opus 子代理）判定 Ready to merge: Yes、无 Critical / Important / Minor；`checks/verify.sh --changed` 的 `70`（提交前提示版本号未抬，提交后消失）、`75`、`95` 通过，`90-test-case-design.sh` 既有失败经用户确认用 `--no-verify` 提交；提交 8fae8a2。

**类型**：开发

**目的**

交付改动结果二：改 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`——skill-judge 子代理返回问题清单后不再自动修改：把问题清单交用户，用户按编号选要修哪些（可只修其中一部分，或全部不修），当前会话只修用户选中的；阶段完成判据改为「用户选中的问题都修完，且复审判定没有待定的新引入问题」，用户没选的问题不要求修、不卡完成，全不选时阶段即完成；复审报出修复带出来的新问题同样交用户确认再修，直到没有新引入问题或用户选择都不修。落点两处：「阶段规则」第 3 条（问题范围：不交用户挑 → 交用户挑）与「复审」「结束条件」。并把两处版本号抬至 `1.46.30`。

高层设计不适用，无场景步骤段编号；本开发阶段对应的需求改动范围是 `requirements.md`「改动项与改动边界」栏中 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 的改动与两个版本号文件。本阶段划分 1 个实施子阶段：实施子阶段 4-1（`skill-judge-dispatch.md` 的 skill-judge 反馈确认规则与两处版本号；需求范围：`requirements.md`「改动项与改动边界」中 `skill-judge-dispatch.md` 一行与两个版本号文件），按 4-1 执行。

**改哪些文件**

高层设计不适用，不建 `high-level-design/stage-4.md`（本项按写法说明注明）。预期交付文件，各实施子阶段实际改动文件见下属小节：

- `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档（高层不适用，不建）并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行。
- 实施子阶段清单：4-1（skill-judge 反馈后交用户确认与版本号；需求范围：`skill-judge-dispatch.md` 的规则改动与两处版本号文件），按 4-1 执行。
- 核心实现要点（供实施子阶段设计承接，完整口径以 `requirements.md` 为准）：
  - 「阶段规则」第 3 条：问题范围由「审出的问题全部修到没有问题……不交用户挑」改为「问题清单交用户按编号选要修的（可只修一部分或全不修），只修选中的」；
  - 「复审」：复审报出的新引入问题同样交用户确认再修；
  - 「结束条件」：完成判据改为「用户选中的都修完，且复审判定没有待定的新引入问题」；用户没选的问题不要求修、不卡完成；全不选时阶段即完成；
  - 版本号同步 `1.46.29` → `1.46.30`，两处一致。

**完成判据**

本阶段高层侧前置已满足（高层不适用已按现行不适用规则完成）；下属全部实施子阶段完成且合起来覆盖本阶段全部需求改动范围（`skill-judge-dispatch.md` 的改动与两个版本号文件，验收见 `requirements.md`「怎么算做完」）。

**补充技能清单**

- mattpocock-skills:writing-for-agents：改写 skill-judge 阶段规则文本时，按给模型写文档的写法把关
- superpowers:writing-skills：编辑既有技能时的写法与部署前自检指引

#### 实施子阶段 4-1：skill-judge 反馈后交用户确认与版本号（已完成）

> 2026-12-31 短设计文档（small change 档位）经 `criteria-checker` 判据核对通过并获用户批准，实施计划经用户确认，按 Native 执行；交付 `skill-judge-dispatch.md` 四处改动与两处版本号 `1.46.30`；最终评审判定无 Critical / Important、无 Minor（6 条 Declined to judge 已逐条 ruling 记台账）；提交 8fae8a2。

**类型**：开发

**目的**

覆盖 `requirements.md`「改动项与改动边界」中 `plugin/skills/coding-workflow/references/skill-judge-dispatch.md` 的改动与两个版本号文件：skill-judge 子代理返回问题清单后交用户按编号选要修哪些（可只修其中一部分，或全部不修），当前会话只修用户选中的；阶段完成判据改为「用户选中的问题都修完，且复审判定没有待定的新引入问题」；复审报出的新引入问题同样交用户确认再修；两处版本号抬至 `1.46.30`。高层设计不适用，对应需求改动范围即本实施子阶段全部范围。

**改哪些文件**

- `plugin/skills/coding-workflow/references/skill-judge-dispatch.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `stages/stage-design-4-1.md`、`stages/stage-plan-4-1.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段范围即「目的」所列条目；高层设计不适用，不新建、不修改高层子文档，实施产物引用阶段 2 已冻结高层不适用结论（`high-level-design.md`）。按 `requirements.md`「改动项与改动边界」改 `coding-workflow/references/skill-judge-dispatch.md` 的「## 阶段规则」第 3 条（问题范围：不交用户挑 → 交用户挑）、「## 复审」与「## 结束条件」：反馈后交用户确认、只修选中的、复审判定新引入问题同样交用户确认、完成判据改为「用户选中的都修完，且复审判定没有待定的新引入问题」；不改其它内容；两处版本号 `1.46.29` → `1.46.30`。按 `superpowers:brainstorming` 原文规模分档走对应档位流程，并做开发自带验证（改后规则文本对照 `requirements.md`「怎么算做完」核对、其它文件无 diff、两处版本号一致、`bash checks/verify.sh` 通过）。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`skill-judge-dispatch.md` 与版本号改动满足 `requirements.md`「怎么算做完」中属于开发交付的验收条件；两处版本号均为 `1.46.30`；`bash checks/verify.sh` 相关检查通过。

### 阶段 5：skill-judge（已完成）

> 2026-12-31 skill-judge 阶段完成：子代理（general-purpose）审 `coding-workflow` 技能包，返回 5 条问题（1 条中、4 条低）；问题清单交用户按编号挑选，用户选编号 1（总流程图 skill-judge 行补上「问题清单交用户挑选 → 当前会话只修选中的问题」，结束条件改为「用户选中的都修完且复审无待定的新引入问题（新问题已经用户定过）即完成」）；第一次复审报出新引入问题 1 条（结束条件写得比 `skill-judge-dispatch.md` 严），交用户确认后修；第二次复审判定无新引入问题；用户未选的编号 2–5 不要求修、不卡完成；改动（`SKILL.md:56`）提交 83871fb。

**类型**：skill-judge

**目的**

派一个通用子代理触发 `shared-skills:skill-judge`，审本次全部目标（技能包 `coding-workflow`），按本次改后的 `references/skill-judge-dispatch.md` 规则处理：问题清单交用户按编号选要修的，只修选中的，同一子代理复审，直到按新完成判据阶段完成。

**改哪些文件**

按用户选中修复的问题修改 `coding-workflow` 技能包内的文件（`SKILL.md`、`references/` 等）。

**关键实现点**

- 照 `coding-workflow` 第 5 节 skill-judge 与 `references/skill-judge-dispatch.md` 执行：把子代理的问题清单交用户按编号选要修的（可只修一部分或全不修），只修选中的；复审报出修复带出来的新问题同样交用户确认再修；用户选中的都修完且复审判定没有待定的新引入问题，阶段完成；用户没选的问题不要求修。
- 问题范围含本次改动新引入的问题与目标原有的旧问题，都交用户挑。
- 本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段；不调用 `mattpocock-skills:domain-modeling`、`superpowers:brainstorming`、`superpowers:writing-plans`、`shared-skills:detailed-design` 与 `criteria-checker`。

**完成判据**

用户选中的问题都修完，且同一子代理复审判定没有待定的新引入问题（用户没选的问题不要求修）。

**补充技能清单**

## 依赖关系

- `plan.md` 写完后先停下来交用户确认（用户可调整某个阶段），确认后才开始阶段 1。
- 阶段 1（架构设计）与阶段 2（高层设计）为全局设计判断阶段：均判不适用，各自写结论文档直接 `frozen`（不等用户确认、不单独确认适用性判断）后，开发阶段（阶段 3、阶段 4）才开始实施子阶段流程。
- 阶段 3 与阶段 4 是两个改动结果，互不依赖，按编号先后执行。
- 阶段 5（skill-judge）依赖阶段 3、阶段 4 的全部实施子阶段完成。
- 测评不进行：不设测评阶段，阶段 5 完成后直接进入交付（按用户指示决定是否推送）。

## 范围外

- 其它技能与文件：不改 `coding-workflow` 以外的技能、`coding-workflow` 的其它流程规则、`coding-workflow/references/` 下其它文件、`evals/`、`GLOSSARY.md`、`checks/`。
- `superpowers` 第三方技能原文：不改 `superpowers:executing-plans`、`superpowers:subagent-driven-development` 原文。
- 测评：不进行：不设测评阶段，不做测试设计、落成与跑测。
- 推送到远端（`git push`）与创建 PR：本流程各阶段只做本地提交，何时推送由用户决定。
- 其它工作的未提交改动：工作区中不属于本需求的未提交改动（如 `.scratch/test-design-redesign/`）不纳入各阶段提交。
