# 需求：修单条 TC 时不再全量陪跑

Status: ready

## 范围内

### 调试跑与验收跑分开

1. `C:\Study\skill-up\skills\skill-upper\references\run-discipline.md` 补上「调试跑」的做法：
   - 修一条或几条失败的 TC，或改被测技能后，先用 `skill-up run <eval.yaml> --include-case-name <失败用例 id> --iteration 0 --output-dir <eval 根>/runs/<yyyy-MM-dd-HHmm>-debug` 只跑失败或改动的用例。失败用例 id 从最近的 `result.json` 的 `case_id` 取；一次有多条时用多个 `--include-case-name` 或合适的 glob 一起指定。
   - 无论改的是用例判据、配置还是被测技能，调试期都先只跑失败用例确认修法；改动明显会影响到全部用例时，也可以直接进正式全量。
   - 调试跑的输出单独放 `runs/<yyyy-MM-dd-HHmm>-debug/`，不与正式批次共用输出目录；调试跑结果不计入正式验收。
2. 正式验收的跑法保持原样：在 `runs/<yyyy-MM-dd-HHmm>/` 里逐遍用 `--iteration 0` 全量跑三遍（`iteration-1` 到 `iteration-3`），每遍读完 `result.json` 再决定跑不跑下一遍；任一条不是 `PASS`（含 `ERROR`）就停止。修完重新跑三遍时开一个新的时间戳目录，保留原失败批次；每个正式批次目录只对应一份最终版本的连续三遍。
3. `C:\Study\skill-up\skills\skill-upper\SKILL.md` 第 6 步，与 `plugin/skills/test-case-design/` 里讲跑测命令的文档，同步这组区分：调试用 `--include-case-name` 跑子集到 `-debug` 目录，正式验收全量三遍且失败修完新开批次；生成的实施方案规格说明也带上这套做法。具体改哪些文件与节，在设计阶段定。
4. 不改变三遍规则，也不改变技能边界：`test-case-design` 只出设计文档，落成与跑测仍归 `/skill-upper`。

## 范围外

- `evals/coding-workflow-rules/` 下的任何文件，包括现成的 `Implementation Specification.md`、评测用例配置与已有的 `runs/` 产物。
- 改 `skill-up` 代码与 CLI，新增命令行开关，或做自动读取 `result.json` 拼参数的脚本。
- `~/.claude/skills/skill-upper/` 已安装副本。
- 放宽「正式验收全量跑三遍」的规则（例如只跑一遍、只补跑失败用例、按抽样判通过）。
- 修改其他技能或流程文档。
- 提交与否由用户决定；提交信息不加 AI 署名。

## 触发条件

- 跑测一批用例后出现任何非 `PASS`（失败或错误），在修该 TC 或改被测技能期间：进入调试跑，只跑失败或用例变更涉及的用例。
- 准备判断一批评测是否通过时：进入正式验收跑法，全量跑三遍。
- 阅读或生成实施方案规格说明、跑测命令文档时：读到调试跑与验收跑的区分。

## 输入边界

- 用例 id：`eval.yaml` 指向的用例文件里的 `id` 字段，与 `result.json` 的 `case_id` 同名（如 `tp01-01-TC-1-enter_design_when_both_ready`）；`--include-case-name` 按 Go `path.Match` 的 glob 规则匹配 id，可重复指定。
- 调试跑输出目录：`runs/<yyyy-MM-dd-HHmm>-debug/`，与正式批次同放在 eval 根下，不进 git。
- 正式验收批次目录：`runs/<yyyy-MM-dd-HHmm>/`，每次重新验收开新的时间戳；同一批的三遍共用一个目录。
- 调试跑可以一次指定多条失败或改动用例；正式验收每次都是选中的 eval 配置里的全部用例。

## 正常结果

- 调试跑只执行 `--include-case-name` 选中的用例，输出落到 `-debug` 目录，不占用正式批次的 `iteration-N`；失败用例通过后进入正式全量三遍验收。
- 正式验收在独立批次目录按顺序产出 `iteration-1` 到 `iteration-3`，每遍全量执行；每遍全部用例 `PASS` 且每条判据成立，这一批才算通过。
- 读跑测纪律和 `test-case-design` 文档的人或代理能找到调试跑与验收跑的区分与命令示例；生成的实施方案规格说明带上同样规则，不再默认每次修复都全量跑。

## 异常结果

- 调试跑选中的用例未通过或 `ERROR`：按现有跑测纪律查原因、继续修 TC 或被测技能，之后仍只跑相关用例；调试跑结果不计入正式验收，也不能当作通过。
- 正式验收任一遍有一条非 `PASS`（含 `ERROR`）：立刻停止，不跑下一遍；修完后从第一遍起，在新时间戳的正式批次目录里跑全量三遍，原失败批次保留不动。
- 文档中仍出现与上述规则冲突的旧说法（比如修一条就全量重跑、调试输出写进正式批次目录）：按未完成处理。
- 对范围外的文件做改动，或放宽三遍规则：不算本次需求的完成。

## 验收口径

1. 两个仓库的规则文档都写清了调试跑与验收跑两套做法，命令示例包含 `--include-case-name`、`--iteration 0`、`-debug` 目录与正式批次目录；`SKILL.md` 第 6 步和 `test-case-design` 讲跑测的地方都能引到，生成实施方案规格说明的模板或说明也带上这些规则。
2. 文档中的说法与已核事实一致：`--include-case-name` 匹配用例 `id`；同目录 `--iteration 0` 会追加；调试跑与正式批次分目录；正式验收失败修完开新批次。
3. 三遍规则保持不变；`skill-up` 代码与 CLI 无改动；`evals/coding-workflow-rules/` 下的现成文件与已安装副本无改动。
4. 仓库现有检查不因本次改动新增失败（具体校验命令在设计、计划里定）。
5. 两份需求文档经用户核对后把 `Status` 改为 `ready`，再进入 `plan.md` 与设计阶段。
