# skill-up v0.17.0 适配 test-case-design

## 目标

让 `/shared-skills:test-case-design` 的 skill-up 评测方案、参考说明、版本锁定和测试约束与 `skill-up v0.17.0` 一致，同时保持本仓库的跑测规则：分三遍跑、逐遍停下检查，`pass_threshold` 使用 `1.0`（跑法与通过口径见 `plugin/rules/skill-up-run-pass-criteria.md`）。

本计划只处理已经纳入地图的适配范围，不修改上游 `skill-up` 源码，也不把未发布的 `main` 当作版本目标。

## 前提

- 目标版本是 `skill-up v0.17.0`（2026-12-08 发布）。
- 本机 `skill-up --version` 当前是 `0.16.0`，阶段 3 升到 `0.17.0`。
- `C:\Study\skill-up` 已有官方仓库源码和 v0.13.0 至 v0.17.0 标签，可用于静态对照；不运行其中的源码、脚本或构建工具。
- 版本差异与当前文件影响已经记录在 `docs/research/skill-up-version-diff/notes.md`。
- `plugin/skills/test-case-design/SKILL.md` 与相关检查文件目前没有确定的版本适配修改；`plugin/rules/skill-up-run-pass-criteria.md` 要补两处（判据明细字段名、同一批多回怎么分辨），见阶段 3 设计。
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

### 阶段 3：统一 test-case-design 的文档、模板和规则

- **目的**：让技能说明与 `skill-up v0.17.0`、本仓库跑测规则完全一致：跑测纪律只在规则文件一处，技能文档用指针引用；第七份实施方案从四块改三块，删「怎么跑、报告落在哪」；三处版本锁定统一 `v0.17.0`；v0.17.0 的配置校验补进 `usage-notes.md`。
- **设计文档**：[阶段 3 设计](stages/stage-design-3.md)。
- **改哪些文件**：
  - `plugin/skills/test-case-design/README.md`；
  - `plugin/skills/test-case-design/references/文档模板.md`；
  - `plugin/skills/test-case-design/references/文档示例.md`；
  - `plugin/rules/skill-up-run-pass-criteria.md`（补两处：判据明细字段名、同一批多回怎么分辨）；
  - `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`；
  - `docs/maintainers/test-case-design.md`（来源体例与 3.3 核验索引）；
  - `plugin/skills/test-case-design/scripts/check_docs.py`；
  - `tests/test-case-design/test_check_docs.py` 与 `tests/test-case-design/test_check_landing.py`；
  - `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`（版本号 1.41.4）；
  - `plan.md` 与 `map.md`。
  - 不改 `evals/` 下的存量产出（七份 `Implementation Specification.md` 等）。
- **关键实现点**：按阶段 3 设计执行——删「怎么跑、报告落在哪」块；`check_docs.py` 的 `IMPL_BLOCKS` 四块改三块；成品落点小节 1.4→1.3；`usage-notes.md` 来源标注去掉源码文件名与「未实跑」；本机升到 skill-up 0.17.0 后重跑九份 `validate`。
- **完成判据**：见阶段 3 设计的「完成判据」一节；不改变 `plugin/skills/test-case-design/SKILL.md` 的职责边界。

### 阶段 4：验证规则、测试和端到端配置

- **目的**：证明适配后的文档和锁定关系没有破坏现有检查链，并确认跑测规则仍与 v0.17.0 行为相容。
- **改哪些文件**：通常不修改；只有测试暴露出与适配目标直接相关的约束时，才修改对应测试或检查文件。
- **关键实现点**：
  - 使用 `skill-up v0.17.0 validate` 检查九份批次配置；
  - 运行 `bash tests/run.sh test-case-design`；
  - 运行 `bash checks/verify.sh test-case-design`（含 `90-test-case-design.sh` 与 `25-rules-sync.sh`）；
  - 核对规则文件的两处补充已到位，且第 27 行与 v0.17.0 的 `result.json` 结构一致；
  - 认证和引擎条件满足时，用代表性配置按规则分三遍跑（每遍 `--iteration 0`，逐遍停下看结果），检查三遍结果与退出码；
  - 记录实际失败、环境阻塞和未运行的项目，不用“配置校验通过”代替评测运行通过。
- **完成判据**：配置校验、技能测试和相关检查通过；代表性运行若执行则三遍均符合规则；若无法运行，明确记录阻塞，不宣称端到端验证完成。

## 依赖关系

```text
阶段 1：运行时事实验证
   |
   v
阶段 2：参考资料与版本锁定
   |
   v
阶段 3：文档、模板与规则统一
   |
   v
阶段 4：规则、测试与端到端验收
```

阶段 1 的结果决定阶段 2 中哪些运行时说法可以写成确定结论。阶段 2 先统一版本和 usage-notes，阶段 3 再据此改模板与示例；阶段 4 必须在前面阶段完成后执行，避免用旧版本锁定或旧文档验收新配置。

## 范围外

- 不修改 `C:\Study\skill-up` 上游源码、构建配置或发布文件。
- `plugin/rules/skill-up-run-pass-criteria.md` 只补本次核实的两次（判据明细字段名、同一批多回怎么分辨），不迁进技能、不改 `paths:` 按需命中的方式。
- 不修改 `plugin/skills/test-case-design/SKILL.md` 的职责和调用流程，除非后续发现其直接描述了已改变的 skill-up 行为。
- 不升级或重写 `/skill-upper` 本身；本次只处理 `test-case-design` 对它及 skill-up 的使用说明。
- 不迁移、重写与本适配无关的评测技能、规则、测试或版本号。
- 不把完整模型评测结果、认证状态或网络可用性当作源代码版本差异的结论。
