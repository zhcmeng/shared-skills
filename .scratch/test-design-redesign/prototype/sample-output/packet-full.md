# 审查包（全量审查（按 HEAD 全部条目））

- 版本区间：`3a789944bea36eb227f0456aab075d37a39c1e1f..7c21ed777e95fd2170fb4cba2feacc28f0bf8fe3`（HEAD = `7c21ed777e95fd2170fb4cba2feacc28f0bf8fe3`）
- 内容来源：条目全文、对应表行与覆盖率全部取自 `git show 7c21ed77:...`（提交里的六个 JSON 源），不读工作区文件
- 判据：已内嵌在本包第 7 节，子代理不用另找判据文件

## 1. 区间提交（git log --oneline）
```text
7c21ed7 第 6 步：回改后送审版本 REV-2
de09399 第 6 步：首轮送审版本 REV-1
2040489 第 5 步末：六份 JSON 初稿（进第 6 步时的 BASE）
```

## 2. 变更统计（git diff --stat，六份 JSON）
```text
Decision Basis.json                |  54 ++++++++++
 Test Case Specification.json       | 211 +++++++++++++++++++++++++++++++++++++
 Test Data Requirements.json        |  25 +++++
 Test Environment Requirements.json |  16 +++
 Test Model Specification.json      |  46 ++++++++
 Test Procedure Specification.json  |  63 +++++++++++
 6 files changed, 415 insertions(+)
```

## 3. 送审范围（条目清单与纳入原因）
- 本次新增条目（26）：DATA-1、DATA-2、DATA-3、DEC-1、DEC-2、DEC-3、DEC-4、DEC-5、DEC-6、ENV-1、ENV-2、TC-1、TC-2、TC-3、TC-4、TC-5、TCOV-1、TCOV-2、TCOV-3、TCOV-4、TCOV-5、TCOV-6、TM-1、TM-2、TP-1、TP-2
- 本次改动条目（0）：无
- 本次删除条目（0，只给编号）：无
- 变更条目直接引用的未改条目（向下引用一层，0）：无
- 对应表行变化连带纳入（候选补法演示，0）：无
- 非条目块变更（4）：依据→模型对应表、公共前置条件、覆盖项↔用例对应表、批次/落点配置
- 全量模式：上述「新增条目」列即 HEAD 全部条目（26 条）。

## 4. 范围内条目全文（取自 HEAD 提交）

### DATA-1
```json
{
  "id": "DATA-1",
  "english_name": "valid_password",
  "description": "user1 的正确口令（8 位字母数字组合）",
  "reset_requirement": "每条用例前确认未被修改",
  "body_text": ""
}
```

### DATA-2
```json
{
  "id": "DATA-2",
  "english_name": "wrong_password",
  "description": "user1 的错误口令（与正确口令仅末位不同）",
  "reset_requirement": "无需重置",
  "body_text": ""
}
```

### DATA-3
```json
{
  "id": "DATA-3",
  "english_name": "boundary_passwords",
  "description": "边界口令组合，正文见下面",
  "reset_requirement": "无需重置",
  "body_text": "第 1 组（7 位）：Passw0r\n第 2 组（8 位）：Passw0rd"
}
```

### DEC-1
```json
{
  "id": "DEC-1",
  "step": "第 0 步",
  "decision": "本期只测登录与口令长度边界，不纳入找回密码",
  "alternatives": "把找回密码一起纳入",
  "rationale": "用户明确限定本期范围只交付登录",
  "source": "用户给的"
}
```

### DEC-2
```json
{
  "id": "DEC-2",
  "step": "第 2 步",
  "decision": "登录状态模型用状态转移测试、取 N=1 转换覆盖",
  "alternatives": "改用场景法不写状态表",
  "rationale": "状态少、转换明确，状态表能直接导出 TCOV",
  "source": "从测试项推的"
}
```

### DEC-3
```json
{
  "id": "DEC-3",
  "step": "第 3 步",
  "decision": "口令长度边界取 7、8，并把 2^63 列为不可行覆盖项",
  "alternatives": "只写 7 和 8 不列 2^63",
  "rationale": "理论极值不可构造，列出并写明不可行原因便于交代取舍",
  "source": "技能定的"
}
```

### DEC-4
```json
{
  "id": "DEC-4",
  "step": "第 5 步",
  "decision": "TC-1 至 TC-4 排进脚本批 TP-1",
  "alternatives": "全部排进同一个子代理批",
  "rationale": "这四条判据都落在输出上，脚本可直接判定",
  "source": "从测试项推的"
}
```

### DEC-5
```json
{
  "id": "DEC-5",
  "step": "第 5 步",
  "decision": "TC-5 单独排进子代理执行的 TP-2",
  "alternatives": "改写预期强行并入 TP-1",
  "rationale": "判据要看页面操作过程，按执行器与判据层配对原则单列",
  "source": "从测试项推的"
}
```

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

### ENV-1
```json
{
  "id": "ENV-1",
  "english_name": "python_service_runtime",
  "item_name": "Python 测试服务运行环境",
  "description": "已安装 Python 3.13，本地测试服务在默认端口运行"
}
```

### ENV-2
```json
{
  "id": "ENV-2",
  "english_name": "clean_browser_profile",
  "item_name": "干净浏览器配置",
  "description": "不带历史 Cookie 与本地存储的浏览器用户目录"
}
```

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

### TC-3
```json
{
  "id": "TC-3",
  "english_name": "wrong_password_keeps_logged_out",
  "goal": "验证错误口令不建立会话",
  "risk_level": "高",
  "preconditions": "测试服务可用（ENV-1）",
  "input": "账号 user1 与错误口令 DATA-2",
  "expected": "返回口令错误提示，账号状态保持未登录",
  "assertion_layer": "落在输出上",
  "data_refs": [
    "DATA-2"
  ],
  "env_refs": [
    "ENV-1"
  ],
  "pre_tc_refs": []
}
```

### TC-4
```json
{
  "id": "TC-4",
  "english_name": "password_7_rejected",
  "goal": "验证 7 位口令被拒绝",
  "risk_level": "中",
  "preconditions": "测试服务可用（ENV-1）",
  "input": "使用 DATA-3 的第 1 组 7 位口令注册",
  "expected": "返回口令至少 8 位的错误提示，注册未生效",
  "assertion_layer": "落在输出上",
  "data_refs": [
    "DATA-3"
  ],
  "env_refs": [
    "ENV-1"
  ],
  "pre_tc_refs": []
}
```

### TC-5
```json
{
  "id": "TC-5",
  "english_name": "password_8_accepted_flow",
  "goal": "验证 8 位口令通过注册并登录的过程符合预期",
  "risk_level": "中",
  "preconditions": "干净浏览器配置就绪（ENV-2）",
  "input": "在注册页使用 DATA-3 的第 2 组 8 位口令注册并随即登录",
  "expected": "页面提示注册成功并进入已登录首页，期间无报错提示",
  "assertion_layer": "要读执行过程",
  "data_refs": [
    "DATA-3"
  ],
  "env_refs": [
    "ENV-2"
  ],
  "pre_tc_refs": []
}
```

### TCOV-1
```json
{
  "id": "TCOV-1",
  "english_name": "login_success",
  "description": "未登录输入正确口令转为已登录并返回令牌",
  "risk_level": "高",
  "technique": "状态转移测试",
  "variant": "N=1 转换覆盖",
  "tm_refs": [
    "TM-1"
  ],
  "trace_note": "TM-1 的转换 T1",
  "infeasible_reason": ""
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

### TCOV-4
```json
{
  "id": "TCOV-4",
  "english_name": "password_length_huge",
  "description": "口令长度为 2^63 字符时的处理",
  "risk_level": "低",
  "technique": "边界值分析",
  "variant": "",
  "tm_refs": [
    "TM-2"
  ],
  "trace_note": "理论极值 2^63 字符",
  "infeasible_reason": "需约 9.2×10^18 字节内存，远超任何可执行测试环境的物理内存上限，无法构造该输入"
}
```

### TCOV-5
```json
{
  "id": "TCOV-5",
  "english_name": "password_length_7",
  "description": "7 位口令低于下限 8 被拒绝设置",
  "risk_level": "中",
  "technique": "边界值分析",
  "variant": "",
  "tm_refs": [
    "TM-2"
  ],
  "trace_note": "最小值 8 的边界外点 7",
  "infeasible_reason": ""
}
```

### TCOV-6
```json
{
  "id": "TCOV-6",
  "english_name": "password_length_8",
  "description": "8 位口令达到下限 8 被接受并可登录",
  "risk_level": "中",
  "technique": "边界值分析",
  "variant": "",
  "tm_refs": [
    "TM-2"
  ],
  "trace_note": "最小值 8 的边界内点 8",
  "infeasible_reason": ""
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

### TM-2
```json
{
  "id": "TM-2",
  "english_name": "password_length_boundaries",
  "goal": "覆盖口令长度的有效边界与越界值",
  "risk_level": "中",
  "strategy": {
    "techniques": [
      "边界值分析"
    ],
    "note": "长度下限 8 取边界内点 8 与边界外点 7；理论极值另列覆盖项并在不可行时给原因"
  },
  "model_body": "- 最小有效长度 = 8：边界外点 7，边界内点 8\n- 理论极值上界：2^63 字符（超出物理内存，记为不可行覆盖项）"
}
```

### TP-1
```json
{
  "id": "TP-1",
  "english_name": "run_output_judged_cases",
  "goal": "跑可由脚本判结果的登录与口令边界用例",
  "risk_level": "中",
  "executor": "脚本",
  "change_scope": "只读",
  "startup": "确认测试服务可用（ENV-1）",
  "ordered_tc_refs": [
    "TC-1",
    "TC-2",
    "TC-3",
    "TC-4"
  ],
  "relation": "先执行本批，再交给 TP-2",
  "stop_condition": "任一命令退出码非零即停止",
  "env_refs": [
    "ENV-1"
  ],
  "data_refs": [],
  "tp_refs": [
    "TP-2"
  ]
}
```

### TP-2
```json
{
  "id": "TP-2",
  "english_name": "run_process_judged_case",
  "goal": "跑需要观察页面操作过程才能判定的用例",
  "risk_level": "中",
  "executor": "子代理",
  "change_scope": "只读",
  "startup": "准备干净浏览器配置（ENV-2）",
  "ordered_tc_refs": [
    "TC-5"
  ],
  "relation": "在 TP-1 完成之后执行",
  "stop_condition": "TC-5 给出判定后结束",
  "env_refs": [
    "ENV-2"
  ],
  "data_refs": [],
  "tp_refs": [
    "TP-1"
  ]
}
```

## 5. 关联旧条目与对应表行全文（供对照，不作为本轮必改对象）

非条目块当前值（取自 HEAD 提交）：
### 依据→模型对应表
```json
[
  {
    "basis": "需求 REQ-LOGIN-01",
    "tm_refs": [
      "TM-1"
    ],
    "note": "登录状态转换规则出处"
  },
  {
    "basis": "需求 REQ-LOGIN-02",
    "tm_refs": [
      "TM-2"
    ],
    "note": "口令最小长度 8 出处"
  }
]
```
### 公共前置条件
```json
"账号 user1 在每条用例开始前重置为初始状态（未登录、口令为 DATA-1 对应的正确口令）。"
```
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
### 批次/落点配置
```json
[
  {
    "batch": "脚本批",
    "tp_ref": "TP-1",
    "target": "tests/test_login_flow.py",
    "note": "落成 unittest 测试函数"
  },
  {
    "batch": "评测批",
    "tp_ref": "TP-2",
    "target": "cases/ 下以派生用例目录名命名的目录",
    "note": "落成评测用例配置"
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
new file mode 100644
index 0000000..7cbbef6
--- /dev/null
+++ b/Decision Basis.json	
@@ -0,0 +1,54 @@
+{
+  "user_decisions": [
+    {
+      "id": "DEC-1",
+      "step": "第 0 步",
+      "decision": "本期只测登录与口令长度边界，不纳入找回密码",
+      "alternatives": "把找回密码一起纳入",
+      "rationale": "用户明确限定本期范围只交付登录",
+      "source": "用户给的"
+    }
+  ],
+  "model_decisions": [
+    {
+      "id": "DEC-2",
+      "step": "第 2 步",
+      "decision": "登录状态模型用状态转移测试、取 N=1 转换覆盖",
+      "alternatives": "改用场景法不写状态表",
+      "rationale": "状态少、转换明确，状态表能直接导出 TCOV",
+      "source": "从测试项推的"
+    },
+    {
+      "id": "DEC-3",
+      "step": "第 3 步",
+      "decision": "口令长度边界取 7、8，并把 2^63 列为不可行覆盖项",
+      "alternatives": "只写 7 和 8 不列 2^63",
+      "rationale": "理论极值不可构造，列出并写明不可行原因便于交代取舍",
+      "source": "技能定的"
+    },
+    {
+      "id": "DEC-4",
+      "step": "第 5 步",
+      "decision": "TC-1 至 TC-4 排进脚本批 TP-1",
+      "alternatives": "全部排进同一个子代理批",
+      "rationale": "这四条判据都落在输出上，脚本可直接判定",
+      "source": "从测试项推的"
+    },
+    {
+      "id": "DEC-5",
+      "step": "第 5 步",
+      "decision": "TC-5 单独排进子代理执行的 TP-2",
+      "alternatives": "改写预期强行并入 TP-1",
+      "rationale": "判据要看页面操作过程，按执行器与判据层配对原则单列",
+      "source": "从测试项推的"
+    },
+    {
+      "id": "DEC-6",
+      "step": "第 6 步",
+      "decision": "TCOV-2 的对应表同时挂上 TC-1 供交叉核对",
+      "alternatives": "只挂 TC-2",
+      "rationale": "TC-1 输入变化也会影响会话状态判断",
+      "source": "从测试项推的"
+    }
+  ]
+}
diff --git a/Test Case Specification.json b/Test Case Specification.json
new file mode 100644
index 0000000..bc508eb
--- /dev/null
+++ b/Test Case Specification.json	
@@ -0,0 +1,211 @@
+{
+  "coverage_items": [
+    {
+      "id": "TCOV-1",
+      "english_name": "login_success",
+      "description": "未登录输入正确口令转为已登录并返回令牌",
+      "risk_level": "高",
+      "technique": "状态转移测试",
+      "variant": "N=1 转换覆盖",
+      "tm_refs": [
+        "TM-1"
+      ],
+      "trace_note": "TM-1 的转换 T1",
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-2",
+      "english_name": "logout_success",
+      "description": "已登录退出登录转为未登录并清除会话",
+      "risk_level": "高",
+      "technique": "状态转移测试",
+      "variant": "N=1 转换覆盖",
+      "tm_refs": [
+        "TM-1"
+      ],
+      "trace_note": "转换 T2",
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-3",
+      "english_name": "wrong_password_rejected",
+      "description": "未登录输入错误口令（含空口令）保持未登录并提示口令错误",
+      "risk_level": "高",
+      "technique": "状态转移测试",
+      "variant": "N=1 转换覆盖",
+      "tm_refs": [
+        "TM-1"
+      ],
+      "trace_note": "转换 T3",
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-4",
+      "english_name": "password_length_huge",
+      "description": "口令长度为 2^63 字符时的处理",
+      "risk_level": "低",
+      "technique": "边界值分析",
+      "variant": "",
+      "tm_refs": [
+        "TM-2"
+      ],
+      "trace_note": "理论极值 2^63 字符",
+      "infeasible_reason": "需约 9.2×10^18 字节内存，远超任何可执行测试环境的物理内存上限，无法构造该输入"
+    },
+    {
+      "id": "TCOV-5",
+      "english_name": "password_length_7",
+      "description": "7 位口令低于下限 8 被拒绝设置",
+      "risk_level": "中",
+      "technique": "边界值分析",
+      "variant": "",
+      "tm_refs": [
+        "TM-2"
+      ],
+      "trace_note": "最小值 8 的边界外点 7",
+      "infeasible_reason": ""
+    },
+    {
+      "id": "TCOV-6",
+      "english_name": "password_length_8",
+      "description": "8 位口令达到下限 8 被接受并可登录",
+      "risk_level": "中",
+      "technique": "边界值分析",
+      "variant": "",
+      "tm_refs": [
+        "TM-2"
+      ],
+      "trace_note": "最小值 8 的边界内点 8",
+      "infeasible_reason": ""
+    }
+  ],
+  "cases": [
+    {
+      "id": "TC-1",
+      "english_name": "login_success_sets_session",
+      "goal": "验证正确口令登录建立会话",
+      "risk_level": "高",
+      "preconditions": "测试服务可用（ENV-1）",
+      "input": "账号 user1 与正确口令 DATA-1",
+      "expected": "返回非空会话令牌，会话状态为已登录",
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
+      "english_name": "logout_clears_session",
+      "goal": "验证退出登录清除会话",
+      "risk_level": "高",
+      "preconditions": "已按 TC-1 登录成功且会话有效",
+      "input": "调用退出登录接口",
+      "expected": "原会话令牌失效，账号状态立即变为未登录",
+      "assertion_layer": "落在输出上",
+      "data_refs": [],
+      "env_refs": [],
+      "pre_tc_refs": [
+        "TC-1"
+      ]
+    },
+    {
+      "id": "TC-3",
+      "english_name": "wrong_password_keeps_logged_out",
+      "goal": "验证错误口令不建立会话",
+      "risk_level": "高",
+      "preconditions": "测试服务可用（ENV-1）",
+      "input": "账号 user1 与错误口令 DATA-2",
+      "expected": "返回口令错误提示，账号状态保持未登录",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-2"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-4",
+      "english_name": "password_7_rejected",
+      "goal": "验证 7 位口令被拒绝",
+      "risk_level": "中",
+      "preconditions": "测试服务可用（ENV-1）",
+      "input": "使用 DATA-3 的第 1 组 7 位口令注册",
+      "expected": "返回口令至少 8 位的错误提示，注册未生效",
+      "assertion_layer": "落在输出上",
+      "data_refs": [
+        "DATA-3"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ],
+      "pre_tc_refs": []
+    },
+    {
+      "id": "TC-5",
+      "english_name": "password_8_accepted_flow",
+      "goal": "验证 8 位口令通过注册并登录的过程符合预期",
+      "risk_level": "中",
+      "preconditions": "干净浏览器配置就绪（ENV-2）",
+      "input": "在注册页使用 DATA-3 的第 2 组 8 位口令注册并随即登录",
+      "expected": "页面提示注册成功并进入已登录首页，期间无报错提示",
+      "assertion_layer": "要读执行过程",
+      "data_refs": [
+        "DATA-3"
+      ],
+      "env_refs": [
+        "ENV-2"
+      ],
+      "pre_tc_refs": []
+    }
+  ],
+  "common_preconditions": "账号 user1 在每条用例开始前重置为初始状态（未登录、口令为 DATA-1 对应的正确口令）。",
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
+        "TC-2",
+        "TC-1"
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
+      "status": "infeasible",
+      "tc_refs": []
+    },
+    {
+      "tcov": "TCOV-5",
+      "status": "covered",
+      "tc_refs": [
+        "TC-4"
+      ]
+    },
+    {
+      "tcov": "TCOV-6",
+      "status": "covered",
+      "tc_refs": [
+        "TC-5"
+      ]
+    }
+  ]
+}
diff --git a/Test Data Requirements.json b/Test Data Requirements.json
new file mode 100644
index 0000000..6ddc6cc
--- /dev/null
+++ b/Test Data Requirements.json	
@@ -0,0 +1,25 @@
+{
+  "data_items": [
+    {
+      "id": "DATA-1",
+      "english_name": "valid_password",
+      "description": "user1 的正确口令（8 位字母数字组合）",
+      "reset_requirement": "每条用例前确认未被修改",
+      "body_text": ""
+    },
+    {
+      "id": "DATA-2",
+      "english_name": "wrong_password",
+      "description": "user1 的错误口令（与正确口令仅末位不同）",
+      "reset_requirement": "无需重置",
+      "body_text": ""
+    },
+    {
+      "id": "DATA-3",
+      "english_name": "boundary_passwords",
+      "description": "边界口令组合，正文见下面",
+      "reset_requirement": "无需重置",
+      "body_text": "第 1 组（7 位）：Passw0r\n第 2 组（8 位）：Passw0rd"
+    }
+  ]
+}
diff --git a/Test Environment Requirements.json b/Test Environment Requirements.json
new file mode 100644
index 0000000..303e49d
--- /dev/null
+++ b/Test Environment Requirements.json	
@@ -0,0 +1,16 @@
+{
+  "environment_items": [
+    {
+      "id": "ENV-1",
+      "english_name": "python_service_runtime",
+      "item_name": "Python 测试服务运行环境",
+      "description": "已安装 Python 3.13，本地测试服务在默认端口运行"
+    },
+    {
+      "id": "ENV-2",
+      "english_name": "clean_browser_profile",
+      "item_name": "干净浏览器配置",
+      "description": "不带历史 Cookie 与本地存储的浏览器用户目录"
+    }
+  ]
+}
diff --git a/Test Model Specification.json b/Test Model Specification.json
new file mode 100644
index 0000000..3e0df2b
--- /dev/null
+++ b/Test Model Specification.json	
@@ -0,0 +1,46 @@
+{
+  "models": [
+    {
+      "id": "TM-1",
+      "english_name": "login_state",
+      "goal": "覆盖登录与口令错误的状态转换",
+      "risk_level": "高",
+      "strategy": {
+        "techniques": [
+          "状态转移测试"
+        ],
+        "note": "按 N=1 转换覆盖选状态转换；口令长度边界另用边界值分析补充（TM-2）"
+      },
+      "model_body": "| 转换 | 起始状态 | 事件 | 结束状态 | 动作与输出 |\n|---|---|---|---|---|\n| T1 | 未登录 | 输入正确口令 | 已登录 | 建立会话并返回令牌 |\n| T2 | 已登录 | 退出登录 | 未登录 | 清除会话 |\n| T3 | 未登录 | 输入错误口令 | 未登录 | 返回口令错误提示 |\n\n状态变量只有两个取值：未登录、已登录；不含锁定状态（本期用户不纳入锁定，见 DEC-1 的相邻决策）。"
+    },
+    {
+      "id": "TM-2",
+      "english_name": "password_length_boundaries",
+      "goal": "覆盖口令长度的有效边界与越界值",
+      "risk_level": "中",
+      "strategy": {
+        "techniques": [
+          "边界值分析"
+        ],
+        "note": "长度下限 8 取边界内点 8 与边界外点 7；理论极值另列覆盖项并在不可行时给原因"
+      },
+      "model_body": "- 最小有效长度 = 8：边界外点 7，边界内点 8\n- 理论极值上界：2^63 字符（超出物理内存，记为不可行覆盖项）"
+    }
+  ],
+  "model_trace": [
+    {
+      "basis": "需求 REQ-LOGIN-01",
+      "tm_refs": [
+        "TM-1"
+      ],
+      "note": "登录状态转换规则出处"
+    },
+    {
+      "basis": "需求 REQ-LOGIN-02",
+      "tm_refs": [
+        "TM-2"
+      ],
+      "note": "口令最小长度 8 出处"
+    }
+  ]
+}
diff --git a/Test Procedure Specification.json b/Test Procedure Specification.json
new file mode 100644
index 0000000..1e8836c
--- /dev/null
+++ b/Test Procedure Specification.json	
@@ -0,0 +1,63 @@
+{
+  "procedures": [
+    {
+      "id": "TP-1",
+      "english_name": "run_output_judged_cases",
+      "goal": "跑可由脚本判结果的登录与口令边界用例",
+      "risk_level": "中",
+      "executor": "脚本",
+      "change_scope": "只读",
+      "startup": "确认测试服务可用（ENV-1）",
+      "ordered_tc_refs": [
+        "TC-1",
+        "TC-2",
+        "TC-3",
+        "TC-4"
+      ],
+      "relation": "先执行本批，再交给 TP-2",
+      "stop_condition": "任一命令退出码非零即停止",
+      "env_refs": [
+        "ENV-1"
+      ],
+      "data_refs": [],
+      "tp_refs": [
+        "TP-2"
+      ]
+    },
+    {
+      "id": "TP-2",
+      "english_name": "run_process_judged_case",
+      "goal": "跑需要观察页面操作过程才能判定的用例",
+      "risk_level": "中",
+      "executor": "子代理",
+      "change_scope": "只读",
+      "startup": "准备干净浏览器配置（ENV-2）",
+      "ordered_tc_refs": [
+        "TC-5"
+      ],
+      "relation": "在 TP-1 完成之后执行",
+      "stop_condition": "TC-5 给出判定后结束",
+      "env_refs": [
+        "ENV-2"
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
+      "target": "tests/test_login_flow.py",
+      "note": "落成 unittest 测试函数"
+    },
+    {
+      "batch": "评测批",
+      "tp_ref": "TP-2",
+      "target": "cases/ 下以派生用例目录名命名的目录",
+      "note": "落成评测用例配置"
+    }
+  ]
+}
```
