# coding-workflow-skill-judge 地图

## Destination

coding-workflow 的技能类需求规则与阶段类型通用判断已交付（插件 1.45.18）；接着修掉交付前复查留下的两条旧问题，使技能正文的引用可定位、重复内容收敛。两条都修完并确认，本 effort 收尾。

## Notes

- 本 effort 的流程文档与历史记录都在 `.scratch/coding-workflow-skill-judge/`；不新建 effort 目录。
- 旧问题来源：上一次交付前复查的报告，已记在 `requirements.md` 的「范围外」两行。
- 决策票按 `docs/agents/issue-tracker.md` 的本地 Markdown 约定：`Type:`、`Status:`、`Blocked by:`，答案写进 `## Answer`。

## Decisions so far

- [阶段类型的判断条件](issues/01-stage-type-criteria.md)：阶段类型改用通用条件，涉及编码、技能调整的阶段算「开发」；「其它」只留给四类之外。
- 技能类需求规则与阶段类型通用判断已实施并交付：提交 `ea6d5a8`，插件 `1.45.18`，交付前复查四轮无新引入问题。
- [builder-check-prompt.md 引用的定位](issues/02-builder-check-prompt-reference.md)：三处改为引用 `superpowers:brainstorming` 的 builder check 步骤（见第 5 节开头），不写文件路径；架构设计、高层设计不整段调用 brainstorming。
- [产物与设计说明的重复](issues/03-duplicated-content.md)：删产物表、保留产物树（产出者并入树行）；三段设计说明维持逐节写全，只精简措辞。

## Not yet specified

## Out of scope