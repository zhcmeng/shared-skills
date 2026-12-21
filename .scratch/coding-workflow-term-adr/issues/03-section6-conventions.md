# 第 6 节产物树外的说明与读侧约定怎么写

Type: grilling
Status: resolved
Blocked by: （无）

## Question

已定：第 6 节产物树保持原样（`.scratch/<effort>/` 下不加 `GLOSSARY.md` / `docs/adr/`）；树外加一条「术语表与 ADR 由 `mattpocock-skills:domain-modeling` 维护，位置与格式按它的规则」；读侧把「探索代码前读 `docs/agents/domain.md`」并进现有的「读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`」约定，只加一个指针，不写两份文件的规则内容。

要定的：

1. 树外那条说明放在第 6 节哪个位置（产物树代码块之后、现有三条说明的哪一条之后）？文字定稿。
2. 读侧合并后的整句怎么写（是否保留原句「按它的约定建地图与决策 ticket」，并接「探索代码前读 `docs/agents/domain.md`，按两份文件的约定做」）？
3. 多上下文的 `GLOSSARY-MAP.md`、`src/<context>/docs/adr/` 等由 `docs/agents/domain.md` 与 `domain-modeling` 管，本技能确认不写？

## Answer

- 树外那条说明：放在「测评设计文档不在本树内：……」一条之后、「读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`」一条之前，写成：`- 术语表与 ADR 不在本树内：由 \`mattpocock-skills:domain-modeling\` 维护，位置与格式按它的规则。`
- 读侧合并后整条写成：`- 读写 \`.scratch/\` 前读 \`docs/agents/issue-tracker.md\`，按它的约定建地图与决策 ticket；探索代码前读 \`docs/agents/domain.md\`，按两份文件的约定做。`
- 多上下文细节（`GLOSSARY-MAP.md`、`src/<context>/docs/adr/` 等）由 `docs/agents/domain.md` 与 `mattpocock-skills:domain-modeling` 管，本技能第 6 节不写；只留以上两句指针。
