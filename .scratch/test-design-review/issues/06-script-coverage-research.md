# test-case-design 现有脚本核对能力盘点

Type: research
Status: resolved

## Question

`test-case-design` 与同插件 `numbering-manager` 现有脚本已经能自动做哪些机械核对？对照独立复查的四段正文口径与今天实测中子代理额外做的核对项，哪些已经由脚本覆盖、哪些尚未覆盖但可以纯脚本化（不需要语义判断）、哪些本质上必须靠模型判断？

本票是 AFK research 票（不是 HITL）：由子代理调用 `Skill` 工具（`skill: "mattpocock-skills:research"`）调查本地一手源码与配置后，把完整结论写入 `context/research-06-script-coverage.md`，本票 `## Answer` 记要点与链接。

### 必须核查的一手文件（全部在 `C:\Study\shared-skills` 下）

1. `plugin/skills/test-case-design/scripts/check_docs.py` 全文：列出它做的每一项检查（含 `--rules` 输出的完整规则说明）、退出码语义、是否调用外部脚本以及调用方式；明确它在执行过程中**是否会写任何文件**。
2. `plugin/skills/test-case-design/numbering.json` 全文（已摘在 `context/eval-assets.md` 第 2 节，以源文件为准核对）。
3. `plugin/skills/numbering-manager/scripts/numbering.py` 全文与 `plugin/skills/numbering-manager/SKILL.md`：`overview`、`issue`、`names`、`check`、`reconcile` 五个子命令各自检查什么、输入 JSON 配置怎么写、输出什么；重点从源码确认：
   - `check` 的 `contiguous`、`dangling_documents`、`define`（headings/bold/table_columns）分别检查什么方向、检查文档的哪些位置（全文正则还是指定表格列/标题/栏位）；
   - `names` 与 `reconcile` 对 `TP-` 的 `derive` 模板、`order_field`（有序执行测试用例）做哪些校验（能否查出 TP 有序列表里 TC 多一条/少一条/顺序错/目录名与 TC 英文名不符）；
   - 要支持更多检查项，哪些只需改 `numbering.json` 配置即可实现（不需要改 `numbering.py` 代码），哪些必须扩展代码。
4. `plugin/skills/test-case-design/SKILL.md` 第 111–127 行（第 6 步独立复查与第 7 步终检）、`references/文档模板.md`（各文档节标题、栏目名、「判据落在哪一层」「覆盖项 ↔ 用例对应表」「覆盖率自检」块的确切表格结构）、`references/覆盖率与完成准则.md`（覆盖率 N、T 与算式定义）。
5. `tests/test-case-design/test_check_docs.py`、`tests/test-case-design/test_example.py`、`tests/numbering-manager/test_numbering.py`：用于佐证上述检查项的行为边界（如 `dangling_documents` 具体报什么错），引用时给文件路径 + 行号或测试函数名。

### 逐项归类的对照清单（每一项都要给出三栏归属之一 + 证据）

三栏定义：
- **栏 A（现有脚本已覆盖）**：写明由哪个脚本哪个参数/配置项覆盖、检查精度与已知盲区（例如只查表格列不查散文）。
- **栏 B（现有脚本未覆盖，但可纯脚本机械判定）**：写明为什么不需要语义理解（纯字符串/编号/集合/计数/固定取值比对）、输入数据是否已经结构化在六份文档固定栏目里、建议由主流程在子代理之前跑还是并入 `check_docs.py`（只陈述可行性事实与影响面，最终取舍留给本图 grilling 票 03）。
- **栏 C（必须模型判断）**：写明为什么机械规则判不准，以及机械预筛能帮模型缩小到什么候选范围。

逐项清单：

1. **第 6 步四段正文（第 117、119、121、123 行）逐段拆解**：
   - 第 117 段「判据落在『要读执行过程』那一层的用例」：先核「哪些用例的判据落在该层」能否脚本筛出（`references/文档模板.md` 里该栏确切栏目名与取值）；再核「预期结果里哪条是可有可无的附带动作」为什么必须判断，脚本能否预筛出含「同时/另外/并提示/附带」等句式或特定关键词的候选行。
   - 第 119 段「判据判依据要求的事、不把回复措辞当判据」：「判据落在哪一层」取值与「预期结果」栏提到回复措辞/stdout 文本的候选能否脚本预筛；判断「依据是否要求向用户说明（回复本身即交付物）」为什么必须对照测试依据语义。
   - 第 121 段「输入指代」：用例「输入」栏是否为「用户会说的那句话」还是命令行参数/引号原样文本能否机械区分（给出判定难度与边界）；指代词（「这段」「上面那段」等）出现能否脚本定位；指代是否唯一为什么必须判断。
   - 第 123 段「无关动作」：输入/前置条件里出现编译、运行、安装工具链、找源码、读取源码文件路径等动作能否脚本扫描出候选；「该动作是否从预期结果引不出来、夹具是否预期用得上」为什么必须判断。
2. **今天实测中三次派发额外要求子代理核对的项目**（实测 prompt 全文见 `context/prompts-and-rules.md` C 组样本 1～3，Bash 命令样本见 `context/raw-stats.json`）：
   - 编号类：DEC 是否 1 起连号（`contiguous: true`）；`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`、`TCOV-`、`TM-` 编号非空、重复、形制检查；`DATA-`/`ENV-` 在 `Test Case Specification.md` 与 `Test Procedure Specification.md` 中的引用是否存在悬空（核对 `dangling_documents` 实际语义）。
   - `TP` 与 `TC` 关系：TP「有序执行测试用例」列出的 TC 编号集合是否与该批应覆盖的 TC 一致（脚本能否判断「应该包含哪些 TC」，还是只能判断「TP 列出的 TC 都存在且目录名按模板派生正确」——注意区分这两件事！）；用例目录名 `tp18-<位次2位>-TC-<号>-<英文名>` 与 TC「英文名」列是否一致（对照 `numbering.py names` 能力）；`Test Procedure Specification.md` 开头计数句、「各批落到哪」行与 TP 条目一致性。
   - 「覆盖项 ↔ 用例对应表」与 `Test Case Specification.md` 用例定义：`Test Case Specification.md` 的覆盖项对应表格式（去 `references/文档模板.md` 第八节核实表结构），脚本能否核对「对应表里出现的 TC 都存在」「某 TC 没有出现在任何对应表行（主流程第 113 行留空行检查）」「对应表行数与某 TC 数量声明一致」；以及为什么「对应表说这条 TC 能判这条 TCOV，实际上 TC 预期判不了 TCOV」必须模型判断。
   - 「测试模型」↔ `TCOV` 对应（如 TM 等价类 E1～E31 与 TCOV-190～220 一一对应是否错位）：从 `references/文档模板.md` 看 TM 文档表格结构里有没有可追溯字段能机械关联到 TCOV，还是只有自然语言描述。
   - `Decision Basis.md`（DEC 条目）文本中写的数量、清单、顺序、编号引用（如「DEC-61 说公开函数单列四类」「DEC-65 顺序描述」「开头计数句说 16 条规程」）与实际文档条目计数是否一致：哪些计数句是固定位置固定格式可脚本比对，哪些是嵌在自然语言句子里只能部分正则提取。
   - 预期结果事实正确性（如退出码、stdout message 原文、公开函数返回类型 `list` 还是 `tuple`、错误优先级顺序是否与源码/`README.md`/`stage-design-3.1.md` 一致）：为什么必须读依据与源码语义（以及脚本能否做「测试依据固定字符串常量是否原样出现在预期结果里」这类有限字面值核对，说明其局限）。
   - 禁用词、非 BMP 字符、U+FE0F、特定字样（如实测派单里提的 `WSL2`、`Docker`、`本机 Windows`、`references/`、`GB/T`、`TD1`～`TD4`）、`英文名` 格式（只小写字母数字下划线、小写开头、无编号）：逐项对照 `check_docs.py --rules` 与源码确认哪些已查、哪些没查（例如 `英文名` 正则在 `numbering.json` 或 `check_docs.py` 里有没有强制）。

### 执行约束（严格遵守）

- 先调用 `Skill` 工具 `mattpocock-skills:research` 获取调研方法要求；本任务全部基于本地源码与文档一手证据，不需要联网搜索（除非技能内要求引用格式，本地证据标注绝对路径 + 行号即可）。
- **只读源码与配置，不修改 `C:\Study\shared-skills` 下任何被测仓库文件，不执行 `git switch` / `git checkout` 切分支，不 commit、不 push，不动第三方插件缓存。**
- 如需运行 `check_docs.py` 或 `numbering.py` 验证行为：**必须先通读其源码确认不写文件**；确认只读后才可对 `C:\Study\shared-skills\evals\test-case-design\test-case-design\`（或 `--rules`）运行只读命令。若拿不准或需要写临时产出目录测试，一律在 `C:/Study/work/.tmp/research-06-script/` 下操作，用完整个目录删除。
- 完整调研报告用 Write 写到 `C:/Study/shared-skills/.scratch/test-design-review/context/research-06-script-coverage.md`，正文用中文，不用 emoji、不用码点大于 U+FFFF 的字符、不用 U+FE0F；每条结论标注来源文件路径 + 行号（或子命令名 + 行号）。按「栏 A / 栏 B / 栏 C」组织汇总表，再按上述 1、2 各大项给详细证据与缺口成因。
- 返回给主代理一段**摘要**（不超过 1,500 字）：三栏各包含哪些要点的精炼清单、`check_docs.py` 与 `numbering.py` 各自最重要的能力边界（尤其「TP 列表包含哪些 TC」与「`dangling_documents` 方向」的源码结论）、以及确认落盘文件已写入的路径与字数。不要把全文贴回给主代理。

## Answer

完整报告已落盘：[research-06-script-coverage.md](../context/research-06-script-coverage.md)（含栏 A/B/C 汇总表、逐项源码行号证据、只改 `numbering.json` 即可实现的检查与必须改代码清单，以及对真实目录只读运行和临时目录改坏副本实测验证记录）。全部结论均核对源码与实测，要点如下。

### 一、两个脚本的总边界

- **`check_docs.py` 不写文件**，只读文件并 `subprocess.run` 捕获输出调 `numbering.py` 的 `check` 和 `names`（**不调** `reconcile`/`overview`/`issue`）。退出码：0（只有 warn 也退 0）、1（`rep.err` 报错，含 `names` 退 2 被转错误）、2（用法错误、非 UTF-8、缺 `numbering.json`、找不到编号脚本、`check` 异常退码等）。
- **六份文档缺任意一份，就整批跳过编号检查与目录名比对**（`check_docs.py` 第 1450–1451 行，单测 `tests/test-case-design/test_check_docs.py` 第 198–199 行断言）：此时 DEC 连号、补零、DATA/ENV/TC 悬空、`TP` 目录名派生全都不查。第 6 步六份已齐时会正常触发。
- **`dangling_documents` 方向是单向「引用 → 定义」**：在该系列点名的文件**全文逐行正则** `前缀(\d+)` 扫（含散文、任意列、目录名子串），凡编号不在定义集合里即报「引用了没有定义处的 XX-n」。不查「定义了没人引用」，且要求列出的文件都存在。
- **`TP` 的 `names` 只保证「按 `order_field` 顺序派生的目录名与 TC 英文名模板一致」**：`order_field` 空、引用的 TC 不在 TC 表里、英文名空、超位宽时整批退 2。它不查同 TP 内重复 TC、不查业务上漏排了哪条 TC、不看磁盘真实目录；`check` 不读 `order_field`；`reconcile` 完全不碰 `derive`/`order_field`（只做成品编号双向与锚点对账）。

### 二、三栏结论摘要

- **栏 A（现有脚本已覆盖，今天子代理大量重复手工核对的就是这些）**：
  - `DEC-` 1 起连号（`contiguous`）、7 前缀非空（`require_nonempty` 默认开）与定义处/悬空文件内的补零、`duplicate`（有限来源口径）、`DATA-`/`ENV-` 在 Case/Procedure 两文档内引用悬空及 `TC-` 在 Procedure 的引用悬空；
  - 两张对应表与模型「依据 → 模型」表的编号存在性、无孤儿 TC、非「不可行」不留空；覆盖率自检表内 **T/N/算式**核对；
  - 「英文名」`fullmatch [a-z][a-z0-9_]*` 非空及编号起头检查（限特定写法，见下漏面）；评测批「用例目录名」与 `names` 派生列表全等比对；
  - `WSL2`/`Docker`/`本机 Windows`（后一组豁免 DEC）与 `references/`、`GB/T`、`TD1`～`TD4`（六份全查）；「判据落在哪一层」取值与脚本执行器单向核对。
  - 未查的格式类：**非 BMP 字符与 U+FE0F 均不查**（已实测 `rc=0`）；脚本批「用例目录名」完全不查（xlsx-merge 全是脚本批）。
- **栏 B（未覆盖但可纯脚本机械判定，含纯机械预筛）**：
  - 补漏与格式：非 BMP 与 U+FE0F 扫描；修 `- **英文名**：` 列表前缀漏检、英文名中段含编号与跨条目重名、`duplicate` 对 `table_columns` 系列只数表首格漏掉加粗的问题；脚本批「用例目录名」核对（若填了）；「各批落到哪」同行多 TP/重复行/行内执行器与 TP 块执行器一致性。
  - 只改 `numbering.json`（不改代码）即可做：给 `DATA-`/`ENV-`/`DEC-` 等扩 `dangling_documents` 文件名覆盖更多引用文件（含散文中的 `DEC-n` 引用存在性）、补引用补零覆盖；但 `numbering.project.json` **不能重配同前缀系列**（报「系列重复定义」退 2），只能新增系列，因此改技能默认 `numbering.json` 会影响所有用它的产出。
  - 需修 `check_docs.py` 代码的实测漏洞：
    1. `check_docs.py` 第 1076 行把 TP 块全文 `mentioned` 当 `order` 汇总，TC 只在「启动」栏提一句就被算成「已排」（实测复现漏排仍 `rc=0`）；
    2. `ordered_refs` 整行 `findall` 会把 `order_field` 括号说明里的 TC 编号算进位次（实测把 `TC-16` 插到位次 02）；
    3. `names` 任一 TP 出错整批无输出退 2，连带 `check_docs.py` 把所有 TP 目录名比对整批跳过。
  - 其它可脚本项：模型/规程逐块字段齐全、`可追溯性` 必含 `TM-`、DEC `依据的来源` 三值枚举、DATA/ENV 区间写法（如 `DATA-1～DATA-5`）展开消孤儿误报、按 git/快照基线比对 DEC 旧条目正文未被改（有基线前提）。
  - **候选预筛（可直接压缩子代理阅读面）**：第 6 步四段正文里，「筛出判据层为该值的 TC」「输入栏用户话术 vs 命令行/引号粗分桶」「指代词字面定位（100% 准确）」「无关动作关键词扫描」「措辞/附带动作候选句式」均为纯机械预筛，可在派子代理前先筛出候选子集，只让子代理审候选行（报告第 3.5 节专门对比了「主流程子代理前跑预筛」与「并入 `check_docs.py`」的影响面）。
- **栏 C（必须模型判断）**：附带动作该不该删、判措辞还是判产物/依据是否要求回复交付（含析取式「或/且」取舍）、指代是否唯一与豁免边界、动作/夹具是否从预期结果引得出（含源码作夹具合法性）；TP 业务上应含哪些 TC 与顺序合理性（脚本只能查引用存在和派生名，查不了业务完备性）；TC 预期能否真判对应 TCOV；TM 元素与 TCOV 语义一一对应；预期结果事实正确性（退出码、message、返回类型、优先级顺序，须读依据与源码控制流且依据优先于实现）；DEC 散文概念计数与引用内容相符；落地方式名字通用规则。

### 三、对本图后续票的直接提示（已在各 open 票中同步）

1. **先要主流程跑现成 `check_docs.py`，再谈新脚本**：今天子代理手工 grep/写 python 核对的禁用词、英文名基本形制、编号悬空、DEC 连号、覆盖率表内 N/T 算式、对应表编号存在性大多在栏 A 已被脚本覆盖——子代理在做重复劳动。票 03 优先决定「主流程在派子代理前先跑现成脚本并声明子代理免查已覆盖项」。
2. **若要依赖脚本查 TP/目录名，需先决定是否补上述 5 个实测漏检洞**（尤其 `mentioned` 误判已排、脚本批目录名不查）。
3. **「旧条目只增不改」是近似保护**：第 127 行原文说「有旧条目被删改过都报错」，实测 `contiguous` 只查数字集合 `{1..max}`，改旧条目正文、删中间一条再末尾补号顶替都不报错；真查旧条目改动需 git/快照基线 diff（栏 B）。
4. **「预筛候选再派子代理」是新选项**：对四段正文先用机械规则筛出候选行，能直接把子代理阅读量从几百条 TC 压到候选子集，供票 03 与票 04 联合取舍。
