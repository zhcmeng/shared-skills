# 地图：test-case-design 的判据判实质规则

Label: wayfinder:map

## Destination

修 `plugin/skills/test-case-design/` 的设计规则：按这门技能设计出的判据，判被测技能要求的那件事有没有做到（按产物形态判：工作区状态、会话记录里的工具调用、生成的文档），不把「回复里必须说出某句话」当判据。同步修改 `evals/test-case-design/` 这套本技能的测评，全量跑测，以跑测结果为准。改完抬插件版本号。

## Notes

- 范围：`plugin/skills/test-case-design/`（`SKILL.md` 与 `references/`）与其测评 `evals/test-case-design/`；版本号在 `plugin/.claude-plugin/plugin.json` 与根 `.claude-plugin/marketplace.json` 两处一起抬。
- 不动：`evals/coding-workflow-rules/` 下任何文件（那批测的是 coding-workflow 技能，交接文件划出边界，不重跑、不改）；`plugin/skills/coding-workflow/`；已安装副本（插件缓存与 `~/.claude/skills/skill-upper/`）。
- **已确认的根决策**（2026-12-16 用户定）：
  - **原则用宽版**：判据判被测技能要求的那件事有没有做到，按产物形态判——工作区里文档的状态与内容、会话记录里的工具调用、生成的文档；回复有没有复述不单列判据；只有技能本身要求的就是「向用户说明/报告」时，回复内容才算判据；析取写法（「产物 X 成立，或回复里明确说明 Y」）必须有产物路径，不能只有回复这一条路径。
  - **验收按测评来**：只修改本技能的测评（`evals/test-case-design/`），全量跑，以跑测结果为准。
  - **测评设计按 `shared-skills:test-case-design` 技能走正式流程**，不手拟用例。
  - `references/评测方案/skill-up/方案说明.md` 第 116 行旁补一句「判据也不要求被测回复里出现某句话」，指向主规则，不复制全文。
- 版本号：两批共用 1.45.16（并行会话已从 1.45.14 抬到 1.45.16，未提交）；本批核对两处，不再抬号（2026-12-16 用户定）。本批在并行会话的未提交工作区上直接改本任务文件，不改版本号文件，不自动提交。
- 提交与否由用户决定；提交信息不加 AI 署名。
- 术语：本仓库没有 `GLOSSARY.md`；本次涉及的词（判据、预期结果、判据落在哪一层、被测回复）在技能与需求里叫法一致，暂不建。
- 交接来源：`C:\Users\GameZ\AppData\Local\Temp\handoff-test-case-design-substance-judging.md`（2026-12-16 上一会话）。
- 证据：TC-15 单跑 6/6 PASS（`evals/coding-workflow-rules/runs/2026-12-16-0903-debug/`）；TC-19 单跑 PASS（`evals/coding-workflow-rules/runs/2026-12-16-0906-debug/`）。两条的原判据把「回复里说明/写明」当必要条件，模型实际行为对、回复没复述，判 FAIL。
- 现状事实：技能里目前没有「判据不得要求回复措辞」这类规则（`grep 回复` 在技能目录下零命中）；「判据落在哪一层」两个取值都不覆盖「回复里说了什么」；`evals/test-case-design/` 现有 14 条用例与六份设计文档，TC-11 自检类用例埋了四类问题，没有「判据要求回复措辞」这一类。

## Decisions so far

- [宽版原则落在哪几处、与现有规则怎么衔接](issues/01-substance-rule-placement.md)：改三处——`SKILL.md` 第 6 步自检、文档模板第四节「预期结果」栏加第四条写法规矩、「判据落在哪一层」栏补一句；方案说明补一句指向主规则；不加机械断言；新规则与现有三条并列、不合并。
- [现有测评判据的同步边界](issues/02-existing-eval-criteria-sync.md)：只改 TC-1 的「回复里没有执行测试……」一条为判会话记录与工作区，其余「说明/报告/询问」类判据保留；设计文档 43 条全过一遍、只改冲突条目；按技能顺序走（第 3 步补覆盖项 → 第 4 步改判据与新增用例 → 第 6 步重算覆盖率）；新增一条独立自检类用例，不动 TC-11。
- [全量跑测的验收口径](issues/03-verification-and-acceptance.md)：按方案说明第四节——四份配置全量 14 条、正式验收三遍、非 PASS（含 ERROR）即停、修完重跑三遍；本次影响全部用例，直接进正式验收不跑调试；产物放 `runs/` 不入库；改完跑 `check_landing.py` 并人工核对。

## Not yet specified

（空。三张票已全部解决，雾已清空。）

## Out of scope

- `evals/coding-workflow-rules/` 下的 41 条用例、六份测试设计文档加第七份实施方案、夹具、`eval.yaml`：那批测的是 coding-workflow 技能，本次不改、不重跑。
- `plugin/skills/coding-workflow/`：本技能之外。
- 已安装副本：插件缓存与 `~/.claude/skills/skill-upper/` 不动，由用户之后通过插件安装。