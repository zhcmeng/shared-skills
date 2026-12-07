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
