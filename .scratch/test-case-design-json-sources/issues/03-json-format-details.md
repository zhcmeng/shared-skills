# 六个 JSON 格式基线与待定的格式细节

Type: grilling
Status: open

## Question

六个 JSON 的精确格式基线：以哪份格式为基础、字段上做什么修正、哪些扩展字段不加，以及还剩几处字段写法细节（`batches` 落点写法、组合档位词统一、判定表不可行双处表示）定不下来。处理本票时先读地图 `map.md` 的 Notes 和 [context/prototype-json-formats.md](../context/prototype-json-formats.md)。按 `grilling` 方式一次只问一个问题、每题给推荐答案。

### 已确认的子决策（用户已在 Q2、Q13 拍板，不需再问）

1. **以原型基线六份 JSON 格式为基础复用**：来源为被删原型 `prototype-7tech/prototype.html`（父提交 `3cfc5e89594c7391f38d57f38b73b38a23bdb30d~1` 内 `.scratch/test-design-redesign/prototype-7tech/prototype.html`）末尾 `<h2>11. 附：基线六份 JSON 源文件全文…</h2>` 下的 6 个 `<details><summary>…</summary><pre>…</pre>` 块。完整字段表与最小骨架示例已保存在 `context/prototype-json-formats.md`，不要再读原型其它部分。用户明确说「这 6 份格式还是可以利用的」，并在 Q13 回答「两个都OK」确认以此为基础复用。
2. **原型格式的通用特征（随基线采用）**：
   - 键名全英文 `snake_case`，自由文本值中文；枚举按原型取值。
   - 引用其它条目一律用编号字符串或编号字符串数组（如 `"TM-1"`、`["TC-1"]`），不内嵌被引用对象（`trace_refs` 等已定义的结构除外）。
   - 编号前缀 `TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`；`english_name` 形如 `^[a-z][a-z0-9_]*$`。
   - 模型本体是**结构化 JSON 字段而非字符串**，由 `models[].model_form`（7 值：`状态转移`、`判定表`、`分类树`、`等价类`、`组合`、`边界值`、`场景`）决定启用哪组结构字段；可导出模型元素用元素 id 标识（转换 `T1`、规则 `R1`、分类树叶节点 `id`、等价类 `EC-1`、组合 `"参数名=值"`、边界 `B-…`、场景 `SC-…`）。
   - `coverage_items[].trace_refs` 为 `[{"tm_ref": "TM-1", "element_ids": [...]}]`，直接指向来源模型元素。
   - `TC` 有结构化 `data_refs`、`env_refs`、`pre_tc_refs`（前置用例编号数组）；`TP` 有 `ordered_tc_refs`（有序 TC 编号数组）、`tp_refs`、`data_refs`、`env_refs`。
   - `DEC` 顶层分 `user_decisions`、`model_decisions` 两个数组，条目 6 字段：`id`（跨两数组 1 起连号）、`step`（如 `"第 0 步"`）、`decision`、`alternatives`（字符串）、`rationale`、`source`（`用户给的`/`技能定的`/`从测试项推的`）。
   - **JSON 里没有「覆盖率自检」字段**：覆盖率 `T/N/C` 由脚本算出写在运行报告里，不写进六个 JSON。
3. **四处修正在 Q13 已获用户认可（方向已定，具体写法见下面待确认项）**：
   - 去掉 `coverage_map[].status` 双处冗余：`coverage_map` 只存 `{tcov, tc_refs}`（`tcov` 单字符串、`tc_refs` 为 TC 编号数组）；是否不可行看 `coverage_items[].infeasible_reason` 非空；覆盖状态（已覆盖 / 不可行 / 未覆盖）由脚本按规则推导，不靠人填 `status`。
   - `batches[].target` 落地方式中立化（不保留 `"tests/"`、`"cases/"` 这种具体落点目录——现行 `SKILL.md`「六份里不许出现的东西」规定通用稿不认落地方式、不写落地目录；具体怎么改见待确认子问题 1）。
   - 组合档位词统一（`strength` 现用 `成对测试`，`覆盖率与完成准则.md` 用 `成对`；具体统一成哪个词见待确认子问题 2）。
   - `variant` 明确写所选档位：有档位的三门（分类树方法、组合测试、状态转移测试）写所选档位名（取值与 `覆盖率与完成准则.md` 档位名一致），无档位的四门写 `""`；脚本核对 `coverage_items[].technique` + `variant` 与模型 `strategy` 声明对应一致。`strength`（模型级组合档位）与 `variant`（覆盖项级档位）的关系由脚本核对一致（同组合同一模型下口径一致，具体校验规则在设计阶段细化）。
4. **不加两类字段（用户在 Q13 明确认可不加）**：
   - 不给 `TC` 加结构化参数取值字段：`input`、`preconditions`、`expected` 保持字符串。理由：输入是自然语言原话时参数值要模型自己抽，脚本拿模型抽的值核对模型写的输入等于自证，不增加独立证据；「输入是否走到该覆盖项」归语义子代理判。
   - 不给 `DEC` 加「决策类别」字段：模型自己贴类别只能查到贴了标签，还会逼出空壳标签；`DEC` 只用已有的 `step`、`source` 做机械检查。
5. **`excluded_reason` 作为排除说明保留**：可导出模型元素上可选 `excluded_reason`（非空字符串表示有意不导出为覆盖项）。脚本的机械判定规则为：可导出模型元素若没有 `TCOV` 的 `trace_refs` 指向它，则该元素必须有非空 `excluded_reason`；有 TCOV 指向但 `trace_refs.element_ids` 引用不存在的元素 id 或 `tm_ref` 不存在，脚本报悬空。`excluded_reason` 理由是否成立交语义判据审（见票 08 组 5），防止拿排除当绕过覆盖的出口。

### 待确认子问题（新会话按顺序一次问一个，每题带推荐答案）

1. **`batches` 最终字段与 `target` 改法**：
   - 现状（原型）：`batches[]` 有 `batch`（批次名字符串）、`tp_ref`（单个 `"TP-…"`）、`target`（如 `"tests/"`、`"cases/"`）、`note`。没有「用例目录名」字段。
   - 推荐：`batches[]` 保留 `batch`、`tp_ref`、`note`，**删掉 `target` 键**；并给 `batch` 规定固定取值枚举 `脚本测试` / `模型评测`（对应现行「各批落到哪」分批准则：判据落在命令/退出码/盘上文件、执行器为 `脚本` 的归 `脚本测试`；判据读模型行为、执行器为 `控制器`/`子代理` 的归 `模型评测`），或者让 `batch` 仍为自由批次名、另由脚本按 `executor` 推导批次类别。二选一请用户拍：推荐「删 `target`，`batch` 固定为 `脚本测试` / `模型评测` 两个枚举值，脚本核对批次类别与 `executor` 一致」。
   - 同时说明（不需问，作为已确定规则）：用例目录名不进六个 JSON，由脚本按 `tp<规程号两位>-<位次两位>-TC-<号>-<英文名>` 规则算出，写在脚本输出/落成材料里供落成读取（与票 05 一致；原型里「用例目录名」本来也不在 JSON 中）。
2. **组合档位词统一成哪套词**：
   - 推荐统一为与 `覆盖率与完成准则.md` 第二、三、四节一致的 `完全组合` / `成对` / `单一选择` / `基本选择`；模型 `strength` 用这套词，`coverage_items[].variant` 也用这套词，脚本直接按同一字符串匹配计算分母公式。分类树 `variant` 用 `最小化`/`最大化`，状态转移 `variant` 用 `全状态`/`0-switch`/`全转移`/`N-switch`（与覆盖率文件一致；原型 `strength` 里 `成对测试` 改为 `成对`）。
3. **判定表 `rules[].infeasible` 布尔与 `infeasible_reason` 的双处表示**：
   - 现状（原型）：`rules[]` 同时有 `infeasible`（boolean）和 `infeasible_reason`（string），与刚去掉的 `coverage_map.status` 同属「同一事实写两处」。
   - 推荐：与 `coverage_map` 同一原则去冗余——删掉 `rules[].infeasible` 布尔键，判定规则是否不可行统一只看 `rules[].infeasible_reason` 非空；脚本检查 `infeasible_reason` 非空的规则不导出为覆盖项（或对应项按不可行口径处理，具体跟覆盖项 T 公式对齐），语义组 5 审不可行理由成不成立。备选：保留 `infeasible` 布尔并由脚本强制「`infeasible == true` 当且仅当 `infeasible_reason` 非空」。请用户在两案中拍（推荐删布尔键去冗余）。
