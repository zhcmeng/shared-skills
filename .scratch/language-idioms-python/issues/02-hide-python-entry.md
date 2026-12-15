# 暂时屏蔽 Python 入口

Type: grilling
Status: resolved

## Question

暂时屏蔽 `language-idioms` 的 Python 入口：具体屏蔽哪些出入口（`description` 与 `SKILL.md` 里的 Python 提示、`references/python.md` 是否移出插件）、屏蔽期间用户问 Python 时技能的对外行为是什么、以后恢复时保留哪些内容？

背景：用户提出，Python 训练数据大，对模型可能不是增量信息；且判据数据量约 80+ KB。

## Answer

用户 2026-12-15 确认：

- 屏蔽范围：`SKILL.md` 的 `description` 去掉「Python（3.13）」，只留「当前语言：Erlang（OTP 29）」；`references/python.md` 移到 `.scratch/language-idioms-python/shelved/python.md`，`plugin/` 不再分发它。以后恢复时移回 `references/` 并改回 `description`。
- 屏蔽期间问 Python：按 `SKILL.md` 现有规则走「没有该语言的参考文件 → 说明当前不支持这门语言并停下」，不给判据，不在 `SKILL.md` 新增特殊文案。
- 评测：从 `evals/language-idioms/eval.yaml` 的 `cases` 列表移除 14 条 Python 相关用例（TC-13 至 TC-25、TC-27），YAML 与夹具原样保留在仓库里不再加载，恢复时加回；不新增 Python 用例。保留 13 条：TC-1 至 TC-12 与 TC-26。TC-26 判据里「参考文件只有 Erlang 与 Python」改为只有 Erlang，并去掉 `python.md` 的提及。
- 提取脚本：不硬编码语言名单，按 `references/<language>.md` 是否存在工作；文件不存在就打印「不支持的语言：<language>」并退出非零。
