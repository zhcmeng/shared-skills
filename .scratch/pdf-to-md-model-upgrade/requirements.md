# 需求：pdf-to-md 升级模型版本并删除财报模式

## Status

ready

用户 2026-12-20 核对通过。

## 范围内

| 项 | 内容 |
|:---|:---|
| 默认模型升级 | `plugin/skills/pdf-to-md/scripts/aistudio.py` 的默认模型（`DEFAULT_MODEL`）改为 `PaddleOCR-VL-1.8`；模型名写死带版本号，不再出现旧模型名 `PaddleOCR-VL-1.6`。 |
| 按文档类型选模型 | `convert.py` 新增 `--doc-type {research,financial}`，默认 `financial`：`financial` 用 `PaddleOCR-VL-1.8`，`research` 用 `PP-StructureV3`。批量转换一个目录时 `--doc-type` 对整批生效。`--model` 保留作显式覆盖：传了 `--model` 就用它，不看 `--doc-type`。 |
| 失败换 KEY 重试 | 提交被拒、服务端判任务失败、网络异常、超时这几类失败换 KEY 重试，每个 KEY 试 3 次，间隔固定 5 秒；所有 KEY 试完仍失败时这份文档报错，其余文档继续转换，最后汇总列出失败的。失败不改用另一个模型重转。 |
| 删除财报模式 | 删除财报单页模式整体：pypdf 切单页（`split_pdf_pages`）、逐页提交与单页重试、跨页表格合并、`FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`、`--page-jobs`、`--with pypdf`、SKILL.md 的财报章节、测试里的 `TestFinancialSinglePage`、`TestSplitPdfPages` 等；`--source-type` 彻底去掉（由 `--doc-type` 取代），不保留「传了报错」的兼容写法。普通模式行为不变：整本提交、三个开关、跨页表格断开。 |
| 文档与测试同步 | 同步 `SKILL.md`（description、argument-hint、参数表、财报章节、调试目录说明、模型选择、配额与错误、已知局限）、技能 README、`tests/pdf-to-md/test_pdf_to_md.py` 的逐字断言、`doctor.py` 的 api 体检命令行（去 `--with pypdf`）；补 `--doc-type` 选模型、`--model` 覆盖、失败换 KEY 重试的测试。 |
| 插件版本号 | 交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 旧模型名兼容 | 不做新旧模型名并存，不保留 `PaddleOCR-VL-1.6`。 |
| 1.8 新增参数 | `PaddleOCR-VL-1.8` 新增的参数（`useLayoutDeform`、`layoutSplitFormula`、`mergeLayoutBlocks` 等）一个都不用。 |
| 官网接口脚本 | 不改 `scripts/aistudio_web.py`，不核对它是否随升级失效（命令行入口已移除，运行路径上不可达）。 |
| 历史设计文档 | 不改 `docs/superpowers/` 下的历史设计与计划文档。 |
| 仓库根 README | 不改仓库根 `README.md`（只列技能名，没有模型与财报描述）。 |
| 自动路由 | 不按文档内容自动判断是研报还是财报，文档类型由 `--doc-type` 指定。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 用户调用 pdf-to-md 技能转 PDF | 通过技能或直接跑 `convert.py` 转换本地 PDF、目录或 PDF 网址。 |
| 改完脚本后的回归 | 跑 `tests/pdf-to-md/test_pdf_to_md.py` 与 `doctor.py` 体检。 |

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| `--doc-type` | `research` 或 `financial`，默认 `financial`；`financial` 用 `PaddleOCR-VL-1.8`，`research` 用 `PP-StructureV3`；批量转换时对整批生效。 |
| `--model` | 接口认的模型名；传了 `--model` 就用它，不看 `--doc-type`。 |
| `--source-type`、`--page-jobs` | 已删除的参数，不再接受。 |
| 其余参数 | 不变：`--output` 必填、`--jobs` 默认 4、`--debug`、`--force`。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| 模型与选型 | 默认模型与两个文档类型对应的模型按决策写死带版本号；`--model` 仍是显式覆盖。 |
| 失败重试 | 只对提交相关失败（提交被拒 5xx、请求超时、网络异常、服务端判任务失败）换 KEY 重试；轮询、取结果、取图三个阶段不换 KEY（保持现有规则）；失败不切换模型。 |
| 财报模式删除 | 删除范围包括 pypdf 切单页、逐页提交与单页重试、跨页表格合并、`FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`、`--page-jobs`、`--with pypdf`、文档与测试中的财报内容；普通模式行为不变。 |
| 参数 | 删除 `--source-type`、`--page-jobs`；新增 `--doc-type`；`--model` 保留。 |
| 文档与测试同步 | 按 06 号票列出的范围同步；不改范围外文件。 |
| 版本号 | 两处一致抬最后一位。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 不传 `--doc-type` 和 `--model` | 用 `PaddleOCR-VL-1.8` 转换（默认 `financial`）。 |
| `--doc-type financial` | 用 `PaddleOCR-VL-1.8` 转换。 |
| `--doc-type research` | 用 `PP-StructureV3` 转换。 |
| 传了 `--model` | 用 `--model` 给的模型，不看 `--doc-type`。 |
| 转换遇到适用失败 | 换 KEY 重试（每个 KEY 3 次，间隔固定 5 秒），重试成功则这份文档照常转换完成。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 所有 KEY 试完仍失败 | 这份文档报错，其余文档继续转换，最后汇总列出失败的文档。 |
| `research` 文档用 `PP-StructureV3` 失败 | 按失败重试规则处理；不改用 `PaddleOCR-VL-1.8` 重转。 |
| 额度用完（`code` 12001） | 换下一个 KEY（现有规则）。 |
| 限流（`code` 12002） | 提交时冷却该 KEY 并换下一个；轮询时同 KEY 等 5 秒再问，最多 3 次（现有规则）。 |
| KEY 失效（HTTP 401、403） | 换下一个 KEY（现有规则）。 |
| 裸 429 | 先等 5 秒用同 KEY 重试一次，仍失败再按 `code` 决定换 KEY 还是报错（现有规则）。 |
| 轮询、取结果、取图阶段失败 | 不换 KEY，按现有规则重试（轮询被限流同 KEY 等 5 秒最多 3 次；轮询与取结果瞬断同 KEY 重试 3 次；取图重试 2 次、间隔 1 秒）。 |
| 传已删除的参数（`--source-type`、`--page-jobs`） | 参数错误，直接报错。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 脚本改动 | 默认模型为 `PaddleOCR-VL-1.8`；`--doc-type` 按类型选模型、`--model` 覆盖；财报模式及其参数、pypdf 依赖删除；失败换 KEY 重试按决策生效。 |
| 文档同步 | SKILL.md 与技能 README 按 06 号票范围改完，没有旧模型名 `PaddleOCR-VL-1.6` 与财报模式的残留描述。 |
| 测试 | `uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py` 全部通过（命令不再带 `--with pypdf`）；补 `--doc-type`、`--model` 覆盖、失败换 KEY 重试的测试。 |
| 体检脚本 | `doctor.py` 的 api 命令行去掉 `--with pypdf`。 |
| 校验与版本 | `bash checks/verify.sh` 通过；插件版本号两处一致，抬最后一位。 |
