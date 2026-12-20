# 两侧术语与叫法的统一程度

Type: grilling
Status: resolved
Blocked by: （无）

## Question

`test-case-design` 用中文固定叫法（落成、判据、测试用例、测试覆盖项、测试规程、被测、判官），`skill-upper` 以英文为主（landing、judge、case、coverage、agent under test）。交叉引用时同一事物可能两个名字。要定：

1. 是否建一份共同的术语表（如 `.scratch/<effort>/glossary.md` 或仓库根 `GLOSSARY.md`），还是只在交叉引用的地方把对应关系写明；
2. 接口上的名词以哪边为准（推荐的起点：`test-case-design` 的固定叫法为准，`skill-upper` 保留英文术语并在交叉处注明对应）；
3. 有没有实打实会误导的叫法要先改（如两边都用「测试」指不同范围；`skill-upper` 的「case」与 `test-case-design` 的「测试用例」是否一一对应）。

## Comments

- [两个技能的入口分工：正式测试设计与直接建评测用例怎么分界](issues/01-entry-split.md) 已定：仓库根建 `GLOSSARY.md`，记了「测评方案」（六份文档）、「落地方案」（第七份文档）、「落地方式」（具体工具与环境组合，如 claude code + skill-up）、「落成」（动作）四个词；现有文本里指具体工具组合的「测评方案」改称「落地方式」。本票剩下的是一侧英文术语（landing、judge、case、coverage、agent under test）与中文固定叫法的对应、接口名词以哪边为准、还有哪些会误导的叫法要改。

## Answer

用户 2026-12-20 定：

1. **术语表放仓库根 `GLOSSARY.md`**（已建），补齐接口上会交叉的词，中文固定叫法为主、括注 `skill-upper` 的英文对应：测评方案↔the six general documents、落地方案↔implementation specification／seventh document、落成↔landing、测试模型↔test model、测试覆盖项↔coverage item、测试规程↔test procedure、测试数据项↔test data item（`DATA-`）、测试环境项↔environment item（`ENV-`）、测试用例（`TC-`）↔test case、评测用例↔case（`case.yaml` 一条）、判据↔criteria、判官↔judge、被测↔agent under test、测试项↔skill under test／target Skill、回归用例↔regression case。交叉引用处也注明对应（如 `skill-upper` 点名六个文档的地方写「测评方案（the six general documents）」）。
2. **接口名词以 `test-case-design` 的中文固定叫法为准**：六份测评方案里的栏目名、编号与固定词照它「必须照写的几个词」表；`skill-upper` 保留自己的英文术语与工具字段名（`eval.yaml`、`case.yaml`、`judge`、`criteria`、`cases.parallelism` 等，工具字段名不翻译），在交叉处注明中文对应。中文文本里用中文固定叫法，不把「落成」写成 landing、「判官」写成 judge。
3. **会误导的叫法先改**：
   - 「测试」的范围：术语表写清「测试设计」只在 `test-case-design`，「评测、跑测、按结果改被测技能」在 `skill-upper`；两边 description 与触发语按「两个技能的入口分工」已立的规则改，不再用「测试」指代对方那半。
   - `case` 与「测试用例」不是一一对应：`skill-upper` 的 `case`（`case.yaml` 一条、`cases/` 下一个文件）是落成后的一条评测用例，对应测评方案里「某条规程排到的一条测试用例执行位次」；同一测试用例被两条规程排到时落成两条 `case`（各带自己那条规程的前缀）。`GLOSSARY.md` 单列「评测用例（case）」与「测试用例（TC）」，不把 `case` 当「测试用例」的同义词。
   - 「测试项」与「被测」：记清两者不同——测试项是被测的那个东西（正式名），被测是执行测试项的那一侧（`agent under test`）。
   - `skill-upper` 的 `landing.md` 里 "Turning an implementation specification — the seventh document, alongside six general documents" 这类交叉处补中文叫法（测评方案、落地方案、落成）。
