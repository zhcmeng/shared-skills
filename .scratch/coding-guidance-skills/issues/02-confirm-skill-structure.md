# 确认技能拆分与流程位置

Type: grilling
Status: resolved

## Question

根决策已定：知识提供者定位、判据自足、先做 Erlang。本票定这套技能的形状：几门、各管什么、在 coding-workflow 的哪些节点被调用。

当前提案：

- 设计意图按 SWEBOK 三层拆 3 门技能：`architecture-design`、`high-level-design`、`detailed-design`。
- 语言范式 1 门技能 `language-idioms`：通用审查方法写在正文，语言判据按 `references/<language>.md` 放，先写 Erlang。
- 三层分别作为独立设计阶段：架构设计、高层设计先做全局设计；详细设计跟随功能切片。
- 需求侧另有两门技能（票 05 定）：`nonfunctional-requirements`（原 `requirement-clarification`）提供非功能约束问题清单，`spec-doc` 提供两份需求文档模板。
- 每个设计阶段在设计批准后都调用已有的 `superpowers:writing-plans`，包括阶段 1、阶段 2 和功能切片阶段；不新增流程节点。

当前结论与待确认：

1. **拆分粒度**：已确认保留 4 门技能：`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`。
2. **三层的位置**：已确认拆成独立阶段。阶段 1 做全局架构设计，阶段 2 做全局高层设计，阶段 3..N 按功能切片做详细设计。
3. **票里调用设计技能的方式**：已确认决策票按问题所属层级调用对应设计技能，只取得问题清单；完整设计留在对应阶段完成。
4. **实施计划与阶段产物**：阶段 1、2 和 3..N 都分别产出阶段设计与实施计划。每个阶段的设计批准后调用已有的 `superpowers:writing-plans`，再由用户通过 Superpowers 执行计划。
5. **语言惯例的覆盖范围**：`language-idioms` 从阶段 1 到阶段 N 全程提供语言上下文，覆盖架构、高层、详细设计以及框架代码和功能代码。
6. **需求流程**：不调用第三方 `to-spec`。纯需求文档与非功能约束的产出方式由票 05、票 07确定。
7. **仍需在其他票中确定的内容**：模板文件的职责和按需加载方式、骨架检查的范围与执行边界由票 03确定；需求文档的具体方式见票 05；文档状态见票 07。

## Appendix：流程图

```text
需求
 │
 ▼
[wayfinder] 处理决策票
 │   设计类票 → 按票的层级调用对应设计技能，只取问题清单
 │      architecture-design / high-level-design / detailed-design
 │   答案回填票的 ## Answer，作为设计阶段的输入
 ▼
[需求环节] 当前会话的模型主持（票 05 定）
 │   读取 shared-skills:nonfunctional-requirements 的清单，只问缺项
 │   核对维度：范围内外、触发条件、输入边界、正常与异常结果、验收口径
 │   两门技能各管一份文档的模板，宿主分别整理
 │      requirements.md（纯需求，八个栏目）← shared-skills:requirements-doc
 │      nonfunctional-requirements.md（非功能约束）← shared-skills:nonfunctional-requirements
 │   全部有答案才算完成；缺项不进设计
 ▼
[写 plan.md] 先写阶段 1、2；阶段 3..N 等架构和高层设计冻结后补写
 │
 ▼
┌─ 阶段 1：架构设计（全局）───────────────────────────────────────────────┐
│ [superpowers:brainstorming] 使用 shared-skills:architecture-design      │
│   系统边界、模块划分、技术选型、部署形态                                │
│   设计、骨架审查和计划都按需使用 shared-skills:language-idioms           │
│   → 骨架审查 → 与用户核对 → 冻结                                        │
│   全局产物 → architecture-design.md                                    │
│   阶段产物 → stages/stage-design-1.md（只写本阶段落地内容）              │
│ [superpowers:writing-plans] 产出阶段 1 实施计划                         │
│   计划引用冻结骨架，并纳入 language-idioms 的 Erlang 判据               │
│   产物 → stages/stage-plan-1.md                                        │
│ [superpowers] 执行阶段 1 计划，产出符合 Erlang 惯例的架构框架代码         │
└────────────────────────────────────────────────────────────────────────┘
┌─ 阶段 2：高层设计（全局）───────────────────────────────────────────────┐
│ [superpowers:brainstorming] 使用 shared-skills:high-level-design        │
│   交互、协议、持久化、端到端流程                                        │
│   设计、骨架审查和计划都按需使用 shared-skills:language-idioms           │
│   → 骨架审查 → 与用户核对 → 冻结                                        │
│   全局产物 → high-level-design.md                                     │
│   阶段产物 → stages/stage-design-2.md（只写本阶段落地内容）              │
│ [superpowers:writing-plans] 产出阶段 2 实施计划                         │
│   计划引用冻结骨架，并纳入 language-idioms 的 Erlang 判据               │
│   产物 → stages/stage-plan-2.md                                        │
│ [superpowers] 执行阶段 2 计划，产出符合 Erlang 惯例的高层框架代码         │
└────────────────────────────────────────────────────────────────────────┘
┌─ 阶段 3..N：功能切片（每片一个阶段）────────────────────────────────────┐
│ [superpowers:brainstorming] 使用 shared-skills:detailed-design          │
│   接口、算法、数据结构、状态转换                                        │
│   设计、骨架审查和计划都按需使用 shared-skills:language-idioms           │
│   → 骨架审查 → 与用户核对 → 冻结                                        │
│   产物 → stages/stage-design-N.md                                      │
│ [superpowers:writing-plans] 产出阶段 N 实施计划                         │
│   计划引用冻结骨架，并纳入 language-idioms 的 Erlang 判据               │
│   产物 → stages/stage-plan-N.md                                        │
│ [superpowers] 执行阶段 N 计划，产出符合 Erlang 惯例的功能代码             │
│   实现中用 TDD；模块完成后做气味扫描和外来写法审查                       │
│                                                                        │
│ 发现要改高层（新协议、新表）→ 回阶段 2 补设计并重审，不直接往下做        │
│ 发现要改架构 → 回阶段 1 补设计并重审                                    │
└────────────────────────────────────────────────────────────────────────┘
```

这里的 `superpowers` 表示按对应的 Superpowers 技能执行阶段计划；阶段 1、2 和 3..N 都需要执行计划，不把阶段 1、2 的框架代码推迟到阶段 3。`language-idioms` 在每个阶段的设计、计划、框架代码、功能代码和检查中都提供判据。

## Appendix：产物清单

```text
.scratch/<effort>/
├── map.md                         wayfinder：地图
├── issues/                       wayfinder：决策票
├── glossary.md                   术语表（按需）
├── requirements.md              纯需求文档（需求环节，模板来自 requirements-doc）
├── nonfunctional-requirements.md         非功能约束文档（需求环节，模板来自 nonfunctional-requirements）
├── architecture-design.md       全局架构设计：跨阶段设计真相
├── high-level-design.md         全局高层设计：跨阶段设计真相
├── plan.md                         阶段顺序与依赖
└── stages/
    ├── stage-design-1.md           阶段 1：架构框架落地设计
    ├── stage-plan-1.md             阶段 1：架构框架实施计划
    ├── stage-design-2.md           阶段 2：高层框架落地设计
    ├── stage-plan-2.md             阶段 2：高层框架实施计划
    ├── stage-design-N.md           阶段 N：详细设计与冻结骨架
    └── stage-plan-N.md             阶段 N：功能实施计划
```

文件分工：

- `requirements.md` 是纯需求文档，八个栏目：Status、范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径；由需求环节的宿主按 `requirements-doc` 的模板整理。
- `nonfunctional-requirements.md` 是非功能约束文档，栏目与 `nonfunctional-requirements` 清单的五类对齐；由宿主按该技能的模板整理。
- `architecture-design.md` 是全局架构设计的唯一真相，记录系统边界、模块关系、部署形态、架构原则和跨阶段约束。
- `high-level-design.md` 是全局高层设计的唯一真相，记录组件交互、通信协议、持久化、端到端流程和跨阶段数据约束。
- `stages/stage-design-1.md` 把架构设计落到阶段 1，记录本阶段要建立的模块、目录、接口骨架、框架代码范围和验收条件；不复制全局架构正文。
- `stages/stage-design-2.md` 把高层设计落到阶段 2，记录本阶段要建立的流程、协议骨架、数据结构、框架代码范围和验收条件；不复制全局高层设计正文。
- `stages/stage-design-N.md` 记录功能切片 N 的详细设计，并引用适用的全局架构和高层设计。
- `stages/stage-plan-N.md` 只引用对应的 `stage-design-N.md`，记录实施步骤、测试和验收，不重新定义设计。
- 阶段设计不能直接推翻全局设计。若发现需要改变架构或高层决定，先修改对应全局文档，重新审查并冻结，再更新阶段设计。
- 全局设计文档使用两态 `draft` / `frozen`（票 07 定）；阶段设计不新增独立状态字段。
- `language-idioms` 同时检查全局设计、阶段设计、实施计划和代码。

| 技能 | 目的 | 在流程中的位置 |
|:---|:---|:---|
| `shared-skills:nonfunctional-requirements`（原 `requirement-clarification`，票 05 定改名） | 提供非功能约束问题清单与 `nonfunctional-requirements.md` 的模板 | 需求环节；宿主读清单只问缺项，按模板整理文档 |
| `shared-skills:requirements-doc`（新，票 05 定） | 提供 `requirements.md`（纯需求）的模板 | 需求环节；宿主按模板整理文档 |
| `shared-skills:architecture-design`（新） | 定系统边界、模块划分、技术选型、部署形态；提供架构层骨架格式与判据 | 阶段 1 的 `superpowers:brainstorming`；设计类决策票按需调用 |
| `shared-skills:high-level-design`（新） | 定组件交互、协议、持久化、端到端流程；提供高层骨架格式与判据 | 阶段 2 的 `superpowers:brainstorming`；设计类决策票按需调用 |
| `shared-skills:detailed-design`（新） | 定接口、算法、数据结构、状态转换；提供详细层骨架格式与判据 | 阶段 3..N 的 `superpowers:brainstorming`；设计类决策票按需调用 |
| `shared-skills:language-idioms`（新，先 Erlang） | 提供语言机制事实、结构判据、气味扫描与外来写法审查 | 阶段 1..N 的设计、计划、框架代码、功能代码与验收 |
| `superpowers:brainstorming`（已有） | 主持各阶段的设计讨论 | 阶段 1..N，配合对应设计技能 |
| `superpowers:writing-plans`（已有） | 将批准的设计拆成实施步骤 | 阶段 1..N；产出对应 `stage-plan-N.md` |
| `superpowers:executing-plans`（已有） | 执行已确认的实施计划 | 阶段 1..N；代码进入项目正常源码目录 |

每个阶段均依次完成：设计 → 骨架审查 → 用户核对 → 冻结 → `superpowers:writing-plans` → `superpowers:executing-plans`。冻结后要改，回到对应阶段重新设计、审查和核对。

## Answer

2026-12-03 已确认以下结论：

1. **拆分粒度**：保留 4 门新技能：`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`。三层各自独立，语言范式单独一门。
2. **三层的位置**：拆成独立阶段。阶段 1 做全局架构设计，阶段 2 做全局高层设计，阶段 3..N 按功能切片做详细设计。
3. **票内调用方式**：设计类决策票按问题所属层级调用对应设计技能，只取得问题清单；完整设计留到对应阶段，由 `superpowers:brainstorming` 完成。
4. **需求文档**：不调用第三方 `to-spec`。票 05 已定：`requirement-clarification` 改名 `nonfunctional-requirements`，新增 `spec-doc` 提供 `spec.md` 与 `nonfunctional-requirements.md` 两份模板；需求环节在 wayfinder 之后、`plan.md` 之前，由当前会话的模型主持。
5. **实施计划与阶段产物**：阶段 1、2 和 3..N 都分别产出 `stages/stage-design-N.md` 与 `stages/stage-plan-N.md`。每个阶段设计批准后调用已有的 `superpowers:writing-plans`，再由用户通过 `superpowers:executing-plans` 执行，代码进入项目正常源码目录。
6. **语言惯例的覆盖范围**：`language-idioms` 从阶段 1 到阶段 N 全程生效，覆盖架构、高层、详细设计、实施计划、框架代码、功能代码和验收，不只在功能实现后检查。
7. **未在本票决定的内容**：骨架审查的执行者与完成条件见票 06；需求文档入口检查与需求缺口处理见票 05；设计文档状态见票 07。

## Comments

- 2026-12-03：用户确认采用「全局设计文档保存跨阶段设计真相，阶段设计文档负责当前阶段落地」的分工。
  - `architecture-design.md`：全局架构唯一真相。
  - `high-level-design.md`：全局高层设计唯一真相。
  - `stages/stage-design-1.md`、`stage-design-2.md`：分别记录阶段 1、2 的落地设计，不复制全局正文。
  - 阶段设计不能直接推翻全局设计；需要改变上层设计时，先修改、重审并冻结全局文档，再更新阶段文档。
  - `stage-plan-N.md` 只引用对应阶段设计，不重新定义设计。

补充规则：

- 改上层要重审：详细设计阶段发现要改高层（新协议、新表），先回高层补设计并重审，再往下做；改架构同理。
- 设计阶段发现缺非功能约束时，回 wayfinder 补票，不在阶段里补写（详见票 05）。
