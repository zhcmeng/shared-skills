# 语义判据分组与全量/复审判据用法

Type: grilling
Status: resolved

## Question

语义复查的子代理按什么判据分组（原 `references/review-criteria.md` 的 1～6 条是否照搬、有没有重复或遗漏、哪些已被脚本接管），以及全量判据组子代理和复审子代理各自按什么判据查、范围怎么限。处理本票前先读票 04（已归脚本的机械检查，不在语义判据里重复）、票 06（全量与复审两种场景）与票 07（N+1 结构）。

### 背景：为什么不能直接照搬原判据 1～6 条

原判据文件 7 条里，第 7 条覆盖率重算已归脚本。其余 6 条是历史上按跑测问题逐条攒出来的，存在三类问题：

- **交叉**：原第 1 条（附带动作）与第 4 条（无关动作）同属必要性判断、共用 `DEC` 保留理由豁免；原第 2 条（不判措辞）与第 5 条（依据核对）在「预期结果比依据写得更死」上重叠；原第 6 条把覆盖有效性、DEC 自洽、新旧口径矛盾三件不同的事塞在一条里，且「新旧口径矛盾」与整体审查职责撞车。
- **遗漏**（对照技能 `文档模板.md` 与 `流程.md` 的明文要求）：
  - 预期结果「翻不成做到了/没做到」的含糊表述（`适当`/`尽量`/`合理地` 等词表外说法）无人判；
  - 模型建得对不对（形态、忠实依据）无人判（原判据只看 TC 不读模型本体）；
  - 覆盖项识别全不全（模型本身漏了等价类时脚本 T 算式也跟着漏）与不可行理由成不成立（现行规则把缺口全标 `不可行` 就能过，是现成绕过覆盖的途径）无人判；
  - 输入写成转述（`文档模板.md` 禁止「用户提出：……」）只有指代唯一性判据、没覆盖非固定转述；
  - `TP` 顺序逻辑、`executor`/`change_scope` 标得对不对、`DATA`/`ENV` 是否足以摆出输入，无人判。
- **明确不设语义判据（已确认不设）**：
  - 不审「选哪几门技术」本身（`SKILL.md` 第 1 步明文说本技能不给选型结论，复查没有尺子推翻主控制选型）；只审「模型形态与所选技术是否一致」（脚本查 `model_form` 与技术枚举匹配部分）和「`strategy.note` 组合分工写没写清」（组 5）；
  - 不审「该记的 `DEC` 没记」的泛化情形（子代理看不到设计过程，只能猜；`DEC` 只审记了的自洽性；格式上脚本已查连号与分块 `source`）。

## Answer

确认过程：

1. 用户在 Q16 回「OK」确认「机械项全部收给脚本一次查完、语义子代理只判不得不由模型判的项」的迁移方向。
2. 按用户要求，主控制派 4 个 `general-purpose` 子代理对 34 个核查点（8 组 32 个细分判据 + 整体审查 `O.1` + 复审 `R.1`）逐条独立核查「不能交脚本硬报错」的理由是否成立，并对照 `check_docs.py`、`review_prep.py`、`文档模板.md`、`覆盖率与完成准则.md`、各技术文件与原型格式抽取件验证。核查结论：34 条里没有一条适合整条改成脚本硬报错，核心判断均须留模型；但多条判据的理由表述、适用前提、跨组边界、对账键和备料材料有需要修正的问题，另有若干零误报的小块可再剥给脚本硬报错，并查出几处会让机械检查与 `model_decisions` 只增不改互相卡住、怎么改都过不了的问题。
3. 用户拍板：**「全部按刚才列出来的子代理审核建议」**。据此形成以下定稿，并同步回写相关 open 票（03、04、09、10）与已 resolve 票的追加订正（06、07）。

### 1. 分组、编号与对账总框架（N=8 不变）

- **组数 N=8，整体审查为第 9 个（N+1 = 8+1）**，与票 07 及地图 Notes 的 `8+1` 一致，票 07 的 N 值不变。
- 判据编号体系统一用下列字符串（判据文件、报告「判据」字段、脚本解析与统计全部只用这套编号，不把「①②③」当报告判据编号）：
  - 组 1：`1.1`、`1.2-a`、`1.2-b`、`1.2-c`、`1.2-d`
  - 组 2：`2.1`、`2.2`（豁免规则作组 2 内嵌共用段，不单独出不符合块）
  - 组 3：`3.1`、`3.2`、`3.3`
  - 组 4：`4.1`、`4.2`、`4.3`
  - 组 5：`5.1`、`5.2`、`5.4`、`5.5`（`5.3` 已按票 03 第 12 条撤销，编号保留不再使用）
  - 组 6：`6.1`、`6.2`
  - 组 7：`7.1-a`、`7.1-b`、`7.2-a`、`7.2-b`、`7.2-c`、`7.3-a`、`7.3-b`、`7.3-c`
  - 组 8：`8.1`、`8.2`（`8.3` 已撤销）
  - 整体审查：`O.1`（内部子类在问题描述中标第 ①/②/③ 类，判据字段填 `O.1`）
- **判据文件分节**：`references/review-criteria.md` 按固定标题分节——8 个判据组各一节 + 整体审查判据一节 + 复审判据与报告格式一节。脚本按**组节**整节抽取原文写进该组 brief（组内各判据及共用边界、内部归并规则都在同一节内，不拆成多个抽取节）。复审判据节写明复审子代理可读 1～8 组全部判据节。
- **报告格式契约**（8 组与复审通用）：
  - 不符合项逐块写，固定标签字段：
    - `判据`：上面的标准编号（如 `1.2-a`）；
    - `条目`：主条目完整编号（`TM-n`/`TCOV-n`/`TC-n`/`TP-n`/`DATA-n`/`ENV-n`/`DEC-n`；复审口径对照附表命中的问题写本轮改动 TC 的 `TC-n`）。模型内部子元素（规则、转换、条件桩、分类节点等）或 `model_trace`、`strategy` 的问题，`条目` 一律写所属 `TM-n`，不自造 `MT-`、`R7-` 之类编号；
    - `覆盖项`：可空；组 6 或涉及特定 TCOV 时写 `TCOV-n`（`条目` 仍写 `TC-n`，保证跨组聚合表按同一主条目聚合）；
    - `字段`：可空，写具体字段名或路径（如 `expected`、`rules[R7].infeasible_reason`、`strategy.note`、`model_trace[0]`）；
    - `问题与依据`：问题事实、对照的依据/源码位置等客观证据；
    - `改法要点`：具体改法（不得建议改旧 `model_decisions`，不得建议写环境禁用词，不得建议把放弃的可行项伪装成不可行）。
  - 报告末尾 `## 已核对条目`：**每行只写一个完整对账键本身**，不加 `-` 等列表符号、不加括号说明、不写表格、不混入其它编号（供 `reconcile` 按整行精确比对）：
    - 组 6：每行一个对键 `TC-<n>|TCOV-<m>`；
    - 其它判据组：每行一个完整带前缀编号；
    - 复审子代理：每行一个复审应审清单 `S` 内的完整编号。
  - `reconcile` 规则：对 `## 已核对条目` 每个非空行做 `strip()` 后按**完整字符串**求集合差集（不提取数字比对，`TC-1`、`TCOV-1`、`TC-10` 严格区分）；支持空应审集合（空集差集为 0 不算漏审，解析器不得因子清单为空报错）；brief 应审清单非空而差集非空、报告缺失或 `## 已核对条目` 缺失，判该组「审核未完成」，补派补齐（整组重派，或按差集键补派并合并已核对键后重跑 `reconcile` 至差集为 0），不带没审完的组往下走。
  - **各判据组 `reconcile` 应审清单（组内各判据适用对象的并集，`prep-review` 写进 brief）**：
    - 组 1、组 2、组 4：全部 `TC-n`。
    - 组 3：全部 `TC-n` ∪ 全部 `TP-n`（`TP-n` 仅对应 `3.3` 对 `TP.startup` 的检查）。
    - 组 5：全部 `TM-n` ∪ 全部 `TCOV-n`（`model_trace`、`strategy`、模型子元素与有档位模型的 `risk_level` 挂所属 `TM-n`，`infeasible_reason` 在 `TCOV` 与 `rules` 上；`5.3` 撤销、`5.4` 只审三门模型 `risk_level` 后 `TC-n` 不是组 5 判据对象，故不进组 5 清单，`TC` 由组 1/3/4/6/7 正常审；brief 内按子条列各判据适用子清单，末尾 `已核对条目` 列上述组级并集全集）。
    - 组 6：从 `coverage_map` 展开全部「`tc_refs` 非空且该 TCOV `infeasible_reason` 为空」的 `(TC, TCOV)` 对，写成 `TC-<n>|TCOV-<m>` 对键清单（一对不漏；不可行 TCOV 挂 `tc_refs` 已由机械检查拦截）。
    - 组 7：全部 `TP-n` ∪ 全部 `TC-n` ∪ 全部 `DATA-n` ∪ 全部 `ENV-n`（`batches` 顶层键已按票 03 已确认第 8 条整体废除，不再有批次字段进清单）。
    - 组 8：全部 `DEC-n`。
  - **整体审查（第 9 个）不进 `reconcile` 逐条差集考核**：它的职责是三类跨条目问题而非逐条全审；其报告仍按上面的不符合块格式写不符合项（供主控制核实），并写明核对过的聚合表行/对照簇范围（不作差集补派依据）。

### 2. 归脚本的机械硬报错定稿（进票 04「一次查完」，违规计 `err`、退出码 1）

以下全部从检查同一份常量/词表取规则并由 `--rules` 打出；语义子代理一律不查不报 `--rules` 已列项。前置门禁：主控制先跑机械检查到退出码 0 才派语义子代理（`warn` 提示不影响退 0）。

#### 2.1 沿用 Q16 已确认不变的项

- 组合 `TCOV` 的 `trace_refs.element_ids`（`"参数名=值"`）：按第一个 `"="` 切分（`partition("=")`），参数名在 `parameters[].name` 定义内、取值在该参数 `values` 定义内、同 TCOV 内参数名不重复；按档位核对单条 TCOV 的 `element_ids` 形状（`单一选择` 1 个；`成对` 2 个不同参数；`完全组合` 覆盖全部参数；`基本选择` 覆盖全部参数且取值不等于 `base_values` 的参数至多 1 个）。
- 可行（`infeasible_reason` 为空）组合 TCOV 不命中 `constraints[].forbid` 禁配；`parameters` 非空、参数 `name` 非空唯一且不含 `"="`、`values` 非空且内部不重复；`成对` 要求参数数 `>=2`；`base_values` 键集等于全部参数名集（若有该字段）。
- **`strategy` 3 键白名单与模型级档位（票 03 第 11、12 条最终定稿）**：`models[].strategy` 子字段白名单固定 **`{techniques, note, variant}`**（不含 `required_coverage`，机械绝不解析 `note` 百分数，也不硬禁 `note` 出现 `%`）；`techniques` 必须为单元素数组且唯一元素等于该 `model_form` 对应的七门技术全称；`note.strip()` 非空且过「纯技术名拼接空壳」检查。统一函数 `model_variant_of(m)`：`model_form == "组合"` 时 `strategy.variant == ""` 且返回 `m.strength`；`分类树` 返回 `strategy.variant`（∈ `最小化`/`最大化`）；`状态转移` 返回 `strategy.variant`（匹配 `^(全状态|全转移|0-switch|[1-9]\d*-switch)$`）；其余四门 `strategy.variant == ""` 且返回 `""`。下文各形态段所说「模型档位」一律指 `model_variant_of(m)`。
- `TCOV.technique` 等于其所属/`trace_refs` 指向的各 `TM` 之 `strategy.techniques[0]`（亦即其 `TM.model_form` 对应技术全称）；`TCOV.variant` 严格全等于 `trace_refs` 每个指向模型的 `model_variant_of(m)`（全部相等才过，不一致报错）。
- `model_trace[].tm_refs` 不悬空、每个 `TM` 至少被一条 `model_trace` 引用；`model_trace[].tm_refs` 数组内部元素不重复（不同 `model_trace` 行引用同一 `TM` 合法，不查跨行重复）。
- **`risk_level` 白名单与值域（票 03 第 12 条）**：仅 `model_form` ∈ `{分类树, 组合, 状态转移}` 三门有档位模型的 `models[].risk_level` 保留，值严格全等 `高`/`中`/`低`（只用于模型选档，语义 `5.4` 审选档适配）；无档位四门模型（`判定表`、`等价类`、`边界值`、`场景`）的 `models[]` 以及 `coverage_items`、`cases`、`procedures` 的字段白名单**均不含 `risk_level` 键**（写了报未知字段机械错），不做任何跨层 `risk_level` 一致性比对。
- `infeasible_reason` 空值口径与空壳词：`infeasible_reason`（`TCOV` 与 `rules[]` 共用同一函数）在可行项必须严格等于 `""`（纯空白串如 `" "` 报机械错），不可行项须 `len(s.strip()) > 0`（去首尾空白后非空且不等于空串——注意两条合起来使 `s == ""` 与 `s.strip() != ""` 完备互斥）；不可行项去首尾空白后整栏**严格全等匹配**不落在 `无`/`没有`/`不适用`/`N/A`（含小写 `n/a`，票 03 第 10 条）等空壳词（禁 `startswith`）。
- `DEC.alternatives` 整栏去空白后不落在 `无`/`没有`/`无其他`/`N/A`/`-`（**整栏严格全等**，不用 `startswith`，不误伤「无其它做法，因为用户已指定唯一接口」）；`DEC.step` 严格全串匹配 `^第 [0-6] 步$`；`DEC` 栏位非空、`id` 跨两数组合并排序后 1 起连号、`user_decisions` 的 `source` 为 `用户给的`、`model_decisions` 的 `source` 为 `技能定的` 或 `从测试项推的`。
- 每条 `TC` 至少出现在一行 `coverage_map.tc_refs`（无孤儿 TC）；`coverage_map` 与 `coverage_items` 一一对应（每条 TCOV 一行、无多余无重复）；`coverage_map[].tc_refs` 无悬空 `TC`；不可行 TCOV（`infeasible_reason` 非空）在 `coverage_map.tc_refs` 中为空数组。
- `TC.pre_tc_refs` 前置图无自引用、无环（含跨 TP 前置环，按票 03 第 13 条定死的 `pre_tp_refs` 前序依赖方向判），`pre_tc_refs` 引用的 `TC` 存在；同 TP 内 `pre_tc_refs` 中的 TC 在 `ordered_tc_refs` 中排在它前面；`TP.pre_tp_refs` 引用的规程编号存在、不含自身。
- `procedures[]` 字段白名单固定 12 键（票 03 第 15 条）：`{id, english_name, goal, executor, change_scope, startup, ordered_tc_refs, relation, stop_and_teardown, env_refs, data_refs, pre_tp_refs}`（写 `risk_level`/`batch`/`tp_refs`/`stop_condition` 报未知字段机械错）。`ordered_tc_refs` 非空且无重复、无未被任何 TP 排到的孤儿 TC；`TP` 各非空字段非空（含 `stop_and_teardown` 与 `relation` 均 `strip()` 非空）。
- `executor` 与 `assertion_layer` **单向配对**：`executor == "脚本"`（严格全等裸值，不带括号）的 TP，其 `ordered_tc_refs` 内所有 TC 的 `assertion_layer` 必须为 `落在输出上`；`控制器`/`子代理` 的 TP 内混有 `落在输出上` 的 TC **合法，不报**。注意 `check_docs.py:92` 的 `EXECUTOR_LAYER` 常量是无人调用的死代码且内容与现行规则不符，**实现时不得照抄该常量**，只实现 `check_docs.py:1588-1614` 的单向逻辑。
- **模型内部元素 `id` 唯一性（硬报错）**：`transitions`/`rules`/`boundaries`/`scenarios`/`steps`/`actors`/`parameters` 各自的 `id` 在所属模型内不重复（该 `model_form` 启用对应数组才查）；`classes` 在等价类/边界值模型内 `id` 不重复，在分类树模型内**递归全树所有节点 `id` 唯一**；状态模型 `states` 与 `events` 数组内字符串各自不重复。上述 `id` 均须为非空字符串（`excluded_reason` 白名单禁令与 `element_ids` 存在性检查都依赖这些 id 不串号）。

#### 2.2 对 Q16 / 票 04 原拟规则的修正（以本条为准）

1. **彻底删除 `excluded_reason` 字段及其全部规则**：
   - 删除 Q16 的「带非空 `excluded_reason` 的元素不被 `trace_refs` 引用」「`excluded_reason` 非空壳词」「未被 `excluded_reason` 排除」全部表述；同步作废票 03 已确认第 5 条、删票 04 括号「未被 `excluded_reason` 排除的」；模型、元素（含 `transitions`、`rules`、`classes`、`boundaries`、`scenarios`、分类树节点等）各级字段白名单均不含 `excluded_reason`。
   - 废除理由（按审核正确性判断）：组合 `"P=V"`、状态名等可导出元素在 JSON 里是无字段的字符串，无对象可挂 `excluded_reason`；7 门技术文件无「建进模型再排除不导」机制，模板把「排除项」列为有意不收；减少覆盖强度的正路是按风险与依据选择合适模型档位后该档 100% 覆盖（票 03 第 12 条，`risk_level` 只驱动三门模型选档，不设档内砍子集旁路），保留 `excluded_reason` 在算 T 扣与不扣之间二难，并留下改写分母的漏洞。
2. **「模型元素 ↔ TCOV」核对改为按 `model_form` + 模型档位的「期望 TCOV 键集合 == 实际 TCOV 键集合且无重复」**（替换原「每个未被排除的元素至少被一个 TCOV 指向」，原规则在成对/分类树最大化等档位既漏检又误伤不可行规则）：
   - 通用结构核对：`trace_refs` 存在性按**每一项自己的 `tm_ref`** 指向的模型查该模型内的 `element_ids` 存在性（`elements_by_tm[tm_id]`，不混全库大池子，防跨模型错指同 id 漏报）；一条 TCOV 的 `trace_refs` 不跨不同 `model_form` 的模型（可指同形态多个模型，各模型技术均须对应 `TCOV.technique`，见票 03 第 9 条）；**`状态转移` 模型的 `element_ids` 目标池按档位取**：`全状态` 查 `states` 状态名字符串，其余三档查 `transitions[].id`（票 03 第 18 条）。
   - `等价类`（票 03 第 19 条定稿）：强制 1 类 1 TCOV 双射——每条 TCOV `element_ids` 长度 1 写单个 `classes[].id`，模型内全部等价类 TCOV（可行与不可行都算）单元素集合 == `classes[].id` 全集（无重复无多余无遗漏，不可行类 TCOV 留在清单标 `infeasible_reason` 占双射位）；可行 TCOV 键集 == 全集 − 不可行 TCOV 键集，`T = len(classes) − 不可行 TCOV 条数`；一条 TC 经 `coverage_map` 挂多条 TCOV 的 `tc_refs`（最小化方式）合法，不改 TCOV 粒度；类可重叠，不查跨 TCOV 元素互斥。
   - `场景`：TCOV 与 `scenarios[].id` 双射（`element_ids` 长度 1）；`steps`/`actors` 不要求被 TCOV 引用。
   - `分类树`：`最小化` 与叶节点 `id` 双射（长度 1，非叶节点不查）；`最大化` 按 `ROOT` 每个直接子分类的子树叶 id 集 `K` 取笛卡尔积 `product(*K)`，每条 TCOV 在每个顶层分类恰含 1 个叶 id，`frozenset(element_ids)` 键两两不同且键集恰等于该笛卡尔积全集（不能只查「每个叶至少被包含」）。
   - `判定表`：`rules[].infeasible` 布尔已废除（票 03 已确认第 10 条），`rules[]` 字段白名单固定为 `{id, conditions, actions, infeasible_reason, merged_note}`（写 `infeasible` 报未知字段机械错）；可行规则集 `R_ok = {r.id | r.infeasible_reason == ""}` 与指向该模型的可行判定表 TCOV 的 `trace_refs` 规则 id 一一双射（`element_ids` 长度 1、TCOV 键不重复、无 `R_ok` 外多余键）；**不可行规则（`infeasible_reason` 非空，按 2.1 统一函数即 `strip()` 非空）不导出 TCOV、不被任何 TCOV `trace_refs` 指向**（违者报机械错）；**判定表 `T = len(R_ok)`**（不从清单减不可行，因不可行规则根本不导出 TCOV）。`conditions` 键完备后按声明顺序取条件取值元组 `tuple(r.conditions[c.id] for c in condition_stubs)`，任意两条规则元组完全相同即报机械重复（票 03 第 17 条定稿强制键完备、不补 `"-"`，细则见 2.2.3）；规则 `conditions` 含 `"-"`（通配合并列）时 `merged_note.strip()` 非空。
   - `组合`：按 `partition("=")` 解析 `element_ids` 成参数取值对，取规范键 `tuple(sorted(element_ids))`（或排序后的参数对集合键，保证同一组合不同书写顺序视为同一键）；按模型档位 `models[].strength`（即 `model_variant_of(m)`，`strategy.variant` 对组合恒为 `""`）构造**期望键集合 `E`**（`完全组合` 全参数笛卡尔积；`成对` 全部跨参数二元对——TCOV 层是全部二元对而非最小化用例组合；`单一选择` 全部单 `P=V`；`基本选择` 基准组合 1 个 + 各参数每个非基准取值与其余参数取 `base_values` 的变体组合），核对全部组合 TCOV（可行与不可行都算）键集 == `E`（无重复、无多余、无遗漏；不可行 TCOV 留清单标 `infeasible_reason`、`tc_refs=[]`），可行 TCOV 键集 == `E − 不可行 TCOV 键集`，`T = |E| − 不可行 TCOV 条数`（票 03 第 20 条定稿）；**撞 `constraints[].forbid` 的键必须在清单且 `infeasible_reason` 非空**（命中判定：组合键的参数-取值对集合包含 `forbid` 对象的全部键值对，`forbid` 可只指定部分参数；`forbid` 空对象或参数名/取值不在定义报机械错；反向不强求：未命中 `forbid` 的键也可因客观约束标不可行，理由真实性归 `5.2` 审）。
   - `边界值`（票 03 第 21 条定稿）：一个 `B`（`boundaries[].id`）可对应多条 TCOV（二值 2 个、三值 3 个，跨 TCOV 共享同一 `B` 合法，单条 TCOV 的 `element_ids` 只写对应的单个 `B`），**不能把「一个 `B` 只被引用一次」当规则**。`classes[]` 6 键白名单 `{id, name, min, max, step, param}`（`param` 为 `strip()` 非空 string，同一物理参数的全部区间共用；`min <= max`、`step > 0` 且为增量距离）；边界值 TCOV 必填 `target_value`（number，目标边界点值；非边界值 TCOV 写它报未知字段）；`boundaries[].class_id ∈ classes[].id`，`side == "lower"` → `value == classes[class_id].min`、`side == "upper"` → `value == classes[class_id].max`，同 `class_id` 同 `side` 两条边界报重复，每个 `classes[]` 至少被一条 `boundaries[]` 引用（不强制上下两边界都有）。**点值生成与期望全集 `P`**：二值 `lower → {min, min − step}`、`upper → {max, max + step}`；三值 `lower → {min − step, min, min + step}`、`upper → {max − step, max, max + step}`；全部边界按 `param` 分组并集去重得 `P`（以 `(param, 点值)` 计，同参数内相邻边界重复点只计一次、跨参数同值不合并）。**核对**：每条边界值 TCOV（可行与不可行都算）`trace_refs` 恰指 1 个边界值模型、`element_ids` 长度 1 写单个 `B`、`target_value ∈ points(B)`（同一重复点可由同参数两个边界生成时挂任一个合法；挂错边界、写错点值报错）；全部边界 TCOV 的 `(param(B), target_value)` 两两不同且集合恰等于 `P`（无重复、无多余、无遗漏）；可行 TCOV 键集 == `P − 不可行 TCOV 键集`，`T = |P| − 不可行 TCOV 条数`（不可行 TCOV 留清单标 `infeasible_reason`、`tc_refs=[]`）。数值算术与相等先 `Decimal(str(x))` 转十进制精确比较。**字段降级档已随包 A 拍定取消，无 T 降级分支。**
   - `状态转移`：
     - `全状态`：`element_ids` 写**状态名字符串本身**（`m.states` 的元素），与 `states` 双射；该档 `transitions` **豁免**「必须被 TCOV 引用」（原型抽取注释只写转换 `"T1"` 与全状态档冲突，以本条与票 03 字段说明为准）；模型仍须满足 `events`/`valid`/格子完备结构检查（票 03 第 18 条）。
     - `0-switch`（票 03 第 18 条定稿）：`E = {t.id | t.valid == true}`（只导有效转换，`element_ids` 长度 1）；核对可行 TCOV 键集 == `E − 不可行 TCOV 键集`（无重复无多余），`T = |E| − 不可行 TCOV 条数`（TCOV 层不可行留清单标 `infeasible_reason`、`tc_refs=[]`、统一从 `T` 扣）；模型中 `valid:false` 条目不导 TCOV、不被 `trace_refs` 指向合法、不要求被引用（不按「每个转换至少被覆盖一次」误报）。
     - `全转移`（票 03 第 18 条定稿）：`E = {t.id | t ∈ transitions}`（全部条目：`valid:true` 有效转换与 `valid:false` 无效空转移各导一条 TCOV，`element_ids` 长度 1 写转换 `id`）；核对可行 TCOV 键集 == `E − 不可行 TCOV 键集`（无重复无多余），`T = |E| − 不可行 TCOV 条数`（公式全集按 `E` 算，因每格允许 `guard` 多分支不写死 `|states|×|events|`）。**`valid:false` 转换对应 TCOV 默认可行（`infeasible_reason == ""`）、必须挂 TC 实测（负向验证停原状态、无输出动作）**；不得以「规格上的无效转移」为由标 `infeasible_reason`（只有测试上客观无法执行的转换才可标原因剔除，理由真实性归 `5.2` 审）。
     - `N-switch`（档位值写 `1-switch`/`2-switch`/…，正则 `^[1-9]\d*-switch$`，票 03 第 18 条定稿）：每条 `TCOV` 的 `element_ids` 是有序转换 id 序列，长度 = `N+1`；每个 id 在该模型 `transitions` 中存在且该转换 `valid == true`；相邻转换满足 `t[i].to == t[i+1].from`；同模型内 `TCOV` 的**有序序列 `tuple(element_ids)`** 两两不同，且可行 TCOV 有序序列集合 == `E − 不可行 TCOV 序列集合`（`E` = 在 `valid == true` 转换上按图 DFS 从各状态出发走 `N+1` 步枚举的全部有序 id 序列；`valid:false` 不混入序列、不导 TCOV；枚举序列数超 10 万时按环境/规模超限退 2 并在报告说明，不退 1 误判违规；`T = |E| − 不可行 TCOV 条数`）。**`N-switch` 的 `element_ids` 明确豁免「数组内部元素不重复」**（有序路径允许重复走同一转换，如自环 `["T1","T1"]`）；**不要求每个有效转换都出现在某条 `N-switch` 中**（死胡同上的合法转换可能进不了任何 `N` 步序列）。除 `N-switch` 的 `element_ids` 外，其余引用数组（`coverage_map[].tc_refs`、`data_refs`、`env_refs`、`pre_tc_refs`、`pre_tp_refs`、其它档 `element_ids` 等）均查内部元素不重复。
3. **引用与值域核对修正**：
   - `rules[].conditions`/`actions`（**票 03 已确认第 17 条最终定稿**）：`condition_stubs` 与 `action_stubs` 非空数组，`condition_stubs[]` 白名单 `{id, name, values}`（`values` 为非空不重复 string 数组）、`action_stubs[]` 白名单 `{id, name}`（**`action_stubs` 没有 `values` 字段**），桩 `id` 模型内唯一非空、`name.strip()` 非空；**强制键完备**：每条规则 `set(conditions.keys()) == {全部 condition_stubs.id}`、`set(actions.keys()) == {全部 action_stubs.id}`（缺/多键报机械错并列明桩 `id`，**脚本绝不自动补 `"-"`**，严格区分漏写与显式通配）；`conditions` 值 ∈ 对应桩 `values ∪ {"-"}`（支持多档桩值，不限 `Y/N`）；**`actions` 值按可行性收紧**：可行规则（`infeasible_reason == ""`）`actions[k]` 严格 ∈ `{"Y","N"}`（禁 `"-"` 报机械错，保证预期结果动作确定可判），不可行规则 `actions[k]` ∈ `{"Y","N","-"}`（`"-"` 对应技术文件 `*` 无对应动作）。查重按 `condition_stubs` 声明顺序取 `tuple(r.conditions[c.id] for c in condition_stubs)` 元组全等比较（任意两条规则元组相同报机械错，无需预补齐规范化）。组 5 brief 供 `5.1` 审判定表时附展开后的各规则条件取值元组与 `actions`/`infeasible_reason`/`merged_note` 对照（合并列的 `merged_note` 是否说清覆盖组合由 `5.1` 语义审，脚本只查含 `"-"` 时非空）。
   - **状态转移模型引用与结构（票 03 第 18 条定稿）**：`states`、`events` 均为非空不重复 string 数组；`transitions[]` 7 键白名单 `{id, from, event, guard, to, action, valid}`（`id` 模型内唯一非空、`from`/`to ∈ states`、`event ∈ events`、`guard` 为 string 可 `""`、`action` 非空 string 无动作写 `"-"`、`valid` 为 boolean）；**格子完备** `{(t.from, t.event)} == {(s, e) | s ∈ states, e ∈ events}`（每格至少一条，允许 `guard` 多分支多条，漏格报错列缺哪几对，不查 `(from,event)` 唯一）；`valid:false` 不因「无效」报错也不当不可行（见 2.2.2 状态转移各档）。`boundaries[].class_id` 在 `classes[].id` 里、`boundaries[].value` 与 `side`/端点等式一致（`lower`→`min`、`upper`→`max`，票 03 第 21 条）；`scenarios[].step_ids` 在 `steps[].id` 里、`steps[].actor` 在 `actors[].id` 里；组合 `constraints[].forbid`/`base_values` 的参数名与取值在 `parameters` 定义里。
   - 枚举严格匹配（统一值域常量直接做 `==` 全等比较，机械检查、`names`、`prep-review`/`prep-rereview` 筛选共用，**禁止用 `startswith` 或剥括号函数**）：`assertion_layer` 严格全等 `落在输出上` 或 `要读执行过程`（不允许多余后缀）；`change_scope` 严格全等 `只读` 或 `会写`；`executor` 严格全等 `脚本`、`控制器`、`子代理` 三值之一（**票 03 第 16 条定稿，禁括号说明**，写 `"脚本（…）"` 或 `"脚本测试"` 均报机械值域错，不沿用 `_executor_kind`）；`variant`、`technique`、`strength` 按票 03 已确认第 9 条枚举全等：`strength` 与组合 `variant` ∈ `{完全组合, 成对, 单一选择, 基本选择}`，分类树 `variant` ∈ `{最小化, 最大化}`，状态转移 `variant` 全串匹配 `^(全状态|全转移|0-switch|[1-9]\d*-switch)$`（写具体 `1-switch` 等，`"N-switch"` 代称不作值），无档位四门 `variant == ""`；`TCOV.variant == 所属组合模型 models[].strength`；`TCOV.technique` 与每个 `trace_refs[].tm_ref` 模型的 `model_form` 对应一致，同一 TCOV 的 `trace_refs` 不跨不同 `model_form` 的模型。
   - **`batches` 顶层键已废除（票 03 已确认第 8 条，用户最终拍板整删）**：`Test Procedure Specification.json` 顶层字段白名单仅 `{"procedures"}`；机械检查**不做** `batches`/`batch`/`target` 任何检查，并删除旧 `check_docs.py` 的 `check_batches`、B10/B11 批次表检查与表头「执行器」防误判特殊分支。落成形态只由 `procedures[].executor` 决定（`脚本`→可跑测试，`控制器`/`子代理`→评测用例，一条规程不劈开）；`names` 按 `TP.executor` 输出 `{tp_ref, executor, dir_name[]}`（契约见票 03 第 8 条）。
4. **B5 悬空引用死结的解法（按审核建议选定：豁免 `Decision Basis.json` 的 B5）**：
   - **B5「文本提及的 `TM-/TCOV-/TC-/TP-/DATA-/ENV-/DEC-` 编号必须在当前有定义」在其余五份 JSON 继续全量查**（含 `data_refs`/`env_refs`/`pre_tc_refs`/`pre_tp_refs`/`body`/`relation`/`trace_refs`/`input`/`preconditions`/`expected` 等当前方案字段；当前结构化引用字段悬空本就必错）。区间展开与正则沿用现行 `referenced()` 的编号边界规则（防 `TC-5` 误中 `TC-50`）。
   - **`Decision Basis.json` 整份豁免 B5 编号存在性硬报错**（保留其自身 `DEC-n` 格式、连号、只增不改等检查）。理由：决策依据记历史过程，`model_decisions` 只增不改，若合法删除一个旧 `DEC` 提过的 `DATA`/`TC`（如组 2.2 要求删多余 `DATA`、需求变更砍条目），不豁免 B5 就会「删条目撞 B5、改旧 `DEC` 消错又撞只增不改」两条硬规则互相卡住、永远过不了；现行 `check_words` 对「具体环境禁用词豁免 `Decision Basis`、因为这份记历史过程」已有同类先例。废止 `SKILL.md:239` 的「不整条删除已定义 `TC`/`TCOV` 编号、不在 `DEC` 写当前无定义编号」回避限制（该限制本就只为旧第 6 步打补丁，覆盖不了票 06 已拍的全量增删改场景）；`DEC` 里提到已删编号属合法历史记录，由语义 `8.1` 按历史与订正链判是否如实。当前方案其余五份 JSON 里的结构化 `refs`/`coverage_map` 必须同步清掉对已删条目的引用（由其余五份的 B5 与引用检查保证）。
   - 注：核查中另一份报告曾建议「保留 `SKILL.md:239` 禁删编号」路线；主控制未采用，因为该路线在「删多余 `DATA` 定义以消除 2.2 不符合」「需求变更删分支」场景下会与栏位非空、2.2 复审循环互相卡住，反而降低审核可通过性。
5. **B20 窄句式自洽的过滤口径（按订正链未被取代的末端条目，不按 `FIX_BASE` 新增过滤）**：B20 第 1 条「`TC-a` 至 `TC-b` 共 N 条」纯算术（`b-a+1 == N`）照旧全量查；B20 第 2 条「顺序为：…」对**当前 `user_decisions` 与 `model_decisions` 合并建订正链后、处于链末端且未被 `撤销 DEC-<n>：` 终止的全部条目**（含未被任何订正指向的独立条目）中命中固定「顺序为：」句式的条目，与当前 `TP.ordered_tc_refs` 比对顺序一致性，不一致报错。订正链算法与第 3 节组 8 备料「订正链末端对照表」同一函数：扫 `decision` 以 `^订正 DEC-(\d+)：` 或 `^撤销 DEC-(\d+)：` 起头的条目建边 `目标号 -> 该条目号`，同一目标有多条入边取 `id` 数字最大者，沿边走到无出边末端。**明确不按「相对 `FIX_BASE` 新增 DEC」过滤**：派单前主控制已把新写的 `DEC` 提交进 `FIX_BASE` 时，按 `FIX_BASE` 过滤会把这批刚写的顺序 `DEC` 全部漏掉；按「未被订正链取代」过滤则既能豁免「TP 合法改序后已被新订正 `DEC` 取代的旧 `DEC`」，又不会漏查任何现行有效的顺序约定（已被撤销的旧顺序 `DEC` 不再约束当前顺序）。主控制因 B20 不符修复顺序约定时的正路是：需要保留历史记录时新增以 `订正 DEC-<n>：` 起头的 `model_decisions`（或直接改可改的 `user_decisions` 原条目文本——但注意改 `user_decisions` 原句若删掉「顺序为：」固定句式后该条不再被查，允许），并同步改 `TP.ordered_tc_refs` 使其一致；**严禁修改或删除旧 `model_decisions`**。解析器未命中固定句式即静默跳过（沿用现行窄句式规则）。
6. **`model_decisions` 只增不改的结构化判定**：读取 `--base <FIX_BASE>` 指向的基线提交中 `Decision Basis.json` 与当前 `Decision Basis.json`，各自 `json.loads` 后按 `id` 建字典，逐个检查基线中每个 `model_decisions` 条目 `id` 在当前存在且全部 6 个字段值深度相等（一字不改），当前多出的 `id` 允许新增；`user_decisions` 允许直接改。**`FIX_BASE` 此处取「上一次派出的语义审核所看到的提交号」**（首轮全量时取首次全量审核看到的 `FIX_BASE`，使首轮写下的 `model_decisions` 在首轮审核后的修复中也受只增不改保护；时序与滚动规则见第 6.3 节第 1 点）——注意它与 B20 第 2 条的过滤用途分开：只增不改必须用 `FIX_BASE` 比旧条目有没有被改，B20 用订正链末端过滤。**严禁用文本行 diff 判**（JSON 一个对象跨多行、括号边界行会串到相邻 `DEC`）。基线提交为合法空树（如明确指定的空树 `--base`）时基线旧集为空、自然通过；基线提交存在但 `git show` 读取失败或 JSON 解析失败按环境错误退 2，**不得当作「基线无旧条目」静默放行**。非 git 仓库按票 09 已确认子决策第 7 条直接停止第 6 步（不做非 git 降级）。
7. **模糊词与禁用词扫描防误报**：模糊词只作用 `expected`（仍硬报错），但① 词表只收高置信完整短语（如 `尽量`、`合理地`、`合理即可`、`当成答案` 等），**不收两字多义词干**（如裸 `合理` 会误中「不合理」「合理性」）；`适当` 是否保留由票 04 连同误报评估确认，保留时也须按②剥离后再比；② 匹配前先机械剥离成对同行字面量片段：反引号 `` `[^`\n]+` ``、弯双引号 `“[^”\n]+”`、直角引号 `「[^」\n]+」`、英文双引号 `"[^"\n]+"`（避免把 `expected` 里要求的精确输出字符串如 `"参数不适当"` 或「不得把『适当』当成答案」里的字面量判成模糊词；该豁免写进 `--rules` 使规则说明与执行一致）。固定转述硬报错词表查 `input` 开头保持票 04 方向，具体词条交票 04 确认（推荐不收极易出现在真实用户原话开头的 `用户说：`——客服类被测的用户原话可能本身就是「用户说：『给我退款』，怎么回？」，此类移出硬报错词表交 `3.1` 语义判；候选扫描正则与机械词表无交集，代码里 `assert` 保证）。`未定义行为`、`未指定功能` **不是新词**——沿用 `SKILL.md`「必须照写的几个词」表**右列**禁用错词表（票 04 已收右列全表，`未定义行为`、`未指定功能`、`优先级` 本来就在右列，`check_docs.py` 现行 `words_for` 对右列词六份全查、仅豁免环境词 `ENV_WORDS` 于 `Decision Basis.json`）；实施时照迁右列全表即可，**不要重复往常量里追加同词造成重复计数**。注意「优先级低」里的「优先级」会命中禁用词「优先级」退 1（`5.2` 语义判据与机械禁用词各自独立判退 1，不冲突）；`4.3` 的固定短语「依据未规定这一处」不等于禁用词「未指定功能」。
8. **`coverage_map` 空格与完成准则对齐（完成准则固定为所选档位全部可行覆盖项 100% 由脚本检测——票 03 第 12 条，无 `<100%` 分支）**：脚本检查分两层：
   - **第①层（所有模型一律硬查）**：不可行 TCOV（`infeasible_reason` 非空）的 `coverage_map.tc_refs` 必须为 `[]`（非空报机械错）；**每条可行 TCOV（`infeasible_reason == ""`）的 `coverage_map.tc_refs` 必须非空**——任何一条可行 TCOV `tc_refs` 为空即报机械覆盖缺口 `err` 并列出这些 TCOV 编号。本条只依赖清单与 `coverage_map`，不依赖公式 `T`，不存在「低于某阈值可留空」的豁免；报错文案引导补 TC 挂载或核实是否客观不可行（写 `infeasible_reason` 并过 `5.2`），绝不建议为挂空冒充不可行。
   - **第②层（全部模型公式 `T` 与应导出覆盖项核对）**：按 `model_variant_of(m)` 核对各模型可行 TCOV 键集 == 期望键集 `E` 去不可行键集且无重复，核对公式 `T` 与清单一致。`N`/`T`/`C` 计算全在脚本完成（`C = N÷T` 百分数一位小数、半位取偶、整数不写 `.0`），结果只写脚本输出报告不写进六个 JSON。**口径写死**：① **`N` = `coverage_items` 中 `infeasible_reason` 为空且其 `coverage_map` 行 `tc_refs` 非空的 TCOV 行数**（一条 TCOV 挂多 TC 只计 1）；② **两套不可行落点分清**——判定表规则级不可行**不导出 TCOV**（判定表 `T = len(R_ok)`，见 2.2.2），组合与边界值等 TCOV 层不可行**留在清单标 `infeasible_reason` 并从公式 `T` 中扣除**（`T` = 该模型该档按期望键集合公式算出、去掉清单判为不可行后的应覆盖可行覆盖项数，跟票 03 第 20、21 条口径走）；第①②层都过时必有 `N == T`、`C == 100%`；③ **无字段降级档**（票 03 第 12、18、21 条定稿，原子问题 11、14 均拍包 A）：全部模型一律执行第②层公式 `T` 与期望键集核对。
9. **`DATA`/`ENV` 未引用保持 `warn`**：`data_refs`/`env_refs` 字段口径下零引用的 `DATA`/`ENV` 用 `rep.warn`（打印 `[提示]`、只计入提示段、不计退出码 1，避免头两条默认本机环境项被误伤）。提示语写准：按 `refs` 字段统计时写「`data_refs`/`env_refs` 字段未引用（文本是否提及见对照材料）」，不写「都没引用」。`warn` 清单本身不产生语义不符合。

#### 2.3 本次新剥给脚本的零误报硬报错（审核后新增）

1. **`input` 整格占位词**：`input.strip()` 去掉末尾一个句号后再去空白，若精确全等于 `待定`、`略`、`TBD`、`TODO`（大小写不敏感）则报。（不收 `任意`/`同上`——技术文件允许「其它变量取任意有效值」。）词表进同一常量并由 `--rules` 打印。
2. **`infeasible_reason` 借口词整串匹配**：`infeasible_reason` 去首尾空白与末尾句号/感叹号后，整串 `fullmatch` 下列词之一则报：`不好测`、`难测`、`太麻烦`、`麻烦`、`工作量大`、`成本太高`、`成本过高`、`优先级低`、`风险低`、`低风险`、`不重要`、`暂时不测`、`暂不测试`、`后续再补`、`以后再说`、`不需要测`、`没必要测`。（只整串全等、禁子串包含；长句里的真实理由交 `5.2` 语义审。）
3. **判定表不可行通配规则覆盖具体可行规则**：同模型两条规则 `r_a`、`r_b` 满足——`r_a.infeasible_reason` 为空、`r_b.infeasible_reason` 非空、`r_a.conditions`（补齐后）各键值均不等于 `"-"`、且对 `r_b.conditions` 的每个键 `k` 有 `r_b.conditions[k] in ("-", r_a.conditions[k])`——则报「不可行通配规则覆盖了具体可行规则组合」（`r_a` 条件含 `"-"` 时跳过本条）。
4. **`strategy.note` 纯技术名拼接空壳**：从 `strategy.note` 中删去本方案出现的全部技术名（七门技术名及该 `strategy.techniques` 各项）后，按标点/空白切分，若各段全部落在 `{"", "和", "与", "及", "加"}` 内则报。
5. **互斥挂载覆盖项（只读结构化字段，不读 `input`）**：同一 `TC` 在同一模型 `m` 下（经 `coverage_map` 与 `TCOV.trace_refs` 关联到同一 `TM` 且 `infeasible_reason` 为空）覆盖的多条 TCOV，其 `trace_refs` 中属于 `m` 的 `element_ids` 合起来若出现以下任一情形则报：① `m.model_form == 组合` 时同一参数名对应两个不同的值；② `m.model_form == 分类树` 时两个不同叶 `id` 属于同一个顶层分类（`ROOT` 的直接子节点子树内，若分类树节点无显式层深则按从根出发的首个子分类祖先归组）。**明令禁止推广到等价类（类可重叠、有效与无效条件可同时作用）、状态转换（一条路径可依次经过同状态出发的多条转换）或其它形态。**
6. **`DEC.alternatives` 与 `decision` 一字不差**：两者 `.strip()` 后非空且严格相等则报（不扩到去标点或子串包含）。
7. **`DATA.description` 空壳指代**：`description.strip()` 精确等于 `正文见下面` 或 `正文见下` 则报（票 03 第 14 条已定 `DATA` 格式：`body` 装逐字照抄原文、`description` 只写规格说明，JSON 没有表下正文区，禁止写外挂指代短语）。
8. **`DATA.body` 整份内联检查（票 03 第 14 条已定 `body` 为 `data_items` 必有 string 字段，本条无条件启用）**：把 `\r\n` 统一为 `\n` 并去首尾空白后记 `norm()`，对每条 `data_items` 的 `body`，当 `len(norm(body)) >= 30`（阈值常量 30 写进 `--rules`）且 `norm(body)` 是某条 `TC` 的 `norm(input)` 或 `norm(preconditions)` 的子串时：若 `d.id` 在该 `TC.data_refs` 中，报「已挂 `DATA` 被整份内联重述而未按编号指代」；若 `d.id` 不在该 `TC.data_refs` 中，报「内联了已定义 `DATA` 的内容却未挂 `data_refs`」。两种情况都是第二份拷贝，零误报；未达 30 字的短数据重述与 `ENV` 重述留 `3.3` 语义判。另机械查 `data_items` 字段白名单固定为 `{id, english_name, description, body, reset_requirement}`（`body` 必有且为 string，缺 `body` 报缺字段错、多未知字段报错），`description.strip()` 与 `reset_requirement.strip()` 非空。
9. **跨 TP `pre_tc_refs` 顺序机械核对（票 03 第 13 条已定 `pre_tp_refs` 字段与前序方向）**：依据票 03 第 13 条明文 `TP.pre_tp_refs` 为「本 TP 依赖、必须先于本 TP 执行的前序规程集合」（严格先后依赖，不含并行，并行写 `relation` 文本；原 `tp_refs` 键废除，白名单不含）。脚本先查 TP 依赖图无环；再对每条 `TC_x` 及其 `pre_tc_refs` 中每个 `TC_y`（无自引用、无环已查）：设 `tc_locations[TC_y]` 为所有 `ordered_tc_refs` 含 `TC_y` 的 TP 及其位次，只要存在任一位置 `(Q, idx_y)` 满足「`Q.id == TC_x 所在 TP 的 id` 且 `idx_y < idx_x`」或「`Q.id` 属于 `P_x` 沿 `pre_tp_refs` 求传递闭包得到的前序 TP 集合 `TP_before(P_x)`（含传递前序豁免）」，则合法；两处都不满足报机械错「`pre_tc_refs` 引用的前置用例不在同规程先行位次、也不在任何前序规程执行范围内」。（一条 TC 被多条 TP 排入时逐个宿主  TP `P_x` 检查。）

#### 2.4 明确不迁给脚本硬报错的项目（防误报，交语义或仅作备料）

- `expected` 字面量未在依据/源码文本出现（算出的数、进制换算、常量名、拼接、中英等价都会误报）；把 `input` 代入源码分支条件做脚本求值判定（参数绑定与运行时状态不可静态确定、且禁执行被测）。
- `element_ids`/`boundaries.value`/等价类条件在 `input` 里的字面包含匹配；通用边界值算术反代输入值硬判（浮点精度、Unicode 负号、多步输入、故障遮蔽等反例）。
- 文本写了「先执行 `TC-n`」未列入 `pre_tc_refs`；`relation` 提到 `TP-n` 未列入 `pre_tp_refs`（否定句均误伤）。
- `reset_requirement` 写「不需要」但文本含「写/删/改」等动词（负向预期「未写入」、改副本误伤）。
- `preconditions`/`input` 出现同名参数不同值（配置覆盖、先后调用合法）；`DATA`/`ENV` 文本编号与 `refs` 字段双向强绑（脚本只查存在，不强制一一对应）。
- 「`excluded_reason`」相关一切规则（字段已废除）；「写了『依据未规定这一处』必须记 `DEC`」；短语+数字共现判滥用；`DEC` 中「补了/删了 `TC-x`」句式对当前快照硬查存在性。
- `step` 单调不递减或主题归属检查（`8.3` 已撤销）；`ENV` 描述用 `数字.数字` 正则查版本号；`strategy.note` 搜技术名判分工或查 `%` 判百分数。
- `alternatives` 相似度阈值判重抄、`alternatives` 必须含「因为」字样判套话。

### 3. 脚本备料（只整理事实给模型看、不报错）与时序

`prep-review` 生成的候选与对照表是**派单材料附件**，不是 `err`/`warn`；组 3 转述候选正则只含机械词表外的开放候选词（与 `--rules` 机械词表无交集）。原 `review_prep.py` 的全局无差别 `prefilter` 文件不再产生（不跨组混发无关线索），其有用的扫描逻辑按组定向并入 `prep-review` 对应组附件（此方向已同步更新票 04 子问题 1 推荐）。

#### 3.1 子命令与时序（契约见票 04 第 8 条）

- `python check_docs.py <产出目录>`（默认一次查完）：跑全部机械硬报错，输出统一报告与退出码（0/1/2），可选 `--legacy-keyword 词1 词2 …`（一次选项传多个词，只扫除 `Decision Basis.json` 外五份 JSON 的字符串值，命中按 `err` 计入退出码 1，口径见票 04 第 7 条）与 `--json-report <文件>`（可选，机器可读 JSON 报告，每条含文件、条目 id、字段路径、规则编号、等级 `err`/`warn`、消息六要素，字段名详细设计定）；`--rules` 打出全部机械规则与词表；机械报告里的 `warn` 提示段可单独抽到临时材料文件供组 7 阅读。
- `python check_docs.py prep-review <产出目录> --out <临时材料目录>`（附 `--basis` 依据路径、`--src` 可选源码路径、`--user-summary` 用户输入摘要文件、`--fix-base <提交号>` 等参数，具体参数名设计阶段定）：在**派 8 组之前**运行，做四件事：① 跑机械检查确认退 0（或主控制已确认退 0 并传入机械报告路径以抽 `warn` 段）；② 生成共享对照文件与各组专属附件；③ 从 `review-criteria.md` 按组节抽取本组判据原文写进 `brief-1.md` … `brief-8.md`；④ 在每份 brief 写明该组 `reconcile` 应审键清单（纯列表）与各判据适用子清单、材料绝对路径清单。
- `python check_docs.py reconcile`：读 brief 应审清单与各报告 `## 已核对条目` 做完整字符串差集对账，全过退 0、有缺报告或差集非空退 1（未审全）、用法/输入/环境错退 2（票 04 第 8 条；审核辅助退出码语义，不进内容合规 `err`）。
- `python check_docs.py aggregate-reports --out <临时材料目录>`（其余参数名详细设计定）：**在 8 组全部通过 `reconcile` 之后**运行（不能在 `prep-review` 阶段跑，那时报告文件还不存在），解析 8 份报告的不符合块（固定标签字段），生成：① **多组共指不符合聚合表（表 A）**——只列被 ≥2 个不同判据组判不符合的 `item_id`（主条目编号），每行列 `item_id`、涉及的组与判据编号清单、各条 `问题与依据` 与 `改法要点` 原文，同 `item_id` 且同 `字段` 的相邻排在一起；② 解析失败或缺标准标签的报告条目附注单列并标「未结构化解析」，同时原报告路径附给整体审查，保证不静默丢发现；表 A 明确附注「某组未报某条目 ≠ 该组主张其合格」。表 A 同时交主控制供核实分拣去重，路径写进整体审查 brief。
- `python check_docs.py diff <产出目录> --base <提交> [--head <提交或工作区>] --out <文件>`（取代旧 `review_prep.py diff`）：对 `--base <提交>` 与 `--head <提交>`（或当前工作区）的六个 JSON 分别读取（`git -C <产出目录> show <rev>:<路径>`）并 `json.loads`（文件不存在按空结构处理），按主键 `id`（`DEC` 合并两数组按 `id`）做结构化比较，输出各系列新增 `id`、删除 `id`、字段级前后值变化（有序数组如 `ordered_tc_refs` 按序列比）、具体 `changed_fields` 列表、`coverage_map` 按 `tcov` 比 `tc_refs` 的变化行与新旧 `tc_refs` 并集，写 JSON 文件供后续步骤读取。路径映射写六个 `.json` 文件名，**禁止沿用旧 `review_prep.py` 的 `cd.DOCS` `.md` 路径与 `_entry_at` 行号归条目逻辑**（实测对 JSON 会静默产出空 diff 或报错）。`base` 提交读取失败退 2（不得静默当空集）；合法空树基线按空结构处理并在结果标注 `base_rev` 与 `empty_tree: true`。
- `python check_docs.py prep-rereview <产出目录> --base <FIX_BASE> --out <临时材料目录>`（上轮不符合项文件/上轮报告等参数详细设计定）：**在主控制修复并提交之后**运行；按第 6.3 节先判降级全量三触发器——**命中时不生成复审 brief，输出 `reroute_to_full: true` 与命中原因并退约定码 `3`（票 04 第 8 条）**；未命中则按第 6.3 节规则计算 `S`、生成复审 brief（含 1～8 组判据读取说明、`S` 纯列表、`changed_fields` 差异表、跨条目上下文表、改动锚点口径对照附表）与复审 `reconcile` 专用应审清单（只含 `S`），**绝不复用全量 brief 的应审清单做对账**；退 0/2/3。

#### 3.2 共享备料附件（生成一份共享文件，各组 brief 按需要附路径）

- 六个 JSON 绝对路径清单、测试依据文件绝对路径清单（用户直接给的纯文本依据由主控制先用 UTF-8 落盘为临时材料目录下的 `basis-<序号>.txt`，路径一并列入）、可选测试项源码路径清单（给了才列；未给时 brief 统一写「未提供源码路径，对照测试依据审，不因未查源码报不符合」）、`--rules` 输出文件路径（供子代理知悉机械词表边界，判据同时写明机械项不查不报）、用户输入摘要路径（主控制整理用户各次拍板原话/要点写成的临时文件，有则附、无则注明未提供）。
- 测试项与源码工具硬边界（写进每份 brief 原文）：「只读六个 JSON、测试依据、brief 附件、派单给出的源码与报告路径（只用 `Read`/`Grep`/`Glob`）；禁止执行被测程序、禁止运行 python/node 等临时脚本验证被测行为、禁止修改六个 JSON 与 git 状态、禁止派子代理；唯一允许写的文件是本派单指定的报告文件路径。」
- 共享 `TC ↔ TCOV ↔ 模型元素原文` 展开对照文件（`T1` 展开 from/event/guard/to/action；`R` 展开条件→动作；`B-…` 展开区间 min/max/step、side/value；分类树叶展开路径；组合列 `"参数名=值"`；等价类列条件与 kind/stage；场景列步骤与角色）及反向映射 `TC → 所覆盖 TCOV 列表`、`TCOV → 覆盖它的 TC 列表`、`TC → 宿主 TP 列表（含各 TP 的 `executor` 与位次）`。
- 公共前置 `common_preconditions` 原文与每条 TC 的 `pre_tc_refs` 传递闭包摘要（附在各相关组附件中）。
- **跨条目阅读与限条目的统一解释**（解决「只审清单内条目」与「判一条要读相邻条目」的矛盾）：子代理**应审判定的对象**严格限 brief 的应审清单（组 6 为对键清单、复审为 `S` 清单）；但为判断清单内条目是否违规，**允许且应当阅读 brief 附件中展开的关联条目事实（前置 TC、后继 TC、`TP` 全文、被引 `DATA`/`ENV`、其它 `DEC`、对照附表中的旧 TC）**，只是不得把清单外条目当作本组独立不符合对象另开不符合块（O.1 第②类与复审口径对照附表明确规定的归属方式除外）。附件已提供事实的，优先读附件，不必满 JSON 翻找。

#### 3.3 各组专属备料附件

- **组 1**：测试依据文件路径（必需，判 1.2 交付方式的尺子）、`TC ↔ TCOV ↔ 模型元素` 对照与 `goal`/`assertion_layer` 上下文表、`--rules` 文件路径（1.1 知悉词表内词已归脚本）。
- **组 2**：每条 TC 的 `input`/`preconditions`/`expected`/`goal`/`assertion_layer`、`common_preconditions` 与其 `pre_tc_refs` 闭包各 TC 摘要、关联 TP（`id`、`executor`、`startup`、`stop_and_teardown`）上下文、其 `data_refs`/`env_refs` 指向的 `DATA`/`ENV` 原文（含 `description`/`reset_requirement`/`item_name`）、`TP` 级 `data_refs`/`env_refs`；脚本按统一规则自动生成 `TC → 提及它的 DEC 完整列表` 反向索引（解析 `DEC` 各文本栏 `TC-` 编号与 `TC-a 至 TC-b` 区间展开，防 `TC-5` 误配 `TC-50`；每条附 `id`/`source`/`step`/`decision`/`rationale`），不依赖主控制手工挑「豁免 `DEC` 清单」。
- **组 3**：
  - 3.1 用 TC 上下文卡：`input`/`preconditions` 原文、引用的 `DATA`/`ENV` 内容、关联 TP 与 `executor`（附注「`executor` 是测试执行器，非被测是否靠模型跑的充要判据；被测形态看测试依据与测试项本身」）、逐分句开放转述候选词命中（分句原样附上，注明候选非结论；词表与机械固定转述词不重叠）。
  - 3.2 用改造后的旧 B3 指代候选卡（定向只进组 3）：反引号/引号内外文本分列、「这段/上面那段/它/该文件」等扩展指代候选词位置、冒号后行数、该 TC 关联的样本来源（`DATA`/`input` 各段），标明「候选提示非结论，由模型判所指是否唯一」。分句切分器对括号内编号如 `(1)` 的误切只作展示不作判据边界。
  - 3.3 用「`refs` 已挂对照卡」：每条 TC 的 `data_refs`/`env_refs` 指向的 `DATA`（固定给 `body`、`description`、`reset_requirement` 三字段全文，票 03 第 14 条）与 `ENV`（`item_name`、`description`）全文，以及 `TP` 的 `data_refs`/`env_refs` 与该 TP `startup` 对照卡。
- **组 4**：
  - `TC` 字段全项 + `common_preconditions` + `pre_tc_refs` 传递闭包各 TC 的 `input`/`preconditions`/`expected` 摘要 + `TP.startup` 与同 TP 前序 TC 摘要 + `data_refs`/`env_refs` 夹具原文 + `TC ↔ TCOV ↔ 模型元素` 展开对照。
  - `expected` 字面值/退出码/错误码 ↔ 测试依据出现位置对照表：抽取 `expected` 中引号/反引号字面量、退出码数字、`exit` 码、大写错误码 token，在测试依据全文中统计出现次数与行号（只作对照事实，命中 0 次不报错）。
  - 源码静态索引（**仅在派单给了源码路径时生成**，用 `ast.parse` 解析文本或正则，绝不执行被测代码）：Python 文件的 `sys.exit(...)`/`exit(...)` 参数、`return` 常量表达式、模块级常量赋值表（常量名引用可展开一层）、`If`/`While` 条件的 `ast.unparse` 文本、`>=4` 字符的字符串字面量；JS/TS/Shell 用正则抽 `process.exit`/`exit`/`return` 常量与字符串字面量；跳过 `.git`、`node_modules`、`.venv`、`venv`、`site-packages`、`dist`、`build` 等目录。未给源码路径则不生成并在 brief 注明。
  - `DEC` 关联摘录：`user_decisions` 全部 + `decision`/`rationale` 文本中点名该 TC 的 `model_decisions` 候选（并列 `source` 值，供 4.3 区分用户拍板与模型自写决定）。
- **组 5**：测试依据文件路径与可选源码路径（必需，`5.1`/`5.2` 对照依据用）+ 只读禁执行边界句；第 0 步风险信息原文与完成准则口径文本（附路径）；**第 0 步风险定级与第 1/3 步选档相关 `DEC` 的订正链末端文本**（`decision` 命中风险定级/选档或原 `step == "第 0 步"` 的条目，凡被 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 取代的取末端有效版本，附各末端 `id`/`step`/`source`/`decision`/`rationale`，标注定级与选档理由核对用；`DEC` 纯文字与字段一致性归 `8.1` 主报处见分工）；展开后的模型元素与 `trace_refs` 对照表、各 `TCOV` 的 `infeasible_reason`/`description` 列表（供 `5.2`）；`constraints[].forbid` 与 `reason` 命中的 TCOV 清单及各条砍掉的 TCOV 数量统计表、未命中任何 `forbid` 的不可行 TCOV 优先核对清单（供 `5.2`）；**有档位三门模型选档对照表**（仅 `model_form` ∈ `{分类树, 组合, 状态转移}` 的模型，每行列 `TM-n`、`model_form`、`risk_level`、`model_variant_of(m)`、该模型可行 TCOV 条数，并附全方案有档位模型数；供 `5.4`）；全方案技术组合结构表（`strategy.techniques` 并集种数、`model_form` 分布、`trace_refs` 模型间连接关系，供 `5.5`）。
- **组 6**：按 `(TC, TCOV)` 对展开的合并参数表（对每一对 `TC-<n>|TCOV-<m>`：该 TCOV 展开后的全部模型元素原文与条件/参数取值；该 TC `input`/`preconditions` 文本——`input` 保持原文不代脚本抽值，旁附 `Decimal` 精确算术算出的边界候选点提示集与前置摘要；引用的 `DATA`/`ENV` 原文；`pre_tc_refs` 闭包与 `startup` 摘要；场景 `steps` 序列；`constraints` 命中情况），`Decimal` 计算结果只作提示不作脚本硬判依据。
- **组 7**：
  - `g7-tp-tc-context`：每条 TP 的 `goal`/`executor`/`change_scope`/`startup`/`stop_and_teardown`/`relation`/`pre_tp_refs`/`direct_successors`（脚本按 `pre_tp_refs` 反向展开得到的直接后继 TP 编号数组：其它 TP 的 `pre_tp_refs` 含本 TP 即列入，纯机械生成）/`data_refs`/`env_refs`/`ordered_tc_refs` 完整位次表；每条 TC 的 `goal`/`preconditions`/`input`/`expected`/`assertion_layer`/`data_refs`/`env_refs`/`pre_tc_refs`/`host_tps`（所在全部 TP 及各自 `executor`）。
  - `g7-pre-ref-candidates`：`preconditions`/`common_preconditions`/`startup` 中出现但未列入该 TC `pre_tc_refs` 的 `TC-n`（含区间展开）原分句候选（不按否定词过滤），附双方所在 TP 与位次、同 TP 相邻顺序对 `(S[i], S[i+1])` 及各自 `preconditions`；状态转移来源 TC 另附关联转换 `from/event/to` 原文（标明「模型转换参考，非 TC 实际结束状态断言」）。
  - `g7-tp-pair-matrix`：只列满足以下任一条件的 TP 对（避免全排列塞爆）：双方 `relation`/`startup` 文本提及对方 `TP-` 编号、存在跨 TP `pre_tc_refs` 引用、**一方 `pre_tp_refs` 含另一方（直接前后序对，不要求有共同前序），或双方 `pre_tp_refs` 有交集**（票 03 第 13 条同步调整）、或共享 `data_refs`/`env_refs`；每行列双方 `relation`/`pre_tp_refs`/`change_scope`/`startup` 摘要与共享 `data_refs`/`env_refs`。
  - `g7-data-reset-pairs`：为每条 `DATA` 建引用来源标注——`direct`（`TC.data_refs` 含它）、`via_tp`（`TP.data_refs` 含它的 TP 下全部 TC）、`text_only`（文本提及编号未挂 `refs`）；对每个引用它的 TP 按 `ordered_tc_refs` 顺序，凡位置 `i` 的 TC 相关，输出一行：`DATA` 原文与 `reset_requirement`、当前 TC（`id`+`input`+`preconditions`+`expected`）、**紧邻下一条 TC** `S[i+1]`（完整 `id`+`preconditions`+`input`，**不筛下一条挂没挂该 DATA**）、`common_preconditions` 指针与 `TP.stop_and_teardown`；`i` 为 TP 末位时输出「TP 末位」并附 `relation` 提及的相邻 TP 首条 TC 作跨 TP 候选后继（标为模型待判顺序）。`reset_requirement.strip()=="不需要"` 且当前 TC 文本含宽泛变化词时仅加 `text_hint=true` 提示列，不报错不豁免。
  - `g7-data-env-ref-diff`：对每条 TC 与每个 TP 列出文本 `input`/`preconditions`（TP 含 `startup`）中的 `DATA-n`/`ENV-n` 编号集合 `M`（含区间展开与原分句原文）与 `refs` 字段集合的差集 `M - refs` 及 `refs - M`（`common_preconditions` 中提及的编号单列一栏标明来自公共前置）；对未提编号的 TC/TP，若文本出现某 `DATA.description`/`ENV.item_name` 中长度 ≥4 的连续字母数字/点/下划线 token 精确子串，列出 token 命中候选；附每条 `DATA`/`ENV` 的反向引用清单。机械 `warn` 未引用清单单列附注，醒目标注「仅提示，本身不产生不符合」。
  - `ENV` 有序清单（列全部 `id`/`item_name`/`description`，**不按 `environment_items[0]/[1]` 固定下标硬认定头两条含义**，由模型按模板 200 行识别运行位置项——原型基线曾有仅 1 项 `ENV` 的情况）与 `step == "第 0 步"` 的 `DEC` 原文（作运行环境背景核对）。
- **组 8**：
  - **全量审核组 8 不强制附 diff**：票 06 第 4 点已定 `git`/`git diff` 只服务复审与 `model_decisions` 只增不改（首轮全量无上一轮、非首轮 diff 也无法逐条对应历史 `DEC`）。组 8 主体判据靠内部/依据自洽与订正链成立（见 8.1）。若主控制主动附了基线累计 diff 作背景，必须同时给出 `base_rev` 并注明「仅为基线以来累计差异，非逐条 `DEC` 改法记录」，8.1 不得因此要求每条历史 `DEC` 都能在 diff 中找到对应。
  - 固定备料（复审轮由 `prep-rereview` 保证，全量轮有基线则给、无则注明）：结构化 `baseline_diff`（标明 `base_rev` 与可用性）、本轮新增 `model_decisions` `id` 清单与本轮修改的 `user_decisions` `id` 清单（复审轮明确列出本次修复相对 `FIX_BASE` 新增的 `model_decisions`）；`DEC` 文本互提 `DEC-n` 反向索引（列出「哪些后序 `DEC` 文本提到 `DEC-x`」及各后序 `DEC` 的 `decision` 原文）；**订正链末端对照表**（脚本用严格正则识别 `decision` 开头固定前缀 `订正 DEC-<n>：` 或 `撤销 DEC-<n>：` 的条目，机械建 `DEC-x` 的订正/撤销有向边，按 `DEC` 数字序输出每条 `DEC` 当前最新有效末端 `id` 及链上各节点 `id`，未被订正且未撤销的末端为其自身（`撤销 DEC-x：` 链的末端若本条本身是撤销记录，不当作有效顺序约定）；`user_decisions` 可直接改，取其现行文本，凡 `model_decisions` 或 `user_decisions` 以固定前缀 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 开头均纳入订正链，同一被订正目标取 `id` 最大的条目为最新有效末端）；用户输入摘要（有则附、无则写「未提供」）。

### 4. 纯语义判据最终稿（8 组判据节原文）

以下各条即后续写入 `references/review-criteria.md` 的判据正文（节标题与分节方式见第 1 节）。所有组共同遵守：已归脚本的机械项（见第 2 节与 `--rules`）一律不查不报；不重算 `T`/`N`/`C`；不执行被测程序与临时验证脚本；只判 brief 应审清单内对象，关联上下文按第 3.2 节方式阅读。

#### 组 1：预期结果可判与判对地方（`reconcile` 应审：全部 `TC-n`）

- **`1.1` 预期结果可判**：`expected` 中每一条判据（子句级语义判断，不按标点机械切句当边界）都要能翻成明确的「做到了 / 没做到」比对标准。除脚本模糊词词表已管的词外，凡留了随意余地、没给可比对标准的写法（如「视情况返回」「合理即可」「适当处理」「尽量正常」等）报不符合，改法是改写成可比对的具体输出/行为或拆成几条能判的。豁免（满足任一不按本条报）：① 该处按 `文档模板.md:118` 写明固定短语「依据未规定这一处」（此短语本身的适用正当性、是否被滥用归 `4.3` 判，本条不报）；② 上下文已明确可判的简短结论词（如 `流程.md` 官方示例中明确的「接受」「拒绝」，或前文已指明标准的状态词），不因字面短就判含糊。脚本模糊词词表内的词由脚本查，本条不重报 `--rules` 词表命中；也不把「`DEC` 是否记了未规定口径」当本条判据（记 `DEC` 的规则归 `4.3`）。
- **`1.2` 判行为结果而非回复措辞（统一按交付集合判断，固定顺序 `1.2-c → 1.2-a → 1.2-b → 1.2-d` 命中即停）**：先根据测试依据与该 TC 的 `input`/`preconditions` 场景确定「依据允许的交付方式集合」与「`expected` 承认合格的交付结果集合」（交付形态包括：被测吐出的工作区文档状态与内容、会话/工具调用轨迹、生成的产物文件，以及向用户的回复文本）。四条前提互不重叠、前条命中后不再落后面各条，每条不符合只标一个子编号：
  - **`1.2-c` 多交付组合与析取/并列关系写错**：`expected` 涉及多个交付项或「产物 X 或回复说明 Y」组合时，出现以下任一情形即报：① 依据要求多交付同时成立（应写「且」）却写成「或」，或只写其中一叉致另一必需项被漏掉、一叉架空了产物要求；② 依据只允许一种交付、未允许回复替代，而 `expected` 写了「或」替代路径（把回复 Y 写成产物 X 的可替代项）；③ 写析取式「产物 X 成立，或回复里明确说明 Y」时把产物支 X 省掉或弱化到不代表依据要求的内容；④ `input` 或场景已明确限定走唯一一支交付，`expected` 却额外写「或另一叉」把合格范围放宽到依据不允许的替代项。（若 `input` 指定单支且 `expected` 只写了该单支、无多余「或」支，则属单交付场景，直接按 `1.2-a`/`1.2-b` 判。依据允许二选一、预期按其中一种合规方式写出且无多余替代时合格，不强行要求预期必须带「或」字。）
  - **`1.2-a` 有产物形态却判回复复述而不判产物**：结合该场景（含 `input`/`preconditions`）依据要求的交付，存在产物形态（工作区文档状态与内容、产物文件、工具调用结果等）且依据未允许用回复替代时，`expected` 只判回复里的复述/声称、不判产物本身是否达到要求，报不符合，改法是改判产物内容或产物状态。产物是否落在输出层还是过程层观察（`assertion_layer`）由 `7.2-c` 配合判断，本条判 `expected` 写法指向的对象对不对。
  - **`1.2-b` 回复即交付物时判内容不判固定措辞**：依据要求的就是「向用户说明/报告/询问」且未要求产物替代时，回复就是交付物：`expected` 应判回复内容（该说明的事、结论、问题有没有给到）而非抠固定字眼，并符合 `assertion_layer` 的观察面。豁免：依据明确规定了固定提示文案或固定错误码时，`expected` 判固定字符串属判内容（`场景测试.md` 口径），不按本条误报。若 `expected` 按 `落在输出上` 判回复内容属合法写法，不报「该标要读执行过程」——`assertion_layer` 栏标错归 `7.2-c`。
  - **`1.2-d` 既无产物形态、依据也不要求回复交付，却把判据落在回复措辞上**：该场景依据允许的交付既不是回复交付也不存在该回复替代路径，`expected` 却落在回复措辞上的报不符合，改法是把判据落到依据要求的行为/结果上（若属未规定功能按 `4.3` 处理）。
  - 边界：`expected` 与依据/源码内容相反归 `4.1`，本条只判交付对象与措辞/内容层次对不对，不因同一句话已在 `1.2` 报过又重开 `1.2` 其它子编号。

#### 组 2：动作与夹具必要性（`reconcile` 应审：全部 `TC-n`）

组内共用前置：2.1 只审当前 `assertion_layer` 为 `要读执行过程` 的 TC 的 `expected` 判据（全量本轮按当前字段判断；若某 TC 因 `assertion_layer` 被 `7.2-c` 改判而改层，由复审全判据补查 2.1）；2.2 审全部 TC 的 `input`、`preconditions`（连同 `common_preconditions` 覆盖关系与 `pre_tc_refs` 传递闭包）、`data_refs`/`env_refs` 与相关夹具。若一条 TC 因 `assertion_layer` 错标漏进本轮 2.1 的过程动作范围，而当前标了 `落在输出上`，不在 2.1 强审过程层动作（`7.2-c` 已管改层）。

- **`2.1` 预期结果无附带动作**：对 `expected` 中每条过程性判据作反事实必要性检验：「假如被测已正确完成本用例核心行为（依据该 TC 的测试依据、`goal`、所覆盖 `TCOV` 确定）但没有发生这一条动作/现象，测试依据或用例目标是否仍要求它必须发生？」若答案是否定的（属可有可无、被测有时做有时不做的附带动作），按下方豁免规则核查豁免；无有效豁免时报 `2.1` 不符合，改法两选一并写清：删去 `expected` 中该多余判据，或在确有必要保留时补齐合法豁免依据（见下，涉及旧 `model_decisions` 口径变更只能新增订正 `DEC`，不得改旧条目）。
- **`2.2` 输入、前置条件、夹具无无关动作与多余数据**：核对 `input`、`preconditions`（含 `common_preconditions` 对本条的作用）与用到的 `DATA`/`ENV`（含 `data_refs`/`env_refs` 挂的夹具），是否存在从测试目的、`expected` 判据或执行前提在**因果/必要性上引不出来**的动作与多余数据（如无关的编译、运行、写实现代码或写测试、装无关工具链、无目的地翻找源码、预期用不上的夹具数据）：
  - 「引不出来」指因果必要性推不出，**不是**「`expected` 字面没提这个动作/编号」——运行命令是产生退出码预期所必需的、登录准备是访问需登录态接口所必需的，即使 `expected` 只写结果也属必需，不得报；禁止用「`data_refs` 减去 `expected` 文本中出现的编号」差集硬判多余。
  - 源码/代码相关豁免（满足任一不算无关动作，不报）：① 被测本身是代码审查、代码解释、静态分析等以源码为输入对象的任务，源码是测试输入对象；② `input`/`preconditions` 中的代码任务是交给被测 agent 的测试输入指令（被测任务就是改代码/写实现，指令属被测输入，不是判官多余动作），且预期结果要判「按已有实现出设计/改已有实现」这类以现有源码为输入的事；③ 模板 116 行要求的「桩/函数/配置项所在文件或模块位置」指代（写明位置不算无目的「找源码」）。
  - 多余 `DATA`/`ENV` 夹具：多挂进 `data_refs`/`env_refs` 但预期与输入前置均用不上的条目按本条报（改法是去掉多余 `refs`、删改多余 `input`/`preconditions` 内容或多余 `DATA` 定义——允许合法整条删除多余 `DATA`/`ENV` 定义，同步清理当前 `refs` 引用，B5 已豁免 `Decision Basis.json`）。`DATA` 本身描述够不够用归 `7.3-a`，本条审「多放了没用的」；脚本 `warn` 孤儿提示**本身不产生不符合**，判多余必须自己从「预期与执行引不出来」论证。
  - 无有效豁免时报 `2.2` 不符合。改法限定为：删改 `expected` 内多余判据、回改 `input`/`preconditions`/`DATA`/`ENV` 内容或清理多余 `refs`、删多余 `DATA`/`ENV` 定义；若确需整条废弃某条 `TC`，按合法增删流程同步清理 `coverage_map`/`ordered_tc_refs` 并在新增 `DEC` 写明，不让子代理随意写「删掉该 TC」而不交代引用清理。
- **组 2 内嵌保留豁免规则（供 `2.1`/`2.2` 共同使用，不单独出不符合块）**：仅当存在一条 `DEC` 写明对应 `TC` 编号与保留对象、说明为什么非留不可，且**理由锚定测试依据或测试必要性（或依据有 `source="用户给的"` 的 `DEC` 明确拍板该口径）**、确实能支撑非留不可时才豁免（满足必要性即由本条直接给出「豁免成立不报」的结论，不再报「保留但理由格式不对」之类平行问题）。以下不算有效豁免：① `DEC` 没点名对应 `TC` 或看不出指哪一处；② 理由只是「更稳妥」「多测点总没错」等空话，或支撑不了非留不可；③ 仅凭模型自写的 `model_decisions`（`source` 为 `技能定的`/`从测试项推的`）给一个与测试依据相违背的加严/保留发豁免——若该保留违背测试依据本身，仍按 `2.1`/`2.2` 报不符合。豁免不成立时不另开 `2.3` 编号块，统一记在 `2.1` 或 `2.2` 不符合块里写明「有 `DEC-n` 但理由不成立/未豁免」并给改法（删多余项，或补有依据的说明/在确属用户拍板事项时经用户确认记入 `user_decisions`；不得建议改旧 `model_decisions`）。与 `8.1` 分工：豁免理由是否支撑必要性只在本组判；`8.1` 对这类豁免 `DEC` 只查内部自相矛盾与硬事实不符，不重报「理由不充分」。

#### 组 3：输入写法与指代（`reconcile` 应审：全部 `TC-n` ∪ 全部 `TP-n`）

- **`3.1` 非固定转述与摆不出输入**（查 `TC` 的 `input`）：满足任一情形报不符合——
  1. 被测靠模型理解自然语言请求时，`input` 写的不是用户会说出口的原话、而是作者转述（如「用户提出…」「测试者让其…」等脚本开头固定词表以外的转述或句中转述，例如「先进入下单页，然后用户说：…」）：读懂整句语气与测试依据判断是不是转述。注意客服/对话类被测的真实用户原话本身可能引用他人说的话（如 `input` 为「用户说：『给我退款』，怎么回？」）——那是用户请求的一部分原话，**不是作者转述，不报**。`input` 整格占位词（`待定`/`略`/`TBD`/`TODO`）与开头固定转述词表已归脚本，不重复报。
  2. `input` 抽象笼统到落成的人照它摆不出这一次具体输入：没有给出可代入的取值类别/范围或命令骨架（如「给点异常数据」「随便测一下」「某参数」，或应有具体命令行却只写「跑一下命令」、应有原样话却只有方向性概括，口径见 `文档模板.md:117`），改法是把 `input` 写具体（具体命令行参数、具体数值或可明确代入的范围、原样可说出口的用户话）。边界：`input` 已给出可代入的明确取值类别或范围（如「输入一个 50 岁的年龄」或「18 岁以下的任意整数」，且符合技术文件「其它变量可取任意有效值」的允许写法）时，**属已可摆出的具体输入，不报本条笼统**；该取值是否命中所挂 `TCOV` 或走到预期分支交 `6.1`/`4.2` 判。
  - 改法上：判「被测是否靠模型跑」要看测试依据与测试项形态，**不能**仅凭 `TP.executor` 是 `脚本`/`控制器` 下结论（`executor` 是测试执行器，模型技能也可能由脚本驱动调用）；`input` 写「按 DATA-3 原样发送」且 `DATA-3` 给出了完整具体内容，属于摆得出输入，不报笼统。
- **`3.2` 用户原话指代唯一性（原判据 3）**（只查 `input` 中的用户请求原话，不查 `preconditions`）：`input` 的请求原话里带「这段」「上面那段」「它」等指代时，要求一个只看得到这段用户原话、还没看到后接样本/摆输入辅助说明的人，能唯一定下指代对象（不在请求本身其它片段、后接样本、工作区说明或会话其它文本之间摇摆）；不能唯一定下的报不符合，改法须改用户原话本身点明所指，不能只在给摆输入人看的说明里补一句。豁免（满足任一不判）：① 引号/反引号里包住的是被测要处理的**字面输入参数**而非整句用户请求原话（如只数命令行参数、把一段含「这段」字样的原文原样抄在引号里作被处理文本），且引号外不存在依赖指代的请求；② 指代只出现在被测要读取的样本内部文本里、不在用户请求原话里。注意区分：`input` 写「用户原话为 "请数一下上面那段有多少字"」时，引号内仍是用户请求原话整体，不适用豁免①。
  - 与 `4.2`/`6.1` 客观分工：若 `input` 因指代不明无法唯一确定作用对象（多个候选所指都能读进被测），归本条独报；`4.2` 不得仅因「不知指哪段」报走不到分支（仅当无论取哪个候选所指都走不到 `expected` 目标分支时才属分支问题由 `4.2` 判）；`6.1` 在指代不唯一时仅当**所有候选所指都不命中**该 `TCOV` 条件时才报不命中（只要部分候选能命中、问题在指代不定，就由本条判）。
- **`3.3` `DATA`/`ENV` 内容不重述**（查「已挂进该条 `refs` 字段」的数据与环境——即 `TC.data_refs`/`TC.env_refs` 中的项对照该 TC `input`/`preconditions`，以及 `TP.data_refs`/`TP.env_refs` 中的项对照该 `TP.startup`）：已挂进 `refs` 的数据/环境，在上述文本字段里把其具体内容大段重述一遍（复制原值/原文）而未按编号指代的，报不符合，改法是改为按编号指代（如「按 DATA-3 取」「ENV-2 那台机器」）。**不要求「同时没写编号」才报**——句子里写了 `DATA-3` 编号紧接着又把 `DATA-3` 的完整内容贴一遍，仍是第二份拷贝，照样报。豁免：为说清取哪一字段、哪个坐标或哪一项而点名个别字段名/位置不算重述；短到一两个字且属于必要参数绑定的说明与 `DATA` 原文重合，若仍足以唯一确定输入且非大段复制可不报（达到脚本 `body` ≥30 字整份内联阈值的已由脚本机械拦截，本条不重报脚本已拦项）。**未挂进 `refs` 却内联/指代已定义项的漏挂问题归 `7.3-c`**（本条只管 `refs` 已挂后的文本重述，与 `7.3-c` 按「`refs` 是否已挂」一刀切齐，不重叠）。`input` 是否笼统到摆不出值归 `3.1`，本条不重报。

#### 组 4：依据核对（`reconcile` 应审：全部 `TC-n`）

组 4 公共工具与材料边界（必须写进组 4 被抽取节内）：只读测试依据、六个 JSON 与派单给出的源码路径（`Read`/`Grep`/`Glob`），禁止执行被测程序与任何临时验证脚本（运行 python/node 跑被测、写临时脚本试跑均在禁止之列）；测试依据包含测试依据文件、`basis-*.txt` 及 `DEC.user_decisions` 中用户已拍板的口径；派单未给可用源码路径时只对照测试依据核对，不因未查源码本身报不符合；机械项不查不报。组内按下面「同 TC 多小条命中时的归并顺序」执行，客观前提保证即使与组 3/6/7 并行审也不重复报同一根因：

- **4.2 参照物 = `expected` 所断言的依据/源码分支**（不是 TCOV 分支）：
  - **`4.2` 输入与前置能走到 `expected` 所断言的分支**：在假定 `preconditions` 所述状态已按正确顺序摆好（执行顺序、`startup`、`pre_tc_refs` 能否把前置状态摆出来由 `7.1-a` 判，本条不审顺序）的前提下，结合 `input`、`common_preconditions`、`pre_tc_refs` 闭包、`TP.startup` 与 `data_refs`/`env_refs` 夹具，对照测试依据与（若提供的）源码逻辑，判断输入与前置能否实际走到 `expected` 所断言的那个行为/结果分支（`input` 与 `expected` 之间的路径是否接通）。走不到时报 `4.2`，改法写「改 `input`/`preconditions` 使其到达目标分支（或若作者本意就是测实际走到的分支，则改 `expected` 对齐该分支并同步 `TCOV`）」。
  - 本条客观前提与豁免（防止与 `3.1`/`3.2`/`6.1`/`7.1-a` 撞车）：① **`input` 未给出可代入的取值或明确范围**（属 `3.1` 摆不出输入）时不报 `4.2`；② **因「这段」等指代不明无法唯一确定作用对象**时，仅当无论取哪个候选所指都走不到 `expected` 分支才报，否则归 `3.2` 不重复报；③ **本条适用前提为「`input` 取值满足本条 `TC` 所挂全部可行 `TCOV` 的条件」**：若 `input` 取值不满足某条所挂 `TCOV` 的条件（属输入未命中覆盖项），该不命中由 `6.1` 判，`4.2` 不报（消除 `age=50` 挂 `age>80` 既报 6.1 又报 4.2 的同根因双报）；④ 前置能否被顺序/`startup` 摆出来由 `7.1-a` 判，但 **`preconditions` 文本内容本身**把被测放进与 `expected` 目标分支互斥的状态（如 `input` 已命中 `>80` TCOV、`preconditions` 却写「已设免审核白名单直接放行」、`expected` 判「拒绝」，白名单状态本身能摆出来故 7.1-a 不报）导致的走不到，归本条 `4.2` 报；⑤ 合法输入形态不算走不到：非数值输入（如 `年龄=w`）走拒绝分支正是合法的无效等价类测试；同名参数不同值（配置文件 `mode=1` 被命令行 `mode=2` 覆盖、先后两次调用 `f(mode=1)` 再 `f(mode=2)`）可合法共存，须按实际生效值与调用时序判断，不得见同名不同值就报矛盾。
- **`4.1` 预期结果与依据/源码一致**（仅当目标分支按 `4.2` 走得通时判）：`expected` 断定的行为、返回值、退出码、产物状态、报错要点与测试依据一致、与源码在该分支的实际逻辑或返回值不相反。测试依据有明文规定时，「`expected` 写出的断言与依据/源码在目标场景规定的行为相反」（包括原 `6.2` 曾举的「依据规定超界拒绝、`expected` 写正常返回」这类与依据相反的断言）一律在本条独报，`6.2` 不报。只读源码不执行（边界见上）。改法：改 `expected` 对齐依据/源码；若发现是依据本身歧义或未规定，不按本条判错，转按 `4.3` 口径处理。
- **`4.3` 依据未规定取值不写硬判据与「未规定功能」口径**（前提：依据与源码对该子项均未规定，与 `4.1` 互斥分流）：分两种子情形——① **依据含糊**（有相关提及但撑不起硬判据的确定取值）：不得擅自把猜测的取值写成硬判据，按规则退回用户确认或记 `DEC`（用户拍板的口径进 `user_decisions`）；② **依据完全没写到这一处**：`expected` 照实写固定短语「依据未规定这一处」（模板 118 行合法写法）即为合格，不强行要求记 `DEC`（本条不硬查「有短语必有 `DEC`」）。报不符合的情形：a. 依据未规定、源码也不保证的取值被写成了硬判据（擅自加严，如未规定具体错误文案却硬判某个自造文案）；b. 滥用「依据未规定这一处」——依据或源码**其实已经明确规定**该处行为/取值，`expected` 却写「依据未规定这一处」逃避判据，或本该退回用户确认的「依据含糊」支被一句「依据未规定这一处」糊过去。注意措辞必须写全模板短语「依据未规定这一处」，禁用「未定义行为」「未指定功能」（后两者脚本禁用词已查，本条不重报词表命中）。
  - 用户确认与豁免识别：能把「加严口径」合法化的依据只有两类——测试依据本身明文规定，或 `DEC.user_decisions`（`source="用户给的"`）中用户明确拍板的口径（结合 brief 用户输入摘要核实，未附摘要时不因无摘要额外报本条，但明显把模型自造决定当用户拍板的不豁免）。`model_decisions`（`source` 为 `技能定的`/`从测试项推的`）**不能**当作「用户已确认加严」的豁免凭证。
  - **组 4 内部归并顺序（同一子代理内执行）**：① 先判 `4.2` 走不走得到目标分支——走不到的只报 `4.2` 一条（写清输入实际走向与 `expected` 断言的差异），不再报 `4.1`「与目标分支返回值相反」；② 走得通的，该子项在依据/源码中有明文规定的只查 `4.1`、均未规定的只查 `4.3`（两者前提互斥）；③ 同一根因引出的多处文字表现合并成一条不符合块（内分小点写涉及子句），不拆成多张重复单子；不同根因各自独立出错的可在同一份报告分块列出。`input` 是否笼统/转述归组 3、输入是否命中所挂 `TCOV` 归 `6.1`（按上述客观前提互不越界）。

#### 组 5：模型忠实依据、不可行与风险选档相符（`reconcile` 应审：全部 `TM-n` ∪ 全部 `TCOV-n`）

组 5 范围说明（必须写进组 5 抽取节）：应审目标字段包括——`5.1` 全部模型元素（`TM` 内各结构字段）与 `model_trace` 对应依据关系；`5.2` 所有非空 `infeasible_reason`（含 `TCOV.infeasible_reason` 与模型内 `rules[].infeasible_reason` 等元素级不可行理由）以及 `constraints[].forbid`/`reason`；`5.4` 仅 `model_form` ∈ `{分类树, 组合, 状态转移}` 模型的 `models[].risk_level` 与其所选档位 `model_variant_of(m)`（无档位四门模型没有 `risk_level` 键，本条不适用）；`5.5` 各模型 `strategy.note`（对照全方案 `strategy.techniques`）。原 `5.3`（低准则子集风险取舍）已按票 03 第 12 条撤销（覆盖率统一按所选档位 100% 由脚本检测，无 `<100%` 分支），编号保留不再使用，本条不审 `TC` 字段、`coverage_map` 挂载关系或任何 `risk_level` 值域/跨层一致性问题（全归脚本）。可读整个六个 JSON 取上下文，只对清单内对象的上述字段判 5.x。模型内部子元素或 `strategy`/`model_trace`/`risk_level` 的问题，报告 `条目` 写所属 `TM-n`、`字段` 写具体路径；`model_trace` 条目无 `id`，用所属模型 `TM-n` 与 `model_trace[下标]` 定位，禁编 `MT-` 编号。允许多条 `model_trace` 指向同一 `TM`（模板 214 行），不因跨行同 `TM` 判重复。工具边界：读源码只 `Read`/`Grep`/`Glob`，禁执行被测与验证脚本；未给源码路径只对照依据审，不因未查源码报。

- **`5.1` 模型对照依据不漏、不多与追溯对应**：对照测试依据，审各模型列出的元素（等价类、状态与转换、条件/动作桩与规则、分类树类别、边界区间、参数与取值、场景与参与者/步骤）是否漏掉该模型 `goal` 应覆盖的行为面或取值面，或把依据里不存在的行为/约束编进模型（含编造假约束、把只适用于别的场景的条件混进来）。同时审 `model_trace`：每条 `model_trace` 标明的依据出处文字与对应 `TM` 模型的实际内容是否对应得上（写明取自依据 A 节、模型实际建的却是 B 内容，或出处指向无关段落，报不符合）。注意：① 「建模边界」（本模型关注哪个方面、该不该把某行为面建进本模型）由 `goal` 与本条判——合理界定模型边界的方式是不把无关元素建进模型，模型元素该不该建在模型里归本条；② 已建进模型的本档可导出元素是否按档位导出了 TCOV 由脚本机械核对（第 2.2 条），本条不重报脚本已查的 TCOV 计数/双射缺失（但因模型漏建了依据元素而连带 TCOV 也缺时，本条只针对 `TM` 模型字段报不符合、写清应补的模型元素，`条目` 写 `TM-n`，不连带把每个 TCOV/TC 在 `5.1` 里各报一遍；`expected` 跟着模型错而偏离依据的由组 4 `4.1` 按它自己的判据处理，主控制核实分拣时合并改法）。源码分支数/枚举数不得由模型机械硬比，但模型对照依据语义审漏/多时要参考源码实际分支与取值面（有源码时）。
- **`5.2` 不可行理由成立（含 `forbid` 真实性）**：审所有非空 `infeasible_reason`（`TCOV` 上与 `rules[]` 等元素上的都审）以及 `constraints[].forbid`/`reason`：① 每个不可行理由能否对照测试依据、源码与约束条件证明该项确实无法被执行、或无法被任何合法测试用例覆盖（口径见 `覆盖率与完成准则.md` 不可行定义），而不是把「不好测/麻烦/成本高/风险低不想测」包装成不可行（整串借口词已由脚本拦，本条审变形措辞与具体理由是否实质成立）；② **必须审 `constraints[].forbid` 及其 `reason`**——`forbid` 同样可能自造不存在的互斥来砍掉组合、缩小分母 `T`，命中 `forbid` 的 TCOV 不因此豁免理由审查：对照依据/源码核实每个 `forbid` 禁配及其 `reason` 是否真实成立（组合没写 `forbid` 但存在客观互斥、从而以 `infeasible_reason` 标不可行是允许的；关键是理由本身必须真实成立）；③ 格式不合法（取值不在 `parameters.values`、悬空 `from` 等）是机械错误归脚本，不算不可行理由证据；判定表不可行规则已在模型层剔除不导 TCOV（脚本查），本条审其 `rules[].infeasible_reason` 理由本身。发现「不想测/不好测而非技术上不可行」的标不可行项在本条独报一次（改法：撤销假不可行/假 `forbid` 恢复覆盖并同步补挂 `TC`，或改为符合事实的建模/约束并重新核对覆盖）。不可行理由被 `DEC` 引用时，`8.1` 不重判该理由本身成不成立。
- **`5.3`（已撤销，编号保留不再使用）**：原「低准则下覆盖子集的风险取舍」随第 5 题用户拍定「覆盖率本来就是按 100%（由脚本检测），`risk_level` 只作用于模型档位选择」（票 03 第 12 条）而取消；低于 100% 的覆盖缺口由脚本第①层硬报错，选低档降强度由 `5.4` 审，假不可行砍分母由 `5.2` 审，本条不再产生任何不符合块。
- **`5.4` `models[].risk_level` 与模型所选档位相符（只服务模型档位选择）**：只审 `model_form` ∈ `{分类树, 组合, 状态转移}` 模型的 `models[].risk_level` 与 `model_variant_of(m)`（brief 已附「有档位三门模型选档对照表」与选档 `DEC` 订正链末端文本）。判以下三条：
  - ① **「高」风险选最低覆盖约束档且无客观理由**：`risk_level == "高"` 且所选档位为该形态最低覆盖约束档（组合 `单一选择`、分类树 `最小化`、状态转移 `全状态`）时，若选档 `DEC`（含订正链末端）与 `strategy.note` 未给出客观成立的理由（如参数全组合规模过大且依据无交互要求、模型状态/结构本身极小等具体事实），报不符合。改法：提高所选档位并同步改 `models[].strength` 或 `strategy.variant`、全部相关 `TCOV.variant` 并补齐对应覆盖项；或补写成立的客观选档 `DEC`。
  - ② **「低」风险选最强广度档无依据支撑**：`risk_level == "低"` 却选最强广度档（组合 `完全组合`、分类树 `最大化`），且选档 `DEC`/`strategy.note` 未写出任何需要该强度的依据时，报不符合（「低」风险选 `成对`、`基本选择`、`全转移`、`N-switch` 等中间或深度档本身**不报**）。若根因只是 `DEC` 文字写的定级数值与 `risk_level` 字段值写反，**归 `8.1` 报、本条不重复报**。
  - ③ **有档位模型全填同一档、未反映风险差异**：方案中有档位三门模型数 ≥ 3，且它们的 `risk_level` 全部相同，而第 0 步风险信息原文或各模型 `goal` 明确包含风险轻重不同的对象（如既点名核心故障源/资金与登录锁定风险，又有纯界面提示或格式文案检查）时，判「`risk_level` 全部填同一值、未区分模型间风险差异，不能作为各模型选档依据」报不符合；全部有档位模型本就属于同一处同质风险功能面（依第 0 步风险事实可看出）时不报。
  - **防误报边界**：不拿子代理个人偏好指定唯一档位（`技术选型与组合.md:175` 说明覆盖广度次序不等于检出率数学严格更高）；组合 `单一选择` 与 `基本选择` 同为基础取值档不互判强弱颠倒；状态转移 `N-switch` 多步序列档与 `全转移` 属不同维度加强不硬排先后；`risk_level` 三值值域、`variant`/`strength` 一致性交脚本查，本条不重报。同一处根因在组 5 只出一条不符合块（如同时命中①③只报①并附分布事实，不重复开两条单）。
- **`5.5` `strategy.note` 组合分工写清（按全方案技术种数分情况）**：先按**全方案**所有模型 `strategy.techniques` 的并集技术种数判断（不是只看单个模型自己的 `techniques` 数组长度）：① **全方案只用一门技术**：不要求写多技术组合分工，`strategy.note` 说清本模型建模关注点/该技术的适用要点即合格，不强求写「谁给谁提供输入」以免逼出套话；② **全方案用多门技术**：结合各模型的 `goal`、`model_form` 与 `trace_refs`/`strategy.techniques` 关系，审各模型的 `strategy.note` **合起来**是否说清整套方案怎么组合这些技术、各模型在组合里承担什么角色、（有输入传递关系时）谁为谁提供输入、补哪类缺陷（模板 87 行口径）——不要强求每个模型的 `note` 都复述一遍全局分工，也不要求并列互补、互不喂输入的技术组硬写输入传递（并列互补组说清各自分工与互补关系即可）。报不符合的情形：组合分工含糊到看不出各模型为何同时存在、把互不相关的模型说成上下游喂输入且与实际模型/TC 结构不符、或 `note` 只重复技术名没讲分工（纯技术名拼接空壳脚本已拦，本条不重报脚本已拦项）。完成准则统一为所选档位全部可行覆盖项 100% 覆盖并由脚本核对，本条**不查 `note` 里的 `%`**（业务比例数字与覆盖率百分数不混、语义也不凭 `%` 猜），`note` 里写了百分比也不据此报「缺少完成准则写法」。备料中的「全方案技术组合结构表」与展开对照用于核对 `note` 描述与实际模型关系是否一致。

#### 组 6：覆盖有效性（`reconcile` 应审：全部 `TC-<n>|TCOV-<m>` 覆盖对键）

组 6 规则（写进组 6 抽取节）：
- 审查单位是 `(TC, TCOV)` 对：`prep-review` 从 `coverage_map` 展开所有「`tc_refs` 含该 `TC` 且该 `TCOV.infeasible_reason` 为空」的配对，每对给键 `TC-<n>|TCOV-<m>`；brief 应审清单即全部对键，`## 已核对条目` 每行写一个对键。报告不符合块 `条目` 写 `TC-n`、`覆盖项` 写 `TCOV-m`。
- 组内严格**先判 `6.1` 后判 `6.2`**：同一对若 `6.1` 判为「不命中该 TCOV」，只出 `6.1` 不符合块并**跳过该对的 `6.2`**（不再就「既然没走到所以没判要害」出第二条）。

- **`6.1` 输入命中所挂 `TCOV`**：对该 `(TC, TCOV)` 对，结合 `input` 文本、在假定已成立的 `preconditions` 所述状态（含 `common_preconditions` 覆盖部分）下，判断这次输入取值与执行方式是否确实能触发/命中该 `TCOV` 所代表的模型元素条件、取值或路径（等价类条件、边界点、规则条件组合、状态转换序列、场景步骤、组合参数取值），而不是只在 `coverage_map` 挂了号、实际走的是别的分支或另一个等价类。报不符合的情形：已给出可代入的明确输入取值，但该取值不满足这条 `TCOV` 的条件/参数/边界（如目标是 `age>80` 而输入给 `50`；组合 TCOV 要求 `P=V1` 而输入该参数取了 `V2`；边界 TCOV 测上界外而输入落在界内）；或 `input` 与 `TCOV` 的触发路径明显不是一回事。改法：改 `input`（及必要的前置）使其命中该 TCOV，或修正 `coverage_map` 的挂载关系（注意改挂载时同步满足无孤儿 TC 等机械规则）。
  - 客观前提与边界（保证并行不撞车）：① `input` 连可代入的取值类别/范围或命令骨架都没给出（属 `3.1` 笼统摆不出）时，**不因缺具体值报 `6.1` 未命中**；② `input` 因「这段」等指代不明存在多个候选所指时，仅当**所有候选所指都不命中**该 `TCOV` 条件才报 `6.1`（部分能命中、问题在指代不定的归 `3.2`）；③ 本条只判「`input` 是否命中本 TCOV 条件」，不判 `expected` 写得对不对——`expected` 与依据相反归 `4.1`；在 `input` 已命中 TCOV 的情况下因 `preconditions` 文本内部矛盾（非顺序问题）走不到 `expected` 分支归 `4.2`（若只是输入未命中本 TCOV 导致没走这条 `TCOV` 路径，本条已报，`4.2` 按第 4 节客观前提不再就同一问题报）；执行顺序导致前置没摆出来归 `7.1-a`；④ 已挂 `refs` 但文本大段重述归 `3.3`、未挂 `refs` 漏挂归 `7.3-c`，本条只判命中有效性；⑤ 纯结构互斥挂载（同模型同参数两值、同分类两叶）已由脚本硬报错，不重复报。备料里的 `Decimal` 边界点集与合并参数表只作参考提示（注意编号数字如 `DATA-12`、负号 `−5`、多步输入中间值不是参数目标值、实现夹紧边界如 32767/32768、前置/鉴权提前拦截等都会让机械算术失真，必须按语义判断实际有效输入）。
- **`6.2` 预期判出所覆盖 `TCOV` 的要害**（仅对 `6.1` 判定为「命中」的 `(TC, TCOV)` 对判）：`expected` 是否判出了这条 `TCOV` 真正要测的属性是否成立（要害属性），而不是只判了泛泛的表面现象或漏掉该 TCOV 特有的验证点。合格与不命中边界按「`expected` 已写出的断言与依据是什么关系」客观划分（与组 1、组 4 互不重叠）：
  - **归 `6.2` 独报**：`input` 命中了该 `TCOV`（如超界输入确实触发了超界场景、无效类输入确实进入该无效路径），`expected` 写的断言**语句清晰可判且不与依据/源码规定相反**，但没有判到这条 `TCOV` 的要害属性——例如 `TCOV` 测「接受但给超额警告」、`expected` 只写「返回接受信息」（接受不错，但漏判警告要害）；`TCOV` 测「拒绝且不创建订单」、`expected` 只写「提示了错误信息」而完全没判是否拒绝/是否建单；或一条 `TC` 覆盖多条 `TCOV` 时漏判了其中某条 `TCOV` 特有的要害。改法：在 `expected` 补上该 `TCOV` 要害的可判断言。
  - **豁免**：`expected` 按模板 118 行写明固定短语「依据未规定这一处」的部分，不因「没给具体预期值」报 `6.2`（该短语是否被滥用归 `4.3`）。
  - **不归本条（写明客观边界防双报）**：`expected` 语句本身含糊、翻不成可判标准的归 `1.1`；该判产物却判回复复述、判错交付载体/措辞的归 `1.2-a`/`1.2-b`；`expected` 断言结果与依据/源码在该场景的规定**相反**（含依据规定超界拒绝而 `expected` 写正常返回、依据规定报错码 `E1` 而 `expected` 硬写另一码 `E2`）归 `4.1`；把依据未规定取值写成硬判据或滥用「依据未规定这一处」归 `4.3`；走不到目标分支（满足 `4.2` 前提而 `input` 命中了 TCOV 却走不通到预期分支）归 `4.2`。本条只对「语句清晰、不违依据、分支也走得通，但漏判了这条 `TCOV` 要害」出不符合块。

#### 组 7：规程、执行器、层次、数据与环境合理性（`reconcile` 应审：全部 `TP-n` ∪ 全部 `TC-n` ∪ 全部 `DATA-n` ∪ 全部 `ENV-n`）

组 7 说明：`batches` 顶层键已废除（票 03 已确认第 8 条，落成分流全看 `executor`），语义组只审 `TP`/`TC`/`DATA`/`ENV` 对象；`TP.relation`、`startup`、`change_scope` 等问题 `条目` 写该 `TP-n`；`TC` 字段问题 `条目` 写 `TC-n`；`DATA`/`ENV` 问题 `条目` 写对应 `DATA-n`/`ENV-n`。同一根因在组 7 内部只出一条不符合块（如 `executor` 与 `assertion_layer` 两栏同错合并在 `7.2-a` 下说明两栏改法，不在 `7.2-c` 再报一次）。词表边界：脚本模糊词只作用 `expected`、固定转述只作用 `input`，子代理在 `DATA.description`/`ENV.description` 里见到类似字眼不按机械词表报，只有确实导致摆不出确定数据/环境时才按 7.3 语义判。环境禁用词硬约束：任何改法**不得要求或建议写入 `WSL2`、`Docker`、`本机 Windows`**（它们是脚本硬报错禁用词；按模板 348 行写「本机」或写清该项管的范围，并区分软件自身版本号如 `Python 3.12` 与被禁环境名）。

- **`7.1-a` 规程顺序下前置条件与跨规程停止收尾可成立**（票 03 第 15 条扩写，编号仍 `7.1-a` 不变）：
  - **第一款：规程内顺序下前置条件成立**。按各 TP `ordered_tc_refs` 的实际顺序、`relation`/`pre_tp_refs` 给出的跨规程先后顺序（跨 TP 顺序文本不明时如实写明所假设的顺序），结合 `TP.startup`、`common_preconditions` 和已声明的 `pre_tc_refs`，核对每条 TC 的 `preconditions` 在其轮到执行时能否成立：若某 TC 实际依赖前序另一条 TC 留下的状态（状态机状态、文件内容、登录/服务状态等），而当前执行顺序、`startup`/穿插准备说明或公共前置不能保证该状态已经摆好，报不符合。改法三选一并写清：把前置用例补进 `pre_tc_refs` 并调整顺序使之前置先行、把摆状态动作写进 `startup` 或本条 `preconditions`、或说明该状态实际不依赖前例（修正多余前置描述）。
  - **第二款：`stop_and_teardown` 停止收尾内容与跨 TP 后继衔接（票 03 第 15 条补漏，审正面动作完整性）**：① **内容类型**：核对 `stop_and_teardown` 写的是否为可执行的停止操作步骤与跑完后的收尾/复位/清理动作（或确实无需停止/无残留时的事实说明，如「一次性只读脚本，跑完自动退出无残留」），而不是只写了「失败 N 次即停 / 超时 T 秒停」这类触发阈值条件——确需停止/收尾操作却只写阈值条件的报不符合，改法写明具体停止哪些进程/连接、做哪些收尾复位动作。② **跨 TP 直接后继衔接**：本 TP 执行完并做完 `stop_and_teardown` 后，按 brief `direct_successors`（由 `pre_tp_refs` 反算的直接后继 TP，辅以 `relation` 确定的明确后继）核对后继 TP 首条 TC 的 `preconditions` 与 `startup` 是否仍能成立——重点查非 `DATA` 类残留（后台进程未停、端口未释放、临时锁文件未删、服务/会话状态被改未恢复）破坏后继首条前置且 `stop_and_teardown` 未写对应收尾动作的，报不符合并写清应补的收尾动作；跨 TP 后继顺序文本不明时如实写明所假设顺序。
  - 豁免与边界（防误报核心）：① **不要仅因「两条 TC 之间存在状态衔接但 `pre_tc_refs` 为空」就报**——同 TP 内已由 `ordered_tc_refs` 正确排好顺序、前置状态已能由前序/`startup` 摆好的，`pre_tc_refs` 留空合法；② `preconditions` 文本提到「先执行 `TC-n`」而 `pre_tc_refs` 未列 `TC-n`，须先读懂整句是否真实声明前置依赖——否定、对比、条件假设句（「无需先执行 TC-1」「与 TC-3 不同，这里不用先执行 TC-1」「若先执行 TC-1 已就绪则跳过」）**豁免不报**；备料候选分句含否定词是刻意保留的，必须读原句判；③ `ordered_tc_refs` 是纯 TC 编号数组，模板 148 行允许的「两条用例之间穿插准备操作」在 JSON 里只能落在 `startup` 或 TC `preconditions` 文本中，判顺序时一并读取这两处，不能假设 `ordered_tc_refs` 外没有准备动作；④ 脚本已查的 `pre_tc_refs` 同规程位次（及票 03 第 13 条 `pre_tp_refs` 跨 TP 位次机械规则）、悬空编号、重复、自引用与环**不重报**；本条判的是脚本没查的「实际状态衔接与顺序下前置是否被保证」；⑤ 本条只管「前置状态能否被顺序、准备动作和收尾复位保证」与 `stop_and_teardown` 动作内容完整性，不管输入取值本身是否命中 `TCOV` 条件（归 `6.1`），也不管摆好前置后输入与 `expected` 分支通不通（归 `4.2`）；⑥ **不要求每条 TP 都编造停止/清理动作**——规程本身一次性跑完无外部残留、写清无残留事实说明即合格；⑦ **与 `7.3-a` 分工防双报**：`DATA.reset_requirement` 本身充分性、以及 `reset_requirement` 与 `stop_and_teardown` 复位口径互斥归 `7.3-a` 独报，第二款不重报；根因只是 `DATA` 数据未复位的归 `7.3-a`。同一 TP 的第一、二款根因相同（同一处顺序/收尾缺失）时合并出一条 `7.1-a` 不符合块，内分小点写清。
- **`7.1-b` `TP.relation` 跨规程关系合理**：结合各 TP 的 `goal`、`startup`、`ordered_tc_refs` 所排 TC 的前后置条件、`change_scope`、`data_refs`/`env_refs` 与已声明的 `pre_tp_refs`、跨规程 `pre_tc_refs`，核对 `relation` 声明的跨规程先后/同时（并行）关系：① 关系方向与业务/状态依赖是否相符（如本规程依赖另一规程摆好的环境或产出状态，却写成先于它或不依赖它）；② 声明「可同时执行/并行」的规程之间是否会争抢同一环境、改写同一份数据/状态而互相破坏；③ 各 TP 的 `relation` 相互之间是否直接矛盾（如 A 写先于 B、B 也写先于 A，或双向描述同一先后关系时方向写反）；④ `relation` 声明与已声明的 `pre_tp_refs`、跨规程 `pre_tc_refs` 前置方向是否冲突（典型如 `A.pre_tp_refs` 含 `B`，`A.relation` 却写「先于 B」，或 `A.relation` 声明「与 B 并行」而 `A.pre_tp_refs` 含 `B`；此类文字与结构方向矛盾交本条语义判，脚本不拿 `relation` 正则硬判以免否定句误伤）。
  - 边界：`relation` 中提到的 `TP-n` 是否存在、`pre_tp_refs` 是否悬空属机械项不报；**不得仅因 `relation` 提到某 `TP-n` 而 `pre_tp_refs` 未包含它就报不符合**（「独立执行，不依赖 TP-2」「无需与 TP-3 同步」等否定或独立性说明完全合法）；不要求 `relation` 穷举所有隐含的弱相关，只判已写出来的关系本身及其与显式前置的冲突。`relation` 非空属机械项。并行与顺序相冲突的两类判定在组内合并写清。
- **`7.2-a` `executor` 与执行方式相符**：只审 `executor` 三值取值是否与该 TP 的实际执行方式相符（按模板 145 行三定义，并结合 `goal`、`startup` 与 TC 的 `input`/`expected` 判断具体跑法，票 03 第 16 条），不重复查值域、`batch` 一致性或单向配对（脚本已查）。判三点：① 规程内用例跑被测与得出结论都不用模型、跑命令比退出码或固定产物就有结论的，不应标 `控制器`/`子代理`；② 标 `控制器` 的，必须确实是模型照规则读盘上的东西按规则分流、**不派子代理**且整条在同一轮对话里跑完——若 `goal`/`startup`/TC `input`/`expected` 明确要求派子代理执行，或一条规程必须跨多轮人机交互才能完成，不应标 `控制器`；③ 标 `子代理` 的，必须确实需要派子代理真去执行被测（而非主控模型自己同轮读规则就能完成），标成 `子代理` 但内容实际只是控制器同轮分流的报不符合。判 `executor` 时连同 `assertion_layer` 一起看：若两栏都标错且与内容冲突（如纯 CLI 比退出码却标 `子代理`+`要读执行过程`；或必须观察被测有没有调用删除工具/执行删除命令却写成只判回复措辞并配 `脚本`），在本条 `7.2-a` 合并出**一条**不符合块，同时写明 `executor` 应改何值与关联 TC 的 `assertion_layer` 是否也错及改法（不在 `7.2-c` 对同一处重复出块）。
  - 边界：跑被测需要模型（`executor` 非 `脚本`）**不等于**判据必须落在执行过程上——判据只比回复内容或输出产物时，`executor` 为 `控制器`/`子代理` 而 TC `assertion_layer` 为 `落在输出上` 是合法组合，不报；`TP-TC` 汇总表与 `host_tps` 在 brief 附件里，改 `executor` 时注意该 TC 是否还被其它 TP 排入。
- **`7.2-b` `change_scope` 与测试项改动实际相符**：核对 `change_scope` 是否与规程执行当中「**测试项本体**有没有被动过」相符——测试项指被测的程序/脚本/技能**本体文件及其配置/规则定义**，**不是测试环境**（字段旧注释「环境改动范围」是错的，不作依据）。判 `会写` 的条件：规程执行当中（排除下述三类豁免动作后）有任一处写了测试项本体文件（如改写被测源码、改写技能定义文件），或改动了被测自身的配置/规则状态；满足却标 `只读` 报不符合；反之明确无上述非豁免改动却标 `会写` 也报不符合。
  - 三类动作一律豁免、不参与判定，既不得据此推翻 `只读`、也不得因它们存在判 `会写`：a. **搭场子环境与数据准备**（建临时目录、摆样本、清场、重建夹具、初始化测试库数据，无论写在 `startup` 还是 TC `preconditions`）；b. **向被测发送正常测试输入后由被测自身逻辑产生的业务运行态变化与输出**（如状态机按输入迁移、登录会话建立、余额随业务交易变化、业务记录写入——这类数据状态的复位归 `DATA.reset_requirement` 管），以及**输入样本被工具原地改写**（如格式化器原地格式化 `sample.py`，改的是输入数据样本而非测试项 `fmt` 本体）；c. **收尾复位**——`TP.stop_and_teardown` 里写的复位/清理动作。
  - 边界：本字段下游不被分批消费，只在动作能明确定位属于上述非豁免改动、且与 `change_scope` 标注直接矛盾时报；判不清某文件属测试项本体配置还是测试输入数据时，结合测试依据/测试项角色判断，仍无法确定的**宁可不报，不拿写/删/恢复/重载等动词词表猜**（「恢复默认配置」「重载规则包」虽不含「写」字但可能改配置本体，也须结合语义判；同样「写样本文件」是搭场子）。值域 `只读`/`会写` 由脚本查，不报。
- **`7.2-c` `assertion_layer` 与判据观察面相符（源头在栏位标注而非 `expected` 写法时）**：核对 `assertion_layer` 是否与 `expected` 各条判据真正需要的观察面一致（模板 119 行）：只比对测试项最终吐出的命令输出、退出码、交付给用户的回复内容或最终产物文件就有结论的，应标 `落在输出上`；必须看被测跑起来一路做了什么（执行了哪条命令、调用了哪个工具、派没派子代理、中间过程文件/动作流转）才能判定依据要求的属性的，应标 `要读执行过程`。
  - 源头切分（与组 1 不双报）：若 `expected` 的**写法本身**违反 `1.2-a`/`1.2-b`（该判产物只写了判回复措辞、回复交付却写了抠过程动作），根因在 `expected` 文本，**由组 1 报，`7.2-c` 不重复报**（`assertion_layer` 由主控制按改后的 `expected` 同步调整）；只有 `expected` 写法本身无 1.2 问题、纯粹是 `assertion_layer` 栏与观察面标反时才由 `7.2-c` 报。若 `executor` 与 `assertion_layer` 两栏都与内容不符（如 7.2-a 例），合并由 `7.2-a` 出一块写两栏改法，`7.2-c` 不另出块。
  - 判断边界：① 不按「文件」「日志」「stdout」等字面关键词硬判，区分对外交付产物文件与内部过程痕迹；② 跑被测需要模型不等于 `assertion_layer` 必须是 `要读执行过程`（模型跑出 JSON 报告只比其中数值就是 `落在输出上`）；③ 判据靠去读会话/工具调用/命令执行轨迹来判定行为约束（如有没有调删除工具、跑了哪条命令）的，按模板 159 行属读执行过程，**不因轨迹落盘成文件就误判为纯输出层、也不因此认为 `脚本` 执行器就能判**；④ 值域与单向配对（`executor=脚本` ⇒ `落在输出上`）由脚本查，不重报。
  - **改法联动与复审衔接（必须执行）**：报告 `改法要点` 必须参照 brief 所附 `host_tps` 写明所有宿主 TP 的同步改法（例如建议把某 TC 的 `assertion_layer` 改为 `要读执行过程` 时，若它同时被 `executor=脚本` 的 `TP-1` 排入，必须写明同步改 `TP-1.executor` 或将该 TC 移出 `TP-1`，不得给出会立刻触发单向配对机械错的单字段改法）。本条报改层不符合时，必须把该 `TC-n` 写进不符合块的 `条目` 字段（并确认在 `## 已核对条目` 中），保证它进入复审范围，使主控制改对 `assertion_layer` 后在复审全判据下补查 `2.1` 等过程层判据。
- **`7.3-a` `DATA` 可摆出与 `reset_requirement` 合理**：① `DATA.description` 规格与可摆出性：核对是否写清每个数据元素的特定名称与所需值/范围（需匿名化或特殊处理的写明）；对落成时存成文件的数据项，编码、末尾是否补换行（如 CRLF/`0x0A`/无尾换行）与字节内容（或能唯一确定字节的精确生成规则）是否精确到落成者照它摆出的文件字节完全一致（「UTF-8 无 BOM」是精确写法，「不要带 UTF-8 BOM」否定句也照样精确，不按关键词硬猜）。非文件类消息正文：固定读 `body` 审正文与归位（票 03 第 14 条）——非文件消息类 `body` 必须 `strip()` 非空且为完整正文原文，消息类 `body` 为空或只写了取值范围/生成规则而没给具体正文的报不符合，改法写「把完整正文原文写进 `DATA.body`」；`body` 非空时审其内是否混入规格说明句（如「本数据用于……」「按 UTF-8 存」「末尾补换行」等给摆出者看的说明污染了照抄原文），或 `description` 里塞了本应在 `body` 的逐字正文原文而 `body` 为空/残缺（两类错位均报不符合，改法把说明归 `description`、原文归 `body`）。`description.strip()` 整格写 `正文见下面`/`正文见下` 已由脚本拦，本条不重报；`body` 为空但 `description` 的来源/生成规则已能唯一摆出确定数据时不报。正文篇幅长短本身不是判据，已能唯一摆出确定内容即为合格，缺编码/换行等关键落盘字节规格导致字节数或内容可能摆错的报不符合（模板 118 行「差一个换行字节数差 1」）。② `reset_requirement` 合理：**依据 brief 所附 `g7-data-reset-pairs` 后继对照表**（并对文本声明的顺序可调换范围自行补看受影响的相邻组合；跨 TP 后继顺序参照 `relation` 判断成立的一支），推演每条用到或改动该 `DATA` 的 TC 跑完后、在不执行复位或只执行 `reset_requirement` 所写复位的条件下，**紧邻下一条 TC**（不筛下一条是否引用该 `DATA`——下一条很可能 `data_refs=[]` 但其 `preconditions` 依赖该数据状态）的 `preconditions` 是否仍然成立：下一条前置会被破坏而 `reset_requirement` 写「不需要」、或写了复位动作但动作不足以恢复前置所需状态/复位时机晚于下一条执行，报不符合并写清应补的复位动作或应把「不需要」改为复位；下一条前置不受影响的写「不需要」为合格，写了能恢复状态的复位动作为合格。边界：不强行要求 `DATA.reset_requirement` 与 `TP.stop_and_teardown`（模板 187 行跑完清什么落点）逐字重复同一句话，但两处写了互相排斥的复位口径且影响下一条前置的报不符合；`stop_and_teardown` 本身的动作内容类型与非 `DATA` 残留对跨 TP 后继的影响归 `7.1-a` 第二款审，本条不重报；`DATA` 多挂无用归 `2.2` 审，本条不因「这条 DATA 多余」重报。
- **`7.3-b` `ENV` 足以实施且运行位置自洽**：① 可实施性按环境要素类型各查其关键参数（模板 197-198 行）：硬件/软件类给精确命名的特定版本与关键配置——版本标识接受 `Windows 11`、`22H2`、`3.12` 等任何形式，**绝不以缺 `数字.数字` 判错**；服务地址/端口、协议版本、目录权限、串口波特率/数据位/校验位、批处理作业执行时间点与动作、场地/配件规格等按该项性质给全搭建必需信息，非软件要素不要求版本号；只写空泛名称（如只写「数据库」「浏览器」而无任何版本/配置/地址等可定位实施信息）报不符合并指明缺哪类实施参数；环境项偏离运行环境且偏离程度影响测试判定的，按模板 197 行判是否写明代表或偏离程度。② 运行位置与环境自洽：按模板 200 行核对「测试规程在哪儿跑、被测那侧在哪儿执行」两个运行位置项（默认本机；模板要求为 `ENV` 头两条，但核对按内容语义识别对应 `ENV` 项，不按数组下标硬认；brief 若附了用户指定的非默认运行环境要求文本则对照它，未附时不因未给该文本报不符合），核对这两个运行位置项自身与第 0 步运行环境 `DEC` 记录（brief 附 `step="第 0 步"` 的 DEC）及测试依据中明文的平台约束是否冲突。**外部接口、外部数据库、工具、权限等其它 `ENV` 要素是环境组成部分，不得仅因其不在本机或与「默认本机」字面不同就报冲突**——只有它们直接规定被测本体或测试规程本体必须在互斥的位置执行、与运行位置项矛盾时才报。改法边界：不得建议写入 `WSL2`/`Docker`/`本机 Windows`（见组 7 头部硬约束）。非空、禁用词命中、`env_refs` 悬空由脚本查，不报。
- **`7.3-c` 数据/环境漏挂 `refs` 与极窄口径漏定义**（方向为「漏」；多挂/多余归 `2.2`，已挂 `refs` 后的文本重述归 `3.3`）：
  - ① 漏挂 `data_refs`/`env_refs`：读某条 TC 的 `input`/`preconditions`（含 `common_preconditions` 对本条的覆盖关系）或某条 TP 的 `startup`/`relation` 原文，确认它在语义上**确实使用**某条**已定义**的 `DATA` 或 `ENV`，且对应 `refs` 字段未包含该编号——包括两种情形：a. 文本以肯定语气按编号指代（如「按 DATA-3 取」「样本 DATA-3」「ENV-2 那台机器」），而 `data_refs`/`env_refs` 未包含它（文本让落成者用这份数据，字段却不给这条备数据，属真实不一致；由模型读懂语气后判，不违反「脚本不做文本与 `refs` 双向强绑」——那条只限制脚本见字符串就机械报错）；b. 文本未写编号但描述的内容明确就是某条已定义 `DATA`/`ENV`（独特文件名如 `sample_1200.bin`、特定数值组合、特定配置与之对应，或内联了某已定义 `DATA` 的大段内容本体而未达/未触发脚本 `body` 机械阈值的情形），而 `refs` 未挂。满足任一报 `7.3-c`；若漏挂的同时文本还重述了该 `DATA` 内容，因 `refs` 未挂 `3.3` 不触发，由本条出一个不符合块，在 `改法要点` 里一并写清「补挂 `refs` 并改为编号指代」，不另立块。
  - ② 受限口径的漏定义（仅两种情形才报「漏定义」，**绝不泛化成「TC 需要数据但没建 `DATA` 就报」**）：a. 缺少模板 200 行要求的运行位置环境项（测试规程运行位置或被测执行位置未在 `ENV` 中登记，且非靠模板默认本机规则与 `common_preconditions` 公共说明明确交代者）；b. 某数据是 `expected` 判据判定结果不可缺少的比对基准（满足模板 177 行「预期用得上」准入），且全文既没有给出具体可摆出的内容、也没有任何 `DATA` 项定义它（不能只写「按样本」指代虚空）。
  - ③ 以下一律豁免不报（写死进判据）：文本出现「不用 DATA-3」「与 ENV-2 无关」等否定/对比提及，或在备料差集 `M - refs` 里但原分句是否定/条件假设语气的；`input`/`preconditions` **直接给出具体数值或一次性输入内容而未建 `DATA` 的**（模板 117 行明文允许直接给值，只要它不是在重述某条已定义 `DATA`；若它预期用不上，强行要求建 `DATA` 反而违背模板 177 行并诱发 `2.2` 误报）；`common_preconditions` 已统一指代公共环境、或模板 116 行允许统一说明故单条 TC 未重复挂公共环境 `env_refs` 的；**仅因某 `DATA`/`ENV` 出现在脚本未引用 `warn` 清单里而报不符合的**（孤儿 `warn` 只作提示段背景，本身不属不符合——真正线索看 brief 的 `g7-data-env-ref-diff` 差集表与原分句）。`input` 笼统摆不出值归 `3.1`；已挂 `refs` 的重述归 `3.3`，本条均不重复报。

#### 组 8：`DEC` 自洽（`reconcile` 应审：全部 `DEC-n`）

组 8 字段对照说明（写进节首，防字段名误读）：JSON 的 `decision` = 模板「决定」栏，`alternatives` = 「考虑过的其他做法」栏，`rationale` = **「依据」栏**（模板 236/243 行：要求写「凭哪一条定的」事实凭据与出处——依据是读出来的事实就写出自哪里，如测试项哪一处、用户答的哪一句；**不是泛义主观理由**），`source` = 「依据的来源」栏（`技能定的`/`从测试项推的`/`用户给的`）。机械项（`step` 格式、连号、分块、`source` 枚举、非空、`alternatives` 空壳词、只增不改、B20）由脚本查，组 8 一概不查。`step` 只由脚本查格式，组 8 **不审步骤号归属与单调性**（原 `8.3` 撤销）。子代理改法红线：历史 `model_decisions` 一个字不能改，发现旧 `model_decisions` 有问题时改法只能是**新增订正 `DEC`**（以 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 起头）或修正当前六份 JSON 中不属于历史 `DEC` 的字段（如当前 `TCOV`/`TC` 字段本身错了就改字段），**严禁建议修改或删除旧 `model_decisions` 条目**。

- **`8.1` `DEC` 的「依据」支撑与自洽、来源核对、所述改法与订正链核对**：对 brief 应审清单内每条 `DEC` 审以下三层（各层满足条件才查，不互相越界）：
  - ① 内部与依据自洽（所有 `DEC` 均审，不依赖 diff）：a. `rationale`（依据栏）给出的事实凭据能够支撑 `decision` 的决定，`decision` 与 `rationale` 不自相矛盾；b. `rationale` 中可在当前六个 JSON 直接查证的事实陈述，若与当前 JSON 事实相反**且按 brief 订正链末端对照表/后续 `DEC` 看当前未被后续订正或合法变更解释**，报不符合（例如写「`TCOV-5` 已标不可行所以剔除」而当前 `TCOV-5.infeasible_reason` 实际为空串、后续也无改回说明；已删除条目的历史提及按订正链与③处理，不因「编号现在不存在」本身报）；c. 依据栏缺失到看不出「凭哪一条定的」——`source="从测试项推的"` 却未指出测试项哪一处或什么事实凭据、`source="技能定的"` 只空喊「按规则办」没说明依循什么口径——报不符合（`source` 本身枚举合法性交脚本查）。
  - ② `source` 与来源材料核对（条件材料）：`source="用户给的"` 时，结合 brief 所附用户输入摘要核对 `decision`/`rationale` 是否如实反映用户拍板内容——把用户弱倾向拔高成硬要求（用户只说「重点看看边界」却记成「用户要求边界覆盖率必须 100%」）或篡改用户指定值的报不符合；brief 未给可用用户输入摘要时，**不因无法核实 `source` 或用户原话本身报不符合**（只按①审内部自洽）。`source="技能定的"` 时，子代理未获派技能规则原文的，不因自己查不到技能内部规则而报「依据不成立」，仅在与 brief 已附规则文本明文矛盾时判。
  - ③ 所述改法与结果核对（严格限范围与订正链，**绝不拿历史 `DEC` 硬对当前快照**）：a. **仅对 brief 明确标明的「本轮新增/本轮修改的 `DEC`」**（复审修复轮对应相对 `FIX_BASE` 新增的 `model_decisions` 与修改的 `user_decisions`；全量轮仅在 brief 明确提供了对应 `baseline_diff` 且标明 `base_rev` 时，对基线后新增且能对应到该 diff 的 `DEC` 核对）核对其 `decision` 所述本轮改法（如「补了 `TC-5`」「把口径改为 X」）是否落在 `baseline_diff` 实际变化中、所述新增对象内容与当前 JSON 是否对应；b. 对**非本轮新增的历史 `model_decisions`**，其 `decision` 描述的决定与当前 JSON 字段/条目不一致时，**先查 brief 订正链末端对照表、反向提及索引与全部后续 `DEC`**——凡后续已有 `DEC` 写明订正/撤销/替换该决定，或该差异能由后续合法需求变更/删改解释的，属正常历史过程记录，**不报不符合**（例如 `DEC-8` 定成对档、`DEC-22` 以 `订正 DEC-8：…` 改为完全组合，当前为完全组合时 `DEC-8` 属已被取代的历史快照，合格）；未被显式订正但差异能由后续合法删改解释的也不报；c. brief 未给 `baseline_diff`、或 `baseline_diff` 无法对应到该 `DEC` 所属轮次时（全量首轮无上一轮/空树全量、跨多轮累计 diff、DEC 无轮次字段无法配对），**不因「diff 里没出现该 `DEC` 说的改动」报不符合**。
  - 跨组分工（防与 2.x/5.x 双报）：① 承担组 2 豁免功能的 `DEC`（用来解释某 TC 附带动作/夹具为何保留的 `DEC`），其理由必要性与充分性统一归组 2 内嵌豁免规则判，本条对这类 `DEC` **只报内部自相矛盾或硬事实错误**，不再以「理由不够充分」报 `8.1`；② 不可行/约束理由本身成不成立归 `5.2`（`excluded_reason` 已废除），若 `DEC` 的 `rationale` 引用了某不可行理由，本条不重判该理由成不成立，只在「`DEC` 声称的口径与 `TCOV.infeasible_reason` 等字段实际写的内容不一致（记一套说一套），且非后续订正所致」时报 `8.1`；③ 模型选档与 `risk_level` 是否相符（最低档倒挂、低风险选最强档无依据、多模型全填同一档）归 `5.4`，`DEC` 文字所述定级结论与 `models[].risk_level` 字段值本身不一致（排除订正链后）归本条 `8.1`。组 8 内部 `8.1` 与 `8.2` 字段不同（`rationale`/`decision` vs `alternatives`），各判各字段，同一处不因重抄问题在 `8.1` 重复报（重抄归 `8.2`）。
- **`8.2` `alternatives` 真写了权衡**：核对 `DEC.alternatives`（模板「考虑过的其他做法」栏）是否满足下列任一合格形态：① 列出当时可想的其它做法（一种或多种），并分别说明各自为什么不取——原因须具体指向该做法的代价、风险或与依据/目标的不合，能让人看出确实比过；② 确实只有一种做法可想时，写明「只此一种」（或意思等同的明确表述，如「用户已指定该口径，无其它候选」）并说清为什么只有一种。报不符合的情形：a. 实质只是把 `decision` 换个说法复述一遍（同义替换的语义重抄；**一字不差 `.strip()` 全等已由脚本硬拦，本条不重复报**）；b. 列了备选名称/方案，但全部只写套话式不取理由（如「综合考虑不取」「另一个不够好」「因为不合适所以不选」，无任何具体取舍依据），或只列备选完全没写为什么不取；c. 写「只此一种」但完全没解释为什么（或解释只是重抄决定本身）。
  - 边界：① 不要求备选必须凑够两个以上，一个具体备选加具体不取原因即满足①；② `user_decisions` 中用户直接拍板的事项按「只此一种：用户已指定……」写明理由即为合格，不要求替用户补编当时没讨论过的技术备选；③ **不以「既然只有一种做法，这条 `DEC` 就不该记」为由报不符合**（是否该立 `DEC` 不在本组判据内，已明确排除）；④ 空壳词与栏位非空由脚本查，本条不重报空壳词本身（注意脚本空壳词是整栏全等匹配，像「无其它做法，因为……」有具体解释的句子交本条判解释是否具体）。

### 5. 整体审查子代理判据（第 9 个，与 8 组平级、独立新派，`O.1`）

**执行前提与时序**：8 个判据组子代理全部回来、全部通过 `reconcile` 对账（缺审已补派补齐），且主控制确认当前机械检查为退 0 后，由主控制先跑脚本 `aggregate-reports` 生成**多组共指不符合聚合表（表 A）**（以及第 ② 类需要的全量一行总览表与高相关簇表，可由 `aggregate-reports` 或 `prep-review` 预先生成——第 ②③ 类材料只依赖六个 JSON，可在 `prep-review` 时预生成；表 A 必须在 8 组对账后生成），再派 **1 个独立的新 `general-purpose` 子代理**做整体审查。整体审查运行期间主控制只读报告与把核实结论记入临时工作文件，**不改六个 JSON**。

**整体审查派单材料路径**（全部写进派单 prompt，子代理只读这些路径与按需点查的报告路径）：整体审查判据节（从 `review-criteria.md` 抽出的整体审查节）、表 A 文件路径、跨条目全量一行总览表与高相关簇表文件路径、六个 JSON 绝对路径、测试依据路径（含 `basis-*.txt`）与源码目录（若提供）、8 份判据组报告原文路径（按需点查用）、`--rules` 输出路径（知悉机械边界）。

**整体审查判据节正文（`O.1` 原文）**：

> **O.1 整体审查只审三类**（只读、不改 JSON、不执行被测、不派子代理、不报 `--rules` 已列的机械项、不重算覆盖率）。只审以下三类：
> 1. **第 ① 类：改法或要求直接互斥的跨组结论冲突**——只针对脚本表 A 中同一条目（尤其同一字段）被两组及以上同时报不符合的记录，判断各组给出的要求或改法是否逻辑上不能同时成立（例如一组要求删去某输入步骤、另一组指出删去它就无法触发所测分支）；**不得把「A 组报了、B 组未报」当成冲突**（各组报告只写不符合项与已核对编号，未报只代表该组按本组判据未报不符合，不代表该组针对该观察点主张合格），也不得借此重新裁决某一条单组不符合本身是不是误报（误报筛选与去重由主控制核实分拣负责）；结合六个 JSON 定点核对，真无互斥要求时不报。
> 2. **第 ② 类：跨条目对同一行为口径的直接矛盾**——**在相同或依据上不可区分的输入条件与前置状态下**，两条用例的 `expected` 对同一可观察行为给出互斥要求（如同条件下一条要求报错退出、另一条要求正常返回结果），报不符合并同时写明两条 TC 编号与各自输入/前置条件；**输入取值或前置状态不同引起的正常分支差异（如边界两侧一拒一放、有效与无效等价类结果不同，如年龄 53 接受与年龄 15 拒绝）一律不报**。借助脚本全量总览表（先扫压缩全景）与高相关簇表（核对簇内完整 `input`/`preconditions`/`expected` 及引用 `DATA`）核对；簇表用于收敛高相关搜索面，不要求证明簇间绝无矛盾，也不做两跳以外的发散追溯、不为凑数改判单条用例自身的细节毛病（单条毛病属 1～8 组职责）。两条 TC 必须写全两个编号（主条目写其中一条，`问题与依据` 写明另一条及两者冲突点，或分写两条记录便于主控制定位——报告格式统一：不符合块 `条目` 写其中一条 `TC-n`，并在 `改法要点`/`问题与依据` 明确写另一冲突 `TC-m`；为保证主控制改两条时不漏，推荐 `条目` 写 `TC-a` 并在同块加一行 `关联条目` 写 `TC-b`，解析器兼容可空 `关联条目` 字段）。
> 3. **第 ③ 类：不属于任何单组判据的整套级结构性失效**——仅限根因**无法写成**「若干 `TC`/`TM`/`TP`/`DATA`/`ENV`/`DEC` 的某字段分别违反了 1～8 组哪条判据」、且确实使整套测评方案无法实现其测试目标的情形（须具体写出失效机理与受影响的环节，不能只是一句「影响整体可信度」）；**严禁把 8 组已报不符合项汇总、合并或换宏观措辞复述成一条「整体问题」再报一遍**（整体审查不负责汇总各组报告，也不替主控制筛选或删改各组原始报告），严禁借本条把 1～8 组或第 ② 类已覆盖的单点问题重新判一遍，不报机械项；**拿不准属于某组判据的一律不报本条**。

- **不符合块标签补充**：在上面第 1 节的固定标签外加一个可空字段 `关联条目`（写跨条目问题的另一方编号如 `TC-b`，无则留空或不写），供整体审查第 ② 类与复审口径冲突记录使用；`aggregate-reports` 聚合 `item_id` 时仍以 `条目` 主字段为准，同时把 `关联条目` 原文保留在记录文本里。
- **第 ② 类脚本报备料（`prep-review` 预生成，纯事实不报错）**：① 全量一行总览表：每条 `TC` 一行，列 `id | data_refs | pre_tc_refs | 所属 TCOV | input（压缩空白） | preconditions | expected`；② 高相关簇表：按以下机械特征把 TC 分入候选簇（一个 TC 可属多簇），每簇列出成员 TC 完整 `input`/`preconditions`/`expected` 与引用 `DATA.description`：a. 相同命令主词/旗标集合（复用旗标正则）或相同 `input` 前缀模板；b. 共享同一 `data_refs` 元素；c. 覆盖同一 `TCOV`；d. `expected` 提取出的退出码数字集合或错误码大写 token 有交集且覆盖的 `TM` 有交集。

### 6. 判据用法（全量与复审）与复审范围精确算法

#### 6.1 全量判据组子代理（8 组并行）

- **触发场景**：票 06 已定——从零设计、需求补充、往已有六个 JSON 增删改条目、按跑测失败证据改方案、用户局部修改、已有用例整理成六个 JSON，以及复审范围触发降级全量条件时，一律走全量审核。
- **限判据也限条目**：只用 brief 从判据文件抽出的本组判据节原文，只判 brief 应审键清单列出的对象（跨条目上下文按第 3.2 节阅读 brief 附件与依据/源码）。
- **并行与边界**：主控制一条消息并行派出全部 8 个新 `general-purpose` 子代理（互不通信、互不可见），每个只读、只写各自报告文件（`report-1.md` … `report-8.md`），回给主控制的只有简短结论（通过/有不符合项、不符合项条数、报告文件路径）。
- 派单前先跑机械检查到退 0，并按票 09 记录 `FIX_BASE`；收齐后对每组跑 `reconcile`，未过组补派补齐；8 组全过后跑 `aggregate-reports` 生成表 A，再派整体审查；整体审查回来后主控制把各组报告、表 A、整体审查报告与核实记录合并统一分拣（属实回第 4/5 步改 JSON 并按规则处理 `DEC`，误报不改并写明未采纳理由，未采纳条目仍列入上轮不符合项清单交下一轮复审独立复核理由（票 09 第 8 条）），改完跑机械检查到零错、按普通提交规则提交，再按触发条件进复审循环。

#### 6.2 复审触发与判据范围（`R.1`）

- **触发条件不变（票 06）**：仅上一次审核（全量或上轮复审）报了不符合项、且主控制已核实并完成修复、跑通机械检查到零错并普通提交后才派复审；上次无不符合项直接通过、不派复审；需求补充、用户新提局部修改、按跑测失败证据改方案等**非针对上轮不符合项修复**的改动一律走全量，不走复审。若脚本判定命中第 6.3 节**降级全量触发器**，则本轮不派单代理复审，改走全量 N+1 审核。
- **执行者与判据**：每次派 **1 个新的 `general-purpose` 子代理**（不复用上一轮实例），**限范围、不限判据**：对 `S` 内每个对象应用 1～8 组全部语义判据中适用于该对象类型的判据（各判据内部条件如 `assertion_layer`、`infeasible_reason`、模型形态等以当前 JSON 字段为准筛选；机械项一律不查不报，由前置机械零错保证），判「本次修复有没有改出新问题」；同时复核「上一轮不符合项清单中每一条是否已解决」，并额外执行口径对照附表的跨条目窄核对。
- **复审报告结构**（依次排列，`## 已核对条目` 必须在**文件最后**）：
  1. `## 上轮不符合项复核`：逐条列出上轮不符合项（编号/判据/条目），每条写 `已解决` 或 `未解决`（改过的没改对也算 `未解决`；主控制核实为误报未改的条目须独立复核未采纳理由，理由成立写 `已解决（未采纳理由成立）`、不成立写 `未解决`，票 09 第 8 条；`已解决` 涵盖已改对与未采纳理由成立两种）与核对证据；本部分仅供主控制看进度，不作 `reconcile` 差集依据（「未解决」项主控制自然要继续处理）。
  2. `## 新引入问题与波及核对不符合项`：按第 1 节固定不符合块格式（含可空 `覆盖项`/`字段`/`关联条目`）写新发现的不符合项（含对口径对照附表旧 TC 发现的冲突——`条目` 写本轮改动 TC，`关联条目` 写对照旧 TC），无则写「无」。复审判据字段填对应语义判据编号（1～8 组内标准编号），跨条目口径冲突一项判据字段统一填 `R.1-口径`（供主控制识别这是复审跨条目窄核对发现的，统计时不与 O.1 混）。
  3. `## 范围外观察`（票 09 第 9 条定稿保留）：有就写、无则写「无」；每条写位置（条目编号/字段）与观察事实，不按不符合块格式，不计入未解决项或新引入不符合项、不影响复审是否通过、不单独触发修复轮次；主控制核实属本次修复 diff 直接引起或直接相关的可顺手修掉，改后机械零错、普通提交并再派一轮复审；属未改旧条目的新问题写进给用户的汇报（用户要处理可按全量审核另走一轮）；`reconcile` 不对本段对账。
  4. 最后一行标题 `## 已核对条目`，下面**每行一个 `S` 中的完整编号键**（不带列表符号与说明），须覆盖 `S` 全集；`reconcile` 拿本复审 brief 的 `S` 清单做差集对账（差集为空且报告存在才算复审完成，随后主控制再看第 1、2 部分判定是否有未解决/新不符合项决定是否再修再复审）。
  - 子代理返回主控制的短结论：上轮已解决条数/未解决条数、新引入问题条数、报告路径。
- **复审输入材料（路径化，由 `prep-rereview` 生成或主控制写入临时目录）**：复审判据与返回格式节（含报告格式）+ 1～8 组判据节全文路径或合并判据文件路径（复审是 1 个代理读全判据，可直接给 `review-criteria.md` 路径并在派单中写明读哪些节、机械项不查）、上一轮不符合项清单原文文件、主控制写的修复说明文件（改了哪些条目、改了什么、为什么）、脚本结构化差异文件（`changed_ids`、`changed_fields` 字段级前后对照，及必要的原始 diff 文本文件作补充阅读）、六个 JSON 路径、测试依据与可选源码路径、`--rules` 路径、brief 内嵌或附件形式的 `S` 清单、关联上下文对照表（`S` 内条目及其直接引用对象——`DATA`/`ENV` 原文、`pre_tc_refs` 闭包前置 TC 摘要、`TCOV` 展开模型元素原文、所在 `TP` 信息与相关 `DEC` 摘录）与改动锚点口径对照附表。

#### 6.3 复审基线 `FIX_BASE` 与范围 `S` 的机械算法（全部脚本算，不手估）

1. **基线提交 `FIX_BASE`（沿用票 09 已拍名字，不再另起 `REV_BASE`）与时序（写死，防 diff 变空）**：`FIX_BASE` 的语义恒为「**上一次派出的语义审核所看到的六个 JSON 已提交 `HEAD` 提交哈希**」。严格按以下三步走时序：
   - **① 首次全量审核派出前**：主控制确认六个 JSON 已提交干净（`git status --porcelain -- <六个JSON路径>` 无输出），把当时 `HEAD` 记为 `FIX_BASE` 写入 `ledger.md`。此时 `FIX_BASE` 作为只增不改基线，保护首轮写下的全部 `model_decisions` 在后续修复中不被篡改。
   - **② 修复后准备本轮复审材料期间（算 diff / `S` / `prep-rereview` / 机械只增不改检查）**：`FIX_BASE` **保持上一轮审核看到的旧值不变，绝不先覆盖**。主控制修复并普通提交后得到新 `HEAD`，主控制调 `diff`/`prep-rereview`/机械检查传 `--base <FIX_BASE>`（旧值），脚本比较 `FIX_BASE`（旧）与当前已提交干净 `HEAD`（新）。若在此步之前就把 `FIX_BASE` 改成当前 `HEAD`，`diff(FIX_BASE..HEAD)` 会变成空 diff、`S` 退化成只剩上轮不符合项编号——**明令禁止**。同时脚本按 `baseline_diff` 算出的「本轮新增 `model_decisions` / 本轮修改 `user_decisions` `id` 清单」在此刻生成并落盘供组 8 `8.1` ③ 使用。
   - **③ 本轮语义审核（复审子代理或降级全量）正式派出时**：才把 `FIX_BASE` 滚动更新为当前已提交干净的 `HEAD` 并写回 `ledger.md`（供下一轮若再修复时作旧基线使用）。
   - 复审差异一律比较上述旧 `FIX_BASE` 与本轮修复后的新 `HEAD`（覆盖一轮修复中的**全部多次普通提交**，不用 `HEAD~1`）。`git show <FIX_BASE>:<六份 JSON 相对路径>` 读基线 JSON 与当前 JSON 各自 `json.loads`；基线提交存在但读取失败或解析失败退 2 环境错误（不得静默当空集）；合法空树基线按空集处理。
2. **直接改动集识别**：
   - 六类带 `id` 集合（`models`、`coverage_items`、`cases`、`procedures`、`data_items`、`environment_items`）与 `DEC`（合并 `user_decisions`+`model_decisions` 按 `id`）：同 `id` 字段值不同、新增 `id`、删除 `id` 记入 `changed_ids`，并记录 `changed_fields[id]`；`model_trace` 变化涉及 `tm_refs` 并入 `changed_TM`。
   - `coverage_map`（无独立 `id`，以 `tcov` 为键）：比对新旧两行 `tc_refs` 集合，凡不同的行，把该 `tcov` 新旧 `tc_refs` 的**并集**中当前仍存在的 `TC` 记入 `cov_changed_tcs`，并把该 `tcov` 记入 `changed_TCOV`。
   - 顶层 `common_preconditions`：新旧字符串不同置 `global_precond_changed = True`。
3. **直接波及 `TC` 集 `Imp`**（**只对上述真实改动源头扇出**；被波及但未改动的 TC 不再把自己的其它输入资源当新源头二次扩散，防沿连通图滚成全量）：
   - `changed_DATA`（`description`/`body`/`reset_requirement` 等变，或删除）：当前 `data_refs` 含它的全部 `TC` + 当前与基线 `data_refs` 含它的各 `TP` 的 `ordered_tc_refs`（并集中当前仍存在的 TC）。
   - `changed_ENV`（`item_name`/`description` 等变）：同理沿 `env_refs`。
   - `changed_TC` 按 `changed_fields` 分类：运行态/输入字段变（`input`、`preconditions`、`pre_tc_refs`、`data_refs`、`env_refs` 任一变化，或该 `TC` 被删除）→ ① 沿**当前与基线两版 `pre_tc_refs` 反向边并集**求传递闭包（所有直接/间接以它为前置的当前仍存在 TC）+ ② 该 `TC` 所在各 `TP`（当前与基线 `ordered_tc_refs` 含它的 TP）中**排在它之后的全部当前仍存在 TC**（覆盖未写 `pre_tc_refs` 的隐含现场依赖）；仅 `expected`/`goal` 等判定文本变（不改被测实际留下状态）→ 不向后续 TC 传导运行态，仅本条进 `S` 并走第 4 款对照附表。
   - `changed_TCOV`（`description`/`trace_refs`/`infeasible_reason` 等变）→ 该 TCOV 在当前与基线 `coverage_map` 行的 `tc_refs` 并集中的全部当前仍存在 TC。
   - `changed_TM`（任一 `TM` 字段变动即算，保守不猜字段轻重）→ 所有 `trace_refs` 中 `tm_ref == 该 TM` 的 `TCOV`（当前与基线并集）经 `coverage_map` 展开后的全部当前仍存在 TC。
   - `changed_TP`（`startup`/`ordered_tc_refs`/`env_refs`/`data_refs`/`executor`/`change_scope` 等变）→ 该 `TP` 当前与基线 `ordered_tc_refs` 并集中全部当前仍存在 TC。
   - `changed_DEC`（含新增订正/豁免 `DEC`）→ 该 `DEC` 的 `decision`+`rationale` 文本中解析出的 `TC-` 编号（区间展开、防 `TC-5` 误配 `TC-50`）加入 `Imp`（限当前仍存在的 TC）。
4. **一跳紧邻与订正链关联（并集进 `S`，不再向外递归扇出）**：
   - 上轮不符合项涉及的 `TP` 或本轮 `changed_TP`：其当前 `ordered_tc_refs` 下全部 `TC`（供核 `executor`/`change_scope` 与下辖 TC `assertion_layer` 匹配）。
   - 上轮不符合项涉及的 `TC` 或本轮 `changed_TC`：在其当前所在各 TP 中的**紧邻前一条与紧邻下一条 `TC`**（供核 `7.1-a` 相邻衔接与 `7.3-a` 前置保持；这些相邻 TC 本身不再作新源头向外扩散）。
   - 上轮不符合项涉及的 `DEC` 或本轮 `changed_DEC`：其文本提及的当前仍存在 `DEC`、以及订正链索引中与它直接相邻（它订正的或订正它的）当前仍存在 `DEC`，并入 `S` 的 `DEC` 部分。
5. **最终复审应审清单 `S`**：`S = (上轮不符合项涉及条目编号 ∪ 上轮不符合文本明确点名的关联条目编号 ∪ changed_ids ∪ cov_changed_tcs ∪ Imp ∪ 第 4 款一跳关联) ∩ 当前六个 JSON 实际存在的全部条目编号集合`。去重并按前缀与数字排序后写进复审 brief（`S` 可含 `TC`、`TM`、`TCOV`、`TP`、`DATA`、`ENV`、`DEC` 各类完整编号）。`reconcile` 只对 `S` 对账。
6. **机械降级全量触发器（满足任一即不派单组复审，改走全量 N+1）**：
   - `global_precond_changed == True`（公共前置变了影响全局）；
   - 任一 `TM.model_form` 发生变化（模型形态变了，结构引用关系整体变了）；
   - `|S ∩ 全部 TC| > min(20, ceil(0.25 * N_TC))`（`N_TC` 为当前 `TC` 总数；阈值常数 `20` 与 `0.25` 写进脚本常量并在 `--rules`/帮助中公示：小方案只改几条但占比高、或大方案波及超 20 条时，让 1 个代理扛全部 8 组判据容易注意力分散漏审，直接 8 组并行全量更稳）。
   - `prep-rereview` 先算上述条件，命中则不生成复审 brief，输出 `reroute_to_full: true` 与命中原因并退约定码 `3`（票 04 第 8 条；主控制据此改走全量流程，并在全量正式派单时按第 6.3 节第 1 点第③步滚动 `FIX_BASE`，降级全量同样计入票 09 的统一循环轮次），把命中原因写进 `ledger.md` 供向用户汇报。
7. **跨条目口径对照附表（补「无引用旧条目撞口径」的窄核对）**：脚本对**本轮 `expected` 或 `input` 发生改动的 `TC`**（含 `cov_changed` 导致覆盖关系改的 TC）生成「改动对照口径附表」——以每个被改 `TC` 为基准，机械提取它的命令/旗标集合、`data_refs`、退出码集合、错误码/引号字面量及所属 `TM`，从**全库 `TC`（含 `S` 之外的未改旧 TC）**中筛出与该基准共享至少一项强特征（同 `data_refs`、非空旗标子集有交集、或同 `TM` 且退出码/错误码有交集）的其它 `TC`，列出它们的 `id`/`input`/`preconditions`/`expected` 原文。这些 `S` 外对照旧 TC **只作只读对照材料，不进 `S`、不进 `已核对条目` 对账清单**；复审子代理只针对本轮改过的 `expected`/`input` 多判一条：它与附表中在相同输入条件与前置状态下的旧 TC 是否构成「一拒一放/结果互斥」的直接口径矛盾，有则报在**本轮被改的那条 `TC`** 上（`条目` 写本轮改动 TC，`关联条目` 写旧 TC，判据填 `R.1-口径`），不对旧 TC 全面重跑 1～8 组。判据/报告须如实写明边界：该附表靠字面特征聚类，不能保证 100% 聚全所有语义相近写法（如一处写「返回 400」一处写「报 `INVALID_ARGUMENT`」），能大幅降低漏报但不宣称跨条目语义矛盾数学完备；若用户要求改口径后对此零遗漏，应走全量审核（全量本身有 `O.1` 第②类全量总览与聚簇核对）。

### 7. 生产端与相邻文件的配套结论（已按审核建议确认，交对应票与实施阶段落地）

1. **撤销 `8.3` 语义判据**：组 8 只留 `8.1`、`8.2`，判据中写明「`step` 只由脚本查 `^第 [0-6] 步$` 格式，语义组不审步骤号归属与单调性」。理由：`文档模板.md:240`（回走写回去那步 = 第 4 步）与 `文档模板.md:277`、`SKILL.md:57`（第 6 步记补了哪些）、`SKILL.md:66`（先记一条再照它做）对同一回走补用例决策给双答案；子代理看不到主控制待办清单无法确知当时在哪步；`user_decisions`/`model_decisions` 两数组使「后面条目」顺序基准不明；`step` 数值下游零消费；最关键是审旧 `model_decisions.step` 会逼主控制改旧 `DEC` 撞只增不改硬规则，复审永远过不了。
2. **生产端 `step` 唯一填法规矩与 `DEC` 订正格式（写进 `文档模板.md` 第九节、`SKILL.md` 与 `流程.md` 对应处，消除源头歧义）**：
   - `step` 按本条 `decision` 的主题在第九节「记哪些决策」列表（`模板:271-277`）中的归属步号填写；**凡由第 6 步复查触发的回走，补用例、补覆盖项、判不可行剔除统一记 `第 6 步`**（对应 277 行与 `SKILL.md:57`），只有改动的是第 0～5 步某步自身的决定主题（如回第 3 步改选档位、回第 1 步改技术组合）才写回走所改主题的那一步；
   - `模板:271` 第 0 步补上「测试运行环境口径（为什么默认本机或选定的运行位置）」（对齐 `SKILL.md:51`）；
   - 消除档位选择与覆盖子集的跨步重叠：明确「第 1 步『做到什么程度』记技术覆盖目标/策略取向的原则性决定；具体选哪一档（`variant`/`strength`）与覆盖项取全还是取子集的 `DEC` 统一归第 3 步（`模板:274`）」（`SKILL.md:82`、`SKILL.md:97` 措辞同步对齐，避免同一决定两步入簿）；
   - **订正/撤销固定前缀**：凡后续 `DEC` 要订正或撤销既有 `DEC` 的决定，新增一条 `model_decisions`（或属用户拍板时写 `user_decisions`），`decision` 以 `订正 DEC-<n>：` 或 `撤销 DEC-<n>：` 起头，后接新口径与为什么改（满足 `模板:283`「写明订正的是哪一条、为什么改」），`id` 永远往后排新号、旧条目一字不改；JSON 分块导致「步骤号不比前小」原文中易混的物理顺序表述同步澄清为「按 `DEC` 编号顺序，步骤号除生产端定死的回走主题归属外不要求单调」或删去无法机械/统一解释的单调句、保留回走照实写的口径（具体措辞在实施改 `文档模板.md` 时按本规则写清，语义组不审单调性）。
3. **`FIX_BASE` 与票 09/票 10 对齐**：复审基线名统一用票 09 已拍的 `FIX_BASE`（含义为上一次审核看到的已提交 `HEAD`；比对用旧值、本轮正式派单时才滚动为新值，完整时序按第 6.3 节第 1 点），不复用旧 `B0`/`HEAD~1`；记录位置沿用票 10 的 `ledger.md`（系统临时目录固定目录下，不在产出目录建额外状态文件），调脚本子命令时以 `--base <FIX_BASE>` 传入；非 git 仓库按票 09 已确认第 7 条停止第 6 步。
4. **移交 open 票的输入**：本票确认后已将机械清单、格式依赖、对账契约、复审 `S` 算法与判据文本分别写入票 03、票 04、票 09、票 10 的对应章节（追加的已定输入或更新后的待确认推荐项），并在票 06、票 07 文末加了保留原记录的订正段、在 `map.md` 更新了 `Decisions so far` 与新会话接续说明。本票关票不依赖任何临时报告文件存活——本 `## Answer` 即完整定稿。


