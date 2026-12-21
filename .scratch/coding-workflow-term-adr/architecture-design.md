# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本次只改 `plugin/skills/coding-workflow/SKILL.md` 的流程文本与旧记录两处，流程的使用者、调用到的技能集合与产物落点不变。 |
| 模块划分 | 不适用 | 不新增、不拆分技能与文件；改动落在现有 `coding-workflow/SKILL.md` 与旧记录两处。 |
| 依赖方向 | 不适用 | 不新增技能包依赖（`mattpocock-skills` 已在流程的 `mattpocock-skills:wayfinder` 环节被调用），只在现有流程里新增对 `mattpocock-skills:domain-modeling` 的调用。 |
| 变化范围 | 不适用 | 限于 `plugin/skills/coding-workflow/SKILL.md` 第 3、4、5、6 节，旧记录 `.scratch/coding-guidance-skills/issues/21-glossary-follow-domain-modeling.md` 与 `.scratch/coding-guidance-skills/map.md` 第 42 行，以及插件版本号。 |
| 技术与部署约束 | 不适用 | 不新增技术、不改交付方式；插件仍按版本号打包安装。 |
