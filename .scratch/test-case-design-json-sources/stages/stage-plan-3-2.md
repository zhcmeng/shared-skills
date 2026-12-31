# 实施子阶段 3-2 实施计划：文档示例与流程文档

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `plugin/skills/test-case-design/references/文档示例.md` 改写成六个 JSON 文件的新格式完整示例，把 `plugin/skills/test-case-design/references/流程.md` 的旧「栏／表／对应表／覆盖率自检表」说法与口径改成 JSON 键名与 3-1 定稿的字段口径。

**Architecture:** 文档示例：以原型基线六份 JSON（ATM 取款）为底本，按 3-1 定稿的 `文档模板.md` 改写为六个完整 JSON 文件，文内按文件分六节，每节一个 `json` 代码块加「注：」；示例是一套完整自洽的产出（45 条 TCOV、44 条 TC、2 条 TP、1 条 DATA、3 条 ENV、9 条 DEC）。流程：保留 TD1～TD4 条文结构，改术语与对应关系，完整示例改成新格式 JSON 片段并落实 1 类 1 TCOV。

**Tech Stack:** Markdown 文档；Python 3 标准库只用于执行时的文本与 JSON 自查命令，不新增入库脚本。

**Spec:** `C:/Study/shared-skills/.scratch/test-case-design-json-sources/stages/stage-design-3-2.md`

**执行前必读的定稿与位置（沿设计的引用链收集）：**

- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/requirements.md` 的 `范围内` 节：`产出本体`、`格式基线`、`通用特征`、`字段白名单`、`档位与值域`、`strategy 与 model_variant_of`、`risk_level`、`覆盖率 100%`、`判定表`（两条）、`状态转移`、`等价类`、`场景与分类树`、`组合`、`边界值`、`规程与 pre_tp_refs`、`规程与 stop_and_teardown`、`executor`、`数据需求`、`DEC`、`编号自管`、`待办清单与终检` 各行；`输入与取值范围` 节：`编号取值`、`枚举与值域`、`数值与规模边界`、`词表与规则常量`；`改动项与改动边界` 节：`references/文档示例.md` 行、`references/流程.md` 行；`怎么算做完` 节：`字段与格式落实` 行。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节与 `维度` 表（整份不适用）。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束` 节、`模块清单与职责` 节 `参考文档` 行、`依赖方向` 节 `参考文档` 行、`架构原则与跨阶段约束` 节。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）。
- `C:/Study/shared-skills/.scratch/test-case-design-json-sources/context/prototype-json-formats.md` 的「1. 测试模型规格说明（Test Model Specification）」「2. 测试用例规格说明（Test Case Specification，含 TCOV、TC、对应表）」「3. 测试规程规格说明（Test Procedure Specification，TP）」「4. 测试数据需求（Test Data Requirements，DATA）」「5. 测试环境需求（Test Environment Requirements，ENV）」「6. 决策依据（Decision Basis，DEC）」各节（只作基线字段名与结构来源；顶部阅读索引与 `requirements.md`、`文档模板.md` 冲突处以 `requirements.md`、`文档模板.md` 为准）。
- `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档模板.md` 的 `一、通用信息` 至 `九、决策依据（Decision Basis.json）` 各节（3-1 已批准定稿的字段 schema、填写口径与最小骨架；示例与流程的键名全部以它为准）。
- 现行待改文件：`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md`、`C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md`。
- 内容底本（临时文件，不入库）：`C:/Study/shared-skills/.tmp/tcd-3-2/baseline/{model,case,proc,data,env,dec}.json`（从原型页面六份 JSON `<pre>` 块抽出的基线六份 JSON）；若不在，按 `.scratch/test-case-design-json-sources/map.md` 的 `防上下文污染规则（用户明确要求）` 小节从原型页面只抽出六份 `<pre>` 块，只取六份 JSON，不读页面其它内容。

## Global Constraints

- 只改两个文件：`C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md`、`C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md`。不改 `文档模板.md`、`覆盖率与完成准则.md`、`技术选型与组合.md`、`技术/*.md`、`SKILL.md`、`review-criteria.md`、`异常处理.md`、`scripts/`、`numbering.json`、`README.md`、版本号文件；不新建入库文件。
- 内容依据：`stage-design-3-2.md` 为设计；字段名、类型、必填、枚举、白名单、顶层键以 `requirements.md` 与 `文档模板.md` 为准；`context/prototype-json-formats.md` 顶部阅读索引里的旧口径（`excluded_reason`、`status`、`batches`、`stop_condition`、`tp_refs`、`infeasible` 布尔、TCOV/TC/TP 与无档位四门模型上的 `risk_level` 等）一律不作数。
- 语言判据来源：本阶段补充技能清单里没有编码规范类技能，不指定外部语言判据来源。
- 补充技能：`mattpocock-skills:writing-for-agents`（阶段补充技能清单已确认）——写正文与注时参照它（平白、单一事实源、指向具体字段）。
- 文字规则：正文中文；键名、枚举、路径、命令原样保留（代码字面量放反引号内）；全文（含代码块）不得出现码点大于 U+FFFF 的字符与 U+FE0F；不使用 emoji。示例 JSON 的字符串值不出现具体环境名（`WSL2`、`Docker`、`本机 Windows`）与泄漏词（`references/`、`GB/T`、`TD1`～`TD4`）。
- 示例 JSON 的键集、类型、枚举、引用与结构约束按 `文档模板.md` 第三至第七节与第九节；示例是一套完整、自洽、非节选的产出，六份合起来满足覆盖率两层 100%、无孤儿 TC、编号引用不悬空。
- 文档示例全文不出现废止键名与旧表样：`status`、`batches`、`stop_condition`、`tp_refs`（不带 `pre_` 前缀的键）、`excluded_reason`、`infeasible`（不带 `_reason` 的布尔键）、「覆盖率自检」「各批落到哪」「numbering-manager」「numbering.project.json」、按 `DATA-`/`ENV-` 前缀认编号与宽表找用例两条旧注；`risk_level` 只出现在 `Test Model Specification.json` 的 TM-1、TM-3、TM-5 三个模型上。
- 流程全文不出现旧说法：`栏`、`各栏`、`对应表`、`覆盖率自检表`、`各批落到哪`、`按落点分批`、`优先级`、`风险优先级`、`优先顺序`、`改动文件`、`numbering-manager`、`numbering.py`、`numbering.project.json`、`batches`、`stop_condition`、`excluded_reason`、`status`（`status` 字段）、`tp_refs`（不带 `pre_` 前缀的键）、`infeasible`（不带 `_reason` 的布尔键）；`pre_tp_refs`、`stop_and_teardown`、`infeasible_reason` 是合法键，不受此限。
- 命令路径写全（`C:/Study/shared-skills/...` 绝对路径）；git 用 `git -C C:/Study/shared-skills`。
- 提交：每个任务一次本地普通提交，`git add` 只加本任务改的文件，中文提交信息，不 `--amend`、不 `push`、不加 `Co-Authored-By` 等署名、不加 `--no-verify`；既有未跟踪目录（`.scratch/test-design-redesign/`、`.scratch/nonfunctional-requirements-items/`）不 `git add`。
- 无需求缺口；发现设计或需求缺口时停下报告，不自行补写。

## Review Focus

- 示例 JSON 的键集/枚举/白名单与 `文档模板.md` 不一致（漏新键、多写废止键、`risk_level` 落到 TCOV/TC/TP 或无档位模型）：任务 1～3 各自查，任务 6 全文再查。
- 跨文件编号引用悬空、`coverage_map` 与 `coverage_items` 不对应、各模型可行 TCOV 键集不等于期望全集 `E`、TC 有孤儿：任务 2、3 自查，任务 6 全文核。
- `assertion_layer` 与规程 `executor` 配对错、`pre_tc_refs`/`pre_tp_refs` 与执行顺序冲突：任务 2、3、6 核。
- 流程残留旧说法（栏／对应表／优先级／各批落到哪／numbering-*）或 TD2 仍合并多个等价类、完整示例仍写 TCOV 风险等级：任务 4、5、6 核。
- 非 BMP/U+FE0F、具体环境名或泄漏词进入示例 JSON：每个任务各自查，任务 6 再扫。

---

### Task 1: 文档示例头部、决策依据与测试模型规格说明

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: 设计 `stage-design-3-2.md` 第 1、2.1、2.6、2.7 节；`文档模板.md` 第三、九节；基线 `C:/Study/shared-skills/.tmp/tcd-3-2/baseline/model.json`、`dec.json`。
- Produces: `文档示例.md` 的头部（`# 文档示例`）、`## 一、决策依据（Decision Basis.json）`（一个 `json` 代码块，`Decision Basis.json` 全文）、`## 二、测试模型规格说明（Test Model Specification.json）`（一个 `json` 代码块，`Test Model Specification.json` 全文）与各节「注：」段。后续任务在文件末尾追加其余四节。

- [ ] **Step 1: 把 `文档示例.md` 整个文件改写为头部 + 决策依据 + 测试模型规格说明**

  按设计第 1、2.1、2.6、2.7 节写。要求：

  - 头部五段（设计第 1 节）：本文把六个 JSON 文件的填写示例收在一起；六节按文件写成的先后排（决策依据、测试模型、测试用例、测试规程、数据需求、环境需求）；六节是同一个项目（ATM 取款、ATM 模拟器）的一套完整产出、不是节选（编号引用指得到定义处、覆盖项按所选档位全部取全、每条用例至少被一条规程排到），编号按文档模板第二节、六个文件名照文档模板开头的文件名表；除决策依据外每条条目有 `english_name`；凡以「注：」起头的行是本文说明、不是 JSON 内容。
  - `## 一、决策依据（Decision Basis.json）`：一两句导语 + `json` 代码块（`Decision Basis.json` 全文，顶层 `user_decisions`、`model_decisions`）+ 「注：」段。JSON 按设计 2.6 写 9 条、每条 6 键 `{id, step, decision, alternatives, rationale, source}`：
    - `user_decisions` 只 1 条：`DEC-1`，`step` `第 0 步`，`decision` 主题「本期只测取款主流程与限额（转账、改密不在本期）」，`source` `用户给的`。
    - `model_decisions` 8 条 `DEC-2`～`DEC-9`，按下表主题、步号与 `source` 写（文字自行写全：`alternatives` 写其他做法各自为什么不取，不得是 `无`/`没有`/`无其他`/`N/A`/`-`，不得与 `decision` 相同；`rationale` 写事实依据）：

      | id | step | decision 主题 | source |
      |:---|:---|:---|:---|
      | DEC-2 | 第 2 步 | 会话模型用状态转移，不用纯场景串联 | 从测试项推的 |
      | DEC-3 | 第 3 步 | 判定表不可行规则 R4 只在模型标注，不导出覆盖项 | 技能定的 |
      | DEC-4 | 第 2 步 | 限额上下限写进边界值模型字段，源码出处记入 `model_trace` | 从测试项推的 |
      | DEC-5 | 第 0 步 | 测试运行环境取默认本机（测试规程与 ATM 模拟器都在本机） | 技能定的 |
      | DEC-6 | 第 3 步 | 状态转移模型取 `全转移` 档（风险等级高，有效与无效转换全覆盖） | 从测试项推的 |
      | DEC-7 | 第 3 步 | 分类树模型取 `最小化` 档（风险等级中，每个叶节点一条覆盖项） | 从测试项推的 |
      | DEC-8 | 第 3 步 | 组合模型取 `完全组合` 档（两参数各两取值，四个组合） | 技能定的 |
      | DEC-9 | 第 3 步 | 边界值分析取二值边界（不用三值边界） | 技能定的 |

    - 注（代码块后）按设计 2.7 决策依据节写：这份记过程、其余五份记结论；`user_decisions` 可改、`model_decisions` 只增不改；订正或撤销旧条用新增条目、以 `订正 DEC-<n>：`/`撤销 DEC-<n>：` 起头，旧条一字不改；`alternatives` 写其他做法各自为什么不取；`step` 按生产端规则填。
  - `## 二、测试模型规格说明（Test Model Specification.json）`：一两句导语 + `json` 代码块（`Test Model Specification.json` 全文，顶层 `models`、`model_trace`）+ 「注：」段。以基线 `model.json` 为底本，按设计 2.1 改写成 8 个模型：
    - 公共：每个模型 `strategy` 3 键 `{techniques, note, variant}`；`techniques` 单元素等于该 `model_form` 的技术全称（`状态转移`→`状态转移测试`、`判定表`→`判定表测试`、`分类树`→`分类树方法`、`等价类`→`等价类划分`、`组合`→`组合测试`、`边界值`→`边界值分析`、`场景`→`场景测试`）；`strategy.note` 写清技术、档位与完成准则「所选档位全部可行覆盖项 100%」，不得只是技术名拼接。`model_trace` 照基线三条原样保留（`basis`、`tm_refs`、`note`）。
    - `TM-1` `atm_session_state`：`model_form` `状态转移`，保留 `risk_level` `高`，`strategy.variant` `全转移`；`states` `["待机","已插卡","已验证","处理中"]`；`events` `["插卡","输入密码","超时","确认取款","出钞完成"]`；`transitions` 20 条 7 键 `{id, from, event, guard, to, action, valid}`，按下面清单写（`T1`～`T5` 沿用基线值、`valid: true`；`T6`～`T20` 为无效/空转移，`guard ""`、`to` 等于 `from`、`action "-"`、`valid: false`）：

      | id | from | event | guard | to | action | valid |
      |:---|:---|:---|:---|:---|:---|:---|
      | T1 | 待机 | 插卡 | "" | 已插卡 | 读取卡信息 | true |
      | T2 | 已插卡 | 输入密码 | 卡有效 | 已验证 | 显示菜单 | true |
      | T3 | 已验证 | 超时 | 超过 60 秒未操作 | 待机 | 退卡并提示超时 | true |
      | T4 | 已验证 | 确认取款 | 金额不超过可用余额 | 处理中 | 扣款并吐钞 | true |
      | T5 | 处理中 | 出钞完成 | "" | 待机 | 退卡 | true |
      | T6 | 待机 | 输入密码 | "" | 待机 | - | false |
      | T7 | 待机 | 超时 | "" | 待机 | - | false |
      | T8 | 待机 | 确认取款 | "" | 待机 | - | false |
      | T9 | 待机 | 出钞完成 | "" | 待机 | - | false |
      | T10 | 已插卡 | 插卡 | "" | 已插卡 | - | false |
      | T11 | 已插卡 | 超时 | "" | 已插卡 | - | false |
      | T12 | 已插卡 | 确认取款 | "" | 已插卡 | - | false |
      | T13 | 已插卡 | 出钞完成 | "" | 已插卡 | - | false |
      | T14 | 已验证 | 插卡 | "" | 已验证 | - | false |
      | T15 | 已验证 | 输入密码 | "" | 已验证 | - | false |
      | T16 | 已验证 | 出钞完成 | "" | 已验证 | - | false |
      | T17 | 处理中 | 插卡 | "" | 处理中 | - | false |
      | T18 | 处理中 | 输入密码 | "" | 处理中 | - | false |
      | T19 | 处理中 | 超时 | "" | 处理中 | - | false |
      | T20 | 处理中 | 确认取款 | "" | 处理中 | - | false |

    - `TM-2` `card_and_limit_rules`：`model_form` `判定表`，删去 `risk_level`；`strategy.variant` `""`；`condition_stubs`、`action_stubs`、`rules` 照基线，但 `rules[]` 每条删去 `infeasible` 布尔、只留 5 键 `{id, conditions, actions, infeasible_reason, merged_note}`；R1、R2、R3 的 `infeasible_reason` 为 `""`，R2 的 `merged_note` 非空照基线；R4 的 `infeasible_reason` 非空照基线、`actions` 为 `{"A1": "-", "A2": "-"}`、`merged_note` 为 `""`。
    - `TM-3` `withdraw_input_tree`：`model_form` `分类树`，保留 `risk_level` `中`；`strategy.variant` `最小化`；`tree` 照基线原样。
    - `TM-4` `withdraw_amount_eqclass`：`model_form` `等价类`，删去 `risk_level`；`strategy.variant` `""`；`classes` 照基线（EC-1～EC-3）。
    - `TM-5` `channel_card_combo`：`model_form` `组合`，保留 `risk_level` `中`；`strength` `完全组合`；`strategy.variant` `""`；`parameters`（渠道、卡种各 2 个取值）、`constraints` `[]` 照基线。
    - `TM-6` `amount_boundary_model`：`model_form` `边界值`，删去 `risk_level`；`strategy.variant` `""`；`classes[0]`（R-AMT）加 `param` `"单笔取款金额"`，`min` 100、`max` 50000、`step` 100、`boundaries` B-MIN/B-MAX 照基线。
    - `TM-7` `withdraw_usecase_flow`：`model_form` `场景`，删去 `risk_level`；`strategy.variant` `""`；`actors`、`steps`、`scenarios` 照基线。
    - `TM-8` `daily_limit_boundary`：`model_form` `边界值`，删去 `risk_level`；`strategy.variant` `""`；`classes[0]`（R-DAY）加 `param` `"日累计取款金额"`，`min` 100、`max` 200000、`step` 100、`boundaries` B-DAY-MIN/B-DAY-MAX 照基线。
    - 注（代码块后）按设计 2.7 测试模型节写：`risk_level` 只出现在三门有档位模型的 `models[]` 上；`strategy.variant` 的档位与 `TCOV.variant` 一致；状态转移 `(states × events)` 每格至少一条转换、`valid: false` 是无效/空转移条目、不是不可行、在 `全转移` 档也要导 TCOV 并挂用例；边界值 `classes[].param` 同一物理参数共用。
  - 不出现任何废止 token（见 Global Constraints）；不使用旧表样。

- [ ] **Step 2: 运行自查**

Run:
```bash
python -X utf8 - <<'PY'
import json, re
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md")
t = p.read_text(encoding="utf-8")
blocks = re.findall(r"```json\n(.*?)\n```", t, re.S)
assert len(blocks) == 2, len(blocks)
dec = json.loads(blocks[0]); mod = json.loads(blocks[1])
assert list(dec) == ["user_decisions", "model_decisions"]
all_dec = dec["user_decisions"] + dec["model_decisions"]
assert [d["id"] for d in all_dec] == [f"DEC-{i}" for i in range(1, 10)]
assert all(set(d) == {"id", "step", "decision", "alternatives", "rationale", "source"} for d in all_dec)
assert all(re.fullmatch(r"第 [0-6] 步", d["step"]) for d in all_dec)
assert [d["source"] for d in dec["user_decisions"]] == ["用户给的"]
assert all(d["source"] in ("技能定的", "从测试项推的") for d in dec["model_decisions"])
for d in all_dec:
    assert d["decision"].strip() and d["rationale"].strip()
    assert d["alternatives"].strip() not in {"无", "没有", "无其他", "N/A", "-"}
    assert d["alternatives"].strip() != d["decision"].strip()
assert list(mod) == ["models", "model_trace"]
ms = {m["id"]: m for m in mod["models"]}
assert list(ms) == [f"TM-{i}" for i in range(1, 9)]
assert {k: m["model_form"] for k, m in ms.items()} == {
    "TM-1": "状态转移", "TM-2": "判定表", "TM-3": "分类树", "TM-4": "等价类",
    "TM-5": "组合", "TM-6": "边界值", "TM-7": "场景", "TM-8": "边界值"}
tech = {"状态转移": "状态转移测试", "判定表": "判定表测试", "分类树": "分类树方法",
        "等价类": "等价类划分", "组合": "组合测试", "边界值": "边界值分析", "场景": "场景测试"}
for k, m in ms.items():
    assert set(m["strategy"]) == {"techniques", "note", "variant"}, k
    assert m["strategy"]["techniques"] == [tech[m["model_form"]]], k
    assert m["strategy"]["note"].strip(), k
assert [k for k, m in ms.items() if "risk_level" in m] == ["TM-1", "TM-3", "TM-5"]
assert ms["TM-1"]["strategy"]["variant"] == "全转移"
assert ms["TM-3"]["strategy"]["variant"] == "最小化"
assert ms["TM-5"]["strength"] == "完全组合"
assert all(ms[k]["strategy"]["variant"] == "" for k in ["TM-2", "TM-4", "TM-5", "TM-6", "TM-7", "TM-8"])
m1 = ms["TM-1"]
assert m1["states"] == ["待机", "已插卡", "已验证", "处理中"]
assert m1["events"] == ["插卡", "输入密码", "超时", "确认取款", "出钞完成"]
tr = m1["transitions"]
assert [x["id"] for x in tr] == [f"T{i}" for i in range(1, 21)]
assert all(set(x) == {"id", "from", "event", "guard", "to", "action", "valid"} for x in tr)
assert {(x["from"], x["event"]) for x in tr} == {(s, e) for s in m1["states"] for e in m1["events"]}
assert {x["id"] for x in tr if x["valid"]} == {"T1", "T2", "T3", "T4", "T5"}
assert all(x["valid"] is False and x["to"] == x["from"] and x["action"] == "-" and x["guard"] == "" for x in tr[5:])
m2 = ms["TM-2"]
assert all(set(r) == {"id", "conditions", "actions", "infeasible_reason", "merged_note"} for r in m2["rules"])
assert {r["id"] for r in m2["rules"] if r["infeasible_reason"] == ""} == {"R1", "R2", "R3"}
assert m2["rules"][3]["infeasible_reason"].strip() != ""
assert m2["rules"][1]["merged_note"].strip() != ""
assert ms["TM-3"]["tree"]["id"] == "ROOT"
assert [c["id"] for c in ms["TM-4"]["classes"]] == ["EC-1", "EC-2", "EC-3"]
assert ms["TM-5"]["strength"] == "完全组合" and len(ms["TM-5"]["parameters"]) == 2
for k in ("TM-6", "TM-8"):
    assert ms[k]["boundary_method"] == "二值边界" and len(ms[k]["classes"]) == 1
    assert ms[k]["classes"][0]["param"].strip()
assert [s["id"] for s in ms["TM-7"]["scenarios"]] == ["SC-1", "SC-2"]
refs = set()
for row in mod["model_trace"]:
    assert set(row) == {"basis", "tm_refs", "note"}
    refs.update(row["tm_refs"])
assert refs == set(ms)
names = [m["english_name"] for m in mod["models"]]
assert len(names) == len(set(names)) and all(re.fullmatch(r"[a-z][a-z0-9_]*", n) for n in names)
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
for tok in ["batches", "stop_condition", "excluded_reason", "numbering-manager", "numbering.project.json", "覆盖率自检", "各批落到哪"]:
    assert tok not in t, tok
assert not re.search(r"(?<![A-Za-z_])tp_refs(?![A-Za-z_])", t)
assert not re.search(r"(?<![A-Za-z_])infeasible(?![A-Za-z_])", t)
assert '"status"' not in t
print("task1 ok")
PY
```
Expected: `task1 ok`

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 文档示例改写头部、决策依据与测试模型规格说明" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md
```

---

### Task 2: 文档示例的测试用例规格说明

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: Task 1 写好的头部、一、二节；设计 `stage-design-3-2.md` 第 2.2、2.7 节；`文档模板.md` 第四节；基线 `C:/Study/shared-skills/.tmp/tcd-3-2/baseline/case.json`。
- Produces: 在文件末尾追加 `## 三、测试用例规格说明（Test Case Specification.json）` 一节（一个 `json` 代码块，`Test Case Specification.json` 全文，加「注：」段）。

- [ ] **Step 1: 按设计第 2.2 节写第三节，追加到 `文档示例.md` 末尾**

  要求：

  - 导语一两句 + `json` 代码块 + 「注：」段。JSON 顶层 4 键 `coverage_items`、`cases`、`common_preconditions`、`coverage_map`；`common_preconditions` 用基线一句「ATM 模拟器处于干净初始状态，测试卡账户余额充足。」。
  - `coverage_items` 45 条 `TCOV-1`～`TCOV-45`，每条键集 `{id, english_name, description, technique, variant, trace_refs, infeasible_reason}`，边界值 TCOV（TCOV-36～TCOV-39、TCOV-42～TCOV-45）另加 `target_value`（number），其余 TCOV 不写 `target_value`；不写 `risk_level`。按下列分段写：
    - `TCOV-1`～`TCOV-20`：`technique` `状态转移测试`，`variant` `全转移`，`trace_refs` `[{"tm_ref": "TM-1", "element_ids": ["T1"]}]` … 依次 `T1`～`T20`（一个转换一条）；`description` 按模型写（T1～T5 写「有效转换 T1：待机收到插卡事件转为已插卡并读取卡信息」这类；T6～T20 写「无效转换 T6：待机状态下收到输入密码事件，状态保持待机」这类）；`infeasible_reason` `""`。
    - `TCOV-21`～`TCOV-23`：`判定表测试`，`variant` `""`，`trace_refs` 指 `TM-2` 的 `["R1"]`、`["R2"]`、`["R3"]`，`description` 沿用基线 TCOV-6～TCOV-8 的规则描述；`infeasible_reason` `""`。
    - `TCOV-24`～`TCOV-28`：`分类树方法`，`variant` `最小化`，`trace_refs` 指 `TM-3` 的单个叶 id，依次 `L-AMT-S`、`L-AMT-M`、`L-AMT-L`、`L-CH-SELF`、`L-CH-OTHER`；`description` 写该叶节点（小额（<=1000）、中额（1000-50000）、超限（>50000）、本行 ATM、跨行 ATM）；`infeasible_reason` `""`。
    - `TCOV-29`～`TCOV-31`：`等价类划分`，`variant` `""`，`trace_refs` 指 `TM-4` 的 `["EC-1"]`、`["EC-2"]`、`["EC-3"]`（1 类 1 TCOV）；`infeasible_reason` `""`。
    - `TCOV-32`～`TCOV-35`：`组合测试`，`variant` `完全组合`，`trace_refs` 指 `TM-5` 的 `element_ids`：`["渠道=本行", "卡种=借记卡"]`、`["渠道=本行", "卡种=信用卡"]`、`["渠道=跨行", "卡种=借记卡"]`、`["渠道=跨行", "卡种=信用卡"]`；`infeasible_reason` `""`。
    - `TCOV-36`～`TCOV-39`：`边界值分析`，`variant` `""`，`trace_refs` 指 `TM-6` 的单个边界 id，`target_value` 依次 `0`（`B-MIN`）、`100`（`B-MIN`）、`50000`（`B-MAX`）、`50100`（`B-MAX`）；`TCOV-36` 的 `infeasible_reason` 写非空物理理由（二值下边界外点为 `100 − 100 ＝ 0` 元，ATM 最小出钞面额为 100 元，0 元取款请求构造不出），其余三条 `infeasible_reason` 为 `""`。
    - `TCOV-40`、`TCOV-41`：`场景测试`，`variant` `""`，`trace_refs` 指 `TM-7` 的 `["SC-1"]`、`["SC-2"]`；`infeasible_reason` `""`。
    - `TCOV-42`～`TCOV-45`：`边界值分析`，`variant` `""`，`trace_refs` 指 `TM-8` 的单个边界 id，`target_value` 依次 `0`（`B-DAY-MIN`）、`100`（`B-DAY-MIN`）、`200000`（`B-DAY-MAX`）、`200100`（`B-DAY-MAX`）；四条 `infeasible_reason` 都为 `""`。
    - 所有 `english_name` 匹配 `^[a-z][a-z0-9_]*$`，全示例（含后面任务与模型、规程、数据、环境）唯一；`description` 非空。
  - `cases` 44 条 `TC-1`～`TC-44`，每条 10 键 `{id, english_name, goal, preconditions, input, expected, assertion_layer, data_refs, env_refs, pre_tc_refs}`（不写 `risk_level`）；`data_refs` 均为 `["DATA-1"]`，`env_refs` 均为 `["ENV-1", "ENV-2", "ENV-3"]`。编号对应：`TC-1`～`TC-20` 对应 `TCOV-1`～`TCOV-20`（转换 T1～T20），`TC-21`～`TC-23` 对应 `TCOV-21`～`TCOV-23`（规则 R1～R3），`TC-24`～`TC-28` 对应 `TCOV-24`～`TCOV-28`（分类树叶节点），`TC-29`～`TC-31` 对应 `TCOV-29`～`TCOV-31`（等价类），`TC-32`～`TC-35` 对应 `TCOV-32`～`TCOV-35`（组合），`TC-36`～`TC-38` 对应 `TCOV-37`～`TCOV-39`（边界 100、50000、50100；TCOV-36 不可行不配用例），`TC-39`、`TC-40` 对应 `TCOV-40`、`TCOV-41`（场景 SC-1、SC-2），`TC-41`～`TC-44` 对应 `TCOV-42`～`TCOV-45`（边界 0、100、200000、200100）。
    - `goal`、`preconditions`、`input`、`expected` 按 `文档模板.md` 第四节口径写具体、可判：写清在哪个状态做什么操作、用哪个金额/数据，预期写清状态变成什么、屏幕提示什么、是否出钞或拒绝；不用「输出符合……的业务规则」之类套话。TC-1～TC-5 可按模型动作写（如 TC-1「在待机状态插入 DATA-1 的测试卡」→「ATM 进入已插卡状态，读出卡信息并在屏幕提示输入密码」；TC-2「先执行 TC-1 后，在已插卡状态输入正确密码」→「进入已验证状态，屏幕显示功能菜单」；TC-3「先执行 TC-2 后，在已验证状态等待超过 60 秒不操作」→「退回待机并退卡，屏幕提示超时」；TC-4「先执行 TC-2 后，在已验证状态输入不超过可用余额的取款金额并确认」→「进入处理中状态，扣款并出钞」；TC-5「先执行 TC-4 后，出钞完成」→「退卡并回到待机」）；无效转换 TC-6～TC-20 写「当前状态下做该事件的操作，状态保持原状态、不进入别的状态」；TM-2 写允许出钞/已挂失拒绝/超限额拒绝；TM-3 写各金额档/渠道取款的结果；TM-4 写有效金额取款成功、无效金额被拒；TM-5 写本行/跨行、借记卡/信用卡取款；TM-6 写 100、50000 元出钞成功、50100 元被拒；TM-7 写正常取款主流程与密码错误退卡流程；TM-8 写日累计四个边界点的结果。`preconditions` 与 `pre_tc_refs` 一致（如「先执行 TC-1，ATM 处于已插卡状态」配 `pre_tc_refs` `["TC-1"]`）。
    - `pre_tc_refs` 按下列写：`TC-1` `[]`；`TC-2` `["TC-1"]`；`TC-3` `["TC-2"]`；`TC-4` `["TC-2"]`；`TC-5` `["TC-4"]`；`TC-6`～`TC-9` `[]`；`TC-10`～`TC-13` `["TC-1"]`；`TC-14`～`TC-16` `["TC-2"]`；`TC-17`～`TC-20` `["TC-4"]`；`TC-21`～`TC-38` `["TC-2"]`；`TC-39`、`TC-40` `[]`；`TC-41`～`TC-44` `["TC-2"]`。
    - `assertion_layer`：`TC-24`、`TC-25`、`TC-27`、`TC-28`、`TC-40` 写 `要读执行过程`；其余 39 条写 `落在输出上`。
  - `coverage_map` 45 行，每行 `{tcov, tc_refs}`（不写 `status` 等别的键），`tcov` 依次 `TCOV-1`～`TCOV-45`：`TCOV-1`～`TCOV-35` 的 `tc_refs` 为对应的 `["TC-1"]`～`["TC-35"]`；`TCOV-36` 为 `[]`；`TCOV-37`～`TCOV-39` 为 `["TC-36"]`、`["TC-37"]`、`["TC-38"]`；`TCOV-40`、`TCOV-41` 为 `["TC-39"]`、`["TC-40"]`；`TCOV-42`～`TCOV-45` 为 `["TC-41"]`～`["TC-44"]`。
  - 注（代码块后）按设计 2.7 测试用例节写：`coverage_items` 与 `coverage_map` 一一对应；`coverage_map` 不写状态字段，可行还是不可行看 TCOV 的 `infeasible_reason`，不可行 TCOV 的 `tc_refs` 为 `[]`；边界值 TCOV 带 `target_value`、非边界值 TCOV 不写该键；等价类 1 类 1 TCOV；`assertion_layer` 与规程 `executor` 配对；一条用例被多条规程排到时以 `脚本` 那条为准。

- [ ] **Step 2: 运行自查**

Run:
```bash
python -X utf8 - <<'PY'
import json, re, itertools
from decimal import Decimal
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md")
t = p.read_text(encoding="utf-8")
b = re.findall(r"```json\n(.*?)\n```", t, re.S)
assert len(b) == 3, len(b)
mod = json.loads(b[1]); case = json.loads(b[2])
ms = {m["id"]: m for m in mod["models"]}
assert list(case) == ["coverage_items", "cases", "common_preconditions", "coverage_map"]
cov = case["coverage_items"]; cs = case["cases"]; cmap = case["coverage_map"]
assert [x["id"] for x in cov] == [f"TCOV-{i}" for i in range(1, 46)]
assert [x["id"] for x in cs] == [f"TC-{i}" for i in range(1, 45)]
assert [x["tcov"] for x in cmap] == [x["id"] for x in cov]
covd = {x["id"]: x for x in cov}; tc = {x["id"]: x for x in cs}
assert case["common_preconditions"].strip()
assert {x["id"] for x in cs if x["assertion_layer"] == "要读执行过程"} == {"TC-24", "TC-25", "TC-27", "TC-28", "TC-40"}
assert all(x["assertion_layer"] in ("落在输出上", "要读执行过程") for x in cs)
base_cov = {"id", "english_name", "description", "technique", "variant", "trace_refs", "infeasible_reason"}
for x in cov:
    want = base_cov | ({"target_value"} if x["technique"] == "边界值分析" else set())
    assert set(x) == want, x["id"]
    assert x["description"].strip() and len(x["trace_refs"]) == 1
    assert set(x["trace_refs"][0]) == {"tm_ref", "element_ids"}
for x in cs:
    assert set(x) == {"id", "english_name", "goal", "preconditions", "input", "expected", "assertion_layer", "data_refs", "env_refs", "pre_tc_refs"}, x["id"]
    assert x["goal"].strip() and x["preconditions"].strip() and x["input"].strip() and x["expected"].strip()
    assert x["data_refs"] == ["DATA-1"] and x["env_refs"] == ["ENV-1", "ENV-2", "ENV-3"]
    for r in x["pre_tc_refs"]:
        assert r in tc and int(r.split("-")[1]) < int(x["id"].split("-")[1]), (x["id"], r)
assert "risk_level" not in json.dumps(case, ensure_ascii=False)
assert '"status"' not in b[2]
def ids_of(m, eid):
    if m["model_form"] == "状态转移": return eid in {x["id"] for x in m["transitions"]} or eid in m["states"]
    if m["model_form"] == "判定表": return eid in {x["id"] for x in m["rules"]}
    if m["model_form"] == "分类树":
        st = [m["tree"]]; ids = set()
        while st:
            n = st.pop(); ids.add(n["id"]); st.extend(n["children"])
        return eid in ids
    if m["model_form"] == "等价类": return eid in {x["id"] for x in m["classes"]}
    if m["model_form"] == "组合": return "=" in eid
    if m["model_form"] == "边界值": return eid in {x["id"] for x in m["boundaries"]}
    return eid in {x["id"] for x in m["scenarios"]}
tech = {"状态转移": "状态转移测试", "判定表": "判定表测试", "分类树": "分类树方法", "等价类": "等价类划分", "组合": "组合测试", "边界值": "边界值分析", "场景": "场景测试"}
def variant(m):
    if m["model_form"] == "组合": return m["strength"]
    if m["model_form"] in ("分类树", "状态转移"): return m["strategy"]["variant"]
    return ""
for x in cov:
    m = ms[x["trace_refs"][0]["tm_ref"]]
    assert x["technique"] == tech[m["model_form"]] == m["strategy"]["techniques"][0], x["id"]
    assert x["variant"] == variant(m), x["id"]
    assert all(ids_of(m, e) for e in x["trace_refs"][0]["element_ids"]), x["id"]
infeas = {x["id"] for x in cov if x["infeasible_reason"].strip()}
assert infeas == {"TCOV-36"}, infeas
cm = {x["tcov"]: x["tc_refs"] for x in cmap}
assert all(set(x) == {"tcov", "tc_refs"} for x in cmap)
seen = set()
for k, v in cm.items():
    if k in infeas: assert v == []
    else: assert v and all(r in tc for r in v)
    seen.update(v)
assert seen == set(tc)
def es(ids): return {e for i in ids for e in covd[i]["trace_refs"][0]["element_ids"]}
assert es([f"TCOV-{i}" for i in range(1, 21)]) == {x["id"] for x in ms["TM-1"]["transitions"]}
assert all(covd[f"TCOV-{i}"]["trace_refs"][0]["tm_ref"] == "TM-1" for i in range(1, 21))
assert es([f"TCOV-{i}" for i in range(21, 24)]) == {r["id"] for r in ms["TM-2"]["rules"] if r["infeasible_reason"] == ""}
leaves = set()
def walk(n):
    if not n["children"]: leaves.add(n["id"])
    for c in n["children"]: walk(c)
walk(ms["TM-3"]["tree"])
assert es([f"TCOV-{i}" for i in range(24, 29)]) == leaves
assert all(len(covd[f"TCOV-{i}"]["trace_refs"][0]["element_ids"]) == 1 for i in range(24, 29))
assert es([f"TCOV-{i}" for i in range(29, 32)]) == {c["id"] for c in ms["TM-4"]["classes"]}
m5 = ms["TM-5"]
combos = {tuple(sorted(f"{p['name']}={v}" for p, v in zip(m5["parameters"], vals))) for vals in itertools.product(*[p["values"] for p in m5["parameters"]])}
got = set()
for i in range(32, 36):
    ids = covd[f"TCOV-{i}"]["trace_refs"][0]["element_ids"]
    assert len(ids) == 2
    got.add(tuple(sorted(ids)))
assert got == combos
def bpoints(m):
    D = lambda x: Decimal(str(x))
    cls = {c["id"]: c for c in m["classes"]}
    pts = set()
    for bd in m["boundaries"]:
        c = cls[bd["class_id"]]; mn, mx, st = D(c["min"]), D(c["max"]), D(c["step"])
        ps = ([mn, mn - st] if bd["side"] == "lower" else [mx, mx + st])
        for v in ps: pts.add((c["param"], v))
    return pts
for mid, rng in (("TM-6", range(36, 40)), ("TM-8", range(42, 46))):
    m = ms[mid]; got = set()
    for i in rng:
        x = covd[f"TCOV-{i}"]
        assert isinstance(x["target_value"], (int, float)) and not isinstance(x["target_value"], bool)
        bid = x["trace_refs"][0]["element_ids"][0]
        bd = {y["id"]: y for y in m["boundaries"]}[bid]
        c = {y["id"]: y for y in m["classes"]}[bd["class_id"]]
        got.add((c["param"], Decimal(str(x["target_value"]))))
    assert got == bpoints(m), (mid, got, bpoints(m))
assert es([f"TCOV-{i}" for i in range(40, 42)]) == {s["id"] for s in ms["TM-7"]["scenarios"]}
for i in range(36, 40):
    assert covd[f"TCOV-{i}"]["trace_refs"][0]["tm_ref"] == "TM-6"
for i in range(42, 46):
    assert covd[f"TCOV-{i}"]["trace_refs"][0]["tm_ref"] == "TM-8"
for i in range(24, 29):
    assert covd[f"TCOV-{i}"]["trace_refs"][0]["tm_ref"] == "TM-3"
for i in range(29, 32):
    assert covd[f"TCOV-{i}"]["trace_refs"][0]["tm_ref"] == "TM-4"
for i in range(32, 36):
    assert covd[f"TCOV-{i}"]["trace_refs"][0]["tm_ref"] == "TM-5"
for i in range(40, 42):
    assert covd[f"TCOV-{i}"]["trace_refs"][0]["tm_ref"] == "TM-7"
for i in range(21, 24):
    assert covd[f"TCOV-{i}"]["trace_refs"][0]["tm_ref"] == "TM-2"
names = [m["english_name"] for m in mod["models"]] + [x["english_name"] for x in cov] + [x["english_name"] for x in cs]
assert len(names) == len(set(names)) and all(re.fullmatch(r"[a-z][a-z0-9_]*", n) for n in names)
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
print("task2 ok")
PY
```
Expected: `task2 ok`

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 文档示例改写测试用例规格说明" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md
```

---

### Task 3: 文档示例的测试规程、数据需求与环境需求

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: Task 1、2 写好的头部与一、二、三节；设计 `stage-design-3-2.md` 第 2.3、2.4、2.5、2.7 节；`文档模板.md` 第五、六、七节；基线 `proc.json`、`data.json`、`env.json`。
- Produces: 在文件末尾追加 `## 四、测试规程规格说明（Test Procedure Specification.json）`、`## 五、测试数据需求（Test Data Requirements.json）`、`## 六、测试环境需求（Test Environment Requirements.json）` 三节（各一个 `json` 代码块加「注：」段），构成完整的 `文档示例.md`。

- [ ] **Step 1: 按设计第 2.3～2.5 节写第四、五、六节，追加到 `文档示例.md` 末尾**

  要求：

  - `## 四、测试规程规格说明（Test Procedure Specification.json）`：导语 + `json` 代码块（顶层只有 `procedures`，两条规程 `TP-1`、`TP-2`，每条 12 键 `{id, english_name, goal, executor, change_scope, startup, ordered_tc_refs, relation, stop_and_teardown, env_refs, data_refs, pre_tp_refs}`）+ 注：
    - `TP-1`：`english_name` `run_script_atm_cases`；`executor` `脚本`；`change_scope` `只读`；`ordered_tc_refs` 为 TC-1～TC-23、TC-26、TC-29～TC-39、TC-41～TC-44（按编号顺序，共 39 条）；`relation` 「先于 TP-2 执行。」；`pre_tp_refs` `[]`；`startup` 写 ENV-1、ENV-2、ENV-3 就位、按 DATA-1 备好未挂失的测试卡（账户余额 50000 元）；`stop_and_teardown` 写有序停止与收尾（全部用例跑完后停止；按 DATA-1 把测试卡账户余额恢复为 50000 元、卡状态恢复为未挂失；退出 ATM 模拟器会话，无其他残留）；`env_refs` `["ENV-1", "ENV-2", "ENV-3"]`；`data_refs` `["DATA-1"]`。
    - `TP-2`：`english_name` `run_process_atm_cases`；`executor` `子代理`；`change_scope` `只读`；`ordered_tc_refs` `["TC-24", "TC-25", "TC-27", "TC-28", "TC-40"]`；`relation` 「在 TP-1 之后执行。」；`pre_tp_refs` `["TP-1"]`；`startup` 写先执行 TP-1、ENV-1～ENV-3 就位、按 DATA-1 备好未挂失的测试卡并把模拟器恢复到干净初始状态；`stop_and_teardown` 写有序停止与收尾（全部用例判完后停止；按 DATA-1 恢复测试卡账户余额与卡状态；退出 ATM 模拟器会话，无其他残留）；`env_refs`、`data_refs` 同 TP-1。
    - 两条的 `goal` 一句话写清跑什么；`executor` 只写裸三值之一、不带括号说明；不写 `batches`、`risk_level`、`stop_condition`，前序依赖用 `pre_tp_refs`。
    - 注：顶层只有 `procedures`；落成形态由 `executor` 决定（`脚本` 落成能跑的测试代码，`控制器`、`子代理` 落成评测用例，目录名由 `names` 子命令给出）；`pre_tp_refs` 只装必须先于本规程执行的前序依赖；`stop_and_teardown` 写停止与收尾动作、不只写触发阈值；规程不带 `risk_level`。
  - `## 五、测试数据需求（Test Data Requirements.json）`：导语 + `json` 代码块（顶层 `data_items`，一条 `DATA-1`，5 键 `{id, english_name, description, body, reset_requirement}`）+ 注：
    - `english_name` `test_card`；`description` 写清卡号、持卡人、状态「未挂失」、账户余额 50000 元与存放形制（UTF-8 编码、按行存放、末尾不带换行）；`body` 写一段非空逐字原文（按行写出卡号、持卡人、状态、余额，例如「卡号：6222020000000001 / 持卡人：测试用户 / 状态：未挂失 / 账户余额：50000 元」四行，不含编号文本），规范化（`\r\n` 归一为 `\n`、去首尾空白）后长度不短于 30，且不是任何 TC 的 `input` 或 `preconditions` 的子串；`reset_requirement` 写「要：每条用例跑完后把测试卡账户余额恢复为 50000 元、卡状态恢复为未挂失；卡号与持卡人不变。」
    - 注：`body` 是逐字照抄原文的唯一来源、`description` 只写规格说明；`reset_requirement` 写要不要复位、怎么复位；`description` 去空白后不得是 `正文见下面`/`正文见下`。
  - `## 六、测试环境需求（Test Environment Requirements.json）`：导语 + `json` 代码块（顶层 `environment_items`，三条 `ENV-1`～`ENV-3`，每条 4 键 `{id, english_name, item_name, description}`）+ 注：
    - `ENV-1` `test_procedure_host`：`item_name` 「测试规程运行主机」，`description` 写本机（运行测试规程的机器，装了 Python 3 与 git）；
    - `ENV-2` `system_under_test_host`：`item_name` 「被测侧执行主机」，`description` 写本机（运行测试项 ATM 模拟器的机器，与测试规程运行主机是同一台本机）；
    - `ENV-3` `atm_simulator`：`item_name` 「ATM 模拟器环境」，`description` 写 Python 3.13 的 ATM 模拟器（读卡、输入密码、取款金额校验与出钞、账户余额与日累计限额模拟，测试数据按 DATA-1 装入）。
    - 注：`ENV-1`、`ENV-2` 是第 0 步默认本机的两条；环境项不能完全反映运行环境时宜说明偏离程度。
  - 全文不出现废止 token（见 Global Constraints）；无非 BMP 与 U+FE0F。

- [ ] **Step 2: 运行自查**

Run:
```bash
python -X utf8 - <<'PY'
import json, re
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md")
t = p.read_text(encoding="utf-8")
b = re.findall(r"```json\n(.*?)\n```", t, re.S)
assert len(b) == 6, len(b)
case = json.loads(b[2]); proc = json.loads(b[3]); data = json.loads(b[4]); env = json.loads(b[5])
tc = {x["id"]: x for x in case["cases"]}
assert len(tc) == 44
assert list(proc) == ["procedures"] and len(proc["procedures"]) == 2
keys12 = {"id", "english_name", "goal", "executor", "change_scope", "startup", "ordered_tc_refs", "relation", "stop_and_teardown", "env_refs", "data_refs", "pre_tp_refs"}
for x in proc["procedures"]:
    assert set(x) == keys12, x["id"]
    assert x["executor"] in ("脚本", "控制器", "子代理") and x["change_scope"] in ("只读", "会写")
    assert x["goal"].strip() and x["startup"].strip() and x["relation"].strip() and x["stop_and_teardown"].strip()
    assert x["ordered_tc_refs"] and len(set(x["ordered_tc_refs"])) == len(x["ordered_tc_refs"])
    assert all(r in tc for r in x["ordered_tc_refs"])
tp1, tp2 = proc["procedures"]
assert tp1["id"] == "TP-1" and tp1["english_name"] == "run_script_atm_cases" and tp1["executor"] == "脚本"
assert tp2["id"] == "TP-2" and tp2["english_name"] == "run_process_atm_cases" and tp2["executor"] == "子代理"
assert tp1["pre_tp_refs"] == [] and tp2["pre_tp_refs"] == ["TP-1"]
assert tp1["relation"] == "先于 TP-2 执行。" and tp2["relation"] == "在 TP-1 之后执行。"
assert tp2["ordered_tc_refs"] == ["TC-24", "TC-25", "TC-27", "TC-28", "TC-40"]
assert tp1["ordered_tc_refs"] == sorted(tp1["ordered_tc_refs"], key=lambda s: int(s.split("-")[1]))
allrefs = tp1["ordered_tc_refs"] + tp2["ordered_tc_refs"]
assert len(allrefs) == 44 and len(set(allrefs)) == 44 and set(allrefs) == set(tc)
assert set(tp1["ordered_tc_refs"]) == {i for i, x in tc.items() if x["assertion_layer"] == "落在输出上"}
assert set(tp2["ordered_tc_refs"]) == {i for i, x in tc.items() if x["assertion_layer"] == "要读执行过程"}
assert list(data) == ["data_items"] and len(data["data_items"]) == 1
d = data["data_items"][0]
assert set(d) == {"id", "english_name", "description", "body", "reset_requirement"}
assert d["id"] == "DATA-1" and d["english_name"] == "test_card"
assert d["description"].strip() and d["description"].strip() not in ("正文见下面", "正文见下")
assert d["reset_requirement"].strip() and isinstance(d["body"], str)
body = d["body"].replace("\r\n", "\n").strip()
assert len(body) >= 30, len(body)
norm = lambda s: s.replace("\r\n", "\n").strip()
for x in case["cases"]:
    assert body not in norm(x["input"]) and body not in norm(x["preconditions"]), x["id"]
assert not re.search(r"(?:TM|TCOV|TC|TP|DATA|ENV|DEC)-\d+", d["body"])
assert list(env) == ["environment_items"]
assert [x["id"] for x in env["environment_items"]] == ["ENV-1", "ENV-2", "ENV-3"]
assert all(set(x) == {"id", "english_name", "item_name", "description"} for x in env["environment_items"])
assert [x["english_name"] for x in env["environment_items"]] == ["test_procedure_host", "system_under_test_host", "atm_simulator"]
envids = {x["id"] for x in env["environment_items"]}
for x in case["cases"]:
    assert x["data_refs"] == ["DATA-1"] and x["env_refs"] == ["ENV-1", "ENV-2", "ENV-3"]
for x in proc["procedures"]:
    assert x["env_refs"] == ["ENV-1", "ENV-2", "ENV-3"] and x["data_refs"] == ["DATA-1"]
pos1 = {t: i for i, t in enumerate(tp1["ordered_tc_refs"])}
pos2 = {t: i for i, t in enumerate(tp2["ordered_tc_refs"])}
for i, t in enumerate(tp1["ordered_tc_refs"]):
    for r in tc[t]["pre_tc_refs"]:
        assert r in pos1 and pos1[r] < i, (t, r)
for i, t in enumerate(tp2["ordered_tc_refs"]):
    for r in tc[t]["pre_tc_refs"]:
        assert r in pos1 or (r in pos2 and pos2[r] < i), (t, r)
mod = json.loads(b[1]); cov = case["coverage_items"]
names = [m["english_name"] for m in mod["models"]] + [x["english_name"] for x in cov] + [x["english_name"] for x in case["cases"]] + [x["english_name"] for x in proc["procedures"]] + [d["english_name"]] + [x["english_name"] for x in env["environment_items"]]
assert len(names) == len(set(names)) and all(re.fullmatch(r"[a-z][a-z0-9_]*", n) for n in names)
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
for tok in ["batches", "stop_condition", "excluded_reason", "numbering-manager", "numbering.project.json", "覆盖率自检", "各批落到哪"]:
    assert tok not in t, tok
assert not re.search(r"(?<![A-Za-z_])tp_refs(?![A-Za-z_])", t)
assert not re.search(r"(?<![A-Za-z_])infeasible(?![A-Za-z_])", t)
assert '"status"' not in t
print("task3 ok")
PY
```
Expected: `task3 ok`

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 文档示例改写测试规程、数据需求与环境需求" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md
```

---

### Task 4: 流程文档头部与第一～五节

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: 设计 `stage-design-3-2.md` 第 3.1、3.2、3.4 节；`文档模板.md` 第二至第七节；现行 `流程.md` 第一～五节。
- Produces: 改写后的 `流程.md` 头部与 `## 一、本过程的输入与产出`、`## 二、建测试模型（TD1）`、`## 三、识别测试覆盖项（TD2）`、`## 四、导出测试用例（TD3）`、`## 五、创建测试规程（TD4）` 五节（删去原 `## 六、完整示例`，由任务 5 重写追加）。

- [ ] **Step 1: 按设计第 3.1、3.2 节改写 `流程.md` 头部与第一～五节**

  把 `流程.md` 重写为标题、第一段、编号命令段与第一～五节（删去旧的第六节）。逐处按设计 3.1、3.2 的替换文字写；要点：

  - 头部：第一段保留；第二段编号命令改成 `python scripts/check_docs.py issue <产出目录> <前缀> --count <这批要几个>`，删去 `numbering-manager`、`numbering.py`、`numbering.json` 字样。
  - `一、本过程的输入与产出`：产出说明段改成「a）里的三份规格说明加上 b）、c）两项需求，是六个 JSON 文件里记结论的五份（列出五个文件名）——每份有哪些键、各键怎么填，见[文档模板](文档模板.md)；第六份 `Decision Basis.json` 记的是过程……见[文档模板](文档模板.md)第九节。产出目录只写这六个 `.json` 文件。」其余输入与注保留。
  - `二、建测试模型（TD1）`：任务 e）改成「对有档位的三门技术（分类树方法、组合测试、状态转移测试），依据相关的风险暴露级别选定档位；风险等级写在模型上，只用于选档。」；末段可追溯性改成 `Test Model Specification.json` 的 `model_trace[]`（`basis`、`tm_refs`、`note`，一段依据一行），指[文档模板](文档模板.md)第三节；其余保留。
  - `三、识别测试覆盖项（TD2）`：注1、注2、任务 b）与末段可追溯性按设计 3.2 写作新口径（完成准则为所选档位全部可行覆盖项 100%、按风险选档、档位之外不再按风险挑覆盖项；落点是 `Test Case Specification.json` 的 `coverage_items[].trace_refs[]` 的 `tm_ref` 与 `element_ids`，指第四节）；其余保留。
  - `四、导出测试用例（TD3）`：注2 删去「风险暴露级别较高的」限定；任务 b）改成「测试用例之间不按风险另排先后；用例的先后在测试规程（第五节）里按前置依赖与状态隔离排。」；末段可追溯性改成 `Test Case Specification.json` 的 `coverage_map[]`（`tcov`、`tc_refs`，空数组表达还没有用例覆盖或不可行、由 `infeasible_reason` 非空表达不可行，指第四节、第八节）；其余保留。
  - `五、创建测试规程（TD4）`：任务 a）后的示例改成「后置条件要求先执行的用例排在前面；跑完会把测试项留在某个状态的用例，排在会被该状态影响的用例之前（状态隔离）。」；任务 c）改成「测试规程之间的先后按依赖关系定：一条规程必须等另一条跑完的，把前序规程编号写进它的 `pre_tp_refs`，并在 `relation` 里用自然语言写明；排序只看依赖与状态隔离，不按风险级别排规程先后。」；原第 129 行整段（执行器、改动文件、按落点分批、各批落到哪）改成 `executor`、`change_scope` 与「`executor` 决定这条规程落成什么形态：`脚本` 落成能跑的测试代码；`控制器`、`子代理` 落成评测用例（用例目录名由 `names` 子命令给出）。不再按落点分批。`executor`、`change_scope` 怎么判，见[文档模板](文档模板.md)第五节。」；三段末段按设计 3.2 改成 `ordered_tc_refs`、`data_items[]`/`environment_items[]`（头两条环境项默认本机、`model_decisions` 记一条 `source` 为 `技能定的`）与 `input`/`preconditions`/`startup` 的编号指代；其余保留。
  - 全文不出现 Global Constraints 所列旧说法与废止键名；`risk_level` 不出现（用中文「风险等级」说明）。

- [ ] **Step 2: 运行自查**

Run:
```bash
python -X utf8 - <<'PY'
import re
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md")
t = p.read_text(encoding="utf-8")
for h in ["## 一、本过程的输入与产出", "## 二、建测试模型（TD1）", "## 三、识别测试覆盖项（TD2）", "## 四、导出测试用例（TD3）", "## 五、创建测试规程（TD4）"]:
    assert h in t, h
assert "## 六、完整示例" not in t
for s in ["python scripts/check_docs.py issue", "model_trace", "coverage_items", "trace_refs", "coverage_map", "ordered_tc_refs", "pre_tp_refs", "executor", "change_scope", "stop_and_teardown", "startup", "input", "preconditions", "data_items", "environment_items", "100%", "依赖与状态隔离"]:
    assert s in t, s
for w in ["栏", "对应表", "覆盖率自检表", "各批落到哪", "按落点分批", "优先级", "风险优先级", "优先顺序", "改动文件", "numbering-manager", "numbering.py", "numbering.project.json", "batches", "stop_condition", "excluded_reason", "批次"]:
    assert w not in t, w
assert not re.search(r"(?<![A-Za-z_])tp_refs(?![A-Za-z_])", t)
assert not re.search(r"(?<![A-Za-z_])infeasible(?![A-Za-z_])", t)
assert '"status"' not in t
assert "风险等级写在模型上，只用于选档" in t
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
print("task4 ok")
PY
```
Expected: `task4 ok`

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 流程文档前五节改 JSON 键名与口径" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md
```

---

### Task 5: 流程文档的完整示例

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md`
- Test: 无测试文件；用 Step 2 的 Python 自查命令

**Interfaces:**
- Consumes: Task 4 写好的 `流程.md` 头部与第一～五节；设计 `stage-design-3-2.md` 第 3.3 节；现行 `流程.md` 第六节（保险报价例子）。
- Produces: 追加 `## 六、完整示例` 一节（测试依据、测试完成准则、测试模型（TM-1）、测试覆盖项（TD2）、测试用例（TD3）、测试规程（TD4），含 5 个 `json` 代码块）。

- [ ] **Step 1: 按设计第 3.3 节写 `## 六、完整示例`，追加到 `流程.md` 末尾**

  要求：

  - `### 测试依据` 保留现行三段；`### 测试完成准则` 改成「测试完成准则为：等价类划分的全部可行覆盖项覆盖率达到 100%，且所有测试用例执行结果均为「通过」。」。
  - `### 测试模型（TM-1）`：保留说明句；给一个 `json` 代码块（`Test Model Specification.json` 的完整顶层对象：`models` 1 个模型 + `model_trace` 1 条）：模型 `id` `TM-1`、`english_name` `age_equivalence_classes`、`goal` 一句话、`model_form` `等价类`、`strategy`（`techniques` `["等价类划分"]`、`note` 写完成准则、`variant` `""`）、`classes[]` 11 条 `PART-1`～`PART-11`，每条 5 键 `{id, stage, group, kind, condition}`：输入类（PART-1～PART-6）`stage` `输入处理`，输出条件类（PART-7～PART-11）`stage` `输出处理`；`group` 按类取（年龄输入、接受消息、拒绝消息、超额警告、优惠提示、有效输出）；`kind` 取 `有效`/`无效`（PART-1、PART-7、PART-9、PART-10、PART-11 有效，其余无效）；`condition` 照现行 11 条文字（如「18 ≤ 年龄 ≤ 80」「年龄 < 18」「满足「接受」消息的条件：18 ≤ 年龄 ≤ 80」等）。`model_trace` 一条：`basis` 写测试依据出处（如「测试依据 第 1 段」）、`tm_refs` `["TM-1"]`、`note` 写模型取自哪一段。未规定功能一段保留。
  - `### 测试覆盖项（TD2）`：改写成 11 条一对一 TCOV；给一个 `json` 代码块（`coverage_items` 数组，11 条 `TCOV-1`～`TCOV-11`）：每条 7 键 `{id, english_name, description, technique, variant, trace_refs, infeasible_reason}`；`technique` `等价类划分`，`variant` `""`，`infeasible_reason` `""`，`trace_refs` 为 `[{"tm_ref": "TM-1", "element_ids": ["PART-n"]}]`（与 `TCOV-n` 的 n 对应，长度 1）；`english_name` 小写下划线按类内容取（如 `valid_age_range`、`below_18`、`above_80`、`real_number`、`letters`、`special_char`、`accept_message`、`reject_message`、`excess_warning`、`discount_prompt`、`valid_output`，全文件唯一）；`description` 写该等价类。加一句：原来把多个等价类并进一条覆盖项的写法不再用；一条用例覆盖多个等价类时，在 `coverage_map` 里把这几个覆盖项的 `tc_refs` 都写上这条用例。
  - `### 测试用例（TD3）`：保留「只要生成可覆盖全部 11 个测试覆盖项的测试用例，即可实现 100% 等价类划分覆盖率」与多覆盖/精简代价两段原意；先给一个 `json` 代码块（一条 `cases[]` 元素，TC-1）：10 键 `{id, english_name, goal, preconditions, input, expected, assertion_layer, data_refs, env_refs, pre_tc_refs}`，`assertion_layer` `落在输出上`、`data_refs` `[]`、`env_refs` `[]`、`pre_tc_refs` `[]`，`input`/`expected` 照现行「年龄 = 53」「接受」写具体；再列其余 TC-2～TC-14 的 `id`、`input`、`expected`（沿用现行 14 条：TC-1 53 接受、TC-2 15 拒绝、TC-3 89 拒绝、TC-4 36.7 拒绝、TC-5 w 拒绝、TC-6 特殊字符 拒绝、TC-7 77 超额警告、TC-8 53 接受、TC-9 27 接受、TC-10 66 接受、TC-11 38 接受、TC-12 & 拒绝、TC-13 # 拒绝、TC-14 ！ 拒绝）；随后给一个 `json` 代码块（`coverage_map` 数组 11 行）：`TCOV-1` `["TC-1","TC-7","TC-8","TC-9","TC-10","TC-11"]`；`TCOV-2` `["TC-2"]`；`TCOV-3` `["TC-3"]`；`TCOV-4` `["TC-4"]`；`TCOV-5` `["TC-5"]`；`TCOV-6` `["TC-6","TC-12","TC-13","TC-14"]`；`TCOV-7` `["TC-1","TC-7","TC-8","TC-9","TC-10","TC-11"]`；`TCOV-8` `["TC-2","TC-3"]`；`TCOV-9` `["TC-7"]`；`TCOV-10` `["TC-1","TC-8"]`；`TCOV-11` `["TC-1","TC-2","TC-3","TC-4","TC-5","TC-6","TC-7","TC-8","TC-9","TC-10","TC-11","TC-12","TC-13","TC-14"]`。`common_preconditions` 写「报价程序处于可输入年龄的初始状态。」（可在 TC-1 块前后文字里说明）。加一句用例多导的说明：为 `TCOV-1` 与 `TCOV-6` 多导了几条用例（TC-8～TC-11 与 TC-12～TC-14），以提高这两个覆盖项的测试充分性（覆盖项不标风险等级）。
  - `### 测试规程（TD4）`：给一个 `json` 代码块（`Test Procedure Specification.json` 完整顶层对象，`procedures` 一条 `TP-1`）：12 键 `{id, english_name, goal, executor, change_scope, startup, ordered_tc_refs, relation, stop_and_teardown, env_refs, data_refs, pre_tp_refs}`；`executor` `脚本`，`change_scope` `只读`，`ordered_tc_refs` 为 `["TC-8","TC-9","TC-10","TC-11","TC-2","TC-3","TC-4","TC-5","TC-12","TC-13","TC-14","TC-7","TC-1","TC-6"]`（全部 14 条、无孤儿），`relation` 「与其它规程无依赖，独立执行。」，`stop_and_teardown` 「用例全部跑完后停止；清理并关闭测试环境，无残留。」，`env_refs` `[]`、`data_refs` `[]`、`pre_tp_refs` `[]`，`startup` 写建立测试环境。加一句：建立环境与清理关闭不再排进 `ordered_tc_refs`，写在 `startup` 与 `stop_and_teardown` 里。删去现行「假设 TCOV-1……判定为高风险……TCOV-6 同样判定为高风险」的旧段。末尾加一句：本示例只演示四步导出的四份产出（模型、覆盖项、用例与 `coverage_map`、规程），不展开 `Test Data Requirements.json` 与 `Test Environment Requirements.json`；完整六个文件见[文档示例](文档示例.md)。
  - 全文不出现 Global Constraints 的旧说法与废止键名；非 BMP 与 U+FE0F 零命中。

- [ ] **Step 2: 运行自查**

Run:
```bash
python -X utf8 - <<'PY'
import json, re
from pathlib import Path
p = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md")
t = p.read_text(encoding="utf-8")
assert "## 六、完整示例" in t
blocks = re.findall(r"```json\n(.*?)\n```", t, re.S)
assert len(blocks) == 5, len(blocks)
m = json.loads(blocks[0])
assert list(m) == ["models", "model_trace"] and len(m["models"]) == 1
tm = m["models"][0]
assert tm["id"] == "TM-1" and tm["model_form"] == "等价类" and tm["english_name"] == "age_equivalence_classes"
assert set(tm["strategy"]) == {"techniques", "note", "variant"} and tm["strategy"]["techniques"] == ["等价类划分"] and tm["strategy"]["variant"] == ""
cls = tm["classes"]
assert [c["id"] for c in cls] == [f"PART-{i}" for i in range(1, 12)]
assert all(set(c) == {"id", "stage", "group", "kind", "condition"} for c in cls)
assert all(c["stage"] in ("输入处理", "内部处理", "输出处理") and c["kind"] in ("有效", "无效") and c["condition"].strip() for c in cls)
assert {c["id"] for c in cls if c["stage"] == "输入处理"} == {f"PART-{i}" for i in range(1, 7)}
assert {c["id"] for c in cls if c["stage"] == "输出处理"} == {f"PART-{i}" for i in range(7, 12)}
assert len(m["model_trace"]) == 1 and set(m["model_trace"][0]) == {"basis", "tm_refs", "note"} and m["model_trace"][0]["tm_refs"] == ["TM-1"]
cov = json.loads(blocks[1])
assert len(cov) == 11 and [c["id"] for c in cov] == [f"TCOV-{i}" for i in range(1, 12)]
for i, c in enumerate(cov, 1):
    assert set(c) == {"id", "english_name", "description", "technique", "variant", "trace_refs", "infeasible_reason"}
    assert c["technique"] == "等价类划分" and c["variant"] == "" and c["infeasible_reason"] == ""
    assert c["trace_refs"] == [{"tm_ref": "TM-1", "element_ids": [f"PART-{i}"]}]
tc1 = json.loads(blocks[2])
assert set(tc1) == {"id", "english_name", "goal", "preconditions", "input", "expected", "assertion_layer", "data_refs", "env_refs", "pre_tc_refs"}
assert tc1["id"] == "TC-1" and tc1["assertion_layer"] == "落在输出上" and tc1["data_refs"] == [] and tc1["env_refs"] == [] and tc1["pre_tc_refs"] == []
cm = json.loads(blocks[3])
assert len(cm) == 11 and [r["tcov"] for r in cm] == [f"TCOV-{i}" for i in range(1, 12)]
want = {1: {1, 7, 8, 9, 10, 11}, 2: {2}, 3: {3}, 4: {4}, 5: {5}, 6: {6, 12, 13, 14}, 7: {1, 7, 8, 9, 10, 11}, 8: {2, 3}, 9: {7}, 10: {1, 8}, 11: set(range(1, 15))}
for r in cm:
    assert set(r) == {"tcov", "tc_refs"}
    n = int(r["tcov"].split("-")[1])
    assert {int(x.split("-")[1]) for x in r["tc_refs"]} == want[n], r["tcov"]
pr = json.loads(blocks[4])
assert list(pr) == ["procedures"] and len(pr["procedures"]) == 1
pr = pr["procedures"][0]
assert set(pr) == {"id", "english_name", "goal", "executor", "change_scope", "startup", "ordered_tc_refs", "relation", "stop_and_teardown", "env_refs", "data_refs", "pre_tp_refs"}
assert pr["id"] == "TP-1" and pr["executor"] == "脚本" and pr["change_scope"] == "只读"
assert pr["ordered_tc_refs"] == ["TC-8", "TC-9", "TC-10", "TC-11", "TC-2", "TC-3", "TC-4", "TC-5", "TC-12", "TC-13", "TC-14", "TC-7", "TC-1", "TC-6"]
assert pr["pre_tp_refs"] == [] and pr["env_refs"] == [] and pr["data_refs"] == []
names = [tm["english_name"]] + [c["english_name"] for c in cov] + [tc1["english_name"]] + [pr["english_name"]]
assert len(names) == len(set(names)) and all(re.fullmatch(r"[a-z][a-z0-9_]*", n) for n in names)
for w in ["栏", "对应表", "覆盖率自检表", "各批落到哪", "按落点分批", "优先级", "风险优先级", "优先顺序", "改动文件", "numbering-manager", "numbering.py", "numbering.project.json", "batches", "stop_condition", "excluded_reason", "批次"]:
    assert w not in t, w
assert not re.search(r"(?<![A-Za-z_])tp_refs(?![A-Za-z_])", t)
assert not re.search(r"(?<![A-Za-z_])infeasible(?![A-Za-z_])", t)
assert '"status"' not in t
assert not [c for c in t if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
print("task5 ok")
PY
```
Expected: `task5 ok`

- [ ] **Step 3: 提交**

```bash
git -C C:/Study/shared-skills add C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md
git -C C:/Study/shared-skills commit -m "docs(test-case-design): 流程文档完整示例改 JSON 新格式与一对一覆盖项" -- C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md
```

---

### Task 6: 全文核对与收尾

**Files:**
- Modify: 无（仅核对；核对发现不合格时按对应任务修并单独提交）
- Test: Step 1 的 Python 全文核对命令

**Interfaces:**
- Consumes: Task 1～5 写好的两份文档。
- Produces: 全文核对通过；`git status` 只有两份目标文件被本子阶段改动（另有既有未跟踪目录）。

- [ ] **Step 1: 运行全文核对**

Run:
```bash
python -X utf8 - <<'PY'
import json, re, itertools
from decimal import Decimal
from pathlib import Path
root = Path("C:/Study/shared-skills/plugin/skills/test-case-design/references")
ex = (root / "文档示例.md").read_text(encoding="utf-8")
fl = (root / "流程.md").read_text(encoding="utf-8")
assert not [c for c in ex + fl if ord(c) > 0xFFFF or ord(c) == 0xFE0F]
# ---- 文档示例 ----
b = re.findall(r"```json\n(.*?)\n```", ex, re.S)
assert len(b) == 6, len(b)
dec, mod, case, proc, data, env = [json.loads(x) for x in b]
ms = {m["id"]: m for m in mod["models"]}
cov = case["coverage_items"]; covd = {x["id"]: x for x in cov}
tc = {x["id"]: x for x in case["cases"]}
assert len(ms) == 8 and len(cov) == 45 and len(tc) == 44 and len(proc["procedures"]) == 2
assert len(data["data_items"]) == 1 and len(env["environment_items"]) == 3
def walk(n, out):
    out.append(n["id"])
    for c in n["children"]: walk(c, out)
tree_ids = []; walk(ms["TM-3"]["tree"], tree_ids)
ex_ids = {"TM": set(ms), "TCOV": set(covd), "TC": set(tc), "TP": {x["id"] for x in proc["procedures"]},
          "DATA": {x["id"] for x in data["data_items"]}, "ENV": {x["id"] for x in env["environment_items"]}}
def check_ref(prefix, ids):
    assert ids <= ex_ids[prefix], (prefix, ids - ex_ids[prefix])
for x in cov:
    check_ref("TM", {x["trace_refs"][0]["tm_ref"]})
for x in case["cases"]:
    check_ref("DATA", set(x["data_refs"])); check_ref("ENV", set(x["env_refs"])); check_ref("TC", set(x["pre_tc_refs"]))
for x in proc["procedures"]:
    check_ref("TC", set(x["ordered_tc_refs"])); check_ref("ENV", set(x["env_refs"])); check_ref("DATA", set(x["data_refs"])); check_ref("TP", set(x["pre_tp_refs"]))
assert not [x for x in cov if "risk_level" in x] and not [x for x in case["cases"] if "risk_level" in x]
assert "risk_level" not in json.dumps(proc, ensure_ascii=False)
assert sorted(k for k, m in ms.items() if "risk_level" in m) == ["TM-1", "TM-3", "TM-5"]
# 期望集合 E 与覆盖
assert {x["id"] for x in cov if x["trace_refs"][0]["tm_ref"] == "TM-1"} == {f"TCOV-{i}" for i in range(1, 21)}
assert {e for x in cov if x["trace_refs"][0]["tm_ref"] == "TM-1" for e in x["trace_refs"][0]["element_ids"]} == {t["id"] for t in ms["TM-1"]["transitions"]}
infeas = {x["id"] for x in cov if x["infeasible_reason"].strip()}
assert infeas == {"TCOV-36"}
cm = {x["tcov"]: x["tc_refs"] for x in case["coverage_map"]}
assert len(case["coverage_map"]) == 45 and set(cm) == set(covd)
for k, v in cm.items():
    assert (v == []) == (k in infeas), k
    assert all(r in tc for r in v)
assert {r for v in cm.values() for r in v} == set(tc)
# 规程全覆盖
allrefs = [r for x in proc["procedures"] for r in x["ordered_tc_refs"]]
assert len(allrefs) == 44 and set(allrefs) == set(tc)
for x in proc["procedures"]:
    if x["executor"] == "脚本":
        assert all(tc[r]["assertion_layer"] == "落在输出上" for r in x["ordered_tc_refs"])
# 命名
names = [m["english_name"] for m in mod["models"]] + [x["english_name"] for x in cov] + [x["english_name"] for x in case["cases"]] + [x["english_name"] for x in proc["procedures"]] + [x["english_name"] for x in data["data_items"]] + [x["english_name"] for x in env["environment_items"]]
assert len(names) == len(set(names)) and all(re.fullmatch(r"[a-z][a-z0-9_]*", n) for n in names)
assert not re.search(r"(?<![A-Za-z_])infeasible(?![A-Za-z_])", ex)
assert not re.search(r"(?<![A-Za-z_])tp_refs(?![A-Za-z_])", ex)
for w in ["status", "batches", "stop_condition", "excluded_reason", "numbering-manager", "覆盖率自检", "各批落到哪"]:
    assert w not in ex, w
for w in ["WSL2", "Docker", "本机 Windows", "references/", "GB/T", "TD1", "TD2", "TD3", "TD4"]:
    assert w not in json.dumps([mod, case, proc, data, env, dec], ensure_ascii=False), w
# ---- 流程 ----
assert "## 六、完整示例" in fl
for w in ["栏", "对应表", "覆盖率自检表", "各批落到哪", "按落点分批", "优先级", "风险优先级", "优先顺序", "改动文件", "numbering-manager", "numbering.py", "numbering.project.json", "batches", "stop_condition", "excluded_reason", "批次"]:
    assert w not in fl, w
assert not re.search(r"(?<![A-Za-z_])tp_refs(?![A-Za-z_])", fl)
assert not re.search(r"(?<![A-Za-z_])infeasible(?![A-Za-z_])", fl)
assert '"status"' not in fl
fb = re.findall(r"```json\n(.*?)\n```", fl, re.S)
assert len(fb) == 5
for x in fb: json.loads(x)
print("full check ok")
PY
```
Expected: `full check ok`

- [ ] **Step 2: 核对改动范围**

Run:
```bash
git -C C:/Study/shared-skills status --short -- C:/Study/shared-skills/plugin/skills/test-case-design/references/文档示例.md C:/Study/shared-skills/plugin/skills/test-case-design/references/流程.md
git -C C:/Study/shared-skills diff --name-only 5175f55..HEAD -- C:/Study/shared-skills/plugin/
```
Expected: 第一条无输出（两份目标文件都已提交干净）；第二条只列出 `plugin/skills/test-case-design/references/文档示例.md` 与 `plugin/skills/test-case-design/references/流程.md`，不出现别的 `plugin/` 文件（同一仓库里别的会话或别的需求可能在 main 上提交 `.scratch/` 下其它文件的改动，不在本检查范围）。

- [ ] **Step 3: 有改动才提交；无改动不提交**

若 Step 1 或 Step 2 发现不合格并做了修改，按改到的文件单独提交（中文提交信息，只加该文件路径）；无改动则不做提交。
