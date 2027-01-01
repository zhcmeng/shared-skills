#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.diff（快照、结构化比较与 diff 子命令）的测试。

    python tests/test-case-design/test_diff.py
"""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from tcd import diff, loader, report  # noqa: E402

NON_BMP = chr(0x1F600)
TOP_KEYS = [
    "base_rev",
    "head_rev",
    "empty_tree",
    "series",
    "changed_ids",
    "changed_fields",
    "changed_TM",
    "changed_TCOV",
    "cov_changed_tcs",
    "coverage_map",
    "global_precond_changed",
    "common_preconditions",
    "model_trace",
]
SERIES_KEYS = ["TM", "TCOV", "TC", "TP", "DATA", "ENV", "DEC"]
SERIES_VALUE_KEYS = ["added", "deleted", "changed"]


def git(repo, *args, input_bytes=None):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        input=input_bytes,
        check=True,
        capture_output=True,
    )


def init_repo(tmp: Path) -> Path:
    repo = tmp / "repo"
    repo.mkdir()
    git(repo, "init")
    git(repo, "config", "user.name", "tcd-test")
    git(repo, "config", "user.email", "tcd-test@example.com")
    return repo


def commit_all(repo: Path, message: str) -> str:
    git(repo, "add", ".")
    git(repo, "commit", "-m", message)
    return git(repo, "rev-parse", "HEAD").stdout.decode().strip()


def write_docs(root: Path, docs: dict) -> None:
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    for name, data in docs.items():
        (root / name).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


def base_docs() -> dict:
    return {
        loader.FILE_MODEL: {
            "models": [
                {"id": "TM-1", "model_form": "状态转移", "goal": "旧目标"},
            ],
            "model_trace": [{"tm_refs": ["TM-1"], "note": "旧"}],
        },
        loader.FILE_CASE: {
            "coverage_items": [
                {"id": "TCOV-1", "goal": "旧覆盖目标"},
            ],
            "cases": [
                {
                    "id": "TC-1",
                    "goal": "旧用例目标一",
                    "input": "旧输入一",
                    "expected": "旧预期一",
                    "data_refs": ["DATA-1"],
                    "env_refs": ["ENV-1"],
                },
                {
                    "id": "TC-2",
                    "goal": "旧用例目标二",
                    "input": "旧输入二",
                    "expected": "旧预期二",
                },
            ],
            "common_preconditions": "公共前置 A",
            "coverage_map": [
                {"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-2"]},
            ],
        },
        loader.FILE_PROC: {
            "procedures": [
                {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-2"]},
            ],
        },
        loader.FILE_DATA: {
            "data_items": [
                {
                    "id": "DATA-1",
                    "item_name": "数据一",
                    "reset_requirement": "旧重置",
                },
            ],
        },
        loader.FILE_ENV: {
            "environment_items": [
                {"id": "ENV-1", "item_name": "环境一"},
            ],
        },
        loader.FILE_DECISION: {
            "user_decisions": [
                {"id": "DEC-1", "rationale": "旧理由"},
            ],
            "model_decisions": [
                {"id": "DEC-2", "rationale": "模型旧理由"},
            ],
        },
    }


def capture_stdout(func, *args, **kwargs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = func(*args, **kwargs)
    return code, buf.getvalue()


def assert_input_error(test, marker, func, *args):
    with test.assertRaises(loader.InputError) as ctx:
        func(*args)
    test.assertIn(marker, str(ctx.exception))


class DiffTestBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def make_repo_with_base(self):
        repo = init_repo(self.tmp)
        prod = repo / "prod"
        prod.mkdir()
        write_docs(prod, base_docs())
        base = commit_all(repo, "base")
        return repo, prod, base


class SnapshotTests(DiffTestBase):
    def test_snapshot_worktree_and_git_with_subdir(self):
        repo, prod, base = self.make_repo_with_base()

        changed = base_docs()
        changed[loader.FILE_CASE]["common_preconditions"] = "工作区新前置"
        write_docs(prod, changed)

        work = diff.snapshot(prod, None)
        self.assertEqual(diff._ENTRY_SOURCES, loader._ENTRY_SOURCES)
        loaded = loader.load(prod)
        self.assertEqual(
            [(e.file, e.array, e.id) for e in work.all_entries],
            [(e.file, e.array, e.id) for e in loaded.all_entries],
        )
        self.assertEqual(
            work.raw(loader.FILE_CASE)["common_preconditions"], "工作区新前置"
        )
        self.assertEqual(work.present, {name: True for name in loader.SIX_FILES})
        self.assertEqual(work.raw(loader.FILE_MODEL)["models"][0]["id"], "TM-1")

        old = diff.snapshot(prod, base)
        self.assertEqual(
            old.raw(loader.FILE_CASE)["common_preconditions"], "公共前置 A"
        )
        self.assertTrue(all(old.present.values()))
        self.assertIsNotNone(old.entry("TC-1"))
        self.assertIsNotNone(old.entry("DEC-2"))
        self.assertEqual([e.id for e in old.entries("TCOV-")], ["TCOV-1"])

        git(repo, "rm", f"prod/{loader.FILE_DATA}")
        git(repo, "commit", "-m", "drop data")
        removed_rev = git(repo, "rev-parse", "HEAD").stdout.decode().strip()
        removed = diff.snapshot(prod, removed_rev)
        self.assertFalse(removed.present[loader.FILE_DATA])
        self.assertEqual(removed.raw(loader.FILE_DATA), {})
        self.assertTrue(removed.present[loader.FILE_MODEL])

        # 工作区缺一份文件：按空结构，present 记 False
        partial = self.tmp / "partial"
        write_docs(partial, base_docs())
        (partial / loader.FILE_ENV).unlink()
        snap = diff.snapshot(partial, None)
        self.assertFalse(snap.present[loader.FILE_ENV])
        self.assertEqual(snap.raw(loader.FILE_ENV), {})
        self.assertTrue(snap.present[loader.FILE_MODEL])

        # 错误分支
        assert_input_error(
            self, "读不到目录", diff.snapshot, self.tmp / "nope", None
        )
        assert_input_error(
            self, "读不到提交或不是合法树", diff.snapshot, prod, "no-such-rev"
        )
        plain = self.tmp / "plain"
        plain.mkdir()
        assert_input_error(
            self, "产出目录不在 git 工作区内", diff.snapshot, plain, "HEAD"
        )

        bad = self.tmp / "bad"
        write_docs(bad, base_docs())
        (bad / loader.FILE_MODEL).write_text("{not json", encoding="utf-8")
        assert_input_error(self, "不是合法 JSON", diff.snapshot, bad, None)
        (bad / loader.FILE_MODEL).write_text("[]", encoding="utf-8")
        assert_input_error(self, "顶层不是对象", diff.snapshot, bad, None)
        (bad / loader.FILE_MODEL).write_bytes(b"\xff\xfe\x00{}")
        assert_input_error(self, "读不了文件", diff.snapshot, bad, None)

        # git 版本里某文件不是合法 JSON
        bad_dir = repo / "baddir"
        write_docs(bad_dir, base_docs())
        (bad_dir / loader.FILE_MODEL).write_text("{bad", encoding="utf-8")
        bad_rev = commit_all(repo, "bad json in git")
        assert_input_error(
            self, "不是合法 JSON", diff.snapshot, bad_dir, bad_rev
        )


class ComputeTests(DiffTestBase):
    def test_compute_empty_and_identical(self):
        repo, prod, base = self.make_repo_with_base()

        result = diff.compute(prod, base, "HEAD")
        self.assertEqual(result["base_rev"], base)
        self.assertEqual(result["head_rev"], "HEAD")
        self.assertIs(result["empty_tree"], False)
        self.assertEqual(list(result["series"].keys()), SERIES_KEYS)
        for key in SERIES_KEYS:
            self.assertEqual(
                result["series"][key],
                {"added": [], "deleted": [], "changed": []},
            )
            self.assertEqual(list(result["series"][key].keys()), SERIES_VALUE_KEYS)
        self.assertEqual(result["changed_ids"], [])
        self.assertEqual(result["changed_fields"], {})
        self.assertEqual(result["changed_TM"], [])
        self.assertEqual(result["changed_TCOV"], [])
        self.assertEqual(result["cov_changed_tcs"], [])
        self.assertEqual(result["coverage_map"], {"changed_rows": []})
        self.assertIs(result["global_precond_changed"], False)
        self.assertEqual(
            result["common_preconditions"],
            {"before": "公共前置 A", "after": "公共前置 A"},
        )
        self.assertEqual(
            result["model_trace"], {"changed": False, "changed_tm_refs": []}
        )

        self.assertEqual(diff.compute(prod, base, None)["head_rev"], "工作区")
        self.assertEqual(diff.compute(prod, base, "工作区")["head_rev"], "工作区")

        empty = git(
            repo, "hash-object", "-t", "tree", "--stdin", input_bytes=b""
        ).stdout.decode().strip()
        empty_result = diff.compute(prod, empty, base)
        self.assertIs(empty_result["empty_tree"], True)
        for key in SERIES_KEYS:
            self.assertEqual(empty_result["series"][key]["deleted"], [])
            self.assertEqual(empty_result["series"][key]["changed"], [])
        self.assertEqual(empty_result["series"]["TM"]["added"], ["TM-1"])
        self.assertEqual(empty_result["series"]["TCOV"]["added"], ["TCOV-1"])
        self.assertEqual(
            empty_result["series"]["TC"]["added"], ["TC-1", "TC-2"]
        )
        self.assertEqual(empty_result["series"]["TP"]["added"], ["TP-1"])
        self.assertEqual(empty_result["series"]["DATA"]["added"], ["DATA-1"])
        self.assertEqual(empty_result["series"]["ENV"]["added"], ["ENV-1"])
        self.assertEqual(
            empty_result["series"]["DEC"]["added"], ["DEC-1", "DEC-2"]
        )
        rows = empty_result["coverage_map"]["changed_rows"]
        self.assertEqual(
            rows,
            [
                {
                    "tcov": "TCOV-1",
                    "before": None,
                    "after": ["TC-1", "TC-2"],
                    "union": ["TC-1", "TC-2"],
                }
            ],
        )

        # 工作区缺一份文件：按空结构，不算空树
        (prod / loader.FILE_ENV).unlink()
        gone = diff.compute(prod, base, None)
        self.assertIs(gone["empty_tree"], False)
        self.assertEqual(gone["series"]["ENV"]["deleted"], ["ENV-1"])

        partial_base = commit_all(repo, "drop env")
        from_partial = diff.compute(prod, partial_base, base)
        self.assertIs(from_partial["empty_tree"], False)
        self.assertEqual(from_partial["series"]["ENV"]["added"], ["ENV-1"])

    def test_series_changed_fields_and_order(self):
        repo = init_repo(self.tmp)
        prod = repo / "prod"
        prod.mkdir()

        old = base_docs()
        old[loader.FILE_CASE]["cases"] = [
            {
                "id": "TC-1",
                "goal": "旧目标一",
                "input": "旧输入一",
                "expected": "旧预期一",
                "data_refs": ["DATA-1"],
                "env_refs": ["ENV-1"],
            },
            {"id": "TC-2", "goal": "旧目标二", "input": "旧输入二", "expected": "旧预期二"},
            {
                "id": "TC-20",
                "goal": "旧目标二十",
                "input": "旧输入二十",
                "expected": "旧预期二十",
            },
        ]
        old[loader.FILE_PROC]["procedures"] = [
            {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-20"], "flag": True},
        ]
        old[loader.FILE_CASE]["coverage_map"] = [
            {"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-2"]},
        ]
        write_docs(prod, old)
        base = commit_all(repo, "base")

        new = base_docs()
        new[loader.FILE_MODEL]["models"] = [
            {"id": "TM-1", "model_form": "状态转移", "goal": "新目标"},
            {"id": "TM-2", "model_form": "状态转移", "goal": "新模型"},
        ]
        new[loader.FILE_CASE]["coverage_items"] = [
            {"id": "TCOV-1", "goal": "新覆盖目标"},
        ]
        new[loader.FILE_CASE]["cases"] = [
            {
                "id": "TC-1",
                "goal": "旧目标一",
                "input": "新输入一",
                "expected": "新预期一",
                "data_refs": ["DATA-1"],
                "env_refs": ["ENV-1"],
            },
            {"id": "TC-10", "goal": "新目标十", "input": "新输入十", "expected": "新预期十"},
            {
                "id": "TC-20",
                "goal": "新目标二十",
                "input": "旧输入二十",
                "expected": "旧预期二十",
            },
        ]
        new[loader.FILE_PROC]["procedures"] = [
            {"id": "TP-1", "ordered_tc_refs": ["TC-20", "TC-1"], "flag": 1},
        ]
        new[loader.FILE_DATA]["data_items"] = [
            {"id": "DATA-1", "item_name": "数据一", "reset_requirement": "新重置"},
        ]
        new[loader.FILE_ENV]["environment_items"] = [
            {"id": "ENV-1", "item_name": "新环境一"},
        ]
        new[loader.FILE_DECISION] = {
            "user_decisions": [{"id": "DEC-1", "rationale": "新理由"}],
            "model_decisions": [
                {"id": "DEC-2", "rationale": "模型旧理由"},
                {"id": "DEC-3", "rationale": "模型新理由"},
            ],
        }
        new[loader.FILE_CASE]["coverage_map"] = [
            {"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-10", "TC-20"]},
        ]
        write_docs(prod, new)
        commit_all(repo, "head")

        result = diff.compute(prod, base, "HEAD")
        self.assertEqual(
            list(result.keys()),
            TOP_KEYS,
        )
        series = result["series"]
        self.assertEqual(list(series.keys()), SERIES_KEYS)
        self.assertEqual(
            series["TM"], {"added": ["TM-2"], "deleted": [], "changed": ["TM-1"]}
        )
        self.assertEqual(
            series["TCOV"],
            {"added": [], "deleted": [], "changed": ["TCOV-1"]},
        )
        self.assertEqual(
            series["TC"],
            {"added": ["TC-10"], "deleted": ["TC-2"], "changed": ["TC-1", "TC-20"]},
        )
        self.assertEqual(
            series["TP"], {"added": [], "deleted": [], "changed": ["TP-1"]}
        )
        self.assertEqual(
            series["DATA"],
            {"added": [], "deleted": [], "changed": ["DATA-1"]},
        )
        self.assertEqual(
            series["ENV"], {"added": [], "deleted": [], "changed": ["ENV-1"]}
        )
        self.assertEqual(
            series["DEC"],
            {"added": ["DEC-3"], "deleted": [], "changed": ["DEC-1"]},
        )

        expected_ids = [
            "TM-1",
            "TM-2",
            "TCOV-1",
            "TC-1",
            "TC-2",
            "TC-10",
            "TC-20",
            "TP-1",
            "DATA-1",
            "ENV-1",
            "DEC-1",
            "DEC-3",
        ]
        self.assertEqual(result["changed_ids"], expected_ids)
        self.assertLess(
            result["changed_ids"].index("TC-2"),
            result["changed_ids"].index("TC-10"),
        )
        self.assertLess(
            result["changed_ids"].index("TC-10"),
            result["changed_ids"].index("TC-20"),
        )

        fields = result["changed_fields"]
        self.assertEqual(set(fields.keys()), set(expected_ids))
        self.assertEqual(list(fields["TC-1"].keys()), ["expected", "input"])
        self.assertEqual(
            fields["TC-1"]["input"], {"before": "旧输入一", "after": "新输入一"}
        )
        self.assertEqual(
            fields["TC-1"]["expected"], {"before": "旧预期一", "after": "新预期一"}
        )
        self.assertEqual(list(fields["TC-20"].keys()), ["goal"])
        self.assertEqual(
            fields["TC-20"]["goal"], {"before": "旧目标二十", "after": "新目标二十"}
        )

        self.assertEqual(
            list(fields["TC-2"].keys()), ["expected", "goal", "id", "input"]
        )
        for field in fields["TC-2"].values():
            self.assertIsNone(field["after"])
            self.assertIsInstance(field["before"], str)
        self.assertEqual(fields["TC-2"]["goal"]["before"], "旧目标二")

        self.assertEqual(
            list(fields["TC-10"].keys()), ["expected", "goal", "id", "input"]
        )
        for field in fields["TC-10"].values():
            self.assertIsNone(field["before"])
            self.assertIsInstance(field["after"], str)

        self.assertEqual(list(fields["TM-2"].keys()), ["goal", "id", "model_form"])
        for field in fields["TM-2"].values():
            self.assertIsNone(field["before"])

        self.assertEqual(
            list(fields["TP-1"].keys()), ["flag", "ordered_tc_refs"]
        )
        self.assertEqual(
            fields["TP-1"]["ordered_tc_refs"],
            {"before": ["TC-1", "TC-20"], "after": ["TC-20", "TC-1"]},
        )
        flag = fields["TP-1"]["flag"]
        self.assertIs(flag["before"], True)
        self.assertEqual(flag["after"], 1)
        self.assertNotIsInstance(flag["after"], bool)

        self.assertEqual(
            fields["DATA-1"],
            {"reset_requirement": {"before": "旧重置", "after": "新重置"}},
        )
        self.assertEqual(
            fields["ENV-1"],
            {"item_name": {"before": "环境一", "after": "新环境一"}},
        )
        self.assertEqual(
            fields["DEC-1"],
            {"rationale": {"before": "旧理由", "after": "新理由"}},
        )
        self.assertEqual(list(fields["DEC-3"].keys()), ["id", "rationale"])
        self.assertNotIn("DEC-2", fields)
        self.assertNotIn("coverage_map", fields)
        self.assertNotIn("model_trace", fields)

        self.assertEqual(result["changed_TM"], ["TM-1", "TM-2"])
        self.assertEqual(result["changed_TCOV"], ["TCOV-1"])
        self.assertEqual(
            result["cov_changed_tcs"], ["TC-1", "TC-10", "TC-20"]
        )
        self.assertEqual(
            result["coverage_map"]["changed_rows"],
            [
                {
                    "tcov": "TCOV-1",
                    "before": ["TC-1", "TC-2"],
                    "after": ["TC-1", "TC-10", "TC-20"],
                    "union": ["TC-1", "TC-2", "TC-10", "TC-20"],
                }
            ],
        )
        self.assertEqual(
            result["model_trace"], {"changed": False, "changed_tm_refs": []}
        )
        self.assertIs(result["global_precond_changed"], False)

    def test_coverage_map_changes_and_cov_changed_tcs(self):
        repo = init_repo(self.tmp)
        prod = repo / "prod"
        prod.mkdir()

        old = base_docs()
        old[loader.FILE_CASE]["coverage_items"] = [
            {"id": "TCOV-1", "goal": "g1-旧"},
            {"id": "TCOV-2", "goal": "g2"},
            {"id": "TCOV-4", "goal": "g4"},
            {"id": "TCOV-5", "goal": "g5"},
        ]
        old[loader.FILE_CASE]["cases"] = [{"id": "TC-1"}, {"id": "TC-2"}]
        old[loader.FILE_CASE]["coverage_map"] = [
            {"tcov": "TCOV-1", "tc_refs": ["TC-2", "TC-1"]},
            {"tcov": "TCOV-2", "tc_refs": ["TC-1"]},
            {"tcov": "TCOV-4", "tc_refs": ["TC-1"]},
            {"tcov": "TCOV-5", "tc_refs": ["TC-2", "TC-1"]},
        ]
        write_docs(prod, old)
        base = commit_all(repo, "base")

        new = base_docs()
        new[loader.FILE_CASE]["coverage_items"] = [
            {"id": "TCOV-1", "goal": "g1-新"},
            {"id": "TCOV-2", "goal": "g2"},
            {"id": "TCOV-3", "goal": "g3"},
            {"id": "TCOV-5", "goal": "g5"},
        ]
        new[loader.FILE_CASE]["cases"] = [
            {"id": "TC-1"},
            {"id": "TC-3"},
            {"id": "TC-4"},
        ]
        new[loader.FILE_CASE]["coverage_map"] = [
            {"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-2"]},
            {"tcov": "TCOV-2", "tc_refs": ["TC-1", "TC-3"]},
            {"tcov": "TCOV-3", "tc_refs": ["TC-1"]},
            {"tcov": "TCOV-5", "tc_refs": ["TC-1", "TC-4"]},
        ]
        write_docs(prod, new)
        result = diff.compute(prod, base, None)

        rows = result["coverage_map"]["changed_rows"]
        self.assertEqual(
            [row["tcov"] for row in rows],
            ["TCOV-2", "TCOV-3", "TCOV-4", "TCOV-5"],
        )
        self.assertEqual(
            rows[0],
            {
                "tcov": "TCOV-2",
                "before": ["TC-1"],
                "after": ["TC-1", "TC-3"],
                "union": ["TC-1", "TC-3"],
            },
        )
        self.assertEqual(
            rows[1],
            {
                "tcov": "TCOV-3",
                "before": None,
                "after": ["TC-1"],
                "union": ["TC-1"],
            },
        )
        self.assertEqual(
            rows[2],
            {
                "tcov": "TCOV-4",
                "before": ["TC-1"],
                "after": None,
                "union": ["TC-1"],
            },
        )
        self.assertEqual(
            rows[3],
            {
                "tcov": "TCOV-5",
                "before": ["TC-2", "TC-1"],
                "after": ["TC-1", "TC-4"],
                "union": ["TC-2", "TC-1", "TC-4"],
            },
        )
        # 只换序的 TCOV-1 不算变化行
        self.assertNotIn("TCOV-1", [row["tcov"] for row in rows])
        # 只含当前仍存在且被引用的 TC；已删除的 TC-2 不进
        self.assertEqual(result["cov_changed_tcs"], ["TC-1", "TC-3", "TC-4"])
        # 变化行 tcov 与对象字段变化的 TCOV 编号：TCOV-1 对象变化但非变化行
        self.assertEqual(
            result["changed_TCOV"],
            ["TCOV-1", "TCOV-2", "TCOV-3", "TCOV-4", "TCOV-5"],
        )
        self.assertEqual(
            result["series"]["TCOV"],
            {
                "added": ["TCOV-3"],
                "deleted": ["TCOV-4"],
                "changed": ["TCOV-1"],
            },
        )
        self.assertEqual(result["series"]["TC"]["added"], ["TC-3", "TC-4"])
        self.assertEqual(result["series"]["TC"]["deleted"], ["TC-2"])

    def test_model_trace_and_top_fields(self):
        repo, prod, base = self.make_repo_with_base()

        changed = base_docs()
        changed[loader.FILE_MODEL]["model_trace"] = [
            {"tm_refs": ["TM-2", "TM-1"], "note": "新"}
        ]
        changed[loader.FILE_CASE]["common_preconditions"] = "新前置"
        write_docs(prod, changed)

        result = diff.compute(prod, base, None)
        self.assertEqual(
            result["model_trace"],
            {"changed": True, "changed_tm_refs": ["TM-1", "TM-2"]},
        )
        self.assertEqual(result["changed_TM"], ["TM-1", "TM-2"])
        self.assertIs(result["global_precond_changed"], True)
        self.assertEqual(
            result["common_preconditions"],
            {"before": "公共前置 A", "after": "新前置"},
        )
        self.assertEqual(result["changed_ids"], [])
        self.assertEqual(result["changed_fields"], {})
        self.assertEqual(
            result["series"]["TM"],
            {"added": [], "deleted": [], "changed": []},
        )

        missing = base_docs()
        del missing[loader.FILE_MODEL]["model_trace"]
        del missing[loader.FILE_CASE]["common_preconditions"]
        write_docs(prod, missing)
        missing_rev = commit_all(repo, "missing top keys")

        odd = base_docs()
        odd[loader.FILE_MODEL]["model_trace"] = "not-a-list"
        odd[loader.FILE_CASE]["common_preconditions"] = ["not-a-string"]
        write_docs(prod, odd)
        odd_rev = commit_all(repo, "odd top keys")

        from_base = diff.compute(prod, base, missing_rev)
        self.assertEqual(
            from_base["model_trace"],
            {"changed": True, "changed_tm_refs": ["TM-1"]},
        )
        self.assertEqual(from_base["changed_TM"], ["TM-1"])
        self.assertIs(from_base["global_precond_changed"], True)
        self.assertEqual(
            from_base["common_preconditions"],
            {"before": "公共前置 A", "after": ""},
        )

        between = diff.compute(prod, missing_rev, odd_rev)
        self.assertEqual(
            between["model_trace"], {"changed": False, "changed_tm_refs": []}
        )
        self.assertIs(between["global_precond_changed"], False)
        self.assertEqual(
            between["common_preconditions"], {"before": "", "after": ""}
        )


class CmdDiffTests(DiffTestBase):
    def test_cmd_diff_writes_json_and_errors(self):
        repo, prod, base = self.make_repo_with_base()

        changed = base_docs()
        changed[loader.FILE_CASE]["common_preconditions"] = "新前置"
        write_docs(prod, changed)
        commit_all(repo, "head")

        out = self.tmp / "diff.json"
        code, text = capture_stdout(diff.cmd_diff, prod, base, "HEAD", out)
        self.assertEqual(code, report.EXIT_OK)
        self.assertIn("已写出结构化差异：", text)
        self.assertIn("changed_ids 0", text)
        self.assertIn(f"base_rev={base}", text)
        self.assertIn("empty_tree=false", text)

        raw = out.read_bytes()
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"))
        self.assertTrue(raw.endswith(b"\n"))
        self.assertNotIn(b"\r\n", raw)
        payload = json.loads(raw.decode("utf-8"))
        self.assertEqual(payload["base_rev"], base)
        self.assertEqual(payload["head_rev"], "HEAD")
        self.assertEqual(list(payload.keys()), TOP_KEYS)
        self.assertEqual(list(payload["series"].keys()), SERIES_KEYS)

        out.write_bytes(b"OLD-CONTENT")
        code, text = capture_stdout(diff.cmd_diff, prod, "no-such", "HEAD", out)
        self.assertEqual(code, report.EXIT_USAGE)
        self.assertIn(
            "diff 输入错误：读不到提交或不是合法树：no-such", text
        )
        self.assertEqual(out.read_bytes(), b"OLD-CONTENT")

        missing_out = self.tmp / "no-such-dir" / "diff.json"
        code, text = capture_stdout(
            diff.cmd_diff, prod, base, "HEAD", missing_out
        )
        self.assertEqual(code, report.EXIT_USAGE)
        self.assertIn("写不了结构化差异：", text)
        self.assertFalse(missing_out.exists())

        dir_out = self.tmp / "out-dir"
        dir_out.mkdir()
        code, text = capture_stdout(diff.cmd_diff, prod, base, "HEAD", dir_out)
        self.assertEqual(code, report.EXIT_USAGE)
        self.assertIn("写不了结构化差异：", text)
        self.assertTrue(dir_out.is_dir())
        self.assertEqual(list(self.tmp.glob(".tcd-*.tmp")), [])

        code, text = capture_stdout(diff.cmd_diff, prod, "", "HEAD", out)
        self.assertEqual(code, report.EXIT_USAGE)
        self.assertIn("diff 输入错误：--base 不能为空。", text)

        code, text = capture_stdout(
            diff.cmd_diff, prod, base, "HEAD", Path("")
        )
        self.assertEqual(code, report.EXIT_USAGE)
        self.assertIn("--out 不能为空", text)

        emoji = base_docs()
        emoji[loader.FILE_CASE]["common_preconditions"] = "前置 " + NON_BMP
        write_docs(prod, emoji)
        emoji_rev = commit_all(repo, "emoji")
        emoji_out = self.tmp / "emoji.json"
        code, text = capture_stdout(
            diff.cmd_diff, prod, base, emoji_rev, emoji_out
        )
        self.assertEqual(code, report.EXIT_OK)
        body = emoji_out.read_text(encoding="utf-8")
        self.assertIn("<U+1F600>", body)
        self.assertNotIn(NON_BMP, body)

        empty = git(
            repo, "hash-object", "-t", "tree", "--stdin", input_bytes=b""
        ).stdout.decode().strip()
        code, text = capture_stdout(diff.cmd_diff, prod, empty, None, out)
        self.assertEqual(code, report.EXIT_OK)
        self.assertIn("empty_tree=true", text)
        self.assertIn(f"base_rev={empty}", text)
        payload = json.loads(out.read_text(encoding="utf-8"))
        self.assertIs(payload["empty_tree"], True)
        self.assertEqual(payload["head_rev"], "工作区")


if __name__ == "__main__":
    unittest.main()
