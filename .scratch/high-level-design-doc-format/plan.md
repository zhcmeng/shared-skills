# 阶段计划：high-level-design 产出文档表格化

## 目标

按 `.scratch/high-level-design-doc-format/requirements.md` 与用户 2026-12-14 确认的形态（Q1–Q4 全部按推荐），把 high-level-design 技能产出的 `high-level-design.md` 改成表格化并配时序图的形态。2026-12-15 补充：把所有标为不适用的地方改为用三列表格列出判断依据。

## 前提

- `requirements.md` 的 Status 为 ready。
- `nonfunctional-requirements.md` 的 Status 为 ready。
- `architecture-design.md` 与 `high-level-design.md` 的 Status 为 frozen。

## 阶段

### 阶段 1：架构设计（全局）

目的：本层不适用。依据：本次改动是技能参考文件（模板、判据）与评测配置的文本修改，不改变本仓库的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

不适用分支：当前会话写 `architecture-design.md`（只写结论与依据）→ 用户确认 → Status: frozen。

### 阶段 2：高层设计（全局）

目的：本层不适用。依据：本次改动不涉及跨组件数据流、通信协议、持久化与事务边界；改的是技能材料与评测配置的文本。

不适用分支：当前会话写 `high-level-design.md`（只写结论与依据）→ 用户确认 → Status: frozen。

### 阶段 3：详细设计（技能材料的改法）

目的：适用。本次改动的设计问题集中在：九个内容栏目各给哪些表格列名、每个跨组件场景的时序图画到什么粒度、不适用层结论文档的两个骨架长什么样、判据 14 条里哪几条补形态要求、文件头总则怎么写。执行时另产出一份按新形态写的范例 `.scratch/high-level-design-doc-format/sample-high-level-design.md`，供用户核对形态。

走法：`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms` → builder check → 用户批准 → `stages/stage-design-3.md` → `superpowers:writing-plans` → 执行。

### 阶段 4：测评

目的：适用。按 `shared-skills:test-case-design` 核对并补充 `evals/high-level-design/test-case-design/` 的测评设计文档，加上产出形态的覆盖项与用例，覆盖率维持 100%。核对时一并订正现网文档的数字（开头句、覆盖率说明、DEC 记录）与 TC-6 夹具的场景覆盖。

走法：设计文档经用户确认后执行；跑测验证形态判据能判出符合与不符合。

### 阶段 5：开发（不适用格式的改法）（已完成）

> 已完成。技能三份文件（`SKILL.md`、`references/criteria.md`、`references/high-level-design-template.md`）已按不适用格式三列表格改完；`stages/stage-design-5.md` 经 builder check 与用户批准，`stages/stage-plan-5.md` 已执行。验收：`bash checks/verify.sh` 全过，版本号两处一致。提交：`7e84904`。

**类型**：开发

**目的**

把技能里不适用情形的格式统一改成三列表格：所有标为不适用的地方（判据不适用、判据 1 不构成场景、本层不适用）都用「项、判断、依据」三列给出判断依据，「判断」列写「不适用」，「依据」列写理由；逐条判据的「项」写判据条名，本层不适用结论文档不设「当前现状」一节、「适用性」用这张表逐项列出场景数据流、通信协议、持久化、事务边界四项。草稿没有给出某栏内容的仍用文字写明缺什么，适用时的表格与图要求不变。

**改哪些文件**

- `stages/stage-design-5.md`、`stages/stage-plan-5.md`。
- 执行时改 `plugin/skills/high-level-design/SKILL.md`、`plugin/skills/high-level-design/references/criteria.md`、`plugin/skills/high-level-design/references/high-level-design-template.md`。
- 交付时按仓库规则确认版本号两处一致。

**关键实现点**

1. 三处口径一致：`SKILL.md` 怎么用里的说明、`criteria.md` 的总则与各条判据、模板的栏目说明与不适用层结论文档骨架都按同一张三列表格写。
2. 判据 1 不构成场景时也走这张表，不再写「无」；缺内容的文字写法保持；适用时的表格、图要求与列名不动。
3. 设计走 `superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms` → builder check → 用户批准 → 写 `stages/stage-design-5.md` → `superpowers:writing-plans` 写 `stages/stage-plan-5.md` → 执行。

**完成判据**

- `stages/stage-design-5.md` 经 builder check 与用户批准；`stages/stage-plan-5.md` 经用户确认并执行。
- 技能三份文件对不适用格式的要求一致；`bash checks/verify.sh` 通过；版本号两处一致。

### 阶段 6：测评（同步不适用格式的测试设计与用例）（已完成）

> 已完成。`evals/high-level-design` 的测试设计文档、用例与夹具已同步；`check_docs.py`、`check_landing.py` 0 错 0 提示，`skill-up validate` 加载 14 条用例通过；正式验收批次 `evals/high-level-design/runs/2026-12-15-1520/` 三遍各 14 条用例全 PASS。提交：`7e84904`。

**类型**：测评

**目的**

按 `shared-skills:test-case-design` 同步 `evals/high-level-design` 的测试设计文档、覆盖项与用例：不适用处的预期结果改为要求三列表格（项、判断、依据；判断列写「不适用」），本层不适用结论文档不设「当前现状」一节、适用性为三列表格四项职责；适用时的形态判据不变；覆盖率维持 100%。

**改哪些文件**

- `evals/high-level-design/test-case-design/` 下受影响的测试设计文档。
- `evals/high-level-design/cases/` 下受影响的用例；需要时改 `eval.yaml` 与 `fixtures/`。

**关键实现点**

1. 走 `shared-skills:test-case-design` 的「手上已经有一组用例」入口，补/改用例前先取号，不重排旧编号。
2. 把 `criteria.md` 改后的 14 条原文同步进测试数据与用例里嵌的判据原文；判据不适用与判据 1 不构成场景的用例期望改为要求三列表格；缺内容的期望保持文字说明。
3. 同步 `Test Model Specification`、`Test Case Specification`、`Test Data Requirements`、`Test Procedure Specification` 与 `Decision Basis`；`Decision Basis` 新记用户决定与模型决定，只增不改。
4. 终检 `check_docs.py`、`check_landing.py` 到零错；`skill-up validate evals/high-level-design/eval.yaml` 通过；跑测按正式验收规则进行，失败批次保留。

**完成判据**

- 测试设计文档、覆盖项与用例一致，覆盖率 100%；`check_docs.py` 与 `check_landing.py` 零错。
- `skill-up validate evals/high-level-design/eval.yaml` 通过。
- `bash checks/verify.sh` 通过；版本号两处一致。

## 依赖关系

阶段 5 依赖阶段 1、2 的全局设计结论（不适用照常冻结）；阶段 6 依赖阶段 5 改完的技能与阶段 4 的测评设计。阶段 5 与阶段 6 依次执行，先改技能、再同步测评。

## 范围外

同 `requirements.md` 的「范围外」：不改技能参考文件自身的排版形态；不改 `SKILL.md` 的流程说明；不改其它技能的文档形态；不改产出文档的十个栏目标题与顺序；不改 14 条判据的实质内容；不改适用时的格式要求。提交与否由用户决定，提交信息不加 AI 署名。
