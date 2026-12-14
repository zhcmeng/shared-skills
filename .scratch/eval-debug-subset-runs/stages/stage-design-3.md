# 阶段 3 设计：跑测纪律与相关文档

依赖：`architecture-design.md`（frozen，本层不适用）、`high-level-design.md`（frozen，本层不适用）、`requirements.md`（ready）、`nonfunctional-requirements.md`（ready，不涉及非功能约束）、地图票 01–05（均已定案）。本设计改两份仓库里的文档：`C:\Study\skill-up\skills\skill-upper\references\run-discipline.md`、`skills\skill-upper\SKILL.md`，以及 `plugin/skills/test-case-design/` 下讲跑测的文档。

## 意图

实际跑测时，每修一条失败的 TC 就重跑全量，已经通过的 TC 跟着陪跑，浪费 token 和时间。`skill-up run` 已经支持 `--include-case-name`（按用例 `id` 用 Go `path.Match` 匹配的 glob，可重复），缺的是把「调试跑」和「正式验收跑」分开的规则：调试只跑失败或改动的用例，产物放在单独的 `-debug` 目录；正式验收仍全量跑三遍，失败修完开新时间戳批次。规则要落在跑测纪律的源头，再同步到 `/skill-upper` 与 `test-case-design` 的文档，让以后生成的实施方案也带上这套做法。

## 目标与不做的事

**目标**

1. `run-discipline.md` 新增 `## Debugging runs` 一节，写清调试跑的命令、用例选择、输出目录、与验收的关系；原来的 `## Running` 改名 `## Acceptance runs`，补上「正式验收失败后新开时间戳目录、不混入调试跑」的规则；「Reading results and handling them」里「改完重跑三遍」改为「改完开新验收批次跑三遍」。
2. `skill-upper/SKILL.md` 第 6 步同步说明：开头一句把调试跑与验收跑并列写进跑测纪律的提示，表后补一段讲调试跑怎么选用例、输出放哪、不计入验收，以及正式验收失败后新开批次。
3. `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 第四节补调试跑与验收跑的区分和调试命令示例；`references/文档模板.md` 第十节补 `说明` 块要写的「调试跑与验收跑怎么分」条目、`报告落在哪` 的调试目录与目录树示例；`references/文档示例.md` 第七节同步示例；`references/实施方案规格说明.md` 入口一第 13 行把第四节的新内容写进路线句。
4. 交付前把 shared-skills 版本号从 `1.45.2` 抬到 `1.45.3`（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致）。
5. 验收口径第 1–5 条能跑通。

**不做的事**

- 不改 `skill-up` 代码与 CLI，不新增命令行开关，不做自动读 `result.json` 拼参数的脚本。
- 不放宽正式验收的三遍规则；不把调试跑结果混进正式批次，也不拿它代替验收。
- 不改 `evals/coding-workflow-rules/` 下的任何文件（含现成 `Implementation Specification.md`、用例配置与已有 `runs/` 产物）。
- 不改 `~/.claude/skills/skill-upper/` 已安装副本。
- 不改 `test-case-design` 六份通用稿的栏目、格式与用词规矩；不改 `check_docs.py`、`check_landing.py` 与测试代码。
- 不改 `plugin/skills/coding-workflow/`，不改 `skill-upper` 的其他参考文件。

## 方案取舍

- **采用：以 `run-discipline.md` 为唯一规则处，其他文档指过去。** 它是 `/skill-upper` 每轮跑测前要读的文件；`SKILL.md` 第 6 步原本就让人「Read it before the first run」，`test-case-design` 的模板与方案说明原本也把跑法指向它。这样规则不会在两处维护出不同说法。
- **采用：调试跑与正式验收跑分目录，调试跑不加任何新开关。** 现有能力够用：`--include-case-name` 选失败用例，`--iteration 0` 一次跑一遍，`--output-dir` 换到 `runs/<yyyy-MM-dd-HHmm>-debug/`；同目录下 `--iteration 0` 会接着追加 `iteration-N`，所以分目录是必须的。正式验收失败后新开时间戳目录，使每个正式批次目录只对应一份最终版本的连续三遍。
- **采用：`test-case-design` 第 7 份文档写「调试跑与验收跑怎么分」。** 它的模板、示例、方案说明都提到跑测命令，读者多按第七份落成；`方案说明.md` 第四节已经写 `TMP`、`TEMP`，把调试与验收的区分放同一节，再让 `文档模板.md` 第十节的 `说明` 条目要求第七份写出来。这样按第七份落成的方案也会让读文档的人知道修单条时先用 `--include-case-name`，正式验收再全量三遍。
- **不采用：在 `run-discipline.md` 里给调试跑再开一条「只看失败用例名自动重跑」的命令。** 需要新代码，超出本次范围；先在文档里写清怎么从 `result.json` 的 `case_id` 取用例 `id`、怎么传 `--include-case-name`，实际用下来仍麻烦再另开需求。
- **不采用：把调试跑结果写进正式批次目录。** 会占用 `iteration-N`，正式的三遍和旧版本的调试结果混在一起，分不清哪三遍属于哪个版本；用户已确认分开目录。
- **不采用：把调试跑写成「三遍里的前几遍」。** 三遍是正式验收对最终版本的完整检查；调试跑只是修法确认，不计入通过判断。

## 改动一：`C:\Study\skill-up\skills\skill-upper\references\run-discipline.md`

文件是英文，新增与修改的文字用英文，格式与现有条目一致。

### 1. 在 `## Configuring for the run` 与 `## Running` 之间新增 `## Debugging runs`

```markdown
## Debugging runs

**While fixing a failing case or changing the skill under test, do not rerun the
whole batch.** Run only the failed or changed cases as a debugging run:

```
skill-up run <path to eval.yaml> --include-case-name <case-id> --iteration 0 --output-dir evals/<skill>/runs/<yyyy-MM-dd-HHmm>-debug
```

- **Select cases by `id`.** A failed case's `case_id` in the latest
  `result.json` is the case's `id` in its YAML file. `--include-case-name` takes
  a Go `path.Match` glob and can be repeated: pass one flag per failed or changed
  case, or a pattern that covers them. `--dry-run` lists the selected cases
  before an agent starts.
- **Keep debugging runs out of the acceptance batch.** Give them their own
  `-debug` output directory. They are not part of a batch and do not count
  toward the three passes.
- **Run only the failed or changed cases first, whichever side changed.** This
  holds whether the fix changes a case's criteria or configuration, or the skill
  under test. If a change plainly affects every case, going straight to an
  acceptance batch is allowed; the acceptance runs are what recheck the full set.
- **Debugging runs do not pass or fail a batch.** Any `status` other than
  `PASS` in a debugging run is not a pass; keep fixing and rerun the relevant
  cases. `--iteration 0` appends `iteration-N/` inside the `-debug` directory as
  usual.
```

### 2. 原 `## Running` 改为 `## Acceptance runs`，补两条规则

- 标题改为 `## Acceptance runs`；开头句补「the three passes of one batch」：

  ```markdown
  **One pass at a time**, each with `--iteration 0` and the same `--output-dir`
  across the three passes of one batch:
  ```

- 在「Look at the result before starting the next pass」之后加一条：

  ```markdown
  - **A failed acceptance batch stays as it is.** After fixing a case or the
    skill, start a new acceptance batch in a new timestamp directory and run
    three fresh passes from the first. Do not append the rerun to the failed
    batch directory, and do not mix debugging runs into it.
  ```

- `## Reading results and handling them` 的末条「One failed pass means...」改为：

  ```markdown
  - **One failed pass means the batch has not passed.** Record which case, which
    pass, which criterion. Whether to change the criterion or the skill is a
    separate decision for the user; after they decide, fix and start a new
    acceptance batch with three fresh passes.
  ```

其余条目不变。

## 改动二：`C:\Study\skill-up\skills\skill-upper\SKILL.md` 第 6 步

在 `### Step 6: Run the evaluation` 内改两处，其余不动：

1. 原第一句：

   ```markdown
   This project's run discipline — three passes, one at a time, and what counts as passing — is in `references/run-discipline.md`. Read it before the first run.
   ```

   改为：

   ```markdown
   This project's run discipline — debugging runs for failed or changed cases, and the three full acceptance passes with what counts as passing — is in `references/run-discipline.md`. Read it before the first run.
   ```

2. 在命令表（`Verbose` 那一行）之后、`Exit `0`` 之前加一段：

   ```markdown
   While fixing a failing case or changing the skill under test, run only the failed or changed cases as a debugging run: `--include-case-name <case-id>` (repeatable; matches the case's `id`) with output under a separate `runs/<yyyy-MM-dd-HHmm>-debug/` directory. Debugging runs do not count toward acceptance. Acceptance still runs the full selected suite three times, one pass at a time, in a fresh `runs/<yyyy-MM-dd-HHmm>/` directory; after a failed acceptance pass, fix and start a new timestamp directory for three fresh passes. See `references/run-discipline.md` for the commands and rules.
   ```

表里的 `Subset` 行保留；它只说 `--include-case-name "basic-*"`，调试跑的分目录与验收关系由上面这段指向 `run-discipline.md`。

## 改动三：`plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 第四节

在第四节现有命令块之后补一段（放在「不想每次命令前都带这两个变量……」之前或之后均可，实施时按段意放；建议放在第一个命令块之后）：

```markdown
跑测分两种：调试跑与正式验收跑，细则见 `/skill-upper` 的 `references/run-discipline.md`。

- **调试跑**：修一条或几条 TC，或改被测技能后，先用 `--include-case-name <失败用例 id>` 只跑失败或改动的用例，输出目录用 `<eval 根>/runs/<yyyy-MM-dd-HHmm>-debug`。失败用例 id 从最近 `result.json` 的 `case_id` 取，可重复传多个 `--include-case-name`；调试跑结果不计入验收。改动明显会影响全部用例时，可直接进正式验收。
- **正式验收跑**：在 `runs/<yyyy-MM-dd-HHmm>/` 里用 `--iteration 0` 一遍一遍全量跑三遍；任一遍有非 `PASS`（含 `ERROR`）就停下，修完后新开时间戳目录重跑三遍，原失败批次保留。调试跑与验收跑的输出目录不能共用，同一目录下 `--iteration 0` 会接着追加 `iteration-N`。

调试跑的命令行（`TMP`、`TEMP` 同上）：

```bash
TMP='<干净目录>' TEMP='<干净目录>' \
  skill-up run <eval.yaml 的路径> --include-case-name <失败用例 id> \
    --iteration 0 --output-dir <eval 根>/runs/<yyyy-MM-dd-HHmm>-debug
```
```

不提配置字段，不改变这一节关于 `TMP`、`TEMP` 的结论。

## 改动四：`plugin/skills/test-case-design/references/文档模板.md` 第十节

1. 在「**说明**——散文写清这套方案怎么落地：」的条目列表里，在「这一批能不能并发」之后加一条：

   ```markdown
   - **调试跑与验收跑怎么分**：调试期只跑失败或改动的用例，用 `--include-case-name <失败用例 id>`，输出另放 `runs/<yyyy-MM-dd-HHmm>-debug/`，不计入验收；正式验收仍在 `runs/<yyyy-MM-dd-HHmm>/` 全量跑三遍，任一遍不是 `PASS`（含 `ERROR`）就停下，修完新开时间戳目录从第一遍重跑三遍；两种输出目录不能共用。跑法见 `/skill-upper` 技能里的跑测纪律
   ```

2. 把 `**报告落在哪**` 那一句改为：

   ```markdown
   **报告落在哪**：`runs/<yyyy-MM-dd-HHmm>`（一批一个时间戳；调试跑另放 `runs/<yyyy-MM-dd-HHmm>-debug`，不计入验收），`runs/` 不进 git；跑法与 `--output-dir` 怎么传见 `/skill-upper` 技能里的跑测纪律。
   ```

3. 在「落到盘上哪个路径」的 `runs/` 目录树里补一行调试目录示例，放在正式批次之前：

   ```text
   │   ├── 2026-09-30-1410-debug/ 调试跑（只跑失败或改动的用例，不计入验收）
   │   │   └── iteration-1/
   ```

目录树其余行、第四节到第九节、六份通用稿的用词规矩都不动。

## 改动五：`plugin/skills/test-case-design/references/文档示例.md` 第七节

1. 在 `#### 1.2 说明` 的第 7 条（`**7. 跑不了原样的那几条**`）之后、`**报告落在哪**` 之前加一条示例：

   ```markdown
   **8. 调试跑与验收跑怎么分**

   修单条 TC 时，用 `--include-case-name <失败用例 id>` 只跑失败或改动的用例，输出放 `runs/<yyyy-MM-dd-HHmm>-debug/`，不计入验收；正式验收在 `runs/<yyyy-MM-dd-HHmm>/` 里全量跑三遍，任一遍不是 `PASS`（含 `ERROR`）就停下，修完新开时间戳目录重跑三遍；两种输出目录不能共用。
   ```

2. 示例里的 `**报告落在哪**` 改为与模板一致：

   ```markdown
   **报告落在哪**：`runs/<yyyy-MM-dd-HHmm>`（一批一个时间戳；调试跑另放 `runs/<yyyy-MM-dd-HHmm>-debug`，不计入验收），`runs/` 不进 git；跑法与 `--output-dir` 怎么传见 `/skill-upper` 技能里的跑测纪律。
   ```

## 改动六：`plugin/skills/test-case-design/references/实施方案规格说明.md` 入口一

第 13 行的路线句里，`方案说明第四节写跑测命令怎么带 `TMP`、`TEMP`（运行目录放到用户主目录和仓库之外）` 之后补上 `以及调试跑与正式验收跑的区分（`--include-case-name`、`-debug` 输出目录、失败后新开批次）`，其余文字不动。

## 改动七：版本号

`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处的 `version` 从 `1.45.2` 改为 `1.45.3`，保持两处一致。`skill-up` 仓库没有本次要改的版本声明文件。

## 验证

1. **规则与路线检查**（验收口径第 1、2 条）：
   - `C:\Study\skill-up\skills\skill-upper\references\run-discipline.md` 有 `## Debugging runs` 与 `## Acceptance runs`，有 `--include-case-name`、`-debug`、新时间戳批次、三遍规则；`skill-upper/SKILL.md` 第 6 步有调试跑说明。
   - `test-case-design` 的 `方案说明.md` 第四节、`文档模板.md` 第十节、`文档示例.md` 第七节、`实施方案规格说明.md` 入口一都能找到 `--include-case-name`、`-debug` 与正式三遍；`文档模板.md` 第一至九节没有新增禁用词或 skill-up 落成做法。
2. **既有测试**（验收口径第 4 条）：
   - `python -I -X utf8 tests/test-case-design/test_check_docs.py` 全部通过。
   - `python -I -X utf8 tests/test-case-design/test_example.py` 全部通过（它会检查范本、模板、禁用词与 `runs/`）。
   - `bash checks/verify.sh` 不因本次改动新增失败；若出现与本次无关的外部失败（如 `evals/coding-workflow-rules/eval.local.yaml` 的 `skill-up validate`），如实记录并与本次改动区分。
   - `bash checks/verify.d/70-version-consistency.sh` 通过（两处版本号一致）。
3. **范围与事实检查**（验收口径第 3 条）：
   - `git -C C:/Study/shared-skills diff --name-only` 只出现 `plugin/skills/test-case-design/` 下文档、两份版本文件与 `.scratch/eval-debug-subset-runs/` 下的本批设计文档；没有 `evals/` 下的改动。
   - `git -C C:/Study/skill-up diff --name-only` 只出现 `skills/skill-upper/references/run-discipline.md`、`skills/skill-upper/SKILL.md`；没有代码、CLI 或已安装副本的改动。
   - 文档引用的用例选择规则与 `internal/cli/run.go` 的 `filterCases` 一致：按 `case_id`（即用例 `id`）用 Go `path.Match` 匹配。

## 验收口径的承接

- 第 1、2 条由验证第 1 条与改动一至六承接；第 3 条由验证第 3 条与「不做的事」承接；第 4 条由验证第 2 条承接；第 5 条由需求文档状态与后续流程承接。

## 详细层判据逐条

| 判据 | 回答 |
|:---|:---|
| 1 设计范围 | 本次设计的是两个源仓库的 Markdown 文档：`run-discipline.md`、`skill-upper/SKILL.md`、`test-case-design` 的 `方案说明.md`、`文档模板.md`、`文档示例.md`、`实施方案规格说明.md` 与两处版本号。两份全局设计本层不适用。 |
| 2 上层约束的承接 | 两份全局设计都为本层不适用，没有相关的模块边界、依赖方向、数据流或部署约束。本设计不改模块边界。 |
| 3 公开接口清单 | 不涉及代码接口；文档公开的入口仍是 `run-discipline.md` 的跑法说明与 `/skill-upper` 第 6 步、`test-case-design` 第七份模板；没有新增命令或字段。 |
| 4 输入输出契约 | 不涉及代码接口，不新增或改变产出文档栏目与格式；新增文字是规则、示例与路由句。 |
| 5 错误表达 | 不涉及：没有代码；文档里的失败与 ERROR 口径沿用现有跑测纪律。 |
| 6 并发安全 | 不涉及：没有共享可变状态。 |
| 7 接口宽度 | 不适用：没有代码。 |
| 8 数据结构 | 不适用：没有代码、结构、编码解码或存盘结构；`result.json` 的 `case_id` 只是被引用的既有字段。 |
| 9 状态与转换 | 无状态；文档规则不是状态机。 |
| 10 算法与判断顺序 | 不适用：没有处理入口；文档里只规定操作顺序（调试先跑失败用例，验收再全量三遍）。 |
| 11 错误处理 | 不适用：没有代码；调试跑非 PASS 不通过、正式验收非 PASS 停下并新开批次，属于文档规则，沿用既有流程。 |
| 12 模块内部抽象 | 不适用：没有代码内部抽象。 |
| 13 非功能约束的详细层应对 | `nonfunctional-requirements.md` 写明本需求不涉及非功能约束，本层没有要满足的条目。 |
| 14 只写意图，模式写代价 | 没有新增模式名或设计手法名；方案取舍里写清了分目录与复用现有开关的意图与替代做法。 |
| 15 层级分界 | 不改模块边界与依赖方向；不补需求；不写语言规则；不写函数体与测试代码；不改上层设计。 |

## 留给实施者的

- 文件语言：`skill-up` 的两份文档是英文，新增文字用英文并沿用现有 Markdown 格式；`test-case-design` 的文档是中文。
- 行号以实施时为准，改前先读对应段落。
- `evals/` 下的文件一个都不动；`~/.claude/skills/skill-upper/` 已安装副本不动。
- 版本号两处一起改，改完跑 `checks/verify.d/70-version-consistency.sh`。
- 提交与否由用户决定；提交信息不加 AI 署名。
