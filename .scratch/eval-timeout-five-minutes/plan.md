# eval-timeout-five-minutes 实施计划

## 目标

把 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 的默认超时规则改为 5 分钟（300 秒），并把仓库入库的 `evals/` 现行跑测配置里超过 300 秒的 `timeout_seconds` 全部改为 300。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 Status 均为 `ready`（用户 2026-12-15 核对）。
- 决策依据：[map.md](map.md) 的决策记录（用户 2026-12-15 答问）：改规则文档与现行 `evals/` 入库配置；存量超过 300 秒的 `timeout_seconds` 统一改为 300；不把放宽超时的做法写进规则；历史设计文档、`runs/`、未入库的 `*.local.yaml`、测试夹具与 skill-up 自身不改。
- 现状：`方案说明.md` 第五节标题为「超时取半小时」，要求写 1800 秒；仓库入库 `evals/` 配置中超过 300 秒的 `timeout_seconds` 分布在评测级 `cases.defaults.timeout_seconds` 与用例级 `constraints.timeout_seconds`。
- 工作树里部分 `evals/` 文件有并行会话的未提交改动；实施时只改其中 `timeout_seconds` 的数值行，不改其它字段，提交时由用户决定。
- 仓库规则：改动 `plugin/` 须在交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬高，两处一致，对原有内容的修改抬最后一位。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 完成记录：结论文档 [architecture-design.md](architecture-design.md) 正文写「本层不适用」与依据，`Status: frozen`；用户 2026-12-15 确认。提交号由用户提交后补记。

**类型**：架构设计

**目的**

判断本需求是否改变 shared-skills 插件的系统边界、模块划分、依赖方向、变化范围与技术部署约束。判断：本层不适用。依据：本次只改技能内的一份超时规则说明与 YAML 配置里的超时数值，不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。

**改哪些文件**

- 新增 `.scratch/eval-timeout-five-minutes/architecture-design.md`（结论文档）

**关键实现点**

1. 按架构层职责判不适用，正文只写「本层不适用」与依据，不套技能模板栏目。
2. 用户确认后 `Status: frozen`，不要求 builder check。

**完成判据**

- 结论文档经用户确认，`Status: frozen`。

### 阶段 2：高层设计（全局）（已完成）

> 完成记录：结论文档 [high-level-design.md](high-level-design.md) 正文写「本层不适用」与依据，`Status: frozen`；用户 2026-12-15 确认。提交号由用户提交后补记。

**类型**：高层设计

**目的**

判断本需求是否存在跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。判断：本层不适用。依据：本次只改 Markdown 规则说明与 YAML 配置里的超时数值，没有跨组件数据流、通信协议、持久化与事务边界。

**改哪些文件**

- 新增 `.scratch/eval-timeout-five-minutes/high-level-design.md`（结论文档）

**关键实现点**

1. 按高层层职责判不适用，正文只写「本层不适用」与依据，不套技能模板栏目。
2. 用户确认后 `Status: frozen`，不要求 builder check。

**完成判据**

- 结论文档经用户确认，`Status: frozen`。

### 阶段 3：其它（默认超时改 5 分钟）（已完成）

> 完成记录：`方案说明.md` 第五节改为「超时取五分钟」，默认写 300 秒，删除 1800 秒与 30 分钟相关的旧说明，未新增放宽超时规则；`evals/` 入库配置中 117 处大于 300 秒的 `timeout_seconds`（1800、600、3600）改为 300，最终扫描配置中该字段均为 300；17 份 `eval*.yaml` 经 `skill-up validate` 全部通过；`bash checks/verify.sh` 全部通过；`plugin.json` 与 `marketplace.json` 版本号同步从 `1.45.12` 抬到 `1.45.13`。提交号由用户提交后补记。

**类型**：其它

**目的**

按需求改写 `方案说明.md` 第五节的默认超时规则，并统一修改仓库入库的 `evals/` 现行跑测配置中超过 300 秒的 `timeout_seconds`。本阶段直接执行，不做详细设计与实施计划。

**改哪些文件**

- `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`
- `evals/` 下入库的 `eval*.yaml` 与 `cases/*.yaml` 中超过 300 秒的 `timeout_seconds` 所在文件
- 交付前：`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（版本号一同抬高）

**关键实现点**

1. 改写 `方案说明.md` 第五节：标题与默认值改为 5 分钟（300 秒），删除 1800 秒、30 分钟量级及相应理由等旧取值说明；保留一条用例的总时间、超时记 ERROR、判官可选超时等仍成立的内容；不新增放宽超时的规则。
2. 扫描仓库入库的 `evals/` 配置，将大于 300 秒的 `timeout_seconds` 改为 300；不新增或删除字段，不改其它配置项。
3. 只改范围外之外的文件：历史 `test-case-design/` 设计文档、`runs/`、`*.local.yaml`、测试夹具与 skill-up 自身保持原样。
4. 交付前按仓库版本规则把两个插件清单的版本号一起抬最后一位，保持两处一致；若并行会话已抬过号，以实施时两处的当前值为准再抬一次，不改别处内容。
5. 验证：扫描入库配置确认所有 `timeout_seconds` 均为 300，规则文档不再以 1800 秒/30 分钟为默认且未新增放宽超时规则；`bash checks/verify.sh` 通过。

**完成判据**

- `requirements.md` 的验收口径全部满足；`bash checks/verify.sh` 通过；完成记录写入本表。

## 依赖关系

```text
阶段 1 ─→ 阶段 2 ─→ 阶段 3
```

- 阶段 1、2 不适用，结论文档冻结后进入阶段 3。
- 阶段 3 只依赖阶段 1、2 的结论文档冻结，无其它前置阶段。

## 范围外

- 历史测评设计文档（`evals/*/test-case-design/`）与 `runs/` 跑测记录。
- 未入库的 `*.local.yaml`。
- 测试夹具里的超时示例（`tests/prepare-local/prepare_local_support.py`）。
- 修改 skill-up 自身代码或默认值。
- 在 `方案说明.md` 中新增放宽超时的规则。
- 改动模型、判据、重试策略、并发、用例输入等其它配置项。
