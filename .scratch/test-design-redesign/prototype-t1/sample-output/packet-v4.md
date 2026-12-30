# 审查包（方案 4（两全混合：技术结构 + 外部引用 + 自定义兜底））
- 区间：`88042157..da87b8fc`；条目内容取自 `git show HEAD:...`

## 1. 区间 git log、diff --stat 与 git diff
```text
da87b8f REV-1：修改 T2 的事件守护条件

Test Model Specification.json | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

```diff
diff --git a/Test Model Specification.json b/Test Model Specification.json
index c5d788f..2f8a5b7 100644
--- a/Test Model Specification.json	
+++ b/Test Model Specification.json	
@@ -26,21 +26,21 @@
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
-          "guard": "卡有效",
+          "guard": "卡有效且未过期",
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
```

## 2. 送审范围
- 新增条目（0）：无
- 改动条目（1）：TM-1
- 删除条目（0）：无
- 变更条目直接引用的旧条目（0）：无

## 3. 改动模型内部的字段级变更明细（脚本递归比对新旧 JSON 算出）
### TM-1 内部变化（共 1 处）
- TM-1.transitions[id=T2].guard：卡有效  →  卡有效且未过期

## 4. 因模型改动波及的覆盖项（TCOV 文字未改，但其 element_ids 命中本次被改的元素）
- TCOV-2（本次被改且被它引用的元素：T2）

## 5. 范围内条目全文
### TM-1
```json
{
  "id": "TM-1",
  "english_name": "atm_session_state",
  "goal": "覆盖 ATM 会话的状态转换",
  "risk_level": "高",
  "strategy": {
    "techniques": [
      "状态转移测试"
    ],
    "note": "按 N=1 转换覆盖；取款收费规则另由判定表补"
  },
  "source_kind": "modeled",
  "source_ref": "",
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
  ],
  "notes": "补充背景：本状态机只覆盖联机交易时段的会话；日切对账时段 ATM 暂停对外服务，不属于这里的会话状态转换（背景说明，不导出为覆盖项）。"
}
```

## 5b. 引用型模型的 source_ref 文件内容（主控脚本读文件嵌入，子代理无需另找）
### TM-4 引用的 src/limit_rules.py
```python
"""限额与手续费参数表（被测项目已有的工作产品，TM-4 直接引用它当模型）。"""

SINGLE_LIMIT = 50000        # 单笔限额（元）
DAILY_LIMIT = 200000        # 单卡日累计限额（元）
FEE_RATE = 0.005            # 跨行手续费率

```

## 6. 脚本算的覆盖率
- 状态转移测试（N=1 转换覆盖）：T=5（覆盖项 5，不可行剔除 0），N=5，C=100%（要求 100%）→ 达标
- 判定表测试（规则覆盖）：T=3（覆盖项 4，不可行剔除 1），N=3，C=100%（要求 100%）→ 达标
- 分类树方法（两分类组合覆盖）：T=4（覆盖项 4，不可行剔除 0），N=4，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 2，不可行剔除 0），N=2，C=100%（要求 100%）→ 达标

## 7. 判据全文（内嵌）

1. 模型引用已有工作产品时，核对 source_ref 文件中的定义与方案的索引说明是否一致。
2. 预期结果与依据一致；TC 的预期能判它声称覆盖的 TCOV。
3. 不可行豁免与元素不导出理由（excluded_reason）成立。
4. model_form=自定义 的模型，其 custom_form_reason 理由成立（确实不能用标准技术结构或外部引用表达，而非为省事逃避结构化校验）。
5. 自定义模型 elements[].detail 与 notes 中的描述内部无自相矛盾。
