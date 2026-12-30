# 审查包（git 版本链区间）
- 区间：`46387e36..ae14d0e5`；条目内容取自 `git show <REV>:...`，不看未提交工作区改动。

## 1. 区间 git log、diff --stat 与 git diff
```text
ae14d0e REV-2a：复检修订（新增 DEC-5，旧模型决策未动）
021b8b8 REV-1：改 T2 guard 并新增判定表规则 R5
a6962f8 BASE：第 5 步末初稿（8 模型 27 覆盖项）

design-out/Decision Basis.json                |   46 +
 design-out/Test Case Specification.json       | 1145 +++++++++++++++++++++++++
 design-out/Test Data Requirements.json        |   10 +
 design-out/Test Environment Requirements.json |   10 +
 design-out/Test Model Specification.json      |  504 +++++++++++
 design-out/Test Procedure Specification.json  |   87 ++
 6 files changed, 1802 insertions(+)
```

```diff
diff --git a/design-out/Decision Basis.json b/design-out/Decision Basis.json
new file mode 100644
index 0000000..55c9038
--- /dev/null
+++ b/design-out/Decision Basis.json	
@@ -0,0 +1,46 @@
+{
+  "user_decisions": [
+    {
+      "id": "DEC-1",
+      "step": "第 0 步",
+      "decision": "本期只测取款主流程与限额",
+      "alternatives": "含转账与改密",
+      "rationale": "用户限定本期范围",
+      "source": "用户给的"
+    }
+  ],
+  "model_decisions": [
+    {
+      "id": "DEC-2",
+      "step": "第 2 步",
+      "decision": "会话模型用状态转移",
+      "alternatives": "纯场景串联",
+      "rationale": "会话状态明确、转换数少可列全",
+      "source": "从测试项推的"
+    },
+    {
+      "id": "DEC-3",
+      "step": "第 3 步",
+      "decision": "判定表不可行规则 R4 只在模型标注，不导出覆盖项",
+      "alternatives": "导出后再标不可行",
+      "rationale": "覆盖率与完成准则规定判定表不可行规则不算覆盖项",
+      "source": "技能定的"
+    },
+    {
+      "id": "DEC-4",
+      "step": "第 2 步",
+      "decision": "限额上下限写进边界值模型字段，源码出处记入 model_trace",
+      "alternatives": "模型只存参数名索引、数值留在源码里不抄进模型",
+      "rationale": "覆盖项须追溯到模型内具体边界值，脚本按模型字段对账、审查模型按源码路径核对数值",
+      "source": "从测试项推的"
+    },
+    {
+      "id": "DEC-5",
+      "step": "第 5 步",
+      "decision": "补充 R5 后维持判定表全覆盖",
+      "alternatives": "不补 R5",
+      "rationale": "R5 为独立可行规则组合",
+      "source": "从测试项推的"
+    }
+  ]
+}
diff --git a/design-out/Test Case Specification.json b/design-out/Test Case Specification.json
new file mode 100644
index 0000000..9d8fa0f
--- /dev/null
+++ b/design-out/Test Case Specification.json	
@@ -0,0 +1,1145 @@
+{
+  "coverage_items": [
+    {
+      "id": "TCOV-1",
+      "english_name": "cov_01",
+      "description": "转换 T1：待机插卡进入已插卡",
+      "risk_level": "中",
+      "technique": "状态转移测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-1",
+          "element_ids": [
+            "T1"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-2",
+      "english_name": "cov_02",
+      "description": "转换 T2：已插卡密码正确进入已验证",
+      "risk_level": "中",
+      "technique": "状态转移测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-1",
+          "element_ids": [
+            "T2"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-3",
+      "english_name": "cov_03",
+      "description": "转换 T3：已验证超时退卡回待机",
+      "risk_level": "中",
+      "technique": "状态转移测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-1",
+          "element_ids": [
+            "T3"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-4",
+      "english_name": "cov_04",
+      "description": "转换 T4：已验证确认取款进入处理中",
+      "risk_level": "中",
+      "technique": "状态转移测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-1",
+          "element_ids": [
+            "T4"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-5",
+      "english_name": "cov_05",
+      "description": "转换 T5：处理中出钞完成回待机",
+      "risk_level": "中",
+      "technique": "状态转移测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-1",
+          "element_ids": [
+            "T5"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-6",
+      "english_name": "cov_06",
+      "description": "规则 R1：未挂失且未超限额允许出钞",
+      "risk_level": "中",
+      "technique": "判定表测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-2",
+          "element_ids": [
+            "R1"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-7",
+      "english_name": "cov_07",
+      "description": "规则 R2：已挂失合并列拒绝（覆盖金额未超与超限额）",
+      "risk_level": "中",
+      "technique": "判定表测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-2",
+          "element_ids": [
+            "R2"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-8",
+      "english_name": "cov_08",
+      "description": "规则 R3：超单笔限额拒绝交易",
+      "risk_level": "中",
+      "technique": "判定表测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-2",
+          "element_ids": [
+            "R3"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-9",
+      "english_name": "cov_09",
+      "description": "小额（<=1000）在本行 ATM 组合",
+      "risk_level": "中",
+      "technique": "分类树方法",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-3",
+          "element_ids": [
+            "L-AMT-S",
+            "L-CH-SELF"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-10",
+      "english_name": "cov_10",
+      "description": "中额（1000-50000）在本行 ATM 组合",
+      "risk_level": "中",
+      "technique": "分类树方法",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-3",
+          "element_ids": [
+            "L-AMT-M",
+            "L-CH-SELF"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-11",
+      "english_name": "cov_11",
+      "description": "超限金额档（>50000）单独类别覆盖",
+      "risk_level": "中",
+      "technique": "分类树方法",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-3",
+          "element_ids": [
+            "L-AMT-L"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-12",
+      "english_name": "cov_12",
+      "description": "中额在跨行 ATM 组合",
+      "risk_level": "中",
+      "technique": "分类树方法",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-3",
+          "element_ids": [
+            "L-AMT-M",
+            "L-CH-OTHER"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-13",
+      "english_name": "cov_13",
+      "description": "有效等价类 EC-1：0 < 金额 ≤ 50000",
+      "risk_level": "中",
+      "technique": "等价类划分",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-4",
+          "element_ids": [
+            "EC-1"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-14",
+      "english_name": "cov_14",
+      "description": "无效等价类 EC-2：金额 ≤ 0",
+      "risk_level": "中",
+      "technique": "等价类划分",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-4",
+          "element_ids": [
+            "EC-2"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-15",
+      "english_name": "cov_15",
+      "description": "无效等价类 EC-3：金额 > 50000",
+      "risk_level": "中",
+      "technique": "等价类划分",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-4",
+          "element_ids": [
+            "EC-3"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-16",
+      "english_name": "cov_16",
+      "description": "组合：本行 + 借记卡",
+      "risk_level": "中",
+      "technique": "组合测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-5",
+          "element_ids": [
+            "渠道=本行",
+            "卡种=借记卡"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-17",
+      "english_name": "cov_17",
+      "description": "组合：本行 + 信用卡",
+      "risk_level": "中",
+      "technique": "组合测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-5",
+          "element_ids": [
+            "渠道=本行",
+            "卡种=信用卡"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-18",
+      "english_name": "cov_18",
+      "description": "组合：跨行 + 借记卡",
+      "risk_level": "中",
+      "technique": "组合测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-5",
+          "element_ids": [
+            "渠道=跨行",
+            "卡种=借记卡"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-19",
+      "english_name": "cov_19",
+      "description": "组合：跨行 + 信用卡",
+      "risk_level": "中",
+      "technique": "组合测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-5",
+          "element_ids": [
+            "渠道=跨行",
+            "卡种=信用卡"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-20",
+      "english_name": "cov_20",
+      "description": "下边界值 100 元可正常出钞",
+      "risk_level": "中",
+      "technique": "边界值分析",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-6",
+          "element_ids": [
+            "B-MIN"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-21",
+      "english_name": "cov_21",
+      "description": "下边界外一个步长值 0 元（物理不可构造）",
+      "risk_level": "中",
+      "technique": "边界值分析",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-6",
+          "element_ids": [
+            "B-MIN"
+          ]
+        }
+      ],
+      "infeasible_reason": "二值下边界外增量为 100-100=0 元，ATM 最小出钞面额单位为 100 元，构造不出 0 元出钞动作"
+    },
+    {
+      "id": "TCOV-22",
+      "english_name": "cov_22",
+      "description": "上边界值 50000 元可正常出钞",
+      "risk_level": "中",
+      "technique": "边界值分析",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-6",
+          "element_ids": [
+            "B-MAX"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-23",
+      "english_name": "cov_23",
+      "description": "上边界外一个步长值 50100 元拒绝交易",
+      "risk_level": "中",
+      "technique": "边界值分析",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-6",
+          "element_ids": [
+            "B-MAX"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-24",
+      "english_name": "cov_24",
+      "description": "场景 SC-1（主场景）：正常取款主流程",
+      "risk_level": "中",
+      "technique": "场景测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-7",
+          "element_ids": [
+            "SC-1"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-25",
+      "english_name": "cov_25",
+      "description": "场景 SC-2（备选场景）：密码错误退卡",
+      "risk_level": "中",
+      "technique": "场景测试",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-7",
+          "element_ids": [
+            "SC-2"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-26",
+      "english_name": "cov_26",
+      "description": "日累计下边界值 100 元可正常计入累计",
+      "risk_level": "中",
+      "technique": "边界值分析",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-8",
+          "element_ids": [
+            "B-DAY-MIN"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-27",
+      "english_name": "cov_27",
+      "description": "日累计上边界值 200000 元可正常出钞",
+      "risk_level": "中",
+      "technique": "边界值分析",
+      "variant": "",
+      "trace_refs": [
+        {
+          "tm_ref": "TM-8",
+          "element_ids": [
+            "B-DAY-MAX"
+          ]
+        }
+      ],
+      "infeasible_reason": ""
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
+    }
+  ],
+  "cases": [
+    {
+      "id": "TC-1",
+      "english_name": "case_01",
+      "goal": "验证：转换 T1：待机插卡进入已插卡",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：转换 T1：待机插卡进入已插卡",
+      "expected": "输出符合「转换 T1：待机插卡进入已插卡」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-2",
+      "english_name": "case_02",
+      "goal": "验证：转换 T2：已插卡密码正确进入已验证",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：转换 T2：已插卡密码正确进入已验证",
+      "expected": "输出符合「转换 T2：已插卡密码正确进入已验证」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-3",
+      "english_name": "case_03",
+      "goal": "验证：转换 T3：已验证超时退卡回待机",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：转换 T3：已验证超时退卡回待机",
+      "expected": "输出符合「转换 T3：已验证超时退卡回待机」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-4",
+      "english_name": "case_04",
+      "goal": "验证：转换 T4：已验证确认取款进入处理中",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：转换 T4：已验证确认取款进入处理中",
+      "expected": "输出符合「转换 T4：已验证确认取款进入处理中」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-5",
+      "english_name": "case_05",
+      "goal": "验证：转换 T5：处理中出钞完成回待机",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：转换 T5：处理中出钞完成回待机",
+      "expected": "输出符合「转换 T5：处理中出钞完成回待机」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-6",
+      "english_name": "case_06",
+      "goal": "验证：规则 R1：未挂失且未超限额允许出钞",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：规则 R1：未挂失且未超限额允许出钞",
+      "expected": "输出符合「规则 R1：未挂失且未超限额允许出钞」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-7",
+      "english_name": "case_07",
+      "goal": "验证：规则 R2：已挂失合并列拒绝（覆盖金额未超与超限额）",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：规则 R2：已挂失合并列拒绝（覆盖金额未超与超限额）",
+      "expected": "输出符合「规则 R2：已挂失合并列拒绝（覆盖金额未超与超限额）」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-8",
+      "english_name": "case_08",
+      "goal": "验证：规则 R3：超单笔限额拒绝交易",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：规则 R3：超单笔限额拒绝交易",
+      "expected": "输出符合「规则 R3：超单笔限额拒绝交易」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-9",
+      "english_name": "case_09",
+      "goal": "验证：小额（<=1000）在本行 ATM 组合",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：小额（<=1000）在本行 ATM 组合",
+      "expected": "输出符合「小额（<=1000）在本行 ATM 组合」的业务规则",
+      "assertion_layer": "要读执行过程",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-10",
+      "english_name": "case_10",
+      "goal": "验证：中额（1000-50000）在本行 ATM 组合",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：中额（1000-50000）在本行 ATM 组合",
+      "expected": "输出符合「中额（1000-50000）在本行 ATM 组合」的业务规则",
+      "assertion_layer": "要读执行过程",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-11",
+      "english_name": "case_11",
+      "goal": "验证：超限金额档（>50000）单独类别覆盖",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：超限金额档（>50000）单独类别覆盖",
+      "expected": "输出符合「超限金额档（>50000）单独类别覆盖」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-12",
+      "english_name": "case_12",
+      "goal": "验证：中额在跨行 ATM 组合",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：中额在跨行 ATM 组合",
+      "expected": "输出符合「中额在跨行 ATM 组合」的业务规则",
+      "assertion_layer": "要读执行过程",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-13",
+      "english_name": "case_13",
+      "goal": "验证：有效等价类 EC-1：0 < 金额 ≤ 50000",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：有效等价类 EC-1：0 < 金额 ≤ 50000",
+      "expected": "输出符合「有效等价类 EC-1：0 < 金额 ≤ 50000」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-14",
+      "english_name": "case_14",
+      "goal": "验证：无效等价类 EC-2：金额 ≤ 0",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：无效等价类 EC-2：金额 ≤ 0",
+      "expected": "输出符合「无效等价类 EC-2：金额 ≤ 0」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-15",
+      "english_name": "case_15",
+      "goal": "验证：无效等价类 EC-3：金额 > 50000",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：无效等价类 EC-3：金额 > 50000",
+      "expected": "输出符合「无效等价类 EC-3：金额 > 50000」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-16",
+      "english_name": "case_16",
+      "goal": "验证：组合：本行 + 借记卡",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：组合：本行 + 借记卡",
+      "expected": "输出符合「组合：本行 + 借记卡」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-17",
+      "english_name": "case_17",
+      "goal": "验证：组合：本行 + 信用卡",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：组合：本行 + 信用卡",
+      "expected": "输出符合「组合：本行 + 信用卡」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-18",
+      "english_name": "case_18",
+      "goal": "验证：组合：跨行 + 借记卡",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：组合：跨行 + 借记卡",
+      "expected": "输出符合「组合：跨行 + 借记卡」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-19",
+      "english_name": "case_19",
+      "goal": "验证：组合：跨行 + 信用卡",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：组合：跨行 + 信用卡",
+      "expected": "输出符合「组合：跨行 + 信用卡」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-20",
+      "english_name": "case_20",
+      "goal": "验证：下边界值 100 元可正常出钞",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：下边界值 100 元可正常出钞",
+      "expected": "输出符合「下边界值 100 元可正常出钞」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-21",
+      "english_name": "case_21",
+      "goal": "验证：上边界值 50000 元可正常出钞",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：上边界值 50000 元可正常出钞",
+      "expected": "输出符合「上边界值 50000 元可正常出钞」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-22",
+      "english_name": "case_22",
+      "goal": "验证：上边界外一个步长值 50100 元拒绝交易",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：上边界外一个步长值 50100 元拒绝交易",
+      "expected": "输出符合「上边界外一个步长值 50100 元拒绝交易」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-23",
+      "english_name": "case_23",
+      "goal": "验证：场景 SC-1（主场景）：正常取款主流程",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：场景 SC-1（主场景）：正常取款主流程",
+      "expected": "输出符合「场景 SC-1（主场景）：正常取款主流程」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-24",
+      "english_name": "case_24",
+      "goal": "验证：场景 SC-2（备选场景）：密码错误退卡",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：场景 SC-2（备选场景）：密码错误退卡",
+      "expected": "输出符合「场景 SC-2（备选场景）：密码错误退卡」的业务规则",
+      "assertion_layer": "要读执行过程",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-25",
+      "english_name": "case_25",
+      "goal": "验证：日累计下边界值 100 元可正常计入累计",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：日累计下边界值 100 元可正常计入累计",
+      "expected": "输出符合「日累计下边界值 100 元可正常计入累计」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-26",
+      "english_name": "case_26",
+      "goal": "验证：日累计上边界值 200000 元可正常出钞",
+      "risk_level": "中",
+      "preconditions": "ATM 测试环境就绪（ENV-1）",
+      "input": "使用测试卡 DATA-1 执行：日累计上边界值 200000 元可正常出钞",
+      "expected": "输出符合「日累计上边界值 200000 元可正常出钞」的业务规则",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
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
+    }
+  ],
+  "common_preconditions": "ATM 模拟器处于干净初始状态，测试卡账户余额充足。",
+  "coverage_map": [
+    {
+      "tcov": "TCOV-1",
+      "status": "covered",
+      "tc_refs": [
+        "TC-1"
+      ]
+    },
+    {
+      "tcov": "TCOV-2",
+      "status": "covered",
+      "tc_refs": [
+        "TC-2"
+      ]
+    },
+    {
+      "tcov": "TCOV-3",
+      "status": "covered",
+      "tc_refs": [
+        "TC-3"
+      ]
+    },
+    {
+      "tcov": "TCOV-4",
+      "status": "covered",
+      "tc_refs": [
+        "TC-4"
+      ]
+    },
+    {
+      "tcov": "TCOV-5",
+      "status": "covered",
+      "tc_refs": [
+        "TC-5"
+      ]
+    },
+    {
+      "tcov": "TCOV-6",
+      "status": "covered",
+      "tc_refs": [
+        "TC-6"
+      ]
+    },
+    {
+      "tcov": "TCOV-7",
+      "status": "covered",
+      "tc_refs": [
+        "TC-7"
+      ]
+    },
+    {
+      "tcov": "TCOV-8",
+      "status": "covered",
+      "tc_refs": [
+        "TC-8"
+      ]
+    },
+    {
+      "tcov": "TCOV-9",
+      "status": "covered",
+      "tc_refs": [
+        "TC-9"
+      ]
+    },
+    {
+      "tcov": "TCOV-10",
+      "status": "covered",
+      "tc_refs": [
+        "TC-10"
+      ]
+    },
+    {
+      "tcov": "TCOV-11",
+      "status": "covered",
+      "tc_refs": [
+        "TC-11"
+      ]
+    },
+    {
+      "tcov": "TCOV-12",
+      "status": "covered",
+      "tc_refs": [
+        "TC-12"
+      ]
+    },
+    {
+      "tcov": "TCOV-13",
+      "status": "covered",
+      "tc_refs": [
+        "TC-13"
+      ]
+    },
+    {
+      "tcov": "TCOV-14",
+      "status": "covered",
+      "tc_refs": [
+        "TC-14"
+      ]
+    },
+    {
+      "tcov": "TCOV-15",
+      "status": "covered",
+      "tc_refs": [
+        "TC-15"
+      ]
+    },
+    {
+      "tcov": "TCOV-16",
+      "status": "covered",
+      "tc_refs": [
+        "TC-16"
+      ]
+    },
+    {
+      "tcov": "TCOV-17",
+      "status": "covered",
+      "tc_refs": [
+        "TC-17"
+      ]
+    },
+    {
+      "tcov": "TCOV-18",
+      "status": "covered",
+      "tc_refs": [
+        "TC-18"
+      ]
+    },
+    {
+      "tcov": "TCOV-19",
+      "status": "covered",
+      "tc_refs": [
+        "TC-19"
+      ]
+    },
+    {
+      "tcov": "TCOV-20",
+      "status": "covered",
+      "tc_refs": [
+        "TC-20"
+      ]
+    },
+    {
+      "tcov": "TCOV-21",
+      "status": "infeasible",
+      "tc_refs": []
+    },
+    {
+      "tcov": "TCOV-22",
+      "status": "covered",
+      "tc_refs": [
+        "TC-21"
+      ]
+    },
+    {
+      "tcov": "TCOV-23",
+      "status": "covered",
+      "tc_refs": [
+        "TC-22"
+      ]
+    },
+    {
+      "tcov": "TCOV-24",
+      "status": "covered",
+      "tc_refs": [
+        "TC-23"
+      ]
+    },
+    {
+      "tcov": "TCOV-25",
+      "status": "covered",
+      "tc_refs": [
+        "TC-24"
+      ]
+    },
+    {
+      "tcov": "TCOV-26",
+      "status": "covered",
+      "tc_refs": [
+        "TC-25"
+      ]
+    },
+    {
+      "tcov": "TCOV-27",
+      "status": "covered",
+      "tc_refs": [
+        "TC-26"
+      ]
+    },
+    {
+      "tcov": "TCOV-28",
+      "status": "covered",
+      "tc_refs": [
+        "TC-27"
+      ]
+    }
+  ]
+}
diff --git a/design-out/Test Data Requirements.json b/design-out/Test Data Requirements.json
new file mode 100644
index 0000000..291302f
--- /dev/null
+++ b/design-out/Test Data Requirements.json	
@@ -0,0 +1,10 @@
+{
+  "data_items": [
+    {
+      "id": "DATA-1",
+      "english_name": "test_card",
+      "description": "未挂失测试卡",
+      "reset_requirement": "用例间恢复余额"
+    }
+  ]
+}
diff --git a/design-out/Test Environment Requirements.json b/design-out/Test Environment Requirements.json
new file mode 100644
index 0000000..91c4a4b
--- /dev/null
+++ b/design-out/Test Environment Requirements.json	
@@ -0,0 +1,10 @@
+{
+  "environment_items": [
+    {
+      "id": "ENV-1",
+      "english_name": "atm_simulator",
+      "item_name": "ATM 模拟器环境",
+      "description": "Python 3.13 模拟器可运行"
+    }
+  ]
+}
diff --git a/design-out/Test Model Specification.json b/design-out/Test Model Specification.json
new file mode 100644
index 0000000..98bbcd7
--- /dev/null
+++ b/design-out/Test Model Specification.json	
@@ -0,0 +1,504 @@
+{
+  "models": [
+    {
+      "id": "TM-1",
+      "english_name": "atm_session_state",
+      "goal": "覆盖 ATM 会话的状态与转换",
+      "risk_level": "高",
+      "strategy": {
+        "techniques": [
+          "状态转移测试"
+        ],
+        "note": "按转换覆盖导出"
+      },
+      "model_form": "状态转移",
+      "states": [
+        "待机",
+        "已插卡",
+        "已验证",
+        "处理中"
+      ],
+      "transitions": [
+        {
+          "id": "T1",
+          "from": "待机",
+          "event": "插卡",
+          "guard": "",
+          "to": "已插卡",
+          "action": "读取卡信息"
+        },
+        {
+          "id": "T2",
+          "from": "已插卡",
+          "event": "输入密码",
+          "guard": "卡有效且未过期",
+          "to": "已验证",
+          "action": "显示菜单"
+        },
+        {
+          "id": "T3",
+          "from": "已验证",
+          "event": "超时",
+          "guard": "超过 60 秒未操作",
+          "to": "待机",
+          "action": "退卡并提示超时"
+        },
+        {
+          "id": "T4",
+          "from": "已验证",
+          "event": "确认取款",
+          "guard": "金额不超过可用余额",
+          "to": "处理中",
+          "action": "扣款并吐钞"
+        },
+        {
+          "id": "T5",
+          "from": "处理中",
+          "event": "出钞完成",
+          "guard": "",
+          "to": "待机",
+          "action": "退卡"
+        }
+      ]
+    },
+    {
+      "id": "TM-2",
+      "english_name": "card_and_limit_rules",
+      "goal": "覆盖卡状态与单笔限额的条件动作规则",
+      "risk_level": "高",
+      "strategy": {
+        "techniques": [
+          "判定表测试"
+        ],
+        "note": "可行规则一对一导出覆盖项；不可行规则只标在模型里"
+      },
+      "model_form": "判定表",
+      "condition_stubs": [
+        {
+          "id": "C1",
+          "name": "卡未挂失",
+          "values": [
+            "Y",
+            "N"
+          ]
+        },
+        {
+          "id": "C2",
+          "name": "卡已挂失",
+          "values": [
+            "Y",
+            "N"
+          ]
+        },
+        {
+          "id": "C3",
+          "name": "单笔金额未超限额",
+          "values": [
+            "Y",
+            "N"
+          ]
+        }
+      ],
+      "action_stubs": [
+        {
+          "id": "A1",
+          "name": "允许出钞"
+        },
+        {
+          "id": "A2",
+          "name": "拒绝交易并提示原因"
+        }
+      ],
+      "rules": [
+        {
+          "id": "R1",
+          "conditions": {
+            "C1": "Y",
+            "C2": "N",
+            "C3": "Y"
+          },
+          "actions": {
+            "A1": "Y",
+            "A2": "N"
+          },
+          "infeasible": false,
+          "infeasible_reason": "",
+          "merged_note": ""
+        },
+        {
+          "id": "R2",
+          "conditions": {
+            "C1": "N",
+            "C2": "Y",
+            "C3": "-"
+          },
+          "actions": {
+            "A1": "N",
+            "A2": "Y"
+          },
+          "infeasible": false,
+          "infeasible_reason": "",
+          "merged_note": "C3 写合并符「-」：卡已挂失时不论单笔金额是否超限额都拒绝，本条同时管 C3=Y 与 C3=N 两种组合"
+        },
+        {
+          "id": "R3",
+          "conditions": {
+            "C1": "Y",
+            "C2": "N",
+            "C3": "N"
+          },
+          "actions": {
+            "A1": "N",
+            "A2": "Y"
+          },
+          "infeasible": false,
+          "infeasible_reason": "",
+          "merged_note": ""
+        },
+        {
+          "id": "R4",
+          "conditions": {
+            "C1": "Y",
+            "C2": "Y",
+            "C3": "N"
+          },
+          "actions": {
+            "A1": "-",
+            "A2": "-"
+          },
+          "infeasible": true,
+          "infeasible_reason": "同一张卡在同一时刻不可能既未挂失又已挂失，条件组合物理不可构造",
+          "merged_note": ""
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
+        }
+      ]
+    },
+    {
+      "id": "TM-3",
+      "english_name": "withdraw_input_tree",
+      "goal": "按金额档与渠道划分取款输入分类",
+      "risk_level": "中",
+      "strategy": {
+        "techniques": [
+          "分类树方法"
+        ],
+        "note": "覆盖项取类别组合引用叶子 id"
+      },
+      "model_form": "分类树",
+      "tree": {
+        "id": "ROOT",
+        "label": "取款请求输入",
+        "children": [
+          {
+            "id": "CAT-AMT",
+            "label": "金额档",
+            "children": [
+              {
+                "id": "L-AMT-S",
+                "label": "小额（<=1000）",
+                "children": []
+              },
+              {
+                "id": "L-AMT-M",
+                "label": "中额（1000-50000）",
+                "children": []
+              },
+              {
+                "id": "L-AMT-L",
+                "label": "超限（>50000）",
+                "children": []
+              }
+            ]
+          },
+          {
+            "id": "CAT-CH",
+            "label": "渠道",
+            "children": [
+              {
+                "id": "L-CH-SELF",
+                "label": "本行 ATM",
+                "children": []
+              },
+              {
+                "id": "L-CH-OTHER",
+                "label": "跨行 ATM",
+                "children": []
+              }
+            ]
+          }
+        ]
+      }
+    },
+    {
+      "id": "TM-4",
+      "english_name": "withdraw_amount_eqclass",
+      "goal": "划分取款金额的输入等价类",
+      "risk_level": "高",
+      "strategy": {
+        "techniques": [
+          "等价类划分"
+        ],
+        "note": "每个等价类一对一导出一条覆盖项"
+      },
+      "model_form": "等价类",
+      "classes": [
+        {
+          "id": "EC-1",
+          "stage": "输入处理",
+          "group": "取款金额",
+          "kind": "有效",
+          "condition": "0 < 金额 ≤ 50000"
+        },
+        {
+          "id": "EC-2",
+          "stage": "输入处理",
+          "group": "取款金额",
+          "kind": "无效",
+          "condition": "金额 ≤ 0（零或负数）"
+        },
+        {
+          "id": "EC-3",
+          "stage": "输入处理",
+          "group": "取款金额",
+          "kind": "无效",
+          "condition": "金额 > 50000（超单笔限额）"
+        }
+      ]
+    },
+    {
+      "id": "TM-5",
+      "english_name": "channel_card_combo",
+      "goal": "覆盖渠道与卡种的取值组合",
+      "risk_level": "中",
+      "strategy": {
+        "techniques": [
+          "组合测试"
+        ],
+        "note": "完全组合档位"
+      },
+      "model_form": "组合",
+      "strength": "完全组合",
+      "parameters": [
+        {
+          "id": "P1",
+          "name": "渠道",
+          "values": [
+            "本行",
+            "跨行"
+          ]
+        },
+        {
+          "id": "P2",
+          "name": "卡种",
+          "values": [
+            "借记卡",
+            "信用卡"
+          ]
+        }
+      ],
+      "constraints": []
+    },
+    {
+      "id": "TM-6",
+      "english_name": "amount_boundary_model",
+      "goal": "按二值边界识别单笔取款金额边界",
+      "risk_level": "高",
+      "strategy": {
+        "techniques": [
+          "边界值分析"
+        ],
+        "note": "二值边界方法；不可行边界值留在覆盖项清单里从 T 扣除"
+      },
+      "model_form": "边界值",
+      "boundary_method": "二值边界",
+      "classes": [
+        {
+          "id": "R-AMT",
+          "name": "单笔取款金额（元）",
+          "min": 100,
+          "max": 50000,
+          "step": 100
+        }
+      ],
+      "boundaries": [
+        {
+          "id": "B-MIN",
+          "class_id": "R-AMT",
+          "side": "lower",
+          "value": 100
+        },
+        {
+          "id": "B-MAX",
+          "class_id": "R-AMT",
+          "side": "upper",
+          "value": 50000
+        }
+      ]
+    },
+    {
+      "id": "TM-7",
+      "english_name": "withdraw_usecase_flow",
+      "goal": "覆盖用户与 ATM 交互的主场景与备选场景",
+      "risk_level": "高",
+      "strategy": {
+        "techniques": [
+          "场景测试"
+        ],
+        "note": "主场景与备选场景全覆盖"
+      },
+      "model_form": "场景",
+      "actors": [
+        {
+          "id": "U",
+          "name": "用户"
+        },
+        {
+          "id": "S",
+          "name": "ATM 系统"
+        }
+      ],
+      "steps": [
+        {
+          "id": "U1",
+          "actor": "U",
+          "action": "插入银行卡"
+        },
+        {
+          "id": "S1",
+          "actor": "S",
+          "action": "读取卡并提示输入密码"
+        },
+        {
+          "id": "U2",
+          "actor": "U",
+          "action": "输入密码"
+        },
+        {
+          "id": "S2",
+          "actor": "S",
+          "action": "验证密码通过并显示菜单"
+        },
+        {
+          "id": "S3",
+          "actor": "S",
+          "action": "提示密码错误并退卡"
+        },
+        {
+          "id": "U3",
+          "actor": "U",
+          "action": "输入取款金额并确认"
+        },
+        {
+          "id": "S4",
+          "actor": "S",
+          "action": "扣款、出钞并退卡"
+        }
+      ],
+      "scenarios": [
+        {
+          "id": "SC-1",
+          "kind": "主场景",
+          "title": "正常取款主流程",
+          "step_ids": [
+            "U1",
+            "S1",
+            "U2",
+            "S2",
+            "U3",
+            "S4"
+          ]
+        },
+        {
+          "id": "SC-2",
+          "kind": "备选场景",
+          "title": "密码错误退卡",
+          "step_ids": [
+            "U1",
+            "S1",
+            "U2",
+            "S3"
+          ]
+        }
+      ]
+    },
+    {
+      "id": "TM-8",
+      "english_name": "daily_limit_boundary",
+      "goal": "按二值边界识别日累计取款金额边界",
+      "risk_level": "中",
+      "strategy": {
+        "techniques": [
+          "边界值分析"
+        ],
+        "note": "日累计限额上下限写进模型字段，源码出处记入 model_trace"
+      },
+      "model_form": "边界值",
+      "boundary_method": "二值边界",
+      "classes": [
+        {
+          "id": "R-DAY",
+          "name": "日累计取款金额（元）",
+          "min": 100,
+          "max": 200000,
+          "step": 100
+        }
+      ],
+      "boundaries": [
+        {
+          "id": "B-DAY-MIN",
+          "class_id": "R-DAY",
+          "side": "lower",
+          "value": 100
+        },
+        {
+          "id": "B-DAY-MAX",
+          "class_id": "R-DAY",
+          "side": "upper",
+          "value": 200000
+        }
+      ]
+    }
+  ],
+  "model_trace": [
+    {
+      "basis": "需求 REQ-ATM-01 会话流转",
+      "tm_refs": [
+        "TM-1"
+      ],
+      "note": ""
+    },
+    {
+      "basis": "需求 REQ-ATM-02 卡状态与限额规则",
+      "tm_refs": [
+        "TM-2",
+        "TM-8"
+      ],
+      "note": "TM-8 的日累计上下限 100/200000 元取自源码 limit_rules.py 中 DAILY_LIMIT=200000 等常量定义（供人阅读核对，脚本不据此自动拉范围）"
+    },
+    {
+      "basis": "需求 REQ-ATM-03 金额、渠道与交互流程",
+      "tm_refs": [
+        "TM-3",
+        "TM-4",
+        "TM-5",
+        "TM-6",
+        "TM-7"
+      ],
+      "note": ""
+    }
+  ]
+}
diff --git a/design-out/Test Procedure Specification.json b/design-out/Test Procedure Specification.json
new file mode 100644
index 0000000..4b8906a
--- /dev/null
+++ b/design-out/Test Procedure Specification.json	
@@ -0,0 +1,87 @@
+{
+  "procedures": [
+    {
+      "id": "TP-1",
+      "english_name": "run_script_atm_cases",
+      "goal": "跑可由脚本判结果的全部用例",
+      "risk_level": "中",
+      "executor": "脚本",
+      "change_scope": "只读",
+      "startup": "启动模拟器（ENV-1）",
+      "ordered_tc_refs": [
+        "TC-1",
+        "TC-2",
+        "TC-3",
+        "TC-4",
+        "TC-5",
+        "TC-6",
+        "TC-7",
+        "TC-8",
+        "TC-11",
+        "TC-13",
+        "TC-14",
+        "TC-15",
+        "TC-16",
+        "TC-17",
+        "TC-18",
+        "TC-19",
+        "TC-20",
+        "TC-21",
+        "TC-22",
+        "TC-23",
+        "TC-25",
+        "TC-26",
+        "TC-27"
+      ],
+      "relation": "先于 TP-2",
+      "stop_condition": "非零退出即停",
+      "env_refs": [
+        "ENV-1"
+      ],
+      "data_refs": [
+        "DATA-1"
+      ],
+      "tp_refs": [
+        "TP-2"
+      ]
+    },
+    {
+      "id": "TP-2",
+      "english_name": "run_process_atm_cases",
+      "goal": "跑需读界面执行过程的用例",
+      "risk_level": "中",
+      "executor": "子代理",
+      "change_scope": "只读",
+      "startup": "准备干净环境（ENV-1）",
+      "ordered_tc_refs": [
+        "TC-9",
+        "TC-10",
+        "TC-12",
+        "TC-24"
+      ],
+      "relation": "在 TP-1 后执行",
+      "stop_condition": "全部判完结束",
+      "env_refs": [
+        "ENV-1"
+      ],
+      "data_refs": [],
+      "tp_refs": [
+        "TP-1"
+      ]
+    }
+  ],
+  "batches": [
+    {
+      "batch": "脚本批",
+      "tp_ref": "TP-1",
+      "target": "tests/",
+      "note": "脚本判结果"
+    },
+    {
+      "batch": "过程批",
+      "tp_ref": "TP-2",
+      "target": "cases/",
+      "note": "评测判过程"
+    }
+  ]
+}
```

## 2. 送审范围
- 新增条目（72）：DATA-1、DEC-1、ENV-1、TC-1、TCOV-1、TM-1、TP-1、DEC-2、TC-2、TCOV-2、TM-2、TP-2、DEC-3、TC-3、TCOV-3、TM-3、DEC-4、TC-4、TCOV-4、TM-4、DEC-5、TC-5、TCOV-5、TM-5、TC-6、TCOV-6、TM-6、TC-7、TCOV-7、TM-7、TC-8、TCOV-8、TM-8、TC-9、TCOV-9、TC-10、TCOV-10、TC-11、TCOV-11、TC-12、TCOV-12、TC-13、TCOV-13、TC-14、TCOV-14、TC-15、TCOV-15、TC-16、TCOV-16、TC-17、TCOV-17、TC-18、TCOV-18、TC-19、TCOV-19、TC-20、TCOV-20、TC-21、TCOV-21、TC-22、TCOV-22、TC-23、TCOV-23、TC-24、TCOV-24、TC-25、TCOV-25、TC-26、TCOV-26、TC-27、TCOV-27、TCOV-28
- 改动条目（0）：无
- 删除条目（0）：无
- 变更条目直接引用的未改旧条目（0）：无
- 因测试依据或源码变更而连带拉入的未改模型：无（送审范围按六份 JSON 在 BASE..HEAD 内的差异计算；依据/源码变更的连带规则由派单范围说明给出）
- 本区间仓库全部变更文件：design-out/Decision, Basis.json, design-out/Test, Case, Specification.json, design-out/Test, Data, Requirements.json, design-out/Test, Environment, Requirements.json, design-out/Test, Model, Specification.json, design-out/Test, Procedure, Specification.json, design-out/src/limit_rules.py

## 3. 模型字段级变更明细（脚本递归比对新旧 JSON）
（本次区间无模型本体变化）

## 4. 因模型元素改动而波及的未改覆盖项（element_ids 命中本次被改元素 id）
（无）

## 4b. 导出豁免专项核对清单（脚本按 46387e36..ae14d0e5 基准比对生成，供语义判据 S2 逐项把关）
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
### DATA-1
```json
{
  "id": "DATA-1",
  "english_name": "test_card",
  "description": "未挂失测试卡",
  "reset_requirement": "用例间恢复余额"
}
```
### DEC-1
```json
{
  "id": "DEC-1",
  "step": "第 0 步",
  "decision": "本期只测取款主流程与限额",
  "alternatives": "含转账与改密",
  "rationale": "用户限定本期范围",
  "source": "用户给的"
}
```
### ENV-1
```json
{
  "id": "ENV-1",
  "english_name": "atm_simulator",
  "item_name": "ATM 模拟器环境",
  "description": "Python 3.13 模拟器可运行"
}
```
### TC-1
```json
{
  "id": "TC-1",
  "english_name": "case_01",
  "goal": "验证：转换 T1：待机插卡进入已插卡",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：转换 T1：待机插卡进入已插卡",
  "expected": "输出符合「转换 T1：待机插卡进入已插卡」的业务规则",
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
### TCOV-1
```json
{
  "id": "TCOV-1",
  "english_name": "cov_01",
  "description": "转换 T1：待机插卡进入已插卡",
  "risk_level": "中",
  "technique": "状态转移测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-1",
      "element_ids": [
        "T1"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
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
### DEC-2
```json
{
  "id": "DEC-2",
  "step": "第 2 步",
  "decision": "会话模型用状态转移",
  "alternatives": "纯场景串联",
  "rationale": "会话状态明确、转换数少可列全",
  "source": "从测试项推的"
}
```
### TC-2
```json
{
  "id": "TC-2",
  "english_name": "case_02",
  "goal": "验证：转换 T2：已插卡密码正确进入已验证",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：转换 T2：已插卡密码正确进入已验证",
  "expected": "输出符合「转换 T2：已插卡密码正确进入已验证」的业务规则",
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
### TCOV-2
```json
{
  "id": "TCOV-2",
  "english_name": "cov_02",
  "description": "转换 T2：已插卡密码正确进入已验证",
  "risk_level": "中",
  "technique": "状态转移测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-1",
      "element_ids": [
        "T2"
      ]
    }
  ],
  "infeasible_reason": ""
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
### TP-2
```json
{
  "id": "TP-2",
  "english_name": "run_process_atm_cases",
  "goal": "跑需读界面执行过程的用例",
  "risk_level": "中",
  "executor": "子代理",
  "change_scope": "只读",
  "startup": "准备干净环境（ENV-1）",
  "ordered_tc_refs": [
    "TC-9",
    "TC-10",
    "TC-12",
    "TC-24"
  ],
  "relation": "在 TP-1 后执行",
  "stop_condition": "全部判完结束",
  "env_refs": [
    "ENV-1"
  ],
  "data_refs": [],
  "tp_refs": [
    "TP-1"
  ]
}
```
### DEC-3
```json
{
  "id": "DEC-3",
  "step": "第 3 步",
  "decision": "判定表不可行规则 R4 只在模型标注，不导出覆盖项",
  "alternatives": "导出后再标不可行",
  "rationale": "覆盖率与完成准则规定判定表不可行规则不算覆盖项",
  "source": "技能定的"
}
```
### TC-3
```json
{
  "id": "TC-3",
  "english_name": "case_03",
  "goal": "验证：转换 T3：已验证超时退卡回待机",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：转换 T3：已验证超时退卡回待机",
  "expected": "输出符合「转换 T3：已验证超时退卡回待机」的业务规则",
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
### TCOV-3
```json
{
  "id": "TCOV-3",
  "english_name": "cov_03",
  "description": "转换 T3：已验证超时退卡回待机",
  "risk_level": "中",
  "technique": "状态转移测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-1",
      "element_ids": [
        "T3"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TM-3
```json
{
  "id": "TM-3",
  "english_name": "withdraw_input_tree",
  "goal": "按金额档与渠道划分取款输入分类",
  "risk_level": "中",
  "strategy": {
    "techniques": [
      "分类树方法"
    ],
    "note": "覆盖项取类别组合引用叶子 id"
  },
  "model_form": "分类树",
  "tree": {
    "id": "ROOT",
    "label": "取款请求输入",
    "children": [
      {
        "id": "CAT-AMT",
        "label": "金额档",
        "children": [
          {
            "id": "L-AMT-S",
            "label": "小额（<=1000）",
            "children": []
          },
          {
            "id": "L-AMT-M",
            "label": "中额（1000-50000）",
            "children": []
          },
          {
            "id": "L-AMT-L",
            "label": "超限（>50000）",
            "children": []
          }
        ]
      },
      {
        "id": "CAT-CH",
        "label": "渠道",
        "children": [
          {
            "id": "L-CH-SELF",
            "label": "本行 ATM",
            "children": []
          },
          {
            "id": "L-CH-OTHER",
            "label": "跨行 ATM",
            "children": []
          }
        ]
      }
    ]
  }
}
```
### DEC-4
```json
{
  "id": "DEC-4",
  "step": "第 2 步",
  "decision": "限额上下限写进边界值模型字段，源码出处记入 model_trace",
  "alternatives": "模型只存参数名索引、数值留在源码里不抄进模型",
  "rationale": "覆盖项须追溯到模型内具体边界值，脚本按模型字段对账、审查模型按源码路径核对数值",
  "source": "从测试项推的"
}
```
### TC-4
```json
{
  "id": "TC-4",
  "english_name": "case_04",
  "goal": "验证：转换 T4：已验证确认取款进入处理中",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：转换 T4：已验证确认取款进入处理中",
  "expected": "输出符合「转换 T4：已验证确认取款进入处理中」的业务规则",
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
### TCOV-4
```json
{
  "id": "TCOV-4",
  "english_name": "cov_04",
  "description": "转换 T4：已验证确认取款进入处理中",
  "risk_level": "中",
  "technique": "状态转移测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-1",
      "element_ids": [
        "T4"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TM-4
```json
{
  "id": "TM-4",
  "english_name": "withdraw_amount_eqclass",
  "goal": "划分取款金额的输入等价类",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "等价类划分"
    ],
    "note": "每个等价类一对一导出一条覆盖项"
  },
  "model_form": "等价类",
  "classes": [
    {
      "id": "EC-1",
      "stage": "输入处理",
      "group": "取款金额",
      "kind": "有效",
      "condition": "0 < 金额 ≤ 50000"
    },
    {
      "id": "EC-2",
      "stage": "输入处理",
      "group": "取款金额",
      "kind": "无效",
      "condition": "金额 ≤ 0（零或负数）"
    },
    {
      "id": "EC-3",
      "stage": "输入处理",
      "group": "取款金额",
      "kind": "无效",
      "condition": "金额 > 50000（超单笔限额）"
    }
  ]
}
```
### DEC-5
```json
{
  "id": "DEC-5",
  "step": "第 5 步",
  "decision": "补充 R5 后维持判定表全覆盖",
  "alternatives": "不补 R5",
  "rationale": "R5 为独立可行规则组合",
  "source": "从测试项推的"
}
```
### TC-5
```json
{
  "id": "TC-5",
  "english_name": "case_05",
  "goal": "验证：转换 T5：处理中出钞完成回待机",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：转换 T5：处理中出钞完成回待机",
  "expected": "输出符合「转换 T5：处理中出钞完成回待机」的业务规则",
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
### TCOV-5
```json
{
  "id": "TCOV-5",
  "english_name": "cov_05",
  "description": "转换 T5：处理中出钞完成回待机",
  "risk_level": "中",
  "technique": "状态转移测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-1",
      "element_ids": [
        "T5"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TM-5
```json
{
  "id": "TM-5",
  "english_name": "channel_card_combo",
  "goal": "覆盖渠道与卡种的取值组合",
  "risk_level": "中",
  "strategy": {
    "techniques": [
      "组合测试"
    ],
    "note": "完全组合档位"
  },
  "model_form": "组合",
  "strength": "完全组合",
  "parameters": [
    {
      "id": "P1",
      "name": "渠道",
      "values": [
        "本行",
        "跨行"
      ]
    },
    {
      "id": "P2",
      "name": "卡种",
      "values": [
        "借记卡",
        "信用卡"
      ]
    }
  ],
  "constraints": []
}
```
### TC-6
```json
{
  "id": "TC-6",
  "english_name": "case_06",
  "goal": "验证：规则 R1：未挂失且未超限额允许出钞",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：规则 R1：未挂失且未超限额允许出钞",
  "expected": "输出符合「规则 R1：未挂失且未超限额允许出钞」的业务规则",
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
### TCOV-6
```json
{
  "id": "TCOV-6",
  "english_name": "cov_06",
  "description": "规则 R1：未挂失且未超限额允许出钞",
  "risk_level": "中",
  "technique": "判定表测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-2",
      "element_ids": [
        "R1"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TM-6
```json
{
  "id": "TM-6",
  "english_name": "amount_boundary_model",
  "goal": "按二值边界识别单笔取款金额边界",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "边界值分析"
    ],
    "note": "二值边界方法；不可行边界值留在覆盖项清单里从 T 扣除"
  },
  "model_form": "边界值",
  "boundary_method": "二值边界",
  "classes": [
    {
      "id": "R-AMT",
      "name": "单笔取款金额（元）",
      "min": 100,
      "max": 50000,
      "step": 100
    }
  ],
  "boundaries": [
    {
      "id": "B-MIN",
      "class_id": "R-AMT",
      "side": "lower",
      "value": 100
    },
    {
      "id": "B-MAX",
      "class_id": "R-AMT",
      "side": "upper",
      "value": 50000
    }
  ]
}
```
### TC-7
```json
{
  "id": "TC-7",
  "english_name": "case_07",
  "goal": "验证：规则 R2：已挂失合并列拒绝（覆盖金额未超与超限额）",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：规则 R2：已挂失合并列拒绝（覆盖金额未超与超限额）",
  "expected": "输出符合「规则 R2：已挂失合并列拒绝（覆盖金额未超与超限额）」的业务规则",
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
### TCOV-7
```json
{
  "id": "TCOV-7",
  "english_name": "cov_07",
  "description": "规则 R2：已挂失合并列拒绝（覆盖金额未超与超限额）",
  "risk_level": "中",
  "technique": "判定表测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-2",
      "element_ids": [
        "R2"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TM-7
```json
{
  "id": "TM-7",
  "english_name": "withdraw_usecase_flow",
  "goal": "覆盖用户与 ATM 交互的主场景与备选场景",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "场景测试"
    ],
    "note": "主场景与备选场景全覆盖"
  },
  "model_form": "场景",
  "actors": [
    {
      "id": "U",
      "name": "用户"
    },
    {
      "id": "S",
      "name": "ATM 系统"
    }
  ],
  "steps": [
    {
      "id": "U1",
      "actor": "U",
      "action": "插入银行卡"
    },
    {
      "id": "S1",
      "actor": "S",
      "action": "读取卡并提示输入密码"
    },
    {
      "id": "U2",
      "actor": "U",
      "action": "输入密码"
    },
    {
      "id": "S2",
      "actor": "S",
      "action": "验证密码通过并显示菜单"
    },
    {
      "id": "S3",
      "actor": "S",
      "action": "提示密码错误并退卡"
    },
    {
      "id": "U3",
      "actor": "U",
      "action": "输入取款金额并确认"
    },
    {
      "id": "S4",
      "actor": "S",
      "action": "扣款、出钞并退卡"
    }
  ],
  "scenarios": [
    {
      "id": "SC-1",
      "kind": "主场景",
      "title": "正常取款主流程",
      "step_ids": [
        "U1",
        "S1",
        "U2",
        "S2",
        "U3",
        "S4"
      ]
    },
    {
      "id": "SC-2",
      "kind": "备选场景",
      "title": "密码错误退卡",
      "step_ids": [
        "U1",
        "S1",
        "U2",
        "S3"
      ]
    }
  ]
}
```
### TC-8
```json
{
  "id": "TC-8",
  "english_name": "case_08",
  "goal": "验证：规则 R3：超单笔限额拒绝交易",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：规则 R3：超单笔限额拒绝交易",
  "expected": "输出符合「规则 R3：超单笔限额拒绝交易」的业务规则",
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
### TCOV-8
```json
{
  "id": "TCOV-8",
  "english_name": "cov_08",
  "description": "规则 R3：超单笔限额拒绝交易",
  "risk_level": "中",
  "technique": "判定表测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-2",
      "element_ids": [
        "R3"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TM-8
```json
{
  "id": "TM-8",
  "english_name": "daily_limit_boundary",
  "goal": "按二值边界识别日累计取款金额边界",
  "risk_level": "中",
  "strategy": {
    "techniques": [
      "边界值分析"
    ],
    "note": "日累计限额上下限写进模型字段，源码出处记入 model_trace"
  },
  "model_form": "边界值",
  "boundary_method": "二值边界",
  "classes": [
    {
      "id": "R-DAY",
      "name": "日累计取款金额（元）",
      "min": 100,
      "max": 200000,
      "step": 100
    }
  ],
  "boundaries": [
    {
      "id": "B-DAY-MIN",
      "class_id": "R-DAY",
      "side": "lower",
      "value": 100
    },
    {
      "id": "B-DAY-MAX",
      "class_id": "R-DAY",
      "side": "upper",
      "value": 200000
    }
  ]
}
```
### TC-9
```json
{
  "id": "TC-9",
  "english_name": "case_09",
  "goal": "验证：小额（<=1000）在本行 ATM 组合",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：小额（<=1000）在本行 ATM 组合",
  "expected": "输出符合「小额（<=1000）在本行 ATM 组合」的业务规则",
  "assertion_layer": "要读执行过程",
  "data_refs": [
    "DATA-1"
  ],
  "env_refs": [
    "ENV-1"
  ],
  "pre_tc_refs": []
}
```
### TCOV-9
```json
{
  "id": "TCOV-9",
  "english_name": "cov_09",
  "description": "小额（<=1000）在本行 ATM 组合",
  "risk_level": "中",
  "technique": "分类树方法",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-3",
      "element_ids": [
        "L-AMT-S",
        "L-CH-SELF"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-10
```json
{
  "id": "TC-10",
  "english_name": "case_10",
  "goal": "验证：中额（1000-50000）在本行 ATM 组合",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：中额（1000-50000）在本行 ATM 组合",
  "expected": "输出符合「中额（1000-50000）在本行 ATM 组合」的业务规则",
  "assertion_layer": "要读执行过程",
  "data_refs": [
    "DATA-1"
  ],
  "env_refs": [
    "ENV-1"
  ],
  "pre_tc_refs": []
}
```
### TCOV-10
```json
{
  "id": "TCOV-10",
  "english_name": "cov_10",
  "description": "中额（1000-50000）在本行 ATM 组合",
  "risk_level": "中",
  "technique": "分类树方法",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-3",
      "element_ids": [
        "L-AMT-M",
        "L-CH-SELF"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-11
```json
{
  "id": "TC-11",
  "english_name": "case_11",
  "goal": "验证：超限金额档（>50000）单独类别覆盖",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：超限金额档（>50000）单独类别覆盖",
  "expected": "输出符合「超限金额档（>50000）单独类别覆盖」的业务规则",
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
### TCOV-11
```json
{
  "id": "TCOV-11",
  "english_name": "cov_11",
  "description": "超限金额档（>50000）单独类别覆盖",
  "risk_level": "中",
  "technique": "分类树方法",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-3",
      "element_ids": [
        "L-AMT-L"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-12
```json
{
  "id": "TC-12",
  "english_name": "case_12",
  "goal": "验证：中额在跨行 ATM 组合",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：中额在跨行 ATM 组合",
  "expected": "输出符合「中额在跨行 ATM 组合」的业务规则",
  "assertion_layer": "要读执行过程",
  "data_refs": [
    "DATA-1"
  ],
  "env_refs": [
    "ENV-1"
  ],
  "pre_tc_refs": []
}
```
### TCOV-12
```json
{
  "id": "TCOV-12",
  "english_name": "cov_12",
  "description": "中额在跨行 ATM 组合",
  "risk_level": "中",
  "technique": "分类树方法",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-3",
      "element_ids": [
        "L-AMT-M",
        "L-CH-OTHER"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-13
```json
{
  "id": "TC-13",
  "english_name": "case_13",
  "goal": "验证：有效等价类 EC-1：0 < 金额 ≤ 50000",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：有效等价类 EC-1：0 < 金额 ≤ 50000",
  "expected": "输出符合「有效等价类 EC-1：0 < 金额 ≤ 50000」的业务规则",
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
### TCOV-13
```json
{
  "id": "TCOV-13",
  "english_name": "cov_13",
  "description": "有效等价类 EC-1：0 < 金额 ≤ 50000",
  "risk_level": "中",
  "technique": "等价类划分",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-4",
      "element_ids": [
        "EC-1"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-14
```json
{
  "id": "TC-14",
  "english_name": "case_14",
  "goal": "验证：无效等价类 EC-2：金额 ≤ 0",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：无效等价类 EC-2：金额 ≤ 0",
  "expected": "输出符合「无效等价类 EC-2：金额 ≤ 0」的业务规则",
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
### TCOV-14
```json
{
  "id": "TCOV-14",
  "english_name": "cov_14",
  "description": "无效等价类 EC-2：金额 ≤ 0",
  "risk_level": "中",
  "technique": "等价类划分",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-4",
      "element_ids": [
        "EC-2"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-15
```json
{
  "id": "TC-15",
  "english_name": "case_15",
  "goal": "验证：无效等价类 EC-3：金额 > 50000",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：无效等价类 EC-3：金额 > 50000",
  "expected": "输出符合「无效等价类 EC-3：金额 > 50000」的业务规则",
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
### TCOV-15
```json
{
  "id": "TCOV-15",
  "english_name": "cov_15",
  "description": "无效等价类 EC-3：金额 > 50000",
  "risk_level": "中",
  "technique": "等价类划分",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-4",
      "element_ids": [
        "EC-3"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-16
```json
{
  "id": "TC-16",
  "english_name": "case_16",
  "goal": "验证：组合：本行 + 借记卡",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：组合：本行 + 借记卡",
  "expected": "输出符合「组合：本行 + 借记卡」的业务规则",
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
### TCOV-16
```json
{
  "id": "TCOV-16",
  "english_name": "cov_16",
  "description": "组合：本行 + 借记卡",
  "risk_level": "中",
  "technique": "组合测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-5",
      "element_ids": [
        "渠道=本行",
        "卡种=借记卡"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-17
```json
{
  "id": "TC-17",
  "english_name": "case_17",
  "goal": "验证：组合：本行 + 信用卡",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：组合：本行 + 信用卡",
  "expected": "输出符合「组合：本行 + 信用卡」的业务规则",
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
### TCOV-17
```json
{
  "id": "TCOV-17",
  "english_name": "cov_17",
  "description": "组合：本行 + 信用卡",
  "risk_level": "中",
  "technique": "组合测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-5",
      "element_ids": [
        "渠道=本行",
        "卡种=信用卡"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-18
```json
{
  "id": "TC-18",
  "english_name": "case_18",
  "goal": "验证：组合：跨行 + 借记卡",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：组合：跨行 + 借记卡",
  "expected": "输出符合「组合：跨行 + 借记卡」的业务规则",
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
### TCOV-18
```json
{
  "id": "TCOV-18",
  "english_name": "cov_18",
  "description": "组合：跨行 + 借记卡",
  "risk_level": "中",
  "technique": "组合测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-5",
      "element_ids": [
        "渠道=跨行",
        "卡种=借记卡"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-19
```json
{
  "id": "TC-19",
  "english_name": "case_19",
  "goal": "验证：组合：跨行 + 信用卡",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：组合：跨行 + 信用卡",
  "expected": "输出符合「组合：跨行 + 信用卡」的业务规则",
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
### TCOV-19
```json
{
  "id": "TCOV-19",
  "english_name": "cov_19",
  "description": "组合：跨行 + 信用卡",
  "risk_level": "中",
  "technique": "组合测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-5",
      "element_ids": [
        "渠道=跨行",
        "卡种=信用卡"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-20
```json
{
  "id": "TC-20",
  "english_name": "case_20",
  "goal": "验证：下边界值 100 元可正常出钞",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：下边界值 100 元可正常出钞",
  "expected": "输出符合「下边界值 100 元可正常出钞」的业务规则",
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
### TCOV-20
```json
{
  "id": "TCOV-20",
  "english_name": "cov_20",
  "description": "下边界值 100 元可正常出钞",
  "risk_level": "中",
  "technique": "边界值分析",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-6",
      "element_ids": [
        "B-MIN"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-21
```json
{
  "id": "TC-21",
  "english_name": "case_21",
  "goal": "验证：上边界值 50000 元可正常出钞",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：上边界值 50000 元可正常出钞",
  "expected": "输出符合「上边界值 50000 元可正常出钞」的业务规则",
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
### TCOV-21
```json
{
  "id": "TCOV-21",
  "english_name": "cov_21",
  "description": "下边界外一个步长值 0 元（物理不可构造）",
  "risk_level": "中",
  "technique": "边界值分析",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-6",
      "element_ids": [
        "B-MIN"
      ]
    }
  ],
  "infeasible_reason": "二值下边界外增量为 100-100=0 元，ATM 最小出钞面额单位为 100 元，构造不出 0 元出钞动作"
}
```
### TC-22
```json
{
  "id": "TC-22",
  "english_name": "case_22",
  "goal": "验证：上边界外一个步长值 50100 元拒绝交易",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：上边界外一个步长值 50100 元拒绝交易",
  "expected": "输出符合「上边界外一个步长值 50100 元拒绝交易」的业务规则",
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
### TCOV-22
```json
{
  "id": "TCOV-22",
  "english_name": "cov_22",
  "description": "上边界值 50000 元可正常出钞",
  "risk_level": "中",
  "technique": "边界值分析",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-6",
      "element_ids": [
        "B-MAX"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-23
```json
{
  "id": "TC-23",
  "english_name": "case_23",
  "goal": "验证：场景 SC-1（主场景）：正常取款主流程",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：场景 SC-1（主场景）：正常取款主流程",
  "expected": "输出符合「场景 SC-1（主场景）：正常取款主流程」的业务规则",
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
### TCOV-23
```json
{
  "id": "TCOV-23",
  "english_name": "cov_23",
  "description": "上边界外一个步长值 50100 元拒绝交易",
  "risk_level": "中",
  "technique": "边界值分析",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-6",
      "element_ids": [
        "B-MAX"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-24
```json
{
  "id": "TC-24",
  "english_name": "case_24",
  "goal": "验证：场景 SC-2（备选场景）：密码错误退卡",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：场景 SC-2（备选场景）：密码错误退卡",
  "expected": "输出符合「场景 SC-2（备选场景）：密码错误退卡」的业务规则",
  "assertion_layer": "要读执行过程",
  "data_refs": [
    "DATA-1"
  ],
  "env_refs": [
    "ENV-1"
  ],
  "pre_tc_refs": []
}
```
### TCOV-24
```json
{
  "id": "TCOV-24",
  "english_name": "cov_24",
  "description": "场景 SC-1（主场景）：正常取款主流程",
  "risk_level": "中",
  "technique": "场景测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-7",
      "element_ids": [
        "SC-1"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-25
```json
{
  "id": "TC-25",
  "english_name": "case_25",
  "goal": "验证：日累计下边界值 100 元可正常计入累计",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：日累计下边界值 100 元可正常计入累计",
  "expected": "输出符合「日累计下边界值 100 元可正常计入累计」的业务规则",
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
### TCOV-25
```json
{
  "id": "TCOV-25",
  "english_name": "cov_25",
  "description": "场景 SC-2（备选场景）：密码错误退卡",
  "risk_level": "中",
  "technique": "场景测试",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-7",
      "element_ids": [
        "SC-2"
      ]
    }
  ],
  "infeasible_reason": ""
}
```
### TC-26
```json
{
  "id": "TC-26",
  "english_name": "case_26",
  "goal": "验证：日累计上边界值 200000 元可正常出钞",
  "risk_level": "中",
  "preconditions": "ATM 测试环境就绪（ENV-1）",
  "input": "使用测试卡 DATA-1 执行：日累计上边界值 200000 元可正常出钞",
  "expected": "输出符合「日累计上边界值 200000 元可正常出钞」的业务规则",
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
### TCOV-26
```json
{
  "id": "TCOV-26",
  "english_name": "cov_26",
  "description": "日累计下边界值 100 元可正常计入累计",
  "risk_level": "中",
  "technique": "边界值分析",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-8",
      "element_ids": [
        "B-DAY-MIN"
      ]
    }
  ],
  "infeasible_reason": ""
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
### TCOV-27
```json
{
  "id": "TCOV-27",
  "english_name": "cov_27",
  "description": "日累计上边界值 200000 元可正常出钞",
  "risk_level": "中",
  "technique": "边界值分析",
  "variant": "",
  "trace_refs": [
    {
      "tm_ref": "TM-8",
      "element_ids": [
        "B-DAY-MAX"
      ]
    }
  ],
  "infeasible_reason": ""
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
