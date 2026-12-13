# requirements

## Status

ready

## 范围内

- 给 `plugin/skills/language-idioms` 增加 Python 参考文件 `references/python.md`，结构与 `references/erlang.md` 一致：文件头写核对版本与复核要求、按档分组的条目目录、条目按三档分组、「事实 / 判据 / 后果」三段式。
- 内容覆盖三层：
  - 语言核心：作用域、可变默认参数、迭代协议、异常、比较与 hash 等。
  - 运行时与并发：GIL、free-threading、引用计数、threading / asyncio / multiprocessing 的机制陷阱。
  - 最易错的标准库：datetime 时区、float 与 decimal、json 往返、re、导入系统。
- 条目按 CPython 3.13 核对；带版本条件的条目保留版本条件；覆盖 3.11 及以上。
- 更新 `SKILL.md` 的 description：当前语言从「Erlang（OTP 29）」扩为「Erlang（OTP 29）、Python（3.13）」。
- 在 `evals/language-idioms` 下新增 Python 评测用例，按现有 TP-1、TP-2、TP-3 三条规程的形态组织。

## 范围外

- 非 CPython 实现（PyPy、GraalPy 等）。
- Python 2 与 Python 3.10 及以下。
- 代码审核与设计判断本身。技能已有分界：语言判据只约束写法，不判断设计好坏。

## 触发条件

- 项目目标语言为 Python，且需要按语言机制事实写代码、判断某种写法会不会出错或只是性能退化时，按 `SKILL.md` 现有机制读取 `references/python.md`。

## 输入边界

- 事实来源限 CPython 官方文档与 PEP；不引用二手博客、教程或未经核实的经验说法。
- 核对基准为 CPython 3.13。条目涉及的版本差异（例如 free-threading、JIT、type 语句、异常组）写进条目并标版本条件。
- 条目格式与 `references/erlang.md` 相同：条目名是中文描述式，句子里带机制事实；可带代码块。

## 正常结果

- 模型在 Python 项目中按 `references/python.md` 取得对应档位的判据，设计和实施时能引用条目名作为依据。

## 异常结果

- 项目目标语言没有参考文件时，按 `SKILL.md` 现有机制说明当前不支持该语言并停下。
- 参考文件的核对版本与项目实际使用的 Python 版本不一致时，按文件头的复核要求处理。

## 验收口径

- `references/python.md` 存在，结构同 `references/erlang.md`：文件头有核对版本与复核要求，有按档分组的条目目录，条目按三档分组，每条写「事实 / 判据 / 后果」。
- 每条事实能追到 CPython 官方文档或 PEP。
- `SKILL.md` 的 description 已更新为包含 Python 与核对版本。
- `evals/language-idioms` 新增的 Python 用例能用 `skill-up` 跑通并通过判定。
- `bash checks/verify.sh --changed` 通过。
- 插件版本号按仓库规则抬升（新增功能，抬中间位）；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。
