#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test-case-design 编号配置与 numbering-manager 集成的测试。

发号、总览与目录名派生统一走 numbering-manager 的公开入口 scripts/numbering.py，
配置为本技能根目录的 numbering.json，外加产出目录可选的同名配置文件（标准 series 格式）。

    python tests/test-case-design/test_numbering.py
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent / "plugin" / "skills" / "test-case-design"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))

from tcd import loader, report  # noqa: E402
from tcd.checks import numbering_check  # noqa: E402

NUMBERING_PY = (
    SKILL.parent / "numbering-manager" / "scripts" / "numbering.py"
)
DEFAULT_CONFIG = SKILL / "numbering.json"
CHECK_DOCS_PY = SCRIPTS / "check_docs.py"


def write_docs(root, files):
    """把给定的 JSON 写进产出目录；未传入的文件不创建。"""
    root = Path(root)
    for name, data in files.items():
        path = root / name
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def write_config(root, data_or_text):
    """写产出目录可选的 numbering.json：bytes 原样写，str 当原文写，其余转 JSON。"""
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


def ext_series_item():
    """额外系列 REQ- 的标准声明：编号落在既有字符串字段值里，用 scan_strings 识别。

    不往六份 JSON 加自定义顶层数组或字段（避免撞 schema 白名单），不查悬空引用。
    """
    return {
        "prefix": "REQ-",
        "define": {
            "headings": False,
            "bold": False,
            "table_columns": [],
            "json": {"scan_strings": True},
        },
        "checks": {
            "require_nonempty": False,
            "duplicate": False,
            "contiguous": False,
            "dangling_documents": [],
            "expand_ranges": True,
        },
    }


class NumberingCliBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def run_num(self, sub, *args, use_root_config=True, json_mode=True):
        cmd = [sys.executable, "-X", "utf8", str(NUMBERING_PY), sub, str(self.root)]
        cmd.extend(str(a) for a in args)
        cmd.extend(["--config", str(DEFAULT_CONFIG)])
        extra_cfg = self.root / "numbering.json"
        if use_root_config and extra_cfg.is_file():
            cmd.extend(["--config", str(extra_cfg)])
        if json_mode:
            cmd.append("--json")
        proc = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8"
        )
        return proc.returncode, proc.stdout, proc.stderr

    def issue_numbers(self, prefix, count=1, **kwargs):
        code, out, err = self.run_num(
            "issue", prefix, "--count", str(count), **kwargs
        )
        self.assertEqual(code, 0, out + err)
        return json.loads(out)["numbers"]


class ConfigTests(NumberingCliBase):
    def test_builtin_series_without_optional_config(self):
        self.assertEqual(self.issue_numbers("TC-"), ["TC-1"])
        code, out, err = self.run_num("issue", "EXT-", "--count", "1")
        self.assertEqual(code, 2, out + err)
        data = json.loads(out)
        self.assertFalse(data["ok"])
        self.assertIn("EXT-", "\n".join(data["errors"]))

    def test_strict_series_unknown_prefix_and_hint(self):
        code, out, err = self.run_num("issue", "EXT-", json_mode=True)
        self.assertEqual(code, 2)
        text = out + err
        self.assertIn("EXT-", text)
        for p in ("TM-", "TCOV-", "TC-", "TP-", "DATA-", "ENV-", "DEC-"):
            self.assertIn(p, text)

        code, out, err = self.run_num("issue", "TC")
        self.assertEqual(code, 2)
        self.assertIn("不认识的编号前缀", out + err)
        self.assertIn("是不是漏了结尾的", out + err)

        code, out, err = self.run_num("issue", "NOPE-")
        self.assertEqual(code, 2)
        self.assertIn("不认识的编号前缀", out + err)
        self.assertNotIn("是不是漏了结尾的", out + err)

    def test_extra_series_merges_with_default_config(self):
        write_config(self.root, {"series": [ext_series_item()]})
        write_docs(
            self.root,
            {
                "Test Model Specification.json": {
                    "models": [{"id": "TM-1", "goal": "覆盖 REQ-7 与 REQ-2"}]
                },
                loader.FILE_DECISION: {
                    "user_decisions": [{"id": "DEC-1", "text": "按 REQ-12 定"}]
                },
            },
        )
        # 前五份最大 REQ-7 与 Decision Basis 最大 REQ-12 合并取最高水位 12。
        self.assertEqual(self.issue_numbers("REQ-"), ["REQ-13"])
        self.assertEqual(self.issue_numbers("TC-"), ["TC-1"])

        code, out, err = self.run_num("overview", json_mode=True)
        self.assertEqual(code, 0, err)
        prefixes = [r["prefix"] for r in json.loads(out)["series"]]
        self.assertEqual(
            prefixes,
            ["TM-", "TCOV-", "TC-", "TP-", "DATA-", "ENV-", "DEC-", "REQ-"],
        )

    def test_strict_series_rejects_unlisted_req_prefix(self):
        code, out, err = self.run_num("issue", "REQ-", json_mode=True)
        self.assertEqual(code, 2)

    def test_invalid_config_returns_2_without_numbers(self):
        bad_configs = [
            "{",
            "[]",
            {"extra_series": ["EXT-"]},
            {"series": "EXT-"},
            {"series": [{"prefix": "TC-", "define": {"headings": True}}]},
            b"\xff\xfe",
        ]
        for bad in bad_configs:
            with self.subTest(bad=bad):
                write_config(self.root, bad)
                code, out, err = self.run_num(
                    "issue", "TC-", use_root_config=True, json_mode=False
                )
                self.assertEqual(code, 2, out + err)
                self.assertFalse(
                    any(
                        line.strip().startswith("TC-") and line.strip()[3:].isdigit()
                        for line in (out + "\n" + err).splitlines()
                    ),
                    (out, err),
                )

    def test_missing_root_dir_returns_2(self):
        proc = subprocess.run(
            [
                sys.executable, str(NUMBERING_PY), "issue",
                str(self.root / "missing"), "TC-",
                "--config", str(DEFAULT_CONFIG), "--json",
            ],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("读不到目录：", proc.stdout)


class IssueTests(NumberingCliBase):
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
        # 定义处 TC-3、引用字段 TC-5、Decision Basis 文本 TC-10 取最大；description 不计。
        self.assertEqual(self.issue_numbers("TC-"), ["TC-11"])

    def test_issue_count_and_count_validation(self):
        write_docs(
            self.root, {loader.FILE_MODEL: {"models": [{"id": "TM-2"}]}}
        )
        self.assertEqual(self.issue_numbers("TM-", 3), ["TM-3", "TM-4", "TM-5"])
        for bad in ("0", "-1", "abc"):
            with self.subTest(bad=bad):
                code, out, err = self.run_num(
                    "issue", "TM-", "--count", bad
                )
                self.assertEqual(code, 2)
                self.assertIn("--count", out + err)

    def test_issue_dec_ignores_b_watermark(self):
        write_docs(
            self.root,
            {
                loader.FILE_DECISION: {
                    "user_decisions": [{"id": "DEC-1", "text": "DEC-99"}],
                    "model_decisions": [{"id": "DEC-2"}],
                }
            },
        )
        self.assertEqual(self.issue_numbers("DEC-", 2), ["DEC-3", "DEC-4"])

    def test_issue_empty_and_partial_docs(self):
        self.assertEqual(self.issue_numbers("TM-"), ["TM-1"])
        write_docs(
            self.root, {loader.FILE_DATA: {"data_items": [{"id": "DATA-4"}]}}
        )
        self.assertEqual(self.issue_numbers("DATA-"), ["DATA-5"])

    def test_issue_prefix_boundary_and_range(self):
        write_docs(
            self.root,
            {
                loader.FILE_DECISION: {
                    "user_decisions": [
                        {"id": "DEC-1", "text": "DTC-50、BTC-100、CODEC-12、_TC-9 不算"}
                    ]
                }
            },
        )
        self.assertEqual(self.issue_numbers("TC-"), ["TC-1"])
        write_docs(
            self.root,
            {
                loader.FILE_DECISION: {
                    "user_decisions": [
                        {"id": "DEC-1", "text": "补做 TC-2 至 TC-6，见TC-1"}
                    ]
                }
            },
        )
        self.assertEqual(self.issue_numbers("TC-"), ["TC-7"])

    def test_human_readable_issue_stdout(self):
        code, out, err = self.run_num(
            "issue", "TM-", "--count", "2", json_mode=False
        )
        self.assertEqual(code, 0, err)
        self.assertEqual(out.splitlines()[0], "TM-1")
        self.assertEqual(out.splitlines()[1], "TM-2")


class OverviewTests(NumberingCliBase):
    def test_overview_json_and_text(self):
        write_config(self.root, {"series": [ext_series_item()]})
        write_docs(
            self.root,
            {
                loader.FILE_MODEL: {
                    "models": [{"id": "TM-2"}],
                },
                loader.FILE_CASE: {
                    "coverage_items": [],
                    "cases": [{"id": "TC-3", "description": "普通文本"}],
                    "coverage_map": [],
                },
                loader.FILE_DECISION: {
                    "user_decisions": [{"id": "DEC-1", "text": "TC-5 TM-4 DEC-99 REQ-9"}]
                },
            },
        )
        code, out, err = self.run_num("overview")
        self.assertEqual(code, 0, err)
        rows = {r["prefix"]: r for r in json.loads(out)["series"]}
        self.assertEqual(rows["TM-"]["max_defined"], 2)
        self.assertEqual(rows["TM-"]["next"], 5)  # Decision Basis 提到 TM-4
        self.assertEqual(rows["TC-"]["next"], 6)  # Decision Basis 提到 TC-5
        self.assertEqual(rows["DEC-"]["next"], 2)  # DEC 不看文本里的 DEC-99
        self.assertEqual(rows["REQ-"]["next"], 10)  # scan_strings 扫到 REQ-9

        code, out, err = self.run_num("overview", json_mode=False)
        self.assertEqual(code, 0, err)
        self.assertIn("| 前缀 | 已用到 | 下一个可用 |", out)
        self.assertIn("| TM- | TM-2 | TM-5 |", out)
        self.assertIn("| DEC- | DEC-1 | DEC-2 |", out)


class NamesTests(NumberingCliBase):
    def _write_full_base(self):
        write_docs(
            self.root,
            {
                loader.FILE_CASE: {
                    "cases": [
                        {"id": "TC-1", "english_name": "login_ok"},
                        {"id": "TC-2", "english_name": "login_fail"},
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
        code, out, err = self.run_num("names")
        self.assertEqual(code, 0, err)
        items = json.loads(out)
        self.assertEqual(
            items,
            [
                {
                    "tp_ref": "TP-1",
                    "executor": "控制器",
                    "dir_name": [
                        "tp01-01-TC-1-login_ok",
                        "tp01-02-TC-2-login_fail",
                    ],
                },
                {"tp_ref": "TP-2", "executor": "脚本", "dir_name": []},
                {
                    "tp_ref": "TP-3",
                    "executor": "子代理",
                    "dir_name": [
                        "tp03-01-TC-2-login_fail",
                        "tp03-02-TC-1-login_ok",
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
                    "cases": [{"id": "TC-1", "english_name": "login_ok"}]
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
        code, out, err = self.run_num("names")
        self.assertEqual(code, 0, err)
        self.assertEqual(
            json.loads(out)[0]["dir_name"], ["tp100-001-TC-1-login_ok"]
        )

    def test_names_filter_single_procedure(self):
        self._write_full_base()
        code, out, err = self.run_num("names", "TP-3")
        self.assertEqual(code, 0, err)
        items = json.loads(out)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["tp_ref"], "TP-3")

        code, out, err = self.run_num("names", "TP-99")
        self.assertEqual(code, 2)
        self.assertIn("盘上没有", out + err)

        code, out, err = self.run_num("names", "TP-01")
        self.assertEqual(code, 2)
        self.assertIn("规程号格式不对", out + err)

    def test_names_stdout_redirect_and_no_out_option(self):
        self._write_full_base()
        code, out, err = self.run_num("names")
        target = self.root / "names.json"
        target.write_text(out, encoding="utf-8")
        self.assertEqual(
            json.loads(target.read_text(encoding="utf-8")), json.loads(out)
        )
        code, out, err = self.run_num("names", "--out", str(target))
        self.assertEqual(code, 2)
        self.assertIn("不认识的选项", out + err)

    def test_names_non_bmp_name_escaped(self):
        write_docs(
            self.root,
            {
                loader.FILE_CASE: {
                    "cases": [{"id": "TC-1", "english_name": "login_" + chr(0x1F600)}]
                },
                loader.FILE_PROC: {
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
        code, out, err = self.run_num("names")
        self.assertEqual(code, 0, err)
        self.assertIn("<U+1F600>", out)
        self.assertNotIn(chr(0x1F600), out)
        self.assertNotIn(chr(0x1F600), out)

    def test_names_validation_errors(self):
        ok_case = {"cases": [{"id": "TC-1", "english_name": "login_ok"}]}
        ok_proc = {
            "procedures": [
                {"id": "TP-1", "executor": "控制器", "ordered_tc_refs": ["TC-1"]}
            ]
        }

        def check(name, fragment, files):
            sub_root = self.root / name
            sub_root.mkdir()
            write_docs(sub_root, files)
            proc = subprocess.run(
                [
                    sys.executable, "-X", "utf8", str(NUMBERING_PY), "names",
                    str(sub_root), "--config", str(DEFAULT_CONFIG), "--json",
                ],
                capture_output=True, text=True, encoding="utf-8",
            )
            text = proc.stdout + proc.stderr
            self.assertEqual(proc.returncode, 2, f"{name}: {text!r}")
            self.assertIn(fragment, text, f"{name}: {text!r}")
            try:
                parsed = json.loads(proc.stdout)
            except json.JSONDecodeError:
                parsed = None
            self.assertFalse(isinstance(parsed, list), f"{name}: {text!r}")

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
                        "cases": [{"id": bad_id, "english_name": "login_ok"}]
                    },
                    loader.FILE_PROC: ok_proc,
                },
            )
        check(
            "case_empty_name",
            "缺合法 id 或 english_name",
            {
                loader.FILE_CASE: {"cases": [{"id": "TC-1", "english_name": ""}]},
                loader.FILE_PROC: ok_proc,
            },
        )
        check(
            "case_duplicate",
            "cases 内编号重复：TC-1",
            {
                loader.FILE_CASE: {
                    "cases": [
                        {"id": "TC-1", "english_name": "login_ok"},
                        {"id": "TC-1", "english_name": "login_fail"},
                    ]
                },
                loader.FILE_PROC: ok_proc,
            },
        )
        check(
            "proc_item_not_dict",
            "procedures[0] 不是对象",
            {loader.FILE_CASE: ok_case, loader.FILE_PROC: {"procedures": [1]}},
        )
        check(
            "case_item_not_dict",
            "条目 cases[0] 缺合法 id 或 english_name",
            {loader.FILE_CASE: {"cases": [1]}, loader.FILE_PROC: ok_proc},
        )
        for label, bad_proc in (
            ("proc_bad_id", {"id": "TP-01", "executor": "控制器", "ordered_tc_refs": ["TC-1"]}),
            ("proc_executor_not_str", {"id": "TP-1", "executor": 123, "ordered_tc_refs": ["TC-1"]}),
            ("proc_refs_not_list", {"id": "TP-1", "executor": "控制器", "ordered_tc_refs": "TC-1"}),
        ):
            check(
                label,
                "TP-",
                {
                    loader.FILE_CASE: ok_case,
                    loader.FILE_PROC: {"procedures": [bad_proc]},
                },
            )
        check(
            "proc_ref_undefined",
            "TP-1 的 ordered_tc_refs 引用了未定义的编号：TC-9",
            {
                loader.FILE_CASE: ok_case,
                loader.FILE_PROC: {
                    "procedures": [
                        {"id": "TP-1", "executor": "控制器", "ordered_tc_refs": ["TC-9"]}
                    ]
                },
            },
        )
        check(
            "proc_duplicate",
            "TP-1",
            {
                loader.FILE_CASE: ok_case,
                loader.FILE_PROC: {
                    "procedures": [
                        {"id": "TP-1", "executor": "控制器", "ordered_tc_refs": ["TC-1"]},
                        {"id": "TP-1", "executor": "子代理", "ordered_tc_refs": ["TC-1"]},
                    ]
                },
            },
        )
    def test_executor_enum_checked_by_schema_not_names(self):
        example_dir = SKILL / "references" / "example"
        for name in loader.SIX_FILES:
            (self.root / name).write_bytes((example_dir / name).read_bytes())
        proc_path = self.root / loader.FILE_PROC
        procs = json.loads(proc_path.read_text(encoding="utf-8"))
        procs["procedures"][0]["executor"] = "控制器（脚本）"
        proc_path.write_text(
            json.dumps(procs, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        # 目录名派生照常算（它只按 skip 分流「脚本」，不管业务枚举取值）；
        # 枚举合法性由 check_docs.py 的 B9 统一报，不在 names 里重复查。
        code, out, err = self.run_num("names")
        self.assertEqual(code, 0, out + err)
        self.assertIsInstance(json.loads(out), list)

        chk = subprocess.run(
            [sys.executable, "-X", "utf8", str(CHECK_DOCS_PY), str(self.root)],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(chk.returncode, 1)
        self.assertIn("B9", chk.stdout)


class ExtraSeriesCheckIntegrationTests(NumberingCliBase):
    def test_example_plus_extra_series_passes_full_check_and_issues(self):
        example_dir = SKILL / "references" / "example"
        for name in loader.SIX_FILES:
            (self.root / name).write_bytes((example_dir / name).read_bytes())

        model_path = self.root / loader.FILE_MODEL
        model = json.loads(model_path.read_text(encoding="utf-8"))
        model["models"][0]["goal"] += "（对照外部需求 REQ-3）"
        model_path.write_text(
            json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        dec_path = self.root / loader.FILE_DECISION
        dec = json.loads(dec_path.read_text(encoding="utf-8"))
        dec["model_decisions"][0]["decision"] += "（依据外部需求 REQ-12）"
        dec_path.write_text(
            json.dumps(dec, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        write_config(self.root, {"series": [ext_series_item()]})

        # 六份字段白名单不受额外系列影响，REQ- 只参与发号与 overview、不查悬空，默认检查退 0。
        proc = subprocess.run(
            [
                sys.executable, "-X", "utf8", str(CHECK_DOCS_PY), str(self.root)
            ],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

        self.assertEqual(self.issue_numbers("REQ-"), ["REQ-13"])
        code, out, err = self.run_num("overview")
        self.assertEqual(code, 0, err)
        req_row = next(
            r for r in json.loads(out)["series"] if r["prefix"] == "REQ-"
        )
        self.assertEqual(req_row["next"], 13)

        # 旧的 extra_series 格式不再支持，报配置未知字段退 2。
        write_config(self.root, {"extra_series": ["EXT-"]})
        code, out, err = self.run_num("issue", "REQ-", json_mode=False)
        self.assertEqual(code, 2)
        self.assertIn("extra_series", out + err)


if __name__ == "__main__":
    unittest.main()
