#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.coverage（B50–B52）的测试。

    python tests/test-case-design/test_checks_coverage.py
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
from tcd.checks import coverage  # noqa: E402

B50 = vocab.RULE_COVERAGE_MAP
B51 = vocab.RULE_COVERAGE_LAYER1
B52 = vocab.RULE_TC_COVERAGE


def tcov_item(tcov_id, infeasible_reason=""):
    """构造一条最小的 coverage_items 项。"""
    return {
        "id": tcov_id,
        "technique": "等价类划分",
        "variant": "",
        "infeasible_reason": infeasible_reason,
        "trace_refs": [],
    }


def map_row(tcov_id, tc_refs=("TC-1",)):
    """构造一条最小的 coverage_map 行。"""
    return {"tcov": tcov_id, "tc_refs": list(tc_refs)}


def run(items, maps, cases=()):
    """直接调 coverage.run，返回本次 Report。"""
    docs = loader.Docs(
        Path("."),
        {
            loader.FILE_CASE: {
                "coverage_items": items,
                "coverage_map": maps,
                "cases": list(cases),
                "common_preconditions": "",
            }
        },
        {},
        [],
    )
    rep = report.Report()
    coverage.run(docs, rep)
    return rep


def issues_with(rep, rule):
    """取指定规则的全部 issue。"""
    return [issue for issue in rep.issues if issue.rule == rule]


class B50CoverageMapTests(unittest.TestCase):
    def test_b50_coverage_map_one_to_one(self):
        # 双 TCOV 都有对应行且挂上 TC -> 通过
        rep = run(
            [tcov_item("TCOV-1"), tcov_item("TCOV-2")],
            [map_row("TCOV-1"), map_row("TCOV-2")],
            [{"id": "TC-1"}],
        )
        self.assertEqual(rep.issues, [])

        # 缺 TCOV-2 的 coverage_map 行 -> B50（entry_id TCOV-2，field coverage_map）
        rep = run(
            [tcov_item("TCOV-1"), tcov_item("TCOV-2")],
            [map_row("TCOV-1")],
            [{"id": "TC-1"}],
        )
        hits = issues_with(rep, B50)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TCOV-2")
        self.assertEqual(hits[0].field, "coverage_map")
        self.assertIn("TCOV TCOV-2 缺少 coverage_map 行", hits[0].message)

        # 多行 TCOV-1 -> 第二行起报 B50（定位 coverage_map[1].tcov）
        rep = run(
            [tcov_item("TCOV-1")],
            [map_row("TCOV-1"), map_row("TCOV-1")],
            [{"id": "TC-1"}],
        )
        hits = issues_with(rep, B50)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TCOV-1")
        self.assertEqual(hits[0].field, "coverage_map[1].tcov")
        self.assertIn("TCOV TCOV-1 有多行 coverage_map", hits[0].message)

        # 未知 tcov 行 -> B50（定位 coverage_map[1].tcov）
        rep = run(
            [tcov_item("TCOV-1")],
            [map_row("TCOV-1"), map_row("TCOV-9")],
            [{"id": "TC-1"}],
        )
        hits = issues_with(rep, B50)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TCOV-9")
        self.assertEqual(hits[0].field, "coverage_map[1].tcov")
        self.assertIn(
            "coverage_map 行引用了不存在的 TCOV TCOV-9", hits[0].message
        )


class B51Layer1Tests(unittest.TestCase):
    def test_b51_layer1_feasible_and_infeasible(self):
        # 可行 tc_refs=[] -> B51
        rep = run(
            [tcov_item("TCOV-1")],
            [map_row("TCOV-1", ())],
        )
        hits = issues_with(rep, B51)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TCOV-1")
        self.assertEqual(hits[0].field, "coverage_map[0].tc_refs")
        self.assertIn(
            "可行 TCOV TCOV-1 的 coverage_map.tc_refs 不能为空",
            hits[0].message,
        )
        self.assertIn("请挂 TC 或核实后标为不可行", hits[0].message)

        # 不可行 tc_refs 非空 -> B51
        rep = run(
            [tcov_item("TCOV-1", "条件恒假")],
            [map_row("TCOV-1", ("TC-1",))],
            [{"id": "TC-1"}],
        )
        hits = issues_with(rep, B51)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TCOV-1")
        self.assertEqual(hits[0].field, "coverage_map[0].tc_refs")
        self.assertIn(
            "不可行 TCOV TCOV-1 的 coverage_map.tc_refs 必须为空数组",
            hits[0].message,
        )

        # 不可行 tc_refs=[] 与可行 tc_refs=["TC-1"] -> 通过
        rep = run(
            [tcov_item("TCOV-1"), tcov_item("TCOV-2", "条件恒假")],
            [map_row("TCOV-1", ("TC-1",)), map_row("TCOV-2", ())],
            [{"id": "TC-1"}],
        )
        self.assertEqual(issues_with(rep, B51), [])

        # 无 coverage_map 行的 TCOV 跳过 B51（B50 已报）
        rep = run(
            [tcov_item("TCOV-1"), tcov_item("TCOV-3")],
            [map_row("TCOV-1", ("TC-1",))],
            [{"id": "TC-1"}],
        )
        self.assertEqual(issues_with(rep, B51), [])
        self.assertEqual(len(issues_with(rep, B50)), 1)

        # 同一 TCOV 多行 coverage_map：B51 取第一行；第一行 tc_refs 为空 -> B51
        rep = run(
            [tcov_item("TCOV-1")],
            [map_row("TCOV-1", ()), map_row("TCOV-1", ("TC-1",))],
            [{"id": "TC-1"}],
        )
        hits = issues_with(rep, B51)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].entry_id, "TCOV-1")
        self.assertEqual(hits[0].field, "coverage_map[0].tc_refs")
        self.assertIn(
            "可行 TCOV TCOV-1 的 coverage_map.tc_refs 不能为空",
            hits[0].message,
        )
        # 多行本身由 B50 报；TC-1 出现在第二行 tc_refs，故不报 B52
        self.assertEqual(len(issues_with(rep, B50)), 1)
        self.assertEqual(issues_with(rep, B52), [])

        # 第一行非空、第二行为空：B51 仍只看第一行 -> 不报
        rep = run(
            [tcov_item("TCOV-1")],
            [map_row("TCOV-1", ("TC-1",)), map_row("TCOV-1", ())],
            [{"id": "TC-1"}],
        )
        self.assertEqual(issues_with(rep, B51), [])


class B52TcCoverageTests(unittest.TestCase):
    def test_b52_every_tc_in_coverage_map(self):
        # TC-2 未出现在任何 tc_refs -> B52（entry_id TC-2，field coverage_map）
        rep = run(
            [tcov_item("TCOV-1")],
            [map_row("TCOV-1", ("TC-1",))],
            [{"id": "TC-1"}, {"id": "TC-2"}],
        )
        hits = issues_with(rep, B52)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_CASE)
        self.assertEqual(hits[0].entry_id, "TC-2")
        self.assertEqual(hits[0].field, "coverage_map")
        self.assertIn(
            "TC TC-2 未出现在任何 coverage_map.tc_refs 中（孤儿 TC）",
            hits[0].message,
        )

        # TC 都在 tc_refs 中（含跨多行）-> 通过
        rep = run(
            [tcov_item("TCOV-1"), tcov_item("TCOV-2")],
            [
                map_row("TCOV-1", ("TC-1",)),
                map_row("TCOV-2", ("TC-2",)),
            ],
            [{"id": "TC-1"}, {"id": "TC-2"}],
        )
        self.assertEqual(issues_with(rep, B52), [])

        # tc_refs 中悬空 TC-9 不报 B52
        rep = run(
            [tcov_item("TCOV-1")],
            [map_row("TCOV-1", ("TC-1", "TC-9"))],
            [{"id": "TC-1"}],
        )
        self.assertEqual(issues_with(rep, B52), [])

        # coverage_map 缺失/非列表时结构安全跳过
        for bad_case in (
            {"coverage_items": [tcov_item("TCOV-1")], "cases": [{"id": "TC-1"}]},
            {
                "coverage_items": [tcov_item("TCOV-1")],
                "coverage_map": "bad",
                "cases": [{"id": "TC-1"}],
            },
        ):
            docs = loader.Docs(
                Path("."), {loader.FILE_CASE: bad_case}, {}, []
            )
            rep = report.Report()
            coverage.run(docs, rep)
            self.assertEqual(rep.issues, [])


class MalformedInputTests(unittest.TestCase):
    def test_coverage_malformed_inputs_skip_safely(self):
        items = [
            "not-object",
            {"id": 5, "infeasible_reason": "", "trace_refs": []},
            tcov_item("TCOV-1"),
        ]
        maps = [
            "not-object",
            {"tcov": 5, "tc_refs": ["TC-1"]},
            {"tcov": "TCOV-1", "tc_refs": "bad", "infeasible_reason": ""},
            {"tcov": "TCOV-1", "tc_refs": [], "infeasible_reason": 5},
        ]
        cases = ["not-object", {"id": 5}]
        rep = run(items, maps, cases)
        self.assertIsInstance(rep, report.Report)
        # 畸形项不产生误报的 B51/B52（非字符串 id、非列表 tc_refs、非对象项均跳过）
        self.assertEqual(issues_with(rep, B51), [])
        self.assertEqual(issues_with(rep, B52), [])

        # coverage_items 非列表时整体跳过
        docs_bad = loader.Docs(
            Path("."),
            {
                loader.FILE_CASE: {
                    "coverage_items": "bad",
                    "coverage_map": [map_row("TCOV-1")],
                    "cases": [{"id": "TC-1"}],
                }
            },
            {},
            [],
        )
        rep_bad = report.Report()
        coverage.run(docs_bad, rep_bad)
        self.assertEqual(rep_bad.issues, [])
        self.assertEqual(issues_with(rep_bad, B51), [])
        self.assertEqual(issues_with(rep_bad, B52), [])

        # cases 非列表 / coverage_map 非列表不抛异常
        docs_bad2 = loader.Docs(
            Path("."),
            {
                loader.FILE_CASE: {
                    "coverage_items": [tcov_item("TCOV-1")],
                    "coverage_map": [map_row("TCOV-1")],
                    "cases": "bad",
                }
            },
            {},
            [],
        )
        rep_bad2 = report.Report()
        coverage.run(docs_bad2, rep_bad2)
        self.assertIsInstance(rep_bad2, report.Report)
        self.assertEqual(issues_with(rep_bad2, B51), [])
        self.assertEqual(issues_with(rep_bad2, B52), [])

        docs_bad3 = loader.Docs(
            Path("."),
            {
                loader.FILE_CASE: {
                    "coverage_items": [tcov_item("TCOV-1")],
                    "coverage_map": "bad",
                    "cases": [{"id": "TC-1"}],
                }
            },
            {},
            [],
        )
        rep_bad3 = report.Report()
        coverage.run(docs_bad3, rep_bad3)
        self.assertEqual(rep_bad3.issues, [])
        self.assertEqual(issues_with(rep_bad3, B51), [])
        self.assertEqual(issues_with(rep_bad3, B52), [])


if __name__ == "__main__":
    unittest.main()
