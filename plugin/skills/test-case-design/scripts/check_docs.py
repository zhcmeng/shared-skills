#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test-case-design 机械检查的入口：参数解析、子命令分派、用法与退出码。"""

import sys
from pathlib import Path
from typing import Optional, Sequence

from tcd import checks, numbering, report

USAGE = """用法：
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
reconcile 退出码：0 全部应审键已核对；1 缺报告、缺已核对段或应审与已核对不一致；2 用法、输入或环境错误。
aggregate-reports 退出码：0 表 A 已生成（未结构化解析只附注）；2 用法、输入、环境错误或 8 组未全部通过对账。
其余子命令在后续子阶段提供。
"""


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
    return _run_check(args)


if __name__ == "__main__":
    sys.exit(main())
