# requirements

## Status

ready

## 范围内

- 更新 `SKILL.md`「怎么用」：用户索要某语言判据时，把该语言参考文件全文原样交给用户，不自行数条数、不改写、不另加摘要；项目版本与最低支持版本的比较仍由模型按参考文件头做。
- 暂时屏蔽 Python 入口：`SKILL.md` 的 `description` 当前语言改为只有 `Erlang（OTP 29）`；`references/python.md` 移到插件外 `.scratch/language-idioms-python/shelved/python.md`；屏蔽期间问 Python 走现有规则，说明当前不支持并停下。
- 评测调整：从 `evals/language-idioms/eval.yaml` 的 `cases` 列表移除 14 条 Python 相关用例（TC-13 至 TC-25、TC-27），YAML 与夹具原样保留、不再加载；在用用例为 13 条（TC-1 至 TC-12、TC-26）。TC-26 判据改为参考文件只有 Erlang、去掉 `python.md` 提及；TC-12 及相关测试设计文档按「回复原样交出参考文件全文、不自行数条数或摘要」的口径调整；三遍验收全部通过。
- 插件版本号按仓库规则抬升（修改原有内容，抬最后一位）；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。

## 范围外

- 恢复 Python 入口，以及修改 `references/python.md` 的内容。
- 新增 Python 用例或改动保留的 Python YAML 与夹具。
- 代码审核与设计判断本身。技能已有分界：语言判据只约束写法，不判断设计好坏。
- 非 CPython 实现与 Python 版本边界。
- 新增提取判据的脚本或其它读取判据的程序。

## 触发条件

- 用户向 `language-idioms` 索要某语言判据（如「把 language-idioms 技能里 Erlang 的判据交给我」）时，把该语言参考文件全文原样交给用户，不自行数条数、不改写、不另加摘要。
- 项目目标语言为 Erlang、需要语言机制事实或审查写法时，按 `SKILL.md` 读取 `references/erlang.md`。
- 项目目标语言为 Python 或其他没有参考文件的语言时，走「不支持」分支。

## 输入边界

- 用户请求的判据对象按目标语言对应 `references/` 下的参考文件（当前只有 `erlang`）；没有参考文件的语言按不支持处理。
- 参考文件格式沿用现有约定：文件头写「按 X 核对；最低支持 Y」，条目按三档分组，条目名是 `###` 标题，每条写「事实 / 判据 / 后果」三段。
- 输入数据只来自技能目录内的参考文件；不调用网络或外部服务。

## 正常结果

- 用户索要 `erlang` 判据时，回复原样交出 `references/erlang.md` 全文（带文件头的核对版本与最低支持版本、条目目录及全部条目），不自行数条数、不改写、不另加摘要。
- Erlang 项目的审查与场景取用继续按 `references/erlang.md` 给条目与判据。

## 异常结果

- 用户问 Python 或其他没有参考文件的语言：技能按现有规则说明当前不支持并停下，不给判据。
- 项目目标版本低于参考文件标明的最低支持版本：仍说明最低支持版本，不直接按该参考文件给判据。

## 验收口径

- `plugin/skills/language-idioms/SKILL.md` 的 `description` 只列 Erlang；「怎么用」写明索要判据时把参考文件全文原样交给用户、不自行数条数、不改写、不另加摘要；`SKILL.md` 全文不出现 Python。
- `references/python.md` 不在 `plugin/` 下，已移到 `.scratch/language-idioms-python/shelved/python.md`；`references/erlang.md` 与改动前一致。
- `evals/language-idioms/eval.yaml` 的 `cases` 列表为 13 条（TC-1 至 TC-12、TC-26）；14 条 Python 用例 YAML 与夹具仍在仓库；TC-26 判据已同步；TC-12 与相关测试设计文档已按回复原样交出参考文件全文的口径更新。
- 在用 13 条用例三遍验收全部通过。
- `bash checks/verify.sh --changed` 通过。
- 插件版本号已抬最后一位，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。
