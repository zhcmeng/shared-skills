# 设计文档交给落成的接口：怎么读、怎么回填、怎么对账

Type: grilling
Status: open
Blocked by: （无）

## Question

`skill-upper` 的 `references/landing.md` 只写「读六份通用文档与第七份」、把配置落到盘上、回填第七份的「成品落点」表并自查（`skill-up validate` ＋ 落点文件存在），没有点名上游是 `test-case-design`，也没有说产出目录怎么找、回填后要用 `test-case-design` 的 `check_landing.py` 对编号、落成偏差具体写回第七份的哪里（模板第十节的「说明」块没有「落成偏差」的约定）。要定：

1. `skill-upper` 的 `landing.md`／`SKILL.md` 是否点名 `test-case-design` 为六份通用稿与第七份的产出者，说明产出目录的定位方式与要读的文件；
2. 「成品落点」表的回填与 `check_landing.py` 对账由谁做、何时做（落成后由 skill-upper 调用，还是回到 test-case-design 跑），`check_docs.py` 是否也要重跑；
3. `landing.md` 的「Record deviations」写进第七份的哪一块、用什么写法；`test-case-design` 的第七份模板要不要补上偏差的记录约定（与此处一并对齐）；
4. 双方文档的互引方式：各自指向对方哪一份文件、要不要写版本或「以哪份为准」。
