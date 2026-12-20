# 两个技能的入口分工：正式测试设计与直接建评测用例怎么分界

Type: grilling
Status: resolved
Blocked by: （无）

## Question

用户说「给这个技能写测试用例 / 加个用例 / 改这组用例 / 测一下这个技能」时，两个技能都会接：`test-case-design` 会出六份设计文档（＋按需第七份），`skill-upper` 的 Step 2「Scaffold the evals」会在没有 evals 时直接建 `eval.yaml` ＋ `case.yaml`，Step 3 也会直接改用例。要定：

1. 什么时候该走 `test-case-design` 的正式测试设计（六份文档），什么时候直接用 `skill-upper` 建／改／跑评测（含最小 scaffold、回归用例、观察转用例）；
2. `skill-upper` 的 Step 2 scaffold（只建一条代表用例）与 `test-case-design` 的「从零设计」「手上已经有一组用例」两个入口如何分界、互相怎么转介；
3. 两个技能的 description／触发语有没有重叠要改的地方；`skill-upper` 的 `SKILL.md` 是否要写明「要正式测试设计时转 `test-case-design`」这类边界声明，反过来 `test-case-design` 是否要写。

## Answer

1. **分界依据**：看产出物认不认落地方式，不看被测对象是技能、代码还是需求。
   - 不认落地方式的设计（测评方案，六份通用测试设计文档）归 `test-case-design`。
   - 认落地方式的落地方案（第七份 `Implementation Specification.md`）是两侧接口，归 `test-case-design`，按需产出；凡要落成，它必出。
   - 认落地方式的配置、运行与修正归 `skill-upper`：落成（读测评方案六份＋落地方案第七份，写 `eval.yaml`、`case.yaml`、fixtures 与判据脚本）、跑测与报告解读（含调试跑与验收跑纪律）、按跑测结果改被测技能（Step 8）、迁移与安装。
2. **增、删、改测评一律经 `test-case-design`**：新增、删除、修改测评方案（模型、覆盖项、测试用例、规程、数据需求、环境需求、决策依据）与落地方案，都先由 `test-case-design` 改文档；`skill-upper` 只按改好的文档重新落成。`skill-upper` 原有的 Step 2 scaffold、Step 3 增改用例、观察转回归用例不再作为直接建／改配置的入口：没有测评方案时提示先走 `test-case-design`；从观察来的内容由 `test-case-design` 的「手上已经有一组用例」入口补进测评方案。跑测失败后改判据、改用例也属改测评，回 `test-case-design`（归因细则留给「跑测结果与设计文档之间的回灌边界」票）。
3. **落成的前提**：测评方案（六份）与落地方案（第七份）齐全才落成；缺哪份就停下，提示先走 `test-case-design`。
4. **skill-upper 的维护方式**：不另写新技能，继续在 fork 的 `C:\Study\skill-up\skills\skill-upper/` 上改，入口、边界声明与触发语一并改。
5. **入口与触发语**：
   - `test-case-design`：description 保留设计侧触发语（测试用例设计、覆盖够不够、改这组设计用例、实施方案规格说明）；「给这个技能写测试用例」保留但写明产出是六份测评方案文档；保留「落成、跑测、按跑测结果改技能用 /skill-upper」。
   - `skill-upper`：description 与 When to trigger 写明边界——要正式测试设计（测评方案）用 `test-case-design`；本技能负责按测评方案与落地方案落成、跑测、按结果改被测技能；去掉「直接给技能加测试用例／回归用例」的承诺，改为经 `test-case-design`。
   - 两边 `SKILL.md` 都写明这套分工与交接。
6. **术语**：建仓库根 `GLOSSARY.md`，记「测评方案」「落地方案」「落地方式」「落成」；现有文本里指具体工具组合的「测评方案」改称「落地方式」，全文统一。

交接细节分别在「设计文档交给落成的接口：怎么读、怎么回填、怎么对账」「辅助脚本与平台说明放在哪一侧」「跑测结果与设计文档之间的回灌边界」「两侧术语与叫法的统一程度」四张票里定。

## Comments

- 2026-12-20 用户改边界（订正上面 Answer 第 1、3 条）：落地方案（第七份）改归 `skill-upper`，由它写、它检查；`test-case-design` 只出测评方案（六份，不认落地方式）；两侧接口由「落地方案（第七份）」改为「测评方案（六份）」，单向交接；落地方案也在 `skill-upper` 的增删改范围内。其余（测评内容的增删改只走 `test-case-design`、落成前须有测评方案与落地方案、不另写新 skill-upper、术语入 `GLOSSARY.md`）不变。
