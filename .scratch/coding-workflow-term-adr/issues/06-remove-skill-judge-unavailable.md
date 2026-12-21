# 去掉 skill-judge 缺失或文件不可读的处理

Type: grilling
Status: resolved
Blocked by: （无）

## Question

用户 2026-12-21 要求：不假设技能缺失或文件不可读，`skill-judge 技能缺失或文件不可读` 的处理也去掉。`plugin/skills/coding-workflow/SKILL.md` 里相关文字有两处：

1. 第 4 节需求环节第 9 条末尾（第 112 行）：「判据读不到（skill-judge 技能缺失或文件不可读）时，直说原因，停止本次核对或复查这一步，不静默跳过；与技能包无关的改动照常推进，技能类需求在补做完成前不进入 `plan.md`、不交付，skill-judge 可用后补做。」
2. 第 4 节交付前复查末尾（第 130 行）：「判据读不到时按第 9 条末尾处理。」

要定：这两处怎么删（整段删掉 / 删成什么）、是否还有别处要跟着改。

## Answer

- 删掉第 4 节需求环节第 9 条末尾那一整段（`SKILL.md:112`）。
- 删掉第 4 节交付前复查末尾那句「判据读不到时按第 9 条末尾处理。」（`SKILL.md:130`），前面的内容保留。
- 仓库里提到 skill-judge 不可用的只有这两处（`plugin/skills/coding-workflow/` 内共两处；`evals/coding-workflow-rules/`、`checks/` 里没有相关用例），没有别处要改。
- 2026-12-21 补充：不可用的处理改由第 4 节总则的通用规则覆盖，见《skill 不可用时按统一表述》（`issues/07-unavailable-skill-generic-rule.md`）。
