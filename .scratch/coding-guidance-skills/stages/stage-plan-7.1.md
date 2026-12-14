# 改 coding-workflow.md Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** 按票 09 至票 12 改两份规则副本，新增一条短常驻触发规则，让常驻规则与六门技能一致，不做新需求的会话不再加载详细流程规则，某层或某份需求文档不适用时只写结论并按既有状态取值走到下一层。

**Architecture:** 拆两条规则。短规则 `coding-workflow-trigger.md` 无 frontmatter，启动时加载，只写需求入口。详细规则 `coding-workflow.md` 加 YAML 列表形式的 `paths`，只在读写 `.scratch/` 下文件时加载，正文按流程节点分六节；第 2 节写非功能约束整份不适用时的结论写法（状态仍 `ready`），第 3 节另写「不适用层的处理」（结论文档冻结，不进设计技能流程）。两份规则各有插件级源与项目级副本，逐字一致。

**Tech Stack:** Markdown、Git、Bash（`checks/verify.sh`）、Claude Code 的 `InstructionsLoaded` hook（验证规则加载行为）。

**Spec:** [阶段 7.1 设计](stage-design-7.1.md)

## Global Constraints

- 只改设计文档「改哪些文件」列出的文件：两份 `coding-workflow.md`、两份 `coding-workflow-trigger.md`、`checks/verify.d/25-rules-sync.sh`、`README.md`、`.claude/skills/package-offline-kit/include.json`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`。
- 不适用层的处理照设计文档第 3 节：判断写在 `plan.md` 阶段小节的「目的」里，结论文档只写「本层不适用」与依据、`Status` 走 `draft` → `frozen`，不经 `superpowers:brainstorming`、不派 builder check、不进 `superpowers:writing-plans`；规则正文不出现票号或票路径。
- 非功能约束整份不适用的写法照票 12：清单筛完没有适用条目时，`nonfunctional-requirements.md` 只写「本需求不涉及非功能约束」与依据，`Status` 仍走 `ready`；不新增状态取值，不改技能。
- 详细规则的 frontmatter 用 YAML 列表形式，两个 pattern：`".scratch/**"` 与 `"**/.scratch/**"`。
- 短规则无 frontmatter，正文两段，照设计文档「加载方式与 frontmatter」一节。
- 调用处技能名一律写全名带前缀：`mattpocock-skills:wayfinder`、`superpowers:brainstorming`、`superpowers:writing-plans`、`superpowers:executing-plans`、`superpowers:subagent-driven-development`、`shared-skills:requirements-doc`、`shared-skills:nonfunctional-requirements`、`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design`、`shared-skills:language-idioms`；产物表的产出者列与目录树说明可用角色名（`wayfinder`、`brainstorming`、`writing-plans`），它们标注谁产出，不是调用指令。
- 规则正文不引用 `.scratch/` 下的票，不出现时间或工作量估计。
- 第 6 节 Issue、triage 与领域文档逐字保留，只改标题编号。
- 不抬版本号，留给阶段 10。
- 提交要用户授权；没有授权就在 `plan.md` 阶段 7.1 注明「未提交」。
- 下面的命令都在仓库根运行。每次打开新命令会话，先设置变量：

```bash
repo="$(git -C "$PWD" rev-parse --show-toplevel)"
rules="$repo/plugin/rules"
verify="$repo/.tmp/stage7-verify"
```

## Review Focus

下面九种易错情形由任务 2、3 逐项检查：

1. 详细规则的总述里又出现「每个需求都从 wayfinder 开始」，与短规则重复：用户在评审时专门问过会不会进上下文两次，这句只能出现在短规则里。（重复注入）
2. 短规则被误加 frontmatter，变成按 `paths` 加载：入口在启动时缺席，模型不会提示用户跑 wayfinder。（入口缺席）
3. `paths` 写成逗号字符串而不是 YAML 列表：本机 2.1.332 支持列表，统一用列表。（格式）
4. 第 6 节被顺手改动：要求逐字保留，只把标题编号从 `## 3.` 改成 `## 6.`。（原文保留）
5. 产物表漏掉四份文档中的某一份，或模板来源写错：四份是 `requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md`。（产物完整性）
6. 图里技能名用简写（`brainstorming` 而不是 `superpowers:brainstorming`）：简写会让模型分不清指哪门技能。（全名）
7. 不适用层被写成完全跳过，或结论文档不冻结：`high-level-design` 要求 `architecture-design.md` frozen，`detailed-design` 要求两份全局文档 frozen；少建文档或状态不冻结会让下一层卡住。（前置断链）
8. 图与产物表没有适配不适用层：图里没有「不适用」分支，产物表把两份全局设计文档的产出者只写成阶段 1、2 的 brainstorming，没写「不适用时当前会话」。（图与表漏项）
9. 非功能约束整份不适用被写成不建文档或新增状态：三份设计技能的前置都要求 `nonfunctional-requirements.md` 的 `Status` 为 `ready`；不建或新增取值会让下一层卡住。（需求前置断链）

---

### Task 1：新增短规则与同步校验，补 README

**文件**

- 新增 `plugin/rules/coding-workflow-trigger.md`
- 新增 `.claude/rules/coding-workflow-trigger.md`
- 修改 `checks/verify.d/25-rules-sync.sh`（双副本列表）
- 修改 `README.md`（常驻规则表与数量、加载方式总述）
- 修改 `.claude/skills/package-offline-kit/include.json`（白名单）
- 修改 `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（description）

**输入与产出：** 输入是设计文档「加载方式与 frontmatter」一节与「改哪些文件」表。产出是一条启动时加载的短规则、它的项目级副本、同步校验的新列表项、README 与两份插件描述、离线包白名单；任务 3 的加载验证依赖这个文件。

- [ ] **步骤 1：改同步校验的双副本列表**

把 `checks/verify.d/25-rules-sync.sh` 里的这一行：

```bash
for dual_name in coding-workflow.md mattpocock-skills.md superpowers.md; do
```

改成：

```bash
for dual_name in coding-workflow.md coding-workflow-trigger.md mattpocock-skills.md superpowers.md; do
```

- [ ] **步骤 2：跑校验，确认它失败**

Run: `bash "$repo/checks/verify.sh" rules`

Expected: FAIL，报缺 `.claude/rules/coding-workflow-trigger.md` 或两份内容不一致。这是预期的红灯。

- [ ] **步骤 3：创建插件级短规则**

新增 `plugin/rules/coding-workflow-trigger.md`，全文：

```markdown
每个需求都从 wayfinder 开始。模型不能自行调用，需求到手后先请用户输入 `/mattpocock-skills:wayfinder`。

后续流程（需求环节、`plan.md`、设计阶段、产物与状态）见 `coding-workflow` 规则。
```

- [ ] **步骤 4：创建项目级副本**

Run: `cp "$rules/coding-workflow-trigger.md" "$repo/.claude/rules/coding-workflow-trigger.md"`

Expected: 命令退出 0，两份文件逐字相同。

- [ ] **步骤 5：跑校验，确认通过**

Run: `bash "$repo/checks/verify.sh" rules`

Expected: PASS，无 FAIL。

- [ ] **步骤 6：补 README**

在 `README.md` 的「常驻规则」一节：

1. 把「插件带二十条常驻规则」改成「插件带二十一条常驻规则」。
2. 在「需求开发流程」那一行前加一行：

```markdown
| 需求开发入口（`plugin/rules/coding-workflow-trigger.md`） | 启动时加载 |
```

3. 把「需求开发流程（`plugin/rules/coding-workflow.md`）」那一行的「同上」改成「带 `paths`，读写 `.scratch/` 下文件时加载」。
4. 在「常驻规则」一节的加载说明里、现有「里面的 `*.md` 会和 `CLAUDE.md` 一起自动加载」一句后面补一句：「带 `paths` 的规则例外：它们在 Read、Write、Edit 匹配文件时才加载。」

- [ ] **步骤 7：改离线包白名单与两份插件描述**

1. `.claude/skills/package-offline-kit/include.json` 的 `include` 列表里，`plugin/rules/coding-workflow.md` 后加一行 `"plugin/rules/coding-workflow-trigger.md",`。
2. `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 description：把「二十条常驻规则」改成「二十一条常驻规则」，在「需求开发流程」前加「需求开发入口、」。

- [ ] **步骤 8：核对 README 与配套改动**

Run:

```bash
grep -c "coding-workflow-trigger" "$repo/README.md"
grep -c "二十一条" "$repo/README.md"
grep -c "coding-workflow-trigger.md" "$repo/.claude/skills/package-offline-kit/include.json"
grep -c "二十一条常驻规则" "$repo/plugin/.claude-plugin/plugin.json"
grep -c "二十一条常驻规则" "$repo/.claude-plugin/marketplace.json"
grep -c "需求开发入口" "$repo/plugin/.claude-plugin/plugin.json"
grep -c "需求开发入口" "$repo/.claude-plugin/marketplace.json"
```

Expected: 每条输出至少 `1`，没有 `0`。

- [ ] **步骤 9：提交（用户授权后）**

```bash
git add plugin/rules/coding-workflow-trigger.md .claude/rules/coding-workflow-trigger.md checks/verify.d/25-rules-sync.sh README.md .claude/skills/package-offline-kit/include.json plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
git commit -m "feat(rules): 新增需求开发入口规则，同步 README、离线包与插件描述"
```

---

### Task 2：重写详细规则并同步副本

**文件**

- 修改 `plugin/rules/coding-workflow.md`
- 修改 `.claude/rules/coding-workflow.md`

**输入与产出：** 输入是设计文档第 1 至 5 节、票 05 至票 07、票 11 与票 12 的结论。产出是六节齐全的详细规则与它的项目级副本；任务 3 的加载验证依赖它的 `paths`。

- [ ] **步骤 1：加 frontmatter**

在 `plugin/rules/coding-workflow.md` 第一行前加：

```yaml
---
paths:
  - ".scratch/**"
  - "**/.scratch/**"
---
```

- [ ] **步骤 2：重写总述**

把现有总述替换成下面三段。第一段是原来第一段的替代，不再写「每个需求都从 wayfinder 开始」——那句只在短规则里出现。

```markdown
本规范规定从需求到实施每一步调哪门技能、产物放在哪。六门编码指导技能（`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms`）在需求环节与设计阶段被调用，各自的写法与判据按技能文档执行，不在这里重复。

没有待定决策时，`map.md`、`issues/` 建出来是空的也照常继续，下一步进入需求环节。

是否建 ticket、是否建 `glossary.md` 不预先判断，由执行过程决定：有需要定夺的决策才建 ticket，同一个东西出现多种叫法才建 `glossary.md`。这两项不要求用户事先说明。
```

- [ ] **步骤 3：写第 1 节「调用顺序」**

按设计文档「第 1 节 调用顺序」一节：图逐字用那一节的代码块，不写摘要或改写版本；图下面列四条编号说明，内容照那一节的四条。第 3 条要写拆 `plan.md` 时同时判断阶段 1、阶段 2 是否适用、判断与依据写进该阶段「目的」并经用户确认，不适用时走图里的「不适用」分支；第 4 条开头写「每个适用的设计阶段」。第 1 条的 wayfinder 入口保持全名。

- [ ] **步骤 4：写第 2 节「需求环节」**

按设计文档「第 2 节 需求环节」一节的七件事逐条写：位置、核对维度、只问缺项、两份文档、完成条件、缺口回退、非功能约束整份不适用。第 6 件写缺口回退与需求变更影响已冻结的全局设计时按第 3 节退回 `draft`。第七件写清：清单筛完没有适用条目时，文档只写「本需求不涉及非功能约束」与依据（依据按程序形态、有无数据库、有无外部调用、部署环境这几个维度写，落到需求事实），不套五个栏目，`Status` 仍 `ready`，拿不准判适用。

- [ ] **步骤 5：写第 3 节「设计阶段的技术检查与文档状态」**

按设计文档「第 3 节」的四段写：技术检查、两套文档状态、不适用层的处理、实现阶段发现设计缺陷。

1. 技术检查开头写「每个适用的设计阶段」，四门技能的判据作为 builder check 的额外输入。
2. 两套文档状态按那一节写全：需求文档条补非功能清单筛完没有适用条目时结论文档也标 `ready`、不新增取值，并写「受影响的那一份退回 `needs-info`，另一份保持 `ready`，需求环节重新核对时两份一起过一遍」；设计文档条补「需求变更影响已冻结的全局设计时，受影响的文档退回 `draft`，重新走检查与用户批准，拿不准时按受影响处理」；谁写文档谁维护状态一条含不适用层例外。
3. 不适用层的处理五条齐全：判断时机（不删阶段号、拿不准判适用）、两层职责边界、结论文档写法与状态（含示例）、不进哪些技能、判断有误的回退。
4. 实现阶段一段写执行技能全名 `superpowers:executing-plans` 与 `superpowers:subagent-driven-development`；`Spec` 字段写当前阶段的 `stages/stage-design-N.md`，全局设计由该文档开头引用；七项判据照那一节列全：公开接口、模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、状态转换。

- [ ] **步骤 6：写第 4 节「语言判据依据」**

按设计文档「第 4 节 语言判据依据」写两段：引用条目名；落点（设计文档写在依赖该判据的决定处，实施计划写在 `Global Constraints` 对应那一行，都不新增字段）。

- [ ] **步骤 7：写第 5 节「产物」**

产物目录树与产物表逐字用设计文档「第 5 节 产物」一节的代码块与表格。目录树里 `nonfunctional-requirements.md` 与两份全局设计文档的说明补「不适用时只写结论与依据」；产物表里 `nonfunctional-requirements.md` 的说明补「不适用时只写结论与依据」，两份全局设计文档的产出者写「阶段 1 的 brainstorming；不适用时当前会话」（阶段 2 同理），说明补不适用时的写法。表下面三条现有说明保留，另加两条：设计层不适用时只写结论与依据、仍照常冻结，且不产出阶段设计与实施计划；`nonfunctional-requirements.md` 不适用时只写结论与依据，`Status` 仍 `ready`。

- [ ] **步骤 8：保留第 6 节**

现有第 3 节「Issue、triage 与领域文档」的全部内容移到新编号下，标题改成 `## 6. Issue、triage 与领域文档`，正文逐字不动。

- [ ] **步骤 9：同步项目级副本**

Run: `cp "$rules/coding-workflow.md" "$repo/.claude/rules/coding-workflow.md"`

Expected: 命令退出 0。

- [ ] **步骤 10：跑校验，确认通过**

Run: `bash "$repo/checks/verify.sh" rules`

Expected: PASS，无 FAIL。

- [ ] **步骤 11：自查**

对照设计文档与 Review Focus 逐项检查：

- 总述里没有「每个需求都从 wayfinder 开始」。
- 六节齐全，节序与设计文档一致。
- 第 6 节正文与改动前逐字相同，只改了编号。
- 图里的技能名都是全名；阶段 1、2 带「不适用」与「适用」两个分支。
- 第 2 节第 7 件写明非功能约束整份不适用的写法，`Status` 仍为 `ready`。
- 产物表四份文档齐全，模板来源对；两份全局设计文档的产出者写明不适用时当前会话，说明写明不适用时只写结论与依据；`nonfunctional-requirements.md` 的说明写明不适用时只写结论与依据。
- 第 3 节「不适用层的处理」五条齐全；不适用层没有被写成完全跳过，结论文档仍要冻结。
- 需求文档状态条写明受影响的一份退回 `needs-info`、另一份保持 `ready`；设计文档条写明需求变更受影响时退回 `draft`，拿不准按受影响处理。
- 实现阶段一段的执行技能写全名，`Spec` 字段写 `stages/stage-design-N.md`。

- [ ] **步骤 12：提交（用户授权后）**

```bash
git add plugin/rules/coding-workflow.md .claude/rules/coding-workflow.md
git commit -m "feat(rules): coding-workflow 按流程节点重写并按 .scratch 限定加载，补需求环节、技术检查与文档状态"
```

---

### Task 3：整体验收与加载行为验证

**文件**

- 修改 `plan.md`：阶段 7.1 标题加「（已完成）」，引用块记提交与结果（按 `plan.md` 的约定）。
- 临时文件放 `.tmp/stage7-verify/`，验收完删掉，不提交。

**输入与产出：** 输入是任务 1、2 的产物。产出是一组通过的验收命令和一条加载行为记录；没有验收通过，阶段 7.1 不算完成。

- [ ] **步骤 1：跑规则校验**

Run: `bash "$repo/checks/verify.sh" rules`

Expected: PASS，无 FAIL。

- [ ] **步骤 2：比对两对副本**

Run:

```bash
cmp "$rules/coding-workflow.md" "$repo/.claude/rules/coding-workflow.md"
cmp "$rules/coding-workflow-trigger.md" "$repo/.claude/rules/coding-workflow-trigger.md"
```

Expected: 两条命令都无输出，退出 0。

- [ ] **步骤 3：核对六个技能名与目录名**

Run:

```bash
for s in requirements-doc nonfunctional-requirements architecture-design high-level-design detailed-design language-idioms; do
  grep -q "shared-skills:$s" "$rules/coding-workflow.md" || echo "MISSING $s"
  [ -d "$repo/plugin/skills/$s" ] || echo "NO DIR $s"
done
```

Expected: 无输出。

- [ ] **步骤 4：核对第 6 节逐字保留**

Run:

```bash
mkdir -p "$verify"
git -C "$repo" show e00d77d:plugin/rules/coding-workflow.md | sed -n '/^## 3\. Issue/,$p' | tail -n +2 > "$verify/issue-before.txt"
sed -n '/^## 6\. Issue/,$p' "$rules/coding-workflow.md" | tail -n +2 > "$verify/issue-after.txt"
diff "$verify/issue-before.txt" "$verify/issue-after.txt"
```

Expected: `diff` 无输出。`e00d77d` 是阶段 6 的交付提交，那时规则还是旧三节版本；基线用提交号而不是 `HEAD`，任务 2 提交后这条命令依然有效。

- [ ] **步骤 5：核对 frontmatter 与短规则**

Run:

```bash
head -5 "$rules/coding-workflow.md"
head -1 "$rules/coding-workflow-trigger.md"
```

Expected: 第一条输出 `---`、`paths:`、两行 pattern、`---`；第二条输出正文第一句，不是 `---`。

- [ ] **步骤 6：核对不适用层、图与产物表**

Run:

```bash
grep -c "^\*\*不适用层的处理\*\*" "$rules/coding-workflow.md"
grep -c "每个适用的设计阶段" "$rules/coding-workflow.md"
grep -c "不适用：当前会话写" "$rules/coding-workflow.md"
grep -c "不适用时当前会话" "$rules/coding-workflow.md"
grep -c "不涉及非功能约束" "$rules/coding-workflow.md"
```

Expected: 第一条输出 `1`（第 3 节小标题），第二条输出大于等于 `1`（第 1 节第 4 条与第 3 节技术检查各一处），第三条输出 `2`（图里阶段 1、2 各一处），第四条输出 `2`（产物表两行），第五条输出大于等于 `1`（第 2 节第 7 件，第 5 节表下说明可能再一处）。再人工核对三处：第 3 节该段五条与设计文档一致——判断时机、职责边界、结论文档写法与状态、不进哪些技能、判断有误的回退；图里阶段 1、2 各带「不适用」与「适用」两个分支；产物表两份全局设计文档的产出者写明不适用时当前会话、`nonfunctional-requirements.md` 的说明写明不适用时只写结论与依据。

- [ ] **步骤 7：核对同步校验列表、六节与禁用内容**

Run:

```bash
grep -c "coding-workflow-trigger.md" "$repo/checks/verify.d/25-rules-sync.sh"
grep -c "^## [1-6]\. " "$rules/coding-workflow.md"
grep -c "每个需求都从 wayfinder 开始" "$rules/coding-workflow.md"
grep -c "每个需求都从 wayfinder 开始" "$rules/coding-workflow-trigger.md"
grep -c "\.scratch/coding-guidance-skills\|见票" "$rules/coding-workflow.md"
grep -c "stage-design-N.md.*Status" "$rules/coding-workflow.md"
grep -c "stage-plan-N.md.*Status" "$rules/coding-workflow.md"
```

Expected: 第一条至少 `1`（双副本列表含短规则）；第二条输出 `6`（六节标题各一处）；第三条输出 `0`；第四条输出 `1`（这句只在短规则里）；第五到第七条都输出 `0`（规则里没有票路径、「见票」字样、阶段设计或实施计划的状态字段）。

- [ ] **步骤 8：准备加载行为验证的 hook**

创建 `.tmp/stage7-verify/settings.json`：

```json
{
  "hooks": {
    "InstructionsLoaded": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "cat >> \"$PWD/.tmp/stage7-verify/instructions.log\""
          }
        ]
      }
    ]
  }
}
```

- [ ] **步骤 9：验证不做新需求时不加载详细规则**

Run:

```bash
rm -f "$verify/instructions.log"
timeout 120 claude --settings "$verify/settings.json" -p "只回复 OK" >/dev/null 2>&1
grep '"memory_type":"Project"' "$verify/instructions.log" | grep -c "coding-workflow-trigger"
grep '"memory_type":"Project"' "$verify/instructions.log" | grep -c "coding-workflow\.md"
```

Expected: 第一条输出至少 `1`（项目级短规则启动时加载）；第二条输出 `0`（项目级详细规则未加载）。日志里还会出现 `memory_type` 为 `User` 的 `coding-workflow.md` 一行：那是本机用户级旧规则，没有 `paths`，启动时加载，已按 `memory_type` 过滤掉，不计入这两条统计。

- [ ] **步骤 10：验证读写 `.scratch/` 后加载详细规则**

Run:

```bash
rm -f "$verify/instructions.log"
timeout 120 claude --settings "$verify/settings.json" -p "用 Read 工具读取 .scratch/coding-guidance-skills/map.md 的第一行，并原样回复" >/dev/null 2>&1
grep '"memory_type":"Project"' "$verify/instructions.log" | grep "coding-workflow\.md" | grep -o '"load_reason":"[^"]*"'
```

Expected: 至少输出一行，且输出里的原因不是 `session_start`。`-p` 只跑一轮，这条验证的是首次按需加载；「加载后本次会话保持」按 Claude Code 的规则加载行为，设计文档里已按官方文档说明，不单独实测。

- [ ] **步骤 11：清理临时文件**

Run: `rm -rf "$verify"`

Expected: `.tmp/stage7-verify/` 不存在。

- [ ] **步骤 12：登记阶段完成**

按 `plan.md` 的约定改阶段 7.1 一节：标题末尾加「（已完成）」，标题下的引用块记交付提交、`bash checks/verify.sh rules` 结果、加载行为验证结果。未提交就注明，提交后补记提交号。

- [ ] **步骤 13：提交（用户授权后）**

```bash
git add .scratch/coding-guidance-skills/plan.md
git commit -m "docs(coding-guidance-skills): 登记阶段 7 完成"
```
