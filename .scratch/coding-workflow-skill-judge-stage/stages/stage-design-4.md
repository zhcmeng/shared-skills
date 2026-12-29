# 阶段 4 设计：每阶段提交版本的通用规则

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；非功能：[nonfunctional-requirements.md](../nonfunctional-requirements.md)（`ready`）。

## Intent and the why

按决策票 [每个阶段完成后提交版本的新阶段](../issues/05-stage-commit.md) 的 `## Answer` 与 `requirements.md` 的「提交版本通用规则」，在 `plugin/skills/coding-workflow/SKILL.md` 第 4 节「逐流程描述」的「总则」段末尾加一条通用规则：每个阶段处理完后做一次本地 `git commit`；必须提交，提交哪些文件由模型判断；本次需求 `.scratch/<effort>/` 下的地图、决策票与其它需求产物不得遗漏；提交信息写清做了什么、为什么，不加 AI 署名；只本地提交，不推送，不新增校验步骤。规则不指定具体阶段，不新增阶段类型、不改总流程图与 `plan.md` 阶段结构。

## Goals, non-goals, anti-goals

**Goals**

- `plugin/skills/coding-workflow/SKILL.md` 第 4 节「总则」段末尾新增一段通用规则（第 99 行段之后、第 101 行 `mattpocock-skills:wayfinder` 小节标题之前），写清：每个阶段处理完后做一次本地 `git commit`；必须提交，提交哪些文件由模型判断（不是判断是否需要提交）；本次需求 `.scratch/<effort>/` 下的地图（`map.md`）、决策票（`issues/`）与其它需求产物属于需求的一部分，不得遗漏；提交信息写清做了什么、为什么，不加 AI 署名；只本地提交，不推送；不新增校验步骤，推送前跑 `checks/verify.sh` 照旧。
- 阶段 4 处理完后做一次本地 `git commit`（不推送），把阶段 3 与阶段 4 的全部改动及 `.scratch/coding-workflow-skill-judge-stage/` 的全部产物一起提交。

**设计范围**（判据 1）

本次设计的是 `plugin/skills/coding-workflow/SKILL.md` 第 4 节「总则」段新增的一段文字。`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有场景与步骤可对应；这是技能文本改动，没有代码模块、接口与数据结构。

**Non-goals**

- 不新增阶段类型、不改第 3 节总流程图、不改 `plan.md` 阶段结构与 `plugin/skills/coding-workflow/references/plan.md` 骨架。
- 不指定具体阶段（不写「每个开发阶段」等限定）。
- 不改 `plugin/skills/commit/SKILL.md`、`checks/verify.sh`、`plugin/hooks/` 与其它文件。
- 不改两处版本号（已是阶段 3 抬好的 1.46.15，同一批不重复抬）。

**Anti-goals**

- 新增「提交」阶段类型或流程图节点。
- 让规则默认推送、加提交前校验步骤或写 AI 署名。
- 改动范围外文件。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 是「本层不适用」的 `Status: frozen` 结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接；本设计不修改全局设计文档。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 是 `ready` 的不适用结论文档，五类约束均无适用条目，无需应对。
- 依据：`requirements.md` 的「提交版本通用规则」一行与票 05 的 `## Answer` 是唯一依据；本设计不补需求。
- builder check Theirs 问题 1 条，用户 2026-12-28 回答选 1：阶段 4 处理完后做一次本地 `git commit`（不推送），把阶段 3 与阶段 4 的全部改动与 `.scratch/coding-workflow-skill-judge-stage/` 产物一起提交（阶段 3 与阶段 4 改同一份 `SKILL.md`，不按文件拆开）。
- 判据 14（只写意图，模式写代价）：文中不出现模式名或设计手法名。
- 判据 15（层级分界）：不补需求、不改全局设计、不写别层内容。
- 行号：以下行号均指改动前的 `plugin/skills/coding-workflow/SKILL.md`（1.46.15，含阶段 3 改动）。

## Approaches

**做法 A（采用）**：在 `SKILL.md` 第 4 节总则段末尾追加一段通用规则。票 05 定「只加一条通用规则，不指定具体阶段，写进第 4 节总则」。

**做法 B（不采用）**：新增「提交」阶段类型、在流程图加节点或在 `plan.md` 每阶段后加提交小节。票 05 明确不新增阶段类型、不改总流程图与 `plan.md` 阶段结构；规则由模型自己判断执行。

**做法 C（不采用）**：让规则调用 `commit` 技能。`commit` 技能做的是「提交并推送」（`plugin/skills/commit/SKILL.md`），与票 05 的「只本地提交、不推送」冲突；规则直接写 `git commit` 的要点即可。

## The parts of the how they decided, as they decided them

**接口**

不适用。判据 3（公开接口清单）、判据 4（输入输出契约）、判据 5（错误表达）、判据 6（并发安全）、判据 7（接口宽度）不适用：本次改的是技能文本，没有代码接口、公开符号或跨模块调用。

**数据结构与状态**

不适用。判据 8（数据结构）、判据 9（状态与转换）不适用：没有编程语言的数据结构与状态机；`Status` 字段的取值规则不改。

**处理逻辑与错误**

判据 10（算法与判断顺序）——实施顺序：

1. 在 `SKILL.md` 第 99 行段（「本流程用到的任一技能不可用……不静默跳过。」）之后、第 101 行 `mattpocock-skills:wayfinder` 小节标题之前插入设计的新段，前后各留一个空行。
2. 提交前核对与校验：
   - `grep -n '每个阶段处理完后做一次本地' plugin/skills/coding-workflow/SKILL.md` 命中 1 行（第 4 节总则段内）；
   - `grep -n '不新增校验步骤' plugin/skills/coding-workflow/SKILL.md` 命中 1 行；
   - `grep -n '交付前复查\|技能类需求' plugin/skills/coding-workflow/SKILL.md` 无输出（不复引入旧词）；
   - `bash checks/verify.sh` 通过；
   - `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/coding-workflow` 无坏链；
   - `git status --short` 的改动限于阶段 3 与本阶段的文件：`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/plan.md`、`plugin/skills/coding-workflow/references/skill-judge-dispatch.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json` 与 `.scratch/coding-workflow-skill-judge-stage/` 下的文档。
3. 阶段处理完后做一次本地 `git commit`（不推送）：把上列全部改动与 `.scratch/coding-workflow-skill-judge-stage/` 的产物（含 `map.md`、`issues/`、需求文档与各阶段文档）一起提交；提交信息写清做了什么、为什么，不加 AI 署名；提交后用 `git show --stat HEAD` 核对提交范围，提交后 `git status --short` 无剩余改动。

判据 11（错误处理）不适用：本段规则不写运行时错误、重试与状态（提交失败没有另行规定）；改完以搜索与检查脚本核对。

**抽象**

判据 12（模块内部抽象）不适用：没有代码抽象、扩展点、配置项。

## 逐处改动

### 1. `plugin/skills/coding-workflow/SKILL.md` 第 4 节总则（第 99 行段之后、第 101 行之前）

在第 99 行（「本流程用到的任一技能不可用……不静默跳过。」）之后、第 101 行 `mattpocock-skills:wayfinder` 小节标题之前插入以下一段，前后各留一个空行：

```markdown
每个阶段处理完后做一次本地 `git commit`：必须提交，提交哪些文件由模型判断（不是判断是否需要提交）。本次需求 `.scratch/<effort>/` 下的地图（`map.md`）、决策票（`issues/`）与其它需求产物属于需求的一部分，不得遗漏，不要留给用户提交。提交信息写清做了什么、为什么，不加 AI 署名。只做本地提交，不推送；不新增校验步骤，推送前跑 `checks/verify.sh` 照旧。
```

### 2. 不改动

- 不改第 3 节总流程图、阶段类型、`references/plan.md` 骨架与 `plan.md` 阶段结构。
- 不改 `plugin/skills/commit/SKILL.md`、`checks/verify.sh` 与其它文件。
- 两处版本号已是 1.46.15，不重复抬。

## What's left to the builder

- 照「逐处改动」把新段插入 `SKILL.md` 第 4 节总则的指定位置，保持原文件的全角 / 半角标点与缩进。
- 改完做实施顺序第 2 步的核对与校验，再做第 3 步的本地提交（不推送）。
- 不改其它文件；不新增阶段类型、不改流程图与 `plan.md` 阶段结构；不跑测；不做 `skill-judge` 复查。
