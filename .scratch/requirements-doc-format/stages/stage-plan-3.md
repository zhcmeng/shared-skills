# 需求、非功能需求文档表格化与栏目标题调整（阶段 3）实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `requirements-doc` 与 `nonfunctional-requirements` 的模板改为表格化并用新栏目标题，同步技能说明文字，交付前抬插件版本号。

**Architecture:** 两份模板按用户确认的表格形态整体改写（`requirements.md` 九栏、`nonfunctional-requirements.md` 六栏）；四个技能说明文件按列出的句子同步改栏目名与表格写法；评测不动，留给阶段 4。改动全是 Markdown 文案与 JSON 版本号。

**Tech Stack:** Markdown、JSON、Git Bash（grep、bash）。

**Spec:** `.scratch/requirements-doc-format/stages/stage-design-3.md`

## Global Constraints

- 需求文档 `requirements.md` 与设计文档 `stages/stage-design-3.md` 是唯一依据；范围外内容不动。
- 只改下列文件的指定位置：`plugin/skills/requirements-doc/references/requirements-template.md`、`plugin/skills/requirements-doc/SKILL.md`、`plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`、`plugin/skills/nonfunctional-requirements/SKILL.md`、`plugin/skills/nonfunctional-requirements/README.md`、`plugin/skills/coding-workflow/SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`。
- 不改评测（`evals/requirements-doc/`、`evals/nonfunctional-requirements/`）；不改内容规则；不改 `nonfunctional-requirements.md` 六个栏目标题；不改 `coding-workflow` 的流程步骤与产物位置。
- 语言判据：本次没有程序代码，`shared-skills:language-idioms` 不需要引用条目名。
- 不适用一律用表格：某栏没有适用约束用「项、判断、依据」三列表；整份不适用用「维度、判断、依据」三列表；不留只写一句散句的写法。
- 本计划不包含 git 提交步骤；用户要求提交时另行执行。提交信息不加任何 AI 署名。
- 临时文件不要落盘；验证全用 `grep` 与 `checks/verify.sh`。
- 版本号交付前两处一致抬起：从 `1.45.9` 改为 `1.45.10`（抬最后一位）。

## Review Focus

- **示例行被当成真实内容：** 模板总则必须写明「示例行是占位，换成实际内容时一并换掉」，两份模板都要有。
- **栏目标题顺序或名称不一致：** `requirements.md` 必须是 Status、范围内、范围外、触发条件、输入与取值范围、改动项与改动边界、正常结果、异常结果、怎么算做完这九个且顺序一致；`nonfunctional-requirements.md` 六栏不变。
- **旧栏目名残留：** `plugin/` 下不能还有「输入边界」「验收口径」「八个栏目」「七个需求栏目」；README 与 `coding-workflow` 的核对维度最易漏。
- **非功能两种不适用写法缺一：** 某栏无适用约束用「项、判断、依据」三列表；整份不适用用「维度、判断、依据」三列表、正文保留「本需求不涉及非功能约束」、结论句放表后。
- **版本号只改一处：** 两处 JSON 必须都是 `1.45.10`。

---

### Task 1: `requirements-template.md` 改为九栏表格模板

**Files:**
- Modify: `plugin/skills/requirements-doc/references/requirements-template.md`
- Test: 命令检查（无测试文件）

**Interfaces:**
- Consumes: Spec `stage-design-3.md` 的「模板改法 → `plugin/skills/requirements-doc/references/requirements-template.md`」代码块全文。
- Produces: 九栏模板（标题与顺序固定、八张表头、每栏说明与示例行、总则）。

- [ ] **Step 1: 写失败检查（命令）**

在仓库根执行：

```bash
grep -n '^## ' plugin/skills/requirements-doc/references/requirements-template.md
grep -c '改动项与改动边界' plugin/skills/requirements-doc/references/requirements-template.md; echo "exit=$?"
```

预期：列出旧的八个栏目标题（其中含「输入边界」「验收口径」）；第二条 `0` 与 `exit=1`（新栏目还不存在）。

- [ ] **Step 2: 按 Spec 全文改写模板**

把 `plugin/skills/requirements-doc/references/requirements-template.md` 全文替换为 Spec「模板改法 → `plugin/skills/requirements-doc/references/requirements-template.md`」代码块里的内容，一字不改（总则、九个栏目标题、每栏说明、表头、示例行、分隔行）。

- [ ] **Step 3: 检查标题与表头**

```bash
actual=$(grep '^## ' plugin/skills/requirements-doc/references/requirements-template.md)
expected=$(printf '%s\n' '## Status' '## 范围内' '## 范围外' '## 触发条件' '## 输入与取值范围' '## 改动项与改动边界' '## 正常结果' '## 异常结果' '## 怎么算做完')
[ "$actual" = "$expected" ] && echo HEADINGS_OK || echo HEADINGS_MISMATCH
grep -c '^|:---|:---|$' plugin/skills/requirements-doc/references/requirements-template.md
grep -n '^| 项 | 内容 |$\|^| 情形 | 说明 |$\|^| 项 | 边界 |$\|^| 情形 | 结果 |$\|^| 项 | 验收条件 |$' plugin/skills/requirements-doc/references/requirements-template.md
grep -c '示例行是占位' plugin/skills/requirements-doc/references/requirements-template.md
```

预期：`HEADINGS_OK`；分隔行计数 `8`；表头按出现顺序为项/内容、项/内容、情形/说明、项/边界、项/边界、情形/结果、情形/结果、项/验收条件（共 8 行）；`示例行是占位` 计数 `1`。

---

### Task 2: `nonfunctional-requirements-template.md` 改为表格并补不适用写法

**Files:**
- Modify: `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`
- Test: 命令检查（无测试文件）

**Interfaces:**
- Consumes: Spec 的「模板改法 → `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`」代码块全文。
- Produces: 六栏模板（五个内容栏目为「项、约束」表头加示例行、每栏说明、模板说明一组）。

- [ ] **Step 1: 写失败检查（命令）**

```bash
grep -n '^## ' plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md
grep -c '^| ' plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md; echo "exit=$?"
```

预期：只有 Status、数据规模、性能上限、并发与超时、资源边界、失败与重试六行；第二条 `0` 与 `exit=1`（还没有表格）。

- [ ] **Step 2: 按 Spec 全文改写模板**

把 `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md` 全文替换为 Spec「模板改法 → `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`」代码块里的内容，一字不改（总则、六个栏目标题、五个内容栏说明、项/约束表头与示例行、模板说明与结论文档骨架）。

- [ ] **Step 3: 检查标题、表头与两种不适用写法**

```bash
actual=$(grep '^## ' plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md)
expected=$(printf '%s\n' '## Status' '## 数据规模' '## 性能上限' '## 并发与超时' '## 资源边界' '## 失败与重试' '## 模板说明：不适用时的写法（不写进产出文档）')
[ "$actual" = "$expected" ] && echo HEADINGS_OK || echo HEADINGS_MISMATCH
grep -c '^| 项 | 约束 |$' plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md
grep -c '^| 项 | 判断 | 依据 |$' plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md
grep -c '^| 维度 | 判断 | 依据 |$' plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md
grep -c '示例行是占位' plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md
grep -c '不用表格' plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md; echo "no_table_exit=$?"
```

预期：`HEADINGS_OK`；`项 | 约束` 表头 `5`；`项 | 判断 | 依据` 表头 `1`；`维度 | 判断 | 依据` 表头 `1`；`示例行是占位` `1`；最后一条 `0` 与 `no_table_exit=1`（没有「不用表格」）。

---

### Task 3: 同步四个技能说明文件的栏目名与表格写法

**Files:**
- Modify: `plugin/skills/requirements-doc/SKILL.md`
- Modify: `plugin/skills/nonfunctional-requirements/SKILL.md`
- Modify: `plugin/skills/nonfunctional-requirements/README.md`
- Modify: `plugin/skills/coding-workflow/SKILL.md`
- Test: 命令检查（无测试文件）

**Interfaces:**
- Consumes: Spec 的「技能说明的同步改法」四个小节；Task 1、Task 2 已改好的模板。
- Produces: 技能说明与模板一致，`plugin/` 下不再出现旧栏目名。

- [ ] **Step 1: 写失败检查（命令）**

```bash
grep -rn '输入边界\|验收口径\|八个栏目\|七个需求栏目' plugin/skills
```

预期有命中（模板已改完，所以只剩技能说明文件）：`coding-workflow/SKILL.md` 第 70、73 行，`nonfunctional-requirements/README.md` 第 31 行，`nonfunctional-requirements/SKILL.md` 第 45 行，`requirements-doc/SKILL.md` 第 8、14、18 行。

- [ ] **Step 2: 改 `plugin/skills/requirements-doc/SKILL.md`**

按 Spec 改三处：第 8 行「八个栏目」改「九个栏目」；第 14 行「按它的八个栏目整理纯需求文档。」改为「按它的九个栏目整理纯需求文档：除 Status 外，每栏按模板给的表头以表格给出。」；第 18 行「七个需求栏目」改「八个需求栏目」。其余文字不动。

- [ ] **Step 3: 改 `plugin/skills/nonfunctional-requirements/SKILL.md` 与 `README.md`**

1. `SKILL.md`「清单用来核对约束，模板用来整理文档：主持方把已确认的适用约束写进 … 的对应栏目。」改为「… 的对应栏目（有适用约束的栏一张表，列为项、约束）。」
2. `SKILL.md`「整理文档」第 1 句「主持方只把已确认的适用约束写进模板的对应栏目。」改为「主持方只把已确认的适用约束写进模板的对应栏目（有适用约束的栏一张表，列为项、约束；某栏没有适用约束或整份不适用时按模板的写法用表格给出判断与依据）。」
3. `SKILL.md` 第 45 行「功能需求与范围边界、输入边界不归本技能。」改为「功能需求与范围边界、输入与取值范围不归本技能。」
4. `README.md` 第 31 行「- 不管功能需求与范围边界、输入边界。」改为「- 不管功能需求与范围边界、输入与取值范围。」

- [ ] **Step 4: 改 `plugin/skills/coding-workflow/SKILL.md`**

按 Spec 改第 70、73、75 行：
1. 第 70 行核对维度改为：范围内外、触发条件、输入与取值范围、改动项与改动边界、正常与异常结果、怎么算做完。
2. 第 73 行括号里的核对维度列表改为同一份新列表。
3. 第 75 行「正文只写「本需求不涉及非功能约束」与依据，不套模板的五个栏目。依据按筛选维度写（程序形态、有无数据库、有无外部调用、部署环境），落到需求事实，不只写「无」。」改为「正文只写「本需求不涉及非功能约束」与依据，不套模板的五个栏目；依据用三列表格给出（列为维度、判断、依据），「判断」列写「不适用」，「依据」列写事实，按筛选维度逐行写程序形态、有无数据库、有无外部调用、部署环境，落到需求事实，不只写「无」。」

其余文字不动（流程步骤、产物位置、其它段落都不改）。

- [ ] **Step 5: 验证旧词清零且新词落地**

```bash
grep -rn '输入边界\|验收口径\|八个栏目\|七个需求栏目' plugin/skills; echo "old_exit=$?"
grep -n '输入与取值范围\|改动项与改动边界\|怎么算做完' plugin/skills/coding-workflow/SKILL.md
grep -n '依据用三列表格给出' plugin/skills/coding-workflow/SKILL.md
grep -n '每栏一张表' plugin/skills/nonfunctional-requirements/SKILL.md
```

预期：第一条无输出且 `old_exit=1`；后三条有对应命中。

---

### Task 4: 抬版本号与最终自检

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`
- Test: 命令检查

**Interfaces:**
- Consumes: Task 1–3 的全部改动。
- Produces: 两处版本号一致为 `1.45.10`；`checks/verify.sh` 全量通过；评测目录未动。

- [ ] **Step 1: 检查改前版本号**

```bash
grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
```

预期：两处都是 `1.45.9`。

- [ ] **Step 2: 两处版本号改为 `1.45.10`**

- `plugin/.claude-plugin/plugin.json`：`"version": "1.45.9"` 改为 `"version": "1.45.10"`。
- `.claude-plugin/marketplace.json`：`"version": "1.45.9"` 改为 `"version": "1.45.10"`。

其余字段不动。

- [ ] **Step 3: 最终自检**

```bash
grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
grep -rn '输入边界\|验收口径\|八个栏目\|七个需求栏目' plugin/; echo "old_exit=$?"
git status --short evals/requirements-doc evals/nonfunctional-requirements
bash checks/verify.sh
```

预期：两处都是 `1.45.10`；第二条无输出且 `old_exit=1`；第三条无输出（评测目录未动）；`bash checks/verify.sh` 全量通过。

## 自检记录

- Spec 改法全部有任务覆盖：`requirements-template.md`（Task 1）、`nonfunctional-requirements-template.md`（Task 2）、四个技能说明文件（Task 3）、版本号与最终检查（Task 4）。
- 验收口径对应：需求模板九栏与列名（Task 1 Step 3）、非功能模板与两种不适用表格（Task 2 Step 3）、技能说明一致性（Task 3 Step 5）、`checks/verify.sh` 与两处版本号（Task 4 Step 3）、评测未改（Task 4 Step 3）。
- Review Focus 五条都有验证步骤：示例行占位（Task 1 Step 3、Task 2 Step 3）、标题顺序（Task 1 Step 3、Task 2 Step 3）、旧栏目名残留（Task 3 Step 5、Task 4 Step 3）、非功能两种不适用表格（Task 2 Step 3）、两处版本号（Task 4 Step 3）。
- 任务之间新栏目名与文件名一致：输入与取值范围、改动项与改动边界、怎么算做完；六个非功能栏目标题不变。
