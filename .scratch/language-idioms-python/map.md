# language-idioms 判据原样交付与暂时屏蔽 Python 入口

## Destination

让 `plugin/skills/language-idioms` 在用户索要判据时把参考文件全文原样交付，保证条目与分组确定；同时暂时屏蔽 Python 入口。

## Notes

- 用户确认的做法（2026-12-15，最终版）：不新增脚本；在 `SKILL.md`「怎么用」写明用户索要某语言判据时，把该语言参考文件的全文原样交给用户，不自行数条数、不改写、不另加摘要；版本比较仍由模型按参考文件头做。脚本只是读文件打印，不提供额外确定性，还要多维护文件并依赖 Python，因此不用。
- 评测 `evals/language-idioms` 的 TC-12 及相关设计文档按「回复原样交出参考文件全文、不自行数条数或摘要」的口径调整（TC-25 因屏蔽 Python 停用）；未完成的阶段 6 验收作废，重新设计并重跑三遍。
- 暂时屏蔽 Python：`description` 只留 Erlang，`references/python.md` 移至 `.scratch/language-idioms-python/shelved/python.md`；问 Python 走现有不支持语言规则；14 条 Python 用例从 `eval.yaml` 的 `cases` 列表移除、文件保留待恢复，TC-26 判据同步。
- 继续使用 `.scratch/language-idioms-python`，不新开 effort。
- Python 入口暂时屏蔽的原因：Python 训练数据大，对模型可能不是增量信息；判据约 80+ KB。

## Decisions so far

- [索要判据原样交付参考文件全文](issues/01-deliver-all-criteria-verbatim.md): 不新增脚本，`SKILL.md` 写明索要判据时把参考文件全文原样交给用户，不自行数条数、不改写、不另加摘要；评测 TC-12 随口径调整。
- [暂时屏蔽 Python 入口](issues/02-hide-python-entry.md): `description` 去掉 Python，`references/python.md` 移出插件保存在 `.scratch/language-idioms-python/shelved/python.md`；问 Python 走现有不支持规则；14 条 Python 用例停用保留文件，TC-26 判据同步。

## Not yet specified

（无）

## Out of scope

（无）
