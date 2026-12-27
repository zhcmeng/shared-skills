# 阶段 3 设计：criteria-checker 核对资料目录与移除复检

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；非功能：[nonfunctional-requirements.md](../nonfunctional-requirements.md)（`ready`）。

## Intent and the why

按 `.scratch/criteria-checker-code-check` 地图 2 张票的 `## Answer`，只做两件事：

- 让主控制（主模型）在派 criteria-checker 时能给出核对资料目录（代码、skill 等）：`criteria-checker.md` 输入参数第 4 项「代码根目录」改名「核对资料目录」并改写两处措辞，dispatch 文档派单节第 10 行相应改写。
- 移除复检：criteria-checker 只派一次，不符合项按分拣规则处理完后交用户批准；连带删掉两处「复检」节，并改掉 `coding-workflow` 与三个设计技能里提到「复检」和「以 `判据核对通过` 为通过依据」的句子。

其他规则一律不加；两处版本号抬最后一位。

## Goals, non-goals, anti-goals

**Goals**

- `plugin/agents/criteria-checker.md`：改第 18 行、第 20 行；删第 68–70 行「复检」节。
- `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`：改标题、第 10 行；删「复检」节。
- `plugin/skills/coding-workflow/SKILL.md`：改第 165 行、第 166 行。
- `plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`：各改第 34 行「不符合项的分拣、复检与判据导出」为「不符合项的分拣与判据导出」。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`：版本号 1.46.8 → 1.46.9，两处一致。

**设计范围**（判据 1）

本次设计的是 shared-skills 仓库里 4 份 `SKILL.md` 的文字改动（`coding-workflow`、`architecture-design`、`high-level-design`、`detailed-design`）、`coding-workflow/references/criteria-checker-dispatch.md` 与插件 agent 定义 `plugin/agents/criteria-checker.md`，以及两处版本号。`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有场景与步骤可对应；这是文档改动，没有代码模块、接口与数据结构。

**Non-goals**

- 不加新规则：不设「缺代码根目录」报缺行；不加「给了就要匹配核对」「对不上文字反馈」「通用核对规则加一条核对资料」等新规则、新返回格式；不加「对不上反馈处理」一节；`SendMessage` 随复检去掉。
- 不改 `evals/`、各层 `criteria.md`、`language-idioms` 判据文件；不建测评阶段、不跑测。
- 不改第三方 `superpowers`、`mattpocock-skills` 缓存与上游源码；不重复、不覆盖、不修改第三方规则。
- 不改 `coding-workflow/SKILL.md` 与三个设计技能里票 01 已定范围之外的其它内容；不改 `coding-workflow/references/plan.md`、`docs/`、`checks/`、`GLOSSARY.md` 与其它技能。
- 不改 `criteria-checker` 的 `tools`（`Read, Grep, Glob` 不变）与 `model` 参数；不做 `skill-judge` 复查。

**Anti-goals**

- 在 agent 正文或 dispatch 文档里添加超出「改名 + 移除复检」的任何规则或返回格式（就是需求核对时明确删掉的过度设计）。
- 把「复检」字样留在技能正文里；或把 `判据核对通过` 从 `criteria-checker` 返回格式里删掉（它仍是返回格式，只是不再作通过依据）。
- 改未列文件（`evals/`、`criteria.md`、`language-idioms` 判据文件、第三方缓存等）。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 都是「本层不适用」的 `Status: frozen` 结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接；本设计不修改全局设计文档。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 是 `ready` 的不适用结论文档，五类约束均无适用条目，无需应对。
- 第三方 skill 只引用：不重抄 `superpowers:brainstorming` 的规则。
- 口径：执行者一律写 `criteria-checker`（agent 名），不造中文别名；步骤统称沿用「技术检查」。
- 判据 14（只写意图，模式写代价）：文中不出现模式名或设计手法名。
- 判据 15（层级分界）：不补需求、不改全局设计、不写别层内容、不写函数体与测试代码。
- 行号：以下行号均指当前工作区改动前的文件。

## Approaches

**做法 A（采用）**：照 2 张票的 `## Answer`，在现有 6 个正文文件上逐字改文本（改名、删节、改句）并抬两处版本号。

**做法 B（不采用）**：另加规则（保「给了就要匹配核对」「对不上文字反馈」等）。用户明确「其他的一律不加」——那套规则已被删掉，本次只做两件事。

**做法 C（不采用）**：不动 `coding-workflow` 与三份设计技能里的「复检」字样，只改 dispatch 文档与 agent 正文。会留下「复检」字样指向已删除的「复检」节，前后矛盾；用户确认连带删改。

## The parts of the how they decided, as they decided them

**接口**

不适用。判据 3（公开接口清单）、判据 4（输入输出契约）、判据 5（错误表达）、判据 6（并发安全）、判据 7（接口宽度）不适用：本次改的是技能文本与 Markdown 定义文件，没有代码接口、公开符号或跨模块调用。

**数据结构与状态**

不适用。判据 8（数据结构）、判据 9（状态与转换）不适用：没有编程语言的数据结构与状态机，`Status` 字段的取值规则不改。

**处理逻辑与错误**

判据 10（算法与判断顺序）——实施顺序：

1. 改 `plugin/agents/criteria-checker.md`（「逐处改动」第 1 节）。
2. 改 `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`（第 2 节）。
3. 改 `plugin/skills/coding-workflow/SKILL.md`（第 3 节）。
4. 改 `plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`（第 4–6 节）。
5. 改 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号（第 7 节）。
6. 核对与校验：
   - `grep -rn '复检' plugin/` 应无命中；
   - `grep -rn '代码根目录' plugin/` 应无命中；
   - `grep -rn '核对资料目录' plugin/` 应有 `plugin/agents/criteria-checker.md` 与 `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 两处；
   - `grep -rn '判据核对通过' plugin/` 保留于 `criteria-checker.md`（返回格式）与 `coding-workflow/SKILL.md` 第 166 行新句（「不以 `判据核对通过` 为通过依据」）；
   - `bash checks/verify.sh` 通过；
   - `git diff --stat` 只含上列文件（外加本阶段设计文档与实施计划）。

判据 11（错误处理）不适用：没有运行时错误、重试与状态；改完以搜索与检查脚本核对。

**抽象**

判据 12（模块内部抽象）不适用：没有代码抽象、扩展点、配置项。

## 逐处改动

### 1. `plugin/agents/criteria-checker.md`

| 行 | 原 | 改 |
|:---|:---|:---|
| 18 | `4. 代码根目录（可选；给了才用 Read、Grep、Glob 查代码事实，没给不查）。` | `4. 核对资料目录（可选；代码、skill 等，由调用方决定给哪些；给了才用 Read、Grep、Glob 查，没给不查）。` |
| 20 | `……不猜、不核对。代码根目录未给，或给了但不存在、读不到时，按未给处理，不查代码。` | `……不猜、不核对。核对资料目录未给，或给了但不存在、读不到时，按未给处理，不查。` |
| 68–70 | 整节：`## 复检` 一节（见下） | 删整节（连同前后多余空行） |

要删的第 68–70 行原文：

```markdown
## 复检

收到复检消息时，只重读消息指明的改动处与直接牵动处，按同一套格式回复：通过只回 `判据核对通过`；仍有不符合项按 4 行块只列未满足项，不重复列已改好的条目。不重开首轮全量核对。
```

### 2. `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`

| 行 | 原 | 改 |
|:---|:---|:---|
| 1 | `# criteria-checker 的派单、分拣、复检与判据导出` | `# criteria-checker 的派单、分拣与判据导出` |
| 10 | `- 代码根目录可选，给了才查。` | `- 核对资料目录可选（代码、skill 等），按被审文档由主模型自行决定给哪些，给了才查。` |
| 21–23 | 整节：`## 复检` 一节（见下） | 删整节（连同前后多余空行） |

要删的第 21–23 行原文：

```markdown
## 复检

每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。
```

### 3. `plugin/skills/coding-workflow/SKILL.md`

| 行 | 原 | 改 |
|:---|:---|:---|
| 165 | `……并按它做不符合项的分拣、复检与判据导出。……` | `……并按它做不符合项的分拣与判据导出。……`（只改这一处短语，该行其余文字不变） |
| 166 | `   - 阶段 1、2 的技术检查以 `判据核对通过` 为通过依据；开发阶段有设计文档的档位，判据核对以 `判据核对通过` 为通过依据，原文要求 builder check 的档位还须完成 builder check 原文的流程。` | `   - 阶段 1、2 与开发阶段有设计文档的档位，`criteria-checker` 只派一次核对，不符合项按分拣规则处理完后交用户批准，不以 `判据核对通过` 为通过依据；原文要求 builder check 的档位还须完成 builder check 原文的流程。` |

### 4. `plugin/skills/architecture-design/SKILL.md`

第 34 行：`……不符合项的分拣、复检与判据导出照 ……` → `……不符合项的分拣与判据导出照 ……`（只删「复检、」，该行其余文字不变）。

### 5. `plugin/skills/high-level-design/SKILL.md`

同第 4 节：第 34 行只删「复检、」。

### 6. `plugin/skills/detailed-design/SKILL.md`

同第 4 节：第 34 行只删「复检、」。

### 7. 版本号

- `plugin/.claude-plugin/plugin.json`：`"version": "1.46.8"` → `"version": "1.46.9"`。
- `.claude-plugin/marketplace.json`：`"version": "1.46.8"` → `"version": "1.46.9"`。

两处一致，抬最后一位（对原有内容的修改）。

## What's left to the builder

- 逐处照「逐处改动」的引文与替换文本改，保持原文件的全角 / 半角标点与缩进。
- 改完做实施顺序第 6 步的核对与校验：grep 符合预期、`bash checks/verify.sh` 通过、`git diff --stat` 只含上列文件（外加本阶段设计文档与实施计划）。
- 不改其它文件；不建测评阶段、不跑测；不做 `skill-judge` 复查。
