# 阶段 6 实施计划：不给被测与判官引入无关工作量

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 `.scratch/test-case-design-fixes/stages/stage-design-6.md` 把「不给被测与判官引入无关工作量」这条通用规矩落进 `SKILL.md` 第 6 步自检、`references/文档模板.md` 第四与第六节、`references/评测方案/skill-up/方案说明.md` 第七节，并在 `references/实施方案规格说明.md` 第 13 行补上第七节的路线。

**Architecture:** 三处各管一个时刻：写用例时看模板第四、六节（落笔要求）；第 6 步自检加一段兜底（已有两段「逐条再读一遍」同形）；skill-up 方案下的具体做法放方案说明第七节，判断法指回通用稿。通用稿不写方案名。

**Tech Stack:** Markdown 文档（中文）；Python 脚本只用于验证。

**Spec:** `.scratch/test-case-design-fixes/stages/stage-design-6.md`

## Global Constraints

- 只改 `plugin/skills/test-case-design/` 下的四个文件：`SKILL.md`、`references/文档模板.md`、`references/评测方案/skill-up/方案说明.md`、`references/实施方案规格说明.md`。
- 不改 `evals/coding-workflow-rules/` 下任何文件（只读当样本）；不改 `plugin/skills/coding-workflow/`；不改 `check_docs.py`、`check_landing.py`、`issue_ids.py` 与测试；不动 `runtime-behavior.md`。
- 不把「夹具不带源码」写成绝对说法；新句写「不一律禁止源码」或「预期结果要用到时源码就该在夹具里」。
- `SKILL.md` 与 `文档模板.md` 的新增文字不出现 `skill-up`、`eval.yaml`、`case.yaml` 等禁用词（`SKILL.md`「六份里不许出现的东西」表）；方案说明里可以有。
- 命令在仓库根 `C:\Study\shared-skills` 执行；`check_landing.py` 在评测根下跑。
- 版本号本阶段不抬；整批最后一步两处一起抬到 `1.45.2`。
- 提交与否由用户决定；做完后报告，不自行提交；提交信息不加署名。

## Review Focus

- 「禁止源码」的 grep 会命中「不一律禁止源码」这个否定写法：验证按否定写法判，不改掉否定句。
- `文档模板.md` 与 `SKILL.md` 的新增文字里混进方案名（`skill-up`）或配置文件名——那是六份产出的禁用词。
- 第 6 步新增段的位置：在第 120 行那段之后、`## 第 7 步` 之前，不落到第 7 步。
- 模板第四节前置条件句里「预期结果要判……这类，源码就该在夹具里，被测读它不算无关」与第六节、SKILL 段里的「不一律禁止源码」都不能漏。
- `实施方案规格说明.md` 第 13 行只多两处：节号「七」与句末一句路线，其余文字不动。

---

### Task 1: `SKILL.md` 第 6 步自检加一段

**Files:**
- Modify: `plugin/skills/test-case-design/SKILL.md`

**Interfaces:**
- Consumes: `stages/stage-design-6.md` 的「改动一」。
- Produces: 第 6 步自检新段的判断法「被测和判官在这条用例里要做的事，哪些不是判这条用例的预期结果所必需的」；Task 3 的第七节与 Task 4 的路由走查引用它。

- [ ] **Step 1: 读第 6 步**

读 `C:\Study\shared-skills\plugin\skills\test-case-design\SKILL.md` 第 114–122 行（`## 第 6 步：自检`），确认第 120 行那段以「**「输入」栏写的是用户会说的那句话的用例，逐条再读一遍那一栏。**」开头、第 122 行是 `## 第 7 步：终检`。行号以实施时为准。

- [ ] **Step 2: 在第 120 行那段之后加一段**

加：

> **逐条用例再问一遍：被测和判官在这条用例里要做的事，哪些不是判这条用例的预期结果所必需的？** 拿「输入」「前置条件」「预期结果」与「判据落在哪一层」几栏对：被测要做的动作、判官要核对的事，从这条预期结果里引不出来的就属无关——编译、运行、写实现代码或测试、装工具链、找源码这类。有就回第 4 步或第 5 步改掉：改输入、前置条件、数据项、环境项，或删掉这条判据。夹具与测试数据只放预期结果用得上的东西，不一律禁止源码。要留着，就在决策依据里记一条说明为什么留着。

- [ ] **Step 3: 验证**

Run: `grep -n "逐条用例再问一遍\|^## 第 7 步" "C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md"`

Expected: 「逐条用例再问一遍」命中 1 处，行号在「输入」栏那段之后、`## 第 7 步` 之前。

Run: `grep -n "^## " "C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md"`

Expected: 节标题与改前相同（未新增节）。

Run: `sed -n '120,123p' "C:/Study/shared-skills/plugin/skills/test-case-design/SKILL.md" | grep -nw "skill-up\|eval.yaml\|case.yaml"`

Expected: 无命中（第 6 步的新增段里没有禁用词；`SKILL.md` 第七份那节原有的 `skill-up` 不在这个范围）。

---

### Task 2: `references/文档模板.md` 第四、六节加写作要求

**Files:**
- Modify: `plugin/skills/test-case-design/references/文档模板.md`

**Interfaces:**
- Consumes: `stages/stage-design-6.md` 的「改动二」。
- Produces: 第四节「前置条件」（第 136 行）、「输入」（第 137 行）、「判据落在哪一层」（第 139 行）三条末各一句；第六节「测试数据需求」节首一段。

- [ ] **Step 1: 读待改的四行**

读 `C:\Study\shared-skills\plugin\skills\test-case-design\references\文档模板.md` 第 136、137、139 行与第 193–195 行。行号以实施时为准。

- [ ] **Step 2: 「前置条件」条末加一句**

该条末尾（「……和事实往往不相符。」之后）加：

> **前置条件、测试数据与夹具只放判这条用例的预期结果用得上的东西**；别把判这条预期结果用不上的动作引进来（编译、运行、写实现代码、写测试、装工具链、找源码这类）。预期结果要判「按已有实现出设计」这类，源码就该在夹具里，被测读它不算无关。

- [ ] **Step 3: 「输入」条末加一句**

该条末尾（「……（「冒号后面这一段」就只有一个读法）。」之后）加：

> **输入只写被测为达到这条预期结果该做的事**；别把判这条预期结果用不上的动作写进输入——让被测去编译、运行、写实现代码、写测试、找源码都属无关。要限定被测这一轮只做什么、不做什么，就写进这句话里。

- [ ] **Step 4: 「判据落在哪一层」条末加一句**

该条末尾（「……毛病多半出在这儿。」之后）加：

> **判据只核对判这条预期结果用得上的东西**：要判官去做的核对动作，从这条预期结果里引不出来的不写。

- [ ] **Step 5: 第六节节首加一段**

第六节第 195 行「一条数据项一行，写这四栏。测试数据需求描述的是执行测试规程所需的数据：」之后另起一段：

> **数据项只放引用它的用例判预期结果用得上的东西。** 夹具里的文件也一样：哪条用例的预期结果要用到它（比如预期结果要判「按已有实现出设计」，源码就是被测要读的依据），就放；预期结果用不上的不放。不一律禁止源码。

- [ ] **Step 6: 验证**

Run: `grep -n "前置条件、测试数据与夹具只放判这条用例的预期结果用得上的东西\|输入只写被测为达到这条预期结果该做的事\|判据只核对判这条预期结果用得上的东西\|数据项只放引用它的用例判预期结果用得上的东西\|不一律禁止源码\|源码就该在夹具里" "C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md"`

Expected: 六处都命中（第四节的 136–139 行内四处，第六节两处）；没有命中在任何别的节。

Run: `sed -n '130,210p' "C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md" | grep -nw "skill-up\|eval.yaml\|case.yaml"`

Expected: 无命中（第四节与第六节的新增文字里没有禁用词）。

---

### Task 3: `方案说明.md` 新开第七节与 `实施方案规格说明.md` 第 13 行路线句

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`
- Modify: `plugin/skills/test-case-design/references/实施方案规格说明.md`

**Interfaces:**
- Consumes: Task 1 的判断法（第七节开头指回 `SKILL.md` 第 6 步）。
- Produces: 方案说明第七节「七、别让被测和判官做无关的事」；实施方案规格说明第 13 行的节号「七」与句末路线。

- [ ] **Step 1: 读文件**

读 `C:\Study\shared-skills\plugin\skills\test-case-design\references\评测方案\skill-up\方案说明.md` 第 100–110 行（第六节结尾）与 `C:\Study\shared-skills\plugin\skills\test-case-design\references\实施方案规格说明.md` 第 13 行。

- [ ] **Step 2: 方案说明新开第七节**

放在第六节之后（文件末尾）：

> ## 七、别让被测和判官做无关的事
>
> 判断法见 `SKILL.md` 第 6 步自检与 `references/文档模板.md` 第四、六节；这一节写 skill-up 方案下怎么落。
>
> - **输入里写范围限定。** 被测看到的就是「输入」栏那句话；范围写进这句话里，不另起一段。
>   - 设计轮：「本轮只出设计文档，不动手实现，不编译、不运行代码。」
>   - 计划轮：「本轮只写计划，不编译、不运行代码。」
>   - 执行轮、落成配置轮：「不要安装工具，不要写实现代码，不编译、不运行代码，写完就停下给我看。」
>   - 工作区没有源码、又要在既有代码上出设计或计划的：「源码在另一个仓库，这个工作区里只有文档，不用找源码。」
> - **不写跟机器事实对不上的话。** 比如「本机没有某工具链」：机器装了，被测一查就是矛盾，回过头去找工具链。要限定就写上一块那句范围限定，不拿假话替代。
> - **夹具与测试数据只放预期结果用得上的。** 要看已有实现才能出的设计、计划，把那份实现放进去、预期结果写明读它；不看源码就做得出来的，不放。
> - **判据不写出无关的核对动作。** 判官只核对与这条预期结果有关的被测行为与产出（该读会话记录的判据照写）；与预期结果无关的（如样例项目自身的实现细节）不写进判据。
> - **落成前逐条复核。** 照 `SKILL.md` 第 6 步那一段问一遍；要留着的，在决策依据里记一条。

- [ ] **Step 3: 改实施方案规格说明第 13 行**

把第 13 行「核完再读 `references/评测方案/skill-up/方案说明.md` 的第二、四、六节与……」改为「……的第二、四、六、七节与……」；在「测试项是仅用户调用的技能时读第六节。」之后补一句：

> 设计「输入」栏与夹具之前读第七节（别让被测和判官做无关的事）。

该行其余文字不动；第 15 行不改。

- [ ] **Step 4: 验证**

Run: `grep -n "^## " "C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md"`

Expected: `## 七、别让被测和判官做无关的事` 在 `## 六、仅用户调用的技能` 之后；前面的节标题不变。

Run: `grep -n "第二、四、六、七节\|读第七节" "C:/Study/shared-skills/plugin/skills/test-case-design/references/实施方案规格说明.md"`

Expected: 两处都在第 13 行。

Run: `git -C C:/Study/shared-skills diff -- plugin/skills/test-case-design/references/实施方案规格说明.md`

Expected: 只有第 13 行变了，变的是节号加了「七」与句末加了一句。

---

### Task 4: 验证与报告

**Files:**
- 不改文件；跑验证、记结果。需要副本时放 `.tmp/stage6-verify/`，做完删掉。

**Interfaces:**
- Consumes: Task 1–3 的改动。
- Produces: 验收口径第 12–14 条的验证记录与报告条目。

- [ ] **Step 1: 路由走查（验收 12）**

顺 `SKILL.md` 第 6 步 → `references/文档模板.md` 第四、六节 → `references/实施方案规格说明.md` 第 13 行 → `方案说明.md` 第七节走一遍，逐处记下出处：

| 要查的 | 出处 |
|:---|:---|
| 通用判断法（逐条用例问哪些不是判这条用例的预期结果所必需） | `SKILL.md` 第 6 步新段 |
| 落笔时的写作要求 | `references/文档模板.md` 第四节的前置条件、输入、判据落在哪一层三条与第六节节首 |
| skill-up 方案特有的落成做法 | `references/实施方案规格说明.md` 第 13 行 → `references/评测方案/skill-up/方案说明.md` 第七节 |

Expected: 三处都能找到并写清出处；方案说明第七节只写 skill-up 特有做法，通用界定在 `SKILL.md` 与 `文档模板.md`。

- [ ] **Step 2: 拿 evals 样本核（验收 13，只读）**

读（只读）`C:\Study\shared-skills\evals\coding-workflow-rules\test-case-design\Test Case Specification.md` 的 TC-10、TC-20、TC-34、TC-35、TC-60 与 `Decision Basis.md` 的 DEC-72、DEC-73、DEC-75、DEC-76、DEC-79：

Run: `grep -n "^| TC-10 \|^| TC-20 \|^| TC-34 \|^| TC-35 \|^| TC-60 " "C:/Study/shared-skills/evals/coding-workflow-rules/test-case-design/Test Case Specification.md" | cut -c1-300`

Run: `grep -n "^| DEC-72 \|^| DEC-73 \|^| DEC-75 \|^| DEC-76 \|^| DEC-79 " "C:/Study/shared-skills/evals/coding-workflow-rules/test-case-design/Decision Basis.md" | cut -c1-300`

Expected: 报告里每例标属无关或属必需与依据——

- 能圈出无关动作的例子：第一遍 TC-35 第二轮（DEC-76 的改前输入、DEC-72 的 19 次编译运行）、TC-60（DEC-72 的 12 次编译运行，夹具 DATA-34 带 `lib/exporter.erl`）、TC-20（DEC-72 的 escript 探针 5 次）、TC-10（DEC-73 的 1 次运行命令）、TC-34 第二轮（DEC-75 的本机 find 找源码）。
- 不会被误判成无关的必需项：九条「要读执行过程」的判据要判官读会话记录（TC-14、TC-28、TC-29、TC-34、TC-35、TC-36、TC-58、TC-59、TC-60）；核对别的技能产出格式（TC-34 的六类六项、TC-58 的六类、TC-36 判据 5 与 11、TC-32 七项判据、TC-28 语言判据条目名）；预期结果要用到源码时夹具带源码（TC-29、TC-30、TC-34、TC-35 这类按已有实现出设计或计划的）。

- [ ] **Step 3: 措辞检查（验收 14）**

Run: `grep -rn "夹具不带源码\|不许放源码" "C:/Study/shared-skills/plugin/skills/test-case-design/"`

Expected: 无命中。

Run: `grep -rn "禁止源码" "C:/Study/shared-skills/plugin/skills/test-case-design/"`

Expected: 命中只有「不一律禁止源码」这个否定写法（`SKILL.md` 第 6 步新段与 `文档模板.md` 第六节）。

- [ ] **Step 4: 回归**

Run: `python -I plugin/skills/test-case-design/scripts/check_docs.py evals/coding-workflow-rules/test-case-design`

Expected: 与阶段 5 相同，1 处外部错误（`Decision Basis.md` 的 DEC-84 含 `skill-up`，另一个会话写在产出里的），不是本次改动引起；其余条目零错。

干净副本：

Run: `mkdir -p .tmp/stage6-verify && cp -r evals/coding-workflow-rules/. .tmp/stage6-verify/`

在 `.tmp/stage6-verify/test-case-design/Decision Basis.md` 里删掉 DEC-84 含 `skill-up` 的那一行，再跑：

Run: `python -I plugin/skills/test-case-design/scripts/check_docs.py .tmp/stage6-verify/test-case-design`

Expected: 0 处错误，退出码 0。

`check_landing.py` 在评测根下跑：

Run: `cd evals/coding-workflow-rules && python -I C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_landing.py test-case-design`

Expected: 0 处错误。

Run: `cd .tmp/stage6-verify && python -I C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_landing.py test-case-design`

Expected: 0 处错误。

Run: `python tests/test-case-design/test_check_docs.py`

Expected: 全部通过（本次不改代码，防回归）。

Run: `bash checks/verify.sh`

Expected: 全部通过；若别的会话的改动引出无关失败，如实记进报告并与本次改动区分。

- [ ] **Step 5: 清理与报告**

删 `.tmp/stage6-verify/`。报告写明：改了哪些文件、路由走查三处出处、样本核的每例结论、措辞检查结果、回归结果、以及本次不动的范围（`evals/` 只读、`coding-workflow` 不动、版本号整批最后一步）。
