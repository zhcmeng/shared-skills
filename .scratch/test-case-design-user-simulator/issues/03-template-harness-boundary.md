# 模板第十节旧事实行与 harness 斜杠规则

Type: grilling
Status: resolved
Blocked by: （无）

## Question

`references/文档模板.md` 第十节第 425 行的旧事实引用要不要改？`references/harness/claude-code/说明.md` 要不要加「多轮只有第一轮以 `/技能名` 开头」？

约束：`文档模板.md` 前九节的六份通用稿不动。

## Answer

- **`文档模板.md` 第 425 行的旧事实引用**：括号里的旧事实例子删掉，模板里不再列举事实；改成只说事实从同目录的 `references/评测方案/<方案名>/方案说明.md` 的「事实与后果」总表取——事实只在 `方案说明.md` 写一处，模板不重复。「跑不了原样」那条的其余文字照旧。
- **`references/harness/claude-code/说明.md` 第一节**：补多轮的斜杠规则——多轮用例只在第一轮写 `/技能名`：固定多轮写在第一条 `turns` 的 `content` 开头，模拟用户写在 `input.prompt` 开头；技能在第一轮载入后在同一会话里接着跑，后续轮按普通用户的话写，不写 `/技能名`（模拟用户的 scenario 里也不写斜杠命令）。写成写法规则，不写成机制事实（探针未测多轮 `--resume` 下斜杠调用是否同样有效）。
- 约束照旧：`文档模板.md` 前九节的六份通用稿不动。
