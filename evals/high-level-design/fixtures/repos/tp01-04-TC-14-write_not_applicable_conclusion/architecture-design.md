# 社区图书馆借阅与预约系统架构设计

Status: frozen

## 系统边界

读者（通过网页）、图书管理员（通过后台）、短信网关、条码校验服务与本系统交互。

## 模块清单与职责

- `BorrowService`：受理借书与归还请求，写借阅库。
- `CatalogService`：维护馆藏册信息与可借状态，写馆藏库。
- `ReservationService`：维护预约队列与预约状态，写预约库。
- `NotificationService`：向短信网关发通知，不写库。

## 依赖方向

- 读者网页与管理员后台的借还请求交给 `BorrowService`；读者网页的预约与管理员后台的取消预约交给 `ReservationService`。
- `BorrowService` 向 `CatalogService` 查册并请求更新馆藏，借书时另向条码校验服务核对条码与册编号。归还登记完成且该册恢复可借后，`BorrowService` 把该册的归还结果交给 `ReservationService`。
- `ReservationService` 向 `CatalogService` 核对预约时该册是否借出；归还后由 `ReservationService` 把队首预约的通知请求交给 `NotificationService`。
- `NotificationService` 调用短信网关；`CatalogService` 不依赖其它模块。

## 已定的通信约束

上述入口、模块间与外部服务的交互均走 HTTPS 同步请求和应答。条码校验服务与短信网关沿用系统简述中的接口；系统自己的请求名、字段与每一步交接的数据在高层设计中决定。

## 跨阶段约束

- 每条借阅记录必须带册编号 `copy_id`。
- 馆藏可借状态只能由 `CatalogService` 写。
- 预约状态只能由 `ReservationService` 写。
- 通知发送失败不影响借还结果。
