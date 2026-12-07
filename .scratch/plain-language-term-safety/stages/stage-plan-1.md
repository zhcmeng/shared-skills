# 阶段 1 实施计划：修 plain-language 的误伤

> **给执行者：** 必用子技能：`superpowers:subagent-driven-development`（推荐）或 `superpowers:executing-plans`，按任务逐个执行。步骤用 `- [ ]` 勾选。

**目标：** 把四条新约束写进 `plugin/skills/plain-language/rules.md` 与 `SKILL.md`，并让 README 里对 `rules.md` 结构的描述跟上。

**做法：** 在 `rules.md` 现有五段结构上追加，不动那张表和「上游的词不跟着用」「引文」两段；`SKILL.md` 改三处。全部是文档改动，逐处用 Edit 替换。

**技术栈：** Markdown；`bash checks/verify.sh`；`skill-up`。

**设计文档：** `.scratch/plain-language-term-safety/stages/stage-design-1.md`。要写进两份文件的原文都在设计文档里，本计划只指明落在哪个文件的哪一处，不重复抄一遍——抄两份必然漂移。

## 全局约束

- 只改三个文件：`plugin/skills/plain-language/rules.md`、`plugin/skills/plain-language/SKILL.md`、`README.md`。不改 `evals/`（阶段 2 做）。
- 改文件用 Read / Edit，不用命令行（`.claude/rules/file-edits.md`）。
- 行尾保持 LF（`.gitattributes` 是 `* text=auto eol=lf`）。`rules.md` 混入 CR 时 `verify.sh` 只提示不算失败，但注入的字节数会对不上。
- `rules.md` 里这四个词一个都不能动，`checks/verify.d/10-session-start.sh` 靠它们判断注入没坏：`要怎么表述才能让读者明白`、`反例`、`照原样写`、`护城河`。
- 正文不用 emoji 等非 BMP 字符（`.claude/rules/no-non-bmp.md`）。
- 提交信息不加 `Co-Authored-By:` 之类的署名行（`.claude/rules/no-commit-attribution.md`）。
- 版本号这个阶段不抬（`.scratch/plain-language-term-safety/plan.md` 的「交付」一节）。

## 复核重点

1. 行尾被写成 CRLF（Windows 上用某些工具改文件会这样）——Task 1 第 8 步数 CR 个数，应为 0。
2. `10-session-start.sh` 依赖的四个词被顺手改掉——Task 1 第 7 步跑 `verify.sh session-start`，它会查这四个词。
3. `SKILL.md` 里「信息不增不减」残留两份（共用那行没删掉「重说」一节那行）——Task 2 第 5 步数出现次数，应为 1。
4. `SKILL.md` 引用的节名与 `rules.md` 实际节名对不上——Task 2 第 5 步两处 grep 对照。
5. 自检清单不是七项——Task 2 第 5 步数 `^[1-7]\. ` 开头的行数，应为 7。

---

### Task 1：改 `rules.md` 与 README

**Files:**
- Modify: `plugin/skills/plain-language/rules.md`（第 3 行；第 16–18 行「这些照原样写」一节；第 20 行「引文」那段前后）
- Modify: `README.md:160-163`

**Interfaces:**
- Consumes: 设计文档「要写进 `rules.md` 的原文」第 1–5 条的逐字文本。
- Produces: `rules.md` 里三个新小节的标题，文字必须是 `拿不准时保留原词`、`信息不增不减`、`一个东西只用一个叫法`。Task 2 的 `SKILL.md` 会引用「信息不增不减」这个标题。

- [ ] **Step 1: 把本次的地图、阶段设计与实施计划入库**

```bash
git -C C:/Study/shared-skills add .scratch/plain-language-term-safety
git -C C:/Study/shared-skills commit -m "docs(plain-language-term-safety): 地图、阶段 1 设计与实施计划入库"
```

期望：`git -C C:/Study/shared-skills log --oneline -1` 显示这条提交。

- [ ] **Step 2: 读 `plugin/skills/plain-language/rules.md` 全文**

确认第 3 行、第 16–18 行、第 20 行的现状与设计文档里写的原文一致；不一致就停下来报给用户，不要按设计文档里的旧文本硬改。

- [ ] **Step 3: 替换第 3 行（读者画像）**

按设计文档「要写进 `rules.md` 的原文」第 1 条，整行替换。

- [ ] **Step 4: 替换「这些照原样写」一节（第 16–18 行）**

按设计文档第 2 条，整节替换。新文本第二段里的「这一条优先于表里『换成按字面就懂的说法』那一行」必须保留——它是解决「不懂行话」与「保留术语」矛盾的那一句。

- [ ] **Step 5: 插入「拿不准时保留原词」一节**

位置在「这些照原样写」一节之后、「引文」那段之前。按设计文档第 3 条的文本插入。

- [ ] **Step 6: 在文件末尾追加两节**

在「引文」那段之后追加「信息不增不减」与「一个东西只用一个叫法」两节，按设计文档第 4、5 条的文本。

- [ ] **Step 7: 跑注入检查**

```bash
bash C:/Study/shared-skills/checks/verify.sh session-start
```

期望：末行是 `全部通过`。不是就停下来，把 `FAIL:` 那几行原样报给用户。

- [ ] **Step 8: 数 `rules.md` 里的 CR 个数**

```bash
LC_ALL=C tr -dc '\r' < C:/Study/shared-skills/plugin/skills/plain-language/rules.md | wc -c
```

期望：`0`。不是 0 就把文件行尾改回 LF 再重跑第 7 步。

- [ ] **Step 9: 改 README 第 160–163 行**

把这一处：

> 末尾列照原样写、不用动的那些；

替换成：

> 末尾列照原样写、不用动的那些，以及拿不准时保留原词、信息不增不减、一个东西只用一个叫法三条；

- [ ] **Step 10: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/plain-language/rules.md README.md
git -C C:/Study/shared-skills commit -m "fix(plain-language): 补行业术语保护与三条改写约束"
```

期望：`git -C C:/Study/shared-skills status --short` 里不再有这两个文件。

---

### Task 2：改 `SKILL.md`

**Files:**
- Modify: `plugin/skills/plain-language/SKILL.md`（第 20 行；第 36 行；「改文件（给路径）」一节末尾）

**Interfaces:**
- Consumes: Task 1 产出的 `rules.md` 小节标题「信息不增不减」。

- [ ] **Step 1: 读 `plugin/skills/plain-language/SKILL.md` 全文**

确认第 20 行、第 36 行、「改文件（给路径）」一节末尾的现状与设计文档里写的一致；不一致就停下来报给用户。

- [ ] **Step 2: 替换第 20 行并在其后加一行**

按设计文档「要写进 `SKILL.md` 的原文」第 1 条：整行替换「只动该动的」，紧跟其后加「信息不增不减」那一行。

- [ ] **Step 3: 删掉「重说（无参数）」一节里那一行**

第 2 步加了一行，这一行现在是第 37 行。按内容找，不要按行号找。删掉这一行，连同它前面的换行：

> 信息不增不减：不加原文没有的判断，不漏原文有的内容。

- [ ] **Step 4: 在「改文件（给路径）」一节末尾加自检清单**

按设计文档第 3 条的六项文本，追加在那一节的表格之后。

- [ ] **Step 5: 对三处结果做计数检查**

```bash
grep -c "信息不增不减" C:/Study/shared-skills/plugin/skills/plain-language/SKILL.md
grep -c '^\*\*拿不准时保留原词\*\*$\|^\*\*信息不增不减\*\*$\|^\*\*一个东西只用一个叫法\*\*$' C:/Study/shared-skills/plugin/skills/plain-language/rules.md
grep -c 'rules.md` 的「信息不增不减」那一节' C:/Study/shared-skills/plugin/skills/plain-language/SKILL.md
grep -c '^[1-7]\. ' C:/Study/shared-skills/plugin/skills/plain-language/SKILL.md
```

期望依次是：`1`、`3`、`1`、`7`。任何一条对不上就改到对上；改完重跑一遍这四条命令。

- [ ] **Step 6: 跑改动涉及的检查**

```bash
bash C:/Study/shared-skills/checks/verify.sh --changed
```

期望：末行是 `全部通过`。不是就停下来，把 `FAIL:` 那几行原样报给用户。

- [ ] **Step 7: 提交**

```bash
git -C C:/Study/shared-skills add plugin/skills/plain-language/SKILL.md
git -C C:/Study/shared-skills commit -m "fix(plain-language): 改文件模式共用信息不增不减并加自检清单"
```

期望：`git -C C:/Study/shared-skills status --short` 里不再有 `SKILL.md`。

---

### Task 3：跑一遍现有评测，看有没有回归

**Files:** 无文件改动。报告落在 `evals/plain-language/runs/<时间戳>/`，该目录被 `.gitignore` 盖住。

- [ ] **Step 1: 跑运行一与运行二，各 1 遍，共用一个时间戳**

放后台跑，跑完会通知。两条命令：

```powershell
$ts = Get-Date -Format "yyyy-MM-dd-HHmm"
C:/Users/Administrator/.local/bin/skill-up.exe run C:/Study/shared-skills/evals/plain-language/eval.yaml --output-dir "C:/Study/shared-skills/evals/plain-language/runs/$ts"
C:/Users/Administrator/.local/bin/skill-up.exe run C:/Study/shared-skills/evals/plain-language/eval-no-skill.yaml --output-dir "C:/Study/shared-skills/evals/plain-language/runs/$ts"
```

期望：终端给出每条用例一行汇总（运行一七条、运行二两条）。

- [ ] **Step 2: 看汇总行**

期望：每条用例都是 PASS。有一条不是 PASS 就停在这里，把哪条用例、哪条判据不过原样报给用户，不自行改判据、不自行改技能——这一遍只是回归信号，正式结论在阶段 2 跑 3 遍。

- [ ] **Step 3: 报告结果**

一句话告诉用户：几条用例、几条 PASS、有没有回归。不写文件、不提交。

---

## 复核后的修正（一次）

整体复核（独立复核者，差异范围 38a4e50..98c4566）给出 5 条 Important、8 条 Minor，没有 Critical。全部在一次修正里改完：

- `rules.md`「这些照原样写」第二段：优先句改成「优先于表里第一行」，并补上英文术语与表第二行的关系——已有通用中文叫法的英文词（context 之于上下文、memory 之于记忆）不算行业术语。〔I-1、M-1〕
- `rules.md`「拿不准时保留原词」：判断办法的收尾改成「再按上面那张表判该不该换——表里没列的那几类（按字面就懂的）不动」。〔M-2〕
- `rules.md`「信息不增不减」：判断的列举补上「限定词（只有、仅、唯一）」；补中文解释的例外加上边界「解释里只写术语本身的意思，不带进原文没有的事实、数字或判断」。〔I-2、I-3〕
- `rules.md`「一个东西只用一个叫法」：开头加一句「同一个东西在全文里只用一个叫法」。〔M-8〕
- `SKILL.md`：「只动该动的」补一句「给行业术语补的中文解释不算改这句话」；自检清单第 2 项补「限定词」，第 4 项改成「有没有动到『这些照原样写』那八类，或拿不准该不该换的词」，新增第 7 项问该补的中文解释补了没。清单由六项变七项，上面「复核重点」第 5 条与 Task 2 第 5 步的计数随之改成 `^[1-7]\. `、期望 7。〔I-2、I-4、M-3、M-4〕
- `README.md`：结构描述补上「引文」一节，并写明后两节在改写已有文字时才生效。〔M-5、M-6〕
- 设计文档：选型理由改正（两条现有判据与新规则相抵，阶段 2 必须改），「验收」补上已知风险，「要写进两份文件的原文」各条同步为最终文本。〔I-5〕
- 本计划：「复核重点」里 Task 1 的两个步号改正（第 7 步改成第 8 步、第 6 步改成第 7 步）。〔M-7〕

修正后重跑：计数检查、`bash checks/verify.sh --changed`，以及 Task 3 的评测（修正前的评测已停，结果作废）。
