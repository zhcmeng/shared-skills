# 主控制派单给核对资料的规则与移除复检

Type: grilling
Status: resolved
Blocked by: 02

## Question

`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 里怎么写「主模型（主控制）派 criteria-checker 时给哪些核对资料目录」，以及「收到 criteria-checker 的对不上反馈后主控制怎么处理」？

已定（建图时与票 02 结论，2026-12-27）：

- 核对资料目录（代码、skill 等）由主控制自行决定放哪些；给了 criteria-checker 就要核对匹配，对不上时直接文字反馈少了什么目录或文件；主控制再补。
- 给足核对资料是主控制的事，写进主控制的派单规则（即本票的 dispatch 文档）。
- 规则只落 `criteria-checker-dispatch.md`（与 agent 正文），三个设计技能「怎么用」与 `coding-workflow/SKILL.md` 不改。

要定的子问题：

1. **派单时给核对资料目录的规则怎么写**：dispatch 文档「派单」节第 10 行「代码根目录可选，给了才查」怎么改写——写清主控制按被审文档给核对资料目录（代码、skill 等）、放哪些由主控制自行决定，及措辞。
2. **收到对不上反馈后的处理**：主控制收到 criteria-checker 直接的文字反馈后怎么接——补核对资料后用 `SendMessage` 唤醒同一个 criteria-checker 还是重新派单；写进 dispatch 文档哪一节（「不符合项的分拣」一节怎么接）；是否要告知用户。
3. **复检衔接**：dispatch 文档「复检」节要不要写明复检沿用同一 agent 已有的核对资料目录（不重传）。

## Answer

2026-12-27 与用户逐题确认；需求文档核对时用户收窄范围（「本次就是单纯的让主控制给核对资料目录、移除复检，其他的一律不加」）。

1. **dispatch 文档派单节第 10 行改写**：`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 原「代码根目录可选，给了才查」改为：核对资料目录可选（代码、skill 等），按被审文档由主模型自行决定给哪些，给了才查。
2. **移除复检**：照 `superpowers:brainstorming` builder check 与主控制的交互方式——criteria-checker 只派一次；主模型对不符合项分拣（确属违反判据的按改法改，误报或越层不改并交代）后直接交用户批准，不再用 `SendMessage` 复检。连带改动：
   - `criteria-checker.md` 删「复检」节（第 68–70 行）；
   - dispatch 文档删「复检」节与标题里的「复检」，「不符合项的分拣」节保留；
   - `coding-workflow/SKILL.md` 第 165 行「按它做不符合项的分拣、复检与判据导出」改为「按它做不符合项的分拣与判据导出」；第 166 行「以 `判据核对通过` 为通过依据」的句子重写为：criteria-checker 派一次、不符合项分拣处理完后交用户批准，不再以 `判据核对通过` 为通过依据（`判据核对通过` 字样保留为 criteria-checker 的返回格式）；
   - 三个设计技能「怎么用」第 34 行「不符合项的分拣、复检与判据导出」改为「不符合项的分拣与判据导出」。
3. **其他一律不加**：不加「对不上反馈处理」一节，不加「补核对资料后用 `SendMessage` 继续本次核对」的规则；`SendMessage` 随复检一并去掉。
4. **改动落点**：`plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`。
