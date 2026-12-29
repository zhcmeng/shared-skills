# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本次只改五个技能包与 `criteria-checker` 提示词里的规则文本与判据（语言判据来源改为项目自己的编码规范类技能优先，`language-idioms` 保底）；技能的使用者与系统边界不变。 |
| 模块划分 | 不适用 | 不新增、不拆分技能或代码模块；改动都在现有技能包、`references/` 与 agent 提示词文件内。 |
| 依赖方向 | 不适用 | 不新增技能之间的依赖；技能调用其它技能的集合不变。 |
| 变化范围 | 不适用 | 改动限于 `coding-workflow`、`architecture-design`、`high-level-design`、`detailed-design`、`language-idioms` 五个技能包的相关条文、`criteria-checker` 提示词与交付前的版本号文件；不扩散到其它技能、规则、脚本与 `evals/`。 |
| 技术与部署约束 | 不适用 | 不新增技术选型，不改插件分发与部署方式。 |
