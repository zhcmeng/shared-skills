# 并发规则的落点与边界

Type: grilling
Status: resolved

## Question

并发规则写进哪些文件、写到什么程度、哪些不改？

### 已核实的现状

- 顺序描述只在 `plugin/skills/coding-workflow/SKILL.md` 出现：第 73 行流程图（「builder check → criteria-checker → 用户批准」）、第 165 行技术检查通则、第 166 行 criteria-checker 只派一次与 builder check 原文流程的句子。
- `plugin/skills/detailed-design/SKILL.md` 第 22 行只引用通则第 1 条、没写顺序；第 34 行只写派 `criteria-checker` 核对判据照通则第 1 条。
- `plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 只管派 `criteria-checker` 的细则（派单、分拣、判据导出）。
- 三门设计技能与 `criteria-checker` agent 正文不含两个子代理的先后。

## Answer

2026-12-27 建图时与用户确认（Q4）。

1. **只改 `plugin/skills/coding-workflow/SKILL.md`**：
   - 第 73 行流程图：「按原文规模分档做技术检查：builder check → criteria-checker → 用户批准」改成并发表述——原文要求 builder check 的档位同时派 builder check 与 `criteria-checker`，两边都回来统一处理，再交用户批准。
   - 第 165 行「技术检查」通则：写清原文要求 builder check 的档位，builder check 与 `criteria-checker` 同一条消息同时派出；两边都回来后由主模型统一分拣、合并改文档（照票 01 的合并顺序与交用户轮次）。
   - 第 166 行：把「`criteria-checker` 只派一次」与「还须完成 builder check 原文的流程」按并发对齐，保留不复检。
2. **不改**：`plugin/skills/detailed-design/SKILL.md`（只引用通则第 1 条、不含顺序）、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`（只管派 `criteria-checker`）、`plugin/agents/criteria-checker.md`、各层 `criteria.md`、阶段 1、2 的规则、`superpowers:brainstorming` 原文。
3. **边界**：小改档位（原文不做 builder check）与阶段 1、2 仍只派 `criteria-checker`，不涉及并发；原文不写设计文档的档位不做技术检查，照旧。
