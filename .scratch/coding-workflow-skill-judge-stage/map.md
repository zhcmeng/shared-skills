# coding-workflow-skill-judge-stage 地图

## Destination

把 `plugin/skills/coding-workflow/SKILL.md` 中 skill-judge 的用法改为改动后的一个后置阶段（只建一个 `skill-judge` 阶段、覆盖全部目标、需求环节问一次是否进行、排在全部开发阶段之后与测评阶段之前、通用子代理触发 `shared-skills:skill-judge` 并由同一子代理复审到没有问题），同时删除需求环节的现状核对/旧问题挑选与交付前复查等旧规则；另加「每个阶段处理完后提交一次版本（提交内容含 `.scratch/<effort>/` 的 map 与产物）作为一个新阶段」的规则。两项的决策全部定完，交接 `/shared-skills:coding-workflow` 走需求、设计与实施。本图只定决策，不改技能正文。

## Notes

- **起点（2026-12-27 用户提出）**：`coding-workflow` 现在的 skill-judge 用法分两处——需求环节按判据核对现状、出问题清单交用户挑选（第 4 节需求环节第 9 条），改动后再交付前复查（第 4 节「交付前复查」）。改动后要按最新版本再判一次，前面的核对等于白做。用户要求把 `shared-skills:skill-judge` 像 `shared-skills:test-case-design` 一样做成改动后的阶段，涉及 skill、规则等调整时新增一个阶段，用户可选跳过；`test-case-design` 也同样可跳过（最终定为两处都用需求环节一次询问）。
- **并入的新需求（2026-12-27 用户提出）**：每个阶段处理完后提交一次版本，提交内容包含 map 里的内容，并把它作为一个新阶段。决策票见 [每个阶段完成后提交版本的新阶段](issues/05-stage-commit.md)。它与 skill-judge 的决策在同一个 effort 下，决策定完后需求文档、`plan.md` 与阶段 3 设计一并更新。
- **已核实的现状（`plugin/skills/coding-workflow/SKILL.md`，版本 1.46.11）**：
  - 第 3 节总流程图：需求环节「技能类需求」分支下询问是否进行 skill-judge、修改已有技能按判据核对现状出问题清单；末尾有「交付前复查」一段。
  - 第 4 节需求环节第 9 条（技能类需求）：判断标准是「改动落在技能包内影响模型使用的文件（只排除 `README.md`）」；第 10 条询问是否进行测评；第 9 条里还有「修改已有技能：按判据核对现状出问题清单并交用户挑选」「新增技能：按创建用法创建」「设计与实施时按判据改」「不进行」分支。
  - 第 4 节「写 `plan.md`」：阶段类型五个取值（架构设计、高层设计、开发、测评、其它）；类型按主要动作判，涉及编码、技能调整的阶段算「开发」，不能标「其它」；只有检查、复查、准备、记录这类不产出交付物改动的阶段才用「其它」。
  - 第 4 节「交付前复查」：全部阶段执行完、交付前按 skill-judge 判据复查改动后的技能包；新引入的问题必须修掉、挑中的旧问题确认修好、未挑中的旧问题只记录不修、记入范围外；修完再复查。
  - 第 5 节「各阶段通用规则」只适用于架构设计、高层设计、开发三节；另有「测评」「其它」等段。
  - `plugin/skills/skill-judge/SKILL.md`：三种用法（创建新技能 / 编辑已有技能 / 审查已有技能）；评估流程七个组、报告格式、编辑时改动前后各跑一次；审查时跑 `scripts/check_links.py`。
- **可复用的先例**：
  - `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`：派单类参考文件的写法（派单、不符合项分拣、判据导出）。
  - `.scratch/builder-check-review/` 与 `.scratch/detailed-design-parallel-review/`：插件自定义 agent 实测事实、建图时逐题确认直接写入票 `## Answer` 的先例。
  - `.scratch/coding-workflow-skill-judge/`：旧技能类需求规则的来源（插件 1.45.18）；本次把其中几块改成后置阶段。
- **沿用既有约束**（根 `CLAUDE.md`）：主工作目录停在 `main` 分支（要开分支另开 worktree）；`plugin/` 下的文件会打包分发；草稿只放 `.scratch/`；技能自包含；改 `plugin/` 下内容后在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处同步抬版本号；推送前跑 `bash checks/verify.sh`；`shared-skills:skill-judge` 只调用、不修改。
- **提问方式**：建图时与用户逐题确认（共 18 题，含 3 次澄清与改定）。早期定过又改掉的方案（一个目标一个阶段、需求环节逐目标确认要不要、按目标或测试项「跳过某一个」、阶段类型先归「其它」与暂名「技能类优化」）以四张票的 `## Answer` 为准。
- **交接给 `coding-workflow`**：后续会话读本图 `Decisions so far` 与四张票的 `## Answer` 作为需求环节的直接输入；是否进行测评由需求环节按流程询问，本图不预设。

## Decisions so far

- [skill-judge 阶段的目标与触发](issues/01-targets-and-trigger.md)：目标为技能包、规则文件（`plugin/rules/` 与 `.claude/rules/`）、agent 提示词（`plugin/agents/*.md`）；原「技能类需求」判断改为按目标判断；需求环节问一次是否进行 skill-judge（默认进行）；删掉旧的现状核对清单、挑选旧问题、设计与实施按判据改、新增技能创建用法。
- [skill-judge 阶段的数量、类型、顺序与跳过](issues/02-stage-shape.md)：只建一个 `skill-judge` 阶段涵盖全部目标；新增阶段类型 `skill-judge`（第六类）；排在全部开发阶段之后、测评阶段之前；需求环节问一次「是否进行」一刀切，不按目标跳过。
- [skill-judge 阶段的执行：子代理、修复与复审](issues/03-execution.md)：一个通用子代理触发 `shared-skills:skill-judge` 审全部目标；主代理修复；`SendMessage` 同一个子代理复审到没有问题；新旧问题全部修；技能包七组全查，规则文件与 agent 提示词查适用条目；新增 `references/skill-judge-dispatch.md`。
- [旧规则删除、测评跳过与改动落点](issues/04-removals-and-touchpoints.md)：删需求环节的现状核对与清单、设计与实施按判据改、新增技能创建用法、交付前复查；测评仍在需求环节问一次（进行/不进行）；改 `SKILL.md` 与新增派发文件、抬两处版本号。
- [每个阶段完成后提交版本的新阶段](issues/05-stage-commit.md)：只加一条通用规则，不新增阶段、不改流程；每个阶段处理完后做一次本地 `git commit`，模型判断提交哪些文件，本次需求 `.scratch/<effort>/` 的地图、决策票与其它需求产物不得遗漏；不推送、不新增校验步骤；写入 `SKILL.md` 第 4 节总则。

## Not yet specified

## Out of scope

- 落地实施（改 `plugin/` 下文件、抬版本号、验证）：交接 `/shared-skills:coding-workflow` 流程执行，本图只定决策。
- 改 `plugin/skills/skill-judge/SKILL.md`：只调用它的判据与评估用法，不改它。
- 改 `plugin/skills/test-case-design/`、`plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、第三方 `superpowers` 与 `mattpocock-skills` 技能：不改，只引用。
- `plugin/hooks/`、普通代码、文档（`docs/` 等）：不算 skill-judge 目标，不进入 skill-judge 阶段。
- 按目标逐个建阶段、逐目标确认要不要、按目标或测试项「跳过某一个」：最终选择一刀切一次询问。
- 改 `evals/` 下的测评方案与测试项、跑测：由 `coding-workflow` 需求环节按流程询问是否进行测评，不在本图定。
