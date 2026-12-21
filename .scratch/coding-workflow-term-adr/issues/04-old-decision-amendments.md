# 旧决定（issue 21 与旧地图）的修订文字

Type: grilling
Status: resolved
Blocked by: （无）

## Question

已定：在 `.scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md` 的 `## Comments` 追加 2026-12-21 修订说明；在 `.scratch/coding-guidance-skills/map.md` 第 42 行 Decisions-so-far 那一行末尾加括注；旧 effort 的 `requirements.md`、`plan.md`、`stages/stage-design-16.md` 的同句不动。

要定的：

1. issue 21 的修订说明写什么：哪些句子作废（「coding-workflow 完全不涉及术语表」「不再写什么时候调 domain-modeling」）、哪些仍有效（`glossary.md` 不放 `.scratch/<effort>/` 产物树、术语表由 `domain-modeling` 维护、位置按它的规则）、指向哪里（新地图 `.scratch/coding-workflow-term-adr/map.md`）？
2. 旧地图第 42 行末尾的括注文字怎么写（照同文件已有的「（2026-12-20 边界订正：……）」格式）？
3. 两处文件的 `Status` 是否保持原值（issue 21 仍为 `resolved`）？
4. 确认旧 effort 5 处历史字句不动（`requirements.md:335`、`:372`，`plan.md:598`、`:613`，`stages/stage-design-16.md:32`）？

## Answer

- issue 21 的 `## Comments` 追加：

  > - 2026-12-21 修订（用户澄清）：2026-12-15 的修订针对的是术语表的位置（原计划把 `glossary.md` 放进 `.scratch/<effort>/` 的产物树，位置不对），不是禁止 `coding-workflow` 处理术语、ADR。上面「修订（2026-12-15，用户）」里「coding-workflow 完全不涉及术语表」「不再写什么时候调 `domain-modeling`」两句作废；其余（`glossary.md` 不进 `.scratch/<effort>/` 产物树、术语表由 `mattpocock-skills:domain-modeling` 维护、位置按它的规则）仍有效。`coding-workflow` 恢复在流程中调用 `domain-modeling`，见新地图 `.scratch/coding-workflow-term-adr/map.md`。

- 旧地图 `.scratch/coding-guidance-skills/map.md` 第 42 行行末（「见 [issues/21-glossary-follow-domain-modeling.md](issues/21-glossary-follow-domain-modeling.md)。」之后）追加：

  > （2026-12-21 修订：`coding-workflow` 恢复在流程中调用 `domain-modeling`；「coding-workflow 不涉及术语表，正文与产物都不提它」作废，位置仍按 `domain-modeling` 的规则；见[新地图](../coding-workflow-term-adr/map.md)。）

- `Status` 保持原值：issue 21 仍为 `resolved`；旧地图没有 `Status` 行，不加。
- 旧 effort 5 处历史字句不动：`requirements.md:335`、`:372`，`plan.md:598`、`:613`，`stages/stage-design-16.md:32`。
