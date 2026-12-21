# numbering-manager

通用的编号管理技能：按调用方提供的 JSON 配置，给文档与成品里的编号发号、校验、对账、按模板派生名字。

做法是把编号这套机制（识别定义处、扫引用、检查规则、落成对账）做成一个只读脚本，系列定义、文档集合、检查规则和落成侧规则全部由业务方在配置里给出。本技能不内置任何编号系列，也不带默认配置。

## 五个子命令

| 子命令 | 作用 |
|:---|:---|
| `overview` | 列出每个系列已用到几号、下一个可用几号 |
| `issue` | 从盘上已定义的条目推号，给出下一个可用的号（可要多个） |
| `names` | 按模板排出每条规程的评测用例目录名 |
| `check` | 校验文档内的编号：非空、重复、连号、悬空、形制 |
| `reconcile` | 对照文档与成品做正向、反向与引用锚点检查 |

调用方式、配置字段、输出与退出码见 [SKILL.md](./SKILL.md) 以及 `references/` 下的 [config.md](references/config.md)、[commands.md](references/commands.md)。

## 配置从哪来

配置是业务方提供的 `numbering.json`（可多份合并），由调用方在命令上经 `--config` 传入。脚本不内置任何编号系列。

## 测试

测试在仓库的 `tests/numbering-manager/test_numbering.py`，运行：

```text
python -X utf8 tests/numbering-manager/test_numbering.py
bash tests/run.sh numbering-manager
```
