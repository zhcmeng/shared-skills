# 实施子阶段 3-1（detailed-design 判据文件与派单产出对齐）Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按已批准设计（含实现后整体评审退回修订版）把 `detailed-design` 的判据文件与派单产出说明改成「以实施子阶段为单位、只写增量并精确引用并入」的口径，修掉评审发现的全部 Important 与 Minor，且判据文件格式保持可被 `criteria-checker` 识别。

**Architecture:** Task 1、Task 2 为第一版实施（已执行完成，工作区 `criteria.md` 与 `SKILL.md` 当前处于第一版文字状态）；Task 3 在批准后的修订版 Spec 基础上，用 Edit 将两文件中需修订的指定行从第一版文字替换为修订后代码块原文，并用新增断言函数 `check_revision` 与原有 `check_criteria`、`check_skill` 合并验证。所有目标替换文字以修订后 Spec 中 `逐处改动 A`、`逐处改动 B` 给出的代码块为唯一文本来源。

**Tech Stack:** Markdown 判据与技能规则文件、Bash（grep/sed/git diff 文本断言）、Edit 工具。

**Spec:** `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/stages/stage-design-3-1.md`（第一版经用户批准后实施；实现后评审退回修订版已重走 `domain-modeling`、builder check 与 `criteria-checker` 各一次并合并处理，已再次获用户批准）

## Global Constraints

- 只修改以下两个插件目标文件：`C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md` 与 `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`；其它任何 `plugin/` 文件、骨架、`checks/`、`high-level-design/` 一律不改。
- 判据文件格式硬约束：保留 `# detailed-design 判据`、6 个 `##` 分组标题、`### 1.` 至 `### 15.` 共 15 条编号与顺序；每条各恰有一行 `- 要回答：` 和一行 `- 合格：`；判据 1 的三个子列表（① 档、② 档、字段名类型豁免，原第 14–16 行）与判据 14、15 全文逐字不动；`criteria.md` 第 3、7 行不动；`SKILL.md` 只改第 8、12、14、18、34 五行，第 22、32 行等其余行不动。
- 术语硬约束：执行单位统一用「实施子阶段」，详细设计产物名统一 `stages/stage-design-<子编号>.md`；不引入「主模块」连续字样；两目标文件不含「功能切片」（`SKILL.md`）与旧产物名 `stage-design-N.md`（`SKILL.md`）。
- 语言判据：纯 Markdown 规则文本修改，不涉及编程语言代码语言判据（`Global Constraints` 记此行，两处不新增字段）。
- 版本号硬约束：本阶段**不抬版本号**（版本号由阶段 4 统一抬到 `1.46.20`）。
- 提交节奏：按宿主 `coding-workflow` 规则「阶段内不提交，到阶段结束才提交」，Task 1–3 均**不单独 `git commit`**；全部任务与评审修订验证通过后随阶段 3 结束做一次本地提交（不加任何 AI 署名，不推送，只精确 `git add` 本需求文件，主工作目录保持 `main`）。覆盖 `writing-plans` 默认的任务级提交步骤。
- 评审修复约束：按用户规则修掉评审的全部 Minor（不留 deferred minor），修完后不重派二次 reviewer、不重复跑 `criteria-checker` 复检。
- 文本规范：修改后的两个目标文件不含非 BMP 字符与 U+FE0F、不含 emoji。

## Review Focus

以下五类是 Spec 暗示但单条替换容易漏掉、会真正影响检查器或后续阶段使用的失败模式；每项已钉到对应任务的断言中：

1. 判据格式坏掉或编号错序导致 `criteria-checker` 回「判据文件格式不支持核对」并停止 → 断言 `### N.`、`- 要回答：`、`- 合格：` 各恰为 15、首行标题在，且 `### 1.` 至 `### 15.` 顺序连续、6 个 `##` 标题俱在（Task 3 Step 4 全套断言）。
2. 误改判据 14、15、判据 1 ①②档子列表、`criteria.md` 第 3/7 行或 `SKILL.md` 第 22/32 行 → 断言关键原句仍在，并用相对 `33c55c1` 的 `git diff` 核对 `criteria.md` 删行恰为 16 行（不含保护行）、`SKILL.md` 删行恰为 5 行（Task 3 Step 5）。
3. 引用目标不在派单清单或找不到位置时检查器误判符合，或与 `criteria-checker` 的 `缺路径` 输入规则冲突 → 断言 A2 含「判不符合并写明缺哪份文档哪个位置」且保留「按 `criteria-checker` 既有「缺路径」输入规则处理」两层口径（Task 3 Step 1/4）。
4. 判据 1/2/3 在「高层不适用 + 架构不适用」组合下退回方向互相矛盾，或判据 15 在高层不适用时两档指针断链 → 断言判据 1、2 退架构均带「`architecture-design.md` 适用时」前提，判据 2 含「判据 15 等所引」映射（Task 3 Step 1/4）。
5. 判据 6 只改共享状态被「写无」放过、判据 12 保护句「未改动且」窄化违背 `requirements.md:17`、或裸「无」被第 3 行判未写理由 → 断言判据 6 共享状态句、判据 12 新保护句（且无旧「未改动且」句）与总则「写无即视为已写明不适用理由」句（Task 3 Step 1/4）。

---

### Task 1: 改写 `detailed-design/references/criteria.md` 判据文件（第一版，已完成）

**状态**：已按第一版 Spec 执行完成（Step 1 `TASK1_FAIL` RED → Step 2 十五处 Edit → Step 3 `TASK1_PASS` GREEN）。Step 4 原计划断言 `grep -c '^-[^-]'` 漏计 `-- ` 开头的列表项删行，已在执行中按 Ruling 改用正确删行统计核实为 16 行（本计划已将命令修正为正确口径，防止重跑误判）。评审修订增量在 Task 3 落地。

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`
- Test: Bash 断言函数 `check_criteria`（不落测试文件）。

**Interfaces:**
- Consumes: 修订后 Spec `### 逐处改动 A` 中未再变化的 A1、A6、A7、A9、A10、A15 及插入结构。
- Produces: 第一版 `criteria.md`（15 条编号与格式、判据 7 去 20 上限、总则引用并入基础段）；Task 3 在其上替换 A2、A3、A4、A5、A8、A11、A12、A13、A14。

- [x] **Step 1: 定义验证函数 `check_criteria` 并确认第一版前失败（已跑出 `TASK1_FAIL`）**

```bash
check_criteria() {
  F=C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md
  test "$(head -n 1 "$F")" = '# detailed-design 判据' &&
  test "$(grep -c '^## ' "$F")" -eq 6 &&
  test "$(grep -c '^### [0-9]\+\. ' "$F")" -eq 15 &&
  test "$(grep -c '^- 要回答：' "$F")" -eq 15 &&
  test "$(grep -c '^- 合格：' "$F")" -eq 15 &&
  test "$(grep -o '^### [0-9]\+' "$F" | grep -o '[0-9]\+' | tr '\n' ',')" = '1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,' &&
  ! grep -q '公开符号 20\|公开符号按名字计数' "$F" &&
  grep -q '四个数字是本技能的工作定义' "$F" &&
  grep -q '从被引用定稿读取对应内容并入核对，视同被审文档已写' "$F" &&
  grep -q '输入输出与需求描述一致即算合格' "$F" &&
  grep -q '签名未改的既有函数不重查' "$F" &&
  grep -q '下划线私有辅助函数、私有常量不在本条登记使用者名单' "$F" &&
  grep -q '每个循环写明终止条件和次数上限' "$F" &&
  grep -q '策略模式、工厂方法、观察者、缓存、惰性求值' "$F" &&
  grep -q '不写函数体和测试代码' "$F" &&
  grep -q '场景清单增减场景或改起点终点' "$F" &&
  ! grep -qP '[^\x00-\x{FFFF}]|\x{FE0F}' "$F"
}
check_criteria && echo TASK1_PASS || echo TASK1_FAIL
```

Expected: 当前第一版文件上输出 `TASK1_PASS`（已完成后作为 Task 3 回归断言使用）。

- [x] **Step 2: 应用第一版 A1–A15（已执行，后续修订见 Task 3）**
- [x] **Step 3: 第一版 `check_criteria` 验证（已输出 `TASK1_PASS`）**
- [x] **Step 4: 删行范围核对（修正后命令，删行数应为 16）**

```bash
test "$(git -C C:/Study/shared-skills diff 33c55c1 --unified=0 -- plugin/skills/detailed-design/references/criteria.md | grep '^-' | grep -v '^---' | wc -l)" -eq 16 && echo DIFF16_OK || echo DIFF16_FAIL
```

Expected: `DIFF16_OK`（不单独 commit）。

### Task 2: 改写 `detailed-design/SKILL.md` 五处（第一版，已完成）

**状态**：已按第一版 Spec 执行完成（Step 1 `TASK2_FAIL` RED → Step 2 五处 Edit → Step 3 `TASK2_PASS`）。`check_skill` 中对第 12 行 B2 括注的断言已同步更新为修订后 B2 兼容写法（不影响旧结果记录，供 Task 3 回归使用）。

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`
- Test: Bash 断言函数 `check_skill`（不落测试文件）。

**Interfaces:**
- Consumes: Task 1 的 `criteria.md`、Spec `逐处改动 B`。
- Produces: 第一版 `SKILL.md` 五处改动（第 8、12、14、18、34 行）；Task 3 仅再改第 12、34 行，其余 3 处保持第一版结果。

- [x] **Step 1: 定义 `check_skill`（含修订后 B2 兼容断言）**

干净定义如下，直接使用本块（后续回归与 Task 3 Step 4 均用本块）：

```bash
check_skill() {
  F=C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md
  ! grep -q '功能切片' "$F" &&
  ! grep -q 'stage-design-N\.md' "$F" &&
  grep -qF '要做实施子阶段的详细设计时' "$F" &&
  grep -qF '实施子阶段不另建高层子文档' "$F" &&
  grep -qF '无子文档要求' "$F" &&
  grep -qF '从头为一个实施子阶段做详细设计' "$F" &&
  test "$(grep -c 'stage-design-<子编号>' "$F")" -eq 2 &&
  sed -n '22p' "$F" | grep -q '^设计文档经技术检查' &&
  sed -n '12p' "$F" | grep -q '不认定某段处理属于哪个场景步骤' &&
  grep -q '四个固定路径' "$F" &&
  grep -q '引用链上实际引用到的定稿文档' "$F" &&
  ! grep -qP '[^\x00-\x{FFFF}]|\x{FE0F}' "$F" &&
  C=C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md &&
  grep -q '从被引用定稿读取对应内容并入核对' "$C"
}
```

- [x] **Step 2: 应用第一版 B1–B5（已执行，后续修订见 Task 3）**
- [x] **Step 3: 第一版 `check_skill` 验证（已输出 `TASK2_PASS`）**
- [x] **Step 4: 第一版 `SKILL_DIFF5_OK` 与 `STAGE3_PREM_OK`（已验证通过）**

### Task 3: 按修订后 Spec 落评审修订（Important 1–5 与 Minor 1–4 全修）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md`（当前为第一版文字，修改第 9、15、22、28、40、54、60、64、70 行）
- Modify: `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md`（当前为第一版文字，修改第 12 行子串与第 34 行整行）
- Test: 下方 Bash 断言函数 `check_revision`（不落测试文件），并回归 `check_criteria`、`check_skill`。

**Interfaces:**
- Consumes: Task 1、Task 2 产出的第一版两文件；修订后 Spec 中 A2、A3、A4、A5、A8、A11、A12、A13、A14 与 B2、B5 的代码块原文（唯一文本来源，不在本计划重抄）。
- Produces: 修订后两文件：判据 1/2/3 架构与高层不适用退回分支互斥一致、判据 15 两档指针经判据 2 映射闭环、引用兜底两层写清、判据 6/9 写「无」条件无冲突、判据 12 与 `requirements.md:17` 对齐、裸「无」经总则豁免满足第 3 行、契约未变接口引用并入、「无需补写未建子文档」窄例外在 A3/B2/B5 三处闭环；供阶段 4 写 `coding-workflow/SKILL.md` 时直接对齐引用。

- [x] **Step 1: 写出 `check_revision` 并确认当前第一版文件上失败（TDD 红）**（已执行：`REV_FAIL` → 落修订后 `REV_PASS`）

在 Bash 中运行（`check_revision` 用 `grep -qF` 固定子串匹配，避免正则元字符干扰）：

```bash
check_revision() {
  C=C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md
  S=C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md
  grep -qF '即视为已写明本条不适用理由' "$C" &&
  grep -qF '判据 3–6 看接口契约' "$C" &&
  grep -qF '作答范围同样以该条' "$C" &&
  grep -qF '判不符合并写明缺哪份文档哪个位置' "$C" &&
  grep -qF '「缺路径」输入规则处理' "$C" &&
  ! grep -qF '主改模块名' "$C" &&
  grep -qF '本次改动涉及的模块名（涉及多个模块时全部列出）' "$C" &&
  grep -qF '`architecture-design.md` 适用时退回架构设计文档' "$C" &&
  grep -qF '先回需求核对需求入口与范围' "$C" &&
  grep -qF '判据 15 等所引' "$C" &&
  grep -qF '在本设计里定，高层设计不适用时不回写高层文档' "$C" &&
  grep -qF '本份没有新增或改动的对外接口时写「无」' "$C" &&
  grep -qF '无接口变动但有新增或改动共享可变状态时，仍须写明其加锁与复制责任' "$C" &&
  grep -qF '也没有新增或改动状态迁移与相关事件时写「无」' "$C" &&
  grep -qF '含私有处理函数' "$C" &&
  grep -qF '本份没有新增或改动到的错误时写「无」' "$C" &&
  grep -qF '已在已冻结前序设计定稿的抽象（含本份改动的）不因本条被要求在本设计中直接删改' "$C" &&
  ! grep -qF '既有未改动且已在已冻结前序设计定稿' "$C" &&
  ! grep -qF '此写法已说明本条不适用理由' "$C" &&
  ! grep -qF '无（本份无新增或改动' "$C" &&
  sed -n '12p' "$S" | grep -qF '写明无需补写依据而未建子文档时亦无子文档要求' &&
  sed -n '34p' "$S" | grep -qF '派单前逐条核对本设计正文精确引用到的每份文档均已列入依据清单且对应文件存在可读' &&
  sed -n '34p' "$S" | grep -qF '高层设计适用且所属开发阶段已建该子文档时给' &&
  ! grep -qP '[^\x00-\x{FFFF}]|\x{FE0F}' "$C" &&
  ! grep -qP '[^\x00-\x{FFFF}]|\x{FE0F}' "$S"
}
check_revision && echo REV_PASS || echo REV_FAIL
```

Run: 上述完整代码块。
Expected: 输出 `REV_FAIL`（当前文件还是第一版，尚无上述修订句）。若意外输出 `REV_PASS`，停下检查是否测试写错。

- [x] **Step 2: 用 Edit 把 `criteria.md` 九处第一版文字替换为修订后 Spec 代码块原文**

打开 `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/stages/stage-design-3-1.md` 的 `### 逐处改动 A`，对以下 9 处用 Edit（`old_string` 取当前 `criteria.md` 对应行完整一行——可先 Read 当前文件确认行内容，确保唯一精确匹配）：

| Spec 项 | 当前 `criteria.md` 行号 | 替换范围 | 替换后文字来源 |
|:---|:---|:---|:---|
| A2 | 第 9 行（`本判据只审被审详细设计…` 总则段） | 整行替换 | Spec `#### A2` 代码块那一整段 |
| A3 | 第 15 行（判据 1 `- 合格：` 行） | 整行替换（保留其后 `  - ① 档`、`  - ② 档`、`  - 字段名、类型` 三行不动） | Spec `#### A3` 代码块那一行（末尾接「高层设计适用且发现不一致时分两档处理：」） |
| A4 | 第 22 行（判据 2 `- 合格：` 行） | 整行替换 | Spec `#### A4` 代码块那一行 |
| A5 | 第 28 行（判据 3 `- 合格：` 行） | 整行替换 | Spec `#### A5` 代码块那一行 |
| A8 | 第 40 行（判据 6 `- 合格：` 行） | 整行替换 | Spec `#### A8` 代码块那一行 |
| A11 | 第 54 行（判据 9 `- 合格：` 行） | 整行替换 | Spec `#### A11` 代码块那一行 |
| A12 | 第 60 行（判据 10 `- 合格：` 行） | 整行替换 | Spec `#### A12` 代码块那一行 |
| A13 | 第 64 行（判据 11 `- 合格：` 行） | 整行替换 | Spec `#### A13` 代码块那一行 |
| A14 | 第 70 行（判据 12 `- 合格：` 行） | 只替换 `- 合格：` 行，第 69 行 `- 要回答：` 不动 | Spec `#### A14` 代码块的第二行（`- 合格：…` 那行） |

其余行（含 A1、A6、A7、A9、A10、A15 对应行、第 3 行、第 7 行、分组标题、判据 14、15）一律不动。

- [x] **Step 3: 用 Edit 把 `SKILL.md` 第 12、34 行替换为修订后 B2、B5 文字**

严格按 Spec `#### B2`、`#### B5`：
- B2：在 `C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md` 第 12 行内做子串替换——`old_string` 为当前文件里已有的第一版 B2 子串（`` `architecture-design.md`、高层设计总文档 `high-level-design.md` 的 `Status` 都是 `frozen` `` 起到第一个「）」止的括号段），`new_string` 为 Spec `#### B2`「替换为以下子串」代码块原文；第 12 行开头与后半句「缺了就停下……不认定某段处理属于哪个场景步骤。」不动。
- B5：整行替换第 34 行（以 `派 \`criteria-checker\` 核对判据：` 开头、以 `第 1 条。` 结尾的那一行）为 Spec `#### B5` 代码块那一整行（内含一次「派单方式、不符合项的分拣与判据导出照……第 1 条。」）。
- 绝不碰第 22、32 行。

- [x] **Step 4: 跑 Task 3 与全套回归断言（TDD 绿）**（已执行：`REV_PASS`、`SUITE_GREEN`）

在 Bash 中定义 Task 1 的 `check_criteria`、Task 2 Step 1 代码块的 `check_skill` 与 Task 3 Step 1 的 `check_revision`，运行：

```bash
check_revision && echo REV_PASS || echo REV_FAIL
check_criteria && check_skill && echo SUITE_GREEN || echo SUITE_FAIL
```

Expected: 依次输出 `REV_PASS` 与 `SUITE_GREEN`，最后一条命令退出码为 0。若失败，检查是否漏改某行或 `old_string` 误匹配，修好后重跑全套。

- [x] **Step 5: 核对保护行零改动、`git diff` 删行范围与仓库静态检查**（已执行：全部 `IDENTICAL`、`verify.sh` 通过）

```bash
C=C:/Study/shared-skills/plugin/skills/detailed-design/references/criteria.md
S=C:/Study/shared-skills/plugin/skills/detailed-design/SKILL.md
ORIG_C() { git -C C:/Study/shared-skills show 33c55c1:plugin/skills/detailed-design/references/criteria.md; }
ORIG_S() { git -C C:/Study/shared-skills show 33c55c1:plugin/skills/detailed-design/SKILL.md; }
CN=$(git -C C:/Study/shared-skills diff 33c55c1 --unified=0 -- plugin/skills/detailed-design/references/criteria.md | grep '^-' | grep -v '^---' | wc -l)
SN=$(git -C C:/Study/shared-skills diff 33c55c1 --unified=0 -- plugin/skills/detailed-design/SKILL.md | grep '^-' | grep -v '^---' | wc -l)
echo "criteria deleted=$CN, SKILL deleted=$SN"
test "$CN" -eq 16 && echo DIFF16_OK || echo DIFF16_FAIL
test "$SN" -eq 5 && echo SKILL_DIFF5_OK || echo SKILL_DIFF5_FAIL
diff <(ORIG_C | grep '^  - ') <(grep '^  - ' "$C") && echo SUBLIST_1_IDENTICAL || echo SUBLIST_1_DIFF
diff <(ORIG_C | sed -n '/^### 14\./,$p') <(sed -n '/^### 14\./,$p' "$C") && echo C14_15_IDENTICAL || echo C14_15_DIFF
diff <(ORIG_C | sed -n '3p;7p') <(sed -n '3p;7p' "$C") && echo LINES3_7_IDENTICAL || echo LINES3_7_DIFF
diff <(ORIG_C | grep '^## ') <(grep '^## ' "$C") && echo H2_IDENTICAL || echo H2_DIFF
diff <(ORIG_S | sed -n '22p;32p') <(sed -n '22p;32p' "$S") && echo SKILL_LINES22_32_IDENTICAL || echo SKILL_LINES22_32_DIFF
bash C:/Study/shared-skills/checks/verify.sh && echo VERIFY_OK
```

Expected（全部满足）：
- `criteria deleted=16` 并输出 `DIFF16_OK`（`criteria.md` 相对 `33c55c1` 仍恰好删 16 行，修订只改已替换行内容不增减删行）；
- `SKILL deleted=5` 并输出 `SKILL_DIFF5_OK`（`SKILL.md` 仍恰好删 5 行）；
- 依次输出 `SUBLIST_1_IDENTICAL`、`C14_15_IDENTICAL`、`LINES3_7_IDENTICAL`、`H2_IDENTICAL`、`SKILL_LINES22_32_IDENTICAL`（判据 1 三个子列表、判据 14/15 全文、第 3/7 行、6 个 `##` 标题、`SKILL.md` 第 22/32 行与原版逐字节一致）；
- `bash C:/Study/shared-skills/checks/verify.sh` 末尾输出「全部通过」并接 `VERIFY_OK`（70-version-consistency 仅提示不失败，版本号在阶段 4 抬）。

本任务完成后不单独 commit；随后由宿主主代理清理临时账本目录 `.tmp/stage-3-1/`（先收集全部 `Ruling:` 到汇报）、在 `.scratch/coding-workflow-main-module-stages/plan.md` 阶段 3 标题标「（已完成）」并写结果引用块，按宿主规则在阶段 3 结束做一次本地 `git commit`（只精确 `git add` 本需求文件：两个插件文件、`stages/stage-design-3-1.md`、本计划、`requirements.md`、`plan.md`、`issues/02-term-change-result.md`；提交信息无 AI 署名、不推送；提交哈希回填 `plan.md` 引用块随阶段 4 首次提交入库），并向用户汇报全部 Ruling、修复项与首轮漏发 `domain-modeling` 的事实说明。
