#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_docs.py 入口分派与退出码的测试。

    python tests/test-case-design/test_check_docs.py

入口只做参数解析、分派、用法与退出码；子命令行为在 tcd 模块自己的测试里。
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
SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check_docs  # noqa: E402

MODEL_FILE = "Test Model Specification.json"
CASE_FILE = "Test Case Specification.json"
PROC_FILE = "Test Procedure Specification.json"


def write_docs(root, files):
    """把给定的 JSON 写进产出目录；未传入的文件不创建。"""
    root = Path(root)
    for name, data in files.items():
        path = root / name
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def run_main(*argv):
    """捕获 stdout 调用 check_docs.main(argv)，返回 (退出码, 输出文本)。"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = check_docs.main(list(argv))
    return code, buf.getvalue()


class EntryUsageTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def test_no_args_and_unknown_commands_exit_2(self):
        code, out = run_main()
        self.assertEqual(code, 2)
        for word in ("issue", "overview", "names", "退出码"):
            self.assertIn(word, out)

        for argv in (["--rules"], ["prep-review", "x"], [str(self.tmp)]):
            with self.subTest(argv=argv):
                code, out = run_main(*argv)
                self.assertEqual(code, 2)
                self.assertIn("用法", out)
                self.assertIn(check_docs.USAGE.splitlines()[0], out)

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
        code, out = run_main("issue", str(self.tmp / "missing"), "TC-")
        self.assertEqual(code, 2)
        self.assertIn("读不到目录：", out)
        self.assertNotIn("Traceback", out)

        write_docs(
            self.tmp,
            {CASE_FILE: {"cases": [{"id": "TC-1", "english_name": "x"}]}},
        )
        code, out = run_main("names", str(self.tmp))
        self.assertEqual(code, 2)
        self.assertIn("缺文件：Test Procedure Specification.json", out)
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


if __name__ == "__main__":
    unittest.main()
