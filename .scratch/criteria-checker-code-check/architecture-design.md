# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本需求只改技能文档（`plugin/skills/*/SKILL.md`、`coding-workflow/references/criteria-checker-dispatch.md`）与插件 agent 的 Markdown 定义（`plugin/agents/criteria-checker.md`）、两处版本号，不改变系统与外部交互的边界。 |
| 模块划分 | 不适用 | 不改模块划分，不新增系统模块；`plugin/agents/criteria-checker.md` 是既有的插件内置 agent 定义文件，不是系统模块。 |
| 依赖方向 | 不适用 | 不改模块间依赖方向；不新增或改变技能之间的引用关系。 |
| 变化范围 | 不适用 | 没有按变化场景改造的模块。 |
| 技术与部署约束 | 不适用 | 不改技术选型与部署形态；改动随 shared-skills 插件既有分发方式走，只抬两处版本号。 |
