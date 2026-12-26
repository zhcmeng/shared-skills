# 阶段计划：设计审核与 builder check 技术检查改进

## 目标

按 `.scratch/builder-check-review/requirements.md` 与地图 6 张票的 `## Answer`，把 `coding-workflow`、三份设计技能与插件 agent 的改动落地：阶段 1/2 的技术检查改用新增的插件 agent `criteria-checker`（判据核对，可反复复检），阶段 3 的 builder check 照 `superpowers:brainstorming` 原文、15 条详细层判据交 `criteria-checker`，三份设计技能删除「只取问题清单（设计类决策票）」入口；不动测评、不改第三方 skill。

## 前提

- `.scratch/builder-check-review/map.md` 的 6 张票全部 `resolved`，`Not yet specified` 清空。
- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 为 ready。
- 本次测评「不进行」（用户明确指令「本次修改不要动测评」），不设测评阶段。
- `skill-judge`：用户明确「不进行」，不出问题清单、不做交付前复查。
- `architecture-design.md` 与 `high-level-design.md` 的 `Status` 为 frozen（阶段 1、2 完成后）。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 2026-12-26 用户确认不适用，`architecture-design.md` 已按不适用模板写好并 `Status: frozen`。

**类型**：架构设计

**目的**

不适用。依据：本需求只改技能文档（`plugin/skills/*/SKILL.md`）、新增一个插件 agent 的 Markdown 定义（`plugin/agents/criteria-checker.md`）、include 清单与版本号，不改变本仓库的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

**改哪些文件**

- `.scratch/builder-check-review/architecture-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:architecture-design` 模板的「不适用模板」，当前会话写 `architecture-design.md` 的结论与依据，用户确认后 `Status` 记 `frozen`；不做技术检查，不派 `criteria-checker`，不发起 `domain-modeling`。

**完成判据**

- `.scratch/builder-check-review/architecture-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 2：高层设计（全局）（已完成）

> 2026-12-26 用户确认不适用，`high-level-design.md` 已按不适用模板写好并 `Status: frozen`。

**类型**：高层设计

**目的**

不适用。依据：本需求没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界的设计内容；改的是技能正文与 agent 定义文本。

**改哪些文件**

- `.scratch/builder-check-review/high-level-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:high-level-design` 模板的「不适用模板」，当前会话写 `high-level-design.md` 的结论与依据，用户确认后 `Status` 记 `frozen`；不做技术检查，不派 `criteria-checker`，不发起 `domain-modeling`。

**完成判据**

- `.scratch/builder-check-review/high-level-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 3：落地设计审核与 builder check 规则改动（已完成）

> 2026-12-26 按 `stages/stage-plan-3.md` 执行完 7 个任务，改动在工作区、未提交（主目录停在 main，未获 commit 指示）。结果：新增 `plugin/agents/criteria-checker.md`；改 `coding-workflow`、三份设计技能 `SKILL.md`、`include.json`、两处版本号 1.46.8；旧表述 grep 0 命中，`builder check` 9 行；四个技能 `check_links.py` 通过；`bash checks/verify.sh` 全部通过；最终审查无 Critical / Important。

**类型**：开发

**目的**

按地图 6 张票的 Answer 改好技能文本并新增 `criteria-checker` agent，交付后可被 `coding-workflow` 与三份设计技能使用。

**改哪些文件**

- `plugin/agents/criteria-checker.md`（新增）
- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/skills/architecture-design/SKILL.md`
- `plugin/skills/high-level-design/SKILL.md`
- `plugin/skills/detailed-design/SKILL.md`
- `.claude/skills/package-offline-kit/include.json`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `.scratch/builder-check-review/stages/stage-design-3.md`、`stages/stage-plan-3.md`

**关键实现点**

1. 走 `superpowers:brainstorming` + `shared-skills:detailed-design` 写 `stages/stage-design-3.md`，经 `domain-modeling`、技术检查（`brainstorming` 的 builder check + `criteria-checker` 核对 15 条详细层判据）、用户批准后，用 `superpowers:writing-plans` 写 `stages/stage-plan-3.md`，确认后执行。
2. 新增 `plugin/agents/criteria-checker.md`：frontmatter `name: criteria-checker`、`description`、`tools: Read, Grep, Glob`、`model: sonnet`、`omitClaudeMd: true`；正文写 4 项输入参数与缺失处理、通用核对规则、判据形制分支路由（分支 A 带档位分组、分支 B 无档条目形制、形制之外）、4 行块与 `判据核对通过` 返回格式、复检限定；不写死架构/高层、条数、编号与 Erlang 条目。
3. `coding-workflow`：第 165 行按阶段写执行者与阶段 1/2 复检句（`SendMessage` 反复复检不限次数直到 `判据核对通过`，只核改动处与直接牵动处），开发阶段只引用 `brainstorming` 原文并写明判据核对交 `criteria-checker`；删去与 `brainstorming` 冲突或重述的句子；第 59、67 行流程图节点改 `criteria-checker`；第 167 行改「不派 `criteria-checker` 或 builder check」；第 188 行删「一律完整 Written Design」排除句、照 `brainstorming` 原文规模分档（只引用）；保留 coding-workflow 自有部分。
4. 三份设计技能：`architecture-design` 与 `high-level-design` 第 26、36、39 行改用 `criteria-checker`（保留判据原格式导出说明）；三份删除「只取问题清单（设计类决策票）」入口各 5 处；`detailed-design` 第 26、36、39 行改为交 `criteria-checker` 按路径读取。
5. `include.json` 加 `plugin/agents/criteria-checker.md`；两处版本号 1.46.7 → 1.46.8（抬最后一位）。
6. 不动 `evals/`、`language-idioms` 原文、第三方 skill 缓存与其它未列文件；不写 `model` 约定。

**完成判据**

- 按 `requirements.md` 范围内各项改好，改动处与 6 张票 Answer 一致。
- `bash checks/verify.sh` 通过；`include.json` 含新 agent 路径；两处版本号一致。
- `evals/`、`language-idioms` 原文、第三方缓存及未列文件未改动。
- 不建测评阶段、不跑测；不做 `skill-judge` 复查。

**设计文档**

`stages/stage-design-3.md`、`stages/stage-plan-3.md`

**结论来源**

`.scratch/builder-check-review/requirements.md`、`.scratch/builder-check-review/map.md` 与 6 张票的 `## Answer`

## 依赖关系

阶段 2 依赖阶段 1 的不适用确认；阶段 3 依赖阶段 1、2 冻结。三个阶段依次执行；无测评阶段。

## 范围外

- 测评：不改 `evals/` 下任何测试项 yaml、配置、`numbering.json` 与六份测评方案；不为 `criteria-checker` 建测评方案或测试项；不跑测、不改测；不修存量过期判据原文；冲突测试项保持原样。
- 第三方 skill：不改第三方 `superpowers` 与 `mattpocock-skills` 缓存与上游源码；不重复、不覆盖、不修改其规则。
- `language-idioms`：不改其 `SKILL.md` 与 `references/erlang.md` 原文，不新增语言判据文件。
- `skill-judge`：用户明确不进行，不做现状核对、不出问题清单、不做交付前复查。
- 其它：不写 `model` 参数规则；不改 `effort`；不改 `coding-workflow/references/plan.md`、`docs/`、`checks/`、`GLOSSARY.md` 与其它技能；不做落地后的新旧规则对照试跑。
