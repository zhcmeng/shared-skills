# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本次只改 coding-workflow 一个技能的正文，技能集合与使用者的关系不变。 |
| 模块划分 | 不适用 | 不新增、不拆分技能；改动全部落在现有技能正文内。 |
| 依赖方向 | 不适用 | coding-workflow 引用 skill-judge 的判据，与它现有引用 `requirements-doc`、`nonfunctional-requirements` 等判据的方式相同，不新增调用关系。 |
| 变化范围 | 不适用 | 限于 coding-workflow 的 `SKILL.md` 正文与插件版本号。 |
| 技术与部署约束 | 不适用 | 不新增技术、不改交付方式；插件仍按版本号打包安装。 |