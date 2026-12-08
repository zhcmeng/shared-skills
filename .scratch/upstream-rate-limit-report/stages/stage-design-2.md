# 阶段 2 设计：评测分三遍跑，出错即停

## 意图与目标

评测要求三遍全过才算通过。现在是一次命令跑完三遍（`--iteration 3`），中途出了错也停不下来，白白把后两遍跑完。出错的原因在上游时（限流、容量不足），后两遍只会重复失败并继续消耗额度。

改成一遍一遍跑：每遍 `skill-up run <配置路径> --iteration 0 --output-dir <这一批的目录>`，三遍用同一个 `--output-dir`，分别落进 `iteration-1`、`iteration-2`、`iteration-3`。每遍跑完读 `<这一批的目录>/iteration-N/result.json` 的 `case_results`，只要有一条 `status` 不是 `PASS`（FAIL 或 ERROR）就停下报告，不跑下一遍。

口径不变：三遍都全过才算通过。

## 不做

- 不改 skill-up 工具本身。`C:\Study\skill-up` 是 alibaba/skill-up 的克隆，0.16.0 没有提前停止的选项。
- 不改口径：三遍全过才算通过。
- 不改 `usage-notes.md`：里面没有跑法。
- 不改 `plugin/skills/test-case-design/README.md` 与 `plugin/.claude-plugin/plugin.json` 里「跑 3 遍」的说法：口径没变，变的只是跑法。
- 不改阶段 1 定下的四段 ERROR 文字。
- 不写循环脚本：规则里已经写明每遍跑完要看结果，脚本要维护，而且脚本跑完才知道结果，等于没停。

## 约束

- 规则文件 `plugin/rules/skill-up-run-pass-criteria.md` 与项目级副本 `.claude/rules/skill-up-run-pass-criteria.md` 逐字一致；`paths:` 声明不动。
- 文字按 `plugin/skills/plain-language/rules.md` 的要求写；不用 emoji 这类非 BMP 字符。
- 版本号阶段 1 已抬到 1.39.1，阶段 2 不再抬：一批内容共用一个号。
- 提交前跑 `bash checks/verify.sh rules` 与 `bash checks/verify.sh test-case-design`。
- **提交里不要带 `checks/` 下的文件**：`80-module-picker.sh` 的修正还在另一个 effort 的工作目录里没合进 main，提交时碰到 `checks/` 会让 80 模块在提交前钩子里再跑一次，把仓库配置改坏（2026-12-07 19:48 踩过）。本次改的五个文件都不在 `checks/` 下。

## 考虑过的做法

| 做法 | 取舍 | 结论 |
|:---|:---|:---|
| 给 skill-up 加提前停止选项 | 一次命令内就能停，但要改 alibaba/skill-up 的本地克隆，升级 skill-up 时改动会丢 | 不选 |
| 一次 `--iteration 3`，中途盯终端输出 | 命令跑完三遍才返回，模型没有办法中途叫停它 | 不选 |
| 分三遍跑，每遍 `--iteration 0` | 工具不动，出错即停 | 选 |
| 三遍都 `--iteration 0`，还是第一遍 `--iteration 1` | 都用 `--iteration 0` 只有一种写法，规则里好写 | 选都 `--iteration 0` |
| 只 ERROR 停，FAIL 跑完三遍 | FAIL 跑完三遍能看分布来定位不稳的判据，但已经注定不通过时后两遍是白跑 | 不选，FAIL 也停 |

## 已定的做法

### 规则文件 `plugin/rules/skill-up-run-pass-criteria.md`

第 15–16 行现在这两行：

> 跑法是 `skill-up run <配置路径> --iteration 3`：三个样本落进 `iteration-1` 到 `iteration-3`，终端给每条用例一行汇总，
> 形如 `case_a: 3 trials, 2 PASS, 1 FAIL -> flaky`。判定就看这些行——有一条用例不是 3 次全 PASS，这一批就不算通过。

换成下面两段：

```markdown
**分三遍跑，一遍一遍来。**每遍跑 `skill-up run <配置路径> --iteration 0 --output-dir <这一批的目录>`，三遍用同一个 `--output-dir`。
`--iteration 0` 会接在目录里已有的 `iteration-N` 后面，所以三次分别落进 `iteration-1`、`iteration-2`、`iteration-3`。
不用 `--iteration 3`：那条命令跑完三遍才返回，中间出了错停不下来。

**每遍跑完先看结果，有错就停。**读 `<这一批的目录>/iteration-N/result.json` 的 `case_results`，只要有一条 `status` 不是 `PASS`，
这一批就是没通过：停下，不跑下一遍。FAIL 照实记下哪条用例、哪条判据没过；ERROR 报报错原文、已经收集到的证据、可选做法。都等用户决定。
```

第 13 行「默认跑 3 遍……这一批才算通过」、第 22–24 行「有一遍没过……」与末尾四段都不动。

### `plugin/skills/test-case-design/references/文档模板.md` 第 427 行

这段开头现在是：

> **同一批默认跑 3 遍，3 遍都 100% 通过才算通过。**跑法是 `skill-up run <配置路径> --iteration 3`：3 个样本落进 `iteration-1` 到 `iteration-3`。

改成：

> **同一批默认跑 3 遍，3 遍都 100% 通过才算通过。**跑法是分三遍跑：每遍 `skill-up run <配置路径> --iteration 0 --output-dir <这一批的目录>`，三遍用同一个 `--output-dir`，三次分别落进 `iteration-1` 到 `iteration-3`；每遍跑完读 `<这一批的目录>/iteration-N/result.json` 的 `case_results`，有哪条 `status` 不是 `PASS` 就停下报告，不跑下一遍。

这一段后面「改完重新跑 3 遍」与 ERROR 那句不动。

### `plugin/skills/test-case-design/references/文档示例.md` 第 287、290、294 行

第 285–288 行的命令示例块现在是：

```text
$ts = Get-Date -Format "yyyy-MM-dd-HHmm"    # bash 上是 ts=$(date +%Y-%m-%d-%H%M)
skill-up run evals/login/eval.yaml --iteration 3 --output-dir "evals/login/runs/$ts"
```

改成同一行命令重复三次：

```text
$ts = Get-Date -Format "yyyy-MM-dd-HHmm"    # bash 上是 ts=$(date +%Y-%m-%d-%H%M)
skill-up run evals/login/eval.yaml --iteration 0 --output-dir "evals/login/runs/$ts"
skill-up run evals/login/eval.yaml --iteration 0 --output-dir "evals/login/runs/$ts"
skill-up run evals/login/eval.yaml --iteration 0 --output-dir "evals/login/runs/$ts"
```

第 290 行现在是：

> 报告落在 `evals/login/runs/<这批的时间戳>/`，底下 `iteration-1/` 到 `iteration-3/` 是 skill-up 自己追加的——这一批里跑的第几回就是几。

改成：

> 报告落在 `evals/login/runs/<这批的时间戳>/`，底下 `iteration-1/` 到 `iteration-3/` 是 skill-up 自己追加的——`--iteration 0` 接在已有的编号后面，三次命令分别落进 1、2、3。每跑完一遍先读那一遍的 `result.json`，有哪条不是 `PASS` 就停下，不跑下一遍。

第 294 行开头现在是：

> **同一批默认跑 3 遍，3 遍都 100% 通过才算通过**（`--iteration 3`）。……有一遍没过，这一批就是没通过：照实记下哪条用例、哪一遍、哪条判据没过，……

改成：

> **同一批默认跑 3 遍，3 遍都 100% 通过才算通过**（分三遍跑，每遍 `--iteration 0`）。……有一遍没过就停下，不跑下一遍，这一批就是没通过：照实记下哪条用例、哪一遍、哪条判据没过，……

### 项目级副本

改完把 `plugin/rules/skill-up-run-pass-criteria.md` 整份逐字复制到 `.claude/rules/skill-up-run-pass-criteria.md`。

### 版本号

不抬。阶段 1 已把两处版本号从 1.39.0 抬到 1.39.1，这批内容共用这一个号。

## 验收

- `plugin/` 下搜 `--iteration 3` 没有结果。
- 规则文件里有分三遍跑的命令、每遍后读 `result.json` 的 `case_results`、有非 `PASS` 就停下这三样。
- 规则文件第 13 行的口径与现在一致；`paths:` 声明与现在一致。
- 两份规则副本逐字一致。
- `bash checks/verify.sh rules` 通过。
- `bash checks/verify.sh test-case-design` 通过。
- 改过的文件里没有码点大于 U+FFFF 的字符。

## 留给实施者的

- 改动顺序与提交粒度。
- 验收里各条命令的具体跑法。
