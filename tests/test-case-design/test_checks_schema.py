#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.schema 与 tcd.loader.iter_string_fields 的测试。

    python tests/test-case-design/test_checks_schema.py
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
from tcd.checks import numbering_check, schema  # noqa: E402

F_MODEL = loader.FILE_MODEL
F_CASE = loader.FILE_CASE
F_PROC = loader.FILE_PROC
F_DATA = loader.FILE_DATA
F_ENV = loader.FILE_ENV
F_DECISION = loader.FILE_DECISION


def state_model():
    return {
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


def decision_table_model():
    return {
        "id": "TM-1",
        "english_name": "discount_rules",
        "goal": "验证折扣判定规则",
        "model_form": "判定表",
        "strategy": {
            "techniques": ["判定表测试"],
            "note": "按条件桩与动作桩逐条核对判定结果",
            "variant": "",
        },
        "condition_stubs": [
            {"id": "C1", "name": "是否会员", "values": ["是", "否"]}
        ],
        "action_stubs": [{"id": "A1", "name": "给出折扣"}],
        "rules": [
            {
                "id": "R1",
                "conditions": {"C1": "是"},
                "actions": {"A1": "九折"},
                "infeasible_reason": "",
                "merged_note": "",
            }
        ],
    }


def tree_model():
    return {
        "id": "TM-1",
        "english_name": "shipping_tree",
        "goal": "验证运费计算分支",
        "model_form": "分类树",
        "risk_level": "低",
        "strategy": {
            "techniques": ["分类树方法"],
            "note": "按重量与地区两个因素逐层划分，核对叶子结果",
            "variant": "最小化",
        },
        "tree": {
            "id": "N1",
            "label": "订单重量",
            "children": [
                {"id": "N2", "label": "轻件", "children": []}
            ],
        },
    }


def equivalence_model():
    return {
        "id": "TM-1",
        "english_name": "age_groups",
        "goal": "验证年龄分段判定",
        "model_form": "等价类",
        "strategy": {
            "techniques": ["等价类划分"],
            "note": "按有效与无效两类分别选取代表值，核对判定结果",
            "variant": "",
        },
        "classes": [
            {
                "id": "E1",
                "stage": "输入处理",
                "group": "年龄",
                "kind": "有效",
                "condition": "年龄在 18 到 60 之间",
            }
        ],
    }


def combination_model():
    return {
        "id": "TM-1",
        "english_name": "browser_os_combo",
        "goal": "验证浏览器与系统的组合",
        "model_form": "组合",
        "risk_level": "中",
        "strength": "完全组合",
        "strategy": {
            "techniques": ["组合测试"],
            "note": "枚举参数取值并核对全部组合的运行结果",
            "variant": "",
        },
        "parameters": [
            {"id": "P1", "name": "浏览器", "values": ["A", "B"]}
        ],
        "constraints": [
            {"id": "K1", "forbid": {"浏览器": "A"}, "reason": "该组合不在支持范围"}
        ],
    }


def boundary_model():
    return {
        "id": "TM-1",
        "english_name": "amount_boundary",
        "goal": "验证金额上下边界",
        "model_form": "边界值",
        "strategy": {
            "techniques": ["边界值分析"],
            "note": "取最小值、最大值与越界值，核对金额校验结果",
            "variant": "",
        },
        "boundary_method": "二值边界",
        "classes": [
            {
                "id": "BC1",
                "name": "金额",
                "min": 0,
                "max": 100,
                "step": 1,
                "param": "金额",
            }
        ],
        "boundaries": [
            {"id": "B1", "class_id": "BC1", "side": "lower", "value": 0}
        ],
    }


def scenario_model():
    return {
        "id": "TM-1",
        "english_name": "checkout_flow",
        "goal": "验证下单到支付的主场景",
        "model_form": "场景",
        "strategy": {
            "techniques": ["场景测试"],
            "note": "按参与者与步骤串联完整流程，核对每一步的结果",
            "variant": "",
        },
        "actors": [{"id": "AC1", "name": "顾客"}],
        "steps": [{"id": "S1", "actor": "AC1", "action": "提交订单"}],
        "scenarios": [
            {
                "id": "SC1",
                "kind": "主场景",
                "title": "正常下单",
                "step_ids": ["S1"],
            }
        ],
    }


def invalid_form_model(form="状态转换"):
    return {
        "id": "TM-1",
        "english_name": "order_state",
        "goal": "验证状态迁移",
        "model_form": form,
        "strategy": {
            "techniques": ["状态转移测试"],
            "note": "覆盖主要迁移路径，核对状态与输出结果",
            "variant": "1-switch",
        },
    }


def make_decision(decision_id, source="技能定的"):
    return {
        "id": decision_id,
        "step": "第 1 步",
        "decision": "采用状态转移模型描述订单支付流程",
        "alternatives": "考虑过只列单条用例，未能覆盖状态迁移",
        "rationale": "状态迁移是需求的核心行为",
        "source": source,
    }


def minimal_docs():
    return {
        F_MODEL: {
            "models": [state_model()],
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
            "model_decisions": [make_decision("DEC-1")],
        },
    }


def model_docs(model):
    data = minimal_docs()
    data[F_MODEL]["models"] = [model]
    return data


def write_docs(root, data=None):
    if data is None:
        data = minimal_docs()
    root = Path(root)
    for name, content in data.items():
        (root / name).write_text(
            json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    cfg = root / "numbering.json"
    if not cfg.exists():
        cfg.write_bytes((SCRIPTS.parent / "numbering.json").read_bytes())


def run_schema(data=None):
    if data is None:
        data = minimal_docs()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_docs(root, data)
        docs = loader.load(root)
        rep = report.Report()
        schema.run(docs, rep)
        return [
            (i.rule, i.file, i.entry_id, i.field, i.message)
            for i in rep.issues
        ]


def run_numbering(data=None, rule=None):
    if data is None:
        data = minimal_docs()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_docs(root, data)
        rep = report.Report()
        numbering_check.run(root, rep)
        return [
            (i.rule, i.file, i.entry_id, i.field, i.message)
            for i in rep.issues
            if rule is None or i.rule == rule
        ]


def loaded_docs(data=None):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_docs(root, data)
        return loader.load(root)


def where(issues, rule=None, field=None):
    return [
        i
        for i in issues
        if (rule is None or i[0] == rule) and (field is None or i[3] == field)
    ]


class SchemaTestBase(unittest.TestCase):
    def assert_one(self, issues, rule, file, entry_id, field, *parts):
        self.assertEqual(len(issues), 1, issues)
        got = issues[0]
        self.assertEqual(
            (got[0], got[1], got[2], got[3]),
            (rule, file, entry_id, field),
            got,
        )
        for part in parts:
            self.assertIn(part, got[4])
        return got[4]


class MinimalAndTopLevelTests(SchemaTestBase):
    def test_minimal_valid_docs_have_no_issues(self):
        self.assertEqual(run_schema(), [])

    def test_top_level_whitelist_missing_unknown_and_non_object(self):
        data = minimal_docs()
        data[F_MODEL]["extra"] = 1
        self.assert_one(
            run_schema(data),
            "B1",
            F_MODEL,
            "",
            "extra",
            "顶层有未知字段「extra」",
        )

        data = minimal_docs()
        del data[F_PROC]["procedures"]
        self.assert_one(
            run_schema(data),
            "B1",
            F_PROC,
            "",
            "procedures",
            "顶层缺少必填字段「procedures」",
        )

        for bad in ([], "not an object"):
            data = minimal_docs()
            data[F_ENV] = bad
            self.assert_one(
                run_schema(data), "B1", F_ENV, "", "", "顶层必须是 JSON 对象"
            )

        data = minimal_docs()
        data[F_DATA] = "not an object"
        self.assert_one(
            run_schema(data), "B1", F_DATA, "", "", "顶层必须是 JSON 对象"
        )

        # 顶层非对象时不因对象规则继续报错，也不崩溃。
        self.assertEqual(len(run_schema(data)), 1)

        # 顶层值类型不符只报 B4，跳过该字段的深层检查。
        data = minimal_docs()
        data[F_MODEL]["models"] = {}
        self.assert_one(
            run_schema(data),
            "B4",
            F_MODEL,
            "",
            "models",
            "期望 array，实际 object",
        )


class ObjectFieldTests(SchemaTestBase):
    def test_unknown_and_missing_object_fields(self):
        data = minimal_docs()
        data[F_PROC]["procedures"][0]["stop_condition"] = "x"
        self.assert_one(
            run_schema(data),
            "B2",
            F_PROC,
            "TP-1",
            "procedures[0].stop_condition",
            "未知字段「stop_condition」",
        )

        data = minimal_docs()
        data[F_CASE]["coverage_map"][0]["english_name"] = "x"
        self.assert_one(
            run_schema(data),
            "B2",
            F_CASE,
            "",
            "coverage_map[0].english_name",
            "未知字段「english_name」",
        )

        data = minimal_docs()
        del data[F_CASE]["cases"][0]["expected"]
        self.assert_one(
            run_schema(data),
            "B3",
            F_CASE,
            "TC-1",
            "cases[0].expected",
            "缺少必填字段「expected」",
        )

        data = minimal_docs()
        del data[F_DATA]["data_items"][0]["body"]
        self.assert_one(
            run_schema(data),
            "B3",
            F_DATA,
            "DATA-1",
            "data_items[0].body",
            "缺少必填字段「body」",
        )

        data = minimal_docs()
        data[F_CASE]["coverage_map"] = ["bad"]
        self.assert_one(
            run_schema(data),
            "B4",
            F_CASE,
            "",
            "coverage_map[0]",
            "期望 object，实际 string",
        )

        data = minimal_docs()
        del data[F_MODEL]["model_trace"][0]["basis"]
        self.assert_one(
            run_schema(data),
            "B3",
            F_MODEL,
            "",
            "model_trace[0].basis",
            "缺少必填字段「basis」",
        )

    def test_field_types_and_bool_is_not_number(self):
        data = minimal_docs()
        data[F_CASE]["coverage_items"][0]["target_value"] = "5"
        self.assert_one(
            run_schema(data),
            "B4",
            F_CASE,
            "TCOV-1",
            "coverage_items[0].target_value",
            "期望 number，实际 string",
        )

        data = minimal_docs()
        data[F_CASE]["coverage_items"][0]["target_value"] = None
        self.assert_one(
            run_schema(data),
            "B4",
            F_CASE,
            "TCOV-1",
            "coverage_items[0].target_value",
            "期望 number，实际 null",
        )

        data = minimal_docs()
        data[F_MODEL]["models"][0]["transitions"][0]["valid"] = "true"
        self.assert_one(
            run_schema(data),
            "B4",
            F_MODEL,
            "TM-1",
            "models[0].transitions[0].valid",
            "期望 boolean，实际 string",
        )

        data = minimal_docs()
        model = boundary_model()
        model["classes"][0]["min"] = True
        data[F_MODEL]["models"] = [model]
        self.assert_one(
            run_schema(data),
            "B4",
            F_MODEL,
            "TM-1",
            "models[0].classes[0].min",
            "期望 number，实际 boolean",
        )

        data = minimal_docs()
        data[F_CASE]["cases"][0]["data_refs"] = ["DATA-1", 2]
        self.assert_one(
            run_schema(data),
            "B4",
            F_CASE,
            "TC-1",
            "cases[0].data_refs[1]",
            "期望 string，实际 number",
        )

        data = minimal_docs()
        data[F_CASE]["coverage_items"][0]["trace_refs"] = ["TM-1"]
        issues = run_schema(data)
        self.assert_one(
            issues,
            "B4",
            F_CASE,
            "TCOV-1",
            "coverage_items[0].trace_refs[0]",
            "期望 object，实际 string",
        )
        self.assertFalse(
            any(i[3].startswith("coverage_items[0].trace_refs[0].") for i in issues)
        )

        data = minimal_docs()
        data[F_MODEL]["models"][0]["strategy"] = "x"
        issues = run_schema(data)
        self.assert_one(
            issues,
            "B4",
            F_MODEL,
            "TM-1",
            "models[0].strategy",
            "期望 object，实际 string",
        )
        self.assertFalse(any("strategy." in i[3] for i in issues))

    def test_non_empty_text_fields_and_model_inner_ids(self):
        data = minimal_docs()
        data[F_MODEL]["models"][0]["goal"] = "  "
        self.assert_one(
            run_schema(data),
            "B8",
            F_MODEL,
            "TM-1",
            "models[0].goal",
            "不能为空",
        )

        data = minimal_docs()
        data[F_MODEL]["models"][0]["strategy"]["note"] = ""
        self.assert_one(
            run_schema(data),
            "B8",
            F_MODEL,
            "TM-1",
            "models[0].strategy.note",
            "不能为空",
        )

        data = minimal_docs()
        data[F_MODEL]["models"][0]["transitions"][0]["id"] = ""
        issues = run_schema(data)
        self.assert_one(
            issues,
            "B8",
            F_MODEL,
            "TM-1",
            "models[0].transitions[0].id",
            "不能为空",
        )
        self.assertEqual(where(issues, rule="B28"), [])

        data = minimal_docs()
        data[F_MODEL]["models"] = [decision_table_model()]
        data[F_MODEL]["models"][0]["rules"][0]["id"] = ""
        self.assert_one(
            run_schema(data),
            "B8",
            F_MODEL,
            "TM-1",
            "models[0].rules[0].id",
            "不能为空",
        )

        data = minimal_docs()
        data[F_MODEL]["models"] = [tree_model()]
        data[F_MODEL]["models"][0]["tree"]["children"][0]["id"] = ""
        self.assert_one(
            run_schema(data),
            "B8",
            F_MODEL,
            "TM-1",
            "models[0].tree.children[0].id",
            "不能为空",
        )

        data = minimal_docs()
        data[F_MODEL]["models"] = [boundary_model()]
        data[F_MODEL]["models"][0]["boundaries"][0]["id"] = ""
        self.assert_one(
            run_schema(data),
            "B8",
            F_MODEL,
            "TM-1",
            "models[0].boundaries[0].id",
            "不能为空",
        )

        data = minimal_docs()
        data[F_DECISION]["model_decisions"][0]["alternatives"] = " "
        self.assert_one(
            run_schema(data),
            "B8",
            F_DECISION,
            "DEC-1",
            "model_decisions[0].alternatives",
            "不能为空",
        )

        data = minimal_docs()
        data[F_DECISION]["model_decisions"][0]["alternatives"] = ""
        issues = run_schema(data)
        self.assert_one(
            issues,
            "B8",
            F_DECISION,
            "DEC-1",
            "model_decisions[0].alternatives",
            "不能为空",
        )
        self.assertEqual(where(issues, rule="B13"), [])

        # 允许空串的字段与归其它规则的字段，schema.run 不报错。
        data = minimal_docs()
        data[F_DECISION]["model_decisions"][0]["step"] = ""
        self.assertEqual(run_schema(data), [])

        data = minimal_docs()
        data[F_MODEL]["model_trace"][0]["note"] = ""
        data[F_MODEL]["models"][0]["transitions"][0]["guard"] = ""
        data[F_DATA]["data_items"][0]["body"] = ""
        self.assertEqual(run_schema(data), [])

        data = minimal_docs()
        data[F_MODEL]["models"] = [decision_table_model()]
        self.assertEqual(run_schema(data), [])

    def test_enums_strict_full_equality(self):
        data = minimal_docs()
        data[F_PROC]["procedures"][0]["executor"] = "脚本（说明）"
        self.assert_one(
            run_schema(data),
            "B9",
            F_PROC,
            "TP-1",
            "procedures[0].executor",
            "脚本（说明）",
            "脚本、控制器、子代理",
        )

        data = minimal_docs()
        data[F_PROC]["procedures"][0]["change_scope"] = "只读 "
        self.assert_one(
            run_schema(data),
            "B9",
            F_PROC,
            "TP-1",
            "procedures[0].change_scope",
            "只读、会写",
        )

        data = minimal_docs()
        data[F_CASE]["cases"][0]["assertion_layer"] = "落在输出上。"
        self.assert_one(
            run_schema(data),
            "B9",
            F_CASE,
            "TC-1",
            "cases[0].assertion_layer",
            "落在输出上、要读执行过程",
        )

        data = minimal_docs()
        data[F_CASE]["coverage_items"][0]["technique"] = "错误技术"
        self.assert_one(
            run_schema(data),
            "B9",
            F_CASE,
            "TCOV-1",
            "coverage_items[0].technique",
            "状态转移测试",
        )

        data = minimal_docs()
        data[F_MODEL]["models"] = [invalid_form_model("状态转换")]
        issues = run_schema(data)
        self.assertEqual([i[0] for i in issues], ["B9"])
        self.assertIn("model_form 的值「状态转换」不合法", issues[0][4])
        self.assertIn("状态转移、判定表、分类树、等价类、组合、边界值、场景", issues[0][4])

        data = minimal_docs()
        model = boundary_model()
        model["boundary_method"] = "二值"
        data[F_MODEL]["models"] = [model]
        self.assert_one(
            run_schema(data),
            "B9",
            F_MODEL,
            "TM-1",
            "models[0].boundary_method",
            "二值边界、三值边界",
        )

        data = minimal_docs()
        model = boundary_model()
        model["boundaries"][0]["side"] = "Lower"
        data[F_MODEL]["models"] = [model]
        self.assert_one(
            run_schema(data),
            "B9",
            F_MODEL,
            "TM-1",
            "models[0].boundaries[0].side",
            "lower、upper",
        )

        data = minimal_docs()
        model = equivalence_model()
        model["classes"][0]["stage"] = "阶段"
        model["classes"][0]["kind"] = "边界"
        data[F_MODEL]["models"] = [model]
        issues = run_schema(data)
        self.assertEqual(
            sorted(i[3] for i in issues),
            ["models[0].classes[0].kind", "models[0].classes[0].stage"],
        )
        self.assertTrue(all(i[0] == "B9" for i in issues))

        data = minimal_docs()
        model = scenario_model()
        model["scenarios"][0]["kind"] = "异常场景"
        data[F_MODEL]["models"] = [model]
        self.assert_one(
            run_schema(data),
            "B9",
            F_MODEL,
            "TM-1",
            "models[0].scenarios[0].kind",
            "主场景、备选场景",
        )

        data = minimal_docs()
        data[F_DECISION]["model_decisions"][0]["source"] = "用户"
        self.assert_one(
            run_schema(data),
            "B9",
            F_DECISION,
            "DEC-1",
            "model_decisions[0].source",
            "用户给的、技能定的、从测试项推的",
        )

    def test_risk_level_conditional_and_whitelist(self):
        for builder in (state_model, tree_model, combination_model):
            data = minimal_docs()
            model = builder()
            del model["risk_level"]
            data[F_MODEL]["models"] = [model]
            issues = run_schema(data)
            self.assertEqual(len(issues), 1, (builder.__name__, issues))
            rule, file, entry, field, msg = issues[0]
            self.assertEqual((rule, file, entry, field), (
                "B10", F_MODEL, "TM-1", "models[0].risk_level"
            ))
            self.assertIn("必须写 risk_level", msg)
            self.assertIn(model["model_form"], msg)

        for builder in (state_model, tree_model, combination_model):
            data = minimal_docs()
            model = builder()
            model["risk_level"] = "很高"
            data[F_MODEL]["models"] = [model]
            self.assert_one(
                run_schema(data),
                "B10",
                F_MODEL,
                "TM-1",
                "models[0].risk_level",
                "risk_level 只能是：高、中、低",
            )

        for builder in (
            decision_table_model,
            equivalence_model,
            boundary_model,
            scenario_model,
        ):
            data = minimal_docs()
            model = builder()
            model["risk_level"] = "高"
            data[F_MODEL]["models"] = [model]
            issues = run_schema(data)
            self.assert_one(
                issues,
                "B2",
                F_MODEL,
                "TM-1",
                "models[0].risk_level",
                "未知字段「risk_level」",
            )
            self.assertEqual(where(issues, rule="B10"), [])

        data = minimal_docs()
        data[F_MODEL]["models"] = [invalid_form_model()]
        issues = run_schema(data)
        self.assertEqual([i[0] for i in issues], ["B9"])
        self.assertEqual(where(issues, rule="B2"), [])
        self.assertEqual(where(issues, rule="B10"), [])

    def test_strategy_techniques_and_variants(self):
        model = state_model()
        model["strategy"]["techniques"] = []
        issues = run_schema(model_docs(model))
        self.assert_one(
            issues,
            "B11",
            F_MODEL,
            "TM-1",
            "models[0].strategy.techniques",
            "必须是恰好一个技术全称的单元素数组",
        )

        model = state_model()
        model["strategy"]["techniques"] = ["判定表测试"]
        self.assert_one(
            run_schema(model_docs(model)),
            "B11",
            F_MODEL,
            "TM-1",
            "models[0].strategy.techniques",
            "应为「状态转移测试」，实际是「判定表测试」",
        )

        model = state_model()
        model["strategy"]["techniques"] = ["状态转移测试", "组合测试"]
        self.assert_one(
            run_schema(model_docs(model)),
            "B11",
            F_MODEL,
            "TM-1",
            "models[0].strategy.techniques",
            "单元素数组",
        )

        model = state_model()
        model["strategy"]["techniques"] = [1]
        issues = run_schema(model_docs(model))
        self.assert_one(
            issues,
            "B4",
            F_MODEL,
            "TM-1",
            "models[0].strategy.techniques[0]",
            "期望 string，实际 number",
        )
        self.assertEqual(where(issues, rule="B11"), [])

        model = state_model()
        model["strategy"]["required_coverage"] = "x"
        self.assert_one(
            run_schema(model_docs(model)),
            "B2",
            F_MODEL,
            "TM-1",
            "models[0].strategy.required_coverage",
            "未知字段「required_coverage」",
        )

        for bad in ("N-switch", "1-switchx"):
            model = state_model()
            model["strategy"]["variant"] = bad
            self.assert_one(
                run_schema(model_docs(model)),
                "B12",
                F_MODEL,
                "TM-1",
                "models[0].strategy.variant",
                "状态转移模型",
            )

        model = tree_model()
        model["strategy"]["variant"] = "全状态"
        self.assert_one(
            run_schema(model_docs(model)),
            "B12",
            F_MODEL,
            "TM-1",
            "models[0].strategy.variant",
            "最小化、最大化",
        )

        model = decision_table_model()
        model["strategy"]["variant"] = "0-switch"
        self.assert_one(
            run_schema(model_docs(model)),
            "B12",
            F_MODEL,
            "TM-1",
            "models[0].strategy.variant",
            '必须是空串 ""',
        )

        model = combination_model()
        model["strategy"]["variant"] = "成对"
        self.assert_one(
            run_schema(model_docs(model)),
            "B12",
            F_MODEL,
            "TM-1",
            "models[0].strategy.variant",
            '组合模型的 strategy.variant 必须是空串 ""',
        )

        model = combination_model()
        model["strength"] = "成对测试"
        self.assert_one(
            run_schema(model_docs(model)),
            "B12",
            F_MODEL,
            "TM-1",
            "models[0].strength",
            "strength 只能是：完全组合、成对、单一选择、基本选择",
        )

        # 合法档位与可选 base_values 不报。
        model = state_model()
        model["strategy"]["variant"] = "2-switch"
        self.assertEqual(run_schema(model_docs(model)), [])

        model = tree_model()
        model["strategy"]["variant"] = "最小化"
        self.assertEqual(run_schema(model_docs(model)), [])

        model = combination_model()
        model["strength"] = "完全组合"
        model["strategy"]["variant"] = ""
        self.assertNotIn("base_values", model)
        self.assertEqual(run_schema(model_docs(model)), [])

        # model_form 非法时只查 len == 1，不比对技术名。
        model = invalid_form_model()
        model["strategy"]["techniques"] = []
        issues = run_schema(model_docs(model))
        self.assertEqual(sorted(i[0] for i in issues), ["B11", "B9"])
        self.assert_one(
            where(issues, rule="B11"),
            "B11",
            F_MODEL,
            "TM-1",
            "models[0].strategy.techniques",
            "单元素数组",
        )

        model = invalid_form_model()
        model["strategy"]["techniques"] = ["判定表测试"]
        issues = run_schema(model_docs(model))
        self.assertEqual([i[0] for i in issues], ["B9"])

        # model_form 非法且 techniques 唯一元素非字符串：B4 报错不崩。
        model = invalid_form_model()
        model["strategy"]["techniques"] = [1]
        issues = run_schema(model_docs(model))
        self.assert_one(
            where(issues, rule="B4"),
            "B4",
            F_MODEL,
            "TM-1",
            "models[0].strategy.techniques[0]",
            "期望 string，实际 number",
        )
        self.assertEqual(where(issues, rule="B11"), [])
        self.assertEqual(sorted(i[0] for i in issues), ["B4", "B9"])

    def test_model_form_whitelists(self):
        for builder in (
            state_model,
            decision_table_model,
            tree_model,
            equivalence_model,
            combination_model,
            boundary_model,
            scenario_model,
        ):
            self.assertEqual(
                run_schema(model_docs(builder())), [], builder.__name__
            )

        model = state_model()
        model["tree"] = {"id": "N1", "label": "x", "children": []}
        self.assert_one(
            run_schema(model_docs(model)),
            "B2",
            F_MODEL,
            "TM-1",
            "models[0].tree",
            "未知字段「tree」",
        )

        model = equivalence_model()
        model["events"] = ["e1"]
        self.assert_one(
            run_schema(model_docs(model)),
            "B2",
            F_MODEL,
            "TM-1",
            "models[0].events",
            "未知字段「events」",
        )

        model = combination_model()
        model["boundary_method"] = "二值边界"
        self.assert_one(
            run_schema(model_docs(model)),
            "B2",
            F_MODEL,
            "TM-1",
            "models[0].boundary_method",
            "未知字段「boundary_method」",
        )

        model = decision_table_model()
        model["rules"][0]["infeasible"] = "x"
        self.assert_one(
            run_schema(model_docs(model)),
            "B2",
            F_MODEL,
            "TM-1",
            "models[0].rules[0].infeasible",
            "未知字段「infeasible」",
        )

        model = equivalence_model()
        model["classes"][0]["param"] = "x"
        self.assert_one(
            run_schema(model_docs(model)),
            "B2",
            F_MODEL,
            "TM-1",
            "models[0].classes[0].param",
            "未知字段「param」",
        )

        model = boundary_model()
        model["classes"][0]["group"] = "x"
        self.assert_one(
            run_schema(model_docs(model)),
            "B2",
            F_MODEL,
            "TM-1",
            "models[0].classes[0].group",
            "未知字段「group」",
        )

        model = tree_model()
        model["tree"]["extra"] = 1
        self.assert_one(
            run_schema(model_docs(model)),
            "B2",
            F_MODEL,
            "TM-1",
            "models[0].tree.extra",
            "未知字段「extra」",
        )

        model = tree_model()
        model["tree"]["children"][0]["extra"] = 1
        self.assert_one(
            run_schema(model_docs(model)),
            "B2",
            F_MODEL,
            "TM-1",
            "models[0].tree.children[0].extra",
            "未知字段「extra」",
        )

        model = tree_model()
        model["tree"]["children"] = [1]
        self.assert_one(
            run_schema(model_docs(model)),
            "B4",
            F_MODEL,
            "TM-1",
            "models[0].tree.children[0]",
            "期望 object，实际 number",
        )

        model = tree_model()
        model["tree"]["children"][0]["children"] = [
            {"id": "N3", "label": "重件", "children": [], "extra": 1}
        ]
        self.assert_one(
            run_schema(model_docs(model)),
            "B2",
            F_MODEL,
            "TM-1",
            "models[0].tree.children[0].children[0].extra",
            "未知字段「extra」",
        )

    def test_entry_id_format_duplicates_and_english_names(self):
        data = minimal_docs()
        data[F_CASE]["cases"][0]["id"] = ""
        issues = run_numbering(data)
        self.assert_one(
            where(issues, rule="B28"), "B28", F_CASE, "", "cases[0].id", "id「」不符合"
        )
        self.assertEqual(where(issues, rule="B8"), [])

        data = minimal_docs()
        data[F_CASE]["cases"][0]["id"] = "TC-01"
        self.assert_one(
            run_numbering(data, rule="B28"),
            "B28",
            F_CASE,
            "TC-01",
            "cases[0].id",
            "id「TC-01」不符合",
            "TC-",
        )

        for bad in ("TC-0", "TC-abc"):
            data = minimal_docs()
            data[F_CASE]["cases"][0]["id"] = bad
            self.assert_one(
                run_numbering(data, rule="B28"),
                "B28",
                F_CASE,
                bad,
                "cases[0].id",
                f"id「{bad}」不符合",
            )

        data = minimal_docs()
        data[F_MODEL]["models"][0]["id"] = "TM-1x"
        self.assert_one(
            run_numbering(data, rule="B28"),
            "B28",
            F_MODEL,
            "TM-1x",
            "models[0].id",
            "id「TM-1x」不符合",
            "TM-",
        )

        data = minimal_docs()
        data[F_DECISION]["model_decisions"][0]["id"] = "DEC-01"
        issues = run_numbering(data)
        self.assert_one(
            where(issues, rule="B28"),
            "B28",
            F_DECISION,
            "DEC-01",
            "model_decisions[0].id",
            "id「DEC-01」不符合",
            "DEC-",
        )

        data = minimal_docs()
        data[F_CASE]["cases"].append(copy.deepcopy(data[F_CASE]["cases"][0]))
        issues = run_numbering(data)
        dup = where(issues, rule="B6")
        self.assertEqual(len(dup), 1, issues)
        rule, file, entry, field, msg = dup[0]
        self.assertEqual((rule, file, entry, field), (
            "B6", F_CASE, "TC-1", "cases[1]"
        ))
        self.assertIn("TC-1", msg)
        self.assertIn("2", msg)
        self.assertIn(f"{F_CASE} cases[0]", msg)
        self.assertIn(f"{F_CASE} cases[1]", msg)

        data = minimal_docs()
        data[F_DECISION]["user_decisions"] = [
            make_decision("DEC-1", source="用户给的")
        ]
        issues = run_numbering(data)
        dup = where(issues, rule="B6")
        self.assertEqual(len(dup), 1, issues)
        rule, file, entry, field, msg = dup[0]
        self.assertEqual((rule, file, entry, field), (
            "B6", F_DECISION, "DEC-1", "model_decisions[0]"
        ))
        self.assertIn(f"{F_DECISION} user_decisions[0]", msg)
        self.assertIn(f"{F_DECISION} model_decisions[0]", msg)

        data = minimal_docs()
        data[F_CASE]["cases"][0]["english_name"] = "Bad"
        self.assert_one(
            run_schema(data),
            "B7",
            F_CASE,
            "TC-1",
            "cases[0].english_name",
            "english_name「Bad」不符合",
            "^[a-z][a-z0-9_]*$",
        )

        data = minimal_docs()
        data[F_CASE]["cases"][0]["english_name"] = "tc_1_x"
        self.assertEqual(run_schema(data), [])

        data = minimal_docs()
        data[F_CASE]["cases"][0]["english_name"] = ""
        issues = run_schema(data)
        self.assert_one(
            issues,
            "B7",
            F_CASE,
            "TC-1",
            "cases[0].english_name",
            "english_name「」不符合",
        )
        self.assertEqual(where(issues, rule="B8"), [])

        data = minimal_docs()
        second = copy.deepcopy(data[F_CASE]["cases"][0])
        second["id"] = "TC-2"
        data[F_CASE]["cases"].append(second)
        issues = run_schema(data)
        b7 = where(issues, rule="B7")
        self.assertEqual(len(b7), 1, issues)
        rule, file, entry, field, msg = b7[0]
        self.assertEqual((rule, file, entry, field), (
            "B7", F_CASE, "TC-2", "cases[1].english_name"
        ))
        self.assertIn("在 cases 中重复", msg)
        self.assertIn("首次见于 cases[0]", msg)

        data = minimal_docs()
        data[F_PROC]["procedures"][0]["english_name"] = "order_pay_ok"
        self.assertEqual(run_schema(data), [])

    def test_dec_contiguity(self):
        data = minimal_docs()
        data[F_DECISION]["model_decisions"] = [
            make_decision("DEC-1"),
            make_decision("DEC-3"),
        ]
        issues = run_numbering(data)
        b29 = where(issues, rule="B29")
        self.assertEqual(len(b29), 1, issues)
        self.assertEqual(
            b29[0][:4],
            ("B29", F_DECISION, "", "user_decisions/model_decisions"),
        )
        self.assertIn("DEC-2", b29[0][4])

        data = minimal_docs()
        data[F_DECISION]["model_decisions"] = [
            make_decision("DEC-1"),
            make_decision("DEC-2"),
            make_decision("DEC-4"),
        ]
        b29 = where(run_numbering(data), rule="B29")
        self.assertEqual(len(b29), 1)
        self.assertIn("DEC-3", b29[0][4])

        # 重复 DEC 由 B6 报，补零 DEC 由 B28 报，不混进 B29 连号规则。
        data = minimal_docs()
        data[F_DECISION]["model_decisions"] = [
            make_decision("DEC-1"),
            make_decision("DEC-1"),
        ]
        issues = run_numbering(data)
        self.assertEqual(where(issues, rule="B29"), [])
        self.assertEqual(len(where(issues, rule="B6")), 1)

        data = minimal_docs()
        data[F_DECISION]["model_decisions"] = [make_decision("DEC-01")]
        issues = run_numbering(data)
        self.assertEqual(where(issues, rule="B29"), [])
        self.assertEqual(len(where(issues, rule="B28")), 1)

        data = minimal_docs()
        data[F_DECISION]["user_decisions"] = []
        data[F_DECISION]["model_decisions"] = []
        self.assertEqual(run_numbering(data), [])

        data = minimal_docs()
        data[F_DECISION]["user_decisions"] = [
            make_decision("DEC-1", source="用户给的")
        ]
        data[F_DECISION]["model_decisions"] = [make_decision("DEC-2")]
        issues = run_numbering(data)
        self.assertEqual(issues, [])

    def test_huge_digit_id_does_not_crash(self):
        data = minimal_docs()
        data[F_DECISION]["model_decisions"][0]["id"] = "DEC-" + "9" * 5000
        issues = run_numbering(data)
        # 正则形制合法不误报 B28，超 int 位数上限跳过数字转换而不崩溃。
        self.assertEqual(where(issues, rule="B28"), [])
        self.assertIsInstance(issues, list)

    def test_malformed_shapes_do_not_crash(self):
        data = minimal_docs()
        data[F_MODEL]["models"] = [
            1,
            None,
            "x",
            {
                "id": "TM-1",
                "english_name": "malformed_state",
                "goal": "验证异常形态",
                "model_form": "状态转移",
                "risk_level": 5,
                "strategy": "bad",
                "states": {},
                "events": [1],
                "transitions": [None],
            },
            {
                "id": "TM-2",
                "english_name": "malformed_tree",
                "goal": "验证异常形态",
                "model_form": "分类树",
                "risk_level": "低",
                "strategy": [],
                "tree": "x",
            },
            {
                "id": "TM-3",
                "english_name": "malformed_table",
                "goal": "验证异常形态",
                "model_form": "判定表",
                "strategy": {"techniques": "x", "note": 5, "variant": 1},
                "condition_stubs": [1],
                "action_stubs": {},
                "rules": "x",
            },
        ]
        data[F_CASE]["cases"] = [None, {"id": "TC-1"}, 3]
        data[F_CASE]["coverage_items"] = [
            {"id": "TCOV-1", "trace_refs": "x"}
        ]
        data[F_CASE]["coverage_map"] = [None]
        data[F_DATA]["data_items"] = [{"body": 123, "description": 5}]
        data[F_ENV]["environment_items"] = "x"
        data[F_DECISION]["user_decisions"] = [{"id": 1}, None]
        data[F_DECISION]["model_decisions"] = [
            {
                "id": "DEC-1",
                "step": 5,
                "decision": None,
                "alternatives": [],
                "rationale": {},
                "source": 1,
            }
        ]
        data[F_PROC] = []
        issues = run_schema(data)
        self.assertTrue(any(i[0] == "B1" for i in issues))


class IterStringFieldsTests(unittest.TestCase):
    def test_iter_string_fields_paths_entry_ids_and_keys(self):
        docs = loaded_docs()
        tuples = list(loader.iter_string_fields(docs))
        index = {(t[0], t[1]): t for t in tuples}
        self.assertEqual(
            index[(F_CASE, "cases[0].input")],
            (F_CASE, "cases[0].input", "提交支付请求", "TC-1"),
        )
        self.assertEqual(
            index[(F_MODEL, "models[0].strategy.note")],
            (
                F_MODEL,
                "models[0].strategy.note",
                "覆盖支付与取消两条主路径，检查状态与输出符合预期",
                "TM-1",
            ),
        )
        self.assertEqual(
            index[(F_CASE, "coverage_items[0].trace_refs[0].tm_ref")],
            (
                F_CASE,
                "coverage_items[0].trace_refs[0].tm_ref",
                "TM-1",
                "TCOV-1",
            ),
        )
        self.assertEqual(
            index[(F_MODEL, "models[0].transitions[0].action")],
            (
                F_MODEL,
                "models[0].transitions[0].action",
                "写支付记录",
                "TM-1",
            ),
        )
        self.assertEqual(
            index[(F_MODEL, "model_trace[0].basis")][3], ""
        )
        self.assertEqual(
            index[(F_MODEL, "model_trace[0].tm_refs[0]")][3], ""
        )
        self.assertEqual(index[(F_CASE, "coverage_map[0].tcov")][3], "")
        self.assertEqual(
            index[(F_CASE, "common_preconditions")],
            (F_CASE, "common_preconditions", "", ""),
        )
        self.assertNotIn("T1", {t[3] for t in tuples})
        self.assertEqual(
            list(dict.fromkeys(t[0] for t in tuples)),
            list(loader.SIX_FILES),
        )

        keyed = list(loader.iter_string_fields(docs, include_keys=True))
        k_index = {(t[0], t[1]): t for t in keyed}
        self.assertEqual(
            k_index[(F_CASE, "cases[0].<input>")],
            (F_CASE, "cases[0].<input>", "input", "TC-1"),
        )
        self.assertEqual(
            k_index[(F_MODEL, "<models>")],
            (F_MODEL, "<models>", "models", ""),
        )
        self.assertEqual(
            k_index[(F_MODEL, "models[0].<id>")],
            (F_MODEL, "models[0].<id>", "id", "TM-1"),
        )
        self.assertEqual(
            k_index[(F_MODEL, "models[0].transitions[0].<id>")],
            (F_MODEL, "models[0].transitions[0].<id>", "id", "TM-1"),
        )
        self.assertLess(
            keyed.index(k_index[(F_CASE, "cases[0].<input>")]),
            keyed.index(index[(F_CASE, "cases[0].input")]),
        )
        self.assertGreater(len(keyed), len(tuples))

        subset = list(
            loader.iter_string_fields(docs, [F_ENV, F_CASE, "不存在.json"])
        )
        self.assertEqual(
            list(dict.fromkeys(t[0] for t in subset)), [F_ENV, F_CASE]
        )
        self.assertEqual(subset[0][0], F_ENV)
        self.assertEqual(list(loader.iter_string_fields(docs, [])), [])

        data = minimal_docs()
        data[F_DATA] = ["x", {"a": "b"}]
        data[F_ENV] = "top"
        docs = loaded_docs(data)
        out = list(loader.iter_string_fields(docs, [F_DATA, F_ENV]))
        self.assertIn((F_DATA, "[0]", "x", ""), out)
        self.assertIn((F_DATA, "[1].a", "b", ""), out)
        self.assertIn((F_ENV, "", "top", ""), out)

        # 只有 (文件名, 数组名) 都在 _ENTRY_SOURCES 里的数组才取条目 id。
        data = minimal_docs()
        data[F_DATA]["cases"] = [{"id": "TC-1", "input": "x"}]
        docs = loaded_docs(data)
        out = list(loader.iter_string_fields(docs, [F_DATA]))
        self.assertIn((F_DATA, "cases[0].input", "x", ""), out)
        self.assertIn((F_DATA, "cases[0].id", "TC-1", ""), out)

        docs = loaded_docs()
        before = json.dumps(docs.data, ensure_ascii=False, sort_keys=True)
        list(loader.iter_string_fields(docs, include_keys=True))
        after = json.dumps(docs.data, ensure_ascii=False, sort_keys=True)
        self.assertEqual(before, after)


class PublicSpecTableTests(unittest.TestCase):
    def test_public_spec_tables_follow_design(self):
        self.assertEqual(
            schema.Field._fields,
            ("name", "type", "required", "non_empty", "enum"),
        )
        self.assertEqual(set(schema.TOP_LEVEL), set(loader.SIX_FILES))
        self.assertEqual(
            schema.TOP_LEVEL[F_MODEL], ("models", "model_trace")
        )
        self.assertEqual(
            schema.TOP_LEVEL[F_CASE],
            ("coverage_items", "cases", "common_preconditions", "coverage_map"),
        )
        self.assertEqual(schema.TOP_LEVEL[F_PROC], ("procedures",))
        self.assertEqual(schema.TOP_LEVEL[F_DATA], ("data_items",))
        self.assertEqual(schema.TOP_LEVEL[F_ENV], ("environment_items",))
        self.assertEqual(
            schema.TOP_LEVEL[F_DECISION],
            ("user_decisions", "model_decisions"),
        )

        self.assertEqual(
            [f.name for f in schema.MODEL_COMMON_FIELDS],
            ["id", "english_name", "goal", "model_form", "strategy"],
        )
        common = {f.name: f for f in schema.MODEL_COMMON_FIELDS}
        self.assertTrue(common["goal"].non_empty)
        self.assertIs(common["model_form"].enum, vocab.MODEL_FORMS)
        self.assertEqual(common["strategy"].type, "object")

        self.assertEqual(
            set(schema.MODEL_FORM_FIELDS), set(vocab.MODEL_FORMS)
        )
        for form in vocab.RISK_FORMS:
            fields = {f.name: f for f in schema.MODEL_FORM_FIELDS[form]}
            self.assertTrue(fields["risk_level"].required)
            self.assertIs(fields["risk_level"].enum, vocab.RISK_LEVELS)
        for form in set(vocab.MODEL_FORMS) - set(vocab.RISK_FORMS):
            names = [f.name for f in schema.MODEL_FORM_FIELDS[form]]
            self.assertNotIn("risk_level", names)
        combination = {
            f.name: f for f in schema.MODEL_FORM_FIELDS["组合"]
        }
        self.assertEqual(
            combination["strength"],
            schema.Field("strength", "string", True, False, vocab.STRENGTHS),
        )
        self.assertEqual(
            combination["base_values"],
            schema.Field("base_values", "object", False, False, None),
        )

        expected_objects = {
            "strategy",
            "model_trace",
            "coverage_items",
            "trace_refs",
            "cases",
            "coverage_map",
            "procedures",
            "data_items",
            "environment_items",
            "decisions",
            "transitions",
            "condition_stubs",
            "action_stubs",
            "rules",
            "tree_node",
            "equiv_classes",
            "parameters",
            "constraints",
            "boundary_classes",
            "boundaries",
            "actors",
            "steps",
            "scenarios",
        }
        self.assertEqual(set(schema.OBJECT_FIELDS), expected_objects)

        cov = {f.name: f for f in schema.OBJECT_FIELDS["coverage_items"]}
        self.assertEqual(cov["target_value"], schema.Field(
            "target_value", "number", False, False, None
        ))
        self.assertFalse(cov["infeasible_reason"].non_empty)
        self.assertIsNone(cov["infeasible_reason"].enum)
        self.assertIs(cov["technique"].enum, vocab.TECHNIQUES)
        self.assertFalse(cov["variant"].non_empty)

        dec = {f.name: f for f in schema.OBJECT_FIELDS["decisions"]}
        self.assertTrue(dec["alternatives"].non_empty)
        self.assertFalse(dec["step"].non_empty)
        self.assertIs(dec["source"].enum, vocab.DEC_SOURCES)

        trans = {f.name: f for f in schema.OBJECT_FIELDS["transitions"]}
        self.assertTrue(trans["id"].non_empty)
        self.assertFalse(trans["guard"].non_empty)
        self.assertTrue(trans["action"].non_empty)
        self.assertEqual(trans["valid"].type, "boolean")

        rules = {f.name: f for f in schema.OBJECT_FIELDS["rules"]}
        self.assertFalse(rules["infeasible_reason"].non_empty)
        self.assertFalse(rules["merged_note"].non_empty)

        tree = {f.name: f for f in schema.OBJECT_FIELDS["tree_node"]}
        self.assertEqual(
            set(tree), {"id", "label", "children"}
        )
        self.assertTrue(tree["id"].non_empty)

        data_items = {
            f.name: f for f in schema.OBJECT_FIELDS["data_items"]
        }
        self.assertFalse(data_items["body"].non_empty)

        boundary_classes = {
            f.name: f for f in schema.OBJECT_FIELDS["boundary_classes"]
        }
        self.assertEqual(
            set(boundary_classes),
            {"id", "name", "min", "max", "step", "param"},
        )
        self.assertEqual(boundary_classes["min"].type, "number")
        self.assertIsNone(boundary_classes["min"].enum)


if __name__ == "__main__":
    unittest.main()
