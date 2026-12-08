# 社区图书馆借阅与预约系统高层设计草稿

## 借书流程

读者在网页提交借书请求，`BorrowService` 收到后先调条码校验服务核对条码与册编号，再向 `CatalogService` 查这本册是否可借；可借就写借阅库，并请 `CatalogService` 更新馆藏库里的可借状态。

## 存储

借阅记录存在借阅库的 `borrow_record` 表，字段有 `loan_id`、`copy_id`、`reader_id`、`loaned_at`、`due_at`，由 `BorrowService` 写。馆藏册信息存在馆藏库的 `copy` 表，字段有 `copy_id`、`barcode`、`status`，由 `CatalogService` 写。

## 跨存储写入

借书这一个写操作是一个事务：从写 `borrow_record` 那一步开始，到更新 `copy` 表的可借状态那一步结束，两步在同一个事务里，一起提交、一起回滚。
