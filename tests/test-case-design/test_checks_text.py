#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.text 的测试（规则 B14、B16–B19、B21–B25）。

    python tests/test-case-design/test_checks_text.py
"""

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = (
    HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
)
sys.path.insert(0, str(SCRIPTS))
from tcd import loader, report, vocab  # noqa: E402
from tcd.checks import text  # noqa: E402

F_MODEL = loader.FILE_MODEL
F_CASE = loader.FILE_CASE
F_PROC = loader.FILE_PROC
F_DATA = loader.FILE_DATA
F_ENV = loader.FILE_ENV
F_DECISION = loader.FILE_DECISION


def minimal_docs():
    return {
        F_MODEL: {
            "models": [
                {
                    "id": "TM-1",
                    "english_name": "order_state",
                    "goal": "验证订单状态迁移",
                    "model_form": "状态转移",
                    "risk_level": "中",
                    "strategy": {
                        "techniques": ["状态转移测试"],
                        "note": "覆盖支付与取消两条主路径，检查状态与输出符合预期",
                        "variant": "1-switch",
                    },
                    "states": ["待支付", "已支付"],
                    "events": ["支付"],
                    "transitions": [
                        {
                            "id": "T1",
                            "from": "待支付",
                            "event": "支付",
                            "guard": "",
                            "to": "已支付",
                            "action": "写支付记录",
                            "valid": True,
                        }
                    ],
                }
            ],
            "model_trace": [
                {"basis": "需求第 2 节", "tm_refs": ["TM-1"], "note": ""}
            ],
        },
        F_CASE: {
            "coverage_items": [
                {
                    "id": "TCOV-1",
                    "english_name": "order_paid",
                    "description": "支付后订单进入已支付状态",
                    "technique": "状态转移测试",
                    "variant": "",
                    "trace_refs": [
                        {"tm_ref": "TM-1", "element_ids": ["T1"]}
                    ],
                    "infeasible_reason": "",
                }
            ],
            "cases": [
                {
                    "id": "TC-1",
                    "english_name": "order_pay_ok",
                    "goal": "验证支付后订单状态变为已支付",
                    "preconditions": "订单处于待支付状态",
                    "input": "提交支付请求",
                    "expected": "订单状态显示为已支付",
                    "assertion_layer": "落在输出上",
                    "data_refs": ["DATA-1"],
                    "env_refs": ["ENV-1"],
                    "pre_tc_refs": [],
                }
            ],
            "common_preconditions": "",
            "coverage_map": [{"tcov": "TCOV-1", "tc_refs": ["TC-1"]}],
        },
        F_PROC: {
            "procedures": [
                {
                    "id": "TP-1",
                    "english_name": "order_pay_proc",
                    "goal": "执行支付并核对订单状态",
                    "executor": "脚本",
                    "change_scope": "只读",
                    "startup": "启动订单服务",
                    "ordered_tc_refs": ["TC-1"],
                    "relation": "按顺序执行用例",
                    "stop_and_teardown": "关闭订单服务",
                    "env_refs": ["ENV-1"],
                    "data_refs": ["DATA-1"],
                    "pre_tp_refs": [],
                }
            ]
        },
        F_DATA: {
            "data_items": [
                {
                    "id": "DATA-1",
                    "english_name": "order_data",
                    "description": "订单支付所需的数据规格",
                    "body": "",
                    "reset_requirement": "每个用例前重置订单表",
                }
            ]
        },
        F_ENV: {
            "environment_items": [
                {
                    "id": "ENV-1",
                    "english_name": "order_env",
                    "item_name": "订单服务运行环境",
                    "description": "可启动的订单服务",
                }
            ]
        },
        F_DECISION: {
            "user_decisions": [],
            "model_decisions": [
                {
                    "id": "DEC-1",
                    "step": "第 1 步",
                    "decision": "采用状态转移模型描述订单支付流程",
                    "alternatives": "考虑过只列单条用例，未能覆盖状态迁移",
                    "rationale": "状态迁移是需求的核心行为",
                    "source": "技能定的",
                }
            ],
        },
    }


def write_docs(root, data):
    for name, content in data.items():
        (Path(root) / name).write_text(
            json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8"
        )


def run_text(files):
    """把六份纯数据写进临时目录，load 后只跑 text.run，返回问题元组列表。"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_docs(root, files)
        docs = loader.load(root)
        rep = report.Report()
        text.run(docs, rep)
        return [
            (i.rule, i.file, i.entry_id, i.field, i.message)
            for i in rep.issues
        ]


def run_changed(change):
    data = minimal_docs()
    change(data)
    return run_text(data)


class TextTestBase(unittest.TestCase):
    def assert_issue(
        self, issues, rule, file, entry_id, field, message=None
    ):
        self.assertEqual(len(issues), 1, issues)
        got_rule, got_file, got_entry, got_field, got_message = issues[0]
        self.assertEqual(
            (got_rule, got_file, got_entry, got_field),
            (rule, file, entry_id, field),
        )
        if message is not None:
            self.assertEqual(got_message, message)
        return got_message


class TextChecksTests(TextTestBase):
    def test_minimal_fixture_has_no_issues(self):
        self.assertEqual(run_text(minimal_docs()), [])

    def test_infeasible_reason_shell_and_whitespace(self):
        def with_tcov(value):
            def change(data):
                data[F_CASE]["coverage_items"][0][
                    "infeasible_reason"
                ] = value

            return run_changed(change)

        self.assertEqual(with_tcov(""), [])
        for value in (" ", "\n\t"):
            self.assert_issue(
                with_tcov(value),
                vocab.RULE_INFEASIBLE,
                F_CASE,
                "TCOV-1",
                "coverage_items[0].infeasible_reason",
                'infeasible_reason 是空白串；可行项必须严格写成空串 ""，'
                "不可行项要写具体的不可行理由",
            )
        for value in ("无", "没有", "不适用", "N/A", "n/a", " 无 "):
            self.assert_issue(
                with_tcov(value),
                vocab.RULE_INFEASIBLE,
                F_CASE,
                "TCOV-1",
                "coverage_items[0].infeasible_reason",
                f"infeasible_reason 只写了空壳词「{value.strip()}」，"
                "要写为什么不可行",
            )
        self.assertEqual(with_tcov(" 无其他做法，因为用户已指定"), [])

        def change_model(data):
            model = copy.deepcopy(data[F_MODEL]["models"][0])
            model["id"] = "TM-2"
            model["model_form"] = "判定表"
            model["rules"] = [
                {"infeasible_reason": "无"},
                {"infeasible_reason": " \t "},
            ]
            data[F_MODEL]["models"].append(model)

        issues = run_changed(change_model)
        self.assertEqual(len(issues), 2, issues)
        self.assertEqual(
            issues[0][:4],
            (
                vocab.RULE_INFEASIBLE,
                F_MODEL,
                "TM-2",
                "models[1].rules[0].infeasible_reason",
            ),
        )
        self.assertEqual(
            issues[0][4],
            "infeasible_reason 只写了空壳词「无」，要写为什么不可行",
        )
        self.assertEqual(
            issues[1][:4],
            (
                vocab.RULE_INFEASIBLE,
                F_MODEL,
                "TM-2",
                "models[1].rules[1].infeasible_reason",
            ),
        )
        self.assertIn("空白串", issues[1][4])

    def test_infeasible_reason_excuse_words(self):
        def with_tcov(value):
            def change(data):
                data[F_CASE]["coverage_items"][0][
                    "infeasible_reason"
                ] = value

            return run_changed(change)

        for word in vocab.INFEASIBLE_EXCUSES:
            for value in (
                word,
                word + "。",
                word + "！",
                word + ".",
                word + "!",
                f" {word} ",
            ):
                # 「优先级低」同时含 B25 禁用词「优先级」，这里只看 B21。
                issues = [
                    issue
                    for issue in with_tcov(value)
                    if issue[0] == vocab.RULE_EXCUSE_WORD
                ]
                self.assert_issue(
                    issues,
                    vocab.RULE_EXCUSE_WORD,
                    F_CASE,
                    "TCOV-1",
                    "coverage_items[0].infeasible_reason",
                    f"infeasible_reason 只写了借口词「{word}」，"
                    "要写客观不可行的理由",
                )
        self.assertEqual(
            with_tcov("这个分支不好测，因为依赖外部服务且无法构造"), []
        )

        def change_model(data):
            model = copy.deepcopy(data[F_MODEL]["models"][0])
            model["id"] = "TM-2"
            model["model_form"] = "判定表"
            model["rules"] = [{"infeasible_reason": "以后再说"}]
            data[F_MODEL]["models"].append(model)

        issues = run_changed(change_model)
        self.assert_issue(
            issues,
            vocab.RULE_EXCUSE_WORD,
            F_MODEL,
            "TM-2",
            "models[1].rules[0].infeasible_reason",
            "infeasible_reason 只写了借口词「以后再说」，"
            "要写客观不可行的理由",
        )

    def test_input_placeholders(self):
        def with_input(value):
            def change(data):
                data[F_CASE]["cases"][0]["input"] = value

            return run_changed(change)

        for value, shown in (
            ("待定", "待定"),
            (" 待定 ", "待定"),
            ("待定。", "待定"),
            ("略", "略"),
            ("略。", "略"),
            ("TBD", "TBD"),
            ("tbd", "tbd"),
            ("Todo", "Todo"),
        ):
            self.assert_issue(
                with_input(value),
                vocab.RULE_INPUT_PLACEHOLDER,
                F_CASE,
                "TC-1",
                "cases[0].input",
                f"input 整格只写了占位词「{shown}」，"
                "要写能摆出这次输入的操作",
            )
        for value in (
            "任意有效值",
            "同上",
            "待定值",
            "TBDX",
            "待定。。",
            "TODO.",
            "TBD.",
        ):
            self.assertEqual(with_input(value), [], value)

    def test_fuzzy_words_in_expected_with_literal_stripping(self):
        def with_expected(value):
            def change(data):
                data[F_CASE]["cases"][0]["expected"] = value

            return run_changed(change)

        for word in vocab.FUZZY_WORDS:
            self.assert_issue(
                with_expected(f"这里{word}就行"),
                vocab.RULE_FUZZY_WORD,
                F_CASE,
                "TC-1",
                "cases[0].expected",
                f"expected 里有模糊说法「{word}」，"
                "要改写成能判「做到了／没做到」的判据",
            )

        issues = with_expected("尽量合理地合理即可当成答案")
        self.assertEqual(len(issues), 4, issues)
        self.assertEqual(
            [issue[4] for issue in issues],
            [
                f"expected 里有模糊说法「{word}」，"
                "要改写成能判「做到了／没做到」的判据"
                for word in vocab.FUZZY_WORDS
            ],
        )

        for value in (
            '"参数不适当"',
            "`尽量`",
            "「合理地」",
            "“当成答案”",
            "返回不合理的结果",
            "处理不适当输入",
        ):
            self.assertEqual(with_expected(value), [], value)

        self.assert_issue(
            with_expected('"尽量'),
            vocab.RULE_FUZZY_WORD,
            F_CASE,
            "TC-1",
            "cases[0].expected",
            "expected 里有模糊说法「尽量」，"
            "要改写成能判「做到了／没做到」的判据",
        )
        self.assert_issue(
            with_expected("`a\n尽量`"),
            vocab.RULE_FUZZY_WORD,
            F_CASE,
            "TC-1",
            "cases[0].expected",
            "expected 里有模糊说法「尽量」，"
            "要改写成能判「做到了／没做到」的判据",
        )

        def change_other_fields(data):
            data[F_CASE]["cases"][0]["input"] = "尽量"
            data[F_CASE]["cases"][0]["goal"] = "尽量"

        self.assertEqual(run_changed(change_other_fields), [])

    def test_transcribe_prefixes_on_input_start(self):
        def with_input(value):
            def change(data):
                data[F_CASE]["cases"][0]["input"] = value

            return run_changed(change)

        for prefix in vocab.TRANSCRIBE_PREFIXES:
            for value in (prefix + "退款", "  " + prefix + "退款"):
                self.assert_issue(
                    with_input(value),
                    vocab.RULE_TRANSCRIBE,
                    F_CASE,
                    "TC-1",
                    "cases[0].input",
                    f"input 以固定转述句式「{prefix}」开头，"
                    "要写被测那边会原样说出的输入",
                )
        self.assertEqual(with_input("用户说：给我退款"), [])
        self.assertEqual(with_input("先进入下单页，然后用户提出：退款"), [])

        issues = with_input("用户提出：用户要求：退款")
        self.assert_issue(
            issues,
            vocab.RULE_TRANSCRIBE,
            F_CASE,
            "TC-1",
            "cases[0].input",
            "input 以固定转述句式「用户提出：」开头，"
            "要写被测那边会原样说出的输入",
        )

    def test_strategy_note_tech_name_shell(self):
        def with_model(note, techniques):
            def change(data):
                model = data[F_MODEL]["models"][0]
                model["model_form"] = "组合"
                model["strategy"] = {
                    "techniques": list(techniques),
                    "note": note,
                    "variant": "",
                }

            return run_changed(change)

        for note in (
            "状态转移测试",
            "状态转移测试和判定表测试",
            "状态转移测试、组合测试 加",
            "状态转移测试和",
        ):
            self.assert_issue(
                with_model(note, ["组合测试"]),
                vocab.RULE_STRATEGY_NOTE,
                F_MODEL,
                "TM-1",
                "models[0].strategy.note",
                "strategy.note 只拼接了技术名，没写怎么组合与完成准则",
            )
        self.assertEqual(
            with_model("用状态转移测试覆盖有效转换", ["组合测试"]), []
        )
        self.assertEqual(with_model("", ["组合测试"]), [])
        self.assert_issue(
            with_model("自定义技术", ["自定义技术"]),
            vocab.RULE_STRATEGY_NOTE,
            F_MODEL,
            "TM-1",
            "models[0].strategy.note",
            "strategy.note 只拼接了技术名，没写怎么组合与完成准则",
        )

    def test_data_description_shell(self):
        def with_description(value):
            def change(data):
                data[F_DATA]["data_items"][0]["description"] = value

            return run_changed(change)

        for value in ("正文见下面", " 正文见下 "):
            self.assert_issue(
                with_description(value),
                vocab.RULE_DATA_DESC,
                F_DATA,
                "DATA-1",
                "data_items[0].description",
                f"DATA.description 只写了「{value.strip()}」，"
                "要在这一栏写规格说明",
            )
        for value in ("正文见下面，共三行", "正文见下。"):
            self.assertEqual(with_description(value), [], value)

    def test_data_body_inline(self):
        body30 = "甲" * 30

        def with_body(
            body, input_text=None, preconditions=None, data_refs=None
        ):
            def change(data):
                data[F_DATA]["data_items"][0]["body"] = body
                case = data[F_CASE]["cases"][0]
                if input_text is not None:
                    case["input"] = input_text
                if preconditions is not None:
                    case["preconditions"] = preconditions
                if data_refs is not None:
                    case["data_refs"] = data_refs

            return run_changed(change)

        attached_message = (
            "用例 TC-1 的 input 已挂 DATA-1，"
            "却把它的 body 整份内联重述，要按编号指代"
        )
        unattached_message = (
            "用例 TC-1 的 input 内联了已定义 DATA-1 的 body 内容，"
            "却没有挂 data_refs"
        )

        self.assert_issue(
            with_body(body30, input_text="操作：" + body30,
                      data_refs=["DATA-1"]),
            vocab.RULE_DATA_BODY,
            F_CASE,
            "TC-1",
            "cases[0].input",
            attached_message,
        )
        self.assert_issue(
            with_body(body30, input_text="操作：" + body30, data_refs=[]),
            vocab.RULE_DATA_BODY,
            F_CASE,
            "TC-1",
            "cases[0].input",
            unattached_message,
        )
        self.assertEqual(
            with_body("甲" * 29, input_text="操作用" + "甲" * 29,
                      data_refs=[]),
            [],
        )

        parts = ["甲" * 10, "乙" * 10, "丙" * 10]
        self.assert_issue(
            with_body("\r\n".join(parts),
                      input_text="步骤：" + "\n".join(parts),
                      data_refs=[]),
            vocab.RULE_DATA_BODY,
            F_CASE,
            "TC-1",
            "cases[0].input",
            unattached_message,
        )

        self.assert_issue(
            with_body(body30, preconditions="前置：" + body30,
                      data_refs=["DATA-1"]),
            vocab.RULE_DATA_BODY,
            F_CASE,
            "TC-1",
            "cases[0].preconditions",
            "用例 TC-1 的 preconditions 已挂 DATA-1，"
            "却把它的 body 整份内联重述，要按编号指代",
        )

        issues = with_body(body30, input_text=body30,
                           preconditions=body30, data_refs=[])
        self.assertEqual(len(issues), 2, issues)
        self.assertEqual(
            [(issue[0], issue[2], issue[3]) for issue in issues],
            [
                (vocab.RULE_DATA_BODY, "TC-1", "cases[0].input"),
                (vocab.RULE_DATA_BODY, "TC-1", "cases[0].preconditions"),
            ],
        )
        for issue in issues:
            self.assertIn("却没有挂 data_refs", issue[4])

        self.assert_issue(
            with_body(body30, input_text=body30, data_refs="DATA-1"),
            vocab.RULE_DATA_BODY,
            F_CASE,
            "TC-1",
            "cases[0].input",
            unattached_message,
        )
        self.assert_issue(
            with_body(body30, input_text=body30, data_refs=["DATA-2"]),
            vocab.RULE_DATA_BODY,
            F_CASE,
            "TC-1",
            "cases[0].input",
            unattached_message,
        )
        self.assertEqual(
            with_body("", input_text="普通输入", data_refs=[]), []
        )
        self.assertEqual(
            with_body("   \n\t ", input_text="普通输入", data_refs=[]), []
        )

    def test_banned_env_leaked_words(self):
        def with_case_goal(value):
            def change(data):
                data[F_CASE]["cases"][0]["goal"] = value

            return run_changed(change)

        issues = with_case_goal("测试条件与未定义行为与优先级")
        self.assertEqual(len(issues), 3, issues)
        self.assertEqual(
            [issue[4] for issue in issues],
            [
                "出现不该出现的词「测试条件」",
                "出现不该出现的词「未定义行为」",
                "出现不该出现的词「优先级」",
            ],
        )
        for issue in issues:
            self.assertEqual(
                issue[:4],
                (vocab.RULE_WORDS, F_CASE, "TC-1", "cases[0].goal"),
            )

        self.assertEqual(with_case_goal("测试用例与测试数据"), [])

        issues = with_case_goal("、".join(vocab.BANNED_WORDS))
        self.assertEqual(len(issues), len(vocab.BANNED_WORDS), issues)
        self.assertEqual(
            [issue[4] for issue in issues],
            [f"出现不该出现的词「{word}」" for word in vocab.BANNED_WORDS],
        )

        def add_banned_key(data):
            data[F_CASE]["cases"][0]["测试条件"] = "普通文本"

        self.assertEqual(run_changed(add_banned_key), [])

        leaked = ("references/", "GB/T", "TD1", "TD2", "TD3", "TD4")

        def change_leaked(data):
            data[F_CASE]["cases"][0]["goal"] = " ".join(leaked)
            data[F_DECISION]["model_decisions"][0][
                "rationale"
            ] = " ".join(leaked)

        issues = run_changed(change_leaked)
        self.assertEqual(len(issues), 12, issues)
        case_issues = [i for i in issues if i[1] == F_CASE]
        dec_issues = [i for i in issues if i[1] == F_DECISION]
        self.assertEqual(len(case_issues), 6, issues)
        self.assertEqual(len(dec_issues), 6, issues)
        for word, issue in zip(leaked, case_issues):
            self.assertEqual(issue[:4],
                             (vocab.RULE_WORDS, F_CASE, "TC-1",
                              "cases[0].goal"))
            self.assertEqual(issue[4], f"出现不该出现的词「{word}」")
        for word, issue in zip(leaked, dec_issues):
            self.assertEqual(
                issue[:4],
                (vocab.RULE_WORDS, F_DECISION, "DEC-1",
                 "model_decisions[0].rationale"),
            )
            self.assertEqual(issue[4], f"出现不该出现的词「{word}」")

        def change_dec_env(data):
            data[F_DECISION]["model_decisions"][0][
                "rationale"
            ] = "本机 Windows、Docker、WSL2"

        self.assertEqual(run_changed(change_dec_env), [])

        def change_env_all(data):
            data[F_MODEL]["models"][0]["goal"] = "本机 Windows"
            data[F_CASE]["cases"][0]["goal"] = "Docker"
            data[F_PROC]["procedures"][0]["startup"] = "WSL2"
            data[F_DATA]["data_items"][0]["description"] = "本机 Windows"
            data[F_ENV]["environment_items"][0]["description"] = "Docker"

        issues = run_changed(change_env_all)
        self.assertEqual(len(issues), 5, issues)
        self.assertEqual(
            [issue[:4] for issue in issues],
            [
                (vocab.RULE_WORDS, F_MODEL, "TM-1", "models[0].goal"),
                (vocab.RULE_WORDS, F_CASE, "TC-1", "cases[0].goal"),
                (vocab.RULE_WORDS, F_PROC, "TP-1",
                 "procedures[0].startup"),
                (vocab.RULE_WORDS, F_DATA, "DATA-1",
                 "data_items[0].description"),
                (vocab.RULE_WORDS, F_ENV, "ENV-1",
                 "environment_items[0].description"),
            ],
        )
        self.assertEqual(
            [issue[4] for issue in issues],
            [
                "出现不该出现的词「本机 Windows」",
                "出现不该出现的词「Docker」",
                "出现不该出现的词「WSL2」",
                "出现不该出现的词「本机 Windows」",
                "出现不该出现的词「Docker」",
            ],
        )

        self.assertEqual(with_case_goal("docker 与 wsl2"), [])

        def change_dec_banned(data):
            data[F_DECISION]["model_decisions"][0]["rationale"] = "优先级"

        self.assert_issue(
            run_changed(change_dec_banned),
            vocab.RULE_WORDS,
            F_DECISION,
            "DEC-1",
            "model_decisions[0].rationale",
            "出现不该出现的词「优先级」",
        )

    def test_non_bmp_and_fe0f_scan(self):
        emoji = chr(0x1F600)
        vs = chr(0xFE0F)

        def with_expected(value):
            def change(data):
                data[F_CASE]["cases"][0]["expected"] = value

            return run_changed(change)

        message = self.assert_issue(
            with_expected("前" + emoji + vs + "后"),
            vocab.RULE_CHARS,
            F_CASE,
            "TC-1",
            "cases[0].expected",
            "含非 BMP 字符或 U+FE0F 变体选择符（码点：U+1F600、U+FE0F），"
            "要删掉或换成 BMP 内的符号",
        )
        self.assertNotIn(emoji, message)
        self.assertNotIn(vs, message)

        self.assert_issue(
            with_expected(emoji * 2),
            vocab.RULE_CHARS,
            F_CASE,
            "TC-1",
            "cases[0].expected",
            "含非 BMP 字符或 U+FE0F 变体选择符（码点：U+1F600），"
            "要删掉或换成 BMP 内的符号",
        )

        def add_key(data):
            data[F_CASE]["cases"][0][emoji] = "普通文本"

        message = self.assert_issue(
            run_changed(add_key),
            vocab.RULE_CHARS,
            F_CASE,
            "TC-1",
            "cases[0].<" + emoji + ">",
        )
        self.assertNotIn(emoji, message)
        self.assertIn("U+1F600", message)

        def decision_emoji(data):
            data[F_DECISION]["model_decisions"][0][
                "rationale"
            ] = "说明" + emoji

        self.assert_issue(
            run_changed(decision_emoji),
            vocab.RULE_CHARS,
            F_DECISION,
            "DEC-1",
            "model_decisions[0].rationale",
            "含非 BMP 字符或 U+FE0F 变体选择符（码点：U+1F600），"
            "要删掉或换成 BMP 内的符号",
        )

    def test_malformed_shapes_do_not_crash(self):
        # 顶层非对象、数组不是列表：跳过，不抛异常。
        data = minimal_docs()
        data[F_MODEL] = ["not", "dict"]
        data[F_CASE] = "top"
        data[F_PROC] = {"procedures": "x"}
        data[F_DATA] = {"data_items": {"bad": 1}}
        data[F_ENV] = {"environment_items": [None, 1, "x"]}
        data[F_DECISION] = []
        self.assertEqual(run_text(data), [])

        # rules 不是列表、字段不是字符串：跳过，不抛异常。
        data = minimal_docs()
        data[F_MODEL]["models"] = [
            {"id": "TM-1", "model_form": "判定表", "rules": "not a list"},
            {
                "id": "TM-2",
                "model_form": "判定表",
                "rules": [1, {"infeasible_reason": 5}],
                "strategy": {"note": 123, "techniques": "x"},
            },
            {"id": "TM-3", "strategy": "x"},
        ]
        data[F_CASE]["cases"] = [
            1,
            {
                "id": "TC-1",
                "input": 5,
                "expected": [],
                "preconditions": {},
            },
        ]
        data[F_CASE]["coverage_items"] = [
            {"id": "TCOV-1", "infeasible_reason": 7}
        ]
        data[F_DATA]["data_items"] = [
            {"id": "DATA-1", "body": 9, "description": 8}
        ]
        self.assertEqual(run_text(data), [])


if __name__ == "__main__":
    unittest.main()
