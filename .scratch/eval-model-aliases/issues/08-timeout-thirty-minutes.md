# 超时取半小时

Type: task
Status: resolved

## Question

skill-up 评测的超时统一取半小时（1800 秒）。用户 2026-12-10 先提出 10 分钟，看过实际用时后改成半小时。

**本批不用改。** `evals/coding-workflow-rules/eval.yaml` 第 80 行写的就是 `cases.defaults.timeout_seconds: 1800`，33 条共用，没有哪条单独写。

**超时怎么起作用**（skill-up 源码 `internal/evaluator/evaluator.go`）：

- 它是一整条用例的总时间：被测会话加判官判定共用这一个额度。
- 超了记 ERROR，不是 FAIL。
- skill-up 的默认值是 300 秒，配置里不写这个字段时才用默认值。
- 判官另有一个可选的 `timeout_seconds`，只管判官的一次判定；本批没配。

**本批实际用了多久**（`evals/coding-workflow-rules/runs/` 下的跑测记录；被测 `deepseek-flash`）：

- 历史 1114 次有记录的运行（r1 到 r19）：超过 600 秒的 24 次，超过 1800 秒的 0 次。最慢的两次是 TC-10 的 1781 秒（r6 第 2 遍）和 1687 秒（r4 第 1 遍）。
- 近期 5 遍（r18 三遍、r19 两遍，共 165 次）：被测用时中位数约 70 秒；判官是 `glm-5.4` 时（r19），判官用时中位数约 74 秒、最长 287 秒；超过 600 秒的 3 次，是 TC-32 的 939 秒、744 秒和 TC-25 的 705 秒。
- 半小时盖住了到目前为止的每一次，最慢的一次离上限差 19 秒。

**其余 9 个评测现在的取值**（2026-12-10 查；这些评测在这个工作目录里没有跑测记录）：

| 取值 | 有几处 | 在哪 |
|:---|---:|:--|
| 1800 秒 | 77 处 | 7 个评测的配置文件（architecture-design、detailed-design、high-level-design、language-idioms、nonfunctional-requirements、requirements-doc、translate-docs），其中 6 个评测的用例文件 64 处，`plain-language` 的 6 条用例 |
| 600 秒 | 14 处 | `plain-language` 11 处（2 份配置加 9 条用例），`token-counter` 2 份配置，本批的探针配置 1 处 |
| 3600 秒 | 2 处 | `detailed-design` 的 TC-1，`language-idioms` 的 TC-12 |

**与此前约定的关系**：用户 2026-12-09 定过「新配置不写这个字段、用默认 300，存量一律不改」，记在「分工清理」地图的 [配置值在生成阶段怎么估准](../../skill-up-test-case-design-adaptation/issues/14-config-values-at-generation.md)。本票把其中「新配置用默认 300」改成「写 1800」。那条约定只记在那张票里，哪份技能文档里都没有。

**已定（用户 2026-12-10）**：

- 超时取 1800 秒。本批已经是这个值，配置不用改。
- 其余 9 个评测先不动：600 的 13 处和 3600 的 2 条用例都保持原样，等以后再说。

**还没定的**：

- 「新配置的超时写 1800」这条规则写在哪。建议跟模型那条规则放在一起，写在 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`。哪份技能文档里都没有这条时，新配置可能不写这个字段，按默认 300 秒跑。

## Answer

- 规则写进 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 第五节「超时取半小时」（用户 2026-12-10 定）：`cases.defaults.timeout_seconds` 写 1800；一条用例的总时间（被测加判官共用）；超了记 ERROR；判官可选的 `timeout_seconds` 没单独需要时不配；不为个别用例单独放宽。为什么取这个量级，文档里只写方向（多轮对话加判官判定会到几十分钟）；本机实测数字（超 600 秒的 24 次、最慢 1781 秒）只留在本票，不进分发出去的技能文档（用户 2026-12-10 定：其他使用者会拿到这份文档，本机数据对他们不可迁移）。
- 本批不用改，其余 9 个评测保持原值。
- `bash checks/verify.sh test-case-design` 通过。
- 旧约定「新配置不写这个字段、用默认 300」记在 [配置值在生成阶段怎么估准](../../skill-up-test-case-design-adaptation/issues/14-config-values-at-generation.md)，已在那张票的 Comments 里注明被本票覆盖。
