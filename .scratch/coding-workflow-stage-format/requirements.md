# 需求：coding-workflow 阶段产物按两个技能

Status: ready

## 范围内

- 在 `plugin/rules/coding-workflow.md` 第 3 节「设计阶段的技术检查与文档状态」开头加一句：「每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写，实施计划按 `superpowers:writing-plans` 写。」
- 在 `plugin/rules/coding-workflow.md` 新增一句：「有测评时，测评独立成一个阶段，不与开发混在一个阶段。」落点与措辞由设计阶段定。
- 在 `plugin/rules/coding-workflow.md` 新增一句：「有测评时，测评按 `shared-skills:test-case-design` 设计，不因改动大小而省略。」落点与措辞由设计阶段定。
- 在 `plugin/rules/coding-workflow.md` 第 4 条末尾补一句：「测评阶段不跑本条的设计技能，直接按 `shared-skills:test-case-design` 设计；设计文档经用户确认后执行。」
- 在 `plugin/rules/coding-workflow.md` 第 1 节流程图阶段 3..N 之后补「测评（有测评时）」分支，写明按 `shared-skills:test-case-design` 设计、用户确认后执行。
- 同步 `.claude/rules/coding-workflow.md`，两份逐字一致。
- 跑 `25-rules-sync.sh` 校验两份一致。
- 补充、修改 `evals/coding-workflow-rules/` 下的评测，覆盖新增的两条规则句：适用的设计阶段按两个技能写，有测评时测评独立成阶段。新增用例或修改现有用例都算，判据要落在模型产出的设计文档、实施计划与阶段划分上。
- 同步 `evals/coding-workflow-rules/test-case-design/` 下的测试模型、测试用例、测试规程、测试数据、测试环境、决策依据与实施方案规格说明，按用例设计技能的编号与计数口径更新。
- 按改动后的规则重拼 `evals/coding-workflow-rules/fixtures/rules/CLAUDE.md`，同步全部用例夹具与探针夹具里的 `CLAUDE.md`。
- 在 `evals/coding-workflow-rules/eval.yaml` 登记新增用例，并按用例数调整 `cases.parallelism`。
- 按 `evals/coding-workflow-rules/test-case-design/Implementation Specification.md` 的跑法实际跑评测，报告落在 `runs/` 下，不入库。
- 改的是原有内容，版本号抬最后一位；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。

## 范围外

- 不取消不适用层：判为不适用的阶段仍只写结论文档，不跑两个技能。
- 不改需求环节或 wayfinder 的流程。
- 不改各设计技能的文档（`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`）。
- 不改 `brainstorming` 或 `writing-plans` 技能本身。
- 不把两个技能的栏目、头部或任务结构抄进规则。
- 不改 `skill-up` 跑测框架、判官模型或评测的运行环境。
- 不删除或放宽现有用例的判据来让评测通过。

## 触发条件

- 模型加载 `coding-workflow` 规则，进入适用的设计阶段时。
- 拆 `plan.md` 阶段、需求里有测评时。
- 写阶段设计文档或实施计划时。
- 规则文本改动后同步评测夹具与测试设计文档时。
- 跑评测时。

## 输入边界

- 规则文本，没有输入参数。
- 适用性由 `plan.md` 阶段的判断决定；判为适用的阶段才受这句话约束。
- 评测输入由 `eval.yaml`、`cases/`、`fixtures/`、`probe/` 提供，不另加参数。

## 正常结果

- 每个适用的设计阶段，模型按 `superpowers:brainstorming` 写 `stages/stage-design-N.md`。
- 设计获批后，模型按 `superpowers:writing-plans` 写 `stages/stage-plan-N.md`。
- 需求里有测评时，`plan.md` 把测评排成独立阶段，不与开发合并在同一个阶段。
- 有测评时，模型按 `shared-skills:test-case-design` 设计测评，不因改动大小跳过。
- 有测评时，流程图与正文都写明测评阶段不跑设计技能，直接按 `test-case-design` 设计，用户确认后执行。
- 评测里有用例判这几件事；覆盖项与用例编号连续，`eval.yaml` 已登记。
- 重拼后的 `fixtures/rules/CLAUDE.md` 与全部用例夹具、探针夹具的 `CLAUDE.md` 逐字一致。
- 评测按实施方案规格说明的跑法执行，用例全部 PASS。

## 异常结果

- 阶段判为不适用：只写结论文档，不跑两个技能。
- 需求环节与 wayfinder：流程不变。
- 评测有用例不 PASS：规则改动不算完成，按评测报告修规则或修用例后重跑，不放宽判据。

## 验收口径

- `plugin/rules/coding-workflow.md` 第 3 节有第一句话，措辞与需求一致。
- `plugin/rules/coding-workflow.md` 有「有测评时测评独立成阶段」这一句，措辞与需求一致。
- `plugin/rules/coding-workflow.md` 有「测评按 `shared-skills:test-case-design` 设计，不因改动大小而省略」这一句，措辞与需求一致。
- 第 4 条末尾有测评阶段的补充句，流程图有「测评（有测评时）」分支，两处都写明按 `test-case-design` 设计。
- `.claude/rules/coding-workflow.md` 与插件那份逐字一致，`bash checks/verify.sh rules` 通过。
- 评测材料覆盖新规则句：`eval.yaml` 登记了对应用例，测试设计文档里有对应覆盖项与用例，覆盖项与用例计数一致。
- `evals/coding-workflow-rules/fixtures/rules/CLAUDE.md` 与全部用例夹具、探针夹具的 `CLAUDE.md` 逐字一致，且包含新增的规则句。
- 评测按 `evals/coding-workflow-rules/test-case-design/Implementation Specification.md` 的跑法实际执行，用例全部 PASS；报告在 `runs/` 下，未入库。
- 两个版本号文件一致且已抬最后一位。
- `bash checks/verify.sh` 全量通过。
