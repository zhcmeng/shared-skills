"""编号自管子命令：issue 取号、overview 水位总览、names 用例目录名。"""

import json
import re
from pathlib import Path
from typing import Any, Optional

from . import loader, report, vocab

_CONFIG_NAME = "numbering.json"

_TC_ID_RE = re.compile("^" + re.escape(vocab.PREFIX_TC) + r"([1-9]\d*)$")
_TP_ID_RE = re.compile("^" + re.escape(vocab.PREFIX_TP) + r"([1-9]\d*)$")


def _load_config(root: Path) -> list[str]:
    """读产出目录可选的 numbering.json，返回额外前缀列表；不合法抛 InputError。"""
    path = root / _CONFIG_NAME
    if not path.is_file():
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise loader.InputError(
            "读不了文件：numbering.json（读不到或不是 UTF-8）"
        )
    try:
        cfg = json.loads(text)
    except json.JSONDecodeError as exc:
        raise loader.InputError(f"numbering.json 不是合法 JSON：{exc}")
    if not isinstance(cfg, dict):
        raise loader.InputError("numbering.json 顶层必须是对象")
    unknown = sorted(set(cfg) - {vocab.EXTRA_SERIES_KEY})
    if unknown:
        raise loader.InputError("numbering.json 有未知键：" + "、".join(unknown))
    series = cfg.get(vocab.EXTRA_SERIES_KEY, [])
    if not isinstance(series, list) or not all(
        isinstance(item, str) for item in series
    ):
        raise loader.InputError(
            "numbering.json 的 extra_series 必须是字符串数组"
        )
    prefixes: list[str] = []
    for item in series:
        if not vocab.EXTRA_PREFIX_RE.fullmatch(item):
            raise loader.InputError(f"numbering.json 的前缀不合法：{item}")
        if item in vocab.BUILTIN_PREFIXES:
            raise loader.InputError(
                f"numbering.json 的前缀与内建前缀冲突：{item}"
            )
        if item in prefixes:
            raise loader.InputError(f"numbering.json 的前缀重复：{item}")
        prefixes.append(item)
    return prefixes


def _extra_prefix_a(docs: loader.Docs, prefix: str) -> int:
    """额外前缀的 A 水位：除 Decision Basis.json 外五份 JSON 全部字符串值。"""
    numbers: set[int] = set()
    for name in loader.SIX_FILES:
        if name == loader.FILE_DECISION:
            continue
        for text in loader.iter_strings(docs.raw(name)):
            numbers |= loader.ref_numbers(text, prefix)
    return max(numbers, default=0)


def _watermarks(
    docs: loader.Docs, prefix: str, extra_prefixes: list[str]
) -> tuple[int, Optional[int], int]:
    """返回 (A 水位, B 水位或 None, 有效水位)。"""
    if prefix == vocab.PREFIX_DEC:
        a = max(loader.json_reference_numbers(docs, prefix), default=0)
        return a, None, a
    if prefix in extra_prefixes:
        a = _extra_prefix_a(docs, prefix)
    else:
        a = max(loader.json_reference_numbers(docs, prefix), default=0)
    b = max(loader.decision_text_numbers(docs, prefix), default=0)
    return a, b, max(a, b)


def cmd_issue(root: Path, prefix: str, count: int) -> int:
    try:
        if (
            not isinstance(count, int)
            or isinstance(count, bool)
            or count < 1
        ):
            raise loader.InputError("--count 必须是正整数")
        root = Path(root)
        docs = loader.load(root, allow_missing=True)
        extra_prefixes = _load_config(root)
        available = list(vocab.BUILTIN_PREFIXES) + extra_prefixes
        if prefix not in available:
            message = (
                f"不认识的编号前缀：{prefix}（可用：{', '.join(available)}）"
            )
            if prefix + "-" in available:
                message += " 是不是漏了结尾的 -？"
            raise loader.InputError(message)
        _, _, effective = _watermarks(docs, prefix, extra_prefixes)
        for number in range(effective + 1, effective + count + 1):
            report.emit(f"{prefix}{number}")
        return report.EXIT_OK
    except loader.InputError as exc:
        report.emit(str(exc))
        return report.EXIT_USAGE


def cmd_overview(root: Path) -> int:
    try:
        root = Path(root)
        docs = loader.load(root, allow_missing=True)
        extra_prefixes = _load_config(root)
        lines = [
            f"产出目录：{root.resolve()}",
            "| 前缀 | A 水位 | B 水位 | 下一号 |",
            "|:---|:---|:---|:---|",
        ]
        for prefix in list(vocab.BUILTIN_PREFIXES) + extra_prefixes:
            a, b, effective = _watermarks(docs, prefix, extra_prefixes)
            b_text = "-" if b is None else str(b)
            lines.append(
                f"| {prefix} | {a} | {b_text} | {prefix}{effective + 1} |"
            )
        for line in lines:
            report.emit(line)
        return report.EXIT_OK
    except loader.InputError as exc:
        report.emit(str(exc))
        return report.EXIT_USAGE


def _collect_cases(cases: list[Any]) -> dict[int, str]:
    """校验用例并建 数字号 -> english_name 表。"""
    table: dict[int, str] = {}
    for index, item in enumerate(cases):
        if isinstance(item, dict) and isinstance(item.get("id"), str):
            label = item["id"]
        else:
            label = f"cases[{index}]"
        tc_id = item.get("id") if isinstance(item, dict) else None
        name = item.get("english_name") if isinstance(item, dict) else None
        match = _TC_ID_RE.fullmatch(tc_id) if isinstance(tc_id, str) else None
        if match is None or not isinstance(name, str) or name == "":
            raise loader.InputError(f"用例 {label} 缺合法 id 或 english_name")
        tc_num = int(match.group(1))
        if tc_num in table:
            raise loader.InputError(f"用例编号重复：{tc_id}")
        table[tc_num] = name
    return table


def _collect_procedures(
    procedures: list[Any], case_names: dict[int, str]
) -> list[tuple[str, int, str, list[tuple[int, str]]]]:
    """校验规程并按原顺序收集 (tp_ref, tp_num, executor, [(tc_num, name)])。"""
    collected: list[tuple[str, int, str, list[tuple[int, str]]]] = []
    seen: set[int] = set()
    for index, item in enumerate(procedures):
        if isinstance(item, dict) and isinstance(item.get("id"), str):
            label = item["id"]
        else:
            label = f"procedures[{index}]"
        tp_id = item.get("id") if isinstance(item, dict) else None
        executor = item.get("executor") if isinstance(item, dict) else None
        refs = (
            item.get("ordered_tc_refs") if isinstance(item, dict) else None
        )
        match = _TP_ID_RE.fullmatch(tp_id) if isinstance(tp_id, str) else None
        if (
            match is None
            or not isinstance(executor, str)
            or executor not in vocab.EXECUTORS
            or not isinstance(refs, list)
            or not all(isinstance(ref, str) for ref in refs)
        ):
            raise loader.InputError(
                f"{label} 的 id、executor 或 ordered_tc_refs 不合法"
            )
        tp_num = int(match.group(1))
        if tp_num in seen:
            raise loader.InputError(f"规程编号重复：{tp_id}")
        seen.add(tp_num)
        resolved: list[tuple[int, str]] = []
        for ref in refs:
            ref_match = _TC_ID_RE.fullmatch(ref)
            tc_num = int(ref_match.group(1)) if ref_match else None
            if tc_num is None or tc_num not in case_names:
                raise loader.InputError(f"{tp_id} 引用了未定义用例：{ref}")
            resolved.append((tc_num, case_names[tc_num]))
        collected.append((tp_id, tp_num, executor, resolved))
    return collected


def cmd_names(root: Path, out: Optional[Path]) -> int:
    try:
        root = Path(root)
        docs = loader.load(root, allow_missing=True)
        if not docs.present[loader.FILE_PROC]:
            raise loader.InputError(f"缺文件：{loader.FILE_PROC}")
        if not docs.present[loader.FILE_CASE]:
            raise loader.InputError(f"缺文件：{loader.FILE_CASE}")
        raw_proc = docs.raw(loader.FILE_PROC)
        procedures = (
            raw_proc.get("procedures") if isinstance(raw_proc, dict) else None
        )
        if not isinstance(procedures, list) or not all(
            isinstance(item, dict) for item in procedures
        ):
            raise loader.InputError(
                f"{loader.FILE_PROC} 的 procedures 结构不对"
            )
        raw_case = docs.raw(loader.FILE_CASE)
        cases = raw_case.get("cases") if isinstance(raw_case, dict) else None
        if not isinstance(cases, list):
            raise loader.InputError(f"{loader.FILE_CASE} 的 cases 结构不对")
        case_names = _collect_cases(cases)
        collected = _collect_procedures(procedures, case_names)
        width_base = 0
        for _, tp_num, _, resolved in collected:
            width_base = max(width_base, tp_num, len(resolved))
        width = max(2, len(str(width_base)))
        items = []
        for tp_id, tp_num, executor, resolved in collected:
            if executor == "脚本":
                dir_name: list[str] = []
            else:
                dir_name = [
                    f"tp{tp_num:0{width}d}-{pos:0{width}d}"
                    f"-{vocab.PREFIX_TC}{tc_num}-{name}"
                    for pos, (tc_num, name) in enumerate(resolved, start=1)
                ]
            items.append(
                {"tp_ref": tp_id, "executor": executor, "dir_name": dir_name}
            )
        if out is None:
            report.emit(json.dumps(items, ensure_ascii=False, indent=2) + "\n")
        else:
            try:
                report.write_json(out, items)
            except OSError as exc:
                raise loader.InputError(f"写不了文件：{out}（{exc}）")
        return report.EXIT_OK
    except loader.InputError as exc:
        report.emit(str(exc))
        return report.EXIT_USAGE
    except OSError as exc:
        report.emit(f"写不了文件：{out}（{exc}）")
        return report.EXIT_USAGE
