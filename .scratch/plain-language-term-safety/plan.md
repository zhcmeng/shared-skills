# plan：修 plain-language 的误伤

按设计依赖拆成两个阶段。阶段 2 的用例判据要引用阶段 1 定下的规则措辞，所以不能合并成一个阶段。

## 阶段 1：改技能本体

- 产物：`stages/stage-design-1.md`（brainstorming）、`stages/stage-plan-1.md`（writing-plans）
- 改的文件：`plugin/skills/plain-language/rules.md`、`plugin/skills/plain-language/SKILL.md`；README「常驻规则」一节若与新结构对不上，跟着改
- 要定的事：四条新约束的措辞与示例；改文件后的自检清单有哪几项；「补中文解释」与「新增判断」的界线
- 验收：`bash checks/verify.sh session-start` 通过（`rules.md` 被 SessionStart 注入，这一步确认注入没断）

## 阶段 2：补评测用例并跑测

- 产物：`stages/stage-design-2.md`、`stages/stage-plan-2.md`
- 改的文件：`evals/plain-language/` 下的用例配置、夹具、`eval.yaml`（以及 `eval-no-skill.yaml`，若用例放运行二）、`test-case-design/` 下现有的设计文档
- 要定的事：每条新用例测哪个缺口、判据怎么写、放运行一还是运行二
- 必改两条现有判据：TC-1 判据第 39 行的「这七类」改成「八类」；TC-4 判据第 46 行补一句——行业术语补中文解释算过，代码标识符、路径、命令名仍不加解释
- 验收：`bash checks/verify.sh test-case-design` 通过；`skill-up run evals/plain-language/eval.yaml --iteration 3` 3 遍全通过

## 交付

- 抬版本号：`plugin/.claude-plugin/plugin.json` 与仓库根 `.claude-plugin/marketplace.json` 一起抬最后那位
- 验收：`bash checks/verify.sh version-consistency` 通过
