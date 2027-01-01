#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""编号悬空引用检查（B5，由 tcd.checks.numbering_check 调 numbering-manager）的测试。

    python tests/test-case-design/test_checks_refs.py
"""

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from tcd import loader, report, vocab  # noqa: E402
from tcd.checks import numbering_check  # noqa: E402

F_MODEL = loader.FILE_MODEL
F_CASE = loader.FILE_CASE
F_PROC = loader.FILE_PROC
F_DATA = loader.FILE_DATA
F_ENV = loader.FILE_ENV
F_DECISION = loader.FILE_DECISION


def minimal_docs():
    return {
        F_MODEL: {
            "models": [
                {
                    "id": "TM-1",
                    "english_name": "order_state",
                    "goal": "验证订单状态迁移",
                    "model_form": "状态转移",
                    "risk_level": "中",
                    "strategy": {
                        "techniques": ["状态转移测试"],
                        "note": "覆盖支付与取消两条主路径，检查状态与输出符合预期",
                        "variant": "1-switch",
                    },
                    "states": ["待支付", "已支付"],
                    "events": ["支付"],
                    "transitions": [
                        {
                            "id": "T1",
                            "from": "待支付",
                            "event": "支付",
                            "guard": "",
                            "to": "已支付",
                            "action": "写支付记录",
                            "valid": True,
                        }
                    ],
                }
            ],
            "model_trace": [
                {"basis": "需求第 2 节", "tm_refs": ["TM-1"], "note": ""}
            ],
        },
        F_CASE: {
            "coverage_items": [
                {
                    "id": "TCOV-1",
                    "english_name": "order_paid",
                    "description": "支付后订单进入已支付状态",
                    "technique": "状态转移测试",
                    "variant": "",
                    "trace_refs": [
                        {"tm_ref": "TM-1", "element_ids": ["T1"]}
                    ],
                    "infeasible_reason": "",
                }
            ],
            "cases": [
                {
                    "id": "TC-1",
                    "english_name": "order_pay_ok",
                    "goal": "验证支付后订单状态变为已支付",
                    "preconditions": "订单处于待支付状态",
                    "input": "提交支付请求",
                    "expected": "订单状态显示为已支付",
                    "assertion_layer": "落在输出上",
                    "data_refs": ["DATA-1"],
                    "env_refs": ["ENV-1"],
                    "pre_tc_refs": [],
                }
            ],
            "common_preconditions": "",
            "coverage_map": [{"tcov": "TCOV-1", "tc_refs": ["TC-1"]}],
        },
        F_PROC: {
            "procedures": [
                {
                    "id": "TP-1",
                    "english_name": "order_pay_proc",
                    "goal": "执行支付并核对订单状态",
                    "executor": "脚本",
                    "change_scope": "只读",
                    "startup": "启动订单服务",
                    "ordered_tc_refs": ["TC-1"],
                    "relation": "按顺序执行用例",
                    "stop_and_teardown": "关闭订单服务",
                    "env_refs": ["ENV-1"],
                    "data_refs": ["DATA-1"],
                    "pre_tp_refs": [],
                }
            ]
        },
        F_DATA: {
            "data_items": [
                {
                    "id": "DATA-1",
                    "english_name": "order_data",
                    "description": "订单支付所需的数据规格",
                    "body": "",
                    "reset_requirement": "每个用例前重置订单表",
                }
            ]
        },
        F_ENV: {
            "environment_items": [
                {
                    "id": "ENV-1",
                    "english_name": "order_env",
                    "item_name": "订单服务运行环境",
                    "description": "可启动的订单服务",
                }
            ]
        },
        F_DECISION: {
            "user_decisions": [],
            "model_decisions": [
                {
                    "id": "DEC-1",
                    "step": "第 1 步",
                    "decision": "采用状态转移模型描述订单支付流程",
                    "alternatives": "考虑过只列单条用例，未能覆盖状态迁移",
                    "rationale": "状态迁移是需求的核心行为",
                    "source": "技能定的",
                }
            ],
        },
    }


def write_docs(root, data):
    root = Path(root)
    for name, content in data.items():
        (root / name).write_text(
            json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    cfg = root / "numbering.json"
    if not cfg.exists():
        cfg.write_bytes((SCRIPTS.parent / "numbering.json").read_bytes())


def run_refs(changes=None):
    data = minimal_docs()
    if changes is not None:
        changes(data)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_docs(root, data)
        rep = report.Report()
        numbering_check.run(root, rep)
        return [
            (i.rule, i.file, i.entry_id, i.field, i.message)
            for i in rep.issues
            if i.rule == vocab.RULE_DANGLING_REF
        ]


def set_cases(case_ids, expected_text=None):
    def changes(data):
        template = data[F_CASE]["cases"][0]
        cases = []
        for case_id in case_ids:
            case = copy.deepcopy(template)
            case["id"] = case_id
            cases.append(case)
        data[F_CASE]["cases"] = cases
        if expected_text is not None:
            cases[0]["expected"] = expected_text

    return changes


class RefsTestBase(unittest.TestCase):
    def assert_issue(self, issues, file, entry_id, field, *parts):
        self.assertEqual(len(issues), 1, issues)
        rule, got_file, got_entry, got_field, message = issues[0]
        self.assertEqual(rule, vocab.RULE_DANGLING_REF)
        self.assertEqual(
            (got_file, got_entry, got_field), (file, entry_id, field)
        )
        for part in parts:
            self.assertIn(part, message)
        return message


class DanglingRefTests(RefsTestBase):
    def test_minimal_fixture_has_no_issues(self):
        self.assertEqual(run_refs(), [])

    def test_dangling_refs_in_five_files(self):
        def set_case_input(data):
            data[F_CASE]["cases"][0]["input"] = "按 DATA-9 取"

        message = self.assert_issue(
            run_refs(set_case_input),
            F_CASE,
            "TC-1",
            "cases[0].input",
            "DATA-9",
        )
        self.assertIn("DATA-9", message)

        def set_proc_startup(data):
            data[F_PROC]["procedures"][0]["startup"] = "按 ENV-5 启动"

        self.assert_issue(
            run_refs(set_proc_startup),
            F_PROC,
            "TP-1",
            "procedures[0].startup",
            "ENV-5",
        )

        def set_element_ids(data):
            data[F_CASE]["coverage_items"][0]["trace_refs"][0][
                "element_ids"
            ] = ["TM-2"]

        self.assert_issue(
            run_refs(set_element_ids),
            F_CASE,
            "TCOV-1",
            "coverage_items[0].trace_refs[0].element_ids[0]",
            "TM-2",
        )

        def set_data_description(data):
            data[F_DATA]["data_items"][0]["description"] = "见 TC-7"

        self.assert_issue(
            run_refs(set_data_description),
            F_DATA,
            "DATA-1",
            "data_items[0].description",
            "TC-7",
        )

        def set_model_goal(data):
            data[F_MODEL]["models"][0]["goal"] = "TM-8"

        self.assert_issue(
            run_refs(set_model_goal),
            F_MODEL,
            "TM-1",
            "models[0].goal",
            "TM-8",
        )

        def set_data_refs(data):
            data[F_CASE]["cases"][0]["data_refs"] = ["DATA-2"]

        self.assert_issue(
            run_refs(set_data_refs),
            F_CASE,
            "TC-1",
            "cases[0].data_refs[0]",
            "DATA-2",
        )

        def set_env_description(data):
            data[F_ENV]["environment_items"][0]["description"] = "见 ENV-7"

        self.assert_issue(
            run_refs(set_env_description),
            F_ENV,
            "ENV-1",
            "environment_items[0].description",
            "ENV-7",
        )

    def test_tc5_does_not_match_tc50_and_range_expansion(self):
        ids = ("TC-1", "TC-2", "TC-3", "TC-50")

        issues = run_refs(set_cases(ids, "见 TC-5"))
        self.assert_issue(
            issues, F_CASE, "TC-1", "cases[0].expected", "TC-5"
        )

        self.assertEqual(run_refs(set_cases(ids, "见 TC-50")), [])
        self.assertEqual(run_refs(set_cases(ids, "TC-1 至 TC-3")), [])
        self.assertEqual(run_refs(set_cases(ids, "TC-1～TC-2")), [])
        self.assertEqual(run_refs(set_cases(ids, "TC-1~TC-2")), [])

        self.assert_issue(
            run_refs(set_cases(ids, "TC-1 至 TC-4")),
            F_CASE,
            "TC-1",
            "cases[0].expected",
            "TC-4",
        )

        # 反向区间不展开：只留端点 3 与 1，二者均已定义，不报。
        self.assertEqual(run_refs(set_cases(ids, "TC-3 至 TC-1")), [])

        # 反向区间不展开出未定义的中间号：只定义 TC-1 与 TC-3。
        self.assertEqual(
            run_refs(set_cases(("TC-1", "TC-3", "TC-50"), "TC-3 至 TC-1")),
            [],
        )

        # 区间正向展开会覆盖中间未定义的编号：只定义 TC-1 与 TC-3。
        self.assert_issue(
            run_refs(set_cases(("TC-1", "TC-3", "TC-50"), "TC-1 至 TC-3")),
            F_CASE,
            "TC-1",
            "cases[0].expected",
            "TC-2",
        )

        # 跨度超过 RANGE_SPAN_MAX 不展开：只留端点 1 与 20000。
        issues = run_refs(set_cases(ids, "TC-1 至 TC-20000"))
        self.assert_issue(
            issues, F_CASE, "TC-1", "cases[0].expected", "TC-20000"
        )

    def test_decision_basis_is_exempt_from_b5(self):
        text = "见 TC-99、DATA-99、ENV-99、TP-99、TM-99、TCOV-99、DEC-99。"

        def write_decision_basis(data):
            dec = data[F_DECISION]["model_decisions"][0]
            dec["decision"] = text
            dec["rationale"] = text
            dec["alternatives"] = text

        self.assertEqual(run_refs(write_decision_basis), [])

        def write_same_text_in_case(data):
            data[F_CASE]["cases"][0]["expected"] = text

        issues = run_refs(write_same_text_in_case)
        self.assertEqual(len(issues), 7, issues)
        for issue in issues:
            self.assertEqual(issue[0], vocab.RULE_DANGLING_REF)
            self.assertEqual(
                (issue[1], issue[2], issue[3]),
                (F_CASE, "TC-1", "cases[0].expected"),
            )
        messages = [issue[4] for issue in issues]
        for ref in (
            "TC-99",
            "DATA-99",
            "ENV-99",
            "TP-99",
            "TM-99",
            "TCOV-99",
            "DEC-99",
        ):
            self.assertTrue(
                any(ref in message for message in messages),
                (ref, issues),
            )

    def test_one_issue_per_field_and_number(self):
        def duplicated_in_one_field(data):
            data[F_CASE]["cases"][0]["expected"] = "DATA-9 与 DATA-9"

        issues = run_refs(duplicated_in_one_field)
        self.assert_issue(
            issues, F_CASE, "TC-1", "cases[0].expected", "DATA-9"
        )

        def two_numbers_in_one_field(data):
            data[F_CASE]["cases"][0]["expected"] = "DATA-9 与 ENV-8"

        issues = run_refs(two_numbers_in_one_field)
        self.assertEqual(len(issues), 2, issues)
        self.assertEqual({i[3] for i in issues}, {"cases[0].expected"})
        messages = " ".join(i[4] for i in issues)
        self.assertIn("DATA-9", messages)
        self.assertIn("ENV-8", messages)

        def same_number_in_two_fields(data):
            data[F_CASE]["cases"][0]["input"] = "DATA-9"
            data[F_CASE]["cases"][0]["expected"] = "DATA-9"

        issues = run_refs(same_number_in_two_fields)
        self.assertEqual(len(issues), 2, issues)
        self.assertEqual(
            {i[3] for i in issues},
            {"cases[0].input", "cases[0].expected"},
        )
        for issue in issues:
            self.assertIn("DATA-9", issue[4])

    def test_defined_numbers_normalize_leading_zero(self):
        def defined_with_leading_zero(data):
            data[F_CASE]["cases"][0]["id"] = "TC-01"
            data[F_CASE]["cases"][0]["expected"] = "见 TC-1"

        self.assertEqual(run_refs(defined_with_leading_zero), [])

        def missing_for_leading_zero(data):
            data[F_CASE]["cases"][0]["id"] = "TC-01"
            data[F_CASE]["cases"][0]["expected"] = "见 TC-2"

        self.assert_issue(
            run_refs(missing_for_leading_zero),
            F_CASE,
            "TC-01",
            "cases[0].expected",
            "TC-2",
        )

    def test_refs_only_scan_string_values_not_keys(self):
        def unknown_key_with_ref(data):
            data[F_CASE]["cases"][0]["note_TC-9"] = "普通文本"

        self.assertEqual(run_refs(unknown_key_with_ref), [])

        def value_with_ref(data):
            data[F_CASE]["cases"][0]["note"] = "见 TC-9"

        self.assert_issue(
            run_refs(value_with_ref),
            F_CASE,
            "TC-1",
            "cases[0].note",
            "TC-9",
        )

    def test_huge_digit_text_does_not_crash(self):
        huge = "9" * 5000

        # 五份文件里的超长数字文本跳过、不崩、不误报。
        def huge_text(data):
            data[F_CASE]["cases"][0]["expected"] = "见 TC-" + huge

        self.assertEqual(run_refs(huge_text), [])

        # 超长数字的条目 id 不崩；同一字段里的正常悬空编号仍报。
        def huge_case_id(data):
            data[F_CASE]["cases"][0]["id"] = "TC-" + huge
            data[F_CASE]["cases"][0]["expected"] = "见 TC-1"
            data[F_CASE]["coverage_map"][0]["tc_refs"] = []
            data[F_PROC]["procedures"][0]["ordered_tc_refs"] = []

        issues = run_refs(huge_case_id)
        self.assertEqual(len(issues), 1, issues)
        self.assertEqual(
            issues[0][0], vocab.RULE_DANGLING_REF
        )
        self.assertEqual(issues[0][3], "cases[0].expected")
        self.assertIn("TC-1", issues[0][4])

        # Decision Basis.json 豁免 B5；其超长数字 id 不崩。
        def huge_decision_id(data):
            data[F_DECISION]["model_decisions"][0]["id"] = "DEC-" + huge
            data[F_DECISION]["model_decisions"][0]["rationale"] = (
                "见 DEC-" + huge
            )

        self.assertEqual(run_refs(huge_decision_id), [])


if __name__ == "__main__":
    unittest.main()
