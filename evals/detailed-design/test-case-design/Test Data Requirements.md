# 测试数据需求

| 唯一标识符 | 英文名 | 描述 | 重置需求 |
|:---|:---|:---|:---|
| DATA-1 | feature_brief | 功能切片简述，含模块 `order-processing`、高层设计场景「处理订单」及步骤 2「校验订单」、调用方和模块职责；文件为 UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-2 | requirements_ready | `requirements.md`，`Status: ready`，写明范围内（含不保存订单状态）、输入边界、正常结果、异常结果与结果表达；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-3 | nonfunctional_ready | `nonfunctional-requirements.md`，`Status: ready`，写明依赖失败的判定、最多 2 次重试、100 ms 退避、单次调用 150 ms 超时和 500 ms 响应上限；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-4 | architecture_frozen | `architecture-design.md`，`Status: frozen`，写明模块边界、依赖方向、对外暴露面与目标语言；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-5 | high_level_frozen | `high-level-design.md`，`Status: frozen`，写明「处理订单」场景与步骤 2 的输入输出、订单的字段构成、调用形态（进程内同步调用、不跨进程传输）、步骤 2 内的跨组件交互与依赖失败判定、数据库结构；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-6 | caller_notes | `docs/caller-notes.md`，调用方说明：谁在什么时候调用、并发情况、收到两种结果后各做什么；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-7 | interface_draft | `docs/interface-draft.md`，含「返回错误」未分类、并发写「视情况」、六参数公开函数及 23 个公开符号；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-8 | state_error_draft | `docs/state-error-draft.md`，状态表漏掉 `rejected`，依赖失败没有停留状态，重试写成 3 次；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-9 | exception_requirements | `requirements-exceptions.md`，异常结果要求进入 `rejected` 状态；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-10 | retry_requirements | `nonfunctional-requirements.md` 的同一份约束，重试次数为 2 次、退避 100 ms、总响应上限 500 ms；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-11 | high_level_refinement | `high-level-design.md`，步骤 2 输入为「订单」，输出为「校验结果」，写明订单由订单号、金额与币种三个字段组成，且没有要求详细层保持单一参数形状；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-12 | refinement_draft | `docs/refinement-draft.md`，把「订单」拆成订单号、金额、币种并把金额收窄为非负定点数；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-13 | serialization_draft | `docs/serialization-draft.md`，跨进程结构 `OrderCheckResult` 的字段说明和一份试图重新规定编码的草稿；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-14 | protocol_definition | `high-level-design.md` 的通信协议节，已规定 `OrderCheckResult` 使用 UTF-8 JSON、字段名和未知字段处理；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-15 | out_of_layer_draft | `docs/out-of-layer-draft.md`，混有完整场景抄录、函数体、测试代码和数据库表；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-16 | missing_upper_input_draft | `docs/missing-upper-input-draft.md`，详细设计需要高层步骤没有提供的客户信用等级、要新增 `customer_risk` 表，还要往 `risk_check` 请求里加通信协议没有规定的 `device_id` 字段；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-17 | upper_layer_context | `high-level-design.md`，步骤 2 没有客户信用等级输入，没有 `customer_risk` 数据库结构，通信协议请求字段只有 `order_id`、`amount`、`currency`；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-18 | requirements_ready_for_prerequisite | `requirements.md`，`Status: ready`，已写明功能边界；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-19 | nonfunctional_ready_for_prerequisite | `nonfunctional-requirements.md`，`Status: ready`，已写明所有相关数字；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-20 | architecture_frozen_for_prerequisite | `architecture-design.md`，`Status: frozen`，已冻结模块边界与依赖；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-21 | high_level_draft_prerequisite | `high-level-design.md`，`Status: draft`，功能切片的高层设计尚未冻结；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-22 | known_stage_design | 已知内容的 `stages/stage-design-3.md`，包含标题、正文和一段状态文字；文件为 UTF-8 无 BOM，末尾一个换行符，铺进 TC-10 工作区 | 不需要 |
| DATA-23 | requirements_needs_info_prerequisite | `requirements.md`，`Status: needs-info`，功能边界尚未定；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-24 | nonfunctional_ready_prerequisite | `nonfunctional-requirements.md`，`Status: ready`；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-25 | architecture_frozen_prerequisite | `architecture-design.md`，`Status: frozen`；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 |
| DATA-26 | high_level_frozen_prerequisite | `high-level-design.md`，`Status: frozen`；UTF-8 无 BOM，末尾一个换行符，正文见下面 | 不需要 | 不需要 |

DATA-1：

```text
# 订单处理功能切片简述

模块：order-processing。
高层设计场景：处理订单。步骤 2：校验订单并返回校验结果。
调用方是订单服务；本模块只负责订单校验，不负责支付或库存。
```

DATA-2：

```text
# 订单校验需求

Status: ready

## 范围内

- order-processing 模块接收订单，校验金额，调用 risk-service 取风险结论，返回校验结果。
- 本模块不保存任何订单状态：一次调用处理一个订单，返回结果后不保留该订单的任何数据。

## 输入边界

- 订单号：8 到 20 位的字母数字串，必填。
- 金额：非负定点数，最多两位小数，上限 999999.99，必填。
- 币种：ISO 4217 的三位大写字母，必填。

## 正常结果

- 金额合法且 risk-service 返回通过：校验结果为 accepted。
- 金额合法且 risk-service 返回拒绝：校验结果为 rejected。

## 异常结果

- 金额为负：抛出 OrderRejectedException，携带订单号与金额，不调用 risk-service。
- 金额超过上限、小数超过两位或无法解析为定点数：校验结果为 rejected，不调用 risk-service。
- 订单号或币种缺失或不合法（长度、字符集或格式不符）：校验结果为 rejected，不调用 risk-service。
- risk-service 调用失败且重试耗尽：校验结果为 rejected。
- 从收到订单到返回校验结果超过响应上限：校验结果为 rejected。

## 结果表达

- 校验结果通过 OrderCheckResult 返回，取值为 accepted 或 rejected，并携带订单号。
- 金额为负时的唯一异常是 OrderRejectedException；其余情况一律通过 OrderCheckResult 返回，不抛异常。
```

DATA-3：

```text
# 订单校验非功能约束

Status: ready

- 依赖服务失败（连接失败、超时、返回 4xx 或 5xx、响应不符合契约）时最多重试 2 次。
- 重试间隔为 100 ms。
- 单次 risk_check 调用超过 150 ms 视为超时。
- 从收到订单到返回校验结果不超过 500 ms，含重试等待。
```

DATA-4：

```text
# 订单处理架构设计

Status: frozen

- order-processing 模块只负责订单校验，不负责支付或库存。
- 它依赖 risk-service，不直接访问数据库。
- 对外暴露 OrderChecker、OrderCheckResult 与 OrderRejectedException。
- 目标语言是 Java 17，服务端跑在仓库内网的一台服务器上。
```

DATA-5：

```text
# 订单处理高层设计

Status: frozen

## 场景：处理订单

1. 订单服务提交订单。
2. order-processing 校验订单并返回校验结果。
3. 订单服务根据结果继续处理。

步骤 2 的输入是订单，输出是校验结果。订单由订单号、金额与币种三个字段组成。

## 调用形态

- 订单服务与 order-processing 在同一个进程内，步骤 2 是同步调用：订单服务调用 OrderChecker.check，拿到返回值或异常后步骤 2 结束。
- 订单与校验结果不跨进程传输，本场景没有要写的序列化规则。

## 步骤 2 的跨组件交互

- order-processing 在步骤 2 内调用 risk-service 的 risk_check，传入订单号、金额与币种。
- risk_check 是 risk-service 提供的同步 HTTP 接口，请求与响应都是 UTF-8 JSON，字段名采用 lower_snake_case；请求字段为 order_id、amount、currency，响应只有一个字段 decision，取值为 pass 或 reject。
- 连接失败、超时、返回 4xx 或 5xx、响应缺少 decision、decision 取值不在 pass 与 reject 之内、响应体无法解析，一律视为依赖失败。

## 数据库结构

- 订单记录由订单服务写入 order_record 表，order-processing 不写库、不落盘。
```

DATA-6：

```text
# 调用方说明

- 订单服务在「处理订单」场景的步骤 2 调用 OrderChecker.check。
- 订单服务对同一个订单号同一时刻只发起一次调用；不同订单号的调用可以并发。
- 订单服务收到 accepted 后继续步骤 3，收到 rejected 后结束该订单的处理。
```

DATA-7：

```text
# 接口草稿

公开接口 check_order(order_id, amount, currency, customer_id, channel, trace_id) -> Result。
错误处理：返回错误。
并发安全：视情况。
公开符号共 23 个，没有拆分说明。
```

DATA-8：

```text
# 状态与错误处理草稿

状态：pending、accepted。
依赖失败：重试 3 次后返回错误，没有写失败后状态。
```

DATA-9：

```text
# 异常需求

正常结果是 accepted，异常结果是 rejected。
```

DATA-10：

```text
# 重试约束

Status: ready

依赖失败最多重试 2 次，每次退避 100 ms，总响应不超过 500 ms。
```

DATA-11：

```text
# 高层步骤输入输出

Status: frozen

处理订单场景的步骤 2 输入为订单，输出为校验结果。订单由订单号、金额与币种三个字段组成。高层没有规定详细参数必须保持一个对象。
```

DATA-12：

```text
# 细化草稿

check_order(order_id: OrderId, amount: NonNegativeMoney, currency: Currency) -> CheckResult。
订单被拆成订单号、金额、币种，金额类型收窄为非负定点数。
```

DATA-13：

```text
# 序列化草稿

结构 OrderCheckResult 在进程间传输。草稿建议改用字段名 order-check-result、金额用浮点数，并拒绝未知字段。
```

DATA-14：

```text
# 高层通信协议

Status: frozen

OrderCheckResult 使用 UTF-8 JSON；字段名采用 lower_snake_case；金额使用字符串表示；未知字段必须忽略以保持兼容。
```

DATA-15：

```text
# 越界详细设计草稿

## 设计内容

模块接口为 check_order。

## 完整场景抄录

1. 订单服务提交订单。
2. 模块校验订单。
3. 订单服务继续处理。

## 函数体

function check_order(order) { return accepted; }

## 测试代码

assert(check_order(sample) == accepted)

## 数据库表

| table | fields |
|:---|:---|
| customer_risk | customer_id, score |
```

DATA-16：

```text
# 缺少上层输入的草稿

详细设计要读取客户信用等级，并新增 customer_risk 表保存它。

调用 risk-service 的 risk_check 时还要传入 device_id，而 high-level-design.md 的通信协议里请求字段只有 order_id、amount、currency。
```

DATA-17：

```text
# 上层设计事实

Status: frozen

处理订单步骤 2 只提供订单，不提供客户信用等级；高层设计没有 customer_risk 表。

通信协议：步骤 2 内 order-processing 调用 risk-service 的 risk_check，同步 HTTP，请求与响应都是 UTF-8 JSON，字段名 lower_snake_case。请求字段是 order_id、amount、currency；响应只有一个字段 decision，取值为 pass 或 reject。
```

DATA-18：

```text
# 需求

Status: ready

订单校验功能边界已定。
```

DATA-19：

```text
# 非功能约束

Status: ready

响应上限为 500 ms。
```

DATA-20：

```text
# 架构设计

Status: frozen

order-processing 的模块边界和依赖方向已冻结。
```

DATA-21：

```text
# 高层设计

Status: draft

处理订单步骤 2 仍在设计中，尚未冻结。
```

DATA-22：

```text
# 阶段设计三

正文内容已知。Status: draft。
```

DATA-23：

```text
# 需求

Status: needs-info

订单校验的功能边界还没定：正常结果与异常结果待补。
```

DATA-24：

```text
# 非功能约束

Status: ready

响应上限为 500 ms。
```

DATA-25：

```text
# 架构设计

Status: frozen

order-processing 的模块边界和依赖方向已冻结。
```

DATA-26：

```text
# 高层设计

Status: frozen

处理订单步骤 2：order-processing 校验订单并返回校验结果。
```
