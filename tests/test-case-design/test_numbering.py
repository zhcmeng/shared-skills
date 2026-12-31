#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.numbering 三个编号子命令与精简 numbering.json 的测试。

    python tests/test-case-design/test_numbering.py
"""

import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
SKILL_DIR = HERE.parent.parent / "plugin" / "skills" / "test-case-design"
sys.path.insert(0, str(SCRIPTS))
from tcd import loader, numbering, vocab  # noqa: E402


def write_docs(root, files):
    """把给定的 JSON 写进产出目录；未传入的六份文件不创建。"""
    root = Path(root)
    for name, data in files.items():
        path = root / name
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def write_config(root, data_or_text):
    """写产出目录的可选 numbering.json：bytes 原样写，str 当原文写，其余转 JSON。"""
    path = Path(root) / "numbering.json"
    if isinstance(data_or_text, bytes):
        path.write_bytes(data_or_text)
    elif isinstance(data_or_text, str):
        path.write_text(data_or_text, encoding="utf-8")
    else:
        path.write_text(
            json.dumps(data_or_text, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def run_cmd(func, *args):
    """捕获 stdout 调用命令函数，返回 (退出码, 输出文本)。"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = func(*args)
    return code, buf.getvalue()


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def test_skill_template_is_empty_extra_series(self):
        text = (SKILL_DIR / "numbering.json").read_text(encoding="utf-8")
        self.assertEqual(json.loads(text), {"extra_series": []})

    def test_config_defaults_and_valid_extra(self):
        code, out = run_cmd(numbering.cmd_issue, self.root, "TC-", 1)
        self.assertEqual(code, 0)
        self.assertEqual(out, "TC-1\n")
        code, out = run_cmd(numbering.cmd_issue, self.root, "EXT-", 1)
        self.assertEqual(code, 2)
        self.assertIn("不认识的编号前缀：EXT-", out)

        write_config(self.root, {})
        code, out = run_cmd(numbering.cmd_issue, self.root, "TC-", 1)
        self.assertEqual(code, 0)
        self.assertEqual(out, "TC-1\n")

        write_config(self.root, {"extra_series": ["EXT-"]})
        code, out = run_cmd(numbering.cmd_issue, self.root, "EXT-", 1)
        self.assertEqual(code, 0)
        self.assertEqual(out, "EXT-1\n")

        code, out = run_cmd(numbering.cmd_overview, self.root)
        self.assertEqual(code, 0)
        self.assertIn("| EXT- | 0 | 0 | EXT-1 |\n", out)

    def test_config_invalid_returns_2(self):
        bad_configs = [
            "{",
            "[]",
            {"version": 1},
            {"documents": []},
            {"extra_series": "EXT-"},
            {"extra_series": [1]},
            {"extra_series": ["EXT"]},
            {"extra_series": ["1EXT-"]},
            {"extra_series": ["EXT-", "EXT-"]},
            {"extra_series": ["TC-"]},
            b"\xff\xfe",
        ]
        for bad in bad_configs:
            with self.subTest(bad=bad):
                write_config(self.root, bad)
                code, out = run_cmd(numbering.cmd_issue, self.root, "TC-", 1)
                self.assertEqual(code, 2, out)
                self.assertIn("numbering.json", out)
                self.assertFalse(
                    any(re.fullmatch(r"TC-\d+", line) for line in out.splitlines()),
                    f"失败时不应输出建议编号：{out!r}",
                )


class IssueTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def test_issue_builtin_a_and_b_watermarks(self):
        write_docs(
            self.root,
            {
                loader.FILE_CASE: {
                    "cases": [{"id": "TC-3", "description": "TC-99"}],
                    "coverage_items": [],
                    "coverage_map": [{"tcov": "TCOV-1", "tc_refs": ["TC-5"]}],
                },
                loader.FILE_DECISION: {
                    "user_decisions": [{"id": "DEC-1", "text": "历史 TC-10"}]
                },
            },
        )
        self.assertEqual(
            run_cmd(numbering.cmd_issue, self.root, "TC-", 1),
            (0, "TC-11\n"),
        )

    def test_issue_count_and_validation(self):
        write_docs(
            self.root,
            {loader.FILE_MODEL: {"models": [{"id": "TM-2"}]}},
        )
        self.assertEqual(
            run_cmd(numbering.cmd_issue, self.root, "TM-", 3),
            (0, "TM-3\nTM-4\nTM-5\n"),
        )
        for bad in (0, -1, "1"):
            with self.subTest(count=bad):
                code, out = run_cmd(numbering.cmd_issue, self.root, "TM-", bad)
                self.assertEqual(code, 2)
                self.assertIn("--count 必须是正整数", out)

    def test_issue_dec_ignores_b(self):
        write_docs(
            self.root,
            {
                loader.FILE_DECISION: {
                    "user_decisions": [{"id": "DEC-1", "text": "DEC-99"}],
                    "model_decisions": [{"id": "DEC-2"}],
                }
            },
        )
        self.assertEqual(
            run_cmd(numbering.cmd_issue, self.root, "DEC-", 2),
            (0, "DEC-3\nDEC-4\n"),
        )

    def test_issue_prefix_validation_and_hint(self):
        write_config(self.root, {"extra_series": ["EXT-"]})
        code, out = run_cmd(numbering.cmd_issue, self.root, "EXT", 1)
        self.assertEqual(code, 2)
        self.assertIn("不认识的编号前缀：EXT", out)
        self.assertIn("是不是漏了结尾的 -？", out)
        for prefix in list(vocab.BUILTIN_PREFIXES) + ["EXT-"]:
            self.assertIn(prefix, out)

        code, out = run_cmd(numbering.cmd_issue, self.root, "NOPE-", 1)
        self.assertEqual(code, 2)
        self.assertIn("不认识的编号前缀：NOPE-", out)
        self.assertNotIn("是不是漏了结尾", out)
        for prefix in list(vocab.BUILTIN_PREFIXES) + ["EXT-"]:
            self.assertIn(prefix, out)

    def test_issue_extra_prefix_scans_five_files(self):
        write_config(self.root, {"extra_series": ["EXT-"]})
        write_docs(
            self.root,
            {
                loader.FILE_MODEL: {"models": [], "note": "EXT-9", "EXT-88": "x"},
                loader.FILE_CASE: {
                    "cases": [{"id": "TC-1", "description": "EXT-7"}]
                },
                loader.FILE_DECISION: {
                    "user_decisions": [{"id": "DEC-1", "text": "EXT-20"}]
                },
            },
        )
        self.assertEqual(
            run_cmd(numbering.cmd_issue, self.root, "EXT-", 2),
            (0, "EXT-21\nEXT-22\n"),
        )


class OverviewTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def test_overview_output(self):
        write_config(self.root, {"extra_series": ["EXT-"]})
        write_docs(
            self.root,
            {
                loader.FILE_MODEL: {"models": [{"id": "TM-2"}]},
                loader.FILE_CASE: {
                    "coverage_items": [],
                    "cases": [{"id": "TC-3", "description": "EXT-7"}],
                    "coverage_map": [],
                },
                loader.FILE_DECISION: {
                    "user_decisions": [
                        {"id": "DEC-1", "text": "TC-5 TM-4 EXT-9 DEC-99"}
                    ]
                },
                loader.FILE_PROC: {},
                loader.FILE_DATA: {},
                loader.FILE_ENV: {},
            },
        )
        code, out = run_cmd(numbering.cmd_overview, self.root)
        self.assertEqual(code, 0)
        expected = (
            "\n".join(
                [
                    f"产出目录：{self.root.resolve()}",
                    "| 前缀 | A 水位 | B 水位 | 下一号 |",
                    "|:---|:---|:---|:---|",
                    "| TM- | 2 | 4 | TM-5 |",
                    "| TCOV- | 0 | 0 | TCOV-1 |",
                    "| TC- | 3 | 5 | TC-6 |",
                    "| TP- | 0 | 0 | TP-1 |",
                    "| DATA- | 0 | 0 | DATA-1 |",
                    "| ENV- | 0 | 0 | ENV-1 |",
                    "| DEC- | 1 | - | DEC-2 |",
                    "| EXT- | 7 | 9 | EXT-10 |",
                ]
            )
            + "\n"
        )
        self.assertEqual(out, expected)


class NamesTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def _write_full_base(self):
        write_docs(
            self.root,
            {
                loader.FILE_CASE: {
                    "cases": [
                        {"id": "TC-1", "english_name": "登录成功"},
                        {"id": "TC-2", "english_name": "登录失败"},
                    ]
                },
                loader.FILE_PROC: {
                    "procedures": [
                        {
                            "id": "TP-1",
                            "executor": "控制器",
                            "ordered_tc_refs": ["TC-1", "TC-2"],
                        },
                        {
                            "id": "TP-2",
                            "executor": "脚本",
                            "ordered_tc_refs": ["TC-1"],
                        },
                        {
                            "id": "TP-3",
                            "executor": "子代理",
                            "ordered_tc_refs": ["TC-2", "TC-1"],
                        },
                    ]
                },
            },
        )

    def test_names_order_and_naming(self):
        self._write_full_base()
        code, out = run_cmd(numbering.cmd_names, self.root, None)
        self.assertEqual(code, 0)
        self.assertTrue(out.endswith("\n"))
        items = json.loads(out)
        self.assertEqual(
            items,
            [
                {
                    "tp_ref": "TP-1",
                    "executor": "控制器",
                    "dir_name": [
                        "tp01-01-TC-1-登录成功",
                        "tp01-02-TC-2-登录失败",
                    ],
                },
                {"tp_ref": "TP-2", "executor": "脚本", "dir_name": []},
                {
                    "tp_ref": "TP-3",
                    "executor": "子代理",
                    "dir_name": [
                        "tp03-01-TC-2-登录失败",
                        "tp03-02-TC-1-登录成功",
                    ],
                },
            ],
        )
        for item in items:
            self.assertEqual(list(item.keys()), ["tp_ref", "executor", "dir_name"])

    def test_names_width_from_tp_number(self):
        write_docs(
            self.root,
            {
                loader.FILE_CASE: {
                    "cases": [{"id": "TC-1", "english_name": "登录成功"}]
                },
                loader.FILE_PROC: {
                    "procedures": [
                        {
                            "id": "TP-100",
                            "executor": "控制器",
                            "ordered_tc_refs": ["TC-1"],
                        }
                    ]
                },
            },
        )
        code, out = run_cmd(numbering.cmd_names, self.root, None)
        self.assertEqual(code, 0)
        self.assertEqual(
            json.loads(out)[0]["dir_name"], ["tp100-001-TC-1-登录成功"]
        )

    def test_names_out_file_and_failure(self):
        self._write_full_base()
        code, stdout_text = run_cmd(numbering.cmd_names, self.root, None)
        self.assertEqual(code, 0)

        out = self.root / "names.json"
        code, text = run_cmd(numbering.cmd_names, self.root, out)
        self.assertEqual(code, 0)
        self.assertEqual(text, "")
        self.assertEqual(
            json.loads(out.read_text(encoding="utf-8")),
            json.loads(stdout_text),
        )

        bad_out = self.root / "no-such-dir" / "names.json"
        code, text = run_cmd(numbering.cmd_names, self.root, bad_out)
        self.assertEqual(code, 2)
        self.assertIn("写不了文件：", text)
        self.assertFalse(bad_out.exists())

    def test_names_stdout_oserror_message(self):
        self._write_full_base()
        calls = []

        def fake_emit(text):
            calls.append(text)
            if len(calls) == 1:
                raise OSError("boom")

        with mock.patch.object(
            numbering.report, "emit", side_effect=fake_emit
        ):
            code = numbering.cmd_names(self.root, None)
        self.assertEqual(code, 2)
        self.assertEqual(calls[-1], "写不了文件：标准输出（boom）")

    def test_names_validation_errors(self):
        ok_case = {"cases": [{"id": "TC-1", "english_name": "登录成功"}]}
        ok_proc = {
            "procedures": [
                {"id": "TP-1", "executor": "控制器", "ordered_tc_refs": ["TC-1"]}
            ]
        }

        def check(name, fragment, files):
            root = self.root / name
            root.mkdir()
            write_docs(root, files)
            code, out = run_cmd(numbering.cmd_names, root, None)
            self.assertEqual(code, 2, f"{name}: {out!r}")
            self.assertIn(fragment, out, f"{name}: {out!r}")
            try:
                parsed = json.loads(out)
            except json.JSONDecodeError:
                parsed = None
            self.assertFalse(isinstance(parsed, list), f"{name}: {out!r}")

        check(
            "missing_proc",
            "缺文件：Test Procedure Specification.json",
            {loader.FILE_CASE: ok_case},
        )
        check(
            "missing_case",
            "缺文件：Test Case Specification.json",
            {loader.FILE_PROC: ok_proc},
        )
        check(
            "proc_top_list",
            "Test Procedure Specification.json 的 procedures 结构不对",
            {loader.FILE_CASE: ok_case, loader.FILE_PROC: []},
        )
        check(
            "case_no_cases_key",
            "Test Case Specification.json 的 cases 结构不对",
            {loader.FILE_CASE: {}, loader.FILE_PROC: ok_proc},
        )
        for bad_id in ("TC-01", "TC-0"):
            check(
                f"case_id_{bad_id}",
                "缺合法 id 或 english_name",
                {
                    loader.FILE_CASE: {
                        "cases": [{"id": bad_id, "english_name": "登录成功"}]
                    },
                    loader.FILE_PROC: ok_proc,
                },
            )
        check(
            "case_empty_name",
            "缺合法 id 或 english_name",
            {
                loader.FILE_CASE: {
                    "cases": [{"id": "TC-1", "english_name": ""}]
                },
                loader.FILE_PROC: ok_proc,
            },
        )
        check(
            "case_duplicate",
            "用例编号重复：TC-1",
            {
                loader.FILE_CASE: {
                    "cases": [
                        {"id": "TC-1", "english_name": "登录成功"},
                        {"id": "TC-1", "english_name": "登录失败"},
                    ]
                },
                loader.FILE_PROC: ok_proc,
            },
        )
        check(
            "proc_item_not_dict",
            "Test Procedure Specification.json 的 procedures 结构不对",
            {loader.FILE_CASE: ok_case, loader.FILE_PROC: {"procedures": [1]}},
        )
        check(
            "case_item_not_dict",
            "用例 cases[0] 缺合法 id 或 english_name",
            {loader.FILE_CASE: {"cases": [1]}, loader.FILE_PROC: ok_proc},
        )
        check(
            "proc_bad_id",
            "的 id、executor 或 ordered_tc_refs 不合法",
            {
                loader.FILE_CASE: ok_case,
                loader.FILE_PROC: {
                    "procedures": [
                        {
                            "id": "TP-01",
                            "executor": "控制器",
                            "ordered_tc_refs": ["TC-1"],
                        }
                    ]
                },
            },
        )
        check(
            "proc_bad_executor",
            "的 id、executor 或 ordered_tc_refs 不合法",
            {
                loader.FILE_CASE: ok_case,
                loader.FILE_PROC: {
                    "procedures": [
                        {
                            "id": "TP-1",
                            "executor": "控制器（脚本）",
                            "ordered_tc_refs": ["TC-1"],
                        }
                    ]
                },
            },
        )
        check(
            "proc_refs_not_list",
            "的 id、executor 或 ordered_tc_refs 不合法",
            {
                loader.FILE_CASE: ok_case,
                loader.FILE_PROC: {
                    "procedures": [
                        {
                            "id": "TP-1",
                            "executor": "控制器",
                            "ordered_tc_refs": "TC-1",
                        }
                    ]
                },
            },
        )
        check(
            "proc_ref_undefined",
            "TP-1 引用了未定义用例：TC-9",
            {
                loader.FILE_CASE: ok_case,
                loader.FILE_PROC: {
                    "procedures": [
                        {
                            "id": "TP-1",
                            "executor": "控制器",
                            "ordered_tc_refs": ["TC-9"],
                        }
                    ]
                },
            },
        )
        check(
            "proc_duplicate",
            "规程编号重复：TP-1",
            {
                loader.FILE_CASE: ok_case,
                loader.FILE_PROC: {
                    "procedures": [
                        {
                            "id": "TP-1",
                            "executor": "控制器",
                            "ordered_tc_refs": ["TC-1"],
                        },
                        {
                            "id": "TP-1",
                            "executor": "子代理",
                            "ordered_tc_refs": ["TC-1"],
                        },
                    ]
                },
            },
        )


if __name__ == "__main__":
    unittest.main()
