# 实施子阶段 4-1（coding-workflow 流程规则与版本号统一收敛）Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按已批准的 4-1 设计把 `plugin/skills/coding-workflow/SKILL.md` 改为「开发阶段统筹高层子文档并划分实施子阶段、各实施子阶段走完整开发内循环并精确引用并入」规则，把 `plugin.json` 与 `marketplace.json` 版本号抬到 `1.46.20`，保留票 02 指定原句与静态检查所需字面并通过 `checks/verify.sh`。

**Architecture:** 两个串行任务：Task 1 用 Edit 把 Spec `逐处改动 A`（A1–A22）应用到 `coding-workflow/SKILL.md`（所有 `old_string` 按原文匹配而非行号定位，Edit 先后不改变匹配结果；仅 A2 与 A3 约定先 A2 后 A3），用已实测过的 `check_cw` 与删行原行号集合核对验证；Task 2 改两个版本 JSON 的 `"version"` 字段（B1、B2）为 `"1.46.20"`，跑版本断言 `check_ver` 与全套回归、`bash checks/verify.sh`，最后随阶段 4 结束做一次本地提交。所有替换文字的唯一来源是 Spec 对应代码块，本计划不重抄。

**Tech Stack:** Markdown 流程规则文件、JSON 清单文件、Edit 工具、Bash（grep / awk / python 文本断言）。

**Spec:** `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/stages/stage-design-4-1.md`（含 `逐处改动 A` A1–A22、`逐处改动 B` B1–B2 与「保持不动硬清单」，初版经 builder check 与 `criteria-checker` 各一次并合并处理、用户批准；Final Review 后按评审 Minor 修订为修订版并经 builder check、`criteria-checker` 复查与用户批准）

## Global Constraints

- 只修改以下三个交付文件：`C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`、`C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`、`C:/Study/shared-skills/.claude-plugin/marketplace.json`；另更新本需求 `plan.md` 阶段完成标记（收尾步骤）。
- 不改 `plugin/skills/detailed-design/`、`plugin/skills/high-level-design/`、`plugin/skills/coding-workflow/references/plan.md`、`checks/` 下任何脚本、`criteria-checker-dispatch.md`、`plugin/agents/criteria-checker.md` 及其它技能包。
- 保持不动硬约束：`SKILL.md` 第 44 行流程图 `plan.md` 框整行、「每个开发阶段只放一个改动结果（能单独设计、单独验证的结果）」括号定义、「功能切片（能独立设计、实施、验收的改动单元）可以由多个开发阶段组成，每个开发阶段是一个改动结果」与「每个功能切片占一个整数族 N」原句逐字保留；`cw_has` 所需的 `high-level-design/stage-N.md`、`stage-design-N.md`、`stage-plan-N.md` 字面与五个字段名 `类型`、`目的`、`改哪些文件`、`关键实现点`、`完成判据` 必须存在。
- 版本号硬约束：`plugin.json` 的 `"version"` 与 `marketplace.json` 中 `name` 为 `shared-skills` 的插件条目 `"version"` 均改为 `"1.46.20"`（只改这两行字符串值，两文件其它字节含缩进不动）；本批后续阶段 5 `skill-judge` 修复不再抬号。
- 语言判据：纯 Markdown 规则文本与 JSON 版本字符串修改，无适用编程语言语言判据（`Global Constraints` 记此行，不新增字段）。
- 提交与分支约束：主工作目录保持 `main`（不建分支、不建 worktree）；Task 1、Task 2 均**不单独 `git commit`**，在阶段 4 末做一次本地提交（不加任何 AI 署名、不推送、只精确 `git add` 本需求文件）。覆盖 `writing-plans` 默认任务级提交步骤。
- 评审修复约束（Native 执行收尾）：Final Review 若发现问题，按用户 `superpowers.md` 规则修掉 Critical、Important 与**全部 Minor**（每个修复先写失败断言 RED 再改 GREEN 并跑全套断言），不做二次 reviewer 复检。
- 文本规范：改动后正文无 emoji、无非 BMP 字符（> U+FFFF）与 U+FE0F；不引入「主模块」字样进 `SKILL.md`；不设行数阈值断言。

## Review Focus

1. 旧字面 `stage-design-N.md` / `stage-plan-N.md` / `high-level-design/stage-N.md` 被全删导致 `95-coding-workflow-skill.sh` 失败 → `check_cw` 内置脚本原版 `cw_has` 边界正则逐一断言（Task 1 Step 4 与 Task 2 Step 4）。
2. 改「类型」字段或保留定义句时被误伤 → `grep -F -x` 整行锁死第 44 行，`grep -qF` 锁死三条保留定义句，并由删行原行号集合核对确认未删未列行（Task 1 Step 1/4）。
3. 小档位漏掉先发起 `brainstorming` 或漏掉展示确认门、A6「类型」字段混入长句 → 断言含「每个实施子阶段一律先通过 Skill 工具发起」「征得同意）后照原文直接实现」「「类型」字段值只填 `开发`」，且不含「「类型」或正文注明」（Task 1 Step 1/4）。
4. `plan.md` 高层适用但未建子文档或「依赖关系」栏写乱 → 断言内层五字段标题 `#### 实施子阶段 <子编号>：<名>` 与「实施子阶段不单独提交」在（Task 1 Step 4）；模型语义与合并评审一致性已由批准前 builder check 核对。
5. 版本号只改一处或 JSON 结构破坏 → `check_ver` 断言两文件 `"version": "1.46.20"` 各 1 处、无 `1.46.19` 残留，并用 `python json.load` 校验 JSON 有效且 `marketplace.json` 的 `shared-skills` 条目版本为 `1.46.20`（Task 2 Step 1/4）。

---

### Task 1: 改写 `coding-workflow/SKILL.md`（A1–A22）

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`
- Test: 不落测试文件，用下方 Bash 断言函数 `check_cw` 与删行原行号核对（开发自带文本验证）。

**Interfaces:**
- Consumes: Spec `### 逐处改动 A`（A1–A22，含 Final Review 后修订）各代码块原文；`plugin/skills/coding-workflow/SKILL.md`。
- Produces: 改后 `coding-workflow/SKILL.md`：判据文件仍为 `detailed-design/references/criteria.md`（已在阶段 3 定稿），被审文档为 `stages/stage-design-<子编号>.md`，内层小节标题 `#### 实施子阶段 <子编号>：<名>`；Task 2 在其上只改版本号并回归本任务的 `check_cw`。

- [ ] **Step 1: 定义 `check_cw` 并跑当前未改文件确认失败（TDD 红）**

在 Bash 中运行以下完整代码块（`check_cw` 可传入目标文件路径参数，便于测试与回归）：

```bash
check_cw() {
  F="$1"
  cw_has() {
    local n="${1//./\\.}"
    grep -E -q "(^|[^[:alnum:]-])${n}([^[:alnum:]-]|\$)" "$F"
  }
  for n in map.md issues/ requirements.md nonfunctional-requirements.md architecture-design.md high-level-design.md high-level-design/stage-N.md plan.md stage-design-N.md stage-plan-N.md; do
    cw_has "$n" || return 1
  done
  for s in needs-info ready draft frozen; do
    cw_has "$s" || return 1
  done
  for f in 类型 目的 改哪些文件 关键实现点 完成判据; do
    grep -F -q -- "$f" "$F" || return 1
  done
  grep -F -x -q 'plan.md（阶段计划：按设计依赖排阶段，每个开发阶段一个改动结果（定义见第 4 节写 plan.md 一条）；同时判断阶段 1、阶段 2 是否适用）' "$F" &&
  grep -qF '每个开发阶段只放一个改动结果（能单独设计、单独验证的结果）' "$F" &&
  grep -qF '功能切片（能独立设计、实施、验收的改动单元）可以由多个开发阶段组成，每个开发阶段是一个改动结果' "$F" &&
  grep -qF '每个功能切片占一个整数族 N' "$F" &&
  grep -qF '实施子阶段切分标准与划分时机' "$F" &&
  grep -qF '横杠编号专指实施子阶段' "$F" &&
  grep -qF '#### 实施子阶段 <子编号>：<名>' "$F" &&
  grep -qF '「类型」字段值只填 `开发`' "$F" &&
  grep -qF '实施子阶段不单独提交' "$F" &&
  grep -qF '不再直接以原开发阶段级 `stage-design-N.md`、`stage-plan-N.md`' "$F" &&
  grep -qF '`references/plan.md` 骨架只给外层阶段小节骨架' "$F" &&
  grep -qF '每个实施子阶段一律先通过 Skill 工具发起 `superpowers:brainstorming`' "$F" &&
  grep -qF '征得同意）后照原文直接实现并做开发自带验证' "$F" &&
  grep -qF '各实施子阶段有设计文档的档位以实施子阶段为单位在各自的 `superpowers:writing-plans` 之前做' "$F" &&
  grep -qF '把被引用定稿当作本设计的正式内容读取并执行' "$F" &&
  grep -qF '暂停本开发阶段尚未批准的后续实施子阶段' "$F" &&
  grep -qF '随当前实施子阶段设计一起过技术检查与用户批准' "$F" &&
  grep -qF '两边都回来后统一处理、不重派不复检。开发阶段派 `criteria-checker` 时' "$F" &&
  grep -qF '合并写入当前实施子阶段的设计文档 `stages/stage-design-<子编号>.md`' "$F" &&
  grep -qF '每份实施子阶段设计文档各自一次' "$F" &&
  grep -qF '统一划分本开发阶段至少 1 个实施子阶段写入 plan.md' "$F" &&
  grep -qF '按子编号顺序逐个实施子阶段依次执行（外层开发阶段本身不写详细设计/计划、不直接执行）' "$F" &&
  grep -qF '写本实施子阶段 stages/stage-design-<子编号>.md' "$F" &&
  grep -qF '按该实施子阶段自身改动大小的原文规模分档做技术检查' "$F" &&
  grep -qF 'superpowers:writing-plans → 计划确认 → 执行（顺引用读入定稿）' "$F" &&
  grep -qF '做完当前实施子阶段再做下一个；全部实施子阶段完成且覆盖本阶段范围后本开发阶段完成' "$F" &&
  grep -qF '每个开发阶段下设至少 1 个实施子阶段，每个实施子阶段各一份设计文档' "$F" &&
  grep -qF '实施子阶段共用所属开发阶段已冻结的高层子文档（只引用不改）或高层不适用结论，在开发阶段内各自走开发内循环' "$F" &&
  grep -qF '这里的小数子阶段是开发子阶段而非实施子阶段' "$F" &&
  grep -qF '开发阶段下设的全部实施子阶段合起来对应所属开发阶段整段场景步骤段（高层设计不适用时为对应的需求改动范围），不遗漏、不重叠' "$F" &&
  grep -qF '开发阶段的技术检查以各实施子阶段的设计文档为单位分别进行（外层开发阶段本身不做详细设计技术检查）' "$F" &&
  grep -qF '（按该实施子阶段自身改动大小判定）做技术检查：' "$F" &&
  grep -qF '开发阶段写设计文档的档位以实施子阶段为单位分别发起' "$F" &&
  grep -qF '每个实施子阶段在自己的详细设计文档写完后、技术检查前各发起一次' "$F" &&
  grep -qF '开发阶段下实施子阶段按既有规则重走检查与批准' "$F" &&
  grep -qF '与所属开发阶段编号一致，小数开发子阶段如 `4.1` 对应 `high-level-design/stage-4.1.md`' "$F" &&
  grep -qF '冻结后先按写 `plan.md` 一条划分本开发阶段至少 1 个实施子阶段并写入 `plan.md`' "$F" &&
  grep -qF '（实施子阶段共用本冻结子文档，只引用不改）' "$F" &&
  grep -qF '只写本实施子阶段增量，引用既有定稿必须写到「`<文档路径>` 的 `<小节标题 / 条目名 / 接口名或步骤号>`」精确位置（「同前」「见前文」「沿用前面」不合格）' "$F" &&
  grep -qF '该实施子阶段设计文档经用户批准后' "$F" &&
  grep -qF '实施计划路径为 `stages/stage-plan-<子编号>.md`（如 `stages/stage-plan-4-1.md`）' "$F" &&
  grep -qF '每个开发阶段按现行写一次并冻结（实施子阶段只引用不新建；与所属开发阶段编号一致，小数如 stage-4.1.md）' "$F" &&
  grep -qF '实施子阶段设计文档与实施计划（按需，按实施子阶段各一份）' "$F" &&
  grep -qF '如 stage-design-4.1-1.md' "$F" &&
  grep -qF '如 stage-plan-4.1-1.md' "$F" &&
  grep -qF '实施产物命名对照：实施子阶段产物统一用横杠子编号' "$F" &&
  grep -qF '旧名字面供静态检查匹配与对照阅读' "$F" &&
  grep -qF '实施子阶段只引用不新建。' "$F" &&
  grep -qF '② 档改动随当前实施子阶段设计一并处理' "$F" &&
  grep -qF '核对时按 `shared-skills:detailed-design` 的 `references/criteria.md` 把精确引用的定稿并入被审设计核对并核对一致性。' "$F" &&
  grep -qF '「类型」字段值只填 `开发`，并在「关键实现点」注明' "$F" &&
  grep -qF '已批准或已执行完的实施子阶段不重拆，后续改动引用其定稿写增量。' "$F" &&
  grep -qF '（改动与验证只对应本实施子阶段，不以其它未完成实施子阶段为前提）' "$F" &&
  grep -qF '各实施子阶段编号、步骤号起止或需求范围、串行顺序' "$F" &&
  ! grep -qF '（取值限第 4 节规定的六个类型之一）' "$F" &&
  ! grep -qF '（见 `requirements.md` `## 异常结果`「实施子阶段划分需调整」）' "$F" &&
  ! grep -qE '首个子阶段|该子阶段自身|当前子阶段|全部子阶段|本子阶段|各子阶段编号|未批准子阶段' "$F" &&
  ! grep -qF '再写 `stages/stage-design-N.md`' "$F" &&
  ! grep -qF '「类型」或正文注明' "$F" &&
  ! grep -qF '主模块' "$F" &&
  grep -qF '本阶段不改场景步骤、无需补写时写明无需补写的依据，不建子文档、不派 `criteria-checker`' "$F" &&
  grep -qF '开发阶段不写子文档、不派子文档的 `criteria-checker`，直接进入 `superpowers:brainstorming`' "$F" &&
  ! grep -qP '[^\x00-\x{FFFF}]|\x{FE0F}' "$F"
}
check_cw C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md && echo TASK1_PASS || echo TASK1_FAIL
```

Run: 上述完整代码块。
Expected: 输出 `TASK1_FAIL`（当前 `SKILL.md` 尚未改，缺「实施子阶段切分标准与划分时机」等新句）。若输出 `TASK1_PASS` 说明测试未生效，停下排查。

- [ ] **Step 2: 按 Spec `逐处改动 A`（A1–A22）用 Edit 应用到 `coding-workflow/SKILL.md`**

打开 `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/stages/stage-design-4-1.md` 的 `### 逐处改动 A`，按下面映射用 Edit 改 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`：

- **顺序规则**：Edit 按字符串匹配，行号偏移不影响；但 A2 与 A3 都操作第 129 行，固定先执行 A2、再执行 A3（其余任意顺序均可）。执行前用 Read 核对当前文件未改行内容。
- **整段替换（`old_string` 取 Spec 代码块或指定原行区间全文）**：
  - A1：替换原第 68–74 行（7 行，`old_string` 为以 `   │     superpowers:brainstorming + shared-skills:detailed-design` 开头、以 `   │       （按 superpowers:executing-plans 或 superpowers:subagent-driven-development）` 结尾的连续 7 行原文），`new_string` 为 Spec `A1` 的 ```text``` 代码块 11 行原文；第 62–67 行除 A22 替换的第 65 行子串外不动。
  - A20：替换原第 243–245 行（3 行，`old_string` 取 Spec `A20` 中「替换范围」```text``` 代码块 3 行原文），`new_string` 为 Spec `A20` 替换后 ```text``` 代码块 3 行原文。
  - A3：锚点插入（`old_string` 与 `new_string` 各取 Spec `A3` 两个 ```text``` 代码块原文；在 A2 完成后执行）。
- **整行替换（`old_string` 为当前文件中该行完整原文——Read 对应原行号复制，勿把 Spec 代码块当 `old_string`）**：
  - A6 → 原第 147 行（以 `` `plan.md` 有五个栏目： `` 开头的整行）→ Spec `A6` 代码块那一整行；
  - A11 → 原第 169 行（以 `4. 术语与 ADR：` 开头的整行）→ Spec `A11` 代码块那一整行；
  - A13 → 原第 193 行（以 `1. 高层设计适用时，开发阶段开工前` 开头的整行）→ Spec `A13` 代码块那一整行；
  - A16 → 原第 197 行（以 `5. 写了设计文档的档位，` 开头的整行）→ Spec `A16` 代码块那一整行；
  - A17 → 原第 199 行（以 `` 7. `Spec` 字段写当前阶段的设计文档 `` 开头的整行）→ Spec `A17` 代码块那一整行；
  - A18 → 原第 200 行（以 `8. 实现中发现设计缺陷：` 开头的整行）→ Spec `A18` 代码块那一整行；
  - A19 → 原第 240 行（以 `│   └── stage-N.md` 开头的整行）→ Spec `A19` 代码块那一整行。
- **子串替换（`old_string` 为该行内子串，均已在原版全文预检恰好出现 1 次；取 Spec 对应项第一个 `old` 代码块或标明文本）**：
  - A2 → 第 129 行子串（第一个代码块 → 第二个代码块）；
  - A4 → 第 135 行子串（`（必要时用 N.1、N.2 子阶段）。` → 对应代码块）；
  - A5 → 第 143 行子串（`位次是建议，不是类型的判据：` → 对应代码块）；
  - A7 → 第 157 行子串 → 对应代码块；
  - A8 → 第 158 行两处子串（分两次 Edit：「第一处子串」代码块对、「第二处子串」代码块对）；
  - A9 → 第 159 行子串 → 对应代码块；
  - A10 → 第 166 行子串（`随本开发阶段设计一起过技术检查与用户批准` → 对应代码块；Spec 中该行下方的 `（依据：……）` 是设计说明，**不替换进文件**）；
  - A12 → 第 186 行两处子串（「第一处子串」「第二处子串」各做一次 Edit）；
  - A14 → 第 194 行两处子串（「第一处子串（行首）」「第二处子串」各做一次 Edit）；
  - A15 → 第 196 行子串（`有设计文档的档位在 \`superpowers:writing-plans\` 之前做。` → 对应代码块）；
  - A21 → 第 248 行整行字符串作 `old_string`（即 `- 本流程的设计文档与实施计划放上面的产物树位置，不放第三方技能的默认目录。`），`new_string` 为 Spec `A21` 替换后的两行 ```text``` 代码块原文（保留该行原文并新增下一行）；
  - A22 → 第 65 行子串（`② 档改动随阶段设计一并处理` → `② 档改动随当前实施子阶段设计一并处理`；Spec A1 说明已注明该行由 A22 替换）。
- 每次 Edit 若提示匹配不到或匹配多处，立即用 `grep -nF` 查实际原文核对，不盲改其它行。除 A1–A22 指定位置外一律不改。

- [ ] **Step 3: 跑 `check_cw` 确认通过（TDD 绿）**

Run: 在同一 Bash（或重新定义 Step 1 的 `check_cw` 后）执行：

```bash
check_cw C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md && echo TASK1_PASS || echo TASK1_FAIL
```

Expected: 输出 `TASK1_PASS`，退出码 0。若失败，用失败的单条 grep 定位漏改行并按 Spec 修正后重跑（代码错修代码，不改测试去迁就）。

- [ ] **Step 4: 核对删行原行号恰好为预期 28 行并跑仓库静态检查**

在 Bash 中运行：

```bash
F=C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md
GOT=$(git -C C:/Study/shared-skills diff --unified=0 -- plugin/skills/coding-workflow/SKILL.md | awk '/^@@ / { s=$2; sub(/^-/,"",s); split(s,a,","); st=a[1]+0; cnt=(length(a[2])? a[2]+0 : 1); for(i=0;i<cnt;i++) printf "%d,", st+i }' | sed 's/,$//')
echo "deleted orig lines: $GOT"
test "$GOT" = "65,68,69,70,71,72,73,74,129,135,143,147,157,158,159,166,169,186,193,194,196,197,199,200,240,243,244,245" && echo DEL_SET_OK || echo DEL_SET_FAIL
check_cw "$F" && echo TASK1_REGRESS_OK || echo TASK1_REGRESS_FAIL
bash C:/Study/shared-skills/checks/verify.sh && echo TASK1_VERIFY_OK
```

Expected: `DEL_SET_OK`、`TASK1_REGRESS_OK`、`TASK1_VERIFY_OK`（`verify.sh` 输出末尾「全部通过」；版本号未抬的 70-version-consistency 提示不导致非零退出）。`DEL_SET_OK` 证明只有指定 28 个原行被替换删除（含第 65 行 A22 子串替换），第 44 行、第 161–165、167、168、170、185、187–189、195、198、201、202 行等所有未列行逐字节未动（注意第 248 行是保留原文后追加一行，不在删行集合内）。本任务完成后不单独 commit。

### Task 2: 抬版本号至 `1.46.20` 并做阶段 4 整体验证与收尾

**Files:**
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`（第 4 行）
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`（第 9 行，`shared-skills` 插件条目）
- Modify: `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/plan.md`（收尾时标阶段 4 与实施子阶段 4-1 完成）
- Test: Bash 断言函数 `check_ver`、回归 `check_cw` 与删行集合核对、`bash checks/verify.sh`。

**Interfaces:**
- Consumes: Task 1 改后并通过验证的 `coding-workflow/SKILL.md`；Spec `逐处改动 B`（B1、B2）。
- Produces: 两处一致 `"1.46.20"` 版本号、通过全部检查的插件包；供阶段 5 `skill-judge` 在本批已抬号的文件上审查修复（阶段 5 不再抬号）。

- [ ] **Step 1: 定义 `check_ver` 并确认当前失败（TDD 红）**

```bash
check_ver() {
  P="$1"; M="$2"
  test "$(grep -c '"version": "1.46.20"' "$P")" -eq 1 &&
  test "$(grep -c '"version": "1.46.20"' "$M")" -eq 1 &&
  ! grep -q '1\.46\.19' "$P" &&
  ! grep -q '1\.46\.19' "$M" &&
  python -c "import json,sys; p=json.load(open(sys.argv[1],encoding='utf-8')); m=json.load(open(sys.argv[2],encoding='utf-8')); assert p['version']=='1.46.20' and any(x.get('name')=='shared-skills' and x.get('version')=='1.46.20' for x in m['plugins'])" "$P" "$M"
}
check_ver C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json && echo VER_PASS || echo VER_FAIL
```

Run: 上述完整代码块。
Expected: 输出 `VER_FAIL`（两处当前均为 `1.46.19`）。

- [ ] **Step 2: 用 Edit 应用 B1、B2 抬版本**

- B1：Edit `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`，把第 4 行 `  "version": "1.46.19",` 整行替换为 `  "version": "1.46.20",`（2 个前导空格，与文件原缩进一致）。
- B2：Edit `C:/Study/shared-skills/.claude-plugin/marketplace.json`，把第 9 行 `      "version": "1.46.19",` 整行替换为 `      "version": "1.46.20",`（6 个前导空格；先 Read 确认该行确属 `name` 为 `shared-skills` 的条目，全文只有这一处 `"version"`）。

- [ ] **Step 3: 跑 `check_ver` 确认通过（TDD 绿）**

Run: 执行 Step 1 的 `check_ver ... && echo VER_PASS || echo VER_FAIL`（新 shell 需连同函数定义一起跑）。
Expected: 输出 `VER_PASS`，退出码 0。

- [ ] **Step 4: 阶段 4 全套回归与仓库检查**

```bash
F=C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md
GOT=$(git -C C:/Study/shared-skills diff --unified=0 -- plugin/skills/coding-workflow/SKILL.md | awk '/^@@ / { s=$2; sub(/^-/,"",s); split(s,a,","); st=a[1]+0; cnt=(length(a[2])? a[2]+0 : 1); for(i=0;i<cnt;i++) printf "%d,", st+i }' | sed 's/,$//')
test "$GOT" = "65,68,69,70,71,72,73,74,129,135,143,147,157,158,159,166,169,186,193,194,196,197,199,200,240,243,244,245" && echo DEL_SET_OK || echo DEL_SET_FAIL
check_cw "$F" && echo TASK1_REGRESS_OK || echo TASK1_REGRESS_FAIL
check_ver C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json && echo VER_REGRESS_OK || echo VER_REGRESS_FAIL
grep -q '^Status: frozen' C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/architecture-design.md && grep -q '^Status: frozen' C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/high-level-design.md && ! test -d C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/high-level-design && echo HLD_UNTOUCHED_OK
bash C:/Study/shared-skills/checks/verify.sh && echo VERIFY_OK
```

Expected: 依次输出 `DEL_SET_OK`、`TASK1_REGRESS_OK`、`VER_REGRESS_OK`、`HLD_UNTOUCHED_OK`、末尾「全部通过」与 `VERIFY_OK`（注意：本次版本已抬到 `1.46.20`，70-version-consistency 连提示也不应再出现版本未抬警告；若仍提示「插件内容动过、版本号还没抬」，查看脚本提示原因确认是提交内状态检查而非本次改动漏抬——只要 `verify.sh` 退出码为 0 即通过）。

- [ ] **Step 5: 实现后整体评审、收尾提交（由宿主主代理按 `executing-plans` 与宿主规则执行）**

1. 按 `executing-plans` 派 fresh reviewer 对 `BASE`（阶段 4 开始前的 HEAD，即 `c64f9bf`）到当前工作区的**本需求文件**改动做整体 Final Review（审查范围限定：`plugin/skills/coding-workflow/SKILL.md`、两个版本 JSON 与本阶段产物文档，不看仓库其它未提交改动；核对 Spec A1–A21、B1–B2 逐字落地与 Review Focus）。不做二次 re-review。
2. 评审发现的 Critical、Important 与**全部 Minor** 用同一套 TDD 方式修掉（先写针对该问题的失败断言跑 RED → Edit 修复 → GREEN → 重跑 Step 4 全套回归）。注意：若修复改的是 `coding-workflow/SKILL.md` 条文文字，须判断是否超出已批准 Spec 条文——超出已批准设计文字的改动先按开发第 8 条改 Spec 走检查与批准，不擅自绕过用户批准改已批准设计；断言中原行号集合 `GOT` 若因批准的修订而需扩充，以批准后的修订为准记入 Ruling。
3. 收集账本全部 `Ruling:` 后删除临时目录 `C:/Study/shared-skills/.tmp/stage-4-1/`。
4. 用 Edit 更新 `C:/Study/shared-skills/.scratch/coding-workflow-main-module-stages/plan.md`：阶段 4 标题加「（已完成）」并写结果引用块（实施子阶段 4-1 小节可保持标题不另加已完成引用块，与 A6 写明的「子阶段不单独提交、外层记录」一致）；阶段 4「改哪些文件」已含实际产物路径。
5. 在阶段 4 结束做一次本地 `git commit`（主分支 `main` 不切换、不推送、无 AI 署名、无 emoji），精确 `git add` 以下本需求文件：
   - `plugin/skills/coding-workflow/SKILL.md`
   - `plugin/.claude-plugin/plugin.json`
   - `.claude-plugin/marketplace.json`
   - `.scratch/coding-workflow-main-module-stages/stages/stage-design-4-1.md`
   - `.scratch/coding-workflow-main-module-stages/stages/stage-plan-4-1.md`
   - `.scratch/coding-workflow-main-module-stages/plan.md`
   提交后把提交哈希用 Edit 回填进 `plan.md` 阶段 4 引用块（留待阶段 5 提交时一并入库，沿用阶段 2、3 惯例），向用户汇报阶段 4 结果、全部 Rulings 与验证输出，随后进入阶段 5（`skill-judge`）。
