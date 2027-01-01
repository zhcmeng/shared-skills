# skill-judge 判据与六原则改造 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `plugin/skills/skill-judge/SKILL.md` 改造为以六条原则为顶层要求、由本地判据加指向共享参考 `mattpocock-skills:writing-for-agents` 的判据指针组成、互斥 1~5 与重复处按共享参考对齐、只有一条严重等级统一规则、加载共享参考失败即停的版本，并抬版本号到 1.46.31。

**Architecture:** 纯 Markdown 判据文档改写，不改代码。按设计文档的「逐处改动」（1）~（13）分 5 个 Task 顺序编辑同一文件并就地 grep 验证，最后改两处版本号并跑仓库检查。

**Tech Stack:** Markdown（Agent Skill 文档）；验证用 `grep` 与仓库脚本 `plugin/skills/skill-judge/scripts/check_links.py`、`checks/verify.sh`。

**Spec:** `.scratch/skill-judge-shared-reference/stages/stage-design-3-1.md`

**依据定稿（随 Spec 一并读取）**：
- `.scratch/skill-judge-shared-reference/requirements.md`（`范围内`、`改动项与改动边界`、`正常结果`、`异常结果`）
- `.scratch/skill-judge-shared-reference/nonfunctional-requirements.md`（`失败与重试`）
- `.scratch/skill-judge-shared-reference/architecture-design.md`（本层不适用，`Status: frozen`）
- `.scratch/skill-judge-shared-reference/high-level-design.md`（本层不适用，`Status: frozen`）

## Global Constraints

- 只改 `plugin/skills/skill-judge/SKILL.md` 与两处版本号文件（`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`），不改 `scripts/`、`README.md`、其它技能与规则文件。
- 逐处改动的文案以 Spec 的「逐处改动」为准；设计里写「保留」的行一字不动。
- 共享参考指针写技能名（`mattpocock-skills:writing-for-agents`）与原文小节名，不写插件目录路径；不把共享参考文本抄进本地。
- 严重等级只有一条统一规则（三级总表按后果 + 违反六原则最低中）；不新增来源/情形映射表、锚点或单条例外。
- 报告格式、证据行号格式、合并与排序规则、评估时不要做全文保留。
- 正文中文、平白表述；不引入非 BMP 字符。
- 版本号两处一致抬最后一位：1.46.30 → 1.46.31。
- 按 `coding-workflow`：本实施子阶段内不提交 git，本地提交在所属开发阶段（阶段 3）结束时由当前会话统一做。
- 不读 `shared-skills:skill-judge` 的判据复查改稿（用户已选不进行 skill-judge）。

## Review Focus

- 旧判据残留：`SKILL.md` 改完后若还留有「手动触发时记中」「只留概览与路由」「触发词清单」「记低到中」「读 `references/` 或按目录路径取参考文件记中」等被覆盖的旧句，会与共享参考输出相反判定（Task 1~4 各自的 grep 步骤与 Task 5 总检查钉住）。
- 指针小节名写错：共享参考小节名（`Context pointers`、`Pruning`、`Negation`、`Steps and completion criteria`、`When to split`、`Information hierarchy`、`The two loads`、`Leading words` 与 `SKILL-MECHANICS.md` 的 `Invocation` 等）必须与原文一致，写错会让模型找不到判据（Task 1~4 的组级指针步骤检查）。
- 面 4 边界改偏：参考文档（含对方 `references/`）按互斥 5 放开，但对方 `scripts/` 源码、`assets/` 内部文件、未公开内部数据格式的实现耦合仍保留限制（Task 3 的 `:122`/`:140` 步骤钉住）。
- 面 2 误删：知识差 `:81-86` 与知识差框架一条不能删（Task 2 的保留检查钉住）。
- 版本号只改一处或漏赔：两处必须同为 1.46.31（Task 5 检查钉住）。

---

### Task 1: 三种用法加共享参考段与六条原则节

**Files:**
- Modify: `plugin/skills/skill-judge/SKILL.md`（「三种用法」末尾、原「对好技能的五条设计建议」整节）

**Interfaces:**
- Consumes: 无
- Produces: 「三种用法」末尾新增的「共享参考」段；`## 对好技能的六条原则` 节（供后续面的指针与「严重等级」「怎么审」引用）

- [ ] **Step 1: 在「三种用法」末尾新增「共享参考」段**

按 Spec「逐处改动」（1）的文本，在 `三种用法只有入口不同，判据是同一份。创建时还没有文件，第 0 步的定位先跳过，草稿落盘后再跑。` 之后、「## 对好技能的五条设计建议」之前插入（保持 Spec 给出的两段：共享参考说明段、三种用法加载与失败即停段）。

- [ ] **Step 2: 整节替换原则节**

把 `## 对好技能的五条设计建议` 到 `五条不单列一类，按所属组记进问题清单。` 整体替换为 Spec「逐处改动」（2）给出的 `## 对好技能的六条原则` 全文（六行原则表含新增「便于阅读」行，表头 `建议` 改 `原则`）。

- [ ] **Step 3: 验证**

Run: `grep -n "对好技能的六条原则\|共享参考\|便于阅读" plugin/skills/skill-judge/SKILL.md`
Expected: 出现 `对好技能的六条原则` 标题、`**共享参考**` 段、`便于阅读` 行；不再出现 `五条设计建议`。

Run: `grep -n "五条设计建议\|不是本技能自己的运行原则" plugin/skills/skill-judge/SKILL.md`
Expected: 无输出（exit 1）。

### Task 2: 面 1 与面 2

**Files:**
- Modify: `plugin/skills/skill-judge/SKILL.md`（`### 面 1：触发`、`### 面 2：知识差`）

**Interfaces:**
- Consumes: Task 1 的共享参考段与六原则节
- Produces: 面 1、面 2 各自的组级指针行与逐处改后文本

- [ ] **Step 1: 面 1 加组级指针行**

在 `### 面 1：触发` 标题下说明段之后、「查什么：」之前，按 Spec「逐处改动」（3）面 1 的文本插入指针行（对照 `Context pointers` 与 `SKILL-MECHANICS.md` 的 `Invocation` 与 `Splitting by invocation`）。

- [ ] **Step 2: 面 1 逐处改文本**

按 Spec「逐处改动」（4）：改 `:44`、`:49`、`:52`、`:59`、`:63`（文案照 Spec）；其余条目（`:48,50,51,53,54,58,60,61,62,64,65`）不动。

- [ ] **Step 3: 面 2 加组级指针行，不动正文判据**

在 `### 面 2：知识差` 标题下说明段之后、「查什么：」之前，按 Spec「逐处改动」（3）面 2 的文本插入指针行（对照 `Pruning` 的 relevance、no-ops）。`什么算问题` 的 `:81-86` 全部保留原文，不删任何一条。

- [ ] **Step 4: 验证**

Run: `grep -n "手动触发时记中\|只写何时使用和边界；有没有写做法" plugin/skills/skill-judge/SKILL.md`
Expected: 无输出（exit 1）。

Run: `grep -n "user-invoked\|同义重复堆砌\|什么是 X" plugin/skills/skill-judge/SKILL.md`
Expected: 出现 `user-invoked`（`:44`/`:49`/`:52` 新文本）、`同义重复堆砌`（`:52`/`:63` 新文本）、`什么是 X`（面 2 `:81` 保留原文）。

### Task 3: 面 3（组级指针）、面 4、面 5、面 6

**Files:**
- Modify: `plugin/skills/skill-judge/SKILL.md`（`### 面 3：流程`、`### 面 4：边界`、`### 面 5：完成`、`### 面 6：资产`）

**Interfaces:**
- Consumes: Task 1、Task 2 的文本
- Produces: 面 3、面 4、面 5、面 6 各自的组级指针行与逐处改后文本

- [ ] **Step 1: 面 3、面 4 加组级指针，面 4 逐处改文本**

面 3：在 `### 面 3：流程` 标题下说明段（`正文能不能让模型直接照着做。`）之后、「查什么：」之前，按 Spec「逐处改动」（3）面 3 的文本插入指针行（对照 `When to split`（按顺序拆分步骤）；面 3 正文判据不动）。注：原计划漏排面 3 指针，按 Spec（3）补上。

按 Spec「逐处改动」（3）面 4 插入指针行（`Leading words` 下的 `Negation` 段）；按（6）改 `:119`、`:122`、`:123`、`:128` 表格第一行、`:136`、`:140`、`:141`（文案照 Spec，其中 `:122`/`:140` 保留 `scripts/` 源码与 `assets/` 内部文件的本地限制，参考文档按互斥 5 放开；其余条目不动）。

- [ ] **Step 2: 面 5 加组级指针并改 `:158`**

按 Spec「逐处改动」（3）面 5 插入指针行；按（7）改 `:158` 的「记低到中」为统一规则表述，其余保留。

- [ ] **Step 3: 面 6 加组级指针并逐处改文本**

按 Spec「逐处改动」（3）面 6 插入指针行；按（8）（终审修订后文本）改 `:168`、`:169`、`:173`、`:185`、删 `:186`、改 `:187`、`:188`（文案照 Spec；纯参考规则平铺在正文同一层、不掩埋步骤时不算问题，「文件分工混乱」只针对步骤流程被塞进 `references/`）；其余条目（`:181,182,183,184,189`）不动。

- [ ] **Step 4: 验证**

Run: `grep -n "读.*references.*记中\|记低到中\|大文件全塞正文\|堆在正文\|Negation 一节" plugin/skills/skill-judge/SKILL.md`
Expected: 无输出（exit 1）。

Run: `grep -n "When to split\|Negation\|Steps and completion criteria\|Information hierarchy" plugin/skills/skill-judge/SKILL.md`
Expected: 四个指针小节名各自出现。

Run: `grep -n "纯参考规则平铺在正文同一层、不掩埋步骤时不算问题" plugin/skills/skill-judge/SKILL.md`
Expected: 出现该行。

Run: `grep -n "同一内容在两处定义" plugin/skills/skill-judge/SKILL.md`
Expected: 无输出（exit 1：原 `:186` 已删，`:169` 新文本为「同一内容有没有在两处定义」，不含该连续子串）。

### Task 4: 组 7、严重等级、怎么审

**Files:**
- Modify: `plugin/skills/skill-judge/SKILL.md`（`### 组 7：跨面`、`## 严重等级`、`## 怎么审`）

**Interfaces:**
- Consumes: Task 1~3 的文本与六原则名称
- Produces: 组 7 指针与 `:195`/`:202` 改后文本；严重等级统一规则段与低档例子；`怎么审` 第 1 步加载共享参考句

- [ ] **Step 1: 组 7 加组级指针并改 `:195`、`:202`**

按 Spec「逐处改动」（3）组 7 插入指针行（放在 `这些不属任何单一面，但影响全部：` 冒号句之前，使冒号句下一行紧跟列表项）；按（9）改 `:195` 与 `:202`；其余条目（`:196-201`）不动。

- [ ] **Step 2: 严重等级改为统一规则**

按 Spec「逐处改动」（10）：开头段替换为统一规则段；三级总表三行判据保留，「低」档例子改为「术语不统一；叙事式示例；语气问题」；边界规则三条保留。

- [ ] **Step 3: 怎么审第 1 步末尾追加加载共享参考句**

按 Spec「逐处改动」（11）在第 1 步读包那一条末尾追加加载共享参考与失败即停句；其余步骤不动。

- [ ] **Step 4: 验证**

Run: `grep -n "要，记低\|所有问题（不论来自本地判据还是共享参考）按同一条规则定级\|按「三种用法」一节的共享参考要求" plugin/skills/skill-judge/SKILL.md`
Expected: 出现统一规则段与第 1 步加载句；`要，记低` 无匹配。

Run: `grep -n "术语不统一；叙事式示例；语气问题" plugin/skills/skill-judge/SKILL.md`
Expected: 出现该行（低档例子）。

### Task 5: 版本号与最终验证

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 1~4 完成的 `plugin/skills/skill-judge/SKILL.md`
- Produces: 版本号 1.46.31 两处一致；验证通过

- [ ] **Step 1: 抬两处版本号**

把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `"version": "1.46.30"` 改为 `"version": "1.46.31"`（只改版本字段）。

- [ ] **Step 2: 核对版本号一致**

Run: `grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json`
Expected: 两处均为 `1.46.31`。

- [ ] **Step 3: 跑仓库检查**

Run: `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/skill-judge`
Expected: 无坏链（无坏链输出）。

Run: `bash checks/verify.sh 70-version` 与 `bash checks/verify.sh 75-include`
Expected: 均退出码 0（相关模块通过）。

注：`bash checks/verify.sh --changed` 会因 `90-test-case-design` 的 watch 含 `plugin/skills/` 而选中运行 `tests/test-case-design/test_example.py`；该测试存在基线已有失败（范本 `文档示例.md` 与 `review-criteria.md` 问题，所涉文件本批零改动），不改范围外技能，如实记入报告。

- [ ] **Step 4: 总残留与正向检查**

Run: `grep -c "本组另对照共享参考" plugin/skills/skill-judge/SKILL.md`
Expected: 输出 `7`（面 1~6 与组 7 各恰 1 条组级指针）。

Run: `grep -n "手动触发时记中\|只留概览与路由\|触发词清单\|记低到中\|要，记低\|Negation 一节\|且都属常用内容" plugin/skills/skill-judge/SKILL.md`
Expected: 无输出（exit 1）。

Run: `grep -nP '[^\x00-\x{FFFF}]' plugin/skills/skill-judge/SKILL.md`
Expected: 无输出（exit 1）。

- [ ] **Step 5: 收尾**

不改其它文件；不做 git 提交（按 Global Constraints，开发阶段结束时统一本地提交）。
