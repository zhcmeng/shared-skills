#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test-case-design 机械检查的入口：参数解析、子命令分派、用法与退出码。"""

import sys
import tempfile
from pathlib import Path
from typing import Optional, Sequence

from tcd import checks, diff, numbering, prepare, report, rereview, review, vocab

USAGE = (
    """用法：
  check_docs.py <产出目录> [--legacy-keyword 词1 词2 ...] [--json-report <文件>] [--base <提交>]
  check_docs.py --rules
  check_docs.py issue <产出目录> <前缀> [--count <n>]
  check_docs.py overview <产出目录>
  check_docs.py names <产出目录> [--out <文件>]
  check_docs.py prep-review <产出目录> --out <临时材料目录> --basis <依据文件> [--src <路径>]... [--user-summary <文件>] [--mech-report <文件>] [--baseline-diff <文件>]
  check_docs.py reconcile --out <临时材料目录> [--brief <brief 文件> --report <报告文件>]
  check_docs.py aggregate-reports --out <临时材料目录>
退出码：0 成功；1 有机械错误；2 用法、输入或环境错误。
prep-review 退出码：0 成功；2 用法、输入、环境错误、机械检查未退 0 或规则文件缺失。
reconcile 退出码：0 全部应审键已核对；1 缺报告、报告读不了或不是 UTF-8、缺已核对段或应审与已核对不一致；2 用法、输入或环境错误（含 brief 缺失/读不了/缺应审段/段重复/键非法、报告不是文件或已核对段重复）。
aggregate-reports 退出码：0 表 A 已生成（未结构化解析只附注）；2 用法、输入、环境错误或 8 组未全部通过对账。
  check_docs.py diff <产出目录> --base <提交> [--head <提交或工作区>] --out <文件>
  check_docs.py prep-rereview <产出目录> --base <FIX_BASE> --out <临时材料目录> --basis <依据文件> [--basis <依据文件> ...] [--src <路径> ...] [--findings <文件>] [--fix-notes <文件>] [--user-summary <文件>]
diff 退出码：0 结构化差异已写出；2 用法、输入或环境错误（含基线/目标提交读不到或 JSON 解析失败）。
prep-rereview 退出码：0 已生成复审 brief 与对账清单；3 命中降级全量（输出 reroute_to_full: true 与命中原因，不生成复审 brief）；2 用法、输入或环境错误。
"""
    "复审降级阈值：S 内 TC 条数大于 "
    f"min({vocab.REROUTE_TC_LIMIT}, ceil({vocab.REROUTE_TC_RATIO} × "
    "当前 TC 总数)) 时转全量审核。\n"
)


def _usage_error(detail: Optional[str] = None) -> int:
    """打印可选的具体原因与 USAGE，返回用法错误退出码。"""
    if detail is not None:
        report.emit(detail)
    report.emit(USAGE)
    return report.EXIT_USAGE


def _run_issue(rest: list[str]) -> int:
    count: Optional[int] = None
    positional: list[str] = []
    index = 0
    while index < len(rest):
        token = rest[index]
        if token == "--count":
            if count is not None:
                return _usage_error("--count 只能出现一次。")
            if index + 1 >= len(rest):
                return _usage_error("--count 后面要跟一个整数。")
            try:
                count = int(rest[index + 1])
            except ValueError:
                return _usage_error(f"--count 要的是整数：{rest[index + 1]}")
            index += 2
            continue
        if token.startswith("-"):
            return _usage_error(f"不认识的参数：{token}")
        positional.append(token)
        index += 1
    if len(positional) != 2:
        return _usage_error("issue 需要恰好两个位置参数：<产出目录> <前缀>。")
    return numbering.cmd_issue(
        Path(positional[0]),
        positional[1],
        count if count is not None else 1,
    )


def _run_overview(rest: list[str]) -> int:
    positional: list[str] = []
    for token in rest:
        if token.startswith("-"):
            return _usage_error(f"不认识的参数：{token}")
        positional.append(token)
    if len(positional) != 1:
        return _usage_error("overview 需要恰好一个位置参数：<产出目录>。")
    return numbering.cmd_overview(Path(positional[0]))


def _run_names(rest: list[str]) -> int:
    out: Optional[Path] = None
    seen_out = False
    positional: list[str] = []
    index = 0
    while index < len(rest):
        token = rest[index]
        if token == "--out":
            if seen_out:
                return _usage_error("--out 只能出现一次。")
            if index + 1 >= len(rest):
                return _usage_error("--out 后面要跟一个文件路径。")
            out = Path(rest[index + 1])
            seen_out = True
            index += 2
            continue
        if token.startswith("-"):
            return _usage_error(f"不认识的参数：{token}")
        positional.append(token)
        index += 1
    if len(positional) != 1:
        return _usage_error("names 需要恰好一个位置参数：<产出目录>。")
    return numbering.cmd_names(Path(positional[0]), out)


def _run_check(rest: list[str]) -> int:
    root: Optional[Path] = None
    legacy: Optional[list[str]] = None
    legacy_seen = False
    json_report: Optional[Path] = None
    json_seen = False
    base: Optional[str] = None
    base_seen = False
    index = 0
    while index < len(rest):
        token = rest[index]
        if token == "--legacy-keyword":
            if legacy_seen:
                return _usage_error("--legacy-keyword 只能出现一次。")
            legacy_seen = True
            index += 1
            words: list[str] = []
            while index < len(rest) and not rest[index].startswith("-"):
                words.append(rest[index])
                index += 1
            if not words:
                return _usage_error(
                    "--legacy-keyword 后面至少要跟一个关键词。"
                )
            if any(word.strip() == "" for word in words):
                return _usage_error(
                    "--legacy-keyword 的关键词不能是空串或纯空白。"
                )
            legacy = list(dict.fromkeys(words))
            continue
        if token == "--json-report":
            if json_seen:
                return _usage_error("--json-report 只能出现一次。")
            if index + 1 >= len(rest):
                return _usage_error("--json-report 后面要跟一个文件路径。")
            json_report = Path(rest[index + 1])
            json_seen = True
            index += 2
            continue
        if token == "--base":
            if base_seen:
                return _usage_error("--base 只能出现一次。")
            if index + 1 >= len(rest):
                return _usage_error("--base 后面要跟一个提交号。")
            base = rest[index + 1]
            base_seen = True
            index += 2
            continue
        if token.startswith("-"):
            return _usage_error(f"不认识的参数：{token}")
        if root is not None:
            return _usage_error("默认检查需要恰好一个位置参数：<产出目录>。")
        root = Path(token)
        index += 1
    if root is None:
        return _usage_error("默认检查需要恰好一个位置参数：<产出目录>。")
    return checks.cmd_check(root, legacy, base, json_report)


def _run_prep_review(rest: list[str]) -> int:
    labels = {
        "--out": "临时材料目录",
        "--basis": "依据文件路径",
        "--src": "源码路径",
        "--user-summary": "用户输入摘要文件路径",
        "--mech-report": "机械报告文件路径",
        "--baseline-diff": "基线 diff 文件路径",
    }
    single_labels = {
        "--out", "--user-summary", "--mech-report", "--baseline-diff"
    }
    root: Optional[Path] = None
    out: Optional[Path] = None
    basis: list[Path] = []
    sources: list[Path] = []
    single: dict[str, Optional[Path]] = {
        "--user-summary": None,
        "--mech-report": None,
        "--baseline-diff": None,
    }
    index = 0
    while index < len(rest):
        token = rest[index]
        if token not in labels:
            if token.startswith("-"):
                return _usage_error(f"不认识的参数：{token}")
            if root is not None:
                return _usage_error(
                    "prep-review 需要恰好一个位置参数：<产出目录>。"
                )
            root = Path(token)
            index += 1
            continue
        if token in single_labels:
            already = (
                out is not None if token == "--out" else single[token] is not None
            )
            if already:
                return _usage_error(f"{token} 只能出现一次。")
        if index + 1 >= len(rest):
            return _usage_error(
                f"{token} 后面要跟一个{labels[token]}。"
            )
        value = rest[index + 1]
        if value == "":
            return _usage_error(f"{token} 不能是空串。")
        if token == "--out":
            out = Path(value)
        elif token == "--basis":
            basis.append(Path(value))
        elif token == "--src":
            sources.append(Path(value))
        else:
            single[token] = Path(value)
        index += 2
    if root is None:
        return _usage_error("prep-review 需要恰好一个位置参数：<产出目录>。")
    if out is None:
        return _usage_error("prep-review 需要 --out <临时材料目录>。")
    if not basis:
        return _usage_error("prep-review 至少需要一个 --basis <依据文件>。")

    temp_path: Optional[Path] = None
    try:
        mech_path = single["--mech-report"]
        if mech_path is None:
            handle = tempfile.NamedTemporaryFile(
                prefix="tcd-mech-", suffix=".json", delete=False
            )
            temp_path = Path(handle.name)
            handle.close()
            code = checks.cmd_check(root, None, None, temp_path)
            if code == report.EXIT_USAGE:
                return report.EXIT_USAGE
            if code != report.EXIT_OK:
                report.emit("机械检查未退 0，未生成审核材料。")
                return report.EXIT_USAGE
            mech_path = temp_path
        request = prepare.PrepReviewRequest(
            root=root,
            out_dir=out,
            basis=tuple(basis),
            sources=tuple(sources),
            user_summary=single["--user-summary"],
            mech_report=mech_path,
            baseline_diff=single["--baseline-diff"],
        )
        return prepare.cmd_prep_review(request)
    finally:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                pass


def _run_reconcile(rest: list[str]) -> int:
    out: Optional[Path] = None
    brief: Optional[Path] = None
    report_path: Optional[Path] = None
    seen_brief = False
    seen_report = False
    index = 0
    while index < len(rest):
        token = rest[index]
        if token in ("--out", "--brief", "--report"):
            if token == "--out":
                if out is not None:
                    return _usage_error("--out 只能出现一次。")
            elif token == "--brief":
                if seen_brief:
                    return _usage_error("--brief 只能出现一次。")
            else:
                if seen_report:
                    return _usage_error("--report 只能出现一次。")
            if index + 1 >= len(rest):
                if token == "--out":
                    return _usage_error(f"{token} 后面要跟一个目录路径。")
                return _usage_error(f"{token} 后面要跟一个文件路径。")
            value = rest[index + 1]
            if value == "":
                return _usage_error(f"{token} 不能是空串。")
            if token == "--out":
                out = Path(value)
            elif token == "--brief":
                seen_brief = True
                brief = Path(value)
            else:
                seen_report = True
                report_path = Path(value)
            index += 2
            continue
        if token.startswith("-"):
            return _usage_error(f"不认识的参数：{token}")
        return _usage_error(f"reconcile 不接受位置参数：{token}")
    if out is None:
        return _usage_error("reconcile 需要 --out <临时材料目录>。")
    if (brief is None) != (report_path is None):
        return _usage_error(
            "reconcile 的 --brief 与 --report 必须同时给出或同时不给出。"
        )
    return review.cmd_reconcile(out, brief, report_path)


def _run_aggregate_reports(rest: list[str]) -> int:
    out: Optional[Path] = None
    index = 0
    while index < len(rest):
        token = rest[index]
        if token == "--out":
            if out is not None:
                return _usage_error("--out 只能出现一次。")
            if index + 1 >= len(rest):
                return _usage_error("--out 后面要跟一个目录路径。")
            value = rest[index + 1]
            if value == "":
                return _usage_error("--out 不能是空串。")
            out = Path(value)
            index += 2
            continue
        if token.startswith("-"):
            return _usage_error(f"不认识的参数：{token}")
        return _usage_error(f"aggregate-reports 不接受位置参数：{token}")
    if out is None:
        return _usage_error("aggregate-reports 需要 --out <临时材料目录>。")
    return review.cmd_aggregate_reports(out)


def _run_diff(rest: list[str]) -> int:
    labels = {
        "--base": "提交",
        "--head": "提交或工作区",
        "--out": "文件",
    }
    root: Optional[Path] = None
    base: Optional[str] = None
    head: Optional[str] = None
    out: Optional[Path] = None
    index = 0
    while index < len(rest):
        token = rest[index]
        if token not in labels:
            if token.startswith("-"):
                return _usage_error(f"不认识的参数：{token}")
            if root is not None:
                return _usage_error(
                    "diff 需要恰好一个位置参数：<产出目录>。"
                )
            root = Path(token)
            index += 1
            continue
        if token == "--base":
            if base is not None:
                return _usage_error("--base 只能出现一次。")
        elif token == "--head":
            if head is not None:
                return _usage_error("--head 只能出现一次。")
        else:
            if out is not None:
                return _usage_error("--out 只能出现一次。")
        if index + 1 >= len(rest):
            return _usage_error(
                f"{token} 后面要跟一个{labels[token]}。"
            )
        value = rest[index + 1]
        if value == "":
            return _usage_error(f"{token} 不能是空串。")
        if token == "--base":
            base = value
        elif token == "--head":
            head = value
        else:
            out = Path(value)
        index += 2
    if root is None:
        return _usage_error("diff 需要恰好一个位置参数：<产出目录>。")
    if base is None:
        return _usage_error("diff 需要 --base <提交>。")
    if out is None:
        return _usage_error("diff 需要 --out <文件>。")
    return diff.cmd_diff(root, base, head, out)


def _run_prep_rereview(rest: list[str]) -> int:
    labels = {
        "--out": "临时材料目录",
        "--base": "提交号",
        "--basis": "依据文件路径",
        "--src": "源码路径",
        "--findings": "上轮不符合项文件路径",
        "--fix-notes": "修复说明文件路径",
        "--user-summary": "用户输入摘要文件路径",
    }
    single_labels = {
        "--out", "--base", "--findings", "--fix-notes", "--user-summary",
    }
    single: dict[str, Optional[str]] = {
        "--findings": None,
        "--fix-notes": None,
        "--user-summary": None,
    }
    root: Optional[Path] = None
    out: Optional[Path] = None
    base: Optional[str] = None
    basis: list[Path] = []
    sources: list[Path] = []
    index = 0
    while index < len(rest):
        token = rest[index]
        if token not in labels:
            if token.startswith("-"):
                return _usage_error(f"不认识的参数：{token}")
            if root is not None:
                return _usage_error(
                    "prep-rereview 需要恰好一个位置参数：<产出目录>。"
                )
            root = Path(token)
            index += 1
            continue
        if token in single_labels:
            if token == "--out":
                already = out is not None
            elif token == "--base":
                already = base is not None
            else:
                already = single[token] is not None
            if already:
                return _usage_error(f"{token} 只能出现一次。")
        if index + 1 >= len(rest):
            return _usage_error(
                f"{token} 后面要跟一个{labels[token]}。"
            )
        value = rest[index + 1]
        if value == "":
            return _usage_error(f"{token} 不能是空串。")
        if token == "--out":
            out = Path(value)
        elif token == "--base":
            base = value
        elif token == "--basis":
            basis.append(Path(value))
        elif token == "--src":
            sources.append(Path(value))
        else:
            single[token] = value
        index += 2
    if root is None:
        return _usage_error("prep-rereview 需要恰好一个位置参数：<产出目录>。")
    if base is None:
        return _usage_error("prep-rereview 需要 --base <FIX_BASE>。")
    if out is None:
        return _usage_error("prep-rereview 需要 --out <临时材料目录>。")
    if not basis:
        return _usage_error("prep-rereview 至少需要一个 --basis <依据文件>。")

    findings = single["--findings"]
    fix_notes = single["--fix-notes"]
    user_summary = single["--user-summary"]
    request = rereview.PrepRereviewRequest(
        root=root,
        out_dir=out,
        base=base,
        basis=tuple(basis),
        sources=tuple(sources),
        findings=Path(findings) if findings is not None else None,
        fix_notes=Path(fix_notes) if fix_notes is not None else None,
        user_summary=(
            Path(user_summary) if user_summary is not None else None
        ),
    )
    return rereview.cmd_prep_rereview(request)


def main(argv: Optional[Sequence[str]] = None) -> int:
    report.prefer_utf8(sys.stdout)
    report.prefer_utf8(sys.stderr)
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        report.emit(USAGE)
        return report.EXIT_USAGE
    if args[0] == "--rules":
        if len(args) > 1:
            return _usage_error("--rules 不接受其它参数。")
        return checks.cmd_rules()
    rest = args[1:]
    if args[0] == "issue":
        return _run_issue(rest)
    if args[0] == "overview":
        return _run_overview(rest)
    if args[0] == "names":
        return _run_names(rest)
    if args[0] == "prep-review":
        return _run_prep_review(rest)
    if args[0] == "reconcile":
        return _run_reconcile(rest)
    if args[0] == "aggregate-reports":
        return _run_aggregate_reports(rest)
    if args[0] == "diff":
        return _run_diff(rest)
    if args[0] == "prep-rereview":
        return _run_prep_rereview(rest)
    return _run_check(args)


if __name__ == "__main__":
    sys.exit(main())
