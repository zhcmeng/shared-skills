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
