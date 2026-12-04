# 确定 coding-workflow.md 的改动

Type: grilling
Status: resolved

## Question

票 05、票 06、票 07 各自在「需要落实的改动」里记了要改 `coding-workflow.md`，但改动内容散在三张票里，没有汇总成一份完整清单。`ec12e47` 已把该文件回退到 `6d961f8` 的旧流程版本。

待确认：

1. **要不要改**：`coding-workflow.md` 是否按本地图的决策改？`ec12e47` 刚回退过，改动要重新确认。
2. **改哪些部分**：调用顺序图、产物目录树与产物表、需求环节段、设计阶段技术检查、文档状态、语言判据依据——全改还是只改一部分。
3. **改到什么程度**：最小补充（只加产物清单几行）还是完整重写（流程图按六门技能重画）。
4. **什么时候改**：六门技能建完之后（规则要引用技能名，技能得先存在），还是现在先改规则。
5. **两份副本**：`plugin/rules/coding-workflow.md` 与 `.claude/rules/coding-workflow.md` 由 `checks/verify.d/25-rules-sync.sh` 校验一致，改动要同步。

## Answer

2026-12-04 确认以下结论。

### 一、改不改

**改。** 六门技能建完后按本地图的决策改规则，让规则与技能一致。

规则是常驻规则，每会话注入，写的是「什么时候调哪门技能、产物放哪」。技能存在而规则不提，模型不会调用它们。

### 二、改哪些部分（五项全改）

| 部分 | 现状 | 改成 |
|:---|:---|:---|
| 调用顺序图 | wayfinder → `plan.md` → 各阶段 brainstorming → writing-plans | 完整重画，见第三节 |
| 产物目录树与产物表 | 只有 map、issues、glossary、plan、stages | 补 `requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md` |
| 需求环节段 | 无 | 需求环节位置、宿主核对维度、读非功能清单只问缺项、两份文档、缺项不进设计、缺口回退规则 |
| 设计阶段技术检查 | 无 | 用 `superpowers:brainstorming` 自带的 builder check，四门技能的判据作为输入 |
| 文档状态与语言判据依据 | 无 | 需求文档 `needs-info` / `ready`；设计文档 `draft` / `frozen`；引用语言判据时写条目名作依据 |

三项互相引用，只改一处会自相矛盾——产物表列了 `requirements.md`，调用顺序图里却没有产出它的环节。

### 三、调用顺序图完整重画

```text
wayfinder（用户输入 /mattpocock-skills:wayfinder 发起）
   │  地图的 Not yet specified 清空
   ▼
需求环节（当前会话的模型主持）
   │  读取 shared-skills:nonfunctional-requirements 的清单，只问缺项
   │  按 shared-skills:requirements-doc 的模板整理 requirements.md
   │  按 shared-skills:nonfunctional-requirements 的模板整理 nonfunctional-requirements.md
   ▼
plan.md（按设计依赖拆成阶段；格式见票 08）
   │
   ├── 阶段 1：架构设计（全局）
   │     brainstorming + shared-skills:architecture-design + shared-skills:language-idioms
   │     → builder check → 用户批准 → 产物 architecture-design.md + stages/stage-design-1.md
   │     → writing-plans → 执行
   ├── 阶段 2：高层设计（全局）
   │     brainstorming + shared-skills:high-level-design + shared-skills:language-idioms
   │     → builder check → 用户批准 → 产物 high-level-design.md + stages/stage-design-2.md
   │     → writing-plans → 执行
   └── 阶段 3..N：详细设计（每个功能切片一个阶段）
         brainstorming + shared-skills:detailed-design + shared-skills:language-idioms
         → builder check → 用户批准 → 产物 stages/stage-design-N.md
         → writing-plans → 执行
```

### 四、什么时候改

六门技能全部建完之后，作为 `plan.md` 的阶段 7。不在中间状态改，避免规则指向半套技能。

### 五、两份副本怎么同步

改 `plugin/rules/coding-workflow.md` 与 `.claude/rules/coding-workflow.md` 两处。`checks/verify.d/25-rules-sync.sh` 校验两份内容一致，它只校验不代改。

### 六、散落在各票的改动项汇总

| 来源 | 改动项 |
|:---|:---|
| 票 04 | 设计文档与实施计划引用语言判据时写明依据，指向 `language-idioms` 的语言文档条目名 |
| 票 05 | 需求环节段；产物清单补四份文档 |
| 票 06 | 设计阶段用 builder check，四门技能判据作输入；实现阶段缺陷回退规则（不新增停止条件） |
| 票 07 | 需求文档两态 `needs-info` / `ready`；设计文档两态 `draft` / `frozen` |
