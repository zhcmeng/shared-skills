#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""numbering.py 自己的测试。

    python tests/numbering-manager/test_numbering.py
    bash tests/run.sh numbering-manager

测试按子命令分段：配置合并与 overview、issue、check、names、reconcile。
配置文件与文档都建在临时目录里，每个用例自己一份。
"""

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent.parent / "plugin" / "skills" / "numbering-manager" / "scripts" / "numbering.py"

spec = importlib.util.spec_from_file_location("numbering", SCRIPT)
numbering = importlib.util.module_from_spec(spec)
spec.loader.exec_module(numbering)


def run(args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = numbering.main(args)
    return rc, out.getvalue()


def make_setup(tmp, files, *configs):
    """tmp 下建文档与配置文件，返回 (根目录, [配置路径...])。"""
    root = Path(tmp)
    for name, text in files.items():
        (root / name).write_text(text, encoding="utf-8")
    paths = []
    for i, cfg in enumerate(configs):
        p = root / ("numbering.%d.json" % i)
        p.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
        paths.append(str(p))
    return root, paths


DERIVE = {
    "template": "tp{procedure:02d}-{position:02d}-TC-{case}-{name}",
    "procedure_series": "TP-",
    "order_field": "有序执行测试用例",
    "case_series": "TC-",
    "name_field": "英文名",
    "case_columns": ["目标", "输入", "预期结果"],
}


class ConfigAndOverviewTests(unittest.TestCase):
    def test_unknown_subcommand_exits_2(self):
        rc, out = run(["nosuch", "."])
        self.assertEqual(rc, 2)

    def test_missing_config_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            root, _ = make_setup(t, {})
            rc, out = run(["overview", str(root)])
            self.assertEqual(rc, 2)
            self.assertIn("--config", out)

    def test_config_file_not_found_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            root, _ = make_setup(t, {})
            rc, out = run(["overview", str(root), "--config", str(root / "nope.json")])
            self.assertEqual(rc, 2)
            self.assertIn("nope.json", out)

    def test_overview_merges_two_configs(self):
        with tempfile.TemporaryDirectory() as t:
            docs = {"A.md": "# A\n\n## TM-1 甲\n\n**TM-2 乙**\n"}
            cfg1 = {"documents": ["A.md"], "series": [{"prefix": "TM-"}]}
            cfg2 = {"documents": ["A.md", "B.md"],
                    "series": [{"prefix": "TC-", "number_format": "plain"}]}
            root, paths = make_setup(t, docs, cfg1, cfg2)
            rc, out = run(["overview", str(root), "--config", paths[0], "--config", paths[1], "--json"])
            self.assertEqual(rc, 0)
            got = json.loads(out)
            self.assertEqual([s["prefix"] for s in got["series"]], ["TM-", "TC-"])
            self.assertEqual(got["series"][0]["max_defined"], 2)
            self.assertEqual(got["series"][0]["next"], 3)
            self.assertEqual(got["series"][1]["next"], 1)

    def test_duplicate_prefix_across_configs_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg1 = {"series": [{"prefix": "TC-"}]}
            cfg2 = {"series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {}, cfg1, cfg2)
            rc, out = run(["overview", str(root), "--config", paths[0], "--config", paths[1]])
            self.assertEqual(rc, 2)
            self.assertIn("TC-", out)

    def test_landing_in_both_configs_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            landing = {"forward_series": [], "backward_series": []}
            cfg1 = {"series": [{"prefix": "TC-"}], "landing": landing}
            cfg2 = {"landing": landing}
            root, paths = make_setup(t, {}, cfg1, cfg2)
            rc, out = run(["overview", str(root), "--config", paths[0], "--config", paths[1]])
            self.assertEqual(rc, 2)
            self.assertIn("landing", out)

    def test_unknown_field_anywhere_exits_2(self):
        cases = [
            {"series": [{"prefix": "TC-"}], "bogus": 1},
            {"series": [{"prefix": "TC-", "bogus": 1}]},
            {"series": [{"prefix": "TC-", "define": {"bogus": 1}}]},
            {"series": [{"prefix": "TC-", "checks": {"bogus": 1}}]},
            {"series": [{"prefix": "TC-"}, {"prefix": "TP-", "derive": dict(DERIVE, bogus=1)}]},
            {"series": [{"prefix": "TC-"}], "landing": {"bogus": 1}},
            {"series": [{"prefix": "TC-"}], "landing": {"infeasible": {
                "document": "A.md", "id_column": "a", "case_column": "b",
                "series": "TC-", "case_series": "TC-", "marker": "m", "bogus": 1}}},
            {"series": [{"prefix": "TC-"}], "landing": {"anchors": {"document": "I.md", "bogus": 1}}},
        ]
        for i, cfg in enumerate(cases):
            with tempfile.TemporaryDirectory() as t:
                root, paths = make_setup(t, {}, cfg)
                rc, out = run(["overview", str(root), "--config", paths[0]])
                self.assertEqual(rc, 2, "case %d: %s" % (i, out))
                self.assertIn("bogus", out, "case %d" % i)

    def test_no_series_after_merge_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, {}, {"landing": {"forward_series": []}})
            rc, out = run(["overview", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("没有任何系列定义", out)

    def test_two_derive_series_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"series": [
                {"prefix": "TC-", "derive": DERIVE},
                {"prefix": "TP-", "derive": DERIVE},
            ]}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["overview", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("derive", out)

    def test_duplicate_without_source_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"series": [{"prefix": "TC-",
                               "define": {"headings": False, "bold": True, "table_columns": []}}]}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["overview", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)

    def test_prefix_reference_to_undefined_series_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"series": [{"prefix": "TC-"}],
                   "landing": {"forward_series": ["XX-"]}}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["overview", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("XX-", out)

    def test_define_three_ways_and_stray_hint(self):
        doc = (
            "# 甲\n\n"
            "## TM-1 一号模型\n\n"
            "**TM-2 二号模型**\n\n"
            "| 唯一标识符 | 描述 |\n"
            "|:---|:---|\n"
            "| TC-1 | 用例一 |\n\n"
            "正文引用 TC-5。\n"
        )
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"],
                   "series": [
                       {"prefix": "TM-"},
                       {"prefix": "TC-", "define": {"table_columns": ["唯一标识符", "描述"]}},
                   ]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["overview", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            got = json.loads(out)
            tm, tc = got["series"]
            self.assertEqual(tm["max_defined"], 2)
            self.assertEqual(tm["next"], 3)
            self.assertIsNone(tm["hint"])
            self.assertEqual(tc["max_defined"], 1)
            self.assertEqual(tc["next"], 2)
            self.assertIsNotNone(tc["hint"])
            self.assertIn("TC-5", tc["hint"])

    def test_stray_hint_lists_undefined_below_top(self):
        doc = "## TC-1 一\n\n## TC-3 三\n\n正文提到 TC-2 与 TC-5。\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["overview", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            hint = json.loads(out)["series"][0]["hint"]
            self.assertIn("TC-2", hint)
            self.assertIn("TC-5", hint)
            self.assertNotIn("TC-1、", hint)

    def test_explicit_null_series_and_landing_exit_2(self):
        cases = [
            {"series": [{"prefix": "TC-", "derive": None}]},
            {"series": [{"prefix": "TC-"}], "landing": {"infeasible": None}},
            {"series": [{"prefix": "TC-"}], "landing": {"anchors": None}},
        ]
        for cfg in cases:
            with tempfile.TemporaryDirectory() as t:
                root, paths = make_setup(t, {}, cfg)
                rc, out = run(["overview", str(root), "--config", paths[0]])
                self.assertEqual(rc, 2, (cfg, out))

    def test_empty_landing_string_fields_exit_2(self):
        cases = [
            {"series": [{"prefix": "TC-"}],
             "landing": {"partial_marker": ""}},
            {"series": [{"prefix": "TC-"}],
             "landing": {"anchors": {"document": ""}}},
        ]
        for cfg in cases:
            with tempfile.TemporaryDirectory() as t:
                root, paths = make_setup(t, {}, cfg)
                rc, out = run(["overview", str(root), "--config", paths[0]])
                self.assertEqual(rc, 2, (cfg, out))

    def test_empty_documents_overview_from_one(self):
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, {}, {"series": [{"prefix": "TC-"}]})
            rc, out = run(["overview", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            got = json.loads(out)
            self.assertEqual(got["series"][0]["max_defined"], 0)
            self.assertEqual(got["series"][0]["next"], 1)
            self.assertIsNone(got["series"][0]["hint"])

    def test_pipe_utf8(self):
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, {}, {"series": [{"prefix": "TC-"}]})
            env = dict(os.environ, PYTHONIOENCODING="gbk")
            env.pop("PYTHONUTF8", None)
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "overview", str(root),
                 "--config", paths[0]],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            text = proc.stdout.decode("utf-8")
            self.assertIn("根目录", text)
            self.assertIn("TC-", text)

    def test_pipe_utf8_json_error(self):
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, {}, {"series": [{"prefix": "TC-"}]})
            env = dict(os.environ, PYTHONIOENCODING="gbk")
            env.pop("PYTHONUTF8", None)
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "check", str(root),
                 "--config", paths[0], "--json"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
            self.assertEqual(proc.returncode, 2, proc.stderr)
            text = proc.stdout.decode("utf-8")
            got = json.loads(text)
            self.assertFalse(got["ok"])
            self.assertIn("一份文档都没读到", " ".join(got["errors"]))

    def test_unknown_subcommand_json_outputs_json(self):
        rc, out = run(["nosuch", ".", "--json"])
        self.assertEqual(rc, 2)
        self.assertFalse(json.loads(out)["ok"])

    def test_non_utf8_config_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            p = root / "gbk.json"
            p.write_bytes(json.dumps(
                {"series": [{"prefix": "编号-"}]}, ensure_ascii=False).encode("gbk"))
            rc, out = run(["overview", str(root), "--config", str(p), "--json"])
            self.assertEqual(rc, 2)
            self.assertIn("UTF-8", out)

    def test_overview_missing_docs_from_one(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["overview", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            got = json.loads(out)
            self.assertEqual(got["series"][0]["next"], 1)

    def test_derive_prefix_reference_undefined_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"series": [{"prefix": "TC-", "derive": DERIVE}]}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["overview", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("TP-", out)

    def test_derive_non_string_field_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            bad = dict(DERIVE, order_field=1)
            cfg = {"series": [{"prefix": "TP-"}, {"prefix": "TC-", "derive": bad}]}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["overview", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("order_field", out)

    def test_infeasible_non_string_marker_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            inf = {"document": "C.md", "id_column": "a", "case_column": "b",
                   "series": "TC-", "case_series": "TC-", "marker": 1}
            cfg = {"series": [{"prefix": "TC-"}], "landing": {"infeasible": inf}}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["overview", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("marker", out)

    def test_non_bool_define_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"series": [{"prefix": "TC-", "define": {"headings": "false"}}]}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["overview", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("headings", out)

    def test_count_nondigit_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"A.md": "## TC-1 一\n"}, cfg)
            rc, out = run(["issue", str(root), "TC-", "--count", "²",
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 2)
            self.assertFalse(json.loads(out)["ok"])


class IssueTests(unittest.TestCase):
    def test_issue_next_and_count(self):
        doc = "# 甲\n\n## TC-1 一\n\n## TC-2 二\n\n## TC-3 三\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["issue", str(root), "TC-", "--count", "2",
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            got = json.loads(out)
            self.assertEqual(got["prefix"], "TC-")
            self.assertEqual(got["numbers"], ["TC-4", "TC-5"])

    def test_issue_missing_dash_exits_2(self):
        doc = "# 甲\n\n## TC-1 一\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["issue", str(root), "TC", "--config", paths[0], "--json"])
            self.assertEqual(rc, 2)
            got = json.loads(out)
            self.assertFalse(got["ok"])
            self.assertIn("不发号", " ".join(got["errors"]))

    def test_issue_unknown_prefix_default_define(self):
        doc = "# 甲\n\n## Lid-1 一\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["issue", str(root), "Lid-", "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out)["numbers"], ["Lid-2"])

    def test_issue_regex_metachar_prefix(self):
        doc = "# 甲\n\n## T.C-1 一\n\n## TXC-9 二\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "T.C-"}]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["issue", str(root), "T.C-", "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out)["numbers"], ["T.C-2"])

    def test_issue_plus_prefix(self):
        doc = "# 甲\n\n## Lid+1 一\n\n## LidX9 二\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "Lid+"}]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["issue", str(root), "Lid+", "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out)["numbers"], ["Lid+2"])

    def test_issue_empty_prefix_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"A.md": "## TC-1 一\n"}, cfg)
            rc, out = run(["issue", str(root), "", "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("前缀", out)

    def test_issue_stray_hint(self):
        doc = "# 甲\n\n## TC-1 一\n\n## TC-2 二\n\n## TC-3 三\n\n正文提到 TC-9。\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["issue", str(root), "TC-", "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            got = json.loads(out)
            self.assertEqual(got["numbers"], ["TC-4"])
            self.assertIsNotNone(got["hint"])
            self.assertIn("TC-9", got["hint"])


class CheckTests(unittest.TestCase):
    def test_check_ok(self):
        doc = "# 甲\n\n## TC-1 一\n\n## TC-2 二\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["check", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            got = json.loads(out)
            self.assertTrue(got["ok"])
            self.assertEqual(got["errors"], [])
            self.assertEqual(got["warnings"], [])

    def test_require_nonempty(self):
        doc = "# 甲\n\n## TC-1 一\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"],
                   "series": [{"prefix": "TC-"}, {"prefix": "DATA-"}]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["check", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            self.assertFalse(got["ok"])
            self.assertEqual(len(got["errors"]), 1)
            err = got["errors"][0]
            self.assertEqual(set(err), {"series", "rule", "message", "where"})
            self.assertEqual(err["series"], "DATA-")
            self.assertEqual(err["rule"], "require_nonempty")

    def test_duplicate_table_and_heading(self):
        doc = (
            "# 甲\n\n"
            "## TM-1 第一个标题\n\n"
            "## TM-1 第二个标题\n\n"
            "**DUP-1 第一处加粗**\n\n"
            "**DUP-1 第二处加粗**\n\n"
            "| 唯一标识符 | 描述 |\n"
            "|:---|:---|\n"
            "| TC-1 | 一 |\n"
            "| TC-1 | 二 |\n"
        )
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [
                {"prefix": "TM-"},
                {"prefix": "DUP-"},
                {"prefix": "TC-", "define": {"table_columns": ["唯一标识符", "描述"]}},
            ]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["check", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            dup_series = sorted(e["series"] for e in got["errors"] if e["rule"] == "duplicate")
            self.assertEqual(dup_series, ["TC-", "TM-"])
            self.assertFalse(any(e["series"] == "DUP-" for e in got["errors"]))

    def test_contiguous_for_dec_only(self):
        doc = "# 甲\n\n## DEC-1 一\n\n## DEC-3 三\n\n## TC-1 一\n\n## TC-3 三\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [
                {"prefix": "DEC-", "checks": {"contiguous": True}},
                {"prefix": "TC-"},
            ]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["check", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            self.assertEqual(len(got["errors"]), 1)
            err = got["errors"][0]
            self.assertEqual(err["series"], "DEC-")
            self.assertEqual(err["rule"], "contiguous")
            self.assertIn("DEC-2", err["message"])

    def test_dangling(self):
        a = "# 甲\n\n## TC-1 一\n\n## TC-2 二\n\n## DATA-1 一\n"
        b = "正文里引用 DATA-9。\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [
                {"prefix": "TC-", "checks": {"dangling_documents": ["B.md"]}},
                {"prefix": "DATA-", "checks": {"dangling_documents": ["B.md"]}},
            ]}
            root, paths = make_setup(t, {"A.md": a, "B.md": b}, cfg)
            rc, out = run(["check", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            self.assertEqual(len(got["errors"]), 1)
            err = got["errors"][0]
            self.assertEqual(err["series"], "DATA-")
            self.assertEqual(err["rule"], "dangling")
            self.assertIn("DATA-9", err["message"])
            self.assertEqual(err["where"], "B.md:1")

    def test_format_zero_pad(self):
        doc = "# 甲\n\n## TC-1 一\n\n## TC-01 补零\n\n正文说明：TC- 前缀要带上连字符。\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [
                {"prefix": "TC-", "checks": {"duplicate": False}},
            ]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["check", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            self.assertEqual(len(got["errors"]), 1)
            err = got["errors"][0]
            self.assertEqual(err["rule"], "format")
            self.assertEqual(err["series"], "TC-")
            self.assertIn("TC-01", err["message"])
            self.assertIn("TC-1", err["message"])
            self.assertEqual(err["where"], "A.md:5")

    def test_check_no_docs_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md", "B.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["check", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 2)
            got = json.loads(out)
            self.assertFalse(got["ok"])
            self.assertIn("一份文档都没读到", " ".join(got["errors"]))

    def test_check_empty_documents_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["check", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("一份文档都没读到", out)

    def test_check_missing_dangling_doc_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"],
                   "series": [{"prefix": "TC-", "checks": {"dangling_documents": ["B.md"]}}]}
            root, paths = make_setup(t, {"A.md": "## TC-1 一\n"}, cfg)
            rc, out = run(["check", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 2)
            got = json.loads(out)
            self.assertIn("B.md", " ".join(got["errors"]))

    def test_check_format_in_dangling_reference(self):
        a = "## TC-1 一\n"
        b = "见 TC-01。\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"],
                   "series": [{"prefix": "TC-", "checks": {"dangling_documents": ["B.md"]}}]}
            root, paths = make_setup(t, {"A.md": a, "B.md": b}, cfg)
            rc, out = run(["check", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            self.assertEqual([e["rule"] for e in got["errors"]], ["format"])
            self.assertEqual(got["errors"][0]["where"], "B.md:1")

    def test_non_utf8_doc_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {}, cfg)
            (root / "A.md").write_bytes("## TC-1 中文\n".encode("gbk"))
            rc, out = run(["check", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 2)
            got = json.loads(out)
            self.assertFalse(got["ok"])
            self.assertIn("A.md", " ".join(got["errors"]))

    def test_check_human_output_summary(self):
        doc = "## TC-1 一\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}, {"prefix": "DATA-"}]}
            root, paths = make_setup(t, {"A.md": doc}, cfg)
            rc, out = run(["check", str(root), "--config", paths[0]])
            self.assertEqual(rc, 1)
            self.assertIn("DATA-", out)
            self.assertIn("1 个错误", out)


class NamesTests(unittest.TestCase):
    def _fixture(self, t, extra_proc=""):
        proc_doc = (
            "# 测试规程\n\n"
            "## TP-1 主干流程\n\n"
            "**有序执行测试用例**：TC-6、TC-1\n\n"
            "## TP-2 另一条\n\n"
            "| 有序执行测试用例 | TC-2 |\n"
            "|:---|:---|\n"
            "| 其他 | 内容 |\n"
            + extra_proc
        )
        case_doc = (
            "# 测试用例\n\n"
            "| 唯一标识符 | 目标 | 输入 | 预期结果 | 英文名 |\n"
            "|:---|:---|:---|:---|:---|\n"
            "| TC-1 | 目标一 | 输入一 | 预期一 | first_case |\n"
            "| TC-2 | 目标二 | 输入二 | 预期二 | second_case |\n"
            "| TC-6 | 目标六 | 输入六 | 预期六 | sixth_case |\n"
        )
        cfg = {"documents": ["A.md", "C.md"],
               "series": [{"prefix": "TP-"}, {"prefix": "TC-", "derive": DERIVE}]}
        return make_setup(t, {"A.md": proc_doc, "C.md": case_doc}, cfg)

    def test_order_by_order_field_not_id(self):
        with tempfile.TemporaryDirectory() as t:
            root, paths = self._fixture(t)
            rc, out = run(["names", str(root), "--config", paths[0]])
            self.assertEqual(rc, 0, out)
            self.assertIn("TP-1：tp01-01-TC-6-sixth_case、tp01-02-TC-1-first_case", out)
            self.assertIn("TP-2：tp02-01-TC-2-second_case", out)

    def test_single_procedure(self):
        with tempfile.TemporaryDirectory() as t:
            root, paths = self._fixture(t)
            rc, out = run(["names", str(root), "TP-2", "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            got = json.loads(out)
            self.assertEqual(got["procedures"], [
                {"procedure": "TP-2", "names": ["tp02-01-TC-2-second_case"]}])

    def test_bad_heading_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            extra = "\n## 一、TP-3 主干\n\n**有序执行测试用例**：TC-1\n"
            root, paths = self._fixture(t, extra_proc=extra)
            rc, out = run(["names", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("标题没以编号起头", out)

    def test_missing_case_and_name_exits_2_whole_batch(self):
        with tempfile.TemporaryDirectory() as t:
            proc_doc = (
                "# 测试规程\n\n"
                "## TP-1 主干流程\n\n"
                "**有序执行测试用例**：TC-6、TC-1\n\n"
                "## TP-2 另一条\n\n"
                "| 有序执行测试用例 | TC-2、TC-99 |\n"
                "|:---|:---|\n"
            )
            case_doc = (
                "# 测试用例\n\n"
                "| 唯一标识符 | 目标 | 输入 | 预期结果 | 英文名 |\n"
                "|:---|:---|:---|:---|:---|\n"
                "| TC-1 | 目标一 | 输入一 | 预期一 |  |\n"
                "| TC-2 | 目标二 | 输入二 | 预期二 | second_case |\n"
                "| TC-6 | 目标六 | 输入六 | 预期六 | sixth_case |\n"
            )
            cfg = {"documents": ["A.md", "C.md"],
                   "series": [{"prefix": "TP-"}, {"prefix": "TC-", "derive": DERIVE}]}
            root, paths = make_setup(t, {"A.md": proc_doc, "C.md": case_doc}, cfg)
            rc, out = run(["names", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertNotIn("tp01-01", out)
            self.assertNotIn("tp02-", out)
            self.assertIn("TC-99", out)
            self.assertIn("英文名", out)

    def test_over_width_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            order = "、".join("TC-%d" % i for i in range(1, 101))
            rows = "".join(
                "| TC-%d | 目标 | 输入 | 预期 | first_case |\n" % i
                for i in range(1, 101))
            proc_doc = ("# 测试规程\n\n## TP-1 很长\n\n"
                        "**有序执行测试用例**：%s\n" % order)
            case_doc = (
                "# 测试用例\n\n"
                "| 唯一标识符 | 目标 | 输入 | 预期结果 | 英文名 |\n"
                "|:---|:---|:---|:---|:---|\n" + rows
            )
            cfg = {"documents": ["A.md", "C.md"],
                   "series": [{"prefix": "TP-"}, {"prefix": "TC-", "derive": DERIVE}]}
            root, paths = make_setup(t, {"A.md": proc_doc, "C.md": case_doc}, cfg)
            rc, out = run(["names", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("位宽装不下", out)
            self.assertNotIn("tp01-", out)

    def test_over_width_alignment_spec_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            proc_doc = ("# 测试规程\n\n## TP-10 很长\n\n"
                        "**有序执行测试用例**：TC-1\n")
            case_doc = (
                "# 测试用例\n\n"
                "| 唯一标识符 | 目标 | 输入 | 预期结果 | 英文名 |\n"
                "|:---|:---|:---|:---|:---|\n"
                "| TC-1 | 目标一 | 输入一 | 预期一 | first_case |\n"
            )
            bad = dict(DERIVE, template="tp{procedure:>1d}-{position:02d}-TC-{case}-{name}")
            cfg = {"documents": ["A.md", "C.md"],
                   "series": [{"prefix": "TP-"}, {"prefix": "TC-", "derive": bad}]}
            root, paths = make_setup(t, {"A.md": proc_doc, "C.md": case_doc}, cfg)
            rc, out = run(["names", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("位宽装不下", out)

    def test_unknown_placeholder_in_template_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            bad = dict(DERIVE, template="tp{procedure:02d}-{bogus}-{name}")
            cfg = {"documents": [], "series": [
                {"prefix": "TP-"}, {"prefix": "TC-", "derive": bad}]}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["names", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("bogus", out)

    def test_bad_format_spec_in_template_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            bad = dict(DERIVE, template="tp{procedure:zz}-{name}")
            cfg = {"documents": [], "series": [
                {"prefix": "TP-"}, {"prefix": "TC-", "derive": bad}]}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["names", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("格式说明", out)

    def test_names_json(self):
        with tempfile.TemporaryDirectory() as t:
            root, paths = self._fixture(t)
            rc, out = run(["names", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 0)
            got = json.loads(out)
            self.assertEqual(got, {"procedures": [
                {"procedure": "TP-1", "names": ["tp01-01-TC-6-sixth_case",
                                               "tp01-02-TC-1-first_case"]},
                {"procedure": "TP-2", "names": ["tp02-01-TC-2-second_case"]},
            ]})

    def test_names_without_derive_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TP-"}]}
            root, paths = make_setup(t, {"A.md": "## TP-1 一\n"}, cfg)
            rc, out = run(["names", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("derive", out)

    def test_bad_procedure_arg_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            root, paths = self._fixture(t)
            rc, out = run(["names", str(root), "TP-x", "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("TP-x", out)

    def test_procedure_not_found_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            root, paths = self._fixture(t)
            rc, out = run(["names", str(root), "TP-9", "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("TP-9", out)

    def test_empty_order_field_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            proc_doc = "# 测试规程\n\n## TP-1 主干流程\n\n这里没写有序执行用例的栏。\n"
            case_doc = (
                "| 唯一标识符 | 目标 | 输入 | 预期结果 | 英文名 |\n"
                "|:---|:---|:---|:---|:---|\n"
                "| TC-1 | 目标一 | 输入一 | 预期一 | first_case |\n"
            )
            cfg = {"documents": ["A.md", "C.md"],
                   "series": [{"prefix": "TP-"}, {"prefix": "TC-", "derive": DERIVE}]}
            root, paths = make_setup(t, {"A.md": proc_doc, "C.md": case_doc}, cfg)
            rc, out = run(["names", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("有序执行测试用例", out)
            self.assertNotIn("tp01-", out)

    def test_no_procedures_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"],
                   "series": [{"prefix": "TP-"}, {"prefix": "TC-", "derive": DERIVE}]}
            root, paths = make_setup(t, {"A.md": "# 没有规程\n"}, cfg)
            rc, out = run(["names", str(root), "--config", paths[0]])
            self.assertEqual(rc, 2)
            self.assertIn("一条规程都没有", out)


class ReconcileTests(unittest.TestCase):
    def test_ok(self):
        doc = "## TC-1 一\n\n## TM-1 一\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"],
                   "series": [{"prefix": "TC-"}, {"prefix": "TM-"}],
                   "landing": {"forward_series": ["TC-", "TM-"],
                               "backward_series": ["TC-", "TM-"]}}
            root, paths = make_setup(t, {"A.md": doc, "impl.txt": "TC_1 TM-1\n"}, cfg)
            rc, out = run(["reconcile", str(root), str(root / "impl.txt"),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 0, out)
            got = json.loads(out)
            self.assertTrue(got["ok"])
            self.assertFalse(got["partial"])
            self.assertEqual(got["forward"], [])
            self.assertEqual(got["backward"], [])
            self.assertEqual(got["anchors"], [])
            self.assertEqual(got["warnings"], [])

    def test_underscore_prefix_finished_pattern(self):
        doc = "## XX_1 一\n\n## XX_2 二\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "XX_"}],
                   "landing": {"forward_series": ["XX_"],
                               "backward_series": ["XX_"]}}
            root, paths = make_setup(t, {"A.md": doc, "impl.txt": "XX_1 XX_2\n"},
                                     cfg)
            rc, out = run(["reconcile", str(root), str(root / "impl.txt"),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 0, out)
            got = json.loads(out)
            self.assertEqual(got["forward"], [])
            self.assertEqual(got["backward"], [])

    def test_forward_missing(self):
        doc = "## TC-1 一\n\n## TC-2 二\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}],
                   "landing": {"forward_series": ["TC-"], "backward_series": ["TC-"]}}
            root, paths = make_setup(t, {"A.md": doc, "impl.txt": "TC-1\n"}, cfg)
            rc, out = run(["reconcile", str(root), str(root / "impl.txt"),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            self.assertFalse(got["ok"])
            self.assertEqual(len(got["forward"]), 1)
            self.assertEqual(got["forward"][0]["rule"], "forward")
            self.assertEqual(got["forward"][0]["series"], "TC-")
            self.assertIn("TC-2", got["forward"][0]["message"])

    def test_backward_dangling(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"],
                   "series": [{"prefix": "TC-"}, {"prefix": "DEC-"}],
                   "landing": {"backward_series": ["DEC-"]}}
            root, paths = make_setup(
                t, {"A.md": "## TC-1 一\n", "impl.txt": "DEC-9\n"}, cfg)
            rc, out = run(["reconcile", str(root), str(root / "impl.txt"),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            self.assertEqual(len(got["backward"]), 1)
            self.assertEqual(got["backward"][0]["rule"], "backward")
            self.assertEqual(got["backward"][0]["series"], "DEC-")
            self.assertIn("DEC-9", got["backward"][0]["message"])

    def test_partial_downgrades_forward(self):
        doc = "## TC-1 一\n\n## TC-2 二\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}],
                   "landing": {"forward_series": ["TC-"], "backward_series": ["TC-"],
                               "partial_marker": "尚未落地"}}
            root, paths = make_setup(t, {"A.md": doc, "impl.txt": "TC-1\n"}, cfg)
            rc, out = run(["reconcile", str(root), str(root / "impl.txt"),
                           "--landing-status", "partial",
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 0, out)
            got = json.loads(out)
            self.assertTrue(got["ok"])
            self.assertTrue(got["partial"])
            self.assertEqual(got["forward"], [])
            fw = [w for w in got["warnings"] if w["rule"] == "forward"]
            self.assertEqual(len(fw), 1)
            self.assertIn("TC-2", fw[0]["message"])
            self.assertIn("尚未落地", fw[0]["message"])

    def test_not_yet_exits_3_without_reading_docs(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}],
                   "landing": {"anchors": {"document": "missing.md"}}}
            root, paths = make_setup(t, {}, cfg)
            rc, out = run(["reconcile", str(root), "--landing-status", "not-yet",
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 3)
            got = json.loads(out)
            self.assertFalse(got["ok"])
            self.assertTrue(got["not_landed"])
            self.assertIsInstance(got["errors"], list)

    def test_infeasible_excluded(self):
        doc = "## TCOV-1 甲\n\n## TCOV-2 乙\n"
        cov = (
            "| 覆盖项编号 | 覆盖它的用例编号 |\n"
            "|:---|:---|\n"
            "| TCOV-1 | TC-1 |\n"
            "| TCOV-2 | 不可行 |\n"
        )
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"],
                   "series": [{"prefix": "TC-"}, {"prefix": "TCOV-"}],
                   "landing": {
                       "forward_series": ["TCOV-"],
                       "infeasible": {
                           "document": "C.md",
                           "id_column": "覆盖项编号",
                           "case_column": "覆盖它的用例编号",
                           "series": "TCOV-",
                           "case_series": "TC-",
                           "marker": "不可行",
                       },
                   }}
            root, paths = make_setup(
                t, {"A.md": doc, "C.md": cov, "impl.txt": "TCOV-1\n"}, cfg)
            rc, out = run(["reconcile", str(root), str(root / "impl.txt"),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 0, out)
            got = json.loads(out)
            self.assertTrue(got["ok"])
            self.assertEqual(got["forward"], [])

    def test_anchor_refs(self):
        a = ("# 甲\n\n## TC-1 一\n\n"
             "见 1.2 第 4 小节第 3 条，也见 1.2 第 4 小节第 9 条。\n")
        i_doc = (
            "### 1.2 访问控制\n\n"
            "**4. 用户登录**\n\n"
            "**第 3 条：密码错误提示**\n\n"
            "另见第 4 小节第 3 条，还有第 4 小节。\n"
        )
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}],
                   "landing": {"anchors": {"document": "I.md"}}}
            root, paths = make_setup(
                t, {"A.md": a, "I.md": i_doc, "impl.txt": "见 1.2 第 4 小节。\n"}, cfg)
            rc, out = run(["reconcile", str(root), str(root / "impl.txt"),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            self.assertEqual(len(got["anchors"]), 1)
            err = got["anchors"][0]
            self.assertEqual(err["rule"], "anchor")
            self.assertIsNone(err["series"])
            self.assertEqual(err["where"], "A.md")
            self.assertIn("1.2 第 4 小节第 9 条", err["message"])
            self.assertNotIn("第 4 小节第 3 条", err["message"])

    def test_excludes_docs_and_dot_dirs(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}],
                   "landing": {"forward_series": ["TC-"], "backward_series": ["TC-"]}}
            root, paths = make_setup(t, {}, cfg)
            (root / "A.md").write_text("## TC-1 一\n\n见 TC-1。\n", encoding="utf-8")
            (root / "impl.txt").write_text("无关文本\n", encoding="utf-8")
            (root / ".hidden").mkdir()
            (root / ".hidden" / "secret.txt").write_text("TC-1\n", encoding="utf-8")
            rc, out = run(["reconcile", str(root), str(root),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            self.assertFalse(got["ok"])
            self.assertEqual([e["rule"] for e in got["forward"]], ["forward"])
            self.assertIn("TC-1", got["forward"][0]["message"])
            self.assertTrue(any(w["rule"] == "skipped" for w in got["warnings"]))

    def test_skipped_binary_and_large_reported(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"A.md": "## TC-1 一\n"}, cfg)
            out_dir = root / "out"
            out_dir.mkdir()
            (out_dir / "good.txt").write_text("nothing\n", encoding="utf-8")
            (out_dir / "bin.dat").write_bytes(b"\xff\xfe\x00\x80")
            (out_dir / "big.txt").write_bytes(b"x" * (8 * 1024 * 1024 + 1))
            rc, out = run(["reconcile", str(root), str(out_dir),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 0, out)
            got = json.loads(out)
            self.assertTrue(got["ok"])
            rules = {w["rule"] for w in got["warnings"]}
            self.assertIn("unreadable", rules)
            self.assertIn("too_large", rules)

    def test_reconcile_no_path_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"A.md": "## TC-1 一\n"}, cfg)
            rc, out = run(["reconcile", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 2)
            got = json.loads(out)
            self.assertFalse(got["ok"])
            self.assertIn("成品路径", " ".join(got["errors"]))

    def test_reconcile_json_shape(self):
        doc = "## TC-1 一\n\n## TC-2 二\n"
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}],
                   "landing": {"forward_series": ["TC-"], "backward_series": ["TC-"]}}
            root, paths = make_setup(t, {"A.md": doc, "impl.txt": "TC-1\n"}, cfg)
            rc, out = run(["reconcile", str(root), str(root / "impl.txt"),
                           "--landing-status", "partial",
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 0, out)
            got = json.loads(out)
            self.assertEqual(set(got), {"ok", "partial", "forward", "backward",
                                        "anchors", "warnings"})
            self.assertIs(got["ok"], True)
            self.assertIs(got["partial"], True)
            self.assertTrue(got["warnings"])
            for key in ("forward", "backward", "anchors", "warnings"):
                self.assertIsInstance(got[key], list)
                for item in got[key]:
                    self.assertEqual(set(item), {"series", "rule", "message", "where"})

    def test_missing_anchor_doc_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}],
                   "landing": {"anchors": {"document": "I.md"}}}
            root, paths = make_setup(t, {"A.md": "## TC-1 一\n", "impl.txt": "x\n"}, cfg)
            rc, out = run(["reconcile", str(root), str(root / "impl.txt"),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 2)
            self.assertIn("I.md", out)

    def test_missing_finished_path_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"A.md": "## TC-1 一\n"}, cfg)
            rc, out = run(["reconcile", str(root), str(root / "nope"),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 2)
            self.assertIn("nope", out)

    def test_reconcile_metachar_prefix(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "T.C-"}],
                   "landing": {"forward_series": ["T.C-"]}}
            root, paths = make_setup(
                t, {"A.md": "## T.C-1 一\n", "impl.txt": "TXC-1\n"}, cfg)
            rc, out = run(["reconcile", str(root), str(root / "impl.txt"),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            self.assertEqual(len(got["forward"]), 1)
            self.assertIn("T.C-1", got["forward"][0]["message"])

    def test_reconcile_parent_dir_excludes_docs(self):
        with tempfile.TemporaryDirectory() as t:
            proj = Path(t) / "proj"
            proj.mkdir()
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}],
                   "landing": {"forward_series": ["TC-"]}}
            root, paths = make_setup(
                str(proj), {"A.md": "## TC-1 一\n\n## TC-2 二\n",
                            "impl.txt": "TC-1\n"}, cfg)
            rc, out = run(["reconcile", str(root), t,
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 1)
            got = json.loads(out)
            self.assertEqual(len(got["forward"]), 1)
            self.assertIn("TC-2", got["forward"][0]["message"])
            self.assertTrue(any(w["rule"] == "skipped" for w in got["warnings"]))

    def test_reconcile_no_docs_exits_2(self):
        with tempfile.TemporaryDirectory() as t:
            cfg = {"documents": ["A.md"], "series": [{"prefix": "TC-"}]}
            root, paths = make_setup(t, {"impl.txt": "x\n"}, cfg)
            rc, out = run(["reconcile", str(root), str(root / "impl.txt"),
                           "--config", paths[0], "--json"])
            self.assertEqual(rc, 2)
            self.assertIn("一份文档都没读到", out)


class JsonAndExtensionTests(unittest.TestCase):
    """define.json、watermark、strict_series、expand_ranges、--with-locations 与 derive.json。"""

    def tc_series(self, extra_checks=None, extra_wm=None):
        checks = {
            "require_nonempty": False,
            "duplicate": True,
            "contiguous": False,
            "dangling_documents": ["Data.json"],
            "expand_ranges": True,
        }
        if extra_checks:
            checks.update(extra_checks)
        item = {
            "prefix": "TC-",
            "define": {
                "headings": False,
                "bold": False,
                "table_columns": [],
                "json": {
                    "locations": [
                        {"document": "Data.json", "array": "cases"}
                    ]
                },
            },
            "checks": checks,
        }
        if extra_wm is not None:
            item["watermark"] = extra_wm
        return item

    def test_json_check_and_with_locations_contract(self):
        docs = {
            "Data.json": json.dumps({
                "cases": [
                    {"id": "TC-1", "note": "引用 TC-2 与 DTC-50"},
                    {"id": "TC-1"},
                    {"id": "TC-01"},
                ]
            }, ensure_ascii=False)
        }
        cfg = {"documents": ["Data.json"], "series": [self.tc_series()]}
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, docs, cfg)
            cfg_args = ["--config", paths[0]]
            rc, out = run(["check", str(root), *cfg_args, "--json"])
            self.assertEqual(rc, 1)
            data = json.loads(out)
            for err in data["errors"]:
                self.assertEqual(
                    set(err), {"series", "rule", "message", "where"}
                )
            rules = sorted(e["rule"] for e in data["errors"])
            # TC-1 重复（1 条 duplicate）、TC-01 形制（1 条 format）、TC-2 悬空（1 条 dangling）
            self.assertEqual(rules, ["dangling", "duplicate", "format"])

            rc, out = run([
                "check", str(root), *cfg_args, "--json", "--with-locations"
            ])
            self.assertEqual(rc, 1)
            data = json.loads(out)
            by_rule = {e["rule"]: e for e in data["errors"]}
            dup = by_rule["duplicate"]
            self.assertEqual(
                (dup["file"], dup["entry_id"], dup["field"]),
                ("Data.json", "TC-1", "cases[1]"),
            )
            fmt = by_rule["format"]
            self.assertEqual(
                (fmt["file"], fmt["entry_id"], fmt["field"]),
                ("Data.json", "TC-01", "cases[2].id"),
            )
            dang = by_rule["dangling"]
            self.assertEqual(dang["field"], "cases[0].note")
            self.assertEqual(dang["entry_id"], "TC-1")

            rc, out = run(["overview", str(root), "--with-locations"])
            self.assertEqual(rc, 2)
            self.assertIn("--with-locations", out)

    def test_dangling_range_expansion_and_non_json_ref_doc(self):
        docs = {
            "Data.json": json.dumps({"cases": [{"id": "TC-1"}]}),
            "Ref.md": "补充 TC-1 至 TC-3\n",
        }
        s = self.tc_series()
        s["checks"]["dangling_documents"] = ["Ref.md"]
        cfg = {"documents": ["Data.json"], "series": [s]}
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, docs, cfg)
            rc, out = run([
                "check", str(root), "--config", paths[0],
                "--json", "--with-locations",
            ])
            self.assertEqual(rc, 1)
            fields = sorted(
                e["field"] for e in json.loads(out)["errors"]
                if e["rule"] == "dangling"
            )
            self.assertEqual(fields, ["Ref.md:1", "Ref.md:1"])

        s2 = self.tc_series(extra_checks={"expand_ranges": False})
        s2["checks"]["dangling_documents"] = ["Ref.md"]
        cfg2 = {"documents": ["Data.json"], "series": [s2]}
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, docs, cfg2)
            rc, out = run([
                "check", str(root), "--config", paths[0],
                "--json", "--with-locations",
            ])
            self.assertEqual(rc, 1)
            fields = sorted(
                e["field"] for e in json.loads(out)["errors"]
                if e["rule"] == "dangling"
            )
            # expand_ranges=False 时 TC-1 至 TC-3 只识别单串 TC-1 与 TC-3，不展开 TC-2
            self.assertEqual(fields, ["Ref.md:1"])

    def test_locations_document_read_without_documents_repeat(self):
        docs = {
            "Main.json": json.dumps({"items": [{"id": "REQ-4"}]}),
            "Extra.json": json.dumps({"rows": [{"code": "REQ-6"}]}),
        }
        cfg = {
            "documents": ["Main.json"],
            "series": [{
                "prefix": "REQ-",
                "define": {
                    "headings": False, "bold": False,
                    "json": {"locations": [
                        {"document": "Main.json", "array": "items"},
                        {"document": "Extra.json", "array": "rows", "field": "code"},
                    ]},
                },
                "checks": {"require_nonempty": False, "dangling_documents": []},
            }],
        }
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, docs, cfg)
            rc, out = run([
                "issue", str(root), "REQ-", "--config", paths[0], "--json"
            ])
            self.assertEqual(rc, 0, out)
            self.assertEqual(json.loads(out)["numbers"], ["REQ-7"])

    def test_scan_strings_and_json_markdown_isolation(self):
        docs = {
            "Data.json": json.dumps({
                "title": "## TC-50 标题样式字符串不算 heading",
                "note": "见 TC-4",
                "cases": [{"id": "TC-1"}],
            }, ensure_ascii=False)
        }
        s = self.tc_series(extra_checks={"duplicate": False, "dangling_documents": []})
        s["define"]["headings"] = True
        s["define"]["json"]["scan_strings"] = True
        cfg = {"documents": ["Data.json"], "series": [s]}
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, docs, cfg)
            rc, out = run([
                "overview", str(root), "--config", paths[0], "--json"
            ])
            self.assertEqual(rc, 0, out)
            row = json.loads(out)["series"][0]
            # scan_strings 把字符串值里的编号也算定义处：TC-50、TC-4、TC-1 都在
            self.assertEqual(row["max_defined"], 50)
            self.assertEqual(row["next"], 51)

    def test_watermark_sources_and_boundaries(self):
        docs = {
            "Data.json": json.dumps({
                "cases": [{"id": "TC-2"}],
                "matrix": [{"refs": ["TC-5", "TC-8"]}],
            }, ensure_ascii=False),
            "Basis.json": json.dumps({
                "rows": [{"text": "DTC-90 不算，补做 TC-3 至 TC-6，再提 BTC-100"}]
            }, ensure_ascii=False),
        }
        wm = {
            "json_refs": [{"document": "Data.json", "path": ["matrix", "refs"]}],
            "text_documents": ["Basis.json", "Missing.json"],
        }
        s = self.tc_series(extra_wm=wm)
        cfg = {"documents": ["Data.json"], "series": [s]}
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, docs, cfg)
            rc, out = run([
                "issue", str(root), "TC-", "--config", paths[0], "--json"
            ])
            self.assertEqual(rc, 0, out)
            # 定义处 TC-2、json_refs 最大 TC-8、Basis 区间展开到 TC-6 且 DTC-90 不算
            self.assertEqual(json.loads(out)["numbers"], ["TC-9"])

            rc, out = run([
                "overview", str(root), "--config", paths[0], "--json"
            ])
            row = json.loads(out)["series"][0]
            self.assertEqual((row["max_defined"], row["next"]), (2, 9))

    def test_strict_series_and_config_merge(self):
        cfg1 = {"documents": ["Data.json"], "series": [self.tc_series()]}
        cfg2 = {
            "strict_series": True,
            "series": [{
                "prefix": "EXT-",
                "define": {
                    "headings": False, "bold": False,
                    "json": {"locations": [
                        {"document": "Data.json", "array": "ext"}
                    ]},
                },
                "checks": {"require_nonempty": False, "dangling_documents": []},
            }],
        }
        docs = {"Data.json": json.dumps({"cases": [], "ext": [{"id": "EXT-3"}]})}
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, docs, cfg1, cfg2)
            both = ["--config", paths[0], "--config", paths[1]]
            rc, out = run(["issue", str(root), "NOPE-", *both, "--json"])
            self.assertEqual(rc, 2)
            self.assertIn("NOPE-", out)
            rc, out = run(["issue", str(root), "EXT-", *both, "--json"])
            self.assertEqual(rc, 0, out)
            self.assertEqual(json.loads(out)["numbers"], ["EXT-4"])
            rc, out = run(["issue", str(root), "EXT", *both, "--json"])
            self.assertEqual(rc, 2)
            self.assertIn("漏了结尾", out)

        # 未开 strict_series 时保持旧行为：未声明前缀仍可发号
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, docs, cfg1)
            rc, out = run([
                "issue", str(root), "NOPE-", "--config", paths[0], "--json"
            ])
            self.assertEqual(rc, 0, out)
            self.assertEqual(json.loads(out)["numbers"], ["NOPE-1"])

    def test_derive_json_names_and_skip(self):
        derive = {
            "template": "dir-{procedure}-{position}-IT-{case}-{name}",
            "procedure_series": "PH-",
            "order_field": "items",
            "case_series": "IT-",
            "name_field": "label",
            "case_columns": [],
            "json": {
                "procedure_document": "Phases.json",
                "procedure_array": "phases",
                "case_document": "Items.json",
                "case_array": "items",
                "skip": {"field": "mode", "values": ["manual"]},
                "auto_width": True,
                "value_field": "mode",
            },
        }
        cfg = {
            "documents": ["Items.json", "Phases.json"],
            "series": [
                {"prefix": "PH-", "checks": {"require_nonempty": False, "dangling_documents": []}},
                {"prefix": "IT-", "derive": derive,
                 "checks": {"require_nonempty": False, "dangling_documents": []}},
            ],
        }
        docs = {
            "Items.json": json.dumps({
                "items": [{"id": "IT-1", "label": "alpha"}]
            }),
            "Phases.json": json.dumps({
                "phases": [
                    {"id": "PH-100", "mode": "auto", "items": ["IT-1"]},
                    {"id": "PH-2", "mode": "manual", "items": ["IT-1"]},
                ]
            }),
        }
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, docs, cfg)
            rc, out = run(["names", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 0, out)
            self.assertEqual(json.loads(out), [
                {"tp_ref": "PH-100", "mode": "auto",
                 "dir_name": ["dir-100-001-IT-1-alpha"]},
                {"tp_ref": "PH-2", "mode": "manual", "dir_name": []},
            ])

            rc, out = run([
                "names", str(root), "PH-100", "--config", paths[0]
            ])
            self.assertEqual(rc, 0)
            self.assertIn("dir-100-001-IT-1-alpha", out)

            # 业务枚举（如 mode 不在业务方枚举表里）不归 names 管；
            # names 只拦它自己派生要用到的数据缺陷（如引用未定义编号）。
            docs["Phases.json"] = json.dumps({
                "phases": [
                    {"id": "PH-1", "mode": "whatever-mode", "items": ["IT-99"]}
                ]
            })
            (root / "Phases.json").write_text(docs["Phases.json"], encoding="utf-8")
            rc, out = run(["names", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 2)
            self.assertIn("引用了未定义的编号", out)

    def test_derive_json_bad_skip_or_missing_key_config_exits_2(self):
        base_json = {
            "procedure_document": "P.json", "procedure_array": "p",
            "case_document": "C.json", "case_array": "c",
        }
        for bad_json in (
            {k: v for k, v in base_json.items() if k != "case_array"},
            {**base_json, "skip": {"field": "mode", "values": "manual"}},
        ):
            derive = {
                "template": "{procedure}",
                "procedure_series": "PH-",
                "order_field": "items",
                "case_series": "IT-",
                "name_field": "label",
                "case_columns": [],
                "json": bad_json,
            }
            cfg = {"series": [{"prefix": "IT-", "derive": derive}]}
            with tempfile.TemporaryDirectory() as t:
                root, paths = make_setup(t, {}, cfg)
                rc, out = run(["names", str(root), "--config", paths[0]])
                self.assertEqual(rc, 2)
                self.assertIn("derive.json", out)

    def test_zero_pad_huge_digits_does_not_crash(self):
        s = {
            "prefix": "TC-",
            "define": {"table_columns": ["编号"]},
            "checks": {
                "require_nonempty": False,
                "dangling_documents": ["Ref.md"],
            },
        }
        huge = "TC-0" + "9" * 5000
        docs = {
            "Data.md": "| 编号 | 说明 |\n|---|---|\n| TC-01 | 补零 |\n| TC-1 | 正常 |\n",
            "Ref.md": "引用 " + huge + " 不崩\n",
        }
        cfg = {"documents": ["Data.md"], "series": [s]}
        with tempfile.TemporaryDirectory() as t:
            root, paths = make_setup(t, docs, cfg)
            rc, out = run(["check", str(root), "--config", paths[0], "--json"])
            self.assertEqual(rc, 1, out)
            errs = json.loads(out)["errors"]
            self.assertEqual(sorted(e["rule"] for e in errs), ["duplicate", "format"])
            self.assertTrue(any("TC-01" in e["message"] for e in errs))


if __name__ == "__main__":
    unittest.main()
