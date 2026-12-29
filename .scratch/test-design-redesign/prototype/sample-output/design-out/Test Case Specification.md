<!-- 由脚本从同名 .json 源渲染，勿手改 -->

# 测试用例规格说明

## 测试覆盖项清单

| 编号 | 描述 | 方法 | 级别 | 不可行 | 不可行原因 |
|---|---|---|---|---|---|
| TCOV-1 | merge_records 对右侧新键正常合并返回合并结果 | 等价类划分 | 高 | 否 | — |
| TCOV-2 | merge_records 对同键不同值抛 MergeError | 等价类划分 | 高 | 否 | — |
| TCOV-3 | is_empty_sheet 对空表与 None 返回 True | 等价类划分 | 中 | 否 | — |
| TCOV-4 | validate_keys 对缺少指定 key 的行返回 False | 等价类划分 | 高 | 否 | — |
| TCOV-6 | 超大输入行数触发内存溢出保护分支 | 等价类划分 | 低 | 是 | 需要构造 10^9 行输入才能触发，验收环境 8GB 内存无法构造，判不可行 |
| TCOV-5 | format_summary 对非空行输出逐行 row: 前缀文本 | 等价类划分 | 中 | 否 | — |

## 测试用例

| 编号 | 目标 | 输入 | 预期结果 | 判据落在哪一层 | 追溯覆盖项 |
|---|---|---|---|---|---|
| TC-1 | 右侧新键合并 | left={'a':1}, right={'b':2} | merge_records 返回值等于 {'a': 1, 'b': 2} | 落在输出上 | TCOV-1 |
| TC-2 | 同键异值拒绝 | left={'a':1}, right={'a':2} | 抛出 MergeError 且消息含冲突键 a | 要读执行过程 | TCOV-2 |
| TC-3 | 空表判定 | rows=[] | is_empty_sheet([]) 返回 True | 落在输出上 | TCOV-3 |
| TC-4 | 缺 key 行校验 | rows=[{'v': 'x'}], key='id' | validate_keys 返回值是 False | 落在输出上 | TCOV-4 |
| TC-5 | 非空行汇总输出 | rows=[{'id': 1}] | format_summary 返回值含 row: 前缀行 | 落在输出上 | TCOV-5 |
| TC-6 | 冲突拒绝落 unittest 执行 | 在 unittest 进程内执行冲突用例 | test_conflict_raises 断言 assertRaises(MergeError) 通过 | 落在输出上 | TCOV-2 |
| TC-7 | None 输入判为空表 | rows=None | is_empty_sheet(None) 返回 True | 落在输出上 | TCOV-3 |
| TC-8 | 空行汇总输出占位文本 | rows=[] | format_summary([]) 返回值等于 '(empty)' | 落在输出上 | TCOV-5 |

## 覆盖项 ↔ 用例对应表

| 覆盖项编号 | 覆盖它的用例编号 | 状态 |
|---|---|---|
| TCOV-1 | TC-1 | covered |
| TCOV-2 | TC-2 | covered |
| TCOV-3 | TC-3、TC-7 | covered |
| TCOV-4 | TC-4 | covered |
| TCOV-6 | （空） | infeasible |
| TCOV-5 | TC-5、TC-8 | covered |

## 覆盖率自检

| 技术 | 覆盖项编号 | T | N | 覆盖率 | 完成准则要求 |
|---|---|---|---|---|---|
| 等价类划分 | TCOV-1～TCOV-5 | 5 | 5 | 5÷5＝100% | 100% |
