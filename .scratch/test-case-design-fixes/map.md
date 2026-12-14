# 地图：test-case-design 的三处修复

Label: wayfinder:map

## Destination

`plugin/skills/test-case-design/` 修三处，合成一批交付，共用版本号 `1.45.1`：

1. `check_docs.py` 对 TM、TCOV、TC、TP、DATA、ENV 六类编号容忍空号，DEC 仍要求 1 起连号；模板、说明与测试跟新行为一致。
2. 补上「仅用户调用的技能」的测评设计知识：只读技能自己的文件就能写全三处（测试环境需求里的环境项、测试用例规格说明的「输入」栏、实施方案规格说明里的落点与探针）；运行时事实补进 `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`。
3. 改出一条通用规矩：出的测评方案不给被测会话和判官引入跟测评目标无关的工作量。规矩对任何被测对象都成立，不针对 `evals/coding-workflow-rules/` 那批用例。

终点是决策定完、可以进需求环节与 `plan.md`；改文件由后面的设计阶段与实施计划做。

## Notes

- 范围：`plugin/skills/test-case-design/`；外加 `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`（只补运行时事实）。
- 不动：`evals/coding-workflow-rules/` 下任何文件（别的会话正在改，只当验证样本与例子；要跟着改的地方只列进最后的报告）；`plugin/skills/coding-workflow/`；`~/.claude/skills/skill-upper/` 已安装副本。
- 用户的要求：只做用户发起的需求；不派子代理查外部资料；发现别的同类缺口先报、不顺手改；提交与否由用户决定，提交信息不加 AI 署名。
- 需求与计划：`requirements.md`、`nonfunctional-requirements.md` 是前两处修复的合并稿，内容用户已核对过；`plan.md` 的阶段 1、2 判为不适用，还没得到用户确认；第三处修复的内容与阶段等 06 号票回来后补。
- 例子来源：本机另一个会话 `coding-workflow [8cb00c]`。它在 `.scratch/coding-guidance-skills/plan.md` 阶段 9.2 用本技能给 `plugin/skills/coding-workflow` 出了测评方案。2026-12-14 已向它发问：被测一侧与判官一侧各引入了哪些跟测评目标无关的工作量、出处是哪条。等它回话，见 [8cb00c 报回无关工作量的出处](issues/06-session-report.md)。
- 实际调用方反馈的第四处知识缺口：第七份的跑测命令不带 `TMP`、`TEMP`，技能的路由读不到方案说明第四节。2026-12-14 补票，见 [第七份的跑测命令带不带 TMP/TEMP、路由怎么指到方案说明第四节](issues/07-run-dir-routing.md)。
- 术语：本仓库没有 `GLOSSARY.md`；涉及的词在需求里叫法一致，暂不建。

## Decisions so far

- 三个需求合成一批，共用 `1.45.1`，合并到一张地图、一套需求与计划文档；文件先改 `check_docs.py`，再改 `SKILL.md` 与 `references/`，最后改无关工作量那条通用规矩；见 [三个需求怎么排、版本号怎么抬](issues/01-order-and-version-bump.md)。
- 测试跟实际需求走：六类跳号期望 0 处错误，DEC 跳号仍期望报错并补一条用例；见 [测试里断言六类连号的用例怎么办](issues/02-tests-asserting-contiguity.md)。
- 四条线索加两条未知共六条，起探针会话全部实测，结果标为实测、不留「待确认」；探针在进设计之前跑；见 [四条线索怎么核、核到什么程度](issues/03-verify-leads.md)。
- 运行时事实补源仓库那一份 `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`，已安装副本不动、用户之后自己通过插件安装；「第三方技能不改」那条旧记录作废；见 [运行时事实补在哪一份 runtime-behavior.md](issues/04-which-runtime-behavior-copy.md)。
- 另外两个同类缺口这次不改，只在最后的报告里列出；见 [另外两个同类缺口这次改不改](issues/05-other-gaps-this-round.md)。
- 第七份跑测命令缺 TMP/TEMP、路由读不到方案说明第四节：三处一起补，已写进需求二第四处与阶段 5；见 [第七份的跑测命令带不带 TMP/TEMP、路由怎么指到方案说明第四节](issues/07-run-dir-routing.md)。

## Not yet specified

- 「跟测评目标无关的工作量」怎么界定：哪些工作量算无关，哪些是判据成立所必需的。例子回来之后才能定。
- 通用规矩落在技能的哪一层：`SKILL.md` 的自检步、`references/文档模板.md` 的哪一栏、`references/评测方案/skill-up/方案说明.md`，还是几处都写。

## Out of scope

- `evals/coding-workflow-rules/` 下的任何文件。
- 针对那批用例逐条修补。
- `plugin/skills/coding-workflow/`。
