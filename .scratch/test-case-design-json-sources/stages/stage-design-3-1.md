# 实施子阶段 3-1 设计：六个 JSON 字段 schema 与文档模板

本设计开头精确引用它依赖的定稿：

- `.scratch/test-case-design-json-sources/requirements.md` 的 `范围内` 节：`产出本体`、`格式基线`、`通用特征`、`字段白名单`、`档位与值域`、`strategy 与 model_variant_of`、`risk_level`、`覆盖率 100%`、`判定表`（两条）、`状态转移`、`等价类`、`场景与分类树`、`组合`、`边界值`、`规程与 pre_tp_refs`、`规程与 stop_and_teardown`、`executor`、`数据需求`、`DEC`、`编号自管`、`机械检查脚本`、`机械检查范围`、`待办清单与终检`（`DEC.step` 按生产端规则填写一条）各行；
- `.scratch/test-case-design-json-sources/requirements.md` 的 `输入与取值范围` 节：`枚举与值域`、`词表与规则常量`、`审核子代理` 各行；
- `.scratch/test-case-design-json-sources/requirements.md` 的 `改动项与改动边界` 节：`references/文档模板.md` 行；
- `.scratch/test-case-design-json-sources/requirements.md` 的 `怎么算做完` 节：`字段与格式落实` 行；
- `.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节与 `维度` 表（整份不适用，`Status` 为 `ready`）；
- `.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束` 节、`模块清单与职责` 节 `参考文档` 行、`依赖方向` 节 `参考文档` 行、`架构原则与跨阶段约束` 节；
- `.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）；
- `.scratch/test-case-design-json-sources/context/prototype-json-formats.md` 的「1.1 顶层与公共字段表」「1.2 按 model_form 分的模型本体结构字段（均为结构化 JSON，非字符串 DSL）」「1.4 最小骨架示例 JSON」「2.1 `coverage_items[]`（TCOV 覆盖项）字段表」「2.2 `cases[]`（TC 测试用例）与 `common_preconditions` 字段表」「2.3 `coverage_map[]`（TCOV ↔ TC 对应表）字段表」「2.4 最小骨架示例 JSON」「3.1 `procedures[]` 字段表」「3.3 最小骨架示例 JSON」「4 测试数据需求（Test Data Requirements，DATA）」「5 测试环境需求（Test Environment Requirements，ENV）」「6.1 `user_decisions[]` 与 `model_decisions[]` 条目字段表」「6.2 最小骨架示例 JSON」各节（只作基线字段名、类型与顶层键的来源，其顶部阅读索引与 `requirements.md` 冲突处一律以 `requirements.md` 为准）。

## Intent and the why

本实施子阶段改 `plugin/skills/test-case-design/references/文档模板.md`：把它从「六份 Markdown 文档的栏目与写法」改写为「六个 JSON 文件的字段 schema 与填写口径」。

为什么改：需求把测评方案的本体定为六个 JSON 文件（`requirements.md` 的 `产出本体` 行），产出目录不再有 Markdown 文档。模型运行 `test-case-design` 时靠 `文档模板.md` 知道自己要写的每个键叫什么、什么类型、哪些必填、枚举怎么取、每一栏怎么写。现行文档按六份中文文档的栏目组织（「栏」「表」），还带有已经不落 JSON 的「覆盖率自检」表样与「各批落到哪」表样；不改写，模型找不到 JSON 键名，或照旧结构写出白名单外的键。

字段口径的定稿在 `requirements.md`；本设计只定这份文档怎么承载这些口径，不改口径本身。

## Goals, Non-Goals, Anti-Goals

### 设计范围（判据 1）

- 模块：`architecture-design.md` 的 `模块清单与职责` 节 `参考文档` 行所列的参考文档模块；本次只改其中的 `plugin/skills/test-case-design/references/文档模板.md` 一份。
- 负责的事：给模型一份按六个 JSON 文件组织的字段模板与填写口径文档。
- 高层设计不适用：`high-level-design.md` 的 `适用性` 节写明「本层不适用」（`Status: frozen`），本份不引用场景步骤编号，不新建、不修改高层子文档。
- 处理范围（需求条目位置）：`requirements.md` 的 `改动项与改动边界` 节 `references/文档模板.md` 行。
- 输入：`requirements.md` 的 `范围内` 节各字段口径行；`context/prototype-json-formats.md` 的基线字段表（字段名、类型与顶层键的来源）；现行 `文档模板.md` 中仍然成立的写法要求。
- 输出：改写后的 `plugin/skills/test-case-design/references/文档模板.md`。
- 输入输出与需求描述一致：需求给的是字段口径与要保留的写法要求，本设计产出的就是按它们写成的一份文档。

### Goals

1. 新文档按六个 JSON 文件分节，每份文件一节；模型读一节就能填一份文件。
2. 保留现行文档仍然成立的写作要求：通用信息与唯一标识符、英文名形制、前置条件、输入、预期结果、判据层级、数据项与重置需求、环境项、决策依据的写法与只增不改规则。
3. 按 `requirements.md` 的口径写全每个字段：白名单、类型、必填、枚举与形制、`strategy` 3 键与档位取数（`model_variant_of`）、`risk_level` 只在三门模型、`risk_level` 不出现在 TCOV/TC/TP、覆盖率不写进 JSON、判定表桩键完备、状态转移 `events` 与 `valid`、等价类 1 类 1 TCOV 双射、场景与分类树、组合 `forbid` 与不可行项、边界值 `param` 与 `target_value`、`procedures[]` 12 键、`pre_tp_refs`、`stop_and_teardown`、`executor` 裸三值与落成形态、`data_items[]` 5 键含 `body`、`DEC` 两数组 6 字段连号与订正/撤销前缀、`DEC.step` 生产端归属、第 0 步测试运行环境口径。
4. 每份文件节末给一份最小骨架 JSON（一个条目、全部键出现）；完整示例由 `文档示例.md` 承接（3-2 改）。

### Non-Goals

- 不改 `文档示例.md`、`流程.md`、`覆盖率与完成准则.md`、`技术选型与组合.md`、`技术/*.md`（属 3-2、3-3）。
- 不改 `SKILL.md`、`review-criteria.md`、`异常处理.md`、`scripts/`、`numbering.json`（属阶段 4～6）。
- 不写脚本，不定机械检查规则编号与词表（阶段 5）；文档不抄词表，完整词表指向 `check_docs.py --rules`。
- 不新定字段、不改口径；发现需求缺口停下回需求环节。

### Anti-Goals

- 新文档残留旧的 Markdown 产出表样或已废结构：「覆盖率自检」表、「各批落到哪」表、两张 Markdown 对应表、`status`、`batches`、`stop_condition`、`tp_refs`、`excluded_reason`、`infeasible`、TCOV/TC/TP 上的 `risk_level`、无档位四门模型上的 `risk_level`。
- 文档里出现白名单外的键名，或把白名单外的字段写成可选。
- 文档里出现码点大于 U+FFFF 的字符或 U+FE0F。
- 把脚本内部规则（词表、规则编号）抄一份进文档，形成两处维护。
- 引入模式名或设计手法名（判据 14）；写其它层的内容（判据 15）。

## Constraints

### 上层约束的承接（判据 2）

| 上层约束（位置） | 本设计的做法 |
|:---|:---|
| `architecture-design.md` 的 `模块清单与职责` 节 `参考文档` 行：参考文档的对外暴露面是若干文件名，`文档模板.md` 是其中之一 | 只改 `文档模板.md` 的内容，不改文件名，不增删模块清单与对外暴露面 |
| `architecture-design.md` 的 `依赖方向` 节 `参考文档` 行：参考文档依赖谁为「无」 | 新文档不描述脚本内部模块，不写 `scripts/tcd/` 下的模块名；为说明填写口径提到脚本命令名，属于使用者敲的命令，不构成模块依赖 |
| `architecture-design.md` 的 `外部强加的约束` 节：技能以插件形态分发，`plugin/` 整目录拷贝；技能文本由 Claude Code 里的模型阅读执行；技能文本不得出现码点大于 U+FFFF 的字符与 U+FE0F | 设计、模板与说明全写进 `文档模板.md`，不新建额外文件放进 `plugin/`；文字写给模型读，参照 `mattpocock-skills:writing-for-agents` 的写法；写完全文扫描非 BMP 与 U+FE0F |
| `architecture-design.md` 的 `架构原则与跨阶段约束` 节：六个 JSON 文件名固定；`Test Data Requirements.json` 的 `data_items[].body` 为落成逐字照抄的唯一来源；规则常量只在 `vocab.py`（阶段 5），本阶段不写脚本 | 文档写明六个固定文件名与 `body` 的唯一来源口径；文档不复制词表与规则编号，完整词表指向 `check_docs.py --rules` |
| `architecture-design.md` 的 `外部强加的约束` 节：版本号随 `plugin/` 改动在阶段 6 抬起 | 本份不改版本号 |
| `high-level-design.md` 的 `适用性` 节：本层不适用（`Status: frozen`） | 本份不按场景步骤写输入输出，不新建、不修改高层子文档 |

### 非功能约束的详细层应对（判据 13）

无适用约束。依据：`nonfunctional-requirements.md` 的 `Status` 节写 `ready`，正文写「本需求不涉及非功能约束」，`维度` 表四行均判「不适用」，末句写数据规模、性能上限、并发与超时、资源边界、失败与重试五类约束均无适用条目。

## Approaches

考虑过三个做法：

- **方案 A（选中）**：按六个 JSON 文件重组。一、通用信息；二、唯一标识符与英文名；第三至第七节与第九节各对应一份 JSON 文件（模型、用例、规程、数据、环境、决策依据），每节写顶层结构、字段表、填写口径、最小骨架；第八节保留「对应表」一节，只说明两张对应表在 JSON 中的落点（`model_trace` 见第三节、`coverage_map` 见第四节，字段表与口径写在那两节）。原「覆盖率自检」「各批落到哪」删除，落成形态写进 `executor` 口径。
  - 代价：与原文档结构差别大；3-1 完成后 `文档示例.md`、`流程.md`、`覆盖率与完成准则.md` 等仍用旧的「栏/表」说法，要等 3-2、3-3 同步。
- **方案 B**：保留原九节中文结构，逐节在「栏目」旁标注 JSON 键名与结构。代价：模型要自己把「栏」翻成 JSON 键；「对应表」「覆盖率自检」「各批落到哪」在 JSON 里没有对应物，留着会教出旧结构，删了又不合「保留原节」；文档里两套概念并存。
- **方案 C**：用 JSON Schema 文件描述字段，文档只写填写口径并引用 schema。代价：需求没有列 JSON Schema 文件，新增文件改变技能包文件清单；JSON Schema 给模型读不如字段表直白；字段、类型、必填、缺省仍要在这份文档说清。

选 A：产出本体是六个 JSON 文件，文档按文件分节与产出一一对应，模型读一节写一份文件；旧结构能整段去掉，不留两套概念。B、C 不采用。

## The Parts of the How They Decided as They Decided Them

### 1. 新文档的章节结构

一级标题 `# 文档模板`。

头部（`# 文档模板` 之后、第一节之前）：
- 原开头说明段改写为：本文定下六个 JSON 文件的字段名、结构与填写口径，是 `文档示例.md` 与主流程产出说明的依据，不另造字段名；技术文件里的算例简表是给读者看过程的简表，不是产出样式，产出照本文第三至第七节、第九节的字段表填。
- 六份文件与中文名、文件名的对应表保留，文件名改为 `.json` 的六个（`.scratch/test-case-design-json-sources/requirements.md` 的 `产出本体` 行）。
- 保留「前五份记结论，第六份记过程——理由与写法见第九节」句（第九节仍是决策依据）。
- 加一句：第三至第七节与第九节各对应一份 JSON 文件，一节一份；第八节说明两张对应表在 JSON 中的落点。

九节标题固定为：

1. `## 一、通用信息`
2. `## 二、唯一标识符与英文名`
3. `## 三、测试模型规格说明（Test Model Specification.json）`
4. `## 四、测试用例规格说明（Test Case Specification.json）`
5. `## 五、测试规程规格说明（Test Procedure Specification.json）`
6. `## 六、测试数据需求（Test Data Requirements.json）`
7. `## 七、测试环境需求（Test Environment Requirements.json）`
8. `## 八、对应表与追溯`
9. `## 九、决策依据（Decision Basis.json）`

节号沿用现行文档的编号：第五节仍是测试规程规格说明、第九节仍是决策依据，与 `requirements.md` 的 `references/文档模板.md` 行、`待办清单与终检` 行里「第五节」「第九节」的引用位置一致；原第八节「对应表格式」改为第八节「对应表与追溯」（见下文第 8 条），原第九节决策依据保持第九节。

第三至第七节与第九节每节按同一顺序写五块：

1. 开头一句：这份文件装什么、顶层键是哪几个。
2. 顶层结构表：列 `键 | 类型 | 必填 | 取值 / 形制`。
3. 字段表：按对象每张表列 `键 | 类型 | 必填 | 取值 / 形制`。类型用 `string`、`number`、`boolean`、`string[]`、`object`、`array[object]`、`array[string]`；「必填」写「必填」或条件（如「仅分类树、组合、状态转移三门的模型必填」「仅边界值 TCOV 必填」「`基本选择` 档必填」）；「取值 / 形制」写枚举（顿号分隔）、正则、编号前缀、`""` 表示无值、`[]` 表示空数组。
4. 填写口径：字段名起头的条目（如 ``- **`input`**：……``），写含义与怎么写；枚举只在字段表列一次，填写口径不重抄；原文档对应栏的写作要求尽量原句保留，只把栏名换成字段名。
5. 节末「最小骨架」：一个 `json` 代码块，给该文件一个代表性条目，展示这个条目的全部公共键与所选形态的必填键；条件键按所选条目是否满足条件出现。每节只放这一份骨架，不为多种形态各放一份。

最小骨架的选定形态与键（本设计的定）：Model 文件取状态转移模型一条（展示 `models[]` 公共键、`strategy` 3 键、`risk_level` 与状态转移专属的 `states`/`events`/`transitions`）加 `model_trace` 一条；Case 文件取一条非边界值 TCOV（不出现 `target_value`）、一条 TC、`common_preconditions`、一条 `coverage_map`；Procedure 文件取一条 `procedures` 12 键；Data 文件取一条 `data_items` 5 键；Env 文件取一条 `environment_items` 4 键；DEC 文件取 `user_decisions` 一条与 `model_decisions` 一条各 6 键。其余六种 `model_form` 的专属字段、`target_value`、`base_values` 不另给骨架，由字段表给出；「全部键出现」按所选条目形态的键集判，不要求七种模型形态同现。

**字面值与词表的边界（本设计的定）**：`requirements.md` 的 `范围内` 节已写明的字段级字面值、阈值、前缀、枚举（如 `infeasible_reason` 空壳词表 `{无, 没有, 不适用, N/A, n/a}`、`DEC.alternatives` 的禁用值 `无`/`没有`/`无其他`/`N/A`/`-`、`description` 的 `正文见下面`/`正文见下`、`body` 阈值 30、`订正 DEC-<n>：`/`撤销 DEC-<n>：`）属于字段填写口径，写进对应字段条目；`vocab.py` 的完整词表（禁用词右列全表、泄露词、模糊词、转述词、借口词全表）与规则编号不抄，文档写一句「机械检查的完整词表与规则以 `check_docs.py --rules` 为准」。`requirements.md` 的 `机械检查范围` 行里与各字段相关的结构约束都要在对应字段口径里有一句简短陈述（例如判定表不可行通配规则不得覆盖具体可行规则、`N-switch` 只在 `valid == true` 的转换上枚举、每个 `TM` 至少被一条 `model_trace` 引用、模型内部元素 `id` 唯一），不写规则编号。

### 2. 第一、二节的改写

`## 一、通用信息`：
- 保留原内容：8 项通用信息只收唯一标识符、7 项不收的表格与理由、唯一标识符收的例外理由；把「文档」改为「六个 JSON 文件」或「条目」。
- 不加新内容。

`## 二、唯一标识符与英文名`：
- 编号方案表保留（7 个对象与编号写法，照原表）。
- 发号规则保留：不跳号、空号不回收、编号生存周期内不改、引用写全编号；`DEC` 例外（1 起连号，见第九节）。
- 「号由编号技能发，不自己推算」段改写：
  - 号由本技能的编号子命令发，不自己推算：写条目前跑一次 `python scripts/check_docs.py issue <产出目录> <前缀> --count <这批要几个>`，照它打出来的号写；它每次现读产出目录的六个 JSON 里已经定义过的条目，取最大号加一，不另存台账；号不回收。命令与子命令契约见 `requirements.md` 的 `编号自管` 与 `机械检查脚本` 行；不写 `numbering-manager`。
  - 跟随项目编号惯例的说明：项目已有编号惯例就跟随惯例，没有就用这套；跟随惯例时用可选配置文件 `numbering.json` 只声明项目自定义的额外编号前缀系列，产出目录可选放一份、不强制复制，默认编号系列与前缀规则内置（写法见 `SKILL.md`）。原 `numbering.project.json` 与 `--config` 参数写法删去。
  - 「数据项与环境项不冠 `TD`／`TE` 前缀」保留。
- 英文名：
  - 原「英文名写在哪」表改为一句：每个对象条目的键是 `english_name`（string）；`Decision Basis.json` 的条目不给英文名。
  - 形制（小写字母起头，只含小写字母、数字、下划线）、只写名字本身不带编号、必填不留空、照 `goal` 或 `description` 字段取，保留原意。
  - 「决策依据那份不给英文名」的理由保留；「两张对应表（见第八节）不加这一栏」改为「`model_trace` 与 `coverage_map` 没有 `english_name` 键」。

### 3. 第三节 `Test Model Specification.json`

顶层键表：`models`（`array[object]`，必填）、`model_trace`（`array[object]`，必填）。

`models[]` 公共字段表：

| 键 | 类型 | 必填 | 取值 / 形制 |
|:---|:---|:---|:---|
| `id` | string | 必填 | `TM-<n>` |
| `english_name` | string | 必填 | `^[a-z][a-z0-9_]*$` |
| `goal` | string | 必填 | 非空 |
| `model_form` | string | 必填 | `状态转移`/`判定表`/`分类树`/`等价类`/`组合`/`边界值`/`场景` |
| `strategy` | object | 必填 | 3 键，见下表 |
| `risk_level` | string | 仅 `分类树`/`组合`/`状态转移` 三门模型必填 | `高`/`中`/`低` |
| 专属字段 | 见 `model_form` 专项表 | 按 `model_form` | 见下文 |

`strategy` 字段表（3 键）：

| 键 | 类型 | 必填 | 取值 / 形制 |
|:---|:---|:---|:---|
| `techniques` | array[string] | 必填 | 单元素，等于该 `model_form` 对应的技术全称 |
| `note` | string | 必填 | 非空；不得是纯技术名拼接（机械检查查空壳） |
| `variant` | string | 必填 | 分类树：`最小化`/`最大化`；状态转移：`全状态`/`全转移`/`0-switch`/`<N>-switch`（全串匹配 `^(全状态\|全转移\|0-switch\|[1-9]\d*-switch)$`，写 `1-switch` 等具体值）；组合与其他四门：`""` |

`model_form` 与技术全称对应：`状态转移` → `状态转移测试`；`判定表` → `判定表测试`；`分类树` → `分类树方法`；`等价类` → `等价类划分`；`组合` → `组合测试`；`边界值` → `边界值分析`；`场景` → `场景测试`。

档位（`model_variant_of`）的填写口径：一个模型的档位从哪里读——`组合` 读顶层 `strength`（此时 `strategy.variant` 为 `""`）；`分类树`、`状态转移` 读 `strategy.variant`；其余四门 `strategy.variant` 为 `""`、档位为 `""`。`TCOV.variant` 与所指向模型的档位一致（见第四节）。

七种 `model_form` 的专属字段（每门一张字段表）：

- **状态转移**：`states`（`string[]`，必填，非空不重复）；`events`（`string[]`，必填，非空不重复）；`transitions`（`array[object]`，必填），元素 7 键：`id`、`from`、`event`、`guard`、`to`、`action` 为 string，`valid` 为 boolean。填写口径：`(states × events)` 每格至少一条转换，`guard` 可多分支；`from`/`to` 取 `states` 的状态名，`event` 取 `events` 的事件名；`valid:false` 是无效或空转移条目，不是不可行——`全转移` 档里 `valid:false` 转换对应的 TCOV 默认可行、必须挂 TC，不得以「规格上的无效转移」为由写 `infeasible_reason`（只有测试上客观无法执行才可标不可行并写理由）。
- **判定表**：`condition_stubs`（`array[object]`，必填、非空），元素 3 键 `{id, name, values}`（`values` 非空不重复 `string[]`）；`action_stubs`（`array[object]`，必填、非空），元素 2 键 `{id, name}`；`rules`（`array[object]`，必填），元素 5 键 `{id, conditions, actions, infeasible_reason, merged_note}`。填写口径：桩 `id` 模型内唯一非空、`name.strip()` 非空；每条规则的 `conditions` 键集等于全部 `condition_stubs[].id`、`actions` 键集等于全部 `action_stubs[].id`（缺键、多键报错，不补 `"-"`）；`conditions[k]` 取对应桩的 `values` 或 `"-"`（含 `"-"` 时 `merged_note.strip()` 非空）；可行规则 `actions[k]` 只取 `"Y"`/`"N"`（禁 `"-"`），不可行规则取 `"Y"`/`"N"`/`"-"`；按 `condition_stubs` 声明顺序取条件取值元组，两条规则元组相同报重复；`infeasible_reason` 可行严格 `""`，不可行非空（去空白后不在空壳词表 `{无, 没有, 不适用, N/A, n/a}`、不命中借口词表）；不可行规则不导 TCOV、不被任何 TCOV 的 `trace_refs` 指向；可行规则与指向该模型的可行 TCOV 双射。
- **分类树**：`tree`（`object`，必填），递归节点 `{id, label, children}`：`id`、`label` 为 string，`children` 为 `array[object]`；根 `id` 为 `ROOT`，叶节点 `children` 为 `[]`；全树节点 `id` 唯一；`strategy.variant` 取 `最小化` 或 `最大化`。
- **等价类**：`classes`（`array[object]`，必填），元素 5 键 `{id, stage, group, kind, condition}`（`stage` 取 `输入处理`/`内部处理`/`输出处理`；`kind` 取 `有效`/`无效`；均 string）。
- **组合**：`strength`（string，必填，`完全组合`/`成对`/`单一选择`/`基本选择`）；`parameters`（`array[object]`，必填、非空），元素 3 键 `{id, name, values}`（`name` 非空唯一且不含 `=`；`values` 非空无重复 `string[]`）；`constraints`（`array[object]`，必填，可空数组），元素 3 键 `{id, forbid, reason}`（`forbid` 为 `{参数名: 取值}` 对象；空对象或参数名、取值不在定义内报错）；`base_values`（`object`，可选，`基本选择` 档必填；有则键集等于全部参数名集）。`成对` 要求参数数不少于 2。
- **边界值**：`boundary_method`（string，必填，`二值边界`/`三值边界`）；`classes`（`array[object]`，必填），元素 6 键 `{id, name, min, max, step, param}`（`min`/`max`/`step` 为 number，`min <= max`、`step > 0`；`param` 为 `strip()` 非空 string，同一物理参数的全部区间共用）；`boundaries`（`array[object]`，必填），元素 4 键 `{id, class_id, side, value}`（`class_id` 属 `classes[].id`；`side` 取 `lower`/`upper`；`lower` 的 `value` 等于所属类的 `min`，`upper` 的等于 `max`；同 `class_id` 同 `side` 两条报重复；每个类至少一条 `boundaries[]` 引用）。
- **场景**：`actors`（`array[object]`，必填），元素 2 键 `{id, name}`；`steps`（`array[object]`，必填），元素 3 键 `{id, actor, action}`；`scenarios`（`array[object]`，必填），元素 4 键 `{id, kind, title, step_ids}`（`kind` 取 `主场景`/`备选场景`；`step_ids` 引用 `steps[].id`；`actor` 引用 `actors[].id`）。

`model_trace[]` 字段表：`basis`（string，必填）；`tm_refs`（`string[]`，必填，引用 `models[].id`，数组内不重复）；`note`（string，必填，可为 `""`）。填写口径（原第八节「依据 → 模型」表）：`basis` 写依据的出处，依据文档名加条目号或段落名；`tm_refs` 写照这段依据建出来的模型编号，一个模型照多处依据建就写多行、一行一处依据；`note` 写这个模型取自这段依据的哪一部分、覆盖它的哪个方面。

填写口径（原第三节各条迁移）：

- `goal`：原「目标」条——写这个模型关注测试项的哪一部分；测试模型只描述测试项的一个方面，不写全貌。
- `risk_level`：仅三门模型写，必填；照主流程第 0 步判下的风险信息写，不随手标高低；只用于选档（高风险的模型建得更细、选高档，低风险可选低档）；其余四门模型不写该键（写了报未知字段）。
- `strategy.techniques`：单元素，等于该 `model_form` 对应的技术全称。
- `strategy.note`：原「测试策略摘要」——写清用了哪门技术、怎么组合、测试完成准则；组合写明分工（谁为谁提供输入、哪门技术补哪类缺陷）；不空着；完成准则统一为「所选档位全部可行覆盖项 100%」（`requirements.md` 的 `覆盖率 100%` 行）；「测试是自动化执行还是人工执行」不写在这里（写 `procedures[].executor`）。
- `strategy.variant` 与组合的 `strength`：取值见字段表；按 `model_variant_of` 口径。
- 模型本体各 `model_form` 字段的口径见上面的专项表。
- 删除原「测试模型」里「可用自然语言、形式化语言、表格、图形或其他适当格式」的表示法说明；「判定表当模型时，每条规则要能单独读出来」改写为 `rules[]` 的口径（`merged_note` 写清合并列覆盖哪几种组合，`infeasible_reason` 写为什么不可行，`conditions`/`actions` 按桩 id 键名单独读出）。
- 其余与本文件有关的结构约束按 `requirements.md` 的 `机械检查范围` 行写进字段口径（不写规则编号）：每个 `TM` 至少被一条 `model_trace` 的 `tm_refs` 引用；模型内部元素 `id` 在所属模型内唯一非空（`transitions`、`rules`、`boundaries`、`scenarios`、`steps`、`actors`、`parameters`；`classes` 在等价类、边界值内唯一；分类树全树节点 `id` 唯一）；判定表不可行通配规则不得覆盖具体可行规则；`trace_refs` 的 `element_ids` 在自身 `tm_ref` 指向的模型内存在；`scenarios[].step_ids`、`steps[].actor`、`boundaries[].class_id` 的引用存在。

最小骨架：状态转移模型一条（含 `states`、`events`、`transitions` 一条带 `valid`、`strategy` 三键、`risk_level`）加 `model_trace` 一条；展示公共键、`strategy` 3 键、`risk_level` 与状态转移专属键，其余六种 `model_form` 的专属字段不另给骨架。

### 4. 第四节 `Test Case Specification.json`

顶层键表：`coverage_items`（`array[object]`，必填）；`cases`（`array[object]`，必填）；`common_preconditions`（string，必填，无则 `""`）；`coverage_map`（`array[object]`，必填）。

`coverage_items[]` 字段表（8 键，无 `risk_level`）：

| 键 | 类型 | 必填 | 取值 / 形制 |
|:---|:---|:---|:---|
| `id` | string | 必填 | `TCOV-<n>` |
| `english_name` | string | 必填 | `^[a-z][a-z0-9_]*$` |
| `description` | string | 必填 | 非空 |
| `technique` | string | 必填 | 七门技术全称之一 |
| `variant` | string | 必填 | 按 `model_variant_of`；无档位四门 `""` |
| `trace_refs` | array[object] | 必填 | 元素 `{tm_ref, element_ids}`：`tm_ref` 为 `TM-<n>`，`element_ids` 为 `string[]` |
| `infeasible_reason` | string | 必填 | 可行严格 `""`；不可行非空写理由 |
| `target_value` | number | 仅边界值 TCOV 必填 | 目标边界点值；非边界值 TCOV 不写该键（写了报未知字段） |

`cases[]` 字段表（10 键，无 `risk_level`）：`id`（`TC-<n>`）、`english_name`、`goal`、`preconditions`、`input`、`expected` 均 string 必填；`assertion_layer`（string，必填，`落在输出上`/`要读执行过程`）；`data_refs`（`string[]`，必填，引用 `DATA-<n>`）；`env_refs`（`string[]`，必填，引用 `ENV-<n>`）；`pre_tc_refs`（`string[]`，必填，引用 `TC-<n>`；无则 `[]`）。

`coverage_map[]` 字段表（2 键）：`tcov`（string，必填，`TCOV-<n>`）；`tc_refs`（`string[]`，必填，引用 `TC-<n>`；无则 `[]`）。

填写口径：

- TCOV `description`：原「描述」条——按导出它所用的那门技术，写预期由测试用例覆盖的那个属性；例如有效类还是无效类、哪条状态转换、判定表哪条规则、分类树哪个类别；附带信息也写这一栏。
- `technique`：等于所指向模型的 `strategy.techniques[0]`；同一 TCOV 不跨不同 `model_form`。
- `variant`：按 `model_variant_of(m)`（见第三节）：组合取 `strength`；分类树取 `最小化`/`最大化`；状态转移照 `^(全状态|全转移|0-switch|[1-9]\d*-switch)$`；其余四门 `""`；与 `trace_refs` 每个指向模型的档位严格相等。
- `trace_refs`：`tm_ref` 指向模型编号；`element_ids` 随技术写：状态转移——`0-switch` 为 `valid == true` 的转换 `id`、`全转移` 为全部 `transitions[].id`（含 `valid:false`）、`全状态` 为 `states` 的状态名、`N-switch` 只在 `valid == true` 的转换上按 `t[i].to == t[i+1].from` 枚举 `N+1` 步有序转换 `id` 序列（`element_ids` 长度 `N+1`，数组内不重复豁免，不要求每个有效转换都出现在某条序列中，枚举超 10 万退 2 报告）；判定表为可行规则 `id`（与指向该模型的可行 TCOV 双射，单条 TCOV 的 `element_ids` 长度 1）；分类树 `最小化` 为叶节点 `id`（与叶双射）、`最大化` 按 `ROOT` 每个直接子分类取 1 个叶 `id`；等价类为单个 `classes[].id`（1 类 1 TCOV 双射，全部 TCOV 的 `element_ids` 单元素集合等于 `classes[].id` 全集）；组合为 `"参数名=值"` 字符串（按第一个 `=` 切分，同 TCOV 内参数名不重复；单条形状按档位：`单一选择` 1 个、`成对` 2 个不同参数、`完全组合` 覆盖全部参数、`基本选择` 覆盖全部参数且取值不等于 `base_values` 的参数至多 1 个）；边界值为单个 `boundaries[].id`（长度 1）；场景为单个 `scenarios[].id`（双射）。
- 覆盖率：两层硬查——第①层，每条可行 TCOV 的 `coverage_map[].tc_refs` 非空、每条不可行 TCOV 的 `tc_refs == []`；第②层，按 `model_variant_of(m)` 核对可行 TCOV 键集等于期望键集去不可行键集。各技术期望全集按 `requirements.md` 的 `判定表`、`状态转移`、`等价类`、`场景与分类树`、`组合`、`边界值` 各行；`T`/`N`/`C` 不写进 JSON，由 `check_docs.py` 报告输出。
- `infeasible_reason`：可行严格 `""`；不可行非空；不可行规则不导 TCOV；组合撞 `constraints[].forbid` 的键必须在清单且 `infeasible_reason` 非空；不可行理由成立性由语义审核（`5.2`）审。
- `target_value`：仅边界值 TCOV 必填（number）；`target_value` 属于该边界点生成的点值；全部边界 TCOV 的 `(param(B), target_value)` 两两不同且集合恰等于点值全集 `P`；点值生成规则照 `requirements.md` 的 `边界值` 行（二值、三值两套；数值先 `Decimal(str(x))` 转十进制精确比较；同一重复点可由同参数两个边界生成时挂任一个合法）。
- `goal`：原「目标」条——测试重点与目标，一句话说清它要验证什么，通常直接当用例标题用。
- `preconditions`：原「前置条件」条全文保留——执行这条用例所需的测试环境状态、测试数据与特殊约束；用编号指代（如「样本 DATA-7」「ENV-2 那台机器」），不重述内容；事实住在代码里（桩、函数、配置项）写清住处，不列清单、不贴代码。
- `input`：原「输入」条全文保留——写到能原样摆出这次输入为止（被测的是脚本就写命令行，被测那侧靠模型跑就把用户会说的那句话原样写出来，不写成「用户提出：……」的转述）；操作之间有先后关系的写明；数据按编号指代（「按 DATA-3 取」）。
- `expected`：原「预期结果」条全文保留——逐条给预期值，必要时带允许误差范围；每一条都要翻得成「做到了／没做到」，含糊说法改写成能判的；每一条还要翻得回依据，依据含糊就退回用户确认或写进决策依据，依据没写到就记「依据未规定这一处」；写下的具体数值用真跑得起来的代码从实际摆出的输入上算出来再抄；不点名判据落成后放在哪个文件、哪个目录（哪类词算那种约定，引 `SKILL.md` 的「六份里不许出现的东西」）；改「写在栏里」为「写在 `expected` 里」。
- `assertion_layer`：原「判据落在哪一层」条——两个取值：`落在输出上`（比一比测试项吐出来的东西就有结论：命令输出、退出码、盘上落下的文件）、`要读执行过程`（看它跑起来一路做了什么：跑了哪条命令、派没派子代理、写了哪个文件）；写在用例上不只写在规程上。
- `data_refs`、`env_refs`、`pre_tc_refs`：引用编号的字符串数组，无则 `[]`。
- `common_preconditions`：多条用例共用的公共前置条件写这里一次，`preconditions` 不重复；无则 `""`。
- `coverage_map`：一条 TCOV 一行，覆盖全部 TCOV 且与 `coverage_items` 一一对应；`tcov` 写 TCOV 编号；`tc_refs` 写覆盖这条 TCOV 的用例编号数组；可行 TCOV 非空，不可行 TCOV 为 `[]`；可行 TCOV 还等着补用例时 `tc_refs` 暂时为空数组，会被机械检查报出；一条 TC 覆盖多条 TCOV（最小化方式）就在对应各行的 `tc_refs` 里都写这条 TC；不写状态列（无 `status` 键，可行还是不可行看 TCOV 的 `infeasible_reason`），不重复描述，不加 `english_name`。
- 删除：TCOV 的 `risk_level` 字段与「完成准则低于 100% 时按它挑子集、高风险覆盖项多导用例」句；「覆盖项数量过多或变动性过高……改用工具建立对应关系」句；「覆盖率自检」小节及其表格。
- 新增一句：本文件不写覆盖率 `T`/`N`/`C`，覆盖率与两层 100% 检查由 `check_docs.py` 报告输出，计算口径见 `覆盖率与完成准则.md`（3-3 改）。
- 其余与本文件有关的结构约束按 `requirements.md` 的 `机械检查范围` 行写进字段口径（不写规则编号）：`coverage_map` 与 `coverage_items` 一一对应、每条 `TC` 至少出现在一行 `coverage_map.tc_refs`、`coverage_map[].tc_refs` 无悬空 TC、`pre_tc_refs` 无环且显式前置顺序成立、`ordered_tc_refs` 非空无重复且无孤儿 TC、`trace_refs` 的 `element_ids` 在自身 `tm_ref` 指向的模型内存在、`element_ids` 内不重复（`N-switch` 豁免）、`model_trace[].tm_refs` 不悬空。

最小骨架：`coverage_items` 一条（非边界值 TCOV，不出现 `target_value`；含 `trace_refs`、`infeasible_reason`、`variant`、`technique`）、`cases` 一条（含 `data_refs`、`env_refs`、`pre_tc_refs`、`assertion_layer`）、`common_preconditions`、`coverage_map` 一条；展示这些条目的全部必填键，`target_value` 不另给骨架。

### 5. 第五节 `Test Procedure Specification.json`

顶层键表：仅 `procedures`（`array[object]`，必填）；顶层多一键报未知字段。

`procedures[]` 字段表（12 键）：

| 键 | 类型 | 必填 | 取值 / 形制 |
|:---|:---|:---|:---|
| `id` | string | 必填 | `TP-<n>` |
| `english_name` | string | 必填 | `^[a-z][a-z0-9_]*$` |
| `goal` | string | 必填 | 非空 |
| `executor` | string | 必填 | `脚本`/`控制器`/`子代理`（裸值，全等比较） |
| `change_scope` | string | 必填 | `只读`/`会写` |
| `startup` | string | 必填 | 非空 |
| `ordered_tc_refs` | array[string] | 必填 | 非空无重复，引用 `TC-<n>` |
| `relation` | string | 必填 | 非空 |
| `stop_and_teardown` | string | 必填 | 非空 |
| `env_refs` | array[string] | 必填 | 引用 `ENV-<n>`，无则 `[]` |
| `data_refs` | array[string] | 必填 | 引用 `DATA-<n>`，无则 `[]` |
| `pre_tp_refs` | array[string] | 必填 | 引用 `TP-<n>`，无则 `[]` |

填写口径：

- `goal`：原「目标」条——一句话写这条规程的重点或目标，通常直接当标题用；删除「标题以规程编号起头」「自检按标题的第一个词认这条规程从哪儿起、到哪儿止」两句（JSON 用 `id` 认规程）。
- `executor`：原「执行器」条——`脚本`（不用模型：跑命令、比退出码与盘上的文件就有结论）、`控制器`（要模型跑，但模型只照规则读盘上的东西、按规则分流，不派子代理，整条规程在同一轮对话里跑完）、`子代理`（要模型跑，而且要派子代理真去执行，会花掉子代理额度）；每条规程都要填；取值严格裸三值，不带括号说明；补充跑法写 `goal` 或 `startup`。**落成形态并入本栏**：`脚本` 落成能跑的测试代码；`控制器`、`子代理` 落成评测用例，用例目录名由 `names` 子命令给出（格式与位次规则见 `SKILL.md`）；`executor == "脚本"` 的规程下全部 TC 的 `assertion_layer` 为 `落在输出上`（单向配对：`控制器`、`子代理` 混排 `落在输出上` 合法）。
- `change_scope`：原「改动文件」条——`只读`（规程执行当中只读测试项、比一比结果，不改它）、`会写`（规程执行当中会改动测试项：写它的文件、推进它的状态；一处会写整条标 `会写`）；为跑这条规程而做的环境与数据准备不算，收尾复位那一栏不参与判定；判据一句话：规程执行当中，测试项有没有被动过？
- `startup`：原「启动」条——执行本规程中的测试用例之前必需的准备动作，通常是把第一条用例的前置条件摆好所需的那几步；用编号指代环境与数据要素；事实住在代码里照 `preconditions` 的指代写法。
- `ordered_tc_refs`：原「有序执行测试用例」条——按执行顺序排列本规程要跑的测试用例；可定义顺序允许变动的程度；两条用例之间添加的准备前置条件操作写在这里，写在它服务的那条用例前面；非空无重复；每个 TC 至少被一条规程排到（无孤儿 TC）。
- `relation`：原「与其他规程的关系」条——自然语言写与其他规程的依赖关系：哪几条在它之前执行、哪几条与它同时执行、哪几条在它之后执行。
- `pre_tp_refs`：只装必须先于本 TP 执行的前序依赖规程编号（不含自身、后继、并行）；无则 `[]`；引用存在、不重复、依赖无环、跨 TP 的 `pre_tc_refs` 传递前序由脚本查。
- `stop_and_teardown`：原「停止与结束」条——写有序停止执行本规程所需的操作，以及执行完毕后的收尾操作（例如终止记录、把测试数据库复位）；非空 string；写有序停止动作与收尾、复位、清理动作，或如实写无残留；不得只写触发阈值条件。
- `env_refs`、`data_refs`：引用编号数组，无则 `[]`。
- 删除：`risk_level` 栏；「各批落到哪」整节（含分批表、分批准则、分界规则、用例目录名四段的格式说明、字母序与 `--case`、超过 99 条改三位、`names` 命令细节、同一条用例被两条规程排到落成两个目录）。

最小骨架：`procedures` 一条 12 键全出现。

### 6. 第六节 `Test Data Requirements.json`

顶层键表：`data_items`（`array[object]`，必填）。

`data_items[]` 字段表（5 键）：

| 键 | 类型 | 必填 | 取值 / 形制 |
|:---|:---|:---|:---|
| `id` | string | 必填 | `DATA-<n>` |
| `english_name` | string | 必填 | `^[a-z][a-z0-9_]*$` |
| `description` | string | 必填 | 非空；去空白后不得等于 `正文见下面`/`正文见下` |
| `body` | string | 必填 | 可为 `""`；只放逐字照抄原文 |
| `reset_requirement` | string | 必填 | 非空 |

填写口径：

- `description`：原「描述」条——写每个测试数据元素的特定名称和所需值或值范围；需要匿名化或其他方式处理时一并写明；落成时存成文件的那几条把摆出来的字节一并写死（末尾补不补换行、按什么编码存）；只放规格说明；不得只写「正文见下面」「正文见下」（去空白后全等于这两个词报机械错）；去空白后非空。
- `body`：字符串键必有；只放逐字照抄的正文或文件全文原文，不混规格说明句；方案里给了逐字原文就填非空 `body`；只给规则或来源、没有逐字原文的写 `""`；非文件的消息正文类数据项（要接进消息里的一段文字）`body` 必须非空；落成以 `DATA.body` 为唯一逐字照抄源；机械检查：`\r\n` 归一为 `\n` 并去首尾空白后长度不小于 30 且是某条 TC 的 `input` 或 `preconditions`（同样规范化）的子串时报错（阈值 30 写进 `--rules`）；`body` 纳入其余五份 JSON 的编号文本检查。
- `reset_requirement`：原「重置需求」条——写要不要复位、怎么复位；不要复位的写「不需要」；判断方法：跑完用这条数据项的用例之后，下一条用例的前置条件还成立吗；去空白后非空。
- 保留「数据项只放引用它的用例判预期结果用得上的东西」段（含夹具文件与源码）。
- 删除原「正文不进夹具的那几条，正文写在表下」段（由 `body` 口径取代）。
- 保留「有意不收这三栏」（责任、需要的周期、归档或清除）与理由；「归档或清除」的落点句改为「写进 `procedures[].stop_and_teardown`」；保留「重置需求和上面三样不是一类，但照样收」段。

最小骨架：`data_items` 一条 5 键。

### 7. 第七节 `Test Environment Requirements.json`

顶层键表：`environment_items`（`array[object]`，必填）。

`environment_items[]` 字段表（4 键）：`id`（`ENV-<n>`）、`english_name`（正则）、`item_name`（非空）、`description`（非空），均 string 必填。

填写口径：

- `item_name`：原「测试环境项」条——识别执行测试规程所需的测试环境的每个要素；要素要支撑规程执行前的设置、执行中和执行后的活动；环境项不能完全反映运行环境时，宜说明它代表或偏离运行环境的程度；例子（硬件、中间件、软件、接口系统、外围设备、移动设备、通信方式、工具、信息安全性、场地、配件）与「可按需另立类型」保留。
- `description`：原「描述」条——写到能照着实施的详细程度：精确命名的特定版本和配置的硬件或软件；测试过程中需要在特定时间点运行以支持测试的批处理作业也列出来。
- 第 0 步测试运行环境段：`environment_items` 的前两条是第 0 步判下的测试运行环境——一条写测试规程在哪儿跑、一条写被测那侧在哪儿执行，两条默认都是本机；要换到别处（另一台机器、一个容器、一台设备）就写在该条的 `item_name` 与 `description` 上；这两条由技能判定，在 `Decision Basis.json` 的模型决策里记一条，`source` 记 `技能定的`；其余各条按用例与规程的需要往外补。
- 保留「有意不收这两栏」（责任、需要的周期）与理由。

最小骨架：`environment_items` 一条 4 键。

### 8. 第八节 对应表与追溯

保留原第八节「两张对应表承接可追溯性」的定位；两张 Markdown 表不存在了，改为写明它们在 JSON 中的落点：依据 → 模型是 `Test Model Specification.json` 的 `model_trace[]`（字段表与口径见第三节）；覆盖项 ↔ 用例是 `Test Case Specification.json` 的 `coverage_map[]`（字段表与口径见第四节）。两处都不带 `english_name`；不另设追踪矩阵文件；`coverage_map` 里「没有用例覆盖」的两种情形按第四节口径（不可行由 TCOV 的 `infeasible_reason` 非空且 `tc_refs == []` 表达，可行待补的 `tc_refs` 为空数组会被机械检查报出）。本节只作落点索引，不重复字段表（单一事实源）。

### 9. 第九节 `Decision Basis.json`

顶层键表：`user_decisions`（`array[object]`，必填）、`model_decisions`（`array[object]`，必填）。

条目字段表（6 键，两数组共用）：

| 键 | 类型 | 必填 | 取值 / 形制 |
|:---|:---|:---|:---|
| `id` | string | 必填 | `DEC-<n>`，跨两数组 1 起连号 |
| `step` | string | 必填 | `^第 [0-6] 步$` |
| `decision` | string | 必填 | 非空 |
| `alternatives` | string | 必填 | 去空白后不得是 `无`/`没有`/`无其他`/`N/A`/`-`；不得与 `decision` 相同 |
| `rationale` | string | 必填 | 非空 |
| `source` | string | 必填 | `用户给的`/`技能定的`/`从测试项推的` |

填写口径：

- `id`：跨两数组 1 起连号（两数组合起来编号）；生存周期内不改。
- `step`：格式 `^第 [0-6] 步$`；按生产端规则填——第 6 步复查触发的补用例、补覆盖项、判不可行统一记 `第 6 步`，只有改第 0～5 步自身决定主题才写所改主题步号；不要求后面的条目步骤号比前面大（语义审核不审步骤号归属与单调性，只由脚本查格式）。
- `decision`：一句话说清，不翻别的文档也读得懂；订正或撤销既有 `DEC` 用新增条目，以 `订正 DEC-<n>：` 或 `撤销 DEC-<n>：` 起头（固定前缀写法），既有条目一字不改。
- `alternatives`：当时摆在桌上的其他做法，各自为什么不取；整栏去空白后不得是 `无`、`没有`、`无其他`、`N/A`、`-`；与 `decision` 去空白后相同报错；确实只有一种做法可想写「只此一种」并说清为什么。
- `rationale`：凭哪一条定的；事实依据写出自哪里（测试项里的哪一处、用户答的哪一句）。
- `source`：只填三值之一。
- 两数组归属：`user_decisions` 的条目 `source` 必为 `用户给的`；`model_decisions` 的条目 `source` 取 `技能定的` 或 `从测试项推的`；每条只归一处；没有用户决策时 `user_decisions` 写 `[]`。
- 用户决策可改：`user_decisions` 是用户给的输入，可以直接改；旧值 git 里看得到，不必另起订正条目；改完让 agent 把其余五份里跟着变的地方一并改掉（例如 `risk_level` 改了，`models[].risk_level` 与对应 TCOV 的 `variant` 都要跟着动）。删原「块首写一句」两段（JSON 没有存放块首说明的字段，`user_decisions` 与 `source` 已表达归属）。
- 记哪些决策：
  - 第 0 步：风险等级是怎么判出来的。（删原「测试完成准则照什么口径定」——完成准则统一为所选档位全部可行覆盖项 100%，不再有口径选择。）
  - 第 1 步：四个决定各记一条——选哪几门技术、怎么组合、各建什么模型、做到什么程度。
  - 第 2 步：模型建到多细；同一个对象能建成两种形态时取的哪一种。
  - 第 3 步：三门带档位的技术各选了哪一档、为什么；选档与覆盖项取全的 `DEC` 归第 3 步。（删「覆盖项取全还是取子集」。）
  - 第 4 步：一对一方式还是最小化方式；输入值在哪几个候选里挑的。
  - 第 5 步：规程按什么排的序；每条规程的 `executor` 与 `change_scope` 是怎么判的；测试数据项与测试环境项收到哪一层。（删「这套用例分几批、按什么分的」。）
  - 第 6 步：覆盖率不够时补了哪些、按什么补的；判为不可行项剔除的是哪几条、凭什么；第 6 步复查触发的补用例、补覆盖项、判不可行统一记 `第 6 步`。
- 不记的段保留（照本文填字段、照技术文件导出覆盖项这类只有一种做法的动作；技能已经定死的事不占条目）。
- 只增不改：`model_decisions` 旧条目一字不改；后面发现前面定错或情况变了，新增条目并在 `decision` 里写明订正的是哪一条、为什么改（`订正 DEC-<n>：` 或 `撤销 DEC-<n>：` 起头）；回走补出的决策接着往后编号，不回填；往已有产出目录接着做，先跑 `python scripts/check_docs.py issue <产出目录> DEC- --count <这批要几条>`，照发的号往下写。
- `user_decisions` 不吃只增不改；理由保留（旧值 git 里看得到；订正链会把「现在是什么」埋到文件末尾）。
- 「为什么这么严」段保留。
- 文末「脚本按这个查」改写：`id` 跨两数组 1 起连号，中间缺号或最大号大于条目总数报错；`user_decisions` 里混进别的 `source`、`model_decisions` 里留 `用户给的` 报错；删去「决策表不在这两块里」（JSON 无此物）。

最小骨架：`user_decisions` 一条与 `model_decisions` 一条，各 6 键。

### 10. 已废结构与旧文的处置清单

| 原位置 | 处置 |
|:---|:---|
| 原第三节「可用自然语言、形式化语言、表格、图形……」 | 删除（模型本体是结构化 JSON 字段） |
| 原第三节「判定表当模型时，每条规则要能单独读出来」 | 改写为 `rules[]` 的填写口径（见第 3 节） |
| 原第四节 TCOV 的「风险等级」栏与「完成准则低于 100% 时按它挑子集……」句 | 删除（覆盖率统一 100%，`risk_level` 只在三门模型） |
| 原第四节 TC 的「风险等级」栏、原第五节 TP 的「风险等级」栏 | 删除（白名单不含该键） |
| 原第四节「覆盖率自检」小节与表格 | 删除；改为一句「本文件不写覆盖率，由 `check_docs.py` 报告输出，口径见 `覆盖率与完成准则.md`」 |
| 原第四节 TCOV 编号条「覆盖项数量过多或变动性过高……改用工具」 | 删除 |
| 原第五节「各批落到哪」整节 | 删除；落成形态并入 `executor` 口径，目录名格式指向 `SKILL.md` 的 `names` 子命令说明 |
| 原第五节「标题以规程编号起头」「自检按标题第一个词认」 | 删除（JSON 用 `id`） |
| 原第六节「正文不进夹具的那几条，正文写在表下」 | 删除，改为 `body` 字段口径 |
| 原第八节「对应表格式」整节 | 改为第八节「对应表与追溯」，只写两张对应表在 JSON 中的落点（`model_trace` 见第三节、`coverage_map` 见第四节），不重复字段表；原「覆盖它用例编号」的「不可行」「留空」Markdown 写法改为 `infeasible_reason` 与 `tc_refs` 的 JSON 口径 |
| 原第九节「分两块写」的 `## 用户决策`/`## 模型决策` 块名与块首提示语 | 删除；由 `user_decisions`/`model_decisions` 与 `source` 表达 |
| 原第二节 `numbering-manager/scripts/numbering.py` 命令、`--config`、`numbering.project.json` | 改为 `check_docs.py issue` 与可选 `numbering.json` |
| 原第二至第七节的「加粗字段 / 两列表 / 新起一栏」写法 | 改为每个对象的 `english_name` 键 |
| `tp_refs`、`stop_condition`、4 键 `data_items`、`item_name` 等基线旧键名 | 按第 3～7 节的字段表改（`pre_tp_refs`、`stop_and_teardown`、5 键含 `body`、`item_name` 保留） |
| `excluded_reason`、`status`、`batches`、`infeasible` | 不写进任何字段表与骨架；文中提到时只作为「没有这个键」的对照，不列作字段 |

### 11. 接口、数据结构与状态、处理逻辑与错误、抽象（判据 3～12）

- **公开接口清单（判据 3）**：无。本份改动是参考文档内容，不改模块对外接口；`文档模板.md` 是文档文件，不对外提供可调用接口。
- **输入输出契约（判据 4）**：无。
- **错误表达（判据 5）**：无。
- **并发安全（判据 6）**：无。
- **接口宽度（判据 7）**：无。
- **数据结构（判据 8）**：改动到的结构是文档模板中六个 JSON 的字段结构，按 `requirements.md` 的 `范围内` 节各条目与 `context/prototype-json-formats.md` 的「1.1 顶层与公共字段表」「1.2 按 model_form 分的模型本体结构字段（均为结构化 JSON，非字符串 DSL）」「2.1 `coverage_items[]`（TCOV 覆盖项）字段表」「2.2 `cases[]`（TC 测试用例）与 `common_preconditions` 字段表」「2.3 `coverage_map[]`（TCOV ↔ TC 对应表）字段表」「3.1 `procedures[]` 字段表」「4 测试数据需求（Test Data Requirements，DATA）」「5 测试环境需求（Test Environment Requirements，ENV）」「6.1 `user_decisions[]` 与 `model_decisions[]` 条目字段表」各节字段表精确引用并入核对，本节不重抄字段表。本设计定下的部分：
  - 文档模板用的字段表形式：每对象一张表，列 `键 | 类型 | 必填 | 取值 / 形制`（见第 1 节）；填写口径另起条目，不重复枚举。
  - 六个文件的顶层键（`context/prototype-json-formats.md` 的「1. 测试模型规格说明（Test Model Specification）」「2. 测试用例规格说明（Test Case Specification，含 TCOV、TC、对应表）」「3. 测试规程规格说明（Test Procedure Specification，TP）」「4. 测试数据需求（Test Data Requirements，DATA）」「5. 测试环境需求（Test Environment Requirements，ENV）」「6. 决策依据（Decision Basis，DEC）」各节「顶层结构」段与 `requirements.md` 的 `字段白名单` 行）：`Test Model Specification.json` 为 `models`、`model_trace`；`Test Case Specification.json` 为 `coverage_items`、`cases`、`common_preconditions`、`coverage_map`；`Test Procedure Specification.json` 仅 `procedures`；`Test Data Requirements.json` 为 `data_items`；`Test Environment Requirements.json` 为 `environment_items`；`Decision Basis.json` 为 `user_decisions`、`model_decisions`。
  - 序列化规则：六个文件是 UTF-8 JSON，顶层为 object；键名英文 `snake_case`、文本值中文；枚举全等比较（`requirements.md` 的 `输入与取值范围` 节 `枚举与值域` 行）；白名单外的键报未知字段机械错（`requirements.md` 的 `字段白名单` 行）；无版本字段，文件名固定；无数组类型以外的容器特例；空值用 `""`、空数组用 `[]`；无日期与金额字段；数值的十进制精确比较归脚本（文档只写口径不写实现）。
  - 字段数与可选：最大对象 `procedures[]` 12 键，未超过 15，不拆分；可选键只有 `base_values`（`基本选择` 档必填，其余档可省）；条件必填键有 `models[].risk_level`（仅三门）、`coverage_items[].target_value`（仅边界值 TCOV）。文档中写明白名单外键不可写；条件必填键在非条件时不写。
  - 创建后能不能改：JSON 文档可改（主模型编辑、git 留痕）；`model_decisions` 的条目只增不改，`user_decisions` 的条目可改（`requirements.md` 的 `DEC` 行）。
- **状态与转换（判据 9）**：无（文档内容里的枚举取值不是模块状态）。
- **算法与判断顺序（判据 10）**：无（本份没有处理入口与代码）。
- **错误处理（判据 11）**：无。
- **模块内部抽象（判据 12）**：无。

### 12. 全文要求（判据 14、15）

判据 14：本设计与新文档不引入模式名或设计手法名（`mattpocock-skills:writing-for-agents` 是技能名，不是设计手法名）；全文没有只给名字、不给说明的模式。
判据 15：本设计不越界：不改模块边界与依赖方向；不写脚本内部算法（阶段 5）；不写或改需求（口径全部引用 `requirements.md`）；不写函数体、测试代码与实现步骤。

## What's Left to the Builder

- 措辞、表格排版、填写口径条目的例句、最小骨架里的示意值由实施者定；节的标题与顺序、各文件节的五块结构、字段表的列、字段名、类型、必填、枚举、结构、骨架的有无按本设计。
- 写每一节时对照 `requirements.md` 的对应条目与 `context/prototype-json-formats.md` 的基线字段表核对键名、类型与必填，逐键落实；`context/prototype-json-formats.md` 顶部阅读索引里与 `requirements.md` 冲突的旧口径（`excluded_reason`、`status`、`batches`、`risk_level` 在四对象、`stop_condition`、`tp_refs`、`infeasible` 等）一律不作数。
- 写完后自查：无废止键与旧说法（`status`、`batches`、`stop_condition`、`tp_refs`、`excluded_reason`、`infeasible`、TCOV/TC/TP/无档位模型的 `risk_level`、「覆盖率自检」「各批落到哪」「numbering-manager」）；六个顶层键集合与字段表一致；非 BMP 与 U+FE0F 扫描无命中；`文档示例.md`、`流程.md`、`覆盖率与完成准则.md`、`技术选型与组合.md`、`技术/*.md`、`SKILL.md`、`scripts/` 未改动。
- 不做：`3-2`、`3-3` 负责的文件；不改字段口径；遇需求缺口停下回需求环节。
