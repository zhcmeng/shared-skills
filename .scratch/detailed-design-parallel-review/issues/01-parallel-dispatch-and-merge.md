# 两个审核子代理并发派发与结果合并

Type: grilling
Status: resolved

## Question

开发阶段（详细设计）的技术检查现在有两个审核子代理：`superpowers:brainstorming` 原文的 builder check，与 `shared-skills:criteria-checker`。现状 `plugin/skills/coding-workflow/SKILL.md` 第 73 行流程图写「按原文规模分档做技术检查：builder check → criteria-checker → 用户批准」，两者先后线性执行。两者都只读同一份 `stages/stage-design-N.md` 与依据文档、互不依赖。

本票定：

1. 并发的触发条件与做法（哪些档位并发、怎么发出）。
2. 两份结果的合并处理顺序与文档修改。
3. 交用户的轮次。
4. 两边意见冲突时怎么定。
5. 改完文档后是否重派或复检。

### 已核实的现状

- `plugin/skills/coding-workflow/SKILL.md` 第 73 行流程图：「按原文规模分档做技术检查：builder check → criteria-checker → 用户批准」。
- 第 165 行「技术检查」通则：阶段 1、2 派 `criteria-checker`；开发阶段照 `superpowers:brainstorming` 原文的规模分档：原文不写设计文档的档位不做技术检查；写了设计文档的档位把 15 条详细层判据交 `criteria-checker` 核对；其中原文要求 builder check 的，照原文做 builder check。
- 第 166 行：`criteria-checker` 只派一次核对，不符合项按分拣规则处理完后交用户批准；原文要求 builder check 的档位还须完成 builder check 原文的流程。
- `superpowers:brainstorming` 原文：project 规模写完整 Written Design 并做 builder check（派 fresh general-purpose subagent，用 `builder-check-prompt.md`）；small change 写短设计、不做 builder check。builder check 的问题分三堆：已回答的写进文档、Minor 主模型自己定并标注、Theirs 交用户；Theirs 在一条消息里先给用户，用户回答后更新文档再交出。
- 原文「Don't hand over the document until the check is back」是针对用户交付的约束；并发时另一个审核子代理不是用户，不冲突。
- 提交 `617bb21` 已移除 `criteria-checker` 的复检：只派一次，不符合项分拣后交用户批准。
- 三门设计技能与 `criteria-checker` agent 正文不含两个子代理的先后描述。

## Answer

2026-12-27 建图时与用户逐题确认（Q1–Q5）。

1. **范围与触发条件**：只改开发阶段（详细设计）技术检查里两个审核子代理的先后；阶段 1、2 只有 `criteria-checker` 一个，不涉及并发。照原文规模分档：原文要求 builder check 的档位（写了完整 Written Design 的 project 档位），builder check 与 `criteria-checker` 同时派出（同一条消息里发出两个子代理调用）；原文不做 builder check 的小改档位、原文不写设计文档的档位照旧，不涉及并发。第三方 `superpowers:brainstorming` 只引用不修改。
2. **结果合并顺序**：等两份结果都回来，主模型一次处理。先把 builder check 的问题按原文分三堆（已回答的写进文档、Minor 主模型自己定并在文档里标注、只有用户能答的留作问题），再按分拣规则处理 `criteria-checker` 的不符合项（确属违反的按改法要点改、误报或越层的不改并写明依据），两边对文档的修改合并写进 `stages/stage-design-N.md`。不重派、不复检。
3. **交用户的轮次**：照 `superpowers:brainstorming` 原文的先后，只做一轮用户往返。第一步，一条消息把 Theirs 问题（builder check 提的、只有用户能答的）连同主模型自己定的事项清单、`criteria-checker` 不符合项的处理说明交用户；用户回答后，主模型把答案与余下修改一起落进文档。第二步把最终文档与修改清单交用户请求批准。Theirs 为空时跳过第一步，直接交批准。
4. **冲突处理**：不另立新规则，照现有分拣规则办——主模型逐条核实，确属违反判据的按判据改（判据是硬要求），builder check 的 Minor 由主模型自己定并在文档里标注、Theirs 交用户答；同一处两边说法不一致时按判据与依据定，并在给用户的修改清单里写明取舍与理由。
5. **改完文档后不重派、不复检**：沿用「`criteria-checker` 只派一次」与 builder check 原文「只一轮问题」的既有决策。
