# 阶段 7.1 完成记录里的模型更正

Type: task
Status: resolved

Blocked by：无（03 已 resolved）

## Question

把这一批跑测实际用的模型写对。只写进阶段 7.1 的完成记录，不改设计文档。

用户 2026-12-10 定：**设计文档不记模型选用。** `evals/coding-workflow-rules/test-case-design/` 下的七份文档不写用哪个模型，用哪个模型是落成和跑测那一步的事。这几份文档里现在也没有任何模型名。原计划往 `Decision Basis.md` 加一条记模型变更的决策，不做。

要做的：在 `.scratch/coding-guidance-skills/plan.md` 阶段 7.1 的完成记录里写「已知情况」，照前几个阶段完成记录里「已知情况」的写法，写清三件事：

- r17、r18 两批的判官实际是 `deepseek-flash`。配置里写的 `glm-5.4` 被 cc-switch 转成了 `deepseek-flash`，与被测是同一个模型，这两批结果不作验收依据。
- 验收用的是改成别名之后的那一批：配置里判官写 `opus`、被测写 `sonnet`。实际用的两个模型取自 `result.json` 的判官模型与 cc-switch 的请求记录。
- r16 那一批模型被传成 `sonnet` 的原因：环境变量 `ANTHROPIC_MODEL`，来自 VS Code 插件的配置，已移除。

这份完成记录与 [阶段 7.1 收尾](07-close-stage-7-1.md) 写的是同一处，两张票一起做。

## Answer

在 `.scratch/coding-guidance-skills/plan.md` 的阶段 7.1「结论来源」引用块后加了「已知情况」，写四件事：

- r17、r18 两批的判官配置写的是 `glm-5.4`，cc-switch 把它转成了 `deepseek-flash`，与被测同模型，两批不作验收依据。
- 验收批次用别名：判官 `opus`、被测 `sonnet`。实际模型看**会话记录里的模型名**——这里与票面原来的说法不同：`result.json` 只记配置里写的别名，记不了实际用的模型。验收批次是被测 `claude-sonnet-5`、判官 `claude-opus-5`。
- r16 那一批模型被传成 `sonnet`，来源是环境变量 `ANTHROPIC_MODEL`（VS Code 插件的配置），已移除。
- 补了第四条：r28 之前各批会话带着本机个人规则；r28 起运行目录放到用户主目录外，验收批次的会话里只有工作区自己的 `CLAUDE.md`。

设计文档没动：`evals/coding-workflow-rules/test-case-design/` 下七份文档里没有任何模型名。
