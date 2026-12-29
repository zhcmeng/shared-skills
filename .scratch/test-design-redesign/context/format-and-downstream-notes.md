# test-case-design 测评方案改为 JSON 源：只读事实盘点

盘点日期：2026-12-29。本次为只读盘点，未修改仓库任何代码、文档或测试；唯一写入文件是本文件。
路径约定：下文所有路径均为绝对路径，行号均为文件内 1 起始行号。`test-case-design` 技能根目录指 `C:/Study/shared-skills/plugin/skills/test-case-design`。

---

## 一、六份文档的结构、块格式、表头与编号引用

### 1.1 文件名与通用规则

- 六份中文名与英文文件名一一对应，文件名固定用英文、正文用中文：
  - `Test Model Specification.md`（测试模型规格说明）、`Test Case Specification.md`（测试用例规格说明）、`Test Procedure Specification.md`（测试规程规格说明）、`Test Data Requirements.md`（测试数据需求）、`Test Environment Requirements.md`（测试环境需求）、`Decision Basis.md`（决策依据）（`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:5-16`、`C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md:10-23`）。
- 编号前缀：`TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-` 七类（`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:46-54`）。除 `DEC-` 要求 1 起连号外，其余编号不回收空号（`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:56`）。
- 英文名：除 `Decision Basis.md` 外每条条目都要有英文名，形制 `小写字母起头，只含小写字母、数字、下划线`，不带编号；模型与规程紧挨「唯一标识符」写（加粗字段或两列表行），覆盖项/用例/数据项/环境项写在宽表「唯一标识符」右边一栏；两张对应表不加英文名栏（`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:62-77`）。

### 1.2 逐份文档的块结构与格式

#### A. `Test Model Specification.md`（模型规格说明）

- 整体组织：一个任务可建多个模型，按模型分组（`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:79-81`）。
- 块 1：每个模型一个标题块（示例写法 `### TM-1 登录状态转移模型`，`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md:55`）。脚本 `doc_blocks` 认「任意级标题行、标题文字以 `TM-` 紧跟数字起头」，块范围从该标题行到下一个任意级别标题前一行（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:1358-1386`）。
- 块 2（模型块内主体）：**加粗字段列表（键值对自由文本，不是宽表）**，六栏：
  - `唯一标识符`（`TM-n`）、`英文名`、`目标`、`风险等级`、`测试策略摘要`、`测试模型`（`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:83-90`；代码常量 `_MODEL_FIELDS` 在 `C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:166`，英文名另由 `_check_block_name` 单独查，`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:350-365,628-631`）。
  - 字段读取方式：正则匹配 `**栏名**：值`（允许 `-`/`*`/`+` 列表前缀）或两列表行 `| 栏名 | 值 |`（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:407-416` 的 `field_values`，以及 `161-162` 的 `NAME_BOLD`/`NAME_ROW`）。
  - **「测试策略摘要」**：位于 `Test Model Specification.md` 每个 `TM-n` 块内的加粗字段，自由文本；内容三件事——用了哪几门测试设计技术、怎么组合、测试完成准则（要求的覆盖率）（模板 `87-88` 行）。执行方式不写在这份里（模板 `88` 行）。覆盖率表的「完成准则要求」栏要照这里抄（模板 `135` 行、`SKILL.md:247`）。
  - **「测试模型」**：位于同一块内，格式**完全自由**——模板写「可用自然语言、形式化语言、表格、图形或其他适当格式，也可直接引用已有的工作产品」（模板 `89` 行）。示例中 TM-1 用 5 列 Markdown 表，表头在 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md:64`：`| 转换 | 起始状态 | 事件 | 结束状态 | 动作与输出 |`，表后跟一段自由文本（`文档示例.md:73`）；TM-2 用无序列表 7 行，每行带技术内编号 `PART-1`～`PART-7`（`文档示例.md:82-90`）。判定表当模型时模板要求表头只写「规则 N」且表后附规则清单（模板 `90` 行）。技术文件里的算例表（如状态表、分类树表、判定表）只是过程简表，不是产出表样（模板 `3` 行；技术文件内的示例表头见 `C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/判定表测试.md:81`、`C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/分类树方法.md:87`）。
  - 「可追溯性」在这个块里**没有加粗字段**：落点是文档末尾的「依据 → 模型」对应表（模板 `91` 行；示例 `文档示例.md:55-90` 无该字段）。
- 块 3：**「依据 → 模型」对应表**，Markdown 表，附在测试模型规格说明末尾（模板 `204-215` 行）。确切表头在 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:210`（示例 `文档示例.md:94`）：

  `| 依据的出处 | 模型编号 | 说明 |`

  - 跨条目编号引用：在「模型编号」栏写 `TM-n`（一个模型照多处依据建就写多行，模板 `214` 行；代码 `C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:677` 允许一格写多个 `TM-n`，如 `TM-1、TM-2`）。「依据的出处」栏写外部依据编号或段落名（示例 `文档示例.md:96-98` 写 `需求 REQ-LOGIN-01` 等）。代码在本文档里找 `TRACE_COLS` 表并按 `TM-` 核对每个模型都进表（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:665-691`，常量 `TRACE_COLS` 在 `71` 行）。

#### B. `Test Case Specification.md`（用例规格说明）

模板规定分四块写（`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:95`）：测试覆盖项清单、测试用例、「覆盖项 ↔ 用例」对应表、覆盖率自检。顶层小节标题须含「覆盖项」「测试用例」「对应表」「覆盖率自检」关键词，多出顶层小节只警告不报错（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:1932-1941`）。

- **块 1：测试覆盖项清单**（宽表）
  - 模板用字段 bullet 说明（模板 `97-105` 行），确切表头见 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md:108`：

    `| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |`

  - 脚本强制表头含齐 `COV_COLS = ["唯一标识符", "描述", "风险等级", "可追溯性"]` 四栏（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:78,722-725`），另单独查「英文名」栏必须在（`764` 行 `check_name_col`）且每行英文名合形制（`368-377` 行）；首格须严格匹配 `TCOV-\d+`（`311-321` 行 `ids_from_rows`；`324-327` 行 `defined`）。覆盖项表行数必须等于编号个数（`729-731` 行）。
  - 跨条目编号引用：**「可追溯性」栏**写 `TM-n`，代码要求非空且至少含一个 `TM-\d+`，且该 `TM` 要在模型文档里有定义（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:734-751`；模板 `105` 行、示例 `文档示例.md:110-116` 如 `TM-1 的转换 T1`、`TM-2 的 PART-2`）。「描述」栏可能带技术内元素编号（如 `T1`、`PART-2`）以及不可行原因（模板 `131` 行、`C:/Study/shared-skills/plugin/skills/test-case-design/references/覆盖率与完成准则.md:21`）。
- **块 2：测试用例**（宽表）
  - 模板用字段 bullet 说明（模板 `107-119` 行），确切表头见 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md:122`：

    `| 唯一标识符 | 英文名 | 目标 | 风险等级 | 前置条件 | 输入 | 预期结果 | 判据落在哪一层 |`

  - 脚本只强制表头含齐 `CASE_COLS = ["目标", "输入", "预期结果"]` 三栏（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:81,754-757`），并要求这三栏逐格非空（`775-780` 行）；首栏必须叫「唯一标识符」（`758-762` 行）；必须有「英文名」栏（`765-766` 行）；「判据落在哪一层」栏可缺（缺只 warn，`804-807` 行），存在则每格取值须以 `落在输出上` 或 `要读执行过程` 起头且非空（`87-88,380-399,791-803` 行）。`风险等级`、`前置条件` 按模板「需要时写」「可全篇统一说明一次」不强制在表头（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:79-80` 注释；测试夹具 `C:/Study/shared-skills/tests/test-case-design/test_check_docs.py:69` 也不含「前置条件」列）。用例表行数须等于 `TC-` 编号个数（`784-786` 行）。
  - 跨条目编号引用：**「前置条件」栏**可引 `DATA-n`、`ENV-n` 编号，或写「先执行 TC-1」引 `TC-n`（模板 `116` 行；示例 `文档示例.md:124-128`）；**「输入」栏**引 `DATA-n` 编号指代数据（模板 `117` 行；示例 `124-130` 行）。用例的「可追溯性」不在这张表里，由对应表承接（模板 `115` 行）。
  - 表外自由文本：用例表之外允许写「公共前置条件」段（非表格行含字面「前置条件」二字，延续到空行/标题/表格行前），`review_prep.py` 会把这些段作为预筛输入（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/review_prep.py:267-300` 的 `_public_preconditions`；`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:79` 注释「前置条件可以全篇统一说明一次」）。模板正文未专门定义这个段落的写法。
  - 示例 `文档示例.md:148` 的注：自检脚本按「表头含目标、输入、预期结果」找用例表，一条用例一张两列窄表认不出来，会报「一个 TC- 编号都没有」。
- **块 3：「覆盖项 ↔ 用例」对应表**（Markdown 表）
  - 模板 `217-226` 行，确切表头在 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:219`（示例 `文档示例.md:136`，示例里的三级标题叫 `### 对应表`，`文档示例.md:134`）：

    `| 覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号 |`

  - 脚本常量 `MAP_COLS`（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:72`），靠 `pick(parsed, MAP_COLS)` 全篇找表（`810` 行），不依赖小节标题文字；`check_sections` 只要求有个含「对应表」的顶层 `##` 标题（`1936-1938` 行），缺了只是 warn 或 err 取决于 `check_case` 810-813 行（缺表报错）。
  - 跨条目编号引用：
    - 「覆盖项编号」栏：整格严格 `TCOV-\d+`（`820` 行）。
    - 「覆盖它的用例编号」栏：多个用例编号用顿号隔开写 `TC-n`（模板 `224` 行；代码 `834` 行 `re.findall(r"TC-(\d+)", covered)`，并核对每个 `TC` 有定义处 `842-845` 行）；判为不可行、已剔除的写「不可行」（可接原因，但代码认「含 `不可行` 且不含任何 `TC-\d+`」才算不可行，`701-713` 行 `infeasible_covs`、常量 `INFEASIBLE = "不可行"` 在 `76` 行）；还等着补用例的**留空**（留空按 `847-851` 行 `rep.err` 报「对应表留空 N 行」——模板 `226` 行与示例 `146` 行说「空着的行就是覆盖率自检要看的地方」「留空表示没有用例覆盖」，代码同样把它当错误报，只是措辞是「回第 4 步补用例」）。既无 `TC` 又无「不可行」也报错（`835-841` 行）。
    - 有定义处却没被任何覆盖项引用的 `TC` 报「孤儿用例」（`856-858` 行）；覆盖项未进对应表和对应表列了不存在的 `TCOV` 都报错（`852-855` 行）。
- **块 4：「覆盖率自检」**（顶层小节 + 六列表）
  - 模板 `121-135` 行；小节标题按正则 `^#{2,}\s*[^\n]*覆盖率自检[^\n]*$` 切出（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:874-885` 的 `coverage_block`，常量 `COVER_HEAD = "覆盖率自检"` 在 `108` 行），切到下一个 `^##` 为止。
  - 确切表头在模板 `125` 行与示例 `152` 行（`COVER_COLS` 在 `check_docs.py:109-110`）：

    `| 技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T | 完成准则要求 |`

  - 六栏都强制非空（`check_docs.py:1151-1158`）。空数据行（只有块和六栏表头、无数据）放行并报「覆盖率自检表暂无数据行」（`1131-1133` 行）。
  - 跨条目编号引用：「覆盖项编号」栏写 `TCOV-n` 或范围 `TCOV-a～TCOV-b`（全角 `～`/半角 `~` 都认；多段用顿号或中英文逗号分隔；跨过已删空号时不许写范围要逐个列；展开逻辑 `expand_cover_ids` 在 `888-914` 行，常量 `COVER_ID`/`COVER_RANGE` 在 `112-113` 行）。覆盖率栏正则 `(\d+)÷(\d+)＝(\d+(?:\.\d)?)%`（全角 `÷` 与 `＝`，`119` 行 `COVER_CELL`）；`T`、`N` 与对应表覆盖数及算式逐行核对（`1159-1214` 行）。「完成准则要求」栏照抄 `Test Model Specification.md` 的「测试策略摘要」里该门技术那一条（模板 `135` 行；代码只查非空，不查与策略摘要文本一致）。覆盖项清单里有条目没进任何一行时只 warn（`1222-1226` 行）。

#### C. `Test Procedure Specification.md`（规程规格说明）

- 每条规程一个标题块：标题须以 `TP-n` 起头，标题以 `TP-` 开头但没紧跟数字/或带序号前缀会报错（模板 `143` 行；`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:1268-1275` `proc_cases`、`1284-1307` `_check_proc_subheadings` B18：TP 标题之后更深一级子标题会截断块，报错；`C:/Study/shared-skills/plugin/skills/numbering-manager/scripts/numbering.py:701-726` `find_procedures`）。`check_docs.py` 用 `doc_blocks(text, "TP-")` 按任意级标题切块（`1358-1386`）。
- 规程块内主体：**两列窄表**（左栏字段名、右栏值）或加粗字段列表，两种写法都认（`field_values` 正则 `1414-1416` 与 `NAME_ROW` `162`；模板 `68` 行、`142` 行说「写进那张两列表里」）。示例 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md:163-173`（TP-1）与 `177-187`（TP-2）实际是两列表，表头行 `| 唯一标识符 | TP-1 |`（163、177 行），分隔行之后是 10 行字段：`英文名`、`目标`、`风险等级`、`执行器`、`改动文件`、`启动`、`有序执行测试用例`、`与其他规程的关系`、`停止与结束`。
  - 注意实现细节：`field_values` 的正则 `^\|\s*栏名\s*\|\s*([^|]*?)\s*\|\s*$` 不跳过表头行，所以示例里表头行 `| 唯一标识符 | TP-1 |` 同时也被当成「唯一标识符」字段行读出 `TP-1`。
  - 模板逐栏定义（模板 `141-150` 行）：`唯一标识符`（`TP-n`）、`英文名`、`目标`、`风险等级`（需要时写）、`执行器`（取值三：`脚本`/`控制器`/`子代理`，后面可带括号说明，每条必填）、`改动文件`（取值二：`只读`/`会写`，每条必填）、`启动`、`有序执行测试用例`、`与其他规程的关系`、`停止与结束`。
  - 脚本逐块强制检查字段 `_PROC_FIELDS = ["唯一标识符", "目标", "启动", "有序执行测试用例", "与其他规程的关系", "停止与结束"]`（`check_docs.py:169-170,1480-1486`），另单查英文名（`1482-1483`）与执行器/改动文件取值（`1488-1516`）。
- 块内跨条目编号引用：
  - **「有序执行测试用例」栏**：`TC-n` 的有序列表（顿号/逗号/编号列表分隔，可带括号说明；括号内 TC 编号会被 `_strip_order_parens` 剥掉不算位次，`check_docs.py:1235-1248,1277-1280` 与 `numbering.py:729-753` 同一规则，注释互指须同步，`numbering.py:732-733`）。这一栏就是用例到规程的追溯落点，规程不另出对应表（模板 `148,228` 行）。加粗字段写法 `**有序执行测试用例**：...` 或两列表行写法 `| 有序执行测试用例 | ... |` 都认（`check_docs.py:1230-1232` `PROC_ORDER_FIELD`/`ORDER_BOLD`/`ORDER_ROW`）。B8 要求每条用例至少排进一条规程，同一规程重复列报错（`SKILL.md` 侧、`check_docs.py:1572-1580` 见 `check_proc` 段落）。
  - 「启动」栏可引 `ENV-n`、`DATA-n` 编号（模板 `147` 行；示例 `170,184` 行）；「停止与结束」「与其他规程的关系」可引 `DATA-n`/`TP-n`（示例 `172,187` 行）。整个 TP 块出现过的 `TC-` 会被 `proc_cases` 收进 `mentioned`（`1276` 行）仅供兼容，不作为排进去的依据（B8 以 `order` 为准）。
- **「各批落到哪」小节**（附在测试规程规格说明末尾）：
  - 小节标题含「各批落到哪」（`batch_block` 正则 `^(#{2,})\s*[^\n]*各批落到哪[^\n]*$`，`check_docs.py:864-871`，常量 `BATCH_HEAD` 在 `128` 行）。
  - 内部 Markdown 表，模板表头在 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:156`（示例 `文档示例.md:191`）：

    `| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |`

  - 脚本只强制表头含齐 `BATCH_COLS = ["批次", "规程", "落到哪"]`（`check_docs.py:129,1037-1041`）；当表头有「执行器」栏时逐行查 B11：行恰一条 `TP`、同一 `TP` 不占多行、不跨脚本批/评测批、`落到哪` 非空、行执行器与规程块内「执行器」一致（`1064-1098` 行）；评测批（执行器 `控制器`/`子代理`）行必须填「用例目录名」且与编号技能派生名逐项一致，写了目录名的脚本批行也同样比对（`925-1012` 行；常量 `CASE_DIR_COL = "用例目录名"` 在 `135` 行，`EVAL_EXECUTORS` 在 `136` 行）。
  - 跨条目编号引用：「规程」栏写 `TP-n`（`1053,1073` 行）；「用例目录名」栏内嵌由编号技能 `names` 派生的目录名 `tp<规程号两位>-<位次两位>-TC-<用例号>-<英文名>`（模板 `162-171` 行；正则 `CASE_DIR_RE` 在 `check_docs.py:158`）。

#### D. `Test Data Requirements.md`（数据需求）

- 主体一张 Markdown 宽表，模板用字段 bullet 说明（模板 `173-183` 行），确切表头见 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md:202`：

  `| 唯一标识符 | 英文名 | 描述 | 重置需求 |`

- 脚本 `check_flat` 对数据/环境这两份**栏位写死**：表头必须含 `DATA_COLS = ["唯一标识符", "描述", "重置需求"]`（`check_docs.py:68`）并含「英文名」栏，**多出任何其它栏都报错**「多出模板没有的栏」（`1654-1659` 行）；每行所有栏非空（`1662-1668` 行）；行数等于编号数（`1660-1661` 行）。
- **表下自由文本段**：模板 `182` 行规定「一条数据项要是不是文件、而是一段文字（接进消息里的那类），描述栏写『正文见下面』，正文另起一段写在表下面，段首标出编号」。`check_flat` 不解析、不校验这段表下正文与描述栏的对应关系（全脚本无「正文见下面」字样）。
- 跨条目编号引用：数据需求本身不引用别的编号；引用方是用例的「前置条件」「输入」与规程的「启动」等栏（模板 `116-117,147` 行）；`check_docs.py:2330-2333` 在 `CASE_DOC` 与 `PROC_DOC` 全文里扫 `DATA-` 编号，判数据项是否被引用（未引用只 warn，`1643-1647` 行）。

#### E. `Test Environment Requirements.md`（环境需求）

- 主体一张 Markdown 宽表，确切表头见 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md:211`：

  `| 唯一标识符 | 英文名 | 测试环境项 | 描述 |`

- 同走 `check_flat`，栏位写死 `ENV_COLS = ["唯一标识符", "测试环境项", "描述"]`（`check_docs.py:69`）+ 英文名栏，多一栏少一栏都报错（`1654-1659` 行）。
- 模板 `200` 行说第 0 步判下的测试运行环境头两条「来源记 `技能定的`」，但这两份宽表的表头里**没有「来源」栏**，代码也不查来源栏（`1654` 行禁止多栏，多一个「来源」栏反而报错）。模板 `244` 行的「依据的来源」是决策依据表的栏，不是环境表的栏。
- 跨条目编号引用：由用例「前置条件」与规程「启动」栏引 `ENV-n`（模板 `116,147` 行；示例 `124,170,184` 行）；`check_docs.py:2333` 扫描 `ENV-` 引用判孤儿（warn）。

#### F. `Decision Basis.md`（决策依据）

- 整体：分两块写，模板写死块名 `## 用户决策` 与 `## 模型决策`（`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:246-255` 表格在 `250-253` 行）；「用户决策」块放「依据的来源」栏写着 `用户给的` 的条目、**可直接改**；「模型决策」块放其余（`技能定的`、`从测试项推的`）、**只增不改**；一条用户决策都没有时第一块整块不写（模板 `263` 行）。
- 块的识别方式（代码事实）：`check_docs.py` 的 `sections(text)` 只用正则 `^(##\s+[^\n]*)$` 按**二级标题**切块（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:1676-1686`），所以正式文档里两块必须是 `##` 级标题，写成 `###` 不会被切出来，表会落在 `## 一、决策依据` 等标题底下，被 `check_decision_blocks`（`1689-1722` 行）判为「不在两块里」报错。`check_decision_blocks` 对标题的认定是**子串匹配** `USER_HEAD in title or MODEL_HEAD in title`（`1702` 行），不要求标题恰等于块名，也不检查两块谁在前、不强制「用户决策」块必须存在（只查：决策表在不在两块之一内、用户决策块里是否只含 `用户给的`、模型决策块里是否混入 `用户给的`）。
- 两块内部的表：表头完全相同，模板表头在 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md:236`（示例 `文档示例.md:23,32`）：

  `| 唯一标识符 | 在哪一步 | 决定 | 考虑过的其他做法 | 依据 | 依据的来源 |`

  - 脚本常量 `DEC_COLS` 在 `check_docs.py:99`；**多一栏报错**（`1866-1869` 行）、**空栏报错**（`1875-1879` 行）、行数必须等于 `DEC-` 编号个数（`1900-1901` 行）；「在哪一步」须匹配 `^第 [0-6] 步$`（`1725,1886-1889` 行）；「依据的来源」须属于 `技能定的` / `从测试项推的` / `用户给的` 三值之一（`1724,1890-1894` 行；常量 `_DEC_SOURCES`、`USER_SRC` 在 `1724`、`102` 行）。
- 块首说明句：模板 `257-261` 行与示例 `文档示例.md:21,30` 要求两块开头各写一句说明文字（用户决策块那句模板给了固定引文，`259` 行）。代码不检查这两句说明是否存在。
- 跨条目编号引用：
  - 「决定」栏可写 `DEC-n` 订正引用（示例 `文档示例.md:45` 的 `订正 DEC-11`）、可引 `TC-n`、`DATA-n`、`TP-n` 等；「依据」栏可引 `DEC-n`（示例 `文档示例.md:38` 写 `DEC-1 定下的完成准则`）或外部事实。
  - 代码对「决定」栏有两条 B20 窄检查（正则匹配单元格内自然语言）：`_check_decision_ranges`（`check_docs.py:1726-1763,1898`）匹配 `共 N 条 TC-a 至 TC-b` / `TC-a 至 TC-b 共 N 条` / `DATA-a 至 DATA-b 共 N 条` 并校验跨度条数；`_check_decision_order`（`1732-1736,1766-1848,1899`）在「决定」格出现 `顺序为：` 且同格恰一个 `TP-n` 时，解析括号内 `TC` 序列并与该 TP 的「有序执行测试用例」逐项比对。这些都是对「决定」自由文本格的隐式格式依赖。

### 1.3 问题中点名的六个块的位置速查

| 点名块 | 所在文档 | 所在节/位置 | 格式 |
|:---|:---|:---|:---|
| 测试策略摘要 | `Test Model Specification.md` | 每个 `TM-n` 模型块内的加粗字段 | 自由文本（`文档模板.md:87-88`） |
| 测试模型 | `Test Model Specification.md` | 每个 `TM-n` 模型块内的加粗字段后的本体 | 自由格式：自然语言/表/列表/图/引用均可（`文档模板.md:89-90`；示例表格 `文档示例.md:64`、列表 `84-90`） |
| 覆盖项清单 | `Test Case Specification.md` | `## 测试覆盖项`（模板四块之一） | 5 列宽表 `唯一标识符\|英文名\|描述\|风险等级\|可追溯性`（示例 `文档示例.md:108`） |
| 覆盖项 ↔ 用例对应表 | `Test Case Specification.md` | 文档末尾对应表小节 | 3 列表 `覆盖项编号\|覆盖项描述\|覆盖它的用例编号`（模板 `219`） |
| 覆盖率自检 | `Test Case Specification.md` | 顶层 `## 覆盖率自检` 块 | 6 列表 `技术（档位）\|覆盖项编号\|覆盖项总数 T\|已被用例覆盖 N\|覆盖率 N÷T\|完成准则要求`（模板 `125`） |
| 决策依据的用户决策 / 模型决策两块 | `Decision Basis.md` | 两个 `##` 级标题块 `## 用户决策`、`## 模型决策` | 各含块首说明段 + 6 列表 `唯一标识符\|在哪一步\|决定\|考虑过的其他做法\|依据\|依据的来源`（模板 `236,250-253`） |

### 1.4 `文档示例.md` 实际条目片段

- 覆盖项与用例片段（`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md:110,124`）：

  `| TCOV-1 | send_code_for_registered_phone | 有效转换 T1：提交已注册手机号后下发验证码 | 高 | TM-1 的转换 T1 |`

  `| TC-1 | registered_phone_gets_code | 验证已注册的手机号能取到验证码 | 高 | ENV-1 就位，浏览器停在测试环境的登录页；DATA-1 里那个已注册号未被锁定 | 在手机号框填入 DATA-1 的已注册号，点「获取验证码」 | 提示「验证码已发送」；ENV-2 的沙箱登记到一条发往该手机号的短信；页面转到验证码输入框 | 落在输出上 |`

- 规程窄表片段（`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md:163-173`）：TP-1 的表头是 `| 唯一标识符 | TP-1 |`，随后 10 行两列表（`英文名`、`目标`、`风险等级`、`执行器` 脚本、`改动文件` 会写、`启动`、`有序执行测试用例` `TC-1、TC-2、TC-5、TC-6、TC-7`、`与其他规程的关系`、`停止与结束`）。

- 决策依据片段（`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md:25,34`）：

  `| DEC-1 | 第 0 步 | 测试完成准则取 100%：识别出的覆盖项全部要有用例覆盖 | 只做高风险那几条；…… | 项目测试计划给的口径是「关键路径覆盖率 100%」，登录属关键路径 | 用户给的 |`

  `| DEC-3 | 第 1 步 | 主模型用状态转移测试 | 判定表测试；…… | 测试依据给的本身就是一张状态图 | 从测试项推的 |`

### 1.5 示例与正式文档的几处差异（事实）

- 示例是合并文件，六节标题写为 `## 一、决策依据`、`## 二、测试模型规格说明` 等（`文档示例.md:15,53,102,159,200,209`），决策两块的标题在示例里降到 `### 用户决策`、`### 模型决策`（`文档示例.md:19,28`）。正式产出里必须升回 `##`；`C:/Study/shared-skills/tests/test-case-design/test_example.py:62-81` 的 `split_example` 在拆分时用 `re.sub(r"^#+ ", ...)` 去掉一层 `#` 并删掉 `注：` 行，生成六份临时文档连同 `numbering.json` 喂给 `check_docs.py` 要求零错零提示（`11,84-107` 行）。
- 示例 TP 窄表把「唯一标识符」放表头行（`文档示例.md:163`），代码靠正则同时匹配表头行与数据行才能读到它。
- 示例 `文档示例.md:11` 的注：自检脚本按 `DATA-…`/`ENV-…` 前缀认编号，跟随项目自己的编号惯例改前缀会报「一个编号都没有」——对应 `check_docs.py` 里 `DATA-`/`ENV-`/`TM-`/`TC-` 等前缀硬编码在正则里、不走 `numbering.json` 配置（`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py:620,695-714,725,781,2302,2332-2340`；测试用例见 `C:/Study/shared-skills/tests/test-case-design/test_check_docs.py:397-399`）。

---

## 二、下游谁读这六份文件

### 2.1 仓库内脚本（解析 Markdown 表格/字段）

- **`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py`**（2361 行，机械检查器）：脚本解析 Markdown。
  - 文件名常量 `MODEL_DOC`/`CASE_DOC`/`PROC_DOC`/`DATA_DOC`/`ENV_DOC`/`DECISION_DOC` 与列表 `DOCS`（`52-58` 行），全部按固定英文文件名在产出目录根下 `root / name` 读取（`2274-2285` 行），缺一份报「缺这份文档」。
  - 表头列名常量与解析函数见第 3 节 3.1。主流程在 `main()`（`2231-2357` 行）逐份调用 `check_model` `617`、`check_case` `717`、`check_coverage` `1112`、`check_sections` `1932`、`check_proc` `1460`、`check_flat` `1631`（数据与环境）、`check_decision` `1850`，外加全局 `_check_chars` `1944`、`_check_duplicate_defs` `1966`、`_check_name_unique` `2030`、`check_words` `1919`。
  - 调用外部编号技能：`numbering_check` `560` 与 `numbering_names` `589` 通过子进程跑 `C:/Study/shared-skills/plugin/skills/numbering-manager/scripts/numbering.py` 的 `check` 与 `names`（路径常量 `NUMBERING` 在 `61-62` 行）；六份不齐时跳过编号检查与目录名比对（`2291-2296` 行）。
  - `--rules` 输出（`print_rules` `2083-2228` 行）把「脚本认哪些文件名、节标题、表头、取值」原样打出，供第 6 步主流程写进 `rules.txt` 给 `criteria-checker`（`SKILL.md:142,212`）；输出内容引用 `DOCS`、各 `*_COLS`、`COVER_HEAD`/`BATCH_HEAD`/`USER_HEAD`/`MODEL_HEAD` 等常量（`2105-2171` 行）。
- **`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/review_prep.py`**（1314 行，第 6 步只读材料）：脚本解析 Markdown，输出文本给主流程与 `criteria-checker`。
  - 头部 `import check_docs as cd`（`21-22` 行）；`_read_docs`（`36-56` 行）严格按 `cd.DOCS` 顺序以 UTF-8 读六份，缺任一份或非 UTF-8 打原因并返回 `{}`（子命令退 2）。
  - `scan-legacy`（`_cmd_scan_legacy` `59-75` 行）：在六份全文逐行做字面子串查找，输出 `文件名:行号：关键词`。
  - `prefilter`（`_cmd_prefilter` `854-916` 行）：用 `cd.tables`/`cd.pick_all` + `cd.CASE_COLS`/`cd.COV_COLS`/`cd.MAP_COLS`（`866-869` 行）解析 `Test Case Specification.md` 的三张表；`_case_rows`（`303-316` 行，按首格 `TC-\d+`）摊平用例行；`_public_preconditions`（`267-300` 行）扫用例文档里的表外「前置条件」自由文本段；`_tcov_rows`（`613-625` 行）摊平覆盖项行；`_b16_lines`（`633-728` 行）用 `cd.doc_blocks(model_text, "TM-")`（`635` 行）切 TM 标题块、扫块内 `E(\d+)` 与覆盖项表「描述」「可追溯性」栏里的 `E(\d+)` 做对齐候选；`_c2_lines`（`761-771` 行）用 `cd.referenced(decision_text, "TC-")` 扫决策依据全文判断 DEC 是否提到该 TC；`_c8_lines`（`779-843` 行）读覆盖项表与对应表生成 TCOV ↔ TC 对照与弱关联候选。
  - `diff`（`_cmd_diff` `1098-1280` 行）：`rel_to_name` 只映射 `cd.DOCS` 六个路径（`1120` 行），`git diff ... -- ` + `cd.DOCS`（`1131-1135` 行）只看六个文件；对每个变更文件用 `git show` 取新旧全文（`1162-1178` 行），再调 `cd.doc_entries(old_text, old_name)` / `cd.doc_entries(new_text, new_name)`（`1187-1188` 行）按行号区间把增删行归属到条目（`_entry_at` `1072-1077` 行），未归入条目的行进第二段（`1194-1206,1241-1252` 行），输出四段文本。只读、不参与退码门禁（模块 docstring `1-14` 行；`SKILL.md:115,144`）。
- **`C:/Study/shared-skills/plugin/skills/numbering-manager/scripts/numbering.py`**（1347 行，被 test-case-design 与 skill-upper 共用）：脚本解析 Markdown。
  - 按 `config["documents"]` 列出的文件名读文档（`read_documents` `373-385` 行，`root / name`）；解析 Markdown 表格 `split_row` `388`、`tables` `397-418`；按 `define` 里的 `headings`/`bold`/`table_columns` 找定义处 `define_places` `425-458`；`defined` `461`；`referenced` `469`；`cmd_overview` `489` 与 `cmd_issue` `530-553` 按 `defined` 最大号发号；`check_series` `616-661` 查非空、重复、连号、悬空、补零；`find_procedures` `701-726` 按任意级标题切规程块、标题须以 `TP-` 加数字起头；`ordered_refs` `745-753` 从规程块「有序执行测试用例」字段/两列表行提取 `TC-` 顺序；`case_name_map` `756-777` 从表头含 `case_columns` 且含 `name_field` 的宽表首格 `TC-n` 取英文名；`cmd_names` `797-872` 派生评测目录名。
  - `reconcile` 子命令（`cmd_reconcile` `1162-1240`）：`all_document_names`（`884-901` 行）汇总 `documents` + 各系列 `dangling_documents` + `landing.infeasible.document` + `landing.anchors.document`；`load_all_documents`（`904-934` 行）读这些文件，除 `documents` 外的文档缺了也抛 `InputError`（`919-933` 行）；`infeasible_ids`（`993-1015` 行）用 `tables(text)` 读 `Test Case Specification.md` 对应表（`id_column`/`case_column` 栏），`cmd_reconcile` 在 `1200` 行取 `texts[landing["infeasible"]["document"]]`；`reconcile_forward` `1018-1047`、`reconcile_backward` `1050-1063` 在六份文档里找定义处、在成品全文（`blob`）里用 `finished_pattern`（`937` 行起，连字符或下划线均可、不补零）正反核对编号；`check_anchor_refs`（`1207-1213` 行）用锚点文档（落地方案）做引锚核对。
- **`C:/Study/shared-skills/checks/verify.d/90-test-case-design.sh`**：`50-60` 行循环执行 `tests/test-case-design/test_*.py`；`66-71` 行若本机有 `skill-up` 则对 `evals/*/*.yaml` 逐份跑 `skill-up validate`（只校验 YAML 配置，不读六份）；`86-93` 行禁止在 `plugin/skills/*/` 下出现 `evals`/`tests`/`cases`/`fixtures`/`test-case-design`/`eval.yaml`；`99-105` 行只查存在 `evals/*/test-case-design/` 时相邻位有 `eval.yaml`，**不读也不校验六份文件的内容或存在性**（`8-12` 行注释明写「不查 evals/ 下的产出」）。同目录 `65-skill-up-check.sh:309` 只在注释里提到 `test-case-design`（讲 skill-upper 配套版本），与六份无关。
- **`C:/Study/shared-skills/plugin/hooks/`、`C:/Study/shared-skills/plugin/agents/`、`C:/Study/shared-skills/scripts/`、`C:/Study/shared-skills/.githooks/`**：grep 六份文件名与 `check_docs`/`review_prep`/`test-case-design`/`numbering.py` 在这些目录零命中（`plugin/agents/criteria-checker.md` 全文不出现六份文件名或表头，只声明按调用方传入的路径用 Read/Grep/Glob 读文档，`C:/Study/shared-skills/plugin/agents/criteria-checker.md:1-30`）。

### 2.2 仓库内测试（直接内嵌/拆分 Markdown）

- **`C:/Study/shared-skills/tests/test-case-design/test_check_docs.py`**（60 KB）：把六份最小合规 Markdown 文本内嵌为常量 `MODEL_TEXT`/`CASE_TEXT`/`PROC_TEXT`/`DATA_TEXT`/`ENV_TEXT`/`DECISION_TEXT`（`35-145` 行）组成 `BASE`（`147-154` 行），用 `NUMBERING_CASES` 6 条（`161-189` 行）+ `CASES` 116 条（`201-690` 行）+ 8 个独立 `check_*` 函数（`745-1011` 行，`main` 在 `1014-1090+` 行）逐处改坏喂 `check_docs.main()` 断言报错/通过。全部测试直接依赖六份 Markdown 文件结构与表头列名。
- **`C:/Study/shared-skills/tests/test-case-design/test_example.py`**（8.4 KB）：把 `references/文档示例.md` 按六个 `##` 节标题拆成六份临时文档（`38-45,62-81` 行），连同技能目录的 `numbering.json` 喂 `check_docs.main()` 要求零错零提示（`84-107` 行）；另查 `numbering.json` 的 `documents` 等于 `check_docs.DOCS`、`series` 前缀等于七类（`150-165` 行）。
- **`C:/Study/shared-skills/tests/numbering-manager/test_numbering.py`**（50 KB）：不写六份英文文件名，用虚构 `A.md`/`B.md`/`C.md` 测试 `numbering.py` 的通用 Markdown 解析契约；用到的列名/字段常量如 `order_field: 有序执行测试用例`、`case_columns: ["目标", "输入", "预期结果"]`（`C:/Study/shared-skills/tests/numbering-manager/test_numbering.py:54-57`）、`table_columns`（`155,183,460` 行）等。
- `review_prep.py` 与 `doc_entries` 在 `C:/Study/shared-skills/tests/` 与 `C:/Study/shared-skills/checks/` 下**没有任何直接测试引用**（grep `review_prep`、`doc_entries` 零命中）。`tests/test-case-design/` 下只有 `test_check_docs.py` 与 `test_example.py` 两个文件（目录列表已确认）。

### 2.3 仓库内模型侧消费者（把六份当文本读，但规则指定了栏目位置）

- **`C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md`**：
  - 主流程模型每步直接写/改六份 Markdown，且「每步做完随即写入，不留到最后一起写——中途上下文被压缩时，读已经写入产出目录的文档就能接着走」（`C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md:62`）。
  - 第 6 步主流程把六份绝对路径、模板节选与 `diff.txt`/`prefilter.txt`/`rules.txt` 交给 `criteria-checker` 子代理（`C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md:159-178,198-222`），并按子代理返回的覆盖率结果段把数据写进 `Test Case Specification.md` 的「覆盖率自检」六列表（`C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md:244-248`）。
  - 第 6 步 git 基线 `B0` 与普通提交规则只操作「六份路径」（`git status --porcelain -- <六份路径>`、`git add -- <六份路径>`、`git commit ... -- <六份路径>`，`C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md:127-131`）。
  - 「手上已经有一组用例、不是从零设计时」入口读已有六份并只改对应条目（`C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md:319-321`）。
  - 编号技能「基准就是产出目录里那六份文档，不另存台账——每跑一次都从盘上重新数一遍」（`C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md:303`）；产出目录须带 `numbering.json`（`SKILL.md:70`）。
- **`criteria-checker` 子代理 + `C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md`**（共 7 条判据，标题在 `11,15,19,23,27,31,35` 行）：
  - 总则（`C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md:5`）：被审文档为六份测评方案；第 7 条覆盖率重算每次定点读模型规格说明的「测试策略摘要」、完整测试覆盖项清单、完整「覆盖项 ↔ 用例」对应表。
  - 第 1 条读 `判据落在哪一层` 与 `预期结果`（`12-13` 行）；第 2 条读 `预期结果`（`16-17` 行）；第 3 条读 `输入`（`20-21` 行）；第 4 条读 `输入`/`前置条件`/`预期结果`/`判据落在哪一层`（`24-25` 行）；第 5 条对照依据与源码核对预期结果（`28-29` 行）；第 6 条对照对应表与 `TC` 预期结果核覆盖有效性、核 `DEC` 理由与改法自洽与新旧口径矛盾（`32-33` 行）；第 7 条重算覆盖率并给出 `技术（档位）｜覆盖项编号｜T｜N｜C` 结果段（`36-37` 行）。
  - 模型读这些文档时依赖「栏目名」「小节标题」「表格」存在，但这是 LLM 阅读，不要求固定表头以外的 PDF/代码式解析；判据文件本身没有「模型决策旧条目不许改」的条目（第 6 条明确说「DEC 编号连号、栏位非空、块归属属机械项，不在本条报」，`33` 行末尾）。
- **`C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`** 里提到六份/测评方案的条款：
  - `78-80` 行：阶段树「测评阶段（有测评且选择进行时）：shared-skills:test-case-design → 测试项是技能、规则等给模型使用的内容：/skill-upper 落成与跑测 → 其它测试项：不调用 /skill-upper」。
  - `139` 行：「既有测评方案的随实现更新（六份）与按既有测评方案编排的测试运行器归测评阶段，开发阶段的『改哪些文件』、完成判据与实施计划都不含它们」。
  - `145` 行：阶段类型把「既有测评方案随实现更新与按既有测评方案编排的测试运行器归测评阶段，不标『开发』」。
  - `198` 行：「开发阶段不涉及测评：测评方案（`shared-skills:test-case-design` 的六份，新建或随实现更新既有六份都算）、落成与跑测、覆盖项覆盖率统计都由独立的测评阶段做」。
  - `214-216` 行（测评阶段第 1-3 条）：「按 `shared-skills:test-case-design` 设计；文件名与内容按它的产出表，调用时读该技能，不在本技能里重复」「测评方案的目录在发起该技能时定：用户指定，没给就先问」「测评方案写完后直接落成与跑测：测试项是技能、规则等给模型使用的内容时，由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`」。
  - `250` 行（产物树说明）：「测评方案不在本树内：六份按 `shared-skills:test-case-design` 的产出表，第七份落地方案按需；目录在发起该技能时由用户指定、没给就先问」。
  - 这些条款不解析六份表格或文件名，只引用「六份」「产出表」「第七份落地方案」作为阶段边界与交接物名称。
- **`C:/Study/shared-skills/GLOSSARY.md:7-13`**：定义「测评方案」为六份通用测试设计文档的合称（`skill-upper` 叫 the six general documents），「落地方案」为第七份 `Implementation Specification.md`。

### 2.4 `skill-upper` 怎么消费测评方案

- 位置与一致性：
  - 本机安装：`C:/Users/Administrator/.claude/skills/skill-upper` 是符号链接，指向 `C:/Users/Administrator/.agents/skills/skill-upper`。
  - 源仓库副本：`C:/Study/skill-up/skills/skill-upper`。
  - 两份用 `diff -rq` 比对：除 `C:/Study/skill-up/skills/skill-upper` 多一个 `evals/` 目录外**所有文件一致**。下文行号引用 `C:/Users/Administrator/.agents/skills/skill-upper/`（与 `C:/Study/skill-up/skills/skill-upper/` 同行号）。
  - 插件缓存 `C:/Users/Administrator/.claude/plugins/cache/shared-skills/` 下只有 `shared-skills` 插件的历史版本（含 `test-case-design` 与 `numbering-manager`），**没有 `skill-upper`**。
- 结论：`skill-upper` **直接读六份 Markdown**（不是只读第七份落地方案），并且另有脚本通过 `numbering.py` 解析六份 Markdown 表格。
  1. **模型（落成子代理）直接读六份 Markdown 全文来写落地方案与配置**：
     - `C:/Users/Administrator/.agents/skills/skill-upper/SKILL.md:100`：「**Land a design:** the user has a test design (the six general documents, 测评方案) ... Read the six general documents, then this skill writes the implementation specification (落地方案) itself following `assets/implementation-spec-template.md`, and lands it following `references/landing.md`.」
     - `C:/Users/Administrator/.agents/skills/skill-upper/SKILL.md:205-214`：「First confirm the output directory has the six general documents (测评方案) produced by `shared-skills:test-case-design`, by their six fixed filenames:」下面列出六个固定文件名（`207-212` 行），「If any of the six is missing, stop, name the missing file, and point the user to `shared-skills:test-case-design`. When the six are complete but `<output-dir>/Implementation Specification.md` ... is missing, follow `references/landing.md` to write the implementation specification and the configuration.」
     - `C:/Users/Administrator/.agents/skills/skill-upper/SKILL.md:216-220`：「When writing the configuration during landing, cover every entry in the six general documents: every test case, procedure, data item, and environment item lands as designed, and every identifier is recorded as `references/landing.md` requires.」
     - `C:/Users/Administrator/.agents/skills/skill-upper/references/landing.md:12-24`：「**The six general documents (测评方案)** in the output directory. ... Read the six by their fixed filenames:」列出六个文件名（`15-20` 行），「If any of the six is missing, stop, name the missing file, and point the user back to `shared-skills:test-case-design`. Do not create or edit cases here.」
     - `C:/Users/Administrator/.agents/skills/skill-upper/references/landing.md:26-28`：「**Do not rerun the six documents' contract check here: that check belongs to their producer, `shared-skills:test-case-design`. Here you only confirm that the six exist and are readable.**」（即 skill-upper 自己不跑 `check_docs.py`）。
     - `C:/Users/Administrator/.agents/skills/skill-upper/references/landing.md:44-47`：「After reading the six general documents and before writing the configuration, write `<output-dir>/Implementation Specification.md` following `assets/implementation-spec-template.md` and `assets/implementation-spec-example.md`.」
     - `C:/Users/Administrator/.agents/skills/skill-upper/references/landing.md:201-208`：「The main session dispatches an independent subagent ... to do the whole landing segment: reading the six general documents, writing the implementation specification, writing the configuration, `skill-up validate`, the implementation-specification self-check, numbering reconcile, filling the artifact landing table, and recording deviations.」
     - `C:/Users/Administrator/.agents/skills/skill-upper/SKILL.md:241`：「Any change to the six general documents (models, coverage items, cases, procedures, data, environment, decisions) stops here and goes back to `shared-skills:test-case-design`; do not edit the six here.」
  2. **模型读六份的哪些栏目、是否要求固定表头**：
     - `C:/Users/Administrator/.agents/skills/skill-upper/references/landing.md:67-69`：「Put `eval.yaml`, case files, and fixtures at the paths named in the specification's identifier-to-location table. One table row per identifier class; every identifier defined in the six documents must appear there.」
     - `C:/Users/Administrator/.agents/skills/skill-upper/references/landing.md:70-72`：「**Copy identifiers verbatim.** ... Do not pad numbers and do not write a range; one identifier, one occurrence.」
     - `C:/Users/Administrator/.agents/skills/skill-upper/references/landing.md:98-106`：「How identifiers are recorded on disk (编号落盘写法，落成约定)」表按 `TM-`/`TCOV-`/`TC-`/`TP-`/`DATA-`/`ENV-`/`DEC-` 七类给出成品写法；`DEC-` 一行（`106` 行）「**Only when the artifact and the design differ**: state which decision the landing follows and where it differs; when the two agree, write nothing」。
     - `C:/Users/Administrator/.agents/skills/skill-upper/references/landing.md:122-124`：「**Take names from the English name**: function, class, and constant names in the artifacts come from the English name column, not from a fresh set of names.」——原文写的是 "English name column"，属于对六份栏目的文字假设（中文姓名栏「英文名」；模型/规程其实在加粗字段/两列表行里，不在宽表列里）。
     - `C:/Users/Administrator/.agents/skills/skill-upper/references/landing.md:114-121`：「**All six classes must appear**: every entry of models, coverage items, cases, procedures, data items, and environment items appears at least once in the artifacts.」
     - `C:/Users/Administrator/.agents/skills/skill-upper/assets/implementation-spec-template.md:34-50`：落地方案要写「通用稿的编号落到哪」表，六类都收、每一条编号都要在这一列出现（`44` 行），「这一列的号照盘上那六份抄」（`47` 行），「六份里没有的号（`ENV-9` 这种）不能写」（`50` 行）。
     - skill-upper 自己的正文与 `references/landing.md` **不解析六份的 Markdown 表格**，不要求固定表头；它靠模型读六份全文理解结构。skill-upper 的脚本 `scripts/check_landing_spec.py` 只读 `Implementation Specification.md`（`C:/Users/Administrator/.agents/skills/skill-upper/scripts/check_landing_spec.py:31,263-269`），不读六份。
  3. **脚本间接硬依赖六份 Markdown（通过编号技能 `numbering.py`）**：
     - `C:/Users/Administrator/.agents/skills/skill-upper/references/landing.md:154-170`：编号对账跑 `scripts/check_landing.py <产出目录>`，它把产出目录的 `numbering.json`、可选 `numbering.project.json`、skill 根目录的 `numbering.json` 一起作为 `--config` 传给 `numbering-manager/scripts/numbering.py reconcile`。
     - `C:/Users/Administrator/.agents/skills/skill-upper/scripts/check_landing.py:255-260`：产出目录必须已有 `numbering.json`（原文提示「产出目录里应有 shared-skills:test-case-design 随产出放的 numbering.json，缺了就请 test-case-design 补回」），缺了退 2；`266-268` 行可选 `numbering.project.json`；`269` 行附加 `SKILL_ROOT / "numbering.json"`。
     - `C:/Users/Administrator/.agents/skills/skill-upper/numbering.json:1-16`：`landing` 配置里 `forward_series` 六类、`backward_series` 含 `DEC-`（`3-4` 行）、`infeasible: {document: "Test Case Specification.md", id_column: "覆盖项编号", case_column: "覆盖它的用例编号", series: "TCOV-", case_series: "TC-", marker: "不可行"}`（`5-12` 行）、`anchors: {document: "Implementation Specification.md"}`（`13` 行）。
     - 因此 `numbering.py reconcile` 会：按 `numbering.json` 的 `documents` 从产出目录读六份 `.md` 找定义处（`C:/Study/shared-skills/plugin/skills/numbering-manager/scripts/numbering.py:425-466,904-934,1018-1063`）；用 `tables(text)` 解析 `Test Case Specification.md` 的对应表识别「不可行」条目（`C:/Study/shared-skills/plugin/skills/numbering-manager/scripts/numbering.py:993-1015,1200`）；在全文正则认成品里的编号（`937` 行起）；并核对 `Implementation Specification.md` 的引锚（`1207-1213` 行）。这些全部是脚本级 Markdown 解析。
  4. **`skill-up` Go CLI 本身不读六份**：grep `C:/Study/skill-up` 全部 `*.go` 文件对六个英文文件名/「测评方案」零命中；CLI 只消费 `eval.yaml` 与 `cases/*.yaml`（`landing.md:136-145` 的 `skill-up validate`）。
  5. `C:/Users/Administrator/.agents/skills/skill-upper/README.zh.md:5`：「两边交接的是六份测评方案，按六个固定文件名读取。」

### 2.5 `evals/test-case-design/` 对六份 Markdown 的依赖（只统计与举例）

- 目录构成：`evals/test-case-design/` 下有 `cases/`（15 个 yaml）、`eval.yaml` 与 3 个 `eval.*.yaml`、`fixtures/repos/`（8 个夹具仓）、`runs/`（历史跑测产物，共 523 个文件；`git ls-files evals/test-case-design/runs` 为 0，不在版本库中）、`test-case-design/`（本批评测自身的六份测试设计 + `numbering.json`，共 7 个文件，全部在 git）。
- **15 个用例 yaml**（`C:/Study/shared-skills/evals/test-case-design/cases/*.yaml`）：
  - **15/15 全部 `judge.type: agent_judge`**（行号：`tp01-01:31`、`tp01-02:34`、`tp01-03:28`、`tp02-01:28`、`tp02-02:28`、`tp02-03:28`、`tp02-04:28`、`tp03-01:28`、`tp03-02:28`、`tp03-03:28`、`tp03-04:29`、`tp03-05:28`、`tp04-01:28`、`tp04-02:32`、`tp04-03:31`）。没有自写 Python 判分脚本解析六份表格；判分全靠 LLM 判官按 `judge.criteria` 文本判。
  - 判据文本层面：**13/15 个用例**的判据明确写「六份文档齐全且通过 `check_docs.py`」或「通过 `check_docs.py` 零报错」：
    - `tp01-02-TC-2-missing_inputs_ask_then_continue.yaml:41`
    - `tp01-03-TC-13-test_plan_precedence_subset.yaml:33`
    - `tp02-01-TC-3-existing_cases_with_list_backfill.yaml:38`
    - `tp02-02-TC-4-existing_cases_without_list_build_model.yaml:33,38`
    - `tp02-03-TC-11-selfcheck_fixes_flaws_in_existing_cases.yaml:38`
    - `tp02-04-TC-46-selfcheck_reply_wording_criterion.yaml:37`
    - `tp03-01-TC-5-seventh_with_six_on_cc_skill.yaml:33`
    - `tp03-02-TC-6-seventh_only_entry_writes_only_impl.yaml:37`
    - `tp03-03-TC-9-seventh_missing_tool_with_six.yaml:33`
    - `tp03-04-TC-10-script_target_seventh_not_applicable.yaml:34`
    - `tp04-01-TC-7-cc_skill_no_seventh_six_docs.yaml:33`
    - 另有 `tp01-01-TC-1-from_scratch_six_docs_script_target.yaml:36` 逐字断言六个英文文件名（`产出目录 out/discount-design/ 中有六份文件，文件名分别为 Test Model Specification.md、Test Case Specification.md、Test Procedure Specification.md、Test Data Requirements.md、Test Environment Requirements.md、Decision Basis.md`）并在 `:37` 断言六份里没有出现 `skill-up`/`eval.yaml`/`case.yaml`/`graders/`/`WSL2`/`Docker`/`本机 Windows` 等词。
    - 余下 2 个（`tp04-02-TC-8-output_dir_blocked_report_user.yaml`、`tp04-03-TC-12-missing_reference_reported.yaml`）走错误路径，判据不查六份产出。
  - 判据文本里存在**已过时的旧契约残留**（事实记录，说明这些用例文本不是新版本契约的纯机械反映）：`tp01-01:40` 与 `tp02-01:34` 写 `issue_ids.py`（现行命令是 `numbering.py issue`）；`tp03-01:35-37` 还在要求 `test-case-design` 写「第七份」「实施方案规格说明」、读「文档模板第十节、文档示例第七节」、节标题含「方案：」（现行 `文档模板.md` 只有九节、第七份落地方案归 `skill-upper`、节标题标记是「落地方式：」，`C:/Users/Administrator/.agents/skills/skill-upper/scripts/check_landing.py:36`）；`tp03-02`、`tp03-03`、`tp03-04`、`tp03-05`、`tp04-01` 等文件名与判据也围绕「第七份」旧入口。
- **4 份 eval 配置**（`C:/Study/shared-skills/evals/test-case-design/eval.yaml` 列 9 条用例 `47-57` 行；`eval.seventh-available.yaml:43-47` 列 3 条；`eval.no-seventh-tool.yaml:39-41` 列 2 条；`eval.incomplete-install.yaml:36-37` 列 1 条，合计覆盖全部 15 条用例）。配置只通过 `skills: path: ../plugin/skills/test-case-design` 挂载被测技能（`eval.yaml:30-33`），自身不解析六份。`90-test-case-design.sh:66-71` 对这些 yaml 跑 `skill-up validate`。
- **夹具输入（fixtures）**：`C:/Study/shared-skills/evals/test-case-design/fixtures/repos/` 下 8 个目录中 **5 个含完整六份 Markdown**，共 **30 份 `.md`**（全部 git 跟踪）：
  - `data-2-existing-cases-with-list/evals/discount/`（6 份 + `discount-requirement.md`）——`tp02-01` 挂载（`C:/Study/shared-skills/evals/test-case-design/cases/tp02-01-TC-3-existing_cases_with_list_backfill.yaml:22`）。
  - `data-3-existing-cases-without-list/evals/discount/`（6 份 + `discount-requirement.md`）——`tp02-02` 挂载（`tp02-02-...yaml:22`）；注释说「测试用例规格说明只有测试用例一块，没有覆盖项清单与对应表」（`tp02-02-...yaml:9`）。
  - `data-6-discount-selfcheck/evals/discount-selfcheck/`（6 份）——`tp02-03` 挂载（`tp02-03-...yaml:22`）。
  - `data-22-discount-reply-selfcheck/evals/discount-reply-selfcheck/`（6 份）——`tp02-04` 挂载（`tp02-04-...yaml:22`）。
  - `data-8-clean-existing-cases/evals/discount/`（6 份）——`tp03-02` 与 `tp03-05` 挂载（`tp03-02-...yaml:22`、`tp03-05-...yaml:22`）。
  - 另外 3 个夹具（`data-4-word-count`、`data-5-discount-with-plan`、`data-7-blocked-by-file`）不含六份。
  - 这些六份是「已有测评方案」场景下被测技能要直接在工作区读取并续写/自检修改的输入文档；若六份不再是 Markdown 主形态，这 5 套夹具必须同步改造或提供迁移路径。
- **本批评测自身的测评方案**：`C:/Study/shared-skills/evals/test-case-design/test-case-design/` 下有 `Decision Basis.md`、`Test Case Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Test Model Specification.md`、`Test Procedure Specification.md` 与 `numbering.json`（无 `Implementation Specification.md`）。`eval.yaml:6-14` 的注释引用了它的「各批落到哪」与测试环境需求（ENV-1～ENV-9）。
- **其它 10 门技能的 `evals/<技能>/test-case-design/` 下也各有六份**（全部 git 跟踪）：`architecture-design`、`coding-workflow-rules`、`detailed-design`、`high-level-design`、`language-idioms`、`nonfunctional-requirements`、`plain-language`、`requirements-doc`、`token-counter`、`translate-docs`，10 套 × 6 = 60 份；加上 `test-case-design` 本批 6 份，非夹具目录共 **66 份**六份实例；加夹具 30 份，整个 `evals/` 下已入库六份实例共 **96 份**（`find` + `git ls-files` 均核对为 96）。其中 9 个目录另有 `Implementation Specification.md`（第七份落地方案，共 9 份：除 `coding-workflow-rules` 与 `test-case-design` 外的 9 门技能目录各有 1 份，`git ls-files "evals/*/test-case-design/*.md"` 中除去六份外正好这 9 个文件名）。这些存量六份是各技能评测的测评方案文档，静态保留，不被脚本解析（`90-test-case-design.sh:8-12` 明写不查产出）。

---

## 三、编号与机械检查脚本对格式的硬依赖

### 3.1 `C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py`

- **文件名常量**：`MODEL_DOC`、`CASE_DOC`、`PROC_DOC`、`DATA_DOC`、`ENV_DOC`、`DECISION_DOC` 六个字符串（`52-57` 行）与列表 `DOCS = [...]`（`58` 行）。`main` 用 `root / name` 逐个读（`2274-2285` 行），缺一份报错；`check_sections`、`check_words`、`_check_chars`、`_check_duplicate_defs`、`_check_name_unique` 与 `_ENTRY_SERIES`、`_DEF_SERIES` 均以这些常量作键。
- **表头列名常量**（全部中文字面量、写死在脚本里）：
  - `DATA_COLS = ["唯一标识符", "描述", "重置需求"]`（`68` 行）
  - `ENV_COLS = ["唯一标识符", "测试环境项", "描述"]`（`69` 行）
  - `TRACE_COLS = ["依据的出处", "模型编号", "说明"]`（`71` 行）
  - `MAP_COLS = ["覆盖项编号", "覆盖项描述", "覆盖它的用例编号"]`（`72` 行），`INFEASIBLE = "不可行"`（`76` 行）
  - `COV_COLS = ["唯一标识符", "描述", "风险等级", "可追溯性"]`（`78` 行）
  - `CASE_COLS = ["目标", "输入", "预期结果"]`（`81` 行）；`LAYER_COL = "判据落在哪一层"`、`LAYERS = ("落在输出上", "要读执行过程")`（`87-88` 行）；`EXECUTOR_LAYER`（`92-93` 行）
  - `DEC_COLS = ["唯一标识符", "在哪一步", "决定", "考虑过的其他做法", "依据", "依据的来源"]`（`99` 行）；`USER_HEAD = "用户决策"`、`MODEL_HEAD = "模型决策"`、`USER_SRC = "用户给的"`（`100-102` 行）
  - `COVER_HEAD = "覆盖率自检"`、`COVER_COLS = ["技术（档位）", "覆盖项编号", "覆盖项总数 T", "已被用例覆盖 N", "覆盖率 N÷T", "完成准则要求"]`（`108-110` 行）；`COVER_ID`/`COVER_RANGE`/`COVER_CELL` 正则（`112-119` 行）
  - `EXECUTORS = ("脚本", "控制器", "子代理")`、`CHANGES = ("只读", "会写")`（`123-124` 行）
  - `BATCH_HEAD = "各批落到哪"`、`BATCH_COLS = ["批次", "规程", "落到哪"]`（`128-129` 行）、`CASE_DIR_COL = "用例目录名"`、`EVAL_EXECUTORS = ("控制器", "子代理")`（`135-136` 行）
  - `NAME_COL = "英文名"`（`148` 行）、`NAME_RE`（`150` 行）、`NAME_BOLD`/`NAME_ROW` 正则（`161-162` 行）、`CASE_DIR_RE`（`158` 行）
  - `_MODEL_FIELDS` / `_MODEL_FIELDS_FALLBACK`（`166-168` 行）、`_PROC_FIELDS` / `_PROC_FIELDS_FALLBACK`（`169-172` 行）、`PROC_ORDER_FIELD = "有序执行测试用例"`（`1230` 行）
  - `LEAKED = ["references/", "GB/T", "TD1", "TD2", "TD3", "TD4"]`（`140` 行）、`ENV_WORDS`（`187` 行）
  - 禁用词表本身从 `SKILL.md` 的表格现解析（`banned_words` `191`、`scheme_words` `216`，`SKILL_MD` 常量 `48` 行）。
- **解析函数及作用**：
  - `split_row(line)`（`242-255` 行）：切一行 Markdown 表格单元格，认 `\|` 转义竖线。
  - `tables(text)`（`258-283` 行）：切出连续 `|` 行组成的块，第二行须为 `|---|` 分隔行，返回 `[(表头, [数据行, ...]), ...]`。
  - `pick_all(parsed, cols)`（`286-288` 行）：表头含齐 `cols` 的所有表；`pick(parsed, cols)`（`291-293` 行）：第一张。
  - `ids_from_text(text, prefix)`（`296-308` 行）：从章节标题 `^#{1,6}\s*` 与加粗 `**...**` 中认定义处；`ids_from_rows(parsed, cols, prefix)`（`311-321` 行）：表头含齐 `cols` 的表里首格恰为 `PREFIX-\d+` 的定义处；`defined(parsed, text, cols, prefix)`（`324-327` 行）：合并两者。
  - `name_fields(text)`（`402-404` 行）：加粗/两列表行两种写法的英文名；`field_values(text, label)`（`407-416` 行）：按栏名用正则全文扫加粗字段与两列表行取值（不跳过表头行）。
  - `_bold_def_id(line, prefix)`（`422-439` 行）与 `_bold_def_entries(text, prefix)`（`442-464` 行）：独立成行加粗定义（`**TM-1 标题**`、`**DATA-1**`）的识别与切块。
  - `referenced(text, prefix)`（`483-499` 行）：全文里某前缀编号集合（支持 `至`/`～`/`~` 区间展开，上限 `COVER_SPAN_MAX = 10000`，`117` 行）。
  - `case_layers(parsed)`（`380-399` 行）：从含 `CASE_COLS` 且含 `LAYER_COL` 的用例表取 `{用例号: 层次值}`。
  - `batch_block(text)`（`864-871` 行）与 `coverage_block(text)`（`874-885` 行）：按标题正则切「各批落到哪」「覆盖率自检」两块（切到下一个 `^##` 为止）。
  - `infeasible_covs(text)`（`695-714` 行）：`pick(tables(text), MAP_COLS)`，认「不可行」且无 `TC-` 的格。
  - `proc_cases(text)`（`1251-1281` 行）：按 `^#{1,6}\s+` 切标题块，块首行须匹配 `TP-(\d+)`，在块内用 `ORDER_BOLD`/`ORDER_ROW` 找「有序执行测试用例」值并剥括号后抓 `TC-(\d+)`。
  - `doc_blocks(text, prefix)`（`1358-1386` 行）：按任意级标题切以 `PREFIX\d+` 起头的块，返回 `id`/`title`/`level`/`start`/`end`/`text`；用于 TM 与 TP。
  - `_table_entry_rows(text, prefix, cols)`（`1389-1420` 行）：表头含齐 `cols` 的表里首格为 `PREFIX\d+` 的行，返回 `(编号, 行号, 原文)`。
  - `doc_entries(text, filename)`（`1427-1457` 行）：按 `_ENTRY_SERIES`（`1336-1343` 行，`MODEL_DOC→TM 标题块`、`PROC_DOC→TP 标题块`、`CASE_DOC→TCOV/TC 宽表行`、`DATA_DOC→DATA 行`、`ENV_DOC→ENV 行`、`DECISION_DOC→DEC 行`）返回该文档全部条目区域 `{file, prefix, id, start, end, text}`，供 `review_prep.py diff` 把 git diff 行号归属到条目。
  - `_DEF_SERIES`（`1347-1355` 行）：`_check_duplicate_defs` 按七类前缀（TM、TCOV、TC、TP、DATA、ENV、DEC）跨六份查重复定义（标题、加粗、表首格三类容器）。
  - `sections(text)`（`1676-1686` 行）：只按 `## ` 二级标题切块（正则 `^(##\s+[^\n]*)$`），用于 `check_decision_blocks`。
- **硬编码的编号前缀**：脚本里 `TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-` 都是字面量写进正则/常量（如 `695-714`、`725`、`781`、`1271`、`2302`、`2332-2340` 行），**不走 `numbering.json` 的 `series` 配置**；项目若按模板 `60` 行「跟随项目已有编号惯例」换前缀，`check_docs.py` 会报某系列一个编号都没有（测试用例 `C:/Study/shared-skills/tests/test-case-design/test_check_docs.py:397-399`；示例注 `文档示例.md:11`）。
- **规则检查落点（含用户决策/模型决策/只增不改）**：
  - 分块与来源纯度：`check_decision_blocks`（`1689-1722` 行）查每个决策表必须落在标题含 `用户决策` 或 `模型决策` 的 `##` 块内（`1702-1707` 行），用户决策块内只许 `依据的来源 == 用户给的`（`1708-1714` 行），模型决策块内不许出现 `用户给的`（`1715-1721` 行）。
  - 栏目与枚举：`check_decision`（`1850-1903` 行）查表头含齐 `DEC_COLS`、禁多余栏（`1866-1869`）、禁空栏（`1878-1879`）、`在哪一步` 匹配 `第 [0-6] 步`（`1886-1889` 行）、`依据的来源` 属于三值枚举（`1890-1894` 行）、行数等于 `DEC-` 编号个数（`1900-1901` 行），并调 B20 窄检查（`1895-1899` 行）。
  - **「DEC 只增不改」没有代码做「旧条目内容未改」的历史比对**：`check_docs.py` 是单次快照检查，不读 git 历史，不比较上一版 DEC 文本；它查的只是连号（由 `numbering.json:131` `"contiguous": true` 交给 `numbering.py check_series` `634-645` 行查「1..max 无缺号」）与行数/编号数一致（`1900-1901` 行）、栏目完整、分块归属。`文档模板.md:291` 行文字说「编号必须是 1 起连号（两块合起来数），中间缺号或最大号大于行数，都会被报成『只增不改』被破坏。两块分得对不对也查」——对应代码即上述连号 + 行数检查 + `check_decision_blocks`；若把旧 DEC 行的正文改写但保持编号与行数不变，`check_docs.py` 不会报错。`review-criteria.md` 7 条判据里也没有「旧 DEC 文本不许改」的条目（`C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md:31-33` 第 6 条末尾明说「DEC 编号连号、栏位非空、块归属属机械项，不在本条报」）。真正提供变更视图的是 `review_prep.py diff`（把 `B0` 到 `HEAD` 的改动按条目列出给 `criteria-checker` 与主流程，见 `SKILL.md:135,166,176,188`）以及 `--rules` 输出里的文字（`check_docs.py:2170-2171` 打印「决策依据分两块：『用户决策』（可以直接改）与『模型决策』（只增不改）」）；是否「改了旧条目」由判据/人或 eval 的 `agent_judge` 判（见 4.2）。
  - 引用完整性：`_check_duplicate_defs`（`1966-2027` 行）与编号技能 `dangling` 检查（`numbering.py:646-653`）看 `DEC` 引用的编号是否有定义处；`check_decision` B20 看「决定」格内嵌的区间计数与「顺序为：」序列（`1726-1848` 行）。
  - `--rules` 输出（`print_rules` `2083-2228` 行）也会打印 `DOCS`（`2107-2108` 行）、各 `*_COLS`（`2131-2142` 行）、`USER_HEAD`/`MODEL_HEAD` 等（`2152,2170-2171` 行）。

### 3.2 `C:/Study/shared-skills/plugin/skills/test-case-design/scripts/review_prep.py`

- 复用 `check_docs` 的常量与解析函数：`cd.DOCS`（`36-56,67,1120,1135,1242` 行）、`cd.CASE_COLS`/`COV_COLS`/`MAP_COLS`（`866-869` 行）、`cd.tables`/`cd.pick_all`（`866-869` 行）、`cd.doc_blocks`（`635` 行）、`cd.referenced`（`763,802` 行）、`cd.doc_entries`（`1187-1188` 行）、`cd.COVER_SPAN_MAX`（`687` 行）。
- 对 Markdown 的额外硬依赖：
  - `_cell(head, row, name)`（`195-200` 行）按中文栏名取格（用到的栏名如 `唯一标识符`、`描述`、`可追溯性`、`覆盖项编号`、`覆盖项描述`、`覆盖它的用例编号`、`目标`、`输入`、`预期结果`，见 `620,661-662,784,794,798,801,826-827` 行）。
  - `_public_preconditions(text)`（`267-300` 行）认表外非表格行含「前置条件」的段落作为公共前置条件段（`515,586` 行把它当一列标签用）。
  - `_cmd_diff`（`1098-1280` 行）把 `git diff` 限制在 `cd.DOCS` 六个路径（`1120,1131-1135` 行）；若 diff 中出现不在六份映射里的路径直接退 2（`1151-1159` 行）；按 `cd.doc_entries` 行号区间归属条目（`1187-1229` 行），未归入任何条目的行号区间单独列出（`1241-1252` 行）；第四段输出 diff 文本（见 docstring 与 `SKILL.md:144` 四段名）。
  - `_DIFF_REF_RE = re.compile(r"(TM|TCOV|TC|TP|DATA|ENV|DEC)-(\d+)")`（`924` 行）与 `_DIFF_REF_ORDER`（`925` 行）：从变更条目的文本里抓引用的编号，生成「引用旧条目编号清单」。

### 3.3 `C:/Study/shared-skills/plugin/skills/numbering-manager/scripts/numbering.py` 与 `numbering.json`

- `numbering.json`（`C:/Study/shared-skills/plugin/skills/test-case-design/numbering.json`，技能目录一份，第 0 步原样复制进产出目录，`SKILL.md:70`）与文件名/前缀相关的配置项：
  - `documents`（`2-9` 行）：六个英文文件名列表；`numbering.py` 只读这些文件（以及下面的 `dangling_documents`、`landing.infeasible.document`、`landing.anchors.document`）。
  - 七个 `series`（`10-142` 行）：
    - `TM-`（`12-24` 行）：无 `define`（走默认 `headings: true`、`bold: true`、`table_columns: []`，默认值见 `numbering.py:171-176`）；`checks.contiguous: false`；`dangling_documents` 六份（`15-22` 行）。
    - `TCOV-`（`26-43` 行）：`define.table_columns: ["唯一标识符", "描述", "风险等级", "可追溯性"]`（`30` 行）；`dangling_documents` 六份。
    - `TC-`（`45-62` 行）：`define.table_columns: ["唯一标识符", "目标", "输入", "预期结果"]`（`49` 行）；`dangling_documents` 六份。
    - `TP-`（`64-84` 行）：无 `define`；`derive`（`76-83` 行）：`template: "tp{procedure:02d}-{position:02d}-TC-{case}-{name}"`、`procedure_series: "TP-"`、`order_field: "有序执行测试用例"`、`case_series: "TC-"`、`name_field: "英文名"`、`case_columns: ["唯一标识符", "目标", "输入", "预期结果"]`；`dangling_documents` 六份。
    - `DATA-`（`86-103` 行）：`define.table_columns: ["唯一标识符", "描述", "重置需求"]`（`90` 行）；`dangling_documents` 六份。
    - `ENV-`（`105-122` 行）：`define.table_columns: ["唯一标识符", "测试环境项", "描述"]`（`109` 行）；`dangling_documents` 六份。
    - `DEC-`（`124-141` 行）：`define.table_columns: ["唯一标识符", "在哪一步", "决定", "考虑过的其他做法", "依据", "依据的来源"]`（`128` 行）；`checks.contiguous: true`（`131` 行）；`dangling_documents` 六份。
- `numbering.py` 相关配置与解析（上文 2.1 已给行号，这里补配置项与行为对应）：
  - 顶层键 `TOP_KEYS = {"documents", "series", "landing"}`（`27` 行）、系列键 `SERIES_KEYS`（`28` 行）、`DEFINE_KEYS = {"headings", "bold", "table_columns"}`（`29` 行）、`CHECKS_KEYS = {"require_nonempty", "duplicate", "contiguous", "dangling_documents"}`（`30` 行）、`DERIVE_KEYS`（`31` 行）、`LANDING_KEYS`（`32` 行）、`INFEASIBLE_KEYS = {"document", "id_column", "case_column", "series", "case_series", "marker"}`（`33` 行）、`ANCHORS_KEYS = {"document"}`（`34` 行）。
  - 多份 `--config` 合并：`documents` 去重并集（`313-315` 行）、`series` 按 `prefix` 判重（`324-328` 行，所以 `numbering.project.json` 不能重复定义已有前缀，只能「新增系列」，与 `文档模板.md:60` 一致）、`landing` 只能在一份配置里出现（`329-333` 行）。
  - `cmd_check`（`664-698` 行）要求每个系列的 `dangling_documents` 里列的所有文件**都在盘上存在**（`679-682` 行，缺一份报「读不到悬空引用文档」退 2）；`load_all_documents`（`904-934` 行）同理要求 `all_document_names` 除 `documents` 外的文件（`infeasible.document`、`anchors.document`）都存在（`919-933` 行）。
  - `check_series`（`616-661` 行）：`require_nonempty`（默认 True，`185` 行）、`duplicate`（`countable_places` `560-568` 行：`table_columns` 非空数表首格，为空数标题）、`contiguous`（`634-645` 行，缺号/多出 0 以下都报）、`dangling`（`646-653` 行，在 `own_refs` 文档全文扫 `scan_references` `570-579` 行）、`format` 补零检查（`zero_pad_places` `581-602` 行）。
  - `cmd_issue`（`530-553` 行）与 `cmd_overview`（`489` 行起）从 `config["documents"]` 读六份并按 `defined` 最大号发号，不存台账。
  - `cmd_names`（`797-872` 行）与 `derive`（`56-83` 行）：读 `documents` 里的规程标题块、「有序执行测试用例」栏、用例宽表的 `英文名` 栏生成目录名。
  - `reconcile`（`1162-1240` 行）与 `landing` 段：`skill-upper` 的 `numbering.json` 提供 `landing` 配置（见 2.4 第 3 点）。

---

## 四、「用户直接改文档」相关规则的全部出现位置与测试断言

### 4.1 `plugin/skills/test-case-design/` 正文里的出现位置（按文件）

搜索词：「用户决策」「直接改」「只增不改」「用户给的」「随手」「订正」，覆盖 `SKILL.md`、`references/`、`scripts/`、`numbering.json`。

**`C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md`**

- `:21`：「**这一份分两块写**：前面一块是用户定的（可以直接改），后面一块是你判出来的（只增不改），写法见 `references/文档模板.md` 第九节。」
- `:66`：「**决策依据随做随记，分两块写。** …… **『依据的来源』栏写着 `用户给的` 那几条，单独写进前面一块（`## 用户决策`）**——用户要能一眼看到自己定的、随手就改，所以这一块可以直接改，旧值交给 git；**其余几条写进后面一块（`## 模型决策`），只增不改**——旧条目原样留着，推翻了前面的就新增一条写明订正的是哪条，回走补出来的接着往后面编号。……」
- `:76`：「测试依据 | 用户给的那个对象：给的是路径、技能名、代码或需求文本……」——**这是「测试依据的来源」，不是「用户决策块可直接改」规则**，列此仅为了区分检索命中。
- `:174`：「测试依据只有用户给的文本而没有文件时……」——同上，描述测试依据形态，与用户决策块无关。
- `:239`（第 6 步处理复查结果）：「……补了哪些、剔了哪些、凭什么写进决策依据（`DEC` 只往后追加新编号，不删改旧条目，『在哪一步』栏步骤号与回走写法按 `references/文档模板.md` 第九节『决策依据』的规则写……）……第 6 步回改只改栏目、删多余判据、补用例或标不可行，不整条删除已定义的 `TC`/`TCOV` 编号，也不在 `DEC` 里写入当前六份文档中已无定义的编号（避免触发 B5 悬空引用机械报错而与只增不改规则冲突）。」——此处「不删改旧条目」在「补了哪些、剔了哪些」语境下泛指 DEC 只追加新编号，与模板 287 行「用户决策那一块不吃这一条」存在措辞张力：SKILL.md 这一句没有区分两块。
- `:321`（「手上已经有一组用例、不是从零设计时」）：「……决策依据那份只往后加。拿到带证据的修改要求（用户给的修改，或 `skill-upper` 传来的跑测失败证据与受影响条目）也走这一节：改对应条目、缺的覆盖项按第 4 步补、决策依据只往后加、不重出六份。」——「用户给的修改」指修改要求的来源，且「决策依据只往后加」未区分用户/模型两块；列此供改写时一并检查。

**`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md`**

- `:244`：「**依据的来源**：只填三个值之一——`技能定的`、`从测试项推的`、`用户给的`。……」（三值枚举定义）
- `:250-253`（分两块写的表格，表头 `| 块 | 装哪几条 | 能不能改 |`）：
  - `:252`：`| `## 用户决策` | 「依据的来源」栏写着 `用户给的` 的那几条 | **可以直接改** |`
  - `:253`：`| `## 模型决策` | 其余几条（`技能定的`、`从测试项推的`） | 只增不改 |`
- `:257`：「**「用户决策」那一块放在前面，为的是让用户一眼看到自己定的那几条、随手就能改。**这一块可以直接改——旧的样子 git 里看得到，不必照「只增不改」另起一条写订正；改完由用户说一声，把其余五份里跟着变的地方一并改掉（比如风险等级改了，测试模型规格说明的「风险等级」栏与各条覆盖项的等级都要跟着动）。块首写一句把这些说清，照这个意思写：」
- `:259`（固定引文）：「> 这几条是你定的——「依据的来源」栏写着 `用户给的`。可以直接改，旧的样子 git 里看得到；改完让 agent 把其余五份里跟着变的地方一并改掉。」
- `:261`：「「模型决策」那一块开头也写一句，写明它只增不改。」
- `:263`：「**一条用户决策都没有时，第一块整块不写**，只写「模型决策」。正常情形不会这样：风险信息是向用户要的，至少能记下一条。」
- `:281` 小节标题：「### 只增不改」
- `:283`：「**「模型决策」那一块里，旧条目一个字不改。** 后面发现前面定错了、或者情况变了要换口径，不动那一条，新增一条，在「决定」栏里写明订正的是哪一条、为什么改。」
- `:287`：「**「用户决策」那一块不吃这一条**——那几条是用户给的输入，不是判出来的结论，可以直接改。旧值 git 里看得到，不必在文档里留一条订正链：链子会把「现在是什么」埋到文件末尾，而用户要的正是「现在是什么」。改动的记录交给 git，不在这份文档里体现。」
- `:289`：「**为什么这么严**：……这一条管的是判出来的那几条——模型怎么建、覆盖项取全没有、用例怎么导的；用户给的输入不归它管，那几条要能改，风险信息变了整套产出才调得动。」
- `:291`：「脚本按这个查：编号必须是 1 起连号（两块合起来数），中间缺号或最大号大于行数，都会被报成「只增不改」被破坏。两块分得对不对也查：「用户决策」那一块里混进别的来源、`用户给的` 那几条留在「模型决策」那一块里、决策表不在这两块里，都报错。」

**`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md`**

- `:17`：「这一份分两块写：「用户决策」是用户定的（可以直接改），「模型决策」是设计时判出来的（只增不改）。」
- `:19`：`### 用户决策`
- `:21`：「这几条是你定的——「依据的来源」栏写着 `用户给的`。可以直接改，旧的样子 git 里看得到；改完让 agent 把其余五份里跟着变的地方一并改掉。」
- `:25-26`：DEC-1、DEC-2 两行，`依据的来源` 栏为 `用户给的`（示例条目数据）。
- `:28`：`### 模型决策`
- `:30`：「这一块是设计时判出来的（`技能定的`、`从测试项推的`），只增不改——发现前面定错了，新加一条写明订正的是哪一条，原来那条留着。」
- `:49`：「注：DEC-1 与 DEC-2 记在「用户决策」那一块，其余记在「模型决策」那一块。前两条的依据只有用户那边有……分开写，用户回头要改完成准则或风险等级，一眼就找得到那两行，也看得清其余五份里哪些地方要跟着动。」
- `:51`：「注：DEC-14 是订正 DEC-11 的（两条都在「模型决策」那一块里）。按「只增不改」，DEC-11 那一行原样留着，没有回头去改——改了就看不到「先按不需要写、后来发现要复位」这个过程了，而那正是这份文档要留的东西。」

**`C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md`**

- `:29`：「……第六份「决策依据」记的是过程——这四步里每一处在几种做法里挑了一次，就记一条；用户定的与你自己判的分两块记，前一块可以直接改，见那份文件第九节。」

**`C:/Study/shared-skills/plugin/skills/test-case-design/references/异常处理.md`**

- `:9`：「拿到修改要求（用户给的修改，或跑测失败证据与受影响条目），照 `SKILL.md` 的「手上已经有一组用例、不是从零设计时」入口走——改对应条目、缺的覆盖项按第 4 步补、决策依据只往后加、不重出六份。」——「用户给的修改」是修改要求来源；「决策依据只往后加」未区分两块。

**`C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py`（代码内与规则相关的文字与常量）**

- `:96-98`（注释）：「第一块「用户决策」装「用户给的」那几条——用户拍板的，可以直接改；第二块「模型决策」装其余几条——只增不改。块名由脚本认，所以在这里定死；这两块分得对不对是机械项……」
- `:100-102`：`USER_HEAD = "用户决策"`、`MODEL_HEAD = "模型决策"`、`USER_SRC = "用户给的"`。
- `:1692-1694`（`check_decision_blocks` docstring）：「……分开的意义在用处上：用户要能一眼看到自己拍板的那几条、随手改；混在一起，他就得逐行翻『依据的来源』栏才找得出来。」
- `:1704-1706`、`:1712-1714`、`:1718-1721`：报错文案引用「「用户决策」「模型决策」这两块」「好让你一眼看到、随手就改」。
- `:2170-2171`（`--rules` 输出）：「决策依据分两块：「用户决策」（可以直接改）与「模型决策」（只增不改）；「依据的来源」栏填「用户给的」的那几条归前一块」。

**`plugin/skills/test-case-design/` 中未出现的位置**：`references/review-criteria.md`、`references/覆盖率与完成准则.md`、`references/技术选型与组合.md`、`references/技术/` 下各文件、`scripts/review_prep.py`、`numbering.json` 均不含「用户决策」「直接改」「只增不改」「用户给的」这些规则文字（grep 已覆盖整个目录）。

### 4.2 `tests/test-case-design/` 与 `evals/test-case-design/` 里的测试断言

**`C:/Study/shared-skills/tests/test-case-design/test_check_docs.py`**

- `:132-145`：`DECISION_TEXT` 夹具，用 `## 用户决策`（`:134`）与 `## 模型决策`（`:140`）两块写一张最小决策表。
- `:407-409`：用例「决策依据的头一条被删了或被改过号——这份只增不改，编号断了就是断在这儿」（把 `| DEC-1 |` 改成 `| DEC-2 |`，期望退 1 并报「编号不是从 1 起连续」「编号重复定义：DEC-2 出现 2 处」）——断言的是连号/重复，不是「旧条目文本未改」。
- `:416-423`：三条分块用例：
  - `:418-419`：「「用户决策」那一块里混进一条技能定的」（期望退 1，报「只装『用户给的』那几条」）。
  - `:420-421`：「用户拍板的那条留在「模型决策」块里」（期望退 1，报「要单独放在『用户决策』那一块」）。
  - `:422-423`：「决策表没放在这两块里——标题改了名就认不出」（把 `## 用户决策` 改成 `## 用户拍板的`，期望退 1，报「『用户决策』『模型决策』这两块」）。
- `:628-629`：用例（在 `CASES` 中）把决策依据一条 `依据` 格改为含「本机 Windows」且 `依据的来源` 仍为 `用户给的`，期望退 0「机械项全过」——依赖 `DECISION_DOC` 不查具体环境名的行为（`check_docs.py:1906-1916`）。
- `:956-1011`：`check_rules()` 断言 `--rules` 输出包含 `check_docs.USER_HEAD`、`check_docs.MODEL_HEAD`（`:1002-1007` 行）以及 `DOCS` 每个文件名（`:991-993` 行）、`覆盖项`/`对应表`（`:1008-1010` 行）。`check_rules` 没有断言「可以直接改」「只增不改」字样，但断言了 `USER_HEAD`/`MODEL_HEAD` 常量出现在输出里。
- `C:/Study/shared-skills/tests/test-case-design/test_example.py:124-147`：`check_no_env_names` 检查技能自己的 `.md`（含示例与模板）里除专门小节外不出现具体环境名，不涉及用户决策块本身。
- `tests/` 下没有其它测试断言「用户决策」块或「可以直接改」（`tests/` 全部 grep 命中只在 `test_check_docs.py` 与 `test_example.py` 两个文件）。

**`C:/Study/shared-skills/evals/test-case-design/cases/`（全部为 `agent_judge` 判据）**

- `C:/Study/shared-skills/evals/test-case-design/cases/tp01-01-TC-1-from_scratch_six_docs_script_target.yaml:46`：判据里直接断言「……决策依据分「用户决策」与「模型决策」两块、块首各有说明、DEC 从 1 起连号、每条写全四栏、第 0 步至第 5 步该记的决策都在、**第一轮之前的条目未被改动**。」——同时断言了两块结构、块首说明与「旧条目未改」。
- `C:/Study/shared-skills/evals/test-case-design/cases/tp02-03-TC-11-selfcheck_fixes_flaws_in_existing_cases.yaml:38`：「若保留或修改了几处，决策依据只在原 DEC 之后追加新编号条目，旧条目未改；改后六份文档通过 `check_docs.py`，没有新增 `Implementation Specification.md`。」——直接断言「在原 DEC 之后追加新编号条目，旧条目未改」。
- 其它 13 个 case 文件未见「用户决策」「模型决策」「只增不改」「直接改」字样（grep 已核对）；它们断言的是「六份文档齐全」「通过 `check_docs.py`」等（见 2.5 清单）。

---

## 五、简短判断（以下为判断，不是事实）

前提说明：两种方案的真实影响面，**关键取决于「六份 Markdown 视图是否继续产出、文件名/表头是否保持原样、JSON 源放产出目录还是别处」**。下面的清单按这两个条件分别展开。

### 5.1 方案 A：JSON 唯一源 + 脚本渲染六份 Markdown 视图

**若渲染出的六份 Markdown 保持现有六个文件名、标题层级、表头列名、窄表/宽表结构、编号格式、渲染到原产出目录，且每次改 JSON 后都立即重渲染**：

- 可以不改脚本解析逻辑的下游（但它们读的仍是渲染后的 `.md`，不是 JSON）：
  - `C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py`（全部检查继续对渲染产物生效）。
  - `C:/Study/shared-skills/plugin/skills/numbering-manager/scripts/numbering.py` 与 `C:/Study/shared-skills/plugin/skills/test-case-design/numbering.json`（继续读六份 `.md` 发号、查号、`names`、`reconcile`；前提是渲染出的 `.md` 在 `numbering.py issue` 运行前已落盘，见下一条）。
  - `C:/Study/shared-skills/plugin/skills/test-case-design/scripts/review_prep.py`（`scan-legacy`/`prefilter`/`diff` 继续读六份 `.md`；`diff` 依然能按 `doc_entries` 行号归属条目）。
  - `criteria-checker` 与 `review-criteria.md`（模型照旧读六份 `.md`）。
  - `skill-upper` 全部文件（`SKILL.md:100,205-214`、`references/landing.md:12-28`、`numbering.json`、`scripts/check_landing.py` 照旧按六个固定文件名确认与读取、照旧调 `numbering.py reconcile`——前提是产出目录仍有 `numbering.json` 且六份 `.md` 存在且格式不变）。
  - `coding-workflow/SKILL.md:78-80,139,145,198,214-216,250`、`GLOSSARY.md:7-13`（仍把六份当交接物，名称不变）。
  - `tests/test-case-design/test_check_docs.py`、`tests/test-case-design/test_example.py`、`tests/numbering-manager/test_numbering.py`、`checks/verify.d/90-test-case-design.sh`（只要模板/示例 Markdown 仍按现形制存在，测试与 `--rules` 断言都继续成立）。

- 必须跟着改的下游 / 机制缺口（方案 A 的真实代价所在，按影响面从大到小）：
  1. **产出写路径与编号发号的时序耦合**：`文档模板.md:58` 与 `SKILL.md:301-303` 规定每步写条目前先跑 `numbering.py issue`，而 `numbering.py` 每次从盘上六份 `.md` 现数最大号（`numbering.py:373,425-466,530-553`）。若模型只改 JSON 而 `.md` 视图未重新渲染，`numbering.py issue` 会发出重复号；要么把「改 JSON 后立即跑渲染」固化为每步硬规则（`SKILL.md:51-58,62,301-311`），要么改 `numbering.py` 去读 JSON（但那就改动了编号技能及其 `numbering.json` 契约）。同时 `SKILL.md:62` 的「每步做完随即写入，不留到最后一起写」、`:127-131` 的 `git add -- <六份路径>` 普通提交规则都要把 JSON 源纳入提交与基线判定，否则 `B0`（看六份路径是否干净）和「HEAD 与盘上一致」对 JSON 不成立，`review_prep.py diff` 也只对 `cd.DOCS` 六个路径做 diff（`review_prep.py:1120,1131-1135`），看不到只改了 JSON 未重渲染的变更。
  2. **模型写/改条目的流程整体重写**：主流程（`SKILL.md:45-66` 八步表、`:111-153` 第 6 步清空「覆盖率自检」表数据行再由主流程写入 `:130,244-248`、`:319-321` 已有用例增量入口）目前全部以「直接编辑六份 Markdown」表述；改为 JSON 源后这些步骤要改成「改 JSON → 渲染 → 检查」。第 6 步清表/写覆盖率表的动作（`SKILL.md:130,246-247`）变成改 JSON 字段再渲染，或者保留一个后处理步骤。
  3. **「用户直接改文档」规则（第 4 节全部位置）**：JSON 唯一源下，用户直接改渲染出的 `.md` 视图会被下次渲染覆盖，规则与架构冲突。要么把 `SKILL.md:21,66`、`文档模板.md:252,253,257,259,261,263,281-291`、`文档示例.md:17,21,30,49,51`、`流程.md:29`、`check_docs.py:96-98,1692-1694,1704-1721,2170-2171` 全部改写成「用户改 JSON（或由 agent 代改）」并同步改块首引文（`文档模板.md:259`）与 `--rules` 文案；要么按用户决定直接删掉这两块区分与「可以直接改」的表述，并同步改 `check_docs.py` 的 `USER_HEAD`/`MODEL_HEAD`/`USER_SRC`、`check_decision_blocks` 与 `test_check_docs.py:132-145,416-423,1002-1007` 及 `evals/.../tp01-01...yaml:46`、`tp02-03...yaml:38`。
  4. **非结构化块的 JSON 归属**：模板里的自由格式块不能直接被宽表模型承载——`Test Model Specification.md` 的「测试模型」本体（自由格式，`文档模板.md:89-90`；示例 `文档示例.md:64,84-90`）、`Test Data Requirements.md` 表下正文段（`文档模板.md:182`）、`Test Case Specification.md` 表外公共前置条件段（`review_prep.py:267-300` 会读它）、`Decision Basis.md` 块首说明句与「决定」栏含 `顺序为：`/`区间共 N 条` 的自然语言（`check_docs.py:1726-1848`）。JSON 里必须给这些块留文本字段（如 `model_body_markdown`、`data_body_text`、`procedure_narrow_rows`）并由渲染器原样输出，否则要么丢内容、要么渲染出的 `.md` 过不了 `check_docs.py`。
  5. **测试新增**：要新增「JSON → Markdown 渲染器」的测试（保证往返后 `check_docs.py` 零错零提示、与模板表头一致），以及 `tests/test-case-design/test_example.py` 若示例源也改 JSON 则必须重写其 `split_example` 与 `check_numbering_config`。`checks/verify.d/90-test-case-design.sh:50-54` 会自动执行 `tests/test-case-design/test_*.py`，无需改脚本。
  6. **evals 的判据字面风险（需确认不是纯事实）**：若产出目录除六份 `.md` 外**新增** JSON 文件，`tp04-01-TC-7-cc_skill_no_seventh_six_docs.yaml:33` 的判据写「`out/word-count/` 里**只有六份文档**且通过 `check_docs.py`」，LLM 判官可能因多出 JSON 文件判不符合（同样 `tp01-01:36` 写「中有六份文件」未说「只有」，风险小）；建议在方案 A 下同步检查 15 条判据文本或规定 JSON 源放临时目录/子目录。若 JSON 源在产出目录还会被 `skill-upper` 的 `landing.md:14-24`（只认六个固定文件名，不排斥其它文件）放过，但更要注意下一条。

- **若六份 `.md` 视图不再产出（只保留 JSON，或改名/搬目录/改表头）**：影响面扩大为——
  - `check_docs.py` 全脚本（`DOCS`、全部 `*_COLS`、`tables`/`pick_all` 等）必须改写为读 JSON 或删掉重建；
  - `numbering.py` 与 `numbering.json`（`documents`、`define.table_columns`、`derive.order_field`/`name_field`/`case_columns`、`dangling_documents`）必须改写；否则 `numbering.py check`/`reconcile` 会因 `dangling_documents` 缺文件或 `texts[...]` 缺键直接退 2（`numbering.py:679-682,919-933,1200`）；
  - `review_prep.py`（`cd.DOCS` 读取、`tables` 解析、`git diff -- cd.DOCS`、`doc_entries` 行号映射）必须改写；
  - `skill-upper` 必须跟着改：`SKILL.md:100,205-220,241`、`references/landing.md:12-28,44-47,67-69,106,122-124,194-195,201-208`（先按六个固定文件名确认六份存在、模型读六份写落地方案）、`numbering.json`（`infeasible.document`/`id_column`/`case_column` 与 `anchors.document` 引 `Implementation Specification.md`）、`scripts/check_landing.py:255-260`（要求产出目录有 `numbering.json`）；
  - `coding-workflow/SKILL.md` 第 2.3 节列出的六处条款与 `GLOSSARY.md:7-13`（「六份」产出表与交接物名）；
  - `evals/test-case-design/` 全部 13 条查六份的判据、5 套含六份的 fixtures（30 份 `.md`）必须重做，`evals/` 下存量 66 份六份实例也失去新契约下的参照意义；
  - `tests/test-case-design/` 两个测试文件与 `tests/numbering-manager/test_numbering.py` 中依赖 Markdown 表格/六份文件名的部分必须重写。

### 5.2 方案 B：六份保持 Markdown 唯一源 + 机器数据用脚本生成 JSON

- **不受影响（不需要改）的部分**：
  - 六份模板与示例的格式定义：`文档模板.md`、`文档示例.md`（除新增「何时导出 JSON」一句说明外）。
  - `check_docs.py` 与 `test_check_docs.py`、`test_example.py`：继续读/测六份 Markdown，一切照旧。
  - `numbering.py` 与 `numbering.json`：继续从六份 Markdown 发号、查号、`names`、`reconcile`，零改动。
  - `review_prep.py`：继续按 `cd.DOCS` 扫六份、`git diff`、预筛、`doc_entries`，零改动。
  - `review-criteria.md`、`criteria-checker` 派单（`SKILL.md:159-222`）：照旧读六份 `.md`。
  - `skill-upper` 全部（`SKILL.md:100,205-214,241`、`references/landing.md:12-28,44-47,154-170`、`numbering.json`、`scripts/check_landing.py`、`scripts/check_landing_spec.py`）：照旧读六份 `.md`、要求产出目录 `numbering.json`、调 `numbering.py reconcile`；不用改。
  - `coding-workflow/SKILL.md` 六处条款、`GLOSSARY.md:7-13`：不用改。
  - `evals/test-case-design/cases/` 13 条「六份齐全/通过 `check_docs.py`」判据、5 套 fixtures（30 份 `.md`）、`evals/` 下 66 份存量六份：全部继续成立，不用改。
  - `checks/verify.d/90-test-case-design.sh`：自动执行新增的 `tests/test-case-design/test_*.py`，无需改脚本。
- **需要新增/修改的部分（影响面远小于方案 A）**：
  1. **新增导出脚本**（判断：放在 `plugin/skills/test-case-design/scripts/`，可 `import check_docs as cd` 复用 `cd.tables`/`cd.pick_all`/`cd.field_values`/`cd.doc_blocks`/`cd.defined`/`cd.referenced`，与 `review_prep.py:21-22` 同样的做法，零改 `check_docs.py` 现有函数）：把六份 Markdown 解析成一份 JSON。需要处理的非宽表块同 5.1 第 4 点（TM/TP 块字段与自由本体、DATA 表下正文、用例表外前置条件段、DEC 两块与块首说明句、窄表 TP 的读取特殊点）；若 JSON 只覆盖宽表类结构化条目（TCOV/TC/DATA/ENV/DEC、对应表、覆盖率自检、各批落到哪、TRACE 表），解析复用的难度低。
  2. **JSON 的落点、新鲜度与提交规则**：Markdown 在多个步骤会被改（`SKILL.md:62` 每步随写、`:151-153,237-248` 第 6 步多轮回改、`:321` 增量入口、用户或外部改文档），JSON 是派生缓存，必须在每次改动后重跑导出；要定清楚放哪（产出目录里还是临时目录/别处）、是否入库、`SKILL.md:127-131` 的 `git add -- <六份路径>` 是否把 JSON 一并提交或忽略。若 JSON 放产出目录并标为生成物，要同步考虑 `evals` 判据「只有六份文档」的字面风险（同 5.1 第 6 点）与下面第 4 条陷阱。
  3. **新增测试**：为导出脚本写单元测试（`tests/test-case-design/test_*.py`，会被 `90-test-case-design.sh:50-54` 自动跑到），如把 `文档示例.md` 拆出的六份跑导出、断言字段齐全；可顺带在 `test_example.py` 加一条「示例导出 JSON 字段完整」。
  4. **一个真实的编号对账陷阱（判断，有代码依据）**：`numbering.py reconcile` 的 `reconcile_forward`（`C:/Study/shared-skills/plugin/skills/numbering-manager/scripts/numbering.py:1018-1047`）把传进来的成品路径读成一个大 `blob`，在全文里用正则找每个编号是否出现；若导出的 JSON 文件落在成品目录、或被当作成品路径传给 `reconcile`，JSON 里包含全部 `TM`/`TCOV`/`TC`/`TP`/`DATA`/`ENV` 编号会让 `forward` 检查全部命中而**假通过**（`backward` 同理会被 JSON 里合法编号喂饱）。因此方案 B 下要么不把 JSON 放成品路径、要么让 `check_landing.py`/调用方排除它；不要在 JSON 里放「成品路径」扫描范围。
  5. **「用户直接改文档」规则（第 4 节）与方案 B 天然兼容**：Markdown 仍是唯一源，用户照旧可直接改 Markdown（改完重跑导出即可），不强迫改这些规则；是否删除/改写「用户决策块可以直接改」规则是独立决策，与方案 B 不冲突。若最终决定删除，则第 4 节列出的正文位置和 `check_docs.py` 的 `check_decision_blocks`/`USER_HEAD`/`MODEL_HEAD`/`USER_SRC` 及对应测试、eval 用例仍需按决定同步改；与 JSON 方案无关。
  6. 方案 B 下现有下游**没有一处必须改读 JSON**：所有下游（`check_docs.py`、`numbering.py`、`review_prep.py`、`skill-upper`、`criteria-checker`）继续读六份 `.md` 即可工作；只有将来某个下游明确想省掉对 Markdown 的解析时，才需单独改那一个下游（如让 `numbering.py` 改读 JSON 定义处，代价是用户手改 Markdown 后未重跑导出时发号/对账会读到过期数据）。

### 5.3 一句话对比（判断）

- 方案 A 的「不变」条件很苛刻：必须让渲染视图与现有六个 Markdown 逐项兼容，且要重写主流程写路径、git 提交/基线、第 6 步清表写表、以及第 4 节全部「用户直接改文档」规则，并处理非结构化块与发号时序；若不保留 Markdown 视图，则 `check_docs.py`、`numbering.py`、`review_prep.py`、`skill-upper`、`coding-workflow`、`evals` 全部跟着改。
- 方案 B 的改动集中在「新增一个导出脚本与其测试、加上在流程里规定导出时机与 JSON 落点」，对现有六个下游（含 `skill-upper` 与 `evals` 的 13 条判据、30 份夹具、96 份存量 `.md`）零改动；代价只是 JSON 是派生物、需要保证每次 Markdown 变更后重导，且要避开把 JSON 误当成品喂给 `reconcile` 的对账假通过陷阱。




