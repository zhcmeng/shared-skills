# 阶段 3 实施计划：test-case-design 收缩为「只出文档」

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `plugin/skills/test-case-design` 收缩成只出文档的设计技能：删掉三份垫片，第七份改成三块结构，所有「落成怎么做」的表述换成转接 `/skill-upper`，同时把跟着变坏的测试与验收补齐。

**Architecture:** 只改文档、测试与两个小脚本，不新增运行时代码。按依赖顺序推进：先建 `方案说明.md`，再把 `实施方案与落成.md` 瘦身改名，然后依次清洗 `README.md`、`SKILL.md`、垫片目录、第七份的三块结构，最后处理规则文件、维护者文档、`compat.env` 与版本号。每一步的改后原文都在设计文档里，照着抄。

**Tech Stack:** Markdown；Python 3 测试脚本（`python -X utf8`）；bash 检查模块；git。

**Spec:** `c:\Study\shared-skills\.scratch\skill-up-test-case-design-adaptation\stages\stage-design-3.md`

## Global Constraints

- 仓库 `C:\Study\shared-skills`，直接在 `main` 上改、按任务提交，**不切分支、不另开 worktree**（用户规则：主目录始终停在主分支）。
- **不改 `C:\Study\skill-up`**：`skill-upper` 的任何文件都不碰，包括它那句「0.17.1 起」。
- **不改 `scripts/check_landing.py`** 与 `tests/test-case-design/test_check_landing.py`。
- **不改 `scripts/issue_ids.py`**。
- **不装、不打包**：本机已安装的 `skill-upper` 与 `test-case-design` 都不替换。
- **不修复 Windows 上既有的测试失败**（路径反斜杠问题），与本次目标无关。
- 文件名用英文，正文写中文。
- **提交信息不加 `Co-Authored-By`、不加任何署名行**（用户规则压过工具默认）。
- 每改一处文件用 Edit / Write，不用脚本批量替换——要留下逐处的前后对比。
- 改后原文一律以设计文档为准；设计里说「照抄」的，逐字抄。

## Review Focus

1. **旧文件名残留**：`实施方案与落成`、`usage-notes.md`、`credentials.md`、`评测方案/skill-up/README.md` 任何一处还留在技能自己的 `.md` 里，读的人就会去找一个不存在的文件。最后一任务有全局 grep 兜底；每个任务也各自 grep 自己改过的文件。
2. **`IMPL_BLOCKS` 与夹具不一致**：常量改了三元组而某个夹具还写着四块，测试会报出与事实无关的错，或者漏掉本该报的错。由 Task 6 跑 `test_check_docs.py` 钉住。
3. **`check_landing.py` 认的固定写法被改坏**：`还没落成` 这四个字是契约，改了之后 `check_landing.py` 会静默把「还没落成」读成「已落成」。由 Task 6 跑 `test_check_landing.py` 钉住。
4. **`session-start` 的清理越界**：只许删 `skill-up-run-pass-criteria.md` 一个文件名；误删用户自己写的规则是静默的数据丢失。由 Task 7 的 25 号模块用 `user-own.md` 钉住。
5. **落成流程还在文档里**：`SKILL.md` / `README.md` 改完仍写着「读哪几样、摆什么、补哪张表」，读者会照着做一半发现做不下去。由 Task 3、Task 4 的 grep 加人工通读改写段钉住。

---

## File Structure

| 文件 | 本阶段职责 |
|:---|:---|
| `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` | **新增**。四条事实对设计的后果，加「跑不了原样」那一段怎么写 |
| `plugin/skills/test-case-design/references/实施方案规格说明.md` | **改名**自 `实施方案与落成.md`；只留第一节 |
| `plugin/skills/test-case-design/SKILL.md` | 20 处「落成」逐行处置 |
| `plugin/skills/test-case-design/README.md` | 15 处「落成」与文件树 |
| `plugin/skills/test-case-design/references/文档模板.md` | 路径引用、第七份三块结构、决策依据清单 |
| `plugin/skills/test-case-design/references/文档示例.md` | 与模板同步 |
| `plugin/skills/test-case-design/scripts/check_docs.py` | `IMPL_BLOCKS` 四改三与文案 |
| `plugin/skills/test-case-design/compat.env` | 版本声明抬到 0.17.0，注释改指 skill-upper |
| `tests/test-case-design/test_check_docs.py` | 夹具与用例跟三块结构 |
| `tests/test-case-design/test_example.py` | 垫片断言改成就存在性加事实指针 |
| `checks/verify.d/25-rules-sync.sh` | 双副本列表去掉已删规则，加清理验证 |
| `plugin/hooks/session-start` | 删配置目录里的旧副本 |
| `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json` | 抬最后一位：1.41.3 → 1.41.4 |

---

### Task 1: 新建 `方案说明.md`

**Files:**
- Create: `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`

**Interfaces:**
- Consumes: 无
- Produces: 文件名 `方案说明.md`；正文里出现 `runtime-behavior.md` 这个记号（Task 5 的断言靠它）

- [ ] **Step 1: 写文件**

照设计第 1 节代码围栏里那份，逐字写入。全文两节：`## 一、四条事实，四条后果`、`## 二、「跑不了原样」那几条怎么写`。

- [ ] **Step 2: 确认内容与依赖方向**

Run:
```bash
cd C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up
grep -c 'runtime-behavior.md' 方案说明.md
grep -n '由 skill-upper\|让 skill-upper' 方案说明.md
wc -l 方案说明.md
```
Expected: 第一个输出 ≥ 1；第二个无输出；行数在 35–55 之间

- [ ] **Step 3: 提交**

```bash
cd C:/Study/shared-skills
git add plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md
git commit -m "docs(test-case-design): 新增 skill-up 方案说明，只记设计判断"
```

---

### Task 2: `实施方案与落成.md` 瘦身改名为 `实施方案规格说明.md`

**Files:**
- Rename: `references/实施方案与落成.md` → `references/实施方案规格说明.md`
- Modify: `references/文档模板.md:97`、`:316`

**Interfaces:**
- Consumes: 无
- Produces: 文件名 `实施方案规格说明.md`（Task 3、Task 4 引用它）

- [ ] **Step 1: 改名**

```bash
cd C:/Study/shared-skills
git mv plugin/skills/test-case-design/references/实施方案与落成.md \
       plugin/skills/test-case-design/references/实施方案规格说明.md
```

- [ ] **Step 2: 删第二至第五节**

删掉 `## 二、落成那一步手上要有哪四样` 起到文件末尾的全部内容，只留第一节。

- [ ] **Step 3: 第一节内部四处**

照设计第 3 节那张表改：H1、第 3 行的落成入口、第 13 行的 `usage-notes.md` 拆成两处来源、第 13 行的「要等到落成、跑校验时」。第 9 行那两处「落成」**不动**。

- [ ] **Step 4: 改 `文档模板.md` 里两处指向**

- 第 97 行：照设计第 6 节那张表「第 97 行」那一行改。
- 第 316 行：改成指向 `references/实施方案规格说明.md` 第一节。

- [ ] **Step 5: 确认**

Run:
```bash
cd C:/Study/shared-skills/plugin/skills/test-case-design
test ! -e references/实施方案与落成.md && echo "旧文件已不在"
grep -c '^## 一、只出实施方案那一份' references/实施方案规格说明.md
grep -n '^## ' references/实施方案规格说明.md
grep -n 'usage-notes' references/实施方案规格说明.md references/文档模板.md
```
Expected: 第一行打印「旧文件已不在」；第二个输出 `1`；第三个只列出第一节那一个二级标题（H1 那个 `#` 不在 `## ` 里）；第四个无输出

- [ ] **Step 6: 提交**

```bash
cd C:/Study/shared-skills
git add -A plugin/skills/test-case-design/references/
git commit -m "docs(test-case-design): 实施方案与落成瘦身为实施方案规格说明"
```

---

### Task 3: `README.md` 改写

**Files:**
- Modify: `plugin/skills/test-case-design/README.md`

**Interfaces:**
- Consumes: `方案说明.md`（Task 1）、`实施方案规格说明.md`（Task 2）这两个文件名
- Produces: 无（后面没有任务依赖 README 的内容）

- [ ] **Step 1: 按设计第 5 节的表逐行改**

那张表第 15、31、35、49、51、62、64、70–72、74、76、100、106–108、119、131、137 行，一处一行地改。第 17 行的边界说明跟着第 15 行一起改。

- [ ] **Step 2: 确认改动到位**

Run:
```bash
cd C:/Study/shared-skills/plugin/skills/test-case-design
echo "--- 落成 ---"; grep -n '落成' README.md
echo "--- 旧文件名 ---"; grep -n '实施方案与落成\|usage-notes\|credentials\.md' README.md
```
Expected: 「落成」只剩 4 处，全是「还没落成」；旧文件名一个都没有

- [ ] **Step 3: 通读改过的三段**

读第 17 行、第 49 行、第 70–72 行合并后那一段，确认没有留下「读哪几样、摆什么、补哪张表」这类落成步骤；有就按设计的意思删掉。

- [ ] **Step 4: 提交**

```bash
cd C:/Study/shared-skills
git add plugin/skills/test-case-design/README.md
git commit -m "docs(test-case-design): README 把落成与跑测转接给 skill-upper"
```

---

### Task 4: `SKILL.md` 改写

**Files:**
- Modify: `plugin/skills/test-case-design/SKILL.md`

**Interfaces:**
- Consumes: `实施方案规格说明.md`（Task 2）这个文件名
- Produces: 无

- [ ] **Step 1: 按设计第 4 节的表逐行改**

20 行，一行一个 Edit。设计里给了改后原文的，逐字用。

- [ ] **Step 2: 确认改动到位**

Run:
```bash
cd C:/Study/shared-skills/plugin/skills/test-case-design
echo "--- 落成 ---"; grep -n '落成' SKILL.md
echo "--- 旧文件名 ---"; grep -n '实施方案与落成\|usage-notes' SKILL.md
```
Expected: 「落成」只剩第 3 行与第 30 行两处；旧文件名无输出

- [ ] **Step 3: 通读四处**

读第 3 行（description）、第 30–36 行那一段、第 65 行、第 161–167 行那一节，确认没有残留的落成步骤，且第 69 行的「两条入口」与第 89 行的三条入口对得上。

- [ ] **Step 4: 提交**

```bash
cd C:/Study/shared-skills
git add plugin/skills/test-case-design/SKILL.md
git commit -m "docs(test-case-design): SKILL.md 收窄到只出文档"
```

---

### Task 5: 删三份垫片，同步测试与两处引用

**Files:**
- Delete: `references/评测方案/skill-up/README.md`、`credentials.md`、`usage-notes.md`
- Modify: `references/文档模板.md:417`、`:419`
- Modify: `references/文档示例.md:269`
- Test: `tests/test-case-design/test_example.py`

**Interfaces:**
- Consumes: `方案说明.md`（Task 1）
- Produces: `VENDOR_FILES = ("方案说明.md",)`、`IMPL_FACTS_SRC = "方案说明.md"`（Task 6 不再改它们）

- [ ] **Step 1: 先改测试，确认它现在会失败**

照设计第 7 节 `test_example.py` 那张表和 `check_vendored` 五条断言的措辞改完，然后跑：

Run: `cd C:/Study/shared-skills && python -X utf8 tests/test-case-design/test_example.py`
Expected: 失败，报的是目录下还有三份以外的文件、或 `方案说明.md` 之外的文件名

- [ ] **Step 2: 删三份垫片**

```bash
cd C:/Study/shared-skills
git rm plugin/skills/test-case-design/references/评测方案/skill-up/README.md \
       plugin/skills/test-case-design/references/评测方案/skill-up/credentials.md \
       plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md
```

- [ ] **Step 3: 改 `文档模板.md` 第 417、419 行**

照设计第 6 节 `文档模板.md` 表里这两行改。改完这一节里不许再出现 `usage-notes`。

- [ ] **Step 4: 改 `文档示例.md` 第 269 行**

照设计第 6 节 `文档示例.md` 表「第 269 行」那一行改：删括号里的出处，只留「（2026-10-02 实测）」。

- [ ] **Step 5: 跑测试**

Run: `cd C:/Study/shared-skills && python -X utf8 tests/test-case-design/test_example.py`
Expected: 全部通过

- [ ] **Step 6: 确认旧文件名清零**

Run: `cd C:/Study/shared-skills && grep -rn 'usage-notes\|credentials\.md' plugin/skills/test-case-design`
Expected: 无输出

- [ ] **Step 7: 提交**

```bash
cd C:/Study/shared-skills
git add -A plugin/skills/test-case-design/references/评测方案/skill-up \
           plugin/skills/test-case-design/references/文档模板.md \
           plugin/skills/test-case-design/references/文档示例.md \
           tests/test-case-design/test_example.py
git commit -m "docs(test-case-design): 垫片三份换成方案说明，测试跟着改"
```

---

### Task 6: 第七份方案节四块改三块

**Files:**
- Modify: `references/文档模板.md:294-296`、`:323`、`:326`、`:366`、`:382`、`:404`、`:410`、`:421-427`
- Modify: `references/文档示例.md:223`、`#### 1.3`、`#### 1.4`
- Modify: `scripts/check_docs.py`
- Test: `tests/test-case-design/test_check_docs.py`

**Interfaces:**
- Consumes: 无
- Produces: `check_docs.IMPL_BLOCKS == ("编号落到哪", "说明", "成品落点")`

- [ ] **Step 1: 先改 `check_docs.py`**

照设计第 7 节 `check_docs.py` 表改：`IMPL_BLOCKS` 三元组、第 160–162 行注释、第 23 行文件头、第 1419/1452/1459/1461 行文案、第 1613 行 `--rules` 帮助。改完跑：

Run: `cd C:/Study/shared-skills && python -X utf8 tests/test-case-design/test_check_docs.py`
Expected: 失败，报第七份相关的用例没过

- [ ] **Step 2: 改 `文档模板.md`**

照设计第 6 节 `文档模板.md` 表逐行改（结构总表、成品落点开头、块次序说明、跑几次条目、「怎么跑、报告落在哪」整块、成品落点块末尾新增一句、第 326 行、第 382 行、决策依据第 294–296 行）。

- [ ] **Step 3: 改 `文档示例.md`**

照设计第 6 节 `文档示例.md` 表改：第 223 行、删 `#### 1.3 怎么跑、报告落在哪` 整节换成讲 `runs/` 的那句散文、`#### 1.4` 改 `#### 1.3`、末尾补 `check_landing.py` 那一句。

- [ ] **Step 4: 改 `test_check_docs.py`**

照设计第 7 节 `test_check_docs.py` 那张表逐行改：两个夹具、一处注释、四个用例。

- [ ] **Step 5: 跑三份测试**

Run:
```bash
cd C:/Study/shared-skills
python -X utf8 tests/test-case-design/test_check_docs.py
python -X utf8 tests/test-case-design/test_check_landing.py
python -X utf8 tests/test-case-design/test_example.py
```
Expected: 三份都「全部通过」

- [ ] **Step 6: 提交**

```bash
cd C:/Study/shared-skills
git add plugin/skills/test-case-design/references/文档模板.md \
        plugin/skills/test-case-design/references/文档示例.md \
        plugin/skills/test-case-design/scripts/check_docs.py \
        tests/test-case-design/test_check_docs.py
git commit -m "refactor(test-case-design): 第七份方案节从四块改成三块"
```

---

### Task 7: 删规则文件，`session-start` 清理旧副本

**Files:**
- Delete: `plugin/rules/skill-up-run-pass-criteria.md`、`.claude/rules/skill-up-run-pass-criteria.md`
- Modify: `plugin/hooks/session-start:65-66`
- Modify: `checks/verify.d/25-rules-sync.sh:72`，并在第 54 行那段之后加一段

**Interfaces:**
- Consumes: 无
- Produces: 无

- [ ] **Step 1: 删两个规则文件**

```bash
cd C:/Study/shared-skills
git rm plugin/rules/skill-up-run-pass-criteria.md .claude/rules/skill-up-run-pass-criteria.md
```

- [ ] **Step 2: 改 `25-rules-sync.sh` 的双副本列表**

第 72 行去掉 `skill-up-run-pass-criteria.md`，剩三个名字。

- [ ] **Step 3: 给 `session-start` 加清理段**

照设计第 8 节的代码块，插在同步循环的 `done` 与 `fi` 之间。

- [ ] **Step 4: 给 `25-rules-sync.sh` 加验证段**

照设计第 8 节的第二个代码块，插在「目标被改坏要能修回」那段之后。

- [ ] **Step 5: 跑模块**

Run: `cd C:/Study/shared-skills && bash checks/verify.sh rules-sync`
Expected: 通过，无 `fail` 输出

- [ ] **Step 6: 手工确认清理真的生效**

Run:
```bash
cd C:/Study/shared-skills
bash checks/verify.sh rules-sync 2>&1 | tail -5
ls plugin/rules/ | grep -c 'skill-up-run-pass-criteria' || echo "源文件已删"
```
Expected: 模块通过；`plugin/rules/` 里已经没有那个文件（grep 无匹配）

- [ ] **Step 7: 提交**

```bash
cd C:/Study/shared-skills
git add -A plugin/rules .claude/rules plugin/hooks/session-start checks/verify.d/25-rules-sync.sh
git commit -m "chore(rules): 删掉 skill-up 跑测规则，session-start 清理旧副本"
```

---

### Task 8: 删维护者文档，`compat.env` 抬版本

**Files:**
- Delete: `docs/maintainers/test-case-design.md`（目录一并无）
- Modify: `plugin/skills/test-case-design/compat.env`

**Interfaces:**
- Consumes: 无
- Produces: `skill_up_cli=0.17.0`

- [ ] **Step 1: 确认没有别处引用它**

Run: `cd C:/Study/shared-skills && grep -rn 'maintainers' --include='*.sh' --include='*.py' --include='*.json' --include='*.md' . | grep -v '\.git/' | grep -v '\.scratch/'`
Expected: 无输出。有输出就停下来先看那是什么

- [ ] **Step 2: 删**

```bash
cd C:/Study/shared-skills
git rm docs/maintainers/test-case-design.md
rmdir docs/maintainers
```

- [ ] **Step 3: 改 `compat.env`**

`skill_up_cli=0.16.0` 改 `skill_up_cli=0.17.0`；注释里指向垫片 README、`usage-notes.md`、`VENDOR_PIN` 的三行换成一句：「改这里时，与 `/skill-upper` 的版本要求对齐——那门技能写着它需要哪一版起。」

- [ ] **Step 4: 确认格式仍被 hook 认**

Run:
```bash
cd C:/Study/shared-skills
grep -n '^skill_up_cli=' plugin/skills/test-case-design/compat.env
bash checks/verify.sh skill-up-check
```
Expected: 打印 `skill_up_cli=0.17.0`；模块通过

- [ ] **Step 5: 提交**

```bash
cd C:/Study/shared-skills
git add -A docs/maintainers plugin/skills/test-case-design/compat.env
git commit -m "docs(test-case-design): 删维护者文档，compat.env 抬到 0.17.0"
```

---

### Task 9: 抬插件版本号，全量验收

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json:4`
- Modify: `.claude-plugin/marketplace.json:9`

**Interfaces:**
- Consumes: 前面全部任务
- Produces: 版本 `1.41.4`

- [ ] **Step 1: 两处一起抬**

`"version": "1.41.3"` 改成 `"version": "1.41.4"`，两个文件都改。

- [ ] **Step 2: 全局残留检查**

Run: `cd C:/Study/shared-skills && grep -rn '实施方案与落成\|usage-notes\|credentials\.md' plugin/`
Expected: 无输出

- [ ] **Step 3: 全技能测试**

Run: `cd C:/Study/shared-skills && bash tests/run.sh test-case-design`
Expected: 全部通过

- [ ] **Step 4: 全仓库检查**

Run: `cd C:/Study/shared-skills && bash checks/verify.sh --changed`
Expected: 通过

- [ ] **Step 5: 七份评测配置校验**

Run:
```bash
cd C:/Study/shared-skills
for f in evals/*/eval.yaml; do skill-up validate "$f" || echo "FAIL: $f"; done
```
Expected: 七份全部 `✓ eval.yaml is valid`，无 `FAIL`

- [ ] **Step 6: 人工通读一遍**

读 `SKILL.md` 第 3、30–36、65、161–167 行与 `README.md` 第 15–17、49、64、70–74 行，确认没有留下落成步骤、没有指向已删文件的路径。

- [ ] **Step 7: 提交**

```bash
cd C:/Study/shared-skills
git add plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
git commit -m "chore: 抬插件版本号到 1.41.4"
```

---

## Self-Review

**Spec coverage：**

| 设计里的要求 | 落在哪个任务 |
|:---|:---|
| 新建 `方案说明.md`（全文照抄） | Task 1 |
| 删三份垫片 | Task 5 |
| `实施方案与落成.md` → `实施方案规格说明.md`，只留第一节，内部四处 | Task 2 |
| `SKILL.md` 20 行 | Task 4 |
| `README.md` 15 行与文件树 | Task 3 |
| `文档模板.md` / `文档示例.md` 第十节改三块，以及第 97、223、269、294–296、316、326、382、417、419 行 | Task 2（97、316）、Task 5（417、419、269）、Task 6（其余） |
| `check_docs.py` 四改三与文案 | Task 6 |
| `test_check_docs.py` 夹具与用例 | Task 6 |
| `test_example.py` 常量、函数、清单 | Task 5 |
| 删两个规则文件、`25-rules-sync.sh` 列表、`session-start` 清理、验证段 | Task 7 |
| 删 `docs/maintainers/` | Task 8 |
| `compat.env` 抬到 0.17.0，注释改指 skill-upper | Task 8 |
| 插件版本号两处一致 | Task 9 |

**Step scan：** 每个 Step 都有可检查的结果（文件存在、`grep` 输出、测试通过、模块通过）。设计里「照抄」的段落由设计文档提供，计划不重复正文。

**Type consistency：** 三个文件名在全部任务里一致：`方案说明.md`、`实施方案规格说明.md`、`usage-notes.md`（只出现在「不许再有」的检查里）。`IMPL_BLOCKS` 三元组只在 Task 6 定义。

**Review Focus 逐条有检查：** 旧文件名 → Task 2、3、4、5 各自 grep + Task 9 Step 2；`IMPL_BLOCKS` → Task 6 Step 5；「还没落成」→ Task 6 Step 5 的 `test_check_landing.py`；`session-start` 越界 → Task 7 Step 5 的 `user-own.md` 用例；落成流程残留 → Task 3 Step 3、Task 4 Step 3、Task 9 Step 6。

**Proportion：** 计划 9 个任务，正文不复述设计里的改后原文，只给文件、顺序与判据。
