# 术语表按 domain-modeling 的规则放仓库根，不列入 effort 产物树

Type: grilling
Status: resolved

## Question

`glossary.md` 是放 `.scratch/<effort>/`，还是按 `domain-modeling` 的规则放仓库根 `GLOSSARY.md`？coding-workflow 的产物树与产物表怎么列？

## Answer

### 已定（2026-12-15，用户）

- `glossary.md` 从 `.scratch/<effort>/` 的产物树里拿掉。
- 术语表由 `mattpocock-skills:domain-modeling` 维护，位置按它的规则：仓库根 `GLOSSARY.md`；多上下文时按各上下文的 `GLOSSARY.md`；ADR 在 `docs/adr/`。
- coding-workflow 只负责在「同一个东西出现多种叫法」时调用 `domain-modeling`，不规定术语表落在 effort 目录。
- 产物表不再把 `glossary.md` 列为本 effort 的产物；如保留一行说明，写成「术语表由 `domain-modeling` 维护，位置按它的规则，不属于本 effort 产物树」。

### 修订（2026-12-15，用户）

coding-workflow 完全不涉及术语表：

- 产物树、产物表与正文都不出现 `glossary.md`、`GLOSSARY.md` 或术语表规则。
- 不再写「同一个东西出现多种叫法时调 `domain-modeling`」这条规则。术语表完全由 `mattpocock-skills:domain-modeling` 按它的规则维护，调不调、什么时候调，由用户或该技能自己决定。
- 理由：转述「什么时候调它」仍然是在重复第三方技能的内容，与票 25 冲突。
- 上面 Answer 里「同一个东西出现多种叫法时调用 `domain-modeling`」与产物表说明行两条按本修订执行；产物表不保留说明行。

### 要改的位置

- SKILL.md 开头「是否建 `glossary.md`」：改成「同一个东西出现多种叫法时调 `mattpocock-skills:domain-modeling`，由它维护仓库根的 `GLOSSARY.md`」。
- SKILL.md 产物树：删掉 `glossary.md` 这一行。
- SKILL.md 产物表：删掉 `glossary.md` 行，或改成说明行；同时把技能名写全 `mattpocock-skills:domain-modeling`。

## Comments

- 2026-12-21 修订（用户澄清）：2026-12-15 的修订针对的是术语表的位置（原计划把 `glossary.md` 放进 `.scratch/<effort>/` 的产物树，位置不对），不是禁止 `coding-workflow` 处理术语、ADR。上面「修订（2026-12-15，用户）」里「coding-workflow 完全不涉及术语表」「不再写什么时候调 `domain-modeling`」两句作废；其余（`glossary.md` 不进 `.scratch/<effort>/` 产物树、术语表由 `mattpocock-skills:domain-modeling` 维护、位置按它的规则）仍有效。`coding-workflow` 恢复在流程中调用 `domain-modeling`，见新地图 `.scratch/coding-workflow-term-adr/map.md`。