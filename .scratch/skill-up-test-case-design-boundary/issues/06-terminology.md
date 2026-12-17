# 两侧术语与叫法的统一程度

Type: grilling
Status: open
Blocked by: （无）

## Question

`test-case-design` 用中文固定叫法（落成、判据、测试用例、测试覆盖项、测试规程、被测、判官），`skill-upper` 以英文为主（landing、judge、case、coverage、agent under test）。交叉引用时同一事物可能两个名字。要定：

1. 是否建一份共同的术语表（如 `.scratch/<effort>/glossary.md` 或仓库根 `GLOSSARY.md`），还是只在交叉引用的地方把对应关系写明；
2. 接口上的名词以哪边为准（推荐的起点：`test-case-design` 的固定叫法为准，`skill-upper` 保留英文术语并在交叉处注明对应）；
3. 有没有实打实会误导的叫法要先改（如两边都用「测试」指不同范围；`skill-upper` 的「case」与 `test-case-design` 的「测试用例」是否一一对应）。
