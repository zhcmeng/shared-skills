# 实施子阶段 4-1 实施计划：语义判据文件重写

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `plugin/skills/test-case-design/references/review-criteria.md` 重写为纯语义判据文件：11 个固定二级标题（总则、8 个判据组、整体审查判据、复审判据与报告格式），8 组判据正文逐条采用 `issues/08-semantic-criteria-groups.md` 的已定稿最终稿并做引用规范化，写清固定报告块、`## 已核对条目`、`O.1` 与 `R.1-口径`。

**Architecture:** 只改一份文件。`总则` 落公共边界与报告契约；`判据组 1～8` 按 issue 08 第 4 节逐条搬入并补每组应审对象；`整体审查判据` 取 issue 08 第 5 节的 `O.1`；`复审判据与报告格式` 按 issue 08 第 6.2、6.3 节与 requirements 行 58 写。issue 08 里的票号、issue 内部节号、`模板 NNN 行` 等引用按设计第 3 节换成文件内自洽表述。

**Tech Stack:** Markdown 文档；不新增入库脚本；执行时用 Python 3 标准库做文本自查。

**Spec:** `C:/Study/shared-skills/.scratch/test-case-design-json-sources/stages/stage-design-4-1.md`

**执行前必读的定稿与位置（沿设计的引用链收集）：**

- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/issues/08-semantic-criteria-groups.md` 的 `Answer` 节：`1. 分组、编号与对账总框架（N=8 不变）`、`3.2 共享备料附件`、`3.3 各组专属备料附件`、`4. 纯语义判据最终稿（8 组判据节原文）`、`5. 整体审查子代理判据`、`6.2 复审触发与判据范围（R.1）`、`6.3` 第 7 点、`7. 生产端与相邻文件的配套结论`（判据正文唯一来源；只读取用，不改该文件）。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/requirements.md` 的 `范围内` 节：`机械检查范围` 各行、`审核模式`、`全量审核 N+1` 四行、`语义判据`、`备料`、`复审` 三行、`复审循环`、`复审报告` 两行、`待办清单与终检` 中 `DEC.step` 行；`改动项与改动边界` 节 `references/review-criteria.md` 行；`怎么算做完` 节 `语义审核体系` 行。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节与 `维度` 表（整份不适用）。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束` 节、`模块清单与职责` 节 `语义判据文件` 行、`依赖方向` 节 `语义判据文件` 行、`架构原则与跨阶段约束` 节 `语义判据文件按固定标题分节……` 行。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）。
- `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md` 的 `三、测试模型规格说明（Test Model Specification.json）` 至 `九、决策依据（Decision Basis.json）` 各节（引用规范化时按现有节名/字段名核对，不保留行号）。
- `C:/Study/shared-skills/plugin/skills/test-case-design/references/覆盖率与完成准则.md`、`技术选型与组合.md`、`技术/场景测试.md` 的对应口径（判据正文中的引用对象）。
- 现行待改文件：`C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md`（37 行，整份重写）。

## Global Constraints

- 只改 `C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md` 一份文件；不改阶段 3 文件（`文档模板.md`、`文档示例.md`、`流程.md`、`覆盖率与完成准则.md`、`技术选型与组合.md`、`技术/*.md`）、`SKILL.md`、`异常处理.md`、`scripts/`、`tests/`、`numbering.json`、`README.md`、版本号文件；不新建入库文件；不改 `issues/` 下任何文件。
- 判据正文以 `issues/08-semantic-criteria-groups.md` 第 4、5、6.2/6.3 节为唯一来源；不得自创、删改或漏掉已定稿语义、豁免、边界与跨组分工；不写 `5.3`、`8.3`（留空不复用）。
- 文件固定 11 个二级标题，逐字为：`## 总则`、`## 判据组 1：预期结果可判与判对地方`、`## 判据组 2：动作与夹具必要性`、`## 判据组 3：输入写法与指代`、`## 判据组 4：依据核对`、`## 判据组 5：模型忠实依据、不可行与风险选档相符`、`## 判据组 6：覆盖有效性`、`## 判据组 7：规程、执行器、层次、数据与环境合理性`、`## 判据组 8：DEC 自洽`、`## 整体审查判据`、`## 复审判据与报告格式`。不得多出任何 `##` 标题；复审报告四个小节名（`## 上轮不符合项复核` 等）写在正文里时必须是行内代码/行内文字，不做成文件里的二级标题。
- 组节首行写本组 `reconcile` 应审对象（组 1、2、4：全部 `TC-n`；组 3：全部 `TC-n` ∪ 全部 `TP-n`；组 5：全部 `TM-n` ∪ 全部 `TCOV-n`；组 6：全部 `TC-<n>|TCOV-<m>` 可行对键；组 7：全部 `TP-n` ∪ `TC-n` ∪ `DATA-n` ∪ `ENV-n`；组 8：全部 `DEC-n`）。
- 报告不符合块固定七行标签、固定顺序：`- 判据：`、`- 条目：`、`- 覆盖项：`、`- 字段：`、`- 问题与依据：`、`- 改法要点：`、`- 关联条目：`（标点全角冒号，可空栏冒号后留空）；`判据` 只写标准编号，不写条目名。`## 已核对条目` 每行一个完整对账键，不加列表符号/说明；组 6 用 `TC-<n>|TCOV-<m>`；整体审查不写 `## 已核对条目`。
- 引用规范化：不保留 `票 NN`、`Q16`、`B5`、`B20`、`模板 NNN 行`、`第 2 节`/`第 3.2 节` 等 issue 内部引用、`技术选型与组合.md:175` 行号；按设计第 3 节改成自洽表述与定稿文档节名/字段名。保留 brief 附件名（`g7-data-reset-pairs`、`g7-data-env-ref-diff`、`host_tps`、`direct_successors`、`baseline_diff`、订正链末端对照表、有档位三门模型选档对照表、全方案技术组合结构表、用户输入摘要等）与字段路径。
- 通篇正文中文；键名、字段名、枚举、命令、路径原样保留（放反引号内）；全文（含代码块）不得出现码点大于 U+FFFF 的字符与 U+FE0F、emoji、`被测对象`；具体环境名 `WSL2`/`Docker`/`本机 Windows` 只允许出现在「改法不得要求/建议写入这些词」的禁用词规则原文中；不引入模式名或设计手法名；不残旧覆盖率重算、结果段、`覆盖率自检`、`测试策略摘要`、`diff.txt`、`范围说明`。
- 不装新工具；不改仓库配置；不 push；不 `--amend`；提交不加 `Co-Authored-By` 等署名。沿用 3-2/3-3 对 pre-commit 钩子过期的既定裁定，本子阶段提交带 `--no-verify`（过期测试 `tests/test-case-design/test_example.py` 在阶段 5 重写前必然失败），并在报告中注明；不得用它绕过其它仓库规则。
- 不 `git add` 既有未跟踪目录与他会话改动：`.scratch/test-design-redesign/`、`.scratch/test-case-design-json-sources/stages/` 下的设计/计划文件（由主流程在计划确认后单独提交）、`.scratch/coding-workflow-recheck-scope/` 等；提交只用显式文件路径，不用 `git add -A`。
- 无需求缺口；发现设计/需求缺口停下报告，不自行补写。

## Review Focus

- 判据正文与 issue 08 定稿不一致、漏条或改坏边界：每组逐条对回 issue 08 第 4 节与设计 2.1～2.8；特别检查 `1.1` 预期结果可判、`1.2` 固定命中顺序、`2.2` 因果必要性、`4.2` 五前提、`5.2` `forbid` 真实性、`5.4` 三类选档情形、`5.5` 技术种数分情况、`6.1`/`6.2` 先后与跳过、`7.2` 三栏分工、`7.3` 复位与漏挂、`8.1` 三层与订正链、`8.2` alternatives。
- 引用规范化漏改或多删：票号/Q 号/B 号/`模板 NNN 行`/issue 节号/行号残留，或把规范内容一起删掉、误把 `文档模板.md` 节名写错；检查时逐项搜索设计第 3 节表中的模式。
- 阶段 5 解析契约被破坏：11 个 `##` 标题多一个或少一个、组节标题用错字面、报告七行标签缺失或用了半角冒号、`## 已核对条目` 格式写错、复审四段名被做成 `##` 标题。
- 编号与声明缺失：残留或重造 `5.3`/`8.3`；组 2 缺内嵌共用豁免段；组 8 缺 `step` 只由脚本查格式、语义组不审步骤号归属与单调性；组 6 缺 `TC-<n>|TCOV-<m>` 对键。
- 文本合规：非 BMP/U+FE0F/emoji、`被测对象`、旧覆盖率口径或新旧词混用；具体环境名是否只出现在禁用词规则原文中；是否引入新造模式名或设计手法名。

---

### Task 1: 重写 `review-criteria.md` 为纯语义判据文件

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md`
- Test: 无测试文件；用 Step 4 的 Python 自查命令

**Interfaces:**
- Consumes: 设计 `stage-design-4-1.md` 第 1～3、6 节；`issues/08-semantic-criteria-groups.md` 第 4、5、6.2、6.3 节；`requirements.md` 的 `语义判据`、`全量审核 N+1`、`复审`、`复审报告` 行。
- Produces: 重写后的 `review-criteria.md`（11 个固定二级标题；8 组判据含每组应审对象；`O.1`；`R.1-口径` 与四段报告格式；固定报告块与 `## 已核对条目` 约定）；后续阶段 5 按此文件标题与标签解析，本任务不再改其它文件。

- [ ] **Step 1: 读定稿与现行文件**

  Read：
  - `C:/Study/shared-skills/.scratch/test-case-design-json-sources/issues/08-semantic-criteria-groups.md` 的 `1. 分组、编号与对账总框架`、`4. 纯语义判据最终稿`、`5. 整体审查子代理判据`、`6.2 复审触发与判据范围（R.1）`、`6.3` 第 7 点；
  - `C:/Study/shared-skills/.scratch/test-case-design-json-sources/stages/stage-design-4-1.md` 第 1～3 节；
  - `C:/Study/shared-skills/.scratch/test-case-design-json-sources/requirements.md` 第 49～58 行；
  - 现行 `C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md`（了解旧文与待删内容）；
  - 需要核对规范引用时按 `文档模板.md` 对应小节名查。

- [ ] **Step 2: 写重写后的 `review-criteria.md`**

  用 Write 整份重写。文件结构按下列顺序：

  1. 首行 `# test-case-design 语义审核判据`，下一句写本文件用途（不写判据）。
  2. `## 总则`：按设计 1.2 节写六段；其中第 6 段必须给出下面这份逐字可照抄的固定块标签模板（冒号全角，可空栏冒号后留空）：
     ```text
     - 判据：<标准编号>
     - 条目：<完整条目编号>
     - 覆盖项：<TCOV-n，可留空>
     - 字段：<字段名或路径，可留空>
     - 问题与依据：<事实与依据>
     - 改法要点：<具体改法>
     - 关联条目：<关联编号，可留空>
     ```
     并写明：`判据` 只写标准编号（不写条目名）；模型子元素问题 `条目` 写所属 `TM-n`、不自造 `MT-` 等编号；无不符合项写一行 `判据核对通过`；组报告与复审报告文件最后写 `## 已核对条目`，每行一个完整对账键本身，组 6 用 `TC-<n>|TCOV-<m>`；整体审查不写 `## 已核对条目`。
  3. `## 判据组 1：预期结果可判与判对地方` 至 `## 判据组 8：DEC 自洽`：每个组节第一行写 `本组 reconcile 应审对象：…`（照 Global Constraints 的各组清单），其后逐条搬 `issues/08-semantic-criteria-groups.md` 第 4 节对应组原文（保留列表层级、子编号、`1.2` 共用规则段、组 2 内嵌豁免段、组 4 公共边界与归并顺序、组 5 范围说明、组 7 说明、组 8 字段对照说明；保留原文中的 brief 附件名与字段路径）。把原 `#### 组 N：…` 标题改为上方规定的 `## 判据组 N：…`，去掉标题括号里的 `reconcile` 说明（改写在节首行）；不写 `5.3`/`8.3` 条目与撤销背景。
  4. `## 整体审查判据`：写 `O.1`（取 issue 08 第 5 节 `O.1` 原文），保留三类判定、报告格式与不进 `reconcile` 边界。
  5. `## 复审判据与报告格式`：按设计 2.10 节写三部分（范围与判据、`R.1-口径` 窄核对、四段报告结构）。四段报告名 `## 上轮不符合项复核`、`## 新引入问题与波及核对不符合项`、`## 范围外观察`、`## 已核对条目` 必须写在正文行内（用反引号或粗体），不能作为本文件里的 `##` 标题。
  6. 所有 issue 引用按设计第 3 节规范化：删 `票 NN`/`Q16`/`B5`/`B20`/`第 2 节`/`第 3.2 节`/`模板 NNN 行`/`技术选型与组合.md:175` 等；`模板 NNN 行` 改为 `文档模板.md` 的现有节名与字段/口径名；保留规范内容。

- [ ] **Step 3: 自查引用规范化与文本合规**

  Run：
  ```bash
  python -X utf8 - <<'PY'
  from pathlib import Path
  import re
  p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md")
  t = p.read_text(encoding="utf-8")
  bad = [(i + 1, hex(ord(c))) for i, line in enumerate(t.splitlines()) for c in line if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
  assert not bad, bad[:10]
  h2 = re.findall(r"^## (.+)$", t, flags=re.M)
  expected = [
      "总则",
      "判据组 1：预期结果可判与判对地方",
      "判据组 2：动作与夹具必要性",
      "判据组 3：输入写法与指代",
      "判据组 4：依据核对",
      "判据组 5：模型忠实依据、不可行与风险选档相符",
      "判据组 6：覆盖有效性",
      "判据组 7：规程、执行器、层次、数据与环境合理性",
      "判据组 8：DEC 自洽",
      "整体审查判据",
      "复审判据与报告格式",
  ]
  assert h2 == expected, h2
  ids = ["1.1","1.2-a","1.2-b","1.2-c","1.2-d","2.1","2.2","3.1","3.2","3.3","4.1","4.2","4.3","5.1","5.2","5.4","5.5","6.1","6.2","7.1-a","7.1-b","7.2-a","7.2-b","7.2-c","7.3-a","7.3-b","7.3-c","8.1","8.2","O.1","R.1-口径"]
  for x in ids:
      assert x in t, x
  assert not re.search(r"(?<![0-9.])5\.3(?!\d)", t), "5.3"
  assert not re.search(r"(?<![0-9.])8\.3(?!\d)", t), "8.3"
  for s in ["组 2 内嵌保留豁免规则", "已核对条目", "判据核对通过", "TC-<n>|TCOV-<m>", "R.1-口径", "O.1", "上轮不符合项复核", "新引入问题与波及核对不符合项", "范围外观察", "判据核对通过", "只由脚本查格式", "不审步骤号归属与单调性", "1.2-c → 1.2-a → 1.2-b → 1.2-d"]:
      assert s in t, s
  for lab in ["判据", "条目", "覆盖项", "字段", "问题与依据", "改法要点", "关联条目"]:
      assert f"- {lab}：" in t, lab
  leftovers = [r"票\s*\d", r"\bQ16\b", r"\bB5\b", r"\bB20\b", r"模板\s*\d+\s*行", r"第\s*\d+(?:\.\d+)?\s*节", r"第\s*5\s*题", r"技术选型与组合\.md:"]
  for pat in leftovers:
      m = re.search(pat, t)
      assert not m, (pat, m.group(0) if m else "")
  for s in ["覆盖率自检", "测试策略摘要", "diff.txt", "范围说明", "覆盖率结果段"]:
      assert s not in t, s
  print("task 1 check ok")
  PY
  ```
  Expected: `task 1 check ok`。若断言失败，按输出修改 `review-criteria.md` 后重跑，直到通过（只改这份文件）。

- [ ] **Step 4: 提交**

  ```bash
  git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md
  git -C C:/Study/shared-skills commit --no-verify -m "docs(test-case-design): 重写 review-criteria.md 为纯语义判据" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md
  ```

- [ ] **Step 5: 核对提交范围**

  Run：
  ```bash
  git -C C:/Study/shared-skills show --name-only --format="" HEAD
  ```
  Expected: 只输出 `plugin/skills/test-case-design/references/review-criteria.md`；不改其它入库文件。
