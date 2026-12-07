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
