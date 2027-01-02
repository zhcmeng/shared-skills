#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.directory（B59）的测试。

    python tests/test-case-design/test_checks_directory.py
"""

import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from tcd import loader, report, vocab  # noqa: E402
from tcd.checks import directory  # noqa: E402

B59 = vocab.RULE_DIR_EXTRA


class DirectoryExtraTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def run_check(self):
        rep = report.Report()
        directory.run(self.root, rep)
        return rep

    def test_seven_files_and_git_pass(self):
        for name in loader.SIX_FILES:
            (self.root / name).write_text("{}", encoding="utf-8")
        (self.root / "numbering.json").write_text("{}", encoding="utf-8")
        (self.root / ".git").mkdir()
        rep = self.run_check()
        self.assertEqual(rep.issues, [])
        self.assertEqual(rep.exit_code(), 0)

    def test_extra_file_reports_b59_err(self):
        (self.root / "notes.txt").write_text("x", encoding="utf-8")
        rep = self.run_check()
        hits = [issue for issue in rep.issues if issue.rule == B59]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].level, "err")
        self.assertIn("notes.txt", hits[0].message)
        self.assertEqual(rep.exit_code(), 1)

    def test_extra_directory_reports_b59_err(self):
        (self.root / "scratch").mkdir()
        rep = self.run_check()
        hits = [issue for issue in rep.issues if issue.rule == B59]
        self.assertEqual(len(hits), 1)
        self.assertIn("目录", hits[0].message)
        self.assertIn("scratch", hits[0].message)

    def test_missing_root_does_not_report(self):
        rep = report.Report()
        directory.run(self.root / "missing", rep)
        self.assertEqual(rep.issues, [])


if __name__ == "__main__":
    unittest.main()
