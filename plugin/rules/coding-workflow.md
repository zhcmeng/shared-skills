# 需求开发流程

本规范规定 `wayfinder`、`brainstorming`、`writing-plans` 三个技能接力时各在哪一步调用，以及每步的产物放在哪。三个技能各自的写法与规则不在这里重复，按技能文档执行。

每个需求都从 wayfinder 开始。模型不能自行调用，需求到手后先请用户输入 `/mattpocock-skills:wayfinder`。

wayfinder 完成后，按阶段依赖编写 `plan.md`，再进入各阶段的设计与实施计划。是否需要独立的纯需求文档、文件名及产出方式，由对应需求决策确定；不默认调用第三方 `to-spec`，也不默认生成 `spec.md`。

没有待定决策时，`map.md`、`issues/` 建出来是空的也照常继续，下一步写 `plan.md`。

是否建 ticket、是否建 `glossary.md` 不预先判断，由执行过程决定：有需要定夺的决策才建 ticket，同一个东西出现多种叫法才建 `glossary.md`。这两项不要求用户事先说明。

## 1. 调用顺序

```text
wayfinder（用户输入 /mattpocock-skills:wayfinder 发起）
   │  地图的 Not yet specified 清空；没有待定决策时留空
   ▼
plan.md（按设计依赖拆成阶段）
   │
   ├── 阶段 1：brainstorming ── 设计获批 ──> writing-plans ──> 执行
   ├── 阶段 2：brainstorming ── 设计获批 ──> writing-plans ──> 执行
   └── ...
```

1. `mattpocock-skills:wayfinder`：每个需求都先跑，由用户输入 `/mattpocock-skills:wayfinder` 发起；模型不能自行调用。没有待定决策时 map、ticket 留空，照常进入下一步。
2. 把已定决策按设计依赖拆成阶段，写 `plan.md`。设计依赖指后一阶段的设计必须知道前一阶段的设计结论；执行上分先后、设计上无关的合并为一个阶段（一份设计文档、一份实施计划、一次评审）。
3. 每个阶段依次跑两个技能：
   - `superpowers:brainstorming`：定该阶段的设计，到设计文档获批为止。
   - `superpowers:writing-plans`：设计获批后调用，写该阶段的实施计划。计划确认后再执行。

## 2. 产物

```text
.scratch/<effort>/
├── map.md                    wayfinder：地图（可以为空）
├── issues/                   wayfinder：决策 ticket（可以为空）
│   └── NN-<英文短名>.md
├── glossary.md               同一个东西出现多种叫法时建（按需）
├── plan.md                   阶段拆分：按设计依赖排好的实施阶段
└── stages/                   阶段展开（按需）
    ├── stage-design-N.md     brainstorming：阶段 N 的设计文档
    └── stage-plan-N.md       writing-plans：阶段 N 的实施计划
```

| 产物 | 产出者 | 说明 |
|:---|:---|:---|
| `map.md`、`issues/` | wayfinder | 地图、决策 ticket |
| `glossary.md` | 按需 | 同一个东西出现多种叫法时建 |
| `plan.md` | 决策拆分 | 已定决策按设计依赖排成阶段 |
| `stages/stage-design-N.md` | brainstorming | 第 N 阶段的设计文档 |
| `stages/stage-plan-N.md` | writing-plans | 第 N 阶段的实施计划 |

- 本流程的设计文档与实施计划放上表位置，不放 `docs/superpowers/`。
- 子阶段用小数编号，文件名同步（`stage-design-3.1.md`）。
- 目录名与 ticket 文件名用英文小写连字符，正文用中文。

## 3. Issue、triage 与领域文档

新工程跑完 `/mattpocock-skills:setup-matt-pocock-skills` 后，把生成的 `## Agent skills` 段另存为 `.claude/rules/mattpocock-skills.md`，内容照 setup 生成的不改；`docs/agents/` 下的 `issue-tracker.md`、`triage-labels.md`、`domain.md` 保持原位。

存量约定：

- **Issue 与需求文档**：需求文档放 `.scratch/<feature>/` 下，具体文件名、内容范围与产出方式由需求决策确定；ticket 是 `issues/NN-<英文短名>.md`，一个 ticket 一个文件。`.scratch/` 纳入 git 管理，随仓库一起提交，不写进 `.gitignore`。
- **Triage 状态**：写在 ticket 顶部的 `Status:` 行，沿用五个角色名：`needs-triage`、`needs-info`、`ready-for-agent`、`ready-for-human`、`wontfix`。
- **领域文档**：单上下文，仓库根一个 `GLOSSARY.md`，加 `docs/adr/`；输出里给领域概念命名时照 GLOSSARY 的用词。
- **何时读**：建 issue、写 spec、取回 ticket 时读 `docs/agents/issue-tracker.md`；应用或读取 triage 状态时读 `docs/agents/triage-labels.md`；探索代码、给领域概念命名时读 `docs/agents/domain.md`。
