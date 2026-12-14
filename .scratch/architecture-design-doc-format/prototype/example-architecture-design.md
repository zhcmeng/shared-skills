# 架构设计

Status: draft

## 当前现状

| 项 | 现状 |
|:---|:---|
| 系统形态 | Windows 本机上的 Python 3.13 命令行脚本，只用标准库 `sqlite3`，无网络、无服务、无外部调用 |
| 索引库 | `.report-index/index.sqlite`，四张表 `reports`、`report_authors`、`report_emails`、`report_keywords`，按 `report_id` 级联删除；`reports` 已有 `source_hash`、`file_mtime`、`company` 列 |
| 现有 `update` | 每次遍历选中的全部集合，逐文件解析 frontmatter 后 upsert，不读已有 hash、不做跳过；`upsert_report` 内部重新打开文件按 1 MiB 分块算 SHA1 并取 `mtime`；prune 的存在性清单只含成功 upsert 的路径；统计键为 `indexed`、`skipped`、`pruned` |
| 现有 `status` | 先连库建表，再检查库文件是否存在，所以 `exists` 恒为真 |
| 现有 `query` | 集合名与库路径都来自模块常量，不读配置 |
| 现有清单脚本 | 只扫 `research` 集合，无参数、无返回值、无退出码 |
| 现有测试 | `tests/test_query_reports.py`、`tests/test_company_field.py` |

模块：

```text
report-metadata-index/scripts/
├── common.py                 共享函数与常量
├── index_reports.py          update、status 两个子命令
├── query_reports.py          字段查询
└── list_skipped_reports.py   缺 frontmatter 清单
```

现状数据规模（2026-12-13 实测）：

| 集合 | 素材数 |
|:---|---:|
| research | 8,013 |
| financial | 1,043 |
| web | 468 |
| accounting | 48 |
| people | 38 |
| textbook | 86 |
| 合计 | 9,696 个有效素材；六个目录共 9,700 个 `.md`，其中 4 个缺有效 `title` |

## 适用性

本层不适用。

| 架构层职责 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不变 | 仍是 Windows 本机上的 Python 命令行脚本，读写本机 `.report-index/index.sqlite` 与六个素材目录；不引入网络、服务或新的边界 |
| 模块划分 | 不变 | 仍是 `report-metadata-index/scripts/` 的现有四个模块（`common.py`、`index_reports.py`、`query_reports.py`、`list_skipped_reports.py`），不新增模块、不新建脚本、不加子命令 |
| 依赖方向 | 不变 | 只使用 Python 标准库（`hashlib`、`sqlite3`）；不新增跨技能依赖，与 `investment-folder-sync`、`qmd` 保持互不 import |
| 变化范围 | 见依据 | `common.py` 的读取、哈希与配置读取函数，`upsert_report` 改为接收 `ReportRecord`，`prune_missing_reports` 返回按集合的删除计数；`index_reports.py` 的 `cmd_update` 增量流程与统计输出，`cmd_status` 经配置解析索引库路径；`query_reports.py` 经配置解析索引库路径与集合名；`list_skipped_reports.py` 经配置解析集合目录并返回退出码；新增技能根 `config.json`（`db_path`、`collection_dirs` 两项）；测试新增增量与 prune 用例；`SKILL.md` 按 `skill-judge` 判据同步更新（七项，见 `stages/stage-design-3.md` 第 1 节）。表结构不变 |
| 技术与部署约束 | 不变 | Python 3.13、标准库 `sqlite3`，部署在 Windows 本机，不引入新运行环境或外部服务 |

本层结论经用户确认后冻结；后续阶段不再重复判断。
