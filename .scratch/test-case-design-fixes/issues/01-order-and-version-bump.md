# 三个需求怎么排、版本号怎么抬

Type: grilling
Status: resolved

## Question

三个需求都改 `plugin/skills/test-case-design/` 下的文件，都不动 `evals/coding-workflow-rules/`：

- 检查器容忍六类空号：改 `scripts/check_docs.py`。
- 补「仅用户调用的技能」的测评设计知识：改 `SKILL.md` 与 `references/` 下几份，另补 `C:\Study\skill-up\skills\skill-upper\references\runtime-behavior.md`。
- 不给被测与判官引入无关工作量：改通用规矩，内容待 [8cb00c 报回无关工作量的出处](06-session-report.md) 回来后定。

要定的事：三个需求怎么排；版本号抬几次。两处版本号现在都是 `1.45.0`。

## Answer

三个需求合成一批交付：最初定共用 `1.45.1`，`1.45.1` 已随 `9f2dfd1` 的前序改动用掉；整批交付前两处版本号各抬最后一位一次，`1.45.1` → `1.45.2`。三个需求合并到一张地图、一套需求与计划文档。

文件按依赖顺序改：先改 `check_docs.py`（补知识那一处的验收要求 `check_docs.py` 零错，检查器不先改就验不了），再改 `SKILL.md` 与 `references/` 下几份，最后改无关工作量那条通用规矩。版本号在整批的最后一步抬。
