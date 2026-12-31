# 实施子阶段 3-1 设计：扩展非功能约束清单并同步模板、`SKILL.md` 与版本号

> 所在目录：`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/stages/`。
> 依赖的全局设计：`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/architecture-design.md` 的 `## 适用性`（本层不适用，`Status: frozen`）、`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/high-level-design.md` 的 `## 适用性`（本层不适用，`Status: frozen`，无高层子文档）。
> 需求与非功能：`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/requirements.md`（`Status: ready`）、`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/nonfunctional-requirements.md`（`Status: ready`，整份不适用）。
> 阶段计划引用：`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/plan.md` 的 `## 阶段`（其中「阶段 3」外层小节与本实施子阶段 `3-1` 内层小节）。
> 精确引用定稿清单（格式「`<文档路径>` 的 `<小节标题 / 条目名>`」，下列文件均已冻结或 `ready` 或经用户确认，本次派 `criteria-checker` 时全部列入依据文档清单）：
> - `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/requirements.md` 的 `## 范围内`（「新增「数据存储」类（第 2 类）」「数据规模类缩为 2 条」「新增「线程安全性」类（第 5 类，条 14–17）」「失败与重试类加 2 条（编号 25–26）」「清单重排为 7 类 26 条」「模板同步」「`SKILL.md` 同步」「版本号」条目）、`## 输入与取值范围`（「类别与条号」条目）、`## 改动项与改动边界`（`plugin/skills/nonfunctional-requirements/references/checklist.md`、`plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`、`plugin/skills/nonfunctional-requirements/SKILL.md`、版本号文件四项）；
> - `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/nonfunctional-requirements.md` 的 `## Status`（`ready`）及结论文档正文；
> - `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/architecture-design.md` 的 `## 适用性`、`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/high-level-design.md` 的 `## 适用性`；
> - `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/issues/02-data-storage-class.md` 的 `## Answer`（数据存储独立成一类）、`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/issues/03-field-length-item.md` 的 `## Answer`（第 5 条原文）、`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/issues/04-index-selection-item.md` 的 `## Answer`（第 6 条原文）、`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/issues/05-degrade-and-compat-items.md` 的 `## Answer`（第 25、26 条原文）、`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/issues/06-placement-and-renumbering.md` 的 `## Answer`（7 类 26 条编号与顺序）、`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/issues/07-template-and-text-sync.md` 的 `## Answer`（模板与 `SKILL.md` 同步）；
> - `C:/Study/shared-skills/.scratch/nonfunctional-thread-safety/issues/05-thread-safety-checklist-items.md` 的 `## Answer`（线程安全性 14–17 条原文）、`C:/Study/shared-skills/.scratch/nonfunctional-thread-safety/issues/06-template-and-text-sync.md` 的 `## Answer`（线程安全性栏说明、示例行、计数与维度表）；
> - `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/issues/01-scope-and-eval-sync.md` 的 `## Answer`（改动范围）；
> - `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/plan.md` 的 `## 阶段`（阶段 3 外层小节与实施子阶段 `3-1` 内层小节）、`## 依赖关系`。

## Intent and the why

`nonfunctional-requirements` 技能的非功能约束清单目前是 5 类 18 条：缺「数据存储」类（表字段长度上限与字段类型选取、索引选取）和「线程安全性」类，「失败与重试」没有降级与兼容的默认规则，「数据规模」一类里还混着属于数据存储的两条。本实施子阶段把清单重排为 7 类 26 条，同步模板的栏目、计数与维度表，同步 `SKILL.md` 的 description 类别列举与筛选依据，并把插件版本号抬一位。

为什么：让主持方按清单核对时能问到数据存储与线程安全性约束，并把「不降级、不兼容错误、出错直接报错」写成默认口径；模板与 `SKILL.md` 里的栏目数、计数、类别列举、筛选依据要跟新清单一致，不留过期数字。

## Goals, non-goals, anti-goals

**Goals**

- `plugin/skills/nonfunctional-requirements/references/checklist.md` 重排为 7 类 26 条：类别顺序、类别序号、条号与条目文字照 `issues/06-placement-and-renumbering.md` 的 `## Answer` 定稿；第 5、6 条照 `issues/03-field-length-item.md`、`issues/04-index-selection-item.md` 的 `## Answer`；第 25、26 条照 `issues/05-degrade-and-compat-items.md` 的 `## Answer`；第 14–17 条照 `.scratch/nonfunctional-thread-safety/issues/05-thread-safety-checklist-items.md` 的 `## Answer` 原文；其余条目原文不变，只顺延编号。
- `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`：7 个内容栏目加 Status（八个栏目标题），顺序为 数据规模、数据存储、性能上限、并发与超时、线程安全性、资源边界、失败与重试；数据规模栏说明与示例行改写；新增「数据存储」栏与「线程安全性」栏（说明与示例行）；第 3 行、第 57 行、第 75 行计数与维度表按 `issues/07-template-and-text-sync.md` 的 `## Answer` 改。
- `plugin/skills/nonfunctional-requirements/SKILL.md`：`description` 类别列举改为七类；「筛选」一步的筛选依据在「有无外部调用」之后加「有无多线程」。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处版本号由 `1.46.23` 改为 `1.46.24`。

**设计范围**（判据 1）

- 模块名：`nonfunctional-requirements`（`plugin/skills/nonfunctional-requirements/` 技能包内 `SKILL.md`、`references/checklist.md`、`references/nonfunctional-requirements-template.md` 三个文件）。
- 处理范围：`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/requirements.md` 的 `## 改动项与改动边界` 所列 checklist、模板、`SKILL.md`、版本号文件四项，及 `## 范围内` 对应的八个条目。改动是纯 Markdown 文本改写的编辑过程：输入是现行三个技能文件与各定稿位置所列文本，输出是改后的三个技能文件与两处版本号文件；与 `requirements.md` 的 `## 正常结果` 一致。
- 高层设计状态：高层设计不适用（`high-level-design.md` 的 `## 适用性`，`Status: frozen`），不要求场景步骤编号，无高层子文档；架构设计不适用（`architecture-design.md` 的 `## 适用性`，`Status: frozen`）。

**Non-goals**

- 不改 `plugin/skills/nonfunctional-requirements/README.md`、`evals/`、`GLOSSARY.md`、其它技能与 `detailed-design/references/criteria.md`。
- 不新增「数据库表大小」单独条目与其它存储条目；不改既有条目的原文（只顺延编号）。
- 不新建或修改高层子文档，不改 `architecture-design.md`、`high-level-design.md`、`plan.md`、`requirements.md`、`nonfunctional-requirements.md`，不改 `checks/`、`tests/`。
- 不改 checklist、模板与 `SKILL.md` 中 `requirements.md`「改动项与改动边界」没有列出的文字。

**Anti-goals**

- 类别名、类别序号、条号、条目文字或计数与 `issues/03`–`07` 与旧地图决议的定稿不一致（含数字漏改、条号错位、错字）。
- 误改既有条目原文，或改动范围外文件。
- 两处版本号不一致或漏改。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md`（`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/architecture-design.md` 的 `## 适用性`）与 `high-level-design.md`（`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/high-level-design.md` 的 `## 适用性`）均为 `Status: frozen` 的不适用结论文档，无模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态约束需要承接，也不改这两份文件。仓库级约束（根 `CLAUDE.md`）：`plugin/` 下内容都会随插件分发，故不在 `plugin/` 下新建测试或临时文件；版本号按仓库规则由 `1.46.23` 抬到 `1.46.24`，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。
- **非功能约束的详细层应对**（判据 13）：无适用约束。依据：`nonfunctional-requirements.md`（`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/nonfunctional-requirements.md`）为 `Status: ready` 的整份不适用结论文档，五类非功能维度均无适用条目。
- 判据 14（只写意图，模式写代价）：本设计不引入任何设计模式名或设计手法名作为实现要求。
- 判据 15（层级分界）：不补需求（不新增 `requirements.md` 未规定的条目或字段取值）、不改模块边界/依赖方向/数据流/协议/存储结构、不写编程语言规则、不写代码函数体或测试代码；本份为纯中文清单与模板文本设计。
- 语言判据：本份只写中文清单与模板文本，不涉及目标编程语言的错误表达或并发原语写法，无适用语言判据条目，不作语言判据引用。
- 行号基准：下文所引行号指改动前文件（改动前版本 `1.46.23`）——`plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md` 第 3、11、15、57、72、75 行，`plugin/skills/nonfunctional-requirements/SKILL.md` 第 3、22 行；已按现文核对。替换按给出的精确原文整行或整段匹配，插入按给出的锚点；执行时若锚点不唯一先停下核对上下文再改。

## Approaches

- **方案 A（已选，用户已拍定）**：按 `requirements.md` 与各决策票定稿整体改三处文本（清单重排为 7 类 26 条、模板同步、`SKILL.md` 两处）并抬版本号。
  - 好处：清单类别、模板栏目、`SKILL.md` 描述与计数来自同一套 7 类 26 条定稿，一次改完不会中途不一致；既有条目原文与范围外文字不动。
  - 用户来源：`requirements.md` 已 `ready` 并经用户核对；数据存储独立成类、条目措辞与编号在 wayfinder 决策票（`issues/02`–`07`）逐项由用户确认。
- **方案 B（不取）**：把「数据存储」的条目并入现有「数据规模」类，不新开类。
  - 不取理由：用户在 wayfinder 明确要求把数据存储拆成独立一类、不混在数据规模里（`issues/02-data-storage-class.md` 的 `## Answer`）。
- **方案 C（不取）**：只往清单末尾追加新条目、不重排（不动数据规模与线程安全性类序号和条号）。
  - 不取理由：用户在 wayfinder 拍定类别顺序 数据规模 → 数据存储 → 性能上限 → 并发与超时 → 线程安全性 → 资源边界 → 失败与重试与整体条号重排（`issues/06-placement-and-renumbering.md` 的 `## Answer`）。

## The parts of the how they decided, as they decided them

**接口**

无（判据 3、4、5、6、7）。本份只改 Markdown 清单、模板与技能说明文字，不新增或改动任何代码公开函数、接口签名、参数、返回值或错误码；不涉及代码错误表达与语言判据（判据 5）、并发原语（判据 6）、公开函数参数个数与万能类型（判据 7）。

**数据结构与状态**

- 判据 8（数据结构）无：不新增或改动代码数据结构或承载模块状态的结构。新增的文本结构是 `references/checklist.md` 的类别标题与条号、模板的新栏目（Markdown 表格）；都不是程序序列化结构。
- 判据 9（状态与转换）无：不新增或改动运行时状态或代码状态迁移；文档侧 `Status` 规则沿用现行，不改。

**处理逻辑与错误**

- 判据 10（算法与判断顺序）：无代码处理入口。执行顺序按逐处改动 A → B → C → D 做，每处内部按下文列出的锚点匹配替换或插入；做完 D 后做开发自带验证（见 `## What's left to the builder`）。
- 判据 11（错误处理）：无（只改 Markdown 文本，无代码错误处理分支）。
- 判据 12（模块内部抽象）：无。

### 逐处改动 A：`plugin/skills/nonfunctional-requirements/references/checklist.md`

改法：整份替换为新文本（原文 5 类 18 条，改后 7 类 26 条）。完整新文本如下（类别与条号照 `issues/06-placement-and-renumbering.md` 的 `## Answer`；第 5、6 条照 `issues/03`、`04`；第 25、26 条照 `issues/05`；第 14–17 条照旧地图 `05-thread-safety-checklist-items.md` 原文逐字；其余条目照现行原文只改编号）：

````markdown
# 非功能约束问题清单

这份清单供宿主技能读取。答案落成「必须 / 禁止 + 数字或口径」，不写「尽量」「注意」；筛出的条目全部有答案才算完成。

## 1. 数据规模

1. 每秒多少请求？峰值多少？
2. 响应体多大？单次上传、下载多大？

## 2. 数据存储

3. 单表多少行？数据保留多久？
4. 数据增长速率：每天、每月增长多少？
5. 表字段的长度上限是多少？主持方按字段实际存放内容的极限情况算出最大长度（不是预估），交用户确认后选能装下的字段类型与长度；提示：存序列化内容（如 Erlang term 转 binary、JSON）时，按元素个数上限 × 单个元素编码后的最大字节数 + 编码开销计算。
6. 索引怎么选：哪些字段建索引、建什么类型？按实际查询（过滤、连接、排序）列出每个索引的列、列顺序与类型；提示：主键必须有；没有对应查询的字段不建索引；索引列的类型与长度按字段长度上限选。

## 3. 性能上限

7. 哪些操作有响应时间上限？各是多少（P50、P95、P99）？
8. 吞吐上限是多少（每秒、每分钟）？
9. 冷启动或预热时间要求是多少？
10. 哪些操作没有上限？

## 4. 并发与超时

11. 同时多少请求、连接或任务？
12. 每个外部调用、锁等待、任务执行的超时是多少？
13. 超时后怎么办：报错、重试还是降级？

## 5. 线程安全性

14. 哪些对象或数据会被多个线程同时访问？哪些是每线程独有的？
15. 线程安全要求到哪一级：不要求线程安全、单次操作线程安全，还是多个操作的组合也线程安全？由组件本身保证还是调用方保证？
16. 共享的可变状态用什么保护：锁、原子操作、不可变数据、不共享，还是消息传递？
17. 并发访问时不允许出现哪些问题：竞态条件（结果随线程调度的先后而变）、数据竞争（共享数据被并发读写而缺少同步）、死锁？

## 6. 资源边界

18. 内存上限是多少？
19. 除了内存，还有哪些资源有上限？提示：磁盘配额、连接数、文件句柄、队列长度。
20. 超限时拒绝、排队还是降级？

## 7. 失败与重试

21. 哪些失败必须重试？重试几次、间隔多久、什么条件下放弃？
22. 哪些失败必须直接报错？
23. 哪些状态丢失可以接受？
24. 重试是否幂等？重复执行会不会产生副作用？
25. 哪些失败允许降级处理？默认禁止降级，出错必须直接报错；例外只有需求明确要求并写明触发条件、降级后的行为与可接受后果的。没有例外必须答「没有」。
26. 哪些旧格式、旧版本必须兼容？默认禁止兼容处理，遇到不兼容必须直接报错；例外只有数据或接口迁移的过渡期，并写明结束时间。没有例外必须答「没有」。
````

### 逐处改动 B：`plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`

**B1. 第 3 行整行替换**

替换为：

```text
七个内容栏目各以表格给出：有适用约束时，表头照各栏给的列名，「项」写被约束的对象，「约束」写「必须 / 禁止 + 数字或口径」的句子；某栏没有适用约束时，该栏改用三列表格，列为项、判断、依据，「项」写栏目名，「判断」列写「不适用」，「依据」列写理由；示例行是占位，换成实际内容时一并换掉；八个栏目标题与顺序不动；文末「模板说明」一节是写作说明，不写进产出文档。
```

**B2. 「数据规模」栏说明与示例行（第 11 行、第 15 行整行替换）**

第 11 行：

```text
这一栏写请求量，以及响应体大小、单次上传下载大小的约束。
```

第 15 行：

```text
| 导出接口响应体 | 响应体必须不超过 10 MB；单次上传必须不超过 5 MB，单次下载必须不超过 50 MB。 |
```

**B3. 在「数据规模」栏的示例行之后、「## 性能上限」之前插入「数据存储」栏**

插入的整段（前后各留一个空行，与其它栏同格式）：

````markdown
## 数据存储

这一栏写单表行数、数据保留时长、数据增长速率，以及表字段长度上限与字段类型选取、索引选取的约束。

| 项 | 约束 |
|:---|:---|
| 订单快照字段 | 订单快照按 Erlang term 转 binary 存储：最多 200 个商品，单个商品编码后最大 1024 字节，固定开销 64 字节；极限最大长度按 200 × 1024 + 64 = 204864 字节计，字段必须用 MEDIUMBLOB。 |

````

**B4. 在「并发与超时」栏的示例行之后、「## 资源边界」之前插入「线程安全性」栏**

插入的整段（说明与示例行照旧地图 `06-template-and-text-sync.md` 的 `## Answer`）：

````markdown
## 线程安全性

这一栏写哪些对象或数据会被多个线程同时访问、哪些是每线程独有的、线程安全要求到哪一级、共享可变状态的保护方式，以及并发访问时不允许出现的问题。

| 项 | 约束 |
|:---|:---|
| 订单会话缓存 | 订单会话缓存会被多个请求线程同时访问，必须由组件本身保证线程安全；共享的可变状态必须用互斥锁保护；不允许出现数据竞争和死锁。 |

````

**B5. 第 57 行整行替换**

替换为：

```text
清单筛完没有适用条目、整份不适用时，不套上面七个内容栏目。正文写「本需求不涉及非功能约束」，依据用三列表格（列为维度、判断、依据）逐行写程序形态、有无数据库、有无外部调用、有无多线程、部署环境：「判断」列写「不适用」，「依据」列写事实，结论句放在表后：
```

**B6. 第 72 行「有无外部调用」行之后插入一行**

```text
| 有无多线程 | 不适用 | <事实> |
```

**B7. 第 75 行整行替换**

替换为：

```text
因此数据规模、数据存储、性能上限、并发与超时、线程安全性、资源边界、失败与重试七类约束均无适用条目。
```

### 逐处改动 C：`plugin/skills/nonfunctional-requirements/SKILL.md`

**C1. 第 3 行整行替换**

替换为：

```text
description: 当需求需要检查数据规模、数据存储、性能上限、并发与超时、线程安全性、资源边界、失败与重试这些非功能约束是否定清时使用。
```

**C2. 第 22 行整行替换**

替换为：

```text
1. **筛选**：主持方按当前实际情况——程序形态（服务端、CLI、批处理）、有无数据库、有无外部调用、有无多线程、部署环境——从清单里挑出适用的条目。筛选过程不展示。
```

### 逐处改动 D：版本号两处

- `plugin/.claude-plugin/plugin.json` 第 4 行：`  "version": "1.46.23",` → `  "version": "1.46.24",`
- `.claude-plugin/marketplace.json` 第 9 行：`      "version": "1.46.23",` → `      "version": "1.46.24",`

## What's left to the builder

- 逐处改动 A–D 的文本全部定稿，无待定项。
- 开发自带验证（执行后做）：`grep` 核对 `references/checklist.md` 有 7 个 `## ` 类标题与 1–26 连续条号、第 5、6、25、26 条与 14–17 条逐字符合定稿；模板有 8 个 `## ` 栏目标题（Status 加 7 个内容栏目）且顺序如上、第 3/57/75 行计数与维度表「有无多线程」已改；`SKILL.md` 的 description 列七类、筛选依据含「有无多线程」；`plugin.json` 与 `marketplace.json` 两处均为 `1.46.24`；`bash checks/verify.sh` 通过；`evals/`、`README.md`、`GLOSSARY.md` 无 diff。
- 不改 `evals/`；不做测评。

> 技术检查记录（只派 `criteria-checker` 一次，不派 builder check，处理后不重派不复检）：
> - 技术检查前 `domain-modeling` 发起后的用词修改：无（领域术语无新增或变更，`GLOSSARY.md` 不改）。
> - `criteria-checker`：返回 `判据核对通过`（按规则不以该字样替代用户批准）。
> - 不符合项：无；Theirs 问题：无。
