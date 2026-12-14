# 阶段 3 实施计划：architecture-design 产出文档形态

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按阶段 3 设计核对 architecture-design 的模板与判据，补齐模板附录缺的两个骨架，保证模板、判据与设计逐条一致。

**Architecture:** 两份 Markdown 参考文件（模板、判据）已按设计改过大部分；实施是核对与补齐，不重写。已知缺口只有一处：模板附录缺模块目录树与数据规模表骨架。

**Tech Stack:** Markdown（模板与判据）；检查脚本 `checks/verify.sh`、`skill-up validate`。

**Spec:** `.scratch/architecture-design-doc-format/stages/stage-design-3.md`

## Global Constraints

- 十个栏目标题与顺序不动（评测 `tp01-02` 的 `must_contain` 静态检查）。
- `SKILL.md` 不动。
- 14 条判据的实质内容不改，只在「合格」里补形态；判据 13 不要求形态。
- 模板与判据对同一栏目的表格列名、图/树落点逐条一致。
- 纯文本可读：Mermaid 只是补充，关键关系同时写在表里。
- 附录骨架照原型 `prototype/example-architecture-design.md`：模块树在模块名后带简短说明；数据规模表列为集合、素材数，带合计行。
- 本次改动是 Markdown 正文与 Mermaid 图语法，没有目标语言代码，不引用 `language-idioms` 条目。

## Review Focus

- 模板表头列名与判据「合格」里写的列名逐字一致（两处各写了一遍，容易改一处漏一处）。
- 附录四个骨架的顺序与内容：现状表、模块目录树、数据规模表、适用性表；模块树带说明，数据规模表带合计行。
- Mermaid 代码块语法可渲染：`flowchart LR`、边与标签的写法。
- 示例行是占位（拣货员、仓库管理系统那批），不混进真实内容。

### Task 1: 补模板附录的模块目录树与数据规模表骨架

**Files:**
- Modify: `plugin/skills/architecture-design/references/architecture-design-template.md`（附录一节，现 119-141 行）

**Interfaces:**
- Consumes: 设计文档「不适用层的结论文档」一节的四个骨架要求；原型 `prototype/example-architecture-design.md` 第 17-38 行的模块树与数据规模表形态。
- Produces: 模板附录含四个骨架，后续产出的不适用层结论文档照此给出。

- [ ] **Step 1: 在附录的现状表之后、适用性表之前插入模块目录树与数据规模表骨架**

照原型的形态写。模块目录树用 `text` 代码块，一行系统名、下面用 `├──` 与 `└──` 列出模块，模块名后空两格写简短说明；数据规模表用两列——集合、素材数（右对齐），最后一行合计。示例值用占位（`<集合名>`、`<数量>`），不照抄原型的数据。

- [ ] **Step 2: 核对附录四个骨架与设计一致**

Run: 读 `plugin/skills/architecture-design/references/architecture-design-template.md` 附录一节，对照 `stage-design-3.md`「不适用层的结论文档」一节。

Expected: 四个骨架齐全——现状表（项、现状）、模块目录树（模块名后可带简短说明）、数据规模表（集合、素材数，带合计行）、适用性表（架构层职责、判断、依据）。

- [ ] **Step 3: 核对模板与判据逐条一致**

Run: 对照 `criteria.md` 14 条的「合格」与模板九个栏目的表头/图树落点。

Expected: 每栏的表格列名、图或目录树的有无，两处一致；判据 13 无形态要求。

- [ ] **Step 4: 跑检查**

Run: `bash checks/verify.sh 90`（test-case-design 检查模块）与 `bash checks/verify.sh 25`（规则同步）。

Expected: 全部通过。模板是技能参考文件，`25-rules-sync` 不覆盖它；若模块报错，先修到通过。

- [ ] **Step 5: 提交**

```bash
git add plugin/skills/architecture-design/references/architecture-design-template.md
git commit -m "docs(architecture-design): 补模板附录的模块树与数据规模表骨架"
```
