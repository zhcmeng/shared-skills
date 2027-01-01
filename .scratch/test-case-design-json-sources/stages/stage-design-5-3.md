# 实施子阶段 5-3 设计：默认机械检查的模型结构、覆盖率与跨项一致性

本设计开头精确引用它依赖的定稿：

- `.scratch/test-case-design-json-sources/requirements.md` 的 `Status` 节、`范围内` 节「覆盖率 100%」「状态转移」「判定表」「等价类」「场景与分类树」「组合」「边界值」「规程与 `pre_tp_refs`」「规程与 `stop_and_teardown`」「`executor`」「数据需求」「机械检查范围」中结构与引用一致性、覆盖率各行与各对象字段表行、`输入与取值范围` 节「数值与规模边界」「复审降级阈值」行、`正常结果` 节「机械检查一次查完」「`--rules`」行、`异常结果` 节「机械检查有机械错」「机械检查用法/输入/环境错」行、`复审` 节降级全量阈值行；
- `.scratch/test-case-design-json-sources/issues/03-json-format-details.md` 的 `Answer` 节已确认第 8、9、10、11、12、13、14、15、16、17、18、19、20、21 条中与各模型结构、唯一性、双射、组合不可行、边界值点值与 `target_value` 有关的定稿；
- `.scratch/test-case-design-json-sources/issues/04-mechanical-script-one-pass.md` 的 `Question` 节「已确认的子决策（用户已在 Q3 及后续拍板，不需再问）」第 1、2、3、4、5、6、7、8 条中与模型结构、覆盖率两层、跨项一致性、`N-switch` 上限、`warn` 有关的定稿；
- `.scratch/test-case-design-json-sources/issues/08-semantic-criteria-groups.md` 第 2.1 节、第 2.2 节第 1、2、3、4、8、9 条、第 2.3 节第 3、5、9 条、第 2.4 节；
- `.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束` 节、`模块清单与职责` 节（脚本入口、`loader`、`vocab`、`report`、`checks` 各行）、`依赖方向` 节、`跨模块抽象` 节、`技术选型与部署形态` 节、`架构原则与跨阶段约束` 节；
- `.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）；
- `.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节（整份不适用）；
- `.scratch/test-case-design-json-sources/stages/stage-design-5-1.md` 的 `模块职责与依赖` 节、`公开接口清单（判据 3）` 节（`tcd.loader`、`tcd.vocab`、`tcd.report`、`scripts/check_docs.py`）、`数据结构（判据 8）` 节；
- `.scratch/test-case-design-json-sources/stages/stage-design-5-2.md` 的 `公开接口清单（判据 3）` 节、`输入输出契约（判据 4）` 节、`数据结构（判据 8）` 节（`Report`、`RULES`、字段路径约定）、`处理逻辑与判断顺序（判据 10）` 节（`checks.cmd_check`、`_rules.rules_text`）、`模块内部抽象（判据 12）` 节；
- `.scratch/test-case-design-json-sources/plan.md` 的「实施子阶段 5-3」小节与「实施子阶段 5-2」小节；
- `plugin/skills/test-case-design/references/文档模板.md` 的 `三、测试模型规格说明（Test Model Specification.json）` 至 `九、决策依据（Decision Basis.json）` 各节字段表与 `填写口径`（含分类树 `ROOT`、判定表桩键完备、组合 `base_values` 仅 `基本选择` 档必填、边界值 `param` 与 `boundary_method`、模型内部元素 id 唯一）；
- `plugin/skills/test-case-design/references/覆盖率与完成准则.md` 的 `一、通则` 节、`二、分母速查` 节、`三、各技术的覆盖率要求` 节、`四、覆盖率的计算、判定与写入` 节；
- 现行待改文件与只读参照：`plugin/skills/test-case-design/scripts/tcd/report.py`（追加覆盖率行）、`vocab.py`（追加规则、枚举与阈值）、`checks/__init__.py`（追加编排与 `InputError` 捕获）、`checks/_shared.py`（追加包内私有辅助）、`checks/_rules.py`（追加阈值与词表打印）、`tests/test-case-design/test_report.py`、`test_checks_legacy.py`、`test_check_docs.py` 中与 `RULES` 条数及默认检查夹具有关的既有测试；`scripts/check_docs.py`、`tcd/loader.py`、`checks/schema.py`、`checks/refs.py`、`checks/decisions.py`、`checks/text.py`、`checks/legacy.py` 只作行为参照，本子阶段不改其规则。

## Intent and the why

本实施子阶段在 5-2 已交付的字段白名单、类型、枚举、文本词表与引用悬空检查之上，补齐默认机械检查的其余全部判定：模型内部元素 `id` 与枚举数组的唯一性、`trace_refs` 与模型元素的对应、七种 `model_form` 各自的结构与档位期望覆盖、覆盖率第①层与第②层硬查、`T`/`N`/`C` 报告、规程与用例的前置顺序与无环、执行器与断言层次单向配对、互斥挂载以及 `DATA`/`ENV` 字段零引用提示；同时让 `--rules` 列出全部新增规则、词表与阈值。

为什么现在做：

1. 5-2 已把“字段存在与类型对不对、编号有没有悬空、文本词表合不合规”一次查完，但模型内部的取值与关系尚未核对。`requirements.md` 的「覆盖率 100%」「机械检查范围」要求脚本一次查完全部机械项，且覆盖率两层 100% 只由脚本判定；缺了这一块，主控制无法确认模型是否完整覆盖、规程顺序是否成立，因而不能按契约进入语义审核。
2. 覆盖率 `T`/`N`/`C` 必须按模型档位公式计算并只进脚本报告（`requirements.md` 的「覆盖率 100%」行、`issues/08-semantic-criteria-groups.md` 第 2.2 节第 8 条），这依赖各形态的内部结构与期望键集 `E` 的构造；把它和结构检查放在同一子阶段，避免对同一模型定义两套键集和两套 `T` 公式。
3. `--rules` 必须在 5-3 完成时含全部机械规则与阈值 `20`、`0.25`、`30`、`10 万`（`plan.md` 5-3 小节、`requirements.md` 的「数值与规模边界」「复审降级阈值」行）；规则注册表、常量与检查同源放在 `vocab.py`，5-4/5-5 只消费其结果，不再回头补规则文本。

## Goals, Non-Goals, Anti-Goals

### 设计范围（判据 1）

- 模块：`architecture-design.md` 的 `模块清单与职责` 节中的 `report`、`vocab`、`checks` 三个模块；`checks` 包内新增模型结构、覆盖率与跨项子模块；`loader` 与入口脚本不新增接口、不改行为。高层设计不适用（`high-level-design.md` 的 `适用性` 节，`Status: frozen`），本份不按场景步骤写，不新建、不修改高层子文档。
- 处理范围：`requirements.md` 的 `范围内` 节「覆盖率 100%」「状态转移」「判定表」「等价类」「场景与分类树」「组合」「边界值」「规程与 `pre_tp_refs`」「`executor`」「数据需求」各对象字段表与「机械检查范围」中的结构、引用一致性、覆盖率各行；`plan.md` 的「实施子阶段 5-3」小节；`issues/08-semantic-criteria-groups.md` 第 2 节已剥给脚本的全部结构、一致性、覆盖率与 `warn` 项。
- 输入：`loader.load` 读出的六份 JSON（`Docs`）、`--legacy-keyword` 传入的关键词表（仍只由 5-2 的 `legacy.py` 消费）、可选 `--base` 基线（仍只由 5-2 的 `decisions.py` 消费）、`vocab.py` 中的模型形态枚举、档位正则、组合档位、边界方法、断言层次与执行器枚举。
- 输出：`checks` 子包新增 `model_common.py`、`model_state.py`、`model_table.py`、`model_tree.py`、`model_equiv.py`、`model_combo.py`、`model_boundary.py`、`model_scenario.py`、`coverage.py`、`cross.py`；`report.py` 增加覆盖率行容器与格式化；`vocab.py` 追加规则 B30–B58、W1、结构枚举与阈值；`checks/__init__.py` 编排新模块并捕获 N-switch 枚举超限的 `InputError`；`checks/_shared.py` 增加包内私有模型辅助；`_rules.py` 打印新增规则、词表与阈值；对应测试。`check_docs.py <产出目录>`、`--rules`、`--json-report`、`--legacy-keyword`、`--base` 的对外行为沿用 5-2，输出多了覆盖率行与新增规则结果。

### Goals

1. `model_common` 检查模型内部元素 `id` 重复（B30）、`states`/`events`/`condition_stubs[].values`/`parameters[].values` 非空不重复（B31）、`trace_refs` 每项 `tm_ref` 与 `element_ids` 的存在性和非空（B32）、`trace_refs` 的形态/技术/档位一致（B33）、各类引用数组内部不重复（B34）。
2. `model_state`（B35–B37）、`model_table`（B38–B40）、`model_tree`（B41）、`model_equiv`（B42）、`model_scenario`（B43–B44）、`model_combo`（B45–B47）、`model_boundary`（B48–B49）分别检查七种模型的内部结构、元素存在关系、档位期望键集 `E`、TCOV 双射/完整性与 `T`；`N-switch` 在有效转换上枚举 `N+1` 步有序序列，累计枚举候选（各层前缀与完整序列）超过 `100000` 或步数超出可解析范围时退 2。
3. 每条可构造 `E` 的模型在报告里输出一行覆盖率 `T`、`N`、`C`：`N` 为可行且 `coverage_map` 行 `tc_refs` 非空的 TCOV 行数（按模型计），`T` 按各形态公式计算，`C = N÷T` 百分数保留一位小数、半位取偶、整数不写 `.0`；覆盖率行只进人读报告，不进 JSON 报告、不写六个 JSON、不影响退出码。
4. `coverage` 检查 `coverage_map` 与 `coverage_items` 一一对应（B50）、第①层可行 TCOV `tc_refs` 非空与不可行 TCOV `tc_refs` 为空（B51）、每条 TC 至少出现在一行 `coverage_map.tc_refs`（B52）。
5. `cross` 检查 TP `ordered_tc_refs` 非空且无孤儿 TC（B53）、`pre_tp_refs` 无自引用与无环（B54）、`pre_tc_refs` 无自引用/无环/同规程先行位次与跨规程传递前序豁免（B55）、`executor == "脚本"` 与 `assertion_layer == "落在输出上"` 单向配对（B56）、组合与分类树互斥挂载（B57）、每个模型至少被一条 `model_trace.tm_refs` 引用（B58）、`DATA`/`ENV` 字段零引用 `warn`（W1）。
6. `--rules` 经 `vocab.RULES` 输出 B1–B58 与 W1 的规则标题与说明，并输出 `N-switch` 上限 `10 万`（`100000`）、复审降级常数 `20` 与 `0.25`、已有阈值 `30` 与 `10000`；`Report.format_text` 在存在覆盖率行时输出 `覆盖率：` 段。

### Non-Goals

- 不修改 5-2 已交付的 B1–B29 规则判定、消息与字段表；不重定义字段白名单、必填、类型、非空、固定枚举、条目编号形制与重复定义、英文名、DEC 连号、文本词表类检查。
- 不做语义判据：不检查 `infeasible_reason` 的理由真实性、`risk_level` 选档是否合适、`expected` 是否可判、`input` 是否真实、`merged_note` 是否说清组合、`forbid` 约束是否合理、`steps`/`actors` 是否被 TCOV 引用、`transitions` 的有效性语义、`expected` 字面量反代等（`issues/08-semantic-criteria-groups.md` 第 2.4 节）。
- 不做 `prep-review`、`reconcile`、`aggregate-reports`、`diff`、`prep-rereview`（归 5-4、5-5）；不实现复审降级判定，只把阈值常量 `20`、`0.25` 放进 `vocab.py` 并由 `--rules` 打印，供 5-5 使用。
- 不改 `loader.py`、`scripts/check_docs.py`、`checks/schema.py`、`checks/refs.py`、`checks/decisions.py`、`checks/text.py`、`checks/legacy.py`；不改 `SKILL.md`、`references/`、`README.md`、版本号文件；不改 `requirements.md`、`issues/`、`plan.md` 之外的上游文档；不改 `test_example.py`（归 5-5）；不生成 Markdown 视图或任何产出目录文件。

### Anti-Goals

- 在 `checks` 子模块之外写规则编号、模型形态枚举、档位或阈值；在 `vocab.py` 之外复制第二份 `RULES` 或 `TECHNIQUE_BY_FORM`；让 `model_variant_of` 在多个模块各写一份。
- 用 `startswith`、去括号或去空白后的字符串比较代替 `model_form`、档位、技术与 `actions` 的严格全等；把 `"-"` 自动补进缺失的判定表桩键；把 `N-switch` 的 `element_ids` 内部重复报成 B34；把 `valid:false` 视为不可行而非有效模型条目。
- 用浮点 `float` 计算 `C` 百分比或边界值端点比较；用 `Decimal(float)` 而不是 `Decimal(str(x))`；`T = 0` 时直接除以零崩溃。
- 把覆盖率两层报成“建议”或降级提示；把 `warn` 计入退出码 1；把覆盖率 `T`/`N`/`C` 写进六个 JSON 或 `--json-report`。
- 为互斥挂载扩展到等价类、状态转换或场景；把 `steps`/`actors` 要求被 TCOV 引用；把 `valid:false` 的转换在 `0-switch` 档要求被覆盖；把分类树最大化简化成“每个叶至少出现一次”。
- 在模型结构本身不合法时继续构造 `E` 造成级联误报或异常；输出未经 `safe_text` 的字符；越层写审核流程、语义判据或技能流程。

## Constraints

### 上层约束的承接（判据 2）

| 上层约束（来源） | 本设计做法 |
|:---|:---|
| 外部强加：技能以插件形态分发，`plugin/` 整目录拷贝，测试材料、临时文件不得放入 `plugin/skills/test-case-design/`（`architecture-design.md` 的 `外部强加的约束` 节） | 本子阶段测试只放 `tests/test-case-design/`；`plugin/skills/test-case-design/` 下只新增 `scripts/tcd/checks/` 源码模块 |
| 外部强加：脚本在用户本机用 Python 3 运行（`architecture-design.md` 的 `外部强加的约束` 节） | 只用标准库；数值比较与百分比用 `decimal.Decimal`；`N-switch` 枚举用迭代，不依赖外部库 |
| 技术选型：脚本用 Python 3 标准库实现（`architecture-design.md` 的 `技术选型与部署形态` 节） | 不引入第三方依赖；`Decimal`、`itertools` 均为标准库 |
| 外部强加：六个 JSON 文件名固定（`architecture-design.md` 的 `外部强加的约束` 节） | 所有模块引用 `loader.FILE_MODEL`、`FILE_CASE`、`FILE_PROC`、`FILE_DATA`、`FILE_ENV`，不写文件名字符串 |
| 外部强加：脚本输出不得出现码点大于 U+FFFF 的字符与 U+FE0F | 所有消息只含中文标点、ASCII 与 BMP 符号；最终经 `report.emit`/`safe_text` 输出；测试断言文字也只含 BMP 字符 |
| 架构：脚本入口只做参数解析、子命令分派、用法与退出码映射 | 不改 `check_docs.py`；默认检查与 `--rules` 分派已由 5-2 接到 `checks.cmd_check`/`checks.cmd_rules` |
| 架构：依赖单向，入口 → 功能模块 → `loader`/`vocab`/`report`，功能模块互不导入 | 新模块只导入 `loader`、`vocab`、`report` 与同包 `_shared`；`checks` 内子模块之间不互相导入；`_rules` 继续只单向读取 `schema` 的公开规格表；`loader`、`vocab`、`report` 仍互不导入 |
| 架构：`vocab` 是规则编号、词表、枚举与阈值唯一取数处 | 新规则编号、规则注册表条目、模型结构字面量、`N_SWITCH_RE`、`NSWITCH_ENUM_MAX`、`REROUTE_TC_LIMIT`、`REROUTE_TC_RATIO` 只在 `vocab.py` 定义；`checks` 只用常量，不写字面量；`loader.RANGE_SPAN_MAX` 沿用 |
| 架构：`loader` 不出现编号前缀字面量 | 本子阶段不改 `loader.py`；模型与 TCOV 访问经 `Docs.raw` 与 `_shared`，不向 `loader` 加规则逻辑 |
| 架构：所有子命令只读六个 JSON、不改产出目录；报告与材料写调用方指定文件 | 新检查全部只读 `Docs`；覆盖率只进 `Report`；`--json-report` 仍只写调用方指定文件，且只在 `Report` 阶段写 |
| 架构：退出码全局 0 成功、1 机械错或对账未过、2 用法/输入/环境错、3 仅 `prep-rereview` 降级全量转派 | B30–B58 为 `err` 退 1，W1 为 `warn` 不影响退出；`N-switch` 枚举超限抛 `loader.InputError`，`cmd_check` 打印说明退 2；本子阶段不使用退 3 |
| 需求：覆盖率两层 100% 硬查（`requirements.md` 的「覆盖率 100%」行、issue 08 第 2.2 节第 8 条） | 第①层与第②层全部按 `err` 报；不设阈值豁免、不设字段降级档；报错引导补挂 TC 或核实不可行 |
| 需求：`N`/`T`/`C` 口径（`requirements.md` 的「覆盖率 100%」「数值与规模边界」行、`覆盖率与完成准则.md`） | 按模型构造 `E` 与 `T`；`N` 按可行且 `coverage_map` 行 `tc_refs` 非空的 TCOV 行数计；`C` 用 `Decimal` 半位取偶保留一位小数、整数不写 `.0`；只进人读报告 |
| 需求：判定表规则级不可行不导出 TCOV、`T = len(R_ok)`（issue 08 第 2.2 节第 2 条） | B40 对不可行规则被 TCOV 指向、不可行 TCOV 指向判定表模型报错；`T` 不扣不可行规则；规则不可行不要求出现在 TCOV 清单 |
| 需求：组合/边界值/等价类/状态转移不可行 TCOV 留在清单扣除 `T`（issue 08 第 2.2 节第 2 条） | 各形态 `T = |E| - 不可行 TCOV 条数`；不可行 TCOV 仍参与全键集双射与第①层 `tc_refs == []` 检查 |
| 需求：组合 TCOV 允许 `trace_refs` 指同形态多个模型；一条 TCOV 可覆盖多个模型（issue 08 第 2.2 节第 2 条通用结构、`requirements.md` 字段表） | 新模块按每个模型分别取其 `trace_refs` 中 `tm_ref == m.id` 的 `element_ids`，不做全局单模型假设；只有等价类与边界值按定稿强制恰指 1 个模型 |
| 需求：复审降级常数 `20`、`0.25` 进脚本常量并在 `--rules` 公示（`requirements.md` 的 `复审` 行、`数值与规模边界` 行） | 在 `vocab.py` 定义 `REROUTE_TC_LIMIT = 20`、`REROUTE_TC_RATIO = 0.25`，`_rules.py` 打印；本子阶段不消费，5-5 使用 |
| 需求：`--rules` 输出全部规则、词表与阈值（`plan.md` 5-3 关键实现点） | `vocab.RULES` 追加 B30–B58、W1；`_rules.py` 从 `vocab` 与 `schema` 读取，不另维护第二份清单；新增阈值与结构字面量在 `--rules` 打出 |

### 非功能约束的详细层应对（判据 13）

`nonfunctional-requirements.md` 整份不适用（`Status` 节）。本子阶段只落实需求已定的数值边界与确定性要求：

- `NSWITCH_ENUM_MAX = 100000`（`requirements.md` 的「数值与规模边界」行、issue 08 第 2.2 节第 2 条）：N-switch 深度优先枚举，累计生成的候选路径（所有起点、中间前缀与完整序列）超过此数，或 `N` 因数字过长无法解析时，在 `model_state` 抛 `loader.InputError`，`cmd_check` 退 2；`--rules` 打印 `10 万（100000）`。
- `REROUTE_TC_LIMIT = 20`、`REROUTE_TC_RATIO = 0.25`（`requirements.md` 的 `复审` 行与「复审降级阈值」行）：只在 `vocab.py` 定义并在 `--rules` 打印，5-5 使用。
- 边界值比较与点值生成全部先 `Decimal(str(x))`（`requirements.md` 的「数值与规模边界」行）；`Decimal` 的 `ROUND_HALF_EVEN` 用于 `C` 百分比。
- 所有集合、键、遍历顺序都按 `models[]`、`coverage_items[]`、`cases[]`、`procedures[]` 声明顺序稳定输出；不使用无序集合直接遍历生成消息，保证同一份输入报告文本可复现。
- 单次运行一次查完全部规则；无性能、并发或超时指标（`nonfunctional-requirements.md` 判不适用）。

## Approaches

考虑过三种组织方式：

- 方案 A（采用）：按“公共模型约束 + 每种形态一个子模块 + 覆盖率公共检查 + 跨项检查”拆 `checks/` 子模块。`model_common` 负责跨形态的 `id` 唯一、`trace_refs` 存在性与数组查重；`model_state`/`model_table`/`model_tree`/`model_equiv`/`model_combo`/`model_boundary`/`model_scenario` 各自负责本形态的结构、期望键集 `E` 与 `T`；`coverage` 负责 `coverage_map` 对应与第①层、TC 挂载；`cross` 负责规程、前置、执行器、互斥挂载、模型追踪与未引用提示。每条规则只落在一个模块，改某形态只改对应文件；包内共享的模型档位、元素池、TCOV 归属与覆盖率行格式集中在 `_shared.py`。代价是新增 10 个子模块，但都在同一个 `checks` 功能模块内，依赖方向不变。
- 方案 B（不采用）：把全模型检查与覆盖率放进一个 `checks/models.py`。判定表、组合、边界值、分类树、N-switch 的规则数量与判定方式差别很大，单文件会让每条规则修改都触碰无关代码；`--rules` 与测试也难以按形态核对。
- 方案 C（不采用）：把各形态的 `E` 与 `T` 放到 `coverage.py`，形态模块只做结构检查。这样 `coverage.py` 必须知道每种形态的键构造与元素池，形态结构修改要同时改两个文件；且 `T` 公式与形态结构强相关，放在同一形态模块更内聚。
- 覆盖率结果承载方案：方案 A（采用）在 `Report` 增加 `coverage_lines` 与 `coverage(text)`，各形态模块在构造出 `E` 后调用 `_shared.add_coverage` 追加一行；`format_text` 在汇总行后输出 `覆盖率：` 段；`to_json` 不变。方案 B 把覆盖率写进 `Issue` 会污染“机械问题”列表并可能被 5-4 当成问题条目消费；方案 C 新增顶层 JSON 字段会改变 5-2 已定的 `--json-report` 六要素契约。采用 A，覆盖率是报告附注，不是问题。
- 规则编号方案：沿用 5-2 已用的 B1–B29，本子阶段新增规则从 B30 连续编到 B58；`DATA`/`ENV` 零引用是提示而非错误，单独用 `W1`（等级 `warn`）。`W1` 排在 `RULES` 末尾，`RULES` 共 59 条。这样 B 前缀继续表示 `err`，与 5-2 一致；`--rules` 直接从同一元组打印。

## 模块职责与依赖

```text
scripts/check_docs.py（不改）
   └── tcd/checks/（cmd_check、cmd_rules）
        ├── __init__.py        （编排、InputError 捕获、JSON 报告）
        ├── _shared.py         （包内私有：模型档位、元素池、TCOV 归属、覆盖率行与百分比）
        ├── _rules.py          （--rules 文本，读 vocab/schema/loader）
        ├── schema.py / refs.py / decisions.py / text.py / legacy.py（5-2，不改）
        ├── model_common.py    （B30–B34）
        ├── model_state.py     （B35–B37）
        ├── model_table.py     （B38–B40）
        ├── model_tree.py      （B41）
        ├── model_equiv.py     （B42）
        ├── model_combo.py     （B45–B47）
        ├── model_boundary.py  （B48–B49）
        ├── model_scenario.py  （B43–B44）
        ├── coverage.py        （B50–B52）
        └── cross.py           （B53–B58、W1）
```

依赖方向：`check_docs.py → checks → loader/vocab/report`。`checks` 子模块只导入 `_shared`（同包私有）与 `loader`/`vocab`/`report`，不互相导入；`_rules.py` 可继续导入 `schema`；`loader`、`vocab`、`report` 互不导入。`coverage.py` 不导入各形态模块，形态模块也不导入 `coverage.py`；它们通过 `_shared` 的只读访问函数读取同一份 `Docs`。

### 5-2 与 5-3 的规则归属表

| 规则 | 归属 | 说明 |
|:---|:---|:---|
| B1–B29 | 5-2 已交付 | 字段、类型、枚举、条目编号、悬空、文本词表、DEC、旧口径等；5-3 不改 |
| B30–B34 | `model_common.py` | 跨形态的模型内部 id、枚举数组、`trace_refs` 存在性/形态/技术/档位、引用数组查重 |
| B35–B37 | `model_state.py` | 状态转移结构、全状态/0-switch/全转移覆盖、N-switch 覆盖 |
| B38–B40 | `model_table.py` | 判定表结构、通配覆盖、`R_ok` 覆盖 |
| B41 | `model_tree.py` | 分类树根、最小化/最大化覆盖 |
| B42 | `model_equiv.py` | 等价类 1:1 双射覆盖 |
| B43–B44 | `model_scenario.py` | 场景引用、场景覆盖 |
| B45–B47 | `model_combo.py` | 组合结构前提、TCOV 形状、全集与禁配 |
| B48–B49 | `model_boundary.py` | 边界值结构、`target_value` 与点值全集 |
| B50–B52 | `coverage.py` | `coverage_map` 对应、第①层、TC 挂载 |
| B53–B58 | `cross.py` | 规程排程、`pre_tp_refs`、`pre_tc_refs`、执行器配对、互斥挂载、模型追踪 |
| W1 | `cross.py` | `DATA`/`ENV` 字段零引用提示 |

## 公开接口清单（判据 3）

本子阶段对外暴露的接口只有 `tcd.report` 的追加方法与属性、`tcd.vocab` 的常量扩展；`tcd.checks` 的命令函数签名与 `check_docs.py` 行为不变。`checks` 包内新增子模块的 `run(docs, rep)` 属于 `checks` 模块内部结构，不作为跨模块公开接口。

#### `tcd.report` 追加

| 接口 | 签名 / 类型 | 说明 |
|:---|:---|:---|
| `Report.coverage_lines` | `list[str]` | 覆盖率报告行，创建时为空列表，之后只追加、不整体替换；按追加顺序保存 |
| `Report.coverage` | `(self, text: str) -> None` | 追加一行覆盖率文本；`text` 为单行字符串（不含换行），无缺省值；不创建 `Issue`、不影响 `has_errors`/`exit_code`；不返回业务错误 |
| `Report.format_text` | `(self) -> str` | 仍先输出汇总行；`coverage_lines` 非空时紧接着输出 `覆盖率：` 与每行前加两个空格的文本；随后输出 `err` 行与原有 `[提示]` 段；为空时输出与 5-2 完全一致 |
| `Report.to_json` | `(self) -> dict[str, Any]` | 保持 `{"issues": [...]}` 不变；`coverage_lines` 不进入 JSON 报告 |

#### `tcd.vocab` 追加

| 类别 | 常量 | 值 / 说明 |
|:---|:---|:---|
| 规则编号 | 29 个 `RULE_*` 常量（B30–B58） | 逐个常量名见本表下方的「B30–B58 常量名对照」；29 条均为 `err` 规则 |
| 提示规则 | `RULE_UNUSED_DATA_ENV` | `"W1"`，等级 `vocab.LEVEL_WARN` |
| 规则注册表 | `RULES` | 追加 29 条 `(id, LEVEL_ERR, 标题, 说明)` 与末尾 1 条 `(W1, LEVEL_WARN, 标题, 说明)`；总长 59；5-2 的 B1–B29 元组不变 |
| 状态档位 | `STATE_VARIANT_ALL = "全状态"`、`STATE_VARIANT_FULL = "全转移"`、`STATE_VARIANT_ZERO = "0-switch"`、`N_SWITCH_RE = re.compile(r"^[1-9]\d*-switch$")` | `STATE_VARIANT_RE` 保持不变；`N_SWITCH_RE` 用于识别 N-switch 与豁免查重 |
| 组合档位 | `STRENGTH_FULL = "完全组合"`、`STRENGTH_PAIR = "成对"`、`STRENGTH_SINGLE = "单一选择"`、`STRENGTH_BASIC = "基本选择"`、`COMBO_PAIR_SEP = "="` | 与 `STRENGTHS` 同值；检查不写裸字面量 |
| 分类树 | `TREE_VARIANT_MIN = "最小化"`、`TREE_VARIANT_MAX = "最大化"`、`TREE_ROOT_ID = "ROOT"` | 与 `TREE_VARIANTS` 同值 |
| 判定表 | `TABLE_WILDCARD = "-"`、`TABLE_ACTION_YES = "Y"`、`TABLE_ACTION_NO = "N"`、`TABLE_ACTIONS_FEASIBLE = ("Y", "N")`、`TABLE_ACTIONS_INFEASIBLE = ("Y", "N", "-")` | 条件与动作值域 |
| 边界值 | `BOUNDARY_BINARY = "二值边界"`、`BOUNDARY_TERTIARY = "三值边界"` | 与 `BOUNDARY_METHODS` 同值 |
| 执行器与断言 | `EXECUTOR_SCRIPT = "脚本"`、`ASSERTION_OUTPUT = "落在输出上"` | B56 单向配对 |
| 阈值 | `NSWITCH_ENUM_MAX = 100000`、`REROUTE_TC_LIMIT = 20`、`REROUTE_TC_RATIO = 0.25` | `N-switch` 上限立即使用；后两项供 `--rules` 与 5-5 |

B30–B58 常量名对照：

- B30 `RULE_MODEL_ELEMENT_ID`、B31 `RULE_MODEL_ARRAY_UNIQUE`、B32 `RULE_TRACE_ELEMENT`、B33 `RULE_TRACE_FORM`、B34 `RULE_REF_DUP`；
- B35 `RULE_STATE_STRUCTURE`、B36 `RULE_STATE_COVERAGE`、B37 `RULE_STATE_NSWITCH`；
- B38 `RULE_TABLE_STRUCTURE`、B39 `RULE_TABLE_WILDCARD`、B40 `RULE_TABLE_COVERAGE`；
- B41 `RULE_TREE_COVERAGE`、B42 `RULE_EQUIV_COVERAGE`、B43 `RULE_SCENARIO_REFS`、B44 `RULE_SCENARIO_COVERAGE`；
- B45 `RULE_COMBO_STRUCTURE`、B46 `RULE_COMBO_SHAPE`、B47 `RULE_COMBO_COVERAGE`；
- B48 `RULE_BOUNDARY_STRUCTURE`、B49 `RULE_BOUNDARY_COVERAGE`；
- B50 `RULE_COVERAGE_MAP`、B51 `RULE_COVERAGE_LAYER1`、B52 `RULE_TC_COVERAGE`；
- B53 `RULE_PROCEDURE_ORDER`、B54 `RULE_PRE_TP`、B55 `RULE_PRE_TC`、B56 `RULE_EXECUTOR_LAYER`、B57 `RULE_MUTEX_MOUNT`、B58 `RULE_MODEL_TRACE`；
- W1 `RULE_UNUSED_DATA_ENV`。

#### `tcd.checks`（改动行为）

| 接口 | 签名与变化 |
|:---|:---|
| `checks.cmd_check(root, legacy_keywords=None, base=None, json_report=None)` | 签名不变（参数与 5-2 相同）；内部依次跑 5-2 规则、5-3 新模块与 `legacy`；在检查阶段捕获 `loader.InputError`，打印说明并返回 `EXIT_USAGE`（2），不输出报告、不写 JSON；其余退出码与报告写出行为沿用 5-2 |
| `checks.cmd_rules()` | 签名不变（无参数）；因 `_rules.rules_text()` 读取扩展后的 `vocab.RULES` 与阈值而输出新内容；返回 0 |

`scripts/check_docs.py` 不改：它已调用 `checks.cmd_check`/`checks.cmd_rules`。

## 输入输出契约（判据 4）

### 输入

- 默认检查：`check_docs.py <产出目录> [--legacy-keyword 词…] [--json-report <文件>] [--base <提交>]`。参数解析、缺文件/JSON 解析失败、基线失败与用法错误沿用 5-2，退 2 且不输出报告。
- `--rules`：无位置参数，输出规则、词表、阈值、字段白名单与枚举说明，退 0。
- 六份 JSON 经 `loader.load` 读入为 `Docs`；本子阶段不读取产出目录外的任何文件，不执行 git，不写产出目录。
- `Report.coverage(text: str)`：`text` 必填、无缺省，接受任意字符串；约定为单行（不含换行），由 `_shared.coverage_line` 生成；方法原样追加到 `coverage_lines`，不校验、不抛业务错误。返回 `None`。

### 人读报告

`Report.format_text()` 的完整结构：

```text
机械检查：<err 数> 个错误，<warn 数> 个提示。
覆盖率：
  <TM-1 覆盖率行>
  <TM-2 覆盖率行>
<err 行…>

[提示]
<warn 行…>
```

- 无 `coverage_lines` 时不出 `覆盖率：` 段，输出与 5-2 完全一致（`机械检查：…` 汇总行、`err` 行、空行与 `[提示]` 段）。
- 有 `coverage_lines` 时，即使 `err` 为 0 也在汇总行后输出 `覆盖率：` 段；`err` 行紧跟覆盖率段；没有 `warn` 时不出空行与 `[提示]`。
- 每行覆盖率格式固定：
  - 有档位：`<TM id> <model_form>[<variant>]：T=<T>，N=<N>，C=<C>`
  - 无档位（判定表、等价类、边界值、场景）：`<TM id> <model_form>：T=<T>，N=<N>，C=<C>`
  - 示例：`TM-1 状态转移[全转移]：T=4，N=4，C=100%`、`TM-2 判定表：T=3，N=2，C=66.7%`。
- 覆盖率行按模块调用顺序输出：状态转移、判定表、分类树、等价类、组合、边界值、场景；同形态内按 `models[]` 声明顺序。同一模型只输出一行；只有能构造出期望集合 `E`（或判定表的 `R_ok`）的模型才输出，结构错误导致无法构造的模型不输出该行（结构错误另行报告）。
- 覆盖率文本只进人读报告；`--json-report` 仍只有 `{"issues": [...]}`，每条 issue 仍为六要素，不增加覆盖率字段；六个 JSON 不写 `T`/`N`/`C`。

### `T`、`N`、`C` 口径

设模型 `m` 的可构造期望集合 `E` 或规则集 `R_ok`；`rows(m)` 为 `coverage_items` 中 `trace_refs` 至少有一项 `tm_ref == m.id` 的 TCOV 行（同一条 TCOV 只计一次，即使多个 `trace_refs` 项指向同一模型）。

- 不可行 TCOV：`infeasible_reason` 严格不等于空串 `""`（含空白串的异常情况按不可行计，同时由 B14 报错）；可行 TCOV：`infeasible_reason == ""`。
- `N`：`rows(m)` 中可行且其 `coverage_map` 行 `tc_refs` 非空（非空 string 数组）的 TCOV 行数。`coverage_map` 行按 `tcov == TCOV.id` 取第一条匹配行；没有匹配行时该 TCOV 不计入 `N`（B50 已报）。一条 TCOV 挂多条 TC 只计 1。
- `T`：
  - 状态转移、分类树、等价类、组合、边界值、场景：`T = |E| - c_inf`，其中 `c_inf` 为 `rows(m)` 中不可行 TCOV 的行数（不截断；若输入重复导致为负，照实输出并已由重复错误报出）。
  - 判定表：`T = len(R_ok)`，其中 `R_ok = {r.id | r ∈ rules, r 为对象, r.id 为字符串, r.infeasible_reason == ""}`；不按 `c_inf` 扣减（判定表规则不可行不导出 TCOV）。
- `C`：
  - 用 `Decimal` 计算：`T > 0` 时 `v = (Decimal(N) * Decimal(100) / Decimal(T)).quantize(Decimal("0.1"), rounding=ROUND_HALF_EVEN)`；`v == v.to_integral_value()` 时输出整数部分加 `%`（如 `100%`、`0%`、`50%`），否则输出一位小数加 `%`（如 `66.7%`、`6.2%`）。
  - `T == 0` 且 `N == 0` 时输出 `100%`；其余 `T <= 0`（含 `T == 0, N > 0` 或 `T < 0`）输出 `0.0%`。这些异常情形必同时伴随机械错误。

### 错误退出与 JSON 报告

- B30–B58 任一命中产生 `err`，`Report.exit_code()` 返回 1；W1 只产生 `warn`，不改变退出码。
- `N-switch` 累计枚举候选超过 `NSWITCH_ENUM_MAX` 或 `N` 无法解析为整数：抛 `loader.InputError`，`cmd_check` 捕获后仅打印该说明（经 `report.emit`）并返回 2，不输出 `机械检查：` 报告、不写 `--json-report` 文件，不留下半截报告。
- `--json-report` 写入失败沿用 5-2：先打印 `写不了报告文件：<path>（<exc>）`，返回 2；此时人读报告已打印，覆盖率段照常包含。
- `--rules` 成功输出退 0；无参数/未知选项等用法错误由入口退 2，沿用 5-2。

### `--rules` 输出追加

`_rules.rules_text()` 继续由 `vocab.RULES`、`schema` 规格表、`vocab` 词表/枚举、`loader.RANGE_SPAN_MAX` 生成；本子阶段追加：

- 规则段自动出现 B30–B58 与 W1；每条规则说明写清触发条件、检查对象与处理方向。
- 阈值行改为：
  `  阈值：DATA.body 整份内联字符数下限 30；编号区间展开上限 10000；N-switch 枚举累计候选上限 10 万（100000）；复审降级 TC 条数阈值常数 20、比例常数 0.25`
  该行必须同时含 `20`、`0.25`、`30`、`10 万`。
- 字段与枚举段追加：`N_SWITCH_RE：^[1-9]\d*-switch$`、`TABLE_WILDCARD：-`、`TABLE_ACTIONS_FEASIBLE：Y、N`、`TABLE_ACTIONS_INFEASIBLE：Y、N、-`、`TREE_ROOT_ID：ROOT`、`COMBO_PAIR_SEP：=`。
- 词表与阈值段追加一行覆盖率口径说明：`覆盖率 C = N÷T 的百分数保留一位小数、半位取偶，整数不写 .0；只写报告不写 JSON`；以及 `N-switch 的 element_ids 豁免内部重复检查（有序路径可重复经过同一转换）`。
- 不修改已有 B1–B29 的规则说明与已有词表解释。

## 错误表达（判据 5）

### `Issue` 定位约定

本子阶段所有问题都经 `Report.err`/`Report.warn` 追加 `Issue`，六要素沿用 5-2：`file` 为所在 JSON 文件名，`entry_id` 为所属条目编号（模型条目用模型 `id`，覆盖项条目问题用 TCOV `id`，模型级覆盖集合问题用模型 `id`，用例条目问题用 TC `id`，规程条目问题用 TP `id`，`DATA`/`ENV` 用对应编号；没有所属条目时写空串），`field` 为数组路径。

- 模型结构类问题：`file=loader.FILE_MODEL`，`entry_id=<TM id>`，字段路径以 `models[i]. …` 开头。
- TCOV 自身问题（`trace_refs`、`target_value`、形状、引用表行）：`file=loader.FILE_CASE`，`entry_id=<TCOV id>`，字段路径以 `coverage_items[i]. …` 或 `coverage_map[i]. …` 开头。
- 模型级覆盖集合问题（缺键、多键、重复键、R_ok 双射）：`file=loader.FILE_CASE`，`entry_id=<TM id>`，`field="coverage_items"`。
- 规程问题：`file=loader.FILE_PROC`，`entry_id=<TP id>`，字段路径以 `procedures[i]. …` 开头；涉及用例字段的 B56 定位在 `FILE_CASE` 对应 `cases[j].assertion_layer`，`entry_id=<TC id>`。
- 用例挂载/孤儿问题：`file=loader.FILE_CASE`，`entry_id=<TC 或 TCOV id>`，字段为 `coverage_map…` 或 `cases[i].pre_tc_refs`。
- 未引用提示：`file=loader.FILE_DATA`/`loader.FILE_ENV`，`entry_id=<DATA/ENV id>`，字段为 `data_items[i]`/`environment_items[i]`。
- 所有消息只写中文、标识符、引号内的原值与 BMP 标点；不把非 BMP 原字符写进消息（原值经 `safe_text` 最终兜底，规则自身也不主动回显可能含非 BMP 的整段原文之外的字符；本设计消息涉及的 id、键值取自 JSON 字符串，最终输出经 `report.emit` 统一过 `safe_text`）。

### 各规则消息要点

消息必须让读者从报告行直接知道哪个模型/条目、哪个字段、期望什么；以下为各规则消息的最小内容与关键固定短语，实施时可补全标点但不改变含义：

- B30：`<路径>：id「<id>」在模型内重复`（同 id 重复多次只报一次，定位在第二次出现处；分类树定位 `models[i].tree`）。
- B31：`<路径>：数组不能为空` 或 `数组内有重复值：<值>`。
- B32：`trace_refs 不能为空`；`tm_ref 指向的模型不存在`；`element_ids 不能为空`；`element_ids 引用的元素「<id>」在模型 <TM id> 中不存在`。
- B33：`trace_refs 不能跨不同 model_form（<形态列表>）`；`technique 应为「<期望>」，实际是「<实际>」`；`variant 与指向模型不一致：<TM 期望/实际列表>`。
- B34：`<路径>：引用数组内有重复项「<值>」`。
- B35：`from「<值>」不在 states 内`、`to「<值>」不在 states 内`、`event「<值>」不在 events 内`；`(states × events) 格子不完备，缺少：<状态×事件列表>`。
- B36：`element_ids 长度必须为 1（写单个<状态名/转换 id>）`；模型级 `模型 <TM> 的覆盖项缺少：…`、`模型 <TM> 出现期望集合外的覆盖项：…`、`模型 <TM> 的覆盖项重复：<键>（<TCOV 列表>）`；`0-switch` 的 `element_ids` 指到 `valid:false` 或不存在的转换归为不在 `E` 内并在消息指出档位。
- B37：`N-switch 的 element_ids 长度必须为 <N+1>，实际是 <len>`；`N-switch 序列中的转换「<id>」不存在或 valid 不是 true`；`相邻转换不衔接：<id> 的 to 与 <id> 的 from 不同`；模型级缺/多/重复格式同 B36，键用 `→` 连接序列显示。
- B38：`condition_stubs 不能为空数组` / `action_stubs 不能为空数组`；`规则 <R> 的 conditions 键与 condition_stubs 不一致：缺少 <列表>；多出 <列表>`（actions 同理）；`规则 <R> 的条件 <c> 取值「<v>」不在桩取值与 "-" 内`（值不是字符串时同样按 B38 报取值非法，不跳过）；`规则 <R> 的条件含 "-"，merged_note 不能为空`；`可行规则 <R> 的动作 <a> 只能是 Y 或 N，禁止 "-"`（值不是字符串或不是 Y/N 时指出实际值）；`不可行规则 <R> 的动作 <a> 只能是 Y、N 或 "-"`（值不是字符串时同样报）；`规则条件元组重复：<规则 id 列表>`。
- B39：`不可行通配规则 <R_b> 覆盖了具体可行规则组合 <R_a>`。
- B40：`指向判定表模型 <TM> 的 element_ids 长度必须为 1（写单个规则 id）`；`不可行规则 <R> 不导出 TCOV，不得被 trace_refs 指向`；`判定表模型 <TM> 的 TCOV 必须可行（infeasible_reason 为 ""）`；`模型 <TM> 缺少可行规则的覆盖项：<规则 id 列表>`；`规则 <R> 被多条 TCOV 覆盖：<TCOV 列表>`。
- B41：`分类树根节点 id 必须为 ROOT，实际是「<id>」`；`分类树 ROOT 下至少要有一个顶层分类`；`顶层分类「<id>」的子树内没有叶节点`；`指向分类树模型 <TM> 的 element_ids 长度必须为 1（最小化档写单个叶 id）`；`「<id>」不是叶节点，不能作为最小化档覆盖项`；`最大化档的每个顶层分类必须恰含 1 个叶节点，实际分类 <id> 出现 <n> 个`；重复、缺少按 B36 模型级格式，最大化键用排序叶 id 列表显示；最小化中的非叶/未知元素已逐条报，不再列入模型级多余。
- B42：`等价类 TCOV 的 trace_refs 必须恰指 1 个模型`；`指向等价类模型 <TM> 的 element_ids 长度必须为 1（写单个 classes[].id）`；模型级缺/多/重复格式同 B36。
- B43：`scenarios[<j>].step_ids 引用的步骤「<id>」不在 steps[].id 内`；`steps[<j>].actor「<id>」不在 actors[].id 内`。
- B44：`指向场景模型 <TM> 的 element_ids 长度必须为 1（写单个 scenarios[].id）`；模型级缺/多/重复格式同 B36。
- B45：`parameters 不能为空数组`；`参数 <j> 的 name 不能含 "=" 且在模型内唯一`（非空由 B8 报，空值此处跳过）；`成对档要求参数数不少于 2`；`基本选择档必须提供 base_values`；`base_values 的键集必须等于全部参数名集：缺少 <…>；多出 <…>`；`base_values.<参数> 的取值「<值>」不在该参数 values 内`；`constraints[<j>].forbid 不能为空对象`；`constraints[<j>].forbid 的参数名/取值不在 parameters 定义内：<…>`。
- B46：`组合 element_ids 元素「<值>」不是合法的「参数名=值」`（分别指出未知参数名或取值）；`同一 TCOV 内参数名「<名>」重复`；`<档位>档的 element_ids 形状不符合：<期望>`。
- B47：模型级缺/多/重复格式同 B36（键显示为 `A=1、B=2`）；`组合键 <键> 命中禁配约束 constraints[<j>] 但未标为不可行`。
- B48：`classes[<j>].min 不能大于 max`；`classes[<j>].step 必须大于 0`；`boundaries[<j>].class_id「<id>」不在 classes 内`；`side=<side> 时 value 必须等于对应类端点 <值>`；`class_id「<id>」与 side「<side>」的边界重复`；`classes 中的类没有任何 boundaries 引用：<类 id 列表>`。
- B49：`边界值 TCOV 必须写 target_value`；`只有边界值 TCOV 可以写 target_value`；`边界值 TCOV 的 trace_refs 必须恰指 1 个边界值模型`；`指向边界值模型 <TM> 的 element_ids 长度必须为 1（写单个边界 id）`；`target_value <值> 不属于边界 <B> 生成的点值`；模型级缺/多/重复格式同 B36（键显示为 `参数名=点值`）。
- B50：`TCOV <id> 缺少 coverage_map 行`；`coverage_map 行引用了不存在的 TCOV <id>`；`TCOV <id> 有多行 coverage_map`。
- B51：`可行 TCOV <id> 的 coverage_map.tc_refs 不能为空，请挂 TC 或核实后标为不可行`；`不可行 TCOV <id> 的 coverage_map.tc_refs 必须为空数组`。
- B52：`TC <id> 未出现在任何 coverage_map.tc_refs 中（孤儿 TC）`。
- B53：`规程 <TP> 的 ordered_tc_refs 不能为空`；`TC <id> 未被任何规程的 ordered_tc_refs 排到`。
- B54：`规程 <TP> 的 pre_tp_refs 不能包含自身`；`规程前置依赖成环：<TP 路径>`。
- B55：`用例 <TC> 的 pre_tc_refs 不能包含自身`；`用例前置成环：<TC 路径>`；`用例 <TC_x> 的前置 <TC_y> 在规程 <TP_x> 中不满足顺序：既不在同规程的先行位次，也不在任何前序规程（pre_tp_refs 传递闭包）内`。
- B56：`规程 <TP> 的 executor 是「脚本」，其用例 <TC> 的 assertion_layer 必须是「落在输出上」，实际是「<值>」`。
- B57：`用例 <TC> 在同一组合模型 <TM> 下覆盖了参数「<名>」的多个取值：<值列表>`；`用例 <TC> 在同一分类树模型 <TM> 下覆盖了顶层分类「<类>」的多个叶节点：<叶列表>`。
- B58：`模型 <TM> 未被任何 model_trace 的 tm_refs 引用`。
- W1：`data_refs 字段未引用（文本是否提及见对照材料）`、`env_refs 字段未引用（文本是否提及见对照材料）`。

## 并发安全（判据 6）

- `checks.cmd_check(...)`：可以由多个调用方并发调用，各次调用使用各自的 `Docs`、`Report` 与局部集合，无共享可变状态；若多个调用同时写同一个 stdout 或同一个 `--json-report` 路径，由调用方自行串行或分别重定向，函数本身不负责加锁。`checks.cmd_rules()`：可以由多个调用方并发调用，只读 `vocab`/`schema`/`loader` 常量并写 stdout。
- `Report.coverage(text)`、`Report.format_text()`、`Report.to_json()`：否（同一 `Report` 实例不能被多个调用方并发使用；`cmd_check` 在单线程内按顺序调用，调用方若要共享同一 `Report` 须自行串行）。`Report` 不提供内部锁，也不复制输入。
- `Report` 的 `coverage_lines` 与 `issues` 由持有该 `Report` 的调用方独占，按调用顺序追加；`vocab` 的规则、枚举、正则与阈值是只读常量。
- 检查在单进程单线程内顺序执行；不创建线程、进程或异步任务；不读写共享全局可变状态。
- `model_state` 的 N-switch 枚举使用调用内局部列表与集合，不缓存跨模型或跨运行结果；累计候选上限在追加时立即检查，超限抛 `InputError` 结束本次检查。
- 不修改 `Docs` 中的任何对象；所有集合、映射都在各 `run` 内新建。

## 接口宽度（判据 7）

- 本份新增或改签名的公开函数只有 `Report.coverage(self, text: str) -> None`：参数共 2 个（含 `self`，业务参数 1 个 `text`，为字符串），未超过 4 个；签名不含 `Any`、`object` 等万能类型。`Report.coverage_lines` 为公开数据属性，不是函数。
- `Report.format_text(self)`、`Report.to_json(self)` 签名未改（`to_json` 原有返回注解中的 `Any` 属既有签名，不在本份重查）；`Report` 只增加一个用途明确的 `coverage(text)` 方法，不增加配置项、回调或通用备注接口；`Issue`、`has_errors`、`exit_code` 不变。
- `cmd_check`、`cmd_rules` 均不增加参数，签名未改；`check_docs.py` 不改。
- `vocab` 只增加检查与 `--rules` 直接需要的常量，不增加函数或类；`model_variant_of` 等辅助留在 `checks._shared` 私有，不公开到 `loader`。
- 各新子模块的 `run(docs, rep)` 是 `checks` 包内非公开调用约定（见「模块内部抽象」），不列入公开接口；各形态内部算法、索引与临时映射不跨模块使用。

## 数据结构（判据 8）

### `Report`

| 字段 | 类型 | 含义 |
|:---|:---|:---|
| `issues` | `list[Issue]` | 5-2 已定的一问题一条记录，六要素不变 |
| `coverage_lines` | `list[str]` | 本子阶段新增，每条是一行不含缩进与换行的覆盖率文本；初始为空 |

方法：`coverage(text)` 追加字符串；`format_text()` 在汇总行后按有内容与否输出覆盖率段；`to_json()` 不序列化 `coverage_lines`。`Report` 仍只有 2 个实例字段，不超过 15 个。

### `model_variant_of` 与元素池约定

- `_shared.model_variant_of(model) -> Optional[str]`：
  - 非对象或 `model_form` 不在 `MODEL_FORMS`：`None`。
  - `状态转移`：`strategy` 为对象且 `strategy.variant` 为字符串并全串匹配 `vocab.STATE_VARIANT_RE` 时返回该串，否则 `None`。
  - `判定表`、`等价类`、`边界值`、`场景`：`strategy` 为对象且 `strategy.variant == ""` 时返回 `""`，否则 `None`。
  - `分类树`：`strategy.variant` 在 `TREE_VARIANTS` 时返回该值，否则 `None`。
  - `组合`：`strategy` 为对象、`strategy.variant == ""`、`strength` 在 `STRENGTHS` 时返回 `strength`，否则 `None`。
  - 返回 `None` 表示模型档位不合法，形态检查跳过依赖档位的覆盖比较与覆盖率行（B12/B9 已报错）；不影响不依赖档位的结构检查。
- 元素池（`element_pool(model)`，仅 `model_common` B32 使用，按 `model_form` 与 `model_variant_of` 决定；各形态模块构造 `E` 时直接读本形态字段，不调用它）：
  - `状态转移`：档位 `全状态` 取 `states` 中字符串元素；其余合法档位取 `transitions[].id` 中字符串；档位非法返回 `None`。
  - `判定表`：`rules[].id` 中字符串（含不可行规则，存在性由 B40 另判）。
  - `分类树`：递归全树节点 `id` 中字符串（含内部节点，叶语义由 B41 判）。
  - `等价类`：`classes[].id` 中字符串。
  - `组合`：返回 `None`（`P=V` 的解析与定义校验归 B46，不在 B32 重复）。
  - `边界值`：`boundaries[].id` 中字符串。
  - `场景`：`scenarios[].id` 中字符串。
  - 数组非列表或元素结构不可用时返回 `None`（由 B3/B4 负责）；B32 在池为 `None` 时跳过该模型的元素存在性检查，但 `trace_refs` 非空与 `element_ids` 非空仍检查。
- 形态期望键 `E` 的键表示：
  - 状态转移 `全状态`、`0-switch`、`全转移`：`str`（状态名或转换 id）；`N-switch`：`tuple[str, ...]`（有序转换 id）。
  - 判定表：`str`（规则 id，期望集合为 `R_ok`）。
  - 分类树 `最小化`：`str`（叶 id）；`最大化`：`frozenset[str]`（每个顶层分类恰一个叶 id）。
  - 等价类：`str`（类 id）。
  - 组合：`tuple[tuple[str, str], ...]`，参数取值对按参数名升序排序的元组，作为同一组合的唯一规范键。
  - 边界值：`tuple[str, Decimal]`（`param`，点值）。
  - 场景：`str`（场景 id）。
- 所有收集集合都用调用内局部 `set`/`dict`；不把键写回 `Docs`，不改 JSON 对象。

### 规则注册表

`vocab.RULES` 仍为元组，每项四元组 `(rule_id, level, title, description)`；追加顺序严格为 B30…B58、W1；等级 B30–B58 为 `LEVEL_ERR`，W1 为 `LEVEL_WARN`。`_shared` 不定义规则编号。

## 处理逻辑与判断顺序（判据 10）

### `checks.cmd_check` 编排

```
loader.load → 可选基线读取（均沿用 5-2，InputError 打印并退 2，不建/不写报告）
建 Report
try:
    schema.run(docs, rep)
    refs.run(docs, rep)
    decisions.run(docs, rep, baseline)
    text.run(docs, rep)
    model_common.run(docs, rep)
    model_state.run(docs, rep)
    model_table.run(docs, rep)
    model_tree.run(docs, rep)
    model_equiv.run(docs, rep)
    model_combo.run(docs, rep)
    model_boundary.run(docs, rep)
    model_scenario.run(docs, rep)
    coverage.run(docs, rep)
    cross.run(docs, rep)
    if legacy_keywords: legacy.run(docs, legacy_keywords, rep)
except loader.InputError as exc:
    report.emit(str(exc))
    return report.EXIT_USAGE
report.emit(rep.format_text())
可选 --json-report 写入（OSError → 打印写不了报告文件，退 2）
return rep.exit_code()
```

- 5-2 规则先跑，5-3 模块按上述顺序追加；`legacy` 仍在最后，保持 5-2 若传关键词时的相对位置。
- 捕获范围覆盖全部检查模块，只捕 `loader.InputError`（N-switch 超限）；其他异常不吞，按程序错误处理。
- 覆盖率行由形态模块按 `model_state → model_table → model_tree → model_equiv → model_combo → model_boundary → model_scenario` 的调用顺序追加，与 `coverage` 模块无关。
- 遍历与终止条件：除 N-switch 枚举外，所有循环只对 JSON 数组、字符串列表或有界集合做有限遍历，终止条件为列表/集合遍历完，不设额外次数上限；树递归随 JSON 节点深度有限终止（JSON 无循环引用）；图遍历（B54、B55）用已访问顶点集合保证每条边至多访问一次，遇已访问顶点结束该分支，发现一个环即停止该图的找环，全部起点结束后终止。分类树最大化与组合完全组合的期望键集按需求定义直接构造，需求未给这两类笛卡尔积另设规模上限，本子阶段不新增阈值（按正常输入规模处理；无适用非功能规模约束见判据 13）。N-switch 的深度优先枚举以路径长度达到 `N+1` 或全部分支探索完为终止条件，累计生成候选数超过 `NSWITCH_ENUM_MAX` 时提前以 `InputError` 终止（见 B37）。

### `model_common.run`（B30–B34）

1. 取 `Test Model Specification.json` 的 `models`；非列表则跳过（B4 已报）；只处理对象形态的模型。
2. **B30（模型内部元素 id 重复）**：按 `model_form` 只查启用数组（未知形态跳过）：
   - `状态转移`：`transitions[].id`。
   - `判定表`：`condition_stubs[].id` 与 `action_stubs[].id` 合在一起按先 `condition_stubs` 后 `action_stubs` 的顺序查模型内唯一；`rules[].id` 另在规则数组内查模型内唯一（重复定位 `models[i].rules`；与桩 id 不交叉比较）。
   - `分类树`：递归 `tree` 全树节点 `id`；重复定位 `models[i].tree`。
   - `等价类`：`classes[].id`；`边界值`：`classes[].id` 与 `boundaries[].id` 各自模型内唯一（两类数组之间不交叉比较）；`组合`：`parameters[].id` 与 `constraints[].id` 各自模型内唯一；`场景`：`actors[].id`、`steps[].id`、`scenarios[].id` 各自模型内唯一。
   - 只处理字符串 id（非字符串由 B4 报）；同一 id 多次出现只报一次，定位第二次出现项；路径使用 `models[i].<数组>[j].id`。
3. **B31（枚举数组非空不重复）**：
   - `状态转移` 模型的 `states`、`events`；`判定表` 模型每个 `condition_stubs[j].values`；`组合` 模型每个 `parameters[j].values`。
   - 数组非列表跳过（B4）；为空报错；取字符串元素查重复，重复值每个报一次；非字符串元素跳过（B4）。`states`/`events` 路径 `models[i].states` 等；`values` 路径 `models[i].condition_stubs[j].values` / `models[i].parameters[j].values`。
4. **B32（trace_refs 存在性与非空）**：遍历 `coverage_items` 对象行（索引 `i`，`id` 字符串用于 `entry_id`）：
   - `trace_refs` 非列表跳过（B4）；为空列表报 B32。
   - 每个 `trace_refs[j]` 对象：`element_ids` 非列表跳过（B4）；为空列表报 B32；对每个字符串元素，通过该 `trace_refs[j].tm_ref` 指向的模型查元素池：`tm_ref` 不存在时，若字符串以 `vocab.PREFIX_TM` 开头且其余全是数字，由 B5 负责（跳过）；否则报 B32 `tm_ref` 不存在。模型存在但元素池为 `None`（组合或结构不可用/档位非法）时跳过元素检查。池存在时逐元素检查，不在池内的字符串元素报 B32；同一项多个缺失元素可合并为一条列出。
   - `trace_refs` 为空时不报 B33。
5. **B33（trace_refs 形态、技术与档位一致）**：对每个有非空 `trace_refs` 且至少解析出一个已存在模型的 TCOV：
   - 收集已解析模型的合法 `model_form` 字符串集合（非字符串/非法形态跳过相应模型）。若集合含两个及以上不同形态，报 B33 并停止本 TCOV 的 B33 后续检查。
   - 形态唯一时：
     - 若 `TCOV.technique` 为字符串且在 `TECHNIQUES` 内，与 `TECHNIQUE_BY_FORM[形态]` 比较；不等报 B33（非法 technique 值由 B9 报，不重复）。
     - 对每个已解析模型，`expected = model_variant_of(model)` 非 `None` 且 `TCOV.variant` 为字符串时比较；收集所有不一致（`TM-x` 期望/实际），非空时报一条 B33。
   - 不检查跨不同模型的 `trace_refs` 元素是否互相一致（各模型分别核对元素存在性与覆盖）。
6. **B34（引用数组内部重复）**：对以下数组（非列表跳过，字符串元素查重复，每个重复值报一条，定位到字段）：
   - `cases[i].data_refs`、`cases[i].env_refs`、`cases[i].pre_tc_refs`（`entry_id=case.id`）；
   - `procedures[i].ordered_tc_refs`、`procedures[i].pre_tp_refs`、`procedures[i].env_refs`、`procedures[i].data_refs`（`entry_id=procedure.id`）；
   - `coverage_map[i].tc_refs`（`entry_id=""` 或行内 `tcov`？按本设计统一用 `entry_id=""`，字段 `coverage_map[i].tc_refs`）；
   - `model_trace[i].tm_refs`（`entry_id=""`，字段 `model_trace[i].tm_refs`）；
   - 场景模型的 `scenarios[j].step_ids`（`entry_id=模型 id`，字段 `models[i].scenarios[j].step_ids`）；
   - `coverage_items[i].trace_refs[j].element_ids`（`entry_id=TCOV id`）：仅当该 `trace_refs[j]` 指向的模型是 `状态转移` 且 `model_variant_of(model)` 匹配 `N_SWITCH_RE` 时豁免；其他所有情况（含模型不存在、档位不可判定、非 N-switch 状态档）都查。
   - 重复按出现顺序报第一次重复后的每个重复值（同一值只报一次即可；本设计取每个重复值一条）。

### `model_state.run`（B35–B37）

1. 取 `models` 中 `model_form == "状态转移"` 的对象模型，按声明顺序处理；非对象模型跳过。
2. **B35（结构）**：
   - `states`、`events` 为列表时，`transitions` 为列表时逐项（对象项）检查：`from`、`to` 为字符串且不在 `states` 字符串集合内 → 报对应字段；`event` 为字符串且不在 `events` 集合内 → 报对应字段；元素非字符串/缺失由 B3/B4 报，跳过。`from`/`to` 元素不是字符串时跳过该项比较。
   - 仅当 `states`、`events` 均为字符串列表且 `transitions` 所有对象项的 `from`、`event` 均为字符串时计算格子：期望 `{(s,e) for s in states for e in events}`，实际 `{(t.from,t.event)}`；缺失集合按 `states` 声明顺序、`events` 声明顺序排列，非空报一条 B35 列缺失对（`状态×事件`）。允许多条同格（同一 `(from,event)` 多个 guard），不报重复；`valid:false` 不豁免格子。
3. **B36（全状态、0-switch、全转移覆盖）**：
   - 仅当 `variant = model_variant_of(m)` 为 `STATE_VARIANT_ALL`、`STATE_VARIANT_ZERO`、`STATE_VARIANT_FULL` 且所需输入结构可用时执行；否则跳过本模型 B36 与覆盖率行（B12/B3/B4 已报）。“可用”：
     - `全状态`：`states` 为字符串列表；
     - `0-switch`/`全转移`：`transitions` 为对象列表且每项 `id` 为字符串、`valid` 为布尔（全转移不要求 valid 为真但要求类型可用；若 `valid` 非布尔则结构由 B4 报，跳过本模型覆盖）。
   - 构造 `E`：`全状态` = `states` 字符串集合；`0-switch` = `{id | valid is True}`；`全转移` = 全部 transition id。`E` 为字符串集合。
   - 收集 `rows(m)`：每条 TCOV 中 `trace_refs` 对象项里 `tm_ref == m.id` 的所有 `element_ids` 字符串按项顺序拼接；去重 TCOV 行本身。若 `trace_refs` 项指向模型但 `element_ids` 非列表/含非字符串，跳过该 TCOV 的键（B4 已报）。
   - 对每条 TCOV：`elements` 长度不为 1 → 报 B36（`entry_id=TCOV id`，字段 `coverage_items[i].trace_refs`）；长度为 1 时取 `key=elements[0]`；若 `key` 在 `E` 内，把 `(key, TCOV id, feasible)` 加入实际键表；若 `key` 不在 `E`，加入“期望集合外”表（记录 `key` 与 TCOV id），不加入实际键表（`0-switch` 档中若 `key` 是该模型 `valid:false` 的转换，消息仍按期望集合外报，可补充说明该档不导出无效转换）。
   - 用实际有效键表与 `E` 比较，三类模型级错误均定位 `file=FILE_CASE`、`entry_id=m.id`、`field="coverage_items"`：同一键出现多次报重复（列出键与 TCOV id）；`E` 中未出现的键报缺少（列出键）；“期望集合外”表非空报一条多余（列出键与 TCOV id）。可行键集与不可行键集按“全部 TCOV 键集 == E 且无重复”自然保证（每条 TCOV 只有可行或不可行之一，无重复即不重叠）。
   - 若 `E` 可构造，计算 `T = |E| - c_inf`、`N` 按口径，调 `_shared.add_coverage(rep, m.id, "状态转移", variant, T, N)`；即使有覆盖错误也输出该行。
4. **B37（N-switch 覆盖）**：
   - 仅当 `variant = model_variant_of(m)` 匹配 `N_SWITCH_RE` 时处理；从 `match` 取 `N`（组 1）并用 `_shared.parse_int` 转整数；`None`（数字过长，超出解释器整数位数限制）时抛 `loader.InputError`（消息见下，按规模超限退 2；`STATE_VARIANT_RE` 的正则本身接受任意多位数字，因此不能依赖 B12 报错，也不能静默跳过）。
   - 所需结构：`transitions` 为对象列表且每项 `id`、`from`、`to` 为字符串、`valid` 为布尔；否则跳过本模型 B37 与覆盖率行。有效转换 = `valid is True` 的项，按 `transitions` 声明顺序；`by_id` 记录 id → 转换（重复 id 由 B30 报，取首个并去重后枚举）。
   - 枚举 `E`：按深度优先顺序逐条走合法路径，用显式栈保存待探索的分支与当前路径（当前路径是可变 `list[str]`，追加/回溯为 O(1)，不逐层复制元组，也不使用 Python 递归以免撞递归深度上限）。每个有效转换按 `transitions` 声明顺序各作为一条起点路径（长度 1）；每新增一条起点路径或把当前路径扩展一个后继转换，累计候选数 `generated += 1`，若 `generated > NSWITCH_ENUM_MAX` 立即抛 `loader.InputError`。处理一条路径时：若其长度等于 `N+1`，把 `tuple(路径)` 加入 `E` 并回溯；否则按最后转换的 `to` 找所有 `from == to` 的有效转换（按声明顺序），依次尝试扩展；无后继可试时回溯，全部起点及分支探索完即终止。有效转换为空或无任何 `N+1` 长度路径时 `E` 为空集。
   - 上限口径是**累计候选数**（含起点、中间前缀与完整路径，不因去重而少计），因此 `N` 很大且只有一条自环路径时，生成第 `100001` 条前缀即抛 `InputError`，只走约 10 万步而不是 `N` 步；`N` 无法转整数时也直接抛 `InputError`。不要求不同转换或状态；自环序列合法；该限制落入 `loader.InputError`，不记为机械错。
   - `InputError` 消息：`状态转移模型 <TM id> 的 N-switch 枚举候选超过 10 万，无法一次完成机械检查；请改用较小档位或精简转换。`
   - 收集 `rows(m)` 的有效 `elements`（同 B36；`element_ids` 可为任意长度，N-switch 不查内部重复）。对每条 TCOV：
     - `len(elements) != N+1` → 报 B37；
     - 否则逐位置：每个 id 必须是有效转换 id（不存在或 `valid` 非真报 B37）；相邻两项 `prev.to == next.from` 不成立报 B37；任一不满足则不参与键比较；
     - 全部满足时 `key=tuple(elements)`。
   - 比较实际键与 `E`：同键重复、缺少、多余（多余即合法序列不在 `E`，实际由构造定义应相等，仍按集合比较报多余）同 B36；`T = |E| - c_inf`，`N` 按口径，输出 `状态转移[<variant>]` 覆盖率行。
   - N-switch 的 `element_ids` 重复检查已在 B34 豁免；B37 不检查重复元素，只检查长度、有效转换、衔接与序列集合。

### `model_table.run`（B38–B40）

1. 取 `models` 中 `model_form == "判定表"` 的对象模型；先汇总结构可用性标记：
   - `condition_stubs`、`action_stubs` 各自的“定义可用”：为列表且所有项为对象、`id` 为字符串（模型内唯一性由 B30 校验；若重复 id 仍可用于集合比较，按去重集合处理）。`rules` 结构可用：为列表且所有项为对象、`id`、`conditions`、`actions`、`infeasible_reason`、`merged_note` 分别为字符串/对象/对象/字符串/字符串（类型错误由 B4 报）。
2. **B38（结构）**：
   - `condition_stubs` 为列表且为空 → 报 B38；`action_stubs` 为列表且为空 → 报 B38；非列表跳过（B4）。
   - 当两组桩定义均可用且 `rules` 可用时，对每条规则 `r`（索引 j）：
     - `conditions` 键集与 condition stub id 集比较：键缺失与多余均非空时合成一条报错，分别列缺失 id、多余键（不自动补通配）。键集不等时跳过本规则的条件值域检查？仍可检查存在的键的值，但为避免不完整表引出多报，设计：键集不等时只报 B38 键集错误，跳过该规则的条件值域、`merged_note` 与元组查重；`actions` 键集同样独立检查，actions 键集不等时跳过动作值域。
     - conditions 键集完备时：每个条件桩 `c` 对应值 `r.conditions[c.id]`；不是字符串或不属于 `set(c.values 中字符串) ∪ {TABLE_WILDCARD}` → 报 B38（值不是字符串也报，消息指出实际值）。`has_dash = any(值为 TABLE_WILDCARD)`；`has_dash` 且 `r.merged_note.strip() == ""` → 报 B38。
     - actions 键集完备且 `r.infeasible_reason` 为字符串时：按可行性选择允许值集：可行（`==""`）为 `TABLE_ACTIONS_FEASIBLE`，不可行为 `TABLE_ACTIONS_INFEASIBLE`；每个动作桩 `a` 的值不是字符串或不在允许集 → 报 B38（可行规则额外在消息点明禁止 `"-"`）。`infeasible_reason` 非字符串由 B4 报，跳过动作值域。
   - 元组查重：当两组桩可用且规则可用时，对每条键集完备且所有条件值为字符串的规则，按 `condition_stubs` 声明顺序取 `tuple(r.conditions[c.id] for c in condition_stubs)`；同一元组出现多条的，对每个重复元组报一条 B38（列出规则 id，定位 `models[i].rules`，不报单条规则）。可行与不可行规则一起参与查重。
3. **B39（不可行通配覆盖可行规则）**：
   - 仅在两组桩可用、规则可用且所有相关规则键集完备、条件值均为字符串时执行；对规则对 `(r_a, r_b)`：`r_a.infeasible_reason == ""`、`r_b.infeasible_reason != ""`；`r_a` 的每个条件值都不等于 `TABLE_WILDCARD`；对每个条件桩 id，`r_b.conditions[id]` 属于 `{TABLE_WILDCARD, r_a.conditions[id]}`；满足则报一条 B39（`entry_id=m.id`，字段 `models[i].rules[j_b].conditions`，消息列两规则 id）。按规则声明顺序取 `r_b` 外层、`r_a` 内层；同一对只报一次；不跳过其他冲突对。
4. **B40（判定表覆盖与 `T`）**：
   - 仅在规则可用（每项含字符串 id 与字符串 `infeasible_reason`）时构造 `R_ok`（声明顺序去重；重复 id 由 B30 报）与 `R_bad`（不可行规则 id 集合）；否则跳过本模型 B40 键比较与覆盖率行（结构/类型错误已报）。
   - `rows(m)`：按 `_shared.tcov_rows_for_model` 取引用模型的行与对于该模型的 `elements`。对每条 TCOV：
     - 若 TCOV 可行状态为不可行（`infeasible_reason != ""`）且引用该模型：报 B40（判定表模型 TCOV 必须可行）；该 TCOV 不参与键比较与 `N`。
     - `elements` 长度不为 1：报 B40（TCOV 级）；不参与键比较。
     - 长度为 1 且元素 id 在 `R_bad`：报 B40（不可行规则不得被指向）；不参与键比较。
     - 长度为 1 且 id 是规则列表中的合法规则 id（含 R_ok）：若 `id ∈ R_ok` 且 TCOV 可行，加入实际键表；若 id 不在任何规则内，B32 已报（元素池不含），B40 跳过。
   - 实际键表比较：同一 R_ok 键被多条 TCOV 覆盖 → 重复报错（列 TCOV）；`R_ok` 中未覆盖的规则 id → 缺少报错（列规则 id）；不报“多余键”（R_bad 与未知 id 已分别由 B40/B32 报）。每条有效键都必在 R_ok，因此可行 TCOV 键集与 R_ok 双射由“无重复 + 无遗漏 + 无 R_bad/未知键”成立。
   - 若 R_ok 可构造，计算 `T = len(R_ok)`、`N` 按口径，输出 `判定表` 覆盖率行（无档位后缀）；即使有错误也输出该行。
5. 不检查 `rules[].infeasible_reason` 空壳/借口词（5-2 B14/B21 已查），不判断 `merged_note` 是否说清组合、`forbid` 与判定表无关。

### `model_tree.run`（B41）

1. 取 `models` 中 `model_form == "分类树"` 的对象模型，按声明顺序处理。
2. **B41 结构与覆盖**：
   - 若 `tree` 为对象：
     - `tree.id` 为字符串且不等于 `TREE_ROOT_ID` → 报 B41（字段 `models[i].tree.id`）。
     - `tree.children` 为列表且为空 → 报 B41（`分类树 ROOT 下至少要有一个顶层分类`，字段 `models[i].tree.children`）；跳过本模型覆盖检查与覆盖率行。
   - 递归收集树：仅当 `tree` 为对象且每个节点都是对象、`id` 为字符串、`children` 为列表时“树结构可用”；否则跳过本模型覆盖检查与覆盖率行（B3/B4 已报）。节点递归按声明顺序，叶节点为 `children == []`。
   - `variant = model_variant_of(m)`；为 `None` 时跳过覆盖检查与覆盖率行（B12 已报）。
   - **最小化**（`TREE_VARIANT_MIN`）：
     - `E = {叶节点 id}`（字符串集合；重复 node id 由 B30 报，集合去重）。
     - 对 `rows(m)`：`elements` 长度不为 1 → 报 B41（TCOV 级）；长度为 1 且 id 不是叶 id（可能是内部节点或不存在；不存在也由 B32 报，本规则仍报“不是叶节点”）→ 报 B41；有效键加入实际键表。
     - 比较重复、缺少按 B36 模型级格式（键与 TCOV/键列表）；非叶/未知元素已按 TCOV 级报 B41（未知也可由 B32 报），不再列入模型级多余；`T = |E| - c_inf`、`N` 按口径，输出 `分类树[最小化]` 覆盖率行。
   - **最大化**（`TREE_VARIANT_MAX`）：
     - `top_children` = `tree.children` 中每个直接子节点（按声明顺序）；对每个直接子节点，收集其子树全部叶 id 得集合 `K_j`。若任一 `K_j` 为空 → 报 B41 `顶层分类「<id>」的子树内没有叶节点`，跳过本模型覆盖检查与覆盖率行。
     - `E` = `{frozenset(combo) | combo ∈ product(*[sorted(K_j) ...])}`；每个 `combo` 从每个顶层分类取一个叶 id；集合元素个数为各 `|K_j|` 之积。若 `top_children` 为空已在上面跳过。
     - 对 `rows(m)`：先要求 `elements` 中每个元素都是某顶层分类子树内的叶 id（不存在/内部节点报 B41 或 B32）；然后对每个顶层分类 `j` 统计 `elements` 中属于 `K_j` 的叶 id 个数，必须恰为 1（不满足报 B41，消息指出分类与个数/叶 id）；全部满足时 `key = frozenset(elements)`，加入实际键表。
     - 比较重复（同 `frozenset` 键）、缺少、多余同 B36；`T = |E| - c_inf`、`N` 按口径，输出 `分类树[最大化]` 覆盖率行。
   - 最小化不要求内部节点被引用；最大化不要求每个叶单独出现（只要组合键集等于笛卡尔积）；均不做“每个叶至少出现一次”的额外检查。

### `model_equiv.run`（B42）

1. 取 `models` 中 `model_form == "等价类"` 的对象模型。
2. 仅当 `classes` 为列表且所有项为对象、`id` 为字符串时构造 `E = {classes[].id}` 并执行覆盖检查；否则跳过本模型覆盖与覆盖率行（B3/B4/B30 已报）。
3. 对 `rows(m)`（每个引用模型的 TCOV 行）：
   - 先在 TCOV 维度检查唯一性：每条指向等价类模型的 TCOV，其 `trace_refs` 长度必须为 1（只能指单个模型）；多个等价类模型共用同一 TCOV 时会重复看到同一行，用一个本轮局部 `shape_reported` 集合保证同一 TCOV 只报一次 B42 `等价类 TCOV 的 trace_refs 必须恰指 1 个模型`。不满足者不参与键比较。
   - `trace_refs` 长度为 1 时取该模型对应的 `elements`；长度不为 1（应有 1）→ 报 B42（同一 TCOV 只报一次）；长度为 1 取 `key=elements[0]`，若 `key` 不在 `E` → 归模型级多余（列键与 TCOV）；合法键加入实际键表。
   - 比较重复、缺少、多余同 B36；`T = |E| - c_inf`、`N` 按口径，输出 `等价类` 覆盖率行。类可重叠，不查跨 TCOV 互斥。
4. `trace_refs` 含等价类模型与其他形态混合时，B33 已报；本模块对 `trace_refs` 长度不为 1 仍可能报，按上述规则处理；不额外跨形态判断。

### `model_scenario.run`（B43–B44）

1. 取 `models` 中 `model_form == "场景"` 的对象模型。
2. **B43（引用）**：
   - `actors` 为对象列表且所有 id 为字符串时得 `actor_ids`；`steps` 为对象列表时，每个 `step.actor` 为字符串且不在 `actor_ids` → 报 B43（字段 `models[i].steps[j].actor`）；`actor` 非字符串/缺失跳过（B3/B4）。
   - `steps` 为对象列表且所有 id 为字符串时得 `step_ids`；`scenarios` 为对象列表时，每个 `scenario.step_ids` 为列表时，对每个字符串元素不在 `step_ids` → 报 B43（字段 `models[i].scenarios[j].step_ids`）；非字符串元素跳过（B4）。`step_ids` 数组内部重复由 B34 报。
   - 不要求 `steps`/`actors` 被 TCOV 引用。
3. **B44（覆盖）**：
   - 仅当 `scenarios` 为对象列表且所有项 `id` 为字符串时构造 `E = {scenario id}` 并执行覆盖；否则跳过覆盖与覆盖率行。
   - 对 `rows(m)`：`elements` 长度不为 1 → 报 B44（TCOV 级）；长度为 1 且 key 不在 `E` → 模型级多余（列 TCOV）；合法键加入实际键表。
   - 重复、缺少、多余同 B36；`T = |E| - c_inf`、`N` 按口径，输出 `场景` 覆盖率行。

### `model_combo.run`（B45–B47）

1. 取 `models` 中 `model_form == "组合"` 的对象模型。
2. **B45（结构前提）**：
   - `parameters` 为列表且为空 → 报 B45 `parameters 不能为空数组`；非列表跳过（B4）。
   - 对 `parameters` 中对象项：
     - `name` 为字符串时：为空（`strip()` 空）已在 B8 报，B45 不重复；含 `COMBO_PAIR_SEP` → 报 B45（字段 `models[i].parameters[j].name`）；模型内重复 name → 对每次重复（第二次及以后）报 B45；`name` 非字符串跳过（B4）。
     - `values` 非空与重复由 B31 负责；B45 不重复。
   - 若 `strength == STRENGTH_PAIR` 且合法参数数（name 为字符串的项数，按参数项计）< 2 → 报 B45 `成对档要求参数数不少于 2`（字段 `models[i].strength`）。
   - `constraints` 为列表时，对每个对象项 `c`：`forbid` 为对象时若 `len(forbid) == 0` → 报 B45（字段 `models[i].constraints[j].forbid`）；非空时逐键：参数名不在已定义参数名集合，或取值不是该参数 `values` 中的字符串 → 合并报 B45（字段 forbid，列出未知参数名/非法取值）。
   - `base_values`：
     - `strength == STRENGTH_BASIC` 且模型没有 `base_values` 键（或值为 `None`/缺失）→ 报 B45 `基本选择档必须提供 base_values`（字段 `models[i].base_values`）。
     - 若 `base_values` 存在且为对象（非对象由 B4 报）：键集与全部参数名集比较，不等报 B45（列缺少/多出）；对每个键在参数名集内的值，若不是该参数 `values` 中的字符串 → 报 B45（字段 `models[i].base_values.<参数名>`）。`base_values` 存在但 `parameters` 结构不可用（无法得到参数名集）时跳过键集/取值比较。
3. **B46（TCOV 形状）**：
   - 记“参数定义可用”：`parameters` 为非空对象列表，每项 `id`/`name` 为字符串，`name` 非空、模型内唯一、不含 `=`，`values` 为非空字符串数组且无重复；并记 `strength = model_variant_of(m)`（组合返回 `strength`，`None` 跳过本模型 B46/B47/覆盖率行）。`基本选择` 还要求 `base_values` 为对象且键集等于参数名集、所有取值合法；否则跳过本模型 B46/B47 覆盖（B45 已报）。`成对` 还要求参数数 >= 2，否则跳过 B47 与覆盖率行（B45 已报；B46 形状仍可报“参数不足”但本设计跳过本模型 B46/B47）。
   - 对 `rows(m)`：`elements = _shared.trace_elements_for(...)`：
     - 逐元素按 `partition(COMBO_PAIR_SEP)` 切第一个 `=`；无 `=`、参数名未知、取值不在该参数 `values` → 报 B46（TCOV 级，列出问题元素）；同一 TCOV 内参数名重复 → 报 B46（列出重复参数名）。任一解析/重复问题标记该 TCOV 形状无效，不参与键比较。
     - 解析有效得参数→取值映射（参数顺序按 `parameters` 声明顺序规范化）；按 `strength` 检查：
       - `单一选择`：键值对数必须为 1；否则报 B46；
       - `成对`：必须为 2 且两个不同参数名；否则报 B46；
       - `完全组合`：参数名集合必须等于全部参数名集合；否则报 B46；
       - `基本选择`：参数名集合必须等于全部参数名集合，且 `取值 != base_values[该参数]` 的参数个数至多 1；否则报 B46。
     - 形状合法的 TCOV 产生规范键 `tuple(sorted(pairs))`（`pairs` 为 `(参数名, 取值)`，按键名字符串升序排序）；形状不合法的 TCOV 不进入 B47 的键集比较。
4. **B47（全集与禁配）**：
   - 在参数定义可用、档位可用、基本选择基准可用的前提下构造 `E`：
     - `完全组合`：所有参数取值笛卡尔积，每个组合转换规范键。
     - `成对`：`itertools.combinations(参数按声明顺序, 2)` 的所有两参数所有取值对，规范键。
     - `单一选择`：每个参数每个取值的规范键。
     - `基本选择`：基准组合（全部参数取 `base_values`）+ 对每个参数 `p` 的每个 `value != base_values[p]`，生成 `p=value` 其余参数取基准的变体组合；规范键并集。
   - 对形状合法 TCOV 的实际键：重复键（同键多条 TCOV）报 B47 模型级；实际键不在 `E` 报模型级多余（列键与 TCOV）；`E` 中缺少报模型级缺少（列键）。键显示用 `、` 连接 `参数=值`。
   - 禁配：对每个结构可用的 `constraints[j].forbid`（非空对象、参数名/取值均在定义内；不合法跳过命中检查，B45 已报），构造 `forbid_pairs = frozenset((k,v))`；对每条形状合法 TCOV 的键对集合 `key_pairs`，若 `forbid_pairs <= key_pairs` 且该 TCOV `infeasible_reason == ""` → 报 B47 `组合键 ... 命中禁配约束 constraints[j] 但未标为不可行`（TCOV 级，字段 `coverage_items[i].infeasible_reason`）；同 TCOV 多个约束命中可合并或逐约束报，本设计取每条 TCOV 一条列出所有命中的约束索引。不可行 TCOV 命中或不命中 forbid 都不额外报。
   - 若 `E` 可构造，`T = |E| - c_inf`、`N` 按口径，输出 `组合` 覆盖率行；即使有 B46/B47 错误也输出该行（`E` 可构造且参数定义可用即可）。

### `model_boundary.run`（B48–B49）

1. 取 `models` 中 `model_form == "边界值"` 的对象模型。
2. **B48（结构与步长）**：
   - `classes` 为对象列表时，对每项 `c`：`min`、`max`、`step` 按 `Decimal(str(x))` 转换（仅当原值为 JSON 数字且非布尔；类型错误由 B4 报则跳过该比较）；`min > max` → 报 B48（字段 `models[i].classes[j].min`）；`step <= 0` → 报 B48（字段 `.step`）。`min == max` 合法。
   - 构造 `class_by_id`（字符串 id；重复由 B30 报，取首个）与 `class_ids`；`boundaries` 为对象列表时：
     - 每个 `b`：`class_id` 为字符串且不在 `class_ids` → 报 B48（字段 `models[i].boundaries[j].class_id`）；`side` 合法（`BOUNDARY_SIDES`）且 `value` 为数字且类存在时：`expected = class.min`（`lower`）或 `class.max`（`upper`），`Decimal(str(value)) != Decimal(str(expected))` → 报 B48（字段 `.value`）；`side` 非法由 B9 报，跳过端点等式。
     - 同 `(class_id, side)` 在 `boundaries` 中出现多次：对第二次及以后报 B48（字段 `models[i].boundaries[j]`，消息列 class_id 与 side）。
     - 每个 `class_id`（`classes` 中顺序）未被任何 `boundaries` 的 `class_id` 引用 → 合并报 B48（字段 `models[i].boundaries`，列出全部未引用类 id）。
3. **B49 全局 `target_value` 与边界 TCOV 形状**（在遍历模型前先对全部 `coverage_items` 执行一次）：
   - 对每条 TCOV，解析 `trace_refs` 中已存在模型的 `model_form` 集合：
     - 集合恰为 `{"边界值"}`：要求 TCOV 有 `target_value` 且值为 JSON 数字（非布尔）；缺失 → 报 B49 `边界值 TCOV 必须写 target_value`；非数字类型由 B4 报（不重复）。并检查 `trace_refs` 长度恰为 1（只指 1 个边界值模型）；不满足 → 报 B49（TCOV 级），标记该 TCOV 边界形状无效，不参与后续键比较。`trace_refs` 长度为 1 但 `element_ids` 长度不为 1 → 在模型阶段报 B49 并排除键比较（可在全局或模型阶段统一报一次）。
     - 集合非空且不含 `边界值`（即指向非边界值模型）：若 TCOV 含 `target_value` 键 → 报 B49 `只有边界值 TCOV 可以写 target_value`（字段 `coverage_items[i].target_value`）。集合为空（所有引用模型不存在或 `trace_refs` 为空）或混合形态（同时含边界值与其他形态）→ 跳过 B49（B32/B33 已报）。
   - 注意：非边界值 TCOV 含 `target_value` 的检查覆盖所有其他形态（含判定表/等价类/分类树/组合/场景/状态转移），不依赖其结构是否可用。
4. **B49 边界模型点值与覆盖**：
   - 对每个边界值模型 `m`，先判断“结构与档位可用”：`boundary_method` 在 `BOUNDARY_METHODS`（非法由 B9 报）、`classes` 与 `boundaries` 为对象列表且所有项 `id` 为字符串、类 `min/max/step` 为数字且 `min <= max`、`step > 0`、类 `param` 为非空字符串、类 id 模型内唯一、每个 `boundary.class_id` 属于类、`side` 合法、`value` 为数字且与端点相等（精确 Decimal 相等）、同 `(class_id, side)` 不重复、每个类至少被一条 boundary 引用；任一不满足则跳过本模型 B49 覆盖与覆盖率行（B48/B30/B9 已报）。`param` 的 `strip()` 非空由 B8 已查，覆盖构造仍取原字符串作分组键（不 strip）。
   - 对每个边界 `B`（`boundaries` 中顺序）按 `classes[B.class_id]` 与 `m.boundary_method` 生成点值集合 `points(B)`（全部 `Decimal`）：
     - 类 `min`、`max`、`step` 各自 `Decimal(str(x))`；`lower`：二值 `{min, min - step}`，三值 `{min - step, min, min + step}`；`upper`：二值 `{max, max + step}`，三值 `{max - step, max, max + step}`。
     - 按 `(param, 点值)` 收集到 `P`：`P` 为 `{(class.param, point) | point ∈ points(B)}` 的集合，同参数重复点去重；不同参数同值不合并。记录 `boundary_param[B.id] = class.param`。
   - 对 `rows(m)` 中每条 TCOV：
     - 若 TCOV 已在全局形状检查中标记无效（`trace_refs` 长度不为 1 或非单边界模型）或 `infeasible_reason` 状态导致不参与，跳过；实际上仅处理全局检查确认 `trace_refs` 恰为 1 个边界值模型 `m` 且 `target_value` 为数字的 TCOV。
     - `elements` 长度不为 1 → 报 B49（TCOV 级，若同一 TCOV 只处理一次）；元素 id 必须存在于 `boundaries`（不存在由 B32 报，B49 跳过键）；取该边界 `B`；`target = Decimal(str(target_value))`；若 `target not in points(B)` → 报 B49（消息指出边界 id 与目标值）；否则 `key = (boundary_param[B.id], target)`，加入实际键表。
   - 比较实际键与 `P`：重复键（同 `(param, 点值)` 多条 TCOV）、缺少、多余同 B36（键显示为 `参数=点值`；点值用 `str(Decimal)` 规范化，去掉指数写法差异？设计统一用普通十进制字符串 `format(d, "f")`，整数不写 `.0`）；`T = |P| - c_inf`、`N` 按口径，输出 `边界值` 覆盖率行。
   - 边界 TCOV 允许同一边界 `B` 被多条 TCOV 复用（每个点值一条），不查“一个 B 只被引用一次”；一个 B 的二值/三值点集内不同点值各为独立键 `(param, point)`，可分别挂 TCOV。
   - 数值比较全部 `Decimal(str(x))`；JSON 中的 `1` 与 `1.0` 都转成等价 `Decimal`，点值生成用十进制减法/加法避免二进制浮点误差。

### `coverage.run`（B50–B52）

1. 取 `FILE_CASE` 的 `coverage_items`、`coverage_map`；非列表则跳过（B4 已报）；只处理对象行。
2. **B50（一一对应）**：
   - 建 `tcov_ids`：`coverage_items` 中 `id` 为字符串的 id 集合（重复 id 由 B6 报；集合去重）。
   - 对 `coverage_map` 每行（索引 j，`tcov` 为字符串）：
     - `tcov` 不在 `tcov_ids` → 报 B50（字段 `coverage_map[j].tcov`，`entry_id=tcov`）；
     - 同一 `tcov` 出现多行 → 对第二行及以后报 B50（字段 `coverage_map[j].tcov`，`entry_id=tcov`）。
   - 对每个 TCOV id（`coverage_items` 声明顺序）：没有任何 `coverage_map` 行 `tcov == id` → 报 B50（字段 `coverage_map`，`entry_id=id`）。`coverage_map` 行缺 `tcov`/类型错由 B3/B4 报，跳过该行。
3. **B51（第①层）**：
   - 对每条 TCOV（`coverage_items` 声明顺序，`id` 为字符串；否则 B3/B4 已报跳过）：
     - 找 `coverage_map` 中第一条 `tcov == id` 的对象行；没有则跳过（B50 已报）。
     - 该行 `tc_refs` 非列表跳过（B4）；`infeasible_reason` 非字符串跳过（B4/B3）。
     - 可行（`infeasible_reason == ""`）且 `len(tc_refs) == 0` → 报 B51（`entry_id=id`，字段 `coverage_map[j].tc_refs`）。
     - 不可行（`infeasible_reason != ""`）且 `len(tc_refs) != 0` → 报 B51（同上）。
4. **B52（TC 挂载覆盖）**：
   - 从 `cases` 中取 `id` 为字符串的 TC（声明顺序去重）；收集所有 `coverage_map` 行 `tc_refs` 中字符串元素集合（非列表跳过）。
   - 每个 TC id 不在集合中 → 报 B52（`file=FILE_CASE`，`entry_id=TC id`，字段 `coverage_map`）。`tc_refs` 中 `TC-9` 悬空由 B5 报；本规则不重复。
5. 不在此模块计算覆盖率行；覆盖率行由各形态模块追加。

### `cross.run`（B53–B58、W1）

1. 取 `FILE_PROC` 的 `procedures`（对象列表）与 `FILE_CASE` 的 `cases`（对象列表）；非列表跳过（B4 已报）。
2. **B53（排程）**：
   - 每个规程对象（id 字符串）其 `ordered_tc_refs` 为列表且为空 → 报 B53（字段 `procedures[i].ordered_tc_refs`）；非列表 B4 跳过。
   - 收集所有规程 `ordered_tc_refs` 中字符串元素集合；每个 TC id（cases 中声明顺序去重）不在集合中 → 报 B53（`file=FILE_PROC`，`entry_id=TC id`，字段 `procedures`）。`ordered_tc_refs` 引用悬空 TC 由 B5 报；重复由 B34 报。
3. **B54（`pre_tp_refs` 无自引用与无环）**：
   - 每个规程对象（id 字符串），`pre_tp_refs` 为列表时：
     - 字符串元素等于自身 id → 报 B54（`entry_id=TP id`，字段 `procedures[i].pre_tp_refs`）。
     - 元素不在规程 id 集合 → 由 B5 报，跳过建边；元素重复由 B34 报。
   - 建图：顶点为规程 id（按 procedures 声明顺序去重）；边 `P -> Q` 表示 `Q ∈ P.pre_tp_refs` 且 Q 存在、Q != P。按规程声明顺序从每个顶点出发沿边做深度优先遍历，记录当前路径与已访问顶点：遇到当前路径上的顶点即发现一个环，提取该环并报一条 B54（`entry_id=环中声明顺序最靠前的 TP id`，字段 `procedures[i].pre_tp_refs`，消息按 `TP-1 → TP-2 → TP-1` 列出）；本图找环随即停止，不再枚举其它环（无环判定的目标是有环即报）。遍历遇到已访问且不在当前路径的顶点则回溯跳过；所有边与顶点遍历完或发现第一个环即终止，每个顶点/边至多访问一次。`self` 已在上面单独报，循环检测不把自环再报一次。
4. **B55（`pre_tc_refs` 顺序与无环）**：
   - 建 `tc_by_id`（cases 中对象且 id 字符串，首个）；`tc_locations[tc_id]` = 每个规程的 `ordered_tc_refs` 中字符串元素为 tc 的所有 `(规程索引, TP id, 位置 idx)`，按规程声明顺序、列表位置顺序记录。
   - 对每个 TC 对象（id 字符串）：
     - `pre_tc_refs` 非列表跳过（B4）；列表元素：
       - 等于自身 TC id → 报 B55（`file=FILE_CASE`，`entry_id=TC id`，字段 `cases[i].pre_tc_refs`）；
       - 不在 `tc_by_id`（`TC` 编号不存在）→ 由 B5 报，不建边、不用于顺序判断；
       - 重复由 B34 报，顺序检查按出现去重。
     - 建依赖图顶点为 TC id（声明顺序），边 `TC_x -> TC_y` 表示 `TC_y ∈ pre_tc_refs(TC_x)` 且 TC_y 存在且 `y != x`（自引用不建边）。按 B54 同样的深度优先遍历查找环：发现第一个环即报一条 B55（`file=FILE_CASE`，`entry_id=环中按 cases 声明顺序最靠前的 TC id`，字段 `cases[i].pre_tc_refs`，消息用 `TC-1 → TC-2 → TC-1`），并停止本图找环；跨 TP 环也在同一图中检测（含跨规程引用）。若本图发现环，跳过下面的顺序检查（已有环即文档不合法，不因环再叠加连锁顺序错误）；无环时继续检查每个 TC 的顺序。
     - 顺序检查：对每个 TC_x 的每个宿主 `(P, idx_x)`（`tc_locations[TC_x]` 中每个位置；若 TC_x 未被任何 TP 排到，跳过顺序检查，B53 已报）：
       - 计算 `TP_before(P)`：从规程 P 的 `pre_tp_refs` 沿已有规程 id 求传递闭包（不含 P 自身；遇环用 visited 终止，B54 已报）；仅含存在的规程 id。
       - 对每个 `TC_y ∈ pre_tc_refs(TC_x)`（存在、非自身、去重）：
         - 合法条件：存在 `(Q, idx_y) ∈ tc_locations.get(TC_y, [])` 满足 `(Q == P and idx_y < idx_x)` 或 `Q in TP_before(P)`。
         - 无合法位置 → 报 B55（`entry_id=TC_x`，字段 `cases[i].pre_tc_refs`，消息含 TC_x、TC_y、宿主 TP P 的 id）；同一 `(TC_x, 宿主 P, TC_y)` 只报一次。若 TC_x 有多个宿主 TP，每个宿主分别检查并可按宿主各报一条；同一失败条件不因 `TC_y` 多个出现重复报。
       - 多个前序规程传递闭包豁免：只要求 TC_y 出现在任一前序规程（其有序列表任意位置）即满足跨 TP 条件；不要求在前序规程的末位或特定位次。
5. **B56（执行器与断言层次单向配对）**：
   - 对每个规程对象（id 字符串、`executor == EXECUTOR_SCRIPT` 严格全等）：
     - `ordered_tc_refs` 为列表时，按顺序遍历字符串元素（同一规程同一 TC 已报过则跳过去重），查 `tc_by_id`；若 TC 存在且其 `assertion_layer` 为字符串、属于 `ASSERTION_LAYERS` 且不等于 `ASSERTION_OUTPUT` → 报 B56（`file=FILE_CASE`，`entry_id=TC id`，字段 `cases[j].assertion_layer`，消息含 TP id、实际值）。`assertion_layer` 非字符串/缺失由 B3/B4 报，非法枚举值由 B9 报，均跳过 B56。
     - `executor` 为 `控制器`/`子代理` 时不检查，即使其下有 `落在输出上` 的 TC 也合法。
6. **B57（互斥挂载）**：
   - 对每个 TC id（cases 中对象 id 字符串，按声明顺序）：从 `coverage_map` 中找出所有 `tc_refs`（列表）含该 TC id 的行（保持 `coverage_map` 声明顺序）；对每行 `tcov`，查 `coverage_items` 中 id 等于该 `tcov` 的对象行（重复 id 取首个）；仅当 TCOV 对象存在且 `infeasible_reason == ""` 时参与。收集这些可行 TCOV 的 id（按集合去重，避免同一 TCOV 经多行 coverage_map 重复）。
   - 对每个参与 TCOV，遍历其 `trace_refs` 对象项：对其 `tm_ref` 指向的已存在模型 `m`，若 `m.model_form` 不在 `{组合, 分类树}` 则跳过（明令不查其他形态）；否则取 `_shared.trace_elements_for(tcov, m.id)` 加入 `per_model[m.id]` 的字符串元素列表（保持行顺序）。
   - 对每个 `m` 汇总后：
     - **组合**：用参数名→取值集合 `param_values`：对每个 `element` 字符串按 `partition("=")` 解析（无 `=` 或参数名空跳过——B46 已报）；加入 `param_values[name]` 的取值；若存在某参数 `len(values) >= 2` → 收集违规；只要存在任一违规则报一条 B57（`file=FILE_CASE`，`entry_id=TC id`，字段取该 TC 在 `coverage_map` 中首次出现的行的 `coverage_map[<row>].tc_refs`，消息列出参数名与取值列表）。不要求元素值一定在当前模型参数定义内（B46 已报）；只查同名参数多值。
     - **分类树**：从实际 `tree`（若 `tree` 为对象且 `children` 为列表）取根的直接子节点，递归取每个直接子节点的子树叶 id 集合 `K_j`，建立 `leaf_to_top` 映射（叶 id → 直接子节点 id；重复 id 由 B30 报）。收集 `per_model[m.id]` 中出现了且属于某 `K_j` 的叶 id，按顶层分类分组；若某顶层分类出现 >= 2 个不同叶 id → 收集违规；有任一违规则报一条 B57（位置同上，消息列出顶层分类 id 与叶 id 列表）。非叶/未知元素跳过（B32/B41 已报）；`ROOT` 的直接子节点自身是叶时其 `K_j` 含自身。节点无显式层深时按从根出发的首个直接子分类祖先归组，正是上述映射。
   - 同一 TC 同时覆盖多个模型时按模型分别检查、分别报；组合与分类树之外的模型一律不检查。
7. **B58（模型追踪覆盖）**：
   - 收集 `FILE_MODEL` 的 `model_trace`（对象列表）中每行 `tm_refs` 的字符串元素（非列表跳过）；得到被引用模型 id 集合。
   - 对 `models` 中每个对象模型（id 字符串，按声明顺序去重）：若 id 不在集合 → 报 B58（`file=FILE_MODEL`，`entry_id=TM id`，字段 `model_trace`）。`tm_refs` 中悬空 `TM-n` 由 B5 报、内部重复由 B34 报；不要求 `tm_refs` 非空，也不要求跨 `model_trace` 行去重。
8. **W1（`DATA`/`ENV` 字段零引用提示）**：
   - 数据引用集合：遍历 `cases` 与 `procedures` 的对象项，取 `data_refs` 为列表时的字符串元素（非列表跳过 B4）；环境引用集合同理取 `env_refs`。
   - 对 `FILE_DATA` 的 `data_items` 中每个对象（`id` 为字符串，按声明顺序）：若 id 不在数据引用集合 → `rep.warn(FILE_DATA, id, f"data_items[{j}]", vocab.RULE_UNUSED_DATA_ENV, "data_refs 字段未引用（文本是否提及见对照材料）")`。
   - 对 `FILE_ENV` 的 `environment_items` 中每个对象（`id` 为字符串）：若 id 不在环境引用集合 → `rep.warn(FILE_ENV, id, f"environment_items[{j}]", vocab.RULE_UNUSED_DATA_ENV, "env_refs 字段未引用（文本是否提及见对照材料）")`。
   - 只统计 `data_refs`/`env_refs` 字段，不读正文文本；不报 `err`，不影响退出码；`DATA`/`ENV` 定义本身非列表/项非对象跳过（B4 已报）。
9. `cross` 不检查 `TP` 的 `executor` 枚举等 5-2 已查项；不检查 `DATA`/`ENV` 文本提及。

### `_rules.rules_text`

- 规则段遍历扩展后的 `vocab.RULES`，自动包含 B30–B58 与 W1，按注册表顺序打印。
- 阈值行、字段/枚举行、词表与覆盖率口径行按「输入输出契约」的 `--rules` 追加节修改；不新增单独函数维护规则列表，不打印与检查不一致的第二份规则。
- `USAGE` 与 `_USAGE_LINES` 保持 5-2 两份；本子阶段不新增子命令，不改用法行；`--rules` 输出末尾仍一个换行。

## 错误处理（判据 11）

- **输入错误**：默认检查读文件、JSON 解析、缺文件失败由 `loader.load` 抛 `InputError`，`cmd_check` 已在 5-2 捕获并退 2；本子阶段不改变该路径。`--base` 基线错误沿用 5-2。
- **规模超限**：N-switch 累计枚举候选超过 `NSWITCH_ENUM_MAX` 或 `N` 无法解析为整数时抛 `loader.InputError`（由 `model_state` 抛出），`cmd_check` 的统一 `try/except loader.InputError` 打印消息并返回 2；不写任何 `Report` 输出，不写 `--json-report`，不留半截文件。分类树最大化与组合完全组合不另设规模上限（需求未规定）。
- **畸形 JSON 值**：所有新规则先检查类型与容器再取值；非列表数组、非对象项、非字符串 id/字段、缺失字段一律跳过对应判定（由 B3/B4/B7/B8/B9/B12/B28 等 5-2 规则报告），不抛 `TypeError`/`KeyError`/`AttributeError`/`IndexError`。数值比较仅对 JSON 数字且非布尔执行；`Decimal(str(x))` 只在这些值上调用。
- **依赖不可构造**：当模型结构不合法导致 `E`、`R_ok`、`P`、全树、参数定义或档位不可构造时，跳过该模型的覆盖比较与覆盖率行，已报的结构错误保留；不产生大量由结构错误引发的连锁“缺少覆盖项”误报。对于 `combined` 形状错误，仍按规则对其余可构造的键做集合比较，缺漏照报；不吞掉合法覆盖缺口。
- **集合比较的重复/缺少/多余**：模型级覆盖问题集中定位在 `FILE_CASE` 的 `coverage_items`（`entry_id=TM id`），TCOV 自身形状/存在性问题定位到对应 `coverage_items[i]`（`entry_id=TCOV id`）；同一条错误不因同模型多个 TCOV 循环重复报同一根因（例如不可行规则被指向只报该 TCOV 的 B40，不再作为 R_ok 多余键再报）。
- **空/零边界**：`T == 0` 不除零；`E` 为空（例如无叶分类树、参数无值等）只在结构合法且公式允许时构造并输出 `T`；`N-switch` 无完整序列时 `E` 为空，TCOV 缺失/多余按集合报，覆盖率行照常输出。
- **消息安全**：所有 `Issue.message` 与 `InputError` 文本最终经 `report.emit` 的 `safe_text`；规则构造消息时不对整个 JSON 字符串做无界回显（仅列 id、键、值列表）；不输出非 BMP 字符。
- **写报告失败**：`--json-report` 的 `OSError` 仍由 `cmd_check` 捕获，打印 `写不了报告文件：<path>（<exc>）` 并退 2；覆盖率行此时已打印在人读报告中。
- **不捕获程序错误**：除 `loader.InputError` 外的异常不静默吞掉；测试用正常结构覆盖错误路径，避免把编程错误伪装成检查结果。

## 状态与转换（判据 9）

- 本子阶段没有跨运行持久状态：每次 `cmd_check` 新建 `Report` 与所有局部集合，读同一份 `Docs`；运行结束不保留缓存。
- `Report` 内部状态只有追加：`issues` 与 `coverage_lines` 从空列表开始按执行顺序增长；`has_errors`/`exit_code` 只看 `issues` 中 `err` 的存在，`coverage()` 不改退出码。
- 每个新模块的 `run` 是无状态函数：输入 `Docs`（只读）与 `Report`（追加），不修改 `Docs`、不修改其他模块读到的集合；模块调用顺序决定 `coverage_lines` 与 `issues` 的追加顺序，重复运行同一输入产生相同文本（除遍历集合时必须按声明顺序排序/保序）。
- N-switch 枚举的显式栈与当前路径是 `model_state` 调用内临时状态，不跨模型保留；超限时直接终止本次运行（退 2），无部分状态写出。

## 模块内部抽象（判据 12）

以下为 `checks` 包内私有抽象，只在 `checks` 内复用，不登记为跨模块公开接口；涉及两个及以上子模块的共享逻辑集中于 `_shared.py`，禁止各子模块各写一份。

包内子模块调用约定：每个新子模块提供 `run(docs: loader.Docs, rep: report.Report) -> None`，只读写 `Docs` 与 `Report`；不返回值，不抛除 `loader.InputError`（仅 `model_state` 在 N-switch 超限时可能抛出）外的异常；`checks/__init__.py` 依次调用。`run` 是 `checks` 包内非公开约定，只由 `checks/__init__.py` 使用，不列入公开接口。

| 私有函数 / 约定（`checks._shared`） | 签名 | 使用者（数量） | 职责 |
|:---|:---|:---|:---|
| `model_variant_of` | `(model: Any) -> Optional[str]` | 5 个：`model_common`、`model_state`、`model_tree`、`model_combo`、`element_pool` | 按 `model_form` 返回合法档位或 `None`；组合返回 `strength`，无档位四形态返回 `""`；不合法返回 `None` |
| `element_pool` | `(model: Any) -> Optional[set[str]]` | 1 个：`model_common` B32；把七种形态与档位的元素池规则集中在一处，B32 不必内嵌形态与档位分支，后续形态扩展只改这一处 | 按形态与合法档位给出元素 id 池；组合与不可构造返回 `None` |
| `tcov_rows_for_model` | `(docs: loader.Docs, tm_id: str) -> list[tuple[int, dict[str, Any], list[str]]]` | 7 个：`model_state`、`model_table`、`model_tree`、`model_equiv`、`model_combo`、`model_boundary`、`model_scenario` | 返回每条引用该模型的 TCOV 行（索引、原对象、对应该模型拼接后的 `element_ids` 字符串列表）；同一 TCOV 多 `trace_refs` 项指向同模型时合并，TCOV 行按原顺序去重 |
| `trace_elements_for` | `(tcov: dict[str, Any], tm_id: str) -> list[str]` | 2 个：`tcov_rows_for_model`、`cross` B57 | 从单条 TCOV 拼接指定模型项的 `element_ids` 字符串（保持项顺序）；供 TCOV 行读取与互斥挂载使用 |
| `first_coverage_rows` | `(docs: loader.Docs) -> dict[str, tuple[int, dict[str, Any]]]` | 8 个：7 个形态模块、`coverage` B51 | 按 `coverage_map` 声明顺序，为每个 `tcov` id 记第一条对象行（缺省不存）；用于 `N` 恰取第一条 |
| `coverage_count` | `(rows: list[tuple[int, dict[str, Any], list[str]]], coverage_rows: dict[str, tuple[int, dict[str, Any]]]) -> int` | 7 个：7 个形态模块 | 按 `N` 口径计算：TCOV 可行（`infeasible_reason == ""`）且 `coverage_rows` 中该 TCOV 行 `tc_refs` 非空列表的 TCOV 行数 |
| `infeasible_count` | `(rows: ...) -> int` | 6 个：`model_state`、`model_tree`、`model_equiv`、`model_combo`、`model_boundary`、`model_scenario`（判定表不使用） | `rows` 中 `infeasible_reason != ""` 的 TCOV 行数 |
| `add_coverage` | `(rep: report.Report, model_id: str, form: str, variant: str, t: int, n: int) -> None` | 7 个：7 个形态模块 | 生成覆盖率行并调用 `rep.coverage(...)`；不参与退出码 |
| `coverage_line` | `(model_id: str, form: str, variant: str, t: int, n: int) -> str` | 1 个生产调用方：`add_coverage`（测试可直接调用验证行格式）；把覆盖率行的格式与方括号/分隔符规则从 `add_coverage` 拆出，改格式只改一处 | 有 `variant` 写 `[variant]`，无 `variant` 不写方括号；固定中文冒号与全角逗号 |
| `percent_text` | `(n: int, t: int) -> str` | 1 个生产调用方：`coverage_line`（测试可直接调用验证舍入）；把 `Decimal` 半位取偶、整数不写 `.0` 与 `T <= 0` 边界从行格式中隔离，单测可直接验算 | `Decimal` 百分比，半位取偶，整数不写 `.0`，`T <= 0` 边界按口径 |

`_shared.parse_int` 是 5-2 既有函数，不是本份新引入的抽象；B37 使用它解析 `N`，返回 `None` 时抛 `loader.InputError`（见 B37）。

各新子模块内部只保留本模块私有辅助（如 `_collect_nodes`、`_expected_keys`、`_parse_combo_element`、`_top_groups`、`_find_cycles`），不导出；`_shared` 不反向导入任何新子模块，不产生循环依赖。`checks` 内不共享可变中间结果：同一 `Docs` 被多个模块读取是只读的。

## 只写意图与层级分界（判据 14、15）

- 本设计写的是默认机械检查新增判定的行为契约：输入是什么、检查哪些字段与关系、期望集合如何构造、命中时报告什么、退出码是什么；不规定具体 Python 类层次、命名模式或代码组织风格。各模块内部实现用循环、集合、字典或生成器均可，只要满足「处理逻辑与判断顺序」和消息契约；不做无必要的抽象。
- 所有判定边界以 `requirements.md`、`issues/03`、`issues/04`、`issues/08`、`文档模板.md`、`覆盖率与完成准则.md` 的已定稿条款为准；本设计只把已定条款落到模块、接口、顺序与消息，不新增需求、不改语义判据、不补写 `risk_level` 选档规则、不写人工审核步骤、不写 `SKILL.md` 或 `references/` 的改法。
- 层级分界：模块划分与依赖方向沿用 `architecture-design.md`，不新增功能模块；`loader`/`vocab`/`report` 的公开接口改动为最小增量；字段名、类型、枚举、JSON 文件路径来自 5-2 与上游字段表，不在 `checks` 重复定义。5-4/5-5 的备料、对账、差异、复审转派逻辑不在本设计内，仅把复审阈值常量放进 `vocab` 供 `--rules` 展示。

## 测试与验收要点

- **新增测试文件**（放 `tests/test-case-design/`，均为独立可运行的 `unittest` 脚本，遵循既有运行方式）：
  - `test_checks_model_common.py`：B30–B34 的正例与反例，含分类树全树重复、判定表桩跨两数组重复、`trace_refs` 空数组/缺元素/跨形态/技术档位不一致、N-switch `element_ids` 豁免与其它档不豁免、引用数组重复定位。
  - `test_checks_model_state.py`：B35 格子完备与缺失列表；全状态（状态名、不要求 transitions 覆盖）、0-switch（`valid:false` 不导 TCOV）、全转移（`valid:false` 在 E）、N-switch 长度/衔接/自环重复/全集双射；`N-switch` 累计候选超过 `100000` 抛 `InputError`（用多分支小图在较少层数内超过上限，验证累计计数含中间前缀；另用单自环与 `N` 很大验证走到约 10 万条前缀即抛、不跑 `N` 步且不撞递归深度；`N` 数字长到 `parse_int` 返回 `None` 时也抛 `InputError` 退 2）。
  - `test_checks_model_table.py`：B38 桩非空/缺多键不补通配/条件值域/`merged_note`/可行与不可行动作值域/元组查重；B39 通配覆盖（含 `r_a` 含 `-` 跳过）；B40 R_ok 双射、不可行规则被指向、不可行 TCOV 指向判定表、`T = len(R_ok)`、`valid:false` 无此概念。
  - `test_checks_model_tree.py`：B41 根 id、顶层分类非空、最小化叶双射、最大化笛卡尔积（含每个顶层分类恰 1 叶、组合不完整、叶重复）、叶集合非“至少一次”误判。
  - `test_checks_model_equiv.py`：B42 单模型单元素双射、不可行类占位、`T = len(classes) - 不可行`、类重叠不报。
  - `test_checks_model_scenario.py`：B43 `step_ids`/`actor` 引用；B44 场景双射、`steps`/`actors` 不要求被 TCOV 引用。
  - `test_checks_model_combo.py`：B45 参数名唯一/不含 `=`/成对 >=2/基本选择缺 `base_values`/键集/取值/forbid 空与非法；B46 首 `=` 切割、参数重名、四档形状；B47 四档 E、重复/缺/多、不可行 TCOV 留清单、撞 forbid 必须不可行、未撞 forbid 可不可行、`T` 扣除。
  - `test_checks_model_boundary.py`：B48 min<=max/step>0/端点等式/重复/每类至少引用；B49 `target_value` 存在条件（边界必填、非边界禁止）、二值/三值点集、同参数并集去重、挂错边界、`Decimal(str(x))` 精度（如 0.1+0.2 类边界）、`(param, target_value)` 双射与 `T`。
  - `test_checks_coverage.py`：B50 `coverage_map` 对应（缺行/多行/重复）；B51 第①层可行非空/不可行空，错误文案；B52 孤儿 TC；`N`/`T`/`C` 报告行（含整数不写 `.0`、`66.7%`、`6.2%` 半位取偶、`T=0` 边界）；`coverage_lines` 不影响退出码、不进 `to_json`。
  - `test_checks_cross.py`：B53 空 `ordered_tc_refs`/孤儿 TC；B54 自引用/环（每图只报一条环且不再枚举其余环）；B55 自引用/环（含跨 TP 环，有环时跳过顺序检查）/同 TP 先行位次/跨 TP 传递前序豁免/多宿主逐处检查/未排到 TC 跳过；B56 `脚本` 单向配对（控制器/子代理混有输出层不报）；B57 组合同参数多值、分类树同顶层多叶、等价类/状态/场景不报；B58 模型未被引用；W1 `DATA`/`ENV` 零引用只 `warn`、被引用不提示、文案含「字段未引用（文本是否提及见对照材料）」。
- **`--rules` 测试**：`test_checks_legacy.py` 或新增测试断言 `--rules` 含 B30–B58、W1 全部规则 id/标题、`20`、`0.25`、`30`、`10 万`、`N_SWITCH_RE`、阈值线；断言 `RULES` 共 59 条且顺序 B1–B58、W1。
- **报告测试**：`test_report.py` 更新规则注册表期望（`[B1..B58, W1]` 与常量映射），新增 `Report.coverage`/`format_text` 覆盖率段（无 error、有 error、无 coverage 行时保持 5-2 输出）、`to_json` 不含覆盖率、退出码不受 `coverage()` 影响。
- **既有 5-2 测试适配**：
  - `test_checks_legacy.py` 的 `ChecksCommandTests` 夹具改为满足 5-3 全部规则（含模型结构、覆盖项、`coverage_map`、TC、TP、`model_trace`、DATA/ENV 引用），使 `cmd_check` 有效夹具仍退 0；断言首行仍为 `机械检查：0 个错误，0 个提示。`，并断言输出包含 `覆盖率：` 时按新报告结构验证；错误/输入错误/写 JSON 失败/`--base`/`--legacy-keyword` 用例保持原断言与退出码。
  - `test_report.py` 规则注册表断言、`test_check_docs.py` 中 `--rules` 断言（若写死条数或 B29 范围）随 59 条更新；其余 5-2 模块单测不变。
  - 若 5-2 任何端到端夹具因新增结构/覆盖检查报出错误，按本设计规则补齐夹具而不是放宽 5-3 规则；不得删除或弱化 5-2 已有断言（除明确随规则条数更新的计数断言）。
- **验收命令**：对 `tests/test-case-design/` 下本次涉及与既有全部单测（除 `test_example.py`，5-5 重写）逐个运行，全部退出码 0；对一份最小有效产出目录运行 `python plugin/skills/test-case-design/scripts/check_docs.py <目录>` 退 0、首行 `机械检查：0 个错误，0 个提示。`、含 `覆盖率：` 行且无 `[err]`；对含覆盖缺口夹具运行退 1 且报告定位 TCOV 与规则；对 N-switch 超限夹具运行退 2、无 `机械检查：` 报告、无 JSON 报告写出；运行 `check_docs.py --rules` 退 0 且含全部新规则与阈值。
