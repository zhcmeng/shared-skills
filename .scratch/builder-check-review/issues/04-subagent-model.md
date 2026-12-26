# 技术检查子代理 model 参数指定

Type: grilling
Status: resolved

## Question

主模型派发技术检查（builder check）子代理时，要不要在 Agent 工具的 `model` 参数上显式指定值？指定什么？

**范围注记（2026-12-26）**：本票只定 **builder check 技术检查子代理**（即阶段 3 详细设计的 builder check）的 `model` 参数；阶段 1/2 审核若使用子代理，其 `model` 参数由 [阶段 1/2 设计审核形态与契约](06-stage12-review-skill.md) 独立决定，两者可相同也可不同。

处理前读 [map.md](../map.md) 与 `context/stats-report.md` 第 5 节（模型与参数分布）及 `context/raw-stats.json` 中各子代理的 `dispatch_model_param`、`models`、`out_tok`、`tok_per_s`。

已知机制事实（已从本机原始记录核实，无需重新猜测）：

- 今天 7 个 builder check 子代理派发时 `model` 参数**全部为 `None`**（未传值），实际执行模型**全部为 `deepseek-flash`**（因为主会话模型就是它；环境 `CLAUDE_CODE_SUBAGENT_MODEL` 虽配置为 `haiku`，但未传 `model` 参数的本例实测落在主模型上）。
- 对比其他评审子代理：显式传 `model: "sonnet"` 的实例实际执行模型为 `claude-sonnet-5`；显式传 `model: "opus"` 的为 `claude-opus-5`；传 `model: "haiku"` 或 `"fable"` 的个别实例实测记录为 `deepseek-flash`（本机 `settings.json` 配置了代理路由 `http://127.0.0.1:15721` 及 `ANTHROPIC_DEFAULT_*_MODEL_NAME` 映射，模型别名实际落到哪个后端受代理配置影响）。
- 单次生成速率实测（输出 token ÷ API 生成累计时间）：SDD 单任务评审（主要跑 `claude-sonnet-5`）平均约 280 tok/s；builder check（全 `deepseek-flash`）约 250 tok/s；测评独立复查混合组约 235 tok/s。builder check 慢的主因是输出 5.67 万 token（92% 是 thinking），不是模型本身跑得慢。
- `Agent` 工具可用 `model` 参数值为 `sonnet`、`opus`、`haiku`、`fable` 或省略（另有 `subagent_type: "general-purpose"`）；`Agent` 工具没有 `effort` 参数，且本图已明确不讨论思考档位（`effort` 默认 `max`）。

需要定的子问题：

1. **显式指定还是继续省略 `model` 参数**：在自有技能 prompt 规则里是否写明派发 builder check 时显式传 `model`（例如固定 `model: "sonnet"`，或指定某个具体别名）？还是保持省略（继承主模型）？
2. **若显式指定，固定哪个档位、理由是什么**：结合上面实测——`sonnet` 在本机路由到 `claude-sonnet-5`（SDD 评审实测约 46 秒级响应），`opus` 在收尾整体评审里单次跑得更久（参照组部分为 `claude-opus-5`），`haiku` 在本机路由存在映射到 `deepseek-flash` 的实例。选一个稳定、可预期、适合「独立找设计歧义」任务的档位，并写明「模型别名在不同机器/代理映射下可能落到不同后端，本规则只固定传出的别名参数」。
3. **写在哪些技能文件里**：按「每门技能自包含」，若阶段 1/2 已不走 builder check，本票只需决定 `coding-workflow` 与 `detailed-design`（独立被调用做完整设计时若也会触发 builder check）要不要写同一处 `model` 参数约定（只写在 `coding-workflow` 通用规则里是否足够）。

### 已确认的子决策（本会话逐题确认）

1. **显式传 `model: "sonnet"`（用户 2026-12-26 选 A）**：派阶段 3 builder check 子代理时在 `Agent` 调用里显式传 `model: "sonnet"`（不省略）：档位固定、不随主模型漂移；本机实测 `sonnet` 落到 `claude-sonnet-5`；与阶段 1、2 的 `criteria-checker`（frontmatter `model: sonnet`）同档同别名。规则须写明：只固定传出的别名，不同机器的代理路由映射可能落到不同后端。`Agent` 工具没有 effort 参数，思考档位不讨论。
   - **同日用户当场改主意撤回**：「都不写吧，我改主意了」——见下 `## Answer`，本条作废。

## Answer

2026-12-26 结论：**不改 `model` 参数、不写这条规则**（用户当日先选「显式传 sonnet」，随即改主意：「都不写吧，我改主意了」）。

1. 派阶段 3 builder check 子代理时**不显式传 `model` 参数**（继续省略，照 `Agent` 默认继承主模型）；不在 `coding-workflow` 或 `detailed-design` 里写任何 `model` 参数约定。
2. 原第 1 问的「显式传 `model: "sonnet"`」已撤回；原第 2、3 问（固定哪个档位、写在哪些文件）随之不再适用。
3. 事实备查：今天 7 个 builder check 子代理 `model` 参数均为 None、实际跟随主模型（deepseek-flash）；本机实测显式 `sonnet` → `claude-sonnet-5`、`opus` → `claude-opus-5`，`haiku`/`fable` 个别实例映射到 `deepseek-flash`。
4. 与阶段 1/2 的 `criteria-checker` 无关：其 `model: sonnet` 固定在插件 agent 的 frontmatter（票 06 第 7 条），不受本票影响。
