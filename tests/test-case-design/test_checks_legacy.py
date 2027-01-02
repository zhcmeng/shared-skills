#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.legacy、tcd.checks._rules 与 tcd.checks 命令层的测试。

    python tests/test-case-design/test_checks_legacy.py
"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SCRIPTS = (
    HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
)
sys.path.insert(0, str(SCRIPTS))
from tcd import checks, loader, report, vocab  # noqa: E402
from tcd.checks import _rules, legacy  # noqa: E402

F_MODEL = loader.FILE_MODEL
F_CASE = loader.FILE_CASE
F_PROC = loader.FILE_PROC
F_DATA = loader.FILE_DATA
F_ENV = loader.FILE_ENV
F_DECISION = loader.FILE_DECISION


def minimal_docs():
    """六份 JSON 的最小合法数据（全部规则 0 问题）。"""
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
        F_CASE: {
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
            "coverage_map": [
                {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-2", "tc_refs": ["TC-1"]},
            ],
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


def run_legacy(files, keywords):
    """写临时目录、load、只跑 legacy.run，返回问题元组列表。"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_docs(root, files)
        docs = loader.load(root)
        rep = report.Report()
        legacy.run(docs, keywords, rep)
        return [
            (i.rule, i.file, i.entry_id, i.field, i.message)
            for i in rep.issues
        ]


class LegacyTests(unittest.TestCase):
    def test_only_scans_when_keywords_given(self):
        data = minimal_docs()
        data[F_CASE]["cases"][0]["input"] = "旧字段提交"
        self.assertEqual(run_legacy(data, []), [])
        issues = run_legacy(data, ["旧字段"])
        self.assertEqual(len(issues), 1)
        rule, file_name, entry_id, field, message = issues[0]
        self.assertEqual(
            (rule, file_name, entry_id, field),
            (vocab.RULE_LEGACY_KEYWORD, F_CASE, "TC-1", "cases[0].input"),
        )
        self.assertIn("旧字段", message)

    def test_scope_five_files_values_only_case_sensitive(self):
        data = minimal_docs()
        data[F_MODEL]["models"][0]["goal"] = "stale model goal"
        data[F_CASE]["cases"][0]["input"] = "stale case input"
        data[F_CASE]["cases"][0]["stale_key"] = "ordinary value"
        data[F_PROC]["procedures"][0]["startup"] = "stale startup"
        data[F_DATA]["data_items"][0]["body"] = "stale body"
        data[F_ENV]["environment_items"][0]["description"] = (
            "stale description"
        )
        data[F_DECISION]["model_decisions"][0]["decision"] = "stale decision"
        data[F_DECISION]["model_decisions"][0]["rationale"] = "stale rationale"
        data[F_DECISION]["model_decisions"][0]["alternatives"] = (
            "stale alternatives"
        )

        issues = run_legacy(data, ["stale"])
        self.assertEqual(len(issues), 5)
        self.assertEqual(
            {(file_name, field) for _r, file_name, _e, field, _m in issues},
            {
                (F_MODEL, "models[0].goal"),
                (F_CASE, "cases[0].input"),
                (F_PROC, "procedures[0].startup"),
                (F_DATA, "data_items[0].body"),
                (F_ENV, "environment_items[0].description"),
            },
        )
        for _rule, file_name, _e, field, _m in issues:
            self.assertNotIn("stale_key", field)
            self.assertNotEqual(file_name, F_DECISION)

        # 区分大小写：值写 Stale，关键词 stale 不命中；反之亦然。
        upper = minimal_docs()
        upper[F_CASE]["cases"][0]["input"] = "Stale input"
        self.assertEqual(run_legacy(upper, ["stale"]), [])
        issues = run_legacy(upper, ["Stale"])
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0][3], "cases[0].input")

        lower = minimal_docs()
        lower[F_CASE]["cases"][0]["input"] = "stale input"
        self.assertEqual(run_legacy(lower, ["Stale"]), [])

    def test_snippet_and_one_issue_per_keyword_per_field(self):
        prefix = "前缀" * 20
        suffix = "后缀" * 30
        data = minimal_docs()
        data[F_CASE]["cases"][0]["goal"] = prefix + "命中词" + suffix
        issues = run_legacy(data, ["命中词"])
        self.assertEqual(len(issues), 1)
        expected_snippet = "…" + prefix[-20:] + "命中词" + suffix[:20] + "…"
        self.assertEqual(
            issues[0][4], f"命中旧口径关键词「命中词」：{expected_snippet}"
        )

        # 同一字段同一关键词出现两次只报一条。
        twice = minimal_docs()
        twice[F_CASE]["cases"][0]["goal"] = "命中词 开头 命中词 结尾"
        self.assertEqual(len(run_legacy(twice, ["命中词"])), 1)

        # 同一字段两个关键词各报一条。
        two_words = minimal_docs()
        two_words[F_CASE]["cases"][0]["goal"] = "旧口径与命中词都出现"
        issues = run_legacy(two_words, ["旧口径", "命中词"])
        self.assertEqual(len(issues), 2)
        self.assertEqual(
            [i[3] for i in issues], ["cases[0].goal", "cases[0].goal"]
        )
        self.assertIn("旧口径", issues[0][4])
        self.assertIn("命中词", issues[1][4])

        # 重复关键词传入仍只报一条。
        self.assertEqual(len(run_legacy(two_words, ["命中词", "命中词"])), 1)


class RulesTextTests(unittest.TestCase):
    def test_rules_text_contains_all_rules_words_and_thresholds(self):
        text = _rules.rules_text()
        self.assertIn(
            "check_docs.py 机械检查规则与词表（与检查同一份常量）", text
        )
        self.assertEqual(len(vocab.RULES), 60)
        for rule_id, level, title, _description in vocab.RULES:
            self.assertIn(rule_id, text)
            self.assertIn(title, text)
            self.assertEqual(
                level, vocab.LEVEL_WARN if rule_id == "W1" else vocab.LEVEL_ERR
            )
        for marker in ("B30", "B58", "B59", "W1"):
            self.assertIn(marker, text)
        self.assertIn(r"N_SWITCH_RE：^[1-9]\d*-switch$", text)
        self.assertIn(
            "阈值：DATA.body 整份内联字符数下限 30；编号区间展开上限 10000；"
            "N-switch 枚举累计候选上限 10 万（100000）；"
            "复审降级 TC 条数阈值常数 20、比例常数 0.25",
            text,
        )
        self.assertIn(
            "覆盖率 C = N÷T 的百分数保留一位小数、半位取偶，"
            "整数不写 .0；只写报告不写 JSON",
            text,
        )
        self.assertIn(
            "N-switch 的 element_ids 豁免内部重复检查"
            "（有序路径可重复经过同一转换）",
            text,
        )
        for expected_line in (
            "TABLE_WILDCARD：-",
            "TABLE_ACTIONS_FEASIBLE：Y、N",
            "TABLE_ACTIONS_INFEASIBLE：Y、N、-",
            "TREE_ROOT_ID：ROOT",
            "COMBO_PAIR_SEP：=",
        ):
            self.assertIn(expected_line, text)
        for word in (
            vocab.BANNED_WORDS
            + vocab.ENV_WORDS
            + vocab.LEAKED_WORDS
            + vocab.FUZZY_WORDS
            + vocab.TRANSCRIBE_PREFIXES
            + vocab.INPUT_PLACEHOLDERS
            + vocab.INFEASIBLE_SHELL
            + vocab.INFEASIBLE_EXCUSES
            + vocab.DEC_ALTERNATIVES_SHELL
            + vocab.DATA_DESCRIPTION_SHELL
        ):
            self.assertIn(word, text)
        self.assertIn("30", text)
        self.assertIn("10000", text)
        for flag in ("--legacy-keyword", "--base", "--json-report"):
            self.assertIn(flag, text)
        self.assertIn("Decision Basis.json", text)
        self.assertIn("豁免", text)
        self.assertTrue(text.endswith("\n"))
        for value in (
            vocab.MODEL_FORMS
            + vocab.TECHNIQUES
            + vocab.EXECUTORS
            + vocab.STRENGTHS
            + vocab.BOUNDARY_SIDES
            + vocab.BOUNDARY_METHODS
            + vocab.RISK_LEVELS
            + vocab.EQUIV_STAGES
            + vocab.EQUIV_KINDS
            + vocab.SCENARIO_KINDS
            + vocab.CHANGE_SCOPES
            + vocab.ASSERTION_LAYERS
            + vocab.DEC_SOURCES
        ):
            self.assertIn(value, text)
        self.assertIn("procedures", text)
        self.assertIn("base_values", text)
        for needle in (
            "check_docs.py prep-review <产出目录>",
            "check_docs.py reconcile --out",
            "check_docs.py aggregate-reports --out",
            "prep-review 退出码：0 成功；2 用法、输入、环境错误、机械检查未退 0 或规则文件缺失。",
            "reconcile 退出码：0 全部应审键已核对；1 缺报告、报告读不了或不是 UTF-8、缺已核对段或应审与已核对不一致；2 用法、输入或环境错误（含 brief 缺失/读不了/缺应审段/段重复/键非法、报告不是文件或已核对段重复）。",
            "aggregate-reports 退出码：0 表 A 已生成（未结构化解析只附注）；2 用法、输入、环境错误或 8 组未全部通过对账。",
            "check_docs.py diff <产出目录> --base <提交> [--head <提交或工作区>] --out <文件>",
            "check_docs.py prep-rereview <产出目录> --base <FIX_BASE> --out <临时材料目录>",
            "diff 退出码：0 结构化差异已写出；2 用法、输入或环境错误（含基线/目标提交读不到或 JSON 解析失败）。",
            "prep-rereview 退出码：0 已生成复审 brief 与对账清单；3 命中降级全量（输出 reroute_to_full: true 与命中原因，不生成复审 brief）；2 用法、输入或环境错误。",
            "复审降级阈值：S 内 TC 条数大于 min(20, ceil(0.25 × 当前 TC 总数)) 时转全量审核。",
            "默认检查的 --base：给出时读取该提交的 Decision Basis.json 检查 model_decisions 只增不改；未给出时不检查 B27。",
        ):
            self.assertIn(needle, text)
        self.assertNotIn("其余子命令在后续子阶段提供。", text)
        self.assertNotIn("N_SWITCH_TEXT_RE", text)


class ChecksCommandTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.root = self.tmp / "docs"
        self.root.mkdir()
        write_docs(self.root, minimal_docs())

    def run_check(self, root, **kwargs):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = checks.cmd_check(root, **kwargs)
        return code, buf.getvalue()

    def test_cmd_rules_exit_0(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = checks.cmd_rules()
        out = buf.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("B1", out)
        self.assertIn("  B1 [err] ", out)
        self.assertIn("B58", out)
        self.assertIn("W1", out)
        self.assertIn('""（空串）', out)
        self.assertTrue(out.endswith("\n"))

    def test_cmd_check_valid_fixture_exit_0(self):
        code, out = self.run_check(self.root)
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines()[0], "机械检查：0 个错误，0 个提示。")
        self.assertIn("覆盖率：", out)
        self.assertIn("  TM-1 状态转移[全状态]：T=2，N=2，C=100%", out)

    def test_cmd_check_nswitch_limit_exit_2_no_report(self):
        data = minimal_docs()
        data[F_MODEL]["models"][0]["strategy"]["variant"] = "1000000000-switch"
        write_docs(self.root, data)
        report_path = self.tmp / "report_nswitch.json"
        code, out = self.run_check(self.root, json_report=report_path)
        self.assertEqual(code, 2)
        self.assertIn("N-switch 枚举候选超过 10 万", out)
        self.assertNotIn("机械检查：", out)
        self.assertFalse(report_path.exists())

    def test_cmd_check_error_exit_1_and_json_report(self):
        data = minimal_docs()
        data[F_CASE]["cases"][0]["input"] = "待定"
        write_docs(self.root, data)
        report_path = self.tmp / "report.json"
        code, out = self.run_check(self.root, json_report=report_path)
        self.assertEqual(code, 1)
        self.assertIn("[err] B16", out)
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertEqual(list(payload.keys()), ["issues"])
        self.assertEqual(len(payload["issues"]), 1)
        issue = payload["issues"][0]
        self.assertEqual(
            list(issue.keys()),
            ["file", "entry_id", "field", "rule", "level", "message"],
        )
        self.assertEqual(issue["rule"], "B16")
        self.assertEqual(issue["entry_id"], "TC-1")
        self.assertEqual(issue["field"], "cases[0].input")

    def test_cmd_check_input_error_exit_2_no_report(self):
        report_path = self.tmp / "report.json"
        code, out = self.run_check(
            self.tmp / "missing", json_report=report_path
        )
        self.assertEqual(code, 2)
        self.assertIn("读不到目录：", out)
        self.assertNotIn("机械检查：", out)
        self.assertFalse(report_path.exists())

        partial = self.tmp / "partial"
        partial.mkdir()
        write_docs(partial, {F_MODEL: minimal_docs()[F_MODEL]})
        report_path2 = self.tmp / "report2.json"
        code, out = self.run_check(partial, json_report=report_path2)
        self.assertEqual(code, 2)
        self.assertIn("缺文件：", out)
        self.assertNotIn("机械检查：", out)
        self.assertFalse(report_path2.exists())

    def test_cmd_check_json_report_write_failure_exit_2(self):
        report_path = self.tmp / "no_such_dir" / "report.json"
        code, out = self.run_check(self.root, json_report=report_path)
        self.assertEqual(code, 2)
        self.assertIn("写不了报告文件：", out)
        self.assertIn("机械检查：0 个错误，0 个提示。", out)
        self.assertFalse(report_path.exists())

    def test_cmd_check_base_input_error_exit_2(self):
        report_path = self.tmp / "report.json"
        code, out = self.run_check(
            self.root, base="HEAD", json_report=report_path
        )
        self.assertEqual(code, 2)
        self.assertIn("读不了基线：", out)
        self.assertNotIn("机械检查：", out)
        self.assertFalse(report_path.exists())

    def test_cmd_check_base_option_value_starting_with_dash_exit_2(self):
        code, out = self.run_check(self.root, base="-x")
        self.assertEqual(code, 2)
        self.assertIn("读不了基线：-x", out)
        self.assertNotIn("机械检查：", out)
        self.assertNotIn("Traceback", out)

    def test_cmd_check_legacy_keyword_through_cmd(self):
        data = minimal_docs()
        data[F_CASE]["cases"][0]["goal"] = "旧口径目标"
        write_docs(self.root, data)
        code, out = self.run_check(self.root, legacy_keywords=["旧口径"])
        self.assertEqual(code, 1)
        self.assertIn("B26", out)
        code, out = self.run_check(self.root)
        self.assertEqual(code, 0)

    def test_cmd_check_runs_modules_in_design_order(self):
        design_order = [
            "schema",
            "numbering_check",
            "decisions",
            "text",
            "model_common",
            "model_state",
            "model_table",
            "model_tree",
            "model_equiv",
            "model_combo",
            "model_boundary",
            "model_scenario",
            "coverage",
            "cross",
        ]
        calls = []
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        for name in design_order + ["legacy"]:
            module = getattr(checks, name)

            def fake_run(*args, _name=name, **kwargs):
                calls.append(_name)

            stack.enter_context(mock.patch.object(module, "run", fake_run))
        self.run_check(self.root)
        self.assertEqual(calls, design_order)
        calls.clear()
        self.run_check(self.root, legacy_keywords=["旧口径"])
        self.assertEqual(calls, design_order + ["legacy"])

    def test_cmd_check_non_input_error_propagates(self):
        def boom(docs, rep):
            raise RuntimeError("check bug")

        with mock.patch.object(checks.schema, "run", boom):
            with self.assertRaises(RuntimeError) as ctx:
                self.run_check(self.root)
        self.assertEqual(str(ctx.exception), "check bug")


if __name__ == "__main__":
    unittest.main()
