# 删除财报模式

Type: grilling
Status: open

## Question

用户确认财报模式本来就要删，是之前忘记删除的。这次连同模型升级一起删掉。

要删的东西已经清楚：`--source-type financial` 参数、pypdf 切单页、逐页提交与单页重试、跨页表格合并、`FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`（`aistudio.py:45-65` 那 19 项）、`--page-jobs` 参数、SKILL.md 的财报章节、测试里的 `TestFinancialSinglePage` 等。

要定的是删到什么程度：

- `--source-type` 参数是彻底去掉，还是保留参数、传了报错说这个模式已移除？
- 跨页表格合并逻辑只服务财报模式，跟着删；普通模式不接跨页表，删了不影响它。
- 调用命令里的 `--with pypdf` 还留不留？pypdf 只用于切单页，删了财报模式就没有别处用它。

### 已定边界

- 财报模式整体删除，不保留。
- 普通模式的行为不变：整本提交、三个开关、跨页表格断开。
- 本票只定删除范围，不动代码。
