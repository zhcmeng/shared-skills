#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.prepare（prep-review 材料生成）的测试。

    python tests/test-case-design/test_prepare.py
"""

import atexit
import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Optional

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from tcd import loader, prepare, vocab  # noqa: E402

MODEL_FILE = "Test Model Specification.json"
CASE_FILE = "Test Case Specification.json"
PROC_FILE = "Test Procedure Specification.json"
DATA_FILE = "Test Data Requirements.json"
ENV_FILE = "Test Environment Requirements.json"
DECISION_FILE = "Decision Basis.json"
NON_BMP = chr(0x1F600)


class ReviewConstantsTests(unittest.TestCase):
    def test_file_name_and_heading_constants(self):
        self.assertEqual(vocab.SHARED_MD, "shared.md")
        self.assertEqual(vocab.WARN_TXT, "warn.txt")
        self.assertEqual(vocab.RULES_TXT, "rules.txt")
        self.assertEqual(vocab.OVERALL_BRIEF_MD, "overall-brief.md")
        self.assertEqual(vocab.TABLE_A_MD, "table-a.md")
        self.assertEqual(vocab.USER_SUMMARY_MD, "user-summary.md")
        self.assertEqual(vocab.BRIEF_MD_TEMPLATE, "brief-{}.md")
        self.assertEqual(vocab.REPORT_MD_TEMPLATE, "report-{}.md")
        self.assertEqual(vocab.REPORT_OVERALL_MD, "report-overall.md")
        self.assertEqual(vocab.GROUP_COUNT, 8)
        self.assertEqual(vocab.BRIEF_KEYS_HEADING, "## reconcile 应审键清单")
        self.assertEqual(vocab.CHECKED_HEADING, "## 已核对条目")
        self.assertEqual(vocab.EMPTY_LIST_MARK, "（无）")
        self.assertEqual(vocab.REPORT_BLOCK_LABELS,
                         ("判据", "条目", "覆盖项", "字段", "问题与依据", "改法要点", "关联条目"))
        self.assertEqual(vocab.TABLE_A_NOTE, "某组未报某条目 ≠ 该组主张其合格")
        self.assertEqual(vocab.UNSTRUCTURED_LABEL, "未结构化解析")
        self.assertEqual(vocab.CRITERIA_TOTAL_HEADING, "## 总则")
        self.assertEqual(vocab.CRITERIA_GROUP_PREFIX, "## 判据组 ")
        self.assertEqual(vocab.CRITERIA_OVERALL_HEADING, "## 整体审查判据")
        self.assertEqual(vocab.REVIEW_DIR_PREFIX, "tcd-review-")
        self.assertEqual(vocab.REVIEW_DIR_HASH_LEN, 12)
        self.assertIs(vocab.MODEL_FORM_ORDER, vocab.MODEL_FORMS)

    def test_nswitch_text_regex_matches_sentences_only(self):
        self.assertIsNotNone(vocab.N_SWITCH_TEXT_RE.search("订正 DEC-4：档位改为 2-switch"))
        self.assertIsNotNone(vocab.N_SWITCH_TEXT_RE.search("12-switch"))
        self.assertIsNone(vocab.N_SWITCH_TEXT_RE.search("0-switch"))
        self.assertIsNone(vocab.N_SWITCH_TEXT_RE.search("x2-switch"))
        self.assertIsNone(vocab.N_SWITCH_TEXT_RE.search("2-switchx"))


WARN_ISSUE = {
    "file": "Test Data Requirements.json",
    "entry_id": "DATA-1",
    "field": "data_refs",
    "rule": "W1",
    "level": "warn",
    "message": "data_refs 字段未引用（文本是否提及见对照材料）",
}
HARD_BOUNDARY_SNIPPET = "只读六个 JSON、测试依据、brief 附件、派单给出的源码与报告路径"


def write_json(path: Path, data) -> None:
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def make_review_root(tmp: Path) -> Path:
    """写六份 JSON 的最小合法夹具（含非 BMP 字符的 TC-1 input）。"""
    root = Path(tmp)
    root.mkdir(parents=True, exist_ok=True)
    write_json(
        root / MODEL_FILE,
        {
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
                        "variant": "全状态",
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
                        },
                        {
                            "id": "T2",
                            "from": "已支付",
                            "event": "支付",
                            "guard": "",
                            "to": "已支付",
                            "action": "记录重复支付",
                            "valid": True,
                        },
                    ],
                }
            ],
            "model_trace": [
                {"basis": "需求第 2 节", "tm_refs": ["TM-1"], "note": ""}
            ],
        },
    )
    write_json(
        root / CASE_FILE,
        {
            "coverage_items": [
                {
                    "id": "TCOV-1",
                    "english_name": "order_waiting",
                    "description": "待支付状态是订单支付流转的起点",
                    "technique": "状态转移测试",
                    "variant": "全状态",
                    "trace_refs": [
                        {"tm_ref": "TM-1", "element_ids": ["待支付"]}
                    ],
                    "infeasible_reason": "",
                },
                {
                    "id": "TCOV-2",
                    "english_name": "order_paid",
                    "description": "支付后订单进入已支付状态",
                    "technique": "状态转移测试",
                    "variant": "全状态",
                    "trace_refs": [
                        {"tm_ref": "TM-1", "element_ids": ["已支付"]}
                    ],
                    "infeasible_reason": "",
                },
            ],
            "cases": [
                {
                    "id": "TC-1",
                    "english_name": "order_pay_ok",
                    "goal": "验证支付后订单状态变为已支付",
                    "preconditions": "处于待支付",
                    "input": "提交支付 --dry-run " + NON_BMP,
                    "expected": "退出码 0",
                    "assertion_layer": "落在输出上",
                    "data_refs": ["DATA-1"],
                    "env_refs": ["ENV-1"],
                    "pre_tc_refs": [],
                }
            ],
            "common_preconditions": "",
            "coverage_map": [
                {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-2", "tc_refs": ["TC-1"]},
            ],
        },
    )
    write_json(
        root / PROC_FILE,
        {
            "procedures": [
                {
                    "id": "TP-1",
                    "english_name": "order_pay_proc",
                    "goal": "执行支付并核对订单状态",
                    "executor": "脚本",
                    "change_scope": "只读",
                    "startup": "启动服务",
                    "ordered_tc_refs": ["TC-1"],
                    "relation": "顺序执行",
                    "stop_and_teardown": "关闭订单服务",
                    "env_refs": ["ENV-1"],
                    "data_refs": ["DATA-1"],
                    "pre_tp_refs": [],
                }
            ]
        },
    )
    write_json(
        root / DATA_FILE,
        {
            "data_items": [
                {
                    "id": "DATA-1",
                    "english_name": "order_data",
                    "description": "订单支付所需的数据规格",
                    "body": "",
                    "reset_requirement": "每个用例前重置",
                }
            ]
        },
    )
    write_json(
        root / ENV_FILE,
        {
            "environment_items": [
                {
                    "id": "ENV-1",
                    "english_name": "order_env",
                    "item_name": "订单服务",
                    "description": "可启动的订单服务",
                }
            ]
        },
    )
    write_json(
        root / DECISION_FILE,
        {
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
    )
    cfg = root / "numbering.json"
    if not cfg.exists():
        cfg.write_bytes((SCRIPTS.parent / "numbering.json").read_bytes())
    return root


_MODULE_TMP: Optional[tempfile.TemporaryDirectory] = None


def _temp_dir(directory: Optional[Path] = None) -> Path:
    """返回可用的临时目录；未给出时用模块级 TemporaryDirectory（退出清理）。"""
    global _MODULE_TMP
    if directory is not None:
        return Path(directory)
    if _MODULE_TMP is None:
        _MODULE_TMP = tempfile.TemporaryDirectory(prefix="tcd-prepare-test-")
        atexit.register(_MODULE_TMP.cleanup)
    return Path(_MODULE_TMP.name)


def tmp_basis_file(directory: Optional[Path] = None) -> Path:
    base = _temp_dir(directory)
    base.mkdir(parents=True, exist_ok=True)
    path = base / "basis-1.txt"
    path.write_text("依据文件第一行\n", encoding="utf-8")
    return path


def tmp_mech_report(issues, directory: Optional[Path] = None) -> Path:
    base = _temp_dir(directory)
    base.mkdir(parents=True, exist_ok=True)
    path = base / "mech-report.json"
    path.write_text(
        json.dumps({"issues": issues}, ensure_ascii=False),
        encoding="utf-8",
    )
    return path


def make_request(root: Path, out: Path, **overrides) -> prepare.PrepReviewRequest:
    inputs = out.parent / (out.name + "-inputs")
    inputs.mkdir(parents=True, exist_ok=True)
    basis = tmp_basis_file(inputs)
    kwargs = dict(
        root=root,
        out_dir=out,
        basis=(basis,),
        sources=(),
        user_summary=None,
        mech_report=tmp_mech_report([], inputs),
        baseline_diff=None,
    )
    kwargs.update(overrides)
    return prepare.PrepReviewRequest(**kwargs)


def run_prep(request) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = prepare.cmd_prep_review(request)
    return code, buf.getvalue()


def section_between(text: str, start: str, end: Optional[str] = None) -> str:
    """取 text 中 start 标题行之后到 end 标题行（或文件末）之前的正文。"""
    lines = text.splitlines()
    if start not in lines:
        raise AssertionError("缺少标题：" + start)
    begin = lines.index(start)
    stop = len(lines)
    if end is not None:
        for index in range(begin + 1, len(lines)):
            if lines[index] == end:
                stop = index
                break
    return "\n".join(lines[begin + 1:stop])


def _section(text: str, heading: str, next_prefix: str = "### ") -> str:
    """取 heading 独立行之后到下一个以 next_prefix 开头的行之前的正文。"""
    lines = text.splitlines()
    if heading not in lines:
        raise AssertionError("缺少标题：" + heading)
    begin = lines.index(heading)
    stop = len(lines)
    for index in range(begin + 1, len(lines)):
        if lines[index].startswith(next_prefix):
            stop = index
            break
    return "\n".join(lines[begin + 1:stop])


def make_docs(
    models=None,
    tcovs=None,
    cases=None,
    procs=None,
    data=None,
    env=None,
    user_decs=None,
    model_decs=None,
    coverage_map=None,
) -> loader.Docs:
    data_map = {
        loader.FILE_MODEL: {"models": models or []},
        loader.FILE_CASE: {
            "coverage_items": tcovs or [],
            "cases": cases or [],
            "common_preconditions": "",
            "coverage_map": coverage_map or [],
        },
        loader.FILE_PROC: {"procedures": procs or []},
        loader.FILE_DATA: {"data_items": data or []},
        loader.FILE_ENV: {"environment_items": env or []},
        loader.FILE_DECISION: {
            "user_decisions": user_decs or [],
            "model_decisions": model_decs or [],
        },
    }
    return loader.Docs(
        Path("."),
        data_map,
        {name: True for name in loader.SIX_FILES},
        [],
    )


class ReviewDirTests(unittest.TestCase):
    def test_review_dir_is_stable_absolute_and_does_not_create(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        first = prepare.review_dir(root)
        second = prepare.review_dir(root / ".")
        self.assertEqual(first, second)
        self.assertTrue(first.name.startswith("tcd-review-"))
        self.assertEqual(len(first.name), len("tcd-review-") + 12)
        self.assertRegex(first.name[len("tcd-review-"):], r"^[0-9a-f]{12}$")
        self.assertEqual(first.parent, Path(tempfile.gettempdir()))
        self.assertFalse(first.exists())


class CriteriaTests(unittest.TestCase):
    def test_load_real_criteria_sections(self):
        data = prepare._load_criteria()
        self.assertIn("## 总则", data["总则"])
        for n in range(1, 9):
            self.assertTrue(
                data[f"判据组 {n}"].startswith(f"## 判据组 {n}：")
            )
        self.assertIn("## 整体审查判据", data["整体审查判据"])
        self.assertNotIn("## 判据组 2：", data["判据组 1"])

    def test_missing_or_duplicate_section_raises_input_error(self):
        real = prepare.CRITERIA_PATH.read_text(encoding="utf-8")
        missing = re.sub(
            r"(?ms)^## 判据组 2：.*?(?=^## |\Z)", "", real
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "criteria.md"
            path.write_text(missing, encoding="utf-8")
            with self.assertRaises(loader.InputError):
                prepare._load_criteria(path)
            duplicate = real + "\n## 总则\n\n重复的总则\n"
            path.write_text(duplicate, encoding="utf-8")
            with self.assertRaises(loader.InputError):
                prepare._load_criteria(path)


class ExpandTests(unittest.TestCase):
    def setUp(self):
        self.state_model = {
            "id": "TM-1",
            "model_form": "状态转移",
            "strategy": {
                "techniques": ["状态转移测试"],
                "note": "note",
                "variant": "全转移",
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

    def test_state_transition_expansion(self):
        text = prepare._expand_element(self.state_model, "T1")
        self.assertIn("from=待支付", text)
        self.assertIn("event=支付", text)
        self.assertIn("to=已支付", text)
        self.assertIn("valid=true", text)
        full_state = dict(
            self.state_model,
            strategy={
                "techniques": ["状态转移测试"],
                "note": "note",
                "variant": "全状态",
            },
        )
        self.assertEqual(
            prepare._expand_element(full_state, "待支付"), "状态「待支付」"
        )
        self.assertIn(
            "未找到转换", prepare._expand_element(self.state_model, "T9")
        )
        non_bool = dict(
            self.state_model,
            transitions=[dict(self.state_model["transitions"][0], valid="是")],
        )
        text = prepare._expand_element(non_bool, "T1")
        self.assertIn("valid=（非布尔值）", text)
        self.assertNotIn("valid=None", text)
        missing = dict(
            self.state_model,
            transitions=[
                {
                    key: value
                    for key, value in self.state_model["transitions"][0].items()
                    if key != "valid"
                }
            ],
        )
        self.assertIn(
            "valid=（非布尔值）", prepare._expand_element(missing, "T1")
        )

    def test_decision_table_expansion(self):
        model = {
            "id": "TM-2",
            "model_form": "判定表",
            "strategy": {
                "techniques": ["判定表测试"],
                "note": "note",
                "variant": "",
            },
            "condition_stubs": [
                {"id": "C1", "name": "客户等级", "values": ["普通", "VIP"]}
            ],
            "action_stubs": [{"id": "A1", "name": "给折扣"}],
            "rules": [
                {
                    "id": "R1",
                    "conditions": {"C1": "VIP"},
                    "actions": {"A1": "Y"},
                    "infeasible_reason": "该组合不成立",
                    "merged_note": "",
                }
            ],
        }
        text = prepare._expand_element(model, "R1")
        self.assertIn("条件[", text)
        self.assertIn("动作[", text)
        self.assertIn("infeasible_reason=", text)
        self.assertIn("merged_note=", text)
        self.assertIn("VIP", text)
        self.assertIn("条件元组=(", text)
        self.assertIn("未找到规则", prepare._expand_element(model, "R9"))

    def test_classification_tree_expansion(self):
        model = {
            "id": "TM-3",
            "model_form": "分类树",
            "strategy": {
                "techniques": ["分类树方法"],
                "note": "note",
                "variant": "最小化",
            },
            "risk_level": "中",
            "tree": {
                "id": "ROOT",
                "label": "订单",
                "children": [
                    {
                        "id": "C1",
                        "label": "新客",
                        "children": [
                            {"id": "L1", "label": "首单", "children": []},
                            {"id": "L2", "label": "复购", "children": []},
                        ],
                    }
                ],
            },
        }
        text = prepare._expand_element(model, "L1")
        self.assertIn("ROOT(", text)
        self.assertIn("首单", text)
        self.assertIn("新客", text)
        self.assertIn("未找到节点", prepare._expand_element(model, "NOPE"))

    def test_equivalence_class_expansion(self):
        model = {
            "id": "TM-4",
            "model_form": "等价类",
            "strategy": {
                "techniques": ["等价类划分"],
                "note": "note",
                "variant": "",
            },
            "classes": [
                {
                    "id": "EQ-1",
                    "stage": "输入处理",
                    "group": "金额",
                    "kind": "有效",
                    "condition": "金额 > 0",
                }
            ],
        }
        text = prepare._expand_element(model, "EQ-1")
        self.assertIn("有效", text)
        self.assertIn("输入处理", text)
        self.assertIn("金额 > 0", text)
        self.assertIn("未找到等价类", prepare._expand_element(model, "EQ-9"))

    def test_combination_expansion(self):
        model = {
            "id": "TM-5",
            "model_form": "组合",
            "strategy": {
                "techniques": ["组合测试"],
                "note": "note",
                "variant": "",
            },
            "strength": "成对",
            "risk_level": "高",
            "parameters": [
                {"id": "P1", "name": "A", "values": ["x", "y"]},
                {"id": "P2", "name": "B", "values": ["p", "q"]},
            ],
            "constraints": [],
        }
        self.assertEqual(prepare._expand_element(model, "A=x"), "A=x")
        tcov = {
            "id": "TCOV-1",
            "technique": "组合测试",
            "variant": "成对",
            "description": "组合覆盖项",
            "trace_refs": [
                {"tm_ref": "TM-5", "element_ids": ["A=x", "B=p"]}
            ],
            "infeasible_reason": "",
        }
        ctx = prepare._build_context(make_docs(models=[model], tcovs=[tcov]))
        text = "\n".join(prepare._expand_tcov(ctx, tcov))
        self.assertIn("A=x", text)
        self.assertIn("B=p", text)

    def test_boundary_expansion_with_decimal_points_and_target(self):
        model = {
            "id": "TM-6",
            "model_form": "边界值",
            "strategy": {
                "techniques": ["边界值分析"],
                "note": "note",
                "variant": "",
            },
            "boundary_method": "三值边界",
            "classes": [
                {
                    "id": "CL-1",
                    "name": "金额区间",
                    "min": 0.1,
                    "max": 0.3,
                    "step": 0.1,
                    "param": "金额",
                }
            ],
            "boundaries": [
                {"id": "B1", "class_id": "CL-1", "side": "lower", "value": 0.1},
                {"id": "B2", "class_id": "CL-1", "side": "upper", "value": 0.3},
            ],
        }
        text = prepare._expand_element(model, "B1")
        self.assertIn("点值集={0.0, 0.1, 0.2}", text)
        self.assertNotIn("0.30000000000000004", text)
        self.assertIn(
            "点值集={0.2, 0.3, 0.4}",
            prepare._expand_element(model, "B2"),
        )
        self.assertIn("未找到边界", prepare._expand_element(model, "B9"))

        tcov = {
            "id": "TCOV-1",
            "technique": "边界值分析",
            "variant": "",
            "description": "金额下界",
            "trace_refs": [{"tm_ref": "TM-6", "element_ids": ["B1"]}],
            "infeasible_reason": "",
            "target_value": 0.2,
        }
        ctx = prepare._build_context(make_docs(models=[model], tcovs=[tcov]))
        expanded = "\n".join(prepare._expand_tcov(ctx, tcov))
        self.assertIn("0.0", expanded)
        self.assertIn("target_value=0.2", expanded)

    def test_scenario_expansion(self):
        model = {
            "id": "TM-7",
            "model_form": "场景",
            "strategy": {
                "techniques": ["场景测试"],
                "note": "note",
                "variant": "",
            },
            "actors": [{"id": "ACT-1", "name": "用户"}],
            "steps": [{"id": "S1", "actor": "ACT-1", "action": "提交订单"}],
            "scenarios": [
                {
                    "id": "SC-1",
                    "kind": "主场景",
                    "title": "下单",
                    "step_ids": ["S1"],
                }
            ],
        }
        text = prepare._expand_element(model, "SC-1")
        self.assertIn("用户", text)
        self.assertIn("提交订单", text)
        self.assertIn("主场景", text)
        self.assertIn("未找到场景", prepare._expand_element(model, "SC-9"))

    def test_expand_models_lists_models_and_tcovs(self):
        tcov = {
            "id": "TCOV-1",
            "technique": "状态转移测试",
            "variant": "全状态",
            "description": "待支付",
            "trace_refs": [{"tm_ref": "TM-1", "element_ids": ["待支付"]}],
            "infeasible_reason": "",
        }
        ctx = prepare._build_context(
            make_docs(models=[self.state_model], tcovs=[tcov])
        )
        text = "\n".join(prepare._expand_models(ctx))
        self.assertIn("TM-1", text)
        self.assertIn("TCOV-1", text)
        self.assertIn("待支付", text)


class PrepHappyPathTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.root = make_review_root(self.tmp / "root")
        self.out = self.tmp / "out"
        self.out.mkdir()
        (self.out / vocab.RULES_TXT).write_text("规则占位\n", encoding="utf-8")
        self.basis = tmp_basis_file(self.tmp)
        self.mech_report = tmp_mech_report([WARN_ISSUE], self.tmp)
        self.user_summary = self.tmp / "user-summary-src.md"
        self.user_summary.write_text("用户摘要正文\n", encoding="utf-8")
        self.sources = self.tmp / "src"
        self.sources.mkdir()
        self.request = prepare.PrepReviewRequest(
            root=self.root,
            out_dir=self.out,
            basis=(self.basis,),
            sources=(self.sources,),
            user_summary=self.user_summary,
            mech_report=self.mech_report,
            baseline_diff=None,
        )

    def test_generates_all_materials_and_preserves_others(self):
        (self.out / "ledger.md").write_text("台账占位\n", encoding="utf-8")
        (self.out / "report-1.md").write_text("报告占位\n", encoding="utf-8")
        code, out = run_prep(self.request)
        self.assertEqual(code, 0, out)
        self.assertIn("已生成审核材料", out)

        names = [
            vocab.SHARED_MD,
            vocab.WARN_TXT,
            vocab.OVERALL_BRIEF_MD,
            vocab.USER_SUMMARY_MD,
        ] + [
            vocab.BRIEF_MD_TEMPLATE.format(n)
            for n in range(1, vocab.GROUP_COUNT + 1)
        ]
        for name in names:
            self.assertTrue((self.out / name).is_file(), name)

        self.assertEqual(
            (self.out / "ledger.md").read_text(encoding="utf-8"), "台账占位\n"
        )
        self.assertEqual(
            (self.out / "report-1.md").read_text(encoding="utf-8"), "报告占位\n"
        )
        self.assertEqual(
            (self.out / vocab.RULES_TXT).read_text(encoding="utf-8"),
            "规则占位\n",
        )
        self.assertEqual(
            (self.out / vocab.USER_SUMMARY_MD).read_text(encoding="utf-8"),
            "用户摘要正文\n",
        )

        warn_text = (self.out / vocab.WARN_TXT).read_text(encoding="utf-8")
        self.assertIn("机械检查 warn 提示（仅提示，不产生不符合）", warn_text)
        self.assertIn(
            "[warn] W1 Test Data Requirements.json DATA-1 data_refs："
            "data_refs 字段未引用（文本是否提及见对照材料）",
            warn_text,
        )

        shared = (self.out / vocab.SHARED_MD).read_text(encoding="utf-8")
        self.assertIn("# 审核共享对照材料", shared)
        for heading in (
            "## 材料绝对路径",
            "## 工具硬边界与阅读范围",
            "## 模型摘要",
            "## TCOV 元素展开与反向映射",
            "## 跨条目全量一行总览表",
            "## 高相关簇表",
        ):
            self.assertIn(heading, shared)
        self.assertIn("TC-1", shared)
        self.assertIn("TCOV-1", shared)
        self.assertIn("TP-1（executor：脚本，位次：1）", shared)
        self.assertIn(
            "| id | data_refs | pre_tc_refs | 所属 TCOV | "
            "input（压缩空白） | preconditions | expected |",
            shared,
        )
        self.assertIn("<U+1F600>", shared)
        self.assertNotIn(NON_BMP, shared)

        overall = (self.out / vocab.OVERALL_BRIEF_MD).read_text(
            encoding="utf-8"
        )
        self.assertIn("## 整体审查判据", overall)
        self.assertIn("table-a.md", overall)
        self.assertIn("report-overall.md", overall)
        self.assertIn("report-1.md", overall)
        self.assertNotIn(vocab.BRIEF_KEYS_HEADING, overall)

    def test_brief_keys_and_attachments_skeleton(self):
        code, out = run_prep(self.request)
        self.assertEqual(code, 0, out)
        expected_keys = {
            1: ["TC-1"],
            2: ["TC-1"],
            3: ["TC-1", "TP-1"],
            4: ["TC-1"],
            5: ["TM-1", "TCOV-1", "TCOV-2"],
            6: ["TC-1|TCOV-1", "TC-1|TCOV-2"],
            7: ["TC-1", "TP-1", "DATA-1", "ENV-1"],
            8: ["DEC-1"],
        }
        for group in range(1, vocab.GROUP_COUNT + 1):
            text = (
                self.out / vocab.BRIEF_MD_TEMPLATE.format(group)
            ).read_text(encoding="utf-8")
            keys_section = section_between(
                text, vocab.BRIEF_KEYS_HEADING, "## 各判据适用子清单"
            )
            keys = [
                line.strip()
                for line in keys_section.splitlines()
                if line.strip()
            ]
            self.assertEqual(keys, expected_keys[group], f"brief-{group}")
            self.assertIn("## 材料绝对路径与只读边界", text)
            for name in loader.SIX_FILES:
                self.assertIn(
                    str((self.root / name).resolve()), text, f"brief-{group}"
                )
            self.assertIn(str(self.basis.resolve()), text)
            self.assertIn(str(self.sources.resolve()), text)
            self.assertIn(
                str((self.out / vocab.RULES_TXT).resolve()), text
            )
            self.assertIn(
                str((self.out / vocab.SHARED_MD).resolve()), text
            )
            self.assertIn(
                str((self.out / vocab.USER_SUMMARY_MD).resolve()), text
            )
            self.assertIn(
                str(
                    (
                        self.out / vocab.BRIEF_MD_TEMPLATE.format(group)
                    ).resolve()
                ),
                text,
            )
            self.assertIn(
                str(
                    (self.out / vocab.REPORT_MD_TEMPLATE.format(group)).resolve()
                ),
                text,
            )
            self.assertIn(HARD_BOUNDARY_SNIPPET, text)
            attachments = section_between(text, "## 本组专属附件")
            self.assertTrue(
                attachments.lstrip().startswith("### "), f"brief-{group}"
            )

        brief1 = (self.out / vocab.BRIEF_MD_TEMPLATE.format(1)).read_text(
            encoding="utf-8"
        )
        criteria1 = section_between(
            brief1, "## 判据原文", vocab.BRIEF_KEYS_HEADING
        )
        self.assertIn("## 总则", criteria1)
        self.assertIn("## 判据组 1：", criteria1)
        self.assertNotIn("## 判据组 2：", criteria1)

        brief2 = (self.out / vocab.BRIEF_MD_TEMPLATE.format(2)).read_text(
            encoding="utf-8"
        )
        sub2 = section_between(
            brief2, "## 各判据适用子清单", "## 材料绝对路径与只读边界"
        )
        self.assertIn("- 2.1：（无）", sub2)

        brief5 = (self.out / vocab.BRIEF_MD_TEMPLATE.format(5)).read_text(
            encoding="utf-8"
        )
        sub5 = section_between(
            brief5, "## 各判据适用子清单", "## 材料绝对路径与只读边界"
        )
        line_54 = next(
            line for line in sub5.splitlines() if line.startswith("- 5.4：")
        )
        self.assertIn("TM-1", line_54)

        shared = (self.out / vocab.SHARED_MD).read_text(encoding="utf-8")
        # 单 TC 夹具没有成员 ≥2 的簇，高相关簇表仍写（无）。
        clusters = section_between(shared, "## 高相关簇表")
        self.assertEqual(clusters.strip(), vocab.EMPTY_LIST_MARK)

    def test_safe_text_applied(self):
        code, out = run_prep(self.request)
        self.assertEqual(code, 0, out)
        names = [
            vocab.SHARED_MD,
            vocab.WARN_TXT,
            vocab.OVERALL_BRIEF_MD,
            vocab.USER_SUMMARY_MD,
        ] + [
            vocab.BRIEF_MD_TEMPLATE.format(n)
            for n in range(1, vocab.GROUP_COUNT + 1)
        ]
        texts = {}
        for name in names:
            text = (self.out / name).read_text(encoding="utf-8")
            texts[name] = text
            self.assertNotIn(NON_BMP, text, name)
        # brief-3 的 3.1/3.2 附件内嵌 TC input，safe_text 替换结果在此断言；
        # 所有生成文件都不得含原字符。
        self.assertIn("<U+1F600>", texts[vocab.SHARED_MD])
        self.assertIn(
            "<U+1F600>", texts[vocab.BRIEF_MD_TEMPLATE.format(3)]
        )

    def _make_failure_case(self, case_dir: Path, kind: str):
        root = make_review_root(case_dir / "root")
        basis = tmp_basis_file(case_dir)
        mech = tmp_mech_report([WARN_ISSUE], case_dir)
        kwargs = dict(
            root=root,
            out_dir=case_dir / "out",
            basis=(basis,),
            sources=(),
            user_summary=None,
            mech_report=mech,
            baseline_diff=None,
        )
        preset = {"rules.txt": "规则占位\n", "ledger.md": "台账占位\n"}
        keywords = ["prep-review"]
        if kind == "out_in_root":
            out = root / "out"
            keywords = ["prep-review", "--out"]
            kwargs["out_dir"] = out
        elif kind == "missing_rules":
            out = case_dir / "out"
            preset = {"ledger.md": "台账占位\n"}
            keywords = ["rules.txt", str(prepare.review_dir(root))]
        elif kind == "missing_basis":
            out = case_dir / "out"
            kwargs["basis"] = (case_dir / "no-such-basis.txt",)
            keywords = ["prep-review", "依据"]
        elif kind == "mech_err":
            out = case_dir / "out"
            kwargs["mech_report"] = tmp_mech_report(
                [dict(WARN_ISSUE, level="err")], case_dir / "mech-err"
            )
            keywords = ["机械报告", "错误"]
        elif kind == "mech_invalid_json":
            out = case_dir / "out"
            bad = case_dir / "mech-bad.json"
            bad.write_text("{not json", encoding="utf-8")
            kwargs["mech_report"] = bad
            keywords = ["机械报告"]
        elif kind == "user_summary_non_utf8":
            out = case_dir / "out"
            bad = case_dir / "summary-bad.md"
            bad.write_bytes(b"\xff\xfe\x00A")
            kwargs["user_summary"] = bad
            keywords = ["摘要"]
        elif kind == "baseline_invalid_json":
            out = case_dir / "out"
            bad = case_dir / "baseline-bad.json"
            bad.write_text("{not json", encoding="utf-8")
            kwargs["baseline_diff"] = bad
            keywords = ["基线 diff"]
        else:
            raise AssertionError(kind)
        out.mkdir(parents=True, exist_ok=True)
        for name, content in preset.items():
            (out / name).write_text(content, encoding="utf-8")
        return prepare.PrepReviewRequest(**kwargs), out, preset, keywords

    def test_failure_writes_nothing(self):
        kinds = [
            "out_in_root",
            "missing_rules",
            "missing_basis",
            "mech_err",
            "mech_invalid_json",
            "user_summary_non_utf8",
            "baseline_invalid_json",
        ]
        for kind in kinds:
            with self.subTest(kind=kind):
                case_dir = self.tmp / ("case-" + kind)
                case_dir.mkdir()
                request, out, preset, keywords = self._make_failure_case(
                    case_dir, kind
                )
                code, stdout = run_prep(request)
                self.assertEqual(code, 2, stdout)
                for keyword in keywords:
                    self.assertIn(keyword, stdout)
                for name, content in preset.items():
                    self.assertEqual(
                        (out / name).read_text(encoding="utf-8"), content
                    )
                self.assertEqual(
                    sorted(path.name for path in out.iterdir()),
                    sorted(preset),
                )
                for name in (
                    vocab.SHARED_MD,
                    vocab.WARN_TXT,
                    vocab.BRIEF_MD_TEMPLATE.format(1),
                ):
                    self.assertFalse((out / name).exists(), name)

    def test_no_warn_writes_none_marker(self):
        out = self.tmp / "quiet-out"
        out.mkdir()
        (out / vocab.RULES_TXT).write_text("规则占位\n", encoding="utf-8")
        request = make_request(self.root, out)
        code, stdout = run_prep(request)
        self.assertEqual(code, 0, stdout)
        warn_text = (out / vocab.WARN_TXT).read_text(encoding="utf-8")
        self.assertEqual(
            warn_text,
            "机械检查 warn 提示（仅提示，不产生不符合）\n（无）\n",
        )

    def test_review_dir_error_hint(self):
        out = self.tmp / "no-rules"
        out.mkdir()
        request = prepare.PrepReviewRequest(
            root=self.root,
            out_dir=out,
            basis=(self.basis,),
            sources=(),
            user_summary=None,
            mech_report=self.mech_report,
            baseline_diff=None,
        )
        code, stdout = run_prep(request)
        self.assertEqual(code, 2, stdout)
        self.assertIn(str(prepare.review_dir(self.root)), stdout)
        self.assertIn("rules.txt", stdout)


GROUP123_TC1_INPUT = (
    "提交 --dry-run 支付\n"
    "用户提出：点击提交\n"
    "测试人员先打开 `订单-1` 页面\n"
    "上面那段说明需要核对\n"
    "备注：\n"
    "下一行内容"
)


def make_group123_root(tmp: Path) -> Path:
    """组 1～3 的小夹具：TM-1 全转移（TCOV-1 覆盖 T1），两条 TC，四个 DEC。"""
    root = make_review_root(tmp)

    model_path = root / MODEL_FILE
    model_data = json.loads(model_path.read_text(encoding="utf-8"))
    # 组 1 附件断言「T1: from=待支付」需要转换展开；全状态档只会展开为
    # 「状态「待支付」」，故用全转移档并让 TCOV-1 指向 T1。
    model_data["models"][0]["strategy"]["variant"] = "全转移"
    write_json(model_path, model_data)

    case_path = root / CASE_FILE
    case_data = json.loads(case_path.read_text(encoding="utf-8"))
    case_data["coverage_items"] = [
        {
            "id": "TCOV-1",
            "english_name": "order_waiting",
            "description": "待支付状态是订单支付流转的起点",
            "technique": "状态转移测试",
            "variant": "全转移",
            "trace_refs": [{"tm_ref": "TM-1", "element_ids": ["T1"]}],
            "infeasible_reason": "",
        }
    ]
    case_data["cases"] = [
        {
            "id": "TC-1",
            "english_name": "order_pay_ok",
            "goal": "验证支付后订单状态变为已支付",
            "preconditions": "处于待支付",
            "input": GROUP123_TC1_INPUT,
            "expected": "退出码 1 错误码 E_AUTH",
            "assertion_layer": "落在输出上",
            "data_refs": ["DATA-1"],
            "env_refs": ["ENV-1"],
            "pre_tc_refs": [],
        },
        {
            "id": "TC-2",
            "english_name": "order_pay_fail",
            "goal": "验证支付失败",
            "preconditions": "处于待支付",
            "input": "提交 --dry-run 支付",
            "expected": "退出码 1 错误码 E_AUTH",
            "assertion_layer": "落在输出上",
            "data_refs": ["DATA-1"],
            "env_refs": ["ENV-1"],
            "pre_tc_refs": [],
        },
    ]
    case_data["common_preconditions"] = "所有用例前重置订单表"
    case_data["coverage_map"] = [
        {"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-2"]}
    ]
    write_json(case_path, case_data)

    proc_path = root / PROC_FILE
    proc_data = json.loads(proc_path.read_text(encoding="utf-8"))
    proc = proc_data["procedures"][0]
    proc["startup"] = "启动服务"
    proc["relation"] = "接着执行"
    proc["ordered_tc_refs"] = ["TC-1", "TC-2"]
    write_json(proc_path, proc_data)

    data_path = root / DATA_FILE
    data_data = json.loads(data_path.read_text(encoding="utf-8"))
    data_data["data_items"][0]["body"] = "订单表初始三行数据"
    write_json(data_path, data_data)

    decision_path = root / DECISION_FILE
    decision_data = json.loads(decision_path.read_text(encoding="utf-8"))
    decision_data["user_decisions"] = []
    decision_data["model_decisions"] = [
        {
            "id": dec_id,
            "step": "第 1 步",
            "decision": decision,
            "alternatives": "考虑过只列单条用例，未能覆盖状态迁移",
            "rationale": "状态迁移是需求的核心行为",
            "source": "技能定的",
        }
        for dec_id, decision in (
            ("DEC-1", "TC-1 至 TC-2 的顺序约定"),
            ("DEC-2", "TC-10 与 TC-1 无关"),
            ("DEC-3", "TC-2 的单条说明"),
            ("DEC-4", "TC-10 的单条说明"),
        )
    ]
    write_json(decision_path, decision_data)
    cfg = root / "numbering.json"
    if not cfg.exists():
        cfg.write_bytes((SCRIPTS.parent / "numbering.json").read_bytes())
    return root


class Group123Tests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.root = make_group123_root(self.tmp / "root")
        self.out = self.tmp / "out"
        self.out.mkdir()
        (self.out / vocab.RULES_TXT).write_text("规则占位\n", encoding="utf-8")
        self.basis = tmp_basis_file(self.tmp)
        self.request = prepare.PrepReviewRequest(
            root=self.root,
            out_dir=self.out,
            basis=(self.basis,),
            sources=(),
            user_summary=None,
            mech_report=tmp_mech_report([], self.tmp),
            baseline_diff=None,
        )
        code, stdout = run_prep(self.request)
        self.assertEqual(code, 0, stdout)

    def _brief(self, group: int) -> str:
        return (
            self.out / vocab.BRIEF_MD_TEMPLATE.format(group)
        ).read_text(encoding="utf-8")

    def _attachment(self, group: int) -> str:
        return section_between(self._brief(group), "## 本组专属附件")

    def test_high_related_clusters(self):
        shared = (self.out / vocab.SHARED_MD).read_text(encoding="utf-8")
        clusters = _section(shared, "## 高相关簇表", "## ")
        self.assertIn("TC-1", clusters)
        self.assertIn("TC-2", clusters)
        blocks = clusters.split("### 簇 ")[1:]
        self.assertTrue(blocks)
        for category in "abcd":
            self.assertTrue(
                any(block.startswith(category) for block in blocks),
                category,
            )
        for block in blocks:
            self.assertIn("TC-1", block)
            self.assertIn("TC-2", block)
        d_blocks = [block for block in blocks if block.startswith("d")]
        self.assertTrue(
            any("E_AUTH" in block and "TM-1" in block for block in d_blocks)
        )
        self.assertIn("订单支付所需的数据规格", clusters)

        single_root = make_review_root(self.tmp / "single-root")
        single_out = self.tmp / "single-out"
        single_out.mkdir()
        (single_out / vocab.RULES_TXT).write_text(
            "规则占位\n", encoding="utf-8"
        )
        code, stdout = run_prep(make_request(single_root, single_out))
        self.assertEqual(code, 0, stdout)
        single_shared = (single_out / vocab.SHARED_MD).read_text(
            encoding="utf-8"
        )
        single_clusters = _section(
            single_shared, "## 高相关簇表", "## "
        )
        self.assertEqual(single_clusters.strip(), vocab.EMPTY_LIST_MARK)

    def test_group1_attachment(self):
        attach = self._attachment(1)
        for heading in (
            "### 依据路径",
            "### TC 上下文",
            "### TC ↔ TCOV ↔ 模型元素展开",
            "### 规则文件",
        ):
            self.assertIn(heading, attach)
        self.assertIn(str(self.basis.resolve()), attach)
        context = _section(attach, "### TC 上下文", "### ")
        self.assertIn("TC-1", context)
        self.assertIn("assertion_layer", context)
        expansion = _section(
            attach, "### TC ↔ TCOV ↔ 模型元素展开", "### "
        )
        self.assertIn("T1: from=待支付", expansion)
        rules = _section(attach, "### 规则文件", "### ")
        self.assertIn("rules.txt", rules)
        self.assertIn("机械项已由脚本检查，不查不报", rules)

    def test_group2_reverse_index_and_fixtures(self):
        attach = self._attachment(2)
        for heading in (
            "### 逐条 TC 上下文卡",
            "### 公共前置与前置闭包",
            "### 关联 TP 上下文",
            "### 夹具原文",
            "### TC → 提及它的 DEC 反向索引",
        ):
            self.assertIn(heading, attach)
        common = _section(attach, "### 公共前置与前置闭包", "### ")
        self.assertIn("所有用例前重置订单表", common)
        tp_section = _section(attach, "### 关联 TP 上下文", "### ")
        for token in (
            "TP-1",
            "executor=脚本",
            "startup",
            "stop_and_teardown",
        ):
            self.assertIn(token, tp_section)
        fixtures = _section(attach, "### 夹具原文", "### ")
        for token in (
            "DATA-1",
            "body",
            "reset_requirement",
            "订单表初始三行数据",
            "每个用例前重置",
            "ENV-1",
            "item_name",
            "订单服务",
        ):
            self.assertIn(token, fixtures)
        reverse = _section(
            attach, "### TC → 提及它的 DEC 反向索引", "### "
        )

        def block_for(tc_id: str) -> str:
            lines = reverse.splitlines()
            start = next(
                index
                for index, line in enumerate(lines)
                if line.startswith(tc_id + "：")
            )
            block = [lines[start]]
            for line in lines[start + 1:]:
                if line.startswith("TC-"):
                    break
                block.append(line)
            return "\n".join(block)

        tc1 = block_for("TC-1")
        self.assertIn("DEC-1", tc1)
        self.assertIn("DEC-2", tc1)
        self.assertNotIn("DEC-3", tc1)
        self.assertNotIn("DEC-4", tc1)
        tc2 = block_for("TC-2")
        self.assertIn("DEC-1", tc2)
        self.assertIn("DEC-3", tc2)
        self.assertNotIn("DEC-2", tc2)
        self.assertNotIn("DEC-4", tc2)

    def test_group3_transcription_and_reference_cards(self):
        attach = self._attachment(3)
        for heading in (
            "### 3.1 输入与转述候选",
            "### 3.2 指代候选卡",
            "### 3.3 已挂 refs 对照卡",
        ):
            self.assertIn(heading, attach)
        sec31 = _section(attach, "### 3.1 输入与转述候选", "### ")
        self.assertNotIn("TC-1｜候选词=用户提出", sec31)
        self.assertIn("TC-1｜候选词=测试人员", sec31)
        self.assertIn("候选提示非结论", sec31)
        sec32 = _section(attach, "### 3.2 指代候选卡", "### ")
        self.assertIn(
            "input｜候选词=上面那段｜分句=上面那段说明需要核对", sec32
        )
        self.assertIn("冒号后", sec32)
        self.assertIn("候选提示非结论", sec32)
        inside = [
            line
            for line in sec32.splitlines()
            if "引号/反引号内片段" in line
        ]
        outside = [
            line
            for line in sec32.splitlines()
            if "引号/反引号外文本" in line
        ]
        self.assertTrue(any("订单-1" in line for line in inside))
        self.assertFalse(any("订单-1" in line for line in outside))
        sec33 = _section(attach, "### 3.3 已挂 refs 对照卡", "### ")
        for token in (
            "DATA-1",
            "body",
            "description",
            "reset_requirement",
            "订单表初始三行数据",
            "每个用例前重置",
            "ENV-1",
            "item_name",
            "订单服务",
            "TP-1",
            "startup",
            "启动服务",
        ):
            self.assertIn(token, sec33)


def write_group456_root(
    tmp: Path,
    models=None,
    tcovs=None,
    cases=None,
    procs=None,
    data=None,
    env=None,
    user_decs=None,
    model_decs=None,
    coverage_map=None,
    common_preconditions: str = "",
) -> Path:
    """写组 4～6 测试用的六份 JSON 夹具。"""
    root = Path(tmp)
    root.mkdir(parents=True, exist_ok=True)
    write_json(root / MODEL_FILE, {"models": models or []})
    write_json(
        root / CASE_FILE,
        {
            "coverage_items": tcovs or [],
            "cases": cases or [],
            "common_preconditions": common_preconditions,
            "coverage_map": coverage_map or [],
        },
    )
    write_json(root / PROC_FILE, {"procedures": procs or []})
    write_json(root / DATA_FILE, {"data_items": data or []})
    write_json(root / ENV_FILE, {"environment_items": env or []})
    write_json(
        root / DECISION_FILE,
        {
            "user_decisions": user_decs or [],
            "model_decisions": model_decs or [],
        },
    )
    cfg = root / "numbering.json"
    if not cfg.exists():
        cfg.write_bytes((SCRIPTS.parent / "numbering.json").read_bytes())
    return root


def make_case(tc_id: str, **overrides):
    case = {
        "id": tc_id,
        "english_name": "case_" + tc_id.lower().replace("-", "_"),
        "goal": "验证 " + tc_id,
        "preconditions": "",
        "input": "运行 " + tc_id,
        "expected": "退出码 0",
        "assertion_layer": "落在输出上",
        "data_refs": [],
        "env_refs": [],
        "pre_tc_refs": [],
    }
    case.update(overrides)
    return case


def make_dec(dec_id: str, decision: str, **overrides):
    dec = {
        "id": dec_id,
        "step": "第 1 步",
        "decision": decision,
        "alternatives": "考虑过其他方案",
        "rationale": "理由说明",
        "source": "技能定的",
    }
    dec.update(overrides)
    return dec


def run_group456_prep(
    case_dir: Path,
    root: Path,
    basis: tuple = (),
    sources: tuple = (),
):
    case_dir.mkdir(parents=True, exist_ok=True)
    out = case_dir / "out"
    out.mkdir(parents=True, exist_ok=True)
    (out / vocab.RULES_TXT).write_text("规则占位\n", encoding="utf-8")
    if not basis:
        basis = (tmp_basis_file(case_dir),)
    request = prepare.PrepReviewRequest(
        root=root,
        out_dir=out,
        basis=tuple(basis),
        sources=tuple(sources),
        user_summary=None,
        mech_report=tmp_mech_report([], case_dir),
        baseline_diff=None,
    )
    code, stdout = run_prep(request)
    return code, stdout, out


class Group456Tests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def _brief(self, out: Path, group: int) -> str:
        return (
            out / vocab.BRIEF_MD_TEMPLATE.format(group)
        ).read_text(encoding="utf-8")

    def _attachment(self, out: Path, group: int) -> str:
        return section_between(self._brief(out, group), "## 本组专属附件")

    def test_group4_literal_positions_and_no_src(self):
        basis = self.tmp / "basis-literals.txt"
        basis.write_text(
            "第一行：订单退出码为 2，错误码 E_AUTH。\n"
            "第二行：标记 RESET-OK 重复 RESET-OK。\n",
            encoding="utf-8",
        )
        root = write_group456_root(
            self.tmp / "lit-root",
            cases=[
                make_case(
                    "TC-1",
                    input="运行命令",
                    expected="退出码 2，错误码 E_AUTH，标记 `RESET-OK`，另见 NOTFOUND",
                )
            ],
        )
        code, stdout, out = run_group456_prep(
            self.tmp / "lit-case", root, basis=(basis,)
        )
        self.assertEqual(code, 0, stdout)
        attach = self._attachment(out, 4)
        self.assertIn("### 预期结果字面值 ↔ 依据出现位置", attach)
        section = _section(
            attach, "### 预期结果字面值 ↔ 依据出现位置", "### "
        )

        def row_for(value: str, category: str) -> str:
            for line in section.splitlines():
                if f"｜{category}｜" in line and f"值={value}｜" in line:
                    return line
            return ""

        exit_row = row_for("2", "退出码")
        self.assertIn("值=2", exit_row)
        self.assertIn("出现次数=1", exit_row)
        self.assertIn("basis-literals.txt", exit_row)
        self.assertIn(":1", exit_row)
        code_row = row_for("E_AUTH", "错误码")
        self.assertIn("出现次数=1", code_row)
        self.assertIn(":1", code_row)
        literal_row = row_for("RESET-OK", "字面量")
        self.assertIn("出现次数=2", literal_row)
        self.assertIn(":2", literal_row)
        missing_row = row_for("NOTFOUND", "错误码")
        self.assertIn("出现次数=0", missing_row)
        self.assertIn("（无）", missing_row)
        src_section = _section(attach, "### 源码静态索引", "### ")
        self.assertIn("（未提供源码路径，本附件不生成）", src_section)

    def test_source_index_static_only(self):
        work = self.tmp / "src-case"
        src = work / "src"
        src.mkdir(parents=True)
        marker = work / "marker.txt"
        sample = (
            "import sys\n"
            "from pathlib import Path\n"
            f"MARKER = Path({str(marker)!r})\n"
            "RC = 3\n"
            'SPACED = "payload  spaced"\n'
            'MARKER.write_text("ran", encoding="utf-8")\n'
            "def f(x):\n"
            "    if x > 1:\n"
            "        return RC\n"
            "    sys.exit(2)\n"
            '    print("payload")\n'
        )
        (src / "sample.py").write_text(sample, encoding="utf-8")
        (src / "broken.py").write_text("def f(:", encoding="utf-8")
        (src / "bad.py").write_bytes(b"\xff\xfe\x00bad")
        (src / "note.bin").write_bytes(b"\xff\xfe\x00not utf8")
        root = write_group456_root(work / "root")
        code, stdout, out = run_group456_prep(
            work / "case", root, sources=(src,)
        )
        self.assertEqual(code, 0, stdout)
        attach = self._attachment(out, 4)
        section = _section(attach, "### 源码静态索引", "### ")
        self.assertIn("sample.py", section)
        self.assertIn("sample.py:10：sys.exit(2)", section)
        self.assertIn("字符串：payload  spaced", section)
        self.assertNotIn("payload spaced", section)
        self.assertTrue("RC" in section or "3" in section)
        self.assertIn("x > 1", section)
        self.assertIn("payload", section)
        self.assertIn("broken.py", section)
        self.assertIn("跳过无法解析的文件", section)
        self.assertIn("bad.py", section)
        self.assertIn("note.bin", section)
        self.assertIn("按扩展名跳过", section)
        self.assertFalse(marker.exists())

    def test_group4_dec_related(self):
        user_dec = make_dec(
            "DEC-1",
            "用户要求退出码为 2",
            step="第 0 步",
            source="用户给的",
            alternatives="可以考虑退出码为 1",
            rationale="需求里写了退出码",
        )
        model_dec = make_dec(
            "DEC-2",
            "TC-1 覆盖支付主路径",
            rationale="TC-1 是关键路径",
        )
        root = write_group456_root(
            self.tmp / "dec-root",
            cases=[make_case("TC-1")],
            user_decs=[user_dec],
            model_decs=[model_dec],
        )
        code, stdout, out = run_group456_prep(self.tmp / "dec-case", root)
        self.assertEqual(code, 0, stdout)
        attach = self._attachment(out, 4)
        self.assertIn("### DEC 关联摘录", attach)
        section = _section(attach, "### DEC 关联摘录", "### ")
        for token in (
            "DEC-1",
            "DEC-2",
            "第 0 步",
            "用户要求退出码为 2",
            "可以考虑退出码为 1",
            "需求里写了退出码",
            "用户给的",
            "TC-1 覆盖支付主路径",
            "TC-1 是关键路径",
            "技能定的",
            "source",
        ):
            self.assertIn(token, section)

        root_no_name = write_group456_root(
            self.tmp / "dec-root-2",
            cases=[make_case("TC-1")],
            model_decs=[make_dec("DEC-1", "与用例无关的说明")],
        )
        code2, stdout2, out2 = run_group456_prep(
            self.tmp / "dec-case-2", root_no_name
        )
        self.assertEqual(code2, 0, stdout2)
        section2 = _section(
            self._attachment(out2, 4), "### DEC 关联摘录", "### "
        )
        self.assertIn("（无）", section2)

    def test_group5_tail_and_forbid(self):
        combo_model = {
            "id": "TM-1",
            "english_name": "combo_model",
            "goal": "验证组合",
            "model_form": "组合",
            "risk_level": "高",
            "strength": "成对",
            "strategy": {
                "techniques": ["组合测试"],
                "note": "组合说明",
                "variant": "",
            },
            "parameters": [
                {"id": "P1", "name": "A", "values": ["x", "y"]},
                {"id": "P2", "name": "B", "values": ["p", "q"]},
            ],
            "constraints": [
                {
                    "id": "C1",
                    "forbid": {"A": "x"},
                    "reason": "A=x 与场景冲突",
                }
            ],
        }
        state_model = {
            "id": "TM-2",
            "english_name": "state_model",
            "goal": "验证状态",
            "model_form": "状态转移",
            "risk_level": "中",
            "strategy": {
                "techniques": ["状态转移测试"],
                "note": "状态说明",
                "variant": "全状态",
            },
            "states": ["待支付", "已支付"],
            "events": ["支付"],
            "transitions": [],
        }

        def make_tcov(tcov_id, elements, reason=""):
            return {
                "id": tcov_id,
                "english_name": tcov_id.lower().replace("-", "_"),
                "description": "覆盖 " + tcov_id,
                "technique": "组合测试",
                "variant": "成对",
                "trace_refs": [
                    {"tm_ref": "TM-1", "element_ids": list(elements)}
                ],
                "infeasible_reason": reason,
            }

        tcovs = [
            make_tcov("TCOV-1", ["A=x", "B=p"]),
            make_tcov("TCOV-2", ["A=x", "B=q"]),
            make_tcov("TCOV-3", ["A=y", "B=p"], "组合本身不可能"),
            make_tcov("TCOV-4", ["A=y", "B=q"]),
        ]
        coverage_map = [
            {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
            {"tcov": "TCOV-2", "tc_refs": ["TC-1"]},
            {"tcov": "TCOV-3", "tc_refs": []},
            {"tcov": "TCOV-4", "tc_refs": ["TC-1"]},
        ]
        model_decs = [
            make_dec(
                "DEC-1",
                "风险中等，状态模型选全状态，组合选成对",
                step="第 0 步",
            ),
            make_dec("DEC-2", "订正 DEC-1：组合档位改为 成对 并保留理由"),
            make_dec("DEC-3", "订正 DEC-2：组合档位改为 2-switch"),
        ]
        root = write_group456_root(
            self.tmp / "g5-root",
            models=[combo_model, state_model],
            tcovs=tcovs,
            cases=[make_case("TC-1")],
            model_decs=model_decs,
            coverage_map=coverage_map,
        )
        code, stdout, out = run_group456_prep(self.tmp / "g5-case", root)
        self.assertEqual(code, 0, stdout)
        attach = self._attachment(out, 5)
        self.assertIn(
            "完成准则统一为所选档位全部可行覆盖项 100% 覆盖；"
            "有档位的三门先按风险等级（models[].risk_level，只用于选档）"
            "选定档位，再覆盖该档全部可行覆盖项。",
            attach,
        )
        risk = _section(
            attach, "### 风险定级与选档 DEC（订正链末端）", "### "
        )
        self.assertIn("DEC-3", risk)
        self.assertIn("2-switch", risk)
        self.assertNotIn("DEC-1｜", risk)
        self.assertNotIn("DEC-2｜", risk)
        forbid = _section(
            attach, "### forbid 命中与未命中不可行清单", "### "
        )
        self.assertIn("C1", forbid)
        self.assertIn("命中 TCOV=TCOV-1、TCOV-2", forbid)
        self.assertIn("未命中任何 forbid 的不可行 TCOV", forbid)
        unmatched = forbid.split("未命中任何 forbid 的不可行 TCOV", 1)[1]
        self.assertIn("TCOV-3", unmatched)
        risk_table = _section(attach, "### 有档位模型选档对照表", "### ")
        self.assertIn("TM-1", risk_table)
        self.assertIn("成对", risk_table)
        self.assertIn("全方案有档位模型数=2", risk_table)
        tech_table = _section(
            attach, "### 全方案技术组合结构表", "### "
        )
        self.assertIn(
            "strategy.techniques 并集（2 种）：组合测试、状态转移测试",
            tech_table,
        )
        self.assertIn("TM-2", tech_table)

    def test_group6_pairs_boundary_and_scenario(self):
        boundary_model = {
            "id": "TM-1",
            "english_name": "boundary_model",
            "goal": "验证金额边界",
            "model_form": "边界值",
            "strategy": {
                "techniques": ["边界值分析"],
                "note": "边界说明",
                "variant": "",
            },
            "boundary_method": "三值边界",
            "classes": [
                {
                    "id": "CL-1",
                    "name": "金额",
                    "param": "金额",
                    "min": 0.1,
                    "max": 0.3,
                    "step": 0.1,
                }
            ],
            "boundaries": [
                {
                    "id": "B1",
                    "class_id": "CL-1",
                    "side": "lower",
                    "value": 0.1,
                },
                {
                    "id": "B2",
                    "class_id": "CL-1",
                    "side": "upper",
                    "value": 0.3,
                },
            ],
        }
        scenario_model = {
            "id": "TM-2",
            "english_name": "scenario_model",
            "goal": "验证下单场景",
            "model_form": "场景",
            "strategy": {
                "techniques": ["场景测试"],
                "note": "场景说明",
                "variant": "",
            },
            "actors": [{"id": "ACT-1", "name": "用户"}],
            "steps": [
                {"id": "S1", "actor": "ACT-1", "action": "提交订单"},
                {"id": "S2", "actor": "ACT-1", "action": "确认支付"},
            ],
            "scenarios": [
                {
                    "id": "SC-1",
                    "kind": "主场景",
                    "title": "下单",
                    "step_ids": ["S1", "S2"],
                }
            ],
        }
        combo_model = {
            "id": "TM-3",
            "english_name": "combo_model",
            "goal": "验证组合",
            "model_form": "组合",
            "risk_level": "高",
            "strength": "成对",
            "strategy": {
                "techniques": ["组合测试"],
                "note": "组合说明",
                "variant": "",
            },
            "parameters": [
                {"id": "P1", "name": "A", "values": ["x", "y"]},
                {"id": "P2", "name": "B", "values": ["p", "q"]},
            ],
            "constraints": [
                {
                    "id": "C1",
                    "forbid": {"A": "x"},
                    "reason": "A=x 不允许",
                }
            ],
        }
        tcovs = [
            {
                "id": "TCOV-1",
                "english_name": "boundary_lower",
                "description": "金额下界",
                "technique": "边界值分析",
                "variant": "",
                "trace_refs": [{"tm_ref": "TM-1", "element_ids": ["B1"]}],
                "infeasible_reason": "",
                "target_value": 0.2,
            },
            {
                "id": "TCOV-2",
                "english_name": "scenario_main",
                "description": "主场景覆盖",
                "technique": "场景测试",
                "variant": "",
                "trace_refs": [{"tm_ref": "TM-2", "element_ids": ["SC-1"]}],
                "infeasible_reason": "",
            },
            {
                "id": "TCOV-3",
                "english_name": "combo_pair",
                "description": "组合项",
                "technique": "组合测试",
                "variant": "成对",
                "trace_refs": [
                    {"tm_ref": "TM-3", "element_ids": ["A=x", "B=p"]}
                ],
                "infeasible_reason": "",
            },
            {
                "id": "TCOV-4",
                "english_name": "scenario_no_element",
                "description": "场景空元素",
                "technique": "场景测试",
                "variant": "",
                "trace_refs": [{"tm_ref": "TM-2", "element_ids": []}],
                "infeasible_reason": "",
            },
        ]
        cases = [
            make_case(
                "TC-1",
                goal="验证金额边界",
                preconditions="账户可用",
                input="输入金额 0.1 到 0.3",
                expected="接受 0.2",
                data_refs=["DATA-1"],
                env_refs=["ENV-1"],
            ),
            make_case(
                "TC-2",
                goal="验证主场景",
                preconditions="已登录",
                input="提交订单",
                expected="下单成功",
                pre_tc_refs=["TC-1"],
            ),
            make_case(
                "TC-3",
                goal="验证组合",
                preconditions="无",
                input="组合输入",
                expected="通过",
            ),
        ]
        data = [
            {
                "id": "DATA-1",
                "english_name": "boundary_data",
                "description": "边界数据说明",
                "body": "金额样本正文",
                "reset_requirement": "每个用例前重置",
            }
        ]
        env = [
            {
                "id": "ENV-1",
                "english_name": "boundary_env",
                "item_name": "测试主机",
                "description": "本机运行",
            }
        ]
        coverage_map = [
            {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
            {"tcov": "TCOV-2", "tc_refs": ["TC-2"]},
            {"tcov": "TCOV-3", "tc_refs": ["TC-3"]},
            {"tcov": "TCOV-4", "tc_refs": ["TC-1"]},
        ]
        root = write_group456_root(
            self.tmp / "g6-root",
            models=[boundary_model, scenario_model, combo_model],
            tcovs=tcovs,
            cases=cases,
            data=data,
            env=env,
            coverage_map=coverage_map,
        )
        code, stdout, out = run_group456_prep(self.tmp / "g6-case", root)
        self.assertEqual(code, 0, stdout)
        attach = self._attachment(out, 6)
        self.assertIn("### 逐对 (TC, TCOV) 合并对照", attach)
        self.assertIn("TC-1|TCOV-1", attach)

        def block_for(key: str) -> str:
            lines = attach.splitlines()
            start = lines.index(f"#### {key}")
            block = [lines[start]]
            for line in lines[start + 1:]:
                if line.startswith("#### "):
                    break
                block.append(line)
            return "\n".join(block)

        block1 = block_for("TC-1|TCOV-1")
        for token in (
            "输入金额 0.1 到 0.3",
            "账户可用",
            "DATA-1",
            "ENV-1",
            "body",
            "item_name",
            "Decimal 边界候选点提示集",
            "target_value",
        ):
            self.assertIn(token, block1)
        self.assertNotIn("0.30000000000000004", block1)
        self.assertNotIn("0.10000000000000001", block1)
        block2 = block_for("TC-2|TCOV-2")
        self.assertIn("场景步骤", block2)
        self.assertIn("提交订单", block2)
        self.assertIn("确认支付", block2)
        block3 = block_for("TC-3|TCOV-3")
        self.assertIn("constraints", block3)
        self.assertIn("命中情况", block3)
        self.assertIn("C1", block3)
        block4 = block_for("TC-1|TCOV-4")
        self.assertIn("- 场景步骤：（无）", block4)
        self.assertNotIn("- 场景步骤：不适用", block4)

    def test_group2_closure_skips_missing_case(self):
        root = write_group456_root(
            self.tmp / "g2-skip-root",
            cases=[make_case("TC-1", pre_tc_refs=["TC-99"])],
        )
        code, stdout, out = run_group456_prep(self.tmp / "g2-skip-case", root)
        self.assertEqual(code, 0, stdout)
        section = _section(
            self._attachment(out, 2), "### 公共前置与前置闭包", "### "
        )
        self.assertIn("TC-1：直接前置=TC-99；传递闭包=TC-99", section)
        self.assertNotIn("TC-99：goal=", section)

    def test_c_cluster_includes_tcov_only_in_coverage_map(self):
        root = write_group456_root(
            self.tmp / "c-cluster-root",
            cases=[make_case("TC-1"), make_case("TC-2")],
            coverage_map=[{"tcov": "TCOV-9", "tc_refs": ["TC-1", "TC-2"]}],
        )
        code, stdout, out = run_group456_prep(
            self.tmp / "c-cluster-case", root
        )
        self.assertEqual(code, 0, stdout)
        shared = (out / vocab.SHARED_MD).read_text(encoding="utf-8")
        clusters = _section(shared, "## 高相关簇表", "## ")
        self.assertIn("### 簇 c1：覆盖同一 TCOV=TCOV-9", clusters)
        self.assertIn("成员：TC-1、TC-2", clusters)

    def test_expected_literals_order_follows_text_position(self):
        self.assertEqual(
            prepare._expected_literals('先 "甲值" 后 `乙值`'),
            [("字面量", "甲值"), ("字面量", "乙值")],
        )

    def test_infeasible_reason_whitespace_is_infeasible(self):
        model = {
            "id": "TM-1",
            "english_name": "state_model",
            "goal": "验证状态",
            "model_form": "状态转移",
            "risk_level": "中",
            "strategy": {
                "techniques": ["状态转移测试"],
                "note": "状态说明",
                "variant": "全状态",
            },
            "states": ["待支付"],
            "events": ["支付"],
            "transitions": [],
        }
        tcov = {
            "id": "TCOV-1",
            "english_name": "tcov_space",
            "description": "空白理由",
            "technique": "状态转移测试",
            "variant": "全状态",
            "trace_refs": [
                {"tm_ref": "TM-1", "element_ids": ["待支付"]}
            ],
            "infeasible_reason": "   ",
        }
        root = write_group456_root(
            self.tmp / "ws-root",
            models=[model],
            tcovs=[tcov],
            cases=[make_case("TC-1")],
            coverage_map=[{"tcov": "TCOV-1", "tc_refs": []}],
        )
        code, stdout, out = run_group456_prep(self.tmp / "ws-case", root)
        self.assertEqual(code, 0, stdout)
        risk_table = _section(
            self._attachment(out, 5), "### 有档位模型选档对照表", "### "
        )
        self.assertIn("可行 TCOV 条数=0", risk_table)
        brief5 = self._brief(out, 5)
        sub5 = section_between(
            brief5, "## 各判据适用子清单", "## 材料绝对路径与只读边界"
        )
        line_52 = next(
            line for line in sub5.splitlines() if line.startswith("- 5.2：")
        )
        self.assertIn("TCOV-1", line_52)

    def test_group4_6_empty_lists_stay_safe(self):
        root = write_group456_root(
            self.tmp / "empty-root",
            cases=[make_case("TC-1", expected="")],
        )
        code, stdout, out = run_group456_prep(self.tmp / "empty-case", root)
        self.assertEqual(code, 0, stdout)
        attach1 = self._attachment(out, 1)
        self.assertEqual(
            _section(
                attach1, "### TC ↔ TCOV ↔ 模型元素展开", "### "
            ).strip(),
            vocab.EMPTY_LIST_MARK,
        )
        attach4 = self._attachment(out, 4)
        src_section = _section(attach4, "### 源码静态索引", "### ")
        self.assertIn("（未提供源码路径，本附件不生成）", src_section)
        dec_section = _section(attach4, "### DEC 关联摘录", "### ")
        self.assertIn("（无）", dec_section)
        literal_section = _section(
            attach4, "### 预期结果字面值 ↔ 依据出现位置", "### "
        )
        self.assertIn("（无）", literal_section)
        attach5 = self._attachment(out, 5)
        for heading in (
            "### 风险定级与选档 DEC（订正链末端）",
            "### 模型元素与 trace_refs 对照",
            "### TCOV 不可行清单",
            "### forbid 命中与未命中不可行清单",
            "### 有档位模型选档对照表",
            "### 全方案技术组合结构表",
        ):
            self.assertIn(heading, attach5)
            section = _section(attach5, heading, "### ")
            self.assertIn("（无）", section)
        basis_sec = _section(attach5, "### 依据与完成准则", "### ")
        self.assertIn("未提供源码路径", basis_sec)
        self.assertIn("未提供用户输入摘要", basis_sec)
        attach6 = self._attachment(out, 6)
        self.assertIn("### 逐对 (TC, TCOV) 合并对照", attach6)
        self.assertEqual(
            attach6.strip(), "### 逐对 (TC, TCOV) 合并对照\n\n（无）"
        )


def group78_fixture():
    """组 7～8 测试用默认夹具部件（可直接展开为 write_group456_root 参数）。"""
    procs = [
        {
            "id": "TP-1",
            "english_name": "tp_first",
            "goal": "执行主流程",
            "executor": "脚本",
            "change_scope": "只读",
            "startup": "准备 DATA-1",
            "ordered_tc_refs": ["TC-1", "TC-2"],
            "relation": "接下来执行 TP-2",
            "stop_and_teardown": "清理",
            "env_refs": ["ENV-1"],
            "data_refs": ["DATA-1"],
            "pre_tp_refs": [],
        },
        {
            "id": "TP-2",
            "english_name": "tp_second",
            "goal": "执行后续流程",
            "executor": "脚本",
            "change_scope": "只读",
            "startup": "复用 TP-1 环境",
            "ordered_tc_refs": ["TC-3"],
            "relation": "无",
            "stop_and_teardown": "无残留",
            "env_refs": [],
            "data_refs": ["DATA-1"],
            "pre_tp_refs": ["TP-1"],
        },
        {
            "id": "TP-3",
            "english_name": "tp_third",
            "goal": "执行独立流程",
            "executor": "控制器",
            "change_scope": "会写",
            "startup": "启动独立服务",
            "ordered_tc_refs": ["TC-4"],
            "relation": "后续 TP-3",
            "stop_and_teardown": "结束清理",
            "env_refs": [],
            "data_refs": [],
            "pre_tp_refs": [],
        },
    ]
    cases = [
        make_case(
            "TC-1",
            preconditions="在 TC-3 之后；不能提 TC-2",
            input="先做 DATA-1 再写 DATA-2",
            data_refs=["DATA-1"],
            expected="退出码 0",
            assertion_layer="落在输出上",
        ),
        make_case(
            "TC-2",
            preconditions="按顺序",
            input="修改 DATA-1 的数据",
            expected="状态已更新",
        ),
        make_case(
            "TC-3",
            pre_tc_refs=["TC-1"],
            data_refs=["DATA-1"],
        ),
        make_case(
            "TC-4",
            input="查询 orders_table 记录",
            data_refs=[],
            env_refs=[],
        ),
    ]
    data = [
        {
            "id": "DATA-1",
            "english_name": "orders_table",
            "description": "订单数据库 表 orders_table 记录",
            "body": "orders_table 行数据",
            "reset_requirement": "不需要",
        },
        {
            "id": "DATA-2",
            "english_name": "log_file",
            "description": "日志文件 log_file 内容",
            "body": "",
            "reset_requirement": "每个用例前清空",
        },
    ]
    env = [
        {
            "id": "ENV-1",
            "english_name": "order_service",
            "item_name": "订单服务",
            "description": "可启动服务",
        },
        {
            "id": "ENV-2",
            "english_name": "log_dir",
            "item_name": "日志目录",
            "description": "日志落盘",
        },
    ]
    model_decs = [
        make_dec("DEC-1", "订正 DEC-4：改为方案 A"),
        make_dec("DEC-2", "撤销 DEC-4：不再采用"),
        make_dec("DEC-3", "参考 DEC-1 与 DEC-10"),
        make_dec("DEC-4", "原始约定"),
        make_dec("DEC-5", "第五项决定", rationale="引用 DEC-1"),
        make_dec("DEC-10", "其他约定"),
    ]
    return {
        "procs": procs,
        "cases": cases,
        "data": data,
        "env": env,
        "user_decs": [],
        "model_decs": model_decs,
        "models": [],
        "tcovs": [],
        "coverage_map": [],
        "common_preconditions": (
            "公共前置提及 DATA-2；必须执行 TC-2 之后再做 TC-1"
        ),
    }


def run_group78_prep(case_dir: Path, root: Path, baseline_diff=None):
    case_dir.mkdir(parents=True, exist_ok=True)
    out = case_dir / "out"
    out.mkdir(parents=True, exist_ok=True)
    (out / vocab.RULES_TXT).write_text("规则占位\n", encoding="utf-8")
    request = prepare.PrepReviewRequest(
        root=root,
        out_dir=out,
        basis=(tmp_basis_file(case_dir),),
        sources=(),
        user_summary=None,
        mech_report=tmp_mech_report([], case_dir),
        baseline_diff=baseline_diff,
    )
    code, stdout = run_prep(request)
    return code, stdout, out


class Group78Tests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def _attachment(self, out: Path, group: int) -> str:
        text = (
            out / vocab.BRIEF_MD_TEMPLATE.format(group)
        ).read_text(encoding="utf-8")
        return section_between(text, "## 本组专属附件")

    def test_group7_tp_tc_context_and_direct_successors(self):
        root = write_group456_root(
            self.tmp / "g7-ctx-root", **group78_fixture()
        )
        code, stdout, out = run_group78_prep(self.tmp / "g7-ctx-case", root)
        self.assertEqual(code, 0, stdout)
        attach = self._attachment(out, 7)
        self.assertIn("### g7-tp-tc-context", attach)
        section = _section(attach, "### g7-tp-tc-context", "### ")
        tp1_line = next(
            line for line in section.splitlines()
            if line.startswith("- TP-1｜")
        )
        self.assertIn("direct_successors=TP-2", tp1_line)
        self.assertIn("ordered_tc_refs=1:TC-1、2:TC-2", tp1_line)
        self.assertIn("executor=脚本", tp1_line)
        self.assertIn("change_scope=只读", tp1_line)
        tp2_line = next(
            line for line in section.splitlines()
            if line.startswith("- TP-2｜")
        )
        self.assertIn("pre_tp_refs=TP-1", tp2_line)
        self.assertIn("direct_successors=（无）", tp2_line)
        tc1_line = next(
            line for line in section.splitlines()
            if line.startswith("- TC-1｜")
        )
        self.assertIn(
            "host_tps=TP-1（executor：脚本，位次：1）", tc1_line
        )
        self.assertIn("preconditions=在 TC-3 之后；不能提 TC-2", tc1_line)
        self.assertIn("assertion_layer=落在输出上", tc1_line)

    def test_group7_pair_matrix_conditions(self):
        parts = group78_fixture()
        parts["procs"][0]["relation"] = "接下来执行 TP-2 与 TP-3"
        root = write_group456_root(self.tmp / "g7-pair-root", **parts)
        code, stdout, out = run_group78_prep(self.tmp / "g7-pair-case", root)
        self.assertEqual(code, 0, stdout)
        attach = self._attachment(out, 7)
        self.assertIn("### g7-tp-pair-matrix", attach)
        section = _section(attach, "### g7-tp-pair-matrix", "### ")
        lines = section.splitlines()
        pair12 = [
            line for line in lines if line.startswith("- TP-1 ↔ TP-2｜")
        ]
        pair13 = [
            line for line in lines if line.startswith("- TP-1 ↔ TP-3｜")
        ]
        self.assertEqual(len(pair12), 1, section)
        self.assertEqual(len(pair13), 1, section)
        self.assertIn("TP-2.pre_tp_refs=TP-1", pair12[0])
        self.assertIn("共享 data_refs=DATA-1", pair12[0])
        self.assertIn("共享 env_refs=（无）", pair12[0])
        self.assertIn("TP-1.relation=接下来执行 TP-2 与 TP-3", pair13[0])
        self.assertIn("TP-3.change_scope=会写", pair13[0])
        self.assertFalse(
            any(
                line.startswith("- TP-2 ↔ TP-3｜")
                or line.startswith("- TP-3 ↔ TP-2｜")
                for line in lines
            ),
            section,
        )
        self.assertNotIn("TP-2 ↔ TP-3", section)
        self.assertNotIn("TP-3 ↔ TP-2", section)

    def test_group7_pair_matrix_common_pre_tp_and_env(self):
        procs = [
            {
                "id": "TP-1",
                "english_name": "tp_one",
                "goal": "流程一",
                "executor": "脚本",
                "change_scope": "只读",
                "startup": "启动服务",
                "ordered_tc_refs": ["TC-1"],
                "relation": "无",
                "stop_and_teardown": "无",
                "env_refs": ["ENV-1"],
                "data_refs": [],
                "pre_tp_refs": [],
            },
            {
                "id": "TP-2",
                "english_name": "tp_two",
                "goal": "流程二",
                "executor": "脚本",
                "change_scope": "只读",
                "startup": "启动服务",
                "ordered_tc_refs": ["TC-2"],
                "relation": "无",
                "stop_and_teardown": "无",
                "env_refs": [],
                "data_refs": [],
                "pre_tp_refs": ["TP-1"],
            },
            {
                "id": "TP-3",
                "english_name": "tp_three",
                "goal": "流程三",
                "executor": "脚本",
                "change_scope": "会\n写  ",
                "startup": "启动服务",
                "ordered_tc_refs": ["TC-3"],
                "relation": "无",
                "stop_and_teardown": "无",
                "env_refs": ["ENV-1"],
                "data_refs": [],
                "pre_tp_refs": ["TP-1"],
            },
        ]
        root = write_group456_root(
            self.tmp / "g7-pair45-root",
            procs=procs,
            cases=[
                make_case("TC-1"),
                make_case("TC-2"),
                make_case("TC-3"),
            ],
            env=[
                {
                    "id": "ENV-1",
                    "english_name": "order_env",
                    "item_name": "订单服务",
                    "description": "可启动服务",
                }
            ],
        )
        code, stdout, out = run_group78_prep(
            self.tmp / "g7-pair45-case", root
        )
        self.assertEqual(code, 0, stdout)
        section = _section(
            self._attachment(out, 7), "### g7-tp-pair-matrix", "### "
        )
        lines = section.splitlines()

        def pair_line(a: str, b: str) -> str:
            matched = [
                line for line in lines
                if line.startswith(f"- {a} ↔ {b}｜")
            ]
            self.assertEqual(len(matched), 1, section)
            return matched[0]

        line23 = pair_line("TP-2", "TP-3")
        self.assertIn("满足条件=④", line23)
        line13 = pair_line("TP-1", "TP-3")
        self.assertIn("满足条件=③、⑤", line13)
        self.assertIn("TP-3.change_scope=会 写", line13)
        line12 = pair_line("TP-1", "TP-2")
        self.assertIn("满足条件=③", line12)

    def test_group7_pre_ref_candidates_and_adjacent(self):
        state_model = {
            "id": "TM-1",
            "english_name": "state_model",
            "goal": "验证状态迁移",
            "model_form": "状态转移",
            "risk_level": "中",
            "strategy": {
                "techniques": ["状态转移测试"],
                "note": "状态说明",
                "variant": "全转移",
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
                    "action": "写记录",
                    "valid": True,
                }
            ],
        }
        tcov = {
            "id": "TCOV-1",
            "english_name": "tcov_state",
            "description": "覆盖 T1",
            "technique": "状态转移测试",
            "variant": "全转移",
            "trace_refs": [
                {"tm_ref": "TM-1", "element_ids": ["T1"]}
            ],
            "infeasible_reason": "",
        }
        parts = group78_fixture()
        parts["models"] = [state_model]
        parts["tcovs"] = [tcov]
        parts["coverage_map"] = [{"tcov": "TCOV-1", "tc_refs": ["TC-1"]}]
        parts["procs"][0]["startup"] = "准备 DATA-1，先完成 TC-4"
        parts["cases"][0]["preconditions"] = (
            "在 TC-3 之后；不能提 TC-2；先做 TC-5 至 TC-6"
        )
        root = write_group456_root(self.tmp / "g7-pre-root", **parts)
        code, stdout, out = run_group78_prep(self.tmp / "g7-pre-case", root)
        self.assertEqual(code, 0, stdout)
        attach = self._attachment(out, 7)
        self.assertIn("### g7-pre-ref-candidates", attach)
        section = _section(attach, "### g7-pre-ref-candidates", "### ")
        self.assertIn(
            "候选 TC-3｜来源=preconditions｜分句=在 TC-3 之后", section
        )
        self.assertIn(
            "候选 TC-2｜来源=preconditions｜分句=不能提 TC-2", section
        )
        self.assertIn(
            "候选 TC-4｜来源=TP-1.startup｜分句=准备 DATA-1，先完成 TC-4",
            section,
        )
        self.assertIn(
            "候选 TC-5｜来源=preconditions｜分句=先做 TC-5 至 TC-6", section
        )
        self.assertIn(
            "候选 TC-6｜来源=preconditions｜分句=先做 TC-5 至 TC-6", section
        )
        self.assertIn("候选含否定/条件句，必须读原句判断", section)
        adj_line = next(
            line for line in section.splitlines()
            if "TC-1 → TC-2" in line
        )
        self.assertIn(
            "TC-1.preconditions=在 TC-3 之后；不能提 TC-2", adj_line
        )
        self.assertIn("TC-2.preconditions=按顺序", adj_line)
        self.assertIn(
            "模型转换参考，非 TC 实际结束状态断言", section
        )
        self.assertIn("from=待支付", section)
        self.assertIn("event=支付", section)
        self.assertIn("to=已支付", section)

    def test_group7_data_reset_pairs_and_text_hint(self):
        parts = group78_fixture()
        parts["procs"][2]["startup"] = "启动独立服务，清理 DATA-2"
        root = write_group456_root(self.tmp / "g7-reset-root", **parts)
        code, stdout, out = run_group78_prep(self.tmp / "g7-reset-case", root)
        self.assertEqual(code, 0, stdout)
        attach = self._attachment(out, 7)
        self.assertIn("### g7-data-reset-pairs", attach)
        section = _section(attach, "### g7-data-reset-pairs", "### ")
        self.assertIn("- direct TC：TC-1、TC-3", section)
        self.assertIn(
            "- via_tp：TP-1（TC-1、TC-2）；TP-2（TC-3）", section
        )
        self.assertIn("- text_only TC：TC-2", section)
        data2_block = section.split("DATA-2｜", 1)[1].split(
            "按 TP 位次的复位相邻对照：", 1
        )[0]
        self.assertIn("- text_only TP：TP-3", data2_block)
        lines = section.splitlines()
        tc1_row = next(
            line for line in lines
            if line.startswith("- DATA-1｜TP-1｜位次=1｜TC-1｜")
        )
        self.assertIn("紧邻下一条 TC：id=TC-2", tc1_row)
        self.assertIn("preconditions=按顺序", tc1_row)
        self.assertIn("input=修改 DATA-1 的数据", tc1_row)
        tc2_row = next(
            line for line in lines
            if line.startswith("- DATA-1｜TP-1｜位次=2｜TC-2｜")
        )
        self.assertIn("input=修改 DATA-1 的数据", tc2_row)
        self.assertIn("text_hint=true", tc2_row)
        self.assertIn("后继：TP 末位", tc2_row)
        self.assertIn("模型待判顺序：TP-2 首条 TC-3", tc2_row)
        self.assertIn("stop_and_teardown=清理", tc2_row)
        self.assertIn(
            "common_preconditions=公共前置提及 DATA-2；必须执行 TC-2 之后再做 TC-1",
            tc2_row,
        )
        data2_row = next(
            line for line in lines
            if line.startswith("- DATA-2｜TP-1｜位次=1｜TC-1｜")
        )
        self.assertIn("reset_requirement=每个用例前清空", data2_row)
        self.assertNotIn("text_hint=true", data2_row)

    def test_group7_ref_diff_token_and_env(self):
        parts = group78_fixture()
        parts["model_decs"] = parts["model_decs"] + [
            make_dec(
                "DEC-6",
                "第 0 步  风险定为中",
                step="第 0 步",
                rationale="含  双空格\n换行",
            )
        ]
        root = write_group456_root(self.tmp / "g7-diff-root", **parts)
        code, stdout, out = run_group78_prep(self.tmp / "g7-diff-case", root)
        self.assertEqual(code, 0, stdout)
        attach = self._attachment(out, 7)
        self.assertIn("### g7-data-env-ref-diff", attach)
        section = _section(attach, "### g7-data-env-ref-diff", "### ")
        tc1_row = next(
            line for line in section.splitlines()
            if line.startswith("- TC-1｜M_DATA=")
        )
        self.assertIn("M_DATA=DATA-1、DATA-2", tc1_row)
        self.assertIn("R_DATA=DATA-1", tc1_row)
        self.assertIn("M_DATA - R_DATA=DATA-2", tc1_row)
        self.assertIn("R_DATA - M_DATA=（无）", tc1_row)
        self.assertIn(
            "M_DATA - R_DATA 原分句：DATA-2｜分句=先做 DATA-1 再写 DATA-2",
            section,
        )
        common_line = next(
            line for line in section.splitlines()
            if line.startswith("common_preconditions｜")
        )
        self.assertIn("DATA-2", common_line)
        self.assertIn("TC-2", common_line)
        self.assertIn("orders_table → DATA-1", section)
        self.assertIn("仅提示，本身不产生不符合", section)
        env_section = _section(
            attach, "### ENV 清单与第 0 步 DEC", "### "
        )
        self.assertLess(
            env_section.index("ENV-1"), env_section.index("ENV-2")
        )
        self.assertIn("item_name=订单服务", env_section)
        self.assertIn("item_name=日志目录", env_section)
        self.assertIn("DEC-6", env_section)
        self.assertIn("第 0 步", env_section)
        self.assertIn("decision=第 0 步  风险定为中", env_section)
        self.assertIn("rationale=含  双空格\n换行", env_section)

    def test_group8_chains_reverse_index_and_baseline(self):
        parts = group78_fixture()
        parts["model_decs"] = parts["model_decs"] + [
            make_dec("DEC-11", "只参考 DEC-10")
        ]
        root = write_group456_root(self.tmp / "g8-root", **parts)
        code, stdout, out = run_group78_prep(self.tmp / "g8-case", root)
        self.assertEqual(code, 0, stdout)
        attach = self._attachment(out, 8)
        self.assertIn("### 订正链末端对照表", attach)
        chain_section = _section(
            attach, "### 订正链末端对照表", "### "
        )
        dec4_line = next(
            line for line in chain_section.splitlines()
            if line.startswith("DEC-4：")
        )
        self.assertIn("链 DEC-4 → DEC-2", dec4_line)
        self.assertIn("末端 DEC-2（已撤销，不作为有效约定）", dec4_line)
        dec1_line = next(
            line for line in chain_section.splitlines()
            if line.startswith("DEC-1：")
        )
        self.assertIn("末端 DEC-1（有效末端）", dec1_line)
        dec2_line = next(
            line for line in chain_section.splitlines()
            if line.startswith("DEC-2：")
        )
        self.assertIn(
            "末端 DEC-2（已撤销，不作为有效约定）", dec2_line
        )
        self.assertIn("撤销 DEC-4：不再采用", dec2_line)

        self.assertIn("### DEC 文本互提反向索引", attach)
        reverse_section = _section(
            attach, "### DEC 文本互提反向索引", "### "
        )
        self.assertIn("DEC-1 ← DEC-3", reverse_section)
        self.assertIn("DEC-1 ← DEC-5", reverse_section)
        rev_lines = reverse_section.splitlines()
        start = rev_lines.index("DEC-1：")
        block = []
        for line in rev_lines[start + 1:]:
            if not line.startswith("- "):
                break
            block.append(line)
        self.assertTrue(block, reverse_section)
        block_text = "\n".join(block)
        self.assertNotIn("DEC-11", block_text)
        self.assertNotIn("DEC-1 ← DEC-11", reverse_section)

        base_section = _section(
            attach, "### baseline_diff 与 DEC 变更清单", "### "
        )
        self.assertIn("未提供基线 diff", base_section)
        self.assertIn(
            "本轮新增 model_decisions / 本轮修改 user_decisions 清单：未提供",
            base_section,
        )
        user_section = _section(attach, "### 用户输入摘要", "### ")
        self.assertIn("未提供", user_section)

        baseline_path = self.tmp / "baseline.json"
        baseline_path.write_text(
            json.dumps(
                {"base_rev": "abc123", "empty_tree": False},
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        code2, stdout2, out2 = run_group78_prep(
            self.tmp / "g8-base-case", root, baseline_diff=baseline_path
        )
        self.assertEqual(code2, 0, stdout2)
        attach2 = self._attachment(out2, 8)
        base_section2 = _section(
            attach2, "### baseline_diff 与 DEC 变更清单", "### "
        )
        self.assertIn(str(baseline_path.resolve()), base_section2)
        self.assertIn("base_rev=abc123", base_section2)
        self.assertIn("empty_tree=false", base_section2)
        self.assertIn(
            "仅为基线以来累计差异，非逐条 DEC 改法记录", base_section2
        )


if __name__ == "__main__":
    unittest.main()
