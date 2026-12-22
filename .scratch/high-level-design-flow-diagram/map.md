# 地图：高层设计时序图补参与方信息与步骤改编号文本

## Destination

`high-level-design` 技能产出的 `high-level-design.md` 按新形态写：「数据流」栏的 Mermaid 时序图补上参与者类别、进程名、模块名、步骤号、作用描述、协议或通道与同步异步；时序图后的步骤说明改成 1. 2. 3. 编号文本；模板、判据与评测同步改到位，仓库检查通过、版本号抬起。

## Notes

- 仓库是 shared-skills 插件仓库：改动落 `plugin/skills/high-level-design/`（模板 `references/high-level-design-template.md`、判据 `references/criteria.md`）与 `evals/high-level-design/`（用例、夹具、测试设计文档）。
- 交付前按仓库约定，把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致。
- 相关技能：`shared-skills:high-level-design`、`shared-skills:requirements-doc`、`shared-skills:skill-judge`、`shared-skills:coding-workflow`。
- 现状：模板「数据流」栏每个场景配一张 Mermaid 时序图（`sequenceDiagram`）和一张步骤表（列为步、发起方、输入、输出、去向）；时序图的参与方用 `architecture-design.md` 里的模块名与系统边界里的外部系统名。
- 原型：[prototype/index.html](prototype/index.html)（B 多行展开式的定稿预览：时序图新形态与编号步骤文本）。

## Decisions so far

- [时序图补充进程名、模块名、接口提供方的写法](issues/01-sequence-diagram-participant-details.md)：时序图补参与者类别、进程名、模块名、步骤号、作用描述、协议或通道与同步异步；参与者写「模块：模块名 / 进程：进程名」或「外部系统：名字」，消息三行写步骤号. 消息名（核心参数）、作用一句话、协议或通道与同步异步；接口名与接口提供方不写（箭头已表明）；来源取 `architecture-design.md` 与本层「通信协议与消息」栏；原型选 B「多行展开式」。

## Not yet specified

- 判据 3、判据 4 以及「成功流转」「失败与超时流转」等栏目按新形态怎么改说法（依赖 01、02 的结论）。
- 评测用例、夹具与测试设计文档按新形态怎么同步（依赖 01、02 的结论）。

## Out of scope

（无）
