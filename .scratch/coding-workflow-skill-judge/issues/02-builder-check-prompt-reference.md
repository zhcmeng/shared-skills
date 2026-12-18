# builder-check-prompt.md 引用的定位

Type: grilling
Status: resolved

## Question

`SKILL.md` 的架构设计第 2 条、高层设计第 2 条、开发第 3 条三处引用 `builder-check-prompt.md`，都只给裸文件名；该文件实际在 `superpowers:brainstorming` 技能目录下（`.../skills/brainstorming/builder-check-prompt.md`），本技能包内没有这个文件。读不到它，三处技术检查就落不了地。改法取哪一种：

- A. 第 5 节节首导语写一次完整路径（`superpowers:brainstorming` 技能目录下的 `builder-check-prompt.md`），三处引用该说明。
- B. 三处各写一次「`superpowers:brainstorming` 技能目录下的 `builder-check-prompt.md`」。
- C. 其它写法。

## Answer

用户 2026-12-18 定：三处都写「用 `superpowers:brainstorming` 的 builder check 步骤（见本节开头）」，不出现文件路径与文件名；第 5 节开头写一次「技术检查借用 `superpowers:brainstorming` 的 builder check 步骤：派一个子代理，按该技能的说明做检查」。架构设计、高层设计两节不发起 brainstorming 的完整设计流程，只借用它的 builder check 步骤。