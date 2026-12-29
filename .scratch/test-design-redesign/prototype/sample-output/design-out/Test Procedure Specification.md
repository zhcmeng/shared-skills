<!-- 由脚本从同名 .json 源渲染，勿手改 -->

# 测试规程规格说明

| 编号 | 名称 | 有序测试用例 | test_files（执行落点） | 批次 |
|---|---|---|---|---|
| TP-1 | merge_core 批 | TC-1 → TC-2 → TC-3 | tests/test_merge_core.py | 1 |
| TP-2 | validate 与回归批 | TC-4 | tests/test_validate.py、tests/test_util.py、tests/test_legacy_helper.py | 2 |
| TP-3 | 新增报告与冲突测试批 | TC-5 → TC-6 | tests/test_report.py、tests/test_merge_conflict.py | 3 |
