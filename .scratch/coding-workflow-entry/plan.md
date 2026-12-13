# 实施计划

## 阶段 1：架构设计（全局）

目的：定 `plugin/commands/` 在插件分发结构中的位置、两处副本与离线包、检查链的关系，以及 trigger 规则的改动边界。

适用性判断：适用。依据：新增命令目录改变插件的分发结构；`include.json` 与检查模块的依赖方向随之变化。

调用：`superpowers:brainstorming` + `shared-skills:architecture-design` + `shared-skills:language-idioms`。

产物：`architecture-design.md` + `stages/stage-design-1.md`。

检查：builder check → 用户批准 → `superpowers:writing-plans` → 执行。

## 阶段 2：高层设计（全局）

目的：判断本需求是否存在跨组件数据流、通信协议、持久化与事务边界。

适用性判断：不适用。依据：命令是单个 Markdown 文件，没有跨组件数据流、通信协议、持久化与事务边界。

处理：写 `high-level-design.md` 结论文档，正文只写「本层不适用」与依据；用户确认后冻结。不产出 `stages/stage-design-2.md` 与 `stages/stage-plan-2.md`。

## 阶段 3：详细设计（入口命令与检查）

目的：定命令 frontmatter 与正文的最终文本、trigger 规则的最终文本、两处副本的检查方式、离线包清单与 `75-include-manifest.sh` 的改动。

适用性判断：适用。

执行状态：已完成。实施内容由阶段 1 的实施计划 `stages/stage-plan-1.md` 覆盖并落地（入口命令、`26` 同步、`75` 与离线包清单、trigger 规则），未另出 `stages/stage-design-3.md` 与 `stages/stage-plan-3.md`。

调用：`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms`。

产物：`stages/stage-design-3.md` → builder check → 用户批准 → `stages/stage-plan-3.md` → 执行。

## 验收

- 按 `requirements.md` 的验收口径逐条核对。
- 用入口重走 `architecture-design-doc-format` 改造，确认模型从需求环节开始、不跳过环节。
