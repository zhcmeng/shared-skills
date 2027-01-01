#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.model_combo（B45-B47）的测试。

    python tests/test-case-design/test_checks_model_combo.py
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
from tcd.checks import model_combo  # noqa: E402

B45 = vocab.RULE_COMBO_STRUCTURE
B46 = vocab.RULE_COMBO_SHAPE
B47 = vocab.RULE_COMBO_COVERAGE

_UNSET = object()


def param(pid, name, values):
    """构造一个组合参数定义。"""
    return {"id": pid, "name": name, "values": list(values)}


def combo_model(
    parameters,
    strength=vocab.STRENGTH_SINGLE,
    constraints=(),
    base_values=_UNSET,
    model_id="TM-1",
    variant="",
):
    """构造组合模型。"""
    model = {
        "id": model_id,
        "model_form": "组合",
        "strategy": {
            "techniques": ["组合测试"],
            "note": "说明",
            "variant": variant,
        },
        "risk_level": "高",
        "strength": strength,
        "parameters": parameters,
        "constraints": list(constraints),
    }
    if base_values is not _UNSET:
        model["base_values"] = base_values
    return model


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
        "infeasible_reason": infeasible_reason,
        "trace_refs": trace_refs,
    }
    map_row = {"tcov": tcov_id, "tc_refs": list(map_tc_refs)}
    return item, map_row


def split(pairs):
    """把多个 tcov(...) 二元组拆成 (coverage_items 列表, coverage_map 列表)。"""
    return [pair[0] for pair in pairs], [pair[1] for pair in pairs]


def run(models, tcovs=(), maps=()):
    """直接调 model_combo.run，返回本次 Report。"""
    if isinstance(maps, str):
        coverage_map = maps
    else:
        coverage_map = list(maps)
    docs = loader.Docs(
        Path("."),
        {
            loader.FILE_MODEL: {"models": list(models), "model_trace": []},
            loader.FILE_CASE: {
                "coverage_items": list(tcovs),
                "coverage_map": coverage_map,
                "cases": [],
                "common_preconditions": "",
            },
        },
        {},
        [],
    )
    rep = report.Report()
    model_combo.run(docs, rep)
    return rep


def issues_with(rep, rule):
    """取指定规则的全部 issue。"""
    return [issue for issue in rep.issues if issue.rule == rule]


class B45StructureTests(unittest.TestCase):
    def test_b45_parameters_base_values_forbid(self):
        # parameters=[] -> B45；不可构造时不输出覆盖率行
        rep = run([combo_model([])])
        b45 = issues_with(rep, B45)
        self.assertEqual(len(b45), 1)
        self.assertEqual(b45[0].file, loader.FILE_MODEL)
        self.assertEqual(b45[0].entry_id, "TM-1")
        self.assertEqual(b45[0].field, "models[0].parameters")
        self.assertIn("parameters 不能为空数组", b45[0].message)
        self.assertEqual(rep.coverage_lines, [])

        # name 含 "=" -> B45
        model = combo_model(
            [param("P1", "A=1", ["1"]), param("P2", "B", ["2"])]
        )
        rep = run([model])
        b45 = issues_with(rep, B45)
        self.assertEqual(len(b45), 1)
        self.assertEqual(b45[0].file, loader.FILE_MODEL)
        self.assertEqual(b45[0].entry_id, "TM-1")
        self.assertEqual(b45[0].field, "models[0].parameters[0].name")
        self.assertIn('参数 0 的 name 不能含 "=" 且在模型内唯一', b45[0].message)
        self.assertEqual(rep.coverage_lines, [])

        # name 重名 -> 对第二次及以后出现报 B45
        model = combo_model(
            [param("P1", "A", ["1"]), param("P2", "A", ["2"])]
        )
        rep = run([model])
        b45 = issues_with(rep, B45)
        self.assertEqual(len(b45), 1)
        self.assertEqual(b45[0].field, "models[0].parameters[1].name")
        self.assertIn('参数 1 的 name 不能含 "=" 且在模型内唯一', b45[0].message)
        self.assertIn("A", b45[0].message)

        # 成对档且参数数 1 -> B45
        model = combo_model(
            [param("P1", "A", ["1", "2"])], strength=vocab.STRENGTH_PAIR
        )
        rep = run([model])
        b45 = issues_with(rep, B45)
        self.assertEqual(len(b45), 1)
        self.assertEqual(b45[0].field, "models[0].strength")
        self.assertIn("成对档要求参数数不少于 2", b45[0].message)

        # 基本选择缺 base_values -> B45；跳过 B46/B47 与覆盖率行
        model = combo_model(
            [param("P1", "A", ["1", "2"])], strength=vocab.STRENGTH_BASIC
        )
        rep = run([model], *split([tcov("TCOV-1", ["A=1"])]))
        b45 = issues_with(rep, B45)
        self.assertEqual(len(b45), 1)
        self.assertEqual(b45[0].field, "models[0].base_values")
        self.assertEqual(b45[0].message, "基本选择档必须提供 base_values")
        self.assertEqual(issues_with(rep, B46), [])
        self.assertEqual(issues_with(rep, B47), [])
        self.assertEqual(rep.coverage_lines, [])

        # parameters=[] 且带 base_values：只报空数组，不级联 base_values 键集/取值错误
        model = combo_model(
            [], strength=vocab.STRENGTH_BASIC, base_values={"A": "1"}
        )
        rep = run([model])
        b45 = issues_with(rep, B45)
        self.assertEqual(len(b45), 1)
        self.assertEqual(b45[0].field, "models[0].parameters")
        self.assertIn("parameters 不能为空数组", b45[0].message)
        self.assertEqual(rep.coverage_lines, [])

        # parameters 非列表时跳过 forbid 校验与成对参数数检查，不级联未知参数
        model = combo_model(
            "bad-params",
            strength=vocab.STRENGTH_PAIR,
            constraints=[{"id": "K1", "forbid": {"A": "1"}, "reason": "无"}],
        )
        rep = run([model])
        self.assertEqual(issues_with(rep, B45), [])
        self.assertEqual(rep.coverage_lines, [])

        # base_values 显式为 None 同样报缺少
        model = combo_model(
            [param("P1", "A", ["1", "2"])],
            strength=vocab.STRENGTH_BASIC,
            base_values=None,
        )
        rep = run([model])
        self.assertTrue(
            any(
                "基本选择档必须提供 base_values" in issue.message
                for issue in issues_with(rep, B45)
            )
        )

        # base_values 键集缺/多 -> B45
        model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["2"])],
            strength=vocab.STRENGTH_BASIC,
            base_values={"A": "1", "Z": "9"},
        )
        rep = run([model])
        b45 = issues_with(rep, B45)
        self.assertEqual(len(b45), 1)
        self.assertEqual(b45[0].field, "models[0].base_values")
        self.assertIn("base_values 的键集必须等于全部参数名集", b45[0].message)
        self.assertIn("缺少 B", b45[0].message)
        self.assertIn("多出 Z", b45[0].message)

        # base_values 取值不在该参数 values 内 -> B45
        model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["2"])],
            strength=vocab.STRENGTH_BASIC,
            base_values={"A": "9", "B": "2"},
        )
        rep = run([model])
        b45 = issues_with(rep, B45)
        self.assertEqual(len(b45), 1)
        self.assertEqual(b45[0].field, "models[0].base_values.A")
        self.assertIn("base_values.A 的取值「9」不在该参数 values 内", b45[0].message)

        # forbid 为空对象 -> B45
        model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["2"])],
            constraints=[{"id": "K1", "forbid": {}, "reason": "无"}],
        )
        rep = run([model])
        b45 = issues_with(rep, B45)
        self.assertEqual(len(b45), 1)
        self.assertEqual(b45[0].field, "models[0].constraints[0].forbid")
        self.assertIn("constraints[0].forbid 不能为空对象", b45[0].message)

        # forbid 未知参数名 -> B45
        model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["2"])],
            constraints=[{"id": "K1", "forbid": {"Z": "1"}, "reason": "无"}],
        )
        rep = run([model])
        b45 = issues_with(rep, B45)
        self.assertEqual(len(b45), 1)
        self.assertEqual(b45[0].field, "models[0].constraints[0].forbid")
        self.assertIn(
            "constraints[0].forbid 的参数名/取值不在 parameters 定义内",
            b45[0].message,
        )
        self.assertIn("Z", b45[0].message)

        # forbid 未知取值 -> B45
        model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["2"])],
            constraints=[{"id": "K1", "forbid": {"A": "9"}, "reason": "无"}],
        )
        rep = run([model])
        b45 = issues_with(rep, B45)
        self.assertEqual(len(b45), 1)
        self.assertEqual(b45[0].field, "models[0].constraints[0].forbid")
        self.assertIn("A=9", b45[0].message)

        # 非基本选择无 base_values 合法，完整覆盖后无 issue
        model = combo_model(
            [param("P1", "A", ["1"]), param("P2", "B", ["2"])],
            strength=vocab.STRENGTH_SINGLE,
        )
        rep = run([model], *split([tcov("TCOV-1", ["A=1"]), tcov("TCOV-2", ["B=2"])]))
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 组合：T=2，N=2，C=100%"])


class B46ShapeTests(unittest.TestCase):
    def test_b46_shapes_and_first_equals_partition(self):
        # A values ["1","x=y"], B values ["2"]；"A=x=y" 按第一个 "=" 切成 A -> x=y，合法
        model = combo_model(
            [param("P1", "A", ["1", "x=y"]), param("P2", "B", ["2"])],
            strength=vocab.STRENGTH_SINGLE,
        )
        rep = run(
            [model],
            *split(
                [
                    tcov("TCOV-1", ["A=1"]),
                    tcov("TCOV-2", ["A=x=y"]),
                    tcov("TCOV-3", ["B=2"]),
                ]
            ),
        )
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 组合：T=3，N=3，C=100%"])

        # 元素 "A"（无 =）、"C=1"（未知参数）、"A=9"（非法取值）-> B46
        rep = run(
            [model],
            *split(
                [
                    tcov("TCOV-1", ["A"]),
                    tcov("TCOV-2", ["C=1"]),
                    tcov("TCOV-3", ["A=9"]),
                ]
            ),
        )
        b46 = issues_with(rep, B46)
        for tid, index in (("TCOV-1", 0), ("TCOV-2", 1), ("TCOV-3", 2)):
            matching = [issue for issue in b46 if issue.entry_id == tid]
            self.assertEqual(len(matching), 1)
            issue = matching[0]
            self.assertEqual(issue.file, loader.FILE_CASE)
            self.assertEqual(issue.field, f"coverage_items[{index}].trace_refs")
            self.assertIn("不是合法的「参数名=值」", issue.message)
        unknown = [issue for issue in b46 if issue.entry_id == "TCOV-2"][0]
        self.assertIn("C", unknown.message)
        bad_value = [issue for issue in b46 if issue.entry_id == "TCOV-3"][0]
        self.assertIn("9", bad_value.message)
        # 有 B46 错误也照常输出覆盖率行（E 可构造）
        self.assertEqual(rep.coverage_lines, ["TM-1 组合：T=3，N=3，C=100%"])

        # 同 TCOV "A=1","A=2" -> 参数重名
        dup_model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["2"])],
            strength=vocab.STRENGTH_SINGLE,
        )
        rep = run([dup_model], *split([tcov("TCOV-1", ["A=1", "A=2"])]))
        b46 = issues_with(rep, B46)
        self.assertTrue(
            any(
                issue.entry_id == "TCOV-1"
                and "同一 TCOV 内参数名「A」重复" in issue.message
                for issue in b46
            )
        )

        # 单一选择 2 个元素 -> B46 形状
        rep = run([dup_model], *split([tcov("TCOV-1", ["A=1", "B=2"])]))
        shape = [
            issue
            for issue in issues_with(rep, B46)
            if issue.entry_id == "TCOV-1" and "单一选择" in issue.message
        ]
        self.assertEqual(len(shape), 1)
        self.assertIn("单一选择档的 element_ids 形状不符合", shape[0].message)

        # 成对 2 个同参数 -> B46（重名）；成对 1 个元素 -> B46 形状
        pair_model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["2"])],
            strength=vocab.STRENGTH_PAIR,
        )
        rep = run([pair_model], *split([tcov("TCOV-1", ["A=1", "A=2"])]))
        self.assertTrue(
            any(
                "同一 TCOV 内参数名「A」重复" in issue.message
                for issue in issues_with(rep, B46)
            )
        )
        rep = run([pair_model], *split([tcov("TCOV-1", ["A=1"])]))
        self.assertTrue(
            any(
                "成对档的 element_ids 形状不符合" in issue.message
                for issue in issues_with(rep, B46)
            )
        )

        # 完全组合缺 B -> B46
        full_model = combo_model(
            [param("P1", "A", ["1"]), param("P2", "B", ["2"])],
            strength=vocab.STRENGTH_FULL,
        )
        rep = run([full_model], *split([tcov("TCOV-1", ["A=1"])]))
        self.assertTrue(
            any(
                "完全组合档的 element_ids 形状不符合" in issue.message
                for issue in issues_with(rep, B46)
            )
        )

        # 基本选择 base_values {A:1, B:2}：{A=1,B=3} 1 个非基准合法，多一个非基准 -> B46
        basic_model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["2", "3"])],
            strength=vocab.STRENGTH_BASIC,
            base_values={"A": "1", "B": "2"},
        )
        rep = run(
            [basic_model],
            *split(
                [
                    tcov("TCOV-1", ["A=1", "B=2"]),
                    tcov("TCOV-2", ["A=2", "B=2"]),
                    tcov("TCOV-3", ["A=1", "B=3"]),
                ]
            ),
        )
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 组合：T=3，N=3，C=100%"])
        rep = run([basic_model], *split([tcov("TCOV-1", ["A=2", "B=3"])]))
        self.assertTrue(
            any(
                "基本选择档的 element_ids 形状不符合" in issue.message
                for issue in issues_with(rep, B46)
            )
        )


class B47CoverageTests(unittest.TestCase):
    def test_b47_expected_sets_forbid_and_t(self):
        # 单一选择 E={A=1, A=2, B=1}
        single_model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["1"])],
            strength=vocab.STRENGTH_SINGLE,
        )
        rep = run(
            [single_model],
            *split(
                [
                    tcov("TCOV-1", ["A=1"]),
                    tcov("TCOV-2", ["A=2"]),
                    tcov("TCOV-3", ["B=1"]),
                ]
            ),
        )
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 组合：T=3，N=3，C=100%"])

        # 完全组合 E=A×B；书写顺序不同规范键相同 -> 模型级重复
        full_model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["3", "4"])],
            strength=vocab.STRENGTH_FULL,
        )
        rep = run(
            [full_model],
            *split(
                [
                    tcov("TCOV-1", ["A=1", "B=3"]),
                    tcov("TCOV-2", ["B=3", "A=1"], map_tc_refs=()),
                    tcov("TCOV-3", ["A=1", "B=4"]),
                    tcov("TCOV-4", ["A=2", "B=3"]),
                    tcov("TCOV-5", ["A=2", "B=4"]),
                ]
            ),
        )
        b47 = issues_with(rep, B47)
        duplicates = [issue for issue in b47 if "覆盖项重复" in issue.message]
        self.assertEqual(len(duplicates), 1)
        self.assertEqual(duplicates[0].file, loader.FILE_CASE)
        self.assertEqual(duplicates[0].entry_id, "TM-1")
        self.assertEqual(duplicates[0].field, "coverage_items")
        self.assertIn("A=1、B=3", duplicates[0].message)
        self.assertIn("TCOV-1", duplicates[0].message)
        self.assertIn("TCOV-2", duplicates[0].message)
        self.assertFalse(any("覆盖项缺少" in issue.message for issue in b47))
        self.assertEqual(rep.coverage_lines, ["TM-1 组合：T=4，N=4，C=100%"])

        # 实际键缺 -> 模型级缺少
        rep = run(
            [full_model],
            *split(
                [
                    tcov("TCOV-1", ["A=1", "B=3"]),
                    tcov("TCOV-2", ["A=2", "B=4"]),
                ]
            ),
        )
        missing = [
            issue for issue in issues_with(rep, B47) if "覆盖项缺少" in issue.message
        ]
        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0].file, loader.FILE_CASE)
        self.assertEqual(missing[0].entry_id, "TM-1")
        self.assertEqual(missing[0].field, "coverage_items")
        self.assertIn("A=1、B=4", missing[0].message)
        self.assertIn("A=2、B=3", missing[0].message)

        # 成对 E 为全部跨参数二元对
        pair_model = combo_model(
            [
                param("P1", "A", ["1", "2"]),
                param("P2", "B", ["3"]),
                param("P3", "C", ["4"]),
            ],
            strength=vocab.STRENGTH_PAIR,
        )
        rep = run(
            [pair_model],
            *split(
                [
                    tcov("TCOV-1", ["A=1", "B=3"]),
                    tcov("TCOV-2", ["A=2", "B=3"]),
                    tcov("TCOV-3", ["A=1", "C=4"]),
                    tcov("TCOV-4", ["C=4", "A=2"]),
                    tcov("TCOV-5", ["B=3", "C=4"]),
                ]
            ),
        )
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 组合：T=5，N=5，C=100%"])

        # 基本选择 E=基准 + 各参数非基准变体
        basic_model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["2", "3"])],
            strength=vocab.STRENGTH_BASIC,
            base_values={"A": "1", "B": "2"},
        )
        rep = run(
            [basic_model],
            *split(
                [
                    tcov("TCOV-1", ["A=1", "B=2"]),
                    tcov("TCOV-2", ["B=2", "A=2"]),
                    tcov("TCOV-3", ["A=1", "B=3"]),
                ]
            ),
        )
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.coverage_lines, ["TM-1 组合：T=3，N=3，C=100%"])

        # 可行 TCOV 命中 forbid -> B47（TCOV 级）；其余键照常
        forbid_model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["3", "4"])],
            strength=vocab.STRENGTH_FULL,
            constraints=[
                {"id": "K1", "forbid": {"A": "1", "B": "3"}, "reason": "互斥"},
            ],
        )
        full_pairs = [
            tcov("TCOV-1", ["A=1", "B=3"]),
            tcov("TCOV-2", ["A=1", "B=4"]),
            tcov("TCOV-3", ["A=2", "B=3"]),
            tcov("TCOV-4", ["A=2", "B=4"]),
        ]
        rep = run([forbid_model], *split(full_pairs))
        b47 = issues_with(rep, B47)
        self.assertEqual(len(b47), 1)
        hit = b47[0]
        self.assertEqual(hit.file, loader.FILE_CASE)
        self.assertEqual(hit.entry_id, "TCOV-1")
        self.assertEqual(hit.field, "coverage_items[0].infeasible_reason")
        self.assertIn(
            "组合键 A=1、B=3 命中禁配约束 constraints[0] 但未标为不可行",
            hit.message,
        )
        self.assertEqual(rep.coverage_lines, ["TM-1 组合：T=4，N=4，C=100%"])

        # 不可行 TCOV 命中 forbid -> 通过；T 扣除不可行 TCOV，键仍计入全键集
        rep = run(
            [forbid_model],
            *split(
                [
                    tcov(
                        "TCOV-1",
                        ["A=1", "B=3"],
                        infeasible_reason="两参数互斥不可行",
                        map_tc_refs=(),
                    ),
                    tcov("TCOV-2", ["A=1", "B=4"]),
                    tcov("TCOV-3", ["A=2", "B=3"]),
                    tcov("TCOV-4", ["A=2", "B=4"]),
                ]
            ),
        )
        self.assertEqual(issues_with(rep, B47), [])
        self.assertEqual(rep.coverage_lines, ["TM-1 组合：T=3，N=3，C=100%"])

        # 未命中 forbid 的键标不可行 -> 通过；T 扣两条不可行 TCOV
        rep = run(
            [forbid_model],
            *split(
                [
                    tcov(
                        "TCOV-1",
                        ["A=1", "B=3"],
                        infeasible_reason="两参数互斥不可行",
                        map_tc_refs=(),
                    ),
                    tcov(
                        "TCOV-2",
                        ["A=1", "B=4"],
                        infeasible_reason="其它原因不可行",
                        map_tc_refs=(),
                    ),
                    tcov("TCOV-3", ["A=2", "B=3"]),
                    tcov("TCOV-4", ["A=2", "B=4"]),
                ]
            ),
        )
        self.assertEqual(issues_with(rep, B47), [])
        self.assertEqual(rep.coverage_lines, ["TM-1 组合：T=2，N=2，C=100%"])

        # 同 TCOV 多个约束命中合并为一条，列出全部约束索引
        multi_model = combo_model(
            [param("P1", "A", ["1", "2"]), param("P2", "B", ["3", "4"])],
            strength=vocab.STRENGTH_FULL,
            constraints=[
                {"id": "K1", "forbid": {"A": "1"}, "reason": "一"},
                {"id": "K2", "forbid": {"B": "3"}, "reason": "二"},
            ],
        )
        rep = run([multi_model], *split(full_pairs))
        hits = [
            issue for issue in issues_with(rep, B47) if "命中禁配约束" in issue.message
        ]
        by_entry = {issue.entry_id: issue for issue in hits}
        self.assertEqual(set(by_entry), {"TCOV-1", "TCOV-2", "TCOV-3"})
        self.assertIn("constraints[0]", by_entry["TCOV-1"].message)
        self.assertIn("constraints[1]", by_entry["TCOV-1"].message)
        self.assertIn("constraints[0]", by_entry["TCOV-2"].message)
        self.assertNotIn("constraints[1]", by_entry["TCOV-2"].message)
        self.assertIn("constraints[1]", by_entry["TCOV-3"].message)
        self.assertNotIn("constraints[0]", by_entry["TCOV-3"].message)


class MalformedInputTests(unittest.TestCase):
    def test_combo_malformed_inputs_skip_safely(self):
        good = [param("P1", "A", ["1"])]
        models = [
            "not-an-object",
            combo_model("bad-params", model_id="TM-1"),
            combo_model(["bad-item"], model_id="TM-2"),
            combo_model([param("P1", "A", "not-list")], model_id="TM-3"),
            combo_model(
                good,
                strength=vocab.STRENGTH_BASIC,
                base_values="bad",
                model_id="TM-4",
            ),
            combo_model(
                good,
                strength=vocab.STRENGTH_BASIC,
                base_values={"A": 5},
                model_id="TM-5",
            ),
            combo_model(good, constraints="bad", model_id="TM-6"),
            combo_model(good, constraints=["bad"], model_id="TM-7"),
            combo_model(
                good, constraints=[{"forbid": "bad"}], model_id="TM-8"
            ),
            combo_model(
                good,
                constraints=[{"forbid": []}],
                model_id="TM-9",
            ),
            combo_model(
                good,
                constraints=[{"forbid": {"A": 5}}],
                model_id="TM-10",
            ),
            combo_model(
                [param("P1", "A", ["1", 5])], model_id="TM-11"
            ),
            combo_model(
                [{"id": 5, "name": "A", "values": ["1"]}], model_id="TM-12"
            ),
            combo_model(good, model_id="TM-13"),
        ]
        items = [
            "not-object",
            {"id": "TCOV-1", "infeasible_reason": "", "trace_refs": "bad"},
            {
                "id": "TCOV-2",
                "infeasible_reason": "",
                "trace_refs": [{"tm_ref": "TM-13", "element_ids": None}],
            },
            {
                "id": "TCOV-3",
                "infeasible_reason": "",
                "trace_refs": [
                    {"tm_ref": "TM-13", "element_ids": ["A=1", 5]}
                ],
            },
            {
                "id": "TCOV-4",
                "infeasible_reason": "",
                "trace_refs": [
                    {"tm_ref": "TM-13", "element_ids": ["A=1", {"x": 1}]}
                ],
            },
            {
                "id": "TCOV-5",
                "infeasible_reason": "",
                "trace_refs": [
                    {"tm_ref": "TM-13", "element_ids": "bad"}
                ],
            },
            {
                "id": "TCOV-6",
                "infeasible_reason": "",
                "trace_refs": [5, "bad-ref"],
            },
            {
                "id": "TCOV-7",
                "infeasible_reason": "",
                "trace_refs": [
                    {"tm_ref": "TM-13", "element_ids": ["A=1"]},
                    "bad-ref",
                ],
            },
        ]
        rep = run(models, items, [])
        self.assertIsInstance(rep, report.Report)
        # 仅参数定义可用的模型输出覆盖率行；畸形输入被安全跳过
        lines = rep.coverage_lines
        self.assertEqual(len(lines), 6)
        self.assertEqual(lines[-1], "TM-13 组合：T=1，N=0，C=0%")
        self.assertEqual(lines[0], "TM-6 组合：T=1，N=0，C=0%")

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
        model_combo.run(docs_bad, rep_bad)
        self.assertEqual(rep_bad.issues, [])
        self.assertEqual(rep_bad.coverage_lines, [])

        # coverage_map 非列表不影响覆盖率行
        rep = run(
            [combo_model(good, model_id="TM-13")],
            [tcov("TCOV-1", ["A=1"])[0]],
            "bad-map",
        )
        self.assertIsInstance(rep, report.Report)
        self.assertEqual(rep.coverage_lines, ["TM-13 组合：T=1，N=0，C=0%"])


if __name__ == "__main__":
    unittest.main()
