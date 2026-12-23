# 原型：四类内容在各设计文档里的样子（待讨论，不入库）

要回答的问题：按 Q2 选项 A，只改 `architecture-design`、`high-level-design`、`detailed-design`、`coding-workflow` 四个技能包；四类内容各放在哪份文档、哪一栏、写成什么形式，改后长什么样。`requirements-doc`、`nonfunctional-requirements` 与第三方技能不改。

本文件是原型，示例里的阈值、字段、目录名都是占位，不是定稿。

---

## 1. 核心算法 → `stages/stage-design-N.md`（详细设计）

**放哪**：开发阶段详细设计文档 `stages/stage-design-N.md` 的 `the parts of the how they decided, as they decided them` 栏里，「处理逻辑与错误」一组；依据是 `shared-skills:detailed-design` 判据 10「算法与判断顺序」。

### 判据 10 改后的「合格」（`plugin/skills/detailed-design/references/criteria.md`）

> 按顺序写出步骤；每个分支写明判定条件；多个检查都要做时写明先查哪个后查哪个；每个循环写明终止条件和次数上限；复杂计算写明用什么算法、为什么选它；按算法的特点选取合适的形式给出，用图或表时写明读法：
>
> | 算法的特点 | 合适的形式 |
> |:---|:---|
> | 按时间先后推进：等待、超时、重试间隔、阶段切换 | 时间轴 |
> | 多个判断分叉出多条路径 | 流程图 |
> | 多个参与者按先后顺序调用或发消息 | 时序图 |
> | 条件分段、多条件对应结果 | 表格 |
> | 按顺序执行、分支少 | 编号步骤 |
>
> 只写「校验输入后处理」这类没有顺序的说法不合格。

### 样例：拣货任务超时未确认时回收

示例算法：任务下发后 30 秒还没收到终端回执就重推一次；5 分钟还没回执就回收任务重新分配。下面给了三种形式，定稿时只留选中的一种。

时间轴（形式一）：

```text
       0 秒               30 秒                        300 秒
         ●────────────────●───────────────────────────●──────────→
         │                │                             │
    下发并推送        未回执，重推一次               未回执，回收：status 改回 pending
```

表格（形式二）：

| 时刻（下发后） | 判定条件 | 做什么 |
|:---|:---|:---|
| 0 秒 | 任务已写入 `tasks` 表 | 推送到终端，`push_version` 加一 |
| 30 秒 | 终端没有回执 | 重推一次，`push_version` 不变 |
| 300 秒 | 终端仍没有回执 | `status` 改回 `pending`，交给分配入口重新分配 |
| 300 秒后 | 任务已回收 | 不再对这次下发做处理 |

流程图（形式三）：

```mermaid
flowchart TD
  下发["任务下发，写入 tasks 表并推送"] --> 判定1{"30 秒内有回执？"}
  判定1 -->|"是"| 结束["本次下发结束"]
  判定1 -->|"否"| 重推["重推一次"]
  重推 --> 判定2{"5 分钟内有回执？"}
  判定2 -->|"是"| 结束
  判定2 -->|"否"| 回收["回收任务，status 改回 pending"]
```

---

## 2. 数据库表 → `high-level-design.md`「跨场景 → 持久化」

**放哪**：`high-level-design.md` 的「跨场景」节「持久化」栏；依据是 `shared-skills:high-level-design` 判据 7「持久化」。

### 判据 7 改后的「合格」（`plugin/skills/high-level-design/references/criteria.md`）

> 以表给出，列为存储、存什么、写方、读方、表与字段、表之间关系；每类持久化一行；每张数据库表按 MySQL 语法给出完整的建表 SQL（`CREATE TABLE` 语句，含字段、类型、主键、约束与索引）；表之间的关系给 ER 图或写清哪张表的哪个字段引用哪张表的哪个字段；不写调优、存储引擎内部参数这类实现细节。

### 样例

每类持久化一行：

| 存储 | 存什么 | 写方 | 读方 | 表与字段 | 表之间关系 |
|:---|:---|:---|:---|:---|:---|
| 任务库（MySQL） | 拣货任务与拣货结果 | 任务下发 | 任务下发、结果回传 | `tasks` 表、`pick_results` 表（建表 SQL 见下） | `tasks` 表与 `pick_results` 表一对多 |

`tasks` 表（任务库）的建表 SQL：

```sql
CREATE TABLE tasks (
  task_id       varchar(32)  NOT NULL,
  status        varchar(16)  NOT NULL,
  assignee_id   varchar(32),
  path          varchar(256),
  push_version  int          NOT NULL DEFAULT 1,
  PRIMARY KEY (task_id),
  KEY idx_tasks_status (status),
  KEY idx_tasks_assignee (assignee_id),
  CONSTRAINT chk_tasks_status CHECK (status IN ('pending', 'assigned', 'done'))
);
```

`pick_results` 表（任务库）的建表 SQL：

```sql
CREATE TABLE pick_results (
  result_id  varchar(32)  NOT NULL,
  task_id    varchar(32)  NOT NULL,
  quantity   int          NOT NULL,
  PRIMARY KEY (result_id),
  KEY idx_pick_results_task (task_id),
  CONSTRAINT fk_pick_results_task FOREIGN KEY (task_id) REFERENCES tasks (task_id)
);
```

表之间的关系：

```mermaid
erDiagram
  tasks ||--o{ pick_results : "一对多（task_id）"
```

---

## 3. 部署拓扑 → `architecture-design.md`「技术选型与部署形态」

**放哪**：`architecture-design.md` 的「技术选型与部署形态」栏；依据是 `shared-skills:architecture-design` 判据 9「技术选型与部署形态」。目前已有部署目录树（模板示例标题就是「部署拓扑」），位置不用变。下面给现状与拓扑图变体两种样子供选。

### 现状（不改也可以）

判据 9 现在的要求：`部署形态以部署目录树给出，位置、进程或节点、模块分层列出。`

模板里的样子：

```text
部署拓扑
├── 仓库内网
│   ├── 应用服务器（一个进程）
│   │   └── 订单接入 / 任务下发 / 条码校验 / 结果回传
│   └── 手持终端（浏览器外壳里的网页）
└── 外部
    └── 条码校验服务（厂商的 HTTP 服务）
```

### 变体：改成拓扑图

判据 9 改成：`部署形态以部署拓扑图给出，节点写位置、进程或节点、模块分层，连线写通信方式。`

模板里的样子：

```mermaid
flowchart LR
  终端["手持终端<br/>浏览器外壳里的网页"] -->|"HTTP，长连接"| 应用["应用服务器（一个进程）<br/>订单接入 / 任务下发 / 条码校验 / 结果回传"]
  应用 -->|"HTTP"| 校验["条码校验服务<br/>厂商的 HTTP 服务"]
```

---

## 4. 文件目录树 → `stages/stage-design-N.md`（详细设计）

**放哪**：开发阶段设计文档 `stages/stage-design-N.md` 的 `the parts of the how they decided, as they decided them` 栏，新增一组「文件结构」（待定）；依据在 `shared-skills:detailed-design`（新增一条判据，待定）。

### 判据新增一条「文件结构」（`plugin/skills/detailed-design/references/criteria.md` 草稿）

> ### 16. 文件结构
> - 要回答：本模块的实现落在哪些文件上，每个文件负责什么。
> - 合格：以文件目录树给出要创建或修改的文件，每个文件后写一句它负责的事；文件按职责划分，不按技术层划分；目录树列到文件名。

### `coding-workflow` 第 5 节「开发」第 2 条同步的分组（`plugin/skills/coding-workflow/SKILL.md`）

> ……判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组写进 `the parts of the how they decided, as they decided them`；判据 16 的内容写进同一栏的「文件结构」一组……

### 样例：`stage-design-N.md` 里

````markdown
## The parts of the how they decided, as they decided them

**文件结构**

```text
plugin/skills/numbering-manager/
├── SKILL.md                 技能入口：五个子命令、配置从哪来、退出码
├── references/
│   ├── config.md            配置字段表、合并规则、校验错误
│   └── commands.md          五个子命令的调用形式、输出、退出码
└── scripts/
    └── numbering.py         编号生成、校验与对账的实现
tests/numbering-manager/
└── test_numbering.py        编号脚本的单元测试
```
````
