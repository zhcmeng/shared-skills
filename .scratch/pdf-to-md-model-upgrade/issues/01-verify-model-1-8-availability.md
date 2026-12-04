# 实测 1.8 与 V4 在 AI Studio 接口上能不能用

Type: task
Status: resolved

## Question

AI Studio 的异步接口到底接不接受 `PaddleOCR-VL-1.8` 和 `PP-StructureV4`？

官方资料三处口径互相矛盾：异步接口文档（2026-12-03 更新）把 1.8 列为可选；官方 MCP 代码里 `_AISTUDIO_UNSUPPORTED_MODELS` 明确把 `PaddleOCR-VL-1.8` 标为 AI Studio 不支持；三套官方 SDK 的模型枚举都只到 1.6。查证时用本机环境变量里的 token 提交了三次（模型分别填 1.8、1.6、1.7），都返回 401，说明那个 token 对该接口无效或已过期，所以没能验证。

本票要做的是：拿到一个能用的 token，向 `POST https://paddleocr.aistudio-app.com/api/v2/ocr/jobs` 各提交一次 1.8 和 V4，确认能提交、能轮询到 `done`、能取回结果。模型名写错时接口返回错误码 10007。

### 已定边界

- 实测不通就停在原地，不改脚本，把实测结果报给用户。
- token 由用户提供。推荐用户在 `~/.claude/settings.json` 的 `env` 段里把 `PADDLEOCR_MCP_AISTUDIO_ACCESS_TOKEN` 换成能用的值，然后重开会话；不经过对话，也不写进仓库。
- 本票只回答「能不能用」，不改脚本里的模型名。

## Answer

实测结论：**`PaddleOCR-VL-1.8` 可用，`PP-StructureV4` 不可用。**

用现成的 token（环境变量里两个 KEY，未改动），拿技能自带的 1 页样例 `plugin/skills/pdf-to-md/assets/doctor-sample.pdf` 走技能脚本 `scripts/convert.py` 实测，三次提交：

| 模型 | 结果 | 用时 | 服务返回 |
|:---|:---|:---|:---|
| `PaddleOCR-VL-1.8` | 成功，退出码 0 | 2 分 35 秒 | 提交成功，轮询到 `done`，取回结果 |
| `PP-StructureV4` | 失败，退出码 1 | 立即 | `HTTP 400  code=10007  模型传参错误  traceId=71dcfeb0-08da-4eb9-a449-6edd9286d5fe` |
| `PP-StructureV3`（对照） | 成功，退出码 0 | 1 秒 | 提交成功，轮询到 `done`，取回结果 |

1.8 与 V3 转出的成品正文都完整，校验标记 `DOCTOR-SAMPLE-8642` 都在。

要点：

- 官方异步接口文档把 `PP-StructureV4` 列为可选模型，但服务实际不接受这个名字。V3 同一时刻提交成功，说明不是 PP-Structure 系列整体不可用，也不是 token 或配额问题。
- 官方 MCP 把 1.8 标为「AI Studio 不支持」，这一处与线上真实状态不符——1.8 在异步接口上能用。
- 之前查证时三次提交都返回 401，是查证环境没读到 token，不是 token 失效。
- 1.8 处理这一页用了 2 分 35 秒，V3 用了 1 秒。两者结构不同（1.8 是版面分析加视觉语言模型，V3 是多个模块串联），不能直接比快慢，但 1.8 的耗时值得在对比票里留意。

后续票要处理的新决策：`PP-StructureV4` 升级不了，普通模式那个可选模型怎么办（见票 03）。
