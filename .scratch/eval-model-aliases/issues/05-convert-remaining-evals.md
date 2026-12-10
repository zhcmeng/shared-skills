# 其他 9 个评测改成别名

Type: task
Status: resolved

Blocked by：无（03 已 resolved）

## Question

本批验证通过后，把 `evals/` 下其余 9 个技能评测的模型栏改成别名。

现状：

- 判官 106 处写 `anthropic/claude-sonnet-4-6`，这个值在组织级拒绝列表里，这些评测现在跑不了。
- 被测：`detailed-design`、`language-idioms` 的 `eval.yaml` 写 `claude-sonnet-4-6`；其余 7 个没写 `engine.model`。
- 判官写成带 provider 前缀的 `provider/name`，与本次要用的裸别名 `opus` 写法不同。

要定的事：

- 改成裸别名时 `provider` 字段怎么处理（`model.name` 去掉前缀，`provider` 留还是删）。
- 每个评测改完要不要都重跑三遍验收，还是只跑一遍看能跑起来。按本批验证的结果再定。

**已定（用户 2026-12-10）**：

- `provider` 照本批先例：`engine.model` 保留 `provider: anthropic`，`name` 写别名 `sonnet`；判官条目原本没有 provider 字段，值写成裸别名 `opus`。
- 验收只做 `skill-up validate`，不实跑。局限：别名能不能被组织级放行、实际解析到哪个模型，这次没有实跑核对；本批已实跑验证过同一套机制。

## Answer

- 106 个 case 文件的判官栏 `model: anthropic/claude-sonnet-4-6` 全部改成 `model: opus`（每个文件恰好一处）。
- `detailed-design`、`language-idioms` 的 `engine.model.name` 改成 `sonnet`，`provider: anthropic` 保留；两处注释里「与判官用的是同一个模型写法」改成「与判官栏用的都是角色别名，实际模型由用户级配置决定」。
- 9 个评测逐个 `skill-up validate` 通过，载入用例数：architecture-design 11、detailed-design 12、high-level-design 13、language-idioms 12、nonfunctional-requirements 7、plain-language 12、requirements-doc 15、token-counter 9、translate-docs 11。
- 未登记在 eval.yaml 的 case 文件也一并改了（plain-language 3 个：TC-8、TC-9、TC-14；token-counter 1 个：TC-32）；它们本来就不在跑测里，登记与否是另一件事。
- 没有实跑。
