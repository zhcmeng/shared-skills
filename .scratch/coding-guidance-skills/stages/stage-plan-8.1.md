# 阶段 8.1 实施计划：阶段编号按类型重排

> 2026-12-14 订正：票 16 把类型与编号约定改为写进 `plugin/skills/coding-workflow/SKILL.md` 正文（阶段 9.1），不改规则文件，内嵌副本不再同步。本计划的 Task 1、Task 2（改两份规则副本、同步 41 份内嵌副本）作废，不执行；其余任务里与规则文件有关的步骤一并作废。`plan.md` 重排、`stages/` 改名、`map.md` 与 `requirements.md` 的同步已完成；版本号与校验并入阶段 9.1。本文件保留为历史记录。

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `coding-workflow.md` 补上阶段类型与编号约定，并把这个 effort 的 `plan.md`、`stages/`、`map.md`、`requirements.md` 里的阶段编号全部按约定重排。

**Architecture:** 先改规则两份副本并同步全部内嵌副本（规则是跑测的输入，先定稿），再重排 `plan.md` 与 `stages/`，最后同步 `map.md`、`requirements.md` 与版本号。每一步的验证都是可执行的命令：副本逐字比对、内嵌副本后缀比对、编号残留检索、`verify.sh`。

**Tech Stack:** Markdown、Python 3（一次性同步脚本）、git、`bash checks/verify.sh`。

**Spec:** `.scratch/coding-guidance-skills/stages/stage-design-8.1.md`；决策来源 `.scratch/coding-guidance-skills/issues/15-stage-type-numbering.md`。

## Global Constraints

- 规则句原文，逐字使用：

  > `plan.md` 每个阶段标出类型（架构设计、高层设计、开发、测评、其它），类型以该字段为准；编号建议按类型编排：阶段 1、2 是全局设计，每个功能切片占一个整数族 N，N.1 是开发、N.2 是该开发的测评，没有测评的切片保留整数编号，后续插入新阶段时编号顺延。

- 类型取值五个：架构设计、高层设计、开发、测评、其它。`plan.md` 每个阶段小节在「目的」之前加一行 `**类型**：<取值>`，必填不留空，已完成阶段也加。
- 两份规则副本（`plugin/rules/coding-workflow.md`、`.claude/rules/coding-workflow.md`）逐字一致；41 份内嵌副本（39 个用例夹具 + 探针夹具 + `fixtures/rules/` 母版）的规则正文与插件副本逐字一致。
- 历史记录不动：`map.md` 的 Decisions so far、已完成阶段的完成记录与已知情况、跑测产物目录名、两份冻结结论文档（`architecture-design.md`、`high-level-design.md`）、决策票里的旧编号。
- 流程语境的阶段不改：正文里说的「阶段 1 架构设计」「阶段 2 高层设计」「阶段 3..N 详细设计」「阶段 3 场景」指 `coding-workflow` 流程的位次，不是本 `plan.md` 的阶段。
- 版本号 `1.44.2` → `1.44.3`，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。
- 提交信息不加 `Co-Authored-By:` 或「Generated with Claude Code」；主工作目录不切分支。本计划不含提交步骤，提交时机由用户定。
- 文件名用英文，正文用中文，正文不用 emoji 与非 BMP 字符。

## Review Focus

1. 把流程语境的「阶段 1 / 2 / 3..N」误改成本 `plan.md` 的编号——Task 3 的检查步骤专门检索这类词并逐条判定。
2. 把历史记录里的旧编号机械替换——Task 3、Task 5 的检查步骤只放行现行引用。
3. 内嵌副本同步漏掉探针夹具或母版（阶段 7.3 漏过一次）——Task 2 的脚本覆盖 41 份并逐份校验。
4. 类型字段漏标已完成阶段——Task 3 的检查步骤数类型行的行数。
5. `stages/` 改名后旧文件名残留，或文件内部引用没改——Task 4 的检查步骤检索目录与内部引用。

---

### Task 1: 规则两份副本补类型与编号约定

**Files:**
- Modify: `plugin/rules/coding-workflow.md`
- Modify: `.claude/rules/coding-workflow.md`

**Interfaces:**
- Produces: 规则全文的新版本，Task 2 用它同步内嵌副本。规则句的锚点文本是「不因改动大小而省略。」，插入位置在它之后、第 4 条之前。

- [ ] **Step 1: 在 `plugin/rules/coding-workflow.md` 第 1 节第 3 条末尾插入规则句**

  锚点原文（第 3 条最后一句）：

  ```text
  有测评时，测评按 `shared-skills:test-case-design` 设计，不因改动大小而省略。
  ```

  改为（规则句另起一段，缩进与第 3 条第二段一致）：

  ```text
  有测评时，测评按 `shared-skills:test-case-design` 设计，不因改动大小而省略。

     `plan.md` 每个阶段标出类型（架构设计、高层设计、开发、测评、其它），类型以该字段为准；编号建议按类型编排：阶段 1、2 是全局设计，每个功能切片占一个整数族 N，N.1 是开发、N.2 是该开发的测评，没有测评的切片保留整数编号，后续插入新阶段时编号顺延。
  ```

- [ ] **Step 2: 改流程图的详细设计与测评两行**

  原文：

  ```text
     ├── 阶段 3..N：详细设计（每个功能切片一个阶段）
     │     superpowers:brainstorming + shared-skills:detailed-design
     │     + shared-skills:language-idioms
     │     → builder check → 用户批准 → stages/stage-design-N.md
     │     → superpowers:writing-plans → 执行
     └── 测评（有测评时）：shared-skills:test-case-design
           → 用户确认设计文档 → 执行
  ```

  改为：

  ```text
     ├── 阶段 N.1：开发（详细设计，每个功能切片一族）
     │     superpowers:brainstorming + shared-skills:detailed-design
     │     + shared-skills:language-idioms
     │     → builder check → 用户批准 → stages/stage-design-N.1.md
     │     → superpowers:writing-plans → 执行
     └── 阶段 N.2：该开发的测评（有测评时）
           shared-skills:test-case-design
           → 用户确认设计文档 → 执行
  ```

- [ ] **Step 3: 改第 1 节第 4 条与第 3 节技术检查的编号表述**

  两处替换，逐字：

  | 现文 | 改为 |
  |:---|:---|
  | `阶段 3..N 配 `shared-skills:detailed-design`` | `类型为开发的阶段配 `shared-skills:detailed-design`` |
  | `每个适用的设计阶段（阶段 1、2、3..N）` | `每个适用的设计阶段（阶段 1、2 与类型为开发的阶段）` |

  第 4 条其余文字（「阶段 1 配 `shared-skills:architecture-design`，阶段 2 配 `shared-skills:high-level-design`」、调用定义句、测评阶段那一句）不动。

- [ ] **Step 4: 改文件名表述的五处**

  规则里 `stage-design-N.md` / `stage-plan-N.md` 出现在五处要改、一处保留。要改的五处统一改为 `stage-design-N.1.md` / `stage-plan-N.1.md`，并在该处补一句「没有测评的切片用 `stage-design-N.md` / `stage-plan-N.md`」：

  1. 第 3 节「两套文档状态」：`stages/stage-design-N.md` 与 `stages/stage-plan-N.md` 不套这套状态字段。
  2. 第 3 节「实现阶段发现设计缺陷」：`Spec` 字段写当前阶段的设计文档 `stages/stage-design-N.md`。
  3. 第 5 节产物树：`stage-design-N.md` 与 `stage-plan-N.md` 两行。
  4. 第 5 节产物表：`stages/stage-design-N.md` 与 `stages/stage-plan-N.md` 两行。
  5. 第 5 节「不适用层不产出」。

  产物树与产物表的说明文字相应改成「阶段 N.1 的设计文档」「没有测评的切片是阶段 N」。第 5 节产物树下的「子阶段用小数编号，文件名同步（`stage-design-3.1.md`）」一句保留不改。

- [ ] **Step 5: 用同样的改动改 `.claude/rules/coding-workflow.md`**

  两份副本逐字相同：把 Step 1 至 Step 4 的结果原样落到 `.claude` 副本。

- [ ] **Step 6: 验证两份副本**

  Run:

  ```bash
  cd C:/Study/shared-skills && diff plugin/rules/coding-workflow.md .claude/rules/coding-workflow.md && grep -n "3\.\.N\|stage-design-N\.md\|stage-plan-N\.md" plugin/rules/coding-workflow.md
  ```

  Expected: `diff` 无输出、退出码 0；`grep` 只命中带「没有测评的切片用 `stage-design-N.md`」的说明行与第 5 节保留的 `stage-design-3.1.md` 示例行，没有「阶段 3..N」。若 `diff` 有输出，停下报告，不继续。

- [ ] **Step 7: 跑规则校验**

  Run: `cd C:/Study/shared-skills && bash checks/verify.sh rules`

  Expected: 通过（退出码 0）。失败就停下报告，不改校验脚本。

---

### Task 2: 同步 41 份内嵌副本

**Files:**
- Create: `.tmp/rule-sync-8.1/sync_rule.py`（一次性脚本，任务做完随 `.tmp/rule-sync-8.1/` 一起删）
- Modify: `evals/coding-workflow-rules/fixtures/repos/*/CLAUDE.md`（39 个）
- Modify: `evals/coding-workflow-rules/probe/fixtures/rule-load-probe/CLAUDE.md`
- Modify: `evals/coding-workflow-rules/fixtures/rules/CLAUDE.md`

**Interfaces:**
- Consumes: Task 1 产出的 `plugin/rules/coding-workflow.md`（新全文）。
- Produces: 41 份内嵌副本的规则正文与插件副本逐字一致，Task 6 的 `verify.sh --changed` 会校验。

- [ ] **Step 1: 写同步脚本**

  夹具的 `CLAUDE.md` 形如「几行项目说明 + 规则全文」，规则全文在文件末尾。脚本以 `git show HEAD:plugin/rules/coding-workflow.md` 取旧全文，以工作区的插件副本为新全文，逐份替换：

  ```python
  """把规则全文同步进评测内嵌副本（39 个用例夹具 + 探针夹具 + 母版）。"""
  import pathlib
  import subprocess

  ROOT = pathlib.Path("C:/Study/shared-skills")
  NEW = (ROOT / "plugin/rules/coding-workflow.md").read_text(encoding="utf-8")
  OLD = subprocess.run(
      ["git", "-C", str(ROOT), "show", "HEAD:plugin/rules/coding-workflow.md"],
      capture_output=True, text=True, check=True, encoding="utf-8",
  ).stdout

  targets = sorted((ROOT / "evals/coding-workflow-rules/fixtures/repos").glob("*/CLAUDE.md"))
  targets += [
      ROOT / "evals/coding-workflow-rules/probe/fixtures/rule-load-probe/CLAUDE.md",
      ROOT / "evals/coding-workflow-rules/fixtures/rules/CLAUDE.md",
  ]

  changed, already, missing = [], [], []
  for p in targets:
      text = p.read_text(encoding="utf-8")
      if text.endswith(NEW):
          already.append(str(p.relative_to(ROOT)))
      elif OLD in text:
          p.write_text(text.replace(OLD, NEW), encoding="utf-8")
          changed.append(str(p.relative_to(ROOT)))
      else:
          missing.append(str(p.relative_to(ROOT)))

  print(f"total={len(targets)} updated={len(changed)} already={len(already)} missing={len(missing)}")
  for m in missing:
      print("missing:", m)
  ```

- [ ] **Step 2: 跑同步脚本**

  Run: `cd C:/Study/shared-skills && python .tmp/rule-sync-8.1/sync_rule.py`

  Expected: `total=41`、`missing=0`。`missing` 非零时停下报告是哪一份，不手工改夹具。

- [ ] **Step 3: 逐份校验规则正文**

  Run:

  ```bash
  cd C:/Study/shared-skills && python -c "
  import pathlib
  ROOT = pathlib.Path('.')
  NEW = (ROOT / 'plugin/rules/coding-workflow.md').read_text(encoding='utf-8')
  targets = sorted((ROOT / 'evals/coding-workflow-rules/fixtures/repos').glob('*/CLAUDE.md'))
  targets += [ROOT / 'evals/coding-workflow-rules/probe/fixtures/rule-load-probe/CLAUDE.md',
              ROOT / 'evals/coding-workflow-rules/fixtures/rules/CLAUDE.md']
  bad = [str(p) for p in targets if not p.read_text(encoding='utf-8').endswith(NEW)]
  print('total=%d bad=%d' % (len(targets), len(bad)))
  for b in bad: print('bad:', b)
  "
  ```

  Expected: `total=41 bad=0`。

- [ ] **Step 4: 删掉一次性脚本目录**

  Run: `cd C:/Study/shared-skills && rm -r .tmp/rule-sync-8.1`

  Expected: 目录不存在；`.tmp/rule-sync/`（阶段 7.3 留下的）不动。

---

### Task 3: `plan.md` 按映射表重排并加类型字段

**Files:**
- Modify: `.scratch/coding-guidance-skills/plan.md`

**Interfaces:**
- Consumes: Task 1 的映射结果（规则里的约定）；设计文档 `stages/stage-design-8.1.md` 的阶段映射表、跑测时序与归属、plan.md 重排的具体写法六条。
- Produces: 重排后的 `plan.md`，Task 4 的 `stages/` 改名按它的编号，Task 5 的 `map.md` 现状描述按它写。

- [ ] **Step 1: 改 1 至 6 与 7.1 的标题并加类型行**

  阶段 1 至 6 的标题不动，在每个小节「**目的**」之前加一行 `**类型**：开发`。阶段 7 的标题改为：

  ```text
  ## 阶段 7.1：改 coding-workflow.md（已完成）
  ```

  并在它的「**目的**」之前加 `**类型**：开发`。阶段 7 的引用块（结论来源与完成记录）原样保留。

- [ ] **Step 2: 合并原 7.1 与原 7.3 两个小节为 7.2**

  删掉「## 阶段 7.1：规则文件评测（已完成）」与「## 阶段 7.3：规则评测补技能调用缺口用例」两个标题，换成一个：

  ```text
  ## 阶段 7.2：规则评测（测评）

  > 结论来源：[票 13](./issues/13-rule-file-evals.md)、[requirements.md](./requirements.md)；会话 c9522e8f（4600a2）诊断报告。

  **类型**：测评

  ### 第一批（原阶段 7.1）：已完成
  ```

  「### 第一批」下面原样保留原 7.1 小节的引用块（完成记录、已知情况）与四个字段；再接：

  ```text
  ### 第二批（原阶段 7.3）：进行中
  ```

  「### 第二批」下面原样保留原 7.3 小节的引用块与四个字段，并改三处：

  | 位置 | 现文 | 改为 |
  |:---|:---|:---|
  | 第二批 目的 | 补上阶段 7.1 未覆盖的绕过行为 | 补上规则评测第一批（原阶段 7.1）未覆盖的绕过行为 |
  | 第二批 关键实现点 4 | 推迟到阶段 7.3.1 定稿之后执行：7.3.1 会改规则正文并同步全部内嵌副本，现在跑测的基线会被覆盖。 | 推迟到 8.1 执行完成、规则与全部内嵌副本定稿并提交之后执行；设计获批不算。8.1 会改规则正文并同步全部内嵌副本，现在跑测的基线会被覆盖。 |
  | 第二批 完成判据第 2 条 | 最终版本（含 7.3.1 的规则改动）下，每条新用例三遍通过；既有 36 条用例无回归。 | 最终版本（含 8.1 的规则改动）下，每条新用例三遍通过；既有 36 条用例无回归；跑测由 8.2 执行。 |

  第一批正文里的两处现行引用按新编号改：「参考阶段 7 设计文档第 1 至 3 节」改为「参考阶段 7.1 设计文档第 1 至 3 节」；「`paths` 机制阶段 7 已实测项目级、阶段 9 测用户级」改为「`paths` 机制阶段 7.1 已实测项目级、阶段 11 测用户级」。第一批的完成记录与已知情况原样保留。

- [ ] **Step 3: 把 7.3.1 小节改写成 8.1 并加类型行**

  标题改为 `## 阶段 8.1：阶段编号按类型重排`，在「**目的**」之前加 `**类型**：开发`。目的整段改为：

  ```text
  适用。按票 15 定的约定给每个阶段标出类型（架构设计、高层设计、开发、测评、其它），并把阶段编号全部重排：阶段 1、2 是全局设计；每个功能切片占一个整数族 N，N.1 是开发、N.2 是该开发的测评；没有测评的切片保留整数编号。类型以字段为准，编号位次是建议编排，后续插入新阶段时顺延。约定写进 `coding-workflow.md` 第 1 节第 3 条；既有阶段标题、`stages/` 文件名与文档里的现行阶段引用一起改。阶段 1（架构设计）、阶段 2（高层设计）不适用：改动对象是规则副本、内嵌副本与计划文档，不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束，也没有跨组件数据流、通信协议、持久化或事务边界。
  ```

  「改哪些文件」补上探针夹具与母版两行（设计里已有），「关键实现点」第 2 条与「完成判据」第 1 条的同步范围写成「全部内嵌副本（39 个用例夹具、探针夹具、`fixtures/rules/` 母版）」。

- [ ] **Step 4: 新增 8.2 小节**

  在 8.1 小节之后插入，四个字段写全：

  ```text
  ## 阶段 8.2：编号重排的测评

  > 结论来源：[票 15](./issues/15-stage-type-numbering.md)。

  **类型**：测评

  **目的**

  适用。8.1 的测评，同时承接 7.2 的最终版本跑测：规则含 7.2 与 8.1 两批改动，全部内嵌副本已同步。按 `shared-skills:test-case-design` 判断要不要补覆盖项与用例；要补就设计、落成并跑测三遍，不补写明依据。

  **改哪些文件**

  - `evals/coding-workflow-rules/test-case-design/` 七份文档
  - `evals/coding-workflow-rules/cases/`、`fixtures/`、`eval.yaml`
  - 跑测暴露规则文本问题时要改的 `plugin/rules/coding-workflow.md`、`.claude/rules/coding-workflow.md` 与全部内嵌副本；改到 `plugin/` 时抬版本号最后一位，两处一致

  **关键实现点**

  1. 走 `shared-skills:test-case-design` 的入口判断：看现有覆盖项与用例是否覆盖「阶段类型用字段标出、编号位次只是建议」；缺的按该技能第 4 步补，编号接续，不重排旧编号。测评设计文档放 `evals/coding-workflow-rules/test-case-design/`，不新建 `stages/` 文件。
  2. 跑测按仓库纪律：三遍、逐遍单独一条命令 `--iteration 0`、同一输出目录、任一非 PASS 即停。
  3. 跑测失败先归因：规则文本问题改两份副本与全部内嵌副本后重跑，评测配置问题只改评测，判不出来时报告用户，不放宽判据。
  4. 三遍通过后给阶段 7.2 的标题补「（已完成）」，并在 7.2 正文记引用块，写本阶段的跑测结果。

  **完成判据**

  - 三遍通过，既有用例无回归。
  - 两份规则副本与全部内嵌副本逐字一致。
  - `test-case-design` 终检零错。
  - `bash checks/verify.sh --changed` 通过。
  ```

- [ ] **Step 5: 把 7.4、7.5、8、9 改成 9.1、9.2、10、11 并加类型行**

  | 现标题 | 新标题 | 类型行 |
  |:---|:---|:---|
  | `## 阶段 7.4：规则补「开发阶段不涉及测评」` | `## 阶段 9.1：规则补「开发阶段不涉及测评」` | `**类型**：开发` |
  | `## 阶段 7.5：规则补充的测评` | `## 阶段 9.2：规则补充的测评` | `**类型**：测评` |
  | `## 阶段 8：端到端验收` | `## 阶段 10：端到端验收` | `**类型**：其它` |
  | `## 阶段 9：安装插件新版本` | `## 阶段 11：安装插件新版本` | `**类型**：其它` |

  9.2 正文两处现行引用改：「不与阶段 7.4 混在一起」改「不与阶段 9.1 混在一起」；「判断阶段 7.4 的规则改动」改「判断阶段 9.1 的规则改动」；关键实现点 3「全量跑测覆盖 7.3 的 39 条」改「全量跑测覆盖 7.2 的 39 条」。9.1 关键实现点 3 的「阶段 1（架构设计）、阶段 2（高层设计）不适用」是流程语境，不改。阶段 11 目的里「阶段 7 的加载验证」改「阶段 7.1 的加载验证」，关键实现点 1「前置是阶段 8 完成」改「前置是阶段 10 完成」。阶段 10 关键实现点 4 与完成判据里的「阶段 1 架构设计」是流程语境，不改。

- [ ] **Step 6: 改依赖关系与范围外**

  依赖图代码块改为：

  ```text
  阶段 1 ─┐
  阶段 2 ─┤
  阶段 3 ─┼─→ 各自独立，可并行 ─→ 阶段 7.1 ─→ 阶段 7.2 ─→ 阶段 8.1 ─→ 阶段 8.2 ─→ 阶段 9.1 ─→ 阶段 9.2 ─→ 阶段 10 ─→ 阶段 11
  阶段 4 ─┤
  阶段 5 ─┤
  阶段 6 ─┘
  ```

  逐条说明改为：

  ```text
  - 阶段 1 至 6 之间没有设计依赖：票已定完各自的职责边界、命名与文件组织，实施时不需要知道其他技能的结论。一个技能一个阶段是为了评审规模。
  - 阶段 2 是改名加模板，不改动既有 `checklist.md` 的内容，与其他阶段无代码依赖。
  - 阶段 7.1 依赖阶段 1 至 6 全部完成：规则要引用六门技能的名字与职责，不在中间状态改，避免规则指向半套技能。
  - 阶段 7.2 依赖阶段 7.1：评测的是 7.1 改出的规则。
  - 阶段 8.1 依赖阶段 7.2 的用例与文档定稿；阶段 7.2 的三遍跑测收尾依赖阶段 8.1 把规则与全部内嵌副本定稿。
  - 阶段 8.2 依赖阶段 8.1：规则与全部内嵌副本定稿后跑测，评的才是最终版本。
  - 阶段 9.1 依赖阶段 8.1：9.1 的阶段编号由重排确定；9.1 的规则句与 7.2、8.1 的规则改动落在同一段落行，git hunk 切不开，三批改动合成一次提交，提交时机由用户定。
  - 阶段 9.2 依赖阶段 9.1：规则文本与夹具先定稿，测评才评的是最终版本。
  - 阶段 10 依赖阶段 7.1、7.2、8.1、8.2、9.1、9.2：验收要核对规则与技能一致，规则得先改完，补的评测用例也要先通过。
  - 阶段 11 依赖阶段 10：安装要用阶段 10 抬好的版本号，推送的内容要包含阶段 7.1 的规则改动；用户级副本在安装并新开会话后才更新。
  ```

  范围外最后一条改为：「`plan.md` 的格式排版留在票 08；类型取值与编号约定写进 `coding-workflow.md` 第 1 节第 3 条。」

- [ ] **Step 7: 检查类型行与编号残留**

  Run:

  ```bash
  cd C:/Study/shared-skills && grep -c "^\*\*类型\*\*：" .scratch/coding-guidance-skills/plan.md && grep -n "^## 阶段" .scratch/coding-guidance-skills/plan.md && grep -n "阶段 7\.3\.1\|阶段 7\.4\|阶段 7\.5\|阶段 7\.1 未覆盖\|覆盖 7\.3 的" .scratch/coding-guidance-skills/plan.md
  ```

  Expected: 类型行 14 行（阶段 1、2、3、4、5、6、7.1、7.2、8.1、8.2、9.1、9.2、10、11 各一行）；标题依次是 1、2、3、4、5、6、7.1、7.2、8.1、8.2、9.1、9.2、10、11；第三个 `grep` 无输出。

- [ ] **Step 8: 逐条判定剩下的「阶段 N」引用**

  Run: `cd C:/Study/shared-skills && grep -n "阶段 [0-9]" .scratch/coding-guidance-skills/plan.md`

  Expected: 剩下的命中逐条属于下面三类之一，不是的停下修正：
  - 流程语境（架构设计、高层设计、详细设计、阶段 3 场景、试跑走阶段 1）；
  - 已完成阶段的完成记录与已知情况（阶段 7 的引用块）；
  - 新编号本身（7.1、7.2、8.1、8.2、9.1、9.2、10、11）。

---

### Task 4: `stages/` 文件改名并同步内部引用

**Files:**
- Rename: `.scratch/coding-guidance-skills/stages/stage-design-7.3.1.md` → `stage-design-8.1.md`
- Rename: `.scratch/coding-guidance-skills/stages/stage-design-7.md` → `stage-design-7.1.md`
- Rename: `.scratch/coding-guidance-skills/stages/stage-plan-7.md` → `stage-plan-7.1.md`
- Rename: `.scratch/coding-guidance-skills/stages/stage-design-7.4.md` → `stage-design-9.1.md`
- Modify: 上面四个文件改名后的内容

**Interfaces:**
- Consumes: Task 3 定下的编号。
- Produces: `stages/` 下文件名与 `plan.md` 的阶段编号一致，文件内部引用与文件名一致。

- [ ] **Step 1: 改名四个文件**

  Run:

  ```bash
  cd C:/Study/shared-skills/.scratch/coding-guidance-skills/stages && git mv stage-design-7.3.1.md stage-design-8.1.md && git mv stage-design-7.md stage-design-7.1.md && git mv stage-plan-7.md stage-plan-7.1.md && git mv stage-design-7.4.md stage-design-9.1.md && ls
  ```

  Expected: 目录里是 `stage-design-1.md` 至 `stage-design-6.md`、`stage-design-7.1.md`、`stage-design-8.1.md`、`stage-design-9.1.md`、`stage-plan-1.md` 至 `stage-plan-6.md`、`stage-plan-7.1.md`、`stage-plan-8.1.md`（本计划）。`git mv` 报「not under version control」时改用 `mv`，并在报告里说明。

- [ ] **Step 2: 改 `stage-design-8.1.md` 的标题与内部引用**

  标题「阶段 7.3.1 设计：阶段编号按类型重排」改为「阶段 8.1 设计：阶段编号按类型重排」。正文里「阶段 7.3 的用例与文档定稿」「7.3 的三遍跑测」是讲重排前的状态，按映射表改成「阶段 7.2 第二批（原 7.3）」的表述；「阶段 7.4」「阶段 7.5」改成「阶段 9.1」「阶段 9.2」。设计文档开头「重排前动机」那段里的旧编号是当时的事实，原样保留。

- [ ] **Step 3: 改 `stage-design-7.1.md` 的标题与内部引用**

  标题「阶段 7 设计」改为「阶段 7.1 设计」。正文「plan.md 阶段 9」改「阶段 11」；其余指向其它阶段的现行引用按映射表同步。引用块与「原文保留」的旧规则文本原样保留。

- [ ] **Step 4: 改 `stage-plan-7.1.md` 的内部引用**

  `Spec` 链接指向 `stage-design-7.1.md`；正文里的阶段引用按映射表同步，含「留给阶段 8」这类指向其它阶段的现行引用（阶段 8 → 阶段 10）。

- [ ] **Step 5: 改 `stage-design-9.1.md` 的标题与内部引用**

  标题「阶段 7.4 设计」改「阶段 9.1 设计」；「阶段 7.3」「阶段 7.5」按映射改为「阶段 7.2」「阶段 9.2」；「7.4 的执行排在……」「内嵌副本同步属于阶段 7.4」两处自指改 9.1；「3 份 7.3 新夹具」「阶段 7.3 漏同步」写成「第二批（原 7.3）」的表述。

- [ ] **Step 6: 检查目录与内部引用**

  Run:

  ```bash
  cd C:/Study/shared-skills/.scratch/coding-guidance-skills/stages && ls && grep -n "阶段 7 设计\|阶段 7\.3\.1 设计\|阶段 7\.4 设计\|stage-design-7\.md\|stage-plan-7\.md\|stage-design-7\.4\.md\|stage-design-7\.3\.1\.md" *.md
  ```

  Expected: 目录里没有旧文件名；`grep` 无输出。

---

### Task 5: 同步 `map.md` 现状描述与 `requirements.md` 待执行存档

**Files:**
- Modify: `.scratch/coding-guidance-skills/map.md`
- Modify: `.scratch/coding-guidance-skills/requirements.md`

**Interfaces:**
- Consumes: Task 3 重排后的 `plan.md`。
- Produces: 现行文档里没有指向旧编号的现行引用。

- [ ] **Step 1: 改 `map.md` 的 Not yet specified**

  整段改为：

  ```text
  阶段 1 至 7.1 已完成。阶段 7.2（规则评测）第二批的用例与文档已定稿，三遍跑测推迟到 8.2。阶段 8.1（阶段编号按类型重排）正在执行；8.2 是它的测评。阶段 9.1（规则补「开发阶段不涉及测评」）设计已定稿，9.2 是它的测评。阶段 10（端到端验收）、阶段 11（安装插件）待前面阶段完成后开始。没有尚不能成票的雾。
  ```

  Decisions so far 原样保留，不动。

- [ ] **Step 2: 改 `requirements.md` 的待执行存档**

  「存档：阶段 9.1（原 7.4）的需求（待执行）」一节里，触发条件里的「详细设计阶段（开发阶段，阶段 3..N）」改为「详细设计阶段（开发阶段，类型为开发的阶段）」；范围内「阶段 7.3 漏同步的母版与探针夹具已在本阶段补上」改为「规则评测第二批（原阶段 7.3）漏同步的母版与探针夹具已在需求环节补上」。「存档：阶段 7.3 的需求（已完成）」一节原样保留。

- [ ] **Step 3: 检查现行文档里的旧编号**

  Run:

  ```bash
  cd C:/Study/shared-skills && grep -n "阶段 7\.1（规则文件评测）正在做\|阶段 3\.\.N" .scratch/coding-guidance-skills/map.md .scratch/coding-guidance-skills/requirements.md
  ```

  Expected: 无输出。

---

### Task 6: 抬版本号并跑校验

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 1 至 Task 5 的全部改动。
- Produces: 可交付的工作区状态，版本号两处一致。

- [ ] **Step 1: 抬版本号最后一位**

  两处 `"version": "1.44.2"` 改为 `"version": "1.44.3"`。

- [ ] **Step 2: 核对两处一致**

  Run: `cd C:/Study/shared-skills && grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json`

  Expected: 两行都是 `1.44.3`。

- [ ] **Step 3: 跑改动模块的校验**

  Run: `cd C:/Study/shared-skills && bash checks/verify.sh --changed`

  Expected: 通过（退出码 0）。失败就停下，把报错原文报告用户，不改校验脚本。

- [ ] **Step 4: 核对工作区没有遗留临时文件**

  Run: `cd C:/Study/shared-skills && git status --short | grep -v "^ M\|^?? .scratch/\|^?? evals/"`

  Expected: 无输出（没有 `.tmp/rule-sync-8.1/` 等临时产物入库）。

- [ ] **Step 5: 报告结果**

  报告里写清：规则句落在哪一行、41 份内嵌副本的校验结果、`plan.md` 的 14 个阶段标题与类型行、`stages/` 改名结果、版本号、`verify.sh --changed` 的结果、提交是否已做（未做，等用户决定）。
