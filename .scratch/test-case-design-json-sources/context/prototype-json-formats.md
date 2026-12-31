6 份全部抽出（没有未抽出的份）。

# 六份 JSON 格式抽取结果

> **阅读前必看（本框为后加的阅读索引，下方表格与骨架仍是原型抽取原文快照、未改）**：本文件只代表被删原型当时的 JSON 长相。经过票 03 已确认项与票 08 定稿（用户已拍板），实施时以下抽取内容已被覆盖，**不要照字面实现**：
> - **`excluded_reason` 已全部废除**：第 47 行、第 57 行（1.3 节）及所有模型/子元素里的 `excluded_reason` 都不采用，字段白名单不含它（票 03 第 6 条）；替换规则为「按 `model_form` + 档位核对期望 TCOV 键集合 == 实际可行键集合」。
> - **`coverage_map` 去掉 `status`**：只留 `{tcov, tc_refs}`（票 03 已确认第 3 条）；`batches` 顶层键已整体废除（票 03 已确认第 8 条，用户拍板），原 `batch`/`target`/`note` 全取消，`Test Procedure Specification.json` 顶层只剩 `procedures`；落成形态直接按 `procedures[].executor` 分流（`脚本`→可跑测试，`控制器`/`子代理`→评测用例）。下方 3.2 节与骨架里的 `batches` 仅为原型快照保留。
> - **`strength` 在模型顶层 `models[].strength` 不在 `strategy` 内**：基线 `models[].strategy` 只有 `techniques`、`note` 两键；票 03 第 11、12 条最终拍定在 `strategy` 增 `variant`（`strategy` 白名单最终固定 **3 键 `{techniques, note, variant}`**——原拟加的 `required_coverage` 已随第 5 题决定删除），且 `strategy.techniques` 固定 1 项等于 `model_form` 对应技术全称。档位单一事实源：组合读顶层 `strength`（`strategy.variant` 固定 `""`，核对 `TCOV.variant == models[].strength`），分类树/状态转移读 `strategy.variant`（核对 `TCOV.variant == strategy.variant`），四门 `strategy.variant` 与 `TCOV.variant` 均为 `""`。`strength` 值 `成对测试` 已拍板统一为 `成对`，`variant` 各形态值域已定稿（见票 03 第 9 条：组合四词、分类树 `最小化`/`最大化`、状态转移 `全状态`/`全转移`/`0-switch`/`1-switch` 等、无档位四门 `""`；基线 `variant` 全 `""` 只是原型未填）。原型基线 `strategy.techniques` 也是每模型 1 项，与单值规则一致。下方快照表里的「`required_coverage` 未见于基线」即正确状态。
> - **`risk_level` 与覆盖率 100% 口径（票 03 第 12 条最终拍板）**：`risk_level` **只保留在有档位三门（`分类树`、`组合`、`状态转移`）的 `models[].risk_level`**（必填 `高`/`中`/`低`，只用于模型选档）；下方快照里的 `coverage_items[].risk_level`（120 行）、`cases[].risk_level`（136 行）、`procedures[].risk_level`（216 行）以及无档位四门模型上的 `risk_level` **全部删除**，各自白名单不含它。完成准则统一按所选档位全部可行覆盖项 **100% 由脚本检测**（可行 TCOV `tc_refs` 必须非空，无 `<100%` 砍子集分支），原低准则子集判据 `5.3` 已撤销、`5.4` 改为审三门模型 `risk_level` 与选档相符。下方各字段表/骨架中的 `risk_level` 仅为原型快照保留。
> - **`TP` 字段注释修正**：`change_scope` 指「跑这条规程会不会改动测试项本体（`只读`/`会写`）」，不是抽取表里的「环境改动范围」（票 03 第 7 条）；`stop_condition` 键已改名为 **`stop_and_teardown`**（票 03 第 15 条拍定，原 `stop_condition` 键废除、写了报未知字段；`procedures[]` 白名单固定 12 键，去掉 `risk_level`/`batch`，`tp_refs`→`pre_tp_refs`、`stop_condition`→`stop_and_teardown`），语义含模板「停止与结束」全部内容（有序停止操作 + 收尾/复位/清理动作，或如实无残留说明；不得只写中止触发阈值条件）；`rationale` 对应模板第九节「依据」栏（事实凭据与出处，非泛义主观理由）。
> - **状态转移元素指向与档位**：`全状态` 档 `trace_refs.element_ids` 写**状态名字符串本身**（与 `states` 双射），该档 `transitions` 豁免「必须被 TCOV 引用」；`N-switch` 档 `element_ids` 是**有序转换 `id` 列表**（长度 N+1，允许重复走同一转换如自环，豁免数组内不重复），档位字符串写 `1-switch`/`2-switch`…（`variant` 完整正则 `^(全状态|全转移|0-switch|[1-9]\d*-switch)$`），`0-switch` 不变（票 03 第 7、9 条）。抽取第 116 行只写「转换 `"T1"`」是概括不全。
> - **`excluded_reason` 之外的可导出元素唯一口径**：不可行规则（`infeasible_reason` 非空）**不导出 TCOV、不被 `trace_refs` 指向**（已拍定；且 `rules[].infeasible` 布尔已拍板删除，`rules[]` 只留 `{id, conditions, actions, infeasible_reason, merged_note}` 5 键，见票 03 第 10 条）；`DEC` 订正/撤销不改旧 `model_decisions`，新增以 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 起头的条目，`step` 归属按票 08 第 7.2 条。
> - **`procedures[].tp_refs` 改名为 `pre_tp_refs`（票 03 第 13 条，用户拍定方案 C）**：`TP` 的前序依赖规程数组键名固定为 **`pre_tp_refs`**，只装必须先于本 TP 执行完的前序依赖规程编号（不含自身、后继、并行）；**原 `tp_refs` 键废除**（白名单不含，写了报未知字段）。`relation` 为非空自然语言关系说明。下方字段表（原 226 行）与骨架里的 `"tp_refs": ["TP-2"]` 是原型快照未改，实施时改成 `TP-1` 写 `"relation": "先于 TP-2"`、`"pre_tp_refs": []`，`TP-2` 写 `"pre_tp_refs": ["TP-1"]`。
> - **`data_items[]` 增 `body`、白名单固定 5 键（票 03 第 14 条）**：`Test Data Requirements.json` 的 `data_items[]` 字段白名单固定 **`{id, english_name, description, body, reset_requirement}`**（`body` 必有且为 string）。`body` 只放逐字照抄的正文/文件全文原文（不混规格说明句），`description` 只放规格说明（元素名与值域、匿名化、编码/换行字节规格、来源或生成规则）。方案内给了逐字原文就填 `body`（非空），只给规则/来源填 `""`；非文件消息类 `body` 必须非空（由模板 + `7.3-a` 强审）。下方字段表与骨架里的 4 键为原型快照。
> - **`executor` 固定严格裸三值枚举（票 03 第 16 条）**：`procedures[].executor` 值严格全等于 `脚本`/`控制器`/`子代理`（`==` 全等，不带括号说明），模板第 145 行「可带一句括号说明」不采用；补充执行方式说明写进 `goal` 或 `startup`。下方原型样例 `executor` 本就是裸值，保持一致。
> - **判定表 `rules[]` 键完备与 `actions` 值域收紧（票 03 第 17 条）**：每条规则 `conditions` 键集必须恰等于全部 `condition_stubs[].id`、`actions` 键集恰等于全部 `action_stubs[].id`（脚本绝不缺键补 `"-"`）。`actions` 不再笼统 `Y/N/-`：可行规则（`infeasible_reason == ""`）`actions[k]` 只允许 `"Y"`/`"N"`（禁 `"-"`），不可行规则允许 `"Y"`/`"N"`/`"-"`（`"-"` 对应技术文件 `*` 无对应动作）；任意两条规则条件取值元组相同报重复。
> - **状态转移模型补 `events` 与 `transitions[].valid`（票 03 第 18 条）**：状态转移模型新增 `events`（非空不重复 string 数组，事件全集）；`transitions[]` 每条 7 键 `{id, from, event, guard, to, action, valid}`（`valid` 为 boolean，`valid:false` 为无效/空转移条目，惯例 `to == from`、`action == "-"`）；每个 `(状态 × 事件)` 格子至少一条记录（`guard` 分支可多条）。四档期望键集 `E`：`全状态` 查 `states` 名字；`0-switch` 取 `valid:true` 的转换 id；`全转移` 取全部转换 id（含 `valid:false`）；`N-switch` 只在 `valid:true` 转换上 DFS 枚举 `N+1` 步有序 id 序列。**`valid:false` 对应 TCOV 默认可行须挂 TC（负向实测），不是 `infeasible`**。下方原型字段表里 `transitions[]` 的 6 键是快照。
> - **等价类强制 1 类 1 TCOV 双射（票 03 第 19 条）**：每条等价类 TCOV `element_ids` 长度 1 写单个 `classes[].id`，全部等价类（含不可行类 TCOV）与 `classes[].id` 全集一一双射；`T = len(classes) − 不可行 TCOV 条数`；一条 TC 覆盖多个等价类用 `coverage_map` 同 TC 挂多条 TCOV 表达（最小化方式），不合并 TCOV；`流程.md` TD2 旧合并示例按此重写。
> - **组合不可行 TCOV 留清单标 `infeasible_reason`（票 03 第 20 条）**：组合全部 TCOV 键集 == 档位全集 `E`（含不可行项），撞 `constraints[].forbid` 的键必标 `infeasible_reason`（命中 = 组合键包含 `forbid` 全部键值对），`T = |E| − 不可行 TCOV 条数` 四档通用；`forbid` 为 `{参数名: 取值}` 对象、基线为空数组。
> - **边界值模型补 `param` 与 `target_value`（票 03 第 21 条拍定包 A）**：边界值模型 `classes[]` 白名单固定 6 键 `{id, name, min, max, step, param}`（`param` 为物理参数标识、同一物理参数全部区间共用，`step` 为增量距离且 `> 0`，`min <= max`）；边界值 `coverage_items[]` 必填 `target_value`（number，目标边界点值；非边界值 TCOV 写它报未知字段）；`boundaries[].value` 须等于所属 class 的 `min`（`lower`）或 `max`（`upper`）；期望点值全集 `P` 由各边界按二值/三值生成（二值 `lower → {min, min − step}`、`upper → {max, max + step}`；三值 `lower → {min − step, min, min + step}`、`upper → {max − step, max, max + step}`）后按 `param` 分组去重并集得到，全部边界 TCOV（可行与不可行都算）的 `(param, target_value)` 与 `P` 一一双射（每条 `target_value ∈ points(B)`），`T = |P| − 不可行 TCOV 条数`。下方 69 行边界 `classes[]`/`boundaries[]` 与 125–134 行 TCOV 字段表是原型快照（无 `param`/`target_value`）。

- 抽取来源：`prototype.html`（磁盘原文件已删除，取自 git 提交 `3cfc5e8~1` 的 `.scratch/test-design-redesign/prototype-7tech/prototype.html`）。
- 存放形式：HTML 里没有 `<script>` 变量、没有 `JSON.parse(...)`、没有 JS 对象字面量。6 份 JSON 全部集中在 `<h2>11. 附：基线六份 JSON 源文件全文…</h2>` 一节下，各自包在 `<details><summary>短名</summary><pre>…</pre></details>` 中，`<pre>` 内是 HTML 实体转义后的标准 JSON 文本（双引号键、无尾逗号，`html.unescape` 后 `json.loads` 一次通过）。
- 命名风格：所有键名均为英文 `snake_case`（无中文键名）；自由文本值多为中文；枚举值中英文都有（如 `status` 用英文 `covered`，`model_form`、`assertion_layer` 用中文枚举）。
- 引用通用写法：引用其它条目一律用「编号字符串」或「编号字符串数组」（如 `"TM-1"`、`["TC-1"]`、`["DATA-1"]`），不内嵌被引用对象。例外只有三种：
  1. `coverage_items[].trace_refs` 为对象数组 `[{"tm_ref": "TM-1", "element_ids": [...]}]`；
  2. `rules[].conditions`、`rules[].actions`、`constraints[].forbid`、`base_values` 是「动态键字典」（键名来自桩 id 或参数 name，不是固定键名）；
  3. `model_trace` 用 `{basis, tm_refs[], note}` 做「需求依据 → 模型编号列表」的粗粒度关联。
- 顶层编号前缀一览：`TM-<n>`（模型）、`TCOV-<n>`（覆盖项）、`TC-<n>`（测试用例）、`TP-<n>`（测试规程）、`DATA-<n>`（测试数据项）、`ENV-<n>`（环境项）、`DEC-<n>`（决策，跨 `user_decisions` 与 `model_decisions` 连续编号）。各条目另有 `english_name`，规则 `^[a-z][a-z0-9_]*$`（基线中形如 `atm_session_state`、`cov_01`、`case_1`、`run_script_atm_cases`、`test_card`、`atm_simulator`）。
- `risk_level`：字符串，基线样例出现 `"高"`、`"中"`（TC/TP/TCOV 样例均为 `"中"`）。
- 「覆盖率自检」说明：第 11 节 `case` 这份 JSON 实测只有 4 个顶层键（`coverage_items`、`cases`、`common_preconditions`、`coverage_map`），字段字典也只声明这 4 个，JSON 内没有覆盖率自检字段（覆盖率 T / N / C 是检查脚本在运行报告中计算的文本输出，不落在 JSON 键里）。

---

## 1. 测试模型规格说明（Test Model Specification）

- 来源定位：第 6055 行 `<details><summary>model</summary><pre>`（对应文件名 `Test Model Specification.json`）。第 272、333、444、500、536、569、606、692 行另有 `models[]` 的 8 个单模型 `<pre>` 片段（非整份文件）。
- 顶层结构：JSON 对象，2 个键：`models`（数组，8 项）、`model_trace`（数组，3 项）。

### 1.1 顶层与公共字段表

| 字段名 | 类型 | 取值形态/引用方式 |
| --- | --- | --- |
| `models` | array[object] | 模型列表；每项含 6 个公共字段 + 该 `model_form` 专属结构字段 |
| `models[].id` | string | 编号 `"TM-<n>"`，如 `"TM-1"` |
| `models[].english_name` | string | 英文短名下划线命名，如 `"atm_session_state"` |
| `models[].goal` | string | 模型目标（自由文本字符串） |
| `models[].risk_level` | string | 样例出现 `"高"`、`"中"` |
| `models[].strategy` | object | 子字段 `techniques`（array[string]，1 项）+ `note`（string） |
| `models[].strategy.techniques` | array[string] | 枚举 7 门技术名：`状态转移测试`、`判定表测试`、`分类树方法`、`等价类划分`、`组合测试`、`边界值分析`、`场景测试` |
| `models[].strategy.note` | string | 策略说明字符串（档位等信息写在文本里） |
| `models[].model_form` | string | 7 值枚举（中文短名）：`状态转移`、`判定表`、`分类树`、`等价类`、`组合`、`边界值`、`场景`；决定本条模型用哪组结构字段 |
| `model_trace` | array[object] | 需求依据 → 模型追溯列表 |
| `model_trace[].basis` | string | 依据描述字符串（文本中含需求编号如 `REQ-...`） |
| `model_trace[].tm_refs` | array[string] | 引用 `models[].id`，形如 `["TM-1", "TM-2"]` |
| `model_trace[].note` | string | 备注字符串（可为空串 `""`） |

### 1.2 按 model_form 分的模型本体结构字段（均为结构化 JSON，非字符串 DSL）

每种 `model_form` 的模型条目 = 6 个公共字段 + 下表对应行的字段（白名单字段，不多加）：

| model_form | 专属字段 | 子字段与类型、枚举/引用 |
| --- | --- | --- |
| `状态转移` | `states`、`transitions` | `states`: array[string]（状态名）；`transitions`: array[object]，元素 `{id, from, event, guard, to, action}` 全 string（`id` 如 `"T1"`，`from`/`to` 取 `states` 里的状态名，`guard` 可为 `""`）；可选 `excluded_reason`（string，见 1.3） |
| `判定表` | `condition_stubs`、`action_stubs`、`rules` | `condition_stubs[]`: `{id, name, values}`（`id` 如 `"C1"`，`values` 为 string 数组如 `["Y","N"]`）；`action_stubs[]`: `{id, name}`（`id` 如 `"A1"`）；`rules[]`: `{id, conditions, actions, infeasible, infeasible_reason, merged_note}`——`id` 如 `"R1"`；`conditions` 是 object（键=条件桩 id，值 ∈ `"Y"`/`"N"`/`"-"`）；`actions` 是 object（键=动作桩 id，值 ∈ `"Y"`/`"N"`/`"-"`）；`infeasible` 为 boolean；`infeasible_reason`、`merged_note` 为 string（可空串） |
| `分类树` | `tree` | 递归节点 object：`{id: string, label: string, children: array[object]}`，根 `id` 如 `"ROOT"`，叶节点 `children: []` |
| `等价类` | `classes` | `classes[]`: `{id, stage, group, kind, condition}` 全 string（`id` 如 `"EC-1"`；`stage` ∈ `{输入处理, 内部处理, 输出处理}`；`group` 为分组名；`kind` ∈ `{有效, 无效}`；`condition` 为条件表达式文本） |
| `组合` | `strength`、`parameters`、`constraints`（另条件可选 `base_values`） | `strength` ∈ `{完全组合, 成对测试, 单一选择, 基本选择}`；`parameters[]`: `{id, name, values}`（`id` 如 `"P1"`，`name` 参数名，`values` 为 string 数组）；`constraints[]`（基线为空数组 `[]`，字段结构来自字段字典）: `{id: string, forbid: object, reason: string}`，其中 `forbid` 为 `{参数name: 取值字符串}`；`base_values`（object，`基本选择` 档位必填，基线未出现）形如 `{参数name: 取值字符串}` |
| `边界值` | `boundary_method`、`classes`、`boundaries` | `boundary_method` ∈ `{二值边界, 三值边界}`；`classes[]`（此处是区间而非等价类）: `{id, name, min, max, step}`（`id` 如 `"R-AMT"`，`name` string，`min`/`max`/`step` 为 number）；`boundaries[]`: `{id, class_id, side, value}`（`id` 如 `"B-MIN"`，`class_id` 引用 `classes[].id`，`side` ∈ `{lower, upper}`，`value` number） |
| `场景` | `actors`、`steps`、`scenarios` | `actors[]`: `{id, name}`（全 string，`id` 如 `"U"`/`"S"`）；`steps[]`: `{id, actor, action}`（全 string，`actor` 引 `actors[].id`）；`scenarios[]`: `{id, kind, title, step_ids}`（`id` 如 `"SC-1"`，`kind` ∈ `{主场景, 备选场景}`，`title` string，`step_ids` 为引用 `steps[].id` 的 string 数组） |

### 1.3 可选豁免字段（基线样例未出现，来自字段字典声明）

- `excluded_reason`（string）：挂在可导出模型元素对象上的可选字段（如 `transitions[]`、分类树叶子节点、`boundaries[]`、`scenarios[]` 等），非空字符串。

### 1.4 最小骨架示例 JSON

```json
{
  "models": [
    {
      "id": "TM-1",
      "english_name": "model_en_name",
      "goal": "模型目标文本",
      "risk_level": "高",
      "strategy": {
        "techniques": ["状态转移测试"],
        "note": "策略说明"
      },
      "model_form": "状态转移",
      "states": ["状态甲"],
      "transitions": [
        {
          "id": "T1",
          "from": "状态甲",
          "event": "事件",
          "guard": "",
          "to": "状态甲",
          "action": "动作"
        }
      ]
    }
  ],
  "model_trace": [
    {
      "basis": "依据说明文本",
      "tm_refs": ["TM-1"],
      "note": ""
    }
  ]
}
```

---

## 2. 测试用例规格说明（Test Case Specification，含 TCOV、TC、对应表）

- 来源定位：第 6545 行 `<details><summary>case</summary><pre>`（对应文件名 `Test Case Specification.json`）。第 729 行另有一条 TCOV 单项 `<pre>` 示例。
- 顶层结构：JSON 对象，4 个键：`coverage_items`（27 项）、`cases`（26 项）、`common_preconditions`（字符串）、`coverage_map`（27 项）。无覆盖率自检字段。

### 2.1 `coverage_items[]`（TCOV 覆盖项）字段表

| 字段名 | 类型 | 取值形态/引用方式 |
| --- | --- | --- |
| `id` | string | `"TCOV-<n>"`，如 `"TCOV-1"` |
| `english_name` | string | 如 `"cov_01"` |
| `description` | string | 覆盖项描述文本（非结构化） |
| `risk_level` | string | 样例为 `"中"` |
| `technique` | string | 7 门技术枚举（与 `strategy.techniques` 同一套值）：`状态转移测试`、`判定表测试`、`分类树方法`、`等价类划分`、`组合测试`、`边界值分析`、`场景测试` |
| `variant` | string | 覆盖档位标识字符串（基线 27 条全部为 `""`） |
| `trace_refs` | array[object] | 每项 `{tm_ref: string, element_ids: array[string]}` |
| `trace_refs[].tm_ref` | string | 引用模型编号 `"TM-<n>"` |
| `trace_refs[].element_ids` | array[string] | 模型内部元素编号字符串列表，写法随技术而变：转换 `"T1"`、规则 `"R1"`、分类树叶子 `"L-AMT-S"`（一条 TCOV 可放多个如 `["L-AMT-S","L-CH-SELF"]`）、等价类 `"EC-1"`、组合 P-V 对 `"渠道=本行"`（一个组合放多个 `"参数名=值"`）、边界 `"B-MIN"`、场景 `"SC-1"` |
| `infeasible_reason` | string | 不可行原因文本；可行项写空串 `""`（不可行项非空，基线 1 条非空）。注意 TCOV 自身没有 `status` 字段，`status` 在 `coverage_map` 里 |

### 2.2 `cases[]`（TC 测试用例）与 `common_preconditions` 字段表

| 字段名 | 类型 | 取值形态/引用方式 |
| --- | --- | --- |
| `common_preconditions`（顶层） | string | 公共前置条件文本 |
| `cases[].id` | string | `"TC-<n>"`，如 `"TC-1"` |
| `cases[].english_name` | string | 如 `"case_1"` |
| `cases[].goal` | string | 用例目标文本 |
| `cases[].risk_level` | string | 样例为 `"中"` |
| `cases[].preconditions` | string | 前置条件字符串（可在文本内带 `ENV-1` 编号，非结构化引用） |
| `cases[].input` | string | 输入描述（字符串，非键值对象） |
| `cases[].expected` | string | 预期结果（字符串，非数组/对象） |
| `cases[].assertion_layer` | string | 枚举 2 值：`落在输出上`、`要读执行过程` |
| `cases[].data_refs` | array[string] | 引用 `DATA-<n>` 编号字符串，如 `["DATA-1"]` |
| `cases[].env_refs` | array[string] | 引用 `ENV-<n>` 编号字符串，如 `["ENV-1"]` |
| `cases[].pre_tc_refs` | array[string] | 引用其它 `TC-<n>` 编号字符串（前置用例），基线样例全为 `[]` |

### 2.3 `coverage_map[]`（TCOV ↔ TC 对应表）字段表

| 字段名 | 类型 | 取值形态/引用方式 |
| --- | --- | --- |
| `tcov` | string | 引用覆盖项编号 `"TCOV-<n>"`（不是 `tcov_id`，是 `tcov`） |
| `status` | string | 覆盖结清状态枚举：`covered`、`infeasible`、`uncovered`（基线样例实际出现前两种） |
| `tc_refs` | array[string] | 引用 `cases[].id`（`"TC-<n>"`）的字符串数组；`infeasible` 行写 `[]` |

TCOV ↔ TC 关联结构总结：不用内嵌数组互相引用，而是单独一张 `coverage_map` 表，每行用 `tcov`（单个 TCOV 编号字符串）+ `tc_refs`（TC 编号字符串数组）关联；`cases[]` 里没有指向 TCOV 的字段，`coverage_items[]` 里也没有指向 TC 的字段。

### 2.4 最小骨架示例 JSON

```json
{
  "coverage_items": [
    {
      "id": "TCOV-1",
      "english_name": "cov_01",
      "description": "覆盖项描述",
      "risk_level": "中",
      "technique": "状态转移测试",
      "variant": "",
      "trace_refs": [
        {
          "tm_ref": "TM-1",
          "element_ids": ["T1"]
        }
      ],
      "infeasible_reason": ""
    }
  ],
  "cases": [
    {
      "id": "TC-1",
      "english_name": "case_1",
      "goal": "用例目标",
      "risk_level": "中",
      "preconditions": "前置条件文本",
      "input": "输入文本",
      "expected": "预期结果文本",
      "assertion_layer": "落在输出上",
      "data_refs": ["DATA-1"],
      "env_refs": ["ENV-1"],
      "pre_tc_refs": []
    }
  ],
  "common_preconditions": "公共前置条件文本",
  "coverage_map": [
    {
      "tcov": "TCOV-1",
      "status": "covered",
      "tc_refs": ["TC-1"]
    }
  ]
}
```

---

## 3. 测试规程规格说明（Test Procedure Specification，TP）

- 来源定位：第 7650 行 `<details><summary>proc</summary><pre>`（对应文件名 `Test Procedure Specification.json`）。
- 顶层结构：JSON 对象，2 个键：`procedures`（数组，2 项）、`batches`（数组，2 项）。

### 3.1 `procedures[]` 字段表

| 字段名 | 类型 | 取值形态/引用方式 |
| --- | --- | --- |
| `id` | string | `"TP-<n>"`，如 `"TP-1"` |
| `english_name` | string | 如 `"run_script_atm_cases"` |
| `goal` | string | 规程目标文本 |
| `risk_level` | string | 样例为 `"中"` |
| `executor` | string | 执行器标识，样例出现 `"脚本"`、`"子代理"`（字段字典文字另提到控制器，非样例取值） |
| `change_scope` | string | 环境改动范围，样例出现 `"只读"` |
| `startup` | string | 启动准备说明文本（可在文本中带 `ENV-1`） |
| `ordered_tc_refs` | array[string] | 有序 TC 编号列表，元素为 `"TC-<n>"`（顺序即执行顺序） |
| `relation` | string | 规程间先后关系文本（文本中含 `"TP-2"` 等编号） |
| `stop_condition` | string | 停止条件文本 |
| `env_refs` | array[string] | 引用 `ENV-<n>`，如 `["ENV-1"]` |
| `data_refs` | array[string] | 引用 `DATA-<n>`，如 `["DATA-1"]`（可为 `[]`） |
| `tp_refs` | array[string] | 引用其它 `TP-<n>` 编号字符串，如 `["TP-1"]` |

### 3.2 `batches[]` 字段表

| 字段名 | 类型 | 取值形态/引用方式 |
| --- | --- | --- |
| `batch` | string | 批次名称（样例 `"脚本批"`、`"过程批"`），注意键名是 `batch` 不是 `id` |
| `tp_ref` | string | 引用 `procedures[].id` 的单个编号字符串 `"TP-<n>"`（字段名为单数 `tp_ref`，不是数组） |
| `target` | string | 落点目录字符串，样例 `"cases/"`、`"tests/"` |
| `note` | string | 备注文本 |

### 3.3 最小骨架示例 JSON

```json
{
  "procedures": [
    {
      "id": "TP-1",
      "english_name": "run_script_cases",
      "goal": "规程目标文本",
      "risk_level": "中",
      "executor": "脚本",
      "change_scope": "只读",
      "startup": "启动准备文本",
      "ordered_tc_refs": ["TC-1", "TC-2"],
      "relation": "先于 TP-2",
      "stop_condition": "停止条件文本",
      "env_refs": ["ENV-1"],
      "data_refs": ["DATA-1"],
      "tp_refs": ["TP-2"]
    }
  ],
  "batches": [
    {
      "batch": "脚本批",
      "tp_ref": "TP-1",
      "target": "tests/",
      "note": "备注文本"
    }
  ]
}
```

---

## 4. 测试数据需求（Test Data Requirements，DATA）

- 来源定位：第 7737 行 `<details><summary>data</summary><pre>`（对应文件名 `Test Data Requirements.json`）。
- 顶层结构：JSON 对象，1 个键：`data_items`（数组，基线 1 项）。

| 字段名 | 类型 | 取值形态/引用方式 |
| --- | --- | --- |
| `data_items[].id` | string | `"DATA-<n>"`，如 `"DATA-1"`（被 `cases[].data_refs`、`procedures[].data_refs` 引用） |
| `data_items[].english_name` | string | 如 `"test_card"` |
| `data_items[].description` | string | 数据描述文本 |
| `data_items[].reset_requirement` | string | 重置要求文本 |

最小骨架示例 JSON：

```json
{
  "data_items": [
    {
      "id": "DATA-1",
      "english_name": "data_en_name",
      "description": "测试数据描述",
      "reset_requirement": "重置要求文本"
    }
  ]
}
```

---

## 5. 测试环境需求（Test Environment Requirements，ENV）

- 来源定位：第 7748 行 `<details><summary>env</summary><pre>`（对应文件名 `Test Environment Requirements.json`）。
- 顶层结构：JSON 对象，1 个键：`environment_items`（数组，基线 1 项）。

| 字段名 | 类型 | 取值形态/引用方式 |
| --- | --- | --- |
| `environment_items[].id` | string | `"ENV-<n>"`，如 `"ENV-1"`（被 `cases[].env_refs`、`procedures[].env_refs` 引用） |
| `environment_items[].english_name` | string | 如 `"atm_simulator"` |
| `environment_items[].item_name` | string | 环境项名称文本（注意键名是 `item_name`，不是 `name`） |
| `environment_items[].description` | string | 环境说明文本 |

最小骨架示例 JSON：

```json
{
  "environment_items": [
    {
      "id": "ENV-1",
      "english_name": "env_en_name",
      "item_name": "环境项名称",
      "description": "环境说明文本"
    }
  ]
}
```

---

## 6. 决策依据（Decision Basis，DEC）

- 来源定位：第 7759 行 `<details><summary>dec</summary><pre>`（对应文件名 `Decision Basis.json`）。
- 顶层结构：JSON 对象，2 个键：`user_decisions`（数组，基线 1 项）、`model_decisions`（数组，基线 3 项）。两个数组的条目字段完全相同（6 个键），靠所属数组区分用户决策与模型决策，`id` 在两个数组合起来后连续编号（基线 `DEC-1` 在 `user_decisions`，`DEC-2`~`DEC-4` 在 `model_decisions`）。

### 6.1 `user_decisions[]` 与 `model_decisions[]` 条目字段表

| 字段名 | 类型 | 取值形态/引用方式 |
| --- | --- | --- |
| `id` | string | `"DEC-<n>"`，1 起连续编号（如 `"DEC-1"`） |
| `step` | string | 决策发生的步骤，格式 `"第 <n> 步"`（形如 `"第 0 步"`～`"第 6 步"`） |
| `decision` | string | 决策内容文本（字符串，非结构化对象） |
| `alternatives` | string | 备选方案文本（字符串，不是数组） |
| `rationale` | string | 理由文本（字符串） |
| `source` | string | 来源类别字符串：`user_decisions` 样例为 `"用户给的"`；`model_decisions` 样例为 `"技能定的"`、`"从测试项推的"` |

注：除 `id` 外的 5 个字段（`step`、`decision`、`alternatives`、`rationale`、`source`）在 HTML 规则文本中合称「五栏」。条目中没有任何指向 TM/TCOV/TC 的结构化引用字段，关联只可能写在文本里。

### 6.2 最小骨架示例 JSON

```json
{
  "user_decisions": [
    {
      "id": "DEC-1",
      "step": "第 0 步",
      "decision": "决策内容文本",
      "alternatives": "备选方案文本",
      "rationale": "理由文本",
      "source": "用户给的"
    }
  ],
  "model_decisions": [
    {
      "id": "DEC-2",
      "step": "第 2 步",
      "decision": "模型决策文本",
      "alternatives": "备选方案文本",
      "rationale": "理由文本",
      "source": "技能定的"
    }
  ]
}
```
