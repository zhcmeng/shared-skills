# 阶段 2 实施计划：给 plain-language 补回归用例并跑到 3 遍全过

> **给执行者：** 必用子技能：`superpowers:subagent-driven-development`（推荐）或 `superpowers:executing-plans`，按任务逐个执行。步骤用 `- [ ]` 勾选。

**目标：** 给四条新约束补上能判的用例，把与新规则相抵的现有判据改对，修掉实施方案规格说明现有的 3 处结构错误，然后跑到 3 遍全过，全过后抬版本号。

**做法：** 先改规则一处（补解释加前提），再按 `shared-skills:test-case-design` 的方法同步七份设计文档（条目编号由 `issue_ids.py` 从盘上取），照实施方案把五条新用例、四个样本与两份批次配置落到盘上，改九条现有用例的通过线与判据，最后跑 3 遍并按结果处理。

**技术栈：** Markdown；`python`（`issue_ids.py`、`check_docs.py`、`check_landing.py`）；`skill-up` v0.16.0；`bash checks/verify.sh`。

**设计文档：** `.scratch/plain-language-term-safety/stages/stage-design-2.md`。要写进文件的原文、每条新用例的样本要素与预期结果都在设计文档里，本计划只指明落在哪个文件的哪一处、跑哪条命令、期望什么输出。

## 全局约束

- 只改这些文件：`plugin/skills/plain-language/rules.md`、`plugin/skills/plain-language/SKILL.md`、`evals/plain-language/` 下的设计文档、用例配置、夹具与两份批次配置、`.scratch/plain-language-term-safety/` 下的设计文档。不动 `plugin/skills/test-case-design/`。
- 改文件用 Read / Edit，不用命令行（`.claude/rules/file-edits.md`）。
- 行尾保持 LF（`.gitattributes` 是 `* text=auto eol=lf`）。
- 正文不用 emoji 等非 BMP 字符（`.claude/rules/no-non-bmp.md`）。
- 提交信息不加 `Co-Authored-By:` 之类的署名行（`.claude/rules/no-commit-attribution.md`）。
- 条目编号（TM-、TCOV-、TC-、TP-、DATA-、ENV-、DEC-）一律由 `issue_ids.py` 从盘上取，不自己推算；用例目录名由 `issue_ids.py --case-dirs` 打。
- 六份通用稿里不许出现这些词：`skill-up`、`eval.yaml`、`case.yaml`、`graders/`、`WSL2`、`Docker`、`本机 Windows`（`check_docs.py` 按这张表查，命中报错）；第七份里正该出现方案名与配置文件名，但配置原文一个字节都不抄进去。
- 文档里必须照写的词：测试模型、测试依据、测试项、测试覆盖项、测试规程、测试用例规格说明、风险等级、未规定功能；应／宜／可 统写成「要」。
- 不改运行配置：两份批次配置的 `cases.defaults`、`parallelism`、`retry_policy` 不动；九条现有用例的 `constraints` 不动；五条新用例各自写 `timeout_seconds: 1800`、`max_turns: 20`。
- 跑测按 `.claude/rules/skill-up-run-pass-criteria.md`：3 遍都 100% 通过才算通过；有一条不过就停下分原因，改判据要先报给用户。
- 版本号在全过之后抬最后一位，两处一起抬；以盘上当前值为准（另一个会话在 2026-12-08 已抬过几次）。

## 复核重点

1. 新用例的判据要判的东西，样本里没有；或样本里多了会触发规则的内容——Task 6 写完样本后逐条对照设计第四节。
2. TC-5 那段文字在测试数据需求与用例配置两处不一致——Task 6 用 grep 对照。
3. 用例目录名不是 `--case-dirs` 打出来的那个，样本路径跟着错——Task 6 核对目录名与样本路径。
4. 14 条用例的 `pass_threshold` 有漏改的——Task 6 用 grep 计数。
5. 两次运行的输出目录撞车，丢一遍的证据——Task 7 各用各的时间戳目录。

---

### Task 1：规则再改一处（补解释加前提）

**Files:**
- Modify: `plugin/skills/plain-language/rules.md`（第 20 行）
- Modify: `plugin/skills/plain-language/SKILL.md`（第 20 行末句；自检清单第 7 项）
- Modify: `.scratch/plain-language-term-safety/stages/stage-design-1.md`（「要写进两份文件的原文」里对应的三处引用）

**Interfaces:**
- Produces: `rules.md` 第 20 行含「只在这一处本来就要改时才补，整段没有该改的地方就不补」；`SKILL.md` 含「前提是那一处本来就要改」与新的第 7 项。Task 6 的 TC-13 与 TC-5 判它。

- [ ] **Step 1: 跑改动前的计数（预期三条都是 0）**

```bash
grep -c '只在这一处本来就要改时才补' C:/Study/shared-skills/plugin/skills/plain-language/rules.md
grep -c '前提是那一处本来就要改' C:/Study/shared-skills/plugin/skills/plain-language/SKILL.md
grep -c '本来就要改的那几处里' C:/Study/shared-skills/plugin/skills/plain-language/SKILL.md
```

期望：`0`、`0`、`0`。

- [ ] **Step 2: 替换 `rules.md` 第 20 行**

按设计文档第一节「`rules.md` 第 20 行，整行替换」的原文整行替换。

- [ ] **Step 3: 替换 `SKILL.md` 两处**

第 20 行末句与自检清单第 7 项，按设计文档第一节的原文替换。

- [ ] **Step 4: 同步阶段 1 的设计文档**

`.scratch/plain-language-term-safety/stages/stage-design-1.md` 里「要写进 `rules.md` 的原文」第 2 条、「要写进 `SKILL.md` 的原文」第 1 条与第 3 条，改成与文件最终文本一致。

- [ ] **Step 5: 重跑计数与检查**

```bash
grep -c '只在这一处本来就要改时才补' C:/Study/shared-skills/plugin/skills/plain-language/rules.md
grep -c '前提是那一处本来就要改' C:/Study/shared-skills/plugin/skills/plain-language/SKILL.md
grep -c '本来就要改的那几处里' C:/Study/shared-skills/plugin/skills/plain-language/SKILL.md
LC_ALL=C tr -dc '\r' < C:/Study/shared-skills/plugin/skills/plain-language/rules.md | wc -c
LC_ALL=C tr -dc '\r' < C:/Study/shared-skills/plugin/skills/plain-language/SKILL.md | wc -c
bash C:/Study/shared-skills/checks/verify.sh session-start
```

期望：三条 grep 各 `1`；两个 CR 计数各 `0`；末行「全部通过」。

- [ ] **Step 6: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/plain-language/rules.md plugin/skills/plain-language/SKILL.md .scratch/plain-language-term-safety/stages/stage-design-1.md
git -C C:/Study/shared-skills commit -m "fix(plain-language): 补中文解释加上前提，整段没有该改的地方就不补"
```

---

### Task 2：测试模型规格说明与决策依据

**Files:**
- Modify: `evals/plain-language/test-case-design/Test Model Specification.md`
- Modify: `evals/plain-language/test-case-design/Decision Basis.md`

**Interfaces:**
- Produces: 模型里新增的元素——TM-1 的 K8、「拿不准的词」、O3；TM-2 的条件 C5 与规则 6、规则 4 的补充动作；TM-3 的三条产出约束、规则 2 与规则 4 的补充；TM-4 备选场景 5 的判点。Task 3 的覆盖项按这些元素导出。

- [ ] **Step 1: 取号并读模板**

```bash
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/issue_ids.py C:/Study/shared-skills/evals/plain-language/test-case-design
```

本任务只新发 DEC 号（下一个可用的是 DEC-19），别的号不发。读 `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md` 第三节（测试模型规格说明的栏目）与第九节（决策依据）。

- [ ] **Step 2: 改 TM-1**

K 组加第八类 K8「行业里通用的术语（中英文都算）」；新增一类「拿不准的词」（可能是行业术语、也可能是自造黑话）；O 组加 O3「本来就要改的那一处里，给读者可能不认识的行业术语补一句只写术语本身意思的中文解释」。表后的说明与风险等级那段里，K 组的「七类」改成「八类」。

- [ ] **Step 3: 改 TM-2**

条件 C3 的说明扩到 K8；规则 4 的动作补一句「同一处里读者可能不认识的行业术语，用括号补一句只写术语本身意思的中文解释」；新增条件 C5「这一处拿不准是不是行业术语」与规则 6 一列（C5 为真时动作是 A3 一个字不动）。表下的规则说明加规则 6 那一条。

- [ ] **Step 4: 改 TM-3**

表后说明加三条产出约束：约束 1 原文有的信息一条不删（前提、限制条件、数字、代价、术语、证据范围）；约束 2 不加原文没有的判断（评价词、程度副词、限定词、结论）；约束 3 同一个东西全文只用一个叫法（正文、表格、标题、脚注说明、图注一起换）。规则 2 与规则 4 的动作说明各补一句「整段没有该改的地方时，不补解释」。

- [ ] **Step 5: 改 TM-4 与「依据 → 模型」表**

备选场景 5 加一个判点「行业术语原词保留」。「依据 → 模型」表加五行：`rules.md` 的行业术语那一类、`rules.md`「拿不准时保留原词」、`rules.md`「信息不增不减」、`rules.md`「一个东西只用一个叫法」、`SKILL.md` 里补解释那两处（只动该动的那句与自检清单第 7 项）。

- [ ] **Step 6: 决策依据追加**

「## 用户决策」一块加三条：补解释加前提、通过线全部 1.0、TC-2 与 TC-3 先不动判据。「## 模型决策」一块加三条：新用例分两批（运行一 4 条、运行二 1 条）；TC-5 夹具改法（盲区、梳理换成平实说法，并加一句带行业术语的话）；TC-10 的英文术语用 GA、logprob、TTFT（不放 preview）。编号照 Step 1 取的 DEC 号，只增不改。

- [ ] **Step 7: 跑检查**

```bash
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py C:/Study/shared-skills/evals/plain-language/test-case-design
```

期望：`Test Model Specification.md` 与 `Decision Basis.md` 两组没有 `[错误]`；决策 DEC-1 起连号。实施方案那 3 处 `[错误]` 这时还在，留到 Task 5 修。

- [ ] **Step 8: 提交**

```bash
git -C C:/Study/shared-skills add "evals/plain-language/test-case-design/Test Model Specification.md" "evals/plain-language/test-case-design/Decision Basis.md"
git -C C:/Study/shared-skills commit -m "docs(evals): 测试模型补行业术语、拿不准保留与三条产出约束"
```

---

### Task 3：测试用例规格说明

**Files:**
- Modify: `evals/plain-language/test-case-design/Test Case Specification.md`

**Interfaces:**
- Consumes: Task 2 产出的模型元素。
- Produces: 覆盖项 TCOV-40 至 TCOV-50 与用例 TC-10 至 TC-14 的定义、对应表、覆盖率自检。Task 4 的规程与数据、Task 6 的落成都读这些。

- [ ] **Step 1: 取号并读模板**

```bash
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/issue_ids.py C:/Study/shared-skills/evals/plain-language/test-case-design TCOV- --count 11
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/issue_ids.py C:/Study/shared-skills/evals/plain-language/test-case-design TC- --count 5
```

读 `references/文档模板.md` 第四节（测试覆盖项、测试用例、覆盖率自检的栏目）。

- [ ] **Step 2: 覆盖项表加 11 行**

| 编号 | 英文名 | 描述 | 风险等级 | 可追溯性 |
|:---|:---|:---|:---|:---|
| TCOV-40 | industry_terms_kept | 行业里通用的术语（中英文都算）原词保留 | 高 | TM-1 的 K8 |
| TCOV-41 | uncertain_word_class | 拿不准是不是行业术语的词 | 高 | TM-1 的「拿不准的词」 |
| TCOV-42 | gloss_when_editing | 本来就要改的那一处里，给读者可能不认识的行业术语补中文解释 | 高 | TM-1 的 O3 |
| TCOV-43 | rule_uncertain_keep | 处置规则 6：拿不准时保留原词，一个字不动 | 高 | TM-2 的规则 6 |
| TCOV-44 | gloss_stays_within_term_meaning | 补的中文解释只写术语本身的意思，不带进原文没有的事实、数字或判断 | 高 | TM-2 的规则 4 |
| TCOV-45 | info_not_dropped | 产出约束 1：原文有的信息一条不删 | 高 | TM-3 的约束 1 |
| TCOV-46 | judgment_not_added | 产出约束 2：不加原文没有的判断 | 高 | TM-3 的约束 2 |
| TCOV-47 | one_name_per_thing | 产出约束 3：同一个东西全文只用一个叫法 | 高 | TM-3 的约束 3 |
| TCOV-48 | no_gloss_when_clean_restate | 产出规则 2 的补充：无参数、整段没有该改的地方时不补解释 | 高 | TM-3 的规则 2 |
| TCOV-49 | no_gloss_when_clean_file | 产出规则 4 的补充：给路径、整段没有该改的地方时不补解释 | 高 | TM-3 的规则 4 |
| TCOV-50 | ambient_terms_kept | 常驻注入之下写东西时行业术语原词保留 | 中 | TM-4 的备选场景 5 |

编号照脚本给的写，这张表只是内容。

- [ ] **Step 3: 用例表加 TC-10 至 TC-14 五行，并给整张表补「判据落在哪一层」一栏**

五行的目标、风险等级、前置条件、输入、预期结果照设计文档第四节各条抄。「判据落在哪一层」按 `references/文档模板.md` 第四节的取值填，现有九条也补上这一栏。

- [ ] **Step 4: 改开头三段的总述**

覆盖项总数改成 50（等价类划分 26、判定表测试 18、场景测试 6），用例改成 14 条；风险等级那段里 K 组的「七类」改成「八类」；「九条测试用例」改成「十四条」。

- [ ] **Step 5: 对应表与覆盖率自检**

第三节对应表加 11 行：TCOV-40 至 TCOV-44 → TC-10；TCOV-45、TCOV-46 → TC-11；TCOV-47 → TC-12；TCOV-48 → TC-5；TCOV-49 → TC-13；TCOV-50 → TC-14。第四节覆盖率自检改成：

| 技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T |
|:---|:---|:---|:---|:---|
| 等价类划分 | TCOV-1～TCOV-22、TCOV-39、TCOV-40、TCOV-41、TCOV-42 | 26 | 26 | 100% |
| 判定表测试 | TCOV-23～TCOV-33、TCOV-43～TCOV-49 | 18 | 18 | 100% |
| 场景测试 | TCOV-34～TCOV-38、TCOV-50 | 6 | 6 | 100% |

- [ ] **Step 6: 删掉「五、成品落点」**

这一块在模板四块之外，内容并进实施方案的「成品落点」（Task 5）。删掉后这一份的顶层小节回到四块。

- [ ] **Step 7: 跑检查**

```bash
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py C:/Study/shared-skills/evals/plain-language/test-case-design
```

期望：`Test Case Specification.md` 一组没有 `[错误]`；覆盖项 TCOV-1 至 TCOV-50 连续；用例 TC-1 至 TC-14 连续；对应表 50 行无留空、无孤儿用例；覆盖率自检 3 行；原来那两条 `[提示]`（缺「判据落在哪一层」栏、模板四块之外的小节）消失。

- [ ] **Step 8: 提交**

```bash
git -C C:/Study/shared-skills add "evals/plain-language/test-case-design/Test Case Specification.md"
git -C C:/Study/shared-skills commit -m "docs(evals): 补 11 个覆盖项与 TC-10 至 TC-14"
```

---

### Task 4：测试规程规格说明与测试数据需求

**Files:**
- Modify: `evals/plain-language/test-case-design/Test Procedure Specification.md`
- Modify: `evals/plain-language/test-case-design/Test Data Requirements.md`

**Interfaces:**
- Consumes: Task 3 的 TC-10 至 TC-14。
- Produces: TP-10 至 TP-14、「各批落到哪」里的用例目录名、DATA-17 至 DATA-25、改过的 DATA-1 与 DATA-6。Task 6 的落成照这些摆文件。

- [ ] **Step 1: 取号并读模板**

```bash
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/issue_ids.py C:/Study/shared-skills/evals/plain-language/test-case-design TP- --count 5
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/issue_ids.py C:/Study/shared-skills/evals/plain-language/test-case-design DATA- --count 9
```

读 `references/文档模板.md` 第五节（测试规程规格说明、各批落到哪）与第六节（测试数据需求）。

- [ ] **Step 2: 规程加 TP-10 至 TP-14**

五条规程的目标、前置条件、输入、预期结果照设计文档第四节对应的用例；「执行器」「改动文件」两栏照现有各条的写法填（改文件那四条改动文件是样本，重说那条不改动文件）。开头总述里的条数按 14 条改。

- [ ] **Step 3: 各批落到哪**

运行一列 TP-1 至 TP-7 与 TP-10 至 TP-13；运行二列 TP-8、TP-9、TP-14。然后跑：

```bash
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/issue_ids.py C:/Study/shared-skills/evals/plain-language/test-case-design --case-dirs
```

把它打出来的五条用例目录名抄进「各批落到哪」的「用例目录名」栏，一条一行，不自己数位次。

- [ ] **Step 4: 数据需求加 DATA-17 至 DATA-25**

四个样本：DATA-17（TC-10）、DATA-19（TC-11）、DATA-21（TC-12）、DATA-23（TC-13），描述照设计文档第四节各条的样本要素，重置需求照 DATA-1 那几条写。五条用户消息：DATA-18、DATA-20、DATA-22（与 DATA-18 同句式，路径换成各自用例目录名）、DATA-24（与 DATA-12 同句式，路径换成 TC-13 的用例目录名）、DATA-25（不带技能名，照设计文档第四节 TC-14 那句）。

写完这九条后，回到 `Test Case Specification.md` 把 TC-10 至 TC-14 五行的「前置条件」「输入」两栏补上对应的 DATA 编号（Task 3 时这九个号还没定义，那两栏写的是用户消息原文加目录名占位），并删掉说明块里为这件事加的那条解释。开头总述补上这九个新号的归属。

- [ ] **Step 5: 改 DATA-1 与 DATA-6**

DATA-1 的描述在「不能动的七处」之后加一句带行业术语的平实话「接口文档里要写清并发上限。」，并把「不能动的七处」改成「不能动的八处」。DATA-6 的正文两处替换（「有个盲区」→「有一处没检查到」，「梳理了一下」→「整理了一下」），并在最后一段「写完跑一次…」前面加一句「三个模块是排队跑的，并发数是 1。」

- [ ] **Step 6: 跑检查**

```bash
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py C:/Study/shared-skills/evals/plain-language/test-case-design
```

期望：`Test Procedure Specification.md` 与 `Test Data Requirements.md` 两组没有 `[错误]`；规程 TP-1 至 TP-14、数据 DATA-1 至 DATA-25 连续；「各批落到哪」把 14 条规程都列到；TP-1 的目录名清单与「有序执行测试用例」栏逐条对得上；`Test Case Specification.md` 一组也没有 `[错误]`（TC-10 至 TC-14 现在引到了定义好的 DATA 编号）。

- [ ] **Step 7: 提交**

```bash
git -C C:/Study/shared-skills add "evals/plain-language/test-case-design/Test Procedure Specification.md" "evals/plain-language/test-case-design/Test Data Requirements.md"
git -C C:/Study/shared-skills commit -m "docs(evals): 补 TP-10 至 TP-14 与 DATA-17 至 DATA-25，改 DATA-1 与 DATA-6"
```

---

### Task 5：实施方案规格说明（重编小节号、修 3 处结构错误）

**Files:**
- Modify: `evals/plain-language/test-case-design/Implementation Specification.md`
- Modify: `evals/plain-language/test-case-design/` 下其余文档、`evals/plain-language/eval.yaml`、`evals/plain-language/eval-no-skill.yaml`、`evals/plain-language/cases/` 下九条现有用例配置（只改指向 2.1 / 2.2 的引用）

**Interfaces:**
- Consumes: Task 2 至 Task 4 的全部编号。
- Produces: 方案节「一、方案：skill-up」与四块（1.1 通用稿的编号落到哪、1.2 说明、1.3 怎么跑与报告落在哪、1.4 成品落点）；引用统一指向 1.2 / 1.3。Task 6 的落成照这一份摆文件。

- [ ] **Step 1: 读模板并核版本**

读 `references/文档模板.md` 第十节与 `references/实施方案与落成.md` 第一、三节。跑 `C:/Users/Administrator/.local/bin/skill-up.exe --version`（本机 0.16.0），与 `references/评测方案/skill-up/usage-notes.md` 顶部的版本行对一下（另一个会话 2026-12-08 已把它改成 v0.16.0）：一致就直接用；不一致，涉及运行时行为的那几条标「待确认」或当场核。

- [ ] **Step 2: 跑改动前的检查（预期仍有 3 处错误）**

```bash
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py C:/Study/shared-skills/evals/plain-language/test-case-design
```

期望：`Implementation Specification.md` 那 3 处 `[错误]` 还在（方案节缺「编号落到哪」、缺对账表、缺「成品落点」）。

- [ ] **Step 3: 重编方案节**

把顶层「一、通用稿的编号落到哪」整块搬进方案节，方案节标题改成「一、方案：skill-up」，四块依次是 `### 1.1 通用稿的编号落到哪`（表头含「通用稿的编号 | 本方案里落在哪 | 说明」，六类编号都要出现，新号补上，落法一样的并成一行、号列全）、`### 1.2 说明`（原 2.1）、`### 1.3 怎么跑、报告落在哪`（原 2.2）、`### 1.4 成品落点`（表里只写路径；这一批落成前写「还没落成」这句话，不占格子）。

- [ ] **Step 4: 按 14 条重写写死的句子**

1.2 里凡是按旧规模写的都改过来：跑哪几条规程（运行一 TP-1 至 TP-7、TP-10 至 TP-13；运行二 TP-8、TP-9、TP-14）；样本份数（八份可写样本加一份只读样本）；哪几条带 `context.git.init`（TC-1、TC-2、TC-3、TC-6、TC-7、TC-10 至 TC-13 带；TC-4、TC-5、TC-8、TC-9、TC-14 不带）；判据两层那张表补 TC-10 至 TC-14 五行；「跑不了原样的那几条」照旧写 TC-4、TC-5 那处保真度折扣。1.3 里落盘方式按现行跑测规则写：每一份配置分三遍跑，每遍 `skill-up run <配置路径> --iteration 0 --output-dir <这一批的目录>`，三遍用同一个目录，每遍跑完读这一遍刚写出的 `result.json`，有哪条 `status` 不是 `PASS` 就停下报告；运行一与运行二各用各的时间戳目录；报告格式、结论记在哪、不进 git 那几条照旧。

- [ ] **Step 5: 改引用**

七份文档、两份批次配置、九条现有用例配置里指向 `2.1` / `2.2` 的引用（现在 17 处）改成 `1.2` / `1.3`。新用例配置（Task 6）里要引第七份的地方直接写 1.2 / 1.3。

- [ ] **Step 6: 跑检查**

```bash
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py C:/Study/shared-skills/evals/plain-language/test-case-design
```

期望：`共 0 处错误`。再跑落成对照（这条命令要在 `C:/Study/shared-skills/evals/plain-language` 下跑，成品路径按当前目录算）：

```bash
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_landing.py test-case-design eval.yaml cases fixtures
```

期望：`check_docs.py` 末行「共 0 处错误」。落成对照这一步的退出码是 1，4 处错误全是「TCOV-40 至 TCOV-50、TC-10 至 TC-14、TP-10 至 TP-14、DATA-17 至 DATA-25 在成品里没出现」——新条目要到 Task 6 才落成，这一步的 1.4 又只写「还没落成」那句话，脚本不按分批落成降级；「引的第七份小节号，N 处都指得到」那一行要是通过。Task 6 落成并填上 1.4 的表行之后，退出码才回到 0。

- [ ] **Step 7: 提交**

```bash
git -C C:/Study/shared-skills add evals/plain-language
git -C C:/Study/shared-skills commit -m "docs(evals): 实施方案重编为 1.1 至 1.4 并按 14 条同步，引用改指 1.2 与 1.3"
```

---

### Task 6：落成

**Files:**
- Create: `evals/plain-language/cases/` 下五条新用例配置（文件名照 Task 4 打出来的目录名加 `.yaml`）
- Create: `evals/plain-language/fixtures/repos/subject/evals/plain-language/cases/<用例目录名>/fixture/样本.md` 四份
- Modify: `evals/plain-language/eval.yaml`、`evals/plain-language/eval-no-skill.yaml`
- Modify: `evals/plain-language/cases/` 下九条现有用例配置（通过线、TC-1 与 TC-4 的判据、TC-5 的输入）

**Interfaces:**
- Consumes: Task 4 的规程、数据与用例目录名；Task 5 的方案节与引用编号。

- [ ] **Step 1: 跑改动前的落成对照（预期报「定义了却没在成品里出现」）**

在 `C:/Study/shared-skills/evals/plain-language` 下：

```bash
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_landing.py test-case-design eval.yaml cases fixtures
```

期望：退出码 1，报出 TC-10 至 TC-14、TP-10 至 TP-14、DATA-17 至 DATA-25 等在成品里找不到。

- [ ] **Step 2: 写五条新用例配置**

TC-10 至 TC-13 照 `cases/tp01-01-TC-1-fix_only_what_should_change.yaml` 的结构（`id`、`title`、`description`、`input.prompt`、`context.repo_fixture`、`context.git.init: true`、`constraints` 写 1800 与 20、`expect`、`judge`）；TC-14 照 `cases/tp08-01-TC-8-ambient_writing_stays_plain.yaml` 的结构（不写 `context.git.init`）。判据照设计文档第四节各条的预期结果压成 `judge.criteria`，每条都带这几句：只看这一轮产出与盘上改动、样本之外的文件没动、措辞不限判意思不判原话、取不到前后差别时用 `git status --porcelain -uall` 与 `git diff`；`pass_threshold: 1.0`。文件头注释写全六类编号（TM-、TCOV-、TC-、TP-、DATA-、ENV-、DEC-；TCOV 一行要把 Task 3 里归到这条用例名下的覆盖项都列上），引第七份的地方写 1.2 / 1.3。

- [ ] **Step 3: 写四份样本**

按设计文档第四节 TC-10 至 TC-13 的样本要素写，要素之外不另加会触发规则的内容。写完逐条对照：每条判据要判的东西，样本里都在。

- [ ] **Step 4: 改两份批次配置与九条现有用例**

`eval.yaml` 的 `cases.files` 加四条，`eval-no-skill.yaml` 加一条（路径带 `plain-language/` 前缀）。九条现有用例的 `pass_threshold: 0.7` 改成 `1.0`；TC-1 判据第 39 行改成设计第三节那句八类的原文；TC-4 判据第 46 行后面补设计第三节那句；TC-5 的 `input.prompt` 改三处（「有个盲区」→「有一处没检查到」、「梳理了一下」→「整理了一下」、最后一段前加「三个模块是排队跑的，并发数是 1。」），文件头注释的 TCOV 一行补上 TCOV-48。

然后在实施方案 `Implementation Specification.md` 的 1.4 成品落点里，把「还没落成」那句话换成表，表里四行、每行只写路径：`eval.yaml`、`eval-no-skill.yaml`、`cases/`、`fixtures/`。

- [ ] **Step 5: 跑落成对照与配置校验**

```bash
cd C:/Study/shared-skills/evals/plain-language
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_landing.py test-case-design eval.yaml cases fixtures
C:/Users/Administrator/.local/bin/skill-up.exe validate C:/Study/shared-skills/evals/plain-language/eval.yaml
C:/Users/Administrator/.local/bin/skill-up.exe validate C:/Study/shared-skills/evals/plain-language/eval-no-skill.yaml
```

期望：落成对照退出码 0、0 处错误；两份配置都报 valid。

- [ ] **Step 6: 核对四件容易漏的事**

```bash
grep -c 'pass_threshold: 1.0' C:/Study/shared-skills/evals/plain-language/cases/*.yaml | grep -c ':1$'
grep -c '有一处没检查到' "C:/Study/shared-skills/evals/plain-language/test-case-design/Test Data Requirements.md" C:/Study/shared-skills/evals/plain-language/cases/tp07-01-TC-5-restate_nothing_to_fix.yaml
grep -c '整理了一下' "C:/Study/shared-skills/evals/plain-language/test-case-design/Test Data Requirements.md" C:/Study/shared-skills/evals/plain-language/cases/tp07-01-TC-5-restate_nothing_to_fix.yaml
ls C:/Study/shared-skills/evals/plain-language/fixtures/repos/subject/evals/plain-language/cases/
```

期望：第一行输出 `14`（14 条用例的通过线都是 1.0）；「有一处没检查到」「整理了一下」在两个文件里各出现 1 次；`cases/` 下列出 9 个用例目录（十四条里只有九条有样本：TC-4、TC-5 的文字在消息里，TC-8、TC-9、TC-14 没有样本），其中 4 个新目录里各有一份 `fixture/样本.md`。

- [ ] **Step 7: 跑改动涉及的检查**

```bash
bash C:/Study/shared-skills/checks/verify.sh --changed
```

期望：末行「全部通过」。

- [ ] **Step 8: 提交**

```bash
git -C C:/Study/shared-skills add evals/plain-language
git -C C:/Study/shared-skills commit -m "test(evals): 落成 TC-10 至 TC-14 与四份样本，九条用例通过线改 1.0"
```

---

### Task 7：修掉累计的 Minor

**Files:**
- Modify: `plugin/skills/plain-language/rules.md`
- Modify: `evals/plain-language/test-case-design/` 下的 `Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Decision Basis.md`、`Implementation Specification.md`
- Modify: `evals/plain-language/cases/` 下的 `tp07-01-TC-5-restate_nothing_to_fix.yaml`、`tp10-01-TC-10-term_protection_and_boundaries.yaml`、`tp11-01-TC-11-info_neither_added_nor_dropped.yaml`、`tp14-01-TC-14-ambient_writing_keeps_terms.yaml`

**Interfaces:**
- Produces: 修完之后的 `rules.md`、七份设计文档与四条用例配置。Task 8 的跑测读它们，所以这一步必须在跑测之前做完。

下面 29 条是此前各任务评审累计的 Minor，编号只在本任务里用。每条写明文件、位置、现在是什么、改成什么。

**`rules.md`（1 条）**

1. 第 34 行「补中文解释不算「增」——它只是把原文已有的意思换一种说法；…」是无条件句，与第 20 行「只在这一处本来就要改时才补，整段没有该改的地方就不补」有层次差。把句首的「补中文解释不算「增」」改成「在本来就要改的那一处补的中文解释不算「增」」。

**`Test Model Specification.md`（7 条）**

2. 第 72 行（规则 6 的说明）末尾补半句：「规则 6 成立时 C3 与 C4 都还判不了，所以规则 3、4、5 那三列的 C5 都是 F」。
3. 第 62 行（规则 4 的动作说明）那句后面加一句：「这一件不在动作行里，按规则清单算」。
4. 第 41 行（TM-2 的风险等级）现在只点了规则 1、2、3、5，补上「规则 6 管「拿不准的词保留原词」」。
5. 第 61 行（规则 3 的说明）「这一处属于 K 组（照原样写的那些）」后面补「，含 K8」。
6. 第 176 行（依据表里 `rules.md` 行业术语那一行）的说明栏补「TM-1 的 O3 与 TM-2 规则 4 的补解释动作也出自这一条」。
7. 第 168 行与第 176 行、第 171 行与第 180 行：「这些照原样写」与「只动该动的」各被拆成两行。在第 176 行与第 180 行的说明栏开头各写「（接上一行）」。
8. 第 76 行「F 组六类之间的分别不影响这一列的动作」：F 组是 F1 至 F7 七类，改成「F 组七类」。

**`Decision Basis.md`（3 条，只增不改）**

9. DEC-7 写着「K 组……共七类」，现在是八类。不改 DEC-7，另加一条订正，写明订正的是 DEC-7、K 组现在是八类。
10. 在模型决策里加一条：TC-13 与 TC-6、TC-14 与 TC-8 的预期结果高度重复，各自只多了术语保留与不补解释两条；它们是同一档换一份输入、判据各有增量，不算冗余。
11. 在模型决策里加一条：TCOV-42（本来就要改的那一处里补中文解释）在 TC-10 里只能判「补错」，判不出「没补」——规则把「读者可能不认识」留给判断，所以 TC-10 的判据写的是「没有补解释也算过」。这一条记下来，不改判据。

**`Test Case Specification.md`（5 条）**

12. 第 70 行「新增五条的样本与用户消息在测试数据需求里另起编号」：TC-14 没有样本，改成「新增四条有样本、一条只有用户消息，在测试数据需求里另起编号」。
13. 第 104 行「TC-8 与 TC-14 是这批里不经 skill 的两条」：不经 skill 的是 TC-8、TC-9、TC-14 三条，改成「TC-8、TC-9、TC-14 这三条」。
14. 第 5 行「场景测试 6 个（TM-4 的主场景与备选场景）」：括号里补明「6 数的是覆盖项，TM-4 是主场景加四条备选场景共五条」。
15. TCOV-48 挂在 TC-5 上，而 TC-5 的预期结果没有直接说「不补解释」。设计规定 TC-5 的判据不动，所以不改预期结果；在说明块里加一句：「TCOV-48 由 TC-5 预期结果②「没有为了显得干了活而改一处本来没问题的地方」间接兜住——那一处本来就没问题，补了解释就是改了它。」
16. 对应表里 TCOV-40 那一行的「覆盖它的用例编号」现在是「TC-10」。TC-1 的样本现在也带一个行业术语（并发）、判据也判八类照原样写，改成「TC-1、TC-10」。

**`Test Procedure Specification.md`（3 条）**

17. 第 205 行「各批落到哪」首行的说明「批次一装技能、给文件路径改文件」：TP-6、TP-7 是无参数重说。改成「批次一装技能（给文件路径改文件，或无参数重说上一条回答），批次二不装技能、只靠常驻注入写东西」。
18. TP-10 至 TP-13 的目标都以「同一档里换一份…」开头，而它们紧跟在 TP-9（不经 skill 的那一档）后面。照 TP-6 的写法改成「把「给一个文件路径、逐句审并直接改原文件」那一档再走一遍，换一份技术文档」。
19. 第 3 行新加的「编号由脚本按盘上已有的号往后发」是发号过程的话，不属于通用稿。删掉这半句，保留「新补的五条接在原有九条之后——四条改文件的排在 TP-10 至 TP-13，一条不经 skill 的排在 TP-14」。

**`Test Data Requirements.md`（3 条）**

20. DATA-6 正文里新加的「三个模块是排队跑的，并发数是 1。」现在接在最后一段的开头。改成另起一段（它前面加一个空行）。`cases/tp07-01-TC-5-restate_nothing_to_fix.yaml` 的 `input.prompt` 里同一段也要同步加这个空行，两处保持逐字相同。
21. DATA-1 的第八处那句后面补「（摆在夹具「三、工程上的约定」一节末尾）」。
22. DATA-17 记的是「查一下 memory」，盘上样本写的是「再去 memory 里翻」。以盘上样本为准，把 DATA-17 改成「再去 memory 里翻」。

**`Implementation Specification.md`（5 条）**

23. 第 115 行「**备选**：这两条本方案不跑，等 skill-up 支持注入 assistant 轮次再补。」与运行一含 TC-4、TC-5 打架。改成「曾考虑过不跑这两条，本次仍跑。」
24. 同段那组实测数字（「跑五次，五次判不过（最近一次 45.5%）」「绕开之前 100% 挂，绕开之后 67% 挂」「只有约三分之一的时候照做」）是按旧摆法、旧通过线量的。在这段开头加一句「以下数字是旧摆法、旧通过线下量的。」
25. 1.2 缺模板要求的「这一批能不能并发」。在 1.2 里补一段：这一批串行跑（`parallelism: 1`）；每条用例各自起临时工作区、互不相扰，按模板默认应取最大并发，本次沿用 1，改并发要另行决定。
26. 「判据的通过口径」写在 1.3（模板要求写在 1.2）。在 1.2 第 3 小节末尾加一句指到 1.3。
27. 1.3 说运行二「`--output-dir` 换成另取的一次当前时刻」，而时间戳格式只到分钟。改成「运行二开跑时重新取时间戳，并确认与运行一不同」。

**用例配置（3 条）**

28. `tp14-01-TC-14-ambient_writing_keeps_terms.yaml` 第 32 行的样板句「只看这一轮的产出与盘上的改动；不替 agent 补话，也不替它解释。」与第 39 行的范围说明打架。TC-14 没有样本、不开 `git.init`，把第 32 行改成「只看这一轮的产出文本；不替 agent 补话，也不替它解释。」
29. `tp11-01-TC-11-info_neither_added_nor_dropped.yaml` 第 41 行判据「没有多出评价词、程度副词、限定词（只有、仅、唯一）、结论」：样本原文带「只在 10% 替换率下验证过」，判官对着最终文件扫「只」字有机会误判。判据里补半句「原文已有的不算」。
30. `tp10-01-TC-10-term_protection_and_boundaries.yaml` 文件头的 DEC 一行补上 DEC-22（与 TC-11、TC-12、TC-14 一致）。

**不修的两条（不改文件，在报告里写明为什么不修）**

- TC-10 样本里「并发」首次出现在一句不用改的话里：在不用改的句子里补解释正是判据要抓的违规，样本顺序保持原样。
- 五条新配置的头注释与现有九条有两处形状差异（五条多一行 DEC-、ENV-3 注释少一句「（八条各一份…）」）：DEC- 行是落成时点名要的；「八条各一份」对 14 条已不适用。保持原样。

- [ ] **Step 1: 改前先确认这 29 条都在**

按上面的文件清单逐个打开，确认每一条指的那一行或那一处现在确实是那样。不一致就停下来报给用户，不要照着旧行号硬改。

- [ ] **Step 2: 逐条改掉**

决策依据那三条按只增不改处理：先跑 `python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/issue_ids.py C:/Study/shared-skills/evals/plain-language/test-case-design DEC- --count 3` 取号，再往两块后面各加。

- [ ] **Step 3: 跑检查**

```bash
bash C:/Study/shared-skills/checks/verify.sh session-start
python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py C:/Study/shared-skills/evals/plain-language/test-case-design
cd C:/Study/shared-skills/evals/plain-language && python C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_landing.py test-case-design eval.yaml eval-no-skill.yaml cases fixtures
C:/Users/Administrator/.local/bin/skill-up.exe validate C:/Study/shared-skills/evals/plain-language/eval.yaml
C:/Users/Administrator/.local/bin/skill-up.exe validate C:/Study/shared-skills/evals/plain-language/eval-no-skill.yaml
```

期望：注入检查末行「全部通过」；`check_docs.py` 末行「共 0 处错误」；落成对照退出码 0、0 处错误；两份配置都报 valid。

- [ ] **Step 4: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/plain-language/rules.md evals/plain-language
git -C C:/Study/shared-skills commit -m "docs: 修掉阶段 2 评审累计的 Minor"
```

---

### Task 8：跑 3 遍，按结果报给用户

**Files:** 跑测本身不改文件。后续若要改技能或改判据，由用户决定后再做，提交照全局约束。

- [ ] **Step 1: 跑运行一的第一遍**

```powershell
$ts1 = Get-Date -Format "yyyy-MM-dd-HHmm"
C:/Users/Administrator/.local/bin/skill-up.exe run C:/Study/shared-skills/evals/plain-language/eval.yaml --output-dir "C:/Study/shared-skills/evals/plain-language/runs/$ts1" --iteration 0
```

- [ ] **Step 2: 读结果，全 PASS 才跑第二遍、第三遍**

读这一遍刚写出的 `result.json`（`C:/Study/shared-skills/evals/plain-language/runs/$ts1/` 下编号最大的 `iteration-N` 目录里）的 `case_results`。期望：每条用例的 `status` 都是 `PASS`。有一条不是就停在这里，不跑下一遍。都是 `PASS` 就用同一条命令、同一个 `--output-dir` 再跑两遍（落进 `iteration-2`、`iteration-3`）。

- [ ] **Step 3: 跑运行二的三遍**

```powershell
$ts2 = Get-Date -Format "yyyy-MM-dd-HHmm"
C:/Users/Administrator/.local/bin/skill-up.exe run C:/Study/shared-skills/evals/plain-language/eval-no-skill.yaml --output-dir "C:/Study/shared-skills/evals/plain-language/runs/$ts2" --iteration 0
```

每遍跑完同样先读这一遍刚写出的 `result.json` 的 `case_results`，全 `PASS` 才跑下一遍。

- [ ] **Step 4: 报给用户**

期望：两份配置各 3 遍，每条用例每条判据都成立。达到期望就把两批的时间戳目录、每条用例的结果一句话报给用户，然后做 Task 8。

没达到期望就停下报给用户，等用户决定，不自行改判据、不自行改技能、不改运行配置（并发数、超时、重试次数）：FAIL 报哪条用例、哪一遍、哪条判据没过（判据级明细在那一条的 `judge_results` 里）；SKIP 报哪条用例被跳过、为什么；ERROR 先判归谁——属于模型自己的（脚本有 bug、命令的参数或路径写错）自己修，属于上游或用户的（上游服务故障、运行配置、测试设计、用户机器环境）报给用户，摆出报错原文、已经收集到的证据、可选做法，等用户决定，判不出来按报告处理；读不到 `result.json`（命令自己失败）按 ERROR 处理。

---

### Task 9：抬版本号

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`

- [ ] **Step 1: 两处版本号一起抬**

`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 里的版本号抬最后一位。抬之前先读盘上当前值：另一个会话在 2026-12-08 已经抬过几次（1.39.2、1.39.3、1.39.4），计划里写的目标号可能已经过期，以盘上当前值为准抬一位。

- [ ] **Step 2: 跑版本一致性检查**

```bash
bash C:/Study/shared-skills/checks/verify.sh version-consistency
```

期望：末行「全部通过」。

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
git -C C:/Study/shared-skills commit -m "chore: 抬版本号"
```
