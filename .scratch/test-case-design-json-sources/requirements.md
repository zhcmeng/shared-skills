# 需求：test-case-design 改六个 JSON 源与机械/语义复查重构

## Status

needs-info

## 范围内

| 项 | 内容 |
|:---|:---|
| 产出本体 | 测评方案本体是六个 JSON 文件，一一对应六份文档：`Test Model Specification.json`（测试模型规格说明）、`Test Case Specification.json`（测试用例规格说明）、`Test Procedure Specification.json`（测试规程规格说明）、`Test Data Requirements.json`（测试数据需求）、`Test Environment Requirements.json`（测试环境需求）、`Decision Basis.json`（决策依据）。<br>六个 JSON 是方案唯一的本体：条目、字段、追溯关系都写在里面。 |
| 产出本体 | 产出目录只产出六个 `.json` 文件，不产出六份 `.md` 文档；脚本也不从 JSON 生成 Markdown 视图。产出目录位置规则沿用现行：由用户或调用本技能时给出；没给先问，不猜默认路径；目录不存在就建。 |
| 格式基线 | 六个文件与格式以原型基线六份 JSON 为基础复用（字段表与基线见 `context/prototype-json-formats.md`），并按本文「通用特征」至「边界值」各行口径执行。 |
| 通用特征 | 键名英文 `snake_case`、文本中文；引用用编号字符串或数组；编号前缀 `TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`；`english_name` 匹配 `^[a-z][a-z0-9_]*$`；`models[].model_form` 七值 `状态转移`/`判定表`/`分类树`/`等价类`/`组合`/`边界值`/`场景`；`coverage_items[].trace_refs` 为 `[{tm_ref, element_ids}]`；`DEC` 顶层 `user_decisions`/`model_decisions` 两数组，条目 6 字段 `{id, step, decision, alternatives, rationale, source}`（`source` 取 `用户给的`/`技能定的`/`从测试项推的`，`id` 跨两数组 1 起连号）；覆盖率 `T`/`N`/`C` 不写进 JSON；`TC.input`/`preconditions`/`expected` 为字符串；`DEC` 条目为 6 字段 `{id, step, decision, alternatives, rationale, source}`。 |
| 字段白名单 | 各对象字段白名单固定，白名单外的键报未知字段机械错：`Test Procedure Specification.json` 顶层仅 `{"procedures"}`；`procedures[]` 12 键 `{id, english_name, goal, executor, change_scope, startup, ordered_tc_refs, relation, stop_and_teardown, env_refs, data_refs, pre_tp_refs}`；`coverage_map[]` 条目仅 `{tcov, tc_refs}`；`rules[]` 5 键 `{id, conditions, actions, infeasible_reason, merged_note}`；`strategy` 3 键 `{techniques, note, variant}`；`transitions[]` 7 键 `{id, from, event, guard, to, action, valid}`；`data_items[]` 5 键 `{id, english_name, description, body, reset_requirement}`；边界值 `classes[]` 6 键 `{id, name, min, max, step, param}`。 |
| 档位与值域 | `models[].strength`（仅组合模型顶层）取 `完全组合`/`成对`/`单一选择`/`基本选择`；`TCOV.variant` 按模型形态取值：组合同 `strength`，分类树取 `最小化`/`最大化`，状态转移取 `全状态`/`全转移`/`0-switch`/`<N>-switch`（全串匹配 `^(全状态\|全转移\|0-switch\|[1-9]\d*-switch)$`，写具体的 `1-switch`/`2-switch` 等），其余四门严格 `""`；`TCOV.technique` 与其 `trace_refs` 指向模型的 `strategy.techniques[0]` 一致，同一 TCOV 不跨不同 `model_form`。 |
| `strategy` 与 `model_variant_of` | `strategy` 3 键 `{techniques, note, variant}`；`techniques` 单元素且等于该 `model_form` 对应的七门技术全称；`TCOV.technique == strategy.techniques[0]`；档位唯一取数函数 `model_variant_of(m)`：组合返回 `m.strength` 且要求 `strategy.variant == ""`，分类树与状态转移返回 `strategy.variant`，其余四门要求 `strategy.variant == ""` 并返回 `""`；`TCOV.variant` 严格等于 `trace_refs` 每个指向模型的 `model_variant_of(m)`。 |
| `risk_level` | `risk_level` 只在 `分类树`/`组合`/`状态转移` 三门有档位模型的 `models[].risk_level` 出现（必填 `高`/`中`/`低`，只用于选档）；无档位四门模型的 `models[]` 与 `coverage_items`/`cases`/`procedures` 的字段白名单不含该键，出现即报未知字段机械错。 |
| 覆盖率 100% | 覆盖率统一 100% 两层硬查：第①层全部模型，不可行 TCOV 的 `tc_refs == []`、每条可行 TCOV 的 `tc_refs` 非空；第②层全部模型，按 `model_variant_of(m)` 核对可行 TCOV 键集等于期望键集 `E` 去不可行键集并核对公式 `T`；`N`、`T`、`C` 只写脚本报告。语义判据 `5.4` 审 `risk_level` 与选档相符。 |
| 判定表 | `rules[]` 5 键 `{id, conditions, actions, infeasible_reason, merged_note}`；`infeasible_reason` 空/非空统一判定函数（可行严格 `""`；不可行 `strip()` 非空且不在空壳词表 `{无, 没有, 不适用, N/A, n/a}`、不命中借口词表）；不可行规则不导 TCOV；可行规则集合 `R_ok` 的条数即 `T`；可行规则与指向该模型的可行判定表 TCOV 的 `trace_refs` 规则 id 一一双射（`element_ids` 长度 1、TCOV 键不重复、无 `R_ok` 外多余键），不可行规则不被任何 TCOV `trace_refs` 指向。 |
| 判定表 | `condition_stubs`/`action_stubs` 非空数组；`condition_stubs[]` 3 键 `{id, name, values}`（`values` 非空不重复 string 数组），`action_stubs[]` 2 键 `{id, name}`；桩 `id` 模型内唯一非空、`name.strip()` 非空；每条规则强制桩键完备（`conditions` 键集与 `actions` 键集分别等于全部桩 `id` 集，缺/多键报错并列桩 `id`，脚本绝不自动补 `"-"`）；`conditions[k]` 取对应桩 `values` 或 `"-"`，含 `"-"` 时 `merged_note.strip()` 非空；可行规则 `actions[k]` 严格取 `"Y"`/`"N"`（禁 `"-"`），不可行规则取 `"Y"`/`"N"`/`"-"`；按 `condition_stubs` 声明顺序取条件取值元组，两条规则元组相同报重复；不可行通配规则覆盖具体可行规则时报错（不可行规则每键值取 `"-"` 或等于该可行规则同键值，可行规则条件含 `"-"` 时跳过）。 |
| 状态转移 | `states`、`events` 均非空不重复 string 数组；`transitions[]` 7 键 `{id, from, event, guard, to, action, valid}`；`(states × events)` 格子完备（每格至少一条，允许 `guard` 多分支多条，不查 `(from,event)` 唯一）；`valid:false` 是无效/空转移条目、不是不可行：`全转移` 档 `valid:false` 转换对应 TCOV 默认可行（`infeasible_reason == ""`）且必须挂 TC，不得以「规格上的无效转移」为由标 `infeasible_reason`（只有测试上客观无法执行如前置状态不可达时才可标不可行并写理由，理由成立性由 `5.2` 审）；各档 `E`：`全状态` 档 `element_ids` 写 `states` 状态名字符串本身（与 `states` 双射，该档 `transitions` 不要求被 TCOV 引用），`0-switch` 为 `valid == true` 的转换 `id` 集，`全转移` 为全部 `transitions[].id`（含 `valid:false`），`N-switch` 只在 `valid == true` 的转换上按 `t[i].to == t[i+1].from` 枚举 `N+1` 步有序 `id` 序列（`element_ids` 长度 `N+1`、豁免数组内不重复、不要求每个有效转换都出现在某条序列中；枚举超 10 万退 2 报告）；四档 `T` 等于 `E` 的元素数减不可行 TCOV 条数。 |
| 等价类 | 强制 1 类 1 TCOV 双射：每条等价类模型 TCOV（含不可行类）`trace_refs` 指向单个模型、`element_ids` 长度 1 写单个 `classes[].id`；全部 TCOV 的 `element_ids` 单元素集合严格等于 `classes[].id` 全集；`T` 等于 `classes` 的条数减不可行 TCOV 条数；最小化方式经 `coverage_map` 一条 TC 挂多条 TCOV；等价类可重叠不查互斥。 |
| 场景与分类树 | 场景：TCOV 与 `scenarios[].id` 双射（`element_ids` 长度 1）；`steps`/`actors` 不要求被 TCOV 引用；`scenarios[].step_ids` 在 `steps[].id` 里、`steps[].actor` 在 `actors[].id` 里。分类树：`最小化` 与叶节点 `id` 双射（`element_ids` 长度 1，非叶节点不查）；`最大化` 按 `ROOT` 每个直接子分类的子树叶 id 集取笛卡尔积，每条 TCOV 在每个顶层分类恰含 1 个叶 id，键集恰等于该笛卡尔积全集。 |
| 组合 | 组合 TCOV 的 `trace_refs.element_ids` 为 `"参数名=值"` 字符串：按第一个 `=` 切分，参数名、取值在 `parameters` 定义内，同 TCOV 内参数名不重复；按档位核对单条形状（`单一选择` 1 个；`成对` 2 个不同参数；`完全组合` 覆盖全部参数；`基本选择` 覆盖全部参数且取值不等于 `base_values` 的参数至多 1 个）。`parameters` 非空、`name` 非空唯一且不含 `=`、`values` 非空无重复；`成对` 要求参数数 `>=2`；`base_values` 键集等于全部参数名集（若有该字段）。全部组合 TCOV（可行与不可行）键集严格等于档位全集 `E`；撞 `constraints[].forbid` 的键必须在清单且 `infeasible_reason` 非空、`tc_refs == []`（命中按组合键的参数-取值对集合包含 `forbid` 全部键值对；`forbid` 空对象或参数名/取值不在定义报机械错；未命中 `forbid` 的键也可因客观约束标不可行，理由由 `5.2` 审）；可行 TCOV 键集等于 `E` 去不可行 TCOV 键集，`T` 等于 `E` 的元素数减不可行 TCOV 条数（四档通用）。 |
| 边界值 | `boundary_method` 取 `二值边界`/`三值边界`；`classes[]` 6 键 `{id, name, min, max, step, param}`（`param` 为 `strip()` 非空 string，同一物理参数全部区间共用；`min <= max`、`step > 0` 且为增量距离）；边界值 TCOV 必填 `target_value`（number，非边界值 TCOV 写它报未知字段）；`boundaries[].class_id ∈ classes[].id`，`side` 取 `lower`/`upper`，`lower` 的 `value == classes[class_id].min`、`upper` 的 `value == classes[class_id].max`（同 `class_id` 同 `side` 两条报重复，每个类至少一条 `boundaries[]` 引用）；点值生成：二值 `lower` 取 `{min, min − step}`、`upper` 取 `{max, max + step}`，三值 `lower` 取 `{min − step, min, min + step}`、`upper` 取 `{max − step, max, max + step}`，按 `param` 分组并集去重得期望全集 `P`；每条边界 TCOV `trace_refs` 恰指 1 个边界值模型、`element_ids` 长度 1 写单个 `B`、`target_value` 属于该边界点生成的点值（同一重复点可由同参数两个边界生成时挂任一个合法）；全部边界 TCOV 的 `(param(B), target_value)` 两两不同且集合恰等于 `P`；可行 TCOV 键集等于 `P` 去不可行 TCOV 键集，`T` 等于 `P` 的元素数减不可行 TCOV 条数；数值算术与相等先 `Decimal(str(x))` 转十进制精确比较。 |
| 规程与 `pre_tp_refs` | `procedures[].pre_tp_refs` 只装必须先于本 TP 执行的前序依赖规程编号；`relation` 写自然语言先后/并行/独立说明；脚本查引用存在、不含自身、不重复、依赖图无环、跨 TP 的 `pre_tc_refs` 传递前序豁免；`g7-tp-pair-matrix` 条件为「一方 `pre_tp_refs` 含另一方，或双方 `pre_tp_refs` 有交集」。 |
| 规程与 `stop_and_teardown` | `procedures[]` 12 键白名单 `{id, english_name, goal, executor, change_scope, startup, ordered_tc_refs, relation, stop_and_teardown, env_refs, data_refs, pre_tp_refs}`；`ordered_tc_refs` 非空且无重复、无未被任何 TP 排到的孤儿 TC；`stop_and_teardown` 非空 string，写有序停止动作与收尾/复位/清理动作或如实无残留说明，禁只写触发阈值条件；`change_scope` 指跑规程是否改动测试项本体（`只读`/`会写`）。 |
| `executor` | `procedures[].executor` 严格裸三值 `脚本`/`控制器`/`子代理`（全等比较，禁括号说明）；`assertion_layer` 严格全等 `落在输出上` 或 `要读执行过程`；`executor == "脚本"` 与 `assertion_layer == "落在输出上"` 单向配对（`脚本` 类规程下全部 TC 为 `落在输出上`；`控制器`/`子代理` 混排 `落在输出上` 合法）；补充跑法写 `goal`/`startup`。 |
| 数据需求 | `data_items[]` 5 键 `{id, english_name, description, body, reset_requirement}`；`body` 必有且为 string，只放逐字照抄原文（`body` 纳入其余五份 JSON 的编号文本检查）；`description` 只放规格说明，`description.strip()` 与 `reset_requirement.strip()` 非空；`description.strip()` 等于 `正文见下面`/`正文见下` 报机械错；`body` 整份内联检查：`\r\n` 统一为 `\n` 并去首尾空白后长度不小于 30（阈值常量 30 写进 `--rules`）且为某条 TC 的 `input` 或 `preconditions`（同样规范化）的子串时报错；落成以 `DATA.body` 为唯一逐字照抄源。 |
| `DEC` | 分 `user_decisions`（`source` 必为 `用户给的`）与 `model_decisions`（`source` 取 `技能定的`/`从测试项推的`）；`DEC.step` 用 `^第 [0-6] 步$` 全串匹配；`DEC.alternatives` 整栏去空白后不落在 `无`/`没有`/`无其他`/`N/A`/`-`（整栏全等），`DEC.alternatives` 与 `DEC.decision` `.strip()` 后相同报错；`model_decisions` 只增不改（按 `id` 结构化深比较）；订正或撤销既有 `DEC` 用新增条目以 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 起头，既有条目一字不改。 |
| 编号自管 | 编号规则沿用：`TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-` 前缀，发号不跳号、删掉的空号不回收、编号在生存周期内不改；`DEC` 跨两数组 1 起连号。取号、查号、目录名收进 `test-case-design` 自己的脚本直接读 JSON 的 `id`，不改 `numbering-manager` 技能。 |
| 编号自管 | `issue` 只读发号水位：`TM-` 等某前缀下一号为 `max(A, B) + 1`，`A` 为当前六个 JSON 中所有 `id`（及冗余编号引用字符串）里该前缀最大号，`B` 为 `Decision Basis.json` 全文（含 `decision`/`alternatives`/`rationale` 文本，做区间展开）里出现的该前缀最大号；两处都没有从 `1` 起；`DEC-` 取当前最大 `DEC` 号 + 1；`overview` 打出当前采用的 `A`/`B` 水位供核对；发号子命令只读打印建议号，不替主模型写条目。 |
| 编号自管 | `names` 按 `procedures[].executor` 计算并输出 JSON 数组，每 TP 一项 `{"tp_ref", "executor", "dir_name": [...]}`：`executor == "脚本"` 时 `dir_name` 为 `[]`；`控制器`/`子代理` 时为按 `ordered_tc_refs` 顺序排列的目录名数组，格式 `tp<规程号段>-<位次段>-TC-<用例号>-<english_name>`，前两段补零宽度 `W = max(2, len(str(M)))`（`M` 为最大 TP 数字号与单 TP 最大 `len(ordered_tc_refs)` 的较大者），位次从 1 按 `ordered_tc_refs` 顺序数，`TC-<用例号>` 不补零，`<english_name>` 取 `TC.english_name` 原样；同一 TC 被多条规程排到各算各名。 |
| 编号自管 | `numbering.json` 只声明项目自定义的额外编号前缀系列（schema 详细设计定）；默认编号系列与前缀规则内置在脚本/技能自带配置里；产出目录可选放一份该配置文件，不强制复制进产出目录。 |
| 机械检查脚本 | 机械能判定的检查尽可能全部收进脚本（不限于几类），一条命令一次运行查完，输出统一报告（哪个 JSON、条目编号/字段位置、什么问题、期望怎么改）与退出码；`--rules` 打出全部机械规则与词表（与检查取同一常量）。 |
| 机械检查脚本 | 脚本文件组织：`scripts/check_docs.py` 是唯一入口，只做参数解析、子命令分派、用法/`--rules` 输出与退出码映射；实现放同目录模块包 `scripts/tcd/`（`loader`/`vocab`/`report`/`checks/`/`numbering`/`prepare`/`review`/`diff`/`rereview`，模块名详细设计可调）；依赖单向（入口 → 功能模块 → `loader`/`vocab`/`report`，功能模块互不导入）；规则常量唯一取数 `vocab.py`，机械检查与 `--rules` 不写两份。 |
| 机械检查脚本 | 子命令契约：`check_docs.py <产出目录>`（默认检查，一次查完全部机械项；可选 `--legacy-keyword 词1 词2 …` 与 `--json-report <文件>`）；`--rules`（打出全部机械规则与词表，退 0）；`issue <产出目录> <前缀> [--count <n>]`；`overview <产出目录>`；`names <产出目录> [--out <文件>]`；`prep-review <产出目录> --out <临时材料目录>`（可接收依据路径、源码路径、用户输入摘要、机械报告路径等参数）；`reconcile`（退 0 全过/1 缺报告或差集非空/2 错；支持空应审集合与组 6 对键）；`diff <产出目录> --base <提交> [--head <提交或工作区>] --out <文件>`；`aggregate-reports --out <临时材料目录>`（解析 8 份报告生成表 A，解析失败或缺标准标签的条目附注单列并标「未结构化解析」）；`prep-rereview <产出目录> --base <FIX_BASE> --out <临时材料目录>`（命中降级全量时不生成复审 brief、输出 `reroute_to_full: true` 与命中原因、退约定码 3）；其余参数名详细设计定；退出码全局约定 0 成功、1 机械错或对账未过、2 用法/输入/环境错、3 仅 `prep-rereview` 降级全量转派，各子命令在用法提示与 `--rules` 写明自身退出码含义。 |
| 机械检查脚本 | 所有子命令只读六个 JSON、不改产出目录；审核辅助材料一律写调用方传入的临时材料目录（`--out` 传入），不往产出目录写文件；候选扫描逻辑按组定向生成 `prep-review` 附件，脚本对附件一律不报错、不进退出码；`--json-report <文件>` 输出机器可读 JSON 报告，每条含文件、条目 id、字段路径、规则编号、等级 `err`/`warn`、消息六项（字段名详细设计定），stdout 仍输出给人读的报告。 |
| 机械检查范围 | 基础项：字段非空与必填、枚举、禁用词与泄露词、英文名形制与唯一性、重复定义、编号引用悬空、非 BMP/FE0F 字符；编号检查自管；覆盖率两层硬查。 |
| 机械检查范围 | 结构与引用一致性：状态转移 `events`/`valid`/格子完备/各档 `E` 与 `N-switch` 序列规则；等价类 1:1 双射；分类树最小化/最大化、场景双射、组合结构与单条形状；判定表桩键完备与 `actions` 值域、不可行通配规则；边界值 `param` 分组去重与 `target_value` 全集；`coverage_map` 与 `coverage_items` 一一对应、每条 `TC` 至少出现在一行 `coverage_map.tc_refs`；`pre_tc_refs`/`pre_tp_refs` 显式前置顺序与无环、`ordered_tc_refs` 非空无重复且无孤儿 TC；`model_trace[].tm_refs` 不悬空、每个 `TM` 至少被一条 `model_trace` 引用、数组内不重复；`coverage_map[].tc_refs` 无悬空 TC；模型内部元素 `id` 唯一性（`transitions`/`rules`/`boundaries`/`scenarios`/`steps`/`actors`/`parameters` 在所属模型内唯一非空；`classes` 在等价类/边界值内唯一、分类树全树节点 id 唯一）；`trace_refs` 每项 `element_ids` 在自身 `tm_ref` 指向的模型内存在；`scenarios[].step_ids`/`steps[].actor`/`boundaries[].class_id`/`constraints[].forbid`/`base_values` 的参数名与取值存在。 |
| 机械检查范围 | 文本与词表类：模糊词只作用 `expected` 并先剥离成对同行字面量片段（反引号、双引号、弯引号、直角引号内片段豁免）；固定转述词表查 `input` 开头；`input` 占位词（去首尾空白与末尾一个句号后全等 `待定`/`略`/`TBD`/`TODO`，大小写不敏感）；`infeasible_reason` 借口词整串匹配（去首尾空白与末尾句号/感叹号后）；`infeasible_reason` 空/非空统一判定；`strategy.note` 纯技术名拼接空壳；`DEC.alternatives`/`decision` 空壳与相同；`DEC.step` 格式；禁用词右列全表（仅具体环境名对 `Decision Basis.json` 豁免，`Decision Basis.json` 不豁免右列一般禁用错词）；`variant`/`strength` 枚举全等与 `element_ids` 内重复豁免 `N-switch`。 |
| 机械检查范围 | 引用豁免与订正链：其余五份 JSON 的文本编号与结构化引用全量查悬空（区间展开与编号边界规则防 `TC-5` 误中 `TC-50`）；`Decision Basis.json` 整份豁免「文本提到的编号必须在当前六个 JSON 有定义」检查（保留 `DEC-n` 格式、连号、只增不改检查）；「顺序为：…」固定句式按订正链末端有效条目核对 `TP.ordered_tc_refs`。 |
| 机械检查范围 | `--legacy-keyword 词1 词2 …` 为默认检查可选参数：一个选项后跟一个或多个关键词（空白分隔，词含空格用引号），至少一个词，到下一个 `-` 开头选项或命令行末尾为止；`-` 开头词、空串或纯空白词报用法错退 2；重复去重；传了才扫、不传不扫；只扫除 `Decision Basis.json` 外五份 JSON 的全部字符串值、不扫键名；区分大小写字面子串；命中按 `err` 计入退出码 1；关键词由主控制从本次改动挑词传入；`--rules` 写明参数与豁免。 |
| 机械检查范围 | 子代理不做任何机械检查（不重算覆盖率、不核对编号/格式/枚举/悬空引用、不报 `--rules` 列出的机械项）；主控制不自算覆盖率（`T`/`N`/`C` 与达标判断全部由脚本给出）；主控制先跑机械检查到退出码 0 才派语义子代理；`warn` 提示不计退出码 1。 |
| 审核模式 | 语义审核只有两种形态：全量审核与基于审核的修改的复审。除复审外的所有语义审核情况一律走全量审核：从零设计六个 JSON；需求补充；往已有六个 JSON 增删改条目；按跑测失败证据改方案；用户提出局部修改；手上已有一组用例整理补齐成六个 JSON；复审范围命中降级全量条件时。复审只在「上一次审核报了不符合项、且主控制已完成修复」后发生；上一次审核没有不符合项则直接过、不派复审。 |
| 全量审核 N+1 | 全量审核采用 N+1：主控制直接派 8 个判据组通用子代理（组 1～8）并行执行，收齐后对账，再直接派 1 个整体审查通用子代理；整体审查与 8 组平级、互不隶属，不派发、不汇总、不替主控制筛选各组报告；各组与整体审查都由主控制直派。 |
| 全量审核 N+1 | 通用子代理用 `Agent` 工具 `subagent_type: "general-purpose"`、`model: "sonnet"`；子代理之间不继承彼此或主控制的会话历史，每个任务新派子代理；材料走文件：主控制给 brief 路径，子代理把完整报告写到指定报告文件，只回主控制简短结论（通过/有不符合项、不符合项条数、报告文件路径）；子代理只读六个 JSON、依据文件与派单给的路径，不改六个 JSON 与 git 状态、不执行被测程序、不派子代理，唯一允许写的文件是自己的报告路径。 |
| 全量审核 N+1 | 防漏审机制：判据组子代理只领本组判据原文（brief 从判据文件按组节抽出）与脚本预先筛好的本组适用条目编号清单，限判据也限条目（跨条目上下文按 brief 附件阅读）；报告用固定不符合块（`判据`、`条目`、`覆盖项` 可空、`字段` 可空、`问题与依据`、`改法要点`，另有可空 `关联条目`）并在文件末尾写 `## 已核对条目`（每行一个完整对账键本身，组 6 用 `TC-<n>\|TCOV-<m>` 对键，其余组用完整带前缀编号，复审用 `S` 内完整编号；不加列表符号与说明）；`reconcile` 按完整字符串做集合差集对账，差集非空或报告缺失判该组「审核未完成」，补派补齐，不带没审完的组往下走；各组应审清单：组 1、2、4 为全部 `TC-n`，组 3 为全部 `TC-n` ∪ 全部 `TP-n`，组 5 为全部 `TM-n` ∪ 全部 `TCOV-n`，组 6 为 `coverage_map` 展开的全部可行 `(TC, TCOV)` 对键，组 7 为全部 `TP-n` ∪ `TC-n` ∪ `DATA-n` ∪ `ENV-n`，组 8 为全部 `DEC-n`。 |
| 全量审核 N+1 | 8 组全部通过 `reconcile` 后，主控制调用 `aggregate-reports` 生成多组共指不符合聚合表（表 A）及全量一行总览表、高相关簇表，再派整体审查子代理；整体审查只审三类（`O.1`）：① 表 A 中同一条目被多组报出且改法或要求直接互斥的冲突（不把「A 报 B 未报」当冲突、不重判单组误报）；② 相同或依据不可区分输入与前置下跨条目口径直接矛盾（正常边界分支差异豁免）；③ 根因无法归入 1～8 组具体判据的整套级失效（严禁汇总复述各组发现）；整体审查不进 `reconcile` 逐条差集考核；整体审查运行期间主控制不改六个 JSON；回来后主控制把各组报告、整体审查报告与核实记录合并统一分拣：属实回第 4/5 步改 JSON 并按规则处理 `DEC`，误报不改并写明未采纳理由，未采纳条目仍列入上轮不符合项清单交下一轮复审独立复核理由。 |
| 语义判据 | `references/review-criteria.md` 是纯语义判据文件，按固定标题分节：8 个判据组各一节 + 整体审查判据一节 + 复审判据与报告格式一节；判据编号统一用字符串：组 1 为 `1.1`、`1.2-a`～`1.2-d`；组 2 为 `2.1`、`2.2` 加内嵌共用豁免段；组 3 为 `3.1`～`3.3`；组 4 为 `4.1`～`4.3`；组 5 为 `5.1`、`5.2`、`5.4`、`5.5`；组 6 为 `6.1`、`6.2`；组 7 为 `7.1-a`、`7.1-b`、`7.2-a`～`7.2-c`、`7.3-a`～`7.3-c`；组 8 为 `8.1`、`8.2`；整体审查为 `O.1`；复审跨条目口径冲突用 `R.1-口径`；组 8 判据写明 `step` 只由脚本查格式，语义组不审步骤号归属与单调性。 |
| 备料 | `prep-review` 在派 8 组前运行：确认机械检查退 0（或接收已确认退 0 的机械报告路径以抽 `warn` 段）；生成共享对照文件（六个 JSON 与依据路径、工具硬边界、TC↔TCOV↔模型元素展开与反向映射、TC 宿主 TP 列表、`common_preconditions` 与 `pre_tc_refs` 传递闭包摘要、跨条目全量一行总览表、高相关簇表）与 `brief-1..8.md`（含本组判据节原文、`reconcile` 应审键清单、各判据适用子清单、材料绝对路径与该组专属备料附件，附件内嵌进对应 brief，不另出附件文件）；各组附件按该组判据所需事实清单生成（组 7 含直接后继 TP、TP 对矩阵、数据复位相邻对、文本与 refs 差集；组 4 源码静态索引仅在给了源码路径时生成；组 8 含订正链末端对照表与按条件提供的基线 diff）。 |
| 复审 | 主控制逐条核实后自己回第 4/5 步修；复审前置：主控制改完跑机械检查到零错（退 0）、按普通提交规则只提交六个 JSON 路径（有未提交改动才提交、不空提交、不 `--amend`、不 `push`、不加 `--no-verify` 绕过钩子；提交失败停下报告用户）；第 6 步开始前 `git -C <产出目录> rev-parse --is-inside-work-tree` 须为 `true`，非 git 仓库停止第 6 步、不降级、不 `git init`。 |
| 复审 | 基线 `FIX_BASE` 恒为「上一次派出的语义审核看到的 `HEAD`」：首次全量派出前确认六个 JSON 已提交干净，把当时 `HEAD` 记入 `ledger.md`；修复后准备本轮复审材料期间（`diff`/`prep-rereview`/机械只增不改检查）保持该值不变，以 `--base <FIX_BASE>` 传入，覆盖一轮修复中的全部提交；本轮复审或降级全量正式派出时才滚动为当前 `HEAD`；基线提交读取失败或解析失败退 2、不当空集。 |
| 复审 | 复审由 `prep-rereview` 计算应审清单 `S`：`S = (上轮不符合项涉及条目编号 ∪ 上轮不符合文本明确点名的关联条目编号 ∪ 本轮相对上一轮 `FIX_BASE` 的结构化 diff 改动集合 changed_ids ∪ cov_changed_tcs ∪ 直接波及 TC 集 Imp ∪ 一跳紧邻与订正链关联) ∩ 当前六个 JSON 实际存在的全部条目编号集合`，全部脚本机械算；每次新派 1 个通用子代理，限范围不限判据：对 `S` 内对象应用 1～8 组全部适用判据，复核上轮不符合项是否已解决，并做改动锚点口径对照附表窄核对（旧 TC 不进 `S`、不进 `已核对条目`；跨条目口径冲突判据填 `R.1-口径`）；复审 `reconcile` 只对 `S` 对账，不复用全量 brief 应审清单。 |
| 复审 | 降级全量触发（满足任一即不派单组复审，改走全量 N+1）：`common_preconditions` 变化；任一 `TM.model_form` 变化；`S` 里的 TC 条数大于 `min(20, ceil(0.25 × N_TC))`（`N_TC` 为当前 TC 总数，常数 `20`、`0.25` 写进脚本常量并在 `--rules`/帮助公示）；`prep-rereview` 命中时不生成复审 brief、输出 `reroute_to_full: true` 与命中原因并退约定码 3，主控制据此改走全量流程并把命中原因写进 `ledger.md`。 |
| 复审循环 | 不设复审循环次数上限；不设 Minor 分级（只有符合/不符合，所有符合判据的报出项都要处理）；循环到某一轮审核回来「上轮不符合项全部已解决且无新不符合项」且机械检查零错才结束，随后进入第 7 步。 |
| 复审报告 | 复审报告依次为：① `## 上轮不符合项复核`（逐条写 `已解决` 或 `未解决` 及证据；误报未采纳条目交复审独立复核理由，理由成立写 `已解决（未采纳理由成立）`、不成立写 `未解决`，`已解决` 涵盖已改对与未采纳理由成立两种；本部分仅供主控制看进度，不作 `reconcile` 差集依据）；② `## 新引入问题与波及核对不符合项`（固定不符合块格式，无则写「无」）；③ `## 范围外观察`（有就写、无则写「无」；每条写位置与观察事实，不按不符合块格式，不计入未解决项或新引入不符合项、不影响复审是否通过、不单独触发修复轮次；`reconcile` 不对本段对账）；④ 文件最后的 `## 已核对条目`。 |
| 复审报告 | 范围外观察的处理：主控制核实并汇报；属本次修复 diff 直接引起或直接相关的可顺手修掉，改后机械零错、普通提交并再派一轮复审；属未改动条目的新问题不在复审扩范围，写进给用户的汇报（用户要处理可按全量审核另走一轮）。 |
| 审核运行材料 | 临时材料目录放系统临时目录下 `<系统临时目录>/tcd-review-<产出目录绝对路径的短哈希>/`（短哈希算法与长度详细设计定；同一产出目录每次算出同一路径；不在产出目录内）；路径由主控制算出后以 `--out <临时材料目录>` 传给各审核辅助子命令。 |
| 审核运行材料 | 最小必需文件：每次审核必有 `ledger.md`、`rules.txt`、`shared.md`（共享对照文件一份：TC↔TCOV↔模型元素展开与反向映射、TC 宿主 TP 与位次、`common_preconditions` 原文与 `pre_tc_refs` 传递闭包摘要、跨条目全量一行总览表、高相关簇表）、`warn.txt`、`brief-1.md`…`brief-8.md`（内含该组专属备料附件，不另出附件文件）、`report-1.md`…`report-8.md`、`table-a.md`、`overall-brief.md`、`report-overall.md`；复审轮追加同目录 `findings.md`、`fix-notes.md`、`diff.json`（每轮按 `--base` 重算；全量轮给组 8 的基线 diff 也用它）、`rereview-brief.md`（内含 `S` 纯列表与改动锚点口径对照附表）；按需 `basis-<序号>.txt`、`user-summary.md`；不放进目录：`mech-report.txt`/`mech-report.json`、`names` 输出、原始 diff 文本（按需才留）。 |
| 审核运行材料 | 扩展名分配：原样输出与机器格式用 `.txt`/`.json`（`rules.txt`、`warn.txt`、`basis-<序号>.txt`、`diff.json`）；其余人/模型读的文档与材料一律 `.md`。 |
| 审核运行材料 | `ledger.md` 字段：当前阶段（机械检查 / 全量判据组 / 整体审查 / 第几次复审 / 收尾）与触发场景（初次全量 / 复审 / 降级全量）、`FIX_BASE` 与滚动记录、当前提交号、已派各组与报告路径、每组是否已通过 `reconcile`、`aggregate-reports` 是否已跑、整体审查是否已派回、已进行的复审次数（进度记录，不设上限）、未解决项计数、降级全量记录及命中原因；每次派单前与收到返回后更新。 |
| 审核运行材料 | 清理与恢复：清理时机沿用现行（正常完成进入第 7 步前整目录删除；因无效返回、环境错误、非 git 前提不满足等停下汇报前也整目录删除）；恢复时先读 `ledger.md` 与盘上文件、用 `git status --porcelain -- <六个JSON路径>` 对账，能确认已完成的组不重复派，八组已齐但对账未过补跑 `reconcile` 或补派差集组，状态对不上（台账指向的提交不存在或文件丢失）时删除临时目录并停下向用户说明，不盲目重派或当作通过。 |
| 模型参数 | 派通用子代理（N 个判据组、整体审查、复审、降级全量重派）时 `Agent` 调用一律用 `sonnet` 级别（显式传 `model: "sonnet"`），不另加其他规则或例外描述。 |
| 待办清单与终检 | 八步骨架名称保持不变（第 0 步定开工输入、第 1 步定技术方案、第 2 步 TD1 建测试模型、第 3 步 TD2 定测试覆盖项、第 4 步 TD3 导出测试用例、第 5 步 TD4 编测试规程、第 6 步自检与独立复查、第 7 步终检），主控制用待办工具列八步，回走时把回去那步重新标为正在做；「手上已经有一组用例」入口单独成清单（不套八步）。 |
| 待办清单与终检 | 每步完成标准改为「该步对应的 JSON 文件已经写到产出目录」：第 0 步完成准则按所选档位 100% 口径体现在模型档位选择与 `strategy` 说明；模型定级口径记 `model_decisions`（第 1/3 步选档模型带 `risk_level` 时该键落 `models[].risk_level`）；第 1 步四个决定落 `Decision Basis.json`；其余步骤按现行落点映射到六个 JSON 字段。 |
| 待办清单与终检 | 第 6 步完成判据：① 机械检查最后一次运行退 0 且此后未改六个 JSON（此后若再改须重跑机械检查到零错并普通提交）；② 全量审核（含降级触发的全量重审）8 组全部过 `reconcile` 且整体审查已完成并统一分拣处理；③ 不符合项逐条处理（属实已改、误报写明未采纳理由）；④ 该追加的 `DEC` 已追加且连号；⑤ 触发的复审循环（含降级转全量）走到干净（无未解决或新增不符合项）。 |
| 待办清单与终检 | 第 7 步终检：核对六个 `.json` 文件都在产出目录；最后跑一次机械检查脚本（第 6 步结束到第 7 步之间未改 JSON 则直接沿用第 6 步最后一次零错结果，否则重跑到零错）；除六个 JSON 外不要求产出 Markdown。 |
| 待办清单与终检 | `DEC.step` 按生产端规则填写：第 6 步复查触发的补用例、补覆盖项、判不可行统一记 `第 6 步`，只有改第 0～5 步自身决定主题才写所改主题步号；「待办清单当前标在哪步」与「本条 `DEC.step` 记哪步」各按 `文档模板.md` 第九节归属规则走。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 存量旧方案迁移 | 不管存量、只管后面新的：不做旧六份 Markdown 方案的迁移，不写 Markdown 转 JSON 转换脚本，不在旧 Markdown 方案上原地补改。 |
| `numbering-manager` 技能 | 不改 `numbering-manager` 技能本身（编号自管收进 `test-case-design` 自己的脚本）。 |
| `criteria-checker` agent | 不删除、不修改 `plugin/agents/criteria-checker.md`（`coding-workflow` 阶段 1/2 技术检查仍在用）；`test-case-design` 的语义审核使用 `general-purpose` 通用子代理。 |
| 第三方与历史产物 | 不碰第三方插件源码、插件缓存目录、历史跑测产物 `evals/**/runs/`。 |
| 仓库外 `skill-upper` | 本次不同步仓库外 `C:\Users\Administrator\.agents\skills\skill-upper\`：其 `references/landing.md:14-24` 与 `SKILL.md:210` 写死六个 `.md` 文件名并规定任一缺失即停止落成，落成规则也需同步 `DATA.body` 契约。 |
| Markdown 视图 | 不由脚本从 JSON 生成 Markdown 视图或六份 `.md` 交付物；产出目录只产出六个 JSON。 |
| 测评 | 不进行：不设测评阶段，不做测试设计、落成与跑测。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 用户调用 `test-case-design` 设计测试用例 | 用户给需求、功能、技能、提示词或代码，要求设计测试用例。 |
| 用户手上已有一组用例要补进测评方案 | 走「手上已经有一组用例」入口单独清单（不套八步），产出写六个 JSON，审核走全量审核。 |
| 测试设计流程进入第 6 步自检与独立复查 | 六个 JSON 写到产出目录后触发机械检查；机械检查退 0 后触发全量审核；审核报出不符合项且主控制修复后触发复审循环。 |
| 上一轮审核报不符合项且主控制完成修复 | 修复后跑机械检查到零错并按普通提交规则提交，触发复审；`prep-rereview` 命中降级全量触发器时改走全量审核。 |
| 非复审的语义审核需求 | 需求补充、往已有六个 JSON 增删改条目、按跑测失败证据改方案、用户提出局部修改等非针对上轮不符合项修复的改动，触发全量审核。 |

## 核心流程

```mermaid
flowchart TD
  触发["用户调用 test-case-design 设计测试用例或整理手上已有一组用例"] --> 产出["按第 0～5 步在产出目录写出六个 JSON"]
  产出 --> 机械["第 6 步运行机械检查命令一次查完"]
  机械 -->|"有机械错（退出码 1）"| 修机械["主控制修 JSON 后再跑"]
  修机械 --> 机械
  机械 -->|"用法或环境错（退出码 2）或非 git 仓库"| 停下报告["停下向用户报告"]
  机械 -->|"退 0 且已提交干净"| 审核["送审：全量审核（8 个判据组子代理并行 + 1 个整体审查子代理）或基于上轮修复的复审（1 个复审子代理）"]
  审核 --> 对账{"覆盖应审范围？"}
  对账 -->|"否，缺报告或有未核对项"| 补派["补派差集组或重派"]
  补派 --> 对账
  对账 -->|"是"| 核实{"主控制核实分拣：本轮审核有不符合项？"}
  核实 -->|"有（属实需改，或误报写明未采纳理由）"| 修复["主控制回第 4/5 步修 JSON，追加 DEC 或订正 DEC"]
  修复 --> 机械2["重跑机械检查到退 0；有改动则普通提交"]
  机械2 --> 降级{"命中降级全量触发器？"}
  降级 -->|"是（退出码 3）"| 审核
  降级 -->|"否"| 复审["派 1 个复审子代理复审"]
  复审 --> 干净{"上轮不符合项全部已解决且无新不符合项？"}
  干净 -->|"否"| 修复
  核实 -->|"无（上次审核无不符合项）"| 终检
  干净 -->|"是"| 终检["第 7 步终检：六个 JSON 都在产出目录且最后机械检查退 0"]
  终检 --> 完成["交付六个 JSON"]
```

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 测试设计输入 | 用户给的需求、功能、技能、提示词或代码；手上已有一组用例；测试依据（用户直接给的纯文本依据由主控制原样落盘为临时材料目录下的 `basis-<序号>.txt`）；可选测试项源码路径（给了才列，未给时 brief 写「未提供源码路径，对照测试依据审，不因未查源码报不符合」）。 |
| 产出目录 | 由用户或调用技能时给出；没给先问，不猜默认路径；目录不存在就建；六个文件名固定为上方「产出本体」所列。 |
| 编号前缀 | 内建 `TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`；项目自定义前缀配置可选（只声明额外前缀系列）。 |
| 编号取值 | 某前缀下一号为 `max(A, B) + 1`（`A` 当前 JSON 最大号，`B` `Decision Basis.json` 全文最大号）；两处都没有从 1 起；`DEC-` 取当前最大号 + 1；删掉空号不回收、编号生存周期内不改。 |
| 枚举与值域 | `model_form`：`状态转移`/`判定表`/`分类树`/`等价类`/`组合`/`边界值`/`场景`；`strength` 与组合 `variant`：`完全组合`/`成对`/`单一选择`/`基本选择`；分类树 `variant`：`最小化`/`最大化`；状态转移 `variant`：`全状态`/`全转移`/`0-switch`/`<N>-switch`（`N` 为 1 以上整数）；无档位四门 `variant`：`""`；`boundary_method`：`二值边界`/`三值边界`；`side`：`lower`/`upper`；`executor`：`脚本`/`控制器`/`子代理`（裸值）；`change_scope`：`只读`/`会写`；`assertion_layer`：`落在输出上`/`要读执行过程`；`risk_level`：`高`/`中`/`低`；`source`：`用户给的`/`技能定的`/`从测试项推的`；`english_name`：`^[a-z][a-z0-9_]*$`；以上枚举（`executor`、`change_scope`、`assertion_layer`、`variant`、`strength` 等）一律全等比较。 |
| `--legacy-keyword` 参数 | 一个 `--legacy-keyword` 后跟一个或多个关键词（空白分隔，词含空格用 shell 引号），至少一个词，到下一个 `-` 开头选项或命令行末尾为止；`-` 开头词、空串或纯空白词报用法错退 2；重复词去重；传了才扫、不传不扫；只扫除 `Decision Basis.json` 外五份 JSON 的全部字符串值、不扫键名；区分大小写字面子串；命中按 `err` 计入退出码 1。 |
| `--json-report` | 可选文件路径；输出机器可读 JSON 报告，每条含文件、条目 id、字段路径、规则编号、等级 `err`/`warn`、消息六项，字段名详细设计定；stdout 仍输出给人读的报告。 |
| 退出码 | 0 成功；1 机械错或对账未过；2 用法/输入/环境错；3 仅 `prep-rereview` 降级全量转派。 |
| 审核子代理 | 类型 `general-purpose`，模型 `sonnet`；全量审核为 8 个判据组子代理（组 1～8）加 1 个整体审查子代理；复审为 1 个复审子代理；降级全量重走 8+1。 |
| 复审降级阈值 | `S` 里的 TC 条数大于 `min(20, ceil(0.25 × N_TC))` 触发降级全量，`N_TC` 为当前 TC 总数；常数 `20`、`0.25` 写进脚本常量。 |
| 临时材料目录 | `<系统临时目录>/tcd-review-<产出目录绝对路径的短哈希>/`（短哈希算法与长度详细设计定）；由 `--out` 传入各审核辅助子命令。 |
| 数值与规模边界 | 边界值等数值比较先 `Decimal(str(x))` 转十进制精确比较；`N-switch` 枚举候选超过 10 万时退 2 报告；`body` 整份内联检查的长度阈值为 30 个字符。 |
| 词表与规则常量 | 禁用词、泄露词、模糊词、转述词、占位词、借口词、空壳词等词表与阈值唯一取数 `vocab.py`，`--rules` 打出完整清单。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| `plugin/skills/test-case-design/SKILL.md` | 按六个 JSON、机械检查一次查完、编号自管、语义审核 N+1 与复审循环、临时材料目录与台账、`model: "sonnet"`、八步待办与第 6/7 步衔接、`DEC.step` 生产端规则重写流程；保留八步骨架名称与技能既有边界。 |
| `references/文档模板.md` | 改为六份 JSON 字段 schema 与各字段填写口径；保留原栏目对前置条件/输入/预期结果等写法要求；第九节写 `step` 归属（第 6 步复查触发的补用例/补覆盖项/判不可行统一记 `第 6 步`，具体选档与覆盖项取全的 `DEC` 归第 3 步）与 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 固定前缀写法；第 0 步写测试运行环境口径；字段与键名按本文口径写（`change_scope`/`rationale`、`pre_tp_refs`、`stop_and_teardown`、`executor` 裸三值、`goal`/`startup`、`risk_level` 只留三门、`data_items` 5 键含 `body`、边界值 `param`/`target_value`）；第五节落成形态说明并进 `executor` 栏。 |
| `references/文档示例.md` | 以原型基线六份 JSON 为底改写为新格式示例。 |
| `references/流程.md` | 「栏/表/对应表/覆盖率自检表」等说法改 JSON 键名与对应关系；按落点只标 `executor` 决定落成形态；排序只按依赖与状态隔离；覆盖子集段写按风险选档 + 该档 100% 覆盖；TD2 等价类合并示例写 1 类 1 TCOV 双射。 |
| `references/覆盖率与完成准则.md` | 完成准则为所选档位全部可行覆盖项 100% 由脚本检测（不设低于 100% 的档内子集档），`risk_level` 只驱动模型选档；保留 `C=N÷T` 口径；各门 `T` 算式同步补齐（等价类、边界值、组合、状态转移）。 |
| `references/review-criteria.md` | 重写为纯语义判据文件：8 个判据组节 + 整体审查判据节 + 复审判据与报告格式节；判据编号按「语义判据」行（组 5 为 `5.1`/`5.2`/`5.4`/`5.5`，组 8 为 `8.1`/`8.2`）。 |
| `references/异常处理.md` | 第 6 步报错分流同步。 |
| `references/技术选型与组合.md` 与 `references/技术/*.md` | 核对引用产出文件名/栏名处改 JSON 字段名；技术文件算例简表注明产出照 JSON schema。 |
| `scripts/check_docs.py` 与 `scripts/tcd/` | 唯一入口 `check_docs.py` 只做参数解析、子命令分派、用法/`--rules` 与退出码映射；实现放同目录模块包 `scripts/tcd/`（按职责拆模块，模块名详细设计可调）；依赖单向；规则常量唯一取数 `vocab.py`。 |
| `numbering.json` | 只声明项目自定义的额外编号前缀系列（schema 详细设计定）；默认编号系列与前缀规则内置在脚本/技能自带配置；产出目录可选放一份该配置文件，不强制复制。 |
| `plugin/skills/test-case-design/README.md` | 按仓库全局规则精简为一句话写清作用。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号同步抬最后一位（当前 `1.46.22`），两处保持一致。 |
| 测试材料 | `tests/test-case-design/` 等测试与断言随实现同步改，归后续开发阶段处理。 |
| `GLOSSARY.md` | 「测评方案」「测试设计」两条术语按六个 JSON 文件更新定义。 |
| `coding-workflow` 等相邻技能 | 不改 `coding-workflow` 中的「六份」措辞（数量不变）；不改 `requirements-doc`、`nonfunctional-requirements` 等其它技能。 |
| skill-judge | 进行：改动落在技能包（`plugin/skills/test-case-design/` 的技能包文件），触发 skill-judge 规则，按 skill-judge 阶段执行。 |
| 测评 | 不进行：不设测评阶段，不做测试设计、落成与跑测。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 按新技能设计测试用例 | 产出目录出现六个 `.json` 文件（文件名固定），不产出六份 `.md`；字段与格式符合本文口径且机械检查退 0。 |
| 机械检查一次查完 | `check_docs.py <产出目录>` 一次查完全部机械项并输出统一报告；无机械错时退 0（`warn` 提示不计退出码）。 |
| `--rules` | 输出全部机械规则与词表，退 0。 |
| 取号与概览 | `issue` 只读打印下一号；`overview` 输出各前缀与 `Decision Basis.json` 水位；不写文件、不回收空号。 |
| `names` | 输出 `{tp_ref, executor, dir_name[]}` JSON 数组：`脚本` 得空数组，其余得按 `ordered_tc_refs` 顺序的目录名数组。 |
| 审前备料与对账 | `prep-review` 生成共享对照文件与 `brief-1..8.md`（内含该组专属备料附件）；`reconcile` 全过退 0；`aggregate-reports` 生成表 A、全量总览表与高相关簇表；`diff` 写结构化 diff；`prep-rereview` 生成复审 brief 与 `S` 清单（退 0）。 |
| 全量审核完成 | 8 个判据组子代理并行返回且全部通过 `reconcile`，整体审查子代理完成；主控制统一核实分拣。 |
| 没有不符合项 | 上一次审核无不符合项则直接通过、不派复审，进入第 7 步终检。 |
| 有不符合项 | 主控制核实属实后回第 4/5 步改 JSON 并按规则追加 `DEC`（误报不改并写未采纳理由）；重跑机械检查到零错，普通提交只提六个 JSON 路径，再派复审；循环到某一轮回来上轮不符合项全部已解决且无新不符合项、机械零错，进入第 7 步终检。 |
| 误报未采纳条目复核 | 下一轮复审独立复核未采纳理由，理由成立判 `已解决（未采纳理由成立）`。 |
| 降级全量 | `prep-rereview` 输出 `reroute_to_full: true` 与命中原因并退约定码 3；主控制改走全量 N+1 审核，命中原因写进 `ledger.md`；降级全量不脱离循环。 |
| 第 7 步终检 | 六个 `.json` 都在产出目录；第 6 步结束到第 7 步之间未改 JSON 则沿用第 6 步最后一次零错结果，否则重跑到零错；不要求产出 Markdown。 |
| 临时目录清理 | 正常完成进入第 7 步前整目录删除；因错误停下汇报前也整目录删除。 |
| 技能文件与版本 | `SKILL.md`、各 `references/`、`scripts/check_docs.py` 与 `scripts/tcd/`、`numbering.json` 按本文口径更新；`README.md` 一句话；`plugin.json` 与 `marketplace.json` 版本号一致并抬起。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 机械检查有机械错（含 `--legacy-keyword` 命中、覆盖率缺口、结构/引用/枚举/词表违规） | 退 1，报告列明哪个 JSON、条目编号/字段位置、什么问题、期望怎么改；主控制修到退 0，期间不派语义子代理。 |
| 机械检查用法/输入/环境错 | 退 2（含 `--legacy-keyword` 的 `-` 开头词、空串或纯空白词；基线提交读取失败或解析失败；`N-switch` 枚举超 10 万）。 |
| `reconcile` 未审全 | 缺报告或应审清单差集非空退 1，该组判「审核未完成」，补派差集组或整组重派并重新对账，不带未审完的组往下走；用法/输入/环境错退 2。 |
| `prep-rereview` 命中降级全量 | 不生成复审 brief，输出 `reroute_to_full: true` 与命中原因并退约定码 3；改走全量 N+1。 |
| 非 git 仓库 | 停止第 6 步、不降级、不 `git init`，向用户报告。 |
| 台账与盘上状态对不上 | 台账指向的提交不存在或文件丢失时，不盲目重派或当作通过；删除临时目录并停下向用户说明当前状态。 |
| 提交失败 | 停下报告用户。 |
| 子代理无效返回或环境错误 | 停下向用户汇报前删除临时目录。 |
| 主控制核实为误报 | 不改 JSON，写明未采纳理由，仍列入上轮不符合项清单交下一轮复审独立复核理由；不成立按 `未解决` 继续处理。 |
| 复审范围外观察 | 不计入未解决项或新引入不符合项、不影响是否通过、不单独触发修复轮次；直接相关的可顺手修并再派一轮复审；属未改动条目的新问题写进给用户的汇报。 |
| `model_decisions` 条目被指出有错 | 既有条目一字不改，以新增 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 条目订正；不得要求子代理建议改既有 `DEC`。 |
| 规则词表外的命中争议 | 机械项一律由脚本按 `vocab.py` 判；语义子代理不查不报 `--rules` 已列项，词表外的语义含糊归对应语义判据组。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 产出六个 JSON | 按新技能走一次测试设计（含「手上已经有一组用例」入口），产出目录正好六个固定文件名的 `.json`、不产出六份 `.md`；字段与格式符合本文口径且机械检查退 0。 |
| 字段与格式落实 | 六个 JSON 字段白名单（白名单外报未知字段）、枚举与档位、`strategy` 3 键与 `model_variant_of`、覆盖率两层 100% 硬查、`pre_tp_refs`、`stop_and_teardown`、`executor` 裸三值、`data_items` 5 键含 `body`、判定表桩键完备、状态转移 `events`/`valid`、等价类双射、场景与分类树核对、组合不可行、边界值 `param`/`target_value`、`DEC` 订正前缀在 `文档模板.md` 与脚本检查中一致落实。 |
| 机械检查脚本 | 一条命令一次查完、统一报告与退出码；`--rules` 完整；`--legacy-keyword` 符合参数规则；`--json-report` 含六要素；各子命令与退出码按契约；`scripts/tcd/` 模块依赖单向且规则常量唯一取数 `vocab.py`；子命令只读六个 JSON、不改产出目录。 |
| 语义审核体系 | `review-criteria.md` 按 8 组判据节 + 整体审查节 + 复审判据与报告格式节分节，判据编号体系落实；`prep-review` 备料、`reconcile` 对账、`aggregate-reports` 表 A、整体审查、`prep-rereview` 的 `S` 算法与降级触发器均按本文口径实现。 |
| 流程与台账 | 技能文档写明全量 N+1、复审循环（不设次数上限、不设 Minor 分级、误报未采纳复核、范围外观察）、临时材料目录最小文件集合与 `ledger.md` 字段、清理与恢复规则、`model: "sonnet"`、八步待办清单与第 6/7 步衔接、`DEC.step` 生产端规则。 |
| 文件与版本 | `plugin/skills/test-case-design/README.md` 只有一句话；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号一致且已抬最后一位。 |
| 测试材料同步 | `tests/test-case-design/` 等测试与断言随实现同步，在后续开发阶段验证通过。 |
| skill-judge 与测评 | `skill-judge` 按「进行」走完对应阶段；`测评` 不进行，记入范围外且未执行。 |
