# 编号在 test-case-design 内自管

Type: grilling
Status: resolved

## Question

六个 JSON 化以后，编号（写条目前取号 `issue`、编号检查 `check`、用例目录名派生 `names`）放哪里做：改通用技能 `numbering-manager` 让它读 JSON，还是 `test-case-design` 自己的脚本直接读 JSON 管编号？产出目录还要不要放 `numbering.json`？

## Answer

用户在 Q12 明确回答「OK」确认推荐方案：

1. **收进 `test-case-design` 自己的脚本，直接读六个 JSON 的编号字段（`id`）；不改 `numbering-manager` 技能本身。**
2. **取号与概览**：`test-case-design` 脚本提供子命令（如 `issue`、`overview`，命令名设计阶段定）直接扫六个 JSON 中该系列最大号往下发号，不依赖 `numbering-manager` 从 Markdown 标题/加粗/表栏认「定义处」。
   - 编号规则沿用：`TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`；发号不跳号、删掉的空号不回收（空号检查容忍）；编号在生存周期内不改；`DEC` 例外必须 1 起连号（跨 `user_decisions` 与 `model_decisions` 两个数组连续）。
   - 编号技能只读不写产出条目的原则改为：`test-case-design` 发号子命令也只读盘上 JSON 算最大号并打印建议号，不替主模型写条目；模型拿到号写进 JSON，取多了不占号。
3. **编号检查并入「一次查完」的检查脚本**：条目定义直接从 JSON 的 `id` 字段读，悬空引用同时查结构化引用字段与文本中引用的编号（按各前缀规则查，不误报普通文本数字）。
4. **用例目录名由脚本直接算出，不手抄、不存进 JSON**：六个 JSON 里没有「用例目录名」字段（与原型格式一致）；脚本按既有规则 `tp<规程号两位>-<规程内位次两位>-TC-<用例号>-<英文名>`（位次按该 `TP` 的 `ordered_tc_refs` 顺序数，一位数补零；规程数或用例数达三位数时整套一起改三位；同一 `TC` 出现在两条规程则各算各的名字；`脚本` 类规程不生成评测目录名或按原批次规则处理——具体批次口径跟票 03 `batches` 对齐）直接计算，通过脚本子命令输出到 stdout 或审核/落成材料文件，供后续落成与检查使用。不再让模型调 `names` 后把名字手抄进表格栏。
5. **`numbering.json` 精简、不强制复制进产出目录**：去掉 `documents`（`.md` 文件名列表）和 `define`（`headings`/`bold`/`table_columns` 等 Markdown 定位方式）这些只在 Markdown 下有用的配置；默认编号系列与前缀规则内置在 `test-case-design` 脚本/技能自带配置里，**第 0 步不再要求把 `numbering.json` 复制进产出目录**。项目已有自己的编号前缀惯例时，仍允许在产出目录放一份精简的项目配置文件（只声明额外前缀系列，配置 schema 由详细设计定），不强制。
6. 悬空引用检查中，原 `numbering.json` 的 `dangling_documents`（Markdown 文件）概念随之取消，改为按六个 JSON 内的引用字段与文本编号检查。

## 追加订正（票 08 定稿后统一核对，保留上方原记录）

用户在本次「OK，继续」批准整套调整时确认以下三条对上方第 2、3、4、6 点的细化/订正，实施与后续票据以本段为准：

1. **`issue` 只读发号但不得回收删掉的空号（上方第 2 点「扫六个 JSON 中该系列最大号往下发号」补水位规则）**：条目被合法删除后，若只读当前六个 JSON 的 `id` 最大值，删掉最大号那条就会把旧号再发出去（违反上方「删掉的空号不回收、编号在生存周期内不改」）。定死只读取号水位（仍不写文件、不强放 `numbering.json`）：
   - `TM-`/`TCOV-`/`TC-`/`TP-`/`DATA-`/`ENV-` 某前缀下一号 = `max(A, B) + 1`，其中 `A` 为当前六个 JSON 中所有 `id`（及 `coverage_map.tcov` 等冗余编号引用字符串）里该前缀的最大号，`B` 为 `Decision Basis.json` 全文（含 `decision`/`alternatives`/`rationale` 文本，做区间展开）里出现的该前缀编号最大值（删条目按规则须记 `DEC`，历史 `DEC` 里留有旧编号痕迹，借此把已用号水位保住，无需在产出目录存状态文件）；
   - 两处都还没有该前缀编号时从 `1` 起发；
   - `DEC-` 例外：按跨 `user_decisions`+`model_decisions` 连号规则取当前最大 `DEC` 号 + 1（`DEC` 本身只增不改、不删，天然不回收）。
   - 边界说明：若用户手工清空 `Decision Basis.json` 或跳过记 `DEC` 删掉了最大号且未留任何文本痕迹，无状态脚本无法凭空知道历史号——因此生产端规则同时保留「删条目须在 `DEC` 写明删了哪些编号」作为取号水位的事实来源，并在 `overview` 输出里打出当前采用的 `A`/`B` 水位供核对。
2. **文本编号悬空检查同步 B5 豁免 `Decision Basis.json`（订正上方第 3、6 点字面范围）**：上方「文本中引用的编号（同时查文本）」与「六个 JSON 内的引用字段与文本编号检查」统一按票 08 定稿的 B5 口径执行——**其余五份 JSON 的文本编号与结构化引用字段都查悬空；`Decision Basis.json` 整份豁免「提到的编号必须在当前六个 JSON 有定义」检查**（保留其自身 `DEC-n` 格式、1 起连号、`source` 枚举与只增不改检查），废止 `SKILL.md:239` 的禁删编号回避限制。区间展开与正则沿用编号边界规则（防 `TC-5` 误中 `TC-50`）。
3. **用例目录名 `names` 规则收口（已按票 03 第 1 题最终拍板更新，上方第 4 点括号「具体批次口径跟票 03 `batches` 对齐」作废）**：`batches` 顶层键已整体废除，六个 JSON 里只有 `procedures`。`names` 直接按 `procedures[].executor` 计算并输出 JSON 数组（stdout 或 `--out <文件>`，写进临时/落成材料，不进通用六份 JSON），每 TP 一项固定为 `{"tp_ref": ..., "executor": ..., "dir_name": [...]}`：`executor == "脚本"` 时 `dir_name` 为 `[]`（空数组），`控制器`/`子代理` 时 `dir_name` 为按 `ordered_tc_refs` 执行顺序排列的目录名字符串数组。每个目录名格式 `tp<规程号段>-<位次段>-TC-<用例号>-<english_name>`：前两个数字段统一补零宽度 `W = max(2, len(str(M)))`（`M` 为最大 TP 数字号与单 TP 最大 `len(ordered_tc_refs)` 的较大者，99 以内两位、到 100 整套三位，字典序 == 执行顺序）；位次从 1 按 `ordered_tc_refs` 顺序数；`TC-<用例号>` 不补零（如 `TC-42`）；`<english_name>` 取 `TC.english_name` 原样；同一 `TC` 被多条规程排到时各算各名。
