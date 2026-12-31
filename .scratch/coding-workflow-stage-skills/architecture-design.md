# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本次只修改插件内现有技能包的规则文本、判据模板与 agent 提示词（`coding-workflow`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms` 的 `SKILL.md` 或 `references/` 文本及 `criteria-checker.md`）；技能的使用者、插件边界与运行方式均不变。 |
| 模块划分 | 不适用 | 不新增、删除或拆分技能包、代码模块或 agent；全部改动落在既有技能包与 agent 提示词文件内部的文字修订。 |
| 依赖方向 | 不适用 | 不新增插件外的依赖，也不改变技能间的调用方向：仅移除 `coding-workflow` 对 `language-idioms` 的调用，语言判据改由用户在阶段补充技能清单中确认的编码规范类 skill 提供。 |
| 变化范围 | 不适用 | 改动限定在 `requirements.md` 列出的五个技能包相关文本、`criteria-checker.md`、本需求 `.scratch/coding-workflow-stage-skills/` 产物、`GLOSSARY.md` 与两处版本号文件；不扩散到 `plugin/hooks/`、其它技能、脚本与 `evals/`。 |
| 技术与部署约束 | 不适用 | 不引入新语言、新工具或新运行时要求；插件仍按原方式将 `plugin/` 目录拷入使用方环境分发，版本号按仓库规则抬至 `1.46.21`。 |
