#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.prepare（prep-review 材料生成）的测试。

    python tests/test-case-design/test_prepare.py
"""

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
    return root


def tmp_basis_file(directory: Optional[Path] = None) -> Path:
    base = (
        Path(directory)
        if directory is not None
        else Path(tempfile.mkdtemp())
    )
    base.mkdir(parents=True, exist_ok=True)
    path = base / "basis-1.txt"
    path.write_text("依据文件第一行\n", encoding="utf-8")
    return path


def tmp_mech_report(issues, directory: Optional[Path] = None) -> Path:
    base = (
        Path(directory)
        if directory is not None
        else Path(tempfile.mkdtemp())
    )
    base.mkdir(parents=True, exist_ok=True)
    path = base / "mech-report.json"
    path.write_text(
        json.dumps({"issues": issues}, ensure_ascii=False),
        encoding="utf-8",
    )
    return path


def make_request(root: Path, out: Path, **overrides) -> prepare.PrepReviewRequest:
    basis = tmp_basis_file()
    kwargs = dict(
        root=root,
        out_dir=out,
        basis=(basis,),
        sources=(),
        user_summary=None,
        mech_report=tmp_mech_report([]),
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
        root = Path(tempfile.mkdtemp())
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
            if group in (1, 2, 3):
                self.assertTrue(
                    attachments.lstrip().startswith("### "), f"brief-{group}"
                )
            else:
                self.assertEqual(attachments.strip(), vocab.EMPTY_LIST_MARK)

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
        self.assertIn("上面那段", sec32)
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


if __name__ == "__main__":
    unittest.main()
