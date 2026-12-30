# 测评方案载体格式与读写契约

Type: grilling
Status: claimed
Blocked by: （无）

## Question

定测评方案的唯一真相源、文件划分、字段契约与读写方（脚本与下游各自读什么）。本票不推翻 map Notes 里用户已定的前提（全部由模型修改、移除用户直改规则）。

要定的子问题：

1. **源形态与份数**：六个 JSON 文件（沿用旧六份语义：模型 / 用例 / 规程 / 数据 / 环境 / 决策依据）还是单个 JSON；文件名用英文原名 `.json` 还是新短名。根 `GLOSSARY.md` 中「测评方案」定义为「六份通用测试设计文档的合称」是否需要同步表述（定义本身归这里定，改词文字面归后续设计）。
2. **最终确认源格式**：旧原型（已删除）展示的是全 JSON 源；确认是否全 JSON 源，还是某些叙述性内容仍用 Markdown（混合源时明确每一部分各自的唯一源，禁止双写）。
3. **Markdown 视图**：是否生成同名 `.md` 渲染视图；若保留，渲染是否必须严格按旧模板的文件名、表头与栏目结构输出——盘点结论（`../context/format-and-downstream-notes.md` 第 2、5 节）是只有严格兼容且每次改 JSON 后立即重渲染，`check_docs.py`、`numbering.py`、`skill-upper`、`coding-workflow` 与现有测试才可不动（它们读的仍是渲染出的 `.md`）。给出选择时的取舍依据（视图兼容 vs 检查直接读 JSON 源）。
4. **旧模板中各块的 JSON 结构**：把旧模板每一块对应到 JSON 字段，至少覆盖以下（旧表头与行号见 `../context/format-and-downstream-notes.md` 第 1 节）：
   - 模型文档：`TM-n` 块内 `唯一标识符/英文名/目标/风险等级/测试策略摘要/测试模型`（自由格式文本与表混合）、末尾「依据 → 模型」3 列表；策略摘要集中放在 JSON 哪个字段。
   - 用例文档：覆盖项 5 列（`可追溯性` 栏）、用例表（`前置条件/输入` 里写 DATA/ENV/TC 编号；「公共前置条件」自由文本段）、对应表 3 列（用例格写 `TC-n`、「不可行」或留空）、覆盖率自检 6 列（「覆盖项编号」允许 `TCOV-a～TCOV-b` 区间写法）。旧原型（已删除）里的 `infeasible` 布尔 + `coverage_map.status` + 独立字段的口径与旧版「描述栏写不可行原因、对应表写不可行」怎么统一。
   - 规程文档：`TP-n` 块内两列窄表 10 栏（`check_flat` 固定栏位）、「有序执行测试用例」栏、`numbering.py names` 派生的「各批落到哪」6 列（批次/规程/执行器/落到哪/用例目录名/说明，目录名嵌 `TC-n`）——「用例目录名」在 JSON 里是否作为派生字段由脚本生成。
   - 数据/环境：4 列宽表（`check_flat` 固定 4 栏）；数据表下允许的自由文本段。
   - 决策依据：两块结构（`check_decision_blocks` 在 `check_docs.py:1689-1722` 查表落在哪个块与来源一致）在新 JSON 结构下怎么保留语义检查（`user_decisions` 的 `source` 只能是「用户给的」、`model_decisions` 只能是模型判的来源，需对应旧枚举值——旧枚举具体取值读 `check_docs.py` 与模板确认）。
5. **读写方与工具兼容**：
   - `check_docs.py`：改为直接读 JSON 源，还是继续读渲染出的 `.md`（若两者都做，唯一主检查是哪个，避免两套结果不一致）。
   - `numbering.py` / `numbering.json`：发号 `issue` 读写谁（盘点指出改 JSON 后 `numbering.py issue` 的时序要防重号）、`names` 派生、`reconcile`（`skill-upper` 的 `check_landing.py` 会调用）读谁；`numbering.json` 的 `documents`/`define`/`derive`/`checks.dangling_documents` 配置是否改指 `.json`。
   - 编号前缀正则目前硬编码在 `check_docs.py`（不读 `numbering.json`，盘点第 3 节）：这次是否顺手收敛（若属于本图范围外则说明）。

处理时必读：`../context/format-and-downstream-notes.md` 第 1–3、5 节。

## Comments

### 2026-12-29 用户提出候选：测评文档（或一部分）改 YAML 格式（未拍板）

- 用户问（在差距票 07 的讨论中）：「判据 7 的覆盖率重算与达标判定（数 T、N，算 C，与要求值比）；将测评文档（或一部分）改为 YAML 格式，是否可以起到帮助？」
- 模型分析：
  - 帮助来自「结构化」而非 YAML 本身：覆盖项清单（含 `technique`、`infeasible`）、对应表（`tcov` → `tc_refs`）成结构化字段后，YAML 与 JSON 都能让脚本直接数 T、N、算 C，不用正则切中文表头；完成准则已由票 07 Q2 固定 100%，脚本按常量判 `N == T`，不需要再拆数值字段。
  - 「覆盖率自检」表是脚本算出的结果、不是输入；结构化载体下可由脚本直接写字段，不需主流程抄写结果段。
  - YAML 的代价：隐式类型（`yes`/`no`/`on`/`off`、`1.0`、日期会被转成非字符串）、缩进敏感与重复键、需第三方 PyYAML（本机 6.0.2 可导入，但 `plugin/` 脚本目前全用标准库、无 `import yaml`；技能有「外部依赖不自动安装」规则）；JSON 用标准库、严格无歧义，YAML 1.2 也兼容 JSON。人读可由同名 `.md` 渲染视图承担。
  - 「只改一部分为 YAML」是混合载体（同一文档两套解析、两套渲染、下游部分跟改），不建议；要改按本票的源形态一次选一种。
  - 推荐：载体仍按本票方向选 JSON 源（+ 同名 `.md` 渲染视图）；目标是结构化字段。用户尚未拍板。

### 2026-12-29 用户拍板：完成准则固定 100%（票 07 Q2 答「OK」）

- 完成准则固定为 100%，不再保留「项目测试计划可低于 100%」分支；没有数值字段可拆（要求值是常量）。
- 对票 02 的影响：测试策略摘要里的「完成准则」文字怎么在模板/JSON 里呈现（固定写「覆盖率要求 100%」或由模板内置），随本票模板结构定；相关删改清单见票 07 `## Comments`。

### 2026-12-29 票 07 结论同步（对票 02 的影响，无硬冲突）

- 完成准则固定 100%（Q2）：不拆数值字段；测试策略摘要里完成准则文字写法随本票模板定。
- 覆盖率判定归脚本（Q3）：「覆盖率自检」表按脚本结果写；判据 7 与子代理结果段协议删除。
- DEC 两块都保留（Q5：`用户决策` / `模型决策`、`用户给的` 来源与分块检查照旧）；「用户直接改文档 / 可直接改」写法仍按 map Notes 前提 1 删除。
- DEC 只增不改与第 6 步版本链走 git 提交（Q6）：JSON 源要在提交范围内（`BASE..HEAD`）；DEC 检查走 `check_docs.py --base <BASE>`。
- `check_docs.py` 一个入口（Q7）跑全部机械检查（结构/编号/覆盖率/DEC/不可行结构/范围对账）；字段契约要能让这些检查直接读。
- 不可行项结构归脚本（Q8）：覆盖项清单要有不可行原因字段（旧原型用 `infeasible_reason`，已删除），对应表 `status: infeasible` 且 `tc_refs` 空；字段名随本票字段契约定。

### 2026-12-30 讨论：源与视图的职责划分、skill-upper 纳入需求范围

- 模型说明三种分工：A JSON 唯一源 + 同名 `.md` 渲染视图（JSON 存全部字段与自由文本，`.md` 只存脚本渲染出的排版与派生值）／B `.md` 唯一源 + JSON 导出副本／C 混合源（自由格式大块只存 `.md`）。用户追问：「方案A，如果不是为了看，根本就不需要渲染视图？」
- 模型核实下游后回答：只为人看确实不需要渲染。让 `.md` 必须存在的是**外部 `skill-upper`**（落成模型按六个固定英文文件名读 `.md` 全文；`scripts/check_landing.py` 调 `numbering.py reconcile` 解析 `Test Case Specification.md` 对应表的「不可行」，并在六份 `.md` 里找编号定义处）。仓库内读者都能改读 JSON：`check_docs.py`（票 07 一个入口）、`review_prep.py`（版本链下改读 JSON 源）、`criteria-checker`（提示词不绑六份文件名）、主流程模型自身；仓库内测试与 evals 归票 06 改。模型给了 A1 常驻渲染 / A2 按需渲染（交接前渲染）/ A3 完全不渲染三个选项，当时推荐 A2。
- **2026-12-30 用户拍板（范围变更，定案）**：「skill-upper也纳入本次需求一并处理，不作为限制条件」。
  - 已写入 `map.md` Notes 前提第 5 条与工程约束：允许改 `skill-upper` 源仓库 `C:/Study/skill-up/skills/skill-upper`（含它的 `SKILL.md`、`references/landing.md`、`numbering.json`、`scripts/check_landing.py`）；本机安装副本 `.agents/skills/skill-upper` 与 `.claude/skills/skill-upper` 链接不直接改，落地时同步方式归实施阶段定。
  - 影响：「为兼容 skill-upper 保留六份 `.md`」不再成立；A2 的推荐撤回。模型改为推荐**不常驻产出六份 `.md` 视图**：唯一真相就是六个 JSON 源；需要人阅读时由脚本按需导出到临时目录（不进产出目录、不进 git 版本链）。`skill-upper` 改为读 JSON 源。

### 2026-12-30 用户拍板：源形态与视图（子问题 1 与 2、3 的视图部分定案）

- 用户原话：「按推荐定：六个 JSON 源，不常驻 .md，不需要导出。先出个原型」。
- **已定**：
  1. **源形态与份数**：六个 JSON 文件作唯一真相源，文件名沿用旧六个英文名换 `.json`：`Test Model Specification.json`、`Test Case Specification.json`、`Test Procedure Specification.json`、`Test Data Requirements.json`、`Test Environment Requirements.json`、`Decision Basis.json`。
  2. **不常驻产出 `.md` 渲染视图**，也**不做按需导出 `.md` 视图的脚本**；产出目录里没有这六份 `.md`。
  3. `skill-upper` 不作为限制（`map.md` Notes 前提 5），改读 JSON 源；仓库内检查、编号、审查包、交接同样以 JSON 源为准（具体实现路径归子问题 5）。
- **连带归后续处理**：根 `GLOSSARY.md`「测评方案」定义与 `coding-workflow` 里「六份」交接表述同步改口径（不在地图阶段改 `plugin/` 与根 `GLOSSARY.md`，交 coding-workflow 落地）。
- **本票仍待定**：子问题 4（各块 JSON 字段结构）与子问题 5（读写方与工具兼容：`check_docs.py` 读 JSON 源、发号/`names`/`reconcile` 读 JSON 的实现路径、编号前缀正则是否收敛）。
- 用户同时要求「先出个原型」：在 `prototype/` 新建基于「六个 JSON 源、无 `.md`」的原型（旧原型已删），真实跑 `check`、git 版本链审查包与 `skill-upper` 读 JSON 对账，用来辅助确认子问题 4、5。

### 2026-12-30 新原型已产出（待用户评审，资产指针）

- 位置：`.scratch/test-design-redesign/prototype/`（本次全新编写，未改 `plugin/`、未改 `skill-upper` 源仓库；票仍为 `Status: claimed`）。
  - 展示页：[prototype.html](../prototype/prototype.html)（静态页面，无操作按钮，双击即开）与 [prototype.md](../prototype/prototype.md)（同内容 Markdown 版）。
  - 脚本：`proto.py`（读 JSON 的检查、编号发号与派生、git 版本链审查包、读 JSON 的落成对账）、`build_demo.py`（搭沙盒与跑 31 个场景、40 条真实命令）、`render_steps.py`（渲染页面）。重跑：在该目录执行 `python build_demo.py && python render_steps.py`。
  - 预生成样例：`sample-output/`（基线六个 JSON 源、`packet-round1.md` 首轮全量包、`packet-round2.md` 复检增量包、`packet-full.md` 全量重审包、`rules.txt`）。
  - 真实运行：所有命令、退出码、报告、包规模均来自子进程实跑，无模拟子代理输出；判据全文用占位文本（判据措辞归票 08/09）。
- 原型里标了「原型假设」、在展示页第五节汇总为 **T1–T12 候选取舍清单**（各给选项 A/B、推荐与代价），覆盖：TM 自由本体存法（T1）、策略摘要结构（T2）、覆盖率结果是否写回 JSON（T3）、T 分组依据放覆盖项 `technique`/`variant`（T4）、引用数组与正文编号一致性 REF-BODY（T5）、不可行 `status` 三值 + `infeasible_reason`（T6）、DEC 订正是否加 `supersedes`（T7）、`ordered_tc_refs` 纯数组（T8）、发号/names 放本技能脚本不改通用 `numbering.py`（T9）、产出目录不放 `numbering.json`（T10）、`check_landing.py` 改读 JSON 不调 `reconcile`（T11）、编号前缀正则收敛一处常量（T12）。
- 原型实测发现的两条（超出纯格式假设的额外事实，已写进展示页）：
  1. 现行 `numbering.py issue` 在只有六个 JSON 的目录里实测发出 `TC-1`（退出码 0），而 JSON 里已有 `TC-1`–`TC-5`（对照场景 D2）——证明发号必须改读 JSON。
  2. 落成对账用全文正则找编号时，删掉 `TC-3` 的测试落点后仍判通过（退出码 0，场景 F2 的 `--mode grep`）——因为派生用例目录名 `tp01-03-TC-3-...` 里嵌着 `TC-3`；改成只认落点声明（`design_id` 行）则抓出漏项（退出码 1）。这条已同步给票 05 / 14 的落成对账参考（其声明位具体形态仍归票 05 定）。

### 2026-12-30 T1 讨论（用户原则纠偏 + 重新分析，未拍板）

- 用户原则（已写入 `map.md` 讨论原则）：「修改成本不要作为考虑因素。以能达到的效果为目的。」模型上一轮推荐 T1 选 A（`model_body` 字符串）时用了「维护成本、schema 工作量」作理由，已撤回该理由。
- 重新按「能达到的效果」核出的关键事实：`model_body` 含 `\n` 转义，在 `.json` 文件里是**一整行**（基线实测长 248 / 83 字符），git diff 只能整行删加——与「整个 skill 按 git 做增量（全量也用 git）」的版本链审查效果直接冲突；且模型元素内容埋在字符串里，「模型 → 覆盖项」一段没法机械对账（源码→覆盖项有范围对账、覆盖项→用例有 `N == T` 与对应表，唯独模型→覆盖项没有元素级清单与对账）。
- 模型改推新方案（暂称方案 2，替代原先 C）：模型内容直接放 `models[].elements` 数组（每项 `{id, detail}`，取消大字符串 `model_body`，不产生「正文 vs 清单」双份同步），非条目补充/外部工作产品引用放 `notes`；TCOV 加 `element_refs` 指向元素编号，`check` 做元素 id 唯一、`element_refs` 闭合、「每个模型元素已被某 TCOV 引用或有未导出理由」的机械对账（挂排除/豁免口径）。方案 1（原 A 字符串）、方案 3（按技术强类型 schema，原 B）作对照一并列出，待用户拍板。

### 2026-12-30 方案 3 讨论澄清与对照原型（prototype-t1，T1 仍未拍板）

- 用户问「方案 3 维度 5 是什么问题？遇到新测试模型时会硬塞进去？」后，模型核实 `references/技术/` 与 `文档模板.md:89` 纠正先前夸大的「十几种技术、自由发挥」说法：实际为 7 门测试技术（分类树、判定表、场景、状态转移、等价类、组合、边界值），且 `文档模板.md:89` 写明「模型的具体形态由选定的技术反推……不自由发挥」，同时允许「直接引用已有的工作产品（例如源代码）」。
- 据此方案 3 修正为：新建模型按 `model_form` 存对应技术的结构字段（状态转移 `states`+`transitions`、判定表条件桩/动作桩/`rules`、分类树嵌套 `tree` 等）；引用已有工作产品的模型走 `source_kind: "reference"` + `source_ref`（相对产出目录的文件路径）+ `elements_index[{id, label}]` 分支，不硬塞结构、不抄源码副本。覆盖项引用模型元素统一用 `trace_refs: [{tm_ref, element_ids}]`（原型替代早期口头说的 `element_refs`，能同时表达「引哪个 TM 的哪几个元素」以及分类树类别组合），不导出豁免统一用元素上的 `excluded_reason`。这套 `trace_refs`/`excluded_reason` 在方案 2、3 中相同。
- 用户要求：「给下T1 方案2、3的原型，新建原型我看下」。已在新建目录 `.scratch/test-design-redesign/prototype-t1/` 单独做出对照原型（未改动第一版 `prototype/`）：
  - 展示页：[prototype.html](../prototype-t1/prototype.html)（左右并排、静态无按钮）与 [prototype.md](../prototype-t1/prototype.md)。重跑：在该目录执行 `python build_demo.py && python render_steps.py`。
  - 脚本：`proto_t1.py`（`check --variant v2|v3 [--base]`、`rules --variant`、`packet --variant --repo --base --head`）、`build_demo.py`、`render_steps.py`；样例在 `prototype-t1/sample-output/`（`v2/`、`v3/` 各六份完整 JSON、`packet-v2.md`、`packet-v3.md`、`rules-v2.txt`、`rules-v3.txt`）。
  - 实跑结果（同一份 ATM 业务内容，方案 2 由方案 3 结构确定性转换生成以保证对等）：B 组共同能力两方案一致（基线都退 0；漏导出 `MODEL-EXPORT-GAP`、悬空元素引用 `REF-ELEMENT-DANGLING` 两边都退 1；`excluded_reason` 豁免先退 1 后过、报告完整列出豁免理由）。C 组 7 个模型内部业务错误（状态名错 `MODEL-STATE-REF`、转换三元组冲突 `MODEL-TRANS-DUP`、条件取值越域 `MODEL-COND-VAL`、规则条件组合全同 `MODEL-RULE-DUP`、普通规则动作写 `-` 的 `MODEL-ACT-VAL`、不可行规则无原因 `MODEL-INFEAS-REASON`、同分类下类别重名 `MODEL-TREE-DUP`）：**方案 2 七个全退 0 漏抓，方案 3 七个全退 1 抓出**。C8（外部源码常量值改了、JSON 索引文字没同步）两方案都退 0（诚实边界，归第 6 步依据核对语义判据）。D 组只改 T2 的 guard 时：方案 2 的 git diff 整行替换 `detail` 字符串、审查包第 3 节显示整条旧串→新串；方案 3 的 git diff 只动 `"guard"` 一行、第 3 节显示 `TM-1.transitions[id=T2].guard：卡有效 → 卡有效且未过期`；两方案第 4 节都精确定位到波及 `TCOV-2`（只列引用被改元素的覆盖项）。
  - 原型诚实标注的未覆盖项：7 门技术里代码实跑了 4 种 `model_form` 内部校验（状态转移、判定表、分类树、外部引用）；组合、等价类、边界值、场景 4 门在页面速查表给了字段与校验设计草案但**未接入 `internal_model_errors` 运行**，选方案 3 需补齐这 4 门。另提示状态转移若按 switch 路径覆盖，一条 TCOV 对应路径而非单条转换，element_ids 指向口径留给后续覆盖率/模型子问题定。
- 当前状态：T1 仍未拍板，等用户看过 `prototype-t1/` 后拍（选方案 2 还是方案 3，以及是否一并确认 `trace_refs` / `excluded_reason`）；票 02 其余子问题（T2 等字段结构余项、子问题 5 读写方兼容）待 T1 定后接着问。

### 2026-12-30 用户问「是否有两全其美的方案」→ 方案 4（两全混合）已加入 prototype-t1 实跑（未拍板）

- 模型对方案的界定：**「两全」指不同模型各走合适分支，不是「同一段自由文字既随便写、又让脚本查出文字里的内部逻辑错」**（后者在原理上不可兼得：内部机械校验与单行字段 diff 都要求属性独立成 JSON 字段；靠解析 detail 模板文字来校验既不恢复字段级 diff，又让分隔符比 JSON 更易写错）。
- 方案 4 定义（已写入 `proto_t1.py --variant v4`，`rules --variant v4` 全列）：`model_form` 取五值之一 `{状态转移, 判定表, 分类树, 外部引用, 自定义}`，每个模型只走一个分支、不在同一模型混写重复本体（无双份真相）：
  1. 前三种结构分支：跑方案 3 全部内部校验，另加 `MODEL-TECH-MATCH`（model_form 与 `strategy.techniques` 对应技术一致：状态转移→状态转移测试、判定表→判定表测试、分类树→分类树方法）。
  2. 外部引用分支：与方案 3 相同（`source_kind=reference`、`source_ref` 文件存在、`elements_index` label 非空）。
  3. `自定义` 分支：本体用 `elements[{id, detail, excluded_reason?}]`（detail 非空），要求 `source_kind=modeled`，强制 `custom_form_reason` 非空（否则 `MODEL-CUSTOM-REASON` 退 1），报告单列「自定义形态模型清单 + 理由」交第 6 步语义判据审（判据文本里对应加「理由是否成立、是否逃避结构化」一条）；照常做 id 唯一、`trace_refs` 闭合、`MODEL-EXPORT-GAP` 与 `excluded_reason` 豁免；`detail` 内部文字不解析。
  4. 模型级 `notes`（字符串，可缺省）：只放背景补充，不算模型元素、不参与导出对账、不重复本体字段事实（写作约定，机械只查字符串类型）。
- 实跑结果（三方案对照页面已重生成：[prototype.html](../prototype-t1/prototype.html) 第 0、1、9 节，[prototype.md](../prototype-t1/prototype.md)；样例新增 `sample-output/v4/`、`v4-custom/`、`packet-v4.md`、`packet-v4-mixed.md`、`rules-v4.txt`）：
  - C1–C7（TM-1～TM-4 模型内部 7 个业务错误）：方案 2 全退 0，**方案 3 与方案 4 全退 1 抓出**；B 组导出对账/引用闭合/豁免三方案一致；C8（外部源码值变了索引没改）三方案都退 0。
  - D 组（只改 T2 guard）：方案 2 diff 整行替换 detail，方案 3 与方案 4 都只动 `guard` 一行、审查包第 3 节均为 `TM-1.transitions[id=T2].guard：卡有效 → 卡有效且未过期`。
  - F 组（TM-5 跨三方异步冲正自定义片段模型，三方案读到的 TM-5 对象与关联五份 JSON 逐字节相同）：
    - F1 合规自定义模型：方案 4 退 0（附自定义模型清单与理由）；方案 2 退 0（但不管理由字段、无单列清单）；方案 3 退 1（`MODEL-FORM` 不认「自定义」，连带 TM-5 元素抽不出导致 TCOV 引用悬空）。
    - F2 清空 `custom_form_reason`：方案 4 退 1（`MODEL-CUSTOM-REASON`）；方案 2 退 0。
    - F3 自定义元素 S2 漏导出 → 报 `MODEL-EXPORT-GAP` 退 1（方案 4 与方案 2 同），补 `excluded_reason` 后方案 4 退 0。
    - F4（诚实边界）自定义 detail 文字内部自相矛盾：方案 4 与方案 2 一样退 0（交语义判据）。
  - D2（方案 4 同一提交同时改 T2 guard 与 TM-5 S2 detail）：真实 diff 里 TM-1 只动 `guard` 一行、TM-5 整条 `detail` 替换；审查包第 3 节同时给出两种粒度，第 4 节同时精确列出 `TCOV-2`（因 T2）与 `TCOV-17`（因 S2）。
- 当前状态：T1 待用户三选一（方案 2 / 方案 3 / 方案 4）；模型推荐方案 4（不看成本，只看效果：常用结构模型拿满内部校验与字段级 diff，非常规模型有带理由审查的合法出口）。若选方案 3 或 4，其余 4 门（组合、等价类、边界值、场景）结构字段与内部校验需按页面草案补齐并补测试。

### 2026-12-30 用户以票 07 职责原则审查方案 4 → 模型核查：当前方案 4 不满足，推荐收敛为方案 3 完备版（待用户拍）

- 用户提出判据：「按07票的决策，能脚本检查的一律格式化，否则用模型兜底，两者职责要划分清楚。是否方案4是满足的？」
- 票 07 `## Answer` 第 1 条原文标尺：「不依赖读懂语义、能用固定规则对同一份文档每次得出同一结论的检查都归脚本；收不进规则的（如不可行理由是否成立、预期与依据是否一致）留语义判据。**中间态不落成文档里的显式字段**，用基准比对」。
- 核查结论：**当前原型中的方案 4 不满足**，有两处越界（都有原型实跑佐证）：
  1. `model_form="自定义"` 分支 + `custom_form_reason` 让作者自选把模型写成自由 `detail` 文字：脚本只查理由字段非空（F2 清掉理由退 1、填了放行），却把「状态名在不在集合、取值越没越域、规则组合重没重复」这类纯固定规则可判的检查一并豁免给模型读文本判（F4 detail 自相矛盾，方案 4 实测退 0）。这正是票 07 否掉的「中间态落成显式字段把判定推走」。与票 07 不可行项对比：不可行项格式已结构化（status/tc_refs/对应表全由脚本机械判），只把「理由是否成立」留语义；方案 4 是用理由豁免了整个格式与结构检查。
  2. 模型级自由 `notes` 字段：写作约定「只放背景不重复事实」机械上只查字符串类型；原型 TM-1 的 notes 实例「日切对账时段 ATM 暂停对外服务」本身就是一条业务约束，B1 的 v4 仍退 0 放行——给可格式化约束留了非结构化暗渠。
- 满足票 07 的形态（模型推荐，待用户拍，称「方案 3 完备版」）：
  1. 7 门测试技术全部定结构化 schema 并全部强制（组合、等价类、边界值、场景 4 门一并定进契约与 `check_docs.py`，不以「原型只写了 3 门代码」作为契约留自由格式的理由）；`strategy.techniques` 限定在 7 门技术枚举内（机械白名单），`model_form` 与选定技术严格对应（MODEL-TECH-MATCH），引用已有工作产品走 `外部引用`（`source_ref` + `elements_index`）。
  2. **删除 `自定义` 逃生门、`custom_form_reason` 与自由 `notes`**；背景说明归入已有明确角色的字段（`strategy.note` 策略说明、`model_trace.basis` 依据说明）。脚本对未登记的 `model_form`/`techniques` 直接判不符合退 1，从机制保证「凡进六份 JSON 的模型本体都是脚本覆盖得到的格式化结构」。将来若引入 7 门之外的新技术，先扩「技术枚举 + JSON 结构 + 脚本规则」再使用，不先写自由文本交模型读。
  3. 模型兜底（第 6 步语义判据）只接收不进固定规则的语义项，与脚本职责不重叠：不可行理由是否成立与是否补记 DEC、不导出理由（`excluded_reason`）是否成立、建模是否抓准需求与风险、预期与依据是否一致、引用型 `source_ref` 源码内容与方案索引/描述是否一致（脚本负责查文件存在并把 HEAD 源码嵌进审查包，比对内容归模型）。
- 若用户拍此方向，T1 连同 `trace_refs`/`excluded_reason` 配套一起落定；原方案 4 的自定义分支思路仅作为已否决/未采纳候选留档。

### 2026-12-30 「方案 3 完备版」独立原型已产出（prototype-7tech，用户要求「给下原型看下」，T1 仍待拍）

- 位置：新建 `.scratch/test-design-redesign/prototype-7tech/`（未改动前两版 `prototype/` 与 `prototype-t1/`，票保持 `claimed`）。展示页 [prototype.html](../prototype-7tech/prototype.html)（静态、无按钮、含完整审查包折叠展示）与 [prototype.md](../prototype-7tech/prototype.md)。重跑：在该目录执行 `python build_demo.py && python render_steps.py`。
- 脚本与样例：`proto_full.py`（`check <目录> [--base REV]`、`rules`、`semantic-criteria`、`packet --repo --base --head --out`）、`build_demo.py`、`render_steps.py`；`sample-output/` 下有六份基线 JSON、`limit_rules.py`、四份审查包（`packet-round1.md`、`packet-round2.md`、`packet-full.md`、`packet-source-change.md`）、`rules.txt` 与 `semantic-criteria.md`。
- **7 门技术结构与内部机械校验全部真实写进代码并跑正反例**（不再是草案）：状态转移、判定表、分类树、等价类、组合、边界值、场景 + 外部引用共 8 种 `model_form`，另加外部引用。
- 核对原文后纠正了前两版原型的两处模型/覆盖项口径（本原型已按原文实现）：
  1. **判定表不可行规则不导出为覆盖项**：`判定表测试.md` 示例与 `覆盖率与完成准则.md:25`（「判定表那类把不可行规则排除在覆盖项之外的，清单里有几条就是几条」）规定不可行规则只标在模型里写原因（本原型用 `infeasible: true` + `infeasible_reason` 非空，对应取值栏 `*`），可行规则一对一导出覆盖项。前两版把不可行规则 R4 建成 `status=infeasible` 的 TCOV 属于放错层，本原型改为机械规则 `MODEL-INFEAS-EXPORTED`（把不可行规则导出为 TCOV 直接退 1，见 D7）。
  2. **判定表合并列与不可行说明写成机械字段非空**：按 `判定表测试.md:19–21`（合并列取值栏 `—`、不可行 `*` 都要写明），原型规定条件取值含合并符 `-` 时 `merged_note` 必填（`MODEL-MERGED-NOTE`，D6），`infeasible=true` 时 `infeasible_reason` 必填（`MODEL-INFEAS-REASON`，D5）；可行规则动作只能 `Y/N`（`MODEL-ACT-VAL`，D4）。
  3. 不可行覆盖项 `status: infeasible` 留清单扣 T 的机制放在**边界值**上演示（`覆盖率与完成准则.md:25` 明确边界值这类把不可行覆盖项留在清单里；基线 TM-6 含 1 条 infeasible 边界覆盖项，T=3/N=3）。
- 其它新增并实跑的技术级机械规则（均可从上述技术文件找到出处）：等价类 `kind`（有效/无效）与 `stage`（输入/内部/输出处理）枚举、等价类与覆盖项一对一（`MODEL-COV-CARDINALITY`）；组合 `strength` 四档、参数表 values 非空唯一、基本选择档位 `base_values` 必填合法、约束 `forbid` 字典合法性，以及覆盖项级「同一参数不取两个值」（`MODEL-COMB-DUP-PARAM`）与「命中 forbid 禁止组合必须标不可行+原因，否则退 1」（`MODEL-COMB-CONSTRAINT`）；边界值 `boundary_method` 二/三值、区间 `min<=max, step>0`、边界 `value` 等于所属区间 min/max（`MODEL-BV-VALUE`）；场景 `actors/steps/scenarios` 引用闭合、至少一个主场景（`MODEL-SC-MAIN`）；覆盖项 `technique` 须与所引 modeled 模型的技术一致（`MODEL-COV-TECH`）。
- 职责边界实跑（34 个 check 场景全部符合预期）：
  - B 组（3 项）：合规基线退 0（8 模型、27 TCOV、26 TC、N==T 全达标）；漏导出 `MODEL-EXPORT-GAP` 退 1 → 补 `excluded_reason` 退 0 并列豁免清单。
  - C 组（6 项防旁路）：`model_form="自定义"`、模型带 `notes`（用的正是上轮 TM-1 那句业务约束原文）、用 `elements/detail` 替代结构、技术名写 7 门外「自研经验法」、`model_form` 与 `strategy.techniques` 错配、塞 `detail`+`custom_form_reason`——**全部退 1 拒收**。
  - D 组（17 项含 D12b 二次运行）：覆盖全部 7 门与外部引用的模型内部错误，每个精准报出对应机械错误码；D12b 展示「命中约束的组合补标 infeasible 后脚本放行且 T 扣除」。
  - E 组（语义兜底，脚本不乱判）：E1 不可行理由内容敷衍但非空 → 脚本退 0（交 S1）；E2 豁免理由敷衍但非空 → 脚本退 0 并列清单（交 S2）；E3 只改 `src/limit_rules.py`（`SINGLE_LIMIT` 50000→80000）不改 JSON → `check` 退 0（交 S5），同时实测了审查包新规则：**`source_ref` 在 `BASE..HEAD` 区间内有 diff 时，脚本自动把对应引用模型 TM 拉进送审范围（第 2 节单列）并在第 5 节给出它的索引、第 5b 节嵌入 `git show HEAD` 的新源码**，解决「只改源码不改 JSON 时审查包不带索引文字、子代理没材料比对」的问题。
  - 语义判据 S1–S6（不可行理由、豁免理由、建模语义充分性、预期与依据一致、源码与索引一致、trace_refs 业务对应与 merged_note 准确）写成全文内嵌审查包第 7 节，脚本 `check` 完全不查这六项，与机械规则零重叠（页面第 0 节有左右职责对照表）。
  - F 组 git 版本链：沙盒提交 `START`（无 JSON）→ `BASE`（初稿）→ `REV-1`（改 T2 guard + 新增规则 R5 及配套）→ `REV-2a`（只加 DEC-5）→ `REV-2b`（篡改 DEC-2/3 文字、编号仍连号）→ `REV-2c`（再删 DEC-4）。实测：BASE 无 DEC 时 `--base START` 打印跳过说明退 0；复检 `REV-2a --base REV-1` 退 0；`REV-2b --base REV-1` 退 1 报两条 `DEC-MOD`，而同目录**不带 `--base` 退 0**（证明旧条只增不改靠 git 基准实现）；`REV-2c --base REV-1` 报 `DEC-DEL`（并因中间断号同时触发 `DEC-GAP`）退 1。三个审查包 `BASE..REV-1`（首轮增量）、`REV-1..REV-2a`（复检增量）、`START..REV-2a`（全量走 git 区间）均真实生成并内嵌源码与 S1–S6 判据全文。
- 页面诚实标注未做项与观察：
  - 未写进本轮代码的规则（留后续子问题定口径，定进契约后也归脚本机械判而非模型数）：组合测试成对/单一选择档的「全空间合法 P-V 组合是否都选作覆盖项」全枚举；状态转移「全状态/全转移/N-switch 路径」档位下 TCOV 引用状态还是路径序列、无效转移列举（归 T4 覆盖档位与 T 口径）。状态转移与组合的各结构字段本身已全部实现。
  - 实测发现下游口径问题（归审查范围票 03/05 参考，不在 T1 自定）：首轮包 `ref_old`（25 个直接引用旧条目）里大部分是 `TP-1` 因新增一条 TC 进入改动后，其 `ordered_tc_refs` 列表里的其它旧 TC 被全部算作「直接引用旧条目」——执行顺序列表引用是否算送审依赖需另定。
- 当前状态：T1 待用户审阅 `prototype-7tech/prototype.html` 后拍板（模型推荐按此「方案 3 完备版」定，连同 `trace_refs`/`excluded_reason`；S1–S6 具体判据编号与措辞交票 08/09 校订）。

### 2026-12-30 按用户要求补「JSON 字段含义」到原型（prototype-7tech 第 2 节）

- 用户反馈：「需要增加json字段的含义」。已在 `prototype-7tech/` 新增 `field_dict.py` 并更新 `render_steps.py`，重生成 `prototype.html`（现第 2 节，页面打开后往下第二节即是）与 `prototype.md`。
- 零遗漏保障（真实代码断言）：脚本递归扫描基线六份 JSON，并额外合并扫描 B2b（含 `excluded_reason`）、D12a（含非空 `constraints`）、D18b（含 `base_values`）三个真实场景的模型 JSON，动态键归一后共 **153 条字段路径**（model 82、case 28、proc 19、data 5、env 5、dec 14）；`field_dict.verify()` 断言「各表登记的字段路径并集 == 扫描集合、无重复、无虚构」，不满足直接报错退出（写表过程中它确实抓出了空数组 `constraints`、动态参数名键等遗漏并逐一修正）。全部字段来自真实文档，无手工白名单豁免。
- 每条字段给 5 列：**字段路径、类型、中文含义、取值与必填规则（枚举/正则/条件必填）、谁用怎么用（脚本查哪个错误码 / 子代理看哪条语义判据）**；按六份文件分块，模型文件细分为公共字段、`classes` 同名键说明、7 门各 model_form 专属字段、外部引用与豁免/条件字段小表。
- 新增「易混字段对照表（6 组）」：`model_trace` vs `trace_refs`；`model_form` vs `strategy.techniques` vs TCOV `technique`；四种「不测/不导出」区分（模型 `infeasible` / 覆盖项 `status: infeasible`+`infeasible_reason` / 元素 `excluded_reason` / `uncovered`）；同名不同义 `kind` 与 `classes`；TCOV `variant` vs 组合 `strength`；`strategy.note` vs 已禁的自由 `notes`。
- 顺带新增 D18a/D18b 场景实跑了此前已写代码未跑场景的 `MODEL-CT-BASE`（组合「基本选择」档位 `base_values` 必填与合法性），现原型共 **36 个 check 场景全部符合预期**。
- 写字段含义时对照出的字段级小待定（**归入票 02 后续字段子问题逐个问，不在 T1 里夹带私定**，页面字典里已如实标注）：
  1. `kind`（等价类「有效/无效」 vs 场景「主场景/备选」）与 `classes`（等价类数组 vs 边界值区间数组）同名复用——脚本按 model_form 分派不会判错，但若要求字段名本身区分（如 `scenario_kind` / `intervals`）属纯命名选择，拍 T1 或字段题时可指定。
  2. 覆盖档位写哪一处：TCOV `variant`（样本全填空串）与模型 `strength`/`strategy` 存在重复或空挂，归 T4 定一处为准。
  3. 字典中如实标注了本原型暂未强制的字段约束（后续字段题定）：`risk_level` 是否有固定枚举白名单、`coverage_items[].english_name` 是否与其它条目一样强制 `^[a-z][a-z0-9_]*$`、`common_preconditions`/`strategy.note`/`batches` 各字段是否必填非空与批次-规程一致性是否归机械检查。

### 2026-12-30 用户问「导出豁免，脚本检查过后，模型是否需要再把下关」→ 模型回答需要并已补原型实跑（待用户确认）

- 模型结论：**需要模型（第 6 步复查子代理按 S2 语义判据）再把关**。脚本只查「手续齐不齐」（非空、字段联动、报告列清单、一对一技术禁豁免），查不了「理由真不真」；若模型不把这道关，`excluded_reason` 会成为合法删测试的后门。这符合票 07 分界线（理由是否成立收不进固定规则）。
- 原型现成的假豁免活例（B2b）：T3（`event=超时`）不被引用，脚本对非空 `excluded_reason` 放行退 0；但 B2b 写的豁免理由「超时退卡已由场景模型 SC-2 备选流程覆盖」是假的——TM-7 的 SC-2 标题为「密码错误退卡」、动作序列为插卡→提示输密→输密码→密码错误退卡（`U1,S1,U2,S3`），根本没有超时事件。已在 B2b 的 note 中如实点破（本意测非空豁免机制，这句样本理由恰好证明非空≠理由成立）。
- 模型把关三问（已更新 `proto_full.py` 的 `semantic_criteria_text()` 中 S2 全文，内嵌审查包第 7 节；具体判据编号与措辞仍由票 08/09 校订）：
  1. 理由类型正不正当：正当豁免是「该测试点已被另一覆盖项/场景真实覆盖、不重复导出」或「不在本期范围内且有明确依据」；「不重要/不好构造/懒得写」不算正当理由。
  2. 交叉核对「别处已覆盖」是否属实：去读所指覆盖项/场景的描述与引用，核对它真包含被豁免元素的行为与预期，不能只看字面像不像。
  3. 豁免后风险有没有漏测：确认被豁免元素对应的业务风险仍被剩余覆盖项与用例覆盖，没借豁免漏掉整块需求。
- 审查范围（用 git 基准比对机械限定，防增量漏审也防重复审）：`packet` 新增 **第 4b 节「导出豁免专项核对清单」**，脚本按 `BASE..HEAD` 用 `git show` 比对新旧 `excluded_reason` 字段算出：本次区间新增豁免（必审）、本次豁免理由被修改（旧理由不默认继承、必重审；修改允许但要重审，不要求像 DEC 只增不改）、取消豁免（供知会），以及当前仍生效豁免总数，并附**全量覆盖项追溯索引**（每条 TCOV 的 technique、status、description、trace_refs）供交叉核对「别处」。
- 实跑验证（已进 `prototype.html` 与 `.md` 的 E 组「豁免把关实操演示」小节，包文件 `sample-output/packet-exemption.md`）：在 REV-2a 之上提交 REV-3（把 TCOV-3 的 `element_ids` 改成 `["T1"]`、给 T3 加那句假豁免理由）→ `check --base REV-2a` 退 0；生成的区间包第 4b 节自动列出 1 项新增豁免（T3 原文理由 + 元素定义全文）与全量 TCOV 索引。模型对照第 4b 节一屏可抓出三处脚本抓不到的问题：① SC-2 是密码错误退卡（TCOV-25），豁免理由是假归属；② 已无任何覆盖项引用 `TM-1:T3`，超时退卡彻底漏测；③ TCOV-3 描述还写「转换 T3」而 `trace_refs` 已指 `TM-1:T1`（文不对题，属 S6 追溯一致性）。修代码时顺带发现并修复了 START 无模型文件时 `collect_ex` 读 `None.get` 的边界报错，36 个 check 场景仍全部符合预期。

### 2026-12-30 用户拍板：去掉「外部引用」模型形态；`basis_files` 提议待确认

- 用户质疑「外部引用也作为独立的测试模型吗？源码、skill 等不都是测试对象吗？什么情况下会作为测试模型？」。模型核查原文后确认用户理解正确：
  - `文档模板.md:89`「也可直接引用已有的工作产品（例如源代码）」与 `流程.md:47、51`（TD1 表示法举例含源代码、注 2 开发输出如设计规格或源代码可作模型）只在两类场景成立：① 白盒结构测试（语句测试、分支测试等，模型是语句清单/控制流，覆盖项是语句/分支）——不在本技能详写的 7 门内（`技术选型与组合.md:183、195`）；② 引用一份本身就是模型的现成产物（如开发已写好的状态转换表/判定表），被引用物本身是模型而非被测源码。
  - 原型 TM-8 选 `边界值分析` 却只存 `elements_index` 两个参数名、不存上下限就导出「参数边界」覆盖项，把「测试依据出处」错当成了「测试模型本体」。
- **用户拍板（用户回「OK」）**：删掉 `model_form="外部引用"` 和 `source_kind`，`model_form` 只保留 7 门（状态转移、判定表、分类树、等价类、组合、边界值、场景），所有模型一律按对应技术结构字段存全（原 TM-8 改为 `model_form="边界值"` 并在 `boundaries` 写全上下限）。`source_ref` 作为模型上来源路径字段不再存在。（原型代码与页面已在下一段确认 `basis_files` 后一并改完重跑。）
- **`basis_files` 说明与模型推荐（待用户确认）**：模型上轮顺带提议给每个 TM 加可选 `basis_files`（填来源文件路径），唯一用途是「源码在 BASE..HEAD 内改动时脚本自动把引用模型拉进审查包并嵌源码」。经对照现行流程，模型**撤回该字段提议、推荐不加**：① 核对模型数值与源码是否一致，现行第 6 步派单第 4 项「测试依据文档清单」和第 5 项「测试项源码路径」已把路径交给子代理，无需每个模型再写一遍；② 「只改源码未改 JSON 时连带审哪些模型」属增量审查范围规则，归票 03/04 定，不该压进模型 JSON；③ 被测源码/技能文件常在测评方案产出目录之外，模型内相对路径基准不适用。来源说明写已有的 `model_trace`（依据 → 模型追溯表）文本栏即可。

### 2026-12-30 用户确认不加 basis_files，「7 门全结构化、无外部引用」已落进原型重跑

- 用户问清「`model_trace` 是什么」后回「OK」确认：**模型里不加 `basis_files`**；`model_trace` 作为现行 `文档模板.md:208–215`「依据 → 模型」表继续保留（原型 `basis`/`tm_refs`/`note` 对应原表「依据的出处」/「模型编号」/「说明」三列，仅作追溯记录，脚本不按它自动拉模型进审查范围）；**源码内容核对用派单已有的测试项源码路径**（现行 `SKILL.md:165` 第 5 输入项「核对资料目录」）；**「只改源码/依据未改 JSON 时连带审哪些模型」归票 03/04 定审查范围规则**。票仍 `Status: claimed`（T1 主体与其余字段子问题未定完，不写 `## Answer`）。
- 原型 `prototype-7tech/` 已按以上两条改代码、改样本并重跑通过（在目录下执行 `python build_demo.py && python render_steps.py` 均可复现）：
  - **白名单与禁字段**：`MODEL_FORMS` 收窄为 7 门（状态转移、判定表、分类树、等价类、组合、边界值、场景）；删掉 `source_kind`/`source_ref`/`elements_index` 及 `MODEL-KIND`、`MODEL-REF-MISSING`、`MODEL-IDX-*` 分支；`BANNED_MODEL_KEYS` 在原 `elements/detail/notes/custom_form_reason` 外**新增 `source_kind/source_ref/elements_index`**，出现即报 `MODEL-EXTRA-FIELD` 退 1（防止只删白名单导致旧格式模型的来源字段被静默忽略）。
  - **基线样本**：TM-8 改为普通 `model_form="边界值"` 模型（日累计金额区间 `min=100, max=200000, step=100`，边界值 `B-DAY-MIN=100`、`B-DAY-MAX=200000`），导出 2 条 `technique="边界值分析"` 的 TCOV 并引用这两个边界 id；全基线仍为 8 个 TM、27 条 TCOV、26 条 TC，边界值组由 TM-6（4 条含 1 条 infeasible）与 TM-8（2 条）组成，清单 6 条扣 1 不可行后 T=5、N=5。DEC-4 改为「限额上下限写进边界值模型字段，源码出处记入 model_trace」（旧「直接引用源码不抄副本」决策已废），`model_trace` 第 2 行 `note` 填了给人读的源码出处说明示例。
  - **实跑结果（全部符合预期）**：目录级 `check` 场景 **32 个全部 ok=True**（B 组 3、C 组 7、D 组 20、E1/E2 共 2）；新增 C7「给合法 TM-8 塞回 source_kind/source_ref/elements_index → 退 1，三条各报 MODEL-EXTRA-FIELD」；D17 改为测 TM-8 区间 `min>max` → 退 1 报 `MODEL-BV-RANGE`（并连带 `MODEL-BV-VALUE`）；E 组仍 E1/E2 退 0 交模型。E3 改为「只改被测源码 `src/limit_rules.py`（SINGLE_LIMIT 50000→80000）不改六份 JSON」：直接 `check` 退 0（脚本不读源码判数值）；`packet` 加 `--src-dir src/limit_rules.py` 生成 `sample-output/packet-source-change.md`（91 行）：第 2 节新增 0/改动 0/自动拉入未改模型为无，第 5 节确实未含 TM-6，第 5b 节列出源码路径供 S5 按路径自行 Read/Grep 核对（不再内嵌源码全文），页面如实展示「TM-6 未进范围」这一边界并标明连带规则归票 03/04。F 组 5 次 `check --base` 结果与预期一致；主包 round1（492 行）、round2（121 行）、full（3687 行）、豁免专项包 `packet-exemption.md`（206 行）均重生成。
  - **字段字典与页面**：`field_dict.py` 删掉外部引用 5 条字段路径，`model_trace` 四行写明对应现行「依据 → 模型」表三列；零遗漏断言 `field_dict.verify` 通过，字段总数由 153 变为 **148**（model 77、case 28、proc 19、data 5、env 5、dec 14）。`prototype.html` / `.md` 重生成：标题自动编号 1–12 连续，无按钮/input，标签闭合检查无未闭合/错配，相关文件无违规非 BMP/U+FE0F 字符；页面末尾改为「拍板进度与待拍项」，把已拍两条与仍待拍两项分列。
- 当前仍待用户拍的两项：① T1 模型本体主体（7 门 schema 与内部机械校验全归脚本、禁 `elements/detail/notes/custom_form_reason`、模型↔覆盖项对账沿用 `trace_refs`/`excluded_reason`）；② 导出豁免把关约定（脚本查手续 + 审查包第 4b 节按 git 区间列新增/改理由豁免与全量覆盖项索引 + 模型按 S2 三问把关）。

### 2026-12-30 用户指出「否决方案的字段不该拿去校验正式产出」→ 废黑名单，改按 model_form 字段白名单（本条取代上两段的黑名单做法）

- **用户批评（原文）**：「`.scratch\test-design-redesign\prototype-7tech\prototype.html` 中为什么出现 notes 这些？这些只是决策过程中的否决，为什么拿着这个去校验后面的实际产出？」模型确认批评成立：上一版把讨论中被否决方案的字段名写进检查器的禁用黑名单（`BANNED_MODEL_KEYS`）与页面规则、反例标题里，属于拿决策过程的历史废案去校验后面的正式产出；不仅污染契约可读性，黑名单还只能拦住碰巧列了名字的字段，换个名字就能绕过。
- **更正后的正式契约口径（后续实施以此段为准，上两段中关于 `BANNED_MODEL_KEYS`、`MODEL-EXTRA-FIELD`、把外部引用字段列入黑名单与 C7 场景的描述一律作废）**：
  - **只正向声明白名单，不设历史字段黑名单**：`model_form` 限 7 值；每种 `model_form` 在模型顶层允许出现的字段 = 公共 6 键（`id`、`english_name`、`goal`、`risk_level`、`strategy`、`model_form`）+ 该形态声明的结构字段（组合形态另含条件可选 `base_values`），代码常量 `ALLOWED_MODEL_KEYS` 给出完整映射。
  - **统一报未声明字段 `MODEL-UNKNOWN-FIELD`**：模型顶层出现任何不在 `ALLOWED_MODEL_KEYS[model_form]` 里的键，报 `- [MODEL-UNKNOWN-FIELD] <TM>（model_form=…）含契约未声明字段「<键名>」；该形态允许的顶层字段为：<白名单>`，退出码 1。任何未登记字段名（不论叫什么）都被拦下，报错文案不列举任何已否决方案的字段名。
- **原型同步清理（已重跑验证）**：
  - C 组改为 6 个纯正向契约反例：C1 `model_form` 填未登记值「流程图」（`MODEL-FORM`）；C2 加未声明备注键 `remark`（仅报 1 条 `MODEL-UNKNOWN-FIELD`）；C3 删组合必需键 `constraints`（仅报 1 条 `MODEL-FIELD-MISSING`）；C4 `strategy.techniques` 含 7 门外名（`MODEL-TECH-WL`）；C5 `model_form` 与技术不一致（`MODEL-TECH-MATCH`）；C6 状态转移模型混入判定表的 `rules` 字段（仅报 1 条 `MODEL-UNKNOWN-FIELD`，证明白名单按形态分别收口而非全局并集）。原塞 `notes`/`detail`/`custom_form_reason`/`source_kind` 等反例与「方案 2/4/逃生门/旁路/外部引用」文案全部删除。
  - `rules_text()`、审查包文案、`field_dict.py`（含删掉易混表「strategy.note vs 已删除的自由 notes」一组、剩 5 组、`model_form` 与 `models` 行改写白名单正向说明）、`render_steps.py`（页面标题、顶部说明、职责表、C 组、末节拍板进度）全部只写契约自身的正向规则。
  - **机器核验结果**：`python build_demo.py && python render_steps.py` 重跑，目录级 `check` 场景 **31 个全部 ok=True**（B3+C6+D20+E1/E2），F 组 5 次 git 基准 check 符合预期，`field_dict.verify` 仍 **148 条**零遗漏断言通过（`remark` 等仅存在于反例沙盒，不进基线字段集）；脚本逐词统计 `prototype.html` 与 `prototype.md`：`notes`、`custom_form_reason`、`elements_index`、`source_kind`、`source_ref`、`basis_files`、`MODEL-EXTRA-FIELD`、独立词 `elements`、`方案 4`、`方案 2`、`旁路`、`外部引用` **出现次数全部为 0**。HTML 标题 1–12 连续、无按钮/input、标签闭合无错配，所有改动 `.py` 与页面无违规非 BMP/U+FE0F 字符。`map.md` 资产说明已同步为白名单口径。
- 说明：`strategy.note`（单数，模型策略说明栏）与元素上的 `excluded_reason` 是当前契约自身的字段，前者保留，后者连同豁免把关留待下一题单独拍板；模型不存来源路径字段、`model_trace` 保留现行表、源码核对用派单测试项源码路径这几条已拍口径不变（仅表述改为正向契约语言）。

### 2026-12-30 用户问审查包生成方、额外内容、防模型重跑与格式清单 → 审查包 v2 专题原型实跑（未拍板）

- 用户原话：「是否给模型的审查包，也是完全脚本提供的？不需要额外的内容吗？是否不包含脚本已经检查过的所有内容（防止模型又跑一次），是否有个格式清单，出个原型看一下 / 一个问题一个问题的回答」。
- 新建独立专题原型（不改 T1 页面与 `proto_full.py`）：`prototype-7tech/packet_proto.py`（生成器 `packet2` 命令与格式清单 `SECTION_SPECS`）、`build_packet_demo.py`（6 个真实 git/子进程场景实跑与页面渲染）、`packet-format.html` 与 `packet-format.md`；样例包落盘在 `prototype-7tech/sample-output/v2-packet-*.md` 与同名 `.prompt.txt`。
- 原型采用的推荐口径（全部实跑验证，尚待用户逐题拍板）：
  1. **全脚本产出**：`packet2` 同时生成审查包文件与 `.prompt.txt` 派单文本；prompt 无任何尖括号占位符、不含 `.json` 字样（断言通过），主流程读取后直接传给子代理即可，不拼写材料文字。
  2. **外部只传参数**：`--repo`、`--base`、`--head`（必填）与 `--basis`（测试依据文件路径，可多次，对应现行第 4 输入项）、`--src-dir`（测试项源码路径，可选可多次，对应现行第 5 输入项）、`--out`。口头测试依据按现行 `SKILL.md:174` 先落 `.txt` 再给路径。不需要人工写「范围说明」（脚本按 BASE 中是否有方案条目自动判首轮全量/区间增量），不需要外部 `diff.txt`/`prefilter.txt`/`rules.txt`/六份 JSON 路径/`git log`。
  3. **脚本内置机械门禁 + 包内零机械任务防重跑**：`packet2` 先检查工作区六份 JSON 与 `--head` 一致（不一致退 2），再跑 `proto_full.check_docs(root, base)`（含字段白名单、引用闭合、覆盖率 N==T、DEC 旧条只增不改）；门禁不过则删除目标处可能残留的旧包与旧 prompt、退出码 1、机械报错只打印给主流程不生成包。过门禁后包内只放 7 节：①任务/区间/路径/门禁声明；②变更与送审清单（含模型元素改动连带 TCOV 并入送审、字段级旧→新简表，无 `git log`、无原始大段 diff，且包内 `.json` 字样 0 次）；③建模语义材料（送审 TM 本体 + 对应 `model_trace` 行 + 该模型全部导出覆盖项与覆盖情况简表）；④覆盖项证据卡（脚本预连接 `trace_refs` 模型元素原文 + 覆盖它的 TC 输入/预期原文，或不可行理由原文）；⑤按引用精确带出的 DATA/ENV + 送审 TP 顺序展开 + 本次新增/改动 DEC 全文；⑥导出豁免核对清单（含覆盖情况与 TC 编号的全量索引，服务 S2）；⑦纯语义判据（S1–S6 加夹具/指代语义补充）与返回格式（只回 4 行问题块或「判据核对通过」，**不回传覆盖率结果段、不重算覆盖率**）。派单 prompt 明文禁止模型读取六份源文件、运行 git、查机械项。
  4. **格式清单代码自检**：包固定 7 节标题与 `SECTION_SPECS` 一一对应，生成时断言实际 `##` 标题序列等于清单序列，不等直接报错退出。
- 实跑数字（全部来自真实退出码与落盘文件断言，6 场景全过）：P1 增量包 `BASE..REV-1` 372 行/12181 字符（送审 6 项，连带纳入未改 TCOV-2，第 4 节证据卡含 TCOV-2/TCOV-28 等）；P2 全量包 `START..REV-2a` 1153 行/31941 字符（自动判首轮全量）；P3 复检包 `REV-1..REV-2a` 114 行/5848 字符（只审 DEC-5，第 3、4 节明确无模型/无覆盖项改动）；P4 豁免包 `REV-2a..REV-3` 198 行/8154 字符（第 6 节列出新增豁免 1 项 T3 假理由与全量覆盖项覆盖情况索引）；P5 人为提交含未声明字段 `remark` 的坏提交 → `packet2` 退 1，预先放在目标路径的旧包与旧 prompt 残留均被清除、不再生成，机械报错只输出给主流程；P6 工作区有未提交改动 → 退 2 拒发并提示先提交。修代码过程中发现并修复了 `git diff --name-only` 带空格文件名被普通 `.split()` 拆碎的问题（改为 `-z` NUL 分隔）。
- 页面检查结果：`packet-format.html` 标题 1–6 连续、无按钮/input、标签闭合无错配；html/md/py 均无违规非 BMP/U+FE0F 字符。
- 如实标明的下游联动（交对应票处理，不在本原型私自定）：① 取消模型重算覆盖率与结果段后，现行 `review-criteria.md` 第 7 条与 `SKILL.md:224–248` 的结果段解析/补派/写表逻辑需同步调整；覆盖率结果是否由脚本写回 JSON 字段供人阅读归票 02 后续字段子问题。② 若继续用 `shared-skills:criteria-checker` 子代理需改其 4 输入项契约；若改用通用子代理读本包第 7 节判据则无需改 agent 提示词（归票 03/09）。③ 现行语义判据 1–6 与 S1–S6 的编号合并与措辞校订归票 08/09；审查包格式与范围裁剪细则的流程归属归票 03。

### 2026-12-30 用户立「效果 > 模型审核效率、不对模型做过多限制」原则 → 审查包 v2 能否达成复查目的的核查（原则已记，修正方向未拍板）

- 用户原话：「那么给 模型的审查包内容，是否可以起到让模型达成这个目的的作用？达到效果 > 模型审核效率。不能为了效率影响效果，包括对模型做过多限制。这个原则也记录下来，然后分析下。」
- **已记录原则**：已写入 `../map.md` `## Notes`「用户已定的前提」第 6 条（各票共同边界），并在 `map.md` `Not yet specified` 效果验收指标条目注明只作观察参考；同时在当前 session 的助手答复中给出完整分析。
- **对审查包 v2（`prototype-7tech/packet_proto.py` 实跑文本，非凭想象）核查总结论**：审查包这种形式能支撑子代理达成目的（把跨表关联证据预连接成卷宗，省掉子代理自己拼表），但**当前 v2 原型的内容与限制做不到**；若主流程派的是 `shared-skills:criteria-checker`，按 `plugin/agents/criteria-checker.md` 现行硬规则还会直接拒核或停核。
  - A 组：与 `criteria-checker.md` 硬契约冲突（使用 `criteria-checker` 时必现）：
    1. 判据文件是第 2 必需输入项（`criteria-checker.md:16,20`），缺路径回 `缺路径`；v2 prompt（`packet_proto.py:124–152`）只给审查包路径，没把判据文件作为第 2 输入项给出。
    2. 依据文档清单是第 3 必需输入项（`criteria-checker.md:17,20`）；v2 在 `--basis` 为空时写「（未提供额外测试依据文件）」（`:136`），有触发 `缺路径` 风险。
    3. `criteria-checker.md` 分支 B（`:47`）要求判据为「总则 + 编号条目，每条有『要回答』与『合格』」，否则按 `:51` 回「判据文件格式不支持核对」整体停下；v2 的 `task_criteria_v2()`（`:82–96`）写成 `- S1（…）：看…` 描述句，无「要回答/合格」栏，并含一个无编号的「补充」条，与返回格式 `判据：<编号与条目名>`（`criteria-checker.md:57`）对不上。
    4. 源码未按第 4 输入项「核对资料目录」（`criteria-checker.md:18`：代码、skill 等，给了才查）传入，而是自造「测试项源码路径」列表，丢掉了 `:25`「依据文档只以传入清单为准」与第 4 项核对资料的原生区分。
  - B 组：即使改用通用子代理（不受 `criteria-checker.md` 形制约束）能开审，包内容与限制仍支撑不起目的（判据要求的信息包里没给或被禁令挡住）：
    1. S3 要求判「与测试策略和风险相符」（`:92`），但 7 节里**没有放测试策略摘要（strategy_summary）**；且第 3 节只在 TM 本体改了才给模型材料（`:313`），源码/依据变了而 TM 未改时第 3 节为空；该模型 TCOV 简表（`:336`）未列各 TCOV 引用的模型元素 id，难以判「哪个元素漏导 TCOV」。
    2. 「彼此不冲突（口径一致）」缺材料也缺授权：判据与 prompt 仍写「旧条目只在直接矛盾时顺带指出」（`:87,147`），且只把 `ref_old`（直接引用）纳入，**同 TCOV/TM 下未改兄弟 TC 不在包里**——与已选 A 方向（带关联纳入，票 03 `:59,68`）未对齐。
    3. 改动信息被静默截断：字段变化只列 `ds[:12]`（`:302`，每条最多 12 条且不提示省略），已删条目只给编号写「不审已删除内容」（`:291`），审 DEC 与改法自洽、审删条目是否掩盖缺口缺材料。
    4. S2 豁免「别处已覆盖」核对被自己的禁令卡死：第 6 节全量索引只有 TCOV 摘要与「由 TC-x 覆盖」，未给该 TC 预期；S2 要求核「真的包含行为与预期」，prompt 边界 1 又禁读六份 JSON（`:145`）。
    5. 判据覆盖不全：只查「不抠措辞」，未明确查「预期模糊到得不出过/没过」（归票 15 空档）；覆盖项卡未列 TC 侧完整覆盖声明（如 `tcov_refs` 等全部关联字段，`:376–380`）；S1 不可行理由未明确要求对照源码/依据核实；排除清单 `scope_exclusions` 未进包。
    6. 源码核对窄化为数值核对：S5 只写数值/限额/上下限（`:94`），prompt 写「核对数值与代码逻辑时定点 Read/Grep，不整目录通读」（`:137`），而现行判据 5（`review-criteria.md:29`）要核「与源码在该分支的实际逻辑或返回值相反」。
    7. 额外说明：v2 的 S3「建模语义审查」（模型建得对不对、导得全不全）本身是**现行判据 1–6 里没有的新立语义判据提案**——现行 `review-criteria.md` 判据 1–6 均围绕 TC/TCOV/DEC，没有把 TM 建模质量派给子代理（`SKILL.md:288` 只说了脚本管不了）。S3 要不要立为正式判据、判到哪一层，需与票 03/08 一并拍。
- **按新原则提出的修正方向（未拍板，待用户确认；确认后撤回上一段 v2 记录中相应限制）**：
  1. **限制加在「判什么、报什么」（判据职责），不加在「能看什么证据」（信息封锁）**：机械项不重算、机械问题不报，靠判据不写机械项与总则边界声明约束（`criteria-checker` 的 `:24`、`:26` 天然执行边界）；撤回「禁读六份 JSON 源文件」，包内给足预连接证据的同时，列出六份方案 JSON 路径允许为语义查证按需 Read/Grep（只读）。只读、不改文件、不执行被测程序继续保留（独立性保障，非效率限制）。
  2. **判据覆盖审核目的、形制合规**：正式判据归口票 08/09/15 与票 03（可判判据全覆盖、同组口径一致、取舍理由、建模质量 S3 是否立条），写清每条「要回答 / 合格」与作用对象；若用 `criteria-checker`，判据作为第 2 输入项给可读判据文件路径（优先用技能内正式判据文件，避免内嵌副本争议），第 3 输入项保证非空可读的测试依据清单（口头依据落 `.txt`），第 4 输入项按「核对资料目录」给源码路径，`criteria-checker.md` 若需改动只做通用泛化（不耦合测评技能）。
  3. **证据完整给、不静默截断**：去掉 `ds[:12]`；送审材料带上测试策略摘要、TC 完整覆盖关联字段与同组核查所需未改 TC 口径；S2 判「别处已覆盖」时由脚本把被指覆盖项的证据卡（含 TC 预期）一并预取进包或允许查源文件；已删条目给已删正文或关键差异（具体范围归票 10 子问题 4）；源码核对按「分支逻辑与返回值」表述放开 Grep/Read（源码路径只作核对资料，设计过程稿不作测试依据，靠依据清单约束）。
  4. **归口分发（本票不代定）**：审查包节结构与 `criteria-checker` 输入契约归**票 11**（Blocked by 02, 03, 10）与**票 03**（流程骨架、判据总则与返回契约、复检收尾）；语义判据立废与合并归**票 08/09/15**；同组/反向波及与删除条目材料归**票 10** 与票 03 子问题 1；源码/依据变化触发归票 08/10；排除清单进包与理由判据归票 04/09。

### 2026-12-30 用户问「如何将 git diff 信息给到子代理」→ diff 交付形态分析与 v2 截断问题核查（未拍板）

- **核查 v2 现状发现的 diff 信息失真点（代码实证）**：
  1. 双重截断：`packet_proto.py:302` 对每条改动只取 `ds[:12]`（最多 12 条字段差异，超出静默丢弃且不提示）；`proto_full.py:929–931` 的 `_short(v, limit=120)` 把每个字段值截到 120 字加「…（截断）」（`expected` 等长文本字段新旧值都看不全）。
  2. 被删子元素丢失内容：`proto_full.py:951,953` 对带 `id` 数组里被删的元素只输出「元素被删（原 id = xxx）」，并写提示去看改后本体全文——但改后 HEAD 本体里该元素已不存在，子代理在包里找不到被删内容。
  3. 被删顶层条目只给编号：`packet_proto.py:291` 写「删除条目…仅供知会，不审已删除内容」，无法审「删除是否掩盖覆盖缺口、删除理由是否成立」。
  4. 依据/源码变更只列文件名不给 diff：`packet_proto.py:305–309` 只列非方案文件名；而子代理无 Bash（`criteria-checker.md:4` 只有 `Read, Grep, Glob`），读不到 `BASE` 时点的旧版源码/依据，`git diff` 的 `-` 旧行是它获得旧版内容的唯一渠道（除非另给旧版文件导出）。
  5. 非 `id` 对象数组整组重打：`proto_full.py:946,957` 对字符串数组或无 `id` 的顺序数组（`expected` 列表、`ordered_tc_refs` 执行顺序、判定表条件取值序列等）只做整体相等判断，插一项或调顺序都会整数组重打，分不清「换顺序」与「改内容」。
- **事实边界澄清**：票 07 `## Answer`（`07-gap-01-mechanical-checks.md:106`）已拍的是 **git 版本链区间**（初次 `BASE..HEAD`、复检 `FIX_BASE..HEAD`、`全量 起始..HEAD`）与每轮送审本地提交；票 03 `:25`、票 11 `:33` 写的「包开头给 `git log` / `git diff --stat` / `git diff -U10`」是写票时按 SDD 记录的待选基本盘描述，不是票 07 拍死的具体文本格式（票 03 子问题 2 明写「已有 diff 时还要不要逐条重复条目 JSON」待本票定）。区间内 diff 以什么形态给，可按效果原则在票 03/11 定。
- **推荐组合给法（脚本全量生成，主控不拼写；全部不截断）**：
  1. **方案六份 JSON：条目级完整变更对照为主审视图（内嵌包第 2 节）**：用 `git show <rev>:<path>` 取两版本 JSON 逐条比——每条标新增/改动/删除/连带纳入原因；改动条目给完整「字段路径：旧值 → 新值」不截断；带 `id` 子数组按 `id` 对齐、被删子元素写完整原对象 JSON；纯顺序数组显式写「顺序：旧序列 → 新序列」、内容增删逐条列出；被删顶层条目附删除前完整 JSON 原文。送审条目 HEAD 改后全文仍放第 3/4/5 节证据材料。
  2. **测试依据与测试项源码：原始 `git diff -U10` 全文内嵌进主包正文**：脚本跑 `git -C <top> -c core.quotepath=false diff --no-color -U10 <base>..<head> -- <依据路径>... <源码路径>...`（参数列表传参不经 shell，防中文/空格路径问题；`core.quotepath=false` 防中文路径八进制转义；`--no-color` 防控制符），用 ```` ```diff ```` 原样包入第 2 节之后，不内嵌进包就会被 `criteria-checker` 漏读（其 `:25` 只保证必读被审文档与依据文档，外部临时文件不保证自动读）。
  3. **完整原始 patch 落备用文件并在包内给绝对路径**：包外同目录另写 `*.raw.diff`（`git diff -U10 <base>..<head>` 完整输出，含六份 JSON 原始逐行 diff），第 1 节给绝对路径与说明「供按需核对原始逐行 diff 时 Read」，不封锁任何原始信息、又不让 JSON 括号位移噪音冲淡主审视图。
  4. **首轮全量（`起始..HEAD`）去重**：`BASE` 无方案条目时，方案 JSON 的原始 patch 每行都是 `+` 全文，与包内已给的全量条目完整 JSON 完全重复（不给新信息），主包正文只给 `git diff --stat` 文件级统计与全量条目全文；`*.raw.diff` 备用文件仍完整落盘给路径。依据/源码在区间内有修改的 diff 照常内嵌。
  5. **版本一致性注意点（交票 08/10 定门禁口径）**：子代理 `Read` 磁盘源码/依据读到的是当前工作区版本；若工作区源码/依据有未提交改动（`git diff HEAD -- <依据/源码>` 非空），它会读到与包内 HEAD 不一致的内容——建议源码/依据也纳入送审提交一致性门禁（或明确标注并以 HEAD 导出快照为准），不能只校验六份 JSON。
- **归口**：包内 diff 节设置与去重细则归**票 03 子问题 2** 与**票 11 子问题 1**；删除条目与已删子元素材料归票 10 子问题 4 与票 03 子问题 1；依据/源码区间 diff 及未提交改动处理归票 08 子问题 3、票 10 子问题 2 与票 03 子问题 1。未在本轮改 `packet_proto.py`（待用户对子代理选型与 diff 给法拍板后一并改原型重跑）。

### 2026-12-30 用户追问 `superpowers:subagent-driven-development` 原版如何把 git diff 交给子代理（源码事实核查，供票 03/11 定案引用）

核查对象（只读，未改缓存）：`superpowers-dev/superpowers/7.1.0/skills/subagent-driven-development/` 下 `SKILL.md`、`scripts/review-package`、`task-reviewer-prompt.md`、`re-review-prompt.md`、`references/fix-loop.md`、`references/final-review.md`、`references/cannot-verify.md`。

原版事实（均按文件行号）：
1. **diff 落成一个独立文件，绝不贴进主控上下文或 prompt 正文**：主控跑 `bash scripts/review-package PLAN_FILE BASE HEAD`（`SKILL.md`「The Task Loop」第 3 节），脚本只向 stdout 打印一行 `wrote <路径>: N commit(s), X bytes`（`scripts/review-package:70`），主控不读 diff 内容。无 bash 时也退化为主控把 `git log` / `git diff --stat` / `git diff -U10` 重定向进一个唯一命名文件（`SKILL.md` 同节）。
2. **文件位置、命名与内容三段（`scripts/review-package:8,53,56–67`）**：默认写到 `<仓库根>/.superpowers/sdd/<plan名>/review-<base7>..<head7>.diff`——按区间命名，复检区间不同自动产生新文件、不覆盖上一轮。内容固定三段：`## Commits`（`git log --format=medium BASE..HEAD`，含作者、日期与完整提交说明）、`## Files changed`（`git diff --stat BASE..HEAD`）、`## Diff`（`git diff -U10 BASE..HEAD`，**全仓库区间 diff、不截断、不按文件类型过滤、不做字段级摘要替代**）。
3. **区间与提交前置校验（`scripts/review-package:41–47`）**：`BASE`、`HEAD` 必须是有效 commit（否则退 2）；必须满足 `git merge-base --is-ancestor BASE HEAD`（`HEAD` 是 `BASE` 的后代，否则退 3）；`BASE..HEAD` 提交数必须大于 0（空区间退 3）。主控记 `BASE` 在派 implementer 之前，禁止用 `HEAD~1` 代替 `BASE`（多提交任务会丢前几个提交，`SKILL.md` 同节与脚本头注释 `:3–5`）。
4. **派单怎么把 diff 交给 reviewer（`task-reviewer-prompt.md:11,32–53,195–206`）**：派的是 **`general-purpose` 通用子代理**（有 Bash/Read 等工具，不是只读的 `criteria-checker`）。prompt 里 `## Diff Under Review` 给 `Base` / `Head` / `Diff file` 三行路径与哈希；配套规则：① 「Read the diff file once」——把这一个文件完整读一次，它就是你的变更视图；② 「The diff's context lines ARE the changed files」——不单独 Read 被改文件，除非某段 hunk 在函数中间被切断（切断才 Read 并在报告说明）；③ 「Do not re-run git commands」，**但若 diff 文件缺失允许自己跑 `git diff --stat BASE..HEAD` 与 `git diff BASE..HEAD` 兜底**（因它有 Bash）；④ 不爬全仓代码，只有为评估「能说得出名字的具体风险」时才查 diff 外代码（每个风险一次聚焦检查并在报告写明风险与所查内容，锁顺序/接口契约/共享状态等横向变更查调用点属合理方法）；⑤ 工作区只读、不改文件、不派下级子代理。
5. **reviewer 的全部输入（`task-reviewer-prompt.md:21–31,195–200`）**：4 样——`[BRIEF_FILE]` 任务需求简报路径、`[GLOBAL_CONSTRAINTS]` 全局约束原文（直接贴在 prompt 里）、`[REPORT_FILE]` 实现者报告路径（规则写明「Do not Trust the Report」、拿 diff 核对实现者自述）、`[DIFF_FILE]` diff 文件路径。
6. **复检交接（`re-review-prompt.md:20–44,55–62,103–112`、`fix-loop.md:44–51`）**：区间 `FIX_BASE..HEAD`，`FIX_BASE` = 上一轮审查看到的 HEAD；重新跑 `review-package` 生成 `review-<FIX_BASE7>..<HEAD7>.diff` 新文件。prompt 给：brief 路径、**上一轮 findings 清单逐条原样复制粘贴进 prompt**（`[FINDINGS]`）、report 文件路径（每轮修复报告追加在同一文件末尾）、新 diff 文件路径与 `FIX_BASE`/`HEAD`。要求对每条 finding 判 `ADDRESSED` 或 `NOT ADDRESSED` 并只查修复 diff 引入的新破坏；**范围外发现不封口**：写进专门栏目 `Out-of-Scope Observations`，标明非阻塞、不延长本轮循环，主控记入 ledger 作 deferred minor 留待最终全分支审查分拣。
7. **diff 不够判时的显式出口（`task-reviewer-prompt.md:111–113,167–169`、`cannot-verify.md:5–10`）**：需求落在未改代码或跨任务、仅凭 diff 判不了时，不瞎判也不扩大搜索，单列 `Cannot verify from diff`（原文前缀为带变体选择符的三角符号，此处省写）清单与 `Spec compliant / Issues found` 并列返回；主控逐项自己核实，确认是真缺口则按 spec 不通过进修复循环。
8. **最终全分支审查（`references/final-review.md:15–25,31–34`）**：跑 `review-package PLAN_FILE MERGE_BASE HEAD`（`MERGE_BASE` 如 `git merge-base main HEAD`）生成一个 diff 包文件给最强模型 reviewer，并指向 ledger 里的 deferred-minor/parked 清单统一分拣；终审修复波后只做一次 scoped re-review（同样 `review-package FIX_BASE HEAD` + `re-review-prompt.md`）。

与当前测试设计重设计的差异及修正我上一轮推荐的两点（**未拍板，归票 03/11**）：
- **修正点 1（diff 怎么保证被读到）**：上一轮我提「原始 patch 落备用文件、只在包里写路径看它自觉读」，按 `criteria-checker.md:25` 确实不保证读。但 `criteria-checker.md:15` 的「被审文档（**一份或多份**）」与 `:25`「读被审文档」给了原生通道——若沿用 `criteria-checker`，可把审查包 `.md` 与 diff 文件**一起列为第 1 输入项「被审文档」的多个路径**，两者都成为它必读的「被审文档」，无需改 agent 文件；或直接把 SDD 三段与自包含材料合在**一个**包里一次 Read（贴 SDD `Read the diff file once`）。
- **修正点 2（SDD 原版是完整原始 diff 单文件，没有字段级摘要替代）**：原版把 `git diff -U10` 原文完整放进文件给 reviewer 一次读，没有我们 v2 那种 `ds[:12]`+120 字截断的字段简表。但我们与 SDD 有三处客观差异：① 原版 reviewer 是 `general-purpose` 有 Bash（能跑 `git diff` 兜底、能自由读改后源文件），`criteria-checker` 无 Bash（脚本失败必须拒发、旧版内容必须由包/diff 带出）；② 原版审代码 diff 本身，`-U10` 对代码是函数上下文，对多行 pretty JSON 常截在一条 TC 对象中间，条目级完整改后全文/完整字段对照在 JSON 上更贴合「条目」单位；③ 原版「范围外观察桶 `Out-of-Scope Observations`」与「材料不足桶 `Cannot verify from diff`」比现行/v2「只顺带报直接矛盾、其余不查不报」更符合「效果优先、不过度限制模型」——让它把看到的都写出来，用**报告分桶**决定本轮处不处理，而不是堵住它的嘴。若沿用 `criteria-checker`（其 `:55–67` 固定只回 4 行块或「判据核对通过」），增加这两个非阻塞桶需改 `criteria-checker.md` 返回契约或按判据附加段约定处理，归**票 03 子问题 3** 与**票 11 子问题 2** 定。

### 2026-12-30 用户反馈「SDD 实际跑起来挺好，也没有工具层只读硬锁」→ 子代理选型推荐调整（待用户最终确认）

- 用户原话：「SDD实际跑起来挺好的，并且对方也没有工具层的只读硬锁」。
- 独立分析结论（按效果重评，推翻我上一轮把工具锁当首要理由的推荐）：
  - SDD 原版派 `general-purpose` 无工具只读锁却跑得稳，靠的是 prompt 只读边界与禁派下级子代理、reviewer 只产出文本报告而改文件归 implementer、主控核实分拣、任务与输入输出规定具体这几层，而不是工具锁。
  - 对我们改用 `general-purpose` 在**审查效果**上的实际收益：① 复检可采用 SDD 式「上一轮 findings 原文入 prompt、逐条判已解决/未解决、只查本轮修复 diff 新破坏」，无需改所有技能共享的 `criteria-checker.md`；② 自由设置两个非阻塞返回栏目——「范围外观察」（对应 SDD `Out-of-Scope Observations`）与「材料不足、需主控补证」（对应 `Cannot verify from diff`），让模型把看到的问题和证据缺口都报出来、按桶决定是否卡本轮，替代现行/v2「只顺带报直接矛盾」的封口规则；③ 读取顺序与按需查证由本次 prompt 精确指定，不受 `criteria-checker.md:25`「读完判据后读传入的全部被审文档与依据文档」规则牵制。
  - 无硬锁的兜底设计（比工具锁多一层客观事后验证）：保留 SDD 的 prompt 只读与不派子代理禁令；另由脚本在派单前后记录并比对 `git rev-parse HEAD` 与 `git status --porcelain`（第 6 步送审前已有本地提交）——子代理一旦改了文件立即有客观证据，主控 `git checkout -- <文件>` 还原未提交改动并不予采信本次返回。另在 prompt 明确「禁止执行被测程序与测试脚本、不重算覆盖率与机械检查」（对应判据 5 与票 07）；脚本生成 diff 或审查包失败一律退错码不派单，不要求子代理自己跑 git 补 diff。
- 连带确定的 diff 交接形态（随 `general-purpose` 选型走 SDD 模式）：脚本产出完整原始 diff 文件（提交列表、`--stat`、区间 `git diff -U10` 全文不截断），在派单 prompt 给 `Base`/`Head`/diff 文件路径，与审查包路径、判据文件路径、依据与源码路径一起传；废除 v2 的 `ds[:12]` 与 `_short` 120 字截断字段简表替代方案。
- 模型选择参数（`model`）：`general-purpose` 不传 `model` 会继承当前会话模型（SDD 模板 `:13–14` 注释专门提醒），默认传值与用户覆盖口径交票 03 子问题 3 与 `map.md` `Not yet specified` 既有条目「子代理 `model` 规则是否延续现行」统一处理，本票不代定。
- **待确认状态**：已作为唯一问题向用户提出确认。用户确认后再更新 `map.md:23` 可复用项（该条自注「若票内未推翻」）与对应票 `Comments`，再改 `packet_proto.py` 实跑原型。

### 2026-12-30 用户认可 general-purpose 思路并要求微调：撤掉回滚作废、穷举「比 SDD 多的机制」自析必要性（待用户审核）

- 用户原话：「思路对，但是需要微调：主控用 git checkout -- <被改文件> 还原未提交改动（只还原文件、不动分支），本次审查返回不予采信，向用户如实报告。 这个操作SDD有吗？如果没有则不需要做这么严格。是否有问题可以基于用户使用反馈。还有哪些机制是比SDD多了的，都列出来，你自己先分析下是否有必要。然后再找我审核」。
- **用户已认可的方向**：`general-purpose` 子代理 + 照 SDD 交接的思路获用户认可（「思路对」）；最终随本批差异机制审核结果一起落记。
- **核查结论 1（`git checkout` 回滚在 SDD 中不存在）**：grep 整个 SDD 目录（`checkout|restore|git reset|porcelain|git status|read-only|Do not mutate`），与 reviewer 只读相关的只有 `task-reviewer-prompt.md:52–53` 与 `re-review-prompt.md:43–44` 各一句 prompt 文字（`Your review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state in any way.`），**没有任何事后检查工作区、回滚文件、作废返回或报用户的机制**（`sdd-workspace:30` 的 `git status` 注释只是讲把 scratch 目录写进 `.git/info/exclude`；SDD 的环境隔离来自 Setup 段的独立 git worktree）。→ **撤回作废**上一段（本文件「用户反馈 SDD 实际跑起来挺好」段）中的「派单前后 `git status`/`HEAD` 快照比对 + `git checkout --` 还原 + 返回不予采信 + 报告用户」整套兜底设计；只保留 SDD 同款 prompt 只读声明，使用中发现问题按用户说的基于使用反馈处理。
- **穷举对照清单（四组 24 项，已交用户审核，均为未拍板判断；票 07 已拍项与未解锁票 Answer 不在这里代改）**：

  **一、建议砍掉/撤回的多余机制（C1–C12）**
  - C1 子代理改工作区后的事后快照比对、`git checkout` 还原、返回作废并报用户（我上轮新提，SDD 无）→ 砍，只留 prompt 只读声明。
  - C2 门禁失败时主动 `unlink()` 删除目标位置旧包与旧 prompt（`packet_proto.py:165–169`，SDD 无、SDD 按区间命名新文件）→ 砍删除动作，按区间命名新文件、主控只看本次退出码与输出路径（退非 0 不派单）。
  - C3 方案 JSON 工作区有未提交改动即退 2 拒发（P6，`packet_proto.py:181–184`，SDD 无）→ 砍阻断：包内条目与 diff 一律从提交对象取（`git show`/`git diff`），源码与依据读当前磁盘文件核对；保留 SDD 原有的区间有效性校验（commit 存在、`BASE` 是 `HEAD` 祖先、区间非空，`scripts/review-package:41–47`）。
  - C4 `diff_paths` 字段级递归简表（含 `ds[:12]` 与 `_short` 120 字截断，`packet_proto.py:297–304`、`proto_full.py:929–959`）→ 整节砍掉，方案变更统一由完整原始 `git diff -U10` 呈现，不再维护两套 diff 表示（只留简明的送审编号与纳入原因清单，见 K3）。
  - C5 用正则从 `diff_paths` 文本抠 `[id=...]` 算模型元素连带 TCOV（`pulled_tcov`，`packet_proto.py:208–230`）→ 砍正则解析实现；关联上下文直接基于两版 JSON 对象与引用字段（`trace_refs` 等）索引计算，具体连带范围归票 10。
  - C6 「首轮全量特判不在主包放原始 diff、只放 `--stat`」去重特判（我上轮提案）→ 砍特判：首轮全量、增量、复检统一在包内放完整原始 diff 三段，信息只全不少、结构不分两套。
  - C7 「主包 `.md` + 外部原始 diff 文件」两个并列主材料文件（v2/上轮两文件推荐）→ 合并为**一个审查包文件**（贴 SDD `scripts/review-package:3`「written to a file the reviewer reads in one call」）：顺序放任务与送审清单、完整原始 diff 三段、送审条目完整全文与关联证据卡、材料路径与返回说明，主材料一次 Read 读完。
  - C8 无判据认领的材料节——v2 第 5 节「规程 TP 顺序展开（供规程排序语义核对）」（`packet_proto.py:422–435`；现行判据 1–6 无 TP 顺序语义审查，闭合归脚本）→ 砍。立一条原则：包内每个材料节都要对应判据或明确查证用途。
  - C9 独立「导出豁免核对清单」第 6 节 + S2 豁免三问平行判据体系（基于原型自创字段 `excluded_reason`；现行 `SKILL.md`/`文档模板.md` 中 `excluded_reason` 与「豁免」均 0 命中）→ 不单立平行体系；「排除/豁免/不可行理由是否成立」统一归「取舍有记录与理由成立」语义判据（归票 09）随对应条目材料审；`excluded_reason` 字段本身去留归票 02 字段子问题另拍。
  - C10 prompt 信息封锁与封口条款（禁读六份 JSON、禁翻技能目录、旧条目只在直接矛盾时顺带指出，`packet_proto.py:87,145,147`）→ 砍封锁与封口，改 SDD 式有主有次的边界：以审查包为主视图；只读不改文件、不执行被测程序与测试脚本、不重算覆盖率与机械项、不重跑 git、不派下级子代理（此五条与 SDD `task-reviewer-prompt.md` 对齐）；需要核实关联口径或具体风险时可定点 Read/Grep 测试依据、源码与列明的关联源文件。
  - C11 形式主义/自我循环硬断言（包内与 prompt 的 `.json` 字样必须为 0；prompt 不得含 `<`/`>` 字符，`packet_proto.py:534`；标题序列与同源生成的期望序列自比，`packet_proto.py:529–531`）→ 砍这三条，改正向断言「传给子代理的实际绝对路径（包、判据、依据等）确实都写进了 prompt」。
  - C12 现行比 SDD 多的「低改动量免复检阈值」（未触及覆盖关系且改增 TC 不超过 10 条就不再复检，`SKILL.md:266` 一带）→ 建议砍掉按条数免复检，改对齐 SDD「有回改就有 scoped 复检（区间 `FIX_BASE..HEAD`）」；复检总轮次上限与超限收尾归票 03 子问题 5（推荐设上限、上限后由主控核实裁决并如实告知用户，不搞多套名额）。此项为给票 03/10 的推荐，确认后记对应票 Comments。

  **二、建议保留的比 SDD 多的机制（K1–K5，因场景差异或已拍板）**
  - K1 机械检查脚本门禁 + 覆盖率脚本算 T/N 判 `N==T`（不过不派语义复查，机械每次全量）：票 07 已拍 + 用户 A 方向。SDD 无静态门禁是因为代码有编译/lint/测试扛机械项；六份 JSON 无编译器，必须有脚本先结清机械项。
  - K2 包内预连接「送审条目完整改后全文 + 证据卡（模型元素原文 + TCOV 描述 + TC 完整前置/输入/预期与覆盖关联）+ 同组相关未改 TC 口径」：JSON 的 `-U10` 常截在一条 TC 对象中间，判覆盖有效性/口径一致须跨文件跨表同时看这几方；给足上下文（源路径照给、允许按需查）比让它自己在几千行 JSON 里拼表准。
  - K3 送审条目编号清单与纳入原因标注：充当 SDD task brief 的范围说明角色（我们没有逐任务 brief 文件）；波及范围细则归票 03/10/08 按 A 方向定，这里只定「给清单与纳入原因」有必要。
  - K4 测试依据文档与测试项源码路径作为核对材料独立给出：判据 5「预期与依据/源码一致」必需；SDD 的规格在 brief 内，我们的验收依据与源码在六份方案之外。
  - K5 DEC（决策依据）上下文随相关条目给出：对应 SDD 的 `report`（实现者自述）——判据 6②/票 09 要核「DEC 理由与实际改法是否自洽、不可行剔除是否补记 DEC」，DEC 就是我们的作者自述载体。

  **三、SDD 有而我们现行/v2 缺、建议补入的机制（S1–S4，不是多出来的）**
  - S1 复检 prompt 带上一轮问题清单原文 + 逐条判「已解决 / 未解决」（SDD `re-review-prompt.md:24–26,80–85`；现行 `SKILL.md:266` 与 v2 均未传上轮问题清单）。
  - S2 「范围外观察」非阻塞栏目（SDD `Out-of-Scope Observations`，`re-review-prompt.md:92–95`）。
  - S3 「仅凭所给材料判不了、需主控补证」栏目（SDD `Cannot verify from diff` 机制，`task-reviewer-prompt.md:111–113` + `references/cannot-verify.md`）。
  - S4 每条问题写 `条目编号 + 字段路径` 位置与证据（对应 SDD 强制 `file:line` 证据，`task-reviewer-prompt.md:135–136`；票 03 子问题 3 已列位置写法题，此处给推荐）。

  **四、SDD 有但我不建议搬进测评复查的机制（N1–N3，防照搬过头）**
  - N1 `Strengths`（先写表扬段）：SDD 注释说明是为了人际反馈激励（`task-reviewer-prompt.md:158`），我们的报告供主流程分拣改错，无决策价值。
  - N2 `Critical/Important/Minor` 分级下「Minor 一律延后、不进本轮循环」机制（`fix-loop.md:11–13`）：方案目标是每条进方案的用例站得住，判据内确认的不符合项应处理（主控核实误报除外），不该标 Minor 就延后放行；非阻塞只留给「范围外观察」栏。
  - N3 「1–3 轮 resume 原 implementer、4–5 轮换更强模型新 implementer」修复循环派单法（`fix-loop.md:23–34`）：第 6 步改方案的是主流程模型自己，不另派写方案的 implementer，这套 resume 结构不适用；复检轮次上限与超限收尾归票 03 子问题 5。

- **审核状态**：已连同推荐答案发用户审核（询问对 C/K/S/N 各组判断哪些不同意）；未改 `map.md`、各票 `Answer`、`Status`、`packet_proto.py` 或 `plugin/`。用户审完后再按确认结果一次性更新票 03/11 等 `Comments`（标用户已答部分）与 `map.md` 对应条目，并改原型实跑出 v3 页面。

### 2026-12-30 用户审核结果（部分已拍）：C1–C12 与 K1 已拍板通过；K2–K5 按 task brief 思路重分析（待本轮确认）

- 用户原话：「C1~12 OK / K1 OK / K2 子代理能自己读吧？为什么要给子代理准备好，从效果、效率的优先级看下，SDD也没有给的这么详细对吧？task brief描述下是否就足够了？/ K3 task brief 是否有这个就足够了？/ 其他也按 task brief分析下」。
- **已拍板部分（用户审核 OK）**：
  - **C1–C12 全部通过**：不做 git 快照比对/`checkout` 还原/返回作废/报用户；不主动 unlink 删旧包（按区间命名新文件、非 0 退出码不派）；不因方案 JSON 工作区未提交而退 2 拒发（保留 SDD 的区间有效性校验）；砍 `diff_paths` 字段级简表与 `ds[:12]`、`_short` 120 字截断；砍正则抠 `diff_paths` 文本算 `pulled_tcov`；砍首轮全量不贴原始 diff 特判；砍无判据认领的 TP 顺序展示节；撤独立豁免专节与 S2 平行判据体系（并入票 09 取舍理由判据，字段去留回票 02 字段题）；砍 prompt 信息封锁与「只顺带报矛盾」封口；砍 `.json` 字样 0 次/禁 `<` `>` 字符/标题自比等形式断言（改正向路径断言）；建议砍「未触及覆盖关系且 TC≤10 免复检」阈值（给票 03/10 的建议项，按用户已批记录为推荐口径，复检上限归票 03 子问题 5）。
  - **K1 通过**：机械检查脚本门禁（`check_docs.py` 单入口全量跑，含脚本算覆盖率判 `N==T`，票 07 已拍）先行、不过不派语义复查。
- **SDD task brief 事实补充核查（`scripts/task-brief`、`implementer-prompt.md`）**：task brief 由脚本从 `plan.md` 抽出「plan header（含 Global Constraints 与计划背景）+ `---` 分隔线 + 该 Task 小节全文」写入 `task-N-brief.md`（`task-brief:138–142,204–219`），**只含需求与约束原文，不含任何被改代码切片或证据拼装**；reviewer 拿到的是 `task-N-brief.md` 与 `review-<base7>..<head7>.diff` 两个并列文件加 report 路径（SDD 原生双文件并列结构）。
- **K2–K5 按 task brief 重分析后的新推荐（未拍板，已向用户提出确认）**：
  - **K2 撤回「脚本预切证据卡与条目全文进包」**：按效果 > 效率重评，预连接把脚本的视角焊死在卡片结构里（只连脚本预想到的关系，子代理被卡片边界锚定；卡片外关系拿不到、拼装字符串模板易出截断/漏项）；改回 SDD 方式——**brief 给精确关联条目清单与源 JSON 路径，子代理自己按编号用 Grep（如按 `"id": "TC-xxx"`）/Read 读源 JSON 原文**。效果上材料零截断零转写误差、可按需多查一层，关联清单由脚本用 JSON 引用字段算准避免漏读；效率上多花的是若干次定点 Grep/Read，按用户原则「效果优先」值得付，不拿它当砍材料理由。首轮全量直接允许/让其读六份源 JSON 原文（首轮审的就是全部条目）。
  - **K3 「送审清单 + 纳入原因」保留并放进 task brief 正文作「本次送审范围」段**：足够，但清单按「本次改动（主审）/ 关联波及（核查是否仍成立）/ 本次删除」分组列编号并注明对应哪个源 JSON 文件，便于子代理定点去源文件读原文（不只甩一串无分类编号）。具体波及规则归票 10/08/03。
  - **K4 改为 brief 里只给路径与核对要求**：在 brief 里写测试依据文档路径清单与测试项源码路径（及判据 5 核对要求），不摘录依据条文、不预切源码片段；子代理自己 Read/Grep 原文。
  - **K5 撤回「DEC 五栏摘录进包」，不另造 SDD 式 `report` 文件**：DEC 本身就在 `Decision Basis.json` 里，作为六份源 JSON 之一给路径——改动 DEC 在 diff 与清单可见，判理由时需要全文由子代理自己去源 JSON 读。
- **随 K2/K5 对 C7 形态的细化（已向用户说明）**：C7 砍「截断字段简表、只用完整原始 diff」不变；既然不再往审查包里塞条目全文和证据卡，交付结构直接对齐 SDD 原生并列双文件——**一个审查简报文件（task brief，本地图沿用「审查包」称呼或实施时定名，如 `review-brief-<base7>..<head7>.md`）+ 一个原始 diff 文件（`review-<base7>..<head7>.diff`）**，派单再给正式判据文件路径；prompt 仿 SDD 给路径与固定执行/返回规则。S1–S4、N1–N3 分析不受材料组织方式影响，维持原推荐。
- 记录位置说明：本节仅记票 02 `Comments`；待用户确认 K2–K5 新口径后，再将已拍结论统一写入 `map.md` 与票 03/11 等 `Comments`（标用户已答，不越权写未解锁票 `Answer`），并改原型实跑出 v3 页面。

### 2026-12-30 用户要求列出当前方案与 SDD 差异总清单供审核（C1–C12/K1 已拍融入；D 组 13 项差异，表 A 已拍 5 项、表 B 待拍 8 项）

- 用户原话：「列出清单，供我审核，和SDD差异的地方」。
- **与 SDD 相同、不重复列的基础项**（作为共同基准）：都用 `general-purpose` 子代理（思路已获用户认可）；都无工具层只读锁、都靠 prompt 只读声明；都按区间命名新文件不覆盖旧文件；都放原始 `git diff -U10` 不截断、不以简表替代 diff；都不重跑 git；送审前本地提交、主控记基准。
- **表 A：已拍定的与 SDD 差异（5 项，供核对不需重审，异议可推翻）**
  - **D1 执行目录与隔离**：SDD 在独立 git worktree 隔离跑（`SKILL.md` Setup）；我们在产出目录所在仓库工作区直接跑，不用 worktree（依据：票 07 条 3 / `map.md:19` 原仓库 git 版本链已拍；临时材料目录具体放哪仍属 `map.md` `Not yet specified` 未定项，见 D14）。
  - **D2 写方案与改方案的角色**：SDD 另派 implementer 子代理写代码、提交、写 report，主控协调，reviewer 只审；我们由主流程模型自己写和改方案，不另派写方案的 implementer 子代理、不走 resume 原 implementer 循环（依据：`map.md:16` 前提 1 模型驱动修改已拍 + 上轮 N3 分析）。
  - **D3 机械门禁与覆盖率判定（对应 K1）**：SDD 派 reviewer 前无机械静态门禁，测试由 implementer 自跑写进 report；我们 `check_docs.py` 单入口每次全量跑机械检查（结构/编号/引用/对应表/DEC 只增不改/不可行结构/范围对账），脚本算 T/N 判 `N==T` 写自检表，不过退非 0 不派子代理，子代理不重算覆盖率、不报机械项（依据：票 07 条 1/2/4/5/6 已拍 + 用户批 K1 OK）。
  - **D4 首轮全量模式与 DEC 固定基准**：SDD 任务级只有 `BASE..HEAD` 与终审 `MERGE_BASE..HEAD`，无「首轮全量 vs 增量」区分；我们区分首轮全量（`BASE` 无方案条目，审全部条目）与区间增量/复检（`BASE..HEAD` / `FIX_BASE..HEAD`，带关联纳入），全量也用 git 区间 `起始..HEAD`；另有「DEC 模型决策旧条对照固定 `BASE` 查只增不改」检查（依据：票 07 条 3 已拍 + `map.md:59` 用户答 A）。另：无 git 仓库或无提交时的退化行为未定，归票 03 子问题 1 / 票 10 子问题 6。
  - **D5 判据载体**：SDD 的审查标准写在 reviewer prompt 模板正文内；我们判据独立成正式文件 `review-criteria.md`（唯一来源、不在 SKILL.md 复述），派单给判据文件路径让子代理读（依据：`map.md:23` 沿用原则；删判据 7 后按 JSON 字段改写归票 03/11/08/09/15）。

- **表 B：本次待用户审核拍板的与 SDD 差异（8 项）**
  - **D6 子代理 `model` 参数规则**：SDD 要求每次显式按任务复杂度选模型并传 `model`（`SKILL.md` Model Selection，漏传会静默继承会话最贵模型）；我们的选项：甲 默认固定传 `sonnet`（沿用现行 `criteria-checker` 的 sonnet 默认），用户指定才覆盖；乙 每次由主控按本轮规模/难度显式选（照 SDD）；丙 不传随会话继承。建议甲（效果稳定可控，与现行 sonnet 审查水位一致，用户可显式覆盖；若认为难度差异大再选乙）。（`map.md` `Not yet specified` 已有此项，本批可先定方向或留票 03）
  - **D7 diff 文件是否按路径过滤**：SDD `review-package:60–66` 跑的是**全仓库不限路径** `git log` / `git diff --stat` / `git diff -U10 BASE..HEAD`；建议我们也照 SDD **不限路径直接对整个区间跑原始 diff**（不按 `--src-dir`/`--basis` 过滤）——送审提交本就提交方案与相关材料，不限路径能保证同区间里任何一起提交的依据或源码改动都不会因漏传路径参数而漏进 diff；diff 文件放包旁单独 `.diff` 文件（SDD 原生并列双文件之一）。按路径清单只写在 brief 里指导子代理重点看什么。
  - **D8 给子代理的文件组合与约束摆放（含 C7/K4/K5）**：SDD 给 reviewer 的是 `brief 路径 + report 路径（实现者报告）+ diff 路径 + prompt 里另贴一份 GLOBAL_CONSTRAINTS 粘贴块`；我们给的是 `brief 路径 + diff 路径 + 判据文件路径` 三路径——**无 report 文件**（不造「方案编写报告」，取舍自述读方案自带 DEC 源 JSON，K5）；**全局约束写在 brief 里，prompt 不再粘贴第二份约束块**（防两处约束文本不同步），prompt 只保留固定流程/纪律/返回格式模板。依据路径与源码路径只以路径清单形式列在 brief 里、不摘录内容（K4）。
  - **D9 brief 内容与材料自取方式（含 K2/K3 与读取规则差异）**：SDD 的 brief 是 plan 原文纯文字、不含变更清单，且 `task-reviewer-prompt.md:38–42` 规定「diff 上下文行就是被改文件、一般不单独 Read 被改文件、具名风险才查 diff 外」；我们的 brief（task brief 角色）由脚本写四段：① 模式与区间；② **送审范围分组编号清单与纳入原因**（改动主审/关联波及/删除，不含条目正文——SDD brief 无此清单）；③ 材料路径清单（六份源 JSON、测试依据、源码、diff、判据路径）；④ 机械项已结清约束说明。并**明确要求子代理按清单用 Grep（如 `"id": "..."`）/Read 去读六份源 JSON 条目完整原文**（首轮全量可直接读六份源 JSON），不套 SDD「上下文行即文件、尽量不读原文件」规则——因 JSON `-U10` 易截半条且语义跨表关联需读未改条目原文。具体波及规则归票 10/08/03。
  - **D10 比 SDD 多写进 prompt 的禁止执行与材料兜底条款**：SDD prompt 允许 reviewer 在 diff 文件丢失时自跑 `git diff` 兜底（`:43–44`），也允许「有具体疑问且测试未回答时」跑聚焦测试（`:77–80`）；我们建议我们不写「文件丢失自跑 git」兜底（脚本生成失败退非 0 不派单，且 prompt 写不重跑 git），并明写**禁止执行被测程序与测试脚本**（依据：现行判据 5 `review-criteria.md:29` 只读不执行边界——第 6 步是设计审查不是测试运行，执行被测会把预期核对变成实际跑测并改变环境状态；保留此条请用户确认）。
  - **D11 返回格式与分级（含 S1–S4、N1–N2）**：SDD 初次审查固定返回分节报告（Spec Compliance verdict + `Cannot verify` + Strengths + 按 Critical/Important/Minor 分组的 Issues + Task quality verdict），复检返回分节销项报告；我们建议：① 不符合项用简明问题块（判据 / 位置=`条目编号+字段路径` / 问题与依据 / 改法要点，沿用现行 4 行块传统但位置改字段路径，S4）；② 复检先给**逐条销项段**（上轮问题每条判「已解决/未解决」附位置证据，S1）；③ 附两个非阻塞栏「**范围外观察**」（S2）与「**材料不足需补证**」（S3）；④ **不写 Strengths**（N1）；⑤ **不设 Critical/Important/Minor 分级与 Minor 延后制**（范围内判据确认的不符合项都处理，主控核实误报除外，N2）；⑥ **全部符合时只回单行「判据核对通过」**（沿用 `map.md:23`；SDD 全过也输出整套分节报告）。
  - **D12 复检触发细节与上限后处理**：触发已按你批 C12 砍「TC≤10 免复检」阈值（改了方案就复检 `FIX_BASE..HEAD` 带销项，与 SDD 一致）。差异在未拍项——**达到复检轮次上限后怎么办**：SDD 是 5 轮上限后由主控自行裁决（park 挂起或最小修改 ruling）记入 ledger 继续走、不中途停下（`fix-loop.md:59–76`）；我们**不建议 park 放行入库**（未解的预期与依据相反等语义错若挂起入库会流进后续落成跑测），建议到上限（建议 3 轮或留票 03 定数值）仍有未决断语义问题时，由主控核实后把剩余问题与理由如实报告用户裁决（不静默挂起），轮次数值与收尾细节归票 03 子问题 5 写 `Answer`。
  - **D13 不建 SDD 式 ledger 台账文件与 Rulings 汇总汇报**：SDD 每计划强制维护 `progress.md` ledger 记录 Rulings/deferred minors/commits，压缩后按 ledger 恢复，收尾向用户汇总所有 Rulings 与 Deferred minors 并删除 workspace；我们**不另建 ledger 文件**，进度挂 git 送审提交版本链（`BASE`/`FIX_BASE`/提交历史），跨会话中断恢复按客观 git 状态判定的细则归票 10 子问题 7 / 票 03 子问题 1 定；临时审查文件（brief/diff 等）的存放目录与完成后是否删除归票 03 子问题 5、票 11 子问题 6（`map.md` `Not yet specified` 已列临时目录冲突项），建议第 6 步通过后清理临时简报与 diff 文件、方案六 JSON 与提交历史保留。

- **状态**：表 B 八项已发用户审核（D1–D5 已在表 A 标已拍）；未改 `map.md`、各票 `Answer`/`Status`、原型代码与 `plugin/`。用户审完表 B 后，将 C1–C12、K1 与表 A/B 确认结论一次性写入 `map.md` 与票 03/10/11 等 `Comments`（标用户已答，未解锁票 `Answer` 待解锁写），再改原型实跑出 v3 静态页面。

---

### 跨会话交接快照（2026-12-30，用户换会话前保存——新会话必读，优先级高于上方历史流水段）

本段是当前「票 02 及连带第 6 步审查包/子代理交接」支线的**最新自包含状态汇总**。上方 `## Comments` 里 2026-12-30 的过程段落是逐轮迭代的讨论稿（含 v2 原型、黑名单、证据卡、回滚兜底、合并单包等旧方案文字），**凡与本快照冲突的一律以本快照为准**。源会话 transcript（仅考古用，不必读）：`C:/Users/Administrator/.claude/projects/C--Study-shared-skills/d0f42505-a4c8-4c59-8aca-5d0ccbec7c1d.jsonl`。

#### 一、票 02 本体状态（frontier，`Status: claimed`，未写 `Answer`）

- 当前地图唯一 frontier 是票 02《测评方案载体格式与读写契约》（被它阻塞的票 03、04 等都还是 `open`，未解锁）。遵守纪律：**票 02 全部子问题定完前不写 `## Answer`、不改 `Status: resolved`、不往 `map.md` `Decisions so far` 加条目；新会话最多 resolve 一张票**。
- 票 02 已拍本体结论：
  1. 子问题 1/2/3 视图部分：**六个 JSON 源**（沿用旧六个英文名 `.json`）作唯一真相源，**不产 `.md` 渲染视图、不做导出脚本**（用户原话「按推荐定：六个 JSON 源，不常驻 .md，不需要导出。先出个原型」）；`skill-upper` 纳入本次需求改读 JSON、不作限制条件（`map.md` 前提 5，源仓库在 `C:/Study/skill-up/skills/skill-upper`，安装副本实施阶段处理，不改 `plugin/`）。
  2. T1 模型本体已拍部分（`prototype-7tech/prototype.html` 当前对应）：`model_form` 只限 **7 门**（状态转移/判定表/分类树/等价类/组合/边界值/场景），**无「外部引用」形态**；模型顶层按 `model_form` 执行**字段白名单**（公共 6 键 + 形态必需键 + 组合 `base_values` 构成 `ALLOWED_MODEL_KEYS`，未声明键报 `MODEL-UNKNOWN-FIELD`），**不设历史废字段黑名单**、不在页面或规则里点名历史废字段；模型顶层**不存来源路径字段**；`model_trace` 照旧保留（对应现行 `文档模板.md`「依据 → 模型」表）。
- 票 02 **仍未拍**的部分（审查包支线收口后回到这里逐题问）：
  - 子问题 4 字段剩余项：7 门结构内部哪些机械规则归脚本、`model_trace` 格式是否收紧（`basis` 文档名+条目号、一行一模型还是数组、是否要求每个 TM 有出处、`note` 必填性）、**`excluded_reason` 字段是否保留在模型 JSON 里**（注意：独立豁免专节 S2 判据已批撤，但字段本身去留未拍）、`trace_refs` 对账细则、覆盖档位存放字段、状态转移全状态/全转移/N-switch 路径档 `trace_refs` 引用方式、组合成对/单一选择全空间充分性是否进机械规则、覆盖率结果是否写回 JSON、不可行 DEC 补记与 DEC 订正/`supersedes`、`risk_level` 枚举、`english_name` 正则是否全条目统一、`common_preconditions`/`strategy.note`/`batches` 必填与一致性、DATA 正文形态等（详见 T1 页面末节目录与本轮早先 Comments 清单）。
  - 子问题 5 读写方与工具兼容：`check_docs.py` 改读 JSON、发号/`names` 适配（原型已证现行 `numbering.py issue` 只读六 `.md` 会错发 `TC-1`）、是否产 `numbering.json`、`skill-upper` 的 `check_landing.py` 改读 JSON（原型已证全文 grep 会假通过）、`coding-workflow` 测评条款同步方式等。

#### 二、审查包/第 6 步复查支线：已拍定、不再重议的结论

1. **总原则（已写 `map.md` Notes 前提 6，各票边界）**：「达到效果 > 模型审核效率。不能为了效率影响效果，包括对模型做过多限制。」包大小、token、墙钟、读取文件数只作观察参考，不作砍材料/缩范围/限制取证的理由。限制加在「判什么、报什么」（判据职责），不加在「能看什么证据」（信息封锁）。
2. **分工与覆盖率（票 07 已 resolved + 用户批 K1 OK + A 方向已答）**：
   - 脚本 `check_docs.py` 单入口每次**全量**跑机械检查（结构/字段白名单/编号/引用闭合/对应表联动、DEC 只增不改走 git 固定 `BASE`、不可行结构、范围对账、覆盖率按档算 T/N 判 `N==T` 固定 100% 并写自检表）；**机械不过退非 0 不派语义子代理**。
   - 语义子代理不重算覆盖率、不回覆盖率结果段、不报机械项（票 07 已列删判据 7 及 `SKILL.md` 结果段/补派/数值复核/补写协议清单）。
   - 语义增量按 git 版本链：主控记 `BASE`、每轮送审前本地提交送审版本；初次区间 `BASE..HEAD`、复检区间 `FIX_BASE..HEAD`（`FIX_BASE` = 上一轮审查看到的 HEAD）、首轮全量用 git 区间 `起始..HEAD` 审全部条目。
3. **子代理选型思路（用户认可「思路对」）**：第 6 步语义复查改用 **`general-purpose`** 通用子代理，照 SDD（`superpowers:subagent-driven-development`）实测好用的方式交接；**不要工具层只读硬锁**（用户指出 SDD 没有工具锁跑得挺好），`criteria-checker.md` 不改动（留给 coding-workflow 设计审查等其它调用方继续用）。`general-purpose` 的 `model` 默认传值待表 B D6 拍。
4. **C1–C12 已批 OK 的最终口径（用户原话「C1~12 OK」，已拍）**：
   - C1 不做派单前后 git 快照比对、`git checkout --` 回滚、返回作废、报用户——只保留 SDD 同款 prompt 只读声明，有问题基于用户使用反馈处理。
   - C2 门禁失败不主动 `unlink()` 删旧包/旧 prompt——按区间命名新文件，主控只看本次退出码与本次输出路径（非 0 不派）。
   - C3 不因方案 JSON 工作区未提交而退 2 拒发——包/diff 从提交对象取；保留 SDD 的区间校验（`BASE`/`HEAD` 是有效 commit、`git merge-base --is-ancestor` 通过、区间提交数 > 0；不用 `HEAD~1`）。无 git 仓库/无提交退化行为归票 03 子问题 1 / 票 10 子问题 6 未定。
   - C4 砍 `diff_paths` 字段级简表与一切截断（`ds[:12]`、`_short` 120 字）——变更内容由完整原始 `git diff -U10` 承担，不维护两套 diff 表示。
   - C5 砍正则解析 diff 文本抠 `[id=...]` 算连带的做法——关联计算直接基于两版 JSON 对象与引用字段（`trace_refs` 等）。
   - C6 砍「首轮全量特判不给原始 diff」特判——任何区间都完整给原始 `git diff -U10`，不搞两套结构。
   - C7 原批「单文件合并」的前提是包内装全文证据卡；**K2 已撤回塞全文证据卡，因此交付文件形态随 K2 改为 SDD 原生并列双文件（brief 文件 + 独立 `.diff` 文件），现列在待审 D8/D9 请用户确认**，C7 中「以完整原始 diff 为准、不用简表替代」不变。
   - C8 砍无判据认领的材料节（如 v2 的 TP 规程顺序展示节）——包/brief 内每节材料都要对应判据或明确查证用途。
   - C9 撤独立「导出豁免核对清单」专节与 S2 豁免三问平行判据——「排除/豁免/不可行理由是否成立」统一归票 09「取舍有记录与理由成立」语义判据随对应条目审；`excluded_reason` 字段去留回票 02 字段题另拍。
   - C10 砍信息封锁与封口（不禁读六份 JSON、不禁查关联源文件、不写「旧条目只在直接矛盾时顺带指出」）——改 SDD 式有主有次边界。
   - C11 砍形式主义断言（`.json` 字样必须为 0、prompt 禁含 `<`/`>` 字符、同源标题列表自比相等）——改为正向断言「传给子代理的实际路径都写进了派单文本」。
   - C12 用户认可砍掉「未触及覆盖关系且 TC 不超过 10 条免复检」阈值——作为给票 03/10 的用户已批推荐方向（只要按复查意见改了方案就做 `FIX_BASE..HEAD` 复检，没改不复检；轮次上限数值归票 03 子问题 5）。

#### 三、当前正等用户回答的问题（新会话优先接这里）

- 用户上一条指令：「列出清单，供我审核，和SDD差异的地方」。已交付上方紧邻段落中的 **13 项差异清单**（表 A 已拍 5 项 D1–D5；表 B 待拍 8 项 D6–D13）。
- 已向用户提出、尚未回答的问题：**表 B 八项（D6–D13）是否全部按推荐定**。推荐内容全文在上方紧邻段落表 B 里，速记如下：
  - **D6** `model` 默认显式传 `sonnet`（沿用现行 sonnet 审查水位），用户明确指定才覆盖（不要每次按难度分档压模型）。
  - **D7** diff 文件照 SDD **全仓库不限路径** `git log --format=medium` + `git diff --stat` + `git diff -U10`（区间 `BASE..HEAD`/`FIX_BASE..HEAD`/`起始..HEAD`）原样写入独立 `.diff` 文件（加 `-c core.quotepath=false --no-color`），不按 `--src-dir`/`--basis` 过滤。
  - **D8** 派单给三个路径：**brief 文件路径 + diff 文件路径 + 判据文件路径**；**无 report 文件**（K5，DEC 作源 JSON 自读）；**约束统一写 brief 里、prompt 不再粘贴第二份约束块**；测试依据与源码只在 brief 里给路径清单不摘录内容（K4）。
  - **D9** brief（task brief）由脚本写四段：① 模式与区间；② 送审范围分组编号清单与纳入原因（本次改动主审 / 关联波及 / 本次删除，只列编号与原因不写正文，K3）；③ 材料路径清单（六份源 JSON、测试依据、源码、diff、判据路径）；④ 机械项已结清约束。子代理按清单用 Grep（如 `"id": "..."`）/Read **自己读源 JSON 条目原文**（首轮全量可直接 Read 六份源 JSON），不预切证据卡与条目全文（K2 已撤回预切）；具体波及范围规则归票 10/08/03。
  - **D10** prompt 写「禁止执行被测程序与测试脚本」（现行判据 5 只读口径）与「不运行 git 命令」，**不写「diff 文件丢了自跑 git」兜底**（脚本生成失败退非 0 不派单）。
  - **D11** 返回格式：问题块（判据 / 位置=`条目编号+字段路径` / 问题与依据 / 改法要点）+ 复检先回逐条销项段（上轮问题逐条判「已解决/未解决」，S1）+ 两个非阻塞栏「范围外观察」（S2）与「材料不足需补证」（S3）+ 不写 Strengths（N1）+ 不设 Critical/Important/Minor 分级与 Minor 延后（N2）+ 全过只回单行「判据核对通过」。
  - **D12** 复检到上限后**不 park 放行**未解判据内语义问题入库，由主控核实后如实报用户裁决（轮次数值建议 3 或归票 03 子问题 5 定）。
  - **D13** 不建 SDD 式 ledger 台账文件（挂 git 版本链；跨会话恢复细则归票 10/03）；临时 brief/diff 文件目录与通过后是否清理归票 03/11（建议通过后清理临时文件、保留六 JSON 与提交历史，`map.md` `Not yet specified` 临时目录冲突项继续跟踪）。
- **新会话接法**：若用户新会话第一句就是回「OK/按推荐定」或对 D6–D13 某项的修改意见，直接收下处理（用户一次答几项收几项，不重复问）；若用户另开新话题，先响应用户，并把 D6–D13 记在未拍待办里择机续问。

#### 四、已作废、不要再捡起来提议的旧方案清单（防考古误读）

- `BANNED_MODEL_KEYS` / 把 `notes`、`custom_form_reason`、`elements_index` 等历史废字段写进黑名单或反例、页面上点名 `notes`（已改字段白名单 `MODEL-UNKNOWN-FIELD`，词串清零）。
- `model_form="外部引用"`、`source_kind`、`source_ref`、`basis_files`（已拍模型 7 门全结构化、不存来源路径字段）；方案 4 混合分支与通用 `elements` 容器（`map.md:29` 已记违反票 07）。
- 子代理重算覆盖率、判据 7、覆盖率结果段、结果段无效补派/数值复核/补写名额（票 07 已拍删）。
- 让 `criteria-checker` 继续当第 6 步复查子代理、改 `criteria-checker.md` 通用规则适配测评（方向已改为 `general-purpose`，除非用户推翻）。
- 审查包 v2 的 7 节预连接结构、「覆盖项证据卡」拼装条目与 TC 全文（K2 撤回）、`ds[:12]` 与 `_short` 120 字截断简表（C4 拍撤）、正则解析 `diff_paths` 算 `pulled_tcov`（C5 拍撤）。
- 独立「导出豁免核对清单」节与 S2 豁免三问判据专条（C9 拍撤，并入票 09 取舍理由判据）。
- 事后 `git status` 快照比对 + `git checkout --` 还原 + 返回作废报用户（C1 拍撤）；门禁失败 `unlink` 删旧包（C2 拍撤）；方案 JSON 工作区脏退 2 拒发（C3 拍撤）。
- prompt 禁读六份 JSON、禁翻技能目录、「旧条目只在直接矛盾时顺带指出」封口（C10 拍撤）；「`.json` 字样 0 次」「禁 `<`/`>` 字符」断言（C11 拍撤）。
- 把「TC≤10 免复检」阈值保留为推荐（C12 已认可砍，改为有回改就复检；正式写票 03/10 时按用户已答记录）。

#### 五、用户对 D6–D13 拍板后，新会话的执行顺序

1. **落盘决策到地图与对应票**（标「用户已答/已拍」；未解锁票**只写 `## Comments`**，不写 `## Answer`、不改 `Status`）：
   - `map.md`：Notes「旧图继承与废弃」可复用项里涉及第 6 步复查子代理的部分更新为 `general-purpose`（工具不锁只读、prompt 只读声明、返回契约按 D11），注明 `criteria-checker` 及其只读硬锁继续用于 coding-workflow 其它设计审查、不在第 6 步测评复查使用；`Not yet specified` 中「子代理 `model` 规则是否延续现行」若 D6 已拍则把 model 部分从该条移除（效果验收指标部分保留到票 03）；`当前进度与跨会话接续` 节同步状态；`资产与材料` 原型指针更新到 v3。
   - 票 03 `## Comments`：记 D6–D13 中用户已答方向（子代理 `general-purpose` 与 `model` 口径、brief+diff 双文件交付、判据路径给法、prompt 禁执行与无 git 兜底、返回格式含复检销项/两非阻塞栏/无 Strengths 无 Minor 延后/全过回「判据核对通过」、复检触发有回改即复检、复检上限后不 park 放行报用户、不建 ledger、临时文件清理方向、区间校验保留与无 git 退化仍待本子问题 1 定）——写明属用户在票 02 支线提前拍的方向，待票 03 解锁细化剩余子问题并写 `Answer`。
   - 票 11 `## Comments`：记 D7/D8/D9 与 C1–C11 中归它管的部分（审查包瘦身为 task brief 四段、brief+diff 并列双文件、三路径给法、无证据卡无 DEC 摘录无 report、判据文件路径给法、正向路径断言、砍信息封锁；波及半径本身仍归票 10）。
   - 票 10 `## Comments`：记 C12（用户已认可砍「TC≤10 免复检」阈值）与 C5/D9（关联计算走两版 JSON 引用字段，具体波及层数/同组边界/恢复细节仍待票 10 定）。
   - 票 09 `## Comments`：记 C9 已拍（豁免/排除/不可行理由成立统一归「取舍有记录与理由成立」语义判据，不另立豁免 S2 平行判据）。
   - 票 02：把「`excluded_reason` 字段去留（C9 后仍需字段层决定）」列入子问题 4 剩余待拍项；票 02 其余未拍字段题与子问题 5 题继续按一次一题推进。
2. **重写原型出 v3 并真实跑给用户看**（不改 `plugin/`）：
   - 新建干净的 v3 生成模块与展示脚本（文件名英文下划线，例如 `packet_v3_proto.py`、`build_packet_v3_demo.py`，放在 `.scratch/test-design-redesign/prototype-7tech/`；不要再用 `packet_proto.py` 的旧 v2 函数拼装），输出静态 `packet-v3-format.html` 与 `packet-v3-format.md`。
   - 严格按用户原型规则：**穷举场景（允许与拒绝分开）**、全部结果用真实代码/子进程跑 git 与生成器得出、给真实数字与文本原文、**静态无按钮无 input**（`<details>` 仅作辅助折叠完整材料）、脚本过语法检查、全页与脚本正文**无码点 > U+FFFF 且 U+FE0F 为 0**（用 `grep -nP '[^\x00-\x{FFFF}]|\x{FE0F}'` 核验）。
   - v3 场景建议至少覆盖：机械门禁不过拒发（退非 0、不生成新包、**不删除预先放好的旧文件**以实证 C2）、区间非法/非祖先/空区间（对齐 SDD 退码校验）、方案 JSON 工作区有未提交改动但正常生成（实证 C3）、首轮全量（`BASE` 无方案条目，brief 模式正确）、区间增量（改动/关联波及/删除分组清单正确且不含条目全文）、复检（`FIX_BASE..HEAD` 新文件名不覆盖旧 diff、prompt 含上一轮问题清单原文与销项要求）、源码或依据文件改动进入不限路径原始 diff 且能看到 `-` 旧行（实证 D7）、中文与带空格路径正常显示不转八进制、brief 中测试依据与源码仅路径无摘录（实证 K4）、DEC 无五栏摘录（实证 K5）、prompt 正向路径断言通过且无截断函数（可在脚本中 grep 确认无 `ds[:12]`/`_short` 残留）。
   - 原型给用户审的同时或审完后（按用户节奏），回到第一节列出的票 02 剩余子问题（字段小项、`excluded_reason` 字段去留、子问题 5 读写与工具兼容）**每次只问一个问题、给推荐答案**，票 02 全部子问题定完才写 `## Answer` 关票（本 session 只 resolve 一张票）。

#### 六、长期操作纪律提醒（新会话必守）

- **git 与分支**：wayfinder 阶段内不逐票 `git commit`、不 push（整张地图完成后阶段结束才本地一次提交）；**绝不**对 `.scratch/test-design-redesign/` 执行 `git checkout --`、`git clean` 或删除操作（`map.md:47` 专门警告）；主工作目录始终停在 `main` 不切分支；提交信息不加任何 `Co-Authored-By` / AI 署名。
- **改动边界**：地图阶段不改 `plugin/`、根 `GLOSSARY.md`、`.claude/plugins/cache/`、本机 `.agents` 安装副本、第三方 `superpowers`、`evals/**/runs/`；跨仓库 `C:/Study/skill-up/skills/skill-upper` 只在正式阶段改。
- **提问与判断**：每次只问一个问题、等回答再问下一个、给推荐答案（用户一次答了多题记下已答部分接着问）；成本/篇幅/文件数/耗时永不作选型理由，不写时间估算；用户想法默认是讨论设想除非明说定案（本快照二、四节标明已拍的除外）。
- **文件与字符**：改文件先 Read 再用 Edit/Write（向长文件末尾追加时务必先 `tail -n 1` 核实真实最后一行作 `old_string` 锚点——本 session 曾因拿中间段末尾做锚点导致插入位置颠倒，已修正，新会话勿重蹈）；命令路径写全；新脚本文件名用英文（Python 下划线）；正文/注释/提交信息不出现码点 > U+FFFF 或 U+FE0F（grilling 模板里的 emoji 符号不要带进文件与回答）。
