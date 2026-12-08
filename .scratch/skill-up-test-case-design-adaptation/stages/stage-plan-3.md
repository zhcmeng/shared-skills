# 阶段 3 实施计划：统一 test-case-design 的文档、模板和评测规格（v0.17.0）

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让 `/shared-skills:test-case-design` 的文档、模板与评测规格和 `skill-up v0.17.0`、仓库跑测规则完全一致：第七份从四块改三块，跑测纪律只在规则文件一处，三处版本锁定统一 `v0.17.0`。

**Architecture:** 先改检查器与它的测试样例（四块改三块，测试先行），再顺着检查器改文档模板、文档示例与 README 的复述；然后改规则文件两处、`usage-notes.md` 的版本行与来源体例、维护者文档，最后抬插件版本。本机 skill-up 先从 0.16.0 升到 0.17.0，后面才能跑九份配置的 `validate`。

**Tech Stack:** Markdown、Python（`check_docs.py` 与测试只改常量、注释与样例）、JSON。

**Spec:** [阶段 3 设计](stage-design-3.md)（2026-12-08 写，用户同日确认继续）。

## Global Constraints

- 目标版本是 `skill-up v0.17.0`（2026-12-08 发布）。原定 v0.16.0 作废。
- 本机 `~/.local/bin/skill-up.exe` 从 0.16.0 升到 0.17.0，用官方 GitHub Releases 的 Windows amd64 发布包并校验 sha256。
- 插件版本从 `1.41.3` 抬到 `1.41.4`（改了 `plugin/` 下的内容，抬最后那位）。
- 不改 `evals/` 下的存量产出：七份 `Implementation Specification.md`、六份 `Decision Basis.md`、`evals/translate-docs/eval.yaml` 的注释都不动。
- 不改评测配置的字段与值（`agent_home: temporary` 等已由 `1586858` 加好）。
- 不改 `SKILL.md` 的职责边界，不改 `plugin/rules/skill-up-run-pass-criteria.md` 的 `paths:` 与其它段落（只补设计列的两处）。
- `usage-notes.md` 正文不留上游源码路径、不写「未实跑」；文件名与行号记进 `docs/maintainers/test-case-design.md` 的 3.3 核验索引（那里照旧写「未实跑」）。
- 本技能只用 `none` runtime，不走 docker 与 OpenSandbox；适用范围只写在 `usage-notes.md` 开头一处。
- 不实跑模型评测。阶段 4 只跑 `validate`、测试与检查。
- **本次不提交**：改动留在工作区，提交由用户决定。
- 正文不用 emoji 这类非 BMP 字符（仓库规则）。
- 每个任务结束跑 `bash tests/run.sh test-case-design`，输出末尾要是「全部通过」（Task 1 除外，它只跑 `--version` 与 `validate`）。

## Review Focus

这七条是设计隐含、而任务自带的测试查不到或查不全的，实施时按各任务里标的那一步盯住：

1. **`check_docs.py` 里的「四块」不是都要改**：第 108、1513、1520 行说的是测试用例规格说明的四块（覆盖项、测试用例、对应表、覆盖率自检），不能动；只有第七份的「四块」改「三块」。
2. **模板 421-425 行与示例 1.3 整节删掉后，`runs/` 不能跟着消失**：`test_example.py` 的 `check_runs_dir_ignored` 要求模板第十节与示例第七节都含 `runs/`。模板靠第十节那张目录树里的 `runs/` 那一行，示例靠 1.2 新加的报告小节。
3. **「跑一遍」有合理用法**：完成判据只清零「跑测遍数语境」（`--iteration 3`、「同一批默认跑一遍」「每批至少跑两遍」「三遍，……一起跑」），「跑一遍脚本就有结论」「跑一遍落成对照」这类脚本语境不动。模板与示例里「默默丢掉」「过半数」没有合理用法，一刀切清零。
4. **`usage-notes.md` 的句末实测标注不能当版本号改**：`（2026-xx-xx 实测，skill-up vX.Y.Z）` 是那一条自己的实测记录。只改「源码 `internal/…go`，未实跑」与「CHANGELOG，未实跑」这两类。
5. **README 是复述**：模板 410 行「跑几次」的措辞改了以后，README 第 49 行里同一件事的说法要跟着改，否则两处不一致。
6. **规则文件第 40 行引 `credentials.md` 的反向引用保留**；新增的指针只写「装了本插件的人，规则同步在 `~/.claude/rules/skill-up-run-pass-criteria.md`」，不写本仓库的 `plugin/rules/` 路径（使用者机器上没有）。
7. **Task 1 的 `validate` 若踩中新校验**：停下，把报错原文贴给用户，不擅自改评测配置（07 号票：配置的字段与值不动）。九份配置在 0.16.0 时代全部通过，正常应全过。

---

### Task 1: 本机 skill-up 升到 0.17.0

**Files:**
- 环境：`C:/Users/GameZ/.local/bin/skill-up.exe`（覆盖前先备份）
- 临时目录：`C:/Study/shared-skills/.tmp/skill-up-0.17.0/`
- 无仓库文件改动

**Interfaces:**
- Consumes: 无
- Produces: `skill-up --version` 输出 `0.17.0`；Task 13 的九份 `validate` 靠它。

- [ ] **Step 1: 建临时目录并取 release 资产清单**

```bash
mkdir -p C:/Study/shared-skills/.tmp/skill-up-0.17.0
curl -sL -o C:/Study/shared-skills/.tmp/skill-up-0.17.0/release.json \
  https://api.github.com/repos/alibaba/skill-up/releases/tags/v0.17.0
grep -o '"tag_name": *"[^"]*"' C:/Study/shared-skills/.tmp/skill-up-0.17.0/release.json | head -1
```

Expected: `"tag_name": "v0.17.0"`。若接口不通或标签不存在，停下报告，不换别的来源。

- [ ] **Step 2: 列出资产，找出 Windows amd64 包与校验文件**

```bash
grep -o '"browser_download_url": *"[^"]*"' C:/Study/shared-skills/.tmp/skill-up-0.17.0/release.json
```

Expected: 至少一项文件名含 `windows` 与 `amd64`（或 `x86_64`），另有一份 checksums 文件（名字含 `checksum`、`sha256` 或 `.sha256`）。找不到 Windows 资产时停下报告。

- [ ] **Step 3: 下载资产与校验文件**

把上一步的两条 URL 分别下载到 `.tmp/skill-up-0.17.0/`，文件名保持 release 上的名字。目录里只放这次下载的东西。

- [ ] **Step 4: 校验 sha256**

```bash
cd C:/Study/shared-skills/.tmp/skill-up-0.17.0 && sha256sum -c <checksums 文件名> --ignore-missing
```

Expected: 下载的 Windows 包一行是 `OK`。不匹配就停下，不要安装。

- [ ] **Step 5: 解压并安装**

按扩展名解压到 `.tmp/skill-up-0.17.0/extract/`（`.zip` 用 `unzip`，`.tar.gz` 用 `tar -xzf`）。先备份旧版：

```bash
mv C:/Users/GameZ/.local/bin/skill-up.exe C:/Users/GameZ/.local/bin/skill-up-0.16.0.exe.bak
cp C:/Study/shared-skills/.tmp/skill-up-0.17.0/extract/skill-up.exe C:/Users/GameZ/.local/bin/skill-up.exe
```

Expected: `skill-up.exe` 就位，旧版留在旁边的 `.bak`。

- [ ] **Step 6: 确认版本**

```bash
C:/Users/GameZ/.local/bin/skill-up.exe --version
```

Expected: `skill-up version 0.17.0`。

- [ ] **Step 7: 九份配置逐份 validate**

```bash
for f in C:/Study/shared-skills/evals/*/eval*.yaml; do
  echo "── $f"; C:/Users/GameZ/.local/bin/skill-up.exe validate "$f" || echo "FAILED: $f"
done
```

Expected: 九份全部通过，没有 `FAILED:`。有失败就停下，把报错原文贴给用户，不擅自改配置。

---

### Task 2: 测试样例改三块（RED）

**Files:**
- Modify: `tests/test-case-design/test_check_docs.py`
- Modify: `tests/test-case-design/test_check_landing.py`

**Interfaces:**
- Consumes: 无
- Produces: 两个测试文件的第七份样例都是三块；`check_docs.py` 仍认四块时，`test_check_docs.py` 必须报错（RED 证据）。

- [ ] **Step 1: 改 `test_check_docs.py` 的 `IMPL_TEXT`**

删掉这两节：

```markdown
### 1.3 怎么跑、报告落在哪

```bash
skill-up run eval.yaml
```

```

`### 1.4 成品落点` 改成 `### 1.3 成品落点`。

- [ ] **Step 2: 改 `IMPL_TWO_TEXT`**

删掉第二套的「2.3 怎么跑、报告落在哪」整节（含围栏里的 `other run`），`### 2.4 成品落点` 改成 `### 2.3 成品落点`。

- [ ] **Step 3: 改 `IMPL_CASES` 里依赖旧结构的用例**

逐条改成下面这样（保持用例的意图不变）：

```python
    ("方案节里缺一块",
     (IMPL, "### 1.2 说明", "### 1.2 收尾"), (), {IMPL: IMPL_TEXT}, 1,
     "缺这几块：说明"),
```

```python
    ("方案节里三块次序倒过来：说明排到了编号落到哪前头",
     [(IMPL, "### 1.1 通用稿的编号落到哪", "### 1.1 说明"),
      (IMPL, "### 1.2 说明", "### 1.2 通用稿的编号落到哪")],
     (), {IMPL: IMPL_TEXT}, 1, "次序不对"),
```

「第二套方案的节里没给对账表」那条：锚点从旧的 `skill-up run eval.yaml\n```\n` 改到 1.3 成品落点表之后，插入的第二套改成三块、但 2.1 不写表：

```python
    ("第二套方案的节里没给对账表——表按方案各一张",
     (IMPL, "| `tests/demo/test_demo.py` |",
      "| `tests/demo/test_demo.py` |\n\n## 二、方案：other\n\n### 2.1 通用稿的编号落到哪\n\n"
      "### 2.2 说明\n\n另跑一套。\n\n### 2.3 成品落点\n\n还没落成。"),
     (), {IMPL: IMPL_TEXT}, 1, "没有「通用稿的编号落到哪」那张表"),
```

「成品落点插到了说明前头」那条改成两节互换：

```python
    ("成品落点插到了说明前头",
     (IMPL, "### 1.2 说明\n\n跑一次，工作区由框架自己建。\n\n### 1.3 成品落点",
      "### 1.2 成品落点\n\n| 成品 |\n|:---|\n"
      "| `tests/demo/test_demo.py` |\n\n### 1.3 说明"),
     (), {IMPL: IMPL_TEXT}, 1, "次序不对"),
```

其余提到 `1.4` 的用例（「方案节末尾没写成品落点」「成品落点缺了只报一条」「块写成四级标题」）把 `1.4` 改 `1.3`；「块写成四级标题」那条里的 `#### 1.5 收尾` 改 `#### 1.4 收尾`。

- [ ] **Step 4: 改注释里的块数**

`test_check_docs.py` 里描述第七份样例的注释：「第一套四块齐全」→「第一套三块齐全」；「四块按标题里的词算次序」→「三块按标题里的词算次序」；「三块只按标题里的词认」（旧次序用例上的注释）→「块只按标题里的词认」。不要动第 457 行「用例那份按模板分四块写」——那是测试用例规格说明的四块。

- [ ] **Step 5: 改 `test_check_landing.py` 的两份样例**

`IMPL_TEXT` 里删「### 1.3 怎么跑、报告落在哪」整节（含 `skill-up run eval.yaml` 围栏），`### 1.4 成品落点` 改 `### 1.3 成品落点`。

`check_two_sections_merged` 的 `two` 样例里删「### 2.3 怎么跑、报告落在哪」整节，`### 2.4 成品落点` 改 `### 2.3 成品落点`。

- [ ] **Step 6: 跑测试确认 RED**

Run: `bash tests/run.sh test-case-design`

Expected: **不通过**。`test_check_docs.py` 报「缺这几块：怎么跑」或「次序不对」——这正是「检查器还认四块、样例已经三块」的证据。记下实际报错，Task 3 结束时要它消失。

---

### Task 3: `check_docs.py` 改三块（GREEN）

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/check_docs.py`

**Interfaces:**
- Consumes: Task 2 改好的测试样例
- Produces: `check_docs.IMPL_BLOCKS == ("编号落到哪", "说明", "成品落点")`；Task 4、5、6 的文档改动按这个常量接受检查。

- [ ] **Step 1: 改 `IMPL_BLOCKS`**

```python
IMPL_BLOCKS = ("编号落到哪", "说明", "成品落点")
```

- [ ] **Step 2: 改第 159-162 行注释**

锚点是「第七份的骨架……节里四块……块按标题里的词认」。改成三块，例子换成「1.2 说明」：

```python
# 第七份的骨架，照 references/文档模板.md 第十节：开头一句导语；每个方案一节，节里
# 三块，按下面的先后排——「通用稿的编号落到哪」的对账表、说明、成品落点。最后那一块
# 落成之后才填得全，排在末尾，补写的人翻到文末就找着地方。
# 块按标题里的词认，不认死标题全文——「1.2 说明」这种写法要收得进来。
```

- [ ] **Step 3: 改第 23 行注释**

「每个方案节里四块齐不齐与次序对不对」→「每个方案节里三块齐不齐与次序对不对」。

- [ ] **Step 4: 改 `check_impl` 的 docstring 与报错文案**

- 1419 行：`"""实施方案规格说明（第七份，按需产出）：骨架、四块、编号对账、出处。` → `骨架、三块、编号对账、出处`。
- 1452 行：`"%s 里四块的次序不对` → `"%s 里三块的次序不对`。
- 1458 行注释与 1459、1461 行的 `"%s 里四块都在，次序也对"` → `三块都在`。注意 1459 与 1461 是同一句，改的时候两处一起。
- 第 108、1513、1520 行的「四块」不动（那是测试用例规格说明）。

- [ ] **Step 5: 改 `--rules` 输出的那一行**

1613 行：「每节四块，按这个先后排」→「每节三块，按这个先后排」。

- [ ] **Step 6: 跑测试确认 GREEN**

Run: `bash tests/run.sh test-case-design`

Expected: 全部通过。Task 2 记录的 RED 报错不再出现；帮助文案检查（从 `IMPL_BLOCKS` 动态取）自动只查三块。

`test_example.py` 不在这份计划的改动文件里：它的 `check_impl_contract` 从 `IMPL_BLOCKS` 动态取块名，逻辑自动跟上；其中两处「四块」只是测试名与注释（第 527 行附近），不改——设计产物清单没列它。

---

### Task 4: 文档模板第十节改三块

**Files:**
- Modify: `plugin/skills/test-case-design/references/文档模板.md`

**Interfaces:**
- Consumes: Task 3 的 `IMPL_BLOCKS`
- Produces: 模板第十节只描述三块；`test_example.py` 的 `check_impl_contract` 自动按三块核对。

- [ ] **Step 1: 改结构总表（第 323 行）**

锚点是表格里「| 方案节的四块 |」那一行。改成三块，删掉「怎么跑、报告落在哪」，并删掉「『说明』里别写带『怎么跑』的小标题」那半句：

```markdown
| 方案节的三块 | 「通用稿的编号落到哪」「说明」「成品落点」——三块的标题里各含这几个词，**按这个先后排**。次序对不上报错：脚本按每个词第一次出现的小标题算 |
```

- [ ] **Step 2: 改成品落点那一块的开头（第 366 行）**

`### 1.4 成品落点` → `### 1.3 成品落点`；「**排在『怎么跑、报告落在哪』后面**：前三块是设计阶段写的」→「前两块是设计阶段写的」（删掉「排在……后面」那半句）。

- [ ] **Step 3: 改「每个方案一节」的块次序说明（第 404 行）**

改成：

```markdown
标题写「<节号>、方案：<方案名>」。节里三块，按「编号落到哪」→「说明」→「成品落点」这个先后排，标题里各含这几个词——脚本按每个词第一次出现的小标题算次序，顺序不对就报错。三块各带一个小节号（`### 1.1`、`### 1.2`、`### 1.3`）：成品配置里引第七份的地方（`见 1.2 第 4 小节第 3 条` 这种）照小节号指，重编一轮就得一份份跟着改，`check_landing.py` 查这一条。围栏里的内容不算小标题。
```

删掉原文最后那句「在『说明』里起一个带『怎么跑』的小标题……」的陷阱说明。

- [ ] **Step 4: 改「说明」条目里的「跑几次」（第 410 行）**

原文「跑几次，每次跑哪几条规程、为什么这么分」改成：

```markdown
- 这一批分几条命令、每条命令跑哪几条规程、为什么这么分
```

- [ ] **Step 5: 在「说明」条目里补两条**

在「说明」那个条目列表里（以「跑不了原样的那几条」收尾的那个列表）末尾补两条，措辞用原来 423、425 行的内容：

```markdown
- **报告出哪几种格式**：人看的是哪一种、机器读的是哪一种，以及让它们出来的那一处配在哪儿。不写明，跑完只落默认的那一种；事后要另一种，得另跑一条命令补，补出来的与当场跑出来的混在一个目录里，读的人分不清哪份是哪份
- **跑过之后结论记在哪**：这一批哪几条没过、为什么、下一轮改什么，落在这一套方案自己的报告里，产出那几份文档不回收它们。写这一条不是把跑测收进本技能——跑与改是另一件事（边界见 `SKILL.md` 开头那段），这里只说结论落在哪，省得跑完一轮结论只留在会话里，下一次没人找得到
```

- [ ] **Step 6: 删掉「怎么跑、报告落在哪」整段（第 421-425 行）**

从「**怎么跑、报告落在哪**——命令行（路径写全）……」删到「……跑完一轮结论只留在会话里，下一次没人找得到。」。Step 5 已经把其中报告格式与结论落点两条并进「说明」。

注意保留第 419 行「**这一块里不贴配置。**」那一段——它不是「怎么跑」段的开头。

- [ ] **Step 7: 把「跑 3 遍」整段换成指针（第 427 行）**

锚点是「**同一批默认跑 3 遍，3 遍都 100% 通过才算通过。**」整段。换成：

```markdown
**跑法与通过口径按仓库跑测规则执行。**装了本插件的人，规则同步在 `~/.claude/rules/skill-up-run-pass-criteria.md`，碰到评测配置与结果文件时自动加载；这一份不抄跑法。判据的通过口径仍要在「说明」里写清：这一批取的是哪一种（全做到才算过，还是做够几条就算过）。
```

- [ ] **Step 8: 跑测试**

Run: `bash tests/run.sh test-case-design`

Expected: 全部通过。`check_impl_contract` 只要求三块；`check_runs_dir_ignored` 仍找得到 `runs/`（第十节目录树里那一行）；`check_impl_gap_section` 不受影响。

---

### Task 5: 文档示例第七节改三块

**Files:**
- Modify: `plugin/skills/test-case-design/references/文档示例.md`

**Interfaces:**
- Consumes: Task 4 定下的三块写法
- Produces: 示例第七节是三块结构；`check_example` 拆七份喂 `check_docs.py` 零错零提示；第七节仍含 `runs/`。

- [ ] **Step 1: 改 1.1 表 DATA-4 行**

锚点是 `| DATA-4 | cases/tp02-03-TC-4-correct_code_rejected_while_locked.yaml 的 environment.setup_steps |`。改成：

```markdown
| DATA-4 | `evals/login/eval.yaml` 的 `environment.setup_steps` | 跑完复位那一步：把连续失败次数清零、清掉锁定状态；配在批次层，三条用例每条都跟着做一遍 |
```

- [ ] **Step 2: 改 1.2 第 1 小节「跑几次」**

把「一次。两条规程里只有 TP-2 落成评测用例——……」改成只讲本批命令的表述：本批命令只有一条，跑 TP-2 那三条用例；TP-1 的判据落在页面提示与沙箱登记上，归可跑测试那一边，不在这份配置里。不要出现「跑几遍」。

- [ ] **Step 3: 改 1.2 第 4 小节**

「不显式写就是按条计分、过半数就算过」→「不显式写就是按条计分、取默认阈值 0.7」。

- [ ] **Step 4: 改 1.2 第 5 小节**

「配到一条用例那一层不会报错，是默默丢掉的」→「配到一条用例那一层加载期直接失败，报 `yaml: unmarshal errors:` 加 `line N: field <字段> not found in type config.CaseConfig`」。

在 ENV-3 夹具那段代价之后补 DATA-4 的代价：

```markdown
`DATA-4` 的复位动作也是这么配的：配在批次层，三条用例每条都各做一遍——虽然真正需要复位的只有 `TC-4` 后面那一处。
```

- [ ] **Step 5: 在 1.2 末尾新增一小节「8. 报告与结论记在哪」**

把原 1.3 里报告格式与结论落点两句挪进来，保留 `runs/` 字样：

```markdown
**8. 报告与结论记在哪**

报告出两种格式：配置里 `report.formats` 列的是 `json` 与 `html`。`json` 给机器读——每条判据过没过、每一步花了多久都在里面；`html` 给人看，一轮跑完直接翻它。这一栏不列 `html` 就不出 HTML，事后要补得拿 `report` 子命令从 `result.json` 另生成一份。

报告落在 `evals/login/runs/<这批的时间戳>/` 下，`iteration-N/` 由 skill-up 自己追加。跑过之后的结论不写回产出那几份文档：哪几条没过、为什么、下一轮改什么，记在这一批报告里的 `result.json` 与那份 HTML 里。报告不进 git——项目 `.gitignore` 里那条 `evals/*/runs/` 把整个 `runs/` 盖住了。
```

- [ ] **Step 6: 删原 1.3 整节，成品落点改号**

删掉「#### 1.3 怎么跑、报告落在哪」整节（从时间戳命令那段到「不进 git」那段；Step 5 已经保留报告格式与结论落点）。`#### 1.4 成品落点` 改成 `#### 1.3 成品落点`。

- [ ] **Step 7: 跑测试**

Run: `bash tests/run.sh test-case-design`

Expected: 全部通过。`check_example` 零错零提示；`check_runs_dir_ignored` 在第七节找得到 `runs/`；第七节没有 yaml 围栏。

---

### Task 6: README 同步三块与指针

**Files:**
- Modify: `plugin/skills/test-case-design/README.md`

**Interfaces:**
- Consumes: Task 4、5 定下的模板与示例写法
- Produces: README 第 49 行不再复述四块与跑 3 遍。

- [ ] **Step 1: 改第 49 行**

`Implementation Specification.md` 那一行里，三处要改：

1. 结构描述：去掉「怎么跑、报告落在哪」；「说明」那一块里「跑几次」改成「这一批分几条命令、每条跑哪几条规程」，并补「报告出哪几种格式、结论记在哪」。
2. 删掉「同一批默认跑 3 遍且 3 遍都 100% 通过才算通过（判据按条计分，过线比例写 `1.0`）」。
3. 换成指针：跑法与通过口径按 `skill-up-run-pass-criteria.md` 执行；装了本插件的人在 `~/.claude/rules/` 下，碰到评测配置与结果文件时自动加载。

末一块「成品落点」的描述保留。

- [ ] **Step 2: 读一遍整行确认没有跑测遍数语境**

Run: `grep -n "跑 3 遍\|三遍\|百分百\|100% 通过" C:/Study/shared-skills/plugin/skills/test-case-design/README.md`

Expected: 没有输出（README 里别处也没有跑测遍数语境）。

- [ ] **Step 3: 跑测试**

Run: `bash tests/run.sh test-case-design`

Expected: 全部通过。

---

### Task 7: 规则文件补两处

**Files:**
- Modify: `plugin/rules/skill-up-run-pass-criteria.md`

**Interfaces:**
- Consumes: 06 号票核实过的 result.json 结构
- Produces: 第 27 行判据明细指向 `grading.assertion_results`；第 22 行附近有同一批多回的分辨方法。

- [ ] **Step 1: 改第 27 行的判据明细字段名**

锚点是「FAIL 照实记下哪条用例、哪条判据没过（判据级明细在那一条的 `judge_results` 里）」。改成：

```markdown
FAIL 照实记下哪条用例、哪条判据没过（判据级明细在那一条的 `grading.assertion_results` 里；一条用例配了多个判官时，每个判官的独立结果在 `judge_results[].result.assertion_results`）。
```

- [ ] **Step 2: 第 22 行补时间戳取法与多回分辨**

第 22 行锚点是「`--output-dir` 一律传仓库内的相对路径 `evals/<技能名>/runs/<这一批的时间戳>`」。在 `<这一批的时间戳>` 后面补取法括注：

```markdown
（取法照本机来：PowerShell 上是 `Get-Date -Format "yyyy-MM-dd-HHmm"`，bash 上是 `date +%Y-%m-%d-%H%M`）
```

在「报告就落在那个目录的 `iteration-N/` 下」那句之后、`evals/*/runs/` 那句之前补一句：

```markdown
同一批里跑了好几回时，`result.json` 的 `start_time` 与 `requested_configuration` 记着这一回跑的是哪份配置，每条用例的目录名带着规程号与用例号。
```

- [ ] **Step 3: 跑测试并读一遍改动**

Run: `bash tests/run.sh test-case-design`，再 `git -C C:/Study/shared-skills diff -- plugin/rules/skill-up-run-pass-criteria.md`

Expected: 测试全部通过；diff 只有这两处，`paths:` 与其它段落一字不动。

---

### Task 8: `usage-notes.md` 版本行与 runtime 边界

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`

**Interfaces:**
- Consumes: 09 号票的 runtime 边界决定
- Produces: 版本行是 `v0.17.0`；开头有适用范围；第 40、57 行的 docker/OpenSandbox 引导删掉或标「本技能不用」。

- [ ] **Step 1: 改版本行**

第 5 行 `**对着的版本：skill-up v0.16.0（2026-11-17）**` → `**对着的版本：skill-up v0.17.0（2026-12-08）**`。

- [ ] **Step 2: 第 11 行后补适用范围**

在第 11 行「**本技能目前只支持 Claude Code……**」之后另起一段：

```markdown
**本技能只用 `none` runtime**：命令在宿主机上跑，不走 docker，也不走 OpenSandbox 沙箱；写第七份时不要往这两档配。下文提到这两档的条目只是 skill-up 的能力记录。
```

- [ ] **Step 3: 第 57 行补「本技能不用」**

`opensandbox runtime` 那条末尾补：「（本技能不用，只用 `none`）」。

- [ ] **Step 4: 删第 40 行末尾的尾巴**

删掉「`docker` 与 `opensandbox` 两档没验证，要保险仍可走用例配置的 `context.files` 逐条写，不指夹具目录」。改完这一条结尾是「（2026-12-06 实测，skill-up v0.16.0）。」。

- [ ] **Step 5: 跑测试**

Run: `bash tests/run.sh test-case-design`

Expected: 全部通过。`USAGE_FACTS` 那八条记号不在这几处，不受影响。

---

### Task 9: `usage-notes.md` 来源标注改体例

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`

**Interfaces:**
- Consumes: 08 号票的新体例
- Produces: 正文零 `internal/` 源码路径、零「未实跑」；源码类标注是「（vX.Y.Z 源码分析）」或与官方文档/CHANGELOG 的混合写法。

- [ ] **Step 1: 改第 7 行与第 9 行的来源说明**

第 7 行「或源码分析的版本与文件名」→「或源码分析的版本」。

第 9 行「当前支持版本的源码分析（写文件名，不写行号）」→「当前支持版本的源码分析（只标版本，不写文件名与行号）」。

- [ ] **Step 2: 逐处改写 13 处带「未实跑」的标注**

改法分三类：

- 纯源码标注（`v0.16.0 源码 internal/…go`、`internal/…go` 两个文件）→「（vX.Y.Z 源码分析）」。涉及第 45、77、85、86、89、95、113 行。
- 混合标注保留非源码部分：第 79 行「0.17.0 CHANGELOG 与源码 `internal/…go`，未实跑」→「0.17.0 CHANGELOG 与源码分析」；第 84 行「v0.16.0 官方 `judge-types.md` 加源码 `internal/…go`，未实跑」→「v0.16.0 官方文档加源码分析」；第 94 行保留前半的实测部分，把「是 v0.16.0 源码 `internal/judge/agent_judge.go`，未实跑」→「是 v0.16.0 源码分析」。
- 只标 CHANGELOG 的（第 91、92、93 行）：「（0.17.0 CHANGELOG，未实跑）」→「（0.17.0 CHANGELOG）」。

改完正文里不再出现 `internal/` 与「未实跑」。

- [ ] **Step 3: 跑测试并核句末实测标注**

Run: `bash tests/run.sh test-case-design`，再：

```bash
grep -n "internal/\|未实跑" C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md
```

Expected: 测试全部通过；grep 没有输出。

- [ ] **Step 4: 用 `git diff` 核实测记录没被误改**

Run: `git -C C:/Study/shared-skills diff -- plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`

Expected: diff 里只有第 5、7、9、40、57 行附近与 13 处标注的改动。其它条目的「（YYYY-MM-DD 实测，skill-up vX.Y.Z）」一字不动。

---

### Task 10: `usage-notes.md` 补 v0.17.0 条目

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`

**Interfaces:**
- Consumes: Task 9 改完的来源体例（新条目只标版本与「源码分析」）
- Produces: 第五节有设计列出的六条 v0.17.0 条目，第二节有 `workspace_diff` 一条。

- [ ] **Step 1: 第二节补 `workspace_diff` 排除框架 prompt 文件**

在第二节「工作区」里「工作区不是 git 仓库时，`workspace_diff` 会被静默省掉」那条之后补一条：

```markdown
- **判官看到的 `workspace_diff` 排除框架自己写进去的 prompt 文件**（引擎用文件投递提示时）。同目录的其它文件照旧可见。判「工作区里没有多余文件」时，不用把这一个文件算进去。（0.17.0 起，源码分析）
```

- [ ] **Step 2: 第五节补六条**

按设计文档第 3 节 usage-notes 那一段列的六条要点写，每条句末标「（0.17.0 起）」与来源（CHANGELOG 或「源码分析」，不写文件名）：

1. 路径与取值校验（case `id` 的安全路径片段、`cases.files` 的相对路径限制、`cases.parallelism` 1–256、`mcp.servers` 的空名与重名、`--include-case-name` 的非法 glob）。
2. `rule_based` 规则校验（一个规则项一个 matcher、matcher 空值被拒）。
3. 阈值与重试（`.nan` 不能作 `pass_threshold`、`retry_on` 拼错被拒）。
4. `repo_fixture` 必须是目录（指向文件报错；目录符号链接会复制内容）。
5. mocked MCP 可返回失败调用（`is_error: true`）与 `judge.metrics`（只支持本地脚本判官）。
6. `skill-up validate --skill <目录>`（frontmatter、正文引用的路径、`--uncited`、`--strict`）。

每条一条 `- **……**`，插在第五节现有条目的合适位置（与内容相邻）。

- [ ] **Step 3: 跑测试与全文核对**

Run: `bash tests/run.sh test-case-design`，再：

```bash
grep -n "internal/\|未实跑" C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md
```

Expected: 测试全部通过；grep 没有输出；第五节六条各带版本与来源。

---

### Task 11: 维护者文档

**Files:**
- Modify: `docs/maintainers/test-case-design.md`

**Interfaces:**
- Consumes: Task 9、10 的 usage-notes 改动
- Produces: 3.1 与第 42 行的体例示例是新写法；3.3 核验索引含 0.17.0 六条的源码类条目（文件名与行号，标「未实跑」）。

- [ ] **Step 1: 改第 42 行的来源说明**

「当前支持版本的源码分析（正文写文件名，行号记在 3.3 的核验索引里）」→「当前支持版本的源码分析（正文只标版本，文件名与行号记在 3.3 的核验索引里）」。

- [ ] **Step 2: 改 3.1 的体例示例**

锚点是「**源码分析出来的条目标版本与文件名**，体例：`（v0.16.0 源码 internal/judge/agent_judge_file.go，未实跑）`。行号不写正文，记在 3.3 的核验索引里。」。改成：

```markdown
- **源码分析出来的条目只标版本**，体例：`（v0.16.0 源码分析）`。文件名与行号不写正文，记在 3.3 的核验索引里；核验状态照旧写「未实跑」。
```

- [ ] **Step 3: 3.3 核验索引补 0.17.0 六条**

在表格末尾追加六行，文件名与行号用设计中已列的位置（`.tmp/research/skill-up-version-diff/versions/v0.17.0/` 源码副本核对）：

```markdown
| v0.17.0 的路径与取值校验 | v0.17.0 源码 `internal/config/…` 的校验函数（未实跑） | 2026-12-08（v0.17.0） |
| `rule_based` 一个规则项只能一个 matcher | v0.17.0 源码 `internal/judge/rule_based.go`（未实跑） | 2026-12-08（v0.17.0） |
| 阈值与重试的校验 | v0.17.0 源码 `internal/config/schema.go`（未实跑） | 2026-12-08（v0.17.0） |
| `repo_fixture` 必须是目录 | v0.17.0 源码 `internal/evaluator/fixtures.go`（未实跑） | 2026-12-08（v0.17.0） |
| mocked MCP 的 `is_error` 与 `judge.metrics` | v0.17.0 源码 `internal/mcp/mock_server.go`、`internal/judge/`（未实跑） | 2026-12-08（v0.17.0） |
| `skill-up validate --skill` | v0.17.0 源码 `internal/cli/validate.go`（未实跑） | 2026-12-08（v0.17.0） |
```

行号按源码副本里的实际位置补齐；补不出的写函数名。这一份不随插件发出，可以写文件名。

- [ ] **Step 4: 读一遍改动**

Run: `git -C C:/Study/shared-skills diff -- docs/maintainers/test-case-design.md`

Expected: 只有第 42 行、3.1 与 3.3 三处；3.2、3.4 与其它节不动。

---

### Task 12: 插件版本 1.41.4

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`（第 4 行）
- Modify: `.claude-plugin/marketplace.json`（第 9 行）

**Interfaces:**
- Consumes: Task 3 到 Task 11 的 `plugin/` 下改动（确实变了才抬）
- Produces: 两处版本号都是 `1.41.4`。

- [ ] **Step 1: 改 `plugin.json`**

`  "version": "1.41.3",` → `  "version": "1.41.4",`。

- [ ] **Step 2: 改 `marketplace.json`**

`      "version": "1.41.3",` → `      "version": "1.41.4",`。

- [ ] **Step 3: 核两处一致**

Run: `grep -n '"version"' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`

Expected: 两行都是 `"version": "1.41.4"`。

---

### Task 13: 全量验收

**Files:**
- 无改动；只跑验证。
- 收尾改 `plan.md` 阶段 3 一节，加「（2026-12-08 已执行）」。

**Interfaces:**
- Consumes: Task 1 到 Task 12 的全部改动
- Produces: 阶段 3 的完成判据全部成立。

- [ ] **Step 1: 确认版本**

Run: `C:/Users/GameZ/.local/bin/skill-up.exe --version`

Expected: `skill-up version 0.17.0`。

- [ ] **Step 2: 跑技能测试**

Run: `bash tests/run.sh test-case-design`

Expected: 全部通过。

- [ ] **Step 3: 跑仓库检查**

Run: `bash checks/verify.sh test-case-design`

Expected: 全部通过。它会跑 `tests/test-case-design/test_*.py` 与九份 `evals/*/eval*.yaml` 的 `skill-up validate`。

- [ ] **Step 4: 核三处版本锁定**

```bash
grep -n "对着的版本" C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md
grep -n "锁定版本" C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/README.md
grep -n "VENDOR_PIN" C:/Study/shared-skills/tests/test-case-design/test_example.py
```

Expected: `usage-notes.md` 第 5 行是 `v0.17.0（2026-12-08）`，`README.md` 第 13 行是 `v0.17.0`，`test_example.py` 是 `VENDOR_PIN = "v0.17.0"`。

- [ ] **Step 5: 核跑测遍数语境清零**

Run: `grep -n "iteration 3\|默认跑一遍\|至少跑两遍\|一起跑" C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md C:/Study/shared-skills/plugin/skills/test-case-design/README.md`

Expected: 没有输出（脚本语境的「跑一遍」不在这些模式里）。

- [ ] **Step 6: 核模板与示例的零出现词**

Run: `grep -n "默默丢掉\|过半数" C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md`

Expected: 没有输出。

- [ ] **Step 7: 核 usage-notes 的边界**

Run: `grep -n "internal/\|未实跑\|两档没验证" C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`

Expected: 没有输出。

- [ ] **Step 8: 扫非 BMP 字符**

Run: `grep -nP '[^\x00-\x{FFFF}]' C:/Study/shared-skills/plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md C:/Study/shared-skills/docs/maintainers/test-case-design.md C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md`

Expected: 没有输出。

- [ ] **Step 9: 更新 `plan.md` 阶段 3 一节**

在阶段 3 的完成判据后加「（2026-12-08 已执行）」，与阶段 1、2 的写法一致。

- [ ] **Step 10: 报告完成状态**

向用户报告：Task 1 的版本号与九份 validate 结果、改动的文件清单、测试与检查结果、三条完成判据的核对结果。**不要提交**——提交由用户决定。
