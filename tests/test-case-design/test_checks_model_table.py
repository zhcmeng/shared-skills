#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.model_table（B38–B40）的测试。

    python tests/test-case-design/test_checks_model_table.py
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
from tcd.checks import model_table  # noqa: E402

B38 = vocab.RULE_TABLE_STRUCTURE
B39 = vocab.RULE_TABLE_WILDCARD
B40 = vocab.RULE_TABLE_COVERAGE


def cond_stub(stub_id, values):
    """构造一个条件桩；values 原样传入可构造非列表畸形值。"""
    return {
        "id": stub_id,
        "name": f"条件{stub_id}",
        "values": list(values) if isinstance(values, (list, tuple)) else values,
    }


def action_stub(stub_id):
    """构造一个动作桩。"""
    return {"id": stub_id, "name": f"动作{stub_id}"}


def rule(rule_id, conditions, actions=None, infeasible_reason="", merged_note=""):
    """构造一条判定表规则；默认只配一个 A1=Y 动作。"""
    return {
        "id": rule_id,
        "conditions": dict(conditions),
        "actions": {"A1": "Y"} if actions is None else actions,
        "infeasible_reason": infeasible_reason,
        "merged_note": merged_note,
    }


def table_model(
    condition_stubs=None, action_stubs=None, rules=None, model_id="TM-1"
):
    """构造判定表模型；默认两个条件桩、一个动作桩。"""
    return {
        "id": model_id,
        "model_form": "判定表",
        "strategy": {"techniques": ["判定表测试"], "note": "", "variant": ""},
        "condition_stubs": (
            [cond_stub("C1", ["a", "b"]), cond_stub("C2", ["x", "y"])]
            if condition_stubs is None
            else condition_stubs
        ),
        "action_stubs": (
            [action_stub("A1")] if action_stubs is None else action_stubs
        ),
        "rules": [] if rules is None else rules,
    }


def tcov(
    tcov_id,
    elements,
    infeasible_reason="",
    map_tc_refs=("TC-1",),
    tm_ref="TM-1",
):
    """返回 (coverage_items 项, coverage_map 行) 二元组。"""
    item = {
        "id": tcov_id,
        "technique": "判定表测试",
        "variant": "",
        "infeasible_reason": infeasible_reason,
        "trace_refs": [
            {
                "tm_ref": tm_ref,
                "element_ids": (
                    list(elements)
                    if isinstance(elements, (list, tuple))
                    else elements
                ),
            }
        ],
    }
    map_row = {"tcov": tcov_id, "tc_refs": list(map_tc_refs)}
    return item, map_row


def split(pairs):
    """把多个 tcov(...) 二元组拆成 (coverage_items 列表, coverage_map 列表)。"""
    return [pair[0] for pair in pairs], [pair[1] for pair in pairs]


def run(models, tcovs=(), maps=()):
    """直接调 model_table.run，返回本次 Report。"""
    docs = loader.Docs(
        Path("."),
        {
            loader.FILE_MODEL: {"models": list(models), "model_trace": []},
            loader.FILE_CASE: {
                "coverage_items": list(tcovs),
                "coverage_map": list(maps),
                "cases": [],
                "common_preconditions": "",
            },
        },
        {},
        [],
    )
    rep = report.Report()
    model_table.run(docs, rep)
    return rep


def issues_with(rep, rule_id):
    """取指定规则的全部 issue。"""
    return [issue for issue in rep.issues if issue.rule == rule_id]


class B38StructureTests(unittest.TestCase):
    def test_b38_stub_keys_values_actions_merged_and_duplicates(self):
        # 桩数组为空 -> 各报一条 B38（定位 models[0].condition_stubs / action_stubs）
        model = table_model(condition_stubs=[], action_stubs=[], rules=[])
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 2)
        self.assertEqual(
            [issue.field for issue in b38],
            ["models[0].condition_stubs", "models[0].action_stubs"],
        )
        self.assertIn("condition_stubs 不能为空数组", b38[0].message)
        self.assertIn("action_stubs 不能为空数组", b38[1].message)
        for issue in b38:
            self.assertEqual(issue.file, loader.FILE_MODEL)
            self.assertEqual(issue.entry_id, "TM-1")

        # 缺 C2 -> 一条 B38，消息含缺失桩 id；不自动补 "-"
        model = table_model(rules=[rule("R1", {"C1": "a"})])
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertEqual(b38[0].file, loader.FILE_MODEL)
        self.assertEqual(b38[0].entry_id, "TM-1")
        self.assertEqual(b38[0].field, "models[0].rules[0].conditions")
        self.assertIn(
            "规则 R1 的 conditions 键与 condition_stubs 不一致",
            b38[0].message,
        )
        self.assertIn("缺少 C2", b38[0].message)
        self.assertNotIn("多出", b38[0].message)

        # 多 C9 -> 一条 B38，消息含多余键；缺与多合并成一条
        model = table_model(
            rules=[rule("R1", {"C1": "a", "C2": "x", "C9": "z"})]
        )
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertIn("多出 C9", b38[0].message)
        self.assertNotIn("缺少", b38[0].message)

        model = table_model(rules=[rule("R1", {"C1": "a", "C9": "z"})])
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertIn("缺少 C2", b38[0].message)
        self.assertIn("多出 C9", b38[0].message)

        # conditions 键集不等（缺 C2）时仍独立检查 actions 键集（缺 A2）
        model = table_model(
            condition_stubs=[
                cond_stub("C1", ["a", "b"]),
                cond_stub("C2", ["x", "y"]),
            ],
            action_stubs=[action_stub("A1"), action_stub("A2")],
            rules=[rule("R1", {"C1": "a"}, actions={"A1": "Y"})],
        )
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 2)
        by_field = {issue.field: issue for issue in b38}
        self.assertEqual(
            set(by_field),
            {
                "models[0].rules[0].conditions",
                "models[0].rules[0].actions",
            },
        )
        self.assertIn(
            "规则 R1 的 conditions 键与 condition_stubs 不一致",
            by_field["models[0].rules[0].conditions"].message,
        )
        self.assertIn(
            "缺少 C2", by_field["models[0].rules[0].conditions"].message
        )
        self.assertIn(
            "规则 R1 的 actions 键与 action_stubs 不一致",
            by_field["models[0].rules[0].actions"].message,
        )
        self.assertIn("缺少 A2", by_field["models[0].rules[0].actions"].message)

        # 条件值不在桩 values 与 "-" 内 -> B38
        model = table_model(rules=[rule("R1", {"C1": "c", "C2": "x"})])
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertEqual(b38[0].field, "models[0].rules[0].conditions")
        self.assertIn(
            '规则 R1 的条件 C1 取值「c」不在桩取值与 "-" 内',
            b38[0].message,
        )

        # 非字符串条件值（数字/布尔）同样按 B38 报，指出实际值
        model = table_model(rules=[rule("R1", {"C1": 5, "C2": True})])
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 2)
        self.assertTrue(
            any("C1" in issue.message and "5" in issue.message for issue in b38)
        )
        self.assertTrue(
            any(
                "C2" in issue.message and "true" in issue.message
                for issue in b38
            )
        )

        # 条件含 "-" 且 merged_note 为空白 -> B38；非空则通过
        model = table_model(
            rules=[rule("R1", {"C1": "-", "C2": "x"}, merged_note="   ")]
        )
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertEqual(b38[0].field, "models[0].rules[0].merged_note")
        self.assertIn(
            '规则 R1 的条件含 "-"，merged_note 不能为空', b38[0].message
        )

        model = table_model(
            rules=[rule("R1", {"C1": "-", "C2": "x"}, merged_note="合并说明")]
        )
        rep = run([model])
        self.assertEqual(issues_with(rep, B38), [])

        # 可行规则动作 "-" -> B38；不可行规则动作 "-" -> 通过
        model = table_model(
            rules=[rule("R1", {"C1": "a", "C2": "x"}, actions={"A1": "-"})]
        )
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertEqual(b38[0].field, "models[0].rules[0].actions")
        self.assertIn(
            '可行规则 R1 的动作 A1 只能是 Y 或 N，禁止 "-"', b38[0].message
        )

        model = table_model(
            rules=[
                rule(
                    "R2",
                    {"C1": "a", "C2": "x"},
                    actions={"A1": "-"},
                    infeasible_reason="不可达",
                )
            ]
        )
        rep = run([model])
        self.assertEqual(issues_with(rep, B38), [])

        # 不可行动作非 Y/N/- -> B38；可行动作非 Y/N 也指出实际值
        model = table_model(
            rules=[
                rule(
                    "R2",
                    {"C1": "a", "C2": "x"},
                    actions={"A1": "X"},
                    infeasible_reason="不可达",
                )
            ]
        )
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertIn(
            '不可行规则 R2 的动作 A1 只能是 Y、N 或 "-"', b38[0].message
        )
        self.assertIn("X", b38[0].message)

        model = table_model(
            rules=[
                rule(
                    "R1",
                    {"C1": "a", "C2": "x"},
                    actions={"A1": "X"},
                )
            ]
        )
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertIn(
            '可行规则 R1 的动作 A1 只能是 Y 或 N，禁止 "-"', b38[0].message
        )
        self.assertIn("X", b38[0].message)

        model = table_model(
            rules=[
                rule(
                    "R1",
                    {"C1": "a", "C2": "x"},
                    actions={"A1": True},
                )
            ]
        )
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertIn("true", b38[0].message)

        # 两条规则按 condition_stubs 声明顺序取值元组相同 -> B38，列两规则 id
        model = table_model(
            rules=[
                rule("R1", {"C1": "a", "C2": "x"}),
                rule("R2", {"C2": "x", "C1": "a"}),
            ]
        )
        rep = run([model])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertEqual(b38[0].file, loader.FILE_MODEL)
        self.assertEqual(b38[0].entry_id, "TM-1")
        self.assertEqual(b38[0].field, "models[0].rules")
        self.assertEqual(b38[0].message, "规则条件元组重复：R1、R2")


class B39WildcardTests(unittest.TestCase):
    def test_b39_infeasible_wildcard_covers_feasible(self):
        # 不可行 r_b 用 "-" 通配覆盖具体可行 r_a；按 r_b 外层、r_a 内层顺序
        model = table_model(
            condition_stubs=[
                cond_stub("C1", ["a", "b"]),
                cond_stub("C2", ["x", "y"]),
            ],
            action_stubs=[action_stub("A1")],
            rules=[
                rule("R1", {"C1": "a", "C2": "x"}),
                rule("R2", {"C1": "b", "C2": "y"}),
                rule(
                    "R3",
                    {"C1": "-", "C2": "-"},
                    infeasible_reason="不可达",
                    merged_note="通配",
                ),
                rule(
                    "R4",
                    {"C1": "a", "C2": "-"},
                    infeasible_reason="不可达",
                    merged_note="通配",
                ),
            ],
        )
        rep = run([model])
        b39 = issues_with(rep, B39)
        self.assertEqual(
            [issue.message for issue in b39],
            [
                "不可行通配规则 R3 覆盖了具体可行规则组合 R1",
                "不可行通配规则 R3 覆盖了具体可行规则组合 R2",
                "不可行通配规则 R4 覆盖了具体可行规则组合 R1",
            ],
        )
        self.assertEqual(
            [issue.field for issue in b39],
            [
                "models[0].rules[2].conditions",
                "models[0].rules[2].conditions",
                "models[0].rules[3].conditions",
            ],
        )
        for issue in b39:
            self.assertEqual(issue.file, loader.FILE_MODEL)
            self.assertEqual(issue.entry_id, "TM-1")

        # 不可行 r_b 用与 r_a 相同的具体值也算覆盖
        model = table_model(
            condition_stubs=[cond_stub("C1", ["a"])],
            action_stubs=[action_stub("A1")],
            rules=[
                rule("R1", {"C1": "a"}),
                rule("R2", {"C1": "a"}, infeasible_reason="不可达"),
            ],
        )
        rep = run([model])
        b39 = issues_with(rep, B39)
        self.assertEqual(
            [issue.message for issue in b39],
            ["不可行通配规则 R2 覆盖了具体可行规则组合 R1"],
        )

        # r_a 含 "-" 时跳过（即使 r_b 与之逐值相同也不报）
        model = table_model(
            condition_stubs=[cond_stub("C1", ["a"])],
            action_stubs=[action_stub("A1")],
            rules=[
                rule("R1", {"C1": "-"}, merged_note="合并"),
                rule(
                    "R2",
                    {"C1": "-"},
                    infeasible_reason="不可达",
                    merged_note="合并",
                ),
            ],
        )
        rep = run([model])
        self.assertEqual(issues_with(rep, B39), [])

        # r_b 的条件有具体值不匹配 -> 不报
        model = table_model(
            condition_stubs=[cond_stub("C1", ["a", "b"])],
            action_stubs=[action_stub("A1")],
            rules=[
                rule("R1", {"C1": "a"}),
                rule("R2", {"C1": "b"}, infeasible_reason="不可达"),
            ],
        )
        rep = run([model])
        self.assertEqual(issues_with(rep, B39), [])


class B40CoverageTests(unittest.TestCase):
    def _base_model(self):
        """R1 可行、R2 不可行；R2 的动作 "-" 对不可行规则合法。"""
        return table_model(
            condition_stubs=[cond_stub("C1", ["a", "b"])],
            action_stubs=[action_stub("A1")],
            rules=[
                rule("R1", {"C1": "a"}, actions={"A1": "Y"}),
                rule(
                    "R2",
                    {"C1": "b"},
                    actions={"A1": "-"},
                    infeasible_reason="不可达",
                ),
            ],
        )

    def test_b40_r_ok_bijection_and_t(self):
        model = self._base_model()

        # 仅 TCOV R1，coverage_map 非空 -> 通过；T=1、N=1、C=100%
        items, maps = split([tcov("TCOV-1", ["R1"])])
        rep = run([model], items, maps)
        self.assertEqual(rep.issues, [])
        self.assertEqual(
            rep.coverage_lines, ["TM-1 判定表：T=1，N=1，C=100%"]
        )

        # R2 被 TCOV 指向 -> TCOV 级 B40（不可行规则不得被指向）
        items, maps = split(
            [
                tcov("TCOV-1", ["R1"]),
                tcov("TCOV-2", ["R2"], map_tc_refs=()),
            ]
        )
        rep = run([model], items, maps)
        b40 = issues_with(rep, B40)
        self.assertEqual(len(b40), 1)
        self.assertEqual(b40[0].file, loader.FILE_CASE)
        self.assertEqual(b40[0].entry_id, "TCOV-2")
        self.assertEqual(b40[0].field, "coverage_items[1].trace_refs")
        self.assertIn(
            "不可行规则 R2 不导出 TCOV，不得被 trace_refs 指向",
            b40[0].message,
        )
        self.assertEqual(
            rep.coverage_lines, ["TM-1 判定表：T=1，N=1，C=100%"]
        )

        # 不可行 TCOV 指向判定表模型 -> TCOV 级 B40；不计 N
        items, maps = split(
            [
                tcov("TCOV-1", ["R1"]),
                tcov(
                    "TCOV-2",
                    ["R1"],
                    infeasible_reason="该组合不可行",
                    map_tc_refs=(),
                ),
            ]
        )
        rep = run([model], items, maps)
        b40 = issues_with(rep, B40)
        self.assertEqual(len(b40), 1)
        self.assertEqual(b40[0].file, loader.FILE_CASE)
        self.assertEqual(b40[0].entry_id, "TCOV-2")
        self.assertEqual(b40[0].field, "coverage_items[1].trace_refs")
        self.assertIn("判定表模型 TM-1 的 TCOV 必须可行", b40[0].message)
        self.assertEqual(
            rep.coverage_lines, ["TM-1 判定表：T=1，N=1，C=100%"]
        )

        # element_ids 长度 2 或 0 -> TCOV 级 B40
        items, maps = split(
            [
                tcov("TCOV-1", ["R1"]),
                tcov("TCOV-2", ["R1", "R2"], map_tc_refs=()),
                tcov("TCOV-3", [], map_tc_refs=()),
            ]
        )
        rep = run([model], items, maps)
        b40 = issues_with(rep, B40)
        self.assertEqual(len(b40), 2)
        self.assertEqual(
            [issue.entry_id for issue in b40], ["TCOV-2", "TCOV-3"]
        )
        for issue in b40:
            self.assertEqual(issue.file, loader.FILE_CASE)
            self.assertIn(
                "指向判定表模型 TM-1 的 element_ids 长度必须为 1"
                "（写单个规则 id）",
                issue.message,
            )
        self.assertEqual(
            [issue.field for issue in b40],
            [
                "coverage_items[1].trace_refs",
                "coverage_items[2].trace_refs",
            ],
        )
        self.assertEqual(
            rep.coverage_lines, ["TM-1 判定表：T=1，N=1，C=100%"]
        )

        # R1 重复两条 TCOV -> 模型级 B40 重复
        items, maps = split(
            [
                tcov("TCOV-1", ["R1"]),
                tcov("TCOV-2", ["R1"], map_tc_refs=()),
            ]
        )
        rep = run([model], items, maps)
        b40 = issues_with(rep, B40)
        self.assertEqual(len(b40), 1)
        self.assertEqual(b40[0].file, loader.FILE_CASE)
        self.assertEqual(b40[0].entry_id, "TM-1")
        self.assertEqual(b40[0].field, "coverage_items")
        self.assertEqual(b40[0].message, "规则 R1 被多条 TCOV 覆盖：TCOV-1、TCOV-2")
        self.assertEqual(
            rep.coverage_lines, ["TM-1 判定表：T=1，N=1，C=100%"]
        )

        # 缺 R1 -> 模型级 B40 缺少；R2 不计入 T
        rep = run([model], [], [])
        b40 = issues_with(rep, B40)
        self.assertEqual(len(b40), 1)
        self.assertEqual(b40[0].file, loader.FILE_CASE)
        self.assertEqual(b40[0].entry_id, "TM-1")
        self.assertEqual(b40[0].field, "coverage_items")
        self.assertEqual(b40[0].message, "模型 TM-1 缺少可行规则的覆盖项：R1")
        self.assertEqual(
            rep.coverage_lines, ["TM-1 判定表：T=1，N=0，C=0%"]
        )

        # 未知规则 id 的 TCOV 由 B32 负责，B40 跳过且不破坏 R1 覆盖
        items, maps = split(
            [
                tcov("TCOV-1", ["R1"]),
                tcov("TCOV-2", ["R9"], map_tc_refs=()),
            ]
        )
        rep = run([model], items, maps)
        self.assertEqual(issues_with(rep, B40), [])
        self.assertEqual(
            rep.coverage_lines, ["TM-1 判定表：T=1，N=1，C=100%"]
        )

    def test_b40_t_zero_and_partial_percent(self):
        # R_ok 为空：T=0、N=0 -> 100%
        model = table_model(
            condition_stubs=[cond_stub("C1", ["a"])],
            action_stubs=[action_stub("A1")],
            rules=[],
        )
        rep = run([model])
        self.assertEqual(rep.issues, [])
        self.assertEqual(
            rep.coverage_lines, ["TM-1 判定表：T=0，N=0，C=100%"]
        )

        # T=2、N=1 -> 50%
        model = table_model(
            condition_stubs=[cond_stub("C1", ["a", "b"])],
            action_stubs=[action_stub("A1")],
            rules=[
                rule("R1", {"C1": "a"}),
                rule("R2", {"C1": "b"}),
            ],
        )
        items, maps = split([tcov("TCOV-1", ["R1"])])
        rep = run([model], items, maps)
        self.assertEqual(
            rep.coverage_lines, ["TM-1 判定表：T=2，N=1，C=50%"]
        )
        b40 = issues_with(rep, B40)
        self.assertEqual(len(b40), 1)
        self.assertIn("模型 TM-1 缺少可行规则的覆盖项：R2", b40[0].message)

        # T=0、N=1 -> 0.0%
        model = table_model(
            condition_stubs=[cond_stub("C1", ["a"])],
            action_stubs=[action_stub("A1")],
            rules=[],
        )
        items, maps = split([tcov("TCOV-1", ["R9"])])
        rep = run([model], items, maps)
        self.assertEqual(
            rep.coverage_lines, ["TM-1 判定表：T=0，N=1，C=0.0%"]
        )
        self.assertEqual(issues_with(rep, B40), [])


class MalformedInputTests(unittest.TestCase):
    def test_b38_b40_malformed_inputs_skip_safely(self):
        # models / coverage_items 非列表或根非对象：整体跳过
        docs_bad = loader.Docs(
            Path("."),
            {
                loader.FILE_MODEL: {"models": "bad"},
                loader.FILE_CASE: {"coverage_items": "bad"},
            },
            {},
            [],
        )
        rep = report.Report()
        model_table.run(docs_bad, rep)
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, [])

        docs_bad2 = loader.Docs(
            Path("."),
            {loader.FILE_MODEL: "bad", loader.FILE_CASE: "bad"},
            {},
            [],
        )
        rep = report.Report()
        model_table.run(docs_bad2, rep)
        self.assertEqual(rep.issues, [])

        # 桩/规则非列表、项为字符串、字段类型错：不抛异常
        models = [
            table_model(
                model_id="TM-1",
                condition_stubs="bad",
                action_stubs="bad",
                rules="bad",
            ),
            table_model(
                model_id="TM-2",
                condition_stubs=[1, "x"],
                action_stubs=[{"id": 5}],
                rules=[{"id": "R1"}],
            ),
            table_model(model_id="TM-3", rules=[1, "bad"]),
            table_model(
                model_id="TM-4",
                condition_stubs=[cond_stub("C1", ["a"])],
                action_stubs=[action_stub("A1")],
                rules=[
                    {
                        "id": "R1",
                        "conditions": "bad",
                        "actions": None,
                        "infeasible_reason": "",
                        "merged_note": "",
                    }
                ],
            ),
            table_model(
                model_id="TM-5",
                condition_stubs=[cond_stub("C1", ["a"])],
                action_stubs=[action_stub("A1")],
                rules=[
                    {
                        "id": 5,
                        "conditions": {},
                        "actions": {},
                        "infeasible_reason": "",
                        "merged_note": "",
                    }
                ],
            ),
        ]
        rep = run(models, [], [])
        self.assertIsInstance(rep, report.Report)
        # 仅 TM-4（id 与 infeasible_reason 为字符串，可构造 R_ok）触发 B40
        b40 = issues_with(rep, B40)
        self.assertEqual(len(b40), 1)
        self.assertEqual(b40[0].entry_id, "TM-4")
        self.assertIn("模型 TM-4 缺少可行规则的覆盖项：R1", b40[0].message)
        self.assertEqual(issues_with(rep, B38), [])
        self.assertEqual(issues_with(rep, B39), [])
        self.assertEqual(
            rep.coverage_lines, ["TM-4 判定表：T=1，N=0，C=0%"]
        )

        # 桩项为字符串 -> 桩定义不可用，B38/B39 跳过
        model = table_model(
            model_id="TM-10",
            condition_stubs=["C1"],
            action_stubs=[action_stub("A1")],
            rules=[],
        )
        rep = run([model], [], [])
        self.assertEqual(issues_with(rep, B38), [])
        self.assertEqual(
            rep.coverage_lines, ["TM-10 判定表：T=0，N=0，C=100%"]
        )

        # 条件值含数字/布尔 -> B38，不抛异常
        model = table_model(
            model_id="TM-6",
            condition_stubs=[cond_stub("C1", ["a"]), cond_stub("C2", ["x"])],
            action_stubs=[action_stub("A1")],
            rules=[rule("R1", {"C1": 5, "C2": False}, actions={"A1": "Y"})],
        )
        rep = run([model], [], [])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 2)
        self.assertTrue(
            any("C1" in issue.message and "5" in issue.message for issue in b38)
        )
        self.assertTrue(
            any(
                "C2" in issue.message and "false" in issue.message
                for issue in b38
            )
        )

        # 动作值非字符串 -> B38，不抛异常
        model = table_model(
            model_id="TM-7",
            condition_stubs=[cond_stub("C1", ["a"])],
            action_stubs=[action_stub("A1")],
            rules=[rule("R1", {"C1": "a"}, actions={"A1": None})],
        )
        rep = run([model], [], [])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertIn("可行规则 R1 的动作 A1", b38[0].message)
        self.assertIn("null", b38[0].message)

        # 桩 values 非列表 -> 视为无字符串取值，值不在 "-" 内报 B38，不抛异常
        model = table_model(
            model_id="TM-8",
            condition_stubs=[cond_stub("C1", "not-list")],
            action_stubs=[action_stub("A1")],
            rules=[rule("R1", {"C1": "a"}, actions={"A1": "Y"})],
        )
        rep = run([model], [], [])
        b38 = issues_with(rep, B38)
        self.assertEqual(len(b38), 1)
        self.assertIn(
            '规则 R1 的条件 C1 取值「a」不在桩取值与 "-" 内',
            b38[0].message,
        )

        # trace_refs 非列表 / element_ids 非列表或含非字符串 / 项非对象：跳过
        models = [
            table_model(
                model_id="TM-9",
                condition_stubs=[cond_stub("C1", ["a"])],
                action_stubs=[action_stub("A1")],
                rules=[rule("R1", {"C1": "a"}, actions={"A1": "Y"})],
            )
        ]
        raw_items = [
            {
                "id": "TCOV-1",
                "technique": "判定表测试",
                "variant": "",
                "infeasible_reason": "",
                "trace_refs": "not-list",
            },
            {
                "id": "TCOV-2",
                "technique": "判定表测试",
                "variant": "",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-9", "element_ids": None}],
            },
            {
                "id": "TCOV-3",
                "technique": "判定表测试",
                "variant": "",
                "infeasible_reason": "",
                "trace_refs": [
                    {"tm_ref": "TM-9", "element_ids": ["R1", 7]}
                ],
            },
            "bad-tcov",
        ]
        rep = run(models, raw_items, [])
        b40 = issues_with(rep, B40)
        self.assertEqual(len(b40), 1)
        self.assertIn("模型 TM-9 缺少可行规则的覆盖项：R1", b40[0].message)
        self.assertEqual(
            rep.coverage_lines, ["TM-9 判定表：T=1，N=0，C=0%"]
        )


if __name__ == "__main__":
    unittest.main()
