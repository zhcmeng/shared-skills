# 架构设计

Status: frozen

## 系统边界

边界内的组件：扫描器（Scan）、归档器（Archive）、汇总器（Report）。命令行入口把三个组件串起来。边界外：下载目录与目标目录所在的文件系统，由操作系统提供。

## 模块清单与职责

- Scan：遍历源目录一层，产出文件名与大小的列表。
- Archive：按类型与日期计算目标路径，处理重名，执行移动。
- Report：统计处理结果并打印汇总。

## 依赖方向

- Scan 不依赖其他两个模块。
- Archive 依赖 Scan 产出的列表。
- Report 依赖 Archive 的处理结果。

## 技术选型与部署形态

Erlang/OTP 29，单机运行，escript 打包。
