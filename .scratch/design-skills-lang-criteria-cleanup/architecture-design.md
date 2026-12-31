# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本次只删去三个设计技能 `SKILL.md` 中重复的语言判据描述（分界段的分句与 `architecture-design` description 的一小段）并抬插件版本号；技能的使用者、插件边界与运行方式均不变。 |
| 模块划分 | 不适用 | 不新增、删除或拆分技能包、代码模块或 agent；全部改动落在既有技能包文件内部的文字删除与版本号字段。 |
| 依赖方向 | 不适用 | 不新增插件外的依赖，也不改变技能间的调用方向；删去的只是设计技能分界段里对语言判据来源的重复描述，语言判据来源规则仍在 `coding-workflow` 通用规则第 5 条与 `detailed-design/references/criteria.md` 第 7 行。 |
| 变化范围 | 不适用 | 改动限定在 `requirements.md` 列出的三个设计技能 `SKILL.md`、两处版本号文件与本需求 `.scratch/design-skills-lang-criteria-cleanup/` 产物；不扩散到 `coding-workflow`、判据与模板、`GLOSSARY.md`、`language-idioms`、`plugin/hooks/`、脚本与 `evals/`。 |
| 技术与部署约束 | 不适用 | 不引入新语言、新工具或新运行时要求；插件仍按原方式将 `plugin/` 目录拷入使用方环境分发，版本号按仓库规则抬至 `1.46.22`。 |
