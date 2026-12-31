# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本次只改 `coding-workflow` 的规则文本（`SKILL.md` 与 `references/skill-judge-dispatch.md`）并抬两处版本号；技能的使用者、插件边界与运行方式均不变。 |
| 模块划分 | 不适用 | 不新增、删除或拆分技能包、代码模块或 agent；全部改动落在既有的 `coding-workflow` 技能包两处文件与两处版本号字段。 |
| 依赖方向 | 不适用 | 不新增插件外的依赖，也不改变技能间的调用方向；技能文本仍只引用既有技能与文档。 |
| 变化范围 | 不适用 | 改动限定在 `requirements.md` 列出的 `coding-workflow/SKILL.md`、`coding-workflow/references/skill-judge-dispatch.md` 与版本号文件；不扩散到其它技能、`coding-workflow/references/` 下其它文件、`evals/`、`checks/`、`GLOSSARY.md`。 |
| 技术与部署约束 | 不适用 | 不引入新语言、新工具或新运行时要求；插件仍按原方式将 `plugin/` 目录拷入使用方环境分发，版本号按仓库规则抬至 `1.46.30`。 |
