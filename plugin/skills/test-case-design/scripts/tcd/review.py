"""审核对账（reconcile）与报告固定块解析、表 A 聚合（aggregate-reports）。"""

import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from . import report, vocab

_PASS_TEXT = "判据核对通过"
_EMPTY_SLOT = "（空）"
_NO_MULTI_ITEMS = "（无被 2 个及以上判据组同时判不符合的主条目）"
_LEVEL2_PREFIX = "## "
_MD_HEADING_RE = re.compile(r"^#{1,6}\s")
_CODE_RUN_RE = re.compile(r"`+")
_RECONCILE_USAGE = (
    "用法：check_docs.py reconcile --out <临时材料目录> "
    "[--brief <brief 文件> --report <报告文件>]"
)

_LABEL_PATTERNS = tuple(
    re.compile(r"^- " + re.escape(label) + r"\s*[：:](.*)$")
    for label in vocab.REPORT_BLOCK_LABELS
)
_BLOCK_START_RE = re.compile(
    r"^- " + re.escape(vocab.REPORT_BLOCK_LABELS[0]) + r"\s*[：:]"
)
_BLOCK_LABEL_MARKER_RE = re.compile(
    r"- (?:"
    + "|".join(re.escape(label) for label in vocab.REPORT_BLOCK_LABELS)
    + r")\s*[：:]"
)


@dataclass(frozen=True)
class ParsedBlock:
    report_group: int
    report_path: Path
    line_no: int
    criterion: str
    item: str
    coverage: str
    field: str
    problem: str
    fix: str
    related: str


@dataclass(frozen=True)
class UnstructuredChunk:
    report_group: int
    report_path: Path
    line_no: int
    text: str


@dataclass(frozen=True)
class _PairOutcome:
    """一对 brief/报告的对账结果：行文本与是否通过。"""

    passed: bool
    line: str


class _InputError(Exception):
    """本模块私有的输入格式错误；由对账与聚合流程转成输入错误退 2。"""


def _single_key_re() -> re.Pattern[str]:
    """单键正则：由 vocab.BUILTIN_PREFIXES 派生，不含写死前缀。"""
    names = "|".join(re.escape(prefix[:-1]) for prefix in vocab.BUILTIN_PREFIXES)
    return re.compile(r"^(?:" + names + r")-[1-9]\d*$")


def _pair_key_re() -> re.Pattern[str]:
    """组 6 对键正则：由 TC 与 TCOV 前缀常量拼出。"""
    return re.compile(
        "^"
        + re.escape(vocab.PREFIX_TC)
        + r"[1-9]\d*\|"
        + re.escape(vocab.PREFIX_TCOV)
        + r"[1-9]\d*$"
    )


def _is_heading_line(line: str, heading: str) -> bool:
    """独立标题行：只允许行尾空白。"""
    return line.rstrip() == heading


def _read_expected_keys(text: str) -> list[str]:
    """解析 brief 的应审键段，返回有序去重键列表；缺失或非法抛 _InputError。"""
    lines = text.splitlines()
    indexes = [
        index
        for index, line in enumerate(lines)
        if _is_heading_line(line, vocab.BRIEF_KEYS_HEADING)
    ]
    if not indexes:
        raise _InputError("对账 brief 缺「" + vocab.BRIEF_KEYS_HEADING + "」段")
    if len(indexes) > 1:
        raise _InputError("对账 brief「" + vocab.BRIEF_KEYS_HEADING + "」段重复")
    start = indexes[0] + 1
    end = len(lines)
    for index in range(start, len(lines)):
        if lines[index].startswith(_LEVEL2_PREFIX):
            end = index
            break
    section = [line.strip() for line in lines[start:end] if line.strip()]
    if not section:
        return []
    if section == [vocab.EMPTY_LIST_MARK]:
        return []
    single = _single_key_re()
    pair = _pair_key_re()
    keys: list[str] = []
    seen: set[str] = set()
    for token in section:
        if not (single.match(token) or pair.match(token)):
            raise _InputError("对账 brief 应审键非法：" + token)
        if token not in seen:
            seen.add(token)
            keys.append(token)
    return keys


def _read_checked_keys(text: str) -> Optional[list[str]]:
    """解析报告已核对段；缺段返回 None，重复段抛 _InputError。"""
    lines = text.splitlines()
    indexes = [
        index
        for index, line in enumerate(lines)
        if _is_heading_line(line, vocab.CHECKED_HEADING)
    ]
    if not indexes:
        return None
    if len(indexes) > 1:
        raise _InputError("对账报告「" + vocab.CHECKED_HEADING + "」段重复")
    start = indexes[0] + 1
    section = [line.strip() for line in lines[start:] if line.strip()]
    if not section:
        return []
    if section == [vocab.EMPTY_LIST_MARK]:
        return []
    keys: list[str] = []
    seen: set[str] = set()
    for token in section:
        if token not in seen:
            seen.add(token)
            keys.append(token)
    return keys


def _join_keys(keys: list[str]) -> str:
    return "，".join(keys) if keys else vocab.EMPTY_LIST_MARK


def _input_line(message: str) -> str:
    return "reconcile 输入错误：" + message


def _load_expected_keys(path: Path) -> list[str]:
    if not path.exists():
        raise _InputError(f"对账 brief 不存在：{path}")
    if not path.is_file():
        raise _InputError(f"对账 brief 不是文件：{path}")
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise _InputError(f"对账 brief 读不了（读不到或不是 UTF-8）：{path}")
    try:
        return _read_expected_keys(text)
    except _InputError as exc:
        raise _InputError(f"{exc}：{path}")


def _default_pairs(out_dir: Path) -> list[tuple[int, Path, Path]]:
    return [
        (
            group,
            out_dir / vocab.BRIEF_MD_TEMPLATE.format(group),
            out_dir / vocab.REPORT_MD_TEMPLATE.format(group),
        )
        for group in range(1, vocab.GROUP_COUNT + 1)
    ]


def _reconcile_pairs(
    pairs: list[tuple[int, Path, Path]],
) -> tuple[list[_PairOutcome], bool]:
    """逐对核对 brief 应审键与报告已核对键。

    返回（逐对结果、是否存在输入错）；不打印。
    组号为 0 时表示单对模式（行首写「对账：」）。
    报告不存在、读不了或不是 UTF-8、缺已核对段、键不一致均记未完成；
    brief 缺失/读不了/段结构非法、报告不是文件或已核对段重复才属输入错。
    """
    outcomes: list[_PairOutcome] = []
    for group, brief_path, report_path in pairs:
        prefix = "对账：" if group == 0 else f"组 {group}："
        brief_path = Path(brief_path)
        report_path = Path(report_path)
        try:
            expected = _load_expected_keys(brief_path)
        except _InputError as exc:
            outcomes.append(_PairOutcome(False, _input_line(str(exc))))
            return outcomes, True

        resolved_report = report_path.resolve()
        if not report_path.exists():
            outcomes.append(
                _PairOutcome(
                    False, f"{prefix}未完成（缺报告：{resolved_report}）"
                )
            )
            continue
        if not report_path.is_file():
            outcomes.append(
                _PairOutcome(
                    False, _input_line(f"对账报告不是文件：{report_path}")
                )
            )
            return outcomes, True
        try:
            report_text = report_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            # 报告存在但读不了或不是 UTF-8 属该组/该对未完成（退 1），其余组照常处理。
            outcomes.append(
                _PairOutcome(
                    False,
                    f"{prefix}未完成（报告读不了或不是 UTF-8：{resolved_report}）",
                )
            )
            continue
        try:
            checked = _read_checked_keys(report_text)
        except _InputError as exc:
            outcomes.append(
                _PairOutcome(False, _input_line(f"{exc}：{report_path}"))
            )
            return outcomes, True
        if checked is None:
            outcomes.append(
                _PairOutcome(
                    False,
                    f"{prefix}未完成（报告缺「{vocab.CHECKED_HEADING}」："
                    f"{resolved_report}）",
                )
            )
            continue

        expected_set = set(expected)
        checked_set = set(checked)
        missing = sorted(expected_set - checked_set)
        extra = sorted(checked_set - expected_set)
        if missing or extra:
            outcomes.append(
                _PairOutcome(
                    False,
                    f"{prefix}未完成（应审 {len(expected_set)}，已核对 "
                    f"{len(checked_set)}，缺审 {len(missing)}："
                    f"{_join_keys(missing)}；多报 {len(extra)}："
                    f"{_join_keys(extra)}）",
                )
            )
        else:
            outcomes.append(
                _PairOutcome(
                    True, f"{prefix}通过（应审 {len(expected_set)} 键）"
                )
            )
    return outcomes, False


def cmd_reconcile(
    out_dir: Path,
    brief: Optional[Path] = None,
    report_path: Optional[Path] = None,
) -> int:
    """核对 8 组或给定的一对 brief/报告；返回 0/1/2。"""
    out_dir = Path(out_dir)
    if not out_dir.is_dir():
        report.emit(f"reconcile 输入错误：对账目录不存在或不是目录：{out_dir}")
        return report.EXIT_USAGE
    if (brief is None) != (report_path is None):
        report.emit("用法错误：--brief 与 --report 必须同时给出或同时不给出。")
        report.emit(_RECONCILE_USAGE)
        return report.EXIT_USAGE
    single = brief is not None
    if single:
        pairs = [(0, Path(brief), Path(report_path))]
    else:
        pairs = _default_pairs(out_dir)
    outcomes, has_input_error = _reconcile_pairs(pairs)
    report.emit("\n".join(outcome.line for outcome in outcomes))
    if has_input_error:
        return report.EXIT_USAGE
    failed = sum(1 for outcome in outcomes if not outcome.passed)
    if failed == 0:
        report.emit("对账通过。")
        return report.EXIT_OK
    if single:
        report.emit("对账未通过。")
    else:
        report.emit(f"对账未通过：{failed} 组未完成。")
    return report.EXIT_ISSUES


def _is_boundary_line(line: str) -> bool:
    """未结构化段或块失败收集的边界：空行、标题、判据核对通过、块起始。"""
    if not line.strip():
        return True
    if _MD_HEADING_RE.match(line):
        return True
    if line.strip() == _PASS_TEXT:
        return True
    if _BLOCK_START_RE.match(line):
        return True
    return _is_heading_line(line, vocab.CHECKED_HEADING)


def _try_parse_block(lines: list[str], start: int) -> Optional[list[str]]:
    """从 start 行起按 REPORT_BLOCK_LABELS 顺序匹配 7 行标签；齐全返回各值。"""
    count = len(vocab.REPORT_BLOCK_LABELS)
    if start + count > len(lines):
        return None
    values: list[str] = []
    for offset, pattern in enumerate(_LABEL_PATTERNS):
        match = pattern.match(lines[start + offset])
        if match is None:
            return None
        values.append(match.group(1).strip())
    return values


def _has_embedded_block_label(values: list[str]) -> bool:
    """任一字段值内嵌另一条块标签（同一行重复标签）返回 True。"""
    return any(
        _BLOCK_LABEL_MARKER_RE.search(value) is not None
        for value in values
    )


def _scan_report(
    text: str, group: int, path: Path
) -> tuple[list[ParsedBlock], list[UnstructuredChunk]]:
    """扫描一份报告：返回结构化块与未结构化块；到已核对段标题即停止。"""
    blocks: list[ParsedBlock] = []
    unstructured: list[UnstructuredChunk] = []
    lines = text.splitlines()
    total = len(lines)
    item_re = _single_key_re()
    label_count = len(vocab.REPORT_BLOCK_LABELS)
    index = 0
    while index < total:
        line = lines[index]
        if _is_heading_line(line, vocab.CHECKED_HEADING):
            break
        if not line.strip():
            index += 1
            continue
        if _MD_HEADING_RE.match(line):
            index += 1
            continue
        if line.strip() == _PASS_TEXT:
            index += 1
            continue
        if _BLOCK_START_RE.match(line):
            values = _try_parse_block(lines, index)
            if values is not None:
                if _has_embedded_block_label(values):
                    unstructured.append(
                        UnstructuredChunk(
                            group,
                            path,
                            index + 1,
                            "\n".join(lines[index:index + label_count]),
                        )
                    )
                    index += label_count
                    continue
                criterion, item = values[0], values[1]
                if item_re.match(item) and criterion:
                    blocks.append(
                        ParsedBlock(
                            report_group=group,
                            report_path=path,
                            line_no=index + 1,
                            criterion=criterion,
                            item=item,
                            coverage=values[2],
                            field=values[3],
                            problem=values[4],
                            fix=values[5],
                            related=values[6],
                        )
                    )
                    index += label_count
                    continue
                unstructured.append(
                    UnstructuredChunk(
                        group,
                        path,
                        index + 1,
                        "\n".join(lines[index:index + label_count]),
                    )
                )
                index += label_count
                continue
            end = index + 1
            while end < total and not _is_boundary_line(lines[end]):
                end += 1
            unstructured.append(
                UnstructuredChunk(group, path, index + 1, "\n".join(lines[index:end]))
            )
            index = end
            continue
        end = index
        while end < total and not _is_boundary_line(lines[end]):
            end += 1
        unstructured.append(
            UnstructuredChunk(group, path, index + 1, "\n".join(lines[index:end]))
        )
        index = end
    return blocks, unstructured


def _item_sort_key(item: str) -> tuple[int, int, str]:
    """条目前缀按 BUILTIN_PREFIXES 声明顺序，同前缀数字升序。"""
    for index, prefix in enumerate(vocab.BUILTIN_PREFIXES):
        if item.startswith(prefix):
            digits = item[len(prefix):]
            if digits.isdigit():
                return (index, int(digits), item)
            return (index, 1 << 60, item)
    return (len(vocab.BUILTIN_PREFIXES), 0, item)


def _multi_group_blocks(
    blocks: list[ParsedBlock],
) -> list[tuple[str, list[ParsedBlock]]]:
    """按条目聚合，仅保留被 2 个及以上不同报告组报出的条目。"""
    grouped: dict[str, list[ParsedBlock]] = {}
    for block in blocks:
        grouped.setdefault(block.item, []).append(block)
    multi = [
        (item, item_blocks)
        for item, item_blocks in grouped.items()
        if len({block.report_group for block in item_blocks}) >= 2
    ]
    multi.sort(key=lambda pair: _item_sort_key(pair[0]))
    return multi


def _sort_item_blocks(item_blocks: list[ParsedBlock]) -> list[ParsedBlock]:
    """同条目内字段字符串升序、空字段最后；同字段按报告组号、块出现顺序。"""
    return sorted(
        item_blocks,
        key=lambda block: (
            block.field == "",
            block.field,
            block.report_group,
            block.line_no,
        ),
    )


def _groups_summary(item_blocks: list[ParsedBlock]) -> str:
    ordered = sorted(item_blocks, key=lambda block: (block.report_group, block.line_no))
    criteria_by_group: dict[int, list[str]] = {}
    for block in ordered:
        criteria = criteria_by_group.setdefault(block.report_group, [])
        if block.criterion not in criteria:
            criteria.append(block.criterion)
    parts = [
        f"组 {group}（{'、'.join(criteria_by_group[group])}）"
        for group in sorted(criteria_by_group)
    ]
    return "涉及组与判据编号：" + "；".join(parts)


def _slot(value: str) -> str:
    return value if value else _EMPTY_SLOT


def _render_block_line(block: ParsedBlock) -> str:
    return (
        f"- 组 {block.report_group}｜判据 {block.criterion}｜"
        f"覆盖项 {_slot(block.coverage)}｜字段 {_slot(block.field)}｜"
        f"问题与依据：{block.problem}｜改法要点：{block.fix}｜"
        f"关联条目 {_slot(block.related)}｜来源报告：{block.report_path}"
    )


def _fence_for(content: str) -> str:
    longest = max(
        (len(match.group(0)) for match in _CODE_RUN_RE.finditer(content)),
        default=0,
    )
    return "`" * max(3, longest + 1)


def _render_table_a(
    blocks: list[ParsedBlock], unstructured: list[UnstructuredChunk]
) -> str:
    """渲染表 A 与未结构化解析段；最终文本整体经 safe_text。"""
    lines: list[str] = [
        "# 多组共指不符合聚合表（表 A）",
        "",
        "> 附注："
        + vocab.TABLE_A_NOTE
        + "。各组只写不符合项与已核对编号，未报不代表该组主张该条合格。",
        "",
        "## 多组共指条目",
        "",
    ]
    multi = _multi_group_blocks(blocks)
    if not multi:
        lines.append(_NO_MULTI_ITEMS)
        lines.append("")
    else:
        for item, item_blocks in multi:
            lines.append(f"### {item}")
            lines.append(_groups_summary(item_blocks))
            for block in _sort_item_blocks(item_blocks):
                lines.append(_render_block_line(block))
            lines.append("")
    lines.append("## " + vocab.UNSTRUCTURED_LABEL)
    lines.append("")
    ordered = sorted(
        unstructured, key=lambda chunk: (chunk.report_group, chunk.line_no)
    )
    if not ordered:
        lines.append(vocab.EMPTY_LIST_MARK)
    else:
        for number, chunk in enumerate(ordered, 1):
            lines.append(f"### {vocab.UNSTRUCTURED_LABEL} {number}")
            lines.append(
                f"报告：{chunk.report_path}（组 {chunk.report_group}，"
                f"第 {chunk.line_no} 行起）"
            )
            content = report.safe_text(chunk.text)
            fence = _fence_for(content)
            lines.extend([fence, content, fence])
            lines.append("")
    return report.safe_text("\n".join(lines).rstrip("\n") + "\n")


def _write_atomic(path: Path, text: str) -> None:
    """把 safe_text(text) 写同目录临时文件后 os.replace；失败清理临时文件。"""
    path = Path(path)
    content = report.safe_text(text)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tcd-", suffix=".tmp")
    try:
        try:
            handle = os.fdopen(fd, "w", encoding="utf-8", newline="\n")
        except BaseException:
            try:
                os.close(fd)
            except OSError:
                pass
            raise
        with handle:
            handle.write(content)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def cmd_aggregate_reports(out_dir: Path) -> int:
    """8 组对账通过后解析报告并写 table-a.md；返回 0/2。"""
    out_dir = Path(out_dir)
    if not out_dir.is_dir():
        report.emit(
            f"aggregate-reports 输入错误：目录不存在或不是目录：{out_dir}"
        )
        return report.EXIT_USAGE
    outcomes, has_input_error = _reconcile_pairs(_default_pairs(out_dir))
    failed = [outcome.line for outcome in outcomes if not outcome.passed]
    if has_input_error or failed:
        detail = "；".join(failed) if failed else "（未知）"
        report.emit("8 组尚未全部通过对账，未生成表 A：" + detail)
        return report.EXIT_USAGE

    blocks: list[ParsedBlock] = []
    unstructured: list[UnstructuredChunk] = []
    for group in range(1, vocab.GROUP_COUNT + 1):
        path = out_dir / vocab.REPORT_MD_TEMPLATE.format(group)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            report.emit(f"aggregate-reports 输入错误：读不了报告：{path}（{exc}）")
            return report.EXIT_USAGE
        report_blocks, report_unstructured = _scan_report(
            text, group, path.resolve()
        )
        blocks.extend(report_blocks)
        unstructured.extend(report_unstructured)

    rendered = _render_table_a(blocks, unstructured)
    target = out_dir / vocab.TABLE_A_MD
    try:
        _write_atomic(target, rendered)
    except OSError as exc:
        report.emit(f"写不了表 A：{target}（{exc}）")
        return report.EXIT_USAGE
    multi_count = len(_multi_group_blocks(blocks))
    report.emit(
        f"表 A 已生成：{target.resolve()}（多组共指条目 {multi_count} 个，"
        f"未结构化解析 {len(unstructured)} 条）"
    )
    return report.EXIT_OK
