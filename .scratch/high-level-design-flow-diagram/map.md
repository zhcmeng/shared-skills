# 地图：高层设计时序图补参与方信息与步骤改编号文本

## Destination

`high-level-design` 技能产出的 `high-level-design.md` 按新形态写：按场景组织（场景清单 → 按场景展开 → 跨场景）；场景的 Mermaid 时序图补上参与者类别、进程名、模块名、步骤号、作用描述、协议或通道与同步异步；时序图后的步骤说明改成 1. 2. 3. 编号规则文本；删掉被包含的通信协议与消息、跨组件数据、成功流转三张表；模式代价表带小标题「模式代价」；模板与判据同步改到位（评测这次不改），仓库检查通过、版本号抬起。

## Notes

- 仓库是 shared-skills 插件仓库：改动落 `plugin/skills/high-level-design/`（`SKILL.md`、模板 `references/high-level-design-template.md`、判据 `references/criteria.md`）；`evals/high-level-design/` 这次不改（见 Out of scope）。
- 交付前按仓库约定，把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致。
- 相关技能：`shared-skills:high-level-design`、`shared-skills:requirements-doc`、`shared-skills:skill-judge`、`shared-skills:coding-workflow`。
- 现状：模板「数据流」栏每个场景配一张 Mermaid 时序图（`sequenceDiagram`）和一张步骤表（列为步、发起方、输入、输出、去向）；时序图的参与方用 `architecture-design.md` 里的模块名与系统边界里的外部系统名。
- 原型：定稿预览 [prototype/by-scenario.html](prototype/by-scenario.html)（按场景组织：场景清单 → 按场景展开 → 跨场景）；中间版本 [prototype/index.html](prototype/index.html)（A–D 变体对比）、[prototype/dedup.html](prototype/dedup.html)（十栏结构的去重前后对比）。

## Decisions so far

- [时序图补充进程名、模块名、接口提供方的写法](issues/01-sequence-diagram-participant-details.md)：时序图补参与者类别、进程名、模块名、步骤号、作用描述、协议或通道与同步异步；参与者写「模块：模块名 / 进程：进程名」或「外部系统：名字」，消息三行写步骤号. 消息名（核心参数）、作用一句话、协议或通道与同步异步；接口名与接口提供方不写（箭头已表明）；来源取 `architecture-design.md` 与本层「通信协议与消息」栏；原型选 B「多行展开式」。
- [步骤说明改 1. 2. 3. 编号文本的格式](issues/02-step-list-numbered-text.md)：步骤去掉发起方标题行，每条是一条带主体的完整规则句子（写存储的写明写哪个存储）；一步有多条规则用 a. b. c. 分条。
- [改动范围与评测同步](issues/03-scope-and-eval-sync.md)：同时改 `SKILL.md` 第 36 行那一句（改成指向模板的说法）；模板与判据同步改，形态的规定只在模板一处；这次不动 `evals/high-level-design/`，不建测评阶段、不跑测；不改 `checks/` 下的校验脚本，交付前跑 `bash checks/verify.sh`。
- [文档按场景组织、删掉被包含的表](issues/04-by-scenario-and-table-removals.md)：按场景组织（场景清单 → 每个场景一节：触发条件、数据流、事务边界含模式代价表、失败与超时流转 → 跨场景：持久化、非功能约束的高层应对、跨阶段数据约束）；删掉通信协议与消息、跨组件数据、成功流转三张表；模式代价表加小标题「模式代价」。

## Not yet specified

（无）

## Out of scope

- 评测同步：`evals/high-level-design/` 的测试设计文档、用例期望与夹具这次不改（用户 2026-12-23 定「先不改」，见 [改动范围与评测同步](issues/03-scope-and-eval-sync.md)）；旧评测与新的技能形态暂时对不上。
