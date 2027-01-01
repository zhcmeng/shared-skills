#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tcd.review（reconcile 对账、报告固定块解析与表 A 聚合）的测试。

    python tests/test-case-design/test_review.py
"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from tcd import loader, report, review, vocab  # noqa: E402

NON_BMP = chr(0x1F600)
PASS_TEXT = "判据核对通过"


def write_file(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def make_checked(keys):
    body = "\n".join(keys) if keys else vocab.EMPTY_LIST_MARK
    return f"{PASS_TEXT}\n\n{vocab.CHECKED_HEADING}\n{body}\n"


def make_brief(keys):
    body = "\n".join(keys) if keys else vocab.EMPTY_LIST_MARK
    return f"# brief\n\n{vocab.BRIEF_KEYS_HEADING}\n{body}\n\n## 材料\n"


def make_out(tmp: Path) -> Path:
    out = tmp / "out"
    out.mkdir()
    for n in range(1, 9):
        write_file(out / vocab.BRIEF_MD_TEMPLATE.format(n), make_brief([f"TC-{n}"]))
        write_file(out / vocab.REPORT_MD_TEMPLATE.format(n), make_checked([f"TC-{n}"]))
    return out


def make_block(criterion, item, coverage="", field="", problem="", fix="", related=""):
    return "\n".join([
        f"- 判据：{criterion}",
        f"- 条目：{item}",
        f"- 覆盖项：{coverage}",
        f"- 字段：{field}",
        f"- 问题与依据：{problem}",
        f"- 改法要点：{fix}",
        f"- 关联条目：{related}",
    ])


def run_reconcile(out_dir, brief=None, report_path=None):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = review.cmd_reconcile(out_dir, brief=brief, report_path=report_path)
    return code, buf.getvalue()


def run_aggregate(out_dir):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = review.cmd_aggregate_reports(out_dir)
    return code, buf.getvalue()


def section_text(text: str, heading: str, level2_only: bool = False) -> str:
    """取 heading 行之后到下一个同级（或更高级）标题之前的正文。"""
    lines = text.splitlines()
    begin = lines.index(heading)
    stop = len(lines)
    for index in range(begin + 1, len(lines)):
        line = lines[index]
        if line.startswith("## ") or (not level2_only and line.startswith("### ")):
            stop = index
            break
    return "\n".join(lines[begin + 1:stop])


class ReviewModuleTests(unittest.TestCase):
    def test_input_error_is_private_exception(self):
        self.assertTrue(issubclass(review._InputError, Exception))
        self.assertFalse(issubclass(review._InputError, loader.InputError))


class ReconcileTests(unittest.TestCase):
    def test_reconcile_full_pass_exit_0(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            code, text = run_reconcile(out)
            self.assertEqual(code, report.EXIT_OK)
            for n in range(1, 9):
                self.assertIn(f"组 {n}：通过（应审 1 键）", text)
            self.assertIn("对账通过。", text)
            self.assertNotIn("对账未通过", text)

    def test_reconcile_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            r3 = out / vocab.REPORT_MD_TEMPLATE.format(3)

            r3.unlink()
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn(f"组 3：未完成（缺报告：{r3.resolve()}）", text)
            self.assertIn("对账未通过：1 组未完成。", text)
            self.assertIn("组 1：通过（应审 1 键）", text)

            write_file(r3, PASS_TEXT + "\n")
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn("报告缺", text)
            self.assertIn(
                f"组 3：未完成（报告缺「{vocab.CHECKED_HEADING}」：{r3.resolve()}）",
                text,
            )

            write_file(r3, make_checked(["TC-30"]))
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn("组 3：未完成（应审 1，已核对 1，缺审 1：TC-3；多报 1：TC-30）", text)

            write_file(r3, PASS_TEXT + "\n\n" + vocab.CHECKED_HEADING + "\n- TC-3\n")
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn("缺审 1：TC-3", text)
            self.assertIn("多报 1：- TC-3", text)

            r3.write_bytes(b"\xff\xfe\x00bad")
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn(
                f"组 3：未完成（报告读不了或不是 UTF-8：{r3.resolve()}）",
                text,
            )
            self.assertNotIn("reconcile 输入错误", text)
            self.assertIn("组 1：通过（应审 1 键）", text)
            self.assertIn("对账未通过：1 组未完成。", text)

            write_file(
                r3,
                PASS_TEXT
                + "\n\n"
                + vocab.CHECKED_HEADING
                + "\nTC-3\n\n"
                + vocab.CHECKED_HEADING
                + "\nTC-3\n",
            )
            code, text = run_reconcile(out)
            self.assertEqual(code, 2)
            self.assertIn("reconcile 输入错误", text)

    def test_reconcile_non_utf8_report_exit_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            r1 = out / vocab.REPORT_MD_TEMPLATE.format(1)
            r1.write_bytes(b"\xff\xfe\xfa\x80")
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn(
                f"组 1：未完成（报告读不了或不是 UTF-8：{r1.resolve()}）",
                text,
            )
            self.assertNotIn("reconcile 输入错误", text)
            for n in range(2, 9):
                self.assertIn(f"组 {n}：通过（应审 1 键）", text)
            self.assertIn("对账未通过：1 组未完成。", text)

            # GBK 编码的中文报告不是合法 UTF-8，同样归未完成退 1
            r2 = out / vocab.REPORT_MD_TEMPLATE.format(2)
            r2.write_bytes(
                ("测试报告\n" + PASS_TEXT + "\n\n" + vocab.CHECKED_HEADING + "\nTC-2\n").encode(
                    "gbk"
                )
            )
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn("组 1：未完成（报告读不了或不是 UTF-8", text)
            self.assertIn(
                f"组 2：未完成（报告读不了或不是 UTF-8：{r2.resolve()}）",
                text,
            )
            self.assertIn("对账未通过：2 组未完成。", text)

    def test_reconcile_single_pair_unreadable_report_exit_1(self):
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            brief = write_file(tmp_path / "brief-r.md", make_brief(["TC-9"]))
            report_path = tmp_path / "report-r.md"
            report_path.write_bytes(b"\xff\xfe\x81\x80")
            code, text = run_reconcile(
                tmp_path, brief=brief, report_path=report_path
            )
            self.assertEqual(code, 1)
            self.assertIn(
                f"对账：未完成（报告读不了或不是 UTF-8：{report_path.resolve()}）",
                text,
            )
            self.assertIn("对账未通过。", text)
            self.assertNotIn("reconcile 输入错误", text)

            # 报告存在但读取抛 OSError：同样归未完成退 1，其余组照常处理
            out = make_out(tmp_path)
            r4 = out / vocab.REPORT_MD_TEMPLATE.format(4)
            orig_read_text = Path.read_text

            def fake_read_text(self_path, *args, **kwargs):
                if self_path == r4:
                    raise PermissionError("mock 拒绝读取报告")
                return orig_read_text(self_path, *args, **kwargs)

            with mock.patch.object(Path, "read_text", fake_read_text):
                code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn(
                f"组 4：未完成（报告读不了或不是 UTF-8：{r4.resolve()}）",
                text,
            )
            self.assertIn("组 1：通过（应审 1 键）", text)
            self.assertNotIn("reconcile 输入错误", text)

            # brief 非 UTF-8 / 读不了仍属输入错误退 2
            bad_brief = tmp_path / "bad-brief.md"
            bad_brief.write_bytes(b"\xff\xfe")
            code, text = run_reconcile(
                tmp_path, brief=bad_brief, report_path=report_path
            )
            self.assertEqual(code, 2)
            self.assertIn("reconcile 输入错误", text)

    def test_aggregate_non_utf8_report_precheck_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            r1 = out / vocab.REPORT_MD_TEMPLATE.format(1)
            r1.write_bytes(b"\xff\xfe\xfa\x80")
            write_file(out / vocab.TABLE_A_MD, "旧表\n")
            code, text = run_aggregate(out)
            self.assertEqual(code, 2)
            self.assertIn("8 组尚未全部通过对账，未生成表 A", text)
            self.assertIn("报告读不了或不是 UTF-8", text)
            self.assertEqual(
                (out / vocab.TABLE_A_MD).read_text(encoding="utf-8"), "旧表\n"
            )

    def test_reconcile_empty_and_pair_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            # 空应审集合配空报告段（只有标题无内容）-> 0
            write_file(out / vocab.BRIEF_MD_TEMPLATE.format(5), make_brief([]))
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(5),
                PASS_TEXT + "\n\n" + vocab.CHECKED_HEADING + "\n",
            )
            code, text = run_reconcile(out)
            self.assertEqual(code, 0)
            self.assertIn("组 5：通过（应审 0 键）", text)
            self.assertIn("对账通过。", text)

            # 空应审集合配非空已核对 -> 1（多报），组状态含 应审 0
            write_file(out / vocab.REPORT_MD_TEMPLATE.format(5), make_checked(["TC-1"]))
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn("组 5：未完成（应审 0，已核对 1，缺审 0：（无）；多报 1：TC-1）", text)

            # 恢复组 5 正常状态，后续只改组 6
            write_file(out / vocab.BRIEF_MD_TEMPLATE.format(5), make_brief(["TC-5"]))
            write_file(out / vocab.REPORT_MD_TEMPLATE.format(5), make_checked(["TC-5"]))

            # 组 6 对键
            write_file(
                out / vocab.BRIEF_MD_TEMPLATE.format(6), make_brief(["TC-1|TCOV-1"])
            )
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(6), make_checked(["TC-1|TCOV-1"])
            )
            code, text = run_reconcile(out)
            self.assertEqual(code, 0)
            self.assertIn("组 6：通过（应审 1 键）", text)

            # 组 6 只写 TC-1 与 TCOV-1 两行 -> 缺审对键、多报两键
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(6), make_checked(["TC-1", "TCOV-1"])
            )
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn("缺审 1：TC-1|TCOV-1", text)
            self.assertIn("多报 2：TC-1，TCOV-1", text)

            # 恢复组 6 正常状态，后续只改组 7
            write_file(out / vocab.BRIEF_MD_TEMPLATE.format(6), make_brief(["TC-6"]))
            write_file(out / vocab.REPORT_MD_TEMPLATE.format(6), make_checked(["TC-6"]))

            # TC-1 与 TC-10 不互相满足
            write_file(out / vocab.BRIEF_MD_TEMPLATE.format(7), make_brief(["TC-10"]))
            write_file(out / vocab.REPORT_MD_TEMPLATE.format(7), make_checked(["TC-1"]))
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn("缺审 1：TC-10", text)
            self.assertIn("多报 1：TC-1", text)
            write_file(out / vocab.BRIEF_MD_TEMPLATE.format(7), make_brief(["TC-1"]))
            write_file(out / vocab.REPORT_MD_TEMPLATE.format(7), make_checked(["TC-10"]))
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn("缺审 1：TC-1", text)
            self.assertIn("多报 1：TC-10", text)

    def test_reconcile_input_errors_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            (out / vocab.BRIEF_MD_TEMPLATE.format(2)).unlink()
            code, text = run_reconcile(out)
            self.assertEqual(code, 2)
            self.assertTrue("对账" in text or "用法" in text, text)

        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            write_file(
                out / vocab.BRIEF_MD_TEMPLATE.format(2), "# brief\n\n没有应审清单段\n"
            )
            code, text = run_reconcile(out)
            self.assertEqual(code, 2)
            self.assertTrue("对账" in text or "用法" in text, text)

        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            write_file(out / vocab.BRIEF_MD_TEMPLATE.format(2), make_brief(["BAD-1"]))
            code, text = run_reconcile(out)
            self.assertEqual(code, 2)
            self.assertTrue("对账" in text or "用法" in text, text)

        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            code, text = run_reconcile(Path(tmp) / "not-exist")
            self.assertEqual(code, 2)
            self.assertTrue("对账" in text or "用法" in text, text)

        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            code, text = run_reconcile(
                out, brief=out / vocab.BRIEF_MD_TEMPLATE.format(1)
            )
            self.assertEqual(code, 2)
            self.assertIn("用法", text)

        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            code, text = run_reconcile(
                out, report_path=out / vocab.REPORT_MD_TEMPLATE.format(1)
            )
            self.assertEqual(code, 2)
            self.assertIn("用法", text)

    def test_reconcile_single_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            brief = write_file(tmp_path / "brief-rereview.md", make_brief(["TC-9"]))
            report_path = write_file(
                tmp_path / "report-rereview.md", make_checked(["TC-9"])
            )
            # 同目录 8 组旧文件不是合法输入，但单对模式不得读取它们
            for n in range(1, 9):
                write_file(tmp_path / vocab.BRIEF_MD_TEMPLATE.format(n), "非法 brief 内容\n")
                write_file(tmp_path / vocab.REPORT_MD_TEMPLATE.format(n), "非法报告内容\n")

            code, text = run_reconcile(tmp_path, brief=brief, report_path=report_path)
            self.assertEqual(code, 0)
            self.assertIn("对账：通过（应审 1 键）", text)
            self.assertIn("对账通过。", text)
            self.assertNotIn("组 1：", text)

            missing = tmp_path / "report-missing.md"
            code, text = run_reconcile(tmp_path, brief=brief, report_path=missing)
            self.assertEqual(code, 1)
            self.assertIn(f"对账：未完成（缺报告：{missing.resolve()}）", text)
            self.assertIn("对账未通过。", text)

    def test_reconcile_state_not_parsed_from_message_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(1),
                make_checked(["TC-1", "PAYLOAD：通过（x"]),
            )
            code, text = run_reconcile(out)
            self.assertEqual(code, 1)
            self.assertIn("多报 1：PAYLOAD：通过（x", text)
            self.assertIn("对账未通过：1 组未完成。", text)
            self.assertNotIn("对账未通过：0 组未完成。", text)
            code, text = run_aggregate(out)
            self.assertEqual(code, 2)
            self.assertIn("8 组尚未全部通过对账", text)
            self.assertIn("组 1：未完成", text)
            self.assertNotIn("（未知）", text)


class ScanAndAggregateTests(unittest.TestCase):
    def test_read_expected_and_checked_keys(self):
        # brief 应审段：（无）空
        text = (
            f"# b\n\n{vocab.BRIEF_KEYS_HEADING}\n{vocab.EMPTY_LIST_MARK}\n\n"
            "## 其他\nTC-1\n"
        )
        self.assertEqual(review._read_expected_keys(text), [])

        # 重复键去重（保留首次出现顺序）
        text = f"{vocab.BRIEF_KEYS_HEADING}\nTC-2\nTC-1\nTC-2\n"
        self.assertEqual(review._read_expected_keys(text), ["TC-2", "TC-1"])

        # 组 6 对键
        text = f"{vocab.BRIEF_KEYS_HEADING}\nTC-1|TCOV-1\n"
        self.assertEqual(review._read_expected_keys(text), ["TC-1|TCOV-1"])

        # 标题后到下一个 ## 停止（brief）
        text = f"{vocab.BRIEF_KEYS_HEADING}\nTC-1\n\n## 材料\nBAD-1\n"
        self.assertEqual(review._read_expected_keys(text), ["TC-1"])

        # 允许行尾空白
        text = f"{vocab.BRIEF_KEYS_HEADING}  \nTC-1  \n"
        self.assertEqual(review._read_expected_keys(text), ["TC-1"])

        # 缺段、重复段、非法键 -> _InputError
        with self.assertRaises(review._InputError):
            review._read_expected_keys("# brief\n\n## 材料\nTC-1\n")
        with self.assertRaises(review._InputError):
            review._read_expected_keys(
                f"{vocab.BRIEF_KEYS_HEADING}\nTC-1\n{vocab.BRIEF_KEYS_HEADING}\nTC-1\n"
            )
        with self.assertRaises(review._InputError):
            review._read_expected_keys(f"{vocab.BRIEF_KEYS_HEADING}\nBAD-1\n")

        # 报告已核对段：读到文件末尾，不因后续 ## 停止
        checked = f"x\n{vocab.CHECKED_HEADING}\nTC-1\n## 后续\nTC-2\n"
        self.assertEqual(
            review._read_checked_keys(checked), ["TC-1", "## 后续", "TC-2"]
        )

        # 列表符号保留为键，重复键去重
        checked = f"{vocab.CHECKED_HEADING}\n- TC-1\n- TC-1\n"
        self.assertEqual(review._read_checked_keys(checked), ["- TC-1"])

        # （无）空、空段空
        self.assertEqual(
            review._read_checked_keys(f"{vocab.CHECKED_HEADING}\n{vocab.EMPTY_LIST_MARK}\n"),
            [],
        )
        self.assertEqual(
            review._read_checked_keys(f"{vocab.CHECKED_HEADING}\n"), []
        )

        # 缺段 -> None；重复标题 -> _InputError
        self.assertIsNone(review._read_checked_keys(PASS_TEXT + "\n"))
        with self.assertRaises(review._InputError):
            review._read_checked_keys(
                f"{vocab.CHECKED_HEADING}\nTC-1\n{vocab.CHECKED_HEADING}\nTC-1\n"
            )

    def test_scan_report_malformed_blocks(self):
        path = Path("report-1.md")
        full = make_block("1.1", "TC-1", "TCOV-1", "input", "问题原文", "改法原文", "TC-2")
        half = "\n".join([
            "- 判据: 1.2-a",
            "- 条目: TC-2",
            "- 覆盖项: ",
            "- 字段: ",
            "- 问题与依据: 半角问题",
            "- 改法要点: 半角改法",
            "- 关联条目: ",
        ])
        missing_fix = "\n".join([
            "- 判据：1.2-b",
            "- 条目：TC-3",
            "- 覆盖项：",
            "- 字段：input",
            "- 问题与依据：缺改法的块",
            "- 关联条目：TC-4",
        ])
        empty_criterion = "\n".join([
            "- 判据：",
            "- 条目：TC-5",
            "- 覆盖项：",
            "- 字段：",
            "- 问题与依据：空判据",
            "- 改法要点：改法",
            "- 关联条目：",
        ])
        bad_item = "\n".join([
            "- 判据：1.2-d",
            "- 条目：BAD",
            "- 覆盖项：",
            "- 字段：",
            "- 问题与依据：非法条目",
            "- 改法要点：改法",
            "- 关联条目：",
        ])
        pseudo = make_block("1.1", "TC-9", "", "", "伪块", "伪块", "")
        lines = [
            "# 报告标题",
            "",
            "前言第一行",
            "前言第二行",
            "",
            PASS_TEXT,
            "",
            *full.splitlines(),
            "",
            *half.splitlines(),
            "",
            *missing_fix.splitlines(),
            "",
            *empty_criterion.splitlines(),
            "",
            *bad_item.splitlines(),
            "",
            "- 判据：B2",
            "这一行是散文",
            "",
            vocab.CHECKED_HEADING,
            "TC-1",
            *pseudo.splitlines(),
        ]
        text = "\n".join(lines) + "\n"

        def line_of(first: str) -> int:
            return lines.index(first) + 1

        blocks, chunks = review._scan_report(text, 1, path)
        self.assertEqual([b.item for b in blocks], ["TC-1", "TC-2"])
        first = blocks[0]
        self.assertEqual(first.report_group, 1)
        self.assertEqual(first.report_path, path)
        self.assertEqual(first.line_no, line_of("- 判据：1.1"))
        self.assertEqual(first.criterion, "1.1")
        self.assertEqual(first.coverage, "TCOV-1")
        self.assertEqual(first.field, "input")
        self.assertEqual(first.problem, "问题原文")
        self.assertEqual(first.fix, "改法原文")
        self.assertEqual(first.related, "TC-2")
        second = blocks[1]
        self.assertEqual(second.criterion, "1.2-a")
        self.assertEqual(second.coverage, "")
        self.assertEqual(second.field, "")
        self.assertEqual(second.problem, "半角问题")
        self.assertEqual(second.fix, "半角改法")
        self.assertEqual(second.related, "")
        self.assertEqual(second.line_no, line_of("- 判据: 1.2-a"))

        self.assertEqual(len(chunks), 5)
        self.assertEqual(chunks[0].text, "前言第一行\n前言第二行")
        self.assertEqual(chunks[0].line_no, line_of("前言第一行"))
        self.assertEqual(chunks[1].text, missing_fix)
        self.assertEqual(chunks[1].line_no, line_of("- 判据：1.2-b"))
        self.assertEqual(chunks[2].text, empty_criterion)
        self.assertEqual(chunks[2].line_no, line_of("- 判据："))
        self.assertEqual(chunks[3].text, bad_item)
        self.assertEqual(chunks[3].line_no, line_of("- 判据：1.2-d"))
        self.assertEqual(chunks[4].text, "- 判据：B2\n这一行是散文")
        self.assertEqual(chunks[4].line_no, line_of("- 判据：B2"))
        for chunk in chunks:
            self.assertEqual(chunk.report_group, 1)
            self.assertEqual(chunk.report_path, path)
            self.assertNotIn(PASS_TEXT, chunk.text)
            self.assertNotIn("# 报告标题", chunk.text)
            self.assertNotIn("伪块", chunk.text)
            self.assertNotIn("TC-9", chunk.text)

    def test_scan_report_duplicate_label_on_one_line_is_unstructured(self):
        path = Path("report-1.md")
        block = "\n".join([
            "- 判据：1.1",
            "- 条目：TC-1",
            "- 覆盖项：",
            "- 字段：input",
            "- 问题与依据：前文 - 改法要点：混入",
            "- 改法要点：真正的改法",
            "- 关联条目：",
        ])
        text = (
            PASS_TEXT
            + "\n\n"
            + block
            + "\n\n"
            + vocab.CHECKED_HEADING
            + "\nTC-1\n"
        )
        blocks, chunks = review._scan_report(text, 1, path)
        self.assertEqual(blocks, [])
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].text, block)
        self.assertEqual(chunks[0].line_no, 3)

    def test_aggregate_precheck_fails_exit_2_no_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            write_file(out / vocab.REPORT_MD_TEMPLATE.format(4), make_checked(["TC-404"]))
            write_file(out / vocab.TABLE_A_MD, "旧表\n")
            code, text = run_aggregate(out)
            self.assertEqual(code, 2)
            self.assertIn("8 组尚未全部通过对账", text)
            self.assertEqual(
                (out / vocab.TABLE_A_MD).read_text(encoding="utf-8"), "旧表\n"
            )

        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            (out / vocab.BRIEF_MD_TEMPLATE.format(2)).unlink()
            write_file(out / vocab.TABLE_A_MD, "旧表\n")
            code, text = run_aggregate(out)
            self.assertEqual(code, 2)
            self.assertIn("8 组尚未全部通过对账", text)
            self.assertEqual(
                (out / vocab.TABLE_A_MD).read_text(encoding="utf-8"), "旧表\n"
            )

        with tempfile.TemporaryDirectory() as tmp:
            code, text = run_aggregate(Path(tmp) / "not-exist")
            self.assertEqual(code, 2)
            self.assertIn("aggregate-reports 输入错误", text)

    def test_table_a_aggregates_only_multi_group_items(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            r1 = (out / vocab.REPORT_MD_TEMPLATE.format(1)).resolve()
            r4 = (out / vocab.REPORT_MD_TEMPLATE.format(4)).resolve()
            r2 = (out / vocab.REPORT_MD_TEMPLATE.format(2)).resolve()
            r5 = (out / vocab.REPORT_MD_TEMPLATE.format(5)).resolve()

            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(1),
                "\n\n".join([
                    PASS_TEXT,
                    make_block("1.1", "TC-1", "", "input", "问题一", "改法一", "TC-2"),
                    make_block("1.1", "TC-2", "", "input", "仅组一问题", "仅组一改法", ""),
                    vocab.CHECKED_HEADING + "\nTC-1",
                ]) + "\n",
            )
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(4),
                "\n\n".join([
                    PASS_TEXT,
                    make_block("4.1", "TC-1", "", "expected", "问题二", "改法二", ""),
                    make_block("4.2", "TC-1", "", "input", "问题三", "改法三", "DEC-1"),
                    vocab.CHECKED_HEADING + "\nTC-4",
                ]) + "\n",
            )
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(2),
                "这行不是块\n\n" + vocab.CHECKED_HEADING + "\nTC-2\n",
            )
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(5),
                "\n".join([
                    "- 判据：5.1",
                    "- 条目：TM-1",
                    "- 覆盖项：",
                    "- 字段：",
                    "- 问题与依据：残缺问题",
                    "- 改法要点：残缺改法",
                ]) + "\n\n" + vocab.CHECKED_HEADING + "\nTC-5\n",
            )

            code, text = run_aggregate(out)
            self.assertEqual(code, 0)
            self.assertIn(f"表 A 已生成：{(out / vocab.TABLE_A_MD).resolve()}", text)
            self.assertIn("多组共指条目 1 个", text)
            self.assertIn("未结构化解析 2 条", text)
            table = (out / vocab.TABLE_A_MD).read_text(encoding="utf-8")

            self.assertIn("# 多组共指不符合聚合表（表 A）", table)
            self.assertIn(vocab.TABLE_A_NOTE, table)
            self.assertIn(
                "> 附注：某组未报某条目 ≠ 该组主张其合格。"
                "各组只写不符合项与已核对编号，未报不代表该组主张该条合格。",
                table,
            )
            self.assertIn("## 多组共指条目", table)
            self.assertIn("### TC-1", table)
            self.assertNotIn("### TC-2", table)
            self.assertIn("涉及组与判据编号：组 1（1.1）；组 4（4.1、4.2）", table)

            section = section_text(table, "### TC-1")
            block_lines = [line for line in section.splitlines() if line.startswith("- 组 ")]
            self.assertEqual(len(block_lines), 3)
            self.assertIn(
                f"- 组 1｜判据 1.1｜覆盖项 （空）｜字段 input｜问题与依据：问题一｜"
                f"改法要点：改法一｜关联条目 TC-2｜来源报告：{r1}",
                section,
            )
            self.assertIn(
                f"- 组 4｜判据 4.1｜覆盖项 （空）｜字段 expected｜问题与依据：问题二｜"
                f"改法要点：改法二｜关联条目 （空）｜来源报告：{r4}",
                section,
            )
            self.assertIn(
                f"- 组 4｜判据 4.2｜覆盖项 （空）｜字段 input｜问题与依据：问题三｜"
                f"改法要点：改法三｜关联条目 DEC-1｜来源报告：{r4}",
                section,
            )
            # 字段 expected 在前，两行字段 input 相邻在后（同字段按组号）
            self.assertIn("字段 expected", block_lines[0])
            self.assertIn("字段 input", block_lines[1])
            self.assertIn("组 1｜", block_lines[1])
            self.assertIn("字段 input", block_lines[2])
            self.assertIn("组 4｜判据 4.2", block_lines[2])
            for fragment in ("问题一", "问题二", "问题三", "关联条目 TC-2", "关联条目 DEC-1"):
                self.assertIn(fragment, table)

            unstructured = section_text(table, "## " + vocab.UNSTRUCTURED_LABEL, level2_only=True)
            self.assertIn(f"报告：{r5}（组 5，第 1 行起）", unstructured)
            self.assertIn("残缺问题", unstructured)
            self.assertIn(f"报告：{r2}（组 2，第 1 行起）", unstructured)
            self.assertIn("这行不是块", unstructured)
            self.assertIn("### 未结构化解析 1", unstructured)
            self.assertIn("### 未结构化解析 2", unstructured)
            self.assertNotIn(PASS_TEXT, unstructured)
            self.assertNotIn("TC-5", unstructured)
            self.assertNotIn("TC-2", unstructured)
            # 按报告组号排序：组 2 的散文在组 5 的残缺块之前
            self.assertLess(unstructured.index(str(r2)), unstructured.index(str(r5)))

    def test_table_a_no_multi_and_no_unstructured(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(1),
                "\n\n".join([
                    PASS_TEXT,
                    make_block("1.1", "TC-1", "", "input", "唯一问题", "唯一改法", ""),
                    vocab.CHECKED_HEADING + "\nTC-1",
                ]) + "\n",
            )
            code, text = run_aggregate(out)
            self.assertEqual(code, 0)
            self.assertIn("多组共指条目 0 个", text)
            self.assertIn("未结构化解析 0 条", text)
            table = (out / vocab.TABLE_A_MD).read_text(encoding="utf-8")
            self.assertIn("（无被 2 个及以上判据组同时判不符合的主条目）", table)
            self.assertNotIn("### TC-1", table)
            unstructured = section_text(
                table, "## " + vocab.UNSTRUCTURED_LABEL, level2_only=True
            )
            self.assertIn(vocab.EMPTY_LIST_MARK, unstructured)

    def test_table_a_safe_text_and_empty_field_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(1),
                "\n\n".join([
                    PASS_TEXT,
                    make_block("1.1", "TC-1", "", "", "问题" + NON_BMP, "改法一", ""),
                    vocab.CHECKED_HEADING + "\nTC-1",
                ]) + "\n",
            )
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(4),
                "\n\n".join([
                    PASS_TEXT,
                    make_block("4.1", "TC-1", "", "expected", "正常问题", "改法二", ""),
                    vocab.CHECKED_HEADING + "\nTC-4",
                ]) + "\n",
            )
            code, text = run_aggregate(out)
            self.assertEqual(code, 0)
            table = (out / vocab.TABLE_A_MD).read_text(encoding="utf-8")
            self.assertNotIn(NON_BMP, table)
            self.assertIn("<U+1F600>", table)
            section = section_text(table, "### TC-1")
            block_lines = [line for line in section.splitlines() if line.startswith("- 组 ")]
            self.assertEqual(len(block_lines), 2)
            self.assertIn("字段 expected", block_lines[0])
            self.assertIn("字段 （空）", block_lines[1])

    def test_table_a_unstructured_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            r1 = (out / vocab.REPORT_MD_TEMPLATE.format(1)).resolve()
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(1),
                "\n\n".join([
                    "前言行一\n前言行二",
                    PASS_TEXT,
                    make_block("1.1", "TC-1", "", "input", "问题", "改法", ""),
                    vocab.CHECKED_HEADING + "\nTC-1",
                ]) + "\n",
            )
            code, text = run_aggregate(out)
            self.assertEqual(code, 0)
            table = (out / vocab.TABLE_A_MD).read_text(encoding="utf-8")
            self.assertIn(f"报告：{r1}（组 1，第 1 行起）", table)
            self.assertIn("前言行一\n前言行二", table)
            self.assertIn("### 未结构化解析 1", table)

    def test_table_a_fence_longer_than_content_backticks(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_out(Path(tmp))
            prose = "前缀 ``` 三个反引号"
            write_file(
                out / vocab.REPORT_MD_TEMPLATE.format(1),
                prose + "\n\n" + vocab.CHECKED_HEADING + "\nTC-1\n",
            )
            code, text = run_aggregate(out)
            self.assertEqual(code, 0)
            table = (out / vocab.TABLE_A_MD).read_text(encoding="utf-8")
            self.assertIn("````\n" + prose + "\n````", table)


if __name__ == "__main__":
    unittest.main()
