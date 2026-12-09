# 缺少上层输入的草稿

详细设计要读取客户信用等级，并新增 customer_risk 表保存它。

调用 risk-service 的 risk_check 时还要传入 device_id，而 high-level-design.md 的通信协议里请求字段只有 order_id、amount、currency。
