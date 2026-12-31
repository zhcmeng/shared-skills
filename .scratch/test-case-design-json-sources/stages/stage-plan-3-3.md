# 实施子阶段 3-3 实施计划：覆盖率与完成准则及技术参考文档

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `plugin/skills/test-case-design/references/` 下的 `覆盖率与完成准则.md`、`技术选型与组合.md` 与 `技术/` 七份文件（共九份）从旧 Markdown 产出与旧风险口径改写到 JSON 口径（字段名、统一 100% 完成准则、各门 `T` 算式、`risk_level` 只用于有档位三门选档、算例注明产出照 JSON schema 写），并按设计「前置缺口」单独修掉 `流程.md` 第一节注里的旧完成准则口径一句。

**Architecture:** 按设计第 1～3 节逐文件改写：`覆盖率与完成准则.md` 保留四节骨架与 `C＝N÷T`、改写通则与四节口径及 `T` 算式表；`技术选型与组合.md` 把「测试策略摘要」栏与旧风险行改到 `models[].strategy` 与 `models[].risk_level`；七份技术文件改判定表产出写规则、边界值落 `Decision Basis.json`、三门选档句改 `risk_level`、每份 `## 五、算例` 加 JSON schema 注。`流程.md` 的旧口径句作为 3-2 补丁单独提交。

**Tech Stack:** Markdown 文档；不新增入库脚本；Python 3 标准库只用于执行时的文本与 JSON 自查命令。

**Spec:** `C:/Study/shared-skills/.scratch/test-case-design-json-sources/stages/stage-design-3-3.md`

**执行前必读的定稿与位置（沿设计的引用链收集）：**

- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/requirements.md` 的 `范围内` 节：`产出本体`、`通用特征`、`字段白名单`、`档位与值域`、`strategy 与 model_variant_of`、`risk_level`、`覆盖率 100%`、`判定表`、`状态转移`、`等价类`、`场景与分类树`、`组合`、`边界值`、`机械检查范围`（`子代理不做任何机械检查……主控制不自算覆盖率` 行）各行；`输入与取值范围` 节：`枚举与值域` 行；`改动项与改动边界` 节：`references/覆盖率与完成准则.md` 行、`references/技术选型与组合.md` 与 `references/技术/*.md` 行；`怎么算做完` 节：`字段与格式落实` 行。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节与 `维度` 表（整份不适用）。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束` 节、`模块清单与职责` 节 `参考文档` 行、`依赖方向` 节 `参考文档` 行、`架构原则与跨阶段约束` 节。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）。
- `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md` 的 `三、测试模型规格说明（Test Model Specification.json）`、`四、测试用例规格说明（Test Case Specification.json）`、`八、对应表与追溯`、`九、决策依据（Decision Basis.json）` 各节（3-1 已批准定稿的字段 schema 与填写口径；本计划只引用它写口径，不重抄字段表）。
- `C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md` 的 `二、建测试模型（TD1）`、`三、识别测试覆盖项（TD2）` 各节（3-2 已批准定稿的选档、完成准则与覆盖口径；Task 1 另按设计「前置缺口」改第一节注一句）。
- 现行待改文件：`C:/Study/shared-skills/plugin/skills/test-case-design/references/覆盖率与完成准则.md`（95 行）、`技术选型与组合.md`（213 行）、`技术/分类树方法.md`、`技术/判定表测试.md`、`技术/场景测试.md`、`技术/状态转移测试.md`、`技术/等价类划分.md`、`技术/组合测试.md`、`技术/边界值分析.md`。

## Global Constraints

- 改动范围：Task 1 只改 `C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md` 第一节注那一句（设计「前置缺口」的 3-2 补丁，单独本地提交）；Task 2～5 只改九份目标文件：`覆盖率与完成准则.md`、`技术选型与组合.md`、`技术/分类树方法.md`、`技术/判定表测试.md`、`技术/场景测试.md`、`技术/状态转移测试.md`、`技术/等价类划分.md`、`技术/组合测试.md`、`技术/边界值分析.md`。不改 `文档模板.md`、`文档示例.md`、`流程.md` 其余部分、`SKILL.md`、`review-criteria.md`、`异常处理.md`、`scripts/`、`numbering.json`、`README.md`、版本号文件；不新建入库文件。
- 内容依据：`stage-design-3-3.md` 为设计；字段名、类型、必填、枚举、白名单以 `requirements.md` 与 `文档模板.md` 为准；`技术选型与组合.md` 的 `models[].strategy` 3 键与 `models[].risk_level`、`边界值分析` 的 `boundary_method`、`判定表测试` 的 `rules[]` 5 键、`Decision Basis.json` 的 `model_decisions` 全部照 `文档模板.md` 第三节、第四节、第九节写，不另造字段名。
- 语言判据来源：本阶段补充技能清单里没有编码规范类技能，不指定外部语言判据来源。
- 补充技能：`mattpocock-skills:writing-for-agents`（阶段补充技能清单已确认）——写正文与注时参照它（平白、单一事实源、指向具体字段）。
- 文字规则：正文中文；键名、枚举、路径、命令原样保留（代码字面量放反引号内）；全文（含代码块）不得出现码点大于 U+FFFF 的字符与 U+FE0F；不使用 emoji；九份文档不出现具体环境名（`WSL2`、`Docker`、`本机 Windows`）与词表右列的 `被测对象`。
- 旧口径禁区（逐词检查，按设计与本计划各任务的检查脚本）：`覆盖率与完成准则.md` 不出现「栏」「覆盖率自检」「对应表」「覆盖项清单」「测试计划」「测试策略摘要」「可追溯性栏」「测试规格说明文档」「风险暴露级别」「按风险取子集」「子代理」及旧句「项目给的准则本身低于 100%」「不要求 100%」；`技术选型与组合.md` 不出现「测试策略摘要」「栏」「风险暴露级别」「按风险取子集」「高风险处要不要多导用例」「风险等级信息」，且 `risk_level` 只以 `` `models[].risk_level` `` 出现；七份技术文件不出现「测试规格说明文档」「可追溯性栏」「写进产出时，表头」「测试策略摘要」「覆盖率自检」与旧选档句「取哪一档由测试完成准则与风险级别决定」。
- 技术文件里描述本文档表格的「栏」字（算例表里「这一栏的取值」等）指本文档的表格列，不是产出字段名，保留不改（设计第 3.5 节）。
- 命令路径写全（`C:/Study/shared-skills/...` 绝对路径）；git 用 `git -C C:/Study/shared-skills`。
- 提交：每个任务一次本地普通提交，`git add` 只加本任务改的文件，中文提交信息，不 `--amend`、不 `push`、不加 `Co-Authored-By` 等署名。本子阶段各任务提交带 `--no-verify`：仓库的 pre-commit 钩子会跑 `checks/verify.d/90-test-case-design.sh`，其中 `tests/test-case-design/test_example.py` 仍按旧六节 Markdown 断言 `文档示例.md` 并调用旧 `check_docs.py`，在阶段 5 重写测试前必然失败；沿用 3-2 对同一钩子过期问题的裁定，提交时绕过钩子，并在本子阶段报告中注明；不得用它绕过其它仓库规则。
- 既有未跟踪目录与他会话改动不 `git add`：`.scratch/test-design-redesign/`、`.scratch/test-case-design-json-sources/` 下的设计/计划文件（由主流程在计划确认后单独提交）、他会话的 `.scratch/` 改动；任务提交只用显式路径，不用 `git add -A`。
- 无需求缺口；发现设计或需求缺口时停下报告，不自行补写。

## Review Focus

- 旧词残留：`覆盖率与完成准则.md`（栏、覆盖率自检、对应表、覆盖项清单、测试计划、子代理）或 `技术选型与组合.md`（测试策略摘要、栏、风险暴露级别、按风险取子集）或技术文件（测试规格说明文档、可追溯性栏、旧选档句）：每个任务各自查，Task 6 全量扫。
- `risk_level` 语境失当：写到覆盖项、用例、规程或无档位四门模型上，或 `技术选型与组合.md` 里不以 `` `models[].risk_level` `` 出现：Task 2、3、4、5 各自查，Task 6 再扫。
- `T` 算式与 `文档模板.md` 的 `E`/`P` 口径不一致（边界值二值/三值点集、状态转移四档、判定表可行规则条数、组合四档）：Task 2 核对表中数字与算式，Task 6 复扫关键串。
- 七份技术文件漏加算例注、加错位置（场景测试两个示例只加一次、放 `## 五、算例` 导语段末尾）或注中链接相对路径写错：Task 4、5 自检，Task 6 全量核。
- 改写时删掉原文仍要保留的信息（`100%` 立场段、不可行项口径、各技术内容）或引入非 BMP/U+FE0F、具体环境名、`被测对象`、断链：每个任务自查，Task 6 全量扫。

---

### Task 1: 3-2 补丁：`流程.md` 第一节注的旧完成准则口径

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: 设计 `stage-design-3-3.md` 的「前置缺口：`流程.md` 第一节注里的旧完成准则口径（不属本设计九份文件）」节；`requirements.md` 的 `references/覆盖率与完成准则.md` 行。
- Produces: `流程.md` 第一节注的覆盖率口径句统一为「统一按所选档位全部可行覆盖项 100%，不设低于 100% 的档内子集档」；此句改动单独提交，后续任务不再改 `流程.md`。

- [ ] **Step 1: 改 `流程.md` 第一节注的最后一句**

  用 Edit 把这一句：
  `所需的测试覆盖率由技能自己定，项目已有测试计划的照计划取，没有的按默认口径取 100%。`
  换成：
  `所需的测试覆盖率由技能自己定：统一按所选档位全部可行覆盖项 100%，不设低于 100% 的档内子集档。`
  其余文字与注释一字不动。

- [ ] **Step 2: 运行自查**

  Run:
  ```bash
  python -X utf8 - <<'PY'
  from pathlib import Path
  p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md")
  t = p.read_text(encoding="utf-8")
  assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
  assert "项目已有测试计划的照计划取" not in t
  assert "没有的按默认口径取 100%" not in t
  assert "统一按所选档位全部可行覆盖项 100%" in t
  assert "不设低于 100% 的档内子集档" in t
  print("task 1 check ok")
  PY
  git -C C:/Study/shared-skills diff --stat -- C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md
  ```
  Expected: `task 1 check ok`；diff 只显示 1 个文件、1 处插入、1 处删除。

- [ ] **Step 3: 提交**

  ```bash
  git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md
  git -C C:/Study/shared-skills commit --no-verify -m "docs(test-case-design): 流程第一节注统一覆盖率口径为所选档位 100%" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md
  ```

---

### Task 2: 改写 `覆盖率与完成准则.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/覆盖率与完成准则.md`
- Test: 无测试文件；用 Step 5 的 Python 自查命令

**Interfaces:**
- Consumes: 设计 `stage-design-3-3.md` 第 1 节（1.1～1.5）；`文档模板.md` 第四节；`requirements.md` 的 `覆盖率 100%`、`risk_level`、`等价类`、`边界值`、`组合`、`状态转移`、`场景与分类树`、`判定表` 各行。
- Produces: 改写后的 `覆盖率与完成准则.md`（四节骨架保留，开头段、通则、分母速查、`T` 算式表、三节、四节全部换成 JSON 口径）；后续任务只引用本文件中的统一 100% 口径与 `T` 算式表，不再改本文件。

- [ ] **Step 1: 改写开头段与 `一、通则`**

  开头段（第 3 行）后半段改写为：
  「覆盖率的口径、两层 100% 检查与 `N`、`T`、`C` 的数值由 `scripts/check_docs.py` 按本文计算并通过脚本报告给出，`N`、`T`、`C` 不写进六个 JSON（见[文档模板](文档模板.md)第四节）；主流程不自算覆盖率，按脚本报告指出的缺口回第 4 步补用例或按第一节处理不可行项；语义复查只审 `risk_level` 与所选档位是否相符（判据 `5.4`，见 `review-criteria.md`）。」
  第一句「本文讲覆盖率怎么算、算到什么程度算够。」与中间「每门技术自己的覆盖率定义与各档要求……逐门的细节与算例仍在各技术文件里。」保留；删去「第 6 步由独立复查子代理按本文计算覆盖率……写入『覆盖率自检』表……」整段旧说法。

  `一、通则` 按下面逐条改：

  - 公式 `C＝N÷T` 保留；C 定义行保留；N、T 定义行改成：
    `——N：已执行测试用例所覆盖的测试覆盖项的数量（已被测试用例覆盖的可行测试覆盖项数量，`coverage_map[]` 里 `tc_refs` 非空的可行 TCOV 条数）；`
    `——T：由测试设计技术识别的可行测试覆盖项总数量；判定表为可行判定规则的条数（不可行规则不导 TCOV），其余六门为该档期望全集（`E` 或边界值点值全集 `P`）的元素数减不可行 TCOV 条数。`
  - 「已执行」口径注改成：「注：N 这条的定义用的是「已执行」这个口径，各技术文件第四节也沿用这个说法；第二节的速查表统一写成「被测试用例覆盖的」。本技能不含测试执行（管到用例与规程产完为止），自检时一律按 `coverage_map[].tc_refs` 非空计数，两者在本技能里是一回事，见第四节。」
  - 两段不可行项段落改成：
    「在每项覆盖率的计算中，可能存在若干不可行的测试覆盖项。如果能证明一个测试覆盖项无法被执行，或无法被测试用例覆盖，则应将其定义为不可行。在定义测试覆盖率计算方法时，应明确是计入还是剔除这些不可行项；本技能一律将它们从 T 里剔除。」
    「不可行项的原因随产出交付：写在 `Test Case Specification.json` 的 `coverage_items[]` 里，`infeasible_reason` 写非空理由（可行写 `""`），对应的 `coverage_map[]` 行 `tc_refs` 写 `[]`。`tc_refs` 为 `[]` 而 `infeasible_reason` 为 `""` 的是可行但还没有用例覆盖的覆盖项，由机械检查报出；两种空数组靠 `infeasible_reason` 区分，不另设状态字段。」
    删去「该选择通常记录在测试计划中」「写进测试覆盖项清单的『描述』栏」「对应表里这一条那一格写『不可行』」旧说法。
  - 「这三个量在本技能里从哪儿数」整段改成：
    「**这三个量在本技能里从哪儿数。** 口径见上面关于「已执行」的注。三样各有各的数法：
    ——T 数的是**该技术（这一档）识别出来的可行覆盖项条数**：按第二节算式得该档期望全集 `E` 或点值全集 `P` 的元素数，减去不可行 TCOV 条数；判定表是可行规则的条数（不可行规则不导 TCOV）。各门算式见第二节。
    ——N 数的是**已被测试用例覆盖的可行覆盖项条数**：`coverage_map[]` 里 `tc_refs` 非空的可行 TCOV 条数；不可行 TCOV 的 `tc_refs` 为 `[]`，不计入 N（见[文档模板](文档模板.md)第四节）。
    ——C 按 C＝N÷T 算，写成百分数、保留一位小数；整数不写小数（写 100%，不写 100.0%）。
    数出来的三个数落在哪，见第四节末尾。T 还要拿第二节的算式核一遍——脚本按第二节每门算式算出期望全集 `E`/`P`，核对 `coverage_items[].trace_refs` 与 `(param, target_value)` 的键集恰等于它（再去掉不可行 TCOV），见[文档模板](文档模板.md)第四节。」

- [ ] **Step 2: 改写 `二、分母速查` 与 `### T 怎么算出来`**

  - `二、分母速查` 表前导语改成：
    「每门技术里 N 和 T 各指什么，见下表；有档位的三门，N 和 T 按 `model_variant_of` 逐档算：组合读 `strength`，分类树与状态转移读 `strategy.variant`，其余四门不设档位，表里逐档列出。表里「测试用例覆盖」都指 `coverage_map[].tc_refs` 写上了该 TCOV 的编号。组合测试一门里的 P-V 对，是参数（P）与它的一个取值（V）构成的配对。各档的 C 另有自己的量名（如 C 等价类、C 分类树_最小化、C 完全组合），完整定义见各技术文件的第四节。」
  - 分母速查表 N 列把「已执行测试用例所覆盖的」「执行的测试用例所覆盖的」「已执行的测试用例所覆盖的」「被测试用例所覆盖的」统一写成「被测试用例覆盖的」（各行 T 列与「细节」列原文保留）；改完各行 N 列为：
    - 等价类划分：被测试用例覆盖的等价类数量
    - 分类树方法：最小化档：被测试用例覆盖的类数量；最大化档：被测试用例覆盖的唯一组合类的数量
    - 边界值分析：被测试用例覆盖的不同边界值的数量
    - 组合测试：完全组合档：被测试用例覆盖的 P-V 对的唯一组合的数量；成对档：被测试用例覆盖的 P-V 对的唯一对的数量；单一选择档：被测试用例覆盖的 P-V 对的数量；基本选择档：被测试用例覆盖的基本选择组合的数量（即：除了一个测试项参数取非基本值外，其他测试项参数都取各自的基本值），如果全基本值组合已执行则加上 1
    - 判定表测试：被测试用例覆盖的可行判定规则的数量
    - 状态转移测试：全状态档：被测试用例覆盖的状态数量；0-switch 档：被测试用例覆盖的单步有效转移的数量；全转移档：被测试用例试图覆盖的有效和无效转移数量；N-switch 档：被测试用例覆盖的 N+1 步有效转移的数量
    - 场景测试（包括用例测试）：被测试用例覆盖的场景数量
  - `### T 怎么算出来` 表前导语改成：
    「T 是这门技术（这一档）识别出来的可行覆盖项条数：按算式得该档期望全集 `E`/`P` 的元素数（判定表为可行判定规则条数），再减去不可行 TCOV 条数。下面这张表是**核对的尺子**：按算式算出来多少条，`coverage_items[]` 里指向该模型的可行 TCOV 就该有多少条；对不上说明识别漏了或多了，回第 3 步补。」
  - 整张 `T` 表改成下面 7 行（表头 `| 技术（档） | T 怎么算 | 拿各技术的算例核 |` 与表后说明保留）：

    | 技术（档） | T 怎么算 | 拿各技术的算例核 |
    |:---|:---|:---|
    | 等价类划分 | `classes[]` 条数减不可行 TCOV 条数（1 类 1 TCOV 双射，`trace_refs[].element_ids` 长度 1 写 `classes[].id`） | 20 |
    | 分类树方法 | 最小化档：叶节点条数减不可行 TCOV 条数；最大化档：各顶层分类的叶子数连乘（笛卡尔积）减不可行 TCOV 条数 | 20；8×3×2×7＝336 |
    | 边界值分析 | 按模型 `boundary_method` 生成点值：二值边界 `lower` 取 `{min, min − step}`、`upper` 取 `{max, max + step}`；三值边界 `lower` 取 `{min − step, min, min + step}`、`upper` 取 `{max − step, max, max + step}`；按 `param` 分组并集去重得点值全集 `P`，`T` 为 `P` 的元素数减不可行 TCOV 条数 | 识别 30、剔除 6、T＝24 |
    | 组合测试 | 四档通用：该档全集 `E` 的元素数减不可行 TCOV 条数。完全组合：各参数取值数连乘；成对：各参数两两组合数之和；单一选择：各参数取值数之和；基本选择：各参数（取值数−1）之和再加 1 | 3×3×2＝18；3×3＋3×2＋3×2＝21；3＋3＋2＝8；2＋2＋1＋1＝6 |
    | 判定表测试 | 可行判定规则的条数（不可行规则不导 TCOV） | 8 条规则、2 条不可行、T＝6 |
    | 状态转移测试 | 四档通用：该档 `E` 的元素数减不可行 TCOV 条数。`全状态` 的 `E` 为 `states` 的状态名；`0-switch` 的 `E` 为 `valid == true` 的转换 id；`全转移` 的 `E` 为全部 `transitions[].id`（含 `valid:false`；`(states × events)` 每格至少一条，`guard` 多分支可多条）；`N-switch` 的 `E` 只在 `valid == true` 的转换上按 `t[i].to == t[i+1].from` 枚举 N+1 步有序 id 序列 | 4；6；4×4＝16；1-switch＝10 |
    | 场景测试 | `scenarios[]` 条数减不可行 TCOV 条数（TCOV 与场景双射，`element_ids` 长度 1 写 `scenarios[].id`） | 1＋10＝11 |

- [ ] **Step 3: 改写 `三、各技术的覆盖率要求`**

  - 表前导语改成：
    「各门技术的覆盖率要求见下表。完成准则统一为所选档位全部可行覆盖项 100% 覆盖；有档位的三门先按风险等级（`models[].risk_level`，只用于选档）选定档位，再覆盖该档全部可行覆盖项；没有档位可选的，全部可行覆盖项都要覆盖。」
  - 边界值分析行改成：「全面覆盖所有边界值（按模型 `boundary_method` 生成的点值全集 `P`，去掉不可行项全部覆盖）」；其余各行保留。
  - 边界值分析行的注改成：
    「边界值分析那一行括号里的点值全集，由模型字段 `boundary_method`（`二值边界`/`三值边界`）决定；取二值还是取三值，宜把决策记下来，记在 `Decision Basis.json` 的 `model_decisions`（见[边界值分析](技术/边界值分析.md)第四节与[文档模板](文档模板.md)第三节的 `boundary_method`）。」
  - 表后「上表这些要求出自各门技术的算例……去否掉测试计划里写的完成准则。」整段改成：
    「本技能不设低于 100% 的档内子集档，也不按风险在档内挑覆盖项；完成准则一律按所选档位全部可行覆盖项 100% 执行，由 `check_docs.py` 两层硬查（见[文档模板](文档模板.md)第四节与本文第四节）。测试上客观无法执行的覆盖项按第一节标不可行、写 `infeasible_reason`，从 T 里剔除。风险等级只用于给有档位三门选档，写在 `models[].risk_level`（`高`/`中`/`低`），不写在覆盖项或用例上；`risk_level` 与所选档位是否相符由语义判据 `5.4` 审。」

- [ ] **Step 4: 改写 `四、覆盖率的计算、判定与写入`**

  把本节原有七段（含 `**项目给的准则本身低于 100% 时**`、`**不要求 100% 的情况**`）改成以下六段，标题粗体行保留：

  - **完成准则从哪里取**：本技能统一按「所选档位全部可行覆盖项 100%」要求，不设低于 100% 的档内子集档；有档位三门按风险等级（`models[].risk_level`，只用于选档）定档，`risk_level` 与所选档位是否相符由语义判据 `5.4` 审。完成准则里除覆盖率之外还可能有别的条件（例如所有测试用例执行结果均为通过），那些要执行之后才能判；本技能不含测试执行，本文只管覆盖率这部分。
  - **覆盖率怎么算**：由 `scripts/check_docs.py` 按第一节的式子、第二节该技术那一行的 N、T 定义算：先按第二节算式得该档期望全集（`E` 或 `P`），核对 TCOV 键集、剔除不可行 TCOV 得 T；再数 `coverage_map[]` 里 `tc_refs` 非空的可行 TCOV 条数得 N；两者相除得 C。结果写在脚本报告里；主流程不自算，也不把 N、T、C 写进 JSON。
  - **够不够怎么判**：脚本两层硬查。第①层，每条可行 TCOV 的 `coverage_map[].tc_refs` 非空、每条不可行 TCOV 的 `tc_refs == []`；第②层，按 `model_variant_of(m)` 核对可行 TCOV 键集等于该档期望全集去掉不可行键，并核对 T 算式。脚本报出缺口时，缺哪些覆盖项看 `coverage_map[]` 里 `tc_refs == []` 且 `infeasible_reason == ""` 的行；主流程回第 4 步补用例，或按第一节把客观不可行的覆盖项写 `infeasible_reason` 标不可行。
  - **100% 的立场**：本技能统一按 100% 要求。有的覆盖率定义严苛，100% 不容易落地，而覆盖率计算允许把无法实现的覆盖项剔除掉，剔完之后 100% 就是可达成的目标。所以覆盖不满时，正确的做法是剔除不可行覆盖项、写明理由，不是把要求本身降下来。
  - **不设低于 100% 的档内子集档**：不按风险在档内取子集；风险只用于给有档位三门选档（`models[].risk_level`），档位定下后该档全部可行覆盖项都要覆盖；不可行项按第一节从 T 里剔除并写 `infeasible_reason`，可行而没有用例覆盖的必须补上用例。
  - **算完的数落在哪**：`N`、`T`、`C` 与达标判断只写在 `check_docs.py` 的输出报告里，不写进六个 JSON（`Test Case Specification.json` 没有覆盖率字段，见[文档模板](文档模板.md)第四节）；主流程按脚本报告把缺口回给第 4 步处理，不复写覆盖率。

- [ ] **Step 5: 运行自查**

  Run:
  ```bash
  python -X utf8 - <<'PY'
  from pathlib import Path
  p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/覆盖率与完成准则.md")
  t = p.read_text(encoding="utf-8")
  assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
  for w in ["栏", "覆盖率自检", "对应表", "覆盖项清单", "测试计划", "测试策略摘要", "可追溯性栏", "测试规格说明文档", "风险暴露级别", "按风险取子集", "子代理", "项目给的准则本身低于 100%", "不要求 100%", "执行的测试用例所覆盖的", "已执行的测试用例所覆盖的"]:
      assert w not in t, w
  for w in ["C＝N÷T", "coverage_items[]", "coverage_map[]", "infeasible_reason", "tc_refs", "models[].risk_level", "check_docs.py", "boundary_method", "model_variant_of", "5.4", "100%", "20；8×3×2×7＝336", "识别 30、剔除 6、T＝24", "3×3×2＝18；3×3＋3×2＋3×2＝21；3＋3＋2＝8；2＋2＋1＋1＝6", "8 条规则、2 条不可行、T＝6", "4；6；4×4＝16；1-switch＝10", "1＋10＝11", "T 怎么算出来"]:
      assert w in t, w
  print("task 2 check ok")
  PY
  ```
  Expected: `task 2 check ok`

- [ ] **Step 6: 提交**

  ```bash
  git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/覆盖率与完成准则.md
  git -C C:/Study/shared-skills commit --no-verify -m "docs(test-case-design): 覆盖率与完成准则改 JSON 口径与各门 T 算式" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/覆盖率与完成准则.md
  ```

---

### Task 3: 改写 `技术选型与组合.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/技术选型与组合.md`
- Test: 无测试文件；用 Step 4 的 Python 自查命令

**Interfaces:**
- Consumes: 设计 `stage-design-3-3.md` 第 2 节（2.1～2.4）；`文档模板.md` 第三节、第四节、第九节；`requirements.md` 的 `strategy 与 model_variant_of`、`risk_level` 行。
- Produces: 改写后的 `技术选型与组合.md`（开头段、`一、选哪几门技术` 末段、`三、各建什么模型` 表前句、`四、做到什么程度` 可调项表全部按 JSON 口径）；后续任务只引用其口径，不再改本文件。

- [ ] **Step 1: 改写开头段与 `一、选哪几门技术` 末段**

  - 开头段（第 3 行）改成：
    「本文服务第 1 步（定技术方案）：选哪几门技术、怎么组合、各建什么模型、做到什么程度，以及什么时候该换用本文没详写的技术。定下来的结果写进 `Test Model Specification.json`——每门技术建一个模型，模型里 `strategy` 的 3 个键写清用法与完成准则：`techniques` 写技术全称，`note` 写用了哪门技术、它们怎么组合、完成准则是什么（组合还要写明谁为谁提供输入、哪门技术补哪类缺陷），`variant` 写档位（分类树、状态转移读 `strategy.variant`；组合的档位读顶层 `strength`，`strategy.variant` 为 `""`；其余四门 `variant` 为 `""`）；有档位的三门按风险等级在 `models[].risk_level` 写 `高`/`中`/`低`（只用于选档）；`model_trace[]` 接上测试依据。字段与写法见[文档模板](文档模板.md)第三节。写不出依据，多半是第 0 步那几样开工输入还没定下来，回那一步定完再往下走。」
  - `一、选哪几门技术` 末段（第 68 行）：
    - 「第三节那两栏（七门各自拿什么当模型、建它时依据里要有什么）」改成「第三节那两列（七门各自拿什么当模型、建它时依据里要有什么）」；
    - 最后一句「权衡完把选定的技术与依据写进测试模型规格说明的『测试策略摘要』栏。」改成「权衡完把选定的技术与依据写进 `Test Model Specification.json` 各模型的 `strategy`（`techniques`/`note`/`variant`）与 `models[].risk_level`（有档位三门，只用于选档），见[文档模板](文档模板.md)第三节。」

- [ ] **Step 2: 改写 `三、各建什么模型` 表前句**

  第 104 行「下表三栏都照各技术文件第一节写：前两栏写这门拿什么当模型、建这门模型时测试依据里要有什么（第 1 步定技术方案时用这两栏），末栏写模型的构成（TD1 建模型时用）：」改成：
  「下表三列都照各技术文件第一节写：前两列写这门拿什么当模型、建这门模型时测试依据里要有什么（第 1 步定技术方案时用这两列），末列写模型的构成（TD1 建模型时用）：」

- [ ] **Step 3: 改写 `四、做到什么程度` 可调项表**

  表内逐行改成：

  - 边界值分析行：保留「有哪些选法」（二值／三值）与「大多数情况下二值边界测试通常已足够……查看到测试项在变量的边界外没有错误发生时）」；末尾「宜把决策记下来」改成「模型字段 `boundary_method` 写 `二值边界` 或 `三值边界`；理由宜记下来，记 `Decision Basis.json` 的 `model_decisions`。」
  - 「分类树方法取哪一档」「组合测试取哪一档」「状态转移测试取哪一档」三行的「由什么决定」都改成：「按风险等级定：`models[].risk_level` 写 `高`/`中`/`低`，只用于选档；完成准则统一为所选档位全部可行覆盖项 100%」
  - 「覆盖项取全还是按风险取子集」整行改成：
    ```markdown
    | 覆盖项取全还是取子集 | 固定取全：所选档位全部可行覆盖项 | 覆盖率统一 100%，由 `check_docs.py` 两层硬查；不设低于 100% 的档内子集档，不按风险在档内挑覆盖项 |
    ```
  - 「高风险处要不要多导用例」整行改成：
    ```markdown
    | 一条覆盖项导几条用例 | 一对一、最小化等，按选定的技术与档位导出；必要时可多导几条 | 按各技术文件第三节的导出方式；覆盖项不标风险等级，`models[].risk_level` 只写在有档位三门模型上、只用于选档 |
    ```
  - 「模型里要不要加风险等级信息」整行改成：
    ```markdown
    | 模型里要不要写风险等级 | 有档位三门必填 `models[].risk_level`（`高`/`中`/`低`），无档位四门不写 | 只在 `分类树`/`组合`/`状态转移` 三门模型的 `models[]` 上必填，只用于选档；无档位四门写了报未知字段（见[文档模板](文档模板.md)第三节） |
    ```
  - 其余各行与表后一句保留。

- [ ] **Step 4: 运行自查并提交**

  Run:
  ```bash
  python -X utf8 - <<'PY'
  import re
  from pathlib import Path
  p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/技术选型与组合.md")
  t = p.read_text(encoding="utf-8")
  assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
  for w in ["测试策略摘要", "栏", "风险暴露级别", "按风险取子集", "高风险处要不要多导用例", "风险等级信息"]:
      assert w not in t, w
  rest = re.sub(r"`models\[\]\.risk_level`", "", t)
  assert "risk_level" not in rest, "risk_level 只能以 models[].risk_level 出现"
  for w in ["models[].risk_level", "strategy", "techniques", "variant", "boundary_method", "model_decisions", "check_docs.py", "固定取全", "一条覆盖项导几条用例", "模型里要不要写风险等级", "两层硬查", "100%"]:
      assert w in t, w
  print("task 3 check ok")
  PY
  ```
  Expected: `task 3 check ok`

  ```bash
  git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/技术选型与组合.md
  git -C C:/Study/shared-skills commit --no-verify -m "docs(test-case-design): 技术选型与组合改 JSON 字段与风险等级只选档口径" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/技术选型与组合.md
  ```

---

### Task 4: 改写 `判定表测试.md` 与 `边界值分析.md`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/判定表测试.md`
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/边界值分析.md`
- Test: 无测试文件；用 Step 4 的 Python 自查命令

**Interfaces:**
- Consumes: 设计 `stage-design-3-3.md` 第 3.1、3.2、3.3、3.6 节；`文档模板.md` 第三节（`rules[]` 5 键、`boundary_method`）、第四节（`coverage_items[].trace_refs[].element_ids`）、第九节（`model_decisions`）。
- Produces: 改写后的 `判定表测试.md` 与 `边界值分析.md`（含共同算例注）；Task 5 只对另外五份技术文件做同类改写，Task 6 统一核对。

- [ ] **Step 1: 改写 `判定表测试.md` 第一节产出段与第五节算例**

  - `一、测试模型` 第 17～23 行整段（从「写进产出时，表头只写『规则 1』『规则 2』不够……」到「……在同一份文档里查得到它。」）改成：
    「写进产出时，判定表模型用 `Test Model Specification.json` 的判定表模型字段——`condition_stubs`、`action_stubs` 声明条件与动作的桩，`rules[]` 每条规则 5 个键 `{id, conditions, actions, infeasible_reason, merged_note}`（见[文档模板](../文档模板.md)第三节）。规则 `id` 稳定可引，`conditions`、`actions` 按桩 id 写全取值；合并列在 `merged_note` 写明这条规则同时管哪几种条件组合；不可行规则在 `infeasible_reason` 写明为什么凑不到一起、各动作桩的取值写 `"-"`，不导 TCOV。别处引规则编号时（`coverage_items[].trace_refs[].element_ids`、覆盖项的 `description` 等都可能有），读者要在同一模型的 `rules[].id` 里查得到它。」
  - `五、算例` 第 94 行「写进产出时，上面这张表的每条规则要在表后单独读出来（见第一节）——一行一条，写清条件取值与落到哪些动作：」改成：
    「写进产出时，下面每条规则的条件取值与落到哪些动作写进模型的 `rules[]`（键名见第一节与[文档模板](../文档模板.md)第三节）；先把这张表的 8 条规则逐条读出来：」
    其后的规则 1～8 列表原样保留。
  - `## 五、算例` 导语「下面的算例完整走一遍从测试依据到覆盖率的过程。」后面加同文注：
    「注：本文件的算例用简表把内容摆出来便于阅读；写进产出时照[文档模板](../文档模板.md)的 JSON schema 写（模型进 `Test Model Specification.json`，覆盖项与用例进 `Test Case Specification.json`），不照简表的列名写。」

- [ ] **Step 2: 改写 `边界值分析.md` 两处与算例注**

  - 第 33 行注 1 末尾的「（此类决策需进行记录，例如，记录在测试规格说明文档中）」改成「（此类决策需进行记录，例如记在 `Decision Basis.json` 的 `model_decisions` 里，见[文档模板](../文档模板.md)第九节）」。
  - 第 73 行「宜记录使用二值还是三值边界测试的决策。」改成「宜记录使用二值还是三值边界测试的决策：模型字段 `boundary_method` 写 `二值边界` 或 `三值边界`，理由记 `Decision Basis.json` 的 `model_decisions`。」
  - `## 五、算例` 导语「下面的算例完整走一遍从测试依据到覆盖率的过程。」后面加与 Step 1 相同的同文注。

- [ ] **Step 3: 自查**

  Run:
  ```bash
  python -X utf8 - <<'PY'
  from pathlib import Path
  root = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references")
  dt = (root / "技术/判定表测试.md").read_text(encoding="utf-8")
  bv = (root / "技术/边界值分析.md").read_text(encoding="utf-8")
  note = "注：本文件的算例用简表把内容摆出来便于阅读；写进产出时照[文档模板](../文档模板.md)的 JSON schema 写（模型进 `Test Model Specification.json`，覆盖项与用例进 `Test Case Specification.json`），不照简表的列名写。"
  for name, t in [("判定表测试.md", dt), ("边界值分析.md", bv)]:
      assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F], name
      assert t.count(note) == 1, name
      for w in ["测试规格说明文档", "可追溯性栏", "写进产出时，表头", "测试策略摘要", "覆盖率自检"]:
          assert w not in t, (name, w)
  for w in ["rules[]", "merged_note", "infeasible_reason", "trace_refs[].element_ids", "coverage_items[]"]:
      assert w in dt, w
  assert "写进产出时，上面这张表的每条规则要在表后单独读出来" not in dt
  for w in ["boundary_method", "model_decisions", "Decision Basis.json"]:
      assert w in bv, w
  assert "记录在测试规格说明文档中" not in bv
  print("task 4 check ok")
  PY
  ```
  Expected: `task 4 check ok`

- [ ] **Step 4: 提交**

  ```bash
  git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/判定表测试.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/边界值分析.md
  git -C C:/Study/shared-skills commit --no-verify -m "docs(test-case-design): 判定表与边界值技术文件的旧产出引用改 JSON 口径" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/判定表测试.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/边界值分析.md
  ```

---

### Task 5: 改写其余五份技术文件（选档句与算例注）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/分类树方法.md`
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/状态转移测试.md`
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/组合测试.md`
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/等价类划分.md`
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/场景测试.md`
- Test: 无测试文件；用 Step 3 的 Python 自查命令

**Interfaces:**
- Consumes: 设计 `stage-design-3-3.md` 第 3.1、3.4、3.5、3.6 节；`文档模板.md` 第三节（`models[].risk_level`）；Task 4 的 Step 1 中的同文注文本。
- Produces: 改写后的五份技术文件（三份选档句统一、五份含算例注）；Task 6 全量核对。

- [ ] **Step 1: 改三份文件的选档句**

  在 `技术/分类树方法.md`（第 21 行）、`技术/状态转移测试.md`（第 23 行）、`技术/组合测试.md`（第 55 行）中，把各自那句：
  「取哪一档由测试完成准则与风险级别决定。」
  统一换成：
  「取哪一档按风险等级定：在模型上写 `risk_level`（`高`/`中`/`低`），只用于选档；完成准则统一为所选档位全部可行覆盖项 100%（见[文档模板](../文档模板.md)第三节）。」

- [ ] **Step 2: 给五份文件的 `## 五、算例` 加同文注**

  在 `技术/分类树方法.md`（第 67 行后）、`技术/状态转移测试.md`（第 87 行后）、`技术/组合测试.md`（第 171 行后）、`技术/等价类划分.md`（第 69 行后）、`技术/场景测试.md`（第 65 行导语段末尾；两个示例共用一条注）的「下面的算例完整走一遍从测试依据到覆盖率的过程。」所在段落末尾加同一句注：
  「注：本文件的算例用简表把内容摆出来便于阅读；写进产出时照[文档模板](../文档模板.md)的 JSON schema 写（模型进 `Test Model Specification.json`，覆盖项与用例进 `Test Case Specification.json`），不照简表的列名写。」
  场景测试的注接在导语段「别把它们读成同一批覆盖项或同一批用例。」之后；其余四份的注接在「下面的算例完整走一遍从测试依据到覆盖率的过程。」之后。每份只加一次。

- [ ] **Step 3: 自查**

  Run:
  ```bash
  python -X utf8 - <<'PY'
  from pathlib import Path
  root = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/技术")
  note = "注：本文件的算例用简表把内容摆出来便于阅读；写进产出时照[文档模板](../文档模板.md)的 JSON schema 写（模型进 `Test Model Specification.json`，覆盖项与用例进 `Test Case Specification.json`），不照简表的列名写。"
  sel = "取哪一档按风险等级定：在模型上写 `risk_level`（`高`/`中`/`低`），只用于选档；完成准则统一为所选档位全部可行覆盖项 100%（见[文档模板](../文档模板.md)第三节）。"
  files = ["分类树方法.md", "状态转移测试.md", "组合测试.md", "等价类划分.md", "场景测试.md"]
  three = {"分类树方法.md", "状态转移测试.md", "组合测试.md"}
  for name in files:
      t = (root / name).read_text(encoding="utf-8")
      assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F], name
      assert t.count(note) == 1, name
      assert "取哪一档由测试完成准则与风险级别决定" not in t, name
      for w in ["测试规格说明文档", "可追溯性栏", "写进产出时，表头", "测试策略摘要", "覆盖率自检"]:
          assert w not in t, (name, w)
      if name in three:
          assert t.count(sel) == 1, name
      else:
          assert "risk_level" not in t, name
  print("task 5 check ok")
  PY
  ```
  Expected: `task 5 check ok`

- [ ] **Step 4: 提交**

  ```bash
  git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/分类树方法.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/状态转移测试.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/组合测试.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/等价类划分.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/场景测试.md
  git -C C:/Study/shared-skills commit --no-verify -m "docs(test-case-design): 其余技术文件选档句改风险等级与算例加 JSON 注" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/分类树方法.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/状态转移测试.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/组合测试.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/等价类划分.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术/场景测试.md
  ```

---

### Task 6: 全文核对与收尾

**Files:**
- Modify: 无（仅核对；核对发现不合格时按对应任务修并单独提交）
- Test: Step 1 的 Python 全文核对命令

**Interfaces:**
- Consumes: Task 1～5 改好的十份文件（九份目标文件 + `流程.md` 第一节注）。
- Produces: 全文核对通过；`git status` 只有十份目标文件已提交且工作区干净（另有既有未跟踪目录与主流程的 `.scratch/` 文件）；改动范围核对通过。

- [ ] **Step 1: 运行全文核对**

  Run:
  ```bash
  python -X utf8 - <<'PY'
  import re
  from pathlib import Path
  root = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references")
  tech_names = ["分类树方法.md", "判定表测试.md", "场景测试.md", "状态转移测试.md", "等价类划分.md", "组合测试.md", "边界值分析.md"]
  nine = [root / "覆盖率与完成准则.md", root / "技术选型与组合.md"] + [root / "技术" / n for n in tech_names]
  flow = root / "流程.md"
  texts = {}
  for p in nine + [flow]:
      t = p.read_text(encoding="utf-8")
      texts[p] = t
      assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F], p
      for w in ["WSL2", "Docker", "本机 Windows", "被测对象"]:
          assert w not in t, (p.name, w)
  for p in nine:
      for m in re.finditer(r"\]\(([^)]+)\)", texts[p]):
          target = m.group(1)
          if "://" in target or target.startswith("#") or target.startswith("mailto:"):
              continue
          pathpart = target.split("#", 1)[0]
          assert (p.parent / pathpart).exists(), (p.name, target)
  cov = texts[root / "覆盖率与完成准则.md"]
  for w in ["栏", "覆盖率自检", "对应表", "覆盖项清单", "测试计划", "测试策略摘要", "可追溯性栏", "测试规格说明文档", "风险暴露级别", "按风险取子集", "子代理", "项目给的准则本身低于 100%", "不要求 100%", "执行的测试用例所覆盖的", "已执行的测试用例所覆盖的"]:
      assert w not in cov, w
  for w in ["C＝N÷T", "coverage_items[]", "coverage_map[]", "infeasible_reason", "tc_refs", "models[].risk_level", "check_docs.py", "boundary_method", "model_variant_of", "5.4", "100%", "20；8×3×2×7＝336", "识别 30、剔除 6、T＝24", "3×3×2＝18；3×3＋3×2＋3×2＝21；3＋3＋2＝8；2＋2＋1＋1＝6", "8 条规则、2 条不可行、T＝6", "4；6；4×4＝16；1-switch＝10", "1＋10＝11"]:
      assert w in cov, w
  sel = texts[root / "技术选型与组合.md"]
  for w in ["测试策略摘要", "栏", "风险暴露级别", "按风险取子集", "高风险处要不要多导用例", "风险等级信息"]:
      assert w not in sel, w
  assert "risk_level" not in re.sub(r"`models\[\]\.risk_level`", "", sel)
  for w in ["models[].risk_level", "strategy", "techniques", "variant", "boundary_method", "model_decisions", "check_docs.py", "固定取全", "一条覆盖项导几条用例", "模型里要不要写风险等级", "两层硬查", "100%"]:
      assert w in sel, w
  note = "注：本文件的算例用简表把内容摆出来便于阅读；写进产出时照[文档模板](../文档模板.md)的 JSON schema 写（模型进 `Test Model Specification.json`，覆盖项与用例进 `Test Case Specification.json`），不照简表的列名写。"
  sel_sentence = "取哪一档按风险等级定：在模型上写 `risk_level`（`高`/`中`/`低`），只用于选档；完成准则统一为所选档位全部可行覆盖项 100%（见[文档模板](../文档模板.md)第三节）。"
  for n in tech_names:
      t = texts[root / "技术" / n]
      assert t.count(note) == 1, n
      assert "取哪一档由测试完成准则与风险级别决定" not in t, n
      for w in ["测试规格说明文档", "可追溯性栏", "写进产出时，表头", "测试策略摘要", "覆盖率自检"]:
          assert w not in t, (n, w)
      if n in {"分类树方法.md", "状态转移测试.md", "组合测试.md"}:
          assert t.count(sel_sentence) == 1, n
      else:
          assert "risk_level" not in t, n
  dt = texts[root / "技术" / "判定表测试.md"]
  assert "rules[]" in dt and "merged_note" in dt and "trace_refs[].element_ids" in dt
  bv = texts[root / "技术" / "边界值分析.md"]
  assert "boundary_method" in bv and "model_decisions" in bv
  fl = texts[flow]
  assert "项目已有测试计划的照计划取" not in fl
  assert "统一按所选档位全部可行覆盖项 100%" in fl and "不设低于 100% 的档内子集档" in fl
  print("full check ok")
  PY
  ```
  Expected: `full check ok`

- [ ] **Step 2: 核对改动范围**

  Run:
  ```bash
  git -C C:/Study/shared-skills status --short -- C:/Study/shared-skills/plugin/skills/test-case-design/references/覆盖率与完成准则.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术选型与组合.md C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术
  git -C C:/Study/shared-skills diff --name-only 7cfe6cf..HEAD -- C:/Study/shared-skills/plugin/skills/test-case-design/references/覆盖率与完成准则.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术选型与组合.md C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术
  git -C C:/Study/shared-skills log --oneline 7cfe6cf..HEAD -- C:/Study/shared-skills/plugin/skills/test-case-design/references/覆盖率与完成准则.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术选型与组合.md C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md C:/Study/shared-skills/plugin/skills/test-case-design/references/技术
  ```
  Expected: 第一条无输出（十份目标文件都已提交干净）；第二条只列出 `流程.md` 与九份目标文件（共 10 个路径）；第三条只列出本子阶段各任务的提交（中文 `docs(test-case-design):` 开头的提交，不应出现其它路径的改动；同一仓库里别的会话在 `.scratch/` 或其它路径的提交不在本检查范围）。

- [ ] **Step 3: 有改动才提交；无改动不提交**

  若 Step 1 或 Step 2 发现不合格并做了修改，按改到的文件单独提交（中文提交信息，只加该文件路径，`--no-verify` 与各任务一致）；无改动则不做提交。
