# requirements-doc-format 实施计划

## 目标

按 `.scratch/requirements-doc-format/requirements.md`（用户 2026-12-15 核对），优化 `requirements-doc` 与 `nonfunctional-requirements` 两个技能提供的模板与整理规则：产出文档改为表格化形态；`requirements.md` 的栏目标题调整（「输入边界」改名「输入与取值范围」、新增「改动项与改动边界」、「验收口径」改名「怎么算做完」），`nonfunctional-requirements.md` 的六个标题不变；同步两个技能与 `coding-workflow` 的文字，交付时抬插件版本号。评测同步由独立的测评阶段处理。

## 前提

- `requirements.md` 的 Status 为 ready；`nonfunctional-requirements.md` 的 Status 为 ready（整份不适用）。
- 决策依据：[map.md](map.md) 的 Decisions so far、[票 01 需求文档的栏目名改得更通俗](issues/01-plain-headings.md)。
- 形态示例在 `.tmp/requirements-doc-format/`（用户已确认，临时文件）：`sample-requirements.md`、`sample-nonfunctional-requirements.md`、`sample-nonfunctional-requirements-na.md`。
- 现状：两份模板仍是旧形态（八栏列表；六栏只有栏目名）；评测仍按旧的八个栏目标题检查，按用户决定评测同步不在本轮开发阶段做。
- 仓库规则：改动 `plugin/` 须把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬高，两处一致；对原有内容的修改抬最后一位。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 完成记录：结论文档 [architecture-design.md](architecture-design.md) 正文写「本层不适用」与依据，`Status: frozen`；用户已确认。提交号 7ac8169（2026-12-15，与阶段 3、4 同一提交首次入库）。

**类型**：架构设计

**目的**

判断本需求是否改变 shared-skills 插件的系统边界、模块划分、依赖方向、变化范围与技术部署约束。判断：本层不适用。依据：本次改动是技能模板与 `SKILL.md` 的文本、插件版本号，不改变系统边界、模块划分、依赖方向、变化范围、技术与部署约束。判断与依据待用户确认。

**改哪些文件**

- 新增 `.scratch/requirements-doc-format/architecture-design.md`（结论文档）

**关键实现点**

1. 按架构层职责判不适用；正文只写「本层不适用」与依据，不套技能模板栏目。
2. 用户确认后 `Status: frozen`，不要求 builder check。

**完成判据**

- 结论文档经用户确认，`Status: frozen`。

### 阶段 2：高层设计（全局）（已完成）

> 完成记录：结论文档 [high-level-design.md](high-level-design.md) 正文写「本层不适用」与依据，`Status: frozen`；用户已确认。提交号 7ac8169（2026-12-15，与阶段 3、4 同一提交首次入库）。

**类型**：高层设计

**目的**

判断本需求是否存在跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。判断：本层不适用。依据：本次改动是技能模板与 `SKILL.md` 的文本、插件版本号，不涉及跨组件数据流、通信协议、持久化与事务边界。判断与依据待用户确认。

**改哪些文件**

- 新增 `.scratch/requirements-doc-format/high-level-design.md`（结论文档）

**关键实现点**

1. 按高层层职责判不适用；正文只写「本层不适用」与依据，不套技能模板栏目。
2. 用户确认后 `Status: frozen`，不要求 builder check。

**完成判据**

- 结论文档经用户确认，`Status: frozen`。

### 阶段 3：开发（模板与技能说明改为表格化、调整栏目标题）（已完成）

> 完成记录：提交 7ac8169（2026-12-15）；两份模板、两个技能的 `SKILL.md`、`README.md` 与 `coding-workflow/SKILL.md` 改为表格化写法与新栏目标题，插件版本号两处一致抬起；`bash checks/verify.sh` 全量通过。

**类型**：开发

**目的**

按用户确认的形态改写 `requirements-doc` 与 `nonfunctional-requirements` 的模板与整理规则：`requirements.md` 模板改为九栏（新栏目标题、表头列名、示例行、总则）；`nonfunctional-requirements.md` 模板给五个内容栏目表头与示例行，并补某栏无适用约束、整份不适用两种写法；两个技能的 `SKILL.md`、`coding-workflow/SKILL.md` 与 README 的对应文字同步；交付时抬插件版本号。

**改哪些文件**

- `plugin/skills/requirements-doc/references/requirements-template.md`
- `plugin/skills/requirements-doc/SKILL.md`
- `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`
- `plugin/skills/nonfunctional-requirements/SKILL.md`、`README.md`（若提到旧栏目名或旧栏目数）
- `plugin/skills/coding-workflow/SKILL.md`（核对维度用词、模板引用等被牵动处）
- `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`
- 新增 `stages/stage-design-3.md`、`stages/stage-plan-3.md`

**关键实现点**

1. 栏目标题与顺序：Status、范围内、范围外、触发条件、输入与取值范围、改动项与改动边界、正常结果、异常结果、怎么算做完（九栏）；`nonfunctional-requirements.md` 六个标题不动。
2. 表头与示例按用户确认的示例：范围内、范围外为项、内容；触发条件为情形、说明；输入与取值范围、改动项与改动边界为项、边界；正常结果、异常结果为情形、结果；怎么算做完为项、验收条件；nonfunctional 五栏为项、约束。
3. 模板开头加总则（各内容栏目以表格给出、示例行是占位、栏目标题与顺序不动），每栏给表头与示例行，写法参照 `high-level-design-template.md`。
4. `requirements.md` 的「输入与取值范围」只写输入的来源、形态与取值范围；改动对象与边界归「改动项与改动边界」。nonfunctional 某栏无适用约束改用「项、判断、依据」三列表；整份不适用时正文「本需求不涉及非功能约束」加「维度、判断、依据」三列表，结论句在表后。
5. `coding-workflow/SKILL.md` 的核对维度用词与缺口定义同步为新栏目名；`requirements-doc/SKILL.md` 的「八个栏目」改为九栏；只改格式、模板写法与栏目名，不改内容规则。
6. 走法：`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms` → builder check → 用户批准 → `stages/stage-design-3.md` → `superpowers:writing-plans` 写 `stages/stage-plan-3.md` → 执行。
7. 交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一致抬起（抬最后一位）；运行 `bash checks/verify.sh` 全量检查。本阶段不改 `evals/`。

**完成判据**

- `stages/stage-design-3.md` 经 builder check 与用户批准；`stages/stage-plan-3.md` 经用户确认并执行。
- 两份模板、两个技能的 `SKILL.md`、`coding-workflow/SKILL.md` 的栏目名与表格形态一致；栏目标题与顺序符合 `requirements.md`。
- `checks/verify.sh` 全量通过；插件版本号两处一致抬起；`evals/requirements-doc/` 与 `evals/nonfunctional-requirements/` 未改。

### 阶段 4：测评（同步新模板与新标题的测试设计与用例）（已完成）

> 完成记录：提交 7ac8169（2026-12-15）；两套测试设计文档、覆盖项与用例按新模板同步（requirements-doc 16 条、nonfunctional-requirements 9 条，覆盖率 100%）；验收三遍：requirements-doc 三遍各 16/16 PASS（`evals/requirements-doc/runs/2026-12-15-165535`），nonfunctional-requirements 三遍各 9/9 PASS（`.tmp/nonfunctional-requirements/2026-12-15-163724`）；`bash checks/verify.sh` 通过。

**类型**：测评

**目的**

按 `shared-skills:test-case-design` 同步 `evals/requirements-doc` 与 `evals/nonfunctional-requirements` 的测试设计文档、覆盖项与用例：九个栏目标题（含新增「改动项与改动边界」）、表格化模板与产出形态、`nonfunctional-requirements.md` 的表格形态与两种不适用写法；覆盖率维持 100%。以阶段 3 改后的模板与技能说明为准。

**改哪些文件**

- `evals/requirements-doc/test-case-design/` 下的测试设计文档
- `evals/requirements-doc/cases/` 下的用例（含 `tp01-04-TC-4-eight_template_columns` 的标题清单、`tp01-05-TC-5-template_writing_rules` 的模板写作判据等）；需要时改 `eval.yaml`、夹具
- `evals/nonfunctional-requirements/test-case-design/` 下的测试设计文档
- `evals/nonfunctional-requirements/cases/` 下的用例（栏目标题、表格形态、结论文档形态）；需要时改 `eval.yaml`、夹具

**关键实现点**

1. 按 `shared-skills:test-case-design` 设计；设计文档经用户确认后落成配置并执行。
2. 用例的静态检查改为新的栏目标题与顺序；模板与产出的预期结果改为表格形态；某栏无适用约束的预期为「项、判断、依据」三列表，不适用结论文档的预期改为「维度、判断、依据」三列表。
3. 不重排旧编号；覆盖率维持 100%；评测配置通过 `skill-up validate`。

**完成判据**

- 测试设计文档经用户确认；用例与设计文档一致，覆盖率 100%；`skill-up validate` 与相关跑测通过；`bash checks/verify.sh` 通过。

## 依赖关系

```text
阶段 1 ─→ 阶段 2 ─→ 阶段 3 ─→ 阶段 4
```

- 阶段 1、2 不适用，结论文档冻结后进入阶段 3；阶段 3 不依据设计内容，仅确认两层的「不适用」结论。
- 阶段 4 依赖阶段 3：同步的是阶段 3 改后的模板、技能说明与新的栏目标题。
- 阶段 3 与阶段 4 依次执行：先改技能材料，再同步测评。

## 范围外

- 阶段 3 不改评测；评测同步只由阶段 4 处理。
- 不改两份文档的栏目结构（除本需求列出的改名与新增一栏）：`requirements.md` 九栏、`nonfunctional-requirements.md` 六栏。
- 不改内容规则（只写需求里已经写出的内容、必须 / 禁止 + 数字或口径等），只改格式、模板写法与栏目标题。
- 不改其它技能产出的文档形态与模板。
- 不改 `coding-workflow` 的流程步骤与产物位置；不改评测程序 `skill-up` 本身。
- 提交与否由用户决定，提交信息不加 AI 署名。
