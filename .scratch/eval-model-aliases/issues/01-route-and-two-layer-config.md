# 路线与两层配置

Type: task
Status: resolved

## Question

评测配置的模型栏要改成跟随用户级模型配置，判官用 `opus`、被测用 `sonnet`。走哪条路线、配置放在哪几层？

## Answer

用户 2026-12-10 定：**路线甲**。

- 别名保持指向 `claude-opus-5`、`claude-sonnet-5`（cc-switch 的现有写法，换模型在 cc-switch 里改）。
- 组织级白名单 `C:\Program Files\ClaudeCode\managed-settings.json` 的 `availableModels` 加这两项（已加，`availableModelsMatch: exact`；用户随后手工移除了 `claude-opus-5-5`，两个别名不受影响）。
- VS Code 用户设置的 `claudeCode.environmentVariables` 整个移除，模型只由组织级 + 用户级两层控制。

实测（2026-12-10，各起一次一次性会话）：白名单加项后 `--model opus` 与 `--model sonnet` 都放行，实际使用的模型分别是 `claude-opus-5`、`claude-sonnet-5`；加项前两者都被静默换成 `claude-opus-5-5`。

cc-switch 转发核实（`proxy_request_logs`）：`claude-opus-5` → `glm-5.4`，`claude-sonnet-5` → `deepseek-flash`，正是「判官 glm-5.4、被测 deepseek-flash」的组合。
