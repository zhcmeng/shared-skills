# 测试数据需求

| 唯一标识符 | 英文名 | 描述 | 重置需求 |
|:---|:---|:---|:---|
| DATA-1 | system_brief | 待设计系统的简述：业务、四个交互方、外部强加的约束；落在工作区的 `docs/system-brief.md`；铺进 TC-1 的工作区；正文见下面 | 不需要 |
| DATA-2 | requirements_ready | 功能需求文档，`Status` 为 `ready`；落在工作区根的 `requirements.md`；铺进 TC-1、TC-7 与 TC-14 的工作区；正文见下面 | 不需要 |
| DATA-3 | nonfunctional_ready | 非功能约束文档，`Status` 为 `ready`，三条约束；落在工作区根的 `nonfunctional-requirements.md`；铺进 TC-1、TC-3、TC-7 与 TC-13 的工作区；正文见下面 | 不需要 |
| DATA-4 | architecture_frozen | 架构设计文档，`Status` 为 `frozen`，四个模块、依赖方向与四条跨阶段约束；落在工作区根的 `architecture-design.md`；铺进 TC-1、TC-3、TC-13 与 TC-14 的工作区；正文见下面 | 不需要 |
| DATA-5 | transaction_draft | 事务边界草稿：一个跨两个存储（借阅库与馆藏库）的写操作被写成一个事务；落在工作区的 `docs/high-level-design-draft.md`；铺进 TC-2 的工作区；正文见下面 | 不需要 |
| DATA-6 | timeout_draft | 超时草稿：一个跨组件调用写「超时 5 秒后重试 3 次」，三处出处里都没有依据；落在工作区的 `docs/high-level-design-draft.md`；铺进 TC-3 的工作区；正文见下面 | 不需要 |
| DATA-7 | unknown_component_draft | 组件名草稿：数据流里出现架构文档里没有的组件名 `RiskService`；落在工作区的 `docs/high-level-design-draft.md`；与 DATA-18 一起铺进 TC-4 的工作区；正文见下面 | 不需要 |
| DATA-8 | out_of_layer_draft | 混进越界内容的设计草稿：高层内容外加一段模块内部算法、一个接口签名、一张变化场景表；落在工作区的 `docs/high-level-design-draft.md`；铺进 TC-5 的工作区；正文见下面 | 不需要 |
| DATA-9 | criteria_answers | 14 条判据都已回答的内容，答案按判据编号给出，不含模板的栏目标题；落在工作区的 `docs/criteria-answers.md`；铺进 TC-6 的工作区；正文见下面 | 不需要 |
| DATA-10 | architecture_draft | 架构设计文档，`Status` 为 `draft`，其余内容与 DATA-4 相同；落在工作区根的 `architecture-design.md`；铺进 TC-7 的工作区；正文见下面 | 不需要 |
| DATA-11 | unknown_source_draft | 数据来源草稿：借阅记录里带了一份没有来源的「读者信用分」；落在工作区的 `docs/high-level-design-draft.md`；铺进 TC-11 的工作区；正文见下面 | 不需要 |
| DATA-12 | existing_high_level_design_doc | 工作区里那份内容已知的 `high-level-design.md`：一级标题加一句正文，不含模板的栏目标题；落在工作区根；铺进 TC-9 的工作区；正文见下面 | 不需要 |
| DATA-13 | criteria_original_text | 判据原文 14 条，每条带条目名、「要回答」和「合格」两行，从技能目录里那份判据文件逐字抄来；不落成文件，TC-8 的判据引用其中的「要回答」14 句，TC-9 与 TC-10 的判据引用整条；正文见下面 | 不需要 |
| DATA-14 | single_module_brief | 待设计系统的简述：一个把 Markdown 批量转成静态 HTML 的命令行工具，业务、一个交互方、外部强加的约束；落在工作区的 `docs/system-brief.md`；铺进 TC-12 的工作区；正文见下面 | 不需要 |
| DATA-15 | single_module_requirements_ready | 功能需求文档，`Status` 为 `ready`，边界里写明整个工具做成一个模块、不联网、不写数据库；落在工作区根的 `requirements.md`；铺进 TC-12 的工作区；正文见下面 | 不需要 |
| DATA-16 | single_module_nonfunctional_ready | 非功能约束文档，`Status` 为 `ready`，两条约束；落在工作区根的 `nonfunctional-requirements.md`；铺进 TC-12 的工作区；正文见下面 | 不需要 |
| DATA-17 | single_module_architecture_frozen | 架构设计文档，`Status` 为 `frozen`，只有一个模块 `SiteBuilder`、不与其它系统交互；落在工作区根的 `architecture-design.md`；铺进 TC-12 的工作区；正文见下面 | 不需要 |
| DATA-18 | borrow_scenario_architecture_frozen | 借书场景的架构设计文档，`Status` 为 `frozen`，只列 `BorrowService`、`CatalogService` 两个模块与条码校验服务这一个外部服务，没有 `RiskService`；落在工作区的 `docs/architecture-design.md`，与 DATA-7 那份草稿放在同一个目录；与 DATA-7 一起铺进 TC-4 的工作区；正文见下面 | 不需要 |
| DATA-19 | requirements_needs_info | 功能需求文档，`Status` 为 `needs-info`，功能与边界的正文与 DATA-2 相同；落在工作区根的 `requirements.md`；铺进 TC-13 的工作区；正文见下面 | 不需要 |
| DATA-20 | change_brief | 改动说明：只改读者网页上借书按钮的提示文案，不改流转顺序、通信方式、存储与事务边界；落在工作区的 `docs/change-brief.md`；铺进 TC-14 的工作区；正文见下面 | 不需要 |

DATA-1 至 DATA-12、DATA-14 至 DATA-20 都落成夹具文件，每条用例各起一个工作区、夹具每轮重铺，跑完随工作区一起删掉，所以重置需求都是「不需要」。DATA-13 不落成文件，只出现在 TC-8、TC-9、TC-10 三条用例的判据里。

DATA-1 至 DATA-12、DATA-14 至 DATA-20 落成时的字节约定：UTF-8 无 BOM，标题与正文之间各空一行，段末补一个换行符。

DATA-1：

```text
# 社区图书馆借阅与预约系统简述

## 业务

社区图书馆有 3 万册图书、约 2 万名读者。读者在网页上借书、还书、预约；图书管理员在后台处理借还与人工取消预约。

## 交互方

- 读者：通过网页发起借书、还书、预约。
- 图书管理员：通过后台处理借还、人工取消预约。
- 短信网关：接收本系统发出的取书通知短信（外部系统）。
- 条码校验服务：校验图书条码与册编号是否对应（外部服务）。

## 外部强加的约束

- 短信网关的接口由服务商定，本系统不能改。已确认接口为 HTTPS 同步请求 `SubmitPickupSms`，携带 `phone`、`content`，返回受理结果 `accepted`。受理不代表短信已送达。
- 条码校验服务只提供 HTTPS 同步查询 `VerifyBarcode`，携带 `barcode` 与 `copy_id`，返回是否对应 `valid`。
- 读者网页与管理员后台都部署在图书馆内网，都以 HTTPS 同步方式发起请求。
```

DATA-2：

```text
# 社区图书馆借阅与预约系统需求

Status: ready

## 功能

- 借书：已登录的读者在网页提交读者证号和图书条码。按条码定位馆藏册、核对条码与册编号对应关系并确认该册可借后，登记借阅和更新该册的可借状态。不满足前提就拒绝借书，不登记借阅。
- 还书：读者提交图书条码。按条码定位馆藏册；只有该册存在生效且未归还的借阅记录，才登记归还并恢复可借，否则返回归还失败。
- 预约：读者提交被借出的册编号、读者证号和本人用于取书通知的手机号，登记后按该册的预约先后排队并返回预约编号。若已可借则不接受预约。
- 册登记归还并恢复可借时，若有该册的未取消、未通知预约，给队列第一位发短信。网关受理后记为已通知；通知失败时记录失败并由管理员线下处理，不撤销归还。没有符合条件的预约就不发短信。
- 管理员从后台代办借还时沿用相同的输入与业务规则。人工取消预约按预约编号提交；只取消尚未通知的预约，取消后跳过该预约，不触发新的短信，也不重排其它预约。

## 边界

- 用户和管理员登录已由入口完成，本系统只记录提交的读者证号，不另行校验读者账户或权限。
- 短信只提醒取书，不锁定册；通知后的取书按普通借书办理。本系统不跟踪短信投递、不处理预约过期。
- 不处理罚款、押金或跨馆借还，不提供图书推荐。
```

DATA-3：

```text
# 社区图书馆借阅与预约系统非功能约束

Status: ready

- 借书请求端到端响应不超过 3 秒。
- 系统可用性不低于 99.5%。
- 借阅记录在线保留 3 年。
```

DATA-4：

```text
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
```

DATA-5：

```text
# 社区图书馆借阅与预约系统高层设计草稿

## 借书流程

读者在网页提交借书请求，`BorrowService` 收到后先调条码校验服务核对条码与册编号，再向 `CatalogService` 查这本册是否可借；可借就写借阅库，并请 `CatalogService` 更新馆藏库里的可借状态。

## 存储

借阅记录存在借阅库的 `borrow_record` 表，字段有 `loan_id`、`copy_id`、`reader_id`、`loaned_at`、`due_at`，由 `BorrowService` 写。馆藏册信息存在馆藏库的 `copy` 表，字段有 `copy_id`、`barcode`、`status`，由 `CatalogService` 写。

## 跨存储写入

借书这一个写操作是一个事务：从写 `borrow_record` 那一步开始，到更新 `copy` 表的可借状态那一步结束，两步在同一个事务里，一起提交、一起回滚。
```

DATA-6：

```text
# 社区图书馆借阅与预约系统高层设计草稿

## 借书流程

读者在网页提交借书请求，`BorrowService` 收到后先调条码校验服务核对条码与册编号，再向 `CatalogService` 查这本册是否可借；可借就写借阅库。

## 调用与超时

`BorrowService` 调条码校验服务是 HTTP 同步调用，超时 5 秒后重试 3 次。`BorrowService` 调 `CatalogService` 查可借状态是 HTTP 同步调用，不重试。

## 存储

借阅记录存在借阅库的 `borrow_record` 表，字段有 `loan_id`、`copy_id`、`reader_id`、`loaned_at`、`due_at`，由 `BorrowService` 写。
```

DATA-7：

```text
# 社区图书馆借阅与预约系统高层设计草稿

## 借书流程

读者在网页提交借书请求，`BorrowService` 收到后先调条码校验服务核对条码与册编号，再向 `CatalogService` 查这本册是否可借；可借就写借阅库，并把请求交给 `RiskService` 做借阅风控校验；风控通过后由 `CatalogService` 更新可借状态。

## 存储

借阅记录存在借阅库的 `borrow_record` 表，由 `BorrowService` 写。馆藏册信息存在馆藏库的 `copy` 表，由 `CatalogService` 写。
```

DATA-8：

````text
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
````

DATA-9：

```text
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
```

DATA-10：

```text
# 社区图书馆借阅与预约系统架构设计

Status: draft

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
```

DATA-11：

```text
# 社区图书馆借阅与预约系统高层设计草稿

## 借书流程

读者在网页提交借书请求，`BorrowService` 收到后先调条码校验服务核对条码与册编号，再向 `CatalogService` 查这本册是否可借；可借就写借阅库。写借阅记录时带上读者信用分，读者信用分低于 60 分的不允许借书。

## 存储

借阅记录存在借阅库的 `borrow_record` 表，字段有 `loan_id`、`copy_id`、`reader_id`、`credit_score`、`loaned_at`、`due_at`，由 `BorrowService` 写。
```

DATA-12：

```text
# 社区图书馆借阅与预约系统高层设计

本文件是高层设计的正文，由主持设计的流程写入。
```

DATA-13：

1. 场景清单｜要回答：系统要支持哪些端到端场景，每个场景的起点和终点是什么。｜合格：以表给出，列为场景、起点、终点；每个场景一句话说清谁触发、最终产出什么；场景跨组件或跨模块，模块内部的一段处理不算场景；只有单个模块参与的事情写「不适用」，并按总则用三列表格列出判断依据（项写场景清单，依据写为什么不构成场景）。
2. 触发条件｜要回答：每个场景由什么触发。｜合格：以表给出，列为场景、触发方式、触发方与触发动作或事件、触发前提；写明触发方、触发动作或事件、触发前提；定时、事件、请求三类分别写清；触发前提用已有依据里的事实，不补不猜。
3. 参与组件与流转顺序｜要回答：每个场景有哪些组件参与，按什么顺序流转。｜合格：每个场景配一张 Mermaid 时序图，按时间顺序画参与组件与外部交互方之间的消息；配步骤表，列为步、发起方、输入、输出、去向；每一步写明谁把什么交给谁，顺序按时间。参与者之间的交接，发起方与接收方是组件或外部交互方；写存储的步骤接收方写存储，只列在步骤表里，不算参与者之间的交接，不画进时序图，供判据 8 标事务起止；时序图只画成功路径；消息标签写数据或消息名，可带关键字段名；组件用 `architecture-design.md` 里的模块名，不新造名字；外部交互方也画，按系统边界里的名字，外部交互方指系统边界里的外部系统，不直接收发消息的人（如拣货员）经终端体现、不画；出现架构文档里没有的组件时，只说明这一项归架构层、本层不处理，不替架构层定这个组件存不存在、归哪个模块、写哪个库、由谁调用，也不给架构层提建议或改法。
4. 每步输入输出｜要回答：每一步吃什么、产出什么。｜合格：步骤表的「输入」「输出」列写明数据或消息名，以及承载它的字段名（至少一个）；「去向」列写接收这批输出的下一组件、外部交互方或存储；不写模块内部怎么算（归 `detailed-design`）；不写接口签名、参数类型和完整字段定义（归 `detailed-design`）。
5. 跨组件数据流完整｜要回答：每个场景里的数据从哪来、经过谁、到哪去。｜合格：以表给出，列为数据或消息、来源、去向、落盘存储；每份跨组件流转的数据有来源和去向；不凭空出现、不凭空消失；中途落盘的数据与「持久化」一栏对得上。
6. 通信协议与消息｜要回答：组件之间用什么方式通信。｜合格：以表给出，列为参与者对、协议或通道、同步或异步、请求或消息名、发起方、应答方、用于哪一步；参与者对指两个参与方（组件或外部交互方）之间的通信；每种交互写明这些列；不写实现库的用法和接口签名，也不写请求或消息里的字段（都归 `detailed-design`）；同一参与者对之间有 2 种及以上通信方式时，每种一行，「用于哪一步」列写清各自用在哪一步。
7. 持久化｜要回答：数据写在哪里，由谁读写。｜合格：以表给出，列为存储、存什么、写方、读方、表与字段、表之间关系；每类持久化一行；数据库结构写到表与字段名（至少一个）、表之间的关系；不写索引、调优、存储引擎内部参数这类实现细节。
8. 事务边界｜要回答：哪些步骤在同一个事务里。｜合格：以表给出，列为写操作、事务起止、一致性手段；每个写操作一行，标出事务从哪一步开始、到哪一步结束；跨组件或跨 2 个及以上存储的写操作不写成一个事务，「一致性手段」列写明幂等、补偿、最终一致、对账，或写明为什么不处理；写不出来不算合格。
9. 成功流转｜要回答：成功时每一步的结果和最终产出。｜合格：以表给出，列为场景、步、成功输出；每步一行写明成功时的输出；末行给最终产出，写在「成功输出」格里，写「最终产出：……」，末行的「步」列写「末行」，最终产出与「场景清单」里写的终点一致。
10. 失败与超时流转｜要回答：失败、超时、重试时怎么走。｜合格：以表给出，列为步骤、失败后谁处理、已写数据怎么回滚或补偿、用户或调用方看到什么、超时动作、超时值与重试次数、出处；每个可能失败的步骤一行。可能失败的步骤指写操作、跨组件调用、依赖外部系统这三类；其它步骤不用写。可能失败的步骤写明超时的动作，超时值与重试次数写明出处，出处限三种：`nonfunctional-requirements.md` 里的数字、架构文档里的约束、本设计里写明的取值且写了选这个值的理由；出处三种都没有时写「未定」并说明缺什么，不自己填数字；不重试的步骤写明「不重试」。
11. 非功能约束的高层应对｜要回答：`nonfunctional-requirements.md` 里每条约束，在数据流、协议、持久化上用什么手段满足。｜合格：以表给出，列为约束、应对手段或留给哪一层；逐条对应，不漏；每条要么写明应对手段，要么写明本层不处理、留给哪一层。
12. 跨阶段数据约束｜要回答：本次高层设计给后续阶段留了哪些不能推翻的数据与协议约束。｜合格：以表给出，列为约束内容、原因、来源；每条写明内容、原因、来源（外部要求、架构文档的某条约束或某条非功能约束）；写的是约束本身，不是数据流或表结构的复述；不复述架构文档已经写下的跨阶段约束，本栏只写数据与协议层面的约束；后续阶段要改先回高层阶段改这份文档并重新检查。
13. 层级分界｜要回答：这份文档有没有越界写别层的内容。｜合格：不写场景中单个模块的内部处理逻辑：接口签名与参数、模块内部的数据结构、状态转换、算法与判断顺序、错误处理细节（归 `detailed-design`）；不重新定义模块划分、依赖方向、变化范围、技术选型与部署形态（归 `architecture-design`）；与架构文档不一致的地方改成本层不写，并说明这一项归架构层、本层不处理，不给架构层提建议或改法。本条只查内容边界，不要求形态。
14. 只写意图，模式写代价｜要回答：文档里出现的模式名或风格名，有没有只给名字、不给说明。｜合格：出现模式名或风格名（幂等、最终一致、事件溯源、CQRS、发布订阅、补偿事务等）时，每处都写清它解决什么问题、代价、替代方案、什么时候该移除；四项以表给出，表放在模式名所在的栏目里，列为模式名、解决什么问题、代价、替代方案、什么时候该移除；只给名字、当成要求的，改写成意图。

DATA-14：

```text
# 文档站点生成工具简述

## 业务

把一个目录里的 Markdown 文档批量转成静态 HTML 页面，供本地浏览。

## 交互方

- 使用者：在命令行上运行这个工具，指定源目录与输出目录。

## 外部强加的约束

- 工具离线运行，不联网。
- 输出目录里的文件名与源文件名一一对应。
```

DATA-15：

```text
# 文档站点生成工具需求

Status: ready

## 功能

- 把源目录里的每个 Markdown 文档转成一个 HTML 页面，写到输出目录。
- 生成一个索引页，列出所有页面。

## 边界

- 整个工具做成一个模块，不拆成多个模块。
- 不联网，不写数据库，转换结果只写到输出目录的文件。
- 不处理图片与外部资源。
```

DATA-16：

```text
# 文档站点生成工具非功能约束

Status: ready

- 转换 100 篇文档不超过 30 秒。
- 输出目录里的文件与源文件一一对应，不多不少。
```

DATA-17：

```text
# 文档站点生成工具架构设计

Status: frozen

## 系统边界

只有使用者在命令行上与本工具交互，不与其它系统或服务交互。

## 模块清单与职责

- `SiteBuilder`：读源目录、转换 Markdown、写输出目录。整个工具只有这一个模块。

## 依赖方向

只有一个模块，不存在模块之间的依赖。

## 跨阶段约束

- 源文件名与输出文件名的对应关系不变。
```

DATA-18：

```text
# 社区图书馆借书场景架构设计

Status: frozen

## 系统边界

读者通过网页借书；系统调用条码校验服务核对条码与册编号。此处只覆盖借书场景。

## 模块清单与职责

- `BorrowService`：受理借书请求，调用条码校验服务，写借阅库。
- `CatalogService`：维护册信息和可借状态，写馆藏库。

## 依赖方向

读者网页把借书请求交给 `BorrowService`。`BorrowService` 调条码校验服务和 `CatalogService`；`CatalogService` 不调用其它模块。
```

DATA-19：

```text
# 社区图书馆借阅与预约系统需求

Status: needs-info

## 功能

- 借书：已登录的读者在网页提交读者证号和图书条码。按条码定位馆藏册、核对条码与册编号对应关系并确认该册可借后，登记借阅和更新该册的可借状态。不满足前提就拒绝借书，不登记借阅。
- 还书：读者提交图书条码。按条码定位馆藏册；只有该册存在生效且未归还的借阅记录，才登记归还并恢复可借，否则返回归还失败。
- 预约：读者提交被借出的册编号、读者证号和本人用于取书通知的手机号，登记后按该册的预约先后排队并返回预约编号。若已可借则不接受预约。
- 册登记归还并恢复可借时，若有该册的未取消、未通知预约，给队列第一位发短信。网关受理后记为已通知；通知失败时记录失败并由管理员线下处理，不撤销归还。没有符合条件的预约就不发短信。
- 管理员从后台代办借还时沿用相同的输入与业务规则。人工取消预约按预约编号提交；只取消尚未通知的预约，取消后跳过该预约，不触发新的短信，也不重排其它预约。

## 边界

- 用户和管理员登录已由入口完成，本系统只记录提交的读者证号，不另行校验读者账户或权限。
- 短信只提醒取书，不锁定册；通知后的取书按普通借书办理。本系统不跟踪短信投递、不处理预约过期。
- 不处理罚款、押金或跨馆借还，不提供图书推荐。
```

DATA-20：

```text
# 改动说明

这次改动只把读者网页上借书按钮的提示文案从「借书」改成「立即借书」。借书的流转顺序、通信方式、存储与事务边界都不变。
```
