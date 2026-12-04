# 需求前置的缺口

Type: grilling
Status: resolved
Blocked by: 02

## Question

`工程-软件生命周期信息模型.md` §2.2 的需求包括功能、边界、非功能约束三部分，但已有技能 `requirement-clarification` 只覆盖非功能约束。设计技能要按「先补齐需求，再按层级讨论设计」的顺序工作，入口处需要一个可执行的检查。

当前提案：

- 功能与边界由 `superpowers:brainstorming` 负责，不新增技能。理由：功能探索本来就是 brainstorming 的工作，再写一门会与它重叠。
- 非功能约束由 `requirement-clarification` 负责。
- 设计技能（`architecture-design` 等）的正文开头写前置条件：「功能与边界已定、非功能约束已过 checklist」。入口检查由宿主流程（brainstorming 或 wayfinder）做，缺了指向对应技能。
- 不扩展 `requirement-clarification` 覆盖功能与边界，保持它「只做非功能约束」的单一职责。

待确认：

1. 功能与边界确实由 brainstorming 负责吗？还是应该新增一门功能需求技能？
2. 「入口检查」具体写在哪——每门设计技能的前置条件里，还是单独一份流程说明？
3. 如果 brainstorming 走完了但功能需求仍有缺口，设计技能怎么发现并停下？

## Answer

2026-12-04 确认以下结论。

### 一、需求环节的位置与主持人

1. **位置**：wayfinder 之后、`plan.md` 之前。
2. **主持人**：当前会话的模型，不通过 `superpowers:brainstorming`。它的硬要求是设计文档获批后必须调 `writing-plans`，需求环节没有设计文档。
3. **宿主逐项核对的维度**：范围内外、触发条件、输入边界、正常与异常结果、验收口径；显式读取 `nonfunctional-requirements` 的清单，只问缺项。

### 二、两门技能的职责边界

两门技能各管一份文档，互不交叉。

| | `nonfunctional-requirements`（原 `requirement-clarification`，改名） | `requirements-doc`（新增） |
|:---|:---|:---|
| 管哪份文档 | `nonfunctional-requirements.md`（非功能约束） | `requirements.md`（纯需求） |
| 提供什么 | 非功能约束的问题清单（18 条）+ 该文档的模板 | 纯需求文档的模板 |
| 回答什么 | 问哪些问题、怎么判定完成、用户答不出怎么办；答案落成什么结构 | 纯需求答案落成什么结构、状态字段在哪 |
| 不做什么 | 功能需求与范围边界、输入边界不归它；不写文件 | 不提供问题清单、不发起提问、不判定需求是否完整、不写文件 |

1. 两门都是上下文提供者：不发起对话、不接管流程、不写文件；宿主读取并提问、写文档。
2. 两份模板各自放在管它的那门技能的 `references/` 下，不放在同一门技能里。
3. 模板里只出现栏目标题和「这一栏写什么」，不出现具体问题。`nonfunctional-requirements.md` 的模板栏目与同门清单的五类对齐（数据规模、性能上限、并发与超时、资源边界、失败与重试），只写栏目名，不重复那 18 条问题。

### 三、两份文档

1. `requirements.md`：纯需求文档，由 `requirements-doc` 提供模板，八个栏目——`Status`、范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径。
2. `nonfunctional-requirements.md`：非功能约束文档，由 `nonfunctional-requirements` 提供模板，栏目与该技能清单的五类对齐。
3. 状态字段的取值由票 07 定；本票只定模板里有 `Status` 这个字段。
4. 不调用第三方 `to-spec`。`requirements.md` 是本项目自己的纯需求文档，内容限定为纯需求；`spec` 这个名字留给第三方技能，本仓库 `docs/agents/issue-tracker.md` 第 8 行「The spec is `.scratch/<feature-slug>/spec.md`」的约定不用改。

### 四、进入设计前与设计中的检查

1. **需求环节末尾**：筛出的条目全部有答案才算完成，缺项不进设计。
2. **设计阶段发现需求缺口**：停止当前设计，回到需求环节重新核对并补齐两份文档；如果缺口需要用户定夺（多方案取舍、影响范围边界），回 wayfinder 补票。
3. 不由设计技能自行补写需求。

### 五、需要落实的改动（留到实施阶段）

1. `plugin/skills/requirement-clarification/` 改名为 `plugin/skills/nonfunctional-requirements/`，`SKILL.md` 的 name 字段同步改；`references/` 下新增 `nonfunctional-requirements.md` 的模板，与既有 `checklist.md` 并列。
2. 新建 `plugin/skills/requirements-doc/`：`SKILL.md` 写四部分（这门技能做什么、怎么用、模板路径、与其它技能的分界），`references/` 下放 `requirements.md` 的模板一份。
3. `.claude/rules/coding-workflow.md` 与 `plugin/rules/coding-workflow.md` 同步两处改动：
   - 需求段写明：需求环节位置、宿主核对维度、读非功能清单只问缺项、两份文档、缺项不进设计、缺口回退规则。
   - 产物清单补上 `spec.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md` 四份，与票 02 的清单一致。
4. 仓库 README 表格补 `requirements-doc` 一行，技能名一行改名。
5. 版本号抬中间那位（新增技能）。

### 六、这项决策的来历

1. 是否新增功能需求技能经过正反两方子代理举证、第三方子代理裁决。证据与裁决在 `.tmp/research/requirement-skill-debate/`（`notes-01.md` 正方、`notes-02.md` 反方、`notes-03.md` 裁决）。
2. 裁决原结论是「不新增技能」，理由是核对维度数量有限、入口闸门必须落在每会话注入的常驻规则里。
3. 后续发现格式保证是另一个问题：模板正文写进规则会让所有会话都带上它，而需求文档只在需求环节用一次。因此改为新增 `requirements-doc` 提供模板，核对维度与闸门仍写进 `coding-workflow.md`。
4. 裁决核实推翻了两条论据：票 03「`coding-workflow.md` 不保存模板正文」只管两份设计模板，推不出不能写需求维度；`brainstorming` 的「territory, not a script」禁止照念清单，不禁止逐项核对。
