# 阶段 2 实施计划：requirement-clarification 接入仓库

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 给新技能补技能 README、在仓库 README 表格加一行、把版本号抬到 1.37.0，并通过仓库检查。

**Architecture:** 四步：技能 README、仓库 README 表格行、两处版本号、检查。前三步彼此独立，最后一步验证全部。

**Tech Stack:** Markdown、JSON、Bash。

**Spec:** `.scratch/requirement-clarification-skill/stages/stage-design-2.md`

## Global Constraints

- 正文用中文，文件名用英文。
- 不写仓库外路径。
- 版本号两处一致；新增技能抬中间位，1.36.3 → 1.37.0。
- 技能 README 给人看，Claude 运行时不读。

## Review Focus

- 技能 README 写入仓库外路径。
- README 与 SKILL.md 漂移：把筛选写成固定全问，或漏掉停止规则。
- 版本号只改一处，两处不一致。
- 仓库 README 新表格行破坏表格（缺首尾竖线）。
- `checks/verify.sh --changed` 挑不到改动涉及的模块。

---

### Task 1: 写技能 README.md

**Files:**
- Create: `plugin/skills/requirement-clarification/README.md`

**Interfaces:**
- Consumes: 阶段 1 的 `SKILL.md` 与 `references/checklist.md`。
- Produces: 给人看的技能说明，Claude 运行时不读。

- [ ] **Step 1: 写七节内容**

1. `# requirement-clarification`
2. 一句话：只做非功能约束的上下文技能，提供全量 18 条问题清单，供宿主技能读取。
3. 给人看的声明：Claude 运行时不读这份，读 `SKILL.md` 与 `references/checklist.md`。
4. 什么时候会触发：检查非功能约束、补性能上限、并发和超时定多少、数据规模多大、开工前把非功能需求过一遍。
5. 怎么用：宿主读取清单，按程序形态、有无数据库、有无外部调用、部署环境筛选，筛出的逐条问；答案落成「必须 / 禁止 + 数字或口径」；筛出的全部有答案才算完成；用户坚持答不出时声明需求不完整并停止。手动调用时当前对话的模型充当宿主。
6. 不做什么：不写测试用例、不做压力测试、不管功能需求与范围/输入边界、不写文件、不发起对话。
7. 文件结构：`README.md`（这份）、`SKILL.md`（主流程）、`references/checklist.md`（18 条清单）。

来源只写一句：内容据一份生命周期信息模型文档的 §2.2 整理，不写路径。

- [ ] **Step 2: 自查**

Run: `grep -n 'C:\\\\\|C:/' plugin/skills/requirement-clarification/README.md`
Expected: 无输出。

人工核对：七节齐全；「筛选」「全部答完」「用户坚持答不出时停止」与 `SKILL.md` 一致；来源只有一句、无路径。

### Task 2: 仓库 README 表格加一行

**Files:**
- Modify: `README.md`（表格最后一行 `vscode-handoff` 之后）

**Interfaces:**
- Consumes: Task 1 的技能说明。
- Produces: 表格里 `requirement-clarification` 一行。

- [ ] **Step 1: 在表格末尾加一行**

在 `vscode-handoff` 那一行之后、空行之前插入：

```markdown
| `requirement-clarification` | 给需求里的非功能约束做澄清：提供 18 条全量问题清单，覆盖性能上限、并发与超时、失败与重试、资源边界、数据规模；宿主技能按实际情况筛选，筛出的必须全部答完。只管非功能约束，不管功能与边界；不发起对话、不独立出文档。用户坚持答不出时声明需求不完整并停止。 |
```

- [ ] **Step 2: 自查**

Run: `grep -n 'requirement-clarification' README.md`
Expected: 只有新增的一行。

人工核对：行首以 `|` 开头、行尾以 `|` 结束；位于表格内，不在空行之后。

### Task 3: 版本号抬到 1.37.0

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`

**Interfaces:**
- Produces: 两处版本号一致为 1.37.0。

- [ ] **Step 1: 改 plugin.json**

`"version": "1.36.3"` → `"version": "1.37.0"`。

- [ ] **Step 2: 改 marketplace.json**

`plugins[]` 里 `shared-skills` 那一项的 `"version": "1.36.3"` → `"version": "1.37.0"`。

- [ ] **Step 3: 自查**

Run: `grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json`
Expected: 两处都是 `1.37.0`。

### Task 4: 跑仓库检查

**Files:**
- Read: 前三个任务的改动。

- [ ] **Step 1: 跑改动检查**

Run: `bash checks/verify.sh --changed`
Expected: 全部通过，无 FAIL。

若 `--changed` 没有挑到与 `plugin/`、`.claude-plugin/marketplace.json` 相关的模块，改跑全量 `bash checks/verify.sh`，期望同样通过。

- [ ] **Step 2: 对照设计文档验收**

对照 `.scratch/requirement-clarification-skill/stages/stage-design-2.md` 的「验收」：技能 README 存在且含各节；仓库 README 表格有该行；两处版本号都是 1.37.0；检查通过。列出每条是否通过。
