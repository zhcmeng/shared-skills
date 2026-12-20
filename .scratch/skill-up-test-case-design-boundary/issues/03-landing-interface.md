# 设计文档交给落成的接口：怎么读、怎么回填、怎么对账

Type: grilling
Status: resolved
Blocked by: （无）

## Question

`skill-upper` 的 `references/landing.md` 只写「读六份通用文档与第七份」、把配置落到盘上、回填第七份的「成品落点」表并自查（`skill-up validate` ＋ 落点文件存在），没有点名上游是 `test-case-design`，也没有说产出目录怎么找、回填后要用 `test-case-design` 的 `check_landing.py` 对编号、落成偏差具体写回第七份的哪里（模板第十节的「说明」块没有「落成偏差」的约定）。要定：

1. `skill-upper` 的 `landing.md`／`SKILL.md` 是否点名 `test-case-design` 为六份通用稿与第七份的产出者，说明产出目录的定位方式与要读的文件；
2. 「成品落点」表的回填与 `check_landing.py` 对账由谁做、何时做（落成后由 skill-upper 调用，还是回到 test-case-design 跑），`check_docs.py` 是否也要重跑；
3. `landing.md` 的「Record deviations」写进第七份的哪一块、用什么写法；`test-case-design` 的第七份模板要不要补上偏差的记录约定（与此处一并对齐）；
4. 双方文档的互引方式：各自指向对方哪一份文件、要不要写版本或「以哪份为准」。

## Comments

- 2026-12-20 边界订正（见「skill-up 的工具事实与 test-case-design 的设计知识归哪边」的 Answer 与「两个技能的入口分工：正式测试设计与直接建评测用例怎么分界」的 Comments）：落地方案（第七份）改归 `skill-upper`，由它写、它检查；`test-case-design` 只出测评方案（六份）。本票相应改为：`skill-upper` 怎么找并读 `test-case-design` 产出的六份测评方案、怎么自己写落地方案、落点表怎么回填、对账（`check_landing.py` 随落地方案归 `skill-upper`）由谁跑；两侧文档的互引方式按此调整。

## Answer

边界订正后（落地方案归 `skill-upper`，测评方案六份归 `test-case-design`），本票定为：

1. **点名与定位**：`skill-upper` 的 `landing.md` 与 `SKILL.md` 的「Land a design」处点名 `shared-skills:test-case-design` 为六份测评方案（六份通用设计文档）的产出者；产出目录由用户给或调用本技能时指定，不猜默认路径；按六个固定文件名读（`Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Decision Basis.md`）；缺任何一份就停下，提示先走 `test-case-design`。落地方案（第七份）由 `skill-upper` 读六份之后、写配置之前，照迁入的模板（原 `文档模板.md` 第十节）自己写；`landing.md` 加一步「写落地方案」。
2. **落点表回填、对账与 `check_docs.py`**：成品落点表由 `skill-upper` 在落成写完配置之后回填。`check_landing.py` 随落地方案迁到 `skill-upper` 的 `scripts/`，由 `skill-upper` 落成后立即跑（给了成品路径照它查，不给就从落点表取），结果写进落成结果。`check_docs.py` 不重跑：六份的契约检查是 `test-case-design` 第 7 步的事，`skill-upper` 落成前只确认六份在、读得到；原 `check_docs.py` 对第七份（落地方案）的结构检查随落地方案迁到 `skill-upper`，在落成前先跑它自检落地方案。要改六份仍走 `test-case-design`。
3. **落成偏差**：落地方案的「说明」块里单列一节「落成偏差」，一行一条：哪条编号或哪个字段、设计的写法、落成的做法、为什么偏、代价是什么；「跑不了原样」那几条保留原样，不算偏差。`landing.md` 的 Record deviations 指向这一节；落地方案模板（迁到 `skill-upper` 后）补上这一节的定义，`文档示例` 的说明块补一条落成偏差示例。偏差如果意味着六份测评方案本身要改（设计缺陷，不是落成摆法造成的），停下回 `test-case-design` 改测评方案，不由 `skill-upper` 直接改六份（归因细则留给「跑测结果与设计文档之间的回灌边界」票）。
4. **互引方式**：只写技能名与被引的文件名、节名，不写版本号；不写跨技能的「以哪份为准」（各自管自己的文件，没有同一内容的两个副本）；「与六份冲突时以落地方案为准」留在落地方案模板内部，作为同一份设计文档里的冲突规则。`test-case-design` 指 `/skill-upper`（落成、跑测、按结果改被测技能），`skill-upper` 指 `shared-skills:test-case-design`（六份测评方案）与自己的 `references/`。
