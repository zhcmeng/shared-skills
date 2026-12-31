# 实施子阶段 3-1 扩展非功能约束清单并同步模板、`SKILL.md` 与版本号 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `nonfunctional-requirements` 的清单重排为 7 类 26 条、同步模板与 `SKILL.md` 文字，并把插件版本号抬到 `1.46.24`。

**Architecture:** 只改 5 个文件的文本：`references/checklist.md` 整份重写；`references/nonfunctional-requirements-template.md` 按 B1–B7 七处替换或插入；`SKILL.md` 两行替换；`plugin.json` 与 `marketplace.json` 各一行版本号。替换与插入文本全部照已批准设计文档（Spec）的 `### 逐处改动 A`–`### 逐处改动 D`，一字不差。

**Tech Stack:** Markdown、Edit / Write 工具、Git Bash `grep` 与 `bash checks/verify.sh` 验证。

**Spec:** `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/stages/stage-design-3-1.md`（已批准；执行时须先读该文，并按其开头的精确引用读入下列定稿的对应小节，把它们当作本设计的正式内容）

执行时须顺引用读取的定稿（`Spec` 开头已列，绝对路径列出供执行方直接读取）：

- `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/requirements.md` 的 `## 范围内`、`## 输入与取值范围`、`## 改动项与改动边界`、`## 正常结果`、`## 怎么算做完`；
- `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/nonfunctional-requirements.md`（`Status: ready`，整份不适用）；
- `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/architecture-design.md` 的 `## 适用性`、`C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/high-level-design.md` 的 `## 适用性`（均 `Status: frozen`，不适用）；
- `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/plan.md` 的 `## 阶段`（阶段 3 外层与实施子阶段 `3-1` 内层小节）；
- `C:/Study/shared-skills/.scratch/nonfunctional-requirements-items/issues/01-scope-and-eval-sync.md`、`02-data-storage-class.md`、`03-field-length-item.md`、`04-index-selection-item.md`、`05-degrade-and-compat-items.md`、`06-placement-and-renumbering.md`、`07-template-and-text-sync.md` 的 `## Answer`；
- `C:/Study/shared-skills/.scratch/nonfunctional-thread-safety/issues/05-thread-safety-checklist-items.md` 的 `## Answer`、`C:/Study/shared-skills/.scratch/nonfunctional-thread-safety/issues/06-template-and-text-sync.md` 的 `## Answer`。

## Global Constraints

- 只改 5 个文件：`C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/checklist.md`、`C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`、`C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/SKILL.md`、`C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`、`C:/Study/shared-skills/.claude-plugin/marketplace.json`；替换与插入文本一字不差照 `Spec` 的 `### 逐处改动 A`–`### 逐处改动 D` 执行。
- 不改 `evals/`、`README.md`、`GLOSSARY.md`、其它技能、`checks/`、`tests/`；不改既有条目的原文（只顺延编号）。
- 版本号两处一致：`1.46.23` → `1.46.24`。
- 不单独 `git commit`：本实施子阶段改动留到所属开发阶段 3 结束时统一本地提交，不推送到远端；不用 `git switch` / `git checkout` 切走主目录分支；不 `git add` 工作区里不属于本需求的未提交改动（`.scratch/test-design-redesign/` 与其它会话的 `.scratch/test-case-design-json-sources/` 改动）。
- 替换锚点不唯一或匹配不到时，停下重读该处上下文，不自行改其它文字。

## Review Focus

- 复用错位：改 A 时把原条目原文一并改动（改字、漏改编号）→ Task 1 Step 2 用 grep 核对条号连续并抽读原文。
- 替换后模板的计数与结论句漏改（第 3、57、75 行）或维度表漏「有无多线程」→ Task 2 Step 8 核对。
- `SKILL.md` 的 description 类别列举顺序或字句与定稿不一致，或筛选依据位置错 → Task 3 Step 3 核对。
- 版本号两处只改一处或只改 `plugin.json` → Task 4 Step 2 用 `grep -n '"version"'` 核对均为 `1.46.24`。
- 误碰工作区其它未提交改动或范围外文件 → Task 4 Step 4 `git status --short` 核对。

---

### Task 1: 重排 `references/checklist.md` 为 7 类 26 条

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/checklist.md`

**Interfaces:**
- Consumes: 现行 `references/checklist.md`（5 类 18 条）
- Produces: 改后的 `references/checklist.md` 全文（7 类 26 条），供 Task 2 模板的类别与计数保持一致。

- [ ] **Step 1: 用 Spec 的 `### 逐处改动 A` 代码块整份替换 `references/checklist.md`**

用 Write 工具把 `C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/checklist.md` 全文改写为 `Spec` 里 `### 逐处改动 A` 的四反引号 `markdown` 代码块中的文本，一字不差（含空行与标题层级）。

- [ ] **Step 2: 核对文件内容**

Run:
```bash
grep -n '^## ' C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/checklist.md
grep -cE '^[0-9]+\. ' C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/checklist.md
```
Expected: 7 个类标题依次为 `## 1. 数据规模`、`## 2. 数据存储`、`## 3. 性能上限`、`## 4. 并发与超时`、`## 5. 线程安全性`、`## 6. 资源边界`、`## 7. 失败与重试`；条数为 `26`，条号 1–26 连续。再读第 5、6、14–17、25、26 条，与 `Spec` 代码块逐字一致；第 1–4、7–13、18–24 条与改前原文同字，只换编号。

### Task 2: 同步 `references/nonfunctional-requirements-template.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`

**Interfaces:**
- Consumes: Task 1 改后的类别名与顺序（模板栏目与之对应）
- Produces: 改后的模板文本（7 个内容栏目加 Status，八个栏目标题）。

- [ ] **Step 1: B1 —— 第 3 行整行替换**

用 Edit 工具，`file_path` 为 `C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`，替换：

old:
```text
五个内容栏目各以表格给出：有适用约束时，表头照各栏给的列名，「项」写被约束的对象，「约束」写「必须 / 禁止 + 数字或口径」的句子；某栏没有适用约束时，该栏改用三列表格，列为项、判断、依据，「项」写栏目名，「判断」列写「不适用」，「依据」列写理由；示例行是占位，换成实际内容时一并换掉；六个栏目标题与顺序不动；文末「模板说明」一节是写作说明，不写进产出文档。
```
new:
```text
七个内容栏目各以表格给出：有适用约束时，表头照各栏给的列名，「项」写被约束的对象，「约束」写「必须 / 禁止 + 数字或口径」的句子；某栏没有适用约束时，该栏改用三列表格，列为项、判断、依据，「项」写栏目名，「判断」列写「不适用」，「依据」列写理由；示例行是占位，换成实际内容时一并换掉；八个栏目标题与顺序不动；文末「模板说明」一节是写作说明，不写进产出文档。
```

- [ ] **Step 2: B2 —— 第 11 行与第 15 行整行替换**

第 11 行，old:
```text
这一栏写请求量、数据量、数据保留时长与增长速率的约束。
```
new:
```text
这一栏写请求量，以及响应体大小、单次上传下载大小的约束。
```

第 15 行，old:
```text
| 订单表行数 | 单表必须不超过 5000 万行；数据必须保留 3 年。 |
```
new:
```text
| 导出接口响应体 | 响应体必须不超过 10 MB；单次上传必须不超过 5 MB，单次下载必须不超过 50 MB。 |
```

- [ ] **Step 3: B3 —— 在「数据规模」栏之后插入「数据存储」栏**

用 Edit 工具，old:
```text
| 导出接口响应体 | 响应体必须不超过 10 MB；单次上传必须不超过 5 MB，单次下载必须不超过 50 MB。 |

## 性能上限
```
new:
```text
| 导出接口响应体 | 响应体必须不超过 10 MB；单次上传必须不超过 5 MB，单次下载必须不超过 50 MB。 |

## 数据存储

这一栏写单表行数、数据保留时长、数据增长速率，以及表字段长度上限与字段类型选取、索引选取的约束。

| 项 | 约束 |
|:---|:---|
| 订单快照字段 | 订单快照按 Erlang term 转 binary 存储：最多 200 个商品，单个商品编码后最大 1024 字节，固定开销 64 字节；极限最大长度按 200 × 1024 + 64 = 204864 字节计，字段必须用 MEDIUMBLOB。 |

## 性能上限
```

- [ ] **Step 4: B4 —— 在「并发与超时」栏之后插入「线程安全性」栏**

用 Edit 工具，old:
```text
| 导出任务并发数 | 同时最多处理 50 个导出任务；每个导出任务超过 120 秒未完成必须报错。 |

## 资源边界
```
new:
```text
| 导出任务并发数 | 同时最多处理 50 个导出任务；每个导出任务超过 120 秒未完成必须报错。 |

## 线程安全性

这一栏写哪些对象或数据会被多个线程同时访问、哪些是每线程独有的、线程安全要求到哪一级、共享可变状态的保护方式，以及并发访问时不允许出现的问题。

| 项 | 约束 |
|:---|:---|
| 订单会话缓存 | 订单会话缓存会被多个请求线程同时访问，必须由组件本身保证线程安全；共享的可变状态必须用互斥锁保护；不允许出现数据竞争和死锁。 |

## 资源边界
```

- [ ] **Step 5: B5 —— 第 57 行整行替换**

old:
```text
清单筛完没有适用条目、整份不适用时，不套上面五个内容栏目。正文写「本需求不涉及非功能约束」，依据用三列表格（列为维度、判断、依据）逐行写程序形态、有无数据库、有无外部调用、部署环境：「判断」列写「不适用」，「依据」列写事实，结论句放在表后：
```
new:
```text
清单筛完没有适用条目、整份不适用时，不套上面七个内容栏目。正文写「本需求不涉及非功能约束」，依据用三列表格（列为维度、判断、依据）逐行写程序形态、有无数据库、有无外部调用、有无多线程、部署环境：「判断」列写「不适用」，「依据」列写事实，结论句放在表后：
```

- [ ] **Step 6: B6 —— 维度表「有无外部调用」行之后插入「有无多线程」行**

用 Edit 工具，old:
```text
| 有无外部调用 | 不适用 | <事实> |
| 部署环境 | 不适用 | <事实> |
```
new:
```text
| 有无外部调用 | 不适用 | <事实> |
| 有无多线程 | 不适用 | <事实> |
| 部署环境 | 不适用 | <事实> |
```

- [ ] **Step 7: B7 —— 第 75 行整行替换**

old:
```text
因此数据规模、性能上限、并发与超时、资源边界、失败与重试五类约束均无适用条目。
```
new:
```text
因此数据规模、数据存储、性能上限、并发与超时、线程安全性、资源边界、失败与重试七类约束均无适用条目。
```

- [ ] **Step 8: 核对模板**

Run:
```bash
grep -n '^## ' C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md
grep -c '七个内容栏目' C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md
grep -c '八个栏目标题' C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md
grep -c '七类约束' C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md
grep -c '有无多线程' C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md
```
Expected: `## ` 行 8 个，依次为 `## Status`、`## 数据规模`、`## 数据存储`、`## 性能上限`、`## 并发与超时`、`## 线程安全性`、`## 资源边界`、`## 失败与重试`；计数分别为 `2`、`1`、`1`、`2`。

### Task 3: 同步 `SKILL.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/SKILL.md`

**Interfaces:**
- Consumes: 无
- Produces: 无（只有两行文字替换）

- [ ] **Step 1: C1 —— 第 3 行整行替换**

用 Edit 工具，`file_path` 为 `C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/SKILL.md`，old:
```text
description: 当需求需要检查性能上限、并发与超时、失败与重试、资源边界、数据规模这些非功能约束是否定清时使用。
```
new:
```text
description: 当需求需要检查数据规模、数据存储、性能上限、并发与超时、线程安全性、资源边界、失败与重试这些非功能约束是否定清时使用。
```

- [ ] **Step 2: C2 —— 第 22 行整行替换**

old:
```text
1. **筛选**：主持方按当前实际情况——程序形态（服务端、CLI、批处理）、有无数据库、有无外部调用、部署环境——从清单里挑出适用的条目。筛选过程不展示。
```
new:
```text
1. **筛选**：主持方按当前实际情况——程序形态（服务端、CLI、批处理）、有无数据库、有无外部调用、有无多线程、部署环境——从清单里挑出适用的条目。筛选过程不展示。
```

- [ ] **Step 3: 核对 `SKILL.md`**

Run:
```bash
grep -n '^description:' C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/SKILL.md
grep -c '有无多线程' C:/Study/shared-skills/plugin/skills/nonfunctional-requirements/SKILL.md
```
Expected: description 行与 `Spec` 的 C1 new 文本逐字一致；`有无多线程` 计数 `1`（第 22 行）。

### Task 4: 版本号与开发自带验证

**Files:**
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: 无
- Produces: 两处 `version` 均为 `1.46.24`。

- [ ] **Step 1: D —— 两处版本号替换**

`plugin/.claude-plugin/plugin.json` 第 4 行 old → new：
```text
  "version": "1.46.23",
```
→
```text
  "version": "1.46.24",
```

`.claude-plugin/marketplace.json` 第 9 行 old → new：
```text
      "version": "1.46.23",
```
→
```text
      "version": "1.46.24",
```

- [ ] **Step 2: 核对版本号**

Run:
```bash
grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json
```
Expected: 两处均显示 `1.46.24`。

- [ ] **Step 3: 跑仓库检查**

Run:
```bash
bash C:/Study/shared-skills/checks/verify.sh
```
Expected: 全部检查通过（退出码 0，无 FAIL）。若失败，按报错修复后重跑，不擅自改 `evals/`。

- [ ] **Step 4: 核对改动范围与工作区状态**

Run:
```bash
git -C C:/Study/shared-skills status --short
git -C C:/Study/shared-skills diff --stat
```
Expected: 修改的已跟踪文件只有 5 个（`plugin/skills/nonfunctional-requirements/references/checklist.md`、`.../nonfunctional-requirements-template.md`、`.../SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`），加上本需求未提交的 `.scratch/nonfunctional-requirements-items/plan.md` 与 `stages/`；`evals/`、`README.md`、`GLOSSARY.md` 无改动；`.scratch/test-design-redesign/` 与其它会话的 `.scratch/test-case-design-json-sources/` 改动未被触碰。
