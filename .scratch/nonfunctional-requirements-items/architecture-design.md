# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本次只改 `nonfunctional-requirements` 技能包的清单、模板与 `SKILL.md` 提示词文本并抬插件版本号；技能的使用者、插件边界与运行方式均不变。 |
| 模块划分 | 不适用 | 不新增、删除或拆分技能包、代码模块或 agent；全部改动落在既有 `plugin/skills/nonfunctional-requirements/` 的三个文件与两处版本号字段。 |
| 依赖方向 | 不适用 | 不新增插件外的依赖，也不改变技能间的调用方向；新增的清单类别、条目与模板栏目只在 `nonfunctional-requirements` 技能包内，`coding-workflow` 等其它技能不引用清单的分类。 |
| 变化范围 | 不适用 | 改动限定在 `requirements.md` 列出的 `plugin/skills/nonfunctional-requirements/references/checklist.md`、`references/nonfunctional-requirements-template.md`、`SKILL.md` 与两处版本号文件；不扩散到 `evals/`、`README.md`、其它技能与 `GLOSSARY.md`。 |
| 技术与部署约束 | 不适用 | 不引入新语言、新工具或新运行时要求；插件仍按原方式将 `plugin/` 目录拷入使用方环境分发，版本号按仓库规则抬至 `1.46.24`。 |
