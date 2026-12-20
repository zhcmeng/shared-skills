# 删除财报模式

Type: grilling
Status: resolved
Blocked by: 05

## Question

用户确认财报模式本来就要删，是之前忘记删除的。这次连同模型升级一起删掉。

要删的东西已经清楚：pypdf 切单页、逐页提交与单页重试、跨页表格合并、`FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`（`aistudio.py:45-65` 那 19 项）、`--page-jobs` 参数、SKILL.md 的财报章节、测试里的 `TestFinancialSinglePage` 等。

票 05 已经定了 `--source-type` 的去向：彻底去掉，由新增的 `--doc-type` 取代。

剩下要定的一处：调用命令里的 `--with pypdf` 还留不留。pypdf 在脚本里只用于财报模式切单页，删了财报模式之后要确认没有别处用它。

### 已定边界

- 财报模式整体删除，不保留。
- `--source-type` 参数彻底去掉，不保留「传了报错」的兼容写法；文档类型由 `--doc-type {research,financial}` 表达（票 05）。
- 跨页表格合并逻辑只服务财报模式，跟着删；普通模式不接跨页表，删了不影响它。
- 普通模式的行为不变：整本提交、三个开关、跨页表格断开。
- 本票只定删除范围，不动代码。

## Answer

决定：**财报单页模式整体删除，不留；`--with pypdf` 一起删。**

- 用户 2026-12-20 明确「不留单页模式」。
- `--with pypdf` 不留：查过 pypdf 在技能里的全部位置——`convert.py` 的 `split_pdf_pages` 与 `FINANCIAL_REQUIRED`、`doctor.py` 的 `smoke_command`（api 命令行）、`SKILL.md` 与 `README.md` 的命令行示例、测试里的 `TestFinancialSinglePage`、`TestSplitPdfPages` 与 `TestDoctorSmokeCheck` 的 api 命令行断言。这些都只服务财报单页模式；删掉财报模式后，没有别处用 pypdf。
- 删除范围照票面「要删的东西」与「已定边界」：pypdf 切单页（`split_pdf_pages`）、逐页提交与单页重试、跨页表格合并、`FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`、`--page-jobs`、`--with pypdf`、SKILL.md 的财报章节、测试里的 `TestFinancialSinglePage` 等。
- `--source-type` 彻底去掉，由 `--doc-type {research,financial}` 取代（05 号票）。
