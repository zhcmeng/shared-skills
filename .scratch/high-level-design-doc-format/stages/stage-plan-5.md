# 阶段 5 实施计划：high-level-design 不适用格式改成三列表格

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 high-level-design 技能里所有标为不适用的地方统一改成三列表格（项、判断、依据；判断列写「不适用」，依据列写理由），并让不适用层结论文档去掉「当前现状」一节、适用性按三列表格列四项高层层职责；适用时的格式与草稿缺内容的文字写法不变。

**Architecture:** 只改三份 Markdown 参考/说明文件。先改判据（`criteria.md`）的总则、文件头说明与判据 1，再改 `SKILL.md` 的同一口径，最后改模板开头与模板说明里的结论文档骨架与示例；改完用 `grep` 核对旧说法无残留、再跑仓库全量检查。没有可运行的代码与单元测试。

**Tech Stack:** Markdown、Bash 检查脚本 `checks/verify.sh`。

**Spec:** `.scratch/high-level-design-doc-format/stages/stage-design-5.md`（阶段 5 设计，已获用户批准）。它引用的 `architecture-design.md` 与 `high-level-design.md` 均为本层不适用、已冻结；`requirements.md`（ready）与 `nonfunctional-requirements.md`（ready）给出需求与范围。

## Global Constraints

以下各条逐字取自 Spec 或需求文档，每个任务的任务要求都隐含这一节。

- 本次只改不适用的格式，适用时的格式要求不变；不改 14 条判据的实质内容；不改产出文档十个栏目标题与顺序；不改技能参考文件自身排版形态；不改 `SKILL.md` 的流程说明；不改其它技能。
- 不适用表固定列为 `项`、`判断`、`依据`；「判断」列写「不适用」；「依据」列写理由。逐条判据「项」写判据条名；不适用层结论文档「项」写场景数据流、通信协议、持久化、事务边界四项。
- 不适用的情形包括判据不适用与判据 1 不构成场景；整理草稿时草稿没有给出该栏内容仍用文字写明缺什么即可，不用表格。
- 不适用层结论文档不设「当前现状」一节；正文只写「本层不适用」与依据；没有结构关系时不画图。
- 只改 `plugin/skills/high-level-design/SKILL.md`、`plugin/skills/high-level-design/references/criteria.md`、`plugin/skills/high-level-design/references/high-level-design-template.md`；不改 `evals/high-level-design/`（阶段 6 处理）、不改 `.scratch/high-level-design-doc-format/sample-high-level-design.md`。
- 改文件用 Read / Edit / Write，不用脚本批量替换。
- 正文不用 emoji 这类非 BMP 字符。
- 版本号：交付前确认 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致（本批工作区已是 `1.45.5`；如未变则不动，如果本阶段提交前版本已变则两处一起抬最后一位）。
- 本计划不写 `git commit` 步骤；提交与推送等用户发话。提交信息不加 AI 署名。

## Review Focus

Spec 隐含、而仓库检查脚本查不出来的五处，每处落到 owning task 的核对步骤里。

1. `SKILL.md`「怎么用」里仍留旧的「判据不适用时用文字写明即可，不用表格」→ Task 2 步骤 3。
2. `criteria.md` 判据 1 仍留「写「无」并说明为什么不构成场景」→ Task 1 步骤 4。
3. `criteria.md` 总则里 `判据不适用时` 仍写「用文字写明」或列名写成「高层层职责、判断、依据」→ Task 1 步骤 3。
4. 模板第 3 行把「没有适用内容」仍写成不用表格，或仍保留「本层不适用」→ Task 3 步骤 3。
5. 模板说明的结论文档骨架仍含「当前现状」表，或表头仍是「高层层职责、判断、依据」、`<判断>` 占位没写成「不适用」→ Task 3 步骤 5。

---

### Task 1: 改 `criteria.md`

**Files:**
- Modify: `plugin/skills/high-level-design/references/criteria.md`

**Interfaces:**
- Consumes: Spec「已定的做法」里 `criteria.md` 第 1–3 条的改后文字。
- Produces: 不适用格式的唯一权威：三列 `项`、`判断`、`依据`，判断列写「不适用」，判据 1 不构成场景也走这张表；判据 1 不再写「无」。

- [ ] **Step 1: 读 Spec 对应节与现网 criteria.md**

Read `.scratch/high-level-design-doc-format/stages/stage-design-5.md` 的「已定的做法」中 `criteria.md` 一节，以及 `plugin/skills/high-level-design/references/criteria.md` 全文。

Expected: 现网第 3 行写「这一条就写「不适用」并给出理由，逐条写」；第 5 行写「判据不适用时……用文字写明即可，不用表格」；判据 1 末句写「只有单个模块参与的事情写「无」并说明为什么不构成场景」。

- [ ] **Step 2: 改文件头说明（第 3 行）的不适用句**

把第 3 行的：

> 判据问的东西在这个系统里不存在时（只有一个模块、没有外部调用、没有持久化这类），这一条就写「不适用」并给出理由，逐条写；不要改答别的内容。

换成 Spec 的改后文字：

> 判据问的东西在这个系统里不存在时（只有一个模块、没有外部调用、没有持久化这类），这一条就写「不适用」并给出理由，逐条写，并按下面总则用三列表格列出判断依据；不要改答别的内容。

Expected: 第 3 行出现「并按下面总则用三列表格列出判断依据」，上下文其余文字不变。

- [ ] **Step 3: 改总则段（第 5 行）的不适用句**

把第 5 行的第二句：

> 判据不适用时（写「不适用」并给出理由，或判据 1 写「无」并说明为什么不构成场景），用文字写明即可，不用表格；照已有草稿整理、草稿没有给出该判据内容的，写明缺什么即可，也不用表格。

换成 Spec 的改后文字：

> 判据不适用时（含判据 1 不构成场景），用三列表格列出判断依据：列为项、判断、依据，「项」列写判据条名，「判断」列写「不适用」，「依据」列写理由；照已有草稿整理、草稿没有给出该判据内容的，写明缺什么即可，也不用表格。

同段第一句「除判据 13 外……适用的正式内容才用表格与图，不需要为表格而表格。」原样保留。

Expected: 第 5 行包含「列为项、判断、依据」和「含判据 1 不构成场景」；不再出现「判据 1 写「无」」与「判据不适用时……用文字写明即可」。

- [ ] **Step 4: 改判据 1 的「合格」末句**

把：

> 只有单个模块参与的事情写「无」并说明为什么不构成场景。

换成 Spec 的改后文字：

> 只有单个模块参与的事情写「不适用」，并按总则用三列表格列出判断依据（项写场景清单，依据写为什么不构成场景）。

Expected: 判据 1 的「合格」含「项写场景清单，依据写为什么不构成场景」，全文不再有判据 1 写「无」的写法。

- [ ] **Step 5: 核对旧说法与适用格式未动**

Run: `grep -n "判据不适用时\|写「无」\|项写场景清单\|判断.*不适用" C:/Study/shared-skills/plugin/skills/high-level-design/references/criteria.md`

Expected: 只有新写法的行命中；`判据不适用时（含判据 1 不构成场景）` 一行、判据 1「项写场景清单」一行与文件头「并按下面总则用三列表格列出判断依据」一行存在；旧句「用文字写明即可，不用表格」不再出现；第 5 行第一句与 14 条判据原业务列名没有改动。

### Task 2: 改 `SKILL.md`

**Files:**
- Modify: `plugin/skills/high-level-design/SKILL.md`

**Interfaces:**
- Consumes: Task 1 定下的三列表格口径；Spec「已定的做法」的 `SKILL.md` 一节。
- Produces: `SKILL.md` 的 `怎么用` 与 `criteria.md` 对同一口径一致，流程说明与其他栏目不动。

- [ ] **Step 1: 定位旧句**

在 `plugin/skills/high-level-design/SKILL.md` 的「怎么用」第一个入口里定位：

> 判据问的东西在这个系统里不存在时（只有一个模块、没有外部调用、没有持久化这类），这一条就写「不适用」并给出理由，逐条写；不要改答别的内容。适用的正式内容才按「合格」里写明的表格与图给出，不要为表格而表格：判据不适用时用文字写明即可，不用表格；照已有草稿整理时草稿没有给出某栏内容的，写明缺什么即可，也不用表格。

Expected: 找到以「判据问的东西在这个系统里不存在时」开头、以「写明缺什么即可，也不用表格。」结尾的这一段。

- [ ] **Step 2: 替换为 Spec 的改后文字**

替换成：

> 判据问的东西在这个系统里不存在时（只有一个模块、没有外部调用、没有持久化这类），这一条就写「不适用」并给出理由，逐条写，并按总则用三列表格列出判断依据；不要改答别的内容。适用的正式内容才按「合格」里写明的表格与图给出；照已有草稿整理时草稿没有给出某栏内容的，写明缺什么即可，也不用表格。

Expected: 「怎么用」出现「按总则用三列表格列出判断依据」；不再出现「判据不适用时用文字写明即可，不用表格」；「不要为表格而表格」在这段不再出现，其他段落与流程说明一字未改。

- [ ] **Step 3: 核对没有残留与越界改动**

Run: `git diff -- C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md`

Expected: 差异只在「怎么用」第一个入口的这一段，其余未动；`grep -n "判据不适用时用文字写明即可" C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md` 无输出。

### Task 3: 改 `high-level-design-template.md`

**Files:**
- Modify: `plugin/skills/high-level-design/references/high-level-design-template.md`

**Interfaces:**
- Consumes: Task 1 的三列表格口径；Spec「已定的做法」的模板一节。
- Produces: 模板开头的栏目例外说明、不适用层结论文档的引导句与骨架代码块都按新口径；十个栏目标题、栏目表格骨架与示例行不变。

- [ ] **Step 1: 读 Spec 模板一节与现网模板第 3 行、文末模板说明**

Read `plugin/skills/high-level-design/references/high-level-design-template.md` 的第 1–10 行与第 110–140 行。

Expected: 第 3 行含「没有适用内容（本层不适用或草稿没有给出该栏内容）时，写明不适用及理由或缺什么即可，不用套表格」；文末「模板说明」含两个表（当前现状、适用性）与「高层层职责 | 判断 | 依据」表头。

- [ ] **Step 2: 改第 3 行说明**

把整行换成 Spec 的改后文字：

> 每个内容栏目有适用内容时，正文以表格给出；没有适用内容（判据不适用）时，用三列表格写明不适用与依据（列为项、判断、依据，「项」写判据条名，「判断」写「不适用」，「依据」写理由）；草稿没有给出该栏内容的，写明缺什么即可，不用表格；「数据流」栏的每个跨组件场景按下面的骨架配时序图；示例行是占位，换成实际内容时一并换掉；十个栏目标题与顺序不动。

Expected: 第 3 行出现三列表格说明与「草稿没有给出该栏内容的，写明缺什么即可，不用表格」；不含「本层不适用」与「写明不适用及理由或缺什么即可，不用套表格」。

- [ ] **Step 3: 改文末「模板说明」引导句**

把：

> 本层不适用时，正文只写「本层不适用」与依据，不套上面九个栏目。现状与依据按实际内容给两个骨架：现状表、高层层职责判定表；没有结构关系时不画图。

换成：

> 本层不适用时，正文只写「本层不适用」与依据，不套上面九个栏目，不设「当前现状」一节。适用性用三列表格逐项列出场景数据流、通信协议、持久化、事务边界四项，列为项、判断、依据，「判断」列写「不适用」，「依据」列写理由；没有结构关系时不画图。

Expected: 引导句含「不设「当前现状」一节」与「列为项、判断、依据」；不再提「现状表」或「高层层职责判定表」。

- [ ] **Step 4: 改「模板说明」的骨架代码块**

把骨架代码块整段换成 Spec 的改后骨架：

```text
# 高层设计

Status: <状态>

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 场景数据流 | 不适用 | <依据> |
| 通信协议 | 不适用 | <依据> |
| 持久化 | 不适用 | <依据> |
| 事务边界 | 不适用 | <依据> |
```

Expected: 骨架只剩一个 `## 适用性` 小标题与一张三列表；不再有 `## 当前现状` 行、`| 项 | 现状 |` 表或 `<判断>` 占位；四行依次是场景数据流、通信协议、持久化、事务边界。

- [ ] **Step 5: 核对模板没有越界改动**

Run: `git diff -- C:/Study/shared-skills/plugin/skills/high-level-design/references/high-level-design-template.md`

Expected: 差异只在第 3 行、文末「模板说明」的引导句与骨架代码块；十个 `##` 栏目标题、各栏目标格骨架与示例行保持不变；`grep -n "当前现状\|高层层职责判定表\|现状表" C:/Study/shared-skills/plugin/skills/high-level-design/references/high-level-design-template.md` 无输出。

### Task 4: 全量核对与交付

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`（仅在两处版本号不一致或需要抬版本时）
- Modify: `.claude-plugin/marketplace.json`（同上）

**Interfaces:**
- Consumes: Task 1–3 改过的三份文件。
- Produces: 三份文件口径一致、非 BMP 检查通过、版本号两处一致、`checks/verify.sh` 全过。

- [ ] **Step 1: 串起三份文件的口径核对**

用 `grep -n "项、判断、依据\|判断.*不适用\|写「无」\|用文字写明即可"` 逐份核对 `SKILL.md`、`criteria.md`、`high-level-design-template.md`。

Expected: 三份文件都写明三列 `项`、`判断`、`依据` 与判断列写「不适用」；`写「无」` 与「判据不适用……用文字写明即可」在三份里都没有残留；`草稿没有给出` 仍写「写明缺什么即可」且不要求表格。

- [ ] **Step 2: 扫非 BMP 字符**

Run: `python -I -c "import pathlib,sys; bad=[]; [bad.append((str(p),i+1)) for p in [pathlib.Path(r'C:/Study/shared-skills/plugin/skills/high-level-design/SKILL.md'), pathlib.Path(r'C:/Study/shared-skills/plugin/skills/high-level-design/references/criteria.md'), pathlib.Path(r'C:/Study/shared-skills/plugin/skills/high-level-design/references/high-level-design-template.md')] for i,l in enumerate(p.read_text(encoding='utf-8').splitlines()) if any(ord(c)>0xFFFF for c in l)]; print(bad)"`

Expected: 输出 `[]`。

- [ ] **Step 3: 版本号两处核对**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`

Expected: 两处都是 `1.45.5`（与当前工作区一致）；如不一致，按 Spec 改为同一个抬后的号。

- [ ] **Step 4: 跑仓库全量检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`

Expected: 全部保留模块通过，退出码 0。

- [ ] **Step 5: 停在这里，不提交**

核对 `git diff --stat` 只包含 Spec 规定的三份技能文件（以及版本号两处如发生改动）；提交与推送等用户发话。

Expected: 工作区只多出这三处文件的改动；不触碰 `evals/high-level-design/` 与 `sample-high-level-design.md`。

---

## 自检记录

- Spec 覆盖：Spec「已定的做法」的三个文件各有一个 Task（Task 1–3）；「目标」1–4 由 Task 1–3 的改后文字落实；「留给实施者的」由 Task 4 核对；非目标与约束在 Global Constraints 和 Review Focus 里。
- 步骤粒度：每步一个动作，改一段或核对一条命令；改后文字照抄 Spec，不让实施者自行拟写。
- 名称一致：三列固定为 `项`、`判断`、`依据`；判断列固定写「不适用」；四项职责名固定为场景数据流、通信协议、持久化、事务边界。
- Review Focus：五条分别落到 Task 2 步骤 3、Task 1 步骤 4、Task 1 步骤 3、Task 3 步骤 2、Task 3 步骤 4。
- 篇幅：计划只写执行者不能自行决定的改动文字、核对命令与预期；判据与模板的完整修订文字在 Spec，不重复抄。
