# 阶段计划：详细设计技术检查的审核子代理并发

## 目标

按 `.scratch/detailed-design-parallel-review/requirements.md` 与地图 2 张票的 `## Answer`，把改动落地：开发阶段（详细设计）技术检查里，原文要求 builder check 的档位同一条消息同时派出 builder check 与 `criteria-checker`；两边都回来后统一分拣、合并改文档；先交 Theirs 问题再交批准；不重派、不复检。只改 `plugin/skills/coding-workflow/SKILL.md` 第 73、165、166 行与两处版本号；不做测评、不做 skill-judge。

## 前提

- `.scratch/detailed-design-parallel-review/map.md` 的 2 张票全部 `resolved`，`Not yet specified` 清空。
- `requirements.md` 与 `nonfunctional-requirements.md` 的 `Status` 为 ready。
- 本次测评「不进行」（用户 2026-12-27 回答），不设测评阶段。
- `skill-judge`：用户 2026-12-27 回答「不进行」，不出问题清单、不做交付前复查。
- `architecture-design.md` 与 `high-level-design.md` 的 `Status` 为 frozen（阶段 1、2 完成后）。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 2026-12-27 用户确认不适用，`architecture-design.md` 已按不适用模板写好并 `Status: frozen`。

**类型**：架构设计

**目的**

不适用。依据：本需求只改技能文档 `plugin/skills/coding-workflow/SKILL.md` 与两处版本号配置，不改变本仓库的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

**改哪些文件**

- `.scratch/detailed-design-parallel-review/architecture-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:architecture-design` 模板的「不适用模板」，当前会话写 `architecture-design.md` 的结论与依据，用户确认后 `Status` 记 `frozen`；不做技术检查，不派 `criteria-checker`，不发起 `domain-modeling`。

**完成判据**

- `.scratch/detailed-design-parallel-review/architecture-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 2：高层设计（全局）（已完成）

> 2026-12-27 用户确认不适用，`high-level-design.md` 已按不适用模板写好并 `Status: frozen`。

**类型**：高层设计

**目的**

不适用。依据：本需求没有跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界的设计内容；改的是技能正文文本。

**改哪些文件**

- `.scratch/detailed-design-parallel-review/high-level-design.md`（不适用结论文档）。

**关键实现点**

读 `shared-skills:high-level-design` 模板的「不适用模板」，当前会话写 `high-level-design.md` 的结论与依据，用户确认后 `Status` 记 `frozen`；不做技术检查，不派 `criteria-checker`，不发起 `domain-modeling`。

**完成判据**

- `.scratch/detailed-design-parallel-review/high-level-design.md` 按不适用模板写好，`Status: frozen`（用户确认后）。

### 阶段 3：落地详细设计技术检查两审核子代理并发（已完成）

> 2026-12-27 按 `stages/stage-plan-3.md` 执行完 4 个任务，改动在工作区、未提交（主目录停在 main，未获 commit 指示）。结果：`plugin/skills/coding-workflow/SKILL.md` 第 73、165、166 行与第 166 行后新增子项按设计改好；两处版本号 1.46.11；`bash checks/verify.sh` 全部通过、`check_links.py` 无坏链；最终审查（fresh reviewer）Critical 0、Important 0、Minor 2 条按用户 2026-12-27 指示已修（`SKILL.md:167` 括注、`SKILL.md:73` 小改档位落点；设计与计划引文同步改，task-1..4 检查与 `verify.sh` 重跑通过）。

**类型**：开发

**目的**

按 2 张票的 Answer 把开发阶段（详细设计）技术检查的两个审核子代理从线性先后改为并发执行：同一条消息同时派出 builder check 与 `criteria-checker`；两边结果都回来后统一分拣、合并改文档；先交 Theirs 问题再交批准；不重派、不复检。

**改哪些文件**

- `plugin/skills/coding-workflow/SKILL.md`（第 73、165、166 行）
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `.scratch/detailed-design-parallel-review/stages/stage-design-3.md`、`stages/stage-plan-3.md`

**关键实现点**

1. 走 `superpowers:brainstorming` + `shared-skills:detailed-design` 写 `stages/stage-design-3.md`，经 `domain-modeling`、技术检查（builder check + `criteria-checker` 核对 15 条详细层判据）、用户批准后，用 `superpowers:writing-plans` 写 `stages/stage-plan-3.md`，确认后执行。
2. `plugin/skills/coding-workflow/SKILL.md` 第 73 行流程图：「按原文规模分档做技术检查：builder check → criteria-checker → 用户批准」改成并发表述：原文要求 builder check 的档位同时派 builder check 与 `criteria-checker`，两边都回来统一处理，再交用户批准。
3. 第 165 行「技术检查」通则：写清原文要求 builder check 的档位，builder check 与 `criteria-checker` 同一条消息同时派出；两边都回来后由主模型统一分拣、合并改文档（先 builder check 三堆，再 `criteria-checker` 不符合项；先交 Theirs 问题，用户回答后再交最终文档请求批准；不重派、不复检）。冲突照现有分拣规则办，不另立条款。
4. 第 166 行：把「`criteria-checker` 只派一次」与「还须完成 builder check 原文的流程」按并发对齐，保留不复检。
5. 两处版本号 1.46.10 → 1.46.11（抬最后一位）。
6. 其它文件一律不动；不动 `evals/`、各层 `criteria.md`、`language-idioms` 判据文件、第三方缓存与未列文件。

**完成判据**

- 按 `requirements.md` 范围内各项改好，改动处与 2 张票 Answer 一致。
- `bash checks/verify.sh` 通过；两处版本号一致（1.46.11）。
- `plugin/skills/detailed-design/SKILL.md`、`criteria-checker-dispatch.md`、`plugin/agents/criteria-checker.md`、各层 `criteria.md`、`evals/`、第三方缓存及未列文件未改动；未新增流程节点、审查技能或冲突条款。
- 不建测评阶段、不跑测；不做 `skill-judge` 复查。

**设计文档**

`stages/stage-design-3.md`、`stages/stage-plan-3.md`

**结论来源**

`.scratch/detailed-design-parallel-review/requirements.md`、`.scratch/detailed-design-parallel-review/map.md` 与 2 张票的 `## Answer`

## 依赖关系

阶段 2 依赖阶段 1 的不适用确认；阶段 3 依赖阶段 1、2 冻结。三个阶段依次执行；无测评阶段。

## 范围外

- 阶段 1、2 的技术检查：只有 `criteria-checker` 一个审核子代理，无并发问题，不改。
- 小改档位（原文不做 builder check）与原文不写设计文档的档位：照旧，不涉及并发。
- 新增规则：不另立冲突条款；不新增流程节点、不新增审查技能；不加复检、重派规则。
- 其它文件：不改 `plugin/skills/detailed-design/SKILL.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/agents/criteria-checker.md`、各层 `criteria.md`、`language-idioms` 判据文件、`coding-workflow/references/plan.md`、`docs/`、`checks/`、`GLOSSARY.md` 与其它技能。
- 第三方 skill：不改第三方 `superpowers` 与 `mattpocock-skills` 缓存与上游源码；不重复、不覆盖、不修改其规则。
- 测评：不进行；不改 `evals/` 下任何测试项 yaml、配置、`numbering.json` 与测评方案；不跑测。
- `skill-judge`：用户明确不进行，不读判据、不出问题清单、不做交付前复查。
