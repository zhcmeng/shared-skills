# 独立复查审查包

## 1. 范围说明
- 模式：增量
- 变更条目数：3；删除条目数：0；直接引用旧条目数：4；策略摘要变更：否
- 变更条目编号：TC-2、TC-8、DEC-5
- 直接引用旧条目编号：TCOV-2、TCOV-5、DATA-1、ENV-1
- 删除条目编号：（无）
- 审查范围边界：只审第 3 节变更条目与第 4 节直接引用旧条目（新旧矛盾顺带发现直接冲突才报）；判据第 5 条依据核对需要查源码时，只查这些条目对应的行为，不自行扩大到整篇方案或其他模块；覆盖率已由脚本计算（见第 5 节），不重算。

## 2. 审查判据（内嵌全文，临时材料）
## 总则
- 只审派单包内的变更条目与直接引用旧条目；不自行扩大到清单外旧条目；机械项由主流程脚本负责，不查不报。
- 依据核对（第 5 条）需要查源码时只读派单给的测试项源码目录、只查包内条目对应的行为，不执行被测程序。

### 1. 执行过程层用例的附带动作
- 要回答：`criteria_layer` 为「要读执行过程」的测试用例，`expected` 里有没有「做不到就算这条用例没过」以外的东西？
- 合格：每条判据都通过这一问；可有可无的附带动作写进预期结果即不符合，改法是删掉该附带判据。

### 2. 判据判行为结果，不把回复措辞当判据
- 要回答：`expected` 判的是测试依据要求的那件事有没有做到，还是只要求回复里说出某个词？
- 合格：判产物状态、返回值或可观察行为；测试依据本身要求「向用户说明/报告」时才判回复内容而不抠固定措辞。

### 3. 用户原话输入的指代唯一性
- 要回答：输入为原话且带「这段/上面那段」指代时，单读这句话能否唯一定下所指？
- 合格：能唯一定下所指为合格；字面参数或引号内原文抄写的输入不按本条判。

### 4. 无关动作与夹具/数据边界
- 要回答：这条用例的前置、输入与预期里，哪些不是判这条预期结果所必需的？
- 合格：从预期推不出来的编译、运行实现代码、写实现等无关动作须删去，或在 `item_refs` 指向的 DEC 里写明保留理由；预期本身要判按源码改的行为时源码可留在夹具。

### 5. 依据核对
- 要回答：范围内测试用例的预期结果与测试依据文档及源码在该分支的行为是否一致？
- 合格：预期有依据支撑、触发条件能走到对应分支；与依据或源码相反、把未规定的值写成硬判据的报不符合。

### 6. 两类语义一致性
- 要回答：每条范围内 TC 的预期结果能否判它声称覆盖的 TCOV？范围内 DEC 理由与改法是否自洽、与引用旧条目是否直接矛盾？
- 合格：对照第 5 节对应表与 TC 的 expected 判断；明显判不到 TCOV 要害的报不符合（只查范围内条目，不全面重核未变更旧 TC）。

## 3. 变更条目正文
### TC-2（测试用例）

```json
{
  "id": "TC-2",
  "name": "merge_conflict",
  "title": "同键异值拒绝",
  "input": "left={'a':1}, right={'a':2}",
  "expected": [
    "抛出 MergeError 且消息含冲突键 a"
  ],
  "criteria_layer": "要读执行过程",
  "tcov_refs": [
    "TCOV-2"
  ],
  "data_refs": [
    "DATA-1"
  ],
  "env_refs": [
    "ENV-1"
  ]
}
```

### TC-8（测试用例）

```json
{
  "id": "TC-8",
  "name": "summary_empty",
  "title": "空行汇总输出占位文本",
  "input": "rows=[]",
  "expected": [
    "format_summary([]) 返回值等于 '(empty)'"
  ],
  "criteria_layer": "落在输出上",
  "tcov_refs": [
    "TCOV-5"
  ],
  "data_refs": [
    "DATA-1"
  ],
  "env_refs": [
    "ENV-1"
  ]
}
```

### DEC-5（决策依据条目）

```json
{
  "id": "DEC-5",
  "decision": "删除 TC-2 预期中的「终端打印 merge failed 提示」附带判据",
  "alternatives": [
    "保留并记理由",
    "删除"
  ],
  "reason": "模块职责是合并冲突时抛异常，打印提示并非每次必做，留着会导致测试随环境时过时不过",
  "item_refs": [
    "TC-2"
  ]
}
```

## 4. 直接引用旧条目正文
### TCOV-2（测试覆盖项）

```json
{
  "id": "TCOV-2",
  "name": "merge_conflict_reject",
  "description": "merge_records 对同键不同值抛 MergeError",
  "technique": "等价类划分",
  "level": "高",
  "infeasible": false,
  "model_refs": [
    "TM-1"
  ],
  "source_files": [
    "src/merge_core.py"
  ]
}
```

### TCOV-5（测试覆盖项）

```json
{
  "id": "TCOV-5",
  "name": "summary_lines",
  "description": "format_summary 对非空行输出逐行 row: 前缀文本",
  "technique": "等价类划分",
  "level": "中",
  "infeasible": false,
  "model_refs": [
    "TM-2"
  ],
  "source_files": [
    "src/report.py"
  ]
}
```

### DATA-1（测试数据项）

```json
{
  "id": "DATA-1",
  "name": "left_rows",
  "description": "含 id=1 的单行记录表 {'a': 1}"
}
```

### ENV-1（测试环境项）

```json
{
  "id": "ENV-1",
  "name": "local_python",
  "description": "默认本机 Python 3 解释器环境，类型：本地进程"
}
```

## 5. 相关对应表片段与已算覆盖率

| 覆盖项 | 覆盖它的测试用例 | 状态 |
|---|---|---|
| TCOV-2 | TC-2 | covered |
| TCOV-5 | TC-5、TC-8 | covered |

已算覆盖率（脚本结果）：

- 等价类划分｜TCOV-1～TCOV-5｜5｜5｜100%｜要求 100%｜达标

## 6. 测试策略摘要（全局区段）

```json
{
  "techniques": [
    "等价类划分"
  ],
  "risk_level": "中",
  "completion_criteria": {
    "等价类划分": 100
  },
  "scope_exclusions": [
    {
      "kind": "source",
      "path": "src/legacy_helper.py",
      "reason": "本需求未改动的历史命名辅助函数，不属于本轮验收对象，且已有 test_legacy_helper.py 自测"
    },
    {
      "kind": "source",
      "path": "src/util_log.py",
      "reason": "内部调试前缀工具，不属于对外验收行为；本需求只改了 strip 清理空格，已有 test_util.py 自测覆盖"
    }
  ],
  "basis_docs": [
    "requirements.md"
  ]
}
```

## 7. 模板取值要点（替代整读模板文件）

- criteria_layer 取值只有两种：`落在输出上`（判产物/回复内容）与 `要读执行过程`（判执行过程动作）。
- 覆盖项 infeasible=true 表示已判不可行并须在描述里写明原因，对应表该行 status 写 infeasible 且 tc_refs 为空。
- 覆盖率数值已由脚本独立算好并写入 coverage_check，本次复查不重算覆盖率。
