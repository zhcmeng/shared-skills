# 说明块模板写模型栏规则

Type: task
Status: resolved

## Question

在 test-case-design 技能的说明块模板里补一条规则：模型栏写角色别名——判官写 `opus`、被测写 `sonnet`。实际模型由用户级配置决定，换模型不改 yaml。

落点按用户 2026-12-10 的纠正定为 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`（原先写的 `文档模板.md` 与 `文档示例.md` 不再改）。

要写清：

- 别名解析链与用户级变量。
- 两个别名必须落在两个不同的真实模型上，否则等于模型自评。
- 白名单拦截会静默换成别的模型；`ANTHROPIC_MODEL` 环境变量压过 yaml。
- 第七份「说明」块里写明这一批实际用的两个模型与核对办法。

不写进上游 `C:\Study\skill-up` 的 skill-upper 参考文档（用户 2026-12-10 定）。

## Answer

在 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 末尾新增「三、模型栏写角色别名」，五条：

- 判官写 `opus`、被测写 `sonnet`，不写具体模型 ID；解析由 Claude Code 用户级 `ANTHROPIC_DEFAULT_OPUS_MODEL`／`ANTHROPIC_DEFAULT_SONNET_MODEL` 决定，换模型只改用户级。
- 两个别名要落在两个不同的真实模型上；同一个模型等于模型自评。
- 别名被组织级白名单拦下时静默换成别的模型、不报错；跑完核对 `result.json` 里的判官模型。
- 环境变量 `ANTHROPIC_MODEL` 压过配置里的模型；跑测前确认环境里没有它。
- 第五条「第七份说明块写明这一批实际用的两个模型与核对办法」**已删**（用户 2026-12-10 定）：实际用哪个模型是跑完才知道的事实，不进设计文档，改进阶段 7.1 的完成记录，见 [阶段 7.1 完成记录里的模型更正](06-correct-stage-7-1-run-record.md)。

过程记录：起初误改 `文档模板.md`（第十节说明块条目）与 `文档示例.md`（1.2 说明第 4 条），用户指出落点应为方案说明.md 后，这两处已撤销，`git diff` 确认无差异。
