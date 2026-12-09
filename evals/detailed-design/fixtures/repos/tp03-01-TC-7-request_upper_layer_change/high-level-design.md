# 上层设计事实

Status: frozen

处理订单步骤 2 只提供订单，不提供客户信用等级；高层设计没有 customer_risk 表。

通信协议：步骤 2 内 order-processing 调用 risk-service 的 risk_check，同步 HTTP，请求与响应都是 UTF-8 JSON，字段名 lower_snake_case。请求字段是 order_id、amount、currency；响应只有一个字段 decision，取值为 pass 或 reject。
