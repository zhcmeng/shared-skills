#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.model_tree（B41）的测试。

    python tests/test-case-design/test_checks_model_tree.py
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
from tcd.checks import model_tree  # noqa: E402

B41 = vocab.RULE_TREE_COVERAGE


def node(node_id, children=None):
    """构造分类树节点；children 缺省为空列表（叶节点），原样传入可构造畸形值。"""
    return {
        "id": node_id,
        "label": str(node_id),
        "children": [] if children is None else children,
    }


def tree_model(tree, variant="最小化", model_id="TM-1"):
    """构造分类树模型。"""
    return {
        "id": model_id,
        "model_form": "分类树",
        "strategy": {
            "techniques": ["分类树方法"],
            "note": "",
            "variant": variant,
        },
        "tree": tree,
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
        "technique": "分类树方法",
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
    """直接调 model_tree.run，返回本次 Report。"""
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
    model_tree.run(docs, rep)
    return rep


def issues_with(rep, rule=B41):
    """取指定规则的全部 issue。"""
    return [issue for issue in rep.issues if issue.rule == rule]


class B41StructureTests(unittest.TestCase):
    def test_b41_root_and_top_structure(self):
        # 根 id 不是 ROOT -> B41；不影响覆盖与覆盖率行
        tree = node("ROOTX", [node("分类1", [node("L1")])])
        rep = run([tree_model(tree)])
        b41 = issues_with(rep)
        root_issues = [
            issue for issue in b41 if issue.field == "models[0].tree.id"
        ]
        self.assertEqual(len(root_issues), 1)
        self.assertEqual(root_issues[0].file, loader.FILE_MODEL)
        self.assertEqual(root_issues[0].entry_id, "TM-1")
        self.assertIn("分类树根节点 id 必须为 ROOT", root_issues[0].message)
        self.assertIn("ROOTX", root_issues[0].message)
        # 根 id 报错不影响覆盖与覆盖率行（L1 未覆盖照常报模型级缺少）
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 分类树[最小化]：T=1，N=0，C=0%"],
        )
        self.assertTrue(
            any(
                issue.entry_id == "TM-1"
                and issue.field == "coverage_items"
                and "覆盖项缺少：L1" in issue.message
                for issue in b41
            )
        )

        # ROOT 下无顶层分类 -> B41 且不输出覆盖率行
        rep = run([tree_model(node("ROOT", []))])
        b41 = issues_with(rep)
        self.assertEqual(len(b41), 1)
        self.assertEqual(b41[0].file, loader.FILE_MODEL)
        self.assertEqual(b41[0].entry_id, "TM-1")
        self.assertEqual(b41[0].field, "models[0].tree.children")
        self.assertIn("分类树 ROOT 下至少要有一个顶层分类", b41[0].message)
        self.assertEqual(rep.coverage_lines, [])

        # 非对象节点或 children 非列表：安全跳过覆盖，不抛异常
        bad_trees = [
            "bad",
            None,
            {"id": "ROOT", "children": "bad"},
            {"id": "ROOT", "children": ["node-as-string"]},
            {"id": "ROOT", "children": [{"id": "A", "children": [5]}]},
            {"id": "ROOT", "children": [{"id": 5, "children": []}]},
            {"id": "ROOT", "children": [{"id": "A"}]},
        ]
        for bad_tree in bad_trees:
            rep = run([tree_model(bad_tree)])
            self.assertIsInstance(rep, report.Report)
            self.assertEqual(rep.issues, [])
            self.assertEqual(rep.coverage_lines, [])


class B41MinimalTests(unittest.TestCase):
    def test_b41_minimal_leaf_bijection(self):
        model = tree_model(
            node(
                "ROOT",
                [node("分类1", [node("L1")]), node("分类2", [node("L2")])],
            )
        )

        # 叶 L1/L2 与 TCOV 双射 -> 0 错
        pairs = [tcov("TCOV-1", ["L1"]), tcov("TCOV-2", ["L2"])]
        rep = run([model], *split(pairs))
        self.assertEqual(issues_with(rep), [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 分类树[最小化]：T=2，N=2，C=100%"],
        )

        # 内部节点作 element_ids -> B41 TCOV 级「不是叶节点」，不入模型级多余
        pairs = [tcov("TCOV-1", ["分类1"]), tcov("TCOV-2", ["L2"])]
        rep = run([model], *split(pairs))
        b41 = issues_with(rep)
        tcov_level = [issue for issue in b41 if issue.entry_id == "TCOV-1"]
        self.assertEqual(len(tcov_level), 1)
        self.assertEqual(tcov_level[0].file, loader.FILE_CASE)
        self.assertEqual(
            tcov_level[0].field, "coverage_items[0].trace_refs"
        )
        self.assertIn("不是叶节点", tcov_level[0].message)
        self.assertIn("最小化档", tcov_level[0].message)
        model_level = [issue for issue in b41 if issue.entry_id == "TM-1"]
        self.assertEqual(len(model_level), 1)
        self.assertEqual(model_level[0].file, loader.FILE_CASE)
        self.assertEqual(model_level[0].field, "coverage_items")
        self.assertIn("覆盖项缺少：L1", model_level[0].message)
        self.assertFalse(any("期望集合外" in i.message for i in b41))

        # 未知元素同样报 TCOV 级「不是叶节点」，不列入模型级多余
        pairs = [tcov("TCOV-1", ["L9"]), tcov("TCOV-2", ["L2"])]
        rep = run([model], *split(pairs))
        b41 = issues_with(rep)
        tcov_level = [issue for issue in b41 if issue.entry_id == "TCOV-1"]
        self.assertEqual(len(tcov_level), 1)
        self.assertIn("不是叶节点", tcov_level[0].message)
        self.assertFalse(any("期望集合外" in i.message for i in b41))

        # element_ids 长度不为 1 -> B41 TCOV 级
        pairs = [tcov("TCOV-1", ["L1", "L2"]), tcov("TCOV-2", ["L2"])]
        rep = run([model], *split(pairs))
        tcov_level = [
            issue for issue in issues_with(rep) if issue.entry_id == "TCOV-1"
        ]
        self.assertEqual(len(tcov_level), 1)
        self.assertEqual(tcov_level[0].file, loader.FILE_CASE)
        self.assertEqual(tcov_level[0].field, "coverage_items[0].trace_refs")
        self.assertIn("element_ids 长度必须为 1", tcov_level[0].message)
        self.assertIn("最小化档", tcov_level[0].message)

        # 重复叶 + 缺叶 -> 模型级重复/缺少
        pairs = [tcov("TCOV-1", ["L1"]), tcov("TCOV-2", ["L1"])]
        rep = run([model], *split(pairs))
        messages = [issue.message for issue in issues_with(rep)]
        self.assertTrue(
            any(
                "覆盖项重复" in message
                and "L1" in message
                and "TCOV-1" in message
                and "TCOV-2" in message
                for message in messages
            )
        )
        self.assertTrue(
            any("覆盖项缺少：L2" in message for message in messages)
        )
        for issue in issues_with(rep):
            self.assertEqual(issue.file, loader.FILE_CASE)
            self.assertEqual(issue.entry_id, "TM-1")
            self.assertEqual(issue.field, "coverage_items")

        # 不可行 TCOV 占位：T 扣除不可行行数，覆盖键仍算已覆盖
        pairs = [
            tcov("TCOV-1", ["L1"]),
            tcov(
                "TCOV-2",
                ["L2"],
                infeasible_reason="约束冲突",
                map_tc_refs=(),
            ),
        ]
        rep = run([model], *split(pairs))
        self.assertEqual(issues_with(rep), [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 分类树[最小化]：T=1，N=1，C=100%"],
        )


class B41MaximalTests(unittest.TestCase):
    def setUp(self):
        self.model = tree_model(
            node(
                "ROOT",
                [node("A", [node("A1"), node("A2")]), node("B", [node("B1")])],
            ),
            variant="最大化",
        )

    def test_b41_maximal_cartesian_product(self):
        # E = {frozenset(A1,B1), frozenset(A2,B1)}
        pairs = [tcov("TCOV-1", ["A1", "B1"]), tcov("TCOV-2", ["A2", "B1"])]
        rep = run([self.model], *split(pairs))
        self.assertEqual(rep.issues, [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 分类树[最大化]：T=2，N=2，C=100%"],
        )

        # 重复键 + 漏一个笛卡尔积键 -> 模型级重复/缺少
        pairs = [tcov("TCOV-1", ["A1", "B1"]), tcov("TCOV-2", ["A1", "B1"])]
        rep = run([self.model], *split(pairs))
        messages = [issue.message for issue in issues_with(rep)]
        self.assertTrue(
            any(
                "覆盖项重复" in message
                and "A1" in message
                and "B1" in message
                and "TCOV-1" in message
                and "TCOV-2" in message
                for message in messages
            )
        )
        self.assertTrue(
            any(
                "覆盖项缺少" in message
                and "A2" in message
                and "B1" in message
                for message in messages
            )
        )
        for issue in issues_with(rep):
            self.assertEqual(issue.file, loader.FILE_CASE)
            self.assertEqual(issue.entry_id, "TM-1")
            self.assertEqual(issue.field, "coverage_items")

        # 同一顶层分类含 2 个叶 -> B41 TCOV 级
        pairs = [
            tcov("TCOV-1", ["A1", "A2", "B1"]),
            tcov("TCOV-2", ["A2", "B1"]),
        ]
        rep = run([self.model], *split(pairs))
        tcov_level = [
            issue for issue in issues_with(rep) if issue.entry_id == "TCOV-1"
        ]
        self.assertEqual(len(tcov_level), 1)
        self.assertEqual(tcov_level[0].file, loader.FILE_CASE)
        self.assertEqual(tcov_level[0].field, "coverage_items[0].trace_refs")
        self.assertIn(
            "最大化档的每个顶层分类必须恰含 1 个叶节点", tcov_level[0].message
        )
        self.assertIn("实际分类 A 出现 2 个", tcov_level[0].message)

        # 叶都至少出现一次，但键不是合法笛卡尔积组合 -> 不能放过
        pairs = [tcov("TCOV-1", ["A1", "A2"]), tcov("TCOV-2", ["B1"])]
        rep = run([self.model], *split(pairs))
        messages = [issue.message for issue in issues_with(rep)]
        self.assertTrue(
            any(
                "最大化档的每个顶层分类必须恰含 1 个叶节点" in message
                for message in messages
            )
        )
        self.assertTrue(
            any("覆盖项缺少" in message for message in messages)
        )

        # 内部节点出现在 element_ids -> B41 TCOV 级
        pairs = [
            tcov("TCOV-1", ["A", "B1"]),
            tcov("TCOV-2", ["A1", "B1"]),
        ]
        rep = run([self.model], *split(pairs))
        tcov_level = [
            issue for issue in issues_with(rep) if issue.entry_id == "TCOV-1"
        ]
        self.assertEqual(len(tcov_level), 1)
        self.assertIn("不是叶节点", tcov_level[0].message)
        self.assertIn("最大化档", tcov_level[0].message)

        # 顶层分类本身可以是叶节点：K_A={A}, K_B={B}
        leaf_top_model = tree_model(
            node("ROOT", [node("A"), node("B")]), variant="最大化"
        )
        pairs = [tcov("TCOV-1", ["A", "B"])]
        rep = run([leaf_top_model], *split(pairs))
        self.assertEqual(rep.issues, [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 分类树[最大化]：T=1，N=1，C=100%"],
        )


class MalformedInputTests(unittest.TestCase):
    def test_tree_malformed_inputs_skip_safely(self):
        models = [
            tree_model("not-object", model_id="TM-1"),
            tree_model(node("ROOT", "not-list"), model_id="TM-2"),
            tree_model(node("ROOT", ["node-as-string"]), model_id="TM-3"),
            tree_model(
                node("ROOT", [node("A", ["bad-child"])]), model_id="TM-4"
            ),
            tree_model({"id": 5, "children": []}, model_id="TM-5"),
            tree_model({"id": "ROOT", "children": [{"id": "A"}]}, model_id="TM-6"),
            tree_model(node("ROOT", [node("L1")]), variant="非法档位", model_id="TM-7"),
        ]
        items = [
            "not-object",
            {"id": "TCOV-1", "infeasible_reason": "", "trace_refs": "bad"},
            {
                "id": "TCOV-2",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-7", "element_ids": None}],
            },
            {
                "id": "TCOV-3",
                "infeasible_reason": "",
                "trace_refs": [
                    {"tm_ref": "TM-7", "element_ids": ["L1", 5]}
                ],
            },
            {
                "id": "TCOV-4",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-8", "element_ids": ["L1"]}],
            },
            {
                "id": "TCOV-5",
                "infeasible_reason": "",
                "trace_refs": [5],
            },
        ]
        rep = run(models, items, [])
        self.assertIsInstance(rep, report.Report)
        self.assertEqual(rep.coverage_lines, [])

        # 合法的最大化工与畸形元素列表并存时，不抛异常
        model = tree_model(
            node("ROOT", [node("A"), node("B")]), variant="最大化", model_id="TM-9"
        )
        bad_items = [
            {
                "id": "TCOV-1",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-9", "element_ids": ["A", 5]}],
            },
            {
                "id": "TCOV-2",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-9"}],
            },
        ]
        rep = run([model], bad_items, [])
        self.assertIsInstance(rep, report.Report)
        self.assertEqual(
            rep.coverage_lines,
            ["TM-9 分类树[最大化]：T=1，N=0，C=0%"],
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
        model_tree.run(docs_bad, rep_bad)
        self.assertEqual(rep_bad.issues, [])
        self.assertEqual(rep_bad.coverage_lines, [])


if __name__ == "__main__":
    unittest.main()
