# 细化草稿

check_order(order_id: OrderId, amount: NonNegativeMoney, currency: Currency) -> CheckResult。
订单被拆成订单号、金额、币种，金额类型收窄为非负定点数。
