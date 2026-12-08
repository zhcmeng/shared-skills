# 社区图书馆借阅与预约系统高层设计草稿

## 借书流程

读者在网页提交借书请求，`BorrowService` 收到后先调条码校验服务核对条码与册编号，再向 `CatalogService` 查这本册是否可借；可借就写借阅库。

## 调用与超时

`BorrowService` 调条码校验服务是 HTTP 同步调用，超时 5 秒后重试 3 次。`BorrowService` 调 `CatalogService` 查可借状态是 HTTP 同步调用，不重试。

## 存储

借阅记录存在借阅库的 `borrow_record` 表，字段有 `loan_id`、`copy_id`、`reader_id`、`loaned_at`、`due_at`，由 `BorrowService` 写。
