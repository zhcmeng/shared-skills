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
