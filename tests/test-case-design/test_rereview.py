#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.rereview（校验、S 计算、降级触发器、diff.json 与 brief 骨架）的测试。

    python tests/test-case-design/test_rereview.py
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
from tcd import diff, loader, report, rereview, review, vocab  # noqa: E402


def git(repo, *args, input_bytes=None):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        input=input_bytes,
        check=True,
        capture_output=True,
    )


def init_repo(repo: Path) -> None:
    repo.mkdir()
    git(repo, "init")
    git(repo, "config", "user.name", "tcd-test")
    git(repo, "config", "user.email", "tcd-test@example.com")


def write_docs(root: Path, files: dict) -> None:
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (root / name).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


def commit_all(repo: Path, message: str) -> str:
    git(repo, "add", ".")
    git(repo, "commit", "--allow-empty", "-m", message)
    return git(repo, "rev-parse", "HEAD").stdout.decode().strip()


def make_repo(tmp: Path, base_files: dict, head_files: dict, name: str = "repo"):
    repo = tmp / name
    init_repo(repo)
    write_docs(repo, base_files)
    base = commit_all(repo, "base")
    write_docs(repo, head_files)
    commit_all(repo, "head")
    return repo, base


def make_out(tmp: Path, name: str = "out") -> Path:
    out = tmp / name
    out.mkdir(parents=True, exist_ok=True)
    (out / vocab.RULES_TXT).write_text("--rules 占位\n", encoding="utf-8")
    (out / vocab.FINDINGS_MD).write_text("无\n", encoding="utf-8")
    (out / vocab.FIX_NOTES_MD).write_text("无\n", encoding="utf-8")
    return out


def make_basis(tmp: Path) -> Path:
    basis = tmp / "basis.md"
    basis.write_text("测试依据\n", encoding="utf-8")
    return basis


def simple_request(root, out, base, basis, **overrides):
    kwargs = dict(root=root, out_dir=out, base=base, basis=(basis,))
    kwargs.update(overrides)
    return rereview.PrepRereviewRequest(**kwargs)


def run_rereview(request):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = rereview.cmd_prep_rereview(request)
    return code, buf.getvalue()


def run_reconcile(out: Path, report_path: Path) -> int:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        return review.cmd_reconcile(
            out,
            brief=out / vocab.REREVIEW_BRIEF_MD,
            report_path=report_path,
        )


def brief_section(text: str, heading: str) -> list[str]:
    lines = text.splitlines()
    start = lines.index(heading) + 1
    result = []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        if line.strip():
            result.append(line.strip())
    return result


def stdout_reasons(text: str) -> list[str]:
    lines = text.splitlines()
    start = lines.index(vocab.REROUTE_REASONS_HEADING)
    return [line[2:] for line in lines[start + 1:] if line.startswith("- ")]


def tmp_leftovers(out: Path) -> list[str]:
    return [p.name for p in out.iterdir() if p.name.startswith(".tcd-")]


def docs_fixture(
    models=None,
    tcovs=None,
    cases=None,
    procedures=None,
    data_items=None,
    environment_items=None,
    user_decisions=None,
    model_decisions=None,
    coverage_map=None,
    common_preconditions="公共前置 A",
    model_trace=None,
):
    return {
        loader.FILE_MODEL: {
            "models": list(models or []),
            "model_trace": list(model_trace or []),
        },
        loader.FILE_CASE: {
            "coverage_items": list(tcovs or []),
            "cases": list(cases or []),
            "common_preconditions": common_preconditions,
            "coverage_map": list(coverage_map or []),
        },
        loader.FILE_PROC: {"procedures": list(procedures or [])},
        loader.FILE_DATA: {"data_items": list(data_items or [])},
        loader.FILE_ENV: {"environment_items": list(environment_items or [])},
        loader.FILE_DECISION: {
            "user_decisions": list(user_decisions or []),
            "model_decisions": list(model_decisions or []),
        },
    }


def base_files() -> dict:
    return docs_fixture(
        models=[
            {
                "id": "TM-1",
                "model_form": "状态转移",
                "goal": "旧模型目标",
                "states": ["S1", "S2"],
                "events": ["E1"],
                "transitions": [
                    {
                        "id": "T1",
                        "from": "S1",
                        "to": "S2",
                        "event": "E1",
                        "valid": True,
                    },
                    {
                        "id": "T2",
                        "from": "S2",
                        "to": "S1",
                        "event": "E1",
                        "valid": True,
                    },
                ],
            }
        ],
        tcovs=[
            {
                "id": "TCOV-1",
                "goal": "旧覆盖目标",
                "trace_refs": [
                    {"tm_ref": "TM-1", "element_ids": ["T1"]},
                ],
            }
        ],
        cases=[
            {
                "id": "TC-1",
                "goal": "旧用例目标一",
                "preconditions": "前置一",
                "input": "旧输入一",
                "expected": "旧预期一",
                "data_refs": ["DATA-1"],
                "env_refs": ["ENV-1"],
            },
            {
                "id": "TC-2",
                "goal": "旧用例目标二",
                "preconditions": "前置二",
                "input": "旧输入二",
                "expected": "旧预期二",
            },
        ],
        procedures=[
            {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-2"]},
        ],
        data_items=[
            {"id": "DATA-1", "item_name": "数据一", "reset_requirement": "旧重置"},
        ],
        environment_items=[
            {"id": "ENV-1", "item_name": "环境一"},
        ],
        user_decisions=[
            {"id": "DEC-1", "decision": "用户决策", "rationale": "旧理由"},
        ],
        model_decisions=[],
        coverage_map=[
            {"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-2"]},
        ],
        common_preconditions="公共前置 A",
        model_trace=[{"tm_refs": ["TM-1"], "note": "旧追踪"}],
    )


def scope_from(root: Path, base: str, findings_text: str) -> list[str]:
    diff_result = diff.compute(root, base, "HEAD")
    old_index = rereview._index_docs(diff.snapshot(root, base))
    new_index = rereview._index_docs(diff.snapshot(root, "HEAD"))
    finding_ids = rereview._ids_in_text(findings_text)
    return rereview._compute_scope(
        old_index, new_index, diff_result, finding_ids
    )


def imp_from(root: Path, base: str) -> set:
    diff_result = diff.compute(root, base, "HEAD")
    old_index = rereview._index_docs(diff.snapshot(root, base))
    new_index = rereview._index_docs(diff.snapshot(root, "HEAD"))
    return rereview._direct_impact(old_index, new_index, diff_result)


class RereviewTestBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)


class CriteriaCheckTests(RereviewTestBase):
    def _minimal_criteria(self, extra_lines=()):
        lines = [vocab.CRITERIA_TOTAL_HEADING, ""]
        lines.extend(extra_lines)
        for number in range(1, vocab.GROUP_COUNT + 1):
            lines.append(f"{vocab.CRITERIA_GROUP_PREFIX}{number}：第 {number} 组")
            lines.append("")
        lines.append(vocab.REREVIEW_CRITERIA_HEADING)
        lines.append("")
        return "\n".join(lines)

    def test_criteria_check(self):
        text = rereview.CRITERIA_PATH.read_text(encoding="utf-8")
        rereview._check_criteria(text)

        lines = text.splitlines()
        dropped = []
        skipping = False
        for line in lines:
            if line.strip().startswith(f"{vocab.CRITERIA_GROUP_PREFIX}3："):
                skipping = True
                continue
            if skipping and line.startswith("## "):
                skipping = False
            if not skipping:
                dropped.append(line)
        with self.assertRaises(loader.InputError) as ctx:
            rereview._check_criteria("\n".join(dropped))
        self.assertIn("判据文件不可用", str(ctx.exception))

        duplicated = text.replace(
            vocab.CRITERIA_TOTAL_HEADING,
            vocab.CRITERIA_TOTAL_HEADING + "\n\n" + vocab.CRITERIA_TOTAL_HEADING,
            1,
        )
        with self.assertRaises(loader.InputError) as ctx:
            rereview._check_criteria(duplicated)
        self.assertIn("判据文件不可用", str(ctx.exception))

        no_criteria_heading = "\n".join(
            line
            for line in lines
            if line.strip() != vocab.REREVIEW_CRITERIA_HEADING
        )
        with self.assertRaises(loader.InputError) as ctx:
            rereview._check_criteria(no_criteria_heading)
        self.assertIn("判据文件不可用", str(ctx.exception))

        rereview._check_criteria(
            self._minimal_criteria(["## 判据组 10：附加组"])
        )


class PrepRereviewValidationTests(RereviewTestBase):
    def test_input_validation_errors_exit_2(self):
        base = base_files()
        head = base_files()
        head[loader.FILE_CASE]["cases"][0]["goal"] = "新用例目标一"
        repo, base_sha = make_repo(self.tmp, base, head)
        basis = make_basis(self.tmp)

        out_dirs: list[Path] = []

        def fresh_out(name: str) -> Path:
            out = make_out(self.tmp, name)
            (out / vocab.REREVIEW_BRIEF_MD).write_bytes(
                "旧内容\n".encode("utf-8")
            )
            out_dirs.append(out)
            return out

        def request(out, **overrides):
            kwargs = dict(root=repo, out_dir=out, base=base_sha, basis=(basis,))
            kwargs.update(overrides)
            return rereview.PrepRereviewRequest(**kwargs)

        requests = []

        out = fresh_out("out-rules")
        (out / vocab.RULES_TXT).unlink()
        requests.append((request(out), "rules.txt"))

        requests.append((request(repo), None))
        nested = repo / "out"
        requests.append((request(nested), None))

        out = fresh_out("out-basis-empty")
        requests.append((request(out, basis=()), None))

        out = fresh_out("out-basis-dir")
        requests.append((request(out, basis=(self.tmp,)), None))

        out = fresh_out("out-basis-missing")
        requests.append((request(out, basis=(self.tmp / "no-basis.md",)), None))

        out = fresh_out("out-src-missing")
        requests.append((request(out, sources=(self.tmp / "no-src",)), None))

        out = fresh_out("out-summary-missing")
        requests.append(
            (request(out, user_summary=self.tmp / "no-summary.md"), None)
        )

        out = fresh_out("out-findings-missing")
        (out / vocab.FINDINGS_MD).unlink()
        requests.append((request(out), None))

        out = fresh_out("out-fixnotes-missing")
        (out / vocab.FIX_NOTES_MD).unlink()
        requests.append((request(out), None))

        out = fresh_out("out-findings-bad")
        (out / vocab.FINDINGS_MD).write_bytes(b"\xff\xfe\x00bad")
        requests.append((request(out), None))

        out = fresh_out("out-root-missing")
        requests.append((request(out, root=self.tmp / "no-root"), None))

        plain = self.tmp / "plain"
        write_docs(plain, base_files())
        out = fresh_out("out-not-git")
        requests.append((request(out, root=plain), None))

        out = fresh_out("out-base-missing")
        requests.append((request(out, base="no-such"), None))

        bad_base_repo = self.tmp / "bad-base-repo"
        init_repo(bad_base_repo)
        good = base_files()
        write_docs(bad_base_repo, good)
        (bad_base_repo / loader.FILE_MODEL).write_text(
            "{bad json", encoding="utf-8"
        )
        bad_base_sha = commit_all(bad_base_repo, "bad base")
        write_docs(bad_base_repo, good)
        commit_all(bad_base_repo, "fix head")
        out = fresh_out("out-bad-base")
        requests.append(
            (request(out, root=bad_base_repo, base=bad_base_sha), None)
        )

        bad_head_repo = self.tmp / "bad-head-repo"
        init_repo(bad_head_repo)
        write_docs(bad_head_repo, base_files())
        bad_head_base = commit_all(bad_head_repo, "base")
        (bad_head_repo / loader.FILE_CASE).write_text("[]", encoding="utf-8")
        commit_all(bad_head_repo, "head array")
        out = fresh_out("out-bad-head")
        requests.append(
            (request(out, root=bad_head_repo, base=bad_head_base), None)
        )

        blocker = self.tmp / "blocker"
        blocker.write_text("x", encoding="utf-8")
        derived_out = blocker / "out"
        requests.append((request(derived_out), None))

        for req, marker in requests:
            code, text = run_rereview(req)
            self.assertEqual(code, report.EXIT_USAGE, msg=text)
            self.assertIn("prep-rereview 输入错误：", text)
            if marker is not None:
                self.assertIn(marker, text)

        for out in out_dirs:
            self.assertFalse(
                (out / vocab.DIFF_JSON).exists(), msg=str(out)
            )
            self.assertEqual(
                (out / vocab.REREVIEW_BRIEF_MD).read_bytes(),
                "旧内容\n".encode("utf-8"),
                msg=str(out),
            )
        self.assertFalse((repo / vocab.DIFF_JSON).exists())
        self.assertFalse((repo / vocab.REREVIEW_BRIEF_MD).exists())
        self.assertFalse(nested.exists())
        self.assertFalse(derived_out.exists())


class ScopeTests(RereviewTestBase):
    def test_findings_ids_parsing(self):
        def files_with(ids):
            return docs_fixture(
                cases=[{"id": entry, "goal": f"目标{entry}"} for entry in ids]
            )

        ids = ["TC-1", "TC-2", "TC-3", "TC-5", "TC-50"]
        repo, base = make_repo(
            self.tmp, files_with(ids), files_with(ids), name="findings-repo"
        )
        self.assertEqual(
            scope_from(repo, base, "TC-1 至 TC-3；TC-5；另见 BAD-1"),
            ["TC-1", "TC-2", "TC-3", "TC-5"],
        )
        self.assertEqual(scope_from(repo, base, "TC-50"), ["TC-50"])

        reduced = ["TC-1", "TC-3", "TC-5", "TC-50"]
        repo2, base2 = make_repo(
            self.tmp,
            files_with(ids),
            files_with(reduced),
            name="findings-repo2",
        )
        self.assertEqual(
            scope_from(repo2, base2, "TC-1 至 TC-3"), ["TC-1", "TC-3"]
        )

    def test_scope_sources_changed_ids_and_deleted_filter(self):
        base = base_files()
        base[loader.FILE_PROC]["procedures"] = []
        head = base_files()
        head[loader.FILE_PROC]["procedures"] = []
        head[loader.FILE_CASE]["cases"] = [
            {
                "id": "TC-1",
                "goal": "新用例目标一",
                "preconditions": "前置一",
                "input": "旧输入一",
                "expected": "旧预期一",
                "data_refs": ["DATA-1"],
                "env_refs": ["ENV-1"],
            },
            {
                "id": "TC-3",
                "goal": "新用例三",
                "input": "输入三",
                "expected": "预期三",
            },
        ]
        head[loader.FILE_CASE]["coverage_map"] = [
            {"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-3"]},
        ]
        head[loader.FILE_DATA]["data_items"] = [
            {
                "id": "DATA-1",
                "item_name": "数据一",
                "reset_requirement": "新重置",
            },
        ]
        repo, base_sha = make_repo(self.tmp, base, head)
        scope = scope_from(repo, base_sha, "")
        self.assertEqual(scope, ["TC-1", "TC-3", "DATA-1"])
        self.assertNotIn("TC-2", scope)

        empty_repo, empty_base = make_repo(
            self.tmp, base_files(), base_files(), name="empty-repo"
        )
        out = make_out(self.tmp, "empty-out")
        (out / vocab.FINDINGS_MD).write_text("", encoding="utf-8")
        code, text = run_rereview(
            simple_request(
                empty_repo, out, empty_base, make_basis(self.tmp)
            )
        )
        self.assertEqual(code, report.EXIT_OK, msg=text)
        brief = (out / vocab.REREVIEW_BRIEF_MD).read_text(encoding="utf-8")
        self.assertEqual(
            brief_section(brief, vocab.BRIEF_KEYS_HEADING),
            [vocab.EMPTY_LIST_MARK],
        )

    def test_imp_data_env(self):
        def data_fixture(changed: bool):
            return docs_fixture(
                cases=[
                    {"id": "TC-1", "goal": "一", "data_refs": ["DATA-1"]},
                    {"id": "TC-2", "goal": "二"},
                    {"id": "TC-3", "goal": "三"},
                    {"id": "TC-4", "goal": "四"},
                ],
                procedures=[
                    {
                        "id": "TP-1",
                        "data_refs": ["DATA-1"],
                        "ordered_tc_refs": ["TC-2", "TC-3"],
                    },
                    {
                        "id": "TP-2",
                        "data_refs": ["DATA-1"],
                        "ordered_tc_refs": ["TC-4"],
                    },
                ],
                data_items=[
                    {
                        "id": "DATA-1",
                        "item_name": "数据一",
                        "reset_requirement": "新重置" if changed else "旧重置",
                    }
                ],
            )

        repo, base = make_repo(
            self.tmp, data_fixture(False), data_fixture(True), name="data-repo"
        )
        self.assertEqual(
            imp_from(repo, base), {"TC-1", "TC-2", "TC-3", "TC-4"}
        )

        def env_fixture(changed: bool):
            return docs_fixture(
                cases=[
                    {"id": "TC-1", "goal": "一", "env_refs": ["ENV-1"]},
                    {"id": "TC-2", "goal": "二"},
                    {"id": "TC-3", "goal": "三"},
                    {"id": "TC-4", "goal": "四"},
                ],
                procedures=[
                    {
                        "id": "TP-1",
                        "env_refs": ["ENV-1"],
                        "ordered_tc_refs": ["TC-2", "TC-3"],
                    },
                    {
                        "id": "TP-2",
                        "env_refs": ["ENV-1"],
                        "ordered_tc_refs": ["TC-4"],
                    },
                ],
                environment_items=[
                    {
                        "id": "ENV-1",
                        "item_name": "新环境" if changed else "旧环境",
                    }
                ],
            )

        repo2, base2 = make_repo(
            self.tmp, env_fixture(False), env_fixture(True), name="env-repo"
        )
        self.assertEqual(
            imp_from(repo2, base2), {"TC-1", "TC-2", "TC-3", "TC-4"}
        )

    def test_imp_tc_runtime_and_no_transitive(self):
        base_cases = [
            {"id": "TC-1", "goal": "一", "input": "旧输入一", "expected": "预期一"},
            {"id": "TC-2", "goal": "二", "pre_tc_refs": ["TC-1"]},
            {"id": "TC-3", "goal": "三", "pre_tc_refs": ["TC-2"]},
            {"id": "TC-4", "goal": "四"},
            {"id": "TC-5", "goal": "五"},
            {"id": "TC-6", "goal": "六"},
            {"id": "TC-7", "goal": "七", "pre_tc_refs": ["TC-4"]},
            {"id": "TC-8", "goal": "八"},
        ]
        head_cases = [
            dict(case, input="新输入一") if case["id"] == "TC-1" else dict(case)
            for case in base_cases
        ]
        base_procs = [
            {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-6"]},
            {"id": "TP-2", "ordered_tc_refs": ["TC-4", "TC-8"]},
        ]
        head_procs = [
            {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-4", "TC-5"]},
            {"id": "TP-2", "ordered_tc_refs": ["TC-4", "TC-8"]},
        ]
        base = docs_fixture(cases=base_cases, procedures=base_procs)
        head = docs_fixture(cases=head_cases, procedures=head_procs)
        repo, base_sha = make_repo(self.tmp, base, head, name="runtime-repo")
        scope = scope_from(repo, base_sha, "")
        self.assertEqual(
            scope,
            ["TC-1", "TC-2", "TC-3", "TC-4", "TC-5", "TC-6", "TP-1"],
        )
        self.assertNotIn("TC-7", scope)
        self.assertNotIn("TC-8", scope)

        light_base = docs_fixture(
            cases=[
                {"id": "TC-1", "goal": "一", "expected": "旧预期"},
                {"id": "TC-2", "goal": "二", "pre_tc_refs": ["TC-1"]},
            ],
            procedures=[
                {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-3"]},
            ],
        )
        light_head = docs_fixture(
            cases=[
                {"id": "TC-1", "goal": "一", "expected": "新预期"},
                {"id": "TC-2", "goal": "二", "pre_tc_refs": ["TC-1"]},
            ],
            procedures=[
                {"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-3"]},
            ],
        )
        repo2, base2 = make_repo(
            self.tmp, light_base, light_head, name="runtime-light"
        )
        self.assertEqual(scope_from(repo2, base2, ""), ["TC-1"])

        base_cases3 = base_cases + [
            {"id": "TC-9", "goal": "九", "pre_tc_refs": ["TC-1"]},
        ]
        base3 = docs_fixture(cases=base_cases3, procedures=base_procs)
        repo3, base3_sha = make_repo(
            self.tmp, base3, head, name="runtime-deleted"
        )
        scope3 = scope_from(repo3, base3_sha, "")
        self.assertNotIn("TC-9", scope3)
        self.assertEqual(
            scope3,
            ["TC-1", "TC-2", "TC-3", "TC-4", "TC-5", "TC-6", "TP-1"],
        )

    def test_imp_tcov_tm_tp_dec(self):
        base = docs_fixture(
            tcovs=[{"id": "TCOV-1", "goal": "旧覆盖目标"}],
            cases=[{"id": "TC-1", "goal": "一"}, {"id": "TC-2", "goal": "二"}],
            coverage_map=[{"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-2"]}],
        )
        head = docs_fixture(
            tcovs=[{"id": "TCOV-1", "goal": "新覆盖目标"}],
            cases=[{"id": "TC-1", "goal": "一"}, {"id": "TC-2", "goal": "二"}],
            coverage_map=[{"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-2"]}],
        )
        repo, base_sha = make_repo(self.tmp, base, head, name="tcov-repo")
        self.assertEqual(
            scope_from(repo, base_sha, ""), ["TCOV-1", "TC-1", "TC-2"]
        )

        base = docs_fixture(
            models=[{"id": "TM-1", "model_form": "状态转移", "goal": "旧目标"}],
            tcovs=[
                {
                    "id": "TCOV-9",
                    "goal": "覆盖",
                    "trace_refs": [{"tm_ref": "TM-1", "element_ids": ["T1"]}],
                }
            ],
            cases=[{"id": "TC-3", "goal": "三"}],
            coverage_map=[{"tcov": "TCOV-9", "tc_refs": ["TC-3"]}],
        )
        head = docs_fixture(
            models=[{"id": "TM-1", "model_form": "状态转移", "goal": "新目标"}],
            tcovs=[
                {
                    "id": "TCOV-9",
                    "goal": "覆盖",
                    "trace_refs": [{"tm_ref": "TM-1", "element_ids": ["T1"]}],
                }
            ],
            cases=[{"id": "TC-3", "goal": "三"}],
            coverage_map=[{"tcov": "TCOV-9", "tc_refs": ["TC-3"]}],
        )
        repo, base_sha = make_repo(self.tmp, base, head, name="tm-repo")
        self.assertEqual(scope_from(repo, base_sha, ""), ["TM-1", "TC-3"])

        base = docs_fixture(
            cases=[{"id": "TC-4", "goal": "四"}, {"id": "TC-5", "goal": "五"}],
            procedures=[
                {"id": "TP-1", "startup": "旧启动", "ordered_tc_refs": ["TC-5"]}
            ],
        )
        head = docs_fixture(
            cases=[{"id": "TC-4", "goal": "四"}, {"id": "TC-5", "goal": "五"}],
            procedures=[
                {"id": "TP-1", "startup": "新启动", "ordered_tc_refs": ["TC-4"]}
            ],
        )
        repo, base_sha = make_repo(self.tmp, base, head, name="tp-repo")
        self.assertEqual(
            scope_from(repo, base_sha, ""), ["TC-4", "TC-5", "TP-1"]
        )

        base = docs_fixture(
            cases=[{"id": "TC-6", "goal": "六"}, {"id": "TC-7", "goal": "七"}],
            user_decisions=[
                {"id": "DEC-1", "decision": "决定一", "rationale": "旧理由"}
            ],
        )
        head = docs_fixture(
            cases=[{"id": "TC-6", "goal": "六"}, {"id": "TC-7", "goal": "七"}],
            user_decisions=[
                {
                    "id": "DEC-1",
                    "decision": "决定一",
                    "rationale": "见 TC-6 至 TC-7",
                }
            ],
        )
        repo, base_sha = make_repo(self.tmp, base, head, name="dec-repo")
        self.assertEqual(
            scope_from(repo, base_sha, ""), ["TC-6", "TC-7", "DEC-1"]
        )

    def test_one_hop_tp_tc_dec(self):
        files = docs_fixture(
            cases=[{"id": "TC-1", "goal": "一"}, {"id": "TC-2", "goal": "二"}],
            procedures=[{"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-2"]}],
        )
        repo, base = make_repo(self.tmp, files, files, name="hop-tp")
        self.assertEqual(
            scope_from(repo, base, "TP-1"), ["TC-1", "TC-2", "TP-1"]
        )

        files = docs_fixture(
            cases=[
                {"id": "TC-2", "goal": "二"},
                {"id": "TC-3", "goal": "三"},
                {"id": "TC-4", "goal": "四"},
                {"id": "TC-5", "goal": "五"},
            ],
            procedures=[
                {"id": "TP-1", "ordered_tc_refs": ["TC-2", "TC-3", "TC-4"]},
                {"id": "TP-2", "ordered_tc_refs": ["TC-5", "TC-3"]},
                {"id": "TP-3", "ordered_tc_refs": ["TC-3"]},
            ],
        )
        repo, base = make_repo(self.tmp, files, files, name="hop-tc")
        self.assertEqual(
            scope_from(repo, base, "TC-3"),
            ["TC-2", "TC-3", "TC-4", "TC-5"],
        )

        files = docs_fixture(
            cases=[
                {"id": "TC-1", "goal": "一"},
                {"id": "TC-2", "goal": "二"},
                {"id": "TC-3", "goal": "三"},
            ],
            procedures=[{"id": "TP-1", "ordered_tc_refs": ["TC-1", "TC-2"]}],
        )
        repo, base = make_repo(self.tmp, files, files, name="hop-tc-absent")
        self.assertEqual(scope_from(repo, base, "TC-3"), ["TC-3"])

        decs = [
            {
                "id": "DEC-1",
                "decision": "订正 DEC-2：改口径",
                "rationale": "参见 DEC-4",
            },
            {"id": "DEC-2", "decision": "原决定二", "rationale": "理由二"},
            {"id": "DEC-3", "decision": "撤销 DEC-1：作废", "rationale": "理由三"},
            {"id": "DEC-4", "decision": "决定四", "rationale": "参见 DEC-5"},
            {"id": "DEC-5", "decision": "决定五", "rationale": "理由五"},
            {"id": "DEC-9", "decision": "决定九", "rationale": "理由九"},
        ]
        files = docs_fixture(user_decisions=decs)
        repo, base = make_repo(self.tmp, files, files, name="hop-dec")
        scope = scope_from(repo, base, "DEC-1")
        self.assertEqual(scope, ["DEC-1", "DEC-2", "DEC-3", "DEC-4"])
        self.assertNotIn("DEC-5", scope)
        self.assertNotIn("DEC-9", scope)


class TriggerTests(RereviewTestBase):
    def test_trigger_preconditions_and_model_form(self):
        basis = make_basis(self.tmp)

        base = base_files()
        head = base_files()
        head[loader.FILE_CASE]["common_preconditions"] = "公共前置 B"
        repo, base_sha = make_repo(self.tmp, base, head, name="precond")
        out = make_out(self.tmp, "out-precond")
        code, text = run_rereview(simple_request(repo, out, base_sha, basis))
        self.assertEqual(code, report.EXIT_REROUTE, msg=text)
        lines = text.splitlines()
        self.assertEqual(lines[0], vocab.REROUTE_TO_FULL_LINE)
        self.assertEqual(lines[1], vocab.REROUTE_REASONS_HEADING)
        self.assertEqual(
            stdout_reasons(text), [vocab.REROUTE_PRECOND_REASON]
        )
        self.assertFalse((out / vocab.REREVIEW_BRIEF_MD).exists())
        self.assertTrue((out / vocab.DIFF_JSON).exists())

        def model_files(forms):
            return docs_fixture(
                models=[
                    {"id": tm_id, "model_form": form, "goal": f"目标{tm_id}"}
                    for tm_id, form in forms
                ]
            )

        repo, base_sha = make_repo(
            self.tmp,
            model_files([("TM-1", "状态转移")]),
            model_files([("TM-1", "判定表")]),
            name="form",
        )
        out = make_out(self.tmp, "out-form")
        code, text = run_rereview(simple_request(repo, out, base_sha, basis))
        self.assertEqual(code, report.EXIT_REROUTE, msg=text)
        self.assertEqual(
            stdout_reasons(text),
            ["模型形态发生变化：TM-1（状态转移 → 判定表）"],
        )

        repo, base_sha = make_repo(
            self.tmp,
            model_files([("TM-1", "状态转移")]),
            model_files([("TM-1", "状态转移"), ("TM-2", "组合")]),
            name="added-tm",
        )
        out = make_out(self.tmp, "out-added-tm")
        code, text = run_rereview(simple_request(repo, out, base_sha, basis))
        self.assertEqual(code, report.EXIT_REROUTE, msg=text)
        self.assertEqual(
            stdout_reasons(text),
            ["模型形态发生变化：TM-2（新增，model_form=组合）"],
        )

        repo, base_sha = make_repo(
            self.tmp,
            model_files([("TM-1", "状态转移"), ("TM-3", "边界值")]),
            model_files([("TM-1", "状态转移")]),
            name="deleted-tm",
        )
        out = make_out(self.tmp, "out-deleted-tm")
        code, text = run_rereview(simple_request(repo, out, base_sha, basis))
        self.assertEqual(code, report.EXIT_REROUTE, msg=text)
        self.assertEqual(
            stdout_reasons(text),
            ["模型形态发生变化：TM-3（删除，原 model_form=边界值）"],
        )

        repo, base_sha = make_repo(
            self.tmp,
            docs_fixture(
                models=[
                    {"id": "TM-1", "model_form": "状态转移", "goal": "目标一"},
                    {"id": "TM-4", "model_form": "状态转移", "goal": "旧目标"},
                ]
            ),
            docs_fixture(
                models=[
                    {"id": "TM-1", "model_form": "状态转移", "goal": "目标一"},
                    {"id": "TM-4", "model_form": "状态转移", "goal": "新目标"},
                ]
            ),
            name="goal-only",
        )
        out = make_out(self.tmp, "out-goal-only")
        code, text = run_rereview(simple_request(repo, out, base_sha, basis))
        self.assertEqual(code, report.EXIT_OK, msg=text)
        self.assertNotIn(vocab.REROUTE_TO_FULL_LINE, text)

        base = docs_fixture(
            models=[
                {"id": "TM-1", "model_form": "状态转移", "goal": "一"},
                {"id": "TM-3", "model_form": "边界值", "goal": "三"},
            ],
            cases=[
                {"id": "TC-1", "goal": "一"},
                {"id": "TC-2", "goal": "二"},
                {"id": "TC-3", "goal": "三"},
            ],
            common_preconditions="旧前置",
        )
        head = docs_fixture(
            models=[
                {"id": "TM-1", "model_form": "组合", "goal": "一"},
                {"id": "TM-3", "model_form": "判定表", "goal": "三"},
            ],
            cases=[
                {"id": "TC-1", "goal": "一"},
                {"id": "TC-2", "goal": "二"},
                {"id": "TC-3", "goal": "三"},
            ],
            common_preconditions="新前置",
        )
        repo, base_sha = make_repo(self.tmp, base, head, name="combined")
        out = make_out(self.tmp, "out-combined")
        (out / vocab.FINDINGS_MD).write_text(
            "TC-1\nTC-2\nTC-3\n", encoding="utf-8"
        )
        code, text = run_rereview(simple_request(repo, out, base_sha, basis))
        self.assertEqual(code, report.EXIT_REROUTE, msg=text)
        self.assertEqual(
            stdout_reasons(text),
            [
                vocab.REROUTE_PRECOND_REASON,
                "模型形态发生变化：TM-1（状态转移 → 组合）",
                "模型形态发生变化：TM-3（边界值 → 判定表）",
                "波及 TC 条数 3 超过降级阈值 1（min(20, ceil(0.25 × 当前 TC 总数 3))）",
            ],
        )

    def test_trigger_threshold_boundaries(self):
        basis = make_basis(self.tmp)

        def tc_files(count: int) -> dict:
            cases = [
                {
                    "id": f"TC-{n}",
                    "goal": f"目标{n}",
                    "input": f"输入{n}",
                    "expected": f"预期{n}",
                }
                for n in range(1, count + 1)
            ]
            return docs_fixture(cases=cases)

        def ids(count: int) -> str:
            return "\n".join(f"TC-{n}" for n in range(1, count + 1)) + "\n"

        repo, base = make_repo(
            self.tmp, tc_files(8), tc_files(8), name="threshold-n8"
        )
        out = make_out(self.tmp, "out-n8")
        (out / vocab.FINDINGS_MD).write_text(ids(2), encoding="utf-8")
        code, text = run_rereview(simple_request(repo, out, base, basis))
        self.assertEqual(code, report.EXIT_OK, msg=text)
        brief = (out / vocab.REREVIEW_BRIEF_MD).read_text(encoding="utf-8")
        self.assertEqual(
            brief_section(brief, vocab.BRIEF_KEYS_HEADING),
            ["TC-1", "TC-2"],
        )

        (out / vocab.FINDINGS_MD).write_text(ids(3), encoding="utf-8")
        code, text = run_rereview(simple_request(repo, out, base, basis))
        self.assertEqual(code, report.EXIT_REROUTE, msg=text)
        self.assertEqual(
            stdout_reasons(text),
            [
                "波及 TC 条数 3 超过降级阈值 2"
                "（min(20, ceil(0.25 × 当前 TC 总数 8))）"
            ],
        )

        repo100, base100 = make_repo(
            self.tmp, tc_files(100), tc_files(100), name="threshold-n100"
        )
        out100 = make_out(self.tmp, "out-n100")
        (out100 / vocab.FINDINGS_MD).write_text(ids(20), encoding="utf-8")
        code, text = run_rereview(
            simple_request(repo100, out100, base100, basis)
        )
        self.assertEqual(code, report.EXIT_OK, msg=text)

        (out100 / vocab.FINDINGS_MD).write_text(ids(21), encoding="utf-8")
        code, text = run_rereview(
            simple_request(repo100, out100, base100, basis)
        )
        self.assertEqual(code, report.EXIT_REROUTE, msg=text)
        self.assertEqual(
            stdout_reasons(text),
            [
                "波及 TC 条数 21 超过降级阈值 20"
                "（min(20, ceil(0.25 × 当前 TC 总数 100))）"
            ],
        )

    def test_reroute_output_and_brief_preserved(self):
        base = base_files()
        head = base_files()
        head[loader.FILE_CASE]["common_preconditions"] = "公共前置 B"
        repo, base_sha = make_repo(self.tmp, base, head, name="reroute")
        out = make_out(self.tmp, "out-reroute")
        old_brief_bytes = "旧 brief 正文\n".encode("utf-8")
        (out / vocab.REREVIEW_BRIEF_MD).write_bytes(old_brief_bytes)
        basis = make_basis(self.tmp)
        code, text = run_rereview(simple_request(repo, out, base_sha, basis))
        self.assertEqual(code, report.EXIT_REROUTE, msg=text)
        self.assertEqual(
            (out / vocab.REREVIEW_BRIEF_MD).read_bytes(), old_brief_bytes
        )
        payload = json.loads(
            (out / vocab.DIFF_JSON).read_text(encoding="utf-8")
        )
        self.assertEqual(payload, diff.compute(repo, base_sha, "HEAD"))
        lines = text.splitlines()
        self.assertEqual(lines[0], vocab.REROUTE_TO_FULL_LINE)
        self.assertEqual(lines[1], vocab.REROUTE_REASONS_HEADING)
        self.assertEqual(lines[2:], ["- " + vocab.REROUTE_PRECOND_REASON])
        self.assertNotIn("已生成复审材料", text)

    def test_success_writes_diff_and_brief_and_reconcile(self):
        base = base_files()
        base[loader.FILE_PROC]["procedures"] = []
        head = base_files()
        head[loader.FILE_PROC]["procedures"] = []
        head[loader.FILE_CASE]["cases"][0]["goal"] = "新用例目标一"
        repo, base_sha = make_repo(self.tmp, base, head, name="success")
        out = make_out(self.tmp, "out-success")
        basis = make_basis(self.tmp)
        code, text = run_rereview(simple_request(repo, out, base_sha, basis))
        self.assertEqual(code, report.EXIT_OK, msg=text)
        self.assertIn(
            "已生成复审材料：diff.json、rereview-brief.md"
            f"（S 共 1 键；目录：{out.resolve()}）",
            text,
        )
        payload = json.loads(
            (out / vocab.DIFF_JSON).read_text(encoding="utf-8")
        )
        self.assertEqual(payload, diff.compute(repo, base_sha, "HEAD"))
        self.assertEqual(payload["head_rev"], "HEAD")

        brief_bytes = (out / vocab.REREVIEW_BRIEF_MD).read_bytes()
        self.assertFalse(brief_bytes.startswith(b"\xef\xbb\xbf"))
        self.assertTrue(brief_bytes.endswith(b"\n"))
        self.assertFalse(brief_bytes.endswith(b"\n\n"))
        self.assertNotIn(b"\r\n", brief_bytes)
        brief = brief_bytes.decode("utf-8")
        self.assertIn(vocab.REREVIEW_TITLE, brief)
        headings = [
            vocab.REREVIEW_TITLE,
            vocab.REREVIEW_CRITERIA_SECTION,
            vocab.REREVIEW_PATHS_SECTION,
            vocab.BRIEF_KEYS_HEADING,
            vocab.REREVIEW_DIFF_SECTION,
            vocab.REREVIEW_CONTEXT_SECTION,
            vocab.REREVIEW_SCOPE_SECTION,
        ]
        positions = [brief.index(heading) for heading in headings]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(
            brief_section(brief, vocab.BRIEF_KEYS_HEADING), ["TC-1"]
        )

        report_path = out / vocab.REPORT_REREVIEW_MD
        report_path.write_text(
            "判据核对通过\n\n" + vocab.CHECKED_HEADING + "\nTC-1\n",
            encoding="utf-8",
        )
        self.assertEqual(run_reconcile(out, report_path), 0)

        report_path.write_text(
            "判据核对通过\n\n" + vocab.CHECKED_HEADING + "\n",
            encoding="utf-8",
        )
        self.assertEqual(run_reconcile(out, report_path), 1)

        report_path.write_text(
            "判据核对通过\n\n" + vocab.CHECKED_HEADING + "\nTC-1\nTC-2\n",
            encoding="utf-8",
        )
        self.assertEqual(run_reconcile(out, report_path), 1)

        empty_repo, empty_base = make_repo(
            self.tmp, base_files(), base_files(), name="success-empty"
        )
        empty_out = make_out(self.tmp, "out-empty")
        (empty_out / vocab.FINDINGS_MD).write_text("", encoding="utf-8")
        code, text = run_rereview(
            simple_request(empty_repo, empty_out, empty_base, basis)
        )
        self.assertEqual(code, report.EXIT_OK, msg=text)
        empty_brief = (empty_out / vocab.REREVIEW_BRIEF_MD).read_text(
            encoding="utf-8"
        )
        self.assertEqual(
            brief_section(empty_brief, vocab.BRIEF_KEYS_HEADING),
            [vocab.EMPTY_LIST_MARK],
        )
        empty_report = empty_out / vocab.REPORT_REREVIEW_MD
        empty_report.write_text(
            "判据核对通过\n\n" + vocab.CHECKED_HEADING + "\n",
            encoding="utf-8",
        )
        self.assertEqual(run_reconcile(empty_out, empty_report), 0)

    def test_write_failure_exit_2(self):
        base = base_files()
        base[loader.FILE_PROC]["procedures"] = []
        head = base_files()
        head[loader.FILE_PROC]["procedures"] = []
        head[loader.FILE_CASE]["cases"][0]["goal"] = "新用例目标一"
        repo, base_sha = make_repo(self.tmp, base, head, name="write-fail")
        basis = make_basis(self.tmp)

        out = make_out(self.tmp, "out-brief-dir")
        (out / vocab.REREVIEW_BRIEF_MD).mkdir()
        code, text = run_rereview(simple_request(repo, out, base_sha, basis))
        self.assertEqual(code, report.EXIT_USAGE, msg=text)
        self.assertIn("写不了复审材料：", text)
        self.assertTrue((out / vocab.DIFF_JSON).is_file())
        self.assertEqual(tmp_leftovers(out), [])

        out = make_out(self.tmp, "out-diff-dir")
        (out / vocab.DIFF_JSON).mkdir()
        code, text = run_rereview(simple_request(repo, out, base_sha, basis))
        self.assertEqual(code, report.EXIT_USAGE, msg=text)
        self.assertIn("写不了复审材料：", text)
        self.assertFalse((out / vocab.REREVIEW_BRIEF_MD).exists())
        self.assertEqual(tmp_leftovers(out), [])


class BriefStaticSectionsTests(RereviewTestBase):
    def _success_repo(self, name: str):
        base = base_files()
        base[loader.FILE_PROC]["procedures"] = []
        head = base_files()
        head[loader.FILE_PROC]["procedures"] = []
        head[loader.FILE_CASE]["cases"][0]["goal"] = "新用例目标一"
        return make_repo(self.tmp, base, head, name=name)

    def test_brief_criteria_and_paths_sections(self):
        repo, base_sha = self._success_repo("brief-static")
        basis = make_basis(self.tmp)
        out = make_out(self.tmp, "out-brief-static")
        code, text = run_rereview(simple_request(repo, out, base_sha, basis))
        self.assertEqual(code, report.EXIT_OK, msg=text)
        brief = (out / vocab.REREVIEW_BRIEF_MD).read_text(encoding="utf-8")

        criteria = "\n".join(
            brief_section(brief, vocab.REREVIEW_CRITERIA_SECTION)
        )
        report_path = str((out / vocab.REPORT_REREVIEW_MD).resolve())
        for token in (
            str(rereview.CRITERIA_PATH.resolve()),
            "## 总则",
            "## 判据组 1",
            "## 判据组 8",
            "## 复审判据与报告格式",
            "## 整体审查判据",
            "## 上轮不符合项复核",
            "## 新引入问题与波及核对不符合项",
            "## 范围外观察",
            "## 已核对条目",
            "R.1-口径",
            "不派子代理",
            "不执行被测程序",
            "唯一允许写",
            report_path,
        ):
            self.assertIn(token, criteria, msg=token)

        paths = brief_section(brief, vocab.REREVIEW_PATHS_SECTION)
        paths_text = "\n".join(paths)
        json_positions = []
        for name in loader.SIX_FILES:
            expected = str((repo / name).resolve())
            self.assertIn(expected, paths_text, msg=name)
            json_positions.append(paths_text.index(expected))
        self.assertEqual(json_positions, sorted(json_positions))
        for expected in (
            str(rereview.CRITERIA_PATH.resolve()),
            str((out / vocab.FINDINGS_MD).resolve()),
            str((out / vocab.FIX_NOTES_MD).resolve()),
            str((out / vocab.DIFF_JSON).resolve()),
            str((out / vocab.RULES_TXT).resolve()),
            str(basis.resolve()),
            str((out / vocab.REPORT_REREVIEW_MD).resolve()),
        ):
            self.assertIn(expected, paths_text)
        self.assertIn(
            "未提供源码路径，对照测试依据审，不因未查源码报不符合",
            paths_text,
        )
        self.assertIn("未提供用户输入摘要", paths_text)
        report_lines = [
            line for line in paths if vocab.REPORT_REREVIEW_MD in line
        ]
        self.assertEqual(len(report_lines), 1)
        self.assertIn("唯一可写文件", report_lines[0])

        src_dir = self.tmp / "src"
        src_dir.mkdir()
        summary_file = self.tmp / "summary.md"
        summary_file.write_text("用户输入摘要\n", encoding="utf-8")
        out2 = make_out(self.tmp, "out-brief-static-provided")
        code, text = run_rereview(
            simple_request(
                repo,
                out2,
                base_sha,
                basis,
                sources=(src_dir,),
                user_summary=summary_file,
            )
        )
        self.assertEqual(code, report.EXIT_OK, msg=text)
        brief2 = (out2 / vocab.REREVIEW_BRIEF_MD).read_text(encoding="utf-8")
        criteria2 = "\n".join(
            brief_section(brief2, vocab.REREVIEW_CRITERIA_SECTION)
        )
        paths2 = "\n".join(brief_section(brief2, vocab.REREVIEW_PATHS_SECTION))
        for section in (criteria2, paths2):
            self.assertNotIn("未提供源码路径", section)
            self.assertNotIn("未提供用户输入摘要", section)
        self.assertIn(str(src_dir.resolve()), paths2)
        self.assertIn(str(summary_file.resolve()), paths2)

    def test_diff_section_tables_and_escape(self):
        base = base_files()
        head = base_files()
        base[loader.FILE_CASE]["cases"] = [
            {
                "id": "TC-1",
                "goal": "目标一",
                "input": "旧输入一",
                "expected": "旧预期一",
            },
            {
                "id": "TC-2",
                "goal": "目标二",
                "input": "输入二",
                "expected": "预期二",
            },
            {"id": "TC-8", "goal": "旧八"},
        ]
        head[loader.FILE_CASE]["cases"] = [
            {
                "id": "TC-1",
                "goal": "目标一",
                "input": "新输入一",
                "expected": "新预期一",
            },
            {
                "id": "TC-2",
                "goal": "目标二",
                "input": "输入二",
                "expected": "预期二",
            },
            {"id": "TC-9", "goal": "九", "input": "a|b"},
        ]
        base[loader.FILE_CASE]["coverage_map"] = [
            {"tcov": "TCOV-2", "tc_refs": ["TC-2"]},
        ]
        head[loader.FILE_CASE]["coverage_map"] = [
            {"tcov": "TCOV-1", "tc_refs": ["TC-1", "TC-2"]},
        ]
        base[loader.FILE_CASE]["common_preconditions"] = "公共前置 A"
        head[loader.FILE_CASE]["common_preconditions"] = "公共前置 B"
        base[loader.FILE_MODEL]["model_trace"] = [
            {"tm_refs": ["TM-1"], "note": "旧追踪"}
        ]
        head[loader.FILE_MODEL]["model_trace"] = [
            {"tm_refs": ["TM-1"], "note": "新追踪"}
        ]
        repo, base_sha = make_repo(self.tmp, base, head, name="diff-tables")
        out = make_out(self.tmp, "out-diff-tables")
        basis = make_basis(self.tmp)
        material = rereview._build_material(
            simple_request(repo, out, base_sha, basis)
        )
        brief = rereview._render_brief(material)
        section = brief_section(brief, vocab.REREVIEW_DIFF_SECTION)
        section_text = "\n".join(section)

        self.assertIn("| 条目 | 变更 | 字段 | 旧值 | 新值 |", section_text)
        self.assertIn("| tcov | 旧 tc_refs | 新 tc_refs | 并集 |", section_text)

        for row in [line for line in section if line.startswith("|")]:
            self.assertNotIn("a|b", row)
        idx_fields = section.index("### 条目字段变化")
        idx_cov = section.index("### coverage_map 变化")
        idx_top = section.index("### 顶层字段变化")
        table_rows = [
            line
            for line in section[idx_fields:idx_cov]
            if line.startswith("|")
        ]

        added_rows = [line for line in table_rows if "TC-9" in line]
        self.assertTrue(added_rows)
        self.assertTrue(all("新增" in line for line in added_rows))
        self.assertTrue(any(r"a\|b" in line for line in added_rows))

        deleted_rows = [line for line in table_rows if "TC-8" in line]
        self.assertTrue(deleted_rows)
        self.assertTrue(all("删除" in line for line in deleted_rows))
        self.assertTrue(any("（无）" in line for line in deleted_rows))

        changed_rows = [line for line in table_rows if "TC-1" in line]
        self.assertTrue(changed_rows)
        self.assertTrue(all("修改" in line for line in changed_rows))
        expected_index = next(
            i for i, line in enumerate(changed_rows) if "| expected |" in line
        )
        input_index = next(
            i for i, line in enumerate(changed_rows) if "| input |" in line
        )
        self.assertLess(expected_index, input_index)
        self.assertTrue(any('"新输入一"' in line for line in changed_rows))
        self.assertTrue(any('"旧输入一"' in line for line in changed_rows))
        self.assertTrue(any('"新预期一"' in line for line in changed_rows))

        coverage_rows = [
            line
            for line in section[idx_cov:idx_top]
            if line.startswith("| TCOV-")
        ]
        self.assertEqual(len(coverage_rows), 2)
        row1 = next(line for line in coverage_rows if "TCOV-1" in line)
        self.assertIn("（无）", row1)
        self.assertIn("TC-1、TC-2", row1)
        row2 = next(line for line in coverage_rows if "TCOV-2" in line)
        self.assertIn("（无）", row2)
        self.assertIn("TC-2", row2)

        self.assertIn("common_preconditions：有变化", section_text)
        self.assertIn("公共前置 A", section_text)
        self.assertIn("公共前置 B", section_text)
        self.assertIn("model_trace：有变化", section_text)
        self.assertIn("TM-1", section_text)

        same_repo, same_base = make_repo(
            self.tmp, base_files(), base_files(), name="diff-nochange"
        )
        out2 = make_out(self.tmp, "out-diff-nochange")
        material2 = rereview._build_material(
            simple_request(same_repo, out2, same_base, basis)
        )
        brief2 = rereview._render_brief(material2)
        section2 = brief_section(brief2, vocab.REREVIEW_DIFF_SECTION)
        section2_text = "\n".join(section2)
        self.assertIn("common_preconditions：无变化", section2_text)
        self.assertIn("model_trace：无变化", section2_text)
        idx_fields = section2.index("### 条目字段变化")
        idx_cov = section2.index("### coverage_map 变化")
        idx_top = section2.index("### 顶层字段变化")
        self.assertEqual(section2[idx_fields + 1:idx_cov], ["（无）"])
        self.assertEqual(section2[idx_cov + 1:idx_top], ["（无）"])


if __name__ == "__main__":
    unittest.main()
