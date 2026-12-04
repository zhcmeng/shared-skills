# 地图：pdf-to-md 升级模型版本

Label: wayfinder:map

## Destination

定下 pdf-to-md 技能从 `PaddleOCR-VL-1.6` 升到 `PaddleOCR-VL-1.8`、从 `PP-StructureV3` 升到 `PP-StructureV4` 的全部决策：升级后线上能不能用、转出来的成品比不比 1.6 差、财报参数要不要跟着调。本地图只定决策，不改脚本。

## Notes

- 领域：pdf-to-md 技能（`plugin/skills/pdf-to-md/`），云端解析走百度 AI Studio 的异步接口 `https://paddleocr.aistudio-app.com/api/v2/ocr/jobs`。
- 模型版本查证已完成，资料在 `.tmp/research/paddleocr-model-versions/`：`sources.md`（33 个来源）、`notes.md`（按七个问题分节）、`pages/`（23 份原文）。每个会话开始前先读 `notes.md`。
- 查证结论：最新模型是 `PaddleOCR-VL-1.8`（2026-12-03 随 PaddleOCR 3.8.0 发布，没有 1.7）；异步接口文档（12-03 更新）把它列为可选；脚本用的 18 个接口参数都没改名，但 `mergeTables` 和 `relevelTitles` 的生效条件从「关版面检测」改成「开多页重构」；返回结果的字段名都没变；配额是每个模型每日 20000 页。
- 查证发现的冲突：异步接口文档说 1.8 可选，但官方 MCP 代码把 1.8 标为「AI Studio 不支持」，三套官方 SDK 的模型枚举也都只到 1.6。哪一处代表线上真实状态，文档里判不出来，只能实测。
- 接口依赖点的盘点在 `.tmp/research/pdf-to-md-api/notes.md`：模型名写死在 `scripts/aistudio.py:13`（普通模式默认）和 `:39`（财报模式固定）；财报参数 19 项在 `aistudio.py:45-65`；`tests/pdf-to-md/test_pdf_to_md.py` 共 4346 行，把地址、模型名、参数、错误码逐字钉住，改常量不改测试会红。
- 已定决策（用户确认）：
  - 脚本里写死带版本号的新模型名，不保留旧名，以后升级一并改版本号。
  - `PP-StructureV3` 一起换成 `PP-StructureV4`。
  - 1.8 新增的参数（`useLayoutDeform`、`layoutSplitFormula`、`mergeLayoutBlocks` 等）一个都不用。
  - 先实测再改：实测不通就停在原地，不动脚本。
  - 财报模式要拿旧成品做对比重测。
  - 对比结果比旧成品差时，停下来问用户，不自行决定升级还是回退。
  - 本地图只定决策，脚本改动与验证留到后续阶段。
- 财报模式本次一并删除：用户确认这个模式本来就要删，是之前忘记删除的。对比与验证只看普通模式。

## Decisions so far

- **1.8 可用、V4 不可用**：用现成 token 实测 1 页样例，`PaddleOCR-VL-1.8` 提交成功并转出完整成品（用时 2 分 35 秒）；`PP-StructureV4` 被服务拒绝，返回 `HTTP 400  code=10007  模型传参错误`；对照的 `PP-StructureV3` 正常（用时 1 秒）。官方 MCP 把 1.8 标为「AI Studio 不支持」与线上实况不符，异步接口文档把 V4 列为可选也与实况不符。见 [issues/01-verify-model-1-8-availability.md](issues/01-verify-model-1-8-availability.md)。

## Not yet specified

- 文档与测试的同步范围：SKILL.md、根 README、测试里的逐字断言、体检脚本、插件版本号抬升。这些是执行阶段的改动清单，等对比结论定了再排。

## Out of scope

- **旧模型名的兼容**：用户明确只有自己用，脚本写死新版本号，不做新旧并存。
- **1.8 新增参数**：本次一个都不用。
- **`scripts/aistudio_web.py` 的官网接口**：命令行入口早已移除，运行路径上不可达，本次不核对它是否随升级失效。
