# 地图终点与改动边界

Type: grilling
Status: resolved

## Question

本次优化地图的终点是什么（定到哪一步算完成、之后交给谁）、改动范围到哪里、哪些不做？用户最初调用 `/shared-skills:coding-workflow` 优化 `plugin/skills/test-case-design`：把机械能判定的检查全部收给脚本一次查完、语义复查收窄并交给照 SDD 方式工作的通用子代理、方案本体从六份 Markdown 换成六个 JSON；原则是审核效果优先、成本不作依据。随后用户输入 `/mattpocock-skills:wayfinder` 发起本图。

## Answer

用户在逐轮提问中确认：

1. **地图终点是给后续 `/shared-skills:coding-workflow` 使用**（用户原话「目的是给后续 /shared-skills:coding-workflow」）：本图只定决策、把决策定全且不再有待定项，不直接修改 `plugin/` 下技能正文文件；地图完成后交回 `/shared-skills:coding-workflow` 走需求环节（`requirements.md`、`nonfunctional-requirements.md`）、设计、实施、skill-judge（若用户选择进行）、测评与交付。
2. **改动主体**：`plugin/skills/test-case-design/`（`SKILL.md`、`references/`、`scripts/`、`numbering.json` 等）。
3. **不碰**：第三方插件源码、插件缓存副本、历史跑测产物 `evals/**/runs/`。
4. **不管存量、只管后面新的，不写转换脚本**（用户在 Q14 拍板，原话）：技能不处理存量旧六份 Markdown 方案（不迁移、不原地补改），只面向之后新产出的六个 JSON；不写 Markdown 转 JSON 转换脚本。仓库 `evals/` 等测试材料与断言的同步归后续 `coding-workflow` 开发/测评阶段按流程处理。
5. `numbering-manager` 技能不改、`criteria-checker` 插件 agent 不删，分别见票 05 与地图 Notes。
