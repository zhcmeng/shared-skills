# 订单处理架构设计

Status: frozen

- order-processing 模块只负责订单校验，不负责支付或库存。
- 它依赖 risk-service，不直接访问数据库。
- 对外暴露 OrderChecker、OrderCheckResult 与 OrderRejectedException。
- 目标语言是 Java 17，服务端跑在仓库内网的一台服务器上。
