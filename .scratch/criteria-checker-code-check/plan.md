# 阶段计划：criteria-checker 核对资料目录与移除复检

## 目标

按 `.scratch/criteria-checker-code-check/requirements.md` 与地图 2 张票的 `## Answer`，把改动落地：`criteria-checker` 输入参数第 4 项由「代码根目录」改为「核对资料目录」（代码、skill 等），主模型派单时按被审文档给出；移除复检（`criteria-checker` 只派一次，不符合项分拣处理完后交用户批准）；改六处正文与两处版本号，其他规则一律不加；不做测评、不做 skill-judge。

## 前提

- `.scratch/criteria-checker-code-check/map.md` 的 2 张票全部 `resolved`，`Not yet specified` 清空。
- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 为 ready。
- 本次测评「不进行」（用户 2026-12-27 回答），不设测评阶段。
- `skill-judge`：用户 2026-12-27 回答「不进行」，不出问题清单、不做交付前复查。
- `architecture-design.md` 与 `high-level-design.md` 的 `Status` 为 frozen（阶段 1、2 完成后）。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 2026-12-27 用户确认不适用，`architecture-design.md` 已按不适用模板写好并 `Status: frozen`。

**类型**：架构设计

**目的**

不适用。依据：本需求只改技能文档（`plugin/skills/*/SKILL.md`、`coding-workflow/references/criteria-checker-dispatch.md`）与插件 agent 的 Markdown 定义（`plugin/agents/criteria-checker.md`）、两处版本号，不改变本仓库的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

**改哪些文件**

- `.scratch/criteria-checker-code-check/architecture-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:architecture-design` 模板的「不适用模板」，当前会话写 `architecture-design.md` 的结论与依据，用户确认后 `Status` 记 `frozen`；不做技术检查，不派 `criteria-checker`，不发起 `domain-modeling`。

**完成判据**

- `.scratch/criteria-checker-code-check/architecture-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 2：高层设计（全局）（已完成）

> 2026-12-27 用户确认不适用，`high-level-design.md` 已按不适用模板写好并 `Status: frozen`。

**类型**：高层设计

**目的**

不适用。依据：本需求没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界的设计内容；改的是技能正文与 agent 定义文本。

**改哪些文件**

- `.scratch/criteria-checker-code-check/high-level-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:high-level-design` 模板的「不适用模板」，当前会话写 `high-level-design.md` 的结论与依据，用户确认后 `Status` 记 `frozen`；不做技术检查，不派 `criteria-checker`，不发起 `domain-modeling`。

**完成判据**

- `.scratch/criteria-checker-code-check/high-level-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 3：落地 criteria-checker 核对资料目录与移除复检（已完成）

> 2026-12-27 按 `stages/stage-plan-3.md` 执行完 6 个任务，改动在工作区、未提交（主目录停在 main，未获 commit 指示）。结果：六处正文与两处版本号按设计改好（`criteria-checker.md`、`criteria-checker-dispatch.md`、`coding-workflow/SKILL.md`、三个设计技能 `SKILL.md`、`plugin.json` 与 `marketplace.json` 1.46.9）；`plugin/` 下「复检」「代码根目录」0 命中；四个技能 `check_links.py` 通过；`bash checks/verify.sh` 全部通过；最终审查 Approve（唯一 Minor 的 166 行措辞已修并重跑检查通过）。

**类型**：开发

**目的**

按 2 张票的 Answer 改好六处正文与两处版本号：`criteria-checker` 输入参数第 4 项改为核对资料目录；派单把核对资料目录给 `criteria-checker`；移除复检。

**改哪些文件**

- `plugin/agents/criteria-checker.md`
- `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`
- `plugin/skills/coding-workflow/SKILL.md`
- `plugin/skills/architecture-design/SKILL.md`
- `plugin/skills/high-level-design/SKILL.md`
- `plugin/skills/detailed-design/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `.scratch/criteria-checker-code-check/stages/stage-design-3.md`、`stages/stage-plan-3.md`

**关键实现点**

1. 走 `superpowers:brainstorming` + `shared-skills:detailed-design` 写 `stages/stage-design-3.md`，经 `domain-modeling`、技术检查（`brainstorming` 的 builder check + `criteria-checker` 核对 15 条详细层判据）、用户批准后，用 `superpowers:writing-plans` 写 `stages/stage-plan-3.md`，确认后执行。
2. `criteria-checker.md`：第 18 行输入参数第 4 项「代码根目录」改「核对资料目录」（代码、skill 等，由调用方决定给哪些；给了才用 Read、Grep、Glob 查，没给不查）；第 20 行「代码根目录未给……」同词改写；删第 68–70 行「## 复检」节。
3. `criteria-checker-dispatch.md`：标题去「复检」；第 10 行「代码根目录可选，给了才查」改为「核对资料目录可选（代码、skill 等），按被审文档由主模型自行决定给哪些，给了才查」；删「复检」节（第 21–23 行）；「不符合项的分拣」节保留。
4. `coding-workflow/SKILL.md` 第 165 行「按它做不符合项的分拣、复检与判据导出」改为「按它做不符合项的分拣与判据导出」；第 166 行「以 `判据核对通过` 为通过依据」句重写为：`criteria-checker` 派一次、不符合项分拣处理完后交用户批准，不再以 `判据核对通过` 为通过依据。
5. 三个设计技能 `SKILL.md` 第 34 行「不符合项的分拣、复检与判据导出」改为「不符合项的分拣与判据导出」。
6. 两处版本号 1.46.8 → 1.46.9（抬最后一位）。
7. 其他一律不加；不动 `evals/`、各层 `criteria.md`、`language-idioms` 判据文件、第三方缓存与未列文件。

**完成判据**

- 按 `requirements.md` 范围内各项改好，改动处与 2 张票 Answer 一致。
- `bash checks/verify.sh` 通过；两处版本号一致（1.46.9）。
- `evals/`、各层 `criteria.md`、`language-idioms` 判据文件、第三方缓存及未列文件未改动；未加新的规则、返回格式或报缺行。
- 不建测评阶段、不跑测；不做 `skill-judge` 复查。

**设计文档**

`stages/stage-design-3.md`、`stages/stage-plan-3.md`

**结论来源**

`.scratch/criteria-checker-code-check/requirements.md`、`.scratch/criteria-checker-code-check/map.md` 与 2 张票的 `## Answer`

## 依赖关系

阶段 2 依赖阶段 1 的不适用确认；阶段 3 依赖阶段 1、2 冻结。三个阶段依次执行；无测评阶段。

## 范围外

- 新增规则：不设「缺代码根目录」报缺行；不加「给了就要匹配核对」「对不上文字反馈」「通用核对规则加一条核对资料」等新规则、新返回格式；不加「对不上反馈处理」一节；`SendMessage` 随复检去掉。
- 测评：不进行；不改 `evals/` 下任何测试项 yaml、配置、`numbering.json` 与测评方案；不跑测。
- `skill-judge`：用户明确不进行，不做现状核对、不出问题清单、不做交付前复查。
- 第三方 skill：不改第三方 `superpowers` 与 `mattpocock-skills` 缓存与上游源码；不重复、不覆盖、不修改其规则。
- 判据文件：不改各层 `criteria.md` 与 `language-idioms` 判据文件。
- 工具与模型：不改 `criteria-checker` 的 `tools`（`Read, Grep, Glob` 不变）与 `model` 参数。
- 其它：不改 `coding-workflow/SKILL.md` 与三个设计技能里票 01 已定范围之外的其它内容；不改 `coding-workflow/references/plan.md`、`docs/`、`checks/`、`GLOSSARY.md` 与其它技能。
