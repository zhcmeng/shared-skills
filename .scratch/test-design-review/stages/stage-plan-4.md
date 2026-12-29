# 阶段 4 实施计划：判据文件与第 6 步规则文本

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `test-case-design` 第 6 步独立复查改为「主流程脚本机械核对与准备材料 + 派 `criteria-checker` 按唯一的 `references/review-criteria.md` 复查」，完成覆盖率独立重算与达标判定分工、模板与覆盖率文档同步、`criteria-checker` 通用兼容、`coding-workflow` 测评停顿点取消、`check_coverage` 空表放行与版本号抬末位。

**Architecture:** 审查条目集中在一处新建的判据文件 `review-criteria.md`（`## 总则` 加 7 个编号条目，每条两行 `- 要回答：` / `- 合格：`），`test-case-design/SKILL.md` 只写主流程步骤与派单/分拣/写表规则、不复述条目；`check_docs.py` 只放宽「块与六栏表头齐而 0 行数据」这一处并保留已填行的严检。`criteria-checker` 按既有 4 输入项契约接收材料，覆盖率数值与达标判定都由子代理给出，主流程只照结果段拼表。

**Tech Stack:** Markdown 技能与 agent 规则文本、Python 3（标准库，`check_docs.py` / `test_check_docs.py` 既有测试框架）、Git Bash（`git`、`grep`、`bash` 检查脚本）。

**Spec:** `.scratch/test-design-review/stages/stage-design-4.md`

## Global Constraints

- **只改这 10 个交付文件**（外加本计划文件 `.scratch/test-design-review/stages/stage-plan-4.md` 与 `.tmp/test-design-review-stage4/` 下的临时验证脚本）：
  1. `plugin/skills/test-case-design/references/review-criteria.md`（新建，Task 1）
  2. `plugin/skills/test-case-design/scripts/check_docs.py`（Task 2，仅 `check_coverage` 的 docstring 与 `not body` 分支）
  3. `tests/test-case-design/test_check_docs.py`（Task 2，仅 `CASES` 新增 1 条五元组）
  4. `plugin/skills/test-case-design/SKILL.md`（Task 3，仅第 57、111–123、127、209 行范围）
  5. `plugin/skills/test-case-design/references/文档模板.md`（Task 4，仅第 109、116–119 行）
  6. `plugin/skills/test-case-design/references/覆盖率与完成准则.md`（Task 4，仅第 3、81、83、85、87、95 行）
  7. `plugin/agents/criteria-checker.md`（Task 5，仅第 15、16、64 行后插入一处，共 3 处）
  8. `plugin/skills/coding-workflow/SKILL.md`（Task 5，仅删流程图 1 行与改第 207 行前缀，共 2 处）
  9. `plugin/.claude-plugin/plugin.json`（Task 6，仅 `"version"`）
  10. `.claude-plugin/marketplace.json`（Task 6，仅 `"version"`）
  各任务负责的文件两两不相交，评审某任务时直接 `git diff -- <该任务文件>`（新建文件读全文）即可隔离审查。
- **不要 `git commit`，不要 `git push`，不要 `git switch` / `git checkout` 切分支，不 `--amend`，不 `--no-verify`。** 所有任务都在主目录 `main` 的工作区直接改并累积未提交改动；若执行技能的默认模板要求每任务提交或开 worktree 提交，以本条为准不提交，评审材料用 `git diff -- <文件>` 与 Read 生成。注意：这里不提交是对「实施计划」的约束；`SKILL.md` 里写给技能使用者第 6 步主流程看的「普通本地提交」规则照常按设计写入 `SKILL.md` 文本，两者不是一回事。
- **不碰清单外与遗留文件**：工作区里 `.scratch/coding-workflow-skill-judge-stage/requirements.md` 与 `.scratch/coding-workflow-skill-judge-stage/stages/stage-design-3.md` 是别处的未提交改动，不改、不还原、不 `git add`。不改 `.claude/plugins/cache/` 下任何文件，不改 `evals/` 下的样本文件（样本只读用于跑 `check_docs.py`）。
- **文件修改方式**：既有文件先 Read 再用 Edit，新建文件用 Write；改长行前先用 Read 带 `offset`/`limit` 取该行逐字原文作 `old_string`，不凭记忆拼长段。临时验证脚本一律放 `C:/Study/shared-skills/.tmp/test-design-review-stage4/`（`.tmp/` 已在 `.gitignore`），在 Task 6 最后一步整个删除。
- **字符与路径卫生**：正文、注释、脚本输出、测试断言文字不用码点大于 U+FFFF 的非 BMP 字符（含 emoji）、不用 U+FE0F 变体选择符。插件侧文件里不写本需求过程痕迹（`.scratch/test-design-review`、票号、设计文档名）与盘符绝对路径；`coding-workflow/SKILL.md` 原有的 `.scratch/<effort>/` 产物路径写法属既有正常内容，不动。
- **术语一致**：审查规则文件统一叫「判据文件」，其中审查规则叫「条目」「本条目」或「判据文件条目」；`GLOSSARY.md` 里的「判据」专指测试用例预期结果里判「做到了／没做到」的要求。唯一保留原句 `机械项由主流程脚本负责，不属本判据范围` 写在 `review-criteria.md` 总则第 2 条并紧跟术语说明。输入包第 5 项统一写「测试项源码路径」（可括注需求原文称「被测源码路径」）。
- **不改函数签名、脚本其它行为与禁用词表**：`check_docs.py` 里从 `SKILL.md` 解析禁用词表的逻辑不动，`SKILL.md` 的两张禁用词表（「六份里不许出现的东西」「必须照写的几个词」）一字不动；`check_docs.py` 的 `block is None`、`head is None`、`bad_rows`、覆盖率算式核对、`left` 提示与 `print_rules()` 全部不动。`criteria-checker.md` 的 frontmatter（`tools: Read, Grep, Glob`、`model: sonnet`、`omitClaudeMd: true`、`description`）与第 55、64 行原文不动。
- **判据唯一来源**：第 6 步要查的条目正文只写在 `review-criteria.md`；`test-case-design/SKILL.md`、`文档模板.md`、`覆盖率与完成准则.md` 只写流程、栏位填法、分工衔接与指向链接，不写 `- 要回答：` / `- 合格：` 或四段判据正文。
- **版本号**：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `"version"` 一起从 `"1.46.11"` 改为 `"1.46.12"`，其它字段与缩进不动。
- **验证边界**：只做静态文本核对、脚本单元测试与既有样本回归；不做真实 `criteria-checker` 派单冒烟或新旧规则试跑（用户已明确不做）。命令在 Git Bash 中执行，路径写全或用 `git -C C:/Study/shared-skills`；跑 Python 统一加 `-B` 避免生成 `__pycache__`。
- **语言判据依据**：本阶段不引用 `shared-skills:language-idioms` 条目（其当前仅含 Erlang 条目，本阶段无 Erlang 代码改动）。

## Review Focus

以下 5 类输入或失误最容易让交付物在实际使用或静态核对中出错，计划用对应任务的测试或断言逐步卡住：

1. `review-criteria.md` 形制被 `criteria-checker` 误判成档位分组或「形制之外」（如出现第二个 `##` 标题、总则含「档位」字样、条目拆成第三行项目符号、用 `1.` 代替 `- `），或第 7 条漏写结果段格式导致主流程拿不到覆盖率数值 → Task 1 Step 1–4 的 `check_criteria_shape.py` 逐项断言（红灯先行，写后转绿）。
2. `check_coverage` 空表放行时漏写 `return` 导致全部覆盖项被报成「没进表」提示，或顺手放松了已填数据行的六栏/编号/算式严检，或 `block is None` / `head is None` 不再报错 → Task 2 Step 2 红灯（确认只新用例失败）、Step 4 全部测试转绿（既有 115 条含已填表报错与「没有那块/那张表」用例原样全过）、Step 5 已填表样本退 0 且 0 提示。
3. 改 `test-case-design/SKILL.md` 时误碰两张禁用词表或第 6 步之外的行，或第 6 步残留四段判据原文、漏写基线/写表/重试上限关键规则 → Task 3 Step 5 `check_skill_md.py` 做「非白名单原行逐行保留 + 禁用词表保留 + 必需子串与禁用代号断言」，Step 6 跑样本与 `--rules` 验证禁用词解析未坏。
4. 改 `文档模板.md` 第 116–119 行删去判据句时留下前导 `**`（如 `**第四条` 的 `**` 未一起删）造成加粗错乱，或删过头丢掉栏位填法、误改第 121–135 行覆盖率自检表说明；`覆盖率与完成准则.md` 残留「主流程先列表 / 主流程自算自判」旧口径 → Task 4 Step 1–3 给出精确保留终点与替换整行，Step 4–5 写并运行 `check_refs.py` 用逐行区间断言核对只有指定 5 行与 6 行改变且新行逐字等于期望文本（不依赖 `difflib` 分块）。
5. `criteria-checker.md` 或 `coding-workflow/SKILL.md` 改动超出指定处（如顺手改 frontmatter、第 55 行、开发阶段确认语），或两处版本号不一致 → Task 5 Step 4 `check_agent_cw.py` 用逐行区间断言核对指定行内容与未改行完全相等、总行数变化恰为 `+1` 与 `-1`；Task 6 校验两处 `"version"` 均为 `"1.46.12"` 并跑 `70-version-consistency.sh`。

---

### Task 1: 新建 `review-criteria.md` 判据文件

**Files:**
- Create: `plugin/skills/test-case-design/references/review-criteria.md`
- Test（临时脚本，最后删除，不入库）: `.tmp/test-design-review-stage4/check_criteria_shape.py`

**Interfaces:**
- Consumes: Spec「逐处改动」第 1 节（329–365 行）的标题、总则 5 条与 7 条正文要求；Spec `Constraints` 术语一致规则；`plugin/agents/criteria-checker.md` 第 45–47 行分支 B 形制（「总则 + 编号条目，每条有『要回答』与『合格』」）。
- Produces: 文件 `plugin/skills/test-case-design/references/review-criteria.md`，供 Task 3 `SKILL.md` 作派单第 2 输入项路径与正文引用、Task 4 `文档模板.md` 相对链接指向。7 个条目名固定为：执行过程层用例的附带动作（1）、判据判行为结果，不把回复措辞当判据（2）、用户原话输入的指代唯一性（3）、无关动作与夹具/数据边界（4）、依据核对（5）、两类语义一致性（6）、覆盖率独立重算与结果段（7）。

- [ ] **Step 1: 写形制校验脚本 `check_criteria_shape.py`（先写测试）**

用 Write 创建 `C:/Study/shared-skills/.tmp/test-design-review-stage4/check_criteria_shape.py`：

```python
import pathlib

PATH = pathlib.Path(
    "C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md"
)

TITLES = [
    "### 1. 执行过程层用例的附带动作",
    "### 2. 判据判行为结果，不把回复措辞当判据",
    "### 3. 用户原话输入的指代唯一性",
    "### 4. 无关动作与夹具/数据边界",
    "### 5. 依据核对",
    "### 6. 两类语义一致性",
    "### 7. 覆盖率独立重算与结果段",
]


def main():
    assert PATH.is_file(), "review-criteria.md 不存在"
    text = PATH.read_text(encoding="utf-8")
    assert not any(ord(ch) > 0xFFFF for ch in text), "含非 BMP 字符"
    assert "\ufe0f" not in text, "含 U+FE0F"
    for bad in (".scratch", "SKILL.md", "issues/", "C:\\", "C:/", "stage-design"):
        assert bad not in text, "含禁用路径或设计痕迹引用：" + bad

    lines = text.splitlines()
    h1 = [l for l in lines if l.startswith("# ")]
    assert h1 == ["# test-case-design 独立复查判据"], "一级标题不符：%r" % h1
    h2 = [l for l in lines if l.startswith("## ")]
    assert h2 == ["## 总则"], "二级标题必须只有 ## 总则：%r" % h2
    h3 = [l for l in lines if l.startswith("### ")]
    assert h3 == TITLES, "7 个三级标题不符：%r" % h3
    for l in lines:
        if l.startswith("#"):
            assert l.startswith(("# ", "## ", "### ")), "多余标题层级：" + l

    i_gen = lines.index("## 总则")
    i_first = lines.index(TITLES[0])
    gen_items = [l for l in lines[i_gen + 1:i_first] if l.strip()]
    assert len(gen_items) == 5 and all(
        l.startswith("- ") for l in gen_items
    ), "总则须为 5 条 - 开头的普通项目符号"
    assert not any("档位" in l for l in gen_items), "总则不得出现「档位」字样"
    assert "机械项由主流程脚本负责，不属本判据范围" in gen_items[1], "总则第 2 条缺机械项声明原句"
    assert "本判据文件" in gen_items[1] and "判据" in gen_items[1], "总则第 2 条缺术语说明"

    for idx, title in enumerate(TITLES):
        start = lines.index(title)
        end = lines.index(TITLES[idx + 1]) if idx + 1 < len(TITLES) else len(lines)
        body = [l for l in lines[start + 1:end] if l.strip()]
        assert len(body) == 2, "%s 正文须恰 2 个非空行，实得 %d" % (title, len(body))
        assert body[0].startswith("- 要回答："), "%s 首行须为 - 要回答：" % title
        assert body[1].startswith("- 合格："), "%s 次行须为 - 合格：" % title

    last_ok = [
        l for l in lines[lines.index(TITLES[6]) + 1:] if l.startswith("- 合格：")
    ][0]
    for need in ("技术（档位）｜覆盖项编号｜T｜N｜C", "判据核对通过", "恰在半位时取偶数末位", "100%"):
        assert need in last_ok, "第 7 条合格缺要点：" + need

    print("OK review-criteria shape")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: 跑形制脚本确认红灯（文件尚不存在）**

Run: `python -B C:/Study/shared-skills/.tmp/test-design-review-stage4/check_criteria_shape.py`
Expected: 退出码非 0（1），抛 `AssertionError: review-criteria.md 不存在`。

- [ ] **Step 3: Write 新建 `review-criteria.md`**

文件 `C:/Study/shared-skills/plugin/skills/test-case-design/references/review-criteria.md`，全文结构与正文严格按 Spec「逐处改动」第 1 节（329–365 行）写全：

- 第 1 行 `# test-case-design 独立复查判据`，空行后 `## 总则`，下面写 5 条以 `- ` 开头的普通项目符号（不写 `1. ` 编号，不含「档位」二字），内容逐条对应设计 334–338 行第 1～5 点：第 1 条审查范围（首轮全量／增量变更条目加直接引用旧条目／窄范围复检三种范围说明写法，新旧矛盾只顺带发现直接冲突才报）；第 2 条一字写入原句 `机械项由主流程脚本负责，不属本判据范围`，紧接机械检查、编号与格式检查不查不报、旧口径残留扫描由主流程负责，再写术语说明（「本判据文件」指本审查规则文件，下文单独出现的「判据」指测试用例预期结果里的判据）；第 3 条依据与材料边界（依据只以第 3 输入项清单为准，`文档模板.md` 第四节、`覆盖率与完成准则.md` 第一、二、四节，第三节只作背景不作判错依据；变更与候选材料以 `diff.txt`、`prefilter.txt`、`rules.txt` 为准；不自行另找 README/参考文件/历史跑测产物/第三方库源码；核对资料目录没给或不可读时不查）；第 4 条工具与动作边界（只用 `Read` 带 `offset`/`limit`、`Grep`、`Glob` 定点核对，不改文件、不建临时文件目录、不执行被测程序）；第 5 条判定与返回原则（不适用不报、4 行块四栏写法、不擅自加项、第 7 条结果段无论有无不符合项都附末尾：有不符合项在全部 4 行块后空一行附，无不符合项先写一行 `判据核对通过` 再空一行附，结果段不算总结）。
- 总则之后不加第二个 `##` 标题，直接按顺序写 `### 1.` 到 `### 7.` 共 7 条（标题逐字等于脚本 `TITLES`）。每条正文严格两个非空行：`- 要回答：……`、`- 合格：……`（中间可空一行也可不空，建议中间不空行、条与条之间空一行）。
- 每条 `- 要回答` 与 `- 合格` 文字按设计 343–363 行对应编号的引号内/指定正文写全，所有①②③④分款、事实限定、例子、理由与豁免一个不落：
  - 第 1 条：`要回答` 与 `合格` 按设计 344–345 行；写明「这一条要是没做到，算不算这条用例没过」一问、`落在输出上` 不判的边界、决策依据记有保留理由（写明对应 `TC`）视为合格的豁免，`改法要点` 两选一原句「删除该附带判据，或在决策依据补一条为什么留着它的说明（两选一）」保留。
  - 第 2 条：按设计 347–348 行写全①②③④四款（产物形态优先判产物、向用户说明/报告/询问时判内容不判固定措辞且写清 `落在输出上` 与 `要读执行过程` 归属、析取式产物路不能省且依据允许两种交付才写「或」与要两样写「且」、既无产物形态依据也不要求回复交付的删掉或改判行为）。
  - 第 3 条：按设计 350–351 行写全用户原话指代唯一性、改请求原话本身而非只补说明及理由（说明写给摆输入的人看、被测看不到）；把原 `SKILL.md` 第 121 行的实测理由以一句话并入本条 `- 合格：` 行内作理由（同一批七条里三条两遍全败、报回的都是会话里那份说明的数），不另起行；保留「只数命令行参数、文本原样抄在引号里」与「指代只在样本内部文本里」两条豁免。
  - 第 4 条：按设计 353–354 行写全四栏互相对照、无关动作例子与改法、夹具只放预期结果用得上的东西但不一律禁止源码、`DEC` 记保留理由豁免（写明对应 `TC` 与原因）与「按已有实现出设计」需要源码在夹具的豁免。
  - 第 5 条：按设计 356–357 行写全对照第 3 输入项测试依据与第 4 输入项测试项源码、三种报不符合情形、三条边界（只读源码禁执行禁建临时脚本、未给可用核对资料目录时只对依据且不因未查源码本身报不符合、机械项不在本条报）。
  - 第 6 条：按设计 359–360 行写全①覆盖有效性（含超界拒绝对应只判正常返回的例子、写明 `TC` 与 `TCOV` 编号、只查范围内条目不全面重核旧 `TC` 也不重算全部技术覆盖项）②`DEC` 自洽与新旧口径（理由与改法一致、理由说保留实际删了等报不符合、顺带发现直接矛盾报不符合；不要求系统排查未引用旧条目，`DEC` 连号/栏位/块归属属机械项不报）。
  - 第 7 条：按设计 362–363 行写全重算 `T`（第二节算式与口径、剔除已判不可行项并核对算式）、`N`（重算编号集合内对应表含 `TC-` 编号计数，只写「不可行」或留空不计）、`C`＝`N÷T`，判定规则①②③④顺序写全（①T/N 不符报不符合与改法方向；②达标要求值取「测试模型规格说明」的「测试策略摘要」该门/档声明值、「全面覆盖／全部覆盖」或未写具体百分数按 100%、项目低于 100% 的明确声明按其比、不拿 `覆盖率与完成准则.md` 第三节资料表提高或否定，`C` 低于要求且有留空未按不可行结清覆盖项时报不符合并写明 `C`/要求值/缺口 `TCOV` 编号与「回第 4 步补用例或按不可行项剔除并记原因与 DEC」改法，已全部不可行结清的误列情形不误报；③表已有数据行才比对不一致、表空本身不报只在结果段给重算值；④结果段格式原文要点全部写入：附在全部 4 行块之后或 `判据核对通过` 之后且与上文空一行、每门选定技术一行同门两档写两行、格式 `技术（档位）｜覆盖项编号｜T｜N｜C` 与示例 `等价类划分｜TCOV-9～TCOV-15｜7｜7｜100%`、`技术（档位）` 与 `覆盖项编号` 照 `文档模板.md` 第四节、`T`/`N` 写十进制整数、`C` 按 `N×100÷T` 保留一位小数且恰在半位时取偶数末位（与 `round(N*100/T, 1)` 一致）、整数不写 `.0`（写 `100%` 不写 `100.0%`，非整数如 `66.7%`）、不加标题表头说明行不重述问题分析）。
- 全文中文平白；同目录文件引用写 `` `文档模板.md` ``、`` `覆盖率与完成准则.md` `` 文字引用即可（也可写成 `[文档模板](文档模板.md)` 形式，两文件同目录真实存在）。

- [ ] **Step 4: 跑形制脚本确认转绿**

Run: `python -B C:/Study/shared-skills/.tmp/test-design-review-stage4/check_criteria_shape.py`
Expected: 退出码 0，输出 `OK review-criteria shape`。

- [ ] **Step 5: 检查 `test-case-design` 目录本地链接**

Run: `python -B C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/test-case-design`
Expected: 退出码 0，末行含 `没有坏链`（若写了 `[文档模板](文档模板.md)` 等链接，链接计数相应增加且无坏链）。

### Task 2: `check_coverage` 空表放行与新增单测

**Files:**
- Modify: `plugin/skills/test-case-design/scripts/check_docs.py`（`check_coverage`，现第 1112–1131 行）
- Test: `tests/test-case-design/test_check_docs.py`（`CASES`，现第 559–560 行后）

**Interfaces:**
- Consumes: 既有常量 `CASE`（测试用例规格说明文件名 `'Test Case Specification.md'`）、`COVER_ROW`（第 197 行完整数据行字符串）、`CASES` 五元组 `(标题, (文件名, 旧子串, 新子串), drop元组, 期望退出码, 期望输出子串)`；`check_docs.py` 内既有 `rep.ok(msg)`（输出 `"  [通过] %s"`，不计错误与提示）与 `rep.err(...)`。
- Produces: `check_coverage(text, rep)` 新分支行为——「覆盖率自检」块与六栏表头都在但 `body` 为空时调用 `rep.ok("覆盖率自检表暂无数据行（待第 6 步重算后写入）")` 并立即 `return`；供 Task 3 `SKILL.md` 规则文本描述与 Task 6 回归测试依赖。函数签名仍为 `check_coverage(text, rep)`，其余分支行为不变。

- [ ] **Step 1: 先在 `test_check_docs.py` 加失败用例**

先 Read `tests/test-case-design/test_check_docs.py` 第 559–563 行，用 Edit 把：

```python
    ("覆盖率自检那一块整个不在",
     (CASE, "## 四、覆盖率自检", "## 四、别的块"), (), 1, "没有「覆盖率自检」这一块"),
```

替换为（原两行不动，紧随其后插入两行新用例）：

```python
    ("覆盖率自检那一块整个不在",
     (CASE, "## 四、覆盖率自检", "## 四、别的块"), (), 1, "没有「覆盖率自检」这一块"),
    ("覆盖率自检块和表头在但暂无数据行：机械核对放行",
     (CASE, COVER_ROW, ""), (), 0, "覆盖率自检表暂无数据行"),
```

不改 `COVER_ROW` 定义（第 197 行），不动其它任何用例与测试函数。

- [ ] **Step 2: 跑测试确认红灯且只有新用例失败**

Run: `python -B C:/Study/shared-skills/tests/test-case-design/test_check_docs.py`
Expected: 退出码 1；首行 `跑 116 例`；全文只有一行以 `[失败]` 开头，即 `[失败] 覆盖率自检块和表头在但暂无数据行：机械核对放行`，其详情含 `退出码 1`（期望 `0`）与 `表一行都没有`；结尾打印 `1 例没过`；其余 115 条 `CASES` 与编号组用例全部 `[通过]`。

- [ ] **Step 3: 改 `check_docs.py` 的 docstring 与 `not body` 分支**

先 Read `plugin/skills/test-case-design/scripts/check_docs.py` 第 1112–1132 行，分两次 Edit：

1. docstring 在末尾补说明（`old_string` 用原文最后两行）：
   - old:
     ```text
         模型是自由格式）、完成准则要求抄得对不对（那是散文），脚本核不了。
         """
     ```
   - new:
     ```text
         模型是自由格式）、完成准则要求抄得对不对（那是散文），脚本核不了。
         「覆盖率自检」块与表头在但一行数据都没有时先记通过项放行（第 6 步先机械核对，
         覆盖率由独立复查子代理重算后再由主流程写入）；填入数据行后照常严核。
         """
     ```
2. `not body` 分支整段替换（`return` 必须保留，空表时 `listed` 为空，不返回会把全部覆盖项报成「没进表」`left` 提示）：
   - old:
     ```python
         if not body:
             rep.err(CASE_DOC, "「%s」表一行都没有——一门选定的技术一行" % COVER_HEAD)
             return
     ```
   - new:
     ```python
         if not body:
             rep.ok("覆盖率自检表暂无数据行（待第 6 步重算后写入）")
             return
     ```

- [ ] **Step 4: 跑测试确认绿灯**

Run: `python -B C:/Study/shared-skills/tests/test-case-design/test_check_docs.py`
Expected: 退出码 0；首行 `跑 116 例`；含 `[通过] 覆盖率自检块和表头在但暂无数据行：机械核对放行`；无 `[失败]` 行，末行输出 `全部通过`。

- [ ] **Step 5: 跑已填表样本与 `--rules` 回归**

Run:
```bash
python -B C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py C:/Study/shared-skills/evals/test-case-design/test-case-design
python -B C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py --rules
```
Expected: 第一条退出码 0，含 `共 0 处错误，0 处提示。`（样本覆盖率自检表已有数据行，走原有严检且通过，证明已填行严检未放松）；第二条退出码 0，stdout 含 `【第 6 步机械检查新增】`。

- [ ] **Step 6: 核对两个文件的改动范围**

Run: `git -C C:/Study/shared-skills diff -- plugin/skills/test-case-design/scripts/check_docs.py tests/test-case-design/test_check_docs.py`
Expected: `check_docs.py` 只有 docstring 与 `not body` 分支两处相邻/相近 hunk，无其它改动；`test_check_docs.py` 只有新增那 2 行一个 hunk（`git diff --numstat -- tests/test-case-design/test_check_docs.py` 输出 `2	0	...`）。

### Task 3: `test-case-design/SKILL.md` 第 6 步与关联行改写

**Files:**
- Modify: `plugin/skills/test-case-design/SKILL.md`（仅第 57、111–123、127、209 行范围）
- Test（临时脚本，最后删除）: `.tmp/test-design-review-stage4/check_skill_md.py`

**Interfaces:**
- Consumes: Task 1 产出的 `plugin/skills/test-case-design/references/review-criteria.md`（在 `SKILL.md` 里写相对路径 `references/review-criteria.md`）；Spec 3.1–3.4（接口与命令契约、8 项输入包摆放表、5 条防发散硬边界）、4.10（第 6 步 5 个小节骨架，244–296 行）、4.11（报错分类，300–311 行，转成步骤文字融入 5 个小节，不贴状态表与内部变量名）、「逐处改动」第 2 节（367–374 行）与设计 313 行引用原句。
- Produces: `SKILL.md` 第 6 步标题 `## 第 6 步：自检与独立复查` 及其下 5 个固定 `###` 小节：`### 机械核对与变更材料`、`### 派独立复查子代理`、`### 处理复查结果与写入覆盖率`、`### 改后回归、条件复检与完成判据`、`### 汇报并进入第 7 步`。

- [ ] **Step 1: 替换主流程表第 6 行（第 57 行）**

先 Read `SKILL.md` 第 57 行确认原文，整行 Edit。`old_string` 为现第 57 行整行，`new_string` 逐字为：

```markdown
| 6 | 自检与独立复查：先跑 `scripts/check_docs.py` 机械核对与旧口径残留扫描、生成变更材料与预筛候选，再派 `criteria-checker` 按 `references/review-criteria.md` 独立复查（含覆盖率独立重算）；主流程核实返回、回第 4/5 步改，并把子代理算出的覆盖率写进覆盖率自检表 | `references/review-criteria.md`（作为派单判据文件路径） | 测试用例规格说明（覆盖率自检那一块）、决策依据（补了哪些、剔了哪些、凭什么）——缺的回第 4 步补，并改掉盘上那份 |
```

- [ ] **Step 2: 替换第 111–123 行整段为第 6 步标题与 4.10 节 5 个小节正文**

先 Read `SKILL.md` 第 111–125 行取得逐字原文，用 Edit 把从 `## 第 6 步：自检` 起至第 123 行末尾（即 `## 第 7 步：终检` 之前的整段，保留 `## 第 7 步：终检` 行与其前空行）替换为新正文。新正文以 `## 第 6 步：自检与独立复查` 开头，随后按 Spec 4.10（248–296 行）写 5 个小节（`###` 标题逐字用上面 Produces 列出的 5 个，顺序不变），每个小节把 4.10 对应小节的全部条目与 4.11 对应错误分支展开成直白步骤文字。写入时遵守：

- 写主流程看得懂的步骤文字：不写 `S0`～`S10` 状态代号与 `initial_done`、`table_current`、`touched_cov`、`recheck_used`、`cov_recheck_used`、`invalid_retry_used`、`input_retry_used`、`dispatch_kind` 变量名；次数上限写「至多 1 次」「至多 2 次」；基线提交记号 `B0` 允许且应当使用（与 4.10 原文一致）。
- 不写任何判据条目正文：本节不出现 `- 要回答：`、`- 合格：`，不写四段判据的具体判错标准与豁免清单（豁免只在 `review-criteria.md`）。写上设计 313 行原句：「独立复查判据统一放在 `references/review-criteria.md`（本技能只此一份，派单时把这个文件路径传给 `criteria-checker`），本步规则不复述条目内容」。
- 必须写全以下要素（与 `check_skill_md.py` 的必需子串一一对应，括注子串仅为核对锚点，正文自然成句）：
  1. 前提：第 4/5 步改完、六份齐全、`numbering.json` 在产出目录、产出目录在 git 仓库内（非 git 仓库不考虑，向用户说明不满足前提并停止，不写降级做法）。
  2. `B0` 客观取法与本地提交规则（`git status --porcelain` 查六份未提交改动：有则 `B0` 取当前 `HEAD` 即 `git rev-parse HEAD`，无则 `B0` 取 `HEAD~1` 并用 `git rev-parse --verify HEAD~1` 确认，连 `HEAD~1` 都没有时不传 `--base` 由脚本用空树；清表后普通 `git commit`；之后回改在有未提交六份改动时再普通提交，不 `--amend`、不 push、无改动不空提交）。
  3. 进入第 6 步先清覆盖率自检表旧数据行只留块标题、说明与六栏表头（缺块/缺表补带表头空表不填数值），并写清 `check_coverage` 对块与表头齐而暂无数据行的空表先放行、写入数据行后照常严检、主流程不再自算覆盖率。
  4. 首轮全量与增量的客观判定：`git ls-tree -r --name-only <B0>` 查基线六份是否存在，一份都不存在为「首轮全量」，任意一份已存在为「增量」；`prompt` 的「范围说明」行写「首轮全量：范围为六份方案全部条目」或「增量：只查 `diff.txt` 变更条目清单与引用旧条目编号清单中的条目」；首轮也派 1 个 `criteria-checker` 不拆多个；「新旧矛盾」只在核查范围内条目时顺带发现直接冲突才报。
  5. 串行脚本步骤与退码处理（`check_docs.py` 退 0/1/2 处理、`check_docs.py --rules` 存 `rules.txt`、`scan-legacy --keyword` 扫到 `未命中` 且退 2 修参数、`diff` 显式传 `--base <B0> --head HEAD`（无 `HEAD~1` 特例省略 `--base`）退 0 才写 `diff.txt` 非 0 不覆盖旧文件、`prefilter` 带可选 `--basis` 退 0 才写 `prefilter.txt`；预筛输出是候选不是报错、不改退码、不进第 7 步门禁）。
  6. 回改后从哪接着走：初次复查拿到有效返回之前回改回第 1 小节机械核对顺走；初次复查已返回过之后因机械错误回改的，重跑 `check_docs.py` 到零错、按需重扫并刷新 `diff.txt`/`prefilter.txt` 后直接走复检与收尾，不再派初次复查。
  7. 派单调用参数：`Agent` 工具，`subagent_type` 固定写 `"shared-skills:criteria-checker"`；`model` 默认不传（由 frontmatter `model: sonnet` 固定），只有用户当次明确指定才传；写明模型别名到后端模型的映射随机器而异、正文不绑定具体后端型号；每轮只派 1 个实例等完整返回再处理。
  8. 输入包 8 项逐项列全（①六份测评方案路径、②`references/review-criteria.md` 路径、③`references/文档模板.md` 与 `references/覆盖率与完成准则.md` 路径并注明读节——`文档模板.md` 读第四节、查对应表格式可看第八节，`覆盖率与完成准则.md` 读第一、二、四节用于计算与达标判定、第三节仅作背景资料不作判错依据——④测试依据文档清单、⑤测试项源码路径（核对资料目录，可括注需求原文亦称被测源码路径；无源码时可不给第 4 输入项）、⑥变更条目清单 + diff 文本 + 引用旧条目编号清单、⑦预筛候选清单、⑧机械项边界＝判据文件总则声明 + `rules.txt` 路径），并写入 Spec 3.4 第 3 点那张「输入包项 → 摆放位置」对照表（`criteria-checker` 第 1、2、3、4 输入项与 `prompt` 正文「变更与范围材料」段各放哪几项、`basis-<序号>.txt` 纯文本依据先落盘成文件再列路径；`diff.txt` 四段标题 `== 变更条目 ==`、`== 未归入条目的变更 ==`、`== 引用旧条目编号清单 ==`、`== diff 文本 ==` 各是什么用途写清，行号区间以 `diff.txt` 为准用 `offset`/`limit` 定点读）。
  9. 材料形式与边界：一律路径 + 行号区间/编号清单（或 `diff.txt` 段名定位），子代理用 `offset`/`limit` 定点读；临时目录建在产出目录外的系统临时目录、最后统一删除（完成或中止都删）；派单前确认第 1、2、3 输入项每个必需路径存在可读且 `rules.txt`、`diff.txt`、`prefilter.txt` 已写好；不放进派单材料的五类（机械检查结果摘要、旧口径关键词清单、全量旧 `DATA`/`ENV` 列表、技能源码路径〔除两份指定 `.md` 依据〕、`git log`/`git status` 与提交历史）写清；5 条防发散硬边界按 Spec 3.4 第 135–141 行原意编号 1～5 写进 `SKILL.md` 并要求逐条放进 `prompt` 末尾（不自行找范围跑 git/搜目录、只按清单定点 Read/Grep、只读派单给定路径不翻技能安装目录或第三方库源码、不查不报机械项、不写不改不执行被测程序——不把「不重算覆盖率」列进边界）。给一段可直接套用的派单 `prompt` 文字样式（含 4 个输入项占位、`变更与范围材料` 三个文件路径占位、`范围说明` 行占位、5 条硬边界，占位符用 `<...>`，不复述判据）。
  10. 处理返回形态与核实分拣：正常返回为若干 4 行块（`判据`/`位置`/`问题与依据`/`改法要点` 四行，块间空行）或一行 `判据核对通过`（无不符合项），其后空一行接覆盖率结果段。逐条核实不盲改：属实回第 4/5 步改并立即更新盘上文档；补/剔内容写进 `DEC`（只往后追加新编号不删改旧条目，`issue` 续号连号，步骤号按 `文档模板.md` 第八节写）；误报或越层不改并在汇报写明未采纳条数与一句理由、不逐条记 `DEC`；`DEC` 必记的只有属实回改补/剔记录与判据第 1、4 条「明知附带/无关动作决定留着」的保留理由两类。
  11. 覆盖率达标与写表分工：覆盖率数值重算与是否达完成准则都由子代理判，低于要求在 4 行块报缺口与改法要点；主流程不判达标、不重算、不核算式、不查舍入，只对核实属实的缺口回第 4 步补或按不可行项处理记 `DEC`。写表时机：回改触及覆盖关系（增删 `TC`/`TCOV` 或改「覆盖项 ↔ 用例」对应表）则不写旧结果段、保持只留表头空表交复检；未触及覆盖关系则整批替换原数据行，六栏依次为结果段第 1、2、3（`T`）、4（`N`）段、第 5 栏直接拼 `<N>÷<T>＝<C>`（取结果段三个值拼字符串不做除法，注意用全角 `÷` 与全角 `＝`）、第 6 栏照「测试策略摘要」该门完成准则要求抄；写表后未提交改动普通提交。
  12. 改后回归、条件复检、覆盖率补写/数值复核与三类报错分流：改后跑 `check_docs.py` 到零错；条件复检两条件（自 `B0` 以来改动触及覆盖关系；本轮按清单改增的 `TC` 按编号去重计数 `> 10` 触发、等于 10 不触发），语义条件复检全程至多一次（`> 10` 计数说明与最多一次复检上限写清），复检范围说明行写「窄范围复检：只查本轮改动条目与直接引用旧条目及覆盖率重算」；收尾表仍空时补写覆盖率与覆盖率数值自洽复核共用同一个「覆盖率重算至多一次」名额（全程至多一次，不占条件复检次数；数值自洽复核 `prompt` 只说数值未过对应表计数或百分数自洽核对请重算给修正结果段与必要说明，不贴脚本输出原文）。机械回归报错分流：退 2 修输入/环境原地重跑；普通退 1（非纯覆盖率数值自洽错，含块缺失/表头缺栏/空栏/编号错）回第 4/5 步改并按需清成空表头、走「初次已返回」路径不派第二次初次；纯覆盖率数值自洽退 1（`T` 与列出条数不符、`N` 与对应表 `TC-` 计数不符、覆盖率栏数值与 `T`/`N` 不符）主流程不改数不自算，清成空表头提交后用上面共用名额派复核，名额已用仍不过则停下报告具体不一致行不进第 7 步。
  13. 结果段无效与单行异常返回上限：结果段无效判据（缺结果段、非空行不是五段、编号段空、`T`/`N` 非整数或 `T`<1、`N`<0 或 `N>T`、`C` 非整数百分数或一位小数百分数、缺选定技术行）——结果段格式无效补派全程合计至多 1 次（初次用掉后复检再无效也不再补，直接停下报告哪几行不对、不写表不自算）。收到 `缺路径：` 或 `判据文件格式不支持核对` 只在主流程 `prompt` 路径写错或第 2 输入项指错文件时修正重派，此类重派全程合计至多 2 次；路径无误仍报或已达 2 次仍失败则删临时目录停下报告用户原文与路径，不改插件安装目录里的判据文件或 agent 文件、不改测评方案、不当成通过。
  14. 第 6 步完成判据 5 条可勾选清单（用 `- [ ]` 列出 4.10 第 293 行①～⑤全部五条）与第 5 小节汇报（报几条/采纳几条/未采纳几条及一句理由/机械检查结果/各门 `C`，0 条且零错时一句话带过；写明第 6→7 步不停顿不专门等用户确认；进第 7 步前删临时目录，中止也先删临时目录再停下说明不进第 7 步）。

- [ ] **Step 3: 改第 127 行（末尾追加衔接句）与第 209 行**

1. 第 127 行用 Edit 在行尾原句号后追加衔接句（保持原有终检命令、`--rules` 与机械项局限说明一字不动，原「往已有文档里补用例的那条路，补完一样跑一遍。」也在原处保留）：
   - old: `往已有文档里补用例的那条路，补完一样跑一遍。`
   - new: ``往已有文档里补用例的那条路，补完一样跑一遍。第 6 步结束到第 7 步没有再改六份文档时，第 6 步最后一次改后回归的 `check_docs.py` 结果直接沿用，不用重跑；其间改过文档则重跑到零错再往下。``
2. 第 209 行用 Edit 改前半句、保留后半句（下面 `text` 代码块内容即逐字 `old_string` / `new_string`，无首尾多余空格）：

`old_string`：
```text
`scripts/` 下只剩 `check_docs.py`，**按命令行用就行，不用读它的内容**
```

`new_string`：
```text
`scripts/` 下有 `check_docs.py` 与 `review_prep.py`，**都按命令行用就行，不用读它们的内容**
```

- [ ] **Step 4: 写 `check_skill_md.py` 校验脚本**

用 Write 创建 `C:/Study/shared-skills/.tmp/test-design-review-stage4/check_skill_md.py`：

```python
import pathlib
import re
import subprocess

REPO = "C:/Study/shared-skills"
REL = "plugin/skills/test-case-design/SKILL.md"

H6 = "## 第 6 步：自检与独立复查"
SUBS = [
    "### 机械核对与变更材料",
    "### 派独立复查子代理",
    "### 处理复查结果与写入覆盖率",
    "### 改后回归、条件复检与完成判据",
    "### 汇报并进入第 7 步",
]

OLD_PHRASES = [
    "这一轮过、下一轮不过",
    "冒号后面这一整行",
    "两种交付",
    "装工具链",
    "覆盖率计算留在主流程自己做",
    "把六份测评方案的路径与下面四段要查的问题交给它",
    "只数命令行参数、文本原样抄在引号里的用例不必过这一条",
    "## 第 6 步：自检\n",
    "`scripts/` 下只剩 `check_docs.py`",
]

NEED_IN_STEP6 = [
    "numbering.json",
    "git status --porcelain",
    "B0",
    "HEAD~1",
    "git ls-tree",
    "git rev-parse HEAD",
    "amend",
    "push",
    "空表",
    "check_docs.py",
    "--rules",
    "scan-legacy",
    "--keyword",
    "未命中",
    "prefilter",
    "--basis",
    "prefilter.txt",
    "--base",
    "--head HEAD",
    "rules.txt",
    "diff.txt",
    "== 变更条目 ==",
    "== 未归入条目的变更 ==",
    "== 引用旧条目编号清单 ==",
    "== diff 文本 ==",
    '"shared-skills:criteria-checker"',
    "model: sonnet",
    "随机器而异",
    "references/review-criteria.md",
    "references/文档模板.md",
    "references/覆盖率与完成准则.md",
    "第三节",
    "不作判错依据",
    "basis-",
    "测试项源码路径",
    "变更与范围材料",
    "范围说明",
    "首轮全量",
    "窄范围复检",
    "判据核对通过",
    "改法要点",
    "误报",
    "DEC",
    "issue",
    "测试策略摘要",
    "覆盖关系",
    "覆盖率自检",
    "至多 1 次",
    "至多 2 次",
    "> 10",
    "缺路径",
    "判据文件格式不支持核对",
    "插件安装目录",
    "- [ ]",
    "不停顿",
]

FORBID_NAMES = [
    "initial_done", "table_current", "touched_cov", "recheck_used",
    "cov_recheck_used", "invalid_retry_used", "input_retry_used", "dispatch_kind",
]


def main():
    new_text = pathlib.Path(REPO, REL).read_text(encoding="utf-8")
    old_text = subprocess.check_output(
        ["git", "-C", REPO, "show", "HEAD:" + REL]
    ).decode("utf-8")

    for p in OLD_PHRASES:
        assert p not in new_text, "残留旧口径文字：" + p

    i6 = new_text.index(H6)
    i7 = new_text.index("## 第 7 步：终检")
    assert new_text.count(H6) == 1 and i6 < i7
    seg = new_text[i6:i7]

    found_subs = [l for l in seg.splitlines() if l.startswith("### ")]
    assert found_subs == SUBS, "第 6 步 5 个小节标题或顺序不符：%r" % found_subs
    assert "- 要回答：" not in seg and "- 合格：" not in seg, "第 6 步不得含判据正文"

    for s in NEED_IN_STEP6:
        assert s in seg, "第 6 步缺要素：" + s
    for name in FORBID_NAMES:
        assert name not in seg, "第 6 步出现内部状态变量名：" + name
    assert not re.search(r"(?<![A-Za-z0-9])S(?:10|[0-9])(?![0-9])", seg), "出现 S0~S10 状态代号"

    # 非白名单原行必须逐行保留（覆盖两张禁用词表与第 6 步以外全部行）
    old_lines = old_text.splitlines()
    new_set = set(new_text.splitlines())
    allowed_old = {56} | set(range(110, 123)) | {126, 208}
    assert len(old_lines) >= 209, "旧文件行数异常"
    for idx, line in enumerate(old_lines):
        if idx not in allowed_old:
            assert line in new_set, "第 %d 行被非预期改动：%r" % (idx + 1, line[:60])
    assert any(l.startswith(old_lines[126]) for l in new_text.splitlines()), "第 127 行原内容未完整保留"
    assert "`scripts/` 下有 `check_docs.py` 与 `review_prep.py`" in new_text
    assert "第 6 步结束到第 7 步没有再改六份文档时" in new_text
    assert "| 6 | 自检与独立复查：" in new_text

    print("OK SKILL.md checks")


if __name__ == "__main__":
    main()
```

- [ ] **Step 5: 跑 `SKILL.md` 静态校验**

Run: `python -B C:/Study/shared-skills/.tmp/test-design-review-stage4/check_skill_md.py`
Expected: 退出码 0，输出 `OK SKILL.md checks`；若报「第 6 步缺要素」或「非预期改动」，回到 Step 2/3 按 Spec 4.10 补齐或还原该行，不改宽断言。

- [ ] **Step 6: 跑样本、`--rules` 与链接检查**

Run:
```bash
python -B C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py C:/Study/shared-skills/evals/test-case-design/test-case-design
python -B C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py --rules
python -B C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/test-case-design
```
Expected: 三条退出码均为 0；第一条含 `共 0 处错误，0 处提示。`（证明改后的 `SKILL.md` 仍能正确解析两张禁用词表）；第二条含 `【第 6 步机械检查新增】`；第三条含 `没有坏链`。

### Task 4: `文档模板.md` 与 `覆盖率与完成准则.md` 指向与分工同步

**Files:**
- Modify: `plugin/skills/test-case-design/references/文档模板.md`（仅第 109、116–119 行）
- Modify: `plugin/skills/test-case-design/references/覆盖率与完成准则.md`（仅第 3、81、83、85、87、95 行）
- Test（临时脚本，最后删除）: `.tmp/test-design-review-stage4/check_refs.py`

**Interfaces:**
- Consumes: Task 1 已建好的同目录文件 `review-criteria.md`（供 `文档模板.md` 的 `[review-criteria](review-criteria.md)` 链接指向）；Spec「逐处改动」第 3、4 节（376–394 行）。
- Produces: `文档模板.md` 第四节各栏只写栏位填法并指向 `review-criteria.md`，第 121–135 行覆盖率自检表说明原样不动；`覆盖率与完成准则.md` 第四节写清子代理算/判、主流程按结果段写表与按缺口回改的分工，供 Task 3 `SKILL.md` 与 Task 1 `review-criteria.md` 的引用口径一致。

- [ ] **Step 1: Edit `文档模板.md` 第 109、116–119 行**

先 Read `文档模板.md` 第 109–120 行取逐字原文，做 5 次独立 Edit（每次 `old_string` 取该行内唯一片段）：

1. 第 109 行：
   - old: `每条用例写这几栏：`
   - new: `每条用例写这几栏：判据复查的口径统一见 [review-criteria](review-criteria.md)，这里只写各栏怎么填。`
2. 第 116 行：`old_string` 取从 `抄进来的只是预判，和事实往往不相符。**前置条件` 起到该行行末的完整原文；`new_string` 只写 `抄进来的只是预判，和事实往往不相符。`。（注意前导 `**` 属于被删的「前置条件、测试数据与夹具只放……」加粗开头，必须一起删，删完行末无多余 `*`。）
3. 第 117 行：`old_string` 取从 `写成转述，摆出来的每一句都不一样。**指代要写死**` 起到该行行末的完整原文；`new_string` 只写 `写成转述，摆出来的每一句都不一样。`。
4. 第 118 行：`old_string` 取从 `整份的字节数就少 3。**第四条：判据要判` 起到该行行末的完整原文；`new_string` 只写 `整份的字节数就少 3。`。（`**第四条` 前面的 `**` 一并删去。）
5. 第 119 行：`old_string` 取从「判的人要拿到哪几样东西。」后面的 `**落在` 起（含紧接的 `` `要读执行过程` `` 那一整段开头）到该行行末的完整原文；`new_string` 只写 `判的人要拿到哪几样东西。`。

不动第 121–135 行与文档内所有表格。

- [ ] **Step 2: Edit `覆盖率与完成准则.md` 第 3、81、83 行**

先 Read `覆盖率与完成准则.md` 第 1–4、80–96 行，做 3 次 Edit：

1. 第 3 行末句：
   - old: `主流程第 6 步（自检）按本文判。`
   - new: ``第 6 步由独立复查子代理按本文计算覆盖率、按第四节判是否达到完成准则要求，主流程把子代理算出的 N、T、C 写入「覆盖率自检」表，并按子代理指出的缺口回第 4 步补用例或处理不可行项（判据见 `review-criteria.md`）。``
2. 第 81 行标题：
   - old: `## 四、够不够的自检`
   - new: `## 四、覆盖率的计算、判定与写入`
3. 第 83 行段末补衔接句：
   - old: `本文只管覆盖率这一部分。`
   - new: `本文只管覆盖率这一部分。第 6 步中由独立复查子代理按这一口径核对测试策略摘要里声明的完成准则要求，主流程不重复判定。`

（每次替换前确认 `old_string` 在该文件只出现一次；第 1、3 条若意外不唯一则带上前一句尾部各 10 字作上下文。）

- [ ] **Step 3: Edit `覆盖率与完成准则.md` 第 85、87、95 行（整行替换）**

用 Edit 把这三行各自整行替换为下列精确文本（替换前 Read 取原行作 `old_string`）：

- 第 85 行新文本：
  ```markdown
  **覆盖率怎么算**：由独立复查子代理按第一节的式子，用第二节里该技术那一行的 N、T 定义算。先数出这门技术（这一档）识别出的测试覆盖项总数，作 T（核对第二节该技术那一行的算式），再数出其中已被测试用例覆盖到的数量，作 N；两者相除得 C。主流程不自算，只按子代理返回的结果段把 N、T、C 写进表。
  ```
- 第 87 行新文本：
  ```markdown
  **够不够怎么判**：第 6 步由独立复查子代理拿 C 与完成准则里要求的覆盖率比，并在不符合项中给出缺口覆盖项与改法要点；主流程按子代理指出的缺口回第 4 步补用例或处理不可行项。低于要求时，缺哪些覆盖项，看测试用例规格说明末尾「覆盖项 ↔ 用例」对应表里留空的行——空着的行就是还没有用例覆盖的覆盖项（见[文档模板](文档模板.md)第八节；对应表在测评方案里已有，直接读对应表核对）；这些覆盖项要么补上覆盖它们的用例，要么按第一节的规矩当不可行项处理。
  ```
- 第 95 行新文本：
  ```markdown
  **算完的数落在哪**：子代理算出的 N、T、C 与这门技术的完成准则要求写进测试用例规格说明的「覆盖率自检」那一块（见[文档模板](文档模板.md)第四节），一行一门选定的技术，由主流程按子代理返回的结果段写入；T 与算式的核对、C 与完成准则要求的比较都由子代理完成，主流程不重复核算式或判定达标。表怎么填、每栏写什么，那一节里写着。
  ```

- [ ] **Step 4: 写 `check_refs.py` 独立行级核对脚本**

用 Write 创建 `C:/Study/shared-skills/.tmp/test-design-review-stage4/check_refs.py`（期望值独立写在脚本里，用来核对 Edit 结果，不从被改文件反推期望）：

```python
import pathlib
import subprocess

REPO = pathlib.Path("C:/Study/shared-skills")
TPL = REPO / "plugin/skills/test-case-design/references/文档模板.md"
COV = REPO / "plugin/skills/test-case-design/references/覆盖率与完成准则.md"

KEEP_TPL = {
    116: "抄进来的只是预判，和事实往往不相符。",
    117: "写成转述，摆出来的每一句都不一样。",
    118: "整份的字节数就少 3。",
    119: "判的人要拿到哪几样东西。",
}

EXPECTED_COV = {
    3: "第 6 步由独立复查子代理按本文计算覆盖率、按第四节判是否达到完成准则要求，主流程把子代理算出的 N、T、C 写入「覆盖率自检」表，并按子代理指出的缺口回第 4 步补用例或处理不可行项（判据见 `review-criteria.md`）。",
    81: "## 四、覆盖率的计算、判定与写入",
    83: "本文只管覆盖率这一部分。第 6 步中由独立复查子代理按这一口径核对测试策略摘要里声明的完成准则要求，主流程不重复判定。",
    85: "**覆盖率怎么算**：由独立复查子代理按第一节的式子，用第二节里该技术那一行的 N、T 定义算。先数出这门技术（这一档）识别出的测试覆盖项总数，作 T（核对第二节该技术那一行的算式），再数出其中已被测试用例覆盖到的数量，作 N；两者相除得 C。主流程不自算，只按子代理返回的结果段把 N、T、C 写进表。",
    87: "**够不够怎么判**：第 6 步由独立复查子代理拿 C 与完成准则里要求的覆盖率比，并在不符合项中给出缺口覆盖项与改法要点；主流程按子代理指出的缺口回第 4 步补用例或处理不可行项。低于要求时，缺哪些覆盖项，看测试用例规格说明末尾「覆盖项 ↔ 用例」对应表里留空的行——空着的行就是还没有用例覆盖的覆盖项（见[文档模板](文档模板.md)第八节；对应表在测评方案里已有，直接读对应表核对）；这些覆盖项要么补上覆盖它们的用例，要么按第一节的规矩当不可行项处理。",
    95: "**算完的数落在哪**：子代理算出的 N、T、C 与这门技术的完成准则要求写进测试用例规格说明的「覆盖率自检」那一块（见[文档模板](文档模板.md)第四节），一行一门选定的技术，由主流程按子代理返回的结果段写入；T 与算式的核对、C 与完成准则要求的比较都由子代理完成，主流程不重复核算式或判定达标。表怎么填、每栏写什么，那一节里写着。",
}


def old_lines(rel):
    out = subprocess.check_output(
        ["git", "-C", str(REPO), "show", "HEAD:" + rel]
    )
    return out.decode("utf-8").splitlines()


def check_tpl():
    old = old_lines("plugin/skills/test-case-design/references/文档模板.md")
    text = TPL.read_text(encoding="utf-8")
    new = text.splitlines()
    assert len(new) == len(old), "文档模板总行数不应变化"
    assert new[:108] == old[:108], "第 1–108 行不得改动"
    assert new[108] == (
        "每条用例写这几栏：判据复查的口径统一见 [review-criteria](review-criteria.md)，这里只写各栏怎么填。"
    )
    assert new[109:115] == old[109:115], "第 110–115 行不得改动"
    for ln, tail in KEEP_TPL.items():
        src = old[ln - 1]
        pos = src.find(tail)
        assert pos != -1, "原第 %d 行找不到保留锚点" % ln
        assert new[ln - 1] == src[:pos + len(tail)], "第 %d 行保留文本不符" % ln
        assert new[ln - 1].count("**") % 2 == 0, "第 %d 行加粗符号不成对" % ln
    assert new[119:] == old[119:], "第 120 行起（含第 121–135 行）不得改动"

    for bad in ("不把回复里的措辞当判据", "别把判这条预期结果用不上的动作", "指代要写死",
                "第四条：判据要判", "两个取值都指行为与产物", "可有可无的附带动作",
                "别把可有可无的附带动作"):
        assert bad not in text, "文档模板残留判据正文句：" + bad
    print("OK 文档模板.md")


def check_cov():
    old = old_lines("plugin/skills/test-case-design/references/覆盖率与完成准则.md")
    text = COV.read_text(encoding="utf-8")
    new = text.splitlines()
    assert len(new) == len(old), "覆盖率文档总行数不应变化"
    changed = {2, 80, 82, 84, 86, 94}
    for idx in range(len(old)):
        if idx not in changed:
            assert new[idx] == old[idx], "第 %d 行不得改动" % (idx + 1)
    prefix3 = old[2][:old[2].index("主流程第 6 步（自检）按本文判。")]
    expected = dict(EXPECTED_COV)
    expected[3] = prefix3 + EXPECTED_COV[3]
    for ln, want in expected.items():
        assert new[ln - 1] == want, "覆盖率第 %d 行与期望不符" % ln

    for bad in ("主流程第 6 步（自检）按本文判", "表还没写进文档时", "先照第二节的算式把 T 核一遍",
                "主流程自算", "主流程自检覆盖率"):
        assert bad not in text, "覆盖率文档残留旧口径：" + bad
    print("OK 覆盖率与完成准则.md")


if __name__ == "__main__":
    check_tpl()
    check_cov()
```

- [ ] **Step 5: 跑行级核对与链接检查**

Run:
```bash
python -B C:/Study/shared-skills/.tmp/test-design-review-stage4/check_refs.py
python -B C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/test-case-design
```
Expected: 第一条退出码 0，输出 `OK 文档模板.md` 与 `OK 覆盖率与完成准则.md`（自动证明第 121–135 行及两文件其余行逐字未动）；第二条退出码 0，含 `没有坏链`（`[review-criteria](review-criteria.md)` 链接已解析有效）。

### Task 5: `criteria-checker.md` 与 `coding-workflow/SKILL.md` 定点改动

**Files:**
- Modify: `plugin/agents/criteria-checker.md`（第 15、16 行替换，第 64 行后插入 1 行）
- Modify: `plugin/skills/coding-workflow/SKILL.md`（删第 77 行，改第 207 行）
- Test（临时脚本，最后删除）: `.tmp/test-design-review-stage4/check_agent_cw.py`

**Interfaces:**
- Consumes: Spec 3.5（144–150 行）与「逐处改动」第 5、6 节（396–404 行）；已核对的现文件第 15–16、64–66 行与 `coding-workflow/SKILL.md` 第 76–78、207 行原文。
- Produces: `criteria-checker` 第 1、2 输入项接受一份或多份由调用方指定的文档，返回格式支持「判据文件要求时附计算结果段、没写就不输出」；`coding-workflow` 测评阶段取消「用户确认设计文档」停顿点、设计文档写完后直接落成与跑测。两者其余契约不动。

- [ ] **Step 1: Edit `plugin/agents/criteria-checker.md` 三处**

先 Read 第 13–18 行与第 62–66 行，做 3 次 Edit：

1. `old_string`: ``1. 被审文档。`` → `new_string`: ``1. 被审文档（一份或多份）。``（`old_string` 写不带反引号的纯文本 `1. 被审文档。`，该行全文精确相等且唯一。）
2. `old_string`（第 16 行整行）：``2. 判据文件：本层 `criteria.md`；目标语言在 `language-idioms/references/` 有对应判据文件时一并给出。``
   `new_string`：`2. 判据文件（一份或多份，由调用方指定）。`
3. 在第 64 行之后插入新列表项（紧跟第 64 行下一行，原第 65 行空行与第 66 行「禁令」行保持在其后）：
   - `old_string`（第 64 行整行）: ``- 全部符合时只回一行：`判据核对通过`（无句号、无其它字）。``
   - `new_string`（两行，中间换行无空行）:
     ```markdown
     - 全部符合时只回一行：`判据核对通过`（无句号、无其它字）。
     - 判据文件要求返回计算结果段时，按该判据文件的格式附在末尾（4 行块之后／`判据核对通过` 之后）；判据文件没写就不输出。
     ```

不改 frontmatter（含 `description`）、第 3/4 输入项、第 55 行「不加开头说明与结尾总结」与「禁令」行。

- [ ] **Step 2: Edit `plugin/skills/coding-workflow/SKILL.md` 两处**

先 Read 第 75–80 行与第 205–208 行，做 2 次 Edit：

1. 删流程图测评分支下的「用户确认设计文档」行：

`old_string`（共三行，每行开头均为原文件里的 3 个半角空格）：
```text
   ├── 测评阶段（有测评且选择进行时）：shared-skills:test-case-design
   │     → 用户确认设计文档
   │     → 测试项是技能、规则等给模型使用的内容：/skill-upper 落成与跑测
```

`new_string`（共两行，即上面去掉中间那行后的结果）：
```text
   ├── 测评阶段（有测评且选择进行时）：shared-skills:test-case-design
   │     → 测试项是技能、规则等给模型使用的内容：/skill-upper 落成与跑测
```
2. 第 207 行改前缀：
   - old: `3. 设计文档经用户确认后落成与跑测：`
   - new: `3. 设计文档写完后直接落成与跑测：`
   （冒号后 `测试项是技能、规则等给模型使用的内容时……` 一字不动；开发阶段「用户批准」、第 76 行测评阶段标题、第 78–79 行分流与交付前 `skill-judge` 均不动。）

- [ ] **Step 3: 写 `check_agent_cw.py` 精确逐行断言脚本**

用 Write 创建 `C:/Study/shared-skills/.tmp/test-design-review-stage4/check_agent_cw.py`：

```python
import pathlib
import subprocess

REPO = "C:/Study/shared-skills"
AGENT = "plugin/agents/criteria-checker.md"
CW = "plugin/skills/coding-workflow/SKILL.md"


def lines_of(rel):
    old = subprocess.check_output(
        ["git", "-C", REPO, "show", "HEAD:" + rel]
    ).decode("utf-8").splitlines()
    new = pathlib.Path(REPO, rel).read_text(encoding="utf-8").splitlines()
    return old, new


def main():
    old, new = lines_of(AGENT)
    assert len(new) == len(old) + 1, "criteria-checker.md 行数应净增 1"
    assert new[:14] == old[:14], "第 1–14 行（含 frontmatter）不得改动"
    assert new[14] == "1. 被审文档（一份或多份）。"
    assert new[15] == "2. 判据文件（一份或多份，由调用方指定）。"
    assert new[16:64] == old[16:64], "第 17–64 行不得改动（含第 55、64 行）"
    assert new[64] == (
        "- 判据文件要求返回计算结果段时，按该判据文件的格式附在末尾"
        "（4 行块之后／`判据核对通过` 之后）；判据文件没写就不输出。"
    )
    assert new[65:] == old[64:], "原第 65 行起（空行与禁令行）须原样顺移保留"
    print("OK criteria-checker.md")

    old, new = lines_of(CW)
    assert len(new) == len(old) - 1, "coding-workflow/SKILL.md 行数应净减 1"
    assert new[:76] == old[:76], "第 1–76 行不得改动"
    assert old[76] == "   │     → 用户确认设计文档"
    assert new[76] == old[77], "新第 77 行应为原第 78 行分流文字"
    assert new[77:205] == old[78:206], "第 78–205 行不得改动"
    assert new[205] == (
        "3. 设计文档写完后直接落成与跑测：测试项是技能、规则等给模型使用的内容时，"
        "由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`。"
    )
    assert new[206:] == old[207:], "新第 207 行起（对应原第 208 行起）不得改动"
    print("OK coding-workflow/SKILL.md")


if __name__ == "__main__":
    main()
```

脚本直接按下标逐段比对（0 基下标：`new[:14]` 是第 1–14 行，`new[64]` 是新插入的第 65 行），不依赖 `difflib` 对相邻改动行的分块合并；若断言失败，回到 Step 1/2 修正文件内容，不放宽断言。

- [ ] **Step 4: 跑精确 diff 断言与链接检查**

Run:
```bash
python -B C:/Study/shared-skills/.tmp/test-design-review-stage4/check_agent_cw.py
python -B C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow
```
Expected: 第一条退出码 0，输出 `OK criteria-checker.md` 与 `OK coding-workflow/SKILL.md`；第二条退出码 0，含 `没有坏链`。

### Task 6: 版本号 `1.46.12` 与阶段最终静态验证、临时目录清理

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`（仅 `"version"`）
- Modify: `.claude-plugin/marketplace.json`（仅 `"version"`）
- Test（临时脚本，最后删除）: `.tmp/test-design-review-stage4/check_final.py`

**Interfaces:**
- Consumes: Task 1–5 全部已落盘的改动；`checks/verify.d/70-version-consistency.sh`、`test_numbering.py`、样本目录 `evals/test-case-design/test-case-design`。
- Produces: 两处清单版本号一致为 `"1.46.12"`，满足交付前插件版本一致要求；阶段 4 静态验证全过的工作区，供 Task 7 `skill-judge` 复查。

- [ ] **Step 1: 抬两处 JSON 版本号到 `1.46.12`**

先 Read `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`（前 12 行即可），分别用 Edit 把 `"version": "1.46.11"` 替换为 `"version": "1.46.12"`（两文件中该串均只出现 1 次）。其它字段、顺序、缩进不动。

- [ ] **Step 2: 写最终综合检查脚本 `check_final.py`**

用 Write 创建 `C:/Study/shared-skills/.tmp/test-design-review-stage4/check_final.py`：

```python
import json
import pathlib
import re
import subprocess

REPO = pathlib.Path("C:/Study/shared-skills")
DRIVE = re.compile(r"(?<![A-Za-z0-9+.-])[A-Za-z]:[\\/](?![\\/])")

CHANGED_10 = [
    "plugin/skills/test-case-design/references/review-criteria.md",
    "plugin/skills/test-case-design/scripts/check_docs.py",
    "tests/test-case-design/test_check_docs.py",
    "plugin/skills/test-case-design/SKILL.md",
    "plugin/skills/test-case-design/references/文档模板.md",
    "plugin/skills/test-case-design/references/覆盖率与完成准则.md",
    "plugin/agents/criteria-checker.md",
    "plugin/skills/coding-workflow/SKILL.md",
    "plugin/.claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
]

STRICT_PLUGIN = [
    "plugin/skills/test-case-design/references/review-criteria.md",
    "plugin/skills/test-case-design/SKILL.md",
    "plugin/skills/test-case-design/references/文档模板.md",
    "plugin/skills/test-case-design/references/覆盖率与完成准则.md",
    "plugin/agents/criteria-checker.md",
    "plugin/skills/test-case-design/scripts/check_docs.py",
]

FEATURE_PHRASES = [
    "这一轮过、下一轮不过", "冒号后面这一整行", "装工具链",
    "两种交付", "指代要写死", "覆盖率计算留在主流程自己做",
]

IN_CRITERIA_ONLY = [
    "这一轮过、下一轮不过", "冒号后面这一整行", "装工具链", "两种交付",
]


def main():
    # 1. 版本号两处一致且为 1.46.12
    v1 = json.loads((REPO / "plugin/.claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
    m = json.loads((REPO / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    plugins = m.get("plugins", m)
    if isinstance(plugins, dict):
        vs = [v.get("version") for v in plugins.values() if isinstance(v, dict) and "version" in v]
    else:
        vs = [p.get("version") for p in plugins if isinstance(p, dict) and "version" in p]
    assert v1 == "1.46.12", "plugin.json 版本号不是 1.46.12：%r" % v1
    assert "1.46.12" in vs, "marketplace.json 插件版本号未抬到 1.46.12：%r" % vs

    # 2. 判据唯一来源：除 review-criteria.md 外其它 .md 不含特征判据句；判据文件本身包含迁入内容
    tcd_dir = REPO / "plugin/skills/test-case-design"
    for md in tcd_dir.rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        if md.name != "review-criteria.md":
            for ph in FEATURE_PHRASES:
                assert ph not in text, "判据正文泄漏到 %s：%s" % (md, ph)
    crit_text = (REPO / CHANGED_10[0]).read_text(encoding="utf-8")
    for ph in IN_CRITERIA_ONLY:
        assert ph in crit_text, "review-criteria.md 漏迁关键内容：" + ph

    # 3. 字符与路径卫生
    for rel in CHANGED_10:
        text = (REPO / rel).read_text(encoding="utf-8")
        assert not any(ord(ch) > 0xFFFF for ch in text), rel + " 含非 BMP 字符"
        assert "\ufe0f" not in text, rel + " 含 U+FE0F"
        assert ".scratch/test-design-review" not in text, rel + " 含本需求 scratch 痕迹"
    for rel in STRICT_PLUGIN:
        text = (REPO / rel).read_text(encoding="utf-8")
        assert ".scratch" not in text, rel + " 含 .scratch 字样"
        assert not DRIVE.search(text), rel + " 含盘符路径：" + repr(DRIVE.findall(text)[:3])

    # 4. git status 白名单（不允许清单外文件被改动或新增）
    raw = subprocess.check_output(
        ["git", "-C", str(REPO), "-c", "core.quotepath=false", "status", "--porcelain", "-z"]
    ).decode("utf-8")
    paths = set()
    parts = [p for p in raw.split("\0") if p]
    idx = 0
    while idx < len(parts):
        entry = parts[idx]
        status, path = entry[:2], entry[3:]
        paths.add(path)
        if status[0] in ("R", "C") or status[1] in ("R", "C"):
            idx += 1
            if idx < len(parts):
                paths.add(parts[idx])
        idx += 1

    allowed = set(CHANGED_10) | {
        ".scratch/test-design-review/stages/stage-plan-4.md",
        ".scratch/coding-workflow-skill-judge-stage/requirements.md",
        ".scratch/coding-workflow-skill-judge-stage/stages/stage-design-3.md",
    }
    unexpected = {p for p in paths if p not in allowed and not p.startswith(".superpowers/")}
    assert not unexpected, "出现清单外改动或新文件：%r" % sorted(unexpected)
    missing = set(CHANGED_10) - paths
    assert not missing, "以下应改文件未出现在改动列表里：%r" % sorted(missing)

    print("OK final checks")


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: 跑全部脚本测试、样本回归、版本一致性脚本与链接检查**

Run:
```bash
python -B C:/Study/shared-skills/tests/test-case-design/test_check_docs.py
python -B C:/Study/shared-skills/tests/numbering-manager/test_numbering.py
python -B C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py C:/Study/shared-skills/evals/test-case-design/test-case-design
python -B C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py --rules
bash C:/Study/shared-skills/checks/verify.d/70-version-consistency.sh
python -B C:/Study/shared-skills/.tmp/test-design-review-stage4/check_final.py
python -B C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/test-case-design
python -B C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow
```
Expected: 8 条命令全部退出码 0。其中：`test_check_docs.py` 首行 `跑 116 例`、末行 `全部通过`；`test_numbering.py` 输出 `Ran 76 tests` 与 `OK`；样本 `check_docs.py` 含 `共 0 处错误，0 处提示。`；`--rules` 含 `【第 6 步机械检查新增】`；`70-version-consistency.sh` 无版本不一致报错（两处同为 `1.46.12`）；`check_final.py` 输出 `OK final checks`；两条 `check_links.py` 均含 `没有坏链`。

- [ ] **Step 4: 清理临时验证目录并确认已删**

Run:
```bash
rm -rf C:/Study/shared-skills/.tmp/test-design-review-stage4
test ! -e C:/Study/shared-skills/.tmp/test-design-review-stage4 && echo "cleaned"
```
Expected: 输出 `cleaned`，退出码 0。临时脚本删除后仓库工作区不再有任何验证残留（`.tmp/` 本身保留，因其属其它任务也可共用的仓库忽略目录）。

### Task 7: 交付前 `skill-judge` 复查与修复

**Files:**
- 可能 Modify（仅当复查判为本次新引入问题时才改，且改前 Read 后用 Edit）：`plugin/skills/test-case-design/` 内文件、`plugin/skills/coding-workflow/SKILL.md` 及其 `references/` 内文件、`plugin/skills/numbering-manager/` 内文件；若新引入问题与 `criteria-checker` 输入契约的对接有关，优先在 `test-case-design` 侧修，不扩大 `plugin/agents/criteria-checker.md` 的既定 3 处范围（确需动它时在汇报中单独说明理由）。
- 不新建任何报告文件；`skill-judge` 问题清单只在对话里出。

**Interfaces:**
- Consumes: Task 6 已全过的阶段 4 工作区；`shared-skills:skill-judge` 技能判据；`.scratch/test-design-review/requirements.md` 第 22、33、107、148 行（`skill-judge` 选择与未挑中旧问题范围）。
- Produces: 无本次改动新引入问题的 `test-case-design`、`coding-workflow`、`numbering-manager` 技能包；版本号两处仍一致为 `1.46.12`；在对话里给出的复查与修复汇报。

- [ ] **Step 1: 通过 Skill 工具发起 `shared-skills:skill-judge` 并对三个技能包复查**

通过 `Skill` 工具调用 `skill: "shared-skills:skill-judge"`（只读 `SKILL.md` 文件不算发起）。加载后按「审查已有技能」与「怎么审」第 0～5 步，对下面三个目录逐个审（先校验 `SKILL.md` 存在；第 1 步按技能要求读包——`test-case-design` 的 `references/技术/` 等文件很多时，先完整读完 `SKILL.md` 与本次改动触及或引用的 `references/` 文件及全部 `scripts/*.py` 正文，其余未逐字读完的 `references/` 文件按 `skill-judge` 规则在报告结论里如实写明哪些没整份读、相关审查面按已读范围出结论，不谎称整包读完）：

- `C:/Study/shared-skills/plugin/skills/test-case-design`
- `C:/Study/shared-skills/plugin/skills/coding-workflow`
- `C:/Study/shared-skills/plugin/skills/numbering-manager`

每个技能目录先跑只读链接脚本并把输出作为面 6 证据引用：
`python -B C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py <技能目录>`
Expected: 退出码 0 且输出含 `没有坏链`（若因本次改动产生坏链，它本身就是本次新引入问题，Step 2 修掉）。

- [ ] **Step 2: 区分新引入问题与未挑中旧问题，修掉全部新引入问题**

对照 `.scratch/test-design-review/requirements.md` 第 33 行记录的 6 条未挑中旧问题（用户已选「先跳过」，只记录不修）：

- `test-case-design`：规则多处重复、`check_docs.py` 栏位常量与文档模板双份、单次实测叙事。
- `coding-workflow`：description 过糊、流程图与正文重复、测评项名不一致。

判定时以本次工作区 diff（`git -C C:/Study/shared-skills diff -- <文件>`）和 Task 1 新建文件为依据：由本次改动直接造成的错误（如链接写错、命令参数写错、分工前后矛盾、格式与脚本契约不符、删残留导致文字残缺、多余引用）才算「本次新引入」，逐条用 Read/Edit 修掉；上面 6 条旧问题里本次改动已经顺带消掉的部分在汇报里注明「已随本次改动消除」，尚未消掉的残余与未触及部分原样保留不修，只在对话报告里列出。`numbering-manager` 若报出的问题在阶段 3 改动范围（`ordered_refs` 剥离圆括号）之外且与本次阶段 4 改动无关，说明理由记录不修，不擅自扩大范围改无关逻辑。

- [ ] **Step 3: 修后复跑测试与复查，确认无本次新引入问题**

每改完一处先跑受影响检查；全部修完后再跑一次 `skill-judge` 复核已修项确认闭环。统一回归命令：

Run:
```bash
python -B C:/Study/shared-skills/tests/test-case-design/test_check_docs.py
python -B C:/Study/shared-skills/tests/numbering-manager/test_numbering.py
python -B C:/Study/shared-skills/plugin/skills/test-case-design/scripts/check_docs.py C:/Study/shared-skills/evals/test-case-design/test-case-design
bash C:/Study/shared-skills/checks/verify.d/70-version-consistency.sh
python -B C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/test-case-design
python -B C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/coding-workflow
python -B C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/numbering-manager
```
Expected: 全部退出码 0；`test_check_docs.py` 末行 `全部通过`；`test_numbering.py` 为 `OK`；样本含 `共 0 处错误，0 处提示。`；链接检查均为 `没有坏链`。若 Step 2 改过 `test-case-design/SKILL.md`，另确认未触碰两张禁用词表与 Task 3 已核对的第 6 步结构（重读改动段核对）。对 Step 2 修过的文件用 Python 检查无码点 > U+FFFF 字符与 `U+FE0F`。

- [ ] **Step 4: 在对话里汇报结果，不提交不推送**

向用户汇报：7 个任务完成情况与跑过的验证结果、`skill-judge` 复查结论（按 `skill-judge` 报告格式给出新引入问题的修复结果与剩余问题；本次新引入问题已修至为 0，未挑中旧问题按约定只记录列出、注明哪些已随本次消除）、两处版本号已为 `1.46.12`。不执行 `git add` / `git commit` / `git push`；同时提醒用户本地已有提交 `db4a564`（阶段 4 设计文档）尚未推送到远端（此前 `github.com:443` 连接超时），需要提交或补推时由用户明确要求后再做。
