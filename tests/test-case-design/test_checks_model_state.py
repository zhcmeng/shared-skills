#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.model_state（B35–B37）的测试。

    python tests/test-case-design/test_checks_model_state.py
"""

import sys
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = (
    HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
)
sys.path.insert(0, str(SCRIPTS))
from tcd import loader, report, vocab  # noqa: E402
from tcd.checks import model_state  # noqa: E402

B35 = vocab.RULE_STATE_STRUCTURE
B36 = vocab.RULE_STATE_COVERAGE
B37 = vocab.RULE_STATE_NSWITCH


def state_model(
    variant, states=None, events=None, transitions=None, model_id="TM-1"
):
    """构造状态转移模型；states/events/transitions 可按需覆盖。"""
    return {
        "id": model_id,
        "model_form": "状态转移",
        "strategy": {
            "techniques": ["状态转移测试"],
            "note": "",
            "variant": variant,
        },
        "states": ["A"] if states is None else states,
        "events": ["e"] if events is None else events,
        "transitions": [] if transitions is None else transitions,
    }


def transition(tid, src, event, dst, valid=True):
    """构造一条 7 键转换记录。"""
    return {
        "id": tid,
        "from": src,
        "event": event,
        "guard": "",
        "to": dst,
        "action": "-",
        "valid": valid,
    }


def tcov(
    tcov_id,
    elements,
    variant="",
    infeasible_reason="",
    map_tc_refs=("TC-1",),
    tm_ref="TM-1",
):
    """返回 (coverage_items 项, coverage_map 行) 二元组。"""
    item = {
        "id": tcov_id,
        "technique": "状态转移测试",
        "variant": variant,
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
    """直接调 model_state.run，返回本次 Report。"""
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
    model_state.run(docs, rep)
    return rep


def issues_with(rep, rule):
    """取指定规则的全部 issue。"""
    return [issue for issue in rep.issues if issue.rule == rule]


class B35StructureTests(unittest.TestCase):
    def test_b35_membership_and_grid(self):
        # from/to 不在 states、event 不在 events：各自报对应字段
        model = state_model(
            "全转移",
            states=["A", "B"],
            events=["e1", "e2"],
            transitions=[
                transition("T1", "A", "e1", "B"),
                transition("T2", "C", "e3", "A"),
                transition("T3", "A", "e1", "D"),
                transition("T4", "B", "e2", "A", valid=False),
            ],
        )
        rep = run([model], [], [])
        b35 = issues_with(rep, B35)
        self.assertEqual(len(b35), 4)
        by_field = {issue.field: issue for issue in b35}
        self.assertEqual(
            set(by_field),
            {
                "models[0].transitions[1].from",
                "models[0].transitions[1].event",
                "models[0].transitions[2].to",
                "models[0].transitions",
            },
        )
        from_issue = by_field["models[0].transitions[1].from"]
        self.assertEqual(from_issue.file, loader.FILE_MODEL)
        self.assertEqual(from_issue.entry_id, "TM-1")
        self.assertIn("from「C」不在 states 内", from_issue.message)
        self.assertIn(
            "to「D」不在 states 内",
            by_field["models[0].transitions[2].to"].message,
        )
        self.assertIn(
            "event「e3」不在 events 内",
            by_field["models[0].transitions[1].event"].message,
        )
        # valid:false 的 T4 仍补齐 B×e2；缺失按 states 声明顺序、events 声明顺序
        grid_message = by_field["models[0].transitions"].message
        self.assertIn("(states × events) 格子不完备，缺少：", grid_message)
        self.assertIn("A×e2、B×e1", grid_message)
        self.assertNotIn("B×e2", grid_message)

        # 同格多条 guard 合法；valid:false 仍参与格子完备
        model = state_model(
            "全转移",
            states=["A", "B"],
            events=["e1", "e2"],
            transitions=[
                transition("T1", "A", "e1", "B"),
                transition("T2", "A", "e1", "B"),
                transition("T3", "B", "e1", "A"),
                transition("T5", "A", "e2", "B", valid=False),
                transition("T4", "B", "e2", "A", valid=False),
            ],
        )
        rep = run([model], [], [])
        self.assertEqual(issues_with(rep, B35), [])

        # 只有 A×e1：一条 B35 列出全部缺失对（states 顺序在前、events 顺序在后）
        model = state_model(
            "全转移",
            states=["A", "B"],
            events=["e1", "e2"],
            transitions=[transition("T1", "A", "e1", "B")],
        )
        rep = run([model], [], [])
        b35 = issues_with(rep, B35)
        self.assertEqual(len(b35), 1)
        self.assertEqual(b35[0].file, loader.FILE_MODEL)
        self.assertEqual(b35[0].entry_id, "TM-1")
        self.assertEqual(b35[0].field, "models[0].transitions")
        self.assertIn(
            "(states × events) 格子不完备，缺少：A×e2、B×e1、B×e2",
            b35[0].message,
        )

    def test_b35_grid_ignores_non_object_transitions(self):
        # 非对象 transition 项由 B4 报；格子仍按对象项计算，不因混合项整体跳过
        model = state_model(
            "全转移",
            states=["A", "B"],
            events=["e1", "e2"],
            transitions=["bad", transition("T1", "A", "e1", "B")],
        )
        rep = run([model], [], [])
        b35 = issues_with(rep, B35)
        self.assertEqual(len(b35), 1)
        self.assertEqual(b35[0].field, "models[0].transitions")
        self.assertIn(
            "(states × events) 格子不完备，缺少：A×e2、B×e1、B×e2",
            b35[0].message,
        )

        # 对象项补齐全部格子时，混合一个非对象项也不报 B35
        model = state_model(
            "全转移",
            states=["A", "B"],
            events=["e1", "e2"],
            transitions=[
                "bad",
                transition("T1", "A", "e1", "B"),
                transition("T2", "A", "e2", "B"),
                transition("T3", "B", "e1", "A"),
                transition("T4", "B", "e2", "A"),
            ],
        )
        rep = run([model], [], [])
        self.assertEqual(issues_with(rep, B35), [])


class B36CoverageTests(unittest.TestCase):
    def test_b36_all_state_zero_full(self):
        # 全状态：states 双射；transitions 不被全状态要求引用
        model = state_model(
            "全状态",
            states=["A", "B"],
            events=["e1"],
            transitions=[
                transition("T1", "A", "e1", "B"),
                transition("T2", "B", "e1", "A", valid=False),
            ],
        )
        items, maps = split(
            [
                tcov("TCOV-1", ["A"], variant="全状态"),
                tcov("TCOV-2", ["B"], variant="全状态"),
            ]
        )
        rep = run([model], items, maps)
        self.assertEqual(rep.issues, [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 状态转移[全状态]：T=2，N=2，C=100%"],
        )
        # 全状态 element_ids 长度不为 1：TCOV 级 B36，消息写单个状态名
        items, maps = split([tcov("TCOV-1", ["A", "B"], variant="全状态")])
        rep = run([model], items, maps)
        length_issues = [
            issue
            for issue in issues_with(rep, B36)
            if "长度必须为 1" in issue.message
        ]
        self.assertEqual(len(length_issues), 1)
        self.assertEqual(length_issues[0].file, loader.FILE_CASE)
        self.assertEqual(length_issues[0].entry_id, "TCOV-1")
        self.assertEqual(length_issues[0].field, "coverage_items[0].trace_refs")
        self.assertIn(
            "element_ids 长度必须为 1（写单个状态名）",
            length_issues[0].message,
        )

        # 0-switch：E 只含 valid:true 的转换
        model = state_model(
            "0-switch",
            states=["A", "B"],
            events=["e1"],
            transitions=[
                transition("T1", "A", "e1", "B", valid=True),
                transition("T2", "B", "e1", "A", valid=False),
            ],
        )
        items, maps = split([tcov("TCOV-1", ["T1"], variant="0-switch")])
        rep = run([model], items, maps)
        self.assertEqual(rep.issues, [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 状态转移[0-switch]：T=1，N=1，C=100%"],
        )
        # TCOV 指向 valid:false 的 T2：模型级期望集合外，消息指出档位
        items, maps = split(
            [
                tcov("TCOV-1", ["T1"], variant="0-switch"),
                tcov("TCOV-2", ["T2"], variant="0-switch"),
            ]
        )
        rep = run([model], items, maps)
        extra = [
            issue for issue in issues_with(rep, B36) if "期望集合外" in issue.message
        ]
        self.assertEqual(len(extra), 1)
        self.assertEqual(extra[0].file, loader.FILE_CASE)
        self.assertEqual(extra[0].entry_id, "TM-1")
        self.assertEqual(extra[0].field, "coverage_items")
        self.assertIn("T2", extra[0].message)
        self.assertIn("0-switch", extra[0].message)

        # 全转移：E 含 valid:false 的 T2，T2 必须有 TCOV
        model = state_model(
            "全转移",
            states=["A", "B"],
            events=["e1"],
            transitions=[
                transition("T1", "A", "e1", "B", valid=True),
                transition("T2", "B", "e1", "A", valid=False),
            ],
        )
        items, maps = split([tcov("TCOV-1", ["T1"], variant="全转移")])
        rep = run([model], items, maps)
        missing = [
            issue for issue in issues_with(rep, B36) if "缺少" in issue.message
        ]
        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0].file, loader.FILE_CASE)
        self.assertEqual(missing[0].entry_id, "TM-1")
        self.assertEqual(missing[0].field, "coverage_items")
        self.assertIn("模型 TM-1 的覆盖项缺少：T2", missing[0].message)
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 状态转移[全转移]：T=2，N=1，C=50%"],
        )
        items, maps = split(
            [
                tcov("TCOV-1", ["T1"], variant="全转移"),
                tcov("TCOV-2", ["T2"], variant="全转移"),
            ]
        )
        rep = run([model], items, maps)
        self.assertEqual(rep.issues, [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 状态转移[全转移]：T=2，N=2，C=100%"],
        )

        # 多余合并为模型级一条、重复键、缺键、长度不为 1 的 TCOV 级
        items, maps = split(
            [
                tcov("TCOV-1", ["T1"], variant="全转移"),
                tcov("TCOV-2", ["T1"], variant="全转移"),
                tcov("TCOV-3", ["T9"], variant="全转移"),
                tcov("TCOV-4", [], variant="全转移"),
                tcov("TCOV-5", ["T1", "T2"], variant="全转移"),
            ]
        )
        rep = run([model], items, maps)
        b36 = issues_with(rep, B36)
        dup = [issue for issue in b36 if "覆盖项重复" in issue.message]
        self.assertEqual(len(dup), 1)
        self.assertEqual(dup[0].file, loader.FILE_CASE)
        self.assertEqual(dup[0].entry_id, "TM-1")
        self.assertEqual(dup[0].field, "coverage_items")
        self.assertIn(
            "模型 TM-1 的覆盖项重复：T1（TCOV-1、TCOV-2）", dup[0].message
        )
        missing = [issue for issue in b36 if "覆盖项缺少" in issue.message]
        self.assertEqual(len(missing), 1)
        self.assertIn("模型 TM-1 的覆盖项缺少：T2", missing[0].message)
        extra = [issue for issue in b36 if "期望集合外" in issue.message]
        self.assertEqual(len(extra), 1)
        self.assertIn("T9（TCOV-3）", extra[0].message)
        length_issues = [
            issue for issue in b36 if "长度必须为 1" in issue.message
        ]
        self.assertEqual(len(length_issues), 2)
        self.assertEqual(length_issues[0].entry_id, "TCOV-4")
        self.assertEqual(length_issues[0].field, "coverage_items[3].trace_refs")
        self.assertIn(
            "element_ids 长度必须为 1（写单个转换 id）",
            length_issues[0].message,
        )
        self.assertEqual(length_issues[1].entry_id, "TCOV-5")
        self.assertEqual(length_issues[1].field, "coverage_items[4].trace_refs")

    def test_b36_infeasible_tcov_counts_in_t_and_n(self):
        model = state_model(
            "全转移",
            states=["A", "B"],
            events=["e1"],
            transitions=[
                transition("T1", "A", "e1", "B", valid=True),
                transition("T2", "B", "e1", "A", valid=False),
            ],
        )
        items, maps = split(
            [
                tcov("TCOV-1", ["T1"], variant="全转移"),
                tcov(
                    "TCOV-2",
                    ["T2"],
                    variant="全转移",
                    infeasible_reason="转换不可执行",
                    map_tc_refs=(),
                ),
            ]
        )
        rep = run([model], items, maps)
        self.assertEqual(rep.issues, [])
        # T = |E| - 不可行 TCOV 数 = 2 - 1；N 只计可行且挂 TC 的 TCOV
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 状态转移[全转移]：T=1，N=1，C=100%"],
        )


class B37NswitchTests(unittest.TestCase):
    def test_b37_nswitch_sequences(self):
        model = state_model(
            "1-switch",
            states=["A", "B"],
            events=["e"],
            transitions=[
                transition("T1", "A", "e", "B"),
                transition("T2", "B", "e", "A"),
            ],
        )
        items, maps = split(
            [
                tcov("TCOV-1", ["T1", "T2"], variant="1-switch"),
                tcov("TCOV-2", ["T2", "T1"], variant="1-switch"),
            ]
        )
        rep = run([model], items, maps)
        self.assertEqual(rep.issues, [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 状态转移[1-switch]：T=2，N=2，C=100%"],
        )

        # 长度不为 2、valid:false 转换、衔接不符分别报 B37
        model_with_invalid = state_model(
            "1-switch",
            states=["A", "B"],
            events=["e"],
            transitions=[
                transition("T1", "A", "e", "B"),
                transition("T2", "B", "e", "A"),
                transition("T3", "A", "e", "B", valid=False),
            ],
        )
        items, maps = split(
            [
                tcov("TCOV-1", ["T1"], variant="1-switch"),
                tcov("TCOV-2", ["T1", "T3"], variant="1-switch"),
                tcov("TCOV-3", ["T1", "T1"], variant="1-switch"),
            ]
        )
        rep = run([model_with_invalid], items, maps)
        b37 = issues_with(rep, B37)
        length_issue = [
            issue for issue in b37 if "长度必须为 2" in issue.message
        ]
        self.assertEqual(len(length_issue), 1)
        self.assertEqual(length_issue[0].file, loader.FILE_CASE)
        self.assertEqual(length_issue[0].entry_id, "TCOV-1")
        self.assertEqual(length_issue[0].field, "coverage_items[0].trace_refs")
        self.assertIn(
            "N-switch 的 element_ids 长度必须为 2，实际是 1",
            length_issue[0].message,
        )
        invalid_issue = [
            issue
            for issue in b37
            if "不存在或 valid 不是 true" in issue.message
        ]
        self.assertEqual(len(invalid_issue), 1)
        self.assertEqual(invalid_issue[0].entry_id, "TCOV-2")
        self.assertEqual(
            invalid_issue[0].field, "coverage_items[1].trace_refs"
        )
        self.assertIn(
            "N-switch 序列中的转换「T3」不存在或 valid 不是 true",
            invalid_issue[0].message,
        )
        adjacency = [
            issue for issue in b37 if "相邻转换不衔接" in issue.message
        ]
        self.assertEqual(len(adjacency), 1)
        self.assertEqual(adjacency[0].entry_id, "TCOV-3")
        self.assertEqual(adjacency[0].field, "coverage_items[2].trace_refs")
        self.assertIn(
            "相邻转换不衔接：T1 的 to 与 T1 的 from 不同",
            adjacency[0].message,
        )

        # 重复序列与缺序列（键用 → 连接）
        items, maps = split(
            [
                tcov("TCOV-1", ["T1", "T2"], variant="1-switch"),
                tcov("TCOV-2", ["T1", "T2"], variant="1-switch"),
                tcov("TCOV-3", ["T2", "T1"], variant="1-switch"),
            ]
        )
        rep = run([model], items, maps)
        dup = [
            issue
            for issue in issues_with(rep, B37)
            if "覆盖项重复" in issue.message
        ]
        self.assertEqual(len(dup), 1)
        self.assertEqual(dup[0].file, loader.FILE_CASE)
        self.assertEqual(dup[0].entry_id, "TM-1")
        self.assertEqual(dup[0].field, "coverage_items")
        self.assertIn(
            "模型 TM-1 的覆盖项重复：T1→T2（TCOV-1、TCOV-2）",
            dup[0].message,
        )

        items, maps = split([tcov("TCOV-1", ["T1", "T2"], variant="1-switch")])
        rep = run([model], items, maps)
        missing = [
            issue
            for issue in issues_with(rep, B37)
            if "覆盖项缺少" in issue.message
        ]
        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0].entry_id, "TM-1")
        self.assertEqual(missing[0].field, "coverage_items")
        self.assertIn("模型 TM-1 的覆盖项缺少：T2→T1", missing[0].message)

        # 自环：element_ids ["T1","T1"] 合法，N-switch 不查内部重复
        loop = state_model(
            "1-switch",
            states=["A"],
            events=["e"],
            transitions=[transition("T1", "A", "e", "A")],
        )
        items, maps = split(
            [tcov("TCOV-1", ["T1", "T1"], variant="1-switch")]
        )
        rep = run([loop], items, maps)
        self.assertEqual(rep.issues, [])
        self.assertEqual(
            rep.coverage_lines,
            ["TM-1 状态转移[1-switch]：T=1，N=1，C=100%"],
        )

    def test_b37_cumulative_limit(self):
        # 两状态上两条并行的往返转换：分支累计候选在 17-switch 的前缀里超过 10 万
        model = state_model(
            "17-switch",
            states=["A", "B"],
            events=["e"],
            transitions=[
                transition("T1", "A", "e", "B"),
                transition("T2", "A", "e", "B"),
                transition("T3", "B", "e", "A"),
                transition("T4", "B", "e", "A"),
            ],
        )
        with self.assertRaises(loader.InputError) as ctx:
            run([model], [], [])
        self.assertIn(
            "状态转移模型 TM-1 的 N-switch 枚举候选超过 10 万",
            str(ctx.exception),
        )

    def test_b37_huge_n_self_loop_hits_limit(self):
        # 单自环 + 超大 N：走到约 10 万条前缀即抛，不跑 N 步、不递归爆栈
        model = state_model(
            "1000000000-switch",
            states=["A"],
            events=["e"],
            transitions=[transition("T1", "A", "e", "A")],
        )
        started = time.monotonic()
        with self.assertRaises(loader.InputError):
            run([model], [], [])
        elapsed = time.monotonic() - started
        self.assertLess(elapsed, 10.0)

    def test_b37_unparseable_n_raises(self):
        # 5000 位数字仍被 STATE_VARIANT_RE 接受，但 parse_int 返回 None
        variant = "1" * 5000 + "-switch"
        self.assertIsNotNone(vocab.STATE_VARIANT_RE.fullmatch(variant))
        self.assertIsNotNone(vocab.N_SWITCH_RE.fullmatch(variant))
        model = state_model(
            variant,
            states=["A"],
            events=["e"],
            transitions=[transition("T1", "A", "e", "A")],
        )
        with self.assertRaises(loader.InputError):
            run([model], [], [])


class MalformedInputTests(unittest.TestCase):
    def test_b35_b37_malformed_inputs_skip_safely(self):
        models = [
            {
                "id": "TM-1",
                "model_form": "状态转移",
                "strategy": {"variant": "全转移"},
                "states": "A",
                "events": None,
                "transitions": "T1",
            },
            {
                "id": "TM-2",
                "model_form": "状态转移",
                "strategy": {"variant": "全转移"},
                "states": ["A"],
                "events": ["e"],
                "transitions": [
                    "T1",
                    {
                        "id": "T1",
                        "from": "A",
                        "event": "e",
                        "to": "A",
                        "valid": "yes",
                    },
                ],
            },
            {
                "id": "TM-3",
                "model_form": "状态转移",
                "strategy": {"variant": "1-switch"},
                "states": ["A"],
                "events": ["e"],
                "transitions": [
                    {
                        "id": "T1",
                        "from": "A",
                        "event": "e",
                        "to": "A",
                        "valid": True,
                    },
                    5,
                ],
            },
            {
                "id": "TM-4",
                "model_form": "状态转移",
                "strategy": "not-object",
                "states": ["A"],
                "events": ["e"],
                "transitions": [],
            },
            {
                "id": "TM-5",
                "model_form": "状态转移",
                "strategy": {"variant": "全转移"},
                "states": ["A"],
                "events": ["e"],
                "transitions": [
                    {
                        "id": 5,
                        "from": "A",
                        "event": "e",
                        "to": "A",
                        "valid": True,
                    }
                ],
            },
            {
                "id": "TM-6",
                "model_form": "状态转移",
                "strategy": {"variant": "1-switch"},
                "states": ["A"],
                "events": ["e"],
                "transitions": [
                    {
                        "id": "T1",
                        "from": "A",
                        "event": "e",
                        "to": "A",
                        "valid": True,
                    }
                ],
            },
        ]
        items = [
            {"id": "TCOV-1", "infeasible_reason": "", "trace_refs": "bad"},
            {
                "id": "TCOV-2",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-2", "element_ids": ["T1", 5]}],
            },
            {
                "id": "TCOV-3",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-3", "element_ids": ["T1", 5]}],
            },
            {
                "id": "TCOV-4",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-5", "element_ids": ["T1"]}],
            },
            {
                "id": "TCOV-5",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-1", "element_ids": None}],
            },
            {
                "id": "TCOV-6",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-6", "element_ids": ["T1", 5]}],
            },
            {
                "id": "TCOV-7",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-6", "element_ids": None}],
            },
        ]
        rep = run(models, items, [])
        self.assertIsInstance(rep, report.Report)
        # 结构不可用的 TM-1/2/3/5 跳过覆盖率行；TM-6 结构可用但元素列表畸形被跳过
        self.assertEqual(
            rep.coverage_lines,
            ["TM-6 状态转移[1-switch]：T=1，N=0，C=0%"],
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
        model_state.run(docs_bad, rep_bad)
        self.assertEqual(rep_bad.issues, [])
        self.assertEqual(rep_bad.coverage_lines, [])


if __name__ == "__main__":
    unittest.main()
