# 地图：非功能需求清单加入线程安全性

## Destination

`shared-skills:nonfunctional-requirements` 技能加入「线程安全性」这一类非功能约束：清单新增「线程安全性」类问题条目并插在「并发与超时」之后（其后各类编号顺延），模板新增「线程安全性」栏目，`SKILL.md` 与 `README.md` 的相关文字与计数同步，交付前抬版本号；`evals/nonfunctional-requirements/` 这次不改。

## Notes

- 仓库是 shared-skills 插件仓库：改动落 `plugin/skills/nonfunctional-requirements/` 的 `SKILL.md`、`references/checklist.md`、`references/nonfunctional-requirements-template.md`、`README.md`。
- 交付前按仓库约定，把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致。
- 相关技能：`shared-skills:nonfunctional-requirements`、`shared-skills:coding-workflow`、`shared-skills:skill-judge`。
- 现状：清单 5 类 18 条（1 数据规模、2 性能上限、3 并发与超时、4 资源边界、5 失败与重试，条号 1–18 连续）；模板五个内容栏目加 Status（「六个栏目标题」）；`README.md` 写「全量 18 条问题清单」「五个内容栏目」「18 条问题清单」；`SKILL.md` 的 description 列举类别「性能上限、并发与超时、失败与重试、资源边界、数据规模」。
- 已查过没有其它联动：`coding-workflow` 的正文与 `detailed-design/references/criteria.md` 都不列非功能约束的类别。
- 术语：「线程安全性」沿用用户用词。
- 后续需求与设计按 `shared-skills:coding-workflow` 走；本图只到决策清楚。

## Decisions so far

- [改动范围与评测同步](issues/01-scope-and-eval-sync.md)：只改 `plugin/skills/nonfunctional-requirements/` 技能包，不动 `evals/nonfunctional-requirements/`，不建测评阶段；交付前抬版本号。
- [线程安全性作为新增一类](issues/02-category-as-new-class.md)：新增独立的「线程安全性」类，清单加一类条目、模板加一个栏目；不并进「并发与超时」。
- [条目内容由设计阶段拟定](issues/03-item-content-by-design.md)：不要求用户先给草案；条目由后续设计阶段拟出，写进需求文档时交用户确认。
- [位置与编号顺延](issues/04-placement-and-renumbering.md)：清单与模板里「线程安全性」排在「并发与超时」之后；其后的「资源边界」「失败与重试」编号顺延。
- [线程安全性的常见核对问题](issues/07-thread-safety-common-questions.md)：资料在 `.tmp/research/thread-safety/`，51 个来源（一级 50、二级 1）指向 6 个核对维度、24 条候选核对问题；没有跨语言统一的官方核对清单。
- [线程安全性这一类要列哪些问题条目](issues/05-thread-safety-checklist-items.md)：取研究候选的 A–D 四组；4 条问题，条号 12–15（原 12–18 顺延为 16–22）：共享范围、线程安全级别与责任、共享可变状态的保护手段、不允许出现的并发问题（竞态条件、数据竞争、死锁）。
- [模板新栏目与相关文字怎么同步](issues/06-template-and-text-sync.md)：模板加「线程安全性」栏（栏目说明与示例行已定稿）；计数改为六个内容栏目、七个栏目标题、22 条、六类约束；description 类别列举加「线程安全性」、触发语加「线程安全要求定没定」；筛选依据与「整份不适用」维度表加「有无多线程」；README 来源栏补一句。

## Not yet specified

（无）

## Out of scope

- 评测同步：`evals/nonfunctional-requirements/` 的 9 条用例与测试设计文档这次不改（用例里多处写死「18 条」「六个栏目」等，改后与技能对不上）；不建测评阶段、不跑测。
