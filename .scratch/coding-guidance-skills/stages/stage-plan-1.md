# requirements-doc Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 建出 `requirements-doc` 技能，让需求环节的宿主按固定八个栏目整理 `requirements.md`。

**Architecture:** 技能是上下文提供者，不发起对话、不接管流程、不写文件。`SKILL.md` 写通用描述与分界，`references/requirements-template.md` 写八个栏目。测试走仓库既有约定：`test-case-design` 出七份设计文档，`skill-upper` 落成 `evals/requirements-doc/` 下的配置并跑测。

**Tech Stack:** Markdown 技能文件；`shared-skills:test-case-design` 与 `skill-up` CLI。

**Spec:** `.scratch/coding-guidance-skills/stages/stage-design-1.md`

## Global Constraints

- `SKILL.md` 的 frontmatter：`name: requirements-doc`；description 逐字写 `当需求要整理成纯需求文档时使用。`，不带栏目、不带触发词列表。
- 模板八个栏目，顺序照抄：`Status`、范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径。
- 模板每栏只写「这一栏写什么」一句话；不写具体问题、不给填写示例、不写 `Status` 的取值（取值由票 07 定）。
- 不建 `README.md`。
- 正文写中文，标识符与路径用英文。
- 不改第三方技能，不改 `coding-workflow.md`。

## Review Focus

设计文档没写、但最可能出错的五处，每条都要有测试钉住：

- description 被写成长描述（带栏目或触发词）——应只有那一句。
- 模板里出现具体问题（如「每秒多少请求？」）——那归 `nonfunctional-requirements` 的清单。
- 模板里写了 `Status` 的取值（`needs-info` / `ready`）——取值由票 07 定，模板留空。
- `SKILL.md` 引用的模板路径与实际文件不符。
- 测试产出放错目录（应在 `evals/requirements-doc/` 下，不在 `plugin/skills/requirements-doc/` 下）。

---

### Task 1: 写 SKILL.md 与模板

**Files:**
- Create: `plugin/skills/requirements-doc/SKILL.md`
- Create: `plugin/skills/requirements-doc/references/requirements-template.md`

**Interfaces:**
- Consumes: 无。
- Produces: `SKILL.md` 的 frontmatter name 字段 `requirements-doc`——后续 Task 2 的测试方案与 Task 3 的 `eval.yaml` 引用这个技能名与目录路径；`references/requirements-template.md` 的八个栏目标题——测试用例按这八个标题断言。

- [ ] **Step 1: 写模板**

在 `plugin/skills/requirements-doc/references/requirements-template.md` 写八个栏目，每栏一句话说明这一栏写什么。栏目标题逐字照抄 Global Constraints 里的八个。

- [ ] **Step 2: 写 SKILL.md**

frontmatter 两行：`name: requirements-doc` 与 description（逐字照 Global Constraints）。正文四部分，标题逐字用这四个：

1. `## 这门技能做什么`
2. `## 怎么用`
3. `## 模板路径`
4. `## 与其它技能的分界`

「怎么用」里引用模板路径 `references/requirements-template.md`，与 Step 1 建的路径一致。

- [ ] **Step 3: 核对四件事**

Run: `grep -c '^## ' plugin/skills/requirements-doc/SKILL.md`
Expected: `4`

Run: `grep -c '^## ' plugin/skills/requirements-doc/references/requirements-template.md`
Expected: `8`

Run: `grep -n 'needs-info\|ready' plugin/skills/requirements-doc/references/requirements-template.md`
Expected: 无输出（模板不写状态取值）

Run: `grep -n '每秒\|多少请求\|单表' plugin/skills/requirements-doc/references/requirements-template.md`
Expected: 无输出（模板不写具体问题）

- [ ] **Step 4: 跑改动涉及的检查**

Run: `bash checks/verify.sh --changed`
Expected: 挑到并跑 `70-version-consistency`（`plugin/` 下有改动），无 FAIL。版本号提示不算失败。

- [ ] **Step 5: 提交**

```bash
git add plugin/skills/requirements-doc/
git commit -m "feat(requirements-doc): 新增纯需求文档模板技能"
```

---

### Task 2: 出测试方案

**Files:**
- Create: `evals/requirements-doc/test-case-design/` 下七份文档

**Interfaces:**
- Consumes: Task 1 产出的 `SKILL.md` 与模板文件。
- Produces: `evals/requirements-doc/test-case-design/Implementation Specification.md`——Task 3 照它落成 `eval.yaml`、`cases/`、`fixtures/`。

- [ ] **Step 1: 出六份加第七份**

调用 `shared-skills:test-case-design`，产出目录指定 `evals/requirements-doc/test-case-design/`。产出七份：测试模型规格说明、测试用例规格说明、测试规程规格说明、测试数据需求、测试环境需求、决策依据，加实施方案规格说明。

测试依据给 `stages/stage-design-1.md`；风险信息给 Global Constraints 与 Review Focus。

- [ ] **Step 2: 核对七份齐全**

Run: `ls evals/requirements-doc/test-case-design/`
Expected: 七个文件，含 `Decision Basis.md` 与 `Implementation Specification.md`

- [ ] **Step 3: 提交**

```bash
git add evals/requirements-doc/test-case-design/
git commit -m "docs(requirements-doc): 补测试方案七份设计文档"
```

---

### Task 3: 落成配置并跑测

**Files:**
- Create: `evals/requirements-doc/eval.yaml`
- Create: `evals/requirements-doc/cases/`
- Create: `evals/requirements-doc/fixtures/`

**Interfaces:**
- Consumes: Task 2 的 `Implementation Specification.md`。
- Produces: 一份能跑通的 `eval.yaml`——阶段 10 验收要核对六门技能各有一份。

- [ ] **Step 1: 落成配置**

调用 `/skill-upper`，照 `evals/requirements-doc/test-case-design/Implementation Specification.md` 把 `eval.yaml`、`cases/`、`fixtures/` 摆到 `evals/requirements-doc/` 下。配置格式照 `evals/token-counter/eval.yaml` 的样子。

- [ ] **Step 2: 校验配置**

Run: `skill-up validate evals/requirements-doc/eval.yaml`
Expected: 校验通过，无报错

- [ ] **Step 3: 跑测**

Run: `skill-up run evals/requirements-doc/eval.yaml`
Expected: 用例跑完，全部通过

- [ ] **Step 4: 跑改动涉及的检查**

Run: `bash checks/verify.sh test-case-design`
Expected: `evals/` 下的批次配置校验通过，无 FAIL

- [ ] **Step 5: 按结果改**

跑测暴露的问题回头改 Task 1 的两个文件，改完重跑 Step 3。

- [ ] **Step 6: 提交**

```bash
git add evals/requirements-doc/ plugin/skills/requirements-doc/
git commit -m "test(requirements-doc): 落成评测配置并跑通"
```

---

## 自检

- **Spec coverage**：设计文档的目标、四个不做、三条约束、两个做法选择、已定做法、留给实施者六节都有对应任务——Task 1 覆盖已定做法与约束，Task 2、3 覆盖留给实施者的测试部分。
- **Step scan**：每个 Step 要么写文件、要么跑命令核对、要么提交，没有「写合适的说明」这类不决定什么的步骤。
- **Type consistency**：技能名 `requirements-doc`、模板路径 `references/requirements-template.md`、产出目录 `evals/requirements-doc/` 三处在四个 Task 里一致。
- **Review Focus**：五条都有对应用例——description 长度、模板无具体问题、模板无状态取值、模板路径一致、产出目录位置；Task 2 的测试方案按这五条定用例。
- **Proportion**：计划比实现短——SKILL.md 与模板的正文由实施者写，计划只给栏目、约束与核对命令。
