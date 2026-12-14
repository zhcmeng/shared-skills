# 阶段 9.1 详细设计：coding-workflow 改成仅用户调用的技能并带上 effort 模板

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（`frozen`）、[high-level-design.md](../high-level-design.md)（`frozen`，本层不适用）。
> 需求：[requirements.md](../requirements.md)（`ready`）。决策：[票 16](../issues/16-coding-workflow-as-user-invoked-skill.md)、[票 15](../issues/15-stage-type-numbering.md)、[票 08](../issues/08-plan-md-format.md)。

## 1. 设计范围

本设计覆盖阶段 9.1 的一个功能切片：把 coding-workflow 的两条常驻规则与一条命令改成一门仅用户调用的技能，并让跟着它走的登记清单与校验脚本同步。

| 模块 | 这段处理负责的事 |
|:---|:---|
| `plugin/skills/coding-workflow/`（新增） | 技能正文 `SKILL.md` 与 `plan.md` 骨架 `references/plan.md` |
| `checks/verify.d/95-coding-workflow-skill.sh`（新增） | 校验技能正文与模板没有漂移 |
| `checks/verify.d/25-rules-sync.sh`、`75-include-manifest.sh`（改） | 去掉两条规则与命令这一路的登记 |
| `checks/verify.d/26-commands-sync.sh`（删） | 命令这一路不再存在 |
| `.claude/skills/package-offline-kit/include.json`（改） | 离线包白名单跟着改 |
| `README.md`（改） | 精简为版本号、技能名清单、规则名清单与安装命令 |
| 两份插件描述（改） | 规则清单与条数、版本号 |

高层设计本层不适用，没有场景与步骤可引用；本设计的输入对应需求的「输入边界」（两份规则原文、四张票、原规则第 5 节的产物目录树），输出对应需求的「正常结果」（`/coding-workflow` 仍可用、技能正文含原规则全部内容加三处新增、模板与正文一致、校验通过、版本号两处一致）。没有用到高层那一步没有提供的数据，也没有产出高层没有产出的数据。

## 2. 上层约束的承接

架构设计里与本模块有关的约束，逐条写本设计的做法。

| 架构设计里的约束 | 本设计的做法 |
|:---|:---|
| 流程正文放 skills，`disable-model-invocation: true` | `SKILL.md` 的 frontmatter 写这个字段，值固定 `true` |
| effort 模板放 `plugin/skills/coding-workflow/references/` | 骨架只有 `references/plan.md` 一份，见第 5 节 |
| 双副本规则只剩 `mattpocock-skills.md` 与 `superpowers.md` | `25-rules-sync.sh` 的双副本列表改成这两份，注释里的「四个」改「两个」 |
| 删除 `plugin/commands/`、`.claude/commands/` 与 `26-commands-sync.sh`；离线包白名单里的 `plugin/commands` 条目同时删掉 | 见第 8 节删除清单与第 7 节白名单改动 |
| `75-include-manifest.sh` 的 `watch` 声明去掉 `plugin/commands/`，脚本里的 commands 分支与注释一并删掉 | 见第 7 节 |
| README 只留当前版本号、技能名清单、规则名清单与安装命令 | 重写为这四块加标题，许可证一节也删；见第 7.4 节 |
| `CLAUDE.md` 删掉引导句与「改完自己跑检查」整条 | 已按用户 2026-12-14 的指示改完 |
| 旧副本由阶段 14 清理；新版本正常使用时不检查旧副本在不在 | 本设计不写任何旧副本清理或检查；`session-start` 不改 |
| 阶段 9.1 不改 `session-start` 的已删规则名单 | `session-start` 整个文件不动 |
| 两份插件描述的文字不是全量技能清单，不随新增技能改 | 两份描述只改规则清单与条数、版本号，不加技能用途；见第 7.5 节 |
| `plugin/` 下的东西都会发给使用者 | 模板只放骨架，不放测试用例、设计稿或临时文件 |
| `disable-model-invocation: true` 的技能只有用户输入名字能触发，模型与其它技能都够不到 | 技能正文不写「模型应主动调用本技能」这类说法 |

本设计不改架构设计里的任何一条。

## 3. 交付物清单

| 动作 | 路径 |
|:---|:---|
| 新增 | `plugin/skills/coding-workflow/SKILL.md` |
| 新增 | `plugin/skills/coding-workflow/references/plan.md`（第 5 节） |
| 新增 | `checks/verify.d/95-coding-workflow-skill.sh` |
| 改 | `checks/verify.d/25-rules-sync.sh` |
| 改 | `checks/verify.d/75-include-manifest.sh` |
| 改 | `.claude/skills/package-offline-kit/include.json` |
| 改 | `README.md` |
| 改 | `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json` |
| 删 | `plugin/rules/coding-workflow.md`、`plugin/rules/coding-workflow-trigger.md`、`.claude/rules/coding-workflow.md`、`.claude/rules/coding-workflow-trigger.md`、`plugin/commands/coding-workflow.md`、`.claude/commands/coding-workflow.md` |
| 删 | `plugin/commands/`（含 `.gitkeep`）、`.claude/commands/` 两个目录与 `checks/verify.d/26-commands-sync.sh` |

## 4. `SKILL.md`

### 4.1 frontmatter

```yaml
---
name: coding-workflow
description: "主持一个需求从需求到实施的完整开发流程，规定每一步调哪门技能、产物放在哪。wayfinder 由用户自己输入，本技能不代替用户调用；六门编码指导技能各自的写法与判据不在这门里；缺输入向用户提问，未经用户明确批准不跳过任何环节。触发方式：/coding-workflow。"
disable-model-invocation: true
argument-hint: "[需求描述]"
---
```

| 字段 | 类型 | 取值 | 必填 |
|:---|:---|:---|:---|
| `name` | 字符串 | 固定 `coding-workflow`，与目录名逐字相同 | 是 |
| `description` | 字符串 | 上面的文字，一行 | 是 |
| `disable-model-invocation` | 布尔 | 固定 `true` | 是 |
| `argument-hint` | 字符串 | 固定 `[需求描述]`，与原命令的 frontmatter 相同 | 是 |

不写 `model` 字段：`commit` 那门写 `model: haiku` 是因为它做提交这件事，本技能主持整个流程，不限定模型。

### 4.2 正文结构

正文按下面的顺序：

1. 标题 `# 需求开发流程`。
2. 入口段：把原 trigger 规则与原命令正文合并成一段（4.3）。
3. 原规则的导语与前五节，逐节承接，条文含义不改（第 2 节第 6 条除外，见下面第 5 项）：第 1 节「调用顺序」、第 2 节「需求环节」、第 3 节「设计阶段的技术检查与文档状态」、第 4 节「语言判据依据」、第 5 节「产物」。第 5 节产物表的「产出者」一栏补齐为技能名（`plan.md` 写本技能）。原第 6 节「Issue、triage 与领域文档」整节不承接（用户 2026-12-14 指示）：第一段讲新工程初始化时要做的事，不属于需求流程；第二段与常驻规则 `plugin/rules/mattpocock-skills.md` 重复。
4. 第 1 节第 3 条追加两段：阶段类型与编号、`plan.md` 的栏目与阶段小节字段（4.4）；第 1 节第 4 条追加一句：开发阶段不涉及测评（4.5）。
5. 第 2 节第 6 条「缺口回退」的范围从设计阶段扩到设计或实现阶段；第 5 节产物表的 `plan.md` 行写明骨架的位置与加载时机；第 5 节末尾三条与前文重复的内容删掉（第 11 节第 7、8、9 条）。
6. 流程图里「阶段 3..N：详细设计（每个功能切片一个阶段）」改成「各功能切片的开发阶段（编号见第 3 条）」，图里该分支的 `stages/stage-design-N.md` 改成 `stages/stage-design-<阶段编号>.md`；第 1 节第 4 条与第 3 节「技术检查」里的「阶段 3..N」同样改（第 11 节第 11 条）。

节号、条号与表都照原样，不重排；图里那一处阶段标签按第 6 项改。

### 4.3 入口段与指代改写

原 trigger 规则与原命令正文说的是同一件事的两半：trigger 说「每个需求都从 wayfinder 开始，先请用户输入」；命令说「先确认是否跑过，没跑过就要求用户输入并等待，已经跑过就从需求环节继续」。合成技能后两边都保留，合并成一段，不丢任何一边的话：

> 调用本技能即要求你按以下各节走完整流程。每个需求都从 wayfinder 开始：先确认当前需求是否已经跑过 wayfinder，没有就要求用户输入 `/mattpocock-skills:wayfinder` 并等待，不能代替用户输入或自行调用该技能；已经跑过，就从需求环节继续。之后依次完成 `plan.md`、设计阶段（builder check 与用户批准）、`writing-plans` 与执行；缺输入向用户提问，未经用户明确批准不得跳过任何环节。

原规则正文里指代自己的说法只有一处，改成技能的叫法：

| 位置 | 原文 | 改后 |
|:---|:---|:---|
| 导语第一句 | 本规范规定从需求到实施每一步调哪门技能、产物放在哪。 | 本技能规定从需求到实施每一步调哪门技能、产物放在哪。 |

原规则正文里没有别处自称「规则」或「`coding-workflow.md`」，其余文字逐字承接。

### 4.4 第 1 节第 3 条追加的两段

原第 3 条讲怎么拆阶段、写 `plan.md`。在它末尾追加两段，条号不变。

**阶段类型与编号**（票 15 订正后的结论）：

> `plan.md` 每个阶段小节标出类型，取值五个：架构设计、高层设计、开发、测评、其它；必填，不留空。阶段编号建议按类型编排：阶段 1、2 是全局设计；每个功能切片占一个整数族 N，N.1 是开发、N.2 是该开发的测评；没有测评的切片保留整数编号。位次是建议，不是类型的判据：后续在中间插入新阶段时编号顺延，类型只看类型字段。

**`plan.md` 的栏目与阶段小节字段**（票 08）：

> `plan.md` 有五个栏目：目标、前提、阶段、依赖关系、范围外。阶段栏里每个阶段一个小节，字段是类型加四项：类型放在最前，然后是目的、改哪些文件、关键实现点、完成判据；另可附设计文档与结论来源两项。子阶段用小数编号，文件名同步（`stage-design-3.1.md`）。已完成的阶段在标题标「（已完成）」，并用引用块记录提交与结果。

### 4.5 第 1 节第 4 条追加的一句（票 14）

位置：第 1 节第 4 条，插在「……都不免除这一阶段的技能调用。**」之后、「测评阶段不跑本条的设计技能」之前。

新增原文（整句加粗，与相邻的调用定义句同样处理）：

> **详细设计阶段属于开发阶段，不涉及测评：测试用例设计、评测配置、覆盖率与跑测都由独立的测评阶段补齐。**

补后的第 4 条读作：设计阶段的技能调用（含调用定义）→ 开发阶段的工作边界 → 测评阶段不跑设计技能、按 `test-case-design` 设计。三段各管一件事，不重叠。

落点为什么是第 4 条：第 3 条讲 `plan.md` 怎么分，不是开发阶段做什么；第 3 节管检查与状态，不管阶段分工。措辞落在「阶段做什么」上，不落在「文档里写什么」上：验收口径是需求文档的内容，不在禁令内。

## 5. `references/plan.md` 骨架

本技能只给 `plan.md` 一份骨架：它的五个栏目与阶段小节字段没有别的技能给，票 08 的格式只在本仓库的票里，使用者拿不到。骨架只写栏目名、阶段小节字段与一句指向技能正文的说明，不带示例内容。

骨架内容：五个二级标题——目标、前提、阶段、依赖关系、范围外；阶段栏里放一个阶段小节骨架——`**类型**：<架构设计 | 高层设计 | 开发 | 测评 | 其它>`、`**目的**`、`**改哪些文件**`、`**关键实现点**`、`**完成判据**`；末尾一句：栏目与字段的写法见本技能正文第 1 节第 3 条。

正文第 5 节产物表的 `plan.md` 行写明骨架的位置与加载时机：写 `plan.md` 之前读它。

其余产物不建骨架，格式由对应技能给出，使用者按技能正文调用那门技能时拿到。

| 产物 | 谁给格式 |
|:---|:---|
| `map.md`、`issues/` | `mattpocock-skills:wayfinder` |
| `glossary.md` | `domain-modeling` |
| `requirements.md` | `shared-skills:requirements-doc` 的 `references/requirements-template.md` |
| `nonfunctional-requirements.md` | `shared-skills:nonfunctional-requirements` 的 `references/nonfunctional-requirements-template.md` |
| `architecture-design.md` | `shared-skills:architecture-design` 的 `references/architecture-design-template.md` |
| `high-level-design.md` | `shared-skills:high-level-design` 的 `references/high-level-design-template.md` |
| `stages/stage-design-N.md` | `superpowers:brainstorming` 写，`shared-skills:detailed-design` 给判据 |
| `stages/stage-plan-N.md` | `superpowers:writing-plans` |

## 6. 校验模块 `95-coding-workflow-skill.sh`

### 6.1 头部

```bash
# ── coding-workflow 技能正文与 plan.md 骨架 ─────────────────────────
# 技能正文写了产物文件名、Status 取值与阶段小节字段，plan.md 骨架照它建。两边漂移时
# 使用者照骨架建出的 plan.md 与正文对不上，而这种事不报错：没人会注意到骨架少了一栏。
# 只查这三样在正文里还在、骨架文件在不在、骨架里的栏目与字段齐不齐，
# 不查说明文字与示例内容。
# fail 由 module-env.sh 提供。
# watch: plugin/skills/coding-workflow/
```

模块 `source` 上级目录的 `module-env.sh` 并调用 `init_env`，与其它模块一致。

### 6.2 检查顺序与判定条件

| 序 | 查什么 | 判定条件 | 不满足时 |
|:---|:---|:---|:---|
| 1 | `SKILL.md` 在不在 | `[ -f "${skill_dir}/SKILL.md" ]` | 记一笔失败，**结束**（后面四项都要读它） |
| 2 | frontmatter 的两个字段 | `name: coding-workflow` 与 `disable-model-invocation: true` 各是一行固定字符串，用 `grep -F -x -q` 在文件里逐行匹配 | 每缺一个记一笔失败，继续 |
| 3 | 骨架文件在不在 | `[ -f "${skill_dir}/references/plan.md" ]` | 记一笔失败，继续 |
| 4 | 正文里的产物文件名 | 带边界的匹配：名字前后是字母、数字或连字符时算同一个词，不算命中。逐个匹配 `map.md`、`issues/`、`glossary.md`、`requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md`、`plan.md`、`stage-design-N.md`、`stage-plan-N.md` | 每缺一个记一笔失败，继续 |
| 5 | 正文里的 Status 取值 | 同样带边界，逐个匹配 `needs-info`、`ready`、`draft`、`frozen` | 每缺一个记一笔失败，继续 |
| 6 | 正文里的阶段小节字段 | `grep -F -q` 逐个匹配：`类型`、`目的`、`改哪些文件`、`关键实现点`、`完成判据` | 每缺一个记一笔失败，继续 |
| 7 | 骨架里的栏目与字段 | 骨架存在时，`grep -F -x -q` 整行匹配五个栏目 `## 目标`、`## 前提`、`## 阶段`、`## 依赖关系`、`## 范围外`；`grep -F -q` 匹配五个字段 `**类型**`、`**目的**`、`**改哪些文件**`、`**关键实现点**`、`**完成判据**` | 每缺一个记一笔失败，继续 |

带边界的原因：子串匹配会让 `nonfunctional-requirements.md` 满足 `requirements.md`、让 `ready-for-agent` 满足 `ready`，正文漂移了也查不出来。

全部查完退出；失败数由 `module-env.sh` 的退出处理写成退出码 1，全部通过时退出码 0。

### 6.3 失败文案

每条失败一句，写清缺的是哪一样，例如：`SKILL.md 里没有产物文件名 plan.md`、`缺骨架文件 references/plan.md`、`SKILL.md 的 frontmatter 里没有 disable-model-invocation: true`。文案里的路径写全，不写「某个文件」。

### 6.4 不查的

不查说明文字、示例内容、README 是否列全技能名。这些漂移了不会让 effort 建错，交给评审。

## 7. 同步链改动

### 7.1 `checks/verify.d/25-rules-sync.sh`

| 位置 | 原文 | 改后 |
|:---|:---|:---|
| 第 89 行注释 | 有这四个规则同时存在两份 | 有这两个规则同时存在两份 |
| 第 92 行 | `for dual_name in coding-workflow.md coding-workflow-trigger.md mattpocock-skills.md superpowers.md; do` | `for dual_name in mattpocock-skills.md superpowers.md; do` |
| 双副本循环之后 | 无 | 新增一段：`coding-workflow.md` 与 `coding-workflow-trigger.md` 不得出现在 `.claude/rules/` 下，出现即失败——它们已改成技能，项目级副本留着会作为常驻规则加载 |

第 61 到 74 行针对 `skill-up-run-pass-criteria.md` 的那段测试不动：它查的是另一个已删规则，与本次无关。

### 7.2 `checks/verify.d/75-include-manifest.sh`

| 位置 | 改动 |
|:---|:---|
| 头注第 2 到 5 行 | 删掉 `plugin/commands` 的三处提及：白名单按目录列出命令、命令缺项时离线包静默缺内容、命令文件都在清单里 |
| 第 8 行 `watch` | 去掉 `plugin/commands/`，剩下 `plugin/rules/ plugin/skills/ .claude/skills/package-offline-kit/include.json` |
| 第 32 到 40 行 | 删掉 `commandsDir` 那一段（读 `plugin/commands` 目录、查白名单缺项、查白名单列了不存在的目录） |
| 第 42 行 | 去掉 `!p.startsWith('plugin/commands/')` 这一个条件 |

删掉后，白名单里不再有 `plugin/commands` 这一项，第 42 行那圈检查只管 `plugin/rules/` 与 `plugin/skills/` 两类路径。

### 7.3 离线包白名单 `include.json`

| 动作 | 条目 |
|:---|:---|
| 删 | `plugin/commands` |
| 删 | `plugin/rules/coding-workflow.md`、`plugin/rules/coding-workflow-trigger.md` |
| 加 | `plugin/skills/coding-workflow`，放在 `plugin/skills/authoritative-sources` 之后、`plugin/skills/commit` 之前（按字母序） |

### 7.4 `README.md`

整份重写为下面五块，其余各节（目录约定、收录的 skill、状态栏、常驻规则、通知、维护、许可证）删掉。

```markdown
# shared-skills

跨工程共享的 Agent Skill 集合，同时是一个 Claude Code 插件。

## 版本

1.45.0

## 技能

<plugin/skills/ 下的目录名，每个一行，共 24 个>

## 常驻规则

<plugin/rules/ 下的文件名，每个一行，共 18 份>

## 安装

```
/plugin marketplace add zhcmeng/shared-skills
/plugin install shared-skills@shared-skills
```
```

技能名清单与规则名清单照盘上的目录名与文件名抄，不带用途说明；版本号与两份插件描述一致。仓库根的 `LICENSE` 文件不动，许可声明还在。

### 7.5 两份插件描述

`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 里的 `description` 同一段文字，两处改法相同：

| 原文片段 | 改后 |
|:---|:---|
| 二十一条常驻规则（…、主目录始终停在主分支、需求开发入口、需求开发流程、Agent skills 约定、superpowers 规则；启动时加载，其中需求开发流程按 paths 按需加载） | 十九条常驻规则（…、主目录始终停在主分支、Agent skills 约定、superpowers 规则；启动时加载） |

括号后面的技能用途列表不动：架构设计写明两份描述不是全量技能清单，不随新增技能改。

`version` 两处都从 `1.44.3` 改成 `1.45.0`（新增技能，抬中间那位）。

## 8. 删除清单

| 路径 | 说明 |
|:---|:---|
| `plugin/rules/coding-workflow.md`、`plugin/rules/coding-workflow-trigger.md` | 插件级规则源 |
| `.claude/rules/coding-workflow.md`、`.claude/rules/coding-workflow-trigger.md` | 项目级副本 |
| `plugin/commands/coding-workflow.md`、`.claude/commands/coding-workflow.md` | 命令两处副本 |
| `plugin/commands/`（含 `.gitkeep`）、`.claude/commands/` | 两个目录，删空后 git 不再跟踪 |
| `checks/verify.d/26-commands-sync.sh` | 命令同步校验；它的 `watch` 声明了两个目录，目录删了它会硬失败 |

## 9. 判据逐条自检

| 判据 | 结论 | 依据 |
|:---|:---|:---|
| 1 设计范围 | 合格 | 第 1 节 |
| 2 上层约束的承接 | 合格 | 第 2 节，十二条逐条对应 |
| 3 公开接口清单 | 合格 | 第 4.1 节四个字段、第 6 节校验模块入口（无参数，退出码 0 或 1）。与架构设计的对外暴露面核对：架构设计给 skills 模块写的是「各 `SKILL.md` 的 `name`」，粒度到名字；本设计多列的 `description`、`disable-model-invocation` 与 `argument-hint` 是同一个 `SKILL.md` 的 frontmatter 字段，是粒度更细，不是另一处暴露面。校验模块属仓库开发侧，架构设计没有给仓库开发侧定义对外暴露面，这里只列它的调用方式，不需要回架构设计改 |
| 4 输入输出契约 | 合格 | 第 4.1 节字段取值表；第 6.2 节每项检查的判定条件 |
| 5 错误表达 | 合格 | 第 6.2、6.3 节：每种不满足对应一条失败文案，退出码 1；技能正文是文本，没有运行时错误 |
| 6 并发安全 | 合格 | 技能是只读文本；三个校验模块都在临时目录里跑，不写仓库，没有共享的可变状态，都可以同时调用 |
| 7 接口宽度 | 合格 | 公开符号 5 个（四个 frontmatter 字段、校验模块一个入口），参数最多 0 个，没有万能类型 |
| 8 数据结构 | 合格 | 第 4.2 节正文结构、第 5 节模板清单、第 7.3 节白名单条目、第 6.2 节检查项；字段最多的结构是第 6.2 节的检查表，7 行 |
| 9 状态与转换 | 不适用 | 本模块不持有状态。文档 Status 的取值与转换由技能正文规定、由使用流程执行，不在本模块内部发生 |
| 10 算法与判断顺序 | 合格 | 第 6.2 节按序六项，每项写明判定条件；第 1 项失败时结束，其余继续 |
| 11 错误处理 | 合格 | 第 6.2 节：来源只有「文件缺失」与「固定字符串缺失」两类，都用 `test` 或 `grep -F` 发现，记一笔失败后继续；没有重试、降级与半成品状态 |
| 12 模块内部抽象 | 不适用 | 本模块没有声明供别的代码使用的接口、回调或类型参数；`fail` 与 `init_env` 由 `module-env.sh` 提供，不归本模块 |
| 13 非功能约束的详细层应对 | 不适用 | `nonfunctional-requirements.md` 的结论是本需求不涉及非功能约束 |
| 14 只写意图，模式写代价 | 合格 | 全文没有出现模式名或设计手法名 |
| 15 层级分界 | 合格 | 不抄完整场景（高层设计不适用）；不改模块边界、依赖方向、技术选型（架构设计已定）；不写语言规则（本次不写 Erlang 与 Python 代码，`language-idioms` 没有 shell 的条目，不读）；不补需求；不写函数体与测试代码，校验模块只写检查项与判定条件 |

## 10. 本设计里由我定的几处

下面几处需求与票没有写死，是我按现有写法定的，批准时一并核对。

1. **入口段合并**：原 trigger 的两句与原命令的正文合并成一段，两边的话都保留（4.3）。
2. **三处新增的位置**：类型与编号约定、阶段小节格式放第 1 节第 3 条，票 14 那句放第 1 节第 4 条；条号都不变（4.4、4.5）。
3. **骨架只有 `plan.md` 一份**：其余产物的格式由对应技能给出（5）。
4. **校验模块只查固定字符串**：产物文件名、Status 取值、阶段小节字段三样，加 frontmatter 两个字段与骨架文件存在（6）。
5. **`SKILL.md` 不写 `model` 字段**（4.1）。

## 11. 执行后按评审补的几处

独立评审后按用户「评审里的 minor 也全部修掉」的要求补的，上面的设计已同步。第 7 至 11 条是 `skill-judge` 评审后按用户「处理 1、2、3」「4、5 也处理下」的指示补的。

1. **frontmatter 加 `argument-hint: "[需求描述]"`**：原命令有这个字段，技能沿用，`/coding-workflow` 的参数提示与原命令一致。
2. **第 5 节产物表的「产出者」补齐为技能名；原第 6 节整节删掉**：本技能不重复别的技能的内容。
3. **校验模块的匹配带边界**：`nonfunctional-requirements.md` 不再能满足 `requirements.md`，`ready-for-agent` 不再能满足 `ready`。
4. **校验模块查骨架内容**：五个栏目与五个字段缺一个就报错，兑现需求「骨架与技能正文不一致：校验模块报错」。
5. **`25-rules-sync.sh` 查项目级副本复活**：两份旧规则出现在 `.claude/rules/` 下即报错。
6. **离线包技能的说明改指向 `CLAUDE.md`**：README 的「维护」一节已删。
7. **第 2 节第 6 条的缺口回退扩到实现阶段**：`skill-judge` 评审问题 1。原来只写设计阶段发现需求缺口怎么回退，实现阶段发现需求缺口两处都不管。
8. **第 5 节产物表 `plan.md` 行写明骨架的加载时机**：`skill-judge` 评审问题 2。骨架文件在正文里一次都没被提到，模型写 `plan.md` 时不会去读它。
9. **第 5 节末尾三条重复内容删掉**：`skill-judge` 评审问题 3。子阶段小数编号、非功能约束整份不适用、不适用层三条在前面各有一处，第 5 节末尾又各写了一遍。
10. **frontmatter 的 `description` 改成职责加边界**：`skill-judge` 评审问题 4。原来的写法把流程步骤按顺序列了一遍；现在只说这门技能负责什么、不负责什么，步骤交给正文。
11. **「阶段 3..N」改成「各功能切片的开发阶段（编号见第 3 条）」**：`skill-judge` 评审问题 5。第 3 条的编号约定里，带测评的切片开发阶段是 N.1，图与第 4 条仍按整数阶段写。
