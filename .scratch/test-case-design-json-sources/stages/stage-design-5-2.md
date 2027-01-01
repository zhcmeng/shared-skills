# 实施子阶段 5-2 设计：默认机械检查的基础项、引用与文本词表类

本设计开头精确引用它依赖的定稿：

- `.scratch/test-case-design-json-sources/requirements.md` 的 `Status` 节、`范围内` 节首列「机械检查脚本」「机械检查范围」的对应行与各对象字段表行（「通用特征」「字段白名单」「档位与值域」「`strategy` 与 `model_variant_of`」「`risk_level`」「判定表」「状态转移」「等价类」「场景与分类树」「组合」「边界值」「规程与 `pre_tp_refs`」「规程与 `stop_and_teardown`」「`executor`」「数据需求」「`DEC`」）、`输入与取值范围` 节「枚举与值域」「`--legacy-keyword` 参数」「`--json-report`」「退出码」「数值与规模边界」「词表与规则常量」行、`正常结果` 节「机械检查一次查完」「`--rules`」行、`异常结果` 节「机械检查有机械错」「机械检查用法/输入/环境错」行；
- `.scratch/test-case-design-json-sources/issues/04-mechanical-script-one-pass.md` 的 `Question` 节「已确认的子决策（用户已在 Q3 及后续拍板，不需再问）」第 1、2、4、5、7、8 条与第 3 条「收进脚本的机械检查范围（结合票 03 格式汇总，作为脚本实现清单的依据）」中基础项、文本词表类、引用豁免与订正链、`--legacy-keyword` 对应的小项；
- `.scratch/test-case-design-json-sources/issues/08-semantic-criteria-groups.md` 第 2 节 `2.1` 的 `infeasible_reason` 空值口径、`DEC.alternatives`/`DEC.step` 段、`executor`/`assertion_layer` 单向配对段，`2.2` 第 4、5、6、7 条，`2.3` 第 1、2、4、6、7、8 条，第 2.4 节「明确不迁给脚本硬报错的项目」；
- `.scratch/test-case-design-json-sources/issues/03-json-format-details.md` 的 `Answer` 节已确认第 9、10、11、12、13、14、15、16、17、18、19、20、21 条中与字段白名单、枚举、判定表、等价类、组合、边界值、场景、`DATA`、`DEC` 字段形制有关的部分；
- `.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束` 节、`模块清单与职责` 节（脚本入口、loader、vocab、report、checks 各行）、`依赖方向` 节、`架构原则与跨阶段约束` 节；
- `.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）；
- `.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节（整份不适用）；
- `.scratch/test-case-design-json-sources/stages/stage-design-5-1.md` 的 `模块职责与依赖` 节、`公开接口清单（判据 3）` 节（`tcd.loader`、`tcd.vocab`、`tcd.report`、`tcd.numbering`、`scripts/check_docs.py` 各表）、`数据结构（判据 8）` 节；
- `.scratch/test-case-design-json-sources/plan.md` 的「实施子阶段 5-2」小节与「实施子阶段 5-3」小节；
- `plugin/skills/test-case-design/references/文档模板.md` 的 `二、唯一标识符与英文名` 节、`三、测试模型规格说明（Test Model Specification.json）` 至 `九、决策依据（Decision Basis.json）` 各节顶层结构、各字段表与 `填写口径` 中标注「非空」「`strip()` 非空」「唯一非空」的条款；
- 现行待改文件：`plugin/skills/test-case-design/scripts/check_docs.py`（追加默认检查与 `--rules` 分派）、`plugin/skills/test-case-design/scripts/tcd/loader.py`（追加遍历、定义编号、订正链、基线读取）、`plugin/skills/test-case-design/scripts/tcd/vocab.py`（追加规则、词表、枚举、阈值）、`plugin/skills/test-case-design/scripts/tcd/report.py`（追加报告结构）、`tests/test-case-design/test_check_docs.py`（部分断言随默认检查与 `--rules` 交付而更新）。

## Intent and the why

本实施子阶段交付默认机械检查中不依赖各模型形态内部结构与覆盖率的部分：统一报告与退出码、默认检查入口与 `--rules`/`--legacy-keyword`/`--json-report`/`--base` 参数、全部字段白名单与必填/类型/非空检查、固定枚举、英文名形制与唯一性、条目编号形制/重复/连号、其余五份 JSON 的文本编号悬空引用（`Decision Basis.json` 豁免 B5）、`DEC` 字段与订正链、B20 固定句式、`model_decisions` 只增不改、文本与词表类检查。

为什么先做这一块：

1. 阶段 5-1 只交付了基础模块与 `issue`/`overview`/`names`；`check_docs.py <产出目录>` 与 `--rules` 仍是未交付路由。主控制从第 6 步起要先用默认检查把全部字段、枚举、引用与词表问题挡在语义审核之前，且它的统一报告、退出码与 `--json-report` 是 5-3 追加覆盖率与结构检查、5-4/5-5 读取 `warn` 与结果的基础。
2. 字段白名单、必填与类型、固定枚举、条目编号形制属于需求「机械检查范围」中「基础项」整行，与「结构与引用一致性」「覆盖率」分行定义；先落这些规则，5-3 只补依赖模型取值、双射与覆盖率的检查，不回头改本子阶段的判定与词表。
3. `--legacy-keyword` 旧口径扫描、`--rules` 规则同源输出、`--json-report` 六要素报告与 `--base` 只增不改检查都是 `requirements.md` 的「机械检查脚本」契约；本子阶段一次落齐默认检查的对外形态，后续子阶段只在同一注册表与同一 `Report` 上追加规则。

## Goals, Non-Goals, Anti-Goals

### 设计范围（判据 1）

- 模块：`architecture-design.md` 的 `模块清单与职责` 节中的脚本入口、`report`、`vocab`、`loader`、`checks` 五行；本次改动范围是默认检查的入口分派、报告结构与输出、规则/词表/枚举/阈值常量、供检查复用的读入辅助、`checks` 包内的基础项、引用、决策、文本、旧口径扫描与规则输出子模块。高层设计不适用：`high-level-design.md` 的 `适用性` 节写明本层不适用（`Status: frozen`），本份不按场景步骤写，不新建、不修改高层子文档。
- 处理范围：`requirements.md` 的 `正常结果` 节「机械检查一次查完」「`--rules`」行；`requirements.md` 的 `范围内` 节首列「机械检查范围」中「基础项」「文本与词表类」「引用豁免与订正链」「`--legacy-keyword 词1 词2 …` 为默认检查可选参数」四行；`requirements.md` 的 `范围内` 节各对象字段表（作为字段白名单、类型、非空与枚举的判定依据）；`plan.md` 的「实施子阶段 5-2」小节。
- 输入：`requirements.md` 的字段表、枚举与值域、`--legacy-keyword`、`--json-report`、词表与规则常量各条；`issues/03-json-format-details.md`、`issues/04-mechanical-script-one-pass.md`、`issues/08-semantic-criteria-groups.md` 的机械检查定稿；`文档模板.md` 第三～九节字段表与填写口径中写明的非空要求；`stages/stage-design-5-1.md` 交付的 `loader`/`vocab`/`report`/入口接口；现行旧 `check_docs.py`（`037ca89` 版本）的 B20 固定句式、禁用词右列表、字符扫描仅作行为参考与迁移对象，不作为规则来源。
- 输出：`scripts/tcd/checks/` 包（`__init__.py`、`_shared.py`、`schema.py`、`refs.py`、`decisions.py`、`text.py`、`legacy.py`、`_rules.py`），`loader.py`、`vocab.py`、`report.py` 的追加接口，`check_docs.py` 的默认检查与 `--rules` 分派，对应测试。`check_docs.py <产出目录>`、`--rules`、`--legacy-keyword`、`--json-report`、`--base` 可运行并符合契约。

### Goals

1. `report` 提供需求六要素的 `Issue` 与可排序、可计数、可格式化的 `Report`；文本报告与 `--json-report` 的 JSON 报告出自同一 `Report`，退出码由 `Report.exit_code()` 统一映射：有 `err` 退 1，只有 `warn` 或没有问题退 0。
2. `vocab` 追加全部本子阶段规则编号、规则注册表、固定枚举、词表、阈值与 B20 句式正则；检查与 `--rules` 同取这一份，不写两份。
3. `schema` 子模块检查六份 JSON 的顶层键白名单、全部对象字段白名单、必填、类型、文本非空、固定枚举、`risk_level` 条件键、`strategy.techniques` 与档位值域、条目 `id` 形制、重复定义、英文名形制与同类唯一、`DEC` 跨两数组连号。
4. `refs` 子模块查其余五份 JSON 全部字符串值中的七前缀编号悬空（含区间展开与编号边界），`Decision Basis.json` 整份豁免；结构化引用字段也是字符串，经同一扫描覆盖。
5. `decisions` 子模块查 `DEC.alternatives` 空壳与同 `decision`、`DEC.step` 格式、`source` 枚举与两数组归属、B20「区间+共 N 条」与「顺序为：…」、`model_decisions` 只增不改（按 `--base` 提交做结构化深比较）。
6. `text` 子模块查 `infeasible_reason` 统一判定（空值、空壳词、借口词）、`input` 占位词、`expected` 模糊词（先剥离成对同行字面量）、`input` 开头固定转述词、`strategy.note` 纯技术名拼接空壳、`DATA.description` 空壳、`DATA.body` 整份内联、禁用词/泄露词/具体环境名、非 BMP 与 U+FE0F 字符。
7. `legacy` 子模块按 `--legacy-keyword` 传入的关键词扫除 `Decision Basis.json` 外五份 JSON 的全部字符串值（不扫键名、区分大小写、字面子串），命中按 `err` 报告。
8. `check_docs.py` 解析默认检查参数 `<产出目录> [--legacy-keyword 词…] [--json-report <文件>] [--base <提交>]` 与 `--rules`；参数错误退 2；输入/环境错误退 2；检查本身输出人读报告并可选写 JSON 报告；`--rules` 输出完整规则、词表与阈值并退 0。

### Non-Goals

- 不做各 `model_form` 的内部结构约束与取值核对：`trace_refs[].element_ids` 与模型元素的存在性、模型内部元素 `id` 唯一性、`states`/`events`/`values` 数组内不重复、`rules[].conditions`/`actions` 键集完备与值域、`merged_note` 条件非空、规则条件元组查重、不可行通配规则覆盖可行规则、判定表桩冲突、`target_value` 的存在条件与值域、`boundaries` 端点等式、`classes` 数值比较、`constraints.forbid` 与 `base_values` 内容、`orders`/`params` 语义、互斥挂载覆盖项、`pre_tc_refs`/`pre_tp_refs`/`ordered_tc_refs` 存在性/无环/孤儿、`executor` 与 `assertion_layer` 配对、`TCOV.variant` 与模型档位一致、覆盖率两层与 `T`/`N`/`C`、`DATA`/`ENV` 零引用 `warn` 等一律归 5-3；本子阶段只检查这些字段的白名单、类型与非空（模板明确标注的），不检查其取值与其它字段的关系。
- 不做 `prep-review`、`reconcile`、`diff`、`aggregate-reports`、`prep-rereview`（归 5-4、5-5）。
- 不删除 `scripts/review_prep.py`，不改 `tests/test-case-design/test_example.py`（归 5-5）。
- 不改 `SKILL.md`、`references/` 下任何文档、`README.md`、版本号文件（归阶段 6）；不改 `requirements.md`、`issues/` 与其它上游文档。
- 不生成 Markdown 视图；不往产出目录写任何文件（`--json-report` 只写调用方指定的文件）；不改 `numbering.py` 与 `numbering.json`。

### Anti-Goals

- 在 `check_docs.py` 入口写任何检查、词表或报告格式化逻辑；入口只做参数解析、分派、用法与退出码返回。
- 让 `vocab.py` 之外出现第二份规则编号、词表、枚举或阈值；让 `--rules` 自己维护一份规则清单而不读 `vocab.RULES` 与 `schema` 的规格表；让 5-3 再定义一遍本子阶段已定义的字段白名单或枚举。
- 本子阶段检查模型内部元素唯一性、双射、覆盖率或数组内成员关系，提前占用 5-3 的规则编号或把 5-3 的规则报成 `err`。
- 词表用两字多义词干做子串匹配造成误报（如裸 `合理`、`适当`）；`--legacy-keyword` 未传也扫描、扫键名、扫 `Decision Basis.json` 或按大小写不敏感匹配；模糊词不剥离字面量就匹配。
- 把 `Decision Basis.json` 的 B5 悬空引用、`model_decisions` 只增不改或订正链检查写成第二套编号解析；把 `--base` 基线读取失败当成空基线静默放行。
- 输出未经安全替换的非 BMP 字符或 U+FE0F；用模式名或设计手法名代替说明（判据 14）；越层写检查规则之外的字段口径、审核流程或技能流程（判据 15）。

## Constraints

### 上层约束的承接（判据 2）

| 上层约束（来源） | 本设计做法 |
|:---|:---|
| 外部强加：技能以插件形态分发，`plugin/` 整目录拷贝给使用者，测试材料、临时文件不得放入 `plugin/skills/test-case-design/`（`architecture-design.md` 的 `外部强加的约束` 节） | 本子阶段测试放 `tests/test-case-design/`；`plugin/skills/test-case-design/` 下只新增 `scripts/tcd/checks/` 源码模块，不放测试、样例、临时产物 |
| 外部强加：脚本在用户本机用 Python 3 运行，依赖本地 `git` 命令读取提交历史（`architecture-design.md` 的 `外部强加的约束` 节） | 代码只用 Python 3 标准库（含用 `subprocess` 调本地 `git` 读 `--base` 基线）；非 git 仓库、读不到提交或文件、`git` 启动失败都退 2，不静默降级 |
| 技术选型：脚本用 Python 3 标准库实现（`architecture-design.md` 的 `技术选型与部署形态` 节） | 不引入第三方依赖；JSON、正则、子进程、临时文件、原子替换均用标准库 |
| 技术选型：JSON 结构比较用 `json.loads` 按 `id` 深比较，不用行文本 diff（`architecture-design.md` 的 `技术选型与部署形态` 节） | B27 读基线 `Decision Basis.json` 与当前文件各自 `json.loads` 后按 `id` 建字典做 `_shared.json_same` 深比较；不读 `git diff` 文本 |
| 外部强加：六个 JSON 文件名固定（`architecture-design.md` 的 `外部强加的约束` 节） | `checks` 各子模块与报告引用 `loader.FILE_*`、`loader.SIX_FILES`，不另写文件名字符串 |
| 外部强加：脚本输出不得出现码点大于 U+FFFF 的字符与 U+FE0F | 文本报告经 `report.emit`，JSON 报告经 `report.write_json`，两者都过 `safe_text`；B19 消息只写 `<U+XXXX>` 码点记号，不回显原字符 |
| 架构：脚本入口只做参数解析、子命令分派、用法/`--rules` 输出与退出码映射，不放检查或材料逻辑 | `check_docs.py` 只解析默认检查参数与 `--rules`，调用 `checks.cmd_check` / `checks.cmd_rules` 并返回退出码；检查、报告与规则文本都在 `tcd` 模块 |
| 架构：依赖单向，入口 → 功能模块 → `loader`/`vocab`/`report`，功能模块互不导入 | `check_docs.py` 追加导入 `checks`；`checks` 导入 `loader`、`vocab`、`report`；`loader`、`vocab`、`report` 仍各自不导入其它模块；`checks` 内子模块之间只允许导入同包的 `_shared`（私有工具）与 `_rules` 单向读取 `schema` 的公开规格表；不导入 `numbering`、`prepare`、`review`、`diff`、`rereview` |
| 架构：`vocab` 是规则编号、词表、枚举与阈值唯一取数处 | 所有规则编号与注册表、固定枚举元组与正则、词表、阈值 `BODY_INLINE_MIN_LEN = 30`、B20 句式正则、订正/撤销前缀正则都只在 `vocab.py` 定义；`check_docs.py`、`checks`、`report` 不另写字面量；区间上限沿用 `loader.RANGE_SPAN_MAX`，`_rules` 从 `loader` 取来打印，不复制 |
| 架构：`loader` 不出现编号前缀字面量 | 本子阶段 `loader` 只追加 `iter_string_fields`，不含前缀参数或字面量；订正链与基线读取分别留在 `checks._shared` 与 `checks.decisions`（都在 `checks` 功能模块内，可直接引用 `vocab` 前缀与正则）；`loader.py` 不导入 `vocab` |
| 架构：所有子命令只读六个 JSON、不改产出目录；报告与材料写调用方指定的文件 | `loader.load` 只读；`checks.cmd_check` 只读六个 JSON 与 `--base` 指向的 git 对象；`--json-report` 写调用方指定路径，不写产出目录 |
| 架构：退出码全局 0 成功、1 机械错或对账未过、2 用法/输入/环境错、3 仅 `prep-rereview` 降级全量转派 | `checks.cmd_check` 有 `err` 返回 `report.EXIT_ISSUES`（1），否则返回 `report.EXIT_OK`（0）；读取失败、基线失败、写 JSON 报告失败返回 `report.EXIT_USAGE`（2）；`cmd_rules` 返回 0；入口参数错误返回 2；本子阶段不使用 3 |
| 需求：`--legacy-keyword` 参数规则（`requirements.md` `--legacy-keyword 参数` 行、issue 04 已确认第 7 条） | 入口按「一个选项后跟一个或多个词、到下一个 `-` 开头选项或行尾为止」解析，空串/纯空白词或没有词退 2，`-` 开头项交由选项解析（未知则退 2），`dict.fromkeys` 去重保序；`legacy.py` 只扫除 `Decision Basis.json` 外五份 JSON 字符串值、区分大小写字面子串，命中 `err` |
| 需求：`--json-report` 六要素（`requirements.md` `--json-report` 行） | `Issue` 六字段 `file`、`entry_id`、`field`、`rule`、`level`、`message`；JSON 报告顶层对象 `{"issues": [...]}`，stdout 仍由 `Report.format_text()` 输出人读报告 |
| 需求：`--base` 只增不改（issue 08 第 2.2 节第 6 条、`plan.md` 5-2 关键实现点） | 默认检查加可选 `--base <提交>`；给出时读基线 `Decision Basis.json` 做按 `id` 的结构化深比较；基线读取或解析失败抛 `InputError` 退 2，空树或基线无该文件按空旧集通过 |
| 需求：模糊词只作用 `expected` 并先剥离成对同行字面量（issue 08 第 2.2 节第 7 条） | `text.py` 先把四类同行成对字面量替换为空格再查 `FUZZY_WORDS`；裸 `合理`、`适当` 不收入词表 |
| 需求：`Decision Basis.json` 整份豁免 B5（issue 08 第 2.2 节第 4 条） | `refs.py` 只扫 `SIX_FILES` 中除 `FILE_DECISION` 外的五份；`Decision Basis.json` 的 `DEC-n` 形制、连号、只增不改由 `schema`/`decisions` 单独查 |
| 需求：`executor`、`change_scope`、`assertion_layer` 等枚举一律全等比较（`requirements.md` 枚举与值域行） | `schema.py` 用 `==` 与元组成员判断，不做括号剥离、`startswith` 或去空白后再比（模板要求 `strip()` 非空的字段只在非空检查里做 `strip()`，取值比较仍用原值全等） |
| 需求：本子阶段不触碰 5-3 结构与覆盖率规则（`plan.md` 5-2 关键实现点） | 规则清单与 `--rules` 只含本设计的 B1–B29；5-3 的字段内容核对、唯一性、双射、覆盖率不在本子阶段实现，也不预先占用规则编号 |

### 非功能约束的详细层应对（判据 13）

`nonfunctional-requirements.md` 整份不适用（`Status` 节）。本子阶段涉及的数值边界照已有定稿抄用，不自行新定：

- `loader.RANGE_SPAN_MAX = 10000`（5-1 已定）：B5 区间展开与 B20 区间语法沿用同一上限，不另设常量。
- `BODY_INLINE_MIN_LEN = 30`（`requirements.md` `数值与规模边界` 行与「数据需求」行）：`DATA.body` 整份内联检查的字符数阈值，放 `vocab.py` 并由 `--rules` 打出。
- 单次运行一次查完全部规则；无性能、并发或超时指标（`nonfunctional-requirements.md` 判为不适用）。

## Approaches

考虑过两种组织方式：

- 方案 A（采用）：按检查域拆 `checks/` 子模块（`schema`、`refs`、`decisions`、`text`、`legacy`），`checks/__init__.py` 只做编排与两个命令函数，规则编号、枚举、词表、阈值放 `vocab.py`，报告结构放 `report.py`，跨域复用的 JSON 遍历、定义编号、订正链与基线读取放 `loader.py`。好处是每类检查只改一个文件（架构「变化场景」按职责划分），`--rules` 与检查共享同一注册表，5-3 只追加模型/覆盖率子模块。代价是 `checks` 内部多一层子模块结构，但它属于同一个功能模块 `checks`，不违反功能模块互不导入。
- 方案 B（不采用）：全部检查写进单个 `checks.py`。规则多且分属不同判定方式，单文件每次改动都要触碰无关规则；`--rules` 与检查同源难以由测试按模块核对。
- 规则编号方案：沿用上游已使用的 `B5`（文本编号悬空）与 `B20`（DEC 固定句式）编号，并保留旧 `B6`（重复定义）、`B7`（英文名）、`B15`（DEC step/source）、`B19`（字符）的语义；其余本子阶段规则按顺序占 B1–B4、B8–B14、B16–B18、B21–B29，共 29 条，连续无空号；5-3 从 B30 起追加。相较另造 `F/E/R/T` 前缀编号，保留上游文档里的 `B5`/`B20` 名称便于与 issue 08 对照。
- 5-2 与 5-3 的边界：方案 A（采用）把全部字段白名单、必填、类型、文本非空、固定枚举、条目 id 形制、重复、连号放 5-2，5-3 只做依赖取值、模型内部元素唯一性、结构、双射、覆盖率与跨项一致性；方案 B 把模型内部对象白名单留给 5-3，会导致 `models[]` 的未知字段判定分散在两个规则、两条子阶段各定义一次同样的字段表。采用方案 A，`plan.md` 5-3 小节「关键实现点」里重复列出的 `transitions[]` 7 键、`procedures[]` 12 键、`data_items` 5 键等白名单项在 5-2 实施计划阶段同步改为引用 5-2 已交付的规则编号，5-3 不再实现白名单。

## 模块职责与依赖

```text
scripts/check_docs.py  （唯一入口：解析、分派、用法、退出码）
   ├── tcd/report.py       （退出码、safe_text、prefer_utf8、emit、write_json、Issue、Report）
   ├── tcd/numbering.py    （issue/overview/names）
   └── tcd/checks/         （默认检查与规则输出）
            ├── __init__.py  （cmd_check、cmd_rules、run_all 编排）
            ├── _shared.py   （包内私有：infeasible_problem、decision_tails、json_same、type_name、norm_text）
            ├── schema.py    （B1–B4、B6–B12、B28、B29 与公开字段规格表）
            ├── refs.py      （B5）
            ├── decisions.py （B13、B15、B20、B27）
            ├── text.py      （B14、B16–B19、B21–B25）
            ├── legacy.py    （B26）
            └── _rules.py    （rules_text，读 vocab.RULES、vocab 词表枚举、schema 规格表、loader 常量）
                    ↓
              tcd/loader.py、tcd/vocab.py、tcd/report.py
```

- 依赖方向：`check_docs.py` → `checks`、`report`、`numbering`；`checks` → `loader`、`vocab`、`report`；`numbering` → `loader`、`vocab`、`report`（5-1 不变）；`loader`、`vocab`、`report` 各自依赖为无。`checks` 包内：`schema`/`refs`/`decisions`/`text`/`legacy` 只导入 `loader`、`vocab`、`report` 与 `checks._shared`；`_shared` 只导入 `loader`、`vocab`、`report`；`_rules` 只导入 `loader`、`vocab`、`schema`（读取公开规格表）；`__init__` 导入各子模块与 `report`、`loader`。子模块之间不存在其它导入，无环。
- 文件与条目来源常量继续只在 `loader.py`：`FILE_*`、`SIX_FILES`、`_ENTRY_SOURCES`；`checks` 用 `loader.FILE_*` 取文件，用 `loader.SIX_FILES` 定扫描顺序。
- 规则编号、枚举、词表、阈值、B20 正则、订正/撤销正则只在 `vocab.py`；字段白名单与每对象的必填/类型/非空/枚举/形制规格表只在 `checks/schema.py`（`schema.py` 从 `vocab` 取枚举与正则，不复制取值）；`--rules` 经 `_rules.py` 读这两处与 `loader` 常量，不另写清单。
- `loader` 继续不出现编号前缀字面量；本子阶段只向 `loader` 追加不含前缀的 `iter_string_fields`。订正链末端计算放 `checks._shared.decision_tails(docs)`（在 `checks` 功能模块内，直接取 `vocab` 的 `PREFIX_DEC`、`DEC_CORRECTION_RE`、`DEC_REVOKE_RE`）；基线读取放 `checks.decisions._read_baseline_json`（私有）；两者当前都只有一个调用方，不登记为跨模块公开抽象；5-4/5-5 出现第二个调用方时再按当时的判据移入 `loader` 并在各自设计中登记。

### 5-2 与 5-3 的规则归属表

| 规则类别 | 归属 |
|:---|:---|
| 六份顶层键白名单、顶层对象类型；全部对象字段白名单；必填字段；字段类型；文本字段 `strip()` 非空；固定闭集枚举（`model_form`、`technique`、`executor`、`change_scope`、`assertion_layer`、`source`、`boundary_method`、`side`、等价类 `stage`/`kind`、场景 `kind`、`strength`）；`risk_level` 条件键与值域；`strategy.techniques` 与 `strategy.variant` 档位；条目 `id` 形制、重复定义、英文名形制与同类唯一、DEC 连号；其余五份文本编号悬空；DEC `alternatives`/`step`/`source`、B20、只增不改；文本词表、字符、旧口径关键词 | 5-2（本设计 B1–B29） |
| `trace_refs[].element_ids` 与模型元素存在性、模型内部元素 `id` 唯一性、`states`/`events`/`values` 非空与不重复、判定表键集完备与值域、`merged_note` 条件非空、规则元组查重、不可行通配覆盖、`target_value` 条件与点值、边界值端点等式与数值比较、`constraints.forbid`/`base_values`、`TCOV.variant` 与模型档位一致、组合形状与 `E`、分类树/等价类/场景/状态转移各档双射与 `E`、覆盖率两层与 `T`/`N`/`C`、`ordered_tc_refs`/`pre_tc_refs`/`pre_tp_refs` 与孤儿 TC、`executor` 与 `assertion_layer` 配对、互斥挂载、`DATA`/`ENV` 未引用 `warn` | 5-3 |
| `TCOV.target_value` 键是否存在（边界值 TCOV 必填、非边界值 TCOV 写了报未知字段） | 5-3（5-2 只把 `target_value` 列入 `coverage_items[]` 的已知可选键并查 number 类型，不按模型形态判存在） |

## 公开接口清单（判据 3）

#### `tcd.loader` 追加

| 接口 | 参数 | 返回 |
|:---|:---|:---|
| `iter_string_fields(docs: Docs, files: Optional[Sequence[str]] = None, include_keys: bool = False) -> Iterator[tuple[str, str, str, str]]` | `docs`：已加载文档；`files`：要扫的文件名序列，`None` 表示 `SIX_FILES`；`include_keys`：是否同时产出字典键名（仅 B19 用） | 逐个产出 `(file, path, text, entry_id)`：`file` 为文件名；`path` 为字段路径；`text` 为字符串值（或键名）；`entry_id` 为所在条目的 `id`，不在条目内为 `""` |

#### `tcd.vocab` 追加

常量（模块级，无函数）：

- 前缀沿用：`PREFIX_TM`、`PREFIX_TCOV`、`PREFIX_TC`、`PREFIX_TP`、`PREFIX_DATA`、`PREFIX_ENV`、`PREFIX_DEC`、`BUILTIN_PREFIXES`、`EXECUTORS`。
- 规则编号：`RULE_TOP_LEVEL = "B1"`、`RULE_UNKNOWN_FIELD = "B2"`、`RULE_MISSING_FIELD = "B3"`、`RULE_TYPE = "B4"`、`RULE_DANGLING_REF = "B5"`、`RULE_DUPLICATE_ID = "B6"`、`RULE_ENGLISH_NAME = "B7"`、`RULE_EMPTY_TEXT = "B8"`、`RULE_ENUM = "B9"`、`RULE_RISK_LEVEL = "B10"`、`RULE_STRATEGY_TECH = "B11"`、`RULE_VARIANT = "B12"`、`RULE_ALT_SHELL = "B13"`、`RULE_INFEASIBLE = "B14"`、`RULE_DEC_STEP_SOURCE = "B15"`、`RULE_INPUT_PLACEHOLDER = "B16"`、`RULE_FUZZY_WORD = "B17"`、`RULE_TRANSCRIBE = "B18"`、`RULE_CHARS = "B19"`、`RULE_DEC_PATTERN = "B20"`、`RULE_EXCUSE_WORD = "B21"`、`RULE_STRATEGY_NOTE = "B22"`、`RULE_DATA_DESC = "B23"`、`RULE_DATA_BODY = "B24"`、`RULE_WORDS = "B25"`、`RULE_LEGACY_KEYWORD = "B26"`、`RULE_APPEND_ONLY = "B27"`、`RULE_ID_FORMAT = "B28"`、`RULE_DEC_SEQ = "B29"`；`LEVEL_ERR = "err"`、`LEVEL_WARN = "warn"`。
- 规则注册表 `RULES`：29 个记录的元组，记录为 `(id, level, title, description)` 四元组（`level` 本子阶段全部 `"err"`），顺序按 B1–B29；`title` 为规则短名，`description` 为一行规则说明与期望改法。每个 `RULE_*` 的值恰好出现一次。
- 枚举与形制：`MODEL_FORMS = ("状态转移","判定表","分类树","等价类","组合","边界值","场景")`；`TECHNIQUES = ("状态转移测试","判定表测试","分类树方法","等价类划分","组合测试","边界值分析","场景测试")`；`TECHNIQUE_BY_FORM`（七形态到技术全称的映射，按上两元组同序）；`RISK_FORMS = ("分类树","组合","状态转移")`；`RISK_LEVELS = ("高","中","低")`；`STRENGTHS = ("完全组合","成对","单一选择","基本选择")`；`TREE_VARIANTS = ("最小化","最大化")`；`STATE_VARIANT_RE = re.compile(r"^(全状态|全转移|0-switch|[1-9]\d*-switch)$")`；`BOUNDARY_METHODS = ("二值边界","三值边界")`；`BOUNDARY_SIDES = ("lower","upper")`；`EQUIV_STAGES = ("输入处理","内部处理","输出处理")`；`EQUIV_KINDS = ("有效","无效")`；`SCENARIO_KINDS = ("主场景","备选场景")`；`CHANGE_SCOPES = ("只读","会写")`；`ASSERTION_LAYERS = ("落在输出上","要读执行过程")`；`DEC_SOURCES = ("用户给的","技能定的","从测试项推的")`；`DEC_USER_SOURCE = "用户给的"`；`DEC_MODEL_SOURCES = ("技能定的","从测试项推的")`；`ENGLISH_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")`；`DEC_STEP_RE = re.compile(r"^第 [0-6] 步$")`；`DEC_CORRECTION_RE = re.compile(r"^订正 DEC-(\d+)：")`；`DEC_REVOKE_RE = re.compile(r"^撤销 DEC-(\d+)：")`。
- 词表：`BANNED_WORDS = ("测试条件","测试的证据","被测对象","覆盖点","覆盖目标","测试脚本","测试流程","测试用例文档","正确用例","错误用例","逐条方式","最少用例方式","测试完备性准则","测试充分性准则","未定义行为","未指定功能","优先级")`（SKILL「必须照写的几个词」表右列按 `、`/`／`/`/` 拆开，去掉 `测试用例`、`测试数据` 与行文纪律 `统写成「要」` 后的 17 个词，已去重）；`ENV_WORDS = ("WSL2","Docker","本机 Windows")`；`LEAKED_WORDS = ("references/","GB/T","TD1","TD2","TD3","TD4")`；`FUZZY_WORDS = ("尽量","合理地","合理即可","当成答案")`；`LITERAL_PATTERNS = (r"`[^`\n]+`", r"“[^”\n]+”", r"「[^」\n]+」", r"\"[^\"\n]+\"")`；`TRANSCRIBE_PREFIXES = ("用户提出：","用户提出:","用户要求：","用户要求:")`；`INPUT_PLACEHOLDERS = ("待定","略","TBD","TODO")`；`INFEASIBLE_SHELL = ("无","没有","不适用","N/A","n/a")`；`INFEASIBLE_EXCUSES = ("不好测","难测","太麻烦","麻烦","工作量大","成本太高","成本过高","优先级低","风险低","低风险","不重要","暂时不测","暂不测试","后续再补","以后再说","不需要测","没必要测")`；`DEC_ALTERNATIVES_SHELL = ("无","没有","无其他","N/A","-")`；`DATA_DESCRIPTION_SHELL = ("正文见下面","正文见下")`；`NOTE_FILLERS = ("","和","与","及","加")`。
- 阈值与 B20 句式：`BODY_INLINE_MIN_LEN = 30`；`DEC_RANGE_COUNT_BEFORE = re.compile(r"共\s*(\d+)\s*条(?:测试)?用例[^。；;\n]*?TC-(\d+)\s*至\s*TC-(\d+)")`、`DEC_RANGE_COUNT_AFTER = re.compile(r"TC-(\d+)\s*至\s*TC-(\d+)\s*共\s*(\d+)\s*条")`、`DEC_RANGE_DATA_AFTER = re.compile(r"DATA-(\d+)\s*至\s*DATA-(\d+)\s*共\s*(\d+)\s*条")`、`DEC_ORDER_ANCHOR = re.compile(r"顺序为[：:]")`、`DEC_ORDER_ONE = re.compile(r"TC-(\d+)")`、`DEC_ORDER_RANGE = re.compile(r"TC-(\d+)\s*(?:至|[～~])\s*TC-(\d+)")`、`DEC_ORDER_GROUP_FULL = re.compile(r"^([^（）()]*)（([^（）()]*)）$")`、`DEC_ORDER_GROUP_HALF = re.compile(r"^([^（）()]*)\(([^（）()]*)\)$")`、`DEC_ORDER_TP = re.compile(r"TP-(\d+)")`、`DEC_ORDER_ITEM_SPLIT = re.compile(r"[、,，]")`。
- 补充说明：词表取舍的定稿理由写进 `--rules`：`FUZZY_WORDS` 只收高置信完整短语，`合理`、`适当` 这类两字词干会误中 `不合理`、`不适当`、`适当性`，不收，语义含糊归组 1；`TRANSCRIBE_PREFIXES` 只收 `用户提出`/`用户要求` 两种明确转述句式（全角、半角冒号都收），不收 `用户说：`（客服类被测的真实用户原话可能以此开头）与句中转述，交语义组 3；`BANNED_WORDS` 是 SKILL 表右列全表去重，`未定义行为`、`未指定功能`、`优先级` 本就在表内，不重复追加。

#### `tcd.report` 追加

| 接口 | 参数 | 返回 |
|:---|:---|:---|
| `Issue(file: str, entry_id: str, field: str, rule: str, level: str, message: str)` | 需求报告六要素 | 问题记录对象 |
| `Issue.to_dict() -> dict[str, str]` | 无 | 键顺序固定 `file`、`entry_id`、`field`、`rule`、`level`、`message` 的字典 |
| `Report()` | 无 | 空报告，`issues` 为空列表 |
| `Report.err(file: str, entry_id: str, field: str, rule: str, message: str) -> None` | 除 `level` 外的五要素 | 追加一条 `level == "err"` 的 `Issue` |
| `Report.warn(file: str, entry_id: str, field: str, rule: str, message: str) -> None` | 同上 | 追加一条 `level == "warn"` 的 `Issue` |
| `Report.has_errors -> bool` | 属性 | 存在 `err` 时为真 |
| `Report.exit_code() -> int` | 无 | 有 `err` 返回 `EXIT_ISSUES`，否则返回 `EXIT_OK` |
| `Report.format_text() -> str` | 无 | 人读报告文本（末尾带换行） |
| `Report.to_json() -> dict[str, Any]` | 无 | `{"issues": [issue.to_dict(), ...]}` |

#### `tcd.checks`

| 接口 | 参数 | 返回 |
|:---|:---|:---|
| `cmd_check(root: Path, legacy_keywords: Optional[Sequence[str]] = None, base: Optional[str] = None, json_report: Optional[Path] = None) -> int` | `root` 产出目录；`legacy_keywords` 去重后的关键词列表或 `None`；`base` 基线提交或 `None`；`json_report` 报告输出路径或 `None` | 退出码 0/1/2；打印人读报告，按需写 JSON 报告 |
| `cmd_rules() -> int` | 无 | 0；打印完整规则、词表与阈值 |

#### `scripts/check_docs.py`

| 接口 | 参数 | 返回 |
|:---|:---|:---|
| `USAGE` | 常量，用法说明字符串（含默认检查、`--rules`、`issue`/`overview`/`names` 与退出码 0/1/2） | — |
| `main(argv: Optional[Sequence[str]] = None) -> int` | `argv` 缺省取 `sys.argv[1:]` | 退出码 0/1/2 |

`USAGE` 精确内容：

```text
用法：
  check_docs.py <产出目录> [--legacy-keyword 词1 词2 ...] [--json-report <文件>] [--base <提交>]
  check_docs.py --rules
  check_docs.py issue <产出目录> <前缀> [--count <n>]
  check_docs.py overview <产出目录>
  check_docs.py names <产出目录> [--out <文件>]
退出码：0 成功；1 有机械错误；2 用法、输入或环境错误。
其余子命令在后续子阶段提供。
```

## 输入输出契约（判据 4）

### 默认检查命令行

- 语法：`check_docs.py <产出目录> [--legacy-keyword 词1 词2 ...] [--json-report <文件>] [--base <提交>]`。选项与位置参数可任意顺序，位置参数恰好一个；未知 `-` 开头参数报用法错（退 2）。
- `--legacy-keyword`：至多出现一次；出现后把紧随的、不以 `-` 开头的每个参数收为关键词，直到遇到以 `-` 开头的参数或参数结束；关键词至少一个，否则用法错 `--legacy-keyword 后面至少要跟一个关键词。`；每个关键词 `word.strip() == ""` 报用法错 `--legacy-keyword 的关键词不能是空串或纯空白。`；关键词按首次出现顺序用 `list(dict.fromkeys(words))` 去重。遇到的下一个 `-` 开头参数交普通选项解析：是 `--json-report`/`--base` 就继续解析，否则报 `不认识的参数：<token>`（含以 `-` 开头的关键词，同样退 2）。未出现时 `legacy_keywords = None`，不扫描。
- `--json-report`：至多出现一次，后面必须跟一个参数（不要求该参数不以 `-` 开头，按路径处理），否则用法错 `--json-report 后面要跟一个文件路径。`；重复出现报 `--json-report 只能出现一次。`；转为 `Path`，相对路径按当前工作目录解析。
- `--base`：至多出现一次，后面必须跟一个参数，否则用法错 `--base 后面要跟一个提交号。`；重复出现报 `--base 只能出现一次。`。未出现时不检查只增不改。
- 缺少位置参数或多于一个位置参数报 `默认检查需要恰好一个位置参数：<产出目录>。`；路径转为 `Path`。
- `--rules`：必须作为唯一参数出现；带其它参数报用法错 `--rules 不接受其它参数。`；不带产出目录，返回 `checks.cmd_rules()` 的退出码。

### `checks.cmd_check` 输入输出

- 正常输出：先经 `report.emit` 打印 `Report.format_text()`（人读报告）；给出 `json_report` 时再调用 `report.write_json(json_report, report.to_json())`。
- 退出码：`loader.InputError`（读盘失败、基线读取/解析失败）与写 JSON 报告失败的 `OSError` 走 2；检查运行完成且 `Report.has_errors` 为真走 1，否则走 0（有 `warn` 仍走 0）。
- 输入错误（退出码 2）时不打印报告、不写 JSON 报告：先 `loader.load(root)`，再在给出 `base` 时读取并校验基线；两者任一失败都直接打印错误并返回 2。
- 只读：不创建、不修改产出目录内任何文件；`--json-report` 仅写调用方给出的路径（`report.write_json` 原子替换）。

### 报告文本与人读格式（`Report.format_text`）

第一行固定为汇总行：

```text
机械检查：<err 条数> 个错误，<warn 条数> 个提示。
```

随后按 `issues` 的追加顺序，每条 `err` 一行：

```text
[err] <rule> <file> <entry_id 或 -> <field 或 ->：<message>
```

`entry_id` 为空字符串时显示 `-`；`field` 为空字符串时显示 `-`；其余原样。存在 `warn` 时，在 `err` 行之后加一个空行、一行 `[提示]`，随后每条 `warn` 一行：

```text
[warn] <rule> <file> <entry_id 或 -> <field 或 ->：<message>
```

没有 `warn` 时不输出空行与 `[提示]`；没有 `err` 也没有 `warn` 时只有汇总行 `机械检查：0 个错误，0 个提示。`。`format_text()` 返回行以 `\n` 连接并在末尾带一个 `\n`。

### JSON 报告（`Report.to_json`）

顶层 JSON 对象，唯一键 `issues`，值为数组，按 `Report.issues` 顺序；每个元素为六键对象，键顺序固定为 `file`、`entry_id`、`field`、`rule`、`level`、`message`，六个值全部为字符串；无条目归属的 `entry_id` 为 `""`，无字段归属的 `field` 为 `""`；`level` 只取 `"err"`、`"warn"`。经 `report.write_json` 写出（`ensure_ascii=False`、`indent=2`、末尾换行、经 `safe_text`、原子替换）。无版本字段与时间字段。

### 字段路径与条目 id 约定

- 字段路径用点号与方括号定位：顶层字段 `procedures`；数组元素 `cases[2]`、`models[0].strategy.note`、`coverage_items[1].trace_refs[0].tm_ref`、`cases[2].data_refs[1]`；`tree` 递归节点 `models[0].tree.children[1]`；键名（仅 B19）写作 `cases[2].<input>`，与同名字符串值路径 `cases[2].input` 区分。
- `entry_id`：字符串位于八个条目数组之一的对象（见 `stages/stage-design-5-1.md` 的 `条目来源扫描顺序` 小节）之下时，为该对象 `id` 的值（字符串），不因更深的元素对象另有 `id`（如转换 `T1`、规则 `R1`）而改写；位于 `model_trace[]`、`coverage_map[]`、`common_preconditions` 或顶层时为空字符串 `""`；条目本身 `id` 缺失或不是字符串时为空字符串。条目自身的 `id` 错误（B3/B4/B28）的 `entry_id` 取该条目的 `id` 字符串（若存在且为字符串），否则 `""`。
- 聚合类问题的路径：B29 的 `field` 为 `user_decisions/model_decisions`，`entry_id` 为 `""`，`file` 为 `Decision Basis.json`；B6 的 `entry_id` 为重复的编号，`field` 为第二次出现的位置；B27 的 `entry_id` 为涉及的 `DEC-n`，`file` 为 `Decision Basis.json`，`field` 为当前 `model_decisions[i]`（条目仍在时）或 `model_decisions`；B19 的 `file` 为所在文件。

### `loader` 追加接口契约

- `iter_string_fields(docs, files=None, include_keys=False)`：`files` 为 `None` 时取 `SIX_FILES` 顺序，否则按传入顺序逐个文件（不存在的名字跳过）。顶层可以是任意 JSON 值：字典按插入顺序先产出键名（仅 `include_keys` 为真，路径形如 `<容器路径>.<键名>`）、再递归值；列表按下标 `路径[下标]`；字符串产出 `(file, path, text, entry_id)`；其它标量跳过。顶层字典的第一层若键为八个条目数组名且值为列表：列表元素为字典且有字符串 `id` 时，该元素整个子树（含元素内键名与全部字符串）的 `entry_id` 取该 `id`，否则为 `""`；更深层的 `id` 不改变 `entry_id`。非条目容器 `model_trace`、`coverage_map` 内 `entry_id` 为 `""`。不修改 `docs`。

### `checks` 包内私有辅助契约（不登记为公开抽象）

- `checks._shared.decision_tails(docs: Docs) -> list[Entry]`（仅 `decisions` 调用；直接取 `vocab.PREFIX_DEC`、`vocab.DEC_CORRECTION_RE`、`vocab.DEC_REVOKE_RE`）：
  1. 按 `docs.entries(vocab.PREFIX_DEC)` 取全部条目（扫描顺序 `user_decisions` 后 `model_decisions`），只保留 `raw` 为字典且 `decision` 为字符串的条目。
  2. 对每个条目用 `DEC_CORRECTION_RE.match(decision)` 与 `DEC_REVOKE_RE.match(decision)` 判断是否订正或撤销：命中时目标号取捕获组 1 的数字，规范目标 id 为 `f"{vocab.PREFIX_DEC}{int(数字)}"`；源条目自身 `id` 用 `^<re.escape(PREFIX_DEC)>(\d+)$` 整串匹配取数字，取不到（形制不合法）则忽略该条边。
  3. 同一目标 id 有多条入边（多个条目订正或撤销它）时只保留源条目数字号最大的一个；数字号相同（重复 id）取扫描顺序靠后的一个。
  4. 有效条目：自身 `id` 匹配 `^<re.escape(PREFIX_DEC)>(\d+)$` 且不在第 3 步保留边的目标集合中（没有指向它的订正/撤销条目）、且其 `decision` 不匹配 `DEC_REVOKE_RE` 的条目；按第 1 步扫描顺序返回。自指（订正自己的 id）形成目标集合包含自己，不进入有效条目；互相订正的环没有任何无出边的节点，环上条目均不进入有效条目。
- `checks.decisions._read_baseline_json(root: Path, file_name: str, revision: str) -> Optional[Any]`（仅 `_baseline_model_decisions` 调用）：
  1. `revision` 为空串或以 `-` 开头时抛 `InputError("读不了基线：<revision>")`（防当作 git 选项）。
  2. 用 `subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"], capture_output=True)` 找仓库顶层；子进程启动失败（如本机没有 `git`）抛 `OSError`，捕获后抛 `InputError("读不了基线：<revision>（<原因>）")`；返回码非 0 或输出为空抛 `InputError("读不了基线：<revision>（不是 git 仓库或读不到提交）")`；把顶层路径 `resolve()` 后，将 `(root / file_name).resolve()` 相对它取 POSIX 相对路径，取不出（不在仓库内）同样抛输入错。
  3. 用 `git -C <顶层> cat-file -t <revision>` 判断对象类型：返回码非 0 抛 `InputError("读不了基线：<revision>（读不到提交）")`；类型不是 `commit` 也不是 `tree` 抛 `InputError("读不了基线：<revision>（不是提交或树）")`。
  4. 用 `git -C <顶层> cat-file -e <revision>:<相对路径>` 判断该路径是否存在：返回码非 0 视为基线不含此文件，返回 `None`（合法空树与基线尚无该文件都走此路）。
  5. 用 `git -C <顶层> show <revision>:<相对路径>` 取内容（bytes）：返回码非 0 抛 `InputError("读不了基线文件：<file_name>")`；按 UTF-8 解码失败抛 `InputError("基线的 <file_name> 不是 UTF-8")`；`json.loads` 失败抛 `InputError("基线的 <file_name> 不是合法 JSON：<解析器消息>")`；成功返回解析值。
  - 第 2、3、4、5 步的每次 `subprocess.run` 都用 `try ... except OSError as exc: raise InputError(f"读不了基线：{revision}（{exc}）")` 包住，本机缺 `git` 或子进程起不来也归入输入/环境错退 2；所有 git 子进程都设 `capture_output=True`、文本/二进制按用途取，超时与重试不设（无此类非功能约束）；`root` 不存在时第 2 步失败退 2。

### `--json-report` 与 `--rules` 的组合

- `--json-report` 可与 `--legacy-keyword`、`--base` 任意组合；B26、B27 命中的 `err` 与其他规则一样进同一报告与 JSON。
- `--rules` 独立于默认检查，不接受其它参数，不读产出目录。

## 错误表达（判据 5）

- `loader.load` 读盘失败或 `decisions._read_baseline_json` 基线读取失败都抛 `loader.InputError`，`str(exc)` 为中文说明；`checks.cmd_check` 在最外层捕获：`report.emit(str(exc))` 后返回 `report.EXIT_USAGE`（2）。不向入口抛 `InputError`。
- `--json-report` 写出失败：`report.write_json` 抛 `OSError`，`cmd_check` 捕获后 `report.emit(f"写不了报告文件：{path}（{exc}）")` 并返回 2；此时人读报告已打印，原目标文件保持原样（`write_json` 原子替换、失败清理临时文件）。
- 参数解析错误（缺位置参数、未知选项、选项缺值、重复选项、`--legacy-keyword` 无词或纯空白词、`--rules` 带其它参数）：入口打印一行说明与 `USAGE`，返回 2，不调用 `checks`。
- 各项检查遇到形态不符的输入（数组不是列表、字段不是预期类型、对象缺失）时不抛异常：由 B1–B4 报机械错，依赖该字段的更深检查用 `isinstance` 判定后跳过（如顶层不是对象时跳过该文件的全部对象规则，只报 B1；`models` 不是列表时跳过模型相关规则）。
- 程序内部不变量破坏（编程错误）不作业务映射，让异常暴露。

## 并发安全（判据 6）

否。`cmd_check`、`cmd_rules`、各检查函数与 `Report` 由入口在单进程内顺序调用，调用方需串行使用；`Report` 不是线程安全的可变容器；`decisions._read_baseline_json` 起子进程读 git，不共享状态。模块无跨调用的全局可变状态（`vocab` 的正则为编译后只读常量）。

## 接口宽度（判据 7）

本子阶段新增公开函数/方法及参数个数（不含 `self`）：`iter_string_fields(docs, files=None, include_keys=False)` 3；`Issue(file, entry_id, field, rule, level, message)` 6；`Issue.to_dict()` 0；`Report.err(file, entry_id, field, rule, message)` 5；`Report.warn(file, entry_id, field, rule, message)` 5；`Report.exit_code()` 0；`Report.format_text()` 0；`Report.to_json()` 0；`cmd_check(root, legacy_keywords=None, base=None, json_report=None)` 4；`cmd_rules()` 0；`main(argv=None)` 1。超过 4 个参数的两个签名写明理由：`Issue` 的六个字段与 `Report.err`/`warn` 的五个参数就是需求固定的报告六要素（文件、条目 id、字段路径、规则编号、等级、消息），再包一层参数对象只会造出一个与 `Issue` 同形的第二个结构并增加构造样板，故按六要素直接传入。公开签名中的万能类型：`Report.to_json() -> dict[str, Any]` 与 `write_json(path, data: Any)` 承载可变 JSON 结构；`loader` 的 `iter_string_fields` 返回字符串元组，沿用 `Docs`。包内私有的 `_read_baseline_json(...) -> Optional[Any]` 返回 `json.loads` 的任意 JSON 值，调用方按基线结构继续校验，不在公开签名里。其余均为有结构的类型。

## 数据结构（判据 8）

### `Issue`

| 字段 | 类型 | 可选 | 缺省 | 说明 |
|:---|:---|:---|:---|:---|
| `file` | `str` | 否 | — | 六个文件名之一（或入口给出的文件名） |
| `entry_id` | `str` | 否 | `""` | 所属条目 `id`；无归属为空串 |
| `field` | `str` | 否 | `""` | 字段路径；无归属为空串 |
| `rule` | `str` | 否 | — | 规则编号，取自 `vocab.RULE_*`；5-3 规则同格式 |
| `level` | `str` | 否 | — | `"err"` 或 `"warn"` |
| `message` | `str` | 否 | — | 中文问题说明与期望改法，不回显非 BMP 字符 |

字段数 6，不超过 15。创建后可否修改：按不可变记录使用（普通类，属性只读约定；构造后检查代码不再改动字段）。序列化规则见「JSON 报告」小节：输出键名 `snake_case` 英文、固定顺序、全部字符串。

### `Report`

| 字段/方法 | 类型 | 说明 |
|:---|:---|:---|
| `issues` | `list[Issue]` | 按追加顺序保存；调用方只读遍历 |
| `err(...)` / `warn(...)` | 方法 | 追加对应的 `Issue` |
| `has_errors` | `bool` 属性 | 任一 `level == "err"` 为真 |
| `exit_code()` | `int` | `EXIT_ISSUES` 或 `EXIT_OK` |
| `format_text()` | `str` | 人读文本，规则见「报告文本与人读格式」 |
| `to_json()` | `dict` | `{"issues": [...]}` |

字段数量 1 个存储字段加方法，不超过 15。无状态跨调用保存；创建后 `issues` 只追加。

### `RULES` 记录

`(id: str, level: str, title: str, description: str)` 四元组；`id` 唯一、按 B1–B29 升序排列；`level` 本子阶段全部 `"err"`；`title` 不超过一行；`description` 写判定对象、判据与期望改法，`--rules` 逐条打印。`--rules` 另打印：六份文件名（来自 `loader.SIX_FILES`）、枚举（来自 `vocab` 各元组与正则 `pattern`）、词表（来自 `vocab` 各元组，逐个列出）、阈值（`BODY_INLINE_MIN_LEN`、`loader.RANGE_SPAN_MAX`）、字段白名单（来自 `schema` 的规格表）、`--legacy-keyword`、`--json-report`、`--base` 参数说明与 `Decision Basis.json` 的豁免、退出码 0/1/2。

### 检查内部用的规格表（`checks/schema.py`，不是跨模块结构）

`schema.py` 用模块级只读表声明每类对象的字段规格：字段名 → `("string" | "number" | "boolean" | "array" | "object", required, 非空?, 枚举或形制)`；`models[]` 因按 `model_form` 条件取字段与 `risk_level`，用函数处理。表中取枚举时引用 `vocab` 常量，不复制值；`--rules` 打印此表。创建后只读。

## 处理逻辑与判断顺序（判据 10）

### `checks.cmd_check`

1. `try: docs = loader.load(root)`；捕获 `loader.InputError`：`report.emit(str(exc))`，返回 `EXIT_USAGE`。
2. 若 `base is not None`：`try: baseline = _baseline_model_decisions(root, base)`（见 `decisions` 小节，内部调私有 `_read_baseline_json`，基线结构不对抛 `loader.InputError`）；捕获后同上打印并返回 2。`base is None` 时 `baseline = None`。
3. `rep = report.Report()`；调用 `schema.run(docs, rep)` → `refs.run(docs, rep)` → `decisions.run(docs, rep, baseline)` → `text.run(docs, rep)` → 若 `legacy_keywords` 非空则 `legacy.run(docs, legacy_keywords, rep)`。每条检查只追加 `Issue`，不打印、不决定退出码。
4. `report.emit(rep.format_text())`。
5. 若 `json_report is not None`：`try: report.write_json(json_report, rep.to_json())`；捕获 `OSError as exc`：`report.emit(f"写不了报告文件：{json_report}（{exc}）")`，返回 `EXIT_USAGE`。
6. 返回 `rep.exit_code()`。

### `checks.cmd_rules`

1. `report.emit(rules_text())`（`report.emit` 负责补换行与安全替换；`rules_text()` 末尾带换行）。
2. 返回 `report.EXIT_OK`。

### `schema.run`（规则 B1–B4、B6–B12、B28、B29）

按 `loader.SIX_FILES` 顺序、每份文件内按下列顺序检查：先顶层与对象字段遍历（B1–B4、B8–B12、B28），再在全部文件扫完后做跨条目检查 B6、B7、B29。每个对象的检查顺序固定为：先判该对象是否为对象类型（不是由上层 B4 报并跳过其内部）；再查未知字段（B2）与必填缺失（B3）；再逐字段查类型（B4）、文本非空（B8）、枚举（B9）及该字段的专属规则。类型判定：`string` = `isinstance(v, str)`；`number` = `isinstance(v, (int, float)) and not isinstance(v, bool)`；`boolean` = `isinstance(v, bool)`；`array` = `isinstance(v, list)`；`object` = `isinstance(v, dict)`。类型不符时 B4 消息写字段路径、期望类型与实际 JSON 类型（`null`/`boolean`/`number`/`string`/`array`/`object`），并跳过对该值的后续规则。

**B1 顶层结构与键白名单**：每份文件顶层必须是对象，否则在该文件 `field=""` 报 B1 `顶层必须是 JSON 对象`，并跳过该文件的顶层键与对象规则（B19/B25/B26/B5 的字符串扫描仍按可遍历值进行）。顶层未知键报 B1 `顶层有未知字段「<键>」`，`field=<键>`。顶层缺必填键报 B1 `顶层缺少必填字段「<键>」`，`field=<键>`。顶层各键规格：

| 文件 | 必填顶层键（类型） |
|:---|:---|
| `Test Model Specification.json` | `models`（array）、`model_trace`（array） |
| `Test Case Specification.json` | `coverage_items`（array）、`cases`（array）、`common_preconditions`（string）、`coverage_map`（array） |
| `Test Procedure Specification.json` | `procedures`（array） |
| `Test Data Requirements.json` | `data_items`（array） |
| `Test Environment Requirements.json` | `environment_items`（array） |
| `Decision Basis.json` | `user_decisions`（array）、`model_decisions`（array） |

顶层没有可选键；顶层值类型不符报 B4。顶层键缺失时仍对其余键照常检查。

**B2 对象字段白名单**：下表每个对象的键集固定；出现表外键报 B2 `未知字段「<键>」`，`field=<对象路径>.<键>`。数组元素不是对象报 B4（期望 `object`），跳过该元素。元素对象缺表内必填键报 B3 `缺少必填字段「<键>」`，`field=<元素路径>.<键>`。数组元素下标路径按原数组下标（即使前面元素不是对象，下标仍取原始位置）。

对象字段表（“必填”列全部必填除标“可选”者；类型后括号标注 `非空` 表示 B8 检查 `strip()` 非空，`枚举` 表示 B9/B10/B12 检查全等）：

| 对象 | 字段（类型；附加） |
|:---|:---|
| `models[]` | `id`(string)、`english_name`(string)、`goal`(string；非空)、`model_form`(string；枚举 `MODEL_FORMS`)、`strategy`(object)；其余键按形态见下表 |
| `models[].strategy` | `techniques`(array；B11)、`note`(string；非空；B22)、`variant`(string；B12) |
| `model_trace[]` | `basis`(string)、`tm_refs`(array)、`note`(string；可为 `""`) |
| `coverage_items[]` | `id`(string)、`english_name`(string)、`description`(string；非空)、`technique`(string；枚举 `TECHNIQUES`)、`variant`(string；可为 `""`)、`trace_refs`(array)、`infeasible_reason`(string；B14/B21)、`target_value`(number；可选，存在时 B4) |
| `coverage_items[].trace_refs[]` | `tm_ref`(string)、`element_ids`(array) |
| `cases[]` | `id`(string)、`english_name`(string)、`goal`(string；非空)、`preconditions`(string；非空)、`input`(string；非空)、`expected`(string；非空)、`assertion_layer`(string；枚举 `ASSERTION_LAYERS`)、`data_refs`(array)、`env_refs`(array)、`pre_tc_refs`(array) |
| `coverage_map[]` | `tcov`(string)、`tc_refs`(array) |
| `procedures[]` | `id`(string)、`english_name`(string)、`goal`(string；非空)、`executor`(string；枚举 `EXECUTORS`)、`change_scope`(string；枚举 `CHANGE_SCOPES`)、`startup`(string；非空)、`ordered_tc_refs`(array)、`relation`(string；非空)、`stop_and_teardown`(string；非空)、`env_refs`(array)、`data_refs`(array)、`pre_tp_refs`(array) |
| `data_items[]` | `id`(string)、`english_name`(string)、`description`(string；非空；B23)、`body`(string；可为 `""`；B24)、`reset_requirement`(string；非空) |
| `environment_items[]` | `id`(string)、`english_name`(string)、`item_name`(string；非空)、`description`(string；非空) |
| `user_decisions[]`、`model_decisions[]` | `id`(string)、`step`(string；B15)、`decision`(string；非空)、`alternatives`(string；非空；B13)、`rationale`(string；非空)、`source`(string；枚举 `DEC_SOURCES`；B15) |

`models[]` 按 `model_form` 追加字段（`model_form` 不在 `MODEL_FORMS` 时只按公共字段表检查，不查形态专属键、`risk_level` 与 `techniques` 取值）：

| `model_form` | 额外必填键（类型；附加） | 额外可选键 |
|:---|:---|:---|
| `状态转移` | `risk_level`(string；B10)、`states`(array)、`events`(array)、`transitions`(array) | 无 |
| `判定表` | `condition_stubs`(array)、`action_stubs`(array)、`rules`(array) | 无 |
| `分类树` | `risk_level`(string；B10)、`tree`(object) | 无 |
| `等价类` | `classes`(array) | 无 |
| `组合` | `risk_level`(string；B10)、`strength`(string；B12)、`parameters`(array)、`constraints`(array) | `base_values`(object) |
| `边界值` | `boundary_method`(string；枚举 `BOUNDARY_METHODS`)、`classes`(array)、`boundaries`(array) | 无 |
| `场景` | `actors`(array)、`steps`(array)、`scenarios`(array) | 无 |

模型内部对象字段表（所在数组不存在或类型不是 array 时跳过；`tree` 递归处理，每级节点超深按 Python 递归上限自然暴露，不作业务映射）：

| 对象 | 字段（类型；附加） |
|:---|:---|
| `transitions[]` | `id`(string；非空)、`from`(string)、`event`(string)、`guard`(string；可为 `""`)、`to`(string)、`action`(string；非空)、`valid`(boolean) |
| `condition_stubs[]` | `id`(string；非空)、`name`(string；非空)、`values`(array) |
| `action_stubs[]` | `id`(string；非空)、`name`(string；非空) |
| `rules[]` | `id`(string；非空)、`conditions`(object)、`actions`(object)、`infeasible_reason`(string；B14/B21)、`merged_note`(string；可为 `""`) |
| `tree` 节点（递归） | `id`(string；非空)、`label`(string)、`children`(array；元素递归同节点) |
| 等价类 `classes[]` | `id`(string；非空)、`stage`(string；枚举 `EQUIV_STAGES`)、`group`(string)、`kind`(string；枚举 `EQUIV_KINDS`)、`condition`(string) |
| 组合 `parameters[]` | `id`(string；非空)、`name`(string；非空)、`values`(array) |
| 组合 `constraints[]` | `id`(string；非空)、`forbid`(object)、`reason`(string) |
| 边界值 `classes[]` | `id`(string；非空)、`name`(string)、`min`(number)、`max`(number)、`step`(number)、`param`(string；非空) |
| 边界值 `boundaries[]` | `id`(string；非空)、`class_id`(string)、`side`(string；枚举 `BOUNDARY_SIDES`)、`value`(number) |
| 场景 `actors[]` | `id`(string；非空)、`name`(string) |
| 场景 `steps[]` | `id`(string；非空)、`actor`(string)、`action`(string) |
| 场景 `scenarios[]` | `id`(string；非空)、`kind`(string；枚举 `SCENARIO_KINDS`)、`title`(string)、`step_ids`(array) |

数组元素类型：`states`、`events`、`condition_stubs[].values`、`parameters[].values`、`scenarios[].step_ids`、`model_trace[].tm_refs`、`coverage_items[].trace_refs[].element_ids`、`cases[].data_refs`、`cases[].env_refs`、`cases[].pre_tc_refs`、`coverage_map[].tc_refs`、`procedures[].ordered_tc_refs`、`procedures[].env_refs`、`procedures[].data_refs`、`procedures[].pre_tp_refs` 的元素若存在且不是 string，逐个报 B4（`field=<数组路径>[<下标>]`，期望 `string`）。数组是否为空、元素是否重复、对象值的键集与值域归 5-3，本子阶段不查（`B8` 的「非空」只作用于上表标“非空”的字符串字段）。

**B4 类型**：字段值类型不符报 B4 `期望 <期望类型>，实际 <实际类型>`，不继续该字段的子检查（如 `strategy` 不是对象就不查其内部；`tree` 的 `children` 元素不是对象报 B4 并跳过该子树）。

**B8 必填文本非空**：上表标“非空”的字符串字段 `value.strip() == ""` 时报 B8 `<字段名> 不能为空`。两个例外：`english_name` 的空串由 B7 报；八个条目数组的对象 `id` 的空串由 B28 报（B28 的全串匹配不接受空串），不重复报 B8。模型内部对象（`transitions[].id`、`condition_stubs[].id`、`rules[].id`、`tree` 节点 `id`、等价类/边界值 `classes[].id`、`boundaries[].id`、场景 `actors[].id`/`steps[].id`/`scenarios[].id` 等）标“非空”的 `id` 不在 B28 范围，空串由 B8 报。`step` 的空串报 B15；`infeasible_reason` 的空串合法（B14 不报），空白串报 B14；`alternatives` 为空串报 B8，非空再走 B13。

**B9 固定枚举**：字段为字符串且不在对应元组时报 B9 `<字段名> 的值「<值>」不合法，只能是：<用「、」连接允许值>`。`source` 不在 `DEC_SOURCES` 报 B9；`executor`/`change_scope`/`assertion_layer` 以原值 `==` 比较，不剥括号、不 `strip` 后比；状态转移 `variant` 的正则匹配与组合 `strength` 由 B12 检查，不在 B9 重复。

**B10 `risk_level` 条件键与值域**：`model_form` 属于 `RISK_FORMS` 时，缺 `risk_level` 只报 B10（不另报 B3）`model_form 为「<形态>」的模型必须写 risk_level`；值为字符串且不在 `RISK_LEVELS` 报 B10 `risk_level 只能是：高、中、低`。`model_form` 属于其余四门且有 `risk_level` 键时由 B2 报未知字段（该形态白名单不含 `risk_level`），不另报 B10。

**B11 `strategy.techniques`**：`model_form` 合法时检查：`techniques` 不是单元素数组（`len != 1`）报 B11 `strategy.techniques 必须是恰好一个技术全称的单元素数组`；数组唯一元素不是字符串由 B4 报；是字符串且不等于 `TECHNIQUE_BY_FORM[model_form]` 报 B11 `strategy.techniques 应为「<技术全称>」，实际是「<值>」`。`model_form` 不合法时只查 `len == 1`，不比对技术名。

**B12 档位值域（`strategy.variant` 与 `strength`）**：`model_form` 合法时：
- `组合`：`strategy.variant` 必须严格等于 `""`，否则报 B12 `组合模型的 strategy.variant 必须是空串 ""`；`strength` 值不在 `STRENGTHS` 报 B12 `strength 只能是：完全组合、成对、单一选择、基本选择`。
- `分类树`：`strategy.variant` 不在 `TREE_VARIANTS` 报 B12。
- `状态转移`：`strategy.variant` 不匹配 `STATE_VARIANT_RE` 报 B12 `状态转移模型的 strategy.variant 要写成 全状态、全转移、0-switch 或 <N>-switch（如 1-switch）`。
- `判定表`、`等价类`、`边界值`、`场景`：`strategy.variant` 必须严格等于 `""`，否则报 B12。
- 字符串字段的类型问题先由 B4 报；值为字符串才做上述判断。

**B28 条目 `id` 形制**：八个条目数组（`models`→`TM`、`coverage_items`→`TCOV`、`cases`→`TC`、`procedures`→`TP`、`data_items`→`DATA`、`environment_items`→`ENV`、`user_decisions` 与 `model_decisions`→`DEC`）的每个元素对象：`id` 缺失报 B3、非字符串报 B4（均由通用对象检查完成）；为字符串时若不全串匹配 `^<PREFIX_常量>[1-9]\d*$`（如 `^TM-[1-9]\d*$`、`^TCOV-[1-9]\d*$`，前缀常量本身已带结尾 `-`）报 B28 `id「<值>」不符合「<前缀>-<正整数>」的形制`，`field=<数组>[i].id`，`entry_id` 为该字符串。映射用 `vocab` 的七个 `PREFIX_*` 常量。

**B6 重复定义**：全部六个文件八个条目数组中，元素为对象且 `id` 为字符串的条目按 `id` 分组；任一组出现 2 次及以上时，报一条 B6：`file` 取第二次出现所在文件，`entry_id` 为该 id，`field` 取第二次出现的路径，消息 `编号「<id>」被定义了 <次数> 次：<按扫描顺序用「、」连接的全部路径>`，每条路径写作 `<文件名> <数组>[<下标>]`（因为重复可能跨文件，路径写全文件名）。每重复 id 只报一条。

**B7 英文名形制与唯一性**：对六类条目（`models`、`coverage_items`、`cases`、`procedures`、`data_items`、`environment_items`）的元素对象：`english_name` 为字符串时不匹配 `ENGLISH_NAME_RE` 报 B7 `english_name「<值>」不符合 ^[a-z][a-z0-9_]*$`（空串同样不匹配）。同一类内按数组顺序收集非空字符串（含不合法者），出现重复时对第二次及以后的每个出现报 B7 `english_name「<值>」在 <数组名> 中重复（首次见于 <数组名>[<首次下标>]）`；不同类之间允许同名。缺失与类型由 B3/B4 报。

**B29 DEC 连号**：取 `Decision Basis.json` 的 `user_decisions` 与 `model_decisions`（任一不是列表按空列表处理）中元素为对象且 `id` 为字符串的条目的 `id` 列表 `ids`（顺序先 `user_decisions` 后 `model_decisions`）。令 `N = len(ids)`；从 `ids` 中取全串匹配 `^DEC-([1-9]\d*)$` 的数字列表 `nums`。若 `sorted(nums) != list(range(1, N + 1))` 报一条 B29：`file=Decision Basis.json`、`entry_id=""`、`field="user_decisions/model_decisions"`，消息 `DEC 编号要跨 user_decisions 与 model_decisions 从 DEC-1 起连号：共 <N> 条，实际编号为 <按 ids 顺序用「、」连接，空则写「无」>`。`N == 0` 且 `nums` 为空时通过。

### `refs.run`（规则 B5）

1. 依次处理 `loader.SIX_FILES` 中除 `loader.FILE_DECISION` 外的五份文件，用 `loader.iter_string_fields(docs, files)` 逐 `(file, path, text, entry_id)`。
2. 对七个内建前缀（`vocab.BUILTIN_PREFIXES` 逐个）算 `nums = loader.ref_numbers(text, prefix)` 与 `defined = _defined_numbers(docs, prefix)`（`refs.py` 私有函数：对 `docs.all_entries` 每个条目的 `id` 用 `^<re.escape(prefix)>(\d+)$` 整串匹配取数字，不区分来源数组，不检查 id 形制是否合法，前导零的 `TC-01` 数字仍为 1）；对 `nums - defined` 的每个数字（升序）报一条 B5：`file=file`、`entry_id`、`field=path`、消息 `引用的编号 <前缀><数字> 在当前六个 JSON 中没有定义`。
3. 同一字符串字段同一缺失编号只报一次（集合差天然去重）；同一编号在不同字段各报一条。区间展开沿用 `loader.ref_numbers`（`TC-5 至 TC-7` 展开 5、6、7；`TC-5` 不会误中 `TC-50`；反向或跨度超过 `loader.RANGE_SPAN_MAX` 只留端点）。
4. `Decision Basis.json` 不进入本规则；`decisions` 也不对 `Decision Basis.json` 做编号存在性检查。

### `decisions.run`（规则 B13、B15、B20、B27）

按 `user_decisions` 后 `model_decisions` 的顺序遍历元素对象（非对象跳过；`id` 非字符串时 `entry_id=""`，但条目级规则照用对象路径）：

- **B13 `alternatives`**：`alternatives` 与 `decision` 均为字符串：`alt = alternatives.strip()`；若 `alt != ""` 且 `alt in DEC_ALTERNATIVES_SHELL` 报 B13 `alternatives 只写了「<alt>」，要写当时考虑过的其他做法`；若 `alt != ""` 且 `decision` 为字符串且 `alt == decision.strip()` 报 B13 `alternatives 与 decision 一字不差，要写其他做法与为什么不取`。两条互斥（空壳词与 decision 相同同时成立时只报空壳词一条）。空串由 B8 报。
- **B15 `step` 与 `source` 归属**：`step` 为字符串且不匹配 `DEC_STEP_RE` 报 B15 `step 要写成「第 N 步」（N 为 0 到 6），实际是「<值>」`（空串同样报 B15，B8 不重复报 `step`）。`source` 为字符串且属于 `DEC_SOURCES` 时：在 `user_decisions` 中不等于 `用户给的` 报 B15 `user_decisions 的 source 必须是「用户给的」`；在 `model_decisions` 中属于 `用户给的` 报 B15 `model_decisions 的 source 只能是「技能定的」或「从测试项推的」`。`source` 不在 `DEC_SOURCES` 由 B9 报，不重复报 B15。`source` 非字符串由 B4 报。
- **B27 `model_decisions` 只增不改**（仅 `baseline is not None` 时运行；基线读取与校验见下）：
  - `baseline` 为基线 `model_decisions` 列表（已校验），当前 `model_decisions` 取 `docs.raw(FILE_DECISION)` 为字典时的 `model_decisions`；不是列表则跳过本规则（B4/B1 已报）。
  - 基线按 `id` 建字典（`id` 为字符串、无重复）；当前按顺序取第一个 `id` 相同的字典元素及其下标。
  - 对基线每条（按基线顺序）：当前找不到该 `id` 报 B27 `model_decisions 里的 <id> 在当前文件中不见了；只增不改，旧条目不能删除`，`field="model_decisions"`；找到但六个字段 `id`、`step`、`decision`、`alternatives`、`rationale`、`source` 任一不满足深比较（`_shared.json_same`：类型必须相同，`bool` 与 `int` 不等，`int` 与 `float` 按类型不同不等；字典键集相同且逐值递归；列表长度、顺序与逐项递归相同）时报 B27 `model_decisions 里的 <id> 被改动了（字段：<按序用「、」连接的改动字段名>）；只增不改，请新增以「订正 DEC-<n>：」或「撤销 DEC-<n>：」起头的条目`，`field="model_decisions[<当前下标>]"`。每条基线条目最多报一条；当前多出的 `id` 允许。`entry_id` 为该 `id`，`file=Decision Basis.json`。
- **B20 固定句式**：
  - 第 1 条（区间 + 共 N 条，纯算术，全部 DEC 条目都查）：对每个 `decision` 字符串，分别用 `vocab.DEC_RANGE_COUNT_BEFORE`（组 1=N、2=a、3=b）、`DEC_RANGE_COUNT_AFTER`（组 1=a、2=b、3=N）、`DEC_RANGE_DATA_AFTER`（组 1=a、2=b、3=N）全量 `finditer`；对每个匹配，若 `a <= b` 且 `b - a <= loader.RANGE_SPAN_MAX`，算 `actual = b - a + 1`，`actual != N` 时按前缀（`TC` 或 `DATA`）报 B20：`<DEC id> 的 decision 里写的区间 <前缀>-<a> 至 <前缀>-<b> 实际有 <actual> 条，不是 <N> 条`，`field="<数组>[i].decision"`。反向或超跨度跳过该匹配；未命中不报。
  - 第 2 条（「顺序为：…」）：只对 `_shared.decision_tails(docs)` 返回的有效条目检查（第 1 条不受此限制）。对每条 `decision`：
    1. `anchor = vocab.DEC_ORDER_ANCHOR.search(decision)`；未命中跳过。
    2. `tps = vocab.DEC_ORDER_TP.findall(decision)`；`len(tps) != 1` 跳过。取 `tp_num = int(tps[0])`；从 `Test Procedure Specification.json` 的 `procedures`（为列表时）中找字典元素且 `id == f"TP-{tp_num}"` 的元素（仅按 `^TP-[1-9]\d*$` 的规范 id 匹配）；找不到、或其 `ordered_tc_refs` 不是列表、或列表中有元素不匹配 `^TC-([1-9]\d*)$` 则跳过。得到 `tp_seq`（数字列表）。
    3. `tail = decision[anchor.end():].rstrip()`；若以 `。` 结尾去掉一个再 `rstrip()`；`tail` 为空跳过。
    4. 严格窄语法解析 `tail`：按 `→` 切组；每组 `g = group.strip()`，用 `DEC_ORDER_GROUP_FULL` 或 `DEC_ORDER_GROUP_HALF` 整串匹配，取 `title`、`inner`；`title` 含 `TC-` 或 `inner.strip()` 为空则不合语法，跳过整条检查（静默）；按 `DEC_ORDER_ITEM_SPLIT`（`、,，`）切 `inner`，每项 `s = item.strip()`，空串不合语法；`s` 整串匹配 `DEC_ORDER_RANGE` 时取 `a,b`，要求 `a <= b` 且 `b - a <= loader.RANGE_SPAN_MAX`，不合则整条跳过，否则扩展 `a..b`；否则须整串匹配 `DEC_ORDER_ONE`（`TC-(\d+)`）取数字，不匹配则整条跳过；把展开后的数字按组顺序接入 `seq`。任一组不合语法、`tail` 含括号外 TC 编号或括号内混非列表文字，均整条跳过不报。
    5. `seq != tp_seq` 时与旧实现同类报一条 B20：先找首个不同位置 `i`（从 0 起），消息 `decision 里「顺序为」列的 TC 序列与 TP-<n> 的 ordered_tc_refs 不一致：第 <i+1> 项写的是 TC-<seq[i]>，规程栏是 TC-<tp_seq[i]>`；全部共同前缀相同但长度不同时，`seq` 短报 `…规程栏多出 TC-x、TC-y，「决定」里没写`，`seq` 长报 `…「决定」里多出 TC-x，规程栏没有`。`field="<数组>[i].decision"`，`entry_id` 为 DEC id。

`_baseline_model_decisions(root, base)`（`decisions.py` 内函数）：调私有 `_read_baseline_json(root, loader.FILE_DECISION, base)`（见「`checks` 包内私有辅助契约」）：
1. 返回 `None`（基线不含该文件或空树）→ 返回 `None`（`baseline is None` 时不跑 B27，等价于旧集为空通过）。
2. 返回不是字典，或 `model_decisions` 不是列表 → 抛 `loader.InputError("基线 Decision Basis.json 的 model_decisions 结构不对")`。
3. 列表中每个元素必须是字典且 `id` 是字符串，否则抛 `loader.InputError("基线 Decision Basis.json 的 model_decisions 条目缺字符串 id")`；`id` 在基线内重复抛 `loader.InputError("基线 Decision Basis.json 的 model_decisions 有重复 id：<id>")`。
4. 返回该列表。当前 `model_decisions` 的结构问题只报机械错（B1/B4），不把当前文件的结构错误当环境错退 2。

### `text.run`（规则 B14、B16–B19、B21–B25）

按以下顺序逐项跑；每项只对形态正确的输入生效（字段不是字符串等由 B4/B3 报，本模块跳过）：

1. **B14/B21 `infeasible_reason` 统一判定**：作用对象为 `Test Case Specification.json` 的 `coverage_items[]` 元素与 `Test Model Specification.json` 中 `model_form == "判定表"` 的模型的 `rules[]` 元素（`rules` 不是列表跳过）。对每个字符串值 `v`，调用 `_shared.infeasible_problem(v)`（返回 `(rule, message)` 或 `None`）：
   - `v == ""`：返回 `None`（可行，合法）。
   - `v.strip() == ""`：返回 `(B14, "infeasible_reason 是空白串；可行项必须严格写成空串 \"\"，不可行项要写具体的不可行理由")`。
   - `s = v.strip()`；`s in INFEASIBLE_SHELL`：返回 `(B14, f"infeasible_reason 只写了空壳词「{s}」，要写为什么不可行")`。
   - `e = s.rstrip("。.！!").strip()`；`e in INFEASIBLE_EXCUSES`：返回 `(B21, f"infeasible_reason 只写了借口词「{e}」，要写客观不可行的理由")`。
   - 否则 `None`。整串比较，不用 `startswith` 或子串；长句里的理由文字不报。非空字符串的 `infeasible_reason` 不因 B14/B21 之外的规则改判（理由是否成立由语义审）。
   - 报出时 `field` 为 `coverage_items[i].infeasible_reason` 或 `models[i].rules[j].infeasible_reason`，`entry_id` 为 TCOV 的 `id` 或模型的 `id`（模型内部规则无独立条目归属，取所属模型）。
2. **B16 `input` 整格占位词**：对 `cases[]` 的 `input` 字符串：`s = input.strip()`；若以 `。` 结尾去掉末尾一个 `。` 再 `strip()`；`s.casefold()` 属于 `{p.casefold() for p in INPUT_PLACEHOLDERS}` 时报 B16 `input 整格只写了占位词「<s>」，要写能摆出这次输入的操作`，`field="cases[i].input"`（`s` 用规范化后的值）。大小写不敏感只对 ASCII 字母有意义（`TBD`/`tbd`、`TODO`/`todo` 都命中）；`待定`、`略` 及其带句号写法命中；`任意`、`同上` 不在词表，不报。
3. **B17 `expected` 模糊词**：对每个 `cases[]` 的 `expected` 字符串：先做字面量剥离——对 `vocab.LITERAL_PATTERNS` 的每个正则用 `re.sub(pattern, " ", expected)` 依次替换为单个空格（只配同行成对片段：反引号、弯双引号 `“”`、直角引号 `「」`、英文双引号；未配对不剥、不跨行）；再对 `FUZZY_WORDS` 每个词做 `word in stripped` 判断，命中按词表顺序每词报一条 B17：`expected 里有模糊说法「<词>」，要改写成能判「做到了／没做到」的判据`，`field="cases[i].expected"`。裸 `合理`、`适当` 不在词表；`不合理`、`不适当` 不会因词表而报。
4. **B18 `input` 开头固定转述词**：对 `cases[]` 的 `input` 字符串：`head = input.lstrip()`；按 `TRANSCRIBE_PREFIXES` 顺序找第一个 `head.startswith(prefix)`，命中报 B18 `input 以固定转述句式「<prefix>」开头，要写被测那边会原样说出的输入`，`field="cases[i].input"`；每条 `input` 最多报一句（取最先匹配的前缀）。只有开头匹配；句中或非固定转述不报。
5. **B22 `strategy.note` 纯技术名拼接空壳**：对 `models[]` 中 `strategy` 为字典且 `note` 为非空字符串（`note.strip() != ""`，空串由 B8 报，不重复）的模型：取删除名单 = `TECHNIQUES` 全部七项 + 该模型 `strategy.techniques` 中为字符串的项（去重，按长度从长到短排序）；`rest = note`，逐个名单项执行 `rest = rest.replace(name, "")`；`parts = re.split(r"[\W_]+", rest)`（Python `\w` 含中文，`\W` 匹配空白与标点，`_` 一并按分隔符处理）；`parts` 中每个非空或空段都落在 `NOTE_FILLERS` 内（`all(p in NOTE_FILLERS for p in parts)`）时报 B22 `strategy.note 只拼接了技术名，没写怎么组合与完成准则`，`field="models[i].strategy.note"`。只要有一段含非填充词就不报。
6. **B23 `DATA.description` 空壳指代**：对 `data_items[]` 的 `description` 字符串：`description.strip()` 精确等于 `DATA_DESCRIPTION_SHELL` 任一（`正文见下面`、`正文见下`）时报 B23 `DATA.description 只写了「<值>」，要在这一栏写规格说明`，`field="data_items[i].description"`；不做子串或加句号兼容。
7. **B24 `DATA.body` 整份内联**：对每个 `data_items[]` 元素（`body` 为字符串且 `id` 为字符串；`body` 非字符串跳过）：
   - `norm(s) = s.replace("\r\n", "\n").strip()`（`_shared.norm_text`）；`nb = norm(body)`；`nb` 为空或 `len(nb) < BODY_INLINE_MIN_LEN`（30）跳过该 DATA。
   - 遍历 `cases[]` 元素（字典且 `id` 为字符串）：对 `field` 取 `"input"` 与 `"preconditions"` 两栏（该字段为字符串时）分别 `nt = norm(tc[field])`；若 `nb in nt`（子串包含）：
     - 若 `tc.get("data_refs")` 是列表且 `data_id in data_refs`（按字符串相等）报 B24 `用例 <TC id> 的 <field> 已挂 <DATA id>，却把它的 body 整份内联重述，要按编号指代`；
     - 否则报 B24 `用例 <TC id> 的 <field> 内联了已定义 <DATA id> 的 body 内容，却没有挂 data_refs`；
     - `file=Test Case Specification.json`，`entry_id` 为 TC id，`field="cases[i].<field>"`（同一 DATA 与同一 TC 同一栏只报一条；`input` 与 `preconditions` 都命中各报一条）。`data_refs` 不是列表视为不含该 id。
8. **B25 禁用词、泄露词与具体环境名**：按 `loader.SIX_FILES` 顺序，用 `loader.iter_string_fields(docs, [file])` 遍历每份文件全部字符串值（不扫键名）；对每个 `(file, path, text, entry_id)` 依次取词表：`BANNED_WORDS + LEAKED_WORDS`，再加 `ENV_WORDS`（仅当 `file != loader.FILE_DECISION`）；对每个词做区分大小写字面子串判断 `word in text`，命中按词表顺序每个词报一条 B25 `出现不该出现的词「<词>」`，`file`、`entry_id`、`field=path`。同一字段同一词只报一条（`word in text` 本身只判一次）。`Decision Basis.json` 只豁免 `ENV_WORDS`，不豁免 `BANNED_WORDS` 与 `LEAKED_WORDS`。
9. **B19 非 BMP 与 U+FE0F 字符**：按 `loader.SIX_FILES` 顺序调用 `loader.iter_string_fields(docs, None, include_keys=True)` 遍历全部字符串值与键名（路径规则见输入输出契约）；对每个字符串 `text` 收集 `ord(c) > 0xFFFF or ord(c) == 0xFE0F` 的字符，按出现顺序去重后格式化为 `U+%04X`（至少 4 位大写）用 `、` 连接；有命中报一条 B19 `含非 BMP 字符或 U+FE0F 变体选择符（码点：<记号列表>），要删掉或换成 BMP 内的符号`，消息不包含原字符。`field=path`（键名路径带 `<键名>`），`entry_id` 按所在条目取；同一字符串只报一条。

### `legacy.run`（规则 B26）

1. 只在 `legacy_keywords` 非空时运行；关键词已由入口去重。按 `loader.SIX_FILES` 顺序取除 `FILE_DECISION` 外五份文件，用 `loader.iter_string_fields(docs, five_files)` 遍历全部字符串值（不扫键名）。
2. 对每个 `(file, path, text, entry_id)` 与每个关键词（按传入顺序）：`index = text.find(kw)`（区分大小写字面子串）；`index < 0` 跳过；命中时构造片段：`flat = text.replace("\r", " ").replace("\n", " ")`；注意 `index` 需在 `flat` 上重新 `find(kw)`（关键词不含换行时与 `text.find` 同序；关键词含换行时 `flat` 不匹配，则改用 `text` 按换行替换后的位置，为使片段正确实现统一在 `flat` 上 `find(kw)`，若 `-1` 则退回 `index` 并在 `text` 上切片后压平）；`start = max(0, index - 20)`，`end = min(len(flat), index + len(kw) + 20)`，`snippet = ("…" if start > 0 else "") + flat[start:end] + ("…" if end < len(flat) else "")`；报一条 B26 `命中旧口径关键词「<kw>」：<snippet>`，`file`、`entry_id`、`field=path`。同一字段同一关键词只报首次命中一条；同一字段多个关键词各报一条。

### `_rules.rules_text`

1. 头部：标题一行 `check_docs.py 机械检查规则与词表（与检查同一份常量）`，空行。
2. `用法与退出码` 段：打印 `USAGE` 同内容与退出码 0/1/2 含义、`--json-report` 的 JSON 六字段、`--base` 仅在给出时检查只增不改。
3. `规则` 段：遍历 `vocab.RULES`，每行 `  <id> [<level>] <title>：<description>`；每条规则按其编号顺序列出；B5 行写明 `Decision Basis.json` 整份豁免；B20 行写明「顺序为」只查订正链末端有效条目；B27 行写明 `--base` 给出才查。
4. `词表与阈值` 段：逐项打印 `禁用词（六份都查）`、`具体环境名（只查 Decision Basis.json 以外的五份）`、`泄露词（六份都查）`、`模糊词（只查 expected，先剥离成对同行字面量：列出 LITERAL_PATTERNS）`、`固定转述词（只查 input 开头）`、`input 占位词（规范化后全等，大小写不敏感）`、`infeasible_reason 空壳词`、`infeasible_reason 借口词（去首尾空白与末尾句号/感叹号后整串全等）`、`DEC.alternatives 空壳词`、`DATA.description 空壳词`、`strategy.note 技术名拼接填充词`、`阈值：DATA.body 整份内联字符数下限 <BODY_INLINE_MIN_LEN>；编号区间展开上限 <loader.RANGE_SPAN_MAX>`；词表逐个列出（空串填充词写作 `""（空串）`）。
5. `字段白名单与枚举` 段：由 `schema` 的公开规格表与 `vocab` 枚举生成：每份文件顶层键；每个对象的键集、必填与类型、非空字段、枚举取值（打印 `vocab` 元组）；`models[]` 七形态额外键；条目 `id` 形制正则与英文名正则。
6. `--legacy-keyword` 段：参数语法（一个选项后跟一个或多个空白分隔词，到下一个 `-` 开头选项或行尾为止；至少一个词；`-` 开头词、空串或纯空白词退 2；重复去重）、扫描范围（除 `Decision Basis.json` 外五份 JSON 全部字符串值，不扫键名）、匹配口径（区分大小写字面子串）、命中 `err` 计入退出码 1、`Decision Basis.json` 豁免。
7. `--base` 段：说明只增不改按 `id` 结构化深比较、基线读取/解析失败退 2、合法空树或基线无文件通过。
8. 返回文本，末尾带一个 `\n`。

### `check_docs.py` 入口分派

1. `main(argv=None)`：开头照旧对 `sys.stdout`、`sys.stderr` 调 `report.prefer_utf8`；`args` 为空打印 `USAGE` 返回 2。
2. `args[0] == "--rules"`：若 `len(args) > 1` 打印 `--rules 不接受其它参数。` 与 `USAGE` 返回 2；否则返回 `checks.cmd_rules()`。
3. `args[0]` 为 `issue`/`overview`/`names`：沿用 5-1 的 `_run_issue`/`_run_overview`/`_run_names`，行为不变。
4. 其余全部进默认检查解析 `_run_check(args)`：
   - 设 `root=None`、`legacy=None`、`legacy_seen=False`、`json_report=None`、`json_seen=False`、`base=None`、`base_seen=False`；下标 `i=0`。
   - 循环取 `token = rest[i]`：
     - `token == "--legacy-keyword"`：若 `legacy_seen` 返回用法错 `--legacy-keyword 只能出现一次。`；置 `legacy_seen=True`；`i += 1`；收集 `words=[]`，当 `i < len(rest)` 且 `not rest[i].startswith("-")` 时 `words.append(rest[i]); i += 1`；若 `words` 为空返回用法错 `--legacy-keyword 后面至少要跟一个关键词。`；若任一 `w.strip() == ""` 返回用法错 `--legacy-keyword 的关键词不能是空串或纯空白。`；`legacy = list(dict.fromkeys(words))`；继续（不额外 `i += 1`，下一次循环处理当前 `i`）。
     - `token == "--json-report"`：若 `json_seen` 返回用法错 `--json-report 只能出现一次。`；若 `i + 1 >= len(rest)` 返回用法错 `--json-report 后面要跟一个文件路径。`；`json_report = Path(rest[i + 1])`；`json_seen=True`；`i += 2`。
     - `token == "--base"`：若 `base_seen` 返回用法错 `--base 只能出现一次。`；若 `i + 1 >= len(rest)` 返回用法错 `--base 后面要跟一个提交号。`；`base = rest[i + 1]`；`base_seen=True`；`i += 2`。
     - `token.startswith("-")`：返回用法错 `不认识的参数：{token}`。
     - 其它：若 `root is not None` 返回用法错 `默认检查需要恰好一个位置参数：<产出目录>。`；`root = Path(token)`；`i += 1`。
   - 循环结束若 `root is None` 返回用法错 `默认检查需要恰好一个位置参数：<产出目录>。`。
   - 返回 `checks.cmd_check(root, legacy, base, json_report)`。
5. 用法错统一 `_usage_error(detail)`：先 `report.emit(detail)`（有 detail 时）再 `report.emit(USAGE)`，返回 2。入口不导入 `loader`，不捕获 `loader.InputError`（由 `cmd_check` 处理）。
6. 路径参数转为 `Path`，相对路径按当前工作目录解析。

## 错误处理（判据 11）

| 来源 | 怎么发现 | 怎么处理 | 状态 |
|:---|:---|:---|:---|
| 输入不合法：目录不可读、缺六份文件、文件不可读或非 UTF-8、JSON 解析失败 | `loader.load` 抛 `loader.InputError` | `checks.cmd_check` 最外层捕获，`report.emit(str(exc))`，返回 2；不打印报告、不写 JSON 报告 | 不写盘 |
| 环境/输入错误：`--base` 指向的提交缺值、读不到、不是提交或树、不在 git 仓库，`git` 命令不存在或子进程起不来，基线文件不可读/非 UTF-8/非合法 JSON，基线 `model_decisions` 结构不对 | `decisions._read_baseline_json`（`subprocess.run` 抛的 `OSError` 捕获后转 `loader.InputError`）或 `_baseline_model_decisions` 抛 `loader.InputError` | `cmd_check` 捕获，同上一行返回 2；不把失败当空基线放行 | 不写盘 |
| 环境失败：`--json-report` 路径写不了、父目录不存在、替换失败 | `report.write_json` 抛 `OSError` | `cmd_check` 捕获，`report.emit("写不了报告文件：<path>（<原因>）")`，返回 2；临时文件已清理，目标原文件保持原样 | 人读报告已打印；产出目录不改 |
| 机械错误：B1–B29 任一命中 | 各检查向 `Report` 追加 `err` | `cmd_check` 打印报告（并写 JSON 报告），返回 1；主控制修到 0 才能派语义审核 | 无 |
| 提示：`warn` | 5-3 起的 `Report.warn`（本子阶段无内置 `warn` 规则，`Report` 已支持） | 只进 `[提示]` 段与 JSON 的 `level="warn"`，`exit_code()` 仍为 0 | 无 |
| 用法错：未知选项、缺/多位置参数、选项缺值、选项重复、关键词为空/纯空白/无词、`--rules` 带参数 | 入口解析 `argv` 直接判断 | 打印一行说明与 `USAGE`，返回 2；不调用 `checks` | 无 |
| 依赖失败、超时 | 本子阶段唯一的子进程是基线读取的 `git`；启动失败（`OSError`）与返回码失败已在上一行归入输入/环境错误 | `cmd_check` 捕获 `loader.InputError` 返回 2；不设重试与超时（非功能约束不适用） | 无 |
| 内部不变量破坏 | 编程错误不映射，异常暴露 | 不在本设计处理 | 无 |

所有错误输出经 `report.emit`/`safe_text`，不回显非 BMP 字符。

## 状态与转换（判据 9）

无。本子阶段不引入需要记住的状态或状态迁移：每次命令独立读盘、读基线、检查、输出后结束；`Report` 是一次运行内的追加容器，不跨调用保存；产出目录与六个 JSON 不被修改。

## 模块内部抽象（判据 12）

| 抽象 | 当前使用者 | 数量 | 保留/删除与理由 |
|:---|:---|:---|:---|
| `report.Issue`/`Report` | `checks` 六个检查子模块与 `__init__`（追加、格式化、退出码）、`check_docs.py` 间接使用 | 1 个模块多个入口 | 保留：统一六要素报告结构与文本/JSON 两种输出，5-3 与 5-4 读 `warn` 与报告都经它 |
| `vocab.RULES` 与 `RULE_*` 常量 | `checks` 各子模块（报规则编号）、`_rules`（打印）、`schema`（引用） | 1 个模块多处 | 保留：规则编号与 `--rules` 同源，避免两份清单漂移 |
| `vocab` 词表/枚举/阈值常量 | `schema`、`text`、`decisions`、`legacy`、`_rules` | 1 个模块多处 | 保留：唯一取数处，检查与 `--rules` 共用 |
| `loader.iter_string_fields` | `refs`、`text`（B25、B19）、`legacy` | 1 个模块（3 个子模块） | 保留：统一路径、条目归属与递归遍历，避免各检查各写一份 `entry_id` 归属算法 |
| `checks.schema` 公开规格表 | `schema` 自身检查、`_rules` 打印 `--rules` | 2 个调用方 | 保留：字段白名单与枚举/非空规格只写一份，检查与 `--rules` 共用 |

下划线私有辅助函数（`_shared.type_name`、`_shared.norm_text`、`_shared.infeasible_problem`、`_shared.decision_tails`、`_shared.json_same`、`decisions._read_baseline_json`、`refs._defined_numbers`、`_rules` 内部渲染函数等）不登记；它们各自只在 `checks` 包内被本子阶段的调用者使用，5-4/5-5 若出现跨模块的第二个调用方，届时按其时的设计判据移入 `loader` 并登记。

## 只写意图与层级分界（判据 14、15）

- 本设计没有以模式名或设计手法名代替说明的内容；未出现策略模式、工厂方法、观察者、缓存、惰性求值等名称。
- 不写函数体、不写测试代码；字段类型、参数范围、判断顺序与错误处理写到详细层要求为止，规则表与词表给出实现所需的判定值与消息文案要点。
- 不改模块边界、依赖方向或对外入口形态（`check_docs.py` 的默认检查与 `--rules` 是 `requirements.md` 与 `issues/04` 已定的子命令）；不补需求、不改字段口径；发现需求缺口时停下回需求环节，不在文档侧自行补写。
- 文档中引用的需求、票与架构位置均写到具体节/行名，不写「同前」「见前文」。

## 测试与验收要点

- 本子阶段测试放 `tests/test-case-design/`，建议按模块分文件；全部用 `unittest`、临时目录与 `contextlib.redirect_stdout`，不得在源码或断言里直接写非 BMP 或 U+FE0F（用 `chr(0x1F600)`、`chr(0xFE0F)`）。
- 报告测试 `test_report.py`：`Issue.to_dict()` 六键与顺序；`Report` 文本汇总行、`err` 行、`[提示]` 段与 `warn` 行、空报告只有汇总行；`exit_code()` 有 `err` 为 1、仅 `warn` 为 0；`to_json()` 形状。
- `schema` 测试 `test_checks_schema.py`：六份顶层键白名单与未知/缺失/顶层非对象 B1；各对象未知字段 B2、缺必填 B3、类型 B4（含 `true` 不算 number、数组元素类型）；七种模型中按形态的白名单（写成其他形态的专属字段报 B2，`risk_level` 仅三门模型必填、四门写它报 B2）；`strategy` 3 键、`techniques` 单元素与形态对应（B11）、`variant`/`strength` 各形态与错误值（B12）；全部固定枚举（B9，含 `executor`/`change_scope`/`assertion_layer` 带括号或后缀报错）；非空字段（B8）；`id` 形制（B28：`TC-01`、`TC-0`、`TC-abc`、空串）与重复（B6，跨同类、DEC 跨两数组）；`english_name` 形制与同类唯一、跨类同名允许（B7）；DEC 连号（B29：缺号、最大号大于条目数、重复与非法 id 的处理）。
- `refs` 测试 `test_checks_refs.py`：五份 JSON 各前缀文本与结构化引用字段悬空（B5）；`TC-5` 不误中 `TC-50`；区间 `至`/`～`/`~` 展开、反向与超上限；`Decision Basis.json` 里提到不存在的 `TC-99`/`DATA-99` 不报 B5；同一缺失编号同字段只报一次；定义编号对前导零 `id` 的归一。
- `decisions` 测试 `test_checks_decisions.py`：B13 空壳词与同 `decision`（空串只报 B8）；B15 `step` 合法 0–6 与非法（`第 7 步`、缺空格、空串）、`source` 三值枚举与两数组归属；B20 第 1 条两种 TC 句式与 DATA 句式的命中与未命中、反向/超跨度跳过；B20 第 2 条「顺序为」对独立条目有效、被 `订正 DEC-n：` 取代的旧条目豁免、`撤销 DEC-n：` 终止、同目标多入边取最大 id、TP 找不到或语法不合静默跳过；B27 用临时 git 仓库验证未改通过、缺条目报、字段改动报（含 `1` 与 `true`/`1.0` 类型不同）、新增条目允许、`user_decisions` 修改允许、空树基线通过、基线无该文件通过、坏提交/坏 JSON 退 2、基线 `model_decisions` 结构不对退 2、未给 `--base` 不跑。
- `text` 测试 `test_checks_text.py`：`infeasible_problem` 的空串、空白串、空壳词（含 `n/a`）、借口词（带 `。`/`！`）与长句不报，TCOV 与判定表 `rules` 两处都生效；B16 占位词大小写、带句号、前后空白、`任意`/`同上` 不报；B17 命中四词、剥离四类字面量（含 `"参数不适当"` 与 `` `尽量` `` 不报）、`不合理` 不报；B18 四种前缀开头命中、句中不报、`用户说：` 不报；B22 纯技术名与连接词拼接报、含其他词不报、空 note 只报 B8；B23 两空壳词报、带说明不报；B24 长度 30 边界（29 不报、30 报）、已挂 `data_refs` 与未挂两种消息、`\r\n` 规范化；B25 禁用词表全表（含 `未定义行为`、`未指定功能`、`优先级`；`测试用例`、`测试数据` 不报）、泄露词六份都查、具体环境名只在 `Decision Basis.json` 豁免；B19 值里与键名里的非 BMP/U+FE0F（`chr` 构造）报码点记号且不回显原字符。
- `legacy` 测试 `test_checks_legacy.py`：传词才扫、不传不扫；五份文件字符串值命中、键名不命中、`Decision Basis.json` 不命中；区分大小写；重复词只报一次；同一字段多关键词各报一条；片段含前后文与省略号；命中退出码 1。
- 入口测试更新 `test_check_docs.py`：旧「`--rules` 与直接路径退 2」断言改为新行为；`--rules` 退 0 且含全部 29 个规则编号、各词表与阈值 `30`、豁免说明；`--rules` 带额外参数退 2；默认检查对空目录退 2、对有效最小六份 JSON 退 0 并输出汇总行；`--legacy-keyword` 多词、紧跟 `--json-report` 结束列表、空串/纯空白词、`-x` 开头项、无词、重复选项；`--json-report` 写出六键 JSON、stdout 仍有人读报告、写不了路径退 2；`--base` 缺值/重复退 2；未知选项退 2；`main(None)` 仍按 `sys.argv` 工作。
- 既有 `test_tcd_foundation.py`、`test_numbering.py` 继续通过（`loader`/`vocab`/`report` 只追加，不改既有函数行为）。
- 验收命令：`python tests/test-case-design/test_tcd_foundation.py`、`python tests/test-case-design/test_numbering.py`、`python tests/test-case-design/test_report.py`、`python tests/test-case-design/test_checks_schema.py`、`python tests/test-case-design/test_checks_refs.py`、`python tests/test-case-design/test_checks_decisions.py`、`python tests/test-case-design/test_checks_text.py`、`python tests/test-case-design/test_checks_legacy.py`、`python tests/test-case-design/test_check_docs.py` 全部通过；不运行依赖旧 `.md` 结构的 `test_example.py`（5-5 同步）。
