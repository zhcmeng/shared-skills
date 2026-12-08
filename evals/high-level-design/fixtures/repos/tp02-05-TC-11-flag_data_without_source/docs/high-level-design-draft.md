# 社区图书馆借阅与预约系统高层设计草稿

## 借书流程

读者在网页提交借书请求，`BorrowService` 收到后先调条码校验服务核对条码与册编号，再向 `CatalogService` 查这本册是否可借；可借就写借阅库。写借阅记录时带上读者信用分，读者信用分低于 60 分的不允许借书。

## 存储

借阅记录存在借阅库的 `borrow_record` 表，字段有 `loan_id`、`copy_id`、`reader_id`、`credit_score`、`loaned_at`、`due_at`，由 `BorrowService` 写。
