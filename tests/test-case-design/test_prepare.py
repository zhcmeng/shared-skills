#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.prepare（prep-review 材料生成）的测试。

    python tests/test-case-design/test_prepare.py
"""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from tcd import vocab  # noqa: E402


class ReviewConstantsTests(unittest.TestCase):
    def test_file_name_and_heading_constants(self):
        self.assertEqual(vocab.SHARED_MD, "shared.md")
        self.assertEqual(vocab.WARN_TXT, "warn.txt")
        self.assertEqual(vocab.RULES_TXT, "rules.txt")
        self.assertEqual(vocab.OVERALL_BRIEF_MD, "overall-brief.md")
        self.assertEqual(vocab.TABLE_A_MD, "table-a.md")
        self.assertEqual(vocab.USER_SUMMARY_MD, "user-summary.md")
        self.assertEqual(vocab.BRIEF_MD_TEMPLATE, "brief-{}.md")
        self.assertEqual(vocab.REPORT_MD_TEMPLATE, "report-{}.md")
        self.assertEqual(vocab.REPORT_OVERALL_MD, "report-overall.md")
        self.assertEqual(vocab.GROUP_COUNT, 8)
        self.assertEqual(vocab.BRIEF_KEYS_HEADING, "## reconcile 应审键清单")
        self.assertEqual(vocab.CHECKED_HEADING, "## 已核对条目")
        self.assertEqual(vocab.EMPTY_LIST_MARK, "（无）")
        self.assertEqual(vocab.REPORT_BLOCK_LABELS,
                         ("判据", "条目", "覆盖项", "字段", "问题与依据", "改法要点", "关联条目"))
        self.assertEqual(vocab.TABLE_A_NOTE, "某组未报某条目 ≠ 该组主张其合格")
        self.assertEqual(vocab.UNSTRUCTURED_LABEL, "未结构化解析")
        self.assertEqual(vocab.CRITERIA_TOTAL_HEADING, "## 总则")
        self.assertEqual(vocab.CRITERIA_GROUP_PREFIX, "## 判据组 ")
        self.assertEqual(vocab.CRITERIA_OVERALL_HEADING, "## 整体审查判据")
        self.assertEqual(vocab.REVIEW_DIR_PREFIX, "tcd-review-")
        self.assertEqual(vocab.REVIEW_DIR_HASH_LEN, 12)
        self.assertIs(vocab.MODEL_FORM_ORDER, vocab.MODEL_FORMS)

    def test_nswitch_text_regex_matches_sentences_only(self):
        self.assertIsNotNone(vocab.N_SWITCH_TEXT_RE.search("订正 DEC-4：档位改为 2-switch"))
        self.assertIsNotNone(vocab.N_SWITCH_TEXT_RE.search("12-switch"))
        self.assertIsNone(vocab.N_SWITCH_TEXT_RE.search("0-switch"))
        self.assertIsNone(vocab.N_SWITCH_TEXT_RE.search("x2-switch"))
        self.assertIsNone(vocab.N_SWITCH_TEXT_RE.search("2-switchx"))


if __name__ == "__main__":
    unittest.main()
