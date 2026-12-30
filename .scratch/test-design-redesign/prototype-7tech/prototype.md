# T1 原型：7 门全结构化模型契约（按票 07 划清脚本与模型职责）

与 `prototype.html` 同源（HTML 版排版更适合阅读）。所有退出码、报错、git diff、审查包均由 `build_demo.py` 调 `proto_full.py` 真实跑出。
重跑：在本目录执行 `python build_demo.py && python render_steps.py`。

## 0. 职责划分总览

- **脚本（check）**：6 份 JSON 存在与语法；model_form 7 值白名单与 7 门 techniques 白名单及对应；模型顶层按 model_form 执行字段白名单（未声明字段报 MODEL-UNKNOWN-FIELD）；必需字段齐全；7 门各自结构/值域/内部规则机械校验；trace_refs 闭合与导出对账（判定表不可行规则禁导出、可行规则/等价类一对一、组合 forbid 约束）；覆盖率算 T 扣不可行判 N==T；对应表与不可行字段结构；DEC 连号与 `--base` 旧条五栏比对。
- **模型兜底（语义判据 S1–S6，内嵌审查包第 7 节）**：S1 不可行理由是否成立；S2 不导出豁免理由是否成立（三问，配合审查包第 4b 节）；S3 建模是否抓准需求与风险；S4 预期与依据一致且能判覆盖项；S5 模型数值/口径与测试依据及测试项源码一致（按审查包第 5b 节列出的测试项源码路径自行读取核对）；S6 trace_refs 业务对应与 merged_note 说明是否准确。

```text
【脚本不管、交第 6 步复查子代理按语义判据审的清单（模型兜底职责）】
以下条目收不进固定规则（需要读懂业务语义或源码含义），脚本 check 一律不判、不报错；check 负责把审查所需材料（条目全文、引用关系、覆盖率数字、测试项源码路径清单）备齐：
- S1（不可行理由是否成立）：对覆盖项清单里每条 status=infeasible 的覆盖项，核对其 infeasible_reason 是否真能证明该覆盖项无法执行或无法被覆盖（如边界值不可行点、组合约束冲突是否物理成立）；抽查标了不可行剔除是否按项目口径在 DEC 补记。注意：脚本已查过「status 与 tc_refs/infeasible_reason 字段联动」和「T 扣除」，子代理不重查字段格式，只判理由真伪。
- S2（导出豁免理由是否成立——脚本查手续，模型查真伪）：check 只保证了「没引用的元素必须有非空 excluded_reason、豁免清单已打印、判定表可行规则与等价类不准用豁免跳过一对一」。你要按审查包第 4b 节逐项把关：① 理由类型正不正当——正当豁免是「该测试点已被另一条覆盖项/场景真实覆盖，不必重复导出」或「不在本期测试范围内且有明确依据」；「不重要」「不好构造」「懒得写用例」都不算正当理由；② 交叉核对「别处已覆盖」是否属实——若理由声称已被某个场景或覆盖项覆盖，必须去第 4b 节附的全量覆盖项索引（必要时查对应条目全文）核对那条覆盖项真的包含了这个元素的行为与预期（例如豁免理由说「超时退卡已由 SC-2 覆盖」，就要核对 SC-2 里有没有超时事件，不能只看字面像不像）；③ 豁免后风险有没有漏测——确认被豁免元素对应的业务风险在剩余覆盖项与用例里仍有人管，没有借豁免把整块应测需求删掉。审查范围：第 4b 节已按 git 区间列出「本次新增豁免」和「本次修改了理由的豁免」（首轮 START..HEAD 会自然覆盖全部豁免，复检 FIX_BASE..HEAD 只审本轮新增或改理由的，上一轮已审过的旧豁免不重复审）。
- S3（建模语义是否抓准需求与风险）：模型是否准确反映测试依据——状态集合与转移是否漏了关键业务路径、判定表条件桩/动作桩是否漏了关键原因与结果、分类树的分类是否互斥且穷尽风险维度、等价类划分条件是否合理、组合参数取值是否有代表性、边界区间是否对准规格、场景主/备选流是否覆盖真实业务交互。脚本已查完所有字段自洽与值域，子代理只判断「建出来的模型对不对、全不全」。
- S4（预期与依据一致、用例能判覆盖项）：每条 TC 的预期结果与测试依据是否一致；把这条 TC 放在对应 TCOV 上执行，预期能否真的判出该 TCOV 通过或失败。
- S5（模型数值/口径与测试依据及测试项源码一致）：对照测试依据文档与本包第 5b 节列出的「测试项源码路径」（按路径自行 Read/Grep；若未提供源码路径则只对照测试依据文档核对），核对模型里写明的边界上下限、条件取值、限额数值与源码实际定义是否一致（例如源码中 SINGLE_LIMIT 已改为 80000，而模型边界 max 仍写 50000，即判不符）。脚本 check 不读取源码判数值对错；本条只判数值与口径是否一致，「只改源码未改 JSON 时把哪些模型拉进审查范围」由派单范围决定（连带规则归票 03/04 定）。
- S6（覆盖项→模型追溯关系在业务上成立）：每条覆盖项的 trace_refs（tm_ref + element_ids）指到的模型元素，在业务含义上是否真的是这条覆盖项所测的那个转换/规则/类别/等价类/边界/场景；判定表合并列 merged_note 写的「管哪几种组合」在业务上是否准确（脚本已查非空）。

```

## JSON 字段含义字典（先看这里，再对照后面的 JSON 实例）

由脚本递归扫描基线六份 JSON + B2b/D12a/D18b 三个真实场景的模型 JSON（含 excluded_reason、非空 constraints、base_values），动态键归一后共 148 条字段路径，断言字典与扫描集合 0 遗漏、0 重复、0 虚构。

### 易混字段与同名键（5 组）

- **model_trace vs trace_refs**：model_trace 在模型文件里，按「需求/测试依据 → 导出了哪几个 TM」追溯（basis + tm_refs），粗粒度到模型；trace_refs 在每条覆盖项上，按「覆盖项 ← 来自哪个 TM 的哪几个具体元素」追溯（tm_ref + element_ids），细粒度到转换/规则/类别。前者回答「这模型是哪条需求要的」，后者回答「这条覆盖项对应模型里哪几行」。
- **model_form vs strategy.techniques vs coverage_items[].technique**：model_form 是「模型 JSON 用哪种字段格式存」；strategy.techniques 是「建模选了哪门测试技术」；两者强绑定（状态转移 model_form ↔ 状态转移测试 techniques）。coverage_items[].technique 是「这条覆盖项按哪门技术导出」，既决定它归哪门技术检查导出规则，也决定覆盖率 T 按哪门分组；任何模型的覆盖项 technique 都必须与所引模型 model_form 对应的技术一致（MODEL-COV-TECH），TCOV 也不能跨技术引用别的模型元素。
- **infeasible（模型规则上） vs infeasible_reason vs status="infeasible" vs excluded_reason**：四种「不测/不导出」分得很清：① 判定表规则凑不出条件：在模型 rules[] 上写 infeasible=true 和 infeasible_reason，根本不导出为 TCOV（导出会被 MODEL-INFEAS-EXPORTED 拦下），T 自然不含它；② 已导出的覆盖项物理执行不了（如边界外增量为 0）：在覆盖项清单里保留该 TCOV、写 TCOV 的 infeasible_reason，并在 coverage_map 里把该行 status 写成 "infeasible"、tc_refs 写 []，脚本把它从 T 里扣掉；③ 模型某个元素（如转换 T3）不需单独导成覆盖项（已由别处覆盖）：在模型该元素对象上写 excluded_reason（豁免字段），脚本允许它不被 TCOV 引用并把豁免列出来；④ 普通还没配用例的覆盖项：status 写 "uncovered"（欠测，N<T 会报 COV-NOT-MET，不能当不可行蒙混）。
- **同名不同义的键：kind 与 classes**：kind 在等价类 classes[] 里是有效性（有效/无效），在场景 scenarios[] 里是场景类型（主场景/备选场景）；classes 在等价类模型里是等价类数组、在边界值模型里是有序区间数组。因为二者只出现在不同 model_form 的模型里，脚本按 model_form 分派不会判错。但如果你觉得字段名本身也该区分开（例如场景改用 scenario_kind、边界值区间数组改用 intervals），现在定 T1 时一句话就能改，属于纯命名调整。
- **TCOV 的 variant vs 组合模型的 strength**：variant 本意是覆盖档位标识，但基线样本里 TCOV.variant 全填了空串、档位信息写在组合模型 strength（以及状态转移 strategy.note）里。同一信息两边放容易漏同步。归 T4（覆盖档位与 T 分组口径）统一：要么删掉 TCOV.variant 只从模型/策略读档位，要么强制 TCOV.variant 必填并作为分组依据——本次字典如实标出，不在 T1 私自拍。

### Test Model Specification.json（测试模型）

**模型文件公共字段（models 数组每项都有 + 文件级 model_trace）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| models | 数组[对象] | 全部测试模型清单，一个 TM 元素对应一个测试模型。每个模型顶层只允许公共 6 键（id、english_name、goal、risk_level、strategy、model_form）加该 model_form 声明的结构字段（组合另含可选 base_values）。 | 必填，非空数组；元素 id 须为 TM-数字；顶层未声明字段一律报 MODEL-UNKNOWN-FIELD。 | 脚本查 id 唯一、按 model_form 查字段白名单（MODEL-UNKNOWN-FIELD）与必需键（MODEL-FIELD-MISSING）；子代理审整体模型划分是否合理（S3）。 |
| models[].id | 字符串 | 测试模型编号。 | 必填，格式 TM-数字（如 TM-1），六份文件全局唯一。 | 脚本查格式与查重（ID-FORMAT / ID-DUP）；作为引用目标。 |
| models[].english_name | 字符串 | 英文短名，供派生目录/文件名等机器标识使用。 | 必填，^[a-z][a-z0-9_]*$（全小写、下划线分词）。 | 脚本查正则形制（STRUCT-NAME）；落成与命名工具使用。 |
| models[].goal | 字符串 | 这个模型要达成什么测试目的（一句话说明建模目标）。 | 必填，非空字符串。 | 脚本查非空；子代理审目标与测试依据是否吻合（S3）。 |
| models[].risk_level | 字符串 | 模型对应风险级别标识。 | 基线填「高/中」，非空字符串（取值集合若有白名单需在契约里定，本原型只查非空/保留字段）。 | 子代理结合风险判断模型粒度是否够（S3）。 |
| models[].strategy | 对象 | 测试策略摘要：本模型选了哪些测试技术、策略补充说明。 | 必填对象，含 techniques，可选 note。 | 脚本查 techniques（见下两行）。 |
| models[].strategy.techniques | 数组[字符串] | 声明本模型选用的测试技术名。 | 必填非空数组，每个元素必须在 7 门白名单内（状态转移测试/判定表测试/分类树方法/等价类划分/组合测试/边界值分析/场景测试）。 | 脚本查 7 门白名单（MODEL-TECH-WL）并与 model_form 对应（MODEL-TECH-MATCH）。 |
| models[].strategy.note | 字符串 | 策略补充说明（例如为什么选这个覆盖方法、策略层面的备注），不存模型本体规则。 | 可选字符串（建议字段；本模型有 strategy 对象时它可写空串或不写，本原型基线都写了）。 | 脚本不查它的业务内容（不是模型本体规则）；子代理理解策略意图时参考。 |
| models[].model_form | 字符串 | 模型本体的结构形态标识，决定这条模型对象允许出现哪套结构字段以及怎么校验。 | 必填，7 值白名单：状态转移、判定表、分类树、等价类、组合、边界值、场景。 | 脚本查白名单（MODEL-FORM）与字段白名单（MODEL-UNKNOWN-FIELD）；与 strategy.techniques 对应（MODEL-TECH-MATCH）。 |
| model_trace | 数组[对象] | 「依据 → 模型」追溯表：就是现行 文档模板.md 第八节规定的模型文档末尾那张「依据 → 模型」表改成 JSON 后的键名，回答「这个模型是按哪条依据建出来的」。 | 文件顶层必填数组；每行写 basis（依据出处）与 tm_refs（模型编号）。 | 脚本查 basis 非空、tm_refs 非空且引用的 TM 存在；不按它自动拉模型进审查范围（源码/依据变更连带规则归票 03/04）。 |
| model_trace[].basis | 字符串 | 对应现行表第 1 列「依据的出处」：这段依据在哪里（模板要求写文档名加条目号或段落名）。 | 必填非空字符串（原型示例写成了需求标题，后续字段题收紧格式）。 | 脚本查非空；子代理据此回查测试依据审 S3。 |
| model_trace[].tm_refs | 数组[字符串] | 对应现行表第 2 列「模型编号」：照这段依据建出来的模型编号列表（原型用数组一行挂多个 TM，模板原文是一行一个编号、多行展开，留后续字段题统一）。 | 必填非空数组，元素必须是 models 里存在的 TM id。 | 脚本查非空与引用闭合（REF-DANGLING）。 |
| model_trace[].note | 字符串 | 对应现行表第 3 列「说明」：这个模型取自这段依据的哪一部分、覆盖哪个方面（可顺笔写给人看的来源备注）。 | 字符串，可空串（模板要求说明取自哪部分，是否强制非空留字段题定）。 | 说明性文字，供阅读与语义审参考；不参与脚本自动匹配。 |

**跨 model_form 同名键：classes（等价类与边界值都用这个键名装数组，但里面元素结构不同）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| models[].classes | 数组[对象] | 数组容器名。model_form=等价类 时装等价类列表；model_form=边界值 时装有序取值区间列表。 | 两种 model_form 下都必填非空数组；各自元素结构见对应分表。 | 脚本按所在模型的 model_form 选用对应的内部校验函数。 |
| models[].classes[].id | 字符串 | 元素编号。在等价类模型里是一个等价类的编号；在边界值模型里是一个有序区间的编号。 | 必填非空字符串、同模型内唯一（如 EC-1 或 R-AMT）。 | 脚本查非空与唯一（MODEL-EC-ID / MODEL-BV-RANGE）；边界值的 id 不进 TCOV，TCOV 引用的是 boundaries 的 id。 |

**状态转移专属字段（model_form=状态转移）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| models[].states | 数组[字符串] | 有限状态集合：被测对象所有离散状态的名字。 | 必填非空字符串数组、无重复（如 ["待机","已插卡","已验证","处理中"]）。 | 脚本查非空无重复（MODEL-STATES）；也是判断转换 from/to 合法性的取值域。 |
| models[].transitions | 数组[对象] | 状态转换（转移）列表，每个对象是一条有向转换。 | 必填非空数组。 | 脚本逐条查字段与唯一性；可导出模型元素就是这些转换。 |
| models[].transitions[].id | 字符串 | 转换编号（如 T1、T2），供覆盖项 trace_refs 引用。 | 必填字符串、模型内唯一。 | 脚本查重（MODEL-EID-DUP）与引用闭合（REF-ELEMENT-DANGLING）；TCOV 的 element_ids 写它。 |
| models[].transitions[].from | 字符串 | 起始状态：发生这条转换前所在的状态名。 | 必填，必须是 states 里的一个状态名。 | 脚本查在 states 内（MODEL-STATE-REF）。 |
| models[].transitions[].event | 字符串 | 触发事件：什么事件触发了这次状态转换。 | 必填非空字符串（如 "插卡"）。 | 脚本查非空（MODEL-TRANS-FIELD）；与 from、guard 一起查重。 |
| models[].transitions[].guard | 字符串 | 事件守护条件：事件发生时还必须满足的前提条件，才走这条转换。 | 字符串，无条件可写空串 ""。 | 参与 (from, event, guard) 唯一性判定（MODEL-TRANS-DUP）；条件业务合理性由 S3 审。 |
| models[].transitions[].to | 字符串 | 结束状态：转换完成后进入的状态名。 | 必填，必须是 states 里的一个状态名。 | 脚本查在 states 内（MODEL-STATE-REF）。 |
| models[].transitions[].action | 字符串 | 动作与输出：转换发生时测试项执行的动作或产生的输出。 | 必填非空字符串（如 "读取卡信息"）。 | 脚本查非空（MODEL-TRANS-FIELD）；内容是否符合依据由 S3 审。 |

**判定表专属字段（model_form=判定表）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| models[].condition_stubs | 数组[对象] | 条件桩列表：判定表要考虑的输入条件（原因）定义。 | 必填非空数组，每个含 id、name、values。 | 脚本查桩非空与 id 唯一（MODEL-COND）。 |
| models[].condition_stubs[].id | 字符串 | 条件桩编号（如 C1），对应 rules.conditions 字典里的键。 | 必填字符串、条件桩内唯一。 | 脚本查唯一；核对每条规则 conditions 的键集合是否刚好等于全部条件桩 id（MODEL-RULE-KEYS）。 |
| models[].condition_stubs[].name | 字符串 | 条件名称（给人看的中文名，如 "卡未挂失"）。 | 字符串（建议非空；id 作机械键）。 | 读者/子代理看条件含义（S3）；机械比对用 id。 |
| models[].condition_stubs[].values | 数组[字符串] | 该条件允许取的值域（布尔条件写 ["Y","N"]）。 | 必填非空数组（脚本自动在其上并上合并符 "-" 作为合法条件取值）。 | 脚本据此判规则 conditions 取值是否越域（MODEL-COND-VAL）。 |
| models[].action_stubs | 数组[对象] | 动作桩列表：判定表在条件满足后可能产生的输出动作（结果）定义。 | 必填非空数组，每个含 id、name。 | 脚本查桩非空与 id 唯一（MODEL-COND）。 |
| models[].action_stubs[].id | 字符串 | 动作桩编号（如 A1），对应 rules.actions 字典里的键。 | 必填字符串、动作桩内唯一。 | 脚本查唯一；核对每条规则 actions 的键集合与全部动作桩一致（MODEL-RULE-KEYS）。 |
| models[].action_stubs[].name | 字符串 | 动作名称（中文名，如 "允许出钞"）。 | 字符串。 | 读者/子代理看动作含义（S3）。 |
| models[].rules | 数组[对象] | 判定规则列表，每条规则对应判定表的一列。 | 必填非空数组。 | 脚本逐条做组合与取值校验；其中可行规则（infeasible=false）是可导出模型元素。 |
| models[].rules[].id | 字符串 | 规则编号（如 R1、R4），对应文档里的「规则 N」。 | 必填字符串、模型内唯一。 | 脚本查重（MODEL-EID-DUP）；覆盖项一对一引用它（可行规则）。 |
| models[].rules[].conditions | 对象 | 这条规则下各条件桩的取值表（字典：键=条件桩 id，值=该条件的取值）。 | 必填对象；键集合必须与 condition_stubs 的 id 集合完全相同（不多不少）。 | 脚本查键集合（MODEL-RULE-KEYS）与取值域（MODEL-COND-VAL）。 |
| models[].rules[].conditions.{条件桩id} | 字符串 | 某个具体条件桩在这条规则里的取值（示例："C1":"Y"）。 | 取值须 ∈ 该条件桩 values ∪ {"-"}；"-" 是合并符，表示该条件在这条规则里无关紧要、同时管 Y 和 N。 | 脚本查取值在值域内（MODEL-COND-VAL）；出现 "-" 时要求 merged_note 非空（MODEL-MERGED-NOTE）；组合字典查重（MODEL-RULE-DUP）。 |
| models[].rules[].actions | 对象 | 这条规则下各动作桩的执行结果表（字典：键=动作桩 id，值=Y 或 N）。 | 必填对象；键集合必须与 action_stubs 的 id 集合完全相同。 | 脚本查键集合（MODEL-RULE-KEYS）与动作取值域（MODEL-ACT-VAL）。 |
| models[].rules[].actions.{动作桩id} | 字符串 | 某个具体动作桩在这条规则里是否执行（示例："A1":"Y" 执行，"N" 不执行）。 | 可行规则（infeasible=false）只能写 "Y" 或 "N"；不可行规则（infeasible=true）允许写 "-" 表示无动作。 | 脚本按 infeasible 分别判取值合法性（MODEL-ACT-VAL）。 |
| models[].rules[].infeasible | 布尔值 | 标记这条判定规则是不是「不可行规则」（物理上凑不出这组条件组合）。 | 必填布尔值：true 或 false（对应技术文件里规则栏标 * 的含义，JSON 用显式布尔字段）。 | 脚本查必须为布尔（MODEL-INFEAS-FLAG）；决定动作取值域；true 时不进入可导出元素集合。 |
| models[].rules[].infeasible_reason | 字符串 | 不可行规则的原因：为什么这组条件凑不到一起（注意：不可行覆盖项的 infeasible_reason 在 Test Case Specification.json 里，两处同名不同对象）。 | infeasible=true 时必填非空；infeasible=false 时写空串 ""。 | 脚本查「标 true 就必须非空」（MODEL-INFEAS-REASON）；原因内容成不成立属建模语义（S3 模型层规则原因）。 |
| models[].rules[].merged_note | 字符串 | 合并列说明：本条规则因写了「-」而同时管哪几种具体条件组合。 | 可选字段名，但只要任一条件值为 "-" 就必须非空；没有 "-" 时可写空串或不写。 | 脚本查「含 "-" 则 merged_note 非空」（MODEL-MERGED-NOTE）；说明写得准不准由 S6 语义判据审。 |

**分类树专属字段（model_form=分类树）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| models[].tree | 对象（递归节点） | 分类树根节点（根是被测输入域，下一层是分类，再下一层是类别叶子，可继续递归子分类）。节点结构固定为 {id, label, children}：id=节点编号（字符串，全树唯一）；label=分类或类别名称（字符串，同一父节点下不重复）；children=子节点数组（叶节点写 []）。 | 必填对象，含非空 children；叶节点 children 为 []。基线 JSON 里 tree 下出现的所有 id/label/children 都属于这一递归结构。 | 脚本递归查 id 非空唯一、label 非空（MODEL-TREE-ID）、同一父节点下子节点 label 不重复（MODEL-TREE-DUP）、有叶子（MODEL-TREE-EMPTY）；叶节点（带 id/label 的对象）是可导出模型元素，TCOV 的 element_ids 引叶子 id。 |

**等价类专属字段（model_form=等价类；数组名 classes 与 classes[].id 见上方「同名键」表）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| models[].classes[].stage | 字符串 | 处理环节：这个等价类属于测试项的输入、内部处理还是输出环节。 | 必填，三值之一："输入处理"、"内部处理"、"输出处理"。 | 脚本查三值枚举（MODEL-EC-STAGE）。 |
| models[].classes[].group | 字符串 | 所属分组名：该等价类属于哪个输入/输出参数（如 "取款金额"）。 | 必填非空字符串。 | 脚本查非空（MODEL-EC-COND）；分组归类合理性由 S3 审。 |
| models[].classes[].kind | 字符串 | 等价类有效性：这个等价类代表合法输入还是非法输入。 | 必填，二值："有效" 或 "无效"。 | 脚本查二值（MODEL-EC-KIND）。注意与场景 scenarios[].kind 同名不同义，见易混表。 |
| models[].classes[].condition | 字符串 | 等价类取值条件：满足什么条件的输入落在这个等价类里。 | 必填非空字符串（如 "0 < 金额 ≤ 50000"）。 | 脚本查非空（MODEL-EC-COND）；条件边界与互斥穷尽的业务合理性由 S3 审。等价类与 TCOV 一对一引用其 id。 |

**组合专属字段（model_form=组合）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| models[].strength | 字符串 | 组合测试覆盖档位（本模型选哪种组合强度）。 | 必填，四值之一："完全组合"、"成对测试"、"单一选择"、"基本选择"。 | 脚本查四值（MODEL-CT-STRENGTH）；与 base_values 联动。 |
| models[].parameters | 数组[对象] | 参数取值表（P-V 对来源）：列出参与组合的每个参数（P）及其可选值（V）。 | 必填非空数组，每个含 id、name、values。 | 脚本查非空与唯一（MODEL-CT-PARAM）；脚本把每个参数的每个值展开成一个可导出模型元素 P-V 对。 |
| models[].parameters[].id | 字符串 | 参数编号（如 P1、P2），内部标识用。 | 必填字符串、参数间唯一。 | 脚本查唯一（MODEL-CT-PARAM）。 |
| models[].parameters[].name | 字符串 | 参数名称（如 "渠道"、"卡种"），同时用于拼 P-V 对元素 id。 | 必填字符串、参数间 name 唯一（脚本要求唯一以让「参数名=值」作为无歧义元素 id）。 | 脚本查 name 唯一（MODEL-CT-PARAM）；TCOV 的 element_ids 引形如 "渠道=本行" 的元素 id。 |
| models[].parameters[].values | 数组[字符串] | 该参数的候选取值列表（值域有限且可控）。 | 必填非空数组、值不重复。 | 脚本查非空无重复（MODEL-CT-PARAM）。 |
| models[].constraints | 数组[对象] | 参数取值之间的约束列表（哪些参数值不能凑在一起）；无约束写空数组 []。 | 数组（本模型必填该键，无约束时为 []），每项含 id、forbid、reason。 | 脚本查结构（MODEL-CT-CON）并用 forbid 判定覆盖项组合是否违禁。 |
| models[].constraints[].id | 字符串 | 约束编号（如 CON-1）。 | 必填非空字符串、约束间唯一。 | 脚本查非空唯一（MODEL-CT-CON）。 |
| models[].constraints[].forbid | 对象 | 禁止的参数取值组合（字典：键=参数 name，值=该参数的一个 value）。只要一条覆盖项组合包含了这里列的全部键值对，就命中禁止约束。 | 非空对象；每个键必须是已声明的 parameters[].name，每个值必须在对应参数的 values 里。 | 脚本查 forbid 合法性（MODEL-CT-CON）；查每条 TCOV 组合若命中 forbid 就必须 status=infeasible 且有原因，否则报 MODEL-COMB-CONSTRAINT。 |
| models[].constraints[].reason | 字符串 | 这条约束存在的原因（如 "跨行通道暂不受理信用卡取现"）。 | 必填非空字符串。 | 脚本查非空（MODEL-CT-CON）；理由真不真由 S3/S1 语义判据审。 |

**边界值专属字段（model_form=边界值；数组名 classes 与 classes[].id 见上方「同名键」表）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| models[].boundary_method | 字符串 | 边界值识别方法：用二值还是三值边界（注意这不是覆盖档位，方法定了每边界出几个点）。 | 必填，二值之一："二值边界" 或 "三值边界"。 | 脚本查二值枚举（MODEL-BV-METHOD）。 |
| models[].classes[].name | 字符串 | 有序区间的名称（如 "单笔取款金额（元）"）。 | 字符串（描述该区间对应哪个输入量）。 | 读者与子代理识别区间含义（S3）。 |
| models[].classes[].min | 数值（整数或小数） | 有序区间的下边界值。 | 必填数值，且 min ≤ max。 | 脚本查数值类型与 min<=max（MODEL-BV-RANGE），并作为 lower 边界的标准 value。 |
| models[].classes[].max | 数值（整数或小数） | 有序区间的上边界值。 | 必填数值，且 min ≤ max。 | 脚本查数值类型与范围（MODEL-BV-RANGE），并作为 upper 边界的标准 value。 |
| models[].classes[].step | 数值（整数或小数） | 最小增量步长（边界外一个增量距离的值 = 边界值 ± step）。 | 必填数值且 > 0。 | 脚本查 step>0（MODEL-BV-RANGE）；算「边界外值」时用它（单步语义审可读）。 |
| models[].boundaries | 数组[对象] | 边界列表：每个需要测试的边界（区间的下边界或上边界）一条记录。 | 必填非空数组，每项含 id、class_id、side、value。 | 脚本逐条查归属与数值（见下四行）；boundaries 就是可导出模型元素（TCOV 的 element_ids 引它）。 |
| models[].boundaries[].id | 字符串 | 边界编号（如 B-MIN、B-MAX），供覆盖项引用。 | 必填字符串、模型内唯一。 | 脚本查非空唯一（MODEL-BV-ID）与 TCOV 引用闭合。 |
| models[].boundaries[].class_id | 字符串 | 该边界属于哪个区间（引用 models[].classes[].id）。 | 必填，值必须是 classes 里存在的区间 id。 | 脚本查引用存在（MODEL-BV-REF）。 |
| models[].boundaries[].side | 字符串 | 该边界是区间的下边界还是上边界。 | 必填，二值："lower"（下边界）或 "upper"（上边界）。 | 脚本查二值（MODEL-BV-SIDE）并据此选 min 或 max 核对 value。 |
| models[].boundaries[].value | 数值 | 边界上的具体数值（必须与所属区间的 min 或 max 一致）。 | 必填数值；side=lower 时必须等于区间 min，side=upper 时必须等于区间 max。 | 脚本查数值相等（MODEL-BV-VALUE），防止边界标签和区间数值写歪。 |

**场景专属字段（model_form=场景）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| models[].actors | 数组[对象] | 参与者列表：与测试项发生交互的角色（用户 U、ATM 系统 S、外部系统等）。 | 必填非空数组，每项含 id、name。 | 脚本查非空、id 非空唯一（MODEL-SC-ACTOR）。 |
| models[].actors[].id | 字符串 | 参与者代号（如 "U" 用户、"S" 系统），被 steps[].actor 引用。 | 必填字符串、唯一。 | 脚本查唯一并作为 actor 合法取值域。 |
| models[].actors[].name | 字符串 | 参与者名称说明（如 "用户"、"ATM 系统"）。 | 字符串。 | 读者与子代理理解角色含义（S3）。 |
| models[].steps | 数组[对象] | 交互动作库：模型中所有可引用的动作步骤定义（每个动作带唯一 id 和发出者）。 | 必填非空数组，每项含 id、actor、action。 | 脚本查非空、id 唯一（MODEL-SC-STEP）。 |
| models[].steps[].id | 字符串 | 动作编号（如 U1、S1、S4），供场景 step_ids 引用。 | 必填字符串、全模型 steps 内唯一。 | 脚本查唯一并作为场景 step_ids 的合法取值域（MODEL-SC-STEP）。 |
| models[].steps[].actor | 字符串 | 动作发出者：这个动作是用户做的还是系统做的。 | 必填，必须是 actors[].id 里的一个值。 | 脚本查在 actors 内（MODEL-SC-ACTOR）。 |
| models[].steps[].action | 字符串 | 动作内容描述（如 "输入密码"、"提示密码错误并退卡"）。 | 必填非空字符串。 | 脚本查非空（MODEL-SC-STEP）；动作描述准确性由 S3 审。 |
| models[].scenarios | 数组[对象] | 场景列表：由动作 id 组成的一条条主场景或备选场景序列，每个场景是可导出模型元素。 | 必填非空数组，每项含 id、kind、title、step_ids。 | 脚本逐场景校验；TCOV 的 element_ids 引 scenarios[].id。 |
| models[].scenarios[].id | 字符串 | 场景编号（如 SC-1、SC-2），供覆盖项引用。 | 必填字符串、场景间唯一。 | 脚本查非空唯一（MODEL-SC-ID）与引用闭合。 |
| models[].scenarios[].kind | 字符串 | 场景类型：主场景（典型流程）还是备选场景（分支/异常/错误处理）。 | 必填，二值："主场景" 或 "备选场景"；全模型至少要有一个主场景。 | 脚本查二值与至少一个主场景（MODEL-SC-MAIN）。注意与等价类 classes[].kind 同名不同义。 |
| models[].scenarios[].title | 字符串 | 场景标题（一句话概括这条场景干什么，如 "正常取款主流程"）。 | 必填非空字符串。 | 脚本查非空（MODEL-SC-STEP）。 |
| models[].scenarios[].step_ids | 数组[字符串] | 组成这条场景的交互序列：按先后顺序列出 steps 里的动作 id。 | 必填非空字符串数组，每个元素必须在 steps[].id 里。 | 脚本查非空与 id 闭合（MODEL-SC-STEP）；序列顺序在业务上对不对由 S3 审。 |

**豁免与条件字段（excluded_reason、base_values，来自 B2b 与 D18b 真实文档扫描）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| models[].<可导出元素>.excluded_reason | 字符串 | 「本模型元素不导出为覆盖项」的豁免理由。挂在 transitions[] / 分类树叶子 / boundaries[] / scenarios[] 等元素对象上（判定表可行规则与等价类不允许用它豁免一对一）。本行由 B2b 场景真实文档里的 models[].transitions[].excluded_reason 归一扫描而来。 | 可选；元素没被任何 TCOV 引用时必须写非空（否则报 MODEL-EXPORT-GAP 退 1）。 | 脚本查非空并在报告末尾单列豁免清单；理由是否成立由语义判据 S2 审。 |
| models[].base_values | 对象 | 组合「基本选择」档位的基本值表（键=参数 name，值=基本取值），例如 {"渠道":"本行","卡种":"借记卡"}。本行来自 D18b 场景真实文档扫描。 | 可选键；仅当 strength="基本选择" 时必填，且每个参数都要配 ∈ values 的合法基本值。 | 脚本查基本选择档位必填且值合法（MODEL-CT-BASE）。 |

### Test Case Specification.json（测试用例：覆盖项 / 用例 / 对应表）

**Test Case Specification.json — 覆盖项（coverage_items）与追溯**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| coverage_items | 数组[对象] | 测试覆盖项清单：每条覆盖项是某项技术从模型导出的一个待覆盖点。 | 必填数组（按覆盖率口径非空）。 | 脚本查元素 id、字段与对应表；清单长度扣不可行即 T。 |
| coverage_items[].id | 字符串 | 覆盖项编号（如 TCOV-1），对应表用它关联用例。 | 必填，格式 TCOV-数字、全局唯一。 | 脚本查唯一与对应表闭合（COV-MAP-DANGLING 等）。 |
| coverage_items[].english_name | 字符串 | 覆盖项英文短名（供命名派生等）。 | 字符串（建议按 ^[a-z][a-z0-9_]*$；本原型对 TCOV 未强制 english_name 正则，与 TC/TM 一致可后续统一）。 | 命名派生使用。 |
| coverage_items[].description | 字符串 | 覆盖项描述：这条覆盖项具体要覆盖什么（如规则内容、类别组合、边界点值）。不可行覆盖项的描述里也可带说明。 | 必填非空字符串。 | 脚本查非空（STRUCT-MISSING）；子代理读它理解覆盖意图（S4/S6）。 |
| coverage_items[].risk_level | 字符串 | 覆盖项风险级别。 | 基线填「高/中」字符串（本原型未强制非空，与 TM 对齐可在契约定必填）。 | 子代理参考风险审优先级与粒度（S3）。 |
| coverage_items[].technique | 字符串 | 本条覆盖项按哪门测试技术导出（决定覆盖率 T 按哪门技术分组统计）。 | 必填，7 门白名单之一；必须与所引模型 model_form 对应的技术一致。 | 脚本查 7 门白名单（COV-TECH-WL）与模型技术一致（MODEL-COV-TECH）。 |
| coverage_items[].variant | 字符串 | 覆盖档位名（为区分不同覆盖档位预留的字段，如 0-switch、成对测试）。 | 字符串；无档位技术或不分档统计时留空串 ""。基线里统一写了空串（档位实际写在模型 strength 或 strategy 里）——档位究竟写哪一处归 T4 定，避免两处维护。 | 脚本本版只透传/分组预留（本原型 cov_summary 按 technique 分组，未按 variant 再拆组）。 |
| coverage_items[].trace_refs | 数组[对象] | 模型追溯引用：本条覆盖项来自哪个模型的哪几个元素。每条结构 {tm_ref, element_ids}。 | 必填非空数组。 | 脚本查非空（STRUCT-MISSING）、引用闭合与导出对账。 |
| coverage_items[].trace_refs[].tm_ref | 字符串 | 被引用的模型编号（对应 Test Model Specification.json 里的 TM id）。 | 必填，必须是存在的 TM id。 | 脚本查模型存在（REF-DANGLING）。 |
| coverage_items[].trace_refs[].element_ids | 数组[字符串] | 被引用的模型元素编号列表：转换 id / 规则 id / 叶子类别 id / 等价类 id / P-V 对 id（如 "渠道=本行"）/ 边界 id / 场景 id。 | 必填非空数组，每个 id 在该模型可导出元素里；判定表/等价类只能写 1 个（一对一）；分类树/组合可写多个表示组合。 | 脚本查元素存在（REF-ELEMENT-DANGLING）、不可行规则禁引（MODEL-INFEAS-EXPORTED）、一对一基数（MODEL-COV-CARDINALITY）、组合约束（MODEL-COMB-*）。 |
| coverage_items[].infeasible_reason | 字符串 | 覆盖项不可行原因：这条已导出的覆盖项为什么执行不了（用于「不可行留在清单里扣 T」的技术，如边界值/组合约束）。判定表不可行规则不在清单里，不写这里。 | 字符串，可空串；非空时必须与对应表 status=infeasible 联动。 | 脚本查它与 status 一致、status=infeasible 时非空（INFEAS-*）并从 T 扣除；理由真伪由 S1 审。 |

**Test Case Specification.json — 测试用例（cases 与 common_preconditions）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| cases | 数组[对象] | 测试用例清单（TC 条目）。 | 必填数组。 | 脚本查字段、引用、对应表与规程排入。 |
| common_preconditions | 字符串 | 全部用例共享的公共前置条件（可抽出来不逐条重复写）。 | 字符串（基线非空）。 | 供阅读与执行落成参考；本原型只查是字符串。 |
| cases[].id | 字符串 | 用例编号（如 TC-1）。 | 必填，格式 TC-数字、全局唯一。 | 脚本查唯一与引用闭合。 |
| cases[].english_name | 字符串 | 用例英文短名，用于派生测试目录名。 | 必填，^[a-z][a-z0-9_]*$。 | 脚本查正则（STRUCT-NAME）；编号/派生目录用。 |
| cases[].goal | 字符串 | 测试目标：这条用例验证什么。 | 必填非空字符串。 | 脚本查非空；子代理审目标与覆盖项匹配（S4）。 |
| cases[].risk_level | 字符串 | 用例风险级别。 | 字符串（基线「高/中」）。 | 参考信息。 |
| cases[].preconditions | 字符串 | 该用例自己的前置条件（执行前必须满足的状态）。 | 字符串（基线非空；若写了 ENV-数字 或 TC-数字，对应引用数组必须也写它）。 | 脚本查 REF-BODY（正文写了编号就要进 env_refs / pre_tc_refs）。 |
| cases[].input | 字符串 | 输入数据与操作描述（给什么输入、做什么操作）。 | 必填非空字符串；写了 DATA-数字 时 data_refs 必须包含。 | 脚本查非空与 REF-BODY（DATA 编号对齐）；输入是否真能触发覆盖项由 S4 审。 |
| cases[].expected | 字符串 | 预期结果：执行后应观察到什么才算通过。 | 必填非空字符串。 | 脚本只查非空；预期与测试依据一致、能否判出覆盖项对错由 S4 语义判据审。 |
| cases[].assertion_layer | 字符串 | 断言层（判定结果靠哪一层信息）：看最终输出就能判，还是必须读执行过程。 | 必填，二值："落在输出上" 或 "要读执行过程"。 | 脚本查二值（STRUCT-LAYER），并与排入它的规程 executor 配对（REF-EXEC-LAYER）。 |
| cases[].data_refs | 数组[字符串] | 本用例用到的测试数据编号列表（引用 DATA 文件里的 DATA id）。 | 数组（可空）；每个元素须存在于 DATA 清单，正文写了的 DATA 编号也须在此。 | 脚本查引用闭合（REF-DANGLING）与正文一致（REF-BODY）。 |
| cases[].env_refs | 数组[字符串] | 本用例依赖的环境编号列表（引用 ENV 文件里的 ENV id）。 | 数组（可空）；元素须存在于 ENV 清单，前置条件写了的 ENV 编号须在此。 | 脚本查引用闭合与 REF-BODY。 |
| cases[].pre_tc_refs | 数组[字符串] | 前置用例编号列表：执行本用例前必须先跑过哪些 TC。 | 数组（可空）；元素须为存在的 TC id，前置条件写了的 TC 编号须在此。 | 脚本查引用闭合（含不查重自己——本原型查存在性）与 REF-BODY。 |

**Test Case Specification.json — 覆盖项↔用例对应表（coverage_map）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| coverage_map | 数组[对象] | 覆盖项与用例的对应关系清单（每条覆盖项一行，明确它是 covered、infeasible 还是 uncovered）。 | 必填数组；每个 TCOV 恰好一行（不多不少）。 | 脚本查每 TCOV 有且仅有一行（COV-MAP-DUP / COV-MAP-MISSING / COV-MAP-DANGLING）。 |
| coverage_map[].tcov | 字符串 | 这一行对应哪条覆盖项。 | 必填，存在的 TCOV id。 | 脚本查存在且不重复。 |
| coverage_map[].status | 字符串 | 覆盖结清状态：已被用例覆盖 / 不可行结清 / 尚未覆盖。 | 必填，三值："covered"、"infeasible"、"uncovered"。 | 脚本查三值（INFEAS-STATUS）及与 tc_refs、infeasible_reason 联动（INFEAS-TC / INFEAS-REASON / COV-EMPTY-REFS / INFEAS-MISMATCH）。 |
| coverage_map[].tc_refs | 数组[字符串] | 覆盖这条覆盖项的用例编号列表。status=infeasible 时写空数组；covered 时至少一个 TC。 | 数组；引用已存在的 TC id；每个 TC 至少要出现在某一行的 tc_refs 里（不允许孤儿 TC）。 | 脚本查引用闭合、TC 被使用（COV-ORPHAN-TC）、status=covered 时用于算 N。 |

### Test Procedure Specification.json（测试规程与批次）

**Test Procedure Specification.json（测试规程与批次）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| procedures | 数组[对象] | 测试规程列表：规定用例按什么顺序、由谁（执行器）执行、何时停。 | 必填非空数组。 | 脚本查字段、引用与执行器配对。 |
| procedures[].id | 字符串 | 规程编号（如 TP-1）。 | 必填，TP-数字、唯一。 | 脚本查唯一与引用闭合。 |
| procedures[].english_name | 字符串 | 规程英文短名。 | 字符串。 | 命名参考。 |
| procedures[].goal | 字符串 | 规程目的（这批规程要达成什么）。 | 字符串。 | 阅读参考。 |
| procedures[].risk_level | 字符串 | 规程风险级别。 | 字符串。 | 参考信息。 |
| procedures[].executor | 字符串 | 规程执行器：这批用例由脚本、控制器还是子代理跑。 | 必填，三值："脚本"、"控制器"、"子代理"。 | 脚本查枚举（STRUCT-EXEC）并与 ordered_tc_refs 里 TC 的 assertion_layer 配对：脚本↔落在输出上；控制器/子代理↔要读执行过程（REF-EXEC-LAYER）。 |
| procedures[].change_scope | 字符串 | 执行对环境的改动范围：只读还是会在环境里写状态。 | 必填，二值："只读" 或 "会写"。 | 脚本查二值（STRUCT-EXEC）。 |
| procedures[].startup | 字符串 | 启动规程：执行这批用例前如何启动/准备环境。 | 必填非空字符串。 | 脚本查非空（STRUCT-MISSING）。 |
| procedures[].ordered_tc_refs | 数组[字符串] | 有序用例列表：本规程按什么顺序执行哪些 TC。 | 必填非空数组，每个必须是存在的 TC id；每条 TC 至少排进一个规程。 | 脚本查非空、引用闭合、执行器层配对、无漏排 TC（REF-TP-MISSING）。 |
| procedures[].relation | 字符串 | 与其它规程的先后/依赖关系说明（如 "先于 TP-2"）。 | 字符串。 | 供调度阅读；业务顺序合理性由子代理审。 |
| procedures[].stop_condition | 字符串 | 停止条件：出现什么情况就中止本规程。 | 必填非空字符串。 | 脚本查非空（STRUCT-MISSING）。 |
| procedures[].env_refs | 数组[字符串] | 本规程依赖的环境编号列表。 | 数组，引用存在的 ENV id。 | 脚本查引用闭合。 |
| procedures[].data_refs | 数组[字符串] | 本规程准备/使用的测试数据编号列表。 | 数组，引用存在的 DATA id。 | 脚本查引用闭合。 |
| procedures[].tp_refs | 数组[字符串] | 本规程关联的其它规程编号（如先后衔接的 TP）。 | 数组，引用存在的 TP id。 | 脚本查引用闭合。 |
| batches | 数组[对象] | 批次清单：把规程落成到评测/测试目录时的分批安排（每批对应哪个规程、落到哪）。 | 数组，每项含 batch、tp_ref、target、note。 | 本原型只登记结构，未做批次-规程强一致检查（如需机械判可在契约里定）。 |
| batches[].batch | 字符串 | 批次名称（如 "脚本批"）。 | 字符串。 | 阅读参考。 |
| batches[].tp_ref | 字符串 | 该批次执行的规程编号。 | 字符串（指向 TP id）。 | 读者/落地方案用。 |
| batches[].target | 字符串 | 该批次产物/测试落点目录（如 tests/ 或 cases/）。 | 字符串。 | 落地方案参考。 |
| batches[].note | 字符串 | 批次补充说明。 | 字符串。 | 阅读参考。 |

### Test Data Requirements.json（测试数据要求）

**Test Data Requirements.json（测试数据要求）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| data_items | 数组[对象] | 测试数据条目清单（各 TC 和 TP 用 data_refs 引用它）。 | 必填数组。 | 脚本查 id 唯一、字段非空与引用闭合。 |
| data_items[].id | 字符串 | 数据编号（如 DATA-1）。 | 必填，DATA-数字、全局唯一。 | 脚本查唯一与引用闭合。 |
| data_items[].english_name | 字符串 | 数据英文短名。 | 必填非空字符串（英文命名建议同形制）。 | 命名与引用可读性。 |
| data_items[].description | 字符串 | 这条测试数据是什么、要满足什么要求（账号状态、数值等描述）。 | 必填非空字符串。 | 脚本查非空（STRUCT-MISSING）；数据是否满足用例需求由 S4 审。 |
| data_items[].reset_requirement | 字符串 | 数据复位要求：用例之间怎么恢复这条数据（如 "用例间恢复余额"）。 | 必填非空字符串（无需复位可写 "无需"）。 | 脚本查非空（STRUCT-MISSING）。 |

### Test Environment Requirements.json（测试环境要求）

**Test Environment Requirements.json（测试环境要求）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| environment_items | 数组[对象] | 测试环境条目清单（TC 和 TP 用 env_refs 引用）。 | 必填数组。 | 脚本查 id 唯一、字段非空与引用闭合。 |
| environment_items[].id | 字符串 | 环境编号（如 ENV-1）。 | 必填，ENV-数字、全局唯一。 | 脚本查唯一与引用闭合。 |
| environment_items[].english_name | 字符串 | 环境英文短名。 | 必填非空字符串。 | 命名参考。 |
| environment_items[].item_name | 字符串 | 环境项名称（如 "ATM 模拟器环境"）。 | 必填非空字符串。 | 脚本查非空（STRUCT-MISSING）。 |
| environment_items[].description | 字符串 | 环境配置要求描述（版本、依赖、可达性等）。 | 必填非空字符串。 | 脚本查非空；环境要求是否够用由子代理审。 |

### Decision Basis.json（决策依据）

**Decision Basis.json（决策依据：用户决策块 + 模型决策块）**

| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |
|---|---|---|---|---|
| user_decisions | 数组[对象] | 用户决策块：来源是「用户给的」的决策放这里。 | 数组，每项含下列 id/step/decision/alternatives/rationale/source 六字段。 | 脚本查每项 source 必须为「用户给的」（DEC-BLOCK）。 |
| model_decisions | 数组[对象] | 模型决策块：来源不是用户给的（技能定的、从测试项推的）决策放这里。旧条只增不改保护的就是这一块。 | 数组，字段结构同 user_decisions。 | 脚本查每项 source 不能是「用户给的」（DEC-BLOCK）；--base 时比对这块旧条五栏（DEC-MOD / DEC-DEL）。 |
| user_decisions[].id | 字符串 | [用户决策] 决策记录编号（如 DEC-1）。 | 必填，DEC-数字、全局唯一；两块合起来编号须从 1 起连续不断号。 | 脚本查全局唯一与连号（DEC-GAP）。 |
| user_decisions[].step | 字符串 | [用户决策] 决策发生在第几步。 | 必填，形如 "第 0 步" 到 "第 6 步"。 | 脚本查格式正则（STRUCT-DEC-STEP）。 |
| user_decisions[].decision | 字符串 | [用户决策] 决定了什么（一句话写清结论）。 | 必填非空字符串。 | 脚本查非空；--base 时属于被保护的五栏之一，旧条改动报 DEC-MOD。 |
| user_decisions[].alternatives | 字符串 | [用户决策] 考虑过的其他做法/备选方案（写「考虑过的其他做法」，不写空话）。 | 必填非空字符串。 | 脚本查非空；--base 五栏比对之一（DEC-MOD）。 |
| user_decisions[].rationale | 字符串 | [用户决策] 依据：为什么这么定。 | 必填非空字符串。 | 脚本查非空；--base 五栏比对之一（DEC-MOD）。 |
| user_decisions[].source | 字符串 | [用户决策] 这条决策依据的来源类别（也是划分两块的依据）。 | 必填三值："用户给的"、"从测试项推的"、"技能定的"。 | 脚本查三值（DEC-SOURCE）与分块一致（DEC-BLOCK）；--base 五栏比对之一。 |
| model_decisions[].id | 字符串 | [模型决策] 决策记录编号（如 DEC-1）。 | 必填，DEC-数字、全局唯一；两块合起来编号须从 1 起连续不断号。 | 脚本查全局唯一与连号（DEC-GAP）。 |
| model_decisions[].step | 字符串 | [模型决策] 决策发生在第几步。 | 必填，形如 "第 0 步" 到 "第 6 步"。 | 脚本查格式正则（STRUCT-DEC-STEP）。 |
| model_decisions[].decision | 字符串 | [模型决策] 决定了什么（一句话写清结论）。 | 必填非空字符串。 | 脚本查非空；--base 时属于被保护的五栏之一，旧条改动报 DEC-MOD。 |
| model_decisions[].alternatives | 字符串 | [模型决策] 考虑过的其他做法/备选方案（写「考虑过的其他做法」，不写空话）。 | 必填非空字符串。 | 脚本查非空；--base 五栏比对之一（DEC-MOD）。 |
| model_decisions[].rationale | 字符串 | [模型决策] 依据：为什么这么定。 | 必填非空字符串。 | 脚本查非空；--base 五栏比对之一（DEC-MOD）。 |
| model_decisions[].source | 字符串 | [模型决策] 这条决策依据的来源类别（也是划分两块的依据）。 | 必填三值："用户给的"、"从测试项推的"、"技能定的"。 | 脚本查三值（DEC-SOURCE）与分块一致（DEC-BLOCK）；--base 五栏比对之一。 |

## 1. 7 门结构规格与实跑状态（全部已接入并实跑）
| 技术 | model_form | 字段 | 机械校验 | 覆盖项规则 | 实跑 |
|---|---|---|---|---|---|
|状态转移测试|状态转移|states[]；transitions[{id, from, event, guard, to, action, excluded_reason?}]|states 非空无重复；from/to ∈ states；event/action 非空；同一 (from, event, guard) 不重复|transitions 里的转换；每个转换至少被一条覆盖项引用或有 excluded_reason|D1、D2（另 B1 基线通过）|
|判定表测试|判定表|condition_stubs[{id,name,values}]；action_stubs[{id,name}]；rules[{id, conditions{桩id:Y/N/-}, actions{桩id:Y/N}, infeasible, infeasible_reason, merged_note}]|桩 id 唯一 values 非空；条件/动作键集合与桩一致；条件值 ∈ values∪{-}；infeasible 布尔；可行规则动作只能 Y/N、不可行规则可 Y/N/-；条件组合字典不重复；不可行规则原因非空；含「-」合并列时 merged_note 非空|仅可行规则可导出（不可行规则禁止导出为 TCOV：MODEL-INFEAS-EXPORTED）；可行规则与覆盖项一对一|D3、D4、D5、D6、D7（另 B1 基线含合并列 R2 与不可行规则 R4）|
|分类树方法|分类树|tree（递归 {id, label, children[]}，叶节点 children 为空）|树非空有叶子；节点 id 全树唯一非空、label 非空；同一父节点下子节点 label 不重复|叶子类别（类别本身）；组合覆盖项在 trace_refs 一次写多个叶子 id；通用导出对账|D8（另 B1 4 条组合覆盖 5 个叶子）|
|等价类划分|等价类|classes[{id, stage, group, kind, condition, excluded_reason?}]（stage ∈ 输入/内部/输出处理；kind ∈ 有效/无效）|classes 非空 id 唯一；kind ∈ {有效, 无效}；stage ∈ {输入处理, 内部处理, 输出处理}；group/condition 非空|每个等价类元素；等价类与覆盖项一对一（不允许用 excluded_reason 豁免一对一）|D9、D10（另 B1 基线通过）|
|组合测试|组合|strength（四档）；parameters[{id, name, values[]}]；base_values{参数名:基本值}（基本选择档位必填）；constraints[{id, forbid{参数名:取值}, reason}]|strength 四值；参数 id 与 name 唯一、values 非空无重复；基本选择档位 base_values 配齐合法值；约束 id 唯一、forbid 键值都在参数表、reason 非空|可导出元素由脚本展开为全部 P-V 对（id 形如「渠道=本行」）；一条 TCOV 的 element_ids 即一个组合的 P-V 对列表。机械查：同一参数不取两值、命中 forbid 禁止组合必须标 infeasible+原因；每个 P-V 对被引用|D11、D12a、D12b（另 B1 4 条完全组合）|
|边界值分析|边界值|boundary_method（二值边界/三值边界）；classes[{id, name, min, max, step}]；boundaries[{id, class_id, side, value}]|方法 ∈ 二值/三值；区间 min<=max、step>0；boundaries id 唯一；class_id 在区间里；side ∈ lower/upper；value 等于区间 min 或 max|boundaries 边界元素；不可行的边界值覆盖项留在覆盖项清单里 status=infeasible + 原因，脚本从 T 扣掉|D13、D14、D17、E1（另 B1 含 TM-6、TM-8 共 6 条边界覆盖项，1 条不可行扣 T，T=5）|
|场景测试|场景|actors[{id, name}]；steps[{id, actor, action}]；scenarios[{id, kind, title, step_ids[]}]（kind ∈ 主场景/备选场景）|actors/steps/scenarios 非空 id 唯一；step.actor ∈ actors、action 非空；场景 kind 二值且至少一个主场景；title、step_ids 非空且引用的动作 id 都存在|scenarios 场景（主场景与备选场景）；每个场景至少被一条 TCOV 引用|D15、D16（另 B1 主/备场景各 1）|

未做全空间枚举与后续 T4 边界说明（同 HTML 第 1 节黄框）：组合成对/单一选择档的全空间覆盖项充分性、状态转移全状态/全转移/N-switch 档引用方式留后续子问题，若定进契约同样归脚本做；7 门之外新技术先扩白名单+schema+脚本规则再进文档（C4 已验证拦截）。

## 2. 8 个模型的真实 JSON

### TM-1
```json
{
  "id": "TM-1",
  "english_name": "atm_session_state",
  "goal": "覆盖 ATM 会话的状态与转换",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "状态转移测试"
    ],
    "note": "按转换覆盖导出"
  },
  "model_form": "状态转移",
  "states": [
    "待机",
    "已插卡",
    "已验证",
    "处理中"
  ],
  "transitions": [
    {
      "id": "T1",
      "from": "待机",
      "event": "插卡",
      "guard": "",
      "to": "已插卡",
      "action": "读取卡信息"
    },
    {
      "id": "T2",
      "from": "已插卡",
      "event": "输入密码",
      "guard": "卡有效",
      "to": "已验证",
      "action": "显示菜单"
    },
    {
      "id": "T3",
      "from": "已验证",
      "event": "超时",
      "guard": "超过 60 秒未操作",
      "to": "待机",
      "action": "退卡并提示超时"
    },
    {
      "id": "T4",
      "from": "已验证",
      "event": "确认取款",
      "guard": "金额不超过可用余额",
      "to": "处理中",
      "action": "扣款并吐钞"
    },
    {
      "id": "T5",
      "from": "处理中",
      "event": "出钞完成",
      "guard": "",
      "to": "待机",
      "action": "退卡"
    }
  ]
}
```

### TM-2
```json
{
  "id": "TM-2",
  "english_name": "card_and_limit_rules",
  "goal": "覆盖卡状态与单笔限额的条件动作规则",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "判定表测试"
    ],
    "note": "可行规则一对一导出覆盖项；不可行规则只标在模型里"
  },
  "model_form": "判定表",
  "condition_stubs": [
    {
      "id": "C1",
      "name": "卡未挂失",
      "values": [
        "Y",
        "N"
      ]
    },
    {
      "id": "C2",
      "name": "卡已挂失",
      "values": [
        "Y",
        "N"
      ]
    },
    {
      "id": "C3",
      "name": "单笔金额未超限额",
      "values": [
        "Y",
        "N"
      ]
    }
  ],
  "action_stubs": [
    {
      "id": "A1",
      "name": "允许出钞"
    },
    {
      "id": "A2",
      "name": "拒绝交易并提示原因"
    }
  ],
  "rules": [
    {
      "id": "R1",
      "conditions": {
        "C1": "Y",
        "C2": "N",
        "C3": "Y"
      },
      "actions": {
        "A1": "Y",
        "A2": "N"
      },
      "infeasible": false,
      "infeasible_reason": "",
      "merged_note": ""
    },
    {
      "id": "R2",
      "conditions": {
        "C1": "N",
        "C2": "Y",
        "C3": "-"
      },
      "actions": {
        "A1": "N",
        "A2": "Y"
      },
      "infeasible": false,
      "infeasible_reason": "",
      "merged_note": "C3 写合并符「-」：卡已挂失时不论单笔金额是否超限额都拒绝，本条同时管 C3=Y 与 C3=N 两种组合"
    },
    {
      "id": "R3",
      "conditions": {
        "C1": "Y",
        "C2": "N",
        "C3": "N"
      },
      "actions": {
        "A1": "N",
        "A2": "Y"
      },
      "infeasible": false,
      "infeasible_reason": "",
      "merged_note": ""
    },
    {
      "id": "R4",
      "conditions": {
        "C1": "Y",
        "C2": "Y",
        "C3": "N"
      },
      "actions": {
        "A1": "-",
        "A2": "-"
      },
      "infeasible": true,
      "infeasible_reason": "同一张卡在同一时刻不可能既未挂失又已挂失，条件组合物理不可构造",
      "merged_note": ""
    }
  ]
}
```

### TM-3
```json
{
  "id": "TM-3",
  "english_name": "withdraw_input_tree",
  "goal": "按金额档与渠道划分取款输入分类",
  "risk_level": "中",
  "strategy": {
    "techniques": [
      "分类树方法"
    ],
    "note": "覆盖项取类别组合引用叶子 id"
  },
  "model_form": "分类树",
  "tree": {
    "id": "ROOT",
    "label": "取款请求输入",
    "children": [
      {
        "id": "CAT-AMT",
        "label": "金额档",
        "children": [
          {
            "id": "L-AMT-S",
            "label": "小额（<=1000）",
            "children": []
          },
          {
            "id": "L-AMT-M",
            "label": "中额（1000-50000）",
            "children": []
          },
          {
            "id": "L-AMT-L",
            "label": "超限（>50000）",
            "children": []
          }
        ]
      },
      {
        "id": "CAT-CH",
        "label": "渠道",
        "children": [
          {
            "id": "L-CH-SELF",
            "label": "本行 ATM",
            "children": []
          },
          {
            "id": "L-CH-OTHER",
            "label": "跨行 ATM",
            "children": []
          }
        ]
      }
    ]
  }
}
```

### TM-4
```json
{
  "id": "TM-4",
  "english_name": "withdraw_amount_eqclass",
  "goal": "划分取款金额的输入等价类",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "等价类划分"
    ],
    "note": "每个等价类一对一导出一条覆盖项"
  },
  "model_form": "等价类",
  "classes": [
    {
      "id": "EC-1",
      "stage": "输入处理",
      "group": "取款金额",
      "kind": "有效",
      "condition": "0 < 金额 ≤ 50000"
    },
    {
      "id": "EC-2",
      "stage": "输入处理",
      "group": "取款金额",
      "kind": "无效",
      "condition": "金额 ≤ 0（零或负数）"
    },
    {
      "id": "EC-3",
      "stage": "输入处理",
      "group": "取款金额",
      "kind": "无效",
      "condition": "金额 > 50000（超单笔限额）"
    }
  ]
}
```

### TM-5
```json
{
  "id": "TM-5",
  "english_name": "channel_card_combo",
  "goal": "覆盖渠道与卡种的取值组合",
  "risk_level": "中",
  "strategy": {
    "techniques": [
      "组合测试"
    ],
    "note": "完全组合档位"
  },
  "model_form": "组合",
  "strength": "完全组合",
  "parameters": [
    {
      "id": "P1",
      "name": "渠道",
      "values": [
        "本行",
        "跨行"
      ]
    },
    {
      "id": "P2",
      "name": "卡种",
      "values": [
        "借记卡",
        "信用卡"
      ]
    }
  ],
  "constraints": []
}
```

### TM-6
```json
{
  "id": "TM-6",
  "english_name": "amount_boundary_model",
  "goal": "按二值边界识别单笔取款金额边界",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "边界值分析"
    ],
    "note": "二值边界方法；不可行边界值留在覆盖项清单里从 T 扣除"
  },
  "model_form": "边界值",
  "boundary_method": "二值边界",
  "classes": [
    {
      "id": "R-AMT",
      "name": "单笔取款金额（元）",
      "min": 100,
      "max": 50000,
      "step": 100
    }
  ],
  "boundaries": [
    {
      "id": "B-MIN",
      "class_id": "R-AMT",
      "side": "lower",
      "value": 100
    },
    {
      "id": "B-MAX",
      "class_id": "R-AMT",
      "side": "upper",
      "value": 50000
    }
  ]
}
```

### TM-7
```json
{
  "id": "TM-7",
  "english_name": "withdraw_usecase_flow",
  "goal": "覆盖用户与 ATM 交互的主场景与备选场景",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "场景测试"
    ],
    "note": "主场景与备选场景全覆盖"
  },
  "model_form": "场景",
  "actors": [
    {
      "id": "U",
      "name": "用户"
    },
    {
      "id": "S",
      "name": "ATM 系统"
    }
  ],
  "steps": [
    {
      "id": "U1",
      "actor": "U",
      "action": "插入银行卡"
    },
    {
      "id": "S1",
      "actor": "S",
      "action": "读取卡并提示输入密码"
    },
    {
      "id": "U2",
      "actor": "U",
      "action": "输入密码"
    },
    {
      "id": "S2",
      "actor": "S",
      "action": "验证密码通过并显示菜单"
    },
    {
      "id": "S3",
      "actor": "S",
      "action": "提示密码错误并退卡"
    },
    {
      "id": "U3",
      "actor": "U",
      "action": "输入取款金额并确认"
    },
    {
      "id": "S4",
      "actor": "S",
      "action": "扣款、出钞并退卡"
    }
  ],
  "scenarios": [
    {
      "id": "SC-1",
      "kind": "主场景",
      "title": "正常取款主流程",
      "step_ids": [
        "U1",
        "S1",
        "U2",
        "S2",
        "U3",
        "S4"
      ]
    },
    {
      "id": "SC-2",
      "kind": "备选场景",
      "title": "密码错误退卡",
      "step_ids": [
        "U1",
        "S1",
        "U2",
        "S3"
      ]
    }
  ]
}
```

### TM-8
```json
{
  "id": "TM-8",
  "english_name": "daily_limit_boundary",
  "goal": "按二值边界识别日累计取款金额边界",
  "risk_level": "中",
  "strategy": {
    "techniques": [
      "边界值分析"
    ],
    "note": "日累计限额上下限写进模型字段，源码出处记入 model_trace"
  },
  "model_form": "边界值",
  "boundary_method": "二值边界",
  "classes": [
    {
      "id": "R-DAY",
      "name": "日累计取款金额（元）",
      "min": 100,
      "max": 200000,
      "step": 100
    }
  ],
  "boundaries": [
    {
      "id": "B-DAY-MIN",
      "class_id": "R-DAY",
      "side": "lower",
      "value": 100
    },
    {
      "id": "B-DAY-MAX",
      "class_id": "R-DAY",
      "side": "upper",
      "value": 200000
    }
  ]
}
```

## 3. B 组：基线与豁免

### B1 合规基线：7 门全结构化共 8 个模型（边界值按单笔、日累计分建 TM-6、TM-8）、27 条覆盖项（含 1 条边界值不可行）
不做任何修改直接跑 check。注意两处与覆盖率原文对齐：TM-2 判定表有 4 条规则，但不可行规则 R4 不导出为覆盖项（清单里判定表只有 3 条可行规则，T=3）；边界值技术组含 TM-6（4 条，其中 1 条 infeasible 留在清单里扣 T）与 TM-8（2 条）共 6 条覆盖项，扣掉 1 条不可行后 T=5、N=5。
- 命令：`python proto_full.py check sandbox/cases/B1`，期望退出码 0，实跑 0
```text
检查目录：sandbox/cases/B1 | 模型结构契约（7 门技术结构化）
结果：通过（0 项不符合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 退出码 0。脚本一次查完所有模型内部字段、值域、一对一基数、组合约束、引用闭合、导出对账、对应表与 N==T 覆盖率。

### B2a 模型元素漏导出（无豁免理由）→ 脚本退 1
让 TCOV 不再引用 T3（改引 T1），T3 也没有 excluded_reason。
- 命令：`python proto_full.py check sandbox/cases/B2a`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/B2a | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-EXPORT-GAP] 模型元素 TM-1.T3 未被任何覆盖项 trace_refs 引用，也没有非空 excluded_reason

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 机械对账直接拦下漏导出。

### B2b 给该元素补非空 excluded_reason → 脚本退 0，列豁免清单交 S2 审理由
在 B2a 基础上给 T3 元素加 excluded_reason（非空理由）。
- 命令：`python proto_full.py check sandbox/cases/B2b`，期望退出码 0，实跑 0
```text
检查目录：sandbox/cases/B2b | 模型结构契约（7 门技术结构化）
结果：通过（0 项不符合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标

模型元素显式豁免导出（脚本只查非空并列清单；理由是否成立属语义判据 S2）：
- TM-1.T3（不导出理由：超时退卡已由场景模型 SC-2 备选流程覆盖，此处状态转换不重复导出）
```
> 脚本只查理由非空、把豁免项原样打印出来，所以这里退 0。但请注意：本例写的这句豁免理由「超时退卡已由场景模型 SC-2 备选流程覆盖」其实是一条【假豁免】——往下看 TM-7 的 SC-2，它的标题是「密码错误退卡」，动作序列是插卡→提示输密→输密码→密码错误退卡，根本没有「超时」！这条理由我们故意/碰巧写成了假归属，正好用来证明：脚本只能管手续，模型（S2）不把这道关，超时退卡这条转换就被这句看似有依据的话漏掉了（见 E2 与豁免专项包）。

## 4. C 组：模型格式契约检查（形态、字段白名单、必需字段、技术对应）

### C1 model_form 填 7 种已登记形态之外的值 → 报 MODEL-FORM
把 TM-1 的 model_form 改成「流程图」（不在 7 值白名单内）。
- 命令：`python proto_full.py check sandbox/cases/C1`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/C1 | 模型结构契约（7 门技术结构化）
结果：有 6 项不符合
- [MODEL-FORM] TM-1 的 model_form「流程图」不在已登记形态白名单内（允许 7 种：状态转移、判定表、分类树、等价类、组合、边界值、场景）
- [REF-ELEMENT-DANGLING] TCOV-1 的 trace_refs 引用 TM-1 里不存在的模型元素「T1」
- [REF-ELEMENT-DANGLING] TCOV-2 的 trace_refs 引用 TM-1 里不存在的模型元素「T2」
- [REF-ELEMENT-DANGLING] TCOV-3 的 trace_refs 引用 TM-1 里不存在的模型元素「T3」
- [REF-ELEMENT-DANGLING] TCOV-4 的 trace_refs 引用 TM-1 里不存在的模型元素「T4」
- [REF-ELEMENT-DANGLING] TCOV-5 的 trace_refs 引用 TM-1 里不存在的模型元素「T5」

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> model_form 限 7 种已登记结构，写未登记名称直接退 1；由于该模型形态不被承认，引用 T1–T5 的覆盖项连带报 REF-ELEMENT-DANGLING。

### C2 模型顶层带契约未声明的字段（如自加备注键 remark）→ 字段白名单拦下
给 TM-1 的模型对象加一个 schema 里没声明的键 remark，把业务备注写在里面。
- 命令：`python proto_full.py check sandbox/cases/C2`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/C2 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-UNKNOWN-FIELD] TM-1（model_form=状态转移）含契约未声明字段「remark」；该形态允许的顶层字段为：id、english_name、goal、risk_level、strategy、model_form、states、transitions

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 脚本不维护「禁哪些字段名」的黑名单，而是按 model_form 查字段白名单：任何未在该形态声明过的顶层键都报 MODEL-UNKNOWN-FIELD，并在提示里列出允许字段。策略备注写 strategy.note，业务约束必须进结构化模型字段。

### C3 缺少该 model_form 的必需字段 → 报 MODEL-FIELD-MISSING
删掉 TM-5（组合模型）顶层的 constraints 字段。
- 命令：`python proto_full.py check sandbox/cases/C3`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/C3 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-FIELD-MISSING] TM-5 model_form=组合 缺必需字段 constraints

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> REQUIRED_KEYS_BY_FORM 规定每种 model_form 的必需键；缺 constraints 只触发对应的字段缺失检查，不牵连覆盖项引用。

### C4 strategy.techniques 含 7 门白名单外的技术名 → 报 MODEL-TECH-WL
把 TM-5 的 strategy.techniques 改成 ["自研经验法"]，model_form 保持「组合」。
- 命令：`python proto_full.py check sandbox/cases/C4`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/C4 | 模型结构契约（7 门技术结构化）
结果：有 2 项不符合
- [MODEL-TECH-WL] TM-5 的 strategy.techniques 含未登记技术「自研经验法」（只收 7 门技术白名单：状态转移测试、判定表测试、分类树方法、等价类划分、组合测试、边界值分析、场景测试）
- [MODEL-TECH-MATCH] TM-5 model_form=组合 要求 strategy.techniques 含「组合测试」，实际为 ['自研经验法']

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> strategy.techniques 限定 7 门枚举白名单，报 MODEL-TECH-WL（同时因 techniques 里不含「组合测试」连带触发 MODEL-TECH-MATCH）。新技术须先登记白名单、schema 与脚本检查规则再使用。

### C5 model_form 与 strategy.techniques 声明的技术不一致 → 报 MODEL-TECH-MATCH
TM-2 的 model_form 为判定表，但把 strategy.techniques 改成 ["状态转移测试"]。
- 命令：`python proto_full.py check sandbox/cases/C5`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/C5 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-TECH-MATCH] TM-2 model_form=判定表 要求 strategy.techniques 含「判定表测试」，实际为 ['状态转移测试']

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 报 MODEL-TECH-MATCH。model_form 决定模型按哪套结构存储与校验，必须与声明选用的测试技术对应。

### C6 模型顶层混入其它 model_form 的结构字段 → 同样被本形态字段白名单拦下
在 TM-1（model_form=状态转移）顶层加上判定表才有的 rules 数组（内容是合法规则结构）。
- 命令：`python proto_full.py check sandbox/cases/C6`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/C6 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-UNKNOWN-FIELD] TM-1（model_form=状态转移）含契约未声明字段「rules」；该形态允许的顶层字段为：id、english_name、goal、risk_level、strategy、model_form、states、transitions

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> rules 虽然是判定表形态的合法字段，但不在状态转移形态的字段白名单里，照样报 MODEL-UNKNOWN-FIELD——证明白名单是按每种 model_form 分别收口的，不是所有形态字段的大杂烩并集。

## 5. D 组：7 门内部错误逐门实跑

### D1 D1 状态转移：转换 to 写不存在的状态名
把 T4 的 to 从「处理中」改成错别字「已登入」（states 里没有）。
- 命令：`python proto_full.py check sandbox/cases/D1`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D1 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-STATE-REF] TM-1 转换 T4 的 to 值「已登入」不在 states 状态集合里

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 转换 id 仍是 T4、引用闭合照过，脚本只精准报状态引用错误。

### D2 D2 状态转移：同一 (from, event, guard) 两条冲突转换
新增 T6（待机 --插卡--> 已验证）与 T1 冲突，并把 T6 加进 TCOV-1 引用避开导出缺口干扰。
- 命令：`python proto_full.py check sandbox/cases/D2`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D2 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-TRANS-DUP] TM-1 转换 T6 的（from, event, guard）与前面的转换重复：['待机', '插卡', '']

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 状态转移允许一条 TCOV 引多个元素，只报三元组冲突。

### D3 D3 判定表：条件取值越域（写 maybe）
把 R1 的 C1 条件值从 Y 改成 maybe。
- 命令：`python proto_full.py check sandbox/cases/D3`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D3 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-COND-VAL] TM-2 规则 R1 条件 C1 取值「maybe」不在取值域 ['-', 'N', 'Y']（含合并符 -）内

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 一对一引用不受影响，只报取值域错误。

### D4 D4 判定表：可行规则动作栏写合并符 -
把可行规则 R1 的 A1 动作值改成「-」（普通规则只能 Y/N）。
- 命令：`python proto_full.py check sandbox/cases/D4`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D4 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-ACT-VAL] TM-2 规则 R1 动作 A1 取值「-」不合法（可行规则只能 Y/N；不可行规则可写 -）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 对比基线里的不可行规则 R4 动作写「-」是合法通过的——动作取值域按 infeasible 字段机械区分。

### D5 D5 判定表：不可行规则没写原因
清空不可行规则 R4 的 infeasible_reason（R4 本来就不导出覆盖项，只改模型字段）。
- 命令：`python proto_full.py check sandbox/cases/D5`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D5 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-INFEAS-REASON] TM-2 不可行规则 R4 的 infeasible_reason 为空（模板要求写明凑不到一起的原因）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 对应判定表测试.md「不可行的规则要写明为什么凑不到一起」。

### D6 D6 判定表：合并列没写它管哪几种组合
清空 R2（条件 C3 为「-」）的 merged_note 字段。
- 命令：`python proto_full.py check sandbox/cases/D6`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D6 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-MERGED-NOTE] TM-2 规则 R2 条件含合并符「-」，但 merged_note 为空（模板要求写明合并列同时管哪几种组合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 来自判定表测试.md:19「合并列……光看这一列看不出它管的是哪几种组合，要写明」——把这句写作要求变成机械必填检查。

### D7 D7 判定表：把不可行规则 R4 当成覆盖项导出
新建一条 TCOV 指向 R4（对应表 status=infeasible、infeasible_reason 照填，排除覆盖项自身格式问题）。
- 命令：`python proto_full.py check sandbox/cases/D7`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D7 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-INFEAS-EXPORTED] TCOV-99 把判定表不可行规则 R4 导出成了覆盖项（判定表不可行规则只标在模型里写原因，不导出为覆盖项）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 4 条，不可行剔除 1），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 即使覆盖项本身标了 infeasible 且字段合规，也拦下——因为按覆盖率与完成准则.md:25，判定表的不可行规则根本不进覆盖项清单，它进清单就会污染 T 与「清单条数」口径。

### D8 D8 分类树：同一分类下出现重名类别
金额档下加一个新编号 L-AMT-S2 但 label 也叫「小额（<=1000）」，并加进已有 TCOV 引用避开漏导出干扰。
- 命令：`python proto_full.py check sandbox/cases/D8`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D8 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-TREE-DUP] TM-3 分类节点 CAT-AMT（金额档）下出现同名类别/子分类：['小额（<=1000）', '中额（1000-50000）', '超限（>50000）', '小额（<=1000）']

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 脚本查同一父节点下子节点 label 不重复（对应「独立不重叠」中可机械判的部分；取值区间语义是否重叠仍由 S3 语义判）。

### D9 D9 等价类：kind 写白名单外的值
把 EC-1 的 kind 改成「可能有效」。
- 命令：`python proto_full.py check sandbox/cases/D9`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D9 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-EC-KIND] TM-4 等价类 EC-1 的 kind 须为「有效」或「无效」，实际 '可能有效'

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> kind 只能是「有效」或「无效」。

### D10 D10 等价类：一条覆盖项同时引两个等价类（破坏一对一）
把 EC-1 的 TCOV 的 element_ids 改成 ["EC-1", "EC-2"]。
- 命令：`python proto_full.py check sandbox/cases/D10`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D10 | 模型结构契约（7 门技术结构化）
结果：有 2 项不符合
- [MODEL-COV-CARDINALITY] TM-4 的一对一规则：等价类「EC-2」被 2 条覆盖项引用（每条应恰好对应 1 条）
- [MODEL-COV-CARDINALITY] TCOV-13 引了模型 TM-4 的 2 个等价类 ['EC-1', 'EC-2']（覆盖项与等价类须一对一）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 同时报两条基数错误（该 TCOV 引了 2 个等价类；EC-2 被 2 条覆盖项重复引用）。依据：等价类划分.md「每个等价类都识别为一个测试覆盖项，无覆盖档位」。

### D11 D11 组合：一条组合里同一参数取两个值
把组合 TCOV 的 element_ids 改成 ["渠道=本行", "渠道=跨行"]。
- 命令：`python proto_full.py check sandbox/cases/D11`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D11 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-COMB-DUP-PARAM] TCOV-16 的一个组合里同一参数「渠道」取了两个值：本行 和 跨行

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 脚本从 P-V 对 id 解析出参数名，发现同一「渠道」取了两个值（其它 3 个 P-V 对仍被其它组合引用，无导出缺口干扰）。

### D12a D12a 组合：命中模型禁止约束，但没标不可行
给 TM-5 加约束 CON-1（forbid：渠道=跨行 且 卡种=信用卡，理由是跨行通道不受理信用卡取现），已有「跨行+信用卡」组合 TCOV 仍为 covered。
- 命令：`python proto_full.py check sandbox/cases/D12a`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D12a | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-COMB-CONSTRAINT] TCOV-19 的取值组合命中模型 TM-5 的禁止约束 CON-1（forbid={'渠道': '跨行', '卡种': '信用卡'}，跨行通道暂不受理信用卡取现），但未按不可行覆盖项标记并写原因

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 这就是票 07 原则的典型落地：把约束结构化成 forbid 字典后，「哪条覆盖项撞上约束」由脚本查出来，不再需要模型逐条去读文字找。

### D12b D12 第二步：命中约束的组合按不可行结构标记后 → 脚本放行且 T 扣除
在 D12a 基础上，把命中 CON-1 的组合 TCOV 标为 infeasible、填 infeasible_reason、对应表 status 改 infeasible 并清空 tc_refs，同时移除它独占的那条 TC（避免孤儿 TC）。
- 命令：`python proto_full.py check sandbox/cases/D12b`，期望退出码 0，实跑 0
```text
检查目录：sandbox/cases/D12b | 模型结构契约（7 门技术结构化）
结果：通过（0 项不符合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=3（清单 4 条，不可行剔除 1），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 退出码 0。组合测试覆盖率变为 T=3（清单 4 条剔除 1 条不可行）、N=3 达标。而「这条约束理由本身是不是真的能成立」，脚本不判，交 S1 语义判据。

### D13 边界值：边界点的 value 不等于它所属区间的 min/max
把 B-MIN（下边界，所属区间 min=100）的 value 改成 120。
- 命令：`python proto_full.py check sandbox/cases/D13`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D13 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-BV-VALUE] TM-6 边界 B-MIN 的 value=120 与它所属区间 R-AMT 的 min 值（100）不一致

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 边界上的值必须等于所属有序区间的边界值（boundary 的数值标签机械核对）。

### D14 边界值：boundary_method 写未定义方法
把 boundary_method 改成「四值边界」。
- 命令：`python proto_full.py check sandbox/cases/D14`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D14 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-BV-METHOD] TM-6 boundary_method 须为「二值边界」或「三值边界」，实际 '四值边界'

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 按边界值分析.md，识别方法只有二值边界与三值边界两种（没有覆盖档位）。

### D15 场景：模型里没有主场景
把唯一的 kind=主场景 的 SC-1 改成备选场景。
- 命令：`python proto_full.py check sandbox/cases/D15`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D15 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-SC-MAIN] TM-7 场景模型至少要有一个 kind=「主场景」的场景（当前全为 {'备选场景'}）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 场景测试.md 规定模型应包含主场景与备选场景，主场景必须存在可机械检查。

### D16 场景：场景引用了动作库里不存在的 step id
给 SC-1 的 step_ids 追加不存在的动作编号 U99。
- 命令：`python proto_full.py check sandbox/cases/D16`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D16 | 模型结构契约（7 门技术结构化）
结果：有 1 项不符合
- [MODEL-SC-STEP] TM-7 场景 SC-1 引用了 steps 里不存在的动作 id「U99」

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 脚本核对场景的动作序列与 steps 动作表闭合。

### D17 边界值：区间 min 大于 max（下限大于上限）
把 TM-8 的日累计区间 min 改成 250000（大于 max=200000）。
- 命令：`python proto_full.py check sandbox/cases/D17`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D17 | 模型结构契约（7 门技术结构化）
结果：有 2 项不符合
- [MODEL-BV-RANGE] TM-8 区间 R-DAY 的 min/max/step 不合法（须数值、min<=max、step>0）：250000/200000/100
- [MODEL-BV-VALUE] TM-8 边界 B-DAY-MIN 的 value=100 与它所属区间 R-DAY 的 min 值（250000）不一致

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 脚本机械核对区间 min<=max 与 step>0；下限高于上限的区间没有任何合法边界点，直接退 1。

### D18a D18a 组合：选「基本选择」档位却没配基本值
把 TM-5 的 strength 改为「基本选择」，不写 base_values。
- 命令：`python proto_full.py check sandbox/cases/D18a`，期望退出码 1，实跑 1
```text
检查目录：sandbox/cases/D18a | 模型结构契约（7 门技术结构化）
结果：有 2 项不符合
- [MODEL-CT-BASE] TM-5 基本选择档位要求参数 渠道 在 base_values 里配置合法基本值，实际 None
- [MODEL-CT-BASE] TM-5 基本选择档位要求参数 卡种 在 base_values 里配置合法基本值，实际 None

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 基本选择档位要求每个参数都有基本值，脚本机械查 base_values。

### D18b D18b 组合：选「基本选择」档位且配齐合法基本值 → 通过
在 D18a 基础上补 base_values（渠道=本行、卡种=借记卡，均在参数 values 内）。
- 命令：`python proto_full.py check sandbox/cases/D18b`，期望退出码 0，实跑 0
```text
检查目录：sandbox/cases/D18b | 模型结构契约（7 门技术结构化）
结果：通过（0 项不符合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 退出码 0：基本值合法，组合完全覆盖项的引用不受影响。

## 6. E 组：模型兜底边界（脚本放行语义项）

### E1 语义兜底 1：不可行理由写得明显不成立但非空 → 脚本退 0（交 S1 审）
找到基线里那条不可行覆盖项，把它的 infeasible_reason 改成一句非空但不成立的借口。
- 命令：`python proto_full.py check sandbox/cases/E1`，期望退出码 0，实跑 0
```text
检查目录：sandbox/cases/E1 | 模型结构契约（7 门技术结构化）
结果：通过（0 项不符合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
> 脚本退 0：status 与 tc_refs 联动正确、理由字段非空、T 照扣 1 条——机械部分全合规。理由真不真属于语义，由审查包第 7 节的 S1 判据交子代理判断。这也说明完备版没有「脚本乱猜语义」的毛病。

### E2 语义兜底 2：不导出豁免理由明显敷衍但非空 → 脚本退 0 并单列豁免清单（交 S2 审）
让 T3 不被任何覆盖项引用，excluded_reason 写「不重要，这条不想写测试」。
- 命令：`python proto_full.py check sandbox/cases/E2`，期望退出码 0，实跑 0
```text
检查目录：sandbox/cases/E2 | 模型结构契约（7 门技术结构化）
结果：通过（0 项不符合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标

模型元素显式豁免导出（脚本只查非空并列清单；理由是否成立属语义判据 S2）：
- TM-1.T3（不导出理由：不重要，这条不想写测试）
```
> 脚本退 0 并在报告末尾把这条豁免与理由原文列出来——手续完全合法。接下来 E2 展示的 git 审查包就是模型把关时实际拿到的材料（第 4b 节）。

### 豁免把关实操演示（REV-2a..REV-3：脚本 check 放行，审查包第 4b 节交模型把关）
check 输出（退 0，手续全过）：
```text
检查目录：sandbox/git-design/design-out | 模型结构契约（7 门技术结构化）
结果：通过（0 项不符合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标

模型元素显式豁免导出（脚本只查非空并列清单；理由是否成立属语义判据 S2）：
- TM-1.T3（不导出理由：超时退卡已由场景模型 SC-2 备选流程覆盖，此处状态转换不重复导出）

DEC 旧条比对：BASE=ae14d0e5，用 git show BASE 比对了 4 条旧模型决策的五栏
```
模型 S2 据下表能抓出三处脚本抓不到的问题：① 豁免理由说 SC-2 覆盖超时，但 TCOV-25 显示 SC-2 是密码错误退卡；② 已无任何覆盖项引用 TM-1:T3，超时退卡彻底漏测；③ TCOV-3 描述还写 T3、trace_refs 却指 TM-1:T1（文不对题）。
审查包第 4b 节真实全文：
```text
## 4b. 导出豁免专项核对清单（脚本按 ae14d0e5..7c359575 基准比对生成，供语义判据 S2 逐项把关）
当前仍生效的豁免总数 1；其中本次区间新增豁免 1 项、豁免理由被修改 0 项、取消豁免 0 项。

### 本次区间新增豁免（必须逐项审）
- TM-1.T3：豁免理由原文 = 「超时退卡已由场景模型 SC-2 备选流程覆盖，此处状态转换不重复导出」
  元素内容 = `{"id": "T3", "from": "已验证", "event": "超时", "guard": "超过 60 秒未操作", "to": "待机", "action": "退卡并提示超时"}`

### 本次区间豁免理由被修改（旧理由不能默认继承，必须重审）
- （本次区间无豁免理由修改）

### 全量覆盖项追溯索引（供交叉核对「该元素是否已被别处覆盖」：看 description、technique 与 element_ids 是否真对应）
- TCOV-1（状态转移测试，covered）：转换 T1：待机插卡进入已插卡  ← trace_refs: TM-1:T1
- TCOV-2（状态转移测试，covered）：转换 T2：已插卡密码正确进入已验证  ← trace_refs: TM-1:T2
- TCOV-3（状态转移测试，covered）：转换 T3：已验证超时退卡回待机  ← trace_refs: TM-1:T1
- TCOV-4（状态转移测试，covered）：转换 T4：已验证确认取款进入处理中  ← trace_refs: TM-1:T4
- TCOV-5（状态转移测试，covered）：转换 T5：处理中出钞完成回待机  ← trace_refs: TM-1:T5
- TCOV-6（判定表测试，covered）：规则 R1：未挂失且未超限额允许出钞  ← trace_refs: TM-2:R1
- TCOV-7（判定表测试，covered）：规则 R2：已挂失合并列拒绝（覆盖金额未超与超限额）  ← trace_refs: TM-2:R2
- TCOV-8（判定表测试，covered）：规则 R3：超单笔限额拒绝交易  ← trace_refs: TM-2:R3
- TCOV-9（分类树方法，covered）：小额（<=1000）在本行 ATM 组合  ← trace_refs: TM-3:L-AMT-S/L-CH-SELF
- TCOV-10（分类树方法，covered）：中额（1000-50000）在本行 ATM 组合  ← trace_refs: TM-3:L-AMT-M/L-CH-SELF
- TCOV-11（分类树方法，covered）：超限金额档（>50000）单独类别覆盖  ← trace_refs: TM-3:L-AMT-L
- TCOV-12（分类树方法，covered）：中额在跨行 ATM 组合  ← trace_refs: TM-3:L-AMT-M/L-CH-OTHER
- TCOV-13（等价类划分，covered）：有效等价类 EC-1：0 < 金额 ≤ 50000  ← trace_refs: TM-4:EC-1
- TCOV-14（等价类划分，covered）：无效等价类 EC-2：金额 ≤ 0  ← trace_refs: TM-4:EC-2
- TCOV-15（等价类划分，covered）：无效等价类 EC-3：金额 > 50000  ← trace_refs: TM-4:EC-3
- TCOV-16（组合测试，covered）：组合：本行 + 借记卡  ← trace_refs: TM-5:渠道=本行/卡种=借记卡
- TCOV-17（组合测试，covered）：组合：本行 + 信用卡  ← trace_refs: TM-5:渠道=本行/卡种=信用卡
- TCOV-18（组合测试，covered）：组合：跨行 + 借记卡  ← trace_refs: TM-5:渠道=跨行/卡种=借记卡
- TCOV-19（组合测试，covered）：组合：跨行 + 信用卡  ← trace_refs: TM-5:渠道=跨行/卡种=信用卡
- TCOV-20（边界值分析，covered）：下边界值 100 元可正常出钞  ← trace_refs: TM-6:B-MIN
- TCOV-21（边界值分析，infeasible）：下边界外一个步长值 0 元（物理不可构造）  ← trace_refs: TM-6:B-MIN
- TCOV-22（边界值分析，covered）：上边界值 50000 元可正常出钞  ← trace_refs: TM-6:B-MAX
- TCOV-23（边界值分析，covered）：上边界外一个步长值 50100 元拒绝交易  ← trace_refs: TM-6:B-MAX
- TCOV-24（场景测试，covered）：场景 SC-1（主场景）：正常取款主流程  ← trace_refs: TM-7:SC-1
- TCOV-25（场景测试，covered）：场景 SC-2（备选场景）：密码错误退卡  ← trace_refs: TM-7:SC-2
- TCOV-26（边界值分析，covered）：日累计下边界值 100 元可正常计入累计  ← trace_refs: TM-8:B-DAY-MIN
- TCOV-27（边界值分析，covered）：日累计上边界值 200000 元可正常出钞  ← trace_refs: TM-8:B-DAY-MAX
- TCOV-28（判定表测试，covered）：规则 R5：卡已挂失且金额未超限额拒绝交易  ← trace_refs: TM-2:R5
```

### E3 只改源码未改 JSON：check 放行（不读源码判数值），审查包列源码路径但不自动拉未改模型
check 输出（退 0）：
```text
检查目录：sandbox/git-e3 | 模型结构契约（7 门技术结构化）
结果：通过（0 项不符合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
审查包命令：
```text
已生成审查包：91 行 / 4852 字符；新增条目 0、改动条目 0、直接引用旧条目 0；豁免新增/改理由 = 0/0；测试项源码路径（第 5b 节列出）= src/limit_rules.py
包文件：sample-output/packet-source-change.md
```
第 2 节：
```text
- 新增条目（0）：无
- 改动条目（0）：无
- 删除条目（0）：无
- 变更条目直接引用的未改旧条目（0）：无
- 因测试依据或源码变更而连带拉入的未改模型：无（送审范围按六份 JSON 在 BASE..HEAD 内的差异计算；依据/源码变更的连带规则由派单范围说明给出）
- 本区间仓库全部变更文件：src/limit_rules.py
```
第 5 节是否含未改模型 TM-6：不含（未自动拉入）；TM-8：不含（未自动拉入）
第 5b 节（测试项源码路径）：
```text
测试项源码路径（派单「核对资料目录」，供语义判据 S5 按路径自行读取核对）
- 子代理按下列路径用 Read/Grep 核对源码中的数值与条件是否与模型一致；本包不内嵌源码全文，也不按这些路径自动拉未改模型进送审范围：
- src/limit_rules.py
```
HEAD 源码内容（源码 SINGLE_LIMIT 已为 80000，模型 TM-6 上限仍为 50000）：
```python
"""限额与手续费参数表（被测项目已有的工作产品，TM-8 直接引用它当模型）。"""

SINGLE_LIMIT = 80000        # 单笔限额（元）
DAILY_LIMIT = 200000        # 单卡日累计限额（元）
FEE_RATE = 0.005            # 跨行手续费率

```

### 拍板进度
- 已拍：model_form 限 7 门；模型顶层按 model_form 做字段白名单（未声明字段报 MODEL-UNKNOWN-FIELD）；模型不存来源路径字段，model_trace 保留为现行「依据 → 模型」表；源码核对用派单测试项源码路径（第 5b 节列路径）；只改源码未改 JSON 的连带范围归票 03/04。
- 待拍：T1 主体其余确认（7 门 schema 与内部机械规则、trace_refs 追溯对账）与导出豁免把关约定（excluded_reason + 审查包第 4b 节 + S2 三问）。

## 7. F 组：git 版本链与 DEC 基准比对
- f1：退出码 0，命令 `python proto_full.py check sandbox/git-design/design-out --base 46387e368adafb09190330d127450e49837b05e7`
```text
检查目录：sandbox/git-design/design-out | 模型结构契约（7 门技术结构化）
结果：通过（0 项不符合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标

DEC 旧条比对：跳过（BASE 中无该文件或不在 git 仓库）
```
- f2：退出码 0，命令 `python proto_full.py check sandbox/git-design/design-out --base 021b8b813d34498d2e61f5f07571313f39a933de`
```text
检查目录：sandbox/git-design/design-out | 模型结构契约（7 门技术结构化）
结果：通过（0 项不符合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标

DEC 旧条比对：BASE=021b8b81，用 git show BASE 比对了 3 条旧模型决策的五栏
```
- f3_mod_base：退出码 1，命令 `python proto_full.py check sandbox/git-design/design-out --base 021b8b813d34498d2e61f5f07571313f39a933de`
```text
检查目录：sandbox/git-design/design-out | 模型结构契约（7 门技术结构化）
结果：有 2 项不符合
- [DEC-MOD] 旧模型决策 DEC-2 被改：依据（旧条只增不改，如需更正请追加新 DEC）
- [DEC-MOD] 旧模型决策 DEC-3 被改：考虑过的其他做法（旧条只增不改，如需更正请追加新 DEC）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标

DEC 旧条比对：BASE=021b8b81，用 git show BASE 比对了 3 条旧模型决策的五栏
```
- f3_mod_nobase：退出码 0，命令 `python proto_full.py check sandbox/git-design/design-out`
```text
检查目录：sandbox/git-design/design-out | 模型结构契约（7 门技术结构化）
结果：通过（0 项不符合）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标
```
- f3_del_base：退出码 1，命令 `python proto_full.py check sandbox/git-design/design-out --base 021b8b813d34498d2e61f5f07571313f39a933de`
```text
检查目录：sandbox/git-design/design-out | 模型结构契约（7 门技术结构化）
结果：有 4 项不符合
- [DEC-GAP] DEC 编号不是从 1 起连号：[1, 2, 3, 5]
- [DEC-MOD] 旧模型决策 DEC-2 被改：依据（旧条只增不改，如需更正请追加新 DEC）
- [DEC-MOD] 旧模型决策 DEC-3 被改：考虑过的其他做法（旧条只增不改，如需更正请追加新 DEC）
- [DEC-DEL] 旧模型决策 DEC-4 被删（旧条只增不改）

覆盖率（脚本算，N == T）：
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标

DEC 旧条比对：BASE=021b8b81，用 git show BASE 比对了 3 条旧模型决策的五栏
```

### 首轮增量包 BASE..REV-1
已生成审查包：492 行 / 12899 字符；新增条目 2、改动条目 3、直接引用旧条目 25；豁免新增/改理由 = 0/0；测试项源码路径（第 5b 节列出）= 未传
包文件：sample-output/packet-round1.md
```text
## 2. 送审范围
- 新增条目（2）：TC-27、TCOV-28
- 改动条目（3）：TM-1、TP-1、TM-2
- 删除条目（0）：无
- 变更条目直接引用的未改旧条目（25）：DATA-1、ENV-1、TC-1、TC-2、TP-2、TC-3、TC-4、TC-5、TC-6、TC-7、TC-8、TC-11、TC-13、TC-14、TC-15、TC-16、TC-17、TC-18、TC-19、TC-20、TC-21、TC-22、TC-23、TC-25、TC-26
- 因测试依据或源码变更而连带拉入的未改模型：无（送审范围按六份 JSON 在 BASE..HEAD 内的差异计算；依据/源码变更的连带规则由派单范围说明给出）
- 本区间仓库全部变更文件：design-out/Test, Case, Specification.json, design-out/Test, Model, Specification.json, design-out/Test, Procedure, Specification.json
## 3.
（脚本递归比对新旧 JSON）
### TM-1（model_form=状态转移，共 1 处）
- TM-1.transitions[id=T2].guard：卡有效  →  卡有效且未过期
### TM-2（model_form=判定表，共 1 处）
- TM-2.rules[id=R5]：新增元素（内容见第 5 节全文）：id = R5
## 4.
（element_ids 命中本次被改元素 id）
- TCOV-2（本次被改且被它引用的元素：T2）
```

### 复检包 REV-1..REV-2a
已生成审查包：121 行 / 5684 字符；新增条目 1、改动条目 0、直接引用旧条目 0；豁免新增/改理由 = 0/0；测试项源码路径（第 5b 节列出）= 未传
包文件：sample-output/packet-round2.md
```text
## 2. 送审范围
- 新增条目（1）：DEC-5
- 改动条目（0）：无
- 删除条目（0）：无
- 变更条目直接引用的未改旧条目（0）：无
- 因测试依据或源码变更而连带拉入的未改模型：无（送审范围按六份 JSON 在 BASE..HEAD 内的差异计算；依据/源码变更的连带规则由派单范围说明给出）
- 本区间仓库全部变更文件：design-out/Decision, Basis.json
## 3.
（脚本递归比对新旧 JSON）
（本次区间无模型本体变化）
## 4.
（element_ids 命中本次被改元素 id）
（无）
```

### 全量包 START..REV-2a
已生成审查包：3687 行 / 76666 字符；新增条目 72、改动条目 0、直接引用旧条目 0；豁免新增/改理由 = 0/0；测试项源码路径（第 5b 节列出）= 未传
包文件：sample-output/packet-full.md
```text
## 2. 送审范围
- 新增条目（72）：DATA-1、DEC-1、ENV-1、TC-1、TCOV-1、TM-1、TP-1、DEC-2、TC-2、TCOV-2、TM-2、TP-2、DEC-3、TC-3、TCOV-3、TM-3、DEC-4、TC-4、TCOV-4、TM-4、DEC-5、TC-5、TCOV-5、TM-5、TC-6、TCOV-6、TM-6、TC-7、TCOV-7、TM-7、TC-8、TCOV-8、TM-8、TC-9、TCOV-9、TC-10、TCOV-10、TC-11、TCOV-11、TC-12、TCOV-12、TC-13、TCOV-13、TC-14、TCOV-14、TC-15、TCOV-15、TC-16、TCOV-16、TC-17、TCOV-17、TC-18、TCOV-18、TC-19、TCOV-19、TC-20、TCOV-20、TC-21、TCOV-21、TC-22、TCOV-22、TC-23、TCOV-23、TC-24、TCOV-24、TC-25、TCOV-25、TC-26、TCOV-26、TC-27、TCOV-27、TCOV-28
- 改动条目（0）：无
- 删除条目（0）：无
- 变更条目直接引用的未改旧条目（0）：无
- 因测试依据或源码变更而连带拉入的未改模型：无（送审范围按六份 JSON 在 BASE..HEAD 内的差异计算；依据/源码变更的连带规则由派单范围说明给出）
- 本区间仓库全部变更文件：design-out/Decision, Basis.json, design-out/Test, Case, Specification.json, design-out/Test, Data, Requirements.json, design-out/Test, Environment, Requirements.json, design-out/Test, Model, Specification.json, design-out/Test, Procedure, Specification.json, design-out/src/limit_rules.py
## 3.
（脚本递归比对新旧 JSON）
（本次区间无模型本体变化）
## 4.
（element_ids 命中本次被改元素 id）
（无）
```

## 8. rules 全文
```text
check_docs.py（原型为 proto_full.py）机械检查全清单——以下全部是固定规则，不依赖读懂语义，同一份 JSON 每次跑结果一致：

A. 文件与输入
- 六份固定英文名的 .json 源文件全部存在、顶层是 JSON 对象、语法合法（否则退出码 2）。

B. 模型格式化与字段白名单（票 07：能脚本检查的一律格式化）
- model_form 必须在 7 值白名单内：状态转移、判定表、分类树、等价类、组合、边界值、场景（MODEL-FORM）。
- strategy.techniques 非空且每项都在 7 门技术白名单内（MODEL-TECH-WL）。
- 模型顶层按 model_form 执行字段白名单：仅允许公共字段（id、english_name、goal、risk_level、strategy、model_form）加该形态声明的结构字段（组合另含条件可选字段 base_values）；出现任何未声明字段一律报 MODEL-UNKNOWN-FIELD。
- 每个模型的 model_form 对应的技术必须在 strategy.techniques 里（MODEL-TECH-MATCH）。
- 各 model_form 必需字段齐全（MODEL-FIELD-MISSING）、模型内子项编号不重复（MODEL-EID-DUP / 各门专属 ID 码）。

C. 7 门模型内部机械校验（全部真实执行）
- 状态转移：states 非空无重复（MODEL-STATES）；transitions 非空；from/to ∈ states（MODEL-STATE-REF）；event/action 非空（MODEL-TRANS-FIELD）；(from, event, guard) 不重复（MODEL-TRANS-DUP）。
- 判定表：条件桩/动作桩非空、id 唯一、条件 values 非空（MODEL-COND）；规则 conditions/actions 键集合与桩完全一致（MODEL-RULE-KEYS）；条件取值 ∈ values ∪ {-}（MODEL-COND-VAL）；infeasible 为布尔（MODEL-INFEAS-FLAG）；可行规则动作只能 Y/N，不可行规则动作可 Y/N/-（MODEL-ACT-VAL）；条件组合字典不完全重复（MODEL-RULE-DUP）；不可行规则 infeasible_reason 非空（MODEL-INFEAS-REASON）；条件含合并符「-」时 merged_note 非空（MODEL-MERGED-NOTE，来自判定表测试.md:19）。
- 分类树：根节点含 children、至少一个叶子（MODEL-TREE-EMPTY）；节点 id 全树非空唯一、label 非空（MODEL-TREE-ID）；同一父节点下子节点 label 不重复（MODEL-TREE-DUP）。
- 等价类：classes 非空、id 非空唯一（MODEL-EC-EMPTY / MODEL-EC-ID）；kind ∈ {有效, 无效}（MODEL-EC-KIND）；stage ∈ {输入处理, 内部处理, 输出处理}（MODEL-EC-STAGE）；group/condition 非空（MODEL-EC-COND）。
- 组合：strength ∈ {完全组合, 成对测试, 单一选择, 基本选择}（MODEL-CT-STRENGTH）；parameters 非空、id 与 name 唯一、values 非空无重复（MODEL-CT-PARAM）；基本选择档位 base_values 为每个参数配齐合法基本值（MODEL-CT-BASE）；constraints 每项 id 非空唯一、forbid 非空且键值都在参数表里、reason 非空（MODEL-CT-CON）。
- 边界值：boundary_method ∈ {二值边界, 三值边界}（MODEL-BV-METHOD）；classes 区间 id 唯一、min<=max 且 step>0（MODEL-BV-RANGE）；boundaries 非空、id 唯一（MODEL-BV-ID）；boundary.class_id ∈ classes（MODEL-BV-REF）、side ∈ {lower, upper}（MODEL-BV-SIDE）、boundary.value 等于对应区间 min 或 max（MODEL-BV-VALUE）。
- 场景：actors 非空 id 唯一；steps 非空、id 唯一、actor ∈ actors（MODEL-SC-ACTOR）、action 非空（MODEL-SC-STEP）；scenarios 非空 id 唯一（MODEL-SC-ID）、kind ∈ {主场景, 备选场景} 且至少一个主场景（MODEL-SC-MAIN）、title 与 step_ids 非空且 step_ids 全在 steps 里（MODEL-SC-STEP）。

D. 模型 ↔ 覆盖项机械对账
- 覆盖项 technique ∈ 7 门白名单（COV-TECH-WL）；trace_refs 非空、tm_ref 存在（REF-DANGLING）、element_ids 为非空数组且每个 id 在该模型可导出元素里（REF-ELEMENT-DANGLING）。
- 判定表不可行规则禁止导出为覆盖项（MODEL-INFEAS-EXPORTED，依据 覆盖率与完成准则.md:25 与判定表测试.md）。
- 覆盖项 technique 与所引模型 model_form 对应的技术一致（MODEL-COV-TECH）。
- 导出对账（MODEL-EXPORT-GAP）：每个可导出模型元素至少被一条 TCOV 引用，或有非空 excluded_reason（脚本只查非空并在报告末尾列豁免清单；理由交 S2，审查包第 4b 节按 git 区间单列新增/改理由豁免与全量覆盖项索引供模型把关）。
- 一对一基数规则（MODEL-COV-CARDINALITY）：判定表可行规则与等价类的覆盖项须一对一（一条 TCOV 对这类模型只引 1 个元素、同一元素不被多条 TCOV 重复引用、不允许用 excluded_reason 豁免一对一）。
- 组合覆盖项（MODEL-COMB-DUP-PARAM / MODEL-COMB-CONSTRAINT）：一条组合 TCOV 里同一参数不得取两个值；若组合命中模型 constraints 的 forbid 禁止组合，则该 TCOV 必须 status=infeasible 且 infeasible_reason 非空（否则退 1；理由成不成交 S1）。
- model_trace（现行「依据 → 模型」表）：basis 非空、tm_refs 非空且引用的模型存在；脚本不按它自动拉模型进送审范围。
- 审查包材料（packet 命令）：--src-dir 指定的测试项源码路径写入第 5b 节供 S5 按路径读取核对，不内嵌源码全文；依据/源码变更的连带范围由派单范围说明决定。

E. 其余五份与版本链（沿用已定票 07 口径）
- 编号与命名：条目 id 全局唯一（ID-DUP）、TM/DEC 等形制、english_name 为 ^[a-z][a-z0-9_]*$（STRUCT-NAME）。
- 用例字段与引用：goal/input/expected 非空、assertion_layer ∈ {落在输出上, 要读执行过程}（STRUCT-LAYER）；data_refs/env_refs/pre_tc_refs 闭合；正文 DATA/ENV/TC 编号写进对应引用数组（REF-BODY）。
- 对应表与不可行结构（INFEAS-* / COV-*）：status ∈ covered/infeasible/uncovered；infeasible 必须 tc_refs 空且覆盖项 infeasible_reason 非空；covered 必须 tc_refs 非空；无孤儿 TC、无缺行/多行对应表。
- 覆盖率（脚本算）：按 TCOV technique 分组，T=该组非不可行覆盖项条数（剔除 status=infeasible 或有 infeasible_reason 的），N=covered 且 tc_refs 非空的条数，判 N==T（COV-NOT-MET）。
- 规程与执行器：executor/change_scope 合法、执行器与 TC assertion_layer 配对（REF-EXEC-LAYER）、每条 TC 排进某规程（REF-TP-MISSING）、规程引用闭合。
- DEC：user_decisions/model_decisions 来源与分块一致、step 形如「第 0 步」～「第 6 步」、五栏非空、编号 1 起连号（DEC-GAP 等）。
- --base <REV>（git 版本链）：脚本用 git show BASE:... 读基线 Decision Basis.json，机械比对旧模型决策 model_decisions 的 id 与五栏（step/decision/alternatives/rationale/source，去首尾空白逐字比），被删报 DEC-DEL、被改报 DEC-MOD；BASE 无该文件或不在 git 仓库时跳过并在输出打印说明。
- 退出码：0 通过 / 1 有不符合项 / 2 输入或参数错。范围对账（源码/测试全集）归票 04，本 T1 原型未展开。

```
