# 非功能需求：高层设计文档按场景组织与新形态

## Status

ready

本需求不涉及非功能约束。

| 维度 | 判断 | 依据 |
|:---|:---|:---|
| 程序形态 | 不适用 | 只改技能文档（`plugin/skills/high-level-design/` 下的 `SKILL.md`、`references/criteria.md`、`references/high-level-design-template.md` 三份 Markdown）；没有服务端、CLI 或批处理程序。 |
| 有无数据库 | 不适用 | 没有数据库，不存数据。 |
| 有无外部调用 | 不适用 | 不改网络或外部接口；改的是 Claude Code 技能文本。 |
| 部署环境 | 不适用 | 技能随 shared-skills 插件分发、安装到 Claude Code 的技能目录，没有部署与运行环境要求。 |

因此数据规模、性能上限、并发与超时、资源边界、失败与重试五类约束均无适用条目。
