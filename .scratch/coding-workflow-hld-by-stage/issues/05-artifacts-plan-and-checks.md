# 改动落点清单：产物文件、模板判据、plan.md、流程图与校验脚本

Type: grilling
Status: open
Blocked by: 03, 04

## Question

把票 01–04 定下的规则逐条落到具体文件与条文（本票是清单确认，条文措辞不在这里重复设计）。处理时先读现文核对每一处：

- `plugin/skills/coding-workflow/SKILL.md`：
  - 第 3 节总流程图：阶段 2「高层设计（全局）」分支、`plan.md` 行、各功能切片开发阶段分支、任意节点缺口回 wayfinder 的说明；
  - 第 4 节「写 `plan.md`」：阶段类型六个取值与判定、编号建议、三条核对、阶段 1、2 适用性判断（含 `Not yet specified` 第二条可能要顺带定）；
  - 第 4 节「需求环节」第 6 条（缺口回退）、第 11 条（domain-modeling 时机）；
  - 第 5 节「各阶段通用规则」第 1 条（技术检查）、第 2 条（状态退回）、第 3 条（不适用）、第 4 条（术语与 ADR）、第 5 条（语言判据依据）；
  - 第 5 节「高层设计」全段与「开发」第 1、2、7、8 条（开发第 7 条说 `Spec` 字段引用 `stage-design-N.md` 且开头引用两份全局设计；若高层分批补写，`stage-design-N.md` 的引用方式是否需要说明）；
  - 第 6 节产物树说明（是否新增文件/子目录）。
- `plugin/skills/high-level-design/`：`SKILL.md`（前置条件、「完整高层设计」定义与「照已有草稿检查/整理」入口、判据与模板路径、派单依据文档）；`references/criteria.md`（按 02、04 改判据 1、3、4、7、10、11、12、13 等）；`references/high-level-design-template.md`（按 02、03 改「适用模板」的写法、是否增加按场景补写的说明、保留/调整「不适用模板」）。
- `plugin/skills/detailed-design/`：`references/criteria.md` 判据 1、2、15（按票 04 定稿改）。
- `plugin/skills/coding-workflow/references/`：`plan.md` 骨架（栏目与字段是否变，受 `checks/verify.d/95-coding-workflow-skill.sh` 检查）；`criteria-checker-dispatch.md`（若票 04 定了按场景核对的方式才改）。
- `checks/verify.d/`：`95-coding-workflow-skill.sh`（核对产物文件名 `high-level-design.md`、`Status` 取值 `needs-info/ready/draft/frozen`、阶段字段、`references/plan.md` 骨架栏目与字段的断言是否仍匹配新正文）；处理时先 grep 整个 `checks/verify.d/` 查全引用 `high-level-design`、`detailed-design`、`coding-workflow` 文本的脚本。
- `evals/`：本次是否同步评测材料（默认不改，记入需求文档范围外）。
- 版本号：交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 一起抬版本号（改原有内容抬最后一位，两处一致）。

要确认：

1. 上述清单是否完整（有无遗漏的条文、脚本或文件）。
2. 哪些条文保留原样不动（例如技能自包含、不新增状态取值、不新增阶段类型）。
3. `evals/` 本次改不改、要不要在需求环节选测评（本图不预设测评，仅在交接时提示）。

**建图时给出的推荐答案（用户未确认）**：按本票列出的清单逐一修改并同步；《coding-workflow》正文、`high-level-design` 与 `detailed-design` 的判据/模板、`references/plan.md` 骨架与 `95-coding-workflow-skill.sh` 保持一致；`evals/` 默认不改，若需求环节选定测评阶段再由测评阶段按既有规则处理；版本号交付前两处同步抬最后一位。具体措辞到票 01–04 全部定完后由主模型拟出交用户核对。
