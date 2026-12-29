# 详细设计与后续改动碰到高层不一致时的处理与回退规则

Type: grilling
Status: open
Blocked by: 02, 03

## Question

实例的 5 轮返工都触发于后面开发阶段的详细设计环节，被 `detailed-design` 判据 1、2、15 与 `coding-workflow`「各阶段通用规则」第 2 条、`high-level-design` 判据 12 联动放大：改一个参数或字段也要整份 `high-level-design.md` 退回 `draft`、全篇 `criteria-checker`、用户重新批准 `frozen`。在票 02、03 定了内容和分批方式之后，要定：

1. **不一致分几档、各怎么处理**：哪类不一致仍必须停下回高层（或架构）改并重新检查、批准（候选：改模块边界与职责分工、改外部协议或错误码、改已冻结的共用数据契约/共享入口签名、改需求给定的公开入口形态）；哪类允许在详细设计层就地定并在设计定稿前同步更新 `high-level-design.md` 对应场景行（候选：场景内部步骤局部拆分、组件间消息内部参数/字段命名与传递方式、失败处理落在哪个模块内部、同类表字段增补），不触发整份高层退回 `draft` 全篇重查。
2. **判据条文怎么改**：`detailed-design/references/criteria.md` 判据 1（`：11`）、判据 2（`:13-15`）、判据 15（`:77`）与 `high-level-design/references/criteria.md` 判据 12 各自改成什么措辞；`coding-workflow` 第 5 节「各阶段通用规则」第 2 条（冻结内容要改退回 `draft`）是否区分「共用部分/跨模块边界变了」与「单个场景内部细化」。
3. **同步改高层对应场景时怎么重查与批准**：只查受影响的那一节或那几条判据，还是仍整份过 `criteria-checker`？`criteria-checker` 只吃整份 `criteria.md`（`criteria-checker-dispatch.md`），要不要给它加按场景核对的派单方式（如被审文档只给该场景节、判据文件另行指定适用范围），还是主模型核对加用户批准即可？是否触发 `mattpocock-skills:domain-modeling`？
4. **已实施或被波及的前序阶段怎么处理**：后面阶段改动牵连前面已上线代码（实例阶段 10 的 3A 回改阶段 7 的 `build_display_tsv`）时，按现有规则处理（需求变更回需求环节、`needs-info`、需定夺取 wayfinder ticket、实行技能停止条件）还是另定？

**建图时给出的推荐答案（用户未确认）**：

- 分两档：① 跨模块职责边界、外部协议、需求给定的公开入口、已冻结的共用数据契约（文件格式、共享函数签名与分流）变了 → 仍停下回高层/架构改，重走技术检查与用户批准；② 单个场景内部步骤拆分、组件间消息内部参数或字段命名、传递方式、失败处理落点、同类表字段增补 → 详细设计里定，定稿前把涉及的高层对应场景节与持久化/失败表同步改好，随本开发阶段的设计一起过技术检查与用户批准，不把整份 `high-level-design.md` 退回 `draft`。
- 判据措辞：`detailed-design` 判据 1、2、15 区分①与②，写明②的同步义务与「不回全篇重冻结」；`high-level-design` 判据 12 改为「后续阶段改共用数据契约与外部协议须先回高层重新检查；单场景内部细化由详细设计同步更新对应场景节」；`coding-workflow` 通用规则第 2 条写明两档各自的退回粒度。
- 重查方式按效果定，不因改动面回避：②类先由开发阶段的设计检查照常覆盖（该阶段 `stage-design-N.md` 与更新后的高层对应节在同一份技术检查里核对），用户批准 `stage-design-N.md` 时一并确认；若效果上需要单独核对更新后的场景节或按场景核对，可以改 `criteria-checker-dispatch.md` 或 `criteria-checker` 的派单方式加按场景核对的入口，不因怕改而回避。
- 被波及的已实施代码与需求变更仍走现行规则：需求层变更回需求环节，需要定夺的用 `/mattpocock-skills:wayfinder` 补决策票，实施中停下按 `superpowers:executing-plans` / `subagent-driven-development` 的停止条件办。
