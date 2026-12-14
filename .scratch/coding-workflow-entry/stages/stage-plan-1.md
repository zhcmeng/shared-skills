# 入口命令架构实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

> **执行状态（2026-12-13）：** Task 1-4 的实现与验证步骤已完成（Task 2 Step 1 要求先看旧实现 FAIL，因旧实现已直接改写、无法重演；其余验证均已执行），Task 5 全量检查通过。计划里的各次提交都未执行，等用户指示后统一提交。

**Goal:** 落地入口命令的架构：命令源入库、插件命令目录占位、`26` 负责同步、离线包清单覆盖命令目录。

**Architecture:** `.claude/commands/` 是命令唯一源，`plugin/commands/` 是随插件分发的产物，由 `26-commands-sync.sh` 同步。`.gitignore` 放行源目录，`.gitkeep` 占住产物目录。不扩展 SessionStart hook。

**Tech Stack:** Bash（检查模块）、Node.js（`75` 解析 JSON）、git。

**Spec:** `.scratch/coding-workflow-entry/stages/stage-design-1.md`（全局结论见 `.scratch/coding-workflow-entry/architecture-design.md`）

## Global Constraints

- 命令的 frontmatter 与正文按票 01 的定稿，不在本阶段改文本。
- 命令必须保留 `disable-model-invocation: true`。
- `26-commands-sync.sh` 必须允许命令目录里有 0 个 `.md`。
- `plugin/commands/.gitkeep` 不能被 `26` 删除。
- 两个版本号文件必须一致：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`。
- 不改 `plugin/hooks/session-start`。

## Review Focus

- 源目录为空：`26` 不报错，`.gitkeep` 保留，`verify.sh` 的 watch 前置检查仍通过。
- 产物被手改：`26` 把它覆盖回源的内容。
- 源里删掉一个命令：产物里对应的 `.md` 也被删掉。
- `.gitignore` 放行 `.claude/commands/` 后，`.claude/` 下其他未放行的内容仍被忽略。
- 离线包清单缺 `plugin/commands`：`75` 报出缺失。

---

### Task 1: 放行命令源并占住产物目录

**Files:**
- Modify: `.gitignore`
- Create: `plugin/commands/.gitkeep`

**Interfaces:**
- Consumes: 无。
- Produces: `.claude/commands/` 可被 git 跟踪；`plugin/commands/` 目录在版本库里始终存在。

- [ ] **Step 1: 确认当前忽略状态**

Run: `git -C "c:/Study/shared-skills" check-ignore -v .claude/commands/coding-workflow.md`
Expected: 输出命中 `.gitignore` 的 `.claude/*`。

- [ ] **Step 2: 修改 `.gitignore`**

在现有 `.claude/*` 放行规则旁加一行：

```text
!.claude/commands/
```

- [ ] **Step 3: 验证放行只影响命令目录**

Run: `git -C "c:/Study/shared-skills" check-ignore -v .claude/commands/coding-workflow.md`
Expected: 无输出（不再被忽略）。

Run: `git -C "c:/Study/shared-skills" check-ignore -v .claude/settings.local.json`
Expected: 仍命中 `.gitignore` 的忽略规则（未放行的内容保持忽略）。

- [ ] **Step 4: 创建占位文件**

Create: `plugin/commands/.gitkeep`，内容为空。

Run: `git -C "c:/Study/shared-skills" status --short plugin/commands`
Expected: 列出 `.gitkeep`（新文件）与已有的 `coding-workflow.md`。

- [ ] **Step 5: 提交**

```bash
git -C "c:/Study/shared-skills" add .gitignore plugin/commands/.gitkeep .claude/commands/coding-workflow.md
git -C "c:/Study/shared-skills" commit -m "chore(commands): 放行命令源目录并占住插件命令目录"
```

---

### Task 2: 把 `26` 改成同步脚本

**Files:**
- Modify: `checks/verify.d/26-commands-sync.sh`

**Interfaces:**
- Consumes: `.claude/commands/*.md`（源）、`plugin/commands/`（产物目录）。
- Produces: `plugin/commands/*.md` 与源内容一致；源里删掉的 `.md` 在产物里被删除。

行为要求：

- 源目录 `.claude/commands/` 不存在时 `fail`。
- 产物目录不存在时 `mkdir -p`。
- 每个源 `.md`：产物缺文件或内容不同就 `cp`；内容相同跳过。
- 产物里每个 `.md`：源里没有同名文件就 `rm`。
- 只处理 `.md`，不碰 `.gitkeep`。
- 源目录 0 个 `.md` 时不 `fail`。
- `# watch: .claude/commands/ plugin/commands/` 保持可被 `verify.sh` 解析。

- [ ] **Step 1: 写验证场景（临时命令文件）**

Create: `.claude/commands/zz-sync-probe.md`，内容为一行 `probe-v1`。

Run: `bash "c:/Study/shared-skills/checks/verify.sh" commands`
Expected: 通过前先看到产物差异；若 `26` 仍是旧的只比对实现，应 FAIL 并指出 `plugin/commands/zz-sync-probe.md` 缺失。

- [ ] **Step 2: 重写 `26-commands-sync.sh`**

按上面的行为要求实现；注释写明「这里代改 `plugin/commands/`，与 25 的只校验不同」。

- [ ] **Step 3: 验证同步与幂等**

Run: `bash "c:/Study/shared-skills/checks/verify.sh" commands`
Expected: PASS；`plugin/commands/zz-sync-probe.md` 存在且内容为 `probe-v1`。

再次运行同一条命令，Expected: PASS，产物文件时间戳不变（内容一致时跳过）。

- [ ] **Step 4: 验证产物被手改后会覆盖回源**

把 `plugin/commands/zz-sync-probe.md` 的内容改成 `tampered`，Run: `bash "c:/Study/shared-skills/checks/verify.sh" commands`
Expected: PASS；产物内容恢复为 `probe-v1`。

- [ ] **Step 5: 验证源改动会同步**

修改 `.claude/commands/zz-sync-probe.md` 为 `probe-v2`，Run: `bash "c:/Study/shared-skills/checks/verify.sh" commands`
Expected: PASS；产物内容变为 `probe-v2`。

- [ ] **Step 6: 验证源删除会删产物**

Run: `rm "c:/Study/shared-skills/.claude/commands/zz-sync-probe.md"`，再 Run: `bash "c:/Study/shared-skills/checks/verify.sh" commands`
Expected: PASS；`plugin/commands/zz-sync-probe.md` 已被删除；`.gitkeep` 仍在。

- [ ] **Step 7: 验证空目录不报错**

Run: `bash "c:/Study/shared-skills/checks/verify.sh" commands`
Expected: PASS；`plugin/commands/` 只剩 `.gitkeep`。

- [ ] **Step 8: 提交**

```bash
git -C "c:/Study/shared-skills" add checks/verify.d/26-commands-sync.sh
git -C "c:/Study/shared-skills" commit -m "chore(commands): 26 改为从项目命令同步插件产物"
```

---

### Task 3: 让 `75` 与离线包清单覆盖命令目录

**Files:**
- Modify: `checks/verify.d/75-include-manifest.sh`
- Modify: `.claude/skills/package-offline-kit/include.json`

**Interfaces:**
- Consumes: `include.json`、`plugin/commands/*.md`、`plugin/rules/`、`plugin/skills/`。
- Produces: 清单缺 `plugin/commands` 或列了不存在的路径时，`75` 报错。

行为要求：

- `include.json` 的 `include` 数组包含 `"plugin/commands"`。
- `plugin/commands/*.md` 逐个检查：清单里有目录条目 `plugin/commands`，或逐个列出该文件，都算覆盖。
- 清单里列出的 `plugin/commands/...` 路径必须存在。
- 清单列了 `plugin/commands` 但目录不存在时 `fail`。
- `# watch:` 包含 `plugin/commands/`。

- [ ] **Step 1: 验证清单缺项会报错**

临时从 `include.json` 删掉 `"plugin/commands"`，Run: `bash "c:/Study/shared-skills/checks/verify.sh" include`
Expected: FAIL，报「白名单缺 plugin/commands/coding-workflow.md」。

- [ ] **Step 2: 恢复清单条目并验证通过**

把 `"plugin/commands"` 放回 `include.json`，Run: `bash "c:/Study/shared-skills/checks/verify.sh" include`
Expected: PASS。

- [ ] **Step 3: 验证列了不存在的路径会报错**

临时在 `include.json` 加 `"plugin/commands/not-there.md"`，Run: `bash "c:/Study/shared-skills/checks/verify.sh" include`
Expected: FAIL，报「白名单列了盘上不存在的 plugin/commands/not-there.md」。

- [ ] **Step 4: 恢复并提交**

删除临时条目，Run: `bash "c:/Study/shared-skills/checks/verify.sh" include`
Expected: PASS。

```bash
git -C "c:/Study/shared-skills" add checks/verify.d/75-include-manifest.sh .claude/skills/package-offline-kit/include.json
git -C "c:/Study/shared-skills" commit -m "chore(commands): 离线包清单与检查覆盖命令目录"
```

---

### Task 4: 触发规则两份删半句

**Files:**
- Modify: `plugin/rules/coding-workflow-trigger.md`
- Modify: `.claude/rules/coding-workflow-trigger.md`

**Interfaces:**
- Consumes: 票 01 定稿的触发规则文本。
- Produces: 两份规则都不含「模型不能自行调用，」半句，且逐字一致。

- [ ] **Step 1: 核对两份文本**

Run: `grep -n "模型不能自行调用" "c:/Study/shared-skills/plugin/rules/coding-workflow-trigger.md" "c:/Study/shared-skills/.claude/rules/coding-workflow-trigger.md"`
Expected: 无输出（已删）；有输出则删掉这半句，保留「需求到手后先请用户输入 `/mattpocock-skills:wayfinder`」。

- [ ] **Step 2: 验证两份一致**

Run: `cmp "c:/Study/shared-skills/plugin/rules/coding-workflow-trigger.md" "c:/Study/shared-skills/.claude/rules/coding-workflow-trigger.md"`
Expected: 无输出。

- [ ] **Step 3: 跑规则检查**

Run: `bash "c:/Study/shared-skills/checks/verify.sh" rules`
Expected: PASS。

- [ ] **Step 4: 提交**

```bash
git -C "c:/Study/shared-skills" add plugin/rules/coding-workflow-trigger.md .claude/rules/coding-workflow-trigger.md
git -C "c:/Study/shared-skills" commit -m "chore(rules): 触发规则删去模型不能自行调用半句"
```

---

### Task 5: 全量检查

**Files:** 无新增或修改。

- [ ] **Step 1: 跑全量检查**

Run: `bash "c:/Study/shared-skills/checks/verify.sh"`
Expected: 全部模块 PASS，包括 `25-rules-sync`、`26-commands-sync`、`75-include-manifest`。

- [ ] **Step 2: 确认工作区状态**

Run: `git -C "c:/Study/shared-skills" status --short`
Expected: 只剩本计划范围外的既有改动；`plugin/commands/` 与 `.claude/commands/` 已入库。

- [ ] **Step 3: 提交（若还有未提交的本计划改动）**

```bash
git -C "c:/Study/shared-skills" add -A -- .gitignore plugin/commands .claude/commands checks/verify.d/26-commands-sync.sh checks/verify.d/75-include-manifest.sh .claude/skills/package-offline-kit/include.json
git -C "c:/Study/shared-skills" commit -m "chore(commands): 入口命令架构落地"
```
