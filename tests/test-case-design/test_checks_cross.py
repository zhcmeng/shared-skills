#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.cross（B53–B58、W1）的测试。

    python tests/test-case-design/test_checks_cross.py
"""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = (
    HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
)
sys.path.insert(0, str(SCRIPTS))
from tcd import loader, report, vocab  # noqa: E402
from tcd.checks import cross  # noqa: E402

B53 = vocab.RULE_PROCEDURE_ORDER
B54 = vocab.RULE_PRE_TP
B55 = vocab.RULE_PRE_TC
B56 = vocab.RULE_EXECUTOR_LAYER
B57 = vocab.RULE_MUTEX_MOUNT
B58 = vocab.RULE_MODEL_TRACE
W1 = vocab.RULE_UNUSED_DATA_ENV


def run(proc=None, case=None, model=None, data=None, env=None):
    """用所需文件的最小 Docs 直接调 cross.run，返回本次 Report。"""
    files = {}
    if proc is not None:
        files[loader.FILE_PROC] = proc
    if case is not None:
        files[loader.FILE_CASE] = case
    if model is not None:
        files[loader.FILE_MODEL] = model
    if data is not None:
        files[loader.FILE_DATA] = data
    if env is not None:
        files[loader.FILE_ENV] = env
    docs = loader.Docs(Path("."), files, {}, [])
    rep = report.Report()
    cross.run(docs, rep)
    return rep


def issues_with(rep, rule):
    """取指定规则的全部 issue。"""
    return [issue for issue in rep.issues if issue.rule == rule]


def tcov_item(tcov_id, trace_refs, infeasible_reason=""):
    """构造一条最小的 coverage_items 项。"""
    return {
        "id": tcov_id,
        "infeasible_reason": infeasible_reason,
        "trace_refs": trace_refs,
    }


def trace_ref(tm_id, elements):
    """构造一条指向模型、带元素列表的 trace_refs 项。"""
    return {"tm_ref": tm_id, "element_ids": list(elements)}


class B53ProcedureOrderTests(unittest.TestCase):
    def test_b53_ordered_and_orphan_tc(self):
        # ordered_tc_refs=[] -> B53（entry_id TP-1，field procedures[0].ordered_tc_refs）
        rep = run(
            proc={"procedures": [{"id": "TP-1", "ordered_tc_refs": []}]},
            case={"cases": []},
        )
        hits = issues_with(rep, B53)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_PROC)
        self.assertEqual(hits[0].entry_id, "TP-1")
        self.assertEqual(hits[0].field, "procedures[0].ordered_tc_refs")
        self.assertEqual(hits[0].message, "规程 TP-1 的 ordered_tc_refs 不能为空")

        # TC-2 未被任何 TP 排到 -> B53（FILE_PROC，entry_id TC-2，field procedures）
        rep = run(
            proc={"procedures": [{"id": "TP-1", "ordered_tc_refs": ["TC-1"]}]},
            case={"cases": [{"id": "TC-1"}, {"id": "TC-2"}]},
        )
        hits = issues_with(rep, B53)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_PROC)
        self.assertEqual(hits[0].entry_id, "TC-2")
        self.assertEqual(hits[0].field, "procedures")
        self.assertEqual(
            hits[0].message, "TC TC-2 未被任何规程的 ordered_tc_refs 排到"
        )

        # 全部 TC 都排到 -> 通过
        rep = run(
            proc={"procedures": [{"id": "TP-1", "ordered_tc_refs": ["TC-1"]}]},
            case={"cases": [{"id": "TC-1"}]},
        )
        self.assertEqual(issues_with(rep, B53), [])

        # cases 中重复 id 去重后再判断
        rep = run(
            proc={"procedures": [{"id": "TP-1", "ordered_tc_refs": ["TC-1"]}]},
            case={"cases": [{"id": "TC-1"}, {"id": "TC-1"}]},
        )
        self.assertEqual(issues_with(rep, B53), [])

        # ordered_tc_refs 非列表跳过判空；另一个规程排到了 TC-1
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": "bad"},
                {"id": "TP-2", "ordered_tc_refs": ["TC-1"]},
            ]},
            case={"cases": [{"id": "TC-1"}]},
        )
        self.assertEqual(issues_with(rep, B53), [])


class B54PreTpTests(unittest.TestCase):
    def test_b54_pre_tp_self_and_cycle(self):
        # pre_tp_refs 含自身 -> B54 一条
        rep = run(
            proc={"procedures": [{"id": "TP-1", "pre_tp_refs": ["TP-1"]}]}
        )
        hits = issues_with(rep, B54)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_PROC)
        self.assertEqual(hits[0].entry_id, "TP-1")
        self.assertEqual(hits[0].field, "procedures[0].pre_tp_refs")
        self.assertEqual(
            hits[0].message, "规程 TP-1 的 pre_tp_refs 不能包含自身"
        )

        # TP-1 -> TP-2 -> TP-1 环 -> B54 一条且只报第一个环
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "pre_tp_refs": ["TP-2"]},
                {"id": "TP-2", "pre_tp_refs": ["TP-1"]},
                {"id": "TP-3", "pre_tp_refs": ["TP-4"]},
                {"id": "TP-4", "pre_tp_refs": ["TP-3"]},
            ]}
        )
        hits = issues_with(rep, B54)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_PROC)
        self.assertEqual(hits[0].entry_id, "TP-1")
        self.assertEqual(hits[0].field, "procedures[0].pre_tp_refs")
        self.assertEqual(
            hits[0].message, "规程前置依赖成环：TP-1 → TP-2 → TP-1"
        )

        # 环不在起点：TP-2 -> TP-3 -> TP-2，entry_id 取环中声明顺序最靠前
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "pre_tp_refs": []},
                {"id": "TP-2", "pre_tp_refs": ["TP-3"]},
                {"id": "TP-3", "pre_tp_refs": ["TP-2"]},
            ]}
        )
        hits = issues_with(rep, B54)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].entry_id, "TP-2")
        self.assertEqual(hits[0].field, "procedures[1].pre_tp_refs")
        self.assertEqual(
            hits[0].message, "规程前置依赖成环：TP-2 → TP-3 → TP-2"
        )

        # 无环多前序 -> 不报
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "pre_tp_refs": []},
                {"id": "TP-2", "pre_tp_refs": ["TP-1"]},
                {"id": "TP-3", "pre_tp_refs": ["TP-1", "TP-2"]},
            ]}
        )
        self.assertEqual(issues_with(rep, B54), [])

        # 指向不存在的规程跳过建边；自引用已单独报，不进入环图
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "pre_tp_refs": ["TP-1", "TP-9"]},
            ]}
        )
        hits = issues_with(rep, B54)
        self.assertEqual(len(hits), 1)
        self.assertIn("不能包含自身", hits[0].message)

        # pre_tp_refs 非列表安全跳过
        rep = run(
            proc={"procedures": [{"id": "TP-1", "pre_tp_refs": "bad"}]}
        )
        self.assertEqual(issues_with(rep, B54), [])

    def test_b54_multiple_self_refs_reported_once(self):
        # 同一规程多次自引用只报一条 B54
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "pre_tp_refs": ["TP-1", "TP-1", "TP-1"]},
            ]}
        )
        hits = issues_with(rep, B54)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].entry_id, "TP-1")
        self.assertEqual(hits[0].field, "procedures[0].pre_tp_refs")
        self.assertIn("不能包含自身", hits[0].message)


class B55PreTcTests(unittest.TestCase):
    def test_b55_pre_tc_order_cycle_and_cross_tp(self):
        # 自引用 -> B55 一条
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1"]}
            ]},
            case={"cases": [
                {"id": "TC-1", "pre_tc_refs": ["TC-1"]}
            ]},
        )
        hits = issues_with(rep, B55)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TC-1")
        self.assertEqual(hits[0].field, "cases[0].pre_tc_refs")
        self.assertEqual(
            hits[0].message, "用例 TC-1 的 pre_tc_refs 不能包含自身"
        )

        # TC-1 <-> TC-2 环 -> B55 一条且跳过顺序检查
        # （TC-3 排在 TC-1 前，若检查顺序本应报错）
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-3", "TC-1", "TC-2"]}
            ]},
            case={"cases": [
                {"id": "TC-1", "pre_tc_refs": ["TC-2"]},
                {"id": "TC-2", "pre_tc_refs": ["TC-1"]},
                {"id": "TC-3", "pre_tc_refs": ["TC-1"]},
            ]},
        )
        hits = issues_with(rep, B55)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TC-1")
        self.assertEqual(hits[0].field, "cases[0].pre_tc_refs")
        self.assertEqual(
            hits[0].message, "用例前置成环：TC-1 → TC-2 → TC-1"
        )

        # 同 TP 内前置排在前面 -> 通过
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-2"]}
            ]},
            case={"cases": [
                {"id": "TC-1"},
                {"id": "TC-2", "pre_tc_refs": ["TC-1"]},
            ]},
        )
        self.assertEqual(issues_with(rep, B55), [])

        # 同 TP 内前置排在后面 -> B55
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-2", "TC-1"]}
            ]},
            case={"cases": [
                {"id": "TC-1"},
                {"id": "TC-2", "pre_tc_refs": ["TC-1"]},
            ]},
        )
        hits = issues_with(rep, B55)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TC-2")
        self.assertEqual(hits[0].field, "cases[1].pre_tc_refs")
        self.assertEqual(
            hits[0].message,
            "用例 TC-2 的前置 TC-1 在规程 TP-1 中不满足顺序："
            "既不在同规程的先行位次，也不在任何前序规程（pre_tp_refs 传递闭包）内",
        )

        # TC-3 与 TC-2 同 TP，pre_tc_refs [TC-2] 但 TC-3 排在 TC-2 前 -> B55
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-3", "TC-2"]}
            ]},
            case={"cases": [
                {"id": "TC-3", "pre_tc_refs": ["TC-2"]},
                {"id": "TC-2"},
            ]},
        )
        hits = issues_with(rep, B55)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].entry_id, "TC-3")
        self.assertEqual(hits[0].field, "cases[0].pre_tc_refs")
        self.assertIn("前置 TC-2 在规程 TP-1 中不满足顺序", hits[0].message)

        # 跨 TP：TP-2 的 pre_tp_refs [TP-1]，TC-2 在 TP-2 且前置 TC-1 在 TP-1 -> 通过
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1"]},
                {"id": "TP-2", "ordered_tc_refs": ["TC-2"],
                 "pre_tp_refs": ["TP-1"]},
            ]},
            case={"cases": [
                {"id": "TC-1"},
                {"id": "TC-2", "pre_tc_refs": ["TC-1"]},
            ]},
        )
        self.assertEqual(issues_with(rep, B55), [])

        # 传递闭包豁免：TP-3 -> TP-2 -> TP-1，TC-3 在 TP-3 前置 TC-1 在 TP-1 -> 通过
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1"]},
                {"id": "TP-2", "ordered_tc_refs": [],
                 "pre_tp_refs": ["TP-1"]},
                {"id": "TP-3", "ordered_tc_refs": ["TC-3"],
                 "pre_tp_refs": ["TP-2"]},
            ]},
            case={"cases": [
                {"id": "TC-1"},
                {"id": "TC-3", "pre_tc_refs": ["TC-1"]},
            ]},
        )
        self.assertEqual(issues_with(rep, B55), [])

        # 跨 TP 但无 pre_tp_refs 关系 -> B55
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1"]},
                {"id": "TP-2", "ordered_tc_refs": ["TC-2"]},
            ]},
            case={"cases": [
                {"id": "TC-1"},
                {"id": "TC-2", "pre_tc_refs": ["TC-1"]},
            ]},
        )
        hits = issues_with(rep, B55)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].entry_id, "TC-2")
        self.assertIn("在规程 TP-2 中不满足顺序", hits[0].message)

        # TC 多宿主：每个宿主位次逐个检查，合法宿主不报、非法宿主报一条
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-2"]},
                {"id": "TP-2", "ordered_tc_refs": ["TC-2", "TC-1"]},
            ]},
            case={"cases": [
                {"id": "TC-1"},
                {"id": "TC-2", "pre_tc_refs": ["TC-1"]},
            ]},
        )
        hits = issues_with(rep, B55)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].entry_id, "TC-2")
        self.assertIn("在规程 TP-2 中不满足顺序", hits[0].message)

        # 前置 TC 不存在（B5 已报）-> 跳过，不报 B55
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1"]}
            ]},
            case={"cases": [
                {"id": "TC-1", "pre_tc_refs": ["TC-9"]}
            ]},
        )
        self.assertEqual(issues_with(rep, B55), [])

        # TC_x 未排到任何规程 -> 跳过顺序检查（B53 已报）
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1"]}
            ]},
            case={"cases": [
                {"id": "TC-1"},
                {"id": "TC-2", "pre_tc_refs": ["TC-1"]},
            ]},
        )
        self.assertEqual(issues_with(rep, B55), [])

    def test_b55_cross_tp_cycle(self):
        # 跨规程的用例前置成环：TC-1(TP-1) <-> TC-2(TP-2)
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1"]},
                {"id": "TP-2", "ordered_tc_refs": ["TC-2"]},
            ]},
            case={"cases": [
                {"id": "TC-1", "pre_tc_refs": ["TC-2"]},
                {"id": "TC-2", "pre_tc_refs": ["TC-1"]},
            ]},
        )
        hits = issues_with(rep, B55)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TC-1")
        self.assertEqual(hits[0].field, "cases[0].pre_tc_refs")
        self.assertEqual(
            hits[0].message, "用例前置成环：TC-1 → TC-2 → TC-1"
        )

        # DFS 从环外的较早顶点进入：entry_id 取环中声明顺序最靠前的 TC id
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-2", "TC-3"]},
            ]},
            case={"cases": [
                {"id": "TC-1", "pre_tc_refs": ["TC-2"]},
                {"id": "TC-2", "pre_tc_refs": ["TC-3"]},
                {"id": "TC-3", "pre_tc_refs": ["TC-2"]},
            ]},
        )
        hits = issues_with(rep, B55)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].entry_id, "TC-2")
        self.assertEqual(hits[0].field, "cases[1].pre_tc_refs")
        self.assertEqual(
            hits[0].message, "用例前置成环：TC-2 → TC-3 → TC-2"
        )

    def test_b55_duplicate_pre_tc_refs_reported_once(self):
        # 同一 (TC_x, 宿主 TP, TC_y) 只报一次，不因 pre_tc_refs 重复出现叠加
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-2"]}
            ]},
            case={"cases": [
                {"id": "TC-1", "pre_tc_refs": ["TC-2", "TC-2"]},
                {"id": "TC-2"},
            ]},
        )
        hits = issues_with(rep, B55)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].entry_id, "TC-1")
        self.assertEqual(hits[0].field, "cases[0].pre_tc_refs")
        self.assertIn("前置 TC-2 在规程 TP-1 中不满足顺序", hits[0].message)

    def test_b55_duplicate_tp_ids_distinct_hosts(self):
        # 两个规程对象同 id TP-1：宿主按规程索引区分，各检查、各报一条
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-2"]},
                {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-2"]},
            ]},
            case={"cases": [
                {"id": "TC-1", "pre_tc_refs": ["TC-2"]},
                {"id": "TC-2"},
            ]},
        )
        hits = issues_with(rep, B55)
        self.assertEqual(len(hits), 2)
        for hit in hits:
            self.assertEqual(hit.entry_id, "TC-1")
            self.assertIn("在规程 TP-1 中不满足顺序", hit.message)


class B56ExecutorLayerTests(unittest.TestCase):
    def test_b56_executor_assertion_layer_one_way(self):
        # executor=脚本 且 assertion_layer=要读执行过程 -> B56（FILE_CASE TC 字段）
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "executor": "脚本",
                 "ordered_tc_refs": ["TC-1"]}
            ]},
            case={"cases": [
                {"id": "TC-1", "assertion_layer": "要读执行过程"}
            ]},
        )
        hits = issues_with(rep, B56)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TC-1")
        self.assertEqual(hits[0].field, "cases[0].assertion_layer")
        self.assertEqual(
            hits[0].message,
            "规程 TP-1 的 executor 是「脚本」，其用例 TC-1 的 assertion_layer "
            "必须是「落在输出上」，实际是「要读执行过程」",
        )

        # 脚本全部落在输出上 -> 通过
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "executor": "脚本",
                 "ordered_tc_refs": ["TC-1"]}
            ]},
            case={"cases": [
                {"id": "TC-1", "assertion_layer": "落在输出上"}
            ]},
        )
        self.assertEqual(issues_with(rep, B56), [])

        # 控制器/子代理混有落在输出上或要读执行过程 -> 不报
        for executor, layer in (
            ("控制器", "要读执行过程"),
            ("子代理", "落在输出上"),
        ):
            rep = run(
                proc={"procedures": [
                    {"id": "TP-1", "executor": executor,
                     "ordered_tc_refs": ["TC-1"]}
                ]},
                case={"cases": [
                    {"id": "TC-1", "assertion_layer": layer}
                ]},
            )
            self.assertEqual(issues_with(rep, B56), [])

        # 同一 (TP, TC) 重复只报一次；非法枚举值跳过
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "executor": "脚本",
                 "ordered_tc_refs": ["TC-1", "TC-1", "TC-2"]}
            ]},
            case={"cases": [
                {"id": "TC-1", "assertion_layer": "要读执行过程"},
                {"id": "TC-2", "assertion_layer": "别的值"},
            ]},
        )
        hits = issues_with(rep, B56)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].entry_id, "TC-1")

        # assertion_layer 非字符串跳过
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "executor": "脚本",
                 "ordered_tc_refs": ["TC-1"]}
            ]},
            case={"cases": [{"id": "TC-1", "assertion_layer": 5}]},
        )
        self.assertEqual(issues_with(rep, B56), [])


COMBO_MODEL = {
    "id": "TM-1",
    "model_form": "组合",
    "strength": "完全组合",
    "parameters": [{"id": "P1", "name": "A", "values": ["1", "2"]}],
}

TREE_MODEL = {
    "id": "TM-2",
    "model_form": "分类树",
    "tree": {
        "id": "ROOT",
        "children": [
            {"id": "C1", "children": [
                {"id": "L1", "children": []},
                {"id": "L2", "children": []},
            ]},
            {"id": "C2", "children": [
                {"id": "L3", "children": []},
            ]},
        ],
    },
}


def combo_model_doc():
    return {
        "models": [COMBO_MODEL],
        "model_trace": [{"tm_refs": ["TM-1"]}],
    }


def tree_model_doc():
    return {
        "models": [TREE_MODEL],
        "model_trace": [{"tm_refs": ["TM-2"]}],
    }


def one_proc_one_tc(tc_id="TC-1"):
    return (
        {"procedures": [{"id": "TP-1", "ordered_tc_refs": [tc_id]}]},
        {"cases": [{"id": tc_id}]},
    )


class B57MutexMountTests(unittest.TestCase):
    def test_b57_mutex_combo_tree_only(self):
        # 组合模型 A：TC-1 覆盖 A=1 与 A=2 -> B57
        proc, case_doc = one_proc_one_tc()
        case_doc.update({
            "coverage_items": [
                tcov_item("TCOV-1", [trace_ref("TM-1", ["A=1"])]),
                tcov_item("TCOV-2", [trace_ref("TM-1", ["A=2"])]),
            ],
            "coverage_map": [
                {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-2", "tc_refs": ["TC-1"]},
            ],
        })
        rep = run(proc=proc, case=case_doc, model=combo_model_doc())
        hits = issues_with(rep, B57)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TC-1")
        self.assertEqual(hits[0].field, "coverage_map[0].tc_refs")
        self.assertEqual(
            hits[0].message,
            "用例 TC-1 在同一组合模型 TM-1 下覆盖了参数「A」的多个取值：1、2",
        )

        # 同参数同取值重复 -> 不报
        proc, case_doc = one_proc_one_tc()
        case_doc.update({
            "coverage_items": [
                tcov_item("TCOV-1", [trace_ref("TM-1", ["A=1"])]),
                tcov_item("TCOV-2", [trace_ref("TM-1", ["A=1"])]),
            ],
            "coverage_map": [
                {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-2", "tc_refs": ["TC-1"]},
            ],
        })
        rep = run(proc=proc, case=case_doc, model=combo_model_doc())
        self.assertEqual(issues_with(rep, B57), [])

        # 不可行 TCOV 不参与
        proc, case_doc = one_proc_one_tc()
        case_doc.update({
            "coverage_items": [
                tcov_item("TCOV-1", [trace_ref("TM-1", ["A=1"])]),
                tcov_item("TCOV-2", [trace_ref("TM-1", ["A=2"])],
                          infeasible_reason="条件恒假"),
            ],
            "coverage_map": [
                {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-2", "tc_refs": ["TC-1"]},
            ],
        })
        rep = run(proc=proc, case=case_doc, model=combo_model_doc())
        self.assertEqual(issues_with(rep, B57), [])

        # 字段取 TC 首次出现的 coverage_map 行（即使该行 TCOV 不可行）
        proc, case_doc = one_proc_one_tc()
        case_doc.update({
            "coverage_items": [
                tcov_item("TCOV-0", [], infeasible_reason="条件恒假"),
                tcov_item("TCOV-1", [trace_ref("TM-1", ["A=1"])]),
                tcov_item("TCOV-2", [trace_ref("TM-1", ["A=2"])]),
            ],
            "coverage_map": [
                {"tcov": "TCOV-0", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-2", "tc_refs": ["TC-1"]},
            ],
        })
        rep = run(proc=proc, case=case_doc, model=combo_model_doc())
        hits = issues_with(rep, B57)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].field, "coverage_map[0].tc_refs")

        # 分类树：顶层分类 C1 下覆盖 L1 与 L2 -> B57
        proc, case_doc = one_proc_one_tc("TC-2")
        case_doc.update({
            "coverage_items": [
                tcov_item("TCOV-3", [trace_ref("TM-2", ["L1"])]),
                tcov_item("TCOV-4", [trace_ref("TM-2", ["L2"])]),
            ],
            "coverage_map": [
                {"tcov": "TCOV-3", "tc_refs": ["TC-2"]},
                {"tcov": "TCOV-4", "tc_refs": ["TC-2"]},
            ],
        })
        rep = run(proc=proc, case=case_doc, model=tree_model_doc())
        hits = issues_with(rep, B57)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TC-2")
        self.assertEqual(hits[0].field, "coverage_map[0].tc_refs")
        self.assertEqual(
            hits[0].message,
            "用例 TC-2 在同一分类树模型 TM-2 下覆盖了顶层分类「C1」的多个叶节点："
            "L1、L2",
        )

        # 同一顶层分类只覆盖同一叶重复 -> 不报
        proc, case_doc = one_proc_one_tc("TC-2")
        case_doc.update({
            "coverage_items": [
                tcov_item("TCOV-3", [trace_ref("TM-2", ["L1"])]),
                tcov_item("TCOV-4", [trace_ref("TM-2", ["L1"])]),
            ],
            "coverage_map": [
                {"tcov": "TCOV-3", "tc_refs": ["TC-2"]},
                {"tcov": "TCOV-4", "tc_refs": ["TC-2"]},
            ],
        })
        rep = run(proc=proc, case=case_doc, model=tree_model_doc())
        self.assertEqual(issues_with(rep, B57), [])

        # 不同顶层分类各取一叶 -> 不报
        proc, case_doc = one_proc_one_tc("TC-2")
        case_doc.update({
            "coverage_items": [
                tcov_item("TCOV-3", [trace_ref("TM-2", ["L1"])]),
                tcov_item("TCOV-4", [trace_ref("TM-2", ["L3"])]),
            ],
            "coverage_map": [
                {"tcov": "TCOV-3", "tc_refs": ["TC-2"]},
                {"tcov": "TCOV-4", "tc_refs": ["TC-2"]},
            ],
        })
        rep = run(proc=proc, case=case_doc, model=tree_model_doc())
        self.assertEqual(issues_with(rep, B57), [])

        # 同一 TC 同时覆盖组合与分类树两个模型 -> 分别报两条
        proc, case_doc = one_proc_one_tc()
        case_doc.update({
            "coverage_items": [
                tcov_item("TCOV-1", [trace_ref("TM-1", ["A=1"])]),
                tcov_item("TCOV-2", [trace_ref("TM-1", ["A=2"])]),
                tcov_item("TCOV-3", [trace_ref("TM-2", ["L1"])]),
                tcov_item("TCOV-4", [trace_ref("TM-2", ["L2"])]),
            ],
            "coverage_map": [
                {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-2", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-3", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-4", "tc_refs": ["TC-1"]},
            ],
        })
        rep = run(
            proc=proc,
            case=case_doc,
            model={
                "models": [COMBO_MODEL, TREE_MODEL],
                "model_trace": [{"tm_refs": ["TM-1", "TM-2"]}],
            },
        )
        hits = issues_with(rep, B57)
        self.assertEqual(len(hits), 2)
        self.assertIn("TM-1", hits[0].message)
        self.assertIn("TM-2", hits[1].message)

        # 等价类/状态转移/场景模型同 TC 覆盖多项 -> 不报
        other_models = [
            {"id": "TM-3", "model_form": "等价类"},
            {"id": "TM-4", "model_form": "状态转移"},
            {"id": "TM-5", "model_form": "场景"},
        ]
        proc, case_doc = one_proc_one_tc()
        case_doc.update({
            "coverage_items": [
                tcov_item("TCOV-5", [trace_ref("TM-3", ["E1"])]),
                tcov_item("TCOV-6", [trace_ref("TM-3", ["E2"])]),
                tcov_item("TCOV-7", [trace_ref("TM-4", ["S1"])]),
                tcov_item("TCOV-8", [trace_ref("TM-4", ["S2"])]),
                tcov_item("TCOV-9", [trace_ref("TM-5", ["SC1"])]),
                tcov_item("TCOV-10", [trace_ref("TM-5", ["SC2"])]),
            ],
            "coverage_map": [
                {"tcov": "TCOV-5", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-6", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-7", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-8", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-9", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-10", "tc_refs": ["TC-1"]},
            ],
        })
        rep = run(
            proc=proc,
            case=case_doc,
            model={
                "models": other_models,
                "model_trace": [
                    {"tm_refs": ["TM-3", "TM-4", "TM-5"]}
                ],
            },
        )
        self.assertEqual(issues_with(rep, B57), [])

    def test_b57_same_tcov_multiple_rows_counted_once(self):
        # 同一 TCOV 经多行 coverage_map 挂到 TC-1：只计一次，仍报一条 B57
        proc, case_doc = one_proc_one_tc()
        case_doc.update({
            "coverage_items": [
                tcov_item("TCOV-1", [trace_ref("TM-1", ["A=1"])]),
                tcov_item("TCOV-2", [trace_ref("TM-1", ["A=2"])]),
            ],
            "coverage_map": [
                {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-2", "tc_refs": ["TC-1"]},
            ],
        })
        rep = run(proc=proc, case=case_doc, model=combo_model_doc())
        hits = issues_with(rep, B57)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].entry_id, "TC-1")
        self.assertEqual(hits[0].field, "coverage_map[0].tc_refs")
        self.assertEqual(
            hits[0].message,
            "用例 TC-1 在同一组合模型 TM-1 下覆盖了参数「A」的多个取值：1、2",
        )

    def test_b57_duplicate_leaf_id_uses_first_top(self):
        # 重复叶 id L1 同时出现在 C1 与 C2：按声明顺序归入首个顶层分类 C1
        tree = {
            "id": "ROOT",
            "children": [
                {"id": "C1", "children": [
                    {"id": "L1", "children": []},
                    {"id": "L2", "children": []},
                ]},
                {"id": "C2", "children": [
                    {"id": "L1", "children": []},
                    {"id": "L3", "children": []},
                ]},
            ],
        }
        proc, case_doc = one_proc_one_tc("TC-2")
        case_doc.update({
            "coverage_items": [
                tcov_item("TCOV-3", [trace_ref("TM-2", ["L1"])]),
                tcov_item("TCOV-4", [trace_ref("TM-2", ["L2"])]),
            ],
            "coverage_map": [
                {"tcov": "TCOV-3", "tc_refs": ["TC-2"]},
                {"tcov": "TCOV-4", "tc_refs": ["TC-2"]},
            ],
        })
        rep = run(
            proc=proc,
            case=case_doc,
            model={
                "models": [
                    {"id": "TM-2", "model_form": "分类树", "tree": tree}
                ],
                "model_trace": [{"tm_refs": ["TM-2"]}],
            },
        )
        hits = issues_with(rep, B57)
        self.assertEqual(len(hits), 1)
        self.assertEqual(
            hits[0].message,
            "用例 TC-2 在同一分类树模型 TM-2 下覆盖了顶层分类「C1」的多个叶节点："
            "L1、L2",
        )


class B58AndW1Tests(unittest.TestCase):
    def test_b58_model_trace_and_w1_unused(self):
        # TM-1 未被 model_trace.tm_refs 引用 -> B58
        rep = run(
            model={
                "models": [
                    {"id": "TM-1", "model_form": "等价类"},
                    {"id": "TM-2", "model_form": "等价类"},
                ],
                "model_trace": [{"tm_refs": ["TM-2"]}],
            }
        )
        hits = issues_with(rep, B58)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_MODEL)
        self.assertEqual(hits[0].entry_id, "TM-1")
        self.assertEqual(hits[0].field, "model_trace")
        self.assertEqual(
            hits[0].message, "模型 TM-1 未被任何 model_trace 的 tm_refs 引用"
        )

        # 全部模型被引用 -> 不报
        rep = run(
            model={
                "models": [
                    {"id": "TM-1", "model_form": "等价类"},
                    {"id": "TM-2", "model_form": "等价类"},
                ],
                "model_trace": [{"tm_refs": ["TM-1", "TM-2"]}],
            }
        )
        self.assertEqual(issues_with(rep, B58), [])

        # DATA-1/ENV-1 未被 cases/procedures 的 data_refs/env_refs 引用 ->
        # rep.warn 两条 W1，exit_code()==0
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1"],
                 "data_refs": [], "env_refs": []}
            ]},
            case={"cases": [
                {"id": "TC-1", "data_refs": ["DATA-2"], "env_refs": []}
            ]},
            data={"data_items": [{"id": "DATA-1"}, {"id": "DATA-2"}]},
            env={"environment_items": [{"id": "ENV-1"}]},
        )
        hits = issues_with(rep, W1)
        self.assertEqual(len(hits), 2)
        self.assertEqual(hits[0].level, "warn")
        self.assertEqual(hits[0].file, loader.FILE_DATA)
        self.assertEqual(hits[0].entry_id, "DATA-1")
        self.assertEqual(hits[0].field, "data_items[0]")
        self.assertEqual(
            hits[0].message, "data_refs 字段未引用（文本是否提及见对照材料）"
        )
        self.assertEqual(hits[1].level, "warn")
        self.assertEqual(hits[1].file, loader.FILE_ENV)
        self.assertEqual(hits[1].entry_id, "ENV-1")
        self.assertEqual(hits[1].field, "environment_items[0]")
        self.assertEqual(
            hits[1].message, "env_refs 字段未引用（文本是否提及见对照材料）"
        )
        self.assertEqual(rep.exit_code(), 0)

        # 被 cases 或 procedures 引用 -> 不报 W1
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1"],
                 "data_refs": ["DATA-1"], "env_refs": ["ENV-1"]}
            ]},
            case={"cases": [{"id": "TC-1"}]},
            data={"data_items": [{"id": "DATA-1"}]},
            env={"environment_items": [{"id": "ENV-1"}]},
        )
        self.assertEqual(issues_with(rep, W1), [])

        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1"]}
            ]},
            case={"cases": [
                {"id": "TC-1", "data_refs": ["DATA-1"],
                 "env_refs": ["ENV-1"]}
            ]},
            data={"data_items": [{"id": "DATA-1"}]},
            env={"environment_items": [{"id": "ENV-1"}]},
        )
        self.assertEqual(issues_with(rep, W1), [])

        # 只按字段统计，不读正文文本
        rep = run(
            proc={"procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1"]}
            ]},
            case={"cases": [{"id": "TC-1", "notes": "DATA-1"}]},
            data={"data_items": [
                {"id": "DATA-1", "description": "DATA-1 文本"}
            ]},
        )
        hits = issues_with(rep, W1)
        self.assertEqual([hit.entry_id for hit in hits], ["DATA-1"])


class MalformedInputTests(unittest.TestCase):
    def test_cross_malformed_inputs_skip_safely(self):
        cases_to_try = [
            {},
            {
                loader.FILE_PROC: {"procedures": "bad"},
                loader.FILE_CASE: {
                    "cases": "bad",
                    "coverage_map": "bad",
                    "coverage_items": "bad",
                },
                loader.FILE_MODEL: {"models": "bad", "model_trace": "bad"},
                loader.FILE_DATA: {"data_items": "bad"},
                loader.FILE_ENV: {"environment_items": "bad"},
            },
            {
                loader.FILE_PROC: {"procedures": ["x"]},
                loader.FILE_CASE: {
                    "cases": ["x"],
                    "coverage_map": ["x"],
                    "coverage_items": ["x"],
                },
                loader.FILE_MODEL: {
                    "models": ["x"],
                    "model_trace": ["x"],
                },
                loader.FILE_DATA: {"data_items": ["x"]},
                loader.FILE_ENV: {"environment_items": ["x"]},
            },
            {
                loader.FILE_PROC: {"procedures": [
                    {
                        "id": "TP-1",
                        "ordered_tc_refs": [1, 2],
                        "pre_tp_refs": [1, None],
                        "data_refs": "bad",
                        "env_refs": [3],
                        "executor": "脚本",
                    },
                    {
                        "id": "TP-2",
                        "ordered_tc_refs": "bad",
                        "pre_tp_refs": "bad",
                        "executor": 5,
                    },
                ]},
                loader.FILE_CASE: {
                    "cases": [
                        {
                            "id": "TC-1",
                            "pre_tc_refs": [1, None],
                            "data_refs": "bad",
                            "env_refs": [1],
                            "assertion_layer": 5,
                        }
                    ],
                    "coverage_map": [
                        {"tcov": 5, "tc_refs": "bad"},
                        {"tcov": "TCOV-1", "tc_refs": [1, "TC-1"]},
                        {"tcov": "TCOV-2", "tc_refs": ["TC-1"]},
                    ],
                    "coverage_items": [
                        {
                            "id": "TCOV-1",
                            "infeasible_reason": "",
                            "trace_refs": "bad",
                        },
                        {"id": 5, "trace_refs": [{"tm_ref": 5}]},
                        {
                            "id": "TCOV-2",
                            "infeasible_reason": "",
                            "trace_refs": [
                                {"tm_ref": "TM-1", "element_ids": "bad"},
                                {
                                    "tm_ref": "TM-1",
                                    "element_ids": [1, "A=1", "A=2"],
                                },
                                "bad",
                            ],
                        },
                    ],
                },
                loader.FILE_MODEL: {
                    "models": [
                        {"id": "TM-1", "model_form": "组合"},
                        {
                            "id": "TM-2",
                            "model_form": "分类树",
                            "tree": {"id": "ROOT", "children": "bad"},
                        },
                        {
                            "id": "TM-3",
                            "model_form": "分类树",
                            "tree": {
                                "id": "ROOT",
                                "children": [
                                    {
                                        "id": "C1",
                                        "children": [
                                            {"id": "L1",
                                             "children": "bad"},
                                            "x",
                                        ],
                                    },
                                    {"id": 5, "children": []},
                                ],
                            },
                        },
                    ],
                    "model_trace": [
                        {"tm_refs": "bad"},
                        {"tm_refs": [1, "TM-1"]},
                        "bad",
                    ],
                },
                loader.FILE_DATA: {
                    "data_items": [{"id": 5}, {"id": "DATA-1"}]
                },
                loader.FILE_ENV: {"environment_items": [{"id": 5}]},
            },
        ]
        for files in cases_to_try:
            docs = loader.Docs(Path("."), files, {}, [])
            rep = report.Report()
            cross.run(docs, rep)
            self.assertIsInstance(rep, report.Report)


if __name__ == "__main__":
    unittest.main()
