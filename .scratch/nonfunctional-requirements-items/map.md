# 地图：非功能约束清单扩展（数据存储、线程安全性、降级与兼容）

## Destination

`shared-skills:nonfunctional-requirements` 技能完成四项改动：新增「数据存储」类（含表字段长度上限/字段类型选取与索引选取两条新条目，原「数据规模」的两条移入）、新增「线程安全性」类（内容沿用旧地图决议）、「失败与重试」类加「降级」「兼容」两条、数据规模类只留请求量与响应体大小；清单重排为 7 类 26 条，模板与 `SKILL.md` 文字同步，交付前抬版本号；`evals/nonfunctional-requirements/` 这次不改。

## Notes

- 仓库是 shared-skills 插件仓库：改动落 `plugin/skills/nonfunctional-requirements/` 的 `SKILL.md`、`references/checklist.md`、`references/nonfunctional-requirements-template.md`；`README.md` 只有一句话、无计数，不改。
- 交付前按仓库约定，把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致。
- 相关技能：`shared-skills:nonfunctional-requirements`、`shared-skills:coding-workflow`、`shared-skills:skill-judge`。
- 线程安全性全部沿用[旧地图](../nonfunctional-thread-safety/map.md)的 7 张决议票内容（4 条条目原文、模板栏说明与示例行、筛选依据补「有无多线程」）；只有类序号、条号与计数按本次重排。
- 现状：清单 5 类 18 条（1 数据规模 1–4、2 性能上限 5–8、3 并发与超时 9–11、4 资源边界 12–14、5 失败与重试 15–18）；模板 5 个内容栏目加 Status（六个栏目标题），第 3 行「五个内容栏目」「六个栏目标题与顺序不动」、第 57 行「不套上面五个内容栏目」、第 75 行五类结论句；`SKILL.md` 的 description 列举「性能上限、并发与超时、失败与重试、资源边界、数据规模」，筛选依据为程序形态、有无数据库、有无外部调用、部署环境。
- 用户 2026-12-31 的原话要点：「数据库表大小」指表行数，原有「单表多少行？数据保留多久？」已覆盖，不重复加；「字段长度限制（字段类型选取）」重点在用户定不出长度，由主持方按实际存放内容的极限情况算出最大长度、交用户确认后再选字段类型与长度（Erlang 只是例子）；「不降级处理、不兼容错误」默认禁止降级与兼容处理、出错必须直接报错。
- 已查过没有其它联动：`coding-workflow` 的正文与 `detailed-design/references/criteria.md` 都不列非功能约束的类别；`checks/`、`tests/`、`docs/` 没有引用清单计数。
- 后续需求与设计按 `shared-skills:coding-workflow` 走；本图只到决策清楚。

## Decisions so far

- [改动范围与评测同步](issues/01-scope-and-eval-sync.md)：只改技能包，不动 evals，不建测评阶段；交付前抬版本号。
- [数据存储独立成一类](issues/02-data-storage-class.md)：新增第 2 类「数据存储」；原「数据规模」第 2 条与第 4 条移入，数据规模缩为 2 条。
- [表字段长度上限条目](issues/03-field-length-item.md)：新增第 5 条；主持方按字段实际存放内容的极限情况算出最大长度（不是预估），交用户确认后选能装下的字段类型与长度。
- [索引选取条目](issues/04-index-selection-item.md)：新增第 6 条；按实际查询列出索引的列、列顺序与类型；主键必须有；没有对应查询的字段不建索引。
- [降级与兼容两条](issues/05-degrade-and-compat-items.md)：失败与重试类末尾加第 25、26 条；默认禁止降级、禁止兼容处理，出错必须直接报错；例外条件收窄；没有例外必须答「没有」。
- [位置与编号重排](issues/06-placement-and-renumbering.md)：7 类 26 条编号方案；线程安全性 4 条沿用原文，排在 14–17。
- [模板与文字同步](issues/07-template-and-text-sync.md)：模板新增「数据存储」「线程安全性」两栏；数据规模栏说明与示例行改写；计数七个内容栏目、八个栏目标题、26 条、七类；维度表加「有无多线程」；`SKILL.md` 的 description 列七类、筛选依据加「有无多线程」。

## Not yet specified

（无）

## Out of scope

- 评测同步：`evals/nonfunctional-requirements/` 的用例与测试设计文档这次不改（用例里写死旧计数）；不建测评阶段、不跑测。
- 「数据库表大小」单独条目：指表行数，原「单表多少行？数据保留多久？」已覆盖，不重复加。
