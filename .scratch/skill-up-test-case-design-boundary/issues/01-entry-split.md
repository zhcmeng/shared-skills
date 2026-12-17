# 两个技能的入口分工：正式测试设计与直接建评测用例怎么分界

Type: grilling
Status: open
Blocked by: （无）

## Question

用户说「给这个技能写测试用例 / 加个用例 / 改这组用例 / 测一下这个技能」时，两个技能都会接：`test-case-design` 会出六份设计文档（＋按需第七份），`skill-upper` 的 Step 2「Scaffold the evals」会在没有 evals 时直接建 `eval.yaml` ＋ `case.yaml`，Step 3 也会直接改用例。要定：

1. 什么时候该走 `test-case-design` 的正式测试设计（六份文档），什么时候直接用 `skill-upper` 建／改／跑评测（含最小 scaffold、回归用例、观察转用例）；
2. `skill-upper` 的 Step 2 scaffold（只建一条代表用例）与 `test-case-design` 的「从零设计」「手上已经有一组用例」两个入口如何分界、互相怎么转介；
3. 两个技能的 description／触发语有没有重叠要改的地方；`skill-upper` 的 `SKILL.md` 是否要写明「要正式测试设计时转 `test-case-design`」这类边界声明，反过来 `test-case-design` 是否要写。
