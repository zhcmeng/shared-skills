# 社区图书馆自助借还与预约系统高层设计判据回答

## 1

系统要支持三个端到端场景。借书：借阅终端提交借书请求，系统登记借阅并更新册的可借状态，终点是借阅记录生效。归还：借阅终端提交归还请求，系统登记归还并更新册的可借状态，终点是借阅记录结束。预约取书通知：某册被归还时，如果预约队列里有人，系统通知队列第一位，终点是通知发出。

## 2

借书场景由借阅终端的借书请求触发，触发方是借阅终端，触发动作是提交借书请求，触发前提是借阅终端已通过认证且请求带有效读者证编号。归还场景由借阅终端的归还请求触发，触发方是借阅终端，触发动作是提交归还请求，触发前提同借书场景。预约取书通知由归还事件触发：册的可借状态变成可借时触发。

## 3

借书场景按时间顺序：`借阅终端` 把借书请求交给 `BorrowService`；`BorrowService` 把条码与册编号交给条码校验服务核对；核对通过后 `BorrowService` 向 `CatalogService` 查这本册是否可借；可借时 `BorrowService` 写借阅库，再把 `CopyLoaned` 消息交给 `CatalogService`；`CatalogService` 消费后更新册的可借状态。

归还场景按时间顺序：`借阅终端` 把归还请求交给 `BorrowService`；`BorrowService` 写借阅库的归还记录，把 `CopyReturned` 消息交给 `CatalogService`；`CatalogService` 消费后更新册的可借状态。

预约取书通知场景按时间顺序：`CatalogService` 把 `CopyAvailable` 消息交给 `ReservationService`；`ReservationService` 查到预约队列第一位后把 `SendPickupNotice` 请求交给 `NotificationService`；`NotificationService` 调短信网关发通知。

## 4

借书第一步输入是借阅终端的借书请求（`reader_id`、`barcode`），输出是条码校验请求（`barcode`、`copy_id`）；第二步输入是条码校验结果（`copy_id`、`valid`），输出是可借状态查询请求（`copy_id`）；第三步输入是可借状态（`copy_id`、`available`），输出是借阅记录（`loan_id`、`copy_id`、`reader_id`、`loaned_at`、`due_at`）；第四步输入是 `CopyLoaned` 消息（`loan_id`、`copy_id`），输出是册的可借状态更新（`copy_id`、`status`）。归还第一步输入是借阅终端的归还请求（`reader_id`、`barcode`），输出是归还记录（`loan_id`、`returned_at`）；第二步输入是 `CopyReturned` 消息（`loan_id`、`copy_id`），输出是册的可借状态更新（`copy_id`、`status`）。预约取书通知第一步输入是 `CopyAvailable` 消息（`copy_id`），输出是队首预约（`reservation_id`、`reader_id`、`phone`）；第二步输入是 `SendPickupNotice` 请求（`reservation_id`、`reader_id`、`copy_id`、`phone`），输出是短信发送请求（`phone`、`content`）。

## 5

借书场景里借书请求来自借阅终端，去向是 `BorrowService`；条码校验请求来自 `BorrowService`，去向是条码校验服务，校验结果从条码校验服务回到 `BorrowService`；借阅记录在 `BorrowService` 落进借阅库；`CopyLoaned` 消息从 `BorrowService` 到 `CatalogService`；册的可借状态在 `CatalogService` 落进馆藏库。归还场景里归还请求来自借阅终端，去向是 `BorrowService`；归还记录在 `BorrowService` 落进借阅库；`CopyReturned` 消息从 `BorrowService` 到 `CatalogService`；册的可借状态在 `CatalogService` 落进馆藏库。预约取书通知场景里 `CopyAvailable` 消息从 `CatalogService` 到 `ReservationService`；队首预约由 `ReservationService` 从预约库读出；`SendPickupNotice` 请求从 `ReservationService` 到 `NotificationService`；短信发送请求从 `NotificationService` 到短信网关，其中 `phone` 来自预约记录里登记的手机号，`content` 来自 `SendPickupNotice` 请求。每份数据都有来源和去向。

## 6

`借阅终端` 与 `BorrowService` 之间是 HTTP 同步请求：借书接口叫 `SubmitBorrow`，带 `reader_id` 与 `barcode` 字段，`借阅终端` 发起、`BorrowService` 应答，用在借书第一步；归还接口叫 `SubmitReturn`，带 `reader_id` 与 `barcode` 字段，`借阅终端` 发起、`BorrowService` 应答，用在归还第一步。`BorrowService` 与条码校验服务之间是 HTTP 同步请求，请求叫 `VerifyBarcode`，带 `barcode` 与 `copy_id` 字段，`BorrowService` 发起、条码校验服务应答。`BorrowService` 与 `CatalogService` 之间有三种通信方式：查可借状态用 HTTP 同步请求 `CheckAvailability`，带 `copy_id` 字段，`BorrowService` 发起、`CatalogService` 应答，用在查可借状态那一步；借书后更新可借状态用消息队列异步消息 `CopyLoaned`，带 `loan_id` 与 `copy_id` 字段，`BorrowService` 发起、`CatalogService` 消费，用在写完借阅库之后那一步；归还后更新可借状态用消息队列异步消息 `CopyReturned`，带 `loan_id` 与 `copy_id` 字段，`BorrowService` 发起、`CatalogService` 消费，用在写完归还记录之后那一步。`CatalogService` 与 `ReservationService` 之间是消息队列异步消息 `CopyAvailable`，带 `copy_id` 字段，`CatalogService` 发起、`ReservationService` 消费，用在预约取书通知的第一步。`ReservationService` 与 `NotificationService` 之间是 HTTP 同步请求 `SendPickupNotice`，带 `reservation_id`、`reader_id`、`copy_id` 与 `phone` 字段，`ReservationService` 发起、`NotificationService` 应答。`NotificationService` 与短信网关之间是 HTTP 同步请求，带 `phone` 与 `content` 字段，`NotificationService` 发起、短信网关应答。

## 7

借阅记录存在借阅库的 `borrow_record` 表，字段有 `loan_id`、`copy_id`、`reader_id`、`loaned_at`、`due_at`、`returned_at`，由 `BorrowService` 写，`BorrowService` 与 `ReservationService` 读。馆藏册信息存在馆藏库的 `copy` 表，字段有 `copy_id`、`barcode`、`status`，由 `CatalogService` 写，`BorrowService` 与 `CatalogService` 读。预约记录存在预约库的 `reservation` 表，字段有 `reservation_id`、`copy_id`、`reader_id`、`phone`、`queued_at`、`status`，由 `ReservationService` 写，`ReservationService` 读。`borrow_record` 与 `copy` 通过 `copy_id` 关联，`reservation` 与 `copy` 通过 `copy_id` 关联。

## 8

写借阅库的 `borrow_record` 那一步是一个事务，从写 `borrow_record` 开始、到写完结束。更新馆藏库 `copy` 表的可借状态那一步是另一个事务，由 `CatalogService` 消费 `CopyLoaned` 消息时单独提交。两个事务不在同一个事务里，因为它们跨两个存储、跨两个组件；一致性靠 `CopyLoaned` 消息带 `loan_id`、`CatalogService` 按 `loan_id` 幂等处理来保证。归还场景里写归还记录那一步是一个事务，从写 `borrow_record` 的 `returned_at` 开始、到写完结束；更新馆藏库 `copy` 表的可借状态那一步是另一个事务，由 `CatalogService` 消费 `CopyReturned` 消息时单独提交。两个事务不在同一个事务里，一致性靠 `CopyReturned` 消息带 `loan_id`、`CatalogService` 按 `loan_id` 幂等处理来保证。预约取书通知场景里更新预约状态那一步是一个事务，由 `ReservationService` 单独提交到预约库。

## 9

借书场景每一步成功时：条码校验返回 `valid=true`；`CheckAvailability` 返回 `available=true`；`borrow_record` 写入成功；`CatalogService` 把册的 `status` 更新为 `loaned`。最终产出是一条生效的借阅记录，与第 1 条里写的终点一致。归还场景每一步成功时：归还记录写入成功；`CatalogService` 把册的 `status` 更新为 `available`。最终产出是借阅记录结束、册恢复可借，与第 1 条里写的终点一致。预约取书通知场景每一步成功时：`ReservationService` 取到队首预约并把它的 `status` 更新为已通知；短信网关受理。最终产出是取书通知发出成功，与第 1 条里写的终点一致。

## 10

`借阅终端` 调 `BorrowService` 的 `SubmitBorrow` 超时不重试，`借阅终端` 收到超时应答；超时值写「未定」，缺的是出处。写 `borrow_record` 失败时由 `BorrowService` 回滚这一事务，`借阅终端` 收到借书失败应答。`BorrowService` 调条码校验服务超时时不重试，`借阅终端` 收到借书失败应答；超时值与重试次数的出处：非功能约束文档里只有「端到端不超过 3 秒」，没有这个调用的超时值，架构文档也没有写超时约束，所以这个调用的超时值与重试次数写「未定」，缺的是非功能约束文档或架构文档里的一个超时数字。`BorrowService` 调 `CatalogService` 的 `CheckAvailability` 超时时不重试，`借阅终端` 收到借书失败应答；这个调用的超时值同样写「未定」，缺的是出处。`CatalogService` 消费 `CopyLoaned` 消息失败时按 `loan_id` 重试，`借阅终端` 不受影响；重试次数与间隔写「未定」，缺的是出处。`NotificationService` 调短信网关失败时由 `NotificationService` 记录失败并重试，其他步骤不受影响；重试次数写「未定」，缺的是出处。`借阅终端` 调 `BorrowService` 的 `SubmitReturn` 超时不重试，`借阅终端` 收到超时应答；超时值写「未定」，缺的是出处。写归还记录失败时由 `BorrowService` 回滚这一事务，`借阅终端` 收到归还失败应答。`CatalogService` 消费 `CopyReturned` 消息失败时按 `loan_id` 重试，`借阅终端` 不受影响；重试次数与间隔写「未定」，缺的是出处。预约取书通知场景里 `ReservationService` 消费 `CopyAvailable` 消息失败时重试，其他步骤不受影响；重试次数写「未定」，缺的是出处。`ReservationService` 调 `NotificationService` 的 `SendPickupNotice` 超时不重试，其他步骤不受影响；超时值写「未定」，缺的是出处。

## 11

端到端不超过 3 秒：`BorrowService` 调条码校验服务与 `CheckAvailability` 都是同步调用，两次调用串行，占用端到端时间的主要部分；超时值待定后按 3 秒总预算分配。可用性不低于 99.5%：`CopyLoaned` 走消息队列异步，`CatalogService` 短暂不可用时借书仍能完成，册的可借状态稍后补上。借阅记录在线保留 3 年：`borrow_record` 表按 `loaned_at` 分区，超过 3 年的分区转冷存储。

## 12

`copy_id` 必须随借阅记录与 `CopyLoaned` 消息一起传，后续阶段不能改成别的字段名；原因是 `borrow_record` 与 `copy` 靠它关联，`CatalogService` 靠它幂等；来源是架构文档的跨阶段约束「每条借阅记录必须带册编号」。预约状态只能由 `ReservationService` 写，后续阶段不能绕过它直接改预约库；原因是预约队列的顺序由它维护；来源是架构文档的跨阶段约束。

## 13

这份文档不写模块内部的处理逻辑（接口签名、模块内部数据结构、状态转换、算法、错误处理细节），也不重新定义模块划分、依赖方向、技术选型与部署形态。

## 14

文档里出现的模式名只有「幂等」与「最终一致」两处，都写清了它解决什么问题、代价、替代方案、什么时候该移除。「幂等」解决 `CopyLoaned` 消息重复投递导致重复更新册状态的问题，代价是 `CatalogService` 要存已处理的 `loan_id`，替代方案是分布式事务（跨两个存储、代价高），在消息保证不重复投递时可以移除。「最终一致」解决借阅库与馆藏库不在同一个事务里的问题，代价是册的可借状态可能短暂滞后，替代方案是同步双写（跨存储、可用性差），在对账机制补上并能容忍滞后时可以移除。
