# 阶段 3 设计：详细设计技术检查的审核子代理并发

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。
> 需求：[requirements.md](../requirements.md)（`ready`）；非功能：[nonfunctional-requirements.md](../nonfunctional-requirements.md)（`ready`）。

## Intent and the why

按 `.scratch/detailed-design-parallel-review` 地图 2 张票的 `## Answer`，把开发阶段（详细设计）技术检查的两个审核子代理从线性先后改为并发执行：

- 原文要求 builder check 的档位，builder check 与 `criteria-checker` 同一条消息同时派出（两个子代理并发）。两者都只读同一份 `stages/stage-design-N.md` 与依据文档、互不依赖。
- 两边结果都回来后由主模型统一处理：先按原文把 builder check 的问题分三堆，再按分拣规则处理 `criteria-checker` 的不符合项；两边对文档的修改合并写入。
- 交用户只一轮往返：先交 Theirs 问题与修改说明，用户回答后再交最终文档与修改清单请求批准；Theirs 为空时跳过这一步，直接交最终文档与修改清单请求批准。
- 同一处两边说法不一致时按判据与依据定，并在修改清单里写明取舍与理由；不重派、不复检。
- 只改 `plugin/skills/coding-workflow/SKILL.md` 第 73、165、166 行并新增一条同一节子项；两处版本号抬最后一位。

## Goals, non-goals, anti-goals

**Goals**

- `plugin/skills/coding-workflow/SKILL.md` 第 73 行流程图：改成「原文要求 builder check 的档位，builder check 与 criteria-checker 同一条消息同时派出，两边都回来统一处理；其余写了设计文档的档位只派 criteria-checker → 用户批准」。
- `plugin/skills/coding-workflow/SKILL.md` 第 165 行技术检查通则：「照原文做 builder check」后补「并与 `criteria-checker` 同一条消息同时派出」。
- `plugin/skills/coding-workflow/SKILL.md` 第 166 行：按并发对齐，写清原文要求 builder check 的档位两边都回来统一处理、不重派不复检。
- `plugin/skills/coding-workflow/SKILL.md` 同一节新增一条子项：写清两边结果都回来后的统一处理顺序、交用户轮次、冲突处理。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`：版本号 1.46.10 → 1.46.11，两处一致。

**设计范围**（判据 1）

本次设计的是 `plugin/skills/coding-workflow/SKILL.md` 的文字改动（第 73、165、166 行与同节新增一条子项）以及两处版本号。`architecture-design.md` 与 `high-level-design.md` 都是 `Status: frozen` 的「本层不适用」结论文档，没有场景与步骤可对应；这是文档改动，没有代码模块、接口与数据结构。

**Non-goals**

- 不改阶段 1、2 与其它档位：阶段 1、2 只有 `criteria-checker` 一个审核子代理，不涉及并发；小改档位（原文不做 builder check）与原文不写设计文档的档位照旧。
- 不改 `plugin/skills/detailed-design/SKILL.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/agents/criteria-checker.md`、各层 `criteria.md`、`language-idioms` 判据文件。
- 不新增规则：不另立冲突条款；不新增流程节点、不新增审查技能；不加复检、重派规则。
- 不改 `evals/`、`docs/`、`checks/`、`GLOSSARY.md`、`coding-workflow/references/plan.md` 与其它技能；不改第三方 `superpowers`、`mattpocock-skills` 缓存与上游源码；不重复、不覆盖、不修改第三方规则。
- 不建测评阶段、不跑测；不做 `skill-judge` 复查。

**Anti-goals**

- 把「同时派出」写成重派、复检或第二轮核对；或新增流程节点、审查技能。
- 把阶段 1、2 或小改档位也写成并发。
- 改未列文件（`detailed-design/SKILL.md`、`criteria-checker-dispatch.md`、`criteria-checker.md`、各层 `criteria.md`、`evals/`、第三方缓存等）。

## Constraints

- **上层约束的承接**（判据 2）：`architecture-design.md` 与 `high-level-design.md` 都是「本层不适用」的 `Status: frozen` 结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接；本设计不修改全局设计文档。
- **非功能约束的详细层应对**（判据 13）：`nonfunctional-requirements.md` 是 `ready` 的不适用结论文档，五类约束均无适用条目，无需应对。
- 第三方 skill 只引用：`superpowers:brainstorming` 的 builder check 规则与 `superpowers` 原文不重抄、不修改。
- 口径：执行者一律写 `criteria-checker`（agent 名），不造中文别名；步骤统称沿用「技术检查」。
- 判据 14（只写意图，模式写代价）：文中不出现模式名或设计手法名。
- 判据 15（层级分界）：不补需求、不改全局设计、不写别层内容、不写函数体与测试代码。
- 行号：以下行号均指当前工作区改动前的文件。

## Approaches

**做法 A（采用）**：照 2 张票的 `## Answer`，在第 73、165、166 行与同节新增一条子项上逐字改文本，并抬两处版本号。

**做法 B（不采用）**：把并发规则写进 `detailed-design/SKILL.md` 或 `criteria-checker-dispatch.md`，或在三处重复写同一规则。先后顺序是中央流程定的，设计技能与 dispatch 文档都只引用通则第 1 条；票 02 确认只改 `coding-workflow/SKILL.md`。

**做法 C（不采用）**：在通则里另写冲突条款（如明确「同一处两边意见冲突时以 criteria-checker 判据要求为准」）。票 01 确认不另立新规则，照现有分拣规则办。

## The parts of the how they decided, as they decided them

**接口**

不适用。判据 3（公开接口清单）、判据 4（输入输出契约）、判据 5（错误表达）、判据 6（并发安全）、判据 7（接口宽度）不适用：本次改的是技能文本，没有代码接口、公开符号或跨模块调用。

**数据结构与状态**

不适用。判据 8（数据结构）、判据 9（状态与转换）不适用：没有编程语言的数据结构与状态机，`Status` 字段的取值规则不改。

**处理逻辑与错误**

判据 10（算法与判断顺序）——实施顺序：

1. 改 `plugin/skills/coding-workflow/SKILL.md` 第 73 行（「逐处改动」第 1 节）。
2. 改第 165 行（第 2 节）。
3. 改第 166 行并在其后新增一条子项（第 3、4 节）。
4. 改 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号（第 5 节）。
5. 核对与校验：
   - `grep -n "builder check → criteria-checker" plugin/skills/coding-workflow/SKILL.md` 应无命中；
   - `grep -n "同一条消息同时派出" plugin/skills/coding-workflow/SKILL.md` 应命中第 73 行与第 165 行；
   - `grep -n "不重派不复检" plugin/skills/coding-workflow/SKILL.md` 应命中第 166 行；
   - `bash checks/verify.sh` 通过；
   - `git diff --stat` 只含上列文件（外加本阶段设计文档与实施计划）。

判据 11（错误处理）不适用：没有运行时错误、重试与状态；改完以搜索与检查脚本核对。

**抽象**

判据 12（模块内部抽象）不适用：没有代码抽象、扩展点、配置项。

## 逐处改动

### 1. `plugin/skills/coding-workflow/SKILL.md` 第 73 行

| 行 | 原 | 改 |
|:---|:---|:---|
| 73 | `   │     → 按原文规模分档做技术检查：builder check → criteria-checker → 用户批准` | `   │     → 按原文规模分档做技术检查：原文要求 builder check 的档位，builder check 与 criteria-checker 同一条消息同时派出，两边都回来统一处理；其余写了设计文档的档位只派 criteria-checker → 用户批准` |

### 2. `plugin/skills/coding-workflow/SKILL.md` 第 165 行

| 行 | 原 | 改 |
|:---|:---|:---|
| 165 | `……其中原文要求 builder check 的，照原文做 builder check。做技术检查时读 [references/criteria-checker-dispatch.md](references/criteria-checker-dispatch.md)……` | `……其中原文要求 builder check 的，照原文做 builder check，并与 `criteria-checker` 同一条消息同时派出。做技术检查时读 [references/criteria-checker-dispatch.md](references/criteria-checker-dispatch.md)……` |

只改这一句，该行其余文字不变。

### 3. `plugin/skills/coding-workflow/SKILL.md` 第 166 行

| 行 | 原 | 改 |
|:---|:---|:---|
| 166 | `   - 阶段 1、2 与开发阶段有设计文档的档位，`criteria-checker` 只派一次核对，不符合项按分拣规则处理完后交用户批准，不以 `判据核对通过` 为通过依据；原文要求 builder check 的档位还须完成 builder check 原文的流程。` | `   - 阶段 1、2 与开发阶段有设计文档的档位，`criteria-checker` 只派一次核对，不符合项按分拣规则处理完后交用户批准，不以 `判据核对通过` 为通过依据；原文要求 builder check 的档位还须完成 builder check 原文的流程，两边都回来后统一处理、不重派不复检。` |

### 4. 第 166 行后新增一条子项（在第 167 行之前）

新增一行（缩进与第 166 行一致，`   - ` 开头）：

```markdown
   - 开发阶段原文要求 builder check 的档位统一处理：先按原文把 builder check 的问题分三堆（已回答的写进文档、Minor 主模型自己定并在文档里标注、Theirs 留作问题），再按分拣规则处理 `criteria-checker` 的不符合项；两边的文档修改合并写入 `stages/stage-design-N.md`。之后先一条消息把 Theirs 问题连同主模型自己定的事项、`criteria-checker` 的处理说明交用户，用户回答后把答案与余下修改一起落进文档，再交最终文档与修改清单请求批准（Theirs 为空时跳过这一步，直接交最终文档与修改清单请求批准）。同一处两边说法不一致时，按判据与依据定，并在修改清单里写明取舍与理由。
```

### 5. 版本号

- `plugin/.claude-plugin/plugin.json`：`"version": "1.46.10"` → `"version": "1.46.11"`。
- `.claude-plugin/marketplace.json`：`"version": "1.46.10"` → `"version": "1.46.11"`。

两处一致，抬最后一位（对原有内容的修改）。

## What's left to the builder

- 逐处照「逐处改动」的引文与替换文本改，保持原文件的全角 / 半角标点与缩进。
- 改完做实施顺序第 5 步的核对与校验：grep 符合预期、`bash checks/verify.sh` 通过、`git diff --stat` 只含上列文件（外加本阶段设计文档与实施计划）。
- 不改其它文件；不建测评阶段、不跑测；不做 `skill-judge` 复查。
