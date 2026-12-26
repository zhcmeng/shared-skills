# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本需求只改技能文档（`plugin/skills/*/SKILL.md`）、新增一个插件 agent 的 Markdown 定义（`plugin/agents/criteria-checker.md`）与 include 清单、版本号，不改变系统与外部交互的边界。 |
| 模块划分 | 不适用 | 不改模块划分，不新增系统模块；新增的 `plugin/agents/criteria-checker.md` 是插件内置 agent 定义文件，不是系统模块。 |
| 依赖方向 | 不适用 | 不改模块间依赖方向；只在技能正文引用既有的第三方技能 `superpowers:brainstorming`。 |
| 变化范围 | 不适用 | 没有按变化场景改造的模块。 |
| 技术与部署约束 | 不适用 | 不改技术选型与部署形态；改动随 shared-skills 插件既有分发方式走（离线包 include 清单与版本号）。 |
