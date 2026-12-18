# 阶段 5 设计：技能正文的引用定位与去重复

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。

## Intent and the why

交付前复查留下两条旧问题：三处 builder check 引用只给裸文件名（`builder-check-prompt.md` 在 `superpowers:brainstorming` 技能目录下，本技能包内没有），读不到时技术检查落不了地；产物树与产物表逐行重复，技术检查、状态、不适用三段在三节逐字重复，改一处容易漏另一处。票《builder-check-prompt.md 引用的定位》与《产物与设计说明的重复》已定改法。本次按票的答案修 `SKILL.md`。

## Goals, non-goals, anti-goals

**Goals**

- 第 5 节开头加一句「技术检查借用 `superpowers:brainstorming` 的 builder check 步骤：派一个子代理，按该技能的说明做检查。」
- 架构设计第 2 条、高层设计第 2 条、开发第 3 条的「（读 `builder-check-prompt.md`）」改为「（用 `superpowers:brainstorming` 的 builder check 步骤，见本节开头）」。
- 删第 6 节产物表；树行保留产出者信息；`plan.md` 树行补上表里独有的格式与骨架指引；树下列表里「上表位置」的指代改顺。
- 技术检查、状态、不适用三段维持逐节写全，压缩措辞：删修饰词与解释性重复，规则要点一个不少，保留每节的本层差异。

**设计范围**

高层设计判为不适用（`high-level-design.md` 为 `frozen` 结论文档），无场景与步骤可对应。本设计管 `plugin/skills/coding-workflow/SKILL.md` 第 5 节与第 6 节的文字改动；没有代码模块、接口与数据结构。

**Non-goals**

- 不改第 5 节各条的流程语义（做什么、什么时候做、判据来源）。
- 不改第 6 节产物树的文件清单与路径。
- 不删任何规则要点；精简只删修饰词与解释性重复。
- 不改第 1–4 节、frontmatter 与版本号（版本号归阶段 6）。

**Anti-goals**

- 三段改成跨节指向（「同架构设计第 N 条」）：用户选 B，维持逐节写全。
- 精简时删掉失败处理的规则（「修完的标准」「不另存审查报告」这类）。
- 删表后树行丢掉产出者信息。

## Constraints

- **上层约束的承接**：两份全局设计是 `frozen` 的「本层不适用」结论，无模块边界、依赖方向、跨组件数据流、通信协议、持久化与事务边界要承接。
- **非功能约束的详细层应对**：`nonfunctional-requirements.md` 是 `ready` 的不适用结论文档，无约束要应对。
- 术语照既有：builder check、技术检查、产物树、产出者。
- 正文中文、平白；不写文件路径。
- 语言判据：不涉及目标语言代码，`shared-skills:language-idioms` 无适用条目。
- 版本号归阶段 6：1.45.18 → 1.45.19。

## Approaches

票 02 已定：第 5 节开头写一次说明，三处引用它，不出现文件路径与文件名（用户 2026-12-18 确认）。其它方案不取——三处各写路径会重复；整段调用 `superpowers:brainstorming` 与架构设计、高层设计「不发起 brainstorming 设计流程」的既有约束冲突。

票 03 已定：删产物表、保留产物树（产出者并入树行）；三段维持逐节写全、只精简措辞（用户 2026-12-18 确认）。不取「删树留表」（树的目录结构不可替代）与「跨节指向」（用户选 B）。

## The parts of the how they decided

**接口**

不适用。文档改动，没有代码接口、公开符号、跨模块调用；判据 3–7 不适用（本设计是 Markdown 文字调整）。

**数据结构与状态**

不适用。判据 8：无数据结构。判据 9：无状态机；改动是一次性的文字替换，完成即终态。

**处理逻辑与错误**

判据 10（顺序）：

1. 第 5 节开头加说明句。
2. 三处引用逐一改为指向说明句。
3. 删产物表；`plan.md` 树行补上表里独有的两句指引（格式见第 4 节、骨架见 `references/plan.md`）；树下列表里「上表位置」的指代改顺。
4. 三段逐段压缩措辞，对照每段要点清单。
5. 自检：`grep -n 'builder-check-prompt.md'` 只剩开发第 1 条一处（有意保留的反例）；第 6 节无表；`plan.md` 树行含格式与骨架指引；三段规则要点齐全。

判据 11（错误处理）：改完用 grep 查 `builder-check-prompt.md`，期望只剩开发第 1 条一处；三处技术检查引用再出现文件名即补改。没有运行期错误来源。

第 160 行（开发第 1 条）不属票 02 的三处技术检查引用：它列出「只读文件照格式写不算发起技能」的反例，保留文件名才有排除的对象，且它本身就要求调用技能，与票 02 的意图一致；改它还会动到「只读不算发起技能」的规则语义，违背 Non-goals。

**抽象**

不适用。判据 12：无代码抽象、无预留扩展点。

**逐处改动**

1. **第 5 节开头**：在导语段之后加一行：「技术检查借用 `superpowers:brainstorming` 的 builder check 步骤：派一个子代理，按该技能的说明做检查。」
2. **架构设计第 2 条**：「技术检查：冻结前用 builder check 子代理（读 `builder-check-prompt.md`），把四门技能的判据作额外输入——」改为「技术检查：冻结前用 `superpowers:brainstorming` 的 builder check 步骤（见本节开头），把四门技能的判据作额外输入——」。
3. **高层设计第 2 条**：同第 2 处。
4. **开发第 3 条**：「技术检查：在 `superpowers:writing-plans` 之前做，用 `superpowers:brainstorming` 的 builder check 子代理（读 `builder-check-prompt.md`），把四门技能的判据作额外输入——」改为「技术检查：在 `superpowers:writing-plans` 之前做，用 `superpowers:brainstorming` 的 builder check 步骤（见本节开头），把四门技能的判据作额外输入——」。
5. **第 6 节**：删产物表整块（三列表）；保留产物树；确认树行都带产出者（`mattpocock-skills:wayfinder`、需求环节、阶段 1/2 当前会话、本技能、`superpowers:brainstorming`、`superpowers:writing-plans`）；`plan.md` 树行补上表里独有的两句指引「格式见第 4 节写 `plan.md` 一条；骨架见 `references/plan.md`，写之前读它」，照本树的折行写法折成两行；树下列表「放上表位置」改为「放上面的产物树位置」。表里其余各行的信息树上已有或在第 5 节有，不搬；`plan.md` 这两句是独有的（`references/plan.md` 只在此出现，历史设计记录这条指引是为解决「模型写 `plan.md` 时不去读骨架」），随表删除会复发。
6. **三段压缩**：技术检查段、状态段、不适用段各保留全部规则要点，只删修饰词与解释性重复。必须保留的要点：
   - 技术检查：时点（冻结前 / `superpowers:writing-plans` 之前）、四门判据作额外输入、修完的标准（缺陷不再存在、判据要求的性质成立）、要定的事项本轮定掉、修完逐条重问与逐处核对、不另存审查报告、不建 `reviews/` 目录。
   - 状态：两态含义、两项都完成才能冻结、跳过检查或批准不能照做、冻结内容要改退回 `draft`、需求变更按本层职责逐项看、拿不准按受影响处理、不加版本标记。
   - 不适用：拆 `plan.md` 时判断、依据写进阶段「目的」并经用户确认、按「不适用模板」写结论文档、`Status` 两态冻结、不删号、拿不准判适用、不跑开发阶段设计流程与实施计划流程、不派 builder check、不执行。

## What's left to the builder

- 压缩后的具体文句由实施者按「要点一个不少、只删修饰」逐段写，设计不预先定稿。
- 删表后树下列表三条的指代，由实施者按上下文改顺。
- 版本号在阶段 6 抬到 1.45.19。