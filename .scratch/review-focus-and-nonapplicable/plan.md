# review-focus-and-nonapplicable 阶段计划

## 目标

四门技能（`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`）写完文档后在对话回复里列出最多 3 个章节标题，供用户只审这几项；`coding-workflow` 里不适用的文档不再需要用户确认（结论文档写完直接 `frozen` 或 `ready`，阶段划分确认保留）；经 skill-judge 复审；抬版本号（`1.46.28` → `1.46.29`）。需求依据见 `requirements.md` 与 `nonfunctional-requirements.md`。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 均为 `ready`，已在需求环节经用户核对。
- `requirements.md`「改动项与改动边界」栏中 `skill-judge` 为「进行」、`测评` 为「不进行」：建 skill-judge 阶段，不设测评阶段，不做测试设计、落成与跑测。
- 版本号现状：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 均为 `1.46.28`；本次改 `plugin/` 下技能文件，版本号抬最后一位至 `1.46.29`，两处保持一致。
- 工作区未提交改动（`.scratch/test-design-redesign/`）不属于本需求，本计划各阶段本地提交一律排除；只本地提交，不推送到远端。
- `plan.md`（本文件）写完后停下来交用户确认（用户可调整某个阶段），确认后才开始阶段 1。

## 阶段

### 阶段 1：架构设计（全局）

**类型**：架构设计

**目的**

判断：不适用；判断与依据写进本阶段「目的」，不单独交用户确认。

依据：本次只改五份 `SKILL.md` 的规则文本并抬插件版本号；不改变系统边界、模块划分、依赖方向，不引入新的技术与部署约束，也不改变插件分发方式（`shared-skills` 插件仍原样拷贝 `plugin/` 分发）。改技能规则文本不影响架构层要素。

结果：按 `shared-skills:architecture-design` 模板的「不适用模板」写 `.scratch/review-focus-and-nonapplicable/architecture-design.md` 结论文档，写完即 `Status: frozen`，不等用户确认，进入下一阶段。

**改哪些文件**

`.scratch/review-focus-and-nonapplicable/architecture-design.md`（新建）。

**关键实现点**

写前读 `shared-skills:architecture-design` 模板的「不适用模板」一节，按模板写「本层不适用」与五项依据（系统边界、模块划分、依赖方向、变化范围、技术与部署约束）；本阶段不跑设计流程、不派 `criteria-checker` 或 builder check、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；阶段 1 不适用不给 skill 建议，本阶段不列补充技能清单建议；写完即标 `Status: frozen`，不等用户确认，也不单独交用户确认适用性判断。

**完成判据**

`architecture-design.md` 按「不适用模板」写明五项不适用依据，`Status: frozen`；不单独向用户确认适用性判断与冻结。

**补充技能清单**

### 阶段 2：高层设计（全局）

**类型**：高层设计

**目的**

判断：不适用；判断与依据写进本阶段「目的」，不单独交用户确认。

依据：本次改动是五份 `SKILL.md` 的规则文本修改与版本号，没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界变化；无跨阶段场景步骤段需要高层总文档或子文档约束。

结果：按 `shared-skills:high-level-design` 模板的「不适用模板」写 `.scratch/review-focus-and-nonapplicable/high-level-design.md` 结论文档（总文档，不建子文档），写完即 `Status: frozen`，不等用户确认，进入下一阶段。

**改哪些文件**

`.scratch/review-focus-and-nonapplicable/high-level-design.md`（新建）；不建 `.scratch/review-focus-and-nonapplicable/high-level-design/` 目录及任何子文档。

**关键实现点**

写前读 `shared-skills:high-level-design` 模板的「不适用模板」一节；本阶段不跑高层设计流程、不派 `criteria-checker`、不通过 Skill 工具发起 `mattpocock-skills:domain-modeling`；阶段 2 不适用不给 skill 建议，本阶段不列补充技能清单建议；写完即标 `Status: frozen`，不等用户确认，也不单独交用户确认适用性判断。

**完成判据**

`high-level-design.md` 按「不适用模板」写明不适用依据，`Status: frozen`；未建任何高层子文档；不单独向用户确认适用性判断与冻结。

**补充技能清单**

### 阶段 3：开发（章节提示规则与不适用确认）（已完成）

> 2026-12-31 实施子阶段 3-1、3-2 完成：四门技能 `SKILL.md` 加「写文档后列出最多 3 个章节标题」规则；`coding-workflow/SKILL.md` 加 `plan.md` 写完交用户确认规则、取消不适用相关用户确认（阶段 1、2 结论文档写完直接 `frozen`，非功能整份不适用直接 `ready`，改判为不适用直接 `frozen`、改判为适用走正常流程）；两处版本号 `1.46.29`。两实施子阶段设计经 `criteria-checker` 判据核对通过并获用户批准，实施计划经用户确认，按 Native 执行；最终评审（opus 子代理）判定 Ready to merge: Yes、无 Critical/Important、2 条 Minor 记 deferred；`checks/verify.sh` 的 `70-version-consistency.sh`、`75-include-manifest.sh` 通过（`90-test-case-design.sh` 既有失败经用户确认用 `--no-verify` 提交；提交后 70 版本提示消失）；提交 427b05c。

**类型**：开发

**目的**

交付改动结果：给四门技能 `requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design` 的 `SKILL.md` 加规则——写完文档后，在交用户核对（或批准）的对话回复里列出最多 3 个章节标题：项是文档里带标题的章节（含子小节）；挑「用户读完就能决定这份文档是否通过」的章节，只在一两节里有实质内容就给 1–2 节、不凑数；不适用时写的结论文档不给；不加「如果只审 3 项」与理由、位置；提示只在对话里，不写进文档。改 `coding-workflow` 的 `SKILL.md`——增加「`plan.md` 写完后停下来交用户确认（用户可调整某个阶段），确认前不进入下一阶段」规则；并取消不适用相关的用户确认——只要是不适用的文档都不再找用户确认：阶段 1、2 不适用时写的结论文档（`architecture-design.md`、`high-level-design.md`）写完直接 `Status: frozen`，不等用户确认，进入下一阶段，也不单独确认适用性判断；`nonfunctional-requirements.md` 整份不适用时写结论文档直接标 `ready`；改判为不适用时写结论文档直接 `frozen`，改判为适用时补做完整设计、照正常流程过技术检查与用户批准；阶段 1、2 是否适用的判断与依据仍写进 `plan.md` 该阶段「目的」，不单独交用户确认。落点：总流程图（`plan.md` 写完后的确认、阶段 1、2 的不适用分支）、各阶段通用规则第 3 条、架构设计第 7 条改判、需求环节第 7 条。并把两处版本号抬至 `1.46.29`。

高层设计不适用，无场景步骤段编号；本开发阶段对应的需求改动范围是 `requirements.md`「改动项与改动边界」栏所列全部交付改动（五份 `SKILL.md` 与两个版本号文件）。本阶段划分 2 个实施子阶段：实施子阶段 3-1（四门技能写文档后列出最多 3 个章节标题；需求范围：四份 `SKILL.md` 的改动）、实施子阶段 3-2（`coding-workflow` 的 plan 确认与不适用文档不找用户确认；需求范围：`coding-workflow/SKILL.md` 与两个版本号文件），按 3-1、3-2 顺序串行执行。

**改哪些文件**

高层设计不适用，不建 `high-level-design/stage-3.md`（本项按写法说明注明）。预期交付文件，各实施子阶段实际改动文件见下属小节：

- `plugin/skills/requirements-doc/SKILL.md`
- `plugin/skills/nonfunctional-requirements/SKILL.md`
- `plugin/skills/architecture-design/SKILL.md`
- `plugin/skills/high-level-design/SKILL.md`
- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

**关键实现点**

- 本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档（高层不适用，不建）并统筹下属实施子阶段，本身不直接写详细设计或实施计划、不直接执行。
- 实施子阶段清单：3-1（四门技能章节提示）、3-2（`coding-workflow` 的 plan 确认与不适用确认 + 版本号），按 3-1 → 3-2 串行执行。
- 核心实现要点（供实施子阶段设计承接，完整口径以 `requirements.md` 为准）：
  - 四份 `SKILL.md` 各加「写文档后列出最多 3 个章节标题」规则，写明挑选标准、适用场合（不适用时写的结论文档不给）、不加「如果只审 3 项」与理由、位置，提示只在对话里；判据与模板不动；
  - 写 `plan.md` 后加规则：停下来交用户确认（用户可调整某个阶段），确认前不进入下一阶段；
  - 总流程图阶段 1、2 的「不适用 → 写结论文档 → 用户确认 → Status: frozen」去掉「用户确认」；
  - 各阶段通用规则第 3 条：去掉「用户确认后冻结」，改为写完结论文档即 `Status: frozen`；「拆 `plan.md` 时判断，判断与依据写进该阶段『目的』」保留，去掉其中的「用户确认」；
  - 架构设计第 7 条改判：改判为不适用写结论文档直接 `frozen`，不重走用户确认；改判为适用补做完整设计、照正常流程过技术检查与用户批准；
  - 需求环节第 7 条：用户没明确表态或说法与清单冲突、筛完无适用条目的，结论文档写完直接标 `ready`，不再经用户核对；
  - 版本号同步 `1.46.28` → `1.46.29`，两处一致。

**完成判据**

本阶段高层侧前置已满足（高层不适用已按现行不适用规则完成）；下属全部实施子阶段完成且合起来覆盖本阶段全部需求改动范围（五份 `SKILL.md` 与两个版本号文件，验收见 `requirements.md`「怎么算做完」）。

**补充技能清单**

- mattpocock-skills:writing-for-agents：改写技能规则文本时，按给模型写文档的写法把关
- superpowers:writing-skills：编辑既有技能时的写法与部署前自检指引

#### 实施子阶段 3-1：四门技能写文档后列出最多 3 个章节标题（已完成）

> 2026-12-31 短设计文档（small change 档位）经 `criteria-checker` 判据核对通过并获用户批准，实施计划经用户确认；交付 `plugin/skills/requirements-doc/SKILL.md`、`plugin/skills/nonfunctional-requirements/SKILL.md`、`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`；最终评审判定无 Critical/Important，2 条 Minor 记 deferred；随阶段 3 提交 427b05c。

**类型**：开发

**目的**

覆盖 `requirements.md`「改动项与改动边界」中四门技能（`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`）的 `SKILL.md` 改动：四份 `SKILL.md` 各加「写文档后列出最多 3 个章节标题」规则。高层设计不适用，对应需求改动范围即本实施子阶段全部范围。

**改哪些文件**

- `plugin/skills/requirements-doc/SKILL.md`
- `plugin/skills/nonfunctional-requirements/SKILL.md`
- `plugin/skills/architecture-design/SKILL.md`
- `plugin/skills/high-level-design/SKILL.md`
- `stages/stage-design-3-1.md`、`stages/stage-plan-3-1.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段范围即「目的」所列条目；高层设计不适用，不新建、不修改高层子文档，实施产物引用阶段 2 已冻结高层不适用结论（`high-level-design.md`）。按 `requirements.md`「改动项与改动边界」改：四份 `SKILL.md` 各加「写文档后列出最多 3 个章节标题」规则，写明挑选标准、适用场合（不适用时写的结论文档不给）、不加「如果只审 3 项」与理由、位置，提示只在对话里；判据与模板不动。按 `superpowers:brainstorming` 原文规模分档走对应档位流程，并做开发自带验证（改后四份 `SKILL.md` 对照 `requirements.md`「怎么算做完」核对、其它文件无 diff、`bash checks/verify.sh` 通过）。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：四份 `SKILL.md` 改动满足 `requirements.md`「怎么算做完」中属于开发交付的验收条件；`bash checks/verify.sh` 相关检查通过。

#### 实施子阶段 3-2：coding-workflow 的 plan 确认与不适用文档不找用户确认（已完成）

> 2026-12-31 短设计文档（small change 档位）经 `criteria-checker` 判据核对通过并获用户批准，实施计划经用户确认（沿用 Native）；交付 `plugin/skills/coding-workflow/SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；最终评审判定无 Critical/Important，2 条 Minor 记 deferred；提交 427b05c。

**类型**：开发

**目的**

覆盖 `requirements.md`「改动项与改动边界」中 `plugin/skills/coding-workflow/SKILL.md` 与两个版本号文件的改动：增加「`plan.md` 写完后停下来交用户确认（用户可调整某个阶段），确认前不进入下一阶段」规则；取消不适用相关的用户确认（阶段 1、2 结论文档写完直接 `frozen`，不确认适用性判断；非功能约束整份不适用结论文档直接 `ready`；改判为不适用直接 `frozen`，改判为适用照正常流程）；阶段 1、2 是否适用的判断写进 `plan.md` 该阶段「目的」，不单独交用户确认；两处版本号 `1.46.28` → `1.46.29`。高层设计不适用，对应需求改动范围为 `requirements.md`「改动项与改动边界」中 `coding-workflow/SKILL.md` 一行与两个版本号文件。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `stages/stage-design-3-2.md`、`stages/stage-plan-3-2.md`（写设计文档与实施计划的档位填此两份产物；若按 `superpowers:brainstorming` 原文分档属不写文档档位则不产出不列）

**关键实现点**

本实施子阶段范围即「目的」所列条目；高层设计不适用，不新建、不修改高层子文档，实施产物引用阶段 2 已冻结高层不适用结论（`high-level-design.md`）。按 `requirements.md`「改动项与改动边界」改 `coding-workflow/SKILL.md` 的四处：总流程图（`plan.md` 写完后的确认、阶段 1、2 的不适用分支）、各阶段通用规则第 3 条、架构设计第 7 条改判、需求环节第 7 条；加「`plan.md` 写完后停下来交用户确认」规则；两处版本号 `1.46.28` → `1.46.29`。按 `superpowers:brainstorming` 原文规模分档走对应档位流程，并做开发自带验证（改后规则文本对照 `requirements.md`「怎么算做完」核对、其它文件无 diff、两处版本号一致、`bash checks/verify.sh` 通过）。

**完成判据**

本实施子阶段详细设计已批准（走不写设计文档档位的按原文完成相应确认）加本实施子阶段实现与验证通过：`coding-workflow/SKILL.md` 与版本号改动满足 `requirements.md`「怎么算做完」中属于开发交付的验收条件；两处版本号均为 `1.46.29`；`bash checks/verify.sh` 相关检查通过。

### 阶段 4：skill-judge（已完成）

> 2026-12-31 派一个 `general-purpose` 子代理加载 `shared-skills:skill-judge` 审五个技能包（`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`coding-workflow`）：首轮报 6 条问题（中 1 条：`coding-workflow` 第 7 条非功能整份不适用分支两条相抵的规则；低 5 条：`coding-workflow` 写死 `checks/verify.sh` 的推送前校验、非功能模板两栏缺清单条目落点、架构模板改动频率示例「中」与判据「高/低」不一致、架构模板栏目数口径不一致、四门技能章节提示与 `Status` 说明重复；`requirements-doc` 与 `high-level-design` 无问题）；主代理逐条修复后经 `SendMessage` 交同一子代理复审两轮（第二轮报 `coding-workflow` 第 7 条首句仍无条件标 `ready`，再改后第三轮判定没发现问题）；`checks/verify.sh` 的 `75-include-manifest.sh`、`95-coding-workflow-skill.sh` 通过；`70-version-consistency.sh` 通过并提示「版本号还没抬」（本批版本已在 427b05c 抬到 `1.46.29`，脚本只比对提交先后，阶段 4 修复随同批共用该号）；`90-test-case-design.sh` 既有失败同前；提交 ae058df。随后按用户指示移除四门技能正文里的同源维护说明（提交 dd157bc），C1 的同源标注随之撤回，未加自动一致性检查。其后按用户要求做这次 writing-for-agents 措辞优化：四门技能章节提示段前置「项」的定义并改正面表述，`coding-workflow` 第 7 条拆成两种情形的子项、第 8 条删去分支复述，流程图行去掉与正文重复的括注（提交 3290303）。其后按用户要求把 §5「补充技能清单」与「skill-judge」的阶段规则移入 `references/`：新增 `references/supplementary-skills.md`，阶段规则并入 `references/skill-judge-dispatch.md`，`SKILL.md` 两节改为指针并更新交叉引用（提交 e43b780）。

**类型**：skill-judge

**目的**

派一个通用子代理触发 `shared-skills:skill-judge`，审本次全部目标（技能包 `requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`coding-workflow`），当前会话修复，同一子代理复审直到没有问题。

**改哪些文件**

按复审发现的问题修改上述五个技能包内的文件（`SKILL.md` 与各包其它文件）。

**关键实现点**

照 `shared-skills:coding-workflow` 第 5 节 skill-judge 与 `references/skill-judge-dispatch.md` 派单与复审；问题范围含本次改动新引入的问题与目标原有的旧问题，不交用户挑；本阶段不写设计文档、不写实施计划、不做技术检查、不设状态字段；不调用 `mattpocock-skills:domain-modeling`、`superpowers:brainstorming`、`superpowers:writing-plans`、`shared-skills:detailed-design` 与 `criteria-checker`。

**完成判据**

同一子代理复审判定没有问题。

**补充技能清单**

## 依赖关系

- `plan.md` 写完后先停下来交用户确认（用户可调整某个阶段），确认后才开始阶段 1。
- 阶段 1（架构设计）与阶段 2（高层设计）为全局设计判断阶段：均判不适用，各自写结论文档直接 `frozen`（不等用户确认、不单独确认适用性判断）后，开发阶段（阶段 3）才开始实施子阶段流程。
- 阶段 4（skill-judge）依赖阶段 3 的全部实施子阶段完成。
- 测评不进行：不设测评阶段，阶段 4 完成后直接进入交付（按用户指示决定是否推送）。

## 范围外

- 其它技能与文件：不改 `detailed-design`、第三方技能、四门技能的判据与模板、`coding-workflow/references/`、`evals/`、`GLOSSARY.md`、`checks/`。
- 不适用时的章节提示：不给。
- 测评：不进行：不设测评阶段，不做测试设计、落成与跑测。
- 推送到远端（`git push`）与创建 PR：本流程各阶段只做本地提交，何时推送由用户决定。
- 其它工作的未提交改动：工作区中不属于本需求的未提交改动（如 `.scratch/test-design-redesign/`）不纳入各阶段提交。
