# 文档模板.md 的拆分边界

Type: grilling
Status: open
Blocked by: （无）

## Question

把 `references/文档模板.md` 拆成每个模板一个独立文件，拆分边界怎么定？

要定的事：

- 「每个模板」指六份输出文档加第七份实施方案规格说明，共 7 个文件；还是十节各一个文件？
- 共用规则（第一节通用信息、第二节编号与英文名、第八节对应表、第九节决策依据）放哪：独立 `通用规则.md`，还是留在索引文件？
- 文件放哪个目录、怎么命名；索引文件还留不留。
- 拆分只搬内容，还是借机改内容？建议只搬，不改字段名、编号规则与写法。
- 引用与脚本怎么跟着改：`SKILL.md`、`文档示例.md`、`实施方案规格说明.md`、`check_docs.py`、`check_landing.py`、`issue_ids.py`、`tests/test-case-design/test_example.py` 里的路径与节号引用。