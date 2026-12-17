# test-case-design 模板拆分

> 本地图作废，不再执行。

## Destination

把 `plugin/skills/test-case-design/references/文档模板.md` 拆成每个模板一个独立文件；字段名、编号规则、写法与检查脚本的行为保持不变，拆分只改文件组织。

## Notes

- 当前文件：`references/文档模板.md`，十节；六份通用稿与第七份实施方案规格说明的模板、共用规则都在这一个文件里。
- 约束：拆分只改文件组织，不改字段名、编号方案、各栏写法与判据；`check_docs.py`、`check_landing.py`、`issue_ids.py`、`tests/test-case-design/test_example.py` 的行为不能坏。
- 相关技能：`shared-skills:test-case-design`、`superpowers:writing-skills`。
- 当前分支：`test-case-design/user-simulator-default`；拆分是否另开分支，由票决定。

## Decisions so far

（暂无）

## Not yet specified

（暂无）

## Out of scope

- 改字段名、编号方案、各栏写法与判据。
- 改六份通用稿的测试设计规矩。
- 改 `evals/` 下的评测配置与用例。
- 改上游 `C:\Study\skill-up`。