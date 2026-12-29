# 测评方案载体格式与读写契约

Type: grilling
Status: open
Blocked by: 01

## Question

定测评方案的唯一真相源、文件划分、字段契约与读写方（脚本与下游各自读什么）。本票以票 01 的原型评审结论为输入，不推翻 map Notes 里用户已定的前提（全部由模型修改、移除用户直改规则）。

要定的子问题：

1. **源形态与份数**：六个 JSON 文件（沿用旧六份语义：模型 / 用例 / 规程 / 数据 / 环境 / 决策依据）还是单个 JSON；文件名用英文原名 `.json` 还是新短名。根 `GLOSSARY.md` 中「测评方案」定义为「六份通用测试设计文档的合称」是否需要同步表述（定义本身归这里定，改词文字面归后续设计）。
2. **最终确认源格式**：原型展示的是全 JSON 源；确认是否全 JSON 源，还是某些叙述性内容仍用 Markdown（混合源时明确每一部分各自的唯一源，禁止双写）。
3. **Markdown 视图**：是否生成同名 `.md` 渲染视图（票 01 若已答直接引用）；若保留，渲染是否必须严格按旧模板的文件名、表头与栏目结构输出——盘点结论（`../context/format-and-downstream-notes.md` 第 2、5 节）是只有严格兼容且每次改 JSON 后立即重渲染，`check_docs.py`、`numbering.py`、`skill-upper`、`coding-workflow` 与现有测试才可不动（它们读的仍是渲染出的 `.md`）。给出选择时的取舍依据（视图兼容 vs 检查直接读 JSON 源）。
4. **旧模板中各块的 JSON 结构**：把旧模板每一块对应到 JSON 字段，至少覆盖以下（旧表头与行号见 `../context/format-and-downstream-notes.md` 第 1 节）：
   - 模型文档：`TM-n` 块内 `唯一标识符/英文名/目标/风险等级/测试策略摘要/测试模型`（自由格式文本与表混合）、末尾「依据 → 模型」3 列表；策略摘要集中放在 JSON 哪个字段。
   - 用例文档：覆盖项 5 列（`可追溯性` 栏）、用例表（`前置条件/输入` 里写 DATA/ENV/TC 编号；「公共前置条件」自由文本段）、对应表 3 列（用例格写 `TC-n`、「不可行」或留空）、覆盖率自检 6 列（「覆盖项编号」允许 `TCOV-a～TCOV-b` 区间写法）。原型里的 `infeasible` 布尔 + `coverage_map.status` + 独立字段的口径与旧版「描述栏写不可行原因、对应表写不可行」怎么统一。
   - 规程文档：`TP-n` 块内两列窄表 10 栏（`check_flat` 固定栏位）、「有序执行测试用例」栏、`numbering.py names` 派生的「各批落到哪」6 列（批次/规程/执行器/落到哪/用例目录名/说明，目录名嵌 `TC-n`）——「用例目录名」在 JSON 里是否作为派生字段由脚本生成。
   - 数据/环境：4 列宽表（`check_flat` 固定 4 栏）；数据表下允许的自由文本段。
   - 决策依据：两块结构（`check_decision_blocks` 在 `check_docs.py:1689-1722` 查表落在哪个块与来源一致）在新 JSON 结构下怎么保留语义检查（`user_decisions` 的 `source` 只能是「用户给的」、`model_decisions` 只能是模型判的来源，需对应旧枚举值——旧枚举具体取值读 `check_docs.py` 与模板确认）。
5. **读写方与工具兼容**：
   - `check_docs.py`：改为直接读 JSON 源，还是继续读渲染出的 `.md`（若两者都做，唯一主检查是哪个，避免两套结果不一致）。
   - `numbering.py` / `numbering.json`：发号 `issue` 读写谁（盘点指出改 JSON 后 `numbering.py issue` 的时序要防重号）、`names` 派生、`reconcile`（`skill-upper` 的 `check_landing.py` 会调用）读谁；`numbering.json` 的 `documents`/`define`/`derive`/`checks.dangling_documents` 配置是否改指 `.json`。
   - 编号前缀正则目前硬编码在 `check_docs.py`（不读 `numbering.json`，盘点第 3 节）：这次是否顺手收敛（若属于本图范围外则说明）。

处理时必读：`../context/format-and-downstream-notes.md` 第 1–3、5 节；`../prototype/sample-output/design-out/` 的实际 JSON 与渲染 `.md`。
