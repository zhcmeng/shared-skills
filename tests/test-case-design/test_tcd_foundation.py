#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd 基础模块 loader、vocab、report 的测试。

    python tests/test-case-design/test_tcd_foundation.py
"""

import contextlib
import importlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from tcd import loader, report, vocab  # noqa: E402


def write_docs(root, files):
    """把给定的合法 JSON 写进产出目录；未传入的六份文件不创建。"""
    root = Path(root)
    for name, data in files.items():
        path = root / name
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def empty_six():
    """六份空对象文件，供需要写齐六份的用例打底。"""
    return {name: {} for name in loader.SIX_FILES}


class VocabTests(unittest.TestCase):
    def test_vocab_constants(self):
        self.assertEqual(
            vocab.BUILTIN_PREFIXES,
            ("TM-", "TCOV-", "TC-", "TP-", "DATA-", "ENV-", "DEC-"),
        )
        self.assertEqual(vocab.PREFIX_TM, "TM-")
        self.assertEqual(vocab.PREFIX_TCOV, "TCOV-")
        self.assertEqual(vocab.PREFIX_TC, "TC-")
        self.assertEqual(vocab.PREFIX_TP, "TP-")
        self.assertEqual(vocab.PREFIX_DATA, "DATA-")
        self.assertEqual(vocab.PREFIX_ENV, "ENV-")
        self.assertEqual(vocab.PREFIX_DEC, "DEC-")
        self.assertEqual(vocab.EXECUTORS, ("脚本", "控制器", "子代理"))
        self.assertEqual(vocab.EXTRA_SERIES_KEY, "extra_series")
        self.assertIsNotNone(vocab.EXTRA_PREFIX_RE.fullmatch("EXT-"))
        self.assertIsNotNone(vocab.EXTRA_PREFIX_RE.fullmatch("A1_-"))
        self.assertIsNone(vocab.EXTRA_PREFIX_RE.fullmatch("EXT"))
        self.assertIsNone(vocab.EXTRA_PREFIX_RE.fullmatch("1EXT-"))
        self.assertIsNone(vocab.EXTRA_PREFIX_RE.fullmatch("ext "))
        self.assertEqual(vocab.DIFF_JSON, "diff.json")
        self.assertEqual(vocab.FINDINGS_MD, "findings.md")
        self.assertEqual(vocab.FIX_NOTES_MD, "fix-notes.md")
        self.assertEqual(vocab.REREVIEW_BRIEF_MD, "rereview-brief.md")
        self.assertEqual(vocab.REPORT_REREVIEW_MD, "report-rereview.md")
        self.assertEqual(vocab.REREVIEW_TITLE, "# 复审 brief")
        self.assertEqual(
            vocab.REREVIEW_CRITERIA_HEADING, "## 复审判据与报告格式"
        )
        self.assertEqual(vocab.REREVIEW_CRITERIA_SECTION, "## 判据读取说明")
        self.assertEqual(vocab.REREVIEW_PATHS_SECTION, "## 材料绝对路径")
        self.assertEqual(
            vocab.REREVIEW_DIFF_SECTION, "## changed_fields 差异表"
        )
        self.assertEqual(
            vocab.REREVIEW_CONTEXT_SECTION, "## 跨条目上下文表"
        )
        self.assertEqual(
            vocab.REREVIEW_SCOPE_SECTION, "## 改动锚点口径对照附表"
        )
        self.assertIn("不进 S、不进 ## 已核对条目", vocab.REREVIEW_SCOPE_NOTE)
        self.assertIn("R.1-口径", vocab.REREVIEW_SCOPE_NOTE)
        self.assertEqual(
            vocab.REROUTE_TO_FULL_LINE, "reroute_to_full: true"
        )
        self.assertEqual(vocab.REROUTE_REASONS_HEADING, "命中原因：")
        self.assertEqual(
            vocab.REROUTE_PRECOND_REASON, "common_preconditions 发生变化"
        )


class ReportTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def test_report_safe_text_and_emit(self):
        self.assertEqual(report.EXIT_OK, 0)
        self.assertEqual(report.EXIT_ISSUES, 1)
        self.assertEqual(report.EXIT_USAGE, 2)
        self.assertEqual(report.EXIT_REROUTE, 3)
        self.assertEqual(
            report.safe_text(chr(0x1F600) + "a" + chr(0xFE0F)),
            "<U+1F600>a<U+FE0F>",
        )
        self.assertEqual(report.safe_text("中文 OK"), "中文 OK")

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report.emit("x" + chr(0x1F600))
        self.assertEqual(buf.getvalue(), "x<U+1F600>\n")

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report.emit("line\n")
        self.assertEqual(buf.getvalue(), "line\n")

    def test_prefer_utf8(self):
        class FakeStream:
            def __init__(self, encoding="cp936", tty=False):
                self.encoding = encoding
                self._tty = tty
                self.calls = []

            def isatty(self):
                return self._tty

            def reconfigure(self, **kwargs):
                self.calls.append(kwargs)

        stream = FakeStream()
        report.prefer_utf8(stream)
        self.assertEqual(stream.calls, [{"encoding": "utf-8"}])

        tty_stream = FakeStream(tty=True)
        report.prefer_utf8(tty_stream)
        self.assertEqual(tty_stream.calls, [])

        for encoding in ("utf-8", "UTF-8"):
            with self.subTest(encoding=encoding):
                utf8_stream = FakeStream(encoding=encoding)
                report.prefer_utf8(utf8_stream)
                self.assertEqual(utf8_stream.calls, [])

        class NoReconfigure:
            encoding = "cp936"

            def isatty(self):
                return False

        report.prefer_utf8(NoReconfigure())

        class BareEncoding:
            encoding = "cp936"

        report.prefer_utf8(BareEncoding())

    def test_write_json_atomic_and_cleanup(self):
        p = self.tmp / "out.json"
        report.write_json(p, {"名称": "中文", "x": chr(0x1F600)})
        raw = p.read_bytes()
        text = raw.decode("utf-8")
        self.assertTrue(text.endswith("\n"))
        self.assertEqual(json.loads(text), {"名称": "中文", "x": "<U+1F600>"})
        self.assertIn("中文", text)
        self.assertEqual([x.name for x in self.tmp.iterdir()], ["out.json"])

        report.write_json(p, {"v": 2})
        self.assertEqual(json.loads(p.read_text(encoding="utf-8")), {"v": 2})
        self.assertEqual([x.name for x in self.tmp.iterdir()], ["out.json"])

        p2 = self.tmp / "subdir"
        p2.mkdir()
        with self.assertRaises(OSError):
            report.write_json(p2, {})
        self.assertEqual(
            sorted(x.name for x in self.tmp.iterdir()),
            ["out.json", "subdir"],
        )
        self.assertEqual(json.loads(p.read_text(encoding="utf-8")), {"v": 2})


class LoaderTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def test_load_strict_scan_order_and_entries(self):
        write_docs(
            self.tmp,
            {
                loader.FILE_MODEL: {
                    "models": [
                        {"id": "TM-1"},
                        {"id": "TM-2"},
                        {"name": "x"},
                        {"id": 3},
                    ]
                },
                loader.FILE_CASE: {
                    "coverage_items": [{"id": "TCOV-1"}],
                    "cases": [{"id": "TC-1"}],
                },
                loader.FILE_PROC: {"procedures": [{"id": "TP-1"}]},
                loader.FILE_DATA: {"data_items": [{"id": "DATA-1"}]},
                loader.FILE_ENV: {"environment_items": [{"id": "ENV-1"}]},
                loader.FILE_DECISION: {
                    "user_decisions": [{"id": "DEC-1"}],
                    "model_decisions": [{"id": "DEC-2"}],
                },
            },
        )
        docs = loader.load(self.tmp)
        self.assertEqual(
            [e.id for e in docs.all_entries],
            [
                "TM-1",
                "TM-2",
                "TCOV-1",
                "TC-1",
                "TP-1",
                "DATA-1",
                "ENV-1",
                "DEC-1",
                "DEC-2",
            ],
        )
        self.assertEqual(docs.all_entries[1].path, "models[1]")
        self.assertEqual(docs.all_entries[1].array, "models")
        self.assertEqual(docs.all_entries[1].file, loader.FILE_MODEL)
        self.assertIs(all(docs.present.values()), True)
        self.assertEqual(docs.raw(loader.FILE_MODEL)["models"][0]["id"], "TM-1")

    def test_load_missing_and_bad_root(self):
        files = empty_six()
        del files[loader.FILE_DECISION]
        write_docs(self.tmp, files)
        with self.assertRaises(loader.InputError) as ctx:
            loader.load(self.tmp)
        self.assertEqual(str(ctx.exception), "缺文件：Decision Basis.json")

        missing = self.tmp / "no_such_dir"
        with self.assertRaises(loader.InputError) as ctx:
            loader.load(missing)
        self.assertEqual(str(ctx.exception), f"读不到目录：{missing}")

        as_file = self.tmp / "a_file"
        as_file.write_text("x", encoding="utf-8")
        with self.assertRaises(loader.InputError) as ctx:
            loader.load(as_file)
        self.assertEqual(str(ctx.exception), f"读不到目录：{as_file}")

    def test_load_allow_missing(self):
        write_docs(self.tmp, {loader.FILE_MODEL: {"models": [{"id": "TM-1"}]}})
        docs = loader.load(self.tmp, allow_missing=True)
        self.assertIs(docs.present[loader.FILE_MODEL], True)
        for name in loader.SIX_FILES:
            if name == loader.FILE_MODEL:
                continue
            self.assertIs(docs.present[name], False)
            self.assertEqual(docs.data[name], {})
            self.assertEqual(docs.raw(name), {})
        self.assertEqual([e.id for e in docs.all_entries], ["TM-1"])

    def test_load_bad_json_and_bad_utf8(self):
        base = empty_six()
        del base[loader.FILE_CASE]

        bad_json_root = self.tmp / "bad_json"
        bad_json_root.mkdir()
        write_docs(bad_json_root, base)
        (bad_json_root / loader.FILE_CASE).write_text("{", encoding="utf-8")
        with self.assertRaises(loader.InputError) as ctx:
            loader.load(bad_json_root)
        self.assertTrue(
            str(ctx.exception).startswith(
                "Test Case Specification.json 不是合法 JSON："
            )
        )

        bad_utf8_root = self.tmp / "bad_utf8"
        bad_utf8_root.mkdir()
        write_docs(bad_utf8_root, base)
        (bad_utf8_root / loader.FILE_CASE).write_bytes(b"\xff\xfe")
        with self.assertRaises(loader.InputError) as ctx:
            loader.load(bad_utf8_root)
        self.assertEqual(
            str(ctx.exception),
            "读不了文件：Test Case Specification.json（读不到或不是 UTF-8）",
        )

    def test_top_level_non_object_is_not_input_error(self):
        files = empty_six()
        files[loader.FILE_MODEL] = []
        write_docs(self.tmp, files)
        docs = loader.load(self.tmp)
        self.assertIs(docs.present[loader.FILE_MODEL], True)
        self.assertEqual(docs.data[loader.FILE_MODEL], [])
        self.assertEqual(docs.all_entries, [])

    def test_entries_helpers_keep_duplicates(self):
        files = empty_six()
        files[loader.FILE_CASE] = {
            "cases": [
                {"id": "TC-1", "english_name": "first"},
                {"id": "TC-10", "english_name": "ten"},
                {"id": "TC-1", "english_name": "second"},
            ]
        }
        write_docs(self.tmp, files)
        docs = loader.load(self.tmp)
        tc_entries = docs.entries("TC-")
        self.assertEqual(len(tc_entries), 3)
        self.assertEqual(
            [e.id for e in tc_entries], ["TC-1", "TC-10", "TC-1"]
        )
        self.assertEqual(
            [e.raw["english_name"] for e in tc_entries],
            ["first", "ten", "second"],
        )
        dup = docs.entries_with_id("TC-1")
        self.assertEqual(len(dup), 2)
        self.assertEqual(
            [e.raw["english_name"] for e in dup], ["first", "second"]
        )
        first = docs.entry("TC-1")
        self.assertIsNotNone(first)
        self.assertIs(first, tc_entries[0])
        self.assertEqual(first.raw["english_name"], "first")
        self.assertIsNone(docs.entry("TC-9"))
        self.assertEqual(docs.entries("TM-"), [])

    def test_iter_strings(self):
        self.assertEqual(
            list(loader.iter_strings({"a": ["x", {"b": "y", "c": 1}], "k": None})),
            ["x", "y"],
        )
        self.assertEqual(list(loader.iter_strings("s")), ["s"])
        self.assertEqual(list(loader.iter_strings(None)), [])

    def test_ref_numbers(self):
        self.assertEqual(loader.RANGE_SPAN_MAX, 10000)
        self.assertEqual(loader.ref_numbers("见 TC-1 与 TC-50", "TC-"), {1, 50})
        self.assertEqual(loader.ref_numbers("TC-1 至 TC-3", "TC-"), {1, 2, 3})
        self.assertEqual(loader.ref_numbers("TC-1至TC-3", "TC-"), {1, 2, 3})
        self.assertEqual(loader.ref_numbers("TC-1～TC-3", "TC-"), {1, 2, 3})
        self.assertEqual(loader.ref_numbers("TC-1~TC-3", "TC-"), {1, 2, 3})
        self.assertEqual(loader.ref_numbers("TC-5 至 TC-2", "TC-"), {5, 2})
        self.assertEqual(loader.ref_numbers("TC-1 至 TC-10002", "TC-"), {1, 10002})
        self.assertEqual(
            len(loader.ref_numbers("TC-1 至 TC-10001", "TC-")), 10001
        )
        self.assertEqual(loader.ref_numbers("TM-3 TC-4", "TC-"), {4})

    def test_json_reference_numbers_structured_only(self):
        write_docs(
            self.tmp,
            {
                loader.FILE_MODEL: {
                    "models": [{"id": "TM-1"}],
                    "model_trace": [
                        {"tm_refs": ["TM-1", "TM-2"]},
                        {"tm_refs": "TM-99"},
                    ],
                    "note": "TM-99",
                },
                loader.FILE_CASE: {
                    "coverage_items": [
                        {
                            "id": "TCOV-1",
                            "trace_refs": [
                                {"tm_ref": "TM-1", "element_ids": ["TM-2", "R1"]}
                            ],
                        }
                    ],
                    "cases": [
                        {
                            "id": "TC-1",
                            "data_refs": ["DATA-3", "DATA-x"],
                            "env_refs": ["ENV-1"],
                            "pre_tc_refs": ["TC-2"],
                            "description": "TC-99 DATA-99",
                        }
                    ],
                    "coverage_map": [
                        {"tcov": "TCOV-1", "tc_refs": ["TC-3"]},
                        {"tcov": "TCOV-2", "tc_refs": ["TC-3"]},
                    ],
                },
                loader.FILE_PROC: {
                    "procedures": [
                        {
                            "id": "TP-1",
                            "ordered_tc_refs": ["TC-4"],
                            "pre_tp_refs": ["TP-2"],
                            "data_refs": ["DATA-5"],
                            "env_refs": ["ENV-2"],
                        }
                    ]
                },
                loader.FILE_DATA: {"data_items": [{"id": "DATA-1"}]},
                loader.FILE_ENV: {"environment_items": [{"id": "ENV-1"}]},
                loader.FILE_DECISION: {
                    "user_decisions": [{"id": "DEC-1"}],
                    "model_decisions": [{"id": "DEC-2"}],
                },
            },
        )
        docs = loader.load(self.tmp)
        self.assertEqual(loader.json_reference_numbers(docs, "TM-"), {1, 2})
        self.assertEqual(loader.json_reference_numbers(docs, "TCOV-"), {1, 2})
        self.assertEqual(loader.json_reference_numbers(docs, "TC-"), {1, 2, 3, 4})
        self.assertEqual(loader.json_reference_numbers(docs, "TP-"), {1, 2})
        self.assertEqual(loader.json_reference_numbers(docs, "DATA-"), {1, 3, 5})
        self.assertEqual(loader.json_reference_numbers(docs, "ENV-"), {1, 2})
        self.assertEqual(loader.json_reference_numbers(docs, "DEC-"), {1, 2})

    def test_decision_text_numbers(self):
        files = empty_six()
        files[loader.FILE_DECISION] = {
            "user_decisions": [
                {"id": "DEC-1", "text": "历史 TC-7 至 TC-9，旧 TM-2"}
            ],
            "model_decisions": [{"id": "DEC-2", "text": "TC-50"}],
            "meta": {"note": "TC-1"},
        }
        write_docs(self.tmp, files)
        docs = loader.load(self.tmp)
        self.assertEqual(loader.decision_text_numbers(docs, "TC-"), {1, 7, 8, 9, 50})
        self.assertEqual(loader.decision_text_numbers(docs, "DEC-"), {1, 2})
        self.assertEqual(loader.decision_text_numbers(docs, "TM-"), {2})

        missing = self.tmp / "missing_decision"
        missing.mkdir()
        write_docs(missing, {loader.FILE_MODEL: {}})
        docs_no_decision = loader.load(missing, allow_missing=True)
        for prefix in ("TC-", "DEC-", "TM-"):
            self.assertEqual(
                loader.decision_text_numbers(docs_no_decision, prefix), set()
            )

        list_root = self.tmp / "list_decision"
        list_root.mkdir()
        files2 = empty_six()
        files2[loader.FILE_DECISION] = []
        write_docs(list_root, files2)
        docs_list = loader.load(list_root)
        for prefix in ("TC-", "DEC-", "TM-"):
            self.assertEqual(loader.decision_text_numbers(docs_list, prefix), set())


class ModuleLayoutTests(unittest.TestCase):
    def test_modules_importable_and_old_script_removed(self):
        # 旧脚本名拼接构造，免得全仓搜旧脚本名时测试文件本身也命中。
        old_script = SCRIPTS / ("review" + "_prep.py")
        self.assertFalse(old_script.exists())
        diff_module = importlib.import_module("tcd.diff")
        rereview_module = importlib.import_module("tcd.rereview")
        self.assertFalse(hasattr(diff_module, "vocab"))
        self.assertTrue(hasattr(rereview_module, "cmd_prep_rereview"))
        self.assertTrue(hasattr(diff_module, "cmd_diff"))

    def test_rereview_has_no_forbidden_module_bindings(self):
        rereview_module = importlib.import_module("tcd.rereview")
        for name in ("prepare", "checks", "review", "numbering"):
            self.assertFalse(hasattr(rereview_module, name), name)


if __name__ == "__main__":
    unittest.main()
