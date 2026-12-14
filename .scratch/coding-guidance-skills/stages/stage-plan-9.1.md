# 阶段 9.1 实施计划：coding-workflow 改成仅用户调用的技能

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 coding-workflow 的两条常驻规则与一条命令改成一门仅用户调用的技能 `plugin/skills/coding-workflow/`，并让登记清单、校验脚本、README 与两份插件描述跟着改。

**Architecture:** 先建技能正文（源规则文件还在，逐节承接并加三处新增），再建 `plan.md` 骨架与盯它的校验模块；然后改两个校验模块与离线包白名单并删掉规则、命令与命令同步模块；最后重写 README、抬版本号、改两份插件描述。每个任务结束时跑它该跑的那块校验。

**Tech Stack:** Markdown、bash（`checks/verify.d/` 模块）、node（75 模块解析 JSON 用）、git。

**Spec:** `.scratch/coding-guidance-skills/stages/stage-design-9.1.md`；依赖的全局设计 `.scratch/coding-guidance-skills/architecture-design.md`；决策 `.scratch/coding-guidance-skills/issues/16-coding-workflow-as-user-invoked-skill.md`。

## Global Constraints

- 技能正文逐节承接原规则，不改条文含义；节号、条号、图与表都照原样，不重排。
- `SKILL.md` 的 frontmatter 三行，逐字：

  ```yaml
  ---
  name: coding-workflow
  description: "按 coding-workflow 流程走完整流程：需求环节、plan.md、设计阶段（builder check 与用户批准）、writing-plans 与执行；wayfinder 仍由用户输入，不跳过任何环节。触发方式：/coding-workflow。"
  disable-model-invocation: true
  ---
  ```

  不写 `model` 字段。
- 入口段逐字（放在标题之后、原规则导语之前）：

  > 调用本技能即要求你按以下各节走完整流程。每个需求都从 wayfinder 开始：先确认当前需求是否已经跑过 wayfinder，没有就要求用户输入 `/mattpocock-skills:wayfinder` 并等待，不能代替用户输入或自行调用该技能；已经跑过，就从需求环节继续。之后依次完成 `plan.md`、设计阶段（builder check 与用户批准）、`writing-plans` 与执行；缺输入向用户提问，未经用户明确批准不得跳过任何环节。

- 原规则正文里指代自己的说法只改一处：导语第一句「本规范规定从需求到实施每一步调哪门技能、产物放在哪。」改为「本技能规定从需求到实施每一步调哪门技能、产物放在哪。」
- 第 1 节第 3 条末尾追加两段，逐字：

  > `plan.md` 每个阶段小节标出类型，取值五个：架构设计、高层设计、开发、测评、其它；必填，不留空。阶段编号建议按类型编排：阶段 1、2 是全局设计；每个功能切片占一个整数族 N，N.1 是开发、N.2 是该开发的测评；没有测评的切片保留整数编号。位次是建议，不是类型的判据：后续在中间插入新阶段时编号顺延，类型只看类型字段。

  > `plan.md` 有五个栏目：目标、前提、阶段、依赖关系、范围外。阶段栏里每个阶段一个小节，字段是类型加四项：类型放在最前，然后是目的、改哪些文件、关键实现点、完成判据；另可附设计文档与结论来源两项。子阶段用小数编号，文件名同步（`stage-design-3.1.md`）。已完成的阶段在标题标「（已完成）」，并用引用块记录提交与结果。

- 第 1 节第 4 条追加一句，插在「……都不免除这一阶段的技能调用。**」之后、「测评阶段不跑本条的设计技能」之前，整句加粗，逐字：

  > **详细设计阶段属于开发阶段，不涉及测评：测试用例设计、评测配置、覆盖率与跑测都由独立的测评阶段补齐。**

- 骨架只有 `plugin/skills/coding-workflow/references/plan.md` 一份；其余产物的格式由对应技能给出，不建骨架。
- 校验模块 `checks/verify.d/95-coding-workflow-skill.sh` 的 `watch` 声明是 `plugin/skills/coding-workflow/`。
- README 只留当前版本号、技能名清单、规则名清单与安装命令；许可证一节也删，仓库根的 `LICENSE` 文件不动。
- 两份插件描述的 `description` 只改规则清单与条数，不加技能用途；`version` 两处都从 `1.44.3` 改成 `1.45.0`。
- 不改 `plugin/hooks/session-start`，不改 `checks/verify.d/25-rules-sync.sh` 第 61 到 74 行针对 `skill-up-run-pass-criteria.md` 的测试。
- 不写任何旧副本清理或检查。
- 文件名用英文，正文用中文，正文不用 emoji 与非 BMP 字符。
- 提交信息不加 `Co-Authored-By:` 或「Generated with Claude Code」；主工作目录不切分支。本计划不含提交步骤，提交时机由用户定。

## Review Focus

1. **承接时漏字或顺手改写条文**：技能正文与原规则的差异应只有设计里写明的几处，其余逐字相同。Task 1 的 diff 验证钉住它。
2. **README 的技能名清单与 `plugin/skills/` 目录名对不上**：没有校验模块管这一条，清单抄错时一路绿灯。Task 4 的步骤 2 用 `diff` 对一遍。
3. **`plugin/commands/.gitkeep` 删漏**：75 模块改掉 commands 分支后不再查这个目录，残留不会报错。Task 5 的步骤 2 用目录存在性检查钉住它。
4. **离线包白名单的新条目插错位置**：75 模块只查在不在清单里，不查顺序。Task 3 的步骤 5 写明位置，评审时对。
5. **两份插件描述的规则条数写错**：没有校验模块管。Task 4 的步骤 4 用 `grep` 钉住「十九条」与「二十一条」。

---

### Task 1: 技能正文 `SKILL.md`

**Files:**
- Create: `plugin/skills/coding-workflow/SKILL.md`
- Read: `plugin/rules/coding-workflow.md`（源，Task 3 才删）

**Interfaces:**
- Consumes: `plugin/rules/coding-workflow.md` 的全文（六节，条号不变）。
- Produces: `plugin/skills/coding-workflow/SKILL.md`，含 frontmatter 的 `name: coding-workflow` 与 `disable-model-invocation: true` 两行；Task 2 的校验模块用 `grep -F` 读它。

- [ ] **Step 1: 读源规则全文。** 用 Read 读 `C:/Study/shared-skills/plugin/rules/coding-workflow.md`，确认六节齐全：调用顺序、需求环节、设计阶段的技术检查与文档状态、语言判据依据、产物、Issue、triage 与领域文档。

- [ ] **Step 2: 建 `plugin/skills/coding-workflow/SKILL.md`，写入 frontmatter、标题、入口段与原规则全文。** 顺序是：frontmatter 三行（Global Constraints 里的原文）、空行、`# 需求开发流程`、空行、入口段、空行、原规则从导语起到文末的全文，导语第一句的「本规范」改成「本技能」。其余逐字照抄。

- [ ] **Step 3: 在第 1 节第 3 条末尾追加两段。** 两段原文在 Global Constraints 里；追加位置是该条最后一句（「有测评时，测评按 `shared-skills:test-case-design` 设计，不因改动大小而省略。」）之后、第 4 条之前，各段前空一行。

- [ ] **Step 4: 在第 1 节第 4 条插入一句。** 插入位置与原文在 Global Constraints 里；整句加粗。

- [ ] **Step 5: 核对与原规则的差异。**

  Run: `git -C C:/Study/shared-skills diff --no-index -- plugin/rules/coding-workflow.md plugin/skills/coding-workflow/SKILL.md`

  Expected: 退出码 1（两文件不同），差异只有三块——文件开头（frontmatter、标题、入口段、「本规范」改「本技能」）、第 1 节第 3 条末尾追加的两段、第 1 节第 4 条插入的一句。第 2 到 6 节与导语其余部分零差异。出现第四块差异就是承接时改动了条文，退回 Step 2 重抄。

- [ ] **Step 6: 核对 frontmatter。**

  Run: `grep -n -E '^(name: coding-workflow|disable-model-invocation: true)$' C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`

  Expected: 两行，分别是 `name: coding-workflow` 与 `disable-model-invocation: true`。

### Task 2: `plan.md` 骨架与校验模块

**Files:**
- Create: `plugin/skills/coding-workflow/references/plan.md`
- Create: `checks/verify.d/95-coding-workflow-skill.sh`

**Interfaces:**
- Consumes: Task 1 产出的 `plugin/skills/coding-workflow/SKILL.md`。
- Produces: `checks/verify.d/95-coding-workflow-skill.sh`，无参数，退出码 0 或 1；`plugin/skills/coding-workflow/references/plan.md`。

- [ ] **Step 1: 写校验模块 `checks/verify.d/95-coding-workflow-skill.sh`。** 头部注释、模块引入方式与检查项如下，照写；`fail` 与 `init_env` 来自 `module-env.sh`，不在本模块里重定义。

  头部注释：

  ```bash
  # ── coding-workflow 技能正文与 plan.md 骨架 ─────────────────────────
  # 技能正文写了产物文件名、Status 取值与阶段小节字段，plan.md 骨架照它建。两边漂移时
  # 使用者照骨架建出的 plan.md 与正文对不上，而这种事不报错：没人会注意到骨架少了一栏。
  # 只查这三样在正文里还在、骨架文件在不在，不查说明文字与示例内容。
  # fail 由 module-env.sh 提供。
  # watch: plugin/skills/coding-workflow/
  _mod_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  # shellcheck source=/dev/null
  source "${_mod_dir}/../module-env.sh"
  init_env
  skill_dir="${PLUGIN_DIR}/skills/coding-workflow"
  ```

  六项检查按顺序：

  | 序 | 查什么 | 判定 | 不满足时 |
  |:---|:---|:---|:---|
  | 1 | `SKILL.md` 在不在 | `[ -f "${skill_dir}/SKILL.md" ]` | `fail` 一笔后 `exit 1` |
  | 2 | frontmatter 两个字段 | `grep -F -x -q 'name: coding-workflow'` 与 `grep -F -x -q 'disable-model-invocation: true'` 各一次 | 每缺一个 `fail` 一笔，继续 |
  | 3 | 骨架在不在 | `[ -f "${skill_dir}/references/plan.md" ]` | `fail` 一笔，继续 |
  | 4 | 正文里的产物文件名 | `grep -F -q` 逐个匹配 `map.md`、`issues/`、`glossary.md`、`requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md`、`plan.md`、`stage-design-N.md`、`stage-plan-N.md` | 每缺一个 `fail` 一笔，继续 |
  | 5 | 正文里的 Status 取值 | `grep -F -q` 逐个匹配 `needs-info`、`ready`、`draft`、`frozen` | 每缺一个 `fail` 一笔，继续 |
  | 6 | 正文里的阶段小节字段 | `grep -F -q` 逐个匹配 `类型`、`目的`、`改哪些文件`、`关键实现点`、`完成判据` | 每缺一个 `fail` 一笔，继续 |

  失败文案写清缺的是哪一样，路径写全，例如 `SKILL.md 里没有产物文件名 plan.md`、`缺骨架文件 references/plan.md`、`SKILL.md 的 frontmatter 里没有 disable-model-invocation: true`。

- [ ] **Step 2: 跑校验模块，确认它现在报缺骨架。**

  Run: `bash C:/Study/shared-skills/checks/verify.sh coding-workflow-skill`

  Expected: 退出码非 0，输出里有 `FAIL: 缺骨架文件 references/plan.md`。没有这一行说明模块没在查骨架，回 Step 1。

- [ ] **Step 3: 建骨架 `plugin/skills/coding-workflow/references/plan.md`。** 内容：

  ```markdown
  # <effort 英文短名> 实施计划

  ## 目标

  ## 前提

  ## 阶段

  ### 阶段 N：<阶段名>

  **类型**：<架构设计 | 高层设计 | 开发 | 测评 | 其它>

  **目的**

  **改哪些文件**

  **关键实现点**

  **完成判据**

  ## 依赖关系

  ## 范围外

  <!-- 栏目与字段的写法见 coding-workflow 技能正文第 1 节第 3 条。 -->
  ```

- [ ] **Step 4: 再跑校验模块。**

  Run: `bash C:/Study/shared-skills/checks/verify.sh coding-workflow-skill`

  Expected: 退出码 0，没有 `FAIL:` 行。

- [ ] **Step 5: 负向验证——骨架移走时模块要报错。**

  Run: `mkdir -p C:/Study/shared-skills/.tmp && mv C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md C:/Study/shared-skills/.tmp/plan.md.bak && bash C:/Study/shared-skills/checks/verify.sh coding-workflow-skill; mv C:/Study/shared-skills/.tmp/plan.md.bak C:/Study/shared-skills/plugin/skills/coding-workflow/references/plan.md`

  Expected: 中间那次退出码非 0，输出里有 `FAIL: 缺骨架文件 references/plan.md`；`mv` 回来之后再跑一次（`bash C:/Study/shared-skills/checks/verify.sh coding-workflow-skill`）退出码 0。

### Task 3: 删规则与命令，改同步链

**Files:**
- Modify: `checks/verify.d/25-rules-sync.sh`
- Modify: `checks/verify.d/75-include-manifest.sh`
- Modify: `.claude/skills/package-offline-kit/include.json`
- Delete: `plugin/rules/coding-workflow.md`、`plugin/rules/coding-workflow-trigger.md`、`.claude/rules/coding-workflow.md`、`.claude/rules/coding-workflow-trigger.md`、`plugin/commands/coding-workflow.md`、`.claude/commands/coding-workflow.md`、`plugin/commands/.gitkeep`、`checks/verify.d/26-commands-sync.sh`

**Interfaces:**
- Consumes: Task 1 已把规则正文搬进 `SKILL.md`。
- Produces: 删空后的 `plugin/commands/` 与 `.claude/commands/` 两个目录（不存在）；改过的两个校验模块与白名单。

- [ ] **Step 1: 改 `checks/verify.d/25-rules-sync.sh` 的两处。** 第 89 行注释里的「有这四个规则同时存在两份」改成「有这两个规则同时存在两份」；第 92 行改成 `for dual_name in mattpocock-skills.md superpowers.md; do`。第 61 到 74 行不动。

- [ ] **Step 2: 改 `checks/verify.d/75-include-manifest.sh` 的四处。** 头注第 2 到 5 行删掉 `plugin/commands` 的三处提及；第 8 行 `watch` 去掉 `plugin/commands/`，改成 `# watch: plugin/rules/ plugin/skills/ .claude/skills/package-offline-kit/include.json`；第 32 到 40 行 `commandsDir` 那一段整段删掉；第 42 行去掉 `!p.startsWith('plugin/commands/')` 这一个条件。

- [ ] **Step 3: 删八份文件。**

  Run: `rm C:/Study/shared-skills/plugin/rules/coding-workflow.md C:/Study/shared-skills/plugin/rules/coding-workflow-trigger.md C:/Study/shared-skills/.claude/rules/coding-workflow.md C:/Study/shared-skills/.claude/rules/coding-workflow-trigger.md C:/Study/shared-skills/plugin/commands/coding-workflow.md C:/Study/shared-skills/plugin/commands/.gitkeep C:/Study/shared-skills/.claude/commands/coding-workflow.md C:/Study/shared-skills/checks/verify.d/26-commands-sync.sh`

  Expected: 无输出，退出码 0。

- [ ] **Step 4: 删空目录。**

  Run: `rmdir C:/Study/shared-skills/plugin/commands C:/Study/shared-skills/.claude/commands`

  Expected: 无输出，退出码 0。报「目录非空」说明还有文件没删，回 Step 3。

- [ ] **Step 5: 改 `.claude/skills/package-offline-kit/include.json`。** 删掉 `"plugin/commands"`、`"plugin/rules/coding-workflow.md"`、`"plugin/rules/coding-workflow-trigger.md"` 三条；加一条 `"plugin/skills/coding-workflow"`，放在 `"plugin/skills/authoritative-sources"` 之后、`"plugin/skills/commit"` 之前。

- [ ] **Step 6: 跑规则同步校验。**

  Run: `bash C:/Study/shared-skills/checks/verify.sh rules`

  Expected: 退出码 0，没有 `FAIL:` 行。

- [ ] **Step 7: 跑白名单校验。**

  Run: `bash C:/Study/shared-skills/checks/verify.sh include-manifest`

  Expected: 退出码 0，没有 `FAIL:` 行。

### Task 4: README、插件描述与版本号

**Files:**
- Modify: `README.md`
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 3 删完后的 `plugin/skills/`（24 个目录）与 `plugin/rules/`（18 份文件）。
- Produces: 两处 `version` 为 `1.45.0`。

- [ ] **Step 1: 取盘上的技能名与规则名。**

  Run: `ls C:/Study/shared-skills/plugin/skills; ls C:/Study/shared-skills/plugin/rules`

  Expected: 技能 24 个（含 `coding-workflow`），规则 18 份（不含 `coding-workflow.md` 与 `coding-workflow-trigger.md`）。

- [ ] **Step 2: 重写 `README.md`。** 整份只有下面五块，其余各节删掉；技能名清单与规则名清单照 Step 1 的输出抄，每个一行，不带用途说明。

  ````markdown
  # shared-skills

  跨工程共享的 Agent Skill 集合，同时是一个 Claude Code 插件。

  ## 版本

  1.45.0

  ## 技能

  <plugin/skills/ 下的目录名，每个一行>

  ## 常驻规则

  <plugin/rules/ 下的文件名，每个一行>

  ## 安装

  ```
  /plugin marketplace add zhcmeng/shared-skills
  /plugin install shared-skills@shared-skills
  ```
  ````

- [ ] **Step 3: 核对 README 的两份清单与盘上一致。**

  Run: `diff <(ls C:/Study/shared-skills/plugin/skills) <(sed -n '/^## 技能$/,/^## 常驻规则$/p' C:/Study/shared-skills/README.md | grep -v '^## ' | grep -v '^$') && diff <(ls C:/Study/shared-skills/plugin/rules) <(sed -n '/^## 常驻规则$/,/^## 安装$/p' C:/Study/shared-skills/README.md | grep -v '^## ' | grep -v '^$')`

  Expected: 两条 `diff` 都无输出、退出码 0。

- [ ] **Step 4: 改两份插件描述。** `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `description` 同一段文字，两处改法相同：规则清单里删掉「需求开发入口、需求开发流程」两项，「二十一条常驻规则」改成「十九条常驻规则」，末尾「；启动时加载，其中需求开发流程按 paths 按需加载）」改成「；启动时加载）」。括号后面的技能用途列表不动。两处 `version` 从 `1.44.3` 改成 `1.45.0`。

- [ ] **Step 5: 核对描述里的条数。**

  Run: `grep -c '十九条常驻规则' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json; grep -c '二十一条常驻规则\|需求开发入口\|需求开发流程' C:/Study/shared-skills/plugin/.claude-plugin/plugin.json C:/Study/shared-skills/.claude-plugin/marketplace.json`

  Expected: 第一条两处各是 1；第二条两处各是 0。

- [ ] **Step 6: 跑版本号校验。**

  Run: `bash C:/Study/shared-skills/checks/verify.sh version-consistency`

  Expected: 退出码 0，没有 `FAIL:` 行。

### Task 5: 全量校验与登记

**Files:**
- Modify: `.scratch/coding-guidance-skills/plan.md`

**Interfaces:**
- Consumes: Task 1 到 4 的全部改动。
- Produces: 阶段 9.1 标为已完成。

- [ ] **Step 1: 跑全量校验。**

  Run: `bash C:/Study/shared-skills/checks/verify.sh`

  Expected: 退出码 0，没有 `FAIL:` 行。

- [ ] **Step 2: 核对删除到位。**

  Run: `ls C:/Study/shared-skills/plugin/commands C:/Study/shared-skills/.claude/commands C:/Study/shared-skills/checks/verify.d/26-commands-sync.sh C:/Study/shared-skills/plugin/rules/coding-workflow.md C:/Study/shared-skills/plugin/rules/coding-workflow-trigger.md C:/Study/shared-skills/.claude/rules/coding-workflow.md C:/Study/shared-skills/.claude/rules/coding-workflow-trigger.md 2>&1 | grep -c 'No such file or directory'`

  Expected: `7`。

- [ ] **Step 3: 核对技能目录里只有正文与骨架。**

  Run: `find C:/Study/shared-skills/plugin/skills/coding-workflow -type f`

  Expected: 两行——`.../SKILL.md` 与 `.../references/plan.md`。

- [ ] **Step 4: 在 `plan.md` 登记阶段完成。** 标题 `## 阶段 9.1：coding-workflow 改成仅用户调用的技能并带上 effort 模板` 改成 `## 阶段 9.1：coding-workflow 改成仅用户调用的技能并带上 effort 模板（已完成）`，在结论来源引用块后加一段引用块，记：全量校验退出码 0、版本号 `1.45.0`、删掉的文件与目录清单、没有提交（提交由用户定）。
