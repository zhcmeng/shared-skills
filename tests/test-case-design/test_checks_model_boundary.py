#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.model_boundary（B48–B49）的测试。

    python tests/test-case-design/test_checks_model_boundary.py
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
from tcd.checks import model_boundary  # noqa: E402

B48 = vocab.RULE_BOUNDARY_STRUCTURE
B49 = vocab.RULE_BOUNDARY_COVERAGE


def boundary_class(cid, param, mn, mx, step, name=None):
    """构造一个边界值类。"""
    return {
        "id": cid,
        "name": name if name is not None else cid,
        "min": mn,
        "max": mx,
        "step": step,
        "param": param,
    }


def boundary(bid, class_id, side, value):
    """构造一条边界。"""
    return {"id": bid, "class_id": class_id, "side": side, "value": value}


def boundary_model(
    classes, boundaries, method=vocab.BOUNDARY_BINARY, model_id="TM-1"
):
    """构造边界值模型。"""
    return {
        "id": model_id,
        "model_form": "边界值",
        "strategy": {
            "techniques": ["边界值分析"],
            "note": "",
            "variant": "",
        },
        "boundary_method": method,
        "classes": classes,
        "boundaries": boundaries,
    }


def tcov(
    tcov_id,
    elements,
    target_value=None,
    has_target=True,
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
        "technique": "边界值分析",
        "variant": "",
        "infeasible_reason": infeasible_reason,
        "trace_refs": trace_refs,
    }
    if has_target:
        item["target_value"] = target_value
    map_row = {"tcov": tcov_id, "tc_refs": list(map_tc_refs)}
    return item, map_row


def split(pairs):
    """把多个 tcov(...) 二元组拆成 (coverage_items 列表, coverage_map 列表)。"""
    return [pair[0] for pair in pairs], [pair[1] for pair in pairs]


def run(models, tcovs=(), maps=()):
    """直接调 model_boundary.run，返回本次 Report。"""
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
    model_boundary.run(docs, rep)
    return rep


def issues_with(rep, rule):
    """取指定规则的全部 issue。"""
    return [issue for issue in rep.issues if issue.rule == rule]


class B48BoundaryStructureTests(unittest.TestCase):
    def test_b48_min_max_and_step(self):
        # min > max -> B48
        model = boundary_model(
            [boundary_class("C1", "p", 5, 1, 1)],
            [boundary("B1", "C1", "lower", 5)],
        )
        rep = run([model])
        issues = issues_with(rep, B48)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].file, loader.FILE_MODEL)
        self.assertEqual(issues[0].entry_id, "TM-1")
        self.assertEqual(issues[0].field, "models[0].classes[0].min")
        self.assertIn("classes[0].min 不能大于 max", issues[0].message)
        self.assertEqual(rep.coverage_lines, [])

        # step <= 0 -> B48
        model = boundary_model(
            [boundary_class("C1", "p", 1, 5, 0)],
            [boundary("B1", "C1", "lower", 1)],
        )
        rep = run([model])
        issues = issues_with(rep, B48)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].field, "models[0].classes[0].step")
        self.assertIn("classes[0].step 必须大于 0", issues[0].message)
        self.assertEqual(rep.coverage_lines, [])

        # min == max 合法
        model = boundary_model(
            [boundary_class("C1", "p", 2, 2, 1)],
            [boundary("B1", "C1", "lower", 2), boundary("B2", "C1", "upper", 2)],
        )
        rep = run([model])
        self.assertEqual(issues_with(rep, B48), [])
        # 无 TCOV 时仅报模型级覆盖缺少，不报结构错误
        self.assertEqual(len(rep.issues), 1)
        self.assertEqual(rep.issues[0].rule, B49)
        self.assertIn(
            "模型 TM-1 的覆盖项缺少：p=2、p=1、p=3", rep.issues[0].message
        )
        self.assertEqual(rep.coverage_lines, ["TM-1 边界值：T=3，N=0，C=0%"])

    def test_b48_boundary_class_id_side_and_value(self):
        # class_id 不存在
        model = boundary_model(
            [boundary_class("C1", "p", 1, 5, 1)],
            [boundary("B1", "C9", "lower", 1), boundary("B2", "C1", "lower", 1)],
        )
        rep = run([model])
        issues = issues_with(rep, B48)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].field, "models[0].boundaries[0].class_id")
        self.assertIn(
            "boundaries[0].class_id「C9」不在 classes 内", issues[0].message
        )

        # lower value != min / upper value != max
        model = boundary_model(
            [boundary_class("C1", "p", 1.2, 2.0, 0.1)],
            [
                boundary("B1", "C1", "lower", 1.3),
                boundary("B2", "C1", "upper", 2.5),
            ],
        )
        rep = run([model])
        issues = issues_with(rep, B48)
        self.assertEqual(len(issues), 2)
        by_field = {issue.field: issue for issue in issues}
        self.assertIn(
            "side=lower 时 value 必须等于对应类端点 1.2",
            by_field["models[0].boundaries[0].value"].message,
        )
        self.assertIn(
            "side=upper 时 value 必须等于对应类端点 2",
            by_field["models[0].boundaries[1].value"].message,
        )

    def test_b48_duplicate_boundary_and_unreferenced_class(self):
        # 同 (class_id, side) 重复：只报第二条
        model = boundary_model(
            [boundary_class("C1", "p", 1, 5, 1)],
            [boundary("B1", "C1", "lower", 1), boundary("B2", "C1", "lower", 1)],
        )
        rep = run([model])
        issues = issues_with(rep, B48)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].field, "models[0].boundaries[1]")
        self.assertIn("class_id「C1」与 side「lower」的边界重复", issues[0].message)

        # class 未被任何 boundary 引用：合并列出全部未引用类 id
        model = boundary_model(
            [
                boundary_class("C1", "p", 1, 5, 1),
                boundary_class("C2", "q", 1, 5, 1),
                boundary_class("C3", "r", 1, 5, 1),
            ],
            [boundary("B1", "C1", "lower", 1)],
        )
        rep = run([model])
        issues = issues_with(rep, B48)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].field, "models[0].boundaries")
        self.assertEqual(
            issues[0].message,
            "classes 中的类没有任何 boundaries 引用：C2、C3",
        )

    def test_b48_third_duplicate_pair_reports_each(self):
        # 同 (class_id, side) 第三次出现：第二、第三条各报一条 B48
        model = boundary_model(
            [boundary_class("C1", "p", 1, 5, 1)],
            [
                boundary("B1", "C1", "lower", 1),
                boundary("B2", "C1", "lower", 1),
                boundary("B3", "C1", "lower", 1),
            ],
        )
        rep = run([model])
        issues = issues_with(rep, B48)
        self.assertEqual(len(issues), 2)
        self.assertEqual(
            [issue.field for issue in issues],
            ["models[0].boundaries[1]", "models[0].boundaries[2]"],
        )
        for issue in issues:
            self.assertIn(
                "class_id「C1」与 side「lower」的边界重复", issue.message
            )


class B49TargetValueTests(unittest.TestCase):
    def test_b49_target_value_presence(self):
        model = boundary_model(
            [boundary_class("C1", "p", 1, 2, 1)],
            [boundary("B1", "C1", "lower", 1), boundary("B2", "C1", "upper", 2)],
        )
        # 边界值 TCOV 缺 target_value -> B49
        missing = tcov("TCOV-1", ["B1"], has_target=False)
        rep = run([model], [missing[0]], [missing[1]])
        tcov_issues = [
            issue for issue in issues_with(rep, B49) if issue.entry_id == "TCOV-1"
        ]
        self.assertEqual(len(tcov_issues), 1)
        self.assertEqual(tcov_issues[0].file, loader.FILE_CASE)
        self.assertEqual(tcov_issues[0].field, "coverage_items[0].target_value")
        self.assertEqual(tcov_issues[0].message, "边界值 TCOV 必须写 target_value")

        # 非边界值 TCOV 写 target_value -> B49
        equiv = {
            "id": "TM-2",
            "model_form": "等价类",
            "strategy": {
                "techniques": ["等价类划分"],
                "note": "",
                "variant": "",
            },
            "classes": [{"id": "C1"}],
        }
        other = tcov("TCOV-2", ["C1"], 1, tm_ref="TM-2")
        rep = run([model, equiv], [other[0]], [other[1]])
        tcov_issues = [
            issue for issue in issues_with(rep, B49) if issue.entry_id == "TCOV-2"
        ]
        self.assertEqual(len(tcov_issues), 1)
        self.assertEqual(
            tcov_issues[0].field, "coverage_items[0].target_value"
        )
        self.assertEqual(
            tcov_issues[0].message, "只有边界值 TCOV 可以写 target_value"
        )

        # 指向不存在模型的 TCOV 含 target_value -> 形态集合为空，跳过
        ghost = tcov("TCOV-4", ["B1"], 1, tm_ref="TM-99")
        rep = run([model], [ghost[0]], [ghost[1]])
        self.assertFalse(
            any(issue.entry_id == "TCOV-4" for issue in issues_with(rep, B49))
        )

        # 混合形态的 TCOV 含 target_value -> 跳过
        mixed = tcov(
            "TCOV-5",
            [],
            1,
            trace_refs=[
                {"tm_ref": "TM-1", "element_ids": ["B1"]},
                {"tm_ref": "TM-2", "element_ids": ["C1"]},
            ],
        )
        rep = run([model, equiv], [mixed[0]], [mixed[1]])
        self.assertFalse(
            any(issue.entry_id == "TCOV-5" for issue in issues_with(rep, B49))
        )

        # 边界值 TCOV trace_refs 指向两个边界值模型 -> B49 只报一次且不作覆盖键
        model2 = boundary_model(
            [boundary_class("D1", "q", 1, 2, 1)],
            [boundary("B9", "D1", "lower", 1)],
            model_id="TM-2",
        )
        shared = tcov(
            "TCOV-3",
            [],
            1,
            trace_refs=[
                {"tm_ref": "TM-1", "element_ids": ["B1"]},
                {"tm_ref": "TM-2", "element_ids": ["B9"]},
            ],
        )
        rep = run([model, model2], [shared[0]], [shared[1]])
        shape = [
            issue for issue in issues_with(rep, B49) if issue.entry_id == "TCOV-3"
        ]
        self.assertEqual(len(shape), 1)
        self.assertEqual(shape[0].file, loader.FILE_CASE)
        self.assertEqual(shape[0].field, "coverage_items[0].trace_refs")
        self.assertIn(
            "边界值 TCOV 的 trace_refs 必须恰指 1 个边界值模型",
            shape[0].message,
        )
        # 两个模型的覆盖项都没有计入该 TCOV 的键
        missing_msgs = [
            issue.message
            for issue in issues_with(rep, B49)
            if issue.entry_id in ("TM-1", "TM-2")
        ]
        self.assertTrue(
            any("模型 TM-1 的覆盖项缺少" in msg for msg in missing_msgs)
        )
        self.assertTrue(
            any("模型 TM-2 的覆盖项缺少" in msg for msg in missing_msgs)
        )
        self.assertEqual(len(rep.coverage_lines), 2)


class B49PointsCoverageTests(unittest.TestCase):
    def test_b49_points_bijection_decimal_and_t(self):
        # 二值边界：P={p:1.1,1.2,2.0,2.1}
        model = boundary_model(
            [boundary_class("C1", "p", 1.2, 2.0, 0.1)],
            [boundary("B1", "C1", "lower", 1.2), boundary("B2", "C1", "upper", 2.0)],
            method=vocab.BOUNDARY_BINARY,
        )
        pairs = [
            tcov("TCOV-1", ["B1"], 1.2),
            tcov("TCOV-2", ["B1"], 1.1),
            tcov("TCOV-3", ["B2"], 2.0),
            tcov("TCOV-4", ["B2"], 2.1),
        ]
        rep = run([model], *split(pairs))
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 边界值：T=4，N=4，C=100%"])

        # 三值边界 lower 点 {min-step, min, min+step}；同边界被多条 TCOV 复用合法
        model_t = boundary_model(
            [boundary_class("C1", "p", 1.0, 5.0, 0.5)],
            [boundary("B1", "C1", "lower", 1.0)],
            method=vocab.BOUNDARY_TERTIARY,
        )
        pairs = [
            tcov("TCOV-1", ["B1"], 0.5),
            tcov("TCOV-2", ["B1"], 1.0),
            tcov("TCOV-3", ["B1"], 1.5),
        ]
        rep = run([model_t], *split(pairs))
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 边界值：T=3，N=3，C=100%"])

        # 三值边界 upper 点 {max-step, max, max+step}；挂错边界的点 -> B49
        model_u = boundary_model(
            [boundary_class("C1", "p", 1.0, 5.0, 0.5)],
            [boundary("B1", "C1", "upper", 5.0)],
            method=vocab.BOUNDARY_TERTIARY,
        )
        pairs = [tcov("TCOV-1", ["B1"], 2.0)]
        rep = run([model_u], *split(pairs))
        bad = [
            issue for issue in issues_with(rep, B49) if issue.entry_id == "TCOV-1"
        ]
        self.assertEqual(len(bad), 1)
        self.assertEqual(bad[0].file, loader.FILE_CASE)
        self.assertEqual(bad[0].field, "coverage_items[0].target_value")
        self.assertIn("target_value 2 不属于边界 B1 生成的点值", bad[0].message)
        model_missing = [
            issue for issue in issues_with(rep, B49) if issue.entry_id == "TM-1"
        ]
        self.assertEqual(len(model_missing), 1)
        self.assertEqual(model_missing[0].field, "coverage_items")
        self.assertIn(
            "模型 TM-1 的覆盖项缺少：p=4.5、p=5、p=5.5",
            model_missing[0].message,
        )

        # 挂到 B1 却写 B2 的点值 2.1 -> B49
        model_bin = boundary_model(
            [boundary_class("C1", "p", 1.2, 2.0, 0.1)],
            [boundary("B1", "C1", "lower", 1.2), boundary("B2", "C1", "upper", 2.0)],
            method=vocab.BOUNDARY_BINARY,
        )
        pairs = [tcov("TCOV-1", ["B1"], 2.1)]
        rep = run([model_bin], *split(pairs))
        bad = [
            issue for issue in issues_with(rep, B49) if issue.entry_id == "TCOV-1"
        ]
        self.assertEqual(len(bad), 1)
        self.assertIn("target_value 2.1 不属于边界 B1 生成的点值", bad[0].message)

        # Decimal(str(x)) 精度：1.2 - 0.1 精确得 1.1
        model_p = boundary_model(
            [boundary_class("C1", "p", 1.2, 2.0, 0.1)],
            [boundary("B1", "C1", "lower", 1.2)],
            method=vocab.BOUNDARY_BINARY,
        )
        pairs = [tcov("TCOV-1", ["B1"], 1.2), tcov("TCOV-2", ["B1"], 1.1)]
        rep = run([model_p], *split(pairs))
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 边界值：T=2，N=2，C=100%"])

        model_q = boundary_model(
            [boundary_class("C1", "p", 0.3, 0.5, 0.1)],
            [boundary("B1", "C1", "lower", 0.3)],
            method=vocab.BOUNDARY_BINARY,
        )
        pairs = [tcov("TCOV-1", ["B1"], 0.3), tcov("TCOV-2", ["B1"], 0.2)]
        rep = run([model_q], *split(pairs))
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 边界值：T=2，N=2，C=100%"])

        # 同参数重复点合并：B1 {1.2,1.1} 与 B2 {1.1,1.0} 并集 3 点
        model_merge = boundary_model(
            [
                boundary_class("C1", "p", 1.2, 2.0, 0.1),
                boundary_class("C2", "p", 1.1, 1.8, 0.1),
            ],
            [
                boundary("B1", "C1", "lower", 1.2),
                boundary("B2", "C2", "lower", 1.1),
            ],
            method=vocab.BOUNDARY_BINARY,
        )
        pairs = [
            tcov("TCOV-1", ["B1"], 1.2),
            tcov("TCOV-2", ["B2"], 1.1),
            tcov("TCOV-3", ["B2"], 1.0),
        ]
        rep = run([model_merge], *split(pairs))
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 边界值：T=3，N=3，C=100%"])

        # 不同参数同值不合并
        model_param = boundary_model(
            [
                boundary_class("C1", "p", 0, 1, 1),
                boundary_class("C2", "q", 0, 1, 1),
            ],
            [
                boundary("B1", "C1", "lower", 0),
                boundary("B2", "C2", "lower", 0),
            ],
            method=vocab.BOUNDARY_BINARY,
        )
        pairs = [
            tcov("TCOV-1", ["B1"], 0),
            tcov("TCOV-2", ["B1"], -1),
            tcov("TCOV-3", ["B2"], 0),
            tcov("TCOV-4", ["B2"], -1),
        ]
        rep = run([model_param], *split(pairs))
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 边界值：T=4，N=4，C=100%"])

        # 重复键 + 缺键 -> 模型级
        model_dup = boundary_model(
            [boundary_class("C1", "p", 1, 2, 1)],
            [boundary("B1", "C1", "lower", 1)],
            method=vocab.BOUNDARY_BINARY,
        )
        pairs = [tcov("TCOV-1", ["B1"], 1), tcov("TCOV-2", ["B1"], 1)]
        rep = run([model_dup], *split(pairs))
        model_issues = [
            issue for issue in issues_with(rep, B49) if issue.entry_id == "TM-1"
        ]
        self.assertEqual(len(model_issues), 2)
        self.assertTrue(
            all(issue.field == "coverage_items" for issue in model_issues)
        )
        self.assertTrue(
            any(
                "模型 TM-1 的覆盖项重复：p=1（TCOV-1、TCOV-2）" in issue.message
                for issue in model_issues
            )
        )
        self.assertTrue(
            any(
                "模型 TM-1 的覆盖项缺少：p=0" in issue.message
                for issue in model_issues
            )
        )
        self.assertEqual(rep.coverage_lines, ["TM-1 边界值：T=2，N=2，C=100%"])

        # 不可行 TCOV 占位并扣 T：T=4-1=3，N=3
        model_inf = boundary_model(
            [boundary_class("C1", "p", 1, 2, 1)],
            [boundary("B1", "C1", "lower", 1), boundary("B2", "C1", "upper", 2)],
            method=vocab.BOUNDARY_BINARY,
        )
        pairs = [
            tcov("TCOV-1", ["B1"], 1),
            tcov(
                "TCOV-2",
                ["B1"],
                0,
                infeasible_reason="输入不可达",
                map_tc_refs=(),
            ),
            tcov("TCOV-3", ["B2"], 2),
            tcov("TCOV-4", ["B2"], 3),
        ]
        rep = run([model_inf], *split(pairs))
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 边界值：T=3，N=3，C=100%"])

        # element_ids 长度不为 1 -> B49 TCOV 级
        pairs = [tcov("TCOV-1", ["B1", "B2"], 1)]
        rep = run([model_dup], *split(pairs))
        len_issues = [
            issue
            for issue in issues_with(rep, B49)
            if issue.entry_id == "TCOV-1"
        ]
        self.assertEqual(len(len_issues), 1)
        self.assertEqual(len_issues[0].field, "coverage_items[0].trace_refs")
        self.assertEqual(
            len_issues[0].message,
            "指向边界值模型 TM-1 的 element_ids 长度必须为 1（写单个边界 id）",
        )

        # 元素 id 不在 boundaries：B49 跳过键（B32 另报），不算多余键
        pairs = [tcov("TCOV-1", ["B9"], 1)]
        rep = run([model_dup], *split(pairs))
        self.assertFalse(
            any(issue.entry_id == "TCOV-1" for issue in issues_with(rep, B49))
        )
        self.assertFalse(
            any("期望集合外" in issue.message for issue in issues_with(rep, B49))
        )

    def test_b49_duplicate_boundary_id_points_union(self):
        # 两条 boundary 共用 id B1（不同 side）：P 应并入两条边界的点集（设计遍历全部 boundary）
        model = boundary_model(
            [boundary_class("C1", "p", 1, 5, 1)],
            [
                boundary("B1", "C1", "lower", 1),
                boundary("B1", "C1", "upper", 5),
            ],
            method=vocab.BOUNDARY_BINARY,
        )
        rep = run([model])
        b49 = issues_with(rep, B49)
        self.assertEqual(len(b49), 1)
        self.assertEqual(b49[0].entry_id, "TM-1")
        self.assertIn(
            "模型 TM-1 的覆盖项缺少：p=1、p=0、p=5、p=6", b49[0].message
        )
        self.assertEqual(rep.coverage_lines, ["TM-1 边界值：T=4，N=0，C=0%"])

        # TCOV 按 id 引用取首次出现的边界（B1=lower，点 {1,0}）；5 不属于其点值
        pairs = [
            tcov("TCOV-1", ["B1"], 1),
            tcov("TCOV-2", ["B1"], 5),
        ]
        rep = run([model], *split(pairs))
        tcov_issues = [
            issue
            for issue in issues_with(rep, B49)
            if issue.entry_id == "TCOV-2"
        ]
        self.assertEqual(len(tcov_issues), 1)
        self.assertEqual(tcov_issues[0].field, "coverage_items[1].target_value")
        self.assertIn(
            "target_value 5 不属于边界 B1 生成的点值", tcov_issues[0].message
        )
        model_issues = [
            issue
            for issue in issues_with(rep, B49)
            if issue.entry_id == "TM-1"
        ]
        self.assertEqual(len(model_issues), 1)
        self.assertIn(
            "模型 TM-1 的覆盖项缺少：p=0、p=5、p=6", model_issues[0].message
        )
        self.assertEqual(
            rep.coverage_lines, ["TM-1 边界值：T=4，N=2，C=50%"]
        )

    def test_b49_empty_element_ids_length_error_and_no_key(self):
        model = boundary_model(
            [boundary_class("C1", "p", 1, 2, 1)],
            [boundary("B1", "C1", "lower", 1), boundary("B2", "C1", "upper", 2)],
            method=vocab.BOUNDARY_BINARY,
        )
        pair = tcov("TCOV-1", [], 1)
        rep = run([model], [pair[0]], [pair[1]])
        b49 = issues_with(rep, B49)
        tcov_issues = [issue for issue in b49 if issue.entry_id == "TCOV-1"]
        self.assertEqual(len(tcov_issues), 1)
        self.assertEqual(tcov_issues[0].file, loader.FILE_CASE)
        self.assertEqual(tcov_issues[0].field, "coverage_items[0].trace_refs")
        self.assertIn(
            "指向边界值模型 TM-1 的 element_ids 长度必须为 1",
            tcov_issues[0].message,
        )
        # 空 element_ids 不产生键：模型级只报缺少
        model_issues = [issue for issue in b49 if issue.entry_id == "TM-1"]
        self.assertEqual(len(model_issues), 1)
        self.assertIn(
            "模型 TM-1 的覆盖项缺少：p=1、p=0、p=2、p=3",
            model_issues[0].message,
        )
        self.assertNotIn("覆盖项重复", model_issues[0].message)
        self.assertEqual(
            rep.coverage_lines, ["TM-1 边界值：T=4，N=1，C=25%"]
        )

    def test_b49_multiple_models_order(self):
        # 多个边界模型：B48 全部先于 B49，覆盖率行按模型声明顺序
        tm1 = boundary_model(
            [boundary_class("C1", "p", 1, 5, 1)],
            [boundary("B1", "C1", "lower", 1)],
            model_id="TM-1",
        )
        tm2 = boundary_model(
            [boundary_class("C1", "q", 1, 5, 0)],
            [boundary("B1", "C1", "lower", 1)],
            model_id="TM-2",
        )
        tm3 = boundary_model(
            [boundary_class("C1", "r", 1, 5, 1)],
            [boundary("B1", "C1", "lower", 1)],
            model_id="TM-3",
        )
        rep = run([tm1, tm2, tm3])
        self.assertEqual(
            [(issue.rule, issue.entry_id) for issue in rep.issues],
            [(B48, "TM-2"), (B49, "TM-1"), (B49, "TM-3")],
        )
        self.assertEqual(
            rep.coverage_lines,
            [
                "TM-1 边界值：T=2，N=0，C=0%",
                "TM-3 边界值：T=2，N=0，C=0%",
            ],
        )


class MalformedInputTests(unittest.TestCase):
    def test_boundary_malformed_inputs_skip_safely(self):
        malformed_models = [
            boundary_model("not-list", "not-list", model_id="TM-1"),
            boundary_model(["bad", 5], ["bad"], model_id="TM-2"),
            boundary_model(
                [
                    {
                        "id": "C1",
                        "min": True,
                        "max": "2",
                        "step": None,
                        "param": 5,
                    }
                ],
                [
                    {
                        "id": "B1",
                        "class_id": "C1",
                        "side": "lower",
                        "value": True,
                    }
                ],
                model_id="TM-3",
            ),
            boundary_model(
                [boundary_class("C1", "p", 1, 2, 1)],
                [boundary("B1", "C1", "lower", 1)],
                method=123,
                model_id="TM-4",
            ),
            {
                "id": "TM-5",
                "model_form": "边界值",
                "strategy": {
                    "techniques": ["边界值分析"],
                    "note": "",
                    "variant": "",
                },
                "boundary_method": vocab.BOUNDARY_BINARY,
                "classes": "bad",
                "boundaries": [None, "bad"],
            },
        ]
        valid = boundary_model(
            [boundary_class("C1", "p", 1, 2, 1)],
            [boundary("B1", "C1", "lower", 1)],
            model_id="TM-6",
        )
        items = [
            "not-object",
            {
                "id": "TCOV-1",
                "target_value": "1",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-6", "element_ids": ["B1"]}],
            },
            {
                "id": "TCOV-2",
                "target_value": True,
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-6", "element_ids": ["B1"]}],
            },
            {
                "id": "TCOV-3",
                "infeasible_reason": "",
                "trace_refs": "bad",
            },
            {
                "id": "TCOV-4",
                "target_value": None,
                "infeasible_reason": "",
                "trace_refs": [5, "bad", {"tm_ref": 7, "element_ids": "bad"}],
            },
            {
                "id": "TCOV-5",
                "target_value": 1,
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-6", "element_ids": None}],
            },
            {
                "id": "TCOV-6",
                "target_value": 1,
                "infeasible_reason": "",
                "trace_refs": [
                    {"tm_ref": "TM-6", "element_ids": ["B1", 5]}
                ],
            },
            {
                "id": "TCOV-7",
                "target_value": 1,
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-6", "element_ids": ["B1"]}],
                "extra": {"bad": True},
            },
        ]
        rep = run(malformed_models + [valid], items, [])
        self.assertIsInstance(rep, report.Report)
        # 仅 TM-6 结构与档位可用，覆盖率行照常输出
        self.assertEqual(rep.coverage_lines, ["TM-6 边界值：T=2，N=0，C=0%"])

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
        model_boundary.run(docs_bad, rep_bad)
        self.assertEqual(rep_bad.issues, [])
        self.assertEqual(rep_bad.coverage_lines, [])


if __name__ == "__main__":
    unittest.main()
