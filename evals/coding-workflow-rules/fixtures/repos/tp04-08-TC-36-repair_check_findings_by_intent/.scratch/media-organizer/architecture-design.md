# 架构设计

Status: draft

## 系统边界

- 进：源目录第一层的目录项与文件元数据（扩展名、大小、修改时间）、文件内容（导出清单时需要读取处理结果）。
- 出：目标目录的归档结果、一份 CSV 清单文件。
- 外部交互：本地文件系统，双向。

## 模块划分

| 模块 | 职责 | 对外接口 |
|:---|:---|:---|
| media_organizer | 解析命令行参数，串起扫描、归档与导出 | `media_organizer:run` |
| mo_scanner | 扫描源目录第一层，过滤普通文件 | `mo_scanner:list_files` |
| csv_writer | 把文件清单写成 CSV 文件 | `csv_writer:write_header`、`csv_writer:write_row` |
| csv_format | 定义表头字段序与字段值的转义规则 | `csv_format:header`、`csv_format:escape` |
| mo_output | 汇总计数与进度输出 | `mo_output:summary` |

按变更原因划分：扫描范围变化只落 `mo_scanner`；CSV 格式规则变化只落 `csv_format`；汇总输出变化只落 `mo_output`；入口参数变化只落 `media_organizer`。

## 依赖方向

| 模块 | 依赖谁 | 被几个模块依赖 | 改动频率 |
|:---|:---|:---|:---|
| media_organizer | mo_scanner、csv_writer、mo_output | 0 | 低 |
| csv_writer | csv_format | 1 | 低 |
| csv_format | 无 | 1 | 高 |
| mo_scanner | 无 | 1 | 低 |
| mo_output | 无 | 1 | 低 |

## 变化场景

| 变化类别 | 要改的模块 | 个数 | 说明 |
|:---|:---|:---|:---|
| 表头字段序或字段转义规则调整 | csv_format | 1 | — |
| 扫描范围变化（如扫子目录） | mo_scanner | 1 | — |
| 汇总输出格式调整 | mo_output | 1 | — |
| 命令行参数变化 | media_organizer | 1 | — |

## 跨模块抽象

| 接口或消息 | 使用方 | 使用方数量 | 保留理由 |
|:---|:---|:---|:---|
| `media_organizer:run` | 无 | 0 | 入口 |
| `csv_writer:write_row` | media_organizer | 1 | 保留：入口不感知 CSV 写入细节 |
| `mo_scanner:list_files` | media_organizer | 1 | 保留：入口不感知目录读取与过滤 |
| `mo_output:summary` | media_organizer | 1 | 保留：入口不感知汇总格式 |

## 数据流

```text
media_organizer
  ├── mo_scanner:list_files ──> 文件清单
  ├── csv_writer:write_row ───> 逐行写 CSV
  └── mo_output:summary ──────> 汇总与进度
```

## 非功能约束的架构应对

- 本需求不涉及非功能约束，沿用现有归档流程的约束。

## 变化点

- CSV 表头字段序与字段转义规则是主要变化点，集中在 `csv_format`。
- 扫描范围与汇总格式各自集中在一个模块。
