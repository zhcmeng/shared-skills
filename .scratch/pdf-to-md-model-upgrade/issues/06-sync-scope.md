# 文档与测试的同步范围

Type: grilling
Status: resolved

## Question

换模型、删财报模式、命令行接口变更之后，文档、测试、体检脚本和插件版本号要同步哪些地方？

地图 Not yet specified 原条目：「文档与测试的同步范围：SKILL.md、根 README、测试里的逐字断言、体检脚本、插件版本号抬升。这些是执行阶段的改动清单，等对比结论定了再排。」对比结论已由 02 号票定下，这条可以排了。

## Answer

同步范围如下；都是执行阶段的改动清单，本票只定范围、不改文件。

### 文档

- `plugin/skills/pdf-to-md/SKILL.md`
  - frontmatter 的 `description` 与 `argument-hint`（3–4 行）：去掉「财报加 `--source-type financial` 逐页提交」与 `[--source-type financial]`，改成 `--doc-type` 的说法。
  - 调用命令（52 行）去掉 `--with pypdf`。
  - 参数表（62–64 行）：`--model` 默认值改 `PaddleOCR-VL-1.8`，说明改成「传了 `--model` 就用它，不看 `--doc-type`」；删 `--source-type`、`--page-jobs` 两行；新增 `--doc-type {research,financial}` 行（默认 `financial` 用 `PaddleOCR-VL-1.8`，`research` 用 `PP-StructureV3`）。
  - 删「财报：逐页提交」整节（78–92 行）。
  - 调试目录说明（104–112 行）删掉财报专属条目：`page-*-attempt-*.jsonl`、`page-*-attempt-*.json`、`pages/`、`before-merge.jsonl`、`after-merge.jsonl`。
  - 「两个模型怎么挑」（147–159 行）：默认模型改 `PaddleOCR-VL-1.8`；按 `--doc-type` 选模型；删「财报模式固定用它」「普通模式要换就显式传」这类旧说法。
  - 「配额与错误」（161–165 行）：补 05 号票的失败换 KEY 重试规则。
  - 「已知局限」（169–174 行）：删财报模式相关条目（逐页提交、只收本地 PDF 等）；普通模式跨页表格那条按新说法改写。
- `plugin/skills/pdf-to-md/README.md`
  - 测试命令（31 行）去掉 `--with pypdf`；
  - 删「`pypdf` 只有财报单页模式用……」那条说明（39 行）。
- 仓库根 `README.md` 不同步：只列技能名 `pdf-to-md`，没有模型与财报的描述。

### 测试

- `tests/pdf-to-md/test_pdf_to_md.py`
  - 钉住旧模型名、旧参数（`--source-type`、`--page-jobs`）、旧错误文案和旧行为的逐字断言，改成新行为；
  - 删财报模式测试：`TestFinancialSinglePage`、`TestSplitPdfPages`（2937–3258 行）；
  - `TestDoctorSmokeCheck` 的 api 命令行断言（4116、4125 行附近）去掉 pypdf；
  - 补 `--doc-type` 选模型、`--model` 覆盖、失败换 KEY 重试的测试。

### 体检脚本

- `plugin/skills/pdf-to-md/scripts/doctor.py`：`smoke_command` 的 api 命令行（243–245 行）去掉 `--with pypdf`。

### 插件版本号

- 按仓库 `CLAUDE.md` 的判据，技能的命令行接口变了（删 `--source-type`、`--page-jobs`，增 `--doc-type`），抬最后一位；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致（当前 1.45.19；执行时按当时的版本号抬最后一位）。

### 不同步

- `docs/superpowers/` 下的历史设计、计划文档：历史记录，不改。
