# 确认新增文档及其状态

Type: grilling
Status: resolved
Blocked by: 02

## Question

本票集中确认本地图需要新增哪些文档、各自承载什么、使用哪些状态。只记录决策，不在解票时创建这些产物，也不修改技能正文或 coding-workflow。

### 已定边界

- 非功能需求、架构设计、高层设计各自独立成文档，不散放在决策票里，也不合并成一份阶段设计文档。
- 非功能需求在需求环节确定，由宿主读取 `nonfunctional-requirements`（原 `requirement-clarification`）的清单整理成 `nonfunctional-requirements.md`；设计阶段只读，发现缺口回需求环节处理。
- 架构、高层设计分别经过技术审查和用户核对，批准后冻结；修改冻结内容要重新审查和核对。
- 本地图只新增或修改自有技能及配套内容。第三方技能一律不改，也不通过自有规则擅自改变第三方技能管控的产物格式。
- 给 `writing-plans` 的实施计划添加自定义 `Status:` 的提案已撤回；不强制新增独立 `reviews/` 目录或审查报告来重复记录设计状态。

### 一、文档清单

下表路径均相对于 `.scratch/<effort>/`。独立文档的需求已经确定；具体文件名沿用票 02 的当前写法。

| 文档 | 职责 | 当前结论 |
|:---|:---|:---|
| `requirements.md` | 纯需求文档：范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径 | 票 05 已定独立保存，模板由 `requirements-doc` 提供；状态取值待本票确认 |
| `nonfunctional-requirements.md` | 数据规模、性能上限、并发与超时、资源边界、失败与重试等非功能约束 | 票 05 已定独立保存，模板由 `nonfunctional-requirements` 提供；状态取值待本票确认 |
| `architecture-design.md` | 全局架构设计，作为跨阶段架构设计的唯一真相 | 已确定独立保存；状态枚举与转换规则待确认 |
| `high-level-design.md` | 全局高层设计，作为跨阶段高层设计的唯一真相 | 已确定独立保存；状态枚举与转换规则待确认 |

接口、数据库、协议、部署等内容按所属层级放进设计文档，暂不建议各自另建文件。

### 二、需求文档的状态方案

`requirements.md` 与 `nonfunctional-requirements.md` 共用同一套状态。以下具体含义仍需核对，不把新增提案视为用户已批准。

| Status | 含义 |
|:---|:---|
| `needs-info` | 适用条目或范围仍有缺口，不能作为完整的设计输入 |
| `ready` | 适用条目全部确定，且已由用户核对，可以作为设计输入 |

待确认：

1. 是否采用上述枚举及含义？
2. 需求变更或发现缺口时，是否先回到 `needs-info`，经需求票重新核对后再恢复 `ready`？

### 三、架构与高层设计文档的状态方案

只为本地图拟新增的自有设计文档讨论以下状态，不自动扩展到第三方技能管控的阶段设计文档或实施计划。

| Status | 含义 |
|:---|:---|
| `draft` | 正在编写或修改，尚未提交技术审查 |
| `in-review` | 正在技术审查，或处理审查发现的问题 |
| `pending-approval` | 技术审查通过，等待用户核对批准 |
| `frozen` | 技术审查通过，用户也已批准，可以作为后续阶段的输入 |

正常顺序提案：

```text
draft → in-review → pending-approval → frozen
```

配套规则提案：

- `Status:` 每次只填一个枚举值；不能只完成技术审查或用户核对中的一项就标为 `frozen`。
- 用户核对后要求修改，退回 `draft`；修改后重新技术审查和用户核对。
- 冻结内容需要修改，先退回 `draft` 并递增文档版本，再重新走审查与批准；版本标记是否采用 `Version: v1` 待确认。
- 审查问题直接修进设计文档，不保存完整审查过程；不以另建 `reviews/` 作为冻结的必要条件。

待确认：是否采用这套枚举、转换规则及版本标记？由哪些自有内容负责维护状态，需与第三方技能原有约定兼容，不能靠修改第三方技能或擅自改变其产物格式实现。

以上待确认项已于 2026-12-04 全部确认，结论见 Answer。原提案的四态已简化为两态，版本标记已去掉。

### 四、不纳入本票的改动

- 不给 `stages/stage-plan-N.md` 增加 `draft / ready / in-progress / blocked / completed` 等自定义状态，也不追加自定义审查结果字段。
- 不擅自给 `stages/stage-design-N.md` 套用本票的状态或版本字段。
- 不新增阶段进度文件；若后续确有需要，另行提出，不在本票默认引入。
- 实现后的复审由谁执行、完成条件如何表达已由票 06 定：设计阶段用 brainstorming 的 builder check，完成标志是 `Status` 走到 `frozen`；实现阶段沿用第三方执行技能原文的停止条件与 `Ruling:` 机制，不新增规则。设计的 `frozen` 不代表实现已经验收通过。

### 与其他票的分工

- [票 02](02-confirm-skill-structure.md)：技能拆分与流程位置；本票承接其中的文档清单及状态细节。
- [票 05](05-requirement-gap.md)：功能与边界由谁澄清、需求文档由谁整理、设计入口如何检查；本票不另定一套职责。
- [票 06](06-review-execution.md)：审查执行者与完成条件已定。设计阶段的技术检查用 brainstorming 的 builder check，完成标志是 `Status` 走到 `frozen`；实现阶段走第三方执行技能既有机制，记录落在它们的 ledger 里。原有独立报告或写入实施计划的提案不得视为已定方案，需遵守本票记录的改动边界。

## Answer

2026-12-04 确认以下结论。

### 一、文档清单

四份自有文档，路径相对于 `.scratch/<effort>/`：

| 文档 | 职责 | 模板来源 |
|:---|:---|:---|
| `requirements.md` | 纯需求：范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径 | `requirements-doc` |
| `nonfunctional-requirements.md` | 非功能约束：数据规模、性能上限、并发与超时、资源边界、失败与重试 | `nonfunctional-requirements` |
| `architecture-design.md` | 全局架构设计，跨阶段架构设计的唯一真相 | `architecture-design` |
| `high-level-design.md` | 全局高层设计，跨阶段高层设计的唯一真相 | `high-level-design` |

接口、数据库、协议、部署等内容按所属层级放进设计文档，不各自另建文件。

### 二、需求文档的状态

`requirements.md` 与 `nonfunctional-requirements.md` 共用两态：

| Status | 含义 |
|:---|:---|
| `needs-info` | 适用条目或范围仍有缺口，不能作为设计输入 |
| `ready` | 适用条目全部确定，且已由用户核对，可以作为设计输入 |

转换规则：

1. `Status:` 每次只填一个值。
2. 需求变更或发现缺口时退回 `needs-info`，经需求环节重新核对后恢复 `ready`。
3. `ready` 是进入设计的闸门：票 05 已定缺项不进设计。

### 三、设计文档的状态

`architecture-design.md` 与 `high-level-design.md` 共用两态：

| Status | 含义 |
|:---|:---|
| `draft` | 正在编写、修改，或尚未完成技术检查与用户核对 |
| `frozen` | 技术检查通过，用户也已批准，可以作为后续阶段的输入 |

转换规则：

1. `Status:` 每次只填一个值；不能只完成技术检查或用户核对中的一项就标为 `frozen`。
2. 冻结内容要修改，退回 `draft`，重新走技术检查与用户核对，再回到 `frozen`（票 02、票 03 已定）。
3. 不加版本标记。状态变化本身已表明设计被改动。
4. 审查问题直接修进设计文档，不保存完整审查过程；不另建 `reviews/` 目录。

### 四、状态由谁维护

谁写文档谁维护，技能不写状态。

| 文档 | 维护者 |
|:---|:---|
| `requirements.md`、`nonfunctional-requirements.md` | 需求环节的宿主（当前会话的模型） |
| `architecture-design.md`、`high-level-design.md` | `superpowers:brainstorming` |

两门需求技能和四门设计技能都只提供模板与判据，不写状态字段。

### 五、不纳入的改动

1. 不给 `stages/stage-plan-N.md` 加 `draft / ready / in-progress / blocked / completed` 等自定义状态，也不追加审查结果字段。
2. 不给 `stages/stage-design-N.md` 套本票的状态字段。
3. 不新增阶段进度文件。
4. 设计的 `frozen` 不代表实现已经验收通过；实现阶段的审核记录由执行技能自己管。
