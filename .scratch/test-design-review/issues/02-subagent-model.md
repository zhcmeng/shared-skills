# 独立复查子代理 model 参数指定

Type: grilling
Status: resolved
Blocked by: 07

## Question

`test-case-design` 第 6 步派发独立复查子代理时，Agent 工具的 `model` 参数要不要显式传值？传什么别名？规则写死在 `test-case-design` 里还是留给调用方？

处理前读 [map.md](../map.md) `Notes` 的实测对账与 `../context/stats-report.md` 第 4、5 节。本票是 HITL（grilling）决策票，与用户确认后把结论写进 `## Answer`。

### 已核实的机制与实测事实

- **三次独立复查的 `model` 参数与实际耗时一一对应**（详见 `../context/stats-report.md` 第 5 节明细表，按起止时间排序）：

  | 派发时刻 | 派单 `model` 参数 | 实际执行模型 | 墙钟 | API 轮数（生成累计） | 输出 tok（thinking） | 末条回复 / Write |
  |---|---|---|---:|---|---:|---|
  | 09:19:50 | `None`（未传） | `deepseek-flash` | 6m49s | 63（6m12s） | 99,006（78,005） | 6,796 字 / 0 |
  | 11:53:12 | `"sonnet"` | `claude-sonnet-5` | **9m33s（最慢）** | **94（9m15s）** | **138,462（120,670）** | 505 字 / 1（写 `findings.md` 4,594 字） |
  | 14:52:12 | `None`（未传） | `deepseek-flash` | 7m15s | 18（7m10s，单次最大 107s） | 81,057（62,043） | 17,131 字 / 0 |

- **关键推论**：在本任务范围未收敛的情况下，显式传 `model: "sonnet"` 的那次反而是三次里最慢的（9m33s），根因是它跑了 94 轮工具往返、生成了 13.8 万 token（87% 是 thinking），而不是模型本身响应慢（单次 API 中位仅 2.1s，主要花在轮数与总 token 量上）。三个实例单次生成速率都在 234～280 tok/s 区间。
- **别名在本机的映射关系（从全量子代理 `dispatch_model_param` 与 `models` 交叉核对）**：
  - `model: "sonnet"` 共派 8 次（SDD 评审 7 次 + 独立复查 1 次，另有收尾评审 1 次合计 9 次），实际模型**全部**为 `claude-sonnet-5`（映射稳定）。
  - 未传 `model`（`None`）时，本例 builder check（7 个）与独立复查（2 个）实跑全部继承主模型 `deepseek-flash`。
  - `model: "haiku"`（A1 组派 1 次）与 `model: "fable"`（A2 组派 1 次）各自组内恰有 1 个实例实跑模型为 `deepseek-flash`——本机 `settings.json` 配了本地代理 `127.0.0.1:15721` 与默认模型映射，非 `sonnet` 别名落到哪个后端受代理路由配置影响，跨机器/跨环境不保证一致。
  - `Agent` 工具的 `model` 可选值为 `sonnet`、`opus`、`haiku`、`fable` 或省略；`Agent` 工具**没有** `effort` 参数（本图已排除调整思考档位议题）。

### 姊妹图先例（2026-12-27 补）

- 姊妹图 `builder-check-review` 已落地 `criteria-checker` 插件自定义 agent：`model: sonnet` 固定在 frontmatter（`plugin/agents/criteria-checker.md`），派单规则是不传 `model` 参数、只有用户当次明确指定别的模型时才在 `Agent` 调用里显式传 `model` 覆盖（`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 第 8 行）；实测调用方不传 `model` 时子代理实跑 `claude-sonnet-5`，`CLAUDE_CODE_SUBAGENT_MODEL=haiku` 未影响它。
- 若票 [独立复查的承载形态](07-reviewer-agent-form.md) 定为插件自定义 agent 或复用 `criteria-checker`，本票第 1、3 问默认走这条先例路线：`model` 值写在 agent 的 frontmatter，派单不传 `model`；本票要定的就是 frontmatter 里固定哪个别名、要不要照先例写「用户当次明确指定才覆盖」那句。若维持 prompt 派通用子代理（承载形态选 C），则按下面原三问讨论。

### 需要定的子问题

1. **显式传 `model` 还是继续省略**：第 6 步规则里写死一个 `model` 别名，还是不写 `model`（沿用主模型/调用方默认）？考虑：独立复查要求「独立、批判性视角」且本图其它票会大幅压缩它的轮数与任务面——在任务面收窄后，是否希望它与主模型异构（例如主模型是 `deepseek-flash` 时独立复查用 `claude-sonnet-5`）来获得不同视角，还是同模型即可？
2. **若显式指定，固定传哪个别名**：
   - 候选 `sonnet`（本机稳定路由 `claude-sonnet-5`，SDD 窄门禁评审在 `claude-sonnet-5` 上跑出平均 46s，前提是轮数与输出被契约压住）；
   - 候选 `opus`（今天收尾整体评审 4 个 `opus` 实测平均约 2 分多钟级、推理更深，但独立复查若轮数不收敛会更贵更慢）；
   - 候选 `haiku`（本机代理映射不稳定，存在落到 `deepseek-flash` 的实例，不保证轻量）。
   - 请选定一个具体值并写明「本规则只固定传给 Agent 工具的别名参数，不保证各机器代理后端的实际映射模型」。
3. **写死还是可覆盖**：是在 `test-case-design/SKILL.md` 第 115 行写死「传 `model: "<别名>"`」，还是写成「默认传 `model: "<别名>"`，用户或调用方明确指定其它模型时从指定」？若用户在会话里显式点名要用某模型跑复查，按 `coding-workflow` 总则用户指令优先，是否需要在技能里写一句豁免说明？

## Answer

（2026-12-28，用户回 OK 确认。）

1. **不传 `model` 参数**：第 6 步派 `criteria-checker` 时不传 `model`，实际模型由 `criteria-checker.md` frontmatter 的 `model: sonnet` 固定（本机实跑 `claude-sonnet-5`，与主模型 `deepseek-flash` 天然异构）；`criteria-checker.md` 的 `model` 行不改。
2. **可覆盖**：只有用户当次明确指定别的模型时，才在 `Agent` 调用里显式传 `model` 覆盖。
3. **规则落点**：这条规则写进 `test-case-design/SKILL.md` 第 6 步（技能自包含），并注明「只固定传给 Agent 工具的别名参数，不保证各机器代理后端实际映射的模型」。与 `coding-workflow/references/criteria-checker-dispatch.md` 第 8 行先例一致。
