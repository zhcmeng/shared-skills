# 跑测纪律要不要迁回 test-case-design 技能

Type: grilling
Status: resolved

## Question

要不要把 `plugin/rules/skill-up-run-pass-criteria.md` 承载的跑测纪律迁进 `test-case-design` 技能正文，让技能端到端覆盖「生成测评文档 → 落成测评配置 → 跑测评」？

[跑测纪律放哪、规则文件要不要补](06-run-discipline-and-rule-supplement.md) 已定「跑测纪律只在规则文件一处，技能文档只放指针」。用户 2026-12-08 重新提出这个方向，本票作为未决项挂着，等与用户对话定夺。

## Evidence

- 子代理分工审核：[notes.md](../../../.tmp/research/run-criteria-placement/notes.md)。结论推荐「规则文件承载纪律、技能只放指针」，三条依据：
  1. 覆盖范围：实际跑测的三个入口里，直接对话跑与经 `/skill-upper` 跑都不会唤起 `test-case-design`；纪律只在技能里，这两个入口拿不到。
  2. 技能间冲突：`/skill-upper` 已占用跑测职责，Step 6 用 `--iteration 3` 作示例、报告默认落 `<技能名>-workspace/`，与规则文件的 `--iteration 0` 逐遍停、`runs/` 约定并列时会形成两套跑法。
  3. 单源一致性：通过口径必须只有一个出处。
- 加载机制（官方文档 `code.claude.com/docs/en/memory` 的 Path-specific rules 一节）：带 `paths` 的规则只在 Read、Write、Edit 匹配文件时加载，`cat`、`head` 读单个匹配文件也算；执行 `skill-up run` 命令本身不触发；用户级规则的模式以会话主工作目录为基准，评测文件在目录外时不命中。
- 现状重复处（阶段 3 要删的）：`README.md` 第 49 行、`references/文档模板.md` 第 421-427 行、`references/文档示例.md` 第 281-300 行。

## Answer

**不迁（用户 2026-12-09 定）。** 跑测纪律的权威出处仍是规则文件 `plugin/rules/skill-up-run-pass-criteria.md`，规则文件保留全文与 `paths:`；技能只放指针，不写纪律正文。06 号票的分工不变。

裁决依据来自两轮辩论（材料在 `.tmp/research/run-discipline-debate/`）：

- **跑测执行与判定段留在规则文件**：落成写 `eval.yaml`、跑完读 `result.json` 这两个动作必然命中 `paths`，规则全文自动进上下文；规则加载一次后此后一直在，同一次会话里「落成 → 跑」纪律在场。正方原主张「跑前纪律必然缺席」不成立，真实缺口只有跨会话。
- **「全迁 + 规则退成路由」有净损失**：落成 → 跑同一次会话里，现状有全文，退成路由只剩摘要加一次 Read。正方读到反方立论后放弃了这条路。
- **纪律迁进技能要连带抢跑测入口**：直接对话跑与经 `/skill-upper` 跑都不唤起本技能，迁进技能后那两个现场只能拿到指针或摘要。

本票未裁的两项（用户本次只裁了迁不迁）：

1. **技能边界要不要改。** 辩论两方一致认为 `description` 末句与 `SKILL.md` 第 36、165 行的「跑测不归我」字面上不满足「本技能指导怎么跑测评」，改法是承接指导职责、纪律仍指规则文件、不加跑测触发词。这一项与迁不迁无关，单独定。
2. **六条写进配置的取值权威出处在哪。** `pass_threshold: 1.0`、`cases.parallelism` 取值与互扰拆分、`agent_home: temporary`、`report.formats`、`timeout_seconds`、判官提示 3 万字节拆用例。辩论里这是唯一未收敛的分歧点；按「不迁」的裁决，这六条留在规则文件，技能文档给指针。

辩论核出的三处事实缺口，06 号票与 `stage-design-3.md` 的改动清单都没列，不论迁不迁都要补：

- **并发纪律三份**：规则文件第 35-36 行、`references/文档模板.md` 第 413 行、`references/评测方案/skill-up/usage-notes.md` 第 107 行，措辞逐字对应。06 号票只核了「怎么跑」块里有没有并发，漏了「说明」块里那一份。
- **清 Minor 两份**：规则文件第 15-16 行与 `SKILL.md` 第 42 行，理由逐字相同。
- **规则文件在抄 `usage-notes.md` 的能力事实**：第 38-40 行的 `agent_home` 粒度限制、3 万字节边界、支持条件，与 `usage-notes.md` 第 79、129、131-133 行重复。

另一件核实结果：`.claude/rules/skill-up-run-pass-criteria.md` 与 `plugin/rules/` 那份 `diff` 无差异，本仓库内是项目级命中，「评测文件在主工作目录外不命中」在本仓库内不成立。

