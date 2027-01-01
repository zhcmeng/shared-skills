#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_docs.py 入口分派与退出码的测试。

    python tests/test-case-design/test_check_docs.py

入口只做参数解析、分派、用法与退出码；子命令行为在 tcd 模块自己的测试里。
"""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check_docs  # noqa: E402
from tcd import rereview, vocab  # noqa: E402
from tcd.checks import _rules  # noqa: E402

MODEL_FILE = "Test Model Specification.json"
CASE_FILE = "Test Case Specification.json"
PROC_FILE = "Test Procedure Specification.json"
DATA_FILE = "Test Data Requirements.json"
ENV_FILE = "Test Environment Requirements.json"
DECISION_FILE = "Decision Basis.json"


def minimal_docs():
    """六份 JSON 的最小合法数据（全部规则 0 问题）。"""
    return {
        MODEL_FILE: {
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
        CASE_FILE: {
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
        PROC_FILE: {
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
        DATA_FILE: {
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
        ENV_FILE: {
            "environment_items": [
                {
                    "id": "ENV-1",
                    "english_name": "order_env",
                    "item_name": "订单服务运行环境",
                    "description": "可启动的订单服务",
                }
            ]
        },
        DECISION_FILE: {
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


def write_docs(root, files):
    """把给定的 JSON 写进产出目录；未传入的文件不创建。"""
    root = Path(root)
    for name, data in files.items():
        path = root / name
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def run_main_capture(*argv):
    """捕获 stdout 与 stderr 调用 check_docs.main(argv)，返回 (退出码, 标准输出, 标准错误)。"""
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
        code = check_docs.main(list(argv))
    return code, out_buf.getvalue(), err_buf.getvalue()


def run_main(*argv):
    """捕获 stdout 调用 check_docs.main(argv)，返回 (退出码, 输出文本)。"""
    code, out, _err = run_main_capture(*argv)
    return code, out


def run_git(repo, *args):
    """在临时仓库里执行 git 命令，返回去空白后的标准输出。"""
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
    ).stdout.decode().strip()


class EntryUsageTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def test_no_args_and_unknown_commands_exit_2(self):
        for argv in (
            [],
            ["--rules", "extra"],
            ["--rules", str(self.tmp)],
            ["prep-review", "x"],
            ["--bogus"],
            ["--legacy-keyword"],
        ):
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2, out)
                self.assertIn("用法", out)
                self.assertIn(check_docs.USAGE.splitlines()[0], out)

        code, out = run_main()
        self.assertEqual(code, 2)
        for word in (
            "issue",
            "overview",
            "names",
            "prep-review",
            "reconcile",
            "aggregate-reports",
            "check_docs.py diff",
            "check_docs.py prep-rereview",
            "退出码",
        ):
            self.assertIn(word, out)
        self.assertNotIn("其余子命令在后续子阶段提供。", out)

    def test_main_prefers_utf8_streams(self):
        buf = io.StringIO()
        with mock.patch.object(check_docs.report, "prefer_utf8") as prefer:
            with contextlib.redirect_stdout(buf):
                code = check_docs.main([])
        self.assertEqual(code, 2)
        self.assertEqual(
            [call.args[0] for call in prefer.call_args_list],
            [buf, sys.stderr],
        )
        self.assertIn("用法：", buf.getvalue())

        with mock.patch.object(check_docs.report, "prefer_utf8"):
            with mock.patch.object(sys, "argv", ["check_docs.py"]):
                buf2 = io.StringIO()
                with contextlib.redirect_stdout(buf2):
                    code = check_docs.main()
        self.assertEqual(code, 2)
        self.assertIn("用法：", buf2.getvalue())

    def test_issue_dispatch_and_arg_errors(self):
        write_docs(self.tmp, {MODEL_FILE: {"models": [{"id": "TM-1"}]}})
        root = str(self.tmp)

        self.assertEqual(run_main("issue", root, "TM-"), (0, "TM-2\n"))
        self.assertEqual(
            run_main("issue", root, "TM-", "--count", "3"),
            (0, "TM-2\nTM-3\nTM-4\n"),
        )

        for bad_count in ("0", "-1"):
            with self.subTest(count=bad_count):
                code, out = run_main(
                    "issue", root, "TM-", "--count", bad_count
                )
                self.assertEqual(code, 2)
                self.assertIn("--count 必须是正整数", out)

        for argv in (
            ["issue", root, "TM-", "--count", "abc"],
            ["issue", root, "TM-", "--count"],
            ["issue", root, "TM-", "--count", "1", "--count", "2"],
            ["issue", root],
            ["issue", root, "TM-", "extra"],
            ["issue", root, "TM-", "--bogus"],
        ):
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2, out)
                self.assertIn("用法", out)

    def test_issue_prefix_hint_via_entry(self):
        code, out = run_main("issue", str(self.tmp), "TC")
        self.assertEqual(code, 2)
        self.assertIn("不认识的编号前缀：TC", out)
        self.assertIn("是不是漏了结尾的 -？", out)

    def test_overview_dispatch(self):
        root = str(self.tmp)
        code, out = run_main("overview", root)
        self.assertEqual(code, 0)
        self.assertIn("| 前缀 | A 水位 | B 水位 | 下一号 |", out)

        for argv in (
            ["overview"],
            ["overview", root, "extra"],
            ["overview", root, "--x"],
        ):
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2, out)
                self.assertIn("用法", out)

    def test_names_dispatch_and_arg_errors(self):
        write_docs(
            self.tmp,
            {
                CASE_FILE: {
                    "cases": [{"id": "TC-1", "english_name": "登录成功"}]
                },
                PROC_FILE: {
                    "procedures": [
                        {
                            "id": "TP-1",
                            "executor": "控制器",
                            "ordered_tc_refs": ["TC-1"],
                        }
                    ]
                },
            },
        )
        root = str(self.tmp)

        code, out = run_main("names", root)
        self.assertEqual(code, 0)
        self.assertEqual(
            json.loads(out)[0]["dir_name"], ["tp01-01-TC-1-登录成功"]
        )

        target = self.tmp / "names.json"
        code, out = run_main("names", root, "--out", str(target))
        self.assertEqual(code, 0)
        self.assertEqual(out, "")
        self.assertTrue(target.is_file())
        self.assertEqual(
            json.loads(target.read_text(encoding="utf-8")),
            json.loads(run_main("names", root)[1]),
        )

        for argv in (
            ["names", root, "--out"],
            ["names", root, "--out", str(self.tmp / "a"), "--out", "b"],
            ["names", root, "extra"],
            ["names", root, "--bogus"],
        ):
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2, out)
                self.assertIn("用法", out)

    def test_input_errors_come_back_as_exit_2(self):
        code, out, err = run_main_capture(
            "issue", str(self.tmp / "missing"), "TC-"
        )
        self.assertEqual(code, 2)
        self.assertIn("读不到目录：", out)
        self.assertNotIn("Traceback", err)
        self.assertNotIn("Traceback", out)

        write_docs(
            self.tmp,
            {CASE_FILE: {"cases": [{"id": "TC-1", "english_name": "x"}]}},
        )
        code, out, err = run_main_capture("names", str(self.tmp))
        self.assertEqual(code, 2)
        self.assertIn("缺文件：Test Procedure Specification.json", out)
        self.assertNotIn("Traceback", err)
        self.assertNotIn("Traceback", out)

    def test_output_safe_text_through_entry(self):
        write_docs(
            self.tmp,
            {
                CASE_FILE: {
                    "cases": [
                        {"id": "TC-1", "english_name": "登录" + chr(0x1F600)}
                    ]
                },
                PROC_FILE: {
                    "procedures": [
                        {
                            "id": "TP-1",
                            "executor": "控制器",
                            "ordered_tc_refs": ["TC-1"],
                        }
                    ]
                },
            },
        )
        code, out = run_main("names", str(self.tmp))
        self.assertEqual(code, 0)
        self.assertIn("<U+1F600>", out)
        self.assertNotIn(chr(0x1F600), out)

    def test_rules_command(self):
        code, out = run_main("--rules")
        self.assertEqual(code, 0)
        self.assertIn("用法：", out)
        self.assertIn(
            "退出码：0 成功；1 有机械错误；2 用法、输入或环境错误。", out
        )
        for word in (
            "B1",
            "B29",
            "--legacy-keyword",
            "Decision Basis.json",
            "prep-review",
            "reconcile",
            "aggregate-reports",
            "机械检查未退 0",
            "diff",
            "prep-rereview",
            "reroute_to_full: true",
            "复审降级阈值",
        ):
            self.assertIn(word, out)
        self.assertNotIn("其余子命令在后续子阶段提供。", out)
        for rule_id, _level, title, _description in vocab.RULES:
            self.assertIn(f"  {rule_id} [", out)
            expected_level = "warn" if rule_id == "W1" else "err"
            self.assertIn(f"  {rule_id} [{expected_level}] {title}：", out)
        for line in check_docs.USAGE.splitlines():
            self.assertIn(line, out)
        self.assertEqual(
            check_docs.USAGE.splitlines(), list(_rules._USAGE_LINES)
        )

        for argv in (["--rules", "extra"], ["--rules", str(self.tmp)]):
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2)
                self.assertIn("--rules 不接受其它参数。", out)
                self.assertIn("用法", out)

        # main(None) 仍按 sys.argv 分派
        with mock.patch.object(sys, "argv", ["check_docs.py", "--rules"]):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = check_docs.main()
        self.assertEqual(code, 0)
        self.assertIn("B1", buf.getvalue())

    def test_default_check_dispatch_and_usage_errors(self):
        # 空目录（六份缺失）→ 2
        code, out = run_main(str(self.tmp))
        self.assertEqual(code, 2, out)
        self.assertIn("缺文件：", out)

        # 不存在目录 → 2
        code, out = run_main(str(self.tmp / "missing"))
        self.assertEqual(code, 2, out)
        self.assertIn("读不到目录：", out)

        # 最小合法六份 → 0，第一行是汇总行
        write_docs(self.tmp, minimal_docs())
        code, out = run_main(str(self.tmp))
        self.assertEqual(code, 0, out)
        self.assertEqual(out.splitlines()[0], "机械检查：0 个错误，0 个提示。")

        # 选项与位置参数任意顺序，解析结果原样交给 checks.cmd_check
        json_path = self.tmp / "report.json"
        with mock.patch.object(
            check_docs.checks, "cmd_check", return_value=0
        ) as cmd:
            code, out = run_main(
                "--json-report", str(json_path),
                str(self.tmp),
                "--legacy-keyword", "词甲", "词乙",
                "--base", "HEAD",
            )
        self.assertEqual(code, 0)
        cmd.assert_called_once_with(
            self.tmp, ["词甲", "词乙"], "HEAD", json_path
        )

        # 无位置参数（只有 --json-report x）→ 2
        code, out = run_main("--json-report", "x")
        self.assertEqual(code, 2)
        self.assertIn("默认检查需要恰好一个位置参数：<产出目录>。", out)
        self.assertIn("用法", out)

        # 两个位置参数 → 2
        code, out = run_main(str(self.tmp), str(self.tmp))
        self.assertEqual(code, 2)
        self.assertIn("默认检查需要恰好一个位置参数：<产出目录>。", out)

        # 未知选项 → 2
        code, out = run_main(str(self.tmp), "--bogus")
        self.assertEqual(code, 2)
        self.assertIn("不认识的参数：--bogus", out)

        bad_cases = (
            (
                [str(self.tmp), "--json-report"],
                "--json-report 后面要跟一个文件路径。",
            ),
            (
                [
                    str(self.tmp),
                    "--json-report", "a.json",
                    "--json-report", "b.json",
                ],
                "--json-report 只能出现一次。",
            ),
            ([str(self.tmp), "--base"], "--base 后面要跟一个提交号。"),
            (
                [str(self.tmp), "--base", "HEAD", "--base", "HEAD"],
                "--base 只能出现一次。",
            ),
        )
        for argv, message in bad_cases:
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2, out)
                self.assertIn(message, out)
                self.assertIn("用法", out)

    def test_legacy_keyword_parsing(self):
        data = minimal_docs()
        data[CASE_FILE]["cases"][0]["goal"] = "旧词甲 prior keyword"
        data[CASE_FILE]["cases"][0]["input"] = "旧词乙"
        write_docs(self.tmp, data)

        code, out = run_main(
            str(self.tmp), "--legacy-keyword", "旧词甲", "旧词乙"
        )
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count("[err] B26"), 2)

        # 关键词列表在 --json-report 前结束
        report_path = self.tmp / "legacy-report.json"
        code, out = run_main(
            "--legacy-keyword", "旧词甲",
            "--json-report", str(report_path),
            str(self.tmp),
        )
        self.assertEqual(code, 1, out)
        self.assertTrue(report_path.is_file())
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertEqual(len(payload["issues"]), 1)
        self.assertEqual(payload["issues"][0]["rule"], "B26")

        # 同一词传两次只报一条（JSON 报告 issues 计数）
        dup_path = self.tmp / "legacy-dup.json"
        code, out = run_main(
            str(self.tmp), "--legacy-keyword", "旧词甲", "旧词甲",
            "--json-report", str(dup_path),
        )
        self.assertEqual(code, 1, out)
        issues = json.loads(dup_path.read_text(encoding="utf-8"))["issues"]
        self.assertEqual(
            [issue["rule"] for issue in issues], ["B26"]
        )

        # 关键词去重保序后传给 checks.cmd_check
        with mock.patch.object(
            check_docs.checks, "cmd_check", return_value=0
        ) as cmd:
            code, out = run_main(
                str(self.tmp), "--legacy-keyword",
                "旧词甲", "旧词乙", "旧词甲",
            )
        self.assertEqual(code, 0)
        cmd.assert_called_once_with(
            self.tmp, ["旧词甲", "旧词乙"], None, None
        )

        # 未传 --legacy-keyword 时不扫描
        code, out = run_main(str(self.tmp))
        self.assertEqual(code, 0, out)
        self.assertNotIn("B26", out)

        bad_cases = (
            (
                [str(self.tmp), "--legacy-keyword", ""],
                "--legacy-keyword 的关键词不能是空串或纯空白。",
            ),
            (
                [str(self.tmp), "--legacy-keyword", "   "],
                "--legacy-keyword 的关键词不能是空串或纯空白。",
            ),
            (
                ["--legacy-keyword", "--json-report", "x", str(self.tmp)],
                "--legacy-keyword 后面至少要跟一个关键词。",
            ),
            (
                [
                    str(self.tmp), "--legacy-keyword", "-x",
                ],
                "--legacy-keyword 后面至少要跟一个关键词。",
            ),
            (
                [
                    "--legacy-keyword", "旧词甲",
                    "--legacy-keyword", "旧词乙",
                    str(self.tmp),
                ],
                "--legacy-keyword 只能出现一次。",
            ),
            (
                [str(self.tmp), "--legacy-keyword", "旧词甲", "-x"],
                "不认识的参数：-x",
            ),
        )
        for argv, message in bad_cases:
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2, out)
                self.assertIn(message, out)
                self.assertIn("用法", out)

    def test_json_report_option(self):
        data = minimal_docs()
        data[CASE_FILE]["cases"][0]["input"] = "待定"
        write_docs(self.tmp, data)

        report_path = self.tmp / "report.json"
        code, out = run_main(
            str(self.tmp), "--json-report", str(report_path)
        )
        self.assertEqual(code, 1, out)
        self.assertIn("[err] B16", out)
        self.assertEqual(out.splitlines()[0], "机械检查：1 个错误，0 个提示。")
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertEqual(list(payload.keys()), ["issues"])
        self.assertEqual(len(payload["issues"]), 1)
        issue = payload["issues"][0]
        self.assertEqual(
            list(issue.keys()),
            ["file", "entry_id", "field", "rule", "level", "message"],
        )
        for key in issue:
            self.assertIsInstance(issue[key], str)
        self.assertEqual(issue["rule"], "B16")
        self.assertEqual(issue["level"], "err")
        self.assertEqual(issue["entry_id"], "TC-1")
        self.assertEqual(issue["field"], "cases[0].input")

        # 写不了报告文件 → 2，人读报告仍已打印
        bad_path = self.tmp / "no_such_dir" / "report.json"
        code, out = run_main(str(self.tmp), "--json-report", str(bad_path))
        self.assertEqual(code, 2, out)
        self.assertIn("写不了报告文件：", out)
        self.assertIn("[err] B16", out)
        self.assertEqual(out.splitlines()[0], "机械检查：1 个错误，0 个提示。")
        self.assertFalse(bad_path.exists())

    def test_default_check_missing_files_exit_2(self):
        report_path = self.tmp / "report.json"
        code, out, err = run_main_capture(
            str(self.tmp), "--json-report", str(report_path)
        )
        self.assertEqual(code, 2, out)
        self.assertIn("缺文件：", out)
        self.assertNotIn("Traceback", err)
        self.assertNotIn("Traceback", out)
        self.assertFalse(report_path.exists())

        partial = self.tmp / "partial"
        partial.mkdir()
        write_docs(partial, {MODEL_FILE: minimal_docs()[MODEL_FILE]})
        code, out, err = run_main_capture(str(partial))
        self.assertEqual(code, 2, out)
        self.assertIn("缺文件：", out)
        self.assertNotIn("Traceback", err)
        self.assertNotIn("Traceback", out)

    def test_option_value_starting_with_dash(self):
        docs = self.tmp / "dash_docs"
        docs.mkdir()
        write_docs(docs, minimal_docs())
        code, out, err = run_main_capture(str(docs), "--base", "-x")
        self.assertEqual(code, 2, out)
        self.assertIn("读不了基线：-x", out)
        self.assertNotIn("机械检查：", out)
        self.assertNotIn("Traceback", err)
        self.assertNotIn("Traceback", out)


class NewSubcommandEntryTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def _make_root(self):
        root = self.tmp / "root"
        root.mkdir()
        write_docs(root, minimal_docs())
        return root

    def _basis_file(self):
        basis = self.tmp / "basis.txt"
        basis.write_text("依据文件第一行\n", encoding="utf-8")
        return basis

    def _make_out(self, name="out"):
        out = self.tmp / name
        out.mkdir()
        (out / "rules.txt").write_text("规则占位\n", encoding="utf-8")
        return out

    @staticmethod
    def _make_reconcile_out(out, skip_report=None):
        out.mkdir()
        for n in range(1, 9):
            (out / vocab.BRIEF_MD_TEMPLATE.format(n)).write_text(
                f"# brief\n\n{vocab.BRIEF_KEYS_HEADING}\nTC-{n}\n\n## 材料\n",
                encoding="utf-8",
            )
            if skip_report == n:
                continue
            (out / vocab.REPORT_MD_TEMPLATE.format(n)).write_text(
                f"判据核对通过\n\n{vocab.CHECKED_HEADING}\nTC-{n}\n",
                encoding="utf-8",
            )

    def test_new_subcommand_usage_errors(self):
        cases = (
            ["prep-review"],
            ["prep-review", str(self.tmp)],
            ["prep-review", str(self.tmp), "--out"],
            ["prep-review", str(self.tmp), "--out", str(self.tmp / "o")],
            ["prep-review", "a", "b", "--out", "o", "--basis", "x"],
            [
                "prep-review", str(self.tmp),
                "--out", "o", "--basis", "x", "--out", "o2",
            ],
            ["reconcile"],
            ["reconcile", "--out"],
            ["reconcile", "--out", str(self.tmp), "--brief", "b"],
            ["reconcile", "--out", str(self.tmp), "--report", "r"],
            ["reconcile", "--out", str(self.tmp), "extra"],
            ["aggregate-reports"],
            ["aggregate-reports", "--out", str(self.tmp), "extra"],
            [
                "aggregate-reports",
                "--out", str(self.tmp), "--out", str(self.tmp),
            ],
            ["prep-review", "x"],
        )
        for argv in cases:
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2, out)
                self.assertIn("用法", out)

    def test_prep_review_entry_runs_default_check_when_no_mech_report(self):
        root = self._make_root()
        out = self._make_out()
        basis = self._basis_file()
        with mock.patch.object(
            check_docs.checks, "cmd_check", wraps=check_docs.checks.cmd_check
        ) as cmd:
            code, text = run_main(
                "prep-review",
                str(root), "--out", str(out), "--basis", str(basis),
            )
        self.assertEqual(code, 0, text)
        cmd.assert_called_once()
        json_path = Path(cmd.call_args.args[3])
        self.assertTrue(json_path.name.startswith("tcd-mech-"))
        self.assertFalse(json_path.exists())
        self.assertEqual(
            json_path.parent.resolve(),
            Path(tempfile.gettempdir()).resolve(),
        )
        for name in (
            "shared.md",
            "warn.txt",
            "overall-brief.md",
            "brief-1.md",
            "brief-8.md",
        ):
            self.assertTrue((out / name).is_file(), name)
        self.assertFalse((out / "mech-report.json").exists())
        self.assertFalse((out / "mech-report.txt").exists())
        self.assertEqual(list(out.glob("tcd-mech-*")), [])

    def test_prep_review_entry_mech_failure_exit_2_and_cleanup(self):
        root = self._make_root()
        out = self._make_out()
        basis = self._basis_file()
        captured = []

        def failing_with_report(root_arg, legacy, base, json_report):
            captured.append(Path(json_report))
            Path(json_report).write_text(
                json.dumps({"issues": []}, ensure_ascii=False),
                encoding="utf-8",
            )
            return 1

        with mock.patch.object(
            check_docs.checks, "cmd_check", side_effect=failing_with_report
        ):
            code, text = run_main(
                "prep-review",
                str(root), "--out", str(out), "--basis", str(basis),
            )
        self.assertEqual(code, 2, text)
        self.assertIn("机械检查未退 0，未生成审核材料。", text)
        self.assertTrue(captured[0].name.startswith("tcd-mech-"))
        self.assertFalse(captured[0].exists())
        self.assertFalse((out / "shared.md").exists())

        captured.clear()

        def failing_with_usage(root_arg, legacy, base, json_report):
            captured.append(Path(json_report))
            return 2

        with mock.patch.object(
            check_docs.checks, "cmd_check", side_effect=failing_with_usage
        ):
            code, text = run_main(
                "prep-review",
                str(root), "--out", str(out), "--basis", str(basis),
            )
        self.assertEqual(code, 2, text)
        self.assertFalse(captured[0].exists())
        self.assertFalse((out / "shared.md").exists())

    def test_prep_review_entry_with_mech_report_skips_check(self):
        root = self._make_root()
        out = self._make_out()
        basis = self._basis_file()
        issue = {
            "file": "Test Data Requirements.json",
            "entry_id": "DATA-1",
            "field": "data_refs",
            "rule": "W1",
            "level": "warn",
            "message": "data_refs 字段未引用（文本是否提及见对照材料）",
        }
        mech = self.tmp / "mech.json"
        mech.write_text(
            json.dumps({"issues": [issue]}, ensure_ascii=False),
            encoding="utf-8",
        )
        with mock.patch.object(check_docs.checks, "cmd_check") as cmd:
            code, text = run_main(
                "prep-review",
                str(root), "--out", str(out),
                "--basis", str(basis), "--mech-report", str(mech),
            )
        self.assertEqual(code, 0, text)
        cmd.assert_not_called()
        warn_text = (out / "warn.txt").read_text(encoding="utf-8")
        self.assertIn("[warn] W1", warn_text)

        err_issue = dict(issue)
        err_issue["level"] = "err"
        err_mech = self.tmp / "mech-err.json"
        err_mech.write_text(
            json.dumps({"issues": [err_issue]}, ensure_ascii=False),
            encoding="utf-8",
        )
        out2 = self._make_out("out2")
        with mock.patch.object(check_docs.checks, "cmd_check") as cmd2:
            code, text = run_main(
                "prep-review",
                str(root), "--out", str(out2),
                "--basis", str(basis), "--mech-report", str(err_mech),
            )
        self.assertEqual(code, 2, text)
        cmd2.assert_not_called()
        self.assertFalse((out2 / "shared.md").exists())

    def test_reconcile_and_aggregate_dispatch(self):
        out = self.tmp / "out"
        self._make_reconcile_out(out)

        code, text = run_main("reconcile", "--out", str(out))
        self.assertEqual(code, 0, text)
        self.assertIn("对账通过。", text)

        code, text = run_main("aggregate-reports", "--out", str(out))
        self.assertEqual(code, 0, text)
        self.assertTrue((out / vocab.TABLE_A_MD).is_file())

        out_missing = self.tmp / "out-missing"
        self._make_reconcile_out(out_missing, skip_report=8)
        code, text = run_main("aggregate-reports", "--out", str(out_missing))
        self.assertEqual(code, 2, text)
        self.assertFalse((out_missing / vocab.TABLE_A_MD).exists())
        code, text = run_main("reconcile", "--out", str(out_missing))
        self.assertEqual(code, 1, text)

    def test_entry_rejects_unknown_option_and_missing_values(self):
        cases = (
            (
                ["reconcile", "--out", str(self.tmp), "--bogus"],
                "不认识的参数：--bogus",
            ),
            (
                ["reconcile", "--out"],
                "--out 后面要跟一个目录路径。",
            ),
            (
                ["reconcile", "--out", str(self.tmp), "--brief"],
                "--brief 后面要跟一个文件路径。",
            ),
            (
                ["aggregate-reports", "--out"],
                "--out 后面要跟一个目录路径。",
            ),
            (
                [
                    "prep-review", str(self.tmp),
                    "--out", str(self.tmp), "--basis",
                ],
                "--basis 后面要跟一个依据文件路径。",
            ),
        )
        for argv, message in cases:
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2, out)
                self.assertIn(message, out)
                self.assertIn("用法", out)


class DiffAndRereviewEntryTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def test_diff_entry_usage_errors(self):
        cases = (
            (["diff"], "diff 需要恰好一个位置参数：<产出目录>。"),
            (["diff", str(self.tmp)], "diff 需要 --base <提交>。"),
            (
                ["diff", str(self.tmp), "--base", "b"],
                "diff 需要 --out <文件>。",
            ),
            (
                ["diff", str(self.tmp), "--base", "b", "--out"],
                "--out 后面要跟一个文件。",
            ),
            (
                ["diff", "a", "b", "--base", "b", "--out", "o"],
                "diff 需要恰好一个位置参数：<产出目录>。",
            ),
            (
                [
                    "diff", str(self.tmp),
                    "--base", "b", "--out", "o", "--base", "b2",
                ],
                "--base 只能出现一次。",
            ),
            (
                [
                    "diff", str(self.tmp),
                    "--base", "b", "--head", "h", "--head", "h2",
                    "--out", "o",
                ],
                "--head 只能出现一次。",
            ),
            (
                ["diff", str(self.tmp), "--base", "", "--out", "o"],
                "--base 不能是空串。",
            ),
            (
                [
                    "diff", str(self.tmp),
                    "--base", "b", "--out", "o", "--head",
                ],
                "--head 后面要跟一个提交或工作区。",
            ),
            (
                [
                    "diff", str(self.tmp),
                    "--base", "b", "--out", "o", "--head", "",
                ],
                "--head 不能是空串。",
            ),
            (
                ["diff", str(self.tmp), "--base", "b", "--out", "o", "--bogus"],
                "不认识的参数：--bogus",
            ),
        )
        for argv, message in cases:
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2, out)
                self.assertIn(message, out)
                self.assertIn("用法", out)

    def test_prep_rereview_entry_usage_errors(self):
        cases = (
            (
                ["prep-rereview"],
                "prep-rereview 需要恰好一个位置参数：<产出目录>。",
            ),
            (
                ["prep-rereview", str(self.tmp), "--base", "b", "--basis", "x"],
                "prep-rereview 需要 --out <临时材料目录>。",
            ),
            (
                ["prep-rereview", str(self.tmp), "--out", "o", "--basis", "x"],
                "prep-rereview 需要 --base <FIX_BASE>。",
            ),
            (
                ["prep-rereview", str(self.tmp), "--base", "b", "--out", "o"],
                "prep-rereview 至少需要一个 --basis <依据文件>。",
            ),
            (
                [
                    "prep-rereview", str(self.tmp),
                    "--base", "b", "--out", "o", "--basis",
                ],
                "--basis 后面要跟一个依据文件路径。",
            ),
            (
                [
                    "prep-rereview", str(self.tmp),
                    "--base", "b", "--out", "o", "--basis", "",
                ],
                "--basis 不能是空串。",
            ),
            (
                [
                    "prep-rereview", str(self.tmp),
                    "--base", "b", "--out", "o", "--basis", "x",
                    "--out", "o2",
                ],
                "--out 只能出现一次。",
            ),
            (
                [
                    "prep-rereview", str(self.tmp),
                    "--base", "b", "--out", "o", "--basis", "x",
                    "--findings", "f", "--findings", "f2",
                ],
                "--findings 只能出现一次。",
            ),
            (
                [
                    "prep-rereview", "a", "b",
                    "--base", "b", "--out", "o", "--basis", "x",
                ],
                "prep-rereview 需要恰好一个位置参数：<产出目录>。",
            ),
            (
                [
                    "prep-rereview", str(self.tmp),
                    "--base", "b", "--out", "o", "--basis", "x", "--bogus",
                ],
                "不认识的参数：--bogus",
            ),
            (
                [
                    "prep-rereview", str(self.tmp),
                    "--base", "b", "--out", "o", "--basis", "x", "--src",
                ],
                "--src 后面要跟一个源码路径。",
            ),
        )
        for argv, message in cases:
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2, out)
                self.assertIn(message, out)
                self.assertIn("用法", out)

    def test_diff_entry_dispatch_and_dash_value(self):
        out_path = self.tmp / "o.json"
        with mock.patch.object(check_docs.diff, "cmd_diff", return_value=0) as cmd:
            code, text = run_main(
                "diff", str(self.tmp), "--base", "-x", "--out", str(out_path),
            )
        self.assertEqual(code, 0, text)
        cmd.assert_called_once_with(
            self.tmp, "-x", None, out_path,
        )

        with mock.patch.object(check_docs.diff, "cmd_diff", return_value=0) as cmd:
            code, text = run_main(
                "diff", str(self.tmp), "--base", "-x", "--head", "HEAD",
                "--out", str(out_path),
            )
        self.assertEqual(code, 0, text)
        cmd.assert_called_once_with(
            self.tmp, "-x", "HEAD", out_path,
        )

        with mock.patch.object(check_docs.diff, "cmd_diff", return_value=3) as cmd:
            code, text = run_main(
                "diff", str(self.tmp), "--base", "b", "--out", str(out_path),
            )
        self.assertEqual(code, 3, text)
        self.assertEqual(cmd.call_count, 1)

    def test_prep_rereview_entry_dispatch(self):
        root = self.tmp / "docs"
        out = self.tmp / "out"
        b1 = self.tmp / "b1.txt"
        b2 = self.tmp / "b2.txt"
        s1 = self.tmp / "s1"
        s2 = self.tmp / "s2"
        f = self.tmp / "findings.md"
        n = self.tmp / "fix-notes.md"
        u = self.tmp / "user-summary.md"

        with mock.patch.object(
            check_docs.rereview, "cmd_prep_rereview", return_value=3
        ) as cmd:
            code, text = run_main(
                "prep-rereview", str(root),
                "--base", "abc123", "--out", str(out), "--basis", str(b1),
            )
        self.assertEqual(code, 3, text)
        cmd.assert_called_once()
        self.assertEqual(
            cmd.call_args.args[0],
            rereview.PrepRereviewRequest(
                root=root,
                out_dir=out,
                base="abc123",
                basis=(b1,),
                sources=(),
                findings=None,
                fix_notes=None,
                user_summary=None,
            ),
        )

        with mock.patch.object(
            check_docs.rereview, "cmd_prep_rereview", return_value=0
        ) as cmd:
            code, text = run_main(
                "prep-rereview", str(root),
                "--base", "abc123", "--out", str(out),
                "--basis", str(b1), "--basis", str(b2),
                "--src", str(s1), "--src", str(s2),
                "--findings", str(f), "--fix-notes", str(n),
                "--user-summary", str(u),
            )
        self.assertEqual(code, 0, text)
        cmd.assert_called_once()
        self.assertEqual(
            cmd.call_args.args[0],
            rereview.PrepRereviewRequest(
                root=root,
                out_dir=out,
                base="abc123",
                basis=(b1, b2),
                sources=(s1, s2),
                findings=f,
                fix_notes=n,
                user_summary=u,
            ),
        )

    def test_diff_entry_real_smoke(self):
        root = self.tmp / "repo"
        root.mkdir()
        write_docs(root, minimal_docs())
        run_git(root, "init")
        run_git(root, "config", "user.name", "tcd-test")
        run_git(root, "config", "user.email", "tcd-test@example.com")
        run_git(root, "add", ".")
        run_git(root, "commit", "-m", "base")
        base_sha = run_git(root, "rev-parse", "HEAD")
        out_json = self.tmp / "diff.json"
        code, text = run_main(
            "diff", str(root), "--base", base_sha, "--out", str(out_json),
        )
        self.assertEqual(code, 0, text)
        self.assertIn("已写出结构化差异：", text)
        data = json.loads(out_json.read_text(encoding="utf-8"))
        self.assertEqual(data["base_rev"], base_sha)
        self.assertEqual(data["head_rev"], "工作区")

    def test_prep_rereview_entry_real_smoke(self):
        root = self.tmp / "repo"
        root.mkdir()
        write_docs(root, minimal_docs())
        run_git(root, "init")
        run_git(root, "config", "user.name", "tcd-test")
        run_git(root, "config", "user.email", "tcd-test@example.com")
        run_git(root, "add", ".")
        run_git(root, "commit", "-m", "base")
        base_sha = run_git(root, "rev-parse", "HEAD")

        out = self.tmp / "out"
        out.mkdir()
        (out / vocab.RULES_TXT).write_text("--rules 占位\n", encoding="utf-8")
        (out / vocab.FINDINGS_MD).write_text("无\n", encoding="utf-8")
        (out / vocab.FIX_NOTES_MD).write_text("无\n", encoding="utf-8")
        basis = self.tmp / "basis.md"
        basis.write_text("测试依据\n", encoding="utf-8")

        changed = minimal_docs()
        changed[CASE_FILE]["cases"][0]["goal"] = "修改后的支付目标"
        write_docs(root, changed)
        run_git(root, "add", ".")
        run_git(root, "commit", "-m", "fix goal")

        code, text = run_main(
            "prep-rereview", str(root), "--base", base_sha,
            "--out", str(out), "--basis", str(basis),
        )
        self.assertEqual(code, 0, text)
        brief_path = out / vocab.REREVIEW_BRIEF_MD
        diff_path = out / vocab.DIFF_JSON
        self.assertTrue(brief_path.is_file())
        self.assertTrue(diff_path.is_file())
        brief_bytes = brief_path.read_bytes()

        changed[CASE_FILE]["common_preconditions"] = "新的公共前置条件"
        write_docs(root, changed)
        run_git(root, "add", ".")
        run_git(root, "commit", "-m", "change common preconditions")

        code, text = run_main(
            "prep-rereview", str(root), "--base", base_sha,
            "--out", str(out), "--basis", str(basis),
        )
        self.assertEqual(code, 3, text)
        self.assertIn("reroute_to_full: true", text)
        self.assertEqual(brief_path.read_bytes(), brief_bytes)


if __name__ == "__main__":
    unittest.main()
