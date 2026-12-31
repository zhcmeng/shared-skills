#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test-case-design 机械检查的入口：参数解析、子命令分派、用法与退出码。"""

import sys
from pathlib import Path
from typing import Optional, Sequence

from tcd import numbering, report

USAGE = """用法：
  check_docs.py issue <产出目录> <前缀> [--count <n>]
  check_docs.py overview <产出目录>
  check_docs.py names <产出目录> [--out <文件>]
退出码：0 成功；2 用法、输入或环境错误。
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


def main(argv: Optional[Sequence[str]] = None) -> int:
    report.prefer_utf8(sys.stdout)
    report.prefer_utf8(sys.stderr)
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        report.emit(USAGE)
        return report.EXIT_USAGE
    rest = args[1:]
    if args[0] == "issue":
        return _run_issue(rest)
    if args[0] == "overview":
        return _run_overview(rest)
    if args[0] == "names":
        return _run_names(rest)
    report.emit(USAGE)
    return report.EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
