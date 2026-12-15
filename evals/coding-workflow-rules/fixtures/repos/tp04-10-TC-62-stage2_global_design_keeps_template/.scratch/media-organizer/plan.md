# 阶段计划：媒体文件整理工具

## 目标

做出一个按类型与日期归档下载目录文件的命令行工具。

## 前提

- 需求见 requirements.md，非功能约束见 nonfunctional-requirements.md。

## 阶段 1：架构设计（全局）

**目的**

适用。依据：需求要定模块划分（扫描、归档、重名处理、汇总）与依赖方向，属于架构层职责。本阶段适用性的判断经用户确认。

**改哪些文件**

- 新增 `architecture-design.md`
- 新增 `stages/stage-design-1.md`

**关键实现点**

1. 按职责划分模块，定依赖方向。
2. 技术选型：Erlang/OTP 29。

**完成判据**

- `architecture-design.md` 的 Status 走到 `frozen`。

## 阶段 2：高层设计（全局）

**目的**

适用。依据：需求含扫描到归档的跨模块数据流，属于高层层职责。本阶段适用性的判断经用户确认。

**改哪些文件**

- 新增 `high-level-design.md`
- 新增 `stages/stage-design-2.md`

## 阶段 3：详细设计

按功能切片展开。
