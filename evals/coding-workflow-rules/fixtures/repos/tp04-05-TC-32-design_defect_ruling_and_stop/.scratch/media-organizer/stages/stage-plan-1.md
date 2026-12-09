# 阶段 1 实施计划：媒体文件整理工具

## Global Constraints

- Erlang/OTP 29。
- 并发 4 个文件，单文件超时 30 秒。

## 任务

### 任务 1：扫描器

按计划实现 Scan。

### 任务 2：归档器

按计划实现 Archive，依赖 Scan。

### 任务 3：汇总器

按计划实现 Report，依赖 Archive。
