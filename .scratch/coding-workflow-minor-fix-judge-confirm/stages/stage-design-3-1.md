# 实施子阶段 3-1 设计：Minor 默认修复与停问规则

> 所在目录：`.scratch/coding-workflow-minor-fix-judge-confirm/stages/`（下文 `../` 指 `.scratch/coding-workflow-minor-fix-judge-confirm/`）。
> 依赖的全局设计：`../architecture-design.md`（本层不适用，`Status: frozen`）、`../high-level-design.md`（本层不适用，`Status: frozen`，故无高层子文档）。
> 需求：`../requirements.md`（`Status: ready`，引用 `## 范围内` 的「默认修复全部 Minor」「停下问用户的条件」「用户可只处理其中一部分」「其余 Minor 直接修」「修复方式照原文」「落点」各条，`## 改动项与改动边界` 的 `plugin/skills/coding-workflow/SKILL.md` 行）；非功能：`../nonfunctional-requirements.md`（`Status: ready`，整份不适用）。

## Intent and the why

需求要求：开发阶段执行实施计划时（`superpowers:executing-plans` / `superpowers:subagent-driven-development`），任务评审与最终评审报出的 Minor 默认全部修掉（不再照原文记 `minor (deferred)` 不修）；只有修某个 Minor 要改上游文档时才停下问用户是否处理（用户可只处理其中一部分），其余 Minor 直接修；用户不处理的照原文记 deferred、列入收尾的「Deferred minors」清单、不转成 `Ruling:`；修复方式照 superpowers 原文的修复 pass，不在 `coding-workflow` 重述。本子阶段把这条规则落进 `plugin/skills/coding-workflow/SKILL.md` 的「开发」第 5 条下（决策票 `../issues/01-default-fix-minors.md` 的 `## Answer`、`../requirements.md`）。

## Goals, non-goals, anti-goals

**Goals**

- `plugin/skills/coding-workflow/SKILL.md`：「开发」第 5 条下加一条子项，写明 Minor 默认修复、停下问用户的条件、用户可只处理其中一部分、其余 Minor 直接修（规则文本见下方「逐处改动 A」）。

**设计范围**（判据 1）

- 本份设计涉及的模块：`coding-workflow` 的 `SKILL.md`「开发」第 5 条下新增的一条子项。改动范围对应 `../requirements.md` 的 `## 范围内`「默认修复全部 Minor」「停下问用户的条件」「用户可只处理其中一部分」「其余 Minor 直接修」「修复方式照原文」「落点」各条与 `## 改动项与改动边界` 的 `plugin/skills/coding-workflow/SKILL.md` 行。
- 高层设计不适用且已冻结在总文档 `../high-level-design.md`（`## 适用性` 写明本层不适用，`Status: frozen`），无场景步骤编号。按 `../requirements.md` 的 `## 输入与取值范围`，本需求没有输入（没有运行时输入）；输入是 `coding-workflow/SKILL.md` 现有「开发」第 5 条，输出是加上子项后的第 5 条规则文本，与 `../requirements.md` 上述条目描述一致。

**Non-goals**

- 不改 `coding-workflow/SKILL.md` 其它条目与其它章节（总流程图、各阶段通用规则、skill-judge、测评等）。
- 不改 `coding-workflow/references/`、其它技能、`evals/`、`GLOSSARY.md`、`checks/`。
- 不把修复 pass、TDD、不派二次复审等 superpowers 原文细节重述进 `coding-workflow`。
- 不改 `superpowers` 第三方技能原文。
- 不抬版本号（阶段 4 做）。

**Anti-goals**

- 只写「Minor 要修」，漏掉「要改上游文档时停下问用户」或「用户可只处理其中一部分」。
- 把「停下问用户」写成适用于所有 Minor（连改当前实施子阶段设计文档、实施计划、代码或测试的也要问）。
- 把用户不处理的 Minor 转成 `Ruling:`，或不再记 deferred、不列「Deferred minors」清单。
- 把 ② 档（保持 `frozen` 的同步修订）排除在「停下问用户」之外。
- 把规则加到「各阶段通用规则」第 1 条（技术检查）或其它不适用的条目。

## Constraints

- **上层约束的承接**（判据 2）：`../architecture-design.md` 与 `../high-level-design.md` 均为 `Status: frozen` 的「本层不适用」结论文档（`## 适用性`），无模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、事务边界与部署形态约束需要承接，也不改这两份文档。
- **非功能约束的详细层应对**（判据 13）：`../nonfunctional-requirements.md` 为 `Status: ready` 的整份不适用结论文档，七类约束均无适用条目，本层无适用约束要落地。
- 判据 14（只写意图，模式写代价）：本设计不引入设计模式名或设计手法名。
- 判据 15（层级分界）：不补需求、不改全局设计结论、不写代码函数体与测试代码。
- 语言判据：本阶段补充技能清单（`mattpocock-skills:writing-for-agents`、`superpowers:writing-skills`）不含编码规范类技能，不指定外部语言判据来源；本设计只改 Markdown 规则文本，不涉及编程语言代码写法，不引用语言判据。
- 行号：下文标注的行号均指改动前文件行号，已按现文核对（`coding-workflow/SKILL.md` 第 196 行）；替换以给出的原文片段核对。

## Approaches

两种放法，已在对话中由用户选定做法一。

- **做法一（已选）：作为「开发」第 5 条的子项**——第 5 条讲实施计划确认后执行，规则挂在「执行」处；不用动编号与引用。
- **做法二（不取）：新增独立条目（第 6 条）**，原第 6–10 条顺延为 7–11，并改 `SKILL.md` 里 2 处「「开发」第 6 条」的引用（测评边界）。不取理由：编号与引用都要跟着改，规则与执行处相隔较远。

## The parts of the how they decided, as they decided them

**接口**

不适用。本份设计改的是 Markdown 规则文本，不新增或改动代码公开函数与跨模块调用接口；判据 3–7 无适用对象。

**数据结构与状态**

不适用。本份设计不新增或改动代码数据结构与运行时状态机（判据 8、9 无适用对象）。

**处理逻辑与错误**

改后规则（给开发阶段执行实施计划的主持方用）：

1. 执行实施计划时（`superpowers:executing-plans` / `superpowers:subagent-driven-development`），任务评审与最终评审报出的 Minor 默认全部修掉（不再照原文记 `minor (deferred)` 不修），修复方式照 superpowers 原文的修复 pass。
2. 只有修某个 Minor 要改上游文档时才停下问用户是否处理：
   - 要改 `requirements.md` 或 `nonfunctional-requirements.md`（按现行规则退回 `needs-info`，重新交用户确认）；
   - 要改已冻结的 `architecture-design.md`、`high-level-design.md` 或 `high-level-design/stage-N.md`（① 档退回 `draft` 重新批准，或 ② 档保持 `frozen` 的同步修订、重新交用户批准）。
3. 用户可只处理其中一部分：选中的处理，没选的照原文记 `minor (deferred)`、列入收尾的「Deferred minors」清单、不转成 `Ruling:`。
4. 修当前实施子阶段设计文档 `stages/stage-design-<子编号>.md`、实施计划、代码或测试的 Minor 直接修，不问用户。

判据 10：按编号步骤 1 到 4 依次读，分支在步骤 2 给出条件。判据 11：规则文本无运行时错误代码，不涉及错误处理。

**抽象**

不适用。本份设计不声明代码接口、回调、类型参数或配置项等抽象（判据 12 无适用对象）。

### 逐处改动 A：`plugin/skills/coding-workflow/SKILL.md`「开发」第 5 条下加子项（第 196 行）

替换范围（第 196 行原文）：

```text
5. 实施子阶段写了设计文档的档位，该实施子阶段设计文档经用户批准后，用 `superpowers:writing-plans` 写本实施子阶段实施计划，计划确认后执行；实施子阶段设计文档不设状态字段，以用户批准为准；实施计划路径为 `stages/stage-plan-<子编号>.md`（如 `stages/stage-plan-4-1.md`），不套状态字段。
```

替换后：

```text
5. 实施子阶段写了设计文档的档位，该实施子阶段设计文档经用户批准后，用 `superpowers:writing-plans` 写本实施子阶段实施计划，计划确认后执行；实施子阶段设计文档不设状态字段，以用户批准为准；实施计划路径为 `stages/stage-plan-<子编号>.md`（如 `stages/stage-plan-4-1.md`），不套状态字段。
   - 执行实施计划时（`superpowers:executing-plans` / `superpowers:subagent-driven-development`），任务评审与最终评审报出的 Minor 默认全部修掉（不再照原文记 `minor (deferred)` 不修），修复方式照 superpowers 原文的修复 pass。只有修某个 Minor 要改上游文档时才停下问用户是否处理：要改 `requirements.md` 或 `nonfunctional-requirements.md`（按现行规则退回 `needs-info`，重新交用户确认），或要改已冻结的 `architecture-design.md`、`high-level-design.md`、`high-level-design/stage-N.md`（① 档退回 `draft`，或 ② 档保持 `frozen` 的同步修订）；用户可只处理其中一部分：选中的处理，没选的照原文记 `minor (deferred)`、列入收尾的「Deferred minors」清单、不转成 `Ruling:`。修当前实施子阶段设计文档 `stages/stage-design-<子编号>.md`、实施计划、代码或测试的 Minor 直接修，不问用户。
```

## What's left to the builder

- 按 A 逐处替换/插入；替换后在 `coding-workflow/SKILL.md` 确认：第 5 条下新增子项含「默认全部修掉」「要改上游文档时停下问用户」「用户可只处理其中一部分」「没选的照原文记 `minor (deferred)`」「列入收尾的『Deferred minors』清单」「修当前实施子阶段设计文档、实施计划、代码或测试的 Minor 直接修」「修复方式照 superpowers 原文的修复 pass」；其它条目与其它章节不变。
- 开发自带验证：改后规则文本对照 `requirements.md`「怎么算做完」核对、其它文件无 diff、`bash checks/verify.sh` 通过。
