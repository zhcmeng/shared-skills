# 详细设计技术检查两个审核子代理并发

## Destination

把开发阶段（详细设计）技术检查里 builder check 与 criteria-checker 两个审核子代理从线性先后改为并发执行的决策全部定完，交接给 `/shared-skills:coding-workflow` 流程走需求、设计、实施落地。本图只定决策，不直接修改任何技能正文文件。

## Notes

- **起点（2026-12-27 用户发现）**：`plugin/skills/coding-workflow/SKILL.md` 第 73 行流程图写「按原文规模分档做技术检查：builder check → criteria-checker → 用户批准」，第 165–166 行通则与 `plugin/skills/detailed-design/SKILL.md` 第 22 行按这个先后执行。开发阶段（详细设计）的技术检查有两个审核子代理：`superpowers:brainstorming` 原文的 builder check（派 fresh subagent 用 `builder-check-prompt.md` 模拟 builder 提问）与 `shared-skills:criteria-checker`（照 `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 派单、分拣）。两者都只读同一份 `stages/stage-design-N.md` 与依据文档、互不依赖，可以并发。
- **已核实的现状**：
  - `plugin/skills/coding-workflow/SKILL.md` 第 165 行：阶段 1、2 派 `criteria-checker`；开发阶段照 `superpowers:brainstorming` 原文的规模分档：原文不写设计文档的档位不做技术检查；写了设计文档的档位把 15 条详细层判据交 `criteria-checker` 核对；其中原文要求 builder check 的，照原文做 builder check。第 166 行：`criteria-checker` 只派一次核对，不符合项按分拣规则处理完后交用户批准；原文要求 builder check 的档位还须完成 builder check 原文的流程。
  - `superpowers:brainstorming` 原文：project 规模写完整 Written Design 并做 builder check（派 general-purpose subagent，用 `builder-check-prompt.md`）；small change 写短设计、不做 builder check。builder check 的问题分三堆（已回答的写进文档、Minor 主模型自己定并标注、Theirs 交用户），Theirs 在一条消息里先给用户，用户回答后更新文档再交出。
  - 提交 `617bb21` 已移除 `criteria-checker` 的复检：只派一次，不符合项分拣后交用户批准。
  - 顺序描述只在 `coding-workflow/SKILL.md` 第 73、165、166 行出现；`detailed-design/SKILL.md` 第 22、34 行只引用通则第 1 条、没写顺序；`criteria-checker-dispatch.md` 只管派 `criteria-checker` 的细则。
- **已定取舍（建图时与用户逐题确认，Q1–Q5 见票 01、02）**：
  - 只改开发阶段（详细设计）技术检查里两个审核子代理的先后；阶段 1、2 只有 `criteria-checker` 一个，不在范围。
  - 原文要求 builder check 的档位（写了完整 Written Design 的 project 档位）两个审核子代理同一条消息同时派出；小改档位（原文不做 builder check）与原文不写设计文档的档位照旧，不涉及并发。
  - 两边结果都回来后由主模型统一分拣、合并改文档；交用户分两步：先交 Theirs 问题与修改说明，用户回答后再交最终文档与修改清单请求批准；不重派、不复检。
  - 冲突照现有分拣规则处理，不另立新规则。
  - 改动落点只改 `plugin/skills/coding-workflow/SKILL.md` 第 73、165、166 行；其它文件不改。
- **沿用既有约束**（照 `builder-check-review`、`criteria-checker-code-check` 两张图）：第三方 skill 只引用，不重复、不覆盖、不修改；`plugin/` 下有实际变动时交付前在 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处同步抬版本号（按 `CLAUDE.md` 规则，对原有内容的修改抬最后一位）；主工作目录停在 `main` 分支；草稿只放 `.scratch/`。
- **提问方式**：grilling 每次只问一个问题，等用户回答再问下一个，每题给推荐答案。
- **交接给 `coding-workflow`**：后续会话读本图 `Decisions so far` 与两张票的 `## Answer` 作为需求环节的直接输入；是否进行测评、是否进行 skill-judge 由需求环节按 `coding-workflow` 规则询问，本图不预设。
- **相关资产**：`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/skills/detailed-design/SKILL.md`、`superpowers:brainstorming` 的 `SKILL.md` 与 `builder-check-prompt.md`（第三方插件缓存）、姊妹图 `.scratch/builder-check-review/map.md`、`.scratch/criteria-checker-code-check/map.md`。

## Decisions so far

- [两个审核子代理并发派发与结果合并](issues/01-parallel-dispatch-and-merge.md)：原文要求 builder check 的档位 builder check 与 `criteria-checker` 同一条消息同时派；两边都回来统一分拣合并改文档；先交 Theirs 问题、用户答后交最终文档请求批准；冲突照现有分拣规则；不重派不复检。
- [并发规则的落点与边界](issues/02-rule-placement.md)：只改 `plugin/skills/coding-workflow/SKILL.md` 第 73、165、166 行；`detailed-design/SKILL.md`、`criteria-checker-dispatch.md`、阶段 1、2 规则与 `superpowers:brainstorming` 不改；小改档位与阶段 1、2 不涉及并发。

## Not yet specified

## Out of scope

- 落地实施（改 `plugin/` 下文件、抬版本号、验证）：交接 `/shared-skills:coding-workflow` 流程执行。
- 阶段 1、2 的技术检查：只有 `criteria-checker` 一个审核子代理，无并发问题。
- 修改 `superpowers:brainstorming` 原文：第三方技能只引用不修改。
- 修改 `criteria-checker` agent 正文、各层判据文件、`criteria-checker-dispatch.md`：本图不改。
- 小改档位（原文不做 builder check）的技术检查：照旧只有 `criteria-checker`，不涉及并发。
- 测评落成与跑测：由 `coding-workflow` 需求环节按流程询问是否进行，不在本图定。
