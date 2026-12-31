# 实施子阶段 3-2 设计：文档示例与流程文档

本设计开头精确引用它依赖的定稿：

- `.scratch/test-case-design-json-sources/requirements.md` 的 `范围内` 节：`产出本体`、`格式基线`、`通用特征`、`字段白名单`、`档位与值域`、`strategy 与 model_variant_of`、`risk_level`、`覆盖率 100%`、`判定表`（两条）、`状态转移`、`等价类`、`场景与分类树`、`组合`、`边界值`、`规程与 pre_tp_refs`、`规程与 stop_and_teardown`、`executor`、`数据需求`、`DEC`、`编号自管`、`待办清单与终检` 各行；
- `.scratch/test-case-design-json-sources/requirements.md` 的 `输入与取值范围` 节：`编号取值`、`枚举与值域`、`数值与规模边界`、`词表与规则常量` 各行；
- `.scratch/test-case-design-json-sources/requirements.md` 的 `改动项与改动边界` 节：`references/文档示例.md` 行、`references/流程.md` 行；
- `.scratch/test-case-design-json-sources/requirements.md` 的 `怎么算做完` 节：`字段与格式落实` 行；
- `.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节与 `维度` 表（整份不适用，`Status` 为 `ready`）；
- `.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束` 节、`模块清单与职责` 节 `参考文档` 行、`依赖方向` 节 `参考文档` 行、`架构原则与跨阶段约束` 节；
- `.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）；
- `plugin/skills/test-case-design/references/文档模板.md` 的 `一、通用信息`、`二、唯一标识符与英文名`、`三、测试模型规格说明（Test Model Specification.json）`、`四、测试用例规格说明（Test Case Specification.json）`、`五、测试规程规格说明（Test Procedure Specification.json）`、`六、测试数据需求（Test Data Requirements.json）`、`七、测试环境需求（Test Environment Requirements.json）`、`八、对应表与追溯`、`九、决策依据（Decision Basis.json）` 各节（3-1 已批准定稿的字段 schema、填写口径与最小骨架；本设计的示例与流程键名全部以它为准）；
- `.scratch/test-case-design-json-sources/context/prototype-json-formats.md` 的「1. 测试模型规格说明（Test Model Specification）」「2. 测试用例规格说明（Test Case Specification，含 TCOV、TC、对应表）」「3. 测试规程规格说明（Test Procedure Specification，TP）」「4. 测试数据需求（Test Data Requirements，DATA）」「5. 测试环境需求（Test Environment Requirements，ENV）」「6. 决策依据（Decision Basis，DEC）」各节（只作基线字段名与结构来源；其顶部阅读索引与 `requirements.md`、`文档模板.md` 冲突处一律以后者为准）；
- `.scratch/test-case-design-json-sources/map.md` 的 `Notes` 节 `防上下文污染规则（用户明确要求）` 小节（只取原型页面里六份基线 JSON，不读页面其它内容）；
- `plugin/skills/test-case-design/references/文档示例.md` 的 `一、决策依据` 至 `六、测试环境需求` 各节（现行示例的内容与旧注，改写对象）；
- `plugin/skills/test-case-design/references/流程.md` 的 `一、本过程的输入与产出` 至 `六、完整示例` 各节（现行流程文本，改写对象）。

## Intent and the why

本实施子阶段改两份参考文档：`plugin/skills/test-case-design/references/文档示例.md` 与 `plugin/skills/test-case-design/references/流程.md`。

为什么改：3-1 已把 `文档模板.md` 改成六个 JSON 的字段 schema 与填写口径，但示例仍是旧六份 Markdown 的表格样例（一张张宽表、按「栏」写、带「覆盖率自检」表与「各批落到哪」表），流程里也仍是「栏／表／对应表／覆盖率自检表」的说法与按落点分批的旧规矩。模型照着这两份读，会写出已被废除的结构（`status`、`batches`、`stop_condition`、`tp_refs`、TCOV/TC/TP 上的 `risk_level`、超出 100% 覆盖率的子集取法、合并多类的等价类 TCOV）。两份文档要改成与 3-1 字段 schema 一致：示例改成六个 JSON 文件的新格式示例，流程改成按 JSON 键名与对应关系讲四步。

字段口径与机械约束在 `requirements.md` 与 3-1 定稿的 `文档模板.md`；本设计只定这两份文档怎么改，不改口径本身。

## Goals, Non-Goals, Anti-Goals

### 设计范围（判据 1）

- 模块：`architecture-design.md` 的 `模块清单与职责` 节 `参考文档` 行所列的参考文档模块；本次只改其中的 `plugin/skills/test-case-design/references/文档示例.md` 与 `plugin/skills/test-case-design/references/流程.md` 两份。
- 负责的事：一份让读者看到六个 JSON 填好之后长什么样的示例文档；一份把 TD1～TD4 四步用 JSON 键名与对应关系讲清楚的流程文档。
- 高层设计不适用：`high-level-design.md` 的 `适用性` 节写明「本层不适用」（`Status: frozen`），本份不引用场景步骤编号，不新建、不修改高层子文档。
- 处理范围（需求条目位置）：`requirements.md` 的 `改动项与改动边界` 节 `references/文档示例.md` 行与 `references/流程.md` 行。
- 输入：`requirements.md` 的 `范围内` 节字段口径；`文档模板.md` 的字段表、填写口径与最小骨架；原型基线六份 JSON（ATM 取款示例）作为 `文档示例.md` 的内容底本，其抽取件放在临时目录 `.tmp/tcd-3-2/baseline/`（不入库；只取六份 JSON，不读原型页面其它内容，依 `.scratch/test-case-design-json-sources/map.md` 的 `防上下文污染规则` 小节）；现行两份文档。
- 输出：改写后的 `文档示例.md` 与 `流程.md`。
- 输入输出与需求描述一致：需求给的是字段口径与两份文档的改写要点，本设计产出的就是按它们写成的两份文档。

### Goals

1. `文档示例.md` 展示六个 JSON 文件的完整示例：六节按文档写成的先后排（决策依据、测试模型规格说明、测试用例规格说明、测试规程规格说明、测试数据需求、测试环境需求），每节一份文件的完整 JSON 内容（可原样复制），加「注：」说明。
2. 示例以原型基线六份 JSON（ATM 取款）为内容底本，按 `文档模板.md` 的字段白名单、枚举、取值形制与机械结构约束改写；覆盖全部七种 `model_form`（状态转移、判定表、分类树、等价类、组合、边界值、场景），展示新增字段：`strategy.variant`、`events`、`valid`、`infeasible_reason`、`target_value`、`param`、`pre_tp_refs`、`stop_and_teardown`、`body`、`change_scope` 等。
3. 示例是一套完整、自洽、非节选的产出：编号引用不悬空；所选档位可行覆盖项全部有用例（覆盖率两层 100% 在示例上成立）；每条 TC 至少被一条规程的 `ordered_tc_refs` 排到；无废止键、无旧表样。
4. `流程.md` 把「栏／表／对应表／覆盖率自检表」等说法改成 JSON 键名与对应关系；编号命令改成 `python scripts/check_docs.py issue <产出目录> <前缀> --count <这批要几个>`；去掉按落点分批与「各批落到哪」，落成形态只由 `executor` 决定；排序只按依赖与状态隔离；覆盖子集段改成按风险选档 + 该档 100% 覆盖；TD2 等价类示例按 1 类 1 TCOV 双射重写；`六、完整示例` 按新格式与上述口径重写。
5. 两份文档不出现废止键名、旧说法、码点大于 U+FFFF 的字符与 U+FE0F、具体环境名（WSL2、Docker、本机 Windows）。

### Non-Goals

- 不改 `文档模板.md`、`覆盖率与完成准则.md`、`技术选型与组合.md`、`技术/*.md`（3-1 已定稿或属 3-3）。
- 不改 `SKILL.md`、`review-criteria.md`、`异常处理.md`、`scripts/`、`numbering.json`（属阶段 4～6）。
- 不写脚本，不定机械检查规则编号与词表；示例与流程里不抄词表。
- 不新定字段、不改口径；发现需求缺口停下回需求环节。

### Anti-Goals

- `文档示例.md` 残留旧 Markdown 表格样式的六份文档、旧「覆盖率自检」表、「各批落到哪」表、两张 Markdown 对应表；残留旧的 `check_docs.py` 说明（按 `DATA-`/`ENV-` 前缀认编号、宽表找测试用例两条注）。
- `文档示例.md` 用节选充当完整示例（覆盖率不满、TC 有孤儿、编号悬空），或展示废止键（`status`、`batches`、`stop_condition`、`tp_refs`、`excluded_reason`、`infeasible` 布尔、`risk_level` 出现在 TCOV/TC/TP 或无档位四门模型上）。
- `流程.md` 残留「栏」「各栏」「对应表」「覆盖率自检表」「各批落到哪」「按落点分批」「优先级」「风险优先级」「优先顺序」「改动文件」「numbering-manager」「numbering.py」「numbering.project.json」等旧说法或废止键名。
- 两份文档出现码点大于 U+FFFF 或 U+FE0F 的字符、具体环境名、泄漏词（`references/`、`GB/T`、`TD1`～`TD4`）。
- 引入模式名或设计手法名（判据 14）；写其它层的内容（判据 15）。

## Constraints

### 上层约束的承接（判据 2）

| 上层约束（位置） | 本设计的做法 |
|:---|:---|
| `architecture-design.md` 的 `模块清单与职责` 节 `参考文档` 行：参考文档的对外暴露面是若干文件名，`文档示例.md`、`流程.md` 是其中两份 | 只改这两份文件的内容，不改文件名，不增删模块清单与对外暴露面 |
| `architecture-design.md` 的 `依赖方向` 节 `参考文档` 行：参考文档依赖谁为「无」 | 两份文档不描述脚本内部模块，不写 `scripts/tcd/` 下的模块名；为说明填写与取号提到 `python scripts/check_docs.py issue` 是使用者敲的命令，不构成模块依赖 |
| `architecture-design.md` 的 `外部强加的约束` 节：`plugin/` 整目录拷贝；技能文本由 Claude Code 里的模型阅读执行；不得出现码点大于 U+FFFF 的字符与 U+FE0F | 改动全写进这两份文件，不新建额外文件放进 `plugin/`；文字写给模型读，参照 `mattpocock-skills:writing-for-agents` 的写法；写完全文扫描非 BMP 与 U+FE0F |
| `architecture-design.md` 的 `外部强加的约束` 节与 `架构原则与跨阶段约束` 节：六个 JSON 文件名固定；`data_items[].body` 为落成逐字照抄的唯一来源 | `文档示例.md` 的六个文件名与 `文档模板.md` 一致，示例数据项带非空 `body` 并给出逐字原文；`流程.md` 提到数据项时指向 `data_items[].body` |
| `architecture-design.md` 的 `外部强加的约束` 节：版本号随 `plugin/` 改动在阶段 6 抬起 | 本份不改版本号 |
| `high-level-design.md` 的 `适用性` 节：本层不适用（`Status: frozen`） | 本份不按场景步骤写输入输出，不新建、不修改高层子文档 |

### 非功能约束的详细层应对（判据 13）

无适用约束。依据：`nonfunctional-requirements.md` 的 `Status` 节写 `ready`，正文写「本需求不涉及非功能约束」，`维度` 表四行均判「不适用」，末句写数据规模、性能上限、并发与超时、资源边界、失败与重试五类约束均无适用条目。

## Approaches

`文档示例.md` 考虑过三个做法：

- **方案 A（选中）**：以原型基线六份 JSON（ATM 取款）为内容底本，按 `文档模板.md` 改写成一套完整、自洽、非节选的六个 JSON；文内按文件分六节，每节直给该文件的完整 JSON 代码块与「注：」说明。基线本身覆盖七种 `model_form` 与全部条目类型，改写后每一个新字段都有地方出现。
  - 代价：`文档示例.md` 从现行 217 行变成一套完整产出的长度；基线里与 3-1 新口径不合的地方（状态转移无 `events`、`valid`，判定表有 `infeasible`，`variant` 未填，边界值无 `param`/`target_value`，数据项无 `body`，规程有 `batches`/`stop_condition`/`tp_refs`，覆盖项与用例带 `risk_level`，`coverage_map` 带 `status`）要逐项改写或补齐。
- **方案 B**：保留现行手机号登录示例的内容，把它改写成六个 JSON。代价：不满足需求「以原型基线六份 JSON 为底」；手机号示例只有两种模型，展示不到判定表、分类树、组合、边界值、场景的字段。
- **方案 C**：以基线为底，但每节只给代表性条目的节选并注明「示例节选」。代价：节选展示的覆盖率不满、TC 有孤儿、引用的 `DATA`/`ENV`/`TC` 编号悬空，读者照抄会写出过不了机械检查的产出；与 3-1 的「覆盖率 100% 两层硬查」相反。

选 A：需求点名以原型基线六份 JSON 为底；完整示例才立得住「填好的产出长什么样」，读者能整份对照键名与关系。B、C 不采用。

`流程.md` 考虑过三个做法：

- **方案 A（选中）**：保留现行流程文档的文体与 TD1～TD4 条文结构，把术语与对应关系改成 JSON 键名，把 `六、完整示例` 重写成新格式的 JSON 片段（等价类模型、11 条一对一 TCOV、用例与 `coverage_map`、规程），并在 TD1～TD4 各节改正旧口径（选档与 100% 覆盖、排序只按依赖与状态隔离、`executor` 决定落成形态、编号命令）。
  - 代价：`完整示例` 从纯文字清单改成 JSON 片段后篇幅变长；保险报价例子的 11 个等价类由旧 8 条合并 TCOV 改成 11 条一对一 TCOV。
- **方案 B**：只做关键词替换（栏改键名），完整示例与 TD2 合并示例不动。代价：示例仍写着一条 TCOV 覆盖多个等价类，与 1 类 1 TCOV 双射冲突，模型会照着写合并 TCOV；也留着按落点分批的旧说法。
- **方案 C**：把 `流程.md` 改写成只讲 JSON 文件与键的操作手册，删去 TD1～TD4 的标准条文。代价：改动超出需求范围（需求只要求改说法与列明的几处口径），丢掉四步活动条文本身。

选 A：在原文体上改说法、改口径、改示例，改动落在需求列明的范围内，示例与 schema 一致。B、C 不采用。

## The Parts of the How They Decided as They Decided Them

### 1. `文档示例.md` 的新文档结构

一级标题 `# 文档示例`。

头部（`# 文档示例` 之后、第一节之前）写这几段：

1. 本文把六个 JSON 文件的填写示例收在一起，让读者看到填好的产出文件长什么样。
2. 六节按文件写成的先后排：决策依据从第 0 步起就在写、到第 6 步还在补，所以排在最前；其余五份依次在第 2、4、5 步写成。
3. 六节是同一个项目的一套产出：一个 ATM 取款系统（ATM 模拟器）。六个文件合在一起是一套完整的产出，不是节选：编号引用都指得到定义处，覆盖项按所选的档位全部取全，每条用例至少被一条规程排到。编号按文档模板第二节方案编（`TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`），六个文件名照文档模板开头的文件名表。
4. 除决策依据外，每条条目带一个 `english_name`，形制照文档模板第二节。
5. 文中凡以「注：」起头的行都是本文加的说明，不是 JSON 内容；每节的 JSON 代码块是一个文件的完整内容。

六节的一级子标题固定为（各节标题带上文件名，让读者一眼知道这一块是哪个文件）：

- `## 一、决策依据（Decision Basis.json）`
- `## 二、测试模型规格说明（Test Model Specification.json）`
- `## 三、测试用例规格说明（Test Case Specification.json）`
- `## 四、测试规程规格说明（Test Procedure Specification.json）`
- `## 五、测试数据需求（Test Data Requirements.json）`
- `## 六、测试环境需求（Test Environment Requirements.json）`

每节结构：一两句导语（说明这份文件装什么、本节示例的要点）+ 一个 `json` 代码块（该文件完整 JSON 内容）+ 若干以「注：」起头的说明段（放在代码块之后）。删去现行文档的旧注：按 `DATA-`/`ENV-` 前缀认编号的注、按宽表找测试用例的注、示例是节选的注（新示例不是节选）、条款里各字段旧「栏」的说明。

### 2. 示例内容：以基线为底改写（六份文件的构成与取舍）

总则：

- 内容以原型基线六份 JSON（ATM 取款）为底本保留其业务内容与编号前缀；基线里与新 schema 不合的地方按 `文档模板.md` 改写或补齐，见 2.1～2.6。
- 六个文件是一套完整产出，不是节选：同一编号跨文件一致；`coverage_items` 与 `coverage_map` 一一对应；每条 TC 至少出现在一条规程的 `ordered_tc_refs` 里；`env_refs`、`data_refs`、`pre_tc_refs` 引用的编号都有定义。
- 条目 `english_name` 全部唯一、匹配 `^[a-z][a-z0-9_]*$`，照 `goal`/`description` 取（基线已有的 `english_name` 可沿用或按新内容改）；`model_trace`/`coverage_map` 不带 `english_name`。
- 示例文本不出现具体环境名（WSL2、Docker、本机 Windows）与泄漏词（`references/`、`GB/T`、`TD1`～`TD4`）；不出现码点大于 U+FFFF 的字符与 U+FE0F。
- 一个 JSON 代码块内只能是一个合法 JSON 对象，能 `json.loads` 通过。

#### 2.1 测试模型规格说明（`Test Model Specification.json`）

顶层两个键 `models`、`model_trace`；模型沿用基线 8 个 `TM-1`～`TM-8`、`model_trace` 沿用基线 3 条。逐模型改写：

| 模型 | `model_form` | 档位字段（`strategy.variant` 或 `strength`） | `risk_level` | 相对基线的改写 |
|:---|:---|:---|:---|:---|
| TM-1 `atm_session_state` | 状态转移 | `strategy.variant` = `全转移` | 保留 `高` | 补 `events`（`插卡`、`输入密码`、`超时`、`确认取款`、`出钞完成` 5 个）与 `transitions[].valid`；把 `(states × events)` 的 4×5＝20 个格子补全：基线 T1～T5（有效）保留为 `valid: true`，其余 15 格补 `valid: false` 的转换 `T6`～`T20`（`guard` 为 `""`、`to` 等于 `from`、`action` 为 `"-"`），按状态顺序（待机、已插卡、已验证、处理中）与事件顺序（插卡、输入密码、超时、确认取款、出钞完成）逐格跳过已有有效转换后依次编号 |
| TM-2 `card_and_limit_rules` | 判定表 | `strategy.variant` = `""` | 删去（判定表不在三门之列） | `rules[]` 删去 `infeasible` 布尔，只留 5 键；R4 的 `infeasible_reason` 非空、`actions` 取 `"-"` 合法；R1、R2、R3 为可行规则，R2 的 `merged_note` 非空 |
| TM-3 `withdraw_input_tree` | 分类树 | `strategy.variant` = `最小化` | 保留 `中` | `tree` 原样保留 |
| TM-4 `withdraw_amount_eqclass` | 等价类 | `strategy.variant` = `""` | 删去（等价类不在三门之列） | `classes` EC-1～EC-3 原样保留 |
| TM-5 `channel_card_combo` | 组合 | `strength` = `完全组合`，`strategy.variant` = `""` | 保留 `中` | 原样保留（`parameters` 渠道、卡种各 2 个取值；`constraints` 为 `[]`） |
| TM-6 `amount_boundary_model` | 边界值 | `strategy.variant` = `""` | 删去（边界值不在三门之列） | `classes[0]`（R-AMT）补 `param`（如 `单笔取款金额`）；`min` 100、`max` 50000、`step` 100、`boundaries` B-MIN/B-MAX 原样保留 |
| TM-7 `withdraw_usecase_flow` | 场景 | `strategy.variant` = `""` | 删去（场景不在三门之列） | `actors`、`steps`、`scenarios` 原样保留 |
| TM-8 `daily_limit_boundary` | 边界值 | `strategy.variant` = `""` | 删去（边界值不在三门之列） | `classes[0]`（R-DAY）补 `param`（如 `日累计取款金额`）；`min` 100、`max` 200000、`step` 100、`boundaries` B-DAY-MIN/B-DAY-MAX 原样保留 |

- 每个模型的 `strategy.techniques` 为该 `model_form` 对应技术全称的单元素数组（按 `文档模板.md` 第三节对应表）；`strategy.note` 写清技术、档位与完成准则（「所选档位全部可行覆盖项 100%」），不得是纯技术名拼接。
- `risk_level` 只在 TM-1、TM-3、TM-5 三个模型上出现（三门有档位技术各一个）。
- `model_trace` 沿用基线三条：`basis` 仍写需求编号与主题（`需求 REQ-ATM-01 会话流转` 等），`tm_refs`/`note` 原样保留；每个 `TM` 至少被一条引用。

#### 2.2 测试用例规格说明（`Test Case Specification.json`）

顶层四个键 `coverage_items`、`cases`、`common_preconditions`、`coverage_map`。`common_preconditions` 沿用基线一句（ATM 模拟器处于干净初始状态，测试卡账户余额充足）。删去基线覆盖项与用例上的 `risk_level`、`coverage_map` 上的 `status`。TCOV、TC 按模型分段重新编号（一套完整示例里按模型顺序连续编，读者能按段对上模型）；各模型的范围、档位、期望数 `T` 与条目如下：

| 模型 | 档位 | 覆盖项（`trace_refs.element_ids`） | 条数 `T` | 用例 |
|:---|:---|:---|:---|:---|
| TM-1 | `全转移` | TCOV-1～TCOV-20：依次对应转换 `T1`～`T20`（`element_ids` 写单个转换 id；`T1`～`T5` 是有效转换，`T6`～`T20` 是无效/空转移条目） | 20 | TC-1～TC-20 一条对一条 |
| TM-2 | `""` | TCOV-21～TCOV-23：可行规则 `R1`、`R2`、`R3`（`element_ids` 写单个规则 id；不可行规则 R4 不导 TCOV） | 3 | TC-21～TC-23 |
| TM-3 | `最小化` | TCOV-24～TCOV-28：叶节点 `L-AMT-S`、`L-AMT-M`、`L-AMT-L`、`L-CH-SELF`、`L-CH-OTHER`（每个叶节点一条，`element_ids` 长度 1） | 5 | TC-24～TC-28 |
| TM-4 | `""` | TCOV-29～TCOV-31：`EC-1`、`EC-2`、`EC-3`（1 类 1 TCOV 双射，`element_ids` 长度 1） | 3 | TC-29～TC-31 |
| TM-5 | `完全组合` | TCOV-32～TCOV-35：`渠道=本行/跨行` × `卡种=借记卡/信用卡` 的 4 个组合（每条两条 `参数名=值`） | 4 | TC-32～TC-35 |
| TM-6 | `""` | 边界值 TCOV-36～TCOV-39：`target_value` 依次为 `0`（`B-MIN`，不可行）、`100`（`B-MIN`）、`50000`（`B-MAX`）、`50100`（`B-MAX`）；参数 `单笔取款金额` 的点值全集 `P` 为 `{0, 100, 50000, 50100}` | 4 − 1 ＝ 3 | TC-36（100）、TC-37（50000）、TC-38（50100）；TCOV-36 不可行，`coverage_map` 的 `tc_refs` 为 `[]` |
| TM-7 | `""` | TCOV-40、TCOV-41：场景 `SC-1`（主场景）、`SC-2`（备选场景） | 2 | TC-39、TC-40 |
| TM-8 | `""` | 边界值 TCOV-42～TCOV-45：`target_value` 依次为 `0`（`B-DAY-MIN`）、`100`（`B-DAY-MIN`）、`200000`（`B-DAY-MAX`）、`200100`（`B-DAY-MAX`）；参数 `日累计取款金额` 的 `P` 为 `{0, 100, 200000, 200100}`，四条都可行 | 4 | TC-41～TC-44 |

合计 `coverage_items` 45 条（TCOV-1～TCOV-45）、`cases` 44 条（TC-1～TC-44，TCOV-36 不可行不配用例）、`coverage_map` 45 行（与 `coverage_items` 一一对应；TCOV-36 的 `tc_refs` 为 `[]`，其余每行写覆盖它的用例编号数组）。

- 每条 TCOV 的 `technique` 等于所指向模型的 `strategy.techniques[0]`；`variant` 严格等于该模型档位（TM-1 为 `全转移`，TM-3 为 `最小化`，TM-5 为 `完全组合`，其余为 `""`）；`trace_refs` 恰一项，`tm_ref` 指对应模型；`infeasible_reason` 可行写 `""`、不可行（只有 TCOV-36）写为什么不可行。`target_value` 只在 TCOV-36～TCOV-39、TCOV-42～TCOV-45 出现。
- TCOV-36 的 `infeasible_reason` 写物理不可构造的理由（二值下边界外点 `100 − 100 ＝ 0` 元，ATM 最小出钞面额为 100 元，0 元取款请求构造不出），不写成「规格上的无效」之类。
- 每条 TC 的 10 个键齐（`id`、`english_name`、`goal`、`preconditions`、`input`、`expected`、`assertion_layer`、`data_refs`、`env_refs`、`pre_tc_refs`）；不写 `risk_level`。`goal` 写验证什么；`preconditions`、`input`、`expected` 按 `文档模板.md` 第四节口径写具体、可判：`input` 写清在哪个状态做什么、取什么金额或数据；`expected` 写清状态变成什么、屏幕提示什么、是否出钞或建立会话；不用「输出符合……的业务规则」这类套话。用到测试数据与环境写编号指代（`DATA-1`、`ENV-1`～`ENV-3`）。
- 每条 TC 的 `data_refs` 为 `["DATA-1"]`、`env_refs` 为 `["ENV-1", "ENV-2", "ENV-3"]`。
- `pre_tc_refs` 写到达该用例前置状态所需的直接前序用例：`待机` 状态与不需要前序状态的用例写 `[]`；到达「已插卡」用 `["TC-1"]`，到达「已验证」用 `["TC-2"]`，到达「处理中」用 `["TC-4"]`。`preconditions` 文本与 `pre_tc_refs` 一致；所有 `pre_tc_refs` 指向的用例在同一规程里排在它前面（或在前序规程里，由 `pre_tp_refs` 接上）。
- `assertion_layer`：TM-1、TM-2、TM-4、TM-5、TM-6、TM-8 的全部用例与 TM-3 的 TC-26（`L-AMT-L`）、TM-7 的 TC-39（`SC-1`）写 `落在输出上`；TM-3 的 TC-24、TC-25、TC-27、TC-28 与 TM-7 的 TC-40（`SC-2`）写 `要读执行过程`（沿用基线里对分类树组合类与备选场景用例的分法；新增的 `L-CH-SELF` 用例归 `要读执行过程`，与 `L-CH-OTHER` 一致）。
- `coverage_map` 每条 `tcov` 与 `coverage_items[].id` 一一对应：可行 TCOV 的 `tc_refs` 非空（通常为该 TCOV 对应的那条 TC；若某条 TC 覆盖多条 TCOV，可在这几行的 `tc_refs` 里都写它，如 TM-1 的无效转换用例若另用于别处按实际写）；TCOV-36 的 `tc_refs` 为 `[]`。每条 TC 至少出现在一行 `tc_refs` 里。

#### 2.3 测试规程规格说明（`Test Procedure Specification.json`）

顶层只有 `procedures` 一个键（删去基线的 `batches`）。两条规程沿用基线 `TP-1`、`TP-2`：

- `TP-1` `run_script_atm_cases`：`executor` 为 `脚本`，`change_scope` 为 `只读`，`ordered_tc_refs` 装全部 `落在输出上` 的 39 条用例（TC-1～TC-23、TC-26、TC-29～TC-39、TC-41～TC-44，按编号顺序）；`relation` 写「先于 TP-2 执行。」；`pre_tp_refs` 为 `[]`；`startup` 写「ENV-1、ENV-2、ENV-3 就位；按 DATA-1 备好未挂失的测试卡，账户余额 50000 元。」；`stop_and_teardown` 写有序停止与收尾动作（全部用例跑完后停止；按 DATA-1 的 `reset_requirement` 把测试卡账户余额恢复为 50000 元、卡状态恢复为未挂失；退出 ATM 模拟器会话，如实写无其他残留）；`env_refs` 为 `["ENV-1", "ENV-2", "ENV-3"]`，`data_refs` 为 `["DATA-1"]`。
- `TP-2` `run_process_atm_cases`：`executor` 为 `子代理`，`change_scope` 为 `只读`，`ordered_tc_refs` 为 `["TC-24", "TC-25", "TC-27", "TC-28", "TC-40"]`（全部 `要读执行过程` 的用例）；`relation` 写「在 TP-1 之后执行。」；`pre_tp_refs` 为 `["TP-1"]`；`startup` 写先执行 TP-1 后的环境准备（ENV-1、ENV-2、ENV-3 就位，按 DATA-1 备好未挂失的测试卡，把模拟器恢复到干净初始状态）；`stop_and_teardown` 写有序停止与收尾（全部用例判完后停止；按 DATA-1 恢复测试卡账户余额与卡状态；退出 ATM 模拟器会话，无其他残留）；`env_refs`、`data_refs` 同 TP-1。

每条规程 12 个键齐；`goal`、`english_name` 按内容写（`goal` 一句话说清这条规程跑什么）；`executor` 只写裸三值之一、不带括号说明；两条规程的 `ordered_tc_refs` 合起来覆盖全部 44 条 TC、不重复。删去基线 `stop_condition`（只写阈值的旧字段）、`tp_refs`（旧字段，改为 `pre_tp_refs`）与 `risk_level`。

#### 2.4 测试数据需求（`Test Data Requirements.json`）

顶层 `data_items`，一条 `DATA-1`（沿用基线 `test_card`）：

- `id` `DATA-1`；`english_name` `test_card`；`description` 写清数据元素与取值：卡号、持卡人、状态「未挂失」、账户余额 50000 元，并写清存放形制（UTF-8 编码、按行存放、末尾不带换行）；`reset_requirement` 写「要：每条用例跑完后把测试卡账户余额恢复为 50000 元、卡状态恢复为未挂失；卡号与持卡人不变。」（或同义写法，写清复位动作）。
- `body` 写非空逐字原文（如按行列出卡号、持卡人、状态、余额的一小段文本），不混规格说明句；`body` 规范化（`\r\n` 归一为 `\n`、去首尾空白）后长度不短于 30，且不是任何 TC 的 `input` 或 `preconditions` 的子串（各 TC 只按编号写 `DATA-1`、不抄这段原文）；`body` 内不出现编号文本（不写 `TC-`/`DATA-` 等）。
- `description` 去空白后不得是 `正文见下面`/`正文见下`，非空；`reset_requirement` 非空。

#### 2.5 测试环境需求（`Test Environment Requirements.json`）

顶层 `environment_items`，三条 `ENV-1`～`ENV-3`、每条 4 键（`id`、`english_name`、`item_name`、`description`）：

- `ENV-1` `test_procedure_host`：测试规程运行主机——本机（运行测试规程的机器，装了 Python 3 与 git）。
- `ENV-2` `system_under_test_host`：被测侧执行主机——本机（运行测试项 ATM 模拟器的机器，与测试规程运行主机是同一台本机）。
- `ENV-3` `atm_simulator`：ATM 模拟器环境——Python 3.13 的 ATM 模拟器（读卡、输入密码、取款金额校验与出钞、账户余额与日累计限额模拟），测试数据按 `DATA-1` 装入。

`ENV-1`、`ENV-2` 是第 0 步判下的测试运行环境的头两条，默认本机；`ENV-3` 沿用基线 `atm_simulator`（英文名与内容可沿用）。环境项不能完全反映运行环境时写清偏离，本例不另写偏离说明。

#### 2.6 决策依据（`Decision Basis.json`）

顶层 `user_decisions`（1 条：`DEC-1`）与 `model_decisions`（8 条：`DEC-2`～`DEC-9`），`id` 跨两数组 1 起连号，每条 6 键。沿用基线 `DEC-1`～`DEC-4` 的决策主题并补全新口径下的决策，内容如下（文字由实施者按文档模板第九节口径写全；`alternatives` 写其他做法各自为什么不取，不得是禁用空壳值、不得与 `decision` 相同；`rationale` 写出事实依据；`source` 按所属数组取值）：

| id | 所属数组 | `step` | `decision` 主题 | `source` |
|:---|:---|:---|:---|:---|
| DEC-1 | `user_decisions` | 第 0 步 | 本期只测取款主流程与限额（转账、改密不在本期） | 用户给的 |
| DEC-2 | `model_decisions` | 第 2 步 | 会话模型用状态转移，不用纯场景串联 | 从测试项推的 |
| DEC-3 | `model_decisions` | 第 3 步 | 判定表不可行规则 R4 只在模型标注，不导出覆盖项 | 技能定的 |
| DEC-4 | `model_decisions` | 第 2 步 | 限额上下限写进边界值模型字段，源码出处记入 `model_trace` | 从测试项推的 |
| DEC-5 | `model_decisions` | 第 0 步 | 测试运行环境取默认本机（测试规程与 ATM 模拟器都在本机） | 技能定的 |
| DEC-6 | `model_decisions` | 第 3 步 | 状态转移模型取 `全转移` 档（风险等级高，有效与无效转换全覆盖） | 从测试项推的 |
| DEC-7 | `model_decisions` | 第 3 步 | 分类树模型取 `最小化` 档（风险等级中，每个叶节点一条覆盖项） | 从测试项推的 |
| DEC-8 | `model_decisions` | 第 3 步 | 组合模型取 `完全组合` 档（两参数各两取值，四个组合） | 技能定的 |
| DEC-9 | `model_decisions` | 第 3 步 | 边界值分析取二值边界（不用三值边界） | 技能定的 |

#### 2.7 各节「注：」要说明的点

每节的注只解释这一节新格式里容易看错的点，指向 `文档模板.md` 对应节；建议覆盖：

- 决策依据节：这份记过程、其余五份记结论；`user_decisions` 可以直接改、`model_decisions` 只增不改；订正或撤销旧条用新增条目、以 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 起头，旧条一字不改；`alternatives` 写其他做法各自为什么不取；`step` 按生产端规则填。
- 测试模型节：`risk_level` 只出现在三门有档位模型的 `models[]` 上；`strategy.variant` 的档位与 `TCOV.variant` 一致；状态转移 `(states × events)` 每格至少一条转换，`valid: false` 是无效/空转移条目、不是不可行、在 `全转移` 档也要导 TCOV 并挂用例；边界值 `classes[].param` 同一物理参数共用。
- 测试用例节：`coverage_items` 与 `coverage_map` 一一对应；`coverage_map` 不写状态字段，可行还是不可行看 TCOV 的 `infeasible_reason`，不可行 TCOV 的 `tc_refs` 为 `[]`；不可行 TCOV 的 `infeasible_reason` 非空；边界值 TCOV 带 `target_value`、非边界值 TCOV 不写该键；等价类 1 类 1 TCOV；`assertion_layer` 与规程 `executor` 的配对（`脚本` 规程下全部用例为 `落在输出上`）；一条用例被多条规程排到时以 `脚本` 那条为准。
- 测试规程节：顶层只有 `procedures`；落成形态由 `executor` 决定（`脚本` 落成能跑的测试代码，`控制器`、`子代理` 落成评测用例，目录名由 `names` 子命令给出）；`pre_tp_refs` 只装必须先于本规程执行的前序依赖；`stop_and_teardown` 写停止与收尾动作，不只写触发阈值；规程不带 `risk_level`。
- 测试数据节：`body` 是逐字照抄原文的唯一来源，`description` 只写规格说明；不带 `DATA-` 编号前缀以外的旧四栏说法；`reset_requirement` 写要不要复位、怎么复位。
- 测试环境节：`ENV-1`、`ENV-2` 是第 0 步默认本机的两条；环境项不完全反映运行环境时宜说明偏离程度。

注的写法参照 `mattpocock-skills:writing-for-agents`：平白、指向具体字段；不重复字段表里的整段口径（字段表在 `文档模板.md`，注只讲「这里为什么这样写、看哪里」）。

### 3. `流程.md` 的改写

#### 3.1 头部与编号命令

- 第一段（本文讲什么、末尾附完整示例）保留。
- 第二段把「由编号技能（`../numbering-manager/scripts/numbering.py` 的 `issue` 子命令，按产出目录的 `numbering.json`）发」改成：编号一律由本技能的编号子命令发——写条目前先跑 `python scripts/check_docs.py issue <产出目录> <前缀> --count <这批要几个>`，照它打出来的号写，不自己推算；用法与编号的几条规矩见[文档模板](文档模板.md)第二节。删去 `numbering-manager`、`numbering.py`、`numbering.json` 的字样。

#### 3.2 TD1～TD4 的逐处改动

`一、本过程的输入与产出`：

- 产出说明段把「共五份文档……每份有哪些栏目、各栏怎么填……第六份「决策依据」……见那份文件第九节」改成：a）里的三份规格说明加上 b）、c）两项需求，是六个 JSON 文件里记结论的五份（`Test Model Specification.json`、`Test Case Specification.json`、`Test Procedure Specification.json`、`Test Data Requirements.json`、`Test Environment Requirements.json`）——每份有哪些键、各键怎么填，见[文档模板](文档模板.md)；第六份 `Decision Basis.json` 记的是过程——这四步里每一处在几种做法里挑了一次，就记一条；用户定的与你自己判的分两块记，前一块可以直接改，见[文档模板](文档模板.md)第九节。产出目录只写这六个 `.json` 文件。
- 其余输入、注保留。

`二、建测试模型（TD1）`：

- 任务 e）（现行第 53 行的「优先级信息」）改为：e）对有档位的三门技术（分类树方法、组合测试、状态转移测试），依据相关的风险暴露级别选定档位；风险等级写在模型上，只用于选档。
- 本条末段（测试依据 → 模型的可追溯性）改为：落点是 `Test Model Specification.json` 的 `model_trace[]`——一段依据一行，每行写 `basis`（这段依据的出处）、`tm_refs`（照它建出的模型编号，一个模型照多处依据建就写多行）、`note`（模型取自这段依据的哪一部分、覆盖哪个方面）；字段定义见[文档模板](文档模板.md)第三节。
- 其余任务 a）～h）与示例保留。

`三、识别测试覆盖项（TD2）`：

- 注1（现行第 71 行）改为：注1：本技能默认的测试完成准则统一为所选档位全部可行覆盖项 100% 覆盖。有档位的三门先按风险级别选档（见本节任务 b）：档位定下来后，该档全部可行覆盖项都要导出测试覆盖项并由测试用例覆盖，没有「低于 100% 时在档内取子集」的做法。
- 注2（现行第 73 行）改为：注2：风险信息只用于给有档位的三门选档——风险高的模型选更严的档，风险低的可选较松的档；档位之外不再按风险挑覆盖项。测试上客观不可执行的覆盖项标不可行、写明理由，覆盖率核对时从总数里剔除。
- 任务 b）（现行第 75 行）改为：b）应使用风险信息中记录的风险暴露级别，对有档位的三门技术选定档位；档位选定后，该档全部可行覆盖项都要覆盖。
- 本条末段（模型 → 覆盖项的可追溯性）改为：落点是 `Test Case Specification.json` 的 `coverage_items[].trace_refs[]`——每条覆盖项的 `trace_refs` 写它出自哪个模型：`tm_ref` 填模型编号，`element_ids` 写模型内部的元素（状态名、规则 id、参数名=值、类的 id、边界 id、场景 id 等，写法随技术而定，见[文档模板](文档模板.md)第四节）。测试依据那一头已由 `model_trace[]` 接上，这一段只管模型到覆盖项。
- 其余任务 a）、c）、d）保留。

`四、导出测试用例（TD3）`：

- 注2（现行第 91 行）删去「风险暴露级别较高的」限定，改为：注2：对某些测试覆盖项，可能导出更多的测试用例，以提高该覆盖项的测试充分性。
- 任务 b）（现行第 93 行）改为：b）测试用例之间不按风险另排先后；用例的先后在测试规程（第五节）里按前置依赖与状态隔离排。
- 本条末段（覆盖项 → 用例的可追溯性）改为：落点是 `Test Case Specification.json` 的 `coverage_map[]`——一条覆盖项一行，`tcov` 写覆盖项编号，`tc_refs` 写覆盖它的用例编号数组；还没有用例覆盖的可行覆盖项，`tc_refs` 写 `[]`，机械检查会报出；判为不可行的覆盖项 `tc_refs` 也是 `[]`，由该覆盖项的 `infeasible_reason` 非空表达（不另设状态字段）。字段定义见[文档模板](文档模板.md)第四节、第八节。
- 其余任务 a）、c）、d）、e）与注1 保留。

`五、创建测试规程（TD4）`：

- 任务 a）后的示例（现行第 111 行）改为：示例：后置条件要求先执行的用例排在前面；跑完会把测试项留在某个状态的用例，排在会被该状态影响的用例之前（状态隔离）。
- 任务 c）（现行第 119 行）改为：c）测试规程之间的先后按依赖关系定：一条规程必须等另一条跑完的，把前序规程编号写进它的 `pre_tp_refs`，并在 `relation` 里用自然语言写明；排序只看依赖与状态隔离，不按风险级别排规程先后。
- 现行第 129 行那一整段（执行器、改动文件、按落点分批、「各批落到哪」）改为：每条规程还要标一个**执行器**（`executor`：`脚本`／`控制器`／`子代理`，这条规程由什么跑起来）与一个**改动范围**（`change_scope`：`只读`／`会写`，跑起来会不会改动测试项本体）。`executor` 决定这条规程落成什么形态：`脚本` 落成能跑的测试代码；`控制器`、`子代理` 落成评测用例（用例目录名由 `names` 子命令给出）。不再按落点分批，也不写批次表。`executor`、`change_scope` 怎么判，见[文档模板](文档模板.md)第五节。
- 本条末段一（用例 → 规程的可追溯性，现行第 131 行）改为：落点是 `Test Procedure Specification.json` 的 `procedures[].ordered_tc_refs`——每条规程的 `ordered_tc_refs` 是该规程要执行的测试用例编号的有序列表；规程只靠这一个数组追溯用例，每条用例至少被一条规程的 `ordered_tc_refs` 排到。
- 本条末段二（数据与环境需求，现行第 133 行）改为：任务 b）识别出的测试数据和测试环境需求，分别记入 `Test Data Requirements.json` 的 `data_items[]` 与 `Test Environment Requirements.json` 的 `environment_items[]`——一条数据项一条元素，编号 `DATA-1`、`DATA-2`……；一项环境项一条元素，编号 `ENV-1`、`ENV-2`……。**环境项不是从零想起来：第 0 步判下的测试运行环境就是它的头两条**——一条写测试规程在哪儿跑、一条写被测那侧在哪儿执行，两条默认都是本机；要换到别处就写在该条的 `item_name` 与 `description` 上。这两条由技能判定，在 `Decision Basis.json` 的 `model_decisions` 里记一条，`source` 记 `技能定的`。其余各条再按用例与规程的需要往外补。两份文件各有哪几个键、怎么填，见[文档模板](文档模板.md)第六、七节。
- 本条末段三（现行第 135 行）改为：这两份文件不是孤立的两张清单，编号要拴到用例与规程上去：测试用例的 `input`、`preconditions` 与测试规程的 `startup` 里，凡用到某条数据或某项环境，写编号指代（「按 DATA-3 取」「ENV-1 就位」），不重述内容；用例与规程的 `data_refs`、`env_refs` 里把用到的编号填齐。反过来，一份清单里定义了、却没有任何用例与规程引用的编号，多半是漏了引用。
- 其余任务 b）、d）、e）、f）、注1、注2 保留。

#### 3.3 `六、完整示例` 的改写

保险报价例子沿用（测试依据三段、未规定功能一段保留原意）；按四步把每步的产出改成新格式（键名用 `文档模板.md` 的字段名，值用例子里的年龄值）。各步写法：

- `### 测试依据`：原样保留三段。
- `### 测试完成准则`：改为「测试完成准则为：等价类划分的全部可行覆盖项覆盖率达到 100%，且所有测试用例执行结果均为「通过」。」
- `### 测试模型（TM-1）`：先用原话说明按完成准则建等价类划分测试模型、可用图形或纯文本表示；然后给出 `Test Model Specification.json` 里该模型的 JSON 代码块：`id` `TM-1`、`english_name`（如 `age_equivalence_classes`）、`goal` 一句话、`model_form` `等价类`、`strategy`（`techniques` `["等价类划分"]`、`note` 写完成准则、`variant` `""`）、`classes[]` 11 条——`PART-1`～`PART-11`，每条 5 键：`id`、`stage`（输入类 `输入处理`，输出条件类 `输出处理`）、`group`（分组名，如年龄输入、接受消息、拒绝消息、超额警告、优惠提示、有效输出）、`kind`（`有效` 或 `无效`，按该类是被接受还是被拒绝填）、`condition`（照现行 11 条的文字）。模型之后给一条 `model_trace[]` 元素 JSON：`basis` 写测试依据的出处（如「测试依据 第 1 段」）、`tm_refs` 为 `["TM-1"]`、`note` 写模型取自依据的哪一段。未规定功能一段保留。
- `### 测试覆盖项（TD2）`：把「8 个覆盖项，每条合并多个 PART」改写成 **11 条一对一 TCOV**：`TCOV-1`～`TCOV-11` 分别对应 `PART-1`～`PART-11`，每条 `trace_refs` 一项 `{"tm_ref": "TM-1", "element_ids": ["PART-n"]}`（`element_ids` 长度 1），`technique` 为 `等价类划分`，`variant` 为 `""`，`infeasible_reason` 为 `""`，带 `english_name`（小写下划线，按类内容取，如 `valid_age_range`）与 `description`。给出这 11 条的 JSON 代码块。加一句：原来把多个等价类并进一条覆盖项的写法不再用；一条用例覆盖多个等价类时，在 `coverage_map` 里把这几个覆盖项的 `tc_refs` 都写上这条用例。
- `### 测试用例（TD3）`：保留「只要生成可覆盖全部 11 个测试覆盖项的测试用例，即可实现 100% 等价类划分覆盖率」与多覆盖/精简代价两段原意；用例沿用原 TC-1～TC-14 的 14 条（输入与预期结果照旧；`cases[]` 的键按 `文档模板.md` 第四节给齐），先给一条完整的 `cases[]` 元素 JSON 作样例（TC-1：`id`、`english_name`、`goal`、`preconditions`、`input`、`expected`、`assertion_layer` `落在输出上`、`data_refs` `[]`、`env_refs` `[]`、`pre_tc_refs` `[]`），再列其余 13 条的 `id`、`input`、`expected`。随后给 `coverage_map[]` 的 JSON 代码块，11 行与 TCOV-1～TCOV-11 一一对应，`tc_refs` 写覆盖该覆盖项的用例编号数组：`TCOV-1`（有效输入范围）列 TC-1、TC-7、TC-8、TC-9、TC-10、TC-11；`TCOV-2` 列 TC-2；`TCOV-3` 列 TC-3；`TCOV-4` 列 TC-4；`TCOV-5` 列 TC-5；`TCOV-6`（特殊字符）列 TC-6、TC-12、TC-13、TC-14；`TCOV-7`（接受消息条件）列 TC-1、TC-7、TC-8、TC-9、TC-10、TC-11；`TCOV-8`（拒绝消息条件）列 TC-2、TC-3；`TCOV-9`（超额警告条件）列 TC-7；`TCOV-10`（优惠提示条件）列 TC-1、TC-8；`TCOV-11`（生成有效输出）列 TC-1～TC-14。`common_preconditions` 写与例子相符的公共前置条件（如「报价程序处于可输入年龄的初始状态。」）。
- `### 测试规程（TD4）`：把原来「14 个步骤的简易测试规程（含建立环境、清理并关闭）」改成 `Test Procedure Specification.json` 的一条 `TP-1` JSON 代码块：`id` `TP-1`、`english_name`（如 `run_age_equivalence_cases`）、`goal` 一句话、`executor` `脚本`、`change_scope` `只读`、`startup` 写建立测试环境、`ordered_tc_refs` 列出全部 14 条用例（无孤儿用例；顺序按原步骤的先后：TC-8、TC-9、TC-10、TC-11、TC-2、TC-3、TC-4、TC-5、TC-12、TC-13、TC-14、TC-7、TC-1、TC-6，把原步骤漏掉的 TC-1 与 TC-6 补在末尾）、`relation` 写「与其它规程无依赖，独立执行。」、`stop_and_teardown` 写「用例全部跑完后停止；清理并关闭测试环境，无残留。」、`env_refs` `[]`、`data_refs` `[]`、`pre_tp_refs` `[]`。加一句：建立环境与清理关闭不再排进 `ordered_tc_refs`，写在 `startup` 与 `stop_and_teardown` 里。
- 删去现行「假设 TCOV-1 因执行频次最高，判定为高风险；TCOV-6 同样判定为高风险……需针对 TCOV-1 和 TCOV-6 设计更多测试用例」的旧段，改成：为 TCOV-1 与 TCOV-6 多导了几条用例（TC-8～TC-11 与 TC-12～TC-14），以提高这两个覆盖项的测试充分性（覆盖项不标风险等级）。
- 加一句：本示例只演示四步导出的四份产出（模型、覆盖项、用例与 `coverage_map`、规程），不展开 `Test Data Requirements.json` 与 `Test Environment Requirements.json`；完整六个文件见[文档示例](文档示例.md)。

#### 3.4 逐词检查（改写后不得留在 `流程.md`）

「栏」「各栏」「对应表」「覆盖率自检表」「各批落到哪」「按落点分批」「优先级」「风险优先级」「优先顺序」「改动文件」「numbering-manager」「numbering.py」「numbering.project.json」「stop_condition」「batches」「`status`」「`tp_refs`（不带 `pre_` 前缀的那个键）」「`excluded_reason`」「`infeasible`（不带 `_reason` 的布尔键）」「各批」「批次」。其中 `pre_tp_refs`、`stop_and_teardown`、`infeasible_reason` 是合法键，不在此列。`流程.md` 里不出现 `risk_level` 在覆盖项/用例/规程上的说法。

### 4. 接口、数据结构与状态、处理逻辑与错误、抽象（判据 3～12）

- **公开接口清单（判据 3）**：无。本份改动是参考文档内容，不改模块对外接口；两份 `.md` 文件不对外提供可调用接口。
- **输入输出契约（判据 4）**：无。
- **错误表达（判据 5）**：无。
- **并发安全（判据 6）**：无。
- **接口宽度（判据 7）**：无。
- **数据结构（判据 8）**：改动到的结构是 `文档示例.md` 里展示的六个 JSON 示例内容与 `流程.md` 完整示例里的 JSON 片段，其字段、类型、必填、枚举、序列化规则全部按 `文档模板.md` 的三、四、五、六、七、九节字段表（按总则精确引用并入，不重抄字段表）。本设计定下的示例数据构成：
  - `文档示例.md`：8 个模型（`TM-1`～`TM-8`，覆盖七种 `model_form`，其中边界值两个）、45 条覆盖项（`TCOV-1`～`TCOV-45`，TCOV-36 不可行）、44 条用例（`TC-1`～`TC-44`）、2 条规程（`TP-1` 脚本 39 条用例、`TP-2` 子代理 5 条用例）、1 条数据项（`DATA-1`，`body` 非空）、3 条环境项（`ENV-1`～`ENV-3`）、9 条决策（`DEC-1`～`DEC-9`：`user_decisions` 1 条、`model_decisions` 8 条）；各模型对应范围、档位与 `T` 见第 2.2 节表。
  - `流程.md` 完整示例：1 个等价类模型 `TM-1`（`classes` 11 条 `PART-1`～`PART-11`）、11 条覆盖项 `TCOV-1`～`TCOV-11`（与 `PART-1`～`PART-11` 一对一）、14 条用例 `TC-1`～`TC-14`、1 条规程 `TP-1`（`ordered_tc_refs` 含全部 14 条用例）、`coverage_map` 11 行。
  - 序列化规则：六个文件是 UTF-8 JSON，顶层为 object，键名英文 `snake_case`、文本值中文，枚举全等比较，白名单外的键报未知字段机械错（同 `文档模板.md` 第三节至第七节、第九节与 `requirements.md` 的 `通用特征`、`字段白名单` 行）；示例里的 JSON 代码块都是合法 JSON 对象，能被 `json.loads` 解析。
  - 创建后能不能改：示例文档是参考文档（改回文档需走 git）；示例里的 `model_decisions` 条目只增不改、`user_decisions` 条目可改（同 `文档模板.md` 第九节口径，示例本身只是展示）。
  - 示例内容取值约束：同一编号跨文件一致；`english_name` 全示例唯一；不出现废止键名与具体环境名。
- **状态与转换（判据 9）**：无（示例里的 ATM 会话状态是示例数据，不是模块状态，本份不新增或改动模块状态）。
- **算法与判断顺序（判据 10）**：无（本份没有处理入口与代码）。
- **错误处理（判据 11）**：无。
- **模块内部抽象（判据 12）**：无。

### 5. 全文要求（判据 14、15）

判据 14：本设计与改写后的两份文档不引入模式名或设计手法名（`mattpocock-skills:writing-for-agents` 是技能名，不是设计手法名）；全文没有只给名字、不给说明的模式。
判据 15：本设计不越界：不改模块边界与依赖方向；不写脚本内部算法与脚本代码（阶段 5）；不写或改需求（口径全部引用 `requirements.md` 与 `文档模板.md`）；不写函数体、测试代码与实现步骤。

## What's Left to the Builder

- 具体措辞（导语、注、TC 的 `goal`/`input`/`expected`/`preconditions`、各条 `description`、DEC 的 `decision`/`alternatives`/`rationale`、`english_name`、`strategy.note`）由实施者按本设计第 2、3 节与 `文档模板.md` 的填写口径写；节标题、文件与条目对应关系、编号分段、模型档位与 `T`、条目数、`assertion_layer` 与 `executor` 分配、`pre_tp_refs`/`pre_tc_refs` 关系、DEC 表按本设计。
- 实施时以 `.tmp/tcd-3-2/baseline/` 的六份基线 JSON 为内容底本（临时文件，不入库；若不在，照 `.scratch/test-case-design-json-sources/map.md` 的 `防上下文污染规则（用户明确要求）` 小节的办法从原型页面只抽出六份 `<pre>` 块即可——只取六份 JSON，不读页面其它内容）；基线内容与本设计冲突处按本设计。
- 写 `文档示例.md` 时逐项自查：六个 `json` 代码块 `json.loads` 通过；顶层键集与字段表一致；无废止键（`status`、`batches`、`stop_condition`、`tp_refs`、`excluded_reason`、`infeasible` 布尔、TCOV/TC/TP 与无档位四门模型上的 `risk_level`、覆盖率自检表样、各批落到哪表样）；`risk_level` 只在 TM-1、TM-3、TM-5；各模型 TCOV 的 `variant` 与档位一致；TM-1 `(states × events)` 20 格齐；等价类 1 类 1 TCOV；分类树最小化叶节点双射；组合 4 组合齐；边界值 `(param(B), target_value)` 集合等于 `P`；`coverage_map` 与 `coverage_items` 一一对应、可行 `tc_refs` 非空、TCOV-36 为 `[]`；全部 44 条 TC 都出现在 `TP-1` 或 `TP-2` 的 `ordered_tc_refs` 里且不重复；`executor == "脚本"` 的 TP-1 下全部用例 `assertion_layer == "落在输出上"`；`pre_tc_refs` 无环、`pre_tp_refs` 无环；`DATA-1` 的 `body` 规范化后长度 ≥ 30 且不是任何 TC `input`/`preconditions` 的子串；全示例 `english_name` 唯一且匹配 `^[a-z][a-z0-9_]*$`。
- 写 `流程.md` 时逐项自查：3.4 的旧词表 grep 无命中；`1 类 1 TCOV` 示例覆盖项 11 条且 `element_ids` 单元素；`coverage_map` 11 行；`TP-1` 的 `ordered_tc_refs` 含全部 14 条；JSON 片段能解析；无非 BMP 与 U+FE0F。
- 不做：`3-1`、`3-3` 负责的文件；`SKILL.md`、脚本、`review-criteria.md`、`异常处理.md`；不改字段口径；遇需求缺口停下回需求环节。
