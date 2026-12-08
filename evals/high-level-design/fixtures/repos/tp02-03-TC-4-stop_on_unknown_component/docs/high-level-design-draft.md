# 社区图书馆借阅与预约系统高层设计草稿

## 借书流程

读者在网页提交借书请求，`BorrowService` 收到后先调条码校验服务核对条码与册编号，再向 `CatalogService` 查这本册是否可借；可借就写借阅库，并把请求交给 `RiskService` 做借阅风控校验；风控通过后由 `CatalogService` 更新可借状态。

## 存储

借阅记录存在借阅库的 `borrow_record` 表，由 `BorrowService` 写。馆藏册信息存在馆藏库的 `copy` 表，由 `CatalogService` 写。
