# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本需求只修改插件内两个既有技能包的 Markdown 规则文本（`coding-workflow/SKILL.md`、`detailed-design/SKILL.md` 与 `detailed-design/references/criteria.md`）及两处版本号；使用者、宿主模型、插件分发包与外部系统之间的交互边界和交互内容均不变化。 |
| 模块划分 | 不适用 | 不新增、删除、合并或拆分任何模块、技能包或包内文件；改动限定在 `coding-workflow` 与 `detailed-design` 两个既有技能包已有的文件之内，包的职责划分保持原样。 |
| 依赖方向 | 不适用 | `coding-workflow` 调用 `detailed-design`、`superpowers:brainstorming`、`criteria-checker` 等既有技能与子代理的调用关系不增减；不引入新的跨模块或跨技能依赖，也不改变依赖方向。 |
| 变化范围 | 不适用 | 变化吸收位置不变：本次是把已确定的新开发流程写法与判据条目改写到负责该规则的既有文件里，不调整「哪类外部变化由哪个模块或技能包吸收」的划分，也不新增扩展点。 |
| 技术与部署约束 | 不适用 | 交付物仍是纯 Markdown 技能文件与 JSON 版本号字段，沿用现有插件按版本号目录安装与分发的方式，不引入新语言运行时、构建工具、脚本或服务部署形态。 |
