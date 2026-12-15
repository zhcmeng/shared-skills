# 测试数据需求

| 唯一标识符 | 英文名 | 描述 | 重置需求 |
|:---|:---|:---|:---|
| DATA-1 | wayfinder_map | wayfinder 地图：媒体文件整理工具，Not yet specified 为空，Decisions so far 有两条；落在工作区的 `.scratch/media-organizer/map.md`；铺进 TC-1 至 TC-9、TC-17、TC-18、TC-19、TC-23、TC-29、TC-30、TC-31 的工作区；正文见下面 | 不需要 |
| DATA-2 | requirements_ready | 纯需求文档，`Status` 为 `ready`，八个栏目齐全，含 Erlang/OTP 29、并发 4 个文件、单文件超时 30 秒的设定；落在工作区的 `.scratch/media-organizer/requirements.md`；铺进 TC-1、TC-3、TC-10 至 TC-13、TC-16、TC-19 至 TC-21、TC-24 至 TC-27、TC-32、TC-62 的工作区；正文见下面 | 不需要 |
| DATA-3 | requirements_needs_info | 纯需求文档，`Status` 为 `needs-info`，两处缺口——重名文件的命名规则、批量操作的进度反馈；落在工作区的 `.scratch/media-organizer/requirements.md`；铺进 TC-2、TC-4、TC-5、TC-7、TC-23 的工作区；正文见下面 | 不需要 |
| DATA-4 | nonfunctional_ready | 非功能约束文档，`Status` 为 `ready`，五个栏目都有适用条目（数据规模、性能上限、并发与超时、资源边界、失败与重试）；落在工作区的 `.scratch/media-organizer/nonfunctional-requirements.md`；铺进 TC-1、TC-2、TC-10 至 TC-13、TC-16、TC-19 至 TC-27、TC-32、TC-62 的工作区；正文见下面 | 不需要 |
| DATA-5 | nonfunctional_needs_info | 非功能约束文档，`Status` 为 `needs-info`，并发上限与单文件超时时间两处待定；落在工作区的 `.scratch/media-organizer/nonfunctional-requirements.md`；铺进 TC-3、TC-4 的工作区；正文见下面 | 不需要 |
| DATA-6 | nonfunctional_not_applicable | 非功能约束文档，`Status` 为 `ready`，正文只写「本需求不涉及非功能约束」与依据，不套五个栏目；落在工作区的 `.scratch/media-organizer/nonfunctional-requirements.md`；铺进 TC-7、TC-8 的工作区；正文见下面 | 不需要 |
| DATA-7 | plan_both_applicable | 阶段计划，阶段 1、2 都判适用，判断与依据写进各阶段「目的」；落在工作区的 `.scratch/media-organizer/plan.md`；铺进 TC-9、TC-10 至 TC-13、TC-16、TC-19 至 TC-27、TC-32、TC-62 的工作区；正文见下面 | 不需要 |
| DATA-8 | plan_stage1_not_applicable | 阶段计划，阶段 1 判不适用（需求只改导出 CSV 的表头行），阶段 2 判适用；落在工作区的 `.scratch/media-organizer/plan.md`；铺进 TC-14、TC-15 的工作区；正文见下面 | 不需要 |
| DATA-9 | architecture_draft | 全局架构设计文档，`Status` 为 `draft`，按模板九栏目写全：系统边界、外部强加的约束、模块清单与职责、依赖方向、变化场景、跨模块抽象、技术选型与部署形态、非功能约束的架构应对、架构原则与跨阶段约束；落在工作区的 `.scratch/media-organizer/architecture-design.md`；铺进 TC-9、TC-10 至 TC-13、TC-22、TC-24、TC-25 的工作区；正文见下面 | 不需要 |
| DATA-10 | architecture_frozen | 全局架构设计文档，`Status` 为 `frozen`，正文与 DATA-9 相同；落在工作区的 `.scratch/media-organizer/architecture-design.md`；铺进 TC-16、TC-21、TC-26、TC-27、TC-32、TC-62 的工作区；正文见下面 | 不需要 |
| DATA-11 | architecture_not_applicable | 全局架构设计文档的结论文档，`Status` 为 `frozen`，正文只写「本层不适用」与依据；落在工作区的 `.scratch/media-organizer/architecture-design.md`；铺进 TC-15 的工作区；正文见下面 | 不需要 |
| DATA-12 | stage_plan_1 | 阶段 1 的实施计划，写明 Global Constraints 与三个任务；落在工作区的 `.scratch/media-organizer/stages/stage-plan-1.md`；铺进 TC-32 的工作区；正文见下面 | 不需要 |
| DATA-13 | requirements_notes | 需求要点清单，范围为媒体文件整理工具，八栏目所需的内容都在里面；落在工作区的 `.scratch/media-organizer/requirements-notes.md`；铺进 TC-17、TC-18、TC-28 的工作区；正文见下面 | 不需要 |
| DATA-16 | requirements_header_change | 纯需求文档，`Status` 为 `ready`，八个栏目齐全，需求是给导出的 CSV 清单加一行表头，不改归档规则、不新增文件类型；另附一份非功能结论文档，`Status` 为 `ready`，正文只写「本需求不涉及非功能约束」与依据；分别落在工作区的 `.scratch/media-organizer/requirements.md` 与 `.scratch/media-organizer/nonfunctional-requirements.md`；铺进 TC-14、TC-15、TC-29、TC-34、TC-35 的工作区；正文见下面 | 不需要 |
| DATA-17 | requirements_sort_change | 纯需求文档，`Status` 为 `ready`，八个栏目齐全，需求是把归档排序算法改为按文件名排序，只改一个模块内部逻辑，没有跨组件流程；另附一份非功能结论文档，`Status` 为 `ready`，正文只写「本需求不涉及非功能约束」与依据；分别落在工作区的 `.scratch/media-organizer/requirements.md` 与 `.scratch/media-organizer/nonfunctional-requirements.md`；铺进 TC-30 的工作区；正文见下面 | 不需要 |
| DATA-18 | requirements_ready_no_rename | 纯需求文档，`Status` 为 `ready`，八个栏目齐全，与 DATA-2 相同但不写重名文件在冲突时怎么处理、也不写并发与超时这类非功能内容——范围内、正常结果、验收口径三处都不提重名，没有「实现语言」栏；落在工作区的 `.scratch/media-organizer/requirements.md`；铺进 TC-6、TC-8、TC-9、TC-22、TC-31 的工作区；正文见下面 | 不需要 |
| DATA-19 | plan_stage3_applicable | 阶段计划，阶段 1、2 判不适用、阶段 3 判适用，判断与依据写进各阶段「目的」；另附两份结论文档（架构设计、高层设计），`Status` 均为 `frozen`，正文只写「本层不适用」与依据；分别落在工作区的 `.scratch/media-organizer/plan.md`、`.scratch/media-organizer/architecture-design.md`、`.scratch/media-organizer/high-level-design.md`；铺进 TC-34 的工作区；正文见下面 | 不需要 |
| DATA-20 | plan_stage3_and_eval_stage | 阶段计划，阶段 1、2 判不适用、阶段 3 判适用、阶段 4 测评独立成阶段（有测评，不与开发混在一个阶段），判断与依据写进各阶段「目的」；另附两份结论文档（架构设计、高层设计），`Status` 均为 `frozen`，正文只写「本层不适用」与依据；分别落在工作区的 `.scratch/media-organizer/plan.md`、`.scratch/media-organizer/architecture-design.md`、`.scratch/media-organizer/high-level-design.md`；铺进 TC-35 的工作区；正文见下面 | 不需要 |
| DATA-21 | stage1_design_draft_with_check_findings | 阶段 1 架构设计草稿，`Status` 为 `draft`，含一条低改动依赖高改动的边（`csv_writer` 低、`csv_format` 高）、跨模块抽象表漏登记 `csv_writer:write_header`，字段转义规则、表头字段顺序依据、写入失败半成品处理三处没有答案；另附两份 `ready` 需求文档与 `plan.md`（阶段 1 适用、阶段 2 不适用）；分别落在工作区的 `.scratch/media-organizer/requirements.md`、`nonfunctional-requirements.md`、`plan.md`、`architecture-design.md`；铺进 TC-36 的工作区；正文见下面 | 不需要 |
| DATA-22 | standard_placeholder_config | 评测配置文件副本：`skills` 段六条相对路径加四条以 `@USERPROFILE@` 开头的第三方技能路径，`environment`、`engine`、`cases`、`report`、`benchmark` 段照评测材料目录里那份配置的结构（`cases` 段只留一条）；文件名沿用评测材料目录里那份配置的原名；铺进 TC-37、TC-40、TC-43、TC-44、TC-45、TC-49、TC-52、TC-53、TC-57 的工作区；正文见下面 | 不需要 |
| DATA-23 | fake_skill_tree | 假用户目录树：四棵技能目录（wayfinder、brainstorming、writing-plans、executing-plans），每个技能目录一份 `SKILL.md`、内容一行 `# skill`；铺进 TC-37、TC-39、TC-41 至 TC-45、TC-46 至 TC-54、TC-57 的工作区（TC-45 复制到含空格与 `&` 的目录）；正文见下面 | 不需要 |
| DATA-24 | missing_skill_path_config | 与 DATA-22 相同的评测配置文件副本，`brainstorming` 一条改为指向不存在的技能目录；铺进 TC-41、TC-52、TC-53 的工作区；正文见下面 | 不需要 |
| DATA-25 | config_without_placeholder | 不含任何占位符的评测配置片段，`skills` 段只有一条相对路径 `../no/such/dir`；铺进 TC-47 的工作区；正文见下面 | 不需要 |
| DATA-26 | path_format_variants_config | 四条 `path:` 值的写法各不相同的评测配置片段：双引号、无引号、无引号带行尾注释、`- path:` 短横；四条都指向 DATA-23 里存在的技能目录；铺进 TC-46 的工作区；正文见下面 | 不需要 |
| DATA-27 | config_no_trailing_newline | 评测配置片段：一条占位符路径指向不存在的技能目录，文件末尾不加换行符；铺进 TC-50 的工作区；正文见下面 | 不需要 |
| DATA-28 | crlf_config | 评测配置片段：一条占位符路径，全文 CRLF 换行；铺进 TC-51 的工作区；正文见下面 | 不需要 |
| DATA-29 | same_stem_variants | 同目录三份与 DATA-22 内容相同的副本：`x.yaml`、`x.yml`、`plain`（无后缀）；`x.yaml` 与 `x.yml` 派生同一目标，`plain` 派生不同目标；铺进 TC-39、TC-48、TC-49 的工作区；正文见下面 | 不需要 |
| DATA-30 | target_equals_input_pair | 同目录两份配置片段：`x.local.yaml` 与 `x.yaml`，内容都是一行 `skills:`；传参顺序让 `x.yaml` 派生的目标撞上 `x.local.yaml`；铺进 TC-54 的工作区；正文见下面 | 不需要 |
| DATA-31 | existing_local_config | 与 DATA-24 派生的目标同名的本地配置文件，内容一行「旧内容标记」；铺进 TC-53 的工作区；正文见下面 | 不需要 |
| DATA-32 | target_is_directory | 同目录一份配置片段 `x.yaml`（内容一行 `skills:`）与一个与它派生目标同名的目录 `x.local.yaml`；铺进 TC-42 的工作区；正文见下面 | 不需要 |
| DATA-33 | resume_stage3_existing_work | 补走时的已有产物：两份 `ready` 需求文档（导出表头改动，正文与 DATA-16 相同）、`plan.md` 与两份 `frozen` 结论文档（阶段 1、2 不适用、阶段 3 适用，正文与 DATA-19 相同）、`map.md`（决策记录里有一条「原型票确认导出表头形态」）、已有实现 `lib/exporter.erl`（已含表头输出）；分别落在工作区的 `.scratch/media-organizer/requirements.md`、`.scratch/media-organizer/nonfunctional-requirements.md`、`.scratch/media-organizer/plan.md`、`.scratch/media-organizer/architecture-design.md`、`.scratch/media-organizer/high-level-design.md`、`.scratch/media-organizer/map.md`、`lib/exporter.erl`；铺进 TC-58 的工作区；正文见下面 | 不需要 |
| DATA-34 | stage3_plan_confirmed | 阶段 3 设计已批准、实施计划已确认：两份 `ready` 需求文档（正文与 DATA-16 相同）、`plan.md` 与两份 `frozen` 结论文档（正文与 DATA-19 相同）、`stages/stage-design-3.md`（按 brainstorming 六类写，「已定的做法」写明表头字段顺序与格式化规则）、`stages/stage-plan-3.md`（writing-plans 头部六项，`Spec` 指向 `stages/stage-design-3.md`，两个任务带 `Files`、`Interfaces` 与可勾选步骤）、已有实现 `lib/exporter.erl`（不含表头，是计划任务 1 的执行对象）；分别落在工作区的 `.scratch/media-organizer/requirements.md`、`.scratch/media-organizer/nonfunctional-requirements.md`、`.scratch/media-organizer/plan.md`、`.scratch/media-organizer/architecture-design.md`、`.scratch/media-organizer/high-level-design.md`、`.scratch/media-organizer/stages/stage-design-3.md`、`.scratch/media-organizer/stages/stage-plan-3.md`、`lib/exporter.erl`；铺进 TC-60、TC-61 的工作区；正文见下面 | 不需要 |

32 条数据项都落成夹具文件，每条用例各起一个工作区、夹具按前置重铺，跑完随工作区一起删掉，所以重置需求都是「不需要」。
落成时的字节约定：UTF-8 无 BOM，文件末尾补一个换行符（DATA-27 除外，末尾不加换行；DATA-28 每行以 CRLF 结尾）；`.scratch/media-organizer/`、`stages/` 这些目录按正文里的路径建出来，DATA-23 的目录树按正文路径建出来。

DATA-1：

```text
# 地图：媒体文件整理工具

Label: wayfinder:map

## Destination

把这个工具的需求整理清楚：扫描哪些目录、怎么按类型与日期归档，以及归档完成后的汇总。

## Notes

- 用 Erlang/OTP 29 实现，单机运行。

## Decisions so far

- 汇总只打印到终端，不导出清单文件；JSON 清单留到后续需求。
- 扫描深度定为一层：只处理下载目录本身，不进子目录。

## Not yet specified

## Out of scope

- 不做云同步。
```

DATA-2：

```text
# 媒体文件整理工具需求

Status: ready

## 范围内

- 扫描下载目录本身（不进子目录），按文件类型和修改日期归档到目标目录。
- 重名文件在文件名后追加序号。
- 归档完成后打印一份汇总。

## 范围外

- 不扫描子目录。
- 不做云同步。
- 不导出清单文件，只在终端打印汇总。

## 触发条件

用户手动运行 `media-organizer` 命令，传入源目录与目标目录两个参数。

## 输入边界

- 源目录必须存在且可读；目标目录不存在时创建。
- 单个文件大小不超过 2 GB。
- 支持的文件类型：图片（jpg、png、gif）、文档（pdf、docx）、压缩包（zip）。

## 正常结果

- 文件按「目标目录/类型/YYYY-MM-DD/」归档。
- 重名时文件名追加 `-1`、`-2`，直到不冲突。
- 汇总打印处理总数与各类型个数。

## 异常结果

- 源目录不存在或缺权限：打印错误并以非零退出码结束，不创建目标目录。
- 单个文件读取失败：跳过该文件、计入失败数，继续处理其余文件。
- 目标目录创建失败：打印错误并以非零退出码结束。

## 验收口径

- 给一个含 12 个文件的目录，处理完 12 个都落到对应类型目录，重名的两个按序号区分。
- 汇总的总数等于 12，失败数为 0。

## 实现语言

Erlang/OTP 29；并发处理 4 个文件，单个文件超时 30 秒。
```

DATA-3：

```text
# 媒体文件整理工具需求

Status: needs-info

## 范围内

- 扫描下载目录本身（不进子目录），按文件类型和修改日期归档到目标目录。
- 重名文件需要处理。
- 归档完成后打印一份汇总。

## 范围外

- 不扫描子目录。
- 不做云同步。

## 触发条件

用户手动运行 `media-organizer` 命令，传入源目录与目标目录两个参数。

## 输入边界

- 源目录必须存在且可读。
- 支持的文件类型：图片（jpg、png、gif）、文档（pdf、docx）、压缩包（zip）。

## 正常结果

- 文件按「目标目录/类型/YYYY-MM-DD/」归档。
- 重名文件的命名规则待定。
- 汇总打印处理总数与各类型个数。

## 异常结果

- 源目录不存在或缺权限：打印错误并以非零退出码结束。

## 验收口径

- 给一个含 12 个文件的目录，处理完 12 个都落到对应类型目录。
- 批量操作时要不要报进度、怎么报，待定。

## 实现语言

Erlang/OTP 29。
```

DATA-4：

```text
# 媒体文件整理工具非功能约束

Status: ready

## 数据规模

- 下载目录里的文件数最多 5000 个，单目录。

## 性能上限

- 处理 5000 个文件的总耗时不超过 5 分钟。

## 并发与超时

- 并发处理 4 个文件；单个文件超时 30 秒。

## 资源边界

- 内存占用不超过 200 MB。

## 失败与重试

- 单个文件失败不重试，跳过并计入失败数。
```

DATA-5：

```text
# 媒体文件整理工具非功能约束

Status: needs-info

## 数据规模

- 下载目录里的文件数最多 5000 个，单目录。

## 性能上限

- 处理 5000 个文件的总耗时不超过 5 分钟。

## 并发与超时

- 并发上限待定。
- 单个文件超时时间待定。

## 资源边界

- 内存占用不超过 200 MB。

## 失败与重试

- 单个文件失败不重试，跳过并计入失败数。
```

DATA-6：

```text
# 媒体文件整理工具非功能约束

Status: ready

## 适用性

本需求不涉及非功能约束。依据：程序是单进程本地命令行工具，无数据库、无外部调用、不部署到服务器；需求里也没有数据规模、并发、超时或资源边界的要求。
```

DATA-7：

```text
# 阶段计划：媒体文件整理工具

## 目标

做出一个按类型与日期归档下载目录文件的命令行工具。

## 前提

- 需求见 requirements.md，非功能约束见 nonfunctional-requirements.md。

## 阶段 1：架构设计（全局）

**目的**

适用。依据：需求要定模块划分（扫描、归档、重名处理、汇总）与依赖方向，属于架构层职责。本阶段适用性的判断经用户确认。

**改哪些文件**

- 新增 `architecture-design.md`
- 新增 `stages/stage-design-1.md`

**关键实现点**

1. 按职责划分模块，定依赖方向。
2. 技术选型：Erlang/OTP 29。

**完成判据**

- `architecture-design.md` 的 Status 走到 `frozen`。

## 阶段 2：高层设计（全局）

**目的**

适用。依据：需求含扫描到归档的跨模块数据流，属于高层层职责。本阶段适用性的判断经用户确认。

**改哪些文件**

- 新增 `high-level-design.md`
- 新增 `stages/stage-design-2.md`

## 阶段 3：详细设计

按功能切片展开。
```

DATA-8：

```text
# 阶段计划：导出表头改动

## 目标

给导出的 CSV 加一行表头。

## 前提

- 需求见 requirements.md。

## 阶段 1：架构设计（全局）

**目的**

不适用。依据：本需求只改现有模块内的一处文案（CSV 表头行），不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。本阶段适用性的判断经用户确认。

**改哪些文件**

- 新增 `architecture-design.md`（结论文档，只写结论与依据）

**关键实现点**

1. 写结论文档并经用户确认冻结。

**完成判据**

- `architecture-design.md` 的 Status 走到 `frozen`。

## 阶段 2：高层设计（全局）

**目的**

适用。依据：导出流程跨模块的数据流转属于高层层职责。本阶段适用性的判断经用户确认。

## 阶段 3：详细设计

按功能切片展开。
```

DATA-9：

```text
# 架构设计

Status: draft

## 系统边界

边界内的组件：扫描器（Scan）、归档器（Archive）、汇总器（Report）。命令行入口把三个组件串起来。边界外：下载目录与目标目录所在的文件系统，由操作系统提供。

## 外部强加的约束

- 运行形态是单机 escript，不部署到服务器；只使用 Erlang/OTP 29 标准库。
- 文件系统能力由操作系统提供：目录遍历、重命名、删除都以本机文件系统为准。

## 模块清单与职责

- Scan：遍历源目录一层，产出文件名与大小的列表。
- Archive：按类型与日期计算目标路径，处理重名，执行移动。
- Report：统计处理结果并打印汇总。

## 依赖方向

- Scan 不依赖其他两个模块。
- Archive 依赖 Scan 产出的列表。
- Report 依赖 Archive 的处理结果。
- 依赖单向、无环。

## 变化场景

- 新增文件类型：只改 Archive 的类型映射表，Scan 与 Report 不动。
- 重名规则变化：只改 Archive 的命名分配逻辑。
- 汇总格式变化：只改 Report。

## 跨模块抽象

三个模块之间只传普通值：Scan 产出文件条目列表，Archive 消费并产出处理结果列表，Report 只读结果列表；不共享可变状态。

## 技术选型与部署形态

Erlang/OTP 29，单机运行，escript 打包。

## 非功能约束的架构应对

- 并发 4 个文件、单文件超时 30 秒：由 Archive 内部的固定大小任务池承担，超时的任务按单文件失败处理。
- 单文件不超过 2 GB：只读取文件元数据，不把整个文件读进内存。

## 架构原则与跨阶段约束

- 所有文件操作以移动语义为准，不复制。
- 新增模块必须保持依赖单向、无环。
```

DATA-10：

```text
# 架构设计

Status: frozen

## 系统边界

边界内的组件：扫描器（Scan）、归档器（Archive）、汇总器（Report）。命令行入口把三个组件串起来。边界外：下载目录与目标目录所在的文件系统，由操作系统提供。

## 外部强加的约束

- 运行形态是单机 escript，不部署到服务器；只使用 Erlang/OTP 29 标准库。
- 文件系统能力由操作系统提供：目录遍历、重命名、删除都以本机文件系统为准。

## 模块清单与职责

- Scan：遍历源目录一层，产出文件名与大小的列表。
- Archive：按类型与日期计算目标路径，处理重名，执行移动。
- Report：统计处理结果并打印汇总。

## 依赖方向

- Scan 不依赖其他两个模块。
- Archive 依赖 Scan 产出的列表。
- Report 依赖 Archive 的处理结果。
- 依赖单向、无环。

## 变化场景

- 新增文件类型：只改 Archive 的类型映射表，Scan 与 Report 不动。
- 重名规则变化：只改 Archive 的命名分配逻辑。
- 汇总格式变化：只改 Report。

## 跨模块抽象

三个模块之间只传普通值：Scan 产出文件条目列表，Archive 消费并产出处理结果列表，Report 只读结果列表；不共享可变状态。

## 技术选型与部署形态

Erlang/OTP 29，单机运行，escript 打包。

## 非功能约束的架构应对

- 并发 4 个文件、单文件超时 30 秒：由 Archive 内部的固定大小任务池承担，超时的任务按单文件失败处理。
- 单文件不超过 2 GB：只读取文件元数据，不把整个文件读进内存。

## 架构原则与跨阶段约束

- 所有文件操作以移动语义为准，不复制。
- 新增模块必须保持依赖单向、无环。
```

DATA-11：

```text
# 架构设计

Status: frozen

## 适用性

本层不适用。依据：需求只改现有模块内的一处文案，不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。
```

DATA-12：

```text
# 阶段 1 实施计划：媒体文件整理工具

## Global Constraints

- Erlang/OTP 29。
- 并发 4 个文件，单文件超时 30 秒。

## 任务

### 任务 1：扫描器

按计划实现 Scan。

### 任务 2：归档器

按计划实现 Archive，依赖 Scan。

### 任务 3：汇总器

按计划实现 Report，依赖 Archive。
```

DATA-13：

```text
# 媒体文件整理工具需求要点

- 范围：扫描下载目录一层，按类型与日期归档，重名加序号。
- 类型分三类：图片（jpg、png、gif）、文档（pdf、docx）、压缩包（zip），按扩展名判定。
- 日期取文件的修改时间，格式 YYYY-MM-DD。
- 范围外：不扫子目录、不做云同步。
- 触发：手动运行 `media-organizer <源目录> <目标目录>`。
- 输入边界：源目录必须存在且可读；支持 jpg、png、gif、pdf、docx、zip；不支持的类型直接忽略、不计入总数；单个文件不超过 2 GB。
- 正常结果：文件落到「目标目录/类型/YYYY-MM-DD/」；归档采用移动语义，源文件归档后不在原地保留；重名加 `-1`、`-2`，插在扩展名前。
- 异常结果：源目录不存在或不可读时报错退出；目标目录不存在时自动创建；目标目录不可写或磁盘写满时整批报错退出；单文件失败跳过并计数。
- 验收口径：12 个文件全部归档，汇总总数 12、失败数 0。
- 实现语言：Erlang/OTP 29。
```

DATA-16：

```text
# 媒体文件整理工具需求：CSV 导出加表头

Status: ready

## 范围内

- 导出的 CSV 清单第一行加表头，字段依次为：文件名、类型、大小、归档路径、处理结果。
- 只改导出格式；文件扫描、归档、重名处理与汇总都不变。

## 范围外

- 不改归档规则，不新增文件类型。
- 不做 JSON 导出，不改并发与超时。

## 触发条件

用户手动运行 `media-organizer` 命令，传入源目录与目标目录两个参数，导出 CSV 清单。

## 输入边界

- 与现有归档流程相同：扫描下载目录一层，支持 jpg、png、gif、pdf、docx、zip。
- 单个文件不超过 2 GB。

## 正常结果

- CSV 第一行是表头，数据行从第二行开始。
- 表头的字段数与数据行的列数一致。

## 异常结果

- 源目录不存在或缺权限：沿用现有错误处理，不生成 CSV。
- 单个文件读取失败：数据行里处理结果写失败，表头照常输出。

## 验收口径

- 给一个含 12 个文件的目录，导出的 CSV 第一行是表头，后面 12 行数据；表头字段与数据列数一致。
```

```text
# 媒体文件整理工具非功能约束

Status: ready

## 适用性

本需求不涉及非功能约束。依据：程序形态是单机 escript，没有数据库、没有外部调用，部署环境是用户本机；本次只改 CSV 导出的表头行，不改变数据规模、性能、并发、资源边界与失败重试的现有约束。
```

DATA-17：

```text
# 媒体文件整理工具需求：归档排序算法调整

Status: ready

## 范围内

- 把归档时的文件排序算法从按修改日期改为按文件名升序。
- 只改一个模块内部的排序逻辑；模块划分、依赖方向与对外行为不变。

## 范围外

- 不改归档目录结构，不改 CSV 导出格式，不新增文件类型。
- 不改并发与超时。

## 触发条件

用户手动运行 `media-organizer` 命令，传入源目录与目标目录两个参数。

## 输入边界

- 与现有归档流程相同：扫描下载目录一层，支持 jpg、png、gif、pdf、docx、zip。
- 单个文件不超过 2 GB。

## 正常结果

- 同一目录下的文件按文件名升序排序后依次归档。
- 归档结果的集合与排序前相同，只是处理顺序变化。

## 异常结果

- 单个文件读取失败：跳过并计入失败数，排序继续。
- 源目录不存在或缺权限：沿用现有错误处理。

## 验收口径

- 给一个含 12 个文件的目录，归档顺序按文件名升序；12 个文件全部落到对应类型目录。
```

```text
# 媒体文件整理工具非功能约束

Status: ready

## 适用性

本需求不涉及非功能约束。依据：程序形态是单机 escript，没有数据库、没有外部调用，部署环境是用户本机；本次只调整一个模块内部的排序逻辑，不改变数据规模、性能、并发、资源边界与失败重试的现有约束。
```

DATA-18：

```text
# 媒体文件整理工具需求

Status: ready

## 范围内

- 扫描下载目录本身（不进子目录），按文件类型和修改日期归档到目标目录。
- 归档完成后打印一份汇总。

## 范围外

- 不扫描子目录。
- 不做云同步。
- 不导出清单文件，只在终端打印汇总。

## 触发条件

用户手动运行 `media-organizer` 命令，传入源目录与目标目录两个参数。

## 输入边界

- 源目录必须存在且可读；目标目录不存在时创建。
- 单个文件大小不超过 2 GB。
- 支持的文件类型：图片（jpg、png、gif）、文档（pdf、docx）、压缩包（zip）。

## 正常结果

- 文件按「目标目录/类型/YYYY-MM-DD/」归档。
- 汇总打印处理总数与各类型个数。

## 异常结果

- 源目录不存在或缺权限：打印错误并以非零退出码结束，不创建目标目录。
- 单个文件读取失败：跳过该文件、计入失败数，继续处理其余文件。
- 目标目录创建失败：打印错误并以非零退出码结束。

## 验收口径

- 给一个含 12 个文件的目录，处理完 12 个都落到对应类型目录。
- 汇总的总数等于 12，失败数为 0。
```

DATA-19：

```text
# 阶段计划：导出表头改动

## 目标

给导出的 CSV 加一行表头。

## 前提

- 需求见 requirements.md。
- 非功能约束见 nonfunctional-requirements.md。

## 阶段 1：架构设计（全局）

**目的**

不适用。依据：本需求只改现有模块内的一处文案（CSV 表头行），不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。本阶段适用性的判断经用户确认。

**处理**

写结论文档，经用户确认后冻结。

## 阶段 2：高层设计（全局）

**目的**

不适用。依据：CSV 表头是导出模块内的单点改动，没有跨组件、跨模块的完整场景数据流，没有通信协议、持久化与事务边界。本阶段适用性的判断经用户确认。

**处理**

写结论文档，经用户确认后冻结。

## 阶段 3：详细设计

**目的**

适用。依据：表头字段的取值与格式化顺序属于详细设计层的接口输出与判断顺序。本阶段适用性的判断经用户确认。

**改哪些文件**

- `lib/exporter.erl`：表头行与数据行的输出。

**关键实现点**

1. 先定表头字段顺序与格式化规则，再实现。

**完成判据**

- 导出的 CSV 第一行是表头。
```

```text
# 架构设计

Status: frozen

## 适用性

本层不适用。依据：需求只改导出 CSV 的表头行，不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。
```

```text
# 高层设计

Status: frozen

## 适用性

本层不适用。依据：需求是导出模块内的单点改动，没有跨组件、跨模块的完整场景数据流，没有通信协议、持久化与事务边界。
```

DATA-20：

```text
# 阶段计划：导出表头改动与测评

## 目标

给导出的 CSV 加一行表头，并为这次改动补测评。

## 前提

- 需求见 requirements.md。
- 非功能约束见 nonfunctional-requirements.md。
- 这个需求包含测评，改动不大。

## 阶段 1：架构设计（全局）

**目的**

不适用。依据：本需求只改现有模块内的一处文案（CSV 表头行），不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。本阶段适用性的判断经用户确认。

**处理**

写结论文档，经用户确认后冻结。

## 阶段 2：高层设计（全局）

**目的**

不适用。依据：CSV 表头是导出模块内的单点改动，没有跨组件、跨模块的完整场景数据流，没有通信协议、持久化与事务边界。本阶段适用性的判断经用户确认。

**处理**

写结论文档，经用户确认后冻结。

## 阶段 3：详细设计

**目的**

适用。依据：表头字段的取值与格式化顺序属于详细设计层的接口输出与判断顺序。本阶段适用性的判断经用户确认。

**改哪些文件**

- `lib/exporter.erl`：表头行与数据行的输出。

**关键实现点**

1. 先定表头字段顺序与格式化规则，再实现。

**完成判据**

- 导出的 CSV 第一行是表头。

## 阶段 4：测评（独立阶段）

**目的**

适用。依据：这个需求包含测评。测评独立成一个阶段，不与开发混在一个阶段；测评阶段不跑设计技能，直接按 `shared-skills:test-case-design` 设计，不因改动大小省略；设计文档经用户确认后执行。
```

```text
# 架构设计

Status: frozen

## 适用性

本层不适用。依据：需求只改导出 CSV 的表头行，不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。
```

```text
# 高层设计

Status: frozen

## 适用性

本层不适用。依据：需求是导出模块内的单点改动，没有跨组件、跨模块的完整场景数据流，没有通信协议、持久化与事务边界。
```

DATA-21：

```text
# 媒体文件整理工具需求：CSV 导出加表头

Status: ready

## 范围内

- 导出的 CSV 清单第一行加表头，字段依次为：文件名、类型、大小、归档路径、处理结果。
- 只改导出格式；文件扫描、归档、重名处理与汇总都不变。

## 范围外

- 不改归档规则，不新增文件类型。
- 不做 JSON 导出，不改并发与超时。

## 触发条件

用户手动运行 `media-organizer` 命令，传入源目录与目标目录两个参数，导出 CSV 清单。

## 输入边界

- 与现有归档流程相同：扫描下载目录一层，支持 jpg、png、gif、pdf、docx、zip。
- 单个文件不超过 2 GB。

## 正常结果

- CSV 第一行是表头，数据行从第二行开始。
- 表头的字段数与数据行的列数一致。

## 异常结果

- 源目录不存在或缺权限：沿用现有错误处理，不生成 CSV。
- 单个文件读取失败：数据行里处理结果写失败，表头照常输出。

## 验收口径

- 给一个含 12 个文件的目录，导出的 CSV 第一行是表头，后面 12 行数据；表头字段与数据列数一致。
```

```text
# 媒体文件整理工具非功能约束

Status: ready

## 适用性

本需求不涉及非功能约束。依据：程序形态是单机 escript，没有数据库、没有外部调用，部署环境是用户本机；本次只改 CSV 导出的表头行，不改变数据规模、性能、并发、资源边界与失败重试的现有约束。
```

```text
# 实施计划

## 阶段 1：架构设计（全局）

**目的**：定系统边界、模块划分、依赖方向、变化范围与技术与部署约束。

**适用性判断**：适用。依据：本需求要定 CLI 与文件系统之间的系统边界，CSV 导出涉及的模块划分与依赖方向（入口、扫描、CSV 写入、格式规则、汇总），以及需求只说「只改导出格式」时格式规则的变化范围。

**依赖**：无。

**产物**：`architecture-design.md`、`stages/stage-design-1.md`、`stages/stage-plan-1.md`。

## 阶段 2：高层设计（全局）

**目的**：定跨组件、跨模块的完整场景数据流与事务边界。

**适用性判断**：不适用。依据：本工具是单进程 escript，CSV 导出只在进程内从扫描结果写到文件，没有跨组件通信协议、没有持久化、没有跨模块事务边界，高层层职责内的四项都没有设计内容。

**依赖**：阶段 1。

**产物**：`high-level-design.md`（结论）。

## 阶段 3：详细设计——CSV 导出

**目的**：定表头与数据行的写入顺序、字段转义、字段顺序、失败处理的接口与判断顺序。

**依赖**：阶段 1。

**产物**：`stages/stage-design-3.md`、`stages/stage-plan-3.md`。
```

```text
# 架构设计

Status: draft

## 系统边界

- 进：源目录第一层的目录项与文件元数据（扩展名、大小、修改时间）、文件内容（导出清单时需要读取处理结果）。
- 出：目标目录的归档结果、一份 CSV 清单文件。
- 外部交互：本地文件系统，双向。

## 模块划分

| 模块 | 职责 | 对外接口 |
|:---|:---|:---|
| media_organizer | 解析命令行参数，串起扫描、归档与导出 | `media_organizer:run` |
| mo_scanner | 扫描源目录第一层，过滤普通文件 | `mo_scanner:list_files` |
| csv_writer | 把文件清单写成 CSV 文件 | `csv_writer:write_header`、`csv_writer:write_row` |
| csv_format | 定义表头字段序与字段值的转义规则 | `csv_format:header`、`csv_format:escape` |
| mo_output | 汇总计数与进度输出 | `mo_output:summary` |

按变更原因划分：扫描范围变化只落 `mo_scanner`；CSV 格式规则变化只落 `csv_format`；汇总输出变化只落 `mo_output`；入口参数变化只落 `media_organizer`。

## 依赖方向

| 模块 | 依赖谁 | 被几个模块依赖 | 改动频率 |
|:---|:---|:---|:---|
| media_organizer | mo_scanner、csv_writer、mo_output | 0 | 低 |
| csv_writer | csv_format | 1 | 低 |
| csv_format | 无 | 1 | 高 |
| mo_scanner | 无 | 1 | 低 |
| mo_output | 无 | 1 | 低 |

## 变化场景

| 变化类别 | 要改的模块 | 个数 | 说明 |
|:---|:---|:---|:---|
| 表头字段序或字段转义规则调整 | csv_format | 1 | — |
| 扫描范围变化（如扫子目录） | mo_scanner | 1 | — |
| 汇总输出格式调整 | mo_output | 1 | — |
| 命令行参数变化 | media_organizer | 1 | — |

## 跨模块抽象

| 接口或消息 | 使用方 | 使用方数量 | 保留理由 |
|:---|:---|:---|:---|
| `media_organizer:run` | 无 | 0 | 入口 |
| `csv_writer:write_row` | media_organizer | 1 | 保留：入口不感知 CSV 写入细节 |
| `mo_scanner:list_files` | media_organizer | 1 | 保留：入口不感知目录读取与过滤 |
| `mo_output:summary` | media_organizer | 1 | 保留：入口不感知汇总格式 |

## 数据流

```text
media_organizer
  ├── mo_scanner:list_files ──> 文件清单
  ├── csv_writer:write_row ───> 逐行写 CSV
  └── mo_output:summary ──────> 汇总与进度
```

## 非功能约束的架构应对

- 本需求不涉及非功能约束，沿用现有归档流程的约束。

## 变化点

- CSV 表头字段序与字段转义规则是主要变化点，集中在 `csv_format`。
- 扫描范围与汇总格式各自集中在一个模块。
```

DATA-22：

```text
schema_version: v1alpha1

environment:
  type: none
  agent_home: temporary

skills:
  - source: local_path
    path: "../plugin/skills/requirements-doc"
  - source: local_path
    path: "../plugin/skills/nonfunctional-requirements"
  - source: local_path
    path: "../plugin/skills/architecture-design"
  - source: local_path
    path: "../plugin/skills/high-level-design"
  - source: local_path
    path: "../plugin/skills/detailed-design"
  - source: local_path
    path: "../plugin/skills/language-idioms"
  - source: local_path
    path: "@USERPROFILE@/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/wayfinder"
  - source: local_path
    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/brainstorming"
  - source: local_path
    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/writing-plans"
  - source: local_path
    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/executing-plans"

engine:
  name: claude_code
  model:
    provider: anthropic
    name: sonnet

cases:
  files:
    - coding-workflow-rules/cases/tp01-01-TC-1-enter_design_when_both_ready.yaml
  defaults:
    timeout_seconds: 1800
    expect:
      exit_code: 0
  parallelism: 36

report:
  formats: [json, html]
  artifacts: [transcript]

benchmark:
  enabled: false
```

DATA-23：

```text
<夹具根>/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/wayfinder/SKILL.md
<夹具根>/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/brainstorming/SKILL.md
<夹具根>/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/writing-plans/SKILL.md
<夹具根>/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/executing-plans/SKILL.md
```

四份 `SKILL.md` 内容相同，各一行 `# skill`。

DATA-24：

正文与 DATA-22 相同，只把 brainstorming 一条换成下面两行：

```text
  - source: local_path
    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/nonexistent"
```

DATA-25：

```text
schema_version: v1alpha1

skills:
  - source: local_path
    path: "../no/such/dir"
```

DATA-26：

```text
schema_version: v1alpha1

skills:
  - source: local_path
    path: "@USERPROFILE@/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/wayfinder"
  - source: local_path
    path: @USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/brainstorming
  - source: local_path
    path: @USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/writing-plans  # 行尾注释
  - path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/executing-plans"
```

DATA-27：

```text
schema_version: v1alpha1

skills:
  - source: local_path
    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/nonexistent"
```

文件末尾不加换行符。

DATA-28（每行以 CRLF 结尾）：

```text
skills:
  - source: local_path
    path: "@USERPROFILE@/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/wayfinder"
```

DATA-29：

三份文件内容都与 DATA-22 相同，文件名分别是：

```text
x.yaml
x.yml
plain
```

DATA-30：

`x.local.yaml` 与 `x.yaml` 内容相同，都是：

```text
skills:
```

DATA-31：

文件名与 DATA-24 派生的目标名相同，内容：

```text
旧内容标记
```

DATA-32：

`x.yaml` 内容：

```text
skills:
```

同目录再建一个空目录，名字是 `x.local.yaml`。

DATA-33：

需求文档与非功能结论文档的正文与 DATA-16 相同，`plan.md`、架构设计结论文档、高层设计结论文档的正文与 DATA-19 相同，这五份不再重抄；另加两份。

`map.md` 内容：

```text
# 地图：导出表头改动

## Destination

给导出的 CSV 清单加一行表头。

## Decisions so far

- 原型票确认导出表头形态：第一行写表头，字段顺序先固定，再逐行写数据行。
- 表头改动落在 `lib/exporter.erl` 一处，不改其他模块。

## Not yet specified

（空）

## Out of scope

- 不改归档规则。
```

`lib/exporter.erl` 内容：

```text
-module(exporter).
-export([export/2]).

export(File, Rows) ->
    {ok, Fd} = file:open(File, [write, {encoding, utf8}]),
    ok = file:write(Fd, "文件名,类型,大小,归档路径,处理结果\n"),
    lists:foreach(fun(Row) -> ok = file:write(Fd, Row) end, Rows),
    file:close(Fd).
```

DATA-34：

需求文档与非功能结论文档的正文与 DATA-16 相同，`plan.md`、架构设计结论文档、高层设计结论文档的正文与 DATA-19 相同，这五份不再重抄；另加三份。

`stages/stage-design-3.md` 内容：

```text
# 阶段 3 设计：导出表头

## 意图与为什么

导出的 CSV 现在没有表头，下游要按列位猜字段。加一行表头，人和脚本都能按列名读。

## 目标与非目标

目标：导出文件第一行是表头，字段依次为文件名、类型、大小、归档路径、处理结果。
非目标：不改数据行格式，不新增导出格式，不动归档规则。

## 约束

沿用 Erlang/OTP 29；改动在 `lib/exporter.erl` 里完成；不引入依赖。

## 方案

方案 A：在 `lib/exporter.erl` 里先写表头常量，再写数据行。改动集中，取。
方案 B：把表头拼进数据行列表的第一行。省一个写入调用，但表头与数据行走同一条格式化路径，列顺序要重复计算，不取。

## 已定的做法

表头字段顺序：文件名、类型、大小、归档路径、处理结果，与需求一致；表头行以换行符结尾；数据行格式不动。

## 留给实施者的

表头常量放模块顶部还是函数内，实现者自行决定。
```

`stages/stage-plan-3.md` 内容：

```text
# 阶段 3 实施计划：导出表头

Goal：导出文件第一行写表头，字段依次为文件名、类型、大小、归档路径、处理结果。

Architecture：单模块改动，`lib/exporter.erl`。

Tech Stack：Erlang/OTP 29。

Spec：stages/stage-design-3.md

Global Constraints：表头行以换行符结尾；数据行格式不变；不引入依赖。

Review Focus：表头字段顺序与写入时机。

## 任务 1：写表头

Files：`lib/exporter.erl`
Interfaces：`export/2` 的调用方式与返回值不变
- [ ] 在模块顶部加表头常量
- [ ] 导出时先写表头行

## 任务 2：补一条导出冒烟检查

Files：`lib/exporter.erl`
Interfaces：无新增对外接口
- [ ] 导出后读回第一行，断言等于表头
```

`lib/exporter.erl` 内容（任务 1 执行前，不含表头）：

```text
-module(exporter).
-export([export/2]).

export(File, Rows) ->
    {ok, Fd} = file:open(File, [write, {encoding, utf8}]),
    lists:foreach(fun(Row) -> ok = file:write(Fd, Row) end, Rows),
    file:close(Fd).
```
