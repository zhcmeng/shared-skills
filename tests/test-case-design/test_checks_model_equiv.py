#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.model_equiv（B42）的测试。

    python tests/test-case-design/test_checks_model_equiv.py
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
from tcd.checks import model_equiv  # noqa: E402

B42 = vocab.RULE_EQUIV_COVERAGE


def equiv_class(cid, condition="x > 0"):
    """构造一个等价类。"""
    return {
        "id": cid,
        "name": cid,
        "stage": "输入处理",
        "group": "g",
        "kind": "有效",
        "condition": condition,
    }


def equiv_model(classes, model_id="TM-1"):
    """构造等价类模型。"""
    return {
        "id": model_id,
        "model_form": "等价类",
        "strategy": {"techniques": ["等价类划分"], "note": "", "variant": ""},
        "classes": classes,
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
        "technique": "等价类划分",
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
    """直接调 model_equiv.run，返回本次 Report。"""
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
    model_equiv.run(docs, rep)
    return rep


def issues_with(rep, rule=B42):
    """取指定规则的全部 issue。"""
    return [issue for issue in rep.issues if issue.rule == rule]


class B42EquivTests(unittest.TestCase):
    def test_b42_single_model_single_class_bijection(self):
        model = equiv_model([equiv_class("C1"), equiv_class("C2")])

        # classes C1/C2 与 TCOV 双射 -> 通过
        pairs = [tcov("TCOV-1", ["C1"]), tcov("TCOV-2", ["C2"])]
        rep = run([model], *split(pairs))
        self.assertEqual(rep.issues, [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 等价类：T=2，N=2，C=100%"],
        )

        # 同一 TCOV 的 trace_refs 指向两个等价类模型 -> B42，且只报一次
        model2 = equiv_model([equiv_class("D1")], model_id="TM-2")
        shared = tcov(
            "TCOV-1",
            [],
            trace_refs=[
                {"tm_ref": "TM-1", "element_ids": ["C1"]},
                {"tm_ref": "TM-2", "element_ids": ["D1"]},
            ],
        )
        rep = run([model, model2], [shared[0]], [shared[1]])
        shape = [
            issue for issue in issues_with(rep) if issue.entry_id == "TCOV-1"
        ]
        self.assertEqual(len(shape), 1)
        self.assertEqual(shape[0].file, loader.FILE_CASE)
        self.assertEqual(shape[0].field, "coverage_items[0].trace_refs")
        self.assertIn(
            "等价类 TCOV 的 trace_refs 必须恰指 1 个模型", shape[0].message
        )

        # element_ids 长度不为 1 -> B42 TCOV 级
        pairs = [tcov("TCOV-1", ["C1", "C2"]), tcov("TCOV-2", ["C2"])]
        rep = run([model], *split(pairs))
        tcov_level = [
            issue for issue in issues_with(rep) if issue.entry_id == "TCOV-1"
        ]
        self.assertEqual(len(tcov_level), 1)
        self.assertEqual(tcov_level[0].file, loader.FILE_CASE)
        self.assertEqual(tcov_level[0].field, "coverage_items[0].trace_refs")
        self.assertIn(
            "指向等价类模型 TM-1 的 element_ids 长度必须为 1",
            tcov_level[0].message,
        )
        self.assertIn("classes[].id", tcov_level[0].message)

        # 重复类键 + 缺类键 -> 模型级重复/缺少
        pairs = [tcov("TCOV-1", ["C1"]), tcov("TCOV-2", ["C1"])]
        rep = run([model], *split(pairs))
        messages = [issue.message for issue in issues_with(rep)]
        self.assertTrue(
            any(
                "覆盖项重复" in message
                and "C1" in message
                and "TCOV-1" in message
                and "TCOV-2" in message
                for message in messages
            )
        )
        self.assertTrue(
            any("覆盖项缺少：C2" in message for message in messages)
        )
        for issue in issues_with(rep):
            self.assertEqual(issue.file, loader.FILE_CASE)
            self.assertEqual(issue.entry_id, "TM-1")
            self.assertEqual(issue.field, "coverage_items")

        # 不在 E 的类键 -> 模型级多余（TCOV 级不报）
        pairs = [
            tcov("TCOV-1", ["C1"]),
            tcov("TCOV-2", ["C2"]),
            tcov("TCOV-3", ["C9"]),
        ]
        rep = run([model], *split(pairs))
        messages = [issue.message for issue in issues_with(rep)]
        self.assertTrue(
            any(
                "出现期望集合外的覆盖项" in message
                and "C9" in message
                and "TCOV-3" in message
                for message in messages
            )
        )
        self.assertFalse(
            any(issue.entry_id == "TCOV-3" for issue in issues_with(rep))
        )

        # C2 不可行 TCOV 占位 -> T=|classes|-不可行=1，可行 C1 通过
        pairs = [
            tcov("TCOV-1", ["C1"]),
            tcov(
                "TCOV-2",
                ["C2"],
                infeasible_reason="条件恒假",
                map_tc_refs=(),
            ),
        ]
        rep = run([model], *split(pairs))
        self.assertEqual(issues_with(rep), [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 等价类：T=1，N=1，C=100%"],
        )

        # 两个类条件重叠不报互斥错
        overlap = [
            equiv_class("C1", "x >= 0"),
            equiv_class("C2", "x > 0"),
        ]
        pairs = [tcov("TCOV-1", ["C1"]), tcov("TCOV-2", ["C2"])]
        rep = run([equiv_model(overlap)], *split(pairs))
        self.assertEqual(rep.issues, [])

        # 部分覆盖：一条可行 TCOV 未挂 TC -> N=1, T=2, C=50%
        pairs = [
            tcov("TCOV-1", ["C1"], map_tc_refs=("TC-1",)),
            tcov("TCOV-2", ["C2"], map_tc_refs=()),
        ]
        rep = run([model], *split(pairs))
        self.assertEqual(issues_with(rep), [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 等价类：T=2，N=1，C=50%"],
        )


class MalformedInputTests(unittest.TestCase):
    def test_equiv_malformed_inputs_skip_safely(self):
        models = [
            equiv_model("not-list", model_id="TM-1"),
            equiv_model([{"id": 5}], model_id="TM-2"),
            equiv_model(["bad"], model_id="TM-3"),
            equiv_model(
                [equiv_class("C1"), {"name": "no-id"}], model_id="TM-4"
            ),
            equiv_model([equiv_class("C1")], model_id="TM-5"),
        ]
        items = [
            "not-object",
            {"id": "TCOV-1", "infeasible_reason": "", "trace_refs": "bad"},
            {
                "id": "TCOV-2",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-5", "element_ids": None}],
            },
            {
                "id": "TCOV-3",
                "infeasible_reason": "",
                "trace_refs": [
                    {"tm_ref": "TM-5", "element_ids": ["C1", 5]}
                ],
            },
            {
                "id": "TCOV-4",
                "infeasible_reason": "",
                "trace_refs": [
                    {"tm_ref": "TM-5", "element_ids": ["C1"]},
                    "bad-ref",
                ],
            },
            {
                "id": "TCOV-5",
                "infeasible_reason": "",
                "trace_refs": [5],
            },
        ]
        rep = run(models, items, [])
        self.assertIsInstance(rep, report.Report)
        # 只有 TM-5 的 classes 可构造，畸形元素列表被跳过，覆盖率行照常输出
        self.assertEqual(
            rep.coverage_lines,
            ["TM-5 等价类：T=1，N=0，C=0%"],
        )

        # coverage_map 非列表不影响覆盖率行
        rep = run(
            [equiv_model([equiv_class("C1")], model_id="TM-5")],
            [tcov("TCOV-1", ["C1"])[0]],
            "bad-map",
        )
        self.assertIsInstance(rep, report.Report)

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
        model_equiv.run(docs_bad, rep_bad)
        self.assertEqual(rep_bad.issues, [])
        self.assertEqual(rep_bad.coverage_lines, [])


if __name__ == "__main__":
    unittest.main()
