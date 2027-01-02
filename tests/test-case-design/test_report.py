#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.report 的 Issue/Report 与 tcd.vocab 规则、词表、枚举常量的测试。

    python tests/test-case-design/test_report.py
"""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from tcd import report, vocab  # noqa: E402


class ReportTests(unittest.TestCase):
    def test_issue_to_dict_keys_and_order(self):
        issue = report.Issue(
            "Test Case Specification.json",
            "TC-1",
            "cases[0].data_refs[0]",
            "B5",
            "err",
            "消息",
        )
        d = issue.to_dict()
        self.assertEqual(
            list(d.keys()),
            ["file", "entry_id", "field", "rule", "level", "message"],
        )
        self.assertEqual(d["rule"], "B5")
        self.assertEqual(d["level"], "err")
        self.assertEqual(d["file"], "Test Case Specification.json")
        self.assertEqual(d["entry_id"], "TC-1")
        self.assertEqual(d["field"], "cases[0].data_refs[0]")
        self.assertEqual(d["message"], "消息")
        self.assertEqual(issue.file, "Test Case Specification.json")
        self.assertEqual(issue.entry_id, "TC-1")
        self.assertEqual(issue.field, "cases[0].data_refs[0]")
        self.assertEqual(issue.rule, "B5")
        self.assertEqual(issue.level, "err")
        self.assertEqual(issue.message, "消息")

    def test_report_text_format_with_errors_and_warnings(self):
        rep = report.Report()
        rep.err(
            "Test Case Specification.json",
            "TC-1",
            "cases[0].data_refs[0]",
            "B5",
            "引用的编号 DATA-9 在当前六个 JSON 中没有定义。",
        )
        rep.warn("Test Case Specification.json", "", "", "W1", "提示消息。")
        self.assertEqual(
            rep.format_text(),
            "机械检查：1 个错误，1 个提示。\n"
            "[err] B5 Test Case Specification.json TC-1 cases[0].data_refs[0]："
            "引用的编号 DATA-9 在当前六个 JSON 中没有定义。\n"
            "\n[提示]\n"
            "[warn] W1 Test Case Specification.json - -：提示消息。\n",
        )

    def test_report_text_empty_and_warn_only(self):
        empty = report.Report()
        self.assertEqual(
            empty.format_text(), "机械检查：0 个错误，0 个提示。\n"
        )
        self.assertNotIn("[提示]", empty.format_text())
        self.assertNotIn("[err]", empty.format_text())
        self.assertNotIn("[warn]", empty.format_text())

        warn_only = report.Report()
        warn_only.warn(
            "Test Case Specification.json", "", "", "W1", "提示消息。"
        )
        self.assertEqual(
            warn_only.format_text(),
            "机械检查：0 个错误，1 个提示。\n"
            "\n[提示]\n"
            "[warn] W1 Test Case Specification.json - -：提示消息。\n",
        )
        self.assertNotIn("[err]", warn_only.format_text())

        err_only = report.Report()
        err_only.err(
            "Test Case Specification.json",
            "TC-1",
            "cases[0].input",
            "B6",
            "重复。",
        )
        self.assertEqual(
            err_only.format_text(),
            "机械检查：1 个错误，0 个提示。\n"
            "[err] B6 Test Case Specification.json TC-1 cases[0].input：重复。\n",
        )
        self.assertNotIn("[提示]", err_only.format_text())

    def test_report_exit_code_and_to_json(self):
        empty = report.Report()
        self.assertFalse(empty.has_errors)
        self.assertEqual(empty.exit_code(), 0)
        self.assertEqual(empty.to_json(), {"issues": []})

        warn_only = report.Report()
        warn_only.warn(
            "Test Case Specification.json", "", "", "W1", "提示消息。"
        )
        self.assertFalse(warn_only.has_errors)
        self.assertEqual(warn_only.exit_code(), 0)
        data = warn_only.to_json()
        self.assertEqual(list(data.keys()), ["issues"])
        self.assertEqual(
            list(data["issues"][0].keys()),
            ["file", "entry_id", "field", "rule", "level", "message"],
        )
        self.assertEqual(data["issues"][0]["level"], "warn")
        self.assertEqual(data["issues"][0]["rule"], "W1")

        both = report.Report()
        both.err(
            "Test Case Specification.json",
            "TC-1",
            "cases[0].data_refs[0]",
            "B5",
            "悬空。",
        )
        both.warn("Test Case Specification.json", "", "", "W1", "提示消息。")
        self.assertTrue(both.has_errors)
        self.assertEqual(both.exit_code(), report.EXIT_ISSUES)
        issues = both.to_json()["issues"]
        self.assertEqual([i["level"] for i in issues], ["err", "warn"])
        self.assertEqual(
            list(issues[0].keys()),
            ["file", "entry_id", "field", "rule", "level", "message"],
        )


class CoverageReportTests(unittest.TestCase):
    def test_coverage_lines_format_and_order(self):
        rep = report.Report()
        rep.coverage("TM-1 状态转移[全转移]：T=4，N=4，C=100%")
        rep.err(
            "Test Case Specification.json",
            "TC-1",
            "cases[0].input",
            "B16",
            "占位。",
        )
        rep.warn(
            "Test Data Requirements.json",
            "DATA-1",
            "data_items[0]",
            "W1",
            "data_refs 字段未引用（文本是否提及见对照材料）",
        )
        self.assertEqual(
            rep.format_text(),
            "机械检查：1 个错误，1 个提示。\n"
            "覆盖率：\n"
            "  TM-1 状态转移[全转移]：T=4，N=4，C=100%\n"
            "[err] B16 Test Case Specification.json TC-1 "
            "cases[0].input：占位。\n"
            "\n[提示]\n"
            "[warn] W1 Test Data Requirements.json DATA-1 data_items[0]："
            "data_refs 字段未引用（文本是否提及见对照材料）\n",
        )

    def test_coverage_without_errors_keeps_coverage_section(self):
        rep = report.Report()
        rep.coverage("TM-2 判定表：T=2，N=2，C=100%")
        self.assertEqual(
            rep.format_text(),
            "机械检查：0 个错误，0 个提示。\n"
            "覆盖率：\n"
            "  TM-2 判定表：T=2，N=2，C=100%\n",
        )
        self.assertNotIn("[提示]", rep.format_text())

    def test_coverage_does_not_change_exit_code_or_json(self):
        rep = report.Report()
        rep.coverage("TM-1 判定表：T=2，N=2，C=100%")
        self.assertFalse(rep.has_errors)
        self.assertEqual(rep.exit_code(), report.EXIT_OK)
        self.assertEqual(rep.to_json(), {"issues": []})


class VocabTests(unittest.TestCase):
    def test_rules_registry_matches_constants(self):
        self.assertEqual(
            [r[0] for r in vocab.RULES],
            [f"B{i}" for i in range(1, 60)] + ["W1"],
        )
        for record in vocab.RULES:
            self.assertEqual(len(record), 4)
            self.assertEqual(
                record[1], "warn" if record[0] == "W1" else "err"
            )
            self.assertIsInstance(record[2], str)
            self.assertTrue(record[2].strip())
            self.assertIsInstance(record[3], str)
            self.assertTrue(record[3].strip())

        expected = {
            "RULE_TOP_LEVEL": "B1",
            "RULE_UNKNOWN_FIELD": "B2",
            "RULE_MISSING_FIELD": "B3",
            "RULE_TYPE": "B4",
            "RULE_DANGLING_REF": "B5",
            "RULE_DUPLICATE_ID": "B6",
            "RULE_ENGLISH_NAME": "B7",
            "RULE_EMPTY_TEXT": "B8",
            "RULE_ENUM": "B9",
            "RULE_RISK_LEVEL": "B10",
            "RULE_STRATEGY_TECH": "B11",
            "RULE_VARIANT": "B12",
            "RULE_ALT_SHELL": "B13",
            "RULE_INFEASIBLE": "B14",
            "RULE_DEC_STEP_SOURCE": "B15",
            "RULE_INPUT_PLACEHOLDER": "B16",
            "RULE_FUZZY_WORD": "B17",
            "RULE_TRANSCRIBE": "B18",
            "RULE_CHARS": "B19",
            "RULE_DEC_PATTERN": "B20",
            "RULE_EXCUSE_WORD": "B21",
            "RULE_STRATEGY_NOTE": "B22",
            "RULE_DATA_DESC": "B23",
            "RULE_DATA_BODY": "B24",
            "RULE_WORDS": "B25",
            "RULE_LEGACY_KEYWORD": "B26",
            "RULE_APPEND_ONLY": "B27",
            "RULE_ID_FORMAT": "B28",
            "RULE_DEC_SEQ": "B29",
            "RULE_MODEL_ELEMENT_ID": "B30",
            "RULE_MODEL_ARRAY_UNIQUE": "B31",
            "RULE_TRACE_ELEMENT": "B32",
            "RULE_TRACE_FORM": "B33",
            "RULE_REF_DUP": "B34",
            "RULE_STATE_STRUCTURE": "B35",
            "RULE_STATE_COVERAGE": "B36",
            "RULE_STATE_NSWITCH": "B37",
            "RULE_TABLE_STRUCTURE": "B38",
            "RULE_TABLE_WILDCARD": "B39",
            "RULE_TABLE_COVERAGE": "B40",
            "RULE_TREE_COVERAGE": "B41",
            "RULE_EQUIV_COVERAGE": "B42",
            "RULE_SCENARIO_REFS": "B43",
            "RULE_SCENARIO_COVERAGE": "B44",
            "RULE_COMBO_STRUCTURE": "B45",
            "RULE_COMBO_SHAPE": "B46",
            "RULE_COMBO_COVERAGE": "B47",
            "RULE_BOUNDARY_STRUCTURE": "B48",
            "RULE_BOUNDARY_COVERAGE": "B49",
            "RULE_COVERAGE_MAP": "B50",
            "RULE_COVERAGE_LAYER1": "B51",
            "RULE_TC_COVERAGE": "B52",
            "RULE_PROCEDURE_ORDER": "B53",
            "RULE_PRE_TP": "B54",
            "RULE_PRE_TC": "B55",
            "RULE_EXECUTOR_LAYER": "B56",
            "RULE_MUTEX_MOUNT": "B57",
            "RULE_MODEL_TRACE": "B58",
            "RULE_DIR_EXTRA": "B59",
            "RULE_UNUSED_DATA_ENV": "W1",
        }
        for name, rule_id in expected.items():
            self.assertEqual(getattr(vocab, name), rule_id, name)
        rule_values = [
            value
            for name, value in vars(vocab).items()
            if name.startswith("RULE_") and isinstance(value, str)
        ]
        self.assertEqual(len(rule_values), 60)
        self.assertEqual(len(set(rule_values)), 60)
        self.assertEqual(set(rule_values), {r[0] for r in vocab.RULES})
        self.assertEqual(vocab.LEVEL_ERR, "err")
        self.assertEqual(vocab.LEVEL_WARN, "warn")

        rules_by_id = {r[0]: r for r in vocab.RULES}
        self.assertIn("Decision Basis.json", rules_by_id["B5"][3])
        self.assertIn("整份豁免", rules_by_id["B5"][3])
        self.assertIn("订正链末端有效条目", rules_by_id["B20"][3])
        self.assertIn("--base", rules_by_id["B27"][3])
        self.assertEqual(rules_by_id["W1"][1], vocab.LEVEL_WARN)

        self.assertIsNotNone(vocab.N_SWITCH_RE.fullmatch("1-switch"))
        self.assertEqual(vocab.N_SWITCH_RE.pattern, r"^[1-9]\d*-switch$")
        self.assertIsNone(vocab.N_SWITCH_RE.fullmatch("0-switch"))
        self.assertEqual(vocab.NSWITCH_ENUM_MAX, 100000)
        self.assertEqual(vocab.REROUTE_TC_LIMIT, 20)
        self.assertEqual(vocab.REROUTE_TC_RATIO, 0.25)

    def test_vocab_5_3_structure_constants(self):
        self.assertEqual(vocab.STATE_VARIANT_ALL, "全状态")
        self.assertEqual(vocab.STATE_VARIANT_FULL, "全转移")
        self.assertEqual(vocab.STATE_VARIANT_ZERO, "0-switch")
        self.assertEqual(vocab.STRENGTH_FULL, "完全组合")
        self.assertEqual(vocab.STRENGTH_PAIR, "成对")
        self.assertEqual(vocab.STRENGTH_SINGLE, "单一选择")
        self.assertEqual(vocab.STRENGTH_BASIC, "基本选择")
        self.assertEqual(vocab.COMBO_PAIR_SEP, "=")
        self.assertEqual(vocab.TREE_VARIANT_MIN, "最小化")
        self.assertEqual(vocab.TREE_VARIANT_MAX, "最大化")
        self.assertEqual(vocab.TREE_ROOT_ID, "ROOT")
        self.assertEqual(vocab.TABLE_WILDCARD, "-")
        self.assertEqual(vocab.TABLE_ACTION_YES, "Y")
        self.assertEqual(vocab.TABLE_ACTION_NO, "N")
        self.assertEqual(vocab.TABLE_ACTIONS_FEASIBLE, ("Y", "N"))
        self.assertEqual(vocab.TABLE_ACTIONS_INFEASIBLE, ("Y", "N", "-"))
        self.assertEqual(vocab.BOUNDARY_BINARY, "二值边界")
        self.assertEqual(vocab.BOUNDARY_TERTIARY, "三值边界")
        self.assertEqual(vocab.EXECUTOR_SCRIPT, "脚本")
        self.assertEqual(vocab.ASSERTION_OUTPUT, "落在输出上")
        self.assertIsNotNone(vocab.N_SWITCH_RE.fullmatch("12-switch"))
        for bad in ("N-switch", "0-switch", "1-switchx"):
            self.assertIsNone(vocab.N_SWITCH_RE.fullmatch(bad), bad)

    def test_vocab_enums_and_patterns(self):
        self.assertEqual(
            vocab.MODEL_FORMS,
            ("状态转移", "判定表", "分类树", "等价类", "组合", "边界值", "场景"),
        )
        self.assertEqual(
            vocab.TECHNIQUES,
            (
                "状态转移测试",
                "判定表测试",
                "分类树方法",
                "等价类划分",
                "组合测试",
                "边界值分析",
                "场景测试",
            ),
        )
        self.assertEqual(
            vocab.TECHNIQUE_BY_FORM,
            {
                "状态转移": "状态转移测试",
                "判定表": "判定表测试",
                "分类树": "分类树方法",
                "等价类": "等价类划分",
                "组合": "组合测试",
                "边界值": "边界值分析",
                "场景": "场景测试",
            },
        )
        self.assertEqual(vocab.RISK_FORMS, ("分类树", "组合", "状态转移"))
        self.assertEqual(vocab.RISK_LEVELS, ("高", "中", "低"))
        self.assertEqual(
            vocab.STRENGTHS, ("完全组合", "成对", "单一选择", "基本选择")
        )
        self.assertEqual(vocab.TREE_VARIANTS, ("最小化", "最大化"))
        self.assertEqual(vocab.BOUNDARY_METHODS, ("二值边界", "三值边界"))
        self.assertEqual(vocab.BOUNDARY_SIDES, ("lower", "upper"))
        self.assertEqual(vocab.EQUIV_STAGES, ("输入处理", "内部处理", "输出处理"))
        self.assertEqual(vocab.EQUIV_KINDS, ("有效", "无效"))
        self.assertEqual(vocab.SCENARIO_KINDS, ("主场景", "备选场景"))
        self.assertEqual(vocab.CHANGE_SCOPES, ("只读", "会写"))
        self.assertEqual(vocab.ASSERTION_LAYERS, ("落在输出上", "要读执行过程"))
        self.assertEqual(
            vocab.DEC_SOURCES, ("用户给的", "技能定的", "从测试项推的")
        )
        self.assertEqual(vocab.DEC_USER_SOURCE, "用户给的")
        self.assertEqual(vocab.DEC_MODEL_SOURCES, ("技能定的", "从测试项推的"))

        for good in ("file_not_utf8", "tc_1_x"):
            self.assertIsNotNone(vocab.ENGLISH_NAME_RE.fullmatch(good), good)
        for bad in ("File", "1tc", "tc-1", ""):
            self.assertIsNone(vocab.ENGLISH_NAME_RE.fullmatch(bad), bad)

        for good in ("第 0 步", "第 6 步"):
            self.assertIsNotNone(vocab.DEC_STEP_RE.fullmatch(good), good)
        for bad in ("第 7 步", "第 0步"):
            self.assertIsNone(vocab.DEC_STEP_RE.fullmatch(bad), bad)

        self.assertEqual(
            vocab.DEC_CORRECTION_RE.match("订正 DEC-12：...").group(1), "12"
        )
        self.assertEqual(
            vocab.DEC_REVOKE_RE.match("撤销 DEC-3：...").group(1), "3"
        )

        for good in ("全状态", "全转移", "0-switch", "2-switch"):
            self.assertIsNotNone(vocab.STATE_VARIANT_RE.fullmatch(good), good)
        for bad in ("N-switch", "1-switchx", "01-switch"):
            self.assertIsNone(vocab.STATE_VARIANT_RE.fullmatch(bad), bad)

    def test_vocab_word_lists(self):
        self.assertEqual(
            vocab.BANNED_WORDS,
            (
                "测试条件",
                "测试的证据",
                "被测对象",
                "覆盖点",
                "覆盖目标",
                "测试脚本",
                "测试流程",
                "测试用例文档",
                "正确用例",
                "错误用例",
                "逐条方式",
                "最少用例方式",
                "测试完备性准则",
                "测试充分性准则",
                "未定义行为",
                "未指定功能",
                "优先级",
            ),
        )
        self.assertEqual(len(vocab.BANNED_WORDS), 17)
        self.assertEqual(len(set(vocab.BANNED_WORDS)), 17)
        self.assertNotIn("测试用例", vocab.BANNED_WORDS)
        self.assertNotIn("测试数据", vocab.BANNED_WORDS)
        self.assertEqual(vocab.ENV_WORDS, ("WSL2", "Docker", "本机 Windows"))
        self.assertEqual(
            vocab.LEAKED_WORDS,
            ("references/", "GB/T", "TD1", "TD2", "TD3", "TD4"),
        )
        self.assertEqual(
            vocab.FUZZY_WORDS, ("尽量", "合理地", "合理即可", "当成答案")
        )
        self.assertEqual(
            vocab.TRANSCRIBE_PREFIXES,
            ("用户提出：", "用户提出:", "用户要求：", "用户要求:"),
        )
        self.assertEqual(
            vocab.INPUT_PLACEHOLDERS, ("待定", "略", "TBD", "TODO")
        )
        self.assertEqual(
            vocab.INFEASIBLE_SHELL, ("无", "没有", "不适用", "N/A", "n/a")
        )
        self.assertEqual(
            vocab.INFEASIBLE_EXCUSES,
            (
                "不好测",
                "难测",
                "太麻烦",
                "麻烦",
                "工作量大",
                "成本太高",
                "成本过高",
                "优先级低",
                "风险低",
                "低风险",
                "不重要",
                "暂时不测",
                "暂不测试",
                "后续再补",
                "以后再说",
                "不需要测",
                "没必要测",
            ),
        )
        self.assertEqual(len(vocab.INFEASIBLE_EXCUSES), 17)
        self.assertEqual(
            vocab.DEC_ALTERNATIVES_SHELL,
            ("无", "没有", "无其他", "N/A", "-"),
        )
        self.assertEqual(
            vocab.DATA_DESCRIPTION_SHELL, ("正文见下面", "正文见下")
        )
        self.assertEqual(vocab.NOTE_FILLERS, ("", "和", "与", "及", "加"))
        self.assertEqual(
            vocab.LITERAL_PATTERNS,
            (r"`[^`\n]+`", r"“[^”\n]+”", r"「[^」\n]+」", r"\"[^\"\n]+\""),
        )
        self.assertEqual(len(vocab.LITERAL_PATTERNS), 4)
        self.assertEqual(vocab.BODY_INLINE_MIN_LEN, 30)

    def test_vocab_dec_patterns(self):
        m = vocab.DEC_RANGE_COUNT_BEFORE.search("共 3 条用例，TC-1 至 TC-3")
        self.assertIsNotNone(m)
        self.assertEqual(m.groups(), ("3", "1", "3"))
        m = vocab.DEC_RANGE_COUNT_AFTER.search("TC-4 至 TC-6 共 3 条")
        self.assertIsNotNone(m)
        self.assertEqual(m.groups(), ("4", "6", "3"))
        m = vocab.DEC_RANGE_DATA_AFTER.search("DATA-1 至 DATA-2 共 2 条")
        self.assertIsNotNone(m)
        self.assertEqual(m.groups(), ("1", "2", "2"))

        self.assertIsNotNone(vocab.DEC_ORDER_ANCHOR.search("顺序为：甲"))
        self.assertIsNotNone(vocab.DEC_ORDER_ANCHOR.search("顺序为:甲"))
        self.assertIsNone(vocab.DEC_ORDER_ANCHOR.search("顺序"))

        m = vocab.DEC_ORDER_GROUP_FULL.fullmatch("甲（TC-1、TC-2）")
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), "甲")
        self.assertEqual(m.group(2), "TC-1、TC-2")
        m = vocab.DEC_ORDER_GROUP_HALF.fullmatch("甲(TC-1)")
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), "甲")
        self.assertEqual(m.group(2), "TC-1")

        m = vocab.DEC_ORDER_RANGE.fullmatch("TC-3 至 TC-5")
        self.assertIsNotNone(m)
        self.assertEqual(m.groups(), ("3", "5"))
        self.assertEqual(vocab.DEC_ORDER_ONE.fullmatch("TC-7").group(1), "7")
        self.assertEqual(
            vocab.DEC_ORDER_TP.findall("见 TP-2 与 TP-5"), ["2", "5"]
        )
        self.assertEqual(
            vocab.DEC_ORDER_ITEM_SPLIT.split("TC-1、TC-2,TC-3，TC-4"),
            ["TC-1", "TC-2", "TC-3", "TC-4"],
        )


if __name__ == "__main__":
    unittest.main()
