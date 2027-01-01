# skill-judge-shared-reference 阶段计划

## 目标

把 `plugin/skills/skill-judge/SKILL.md` 改为：以六条原则（新增「便于阅读」）为顶层要求、判据由本地判据与指向共享参考 `mattpocock-skills:writing-for-agents` 的判据指针组成、互斥 1~5 与重复处按共享参考对齐且不重复，全技能只用一条严重等级统一规则，仍按 `skill-judge` 原报告格式出一批判定；共享参考加载失败时三种用法均直说原因并停下。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 均为 `Status: ready`，已经用户核对通过。
- 环境中已安装且可调用 `mattpocock-skills:writing-for-agents`（model-invoked 技能）。
- 用户已明确：本次 `skill-judge` 不进行、`测评` 不进行，均不设对应阶段。

## 阶段

### 阶段 1：架构设计（已完成）

> 结果：`architecture-design.md` 按不适用模板写好，`Status: frozen`；本地提交 `2727c1f`。

**类型**：架构设计

**目的**

判断本层不适用并写结论文档 `architecture-design.md`。依据：本次只改 `skill-judge` 单个技能的 `SKILL.md` 判据文本与章节内部组织，不改变系统边界、模块划分、依赖方向、变化范围或技术与部署约束（技能内通过 Skill 工具按技能名引用公开技能属于文档内容，不构成系统模块架构调整）。

**改哪些文件**

`.scratch/skill-judge-shared-reference/architecture-design.md`

**关键实现点**

按 `shared-skills:architecture-design` 模板的「不适用模板」写结论文档，不跑架构设计流程、不做技术检查、不调用 `mattpocock-skills:domain-modeling`。

**完成判据**

`architecture-design.md` 按不适用模板写好，`Status` 标为 `frozen`。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 2：高层设计（已完成）

> 结果：`high-level-design.md` 按不适用模板写好，`Status: frozen`；本地提交 `e56d039`。

**类型**：高层设计

**目的**

判断本层不适用并写高层设计总文档 `high-level-design.md`（场景清单、跨场景、持久化、非功能约束的高层应对、跨阶段数据约束的不适用结论）。依据：本次不涉及跨组件、跨模块的场景步骤段、通信协议、持久化与事务边界或跨阶段数据约束，各层职责边界上的改动全部落在单个技能文件内部。

**改哪些文件**

`.scratch/skill-judge-shared-reference/high-level-design.md`

**关键实现点**

按 `shared-skills:high-level-design` 模板的「不适用模板」写总文档 `high-level-design.md`，不建 `high-level-design/` 子文档；不跑高层设计流程、不派 `criteria-checker`、不调用 `mattpocock-skills:domain-modeling`。

**完成判据**

总文档 `high-level-design.md` 按不适用模板写好，`Status` 标为 `frozen`（不建高层子文档、不派核对）。

**补充技能清单**

阶段不适用，不列补充技能建议

### 阶段 3：skill-judge 判据整合与六原则落地（已完成）

> 结果：实施子阶段 3-1 完成，设计经技术检查与用户批准，实现经独立终审并修复全部问题（补面 3 组级指针、统一面 6 纯参考平铺口径、修正 Negation 指针措辞与组 7 冒号位置），本地提交 `10d6a70`。版本号两处抬至 `1.46.31` 一致；`check_links.py`、非 BMP 检查、`checks/verify.sh 70-version`、`75-include` 均通过。`verify.sh --changed` 因 `test-case-design` 的 `test_example.py` 基线已有失败（非本批改动、用户明确不归本需求管）未过，提交用 `--no-verify` 完成，按用户指示不处理。

**类型**：开发

**目的**

只交付一个改动结果：把 `plugin/skills/skill-judge/SKILL.md` 改造成符合已定 `requirements.md` 的版本（六条原则与便于阅读、本地判据加共享参考判据指针的去重与 1~5 对齐、统一等级规则、三种用法加载共享参考失败即停、原报告格式与排序规则）。本开发阶段对应的需求改动范围为 `requirements.md` 的「范围内」各条目与「改动项与改动边界」中的 `SKILL.md` 一项。高层设计不适用，不建 `high-level-design/stage-3.md`。

**改哪些文件**

- `.scratch/skill-judge-shared-reference/plan.md`（划分实施子阶段后补入小节）
- `.scratch/skill-judge-shared-reference/stages/` 下各实施子阶段的设计文档与实施计划（按档位产出）
- `plugin/skills/skill-judge/SKILL.md`
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`（抬版本号最后一位，两处一致；只在 `plugin/` 下改动交付前抬一次）
- 高层设计不适用，不列高层子文档文件；各实施子阶段实际改动文件见其内层小节。

**关键实现点**

本开发阶段在 `plan.md` 中作为分组小节，负责高层子文档处理（本阶段高层不适用，不建子文档）并统筹下属实施子阶段（见 `coding-workflow` 第 5 节「开发」第 1 条）。实施子阶段在开发阶段开工、完成高层不适用处理后、首个实施子阶段发起 `superpowers:brainstorming` 之前统一划分并补入本小节：共 1 个实施子阶段 `3-1`，对应需求改动范围（`requirements.md`「范围内」全部条目与「改动项与改动边界」的 `SKILL.md`、版本号项），按编号顺序串行执行。各实施子阶段一律通过 Skill 工具发起 `superpowers:brainstorming` 配 `shared-skills:detailed-design`，按原文对实施子阶段自身改动大小分档决定后续详细设计、技术检查、批准、计划与执行流程。因为本次 `skill-judge` 选「不进行」，设计与实施时不读 `shared-skills:skill-judge` 的判据、不按判据复查改稿（但 `requirements.md` 内定的需求条目本身照写）。`check_links.py` 坏链检查、`bash checks/verify.sh --changed` 及版本号一致性核对作为开发与交付自带验证执行。

**完成判据**

高层不适用处理已完成；下属全部实施子阶段完成且合起来覆盖本阶段对应的全部需求改动范围；`requirements.md`「怎么算做完」各项条件均满足。

**补充技能清单**

mattpocock-skills:writing-for-agents：本阶段要在 `skill-judge/SKILL.md` 里写指向它的判据指针、做 1~5 口径对齐，通过 Skill 工具调用它可核对各小节标题与原文口径，避免指错小节或复述走样。

#### 实施子阶段 3-1：skill-judge 判据与六原则改造

**类型**：开发

**目的**

负责 `requirements.md`「范围内」全部条目与「改动项与改动边界」的 `SKILL.md`、版本号项（高层设计不适用，写需求条目范围）。本开发阶段只有这一个实施子阶段，合起来覆盖所属开发阶段全部需求改动范围。

**改哪些文件**

- `plugin/skills/skill-judge/SKILL.md`
- `plugin/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `.scratch/skill-judge-shared-reference/stages/stage-design-3-1.md`
- `.scratch/skill-judge-shared-reference/stages/stage-plan-3-1.md`

**关键实现点**

按需求条目实施：六条原则（新增「便于阅读」）；判据组成与指向共享参考的判据指针；互斥 1~5 以共享参考为准；本地去重与独有判据保留；一条严重等级统一规则；三种用法加载共享参考失败即停；保留原报告格式与排序。开工先通过 Skill 工具发起 `superpowers:brainstorming` 配 `shared-skills:detailed-design`，按该实施子阶段自身改动大小定规模档位执行设计、技术检查、批准、计划与实现流程；交付前抬版本号两处一致。

**完成判据**

本实施子阶段详细设计已批准（或按原文不写文档档位的确认完成）加本实施子阶段实现与验证通过（`check_links.py` 无坏链、`bash checks/verify.sh --changed` 通过、版本号两处一致抬最后一位）。

## 依赖关系

阶段 1、2（均为不适用结论文档阶段）完成后进入阶段 3；本次只有一个开发阶段（阶段 3），无开发阶段之间的外部依赖。

## 范围外

- 不设 `skill-judge` 阶段、不进行 `skill-judge` 复查（用户选择「不进行」）。
- 不设测评阶段，不做测试设计、落成与跑测（用户选择「不进行」）。
- 不修改 `mattpocock-skills` 插件任何文件，不把 `writing-for-agents` 复制进本仓库。
- 不改 `plugin/skills/skill-judge/scripts/`（含 `check_links.py`）与 `README.md` 内容；不改其它技能、规则文件与 agent 提示词。
- 不改 `skill-judge` 现有的目标定位方式、读包范围、`README.md` 不算问题的规则。
- 不做 git 推送；仅按各阶段结束规则做本地提交。
