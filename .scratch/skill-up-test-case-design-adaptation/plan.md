# skill-up v0.16.0 适配 test-case-design

## 目标

让 `/shared-skills:test-case-design` 的 skill-up 评测方案、参考说明、版本锁定和测试约束与 `skill-up v0.16.0` 一致，同时保持本仓库的跑测规则：默认使用 `--iteration 3`，每一轮都必须通过，`pass_threshold` 使用 `1.0`。

本计划只处理已经纳入地图的适配范围，不修改上游 `skill-up` 源码，也不把未发布的 `main` 当作版本目标。

## 前提

- 目标版本是 `skill-up v0.16.0`。
- 本机 `skill-up --version` 已确认是 `0.16.0`。
- `C:\Study\skill-up` 已有官方仓库源码和 v0.13.0 至 v0.16.0 标签，可用于静态对照；不运行其中的源码、脚本或构建工具。
- 版本差异与当前文件影响已经记录在 `docs/research/skill-up-version-diff/notes.md`。
- `plugin/rules/skill-up-run-pass-criteria.md`、`plugin/skills/test-case-design/SKILL.md`、相关检查文件目前没有确定的版本适配修改。
- 阶段 1 已定论四条事实（2026-12-06）：错误文本已实跑；点文件夹具已实跑，推翻 `usage-notes.md` 第 38 行；MCP 工具名按官方文档加源码一致性，未实跑；`judge.output.mode: file` 按源码写，未实跑。记录在 `docs/research/skill-up-version-diff/pages/09-stage1-runtime-evidence.md`。

## 阶段

### 阶段 1：验证 v0.16.0 运行时事实（2026-12-06 已执行）

- **目的**：把影响文档措辞的未决事实分成“已证实、待验证、无法验证”，避免用源码推断替代实际运行结果。
- **改哪些文件**：只更新 `docs/research/skill-up-version-diff/` 下的研究记录；如验证结果改变地图决策，再更新 `.scratch/skill-up-test-case-design-adaptation/map.md` 与对应 issue。
- **设计文档**：[阶段 1 设计](stages/stage-design-1.md)
- **实际做了什么**：
  - 在 `versions/v0.16.0/` 上逐条核对了 `notes.md` 与 `sources.md` 引用的全部行号，修正偏差，记入 `notes.md` 第 9.6 节；
  - 用本机 `skill-up v0.16.0` 跑了七份 `validate` 配置，拿到严格解析与校验的完整报错文本（加载期 `yaml: unmarshal errors:` 加行号与 Go 类型名，校验期 `validation failed: validation errors:` 加列表项）；
  - 用 `engine.custom` 本地脚本引擎加 `rule_based` 的 `files_exist` 实跑点文件夹具，三遍全 PASS，并做了反向对照实验确认判据能判 FAIL。**结论推翻了 `usage-notes.md` 第 38 行**：v0.16.0 的 `type: none` 铺夹具不跳过点文件；
  - MCP 工具名与 `judge.output.mode: file` 两项没有实跑：前者有官方 `judge-types.md:27,37` 的陈述加源码两侧一致，后者由 `internal/judge/agent_judge_file.go` 与 `agent_judge.go:932-946` 确定了模板、占位符要求、失败表现与恢复规则。
- **产出**：`docs/research/skill-up-version-diff/pages/09-stage1-runtime-evidence.md`（入库）；`notes.md` 第 9.5、9.6 节与 `sources.md` 已按结果更新；`map.md` 的 Not yet specified 三条已定论。
- **完成判据**：每个未决事实都有运行结果、来源路径和明确分类；若环境阻塞，记录阻塞原因和未完成项，不伪造结论。
- **04 号票已改**（2026-12-06）：原定实跑 `judge.output.mode: file`，源码核对后改为不跑、按源码写、标注未实跑。

### 阶段 2：更新 skill-up 参考资料与版本锁定（2026-12-07 已执行）

- **目的**：让评测方案的版本声明、使用说明和 v0.16.0 的实际规则一致。
- **改哪些文件**：
  - `plugin/skills/test-case-design/references/评测方案/skill-up/README.md`；
  - `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`；
  - `tests/test-case-design/test_example.py`；
  - `docs/maintainers/test-case-design.md`（05 号票的连带改动：来源规则、3.3 核验索引、3.4 节）；
  - `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`（版本号）。
- **设计文档**：[阶段 2 设计](stages/stage-design-2.md)
- **实施计划**：[阶段 2 实施计划](stages/stage-plan-2.md)
- **实际做了什么**：
  - 版本锁定三处同步到 `v0.16.0`（2026-11-17），维护者文档 3.4 节补上第三处；
  - 来源规则从两类扩成三类（05 号票），`usage-notes.md` 第 7 行与维护者文档第 42 行、3.1 节、3.2 节同步；
  - `usage-notes.md` 八处条目按 v0.16.0 改写：第 38 行（点文件不跳过，阶段 1 实跑推翻原文）、第 43 行（frontmatter `name`）、第 45 行（case 层 `skills` 加载期报错）、第 79 行（`mcp__<server>__<tool>`）、第 82 行（`pass_threshold` 默认 0.7）、第 83 行（`report.formats` 校验）、第 84 行（围栏与 `judge.output.mode: file`）、第 95 行（case 层 `setup_steps` 加载期报错）；
  - 第 84 行原文「包在代码围栏里不算」在 v0.16.0 是反的，按源码改成「纯 JSON 或一层完整 ` ```json ` 围栏都算」，并列出各拒绝形态的报错文本；
  - 新增五条：退出码只有 0 和 1、`--cleanup-sessions` 与 `environment.cleanup_sessions`、mock MCP 只支持 stdio、mocked MCP 的 `tools` map 与响应参数模板、`repo_fixture` 基准是 eval root；
  - 维护者文档 3.3 核验索引改 2 行、加 13 行，源码类条目写文件与行号；
  - 插件版本号从 `1.39.0` 抬到 `1.39.1`（执行期间另一个会话把版本抬到了 1.39.0，计划的 1.38.2 作废）。
- **产出**：六份文件改动；`bash tests/run.sh test-case-design` 与 `bash checks/verify.sh test-case-design` 全部通过；三处版本锁定一致。
- **完成判据**：参考资料不再把 v0.14.0 行为当作当前版本行为；测试中的版本锁定与 README 一致；所有未验证内容都有明确边界。

### 阶段 3：统一 test-case-design 的文档、模板和评测规格

- **目的**：消除技能说明与本仓库跑测规则之间的冲突，并让后续产出的设计稿使用 v0.16.0 可接受的字段层级。
- **改哪些文件**：
  - `plugin/skills/test-case-design/README.md`；
  - `plugin/skills/test-case-design/references/文档模板.md`；
  - `plugin/skills/test-case-design/references/文档示例.md`；
  - 必要时更新 `evals/translate-docs/test-case-design/Implementation Specification.md`；
  - 必要时更新 `evals/plain-language/test-case-design/Implementation Specification.md`。
- **关键实现点**：
  - 将三处“同一批默认跑一遍”改为遵循本仓库默认三轮跑测规则，或直接引用规则文件；
  - 保持 `--iteration` 的追加和汇总语义不变；
  - 将评测批次级字段和用例级字段的边界写准确，避免把 `skills`、`setup_steps` 等批次级字段放入 case；
  - 保留与用户语言、字段名、验收口径有关的既有业务文本，不因版本升级改写无关内容。
- **完成判据**：README、模板、示例和实施规格不会再指导出违反本仓库跑测规则或 v0.16.0 严格解析规则的方案；不改变 `plugin/skills/test-case-design/SKILL.md` 的职责边界。

### 阶段 4：验证规则、测试和端到端配置

- **目的**：证明适配后的文档和锁定关系没有破坏现有检查链，并确认跑测规则仍与 v0.16.0 行为相容。
- **改哪些文件**：通常不修改；只有测试暴露出与适配目标直接相关的约束时，才修改 `tests/test-case-design/test_example.py` 或对应检查文件。
- **关键实现点**：
  - 使用 `skill-up v0.16.0 validate` 检查现有五份批次配置；
  - 运行 `tests/test-case-design/test_example.py`；
  - 运行 `checks/verify.d/90-test-case-design.sh` 和 `checks/verify.d/25-rules-sync.sh`；
  - 核对 `plugin/rules/skill-up-run-pass-criteria.md` 不需要因四个上游版本变化而改动；
  - 认证和引擎条件满足时，用代表性配置执行 `skill-up run --iteration 3`，检查三轮结果、退出码和汇总行；
  - 记录实际失败、环境阻塞和未运行的项目，不用“配置校验通过”代替评测运行通过。
- **完成判据**：配置校验、技能测试和相关检查通过；代表性运行若执行则三轮均符合规则；若无法运行，明确记录阻塞，不宣称端到端验证完成。

## 依赖关系

```text
阶段 1：运行时事实验证
   |
   v
阶段 2：参考资料与版本锁定
   |
   v
阶段 3：文档、模板与评测规格统一
   |
   v
阶段 4：规则、测试与端到端验收
```

阶段 1 的结果决定阶段 2 中哪些运行时说法可以写成确定结论。阶段 2 先统一版本和 usage-notes，阶段 3 再据此改模板与产出规格；阶段 4 必须在前面阶段完成后执行，避免用旧版本锁定或旧文档验收新配置。

## 范围外

- 不修改 `C:\Study\skill-up` 上游源码、构建配置或发布文件。
- 不修改 `plugin/rules/skill-up-run-pass-criteria.md`，除非后续出现与 v0.16.0 实际行为直接冲突的新证据。
- 不修改 `plugin/skills/test-case-design/SKILL.md` 的职责和调用流程，除非后续发现其直接描述了已改变的 skill-up 行为。
- 不升级或重写 `/skill-upper` 本身；本次只处理 `test-case-design` 对它及 skill-up 的使用说明。
- 不迁移、重写与本适配无关的评测技能、规则、测试或版本号。
- 不把完整模型评测结果、认证状态或网络可用性当作源代码版本差异的结论。
