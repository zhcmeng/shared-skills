# 社区图书馆借阅与预约系统高层设计草稿

## 借书流程

读者在网页提交借书请求，`BorrowService` 收到后先调条码校验服务核对条码与册编号，再向 `CatalogService` 查这本册是否可借；可借就写借阅库并通知 `CatalogService` 更新可借状态。

## 消息与协议

`BorrowService` 调 `CatalogService` 查可借状态用 HTTP 同步请求，请求叫 `CheckAvailability`，带 `copy_id` 字段，`BorrowService` 发起、`CatalogService` 应答。`BorrowService` 通知 `CatalogService` 更新可借状态用消息队列异步消息，消息叫 `CopyLoaned`，带 `copy_id` 与 `loan_id` 字段，`BorrowService` 发起、`CatalogService` 消费。

## 数据落在哪

借阅记录存在借阅库的 `borrow_record` 表，字段有 `loan_id`、`copy_id`、`reader_id`、`loaned_at`、`due_at`，由 `BorrowService` 写。馆藏册信息存在馆藏库的 `copy` 表，字段有 `copy_id`、`barcode`、`status`，由 `CatalogService` 写。

## 跨存储写入

写借阅库与更新馆藏库的可借状态不在同一个事务里：先写借阅库，再发 `CopyLoaned` 消息，由 `CatalogService` 消费后更新馆藏库；`CopyLoaned` 消息带 `loan_id`，`CatalogService` 按 `loan_id` 幂等处理。

## 借阅服务内部的处理逻辑

`BorrowService` 收到借书请求后，先把借阅记录置为 `requested`，调条码校验服务成功后置为 `checked`，写库成功后置为 `active`；每一步先比较借阅记录的 `version` 字段，版本号不一致就回滚并重试，最多重试 2 次；`active` 状态超期后由定时任务置为 `overdue`。

## 预约接口签名

```java
ReservationResult reserveCopy(String copyId, String readerId, LocalDate pickupBy)
```

## 预计变化与要改的模块

| 预计变化 | 要改的模块 | 要改的模块个数 |
|:---|:---|:---|
| 支持多馆通借通还 | `BorrowService`、`CatalogService`、`ReservationService` | 3 |
| 增加逾期提醒 | `BorrowService`、`NotificationService` | 2 |
