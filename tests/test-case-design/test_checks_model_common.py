#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.model_common（B30–B34）的测试。

    python tests/test-case-design/test_checks_model_common.py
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
from tcd.checks import model_common  # noqa: E402

B30 = vocab.RULE_MODEL_ELEMENT_ID
B31 = vocab.RULE_MODEL_ARRAY_UNIQUE
B32 = vocab.RULE_TRACE_ELEMENT
B33 = vocab.RULE_TRACE_FORM
B34 = vocab.RULE_REF_DUP
ALL_RULES = {B30, B31, B32, B33, B34}


def docs_from(
    model_list=None,
    coverage_items=None,
    cases=None,
    procedures=None,
    model_trace=None,
    coverage_map=None,
):
    """构造只含模型与用例数据的 Docs；可选覆盖 cases/procedures/model_trace/coverage_map。"""
    model_data = {
        "models": [] if model_list is None else model_list,
        "model_trace": [] if model_trace is None else model_trace,
    }
    case_data = {
        "coverage_items": [] if coverage_items is None else coverage_items,
        "cases": [] if cases is None else cases,
        "common_preconditions": "",
        "coverage_map": [] if coverage_map is None else coverage_map,
    }
    data = {
        loader.FILE_MODEL: model_data,
        loader.FILE_CASE: case_data,
    }
    if procedures is not None:
        data[loader.FILE_PROC] = {"procedures": procedures}
    return loader.Docs(Path("."), data, {}, [])


def run(model_list=None, coverage_items=None, **kwargs):
    """调 model_common.run，返回本次 Report。"""
    docs = docs_from(model_list, coverage_items, **kwargs)
    rep = report.Report()
    model_common.run(docs, rep)
    return rep


def issues_with(rep, rule):
    """取指定规则的全部 issue。"""
    return [issue for issue in rep.issues if issue.rule == rule]


def state_model(
    model_id="TM-1",
    variant="全转移",
    states=None,
    events=None,
    transitions=None,
):
    return {
        "id": model_id,
        "model_form": "状态转移",
        "strategy": {"variant": variant},
        "states": ["S1"] if states is None else states,
        "events": ["E1"] if events is None else events,
        "transitions": [] if transitions is None else transitions,
    }


def table_model(model_id="TM-2"):
    return {
        "id": model_id,
        "model_form": "判定表",
        "strategy": {"variant": ""},
        "condition_stubs": [],
        "action_stubs": [],
        "rules": [],
    }


class B30DuplicateIdsTests(unittest.TestCase):
    def test_b30_duplicate_ids_per_form(self):
        # 状态转移：重复 T1 多次只报一次，定位第二次出现处
        rep = run(
            [
                state_model(
                    transitions=[
                        {"id": "T1"},
                        {"id": "T2"},
                        {"id": "T1"},
                        {"id": "T1"},
                    ]
                )
            ],
            [],
        )
        b30 = issues_with(rep, B30)
        self.assertEqual(len(b30), 1)
        self.assertEqual(b30[0].file, loader.FILE_MODEL)
        self.assertEqual(b30[0].entry_id, "TM-1")
        self.assertEqual(b30[0].field, "models[0].transitions[2].id")
        self.assertIn("id「T1」在模型内重复", b30[0].message)

        # 判定表：condition_stubs 与 action_stubs 合并查重；rules 内部查重
        table = table_model()
        table["condition_stubs"] = [{"id": "C1", "values": ["a"]}]
        table["action_stubs"] = [{"id": "A1"}, {"id": "C1"}]
        table["rules"] = [{"id": "R1"}, {"id": "R1"}]
        rep = run([table], [])
        b30 = issues_with(rep, B30)
        self.assertEqual(len(b30), 2)
        self.assertEqual(
            [issue.field for issue in b30],
            [
                "models[0].action_stubs[1].id",
                "models[0].rules[1].id",
            ],
        )
        self.assertEqual([issue.entry_id for issue in b30], ["TM-2", "TM-2"])

        # 判定表 condition_stubs 自身重复也查
        table = table_model()
        table["condition_stubs"] = [
            {"id": "C1", "values": ["a"]},
            {"id": "C1", "values": ["b"]},
        ]
        rep = run([table], [])
        b30 = issues_with(rep, B30)
        self.assertEqual(len(b30), 1)
        self.assertEqual(b30[0].field, "models[0].condition_stubs[1].id")

        # 分类树：递归全树查重，父节点与子节点同 id 也查，field 定位 models[0].tree
        tree = {
            "id": "TM-3",
            "model_form": "分类树",
            "strategy": {"variant": "最小化"},
            "tree": {
                "id": "ROOT",
                "children": [
                    {
                        "id": "C1",
                        "children": [{"id": "L1", "children": []}],
                    },
                    {
                        "id": "C2",
                        "children": [{"id": "L1", "children": []}],
                    },
                ],
            },
        }
        rep = run([tree], [])
        b30 = issues_with(rep, B30)
        self.assertEqual(len(b30), 1)
        self.assertEqual(b30[0].file, loader.FILE_MODEL)
        self.assertEqual(b30[0].entry_id, "TM-3")
        self.assertEqual(b30[0].field, "models[0].tree")
        self.assertIn("L1", b30[0].message)

        nested_tree = {
            "id": "TM-3",
            "model_form": "分类树",
            "strategy": {"variant": "最小化"},
            "tree": {
                "id": "ROOT",
                "children": [
                    {
                        "id": "ROOT",
                        "children": [{"id": "L1", "children": []}],
                    }
                ],
            },
        }
        rep = run([nested_tree], [])
        b30 = issues_with(rep, B30)
        self.assertEqual(len(b30), 1)
        self.assertEqual(b30[0].field, "models[0].tree")
        self.assertIn("ROOT", b30[0].message)

        # 等价类 classes 重复
        equiv = {
            "id": "TM-4",
            "model_form": "等价类",
            "strategy": {"variant": ""},
            "classes": [
                {"id": "EP1"},
                {"id": "EP2"},
                {"id": "EP1"},
            ],
        }
        rep = run([equiv], [])
        b30 = issues_with(rep, B30)
        self.assertEqual(len(b30), 1)
        self.assertEqual(b30[0].field, "models[0].classes[2].id")

        # 边界值 classes 与 boundaries 各自唯一，两类数组之间不交叉比较
        boundary = {
            "id": "TM-5",
            "model_form": "边界值",
            "strategy": {"variant": ""},
            "boundary_method": "二值边界",
            "classes": [{"id": "X"}, {"id": "X"}],
            "boundaries": [{"id": "X"}, {"id": "X"}],
        }
        rep = run([boundary], [])
        b30 = issues_with(rep, B30)
        self.assertEqual(len(b30), 2)
        self.assertEqual(
            [issue.field for issue in b30],
            [
                "models[0].classes[1].id",
                "models[0].boundaries[1].id",
            ],
        )

        # 组合 parameters 与 constraints 各自唯一
        combo = {
            "id": "TM-6",
            "model_form": "组合",
            "strength": "成对",
            "strategy": {"variant": ""},
            "parameters": [
                {"id": "P1", "name": "A", "values": ["1"]},
                {"id": "P2", "name": "B", "values": ["2"]},
                {"id": "P1", "name": "C", "values": ["3"]},
            ],
            "constraints": [{"id": "K1"}, {"id": "K1"}],
        }
        rep = run([combo], [])
        b30 = issues_with(rep, B30)
        self.assertEqual(len(b30), 2)
        self.assertEqual(
            [issue.field for issue in b30],
            [
                "models[0].parameters[2].id",
                "models[0].constraints[1].id",
            ],
        )

        # 场景 actors/steps/scenarios 各自唯一
        scenario = {
            "id": "TM-7",
            "model_form": "场景",
            "strategy": {"variant": ""},
            "actors": [{"id": "AC1"}, {"id": "AC1"}],
            "steps": [{"id": "S1"}, {"id": "S1"}],
            "scenarios": [{"id": "SC1"}, {"id": "SC1"}],
        }
        rep = run([scenario], [])
        b30 = issues_with(rep, B30)
        self.assertEqual(len(b30), 3)
        self.assertEqual(
            [issue.field for issue in b30],
            [
                "models[0].actors[1].id",
                "models[0].steps[1].id",
                "models[0].scenarios[1].id",
            ],
        )


class B31ArrayUniqueTests(unittest.TestCase):
    def test_b31_arrays_nonempty_and_unique(self):
        # 状态转移：states 为空；events 重复值各报一条
        rep = run(
            [
                state_model(
                    states=[],
                    events=["E1", "E2", "E1", "E2", "E1"],
                )
            ],
            [],
        )
        b31 = issues_with(rep, B31)
        self.assertEqual(len(b31), 3)
        self.assertEqual(b31[0].field, "models[0].states")
        self.assertIn("数组不能为空", b31[0].message)
        self.assertEqual(
            [issue.field for issue in b31[1:]],
            ["models[0].events", "models[0].events"],
        )
        self.assertIn("数组内有重复值：E1", b31[1].message)
        self.assertIn("数组内有重复值：E2", b31[2].message)
        self.assertEqual(b31[0].entry_id, "TM-1")
        self.assertEqual(b31[0].file, loader.FILE_MODEL)

        # 判定表每个 condition_stubs[].values
        table = table_model()
        table["condition_stubs"] = [
            {"id": "C1", "values": []},
            {"id": "C2", "values": ["a", "a", "b"]},
            {"id": "C3", "values": ["c"]},
        ]
        rep = run([table], [])
        b31 = issues_with(rep, B31)
        self.assertEqual(len(b31), 2)
        self.assertEqual(
            [issue.field for issue in b31],
            [
                "models[0].condition_stubs[0].values",
                "models[0].condition_stubs[1].values",
            ],
        )
        self.assertIn("数组不能为空", b31[0].message)
        self.assertIn("数组内有重复值：a", b31[1].message)

        # 组合每个 parameters[].values
        combo = {
            "id": "TM-3",
            "model_form": "组合",
            "strength": "成对",
            "strategy": {"variant": ""},
            "parameters": [
                {"id": "P1", "name": "A", "values": []},
                {"id": "P2", "name": "B", "values": ["x", "x", "y"]},
            ],
            "constraints": [],
        }
        rep = run([combo], [])
        b31 = issues_with(rep, B31)
        self.assertEqual(len(b31), 2)
        self.assertEqual(
            [issue.field for issue in b31],
            [
                "models[0].parameters[0].values",
                "models[0].parameters[1].values",
            ],
        )
        self.assertIn("数组不能为空", b31[0].message)
        self.assertIn("数组内有重复值：x", b31[1].message)


class B32TraceElementTests(unittest.TestCase):
    def test_b32_trace_refs_existence_and_pool(self):
        state_all = state_model(
            "TM-1",
            variant="全状态",
            states=["S1", "S2"],
            transitions=[{"id": "T1"}],
        )
        state_full = state_model(
            "TM-2",
            variant="全转移",
            transitions=[{"id": "T1"}, {"id": "T2"}],
        )
        state_zero = state_model(
            "TM-3",
            variant="0-switch",
            transitions=[{"id": "T1"}, {"id": "T2"}],
        )
        combo = {
            "id": "TM-4",
            "model_form": "组合",
            "strength": "成对",
            "strategy": {"variant": ""},
            "parameters": [
                {"id": "P1", "name": "A", "values": ["1"]},
                {"id": "P2", "name": "B", "values": ["2"]},
            ],
            "constraints": [],
        }
        models = [state_all, state_full, state_zero, combo]

        # trace_refs=[] -> B32
        rep = run(
            models,
            [{"id": "TCOV-1", "trace_refs": []}],
        )
        b32 = issues_with(rep, B32)
        self.assertEqual(len(b32), 1)
        self.assertEqual(b32[0].file, loader.FILE_CASE)
        self.assertEqual(b32[0].entry_id, "TCOV-1")
        self.assertEqual(b32[0].field, "coverage_items[0].trace_refs")
        self.assertIn("trace_refs 不能为空", b32[0].message)

        # element_ids=[] -> B32
        rep = run(
            models,
            [
                {
                    "id": "TCOV-1",
                    "trace_refs": [{"tm_ref": "TM-2", "element_ids": []}],
                }
            ],
        )
        b32 = issues_with(rep, B32)
        self.assertEqual(len(b32), 1)
        self.assertEqual(b32[0].entry_id, "TCOV-1")
        self.assertEqual(
            b32[0].field, "coverage_items[0].trace_refs[0].element_ids"
        )
        self.assertIn("element_ids 不能为空", b32[0].message)

        # 缺失元素合并为一条
        rep = run(
            models,
            [
                {
                    "id": "TCOV-1",
                    "trace_refs": [
                        {
                            "tm_ref": "TM-2",
                            "element_ids": ["T1", "T9", "T8", "T9"],
                        }
                    ],
                }
            ],
        )
        b32 = issues_with(rep, B32)
        self.assertEqual(len(b32), 1)
        self.assertEqual(
            b32[0].field, "coverage_items[0].trace_refs[0].element_ids"
        )
        self.assertIn("T9", b32[0].message)
        self.assertIn("T8", b32[0].message)
        self.assertIn("TM-2", b32[0].message)

        # 合法内置形制缺失（TM-9）留给 B5，不报 B32
        rep = run(
            models,
            [
                {
                    "id": "TCOV-1",
                    "trace_refs": [
                        {"tm_ref": "TM-9", "element_ids": ["T1"]}
                    ],
                }
            ],
        )
        self.assertEqual(rep.issues, [])

        # 非内置形制的 tm_ref 不存在 -> B32
        rep = run(
            models,
            [
                {
                    "id": "TCOV-1",
                    "trace_refs": [
                        {"tm_ref": "foo", "element_ids": ["T1"]}
                    ],
                }
            ],
        )
        b32 = issues_with(rep, B32)
        self.assertEqual(len(b32), 1)
        self.assertEqual(b32[0].entry_id, "TCOV-1")
        self.assertEqual(
            b32[0].field, "coverage_items[0].trace_refs[0].tm_ref"
        )
        self.assertIn("tm_ref 指向的模型不存在", b32[0].message)

        # 组合模型 element_ids 不检查存在性（池为 None 跳过）
        rep = run(
            models,
            [
                {
                    "id": "TCOV-1",
                    "trace_refs": [
                        {"tm_ref": "TM-4", "element_ids": ["A=1"]}
                    ],
                }
            ],
        )
        self.assertEqual(rep.issues, [])

        # 全状态池是 states
        rep = run(
            models,
            [
                {
                    "id": "TCOV-1",
                    "trace_refs": [
                        {"tm_ref": "TM-1", "element_ids": ["S1"]}
                    ],
                }
            ],
        )
        self.assertEqual(rep.issues, [])
        rep = run(
            models,
            [
                {
                    "id": "TCOV-1",
                    "trace_refs": [
                        {"tm_ref": "TM-1", "element_ids": ["T1"]}
                    ],
                }
            ],
        )
        b32 = issues_with(rep, B32)
        self.assertEqual(len(b32), 1)
        self.assertIn("T1", b32[0].message)
        self.assertIn("TM-1", b32[0].message)

        # 0-switch 池是 transitions 的 id
        rep = run(
            models,
            [
                {
                    "id": "TCOV-1",
                    "trace_refs": [
                        {"tm_ref": "TM-3", "element_ids": ["T1"]}
                    ],
                }
            ],
        )
        self.assertEqual(rep.issues, [])
        rep = run(
            models,
            [
                {
                    "id": "TCOV-1",
                    "trace_refs": [
                        {"tm_ref": "TM-3", "element_ids": ["S1"]}
                    ],
                }
            ],
        )
        b32 = issues_with(rep, B32)
        self.assertEqual(len(b32), 1)
        self.assertIn("S1", b32[0].message)
        self.assertIn("TM-3", b32[0].message)


class B33TraceFormTests(unittest.TestCase):
    def test_b33_cross_form_technique_variant(self):
        state_full = state_model(
            "TM-1",
            variant="全转移",
            transitions=[{"id": "T1"}],
        )
        state_all = state_model(
            "TM-4",
            variant="全状态",
            states=["S1"],
            transitions=[{"id": "T1"}],
        )
        table = table_model("TM-2")
        table["rules"] = [{"id": "R1"}]
        combo = {
            "id": "TM-3",
            "model_form": "组合",
            "strength": "成对",
            "strategy": {"variant": ""},
            "parameters": [
                {"id": "P1", "name": "A", "values": ["1"]},
                {"id": "P2", "name": "B", "values": ["2"]},
            ],
            "constraints": [],
        }
        models = [state_full, table, combo, state_all]

        # 跨不同 model_form：报一条并停止本 TCOV 的后续 B33 检查
        tcov = {
            "id": "TCOV-1",
            "technique": "判定表测试",
            "variant": "全转移",
            "trace_refs": [
                {"tm_ref": "TM-1", "element_ids": ["T1"]},
                {"tm_ref": "TM-2", "element_ids": ["R1"]},
            ],
        }
        rep = run(models, [tcov])
        b33 = issues_with(rep, B33)
        self.assertEqual(len(b33), 1)
        self.assertEqual(b33[0].file, loader.FILE_CASE)
        self.assertEqual(b33[0].entry_id, "TCOV-1")
        self.assertEqual(b33[0].field, "coverage_items[0].trace_refs")
        self.assertIn("trace_refs 不能跨不同 model_form", b33[0].message)
        self.assertIn("状态转移", b33[0].message)
        self.assertIn("判定表", b33[0].message)

        # technique 与形态对应技术不符
        tcov = {
            "id": "TCOV-1",
            "technique": "判定表测试",
            "variant": "全转移",
            "trace_refs": [{"tm_ref": "TM-1", "element_ids": ["T1"]}],
        }
        rep = run(models, [tcov])
        b33 = issues_with(rep, B33)
        self.assertEqual(len(b33), 1)
        self.assertEqual(b33[0].field, "coverage_items[0].technique")
        self.assertIn(
            "technique 应为「状态转移测试」，实际是「判定表测试」",
            b33[0].message,
        )

        # technique 不在 TECHNIQUES 内不报（B9 负责）
        tcov = {
            "id": "TCOV-1",
            "technique": "瞎写的技术",
            "variant": "全转移",
            "trace_refs": [{"tm_ref": "TM-1", "element_ids": ["T1"]}],
        }
        rep = run(models, [tcov])
        self.assertEqual(issues_with(rep, B33), [])

        # variant 与 model_variant_of 不符
        tcov = {
            "id": "TCOV-1",
            "technique": "状态转移测试",
            "variant": "全状态",
            "trace_refs": [{"tm_ref": "TM-1", "element_ids": ["T1"]}],
        }
        rep = run(models, [tcov])
        b33 = issues_with(rep, B33)
        self.assertEqual(len(b33), 1)
        self.assertEqual(b33[0].field, "coverage_items[0].variant")
        self.assertIn("variant 与指向模型不一致", b33[0].message)
        self.assertIn("TM-1", b33[0].message)
        self.assertIn("全转移", b33[0].message)
        self.assertIn("全状态", b33[0].message)

        # 组合模型的档位是 strength
        tcov = {
            "id": "TCOV-1",
            "technique": "组合测试",
            "variant": "完全组合",
            "trace_refs": [{"tm_ref": "TM-3", "element_ids": ["A=1"]}],
        }
        rep = run(models, [tcov])
        b33 = issues_with(rep, B33)
        self.assertEqual(len(b33), 1)
        self.assertEqual(b33[0].field, "coverage_items[0].variant")
        self.assertIn("成对", b33[0].message)
        self.assertIn("完全组合", b33[0].message)

        tcov["variant"] = "成对"
        rep = run(models, [tcov])
        self.assertEqual(issues_with(rep, B33), [])

        # 无档位模型的 variant 必须是 ""
        tcov = {
            "id": "TCOV-1",
            "technique": "判定表测试",
            "variant": "",
            "trace_refs": [{"tm_ref": "TM-2", "element_ids": ["R1"]}],
        }
        rep = run(models, [tcov])
        self.assertEqual(issues_with(rep, B33), [])
        tcov["variant"] = "全转移"
        rep = run(models, [tcov])
        b33 = issues_with(rep, B33)
        self.assertEqual(len(b33), 1)
        self.assertEqual(b33[0].field, "coverage_items[0].variant")
        self.assertIn("TM-2", b33[0].message)
        self.assertIn("全转移", b33[0].message)

        # 同形态多个模型：只列不一致的模型
        tcov = {
            "id": "TCOV-1",
            "technique": "状态转移测试",
            "variant": "全转移",
            "trace_refs": [
                {"tm_ref": "TM-1", "element_ids": ["T1"]},
                {"tm_ref": "TM-4", "element_ids": ["S1"]},
            ],
        }
        rep = run(models, [tcov])
        b33 = issues_with(rep, B33)
        self.assertEqual(len(b33), 1)
        self.assertIn("TM-4", b33[0].message)
        self.assertNotIn("TM-1", b33[0].message)

        # 空 trace_refs 不报 B33
        rep = run(models, [{"id": "TCOV-1", "trace_refs": []}])
        self.assertEqual(issues_with(rep, B33), [])


class B34DuplicateRefTests(unittest.TestCase):
    def test_b34_reference_duplicates_and_nswitch_exemption(self):
        state_n = state_model(
            "TM-1",
            variant="2-switch",
            transitions=[{"id": "T1"}],
        )
        state_full = state_model(
            "TM-2",
            variant="全转移",
            transitions=[{"id": "T1"}],
        )
        state_zero = state_model(
            "TM-3",
            variant="0-switch",
            transitions=[{"id": "T1"}],
        )
        scenario = {
            "id": "TM-4",
            "model_form": "场景",
            "strategy": {"variant": ""},
            "actors": [],
            "steps": [],
            "scenarios": [
                {"id": "SC1", "step_ids": ["S1", "S1"]},
            ],
        }
        models = [state_n, state_full, state_zero, scenario]
        cases = [
            {
                "id": "TC-1",
                "data_refs": ["DATA-1", "DATA-1"],
                "env_refs": ["ENV-1", "ENV-2", "ENV-1"],
                "pre_tc_refs": ["TC-2", "TC-2"],
            }
        ]
        procedures = [
            {
                "id": "TP-1",
                "ordered_tc_refs": ["TC-1", "TC-1"],
                "pre_tp_refs": ["TP-2", "TP-2"],
                "env_refs": ["ENV-1", "ENV-1"],
                "data_refs": ["DATA-1", "DATA-1"],
            }
        ]
        coverage_map = [{"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-1"]}]
        model_trace = [
            {"basis": "依据", "tm_refs": ["TM-1", "TM-1"], "note": ""}
        ]
        coverage_items = [
            {
                "id": "TCOV-1",
                "trace_refs": [
                    {"tm_ref": "TM-1", "element_ids": ["T1", "T1"]},
                    {"tm_ref": "TM-2", "element_ids": ["T1", "T1"]},
                    {"tm_ref": "TM-3", "element_ids": ["T1", "T1"]},
                    {"tm_ref": "TM-9", "element_ids": ["T1", "T1"]},
                ],
            }
        ]
        rep = run(
            models,
            coverage_items,
            cases=cases,
            procedures=procedures,
            coverage_map=coverage_map,
            model_trace=model_trace,
        )
        expected = [
            (loader.FILE_CASE, "TC-1", "cases[0].data_refs", "DATA-1"),
            (loader.FILE_CASE, "TC-1", "cases[0].env_refs", "ENV-1"),
            (loader.FILE_CASE, "TC-1", "cases[0].pre_tc_refs", "TC-2"),
            (
                loader.FILE_PROC,
                "TP-1",
                "procedures[0].ordered_tc_refs",
                "TC-1",
            ),
            (loader.FILE_PROC, "TP-1", "procedures[0].pre_tp_refs", "TP-2"),
            (loader.FILE_PROC, "TP-1", "procedures[0].env_refs", "ENV-1"),
            (loader.FILE_PROC, "TP-1", "procedures[0].data_refs", "DATA-1"),
            (loader.FILE_CASE, "", "coverage_map[0].tc_refs", "TC-1"),
            (loader.FILE_MODEL, "", "model_trace[0].tm_refs", "TM-1"),
            (
                loader.FILE_MODEL,
                "TM-4",
                "models[3].scenarios[0].step_ids",
                "S1",
            ),
            (
                loader.FILE_CASE,
                "TCOV-1",
                "coverage_items[0].trace_refs[1].element_ids",
                "T1",
            ),
            (
                loader.FILE_CASE,
                "TCOV-1",
                "coverage_items[0].trace_refs[2].element_ids",
                "T1",
            ),
            (
                loader.FILE_CASE,
                "TCOV-1",
                "coverage_items[0].trace_refs[3].element_ids",
                "T1",
            ),
        ]
        self.assertEqual(len(rep.issues), len(expected))
        self.assertEqual([issue.rule for issue in rep.issues], [B34] * len(expected))
        self.assertEqual(
            [
                (issue.file, issue.entry_id, issue.field)
                for issue in rep.issues
            ],
            [item[:3] for item in expected],
        )
        for issue, item in zip(rep.issues, expected):
            self.assertIn(f"引用数组内有重复项「{item[3]}」", issue.message)

        # 档位不可判定的状态模型（"N-switch" 不合法）不豁免
        rep = run(
            [
                state_model(
                    "TM-1",
                    variant="N-switch",
                    transitions=[{"id": "T1"}],
                )
            ],
            [
                {
                    "id": "TCOV-1",
                    "trace_refs": [
                        {"tm_ref": "TM-1", "element_ids": ["T1", "T1"]}
                    ],
                }
            ],
        )
        b34 = issues_with(rep, B34)
        self.assertEqual(len(b34), 1)
        self.assertEqual(
            b34[0].field, "coverage_items[0].trace_refs[0].element_ids"
        )

        # 同一值重复多次只报一次；多个重复值按首次重复出现顺序报
        rep = run(
            [],
            [],
            cases=[
                {
                    "id": "TC-1",
                    "data_refs": [
                        "DATA-1",
                        "DATA-2",
                        "DATA-2",
                        "DATA-1",
                        "DATA-1",
                    ],
                }
            ],
        )
        b34 = issues_with(rep, B34)
        self.assertEqual(len(b34), 2)
        self.assertIn("DATA-2", b34[0].message)
        self.assertIn("DATA-1", b34[1].message)


class MalformedInputTests(unittest.TestCase):
    def test_b30_b34_malformed_inputs_skip_safely(self):
        # models 非列表
        docs = docs_from(
            model_list="oops",
            coverage_items=[
                {
                    "id": "TCOV-1",
                    "trace_refs": [
                        {"tm_ref": "foo", "element_ids": ["T1"]}
                    ],
                }
            ],
        )
        rep = report.Report()
        self.assertIsNone(model_common.run(docs, rep))
        self.assertTrue(all(issue.rule in ALL_RULES for issue in rep.issues))
        self.assertEqual(len(issues_with(rep, B32)), 1)

        # models 项为字符串或非字符串 id；数组字段类型全错
        rep = run(
            [
                "not-a-model",
                5,
                None,
                {
                    "id": 7,
                    "model_form": "状态转移",
                    "strategy": {"variant": "全转移"},
                    "states": "S1",
                    "events": {"bad": 1},
                    "transitions": "bad",
                },
            ],
            [],
        )
        self.assertEqual(rep.issues, [])

        # 分类树结构畸形（tree 非对象、children 非列表、节点非对象、id 非字符串）
        for tree_value in (
            "bad",
            {"id": "ROOT", "children": "bad"},
            {
                "id": "ROOT",
                "children": [
                    "bad-child",
                    {"id": 5, "children": "bad"},
                    {"id": "L1", "children": [None]},
                ],
            },
        ):
            rep = run(
                [
                    {
                        "id": "TM-1",
                        "model_form": "分类树",
                        "strategy": {"variant": "最小化"},
                        "tree": tree_value,
                    }
                ],
                [],
            )
            self.assertEqual(rep.issues, [])

        # 判定表数组类型全错
        rep = run(
            [
                {
                    "id": "TM-1",
                    "model_form": "判定表",
                    "strategy": {"variant": ""},
                    "condition_stubs": "bad",
                    "action_stubs": [1, {"id": 5, "name": None}],
                    "rules": {"bad": 1},
                }
            ],
            [],
        )
        self.assertEqual(rep.issues, [])

        # 非字符串 id 跳过；字符串重复照常报
        rep = run(
            [
                state_model(
                    states=[1, 1, "A", "A"],
                    events=["E1", None, None, "E1"],
                    transitions=[{"id": 5}, {"id": 5}, "bad"],
                )
            ],
            [],
        )
        b30 = issues_with(rep, B30)
        b31 = issues_with(rep, B31)
        self.assertEqual(b30, [])
        self.assertEqual(len(b31), 2)
        self.assertEqual(
            [issue.field for issue in b31],
            ["models[0].states", "models[0].events"],
        )

        # trace_refs / element_ids 畸形
        rep = run(
            [state_model("TM-1", transitions=[{"id": "T1"}])],
            [
                "bad-tcov",
                {
                    "id": "TCOV-1",
                    "trace_refs": "not-list",
                },
                {
                    "id": "TCOV-2",
                    "trace_refs": [
                        "bad-ref",
                        {"tm_ref": 123, "element_ids": ["T1"]},
                        {"tm_ref": "TM-1", "element_ids": "not-list"},
                        {"tm_ref": "TM-1", "element_ids": [1, 2, "T1"]},
                        {"element_ids": ["T1"]},
                        {"tm_ref": "TM-1", "element_ids": []},
                    ],
                },
            ],
        )
        b32 = issues_with(rep, B32)
        self.assertEqual(len(b32), 1)
        self.assertEqual(b32[0].entry_id, "TCOV-2")
        self.assertEqual(
            b32[0].field, "coverage_items[2].trace_refs[5].element_ids"
        )
        self.assertTrue(all(issue.rule in ALL_RULES for issue in rep.issues))

        # coverage_items 非列表
        rep = run([], coverage_items={"bad": 1})
        self.assertEqual(rep.issues, [])

        # cases/procedures/coverage_map/model_trace 与场景数组畸形
        rep = run(
            [
                {
                    "id": "TM-1",
                    "model_form": "场景",
                    "strategy": {"variant": ""},
                    "actors": "bad",
                    "steps": {},
                    "scenarios": [
                        "bad",
                        {"id": "SC1", "step_ids": "bad"},
                        {"id": 5, "step_ids": ["S1", 7, "S1"]},
                    ],
                }
            ],
            [],
            cases=[
                "bad",
                {
                    "id": "TC-1",
                    "data_refs": "bad",
                    "env_refs": [1, 1],
                    "pre_tc_refs": None,
                },
                {"id": 5, "data_refs": ["DATA-1", "DATA-1"]},
            ],
            procedures="not-list",
            coverage_map="not-list",
            model_trace={"bad": 1},
        )
        b34 = issues_with(rep, B34)
        self.assertEqual(len(b34), 2)
        self.assertEqual(
            [issue.field for issue in b34],
            [
                "cases[2].data_refs",
                "models[0].scenarios[2].step_ids",
            ],
        )
        self.assertEqual(b34[0].entry_id, "")
        self.assertEqual(b34[1].entry_id, "TM-1")
        self.assertEqual(rep.issues, b34)

        # coverage_items 中 TCOV id 非字符串时 entry_id 用空串
        rep = run(
            [state_model("TM-1", transitions=[{"id": "T1"}])],
            [
                {
                    "id": 9,
                    "trace_refs": [
                        {"tm_ref": "TM-1", "element_ids": []}
                    ],
                }
            ],
        )
        b32 = issues_with(rep, B32)
        self.assertEqual(len(b32), 1)
        self.assertEqual(b32[0].entry_id, "")


if __name__ == "__main__":
    unittest.main()
