# 测试规程规格说明

## TP-1 折扣等价类用例

**唯一标识符**：TP-1

**英文名**：discount_equivalence_run

**目标**：执行折扣函数的四条已有用例。

**风险等级**：高。

**执行器**：控制器。

**改动文件**：只读。

**启动**：ENV-1 就位。

**有序执行测试用例**：TC-1、TC-2、TC-3、TC-4

**与其他规程的关系**：无。

**停止与结束**：无。

## 各批落到哪

| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |
|:---|:---|:---|:---|:---|:---|
| 评测批 | TP-1 | 控制器 | `cases/` | tp01-01-TC-1-normal_member_discount、tp01-02-TC-2-input_phrase_reference、tp01-03-TC-3-threshold_boundary、tp01-04-TC-4-unknown_level_response | 判据落在输出与执行过程上 |
