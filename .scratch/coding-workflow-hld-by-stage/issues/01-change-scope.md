# 本次允许改动的技能与文件范围

Type: grilling
Status: resolved

## Question

建图时提出的问题 3（2026-12-28，用户尚未回答）：这次允许改动哪些技能与文件？

实例证据显示，触发高层设计返工最频繁的两条规则不在 `coding-workflow` 里：`high-level-design/references/criteria.md`（判据不分档；判据 3、4 要求消息带字段名、判据 7 要求持久化写表与字段名；判据 11 要求非功能约束逐条对应；判据 12 后续阶段要改先回高层）与 `detailed-design/references/criteria.md`（判据 1、2、15：详细设计不得偏离高层给定的数据与跨组件数据流、通信协议、数据库结构，不一致必须停下回高层改并重新冻结）。只改 `coding-workflow` 能调「什么时候写、写哪几块」，但改不动「写多细」和「不一致必须回高层重新冻结」这两条。

要定：

1. 能否在改 `coding-workflow`（`plugin/skills/coding-workflow/SKILL.md`、`references/`、对应 `checks/verify.d/` 脚本）的同时，连带改 `high-level-design`（`SKILL.md`、`references/criteria.md`、`references/high-level-design-template.md`）和 `detailed-design`（仅限判据 1、2、15 这类「与高层不一致时怎么处理」的条文）？
2. 若允许连带改，是否仍限制在本次主题需要的条文内、不做无关重构？
3. 随之要同步的 `checks/verify.d/95-coding-workflow-skill.sh`（现查 `high-level-design.md`、`draft`、`frozen` 字样与 `references/plan.md` 骨架栏目字段仍在，改条文时要核对）与版本号（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致）是否一并纳入？处理时先 grep `checks/verify.d/` 查全引用相关技能文本的脚本。

**建图时给出的推荐答案（用户未确认）**：选项 A——允许改 `coding-workflow`，并允许在本次主题需要的范围内连带改 `high-level-design` 与 `detailed-design` 的上述条文，同步 `coding-workflow/references/`、相关 `checks/verify.d/` 脚本与两处版本号；不改无关技能、不重构无关条文。理由：不改另外两个技能，返工的两个主要规则改不下来。

另一选项 B：只改 `coding-workflow`（含 `references/` 与对应校验脚本），不动 `high-level-design` 与 `detailed-design`。

## Answer

2026-12-29 用户明确：「我要的是效果，不需要考虑修改成本」。按效果定范围，不设「只改 `coding-workflow`」的限制：

1. 允许按需改动 `coding-workflow`、`high-level-design`、`detailed-design` 中为消除高层设计返工所要改的任何条文（`SKILL.md`、`references/criteria.md`、`references/high-level-design-template.md` 等）。
2. 同步需要改的任何文件都在范围内：`coding-workflow/references/`、`checks/verify.d/` 下相关校验脚本、版本号文件（两处一致）等；处理时把 `checks/verify.d/` 里引用相关技能文本的脚本 grep 全。
3. 后续每张票的选项与推荐只按「能不能真正消除提前写死、整份退回重冻结的返工」来定，不以改动文件数、涉及技能数、篇幅当取舍依据。
