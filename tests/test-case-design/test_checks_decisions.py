#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.checks.decisions 的测试（规则 B13、B15、B20、B27 与基线读取）。

    python tests/test-case-design/test_checks_decisions.py
"""

import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SCRIPTS = (
    HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
)
sys.path.insert(0, str(SCRIPTS))
from tcd import loader, report, vocab  # noqa: E402
from tcd.checks import decisions  # noqa: E402

F_MODEL = loader.FILE_MODEL
F_CASE = loader.FILE_CASE
F_PROC = loader.FILE_PROC
F_DATA = loader.FILE_DATA
F_ENV = loader.FILE_ENV
F_DECISION = loader.FILE_DECISION
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"


def make_case(case_id, english_name):
    return {
        "id": case_id,
        "english_name": english_name,
        "goal": "验证订单支付后的状态变化",
        "preconditions": "订单处于待支付状态",
        "input": "提交支付请求",
        "expected": "订单状态显示为已支付",
        "assertion_layer": "落在输出上",
        "data_refs": [],
        "env_refs": [],
        "pre_tc_refs": [],
    }


def minimal_docs():
    return {
        F_MODEL: {"models": [], "model_trace": []},
        F_CASE: {
            "coverage_items": [],
            "cases": [
                make_case("TC-1", "order_pay_ok"),
                make_case("TC-2", "order_cancel_ok"),
            ],
            "common_preconditions": "",
            "coverage_map": [],
        },
        F_PROC: {
            "procedures": [
                {
                    "id": "TP-1",
                    "english_name": "order_proc",
                    "goal": "执行订单用例",
                    "executor": "脚本",
                    "change_scope": "只读",
                    "startup": "启动订单服务",
                    "ordered_tc_refs": ["TC-1", "TC-2"],
                    "relation": "按顺序执行用例",
                    "stop_and_teardown": "关闭订单服务",
                    "env_refs": [],
                    "data_refs": [],
                    "pre_tp_refs": [],
                }
            ]
        },
        F_DATA: {"data_items": []},
        F_ENV: {"environment_items": []},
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


def make_model_dec(dec_id, decision, step="第 1 步", source="技能定的"):
    return {
        "id": dec_id,
        "step": step,
        "decision": decision,
        "alternatives": "考虑过其他做法，未采用",
        "rationale": "订单流程需要验证",
        "source": source,
    }


def make_user_dec(dec_id, decision, source="用户给的"):
    return {
        "id": dec_id,
        "step": "第 0 步",
        "decision": decision,
        "alternatives": "考虑过扩大范围，本轮不纳入",
        "rationale": "用户明确本轮范围",
        "source": source,
    }


def changed(mutate, base=None):
    data = copy.deepcopy(minimal_docs() if base is None else base)
    mutate(data)
    return data


def write_docs(root, files):
    for name, content in files.items():
        (Path(root) / name).write_text(
            json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8"
        )


def issues_from(root, baseline=None):
    docs = loader.load(root)
    rep = report.Report()
    decisions.run(docs, rep, baseline)
    return [
        (i.rule, i.file, i.entry_id, i.field, i.message) for i in rep.issues
    ]


def run_decisions(files, baseline=None):
    with tempfile.TemporaryDirectory() as tmp:
        write_docs(tmp, files)
        return issues_from(Path(tmp), baseline)


def git_commit_all(root, message="commit"):
    config = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run(
        ["git", "-C", str(root)] + config + ["add", "."],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "-C", str(root)]
        + config
        + ["-c", "commit.gpgsign=false", "commit", "-m", message],
        check=True,
        capture_output=True,
    )
    out = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
    )
    return out.stdout.decode("utf-8").strip()


def git_repo_with(files):
    root = Path(tempfile.mkdtemp(prefix="tcd-dec-git-"))
    subprocess.run(
        ["git", "-C", str(root), "init"], check=True, capture_output=True
    )
    write_docs(root, files)
    sha = git_commit_all(root, "base")
    return root, sha


class DecisionsTestBase(unittest.TestCase):
    def assert_single(self, issues, rule, entry_id, field, *parts):
        self.assertEqual(len(issues), 1, issues)
        got_rule, got_file, got_entry, got_field, message = issues[0]
        self.assertEqual(got_rule, rule)
        self.assertEqual(got_file, F_DECISION)
        self.assertEqual((got_entry, got_field), (entry_id, field))
        for part in parts:
            self.assertIn(part, message)
        return message


class AlternativesAndStepTests(DecisionsTestBase):
    def test_alternatives_shell_and_same_as_decision(self):
        for value in ("无", "没有", "无其他", "N/A", "-", " 无 "):
            issues = run_decisions(
                changed(
                    lambda data, value=value: data[F_DECISION][
                        "model_decisions"
                    ][0].__setitem__("alternatives", value)
                )
            )
            self.assert_single(
                issues,
                vocab.RULE_ALT_SHELL,
                "DEC-1",
                "model_decisions[0].alternatives",
                "只写了",
                f"「{value.strip()}」",
                "要写当时考虑过的其他做法",
            )

        # 空壳词与 decision 相同同时成立时只报空壳词一条。
        def shell_and_same(data):
            entry = data[F_DECISION]["model_decisions"][0]
            entry["decision"] = "无"
            entry["alternatives"] = "无"

        message = self.assert_single(
            run_decisions(changed(shell_and_same)),
            vocab.RULE_ALT_SHELL,
            "DEC-1",
            "model_decisions[0].alternatives",
            "只写了",
        )
        self.assertNotIn("一字不差", message)

        decision = minimal_docs()[F_DECISION]["model_decisions"][0]["decision"]
        for alt in (decision, "  " + decision + "  "):
            issues = run_decisions(
                changed(
                    lambda data, alt=alt: data[F_DECISION]["model_decisions"][
                        0
                    ].__setitem__("alternatives", alt)
                )
            )
            self.assert_single(
                issues,
                vocab.RULE_ALT_SHELL,
                "DEC-1",
                "model_decisions[0].alternatives",
                "一字不差",
                "要写其他做法与为什么不取",
            )

        # decision 两侧有空白时按 strip 后比较。
        def padded_decision(data):
            entry = data[F_DECISION]["model_decisions"][0]
            entry["decision"] = "  用户指定接口  "
            entry["alternatives"] = "用户指定接口"

        self.assert_single(
            run_decisions(changed(padded_decision)),
            vocab.RULE_ALT_SHELL,
            "DEC-1",
            "model_decisions[0].alternatives",
            "一字不差",
        )

        self.assertEqual(
            run_decisions(
                changed(
                    lambda data: data[F_DECISION]["model_decisions"][0].__setitem__(
                        "alternatives", "只此一种：用户已指定唯一接口"
                    )
                )
            ),
            [],
        )
        # 空串由 B8 报，decisions.run 不报 B13。
        self.assertEqual(
            run_decisions(
                changed(
                    lambda data: data[F_DECISION]["model_decisions"][0].__setitem__(
                        "alternatives", ""
                    )
                )
            ),
            [],
        )

    def test_step_format_and_source_ownership(self):
        for bad in ("第 7 步", "第0步", "第 0步", ""):
            message = self.assert_single(
                run_decisions(
                    changed(
                        lambda data, bad=bad: data[F_DECISION][
                            "model_decisions"
                        ][0].__setitem__("step", bad)
                    )
                ),
                vocab.RULE_DEC_STEP_SOURCE,
                "DEC-1",
                "model_decisions[0].step",
                f"实际是「{bad}」",
            )
            self.assertIn("step 要写成「第 N 步」（N 为 0 到 6）", message)

        for good in ("第 0 步", "第 1 步", "第 2 步", "第 3 步", "第 4 步", "第 5 步", "第 6 步"):
            self.assertEqual(
                run_decisions(
                    changed(
                        lambda data, good=good: data[F_DECISION][
                            "model_decisions"
                        ][0].__setitem__("step", good)
                    )
                ),
                [],
                good,
            )

        # user_decisions 的 source 只能是「用户给的」。
        def user_source(source):
            def mutate(data):
                data[F_DECISION]["user_decisions"] = [
                    make_user_dec("DEC-2", "用户确认本轮测试范围", source)
                ]

            return changed(mutate)

        self.assertEqual(
            run_decisions(user_source("用户给的")), []
        )
        message = self.assert_single(
            run_decisions(user_source("技能定的")),
            vocab.RULE_DEC_STEP_SOURCE,
            "DEC-2",
            "user_decisions[0].source",
        )
        self.assertEqual(message, "user_decisions 的 source 必须是「用户给的」")
        self.assert_single(
            run_decisions(user_source("从测试项推的")),
            vocab.RULE_DEC_STEP_SOURCE,
            "DEC-2",
            "user_decisions[0].source",
            "user_decisions 的 source 必须是「用户给的」",
        )

        # model_decisions 的 source 只能是「技能定的」或「从测试项推的」。
        def model_source(source):
            return changed(
                lambda data: data[F_DECISION]["model_decisions"][0].__setitem__(
                    "source", source
                )
            )

        self.assertEqual(run_decisions(model_source("技能定的")), [])
        self.assertEqual(run_decisions(model_source("从测试项推的")), [])
        for source in ("用户给的",):
            message = self.assert_single(
                run_decisions(model_source(source)),
                vocab.RULE_DEC_STEP_SOURCE,
                "DEC-1",
                "model_decisions[0].source",
            )
            self.assertEqual(
                message,
                "model_decisions 的 source 只能是「技能定的」或「从测试项推的」",
            )

        # 不在三值枚举里的 source 归 B9，B15 不报。
        self.assertEqual(run_decisions(model_source("foo")), [])
        self.assertEqual(run_decisions(user_source("foo")), [])


class DecisionPatternTests(DecisionsTestBase):
    def test_b20_range_count_patterns(self):
        cases = (
            ("共 3 条用例，TC-1 至 TC-5", "TC-1 至 TC-5", "实际有 5 条，不是 3 条"),
            ("TC-1 至 TC-5 共 3 条", "TC-1 至 TC-5", "实际有 5 条，不是 3 条"),
            ("DATA-1 至 DATA-2 共 3 条", "DATA-1 至 DATA-2", "实际有 2 条，不是 3 条"),
        )
        for text, range_part, count_part in cases:
            message = self.assert_single(
                run_decisions(
                    changed(
                        lambda data, text=text: data[F_DECISION][
                            "model_decisions"
                        ][0].__setitem__("decision", text)
                    )
                ),
                vocab.RULE_DEC_PATTERN,
                "DEC-1",
                "model_decisions[0].decision",
                "DEC-1 的 decision 里写的区间",
                range_part,
                count_part,
            )
            self.assertIn("实际有", message)

        for ok in (
            "共 3 条用例，TC-1 至 TC-3",
            "TC-5 至 TC-1 共 3 条",  # 反向跳过
            "TC-1 至 TC-20000 共 3 条",  # 超跨度跳过
            "DATA-1 至 DATA-2 共 2 条",
        ):
            self.assertEqual(
                run_decisions(
                    changed(
                        lambda data, ok=ok: data[F_DECISION][
                            "model_decisions"
                        ][0].__setitem__("decision", ok)
                    )
                ),
                [],
                ok,
            )

        # 第 1 条先于 B20 第 2 条：被订正或撤销的旧条目仍全量查。
        def corrected_old_entry(data):
            model = data[F_DECISION]["model_decisions"]
            model[0]["decision"] = "共 3 条用例，TC-1 至 TC-5"
            model.append(
                make_model_dec(
                    "DEC-2", "订正 DEC-1：原约定作废，改按五条用例执行", "第 2 步"
                )
            )

        self.assert_single(
            run_decisions(changed(corrected_old_entry)),
            vocab.RULE_DEC_PATTERN,
            "DEC-1",
            "model_decisions[0].decision",
            "实际有 5 条，不是 3 条",
        )

        def revoked_entry_itself_is_checked(data):
            model = data[F_DECISION]["model_decisions"]
            model.append(
                make_model_dec(
                    "DEC-2", "撤销 DEC-1：共 3 条用例，TC-1 至 TC-5", "第 2 步"
                )
            )

        self.assert_single(
            run_decisions(changed(revoked_entry_itself_is_checked)),
            vocab.RULE_DEC_PATTERN,
            "DEC-2",
            "model_decisions[1].decision",
            "实际有 5 条，不是 3 条",
        )

    def _set_decision(self, text):
        return changed(
            lambda data: data[F_DECISION]["model_decisions"][0].__setitem__(
                "decision", text
            )
        )

    def test_b20_order_matches_tp_ordered_tc_refs(self):
        self.assertEqual(
            run_decisions(self._set_decision("TP-1 顺序为：甲（TC-1、TC-2）。")),
            [],
        )

        message = self.assert_single(
            run_decisions(self._set_decision("TP-1 顺序为：甲（TC-2、TC-1）。")),
            vocab.RULE_DEC_PATTERN,
            "DEC-1",
            "model_decisions[0].decision",
        )
        self.assertEqual(
            message,
            "decision 里「顺序为」列的 TC 序列与 TP-1 的 ordered_tc_refs "
            "不一致：第 1 项写的是 TC-2，规程栏是 TC-1",
        )

        message = self.assert_single(
            run_decisions(self._set_decision("TP-1 顺序为：甲（TC-1）。")),
            vocab.RULE_DEC_PATTERN,
            "DEC-1",
            "model_decisions[0].decision",
        )
        self.assertEqual(
            message,
            "decision 里「顺序为」列的 TC 序列与 TP-1 的 ordered_tc_refs "
            "不一致：规程栏多出 TC-2，「决定」里没写",
        )

        message = self.assert_single(
            run_decisions(
                self._set_decision("TP-1 顺序为：甲（TC-1、TC-2）→乙（TC-3）。")
            ),
            vocab.RULE_DEC_PATTERN,
            "DEC-1",
            "model_decisions[0].decision",
        )
        self.assertEqual(
            message,
            "decision 里「顺序为」列的 TC 序列与 TP-1 的 ordered_tc_refs "
            "不一致：「决定」里多出 TC-3，规程栏没有",
        )

        for good in (
            "TP-1 顺序为：甲（TC-1 至 TC-2）。",
            "TP-1 顺序为：甲(TC-1、TC-2)。",
            "TP-1 顺序为：甲（TC-1～TC-2）。",
            "TP-1 顺序为：甲（TC-1~TC-2）。",
        ):
            self.assertEqual(
                run_decisions(self._set_decision(good)), [], good
            )

        for skipped in (
            "TP-1 TP-2 顺序为：甲（TC-1、TC-2）。",
            "TP-9 顺序为：甲（TC-1、TC-2）。",
            "TP-1 顺序为：甲（约 TC-1）。",
            "TP-1 顺序为：TC-9 甲（TC-1、TC-2）。",
            "TP-1 顺序为：。",
            "TP-1 顺序为：甲（TC-1、TC-2。",
            "顺序为：甲（TC-1、TC-2）。",
            # 设计规定按「→」切组；「、」连接的多个括号组不是合法组，静默跳过。
            "TP-1 顺序为：甲（TC-1、TC-2）、乙（TC-3）。",
        ):
            self.assertEqual(
                run_decisions(self._set_decision(skipped)), [], skipped
            )

        # ordered_tc_refs 不是列表或含非规范 TC 编号时跳过。
        for refs in ("TC-1", ["TC-1", "TC-01"], ["TC-1", 2]):
            data = self._set_decision("TP-1 顺序为：甲（TC-1、TC-2）。")
            data[F_PROC]["procedures"][0]["ordered_tc_refs"] = refs
            self.assertEqual(run_decisions(data), [], refs)

    def test_b20_order_uses_correction_chain_tails(self):
        wrong = "TP-1 顺序为：（TC-2、TC-1）。"

        def docs_with(*entries):
            data = minimal_docs()
            data[F_DECISION]["model_decisions"] = [
                make_model_dec(dec_id, decision)
                for dec_id, decision in entries
            ]
            return data

        # 独立条目直接检查。
        self.assert_single(
            run_decisions(docs_with(("DEC-1", wrong))),
            vocab.RULE_DEC_PATTERN,
            "DEC-1",
            "model_decisions[0].decision",
            "第 1 项",
        )

        # 被订正的旧条目豁免；订正条目本身不含「顺序为：」锚点，跳过。
        self.assertEqual(
            run_decisions(
                docs_with(
                    ("DEC-1", wrong),
                    ("DEC-2", "订正 DEC-1：TP-1 顺序改为（TC-2、TC-1）。"),
                )
            ),
            [],
        )

        # 订正链末端有效条目含锚点时报 B20，归属 DEC-2。
        self.assert_single(
            run_decisions(
                docs_with(
                    ("DEC-1", wrong),
                    ("DEC-2", "订正 DEC-1：TP-1 顺序为：（TC-2、TC-1）。"),
                )
            ),
            vocab.RULE_DEC_PATTERN,
            "DEC-2",
            "model_decisions[1].decision",
            "第 1 项",
        )

        # 撤销链：被订正目标、被撤销目标与撤销条目自身都不报。
        self.assertEqual(
            run_decisions(
                docs_with(
                    ("DEC-1", wrong),
                    ("DEC-2", "撤销 DEC-1：TP-1 原约定作废，顺序为：（TC-2、TC-1）。"),
                    ("DEC-3", "撤销 DEC-2：TP-1 上一条撤销作废，顺序为：（TC-2、TC-1）。"),
                )
            ),
            [],
        )

        # 三段订正链：只有末端 DEC-3 检查并报错。
        self.assert_single(
            run_decisions(
                docs_with(
                    ("DEC-1", wrong),
                    ("DEC-2", "订正 DEC-1：TP-1 顺序为：（TC-1、TC-2）。"),
                    ("DEC-3", "订正 DEC-2：TP-1 顺序为：（TC-2、TC-1）。"),
                )
            ),
            vocab.RULE_DEC_PATTERN,
            "DEC-3",
            "model_decisions[2].decision",
            "第 1 项",
        )

        # 同目标多入边：DEC-4、DEC-5 都订正 DEC-1 且无锚点，均不报。
        self.assertEqual(
            run_decisions(
                docs_with(
                    ("DEC-1", wrong),
                    ("DEC-4", "订正 DEC-1：TP-1 顺序改为（TC-1、TC-2）。"),
                    ("DEC-5", "订正 DEC-1：TP-1 顺序改为（TC-2、TC-1）。"),
                )
            ),
            [],
        )

        # 有效末端都按锚点检查：DEC-6 含错顺序锚点报，DEC-7 无锚点跳过。
        self.assert_single(
            run_decisions(
                docs_with(
                    ("DEC-1", wrong),
                    ("DEC-4", "订正 DEC-1：TP-1 顺序改为（TC-1、TC-2）。"),
                    ("DEC-5", "订正 DEC-1：TP-1 顺序改为（TC-2、TC-1）。"),
                    ("DEC-6", "订正 DEC-1：TP-1 顺序为：（TC-2、TC-1）。"),
                    ("DEC-7", "订正 DEC-1：TP-1 顺序改为（TC-1、TC-2）。"),
                )
            ),
            vocab.RULE_DEC_PATTERN,
            "DEC-6",
            "model_decisions[3].decision",
            "第 1 项",
        )


    def test_huge_digit_decisions_do_not_crash(self):
        huge = "9" * 5000

        def with_decision(text):
            return changed(
                lambda data: data[F_DECISION]["model_decisions"][0].__setitem__(
                    "decision", text
                )
            )

        # 第 1 条三种区间句式的超长数字：跳过，不崩，不误报。
        for text in (
            "共 3 条用例，TC-1 至 TC-" + huge,
            "TC-1 至 TC-" + huge + " 共 3 条",
            "DATA-1 至 DATA-" + huge + " 共 3 条",
        ):
            self.assertEqual(run_decisions(with_decision(text)), [], text)

        # 第 2 条 TP 号、单项 TC 与区间 TC 的超长数字：静默跳过。
        for text in (
            "TP-" + huge + " 顺序为：甲（TC-1、TC-2）。",
            "TP-1 顺序为：甲（TC-" + huge + "）。",
            "TP-1 顺序为：甲（TC-1 至 TC-" + huge + "）。",
        ):
            self.assertEqual(run_decisions(with_decision(text)), [], text)

        # ordered_tc_refs 中的超长 TC 数字：跳过。
        data = with_decision("TP-1 顺序为：甲（TC-1、TC-2）。")
        data[F_PROC]["procedures"][0]["ordered_tc_refs"] = ["TC-" + huge]
        self.assertEqual(run_decisions(data), [])

        # 订正链里超长数字的条目 id：不崩，正常条目照查。
        data = minimal_docs()
        data[F_DECISION]["model_decisions"] = [
            make_model_dec("DEC-" + huge, "订正 DEC-1：原约定作废"),
            make_model_dec("DEC-1", "TP-1 顺序为：甲（TC-1、TC-2）。"),
        ]
        self.assertEqual(run_decisions(data), [])


class AppendOnlyTests(DecisionsTestBase):
    def append_only_base(self):
        data = minimal_docs()
        data[F_DECISION]["model_decisions"].append(
            make_model_dec(
                "DEC-2", "按执行顺序编排规程", step="第 2 步", source="从测试项推的"
            )
        )
        data[F_DECISION]["user_decisions"].append(
            make_user_dec("DEC-3", "用户确认本轮测试范围")
        )
        return data

    def run_append_only(self, mutate, base=None):
        base = copy.deepcopy(self.append_only_base() if base is None else base)
        root, sha = git_repo_with(base)
        self.addCleanup(shutil.rmtree, str(root), ignore_errors=True)
        baseline = decisions._baseline_model_decisions(root, sha)
        changed_data = copy.deepcopy(base)
        mutate(changed_data)
        (root / F_DECISION).write_text(
            json.dumps(changed_data[F_DECISION], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return issues_from(root, baseline)

    def test_append_only_requires_base_and_passes_unchanged(self):
        root, sha = git_repo_with(self.append_only_base())
        self.addCleanup(shutil.rmtree, str(root), ignore_errors=True)
        baseline = decisions._baseline_model_decisions(root, sha)
        self.assertIsInstance(baseline, list)
        self.assertEqual([d["id"] for d in baseline], ["DEC-1", "DEC-2"])

        self.assertEqual(issues_from(root, baseline), [])
        # 不给基线不跑 B27。
        self.assertEqual(issues_from(root, None), [])

    def test_append_only_reports_missing_and_changed_fields(self):
        # 删除旧条目。
        def delete_dec2(data):
            data[F_DECISION]["model_decisions"] = [
                d
                for d in data[F_DECISION]["model_decisions"]
                if d["id"] != "DEC-2"
            ]

        message = self.assert_single(
            self.run_append_only(delete_dec2),
            vocab.RULE_APPEND_ONLY,
            "DEC-2",
            "model_decisions",
            "DEC-2",
            "不能删除",
        )
        self.assertIn("不见了", message)

        # 改一个字段。
        def change_decision(data):
            data[F_DECISION]["model_decisions"][0]["decision"] += "。"

        message = self.assert_single(
            self.run_append_only(change_decision),
            vocab.RULE_APPEND_ONLY,
            "DEC-1",
            "model_decisions[0]",
            "字段：decision",
            "被改动",
        )
        self.assertIn("订正 DEC-<n>：", message)

        # 字符串内容变： "1" → "1.0"。
        base = self.append_only_base()
        base[F_DECISION]["model_decisions"][0]["rationale"] = "1"
        self.assert_single(
            self.run_append_only(
                lambda data: data[F_DECISION]["model_decisions"][0].__setitem__(
                    "rationale", "1.0"
                ),
                base=base,
            ),
            vocab.RULE_APPEND_ONLY,
            "DEC-1",
            "model_decisions[0]",
            "字段：rationale",
        )

        # 类型严格：true → 1 报改动了。
        base = self.append_only_base()
        base[F_DECISION]["model_decisions"][0]["rationale"] = True
        self.assert_single(
            self.run_append_only(
                lambda data: data[F_DECISION]["model_decisions"][0].__setitem__(
                    "rationale", 1
                ),
                base=base,
            ),
            vocab.RULE_APPEND_ONLY,
            "DEC-1",
            "model_decisions[0]",
            "字段：rationale",
        )

        # 类型严格：1 → 1.0 报改动了。
        base = self.append_only_base()
        base[F_DECISION]["model_decisions"][0]["rationale"] = 1
        self.assert_single(
            self.run_append_only(
                lambda data: data[F_DECISION]["model_decisions"][0].__setitem__(
                    "rationale", 1.0
                ),
                base=base,
            ),
            vocab.RULE_APPEND_ONLY,
            "DEC-1",
            "model_decisions[0]",
            "字段：rationale",
        )

        # 新增一条 model_decisions 允许。
        def add_new(data):
            data[F_DECISION]["model_decisions"].append(
                make_model_dec("DEC-4", "新增一条决策记录说明")
            )

        self.assertEqual(self.run_append_only(add_new), [])

        # 修改 user_decisions 允许。
        def change_user(data):
            data[F_DECISION]["user_decisions"][0]["decision"] = (
                "用户确认最新测试范围"
            )

        self.assertEqual(self.run_append_only(change_user), [])

        # 同时改两个字段，一条 issue 列出两字段名（按六键顺序）。
        def change_two(data):
            entry = data[F_DECISION]["model_decisions"][0]
            entry["decision"] += "。"
            entry["rationale"] += "。"

        self.assert_single(
            self.run_append_only(change_two),
            vocab.RULE_APPEND_ONLY,
            "DEC-1",
            "model_decisions[0]",
            "字段：decision、rationale",
        )


class BaselineTests(DecisionsTestBase):
    def test_baseline_empty_tree_and_missing_file_pass(self):
        files = minimal_docs()
        del files[F_DECISION]
        root, sha = git_repo_with(files)
        self.addCleanup(shutil.rmtree, str(root), ignore_errors=True)

        self.assertIsNone(decisions._baseline_model_decisions(root, sha))
        self.assertIsNone(decisions._baseline_model_decisions(root, EMPTY_TREE))

        write_docs(root, minimal_docs())
        self.assertEqual(issues_from(root, None), [])

    def test_baseline_errors_raise_input_error(self):
        root, sha = git_repo_with(minimal_docs())
        self.addCleanup(shutil.rmtree, str(root), ignore_errors=True)

        with self.assertRaises(loader.InputError) as ctx:
            decisions._baseline_model_decisions(root, "deadbeefdeadbeef")
        self.assertEqual(
            str(ctx.exception),
            "读不了基线：deadbeefdeadbeef（读不到提交）",
        )

        # 基线对象不是 commit/tree（如路径指向 blob）。
        blob_spec = f"{sha}:{F_DECISION}"
        with self.assertRaises(loader.InputError) as ctx:
            decisions._read_baseline_json(root, F_DECISION, blob_spec)
        self.assertEqual(
            str(ctx.exception),
            f"读不了基线：{blob_spec}（不是提交或树）",
        )

        non_git = Path(tempfile.mkdtemp(prefix="tcd-dec-nongit-"))
        self.addCleanup(shutil.rmtree, str(non_git), ignore_errors=True)
        with self.assertRaises(loader.InputError) as ctx:
            decisions._baseline_model_decisions(non_git, "HEAD")
        self.assertEqual(
            str(ctx.exception),
            "读不了基线：HEAD（不是 git 仓库或读不到提交）",
        )

        for bad_revision in ("", "-x", "--help"):
            with self.assertRaises(loader.InputError) as ctx:
                decisions._read_baseline_json(root, F_DECISION, bad_revision)
            self.assertEqual(
                str(ctx.exception), f"读不了基线：{bad_revision}"
            )

        # 基线提交里的 Decision Basis.json 是坏 JSON。
        bad_root, _ = git_repo_with(minimal_docs())
        self.addCleanup(shutil.rmtree, str(bad_root), ignore_errors=True)
        (bad_root / F_DECISION).write_text("{not json", encoding="utf-8")
        bad_sha = git_commit_all(bad_root, "bad json")
        try:
            json.loads("{not json")
        except ValueError as parse_exc:
            expected_parse_message = str(parse_exc)
        with self.assertRaises(loader.InputError) as ctx:
            decisions._baseline_model_decisions(bad_root, bad_sha)
        self.assertEqual(
            str(ctx.exception),
            f"基线的 {F_DECISION} 不是合法 JSON：{expected_parse_message}",
        )

        # 基线提交里的 Decision Basis.json 不是 UTF-8。
        utf_root, _ = git_repo_with(minimal_docs())
        self.addCleanup(shutil.rmtree, str(utf_root), ignore_errors=True)
        (utf_root / F_DECISION).write_bytes(b"\xff\xfe\x00bad")
        utf_sha = git_commit_all(utf_root, "bad utf8")
        with self.assertRaises(loader.InputError) as ctx:
            decisions._baseline_model_decisions(utf_root, utf_sha)
        self.assertEqual(
            str(ctx.exception), f"基线的 {F_DECISION} 不是 UTF-8"
        )

        # cat-file -e 认为文件存在但 show 失败：读不了基线文件。
        replies = [
            mock.Mock(
                returncode=0, stdout=str(root.resolve()).encode("utf-8")
            ),
            mock.Mock(returncode=0, stdout=b"commit"),
            mock.Mock(returncode=0, stdout=b""),
            mock.Mock(returncode=1, stdout=b""),
        ]
        with mock.patch("subprocess.run", side_effect=replies):
            with self.assertRaises(loader.InputError) as ctx:
                decisions._read_baseline_json(root, F_DECISION, sha)
        self.assertEqual(
            str(ctx.exception), f"读不了基线文件：{F_DECISION}"
        )

        # 基线 model_decisions 的结构不对。
        def baseline_docs(decision_doc):
            return {F_DECISION: decision_doc}

        def baseline_error(decision_doc):
            doc_root, doc_sha = git_repo_with(baseline_docs(decision_doc))
            self.addCleanup(shutil.rmtree, str(doc_root), ignore_errors=True)
            with self.assertRaises(loader.InputError) as error:
                decisions._baseline_model_decisions(doc_root, doc_sha)
            return str(error.exception)

        self.assertEqual(
            baseline_error([]),
            "基线 Decision Basis.json 的 model_decisions 结构不对",
        )
        self.assertEqual(
            baseline_error({"user_decisions": [], "model_decisions": "x"}),
            "基线 Decision Basis.json 的 model_decisions 结构不对",
        )
        self.assertEqual(
            baseline_error(
                {"user_decisions": [], "model_decisions": [{"step": "第 1 步"}]}
            ),
            "基线 Decision Basis.json 的 model_decisions 条目缺字符串 id",
        )
        self.assertEqual(
            baseline_error(
                {"user_decisions": [], "model_decisions": [{"id": 1}]}
            ),
            "基线 Decision Basis.json 的 model_decisions 条目缺字符串 id",
        )
        self.assertEqual(
            baseline_error(
                {
                    "user_decisions": [],
                    "model_decisions": [{"id": "DEC-1"}, {"id": "DEC-1"}],
                }
            ),
            "基线 Decision Basis.json 的 model_decisions 有重复 id：DEC-1",
        )

        # git 启动失败（OSError）转 InputError。
        with mock.patch(
            "subprocess.run", side_effect=FileNotFoundError("git")
        ):
            with self.assertRaises(loader.InputError) as ctx:
                decisions._read_baseline_json(root, F_DECISION, sha)
        self.assertEqual(str(ctx.exception), f"读不了基线：{sha}（git）")


if __name__ == "__main__":
    unittest.main()
