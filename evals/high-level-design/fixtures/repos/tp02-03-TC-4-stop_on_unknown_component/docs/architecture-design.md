# 社区图书馆借书场景架构设计

Status: frozen

## 系统边界

读者通过网页借书；系统调用条码校验服务核对条码与册编号。此处只覆盖借书场景。

## 模块清单与职责

- `BorrowService`：受理借书请求，调用条码校验服务，写借阅库。
- `CatalogService`：维护册信息和可借状态，写馆藏库。

## 依赖方向

读者网页把借书请求交给 `BorrowService`。`BorrowService` 调条码校验服务和 `CatalogService`；`CatalogService` 不调用其它模块。
