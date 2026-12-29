#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_docs.py 自己的测试。

    python tests/test-case-design/test_check_docs.py

先造一套最小但合规的产出，确认它判过；再一处一处地改坏，确认每一处都被逮住。
检查脚本自己判错了比没有更糟——放过去一处，后面所有产出都跟着错。
"""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# 测试在仓库根 tests/ 下，脚本还在 plugin/skills/ 里，所以往上两层
SKILL_DIR = HERE.parent.parent / "plugin" / "skills" / "test-case-design"
NUMBERING = SKILL_DIR / "numbering.json"
sys.path.insert(0, str(SKILL_DIR / "scripts"))
import check_docs  # noqa: E402

MODEL = check_docs.MODEL_DOC
CASE = check_docs.CASE_DOC
PROC = check_docs.PROC_DOC
DATA = check_docs.DATA_DOC
ENV = check_docs.ENV_DOC
DECISION = check_docs.DECISION_DOC

MODEL_TEXT = """# 测试模型规格说明

## TM-1 示例模型

**唯一标识符**：TM-1

**英文名**：demo_model

**目标**：示例用的一小块。

**风险等级**：高。

**测试策略摘要**：等价类划分一门，覆盖率要求 100%。

**测试模型**：一段说明。

文档末尾的「依据 → 模型」对应表：

| 依据的出处 | 模型编号 | 说明 |
|:---|:---|:---|
| 需求 1 | TM-1 | 全部 |
"""

CASE_TEXT = """# 测试用例规格说明

## 一、测试覆盖项

| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |
|:---|:---|:---|:---|:---|
| TCOV-1 | valid_class_a | 有效等价类：甲 | 高 | TM-1 |
| TCOV-2 | valid_class_b | 有效等价类：乙 | 高 | TM-1 |

## 二、测试用例

| 唯一标识符 | 英文名 | 目标 | 风险等级 | 输入 | 预期结果 | 判据落在哪一层 |
|:---|:---|:---|:---|:---|:---|:---|
| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |

## 三、覆盖项 ↔ 用例对应表

| 覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号 |
|:---|:---|:---|
| TCOV-1 | 有效等价类：甲 | TC-1 |
| TCOV-2 | 有效等价类：乙 | TC-1 |

## 四、覆盖率自检

| 技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T | 完成准则要求 |
|:---|:---|:---|:---|:---|:---|
| 等价类划分 | TCOV-1～TCOV-2 | 2 | 2 | 2÷2＝100% | 100% |
"""

PROC_TEXT = """# 测试规程规格说明

## TP-1 主干

**唯一标识符**：TP-1

**英文名**：main_path

**目标**：把用例跑一遍。

**风险等级**：高。

**执行器**：脚本。

**改动文件**：只读。

**启动**：ENV-1 就位。

**有序执行测试用例**：1. TC-1

**与其他规程的关系**：无。

**停止与结束**：无。

## 各批落到哪

| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |
|:---|:---|:---|:---|:---|:---|
| 脚本批 | TP-1 | 脚本 | `tests/demo/test_demo.py` |  | 判据落在命令与盘上的文件上 |
"""

DATA_TEXT = """# 测试数据需求

| 唯一标识符 | 英文名 | 描述 | 重置需求 |
|:---|:---|:---|:---|
| DATA-1 | demo_text | 一段文本 | 不需要 |
"""

ENV_TEXT = """# 测试环境需求

| 唯一标识符 | 英文名 | 测试环境项 | 描述 |
|:---|:---|:---|:---|
| ENV-1 | interpreter | 解释器 | Python 3 |
"""

DECISION_TEXT = """# 决策依据

## 用户决策

| 唯一标识符 | 在哪一步 | 决定 | 考虑过的其他做法 | 依据 | 依据的来源 |
|:---|:---|:---|:---|:---|:---|
| DEC-1 | 第 0 步 | 风险等级：取值分歧那一处判高，其余判中 | 一律判高；会让这一栏失去区分度 | 用户点名的那一处最怕出错 | 用户给的 |

## 模型决策

| 唯一标识符 | 在哪一步 | 决定 | 考虑过的其他做法 | 依据 | 依据的来源 |
|:---|:---|:---|:---|:---|:---|
| DEC-2 | 第 1 步 | 只选等价类划分一门 | 判定表测试；分叉少，建不出有意义的表 | 测试项只有一处取值分歧 | 从测试项推的 |
"""

BASE = {
    MODEL: MODEL_TEXT,
    CASE: CASE_TEXT,
    PROC: PROC_TEXT,
    DATA: DATA_TEXT,
    ENV: ENV_TEXT,
    DECISION: DECISION_TEXT,
}

PROJECT_EXT = json.dumps({"series": [
    {"prefix": "EXT-", "checks": {"contiguous": True}}]}, ensure_ascii=False)
PROJECT_DUP = json.dumps({"series": [{"prefix": "TC-"}]}, ensure_ascii=False)

# 编号技能相关那组：说明、改哪儿、丢掉哪份、额外铺哪几份、期望退出码、该出现的话。
NUMBERING_CASES = [
    ("缺 numbering.json：报输入错误并提示原样复制",
     None, ("numbering.json",), None, 2, ["numbering.json", "原样复制"]),
    ("numbering.json 不是合法 JSON：编号技能报输入错误，check_docs 退出码 2",
     None, (), {"numbering.json": "{ not json"}, 2, "配置不是合法 JSON"),
    ("项目配置新增系列被检查：EXT- 缺号由编号技能报出",
     (DATA, "| DATA-1 | demo_text | 一段文本 | 不需要 |",
      "| DATA-1 | demo_text | 一段文本 | 不需要 |\n\n## EXT-1 甲\n\n## EXT-3 丙"),
     (), {"numbering.project.json": PROJECT_EXT}, 1, "缺号：EXT-2"),
    ("项目配置与主配置前缀重复：编号技能报输入错误，退出码 2",
     None, (), {"numbering.project.json": PROJECT_DUP}, 2, "系列重复定义：TC-"),
    ("编号补零 TC-01：编号技能报形制错误，退出码 1",
     (CASE, "| TC-1 | verify_a", "| TC-01 | verify_a"), (), None, 1, "编号补了零"),
    ("规程排的用例没有定义处：编号技能报悬空，names 派生失败报成规程文档错误",
     (PROC, "**有序执行测试用例**：1. TC-1", "**有序执行测试用例**：1. TC-9"),
     (), None, 1, ["引用了没有定义处的 TC-9", "查不到这条用例的定义"]),
]
# 「各批落到哪」那张表的两版：基线用落成可跑测试的一版（BATCH_SCRIPT，此刻就在
# PROC_TEXT 里）；下面那些例把它整个换成落成评测用例的一版（BATCH_MODEL），
# 试「用例目录名」这一栏。两版都带这一栏——基线那一行是脚本批，那一格空着。
BATCH_SCRIPT = """| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |
|:---|:---|:---|:---|:---|:---|
| 脚本批 | TP-1 | 脚本 | `tests/demo/test_demo.py` |  | 判据落在命令与盘上的文件上 |"""

BATCH_MODEL = """| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |
|:---|:---|:---|:---|:---|:---|
| 模型批 | TP-1 | 子代理 | `evals/demo/cases/` | tp01-01-TC-1-verify_a | 判据要读一轮模型的行为 |"""


def eval_batch_tweak(batch_text):
    """批次表换成评测批时，同时把 TP-1 块的执行器改成子代理（B11 要两处一致）。"""
    return [(PROC, "**执行器**：脚本。", "**执行器**：子代理。"),
            (PROC, BATCH_SCRIPT, batch_text)]

# 「覆盖率自检」那一块的表行原文（基线里就这一行：一门技术，两条覆盖项都已被
# TC-1 覆盖）。下面那些例拿它改坏一处。
COVER_ROW = "| 等价类划分 | TCOV-1～TCOV-2 | 2 | 2 | 2÷2＝100% | 100% |"

# 每一例：说明、改哪儿（文件名, 把什么, 换成什么）、丢掉哪份、期望退出码、输出里该出现的话
# （这句话以 ! 开头就表示「不该出现」）
CASES = [
    ("基线：六份齐、编号连续、对应表不留空", None, (), 0,
     ["编号技能检查通过：非空、重复、连号、悬空、形制", "机械项全过"]),
    ("缺一份文档", None, (ENV,), 1,
     ["缺这份文档", "六份不齐，编号检查与目录名比对跳过"]),
    ("覆盖项跳号",
     [(CASE, "| TCOV-1 |", "| TCOV-3 |"),
      (CASE, COVER_ROW, "| 等价类划分 | TCOV-2～TCOV-3 | 2 | 2 | 2÷2＝100% | 100% |")],
     (), 0, ["覆盖项共 2 个，都有定义处：TCOV-2、TCOV-3", "机械项全过"]),
    ("模型缺号",
     [(MODEL, "## TM-1 示例模型", "## TM-2 示例模型"),
      (MODEL, "**唯一标识符**：TM-1", "**唯一标识符**：TM-2"),
      (MODEL, "| 需求 1 | TM-1 | 全部 |", "| 需求 1 | TM-2 | 全部 |"),
      (CASE, "| 高 | TM-1 |", "| 高 | TM-2 |")],
     (), 0, ["模型共 1 个，都有定义处：TM-2", "机械项全过"]),
    ("用例缺号",
     [(CASE, "| TC-1 | verify_a", "| TC-2 | verify_a"),
      (CASE, "| TCOV-1 | 有效等价类：甲 | TC-1 |", "| TCOV-1 | 有效等价类：甲 | TC-2 |"),
      (CASE, "| TCOV-2 | 有效等价类：乙 | TC-1 |", "| TCOV-2 | 有效等价类：乙 | TC-2 |"),
      (PROC, "1. TC-1", "1. TC-2")],
     (), 0, ["用例共 1 个，都有定义处：TC-2", "机械项全过"]),
    ("规程缺号",
     [(PROC, "## TP-1 主干", "## TP-2 主干"),
      (PROC, "**唯一标识符**：TP-1", "**唯一标识符**：TP-2"),
      (PROC, "| 脚本批 | TP-1 |", "| 脚本批 | TP-2 |")],
     (), 0, ["规程共 1 个，都有定义处：TP-2", "机械项全过"]),
    ("数据项缺号",
     [(DATA, "| DATA-1 |", "| DATA-2 |"),
      (CASE, "按 DATA-1 取一段文本", "按 DATA-2 取一段文本")],
     (), 0, ["数据项共 1 个，都有定义处：DATA-2", "机械项全过"]),
    ("环境项缺号",
     [(ENV, "| ENV-1 |", "| ENV-2 |"),
      (PROC, "ENV-1 就位", "ENV-2 就位")],
     (), 0, ["环境项共 1 个，都有定义处：ENV-2", "机械项全过"]),
    ("决策缺号", (DECISION, "| DEC-1 |", "| DEC-3 |"), (), 1, "编号不是从 1 起连续"),
    ("模型两个同号标题",
     (MODEL, "## TM-1 示例模型", "## TM-1 示例模型\n\n## TM-1 重复模型"), (), 1,
     "编号重复定义：TM-1 出现 2 处"),
    ("规程两个同号标题",
     (PROC, "## TP-1 主干", "## TP-1 主干\n\n## TP-1 重复"), (), 1,
     "编号重复定义：TP-1 出现 2 处"),
    ("覆盖项两行同号",
     (CASE, "| TCOV-2 |", "| TCOV-1 |"), (), 1,
     ["编号重复定义：TCOV-1 出现 2 处", "覆盖项表里共 2 行，编号有 1 个，对不上"]),
    ("覆盖项两个编号各两行",
     (CASE,
      "| TCOV-1 | valid_class_a | 有效等价类：甲 | 高 | TM-1 |\n"
      "| TCOV-2 | valid_class_b | 有效等价类：乙 | 高 | TM-1 |",
      "| TCOV-2 | valid_class_b | 有效等价类：乙 | 高 | TM-1 |\n"
      "| TCOV-2 | valid_class_b2 | 有效等价类：乙二 | 高 | TM-1 |\n"
      "| TCOV-1 | valid_class_a | 有效等价类：甲 | 高 | TM-1 |\n"
      "| TCOV-1 | valid_class_a2 | 有效等价类：甲二 | 高 | TM-1 |"),
     (), 1, ["编号重复定义：TCOV-1 出现 2 处", "编号重复定义：TCOV-2 出现 2 处"]),
    ("用例两行同号",
     (CASE, "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |",
      "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |\n"
      "| TC-1 | verify_b | 验证乙 | 高 | 输入乙 | 输出乙 | 落在输出上 |"),
     (), 1, "编号重复定义：TC-1 出现 2 处"),
    ("数据项两行同号",
     (DATA, "| DATA-1 | demo_text | 一段文本 | 不需要 |",
      "| DATA-1 | demo_text | 一段文本 | 不需要 |\n"
      "| DATA-1 | demo_text2 | 另一段文本 | 不需要 |"),
     (), 1, "编号重复定义：DATA-1 出现 2 处"),
    ("环境项两行同号",
     (ENV, "| ENV-1 | interpreter | 解释器 | Python 3 |",
      "| ENV-1 | interpreter | 解释器 | Python 3 |\n"
      "| ENV-1 | interpreter2 | 解释器二 | Python 3 |"),
     (), 1, "编号重复定义：ENV-1 出现 2 处"),
    ("决策两行同号且缺 DEC-1：重复与连号两条都要报",
     (DECISION, "| DEC-1 |", "| DEC-2 |"), (), 1,
     ["编号重复定义：DEC-2 出现 2 处", "编号不是从 1 起连续"]),
    ("覆盖项首格不是编号",
     (CASE, "| TCOV-2 | valid_class_b |", "| TCOV-2（补） | valid_class_b |"), (), 1,
     "覆盖项表里共 2 行，编号有 1 个，对不上"),
    ("用例首格不是编号",
     (CASE, "| TC-1 | verify_a", "| TC-1（补） | verify_a"), (), 1,
     "用例表里共 1 行，编号有 0 个，对不上"),
    ("用例分两张表：行数按两张合起来数",
     [(CASE, "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |",
       "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |\n\n"
       "| 唯一标识符 | 英文名 | 目标 | 风险等级 | 输入 | 预期结果 | 判据落在哪一层 |\n"
       "|:---|:---|:---|:---|:---|:---|:---|\n"
       "| TC-2 | verify_b | 验证乙 | 高 | 输入乙 | 输出乙 | 落在输出上 |"),
      (CASE, "| TCOV-2 | 有效等价类：乙 | TC-1 |", "| TCOV-2 | 有效等价类：乙 | TC-2 |"),
      (PROC, "1. TC-1", "1. TC-1、TC-2")],
     (), 0, "机械项全过"),
    # 没表、只用标题或加粗定义：行数对比没有分母，不该报；但编号技能的 names 要照
    # 用例表的英文名派生目录名，没有表就派生失败，报成规程文档的错误。
    ("用例只用标题定义、没有用例表：不报行数对不上，但编号技能派生名字报错",
     (CASE,
      "| 唯一标识符 | 英文名 | 目标 | 风险等级 | 输入 | 预期结果 | 判据落在哪一层 |\n"
      "|:---|:---|:---|:---|:---|:---|:---|\n"
      "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |",
      "### TC-1 验证甲"),
     (), 1, ["查不到这条用例的定义", "!对不上"]),
    ("覆盖项只用加粗定义、没有覆盖项表：不报行数对不上",
     (CASE,
      "| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |\n"
      "|:---|:---|:---|:---|:---|\n"
      "| TCOV-1 | valid_class_a | 有效等价类：甲 | 高 | TM-1 |\n"
      "| TCOV-2 | valid_class_b | 有效等价类：乙 | 高 | TM-1 |",
      "**TCOV-1 定义**\n\n**TCOV-2 定义**"),
     (), 0, ["!对不上", "没找到覆盖项清单表"]),
    ("没有覆盖项清单表也没有任何定义：提示与报错都出现",
     (CASE,
      "| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |\n"
      "|:---|:---|:---|:---|:---|\n"
      "| TCOV-1 | valid_class_a | 有效等价类：甲 | 高 | TM-1 |\n"
      "| TCOV-2 | valid_class_b | 有效等价类：乙 | 高 | TM-1 |",
      ""),
     (), 1, ["系列 TCOV- 一个编号都没有", "没找到覆盖项清单表"]),
    ("覆盖率自检的范围跨过已删空号：报错并给出改法",
     [(CASE, "| TCOV-2 | valid_class_b | 有效等价类：乙 | 高 | TM-1 |",
       "| TCOV-3 | valid_class_b | 有效等价类：乙 | 高 | TM-1 |"),
      (CASE, "| TCOV-2 | 有效等价类：乙 | TC-1 |", "| TCOV-3 | 有效等价类：乙 | TC-1 |"),
      (CASE, COVER_ROW, "| 等价类划分 | TCOV-1～TCOV-3 | 3 | 2 | 2÷3＝66.7% | 100% |")],
     (), 1, ["引的编号在覆盖项清单里没有定义处：TCOV-2", "改写成逐个列"]),
    ("覆盖率自检跨空号时逐个列：不报错",
     [(CASE, "| TCOV-2 | valid_class_b | 有效等价类：乙 | 高 | TM-1 |",
       "| TCOV-3 | valid_class_b | 有效等价类：乙 | 高 | TM-1 |"),
      (CASE, "| TCOV-2 | 有效等价类：乙 | TC-1 |", "| TCOV-3 | 有效等价类：乙 | TC-1 |"),
      (CASE, COVER_ROW, "| 等价类划分 | TCOV-1、TCOV-3 | 2 | 2 | 2÷2＝100% | 100% |")],
     (), 0, "机械项全过"),
    ("覆盖项分两张表：行数按两张合起来数",
     (CASE,
      "| TCOV-1 | valid_class_a | 有效等价类：甲 | 高 | TM-1 |\n"
      "| TCOV-2 | valid_class_b | 有效等价类：乙 | 高 | TM-1 |",
      "| TCOV-1 | valid_class_a | 有效等价类：甲 | 高 | TM-1 |\n\n"
      "| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |\n"
      "|:---|:---|:---|:---|:---|\n"
      "| TCOV-2 | valid_class_b | 有效等价类：乙 | 高 | TM-1 |"),
     (), 0, "机械项全过"),
    ("覆盖项没进对应表",
     (CASE, "| TCOV-1 | 有效等价类：甲 | TC-1 |\n", ""), (), 1, "TCOV-1 没进对应表"),
    ("用例没被任何一条规程排到",
     [(CASE, "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |",
       "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |\n"
       "| TC-2 | verify_b | 验证乙 | 高 | 输入乙 | 输出乙 | 落在输出上 |"),
      (CASE, "| TCOV-2 | 有效等价类：乙 | TC-1 |", "| TCOV-2 | 有效等价类：乙 | TC-2 |"),
      (PROC, "1. TC-1", "1. TC-2")],
     (), 1, "这些用例没被任何一条规程排进去：TC-1"),
    ("对应表留空", (CASE, "| TCOV-1 | 有效等价类：甲 | TC-1 |",
                    "| TCOV-1 | 有效等价类：甲 |  |"), (), 1, "留空"),
    ("对应表那一格既没编号也没写「不可行」",
     (CASE, "| TCOV-1 | 有效等价类：甲 | TC-1 |",
      "| TCOV-1 | 有效等价类：甲 | 待定 |"), (), 1, "没有 TC- 编号、也没写「不可行」"),
    ("判为不可行的覆盖项：那一格写「不可行」，不算欠用例",
     [(CASE, "| TCOV-2 | 有效等价类：乙 | TC-1 |",
       "| TCOV-2 | 有效等价类：乙 | 不可行，未导出用例 |"),
      (CASE, COVER_ROW, "| 等价类划分 | TCOV-1 | 1 | 1 | 1÷1＝100% | 100% |")],
     (), 0, "机械项全过"),
    ("对应表引用了没写出来的用例",
     (CASE, "| TCOV-1 | 有效等价类：甲 | TC-1 |",
      "| TCOV-1 | 有效等价类：甲 | TC-9 |"), (), 1, "没有定义处"),
    ("有用例没被任何覆盖项引用",
     (CASE, "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |",
      "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |\n"
      "| TC-2 | verify_b | 验证乙 | 高 | 输入乙 | 输出乙 | 落在输出上 |"),
     (), 1, "没被任何覆盖项引用"),
    ("覆盖项追溯到一个不存在的模型",
     (CASE, "| TCOV-1 | valid_class_a | 有效等价类：甲 | 高 | TM-1 |",
      "| TCOV-1 | valid_class_a | 有效等价类：甲 | 高 | TM-9 |"), (), 1, "模型文档里没有这个模型"),
    ("模型没进「依据 → 模型」表",
     (MODEL, "| 需求 1 | TM-1 | 全部 |", ""), (), 1, "追溯断在这里"),
    ("一行挂两个模型：后一个也认，不静默丢掉",
     (MODEL, "| 需求 1 | TM-1 | 全部 |", "| 需求 1 | TM-1、TM-9 | 全部 |"),
     (), 1, "对应表里的 TM-9 在正文里找不到定义处"),
    ("用例表首栏改了名",
     (CASE, "| 唯一标识符 | 英文名 | 目标 | 风险等级 | 输入 | 预期结果 | 判据落在哪一层 |",
      "| 用例编号 | 英文名 | 目标 | 风险等级 | 输入 | 预期结果 | 判据落在哪一层 |"), (), 1, "唯一标识符"),
    ("测试数据需求多出一栏",
     (DATA, "| 唯一标识符 | 英文名 | 描述 | 重置需求 |",
      "| 唯一标识符 | 英文名 | 描述 | 重置需求 | 责任人 |"), (), 1, "多出模板没有的栏"),
    ("漏进一个禁用词",
     (ENV, "| ENV-1 | interpreter | 解释器 | Python 3 |",
      "| ENV-1 | interpreter | 解释器 | Python 3，测试脚本另行说明 |"), (), 1, "不该出现的词"),
    ("产出里还用旧栏位名「优先级」——既缺栏目又踩禁用词",
     (CASE, "| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |",
      "| 唯一标识符 | 英文名 | 描述 | 优先级 | 可追溯性 |"), (), 1, "不该出现的词"),
    ("带出了技能里的出处",
     (DATA, "| DATA-1 | demo_text | 一段文本 |",
      "| DATA-1 | demo_text | 一段文本，见 references/文档模板.md |"),
     (), 1, "不该出现的词"),
    ("「重置需求」栏留空",
     (DATA, "| DATA-1 | demo_text | 一段文本 | 不需要 |", "| DATA-1 | demo_text | 一段文本 |  |"),
     (), 1, "有一行有空栏"),
    ("用例引用了没有定义处的数据项",
     (CASE, "按 DATA-1 取一段文本", "按 DATA-9 取一段文本"), (), 1, "引用了没有定义处的 DATA-9"),
    ("规程引用了没有定义处的环境项",
     (PROC, "ENV-1 就位", "ENV-9 就位"), (), 1, "引用了没有定义处的 ENV-9"),
    ("规程标题带了中文序号、没以编号起头——认不出这条规程从哪儿起，块自然切不出用例",
     (PROC, "## TP-1 主干", "## 一、TP-1 主干"), (), 1, "没以编号起头"),
    ("数据项有定义处却没人引用",
     (CASE, "按 DATA-1 取一段文本", "用一段文本作输入"), (), 0, "定义了，但用例与规程里都没引用：DATA-1"),
    ("环境项有定义处却没人引用",
     (PROC, "ENV-1 就位", "无"), (), 0, "定义了，但用例与规程里都没引用：ENV-1"),
    ("数据项用了项目自己的编号（文档模板第二节允许跟随惯例，脚本不认这个前缀——已知边界）",
     (DATA, "| DATA-1 | demo_text | 一段文本 | 不需要 |", "| DBR-1 | demo_text | 一段文本 | 不需要 |"),
     (), 1, "系列 DATA- 一个编号都没有"),
    ("引用的编号写在「预期结果」栏里，也算引用，不误报孤儿",
     (CASE, "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |",
      "| TC-1 | verify_a | 验证甲 | 高 | 用一段文本作输入 | 输出 DATA-1 的内容 | 落在输出上 |"),
     (), 0, "!定义了，但用例与规程里都没引用"),
    ("只写了规程、没写用例规格说明——两份引用文档缺一份，孤儿判定整块跳过，不刷屏",
     None, (CASE,), 1, "!定义了，但用例与规程里都没引用"),
    ("缺决策依据文档", None, (DECISION,), 1, "缺这份文档"),
    ("决策依据的头一条被删了或被改过号——这份只增不改，编号断了就是断在这儿",
     (DECISION, "| DEC-1 |", "| DEC-2 |"), (), 1,
     ["编号不是从 1 起连续", "编号重复定义：DEC-2 出现 2 处"]),
    ("决策依据有一行空栏——「考虑过的其他做法」留空等于没写过程",
     (DECISION, "| 从测试项推的 |", "|  |"), (), 1, "有一行有空栏"),
    ("决策依据多出一栏",
     (DECISION, "| 依据 | 依据的来源 |", "| 依据 | 依据的来源 | 备注 |"),
     (), 1, "多出模板没有的栏"),

    # 决策依据分两块：「用户决策」在前（用户拍的，可以直接改），「模型决策」在后（只增不改）。
    # 分块是机械项——「依据的来源」栏只填三个值之一，哪一行归哪一块脚本判得了。
    ("「用户决策」那一块里混进一条技能定的",
     (DECISION, "| 用户给的 |", "| 技能定的 |"), (), 1, "只装「用户给的」那几条"),
    ("用户拍板的那条留在「模型决策」块里",
     (DECISION, "| 从测试项推的 |", "| 用户给的 |"), (), 1, "要单独放在「用户决策」那一块"),
    ("决策表没放在这两块里——标题改了名就认不出",
     (DECISION, "## 用户决策", "## 用户拍板的"), (), 1, "「用户决策」「模型决策」这两块"),

    # 「英文名」这一栏：给下游落成代码时照抄的名字核。
    # 期望的话都带上文件名或条目号：光写「英文名」的话，隔壁那份文档报的同类错
    # 也会让这一例假过——这一栏刚加时就是这么假过了两例。
    ("数据需求缺「英文名」栏",
     (DATA, "| 唯一标识符 | 英文名 | 描述 | 重置需求 |", "| 唯一标识符 | 描述 | 重置需求 |"),
     (), 1, "Test Data Requirements.md：缺栏目：英文名"),
    ("覆盖项缺「英文名」栏",
     (CASE, "| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |",
      "| 唯一标识符 | 描述 | 风险等级 | 可追溯性 |"), (), 1, "覆盖项清单缺栏目：英文名"),
    ("用例表缺「英文名」栏",
     (CASE, "| 唯一标识符 | 英文名 | 目标 |", "| 唯一标识符 | 目标 |"),
     (), 1, "用例表缺栏目：英文名"),
    ("规程的「英文名」没写",
     (PROC, "**英文名**：main_path\n\n", ""), (), 1, "规程缺栏目：英文名"),
    ("英文名留空",
     (DATA, "| DATA-1 | demo_text | 一段文本 | 不需要 |", "| DATA-1 |  | 一段文本 | 不需要 |"),
     (), 1, "DATA-1 的「英文名」是空的"),
    ("英文名写成中文",
     (ENV, "| ENV-1 | interpreter | 解释器 | Python 3 |",
      "| ENV-1 | 解释器 | 解释器 | Python 3 |"), (), 1, "ENV-1 的「英文名」不合形制"),
    ("英文名用了大写驼峰",
     (CASE, "| TC-1 | verify_a | 验证甲 |", "| TC-1 | VerifyA | 验证甲 |"),
     (), 1, "TC-1 的「英文名」不合形制"),
    ("英文名中间带空格",
     (ENV, "| ENV-1 | interpreter | 解释器 |", "| ENV-1 | python interpreter | 解释器 |"),
     (), 1, "ENV-1 的「英文名」不合形制"),
    ("英文名拿编号起头——下游再拼一次编号就成了 tcov_1_tcov_1_…",
     (CASE, "| TCOV-1 | valid_class_a | 有效等价类：甲 |",
      "| TCOV-1 | tcov_1_valid_class_a | 有效等价类：甲 |"), (), 1, "TCOV-1 的「英文名」以编号起头"),
    ("模型文档没写「英文名」——模型用加粗字段，写了几个要对得上模型数",
     (MODEL, "**英文名**：demo_model\n\n", ""), (), 1, "Model Specification.md：模型缺栏目：英文名"),
    ("决策依据也给加了英文名栏——它是过程记录，不给名字",
     (DECISION, "| 依据 | 依据的来源 |", "| 依据 | 依据的来源 | 英文名 |"),
     (), 1, "Decision Basis.md：多出模板没有的栏"),

    # 用例那份按模板分四块写。多出来的顶层小节只是提示、不判错（「成品落点」现在
    # 归 skill-upper 的落地方案管，写进用例那份就是多出来的那一类）。
    ("用例那份里多出一个顶层小节（「成品落点」就是这种）",
     (CASE, "## 四、覆盖率自检",
      "## 五、成品落点\n\n| 成品 |\n|:---|\n"
      "| `tests/demo/test_demo.py` |\n\n## 四、覆盖率自检"), (), 0,
     "有模板四块之外的顶层小节"),

    # 「执行器」「改动文件」两栏：取值写死，每条规程都要有。
    ("规程缺「执行器」栏",
     (PROC, "**执行器**：脚本。\n\n", ""), (), 1, "「执行器」栏写了 0 个"),
    ("规程缺「改动文件」栏",
     (PROC, "**改动文件**：只读。\n\n", ""), (), 1, "「改动文件」栏写了 0 个"),
    ("执行器写成第四个取值",
     (PROC, "**执行器**：脚本。", "**执行器**：人手。"), (), 1,
     "「执行器」栏的取值不在给定的几个里：人手"),
    ("改动文件写成别的说法",
     (PROC, "**改动文件**：只读。", "**改动文件**：看情况。"), (), 1,
     "「改动文件」栏的取值不在给定的几个里：看情况"),
    ("取值后面带一句括号说明也判过",
     (PROC, "**执行器**：脚本。", "**执行器**：脚本（跑命令，比退出码与盘上的文件）。"),
     (), 0, "机械项全过"),
    ("执行器栏写成两列表行也认",
     (PROC,
      """**唯一标识符**：TP-1

**英文名**：main_path

**目标**：把用例跑一遍。

**风险等级**：高。

**执行器**：脚本。

**改动文件**：只读。

**启动**：ENV-1 就位。

**有序执行测试用例**：1. TC-1

**与其他规程的关系**：无。

**停止与结束**：无。""",
      """| 唯一标识符 | TP-1 |
|:---|:---|
| 英文名 | main_path |
| 目标 | 把用例跑一遍。 |
| 风险等级 | 高 |
| 执行器 | 脚本 |
| 改动文件 | 只读 |
| 启动 | ENV-1 就位。 |
| 有序执行测试用例 | 1. TC-1 |
| 与其他规程的关系 | 无。 |
| 停止与结束 | 无。 |"""),
     (), 0, "机械项全过"),

    # 文末「各批落到哪」：无条件要写；表里要把全部规程列到。
    # 查找串用 BATCH_SCRIPT 而不是照抄一遍表：那张表加过一栏，抄第二份迟早对不上。
    ("没有「各批落到哪」这一块",
     (PROC, "\n## 各批落到哪\n\n" + BATCH_SCRIPT + "\n", ""),
     (), 1, "没有「各批落到哪」这一块"),
    ("那一块里没有表（标题写了、表没写）",
     (PROC, BATCH_SCRIPT, "（待补）"), (), 1, "「各批落到哪」里没有那张表"),
    ("表里把规程栏写成用例编号",
     (PROC, "| 脚本批 | TP-1 | 脚本 |", "| 脚本批 | TC-1 | 脚本 |"), (), 1,
     "这些规程没被「各批落到哪」那张表列到：TP-1"),
    ("表里列了一个不存在的规程",
     (PROC, "| 脚本批 | TP-1 | 脚本 |", "| 脚本批 | TP-9 | 脚本 |"), (), 1,
     "那张表里列了不存在的规程：TP-9"),

    # 「用例目录名」这一栏：落成评测用例的那几行要按执行顺序列全该规程用例的目录名。
    # 评测工具按目录名的字母序跑，名字排成什么顺序就跑成什么顺序——两段位次各两位，
    # 字母序才等于「先规程号、再规程内位次」。
    ("落成评测用例的行填了「用例目录名」，与编号技能派生的名字对得上",
     eval_batch_tweak(BATCH_MODEL), (), 0, "与编号技能派生的名字逐项对得上"),
    ("目录名少一段（没写英文名那段）",
     eval_batch_tweak(BATCH_MODEL.replace("tp01-01-TC-1-verify_a", "tp01-01-TC-1")),
     (), 1, "对不上"),
    ("目录名里规程号那段位数不够",
     eval_batch_tweak(BATCH_MODEL.replace("tp01-01-", "tp1-01-")), (), 1, "对不上"),
    ("位次与「有序执行测试用例」栏对不上",
     eval_batch_tweak(BATCH_MODEL.replace("tp01-01-", "tp01-02-")), (), 1, "对不上"),
    ("第一段的规程号不是本行「规程」栏那条",
     eval_batch_tweak(BATCH_MODEL.replace("tp01-01-", "tp02-01-")),
     (), 1, "对不上"),
    ("第三段的用例号没有定义处",
     eval_batch_tweak(BATCH_MODEL.replace("TC-1-verify_a", "TC-9-verify_a")),
     (), 1, "对不上"),
    ("第四段的英文名与用例表里那一栏不一致",
     eval_batch_tweak(BATCH_MODEL.replace("TC-1-verify_a", "TC-1-verify_b")),
     (), 1, "对不上"),
    ("落成评测用例的那一行整栏空着",
     eval_batch_tweak(BATCH_MODEL.replace("| tp01-01-TC-1-verify_a |", "|  |")),
     (), 1, "「用例目录名」栏是空的"),

    # 第四块「覆盖率自检」：一行一门选定的技术，记 T、N、C 与完成准则要求。
    # 第 6 步自检的结论落在这一块，所以缺了报错。脚本核的是机械项——T 等于那一栏
    # 列出来的条数、N 等于这些编号在对应表里非空的条数、覆盖率栏的算式算得对、
    # 引的编号都有定义处。T 该是几（那要拿各技术的算式核模型）脚本核不了。
    ("覆盖率自检那一块整个不在",
     (CASE, "## 四、覆盖率自检", "## 四、别的块"), (), 1, "没有「覆盖率自检」这一块"),
    ("覆盖率自检块和表头在但暂无数据行：机械核对放行",
     (CASE, COVER_ROW, ""), (), 0, "覆盖率自检表暂无数据行"),
    ("覆盖率自检的表少一栏",
     (CASE, "| 技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T | 完成准则要求 |",
      "| 技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T |"), (), 1, "没有那张表"),
    ("覆盖项编号栏引了清单里没有的号",
     (CASE, COVER_ROW, COVER_ROW.replace("TCOV-1～TCOV-2", "TCOV-1～TCOV-9")),
     (), 1, "没有定义处"),
    ("覆盖项编号栏写了个认不出的段",
     (CASE, COVER_ROW, COVER_ROW.replace("TCOV-1～TCOV-2", "TCOV-1-2")),
     (), 1, "认不出这几段"),
    ("T 与那一栏列出的条数对不上",
     (CASE, COVER_ROW, COVER_ROW.replace("| 2 | 2 | 2÷2＝100% |", "| 3 | 2 | 3÷3＝100% |")),
     (), 1, "「覆盖项总数 T」写的是 3，这一栏列了 2 条"),
    ("N 比 T 还大",
     (CASE, COVER_ROW, COVER_ROW.replace("| 2 | 2 | 2÷2＝100% |", "| 2 | 3 | 3÷2＝150% |")),
     (), 1, "「已被用例覆盖 N」写的是 3"),
    ("N 与对应表里非空的行数对不上",
     (CASE, COVER_ROW, COVER_ROW.replace("| 2 | 2 | 2÷2＝100% |", "| 2 | 1 | 1÷2＝50% |")),
     (), 1, "对应表里这些编号只有 2 条非空"),
    ("覆盖率栏算错了",
     (CASE, COVER_ROW, COVER_ROW.replace("2÷2＝100%", "2÷2＝80%")),
     (), 1, "按 2÷2 算应是 100%"),
    ("覆盖率栏形制不对（写成小数）",
     (CASE, COVER_ROW, COVER_ROW.replace("2÷2＝100%", "1.0")),
     (), 1, "照 N÷T＝xx.x% 写"),
    ("完成准则要求那一栏空着",
     (CASE, COVER_ROW, COVER_ROW.replace("| 100% |", "|  |")), (), 1, "有空栏"),
    ("清单里有覆盖项没进这一块：报提示，不报错",
     (CASE, COVER_ROW, "| 等价类划分 | TCOV-1 | 1 | 1 | 1÷1＝100% | 100% |"),
     (), 0, "没进「覆盖率自检」的任何一行"),

    # 上面那几条查的是「判得对不对」，这四条查的是「输入刁一点会不会把自己搞坏」：
    # 崩、误报、误提示、拖死，四种都不该有。
    ("T 栏写成上标数字：报错，不是崩（'²'.isdigit() 是 True，int('²') 会抛）",
     (CASE, COVER_ROW, COVER_ROW.replace("| 2 | 2 | 2÷2＝100% |", "| ² | 2 | 2÷2＝100% |")),
     (), 1, "「覆盖项总数 T」写的是 ²"),
    ("N 栏写成圈号数字：报错，不是崩",
     (CASE, COVER_ROW, COVER_ROW.replace("| 2 | 2 | 2÷2＝100% |", "| 2 | ① | 2÷2＝100% |")),
     (), 1, "「已被用例覆盖 N」写的是 ①"),
    ("编号栏的范围写成天文数字：报错，不是把脚本拖死",
     (CASE, COVER_ROW, COVER_ROW.replace("TCOV-1～TCOV-2", "TCOV-1～TCOV-999999999")),
     (), 1, "认不出这几段"),
    ("对应表多一栏「序号」：按表头名取栏，不该误报成「没有非空的行」",
     (CASE, "| 覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号 |\n|:---|:---|:---|\n"
      "| TCOV-1 | 有效等价类：甲 | TC-1 |\n| TCOV-2 | 有效等价类：乙 | TC-1 |",
      "| 序号 | 覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号 |\n|:---|:---|:---|:---|\n"
      "| 1 | TCOV-1 | 有效等价类：甲 | TC-1 |\n| 2 | TCOV-2 | 有效等价类：乙 | TC-1 |"),
     (), 0, "覆盖率自检 1 行"),
    ("有一行报了错，就不要再报「这些编号没进任何一行」——它们明明写在那一行里",
     (CASE, COVER_ROW, COVER_ROW.replace("| 100% |", "|  |")),
     (), 1, "!没进「覆盖率自检」的任何一行"),

    # 「六份里不许出现的东西」：只剩具体环境名三个词，查五份（不查 Decision Basis.md
    # ——那一份记的是过程，「当时定的是本机 Windows」是照实记，不是违规）；落地方式
    # 的名字、配置文件名、判据目录名不再按词查，改由通用规则约束。
    ("落地方式的名字不再是禁用词：模型里出现 skill-up 也判过",
     (MODEL, "**目标**：示例用的一小块。", "**目标**：示例用的一小块，按 skill-up 那份方案跑。"),
     (), 0, "机械项全过"),
    ("落地方式自己的配置文件名不再是禁用词：数据需求里出现 eval.yaml 也判过",
     (DATA, "| DATA-1 | demo_text | 一段文本 | 不需要 |",
      "| DATA-1 | demo_text | 一段文本，写在 eval.yaml 里 | 不需要 |"),
     (), 0, "机械项全过"),
    ("通用稿里点名了具体环境",
     (ENV, "| ENV-1 | interpreter | 解释器 | Python 3 |",
      "| ENV-1 | interpreter | 解释器 | Python 3，跑在 Docker 里 |"), (), 1, "不该出现的词：Docker"),
    ("决策依据里照实记下当时定的是哪一种具体环境——这一份豁免，不报",
     (DECISION, "| 用户点名的那一处最怕出错 | 用户给的 |",
      "| 用户点名的那一处最怕出错，当时定的是本机 Windows | 用户给的 |"), (), 0, "机械项全过"),
    ("决策依据里记下选了哪个落地方式——名字不再按词查，照样判过",
     (DECISION, "| DEC-1 | 第 0 步 | 风险等级：取值分歧那一处判高，其余判中 |",
      "| DEC-1 | 第 0 步 | 测评方案取 skill-up；风险等级：取值分歧那一处判高，其余判中 |"),
     (), 0, "机械项全过"),

    # 「判据落在哪一层」这一栏：栏在不在、取值对不对、与规程的「执行器」对不对得上。
    # 这一栏决定用例落成什么形式，也是「各批落到哪」分批的依据——写错了不会有人喊。
    ("「判据落在哪一层」栏取值不在给定的两个里",
     (CASE, "| 输出甲 | 落在输出上 |", "| 输出甲 | 看输出 |"), (), 1, "取值不在给定的两个里"),
    ("「判据落在哪一层」栏是空的",
     (CASE, "| 输出甲 | 落在输出上 |", "| 输出甲 |  |"), (), 1, "「判据落在哪一层」栏是空的"),
    ("用例表整个没有「判据落在哪一层」栏——更早的版本上没有它，只提示不判错",
     (CASE,
      "| 唯一标识符 | 英文名 | 目标 | 风险等级 | 输入 | 预期结果 | 判据落在哪一层 |\n"
      "|:---|:---|:---|:---|:---|:---|:---|\n"
      "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |",
      "| 唯一标识符 | 英文名 | 目标 | 风险等级 | 输入 | 预期结果 |\n"
      "|:---|:---|:---|:---|:---|:---|\n"
      "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 |"),
     (), 0, "用例表里没有「判据落在哪一层」这一栏"),
    ("「执行器」是脚本的规程，排了一条「要读执行过程」的用例——脚本读不回它",
     (CASE, "| 输出甲 | 落在输出上 |", "| 输出甲 | 要读执行过程 |"), (), 1, "脚本读不回"),
    ("一格里带转义的竖线（写命令行时是常事），后面那几栏不许整个错位",
     (CASE, "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |",
      "| TC-1 | verify_a | 验证甲 | 高 | 跑 `cat x \\| python y.py` | 输出甲 | 落在输出上 |"),
     (), 0, "机械项全过"),

    # 用例表里「目标」「输入」「预期结果」三栏逐行不能空：空着一格是静默的，
    # 读的人当它是「没写」，落成的人当它是「随便」。
    ("用例的「输入」栏是空的",
     (CASE, "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |",
      "| TC-1 | verify_a | 验证甲 | 高 |  | 输出甲 | 落在输出上 |"),
     (), 1, "「输入」栏是空的"),
    ("用例的「预期结果」栏是空的",
     (CASE, "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 | 输出甲 | 落在输出上 |",
      "| TC-1 | verify_a | 验证甲 | 高 | 按 DATA-1 取一段文本 |  | 落在输出上 |"),
     (), 1, "「预期结果」栏是空的"),
]


# 打目录名要英文名，基线的用例表没有这一栏；这一份手写的规程文本配下面那份名字表，
# 用来试「清单漏一条 / 同一条写两遍 / 一条规程一行 / 没有执行器栏」——基线只有一条
# 规程、一条用例，这几种在那边造不出来。
PROC_TEXT_TWO = """# 测试规程规格说明

## TP-1 主干

**唯一标识符**：TP-1

**有序执行测试用例**：TC-1、TC-2

## 各批落到哪

| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |
|:---|:---|:---|:---|:---|:---|
| 模型批 | TP-1 | 子代理 | `evals/demo/cases/` | tp01-01-TC-1-verify_a、tp01-02-TC-2-verify_b | 判据要读一轮模型的行为 |
"""

NAMES_MAP = {1: ["tp01-01-TC-1-verify_a", "tp01-02-TC-2-verify_b"]}


def run_check(root):
    """跑一遍 check_docs，返回（退出码, 输出）。

    脚本自己崩了不当场抛出去——抛出去会把整个测试打断，后面那些例的结论也跟着
    看不到。崩了退出码记成 None，并把异常那句话拼进输出，这一例就照常报
    「退出码 None，期望 1」加「输出里没有……」，跟别的例一个形状。
    """
    buf = io.StringIO()
    old = sys.argv
    sys.argv = ["check_docs.py", str(root)]
    try:
        with contextlib.redirect_stdout(buf):
            code = check_docs.main()
    except Exception as exc:  # noqa: BLE001
        code = None
        buf.write("\n脚本自己崩了：%r" % (exc,))
    finally:
        sys.argv = old
    return code, buf.getvalue()


def make(root, tweak, drop, extra=None):
    docs = dict(BASE)
    docs["numbering.json"] = NUMBERING.read_text(encoding="utf-8")
    if extra:
        docs.update(extra)
    # 一例要改两处时就传一列三元组；只改一处仍传那一个三元组本身
    for name, old, new in ([tweak] if isinstance(tweak, tuple) else (tweak or [])):
        if old not in docs[name]:
            raise AssertionError("测试自己写错了：%s 里找不到要替换的那段" % name)
        docs[name] = docs[name].replace(old, new)
    for name, text in docs.items():
        if name in drop:
            continue
        (root / name).write_text(text, encoding="utf-8")


def judge(title, code, out, want_code, want_text):
    """一条例该不该过。返回该报的毛病（空列表表示过了）。

    want_text 给一条话，或一列话；每条以 ! 开头表示「不该出现」。
    """
    problems = []
    if code != want_code:
        problems.append("退出码 %s，期望 %s" % (code, want_code))
    for want in ([want_text] if isinstance(want_text, str) else want_text):
        if want.startswith("!"):
            if want[1:] in out:
                problems.append("输出里不该有「%s」" % want[1:])
        elif want not in out:
            problems.append("输出里没有「%s」" % want)
    return problems


def check_pipe_utf8():
    """输出被重定向到管道时按 UTF-8 吐字节，中文交到下一环手上不是「���」。

    上面那些例走的是重定向到 StringIO，验的是判得对不对，验不到「字节按什么编码
    落下来」。这条真的开一个子进程、接一根管道，验拿回来的那串字节。

    PYTHONIOENCODING 特意设成 gbk——本机管道上默认就是它；不设的话管道编码本来
    就是 UTF-8，这条在哪台机器上都验不到东西。
    """
    root = Path(tempfile.mkdtemp(prefix="check-docs-utf8-"))
    try:
        make(root, None, ())
        proc = subprocess.run(
            [sys.executable, os.path.abspath(check_docs.__file__), str(root)],
            capture_output=True, env=dict(os.environ, PYTHONIOENCODING="gbk"))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    if proc.returncode != 0:
        return ["退出码 %s，期望 0" % proc.returncode]
    try:
        text = proc.stdout.decode("utf-8")
    except UnicodeDecodeError as exc:
        return ["吐出来的字节按 UTF-8 解不开：%s" % exc]
    if "检查目录：" not in text:
        return ["按 UTF-8 解出来的文本里找不到中文提示，实际开头是：%r" % text[:60]]
    return []


def check_missing_numbering_script():
    """技能旁边没有 numbering-manager 时退 2，提示找不到编号技能脚本。

    真把 check_docs.py 与 SKILL.md 拷进一个没有兄弟 numbering-manager 的目录跑：
    NUMBERING 在 import 时就按脚本位置算好，只能起子进程验。
    """
    tmp = Path(tempfile.mkdtemp(prefix="check-docs-nonum-"))
    try:
        skill = tmp / "plugin" / "skills" / "test-case-design"
        (skill / "scripts").mkdir(parents=True)
        shutil.copyfile(SKILL_DIR / "scripts" / "check_docs.py",
                        skill / "scripts" / "check_docs.py")
        shutil.copyfile(SKILL_DIR / "SKILL.md", skill / "SKILL.md")
        root = tmp / "out"
        root.mkdir()
        make(root, None, ())
        proc = subprocess.run(
            [sys.executable, os.path.abspath(skill / "scripts" / "check_docs.py"),
             str(root)], capture_output=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    try:
        text = proc.stdout.decode("utf-8")
    except UnicodeDecodeError as exc:
        return ["输出按 UTF-8 解不开：%s" % exc]
    problems = []
    if proc.returncode != 2:
        problems.append("退出码 %s，期望 2" % proc.returncode)
    if "找不到编号技能脚本" not in text:
        problems.append("输出里没有「找不到编号技能脚本」：%r" % text[:200])
    return problems


def check_non_utf8_doc():
    """某份产出不是 UTF-8 时退 2，提示读不了文档。"""
    root = Path(tempfile.mkdtemp(prefix="check-docs-utf8bad-"))
    try:
        make(root, None, ())
        (root / ENV).write_bytes("测试环境需求".encode("gbk"))
        code, out = run_check(root)
    finally:
        shutil.rmtree(root, ignore_errors=True)
    problems = []
    if code != 2:
        problems.append("退出码 %s，期望 2" % code)
    if "读不了文档" not in out:
        problems.append("输出里没有「读不了文档」：%r" % out[:200])
    return problems


def check_field_values_forms():
    """「执行器」的两种写法都收：加粗字段、两列表行。

    上面那些例走的都是加粗字段。示例文档用的是两列表行（「| 执行器 | 脚本 |」），
    那种写法不认的话，照示例写的产出会被判成「一栏都没有」。

    field_values 还没写时返回一条毛病而不是抛 AttributeError——这条是「另起
    一条」，抛出去会把整个脚本打断，前面那些例的结论也跟着看不到。
    """
    if not hasattr(check_docs, "field_values"):
        return ["check_docs 里还没有 field_values()"]
    bold = "**执行器**：脚本。\n"
    row = ("| 唯一标识符 | TP-1 |\n|:---|:---|\n"
           "| 英文名 | main_path |\n| 执行器 | 控制器（照分流规则跑） |\n")
    problems = []
    got_bold = check_docs.field_values(bold, "执行器")
    if got_bold != ["脚本。"]:
        problems.append("加粗字段那种写法收成了 %r" % (got_bold,))
    got_row = check_docs.field_values(row, "执行器")
    if got_row != ["控制器（照分流规则跑）"]:
        problems.append("两列表行那种写法收成了 %r" % (got_row,))
    return problems


def check_batches_missing_tp():
    """两条规程、表里只列了一条：要把漏的那条点名报出来。

    上面那些例的基线只有一条规程，「漏一条」在那边造不出来，所以单起一条：
    不铺一整套产出，直接把一段规程文档喂给 check_batches，接住它打印的话。

    check_batches 还没写时返回一条毛病而不是抛 AttributeError——这条是「另起
    一条」，抛出去会把整个脚本打断，前面那些例的结论也跟着看不到。
    """
    if not hasattr(check_docs, "check_batches"):
        return ["check_docs 里还没有 check_batches()"]
    text = ("# 测试规程规格说明\n\n"
            "## TP-1 主干\n\n**唯一标识符**：TP-1\n\n**英文名**：main_path\n\n"
            "**执行器**：脚本。\n\n**改动文件**：只读。\n\n**有序执行测试用例**：1. TC-1\n\n"
            "## TP-2 收尾\n\n**唯一标识符**：TP-2\n\n**英文名**：tail\n\n"
            "**执行器**：脚本。\n\n**改动文件**：只读。\n\n**有序执行测试用例**：1. TC-1\n\n"
            "## 各批落到哪\n\n"
            "| 批次 | 规程 | 执行器 | 落到哪 | 说明 |\n|:---|:---|:---|:---|:---|\n"
            "| 脚本批 | TP-1 | 脚本 | `tests/demo/test_demo.py` | 判据落在命令上 |\n")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        check_docs.check_batches(text, check_docs.Report(), {1, 2},
                                 {1: ["tp01-01-TC-1-verify_a"]})
    out = buf.getvalue()
    if "TP-2" not in out:
        return ["两条规程、表里只列了 TP-1，没报出漏掉的 TP-2；实际输出：%r" % out]
    return []


def check_case_dirs_list():
    """清单漏一条、同一条写两遍、一条规程一行、没有「执行器」栏：四种都要合规矩。

    上面那些例的基线只有一条规程、一条用例，这几种在那边造不出来，所以单起一条：
    直接把一段规程文本喂给 check_batches，接住它打印的话。

    check_batches 还没写时返回一条毛病而不是抛 AttributeError——这条是「另起
    一条」，抛出去会把整个脚本打断，前面那些例的结论也跟着看不到。
    """
    if not hasattr(check_docs, "check_batches"):
        return ["check_docs 里还没有 check_batches()"]
    # 表里没有「执行器」栏的那一版：判不出哪几行是评测批，整块跳过、不报错。
    # 「规程」栏跟着列全两条规程，好让 check_batches 自己那部分不报错——这一条
    # 单独看的就是「跳过时一处错也不报」，不是「报了个假错」。
    no_executor = (PROC_TEXT_TWO
                   .replace("| 批次 | 规程 | 执行器 | 落到哪 |",
                            "| 批次 | 规程 | 落到哪 |")
                   .replace("|:---|:---|:---|:---|:---|:---|",
                            "|:---|:---|:---|:---|:---|")
                   .replace("| 模型批 | TP-1 | 子代理 |", "| 模型批 | TP-1、TP-2 |"))
    # 每一例：说明、喂进去的规程文本、喂给 check_batches 的规程集合、期望的报错处数、
    # 输出里该出现的话（没有就空串）。规程集合逐例给：表里只列 TP-1 的，就传 {1}，
    # 不然 check_batches 自己那条「漏列了 TP-2」会先报一处，把这一例的期望带偏。
    variants = [
        ("对得上时不该报错", PROC_TEXT_TWO, {1}, 0, ""),
        ("清单漏一条",
         PROC_TEXT_TWO.replace("tp01-01-TC-1-verify_a、tp01-02-TC-2-verify_b",
                               "tp01-01-TC-1-verify_a"),
         {1}, 1, "目录名清单里少"),
        ("清单里同一条写了两遍",
         PROC_TEXT_TWO.replace(
             "tp01-01-TC-1-verify_a、tp01-02-TC-2-verify_b",
             "tp01-01-TC-1-verify_a、tp01-02-TC-2-verify_b、tp01-02-TC-2-verify_b"),
         {1}, 1, "重复了"),
        ("一条规程一行：一格里写了两条规程",
         PROC_TEXT_TWO.replace("| 模型批 | TP-1 |", "| 模型批 | TP-1、TP-2 |"),
         {1, 2}, 1, "一条规程一行"),
        ("表里没有「执行器」栏：判不出哪几行是评测批，整块跳过，一处错也不报",
         no_executor, {1, 2}, 0, ""),
        # 跳过是可以的（不猜哪几行是评测批），但不能一声不吭：末尾照打「机械项全过」，
        # 读的人会以为「用例目录名」这一栏查过了。这两条钉的就是「跳过时留一句话」。
        ("表里没有「执行器」栏：跳过，但要说一声这一栏这次没查",
         no_executor, {1, 2}, 0, "没有「执行器」栏"),
        ("「执行器」那一格的取值不在给定的几个里：这一行查不了，要说一声",
         PROC_TEXT_TWO.replace("| 模型批 | TP-1 | 子代理 |", "| 模型批 | TP-1 | 自代理 |"),
         {1}, 0, "自代理"),
    ]
    problems = []
    for title, text, tps, want_errors, want in variants:
        rep = check_docs.Report()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            check_docs.check_batches(text, rep, tps, NAMES_MAP)
        out = buf.getvalue()
        if rep.errors != want_errors:
            problems.append("%s：报了 %d 处错，期望 %d 处；实际输出：%r"
                            % (title, rep.errors, want_errors, out))
        elif want and want not in out:
            problems.append("%s：输出里没有「%s」；实际输出：%r" % (title, want, out))
    return problems


def check_env_word_scope():
    """ENV_WORDS 那三个词都得在 SKILL.md 的那张表里列着。

    档位（哪几个词是环境名、不查决策依据）写在脚本里，词本身写在 SKILL.md 的表
    里——两处会分叉。这一条盯着：从表里删掉一个词、脚本里却还留着它，就报出来。
    """
    if not hasattr(check_docs, "ENV_WORDS") or not hasattr(check_docs, "scheme_words"):
        return ["check_docs 里还没有 ENV_WORDS / scheme_words()"]
    listed = set(check_docs.scheme_words())
    missing = [w for w in check_docs.ENV_WORDS if w not in listed]
    if missing:
        return ["ENV_WORDS 里这几个词没在 SKILL.md 的「六份里不许出现的东西」表里：%s"
                % "、".join(missing)]
    if len(listed) < len(check_docs.ENV_WORDS):
        return ["SKILL.md 那张表只解析出 %d 个词，三个具体环境名都没到" % len(listed)]
    return []


def check_rules():
    """`--rules` 不带产出目录也能跑，把判据按它检查时用的同一份来源打出来。

    这条命令是给写产出的人看的：想确认「它会拒绝什么」，跑它就行，不必去读那份
    一千多行的脚本。所以要盯住两件事——

    一、**同一份来源**：两张词表得是现解析的（与检查时同一份），脚本里的栏位与取值
    也得跟着常量走。词表改了、解析坏了、常量改了名，这里就红。
    二、**打全**：两张表里的词、写死的取值、那几栏，一个不少地打出来；漏一个，
    看的人就以为没这条规矩。
    """
    buf = io.StringIO()
    old = sys.argv
    sys.argv = ["check_docs.py", "--rules"]
    try:
        with contextlib.redirect_stdout(buf):
            code = check_docs.main()
    except Exception as exc:  # noqa: BLE001
        code = None
        buf.write("\n脚本自己崩了：%r" % (exc,))
    finally:
        sys.argv = old
    out = buf.getvalue()
    problems = []
    if code != 0:
        problems.append("退出码 %s，期望 0；输出：%s" % (code, out.strip()[:200]))
    for w in check_docs.banned_words():
        if w not in out:
            problems.append("「必须照写的几个词」表里的「%s」没打出来" % w)
    for w in check_docs.scheme_words():
        if w not in out:
            problems.append("「六份里不许出现的东西」表里的「%s」没打出来" % w)
    for w in check_docs.EXECUTORS + check_docs.CHANGES:
        if w not in out:
            problems.append("写死的取值「%s」没打出来" % w)
    for w in list(check_docs.DOCS):
        if w not in out:
            problems.append("六份里的「%s」没打出来" % w)
    for bad in ("第七份", "Implementation Specification"):
        if bad in out:
            problems.append("输出里不该再出现「%s」" % bad)
    for w in ("编号技能", "numbering.py check", "numbering.py names",
              "落地方式", "numbering.json"):
        if w not in out:
            problems.append("输出里没有「%s」" % w)
    # 节标题：脚本按标题认块，标题写错等于那一块白写，所以这几处也得打出来。
    for w in (check_docs.COVER_HEAD, check_docs.BATCH_HEAD,
              check_docs.USER_HEAD, check_docs.MODEL_HEAD,
              check_docs.PROC_ORDER_FIELD, check_docs.NAME_COL,
              check_docs.CASE_DIR_COL):
        if w not in out:
            problems.append("节标题（或那一栏的名字）「%s」没打出来" % w)
    for w in ("覆盖项", "对应表"):
        if w not in out:
            problems.append("用例规格说明四块里的「%s」没打出来" % w)
    return problems


def main():
    print("跑 %d 例\n" % len(CASES))
    bad = 0
    for title, tweak, drop, want_code, want_text in CASES:
        root = Path(tempfile.mkdtemp(prefix="check-docs-"))
        try:
            make(root, tweak, drop)
            code, out = run_check(root)
        finally:
            shutil.rmtree(root, ignore_errors=True)
        problems = judge(title, code, out, want_code, want_text)
        if problems:
            bad += 1
            print("[失败] %s" % title)
            for p in problems:
                print("       %s" % p)
            print("       —— 实际输出 ——")
            for line in out.strip().splitlines():
                print("       " + line)
        else:
            print("[通过] %s" % title)

    print("\n编号技能相关那组：缺配置、坏配置、项目配置、编号形制与悬空\n")
    for title, tweak, drop, extra, want_code, want_text in NUMBERING_CASES:
        root = Path(tempfile.mkdtemp(prefix="check-num-"))
        try:
            make(root, tweak, drop, extra)
            code, out = run_check(root)
        finally:
            shutil.rmtree(root, ignore_errors=True)
        problems = judge(title, code, out, want_code, want_text)
        if problems:
            bad += 1
            print("[失败] %s" % title)
            for p in problems:
                print("       %s" % p)
            print("       —— 实际输出 ——")
            for line in out.strip().splitlines():
                print("       " + line)
        else:
            print("[通过] %s" % title)

    # 另起一条：上面那些都走 StringIO，编码不在这条路上
    print()
    title = "输出被重定向到管道时按 UTF-8 吐字节（把本机管道默认的 GBK 也设上了）"
    problems = check_pipe_utf8()
    if problems:
        bad += 1
        print("[失败] %s" % title)
        for p in problems:
            print("       %s" % p)
    else:
        print("[通过] %s" % title)

    print()
    title = "找不到编号技能脚本：退 2，提示找不到编号技能脚本"
    problems = check_missing_numbering_script()
    if problems:
        bad += 1
        print("[失败] %s" % title)
        for p in problems:
            print("       %s" % p)
    else:
        print("[通过] %s" % title)

    print()
    title = "某份产出不是 UTF-8：退 2，提示读不了文档"
    problems = check_non_utf8_doc()
    if problems:
        bad += 1
        print("[失败] %s" % title)
        for p in problems:
            print("       %s" % p)
    else:
        print("[通过] %s" % title)

    print()
    title = "「执行器」的两种写法都收：加粗字段、两列表行"
    problems = check_field_values_forms()
    if problems:
        bad += 1
        print("[失败] %s" % title)
        for p in problems:
            print("       %s" % p)
    else:
        print("[通过] %s" % title)

    print()
    title = "两条规程、表里只列了一条：漏的那条要点名报出来"
    problems = check_batches_missing_tp()
    if problems:
        bad += 1
        print("[失败] %s" % title)
        for p in problems:
            print("       %s" % p)
    else:
        print("[通过] %s" % title)

    print()
    title = "目录名清单：漏一条、重复、一条规程一行、没有「执行器」栏，四种都合规矩"
    problems = check_case_dirs_list()
    if problems:
        bad += 1
        print("[失败] %s" % title)
        for p in problems:
            print("       %s" % p)
    else:
        print("[通过] %s" % title)

    print()
    title = "环境名那三个词都在 SKILL.md 的表里列着（两处别分叉）"
    problems = check_env_word_scope()
    if problems:
        bad += 1
        print("[失败] %s" % title)
        for p in problems:
            print("       %s" % p)
    else:
        print("[通过] %s" % title)

    print()
    title = "`--rules` 不带产出目录也能跑，把判据按同一份来源打全"
    problems = check_rules()
    if problems:
        bad += 1
        print("[失败] %s" % title)
        for p in problems:
            print("       %s" % p)
    else:
        print("[通过] %s" % title)

    print()
    if bad:
        print("%d 例没过" % bad)
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
