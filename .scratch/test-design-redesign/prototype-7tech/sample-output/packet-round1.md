# 审查包（git 版本链区间）
- 区间：`a6962f86..021b8b81`；条目内容取自 `git show <REV>:...`，不看未提交工作区改动。

## 1. 区间 git log、diff --stat 与 git diff
```text
021b8b8 REV-1：改 T2 guard 并新增判定表规则 R5

design-out/Test Case Specification.json      | 41 ++++++++++++++++++++++++++++
 design-out/Test Model Specification.json     | 17 +++++++++++-
 design-out/Test Procedure Specification.json |  3 +-
 3 files changed, 59 insertions(+), 2 deletions(-)
```

```diff
diff --git a/design-out/Test Case Specification.json b/design-out/Test Case Specification.json
index 4233250..9d8fa0f 100644
--- a/design-out/Test Case Specification.json	
+++ b/design-out/Test Case Specification.json	
@@ -465,6 +465,23 @@
         }
       ],
       "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-28",
+      "english_name": "cov_new_r5",
+      "description": "规则 R5：卡已挂失且金额未超限额拒绝交易",
+      "risk_level": "高",
+      "technique": "判定表测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-2",
+          "element_ids": [
+            "R5"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
     }
   ],
   "cases": [
@@ -909,6 +926,23 @@
         "ENV-1"
       ],
       "pre_tc_refs": []
+    },
+    {
+      "id": "TC-27",
+      "english_name": "case_new_r5",
+      "goal": "规则 R5：卡已挂失且金额未超限额拒绝交易",
+      "risk_level": "高",
+      "preconditions": "环境就绪（ENV-1）",
+      "input": "构造条件组合（DATA-1）",
+      "expected": "拒绝交易并提示",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
     }
   ],
   "common_preconditions": "ATM 模拟器处于干净初始状态，测试卡账户余额充足。",
@@ -1099,6 +1133,13 @@
       "tc_refs": [
         "TC-26"
       ]
+    },
+    {
+      "tcov": "TCOV-28",
+      "status": "covered",
+      "tc_refs": [
+        "TC-27"
+      ]
     }
   ]
 }
diff --git a/design-out/Test Model Specification.json b/design-out/Test Model Specification.json
index fcd670b..98bbcd7 100644
--- a/design-out/Test Model Specification.json	
+++ b/design-out/Test Model Specification.json	
@@ -31,7 +31,7 @@
           "id": "T2",
           "from": "已插卡",
           "event": "输入密码",
-          "guard": "卡有效",
+          "guard": "卡有效且未过期",
           "to": "已验证",
           "action": "显示菜单"
         },
@@ -169,6 +169,21 @@
           "infeasible": true,
           "infeasible_reason": "同一张卡在同一时刻不可能既未挂失又已挂失，条件组合物理不可构造",
           "merged_note": ""
+        },
+        {
+          "id": "R5",
+          "conditions": {
+            "C1": "N",
+            "C2": "Y",
+            "C3": "Y"
+          },
+          "actions": {
+            "A1": "N",
+            "A2": "Y"
+          },
+          "infeasible": false,
+          "infeasible_reason": "",
+          "merged_note": ""
         }
       ]
     },
diff --git a/design-out/Test Procedure Specification.json b/design-out/Test Procedure Specification.json
index 49f3a39..4b8906a 100644
--- a/design-out/Test Procedure Specification.json	
+++ b/design-out/Test Procedure Specification.json	
@@ -30,7 +30,8 @@
         "TC-22",
         "TC-23",
         "TC-25",
-        "TC-26"
+        "TC-26",
+        "TC-27"
       ],
       "relation": "先于 TP-2",
       "stop_condition": "非零退出即停",
```

## 2. 送审范围
- 新增条目（2）：TC-27、TCOV-28
- 改动条目（3）：TM-1、TP-1、TM-2
- 删除条目（0）：无
- 变更条目直接引用的未改旧条目（25）：DATA-1、ENV-1、TC-1、TC-2、TP-2、TC-3、TC-4、TC-5、TC-6、TC-7、TC-8、TC-11、TC-13、TC-14、TC-15、TC-16、TC-17、TC-18、TC-19、TC-20、TC-21、TC-22、TC-23、TC-25、TC-26
- 因测试依据或源码变更而连带拉入的未改模型：无（送审范围按六份 JSON 在 BASE..HEAD 内的差异计算；依据/源码变更的连带规则由派单范围说明给出）
- 本区间仓库全部变更文件：design-out/Test, Case, Specification.json, design-out/Test, Model, Specification.json, design-out/Test, Procedure, Specification.json

## 3. 模型字段级变更明细（脚本递归比对新旧 JSON）
### TM-1（model_form=状态转移，共 1 处）
- TM-1.transitions[id=T2].guard：卡有效  →  卡有效且未过期
### TM-2（model_form=判定表，共 1 处）
- TM-2.rules[id=R5]：新增元素（内容见第 5 节全文）：id = R5

## 4. 因模型元素改动而波及的未改覆盖项（element_ids 命中本次被改元素 id）
- TCOV-2（本次被改且被它引用的元素：T2）

## 4b. 导出豁免专项核对清单（脚本按 a6962f86..021b8b81 基准比对生成，供语义判据 S2 逐项把关）
当前仍生效的豁免总数 0；其中本次区间新增豁免 0 项、豁免理由被修改 0 项、取消豁免 0 项。

### 本次区间新增豁免（必须逐项审）
- （本次区间无新增豁免）

### 本次区间豁免理由被修改（旧理由不能默认继承，必须重审）
- （本次区间无豁免理由修改）

### 全量覆盖项追溯索引（供交叉核对「该元素是否已被别处覆盖」：看 description、technique 与 element_ids 是否真对应）
- TCOV-1（状态转移测试，covered）：转换 T1：待机插卡进入已插卡  ← trace_refs: TM-1:T1
- TCOV-2（状态转移测试，covered）：转换 T2：已插卡密码正确进入已验证  ← trace_refs: TM-1:T2
- TCOV-3（状态转移测试，covered）：转换 T3：已验证超时退卡回待机  ← trace_refs: TM-1:T3
- TCOV-4（状态转移测试，covered）：转换 T4：已验证确认取款进入处理中  ← trace_refs: TM-1:T4
- TCOV-5（状态转移测试，covered）：转换 T5：处理中出钞完成回待机  ← trace_refs: TM-1:T5
- TCOV-6（判定表测试，covered）：规则 R1：未挂失且未超限额允许出钞  ← trace_refs: TM-2:R1
- TCOV-7（判定表测试，covered）：规则 R2：已挂失合并列拒绝（覆盖金额未超与超限额）  ← trace_refs: TM-2:R2
- TCOV-8（判定表测试，covered）：规则 R3：超单笔限额拒绝交易  ← trace_refs: TM-2:R3
- TCOV-9（分类树方法，covered）：小额（<=1000）在本行 ATM 组合  ← trace_refs: TM-3:L-AMT-S/L-CH-SELF
- TCOV-10（分类树方法，covered）：中额（1000-50000）在本行 ATM 组合  ← trace_refs: TM-3:L-AMT-M/L-CH-SELF
- TCOV-11（分类树方法，covered）：超限金额档（>50000）单独类别覆盖  ← trace_refs: TM-3:L-AMT-L
- TCOV-12（分类树方法，covered）：中额在跨行 ATM 组合  ← trace_refs: TM-3:L-AMT-M/L-CH-OTHER
- TCOV-13（等价类划分，covered）：有效等价类 EC-1：0 < 金额 ≤ 50000  ← trace_refs: TM-4:EC-1
- TCOV-14（等价类划分，covered）：无效等价类 EC-2：金额 ≤ 0  ← trace_refs: TM-4:EC-2
- TCOV-15（等价类划分，covered）：无效等价类 EC-3：金额 > 50000  ← trace_refs: TM-4:EC-3
- TCOV-16（组合测试，covered）：组合：本行 + 借记卡  ← trace_refs: TM-5:渠道=本行/卡种=借记卡
- TCOV-17（组合测试，covered）：组合：本行 + 信用卡  ← trace_refs: TM-5:渠道=本行/卡种=信用卡
- TCOV-18（组合测试，covered）：组合：跨行 + 借记卡  ← trace_refs: TM-5:渠道=跨行/卡种=借记卡
- TCOV-19（组合测试，covered）：组合：跨行 + 信用卡  ← trace_refs: TM-5:渠道=跨行/卡种=信用卡
- TCOV-20（边界值分析，covered）：下边界值 100 元可正常出钞  ← trace_refs: TM-6:B-MIN
- TCOV-21（边界值分析，infeasible）：下边界外一个步长值 0 元（物理不可构造）  ← trace_refs: TM-6:B-MIN
- TCOV-22（边界值分析，covered）：上边界值 50000 元可正常出钞  ← trace_refs: TM-6:B-MAX
- TCOV-23（边界值分析，covered）：上边界外一个步长值 50100 元拒绝交易  ← trace_refs: TM-6:B-MAX
- TCOV-24（场景测试，covered）：场景 SC-1（主场景）：正常取款主流程  ← trace_refs: TM-7:SC-1
- TCOV-25（场景测试，covered）：场景 SC-2（备选场景）：密码错误退卡  ← trace_refs: TM-7:SC-2
- TCOV-26（边界值分析，covered）：日累计下边界值 100 元可正常计入累计  ← trace_refs: TM-8:B-DAY-MIN
- TCOV-27（边界值分析，covered）：日累计上边界值 200000 元可正常出钞  ← trace_refs: TM-8:B-DAY-MAX
- TCOV-28（判定表测试，covered）：规则 R5：卡已挂失且金额未超限额拒绝交易  ← trace_refs: TM-2:R5

## 5. 范围内条目全文
### TM-1
```json
{
  "id": "TM-1",
  "english_name": "atm_session_state",
  "goal": "覆盖 ATM 会话的状态与转换",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "状态转移测试"
    ],
    "note": "按转换覆盖导出"
  },
  "model_form": "状态转移",
  "states": [
    "待机",
    "已插卡",
    "已验证",
    "处理中"
  ],
  "transitions": [
    {
      "id": "T1",
      "from": "待机",
      "event": "插卡",
      "guard": "",
      "to": "已插卡",
      "action": "读取卡信息"
    },
    {
      "id": "T2",
      "from": "已插卡",
      "event": "输入密码",
      "guard": "卡有效且未过期",
      "to": "已验证",
      "action": "显示菜单"
    },
    {
      "id": "T3",
      "from": "已验证",
      "event": "超时",
      "guard": "超过 60 秒未操作",
      "to": "待机",
      "action": "退卡并提示超时"
    },
    {
      "id": "T4",
      "from": "已验证",
      "event": "确认取款",
      "guard": "金额不超过可用余额",
      "to": "处理中",
      "action": "扣款并吐钞"
    },
    {
      "id": "T5",
      "from": "处理中",
      "event": "出钞完成",
      "guard": "",
      "to": "待机",
      "action": "退卡"
    }
  ]
}
```
### TP-1
```json
{
  "id": "TP-1",
  "english_name": "run_script_atm_cases",
  "goal": "跑可由脚本判结果的全部用例",
  "risk_level": "中",
  "executor": "脚本",
  "change_scope": "只读",
  "startup": "启动模拟器（ENV-1）",
  "ordered_tc_refs": [
    "TC-1",
    "TC-2",
    "TC-3",
    "TC-4",
    "TC-5",
    "TC-6",
    "TC-7",
    "TC-8",
    "TC-11",
    "TC-13",
    "TC-14",
    "TC-15",
    "TC-16",
    "TC-17",
    "TC-18",
    "TC-19",
    "TC-20",
    "TC-21",
    "TC-22",
    "TC-23",
    "TC-25",
    "TC-26",
    "TC-27"
  ],
  "relation": "先于 TP-2",
  "stop_condition": "非零退出即停",
  "env_refs": [
    "ENV-1"
  ],
  "data_refs": [
    "DATA-1"
  ],
  "tp_refs": [
    "TP-2"
  ]
}
```
### TM-2
```json
{
  "id": "TM-2",
  "english_name": "card_and_limit_rules",
  "goal": "覆盖卡状态与单笔限额的条件动作规则",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "判定表测试"
    ],
    "note": "可行规则一对一导出覆盖项；不可行规则只标在模型里"
  },
  "model_form": "判定表",
  "condition_stubs": [
    {
      "id": "C1",
      "name": "卡未挂失",
      "values": [
        "Y",
        "N"
      ]
    },
    {
      "id": "C2",
      "name": "卡已挂失",
      "values": [
        "Y",
        "N"
      ]
    },
    {
      "id": "C3",
      "name": "单笔金额未超限额",
      "values": [
        "Y",
        "N"
      ]
    }
  ],
  "action_stubs": [
    {
      "id": "A1",
      "name": "允许出钞"
    },
    {
      "id": "A2",
      "name": "拒绝交易并提示原因"
    }
  ],
  "rules": [
    {
      "id": "R1",
      "conditions": {
        "C1": "Y",
        "C2": "N",
        "C3": "Y"
      },
      "actions": {
        "A1": "Y",
        "A2": "N"
      },
      "infeasible": false,
      "infeasible_reason": "",
      "merged_note": ""
    },
    {
      "id": "R2",
      "conditions": {
        "C1": "N",
        "C2": "Y",
        "C3": "-"
      },
      "actions": {
        "A1": "N",
        "A2": "Y"
      },
      "infeasible": false,
      "infeasible_reason": "",
      "merged_note": "C3 写合并符「-」：卡已挂失时不论单笔金额是否超限额都拒绝，本条同时管 C3=Y 与 C3=N 两种组合"
    },
    {
      "id": "R3",
      "conditions": {
        "C1": "Y",
        "C2": "N",
        "C3": "N"
      },
      "actions": {
        "A1": "N",
        "A2": "Y"
      },
      "infeasible": false,
      "infeasible_reason": "",
      "merged_note": ""
    },
    {
      "id": "R4",
      "conditions": {
        "C1": "Y",
        "C2": "Y",
        "C3": "N"
      },
      "actions": {
        "A1": "-",
        "A2": "-"
      },
      "infeasible": true,
      "infeasible_reason": "同一张卡在同一时刻不可能既未挂失又已挂失，条件组合物理不可构造",
      "merged_note": ""
    },
    {
      "id": "R5",
      "conditions": {
        "C1": "N",
        "C2": "Y",
        "C3": "Y"
      },
      "actions": {
        "A1": "N",
        "A2": "Y"
      },
      "infeasible": false,
      "infeasible_reason": "",
      "merged_note": ""
    }
  ]
}
```
### TC-27
```json
{
  "id": "TC-27",
  "english_name": "case_new_r5",
  "goal": "规则 R5：卡已挂失且金额未超限额拒绝交易",
  "risk_level": "高",
  "preconditions": "环境就绪（ENV-1）",
  "input": "构造条件组合（DATA-1）",
  "expected": "拒绝交易并提示",
  "assertion_layer": "落在输出上",
  "data_refs": [
    "DATA-1"
  ],
  "env_refs": [
    "ENV-1"
  ],
  "pre_tc_refs": []
}
```
### TCOV-28
```json
{
  "id": "TCOV-28",
  "english_name": "cov_new_r5",
  "description": "规则 R5：卡已挂失且金额未超限额拒绝交易",
  "risk_level": "高",
  "technique": "判定表测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-2",
      "element_ids": [
        "R5"
      ]
    }
  ],
  "infeasible_reason": ""
}
```

## 5b. 测试项源码路径（派单「核对资料目录」，供语义判据 S5 按路径自行读取核对）
- （本次未传 --src-dir，即未提供测试项源码路径；按现行技能口径未提供时不强制查源码，只对照测试依据文档核对）

## 6. 脚本算的覆盖率（机械结果，子代理不重算，只核对不可行理由）
- 状态转移测试：T=5（清单 5 条，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 分类树方法：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 等价类划分：T=3（清单 3 条，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 组合测试：T=4（清单 4 条，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=5（清单 6 条，不可行剔除 1），N=5，C=100%（要求 100%）→ 达标
- 场景测试：T=2（清单 2 条，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标

## 7. 语义判据全文（模型兜底职责——脚本不判这些，子代理按下列判据审）

【脚本不管、交第 6 步复查子代理按语义判据审的清单（模型兜底职责）】
以下条目收不进固定规则（需要读懂业务语义或源码含义），脚本 check 一律不判、不报错；check 负责把审查所需材料（条目全文、引用关系、覆盖率数字、测试项源码路径清单）备齐：
- S1（不可行理由是否成立）：对覆盖项清单里每条 status=infeasible 的覆盖项，核对其 infeasible_reason 是否真能证明该覆盖项无法执行或无法被覆盖（如边界值不可行点、组合约束冲突是否物理成立）；抽查标了不可行剔除是否按项目口径在 DEC 补记。注意：脚本已查过「status 与 tc_refs/infeasible_reason 字段联动」和「T 扣除」，子代理不重查字段格式，只判理由真伪。
- S2（导出豁免理由是否成立——脚本查手续，模型查真伪）：check 只保证了「没引用的元素必须有非空 excluded_reason、豁免清单已打印、判定表可行规则与等价类不准用豁免跳过一对一」。你要按审查包第 4b 节逐项把关：① 理由类型正不正当——正当豁免是「该测试点已被另一条覆盖项/场景真实覆盖，不必重复导出」或「不在本期测试范围内且有明确依据」；「不重要」「不好构造」「懒得写用例」都不算正当理由；② 交叉核对「别处已覆盖」是否属实——若理由声称已被某个场景或覆盖项覆盖，必须去第 4b 节附的全量覆盖项索引（必要时查对应条目全文）核对那条覆盖项真的包含了这个元素的行为与预期（例如豁免理由说「超时退卡已由 SC-2 覆盖」，就要核对 SC-2 里有没有超时事件，不能只看字面像不像）；③ 豁免后风险有没有漏测——确认被豁免元素对应的业务风险在剩余覆盖项与用例里仍有人管，没有借豁免把整块应测需求删掉。审查范围：第 4b 节已按 git 区间列出「本次新增豁免」和「本次修改了理由的豁免」（首轮 START..HEAD 会自然覆盖全部豁免，复检 FIX_BASE..HEAD 只审本轮新增或改理由的，上一轮已审过的旧豁免不重复审）。
- S3（建模语义是否抓准需求与风险）：模型是否准确反映测试依据——状态集合与转移是否漏了关键业务路径、判定表条件桩/动作桩是否漏了关键原因与结果、分类树的分类是否互斥且穷尽风险维度、等价类划分条件是否合理、组合参数取值是否有代表性、边界区间是否对准规格、场景主/备选流是否覆盖真实业务交互。脚本已查完所有字段自洽与值域，子代理只判断「建出来的模型对不对、全不全」。
- S4（预期与依据一致、用例能判覆盖项）：每条 TC 的预期结果与测试依据是否一致；把这条 TC 放在对应 TCOV 上执行，预期能否真的判出该 TCOV 通过或失败。
- S5（模型数值/口径与测试依据及测试项源码一致）：对照测试依据文档与本包第 5b 节列出的「测试项源码路径」（按路径自行 Read/Grep；若未提供源码路径则只对照测试依据文档核对），核对模型里写明的边界上下限、条件取值、限额数值与源码实际定义是否一致（例如源码中 SINGLE_LIMIT 已改为 80000，而模型边界 max 仍写 50000，即判不符）。脚本 check 不读取源码判数值对错；本条只判数值与口径是否一致，「只改源码未改 JSON 时把哪些模型拉进审查范围」由派单范围决定（连带规则归票 03/04 定）。
- S6（覆盖项→模型追溯关系在业务上成立）：每条覆盖项的 trace_refs（tm_ref + element_ids）指到的模型元素，在业务含义上是否真的是这条覆盖项所测的那个转换/规则/类别/等价类/边界/场景；判定表合并列 merged_note 写的「管哪几种组合」在业务上是否准确（脚本已查非空）。
