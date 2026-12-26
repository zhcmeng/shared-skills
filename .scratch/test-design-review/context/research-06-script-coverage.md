# test-case-design 与 numbering-manager 现有脚本核对能力盘点（票 06 调研报告）

调研日期：2026-12-26
调研方式：按 `mattpocock-skills:research` 要求，全部结论追溯本地一手源码、配置、模板与单测，逐条标绝对路径与行号（或测试函数名），不做联网检索。所有推断均先读源码确认只读后才运行验证；需改坏文档的边界验证一律在 `C:/Study/work/.tmp/research-06-script/` 下复制副本进行，验证后已整个删除。

为便于引用，下文用简称指代以下绝对路径（首次出现后每条仍给出具体行号或函数名）：

- `check_docs.py` = `C:\Study\shared-skills\plugin\skills\test-case-design\scripts\check_docs.py`
- `numbering.py` = `C:\Study\shared-skills\plugin\skills\numbering-manager\scripts\numbering.py`
- `TCD_SKILL.md` = `C:\Study\shared-skills\plugin\skills\test-case-design\SKILL.md`
- `NUM_SKILL.md` = `C:\Study\shared-skills\plugin\skills\numbering-manager\SKILL.md`
- `numbering.json`（技能默认配置）= `C:\Study\shared-skills\plugin\skills\test-case-design\numbering.json`
- `config.md` = `C:\Study\shared-skills\plugin\skills\numbering-manager\references\config.md`
- `commands.md` = `C:\Study\shared-skills\plugin\skills\numbering-manager\references\commands.md`
- `文档模板.md` = `C:\Study\shared-skills\plugin\skills\test-case-design\references\文档模板.md`
- `覆盖率与完成准则.md` = `C:\Study\shared-skills\plugin\skills\test-case-design\references\覆盖率与完成准则.md`
- `test_check_docs.py` = `C:\Study\shared-skills\tests\test-case-design\test_check_docs.py`
- `test_example.py` = `C:\Study\shared-skills\tests\test-case-design\test_example.py`
- `test_numbering.py` = `C:\Study\shared-skills\tests\numbering-manager\test_numbering.py`
- `prompts-and-rules.md` = `C:\Study\shared-skills\.scratch\test-design-review\context\prompts-and-rules.md`（实测 C 组三份独立复查 prompt 在第 1748–1863 行：样本 1 第 1750–1768 行、样本 2 第 1770–1806 行、样本 3 第 1808–1863 行；B 组规则原文在第 128–158 行）

---

## 一、两个脚本的总边界（源码级结论）

### 1.1 `check_docs.py`：是否写文件、调用外部脚本的方式、退出码、运行前置条件

**（1）运行中不写任何文件。** 通读全文 1–1511 行可确认：

- 只 `import json, re, subprocess, sys` 与 `from pathlib import Path`（`check_docs.py` 第 41–45 行），全文没有 `write_text`、`write_bytes`、`open(..., "w"/"a")`、`mkdir`、`unlink`、`rename`、`tempfile` 等写盘调用（`tempfile` 只出现在测试文件里）。
- 对 `SKILL.md` 只 `read_text(encoding="utf-8")`（第 181、210 行）；对六份产出只 `p.read_text(encoding="utf-8")`（第 1439 行）；对 `numbering.json`、`numbering.project.json` 只调 `is_file()` 拼路径字符串传给子进程（第 416–422、1418–1422 行），自己不解析也不改写配置。
- `prefer_utf8`（第 1277–1293 行）只调 `sys.stdout/sys.stderr.reconfigure(encoding="utf-8")`，改的是标准流编码，不碰盘。
- 唯一外部进程调用是 `numbering_call(subcmd, root, configs, extra=())`（第 425–432 行）：拼命令 `[sys.executable, str(NUMBERING), subcmd, str(root)] + extra + 各 --config + ["--json"]`，以 `subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")` 同步执行并捕获标准输出，**不传 `--out` 之类的写参数，也不重定向到文件**。
- 它只调 `numbering.py` 的两个子命令：`numbering_check` 调 `check`（第 435–437 行），`numbering_names` 调 `names`（第 463–465 行）。**从不调用 `numbering.py` 的 `reconcile`、`overview`、`issue`**。
- `numbering.py` 本身也只读不写（`numbering.py` 第 23 行只导入 `Path` 做读操作；`read_text` 第 297、380、910、962 行，`is_file`/`exists`/`stat`/`rglob` 均为读操作；`NUM_SKILL.md` 第 46 行亦明写「脚本只读不写：除标准输出外不动盘上的文件」）。
- 实测验证：在 `PYTHONDONTWRITEBYTECODE=1` 下运行 `check_docs.py --rules`、`check_docs.py` 指向 `C:\Study\shared-skills\evals\test-case-design\test-case-design\` 与 `C:\Study\work\evals\xlsx-merge\test-case-design`，两者均输出「共 0 处错误，0 处提示。」、退出码 0；运行前后 `git -C C:\Study\shared-skills status --short` 完全一致，`scripts/__pycache__` 内 `.pyc` 时间戳仍为 12-21/12-22 旧值，未新增或改写任何文件。

**（2）退出码语义（`check_docs.py`）。**

| 退出码 | 含义 | 源码触发位置（`check_docs.py`） |
|:---|:---|:---|
| 0 | 机械项全过。注意**只有提示（`[提示]`、`rep.warns`）时照样退 0**（如孤儿 DATA/ENV、`判据落在哪一层` 栏缺失、覆盖率自检漏列覆盖项、四块外顶层小节、各批落到哪缺执行器栏跳过目录名比对） | 第 1503–1506 行（`if rep.errors == 0: ... return 0`）；`Report.warn` 只加 `self.warns` 不加 `errors`（第 396–402 行） |
| 1 | 发现契约错误或编号/派生错误。含：任一 `rep.err`；六份文档一份都没读到；`names` 返回 2（用例目录名派生失败）时其错误被转成 `rep.err` 记入 `PROC_DOC` | 第 1445–1447 行（全缺退 1）、第 1478–1480 行（`names_errors` 转 `rep.err`）、第 1507 行（`return 1`） |
| 2 | 用法或输入/环境错误，编号检查没正常跑起来。含：参数个数不是 1（且不是单独的 `--rules`）；产出目录不存在；`SKILL.md` 两张词表解析出的词数过少（`banned < 5` 或 `scheme < 3`）；产出目录缺 `numbering.json`；找不到同插件 `numbering.py`；任一存在的产出文档非 UTF-8 或读取 OSError；`numbering.py check` 返回非 0/1 或返回的 JSON 结构不符（例如 `dangling_documents` 指向的文件不存在、`numbering.project.json` 与主配置前缀重复导致 `numbering.py` 退 2）；`numbering.py names` 退 2 但输出不是合法 `{"errors": [str,...]}` 或返回 2 以外的其它异常码 | 第 1395–1400 行（`--rules` 与用法）、1401–1404 行、1406–1416 行、1418–1427 行、1438–1442 行、453–460 行（`numbering_check`）、480–487 行与 1456–1458 行（`numbering_names`） |

单测佐证：`test_check_docs.py` 的 `NUMBERING_CASES`（第 161–177 行：缺 `numbering.json`、坏 JSON、项目配置前缀重复 `系列重复定义：TC-` 均期望退 2；`EXT-` 缺号与 `TC-01` 补零、`TC-9` 悬空期望退 1）、`check_non_utf8_doc`（第 798–812 行）、`check_missing_numbering_script`（第 765–795 行）；以及 `CASES` 中「决策依据里照实记下当时定的是哪一种具体环境……不报」（第 619–621 行）、「清单里有覆盖项没进这一块：报提示，不报错」（第 581–583 行）。

**特别注意三个跨命令退码转换细节：**

1. `numbering.py names` 遇到「用例目录派生不出来」（如某 TP 的 `order_field` 空、引了不存在的 TC、TC 英文名为空、超模板位宽）时，自身返回的是 **2**（`numbering.py` 第 847–849 行），不是 1；`check_docs.py` 的 `numbering_names` 把合法的 `returncode == 2` 且 `errors` 全为字符串的情况视为「可继续」（返回 `fatal=False`，第 480–485 行），随后在 `main` 第 1478–1480 行转成 `rep.err`（每条算一处错误，最终 `check_docs.py` 退 **1**）。而 `numbering.py check` 返回 2（如配置错、`dangling_documents` 文件缺失）则是 `fatal`，`check_docs.py` 直接退 **2**（第 1453–1455 行）。
2. `numbering.py names` 是「整批全有或全无」：任何一条规程或任一用例有问题，`problems` 非空就整体退 2、不输出任何部分的 `procedures`（`numbering.py` 第 847–849 行；单测 `test_missing_case_and_name_exits_2_whole_batch` 第 636–662 行验证 stdout 不含任何 `tp..-` 名字）。连带后果是 `check_docs.py` 的 `names_map` 整个变成 `None`（第 480–483 行），`check_case_dirs` 第 772–773 行见 `names_map is None` 直接返回——**一处派生失败会让所有 TP 的「用例目录名」栏比对全部跳过**（虽然那条派生错误本身已被记为 `rep.err`）。
3. **六份文档只要缺任意一份**（`missing` 非空），`check_docs.py` 第 1450–1451 行只打印 `SKIP_NOTE`（「六份不齐，编号检查与目录名比对跳过」），**完全不调 `numbering.py check` 和 `names`**！也就是说，缺一份文档时，DEC 是否 1 起连号、`TC-01` 补零、DATA/ENV/TC 悬空引用、`TP` 目录名派生等全部编号检查都不执行（契约检查照做，最后因「缺这份文档」`rep.err` 退 1）。单测 `test_check_docs.py` 第 198–199 行明确断言了这一点。

**（3）`--rules` 打印的完整规则清单与源码差异。** 实测运行 `python check_docs.py --rules`（只读，退 0）输出如下六块（对应 `check_docs.py` `print_rules()` 第 1296–1388 行；与源码检查常量同源）：

1. **【查哪几份】**：六份英文文件名（`Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Decision Basis.md`，常量 `DOCS` 第 52–58 行），缺一份报错且跳过编号与目录名比对；产出目录还要有 `numbering.json`（可选 `numbering.project.json`）。
2. **【禁用词】**（全部按 `w in text` **子串匹配**，`check_words` 第 1252–1262 行，不做整词边界判断、不剔代码块、不剔表头行）：
   - 第一组（17 个，六份全查，含 `Decision Basis.md`）：从 `TCD_SKILL.md`「## 必须照写的几个词」表右列按顿号/斜杠拆开，排除 `NOT_BANNED = {"测试用例", "测试数据", "统写成「要」"}`（第 163、177–199 行）后得到：**测试条件、测试的证据、被测对象、覆盖点、覆盖目标、测试脚本、测试流程、测试用例文档、正确用例、错误用例、逐条方式、最少用例方式、测试完备性准则、测试充分性准则、未定义行为、未指定功能、优先级**（词源见 `TCD_SKILL.md` 第 166–179 行）。
   - 第二组（3 个具体环境名，`ENV_WORDS = ("WSL2", "Docker", "本机 Windows")` 第 173 行）：来自「## 六份里不许出现的东西」表左列（`scheme_words()` 第 202–225 行整词收不拆），**只查除 `Decision Basis.md` 外的五份**（`words_for` 第 1239–1249 行，`check_env_word_scope` 单测第 930–945 行、`CASES` 第 619–621 行佐证豁免）。
   - 第三组（6 个 `LEAKED = ["references/", "GB/T", "TD1", "TD2", "TD3", "TD4"]` 第 140 行）：**六份全查（含 `Decision Basis.md`）**。注意因为是子串匹配，`TD1` 也会命中 `TD10`、`TD12`，`references/` 也会命中 `myreferences/x`。
   - 第四组（通用规则，脚本明写「不是机械检查项，靠人看」）：不写落地方式的名字、它自己的配置文件名、它给判据留的目录名（`TCD_SKILL.md` 第 183 行；`--rules` 第 1331–1332 行）。实测里 `skill-up`、`eval.yaml` 出现在六份里脚本报过（单测 `CASES` 第 609–615 行确认不报错）。
3. **【编号校验与目录名】**：由 `numbering.py check`（按产出目录 `numbering.json` 与可选 `numbering.project.json`）查非空、重复、连号、悬空、形制；由 `numbering.py names` 按 `derive` 模板派生目录名；`Test Procedure Specification.md`「各批落到哪」表的「用例目录名」栏与派生结果逐项一致。
4. **【认哪几栏】**：定义处 = 表首格恰为 `PREFIX-n` 的行（限表头含指定列的表）、加粗 `**...PREFIX-n...**`、或 `^#{1,6}` 标题（`ids_from_text` 第 282–291、`ids_from_rows` 第 294–304、`defined` 第 307–310 行；「只在正文里提一句不算定义」）。点名栏目（表头含齐即可，除数据/环境/决策外允许额外栏）：
   - 覆盖项（`COV_COLS` 第 78 行）：`唯一标识符 | 描述 | 风险等级 | 可追溯性`（另查 `英文名` 栏，第 604–605 行）
   - 用例（`CASE_COLS` 第 81 行）：`目标 | 输入 | 预期结果`（另查首栏必须叫 `唯一标识符` 第 599–603 行、`英文名` 栏第 606–607 行、`判据落在哪一层` 栏或提示第 632–648 行）
   - 数据项（`DATA_COLS` 第 68 行）：`唯一标识符 | 描述 | 重置需求`（另加 `英文名`，**多任何模板外栏报错**，第 1141–1144 行）
   - 环境项（`ENV_COLS` 第 69 行）：`唯一标识符 | 测试环境项 | 描述`（同上，多栏报错）
   - 决策（`DEC_COLS` 第 99 行）：`唯一标识符 | 在哪一步 | 决定 | 考虑过的其他做法 | 依据 | 依据的来源`（多栏报错，第 1224–1226 行；含 `英文名` 也按多栏报错，单测第 450–452 行）
   - 模型的「依据 → 模型」表（`TRACE_COLS` 第 71 行）：`依据的出处 | 模型编号 | 说明`
   - 覆盖项 ↔ 用例对应表（`MAP_COLS` 第 72 行）：`覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号`（注意 `check_case` 用 `pick` 只取**第一张**匹配表，第 651 行；若有多张对应表，后面的表不进对应表核对，但会进 `check_coverage` 的 `pick`——同样只取第一张，第 901 行）
   - 覆盖率自检（`COVER_COLS` 第 109–110 行）：`技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T | 完成准则要求`
   - 各批落到哪（`BATCH_COLS` 第 129 行）：`批次 | 规程 | 落到哪`（评测批另要 `用例目录名` 栏与 `执行器` 栏，见下）
   - 测试模型用加粗字段、测试规程用两列表，无固定宽表表头要求（第 1355 行）。
5. **【认哪些节标题】**：
   - `Test Case Specification.md` 分四块，顶层 `##` 标题里要含关键词：`覆盖项`、`测试用例`、`对应表`、`覆盖率自检`（`check_sections` 第 1265–1274 行只查「四块之外的顶层小节」给 `warn`；反过来，**这四块里前三块标题关键词若整个缺失并不会单独报错**——覆盖项清单/用例表/对应表缺表自有各自的表头报错兜底，但标题改名成不含关键词而表还在时脚本不报错）。
   - `Test Procedure Specification.md` 末尾另起一节标题含 `各批落到哪`（`batch_block` 第 707 行按 `^#{2,}\s*[^\n]*各批落到哪[^\n]*$` 找，`re.search` 取**第一个**匹配标题，切到下一个 `^##` 为止）：表头至少含 `批次 | 规程 | 落到哪`；其中「执行器」以 `控制器` 或 `子代理` 起头的行另要 `用例目录名` 栏（且「规程」栏恰含 1 个 `TP-n`）。
   - `Decision Basis.md` 分两块，二级标题含 `用户决策` 与 `模型决策`（`USER_HEAD`、`MODEL_HEAD` 第 100–101 行；`sections` 只按 `^##\s+` 切，第 1167 行）。
   - 模型的加粗字段、规程的两列表左栏认：`唯一标识符`、`英文名`、`有序执行测试用例`（模型另外粗查 `目标`、`风险等级`、`测试策略摘要`、`测试模型` 字符串在全文出现过即可，第 497–500 行；规程另外粗查 `目标`、`启动`、`与其他规程的关系`、`停止与结束` 字符串在全文出现过即可，第 1043–1047 行）。
6. **【写死的取值与形制】**：
   - `执行器`：`脚本` / `控制器` / `子代理`（`startswith` 起头判断，可带括号说明；`field_values` 按加粗行或两列表行收值，数量须等于 `len(tps)`，第 1058–1067 行；注意它不按 TP 逐块配对——`executors` 是全文按文档顺序收集的列表，再与 `zip(sorted(tps), executors)` 配对，第 1088 行！如果规程标题顺序与 `sorted(tps)` 不同，例如文档里先写 `TP-2` 后写 `TP-1`，`zip` 会把 TP-2 的执行器配给 TP-1！）。
   - `改动文件`：`只读` / `会写`（同样 `startswith`，第 124、1058–1067 行）。
   - 用例表 `目标 / 输入 / 预期结果` 逐行非空，行栏数不足报错（第 611–621 行）。
   - 对应表「覆盖它的用例编号」：可填 `TC-n`（一个或多个），或写 `不可行`（`INFEASIBLE in cell and not re.search(r"TC-\d+", cell)` 才算不可行，`infeasible_covs` 第 540–559 行）；空着报错（留空）；既无 `TC-n` 又无 `不可行` 报错（第 670–681 行）。注意「不可行」是**子串包含**：格子里写「并非不可行，只是……」也会因含「不可行」且无 `TC-` 被判为不可行而豁免欠用例错误（第 557 行）。
   - `判据落在哪一层`（`LAYER_COL` 第 87 行）：`落在输出上` / `要读执行过程`（`startswith(LAYERS)`，第 634 行）；栏在则逐条查非空与取值；栏整个不在只 `warn`；「执行器」是 `脚本` 的规程，排在 `order_field` 里的用例一条都不许 `判据落在哪一层` 为 `要读执行过程`（第 1087–1099 行；反方向不查：控制器/子代理规程可以排「落在输出上」的用例）。
   - `英文名`：`[a-z][a-z0-9_]*`（`fullmatch`）且不以 `NAME_IS_ID` 起头，六类条目（模型、覆盖项、用例、规程、数据项、环境项）都要有，决策依据不给（第 148–152、313–339、604–607、1050–1055、1139–1158 行）。
   - `用例目录名`：`--rules` 打印 `CASE_DIR_RE = ^tp(\d{2})-(\d{2})-TC-([1-9]\d*)-([a-z][a-z0-9_]*)$`（第 155、1381 行）。**但源码里 `CASE_DIR_RE` 这个正则对象从未在检查函数里调用过**（全文仅在第 155 行定义和第 1381 行打印出现）；真正生效的检查是 `check_case_dirs` 第 809–830 行拿 `names` 派生的字符串列表做 `tokens == want` 全等列表比对（按顿号/半角逗号/全角逗号切分，第 809 行），报重复、少、多、逐位置不一致。
   - 决策分块：「用户决策」块里每行「依据的来源」必须精确等于 `用户给的`（`s != USER_SRC`，第 1194–1195 行）；「模型决策」块里每行「依据的来源」不等于 `用户给的` 即可（`s == USER_SRC` 才报错，第 1201 行）；不在两块标题下的决策表报错（第 1187–1191 行）。

**（4）三个直接回答「有没有检查」的事实结论：**

- **非 BMP 字符（如 emoji）：不检查。** 全文没有任何码点范围判断（无 `ord()`、`\U`、`\uffff`、surrogate 检查）。隔离验证：往用例表「目标」格内加入 `U+1F600` 字符，`check_docs.py` 输出 `共 0 处错误，0 处提示`、退出码 0。
- **U+FE0F（变体选择符）：不检查。** 隔离验证：往用例表单元格内加入 `U+FE0F`，退出码 0。但注意：如果把 `U+FE0F` 贴在「用户决策」块的「依据的来源」值 `用户给的` 后面，会因该值与 `USER_SRC` 不做精确相等（第 1195 行）而误报「混进了别的来源」，这不是脚本查到了 `U+FE0F`。
- **`英文名` 格式（只小写字母数字下划线、小写开头、无编号）：大部分已查，但有三个明确漏洞。**
  - `numbering.json` 里**没有**正则配置（`numbering.py` 的 schema 白名单 `SERIES_KEYS`、`CHECKS_KEYS` 根本没有正则项，`numbering.py` 第 28–30 行）；`numbering.py names` 对 `name_field` **只查非空**（`if not names_map[case_num]`，第 841–844 行），不查任何正则。
  - 正则检查在 `check_docs.py`：`NAME_RE.fullmatch(value)`（第 150、321 行）强制小写字母起头、只含小写字母、数字、下划线（等价 `^[a-z][a-z0-9_]*$`）；非空强制（第 318–320 行）。`test_check_docs.py` 第 433–444 行验证了空、中文、大写驼峰、空格都会报错。
  - 漏洞一（「无编号」收窄且只锚开头）：`NAME_IS_ID` 是 `(tm|tcov|tc|tp|data|env|dec)_?\d` 配 `re.match`（第 152、325 行），**只匹配字符串开头**，且只认这 7 个内置前缀。因此 `merge_tcov_12`、`foo_tc_1` 这类**中间或末尾带编号**的名字不报错；`lid_1_xxx` 这类非内置前缀编号起头也不报错（实测验证：`merge_tcov_12` 未产生任何英文名报错）。这与 `文档模板.md` 第 72 行「只写名字本身，不带编号」的字面范围相比窄了。
  - 漏洞二（英文名重复不查）：`check_docs.py` **没有任何跨条目英文名唯一性（查重）检查**（`check_name` 第 313–327 行只看单值；`check_name_col` 第 330–339 行逐行独立查；模型/规程只比 `len(names) != len(tms)` 第 504、1051 行）。实测两条 TC 英文名改成同一个值，英文名项报错数为 0（只连带报目录名对不上）。注意：`文档模板.md` 第 62–77 行并未明文要求英文名全局唯一，「唯一」来自实测样本 2 prompt 的额外要求（`prompts-and-rules.md` 第 1800 行），故单独归栏 B 并注明依据来源。
  - 漏洞三（模型/规程写 `- **英文名**：...` 列表形式时英文名检查被静默跳过，已在真实产出中发生）：`name_fields` 用的 `NAME_BOLD = r"^\*\*英文名\*\*[：:]..."` 要求行首就是 `**`（第 157 行），不认列表前缀 `- `；而 `check_model` 的缺栏粗查是 `"**英文名**" in text`（第 498 行），`- **英文名**：xxx` 含有子串 `**英文名**` 所以粗查通过，接着 `names = name_fields(text)` 得到空列表，`if names and len(names) != len(tms)` 因空列表为假跳过数量核对，`for value in names` 也一次不执行（第 503–508 行）！实测隔离验证：把模型 `**英文名**：` 改成 `- **英文名**：BadName-Illegal`，`check_docs.py` 输出 `0 处错误`、`rc=0`。而真实的 `C:\Study\work\evals\xlsx-merge\test-case-design\Test Model Specification.md` 里 **9 个模型全部**写成 `- **英文名**：...`（第 8、40、90、122、170、253、289、320、340 行），实测对该目录跑 `check_docs.py` 得 `rc=0`——即这 9 个模型的英文名格式与数量在该次检查中**一个都没被核到**。规程若也写成 `- **英文名**：` 同理漏检（`check_proc` 第 1050–1055 行同构）。

---

### 1.2 `numbering.py`：五个子命令、JSON 配置真实语义与退出码

脚本路径：`C:\Study\shared-skills\plugin\skills\numbering-manager\scripts\numbering.py`（1330 行，全文已读；`NUM_SKILL.md` 第 19–54 行、`config.md` 全文、`commands.md` 全文亦逐条核对，文档描述与代码实现一致）。

#### （1）配置文件 JSON 各项真实语义与合并规则

- 顶层键只许 `documents`、`series`、`landing`（白名单 `TOP_KEYS`，第 27、78–85 行；任何未知键或类型不对都报配置错误退 2，`load_config` 第 287–338 行）。`--config` 必给、可重复多份（第 289–290、1233–1238 行）；合并规则：`documents` 去重保序并集（第 313–315 行）；`series` **按 `prefix` 判重，第二次出现直接报错 `系列重复定义：<prefix>` 并退 2，不能覆盖已有系列**（第 324–326 行；单测 `test_check_docs.py` `PROJECT_DUP` 第 158、170–171 行、`test_example.py` `check_numbering_config` 第 150–165 行）；`landing` 全部配置里最多出现一次（第 329–331 行）。`config.md` 第 10–11、87–92 行同。
  - 直接影响：`numbering.project.json` 按 `SKILL.md` 第 70 行与 `文档模板.md` 第 60 行的约定「只能新增系列」，**不能**用来修改或给 `numbering.json` 里已有的 `TC-`、`DEC-` 等 7 个系列追加 `checks` 或改 `derive`——实测在临时目录放含 `TC-` 的 `numbering.project.json` 后跑 `check_docs.py`，立刻退 2 报「系列重复定义：TC-」。因此要调整内置 7 系列的配置，必须改技能自带的 `plugin/skills/test-case-design/numbering.json`（产出目录第 0 步从它原样复制，`TCD_SKILL.md` 第 70 行）以及已产出目录里那份拷贝；`numbering.project.json` 只能往里加**新前缀**的系列和（若两份都没配过 `landing`）一份 `landing`。
- `series[i]` 键：`prefix`（必填非空字符串）、`number_format`（只接受 `"plain"` 缺省值，其它报错，第 161–163 行）、`define`、`checks`、`derive`（`SERIES_KEYS` 第 28 行，`_normalize_series` 第 152–227 行）。
- `define`（第 165–176 行；`define_places` 第 425–458 行）：只在 `documents` 列出的文档里认定义处（`read_documents` 只读 `config["documents"]`，第 374–385 行；`config.md` 第 33 行）：
  - `headings`（默认 `True`）：匹配 `^#{1,6}\s+(.+)$` 的标题行里第一个 `<prefix><digits>`（`re.search`，第 436–441 行；**标题里出现在非开头位置也算**，如 `## 一、TC-3` 在 `define_places` 里也认）。
  - `bold`（默认 `True`）：任意行内 `**...<prefix><digits>...**` 加粗段里的第一个编号（第 442–447 行；`- **唯一标识符**：TM-9` 也能匹配，因为正则不要求 `**` 在行首，只要求含在 `**...**` 内——这与 `check_docs.py` 的 `NAME_BOLD` 不同）。
  - `table_columns`（默认 `[]`）：非空列表时，表头含齐这些栏名的表，其**表首格（`row[0]`）`re.fullmatch(prefix + r"(\d+)", ...)`**（必须整格恰好是编号，不能带 `TC-1（补）` 之类后缀）的行算定义处；**为空列表 `[]` 时，`if cols and not all(...)` 不生效，任何 Markdown 表的表首格恰好匹配都算定义处**（第 448–458 行）。因此默认未写 `table_columns` 的 `TM-`、`TP-`，也会把任何表首格的 `TM-1`/`TP-1` 收进定义集合。
- `checks`（第 178–194 行；`check_series` 第 616–661 行）：
  - `require_nonempty`（默认 `True`）：该系列 `defined` 集合为空时报 `rule: "require_nonempty"`，消息「系列 `<prefix>` 一个编号都没有」（第 622–624 行）。`TM-`、`TCOV-` 等七个系列在 `numbering.json` 里都没显式写它，故**七个系列全部默认开启非空检查**（单测 `test_require_nonempty` 第 428–442 行）。
  - `duplicate`（默认 `True`）：**只按 `countable_places` 计数，规则非常特殊**（第 560–567 行）：`table_columns` 非空的系列 `want = "table"`，**只数符合列要求的表首格**；`table_columns` 为空的系列 `want = "heading"`，**只数标题里的编号**。`kind == "bold"` 的加粗定义处**两种情况下都一律不数**（第 561 行注释明写「加粗不数」）。同一编号在计数来源里出现 `len(locs) > 1` 次时报 `rule: "duplicate"`「编号重复定义：... 出现 N 处」（第 625–633 行）。注意 `countable_places` 里位置字符串对表首格统一写成 `"<文件名> 表首格"`（第 458 行），不含行号。单测 `test_duplicate_table_and_heading`（`test_numbering.py` 第 444–468 行）直接验证了：`TM-`（默认）两个同号标题报错、加粗重复（`DUP-`）不报、`TC-`（配 `table_columns`）两行表首格报错。本次补充实测：给 `TC-` 配 `table_columns: ["唯一标识符"]` 后，`A.md` 里放两个 `**TC-1 ...**` 加粗定义 + 1 行表首格 `TC-1`，`numbering.py check` 退 0、`errors=[]`（加粗重复完全不报）。
  - `contiguous`（默认 `False`）：对 `defined` 的数字集合 `numbers`（**heading、bold、table 三个来源合并去重后的集合**，第 619 行），若非空，检查 `1..max(numbers)` 是否每个整数都在集合里，以及是否有 `< 1` 的号（正则 `(\d+)` 只可能匹配出 `0`，第 634–645 行）。报 `rule: "contiguous"`「编号不是从 1 起连续（缺号：...；多出：...）」。它**只查集合无缺号，不查文档里书写先后顺序、不查行数是否等于编号数**（行数比对由 `check_docs.py` 做），也不拦「同一编号既有标题又有表行」之外的写法问题。
  - `dangling_documents`（默认 `[]`，字符串数组，填**文件名**，相对 `<根目录>`）：详见下面第（3）点专门拆解。
  - **无开关的补零形制检查 `zero_pad_places`（`rule: "format"`）**：只要定义处（`define_places` 在全部 `documents` 里认出的所有 heading/bold/table 定义处）或该系列 `dangling_documents` 列出的文件正文里，出现 `<prefix>` 后跟「长度 > 1 且以 `0` 开头的数字串」（如 `TC-01`、`DATA-007`），就报错「编号补了零：... 应为 ...」（第 556–557、581–601、654–660 行）。单测 `test_format_zero_pad`（`test_numbering.py` 第 506–522 行）和 `test_check_format_in_dangling_reference`（第 552–563 行）证明：即使 `TC-1` 已定义、`TC-01` 不算悬空，也会单独报 `format` 错误。注意它只扫「定义处」与「该系列 `dangling_documents` 文件」两类位置：若某前缀没把 `Decision Basis.md` 放进 `dangling_documents`，且补零编号不在任何定义处格式里（如 `TC-01` 写在 DEC 表格第二格而非首格），就不会被 `zero_pad_places` 扫到。
- 加载期交叉校验（`load_config` 第 347–368 行）：`derive` 全局只能配在一个系列上；`duplicate` 为 `True` 时要求 `define.headings` 为真或 `define.table_columns` 非空（否则报「define 没有可数的来源」退 2）；`derive.procedure_series`、`derive.case_series`、`landing.forward_series`、`landing.backward_series`、`landing.infeasible.series`、`landing.infeasible.case_series` 引用的前缀必须在合并后的 `series` 里有定义，否则退 2。

#### （2）五个子命令各自查什么、输出什么、退出码

全局退出码（`numbering.py` 第 16 行、`main` 第 1289–1326 行）：`0` 正常；`1` 校验不通过或对账不一致（**只有 `check` 和 `reconcile` 会返回 1**）；`2` 用法或输入/配置/派生错误；`3` 尚未落成（仅 `reconcile --landing-status not-yet`）。所有子命令默认打印人读文本，加 `--json` 只向 stdout 打一份 JSON（`--json` 输出时错误与提示也全在 JSON 里，第 61–75 行）。所有子命令只读不写盘。

1. **`overview <根目录>`（`cmd_overview` 第 489–511 行）**
   - 读 `documents`（缺哪份跳过，不报错），对每个系列算 `max_defined`（`max(defined, default=0)`）和 `next = max_defined + 1`，并算 `hint = stray_hint`（`stray_hint` 第 478–486 行：把全部 `documents` 里 `referenced(texts, prefix)`（全文正则 `prefix(\d+)`，不区分定义/引用位置）减去 `defined` 得到「只有引用没有定义处」的编号列表，作为**提示**拼进字符串，不是错误）。
   - 输出：JSON 为 `{"root": ..., "series": [{"prefix", "max_defined", "next", "hint"}]}`；文本为表格加提示段。退出码恒为 0（输入错误退 2）。
   - `check_docs.py` 不调用它；`TCD_SKILL.md` 第 136–140 行让模型在写条目前用它看各系列用到几号。

2. **`issue <根目录> <前缀> [--count N]`（`cmd_issue` 第 530–553 行）**
   - 按该前缀的 `define` 算定义处最大值 `top`（配置里没有此前缀时用 `default_define_series`：标题 + 加粗 + 任意表首格，`checks` 全关，第 521–527 行），直接生成 `[top+1 ... top+count]` 打印出来。**只是建议号，绝不写回文档、不建台账、不占号**（`TCD_SKILL.md` 第 142 行说明 `--count` 给多了不占号）。
   - 不补缺号（中间空了 5 号也照发 `max+1`）。若配置里没定义该前缀、前缀不以 `-` 结尾且文档里出现过 `<prefix>-` 引用，报「是不是漏了结尾的 `-`」提示并退 2（第 536–540 行）。
   - 输出：JSON `{"prefix", "numbers": [...], "hint": 字符串或 null}`；正常退 0。

3. **`check <根目录>`（`cmd_check` 第 664–698 行、`check_series` 第 616–661 行）**
   - 读 `documents` 得到 `texts`（缺哪份跳过，但若 `texts` 为空即 `documents` 一份都没读到，报「一份文档都没读到」并退 **2**，第 667–673 行；单测 `test_check_no_docs_exits_2` 第 524–532 行）。
   - 收集所有系列 `dangling_documents` 里的文件名去重成 `ref_names`；**只要其中任何一个文件在 `<根目录>` 下不存在，立刻报错 `读不到悬空引用文档：...` 并退 2**（第 674–682 行；单测 `test_check_missing_dangling_doc_exits_2` 第 542–550 行）。文档非 UTF-8 或读不了也抛 `InputError` 退 2（第 383–384、683、1322–1324 行）。
   - 对每个系列依次跑 `require_nonempty` → `duplicate` → `contiguous` → `dangling` → `format`（补零），全部放进 `errors`；`warnings` 恒为 `[]`（第 684 行初始化后从未 append，第 689、696 行）。
   - 输出：JSON `{"ok": bool, "errors": [{"series", "rule", "message", "where"}], "warnings": []}`；文本逐行 `[前缀] rule：message（where）` 加汇总。全过退 0，有任一 `errors` 退 1（`--json` 下同，第 691、698 行）。

4. **`names <根目录> [规程号]`（`cmd_names` 第 780–855 行，辅助函数 `find_procedures` 第 701–726、`ordered_refs` 第 729–736、`case_name_map` 第 739–760、`fill_template` 第 769–777、`validate_template` 第 109–149 行）**

   - 与 `check` 不同，`names` **只读 `config["documents"]`**（第 793 行），**完全不读 `dangling_documents`、`landing`**，也不调用 `check_series`（不做连号、重复、补零检查）。
   - **找规程块（`find_procedures`，第 701–726 行）**：遍历 `documents` 里所有文件（注意：`derive.procedure_series` 是 `TP-`，但 `find_procedures` 在**所有 `documents`** 里找 `TP-n` 标题，不只看 `Test Procedure Specification.md`！若别的文档标题恰好写 `## TP-1 ...`，也会混进 `procs`）；遇**任何级别 `#` 到 `######` 标题**就切新块（第 703、709–714 行）——因此若某 TP 标题下再写 `### 子步骤` 子标题，「有序执行测试用例」栏写在子标题下面的话会被切到子标题块里，原 TP 块的 `text` 只含主标题到子标题之间的行！标题以 `procedure_series + (\d+)` **起头**（`re.match(p + r"(\d+)", title)`，第 719 行）才收进 `procs`；若标题里含 `TP-\d+` 但没以它起头（如 `## 一、TP-3 ...`），记入 `bad`，`cmd_names` 直接报「标题没以编号起头」退 2（第 723–725、795–797 行；单测 `test_bad_heading_exits_2` 第 628–634 行）。
   - **位置参数 `[规程号]`**：给了就必须 `fullmatch` `TP-<数字>` 且盘上找得到（可以有多条同号标题，`picked` 全收），否则退 2（第 798–809 行）；不给且 `procs` 为空，报「一条规程都没有」退 2（第 811–814 行）。不给位置参数时按 `p["number"]` 数值排序（第 815 行）。
   - **取 `order_field` 栏（`ordered_refs` 第 729–736 行）**：在 `proc["text"]` 里找两种行——加粗行 `^\*\*<field>\*\*[：:]\s*(.*?)\s*$` 或两列表行 `^\|\s*<field>\s*\|\s*([^|]*?)\s*\|\s*$`（**都不允许 `- ` 列表前缀**；两列表行的值里不能含未转义 `|`，否则 `([^|]*?)` 只截到第一个 `|` 前）。把 bold 结果与 row 结果拼起来后**只取 `found[0]`（第一处匹配）**，然后对该行内容做 `re.findall(re.escape(case_prefix) + r"(\d+)", content)` 提取全部 `TC-数字` 字符串（**保留原字符串顺序，不去重、不查补零**，因为这里返回的是字符串列表 `refs`，`case_num = int(digits)` 转整数，第 736、827–828 行）。若 `refs` 为空（没写这一栏、或这一行不在 `proc["text"]` 里、或栏里一个 `TC-n` 都没有），报错「还没写『有序执行测试用例』栏，或者栏里没有 TC- 编号」（第 822–825 行）。
     - **重要解析风险（源码级）**：`ordered_refs` 是「整行抓所有 `TC-(\d+)`」，**不按序号 `1.`、`2.` 切分，也不剔除括号说明里的编号**。实测 xlsx-merge 的写法是 `1. 执行 TC-1（4 参数成功合并并覆盖旧目标）；2. 执行 TC-2（...）`（`C:\Study\work\evals\xlsx-merge\test-case-design\Test Procedure Specification.md` 第 16 行）。一旦某条括号说明里写了别的 TC 编号（如「口径同 TC-16」），这个被顺带提到的编号也会被当成有序列表的一项，插进位次序列里。实测隔离验证：往 TP-1 首条 `TC-1` 后插入 `（口径同 TC-16）`，`numbering.py names TP-1` 退 0，派生目录名变成 `tp01-01-TC-1-...`、`tp01-02-TC-16-evidence_revision_without_list`、`tp01-03-TC-2-...`（`TC-16` 被当成第 2 位插进去，后面位次全部顺延）。若括号里提的是不存在的 `TC-999`，则同时触发 `check` 的 `dangling`（TP 文档在 `TC-` 的 `dangling_documents` 里）与 `names` 的「查不到这条用例的定义」（实测退码分别为 `numbering.py` 退 2、经 `check_docs.py` 转退 1）。
   - **取 TC 英文名映射（`case_name_map` 第 739–760 行）**：遍历 `documents` 所有表格，只认表头**同时含齐 `derive.case_columns`（`["唯一标识符", "目标", "输入", "预期结果"]`）和 `derive.name_field`（`"英文名"`）**的表，取首格 `re.fullmatch("TC-" + r"(\d+)")` 的行，把 `name_field` 列的值（已 strip）用 `out.setdefault(int(...), val)` 存入。**同一 TC 号在多个表里出现多行时只取第一次遇到的值，不报重复也不报不一致**；`case_columns` 要求的列是在表头里找 `head.index(field)` 取值，编号列固定取 `row[0]`（第 755–759 行，即「唯一标识符」必须在第一列，尽管它只在 `case_columns` 里做成员判断——如果「唯一标识符」排在第二列而第一列是「序号」，首格 `fullmatch` 失败，所有行都不认）。若 TC 只写在标题里而没写进这种表，`case_name_map` 里就没有它（单测 `test_check_docs.py` 第 281–289 行专门验证了「用例只用标题定义、没有用例表 → names 派生失败报『查不到这条用例的定义』」）。
   - **填模板与报错项（第 826–849 行）**：对每个 TP 的 `refs` 列表按 1 起枚举 `pos`，`values = {"procedure": n, "position": pos, "case": case_num, "name": names_map.get(case_num, "")}`，调 `fill_template`：
     - `fill_template` 检查带格式说明的数值占位符（如 `{procedure:02d}`、`{position:02d}`）：用 `format_width` 解析出宽度（第 763–766 行），若 `len(str(value)) > width`（如 `position` 到了 100 而位宽是 2），返回错误「位宽装不下」（第 769–777、833–836 行），该 TP 的名字进不了 `got` 并记入 `problems`。单测 `test_over_width_exits_2`（第 664–683 行）与 `test_over_width_alignment_spec_exits_2`（第 685–701 行）佐证。
     - `if case_num not in names_map:` 报「引了 TC-n，文档里查不到这条用例的定义」（第 837–840 行）。
     - `if not names_map[case_num]:` 报「引的 TC-n 的『英文名』栏是空的（必填）」（第 841–844 行）。
     - **模板合法性与占位符**：加载配置时 `validate_template`（第 109–149 行）就限制占位符只能是 `{procedure}`、`{position}`、`{case}`、`{name}`（`TEMPLATE_FIELDS` 第 105 行），可带 `:02d`、`:>2d` 等 `format()` 格式说明与 `!s/!r/!a` 转换说明；未知占位符或非法格式说明在 `load_config` 阶段就报配置错误退 2（单测 `test_unknown_placeholder_in_template_exits_2`、`test_bad_format_spec_in_template_exits_2` 第 703–721 行）。模板里可以写任意字面字符串（如 `tp`、`TC-`、分隔符 `-`），字面部分**不做模板正则回验**——`names` 是「正向生成字符串」，不检查生成出来的字符串是否符合 `CASE_DIR_RE` 或是否含非法文件名字符（`name` 本身是什么字符就拼什么字符，只要非空）。
   - 任一 `problems` 非空：整体不输出 `procedures`，以 `{"ok": false, "errors": [...]}`（或逐行文本）输出并**退 2**（第 847–849 行）。全部通过：JSON `{"procedures": [{"procedure": "TP-n", "names": [...]}]}`，退 0（第 850–855 行）。

5. **`reconcile <根目录> [成品路径 ...] [--landing-status landed|partial|not-yet]`（`cmd_reconcile` 第 1145–1224 行）**
   - **核心结论：`reconcile` 与 TP、`derive`、`order_field`、`name_field` 完全无关。** 它的函数调用链（`cmd_reconcile` 第 1180–1196 行 → `infeasible_ids` 第 976–998、`reconcile_forward` 第 1001–1030、`reconcile_backward` 第 1033–1046、`check_anchor_refs` 第 1122–1142）里没有任何一处读取 `series[*].derive` 或「有序执行测试用例」，也不检查用例目录名格式或英文名。它只做落成后与「成品文件」的对账，而第 6 步独立复查发生在设计稿阶段（`TCD_SKILL.md` 第 29–35 行明确不落地产出成品），`check_docs.py` 也不调它。
   - 各步行为与退出码：
     - 先经 `main` 做参数解析与 `load_config`（配置不合法即使 `--landing-status not-yet` 也退 2，`commands.md` 第 89 行同）；`cmd_reconcile` 见 `status == "not-yet"` 立刻输出 `{"ok": false, "not_landed": true, "errors": [...]}` 并**退 3**（第 1148–1151 行，不读文档和成品）。实测验证：`reconcile <root> --landing-status not-yet` 退 3。
     - `not-yet` 以外必须给至少一个存在的成品路径（文件或目录），否则退 2（第 1154–1161 行）。
     - `load_all_documents`（第 887–917 行）读 `documents` 及 `dangling_documents`、`infeasible.document`、`anchors.document` 里出现的全部文档名：缺 `documents` 中某份不报错（只要 `documents` 至少读到一份），但缺其余非 `documents` 的列出文档报 `InputError` 退 2（第 915–916 行）。
     - `scan_finished`（第 926–973 行）递归读成品目录（跳过路径中间以 `.` 开头的目录段，第 941 行；排除与全部文档路径 resolve 相同文件，记 `skipped` warning 第 945–947、969–972 行；单文件 > 8 MB 记 `too_large` warning 跳过第 956–960 行；非 UTF-8 或读失败记 `unreadable` warning 跳过第 961–967 行）。一份成品都没读到（`n == 0`）退 2（第 1177–1179 行）。
     - 正向 `landing.forward_series`（`reconcile_forward` 第 1001–1030 行）：对名单里每个前缀取文档定义集合（若等于 `infeasible.series` 则减去不可行集合，不可行判定同 `infeasible_ids`：表头含 `id_column`、`case_column`，编号格 `fullmatch`，用例格含 `marker` 且不含 `case_series\d+`），在全部成品拼接文本 `blob` 里用 `finished_pattern(prefix)` 找 `base[-_](?!0)(\d+)(?!\d)`（`base` 为去掉结尾 `-`/`_` 的前缀，**大小写敏感**，连字符或下划线分隔均可，不补零，后面不跟数字，第 920–923 行）。报「定义了但成品里一处也没出现」：`landed` 记 `forward` 错误；`partial` 降级为 `warnings`（`partial_marker` 默认「还没落成」，第 1004、1018–1023 行）。
     - 反向 `landing.backward_series`（`reconcile_backward` 第 1033–1046 行）：成品里出现的该前缀编号减去文档定义集合，多出的报 `backward` 错误（`infeasible` 不免除反向，第 224 行对应 `config.md` 第 71 行）。`forward`/`backward` 都只看编号出没出现（集合差），**不查成品里某个 TC 的实现内容是否真对应文档里的预期结果**。
     - 引用锚点 `landing.anchors`（第 1049–1142、1189–1196 行）：只认固定格式——锚点文档里 `### X.Y 标题`、`**N. 标题**`、`**第 N 条：标题**`；引用写成 `X.Y 第 N 小节（第 M 条）`（其它六份文档与成品里）或额外允许裸 `第 N 小节`（仅锚点文档自身 `with_bare=True`）。不存在的节/小节/条报 `anchor` 错误（与测试编号体系无关，是为特定锚点文档格式定制的机制）。
     - 退出码：有 `forward`/`backward`/`anchors` 任一错误退 1，否则退 0（`partial` 时正向缺失只在 `warnings` 里，不影响退 0）。JSON：`{"ok", "partial", "forward", "backward", "anchors", "warnings"}`（第 1199–1203 行）。

#### （3）重点拆解：`dangling_documents` 的方向、位置与边界

源码位置：`numbering.py` `check_series` 第 616–661 行中的第 620、646–653 行，配合 `scan_references`（第 570–578 行）与 `cmd_check` 第 674–683 行。

- **检查方向：单向「引用 → 定义」（正向引用必须有定义处）**。
  - 定义集合 `numbers = set(defined(texts, series))`（第 619 行），其中 `texts` 是 **`config["documents"]` 里实际读到的全部文件**按该系列 `define` 规则认出的所有定义编号整数集合（`defined` 第 461–466 行）。
  - 引用位置 `own_refs = {n: ref_texts[n] for n in checks["dangling_documents"]}`（第 620 行）：只包含**该系列自己在 `checks.dangling_documents` 里点名列出的那几个文件**的正文（`ref_texts` 只从 `ref_names` 读取，第 674–683 行——即使某文件在 `documents` 里、也在别的系列的 `dangling_documents` 里，若不在本系列的 `dangling_documents` 里，就不查本系列在这个文件里的引用！）。
  - 匹配方式：`scan_references` 对该文件**逐行**做 `re.compile(re.escape(prefix) + r"(\d+)").finditer(line)`（第 571–577 行）——**全文正则匹配**，不限表格列、不限栏目、不限标题/加粗，**散文、代码块、行内代码、表格任意格、甚至「用例目录名」里的 `TC-n` 子串都会算引用**（例如目录名 `tp01-01-TC-1-foo` 里的 `TC-1` 会被扫到；`MTC-12` 里的 `TC-12` 也会因子串匹配被扫到，因为模式前面没有边界断言！同理 `NOTC-5`、`XDATA-3` 也会分别命中 `TC-5`、`DATA-3`——`re.escape(prefix)` 前没有 `(?<![A-Z])` 之类的边界保护，不过 `TCOV-12` 里的 `TC` 后面紧跟 `OV-` 不是数字所以 `TC(\d+)` 不会误中 `TCOV-12`）。
  - 报错条件：某引用数字 `n not in numbers`（即转成 `int` 后不在定义整数集合里），报一条 `{"series": prefix, "rule": "dangling", "message": "引用了没有定义处的 <prefix><n>", "where": "文件:行号、文件:行号..."}`（同一编号在该文档多处出现合并成一条 issue，`where` 列出所有行号，第 648–653 行）。
  - **不查的方向：「定义 → 是否被引用」（定义了没人用 / 没排进某栏）完全不归 `dangling_documents` 管**。定义了但没被引用的提示在 `numbering.py` 里只以另一种形式出现在 `overview`/`issue` 的 `stray_hint`（而且那是查「引用无定义」而非孤儿，`stray_hint` 第 478–486 行）或 `reconcile` 的 `forward_series`（对成品文件查编号是否出现）；在六份通用稿内部的「DATA/ENV 定义了没人引用」提示是由 `check_docs.py` 的 `check_flat` 做的（`check_docs.py` 第 1128–1132 行，只给 `warn` 不影响退 0）。
  - **补零编号的交叉行为**：`TC-01` 会被 `(\d+)` 提取出字符串 `"01"` 再 `int("01")` 得 `1`（`scan_references` 第 577 行 `int(m.group(1))`），所以只要 `TC-1` 有定义，`TC-01` **不报 `dangling`**，但会由同一循环后的 `zero_pad_places` 报 `format`「编号补了零」（第 654–660 行）。反过来 `TC-00` 会被 `int("00")` 得 `0`，通常不在 `numbers` 里，同时报 `dangling` 和 `format`。

**当前 `plugin/skills/test-case-design/numbering.json`（与 `evals/test-case-design/test-case-design/numbering.json` 经 `diff` 比对逐字节相同）的实际配置效果**（源文件第 1–79 行）：

| 前缀 | `define` 有效识别口径 | `checks` 生效值（含默认补齐） | `dangling_documents` 实际扫描范围 | `derive` |
|:---|:---|:---|:---|:---|
| `TM-`（第 12–14 行） | headings + bold + **任意表首格**（`table_columns` 未配为 `[]`） | `require_nonempty: true`（默认）、`duplicate: true`（**只数标题**）、`contiguous: false`、`dangling_documents: []` | 不查悬空 | 无 |
| `TCOV-`（第 16–22 行） | headings + bold + 表头含 `唯一标识符, 描述, 风险等级, 可追溯性` 的表首格 | `require_nonempty: true`、`duplicate: true`（**只数表首格**）、`contiguous: false`、`dangling_documents: []` | 不查悬空（对应表/覆盖率自检里的 TCOV 悬空由 `check_docs.py` 查） | 无 |
| `TC-`（第 25–32 行） | headings + bold + 表头含 `唯一标识符, 目标, 输入, 预期结果` 的表首格 | `require_nonempty: true`、`duplicate: true`（只数表首格）、`contiguous: false`、`dangling_documents: ["Test Procedure Specification.md"]` | **只查 `Test Procedure Specification.md` 全文**里的 `TC-n` 是否有定义 | 无（`derive` 配在 `TP-` 上） |
| `TP-`（第 34–44 行） | headings + bold + 任意表首格 | `require_nonempty: true`、`duplicate: true`（只数标题）、`contiguous: false`、`dangling_documents: []` | 不查悬空（「各批落到哪」表里的 `TP-` 悬空由 `check_docs.py` 第 868–871 行查） | `template: "tp{procedure:02d}-{position:02d}-TC-{case}-{name}"`，`procedure_series: "TP-"`，`order_field: "有序执行测试用例"`，`case_series: "TC-"`，`name_field: "英文名"`，`case_columns: ["唯一标识符", "目标", "输入", "预期结果"]`（第 36–43 行） |
| `DATA-`（第 46–55 行） | headings + bold + 表头含 `唯一标识符, 描述, 重置需求` 的表首格 | `require_nonempty: true`、`duplicate: true`（只数表首格）、`contiguous: false`、`dangling_documents: ["Test Case Specification.md", "Test Procedure Specification.md"]` | **只查 Case 与 Procedure 两份全文**里的 `DATA-n` 是否有定义 | 无 |
| `ENV-`（第 58–67 行） | headings + bold + 表头含 `唯一标识符, 测试环境项, 描述` 的表首格 | 同 `DATA-` | **只查 Case 与 Procedure 两份全文**里的 `ENV-n` 是否有定义 | 无 |
| `DEC-`（第 70–76 行） | headings + bold + 表头含 `唯一标识符, 在哪一步, 决定, 考虑过的其他做法, 依据, 依据的来源` 的表首格 | `require_nonempty: true`、`duplicate: true`（只数表首格）、`contiguous: true`、`dangling_documents: []` | 不查悬空（DEC 文档里引用别的 `DEC-n` 是否有定义，没人查） | 无 |

**由这张表直接得出的「编号悬空/连号覆盖清单」：**

- `DEC` 1 起连号：`DEC-` `contiguous: true`（`numbering.json` 第 76 行），查所有 `documents` 里 `define` 认出的 DEC 编号集合是 `{1..max}`（`numbering.py` 第 634–645 行），**且要求六份齐才跑**（`check_docs.py` 第 1450–1455 行）。两个盲区：① 若某行 DEC 的首格写错格式（如 `DEC-1（补）`），它不进 `numbers` 也不进 `countable_places`，`contiguous` 只看剩下的编号集合——若剩下的是 `{1, 3}` 会报缺 2，但若缺的是末尾 `DEC-20` 整行首格写坏而 `DEC-1..19` 仍在，`contiguous` 不会报（因为 `max=19` 内无缺号），此时靠 `check_docs.py` 的「表里行数 != 定义编号数」（第 1233–1234 行）和「表首格不对」间接报错兜底；② 「只增不改、旧条目一个字不改」（`文档模板.md` 第 283–289 行）脚本只凭编号 1 起连号做弱代理，`TCD_SKILL.md` 第 127 行和 `文档模板.md` 第 291 行把连号等同于「只增不改被破坏」的线索，但**内容被篡改而编号不变时脚本完全查不出**。
- `TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`、`TCOV-`、`TM-` 的非空与形制：非空七个系列都查（默认 `require_nonempty: true`），补零在「定义处 + 各自 `dangling_documents` 文件」范围查（`TM-`/`TP-`/`TCOV-`/`DEC-` 因 `dangling_documents: []` **只查定义处补零**，散文里写 `TP-01`、`DEC-01` 不查）；`duplicate` 如上表受 `countable_places` 来源限制（`TM-`/`TP-` 表首格与加粗重复不报，`TC-` 等五个系列标题与加粗重复不报——不过 `check_docs.py` 的行数对编号数检查能兜住一部分表内重复，兜不住「同一编号既写表行又写标题/加粗」或「纯加粗重复」）。
- `DATA-`/`ENV-` 在 `Test Case Specification.md` 与 `Test Procedure Specification.md` 中的引用是否存在悬空：**已覆盖**（`numbering.json` 第 54、66 行；全文扫描，含散文与任意格），实测 `test_check_docs.py` 第 381–384 行用例（`DATA-9`、`ENV-9`）与 `test_dangling`（`test_numbering.py` 第 487–504 行，散文 `正文里引用 DATA-9。` 报 `where: "B.md:1"`）佐证。**但反过来**：`DATA-`/`ENV-` 在 `Decision Basis.md`、`Test Model Specification.md`、以及 `Test Data Requirements.md`/`Test Environment Requirements.md` 自身正文里引用了不存在的编号，现有脚本不查——实测隔离验证：在 `Test Data Requirements.md` 的 `DATA-1` 行描述格里加 `另见 DATA-999`，`check_docs.py` 输出 `rc=0`；在 `Decision Basis.md` 的「决定」栏写 `DATA-999、ENV-999、TP-999、TM-999、TCOV-999`，`check_docs.py` 也是 `rc=0`、无任何报错行（连 `TC-999` 单独写在 DEC 里也 `rc=0`，因为 `TC-` 的 `dangling_documents` 只列了 Procedure 文档）。

#### （4）`TP` 的 `derive` / `order_field` 在 `check` / `names` / `reconcile` 中各自能查出什么

这是票里最强调「不要混淆」的边界，结论如下：

| 子命令 | 是否读取 `order_field` 栏 | 对 TP ↔ TC 关系能查出什么 | 查不出什么（源码边界） |
|:---|:---|:---|:---|
| `numbering.py check` | **否**。`check_series` 只读 `define` 与 `checks`（第 616–661 行），`derive` 只在 `load_config` 校验字段齐全与前缀存在时碰一下（第 347–366 行），检查逻辑完全不碰 `derive` | 若 `TC-` 配了 `dangling_documents: ["Test Procedure Specification.md"]`，能查出「TP 文档全文里（包括 `order_field` 栏，也包括其它栏和散文）写到的 `TC-n` 是否存在定义」以及其中的补零 `TC-01` | 不查「`order_field` 栏是否为空」；不查「`order_field` 栏引用的 TC 是否在 TC 表里（如果 TC 只在散文被提到、或 `define` 靠标题认出了该 TC，它就算有定义）」；不查「TC 有没有被 TP 排进去」；不查目录名 |
| `numbering.py names` | **是，核心输入就是它**（`ordered_refs` 第 729–736、821 行） | ① 能按 TP 的 `order_field` 栏里 `TC-n` 出现的先后生成 `position = 1, 2, ...`，把每个 TC 在 `case_name_map`（TC 表的 `英文名` 列）里的值代入 `template` 派生出 `<目录名>` 字符串列表——**所以派生出来的目录名第 4 段与 TC 当前「英文名」栏的值天然一致（`names` 输出层面）**；② 能查出：`order_field` 栏缺失或栏里没有 TC 编号、栏里引的 `TC-n` 在 TC 定义表（首格 + `case_columns` + `name_field`）里找不到、该 TC 的 `英文名` 格为空、规程/位次数字超出模板位宽（`:02d` 最多 99）、规程标题没以 `TP-n` 起头；任一发生即整批退 2（第 822–849 行） | ① **查不出「顺序错」**：它不知道业务上正确顺序是什么，只会照栏里写的顺序编 `position`；栏里顺序写错它照样派生出「错顺序对应的正确格式目录名」并退 0。② **查不出「同一 TP 里重复列了同一个 TC」**：`refs` 不去重，`[TC-1, TC-1]` 会生成 `...01-TC-1-name` 与 `...02-TC-1-name` 两个不同字符串并正常返回 0（目录名因位次不同不重名，连重复号都不报）。③ **查不出「某 TC 没有出现在任何 TP 的 `order_field` 栏里」（漏排）**：只要每条 TP 自己的 `order_field` 非空且引用的 TC 都存在，哪怕某条 TC 完全没被任何 TP 排到，`names` 也退 0。④ **不检查「实际磁盘上已存在的用例目录名」**：`names` 只是纯字符串生成器，不扫描任何目录（`cmd_names` 无目录遍历），也不核「用例目录名」栏里填的字面值（比对那一步是 `check_docs.py` 的 `check_case_dirs` 做的）。⑤ 不核英文名正则形制与重名 |
| `numbering.py reconcile` | **否，完全不碰 `derive` 与 `order_field`** | 与 TP/TC 有序列表、目录名模板派生**零关系**。只能在配了 `landing` 时对成品文件做编号双向存在性对账与固定格式锚点对账 | 不查 TP 列表包含哪些 TC、不查目录名与英文名、不查六份通用稿之间的引用关系（六份通用稿之间互查是 `check` 的 `dangling_documents` 与 `check_docs.py` 的事） |

**「TP 有序列表里列的 TC 编号都存在且派生目录名正确」 vs 「TP 该包含哪些 TC 业务上一条不多一条不少」：**

- 前半句还要拆成两个落点看：
  1. 「TP 的 `order_field` 栏里引的 TC 编号都存在」：由 `names` 的 `if case_num not in names_map`（第 837 行）覆盖，前提是 `names` 跑到了且 `case_name_map` 认这张表；注意 `names` 认「定义」的口径（TC 表首格）比 `check` 的 `defined`（含标题与加粗）窄。在 `check_docs.py` 全六份齐的正常跑法下，此检查生效，只是被包装成退 1 的错误。
  2. 「『各批落到哪』表里的目录名清单与 TP 列表及 TC 英文名一致」：由 `check_docs.py` 的 `check_case_dirs`（第 758–830 行）在 **`names_map` 非 None 且该行「执行器」栏以 `控制器` 或 `子代理` 起头**时覆盖，做的是 `tokens == want` 列表全等（顺序、条数、每个字符串都一致，所以少一条、多一条、顺序与 `order_field` 不一致、英文名段与 TC「英文名」栏不一致、目录名写重复都会被报，单测 `test_check_docs.py` 第 527–547 行与 `check_case_dirs_list` 第 868–927 行佐证）。
- **两个大洞让实测样本 3 仍要派子代理去核目录名**：
  - 洞一（**执行器为「脚本」的行，`用例目录名` 栏完全不查**）：`check_case_dirs` 第 782–789 行对非 `EVAL_EXECUTORS = ("控制器", "子代理")` 的行直接 `continue`，既不核目录名是否写对，也不核它是否按模板要求留空（`文档模板.md` 第 167 行写明「落成可跑测试的那一批（「执行器」栏是`脚本`的行）这一栏空着」，但实测 xlsx-merge 的 18 行脚本批全填了目录名，第 281–298 行）。实测验证：把 xlsx-merge 目录复制到临时目录，把 TP-1 目录名改成 `tp99-99-TC-2-totally_wrong_name、tp01-01-TC-1-wrong_english`（TC 号都是存在的，避开 `dangling`），`check_docs.py` 照样 **`rc=0`、输出 `共 0 处错误，0 处提示`**。这就是实测样本 3 prompt 第 1852 行专门要求子代理核对「TP-18 行目录名（格式 `tp18-<位次2位>-TC-<号>-<英文名>`）与 TC 英文名是否一致」的根因——TP-18 的执行器正是 `脚本`（`prompts-and-rules.md` 第 1815、1852 行）！
  - 洞二（**`names` 把说明括号里的 TC 编号也当列表项 + 脚本批目录名对 `order_field` 的偏离无人知**）：上面已述 `ordered_refs` 对 `1. 执行 TC-1（说明）；2. 执行 TC-2（...）` 整行 `findall` 的风险；此外对脚本批，连 `order_field` 栏本身的顺序与「各批落到哪」目录名位次的一致性都没人核。
- 后半句「**TP 该包含哪些 TC，业务上一条不多一条不少**」：
  - 脚本能做纯机械集合核对的前提是「应包含集合」本身已有机械定义。例如实测 prompt 给定的「本轮新增 TC-181 至 TC-206 应全在 TP-17 里」（`prompts-and-rules.md` 第 1800 行）：如果范围来源是外部输入的参数，比对「该 TP `order_field` 提取出的 TC 整数列表转成集合 == 期望 TC 区间集合、且列表无重复」是纯集合运算，完全机械（栏 B 的可参数化检查）；但**从文档本身自动推出「哪批 TC 应该进哪条 TP」**，脚本做不到——文档里没有机器可读的「本 TP 负责哪一段 TC」声明栏（`文档模板.md` 第 139–150 行 TP 的各栏里，`目标` 是自然语言一句话，`与其他规程的关系` 只写依赖关系，`有序执行测试用例` 本身就是被检对象）。DEC 散文里写了「新增一条规程 TP-18……含 TC-207 至 TC-226 共 20 条」（实测 `Decision Basis.md` 第 82 行 DEC-65）属于自然语言承诺，把它解析成对 TP-18 的约束需要识别句法指向（哪句话在承诺哪条 TP 的范围），只能部分正则提取后做候选预筛（详见 2.5）。
  - 而「**每条已定义的 TC 至少被某个 TP 的 `order_field` 栏排进去一次**」这条通用要求，`文档模板.md` 第 228 行明确写了「用例到规程的追溯靠『有序执行测试用例』栏」——这本该是纯机械可判的，但 `check_docs.py` **写漏了一个变量**：`check_proc` 第 1076 行 `order, scheduled, bad_head = proc_cases(text)`，把 `proc_cases` 返回的第二个值 `mentioned`（定义为「所有规程块里**所有位置**出现过的用例号，含『启动』『停止与结束』栏里顺带提到的」，第 1003–1005、1022 行）赋给了名叫 `scheduled` 的变量，第 1105、1109 行用 `scheduled` 做「没被任何一条规程排进去」的判定（`set(tcs) - scheduled`）！
  - **已实测证实这个漏检**：在临时副本里把 `TC-11` 从 TP-1 的 `| 有序执行测试用例 |` 栏删掉（改成 `TC-1、TC-2、TC-6、TC-8`），同时把它写进 TP-1 的 `启动` 栏（「用例 TC-11 的样本一并备好」），并用 `numbering.py names` 重新派生回填「各批落到哪」TP-1 行的目录名清单。结果 `check_docs.py` 输出 `[通过] 全部 16 条用例都被规程排到了`、`共 0 处错误，0 处提示`、**退出码 0**！单测 `test_check_docs.py` 第 329–335 行之所以测出了漏排，是因为那条测试把 `PROC_TEXT` 里唯一的一处 `TC-1` 改成了 `TC-2`，让 `TC-1` 在整个 TP 块里彻底消失，没触及 `mentioned` 与 `order` 的差异。
  - 所以当前真实覆盖情况是：「TC 在任何 TP 块的任何文字里都没被提到过」会被 `check_proc` 报错；「TC 在 TP 块的『启动』『停止与结束』『与其他规程的关系』或散文里被提到了一句，但没排进任何一条 TP 的『有序执行测试用例』栏」**会被误报为已排到而放过**。修复它只需改 `check_docs.py`（把差集改为对所有 `order` 列表求并集，或另加一条严格差集检查），属**栏 B（可纯脚本机械判定）**，不是配置能改的。

#### （5）只改 `numbering.json`（不改 `numbering.py` 代码）能新增/调整的机械检查 vs 必须改代码

**A. 只改配置（改技能自带 `numbering.json`，或新增新前缀到 `numbering.project.json`）就能做到的事**（全部限于 `numbering.py` 已实现的五子命令能力内）：

1. **把现有 `dangling_documents` 未覆盖的文档补进引用扫描名单**（`checks.dangling_documents` 是任意存在的文件名列表，`config.md` 第 42、79 行）：例如给 `TC-` 的 `dangling_documents` 加上 `"Test Case Specification.md"`、`"Decision Basis.md"`、`"Test Model Specification.md"`，给 `DATA-`/`ENV-` 加上 `"Decision Basis.md"`、`"Test Model Specification.md"` 及自身文档，给 `TP-`、`DEC-` 配上 `dangling_documents`（例如让 `TP-` 查 `Test Procedure Specification.md` 内的 TP 引用与 `Decision Basis.md` 等）——就能机械查出「这些文件全文（含散文、目录名子串、任何列）里出现的该前缀编号都有定义处」，同时让这些文件里的补零引用（如 `DEC-01`、`TM-01`）也进入 `zero_pad_places` 检查范围（`numbering.py` 第 597–600 行）。
   - 配置时必守的三个硬约束（源码依据）：
     - 名单里的文件**必须全部真实存在于产出目录**，否则 `numbering.py check` 退 2（第 679–682 行），并连带 `check_docs.py` 退 2（`check_docs.py` 第 453–460 行）。由于六份文档本来就是契约要求齐全的，把六份文件名写进 `dangling_documents` 在正常流程下是安全的（除非用户单独跑 `numbering.py check` 于只有部分文档的目录）。
     - **方向仍是「引用 → 定义」**：不能靠配 `dangling_documents` 查出「定义了没人引用」或「某 TP 漏排某 TC」，也不能限定只查某一列（配置里**没有指定列名或正则的配置项**，`CHECKS_KEYS` 只有 4 个键，`numbering.py` 第 30 行）。例如把 `TC-` 的 `dangling_documents` 加上 `Test Case Specification.md` 会全文扫：覆盖项对应表里未定义的 TC 已被 `check_docs.py` 查，新增配置还能顺带查 TC 文档散文/前置条件里的悬空 `TC-` 引用——但注意**如果文档里用非编号指代就不会命中，如果用「示例 `TC-999`」做举例说明也会被当真实引用报错**（全文无差别扫的副作用，扩展前需评估误报面）。
     - 前缀匹配无左边界（`re.escape(prefix)` 直接跟 `(\d+)`，第 571 行）：配置新前缀时要注意短前缀是否会撞上更长词里的子串。
2. **打开/关闭连号检查 `contiguous`**：例如对 `TM-`、`TC-`、`TP-`、`TCOV-`、`DATA-`、`ENV-` 改 `contiguous: true` 即可查从 1 起缺号。但**不要误开**：`文档模板.md` 第 56 行与 `TCD_SKILL.md` 第 142 行明确规定「删条目留下的空号不回收，检查器容忍空号（缺号不报错）」，且 `test_check_docs.py` 第 200–228 行有五个单测专门断言「覆盖项跳号、模型缺号、用例缺号、规程缺号、数据/环境缺号」**退 0 全过**！所以给这六类开 `contiguous: true` 会直接违反技能现行契约并撞红现有单测——**只有 `DEC-` 允许 1 起连号**（`numbering.json` 第 76 行已配，`文档模板.md` 第 291 行）。连号也查不了「书写顺序递增」。
3. **调整 `duplicate` 的计数来源（收窄或换轨，不能全开）**：通过改 `define.table_columns` 或 `define.headings` 可以切换 `duplicate` 数表首格还是数标题，但 `countable_places` 写死了二选一（`want = "table" if table_columns else "heading"`，第 562 行）——**仅靠配置无法让它「表首格、标题、加粗三处合并查重」**，也无法让它「数加粗定义」。把 `define.bold` 设为 `false` 或 `headings` 设为 `false` 反而会同时缩小 `numbers`（连号、非空、悬空比对用的定义集合）的口径，可能误报悬空（`config.md` 第 31、40 行）。例如 `TM-` 的定义写在 `- **唯一标识符**：TM-9`（加粗）时，若关掉 `headings` 又配了 `table_columns` 指向不含 TM 的表，会让 `TM-` 定义集合为空报 `require_nonempty`。所以「跨来源重复定义合并查重」必须改代码。
4. **调整 `derive` 的模板与取数栏位**（`derive` 六键，`numbering.py` 第 31、197–224 行）：
   - 改 `template` 的字面格式或位宽：例如把 `{position:02d}` 改成 `{position:03d}`（解决 `文档模板.md` 第 169 行「超过 99 条整套改三位」在超 99 时 `names` 报「位宽装不下」退 2 的问题），或调整分隔符/字面文本；`validate_template` 允许 `{procedure}`、`{position}`、`{case}`、`{name}` 的任意合法 format spec 组合（第 109–149 行）。但注意 `check_docs.py` 的 `CASE_DIR_RE` 常量写死了 `^tp(\d{2})-(\d{2})-...`（虽然没用于判断，只用于 `--rules` 展示，第 155、1381 行），`check_case_dirs` 比对的是 `names` 实际派生结果所以仍能跟着过，但 `--rules` 打印的规则文本会与真实检查不一致（若改模板字面，需同步改 `check_docs.py` 第 155 行常量才不误导读者）。
   - 改 `name_field`（换一列作为目录名最后一段）或 `order_field`（换另一栏作为取 TC 列表的栏）或 `case_columns`（改认哪张 TC 表）：能机械换用现成栏目，但仍受 `ordered_refs`「只取第一处匹配行、整行 `findall` 所有 `TC-\d+`」的代码逻辑约束。
   - 不能新增第二个 `derive` 系列（`len(derive_series) > 1` 报错退 2，第 347–349 行）；模板里不能用占位符以外的动态表达式、正则或条件分支。
5. **配置 `landing` 块供 `reconcile` 使用**（`forward_series`、`backward_series`、`infeasible`、`anchors`、`partial_marker`，第 230–284 行）：能新增「文档定义编号 ↔ 任意指定成品文件集合里的编号出现」双向核对及不可行剔除、固定格式锚点核对。**但 `check_docs.py` 不会调 `reconcile`**（它只调 `check` 和 `names`），`landing` 在 `numbering.json` 里目前完全没配（第 1–79 行无 `landing` 键）。而且 `reconcile` 只能对「外部成品路径参数」跑（`reconcile` 要求给 `<成品路径 ...>`，`check_docs.py` 即便将来调它也得另给成品路径；若把六份文档之一当成品路径传，`scan_finished` 会因它 resolve 等于 `all_names` 里的文档路径而跳过它并记 `skipped` warning，第 945–947、969–972 行——**不能靠把另一份通用稿路径传给 `reconcile` 来检查文档间引用**！）。所以 `landing` 配置对第 6 步六份通用稿互查基本不适用。

**B. 必须扩展代码（改 `numbering.py` 或 `check_docs.py`）才能做的机械检查：**

以下全部是纯字符串/编号/集合/计数/固定取值比对、不需要语义理解（归**栏 B**），但现有 JSON schema 无对应配置键（未知键会被 `_check_keys` 拒绝并退 2，第 78–85 行）：

1. **非 BMP 字符与 `U+FE0F` 检查**：`numbering.py` 完全没有字符级检查接口；`check_docs.py` 也没有。纯脚本几行即可（如 `ord(ch) > 0xFFFF` 与 `ord(ch) == 0xFE0F` 扫六份正文，报告文件与行号），不需要任何语义判断。
2. **指定栏位的引用存在性 / 指定集合比对（区别于全文 `dangling`）**：例如「只查 `order_field` 栏里的 TC 都存在」（`names` 已做但整批退 2 连坐，可独立报单条）、「只查 `可追溯性` 栏里**必须包含至少一个存在的 `TM-n`**」（现在只查非空和已出现的 TM 是否存在）、「对应表『覆盖项描述』与覆盖项清单的『描述』是否一致」。
3. **英文名跨来源查重、含列表前缀的模型/规程英文名识别、英文名中段编号检查**：都属于改 `check_docs.py` 的提取正则（如 `NAME_BOLD` 允许可选 `- ` 前缀，或改用 `name` 栏按 TP/TM 块逐块配对）与集合判重，纯机械。
4. **修正「漏排」判定口径 + TP 与 TC 的集合级核对**：
   - 把 `check_proc` 第 1109 行的差集从 `set(tcs) - scheduled`（`mentioned`）改为基于 `order` 的值并集（`set(tcs) - {tc for lst in order.values() for tc in lst}`），即可准确报出「没在任一 `order_field` 栏排到的 TC」；同样纯集合可判「同一 TC 在同一 TP 的 `order_field` 里重复出现」（`len(lst) != len(set(lst))`）与「跨 TP 重复排」（若契约要求每条 TP 独立去重——注意 `文档模板.md` 第 171 行明确允许「同一条用例被两条规程排到」，所以跨 TP 重复**不是**错误，只能查同一 TP 内的重复！）。
   - 「指定 TP 的 `order_field` 集合是否等于某给定 TC 集合」在目标集合已机械给定时可脚本判；但目标集合若写在 DEC 散文或 prompt 参数里，见 2.5 的边界。
5. **「脚本批」行目录名核对与「各批落到哪」其它栏核对**：对「脚本」执行器行，按 `CASE_DIR_RE` 解析每段 `tp(\d{2})-(\d{2})-TC-([1-9]\d*)-(name)` 并与该 TP 的 `order` 序列、各位置 TC 的 `英文名` 栏值比对（或者按模板要求检查脚本批该栏留空——但需先解决模板第 167 行「脚本批留空」与 xlsx-merge 实测「脚本批也填」的口径分歧）；另外「各批落到哪」表的「落到哪」栏非空、同一 TP 不在多行重复出现、行内「执行器」值合法、行内执行器与该 TP 块里写的执行器一致（当前只查行内 `执行器` 栏起头是不是三种之一，不查它与 TP 块的执行器是否一致！）、「脚本」行执行器与「用例目录名」留空规则，全部为纯机械比对，需改 `check_docs.py`。
6. **`order_field` 按编号项解析而非整行 `findall`**：在 `numbering.py` 的 `ordered_refs`（第 736 行）与 `check_docs.py` 的 `proc_cases`（第 1025 行）里，把「提取行内所有 `TC-\d+`」改成按有序列表项切分（如按 `1.`、`2.` 或顿号分隔的主项提取首编号，或剔除括号内说明再提取——具体规则需先定死模板格式），可避免说明括号里提到 `TC-16` 导致位次错乱。这是改代码逻辑，不是配置能解决的。
7. **模型/规程字段逐块齐全与逐块配对（替代全文粗查与 `zip` 位置错配）**：把 `check_model` 的 `fields`（第 497–500 行）与 `check_proc` 的 `fields`（第 1043–1047 行）改为按每个 TM/TP 块独立核字段齐全；`check_proc` 的「执行器与用例层次核对」改为按每个 TP 块自己读到的 `执行器` 值判断（当前第 1087–1099 行用 `zip(sorted(tps), executors)` 依赖标题数值顺序与字段书写顺序一致），纯结构解析即可。
8. **`Decision Basis.md` 附加机械契约**：「模型决策」块「依据的来源」也必须属于 `{技能定的, 从测试项推的}` 三值枚举全集（现在只拦 `用户给的`，第 1201 行）；「在哪一步」格式为 `第 [0-6] 步`（`文档模板.md` 第 240 行）；「用户决策」块整块缺失时是否允许（模板第 263 行允许无用户决策时不写第一块，脚本已允许）等，纯字符串匹配即可，需改 `check_docs.py`。
9. **「覆盖率自检」表内算式与跨文档引用抄写一致性（限结构化部分）**：`完成准则要求` 栏若是纯百分数（如 `100%`），可机械检查「C >= 完成准则百分数」；「技术（档位）」与「Test Model Specification.md」或 DEC 里写的选定技术清单的对应若按固定名称表提取，可做候选比对；但 T 的技术算式本身依赖自由格式模型，属栏 C（见 4.5 节末附段关于 T 算式的说明）。
10. **固定位置固定格式的计数句与区间引用展开**：如「本文件把 X 条测试用例编排成 Y 条测试规程」中 X == 定义 TC 数、Y == 定义 TP 数（前提句式固定）；`TCOV-` 之外的 `DATA-a 至 DATA-b` 区间在需要按集合核对的位置展开后比对。需写新代码（`check_docs.py` 目前只在覆盖率自检「覆盖项编号」格支持 `～`/`~` 范围展开，`expand_cover_ids` 第 729–755 行，其它位置一概不展开区间）。

---

## 二、栏 A / 栏 B / 栏 C 三栏汇总表

三栏口径按票定义：**栏 A** = 现有脚本（`check_docs.py` 及它所调的 `numbering.py check`、`names`）已覆盖（同时写明精度与盲区）；**栏 B** = 现有脚本未覆盖，但可用纯字符串/编号/集合/计数/固定取值规则机械判定（含只做机械预筛、产出候选清单的纯机械部分），无需语义理解；**栏 C** = 本质上必须模型判断（同时写明机械预筛能把模型缩小到什么候选范围）。

一个核对项若同时含机械部分与判断部分，在下表拆成两行分别归栏，不笼统塞进一栏。各表后注明的「前置条件」均指：六份文档齐全、`numbering.json` 在产出目录、表头与栏目名符合模板——因为六份缺一 `check_docs.py` 就跳过全部编号检查（`check_docs.py` 第 1450–1451 行）。

### 栏 A 汇总（现有脚本已覆盖）

| 序号 | 核对项 | 覆盖脚本与参数/配置 | 检查精度与已知盲区 |
|:---|:---|:---|:---|
| A1 | `DEC-` 编号 1 起连号（`contiguous`） | `numbering.py check` + `numbering.json` 第 76 行 `contiguous: true`，由 `check_docs.py` 第 1453 行调用 | 查 `documents` 内定义集合是否为 `{1..max}` 无缺号无 0（`numbering.py` 第 634–645 行）。盲区：不查条目内容是否被改（只增不改只靠编号近似）、不查书写顺序、末尾条目首格格式写坏时可能由 `check_docs.py` 行数检查兜底而非连号；六份缺一即整组跳过 |
| A2 | 七个前缀（`TM-`、`TCOV-`、`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`）非空 | `numbering.py check` `require_nonempty`（默认 true，`numbering.py` 第 185–186、622–624 行；`numbering.json` 均未关） | 只查「该系列在全部 `documents` 里至少有一个定义处」（定义处 = 标题/加粗/表首格按 `define` 认）。盲区：认定义处的表首格或加粗口径过宽时，某个特定表漏写某编号不一定报非空，靠 `check_docs.py` 行数对编号数补充 |
| A3 | 编号重复定义（`duplicate`）与表内行数对编号数 | `numbering.py check` `duplicate`（默认 true）+ `check_docs.py` `check_case` 第 574–576、625–627 行、`check_flat` 第 1145–1146 行、`check_decision` 第 1233–1234 行 | **双重精度限制**：`numbering.py` 的 `duplicate` 对配了 `table_columns` 的五个系列（`TCOV-`、`TC-`、`DATA-`、`ENV-`、`DEC-`）**只数表首格**，标题/加粗重复不报；对未配 `table_columns` 的 `TM-`、`TP-` **只数标题**，表首格/加粗重复不报；加粗永远不计入 `duplicate`（`numbering.py` 第 560–567 行，单测 `test_duplicate_table_and_heading`）。`check_docs.py` 的「行数 != 去重后编号数」只查符合特定表头组合的表，且首格不是整格 `PREFIX-n` 的行不计入编号数但计入行数，能报出一部分表内重复/首格后缀写法错误 |
| A4 | 编号补零形制（`TC-01` 等，`format`） | `numbering.py check` 无条件跑 `zero_pad_places`（第 581–601、654–660 行） | 查所有 `documents` 里的定义处 + **该系列自己的 `dangling_documents` 文件全文**。盲区：`TM-`/`TP-`/`TCOV-`/`DEC-` 的 `dangling_documents` 为空，散文引用里写 `TM-01`、`DEC-01` 不被扫；非定义首格里的补零编号若不在 `dangling_documents` 文件内也不扫 |
| A5 | `DATA-`/`ENV-` 在 `Test Case Specification.md` 与 `Test Procedure Specification.md` 中的悬空引用；`TC-` 在 Procedure 文档中的悬空引用 | `numbering.py check` `dangling_documents`（`numbering.json` 第 31、54、66 行） | **引用 → 定义**方向；在指定文件**全文逐行正则** `前缀(\d+)` 扫（含散文、任意表格列、目录名子串、行内代码；`numbering.py` 第 570–578、646–653 行），报 `引用了没有定义处的 XX-n` 并列行号（单测 `test_dangling` 第 487–504 行、`test_check_docs.py` 第 381–384 行）。盲区：只查配置列出的那几个文件；不查「定义了没人引用」方向（后者另有 `warn` 见 A10）；文档举例写假编号也会误报；编号前紧邻其它字母构成子串（如 `MYTC-1` 中的 `TC-1`）也会命中；`DATA-6 至 DATA-14` 区间中间号不认作引用（见 B21） |
| A6 | 其它指定位置的编号存在性（`TCOV ↔ TC` 对应表、`依据 → 模型` 表、覆盖项「可追溯性」里的 `TM-`、`覆盖率自检` 里的 `TCOV-`、「各批落到哪」里的 `TP-`） | `check_docs.py` 自身（不依赖 `numbering.py` 对应 `dangling_documents` 配置） | 对应表里 `覆盖它的用例编号` 格内 `TC-(\d+)` 必须在用例定义处里（第 683–685 行）；`覆盖项编号` 格必须 `fullmatch` `TCOV-n` 且在清单定义处里（第 661–664、693–696 行）；`依据 → 模型` 表「模型编号」格 `findall` 出的 `TM-` 必须存在且非空、每个 TM 都进表（第 520–534 行）；覆盖项「可追溯性」格内出现的 `TM-n` 必须存在（第 588–592 行，**但不查该格有没有写任何 `TM-n`**，见 B12）；「各批落到哪」`规程` 格列出的 `TP-n` 集合必须与定义 TP 集合相等（第 864–871 行，集合口径不查同 TP 重复行） |
| A7 | `英文名` 形制主干：栏存在、非空、`^[a-z][a-z0-9_]*$`（`fullmatch`）、不以 7 个内置前缀编号起头 | `check_docs.py` `check_name` / `check_name_col`（第 148–152、313–339 行），覆盖模型、覆盖项、用例、规程、数据、环境六类；决策依据禁止出现该栏（第 1224 行多栏检查） | 与 `numbering.json` 无关（`numbering.py names` 只查英文名非空，第 841 行）。盲区：① 模型/规程写成 `- **英文名**：` 列表前缀时整组英文名检查静默跳过（第 157、503–508 行，xlsx-merge 9 个模型全中招）；② `NAME_IS_ID.match` 只拦开头，`foo_tcov_1` 这类中段带编号不拦；③ 不查跨条目英文名重复；④ `NAME_RE` 正则只作用于 `英文名` 栏，正文别处不查 |
| A8 | 禁用词与出处泄露（含实测问的 `WSL2`、`Docker`、`本机 Windows`、`references/`、`GB/T`、`TD1`～`TD4`） | `check_docs.py` `check_words`（第 1239–1262 行） | 三组全部**已查**：① SKILL.md「必须照写的几个词」右列拆出的 17 个词，六份全查；② 环境名 3 词查除 `Decision Basis.md` 外五份；③ `LEAKED` 6 词（`references/`、`GB/T`、`TD1`～`TD4`）六份全查。精度：全部 `w in text` **子串包含**，不剔表格、不剔代码块；`TD1` 会连带误伤 `TD10`；`Decision Basis.md` 可写环境名是有意豁免（单测第 619–621 行）。不查「落地方式的名字/配置文件名/判据目录名」（如 `skill-up`、`eval.yaml`），那是 `TCD_SKILL.md` 第 183 行声明靠人看的通用规则（属栏 C） |
| A9 | 用例「判据落在哪一层」栏取值合法与非空、及与「脚本」执行器的单向一致 | `check_docs.py` `case_layers`、`check_case`、`check_proc`（第 342–361、632–648、1079–1099 行） | 值以 `落在输出上` 或 `要读执行过程` 起头（`startswith`）；栏整个缺失只给 `warn` 不报错；只查「执行器以 `脚本` 起头的 TP 其 `order` 里的用例不得标 `要读执行过程`」这一个方向。盲区：`executors` 与 `sorted(tps)` 用 `zip` 配对（第 1088 行），当 TP 标题书写顺序与编号大小顺序不一致时会把执行器配错 TP；用例写非宽表或首格非纯 `TC-n` 时漏采 |
| A10 | 用例/覆盖项/模型/DATA/ENV 的固定栏齐全与关键栏非空、行数对编号数、孤儿提示 | `check_docs.py` `check_model`、`check_case`、`check_flat`、`check_decision`（第 497–500、567–627、1116–1158、1217–1236 行） | 用例 `目标/输入/预期结果` 逐行非空（第 616–621 行）；覆盖项 `可追溯性`、对应表 `覆盖项描述`、`依据 → 模型` 表各格非空；`DATA`/`ENV`/`DEC` 表逐格非空且多模板外栏报错（第 1142–1144、1224–1226 行）；DATA/ENV 定义了但在 Case+Procedure 全文没被 `前缀(\d+)` 扫到的报**提示（不影响退 0）**（第 1128–1132 行）。盲区：模型 6 字段和规程 5 个文本字段只做全篇 `in text` 粗查（不逐模型/逐规程核），见 B14；DATA/ENV 区间引用中间号被误判孤儿（`DATA-6 至 DATA-14` 实测误报 `DATA-7..13` 提示） |
| A11 | 两张对应表的覆盖项侧闭环、用例无孤儿、覆盖率自检表内 N/T/C 算式与对应表一致 | `check_docs.py` `check_case`（第 650–701 行）与 `check_coverage`（第 877–989 行） | 对应表：每条定义 TCOV 恰好要进表（缺失报 `TCOV-x 没进对应表`）、表内 `TCOV-n` 不越出清单、不留空（`不可行` 除外）、不存在无对应表项的孤儿 TC（即每条 TC 至少被一条对应表行引用）。覆盖率自检：块与 6 栏表在、六栏非空、`覆盖项编号` 栏支持 `TCOV-n` 与 `TCOV-a～TCOV-b`（全/半角波浪号）逗顿号分段展开、引的 TCOV 都有定义、展开条数 == T 栏、N 栏 <= T 且 == 这些编号在对应表里含 `TC-\d+` 的条数、`覆盖率` 栏符合 `N÷T＝xx.x%` 或整数 `%`（全角 `÷`、`＝`）且数值 == `round(N*100/T, 1)`。盲区：① `pick` 只取第一张对应表（第 651 行）；② `N` 只按「格里有 `TC-\d+`」计，不区分引的 TC 是否已定义（靠 A6 另报错，但两处错误口径独立）；③ `覆盖项清单` 里没进「覆盖率自检」任何一行的 TCOV 只给 `warn`（第 985–989 行）；④ **「完成准则要求」栏只查非空，不核内容、不拿 C 跟它比大小**；⑤ T 与技术算式的关系不核（注释第 881–882 行明写不管） |
| A12 | 评测批（执行器为控制器/子代理）「各批落到哪」表的「用例目录名」清单与 `names` 派生列表逐项一致 | `check_docs.py` `check_batches` + `check_case_dirs`（第 758–830、833–874 行），内部调 `numbering.py names` | 对「执行器」以 `控制器`/`子代理` 起头的行：要求一行恰 1 个 `TP-n`（第 791–796 行）、「用例目录名」非空、按顿号/逗号切分后 `tokens == want` 列表全等（顺序、多、少、重复、每个字符串与 `names` 按 TP `order_field` 顺序和 TC `英文名` 栏派生的结果完全一致都报，第 809–830 行）。**间接保证**：只要 `order_field` 栏本身写得对，评测批目录名的 `tp<规程2位>-<位次2位>-TC-<号>-<英文名>` 四段及英文名与 TC 栏一致由 `names` 模板生成保证。盲区：① `脚本` 行完全跳过（既不查错也不查空）；② 缺「执行器」栏或行值写错字时只 `warn` 跳过；③ `names` 任一 TP 出错整批退 2 时 `names_map=None` 使全表目录名比对跳过；④ `order_field` 栏里括号说明提到的 TC 会被 `names` 算进序列（`ordered_refs` 第 736 行）；⑤ 「各批落到哪」的「批次」「落到哪」「说明」内容不查（「落到哪」格空着也不报，第 858–862 行只查「规程」格非空） |
| A13 | 六份文件齐、基本节标题存在（块切分依据）、规程标题以 `TP-n` 起头 | `check_docs.py` `main`、`batch_block`、`coverage_block`、`proc_cases`、`check_proc`（第 1433–1451、705–726、1014–1026、1101–1104 行）；`numbering.py` `find_procedures`（第 701–726 行） | 缺文件报 `rep.err`（退 1）并跳过编号检查；「各批落到哪」「覆盖率自检」「用户决策/模型决策」标题不含约定词即切块失败报错；规程标题含 `TP-\d+` 但没以 `TP-` 起头时报错（`check_docs.py` 第 1019–1021、1101–1104 行，`names` 也会退 2）。盲区：切块按 `#`～`######` 或 `##` 切，块内子标题层级过深会切断 `order_field`（见 B18） |

### 栏 B 汇总（现有脚本未覆盖，但可纯脚本机械判定；含纯机械预筛）

「建议落点」一列只陈述可行性事实与影响面（写哪类脚本、要不要新解析器、是否依赖额外输入），最终取舍留给票 03。

| 序号 | 核对项（含预筛机械部分） | 为什么不需要语义理解 & 输入是否已结构化在固定栏目里 | 建议落点方式与影响面事实 |
|:---|:---|:---|:---|
| B1 | **第 117 段预筛**：筛出全部 `判据落在哪一层` 为「要读执行过程」的 TC 清单；对它们的（或全量 TC 的）`预期结果` 栏切句，按「同时/另外/此外/并提示/并说明/附带/顺带/还会/也会/提示/日志/stdout」等固定词表命中候选附带判据句 | 栏目名固定为 `判据落在哪一层`，两个固定取值已定义在 `文档模板.md` 第 119 行与 `check_docs.py` 第 87–88 行；纯子串/正则筛选与分句。注意现有 `case_layers` 只从表头含 `目标/输入/预期结果` 且首格纯 `TC-n` 的行取值（第 350–360 行），列表式或首格带后缀的用例需补解析；`预期结果` 栏本身自由文本，分句边界有轻微格式依赖但不影响「找候选」性质 | 可做成一个独立的只读预筛脚本（输出候选 JSON/Markdown 清单），由主流程在第 115 行派子代理之前跑、把候选清单随四段正文一起交给子代理；若并入 `check_docs.py` 当报错项则会误伤合法判据（误报率高），只适合走「候选输出 / 提示」通道，不宜当硬报错 |
| B2 | **第 119 段预筛**：扫 `预期结果` 里的「回复/回答/措辞/原话/说出/复述/明确说明/回复里明确说明」、`stdout/标准输出/message/提示语` 词，提取引号/反引号包裹的字面量；提取含「或」的析取式判据句；交叉「`要读执行过程` 层却判回复文字」候选 | 栏目固定在 `文档模板.md` 第 118–119 行（`预期结果`、`判据落在哪一层`）。词表匹配与引号正则提取是纯字符串操作；「字面量是否原样出现在测试依据文本里」也是 `in` 子串运算（测试依据路径需由外部传入） | 独立预筛脚本，输出「字面量 + 是否见于依据原文 + 所在 TC 分句」候选表交模型；并入 `check_docs.py` 仅可作 warn（ stdout 固定 message 在 CLI 契约里可能是合法判据，实测 DEC-64 就有固定 message 契约，见 `C:\Study\work\evals\xlsx-merge\test-case-design\Decision Basis.md` 第 81 行） |
| B3 | **第 121 段预筛**：输入转述格式检测（出现「用户提出：」「用户说：」等）；粗分「命令行/引号原样文本/Python 调用候选豁免桶」与「自然语言用户请求桶」；在后者（或全量）定位指代词（`这段`、`这一段`、`上面那段`、`上面这段`、`下面这段`、`那段`、`该段`、`此段`、`上面那份`、`那份` 等） | `输入` 栏名固定且已强制非空（`文档模板.md` 第 117 行、`check_docs.py` 第 81、616–621 行）。转述词与指代词查找是 100% 字面匹配；命令行旗标（`--xxx`）、代码反引号、`函数名(...)` 形态匹配是固定正则。前置条件栏可选（`check_docs.py` 第 79–81 行），若在表外散文里需额外定位 | 独立预筛脚本最顺手：主流程在派子代理前跑，把「指代词命中句清单 + 豁免桶/待判桶分桶结果」直接给子代理，避免子代理逐字通读全部输入栏；并入 `check_docs.py` 只宜报提示（指代词出现本身不等于歧义，故不能硬报错；「用户提出：」转述模式若契约定死可硬报错，属模板第 117 行明文禁止写法） |
| B4 | **第 123 段预筛**：扫 `输入`、`前置条件`（及 `预期结果` 判官动作句）里的编译/运行测试套件/安装工具链/写实现或测试/找读源码/源码文件路径关键词与路径正则；算「`输入`+`前置条件` 引用的 `DATA-n`/`ENV-n` 集合 减去 `预期结果` 提及的 `DATA-n`/`ENV-n` 集合」差集；查候选 TC 在 `Decision Basis.md` 里是否完全没被提及 | 纯关键词正则与集合差运算。`输入`、`预期结果` 结构化强；`前置条件` 在模板里允许「全篇统一说明一次」（`文档模板.md` 第 116 行，`check_docs.py` 第 79 行注释），结构化程度中等（预筛脚本要兼容表内列与公共段两种位置）；`DATA`/`ENV` 编号正则明确 | 独立预筛脚本给子代理喂候选行与差集表；并入 `check_docs.py` 只能作提示通道（源码路径与编译/安装动作在「被测就是源码转换工具」类测试项里完全合理，不能硬报错） |
| B5 | **补全 `TC-`/`TP-`/`TM-`/`TCOV-`/`DATA-`/`ENV-`/`DEC-` 跨文档悬空引用覆盖缺口**（只改配置即可） | 把各系列 `dangling_documents` 补上需查的通用稿文件名即可，纯 `numbering.py` 现有全文正则功能（`numbering.py` 第 646–653 行）；已存在文件才不会退 2 | **只改 `numbering.json`**（技能目录源文件 + 存量产出目录里的拷贝），不用改代码；影响面：全文扫会连散文/举例假编号/目录名内子串一起扫，若配到 `check_docs.py` 上会在每次自检时硬报错（退 1） |
| B6 | **`numbering.py` `duplicate` 来源盲区补查**：跨「表首格 + 标题 + 加粗」合并查重（或对 `TM-`/`TP-` 查表首格与加粗重复、对 `TC-` 等查标题与加粗重复） | 定义识别规则已固定（`define_places` 第 425–458 行已实现全部来源枚举），只是 `countable_places` 第 562 行把来源限死成一类。对每个数字收集全部位置列表，长度 > 1 即重复，纯计数 | 须改代码：扩展 `numbering.py` 新增可选 check 键（需同步 `_check_keys` 白名单第 30 行与测试），或在 `check_docs.py` 里基于它已有的 `defined`/`ids_from_*` 补重复位置检查。注意与「同一模型 `## TM-1` 标题 + `**唯一标识符**：TM-1` 加粗行算一次定义」的兼容问题——`ids_from_text`/`ids_from_rows` 在 `check_docs.py` 里是按编号合并去重的（第 307–310 行），直接合并来源数位置会把「一个模型正常的标题+加粗双写法」误报成重复！必须按「表格行定义数」与「非表格独立块定义数」分别计数或去重同一实体的多种字段写法。这是重要实现陷阱，已在本节写明 |
| B7 | **英文名补充机械项**：① 识别 `- **英文名**：` 列表前缀（修 `NAME_BOLD` / `name_fields`）；② 按模型/规程块逐块核英文名数量与非空（修 `names` 空列表跳过漏洞）；③ 英文名跨条目查重（snake_case 唯一，实测样本 2 prompt 第 1800 行额外要求）；④ 英文名任意位置含内置编号模式（不止开头）或纯编号检测 | 全是字符串与集合操作。栏位名固定（`文档模板.md` 第 68–69 行要求紧挨「唯一标识符」写）。英文名唯一性虽是实测额外要求而非模板明文，但判重逻辑本身 100% 机械 | ①② 属修复现有检查漏检，改 `check_docs.py`（`NAME_BOLD`/`field_values`/`NAME_ROW` 正则允许可选列表前缀，并按块关联）；③④ 加进 `check_docs.py` 会新增硬错误，需评估存量产出重名（存量若重名会立即退 1；`test_example.py` 第 84–107 行要求 `文档示例.md` 零错零提示） |
| B8 | **「每条 TC 必须至少在一个 TP 的 `order_field` 栏里出现」准确漏排检查（修正 `mentioned` 误用）+ 同一 TP 的 `order_field` 内 TC 重复列出检查** | `proc_cases` 已同时返回 `order`（按 TP 分的 `order_field` TC 有序列表）与 `mentioned`（第 1014–1026 行）。用 `{tc for lst in order.values() for tc in lst}` 替代 `scheduled` 做 `set(tcs)` 差集即纯集合运算；单 TP 内 `len(lst) != len(set(lst))` 查重也是纯集合运算（`文档模板.md` 第 228 行规定用例到规程追溯靠这一栏，第 164 行「按执行顺序排列本规程要跑的测试用例」） | 改 `check_docs.py` `check_proc`（第 1076、1105–1111 行）。改完后「TC 只在启动栏被提到」会由放过变成报错（退 1）。影响面：若某些老产出故意让某条 TP 用 `order_field` 以外的方式执行用例（如把用例复制贴在散文里——`文档模板.md` 第 148 行允许「这个列表可以是测试用例的复制列表」！复制列表若是复制了输入预期文本但没写 `TC-n` 编号，`re.findall("TC-(\d+)")` 就抓不到！这是改严前必须注意的契约点：`order_field` 允许「引用或复制列表」两种写法，若复制列表不带 TC 编号，靠正则数 TC 编号天然漏认，需要模板先明确必须带编号或人工确认），并同步更新 `test_check_docs.py` 相关 fixture |
| B9 | **`order_field` 列表解析精确化**：避免括号说明/描述里提到的其它 `TC-n` 被 `ordered_refs`（`numbering.py` 第 736 行）与 `proc_cases`（`check_docs.py` 第 1025 行）当成有序列表项 | 针对 `1. 执行 TC-1（...）；2. 执行 TC-2（...）` 这类固定序号格式，先按序号切项、每项取第一个 `TC-`（或只认 `TC-\d+` 主引用位置），或剔除圆括号内文本后再提取——纯字符串解析规则，不需理解语义 | 改 `numbering.py` 的 `ordered_refs` 与 `check_docs.py` 的 `proc_cases`（两处要保持同一规则，否则派生目录位次与漏排判定会各算各的）。影响面：`test_numbering.py` 的 `NamesTests`（第 587–782 行）用的 fixture 是 `TC-6、TC-1` 顿号式，两种写法都兼容的规则才安全；需明确契约允许哪些分隔格式 |
| B10 | **脚本批（执行器为 `脚本`）行的「用例目录名」栏机械核对** | 目录名四段格式固定（`tp<2位>-<2位>-TC-<号>-<英文名>`，`文档模板.md` 第 162–167 行，`CASE_DIR_RE` 第 155 行现成），TC 英文名和 `order` 列表都已在结构化栏里，逐项字符串/整数比对即可。注意模板第 167 行说脚本批该栏「空着」，而 xlsx-merge 实测脚本批填满了目录名——脚本对「乱写脚本批目录名」实测 `rc=0` | 改 `check_docs.py` `check_case_dirs`（第 782–789 行去掉对脚本行的无条件 `continue`，改成：脚本行若该栏非空则同样与派生/解析结果比对，或按票 03 选定的模板口径判空/非空）。**前提**：先定「脚本批目录名栏到底该不该留空」这一口径，再决定报错规则；也可只加「若填了就按格式与 TC 英文名核对」的宽容规则，不动存量习惯 |
| B11 | **「各批落到哪」表剩余机械一致性**：① 同一 `TP-n` 是否在该表重复出现在多行；② 每行「执行器」栏取值是否合法（非空且以三值之一开头，目前非法值只 `warn` 第 785–788 行）且**与本行 TP 块里的「执行器」字段一致**；③ 「落到哪」栏非空；④ 表格里是否有同一 TP 被拆进「脚本」与「控制器/子代理」两类批（`文档模板.md` 第 160 行「分界必须落在规程边界上：不许把一条规程劈成两半分给两处」——若按「行里的规程号出现在不同落点类别」判，是集合交集运算！注意模板第 159–160 行的意思是一条 TP 整体归一处，而第 1085–1086 行注释又说控制器规程里混「落在输出上」常事、按执行器归批，这里以「执行器类别」还是「行」分界需以模板口径为准） | 表头 `BATCH_COLS` 固定，TP 的「执行器」字段也在固定两列表/加粗行里（`field_values` 可读）。集合重复、集合交集、字符串比对均纯机械 | 改 `check_docs.py` `check_batches`（第 833–874 行）。并入后属硬错误（退 1），存量若有多行同 TP 或「落到哪」简写不影响（只查非空）即可平稳落地 |
| B12 | **覆盖项「可追溯性」栏必须至少含一个 `TM-` 编号** | `文档模板.md` 第 105 行写「至少填模型编号」。在 `check_docs.py` 第 584–592 行已有 `trace` 与 `re.findall(r"TM-(\d+)", trace)`（第 589 行），只需补 `if not re.search(...)` 报错，纯正则匹配 | 改 `check_docs.py` `check_case`，1 处条件补丁。影响面：若存量产出有写自然语言出处而漏写 `TM-n` 的覆盖项会报错（实测 xlsx-merge 写的是 `TM-9 类 E29` 含 `TM-`，没问题） |
| B13 | **「数据/环境被引用」的区间展开（消除 `DATA-6 至 DATA-14` 孤儿误报）** | `referenced`（`check_docs.py` 第 381–383 行）只抓显式数字。补一条把 `PREFIX-a 至 PREFIX-b` / `PREFIX-a～PREFIX-b` 区间展开为集合再并入 `used_data`/`used_env` 的规则，纯整数区间运算 | 改 `check_docs.py` `main` 第 1483–1487 行 `referenced` 调用处。只影响「孤儿提示」数量（让误报的孤儿提示消失），不改错误数、不影响退码（孤儿提示本来就不改退 0） |
| B14 | **模型/规程字段逐块齐全（修全篇 `in text` 粗查）与 `执行器` 配对改按块** | 模型按 `TM-n` 标题/定义块切、规程按 `TP-n` 标题切（`find_procedures` / `proc_cases` 已有切法），每块内查六个/七个固定字段标签是否出现，纯字符串查找；`执行器` 直接在块内取而不是全文列表 `zip(sorted(tps), ...)`（修 `check_docs.py` 第 1088 行顺序错配隐患） | 改 `check_docs.py` `check_model`（第 497–508 行）与 `check_proc`（第 1043–1071、1087–1099 行）。会把目前「全篇只写了一处某字段标签就蒙混过关」的漏检变成报错，需跑 `test_example.py` 与存量六份稿确认不误伤 |
| B15 | **`Decision Basis.md` 机械补充项**：① 「依据的来源」值必须严格属于 `{技能定的, 从测试项推的, 用户给的}` 三值枚举（修模型块只拦 `用户给的` 的漏洞，`check_docs.py` 第 1201 行）；② 「在哪一步」栏格式匹配 `第 [0-6] 步`（`文档模板.md` 第 240 行） | 值域三个固定字符串枚举、步骤栏固定格式正则，单元格已按 `DEC_COLS` 结构化切出（第 99 行） | 改 `check_docs.py` `check_decision`（第 1228–1232 行附近加逐行枚举校验）。会变成硬错误（退 1），存量若写了变体词会被抓出（这正是模板第 255 行说的「脚本也按这个查」本该做到的） |
| B16 | **「测试模型」TM 表格内元素序号与 TCOV 行序/标注的窄口径机械预筛** | 从 `Test Case Specification.md` 覆盖项表 `描述`/`可追溯性` 格与 `Test Model Specification.md` 各 TM 表格里，用固定正则提取 `E(\d+)`（或 `场景\s*(\d+)`、`规则\s*(\d+)`）序号：① 核对同一 TCOV 行 `描述` 与 `可追溯性` 两处写的 `E` 号是否一致（纯数字相等）；② 核对提取出的 `E` 集合是否连续无缺（如 `1..31`）；③ 若 TM 表行按 `E1..E31` 顺序排列，可按 `E` 号对齐后检查「一 TCOV 对一 E」的计数与顺序单调性候选 | 纯整数提取、集合与排序比对。但注意：模型内部表结构**模板不固定**（`文档模板.md` 第 89 行允许自然语言/表格/图形等任意格式；实测 TM-9 表头是 `| 处理环节 | 等价类 |`，左格写 `输入处理：位置参数（E1）`、右格写 `有效类 E1：...`，`E(\d+)` 在一行里出现两次需去重），所以只对「含 `E(\d+)` 标号的模型」可用，通用性靠模式自适应而非 schema 保证 | 做成预筛脚本给模型出「E 编号重复/跳号/两处标注不一致/行数与 TCOV 追溯数对不上」的候选清单；不宜在 `check_docs.py` 里一刀切硬报错（判定表模型没有 `E` 号会被误报，需按有无该模式跳过） |
| B17 | **`Test Procedure Specification.md` 开头计数句与 `各批落到哪` 引导句中数字的窄口径核对** | 当句子符合固定模板式（如实测 xlsx-merge 第 3 行 `本文件把 226 条测试用例编排成 18 条测试规程`）时，正则提取两个整数与 `len(tcs)`、`len(tps)`（去重后定义数）比对——纯数字相等。若写了区间（如 `TP-1 至 TP-18`）可展开比对覆盖 | 模板**没有强制开头必须写计数句**（`文档模板.md` 第 137–161 行未规定开头固定句式），所以正则未命中固定句式时**只能报「未识别到固定格式计数句」提示或跳过，不能直接判错**。若命中了固定句式而数字不等，是确定的机械矛盾 | 适合预筛脚本或 `check_docs.py` 中「命中句式才报错、未命中只跳过」的窄规则（改 `check_docs.py` 会影响存量，未命中跳过则不影响存量） |
| B18 | **规程切块遇到 `TP` 块内子标题截断 `order_field` 的预检** | `find_procedures`（`numbering.py` 第 708–717 行）遇到任何 `###` 子标题就切新块，导致 TP 块 `text` 丢失后面的 `order_field`；`check_docs.py` `proc_cases`（第 1015 行）按 `^#{1,6}\s+` 切同理。检测「同一 `##`（或同级）TP 章节范围内出现了比 TP 标题更深一级的子标题」是纯标题层级解析 | 改 `check_docs.py` 或预筛脚本检查标题层级深度；或把切块逻辑改成只按与 TP 同级标题切（改 `proc_cases` 第 1015 行与 `numbering.py` `find_procedures` 第 703 行需同步）。影响：目前 TP 下多写一层 `###` 子标题会让该 TP 报「有序执行测试用例空」而误伤，修正切块对存量只会更准 |
| B19 | **非 BMP 字符（emoji 等）与 `U+FE0F` 检查** | 纯码点判断：`any(ord(c) > 0xFFFF or ord(c) == 0xFE0F for c in text)`，无需任何语义。测试项是技能/代码通用，模板没写但用户全局规则与实测复查口径都要求（实测 prompt 样本 3 第 1811、1854 行明确要求查 emoji 等非 BMP 字符） | 改 `check_docs.py` 新增一项字符检查（报文件 + 行号），或独立脚本。并入 `check_docs.py` 会让违规文档退 1，属硬保证；存量六份稿可先跑一遍确认基线干净（本次实测 test-case-design 自身目录无报错，加此项后需同步确认存量测评方案目录 `evals/test-case-design/test-case-design/` 也干净） |
| B20 | **「DEC 里写的范围与条数自洽」窄句式核对**：如 `TC-a 至 TC-b 共 N 条` 满足 `b - a + 1 == N`；以及同一 DEC「决定」栏里列出的 TC 序列（按区间展开后）与某条 TP 的 `order_field` TC 序列是否相等（集合 + 顺序） | 纯整数区间展开、算术比对与列表全等比对（实测 DEC-65 写 `含 TC-207 至 TC-226 共 20 条` 及分组 `TC-207 至 TC-209` 等，顺序拼接后与 TP-18 `order_field` 列表可做列表相等比对）。不需理解业务 | 只在预筛脚本或窄句式命中时做：DEC 散文格式自由（`文档模板.md` 第 241 行只要求一句话说清），正则不命中就跳过或给候选。适合预筛脚本产候选，不宜做成未命中即报错的通用硬检查 |

### 栏 C 汇总（必须模型判断；机械预筛只能缩小候选范围）

| 序号 | 核对项 | 为什么机械规则判不准 | 机械预筛能帮模型缩小到的候选范围 |
|:---|:---|:---|:---|
| C1 | **第 117 段判定**：`要读执行过程` 层用例的预期结果里，哪一条是「被测有时顺带说一句、有时不说」的可有可无附带动作，删还是留（`TCD_SKILL.md` 第 117 行） | 「这一条没做到算不算用例没过」取决于测试依据有没有承诺它每次都发生、它是不是核心断言的一部分。同一个词「提示」，在依据要求报错说明时就是必要判据，在依据只要求退出码时就是附带动作；模型行为概率性变化也无法从静态文本正则推出 | B1 把范围从全部 TC 缩到 `判据落在哪一层` 以 `要读执行过程` 起头的 TC 子集，并按分句标出带「同时/另外/并提示/附带/还会」等句式或含提示/日志/stdout 关键词的候选句；子代理只需逐句判候选句及未命中句中的少量长句。若实测要求扩展查「落在输出上」层（样本 1/2 prompt），则预筛清单同样输出但标层供模型取舍 |
| C2 | **第 117 段保留理由是否记入 DEC**：留了附带动作时，DEC 里那条理由是否成立、是否讲清了为什么必须留 | 查 DEC 有没有 `TC-n` 编号只是字符串存在（栏 B 只能查出「完全没提这个 TC 号」）；理由本身是不是在解释这条附带动作的必要性、与 DEC 上下文是否相关是语义问题 | B 类机械预筛先给出「预期含疑似附带动作且 DEC 全文未出现该 TC 编号」的候选 TC 列表；模型只核这些候选及命中 DEC 的对应条目理由是否充分 |
| C3 | **第 119 段判定**：判据要求的是回复里说出/不说出某词某句，还是依据要求做的事做到没有；依据要求的事有没有产物形态；有产物形态却卡回复措辞的改判产物 | 「产物形态」（工作区文档状态与内容、工具调用记录、生成文档）是否存在，要读测试依据的交付承诺并理解被测行为；CLI 语境下 `stdout` 文本与「回复措辞」的对应是语义映射（样本 3 第 1841 行），同一个 `message` 字段值可能是承诺的固定契约也可能是不该锁死的异常文本（对照 `prompts-and-rules.md` 第 1794 行 Python 异常原因文本、`re.error` 说明文字、openpyxl 报错原文） | B2 给出：① `预期结果` 含「回复/措辞/原话/说出/复述」词的分句；② 引号/反引号包裹的字面量列表及「是否原样见于测试依据文本」标记（把依据里完全找不到的字面量排最前）；③ `要读执行过程` 层却写回复判据的分句。模型只对这批候选分句判「改判产物 / 保留判内容 / 删」 |
| C4 | **第 119 段析取式与连词判定**：「产物 X 成立，或回复里明确说明 Y」的产物支路有没有省、「或」与「且」是否与依据的交付要求一致（`SKILL.md` 第 119 行） | 中文「或」「且」嵌在句子里含义依赖上下文（「A 或 B 报错」是输入条件还是判据分支、两个条件要不要同时满足，字面正则分不清）；「依据允许两种交付」必须读依据原句 | B2 预筛出 `预期结果` 中同时含「回复/说明」字样及「或」字的判据句作为高优先候选句；模型逐句对照依据判断连词用对没有 |
| C5 | **第 121 段判定**：输入是否属于「只数命令行参数、文本原样抄在引号里」的豁免类；指代词在完整会话上下文中是否只有唯一所指；改法是改请求原句还是补了栏内说明（`SKILL.md` 第 121 行） | 豁免边界在混合文本里模糊（如 `python -c "..."` 里嵌的引号文本、用户请求里引用代码）；「没看到后面接的那份样本的人能否唯一定下数哪一段」取决于被测实际看到的会话里还有哪些文本（样本文件内容、`DATA` 展开内容、工作区说明文档），这些信息不全在「输入」一格文字里；「指代是否唯一」要看上下文候选对象集合 | B3 给出：① 指代词字面命中位置与所在句子（100% 无漏找字面词）；② 粗分桶后的「自然语言请求且含指代词/含多段候选文本（冒号+多块引号或长文本）」优先候选；③ 疑似「用户提出：」转述句。另外对「`按 DATA-n 的 <变体名>`」这类固定写法，预筛可去 DATA 表 `描述` 栏查 `<变体名>` 字符串出现次数（0 次或 >1 次的列为候选），把变体名是否存在/多处提及的排查机械化 |
| C6 | **第 123 段判定**：输入/前置条件/判官动作是否从这条预期结果里引不出来（无关动作）；夹具是否预期用得上（源码在该用例是不是合法夹具）；保留时 DEC 理由是否充分 | 「引不引得出」是依赖与目的推理：源码文件对「按已有实现出设计」类用例是必要依据，对只判名单过滤的用例可能是无关夹具（`文档模板.md` 第 116、177 行明写不一律禁止源码）；安装/编译动作在测试工具链或构建脚本本身时是正当被测动作 | B4 给出两份候选表：① `输入/前置条件/预期结果` 命中编译、装工具链、写代码、找源码、跑测试套件关键词或源码路径正则的行；② `输入/前置条件` 引用的 `DATA`/`ENV` 编号中未在 `预期结果` 直接出现的差集表（及 DATA 英文名/变体名未在预期出现表）。模型只看这些候选行判必要性，不用逐条重读全部用例 |
| C7 | **TP 该包含哪些 TC（业务上一条不多一条不少）与顺序是否业务合理** | 文档里没有机器可读的「每条 TP 应覆盖哪段 TC」声明栏（`文档模板.md` 第 141–150 行）；`names` 只照 `order_field` 栏顺序编号次，不知道业务依赖（前置/后置、高风险在前还是按主题分组——实测 DEC-65 明写本轮「有意按主题分组而不是套旧规程高风险在前」，证明「正确顺序规则」本身就因项目/轮次决策而异，不能写死脚本） | 若外部给定明确的 TC 编号区间（如样本 2 prompt 直接写了「TP-17 的 26 条与 TC-181 至 TC-206 一条不多一条不少」），**这部分集合相等与顺序比对是栏 B**（外部输入已定目标集合，纯集合差运算）；文档内部则能预筛：B8 的「未进任何 `order_field` 的漏排 TC」与 B20 的「DEC 声称区间展开集合 vs 各 TP `order` 集合差集」候选清单，交给模型确认归属与顺序是否符合依赖 |

其余第 2 大项里的栏 C 细项（测试模型 ↔ TCOV 语义一一对应、覆盖项 ↔ 用例「这条 TC 预期到底判不判得了这条 TCOV」、预期结果事实正确性、DEC 自然语言数量/顺序描述真伪等）在第四节逐条给出同样格式的详细论证与预筛边界，并在下表中列出索引：

| 序号 | 核对项（详见第四节对应小节） | 栏 C 判断本质 | 机械预筛可缩小到的范围 |
|:---|:---|:---|:---|
| C8 | 「覆盖项 ↔ 用例」对应表说某 TC 覆盖某 TCOV，实际 TC 输入/预期是否真能判这条 TCOV；是否漏列了能判它的 TC（样本 3 prompt 第 1851 行） | 要理解 TCOV 描述的属性条件、TC 的输入取值与预期断言之间的逻辑蕴含关系；同一 TC 可能只覆盖 TCOV 的一个子情形 | 栏 B 已做编号存在/漏列/孤儿检查（A6、A11）；预筛补充：按对应表列出「每个 TCOV 对应哪几个 TC、每个 TC 对应哪几个 TCOV」的对照视图，或按关键词重叠度（描述/输入/预期共同名词）标出「文本几乎不重叠」的弱关联候选行交模型抽查 |
| C9 | TM 模型元素（如 TM-8 场景 21～28、TM-9 等价类 E1～E31）与 `TCOV-182～189`、`TCOV-190～220` 的一一对应是否错位（样本 3 prompt 第 1851 行） | TM 本体格式自由（`文档模板.md` 第 89 行），模型元素与 TCOV 描述是否在说同一个输入等价类/场景要读两边语义；编号相邻不代表内容对应 | B16 提取两边 `E(\d+)`/`场景(\d+)` 标号与集合，做数量、连续性、行序单调性与 `可追溯性` 标号一致性核对；把「标号错位/描述与可追溯性标号不一致/数量差」候选直接列出，模型只对错位候选段精读语义，不用 31 行全盲对 |
| C10 | 预期结果事实正确性：退出码（0/1/2）、stdout message 原文、返回类型 `list` 还是 `tuple`、错误优先级顺序、参数解析行为是否与源码/`README.md`/`stage-design-3.1.md`/`requirements.md` 一致（样本 3 prompt 第 1848 行；样本 1 第 1763 行；样本 2 第 1799 行） | 必须读源码分支逻辑（如 `_load_ignore_patterns` 与 `_check_file_types` 先后顺序、`_emit_json` 在 `PYTHONIOENCODING=cp1252` 下编码异常分支、`SheetListResult` dataclass 字段类型注解与构造实参）与多份依据文档交叉推断运行时行为；脚本执行源码验证又会违反第 6 步只读设计复查边界（且 prompt 样本 3 第 1811 行明确禁止执行被测程序产生文件） | 有限字面值核对预筛（详见 4.6）：提取预期结果里反引号/引号中的错误码（`[A-Z][A-Z0-9_]{2,}`）、固定 message 字面量、数字退出码，在指定依据文件集合里做原文子串搜索，标出「在依据文本里一次都没出现的字面量」候选；其余行为/类型/顺序比对无机械预筛能代替模型读源码，但可按 TC 引用到的模块函数名做相关源码行号索引定位帮助模型少翻文件 |
| C11 | DEC（`Decision Basis.md`）条目文本中的数量、清单、顺序、编号引用是否与六份文档实际一致：如「DEC-61 说公开函数单列四类」「DEC-63 说无效一对一有效最小化 20 条」「DEC-65 顺序描述」「开头计数句说 16 条规程」、各文档开头计数句与「各批落到哪」行与 TP 条目一致性 | 嵌在自然语言里的分类归属计数（「哪四类算公开函数」）、「为什么最小化 20 条而不是 31 条」的设计意图、步骤回走合理性都需读语义；模板未固定这些散文的句式 | 分层处理（详见 4.5）：① 固定位置固定句式计数句（开头 `共/把 N 条...`、覆盖率自检表内 N/T 已由栏 A 覆盖）和区间算术 `TC-a 至 TC-b 共 N 条` 属栏 B 直接机械核对；② DEC 里的编号引用本身（如 `DEC-61` 引 `DEC-8` 是否存在）可由 B5 配置 `DEC-` 的 `dangling_documents` 机械查；③ DEC 提到的 `TC-n`/`TP-n`/`TCOV-n`/`DATA-n` 清单集合与实际某对象集合比对，在提取出明确区间后属栏 B 候选核对；④ 「四类」「十三条」等中文数词与嵌在句中无锚点数字的真伪、顺序分组标题是否贴合各段 TC 内容，属栏 C——预筛可把 DEC「决定」栏出现的所有整数/中文数词与六份文档实际指标值（TC/TP/TCOV/DATA/ENV/TM/DEC 条数、各 TM 的 E/场景/规则数）对照成一张小表供模型即查即对 |
| C12 | 六份通用稿是否泄露落地方式名字、它自己的配置文件名、判据目录名（`TCD_SKILL.md` 第 183 行「通用规则」） | `SKILL.md` 第 183 行与 `check_docs.py` 第 1331–1332 行明写这一条不举具体工具名、不按词机械查、靠人看——因为「什么算落地方式」随项目而变（skill-upper 是一种，pytest 框架目录约定是另一种），枚举词表会误伤正常测试库名 | `check_docs.py` 固定词表已查 A8；其余只能由模型按通用规则读六份稿判。机械上只能把含 `.yaml`/`.yml` 配置文件名模式、特定工具目录路径模式（如 `cases/`、`evals/`）的行筛成候选供人/模型看一眼，但命中面大误报多，所以技能明确定为人看 |

---

## 三、逐项清单第 1 大项：第 6 步四段正文（`TCD_SKILL.md` 第 117、119、121、123 行）逐段详细拆解

背景口径：`TCD_SKILL.md` 第 115 行规定「判据逐条、输入指代、无关动作这三类复查交给独立子代理做——新上下文、不继承主会话上下文、不用 fork；把六份测评方案的路径与下面四段要查的问题交给它，它返回问题清单（哪份文档、哪一条、为什么）；覆盖率计算留在主流程自己做」。其中「判据逐条」对应第 117、119 两段，「输入指代」对应第 121 段，「无关动作」对应第 123 段（与 `eval-assets.md` 第 5–15 行整理一致）。四段正文里已经由脚本在别的环节覆盖的机械点，与四段本身要求的复查动作要分开看。

### 3.1 第 117 段：判据落在「要读执行过程」那一层的用例

原文（`TCD_SKILL.md` 第 117 行，亦见于 `prompts-and-rules.md` 第 147 行）：要求逐条读「判据落在『要读执行过程』那一层」用例的「预期结果」栏，问「这一条要是没做到，算不算这条用例没过？」，删掉可有可无的附带动作（被测有时顺带说一句、有时不说的），要留着就在决策依据里记一条理由。

#### （1）「哪些用例的判据落在该层」能否脚本筛出？——**能，纯机械（栏 B 预筛；该栏取值校验本身属栏 A 已覆盖）**

- **确切栏目名与取值**：
  - 栏目名：`判据落在哪一层`（`文档模板.md` 第 119 行 `- **判据落在哪一层**：...`；`check_docs.py` 第 87 行 `LAYER_COL = "判据落在哪一层"`）。
  - 取值两个字面：`落在输出上` 和 `要读执行过程`（`文档模板.md` 第 119 行原文：「取值两个——`落在输出上`（比一比测试项吐出来的东西就有结论：命令的输出、退出码、盘上落下的文件）、`要读执行过程`（得看它跑起来一路做了什么：跑了哪条命令、派没派子代理、写了哪个文件）」；`check_docs.py` 第 88 行 `LAYERS = ("落在输出上", "要读执行过程")`）。
  - 栏位位置：写在**用例表**（`Test Case Specification.md` 里表头含 `唯一标识符/目标/输入/预期结果` 的那类 Markdown 表格）上，不是写在测试规程上（`文档模板.md` 第 119 行「写在用例上，不只写在规程上」）。用例行第一栏须为 `唯一标识符`（`check_docs.py` 第 599–603 行强制）。
- **现有脚本对该栏做了什么（栏 A）**：`check_docs.py` 的 `case_layers`（第 342–361 行）已经实现了按表头名索引 `LAYER_COL`、提取 `{用例数字: 该栏 strip 后的字符串}` 的完整解析逻辑；`check_case` 第 632–648 行已强制检查：只要任一用例表里有这一栏，就逐行查值非空且 `v.startswith(LAYERS)`（注意用 `startswith` 起头匹配，所以 `要读执行过程（需看子代理轨迹）` 也算合法值），并检查与 `脚本` 执行器规程的冲突（第 1087–1099 行，但注意 `zip(sorted(tps), executors)` 的顺序配对隐患，见 1.1）。栏整个不在时只报 `warn`（第 645–648 行），不报错——脚本特意为「更早版本写的产出」留了兼容口。
- **筛清单本身现状（栏 B 缺口）**：`check_docs.py` **没有把「判据落在该层的用例清单」输出或导出的功能**——它算出了 `tc_layers` 字典（`main` 第 1462 行）只拿去跟执行器交叉比对，不打印清单，也没有「只筛这类用例供复查」的命令行参数。
  - 纯脚本筛法极其直接：复用 `case_layers`（或同样的 `tables` + `head.index("判据落在哪一层")` 解析），过滤 `v.startswith("要读执行过程")` 即得全部目标 TC 号与对应行的「预期结果」单元格文本。
  - 结构化程度与边界：当用例按模板写成宽表（首格纯 `TC-n`）时，筛选 100% 准确、零语义判断；若某 TC 首格写成 `TC-1（修订）` 或用标题+散文写用例而非宽表，`case_layers` 会漏掉它（此时 `check_case` 的行数对编号数检查第 626–627 行或 `tcs` 定义集合对比可侧面暴露首格异常，但不能保证宽表覆盖所有 TC）。所以预筛脚本最好额外校验「`case_layers` 覆盖到的用例数 == `tcs` 定义总数」，不等时把差集 TC 号一并标为「需人工确认层次栏位置」。

#### （2）「预期结果里哪条是可有可无的附带动作」为什么必须模型判断（栏 C），脚本能否预筛（栏 B）？

- **必须模型判断的原因（栏 C）**：
  - 判准不是语法属性而是**契约必要性 + 被测行为稳定性**：「这一条要是没做到，算不算这条用例没过？」等价于问「测试依据有没有要求这件事每次都必须发生」。同样一句「回复里还提示了配置文件路径」，若依据要求输出 JSON 名单但没要求打印提示，它就是时有时无的附带动作（`SKILL.md` 第 117 行所谓「同一件事，被测那边有时顺带说一句、有时不说」）；若依据本身写明了报错格式含路径提示，删了它就会漏掉核心判据。只有读懂测试依据承诺与整条预期结果之间的逻辑关系，才能回答「删了它还算不算在测这条用例本来要测的事」。
  - 副作用风险：附带动作经常写得很像正常判据（例如「执行过程中派出了 1 个子代理，并向用户简要汇报进度」——前半句可能是被测流程核心，后半句「简要汇报进度」就是典型时有时无的附带动作），机械规则无法把同一句里的核心断言与附带分句可靠拆开。
- **脚本能做的纯机械预筛（栏 B，只能缩候选、不能自动删）**：
  - **第一层缩范围（100% 精确）**：用上面的 `case_layers` 筛出 `要读执行过程` 的 TC 集合，模型只读这些行的 `预期结果`，不必通读全篇所有 TC（在 xlsx-merge 实测样本 3 里 226 条全是「落在输出上」，这一层筛完就是空集，预筛可直接输出「该层用例数 = 0」——这也正是实测样本 1、2、3 prompt 里反复写「若全部落在输出上则改扫 stdout/附带动作」的原因：`prompts-and-rules.md` 第 1757、1793、1839 行）。
  - **第二层在候选行里按句式与关键词标亮附带动作候选分句（纯字符串匹配）**：
    - 按中文分句符（`。`、`；`、`;`、换行、`、` 或序号标记如 `1）`、`①`）把「预期结果」切成判据小句（保留原句文本与在单元格内的序号位置）。
    - 命中以下**固定连接词/句式模式**的小句标为候选：`同时`、`另外`、`此外`、`并提示`、`并说明`、`并告知`、`附带`、`顺带`、`顺便`、`还会`、`也会`、`并且`、`以及`、`还(会|要|需)?(提示|输出|打印|说明)`。
    - 命中以下**易变成附带物的可观察对象词**的小句作为次级候选：`提示语`、`进度`、`日志`、`log`、`stdout`（特定句子片段）、`回复里(还|也)`、`顺带输出`、`额外打印`。
    - 输出结构化候选清单：`{TC编号, 判据落在哪一层原值, 命中分句原文, 命中关键词, 建议问句: "这一条没做到，算不算这条用例没过？"}`。
  - **预筛的已知局限（为什么只能当预筛）**：① 误报：「无效输入时报错并提示原因」里「并提示原因」若是依据承诺的行为就不是附带动作，关键词完全不知道依据写了什么；② 漏报：「被测顺带在目录下留一个临时文件」不带任何连接词特征词，关键词预筛抓不到，需要模型把候选行里所有分句按语义再扫一遍（预筛的价值是把最可疑的排在前面并先把范围缩到 `要读执行过程` 子集，而不是保证召回率 100%）。
  - 若采纳实测样本 1/2 的扩展口径（即使全标「落在输出上」也扫一遍附带动作/非必须 stdout 片段，`prompts-and-rules.md` 第 1757、1793 行），预筛脚本只需加一个参数 `--all-layers` 对全部 TC 跑第二层关键词扫描——逻辑同样纯机械，但候选行数会大很多（实测样本 3 中大量用例的预期结果本身就钉 `stdout` JSON 字面契约，会大量命中 `stdout` 词，这也是「stdout 关键词」在 CLI 测评里区分度低的原因：对 CLI 工具来说 stdout 就是主判据，只有「非必须的 stdout 片段」才是附带，而哪个片段非必须必须靠依据判断，属栏 C）。

---

### 3.2 第 119 段：判据判依据要求的事、不把回复措辞当判据

原文（`TCD_SKILL.md` 第 119 行）：要求逐条问「这一条要求的是回复里说出或不说出某个词、某句话，还是它做没做到某件事？」；要求回复措辞的，看依据要求的那件事有没有产物形态（工作区文档状态与内容、会话记录里的工具调用、生成的文档），有就改判产物；依据要求「向用户说明/报告/询问」时回复内容就是交付物，照判内容不判措辞；「产物 X 成立，或回复里明确说明 Y」这种析取式产物那一路不能省；依据允许两种交付才写「或」，要两样都做到写「且」；无产物形态且依据也不要求回复交付的删判据或改判行为。模板 `文档模板.md` 第 118 行末（第四条）与第 119 行（「判据落在哪一层」段末：「技能要求回复本身作交付物时，回复内容按 `落在输出上` 判（比一比回复里写了什么），判内容不判措辞；`要读执行过程` 看的仍是跑起来一路做了什么」）给了配套口径。

#### （1）哪些候选能脚本预筛？（栏 B 预筛；现有脚本对此零覆盖）

现有脚本对「预期结果」栏只做**非空检查**（`check_docs.py` 第 616–621 行）和禁用词子串匹配（第 1252–1262 行），对判据是判措辞还是判行为完全不查（`check_docs.py` 第 20–21、1304–1305 行、`--rules` 末行第 1387 行均声明判断性的东西不管）。

可纯机械预筛的候选（输入栏目 `预期结果` 与 `判据落在哪一层` 都已结构化在 `Test Case Specification.md` 用例表固定栏里，`文档模板.md` 第 118–119 行）：

1. **按「判据落在哪一层」交叉预筛（结构栏 × 文本词表）**：
   - 先用 `LAYER_COL` 把 TC 分成 `落在输出上` 与 `要读执行过程` 两组（复用 `case_layers`）。
   - 对 `要读执行过程` 组：扫 `预期结果` 中出现 `回复`、`回答`、`措辞`、`话术`、`原话` 等词的小句——因为 `文档模板.md` 第 119 行明写「`要读执行过程` 看的仍是跑起来一路做了什么」「回复内容按 `落在输出上` 判」，**这一层里出现回复文字判据本身就是与落点定义相冲突的强候选**（虽仍需模型确认该分句是不是在描述过程记录而非最终回复）。
   - 对 `落在输出上` 组：这层是「比一比测试项吐出来的东西」，按模板第 119 行「命令的输出、退出码、盘上落下的文件」与「技能要求回复本身作交付物时，回复内容按落在输出上判」——`回复内容` 在这层是允许出现的！所以在这层不能见到「回复」就报，而要进一步区分「判内容（如回复中给出了名单 X 与 Y）」与「判措辞（如回复必须逐字包含『好的，我已经为您处理完毕』这句原话）」——「逐字」「原样」「一字不差」+ 引号字面串组合是高优先预筛特征，但最终仍须看依据（栏 C）。
2. **回复措辞与 stdout 文本关键词 + 字面量提取预筛**：
   - 措辞/回复关键词集：`回复`、`回答`、`措辞`、`原话`、`原句`、`逐字`、`一字不差`、`复述`、`说出`、`讲出`、`声明`、`向用户说明`、`向用户报告`、`向用户询问`、`告诉用户`、`提示用户`、`回复里明确`。
   - stdout/输出文本关键词集（CLI 对应物，样本 3 prompt 第 1841 行明说「对 CLI 类用例，回复措辞对应 stdout 文本」）：`stdout`、`标准输出`、`输出文本`、`输出包含`、`输出恰`、`message`、`提示信息`、`报错文案`、`错误信息`。
   - **引号/反引号字面量提取器**：用正则提取 `预期结果` 里所有被反引号 `` `...` ``、中文双引号 `“...”` / `「...」`、英文双引号 `"..."` 包住的字面串（排除单个技术词如 `ok`、`true` 可设最小长度或仅作参考）。把每个 `(TC-n, 分句, 字面串)` 列成清单，再对给定的测试依据文件全文做子串查找，标两列：`是否原样出现在测试依据中`（布尔）、`出现次数`。这是纯字符串 `in` / `count` 运算，不需理解语义，却能把「依据里根本没这句原话、却要求逐字输出」的高危判据直接顶到最前面。
3. **析取式（「或」）结构候选提取**：用正则找 `预期结果` 里同时包含 `或`（或 `或者`）与 `回复`/`说明`/`提示` 的句子，单独列成「析取式候选表」，供模型检查「产物那一路在不在」「是不是把『且』写成了『或』」。单纯搜「或」在全文档会有不少普通命中（输入条件里的「文件不存在或损坏」），加上与 `预期结果` 栏限定和 `回复/说明` 词共现两个条件，预筛候选量能大幅收敛。

#### （2）「依据是否要求向用户说明（回复本身即交付物）」为什么必须对照测试依据语义（栏 C）？

- 六份通用稿里**没有「测试依据原文」这个结构化字段**。`文档模板.md` 第 91、208–215 行规定模型的可追溯性落在末尾「依据 → 模型」表的 `依据的出处` 栏，该栏写的是「依据文档名加条目号或段落名」（如 `README.md「调用方式」小节`），是纯文本指引；覆盖项表的 `可追溯性` 栏写的是出自哪个 `TM-n`（第 105 行）。所以判断「依据到底要求没要求向用户说明」，必须打开外部测试依据文档（`requirements.md`、`README.md`、`stage-design-3.1.md` 或技能/代码源码）读那一处原文——现有脚本根本不读产出目录以外的测试依据文件（`check_docs.py` 只读六份产出文档、产出目录 `numbering.json` 和技能自己的 `SKILL.md`，第 181、210、1418–1439 行），`numbering.py` 也只读 `documents`/`dangling_documents`/`landing` 与成品路径。
- 语义上必须对照依据才能分清的三种典型情形（`TCD_SKILL.md` 第 119 行）：① 依据写「向用户说明忽略了哪几张表」→ 回复内容本身是交付物，判内容（说了哪几张表）不判措辞，机械脚本只看到「说明/向用户」字样无法判断该删还是该留；② 依据写「把结果写入 `result.md`」，预期却写「回复里明确说明已写入完成」→ 依据有产物形态（文件），这句回复措辞多余，应改判文件；③ 依据写「成功时返回 `{"ok": true, "message": "获取合法 sheet 页成功"}`」（固定协议契约）→ `message` 字面值虽然是字符串，但它是协议固定字段值而非自由措辞，**可以**逐字判（实测 xlsx-merge DEC-64 正是这样规定的，`C:\Study\work\evals\xlsx-merge\test-case-design\Decision Basis.md` 第 81 行）。②和③在预期结果栏里都表现为「带引号的固定文本」，字面上长得一模一样，只有对照依据的交付约定才能区分——这是栏 C 最硬的边界。

---

### 3.3 第 121 段：输入指代

原文（`TCD_SKILL.md` 第 121 行）：要求对「『输入』栏写的是用户会说的那句话的用例」逐条问「没看到后面接的那份样本的人，读这句话能不能唯一定下要数的是哪一段？」；「这段」「上面那段」这类指代常有两个东西可指（请求本身、后面接的样本、会话里夹带的说明），读不出唯一所指的改请求那句话本身，别只在栏里补说明（说明写给摆输入的人看，被测看不到）；只数命令行参数、文本原样抄在引号里的用例不必过这一条。模板 `文档模板.md` 第 117 行 `输入` 栏定义：被测是脚本就写命令行，靠模型跑就把用户会说的那句话原样写出（不写成「用户提出：……」转述），「指代要写死」。

#### （1）「输入」栏的栏目结构与已覆盖机械项（栏 A）

- 栏目名固定为 `输入`，是用例表 `CASE_COLS = ["目标", "输入", "预期结果"]` 三栏之一（`文档模板.md` 第 117 行；`check_docs.py` 第 81、616–621 行）。**栏在不在、每一行「输入」格是不是空的，已由 `check_docs.py` 覆盖**（空值报错退 1）。
- `前置条件` 栏名在 `文档模板.md` 第 116 行，但**不在** `CASE_COLS` 必查栏里——`check_docs.py` 第 79–81 行注释明写原因：「前置条件可以全篇统一说明一次，可追溯性由对应表承接，风险等级是『需要时写』——按模板这三栏都不必逐条出现，故不列」。因此做「输入 + 前置条件」联合预筛（如实测样本 3 prompt 第 1843 行要求）时，前置条件的文本位置不保证在每行单元格里，可能在表格外公共段落或完全没有逐行写，纯脚本必须处理「该列不存在 / 公共说明段」两种分支。

#### （2）「用户会说的那句话」vs「命令行参数 / 引号原样文本」能否机械区分？——**只能粗分桶，不能可靠全自动裁决（预筛分桶属栏 B，最终豁免认定靠模型或显式元数据）**

- **可以机械识别的硬格式特征**（纯正则/子串，不需要语义）：
  1. **纯命令行特征**：单元格整体包在反引号/代码块里，或以解释器/命令可执行文件开头（如 `python `、`python -c `、`pytest`、`uv run`、`bash `、`node `、或直接 `` `<脚本路径>.py --...` ``），含命令行旗标正则 `(?:^|\s)--?[A-Za-z][\w-]*`。
  2. **Python/代码调用特征**：匹配 `^[a-zA-Z_]\w*\(.*\)$` 形式的函数调用表达式（如实测样本 3 的 `list_legal_sheets("")`，`prompts-and-rules.md` 第 1848 行），或含 `= f(...)` 赋值调用。注意：**模板第 117 行只写了「脚本写命令行、靠模型跑写用户原话」两种**，对「被测是公开 Python 函数」该在输入栏写 `func(...)` 调用表达式还是命令行 `-c` 调用，模板没有单独成文的豁免句，只有第 121 段「只数命令行参数、文本原样抄在引号里的用例不必过这一条」——`list_legal_sheets("")` 的参数 `""` 是引号原样文本，可以归入「文本原样抄在引号里」，但若参数写成变量名或复杂字典字面量、或者加了中文步骤说明，字面豁免边界就开始模糊。
  3. **引号原样文本特征**：单元格主要由成对引号（`"..."`、`「...」`）包住的字面内容构成，引号外只有「输入：」「运行」等极短引导词。
  4. **模板明文禁止的转述字样（可直接机械识别的格式违例）**：`文档模板.md` 第 117 行明确写「不写成『用户提出：……』这种转述」——扫描 `输入` 栏出现 `用户提出[：:]`、`用户说[：:]`、`用户要求[：:]`、`询问被测` 等固定转述前缀，是纯字面匹配。这类若作为 `check_docs.py` 的硬检查属于栏 B（不过要注意：如果某条用例测的本来就是「用户转述了一句话给助手，助手怎么处理转述」，「用户提出：」可能是故意构造的输入内容——但按模板字面它仍然违背栏写法规范，边缘情况由规则取舍决定）。
- **判定难度与边界（为什么不能机械一刀切豁免或一刀切忌讳）**：
  - **引号嵌套与语境混淆**：正则无法区分「引号里装的就是要原样传给被测的数据」与「用户用引号强调请求里的某个词」。例如 `请把“上面那段”整理成表格` 里有引号，但它不是「文本原样抄在引号里的豁免用例」，它正是带指代的自然语言请求！
  - **DATA 编号指代与参数混排**：`文档模板.md` 第 117 行规定已列进 DATA 文档的数据写「按 DATA-3 取」。实测样本 2/3 的输入大量是 `--key "订单=编号" <DATA-20 路径>` 或「用 DATA-87 的 xxx 变体」混合写法——它们表面上含命令行参数，实际指着一份外部数据文件，指代歧义可能落在「DATA 变体 / 路径写法 / 参数位置」上（`prompts-and-rules.md` 第 1795、1843 行样本 2、3 专门要求查「DATA 变体名」「DATA-XX 哪一份哪个子项」「TOOLCOPY 哪个配置变体」）。
  - **被测形态判定本身依赖外部信息**：判断「被测那侧靠模型跑还是脚本跑」最可靠的线索不在「输入」栏，而在测试依据或被测类型说明（`Test Model Specification.md` 的「目标」「测试策略摘要」或外部 prompt 参数），不在 `check_docs.py` 现有解析范围内；虽然 `执行器` 栏（脚本 vs 控制器/子代理）有参考价值，但用例所属规程的执行器与「这条输入是不是模拟用户自然语言请求」并不严格等价（控制器规程也可能测被测脚本的 CLI）。
  - 因此合理的机械分工是：脚本做「特征提取 + 粗分桶」输出三张表（`命令/代码参数形态`、`引号字面形态`、`自然语言形态`），并标明每桶命中的特征；**桶间边界样本仍由子代理确认是否豁免**，不能靠脚本把含反引号的行一律排除在复查之外（否则模型用户消息里贴了段代码引用的用例就会漏查）。

#### （3）指代词出现能否脚本定位？——**能，字面定位 100% 准确（栏 B 预筛）**

- 脚本可对每条 TC 的 `输入` 栏（以及可选的 `前置条件` 栏）做精确子串扫描，输出 `{文档: "Test Case Specification.md", 条目: "TC-n", 栏: "输入", 命中词, 所在句子, 行号}`。出现的指代词一个都不会漏（只要词表覆盖了它），报出的位置 100% 有该词。
- 建议词表（按区分度排序，避免把日常代词误报满天飞）：
  - 核心高危指代词（优先报）：`这段`、`这一段`、`上面那段`、`上面这段`、`下面这段`、`下面那段`、`那段`、`该段`、`此段`、`这段文字`、`上述这段`；
  - 篇章/样本指代词（次优先）：`上面那份`、`上面那份样本`、`那份样本`、`这篇`、`那篇`、`该文件`、`上述文件`、`上面提到的`、`如前所述`、`上述`、`前文`、`下文`；
  - 需结合上下文才高危的泛词（只作计数提示，不单独列为主候选）：`它`、`其中`、`这个`、`那个`（中文技术写作里极常见，单独列会淹没清单）。
- 可叠加一个纯结构启发式提高命中率：如果同一单元格里**同时出现核心指代词 + 至少 2 个候选文本块标记**（例如同时有冒号引导的长文本、多个代码块/引号段、或多行文本），就标为「多候选文本块歧义高危」候选——这正是 `TCD_SKILL.md` 第 121 行描述的「一句话里常常有两个东西可指（请求本身、接在后面的样本）」典型结构。候选块计数是纯文本结构统计，不需要理解内容。

#### （4）指代是否唯一为什么必须模型判断（栏 C）？

- 判断标准是反事实视角的：**「没看到后面接的那份样本的人（被测），读这句话能不能唯一定下要数的是哪一段？」**（`TCD_SKILL.md` 第 121 行）。被测读到的上下文不止「输入」栏——还有运行时塞进会话的样本正文、工作区里的说明文件、系统/技能提示（`SKILL.md` 第 121 行明说「会话里还常带着别的文本（工作区里那份说明之类）——被测那边两遍能各取一个，而判据钉的是样本自己的数」）。这些信息有的在 `DATA` 文档里（且 `DATA` 正文可能「写在表下面，段首标出编号」而不在描述格，`文档模板.md` 第 182 行），有的根本不在六份文档里（取决于落成时怎么摆会话）。脚本既不知道落成时摆进会话的完整文本集合，也无法推理「冒号后面这一整行」和「这份说明里的对应段」哪一个是判据钉的对象。
- 改法也带判断：脚本最多检查出「输入栏里除了指代词之外有没有写限定词（如『冒号后面』『下面这一行』）」，但无法保证写了「冒号后面」就真无歧义（例如原句里有两个冒号，或样本里也有冒号）。把含糊请求改写成唯一点明范围的请求句子（`TCD_SKILL.md` 第 121 行「点明『冒号后面这一整行』」）是改写自然语言的任务，必须由模型做。
- **顺带一个可半机械化的子问题（实测样本 2 第 1795 行 DATA 变体点名）**：「`按 DATA-87 的 <变体名>` 中变体名是否在 `DATA-87` 里存在且恰有一份」——若从输入栏正则提取 `DATA-(\d+) 的 ([^\s，。、；）)]+)` 得到变体名串 `v`，再去 `Test Data Requirements.md` 对应编号行的 `描述` 格及该 DATA 表下附属正文里统计 `v` 出现次数 `cnt`：`cnt == 0` 或 `cnt > 1` 都能纯字符串计数报为候选。边界：① `描述` 里可能只是提到某变体名作为对比而非定义它，`cnt == 1` 不保证「恰有一份变体定义」；② 变体名写成简称或别名时字面匹配会漏。所以它属于「候选定位准、定论仍需看一眼」的栏 B 预筛增强。

---

### 3.4 第 123 段：无关动作

原文（`TCD_SKILL.md` 第 123 行）：拿「输入」「前置条件」「预期结果」与「判据落在哪一层」几栏对，问被测要做的动作、判官要核对的事里哪些从这条预期结果里引不出来（编译、运行、写实现代码或测试、装工具链、找源码这类），有就回第 4/5 步改掉；夹具与测试数据只放预期结果用得上的东西，不一律禁止源码；要留着在决策依据记理由。模板对应条款：`文档模板.md` 第 116（前置条件）、117（输入）、118（预期结果可校验性）、119（判据落在哪一层）、177（数据项只放引用它的用例判预期结果用得上的东西）行。

#### （1）输入/前置条件里的无关动作候选能否脚本扫描出？——**能扫描出高价值候选（栏 B 预筛）**

- 栏目结构化情况（已在 3.3（1）说明）：
  - `输入`：固定栏名、用例表逐行非空（`文档模板.md` 第 117 行，`check_docs.py` 第 81、616–621 行），脚本直接按表头索引提取每行文本，结构化程度高。
  - `预期结果`：固定栏名、逐行非空（同上），用于对照被核对事项与判官动作描述。
  - `判据落在哪一层`：固定栏名与两个起头值（第 87–88 行），用于把「要读执行过程」层的判官动作判据与输出层区分（该层本身就要看执行轨迹，扫「运行/调用」类词的误报模式不同）。
  - `前置条件`：固定栏名（`文档模板.md` 第 116 行），但**允许全篇统一说明一次而不逐行写**（`check_docs.py` 第 79–81 行不把它列入逐行必查栏），所以预筛脚本需同时读：① 用例表内 `前置条件` 列（若表头有）；② 用例块/全文里「前置条件」公共说明段（散文）；③ `Test Data Requirements.md` 里被引用的 `DATA-n` 的 `描述` 栏内容（`check_flat` 的 `DATA_COLS` 第 68 行结构化，模板第 116、177 行要求「改输入、前置条件、数据项、环境项」一起改，实测样本 3 prompt 第 1845、1850 行也确实要求连 `DATA-93/94/95` 自身描述与夹具要素一起查）。`Test Data Requirements.md` 表下附属正文段落（第 182 行「正文见下面，正文另起一段写在表下面，段首标出编号」）若做完整夹具预筛也需一并抓取。
- **可机械扫描的候选模式（纯关键词/正则匹配）**：
  | 类别（对应 `TCD_SKILL.md` 第 123 行举例） | 可机械扫描的固定模式示例 | 扫描栏位 |
  |:---|:---|:---|
  | 编译 / 构建 | `编译`、`构建`、`编译成`、`build`（单词边界）、`cargo build`、`go build`、`gcc`、`clang`、`make\b`、`tsc` | 输入、前置条件、预期结果、DATA 描述 |
  | 运行（特指跑测试/跑无关程序，而非摆输入） | `运行测试`、`跑测试`、`执行测试套件`、`运行全部测试`、`跑一遍测试`、`pytest`、`npm test`、`go test`、`unittest`、`回归测试`；以及判官侧的「另运行脚本验证」「另外执行一遍看」 | 输入、前置条件、预期结果（判官句） |
  | 安装工具链 / 依赖 | `安装`、`装一下`、`pip install`、`pip3 install`、`npm install`、`apt(-get)? install`、`brew install`、`工具链`、`编译器`、必须联网下载 | 输入、前置条件、DATA 描述、ENV 描述（`Test Environment Requirements.md` 的 `描述` 栏） |
  | 写实现代码 / 写测试 / 改被测 | `写实现`、`实现代码`、`编写实现`、`写代码`、`修改源码`、`改被测源码`、`改源码`、`写测试`、`编写测试用例代码` | 输入、前置条件、预期结果 |
  | 找源码 / 读取源码文件路径 | `找源码`、`查找源码`、`搜索源码`、`读源码`、`读一下源码`、`查看源码`、`阅读源码`、`源码文件`；路径正则：盘符路径 `[A-Za-z]:[\\/](?:[^\s`|，。；]+\.(?:py|js|ts|java|go|rs|c|cpp|h))`、相对源码路径 `[\w./-]+\.(?:py|js|ts|java|go|rs)`（命中 `.py` 文件路径不一定无关——被测脚本本身是 `.py` 时必须传它的路径！所以源码路径命中只能列候选，需标出该路径是否就是被测入口本身） | 输入、前置条件、预期结果 |
  | 判官多余核对动作 | 预期结果内以 `另外`、`此外`、`同时`、`判官还需`、`还要核对`、`一并检查` 引出的分句（与 B1 句式表共用扫描器） | 预期结果 |
  | 前置条件「清单式抄写」违例（窄口径） | `文档模板.md` 第 116 行写明前置条件里代码事实「写清它住在哪一处……不列清单，也不贴一段代码当示例」：可机械统计前置条件格内反引号包住的独立标识符数量（如 > 5 个）或代码块围栏 ``` 出现次数，超阈值的列为「疑似清单/贴代码示例」候选 | 前置条件 |
- **跨栏夹具引用差集预筛（纯集合运算，直接服务「夹具是否预期用得上」的第一轮初筛）**：
  - 对每条 TC：从 `输入` 与 `前置条件` 提取 `DATA-n` 集合 `D_in` 和 `ENV-n` 集合 `E_in`（注意先做区间展开以免 `DATA-6 至 DATA-14` 只认两端，展开规则同 B13）；从 `预期结果` 提取 `DATA-n`/`ENV-n` 集合 `D_exp`/`E_exp`。
  - 输出差集候选 `D_in - D_exp` 与 `E_in - E_exp`，以及被引 DATA 的「英文名」在该 TC 的 `预期结果` 里是否原样出现（英文名在 DATA 表里是独立栏，`DATA` 的 `NAME_COL` 检查已在 `check_docs.py` 第 1154–1158 行强制存在且合 `[a-z][a-z0-9_]*$` 格式，可直接关联读取！）。
  - 这一步完全不需要语义：编号集合与字符串包含就能算出「这条用例摆了哪些 DATA，但预期结果里既没写编号也没写它的英文名」。对实测样本 3 提到的 `TC-215、TC-223` 等「前置条件摆了但预期结果用不到的样本」，这类预筛能把最明显的候选批量捞出来。
- 反向对 DEC 保留记录的机械存在性检查：对以上扫描命中高优先级的 TC，检查 `Decision Basis.md` 的 `决定` 栏文本里是否包含 `TC-n`（或它的区间形式 `TC-x 至 TC-y` 展开后含该号——区间展开又是纯整数运算）。完全没出现在任何 DEC 条目里的列为「若保留未见 DEC 说明」候选提示。同样只查存在性，不判理由内容。

#### （2）「该动作是否从预期结果里引不出来、夹具是否预期用得上」为什么必须模型判断（栏 C）？

- **被测对象本身决定动作的合法性**：测试 `pip` 或安装器技能时，「安装依赖包」就是核心测试步骤；测试一个代码生成/设计技能时，要求被测「阅读给定源码文件并输出设计稿」（实测 xlsx-merge 测试项若测生成设计，`文档模板.md` 第 116、177 行专门写「预期结果要判『按已有实现出设计』这类，源码就该在夹具里，被测读它不算无关」「不一律禁止源码」）完全正当。关键词扫描器只认识「安装」「源码」这些字，不知道当前 `Test Model Specification.md` 的被测对象是不是就干这件事的——判断「这个动作是不是为了得到这条预期结果所必须做的准备」必须理解测试依据规定被测要做什么、这条用例在验证哪个契约。
- **夹具要素与预期结果之间是内容依赖而非字面点名**：预期结果写「输出合法 sheet 名单为 `['订单']`」，并不会把 `DATA-93` 这个编号或它的英文名写进预期结果——按集合差集算它是「前置摆了 DATA-93、预期没提 DATA-93」，但预期结果里的 `'订单'` 恰恰就是 DATA-93 样本内容推导出来的期望值！字面差集会把这种完全正常的用例成批捞进候选（这是差集预筛的主要误报源），只有读懂「DATA-93 描述了哪些工作表、过滤规则排除哪些、剩下的名单是不是预期那几个」才能判断它到底有没有用上。同理「DATA-95 里造了脏要素，但只有使样本无法加载或预期不成立时才报」（样本 3 prompt 第 1845 行原话）更必须理解样本构造与加载源码行为，纯机械完全判不了。
- 所以栏 B 预筛给模型的正确交付物不是「可疑清单判决」，而是**带上下文的候选工作表**：每行列出 `TC 编号 + 命中句 + 该 TC 完整输入/前置/预期/层次栏摘要 + 引用 DATA 的描述摘要`，让模型只处理预筛命中的候选子集和差集候选，而不必从零逐条翻几百条用例的四个栏，同时保留模型自己扫剩余未命中行的裁量空间。

### 3.5 主流程在子代理之前跑预筛，还是并入 `check_docs.py`：可行性事实与影响面（供票 03 取舍）

本节只陈述事实与影响面，不替票 03 做最终选择：

1. **作为「子代理之前跑的只读预筛脚本」的可行性与影响面**：
   - 技术上完全可行：所有预筛（B1～B4、B16、B20 等）只需要读六份 Markdown 文档（和可选的外部测试依据文件做字面量比对），不依赖 `check_docs.py` 的 `numbering.json` 是否存在，也不调外部子进程；可在主流程第 115 行（`TCD_SKILL.md` 第 115 行派独立子代理处）之前由主流程跑一遍，把产出的候选清单文件路径或摘要连同「六份路径 + 四段正文」一起交给子代理。这与第 115 行「新上下文、不继承主会话上下文、不用 fork」不冲突——子代理仍然全新上下文，只是输入材料里多附了一份机械筛好的候选索引，子代理仍按四段正文口径独立判断、允许推翻预筛候选并补查预筛漏掉的行。
   - 影响面事实：① 预筛结果**不直接改退码、不当硬错误**，误报只影响模型筛选时的注意力分配，不会把正确用例直接判挂；② 新增一个独立脚本后，技能包自包含（`TCD_SKILL.md` 第 209 行目前写「`scripts/` 下只剩 `check_docs.py`」），若在 `scripts/` 下加脚本需同步改 `SKILL.md` 第 209 行、`test_example.py`（目前未限脚本数，只查 `numbering.json` 与词表，`test_example.py` 第 150–165 行）及技能自身测评方案中关于 `scripts/` 内容的用例描述（如有）；③ 预筛脚本本身需要单元测试保证「切分单元格/块」与 `check_docs.py` 一致，否则会出现预筛筛出的 TC 与 `check_docs.py` 认的 TC 不一致。
2. **并入 `check_docs.py` 的可行性与影响面**：
   - 技术上也可行：`check_docs.py` 已有现成的 `tables`、`split_row`、`pick_all`、`defined`、`case_layers`、`proc_cases`、`name_fields` 解析函数（第 228–378、998–1026 行），在其 `main`（第 1465–1501 行）里挂新的 `check_*` 函数最直接；同插件 `numbering.py` 也只通过 `numbering_call` 黑盒调用，改 `check_docs.py` 本身不影响 `numbering.py` 独立运行。
   - **硬报错通道（`rep.err`，影响退出码退 1）的影响面**：
     - 只应放「误报率接近 0 且属模板明文硬契约」的检查（如 B19 非 BMP/`U+FE0F`、B12 可追溯性含 `TM-`、B15 `依据的来源` 三值枚举、B7①② 英文名列表前缀漏检修复、B8 漏排口径修正）。像关键词预筛附带动作/无关动作/措辞（B1～B4）本质上召回靠词表、误报依赖语义，若当 `rep.err` 硬报错会直接误伤合规用例并迫使产出写出规避关键词的怪句子，不适合做硬报错；若放进 `check_docs.py` 也只能走 `rep.warn`（提示）通道——但注意 `check_docs.py` 末尾即便有提示也照打「机械项全过」（第 1504–1505 行）且退 0，`rep.warn` 在子代理链路里很容易被略过。
     - **对现有测试与测评资产的直接影响（一手核实）**：
       - `test_check_docs.py`：`main()`（第 1006–1142 行）跑 `CASES`（第 195–659 行，几十组精确期望退出码与期望文本断言）和 `NUMBERING_CASES`（第 161–177 行），另加 10 个独立检查函数。新硬报错规则只要命中现有期望退 0 的改坏用例就会打破断言（例如「英文名写中段编号」若改严 `NAME_IS_ID` 不影响现有用例，但其它新增检查若作用到 fixture 就会变），需逐条跑测试确认；「项目配置新增 EXT- 系列」（第 166–169 行）等只给 DATA 加 `## EXT-1` 标题的用例若触发新全局检查也会改变期望。
       - `test_example.py`：`check_example()`（第 84–107 行）把 `references/文档示例.md` 拆成六份喂给 `check_docs.py`，断言 `code == 0` 且输出同时含 `0 处错误` 和 `0 处提示`——**新检查若产生哪怕 1 条 `warn` 提示都会让 `test_example.py` 失败**！`test_check_docs.py` 的 `CASES` 里也有多条写 `!对不上` 等负向断言，加 `warn` 需同步检查示例文档本身是否先被新提示命中。
       - `evals/test-case-design/cases/*.yaml`：一手 `grep`（2026-12-26）确认引用 `check_docs` 的共 **12 个 yaml 文件、13 行判据**（分布在 `tp01-01-TC-1` 第 40 行、`tp01-02-TC-2` 第 41 行、`tp01-03-TC-13` 第 33 行、`tp02-01-TC-3` 第 38 行、`tp02-02-TC-4` 第 33 和 38 行、`tp02-03-TC-11` 第 38 行、`tp02-04-TC-46` 第 37 行、`tp03-01-TC-5` 第 33 行、`tp03-02-TC-6` 第 37 行、`tp03-03-TC-9` 第 33 行、`tp03-04-TC-10` 第 34 行、`tp04-01-TC-7` 第 33 行，均在 `C:\Study\shared-skills\evals\test-case-design\cases\` 下）。这些判据写的是「被测技能在评测里新写出的六份文档通过 `check_docs.py` / `check_docs.py` 零报错」——注意这些 yaml 文本里还残留旧脚本名 `issue_ids.py`（如 `tp01-01-TC-1` 第 40 行写 `issue_ids.py --case-dirs`）。并入硬报错后，被测技能在评测中若没按新规则写对文档就会因 `check_docs.py` 报错去返修，修不到零错才会挂判据；但技能改版必须同步评估这些 yaml 判据文本与技能承诺的一致性（按仓库规则测试项随技能改动同步）。
     - 改 `plugin/skills/test-case-design/numbering.json`（B5 加 `dangling_documents`）的影响面：技能第 0 步把它复制进新产出目录，因此影响**所有新写和重跑产出的目录**（包括上述 yaml 评测里被测产出的目录），而**已存在目录**保留着各自的 `numbering.json` 拷贝则不受影响（`check_docs.py` 读的是 `<产出目录>/numbering.json` 而不是技能目录下的，第 1418–1419 行！仓库内 `evals/test-case-design/test-case-design/numbering.json` 就是一份独立拷贝，本次 `diff` 确认当前内容与技能目录的一致，但改技能目录那份不会自动改它，需同步更新存量目录里的拷贝）。

---

## 四、逐项清单第 2 大项：三次派发额外要求子代理核对的项目

实测三次独立复查 prompt 全文在 `prompts-and-rules.md` 的 `C_测评方案独立复查`（第 1748–1863 行）：样本 1（第 1753–1766 行）、样本 2（第 1790–1800 行）、样本 3（第 1818–1854 行）。以下按票列出的七组逐项给归属、证据与缺口成因。

### 4.1 编号类

对照项：DEC 是否 1 起连号；`TC-`、`TP-`、`DATA-`、`ENV-`、`DEC-`、`TCOV-`、`TM-` 编号非空、重复、形制检查；`DATA-`/`ENV-` 在 Case 与 Procedure 中的引用悬空。

#### （1）DEC 1 起连号 —— **栏 A 已覆盖**（`contiguous: true`）

- 覆盖链路：`numbering.json` 第 76 行给 `DEC-` 配 `"contiguous": true`；`check_docs.py` 在六份齐全时调 `numbering.py check`（第 1453 行）；`check_series` 的 `contiguous` 分支（`numbering.py` 第 634–645 行）检查 `defined` 数字集合是否等于 `{1, ..., max}`，缺号报「编号不是从 1 起连续（缺号：DEC-x）」。
- 佐证单测：`test_numbering.py` `test_contiguous_for_dec_only`（第 470–485 行：DEC 缺 2 报错、TC 缺 2 不报）；`test_check_docs.py` `CASES` 第 229 行（`决策缺号` 期望退 1 含「编号不是从 1 起连续」）、第 263–265 行（同号且缺号时重复与连号两条都报）、第 401–403 行（头一条删号报连号错误）。
- 已知盲区（均属栏 B 才能补）：
  - **只增不改的内容保护是近似的**：`TCD_SKILL.md` 第 127 行说「决策依据的编号必须 1 起连号，缺号或有旧条目被删改过都报错」、`文档模板.md` 第 291 行说「中间缺号或最大号大于行数，都会被报成『只增不改』被破坏」——但 `contiguous` 只看数字集合 `{1..max}`，**只要旧条目正文被改掉而编号行数和编号集合不变（例如改了 DEC-5 的「决定」栏文字、或删掉 DEC-2 又在末尾补一条 DEC-20 替代内容但编号没断），`contiguous` 完全不报**。行数对编号数检查（`check_docs.py` 第 1233–1234 行）也只查当前行数 == 当前定义编号个数。要真正核对「模型决策旧条目一个字不改」（`文档模板.md` 第 283 行），需要拿 git 上一版本或上一次快照逐行做文本 diff（只比对「模型决策」块已有 `DEC-n` 行的单元格文本是否一致，纯字符串比对，属栏 B；但若产出目录不在 git 内或基线未提交，git diff 拿不到稳定基线——这是它落地时的前提条件事实，需外部快照提供基线）。
  - 首格写坏时的盲区：`defined`/`countable_places` 都靠首格 `fullmatch` 或标题/加粗，`contiguous` 只要求 1 到最大号连续；若把最后一行 `DEC-20` 首格误写成非纯编号格式但它又从标题/加粗被认作 `20`，连号集合不变（不报错），靠单元格其它非空检查兜底，属格式边角。

#### （2）七个前缀的非空、重复、形制（补零）—— **栏 A 已覆盖基础项，但 `duplicate` 来源口径导致重复检查有明显漏面（补漏属栏 B）**

- **非空（栏 A）**：`require_nonempty` 在 `_normalize_series` 默认 `True`（`numbering.py` 第 185–186 行），`numbering.json` 七个系列都没把它关掉，故 7 个系列全部要求「至少有一个定义处」（`numbering.py` 第 622–624 行报 `系列 XX- 一个编号都没有`；`test_numbering.py` `test_require_nonempty` 第 428–442 行佐证）。
- **重复（部分栏 A，跨来源重复属栏 B）**：
  - 已覆盖的：`table_columns` 非空的五系列（`TCOV-`、`TC-`、`DATA-`、`ENV-`、`DEC-`）表首格重复由 `numbering.py check` 报 `编号重复定义`（`numbering.json` 第 17–20、26–29、47–50、59–62、71–74 行；`test_check_docs.py` 第 236–265 行表内同号用例均期望退 1）；未配 `table_columns` 的 `TM-`、`TP-` **同号标题重复**由 `numbering.py` 报（`test_check_docs.py` 第 230–235 行「模型两个同号标题」「规程两个同号标题」期望退 1）。
  - 未覆盖的（栏 B）：`countable_places`（`numbering.py` 第 560–567 行）硬编码只挑 `"table"` 或 `"heading"` 一种来源，**加粗（`bold`）永远不进 `duplicate`**，所以：
    - `TCOV-`、`TC-`、`DATA-`、`ENV-`、`DEC-` 的两个同号**标题**或两处同号**加粗**不会被 `duplicate` 报，而且 `check_docs.py` 的「行数 != 编号数」检查也兜不住「表外多写了一个标题/加粗定义」的情况——例如用例表里只有 `| TC-1 | ... |` 一行，正文里再写一个 `## TC-1 补充` 标题，`tcs` 定义集合仍是 `{1}`（`defined` 按 key 去重，`check_docs.py` 第 307–310 行），`case_tables` 数据行数 `rows` 也是 `1`，`rows != len(tcs)` 为 `1 != 1` False 不报错！同理 `TCOV` 表外加一个同号加粗也不报错。实测已验证 `numbering.py check` 对 `TC-` 表首格 1 次 + 加粗重复 2 次返回 `rc=0`、`errors=[]`。
    - `TM-`、`TP-` 的两个同号**加粗**或两行同号**表首格**不被 `duplicate` 报（`test_numbering.py` 第 444–468 行 `DUP-` 加粗重复明确期望不报 duplicate）。
  - 补查时的纯机械规则注意点（B6 的实现陷阱）：不能简单把 `ids_from_text` 与 `ids_from_rows` 的位置列表合并数长度，因为标准模型写法**同时**有 `## TM-1 模型名` 标题和 `**唯一标识符**：TM-1` 加粗行（见 `test_check_docs.py` 的 `MODEL_TEXT` 第 37–39 行，这是正常基线写法！），合并数位置会把每个正常模型都误报为重复。正确机械做法是按条目块切分后检查「同一编号是否出现在两个不同的条目块中，或在同一种定义容器（数据表行/独立定义标题块）里出现两次」，属于结构化解析代码（改 `check_docs.py` 或扩展 `numbering.py` 的 `define`/`duplicate` 模式）。
- **形制（补零，部分栏 A）**：`numbering.py check` 的 `zero_pad_places` 无条件查「数字以 0 开头且长度 > 1」报 `编号补了零：XX-01，应为 XX-1`（`rule: "format"`，第 654–660 行）。测试覆盖：`test_numbering.py` `test_format_zero_pad`（第 506–522 行）、`test_check_format_in_dangling_reference`（第 552–563 行）、`test_check_docs.py` 第 172–173 行。
  - 覆盖范围缺口：只扫「`define` 认出的定义处」和「该系列 `dangling_documents` 列出的文件」。所以：
    - `TC-01` 若出现在 `Test Procedure Specification.md`（已配）或 TC 表首格/标题/加粗定义处 → **已查（栏 A）**。
    - `TC-01` 若只出现在 **`Test Case Specification.md` 的对应表「覆盖它的用例编号」格里**（如 `TCOV-1 | ... | TC-01`）→ **当前不查**！因为 `TC-` 的 `dangling_documents` 只有 `Test Procedure Specification.md`（`numbering.json` 第 31 行），而对应表首格是 `TCOV-1` 不产生 TC 的 `define_places` 记录，`zero_pad_places` 两处循环都扫不到它！（`check_docs.py` 对应表核对用 `re.findall(r"TC-(\d+)", covered)` 后 `int(x)` 比较存在性，第 683 行，`int("01")==1` 在 `tcs` 里所以也不报错。）
    - `DEC-01`、`TM-01`、`TP-01`、`TCOV-01` 写在散文引用里（非定义处）→ **当前不查**。
    - **补法（栏 B，只改 `numbering.json` 配置即可）**：把 `"Test Case Specification.md"`、`"Decision Basis.md"` 等通用稿文件名加入相应系列的 `checks.dangling_documents` 数组，`zero_pad_places` 的第 597–600 行循环会自动扫描这些文件全文里的补零编号并报 `format` 错——**同时会打开这些文件里该前缀的悬空引用检查**（一体两面，配置不能只开补零不开悬空，`zero_pad_places` 没有独立配置开关）。若要「只查补零、不查悬空」或「查全六份补零」，则需改代码给 `checks` 加独立开关。

#### （3）`DATA-`/`ENV-` 在 Case 与 Procedure 中的引用悬空 —— **栏 A 已覆盖**（`dangling_documents` 实际语义已核对）

- 配置位置：`numbering.json` 第 54 行（`DATA-`）与第 66 行（`ENV-`）都配了 `"dangling_documents": ["Test Case Specification.md", "Test Procedure Specification.md"]`。
- 源码实际行为（`numbering.py` `check_series` 第 646–653 行 + `scan_references` 第 570–578 行）：
  - 方向：从这两份文档**引用方**指向 `DATA`/`ENV` 文档**定义方**（`numbers` 来自 `config["documents"]` 全部文档按 `define` 认出的定义集合，含 `Test Data Requirements.md`/`Test Environment Requirements.md` 的表首格、标题、加粗）。
  - 检查位置：这两份文件**全文逐行正则** `DATA-(\d+)` / `ENV-(\d+)`，不挑栏位——用例表「输入」格、「前置条件」格、「预期结果」格、规程「启动」格、表外散文、代码块里的都算。单测 `test_dangling`（`test_numbering.py` 第 487–504 行）专门用散文 `正文里引用 DATA-9。` 验证，期望报 `rule="dangling"`、`message` 含 `DATA-9`、`where == "B.md:1"`；`test_check_docs.py` 第 381–384 行验证 `DATA-9` 写输入栏、`ENV-9` 写规程启动栏均报「引用了没有定义处的 …」退 1；`test_check_docs.py` 第 394–397 行还验证了编号写在「预期结果」栏也算引用、不误报孤儿。
  - 报错方式：同一文件内同一未定义编号多处出现合并为一条 issue，`where` 是顿号分隔的 `文件名:行号` 列表（`check_docs.py` `numbering_check` 第 449–452 行把每条 issue 转成 `rep.err(where, message)`，故 `check_docs.py` 输出形如 `  [错误] Test Procedure Specification.md:15：引用了没有定义处的 ENV-9`，最终退 1）。
- **已知盲区与边界**：
  1. 六份缺一即跳过整个 `numbering.py check`（`check_docs.py` 第 1450–1451 行），此时 DATA/ENV 悬空也不查。
  2. 其它文档（`Decision Basis.md`、`Test Model Specification.md`、`Test Data Requirements.md` 自身、`Test Environment Requirements.md` 自身）里的 `DATA-999`/`ENV-999` **不查**（实测隔离验证在 DEC「决定」栏和 DATA 描述里写 `DATA-999` 均 `rc=0` 全过）。补法属**栏 B（只改 `numbering.json` 把文件加进 `dangling_documents`）**。
  3. `DATA-6 至 DATA-14` 这类区间写法只认到两端 `DATA-6` 和 `DATA-14`，中间 `DATA-7..13` 没被算作引用——后果是 `check_flat` 的孤儿提示可能误报它们没被引用（实测已复现：`DATA-6 至 DATA-14` 写成输入后，`DATA-7` 到 `DATA-13` 全部被报孤儿 `[提示]`，退码仍为 0），而**不会**因中间号未定义产生漏检悬空（因为悬空查的是「写出来的号是否都有定义」，没写出来的号不在引用集合里）。区间展开消孤儿误报属**栏 B**（改 `check_docs.py` `referenced` 或引用收集处，第 381–383、1483–1487 行）。
  4. 反向「DATA/ENV 定义了没被 Case/Procedure 引用」：现有 `check_flat` 只给 `warn` 提示、不影响退 0（`check_docs.py` 第 1128–1132 行，单测第 387–390、398–399 行明确期望退 0 且有提示）。这是**设计上有意的宽松口径**（`check_docs.py` 第 26–27 行注释说明某些数据或环境可能确实没有哪条用例直接引它）。若要把孤儿从提示升为硬错误属栏 B（改一行 `rep.warn` 为 `rep.err`），但会改变现行契约与单测预期，属规则取舍而非纯技术补漏。
  5. 项目自定义前缀（`文档模板.md` 第 60 行允许跟随项目惯例，写进 `numbering.project.json`）：`numbering.py` 能检查新增的前缀系列本身，但 `check_docs.py` 的 `check_flat`、`defined(..., "DATA-")` 把七个内置前缀写死在代码常量里，**不认识替换 `DATA-` 的自定义前缀**——`test_check_docs.py` 第 391–393 行专门有一条测试标明「数据项用了项目自己的编号（文档模板第二节允许跟随惯例，脚本不认这个前缀——已知边界）」，期望退 1 报「系列 DATA- 一个编号都没有」。这属于源码与模板契约不一致的既有已知边界，顺带记录备查。

---

### 4.2 `TP` 与 `TC` 关系

实测依据：样本 2 prompt 第 1800 行「TP-17『有序执行测试用例』的 26 条与 TC-181 至 TC-206 一条不多一条不少、高风险在前；『各批落到哪』TP-17 行与规程一致」；样本 3 prompt 第 1852 行「TP-18『有序执行测试用例』的编号顺序、『各批落到哪』TP-18 行的目录名（格式 `tp18-<位次2位>-TC-<号>-<英文名>`）与 TC 英文名是否一致」。样本 3 对应的产出里 TP-18 落在脚本批（`C:\Study\work\evals\xlsx-merge\test-case-design\Test Procedure Specification.md` 第 279–298 行「各批落到哪」所有行「执行器」均为 `脚本` 且「用例目录名」栏全部填写了值）。

逐项归属如下：

| 子问题 | 归属 | 源码证据、检查精度与缺口 |
|:---|:---|:---|
| `order_field` 栏里引用的 TC 编号是否都存在 | **栏 A**（经 `check_docs.py` 调 `names` 与 `check` 双重覆盖，六份齐且表格式标准时生效） | `names`：`case_num not in names_map` 报「`TP-n` 的「有序执行测试用例」栏引了 `TC-x`，文档里查不到这条用例的定义」（`numbering.py` 第 837–840 行，这里要求 TC 在 `case_columns` 表首格有定义且英文名非空）；`check`：`TC-` 的 `dangling_documents` 含 Procedure 文档（`numbering.json` 第 31 行），全文报「引用了没有定义处的 TC-x」（`numbering.py` 第 650–653 行）。两者经 `check_docs.py` 均转为退 1（`names` 的经第 1478–1480 行 `rep.err`）。单测：`test_check_docs.py` `NUMBERING_CASES` 第 174–176 行同时断言两条错误都出现。盲区：`names` 一处错整批退 2 导致目录名比对跳过；`order_field` 行括号里顺带提的 TC 也被当成列表项（B9） |
| 某 TP 的 `order_field` 栏是否为空 / 没写 | **栏 A**（经 `names`，六份齐时） | `numbering.py` 第 822–825 行 `if not refs` 报错「还没写『有序执行测试用例』栏，或者栏里没有 TC- 编号」；`test_numbering.py` `test_empty_order_field_exits_2`（第 757–771 行）验证。经 `check_docs.py` 转为 `rep.err` 退 1（六份齐时）。注意 `check_docs.py` 自己在 `proc_cases` 里对某一条 TP 的 `order` 为空不单独报错（第 1105 行只在**所有**规程都没排任何 TC 时才报「每条规程都没排出用例」），单条 TP 栏空主要靠 `names` 抓——一旦 `names` 因任何原因没跑（如六份缺一份）或整条 TP 漏切标题，单条 TP 空栏可能在 `check_proc` 里静默漏过 |
| 「TP 该包含哪些 TC，业务上一条不多一条不少」 | **栏 C**（目标集合未结构化给定时）；若目标 TC 集合已明确给出（如 prompt 指定 `TC-181 至 TC-206`）则该集合差比对是**栏 B** | 文档里没有任何一个固定栏声明「本 TP 应包含哪段 TC」——`目标` 栏是一句自然语言，`有序执行测试用例` 栏本身是被检查对象（`文档模板.md` 第 141–150 行）。`names` 只按 `order_field` 现有列表顺序编号次派生，从不拿它与外部期望集合比；`check` 不读 `order_field`；`reconcile` 不读 `derive`。**脚本能查的集合恒等只有「文档里写了什么 ↔ 另一处写了什么」**：当外部复查任务（或 DEC 中可明确锚定的句式）给出目标集合 `S`（例如整数区间 `181..206`），算 `set(order[tp]) == S`、`len(order[tp]) == len(S)`（查重复）、`set(order[tp]) - S`（多出的）、`S - set(order[tp])`（漏掉的）是纯集合运算（栏 B）；但脚本自己无法从需求或 `目标` 散文推出「TP-17 应该管 `TC-181..206` 而不是别的」这一业务划分（栏 C）。另外 B8 所述「每条 TC 至少进一个 `order_field`」的全局兜底本应机械保证，当前因 `check_docs.py` 第 1076 行把 `mentioned` 当 `scheduled` 用而有实测证实的漏检（只在启动栏提一句即算已排） |
| TP 列表「顺序错」 | 拆两半：**顺序是否与 `order_field` 栏一致**对评测批是**栏 A**；**顺序是否符合业务依赖/分组意图**是**栏 C**（从固定格式 DEC 顺序清单提取候选序列做比对属**栏 B** 预筛） | `names` 按 `ordered_refs` 出现顺序枚举 `pos`（`numbering.py` 第 827 行，`test_order_by_order_field_not_id` 第 611–617 行验证 `TC-6、TC-1` 派生位次 `01` 给 `TC-6`、`02` 给 `TC-1`）；`check_case_dirs` 对评测批用 `tokens == want` 比对列表（`check_docs.py` 第 810、824–826 行，第 `pos` 个对不上会报「第 N 个对不上：写的是 X，应为 Y」，单测 `test_check_docs.py` 第 534–535 行验证位次错能抓）。但若 `order_field` 栏本身顺序排错了业务依赖，两处会一起错、一起通过——`check_docs.py` 第 836 行注释也明说「分得对不对……是判断，脚本报不了」。DEC-65 之类自然语言顺序承诺（实测 `Decision Basis.md` 第 82 行「规程内顺序为：成功名单与过滤主路径（TC-207 至 TC-209）→ …」）中「按什么主题分组合理」属栏 C；提取括号内 TC 区间展开序列与 `order` 列表比对位置是否一致属栏 B 预筛（B20）。至于「高风险在前」：用例的「风险等级」栏在 `文档模板.md` 第 114 行是「需要时写」（非必有栏），覆盖项清单的「风险等级」栏（第 104 行）则必有——若同一 TC 跨多个风险等级覆盖项，`check_docs.py` 现有代码也没提取 TC 风险等级，所以「TP 是否按风险等级排」脚本目前没有现成数据通路，硬要查需先从覆盖项/对应表关联风险等级再排，且「是否允许主题优先于风险」本身就要看 DEC 决策（DEC-65 就明确推翻了「高风险在前」惯例），属栏 C |
| 用例目录名 `tp18-<位次2位>-TC-<号>-<英文名>` 与 TC「英文名」列一致 | **评测批（执行器为控制器/子代理）是栏 A；脚本批（执行器为脚本）未覆盖，属栏 B** | 评测批：`names` 从 `case_name_map`（TC 表 `英文名` 栏，`numbering.py` 第 739–760 行）取值填 `{name}`，按 `template`（`numbering.json` 第 37 行 `tp{procedure:02d}-{position:02d}-TC-{case}-{name}`）拼出目录名，`check_case_dirs` 拿「各批落到哪」行的 `tokens` 与它逐项全等比对（`check_docs.py` 第 804–830 行），因此位次两位、TC 号不补零（`case_num` 是 `int`）、英文名与 TC 栏一致全部间接保证（单测 `test_check_docs.py` 第 529–544 行覆盖少一段、规程号位数不够、位次不对、第一段规程号不对、TC 号不存在、第四段英文名不一致六种改坏，全部期望退 1）。<br>**脚本批缺口（本票最关键发现之一）**：`check_case_dirs` 第 782–789 行对执行器以 `脚本` 起头的行直接跳过；`CASE_DIR_RE`（第 155 行）从未用于校验；`numbering.py` 的 `reconcile` 只按 `finished_pattern` 找 `TC-<数字>` 编号出现（第 920–924 行），既不核目录名格式也不核英文名。**实测铁证**：`C:\Study\work\evals\xlsx-merge\test-case-design\` 的 18 行「各批落到哪」全是脚本批且填了目录名（第 281 行起），直接跑 `check_docs.py` 输出里没有任何一条「目录名清单」检查通过记录（跳过）；把临时副本里 TP-1 的目录名改成 `tp99-99-TC-2-totally_wrong_name、tp01-01-TC-1-wrong_english`（用存在的 TC 号避开悬空扫描），`check_docs.py` 仍输出 `0 处错误` 且 **`rc=0`**。补法属栏 B（`check_case_dirs` 对脚本批若填了目录名也按模板/TC 英文名或 `CASE_DIR_RE` + `order` 解析核对，纯字符串比对） |
| `Test Procedure Specification.md` 开头计数句 | **栏 B**（窄句式命中比对）；当前**完全未覆盖** | `check_docs.py` `check_proc` 只查规程字段、执行器、分批表与用例漏排（第 1029–1113 行），从不读 `# 测试规程规格说明` 下面的开头散文段落做数字比对。实测 xlsx-merge 第 3 行写法为 `本文件把 226 条测试用例编排成 18 条测试规程。`（`C:\Study\work\evals\xlsx-merge\test-case-design\Test Procedure Specification.md` 第 3 行）——句式固定时正则 `本文件把\s*(\d+)\s*条测试用例编排成\s*(\d+)\s*条测试规程` 提取两个整数与去重定义数 `len(tcs)`、`len(tps)` 比对是纯整数运算。缺口原因：① 现有代码没写这个正则；② `文档模板.md` 第五节（第 137–151 行）并未强制要求在开头写这句固定格式计数句，所以规则若做成「未命中固定句式也报错」会误伤按旧模板自由写开头的文档，合理形态是「命中固定句式就比数，不等报错；未命中跳过（或在预筛里报未识别提示）」。计数「应该写多少」本身是机械数定义条数，不涉及语义 |
| 「各批落到哪」行与 TP 条目一致性 | 部分**栏 A**（已列全、无不存在 TP、评测批目录名）；其余部分**栏 B** | 已由栏 A 覆盖：① 块与表存在非空（`check_docs.py` 第 842–855 行）；② 表里 `规程` 列 `findall` 出的 `TP-n` 集合 == 定义 TP 集合，不多不少（第 856–873 行，`check_batches_missing_tp` 第 839–865 行验证漏 TP 报错）。<br>未覆盖但纯机械可判（栏 B）：① **脚本批一行写多个 TP** 或同一 TP 在多行重复——`check_batches` 用 `listed` 集合收 `findall` 结果（第 863 行），`脚本` 行写 `TP-1、TP-2` 会把两个号都收进 `listed`，只要表别处不少 TP 就不报错；② 行内「执行器」列值与该 TP 块里的「执行器」字段值不一致（例如批次行写 `脚本`，TP 块里写 `子代理`：现在 `check_batches`/`check_case_dirs` 只拿批次行的执行器决定查不查目录名，`check_proc` 只拿 TP 块的执行器做判据层次核对，两处各看各的从不互相比对！`zip(sorted(tps), executors)` 的错位风险见 B14）；③ 「落到哪」格留空不报错（第 858–862 行只查「规程」格非空）；④ 「脚本」批行的「用例目录名」格按模板第 167 行应空着，非空不查（注意实测 xlsx-merge 习惯填了，改这条前需先统一模板与实测习惯）；⑤ 同一 TP 被拆进不同落点类别（同时出现在脚本批行与评测批行——把各行 `TP` 集合按类别分桶查交集即可机械识别「劈成两半」，纯集合交集运算；至于「按什么判据落点分几批最合理」属栏 C，`check_docs.py` 第 836–838 行亦如此声明） |

---

### 4.3 「覆盖项 ↔ 用例对应表」与 `Test Case Specification.md` 用例定义

对应表确切结构（`文档模板.md` 第八节，第 217–230 行，尤其第 219–226 行；表头三栏与常量 `MAP_COLS`（`check_docs.py` 第 72 行）逐字一致）：

```markdown
| 覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号 |
|:---|:---|:---|
```

- `覆盖项编号`：写 `TCOV-…`，「一条覆盖项一行，全部覆盖项都要列上」（`文档模板.md` 第 222 行）。
- `覆盖项描述`：一句话说清这条覆盖项是什么，「与覆盖项清单里的描述一致即可——不看清单也读得懂这张表」（第 223 行）。**注意模板原文是「一致即可」，没有写「一字不差照抄」**。
- `覆盖它的用例编号`：把覆盖它的用例编号都写上（`TC-…`，多条用顿号分开）；「判为不可行、已从分母里剔除的」写「不可行」后可接原因；「还等着补用例的」留空（第 224–226 行）。
- 两张对应表都不带 `英文名`（`文档模板.md` 第 77、230 行）。注意 `check_docs.py` 对 `MAP_COLS` 对应表**没有**像 DATA/DEC 那样检查「多出模板没有的栏」——`check_case` 只检查 `len(row) < len(MAP_COLS)`（第 658 行），表头多一列（如「序号」「英文名」）不报错（`test_check_docs.py` 第 596–601 行的测试甚至专门验证了对应表多一列「序号」时覆盖率核对不误报——源码现状就是对应表允许多余列）。

逐项核对归属：

1. **「对应表里出现的 TC 都存在」—— 栏 A 已覆盖**。
   - 源码：`check_docs.py` `check_case` 第 675–686 行：对 `覆盖它的用例编号` 格 `covered`，先排除留空与不可行，再 `found = re.findall(r"TC-(\d+)", covered)`；若 `not found` 报「没有 TC- 编号、也没写不可行」（第 676–681 行）；否则对每个 `x` 检查 `int(x) not in tcs`，报 `TCOV-n 引用了没有定义处的 TC-x`（第 683–685 行）。
   - 单测：`test_check_docs.py` 第 346–348 行「对应表引用了没写出来的用例」（`TC-9`）期望退 1 输出含「没有定义处」。
   - 已知精度细节：① 因为是 `findall` 扫该格全部子串，`covered` 格备注里顺带写的其它 `TC-n` 也会一起要求存在（偏严但一致）；② 补零 `TC-01` 因 `int("01")==1` 且 `TC-01` 在 Case 文档里不被 `zero_pad_places` 扫到（见 4.1），所以**对应表里的补零引用漏查**（补法属栏 B：把 `Test Case Specification.md` 加进 `TC-` 的 `dangling_documents` 配置即可让补零被抓，或改 `check_docs.py` 正则同时校验 `0` 开头）；③ `covered` 格混写说明文字只要含至少一个存在的 `TC-n` 就能过格式关。

2. **「某 TC 没有出现在任何对应表行」与「主流程第 113 行留空行检查」—— 两个方向都是栏 A 已覆盖**。
   - **TC 侧「定义了却没进任何对应表行」（孤儿用例）**：`check_docs.py` 第 697–699 行 `orphan = sorted(set(tcs) - covered_ids)`，非空报 `rep.err`「有定义处却没被任何覆盖项引用的用例：...」（`covered_ids` 在对应表核对循环里累加 `int(x)`，第 686 行）。单测 `test_check_docs.py` 第 349–353 行「有用例没被任何覆盖项引用」验证退 1。
   - **TCOV 侧「对应表行里留空（没有用例覆盖、欠着）」（主流程第 113 行「缺哪些覆盖项看对应表里留空的行」）**：`check_docs.py` 第 670–671 行把 `not covered`（空字符串）的 `TCOV` 号放进 `empty` 列表，第 688–692 行非空即 `rep.err`「对应表留空 N 行：TCOV-... ——留空表示这条覆盖项还没有用例覆盖」。单测第 336–337 行验证。豁免条件只有一个：那一格含 `不可行` 子串且不含 `TC-\d+`（`infeasible_covs` 第 540–559 行、第 673–674 行跳过）。
   - **TCOV 侧「整条覆盖项漏写对应表行（根本没在表中出现）」**：`check_docs.py` 第 693–694 行 `set(tcovs) - listed` 报 `TCOV-n 没进对应表`；反向表里有清单外的 `TCOV` 报 `对应表里的 TCOV-n 在覆盖项清单里找不到`（第 695–696 行）。单测第 327–328 行验证。
   - **口径上的一个小注意**：完成准则低于 100% 时模板允许「挑子集放弃低风险覆盖项」（`覆盖率与完成准则.md` 第 91–93 行），而 `check_docs.py` 实现上是**任何非「不可行」留空一律报错**（即使「完成准则要求」栏写 80%，留空照样退 1，脚本第 689–692 行报错文案建议「准则更低、或者判为不可行已从分母里剔除的，写『不可行』并说明为什么」）。也就是说脚本把「准则 <100% 主动放弃的项」与「不可行剔除项」在写法上都归并到了填「不可行」这一格处理。这是源码当前真实行为，如实记录。

3. **「对应表行数与某 TC 数量声明一致」—— 拆开看：对应表与覆盖项数的一致性大部分属栏 A，但「同 TCOV 重复行导致行数不符」是栏 B 小缺口；与某 TC 散文声明的数量比对属栏 B 窄句式或栏 C**
   - 现有脚本已查（栏 A）：覆盖项清单表的行数 == 去重后 TCOV 编号数（`check_docs.py` 第 574–576 行）、用例表行数 == 去重后 TC 编号数（第 625–627 行）、对应表里每个 TCOV 都在清单内且清单每个 TCOV 都 `listed`（第 693–696 行）、对应表无留空（除不可行）且无孤儿 TC；覆盖率自检表里的 `T` == 该行展开覆盖项编号条数、`N` == 对应表中这些编号含 `TC-\d+` 的条数（`check_coverage` 第 952–976 行）。
   - **精确缺口（栏 B）**：对应表若把同一个 `TCOV-1` 写了两行（都填了合法 TC 号），同时其余 TCOV 也各有一行——`listed` 是 Python `set`（第 655 行），`listed.add(n)` 对重复号幂等，所以 `set(tcovs) == listed` 照样成立、`empty` 为空、`orphan` 为空，第 700–701 行会打印 `[通过] 对应表 N 行：覆盖项一个不多一个不少、没有留空、没有孤儿用例`（`%d` 用真实 `len(body)`，可能比 TCOV 数大 1，但文案照打「一个不多一个不少」并**退 0**！）。核对「对应表数据行数 == 覆盖项清单条数」或「`len(listed) == len(body)`（每行 TCOV 不重复）」是纯计数比较，属栏 B（改 `check_case` 几行即可）。
   - 「与某 TC 数量声明一致」中若指散文里声明的「这条 TC 对应 X 条覆盖项」：模板规定用例的可追溯性「不单独设栏目——由对应表承接」（`文档模板.md` 第 115 行），TC 条目上没有结构化「对应 TCOV 数」栏可比，只有散文句子里的声明能靠特定句式正则提取数字后与对应表中该 `TC-n` 出现的行数（纯计数）比对——窄句式提取比对属栏 B；从自由句子里判「哪个数字是在说覆盖项数量」以及「这条 TC 本来应该覆盖几条 TCOV 才够」属栏 C。

4. **为什么「对应表说这条 TC 能判这条 TCOV，实际上 TC 预期判不了 TCOV」必须模型判断（栏 C）？机械预筛能帮什么？**
   - 源码根本不去比内容：`check_docs.py` 处理对应表时只读 `row[head.index("覆盖项编号")]`、`row[head.index("覆盖项描述")]` 的非空性、`row[head.index("覆盖它的用例编号")]` 里的 `TC-(\d+)` 数字（第 657–686 行），**从不根据 `TC-x` 去 `case_tables` 里把那条 TC 的 `输入`、`预期结果` 取出来与 TCOV 的 `描述` 对照**。所以现有脚本对这一项是 0 语义覆盖（连候选关联文本都不组装）。
   - 必须模型判断的原因：判断「TC 的预期能不能判这条覆盖项」是典型的测试充分性语义推理——例如 TCOV 描述是「当输入路径为空字符串且配置文件缺失时，优先返回配置错误 `CONFIG_MISSING`」，对应 TC 的输入若只写了空路径没摆「配置缺失」前置、或者预期结果只断言了退出码 2 没断言 `code` 是 `CONFIG_MISSING`（那样改成 `FILE_TYPE` 也会过），这条 TC 就判不了这条 TCOV。这需要理解 TCOV 的前置/触发条件、TC 输入是否真正构造了该条件、预期断言是否唯一锁定该行为——三者都要读自然语言与领域规则。
   - **机械预筛能做的缩小（栏 B 预筛）**：
     - 生成反向索引「TC → 覆盖它的全部 TCOV（含编号与描述）」和「TCOV → 覆盖它的全部 TC（含每条 TC 的输入与预期摘要）」对照表，作为子代理复查时的定位索引（省去模型自己在两张表之间来回翻行号）；顺带可机械核对「对应表 `覆盖项描述` 与清单 `描述` 共享的关键错误码/标号是否一致」（不要求逐字相等，因模板第 223 行只要求「一致即可」，实测 xlsx-merge 对应表 `TCOV-218` 写 `公开函数空路径配置有效时 → E_VALIDATION/FILE_TYPE；配置错先返回` 而清单写 `TM-9 类 E29：list_legal_sheets("") ...`，字面值不同但核心码 `E_VALIDATION`/`FILE_TYPE` 共享——对核心码交集为空的行标为候选最稳）。
     - 提取 TCOV `描述` 中的**关键锚点字面量**（错误码样式大写常量如 `E_VALIDATION`/`FILE_TYPE`/`INVALID_ARGS`、`E\d+` 标号、反引号 API 名），与对应 `TC` 的 `预期结果` 文本做集合交集，标出「TCOV 提到的关键码在对应 TC 的预期结果里一个都没出现」的行作为弱覆盖候选（纯字符串集合交集运算）。误报边界：TC 预期若写「错误码与配置错一致」这类引用式描述也会不含字面码，仍需模型判断——所以它只是优先级排序信号，适合做预筛表而非硬规则。

---

### 4.4 「测试模型」↔ `TCOV` 对应（TM 等价类 E1～E31 与 TCOV-190～220 是否错位）

实测 prompt 出处：样本 3 第 1851 行「TM-8 场景 21～28 与 TCOV-182～189、TC 的对应是否一致；TM-9 E1～E31 与 TCOV-190～220 的一一对应是否错位（给出你核对出的映射偏移如果有）」。

- **模板层面有没有可追溯字段能机械关联到 TCOV？——模型内部元素层没有固定结构字段，只有覆盖项侧的「可追溯性」栏半自由字段**
  - TM 文档固定六栏（`文档模板.md` 第 81–91 行）：`唯一标识符`、`英文名`、`目标`、`风险等级`、`测试策略摘要`、`测试模型`。其中 `测试模型` 栏（第 89 行）原文：「把模型本体展示出来。**可用自然语言、形式化语言、表格、图形或其他适当格式**，也可直接引用已有的工作产品（例如源代码）。用哪种表示法取决于所需的测试覆盖率；模型的具体形态由选定的技术反推」。因此 TM 内部的等价类、场景、规则用什么编号、写在表格哪一列还是散文列表里，**模板没有统一 schema**。唯一的内部编号约定只针对判定表：第 90 行要求「判定表当模型时，表头只写『规则 N』，表后清单一个编号一行」——这只覆盖判定表一门技术，不覆盖等价类的 `E1` 或场景的「场景 21」。
  - TCOV 侧指向 TM 的固定栏是覆盖项清单的 `可追溯性`（`文档模板.md` 第 105 行）：「写这条覆盖项出自哪个模型——**至少填模型编号，必要时写到模型里的哪个元素**（哪条状态、哪条转换、哪条规则、哪个类别）」。注意两点：① 模板**强制要求的下限只是模型编号 `TM-n`**，「写到模型里的哪个元素」写的是「必要时」而非「必填」；② 元素编号写法（`TM-9 类 E29` 还是 `E29` 还是散文描述）没有规定格式。
  - 现有 `check_docs.py` 对这一栏的检查（第 584–592 行，栏 A）：只查 ① 非空；② 格内 `re.findall(r"TM-(\d+)", trace)` 找出的每个 `TM-n` 在模型文档 `tms` 里有定义。**连「格内有没有写出任何 `TM-n`」都不查**（填「等价类 E29」不含 `TM` 字样也全过，本次实测隔离验证 `rc=0` 证实）；更不解析后面的 `E29` 元素号与 TM 表核对。「必须含至少一个 `TM-` 编号」这一最小补强属栏 B（B12）。
- **实测 xlsx-merge 的真实写法**（一手核对，说明为什么实测要靠子代理对）：
  - `Test Model Specification.md` 第 346–378 行 TM-9 的模型表是两列表，表头 `| 处理环节 | 等价类 |`；左格形如 `输入处理：位置参数（E1）`，右格形如 `有效类 E1：命令行恰好 1 个位置参数，为一份 .xlsx 文件的路径...`——`E` 编号同时出现在两格的自然语言文字里。
  - `Test Case Specification.md` 覆盖项清单里（第 228–230 行），TCOV 的 `描述` 格写 `TM-9 类 E29：...`，`可追溯性` 格写 `TM-9 类 E29`；末尾对应表（第 686–688 行）再给出 `TCOV-218 → TC-224` 等映射。「`E` 编号 ↔ `TCOV` 编号」之间没有任何外键式字段或偏移声明。
- **归属结论**：
  - 「E29 描述的等价类与 TCOV-218 描述的覆盖项是不是同一件事、TC-224 的输入和预期能不能覆盖 E29」必须模型读两边语义判断——**栏 C**。错位的本质是「`TCOV-k` 的文字描述的其实是 `E(k-1)` 的输入特征」：只有把 `E` 的自然语言定义和 `TCOV` 的自然语言描述放在一起比对输入条件与预期类别才能看出来，两个编号数字本身永远不会自相矛盾。
  - **机械预筛（栏 B）能把对号与偏移计算工作大幅机械化，让模型只做语义确认**：
    1. 用正则从 TM-9 模型表每行提取 `E(\d+)`（同行多处取同一号并去重），按出现顺序得 `[(E号, TM表行号, 左格文本, 右格文本)]`；
    2. 从 TCOV 清单里筛出 `可追溯性` 或 `描述` 含 `TM-9` 的 TCOV 行，提取各自的 `E(\d+)` 号，列出 `(TCOV号, 可追溯性E号, 描述E号)`；
    3. 纯机械算出并打印四样事实表：① **映射与偏移表**：`E号 → [对应哪些 TCOV号]`，若每个 E 恰好对应一个 TCOV，列出 `TCOV号 - E号` 的差值序列（差值突变处就是映射偏移候选点！例如某处差值从 189 变成 190，直接把突变点标出来——这正好能机械算出样本 3 要的「映射偏移如果有」中的数字偏移）；② **内部不一致候选**：同一 TCOV 行 `描述` 里的 E 号 != `可追溯性` 里的 E 号（纯整数不等即报候选，零误报）；③ **覆盖缺口与多对一提示**：1..31 中没有任何 TCOV 指向的 E 号、或同一个 E 被多条 TCOV 追溯的列表（提示不作错）；④ 把每条 TCOV 对应的 `TC` 列表也并上这张对齐表。
  - 经过这四步机械预筛，模型拿到的是按 E 号对齐好的「E 定义原文 ↔ TCOV 描述原文 ↔ TC 列表」并排表，外加预先算好的数字偏移突变点；它只需逐行扫并排文本判「描述说的是不是同一个类」——把最易错的「手工对号算偏移」机械工作拿掉了，留下的正是只能人/模型做的语义确认部分。前提是模型文本里确实带 `E\d+` 这类标号（实测 xlsx-merge 带了，但模板未强制所有模型都带，未带标号的模型只能由模型直接读模型表与 TCOV 清单对）。

---

### 4.5 `Decision Basis.md`（DEC 条目）文本中的数量、清单、顺序、编号引用与实际一致性

实测出处：样本 2 prompt 第 1800 行「DEC-49 至 DEC-54 引用的编号与描述与实际一致」「旧规程『与其余十六条规程无依赖』的措辞、总数 206/17/91/7 等数字各处一致」；样本 3 prompt 第 1853 行「DEC-56～DEC-69 里写的数量、清单、顺序与六份文档实际是否一致（例如 DEC-61 说公开函数单列四类、DEC-63 说无效一对一有效最小化 20 条、DEC-65 顺序描述、DEC-64 的判据口径描述与 TC 栏位内容）」。同时实测目录中这些 DEC 条目的真实文本已核对（`C:\Study\work\evals\xlsx-merge\test-case-design\Decision Basis.md` 第 78、80–82 行）。

DEC 表格结构（`文档模板.md` 第 236 行，`DEC_COLS` 见 `check_docs.py` 第 99 行）：`| 唯一标识符 | 在哪一步 | 决定 | 考虑过的其他做法 | 依据 | 依据的来源 |`。其中装承诺数量与顺序的「决定」栏是**一句话散文**（第 241 行「定了什么。一句话说清，不翻别的文档也读得懂」），没有结构化字段；`check_docs.py` 对 DEC 表只查「表头列齐、不多栏、每行六格非空、行数 == 去重 DEC 编号数、两块归属与编号连号」（第 1217–1236、1174–1206 行），**从不解析「决定」栏正文里的任何数字、清单或编号引用**。

下面按「固定程度」把计数与引用句分成五档，逐档标明归属：

#### 第一档：固定位置固定格式的表格数字（栏 A 已覆盖）

- 覆盖率自检表里的 `覆盖项总数 T`（必须等于该行 `覆盖项编号` 栏展开的编号个数）、`已被用例覆盖 N`（必须 <= T 且等于这些编号在对应表里「覆盖它的用例编号」格含 `TC-\d+` 的条数）、`覆盖率 N÷T` 栏（必须写成 `N÷T＝百分比` 且算式数值正确）——`check_docs.py` `check_coverage` 第 922–976 行，属栏 A。
- 覆盖项清单表、用例表、DATA 表、ENV 表、DEC 表各自的「数据行数 == 去重定义编号数」（`check_docs.py` 第 574–576、625–627、1145–1146、1233–1234 行），属栏 A（它们防的是表内多行同号/首格不规范，上文已注明各自边界）。
- 「各批落到哪」表列出的 `TP` 集合 == 定义 TP 集合（第 864–873 行），属栏 A。

#### 第二档：位置固定、锚定句式规整的计数句（栏 B 可脚本比对，当前未覆盖）

- **六份文档「开头总起段」的计数句**：`check_docs.py` 现成的 `sections(text)` 函数（第 1161–1171 行）把第一个 `##` 标题之前的文本单独返回为键 `None` 的段（`parts[0]`）。也就是说**「文件开头说明段」在源码里已经是现成的结构化切片**。
  - 实测三份文件的开头句（均在各自第一个 `##` 标题前）：
    - `Test Procedure Specification.md` 第 3 行：`本文件把 226 条测试用例编排成 18 条测试规程。`（`C:\Study\work\evals\xlsx-merge\test-case-design\Test Procedure Specification.md` 第 3 行）；
    - `Test Data Requirements.md` 第 3 行：`本文件列出执行测试规程所需的 95 条数据项（...）`（第 3 行）；
    - `Test Model Specification.md` 第 3 行：`本文件记录本次测评的 9 个测试模型：2 张判定表（...）、2 份场景清单（...）、5 份等价类清单（...）`（第 3 行）。
  - 纯机械做法：只在开头段里用「数字 + 量词 + **固定术语全称**」正则（如 `(\d+)\s*条测试用例`、`(\d+)\s*条测试规程`、`(\d+)\s*条数据项`、`(\d+)\s*条测试覆盖项`、`(\d+)\s*个测试模型`，必要时先做中文数字转整数）提取声明值，与实际去重定义数 `len(tcs)`、`len(tps)`、`len(data_nums)`、`len(env_nums)`、`len(tcovs)`、`len(tms)` 做整数相等比对。**限定开头段 + 完整术语全称**两个锚点后，不会误抓后文数字或 `DATA-44` 编号里的数字。
  - 为什么不是 100% 无条件硬检查（缺口成因）：`文档模板.md` 第三至七节**没有要求**每份文档开头必须写这种计数句，句式是实测中模型自发写成的惯例。所以若并入 `check_docs.py`，适合做成「**命中锚定术语计数片段才校验，不等则报错；未命中不报错**」的窄规则（未命中就退化为漏查但不误报）；若做成「没写计数句或句式不含该正则就报错」则超出模板硬契约、需先改模板。开头段里分项小计数（如 `2 张判定表、5 份等价类清单` 对应各模型类型数量）因为「哪几个模型算判定表/等价类清单」要按模型类型归类（模型「测试策略摘要」或标题里写了技术名才可提取，部分可正则、部分靠归类语义），分项计数属部分栏 B（有固定类型关键词时）部分栏 C。

#### 第三档：DEC 条目里嵌在自然语言句子中、带明显局部锚点的数量与区间（只能部分正则提取；命中后的比对是栏 B，提取覆盖与指代认定是栏 C）

以实测三条 DEC 原句说明（`Decision Basis.md` 第 78、80、82 行）：

1. **区间跨度与声称条数自洽**（栏 B，纯整数算术）：
   - DEC-63 写 `共 20 条用例 TC-207 至 TC-226`：正则 `(\d+)\s*条(?:测试)?用例\s*TC-(\d+)\s*至\s*TC-(\d+)` 提取 `(20, 207, 226)`，验证 `226 - 207 + 1 == 20`——纯整数比较。
   - 同句还写 `只新增 4 条专用样本 DATA-93 至 DATA-96`：`(\d+)\s*条[^，。；\n]*?DATA-(\d+)\s*至\s*DATA-(\d+)` 提取 `(4, 93, 96)`，验证 `96 - 93 + 1 == 4`。
   - 若再进一步核对「`Test Case Specification.md` 里编号在 `207..226` 的 TC 是否恰好有 20 条且连续无洞」，也是纯集合/计数运算（查定义编号集合在区间内的计数与展开区间是否相等）。这比「跟全文档 TC 总数比」准确得多——**因为 DEC 里的 20 说的是本轮新增区间，全文档总数是 226，拿 20 去比 226 会误报**。这正是自然语言计数核对最容易踩的坑：脱离紧邻区间单抓数字去比总数必错。
2. **清单序列与 TP 顺序比对**（提取区间展开后比对属栏 B；认定哪段是正式承诺属栏 C）：
   - DEC-65 写 `新增一条规程 TP-18（英文名 sheets_cli_and_public_function，含 TC-207 至 TC-226 共 20 条）……规程内顺序为：成功名单与过滤主路径（TC-207 至 TC-209）→ 特殊表与空结果（TC-210、TC-211）→ ……`。
   - 可以纯机械做：先在 `决定` 栏里定位锚点词 `顺序为[：:]` 之后的子串，用正则把 `TC-(\d+)\s*至\s*TC-(\d+)` 展开成整数区间、把单个 `TC-(\d+)` 作为单元素，按出现顺序拼成序列 `seq_dec`（跳过区间端点重复计入——必须先匹配区间再匹配剩余单号，不能裸 `findall("TC-\d+")`，否则 `TC-207 至 TC-209` 只会提出 `[207, 209]` 漏掉中间的 208！），与对应 `TP-18` 的 `order` 列表（`proc_cases` 提取的 `order_field` TC 序列）做 `seq_dec == seq_tp` 或 `Counter` 多重集比对，输出错位位置。这一整段在命中「顺序为：」锚点后都是纯列表运算（栏 B）。
   - 局限（为什么整体仍需模型兜底）：`文档模板.md` 第 241 行没要求写「顺序为：」固定引导词；有的 DEC 可能写「先跑 A 再跑 B」「按 X→Y 的顺序」，还有的顺序承诺写在「考虑过的其他做法」栏做反面说明——栏位 `决定` vs `考虑过的其他做法` 虽然分开了，但「决定」栏散文内部结构不固定，正则提取不到正确片段时需模型补查。
3. **概念分类计数（如「DEC-61 说公开函数单列四类」）—— 栏 C，机械只能给候选行计数提示**：
   - DEC-61 原句（`Decision Basis.md` 第 78 行）：`公开函数单列成功、失败、空路径、与命令行同口径四类`——它甚至直接把四类的名字写在了句子里！这类句子的核对要分两步：① 机械可以提取顿号分隔的四个名词短语（`成功`、`失败`、`空路径`、`与命令行同口径`），验证它自称「四类」而后缀清单确实列了 4 项（顿号分割计数是栏 B，纯字符串切分计数！）；② 但要核对「`TM-9` 的等价类里是不是恰好有这 4 类归在公开函数名下、且没漏第 5 类或多算」，就必须读 `TM-9` 表里 `E27`～`E30`（或相关行）的语义定义看它们各自是不是公开函数类、分不分得进这四桶——`TM-9` 表里并没有一个叫「公开函数组」的字段列，分类归属只在自然语言描述里。这一步是语义归类，**栏 C**。
   - 机械预筛可做的辅助：统计 `TM-9` 模型表中含「公开函数」关键词的行有哪些，列出 `(E号, 该行文本)` 供模型对照（纯关键词过滤），但不把「含公开函数三字的行数 == 4」当判据（因为有的公开函数等价类行可能写「函数调用」而不写「公开函数」全称）。

#### 第四档：DEC 中的编号引用 —— 存在性属栏 B（只改 `numbering.json` 即可），引用内容相符属栏 C

- **引用编号是否存在（栏 B，只改配置）**：DEC 正文常写「无效类一对一（DEC-8）」「沿用 DEC-7」「DATA-92 的 chartsheet」（实测 DEC-63 `Decision Basis.md` 第 80 行里同时引了 `DEC-8`、`DEC-7`、`DATA-88`、`DATA-89`、`DATA-90`、`DATA-92` 等）。这些引用的编号是否都有定义处，只需在 `numbering.json` 里给 `DEC-`、`TC-`、`TP-`、`TM-`、`TCOV-`、`DATA-`、`ENV-` 各系列的 `checks.dangling_documents` 数组都加上 `"Decision Basis.md"`（或按需加进哪些系列查哪些），`numbering.py check` 现有的 `scan_references`（第 570–578 行）与 `check_series`（第 646–653 行）就会自动报出「引用了没有定义处的 XX-n」——**完全不用改 Python 代码**。
  - 当前默认配置没给任何系列配 `Decision Basis.md` 的 `dangling_documents`（`numbering.json` 第 13、22、31、35、54、66、76 行），所以本次实测在 DEC「决定」栏写 `DEC-999`（若补配 DEC 自身才查）、`DATA-999`、`TC-999` 等全部 `rc=0` 放过（`TC-999` 实测证实退 0，其它同理）。这正是实测 prompt 要求子代理去核「DEC 引用的编号与实际一致」的原因——其中「号存不存在」这一半本来只改配置就能让脚本代劳。
  - 补配 `dangling_documents` 的副作用要如实交代：它对该文档**全文**扫子串，若 DEC 散文里举例写「比如不能写 `TC-999` 这种号」也会被判悬空报错；且 `numbering.json` 加文件后要求这些文件都存在（六份齐全时自然满足）。
- **引用编号指的内容与 DEC 描述是否相符（栏 C）**：例如 DEC-63 写「无效类一对一（DEC-8）」，即使 `DEC-8` 确实存在，DEC-8 的「决定」栏写的内容是不是真的是「无效类一对一」规则、DEC-63 有没有记错条目号，需要读出 `DEC-8` 那一行的「决定」文本与 DEC-63 的描述做语义对照。脚本能做的预筛只是把 DEC-63 引用的所有 `DEC-n` 号对应的「决定」栏原文摘录成一张对照附表给模型，省得模型来回翻行——这是纯检索摘录（栏 B 预筛），相符判断留给模型（栏 C）。
- 同理「旧规程『与其余十六条规程无依赖』措辞、总数 206/17/91/7 等数字各处一致」（样本 2 第 1800 行）：
  - 「十六条」是中文数字嵌在散文 `与其余十七条规程无依赖` 里（实测 xlsx-merge `Test Procedure Specification.md` 第 17 行写的是 `与其余十七条规程无依赖`——因为当时已有 18 条 TP，18 - 1 = 17，原文已同步改成十七，说明这类句子每加一条 TP 就要全篇跟着改，改漏一处就出现十六条/十七条不一致！）。「无依赖」的条数在数值上恒等于「定义 TP 总数 - 1」（无依赖意为除了自己以外其余全部 TP），这是一个**确定的算术关系**——但前提是该 TP 真的跟其余所有 TP 都无依赖（语义判断），且句子是「与其余<中文数词>条规程无依赖」固定句式。脚本若只做窄句式正则 `与其余([一二三四五六七八九十百零\d]+)条规程无依赖` 提数并算 `n == len(tps) - 1`，是栏 B 窄口径机械检查（能把所有漏改的「十六条」一次性全抓出来！）；至于「它跟某条 TP 之间是否真的无依赖（有没有漏写依赖）」则是栏 C（要读「启动」/「与其他规程的关系」语义）。
  - 「总数 206/17/91/7」散写在不同句子里时，若能锁定各自固定搭配术语（`206 条用例`、`17 条规程`、`91 条数据项` 等锚定量词短语）则属栏 B 第二档窄正则；不带单位锚点裸写四个数则只能部分正则提取交模型对。

#### 附：主流程第 6 步覆盖率自检中「T 的算式核对」与「完成准则要求」的边界（对应 `TCD_SKILL.md` 第 113 行）

主流程第 113 行写「T 要先拿这门技术的算式核一遍……算出来多少条，清单里就该有多少条」。这一半现有脚本明确不管：

- `check_docs.py` 在 `check_coverage` docstring（第 880–883 行）原样写明：「核的是机械项——T 等于那一栏列出来的条数、N 等于这些编号在对应表里非空的条数、覆盖率栏的算式算得对、引的编号都有定义处。**T 该是几（那要拿各技术的算式核模型，模型是自由格式）、完成准则要求抄得对不对（那是散文），脚本核不了**」。
- 结合 `覆盖率与完成准则.md` 第一节（第 7–31 行）、第二节分母速查与 T 算式表（第 37–60 行）、第四节（第 83–95 行）与 `文档模板.md` 第 121–135 行看：
  - **栏 A 已覆盖**：表内 T == `覆盖项编号` 栏展开个数、N == 对应表含 `TC-\d+` 条数、覆盖率百分数值算对（`round(N*100/T, 1)`）、格式 `N÷T＝xx.x%`（全角符号）。
  - **栏 C（必须模型）**：从自由格式的模型本体（状态图、参数表、判定表、场景清单）按该技术的算式口径算出「应识别条数」——如组合测试各参数取值数连乘/两两组合数之和、基本选择 `(取值数-1)之和+1`（`覆盖率与完成准则.md` 第 56 行）、状态转移 `状态数×输入数` 或 `N+1` 步有效路径数（第 58 行）、分类树各类别叶子数连乘（第 54 行）。参数取值数、有效路径集合的识别依赖理解模型结构与技术定义（哪些组合不可行、哪些转移无效），不能纯靠数 Markdown 行数。T 该剔除哪些不可行项（第 19–25 行）也要看「能否证明无法被执行或无法被用例覆盖」——栏 C。
  - **栏 B（纯算术/数值比对，但输入数字需先由模型确认）**：一旦各参数取值数或输入数已经由模型（或规整参数表机械提取）给出为具体整数，公式本身的乘加、`N÷T` 与「完成准则要求」百分数的大小比较 `C >= 要求` 都是纯算术（栏 B）；「完成准则要求」栏（模板第 135 行要求照「测试策略摘要」抄）若该格与摘要中对应技术的百分数都按 `(\d+)%` 提取，数值相等比对是栏 B 窄正则，但从自然语言摘要中确认「哪个百分数属于哪门技术」在散文混写时需模型确认。当前脚本对「完成准则要求」栏**只查非空**（第 918 行六栏全非空检查），不查它写的百分数与模型策略摘要是否一致、不查 C 是否达到它。

---

### 4.6 预期结果事实正确性（退出码、stdout message 原文、返回类型 `list`/`tuple`、错误优先级顺序）

实测出处：样本 1 prompt 第 1763 行（冲突条数、message 原文、字段、退出码、输出工作表顺序、表名大小写等）；样本 2 第 1799 行（错误码、message 模板、退出码、正则、默认值、优先级顺序、行为规则与测试依据及 `stage-design-3.1.md` 一致）；样本 3 第 1848 行（`list_legal_sheets("")` 在配置有效/缺失时的返回对照 `_load_ignore_patterns` 与 `_check_file_types` 顺序；`errors` 是 `list` 还是 `tuple` 要打开 `xlsx_merge_validate.py` 看 `SheetListResult` 定义与构造方式；`FILE_TYPE`/`FILE_READ_ERROR`/`INVALID_ARGS` 的 message 实际值；`--key "订单=编号" <path>` 传给 1 位置参数入口报什么；`PYTHONIOENCODING=cp1252` 下源码怎么写 stdout 会不会 `_emit_json` 捕获异常静默导致 stdout 为空——引用行号均在 `prompts-and-rules.md` 第 1763、1799、1848 行）。

- **归属：栏 C（必须模型读测试依据、源码与配置语义判断），现有脚本 0 覆盖**。
  - 现有脚本对 `预期结果` 栏只做非空检查与禁用词子串检查（`check_docs.py` 第 616–621、1252–1262 行）。它既不读被测源码，也不读用户的测试依据（README、requirements、stage-design），更不会执行被测函数。
- **为什么必须模型读依据与源码语义，而不能简单靠运行脚本代劳**：
  1. **依据与实现可能不一致，测试设计以依据为判据准绳**：`文档模板.md` 第 118 行明写「逐条问一遍『依据里哪一句要求了这一条』。答不出来的不能当判据写——依据没说不许的，被测那边做了不算没做到」。如果只跑被测代码拿当前输出当预期，实现里的 bug 会被直接洗成预期值（oracle 循环论证）。只有模型对照 `requirements.md`/`stage-design-3.1.md`/`README.md` 的承诺，判断源码当前行为是符合契约还是有偏差，才能决定预期写契约值还是标记实现偏差。
  2. **控制流顺序与分支短路要逐行推**：如「`list_legal_sheets("")` 在配置缺失时先返回什么」取决于函数体里 `_load_ignore_patterns` 与参数非空校验 `_check_file_types`/参数检查的调用先后顺序和提前 return 分支；`--key "订单=编号" <path>` 报什么取决于 `argparse` 或手写 `argv` 解析器对选项和位置参数的识别分支顺序——这些是程序语义执行推理，正则匹配字符串判断不了。
  3. **类型与运行时副作用要看构造点而非只看声明**：`errors` 是 `list` 还是 `tuple` 取决于 `SheetListResult(...)` 构造调用处实际传的字面量类型（`[]` vs `()`、`list(...)` vs `tuple(...)`）与 dataclass 字段，只看注解可能被骗（Python 运行时不强制注解）。`PYTHONIOENCODING=cp1252` 下 stdout 会不会为空取决于 `_emit_json` 内部 `sys.stdout.write` 是否包在 `try/except UnicodeEncodeError` 里、编码用了什么参数——必须读相关函数实现（实测 prompt 还专门提醒参照既有 `xlsx_merge.py`/`xlsx_merge_check.py` 和 TC-73 预期的惯例，跨文件对照更需模型理解）。
  4. **样本构造能否成立依赖第三方库行为**：如 `DATA-95` 注入公式、合并、图片后 `openpyxl.load_workbook(..., data_only=..., keep_links=...)` 会不会加载失败，取决于被测调用 `load_workbook` 时传的参数（样本 3 第 1850 行明确要求对照 `_load_workbooks` 源码看 `data_only`/`keep_links`），属源码+库行为语义判断。
- **脚本能否做「测试依据固定字符串常量是否原样出现在预期结果里」这类有限字面值核对？—— 能，作为纯机械预筛很有价值（栏 B），但不能替代语义核对**

  可以落地的三种纯字符串/集合核对（均只读源码与文档文本，**不执行被测程序、不产生任何文件**，符合复查只读红线）：

  1. **正向存在性预筛（预期字面量 → 依据/源码文本子串查找）**：提取每条 TC `预期结果` 栏里反引号 `` `...` `` 或引号包住的字面串（长度 >= 2 且非纯数字/路径），在给定的测试依据与源码文件文本合集里做 `literal in text` 子串搜索，输出 `{TC号, 字面串, 在哪些依据文件出现(次数), 是否完全没出现}`。「完全没在任何依据文件里出现过」的固定码值/固定 message 字面量被排到候选最前面交模型核对。纯字符串 `in` 运算，不需要语义。
  2. **标识符/错误码常量集合核对（针对拼错常量名，误报率低）**：从依据源码文本（如 `xlsx_merge_validate.py`）用正则提取所有字符串字面量内容（`"..."`/`'...'` 内的文本）以及全大写常量赋值名，构成集合 `KNOWN_LITERALS`；再从 `预期结果` 里用正则提取所有匹配 `[A-Z][A-Z0-9_]{2,}` 的全大写标识符（如 `FILE_TYPE`、`FILE_READ_ERROR`、`INVALID_ARGS`、`E_VALIDATION`），检查它是否在 `KNOWN_LITERALS` 里。不在集合里的（如手误写成 `FILE_READ_ERRO`、`INVALID_ARG` 少个 S）在集合运算上**确定是依据/源码文本里没有的字面量**——脚本可精确报出「TC-n 预期写的 `XXX` 在依据源码字面量中不存在，相近的有 `YYY`（可用编辑距离 `difflib` 纯机械算出最接近的 3 个候选）」。`difflib.get_close_matches` 也是标准库纯字符串算法！
  3. **退出码数值候选核对**：从预期结果里用 `退出码[为是]?\s*(\d+)` 或 `exit code\s*(\d+)` 提取声明的退出码整数 `X`，与依据文档「退出码」小节列出的合法退出码集合（如正则提取该小节内所有整数 `{0, 1, 2}`，或源码里 `sys.exit(...)`/`return` 字面量集合）比对——若 `X` 不在合法码集合里（如工具契约只有 0/2，预期却写退出码 1），纯整数成员判断就能抓为候选。

  **这类有限字面值核对的四个局限（为什么仍不能当最终判决）**：
  - **出现在依据里 ≠ 在这个分支该出现**：源码文本里 `"FILE_TYPE"` 和 `"INVALID_ARGS"` 都存在，但 `X` 场景源码走的是 B 分支返回 `INVALID_ARGS`，预期错写成 A 分支的 `FILE_TYPE` 时，集合核对照样判它「在依据中存在」而放过。判「该走哪个分支」必须读控制流（栏 C）。
  - **在依据里没出现 ≠ 预期写错（误报源）**：预期里的字面量常是**用例具体输入数据的值**（如表名 `订单`、sheet 名 `汇总`、测试自建字符串 `abc`、拼好的 JSON 示例片段）或把多个来源拼起来的模板实例（依据写模板 `读取文件 {path} 失败`，预期写具体实例 `读取文件 C:/tmp/a.xlsx 失败`，整串 `in` 查找会失败但意思完全对）。所以必须靠模式（如全大写常量样式、或显式声明「message 应为」后跟的短句）收窄对象，且结果只作候选交模型判，不直接 `rep.err`。
  - **数字心算/派生值核对是另一回事**：`文档模板.md` 第 118 行写「写下的数要算过，不靠心算——这一栏里每一个具体数值（token 数、字符数、字节数）都拿一段真跑得起来的代码，从实际摆出去的那份输入上算出来再抄」。检查「预期写的字符数/字节数对不对」需要在真实输入文本上运行 Python `len(s)` / `len(s.encode("utf-8"))`——**计算长度是纯机械可脚本化的（栏 B）**，前提是脚本能先机械确定「实际摆出去的那份输入文本到底是哪一段」（`输入` 栏引用 `DATA-n` 时去 DATA 描述/表下正文找原文，若 DATA 描述写「一段文本」而未写死字节内容、或文字散在散文里需人工界定起止，则取哪段原文需要模型确认；一旦原文文本 `s` 确定，`len()` 与 `len(encode('utf-8'))` 与预期数字比对就是 100% 精确的机械算术）。这个边界值得写清：算长度本身零语义，难在「自动对准被量的原文段」。
  - **「与 TC 栏位内容是否一致」（如 DEC-64 描述的判据口径与 TC 预期是否一致，样本 3 第 1853 行）**：同样是跨散文与多行的口径语义比对（例如 DEC-64 说「未知选项与 `--key` 形式只判 `INVALID_ARGS` 与非空 message」，要核对哪些 TC 属于「未知选项与 `--key` 形式」再逐条看它们预期是不是只判了这两样），栏 C。

---

### 4.7 禁用词、非 BMP、U+FE0F、特定字样、`英文名` 格式逐项对照

实测出处：样本 3 prompt 第 1811 行（「不要用 emoji 等非 BMP 字符」）与第 1854 行（「本轮新增文字是否出现 `WSL2`、`Docker`、`本机 Windows`、`references/`、`GB/T`、`TD1`～`TD4`、emoji 等非 BMP 字符、或者英文『英文名』不合法（只小写字母数字下划线、小写开头、无编号）」）；样本 2 prompt 第 1800 行（「新条目英文名命名形制与旧条目一致（snake_case、唯一）」）。

以下对照以 `check_docs.py --rules` 实测输出与源码（行号均指 `check_docs.py` 除特别注明外）为准：

| 核对项 | 现有脚本是否查 | 覆盖范围与匹配方式（源码依据） | 归属栏与缺口说明 |
|:---|:---|:---|:---|
| `WSL2` | **查（栏 A）** | `ENV_WORDS` 含它（第 173 行），从 SKILL.md 表左列解析（第 202–225 行）；查除 `Decision Basis.md` 外的五份（`words_for` 第 1247–1248 行），`w in text` 子串命中即 `rep.err`（第 1256、1262 行） | 栏 A（符合模板既定豁免：DEC 记过程照实写环境名不算违规，`文档模板.md`/`TCD_SKILL.md` 第 191 行明写 DEC 豁免）。盲区：区分大小写——写小写 `wsl2` 抓不到（见 B-词 1） |
| `Docker` | **查（栏 A）** | 同上，五份查（DEC 豁免） | 栏 A；小写 `docker` / 大写 `DOCKER` 抓不到（大小写不敏感补查属栏 B） |
| `本机 Windows` | **查（栏 A）** | `scheme_words` 整词收不按斜杠/顿号拆（第 202–207 行注释专门说明拆开会把「本机 Windows」拆成「本机」误伤），五份查（DEC 豁免） | 栏 A；大小写变体（`本机 windows`）抓不到；「本机 Windows 10」因子串含「本机 Windows」会命中（预期内） |
| `references/` | **查（栏 A）** | `LEAKED` 第 140 行，`words_for` 第 1249 行追加到所有词表后——**六份全查，含 `Decision Basis.md`** | 栏 A；区分大小写（`References/` 抓不到） |
| `GB/T` | **查（栏 A）** | `LEAKED` 第 140 行，六份全查含 DEC | 栏 A |
| `TD1`、`TD2`、`TD3`、`TD4` | **查（栏 A）** | `LEAKED` 第 140 行，六份全查含 DEC | 栏 A；两个方向注意：① 子串匹配使 `TD10`、`TD11`、`TD40` 也会命中 `TD1`/`TD4`（误报面）；② 小写 `td1` 抓不到（漏报面）。要整词且大小写不敏感需改正则匹配（栏 B） |
| 其它「容易写成」禁用词 17 个 | **查（栏 A）** | `banned_words()` 第 177–199 行解析 `TCD_SKILL.md`「必须照写的几个词」表右列（第 166–179 行），按 `、`／`/` 拆并排除 `NOT_BANNED` 三词（第 163 行），六份全查含 DEC（`words_for` 第 1245 行） | 栏 A（17 个词清单见 1.1（3）实测输出：测试条件、测试的证据、被测对象、覆盖点、覆盖目标、测试脚本、测试流程、测试用例文档、正确用例、错误用例、逐条方式、最少用例方式、测试完备性准则、测试充分性准则、未定义行为、未指定功能、优先级）。注意：按 `w in text` 六份全文扫，`Decision Basis.md` 里复盘「当时考虑过『优先级』写法但弃用」也会命中报错——这是当前脚本不加语境区分的既定行为 |
| 非 BMP 字符（emoji 等，码点 > `U+FFFF`） | **不查（栏 B 可补）** | 全文无 `ord()` 或 Unicode 码点范围检查；`check_words` 只查上面列出的具体字符串词表（第 1252–1262 行） | 栏 B（现有脚本未覆盖，纯 `ord(ch) > 0xFFFF` 扫描即可 100% 机械判定，无语义）。已隔离实测：往 TC「目标」格放 `U+1F600` 字符，`check_docs.py` 退 0 报 `0 处错误`。可并入 `check_docs.py` 作硬报错（附文件名+行号）或独立脚本 |
| `U+FE0F`（变体选择符） | **不查（栏 B 可补）** | 同上，源码无 `\ufe0f` / `0xFE0F` 检查 | 栏 B（`ord(ch) == 0xFE0F` 纯码点判断，零语义）。已隔离实测：正文格内放 `U+FE0F` 退 0 全过 |
| `英文名` 只含小写字母/数字/下划线、小写开头 | **查（栏 A，但模型/规程有格式跳过盲区）** | `NAME_RE = re.compile(r"[a-z][a-z0-9_]*")` 在 `check_docs.py` 第 150 行（**不在 `numbering.json`**），`check_name` 第 321 行用 `NAME_RE.fullmatch(value)`（等价 `^[a-z][a-z0-9_]*$`），非空第 318 行强制 | 栏 A 已覆盖用例表、覆盖项表、DATA 表、ENV 表的 `英文名` 列（逐行 `check_name_col`/`check_flat` 第 604–607、1154–1158 行）及模型/规程写成 `**英文名**：`（无列表前缀）或 `| 英文名 | ... |` 的情形（第 503–508、1050–1055 行）。`numbering.py names` 对英文名只查非空（`numbering.py` 第 841 行），不查正则。盲区（修复属栏 B）：模型/规程写成 `- **英文名**：` 列表前缀时 `NAME_BOLD`（第 157 行 `^\*\*`）不认、`names` 为空导致 `check_name` 整个跳过——实测 xlsx-merge 9 个模型全部如此写法且全过（B7①②） |
| `英文名` 「无编号」 | **部分查（开头部分栏 A；中段/末尾带编号属栏 B）** | `NAME_IS_ID = re.compile(r"(tm|tcov|tc|tp|data|env|dec)_?\d")` 第 152 行，`check_name` 第 325 行用 `NAME_IS_ID.match(value)`——`re.match` 只从位置 0 起匹配 | 已拦：以 7 个内置前缀加数字起头的值（`tc_11_xxx`、`tcov1_x`、`tp01_foo`、`data1x` 等），单测 `test_check_docs.py` 第 445–447 行验证 `tcov_1_valid_class_a` 报错。<br>未查（栏 B）：① 编号在**中间或末尾**（`merge_tcov_12`、`foo_tc_1`——本次实测改成 `merge_tcov_12` 无任何英文名报错）；② 非 7 内置前缀的编号起头（如项目自定义 `lid_3_xxx`）；③ 模板第 72 行「只写名字本身，不带编号」是否要求比正则更严（比如禁止任何 `_\d+` 结尾数字后缀？注意 `utf8` 合法但 `v2` 合不合法——`[a-z][a-z0-9_]*` 允许结尾数字如 `utf8`、`csv2`，不能把「含数字」当违规，只能禁明确的前缀编号模式，所以「无编号」只能按明确编号模式定义机械边界，定义清楚后就是栏 B） |
| `英文名` 唯一性（跨条目不重名，样本 2 额外要求） | **不查（栏 B）** | `check_name` 只看单值，无跨行 set 查重（第 313–339 行） | 栏 B（按条目类别或全六类建 `name -> [条目号列表]` 字典查长度 > 1 的项，纯字典计数）。注意 `文档模板.md` 第 62–77 行没写「必须唯一」明文，所以并入硬报错前需确认是否升格为模板契约，以及存量 `文档示例.md` 是否重名（`test_example.py` 要求示例零错零提示） |
| 落地方式名字、配置文件名、判据目录名（如具体框架/工具产物路径约定） | **不查（栏 C）** | `TCD_SKILL.md` 第 183 行通用规则「不举具体工具名，也不是机械检查项，靠人看」；`check_docs.py` 第 1331–1332 行打印同句，`words_for` 不含它们（单测 `test_check_docs.py` 第 609–615、622–625 行验证写 `skill-up`、`eval.yaml` 判过） | 栏 C（`SKILL.md` 已定性靠人看；理由见 C12）。机械关键词只宜做很窄的提示，不能替代判断 |

补充一条词表匹配的实现细节（源码级）：`check_words` 第 1256 行写的是 `if w in text:`（Python 原始子串包含），所以 ① 区分大小写；② 不做词边界（英文单词内嵌子串也会命中，例如若某个英文禁用词是 `log` 则 `catalog` 也会中——当前禁用词多为中文或带斜杠/大写专有词，`TD1` 中 `TD10` 是最现实的一个子串误伤）；③ 不跳过代码块或表格注释。若改成「整词正则 + 忽略大小写（仅对英文词）」属栏 B 纯机械改动，但改严/改宽词边界会同时改变误报与漏报方向，需跑 `test_check_docs.py` 的 `LEAKED`/禁用词用例确认。

---

## 五、运行验证记录与安全红线遵守说明

### 5.1 只读运行验证（直接对真实目录运行，运行前已通读两脚本全文确认无任何写盘调用）

所有运行均设置 `PYTHONDONTWRITEBYTECODE=1`（或 `python -B`）防止生成字节码文件：

| 命令（参数摘要） | 实测退出码 | 关键输出与结论 |
|:---|:---|:---|
| `python check_docs.py --rules` | 0 | 打印出完整六块规则（17 个禁用词、3 个环境名五份查、6 个 LEAKED 六份查、栏目与节标题、写死取值、`[a-z][a-z0-9_]*` 与 `CASE_DIR_RE`、退出码说明）。证明 `--rules` 不读产出目录、不写文件 |
| `python check_docs.py C:\Study\shared-skills\evals\test-case-design\test-case-design\` | 0 | 输出 `共 0 处错误，0 处提示。`；有 TP-1/2/3（5/6/5 条）目录名清单与派生逐项对得上的通过行（这三条执行器为子代理/控制器，属评测批） |
| `diff` 比对技能默认 `numbering.json` 与上述产出目录 `numbering.json` | 无差异 | 两文件逐字节一致，证实前文对配置的分析直接适用于该产出目录 |
| `numbering.py overview <root> --config <cfg>` | 0 | 七系列 `max_defined`/`next` 表格（如 `DEC-` 已用到 20 下一个 21），无写盘 |
| `numbering.py issue <root> TC- --count 3 --config <cfg>` | 0 | 仅打印 `TC-17`、`TC-18`、`TC-19` 三行；运行后仓库 `git status` 与磁盘文件无变化，验证「发号不落盘、不占号」 |
| `numbering.py check <root> --config <cfg>` | 0 | 打印 `校验通过：0 个错误，0 个提示` |
| `numbering.py names <root> TP-1 --config <cfg> --json` | 0 | 输出 JSON `procedures` 列表，`TP-1` 对应 `tp01-01-TC-1-from_scratch_trigger_six_docs` 等 5 个名字（注意 `TC-6` 位次是 `03` 而非按 TC 号排序，证明位次照 `order_field` 栏顺序数） |
| `numbering.py reconcile <root> --landing-status not-yet --config <cfg> --json` | 3 | 输出 `{"ok": false, "not_landed": true, "errors": [...]}`，验证 `not-yet` 退 3 |
| `python check_docs.py C:\Study\work\evals\xlsx-merge\test-case-design`（实测 xlsx-merge 三轮产出所在目录） | 0 | 输出 `0 处错误，0 处提示`；模型 9 个、TCOV 220 个、TC 226 个、TP 18 个、DATA 95 个、ENV 7 个；**没有任何一条「目录名清单」检查行**（18 行批次全为脚本批被跳过）；模型英文名全为 `- **英文名**：` 列表写法也未被核（见 1.1 漏洞三） |

### 5.2 受控改坏副本验证（全部在 `C:/Study/work/.tmp/research-06-script/` 下，验证后已整目录删除）

为隔离干扰项，把六份基准文档复制到临时目录只改指定单元格（或临时回填 `names` 派生目录名以隔离目标检查项）后运行：

| 验证场景（改动点已隔离） | 实测结果 | 证明的源码结论 |
|:---|:---|:---|
| 把 `TC-11` 从 TP-1 的「有序执行测试用例」栏删掉，写进 TP-1 的「启动」栏，并用 `names` 新派生结果同步回填「各批落到哪」TP-1 行目录名 | `rc=0`，打印 `全部 16 条用例都被规程排到了`、`共 0 处错误，0 处提示。` | `check_docs.py` 第 1076 行把 `proc_cases` 的 `mentioned`（TP 块全文提到的 TC）当 `scheduled` 用（第 1105、1109 行）——**TC 没排进任何 `order_field` 栏、只在启动栏提一句也会判「全部排到」**，属栏 B 漏检 |
| 在 `Decision Basis.md` 的「决定」格写 `DATA-999、ENV-999、TP-999、TM-999、TCOV-999` | `rc=0`，无报错行 | `dangling_documents` 只扫各系列配置的文件，未配的文件里悬空引用不查；补配文件名属栏 B（只改 `numbering.json`） |
| 在 `Decision Basis.md` 的「决定」格写 `TC-999`（不配 `dangling_documents`） | `rc=0` | `TC-` 的 `dangling_documents` 只含 Procedure 文档（`numbering.json` 第 31 行），DEC 里的 TC 悬空不查 |
| 在 `Test Data Requirements.md` 的 `DATA-1` 描述格内加「另见 DATA-999」 | `rc=0` | DATA 自身文档不在自己的 `dangling_documents` 里，自引悬空不查 |
| 新建 `numbering.project.json` 试图重配 `TC-` 追加 `dangling_documents` | `rc=2`，含 `系列重复定义：TC-` | `load_config` 按 `prefix` 判重拒绝覆盖（`numbering.py` 第 324–326 行），`numbering.project.json` 只能加新系列；且 `check` 退 2 使 `check_docs.py` 退 2 |
| 往用例表「目标」单元格内加入 `U+1F600`（非 BMP）与 `U+FE0F` | `rc=0`，`共 0 处错误，0 处提示` | 非 BMP 与 `U+FE0F` 完全不查，属栏 B 可补 |
| 把两条 TC 的 `英文名` 都改成 `merge_tcov_12`（中段含编号且跨条目重名） | 英文名本身的报错 = 0（仅连带目录名派生变化报错） | `NAME_IS_ID.match` 只拦开头、`check_name` 不查重名（栏 B 可补） |
| 把模型 `**英文名**：` 改为 `- **英文名**：BadName-Illegal` | `rc=0`，`0 处错误` | `NAME_BOLD` 只认行首 `**`，列表前缀使 `name_fields` 返回空列表并跳过模型英文名数量与逐值检查（第 157、503–508 行），属栏 B 漏检 |
| 把某覆盖项 `可追溯性` 格改成非空但不含 `TM-` 的文字 | `rc=0` | `check_case` 只查 `trace` 非空与已出现的 `TM-n` 存在（第 584–592 行），不查是否含 `TM-n` |
| 把「模型决策」块某行 `依据的来源` 改为第四个值 `拍脑袋定的` | `rc=0` | `check_decision_blocks` 模型块只拦 `s == USER_SRC`（第 1201 行），不查三值枚举全集（栏 B 可补） |
| 在 TP-1 `order_field` 栏首条 `TC-1` 后括号说明里写 `（同 TC-999 说明）` | 同时报 `引用了没有定义处的 TC-999` 与 `TP-1 的「有序执行测试用例」栏引了 TC-999，文档里查不到这条用例的定义` | `ordered_refs`（`numbering.py` 第 736 行）与 `proc_cases`（`check_docs.py` 第 1025 行）都是整行 `findall`，不区分主列表项与括号说明 |
| 在 TP-1 `order_field` 栏首条 `TC-1` 后括号说明里写 `（口径同 TC-16）`（TC-16 存在） | `names TP-1` 退 0，派生前 4 项为 `tp01-01-TC-1-...`、`tp01-02-TC-16-evidence_revision_without_list`、`tp01-03-TC-2-...` 等，总数由 5 变 6 | 括号里提到的**存在的** TC 被当成下一条排入用例，位次整体顺延——纯机械字符串解析缺陷（B9） |
| 在 xlsx-merge 临时副本里把脚本批 TP-1 行的目录名改成 `tp99-99-TC-2-totally_wrong_name、tp01-01-TC-1-wrong_english` | `rc=0`，`共 0 处错误` | `脚本` 执行器行的「用例目录名」栏完全跳过检查（`check_case_dirs` 第 782–789 行），属栏 B 缺口 |
| 直接调 `numbering.py check`：`A.md` 中 `TC-` 表首格仅 1 次但加粗 `**TC-1 ...**` 写 2 次，`TM-` 加粗写 2 次（配 `TC-` 的 `table_columns: ["唯一标识符"]`） | `rc=0`，`errors=[]` | `countable_places`（`numbering.py` 第 560–567 行）只数表首格或标题，加粗永不数 |
| 用例输入写 `用 DATA-6 至 DATA-14`（定义 DATA-6 到 DATA-14 共 9 项） | 报孤儿提示 `[提示] ... DATA-7、DATA-8、DATA-9、DATA-10、DATA-11、DATA-12、DATA-13`（`DATA-6`、`DATA-14` 不报） | `referenced`（`check_docs.py` 第 381–383 行）不展开区间，中间编号被当成未引用而误报提示（不影响退码，B13 可机械修） |

临时目录清理与仓库完整性确认：
- 已执行删除 `C:/Study/work/.tmp/research-06-script/`，删除后验证该目录不存在。
- 整个调研过程中 `git -C C:\Study\shared-skills status --short` 前后均只显示原先已有的 `?? .scratch/builder-check-review/` 与 `?? .scratch/test-design-review/`（当前分支始终为 `main`，未执行任何 `git switch`/`checkout`/`commit`/`push`），两个脚本的 `__pycache__` 内 `.pyc` 时间戳保持 12-21/12-22 原值未变。

### 5.3 关键单测佐证索引（路径 + 函数/行号）

- `test_check_docs.py`：
  - `NUMBERING_CASES`（第 161–177 行）：缺 `numbering.json` 退 2、坏 JSON 退 2、`numbering.project.json` 重复 `TC-` 退 2、`EXT-` 缺号退 1、`TC-01` 补零退 1、`TC-9` 在 Procedure 同时报悬空与 `names` 派生失败退 1。
  - `CASES` 选录：跳号容忍（第 200–228 行）、`DEC` 缺号报错（第 229 行）、`TM-`/`TP-` 同号标题重复报错（第 230–235 行）、五个系列表内重复与行数不符（第 236–265 行）、首格非纯编号报错（第 266–271 行）、用例只在标题定义时 `names` 失败报「查不到这条用例的定义」（第 281–289 行）、漏排用例报错（第 329–335 行，其 fixture 使漏排 TC 在 TP 块彻底消失）、对应表留空/不可行/无 TC 报错（第 336–345 行）、对应表 TC 不存在报错（第 346–348 行）、孤儿用例报错（第 349–353 行）、对应表 TCOV 缺行（第 327–328 行）、决策分块归属（第 412–417 行）、英文名格式六连例（第 422–452 行）、各批落到哪与目录名改坏（第 512–547 行）、覆盖率自检改坏与容错（第 553–604 行）、环境名与 `LEAKED` 范围及 `skill-up` 不查（第 609–625 行）、`判据落在哪一层` 与脚本执行器冲突（第 629–643 行）。
  - 独立函数：`check_batches_missing_tp`（第 839–865 行）、`check_case_dirs_list`（第 868–927 行，含「清单漏一条」「同一条写两遍」「一条规程一行」「没有执行器栏跳过但留提示」「执行器非法值跳过但留提示」）、`check_env_word_scope`（第 930–945 行）、`check_rules`（第 948–1003 行，保证 `--rules` 与检查常量同源）、`check_non_utf8_doc`（第 798–812 行）、`check_missing_numbering_script`（第 765–795 行）。
- `test_numbering.py`：
  - `CheckTests`：`test_require_nonempty`（第 428–442 行）、`test_duplicate_table_and_heading`（第 444–468 行，验证 `table_columns` 决定 duplicate 数表还是数标题、加粗不数）、`test_contiguous_for_dec_only`（第 470–485 行）、`test_dangling`（第 487–504 行，散文引用也查、`where` 为 `文件:行号`）、`test_format_zero_pad`（第 506–522 行）、`test_check_no_docs_exits_2`（第 524–532 行）、`test_check_missing_dangling_doc_exits_2`（第 542–550 行）、`test_check_format_in_dangling_reference`（第 552–563 行，`TC-01` 已有 `TC-1` 时只报 `format` 不报 `dangling`）。
  - `NamesTests`：`test_order_by_order_field_not_id`（第 611–617 行）、`test_bad_heading_exits_2`（第 628–634 行）、`test_missing_case_and_name_exits_2_whole_batch`（第 636–662 行，一处错整批不输出退 2）、`test_over_width_exits_2`（第 664–683 行，100 条超 `:02d` 位宽）、`test_unknown_placeholder_in_template_exits_2`（第 703–711 行）、`test_empty_order_field_exits_2`（第 757–771 行）、`test_no_procedures_exits_2`（第 773–780 行）。
  - `ReconcileTests`：`test_ok`（第 784–801 行，`TC_1` 下划线分隔也认）、`test_forward_missing`（第 818–832 行）、`test_backward_dangling`（第 834–848 行）、`test_partial_downgrades_forward`（第 850–868 行）、`test_not_yet_exits_3_without_reading_docs`（第 870–881 行）、`test_infeasible_excluded`（第 883–912 行）。
- `test_example.py`：`check_example`（第 84–107 行，范本拆六份须 `0 处错误` 且 `0 处提示`）、`check_banned_words`（第 110–121 行，技能自身文字不含「被测对象」）、`check_no_env_names`（第 124–147 行）、`check_numbering_config`（第 150–165 行，核对 `numbering.json` 的 `documents` 与 `check_docs.DOCS` 一致、7 个前缀顺序一致）。


---




---


