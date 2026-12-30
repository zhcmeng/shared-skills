6 份全部抽出（没有未抽出的份）。

# 六份 JSON 格式抽取结果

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
