# 审查包（增量复查）

- 版本区间：`de0939911c6e4d73fc7f60bdc7dcf291c9612c96..7c21ed777e95fd2170fb4cba2feacc28f0bf8fe3`（HEAD = `7c21ed777e95fd2170fb4cba2feacc28f0bf8fe3`）
- 内容来源：条目全文、对应表行与覆盖率全部取自 `git show 7c21ed77:...`（提交里的六个 JSON 源），不读工作区文件
- 判据：已内嵌在本包第 7 节，子代理不用另找判据文件

## 1. 区间提交（git log --oneline）
```text
7c21ed7 第 6 步：回改后送审版本 REV-2
```

## 2. 变更统计（git diff --stat，六份 JSON）
```text
Decision Basis.json          | 8 ++++++++
 Test Case Specification.json | 7 ++++---
 2 files changed, 12 insertions(+), 3 deletions(-)
```

## 3. 送审范围（条目清单与纳入原因）
- 本次新增条目（1）：DEC-6
- 本次改动条目（2）：TC-2、TCOV-3
- 本次删除条目（0，只给编号）：无
- 变更条目直接引用的未改条目（向下引用一层，2）：TC-1、TM-1
- 对应表行变化连带纳入（候选补法演示，1）：TCOV-2
- 非条目块变更（1）：覆盖项↔用例对应表

## 4. 范围内条目全文（取自 HEAD 提交）

### DEC-6
```json
{
  "id": "DEC-6",
  "step": "第 6 步",
  "decision": "TCOV-2 的对应表同时挂上 TC-1 供交叉核对",
  "alternatives": "只挂 TC-2",
  "rationale": "TC-1 输入变化也会影响会话状态判断",
  "source": "从测试项推的"
}
```

### TC-2
```json
{
  "id": "TC-2",
  "english_name": "logout_clears_session",
  "goal": "验证退出登录清除会话",
  "risk_level": "高",
  "preconditions": "已按 TC-1 登录成功且会话有效",
  "input": "调用退出登录接口",
  "expected": "原会话令牌失效，账号状态立即变为未登录",
  "assertion_layer": "落在输出上",
  "data_refs": [],
  "env_refs": [],
  "pre_tc_refs": [
    "TC-1"
  ]
}
```

### TCOV-3
```json
{
  "id": "TCOV-3",
  "english_name": "wrong_password_rejected",
  "description": "未登录输入错误口令（含空口令）保持未登录并提示口令错误",
  "risk_level": "高",
  "technique": "状态转移测试",
  "variant": "N=1 转换覆盖",
  "tm_refs": [
    "TM-1"
  ],
  "trace_note": "转换 T3",
  "infeasible_reason": ""
}
```

## 5. 关联旧条目与对应表行全文（供对照，不作为本轮必改对象）

### TC-1
```json
{
  "id": "TC-1",
  "english_name": "login_success_sets_session",
  "goal": "验证正确口令登录建立会话",
  "risk_level": "高",
  "preconditions": "测试服务可用（ENV-1）",
  "input": "账号 user1 与正确口令 DATA-1",
  "expected": "返回非空会话令牌，会话状态为已登录",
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

### TM-1
```json
{
  "id": "TM-1",
  "english_name": "login_state",
  "goal": "覆盖登录与口令错误的状态转换",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "状态转移测试"
    ],
    "note": "按 N=1 转换覆盖选状态转换；口令长度边界另用边界值分析补充（TM-2）"
  },
  "model_body": "| 转换 | 起始状态 | 事件 | 结束状态 | 动作与输出 |\n|---|---|---|---|---|\n| T1 | 未登录 | 输入正确口令 | 已登录 | 建立会话并返回令牌 |\n| T2 | 已登录 | 退出登录 | 未登录 | 清除会话 |\n| T3 | 未登录 | 输入错误口令 | 未登录 | 返回口令错误提示 |\n\n状态变量只有两个取值：未登录、已登录；不含锁定状态（本期用户不纳入锁定，见 DEC-1 的相邻决策）。"
}
```

### TCOV-2
```json
{
  "id": "TCOV-2",
  "english_name": "logout_success",
  "description": "已登录退出登录转为未登录并清除会话",
  "risk_level": "高",
  "technique": "状态转移测试",
  "variant": "N=1 转换覆盖",
  "tm_refs": [
    "TM-1"
  ],
  "trace_note": "转换 T2",
  "infeasible_reason": ""
}
```

非条目块当前值（取自 HEAD 提交）：
### 覆盖项↔用例对应表
```json
[
  {
    "tcov": "TCOV-1",
    "status": "covered",
    "tc_refs": [
      "TC-1"
    ]
  },
  {
    "tcov": "TCOV-2",
    "status": "covered",
    "tc_refs": [
      "TC-2",
      "TC-1"
    ]
  },
  {
    "tcov": "TCOV-3",
    "status": "covered",
    "tc_refs": [
      "TC-3"
    ]
  },
  {
    "tcov": "TCOV-4",
    "status": "infeasible",
    "tc_refs": []
  },
  {
    "tcov": "TCOV-5",
    "status": "covered",
    "tc_refs": [
      "TC-4"
    ]
  },
  {
    "tcov": "TCOV-6",
    "status": "covered",
    "tc_refs": [
      "TC-5"
    ]
  }
]
```

## 6. 脚本算好的覆盖率（判 N == T，子代理不重算）
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标

## 7. 判据全文（内嵌）

（原型演示用判据占位文本；正式判据措辞归票 08/09 定，这里只验证内嵌与携带方式。）
1. 预期结果与依据/源码一致，不把未规定的值当硬判据。
2. TC 的预期能判它声称覆盖的 TCOV。
3. 判据落在可观察行为上，用户原话输入指代唯一。
4. 无无关动作，保留须有 DEC 理由。
5. TC、TCOV、DEC、策略摘要口径一致，不可行理由成立且剔除已记 DEC。

## 8. 区间 git diff（-U10，六份 JSON）
```diff
diff --git a/Decision Basis.json b/Decision Basis.json
index 6707571..7cbbef6 100644
--- a/Decision Basis.json	
+++ b/Decision Basis.json	
@@ -34,13 +34,21 @@
       "rationale": "这四条判据都落在输出上，脚本可直接判定",
       "source": "从测试项推的"
     },
     {
       "id": "DEC-5",
       "step": "第 5 步",
       "decision": "TC-5 单独排进子代理执行的 TP-2",
       "alternatives": "改写预期强行并入 TP-1",
       "rationale": "判据要看页面操作过程，按执行器与判据层配对原则单列",
       "source": "从测试项推的"
+    },
+    {
+      "id": "DEC-6",
+      "step": "第 6 步",
+      "decision": "TCOV-2 的对应表同时挂上 TC-1 供交叉核对",
+      "alternatives": "只挂 TC-2",
+      "rationale": "TC-1 输入变化也会影响会话状态判断",
+      "source": "从测试项推的"
     }
   ]
 }
diff --git a/Test Case Specification.json b/Test Case Specification.json
index 1dd54d7..bc508eb 100644
--- a/Test Case Specification.json	
+++ b/Test Case Specification.json	
@@ -22,21 +22,21 @@
       "variant": "N=1 转换覆盖",
       "tm_refs": [
         "TM-1"
       ],
       "trace_note": "转换 T2",
       "infeasible_reason": ""
     },
     {
       "id": "TCOV-3",
       "english_name": "wrong_password_rejected",
-      "description": "未登录输入错误口令保持未登录并提示口令错误",
+      "description": "未登录输入错误口令（含空口令）保持未登录并提示口令错误",
       "risk_level": "高",
       "technique": "状态转移测试",
       "variant": "N=1 转换覆盖",
       "tm_refs": [
         "TM-1"
       ],
       "trace_note": "转换 T3",
       "infeasible_reason": ""
     },
     {
@@ -97,21 +97,21 @@
       ],
       "pre_tc_refs": []
     },
     {
       "id": "TC-2",
       "english_name": "logout_clears_session",
       "goal": "验证退出登录清除会话",
       "risk_level": "高",
       "preconditions": "已按 TC-1 登录成功且会话有效",
       "input": "调用退出登录接口",
-      "expected": "原会话令牌失效，账号状态为未登录",
+      "expected": "原会话令牌失效，账号状态立即变为未登录",
       "assertion_layer": "落在输出上",
       "data_refs": [],
       "env_refs": [],
       "pre_tc_refs": [
         "TC-1"
       ]
     },
     {
       "id": "TC-3",
       "english_name": "wrong_password_keeps_logged_out",
@@ -170,21 +170,22 @@
       "tcov": "TCOV-1",
       "status": "covered",
       "tc_refs": [
         "TC-1"
       ]
     },
     {
       "tcov": "TCOV-2",
       "status": "covered",
       "tc_refs": [
-        "TC-2"
+        "TC-2",
+        "TC-1"
       ]
     },
     {
       "tcov": "TCOV-3",
       "status": "covered",
       "tc_refs": [
         "TC-3"
       ]
     },
     {
```
