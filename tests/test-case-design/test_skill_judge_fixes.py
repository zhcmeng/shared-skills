#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""阶段 7（skill-judge 审查后修复）新增回归测试。

覆盖：
- A（#14）：ref_numbers 前导词边界、B5 边界口径与 issue 的 B 水位不跳号；
- B（#1②）：7 类内部引用数组元素纯编号机械检查与 trace_refs 不受影响；
- D（#8）：复审口径对照附表不列 S 内 TC 且 reconcile 按 S 对账通过；
- E（#15）：prep-review 组 8 有基线时 brief 直列本轮新增/修改 DEC 清单；
- F（#2）：复审 rereview-brief.md 内附判据点名全部附件表且可正常对账。

    python tests/test-case-design/test_skill_judge_fixes.py
"""

import contextlib
import copy
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent / "plugin" / "skills" / "test-case-design"
SCRIPTS = SKILL / "scripts"
CHECK_DOCS_PY = SCRIPTS / "check_docs.py"
sys.path.insert(0, str(SCRIPTS))

import check_docs  # noqa: E402
from tcd import loader, prepare, report, review, rereview, vocab  # noqa: E402
from tcd.checks import _rules  # noqa: E402

EXAMPLE_DIR = SKILL / "references" / "example"

F_MODEL = loader.FILE_MODEL
F_CASE = loader.FILE_CASE
F_PROC = loader.FILE_PROC
F_DATA = loader.FILE_DATA
F_ENV = loader.FILE_ENV
F_DECISION = loader.FILE_DECISION


def example_docs() -> dict:
    """从 references/example/ 读取六份示例 JSON（每次返回深拷贝）。"""
    docs = {
        name: json.loads((EXAMPLE_DIR / name).read_text(encoding="utf-8"))
        for name in loader.SIX_FILES
    }
    return copy.deepcopy(docs)


def minimal_docs() -> dict:
    """双 TC 最小合法夹具：默认 check_docs.py 退 0 且 ordered_tc_refs=[TC-1, TC-2]。"""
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
                        "variant": "全状态",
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
                        },
                        {
                            "id": "T2",
                            "from": "已支付",
                            "event": "支付",
                            "guard": "",
                            "to": "已支付",
                            "action": "记录重复支付",
                            "valid": True,
                        },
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
                    "english_name": "order_waiting",
                    "description": "待支付状态是订单支付流转的起点",
                    "technique": "状态转移测试",
                    "variant": "全状态",
                    "trace_refs": [{"tm_ref": "TM-1", "element_ids": ["待支付"]}],
                    "infeasible_reason": "",
                },
                {
                    "id": "TCOV-2",
                    "english_name": "order_paid",
                    "description": "支付后订单进入已支付状态",
                    "technique": "状态转移测试",
                    "variant": "全状态",
                    "trace_refs": [{"tm_ref": "TM-1", "element_ids": ["已支付"]}],
                    "infeasible_reason": "",
                },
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
                },
                {
                    "id": "TC-2",
                    "english_name": "order_pay_repeat",
                    "goal": "验证已支付后重复支付的处理",
                    "preconditions": "订单处于已支付状态",
                    "input": "再次提交支付请求",
                    "expected": "提示订单已支付不重复扣款",
                    "assertion_layer": "落在输出上",
                    "data_refs": [],
                    "env_refs": [],
                    "pre_tc_refs": ["TC-1"],
                },
            ],
            "common_preconditions": "",
            "coverage_map": [
                {"tcov": "TCOV-1", "tc_refs": ["TC-1"]},
                {"tcov": "TCOV-2", "tc_refs": ["TC-2"]},
            ],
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
                    "ordered_tc_refs": ["TC-1", "TC-2"],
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


def write_json_docs(root: Path, docs: dict) -> None:
    root.mkdir(parents=True, exist_ok=True)
    for name in loader.SIX_FILES:
        (root / name).write_text(
            json.dumps(docs[name], ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
    cfg = root / "numbering.json"
    if not cfg.exists():
        cfg.write_bytes((SKILL / "numbering.json").read_bytes())


def run_check_cli(root: Path, *extra: str) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, "-X", "utf8", str(CHECK_DOCS_PY), str(root), *extra],
        capture_output=True,
        encoding="utf-8",
    )
    return proc.returncode, proc.stdout + proc.stderr


def run_inproc(func, *args, **kwargs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = func(*args, **kwargs)
    return code, buf.getvalue()


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
    )


def init_git_repo(repo: Path, base_docs: dict, head_docs: dict) -> str:
    repo.mkdir(parents=True)
    git(repo, "init")
    git(repo, "config", "user.name", "tcd-test")
    git(repo, "config", "user.email", "tcd-test@example.com")
    write_json_docs(repo, base_docs)
    git(repo, "add", ".")
    git(repo, "commit", "--allow-empty", "-m", "base")
    base_sha = git(repo, "rev-parse", "HEAD").stdout.decode("utf-8").strip()
    write_json_docs(repo, head_docs)
    git(repo, "add", ".")
    git(repo, "commit", "--allow-empty", "-m", "head")
    return base_sha


class RefNumberBoundaryTests(unittest.TestCase):
    """A（#14）：编号提取词边界、B5 与 B 水位。"""

    def test_ref_numbers_word_boundary_and_spans(self):
        self.assertEqual(loader.ref_numbers("DTC-50", "TC-"), set())
        self.assertEqual(loader.ref_numbers("BTC-100", "TC-"), set())
        self.assertEqual(loader.ref_numbers("CODEC-12", "DEC-"), set())
        self.assertEqual(loader.ref_numbers("_TC-9", "TC-"), set())
        self.assertEqual(loader.ref_numbers("2TC-8", "TC-"), set())
        self.assertEqual(loader.ref_numbers("见TC-12", "TC-"), {12})
        self.assertEqual(loader.ref_numbers("（TC-5）", "TC-"), {5})
        self.assertEqual(loader.ref_numbers("见TC-5后", "TC-"), {5})
        self.assertEqual(loader.ref_numbers("TC-5", "TC-"), {5})
        self.assertEqual(loader.ref_numbers("TC-50", "TC-"), {50})
        self.assertEqual(
            loader.ref_numbers("TC-1 至 TC-3", "TC-"), {1, 2, 3}
        )
        self.assertEqual(loader.ref_numbers("见TC-1~TC-3", "TC-"), {1, 2, 3})
        self.assertEqual(loader.ref_numbers("TC-1～TC-2", "TC-"), {1, 2})
        # 带字母前缀的区间不把左端 TC-1 或展开数字算入
        left_span = loader.ref_numbers("XTC-1~3", "TC-")
        self.assertEqual(left_span, set())
        mixed = loader.ref_numbers("XTC-1~TC-3", "TC-")
        self.assertNotIn(1, mixed)
        self.assertNotIn(2, mixed)

    def test_b5_ignores_dtc_btc_codec_but_flags_real_ref(self):
        docs = minimal_docs()
        docs[F_CASE]["cases"][0]["input"] = (
            "参考 DTC-50、BTC-100 与 CODEC-12，对照见TC-1 与 TC-2"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json_docs(root, docs)
            code, out = run_check_cli(root)
            self.assertEqual(code, 0, out)

            docs[F_CASE]["cases"][0]["input"] = "补充见TC-88 的对照说明"
            write_json_docs(root, docs)
            code, out = run_check_cli(root)
            self.assertEqual(code, 1, out)
            self.assertIn("TC-88", out)

    def test_decision_dtc50_does_not_raise_b_watermark_on_issue(self):
        num_script = (
            SKILL.parent / "numbering-manager" / "scripts" / "numbering.py"
        )
        default_cfg = SKILL / "numbering.json"

        def run_num(*args):
            proc = subprocess.run(
                [sys.executable, str(num_script), *args],
                capture_output=True, text=True, encoding="utf-8",
            )
            return proc.returncode, proc.stdout

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = minimal_docs()
            docs[F_DECISION]["model_decisions"][0]["decision"] = (
                "对齐 DTC-50、BTC-100、CODEC-12 的外部约定编号，不动 TC"
            )
            write_json_docs(root, docs)
            code, out = run_num(
                "issue", str(root), "TC-", "--count", "1",
                "--config", str(default_cfg), "--json",
            )
            self.assertEqual(code, 0, out)
            self.assertEqual(json.loads(out)["numbers"], ["TC-3"])

            code, out = run_num(
                "overview", str(root),
                "--config", str(default_cfg), "--json",
            )
            self.assertEqual(code, 0, out)
            tc_row = next(
                r for r in json.loads(out)["series"] if r["prefix"] == "TC-"
            )
            self.assertEqual((tc_row["max_defined"], tc_row["next"]), (2, 3))

            # 合法中文前导引用仍抬高 B 水位
            docs[F_DECISION]["model_decisions"][0]["decision"] += "，补做见TC-7"
            write_json_docs(root, docs)
            code, out = run_num(
                "issue", str(root), "TC-", "--count", "1",
                "--config", str(default_cfg), "--json",
            )
            self.assertEqual(code, 0, out)
            self.assertEqual(json.loads(out)["numbers"], ["TC-8"])

    def test_rules_text_mentions_ref_boundary_and_array_formats(self):
        text = _rules.rules_text()
        self.assertIn("前缀前不得紧邻 ASCII", text)
        self.assertIn("`TC-5` 不匹配 `TC-50`", text)
        self.assertIn("7 类内部引用数组元素", text)
        self.assertIn("元素=纯 TC-<正整数> 编号", text)
        # 编号常量值保持不变
        self.assertEqual(vocab.RULE_DANGLING_REF, "B5")
        self.assertEqual(vocab.RULE_ENGLISH_NAME, "B7")
        self.assertEqual(vocab.RULE_EMPTY_TEXT, "B8")
        self.assertEqual(vocab.RULE_APPEND_ONLY, "B27")
        self.assertEqual(vocab.RULE_ID_FORMAT, "B28")
        self.assertEqual(vocab.RULE_COVERAGE_LAYER1, "B51")
        self.assertEqual(vocab.RULE_TC_COVERAGE, "B52")
        self.assertEqual(vocab.RULE_PROCEDURE_ORDER, "B53")


class RefArrayElementFormatTests(unittest.TestCase):
    """B（#1②）：7 类内部引用数组元素须为纯对应前缀编号。"""

    def test_valid_ordered_tc_refs_pass_and_action_text_exit_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = minimal_docs()
            docs[F_PROC]["procedures"][0]["ordered_tc_refs"] = ["TC-1", "TC-2"]
            write_json_docs(root, docs)
            code, out = run_check_cli(root)
            self.assertEqual(code, 0, out)

            docs[F_PROC]["procedures"][0]["ordered_tc_refs"].append(
                "先执行准备动作"
            )
            write_json_docs(root, docs)
            json_report = root.parent / (root.name + "-report.json")
            code, out = run_check_cli(
                root, "--json-report", str(json_report)
            )
            self.assertEqual(code, 1, out)
            self.assertNotEqual(code, 2)
            self.assertIn("procedures[0].ordered_tc_refs[2]", out)
            self.assertIn("先执行准备动作", out)
            self.assertIn("纯编号", out)
            self.assertIn("TC-", out)
            self.assertIn(vocab.RULE_ID_FORMAT, out)

            payload = json.loads(json_report.read_text(encoding="utf-8"))
            errs = [
                issue for issue in payload["issues"]
                if issue["level"] == "err"
                and "ordered_tc_refs" in issue["field"]
                and "先执行准备动作" in issue["message"]
            ]
            self.assertTrue(errs, payload)
            self.assertTrue(all(i["rule"] == "B28" for i in errs))
            self.assertNotIn("Traceback", out)
            json_report.unlink(missing_ok=True)

    def test_all_seven_ref_arrays_enforced_and_trace_refs_untouched(self):
        cases = [
            ("model_trace", 0, "tm_refs", "先做模型追踪", "TM-"),
            ("cases", 0, "pre_tc_refs", "先跑前置用例", "TC-"),
            ("coverage_map", 0, "tc_refs", "TCOV-1", "TC-"),
            ("procedures", 0, "ordered_tc_refs", "TC-0", "TC-"),
            ("procedures", 0, "pre_tp_refs", "上一个规程", "TP-"),
            ("cases", 0, "data_refs", "DATA-1 规格正文", "DATA-"),
            ("procedures", 0, "env_refs", "环境 ENV-1 就绪", "ENV-"),
        ]
        for container, idx, field, bad_value, prefix in cases:
            with self.subTest(field=field, bad=bad_value):
                docs = minimal_docs()
                docs[F_PROC]["procedures"][0]["pre_tp_refs"] = []
                arr = docs[{"cases": F_CASE, "procedures": F_PROC,
                            "coverage_map": F_CASE,
                            "model_trace": F_MODEL}[container]][container]
                arr[idx][field].append(bad_value)
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    write_json_docs(root, docs)
                    code, out = run_check_cli(root)
                    self.assertEqual(code, 1, out)
                    self.assertNotIn("Traceback", out)
                    self.assertIn(bad_value, out)
                    self.assertIn(prefix, out)
                    self.assertIn(f".{field}[", out)

        # trace_refs 本身（指向模型的 tm_ref / element_ids 结构）不套用本次 7 字段格式错
        docs = minimal_docs()
        docs[F_CASE]["coverage_items"][0]["trace_refs"][0]["element_ids"] = [
            "待支付"
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json_docs(root, docs)
            code, out = run_check_cli(root)
            self.assertEqual(code, 0, out)


class RereviewScopeOverlapTests(unittest.TestCase):
    """D（#8）：附表纯对照不列 S 内 TC，reconcile 按 S 对账通过。"""

    def test_neighbor_tc_in_scope_not_listed_as_pure_reference(self):
        base = minimal_docs()
        # 扩展为 TP-1 排 TC-1、TC-2，TP-2 排 TC-3（独立规程不共享 pre_tc_refs）
        tc3 = copy.deepcopy(base[F_CASE]["cases"][1])
        tc3["id"] = "TC-3"
        tc3["english_name"] = "order_pay_extra"
        tc3["pre_tc_refs"] = []
        tc3["input"] = "参考 --dry-run 提交请求"
        tc3["preconditions"] = "订单处于已支付状态"
        base[F_CASE]["cases"].append(tc3)
        # 原 TC-2 也带 --dry-run 旗标，使三者旗标交集一致
        base[F_CASE]["cases"][0]["input"] = "提交请求 --dry-run 甲"
        base[F_CASE]["cases"][1]["input"] = "提交请求 --dry-run 乙"
        base[F_CASE]["cases"][1]["pre_tc_refs"] = []
        tp2 = copy.deepcopy(base[F_PROC]["procedures"][0])
        tp2["id"] = "TP-2"
        tp2["english_name"] = "order_pay_proc_two"
        tp2["ordered_tc_refs"] = ["TC-3"]
        tp2["pre_tp_refs"] = []
        base[F_PROC]["procedures"].append(tp2)
        # 覆盖映射让 TC-3 也有挂载
        base[F_CASE]["coverage_map"].append(
            {"tcov": "TCOV-2", "tc_refs": ["TC-3"]}
        )

        head = copy.deepcopy(base)
        head[F_CASE]["cases"][0]["input"] = "提交请求 --dry-run 甲改"

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = tmp_path / "repo"
            base_sha = init_git_repo(repo, base, head)
            out_dir = tmp_path / "out"
            out_dir.mkdir()
            (out_dir / vocab.RULES_TXT).write_text("规则\n", encoding="utf-8")
            (out_dir / vocab.FINDINGS_MD).write_text("无\n", encoding="utf-8")
            (out_dir / vocab.FIX_NOTES_MD).write_text("无\n", encoding="utf-8")
            basis = tmp_path / "basis.md"
            basis.write_text("测试依据\n", encoding="utf-8")

            request = rereview.PrepRereviewRequest(
                root=repo,
                out_dir=out_dir,
                base=base_sha,
                basis=(basis,),
            )
            material = rereview._build_material(request)
            scope_set = set(material.scope)
            # TC-2 与 TC-1 相邻且经一跳进 S；TC-3 不在 S 内
            self.assertIn("TC-1", scope_set)
            self.assertIn("TC-2", scope_set)
            self.assertNotIn("TC-3", scope_set)

            brief_text = rereview._render_brief(material)
            scope_section = review_section_by_heading(
                brief_text, vocab.REREVIEW_SCOPE_SECTION
            )
            compare_headers = [
                line for line in scope_section.splitlines()
                if line.startswith("#### 对照 ")
            ]
            compared_ids = {
                line[len("#### 对照 "):].strip() for line in compare_headers
            }
            # TC-3 满足旗标交集条件且在附表内；TC-2 虽满足旗标但在 S 中不进附表
            self.assertIn("TC-3", compared_ids)
            self.assertNotIn("TC-2", compared_ids)
            self.assertFalse(compared_ids & scope_set, compared_ids & scope_set)

            brief_path = out_dir / vocab.REREVIEW_BRIEF_MD
            brief_path.write_text(brief_text, encoding="utf-8", newline="\n")
            report_path = out_dir / vocab.REPORT_REREVIEW_MD
            checked_body = "\n".join(material.scope) or vocab.EMPTY_LIST_MARK
            report_path.write_text(
                f"判据核对通过\n\n{vocab.CHECKED_HEADING}\n{checked_body}\n",
                encoding="utf-8",
                newline="\n",
            )
            code, out = run_inproc(
                review.cmd_reconcile,
                out_dir,
                brief=brief_path,
                report_path=report_path,
            )
            self.assertEqual(code, 0, out)
            self.assertIn("对账通过。", out)


def review_section_by_heading(text: str, heading: str) -> str:
    lines = text.splitlines()
    start = lines.index(heading) + 1
    stop = len(lines)
    for index in range(start, len(lines)):
        if lines[index].startswith("## "):
            stop = index
            break
    return "\n".join(lines[start:stop])


class Group8BaselineDecListTests(unittest.TestCase):
    """E（#15）：prep-review 组 8 有基线时 brief 列出 DEC 编号清单。"""

    def _run_prep(self, tmp: Path, docs: dict, baseline_payload: dict):
        root = tmp / "prod"
        write_json_docs(root, docs)
        out = tmp / "out"
        out.mkdir(parents=True)
        (out / vocab.RULES_TXT).write_text("规则\n", encoding="utf-8")
        basis = tmp / "basis.md"
        basis.write_text("依据文本\n", encoding="utf-8")
        mech = tmp / "mech.json"
        mech.write_text(
            json.dumps({"issues": []}, ensure_ascii=False), encoding="utf-8"
        )
        diff_path = tmp / "baseline-diff.json"
        diff_path.write_text(
            json.dumps(baseline_payload, ensure_ascii=False),
            encoding="utf-8",
        )
        request = prepare.PrepReviewRequest(
            root=root,
            out_dir=out,
            basis=(basis,),
            sources=(),
            user_summary=None,
            mech_report=mech,
            baseline_diff=diff_path,
        )
        code, stdout = run_inproc(prepare.cmd_prep_review, request)
        self.assertEqual(code, 0, stdout)
        text = (out / vocab.BRIEF_MD_TEMPLATE.format(8)).read_text(
            encoding="utf-8"
        )
        return _sub_section(text, "### baseline_diff 与 DEC 变更清单")

    def test_baseline_lists_added_model_and_changed_user_decs(self):
        docs = example_docs()
        dec_doc = docs[F_DECISION]
        # 新增两条 model_decisions，修改一条既有 model_decision 与 DEC-1（user）
        max_n = max(
            int(d["id"].split("-")[1])
            for d in dec_doc["user_decisions"] + dec_doc["model_decisions"]
        )
        id1, id2 = f"DEC-{max_n + 1}", f"DEC-{max_n + 2}"
        model_id = dec_doc["model_decisions"][0]["id"]
        user_id = dec_doc["user_decisions"][0]["id"]
        m1 = copy.deepcopy(dec_doc["model_decisions"][-1])
        m1["id"] = id1
        m1["decision"] = "补记本轮新增的模型决策一"
        m2 = copy.deepcopy(dec_doc["model_decisions"][-1])
        m2["id"] = id2
        m2["decision"] = "补记本轮新增的模型决策二"
        dec_doc["model_decisions"].extend([m1, m2])
        dec_doc["user_decisions"][0]["decision"] = "用户改定本轮只测主流程"

        baseline = {
            "base_rev": "abc1234567890",
            "empty_tree": False,
            "series": {
                "DEC": {
                    "added": [id1, id2],
                    "deleted": [],
                    "changed": [model_id, user_id],
                }
            },
        }
        with tempfile.TemporaryDirectory() as tmp:
            section = self._run_prep(Path(tmp), docs, baseline)
            self.assertIn(
                f"本轮新增 model_decisions 清单：{id1}、{id2}", section
            )
            changed_user_line = next(
                line for line in section.splitlines()
                if "本轮修改 user_decisions 清单：" in line
            )
            self.assertIn(f"本轮修改 user_decisions 清单：{user_id}", changed_user_line)
            self.assertNotIn(model_id, changed_user_line)
            self.assertIn("本轮新增/本轮修改的 DEC", section)
            self.assertIn("8.1-③a", section)
            self.assertIn("abc1234567890", section)
            self.assertIn("base_rev=abc1234567890", section)
            self.assertIn("empty_tree=false", section)
            self.assertIn("baseline-diff.json", section)
            self.assertIn("仅为基线以来累计差异", section)
            self.assertNotIn("清单见该文件，subagent 可按需只读核对", section)

    def test_baseline_empty_lists_write_wu(self):
        docs = example_docs()
        baseline = {
            "base_rev": "abc123",
            "empty_tree": False,
            "series": {"DEC": {"added": [], "deleted": [], "changed": []}},
        }
        with tempfile.TemporaryDirectory() as tmp:
            section = self._run_prep(Path(tmp), docs, baseline)
            self.assertIn("本轮新增 model_decisions 清单：无", section)
            self.assertIn("本轮修改 user_decisions 清单：无", section)


def _sub_section(text: str, heading: str) -> str:
    lines = text.splitlines()
    start = lines.index(heading) + 1
    stop = len(lines)
    for index in range(start, len(lines)):
        if lines[index].startswith("### ") or lines[index].startswith("## "):
            stop = index
            break
    return "\n".join(lines[start:stop])


class RereviewBriefAttachmentsTests(unittest.TestCase):
    """F（#2）：复审 brief 内附判据点名全部附件表且位置与对账正确。"""

    def test_rereview_brief_contains_all_criteria_named_tables(self):
        base = example_docs()
        head = example_docs()
        # 只改 TC-1 的 expected（S 内 TC 少，不触发降级三触发器）
        head[F_CASE]["cases"][0]["expected"] += "，且屏幕文字完整可读"

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = tmp_path / "repo"
            base_sha = init_git_repo(repo, base, head)
            out = tmp_path / "review-out"
            out.mkdir()
            (out / vocab.RULES_TXT).write_text("规则文本\n", encoding="utf-8")
            (out / vocab.FINDINGS_MD).write_text("无\n", encoding="utf-8")
            (out / vocab.FIX_NOTES_MD).write_text("修复说明\n", encoding="utf-8")
            basis = tmp_path / "basis.md"
            basis.write_text("测试依据文本\n", encoding="utf-8")
            summary = tmp_path / "summary.md"
            summary.write_text("用户指定重点核对限额与口令流程\n", encoding="utf-8")

            request = rereview.PrepRereviewRequest(
                root=repo,
                out_dir=out,
                base=base_sha,
                basis=(basis,),
                user_summary=summary,
            )
            code, stdout = run_inproc(rereview.cmd_prep_rereview, request)
            self.assertEqual(code, 0, stdout)

            brief_path = out / vocab.REREVIEW_BRIEF_MD
            raw = brief_path.read_bytes()
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"))
            self.assertNotIn(b"\r\n", raw)
            self.assertTrue(raw.endswith(b"\n"))
            self.assertFalse(raw.endswith(b"\n\n"))
            brief = raw.decode("utf-8")

            # 位置铁律：判据附件节在应审键清单二级标题之前，且不影响 S 键解析
            lines = brief.splitlines()
            attach_heading = vocab.REREVIEW_ATTACHMENTS_SECTION
            self.assertIn(attach_heading, lines)
            self.assertLess(
                lines.index(attach_heading),
                lines.index(vocab.BRIEF_KEYS_HEADING),
            )

            expected_keys = review._read_expected_keys(brief)
            self.assertTrue(expected_keys, "S 应非空以便验证对账")

            attach_section = review_section_by_heading(brief, attach_heading)
            required_tokens = [
                "判据引用名：",
                "有档位三门模型选档对照表",
                "有档位模型选档对照表",
                "选档 DEC 订正链末端文本",
                "风险定级与选档 DEC（订正链末端）",
                "全方案技术组合结构表",
                "展开对照",
                "模型元素与 trace_refs 对照",
                "TP-TC 汇总表",
                "`TP-TC` 汇总表",
                "host_tps",
                "g7-tp-tc-context",
                "direct_successors",
                "### TP 直接后继与后继首条前置表",
                "首条 preconditions=",
                "`g7-data-reset-pairs` 后继对照表",
                "紧邻下一条 TC：id=",
                "`g7-data-env-ref-diff` 差集表与原分句",
                "M_DATA - R_DATA",
                "原分句",
                "订正链末端对照表",
                "反向提及索引",
                "DEC 文本互提反向索引",
                "第 0 步 DEC",
                "ENV 清单",
                "本轮新增/本轮修改的 DEC",
                "本轮新增 model_decisions 清单：",
                "本轮修改 user_decisions 清单：",
                "### 全部 DEC 原文对照",
                "g7-pre-ref-candidates",
                "### 用户输入摘要",
                "用户指定重点核对限额与口令流程",
            ]
            for token in required_tokens:
                self.assertIn(token, attach_section, msg=token)

            # 每张 ### 附表标题紧挨的下一行都是「判据引用名：」
            attach_lines = attach_section.splitlines()
            sub_heads = [
                i for i, line in enumerate(attach_lines)
                if line.startswith("### ")
            ]
            self.assertGreaterEqual(len(sub_heads), 15)
            for idx in sub_heads:
                self.assertTrue(
                    attach_lines[idx + 1].startswith("判据引用名："),
                    msg=attach_lines[idx] + " 下一行=" + attach_lines[idx + 1],
                )

            # 工具硬边界说明已写明 brief 给定材料含内附附件表、不翻旧轮 brief-N.md
            criteria_section = review_section_by_heading(
                brief, vocab.REREVIEW_CRITERIA_SECTION
            )
            self.assertIn("判据附件对照表", criteria_section)
            self.assertIn("brief-N.md", criteria_section)

            # 本轮新增/修改 DEC 清单在复审中也按 FIX_BASE 给出（此处无 DEC diff 写「无」）
            self.assertIn("本轮新增 model_decisions 清单：无", attach_section)

            # reconcile 按 S 对账通过
            checked_body = "\n".join(expected_keys)
            report_path = out / vocab.REPORT_REREVIEW_MD
            report_path.write_text(
                f"判据核对通过\n\n{vocab.CHECKED_HEADING}\n{checked_body}\n",
                encoding="utf-8",
                newline="\n",
            )
            code, out_text = run_inproc(
                review.cmd_reconcile,
                out,
                brief=brief_path,
                report_path=report_path,
            )
            self.assertEqual(code, 0, out_text)
            self.assertIn("对账通过。", out_text)

            # 确定性：同输入再渲染一次文本完全一致
            material = rereview._build_material(request)
            self.assertEqual(rereview._render_brief(material), brief)


if __name__ == "__main__":
    unittest.main()
