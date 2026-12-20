# 地图：pdf-to-md 升级模型版本

Label: wayfinder:map

## Destination

定下 pdf-to-md 技能换模型的全部决策：财报类文档用 `PaddleOCR-VL-1.8`，研报类文档用 `PP-StructureV3`，财报模式（逐页提交加跨页合并）删除。本地图只定决策，不改脚本。

## Notes

- 领域：pdf-to-md 技能（`plugin/skills/pdf-to-md/`），云端解析走百度 AI Studio 的异步接口 `https://paddleocr.aistudio-app.com/api/v2/ocr/jobs`。
- 模型版本查证已完成，资料在 `.tmp/research/paddleocr-model-versions/`：`sources.md`（33 个来源）、`notes.md`（按七个问题分节）、`pages/`（23 份原文）。每个会话开始前先读 `notes.md`。
- 查证结论：最新模型是 `PaddleOCR-VL-1.8`（2026-12-03 随 PaddleOCR 3.8.0 发布，没有 1.7）；异步接口文档（12-03 更新）把它列为可选；脚本用的 18 个接口参数都没改名，但 `mergeTables` 和 `relevelTitles` 的生效条件从「关版面检测」改成「开多页重构」；返回结果的字段名都没变；配额是每个模型每日 20000 页。
- 查证发现的冲突：异步接口文档说 1.8 可选，但官方 MCP 代码把 1.8 标为「AI Studio 不支持」，三套官方 SDK 的模型枚举也都只到 1.6。实测结果是 1.8 能用，官方 MCP 那处与实况不符。
- 接口依赖点的盘点在 `.tmp/research/pdf-to-md-api/notes.md`：模型名写死在 `scripts/aistudio.py:13`（普通模式默认）和 `:39`（财报模式固定）；财报参数 19 项在 `aistudio.py:45-65`；`tests/pdf-to-md/test_pdf_to_md.py` 共 4346 行，把地址、模型名、参数、错误码逐字钉住，改常量不改测试会红。
- 对比用的脚本与产物在 `.tmp/pdf-to-md-compare/`：`compare.py`、`match.py`、`cells.py`、`nums.py`，以及各次转换的成品目录。
- 已定决策（用户确认）：
  - 脚本里写死带版本号的模型名，不保留旧名，以后升级一并改版本号。
  - 1.8 新增的参数（`useLayoutDeform`、`layoutSplitFormula`、`mergeLayoutBlocks` 等）一个都不用。
  - 财报模式本次一并删除：用户确认这个模式本来就要删，是之前忘记删除的。
  - 本地图只定决策，脚本改动与验证留到后续阶段。

## Decisions so far

- **1.8 可用、V4 不可用**：用现成 token 实测 1 页样例，`PaddleOCR-VL-1.8` 提交成功并转出完整成品（用时 2 分 35 秒）；`PP-StructureV4` 被服务拒绝，返回 `HTTP 400  code=10007  模型传参错误`；对照的 `PP-StructureV3` 正常（用时 1 秒）。官方 MCP 把 1.8 标为「AI Studio 不支持」与线上实况不符，异步接口文档把 V4 列为可选也与实况不符。见 [issues/01-verify-model-1-8-availability.md](issues/01-verify-model-1-8-availability.md)。
- **普通模式 1.8 不比 1.6 差；研报上 V3 更好但不稳定**：两份分众年报，普通模式 1.8 与 1.6 的表格行列、图片数、权益变动表完全一致，数字格式更规范（千位分隔符写对了），只有一处位数不同待看原页。研报三份里 1.8 把图表连同脚注当图片块处理，脚注丢 20 处，但多识别出目录页和一整段正文；`PP-StructureV3` 在 NVH 龙头那份上把 1.8 丢的图表百分比识别回来了、旧成品的数字一个没丢，另外两份被服务 500 拒绝或中断。旧成品确认是普通模式 1.6 转的。见 [issues/02-compare-new-output-with-existing.md](issues/02-compare-new-output-with-existing.md)。
- **保留 `PP-StructureV3`**：`PP-StructureV4` 被服务拒绝，不写进文档；`PP-StructureV3` 仍可用，1 页用时 1 秒。见 [issues/03-optional-model-after-v4-rejected.md](issues/03-optional-model-after-v4-rejected.md)。
- **删除财报模式**：财报单页模式整体删除，不留；pypdf 只服务财报单页切分，`--with pypdf` 与 pypdf 依赖一起删。见 [删除财报模式](issues/04-remove-financial-mode.md)。
- **按文档类型选模型，失败换 KEY 重试**：新增 `--doc-type {research,financial}`，默认 `financial` 用 `PaddleOCR-VL-1.8`，`research` 用 `PP-StructureV3`；`--model` 保留作显式覆盖。提交被拒、服务端判任务失败、网络异常、超时一律换 KEY 重试，每个 KEY 试 3 次，间隔固定 5 秒；所有 KEY 试完仍失败则这份报错、其余继续、最后汇总。失败不改用另一个模型重转。轮询、取结果、取图三个阶段不换 KEY（任务号属于提交它的账号），保持现有规则。见 [issues/05-model-per-document-type.md](issues/05-model-per-document-type.md)。
- **文档与测试的同步范围**：SKILL.md 的相关章节、技能 README、测试的逐字断言、doctor.py 的 api 体检命令行去掉 pypdf、插件版本号抬最后一位；不改 `docs/superpowers/` 历史文档与仓库根 README。见 [文档与测试的同步范围](issues/06-sync-scope.md)。

## Not yet specified

## Out of scope

- **旧模型名的兼容**：用户明确只有自己用，脚本写死新版本号，不做新旧并存。
- **1.8 新增参数**：本次一个都不用。
- **`scripts/aistudio_web.py` 的官网接口**：命令行入口早已移除，运行路径上不可达，本次不核对它是否随升级失效。
