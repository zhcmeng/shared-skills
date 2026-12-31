#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks._shared 档位、元素池、覆盖率行与 TCOV 行辅助的测试。

    python tests/test-case-design/test_checks_shared.py
"""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = (
    HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
)
sys.path.insert(0, str(SCRIPTS))
from tcd import loader, report  # noqa: E402
from tcd.checks import _shared  # noqa: E402

F_CASE = loader.FILE_CASE


def make_docs(case_data=None):
    data = {}
    if case_data is not None:
        data[F_CASE] = case_data
    return loader.Docs(Path("."), data, {}, [])


class VariantAndPoolTests(unittest.TestCase):
    def test_model_variant_of_forms(self):
        for variant in (
            "全状态",
            "0-switch",
            "全转移",
            "2-switch",
            "12-switch",
        ):
            model = {
                "model_form": "状态转移",
                "strategy": {"variant": variant},
            }
            self.assertEqual(_shared.model_variant_of(model), variant)
        for bad in ("N-switch", "", "01-switch", "1-switchx", None, 1):
            model = {"model_form": "状态转移", "strategy": {"variant": bad}}
            self.assertIsNone(_shared.model_variant_of(model), bad)
        self.assertIsNone(_shared.model_variant_of({"model_form": "状态转移"}))
        self.assertIsNone(
            _shared.model_variant_of(
                {"model_form": "状态转移", "strategy": "全转移"}
            )
        )

        tree = {"model_form": "分类树", "strategy": {"variant": "最大化"}}
        self.assertEqual(_shared.model_variant_of(tree), "最大化")
        self.assertEqual(
            _shared.model_variant_of(
                {"model_form": "分类树", "strategy": {"variant": "最小化"}}
            ),
            "最小化",
        )
        self.assertIsNone(
            _shared.model_variant_of(
                {"model_form": "分类树", "strategy": {"variant": "全转移"}}
            )
        )
        self.assertIsNone(_shared.model_variant_of({"model_form": "分类树"}))

        for form in ("判定表", "等价类", "边界值", "场景"):
            model = {"model_form": form, "strategy": {"variant": ""}}
            self.assertEqual(_shared.model_variant_of(model), "")
            self.assertIsNone(
                _shared.model_variant_of(
                    {"model_form": form, "strategy": {"variant": "最小化"}}
                )
            )
            self.assertIsNone(_shared.model_variant_of({"model_form": form}))

        combo = {
            "model_form": "组合",
            "strength": "成对",
            "strategy": {"variant": ""},
        }
        self.assertEqual(_shared.model_variant_of(combo), "成对")
        for strength in ("完全组合", "单一选择", "基本选择"):
            self.assertEqual(
                _shared.model_variant_of(
                    {
                        "model_form": "组合",
                        "strength": strength,
                        "strategy": {"variant": ""},
                    }
                ),
                strength,
            )
        self.assertIsNone(
            _shared.model_variant_of(
                {
                    "model_form": "组合",
                    "strength": "成对测试",
                    "strategy": {"variant": ""},
                }
            )
        )
        self.assertIsNone(
            _shared.model_variant_of(
                {
                    "model_form": "组合",
                    "strength": "成对",
                    "strategy": {"variant": "成对"},
                }
            )
        )
        self.assertIsNone(
            _shared.model_variant_of(
                {"model_form": "组合", "strength": "成对"}
            )
        )

        self.assertIsNone(_shared.model_variant_of({"model_form": "未知"}))
        self.assertIsNone(_shared.model_variant_of(None))
        self.assertIsNone(_shared.model_variant_of([]))
        self.assertIsNone(_shared.model_variant_of("模型"))

    def test_element_pool_by_form_and_variant(self):
        state_all = {
            "model_form": "状态转移",
            "strategy": {"variant": "全状态"},
            "states": ["待支付", "已支付"],
            "transitions": [{"id": "T1"}],
        }
        self.assertEqual(
            _shared.element_pool(state_all), {"待支付", "已支付"}
        )
        for variant in ("0-switch", "全转移", "2-switch"):
            state = {
                "model_form": "状态转移",
                "strategy": {"variant": variant},
                "states": ["待支付", "已支付"],
                "transitions": [{"id": "T1"}, {"id": "T2"}],
            }
            self.assertEqual(_shared.element_pool(state), {"T1", "T2"})

        table = {
            "model_form": "判定表",
            "strategy": {"variant": ""},
            "condition_stubs": [{"id": "C1"}],
            "action_stubs": [{"id": "A1"}],
            "rules": [
                {"id": "R1", "infeasible_reason": ""},
                {"id": "R2", "infeasible_reason": "不可行"},
            ],
        }
        self.assertEqual(_shared.element_pool(table), {"R1", "R2"})

        tree = {
            "model_form": "分类树",
            "strategy": {"variant": "最小化"},
            "tree": {
                "id": "ROOT",
                "children": [
                    {
                        "id": "C1",
                        "children": [
                            {"id": "L1", "children": []},
                            {"id": "L2", "children": []},
                        ],
                    },
                    {"id": "L3", "children": []},
                ],
            },
        }
        self.assertEqual(
            _shared.element_pool(tree), {"ROOT", "C1", "L1", "L2", "L3"}
        )

        equiv = {
            "model_form": "等价类",
            "strategy": {"variant": ""},
            "classes": [{"id": "EP1"}, {"id": "EP2"}],
        }
        self.assertEqual(_shared.element_pool(equiv), {"EP1", "EP2"})

        boundary = {
            "model_form": "边界值",
            "strategy": {"variant": ""},
            "boundaries": [{"id": "B1"}, {"id": "B2"}],
        }
        self.assertEqual(_shared.element_pool(boundary), {"B1", "B2"})

        scenario = {
            "model_form": "场景",
            "strategy": {"variant": ""},
            "scenarios": [{"id": "SC1"}, {"id": "SC2"}],
        }
        self.assertEqual(_shared.element_pool(scenario), {"SC1", "SC2"})

        combo = {
            "model_form": "组合",
            "strength": "成对",
            "strategy": {"variant": ""},
            "parameters": [{"id": "P1", "name": "A", "values": ["1"]}],
        }
        self.assertIsNone(_shared.element_pool(combo))

        self.assertIsNone(
            _shared.element_pool(
                {
                    "model_form": "状态转移",
                    "strategy": {"variant": "N-switch"},
                    "states": ["A"],
                }
            )
        )
        # 判定表等无档位形态的档位字段由 B12 报错，不影响元素池
        self.assertEqual(
            _shared.element_pool(
                {
                    "model_form": "判定表",
                    "strategy": {"variant": "x"},
                    "rules": [{"id": "R1"}],
                }
            ),
            {"R1"},
        )
        self.assertIsNone(_shared.element_pool({"model_form": "未知"}))
        self.assertIsNone(_shared.element_pool(None))

        self.assertIsNone(
            _shared.element_pool(
                {
                    "model_form": "状态转移",
                    "strategy": {"variant": "全状态"},
                    "states": "待支付",
                }
            )
        )
        self.assertIsNone(
            _shared.element_pool(
                {
                    "model_form": "状态转移",
                    "strategy": {"variant": "全转移"},
                    "transitions": [{"id": 1}],
                }
            )
        )
        self.assertIsNone(
            _shared.element_pool(
                {
                    "model_form": "判定表",
                    "strategy": {"variant": ""},
                    "rules": {},
                }
            )
        )
        self.assertIsNone(
            _shared.element_pool(
                {
                    "model_form": "分类树",
                    "strategy": {"variant": "最小化"},
                    "tree": {"id": "ROOT"},
                }
            )
        )
        self.assertIsNone(
            _shared.element_pool(
                {
                    "model_form": "分类树",
                    "strategy": {"variant": "最小化"},
                    "tree": {"id": "ROOT", "children": ["L1"]},
                }
            )
        )
        self.assertIsNone(
            _shared.element_pool(
                {
                    "model_form": "等价类",
                    "strategy": {"variant": ""},
                    "classes": None,
                }
            )
        )


class CoverageFormatTests(unittest.TestCase):
    def test_coverage_line_and_percent_text(self):
        self.assertEqual(
            _shared.coverage_line("TM-1", "状态转移", "全转移", 4, 4),
            "TM-1 状态转移[全转移]：T=4，N=4，C=100%",
        )
        self.assertEqual(
            _shared.coverage_line("TM-2", "判定表", "", 3, 2),
            "TM-2 判定表：T=3，N=2，C=66.7%",
        )
        self.assertEqual(_shared.percent_text(1, 16), "6.2%")  # 半位取偶
        self.assertEqual(_shared.percent_text(1, 8), "12.5%")
        self.assertEqual(_shared.percent_text(0, 0), "100%")
        self.assertEqual(_shared.percent_text(1, 0), "0.0%")
        self.assertEqual(_shared.percent_text(0, 3), "0%")
        self.assertEqual(_shared.percent_text(2, 3), "66.7%")
        self.assertEqual(_shared.percent_text(3, 2), "150%")
        self.assertEqual(_shared.percent_text(1, -1), "0.0%")

    def test_add_coverage_appends_and_keeps_exit_ok(self):
        rep = report.Report()
        _shared.add_coverage(rep, "TM-1", "判定表", "", 4, 4)
        self.assertEqual(
            rep.coverage_lines, ["TM-1 判定表：T=4，N=4，C=100%"]
        )
        self.assertEqual(rep.exit_code(), report.EXIT_OK)
        _shared.add_coverage(rep, "TM-2", "状态转移", "2-switch", 3, 2)
        self.assertEqual(
            rep.coverage_lines,
            [
                "TM-1 判定表：T=4，N=4，C=100%",
                "TM-2 状态转移[2-switch]：T=3，N=2，C=66.7%",
            ],
        )
        self.assertEqual(rep.to_json(), {"issues": []})


class CoverageRowsTests(unittest.TestCase):
    def test_trace_elements_and_rows_for_model(self):
        tcov = {
            "id": "TCOV-1",
            "trace_refs": [
                {"tm_ref": "TM-1", "element_ids": ["T1", "T2"]},
                {"tm_ref": "TM-1", "element_ids": ["T3"]},
                {"tm_ref": "TM-2", "element_ids": ["X"]},
            ],
        }
        self.assertEqual(
            _shared.trace_elements_for(tcov, "TM-1"), ["T1", "T2", "T3"]
        )
        self.assertEqual(_shared.trace_elements_for(tcov, "TM-9"), [])
        self.assertEqual(_shared.trace_elements_for(None, "TM-1"), [])

        docs = make_docs(
            {
                "coverage_items": [
                    "junk",
                    {
                        "id": "TCOV-1",
                        "trace_refs": [
                            {"tm_ref": "TM-1", "element_ids": ["T1", "T2"]},
                            {"tm_ref": "TM-1", "element_ids": ["T3"]},
                            {"tm_ref": "TM-2", "element_ids": ["X"]},
                            {"tm_ref": "TM-1", "element_ids": "T4"},
                            {"tm_ref": "TM-1", "element_ids": ["T5", 7]},
                            "bad-ref",
                        ],
                        "infeasible_reason": "",
                    },
                    {
                        "id": "TCOV-2",
                        "trace_refs": [
                            {"tm_ref": "TM-1", "element_ids": []}
                        ],
                        "infeasible_reason": "",
                    },
                    {
                        "id": "TCOV-3",
                        "trace_refs": [
                            {"tm_ref": "TM-2", "element_ids": ["X"]}
                        ],
                        "infeasible_reason": "",
                    },
                ]
            }
        )
        rows = _shared.tcov_rows_for_model(docs, "TM-1")
        self.assertEqual(
            [
                (index, item["id"], elements)
                for index, item, elements in rows
            ],
            [
                (1, "TCOV-1", ["T1", "T2", "T3", "T5"]),
                (2, "TCOV-2", []),
            ],
        )
        self.assertEqual(_shared.tcov_rows_for_model(docs, "TM-9"), [])
        self.assertEqual(_shared.tcov_rows_for_model(make_docs(), "TM-1"), [])
        self.assertEqual(
            _shared.tcov_rows_for_model(
                make_docs({"coverage_items": {}}), "TM-1"
            ),
            [],
        )

    def test_first_coverage_rows_and_counts(self):
        docs = make_docs(
            {
                "coverage_items": [
                    {
                        "id": "TCOV-1",
                        "trace_refs": [
                            {"tm_ref": "TM-1", "element_ids": ["T1"]}
                        ],
                        "infeasible_reason": "",
                    },
                    {
                        "id": "TCOV-2",
                        "trace_refs": [
                            {"tm_ref": "TM-1", "element_ids": ["T2"]}
                        ],
                        "infeasible_reason": "",
                    },
                    {
                        "id": "TCOV-3",
                        "trace_refs": [
                            {"tm_ref": "TM-1", "element_ids": ["T3"]}
                        ],
                        "infeasible_reason": "",
                    },
                    {
                        "id": "TCOV-4",
                        "trace_refs": [
                            {"tm_ref": "TM-1", "element_ids": ["T4"]}
                        ],
                        "infeasible_reason": "环境不具备",
                    },
                    {
                        "id": "TCOV-5",
                        "trace_refs": [
                            {"tm_ref": "TM-1", "element_ids": ["T5"]}
                        ],
                        "infeasible_reason": "",
                    },
                ],
                "coverage_map": [
                    "junk",
                    {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
                    {"tcov": "TCOV-1", "tc_refs": []},
                    {"tcov": "TCOV-2", "tc_refs": []},
                    {"tcov": "TCOV-4", "tc_refs": ["TC-2"]},
                    {"tcov": 9, "tc_refs": ["TC-3"]},
                    "bad-row",
                    {"tcov": "TCOV-5", "tc_refs": "TC-4"},
                ],
            }
        )
        first = _shared.first_coverage_rows(docs)
        self.assertEqual(
            set(first), {"TCOV-1", "TCOV-2", "TCOV-4", "TCOV-5"}
        )
        self.assertEqual(first["TCOV-1"][0], 1)
        self.assertEqual(first["TCOV-1"][1]["tc_refs"], ["TC-1"])
        self.assertEqual(first["TCOV-2"][0], 3)
        self.assertEqual(first["TCOV-4"][0], 4)
        self.assertEqual(first["TCOV-5"][0], 7)
        self.assertNotIn("TCOV-3", first)

        rows = _shared.tcov_rows_for_model(docs, "TM-1")
        self.assertEqual(len(rows), 5)
        self.assertEqual(_shared.coverage_count(rows, first), 1)
        self.assertEqual(_shared.infeasible_count(rows), 1)
        self.assertEqual(_shared.coverage_count([], {}), 0)
        self.assertEqual(_shared.infeasible_count([]), 0)
        self.assertEqual(_shared.first_coverage_rows(make_docs()), {})
        self.assertEqual(
            _shared.first_coverage_rows(make_docs({"coverage_map": {}})), {}
        )


if __name__ == "__main__":
    unittest.main()
