# 实施子阶段 3-2 移除 language-idioms 调用与统一语言判据来源 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 移除 `coding-workflow` 对 `language-idioms` 的全部调用与旧语言判据顶替/保底规则，把语言判据来源统一为「当前已选定的编码规范类技能」（在 `coding-workflow` 内为本阶段补充技能清单中用户确认的编码规范类技能），同步清理派单文件、`criteria-checker` 提示词、三个设计技能与判据总则、`language-idioms` 顶替句、`GLOSSARY.md` 词条并抬版本号到 `1.46.21`。

**Architecture:** 按已批准设计的逐处改动 A–G 在 11 个既有文件上做精确子串/行块 Edit；通用规则第 5 条保留条号与标题以维持下游条号引用，设计技能与判据只写中性的「当前已选定的编码规范类技能」口径而不写死 `plan.md`。四个 Task 按文件职责切分，各自先做单文件验证，最后由 Task 4 收尾跑跨文件全量验证。

**Tech Stack:** Markdown、JSON、Edit 工具（精确替换/整行删除）、Git Bash `grep`、`python -I`（JSON 校验）、`bash checks/verify.sh`。

**Spec:** `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/stages/stage-design-3-2.md`（已批准；执行时先读该文，并按其引用读入下列定稿对应位置当作正式内容）

执行时顺引用读取的定稿（`Spec` 开头已列，绝对路径供执行方直接读取）：
- `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/requirements.md` 的 `## 范围内`（「移除 `language-idioms` 调用与顶替规则」「保留语言判据引用格式」「`language-idioms` 技能包保留但去除顶替描述」「术语表同步」「版本号」行）与 `## 改动项与改动边界` 相关行、`## 正常结果` 语言判据两行；
- `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/nonfunctional-requirements.md`（`Status: ready`，整份不适用）；
- `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/architecture-design.md` 与 `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/high-level-design.md` 的 `## 适用性`（均 `frozen`）；
- `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/plan.md` 的 `## 阶段`（实施子阶段 `3-2` 小节）；
- `C:/Study/shared-skills/.scratch/coding-workflow-stage-skills/stages/stage-design-3-1.md` 的 `## The parts of the how they decided, as they decided them`（前序 `3-1` 已批准定稿 A1、A2 条文）；
- 前序落地定稿文件：`C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md` 的 `### 补充技能清单`、`C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md` 的 `## 写法说明`（本计划**只读不改**）。

## Global Constraints

- 只改以下 11 个文件，其余文件一律不改：
  1. `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（仅 Spec A1–A4）
  2. `C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`（仅 Spec B）
  3. `C:/Study/shared-skills/plugin/agents/criteria-checker.md`（仅 Spec C1、C2）
  4. `C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`（仅 Spec D1、D2）
  5. `C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`（仅 Spec D2）
  6. `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`（仅 Spec D2）
  7. `C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`（仅 Spec E，第 7 行整行）
  8. `C:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md`（仅 Spec F1、F2）
  9. `C:/Study/shared-skills/GLOSSARY.md`（仅 Spec G1）
  10. `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`（仅 Spec G2）
  11. `C:/Study/shared-skills/.claude-plugin/marketplace.json`（仅 Spec G3）
- 不改动 `3-1` 已落地内容：`SKILL.md` 的 `### 补充技能清单` 小节文字、第 4 节 A1 字段句，`references/plan.md` 全文件。不改 `architecture-design.md`、`high-level-design.md`、`requirements.md`、`nonfunctional-requirements.md` 的 `Status` 或正文。
- 不改 `evals/`（含 `evals/language-idioms/`）、不删除 `plugin/skills/language-idioms/` 目录或 `references/`、不改 `skill-judge` 判据与 `skill-judge-dispatch.md`、不给 `criteria-checker` 增加工具或新任务。
- 语言判据新口径：`coding-workflow` 内统一来自本阶段补充技能清单中用户确认的编码规范类技能（无则不指定外部语言判据来源）；引用格式 `<技能名> <条目名或小节名>`；设计技能与判据正文只写「当前已选定的编码规范类技能」中性说法。
- 正文中文，提交与产物不加 AI 署名，不使用任何非 BMP 字符或 U+FE0F；用 Edit 工具改文件，路径写绝对路径。
- 本实施子阶段不单独 `git commit`：所有改动留到开发阶段 3 结束时统一在本地 `main` 提交（不推送、不切分支）；绝不 `git add` 或改动 `.scratch/test-case-design-json-sources/` 与 `.scratch/test-design-redesign/` 中的其它任务文件。

## Review Focus

- `plugin/` 下在五个技能包、`references/` 或 agent 提示词里残留 `language-idioms` 字样（只在 `plugin/skills/language-idioms/` 内部允许存在）→ Task 4 Step 6 验证命令 1、2 核对。
- 通用规则第 5 条条号或「语言判据依据」标题被改，导致架构第 8 条、开发第 9 条、高层第 5 条原引用错位；或误改 `3-1` 的 `### 补充技能清单` → Task 1 Step 7 与 Task 4 Step 6 命令 3 核对。
- 顺手改了 `detailed-design` 判据 5、6、15 正文或破坏 `criteria.md` 15 条编号与「要回答 / 合格」格式 → Task 3 Step 5 验证命令核对。
- 两个版本号文件不一致或 JSON 格式被破坏 → Task 4 Step 5 验证 JSON 解析与相等。
- 引入非 BMP/emoji、漏写 `_Avoid_`、`checks/verify.sh` 失败或误碰其它工作区文件 → Task 4 Step 6 命令 4–7 核对。

---

### Task 1: 改 `coding-workflow/SKILL.md` 四处

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

**Interfaces:**
- Consumes: `3-1` 已写入的 `### 补充技能清单` 小节名（只读引用，不改它）。
- Produces: 同文件中 `5. 语言判据依据：……`（通用规则第 5 条）的新规则文，供架构第 8 条、开发第 9 条、高层第 5 条继续通过原条号引用；`coding-workflow` 内不再引用 `language-idioms`。

- [x] **Step 1: 执行 A1-a 删流程图架构适用分支括号行**

用 Edit 工具，`file_path` 为 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`，`old_string` / `new_string` 照 `Spec` 的 `#### A1` 下「A1-a」代码块原样复制（含两行 old → 一行 new）。

- [x] **Step 2: 执行 A1-b 删流程图高层适用分支括号行**

同上，照 `Spec` 的「A1-b」代码块执行 Edit。

- [x] **Step 3: 执行 A1-c 删流程图实施子阶段括号行**

同上，照 `Spec` 的「A1-c」代码块执行 Edit。

- [x] **Step 4: 执行 A2 替换「六门」引言段为「五门」**

同上，照 `Spec` 的 `#### A2` 代码块执行整行 Edit。

- [x] **Step 5: 执行 A3 替换通用规则第 5 条整行**

同上，照 `Spec` 的 `#### A3` 代码块执行整行 Edit（保持 `5. 语言判据依据：` 开头不变）。

- [x] **Step 6: 执行 A4 替换开发第 1 条中的语言判据括号子串**

同上，照 `Spec` 的 `#### A4` 代码块执行子串 Edit。

- [x] **Step 7: 运行 Task 1 文件级验证**

在 Git Bash 中运行（`SK` 为该文件绝对路径，直接写全路径）：

1. 本文件 `language-idioms` 与旧按需读计数必须为 0：
   - Run: `grep -c -E "language-idioms|按需读语言判据|六门编码指导技能" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
   - Expected: 输出 `0`（grep 无命中退出码 1 属正常）。
2. 「五门」句与通用规则第 5 条各 1 处，且 `3-1` 小节与下游条号引用保持原样：
   - Run: `grep -n -E "^五门编码指导技能|^5\. 语言判据依据：需要语言判据时，用本阶段补充技能清单中|^8\. 语言判据依据：照「各阶段通用规则」第 5 条。$|^9\. 语言判据依据：照「各阶段通用规则」第 5 条。$|^### 补充技能清单$" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
   - Expected: 恰好 5 行（五门 1 行、第 5 条 1 行、架构第 8 条 1 行、开发第 9 条 1 行、`### 补充技能清单` 1 行）。

---

### Task 2: 改技术检查派单文件与 `criteria-checker` 提示词

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`
- Modify: `C:/Study/shared-skills/plugin/agents/criteria-checker.md`

**Interfaces:**
- Consumes: 无代码接口。
- Produces: 派单文件不再有给语言规范文件路径的条目；`criteria-checker` 输出格式中外部规范判据行写 `判据：<技能名> <条目名或小节名>`（保留）。

- [x] **Step 1: 执行 Spec B 删除 `criteria-checker-dispatch.md` 第 11 行整条**

用 Edit 工具，`file_path` 为 `C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`，`old_string` / `new_string` 照 `Spec` 的 `### 逐处改动 B` 代码块原样复制（两行 old 变一行 new）。

- [x] **Step 2: 执行 Spec C1 替换 `criteria-checker.md` 第 63 行**

用 Edit 工具，`file_path` 为 `C:/Study/shared-skills/plugin/agents/criteria-checker.md`，按 `Spec` 的 `#### C1` 代码块替换。

- [x] **Step 3: 执行 Spec C2 替换 `criteria-checker.md` 第 67 行**

用 Edit 工具，同一文件，按 `Spec` 的 `#### C2` 代码块替换。

- [x] **Step 4: 运行 Task 2 验证**

1. 两文件 `language-idioms` 计数为 0：
   - Run: `grep -c "language-idioms" C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md C:/Study/shared-skills/plugin/agents/criteria-checker.md`
   - Expected: 两行均输出 `:0`（文件名后 `:0`）。
2. 派单文件原有结构完好，判据行格式保留：
   - Run: `grep -n -E "^## 高层设计文档的派单|判据：<技能名> <条目名或小节名>" C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md C:/Study/shared-skills/plugin/agents/criteria-checker.md`
   - Expected: 恰好 2 行（派单文件 `## 高层设计文档的派单` 1 行、`criteria-checker.md` 判据格式行 1 行）。

---

### Task 3: 改三个设计技能分界段与详细设计判据总则第 7 行

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`
- Modify: `C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`
- Modify: `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
- Modify: `C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`

**Interfaces:**
- Consumes: 前序 `3-1` 清单概念（只以「当前已选定的编码规范类技能」中性口径表述，不绑 `plan.md`）。
- Produces: 三个设计技能「与其它技能的分界」统一语言判据来源句；`detailed-design` 判据总则第 7 行统一来源句，供判据 5、6、15 共用而不改三处正文。

- [x] **Step 1: 执行 D1 替换 `architecture-design/SKILL.md` description 子串**

用 Edit 工具，`file_path` 为 `C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md`，按 `Spec` 的 `#### D1` 执行替换。

- [x] **Step 2: 执行 D2 替换 `architecture-design/SKILL.md` 分界子串**

同一文件，按 `Spec` 的 `#### D2` 代码块执行一次。

- [x] **Step 3: 执行 D2 替换 `high-level-design/SKILL.md` 分界子串**

`file_path` 改为 `C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`，用同一 `D2` 的 `old_string` / `new_string` 执行一次。

- [x] **Step 4: 执行 D2 替换 `detailed-design/SKILL.md` 分界子串**

`file_path` 改为 `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`，用同一 `D2` 的 `old_string` / `new_string` 执行一次。

- [x] **Step 5: 执行 Spec E 替换 `criteria.md` 第 7 行并做 Task 3 验证**

先用 Edit 按 `Spec` 的 `### 逐处改动 E` 代码块整行替换 `C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md` 第 7 行，再运行以下验证：

1. 四个目标文件 `language-idioms` 计数均为 0：
   - Run: `grep -c "language-idioms" C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`
   - Expected: 四行均输出 `:0`。
2. `criteria.md` 仍为 15 个编号判据，各有 1 行「要回答」和 1 行「合格」：
   - Run: `grep -c "^### [0-9]\+\. " C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md && grep -c "^- 要回答：" C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md && grep -c "^- 合格：" C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`
   - Expected: 三行依次输出 `15`、`15`、`15`。
3. 判据 5、6、15 的关键合格句原样未动：
   - Run: `grep -c -E "错误怎么表达按语言判据写；用到语言判据的条目时，在用到它的决定处写|并发原语按语言判据写；用到语言判据的条目时，在用到它的决定处写|不写语言规则（引用语言判据的条目，写" C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`
   - Expected: 输出 `3`。
4. 三个设计技能正文不写死 `plan.md` 且新来源句各出现 1 次：
   - Run: `grep -c "语言判据归当前已选定的编码规范类技能（无已选定的编码规范类技能时不指定外部语言判据来源），用到条目时引用写" C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
   - Expected: 三个文件各输出 `:1`。

---

### Task 4: 清理 `language-idioms` 顶替句、更新 `GLOSSARY.md` 与版本号并做全量验收

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md`
- Modify: `C:/Study/shared-skills/GLOSSARY.md`
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 1–3 已改完的 `plugin/` 文件（用于全量残留检查）。
- Produces: 供单独调用的 `language-idioms` 技能（无顶替限制句）；`GLOSSARY.md` 新词条「补充技能清单」与更新后的两条；一致版本 `1.46.21`。

- [x] **Step 1: 执行 F1、F2 删 `language-idioms/SKILL.md` 两处顶替文字**

用 Edit 工具，`file_path` 为 `C:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md`，依次按 `Spec` 的 `#### F1` 与 `#### F2` 代码块各执行一次替换。

- [x] **Step 2: 执行 G1 更新并新增 `GLOSSARY.md` 词条**

用 Edit 工具，`file_path` 为 `C:/Study/shared-skills/GLOSSARY.md`，按 `Spec` 的 `#### G1` 代码块做整块替换。

- [x] **Step 3: 执行 G2、G3 抬两处版本号至 `1.46.21`**

用 Edit 工具，分别对 `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`（按 `Spec` `#### G2`）与 `C:/Study/shared-skills/.claude-plugin/marketplace.json`（按 `Spec` `#### G3`）执行 `"version": "1.46.20"` → `"version": "1.46.21"` 替换（每个文件只出现一次）。

- [x] **Step 4: 核对改动行内无占位残留（JSON 解析前先跑）**

- Run: `grep -n "1\.46\.20" C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`
- Expected: 无输出。

- [x] **Step 5: JSON 解析与版本一致性验证**

- Run: `python -I -c "import json; a=json.load(open(r'C:/Study/shared-skills/plugin/.claude-plugin/plugin.json',encoding='utf-8')); b=json.load(open(r'C:/Study/shared-skills/.claude-plugin/marketplace.json',encoding='utf-8')); assert a['version']==b['plugins'][0]['version']=='1.46.21', (a['version'],b['plugins'][0]['version']); print('versions ok:', a['version'])"`
- Expected: 输出 `versions ok: 1.46.21`，退出码 0。

- [x] **Step 6: 全计划跨文件综合验收（在 Git Bash 逐条运行）**

1. `plugin/` 下 `language-idioms` 残留只允许在 `plugin/skills/language-idioms/` 目录内：
   - Run: `grep -rn "language-idioms" C:/Study/shared-skills/plugin/ | grep -v "plugin/skills/language-idioms/" || echo "ONLY_IN_OWN_PACKAGE_OK"`
   - Expected: 输出 `ONLY_IN_OWN_PACKAGE_OK`（前面无其它文件命中行）。
2. `language-idioms` 技能包内部不再有保底/顶替限制句，且保留技能自身引用说明：
   - Run: `grep -n -E "保底|优先用对方|不用本技能" C:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md || echo "NO_OVERRIDE_TEXT_OK"; grep -c "language-idioms <条目名>" C:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md`
   - Expected: 第一行输出 `NO_OVERRIDE_TEXT_OK`（无匹配行），第二行输出 `1`。
3. `3-1` 定稿接口与通用规则第 5 条引用链完整：
   - Run: `grep -n -E "^### 补充技能清单$|^### 各阶段通用规则$|^5\. 语言判据依据：|^8\. 语言判据依据：照「各阶段通用规则」第 5 条。$|^9\. 语言判据依据：照「各阶段通用规则」第 5 条。$" C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
   - Expected: 恰好 5 行；`### 补充技能清单` 行号小于 `### 各阶段通用规则` 行号。
4. `GLOSSARY.md` 三个词条各 1 处且每组紧跟 `_Avoid_`：
   - Run: `grep -n -A 2 -E "^\*\*补充技能清单\*\*：$|^\*\*编码规范类技能\*\*：$|^\*\*语言判据\*\*：$" C:/Study/shared-skills/GLOSSARY.md`
   - Expected: 共输出 11 行（3 组，2 行 `--` 分隔符）；每组恰好 3 行，首行为对应词条标题、第 3 行以 `_Avoid_:` 开头。
5. 所有本次改动文件不含非 BMP 字符与 U+FE0F：
   - Run: `grep -nP '[^\x00-\x{FFFF}]|\x{FE0F}' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md C:/Study/shared-skills/plugin/skills/coding-workflow/references/criteria-checker-dispatch.md C:/Study/shared-skills/plugin/agents/criteria-checker.md C:/Study/shared-skills/plugin/skills/architecture-design/SKILL.md C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md C:/Study/shared-skills/plugin/skills/language-idioms/SKILL.md C:/Study/shared-skills/GLOSSARY.md || echo "NO_NON_BMP_OK"`
   - Expected: 输出 `NO_NON_BMP_OK`（第 4 步的 `①②③` 在 BMP 内，不触发违规）。
6. 仓库自带检查脚本通过：
   - Run: `bash C:/Study/shared-skills/checks/verify.sh`（工作目录 `C:/Study/shared-skills`）
   - Expected: 正常执行完成，退出码 0（全部模块 PASS，无 FAIL）。若有失败：读取失败项原文——若属本需求改动导致的规则文档漂移则修正；若失败源自在工作区并行改动的其它任务文件，原样记录失败命令与原文并在最终报告中如实列出，不修改他人文件、不隐瞒。
7. 工作区改动范围核对：
   - Run: `git -C C:/Study/shared-skills status --short`
   - Expected: `plugin/` 与 `evals/` 相关改动只涉及 Global Constraints 列出的文件（`evals/` 下无任何改动）；`tests/`、`checks/` 下无改动；`.scratch/test-case-design-json-sources/` 与 `.scratch/test-design-redesign/` 保持未暂存状态。

本实施子阶段不设 commit 步骤：所有改动（连同 `3-1`）统一在开发阶段 3 结束且全阶段审阅通过后做一次本地提交。
