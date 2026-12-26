# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本次改动只改 `plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/test-case-design/SKILL.md`、`plugin/skills/test-case-design/README.md` 三份 Markdown 的措辞与版本号，不改变本仓库的系统边界与外部交互方。 |
| 模块划分 | 不适用 | 不增删仓库里的技能或模块，只在 `coding-workflow` 与 `test-case-design` 两个技能包内改文本。 |
| 依赖方向 | 不适用 | 技能之间的依赖与引用关系不变：两个技能仍按条件调用 `/skill-upper`，没有新增或改变依赖方向。 |
| 变化范围 | 不适用 | 改的是措辞与测试项分流的判定文字，没有需要按变化点拆分的架构部分。 |
| 技术与部署约束 | 不适用 | 不改技术选型与部署形态，技能仍随 shared-skills 插件分发。 |
