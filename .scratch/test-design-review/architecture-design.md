# 架构设计

Status: frozen

## 适用性

本层不适用。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 系统边界 | 不适用 | 本需求只在既有 `test-case-design` 技能内新增判据文件与本地只读脚本、改主流程规则文本，并取消 `coding-workflow` 测评阶段一个停顿点；不新增系统、组件或对外接口。 |
| 模块划分 | 不适用 | 改动落在既有技能文件（`SKILL.md`、`references/`、`scripts/`）与既有插件 agent `criteria-checker` 上，不新增或拆分模块。 |
| 依赖方向 | 不适用 | 仍由 `test-case-design` 通过命令行调用同插件 `numbering-manager`，不新增或改变技能、模块之间的依赖方向。 |
| 变化范围 | 不适用 | 只改 `test-case-design`、`coding-workflow`、`criteria-checker` 与插件版本号文件；不涉及跨系统或跨模块的变化面划分。 |
| 技术与部署约束 | 不适用 | 沿用现有 Python 3 标准库与插件分发方式，不新增依赖、部署形态或运行环境约束。 |
