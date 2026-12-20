# pdf-to-md-model-upgrade 实施计划

## 目标

把 `pdf-to-md` 技能升级到 `PaddleOCR-VL-1.8` 并删除财报模式：新增 `--doc-type {research,financial}`（默认 `financial`，`financial` 用 `PaddleOCR-VL-1.8`，`research` 用 `PP-StructureV3`），`--model` 保留作显式覆盖；提交相关失败换 KEY 重试（每个 KEY 3 次，间隔固定 5 秒）；删除财报单页模式与 pypdf 依赖；同步 SKILL.md、技能 README、`doctor.py`、测试，交付前抬插件版本号。

## 前提

- 需求两份文档已就绪：[requirements.md](requirements.md)、[nonfunctional-requirements.md](nonfunctional-requirements.md)，Status 都是 `ready`（用户 2026-12-20 核对）。
- wayfinder 已收尾：[map.md](map.md) 的 6 张票全部 `resolved`，`Not yet specified` 为空。决策票：1.8 可用、V4 不可用（01）；新旧输出对比（02）；保留 `PP-StructureV3`（03）；删除财报模式（04）；按文档类型选模型、失败换 KEY 重试（05）；文档与测试的同步范围（06）。
- 现状：`plugin/skills/pdf-to-md/scripts/aistudio.py` 的 `DEFAULT_MODEL` 与 `FINANCIAL_MODEL` 都是 `PaddleOCR-VL-1.6`；`convert.py` 有 `--source-type {general,financial}`、`--page-jobs` 与财报单页逻辑（`split_pdf_pages`、单页重试、跨页表格合并）；`doctor.py` 的 api 体检命令行带 `--with pypdf`；测试 `tests/pdf-to-md/test_pdf_to_md.py` 4346 行；插件版本号两处都是 `1.45.19`。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

**类型**：架构设计

> 完成记录：结论文档 [architecture-design.md](architecture-design.md) 正文写「本层不适用」与依据，`Status: frozen`；用户 2026-12-20 确认。

**目的**

判断本需求是否改变 shared-skills 插件的系统边界、模块划分、依赖方向、变化范围与技术部署约束。判断：本层不适用。依据：改的是 `plugin/skills/pdf-to-md/` 技能内的脚本、文档与它的测试；脚本仍是本机命令行程序调 AI Studio 云端接口，不外扩系统边界；仍是原来的几个脚本（`aistudio.py`、`convert.py`、`markdown.py`、`doctor.py`），不新增、不拆分模块；删掉 pypdf 依赖只是少一个财报模式用的第三方包，不改变脚本之间的调用方向；不新增技术，不改安装与交付方式（仍随插件分发、`uv run` 运行）。

**改哪些文件**

- 新增 `.scratch/pdf-to-md-model-upgrade/architecture-design.md`（结论文档，正文只写「本层不适用」与依据）

**关键实现点**

1. 按架构层职责判不适用，不套技能模板栏目，正文一段结论加依据。
2. `Status` 走 `draft` → 用户确认 → `frozen`；不派 builder check。

**完成判据**

- 用户确认判断与依据，`architecture-design.md` 的 `Status` 为 `frozen`。

**结论来源**

本计划提交时用户对阶段 1、2 是否适用的确认。

---

### 阶段 2：高层设计（全局）（已完成）

**类型**：高层设计

> 完成记录：结论文档 [high-level-design.md](high-level-design.md) 正文写「本层不适用」与依据，`Status: frozen`；用户 2026-12-20 确认。

**目的**

判断本需求是否存在跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。判断：本层不适用。依据：转换流程仍是「整份 PDF 提交 → 轮询任务 → 取结果 → 落盘」，不新增跨组件、跨模块的数据流；外部通信仍是同一个 AI Studio 异步接口（地址与请求结构不变，只换模型名、删掉财报单页的参数组）；失败换 KEY 重试只在提交、轮询失败的处理内部；持久化仍只有输出目录里的 Markdown 与图片，没有事务边界。

**改哪些文件**

- 新增 `.scratch/pdf-to-md-model-upgrade/high-level-design.md`（结论文档，正文只写「本层不适用」与依据）

**关键实现点**

1. 同阶段 1。

**完成判据**

- 用户确认判断与依据，`high-level-design.md` 的 `Status` 为 `frozen`。

**结论来源**

同阶段 1。

---

### 阶段 3：开发（模型升级、删除财报模式、文档与测试同步）（已完成）

**类型**：开发

> 完成记录：设计文档 [stages/stage-design-3.md](stages/stage-design-3.md) 经 builder check 与用户批准；实施计划 [stages/stage-plan-3.md](stages/stage-plan-3.md) 的 8 个任务按 TDD 执行完；`uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py` 339 个测试通过，`bash checks/verify.sh` 通过；两处版本号一起抬到 `1.45.21`（HEAD 431cc26 已把此前版本抬到 1.45.20）；全新上下文的评审复核无 Critical/Important，6 条 Minor 已处理；用户 2026-12-21 要求提交。

**目的**

按已定决策改 `pdf-to-md` 技能：默认模型换成 `PaddleOCR-VL-1.8`；新增 `--doc-type {research,financial}` 按文档类型选模型；提交相关失败换 KEY 重试（每个 KEY 3 次，间隔固定 5 秒）；删除财报单页模式与 pypdf 依赖；同步 SKILL.md、技能 README、`doctor.py`、测试并抬插件版本号。

**改哪些文件**

- `plugin/skills/pdf-to-md/scripts/aistudio.py`（默认模型；删 `FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`）
- `plugin/skills/pdf-to-md/scripts/convert.py`（新增 `--doc-type`；删财报模式相关逻辑、`--source-type`、`--page-jobs`；失败换 KEY 重试）
- `plugin/skills/pdf-to-md/scripts/doctor.py`（api 体检命令行去 `--with pypdf`）
- `plugin/skills/pdf-to-md/SKILL.md`（按 06 号票范围同步）
- `plugin/skills/pdf-to-md/README.md`（测试命令去 `--with pypdf`，删 pypdf 说明）
- `tests/pdf-to-md/test_pdf_to_md.py`（删财报模式测试，改逐字断言，补新行为测试）
- `stages/stage-design-3.md`、`stages/stage-plan-3.md`（开发阶段的设计文档与实施计划）
- 交付前：`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（版本号一起抬最后一位，两处一致；当前 `1.45.19`）

**关键实现点**

1. **模型与选型**：`financial` 用 `PaddleOCR-VL-1.8`，`research` 用 `PP-StructureV3`；`--doc-type` 默认 `financial`，批量转换一个目录时对整批生效；`--model` 传了就用它，不看 `--doc-type`；模型名写死带版本号的写法；`PaddleOCR-VL-1.8` 新增的参数一个都不用。
2. **失败换 KEY 重试**：适用服务返回 5xx（500、502、503、504）、请求超时、网络异常、服务端判任务失败（轮询到 `failed`）；每个 KEY 试 3 次，间隔固定 5 秒；所有 KEY 试完仍失败则这份报错、其余继续、最后汇总；失败不切换模型。轮询、取结果、取图三个阶段不换 KEY，保持现有规则（额度用完换下一个 KEY；限流冷却换 KEY，轮询被限流同 KEY 等 5 秒最多 3 次；KEY 失效换下一个 KEY；裸 429 先等 5 秒同 KEY 重试一次）。
3. **删除财报模式**：删 pypdf 切单页（`split_pdf_pages`）、逐页提交与单页重试、跨页表格合并、`FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`、`--source-type`、`--page-jobs`、`--with pypdf` 与 pypdf 依赖、文档与测试里的财报内容；`--source-type` 彻底去掉，不保留「传了报错」的兼容写法；普通模式行为不变（整本提交、三个开关、跨页表格断开）。
4. **文档与测试同步**：按 [文档与测试的同步范围](issues/06-sync-scope.md) 列出的范围逐项同步；不改 `docs/superpowers/` 历史文档、仓库根 `README.md`、`scripts/aistudio_web.py`。
5. **交付前**：抬插件版本号（两处一致，抬最后一位），跑 `bash checks/verify.sh`。

**完成判据**

- [requirements.md](requirements.md)「怎么算做完」的验收条件全部满足：`uv run --with requests --with lxml --with tabulate python tests/pdf-to-md/test_pdf_to_md.py` 全部通过；`bash checks/verify.sh` 通过；插件版本号两处一致且抬最后一位；SKILL.md 与 README 无旧模型名 `PaddleOCR-VL-1.6` 与财报模式残留描述。
- 设计文档经 builder check 与用户批准；`superpowers:writing-plans` 写出 `stages/stage-plan-3.md`；执行结果经用户确认。

**设计文档**

`stages/stage-design-3.md`：按 `superpowers:brainstorming` 写，判据来自 `shared-skills:detailed-design`；语言判据按需读 `shared-skills:language-idioms`（当前只收录 Erlang 判据，本需求是 Python 脚本改动，不引用语言判据）；builder check 与用户批准后，用 `superpowers:writing-plans` 写 `stages/stage-plan-3.md` 再执行。

**结论来源**

[map.md](map.md) 的 6 张已解决票（01–06）与 [requirements.md](requirements.md)「改动项与改动边界」。

## 依赖关系

```text
阶段 1 ─→ 阶段 2 ─→ 阶段 3
```

- 阶段 1、2 判为不适用，不执行，只产出结论文档，经用户确认后冻结。
- 阶段 3 在阶段 1、2 冻结之后开始；按开发阶段流程：设计文档 → builder check → 用户批准 → `superpowers:writing-plans` → 执行。
- 版本号不另开阶段，放在阶段 3 的完成判据里。

## 范围外

- 旧模型名兼容：不保留 `PaddleOCR-VL-1.6`，不做新旧并存。
- 1.8 新增参数：`useLayoutDeform`、`layoutSplitFormula`、`mergeLayoutBlocks` 等一个都不用。
- `scripts/aistudio_web.py`：不改，不核对它是否随升级失效。
- `docs/superpowers/` 下的历史设计与计划文档：不改。
- 仓库根 `README.md`：不改。
- 自动路由：不按文档内容自动判断是研报还是财报。
- 测评：`evals/` 下没有 pdf-to-md 的评测配置，本需求不设测评阶段。
- 已安装的插件缓存副本：不改，由使用者重装插件取得。
