#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.model_scenario（B43–B44）的测试。

    python tests/test-case-design/test_checks_model_scenario.py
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
from tcd.checks import model_scenario  # noqa: E402

B43 = vocab.RULE_SCENARIO_REFS
B44 = vocab.RULE_SCENARIO_COVERAGE


def scenario_model(actors=None, steps=None, scenarios=None, model_id="TM-1"):
    """构造场景模型；未提供时给一组最小合法结构。"""
    if actors is None:
        actors = [{"id": "ACT-1", "name": "用户"}]
    if steps is None:
        steps = [{"id": "S1", "actor": "ACT-1", "action": "点击"}]
    if scenarios is None:
        scenarios = [
            {
                "id": "SC1",
                "kind": "正常",
                "title": "正常路径",
                "step_ids": ["S1"],
            }
        ]
    return {
        "id": model_id,
        "model_form": "场景",
        "strategy": {"techniques": ["场景法"], "note": "", "variant": ""},
        "actors": actors,
        "steps": steps,
        "scenarios": scenarios,
    }


def tcov(
    tcov_id,
    elements,
    infeasible_reason="",
    map_tc_refs=("TC-1",),
    tm_ref="TM-1",
    trace_refs=None,
):
    """返回 (coverage_items 项, coverage_map 行) 二元组。"""
    if trace_refs is None:
        trace_refs = [
            {
                "tm_ref": tm_ref,
                "element_ids": (
                    list(elements)
                    if isinstance(elements, (list, tuple))
                    else elements
                ),
            }
        ]
    item = {
        "id": tcov_id,
        "technique": "场景法",
        "variant": "",
        "infeasible_reason": infeasible_reason,
        "trace_refs": trace_refs,
    }
    map_row = {"tcov": tcov_id, "tc_refs": list(map_tc_refs)}
    return item, map_row


def split(pairs):
    """把多个 tcov(...) 二元组拆成 (coverage_items 列表, coverage_map 列表)。"""
    return [pair[0] for pair in pairs], [pair[1] for pair in pairs]


def run(models, tcovs=(), maps=()):
    """直接调 model_scenario.run，返回本次 Report。"""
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
    model_scenario.run(docs, rep)
    return rep


def issues_with(rep, rule=B43):
    """取指定规则的全部 issue。"""
    return [issue for issue in rep.issues if issue.rule == rule]


class B43ScenarioRefTests(unittest.TestCase):
    def test_b43_step_and_actor_refs(self):
        # 空 step_ids 合法；steps/actors 不被 TCOV 引用不报
        model = scenario_model(
            scenarios=[
                {
                    "id": "SC1",
                    "kind": "正常",
                    "title": "t",
                    "step_ids": ["S1"],
                },
                {"id": "SC2", "kind": "异常", "title": "t", "step_ids": []},
            ]
        )
        pairs = [tcov("TCOV-1", ["SC1"]), tcov("TCOV-2", ["SC2"])]
        rep = run([model], *split(pairs))
        self.assertEqual(rep.issues, [])

        # steps[].actor 不在 actors[].id -> B43
        model = scenario_model(
            actors=[{"id": "ACT-1", "name": "用户"}],
            steps=[{"id": "S1", "actor": "ACT-9", "action": "点击"}],
            scenarios=[
                {
                    "id": "SC1",
                    "kind": "正常",
                    "title": "t",
                    "step_ids": ["S1"],
                }
            ],
        )
        rep = run([model], *split([tcov("TCOV-1", ["SC1"])]))
        hits = issues_with(rep)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_MODEL)
        self.assertEqual(hits[0].entry_id, "TM-1")
        self.assertEqual(hits[0].field, "models[0].steps[0].actor")
        self.assertIn("steps[0].actor「ACT-9」不在 actors[].id 内", hits[0].message)

        # scenarios[].step_ids 含不存在步骤 -> B43
        model = scenario_model(
            scenarios=[
                {
                    "id": "SC1",
                    "kind": "正常",
                    "title": "t",
                    "step_ids": ["S1", "S9"],
                }
            ]
        )
        rep = run([model], *split([tcov("TCOV-1", ["SC1"])]))
        hits = issues_with(rep)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].file, loader.FILE_MODEL)
        self.assertEqual(hits[0].entry_id, "TM-1")
        self.assertEqual(hits[0].field, "models[0].scenarios[0].step_ids")
        self.assertIn(
            "scenarios[0].step_ids 引用的步骤「S9」不在 steps[].id 内",
            hits[0].message,
        )

        # 两处问题同时出现，分别报
        model = scenario_model(
            actors=[{"id": "ACT-1", "name": "用户"}],
            steps=[{"id": "S1", "actor": "ACT-9", "action": "点击"}],
            scenarios=[
                {
                    "id": "SC1",
                    "kind": "正常",
                    "title": "t",
                    "step_ids": ["S9"],
                }
            ],
        )
        rep = run([model], *split([tcov("TCOV-1", ["SC1"])]))
        fields = sorted(issue.field for issue in issues_with(rep))
        self.assertEqual(
            fields,
            ["models[0].scenarios[0].step_ids", "models[0].steps[0].actor"],
        )


class B44ScenarioCoverageTests(unittest.TestCase):
    def test_b44_scenario_bijection_and_t(self):
        model = scenario_model(
            scenarios=[
                {
                    "id": "SC1",
                    "kind": "正常",
                    "title": "t",
                    "step_ids": ["S1"],
                },
                {"id": "SC2", "kind": "异常", "title": "t", "step_ids": []},
            ]
        )

        # 两条 TCOV 分别覆盖 SC1/SC2 -> 通过
        pairs = [tcov("TCOV-1", ["SC1"]), tcov("TCOV-2", ["SC2"])]
        rep = run([model], *split(pairs))
        self.assertEqual(rep.issues, [])
        self.assertEqual(
            rep.coverage_lines, ["TM-1 场景：T=2，N=2，C=100%"]
        )

        # element_ids 长度 != 1 -> B44 TCOV 级
        pairs = [
            tcov("TCOV-1", ["SC1", "SC2"]),
            tcov("TCOV-2", ["SC2"]),
        ]
        rep = run([model], *split(pairs))
        tcov_level = [
            issue for issue in issues_with(rep, B44) if issue.entry_id == "TCOV-1"
        ]
        self.assertEqual(len(tcov_level), 1)
        self.assertEqual(tcov_level[0].file, loader.FILE_CASE)
        self.assertEqual(
            tcov_level[0].field, "coverage_items[0].trace_refs"
        )
        self.assertIn(
            "指向场景模型 TM-1 的 element_ids 长度必须为 1", tcov_level[0].message
        )
        self.assertIn("scenarios[].id", tcov_level[0].message)

        # SC2 不可行占位 -> T=2-1=1
        pairs = [
            tcov("TCOV-1", ["SC1"]),
            tcov(
                "TCOV-2",
                ["SC2"],
                infeasible_reason="条件恒假",
                map_tc_refs=(),
            ),
        ]
        rep = run([model], *split(pairs))
        self.assertEqual(issues_with(rep, B44), [])
        self.assertEqual(
            rep.coverage_lines, ["TM-1 场景：T=1，N=1，C=100%"]
        )

        # 重复键 + 缺少键 -> 模型级
        pairs = [tcov("TCOV-1", ["SC1"]), tcov("TCOV-2", ["SC1"])]
        rep = run([model], *split(pairs))
        messages = [issue.message for issue in issues_with(rep, B44)]
        self.assertTrue(
            any(
                "覆盖项重复" in message
                and "SC1" in message
                and "TCOV-1" in message
                and "TCOV-2" in message
                for message in messages
            )
        )
        self.assertTrue(any("覆盖项缺少：SC2" in message for message in messages))
        for issue in issues_with(rep, B44):
            self.assertEqual(issue.file, loader.FILE_CASE)
            self.assertEqual(issue.entry_id, "TM-1")
            self.assertEqual(issue.field, "coverage_items")

        # 只覆盖 SC1 -> 缺少 SC2
        rep = run([model], *split([tcov("TCOV-1", ["SC1"])]))
        messages = [issue.message for issue in issues_with(rep, B44)]
        self.assertTrue(any("覆盖项缺少：SC2" in message for message in messages))

        # 不在 E 的场景键 -> 模型级多余（TCOV 级不报）
        pairs = [
            tcov("TCOV-1", ["SC1"]),
            tcov("TCOV-2", ["SC2"]),
            tcov("TCOV-3", ["SC9"]),
        ]
        rep = run([model], *split(pairs))
        messages = [issue.message for issue in issues_with(rep, B44)]
        self.assertTrue(
            any(
                "出现期望集合外的覆盖项" in message
                and "SC9" in message
                and "TCOV-3" in message
                for message in messages
            )
        )
        self.assertFalse(
            any(
                issue.entry_id == "TCOV-3" and issue.rule == B44
                for issue in rep.issues
            )
        )

    def test_b44_malformed_element_ids_not_counted(self):
        # element_ids 含非字符串、全非字符串或非列表：跳过该 TCOV 的键比较（B32/B4 负责形态），
        # 不报长度错误，也不计作已覆盖
        model = scenario_model(
            scenarios=[
                {
                    "id": "SC1",
                    "kind": "正常",
                    "title": "t",
                    "step_ids": ["S1"],
                },
                {"id": "SC2", "kind": "异常", "title": "t", "step_ids": []},
            ]
        )
        items = [
            tcov("TCOV-1", ["SC1"])[0],
            tcov(
                "TCOV-2",
                None,
                trace_refs=[{"tm_ref": "TM-1", "element_ids": ["SC1", 5]}],
            )[0],
            tcov(
                "TCOV-3",
                None,
                trace_refs=[{"tm_ref": "TM-1", "element_ids": [5]}],
            )[0],
            tcov(
                "TCOV-4",
                None,
                trace_refs=[{"tm_ref": "TM-1", "element_ids": "bad"}],
            )[0],
            tcov(
                "TCOV-5",
                None,
                trace_refs=[{"tm_ref": "TM-1", "element_ids": None}],
            )[0],
        ]
        maps = [
            {"tcov": f"TCOV-{i}", "tc_refs": ["TC-1"]} for i in range(1, 6)
        ]
        rep = run([model], items, maps)
        b44 = issues_with(rep, B44)
        self.assertEqual(len(b44), 1)
        self.assertEqual(b44[0].file, loader.FILE_CASE)
        self.assertEqual(b44[0].entry_id, "TM-1")
        self.assertEqual(b44[0].field, "coverage_items")
        self.assertIn("覆盖项缺少：SC2", b44[0].message)
        self.assertNotIn("覆盖项重复", b44[0].message)
        self.assertNotIn("TCOV-2", b44[0].message)
        self.assertNotIn("TCOV-3", b44[0].message)
        # N 口径按 TCOV 行计（5 条可行且 tc_refs 非空），与畸形元素的键比较无关
        self.assertEqual(
            rep.coverage_lines, ["TM-1 场景：T=2，N=5，C=250%"]
        )


class MalformedInputTests(unittest.TestCase):
    def test_scenario_malformed_inputs_skip_safely(self):
        models = [
            scenario_model(
                actors="bad",
                steps=["bad"],
                scenarios=["bad"],
                model_id="TM-1",
            ),
            scenario_model(
                actors=[{"id": "ACT-1"}, "bad"],
                steps=[
                    {"id": "S1", "actor": 5},
                    "bad",
                    {"actor": "ACT-1"},
                ],
                scenarios=[
                    {"id": "SC1", "step_ids": "bad"},
                    {"id": 5, "step_ids": [5, "S1"]},
                ],
                model_id="TM-2",
            ),
            scenario_model(
                actors=[{"id": 5}],
                steps=[{"id": 5, "actor": "ACT-1"}],
                scenarios=[{"id": "SC1", "step_ids": ["S1"]}],
                model_id="TM-3",
            ),
        ]
        items = [
            "not-object",
            {"id": "TCOV-1", "infeasible_reason": "", "trace_refs": "bad"},
            {
                "id": "TCOV-2",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-3", "element_ids": None}],
            },
            {
                "id": "TCOV-3",
                "infeasible_reason": "",
                "trace_refs": [
                    {"tm_ref": "TM-3", "element_ids": ["SC1", 5]}
                ],
            },
            {
                "id": "TCOV-4",
                "infeasible_reason": "",
                "trace_refs": [5],
            },
        ]
        rep = run(models, items, [])
        self.assertIsInstance(rep, report.Report)
        # TM-1/TM-2 的 scenarios 不可构造，只有 TM-3 输出覆盖率行
        self.assertEqual(
            rep.coverage_lines, ["TM-3 场景：T=1，N=0，C=0%"]
        )

        # models / coverage_items 非列表时整体跳过
        docs_bad = loader.Docs(
            Path("."),
            {
                loader.FILE_MODEL: {"models": "bad"},
                loader.FILE_CASE: {"coverage_items": "bad"},
            },
            {},
            [],
        )
        rep_bad = report.Report()
        model_scenario.run(docs_bad, rep_bad)
        self.assertEqual(rep_bad.issues, [])
        self.assertEqual(rep_bad.coverage_lines, [])


if __name__ == "__main__":
    unittest.main()
