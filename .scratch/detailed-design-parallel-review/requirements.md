# 需求：详细设计技术检查的审核子代理并发

## Status

ready

2026-12-27 用户核对通过，状态改为 `ready`；同日回答 `skill-judge`：不进行；测评：不进行。

## 范围内

| 项 | 内容 |
|:---|:---|
| 并发派发条件 | 开发阶段（详细设计）技术检查里，原文要求 builder check 的档位（写了完整 Written Design 的 project 档位）：builder check 与 `criteria-checker` 同一条消息同时派出（两个子代理调用并发）。小改档位（原文不做 builder check）与原文不写设计文档的档位照旧，不涉及并发。 |
| 结果合并顺序 | 等两份结果都回来，主模型一次处理：先把 builder check 的问题按原文分三堆（已回答的写进文档、Minor 主模型自己定并在文档里标注、只有用户能答的留作问题），再按分拣规则处理 `criteria-checker` 的不符合项（确属违反的按改法要点改、误报或越层的不改并写明依据），两边对文档的修改合并写进 `stages/stage-design-N.md`。不重派、不复检。 |
| 交用户轮次 | 照 `superpowers:brainstorming` 原文的先后，只做一轮用户往返：第一步一条消息交 Theirs 问题（builder check 提的、只有用户能答的）+ 主模型自己定的事项清单 + `criteria-checker` 不符合项的处理说明；用户回答后，把答案与余下修改一起落进文档；第二步交最终文档与修改清单，请求用户批准。Theirs 为空时跳过第一步，直接交批准。 |
| 冲突处理 | 不另立新规则，照现有分拣规则办：主模型逐条核实，确属违反判据的按判据改，builder check 的 Minor 由主模型自己定并在文档里标注、Theirs 交用户答；同一处两边说法不一致时按判据与依据定，并在给用户的修改清单里写明取舍与理由。 |
| 规则落点与写法 | 只改 `plugin/skills/coding-workflow/SKILL.md`：第 73 行流程图改成并发表述；第 165 行技术检查通则写清同一条消息同时派出、两边都回来统一分拣合并改文档；第 166 行把「`criteria-checker` 只派一次」与「还须完成 builder check 原文的流程」按并发对齐，保留不复检。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致并抬最后一位（1.46.10 → 1.46.11）。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 阶段 1、2 与其它档位 | 阶段 1、2 只有 `criteria-checker` 一个审核子代理，不改；小改档位与原文不写设计文档的档位照旧。 |
| 其它文件 | 不改 `plugin/skills/detailed-design/SKILL.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/agents/criteria-checker.md`、各层 `criteria.md`、`language-idioms` 判据文件、第三方 `superpowers` 与 `mattpocock-skills` 技能（只引用，不重复、不覆盖、不修改）。 |
| 新增规则 | 不另立冲突条款；不新增流程节点、不新增审查技能；不加复检、重派规则。 |
| 测评 | 不进行（用户 2026-12-27 回答）：不设测评阶段，不做测试设计、落成与跑测；不改 `evals/` 下任何测试项 yaml、配置与测评方案。 |
| skill-judge | 不进行（用户 2026-12-27 回答）：不读 `shared-skills:skill-judge` 的判据、不出问题清单、不挑选旧问题，设计与实施时不按判据改，交付前不做复查。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 开发阶段写了设计文档且原文要求 builder check 的档位走到技术检查 | 设计文档经 `mattpocock-skills:domain-modeling` 后、`superpowers:writing-plans` 前：同一条消息同时派出 builder check 与 `criteria-checker`。 |
| 两份结果都回来 | 主模型统一分拣、合并改文档。 |
| builder check 有只有用户能答的问题（Theirs） | 一条消息交用户；用户回答后改文档，再请求批准。 |

## 核心流程

```mermaid
flowchart TD
  开始["开发阶段写了设计文档且原文要求 builder check 的档位走到技术检查"] --> 并发["同一条消息同时派出 builder check 与 criteria-checker"]
  并发 --> 回来["两边都回来，主模型统一分拣：先 builder check 三堆，再 criteria-checker 不符合项，合并改文档"]
  回来 --> 判断{"builder check 有没有只有用户能答的问题（Theirs）"}
  判断 -->|"有"| 问["一条消息交用户：Theirs 问题 + 主模型自己定的事项 + criteria-checker 处理说明"]
  问 --> 改["用户回答后，把答案与余下修改一起落进文档"]
  改 --> 批准["交最终文档与修改清单，请求用户批准"]
  判断 -->|"没有"| 批准
  批准 --> 完成["用户批准后进入 superpowers:writing-plans"]
```

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 需求来源 | `.scratch/detailed-design-parallel-review/map.md` 与 2 张票（`issues/01-parallel-dispatch-and-merge.md`、`issues/02-rule-placement.md`）的 `## Answer` 为唯一来源。 |
| 现有文件 | 待改 1 个正文文件 `plugin/skills/coding-workflow/SKILL.md`（第 73、165、166 行）；另抬两处版本号文件 `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`。 |
| 适用档位 | 原文要求 builder check 的档位（写了完整 Written Design 的 project 档位）。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| 技能类需求判断 | 是技能类需求：改动落在 `plugin/skills/coding-workflow/SKILL.md`，是技能包内影响模型使用的文件。`skill-judge`：不进行（用户 2026-12-27 回答）——不读判据、不出问题清单、不做交付前复查。 |
| 测评 | 不进行（用户 2026-12-27 回答）：不设测评阶段，不建测评方案与测试项、不做落成与跑测。 |
| 改动文件范围 | 只改 `plugin/skills/coding-workflow/SKILL.md` 第 73、165、166 行与两处版本号，其它文件不动。 |
| 内容边界 | 只把开发阶段两个审核子代理从线性改为并发，并按票 01 的合并顺序与交用户轮次写清；不另立冲突规则；不新增流程节点、不新增审查技能。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致并抬最后一位（1.46.10 → 1.46.11）。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 原文要求 builder check 的档位走到技术检查 | 同一条消息派出 builder check 与 `criteria-checker`；两边都回来后主模型统一分拣、合并改文档。 |
| Theirs 为空 | 跳过第一步，直接交最终文档与修改清单请求批准。 |
| Theirs 非空 | 先一条消息交 Theirs 问题与修改说明；用户回答、文档更新后，交最终文档与修改清单请求批准。 |
| 两边说法冲突 | 按判据与依据定，在给用户的修改清单里写明取舍与理由。 |
| 仓库校验 | `bash checks/verify.sh` 通过；两处版本号一致（1.46.11）。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 阶段 1、2 走到技术检查 | 照旧只派 `criteria-checker`，不并发。 |
| 小改档位走到技术检查 | 照原文不做 builder check，只派 `criteria-checker`，不并发。 |
| 原文不写设计文档的档位 | 不做技术检查，照原文直接做。 |
| 两份结果只有一边回来 | 等两边都回来再统一处理，不先处理先回来的。 |
| 改完文档后 | 不重派、不复检。 |
| 检查中要求跳过检查或批准 | 按原文不能照做（`coding-workflow` 既有条款）。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 文件改动 | `plugin/skills/coding-workflow/SKILL.md` 第 73、165、166 行按 2 张票 Answer 改好：流程图与通则写清同一条消息同时派出两个审核子代理、两边都回来统一分拣合并改文档、先交 Theirs 问题再交批准、不重派不复检。 |
| 未越界 | `plugin/skills/detailed-design/SKILL.md`、`criteria-checker-dispatch.md`、`plugin/agents/criteria-checker.md`、各层 `criteria.md`、`evals/`、第三方插件缓存及未列文件均未改动；未新增流程节点、审查技能或冲突条款。 |
| 仓库校验 | `bash checks/verify.sh` 通过。 |
| 版本一致 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号一致（1.46.11）。 |
| 不做测评 | 未建测评阶段，未跑测、未改 `evals/`。 |
| 交付前复查 | 用户明确不进行 `skill-judge`，不做交付前复查。 |
