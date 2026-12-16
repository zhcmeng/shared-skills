# 技能名一律带命名空间，术语统一为“地图”“决策 ticket”

Type: grilling
Status: resolved

## Question

技能名有时带命名空间（`superpowers:writing-plans`、`mattpocock-skills:wayfinder`），有时用短名（`writing-plans`、`wayfinder`、`domain-modeling`）；`ticket`、`决策 ticket`、`补票` 也混着用。怎么统一？

## Answer

### 决定（2026-12-15，用户：基于票 23）

按“一个东西只用一个叫法”统一。

- **技能名**：正文、图、产物树、产物表里一律带命名空间。第三方技能写完整名：`superpowers:brainstorming`、`superpowers:writing-plans`、`superpowers:executing-plans`、`superpowers:subagent-driven-development`、`mattpocock-skills:wayfinder`、`mattpocock-skills:domain-modeling`；自有技能写 `shared-skills:` 前缀：`shared-skills:requirements-doc`、`shared-skills:nonfunctional-requirements`、`shared-skills:architecture-design`、`shared-skills:high-level-design`、`shared-skills:detailed-design`、`shared-skills:language-idioms`、`shared-skills:test-case-design`。
- **地图**：wayfinder 的地图统一叫“地图”，不再用 `map`。
- **决策票**：统一叫“决策 ticket”，不再用 `ticket` 或“票”；“补票”改成“补一张决策 ticket”。
- 例外：用户输入的命令 `/mattpocock-skills:wayfinder` 是字面命令，照原样写。

### 要改的位置

- `SKILL.md` 第 3 行：`wayfinder` 改全名。
- 第 10 行：`wayfinder`、`writing-plans` 改全名。
- 第 12 行：六门技能列名加 `shared-skills:` 前缀。
- 第 21 行：图节点名改全名。
- 第 56 行：`map`、`ticket` 改成“地图”“决策 ticket”。
- 第 57、69、74 行：`wayfinder` 改全名；第 74 行的“补票”改“补一张决策 ticket”（与票 28 的改法合并）。
- 第 135–139 行产物树：产出者写全名。
- 第 143、145、149、150 行产物树：模板来源与产出者写全名。
- 第 156 行产物表：`domain-modeling` 补 `mattpocock-skills:` 前缀。
- 第 155–163 行产物表其余行已经带命名空间，只统一叫法。

### 落成时确认

`checks/verify.d/95-coding-workflow-skill.sh` 是否按短名匹配技能名；有匹配就同步改成全名。

## Comments